"""Hover previews for links and pictures on every page of the site (stage site:preview of the run codex-1214,
2026-12-15). The learner, 2026-12-14: "하이퍼링크 또는 <Image />에 onmouseover 를 하면 적절히 preview하는 기능도
넣을 것".

How it works
- Every page of the site and every deck viewer carries a small starter in its common script: nav.script() adds
  starter() for every page that lives in the site (the guide, a separate artifact, gets none). On the first pointer
  over a link or a picture (mouse or pen), or the first keyboard focus on a link, the starter loads the module
  preview.js from the site root. The module loads Floating UI (pinned UMD files from cdn.jsdelivr.net) and the
  preview data when it first needs them and keeps them.
- The preview data are small JSON files next to the pages they describe:
    <folder>/preview.json   one per site page (the main page: preview.json): the page's title, names and summary,
                            and for every anchor of the page that a link of the site points to: its heading, its
                            first sentences and its first figure
    outside.json            outside addresses the pages link to, with a title and our one-line Korean summary where we
                            have one (the KB list of the page hbkb, the source tables in sources.md, the pages that
                            live outside the site)
    decks/preview.json      every deck: publish batch, title, page count, class dates, thumbnail grid, session starts
    decks/preview-<B>.json  the first lines of every slide of the decks of publish batch B (the corrected text where
                            the deck has it, formulas as TeX with a plain form)
  build_site.py writes preview.js, outside.json and the page files (write_site()); decks_site.py writes the deck
  files (write_decks()).
- data-no-preview on an element turns the previews off for it and everything inside it.

Korean words the learner reads are in WORDS; everything else is English. Stdlib only (the deck files use
SP/decks/fix_tools.py for the plain form of formulas).
"""

from __future__ import annotations

import json
import posixpath
import re
import struct
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

HERE = Path(__file__).resolve().parent
SP = HERE.parent
OUT = HERE / "out"
MODULE = HERE / "preview.js"
VERSION = 1
MARK = "/*site-preview*/"          # the starter's first words: test_site.py counts it once per page
WORDS_SLOT = "/*WORDS*/{}"         # where module_text() puts WORDS into preview.js

WORDS = {
    "page_of": "{n}쪽 (전체 {total}쪽)",
    "session": "{n}{unit}",
    "pages_n": "교안 {n}쪽",
    "classes": "수업 {dates}",
    "no_class": "수업 날짜 없음",
    "text_only": "그림 없이 글만 있는 교안",
}

SNIPPET = 360     # characters of first sentences kept per anchor (the module shows fewer)
HEADING = 160     # characters of a heading
LINES = 4         # lines of a slide's text
LINE_CHARS = 150  # characters of those lines together
MIN_FIGURE = 64   # a picture narrower or lower than this (in CSS pixels) is an icon, not a figure

VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track",
        "wbr"}
RAW = {"script", "style", "template", "textarea", "title"}
HEADINGS = {"h1": 1, "h2": 2, "h3": 3, "h4": 4, "h5": 5, "h6": 6}
# A start tag of these closes an open <p> (HTML's "close a p element"); a table cell or a button is a scope.
CLOSES_P = {"address", "article", "aside", "blockquote", "details", "div", "dl", "fieldset", "figcaption", "figure",
            "footer", "form", "h1", "h2", "h3", "h4", "h5", "h6", "header", "hgroup", "hr", "main", "menu", "nav",
            "ol", "p", "pre", "section", "table", "ul"}
P_SCOPE = {"table", "td", "th", "caption", "button", "template", "svg", "math", "html"}
BLOCKS = CLOSES_P | {"li", "dd", "dt", "tr", "td", "th", "br", "caption", "summary", "body"}
# Never part of a snippet: scripts, pictures and controls, code and tables, folded text (quiz answers), boxes the
# site adds, and the marks of footnotes.
SKIP_TAGS = RAW | {"svg", "math", "button", "select", "input", "nav", "aside", "figure", "pre", "table", "details",
                   "noscript", "iframe", "canvas", "video", "audio", "form", "object", "label", "sup", "img",
                   "picture", "dialog", "menu"}
SKIP_CLASSES = {"snav-anchor", "sr", "sr-only", "visually-hidden", "sslide", "salso", "skb", "sfam", "snote",
                "spages", "lab-block", "lab-item", "fig3d", "fig-interactive", "kind", "tags", "refs", "snav-out",
                "where", "date"}
# A classed piece of these sits apart on the page (a number badge, a date, a file name): keep a space around its text.
APART = {"span", "code", "time", "small", "kbd", "var", "output", "mark"}
NO_TARGET = re.compile(r"^(?:code-|toc|site-)")   # anchors that never get a preview (code blocks, contents, kit)


# ------------------------------------------------------------------------------------------------ the starter
def starter(here: str, folders: list, folder: str | None = None, deck: str | None = None) -> str:
    """The code every page carries (inside its common script). here: the page's key ("decks/<id>" for a viewer);
    folders: the folders of the site pages that have a preview.json ("" for the main page); folder: this page's
    folder (None for a deck viewer); deck: the viewer's deck id."""
    config = json.dumps({"here": here, "folders": sorted(folders), "folder": folder, "deck": deck, "v": VERSION},
                        ensure_ascii=False, separators=(",", ":"))
    return MARK + r"""
(function(){
  'use strict';
  // Hover previews (site/preview.py): load the module on the first pointer over a link or a picture, or the first
  // keyboard focus on a link. Nothing on a device without hover, nothing for touch, nothing from a file.
  try { if (location.protocol === 'file:' || !window.matchMedia || matchMedia('(any-hover: none)').matches) return; }
  catch (e) { return; }
  var nav = document.getElementById('site-nav');
  if (!nav || nav.hasAttribute('data-site-external')) return;
  var cfg = __CONFIG__;
  cfg.root = nav.getAttribute('data-site-root') || '';
  var pending = null, loading = false;
  function wanted(t) {
    return t && t.nodeType === 1 && t.closest && t.closest('a[href],img') && !t.closest('[data-no-preview]');
  }
  function note(e) {
    if (e.type === 'pointerover') {
      if (e.pointerType !== 'mouse' && e.pointerType !== 'pen') return;
    } else {
      try { if (!e.target.matches(':focus-visible')) return; } catch (x) { return; }
    }
    if (!wanted(e.target)) return;
    pending = {type: e.type, target: e.target, x: e.clientX, y: e.clientY, t: Date.now()};
    if (loading) return;
    loading = true;
    var s = document.createElement('script');
    s.src = cfg.root + 'preview.js';
    s.async = true;
    s.onload = function () {
      off();
      if (window.SitePreview) window.SitePreview.boot(cfg, pending);
    };
    s.onerror = off;
    document.head.appendChild(s);
  }
  function gone(e) {
    if (!pending) return;
    if (e.type === 'pointerdown' || !pending.target.contains(e.relatedTarget)) pending = null;
  }
  function off() {
    document.removeEventListener('pointerover', note, true);
    document.removeEventListener('focusin', note, true);
    document.removeEventListener('pointerout', gone, true);
    document.removeEventListener('focusout', gone, true);
    document.removeEventListener('pointerdown', gone, true);
  }
  document.addEventListener('pointerover', note, true);
  document.addEventListener('focusin', note, true);
  document.addEventListener('pointerout', gone, true);
  document.addEventListener('focusout', gone, true);
  document.addEventListener('pointerdown', gone, true);
})();
""".replace("__CONFIG__", config)


def module_text() -> str:
    """preview.js as the site serves it: the module with WORDS put in."""
    text = MODULE.read_text(encoding="utf-8")
    if text.count(WORDS_SLOT) != 1:
        raise SystemExit(f"preview.py: {MODULE.name} must hold {WORDS_SLOT} once")
    return text.replace(WORDS_SLOT, json.dumps(WORDS, ensure_ascii=False, separators=(",", ":")))


def folder_of(site_path: str) -> str:
    """'ch13/index.html' -> 'ch13'; 'index.html' (the main page) -> ''."""
    return site_path.rsplit("/", 1)[0] if "/" in site_path else ""


def data_path(site_path: str) -> str:
    folder = folder_of(site_path)
    return f"{folder}/preview.json" if folder else "preview.json"


# ------------------------------------------------------------------------------------------------ a small DOM
class Node:
    __slots__ = ("attrs", "children", "parent", "tag")

    def __init__(self, tag: str, attrs: dict, parent):
        self.tag, self.attrs, self.children, self.parent = tag, attrs, [], parent

    def classes(self) -> set:
        return set((self.attrs.get("class") or "").split())

    def elements(self):
        return [c for c in self.children if isinstance(c, Node)]

    def walk(self):
        for c in self.children:
            if isinstance(c, Node):
                yield c
                yield from c.walk()


class Tree(HTMLParser):
    """A forgiving tree: end tags that the pages leave out (li, p, dt, dd, tr, td, th) close where HTML closes them."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = Node("#root", {}, None)
        self.cur = self.root
        self.raw = None
        self.ids: dict[str, Node] = {}

    def _close_nearest(self, names: set, stops: set) -> None:
        n = self.cur
        while n is not self.root:
            if n.tag in names:
                self.cur = n.parent
                return
            if n.tag in stops:
                return
            n = n.parent

    def handle_starttag(self, tag, attrs):
        if self.raw:
            return
        if tag == "li":
            self._close_nearest({"li"}, {"ul", "ol", "menu"})
        elif tag in ("dt", "dd"):
            self._close_nearest({"dt", "dd"}, {"dl"})
        elif tag == "tr":
            self._close_nearest({"tr"}, {"table", "thead", "tbody", "tfoot"})
        elif tag in ("td", "th"):
            self._close_nearest({"td", "th"}, {"tr", "table"})
        elif tag in ("thead", "tbody", "tfoot"):
            self._close_nearest({"thead", "tbody", "tfoot"}, {"table"})
        if tag in CLOSES_P:
            self._close_nearest({"p"}, P_SCOPE)
        a = {k: ("" if v is None else v) for k, v in attrs}
        node = Node(tag, a, self.cur)
        self.cur.children.append(node)
        if a.get("id") and a["id"] not in self.ids:
            self.ids[a["id"]] = node
        if tag in VOID:
            return
        if tag in RAW:
            self.raw = tag
        self.cur = node

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID and not self.raw:
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        if self.raw:
            if tag == self.raw:
                self.raw = None
                self.cur = self.cur.parent
            return
        n = self.cur
        while n is not self.root and n.tag != tag:
            n = n.parent
        if n is not self.root:
            self.cur = n.parent

    def handle_data(self, data):
        if not self.raw:
            self.cur.children.append(data)


def parse(html: str) -> Tree:
    tree = Tree()
    tree.feed(html)
    tree.close()
    return tree


def hidden(node: Node) -> bool:
    a = node.attrs
    return ("hidden" in a or a.get("aria-hidden") == "true"
            or re.search(r"display\s*:\s*none", a.get("style", "")) is not None)


def skipped(node: Node) -> bool:
    """Not part of a snippet; also a list of facts (a dl with a class) and a widget's live readout."""
    return (node.tag in SKIP_TAGS or bool(node.classes() & SKIP_CLASSES) or hidden(node) or "aria-live" in node.attrs
            or (node.tag == "dl" and bool(node.attrs.get("class"))))


def blocks_of(nodes: list, out: list | None = None) -> list:
    """The visible text of nodes as blocks (one per paragraph, list item, heading...), whitespace collapsed."""
    out = [""] if out is None else out
    for n in nodes:
        if isinstance(n, str):
            out[-1] += n
            continue
        if skipped(n) or n.tag in HEADINGS:
            if n.tag == "br":
                out.append("")
            continue
        block = n.tag in BLOCKS
        apart = not block and n.tag in APART and bool(n.attrs.get("class"))
        if block:
            out.append("")
        elif apart:
            out[-1] += " "
        blocks_of(n.children, out)
        if block:
            out.append("")
        elif apart:
            out[-1] += " "
    return out


def text_of(nodes: list) -> str:
    return " ".join(b for b in (re.sub(r"\s+", " ", x).strip() for x in blocks_of(nodes)) if b)


# ------------------------------------------------------------------------------------------------ text and formulas
MATH = re.compile(r"\\\((.+?)\\\)|\\\[(.+?)\\\]", re.DOTALL)
SENTENCE_END = re.compile("[.?!\u3002][\"'\u201d\u2019)\\]]*(?=\\s|$)")
# A period after an initial or a short abbreviation does not end a sentence (Kevin M. Lynch, e.g. this, Fig. 3).
ABBREV = re.compile(r"(?:^|[\s(\"'\u201c\u2018])(?:[A-Z]|e\.g|i\.e|cf|vs|al|etc|Fig|Eq|No|pp|Vol|vol|Dr|Mr|Ms|Prof|St|Jr)$")


def sentence_ends(text: str, limit: int | None = None) -> list[int]:
    """The offsets just after each sentence end of the text, up to `limit` (an initial or an abbreviation is none)."""
    stop = len(text) if limit is None else min(len(text), limit)
    return [m.end() for m in SENTENCE_END.finditer(text, 0, stop + 1)
            if m.end() <= stop and not (m.group(0)[0] == "." and ABBREV.search(text, 0, m.start()))]


def plain_tex(tex: str) -> str:
    """A formula as readable characters (SP/decks/fix_tools.plain_tex); a formula it cannot read loses its TeX marks."""
    if str(SP / "decks") not in sys.path:
        sys.path.insert(0, str(SP / "decks"))
    import fix_tools

    try:
        out = fix_tools.plain_tex(tex)
    except Exception:  # noqa: BLE001  (any formula the converter cannot read)
        out = ""
    if not out or "\\" in out:
        out = re.sub(r"\\[A-Za-z]+\s*|[{}\\]", " ", tex)
        out = re.sub(r"\s+", " ", out).strip()
    return out


def parts(text: str):
    """Text with \\( \\) and \\[ \\] formulas as the module reads it: a string when there is no formula, else a list of
    strings and {"m": TeX, "p": plain form} items (a display formula is shown inline in a preview)."""
    if "\\(" not in text and "\\[" not in text:
        return text
    out, at = [], 0
    for m in MATH.finditer(text):
        if m.start() > at:
            out.append(text[at:m.start()])
        tex = (m.group(1) if m.group(1) is not None else m.group(2)).strip()
        out.append({"m": tex, "p": plain_tex(tex)})
        at = m.end()
    if at < len(text):
        out.append(text[at:])
    return out if any(isinstance(x, dict) for x in out) else text


def plain_of(value) -> str:
    if isinstance(value, str):
        return value
    return "".join(x if isinstance(x, str) else x["p"] for x in value)


def first_sentences(text: str, limit: int = SNIPPET) -> str:
    """At most `limit` characters of the text: whole sentences where they fit, else cut at a space with '…'. A
    formula (\\( \\) or \\[ \\]) is never cut."""
    text = re.sub(r"\s+", " ", text).strip()
    if len(text) <= limit:
        return text
    spans = [(m.start(), m.end()) for m in MATH.finditer(text)]

    def inside(i: int) -> tuple[int, int] | None:
        return next(((a, b) for a, b in spans if a < i < b), None)

    ends = [end for end in sentence_ends(text, limit) if not inside(end - 1)]
    if ends and ends[-1] >= limit * 0.4:
        return text[:ends[-1]].strip()
    cut = text.rfind(" ", 0, limit)
    if cut < limit * 0.5:
        cut = limit - 1
    span = inside(cut)
    if span:
        cut = span[0]
    return text[:cut].rstrip(" ,;:") + "…"


# ------------------------------------------------------------------------------------------------ pictures
def image_size(path: Path) -> tuple[int, int] | None:
    """(width, height) from a PNG, GIF, WebP, JPEG or SVG file's header; None when it cannot be read."""
    try:
        data = path.read_bytes()
    except OSError:
        return None
    if data[:8] == b"\x89PNG\r\n\x1a\n" and len(data) >= 24:
        return struct.unpack(">II", data[16:24])
    if data[:6] in (b"GIF87a", b"GIF89a"):
        return struct.unpack("<HH", data[6:10])
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        kind = data[12:16]
        if kind == b"VP8 ":
            w, h = struct.unpack("<HH", data[26:30])
            return w & 0x3FFF, h & 0x3FFF
        if kind == b"VP8L":
            bits = int.from_bytes(data[21:25], "little")
            return (bits & 0x3FFF) + 1, ((bits >> 14) & 0x3FFF) + 1
        if kind == b"VP8X":
            return int.from_bytes(data[24:27], "little") + 1, int.from_bytes(data[27:30], "little") + 1
        return None
    if data[:2] == b"\xff\xd8":
        i = 2
        while i + 9 < len(data):
            if data[i] != 0xFF:
                i += 1
                continue
            marker = data[i + 1]
            if marker in (0xD8, 0x01) or 0xD0 <= marker <= 0xD7:
                i += 2
                continue
            length = struct.unpack(">H", data[i + 2:i + 4])[0]
            if 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
                h, w = struct.unpack(">HH", data[i + 5:i + 9])
                return w, h
            i += 2 + length
        return None
    head = data[:4096].decode("utf-8", errors="replace")
    m = re.search(r"<svg\b[^>]*>", head)
    if m:
        tag = m.group(0)
        w = re.search(r'\swidth="([\d.]+)(?:px)?"', tag)
        h = re.search(r'\sheight="([\d.]+)(?:px)?"', tag)
        if w and h:
            return round(float(w.group(1))), round(float(h.group(1)))
        box = re.search(r'\sviewBox="[\d.\s-]+?\s([\d.]+)\s+([\d.]+)"', tag)
        if box:
            return round(float(box.group(1))), round(float(box.group(2)))
    return None


def figure_of(img: Node, folder: str, out_dir: Path) -> dict | None:
    """{s: path from the site root, w, h, a: alt} for a content picture; None for an icon, a sprite, a picture of the
    slide kit, a picture inside a link or one that is not a file of the site."""
    src = img.attrs.get("src", "")
    if not src or src.startswith(("data:", "blob:", "http:", "https:", "//")):
        return None
    n = img.parent
    while n is not None:
        if n.tag == "a" or n.classes() & {"sslide", "sdeck", "dk-frame", "fig3d", "fig-interactive"}:
            return None
        n = n.parent
    path = posixpath.normpath(posixpath.join(folder, unquote(src.split("#")[0].split("?")[0])))
    if path.startswith(("..", "decks/")):
        return None
    w, h = img.attrs.get("width", ""), img.attrs.get("height", "")
    size = (int(w), int(h)) if w.isdigit() and h.isdigit() else image_size(out_dir / path)
    if not size or not (out_dir / path).is_file():
        return None
    if size[0] < MIN_FIGURE or size[1] < MIN_FIGURE / 2:
        return None
    alt = re.sub(r"\s+", " ", img.attrs.get("alt", "")).strip()
    fig = {"s": path, "w": size[0], "h": size[1]}
    if alt:
        fig["a"] = first_sentences(alt, 160)
    return fig


def first_figure(nodes: list, folder: str, out_dir: Path) -> dict | None:
    for n in nodes:
        if not isinstance(n, Node) or n.tag in RAW or hidden(n) or n.classes() & {"sslide", "salso", "skb", "sfam"}:
            continue
        if n.tag == "details":
            continue
        if n.tag == "img":
            fig = figure_of(n, folder, out_dir)
            if fig:
                return fig
            continue
        fig = first_figure(n.children, folder, out_dir)
        if fig:
            return fig
    return None


# ------------------------------------------------------------------------------------------------ one anchor
def heading_level(node: Node) -> int:
    return HEADINGS.get(node.tag, 0)


def first_heading(node: Node) -> Node | None:
    """The first heading inside node, outside the boxes and folds a snippet skips."""
    for c in node.children:
        if not isinstance(c, Node) or hidden(c):
            continue
        if heading_level(c):
            return c
        if skipped(c):
            continue
        found = first_heading(c)
        if found is not None:
            return found
    return None


def lead_block(node: Node) -> Node | None:
    """A short first block (a title line such as the KB list's p.kt) that more text follows; else None."""
    kids = [c for c in node.children if isinstance(c, Node) or c.strip()]
    if len(kids) < 2 or not isinstance(kids[0], Node) or kids[0].tag not in ("p", "div", "span", "b", "strong"):
        return None
    first = text_of(kids[0].children)
    return kids[0] if 0 < len(first) <= 100 and text_of(kids[1:]) else None


def section_nodes(heading: Node) -> list:
    """What follows a heading up to the next heading of the same or a higher level among its siblings; when that is
    almost nothing (a heading inside its own header), the parent's following siblings too."""
    level = heading_level(heading)
    out: list = []

    def follow(node: Node) -> None:
        sibs = node.parent.children
        for s in sibs[sibs.index(node) + 1:]:
            if isinstance(s, Node):
                if heading_level(s) and heading_level(s) <= level:
                    return
                h = first_heading(s)
                if h is not None and heading_level(h) <= level and s.tag in ("section", "article", "header", "div"):
                    return
            out.append(s)

    follow(heading)
    parent = heading.parent
    if len(text_of(out)) < 40 and parent is not None and parent.parent is not None \
            and parent.tag not in ("body", "main", "section", "article", "#root", "html"):
        follow(parent)
    return out


def entry(node: Node, folder: str, out_dir: Path) -> dict | None:
    """{h: heading, t: first sentences, f: first figure} of the element with an anchor; None when it has no text."""
    head: Node | None = None
    content: list
    if heading_level(node):
        head, content = node, section_nodes(node)
    elif node.tag == "tr":
        cells = [c for c in node.elements() if c.tag in ("td", "th")]
        head, content = (cells[0], cells[1:]) if cells else (None, node.children)
    elif node.tag == "dt" and node.parent is not None:
        sibs = node.parent.elements()
        after = sibs[sibs.index(node) + 1:]
        stop = next((i for i, c in enumerate(after) if c.tag == "dt"), len(after))
        head, content = node, after[:stop]
    else:
        kids = node.elements()
        if kids and kids[0].tag == "header" and not skipped(kids[0]):
            head = first_heading(kids[0]) or kids[0]
        else:
            head = first_heading(node)
        if head is None:
            strong = next((n for n in node.walk() if n.tag in ("strong", "b") and not skipped(n)), None)
            lead = text_of(node.children)
            if strong is not None and text_of(strong.children) and lead.startswith(text_of(strong.children)[:20]):
                head = strong
        if head is None:
            head = lead_block(node)
        content = node.children
    h = re.sub(r"\s+", " ", text_of(head.children)).strip() if head is not None else ""
    if head is not None and head is not node:
        line = set()
        n = head.parent
        while n is not None:
            line.add(id(n))
            n = n.parent

        def without(nodes: list) -> list:
            kept = []
            for c in nodes:
                if c is head:
                    continue
                if isinstance(c, Node) and id(c) in line:
                    clone = Node(c.tag, c.attrs, c.parent)
                    clone.children = without(c.children)
                    kept.append(clone)
                else:
                    kept.append(c)
            return kept

        content = without(content)
    t = first_sentences(text_of(content))
    if node.tag == "figure":
        cap = next((n for n in node.walk() if n.tag == "figcaption"), None)
        if cap is not None:
            t = first_sentences(re.sub(r"\s+", " ", text_of(cap.children)))
    fig = first_figure([node] if node.tag in ("figure", "img") else content, folder, out_dir)
    if not h and not t and not fig:
        return None
    out = {}
    if h:
        out["h"] = parts(first_sentences(h, HEADING))
    if t:
        out["t"] = parts(t)
    if fig:
        out["f"] = fig
    return out


# ------------------------------------------------------------------------------------------------ the site pages
HREF = re.compile(r'\bhref="([^"]*)"')


def link_targets(out_dir: Path) -> dict:
    """{site path: set of anchors} that the links of the built pages point to (the pages and the deck viewers)."""
    targets: dict[str, set] = {}
    for f in sorted(out_dir.rglob("*.html")):
        rel = f.relative_to(out_dir).as_posix()
        here = posixpath.dirname(rel)
        for href in HREF.findall(f.read_text(encoding="utf-8")):
            href = href.replace("&amp;", "&")
            parts_ = urlsplit(href)
            if parts_.scheme or parts_.netloc or not parts_.fragment:
                continue
            path = rel if not parts_.path else posixpath.normpath(posixpath.join(here, unquote(parts_.path)))
            if path.endswith("/"):
                path += "index.html"
            targets.setdefault(path, set()).add(unquote(parts_.fragment))
    return targets


def page_data(page: dict, html: str, anchors: set, out_dir: Path) -> dict:
    folder = folder_of(page["site_path"])
    tree = parse(html)
    names = []
    for field in ("title", "label", "panel"):
        if page.get(field) and page[field] not in names:
            names.append(page[field])
    sections = {}
    for anchor in sorted(anchors):
        node = tree.ids.get(anchor)
        if node is None or NO_TARGET.match(anchor):
            continue
        item = entry(node, folder, out_dir)
        if item:
            short = node.attrs.get("data-short")
            if short:
                item["s"] = short
            sections[anchor] = item
    return {"v": VERSION, "key": page["key"], "title": page["title"], "names": names, "sum": page.get("summary", ""),
            "sec": sections}


def write_json(path: Path, data: dict) -> bool:
    text = json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n"
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists() and path.read_text(encoding="utf-8") == text:
        return False
    path.write_text(text, encoding="utf-8", newline="\n")
    return True


# ------------------------------------------------------------------------------------------------ outside addresses
def out_key(url: str) -> str:
    """The form both sides compare an outside address in: scheme://host/path (decoded, no trailing slash) plus query."""
    p = urlsplit(url)
    path = unquote(p.path)
    if len(path) > 1 and path.endswith("/"):
        path = path[:-1]
    return f"{p.scheme}://{p.netloc.lower()}{path}" + (f"?{p.query}" if p.query else "")


class _KbList(HTMLParser):
    """The KB list of the page hbkb: li id=kb-...: p.kt a (address, title) and p.kl (our Korean line)."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.items: list[dict] = []
        self.where = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "li" and (a.get("id") or "").startswith("kb-"):
            self.items.append({"url": "", "t": "", "s": ""})
        elif self.items and tag == "a" and self.where is None and not self.items[-1]["url"] \
                and (a.get("href") or "").startswith("https://"):
            self.items[-1]["url"] = a["href"]
            self.where = "t"
        elif self.items and tag == "p" and "kl" in (a.get("class") or "").split() and not self.items[-1]["s"]:
            self.where = "s"

    def handle_endtag(self, tag):
        if (tag == "a" and self.where == "t") or (tag == "p" and self.where == "s"):
            self.where = None

    def handle_data(self, data):
        if self.where and self.items:
            self.items[-1][self.where] += data


SOURCE_HEAD = re.compile(r"^#{2,3} (?:\d+\. )?(.+?)\s*$")
SOURCE_URL = re.compile(r"^- 주소: (https?://\S+?)[.,]?(?:\s|$)")
WHAT = re.compile(r"^- 무엇인가: (.+)$")


def sources_md(path: Path) -> dict:
    """{address: {t: title}} from a facts file: a heading '## N. <title>' followed by '- 주소: <address>', and a table
    row whose cell holds an address in backquotes (the title is the row's second cell)."""
    out: dict[str, dict] = {}
    title, last = "", None
    for line in path.read_text(encoding="utf-8").splitlines():
        head = SOURCE_HEAD.match(line)
        if head:
            title, last = head.group(1).strip(), None
            continue
        m = SOURCE_URL.match(line)
        if m and title:
            last = m.group(1)
            out[last] = {"t": title}
            continue
        what = WHAT.match(line)
        if what and last:
            text = what.group(1).strip()
            ends = sentence_ends(text)
            out[last]["s"] = first_sentences(text[:ends[0]] if ends else text, 200)
            continue
        if line.startswith("|") and "http" in line:
            cells = [c.strip() for c in line.strip("|").split("|")]
            for cell in cells[2:]:
                u = re.search(r"`(https?://[^`\s]+)`", cell)
                if u and len(cells) > 1:
                    out.setdefault(u.group(1), {"t": re.sub(r"[`*]", "", cells[1])[:160]})
    return out


SOURCE_FILES = ("robotics/ch11/sources.md", "robotics/ch13/sources.md", "robotics/team/sources.md", "dwa/sources.md")


def outside_data(pages: dict, out_dir: Path) -> dict:
    """outside.json: the outside addresses that the built pages link to and that we hold a title or summary for."""
    known: dict[str, dict] = {}
    for name in SOURCE_FILES:
        path = SP / name
        if path.exists():
            for url, item in sources_md(path).items():
                known.setdefault(out_key(url), item)
    hbkb = next((p for p in pages["pages"] if p["key"] == "hbkb"), None)
    if hbkb and (SP / hbkb["source"]).exists():
        kb = _KbList()
        kb.feed((SP / hbkb["source"]).read_text(encoding="utf-8"))
        for item in kb.items:
            if item["url"]:
                entry_ = {"t": re.sub(r"\s+", " ", item["t"]).strip()}
                line = re.sub(r"\s+", " ", item["s"]).strip()
                if line:
                    entry_["s"] = line
                known[out_key(item["url"])] = entry_
    for page in pages["pages"]:
        if page.get("separate") and page.get("url"):
            known[out_key(page["url"])] = {"t": page["title"], "s": page.get("summary", "")}
    used = set()
    for f in sorted(out_dir.rglob("*.html")):
        for href in HREF.findall(f.read_text(encoding="utf-8")):
            href = href.replace("&amp;", "&")
            if href.startswith(("http://", "https://")):
                used.add(out_key(href))
    links = {k: v for k, v in sorted(known.items()) if k in used}
    return {"v": VERSION, "links": links}


# ------------------------------------------------------------------------------------------------ the site
def write_site(pages: dict, joined: set, out_dir: Path = OUT) -> list:
    """preview.js, outside.json and the preview.json of every joined page, from the pages in out_dir. Returns the
    paths it wrote (from the site root)."""
    import nav

    written = []
    module = module_text()
    target = out_dir / "preview.js"
    if not target.exists() or target.read_text(encoding="utf-8") != module:
        target.write_text(module, encoding="utf-8", newline="\n")
        written.append("preview.js")
    if write_json(out_dir / "outside.json", outside_data(pages, out_dir)):
        written.append("outside.json")
    targets = link_targets(out_dir)
    for page in pages["pages"]:
        if page["key"] not in joined or not nav.in_site(page):
            continue
        html_path = out_dir / page["site_path"]
        if not html_path.exists():
            continue
        data = page_data(page, html_path.read_text(encoding="utf-8"), targets.get(page["site_path"], set()), out_dir)
        if write_json(out_dir / data_path(page["site_path"]), data):
            written.append(data_path(page["site_path"]))
    return written


# ------------------------------------------------------------------------------------------------ the decks
def slide_lines(text: str):
    """The first lines of a slide's text (at most LINES lines, LINE_CHARS characters), formulas kept whole."""
    lines = [re.sub(r"[ \t]+", " ", x).strip() for x in text.split("\n")]
    lines = [x for x in lines if x][:LINES]
    out, used = [], 0
    for line in lines:
        if used + len(line) > LINE_CHARS:
            room = LINE_CHARS - used
            if room > 20:
                out.append(first_sentences(line, room))
            break
        out.append(line)
        used += len(line) + 1
    return parts("\n".join(out))


def deck_files(records: dict, index: dict, batches: dict) -> dict:
    """{file name under decks/: data}: preview.json (every deck) and preview-<B>.json (the slide lines of batch B)."""
    decks = {d["id"]: d for d in index["decks"]}
    batch_of = {deck_id: name for name, ids in batches.items() for deck_id in ids}
    summary: dict[str, dict] = {}
    lines: dict[str, dict] = {name: {} for name in batches}
    for deck_id, record in records.items():
        deck = decks[deck_id]
        item = {"b": batch_of[deck_id], "t": deck["name"], "s": deck["short"], "n": record["page_count"],
                "d": deck["dates"], "u": deck.get("unit", "차시")}
        if record.get("text_only"):
            item["x"] = 1
        thumbs = record["thumbs"]
        if thumbs:
            grid = []
            for t in thumbs:
                first, last = t["pages"]
                cell_w = record["pages"][first - 1]["thumb"]["w"]
                cell_h = record["pages"][first - 1]["thumb"]["h"]
                for n in range(first, last + 1):
                    i = n - first
                    th = record["pages"][n - 1]["thumb"]
                    if (th["sprite"], th["x"], th["y"], th["w"], th["h"]) != (
                            t["file"], (i % t["cols"]) * cell_w, (i // t["cols"]) * cell_h, cell_w, cell_h):
                        raise SystemExit(f"preview.py: {deck_id} page {n}: the thumbnail is not on the sprite's grid")
                grid.append({"f": t["file"], "a": first, "z": last, "c": t["cols"], "w": cell_w, "h": cell_h,
                             "W": t["w"], "H": t["h"]})
            item["th"] = grid
        if deck["sessions"]:
            item["ss"] = [[s["page"], s["n"], s.get("topic", "")] for s in sorted(deck["sessions"], key=lambda s: s["page"])]
        summary[deck_id] = item
        fixed = record.get("fixed")
        texts = [p["text"] for p in fixed["pages"]] if fixed else [p["text"] for p in record["pages"]]
        lines[batch_of[deck_id]][deck_id] = [slide_lines(t) for t in texts]
    files = {"preview.json": {"v": VERSION, "decks": summary}}
    for name, decks_ in lines.items():
        files[f"preview-{name}.json"] = {"v": VERSION, "batch": name, "decks": decks_}
    return files


def write_decks(out_decks: Path, records: dict, index: dict, batches: dict) -> tuple[list, list]:
    """Write the deck files under out_decks; returns (all file names, the names written now)."""
    names, written = [], []
    for name, data in deck_files(records, index, batches).items():
        names.append(name)
        if write_json(out_decks / name, data):
            written.append(name)
    return names, written


if __name__ == "__main__":
    # A look at one page's data: python preview.py <key>
    sys.path.insert(0, str(HERE))
    import anchors

    pages_ = anchors.load_pages()
    key = sys.argv[1] if len(sys.argv) > 1 else pages_["site"]["main"]
    page_ = next(p for p in pages_["pages"] if p["key"] == key)
    html_ = (OUT / page_["site_path"]).read_text(encoding="utf-8")
    data_ = page_data(page_, html_, link_targets(OUT).get(page_["site_path"], set()), OUT)
    print(json.dumps(data_, ensure_ascii=False, indent=1)[:6000])
