"""Compare the three text tools on every page of the team-project decks of days 1 to 9.

For each page it takes the kit's text (PDFium, already in decks/data/teamN.json),
pdftotext's text in reading order and with -layout, and Ghostscript's txtwrite text.
It reports whether the characters agree and how close the reading orders are, and
it flags pages whose -layout text looks like a table.

Usage: python compare_tools.py <out folder>

Writes <out>/tools.json. Reads the course repository's PDFs only; writes nothing there.
"""

import json
import re
import subprocess
import sys
from collections import Counter
from difflib import SequenceMatcher
from pathlib import Path

HERE = Path(__file__).resolve().parent
DECKS = HERE.parents[2] / "decks"
DOCS = Path("C:/opt/sesac/robotics/docs")
GS = Path("C:/Program Files/gs/gs10.08.0/bin/gswin64c.exe")
sys.path.insert(0, str(DECKS))
from fix_tools import clean_text, compact  # noqa: E402

GAP = re.compile(r"\S {3,}\S")


def pdftotext(pdf, layout):
    args = [
        "pdftotext",
        "-enc",
        "UTF-8",
        *(["-layout"] if layout else []),
        str(pdf),
        "-",
    ]
    raw = subprocess.run(args, capture_output=True, check=True).stdout
    return raw.decode("utf-8", "replace").split("\f")


def ghostscript(pdf, n):
    args = [
        str(GS),
        "-q",
        "-dNOPAUSE",
        "-dBATCH",
        "-dSAFER",
        "-sDEVICE=txtwrite",
        "-dTextFormat=3",
        f"-dFirstPage={n}",
        f"-dLastPage={n}",
        "-sOutputFile=-",
        str(pdf),
    ]
    raw = subprocess.run(args, capture_output=True, check=True).stdout
    return raw.decode("utf-8", "replace")


def table_lines(layout_text):
    return sum(1 for line in layout_text.split("\n") if len(GAP.findall(line)) >= 2)


def ratio(a, b):
    return round(
        SequenceMatcher(None, compact(a), compact(b), autojunk=False).ratio(), 4
    )


def main():
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    report = []
    for day in range(1, 10):
        record = json.loads(
            (DECKS / "data" / f"team{day}.json").read_text(encoding="utf-8")
        )
        pdf = DOCS / record["file"]
        plain = pdftotext(pdf, layout=False)
        layout = pdftotext(pdf, layout=True)
        for n, page in enumerate(record["pages"], 1):
            kit = page["text"]
            xpdf = clean_text(plain[n - 1])
            gs = clean_text(ghostscript(pdf, n))
            chars = {
                "pdftotext": Counter(compact(xpdf)) == Counter(compact(kit)),
                "ghostscript": Counter(compact(gs)) == Counter(compact(kit)),
                "layout": Counter(compact(layout[n - 1])) == Counter(compact(kit)),
            }
            report.append(
                {
                    "deck": f"team{day}",
                    "page": n,
                    "chars": len(compact(kit)),
                    "same_chars": chars,
                    "order_pdftotext": ratio(kit, xpdf),
                    "order_ghostscript": ratio(kit, gs),
                    "table_lines": table_lines(layout[n - 1]),
                    "flags": sorted(
                        k
                        for k in page
                        if k not in ("text", "n", "sprite", "k", "w", "h")
                    ),
                    "first_line": kit.split("\n", 1)[0][:60],
                }
            )
            last = report[-1]
            print(
                f"team{day} p{n}: chars {last['chars']} same {chars} "
                f"order {last['order_pdftotext']}/{last['order_ghostscript']} "
                f"table {last['table_lines']}",
                flush=True,
            )
    (out / "tools.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=1) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
