"""The see-also boxes ("see also on other pages") between sections of different pages.

links.json holds the map, chosen by reading both sections. This module checks it against the pages' anchors and
inserts one box at the end of each source section when build_site.py wraps a page. Page sources stay free of
site-only markup.

python see_also.py   checks links.json and prints how many links leave each page.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import anchors
import nav

HERE = Path(__file__).resolve().parent


def load_links() -> list:
    return json.loads((HERE / "links.json").read_text(encoding="utf-8"))["links"]


def split(ref: str) -> tuple[str, str]:
    """'day2#s35' -> ('day2', 's35'); 'guide' -> ('guide', '')."""
    key, _, anchor = ref.partition("#")
    return key, anchor


def source_ids(pages: dict) -> dict:
    """{key: set of every id in the page's built source}, for pages that have a source."""
    out = {}
    for page in pages["pages"]:
        src = anchors.source_of(page)
        if src is not None and src.exists():
            out[page["key"]] = anchors.all_ids(src.read_text(encoding="utf-8"))
    return out


def check(pages: dict, links: list | None = None) -> list:
    """Problems in links.json: unknown pages or anchors, links within one page, duplicates, empty words."""
    links = load_links() if links is None else links
    known = nav.by_key(pages)
    ids = source_ids(pages)
    problems, seen = [], set()
    for i, link in enumerate(links):
        fk, fa = split(link["from"])
        tk, ta = split(link["to"])
        where = f"links.json #{i} ({link['from']} -> {link['to']})"
        if fk not in known or tk not in known:
            problems.append(f"{where}: unknown page")
            continue
        if fk == tk:
            problems.append(f"{where}: a see-also link stays on one page")
        if not fa or fa not in ids.get(fk, set()):
            problems.append(f"{where}: source anchor not found in {known[fk]['source']}")
        if ta and ta not in ids.get(tk, set()):
            problems.append(f"{where}: target anchor not found in {known[tk]['source']}")
        if known[tk].get("link_only"):
            problems.append(f"{where}: target is a link-only page")
        if not link.get("text", "").strip() or not link.get("why", "").strip():
            problems.append(f"{where}: text and why are both required")
        pair = (link["from"], link["to"])
        if pair in seen:
            problems.append(f"{where}: duplicate")
        seen.add(pair)
    return problems


def boxes_for(key: str, pages: dict, joined: set, root: str, links: list | None = None) -> dict:
    """{source anchor id: see-also box HTML} for page `key`, links in links.json order."""
    links = load_links() if links is None else links
    known = nav.by_key(pages)
    grouped: dict[str, list] = {}
    for link in links:
        fk, fa = split(link["from"])
        if fk != key:
            continue
        tk, ta = split(link["to"])
        attrs = nav.link_attrs(known[tk], ta, joined, root)
        grouped.setdefault(fa, []).append((attrs, link["text"], link["why"]))
    return {anchor: nav.see_also_html(items) for anchor, items in grouped.items()}


def insert(html: str, key: str, pages: dict, joined: set, root: str, links: list | None = None) -> tuple[str, int]:
    """Insert the see-also boxes of page `key` at the end of their sections. Returns (html, number of boxes).
    Boxes whose sections end at the same place are put together in links.json order."""
    boxes = boxes_for(key, pages, joined, root, links)
    if not boxes:
        return html, 0
    found = {a["id"]: a for a in anchors.scan(html)}
    missing = [a for a in boxes if a not in found]
    if missing:
        raise SystemExit(f"see_also.py: {key}: anchors missing in the built page: {missing}")
    at: dict[int, list] = {}
    for anchor, box in boxes.items():
        at.setdefault(found[anchor]["section_end"], []).append(box)
    for offset in sorted(at, reverse=True):
        html = html[:offset] + "\n".join(at[offset]) + "\n" + html[offset:]
    return html, len(boxes)


# En and em dash, exclamation mark, geometric shapes (play and pause glyphs), symbols and dingbats, emoji.
BANNED = re.compile("[\u2013\u2014!\u25a0-\u25ff\u2600-\u27bf\U0001f300-\U0001faff]|\uc544\ub2c8\ub77c")


def copy_problems(text: str, where: str, sentences: bool = False) -> list:
    """The copy rules on Korean text the kit adds: no en or em dash, no exclamation mark, no glyph or emoji,
    no "not A but B" construction. With sentences=True, every sentence ends in the polite declarative form."""
    out = [f"{where}: banned {m.group(0)!r}" for m in BANNED.finditer(text)]
    if sentences:
        out.extend(f"{where}: sentence not in the polite style: {s!r}"
                   for s in re.split(r"(?<=[.])\s+", text.strip())
                   if s and not re.search(r"(\ub2c8\ub2e4|\uc138\uc694)\.$", s))
    return out


def main() -> None:
    pages = anchors.load_pages()
    links = load_links()
    problems = check(pages, links)
    for i, link in enumerate(links):
        problems += copy_problems(link["text"], f"links.json #{i} text")
        problems += copy_problems(link["why"], f"links.json #{i} why", sentences=True)
    counts: dict[str, int] = {}
    for link in links:
        counts[split(link["from"])[0]] = counts.get(split(link["from"])[0], 0) + 1
    print("links leaving each page: " + ", ".join(f"{k} {v}" for k, v in counts.items()))
    if problems:
        print("\n".join(problems))
        sys.exit(1)
    print(f"OK: {len(links)} links")


if __name__ == "__main__":
    main()
