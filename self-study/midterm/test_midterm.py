"""Static checks of the midterm pages in out/ (build.py writes them). Last line: ALL CHECKS PASSED.

python test_midterm.py

- out/ is what build.py makes now from the content files (a stale page fails).
- Every question once, on its page, in order, with four options and its fold closed; the chapter headings
  c<book>-<chapter> and their contents entries.
- Every link resolves: ids within the page, site pages and their anchors (SP/site/anchors.json, or the midterm
  pages' own ids), slide pages (SP/decks/data), manuscript files and anchors (data/sources.json), Python docs
  under /3.14/ only.
- No format leftovers in the text ("[site:", "##", "판정:", "출처:", fences) and no local paths.
- The Korean outside the PDF's own text (elements of class pdf) has no en or em dash, no exclamation mark and no
  emoji; code, preformatted text and TeX are left out of that check.
Stdlib only.
"""

from __future__ import annotations

import re
import sys
from html.parser import HTMLParser
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import build  # noqa: E402

FAILS: list[str] = []
CHECKS = 0


def ok(cond: bool, what: str) -> bool:
    global CHECKS
    CHECKS += 1
    if not cond:
        FAILS.append(what)
    return cond


VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track", "wbr"}


class Node:
    def __init__(self, tag, attrs, parent):
        self.tag, self.attrs, self.parent, self.children = tag, dict(attrs), parent, []

    def classes(self):
        return (self.attrs.get("class") or "").split()

    def iter(self):
        yield self
        for c in self.children:
            if isinstance(c, Node):
                yield from c.iter()

    def text(self, skip=lambda n: False):
        out = []
        for c in self.children:
            if isinstance(c, Node):
                if not skip(c):
                    out.append(c.text(skip))
            else:
                out.append(c)
        return "".join(out)


class Tree(HTMLParser):
    def __init__(self, text):
        super().__init__(convert_charrefs=True)
        self.root = Node("#root", {}, None)
        self.cur = self.root
        self.errors = []
        self.feed(text)
        self.close()

    def handle_starttag(self, tag, attrs):
        node = Node(tag, attrs, self.cur)
        self.cur.children.append(node)
        if tag not in VOID:
            self.cur = node

    def handle_endtag(self, tag):
        n = self.cur
        while n is not None and n.tag != tag:
            n = n.parent
        if n is None:
            self.errors.append(f"stray </{tag}>")
            return
        if n is not self.cur:
            self.errors.append(f"</{tag}> closes open <{self.cur.tag}>")
        self.cur = n.parent

    def handle_data(self, data):
        self.cur.children.append(data)


def main() -> int:
    data, metas, parts, targets, questions, _total = build.load()
    ok(not build.PROBLEMS.items, "build.py finds format errors: " + "; ".join(build.PROBLEMS.items[:5]))
    fresh = {}
    for key, fname, part_id, lo, hi, short, title in build.QUESTION_PAGES:
        fresh[fname] = build.question_page(key, part_id, lo, hi, title, short, questions, metas, parts, targets)
    fresh[build.PAGES[0][1]] = build.overview_page(questions, metas, parts, data, targets)
    for fname, text in fresh.items():
        path = build.OUT / fname
        ok(path.exists() and path.read_text(encoding="utf-8") == text, f"out/{fname} is not what build.py makes now")

    trees, ids = {}, {}
    for key, fname, *_ in build.PAGES:
        text = (build.OUT / fname).read_text(encoding="utf-8")
        tree = Tree(text)
        ok(not tree.errors, f"{fname}: markup: {tree.errors[:3]}")
        trees[key] = (fname, tree)
        all_ids = [n.attrs["id"] for n in tree.root.iter() if n.attrs.get("id")]
        ok(len(all_ids) == len(set(all_ids)), f"{fname}: repeated ids")
        ids[key] = set(all_ids)

    # questions: once, on their page, in order, four options, fold closed
    seen: dict[int, str] = {}
    for key, fname, part_id, lo, hi, _s, _t in build.QUESTION_PAGES:
        tree = trees[key][1]
        arts = [n for n in tree.root.iter() if n.tag == "article" and "q" in n.classes()]
        nums = [int(a.attrs["id"][1:]) for a in arts]
        ok(nums == list(range(lo, hi + 1)), f"{fname}: questions {nums[:3]}... are not {lo} to {hi} in order")
        for a in arts:
            n = int(a.attrs["id"][1:])
            ok(n not in seen, f"q{n} on {fname} and {seen.get(n)}")
            seen[n] = fname
            buttons = [b for b in a.iter() if b.tag == "button" and "opt" in b.classes()]
            ok([b.attrs.get("data-n") for b in buttons] == ["1", "2", "3", "4"], f"{fname} q{n}: not four options")
            folds = [d for d in a.iter() if d.tag == "details" and "sol" in d.classes()]
            ok(len(folds) == 1 and "open" not in folds[0].attrs, f"{fname} q{n}: the fold is missing or open")
            ok(a.attrs.get("data-answer") in {"0", "1", "2", "3", "4"}, f"{fname} q{n}: data-answer")
            heads = [h.text().strip() for h in a.iter() if h.tag == "h4"]
            ok(heads[:2] == ["핵심", "풀이"] and heads[-1] == "함께 보기", f"{fname} q{n}: sections {heads}")
            for b, opt in zip(buttons, metas[n]["options"]):
                shown = [c for c in b.iter() if "ot" in c.classes()][0].text()
                ok(shown == opt, f"{fname} q{n}: option text differs from questions.json")
            stem = [p for p in a.iter() if p.tag == "p" and "stem" in p.classes()][0].text()
            ok(stem == metas[n]["stem"], f"{fname} q{n}: stem differs from questions.json")
        chapters = sorted({(metas[n]["book"], metas[n]["chapter"]) for n in range(lo, hi + 1)})
        for book, ch in chapters:
            ok(f"c{book}-{ch}" in ids[key], f"{fname}: no chapter heading c{book}-{ch}")
        toc = [a.attrs["href"] for a in tree.root.iter() if a.tag == "a" and a.parent and a.parent.parent
               and a.parent.parent.attrs.get("id") == "toc-list"]
        ok(len(toc) == len(chapters), f"{fname}: contents has {len(toc)} entries for {len(chapters)} chapters")
    ok(sorted(seen) == list(range(1, 301)), "not all 300 questions are on the pages")

    # links
    site_url = targets.site_url
    midterm_keys = {p[0] for p in build.PAGES}
    counts = {"page": 0, "site": 0, "midterm": 0, "book": 0, "docs": 0, "other": 0, "deck": 0}
    book_paths = {b["path"]: b["anchors"] for b in targets.books.values()}
    for key, (fname, tree) in trees.items():
        for n in tree.root.iter():
            if n.tag == "span" and "lab-deck-ref" in n.classes():
                deck, page = n.attrs.get("data-deck"), n.attrs.get("data-deck-page", "0")
                info = targets.decks.get(deck)
                ok(info is not None and 1 <= int(page) <= info["count"], f"{fname}: slide {deck} p{page}")
                ok(f"{int(page)}쪽" in n.text(), f"{fname}: slide link {deck} p{page} does not name its page")
                counts["deck"] += 1
            if n.tag != "a":
                continue
            href = n.attrs.get("href", "")
            if href.startswith("#"):
                ok(href[1:] in ids[key], f"{fname}: no id {href}")
                counts["page"] += 1
            elif href.startswith("https://claude.ai/"):
                hit = None
                if href.startswith(site_url + "#") and href[len(site_url) + 1:].split("/")[0] in midterm_keys:
                    k, _, anchor = href[len(site_url) + 1:].partition("/")
                    ok(k != key, f"{fname}: a link to its own page through the site address: {href}")
                    ok(not anchor or anchor in ids[k], f"{fname}: {href}: no id {anchor} on {k}")
                    counts["midterm"] += 1
                    continue
                for page in sorted(targets.pages["pages"], key=lambda p: -len(p["url"])):
                    base = page["url"]
                    if href == base:
                        hit = (page["key"], "")
                        break
                    if href.startswith(base + ("/" if "#" in base else "#")):
                        hit = (page["key"], href[len(base) + 1:])
                        break
                if ok(hit is not None, f"{fname}: artifact link outside the site: {href}"):
                    ok(targets.site_ok(*hit) is None, f"{fname}: {href}: {targets.site_ok(*hit)}")
                    counts["site"] += 1
            elif href.startswith(build.BOOK_REPO):
                path, _, anchor = href[len(build.BOOK_REPO):].partition("#")
                ok(path in book_paths, f"{fname}: no manuscript {path}")
                ok(not anchor or anchor in book_paths.get(path, set()), f"{fname}: no heading #{anchor} in {path}")
                counts["book"] += 1
            elif href.startswith("https://docs.python.org/"):
                ok(href.startswith(build.DOCS_PREFIX), f"{fname}: Python docs link not under /3.14/: {href}")
                counts["docs"] += 1
            else:
                ok(href.startswith("https://"), f"{fname}: link {href!r}")
                counts["other"] += 1

    # leftovers and style
    def skip_code(n):
        return n.tag in ("script", "style", "code", "pre")

    def skip_pdf(n):
        return skip_code(n) or "pdf" in n.classes()

    leftovers = re.compile(r"\[(?:site|book|deck|q|url):|##|판정:|출처:|```|C:/opt|SP/|R/ch\d")
    banned = re.compile("[\u2013\u2014!\u2600-\u27bf\U0001f300-\U0001faff]")
    math = re.compile(r"\\\(.*?\\\)|\\\[.*?\\\]", re.DOTALL)
    for key, (fname, tree) in trees.items():
        body = [n for n in tree.root.iter() if n.tag == "body"][0]
        visible = body.text(skip_pdf)
        for m in leftovers.finditer(visible):
            ok(False, f"{fname}: format leftover {m.group(0)!r} near {visible[max(0, m.start() - 30):m.end() + 30]!r}")
        prose = math.sub(" ", body.text(skip_pdf))
        for m in banned.finditer(prose):
            ok(False, f"{fname}: banned {m.group(0)!r} near {prose[max(0, m.start() - 40):m.end() + 20]!r}")
        title = [n for n in tree.root.iter() if n.tag == "title"][0].text()
        ok(not banned.search(title), f"{fname}: banned character in the title")

    # overview
    fname, tree = trees["midterm"]
    cells = [a for a in tree.root.iter() if a.tag == "a" and a.parent and a.parent.parent
             and "akey" in a.parent.parent.classes()]
    ok(len(cells) == 300, f"{fname}: answer table has {len(cells)} entries")
    not_ok = [n for n, q in questions.items() if q["head"]["판정"][0] != "맞음"]
    fixes = [li for li in tree.root.iter() if li.tag == "li" and li.parent and "fixes" in li.parent.classes()]
    ok(len(fixes) == len(not_ok), f"{fname}: {len(fixes)} corrections listed, {len(not_ok)} questions not 맞음")

    sizes = ", ".join(f"{fname} {(build.OUT / fname).stat().st_size:,}" for _k, fname, *_ in build.PAGES)
    print(f"pages: {sizes}")
    print("links: " + ", ".join(f"{k} {v}" for k, v in counts.items()))
    if FAILS:
        print("\n".join(FAILS[:60]))
        print(f"{len(FAILS)} of {CHECKS} checks FAILED")
        return 1
    print(f"{CHECKS} checks")
    print("ALL CHECKS PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
