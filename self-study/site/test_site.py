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
9. Every page of a family (pages.json "families") carries one family box after its title block, with the family's
   pages in order and itself marked; no other page carries one. The family texts follow the copy rules (check 4).
10. A page whose source is a whole document (the lab copy's loader) is one document again, with the source's head
   elements in the head, its body attributes kept and every script and style unchanged. A page that replaces its
   own body carries the script that keeps the bar, and a site note shows under the bar where pages.json asks.
11. The boxes "바깥 참고: HB Robotics Knowledge Base" (kb_refs.py, SP/hbkb/links.json): the links pass kb_refs.check
   (source anchors, KB pages of SP/hbkb/kb_pages.json, titles, no pair twice, copy rules); every page of the site
   carries exactly one box per source section of links.json, after its anchor and after a see-also box of the same
   section, each KB link opening in a new tab with rel noopener; and the page hbkb is in the bar of every page and
   slide viewer.
12. The hover previews (preview.py, preview.js): every page and slide viewer in out/ carries the starter once in its
   common script and the guide none; the starter knows its page and the joined pages; out/preview.js is the module
   with its words; every preview.json is valid and names its own page, only anchors of that page and figures that
   are files of out/; outside.json holds outside addresses in their compared form; the deck files cover every deck
   and every slide in the batch the deck is published in, with thumbnails on its sprites. The Node test
   test_preview.js checks the module's pure parts.
13. Every page suits any reader (leaks.py): no folder of the learner's PC, no class server, no sentence that asks not
   to share, no contact data, secret or name of a person. No file names an address that moved (moved.py).
14. The look of the controls (ui/, Tailwind CSS): every page and slide viewer links out/ui.css once, right after the
   styles of the bar, and only a page with "ui": "bar" in pages.json keeps controls of its own. ui/test/ui.test.js
   checks the stylesheet itself.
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
import kb_refs
import leaks
import moved
import nav
import preview
import see_also
from build_site import decks_site

HERE = Path(__file__).resolve().parent
SP = HERE.parent
OUT = HERE / "out"
FAILS: list[str] = []
COUNT = {"n": 0}


def deck_pictures() -> set[str]:
    """The pictures of the deck viewers as served paths, from the records (decks/data)."""
    names = {"decks/covers.webp"}
    for path in decks_site.DATA.glob("*.json"):
        record = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(record, dict) and "sprites" in record:
            names |= {f"decks/{path.stem}/{item['file']}" for item in record["sprites"] + record["thumbs"]}
    return names


PICTURES = None if decks_site.HAVE_PICTURES else deck_pictures()


def picture_elsewhere(target: Path) -> bool:
    """A deck picture that this machine lacks (no decks/img, a cloud session) but the site serves."""
    if PICTURES is None:
        return False
    try:
        return target.relative_to(OUT).as_posix() in PICTURES
    except ValueError:
        return False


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
            if not target.exists() and picture_elsewhere(target):
                continue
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
    # The previous and next links of the bar (Codex, 2026-12-13) follow the order of pages.json, while the page list
    # shows the pages by group. So the pages of a group stand together, the groups in the order of "groups";
    # otherwise the next link leaves a group and comes back to it (2026-12-15: a 3-way merge had put the glossary
    # between chapters 7 and 8).
    order = [pages["groups"].index(p["group"]) for p in pages["pages"]]
    ok(order == sorted(order), "pages.json: the pages of a group do not stand together in the order of the groups")
    for page in pages["pages"]:
        if page.get("link_only"):
            continue
        external = bool(page.get("separate"))
        if not nav.in_site(page) and not external:
            continue
        root = "" if page["key"] == pages["site"]["main"] or external else "../"
        bar = nav.nav_html(page["key"], pages, joined, root, external=external)
        where = f"nav of {page['key']}"
        seen = nav.seen_from(page["key"], pages)["pages"]
        ok(bar.count("<nav ") == 1 and bar.endswith("</nav>"), f"{where}: not one nav element")
        ok(re.findall(r'data-step="(\w+)"', bar) == ["prev", "up", "next"], f"{where}: page controls")
        if not external:
            # Previous and next are the neighbours among the joined pages; at an end of the order the control is off.
            steps = {m.group(1): m.group(0) for m in re.finditer(r'<(?:a|button)\b[^>]*?data-step="(\w+)"[^>]*>', bar)}
            reading = [p["key"] for p in seen if p["key"] in joined or p["key"] == page["key"]]
            at = reading.index(page["key"])
            for name, other in (("prev", at - 1), ("next", at + 1)):
                tag = steps.get(name, "")
                if 0 <= other < len(reading):
                    ok(tag.startswith("<a ") and f'data-site-key="{reading[other]}"' in tag,
                       f"{where}: {name} does not lead to {reading[other]}")
                else:
                    ok(tag.startswith("<button") and " disabled" in tag, f"{where}: {name} must be off at this end")
            ok(f'data-site-key="{pages["site"]["main"]}"' in steps.get("up", "") or page["key"] == pages["site"]["main"],
               f"{where}: up does not lead to the main page")
        ok(bar.count('class="snav-top"') == 1, f"{where}: back to top")
        ok(bar.count('aria-current="page"') == 1, f"{where}: current page not marked once")
        ok(nav.esc(page["title"]) in bar, f"{where}: current title missing")
        for group in pages["groups"]:
            ok(f'<p class="snav-gh">{group}</p>' in bar, f"{where}: group {group} missing")
        for other in pages["pages"]:
            if other["key"] == page["key"]:
                continue
            label = nav.esc(other.get("panel") or other["title"])
            ok(bar.count(f">{label}<") == (1 if other in seen else 0),
               f"{where}: {other['key']} is not listed once, or is listed although it hides from this page")
        whole = bar + nav.script(page["key"], pages, joined)
        for other in pages["pages"]:
            ok(other in seen or not (nav.esc(other["title"]) in whole or f'"{other["key"]}"' in whole),
               f"{where}: {other['key']} hides from this page, but the bar or its script names it")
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
        note = page.get("site_note")
        if note:
            for p in see_also.copy_problems(note["title"], f"pages.json {page['key']}.site_note.title"):
                ok(False, p)
            for i, line in enumerate(note["lines"]):
                for p in see_also.copy_problems(line, f"pages.json {page['key']}.site_note.lines[{i}]", sentences=True):
                    ok(False, p)
        ok(all(not re.search("[\uac00-\ud7a3]", w) for w in page["keywords"]), f"pages.json {page['key']}: keywords in English")
    for group in pages["groups"]:
        for p in see_also.copy_problems(group, "pages.json groups"):
            ok(False, p)
    for family in pages.get("families", []):
        for p in see_also.copy_problems(family["title"], "pages.json families title"):
            ok(False, p)
        for p in see_also.copy_problems(family["lede"], "pages.json families lede", sentences=True):
            ok(False, p)
        for key, note in family.get("notes", {}).items():
            for p in see_also.copy_problems(note, f"pages.json families note {key}", sentences=True):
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
        ok((HERE / entry["from"]).is_file(), f"publish_files.json: {path}: source missing")
        ok(entry["contentType"] == build_site.content_type(path), f"publish_files.json: {path}: content type")
        if path.endswith(".wasm"):
            ok(entry["contentType"] == "application/wasm", f"{path}: must be application/wasm")
    # The main page is written inside the publish skeleton since 2026-12-02 (build_site.MAIN_SKELETON): one full
    # document, the skeleton exactly once, and inside it the page as before, with the site title first.
    whole = (OUT / "index.html").read_text(encoding="utf-8")
    ok(whole.startswith(build_site.MAIN_SKELETON + "\n") and whole.endswith(build_site.MAIN_TAIL),
       "index.html: the main page is not inside the publish skeleton (a page without doctype must not be published)")
    ok(whole.lower().count("<!doctype") == 1 and whole.count("</body></html>") == 1, "index.html: not one document")
    check_js = (HERE / "check_site.js").read_text(encoding="utf-8")
    ok(f"const SKELETON = '{build_site.MAIN_SKELETON}';" in check_js, "check_site.js: SKELETON differs from MAIN_SKELETON")
    main = build_site.strip_skeleton(whole)
    ok(build_site.main_document(main) == whole, "index.html: strip_skeleton does not give the page back")
    ok(main.startswith(f"<title>{pages['site']['title']}</title>"), "index.html: the site title is not first")
    ok("<!doctype" not in main[:200].lower(), "index.html: the page inside the skeleton carries a second doctype")
    ok(main.count('id="site-nav"') == 1 and main.count('id="site-pages"') == 1, "index.html: nav or page list")
    # The one served file that a reader reaches by a link and not by the page list (2026-12-22: version 46 went out
    # without this link, because the index had not been built again; rebuild_all.py finds such a page).
    ok('href="licenses.txt"' in main, "index.html: no link to licenses.txt (build robotics/course-index again)")
    for chapter, units in (("ch1", [1, 2, 3]), ("ch2", [4, 5])):
        ok(f'id="site-page-{chapter}"' in main, f"{chapter}: missing from index")
        lesson = (OUT / known[chapter]["site_path"]).read_text(encoding="utf-8")
        for unit in units:
            ok(f'href="{chapter}/index.html#s{unit}"' in main, f"{chapter}: missing session link {unit}")
            ok(f'class="snav-anchor" href="#s{unit}"' in lesson, f"{chapter}: missing permalink {unit}")
    for f in OUT.rglob("index.html"):
        if f.parent == OUT:
            continue
        text = f.read_text(encoding="utf-8")
        rel = f.relative_to(OUT).as_posix()
        ok(text.startswith("<!doctype html>"), f"{rel}: not a full document")
        body_tag = re.search(r"<body[\s>]", text)
        ok(body_tag is not None, f"{rel}: no body element")
        head = text[: body_tag.start()] if body_tag else ""
        ok('<meta charset="utf-8">' in head and 'name="viewport"' in head, f"{rel}: charset or viewport meta missing")
        ok(nav.THEME_KEY in head, f"{rel}: theme passing missing in the head")
        ok("robot-site-brightness" in head and text.count('name="brightness"') == 1,
           f"{rel}: brightness setting or slider missing")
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
    plain = next((rid for rid, r in records.items() if r.get("text_only")), None)
    if plain and "ch4" in joined:
        # A text-only deck (SP/decks/README.md, "글만 옮긴 교안") keeps no thumbnails: even with a session that points
        # into a page, it gets no strip there, and the strips of the other decks stay.
        index = decks_site.load_index()
        mujoco = next(d for d in index["decks"] if d["id"] == "mujoco")
        study = next(s for s in mujoco["sessions"] if s["n"] == 13)["study"]
        fake = json.loads(json.dumps(index))
        deck = next(d for d in fake["decks"] if d["id"] == plain)
        deck["sessions"] = [{"n": 13, "page": 1, "topic": "t", "study": study}]
        strips = decks_site.session_strips("ch4", "../", records, fake)
        ok(not any(f'data-deck="{plain}"' in s for items in strips.values() for s in items)
           and any('data-deck="mujoco"' in s for s in strips.get("s13", [])),
           f"session_strips: the text-only deck {plain} got a strip, or the picture decks lost theirs")
        viewer = (OUT / "decks" / plain / "index.html").read_text(encoding="utf-8")
        ok("<img" not in viewer and viewer.count('<li class="dk-slide" id="p') == records[plain]["page_count"],
           f"decks/{plain}: a text-only viewer shows a picture or lacks a page anchor")


def check_families(pages: dict) -> None:
    """Every page of a family (pages.json "families") carries one family box right after its title block: the
    family's pages in their order, the page itself marked and not linked, the others linked. No other page has one."""
    known = nav.by_key(pages)
    members = {}
    for family in pages.get("families", []):
        ok(len(family["pages"]) >= 2 and all(k in known for k in family["pages"]), "families: unknown or lone page")
        ok(all(known[k]["group"] == family["group"] for k in family["pages"]), "families: a page outside its group")
        ok(set(family.get("notes", {})) <= set(family["pages"]), "families: a note for a page outside the family")
        for k in family["pages"]:
            ok(k not in members, f"families: {k} in two families")
            members[k] = family
    sample = '<style>header{}</style><div><header class="top"><h1>T</h1></header><section id="s1"></section></div>'
    if members:
        key = next(iter(members))
        out, n = build_site.insert_family(sample, key, pages, set(members), "../")
        ok(n == 1 and out.index('<aside class="sfam"') == out.index("</header>") + len("</header>\n"),
           "insert_family: the box must follow the first </header>")
        try:
            build_site.insert_family("<p>no title block</p>", key, pages, set(members), "../")
            ok(False, "insert_family: a family page without </header> must stop the build")
        except SystemExit:
            ok(True, "")
    ok(build_site.insert_family(sample, pages["site"]["main"], pages, set(), "") == (sample, 0),
       "insert_family: a page outside every family gets no box")
    for page in pages["pages"]:
        if not page.get("joined") or not nav.in_site(page):
            continue
        text = (OUT / page["site_path"]).read_text(encoding="utf-8")
        family = members.get(page["key"])
        if family is None:
            ok('class="sfam"' not in text, f"{page['site_path']}: a family box on a page outside every family")
            continue
        ok(text.count('<aside class="sfam"') == 1, f"{page['site_path']}: not one family box")
        box = text[text.find('<aside class="sfam"'):text.find("</aside>", text.find('<aside class="sfam"'))]
        ok(box.count('class="sfam-item sfam-on"') == 1 and box.count('class="sfam-cur"') == 1,
           f"{page['site_path']}: current page not marked once")
        names = [nav.esc(known[k].get("panel") or known[k]["title"]) for k in family["pages"]]
        at = [box.find(f">{n}<") for n in names]
        ok(all(i >= 0 for i in at) and at == sorted(at), f"{page['site_path']}: family pages missing or out of order")
        ok(box.count('data-site-key="') == len(family["pages"]) - 1, f"{page['site_path']}: family links")
        first_section = text.find("<section", text.find('<div class="wrap"'))
        ok(text.find('<aside class="sfam"') < first_section or first_section < 0,
           f"{page['site_path']}: the family box must come before the first section")


RAW_BLOCK = re.compile(r"<(script|style)\b[^>]*>.*?</\1\s*>", flags=re.DOTALL | re.IGNORECASE)


def check_documents(pages: dict) -> None:
    """Pages kept as their makers wrote them. A source that is a whole document (build_site.split_document) becomes
    one document again: one doctype, html, head and body, the source's head elements in the head, its body
    attributes on the body, and every script and style in order with just the declared substitutions. A page whose script
    replaces the body (pages.json "keeps_nav") carries the script that puts the bar back; a site note
    ("site_note") shows once under the bar. Other pages carry neither."""
    sample = ('<!DOCTYPE html>\n<html lang="ko">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="x">\n'
              '<title>T</title>\n<script type="importmap">{}</script>\n<style>s</style>\n</head>\n<body class="b">\n'
              '<main id="m">x</main>\n<script>{ var a = "</p>"; }</script>\n</body>\n</html>\n')
    d = build_site.split_document(sample)
    ok(d is not None and d["title"] == "<title>T</title>" and d["body_attrs"] == ' class="b"' and d["lang"] == "ko"
       and "charset" not in d["head"] and "viewport" not in d["head"]
       and d["head"].startswith('<script type="importmap">') and d["head"].endswith("<style>s</style>")
       and d["body"].strip().startswith('<main id="m">') and d["body"].rstrip().endswith("</script>"),
       "split_document: a whole document is not split right")
    ok(build_site.split_document("<title>T</title>\n<p>x</p>") is None, "split_document: a page without a skeleton")
    keep = nav.keep_bar_script()
    documents = 0
    for page in pages["pages"]:
        if not page.get("joined") or not nav.in_site(page) or page["key"] == pages["site"]["main"]:
            continue
        where = page["site_path"]
        text = (OUT / where).read_text(encoding="utf-8")
        if page.get("keeps_nav"):
            ok(text.count(keep) == 1 and text.find(keep) > text.find('id="site-nav"') >= 0,
               f"{where}: the script that keeps the bar is missing or above the bar")
        else:
            ok(keep not in text, f"{where}: a bar-keeping script on a page that keeps its body")
        if page.get("site_note"):
            note = nav.note_html(page["site_note"])
            ok(text.count('<aside class="snote"') == 1 and text.find(note) > text.find('id="site-nav"') >= 0,
               f"{where}: the site note is missing, changed or above the bar")
        else:
            ok('class="snote"' not in text, f"{where}: a site note that pages.json does not ask for")
        if page.get("site_css"):
            own_css = (SP / page["site_css"]).read_text(encoding="utf-8").strip()
            ok(bool(own_css) and own_css in text[: text.find("</head>")],
               f"{where}: its site stylesheet is not in the head")
        source = build_site.strip_skeleton((SP / page["source"]).read_text(encoding="utf-8"))
        doc = build_site.split_document(source)
        if doc is None:
            continue
        documents += 1
        low = RAW_BLOCK.sub("", text).lower()   # tags written inside scripts and styles do not count
        ok(low.count("<!doctype") == 1 and len(re.findall(r"<html[\s>]", low)) == 1
           and len(re.findall(r"<head[\s>]", low)) == 1 and len(re.findall(r"<body[\s>]", low)) == 1
           and low.count("</head>") == 1 and low.count("</body>") == 1, f"{where}: not one document")
        head = text[: text.lower().find("</head>")]
        ok(bool(doc["head"]) and doc["head"] in head, f"{where}: the source's head elements are not in the head")
        ok(f"<body{doc['body_attrs']}>" in text, f"{where}: the body attributes of the source are lost")
        ok(doc["title"] in head, f"{where}: the source's title is not the page title")
        for script_path in page.get("site_js", []):
            extension = (SP / script_path).read_text(encoding="utf-8").strip()
            ok(0 <= text.find(extension) < text.find("window.courseLabView(path, ns)"),
               f"{where}: missing visualization hook before the lab's imports")
        for before, after in page.get("site_replace", []):
            source = source.replace(before, after)
        own = [m.group(0) for m in RAW_BLOCK.finditer(source)]
        at, in_order = 0, True
        for block in own:
            found = text.find(block, at)
            if found < 0:
                in_order = False
                break
            at = found + len(block)
        ok(bool(own) and in_order, f"{where}: a script or style of the source is changed or out of order")
    lab = nav.by_key(pages).get("labcopy")
    if lab and lab.get("joined"):
        ok(documents >= 1, "labcopy is joined, but no whole-document page was checked")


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
# The team page shows its code files as folded cards (<article class="draft code">). Its own script
# (R/team/page/page.js, openDraft) opens a card when a #draft-/#code- link is clicked or is the address hash.
CODE_CARD = re.compile(r'<article class="draft code" id="(code-[^"]+)"')
CARD_OPENER = re.compile(r"""closest\('a\[href\^="#draft-"\], a\[href\^="#code-"\]'\)""")
SCRIPT = re.compile(r"<script\b[^>]*>.*?</script>", re.DOTALL)
# Chapter 5 and 6 (fix:ch56, 2026-12-02): an output block names the scripts that run a node or launch file
# ("runby"); the page script turns each name into a #code-<name> link at load time.
RUNBY = re.compile(r'"runby":\s*\[([^\]]*)\]')


def check_code_links(pages: dict) -> None:
    """The lab blocks link each example's file name to its code block (#code-<file>). The block is built folded,
    so the link must land on a code block and the page must carry the script that opens it. check_site.js clicks
    the links in the browser; this is the check that needs no browser. Links that a page script writes at load
    time (the "runby" names) are checked from the page data; script text itself is not read as links."""
    joined = set(json.loads((OUT / "site.json").read_text(encoding="utf-8"))["joined"])
    links = with_links = 0
    for page in pages["pages"]:
        if page["key"] not in joined or not page.get("site_path"):
            continue
        text = (OUT / page["site_path"]).read_text(encoding="utf-8")
        targets = CODE_LINK.findall(SCRIPT.sub("", text))
        for found in RUNBY.finditer(text):
            targets += ["code-" + name for name in json.loads("[" + found.group(1) + "]")]
        if not targets:
            continue
        with_links += 1
        blocks = set(CODE_BLOCK.findall(text))
        cards = set(CODE_CARD.findall(text))
        for t in targets:
            links += 1
            ok(t in blocks or t in cards, f"{page['site_path']}: the link #{t} does not land on a code block")
        if any(t in blocks for t in targets):
            ok(bool(CODE_OPENER.search(text)),
               f"{page['site_path']}: {len(targets)} links to folded code blocks, but no script opens the block")
        if any(t in cards for t in targets):
            ok(bool(CARD_OPENER.search(text)),
               f"{page['site_path']}: links to folded code cards, but no script opens the card")
    ok(with_links >= 5 and links >= 150, f"only {links} code-block links on {with_links} pages checked")


def preview_parts_ok(value, limit: int) -> bool:
    """A heading or snippet of the preview data: a string, or a list of strings and {m: TeX, p: plain} formulas."""
    if isinstance(value, str):
        return 0 < len(value) <= limit and TEX_MARK.search(value) is None
    if not isinstance(value, list) or not value:
        return False
    for x in value:
        if isinstance(x, dict):
            if set(x) != {"m", "p"} or not x["m"].strip() or not x["p"].strip() or "\\(" in x["m"]:
                return False
        elif not isinstance(x, str) or TEX_MARK.search(x):
            return False
    return 0 < len(preview.plain_of(value)) <= limit + 200 and any(isinstance(x, dict) for x in value)


TEX_MARK = re.compile(r"\\[()\[\]]")   # a formula cut in two leaves one of its delimiters in the text


def check_preview_rules() -> None:
    """The rules of preview.py on small samples: what a snippet keeps, code, a slide's lines, the source tables, which
    links count."""
    def entry(html: str, anchor: str = "a", folder: str = "") -> dict | None:
        return preview.entry(preview.parse(html).ids[anchor], folder, OUT)

    for html, wanted in (
        # blocks that end no sentence stay apart; sub- and superscripts stay, a footnote's mark and a label go
        (('<section id="a"><h2>제목<a class="snav-anchor" href="#a"></a></h2><p>첫 문장입니다.</p><ul><li>하나</li><li>둘</li></ul>'
          '<p>e<sup>z</sup>와 x<sub>1</sub><sup><a href="#n1">1</a></sup></p><p class="snip-label">Python 조각</p></section>'),
         {"h": "제목", "t": "첫 문장입니다. 하나 · 둘 · eᶻ와 x₁"}),
        # a section's number badge, a formula, code and folded text
        ('<section id="a"><p class="n">8</p><h2>식</h2><p>합은 \\(a+b\\)입니다.</p><pre>x = 1</pre><details><summary>답</summary>둘</details></section>',
         {"h": "식", "t": ["합은 ", {"m": "a+b", "p": "a+b"}, "입니다."]}),
        # a row of a term table: empty cells and the links to read on say nothing; d: also under a link named node
        (('<table><tr id="a"><td><b>node</b><span class="nb">아직 안 씀</span></td><td><span class="none">없음</span></td><td>프로그램의 단위입니다.</td>'
         '<td><ul class="links"><li><a href="#s19">19차시</a></li></ul></td></tr></table>'),
         {"h": "node", "t": "프로그램의 단위입니다.", "d": 1}),
        # a chapter of the practice questions: its line, then the questions without their heads, a stock sentence once
        (('<section><h2 id="a">1권 3장 연산</h2><p class="where">6~9번 · <a href="https://a.example/">원고 3장</a></p>'
         '<article class="q"><div class="qh"><h3>6번</h3><span class="tag">1권 3장</span></div><p>다음 코드를 실행했을 때 출력은?</p></article>'
         '<article class="q"><div class="qh"><h3>7번</h3><span class="tag">1권 3장</span></div><p>다음 코드를 실행했을 때 출력은?</p></article></section>'),
         {"h": "1권 3장 연산", "t": "6~9번 · 원고 3장 · 다음 코드를 실행했을 때 출력은?"}),
        # a question that asks about code shows the code, not the solution in its fold
        (('<article class="q" id="a"><div class="qh"><h3>6번</h3><span class="tag">1권 3장</span></div><p>출력은?</p><div class="qcode"><pre>a = 1\n\n#\nprint(a)</pre></div>'
         '<details><summary>정답과 풀이</summary><pre>secret</pre></details></article>'), {"h": "6번", "t": "1권 3장 · 출력은?", "c": "a = 1\nprint(a)", "d": 1}),
        ('<article class="q" id="a"><h3>문제 1-5</h3><p>오늘은 수요일입니다.</p><details><summary>내 풀이</summary><pre>secret</pre></details></article>',
         {"h": "문제 1-5", "t": "오늘은 수요일입니다."}),
        # a script in a fold: its first lines, not what it printed nor the words about that
        ('<details id="a"><summary>src/b.py</summary><div><pre>' + "\n".join(f"x{i} = {i}" for i in range(12)) + '</pre><pre class="out">1</pre><p>끝의 줄은 다른 파일이 찍었습니다.</p></div></details>',
         {"h": "src/b.py", "c": "\n".join(f"x{i} = {i}" for i in range(8)) + "\n…"}),
        # a notebook's cell: its number as the pages count it, the notebook, the code without the prompt
        (('<section class="nb"><h2>9월 8일 불변 객체</h2><div class="cell code" id="nb-x-c23"><span class="pr">In [48]:</span><pre>  x = 1</pre>'
         '<p class="ktag">다시 돌리면 다름</p><pre class="o">1</pre></div></section>'), {"h": "셀 23 · 9월 8일 불변 객체", "c": "x = 1"}),
        # a class day of the main page: the date and its lessons; an example of the lab list: section and name
        ('<ul><li class="day" id="a"><div class="day-date"><span class="md">12/1</span><span class="dow">화</span></div><p>오전의 기록입니다.</p><h3>2일차 6차시</h3></li></ul>',
         {"h": "12/1 화 · 2일차 6차시", "t": "오전의 기록입니다."}),
        (('<ul><li class="lab-item" id="a"><div class="lab-row"><span class="lab-sec">4.1</span><span class="lab-name">설계도</span><code class="lab-file">b03.py</code>'
         '<span class="lab-run">정상 실행</span></div></li></ul>'), {"h": "4.1 설계도", "t": "b03.py · 정상 실행"}),
        # a heading further down names a part, not the whole; a link after the paragraphs belongs to no sentence
        ('<div id="a"><strong>세 팔의 비교</strong><p>' + "가반 하중과 반복 정밀도가 크게 다릅니다. " * 3 + '</p><h4>쓰임새</h4><p>교실에서 씁니다.</p></div>',
         {"h": "세 팔의 비교", "t": "가반 하중과 반복 정밀도가 크게 다릅니다. " * 3 + "교실에서 씁니다."}),
        ('<article id="a"><h3>IMU</h3><p>관성 측정 장치입니다.</p><a href="#s24">7장 센서</a></article>', {"h": "IMU", "t": "관성 측정 장치입니다."}),
        # a fold is named by its summary; a box that waits for its script has nothing to show
        ('<details id="a"><summary>src/a.py</summary><p>출력을 봅니다.</p></details>', {"h": "src/a.py", "t": "출력을 봅니다."}),
        ('<figure class="demo" id="a"><p>데모를 불러오는 중입니다.</p></figure>', None),
    ):
        found = entry(html, "nb-x-c23" if "nb-x-c23" in html else "a")
        ok(found == wanted, f"preview.entry: {found}, wanted {wanted}")
    term = entry('<article><div><h3 id="a">IMU</h3></div><p>관성 측정 장치입니다.</p></article>', folder="glossary")
    ok(term == {"h": "IMU", "t": "관성 측정 장치입니다.", "d": 1}, f"preview.entry: a term of the glossary: {term}")
    links = preview.shown_links(preview.parse(
        '<nav><a href="#n">차례</a></nav><p><a href="#a">가 <span class="snav-out">새 탭</span></a><a class="snav-anchor" href="#a"></a></p>'
        '<div data-no-preview><a href="#b">나</a></div><ol class="map"><li><a href="#c">다</a></li></ol><ul class="dk-jumps"><li><a class="j-a" href="#p3">3</a><a href="#s1">1.1</a></li></ul>'))
    ok(links == [("#a", "가 "), ("#s1", "1.1")], f"preview.shown_links: {links}")
    # The same links on both sides: LINK_OFF of the module and the sets of preview.py.
    rule = re.search(r"var LINK_OFF = '(.*?)' \+\s*'(.*?)';", preview.MODULE.read_text(encoding="utf-8"), re.DOTALL)
    module_off = {x.strip() for x in "".join(rule.groups()).split(",")} if rule else set()
    python_off = (preview.LINK_OFF_TAGS | {f".{x}" for x in preview.LINK_OFF_CLASSES} | {f'[role="{x}"]' for x in preview.LINK_OFF_ROLES}
                  | {"ol.map", ".dk-jumps .j-a"})
    ok(module_off == python_off, f"links without a preview: preview.js and preview.py differ in {sorted(module_off ^ python_off)}")
    lines = preview.slide_lines("23차시\n23\n제목\n식은 이렇습니다\n\\[\nx = \\frac{1}{2}\n\\]\n끝입니다", ("23차시", "제목"))
    ok(lines == ["식은 이렇습니다\n", {"m": "x = \\frac{1}{2}", "p": "x = 1/2"}, "\n끝입니다"], f"preview.slide_lines: {lines}")
    table = preview.table_sources(preview.parse(
        '<table><tr><th>자료</th><th>무엇에 좋은가</th></tr>'
        '<tr><td><a href="https://a.example/2">책 이름 2장</a></td><td>정의</td></tr>'
        '<tr><td>같은 책 <a href="https://a.example/4">4장</a>, <a href="https://a.example/6">6장</a></td><td>계산</td></tr>'
        '<tr><td><a href="https://b.example/a">Wiki: Norm</a>, <a href="https://b.example/b">Matrix norm</a></td><td>뜻</td></tr></table>'
        '<table><tr><th>장</th><th>원고</th></tr><tr><td>2권 1장</td><td><a href="https://c.example/1">머신러닝이란</a></td></tr></table>'))
    ok(table == {"https://a.example/2": {"t": "책 이름 2장", "s": "정의"}, "https://a.example/4": {"t": "책 이름 4장", "s": "계산", "n": 2},
                 "https://a.example/6": {"t": "책 이름 6장", "s": "계산", "n": 2}, "https://b.example/a": {"t": "Wiki: Norm", "s": "뜻", "n": 2},
                 "https://b.example/b": {"t": "Wiki: Matrix norm", "s": "뜻", "n": 2}, "https://c.example/1": {"t": "2권 1장 머신러닝이란"}},
       f"preview.table_sources: {table}")


def check_previews(pages: dict) -> None:
    known = nav.by_key(pages)
    joined = set(json.loads((OUT / "site.json").read_text(encoding="utf-8"))["joined"])
    folders = sorted(preview.folder_of(known[k]["site_path"]) for k in joined)
    records = decks_site.load_records()
    starter = re.compile(re.escape(preview.MARK) + r".*?var cfg = (\{[^\n]*\});", re.DOTALL)
    viewers = sorted((OUT / "decks").glob("*/index.html"))
    ok(len(viewers) == len(records), f"previews: {len(viewers)} slide viewers in out/decks, {len(records)} decks")
    shells = [(OUT / known[k]["site_path"], preview.folder_of(known[k]["site_path"]), None) for k in sorted(joined)]
    shells += [(f, None, f.parent.name) for f in viewers]
    ok(len(list(OUT.rglob("*.html"))) == len(shells), "previews: an html file in out/ that is neither a page nor a viewer")
    for f, folder, deck in shells:
        rel = f.relative_to(OUT).as_posix()
        text = f.read_text(encoding="utf-8")
        ok(text.count(preview.MARK) == 1, f"{rel}: the preview starter {text.count(preview.MARK)} times, wanted once")
        m = starter.search(text)
        cfg = json.loads(m.group(1)) if m else {}
        ok(cfg.get("folders") == folders, f"{rel}: the starter's folders are not the joined pages")
        ok(cfg.get("folder") == folder and cfg.get("deck") == deck and cfg.get("v") == preview.VERSION,
           f"{rel}: the starter does not know its own page")
    guide = nav.script("guide", pages, joined)
    ok(preview.MARK not in guide, "the guide (outside the site) must not carry the preview starter")
    module = (OUT / "preview.js").read_text(encoding="utf-8") if (OUT / "preview.js").exists() else ""
    ok(module == preview.module_text(), "out/preview.js is not preview.module_text(); run build_site.py")
    ok(preview.WORDS_SLOT not in module and all(json.dumps(v, ensure_ascii=False) in module for v in preview.WORDS.values()),
       "out/preview.js: the words are not in the module")
    for name in ("core", "dom"):
        ok(re.search(rf"https://cdn\.jsdelivr\.net/npm/@floating-ui/{name}@\d+\.\d+\.\d+/dist/floating-ui\.{name}\.umd\.min\.js'"
                     r",\s*'sha384-[A-Za-z0-9+/]{64}'", module) is not None,
           f"out/preview.js: Floating UI {name} is not pinned with its hash")
    for k, v in preview.WORDS.items():
        for problem in see_also.copy_problems(v, f"preview.WORDS[{k}]"):
            ok(False, problem)
    # The same addresses as test_preview.js: the module's outKey and preview.out_key must give the same keys.
    for url, key in (
        ("https://en.wikipedia.org/wiki/Odometry#History", "https://en.wikipedia.org/wiki/Odometry"),
        ("https://wimblerobotics.github.io/foundations/urdf-fundamentals/", "https://wimblerobotics.github.io/foundations/urdf-fundamentals"),
        ("https://wimblerobotics.github.io/navigation/nav2-basics/#x", "https://wimblerobotics.github.io/navigation/nav2-basics"),
        ("https://wimblerobotics.github.io/", "https://wimblerobotics.github.io/"),
        ("http://localhost:8000/day2/kinematics.html?x=1", "http://localhost:8000/day2/kinematics.html?x=1"),
        ("https://bigdata.dongguk.ac.kr/lectures/med_stat/_book/%EB%A1%9C%EC%A7%80%EC%8A%A4%ED%8B%B1-%ED%9A%8C%EA%B7%80%EB%AA%A8%ED%98%95.html",
         "https://bigdata.dongguk.ac.kr/lectures/med_stat/_book/로지스틱-회귀모형.html"),
        ("https://EN.Wikipedia.org/wiki/Heuristic", "https://en.wikipedia.org/wiki/Heuristic"),
    ):
        ok(preview.out_key(url) == key, f"preview.out_key({url}) is {preview.out_key(url)}, wanted {key}")
    # The same sentence rule as the module's cut: an initial or an abbreviation ends no sentence.
    ok(preview.first_sentences("Kevin M. Lynch and Frank C. Park wrote the book. It has videos for every section of it.", 60)
       == "Kevin M. Lynch and Frank C. Park wrote the book.", "preview.first_sentences: an initial ended a sentence")
    # The same names as test_preview.js: the module's dataFile and preview.data_path must agree.
    for path, name in (("index.html", "preview.json"), ("ch9/index.html", "preview-ch.json"), ("ch13/index.html", "preview-ch1.json"),
                       ("day2/index.html", "preview-day.json"), ("midterm/index.html", "preview-midterm.json"),
                       ("midterm5/index.html", "preview-midterm.json"), ("hbkb/index.html", "preview-hbkb.json"),
                       ("ch24/index.html", "preview-ch2.json"), ("parts/index.html", "preview-etc.json"),
                       ("pyreview/index.html", "preview-etc.json"), ("slamdeep/index.html", "preview-etc.json"),
                       ("wiki/index.html", "preview-etc.json"), ("dwa/index.html", "preview-etc.json")):
        ok(preview.data_path(path) == name, f"preview.data_path({path}) is {preview.data_path(path)}, wanted {name}")
    expected = {preview.data_path(known[k]["site_path"]) for k in joined}
    expected |= {"decks/preview.json"} | {f"decks/preview-{b}.json" for b in decks_site.BATCHES}
    found = {f.relative_to(OUT).as_posix() for f in OUT.rglob("preview*.json")}
    ok(found == expected, f"previews: data files {sorted(found ^ expected)[:5]} differ from the joined pages and batches")
    entries = figures = codes = 0
    packs = {name: json.loads((OUT / name).read_text(encoding="utf-8")) for name in expected & found if not name.startswith("decks/")}
    held = sorted(folder for pack in packs.values() for folder in pack.get("pages", {}))
    ok(held == folders and all(pack.get("v") == preview.VERSION for pack in packs.values()), f"previews: the data files hold {held}")
    for key in sorted(joined):
        page = known[key]
        where = preview.data_path(page["site_path"])
        data = packs.get(where, {}).get("pages", {}).get(preview.folder_of(page["site_path"]))
        if data is None:
            continue
        where += f" ({key})"
        ok(data.get("v") == preview.VERSION and data.get("key") == key and data.get("title") == page["title"]
           and page["title"] in data.get("names", []), f"{where}: not the data of {key}")
        ids = anchors.all_ids((OUT / page["site_path"]).read_text(encoding="utf-8"))
        for anchor, item in data.get("sec", {}).items():
            entries += 1
            ok(anchor in ids, f"{where}: #{anchor} is not an anchor of {page['site_path']}")
            ok(bool(item) and set(item) <= {"h", "t", "c", "d", "f", "s"} and item.get("d", 1) == 1, f"{where}: #{anchor}: fields {sorted(item)}")
            ok(not preview.NO_TARGET.match(anchor) and not (key == pages["site"]["main"] and preview.DECK_CARD.match(anchor)),
               f"{where}: #{anchor} is a code block, a kit anchor or a deck's card")
            if "h" in item:
                ok(preview_parts_ok(item["h"], preview.HEADING), f"{where}: #{anchor}: heading")
            if "t" in item:
                ok(preview_parts_ok(item["t"], preview.SNIPPET), f"{where}: #{anchor}: snippet")
            if "c" in item:
                codes += 1
                lines = item["c"].split("\n")
                ok(0 < len(lines) <= preview.CODE_LINES + 1 and all(x.strip() and len(x) <= preview.CODE_CHARS + 1 for x in lines),
                   f"{where}: #{anchor}: lines of code")
            fig = item.get("f")
            if fig:
                figures += 1
                ok((OUT / fig["s"]).is_file() and fig["w"] >= preview.MIN_FIGURE and fig["h"] > 0
                   and not fig["s"].startswith("decks/"), f"{where}: #{anchor}: figure {fig}")
    ok(entries > 1000 and figures > 50 and codes > 90, f"previews: only {entries} anchors, {figures} figures and {codes} blocks of code in the page data")
    outside = json.loads((OUT / "outside.json").read_text(encoding="utf-8"))
    ok(outside.get("v") == preview.VERSION and len(outside.get("links", {})) > 350, "outside.json: version or size")
    for url, rec in outside.get("links", {}).items():
        ok(url.startswith(("http://", "https://")) and preview.out_key(url) == url and rec.get("t")
           and set(rec) <= {"t", "s", "n"} and ("n" not in rec or (rec["n"] > 1 and rec.get("s"))), f"outside.json: {url}")
    index = json.loads((OUT / "decks" / "preview.json").read_text(encoding="utf-8"))
    ok(set(index.get("decks", {})) == set(records), "decks/preview.json does not list every deck")
    batches = {b: json.loads((OUT / "decks" / f"preview-{b}.json").read_text(encoding="utf-8")) for b in decks_site.BATCHES}
    for deck_id, info in index.get("decks", {}).items():
        record = records[deck_id]
        where = f"decks/preview.json {deck_id}"
        ok(info["n"] == record["page_count"] and deck_id in decks_site.BATCHES.get(info["b"], []), f"{where}: pages or batch")
        lines = batches[info["b"]]["decks"].get(deck_id, [])
        ok(len(lines) == info["n"] and all(x == "" or isinstance(x, str) or preview_parts_ok(x, preview.LINE_CHARS)
                                           for x in lines), f"{where}: the lines of its slides")
        grid = info.get("th", [])
        ok(bool(grid) == (not record.get("text_only")), f"{where}: thumbnails")
        ok(all((OUT / "decks" / deck_id / g["f"]).is_file() or picture_elsewhere(OUT / "decks" / deck_id / g["f"]) for g in grid),
           f"{where}: a thumbnail sprite is missing")
        covered = sorted(n for g in grid for n in range(g["a"], g["z"] + 1))
        ok(not grid or covered == list(range(1, info["n"] + 1)), f"{where}: the thumbnails do not cover every slide")
    print(f"previews: {len(shells)} pages and viewers with the starter, {entries} anchors ({figures} with a figure, {codes} with code), "
          f"{len(outside.get('links', {}))} outside addresses, {len(index.get('decks', {}))} decks")


# Pictures whose box the kit's own CSS sets before they load: the slide strip thumbnails (decks_site.STRIP_CSS,
# classes tw<cols> ...) and the deck covers of the main page (class cv<n> in a .cover frame).
CSS_BOXED = re.compile(r'\bclass="(?:tw\d|cv\d)')


def check_image_boxes(pages: dict) -> None:
    """Every other picture carries width and height, so the browser keeps its box before the lazy picture arrives.
    Without them a click in a page's contents list stopped short of its section (the team page's day 8 by 1,246 px
    in a 776 px wide frame, 2026-12-02), because pictures on the way loaded during the smooth scroll and pushed the
    section down."""
    joined = set(json.loads((OUT / "site.json").read_text(encoding="utf-8"))["joined"])
    pictures = 0
    for page in pages["pages"]:
        if page["key"] not in joined or not page.get("site_path"):
            continue
        text = SCRIPT.sub("", (OUT / page["site_path"]).read_text(encoding="utf-8"))
        for tag in re.findall(r"<img\b[^>]*>", text):
            if CSS_BOXED.search(tag):
                continue
            pictures += 1
            ok(re.search(r'\swidth="\d+"', tag) is not None and re.search(r'\sheight="\d+"', tag) is not None,
               f"{page['site_path']}: a picture without width and height: {tag[:90]}")
    ok(pictures >= 60, f"only {pictures} pictures checked for width and height")


KB_BOX = re.compile(r'<aside class="skb"[^>]*? data-kb-from="([^"]*)">(.*?)</aside>', re.DOTALL)
KB_LINK = re.compile(r'<a class="skb-a" href="([^"]*)"([^>]*)>')


def check_leaks() -> None:
    """The site is written for any reader since 2026-12-22, when the learner made every material public: no folder of
    the learner's PC, no class server, no sentence that asks not to share, no contact data, secret or name of a person
    (leaks.py)."""
    sample = leaks.find("x.html", "C:/opt/x http://localhost:8000/ 다른 사람과 공유하지 마십시오. someone@mail.example.com")
    ok(len(sample) == 4, f"leaks.find misses a sample: {sample}")
    for path in sorted(p for p in OUT.rglob("*") if p.is_file() and p.suffix in leaks.SUFFIXES):
        text = path.read_text(encoding="utf-8")
        found = leaks.find(path.relative_to(OUT).as_posix(), text)
        ok(not found, "; ".join(found))
        ok(moved.current(text) == text, f"{path.relative_to(OUT).as_posix()}: an address of moved.MOVED is left")


def check_kb_boxes(pages: dict) -> None:
    """Check 11: the KB boxes against hbkb/links.json, and the page hbkb in every bar."""
    for p in kb_refs.check(pages):
        ok(False, p)
    for k, v in kb_refs.WORDS.items():
        for p in see_also.copy_problems(v, f"kb_refs.WORDS[{k}]", sentences=k == "foot"):
            ok(False, p)
    ok(not re.search("[\uac00-\ud7a3]", Path(kb_refs.__file__).read_text(encoding="utf-8").split("WORDS = {")[0]
                     .split('"""', 2)[2]),
       "kb_refs.py: Korean outside the WORDS table (the docstring aside)")
    kb = kb_refs.kb_pages()
    links = kb_refs.load_links()
    want: dict[str, dict] = {}
    for link in links:
        fk, fa = see_also.split(link["from"])
        want.setdefault(fk, {}).setdefault(fa, []).append(link["kb"])
    also = {see_also.split(link["from"]) for link in see_also.load_links()}
    joined = set(json.loads((OUT / "site.json").read_text(encoding="utf-8"))["joined"])
    total = 0
    for page in pages["pages"]:
        if page["key"] not in joined or not nav.in_site(page):
            ok(page["key"] not in want, f"hbkb/links.json: {page['key']} has links but no site copy")
            continue
        f = OUT / page["site_path"]
        if not f.exists():
            continue
        text = f.read_text(encoding="utf-8")
        boxes = [(m.group(1), m.group(2), m.start()) for m in KB_BOX.finditer(text)]
        expected = want.get(page["key"], {})
        where = f"{page['site_path']}: KB boxes"
        ok(len(boxes) == len(expected), f"{where}: {len(boxes)} boxes, hbkb/links.json has {len(expected)} sections")
        ok(text.count('<aside class="skb"') == len(boxes), f"{where}: a box without data-kb-from")
        ok(len({b[0] for b in boxes}) == len(boxes), f"{where}: a section with two boxes")
        ok((kb_refs.CSS in text) == bool(boxes), f"{where}: the box style is missing or not needed")
        ids = {a["id"]: a["start"] for a in anchors.scan(text)}
        for anchor, inner, at in boxes:
            total += 1
            bw = f"{where} #{anchor}"
            ok(anchor in expected, f"{bw}: not a source section of hbkb/links.json")
            ok(anchor in ids and ids[anchor] < at, f"{bw}: the source anchor is missing or after the box")
            found = KB_LINK.findall(inner)
            ok(len(found) == inner.count('class="skb-a"'), f"{bw}: a KB link in another form")
            ok(all(rest.strip() == 'target="_blank" rel="noopener" lang="en"' for _u, rest in found),
               f"{bw}: a KB link without target _blank and rel noopener")
            paths = [u[len(kb_refs.KB_BASE):] if u.startswith(kb_refs.KB_BASE) else None for u, _r in found]
            ok(all(p in kb for p in paths), f"{bw}: a url that is not a page of hbkb/kb_pages.json")
            ok(len(set(paths)) == len(paths), f"{bw}: a KB page twice")
            ok(paths == expected.get(anchor), f"{bw}: links differ from hbkb/links.json")
            ok('data-site-key="hbkb"' in inner and f"#m-{page['key']}" in inner, f"{bw}: no link to the reading map")
            if (page["key"], anchor) in also:
                before = text.rfind('<aside class="salso"', 0, at)
                ok(before > ids.get(anchor, len(text)), f"{bw}: the see-also box of this section does not come first")
    ok(total == len({link["from"] for link in links}), f"KB boxes: {total} in out/, {len({link['from'] for link in links})} in hbkb/links.json")
    # Unit: a section with a see-also box and a KB box shows them in that order, both before the next heading.
    link = next(x for x in links if x["from"].startswith("ch5#"))
    anchor = see_also.split(link["from"])[1]
    html = f'<h2 id="{anchor}">a</h2><p>b</p><h2 id="zz-next">c</h2>'
    unit_also = [{"from": link["from"], "to": "ch6", "text": "t", "why": "w"}]
    html, n_also = see_also.insert(html, "ch5", pages, joined, "../", unit_also)
    html, n_kb = kb_refs.insert(html, "ch5", pages, joined, "../", [link])
    ok(n_also == 1 and n_kb == 1 and 0 < html.find('class="salso"') < html.find('class="skb"') < html.find('id="zz-next"'),
       "kb_refs.insert: the KB box does not follow the see-also box inside the section")
    # The page hbkb is in the bar of every page and slide viewer.
    bars = 0
    for f in sorted(OUT.rglob("*.html")):
        text = f.read_text(encoding="utf-8")
        start = text.find('<nav class="snav"')
        if start < 0:
            continue
        bars += 1
        bar = text[start:text.find("</nav>", start)]
        rel = f.relative_to(OUT).as_posix()
        here = rel == "hbkb/index.html"
        ok(('data-site-key="hbkb"' in bar) != here and (not here or 'aria-current="page"' in bar),
           f"{rel}: the page hbkb is not in the bar")
    ok(bars > 60, f"only {bars} bars checked for the page hbkb")


def check_ui(pages: dict) -> None:
    """The shared stylesheet of the controls (ui/README.md)."""
    ok((OUT / nav.UI).exists(), f"{nav.UI} is missing: run pnpm build in SP")
    bar_only = {p["site_path"] for p in pages["pages"] if p.get("ui") == "bar"}
    ok(all(p.get("ui") in (None, "bar") for p in pages["pages"]), "pages.json: an unknown value of \"ui\"")
    for f in sorted(OUT.rglob("index.html")):
        rel = f.relative_to(OUT).as_posix()
        text = f.read_text(encoding="utf-8")
        link = nav.ui_link("../" * rel.count("/"))
        ok(text.count(link) == 1 and text.count(nav.UI) == 1, f"{rel}: {text.count(nav.UI)} links to {nav.UI}")
        before = text[: text.find(link)].rstrip()
        ok(before.endswith("</style>") and before.rfind(nav.CSS.strip()[:60]) > 0, f"{rel}: {nav.UI} does not follow the styles of the bar")
        own = re.search(r"<html\b[^>]*\bdata-ui=\"([^\"]*)\"", text)
        ok((own.group(1) if own else None) == ("bar" if rel in bar_only else None), f"{rel}: data-ui {own and own.group(1)}")


def main() -> None:
    pages = anchors.load_pages()
    check_units(pages)
    check_copy(pages)
    check_nav(pages)
    check_forbidden()
    if OUT.exists():
        check_outputs(pages)
        check_families(pages)
        check_documents(pages)
        check_links(pages)
        check_plain_links(pages)
        check_code_links(pages)
        check_image_boxes(pages)
        check_leaks()
        check_kb_boxes(pages)
        check_preview_rules()
        check_previews(pages)
        check_ui(pages)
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
