"""Dump the characters and boxes of the two midterm PDFs with PDFium (pypdfium2).

Run with a Python that has pypdfium2 (the decks venv):

    <venv>/Scripts/python.exe -I -X utf8 extract.py <questions.pdf> <answers.pdf> <out dir>

Writes <out dir>/raw_questions.json and <out dir>/raw_answers.json. Each holds, per page:
- chars: [char, generated, origin x, origin y, loose left, loose right, loose bottom, loose top, font, size]
  for every character PDFium reports except the generated line ends (CR, LF).
- paths: [left, bottom, right, top, fill r, g, b, a] of every path object (code boxes, answer boxes,
  the background boxes of code-style options, rules).
- images: [left, bottom, right, top] of every image object.
parse.py (standard library) turns these into questions.json.
"""

import ctypes
import hashlib
import json
import sys
from pathlib import Path

import pypdfium2 as pdfium
from pypdfium2 import raw


def font_name(textpage, index, buf, flags):
    raw.FPDFText_GetFontInfo(textpage, index, buf, len(buf), flags)
    return buf.value.decode("utf-8", "replace")


def dump(pdf_path: Path) -> dict:
    pdf = pdfium.PdfDocument(str(pdf_path))
    pages = []
    buf = ctypes.create_string_buffer(256)
    flags = ctypes.c_int()
    ox, oy = ctypes.c_double(), ctypes.c_double()
    for number, page in enumerate(pdf, start=1):
        textpage = page.get_textpage()
        chars = []
        for i in range(textpage.count_chars()):
            code = raw.FPDFText_GetUnicode(textpage, i)
            generated = raw.FPDFText_IsGenerated(textpage, i)
            if code in (0x0D, 0x0A) and generated:
                continue
            raw.FPDFText_GetCharOrigin(textpage, i, ctypes.byref(ox), ctypes.byref(oy))
            left, bottom, right, top = textpage.get_charbox(i, loose=True)
            chars.append(
                [
                    chr(code),
                    generated,
                    round(ox.value, 3),
                    round(oy.value, 3),
                    round(left, 3),
                    round(right, 3),
                    round(bottom, 3),
                    round(top, 3),
                    font_name(textpage, i, buf, flags),
                    round(raw.FPDFText_GetFontSize(textpage, i), 3),
                ]
            )
        paths, images = [], []
        for obj in page.get_objects():
            left, bottom, right, top = obj.get_bounds()
            box = [round(left, 2), round(bottom, 2), round(right, 2), round(top, 2)]
            if obj.type == raw.FPDF_PAGEOBJ_PATH:
                r, g, b, a = (
                    ctypes.c_uint(),
                    ctypes.c_uint(),
                    ctypes.c_uint(),
                    ctypes.c_uint(),
                )
                raw.FPDFPageObj_GetFillColor(
                    obj,
                    ctypes.byref(r),
                    ctypes.byref(g),
                    ctypes.byref(b),
                    ctypes.byref(a),
                )
                paths.append([*box, r.value, g.value, b.value, a.value])
            elif obj.type == raw.FPDF_PAGEOBJ_IMAGE:
                images.append(box)
        width, height = page.get_size()
        pages.append(
            {
                "n": number,
                "size": [round(width, 2), round(height, 2)],
                "chars": chars,
                "paths": paths,
                "images": images,
            }
        )
    return {
        "file": str(pdf_path),
        "sha256": hashlib.sha256(pdf_path.read_bytes()).hexdigest(),
        "pages": pages,
        "meta": pdf.get_metadata_dict(),
        "tools": {
            "pypdfium2": str(pdfium.PYPDFIUM_INFO),
            "pdfium": str(pdfium.PDFIUM_INFO),
        },
    }


def main():
    questions, answers, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    out.mkdir(parents=True, exist_ok=True)
    for name, path in (
        ("raw_questions.json", questions),
        ("raw_answers.json", answers),
    ):
        data = dump(path)
        (out / name).write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        print(
            name,
            len(data["pages"]),
            "pages",
            sum(len(p["chars"]) for p in data["pages"]),
            "chars",
        )


if __name__ == "__main__":
    main()
