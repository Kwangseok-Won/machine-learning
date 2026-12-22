"""Write hbkb/kb_pages.json: the list of the knowledge base's pages without their text.

The local reading copy (hbkb/web/, git-ignored) holds the text. Builds and tests that must run on a clone
without that copy check paths and urls against this committed list: path, url, title, section, tags and the
number of characters of text, as fetch_kb.py found them.

usage: python kb_pages.py
"""

from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
SUFFIX = " - HB Robotics Knowledge Base"


def main() -> None:
    inv = json.loads((HERE.parent / "web" / "inventory.json").read_text(encoding="utf-8"))
    pages = []
    for p in inv["pages"]:
        title = p["title"].removesuffix(SUFFIX)
        pages.append({"path": p["path"], "url": p["url"], "title": title, "section": p["section"] or "home",
                      "tags": p["tags"], "chars": p["chars"]})
    out = {"about": "Pages of https://wimblerobotics.github.io/ (HB Robotics Knowledge Base) as fetched by "
                    "hbkb/tools/fetch_kb.py; titles without the site suffix. No page text.",
           "base": inv["base"], "pages": pages}
    (HERE.parent / "kb_pages.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n",
                                                encoding="utf-8", newline="\n")
    print(f"OK: {len(pages)} pages")


if __name__ == "__main__":
    main()
