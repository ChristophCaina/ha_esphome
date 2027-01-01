#!/usr/bin/env python3
"""Macht aus einer Bedienungsanleitung in Markdown ein PDF zum Ausdrucken oder Weitergeben.

Die Anleitung bleibt Markdown im Repo (GitHub zeigt sie direkt an). Dieses Skript setzt sie mit eigenem Layout
(A4, Seitenzahlen, Bilder nebeneinander) in ein PDF. Bilder werden relativ zur Markdown-Datei gesucht.

Braucht: pip install markdown weasyprint

Aufruf (aus dem Repo-Stamm):
  python3 tools/doku/anleitung_pdf.py docs/orbit/bedienungsanleitung.md            # → docs/orbit/bedienungsanleitung.pdf
  python3 tools/doku/anleitung_pdf.py docs/orbit/bedienungsanleitung.md /tmp/a.pdf
"""
import re
import sys
from pathlib import Path

import markdown
from weasyprint import CSS, HTML

STIL = """
@page {
  size: A4;
  margin: 18mm 16mm 20mm 16mm;
  @bottom-center { content: counter(page) " / " counter(pages); font: 9pt "Open Sans", sans-serif; color: #777; }
}
@page :first { @bottom-center { content: none; } }
html { font: 10.5pt/1.45 "Open Sans", "Inter", sans-serif; color: #1c1a17; }
h1 { font-size: 24pt; margin: 0 0 4mm; color: #3a2e1a; }
h2 { font-size: 15pt; margin: 9mm 0 3mm; padding-bottom: 1.5mm; border-bottom: 1.5pt solid #e8b974;
     color: #3a2e1a; break-after: avoid; }
h2.neue-seite { break-before: page; }
h3 { font-size: 12pt; margin: 6mm 0 2mm; color: #5a4626; break-after: avoid; }
p, li { orphans: 3; widows: 3; }
a { color: #8a6422; text-decoration: none; }
code { font: 9pt "DejaVu Sans Mono", monospace; background: #f4efe6; padding: 0 1mm; border-radius: 1mm; }
blockquote { margin: 3mm 0; padding: 2mm 4mm; background: #faf5ea; border-left: 2pt solid #e8b974; }
table { border-collapse: collapse; width: 100%; margin: 2mm 0 4mm; break-inside: avoid; }
th, td { text-align: left; vertical-align: top; padding: 1.5mm 2mm; border-bottom: 0.5pt solid #ddd4c4; }
th { background: #f4efe6; }
table.bilder td, table.bilder th { border: none; text-align: center; padding: 1mm; background: none;
                                   font-size: 9pt; color: #5a4626; }
img { max-width: 100%; }
/* Bildschirme: im PDF kleiner als auf GitHub (width-Angabe dort in Pixeln) */
table.bilder { width: auto; margin: 2mm auto 3mm; }
table.bilder img { width: 52mm; height: auto; }
table.bilder img[width="150"] { width: 40mm; }
hr { display: none; }
.titel { text-align: center; margin-top: 35mm; }
.titel img { width: 90mm; }
"""


def main() -> None:
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    quelle = Path(sys.argv[1]).resolve()
    ziel = Path(sys.argv[2]) if len(sys.argv) > 2 else quelle.with_suffix(".pdf")
    text = quelle.read_text(encoding="utf-8")
    # Inhaltsverzeichnis mit Links ist im PDF überflüssig (Seitenzahlen fehlen dort)
    text = re.sub(r"<!-- nur-github -->.*?<!-- /nur-github -->", "", text, flags=re.S)
    html = markdown.markdown(text, extensions=["tables", "attr_list", "md_in_html", "sane_lists"])
    seite = f"<!DOCTYPE html><html lang='de'><head><meta charset='utf-8'><title>{quelle.stem}</title></head>" \
            f"<body>{html}</body></html>"
    HTML(string=seite, base_url=str(quelle.parent)).write_pdf(ziel, stylesheets=[CSS(string=STIL)])
    print(f"{ziel}")


if __name__ == "__main__":
    main()
