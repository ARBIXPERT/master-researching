# Fünfseitiger Prüfbericht

Gib den Bericht in der Sprache des Auftrags aus. Komprimiere nach Relevanz für den Auftrag, Tragweite und Belegstärke. Verwende verständliche Abschnitte, datierte Befunde und durchgängig dieselben Quellenkennungen.

| Seite | Firma | Privatperson |
| --- | --- | --- |
| 1 | Identität, geprüfte Einheit, Stichtag, Länder und Zeitraum, Kernergebnisse, Antwort auf konkrete Fragen, entscheidende offene Punkte | Identitätsabgleich, beruflicher oder öffentlicher Kontext, Stichtag, Prüfumfang, Kernergebnisse, Antwort auf konkrete Fragen und entscheidende offene Punkte |
| 2 | Registerprofil, Status und Historie. Beteiligungen, Kontrolle und Organstruktur mit Quoten und Stichtagen, soweit belegt | Identitätsmerkmale, berufliche Zeitachse, öffentlich belegte Funktionen, Mandate und Beziehungen |
| 3 | Geschäftsmodell und Finanzangaben. Zeitreihen, Währung und Einheit, Finanzierung, Geldflüsse, wesentliche Verträge oder Transaktionen, soweit belegt | Öffentlich belegte wirtschaftliche Interessen, Unternehmensbeteiligungen, relevante Vergütungs- oder Vermögensoffenlegungen, wirtschaftliche Fragen und Beleggrenzen |
| 4 | Verfahren und Vorfälle, aktuelle Aufsicht, Sanktionen, Insolvenz, Warnungen und Medienbefunde. Chronologie, betroffene Einheit, Status und Ausgang | Sachbezogene öffentliche Verfahren, Aufsicht, Sanktionen, relevante öffentliche Funktionen und Medienbefunde. Chronologie, Identitätsabgleich, Status und Ausgang |
| 5 | Methodik, Abdeckung, Register- und Quellenverzeichnis, dokumentierte Zugriffsgrenzen, offene Nachweise | Methodik, Abdeckung, Quellenverzeichnis, dokumentierte Zugriffsgrenzen, offene Nachweise |

Belege substantielle Aussagen und Antworten mit `[S01]` usw. Halte Aussage und Quellenkennung im selben Absatz. Führe auf Seite 5 die benutzten Quellen mit herausgebender Stelle, Dokumenttitel und Datum, Abrufdatum, direkter URL und bei Bedarf Seitenzahl, Abschnitt, Aktenzeichen oder Suchparameter auf. Bei Suchportalen ohne Permalink gib Suchmaske und wesentliche Filter an. Nutze organisch kurze Titel und Fundstellen, um die belegten Kernbefunde auf fünf Seiten lesbar zu halten.

Nenne für Quellen mit leerem Ergebnis das tatsächlich geprüfte Register, den Suchtag und gegebenenfalls die Varianten und Filter. Fülle bei wenigen öffentlichen Erkenntnissen alle Seiten mit den einschlägigen Befunden und den konkreten Nachweisgrenzen des jeweiligen Prüffelds. Verwende keine unbelegten Schätzungen oder Fülltexte.

## JSON für den Renderer

Schreibe UTF-8-JSON in einen geschützten Arbeitsordner. Gib jede der fünf Seiten mit einem Titel und mindestens einem Abschnitt an. Der Renderer hängt das Quellenverzeichnis an Seite 5. Jede Quellenkennung muss in mindestens einem Befund verwendet werden.

```json
{
  "subject": "Beispiel AG",
  "as_of": "2026-01-15",
  "source_heading": "Quellen",
  "accessed_label": "Abruf",
  "pages": [
    {
      "title": "Prüfergebnis",
      "sections": [
        {
          "heading": "Registerstatus",
          "items": [
            {
              "label": "Amtlich dokumentiert",
              "text": "Die Firma war am Stichtag aktiv.",
              "sources": ["S01"]
            }
          ]
        }
      ]
    }
  ],
  "sources": [
    {
      "id": "S01",
      "title": "Handelsregisterauszug Beispiel AG",
      "publisher": "Zuständige Registerstelle",
      "issued": "2026-01-12",
      "accessed": "2026-01-15",
      "locator": "Abschnitt Status und Identität",
      "url": "https://example.org/auszug/12345"
    }
  ]
}
```

Das Schema-Beispiel zeigt eine Seite und eine Platzhalterquelle. In einem Bericht braucht `pages` fünf Einträge. Verwende für `sources` pro Textpunkt eine Liste gültiger Quellenkennungen oder `[]` für begründete Aussagen zu Auftrag, Methode und Grenzen. `label`, `issued` und `locator` sind optional. Setze `url` bei bereitgestellten Dokumenten ohne freigegebenen Link auf `null` und führe Titel, Herausgeber und Fundstelle an. Verwende für Quellenkennungen `S01`, `S02` usw. und für `as_of` und `accessed` das Format `YYYY-MM-DD`. `source_heading` und `accessed_label` werden in die Berichtssprache übersetzt. Leere Quellenlisten sind bei einem dokumentierten Mangel an überprüfbaren Quellen möglich.

## Rendern und prüfen

```bash
python3 /pfad/zum/skill/scripts/render_report.py bericht.json bericht.pdf
```

Verwende Python 3.10 oder neuer. Der Renderer bevorzugt PyMuPDF ab 1.24 für mehrsprachige Berichte. Ohne PyMuPDF rendert er automatisch mit der Standardbibliothek und unterstützt dabei die Zeichen des Windows-1252-Zeichensatzes, darunter deutsche Umlaute, französische Akzente, typografische Anführungszeichen und das Eurozeichen. Wenn Namen oder Texte weitere Zeichen benötigen, verwende PyMuPDF oder einen anderen Unicode-fähigen PDF-Renderer. Erhalte belegte Originalschreibweisen.

Bei Überlauf nennt der Renderer die betroffene Seite. Kürze dort Wiederholungen und weniger relevante Details. Führe den Renderbefehl erneut aus, bis die Datei geprüft ist. Öffne sie und bestätige fünf A4-Seiten, lesbare Überschriften und Belege, korrekt gerenderte Namen und funktionierende Quellenlinks. Prüfe bei einer alternativen PDF-Ausgabe dieselben Merkmale. Liefere die geprüfte Datei über einen klickbaren Downloadlink aus und verwende in unterstützten Umgebungen den verfügbaren Dateidienst für die Ablage.
