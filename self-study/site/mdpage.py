# ruff: noqa: E501
# The page style below is one CSS rule per line, as in the other page sources; wrapping it would hurt reading.
"""Markdown reports as pages in the look of the linalg page (SP/linalg/source.html).

The learner saves long answers of claude.ai chats as Markdown files. This module turns one such file into a page
source like the other pages of the site: a fragment that starts with its <title> and carries its own style. It
keeps the linalg page's palette, type and reading column, numbers the sections (anchors s1, s2, ...; subsections
s1-1, s1-2, ...), puts every table in a box of its own that scrolls sideways when the table is wider than the
screen, and opens outside links in a new tab. SP/detgrad/build.py, SP/symbols/build.py and SP/rank/build.py use
it. Stdlib only.

Markdown it handles:
  blocks   '# ' title (first line), '## ' sections ('## N. ' numbered, or a heading the build maps to an id),
           '### ' subsections, paragraphs, pipe tables (header, separator, rows of the same width), block quotes
           ('> ' lines; one that starts with bold is a note, any other a displayed formula), flat lists
           ('- ', '* ', '+ ', '1. '). A build can show chosen block quotes its own way (render(quote=...)): as a
           figure box (the quote as caption, and a link to the figure or a line saying the figure is missing) or
           as a see-also note (a title and a list).
  inline   `code` (also inside a link's text), [text](http...) links, **bold**, backslash escapes of the Markdown
           punctuation, and the superscripts and subscripts x^{...}, x^(...), x^y and x_{...} (a bare x_y stays
           as written, and so does the nuclear norm's x_*). A '<' that no '>' closes is a less-than sign (k<n).
Anything else (code fences, HTML, images, setext headings, rules, '####' and deeper, nested lists, single-star or
underscore emphasis, reference link definitions, a bracket and parenthesis that Markdown would read as a link to
something other than a web address, a table row whose width differs from its header, an unknown escape) stops the
build with the line number, so a new kind of input is seen before it reaches a page. A build corrects such a place
in its FIXES list.

Characters that Unicode normalization would change (the ohm sign U+2126 becomes omega under NFC) are written as
character references, so no normalizing step between this file and the browser can change them.
"""

from __future__ import annotations

import html
import re
import unicodedata
from dataclasses import dataclass, field

PUNCT_ESCAPES = set("\\`*_{}[]()#+-.!|<>")
PH_OPEN, PH_CLOSE = "\ue000", "\ue001"   # placeholder brackets (private use; checked absent from the input)
WIDE = re.compile("[\u1100-\u11ff\u3000-\u303f\u3130-\u318f\uac00-\ud7a3\uff00-\uffef\u4e00-\u9fff]")
GREEK = "\u0370-\u03ff"   # Greek letters may follow a caret (x^sigma)

CSS = """
:root{
/* layout: the linalg page's reading column; numbered sections, displayed formulas indented, tables in boxes that scroll sideways */
--bg:#f3f4f7;--panel:#ffffff;--ink:#1d1f23;--muted:#5b616b;--axis:#7a818c;--line:#d3d7de;--c3:#1d63d8;--res:#7c3aed;
--font:system-ui,-apple-system,"Apple SD Gothic Neo","Pretendard","Noto Sans KR","Malgun Gothic",sans-serif;
--num:ui-monospace,"SF Mono","Cascadia Mono",Menlo,Consolas,monospace;
}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]){--bg:#0b0d10;--panel:#121417;--ink:#e8e6e3;--muted:#a3a9b3;--axis:#7d8590;--line:#30363e;--c3:#79acff;--res:#c4a1ff;color-scheme:dark}}
:root[data-theme="dark"]{--bg:#0b0d10;--panel:#121417;--ink:#e8e6e3;--muted:#a3a9b3;--axis:#7d8590;--line:#30363e;--c3:#79acff;--res:#c4a1ff;color-scheme:dark}
[hidden]{display:none!important}
*{box-sizing:border-box}
body{background:var(--bg);color:var(--ink);font-family:var(--font);font-size:16px;line-height:1.7;word-break:keep-all;overflow-wrap:anywhere;-webkit-text-size-adjust:100%}
.wrap{max-width:920px;margin-inline:auto;padding-block:28px 72px;padding-left:max(16px,env(safe-area-inset-left,0px));padding-right:max(16px,env(safe-area-inset-right,0px));display:flex;flex-direction:column;gap:44px}
h1,h2,h3,p,ul,ol,blockquote,table{margin:0}
h1{font-size:clamp(1.7rem,6vw,2.4rem);line-height:1.22;font-weight:800;letter-spacing:-.02em;text-wrap:balance}
h2{font-size:1.28rem;line-height:1.35;font-weight:750;letter-spacing:-.01em;text-wrap:balance}
h3{font-size:1.04rem;line-height:1.45;font-weight:750;text-wrap:balance;margin-top:10px;scroll-margin-top:12px}
a{color:var(--c3);text-underline-offset:3px}
a:focus-visible,.tw:focus-visible{outline:2px solid var(--ink);outline-offset:2px}
strong{font-weight:700}
.top{display:flex;flex-direction:column;gap:12px}
.eyebrow{font-size:.8rem;font-weight:700;letter-spacing:.06em;color:var(--muted)}
.src{font-size:.9rem;color:var(--muted);max-width:44em}
.intro{display:flex;flex-direction:column;gap:16px}
.lede{max-width:40em;font-size:1.05rem}
.toc{display:flex;flex-direction:column;gap:10px}
.toc h2{font-size:.8rem;font-weight:700;letter-spacing:.06em;color:var(--muted)}
.toc ol{list-style:none;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,19em),1fr));gap:2px 24px}
.toc a{display:flex;gap:10px;align-items:baseline;min-height:36px;padding:5px 0;color:inherit;text-decoration:none;border-bottom:1px solid var(--line)}
.toc a:hover span:last-child{color:var(--c3);text-decoration:underline}
.toc .tn{flex:none;min-width:1.6em;font-weight:800;font-variant-numeric:tabular-nums;color:var(--muted)}
.step{display:flex;flex-direction:column;gap:16px;scroll-margin-top:12px}
.step>header{display:flex;gap:12px;align-items:flex-start}
.no{flex:none;width:34px;height:34px;border-radius:50%;background:var(--ink);color:var(--bg);display:grid;place-items:center;font-weight:800;font-size:.95rem;font-variant-numeric:tabular-nums}
.step>p,.step>ul,.step>ol{max-width:40em}
.step>ul,.step>ol,.intro>ul,.intro>ol{padding-left:1.4em;display:flex;flex-direction:column;gap:4px}
.note{font-size:.92rem;padding:8px 12px;border-left:3px solid var(--axis);max-width:44em}
.eq{padding:4px 0 4px 24px;font-size:1.06rem;font-variant-numeric:tabular-nums;max-width:44em}
code{font-family:var(--num);font-size:.86em;padding:0 4px;border:1px solid var(--line);border-radius:4px;background:var(--panel)}
sup,sub{font-size:.72em;line-height:0}
.tw{overflow-x:auto}
table{border-collapse:collapse;font-size:.88rem;font-variant-numeric:tabular-nums;width:100%}
th,td{text-align:left;padding:6px 12px 6px 0;border-bottom:1px solid var(--line);vertical-align:top;overflow-wrap:normal}
th{font-size:.78rem;color:var(--muted);font-weight:700}
.foot{border-top:1px solid var(--line);padding-top:12px;display:flex;flex-direction:column;gap:6px;font-size:.86rem;color:var(--muted);max-width:44em}
"""

# Added to the style only on a page that has figure boxes or see-also notes, so other pages stay as they were.
QUOTE_CSS = """/* figure boxes (a figure the text describes; a link to it, or a line saying it is missing) and see-also notes */
.mfig{margin:0;max-width:44em;padding:12px 16px;border:1px solid var(--line);border-radius:10px;background:var(--panel);display:flex;flex-direction:column;gap:8px;font-size:.92rem;scroll-margin-top:12px}
.mfig-text{background:transparent;border-style:dashed}
.mfig-go,.mfig-none{font-size:.86rem}
.mfig-go a{font-weight:700}
.mfig-none{color:var(--muted)}
.msee{max-width:44em;padding:10px 16px;border:1px solid var(--line);border-radius:10px;font-size:.9rem;display:flex;flex-direction:column;gap:6px}
.msee-h{font-size:.78rem;font-weight:700;letter-spacing:.06em;color:var(--muted)}
.msee ul{padding-left:1.2em;display:flex;flex-direction:column;gap:4px}
"""


class MdError(SystemExit):
    pass


@dataclass
class Section:
    id: str
    number: str | None
    title: str
    blocks: list = field(default_factory=list)
    line: int = 0


@dataclass
class Doc:
    title: str
    intro: list
    sections: list


def apply_fixes(text: str, fixes: list, name: str) -> str:
    """Corrections a build makes to its source: each (old, new) pair must match exactly once."""
    for old, new in fixes:
        count = text.count(old)
        if count != 1:
            raise MdError(f"mdpage.py: {name}: a fix matches {count} times, not once: {old[:60]!r}")
        text = text.replace(old, new)
    return text


# ----------------------------------------------------------------------------------------------- inline

def _protect_nfc(text: str) -> str:
    """Characters that NFC or NFKC normalization changes in a way that alters meaning are written as references."""
    out = []
    for ch in text:
        if ord(ch) > 0x7F and unicodedata.normalize("NFC", ch) != ch:
            out.append(f"&#x{ord(ch):X};")
        else:
            out.append(ch)
    return "".join(out)


def _scripts(text: str, where: str) -> str:
    """Superscripts and subscripts in already escaped text: ^{..}, ^(..), ^token, _{..}."""
    text = re.sub(r"\^\{([^{}]+)\}", r"<sup>\1</sup>", text)
    text = re.sub(r"_\{([^{}]+)\}", r"<sub>\1</sub>", text)
    text = re.sub(r"\^\(([^()]+)\)", r"<sup>(\1)</sup>", text)
    text = re.sub(f"\\^([0-9A-Za-z{GREEK}]+)", r"<sup>\1</sup>", text)
    if "^" in text or "_{" in text:
        raise MdError(f"mdpage.py: {where}: a caret or brace form it does not handle: {text[:80]!r}")
    return text


def inline(text: str, where: str, links: bool = True, _slots: list | None = None) -> str:
    """One paragraph, cell or heading of Markdown to HTML. A link's text is read with the caller's _slots, because
    its code spans and escapes were already set aside there."""
    slots: list[str] = [] if _slots is None else _slots

    def keep(fragment: str) -> str:
        slots.append(fragment)
        return f"{PH_OPEN}{len(slots) - 1}{PH_CLOSE}"

    if "``" in text:
        raise MdError(f"mdpage.py: {where}: double backtick code span")
    text = re.sub(r"`([^`]+)`", lambda m: keep("<code>" + html.escape(m.group(1), quote=False) + "</code>"), text)
    if "`" in text:
        raise MdError(f"mdpage.py: {where}: unmatched backtick")

    def escape(m: re.Match) -> str:
        ch = m.group(1)
        if ch not in PUNCT_ESCAPES:
            raise MdError(f"mdpage.py: {where}: unknown escape \\{ch}")
        return keep(html.escape(ch, quote=False))

    text = re.sub(r"\\(.)", escape, text)
    if links:
        def link(m: re.Match) -> str:
            label, url = m.group(1), m.group(2)
            if not re.match(r"https?://\S+$", url):
                raise MdError(f"mdpage.py: {where}: link target is not an http(s) address: {url!r}")
            inner = inline(label, where, links=False, _slots=slots)
            return keep(f'<a href="{html.escape(url, quote=True)}" target="_blank" rel="noopener">{inner}</a>')

        # A bracket followed by a parenthesis is a link in Markdown even when it was meant as text ("k[B](C-[B])");
        # such a place needs an escape in the source (a fix in the build), so a target that is no web address stops.
        text = re.sub(r"\[([^\[\]]+)\]\(([^()\s]+)\)", link, text)
        if "](" in text:
            raise MdError(f"mdpage.py: {where}: a link form it does not handle")
    # A '<' before a letter is HTML (or an autolink) only when a '>' closes it; "k<n" is a less-than sign.
    if re.search(r"!\[|<[A-Za-z/!?][^<>]*>", text):
        raise MdError(f"mdpage.py: {where}: an image or raw HTML")
    # The nuclear norm writes a star after an underscore (‖A‖_*); that star is a character, not emphasis.
    text = re.sub(r"_\*(?!\*)", lambda m: keep("_*"), text)

    parts = re.split(r"(\*\*)", text)
    if len(parts) % 2 == 0 or (len(parts) - 1) // 2 % 2:
        raise MdError(f"mdpage.py: {where}: unbalanced ** markers")
    out = []
    for i, part in enumerate(parts):
        if part == "**":
            out.append("<strong>" if (i // 2) % 2 == 0 else "</strong>")
            continue
        if "*" in part:
            raise MdError(f"mdpage.py: {where}: single-star emphasis is not handled: {part[:60]!r}")
        if re.search(r"(^|[\s(])_[^_\s{][^_]*_($|[\s.,)])", part):
            raise MdError(f"mdpage.py: {where}: underscore emphasis is not handled: {part[:60]!r}")
        out.append(_scripts(html.escape(part, quote=False), where))
    text = "".join(out)

    def restore(m: re.Match) -> str:
        return slots[int(m.group(1))]

    while PH_OPEN in text:
        text = re.sub(f"{PH_OPEN}(\\d+){PH_CLOSE}", restore, text)
    return _protect_nfc(text)


def plain(fragment: str) -> str:
    """The visible text of an inline HTML fragment."""
    return html.unescape(re.sub(r"<[^>]+>", "", fragment))


# ----------------------------------------------------------------------------------------------- blocks

def _cells(line: str, lineno: int, name: str) -> list[str]:
    body = line.strip()
    if not (body.startswith("|") and body.endswith("|")):
        raise MdError(f"mdpage.py: {name}: line {lineno}: a table row must start and end with |")
    if re.search(r"`[^`]*\|[^`]*`", body):
        raise MdError(f"mdpage.py: {name}: line {lineno}: a pipe inside a code span in a table")
    return [c.strip() for c in re.split(r"(?<!\\)\|", body[1:-1])]


def _table(rows: list, name: str) -> dict:
    (l0, head), (l1, sep) = rows[0], rows[1]
    cols = _cells(head, l0, name)
    marks = _cells(sep, l1, name)
    if len(marks) != len(cols) or not all(re.fullmatch(r":?-{3,}:?", m) for m in marks):
        raise MdError(f"mdpage.py: {name}: line {l1}: table separator does not match the header")
    align = ["center" if m.startswith(":") and m.endswith(":") else "right" if m.endswith(":") else None
             for m in marks]
    body = []
    for lineno, line in rows[2:]:
        cells = _cells(line, lineno, name)
        if len(cells) != len(cols):
            raise MdError(f"mdpage.py: {name}: line {lineno}: {len(cells)} cells in a table of {len(cols)} columns")
        body.append((lineno, cells))
    return {"kind": "table", "head": (l0, cols), "rows": body, "align": align, "line": l0}


def _list_item(line: str):
    m = re.match(r"([-*+]|\d+\.)\s+(.*)$", line)
    if not m:
        return None
    return ("ol" if m.group(1)[0].isdigit() else "ul"), m.group(2)


def parse(md: str, name: str, unnumbered: dict) -> Doc:
    """Split the Markdown into its title, the blocks before the first section, and the sections."""
    if PH_OPEN in md or PH_CLOSE in md:
        raise MdError(f"mdpage.py: {name}: the text holds the private-use characters this module uses as placeholders")
    lines = md.replace("\r\n", "\n").split("\n")
    title = None
    intro: list = []
    sections: list[Section] = []
    current = intro
    sub_count = 0
    last_number = 0
    i = 0
    while i < len(lines):
        line, lineno = lines[i], i + 1
        stripped = line.strip()
        if not stripped:
            i += 1
            continue
        if line.startswith(("    ", "\t")):
            raise MdError(f"mdpage.py: {name}: line {lineno}: indented block (code or nested list)")
        if stripped.startswith(("```", "~~~", "<", "![")):
            raise MdError(f"mdpage.py: {name}: line {lineno}: code fence, HTML or image")
        if re.fullmatch(r"(-{3,}|\*{3,}|_{3,}|={3,})", stripped):
            raise MdError(f"mdpage.py: {name}: line {lineno}: rule or setext heading underline")
        if re.match(r"\[[^\]]+\]:\s*\S", stripped):
            raise MdError(f"mdpage.py: {name}: line {lineno}: reference link definition")
        m = re.match(r"(#{1,6})\s+(.*)$", stripped)
        if m:
            level, text = len(m.group(1)), m.group(2).strip()
            if level == 1:
                if title is not None or intro or sections:
                    raise MdError(f"mdpage.py: {name}: line {lineno}: '# ' only as the first line")
                title = text
            elif level == 2:
                num = re.match(r"(\d+)\.\s+(.*)$", text)
                if num:
                    n = int(num.group(1))
                    if n != last_number + 1:
                        raise MdError(f"mdpage.py: {name}: line {lineno}: section {n} after section {last_number}")
                    last_number = n
                    sec = Section(id=f"s{n}", number=str(n), title=num.group(2).strip(), line=lineno)
                elif text in unnumbered:
                    sec = Section(id=unnumbered[text], number=None, title=text, line=lineno)
                else:
                    raise MdError(f"mdpage.py: {name}: line {lineno}: unnumbered section {text!r} has no id "
                                  "(add it to the build's UNNUMBERED map)")
                sections.append(sec)
                current = sec.blocks
                sub_count = 0
            elif level == 3:
                if not sections:
                    raise MdError(f"mdpage.py: {name}: line {lineno}: '### ' before the first section")
                sub_count += 1
                current.append({"kind": "h3", "text": text, "id": f"{sections[-1].id}-{sub_count}", "line": lineno})
            else:
                raise MdError(f"mdpage.py: {name}: line {lineno}: heading level {level} is not handled")
            i += 1
            continue
        if title is None:
            raise MdError(f"mdpage.py: {name}: line {lineno}: the file must start with a '# ' title")
        if stripped.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append((i + 1, lines[i]))
                i += 1
            if len(rows) < 3:
                raise MdError(f"mdpage.py: {name}: line {lineno}: a table needs a header, a separator and a row")
            current.append(_table(rows, name))
            continue
        if stripped.startswith(">"):
            paras, buf = [], []
            while i < len(lines) and lines[i].strip().startswith(">"):
                content = re.sub(r"^>\s?", "", lines[i].strip())
                if content.startswith(">"):
                    raise MdError(f"mdpage.py: {name}: line {i + 1}: nested block quote")
                if content.strip():
                    buf.append(content)
                elif buf:
                    paras.append(" ".join(buf))
                    buf = []
                i += 1
            if buf:
                paras.append(" ".join(buf))
            kind = "note" if paras and paras[0].startswith("**") else "eq"
            current.append({"kind": kind, "paras": paras, "line": lineno})
            continue
        item = _list_item(stripped)
        if item:
            tag, items = item[0], []
            while i < len(lines) and lines[i].strip():
                if lines[i].startswith((" ", "\t")):
                    raise MdError(f"mdpage.py: {name}: line {i + 1}: nested or continued list item")
                got = _list_item(lines[i].strip())
                if not got or got[0] != tag:
                    raise MdError(f"mdpage.py: {name}: line {i + 1}: a list must hold items of one kind only")
                items.append((i + 1, got[1]))
                i += 1
            current.append({"kind": tag, "items": items, "line": lineno})
            continue
        buf = []
        while i < len(lines) and lines[i].strip():
            nxt = lines[i].strip()
            if buf and (nxt.startswith(("#", "|", ">")) or _list_item(nxt)):
                break
            if buf and re.fullmatch(r"(-{3,}|={3,})", nxt):
                raise MdError(f"mdpage.py: {name}: line {i + 1}: setext heading")
            buf.append(nxt)
            i += 1
        current.append({"kind": "p", "text": "\n".join(buf), "line": lineno})
    if title is None:
        raise MdError(f"mdpage.py: {name}: no '# ' title")
    return Doc(title=title, intro=intro, sections=sections)


# ----------------------------------------------------------------------------------------------- render

def _width(text: str) -> float:
    """A rough display width in em at the table's font size: wide (Hangul, CJK) characters count 1, others 0.56."""
    return sum(1.0 if WIDE.match(ch) else 0.56 for ch in text)


def _table_html(block: dict, name: str, label: str) -> str:
    l0, head = block["head"]
    heads = [inline(c, f"{name}: line {l0}") for c in head]
    rows = [(n, [inline(c, f"{name}: line {n}") for c in cells]) for n, cells in block["rows"]]
    # Each column asks for its longest cell, up to 16 em of the table's font, plus its padding. A table that asks for
    # more than a phone's column (26 em) keeps that width, up to the desktop column (62 em), and scrolls sideways
    # inside its own box (.tw) on a narrow screen instead of squeezing its cells or widening the page.
    need = []
    for j in range(len(head)):
        texts = [plain(heads[j])] + [plain(cells[j]) for _, cells in rows]
        need.append(min(max(_width(t) for t in texts), 16.0) + 0.9)
    total = sum(need)
    style = f' style="min-width:{min(total, 62):.0f}em"' if total > 26 else ""

    def cell(tag: str, j: int, content: str, scope: str = "") -> str:
        align = block["align"][j]
        attrs = (f' scope="{scope}"' if scope else "") + (f' style="text-align:{align}"' if align else "")
        return f"<{tag}{attrs}>{content}</{tag}>"

    head_html = "".join(cell("th", j, h, "col") for j, h in enumerate(heads))
    body_html = "".join("<tr>" + "".join(cell("td", j, c) for j, c in enumerate(cells)) + "</tr>\n"
                        for _, cells in rows)
    return (f'<div class="tw" role="region" tabindex="0" aria-label="{html.escape(label, quote=True)}">'
            f"<table{style}><thead><tr>{head_html}</tr></thead>\n<tbody>\n{body_html}</tbody></table></div>")


def _blocks_html(blocks: list, name: str, table_label: str, lede: bool = False) -> list[str]:
    out = []
    first_p = lede
    for b in blocks:
        where = f"{name}: line {b['line']}"
        if b["kind"] == "p":
            cls = ' class="lede"' if first_p else ""
            first_p = False
            out.append(f"<p{cls}>{inline(b['text'], where)}</p>")
        elif b["kind"] == "h3":
            out.append(f'<h3 id="{b["id"]}">{inline(b["text"], where)}</h3>')
        elif b["kind"] == "table":
            out.append(_table_html(b, name, table_label))
        elif b["kind"] in ("note", "eq"):
            paras = "".join(f"<p>{inline(p, where)}</p>" for p in b["paras"])
            out.append(f'<blockquote class="{b["kind"]}">{paras}</blockquote>')
        elif b["kind"] in ("ul", "ol"):
            items = "".join(f"<li>{inline(t, f'{name}: line {n}')}</li>" for n, t in b["items"])
            out.append(f"<{b['kind']}>{items}</{b['kind']}>")
        elif b["kind"] == "figure":
            if b["href"]:
                cls, tail = "mfig", (f'<p class="mfig-go"><a href="{html.escape(b["href"], quote=True)}" '
                                     f'target="_blank" rel="noopener">{html.escape(b["text"])}</a></p>')
            else:
                cls, tail = "mfig mfig-text", f'<p class="mfig-none">{html.escape(b["text"])}</p>'
            out.append(f'<figure class="{cls}" id="{b["id"]}"><figcaption>{inline(b["caption"], where)}</figcaption>'
                       f"{tail}</figure>")
        elif b["kind"] == "see":
            items = "".join(f"<li>{inline(t, where)}</li>" for t in b["items"])
            out.append(f'<aside class="msee" aria-label="{html.escape(b["title"], quote=True)}">'
                       f'<p class="msee-h">{html.escape(b["title"])}</p><ul>{items}</ul></aside>')
        else:
            raise MdError(f"mdpage.py: {where}: unknown block {b['kind']}")
    return out


FIGURE_KEYS = {"kind", "id", "caption", "href", "text"}
SEE_KEYS = {"kind", "title", "items"}


def _read_quotes(blocks: list, quote, name: str, used: set, copy_problems) -> list:
    """Block quotes the build's quote function shows its own way; every other block stays as it was.

    quote(paragraphs) gets a quote's paragraphs (Markdown) and returns None to keep the note or formula, or
      {"kind": "figure", "id": anchor, "caption": Markdown, "href": the figure's address or None, "text": the link's
       text, or with no href the line saying the figure is missing}
      {"kind": "see", "title": the note's title, "items": [Markdown, ...]}
    """
    out = []
    for b in blocks:
        got = quote(list(b["paras"])) if b["kind"] in ("note", "eq") else None
        if got is None:
            out.append(b)
            continue
        where = f"mdpage.py: {name}: line {b['line']}"
        keys = {"figure": FIGURE_KEYS, "see": SEE_KEYS}.get(got.get("kind") if isinstance(got, dict) else None)
        if keys is None or set(got) != keys:
            raise MdError(f"{where}: the quote function returned {got!r:.120}")
        if got["kind"] == "figure":
            if not re.fullmatch(r"[A-Za-z][A-Za-z0-9-]*", got["id"]) or got["id"] in used:
                raise MdError(f"{where}: figure id {got['id']!r} is not a new anchor")
            used.add(got["id"])
            if got["href"] is not None and not re.fullmatch(r"https?://[^\s\"'<>]+", got["href"]):
                raise MdError(f"{where}: figure link is not an http(s) address: {got['href']!r}")
            if not (got["caption"] and got["text"]):
                raise MdError(f"{where}: figure without caption or text")
            problems = copy_problems(got["text"], f"line {b['line']} figure text", sentences=got["text"].endswith("."))
        else:
            if not (got["title"] and got["items"] and all(isinstance(t, str) and t for t in got["items"])):
                raise MdError(f"{where}: see-also note without title or items")
            problems = copy_problems(got["title"], f"line {b['line']} see-also title")
        if problems:
            raise MdError(f"{where}: " + "; ".join(problems))
        out.append({**got, "line": b["line"]})
    return out


def render(md: str, *, name: str, page_title: str, eyebrow: str, source_line: str, unnumbered: dict,
           foot: list, words: dict, quote=None) -> str:
    """The page source: <title>, the viewport-sides meta, the style, and the reading column.

    name         the file name for error messages
    page_title   the <title> (the page's name in the site)
    eyebrow      the small line above the document's own title
    source_line  one sentence under the title: where the document came from
    unnumbered   {heading of an unnumbered '## ' section: its anchor id}
    foot         sentences for the footer (where the text came from, what was corrected)
    words        Korean words the page adds: {"toc": ..., "table": ...}
    quote        optional function that shows chosen block quotes as figure boxes or see-also notes (_read_quotes)
    """
    from see_also import (
        copy_problems,  # SP/site/see_also.py: the copy rules on Korean text the kit adds
    )

    problems = copy_problems(page_title, "page_title") + copy_problems(eyebrow, "eyebrow")
    problems += copy_problems(source_line, "source_line", sentences=True)
    for k, sentence in enumerate(foot):
        problems += copy_problems(sentence, f"foot[{k}]", sentences=True)
    for k, word in words.items():
        problems += copy_problems(word, f"words[{k}]")
    if problems:
        raise MdError(f"mdpage.py: {name}: " + "; ".join(problems))
    doc = parse(md, name, unnumbered)
    style = CSS
    if quote is not None:
        used = {"intro", "toc-h", *(s.id for s in doc.sections)}
        used |= {b["id"] for s in doc.sections for b in s.blocks if b["kind"] == "h3"}
        doc.intro = _read_quotes(doc.intro, quote, name, used, copy_problems)
        for sec in doc.sections:
            sec.blocks = _read_quotes(sec.blocks, quote, name, used, copy_problems)
        if any(b["kind"] in ("figure", "see") for blocks in [doc.intro] + [s.blocks for s in doc.sections]
               for b in blocks):
            style = CSS + QUOTE_CSS
    title_html = inline(doc.title, f"{name}: title")
    toc = []
    for sec in doc.sections:
        number = f'<span class="tn">{sec.number}</span>' if sec.number else '<span class="tn"></span>'
        toc.append(f'<li><a href="#{sec.id}">{number}<span>{inline(sec.title, f"{name}: line {sec.line}")}</span></a></li>')
    parts = [
        f"<title>{html.escape(page_title)}</title>",
        '<meta name="claude:viewport-fit-sides" content="cover">',
        f"<style>{style}</style>",
        '<div class="wrap" lang="ko">',
        '<header class="top">',
        f'<p class="eyebrow">{html.escape(eyebrow)}</p>',
        f"<h1>{title_html}</h1>",
        f'<p class="src">{html.escape(source_line)}</p>',
        "</header>",
        '<section class="intro" id="intro">',
        *_blocks_html(doc.intro, name, words["table"], lede=True),
        "</section>",
        f'<nav class="toc" aria-labelledby="toc-h"><h2 id="toc-h">{html.escape(words["toc"])}</h2><ol>{"".join(toc)}</ol></nav>',
    ]
    for sec in doc.sections:
        badge = f'<span class="no">{sec.number}</span>' if sec.number else ""
        parts.append(f'<section class="step" id="{sec.id}">')
        parts.append(f"<header>{badge}<h2>{inline(sec.title, f'{name}: line {sec.line}')}</h2></header>")
        parts.extend(_blocks_html(sec.blocks, name, words["table"]))
        parts.append("</section>")
    parts.append('<footer class="foot">' + "".join(f"<p>{html.escape(s)}</p>" for s in foot) + "</footer>")
    parts.append("</div>")
    return "\n".join(parts) + "\n"


def outline(md: str, name: str, unnumbered: dict) -> list[tuple[str, str]]:
    """(anchor id, heading) of every section and subsection, for a build's report."""
    doc = parse(md, name, unnumbered)
    out = []
    for sec in doc.sections:
        out.append((sec.id, (sec.number + ". " if sec.number else "") + sec.title))
        out.extend((b["id"], "  " + b["text"]) for b in sec.blocks if b["kind"] == "h3")
    return out
