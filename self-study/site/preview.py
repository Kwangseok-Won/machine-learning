"""Hover previews for links and pictures on every page of the site (stage site:preview of the run codex-1214,
2026-12-15). The learner, 2026-12-14: "하이퍼링크 또는 <Image />에 onmouseover 를 하면 적절히 preview하는 기능도
넣을 것".

How it works
- Every page of the site and every deck viewer carries a small starter in its common script: nav.script() adds
  starter() for every page that lives in the site (the guide, a separate artifact, gets none). On the first pointer
  that moves over a link or a picture (mouse or pen), or the first keyboard focus on a link, the starter loads the
  module preview.js from the site root. The module loads Floating UI (pinned UMD files from cdn.jsdelivr.net) and the
  preview data when it first needs them and keeps them.
- The preview data are small JSON files:
    preview-<name>.json     the site pages by folder, {"pages": {"ch1": ...}} (the main page: preview.json). Pages whose
                            folders differ only in their last digit share a file, and so do the pages with little
                            data (preview-etc.json, data_path()). Of every page: its
                            title, names and summary, and for every anchor that a link with a preview points to: its
                            heading, its first sentences, its first figure, or the first lines of its code
    outside.json            outside addresses the pages link to, with a title and our one-line Korean summary where we
                            have one (the KB list of the page hbkb, the facts files sources.md, the source tables of
                            the pages, the pages that live outside the site)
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
import unicodedata
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

import moved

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
    "redrawn": "글과 그림을 다시 그린 교안",
    "several": "자료 {n}개를 묶은 설명: ",
}
CELL = "셀"       # a notebook's cell in a heading of the data ("셀 9"), as the notebook pages name it

SNIPPET = 360     # characters of first sentences kept per anchor (the module shows fewer)
HEADING = 160     # characters of a heading
LINES = 4         # lines of a slide's text
LINE_CHARS = 150  # characters of those lines together
MIN_FIGURE = 64   # a picture narrower or lower than this (in CSS pixels) is an icon, not a figure
CODE_LINES = 8    # lines of a code block (blank ones not counted)
CODE_CHARS = 90   # characters of one of those lines
CODE_AFTER = 80   # a code block after at most this much text is what its anchor is about (a script, a cell, a question)
LABEL = 60        # characters of a number or a label that may stand before the heading of a target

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
# site adds, the marks of footnotes, labels of code blocks, empty cells and placeholders that a script replaces.
SKIP_TAGS = RAW | {"svg", "math", "button", "select", "input", "nav", "aside", "figure", "pre", "table", "details",
                   "noscript", "iframe", "canvas", "video", "audio", "form", "object", "label", "img", "picture",
                   "dialog", "menu"}
SKIP_CLASSES = {"snav-anchor", "sr", "sr-only", "visually-hidden", "sslide", "salso", "skb", "sfam", "snote",
                "spages", "lab-block", "lab-item", "fig3d", "fig-interactive", "kind", "tags", "refs", "snav-out",
                "where", "date", "snip-label", "lab", "lab-wait", "lk", "none", "ktag"}
SKIP_SPANS = {"nb", "pr"}   # the badge of a term not used yet; the prompt of a notebook's cell (In [48]:)
# A classed piece of these sits apart on the page (a number badge, a date, a file name): keep a space around its text.
APART = {"span", "code", "time", "small", "kbd", "var", "output", "mark"}
LEAD_NUMBER = re.compile("^\\W*\\d{1,3} \u00b7 ")   # a section's number badge before its first sentence
PLACEHOLDER = {"demo"}   # a box that holds only the words "loading" until its script fills it
NO_TARGET = re.compile(r"^(?:code-|toc|site-)")   # anchors that never get a preview (code blocks, contents, kit)
DECK_CARD = re.compile(r"^deck-")   # on the main page: a deck's card, previewed as its deck (decks/preview.json)
# Links without a preview, as preview.js names them in LINK_OFF: the data hold only what the other links point to.
LINK_OFF_TAGS = {"nav", "button"}
LINK_OFF_CLASSES = {"snav", "spages", "sfam", "shelf", "snav-anchor", "dk-head", "dk-practice", "sdeck", "lab-file"}
LINK_OFF_ROLES = {"button", "tab", "menuitem", "slider", "switch"}
OUTPUT = {"out", "o", "err"}        # a code block that shows what a program printed
TERM_PAGES = {"glossary"}           # pages whose h3 headings are terms, each with its definition
NUMBERED = re.compile(r"\d+번")      # a heading that only counts: a question's number says nothing of the question
QUESTIONS = re.compile(r"\d+(?:~\d+)?번")   # how the line under a chapter of the practice questions begins


# ------------------------------------------------------------------------------------------------ the starter
def starter(here: str, folders: list, folder: str | None = None, deck: str | None = None) -> str:
    """The code every page carries (inside its common script). here: the page's key ("decks/<id>" for a viewer);
    folders: the folders of the site pages that have preview data ("" for the main page); folder: this page's
    folder (None for a deck viewer); deck: the viewer's deck id."""
    config = json.dumps({"here": here, "folders": sorted(folders), "folder": folder, "deck": deck, "v": VERSION},
                        ensure_ascii=False, separators=(",", ":"))
    return MARK + r"""
(function(){
  'use strict';
  // Hover previews (site/preview.py): load the module when a pointer first moves over a link or a picture, or a link
  // first gets the keyboard focus. Nothing on a device without hover, nothing for touch, nothing from a file. The bar
  // and the lists of contents (nav) load nothing: their links have no previews.
  try { if (location.protocol === 'file:' || !window.matchMedia || matchMedia('(any-hover: none)').matches) return; }
  catch (e) { return; }
  var nav = document.getElementById('site-nav');
  if (!nav || nav.hasAttribute('data-site-external')) return;
  var cfg = __CONFIG__;
  cfg.root = nav.getAttribute('data-site-root') || '';
  var pending = null, loading = false;
  function wanted(t) {
    return t && t.nodeType === 1 && t.closest && t.closest('a[href],img') && !t.closest('nav,[data-no-preview]');
  }
  function note(e) {
    if (e.type === 'pointermove') {
      if (e.buttons || (e.pointerType !== 'mouse' && e.pointerType !== 'pen')) return;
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
  // A pointer that leaves says nothing about a focus: a Tab can scroll the page under a still pointer.
  function gone(e) {
    if (!pending) return;
    var leave = pending.type === 'focusin' ? 'focusout' : 'pointerout';
    if (e.type === 'pointerdown' || (e.type === leave && !pending.target.contains(e.relatedTarget))) pending = null;
  }
  function off() {
    document.removeEventListener('pointermove', note, true);
    document.removeEventListener('focusin', note, true);
    document.removeEventListener('pointerout', gone, true);
    document.removeEventListener('focusout', gone, true);
    document.removeEventListener('pointerdown', gone, true);
  }
  document.addEventListener('pointermove', note, {capture: true, passive: true});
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


# Pages whose preview data goes into one file (data_path); preview.js has the same list.
SHARED = ("cone", "depth", "detgrad", "dwa", "glossary", "labcopy", "linalg", "materials", "parts", "pyreview",
          "rank", "slamdeep", "solutions", "symbols", "trainer", "wiki")


def data_path(site_path: str) -> str:
    """The file, from the site root, that holds the data of a site page; preview.js has the same rule (dataFile()).
    Pages whose folders differ only in their last digit share one: preview-ch.json holds ch1 to ch9, preview-ch1.json
    ch10 to ch19, preview-ch2.json ch20 to ch24, preview-midterm.json midterm and midterm1 to midterm5. The pages of SHARED have little data and share
    preview-etc.json. One version of the site may hold 511 files; with a file of its own for each of its 45 pages the
    site had 517 (2026-12-22), and with the decks of 2026-12-23 there were 509."""
    folder = folder_of(site_path)
    name = re.sub("[0-9]$", "", folder)
    return f"preview-{'etc' if name in SHARED else name}.json" if folder else "preview.json"


def deck_tools():
    """SP/decks/fix_tools.py, which turns formulas into readable characters."""
    if str(SP / "decks") not in sys.path:
        sys.path.insert(0, str(SP / "decks"))
    import fix_tools

    return fix_tools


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
    """Not part of a snippet; also a list of facts (a dl with a class), a widget's live readout and the line of files
    and slides beside a widget's title."""
    # Collapsing an index section must not hide it from link previews.
    if node.tag == "details" and "index-fold" in node.classes():
        return False
    return (node.tag in SKIP_TAGS or bool(node.classes() & SKIP_CLASSES) or hidden(node) or "aria-live" in node.attrs
            or (node.tag == "dl" and bool(node.attrs.get("class")))
            or (node.tag == "span" and (bool(node.classes() & SKIP_SPANS)
                                        or (node.parent is not None and "w-head" in node.parent.classes())))
            or stands_alone(node))


def stands_alone(node: Node) -> bool:
    """A link after the paragraphs of its block, outside any sentence (the glossary's way to a chapter)."""
    if node.tag != "a" or node.parent is None or node.parent.tag not in ("article", "section", "div"):
        return False
    beside = node.parent.children
    return any(isinstance(c, Node) and c.tag == "p" for c in beside) and not any(isinstance(c, str) and c.strip() for c in beside)


def script_text(text: str, sup: bool) -> str:
    """A superscript or subscript in characters: x₁, or e^(zᵢ) where a character has no small form (the table is in
    SP/decks/fix_tools.py)."""
    out = deck_tools()._script(text.replace(" ", ""), sup)
    return f"{out[0]}({out[1:]})" if len(out) > 2 and out[0] in "^_" and out[1] != "(" else out


def blocks_of(nodes: list, out: list | None = None) -> list:
    """The visible text of nodes as blocks (one per paragraph, list item, heading...), whitespace collapsed."""
    out = [""] if out is None else out
    before = None
    for n in nodes:
        link, before = isinstance(n, Node) and n.tag == "a" and isinstance(before, Node) and before.tag == "a", n
        if isinstance(n, str):
            out[-1] += n
            continue
        if link:
            out[-1] += " "
        if skipped(n) or n.tag in HEADINGS:
            if n.tag == "br":
                out.append("")
            continue
        if n.tag in ("sup", "sub"):
            if not any(x.tag == "a" for x in n.walk()):   # with a link in it: the mark of a footnote
                out[-1] += script_text(text_of(n.children), n.tag == "sup")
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


# The end of a block that needs no mark before the next one: a sentence's end, a colon or comma, a display formula.
ENDED = re.compile("(?:[.?!:;,\u2026\u00b7\u3002][\"'\u201d\u2019)\\]]*|\\\\\\])$")


def text_of(nodes: list) -> str:
    """The text of nodes in one line. A dot stands between blocks when the first ends no sentence (list items, cells,
    labels). A longer block that says the same as one before it is left out (the stock sentence of the questions)."""
    out, seen = "", set()
    for block in blocks_of(nodes):
        block = re.sub(r"\s+", " ", block).strip()
        if len(block) > 12 and block in seen:
            continue
        seen.add(block)
        if block:
            apart = " " if ENDED.search(out) or block.startswith("\\[") else " \u00b7 "
            out += (apart if out else "") + block
    return out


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
    try:
        out = deck_tools().plain_tex(tex)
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
    almost nothing (a heading inside its own header), the parent's following siblings too. The line right after the
    heading of a chapter of the practice questions (p.where: its questions and the manuscript) belongs to it; the
    heads of the questions (their number and the chapter again) do not."""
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
    first = next((i for i, n in enumerate(out) if isinstance(n, Node)), None)
    if first is not None and "where" in out[first].classes() and QUESTIONS.match(text_of(out[first].children)):
        out[first] = part_of(out[first], out[first].children, {})
    return pruned(out, lambda n: "qh" in n.classes())


def part_of(node: Node, children: list, attrs: dict | None = None) -> Node:
    """The node with other children (and attributes); the page's own tree stays as it is."""
    part = Node(node.tag, node.attrs if attrs is None else attrs, node.parent)
    part.children = children
    return part


def pruned(nodes: list, drop) -> list:
    """The nodes without the ones that `drop` names, at any depth."""
    kept = []
    for n in nodes:
        if isinstance(n, Node):
            if drop(n):
                continue
            inner = pruned(n.children, drop)
            if len(inner) != len(n.children) or any(a is not b for a, b in zip(inner, n.children, strict=True)):
                n = part_of(n, inner)
        kept.append(n)
    return kept


def nodes_before(nodes: list, found, closed=None) -> tuple[list, Node | None]:
    """What stands before the first node that `found` names, and that node (None when there is none). It is not looked
    for inside the nodes that `closed` names."""
    kept: list = []
    for n in nodes:
        if isinstance(n, Node):
            if found(n):
                return kept, n
            if closed is None or not closed(n):
                inner, hit = nodes_before(n.children, found, closed)
                if hit is not None:
                    return [*kept, part_of(n, inner)], hit
        kept.append(n)
    return kept, None


def is_code(node: Node) -> bool:
    """A block of program code, not of what a program printed."""
    return node.tag == "pre" and not node.classes() & OUTPUT and node.attrs.get("data-lang") != "text"


def folded(node: Node) -> bool:
    """A fold (a solution, say) or a box that a snippet leaves out: the code in it is not what its surroundings show."""
    return node.tag in ("details", "aside", "nav", "table") or bool(node.classes() & SKIP_CLASSES)


def code_lines(node: Node) -> str:
    """The first lines of a code block without the blank ones (also a comment's), and a last line '…' when more
    follow."""
    def raw(n: Node) -> str:
        return "".join(c if isinstance(c, str) else raw(c) for c in n.children)

    lines = [x.expandtabs(4).rstrip() for x in raw(node).split("\n")]
    lines = [x for x in lines if x.strip() not in ("", "#")]
    margin = min((len(x) - len(x.lstrip()) for x in lines), default=0)
    shown = [x[margin:] if len(x) - margin <= CODE_CHARS else x[margin:margin + CODE_CHARS].rstrip() + "…" for x in lines[:CODE_LINES]]
    return "\n".join(shown + (["…"] if len(lines) > CODE_LINES else []))


def caption_of(node: Node) -> str:
    """The caption of an element that holds only figures: the paragraph p.pair-cap after a figure pair, else its first
    figcaption."""
    after = node.parent.elements()[node.parent.elements().index(node) + 1:][:1] if node.parent is not None else []
    if after and "pair-cap" in after[0].classes():
        return text_of([c for c in after[0].children if not (isinstance(c, Node) and "k" in c.classes())])
    cap = next((n for n in node.walk() if n.tag == "figcaption"), None)
    return text_of(cap.children) if cap is not None else ""


def one(node: Node, name: str) -> Node | None:
    """The first element with this class inside node."""
    return next((n for n in node.walk() if name in n.classes()), None)


def named_parts(node: Node) -> tuple[str, list] | None:
    """Heading and content of the targets that hold their name in parts of their own: a class day of the main page
    (its date and the names of its lessons), an example of the lab list (section and name), a notebook's cell (the
    notebook and the cell's number, as the pages count it). None for every other target."""
    kinds = node.classes()
    if node.tag == "li" and "day" in kinds and one(node, "day-date"):
        date = [n for n in one(node, "day-date").elements() if n.classes() & {"md", "dow"}]
        lessons = [text_of(n.children) for n in node.walk() if n.tag == "h3"]
        return " \u00b7 ".join([" ".join(text_of(n.children) for n in date), *dict.fromkeys(lessons)]), \
            pruned(node.children, lambda n: "day-date" in n.classes())
    if "lab-item" in kinds and one(node, "lab-name"):
        name = [n for n in (one(node, "lab-sec"), one(node, "lab-name")) if n is not None]
        rest = []
        for n in one(node, "lab-name").parent.elements():   # the file and how its run ended, each a piece of its own
            if n not in name:
                rest.append(Node("p", {}, node))
                rest[-1].children = [n]
        return " ".join(text_of(n.children) for n in name), rest
    if "cell" in kinds and re.search(r"-c\d+$", node.attrs.get("id", "")):
        above = node.parent
        while above is not None and first_heading(above) is None:
            above = above.parent
        title = text_of(first_heading(above).children) if above is not None else ""
        return f"{CELL} {node.attrs['id'].rsplit('-c', 1)[1]} \u00b7 {title}", node.children
    return None


def entry(node: Node, folder: str, out_dir: Path) -> dict | None:
    """{h: heading, t: first sentences, c: first lines of code, f: first figure} of the element with an anchor; None
    when it has none of them. d: 1 marks a target whose heading does not say what it holds (a term with its
    definition, a question's number): its preview shows also under a link that carries the same words."""
    head: Node | None = None
    content: list
    parts_ = named_parts(node)
    if parts_:
        h, content = parts_
    elif heading_level(node):
        head, content = node, section_nodes(node)
    elif node.tag == "tr":
        cells = [c for c in node.elements() if c.tag in ("td", "th")]
        head, content = (cells[0], cells[1:]) if cells else (None, node.children)
        content = pruned(content, lambda n: n.tag == "ul" and "links" in n.classes())   # where to read on: links only
    elif node.tag == "dt" and node.parent is not None:
        sibs = node.parent.elements()
        after = sibs[sibs.index(node) + 1:]
        stop = next((i for i, c in enumerate(after) if c.tag == "dt"), len(after))
        head, content = node, after[:stop]
    elif node.classes() & PLACEHOLDER:
        return None
    else:
        kids = node.elements()
        if kids and kids[0].tag == "summary":
            head = kids[0]
        elif kids and kids[0].tag == "header" and not skipped(kids[0]):
            head = first_heading(kids[0]) or kids[0]
        else:
            head = first_heading(node)
            # A heading further down names a part of the target; a number or a label may stand before the target's own.
            if head is not None and len(text_of(nodes_before(node.children, lambda n: n is head)[0])) > LABEL:
                head = None
        if head is None:
            strong = next((n for n in node.walk() if n.tag in ("strong", "b") and not skipped(n)), None)
            lead = text_of(node.children)
            if strong is not None and text_of(strong.children) and lead.startswith(text_of(strong.children)[:20]):
                head = strong
        if head is None:
            head = lead_block(node)
        content = node.children
    if not parts_:
        h = text_of(head.children) if head is not None else ""
        # "용어" in the box and "용어집" beside it: the box repeats the start of the heading, and data-short is the heading alone
        num = next((n for n in head.walk() if "num" in n.classes()), None) if head is not None else None
        short = (head.attrs.get("data-short") or "") if head is not None else ""
        if num is not None and text_of(num.children) and short.startswith(text_of(num.children)):
            h = short
        if head is not None and head is not node:
            content = pruned(content, lambda n: n is head)
    t = LEAD_NUMBER.sub("", text_of(content))
    # A script, a cell or a question is about its code: that comes before the words that follow it. In a section the
    # code stands in only where there are no words.
    before, code = nodes_before(content, is_code, folded)
    c = code_lines(code) if code is not None else ""
    if c and node.tag != "section" and not heading_level(node) and len(text_of(before)) <= CODE_AFTER:
        t = LEAD_NUMBER.sub("", text_of(before))
    elif t:
        c = ""
    t = first_sentences(t.removeprefix(f"{h} \u00b7 ") if h else t)   # A* · A* · ...: the same name in both languages
    if node.tag == "figure":
        cap = next((n for n in node.walk() if n.tag == "figcaption"), None)
        if cap is not None:
            t = first_sentences(re.sub(r"\s+", " ", text_of(cap.children)))
    fig = first_figure([node] if node.tag in ("figure", "img") else content, folder, out_dir)
    if fig and not h and not t:
        t = first_sentences(caption_of(node))
    if not (h or t or c or fig):
        return None
    out: dict = {}
    if h:
        out["h"] = parts(first_sentences(h, HEADING))
    if t:
        out["t"] = parts(t)
    if c:
        out["c"] = c
    if fig:
        out["f"] = fig
    if (t or c) and (node.tag in ("tr", "dt") or NUMBERED.fullmatch(h) or (folder in TERM_PAGES and node.tag == "h3")):
        out["d"] = 1
    return out


# ------------------------------------------------------------------------------------------------ the site pages
def norm(text: str) -> str:
    """preview.js norm(): only letters and digits, in lower case."""
    return re.sub(r"[\W_]+", "", unicodedata.normalize("NFC", text).lower())


def link_text(node: Node) -> str:
    """preview.js linkText(): the words of a link without the marks the kit adds."""
    out = ""
    for c in node.children:
        if isinstance(c, str):
            out += c
        elif not c.classes() & {"snav-out", "sr"} and c.attrs.get("aria-hidden") != "true":
            out += link_text(c)
    return out


def shown_links(tree: Tree) -> list[tuple[str, str]]:
    """(address, words) of every link of a page that can have a preview: all but the ones in LINK_OFF of preview.js."""
    found: list[tuple[str, str]] = []

    def walk(node: Node, jumps: bool) -> None:
        for c in node.elements():
            kinds = c.classes()
            if (c.tag in LINK_OFF_TAGS or kinds & LINK_OFF_CLASSES or c.attrs.get("role") in LINK_OFF_ROLES
                    or "data-no-preview" in c.attrs or (c.tag == "ol" and "map" in kinds) or (jumps and "j-a" in kinds)):
                continue
            if c.tag == "a" and c.attrs.get("href"):
                found.append((c.attrs["href"], link_text(c)))
            walk(c, jumps or "dk-jumps" in kinds)

    walk(tree.root, False)
    return found


def link_targets(links: dict) -> dict:
    """{site path: {anchor: [the words of the links to it]}} for the links of the built pages and deck viewers. links:
    {site path: shown_links() of that page}."""
    targets: dict[str, dict] = {}
    for rel, found in links.items():
        here = posixpath.dirname(rel)
        for href, words in found:
            parts_ = urlsplit(href)
            if parts_.scheme or parts_.netloc or not parts_.fragment:
                continue
            path = rel if not parts_.path else posixpath.normpath(posixpath.join(here, unquote(parts_.path)))
            if path.endswith("/"):
                path += "index.html"
            targets.setdefault(path, {}).setdefault(unquote(parts_.fragment), []).append(words)
    return targets


def page_data(page: dict, tree: Tree, targets: dict, out_dir: Path) -> dict:
    """The data of a page. targets: its anchors with the words of the links to them (link_targets()). An anchor
    whose links all carry its name already gets none: preview.js shows nothing for them."""
    folder = folder_of(page["site_path"])
    names = []
    for field in ("title", "label", "panel"):
        if page.get(field) and page[field] not in names:
            names.append(page[field])
    sections = {}
    for anchor in sorted(targets):
        node = tree.ids.get(anchor)
        if node is None or NO_TARGET.match(anchor) or (not folder and DECK_CARD.match(anchor)):
            continue
        item = entry(node, folder, out_dir)
        if not item:
            continue
        short = node.attrs.get("data-short")
        if short:
            item["s"] = short
        said = {norm(plain_of(item.get("h", ""))), norm(short or "")} - {""}   # a link without words says nothing
        if "d" in item or any(norm(words) not in said for words in targets[anchor]):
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
    p = urlsplit(moved.current(url))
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


SOURCE_FILES = ("robotics/ch11/sources.md", "robotics/ch13/sources.md", "robotics/team/sources.md", "dwa/sources.md",
                "cone/sources.md")
# The source tables of the pages: the first column names a source and one of these says what it is good for. The
# midterm overview lists the manuscripts by chapter (장, 원고).
SOURCE_COLUMN = "자료"
GOOD_FOR = ("무엇에 좋은가", "이 자료의 강점", "무엇을 볼까")
CHAPTER_COLUMNS = ["장", "원고"]
SAME_BOOK = "같은 책"
CHAPTER_ONLY = re.compile(r"\d+[장강절]")   # a link's text that names no book: 6장, 20강


def flat_text(nodes: list) -> str:
    return re.sub(r"\s+", " ", text_of(nodes)).strip()


def row_titles(cell: Node, labels: list, book: str) -> list:
    """Titles that stand on their own for the links of a source row: links after a name ("공돌이의 수학정리노트: ") or
    after a first link ("Wikipedia: Norm", "Matrix norm"; "『Deep Learning』 4장", "6장") share what stands before the
    first name. book: the last title of the rows above, which "같은 책" stands for."""
    if len(labels) == 1:
        return [flat_text(cell.children)]
    before = []
    for child in cell.children:
        if isinstance(child, Node) and (child.tag == "a" or any(n.tag == "a" for n in child.walk())):
            break
        before.append(child)
    name = flat_text(before)
    if name == SAME_BOOK:
        name = book
    out = []
    for i, label in enumerate(labels):
        if name:
            out.append(f"{name} {label}")
        elif i and CHAPTER_ONLY.fullmatch(label):
            out.append(re.sub(r"\S+$", label, labels[0]))
        elif i and ":" in labels[0] and ":" not in label:
            out.append(labels[0].split(":")[0] + ": " + label)
        else:
            out.append(label)
    return out


def table_sources(tree: Tree) -> dict:
    """{address: {t: title, s: what it is good for, n: how many sources the line stands for, from two on}} from the
    source tables of a page."""
    out: dict[str, dict] = {}
    for table in tree.root.walk():
        if table.tag != "table":
            continue
        rows = [[c for c in row.elements() if c.tag in ("td", "th")] for row in table.walk() if row.tag == "tr"]
        head = [flat_text(c.children) for c in rows[0]] if rows else []
        chapters = head[:2] == CHAPTER_COLUMNS
        good = next((i for i, h in enumerate(head) if h in GOOD_FOR), None)
        if not chapters and (head[:1] != [SOURCE_COLUMN] or good is None):
            continue
        book = ""
        for cells in rows[1:]:
            if len(cells) != len(head):
                continue
            # The links stand in the column of the names; a source named in words has its address in the next column.
            cell, links = cells[0], []
            for cell in cells[:2]:
                links = [n for n in cell.walk() if n.tag == "a" and n.attrs.get("href", "").startswith("http")]
                if links:
                    break
            if not links:
                continue
            labels = [flat_text(a.children) for a in links]
            if chapters:
                titles = [f"{flat_text(cells[0].children)} {label}" for label in labels]
            elif cell is not cells[0]:
                titles = [flat_text(cells[0].children)] * len(links)
            else:
                titles = row_titles(cell, labels, book)
                if len(links) == 1 or not flat_text(cell.children).startswith(SAME_BOOK):
                    book = re.sub(r"\s*" + CHAPTER_ONLY.pattern + "$", "", titles[0])
            for a, title in zip(links, titles, strict=True):
                item = {"t": first_sentences(title, 160)}
                if not chapters:
                    item["s"] = first_sentences(flat_text(cells[good].children), 200)
                    if len(links) > 1:
                        item["n"] = len(links)
                out.setdefault(a.attrs["href"], item)
    return out


def outside_data(pages: dict, trees: dict, shown: dict) -> dict:
    """outside.json: the outside addresses that links of the built pages lead to and that we hold a title or summary for.
    trees: {site path: Tree} of the pages, in order; shown: {site path: shown_links()} of the pages and the viewers."""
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
    for tree in trees.values():
        for url, item in table_sources(tree).items():
            known.setdefault(out_key(url), item)
    used = {out_key(href) for found in shown.values() for href, _ in found if href.startswith(("http://", "https://"))}
    links = {k: v for k, v in sorted(known.items()) if k in used}
    return {"v": VERSION, "links": links}


# ------------------------------------------------------------------------------------------------ the site
def write_site(pages: dict, joined: set, out_dir: Path = OUT) -> list:
    """preview.js, outside.json and the data of every joined page (data_path()), from the pages in out_dir. Returns the
    paths it wrote (from the site root)."""
    import nav

    written = []
    module = module_text()
    target = out_dir / "preview.js"
    if not target.exists() or target.read_text(encoding="utf-8") != module:
        target.write_text(module, encoding="utf-8", newline="\n")
        written.append("preview.js")
    trees, shown = {}, {}
    for f in sorted(out_dir.rglob("*.html")):   # the pages and the deck viewers, each read once
        rel = f.relative_to(out_dir).as_posix()
        tree = parse(f.read_text(encoding="utf-8"))
        shown[rel] = shown_links(tree)
        if not rel.startswith("decks/"):
            trees[rel] = tree
    if write_json(out_dir / "outside.json", outside_data(pages, trees, shown)):
        written.append("outside.json")
    targets = link_targets(shown)
    files: dict[str, dict] = {}
    for page in pages["pages"]:
        if page["key"] not in joined or not nav.in_site(page) or page["site_path"] not in trees:
            continue
        data = page_data(page, trees[page["site_path"]], targets.get(page["site_path"], {}), out_dir)
        files.setdefault(data_path(page["site_path"]), {})[folder_of(page["site_path"])] = data
    for rel, found in files.items():
        if write_json(out_dir / rel, {"v": VERSION, "pages": found}):
            written.append(rel)
    for f in out_dir.glob("preview-*.json"):   # a file of an earlier division of the pages
        if f.name not in files:
            f.unlink()
    return written


# ------------------------------------------------------------------------------------------------ the decks
DISPLAY = re.compile(r"\\\[(.+?)\\\]", re.DOTALL)


def bare(line: str) -> str:
    return re.sub(r"[\W_]+", "", line).lower()


def slide_lines(text: str, known: tuple = ()):
    """The first lines of a slide's text (at most LINES lines, LINE_CHARS characters), formulas kept whole. A display
    formula, which the corrected text spreads over lines, is one line and counts by its plain form. Left out: a line
    of one character or a number (the big figure of a cover) and the lines in `known`, which the preview shows anyway
    (the session's number and topic)."""
    text = DISPLAY.sub(lambda m: "\n\\[" + re.sub(r"\s+", " ", m.group(1)).strip() + "\\]\n", text)
    lines = [re.sub(r"[ \t]+", " ", x).strip() for x in text.split("\n")]
    said = {bare(x) for x in known}
    lines = [x for x in lines if len(bare(x)) > 1 and not bare(x).isdigit() and bare(x) not in said][:LINES]
    out, used = [], 0
    for line in lines:
        size = len(plain_of(parts(line)))
        if used + size > LINE_CHARS:
            room = LINE_CHARS - used
            rest = first_sentences(line, room) if room > 20 else ""
            if rest.strip("…"):
                out.append(rest)
            break
        out.append(line)
        used += size + 1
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
            item["x"] = 2 if record.get("redrawn") else 1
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
        # the words of the drawing where the code of a page stood in pictures: its text layer is thin
        texts = [p["text"] for p in fixed["pages"]] if fixed else [record.get("plain", {}).get(p["n"], p["text"]) for p in record["pages"]]
        slides = []
        for n, page_text in enumerate(texts, 1):
            session = next((s for s in reversed(item.get("ss", [])) if s[0] <= n), None)
            known = (f"{session[1]}{item['u']}", session[2]) if session else ()
            slides.append(slide_lines(page_text, known))
        lines[batch_of[deck_id]][deck_id] = slides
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
    shown_ = {f.relative_to(OUT).as_posix(): shown_links(parse(f.read_text(encoding="utf-8"))) for f in OUT.rglob("*.html")}
    tree_ = parse((OUT / page_["site_path"]).read_text(encoding="utf-8"))
    data_ = page_data(page_, tree_, link_targets(shown_).get(page_["site_path"], {}), OUT)
    print(json.dumps(data_, ensure_ascii=False, indent=1)[:6000])
