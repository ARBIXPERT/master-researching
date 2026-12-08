#!/usr/bin/env python3
"""Render a source-linked, five-page Master Researching report from UTF-8 JSON."""

import argparse
from datetime import date
from html import escape
import json
from pathlib import Path
import re
from tempfile import NamedTemporaryFile
from urllib.parse import urlsplit

try:
    import pymupdf
except ImportError:
    pymupdf = None

MARGIN = 48
SOURCE_ID = re.compile(r"S[0-9]{2,4}")
STYLE = """
body {
    margin: 0;
    font-family: sans-serif;
    font-size: 11pt;
    line-height: 1.40;
    color: #202c39;
}
.subject {
    color: #176b62;
    font-weight: bold;
    font-size: 11pt;
    margin: 0 0 6pt;
}
.subject-cover {
    color: #176b62;
    font-weight: bold;
    font-size: 17pt;
    margin: 0 0 8pt;
}
h1 {
    color: #102037;
    font-size: 29pt;
    line-height: 1.12;
    margin: 0 0 22pt;
}
h2 {
    color: #102037;
    font-size: 13pt;
    line-height: 1.25;
    margin: 13pt 0 5pt;
}
p { margin: 0 0 7pt; }
a { color: #176b62; text-decoration: underline; }
.source { font-size: 9.5pt; line-height: 1.28; margin: 0 0 4pt; }
"""
INK = (0.063, 0.125, 0.216)
TEAL = (0.090, 0.420, 0.384)
RULE = (0.780, 0.819, 0.839)


def objects(value, field, minimum=0):
    if not isinstance(value, list) or len(value) < minimum:
        raise ValueError(f"{field} must be a list with at least {minimum} entries")
    if any(not isinstance(item, dict) for item in value):
        raise ValueError(f"{field} entries must be objects")
    return value


def required_text(data, field):
    value = data.get(field)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} must be nonempty text")
    return value.strip()


def optional_text(data, field):
    return required_text(data, field) if field in data else ""


def required_date(data, field):
    value = required_text(data, field)
    parsed = date.fromisoformat(value)
    if parsed.isoformat() != value:
        raise ValueError(f"{field} must be an ISO date (YYYY-MM-DD)")
    return parsed


def source_url(source):
    value = source.get("url")
    if value is None:
        return None
    value = required_text(source, "url")
    parsed = urlsplit(value)
    if (
        parsed.scheme not in {"https", "http"}
        or not parsed.hostname
        or parsed.username is not None
        or any(c.isspace() or c in '\\"<>' for c in value)
    ):
        raise ValueError("Source URLs must be HTTP(S) addresses without embedded credentials")
    return value


def link(url, label):
    if url is None:
        return label
    return f'<a href="{escape(url, quote=True)}">{label}</a>'


def bibliography(raw_sources, as_of):
    sources = {}
    entries = []
    for source in objects(raw_sources, "sources"):
        identifier = required_text(source, "id")
        if not SOURCE_ID.fullmatch(identifier) or identifier in sources:
            raise ValueError(f"Invalid or duplicate source ID {identifier!r}")
        title = escape(required_text(source, "title"))
        publisher = escape(required_text(source, "publisher"))
        issued = escape(optional_text(source, "issued"))
        locator = escape(optional_text(source, "locator"))
        accessed = required_date(source, "accessed")
        if accessed > as_of:
            raise ValueError(f"{identifier} was accessed after the report date")
        url = source_url(source)
        sources[identifier] = url
        metadata = [publisher, issued, locator]
        entries.append((identifier, title, [part for part in metadata if part], accessed))
    return sources, entries


def page_html(report, page, number, sources, entries, used):
    subject = escape(required_text(report, "subject"))
    title = escape(required_text(page, "title"))
    subject_style = "subject-cover" if number == 1 else "subject"
    parts = [f'<p class="{subject_style}">{subject}</p>', f"<h1>{title}</h1>"]
    for section in objects(page.get("sections"), f"Page {number} sections", minimum=1):
        heading = escape(required_text(section, "heading"))
        parts.append(f"<h2>{heading}</h2>")
        for item in objects(section.get("items"), f"Page {number} items", minimum=1):
            content = escape(required_text(item, "text"))
            label = escape(optional_text(item, "label"))
            refs = item.get("sources")
            if not isinstance(refs, list):
                raise ValueError(f"Page {number} item sources must be a list")
            citations = []
            for ref in refs:
                if not isinstance(ref, str) or ref not in sources:
                    raise ValueError(f"Page {number} cites unknown source {ref!r}")
                used.add(ref)
                citations.append(link(sources[ref], f"[{ref}]"))
            prefix = f"<b>{label}.</b> " if label else ""
            suffix = " " + " ".join(citations) if citations else ""
            parts.append(f"<p>{prefix}{content}{suffix}</p>")

    if number == 5 and entries:
        heading = escape(required_text(report, "source_heading"))
        accessed_label = escape(required_text(report, "accessed_label"))
        parts.append(f"<h2>{heading}</h2>")
        for identifier, title, metadata, accessed in entries:
            url = sources[identifier]
            details = [*metadata, f"{accessed_label} {accessed}"]
            if url is not None:
                details.append(link(url, escape(urlsplit(url).hostname)))
            details = " · ".join(details)
            parts.append(f'<p class="source"><b>[{identifier}]</b> {title} · {details}</p>')
    return "\n".join(parts)


def render_page(html, number):
    page_size = pymupdf.paper_rect("a4")
    body = pymupdf.Rect(MARGIN, 75, page_size.width - MARGIN, page_size.height - 65)

    def layout(rectangle_number, _filled):
        if rectangle_number:
            raise ValueError(f"Page {number} overflows. Shorten the content and render again.")
        return page_size, body, None

    story = pymupdf.Story(html=html, user_css=STYLE)
    return story.write_with_links(layout)


def add_page_furniture(page, number, as_of):
    right = page.rect.width - MARGIN
    page.insert_text((MARGIN, 45), "MASTER RESEARCHING", fontname="hebo", fontsize=9, color=TEAL)
    date_label = as_of.isoformat()
    date_width = pymupdf.get_text_length(date_label, fontname="helv", fontsize=9)
    page.insert_text((right - date_width, 45), date_label, fontsize=9, color=INK)
    page.draw_line((MARGIN, 57), (right, 57), color=RULE, width=0.7)
    page.draw_line((MARGIN, page.rect.height - 51), (right, page.rect.height - 51), color=RULE, width=0.7)
    number_label = f"{number:02d} / 05"
    number_width = pymupdf.get_text_length(number_label, fontname="hebo", fontsize=9)
    page.insert_text(
        (right - number_width, page.rect.height - 34), number_label,
        fontname="hebo", fontsize=9, color=INK,
    )


def render(report, output_path):
    if not isinstance(report, dict):
        raise ValueError("Report must be a JSON object")
    subject = required_text(report, "subject")
    as_of = required_date(report, "as_of")
    pages = objects(report.get("pages"), "pages")
    if len(pages) != 5:
        raise ValueError(f"Exactly five report pages are required. Received {len(pages)}.")
    sources, entries = bibliography(report.get("sources"), as_of)
    used = set()
    bodies = [
        page_html(report, page, number, sources, entries, used)
        for number, page in enumerate(pages, start=1)
    ]
    unused_sources = sources.keys() - used
    if unused_sources:
        raise ValueError(f"Uncited sources: {', '.join(sorted(unused_sources))}")

    title = f"Master Researching | {subject}"
    if pymupdf is None or not hasattr(pymupdf, "Story"):
        from basic_pdf import render_pdf

        pdf = render_pdf(bodies, as_of.isoformat(), title)
        backend = "built-in"
    else:
        with pymupdf.open() as document:
            for number, html in enumerate(bodies, start=1):
                with render_page(html, number) as rendered:
                    if len(rendered) != 1:
                        raise ValueError(f"Page {number} did not render as a single page")
                    document.insert_pdf(rendered)
                add_page_furniture(document[-1], number, as_of)
            document.set_metadata({"title": title})
            pdf = document.tobytes(garbage=4, deflate=True)
        backend = "PyMuPDF"

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=output_path.parent, delete=False) as temporary:
        temporary_path = Path(temporary.name)
        try:
            temporary.write(pdf)
            temporary.close()
            temporary_path.replace(output_path)
        finally:
            temporary_path.unlink(missing_ok=True)
    return backend


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report_json", type=Path)
    parser.add_argument("output_pdf", type=Path)
    args = parser.parse_args()
    if args.output_pdf.suffix.lower() != ".pdf" or args.output_pdf.resolve() == args.report_json.resolve():
        parser.error("Choose a separate output path ending in .pdf")
    try:
        report = json.loads(args.report_json.read_text(encoding="utf-8"))
        backend = render(report, args.output_pdf)
    except (OSError, ValueError) as exc:
        parser.exit(1, f"Cannot render report: {exc}\n")
    print(f"Created five-page PDF ({backend}): {args.output_pdf.resolve()}")


if __name__ == "__main__":
    main()
