"""The boxes "바깥 참고: HB Robotics Knowledge Base": links from sections of our pages to the HB Robotics Knowledge
Base (KB), an outside collection of short English articles for ROS 2 robot builders (https://wimblerobotics.github.io/).

SP/hbkb/links.json holds the links (stage kb:map of the run hbkb, 2026-12-10; checked again in check:ours): from is
<page key>#<anchor id> of our section, kb the KB page's path, url its address, text the KB page's title as the KB gives
it, why one or two Korean sentences of our own on what the reader gets there, note an optional Korean line on where the
KB's setting differs from the course. This module checks them against SP/hbkb/kb_pages.json (the committed list of KB
pages; the git-ignored local copy hbkb/web is never needed) and against the pages' anchors, and inserts one box at the
end of each source section when build_site.py wraps a page. Page sources stay free of site-only markup, as with the
see-also boxes (see_also.py). build_site.py inserts the see-also boxes first, so where a section has both, the
see-also box comes first and this box follows it.

Every KB link opens in a new tab (target _blank, rel noopener). The box ends with a line that names the KB as an
outside, secondary source and links the chapter's reading map on the site page hbkb.

python kb_refs.py   checks hbkb/links.json and prints how many boxes and links each page gets; the last line is OK.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import anchors
import nav
import see_also

HERE = Path(__file__).resolve().parent
SP = HERE.parent
KB = SP / "hbkb"
KB_BASE = "https://wimblerobotics.github.io/"
KB_PAGE = "hbkb"  # the site page with the term standard and the reading map by chapter (anchors m-<page key>)

# Korean words the learner reads (test_site.py checks them against the copy rules).
WORDS = {
    "heading": "바깥 참고: HB Robotics Knowledge Base",
    "out": "영어, 새 탭",
    "foot": "영어로 쓴 바깥 글 모음입니다. 이 페이지의 내용은 수업 자료에서 왔고, 이 글들은 더 읽을 거리입니다.",
    "map": "용어 기준과 이 페이지의 읽기 지도",
}

CSS = """
/* KB boxes (SP/site/kb_refs.py): links to the HB Robotics Knowledge Base at the end of a section. Scoped to .skb and
   reset to the browser defaults like the see-also box (.salso), with a plain rule instead of the accent bar so the
   two boxes read apart. */
.skb,.skb *{all:revert;box-sizing:border-box}
.skb{display:block;margin:12px 0 6px;padding:10px 14px;border:1px solid var(--snav-rule);border-left:3px solid var(--snav-muted);
  background:var(--snav-soft);color:var(--snav-ink);border-radius:0 8px 8px 0;max-width:72ch;
  font:14px/1.6 "IBM Plex Sans KR","Apple SD Gothic Neo","Malgun Gothic",system-ui,-apple-system,sans-serif;
  word-break:keep-all;overflow-wrap:anywhere;text-align:left;clear:both}
.skb .skb-h{display:block;margin:0 0 6px;font-size:13px;font-weight:700;color:var(--snav-ink)}
.skb .skb-list{display:block;list-style:none;margin:0;padding:0;max-width:none}
.skb .skb-item{display:block;margin:0 0 8px;padding:0;max-width:none}
.skb .skb-item:last-child{margin-bottom:0}
.skb .skb-a{color:var(--snav-accent);font-weight:600;text-decoration:underline;text-underline-offset:2px}
.skb .skb-a:focus-visible,.skb .skb-map:focus-visible{outline:2px solid var(--snav-accent);outline-offset:2px;border-radius:3px}
.skb .skb-out{display:inline-block;margin-left:6px;font-size:12px;font-weight:600;font-style:normal;
  color:var(--snav-muted);border:1px solid var(--snav-rule);border-radius:4px;padding:0 4px;line-height:1.4;
  text-decoration:none;vertical-align:1px}
.skb .skb-why{display:block;margin:2px 0 0;color:var(--snav-ink);font-size:13px}
.skb .skb-note{display:block;margin:2px 0 0;color:var(--snav-muted);font-size:13px}
.skb .skb-foot{display:block;margin:8px 0 0;padding:6px 0 0;border-top:1px solid var(--snav-rule);
  color:var(--snav-muted);font-size:12.5px}
.skb .skb-map{color:var(--snav-accent);text-decoration:underline;text-underline-offset:2px}
.skb a:not(.site-out) > .snav-out{display:none}
"""


def load() -> dict:
    return json.loads((KB / "links.json").read_text(encoding="utf-8"))


def load_links() -> list:
    return load()["links"]


def kb_pages() -> dict:
    """{path: page record} of every KB page (SP/hbkb/kb_pages.json)."""
    data = json.loads((KB / "kb_pages.json").read_text(encoding="utf-8"))
    return {p["path"]: p for p in data["pages"]}


def check(pages: dict, links: list | None = None) -> list:
    """Problems in hbkb/links.json: unknown or unjoined pages, missing anchors, KB pages that kb_pages.json does not
    list, a url or title that differs from it, pairs twice, empty or rule-breaking Korean."""
    links = load_links() if links is None else links
    known = nav.by_key(pages)
    ids = see_also.source_ids(pages)
    kb = kb_pages()
    problems, seen = [], set()
    if KB_PAGE not in known or not known[KB_PAGE].get("joined"):
        problems.append(f"pages.json: the page {KB_PAGE} is missing or not joined")
    for i, link in enumerate(links):
        where = f"hbkb/links.json #{i} ({link.get('from')} -> {link.get('kb')})"
        fk, fa = see_also.split(link["from"])
        if fk not in known or not nav.in_site(known[fk]):
            problems.append(f"{where}: unknown page or a page without a site copy")
            continue
        if not known[fk].get("joined"):
            problems.append(f"{where}: page {fk} has not joined the site")
        if not fa or fa not in ids.get(fk, set()):
            problems.append(f"{where}: source anchor not found in {known[fk]['source']}")
        record = kb.get(link["kb"])
        if record is None:
            problems.append(f"{where}: KB page not in hbkb/kb_pages.json")
        else:
            if link["url"] != record["url"] or link["url"] != KB_BASE + link["kb"]:
                problems.append(f"{where}: url differs from kb_pages.json")
            if link["text"] != record["title"]:
                problems.append(f"{where}: text is not the KB page's title {record['title']!r}")
        if not link.get("text", "").strip() or not link.get("why", "").strip():
            problems.append(f"{where}: text and why are both required")
        problems += see_also.copy_problems(link["text"], f"{where} text")
        problems += see_also.copy_problems(link["why"], f"{where} why", sentences=True)
        if link.get("note", "").strip():
            problems += see_also.copy_problems(link["note"], f"{where} note", sentences=True)
        pair = (link["from"], link["kb"])
        if pair in seen:
            problems.append(f"{where}: duplicate")
        seen.add(pair)
    return problems


def sections_of(key: str, links: list | None = None) -> dict:
    """{source anchor id: [links]} for page `key`, in links.json order."""
    links = load_links() if links is None else links
    grouped: dict[str, list] = {}
    for link in links:
        fk, fa = see_also.split(link["from"])
        if fk == key:
            grouped.setdefault(fa, []).append(link)
    return grouped


def box_html(anchor: str, items: list, map_attrs: str) -> str:
    """One box: the KB titles (new tab), our why and note, and the closing line with the link to the reading map."""
    esc = nav.esc
    lis = []
    for link in items:
        note = f'<span class="skb-note">{esc(link["note"])}</span>' if link.get("note", "").strip() else ""
        lis.append(f'<li class="skb-item"><a class="skb-a" href="{esc(link["url"])}" target="_blank" rel="noopener" '
                   f'lang="en">{esc(link["text"])}</a><span class="skb-out">{esc(WORDS["out"])}</span>'
                   f'<span class="skb-why">{esc(link["why"])}</span>{note}</li>')
    return (f'<aside class="skb" aria-label="{esc(WORDS["heading"])}" data-kb-from="{esc(anchor)}">'
            f'<p class="skb-h">{esc(WORDS["heading"])}</p><ul class="skb-list">{"".join(lis)}</ul>'
            f'<p class="skb-foot">{esc(WORDS["foot"])} <a {nav._merge_class(map_attrs, "skb-map")}>'
            f'{esc(WORDS["map"])}<span class="snav-out">{esc(nav.WORDS["out"])}</span></a></p></aside>')


def boxes_for(key: str, pages: dict, joined: set, root: str, links: list | None = None) -> dict:
    """{source anchor id: box HTML} for page `key`."""
    known = nav.by_key(pages)
    grouped = sections_of(key, links)
    if not grouped:
        return {}
    map_attrs = nav.link_attrs(known[KB_PAGE], f"m-{key}", joined, root)
    return {anchor: box_html(anchor, items, map_attrs) for anchor, items in grouped.items()}


def insert(html: str, key: str, pages: dict, joined: set, root: str, links: list | None = None) -> tuple[str, int]:
    """Insert the KB boxes of page `key` at the end of their sections. Returns (html, number of boxes). Called after
    see_also.insert: a see-also box already sits at the end of its section, so the section now ends after it, and a
    KB box of the same section follows it. Boxes whose sections end at the same place keep links.json order."""
    boxes = boxes_for(key, pages, joined, root, links)
    if not boxes:
        return html, 0
    found = {a["id"]: a for a in anchors.scan(html)}
    missing = [a for a in boxes if a not in found]
    if missing:
        raise SystemExit(f"kb_refs.py: {key}: anchors missing in the built page: {missing}")
    at: dict[int, list] = {}
    for anchor, box in boxes.items():
        at.setdefault(found[anchor]["section_end"], []).append(box)
    for offset in sorted(at, reverse=True):
        html = html[:offset] + "\n".join(at[offset]) + "\n" + html[offset:]
    return html, len(boxes)


def main() -> None:
    pages = anchors.load_pages()
    links = load_links()
    problems = check(pages, links)
    for k, v in WORDS.items():
        problems += see_also.copy_problems(v, f"kb_refs.WORDS[{k}]", sentences=k == "foot")
    counts: dict[str, list] = {}
    for link in links:
        fk, fa = see_also.split(link["from"])
        counts.setdefault(fk, [set(), 0])
        counts[fk][0].add(fa)
        counts[fk][1] += 1
    print("KB boxes (links) per page: " + ", ".join(f"{k} {len(v[0])} ({v[1]})" for k, v in counts.items()))
    if problems:
        print("\n".join(problems))
        sys.exit(1)
    print(f"OK: {len(links)} links in {sum(len(v[0]) for v in counts.values())} boxes on {len(counts)} pages")


if __name__ == "__main__":
    main()
