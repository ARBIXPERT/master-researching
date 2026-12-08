"""Small, dependency-free A4 renderer for the report's HTML fragments."""

from html.parser import HTMLParser
import re
from unicodedata import normalize
from urllib.parse import quote


PAGE_WIDTH = 595
PAGE_HEIGHT = 842
MARGIN = 48
INK = "0.063 0.125 0.216"
TEAL = "0.090 0.420 0.384"
# Font size, line height, space before and after the block, font, color.
STYLES = {
    "h1": (27, 33, 0, 17, "F2", INK),
    "h2": (13, 16, 8, 3, "F2", INK),
    "subject": (11, 14, 0, 5, "F2", TEAL),
    "subject-cover": (17, 21, 0, 8, "F2", TEAL),
    "p": (10.5, 14, 0, 6, "F1", INK),
    "source": (9.5, 12, 0, 2, "F1", INK),
}


class ReportBlocks(HTMLParser):
    """Read only the elements the report formatter generates."""

    def __init__(self, html):
        super().__init__()
        self.blocks = []
        self.runs = None
        self.url = None
        self.bold = False
        self.feed(html)
        self.close()

    def handle_starttag(self, tag, attrs):
        if tag in ("h1", "h2", "p"):
            self.runs = []
            self.blocks.append((dict(attrs).get("class", tag), self.runs))
        elif tag == "a":
            self.url = dict(attrs)["href"]
        elif tag == "b":
            self.bold = True

    def handle_endtag(self, tag):
        if tag in ("h1", "h2", "p"):
            self.runs = None
        elif tag == "a":
            self.url = None
        elif tag == "b":
            self.bold = False

    def handle_data(self, data):
        if self.runs is not None:
            self.runs.append((normalize("NFC", data), self.bold, self.url))


# Standard PDF Helvetica metrics in thousandths of a point.
WIDTH_GROUPS = {
    "F1": {
        191: "'",
        222: 'ijl‚‘’',
        260: '|¦',
        278: ' !,./:;I[\\]ft·ÌÍÎÏìíîï',
        333: '()-`r„ˆ‹“”˜›¡¨¯²³´¸¹',
        334: '{}',
        350: '•',
        355: '"',
        365: 'º',
        370: 'ª',
        389: '*',
        400: '°',
        469: '^',
        500: 'Jcksvxyzšžçýÿ',
        537: '¶',
        556: '#$0123456789?L_abdeghnopqu€ƒ†‡–¢£¤¥§«µ»àáâãäåèéêëðñòóôõöùúûüþ',
        584: '+<=>~¬±×÷',
        611: 'FTZŽ¿ßø',
        667: '&ABEKPSVXYŠŸÀÁÂÃÄÅÈÉÊËÝÞ',
        722: 'CDHNRUwÇÐÑÙÚÛÜ',
        737: '©®',
        778: 'GOQÒÓÔÕÖØ',
        833: 'Mm',
        834: '¼½¾',
        889: '%æ',
        944: 'Wœ',
        1000: '…‰Œ—™Æ',
        1015: '@',
    },
    "F2": {
        238: "'",
        278: ' ,./I\\ijl‚‘’·ÌÍÎÏìíîï',
        280: '|¦',
        333: '!()-:;[]`ftˆ‹˜›¡¨¯²³´¸¹',
        350: '•',
        365: 'º',
        370: 'ª',
        389: '*r{}',
        400: '°',
        474: '"',
        500: 'z„“”ž',
        556: '#$0123456789J_aceksvxy€ƒ†‡–š¢£¤¥§«¶»àáâãäåçèéêëýÿ',
        584: '+<=>^~¬±×÷',
        611: '?FLTZbdghnopquŽµ¿ßðñòóôõöøùúûüþ',
        667: 'EPSVXYŠŸÈÉÊËÝÞ',
        722: '&ABCDHKNRUÀÁÂÃÄÅÇÐÑÙÚÛÜ',
        737: '©®',
        778: 'GOQwÒÓÔÕÖØ',
        833: 'M',
        834: '¼½¾',
        889: '%mæ',
        944: 'Wœ',
        975: '@',
        1000: '…‰Œ—™Æ',
    },
}
GLYPH_WIDTHS = {
    font: {char: size for size, glyphs in groups.items() for char in glyphs}
    for font, groups in WIDTH_GROUPS.items()
}

def width(text, size, font="F1"):
    advances = GLYPH_WIDTHS[font]
    return sum(advances.get(char, 650) for char in text) * size / 1000


def pdf_text(text):
    try:
        return text.encode("cp1252").hex()
    except UnicodeEncodeError as error:
        point = ord(text[error.start])
        raise ValueError(
            f"The built-in PDF renderer cannot print U+{point:04X}. "
            "Use PyMuPDF or a Unicode-capable PDF renderer."
        ) from error


def draw_text(x, y, size, font, color, text):
    return f"BT /{font} {size} Tf {color} rg 1 0 0 1 {x:.2f} {y:.2f} Tm <{pdf_text(text)}> Tj ET"


def lines(runs, size, font):
    """Wrap the text and keep each source link attached to its visible tokens."""
    available = PAGE_WIDTH - 2 * MARGIN
    line = []
    x = 0.0
    pending_space = False
    for text, bold, url in runs:
        for token in re.findall(r"\s+|\S+", text):
            if token.isspace():
                pending_space = bool(line)
                continue
            selected_font = "F2" if bold else font
            token_width = width(token, size, selected_font)
            if token_width > available:
                raise ValueError("A word is too wide for the PDF. Break or shorten the text.")
            gap = width(" ", size, selected_font) if pending_space else 0
            if x + gap + token_width > available:
                yield line
                line, x, gap = [], 0.0, 0
            prefix = " " if gap else ""
            line.append((x, prefix + token, bold, url, gap, token_width))
            x += gap + token_width
            pending_space = False
    if line:
        yield line


def page_content(html, date, number):
    y = PAGE_HEIGHT - 45
    label = f"{number:02d} / 05"
    commands = [
        draw_text(MARGIN, y, 9, "F2", TEAL, "MASTER RESEARCHING"),
        draw_text(PAGE_WIDTH - MARGIN - width(date, 9), y, 9, "F1", INK, date),
        draw_text(PAGE_WIDTH - MARGIN - width(label, 9, "F2"), 34, 9, "F2", INK, label),
        f"0.78 0.82 0.84 RG 0.7 w {MARGIN} 785 m {PAGE_WIDTH - MARGIN} 785 l S",
        f"0.78 0.82 0.84 RG 0.7 w {MARGIN} 51 m {PAGE_WIDTH - MARGIN} 51 l S",
    ]
    links = []
    y = PAGE_HEIGHT - 75
    for style, runs in ReportBlocks(html).blocks:
        size, leading, before, after, font, color = STYLES[style]
        y -= before
        for line in lines(runs, size, font):
            if y - leading < 65:
                raise ValueError(f"Page {number} overflows. Shorten the content and render again.")
            baseline = y - size
            for offset, text, bold, url, gap, token_width in line:
                x = MARGIN + offset
                selected_font = "F2" if bold else font
                commands.append(draw_text(x, baseline, size, selected_font, TEAL if url else color, text))
                if url:
                    left = x + gap
                    right = left + token_width
                    commands.append(f"{TEAL} RG 0.45 w {left:.2f} {baseline - 1:.2f} m "
                                    f"{right:.2f} {baseline - 1:.2f} l S")
                    target = quote(url, safe=":/?#[]@!$&'()*+,;=%").encode("ascii").hex()
                    links.append(f"<< /Type /Annot /Subtype /Link /Border [0 0 0] "
                                 f"/Rect [{left:.2f} {baseline - 2:.2f} {right:.2f} {y:.2f}] "
                                 f"/A << /S /URI /URI <{target}> >> >>")
            y -= leading
        y -= after
    return "\n".join(commands).encode("ascii"), links


def render_pdf(pages, date, title):
    """Return a complete PDF or raise before any output is written."""
    objects = [b"<< /Type /Catalog /Pages 2 0 R >>", b""]

    def add(body):
        objects.append(body.encode("ascii") if isinstance(body, str) else body)
        return f"{len(objects)} 0 R"

    regular = add("<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>")
    bold = add("<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold /Encoding /WinAnsiEncoding >>")
    info = add(f"<< /Title <feff{title.encode('utf-16-be').hex()}> >>")
    children = []
    for number, html in enumerate(pages, 1):
        stream, annotations = page_content(html, date, number)
        contents = add(f"<< /Length {len(stream)} >>\nstream\n".encode() + stream + b"\nendstream")
        links = " ".join(add(entry) for entry in annotations)
        children.append(add(
            f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {PAGE_WIDTH} {PAGE_HEIGHT}] "
            f"/Resources << /Font << /F1 {regular} /F2 {bold} >> >> "
            f"/Contents {contents} /Annots [{links}] >>"
        ))
    objects[1] = f"<< /Type /Pages /Count {len(children)} /Kids [{' '.join(children)}] >>".encode()

    pdf = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
    positions = []
    for number, body in enumerate(objects, 1):
        positions.append(len(pdf))
        pdf.extend(f"{number} 0 obj\n".encode() + body + b"\nendobj\n")
    xref = len(pdf)
    pdf.extend(f"xref\n0 {len(objects) + 1}\n0000000000 65535 f \n".encode())
    for position in positions:
        pdf.extend(f"{position:010d} 00000 n \n".encode())
    pdf.extend(
        f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R /Info {info} >>\n"
        f"startxref\n{xref}\n%%EOF\n".encode()
    )
    return bytes(pdf)
