"""Check the built page hbkb/out/hbkb.html against the data it was built from.

python test_page.py [page.html]   last line ALL CHECKS PASSED (exit 1 and the failures otherwise); the page defaults to ../out/hbkb.html

The checks recompute every count from hbkb/terms.json, hbkb/links.json, hbkb/kb_pages.json, hbkb/digest/*.json and
page/content/lines.json on their own (they do not import build.py) and compare them with the page: the document's
frame and sections, the term tables (rows, order, marks, links), the reading map (lists and box counts), the list of
every KB page (one entry each, its links back to our sections), every number marked with data-count, the links (KB
paths, our pages and anchors, new tabs for outside links, same-page targets) and the site's copy rules on the text.
Standard library only.
"""

from __future__ import annotations

import html
import json
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True

HERE = Path(__file__).resolve().parent
KB = HERE.parent
SP = KB.parent
SITE = SP / "site"
PAGE = KB / "out" / "hbkb.html"
KB_BASE = "https://wimblerobotics.github.io/"
TITLE = "HB Robotics Knowledge Base: 용어 기준과 읽기 지도"
MAX_BYTES = 700 * 1024

sys.path.insert(0, str(SITE))
import see_also  # noqa: E402  (copy_problems: the site's copy rules)

FAILS: list[str] = []


def check(ok: bool, what: str) -> None:
    if not ok:
        FAILS.append(what)


def load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def block(page: str, start: str, end_tag: str = "</div>") -> str:
    """The text from `start` to the first `end_tag` after it ('' when `start` is missing)."""
    i = page.find(start)
    if i < 0:
        return ""
    j = page.find(end_tag, i)
    return page[i:j + len(end_tag)]


def plain(fragment: str) -> str:
    """The text of an HTML fragment without its tags (a date sits in <span class="nw">)."""
    return html.unescape(re.sub(r"<[^>]+>", "", fragment))


def hrefs(fragment: str) -> list[str]:
    return [html.unescape(h) for h in re.findall(r'<a [^>]*href="([^"]*)"', fragment)]


def main() -> int:
    page = (Path(sys.argv[1]) if len(sys.argv) > 1 else PAGE).read_text(encoding="utf-8")
    terms = load(KB / "terms.json")
    links = load(KB / "links.json")
    kb_pages = {p["path"]: p for p in load(KB / "kb_pages.json")["pages"]}
    digests = [load(KB / "digest" / f"{n}.json") for n in ("nav-a", "nav-b", "hw", "sw")]
    digest = {p["path"]: p for d in digests for p in d["pages"]}
    lines = load(HERE / "content" / "lines.json")["lines"]
    site_pages = load(SITE / "pages.json")
    by_key = {p["key"]: p for p in site_pages["pages"]}
    anchors = {k: {a["id"] for a in v["anchors"]} for k, v in load(SITE / "anchors.json").items()}
    kb_urls = {p["url"] for p in kb_pages.values()}

    def address(key: str, anchor: str = "") -> str:
        url = by_key[key]["url"]
        return url if not anchor else url + ("/" if "#" in url else "#") + anchor

    # 1. The document.
    check(page.startswith("<!doctype html>\n<html lang=\"ko\">"), "the page does not start with the doctype and <html lang=\"ko\">")
    check(f"<title>{TITLE}</title>" in page, "the title element is missing or differs")
    check(page.rstrip().endswith("</body>\n</html>"), "the page does not end with </body></html>")
    check(page.count("<main>") == 1 and page.count("</main>") == 1, "the page needs exactly one <main>")
    check(len(page.encode("utf-8")) <= MAX_BYTES, f"the page is over {MAX_BYTES:,} bytes")
    check("{{" not in page, "an unfilled {{mark}} is left")
    h2 = re.findall(r'<h2 id="([^"]+)"', page)
    check(h2 == ["intro", "terms", "map", "roadmap", "all", "method"], f"sections are {h2}")
    roadmap = load(KB / "roadmap.json")
    lesson = {k: roadmap["lesson"].format(id=k) for k in roadmap["lessons"]}
    lesson_of = {en: k for k, ens in roadmap["terms"].items() for en in ens}
    check("mathjax" not in page.lower(), "the page loads MathJax but has no formulas")

    # 2. Ids and same-page links.
    ids = re.findall(r'\sid="([^"]+)"', page)
    check(len(ids) == len(set(ids)), "duplicate ids: " + ", ".join(sorted({i for i in ids if ids.count(i) > 1})))
    for target in set(re.findall(r'href="#([^"]*)"', page)):
        check(target in ids, f"same-page link #{target} has no target")
    toc = block(page, '<ol id="toc-list">', "</ol>")
    toc_ids = re.findall(r'href="#([^"]+)"', toc)
    check(len(toc_ids) == 6 + len(terms["families"]) + len(links["chapters"]) + 8, f"the contents list has {len(toc_ids)} entries")

    # 3. The term tables.
    all_rows = re.findall(r'<tr id="term-', page)
    n_terms = sum(len(f["terms"]) for f in terms["families"])
    check(len(all_rows) == n_terms, f"{len(all_rows)} term rows for {n_terms} terms")
    for f in terms["families"]:
        fam = block(page, f'<h3 id="t-{f["key"]}">', "</table>")
        check(bool(fam), f"family {f['key']} has no section")
        rows = re.findall(r'<tr id="term-[^"]*">(.*?)</tr>', fam, flags=re.DOTALL)
        check(len(rows) == len(f["terms"]), f"family {f['key']}: {len(rows)} rows for {len(f['terms'])} terms")
        for row, e in zip(rows, f["terms"], strict=False):
            en = re.search(r'<b lang="en">(.*?)</b>', row)
            check(en is not None and html.unescape(en.group(1)) == e["en"], f"family {f['key']}: row for {e['en']!r} out of order")
            check(("class=\"nb\"" in row) == (not e["ours"]), f"term {e['en']}: the not-used mark does not match ours")
            check(("다른 말:" in row) == bool(e["ko_variants"]), f"term {e['en']}: the Korean variants do not match")
            cells = re.findall(r"<td[^>]*>(.*?)</td>", row, flags=re.DOTALL)
            check(len(cells) == 5, f"term {e['en']}: {len(cells)} cells")
            if len(cells) == 5:
                check(hrefs(cells[4]) == [KB_BASE + p for p in e["kb"]] + ([lesson[lesson_of[e["en"]]]] if e["en"] in lesson_of else []),
                      f"term {e['en']}: the links to read differ")
                check(hrefs(cells[3]) == [address(o["page"], o["id"]) for o in e["ours"]], f"term {e['en']}: our links differ")
                check(plain(cells[2]).count(e["gloss_ko"]) == 1, f"term {e['en']}: the gloss is missing")
    check(page.count('class="nb"') == sum(1 for f in terms["families"] for e in f["terms"] if not e["ours"]),
          "the number of not-used marks differs")

    # The Robotics Roadmap: every lesson of the map once a chapter names it, with our line; every address has the one form.
    check(set(lesson_of) <= {e["en"] for f in terms["families"] for e in f["terms"]}, "roadmap.json names a term that terms.json does not have")
    table = block(page, '<table class="roadmap">', "</table>")
    ours = {k: address(*v.split("#")) for k, v in roadmap["ours"].items()}
    check(set(ours) <= set(lesson), "roadmap.json: ours names an unknown lesson")
    check(hrefs(table) == [u for c in roadmap["chapters"] for u in ([address(c["page"])] if c["page"] else [])
                           + [x for k in c["lessons"] for x in ([lesson[k], ours[k]] if k in ours else [lesson[k]])]],
          "the roadmap's table: links differ")
    check({k for c in roadmap["chapters"] for k in c["lessons"]} == set(lesson), "roadmap.json: a lesson without a chapter")
    for k, item in roadmap["lessons"].items():
        check(item["ko"] in plain(table), f"roadmap lesson {k}: the line is missing")

    # 4. The reading map.
    for key, items in links["chapters"].items():
        chap = block(page, f'<h3 id="m-{key}">', '<div class="chap">') or block(page, f'<h3 id="m-{key}">', "</section>")
        check(bool(chap), f"chapter {key} has no section of the reading map")
        read = block(chap, '<ol class="read">', "</ol>")
        check(re.findall(r'<li><a href="([^"]+)"', read) == [KB_BASE + it["kb"] for it in items],
              f"chapter {key}: the reading list differs from links.json")
        for it in items:
            check(plain(read).count(it["why"]) == 1, f"chapter {key}: the sentence for {it['kb']} is missing")
        if not items:
            check(links["chapters_empty"][key] in plain(chap), f"chapter {key}: the reason for no list is missing")
        own = [x for x in links["links"] if x["from"].split("#")[0] == key]
        boxes = block(chap, '<ul class="boxes">', "</ul>")
        check(len(re.findall(r"<li>", boxes)) == len({x["from"] for x in own}), f"chapter {key}: box list length")
        for x in own:
            fk, _, fa = x["from"].partition("#")
            check(address(fk, fa) in hrefs(boxes) and KB_BASE + x["kb"] in hrefs(boxes), f"chapter {key}: box {x['from']} -> {x['kb']} missing")

    # 5. Every KB page once, in its section, with the links that point to it.
    entries = re.findall(r'<li id="kb-[^"]*"><p class="kt"><a href="([^"]+)"', page)
    check(len(entries) == len(kb_pages), f"{len(entries)} KB entries for {len(kb_pages)} pages")
    check(sorted(entries) == sorted(kb_urls), "the KB entries are not exactly the KB pages")
    sections = {"foundations", "navigation", "perception", "hardware", "software", "devops", "notes"}
    for sec in sections:
        part = block(page, f'<h3 id="k-{sec}">', "</ol>")
        got = re.findall(r'<li id="kb-[^"]*"><p class="kt"><a href="([^"]+)"', part)
        want = sorted(p["url"] for p in kb_pages.values() if p["section"] == sec)
        check(sorted(got) == want, f"KB section {sec}: {len(got)} entries for {len(want)} pages")
    other = block(page, '<h3 id="k-other">', "</ol>")
    got = re.findall(r'<li id="kb-[^"]*"><p class="kt"><a href="([^"]+)"', other)
    check(sorted(got) == sorted(p["url"] for p in kb_pages.values() if p["section"] not in sections), "the closing list differs")
    entry_html = {}
    for m in re.finditer(r'<li id="kb-[^"]*"><p class="kt"><a href="([^"]+)".*?</li>', page, flags=re.DOTALL):
        entry_html[m.group(1)] = m.group(0)
    for x in links["links"]:
        fk, _, fa = x["from"].partition("#")
        check(address(fk, fa) in hrefs(entry_html.get(KB_BASE + x["kb"], "")), f"entry of {x['kb']} lacks the link from {x['from']}")
    for path, text in lines.items():
        check(path in kb_pages, f"lines.json: {path!r} is not a KB page")
        check(text in plain(entry_html.get(KB_BASE + path, "")), f"entry of {path!r} lacks its one-line summary")

    # 5b. Every KB page read by one reader (the page itself says it in words, without the readers' table since 2026-12-22).
    read_paths = [p["path"] for dg in digests for p in dg["pages"]]
    check(len(read_paths) == len(set(read_paths)) and set(read_paths) == set(kb_pages), "the four digests do not cover every KB page once")
    check("read:" not in page and "check:" not in plain(page), "a name of a working stage is on the page")

    # 6. The numbers.
    link_list = links["links"]
    listed = [p for p in kb_pages.values() if p["section"] in sections]
    sourced = [p for p in digest.values() if (p.get("source") or {}).get("url")]
    want = {
        "kb_pages": len(kb_pages), "kb_chars": sum(p["chars"] for p in kb_pages.values()),
        "terms": n_terms, "families": len(terms["families"]),
        "families_kb": sum(f["from"] == "kb" for f in terms["families"]),
        "families_ours": sum(f["from"] == "ours" for f in terms["families"]),
        "terms_ours": sum(bool(e["ours"]) for f in terms["families"] for e in f["terms"]),
        "roadmap_lessons": roadmap["lessons_all"], "roadmap_terms": len(lesson_of), "roadmap_map": len(lesson),
        "roadmap_ours": len(roadmap["ours"]),
        "terms_not_ours": sum(not e["ours"] for f in terms["families"] for e in f["terms"]),
        "variants": sum(bool(e["ko_variants"]) for f in terms["families"] for e in f["terms"]),
        "not_ours": terms["not_ours"]["count"],
        "links": len(link_list), "link_sections": len({x["from"] for x in link_list}),
        "link_pages": len({x["from"].split("#")[0] for x in link_list}),
        "links_with_note": sum(bool(x["note"]) for x in link_list),
        "chapters_with_lists": sum(bool(v) for v in links["chapters"].values()),
        "listed": len(listed), "others": len(kb_pages) - len(listed), "lines_fixed": len(lines),
        "doubts": sum(len(p["doubts"]) for p in digest.values()),
        "doubt_pages": sum(bool(p["doubts"]) for p in digest.values()),
        "sourced": len(sourced),
        "sourced_skills": sum("/wimblerobotics/ros2-copilot-skills/" in p["source"]["url"] for p in sourced),
    }
    for f in terms["families"]:
        want["family-" + f["key"]] = len(f["terms"])
    for key, items in links["chapters"].items():
        own = [x for x in link_list if x["from"].split("#")[0] == key]
        want["boxes-" + key] = len({x["from"] for x in own})
        want["boxlinks-" + key] = len(own)
        if items:
            want["chapter-" + key] = len(items)
    for sec in sections:
        want["section-" + sec] = sum(p["section"] == sec for p in kb_pages.values())
    want["section-other"] = want["others"]
    seen: dict[str, set] = {}
    for name, value in re.findall(r'data-count="([^"]+)">([^<]*)<', page):
        seen.setdefault(name, set()).add(int(value.replace(",", "")))
    for name, values in seen.items():
        check(name in want, f"data-count {name!r} is not a known number")
        if name in want:
            check(values == {want[name]}, f"data-count {name}: page {sorted(values)}, data {want[name]}")
    for name in want:
        check(name in seen, f"the number {name} ({want[name]}) is not on the page")

    # 7. Links.
    for m in re.finditer(r"<a\s([^>]*)>", page):
        attrs = m.group(1)
        href = re.search(r'href="([^"]*)"', attrs)
        if not href:
            FAILS.append(f"a link without href: <a {attrs}>")
            continue
        url = html.unescape(href.group(1))
        if url.startswith("#"):
            continue
        check('target="_blank"' in attrs and 'rel="noopener"' in attrs, f"outside link without a new tab: {url}")
        if url.startswith(KB_BASE):
            check(url in kb_urls, f"KB link to a page not in kb_pages.json: {url}")
            continue
        if url in lesson.values() or url in (roadmap["site"], roadmap["repo"]):
            continue
        hit = None
        for key, p in sorted(by_key.items(), key=lambda kv: -len(kv[1]["url"])):
            base = p["url"]
            if url == base:
                hit = (key, "")
                break
            if url.startswith(base + ("/" if "#" in base else "#")):
                hit = (key, url[len(base) + 1:])
                break
        check(hit is not None, f"a link that is neither a KB page nor one of our pages: {url}")
        if hit:
            key, anchor = hit
            check(by_key[key].get("joined") is True, f"link to page {key}, which has not joined the site")
            check(not anchor or anchor in anchors.get(key, set()), f"link to {key}#{anchor}, which is not in anchors.json")

    # 8. The copy rules on the visible text.
    body = re.sub(r"<(script|style)\b[^>]*>.*?</\1\s*>", " ", page, flags=re.DOTALL | re.IGNORECASE)
    visible = html.unescape(re.sub(r"<[^>]+>", " ", body))
    FAILS.extend(see_also.copy_problems(visible, "visible text"))

    if FAILS:
        print("\n".join(FAILS))
        print(f"{len(FAILS)} FAILED")
        return 1
    print(f"checked: {n_terms} term rows, {len(links['chapters'])} chapters, {len(entries)} KB entries, "
          f"{len(link_list)} links, {len(seen)} named numbers")
    print("ALL CHECKS PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
