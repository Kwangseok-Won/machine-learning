"""List the sections of the study site's robotics pages, for mapping them to articles of the knowledge base.

Reads site/anchors.json and site/pages.json and writes hbkb/work/our_sections.tsv with one row per anchor:
page key, anchor id, heading level, heading text, the page's title and its source file.

usage: python our_sections.py [--pages day2,ch4,...]
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
SP = HERE.parent.parent
PAGES = "day2,ch4,ch5,ch6,ch7,ch8,ch9,ch10,depth,ch11,ch12,ch13,team"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--pages", default=PAGES)
    args = ap.parse_args()
    anchors = json.loads((SP / "site" / "anchors.json").read_text(encoding="utf-8"))
    pages = {p["key"]: p for p in json.loads((SP / "site" / "pages.json").read_text(encoding="utf-8"))["pages"]}
    rows = ["page\tid\tlevel\theading\tpage_title\tsource"]
    for key in args.pages.split(","):
        for a in anchors[key]["anchors"]:
            if not a.get("heading"):
                continue
            rows.append("\t".join([key, a["id"], str(a["level"]), a["heading"], pages[key]["title"], pages[key]["source"]]))
    out = HERE.parent / "work" / "our_sections.tsv"
    out.parent.mkdir(exist_ok=True)
    out.write_text("\n".join(rows) + "\n", encoding="utf-8")
    print(f"OK: {len(rows) - 1} sections of {len(args.pages.split(','))} pages -> {out}")


if __name__ == "__main__":
    main()
