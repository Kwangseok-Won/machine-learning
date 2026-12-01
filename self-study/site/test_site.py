"""Static checks of the site kit and of what build_site.py wrote to out/.

python test_site.py      the last line is "ALL CHECKS PASSED", or the script exits non-zero with the failures.

1. Every relative link, image, script and stylesheet inside out/ points to a file in out/, and every #anchor to an
   id in that file. A link to a page that has not joined yet keeps its site path in data-site-path: that path and
   its anchor must exist in the page's built source, so the link works the day the page joins.
2. No link to the answer key or to the duplicate chapter-4 artifact anywhere in SP/site, SP/linalg or out/
   (checked by hash, see build_site.FORBIDDEN). Every claude.ai artifact link in out/ is a page of pages.json.
3. The navigation bar renders for every page of pages.json that has a copy in the site, and for the guide in its
   external form: one current page, every other page once, the right groups.
4. The copy rules on all Korean text the kit adds (nav.WORDS, pages.json, links.json).
5. links.json is consistent with the pages' anchors; site.json and publish_files.json agree with out/.
6. Unit checks of the helpers: lab rebasing, skeleton stripping, link rewriting, section ends, the nav bar of a
   slide viewer, slide links in lab blocks and slide strips (SP/decks/decks_site.py).
7. Every link to a joined page is a plain site link (relative href, no new tab): a full build_site.py run bakes the
   links to pages that joined after a page's last publish, so no page needs site.json to correct them. The slide
   viewers and the slide checks proper are in SP/decks/test_decks.py.
8. The file-name links of the lab blocks (#code-<file>) land on a code block of their page, and a page with such
   links carries the script that opens the folded block. check_site.js clicks every one in the browser.
"""

from __future__ import annotations

import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

import anchors
import build_site
import nav
import see_also
from build_site import decks_site

HERE = Path(__file__).resolve().parent
SP = HERE.parent
OUT = HERE / "out"
FAILS: list[str] = []
COUNT = {"n": 0}


def ok(cond: bool, what: str) -> None:
    COUNT["n"] += 1
    if not cond:
        FAILS.append(what)


class Refs(HTMLParser):
    """Collect links and resources outside scripts: (tag, attribute, value, all attributes)."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.refs = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        for name in ("href", "src"):
            if name in a and a[name] is not None and tag in ("a", "img", "script", "link", "source", "iframe"):
                self.refs.append((tag, name, a[name], a))


def refs_of(html: str) -> list:
    parser = Refs()
    parser.feed(html)
    return parser.refs


def check_links(pages: dict) -> None:
    known = nav.by_key(pages)
    urls = {p["url"] for p in pages["pages"]}
    source_ids = see_also.source_ids(pages)
    id_cache: dict[Path, set] = {}

    def ids_in(path: Path) -> set:
        if path not in id_cache:
            id_cache[path] = anchors.all_ids(path.read_text(encoding="utf-8"))
        return id_cache[path]

    html_files = sorted(OUT.rglob("*.html"))
    ok(bool(html_files), "out/ has no html file; run build_site.py")
    for f in html_files:
        text = f.read_text(encoding="utf-8")
        rel = f.relative_to(OUT).as_posix()
        for tag, attr, value, a in refs_of(text):
            where = f"{rel}: <{tag} {attr}={value!r}>"
            parts = urlsplit(value)
            if parts.scheme in ("http", "https"):
                if parts.netloc == "claude.ai" and parts.path.startswith("/code/artifact/"):
                    base = f"{parts.scheme}://{parts.netloc}{parts.path}"
                    ok(base in urls, f"{where}: artifact link outside the set")
                    key = a.get("data-site-key")
                    if key and a.get("data-site-path"):
                        path, _, frag = a["data-site-path"].partition("#")
                        ok(path == known[key]["site_path"], f"{where}: data-site-path is not {key}'s site path")
                        ok(not frag or frag in source_ids.get(key, set()),
                           f"{where}: anchor #{frag} not in {key}'s built page")
                continue
            if parts.scheme in ("mailto", "tel", "data", "blob", "javascript"):
                ok(parts.scheme != "javascript", f"{where}: javascript: link")
                continue
            if parts.scheme or parts.netloc:
                continue
            target = f if not parts.path else (f.parent / unquote(parts.path)).resolve()
            ok(target.exists(), f"{where}: no such file in out/")
            if target.exists() and parts.fragment and target.suffix == ".html":
                ok(unquote(parts.fragment) in ids_in(target), f"{where}: no id {parts.fragment!r} in {target.name}")
            if a.get("data-site-key") and a.get("data-site-path"):
                ok(a["data-site-key"] in json.loads((OUT / "site.json").read_text(encoding="utf-8"))["joined"],
                   f"{where}: relative link to a page that is not joined")


def check_forbidden() -> None:
    roots = [HERE, SP / "linalg"]
    for root in roots:
        for f in sorted(root.rglob("*")):
            if f.is_dir() or "__pycache__" in f.parts or f.suffix in (".png", ".gif", ".jpg", ".webp", ".wasm"):
                continue
            try:
                text = f.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                continue
            ok(not build_site.forbidden_hits(text), f"{f}: names a forbidden artifact")


def check_nav(pages: dict) -> None:
    joined = {p["key"] for p in pages["pages"] if p.get("joined")} | {pages["site"]["main"]}
    for page in pages["pages"]:
        if page.get("link_only"):
            continue
        external = bool(page.get("separate"))
        if not nav.in_site(page) and not external:
            continue
        root = "" if page["key"] == pages["site"]["main"] or external else "../"
        bar = nav.nav_html(page["key"], pages, joined, root, external=external)
        where = f"nav of {page['key']}"
        ok(bar.count("<nav ") == 1 and bar.endswith("</nav>"), f"{where}: not one nav element")
        ok(bar.count('aria-current="page"') == 1, f"{where}: current page not marked once")
        ok(nav.esc(page["title"]) in bar, f"{where}: current title missing")
        for group in pages["groups"]:
            ok(f'<p class="snav-gh">{group}</p>' in bar, f"{where}: group {group} missing")
        for other in pages["pages"]:
            if other["key"] == page["key"]:
                continue
            label = nav.esc(other.get("panel") or other["title"])
            ok(bar.count(f">{label}<") == 1, f"{where}: {other['key']} not listed once")
        hrefs = re.findall(r'href="([^"]*)"', bar)
        if external:
            ok(all(h.startswith("https://") for h in hrefs if h != "#"), f"{where}: external nav has a relative link")
            ok('target="_blank"' in bar, f"{where}: external nav links do not open a new tab")
        ok(not build_site.forbidden_hits(bar), f"{where}: forbidden artifact")


def check_copy(pages: dict) -> None:
    sentences = {"note", "list_lede", "deep_missing", "deep_separate"}
    for k, v in nav.WORDS.items():
        for p in see_also.copy_problems(v, f"nav.WORDS[{k}]", sentences=k in sentences):
            ok(False, p)
    for page in pages["pages"]:
        for field in ("title", "label", "panel", "group"):
            if page.get(field):
                for p in see_also.copy_problems(page[field], f"pages.json {page['key']}.{field}"):
                    ok(False, p)
        for p in see_also.copy_problems(page["summary"], f"pages.json {page['key']}.summary", sentences=True):
            ok(False, p)
        ok(all(not re.search("[\uac00-\ud7a3]", w) for w in page["keywords"]), f"pages.json {page['key']}: keywords in English")
    for group in pages["groups"]:
        for p in see_also.copy_problems(group, "pages.json groups"):
            ok(False, p)
    for i, link in enumerate(see_also.load_links()):
        for p in see_also.copy_problems(link["text"], f"links.json #{i} text"):
            ok(False, p)
        for p in see_also.copy_problems(link["why"], f"links.json #{i} why", sentences=True):
            ok(False, p)
    ok(not re.search("[\uac00-\ud7a3]", Path(nav.__file__).read_text(encoding="utf-8").split("WORDS = {")[0]),
       "nav.py: Korean outside the WORDS table")


def check_outputs(pages: dict) -> None:
    for p in see_also.check(pages):
        ok(False, p)
    site = json.loads((OUT / "site.json").read_text(encoding="utf-8"))
    known = nav.by_key(pages)
    for key in site["joined"]:
        ok(key in known and nav.in_site(known[key]), f"site.json: {key} cannot join")
        ok((OUT / known[key]["site_path"]).exists(), f"site.json: {key} joined but out/{known[key]['site_path']} missing")
    marked = {p["key"] for p in pages["pages"] if p.get("joined")}
    ok(set(site["joined"]) == marked | {pages["site"]["main"]}, "site.json and pages.json disagree on joined pages")
    files = json.loads((HERE / "publish_files.json").read_text(encoding="utf-8"))
    on_disk = {f.relative_to(OUT).as_posix() for f in OUT.rglob("*") if f.is_file()} - {"index.html"}
    ok(set(files) == on_disk, "publish_files.json does not list exactly the files in out/ (index.html aside)")
    for path, entry in files.items():
        ok(Path(entry["from"]).exists(), f"publish_files.json: {path}: source missing")
        ok(entry["contentType"] == build_site.content_type(path), f"publish_files.json: {path}: content type")
        if path.endswith(".wasm"):
            ok(entry["contentType"] == "application/wasm", f"{path}: must be application/wasm")
    main = (OUT / "index.html").read_text(encoding="utf-8")
    ok(main.startswith(f"<title>{pages['site']['title']}</title>"), "index.html: the site title is not first")
    ok("<!doctype" not in main[:200].lower(), "index.html: the main page must stay skeleton-free")
    ok(main.count('id="site-nav"') == 1 and main.count('id="site-pages"') == 1, "index.html: nav or page list")
    for f in OUT.rglob("index.html"):
        if f.parent == OUT:
            continue
        text = f.read_text(encoding="utf-8")
        rel = f.relative_to(OUT).as_posix()
        ok(text.startswith("<!doctype html>"), f"{rel}: not a full document")
        head = text[: text.find("<body>")]
        ok('<meta charset="utf-8">' in head and 'name="viewport"' in head, f"{rel}: charset or viewport meta missing")
        ok(nav.THEME_KEY in head, f"{rel}: theme passing missing in the head")
        ok(':root[data-theme="dark"]' in head and "prefers-color-scheme: dark" in head, f"{rel}: dark tokens")
        ok("background:#fff" in head, f"{rel}: explicit body background missing")
        ok(text.count('id="site-nav"') == 1, f"{rel}: nav missing")
        ok(text.rstrip().endswith("</body></html>"), f"{rel}: document not closed")


def check_units(pages: dict) -> None:
    page = '<p>x</p><script>\nLabKit.boot({"base": "lab/", "folder": "04-mujoco-basics"});\n</script>'
    out, n = build_site.rebase_lab(page, 1)
    ok(n == 1 and '"base": "../lab/"' in out, "rebase_lab: base not moved to ../lab/")
    ok(build_site.rebase_lab(page, 0) == (page, 0), "rebase_lab: the main page must keep lab/")
    skel = ('<!doctype html><html><head><meta charset=utf8><meta name=viewport content="x"><style>r</style>'
            '</head><body>\n<title>T</title>\n<p>body</p>\n</body></html>')
    ok(build_site.strip_skeleton(skel) == "<title>T</title>\n<p>body</p>", "strip_skeleton")
    ok(build_site.strip_skeleton("<title>T</title>") == "<title>T</title>", "strip_skeleton: page without skeleton")
    ch4 = nav.by_key(pages)["ch4"]
    html = (f'<a class="x" href="{ch4["url"]}#s13" target="_blank" title="t">a</a>'
            f'<script>var u="{ch4["url"]}";</script>')
    out, n = build_site.rewrite_links(html, pages, {"index", "ch4"}, "../")
    ok(n == 1 and 'href="../ch4/index.html#s13"' in out and 'target=' not in out.split("<script>")[0],
       "rewrite_links: joined page not made relative")
    ok('class="x"' in out and 'title="t"' in out and f'var u="{ch4["url"]}"' in out, "rewrite_links: kept parts")
    out, n = build_site.rewrite_links(html, pages, {"index"}, "../")
    ok(n == 1 and 'class="x site-out"' in out and 'target="_blank"' in out and 'data-site-path="ch4/index.html#s13"' in out,
       "rewrite_links: page not joined must stay standalone with its site path kept")
    sample = ('<section class="chapter"><h2 id="a">A</h2><p>1</p></section><section class="chapter">'
              '<h2 id="b">B</h2><h3 id="b1">B1</h3><p>2</p><h3 id="b2">B2</h3></section>')
    ends = {a["id"]: sample[a["section_end"]:a["section_end"] + 12] for a in anchors.scan(sample)}
    ok(ends["a"].startswith("</section>") and ends["b"].startswith("</section>"), "scan: h2 section ends")
    ok(ends["b1"].startswith('<h3 id="b2"'), "scan: h3 ends at the next h3")
    ok(build_site.forbidden_hits("no ids here") == [], "forbidden_hits on clean text")
    ok(see_also.copy_problems("좋습니다—정말!", "x") != [], "copy rules catch a dash and an exclamation mark")
    ok(see_also.copy_problems("그것은 A가 아니라 B입니다.", "x") != [], "copy rules catch 아니라")
    joined = {p["key"] for p in pages["pages"] if p.get("joined")} | {pages["site"]["main"]}
    bar = nav.nav_html("decks/x", pages, joined, "../../", title="T 슬라이드")
    ok('aria-current="page"' not in bar and "T 슬라이드" in bar and 'data-site-here="decks/x"' in bar
       and 'href="../../index.html"' in bar, "nav_html: the bar of a page outside pages.json")
    records = decks_site.load_records()
    if records:
        rid = next(iter(records))
        span = f'<p><span class="lab-deck-ref" data-deck="{rid}" data-deck-page="2">s</span></p>'
        out, n = decks_site.link_lab_refs(span, "../", records)
        link = f'<a class="lab-deck-ref" href="../decks/{rid}/index.html#p2"'
        ok(n == 1 and link in out and out.endswith(">s</a></p>"),
           "link_lab_refs: a slide reference did not become a link")
        bad = span.replace('data-deck-page="2"', 'data-deck-page="9999"')
        ok(decks_site.link_lab_refs(bad, "../", records) == (bad, 0),
           "link_lab_refs: a page outside the deck must stay text")
    ok(decks_site.ranges([3, 16, 29], 40) == [(3, 15), (16, 28), (29, 40)], "decks_site.ranges")
    if "ch4" in joined and records:
        # The chapter-4 sessions 13 to 18: a strip goes right after each heading's "where" line.
        sample = "".join(f'<h2 id="s{n}">S</h2><p class="where">w{n}</p><p>body {n}</p>' for n in range(13, 19))
        out, n = decks_site.insert_strips(sample, "ch4", "../")
        ok(n == 8 and '<p class="where">w16</p>\n<aside class="sslide"' in out and out.count("</aside><p>body") == 6,
           "insert_strips: strips not under the session headings")
        first16 = out.find("<aside", out.find('id="s16"'))
        ok('data-deck="mujoco" data-session="16"' in out[first16:first16 + 200],
           "insert_strips: the page's own deck must come first")


def check_plain_links(pages: dict) -> None:
    """No link in out/ opens a joined page at its standalone url; every link to it is a relative site link."""
    joined = set(json.loads((OUT / "site.json").read_text(encoding="utf-8"))["joined"])
    standalone = {p["url"]: p["key"] for p in pages["pages"] if p["key"] in joined and nav.in_site(p)}
    count = 0
    for f in sorted(OUT.rglob("*.html")):
        rel = f.relative_to(OUT).as_posix()
        for tag, _attr, value, a in refs_of(f.read_text(encoding="utf-8")):
            if tag != "a":
                continue
            base = value.split("#", 1)[0]
            ok(base not in standalone,
               f"{rel}: <a href={value!r}> opens joined page {standalone.get(base)} at its standalone url")
            key = a.get("data-site-key")
            if key in standalone.values():
                count += 1
                ok(not urlsplit(value).scheme and a.get("target") is None and "site-out" not in (a.get("class") or ""),
                   f"{rel}: link to joined page {key} is not a plain site link ({value})")
    ok(count > 300, f"only {count} links to joined pages checked")


CODE_LINK = re.compile(r'<a href="#(code-[^"]+)"')
CODE_BLOCK = re.compile(r'<div class="code"[^>]*? id="(code-[^"]+)"')
# The page script that opens a folded code block: it looks up the link's target, takes the <details> inside a
# .code block and opens it. The chapter page scripts (R/<chapter>/page/page.js) all carry these two lines.
CODE_OPENER = re.compile(r"classList\.contains\('code'\) && \w+\.querySelector\('details'\);\s*if \(d\) d\.open = true;")


def check_code_links(pages: dict) -> None:
    """The lab blocks link each example's file name to its code block (#code-<file>). The block is built folded,
    so the link must land on a code block and the page must carry the script that opens it. check_site.js clicks
    the links in the browser; this is the check that needs no browser."""
    joined = set(json.loads((OUT / "site.json").read_text(encoding="utf-8"))["joined"])
    links = with_links = 0
    for page in pages["pages"]:
        if page["key"] not in joined or not page.get("site_path"):
            continue
        text = (OUT / page["site_path"]).read_text(encoding="utf-8")
        targets = CODE_LINK.findall(text)
        if not targets:
            continue
        with_links += 1
        blocks = set(CODE_BLOCK.findall(text))
        for t in targets:
            links += 1
            ok(t in blocks, f"{page['site_path']}: the link #{t} does not land on a code block")
        ok(bool(CODE_OPENER.search(text)),
           f"{page['site_path']}: {len(targets)} links to folded code blocks, but no script opens the block")
    ok(with_links >= 5 and links >= 150, f"only {links} code-block links on {with_links} pages checked")


def main() -> None:
    pages = anchors.load_pages()
    check_units(pages)
    check_copy(pages)
    check_nav(pages)
    check_forbidden()
    if OUT.exists():
        check_outputs(pages)
        check_links(pages)
        check_plain_links(pages)
        check_code_links(pages)
    else:
        ok(False, "out/ missing; run build_site.py")
    if FAILS:
        print("\n".join(FAILS))
        print(f"{len(FAILS)} of {COUNT['n']} checks failed")
        sys.exit(1)
    print(f"{COUNT['n']} checks")
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
