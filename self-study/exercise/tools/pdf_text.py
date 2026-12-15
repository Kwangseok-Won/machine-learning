"""Extract per-page text of PDFs with pypdfium2 (copies in scratch; read only).

Usage: python pdf_text.py <out dir> <id>=<pdf path> ...
Writes <out dir>/<id>.json {pages:[{n, text}]} and prints a short summary per deck,
plus <out dir>/<id>.titles.txt with the first non-empty lines of every page.
Also prints metadata (title, author) of each PDF.
"""
import json
import sys
from pathlib import Path

import pypdfium2 as pdfium

out = Path(sys.argv[1])
out.mkdir(parents=True, exist_ok=True)
for arg in sys.argv[2:]:
    did, _, path = arg.partition("=")
    pdf = pdfium.PdfDocument(path)
    meta = pdf.get_metadata_dict()
    pages = []
    for i in range(len(pdf)):
        tp = pdf[i].get_textpage()
        txt = tp.get_text_range().replace("\r\n", "\n").replace("\r", "\n")
        pages.append({"n": i + 1, "text": txt})
    (out / f"{did}.json").write_text(json.dumps({"id": did, "path": path, "meta": meta, "pages": pages},
                                                ensure_ascii=False, indent=0), encoding="utf-8")
    with open(out / f"{did}.titles.txt", "w", encoding="utf-8") as f:
        for p in pages:
            lines = [ln.strip() for ln in p["text"].splitlines() if ln.strip()]
            f.write(f"{p['n']}: {' / '.join(lines[:3])[:150]}  [{len(p['text'])}]\n")
    chars = sum(len(p["text"].strip()) for p in pages)
    empty = sum(1 for p in pages if len(p["text"].strip()) < 15)
    print(did, len(pages), "pages", chars, "chars", empty, "near-empty", {k: meta.get(k) for k in ("Title", "Author", "Creator")})
