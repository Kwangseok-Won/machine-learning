"""Build the pages of the expanded edition of the midterm practice set's solutions.

python build.py           parse and check midterm/content/*.md, then write six standalone pages to midterm/out/
python build.py --check   parse and check only

Reads data/questions.json (the 300 questions as printed in the two PDFs), data/sources.json (manuscript headings
and anchors, the chapter map) and content/q<aaa>-<bbb>.md (the expansions; README.md has the format), and the site
kit's pages.json and anchors.json and the decks' data/<id>.json to check every link target. Any format error stops
the build with the file, the line and the question. Stdlib only.

Pages: midterm.html (overview), midterm1.html (I, 1-60), midterm2.html (II, 61-120), midterm3.html (III, 121-180),
midterm4.html (IV, book 3 chapters 1-6, 181-240), midterm5.html (IV, book 3 chapters 7-12, 241-300).

Links follow the site kit's rules (SP/site/README.md): a link to a page of the site is written as that page's
address (site/nav.py page_address), which build_site.py turns into a link inside the site; a slide is written as
<span class="lab-deck-ref" data-deck data-deck-page>, which build_site.py (decks_site.link_lab_refs) turns into a
link to the slide viewer. So the pages carry no site-only markup.
"""

from __future__ import annotations

import html
import json
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True

HERE = Path(__file__).resolve().parent
SP = HERE.parent
SITE = SP / "site"
DECKS = SP / "decks"
CONTENT = HERE / "content"
OUT = HERE / "out"
BOOK_REPO = "https://github.com/playideas/python-book/blob/main/"

PART_MARKS = {"I": "Ⅰ", "II": "Ⅱ", "III": "Ⅲ", "IV": "Ⅳ"}
SECTION_ORDER = ["핵심", "풀이", "보기", "고친 곳", "더 알기", "해 보기", "함께 보기"]
REQUIRED = {"핵심", "풀이", "함께 보기"}
VERDICTS = {"맞음": "ok", "풀이 고침": "fix", "정답 고침": "key", "문항 결함": "bad"}
ANSWERS = {"①": 1, "②": 2, "③": 3, "④": 4, "없음": 0}
MARK = {1: "①", 2: "②", 3: "③", 4: "④", 0: "없음"}
FENCE_LANGS = {"", "python", "text", "bash"}
LINK_KINDS = {"book": "교재", "site": "자습서", "deck": "교안", "q": "문항", "url": "문서"}
DOCS_PREFIX = "https://docs.python.org/3.14/"
# Other editions of a deck: the chapter map links the edition SOURCES.md names (hw, est, vision2) and leaves these out.
OTHER_EDITIONS = {"hw2", "est0", "vision0", "vision"}

# key, file, part id, first, last, short title (eyebrow and set navigation), page title
PAGES = [
    ("midterm", "midterm.html", None, 1, 300, "안내와 정답표", "중간고사 예상문제 풀이 증보: 안내와 정답표"),
    ("midterm1", "midterm1.html", "I", 1, 60, "Ⅰ 실행 결과 예측", "예상문제 풀이 Ⅰ 파이썬 실행 결과 예측 (1~60번)"),
    ("midterm2", "midterm2.html", "II", 61, 120, "Ⅱ 파이썬 개념", "예상문제 풀이 Ⅱ 파이썬 개념 (61~120번)"),
    ("midterm3", "midterm3.html", "III", 121, 180, "Ⅲ 딥러닝", "예상문제 풀이 Ⅲ 인공지능(딥러닝) (121~180번)"),
    ("midterm4", "midterm4.html", "IV", 181, 240, "Ⅳ 로봇 1~6장", "예상문제 풀이 Ⅳ 로봇 1~6장 (181~240번)"),
    ("midterm5", "midterm5.html", "IV", 241, 300, "Ⅳ 로봇 7~12장", "예상문제 풀이 Ⅳ 로봇 7~12장 (241~300번)"),
]
QUESTION_PAGES = PAGES[1:]


class Problems:
    """Format errors, collected so that one run names all of them."""

    def __init__(self):
        self.items: list[str] = []

    def add(self, file: str, line: int | None, q: int | None, what: str) -> None:
        where = file + (f":{line}" if line else "") + (f" (question {q})" if q else "")
        self.items.append(f"{where}: {what}")


PROBLEMS = Problems()


def esc(text) -> str:
    """Text content: &, < and > escaped (quotes stay, which keeps code readable and the pages small)."""
    return html.escape("" if text is None else str(text), quote=False)


def att(text) -> str:
    """An attribute value in double quotes."""
    return html.escape("" if text is None else str(text), quote=True)


# ------------------------------------------------------------------------------------------------ link targets
class Targets:
    """Everything a link may point at: manuscript anchors, site pages and their ids, slide pages, questions."""

    def __init__(self):
        self.sources = json.loads((HERE / "data" / "sources.json").read_text(encoding="utf-8"))
        self.books = {}
        for book in self.sources["books"]:
            for ch in book["chapters"]:
                path = ch["url"].split("/blob/", 1)[1].split("/", 1)[1]
                self.books[(book["vol"], ch["n"])] = {
                    "title": ch["title"], "path": path, "anchors": {h["anchor"] for h in ch["headings"]}}
        self.pages = json.loads((SITE / "pages.json").read_text(encoding="utf-8"))
        self.site_url = self.pages["site"]["url"]
        self.by_key = {p["key"]: p for p in self.pages["pages"]}
        self.anchors = json.loads((SITE / "anchors.json").read_text(encoding="utf-8"))
        self.decks = {}
        for f in sorted((DECKS / "data").glob("*.json")):
            if f.stem in ("covers", "search"):
                continue
            data = json.loads(f.read_text(encoding="utf-8"))
            if (SITE / "out" / "decks" / f.stem / "index.html").exists():
                self.decks[f.stem] = {"count": data["page_count"], "short": data["short"]}

    def page_url(self, key: str) -> str:
        """The address of a page outside the site (site/nav.py page_address). The midterm pages live only in the
        site, so their address is the site's deep link <site url>#<key>."""
        if key in self.by_key:
            return self.by_key[key]["url"]
        return self.site_url + "#" + key

    def address(self, key: str, anchor: str = "") -> str:
        url = self.page_url(key)
        if not anchor:
            return url
        return url + ("/" if "#" in url else "#") + anchor

    def site_ok(self, key: str, anchor: str) -> str | None:
        page = self.by_key.get(key)
        if not page or not page.get("joined") or page.get("separate") or page.get("link_only"):
            return f"site page {key!r} is not a joined page of the site"
        if anchor and anchor not in {a["id"] for a in self.anchors.get(key, {}).get("anchors", [])}:
            return f"site anchor {key}#{anchor} is not in site/anchors.json"
        return None


# ------------------------------------------------------------------------------------------------ inline Markdown
TOKEN = re.compile(r"`+|\\\(|\\\[")
BOLD = re.compile(r"\*\*(?=\S)(.+?)(?<=\S)\*\*")
HTML_TAG = re.compile(r"<[A-Za-z/!?]")


def inline(text: str, where: tuple) -> str:
    """Inline Markdown: code spans, TeX in \\( \\) and \\[ \\] (kept for MathJax), **bold**; all else escaped."""
    keep: list[str] = []
    plain: list[str] = []
    pos = 0
    while True:
        m = TOKEN.search(text, pos)
        if not m:
            plain.append(text[pos:])
            break
        plain.append(text[pos:m.start()])
        tok = m.group(0)
        if tok.startswith("`"):
            close = re.compile(r"(?<!`)" + re.escape(tok) + r"(?!`)")
            c = close.search(text, m.end())
            if not c:
                PROBLEMS.add(*where, f"unclosed inline code: {text[m.start():m.start() + 40]!r}")
                plain.append(text[m.start():])
                break
            body = text[m.end():c.start()]
            if len(body) > 1 and body.startswith(" ") and body.endswith(" ") and body.strip():
                body = body[1:-1]
            keep.append(f"<code>{esc(body)}</code>")
            pos = c.end()
        else:
            closer = "\\)" if tok == "\\(" else "\\]"
            c = text.find(closer, m.end())
            if c < 0:
                PROBLEMS.add(*where, f"unclosed math {tok}: {text[m.start():m.start() + 40]!r}")
                plain.append(text[m.start():])
                break
            keep.append(esc(text[m.start():c + 2]))
            pos = c + 2
        plain.append(f"\x00{len(keep) - 1}\x00")
    joined = "".join(plain)
    bare = re.sub(r"\x00\d+\x00", "", joined)
    if HTML_TAG.search(bare):
        PROBLEMS.add(*where, f"HTML in the text: {HTML_TAG.search(bare).group(0)!r} in {bare[:60]!r}")
    if "$" in bare:
        PROBLEMS.add(*where, "a dollar sign outside code (TeX goes in \\( \\) or \\[ \\])")
    if re.search(r"\[[^\]]*\]\(", bare):
        PROBLEMS.add(*where, "a Markdown link in the text (links go in 함께 보기)")
    if re.search(r"\[(book|site|deck|q|url):", bare):
        PROBLEMS.add(*where, "a link mark outside 함께 보기")
    out = BOLD.sub(lambda b: f"<strong>{b.group(1)}</strong>", esc(joined).replace("\\|", "|"))
    return re.sub(r"\x00(\d+)\x00", lambda k: keep[int(k.group(1))], out)


def split_cells(row: str) -> list[str]:
    """Cells of a table row; a pipe inside code or math does not split."""
    s = row.strip()
    s = s.removeprefix("|")
    if s.endswith("|") and not s.endswith("\\|"):
        s = s[:-1]
    cells, cur, i = [], [], 0
    while i < len(s):
        ch = s[i]
        if ch == "`":
            run = re.match(r"`+", s[i:]).group(0)
            j = s.find(run, i + len(run))
            j = len(s) - len(run) if j < 0 else j
            cur.append(s[i:j + len(run)])
            i = j + len(run)
            continue
        if s.startswith("\\(", i) or s.startswith("\\[", i):
            closer = "\\)" if s[i + 1] == "(" else "\\]"
            j = s.find(closer, i + 2)
            j = len(s) - 2 if j < 0 else j
            cur.append(s[i:j + 2])
            i = j + 2
            continue
        if s.startswith("\\|", i):
            cur.append("\\|")
            i += 2
            continue
        if ch == "|":
            cells.append("".join(cur).strip())
            cur = []
            i += 1
            continue
        cur.append(ch)
        i += 1
    cells.append("".join(cur).strip())
    return cells


# ------------------------------------------------------------------------------------------------ blocks
LIST_ITEM = re.compile(r"^( *)(?:(\d+)\.|-) (.*)$")


def blocks(lines: list, where_q: tuple) -> list:
    """Block Markdown of one section: paragraphs, lists (one nesting level), tables, display math, fenced code."""
    file, q = where_q
    out = []
    i = 0
    while i < len(lines):
        no, t = lines[i]
        where = (file, no, q)
        if t.strip() == "":
            i += 1
            continue
        if t.startswith("```"):
            lang = t[3:].strip()
            if lang not in FENCE_LANGS:
                PROBLEMS.add(*where, f"unknown code language {lang!r}")
            body = []
            i += 1
            while i < len(lines) and lines[i][1].rstrip() != "```":
                body.append(lines[i][1])
                i += 1
            if i >= len(lines):
                PROBLEMS.add(*where, "code block not closed")
            i += 1
            out.append(("code", lang, "\n".join(body), no))
            continue
        if t.startswith("\\["):
            if t.rstrip().endswith("\\]") and len(t.strip()) > 2:
                out.append(("math", t.strip(), no))
                i += 1
                continue
            if t.strip() != "\\[":
                PROBLEMS.add(*where, "display math must stand on one line or open with a line of its own")
            body = [t.strip()]
            i += 1
            while i < len(lines) and lines[i][1].strip() != "\\]":
                body.append(lines[i][1])
                i += 1
            if i >= len(lines):
                PROBLEMS.add(*where, "display math not closed")
            else:
                body.append("\\]")
            i += 1
            out.append(("math", "\n".join(body), no))
            continue
        if t.startswith("|"):
            rows = []
            while i < len(lines) and lines[i][1].startswith("|"):
                rows.append(lines[i])
                i += 1
            if len(rows) < 2 or not re.fullmatch(r"\|?\s*:?-{2,}:?\s*(\|\s*:?-{2,}:?\s*)*\|?\s*", rows[1][1]):
                PROBLEMS.add(*where, "a table needs a header row and a separator row")
                continue
            out.append(("table", rows, no))
            continue
        m = LIST_ITEM.match(t)
        if m and m.group(1) == "":
            ordered = m.group(2) is not None
            items = []
            while i < len(lines):
                no2, t2 = lines[i]
                m2 = LIST_ITEM.match(t2)
                if not m2:
                    break
                if m2.group(1) == "":
                    if (m2.group(2) is not None) != ordered:
                        break
                    items.append({"text": m2.group(3), "no": no2, "start": m2.group(2), "sub": None})
                elif len(m2.group(1)) >= 2:
                    sub_ordered = m2.group(2) is not None
                    if items[-1]["sub"] is None:
                        items[-1]["sub"] = {"ordered": sub_ordered, "items": []}
                    elif items[-1]["sub"]["ordered"] != sub_ordered:
                        PROBLEMS.add(file, no2, q, "a nested list mixes numbers and bullets")
                    items[-1]["sub"]["items"].append((no2, m2.group(3)))
                else:
                    PROBLEMS.add(file, no2, q, "a list item indented by one space")
                i += 1
            out.append(("list", ordered, items, no))
            continue
        if t.startswith((" ", "\t")):
            PROBLEMS.add(*where, "indented text outside a list")
            i += 1
            continue
        if t.startswith((">", "#")):
            PROBLEMS.add(*where, f"a line that starts with {t[0]!r} is not part of the format")
            i += 1
            continue
        para = []
        while i < len(lines):
            t2 = lines[i][1]
            if (t2.strip() == "" or t2.startswith(("```", "|", "\\[", " ", "\t", ">", "#"))
                    or (LIST_ITEM.match(t2) and LIST_ITEM.match(t2).group(1) == "")):
                break
            para.append(t2)
            i += 1
        out.append(("para", " ".join(p.strip() for p in para), no))
    return out


def render_blocks(items: list, where_q: tuple) -> str:
    file, q = where_q
    html_parts = []
    for b in items:
        kind = b[0]
        if kind == "para":
            html_parts.append(f"<p>{inline(b[1], (file, b[2], q))}</p>")
        elif kind == "code":
            lang = b[1]
            cls = f' class="lang-{lang}"' if lang else ""
            html_parts.append(f'<pre class="cb{" out" if lang == "text" else ""}"><code{cls}>{esc(b[2])}</code></pre>')
        elif kind == "math":
            html_parts.append(f'<div class="math">{esc(b[1])}</div>')
        elif kind == "table":
            rows = b[1]
            head = split_cells(rows[0][1])
            align = []
            for cell in split_cells(rows[1][1]):
                c = cell.strip()
                align.append("center" if c.startswith(":") and c.endswith(":") else
                             "right" if c.endswith(":") else "")
            body = [split_cells(r[1]) for r in rows[2:]]
            for r, (no, _t) in zip(body, rows[2:]):
                if len(r) != len(head):
                    PROBLEMS.add(file, no, q, f"table row has {len(r)} cells, the header {len(head)}")

            def cell(tag, text, k, no):
                a = align[k] if k < len(align) else ""
                style = f' style="text-align:{a}"' if a else ""
                return f"<{tag}{style}>{inline(text, (file, no, q))}</{tag}>"

            th = "".join(cell("th", c, k, rows[0][0]) for k, c in enumerate(head))
            trs = "".join("<tr>" + "".join(cell("td", c, k, no) for k, c in enumerate(r)) + "</tr>"
                          for r, (no, _t) in zip(body, rows[2:]))
            html_parts.append(f'<div class="tbl"><table><thead><tr>{th}</tr></thead><tbody>{trs}</tbody></table></div>')
        elif kind == "list":
            ordered, items = b[1], b[2]
            tag = "ol" if ordered else "ul"
            start = items[0]["start"]
            attr = f' start="{int(start)}"' if ordered and start and int(start) != 1 else ""
            lis = []
            for it in items:
                sub = ""
                if it["sub"]:
                    st = "ol" if it["sub"]["ordered"] else "ul"
                    sub = f"<{st}>" + "".join(f"<li>{inline(t, (file, no, q))}</li>"
                                              for no, t in it["sub"]["items"]) + f"</{st}>"
                lis.append(f"<li>{inline(it['text'], (file, it['no'], q))}{sub}</li>")
            html_parts.append(f"<{tag}{attr}>{''.join(lis)}</{tag}>")
    return "\n".join(html_parts)


# ------------------------------------------------------------------------------------------------ content files
HEAD_LINES = ["판정", "정답", "확인", "출처"]
LINK_LINE = re.compile(r"^- \[(book|site|deck|q|url):([^\]\s]+)\] (\S.*)$")


def parse_file(path: Path, parts: dict) -> list:
    """The questions of one content file, each with its head lines and its sections (lines with numbers)."""
    name = path.name
    m = re.fullmatch(r"q(\d{3})-(\d{3})\.md", name)
    if not m:
        PROBLEMS.add(name, None, None, "file name is not q<aaa>-<bbb>.md")
        return []
    lo, hi = int(m.group(1)), int(m.group(2))
    raw = path.read_text(encoding="utf-8")
    lines = [ln.removesuffix("\r") for ln in raw.split("\n")]
    if lines and lines[-1] == "":
        lines.pop()
    first = lines[0] if lines else ""
    hm = re.fullmatch(r"# (Ⅰ|Ⅱ|Ⅲ|Ⅳ) (.+) \((\d+)~(\d+)번\)", first)
    if not hm:
        PROBLEMS.add(name, 1, None, f"first line is not '# <part> <title> (<a>~<b>번)': {first!r}")
    else:
        part = next((p for p in parts.values() if PART_MARKS[p["id"]] == hm.group(1)), None)
        if not part or part["title"] != hm.group(2):
            PROBLEMS.add(name, 1, None, f"part title {hm.group(2)!r} does not match questions.json")
        if (int(hm.group(3)), int(hm.group(4))) != (lo, hi):
            PROBLEMS.add(name, 1, None, "range in the first line differs from the file name")
    questions = []
    cur = None
    section = None
    in_fence = False
    for idx, t in enumerate(lines[1:], start=2):
        if t.startswith("```"):
            if not in_fence:
                in_fence = True
            elif t.rstrip() == "```":
                in_fence = False
        elif not in_fence and t.startswith("#"):
            qm = re.fullmatch(r"## (\d+)번", t)
            sm = re.fullmatch(r"### (.+)", t)
            if qm:
                cur = {"n": int(qm.group(1)), "line": idx, "file": name, "head": {}, "head_lines": [],
                       "sections": []}
                questions.append(cur)
                section = None
                continue
            if sm and cur is not None:
                title = sm.group(1)
                if title not in SECTION_ORDER:
                    PROBLEMS.add(name, idx, cur["n"], f"unknown section {title!r}")
                section = {"title": title, "line": idx, "lines": []}
                cur["sections"].append(section)
                continue
            PROBLEMS.add(name, idx, cur["n"] if cur else None, f"unknown heading {t!r}")
            continue
        if cur is None:
            if t.strip():
                PROBLEMS.add(name, idx, None, "text before the first question")
            continue
        if section is None:
            if not t.strip():
                continue
            hm2 = re.fullmatch(r"(판정|정답|확인|출처): (\S.*)", t)
            if not hm2:
                PROBLEMS.add(name, idx, cur["n"], f"a line before the first section that is not a head line: {t[:50]!r}")
                continue
            cur["head_lines"].append((hm2.group(1), idx))
            if hm2.group(1) in cur["head"]:
                PROBLEMS.add(name, idx, cur["n"], f"{hm2.group(1)} given twice")
            cur["head"][hm2.group(1)] = (hm2.group(2).rstrip(), idx)
            continue
        section["lines"].append((idx, t))
    if in_fence:
        PROBLEMS.add(name, len(lines), None, "a code block is not closed at the end of the file")
    numbers = [q["n"] for q in questions]
    if numbers != list(range(lo, hi + 1)):
        missing = sorted(set(range(lo, hi + 1)) - set(numbers))
        extra = sorted(n for n in set(numbers) if numbers.count(n) > 1 or not lo <= n <= hi)
        PROBLEMS.add(name, None, None, f"questions out of order, missing {missing} or extra {extra}")
    return questions


def check_question(q: dict, targets: Targets, total: dict) -> None:
    """Head lines and sections of one question: order, presence, values, links."""
    name, n = q["file"], q["n"]
    order = [k for k, _ in q["head_lines"]]
    if order != HEAD_LINES:
        PROBLEMS.add(name, q["line"], n, f"head lines must be {', '.join(HEAD_LINES)} in this order, found {order}")
    verdict = q["head"].get("판정", ("", 0))[0]
    if verdict not in VERDICTS:
        PROBLEMS.add(name, q["head"].get("판정", ("", q["line"]))[1], n, f"판정 {verdict!r} is not one of {list(VERDICTS)}")
    answer = q["head"].get("정답", ("", 0))[0]
    if answer not in ANSWERS:
        PROBLEMS.add(name, q["head"].get("정답", ("", q["line"]))[1], n, f"정답 {answer!r} is not one of {list(ANSWERS)}")
    titles = [s["title"] for s in q["sections"]]
    idxs = [SECTION_ORDER.index(t) for t in titles if t in SECTION_ORDER]
    if idxs != sorted(set(idxs)) or len(idxs) != len(titles):
        PROBLEMS.add(name, q["line"], n, f"sections out of order or repeated: {titles}")
    for need in REQUIRED:
        if need not in titles:
            PROBLEMS.add(name, q["line"], n, f"section {need} is missing")
    if verdict in VERDICTS and (verdict != "맞음") != ("고친 곳" in titles):
        PROBLEMS.add(name, q["line"], n, f"고친 곳 {'missing' if verdict != '맞음' else 'present'} with 판정 {verdict}")
    for s in q["sections"]:
        if not any(t.strip() for _, t in s["lines"]):
            PROBLEMS.add(name, s["line"], n, f"section {s['title']} is empty")
        if s["title"] == "함께 보기":
            links = []
            for no, t in s["lines"]:
                if not t.strip():
                    continue
                lm = LINK_LINE.match(t)
                if not lm:
                    PROBLEMS.add(name, no, n, f"not a link line: {t[:60]!r}")
                    continue
                kind, target, label = lm.groups()
                problem = check_link(kind, target, n, targets)
                if problem:
                    PROBLEMS.add(name, no, n, problem)
                links.append((kind, target, label, no))
                total[kind] = total.get(kind, 0) + 1
            s["links"] = links
        if s["title"] == "해 보기":
            kinds = [b[0] + (":" + b[1] if b[0] == "code" else "") for b in blocks(s["lines"], (name, n))]
            if len(kinds) < 3 or kinds[-2:] != ["code:python", "code:text"] or any(k != "para" for k in kinds[:-2]):
                PROBLEMS.add(name, s["line"], n, f"해 보기 must be text, a python block and a text block, found {kinds}")


def check_link(kind: str, target: str, n: int, targets: Targets) -> str | None:
    if kind == "book":
        m = re.fullmatch(r"([123])/(\d+)#(.+)", target)
        if not m:
            return f"book link {target!r} is not <vol>/<chapter>#<anchor>"
        book = targets.books.get((int(m.group(1)), int(m.group(2))))
        if not book:
            return f"book {m.group(1)} has no chapter {m.group(2)}"
        if m.group(3) not in book["anchors"]:
            return f"anchor {m.group(3)!r} is not a heading of book {m.group(1)} chapter {m.group(2)}"
        return None
    if kind == "site":
        key, _, anchor = target.partition("#")
        return targets.site_ok(key, anchor)
    if kind == "deck":
        m = re.fullmatch(r"([a-z0-9]+)#p(\d+)", target)
        if not m:
            return f"deck link {target!r} is not <id>#p<n>"
        deck = targets.decks.get(m.group(1))
        if not deck:
            return f"deck {m.group(1)!r} has no viewer in the site"
        if not 1 <= int(m.group(2)) <= deck["count"]:
            return f"deck {m.group(1)} has {deck['count']} pages, not {m.group(2)}"
        return None
    if kind == "q":
        if not target.isdigit() or not 1 <= int(target) <= 300:
            return f"question link {target!r} is not 1 to 300"
        if int(target) == n:
            return "a question links to itself"
        return None
    if kind == "url":
        if not target.startswith("https://"):
            return f"url {target!r} is not https"
        if target.startswith("https://docs.python.org/") and not target.startswith(DOCS_PREFIX):
            return f"Python docs link {target!r} is not under /3.14/"
        return None
    return f"unknown link kind {kind}"


# ------------------------------------------------------------------------------------------------ page parts
def page_of(n: int) -> str:
    for key, _f, _p, lo, hi, _s, _t in QUESTION_PAGES:
        if lo <= n <= hi:
            return key
    raise ValueError(n)


def q_href(n: int, here: str, targets: Targets) -> str:
    key = page_of(n)
    return f"#q{n}" if key == here else targets.address(key, f"q{n}")


def ext_attrs(href: str, same_page: bool = False) -> str:
    return f'href="{att(href)}"' + ("" if same_page else ' target="_blank" rel="noopener"')


def link_html(kind: str, target: str, label: str, here: str, where: tuple, targets: Targets) -> str:
    text = inline(label, where)
    tag = f'<span class="lk lk-{kind}">{LINK_KINDS[kind]}</span> '
    if kind == "book":
        m = re.fullmatch(r"([123])/(\d+)#(.+)", target)
        book = targets.books[(int(m.group(1)), int(m.group(2)))]
        return tag + f'<a {ext_attrs(BOOK_REPO + book["path"] + "#" + m.group(3))}>{text}</a>'
    if kind == "site":
        key, _, anchor = target.partition("#")
        return tag + f'<a {ext_attrs(targets.address(key, anchor))}>{text}</a>'
    if kind == "deck":
        deck, page = target.split("#p")
        info = targets.decks[deck]
        return tag + (f'<span class="lab-deck-ref" data-deck="{att(deck)}" data-deck-page="{int(page)}">{text} '
                      f'({esc(info["short"])} {int(page)}쪽)</span>')
    if kind == "q":
        n = int(target)
        same = page_of(n) == here
        return tag + f'<a {ext_attrs(q_href(n, here, targets), same)}>{text}</a>'
    return tag + f'<a {ext_attrs(target)}>{text}</a>'


def render_question(meta: dict, q: dict, here: str, targets: Targets) -> str:
    n = meta["n"]
    file = q["file"]
    verdict = q["head"]["판정"][0]
    answer = ANSWERS[q["head"]["정답"][0]]
    tag = f'{meta["book"]}권 {meta["chapter"]}장'
    is_code = bool(meta["code"])
    opts = []
    for k, text in enumerate(meta["options"], start=1):
        opts.append(f'<li><button type="button" class="opt" data-n="{k}"><span class="on">{MARK[k]}</span>'
                    f'<span class="ot{" mono" if is_code else ""}">{esc(text)}</span></button></li>')
    code = (f'<div class="qcode pdf"><pre><code>{esc(meta["code"])}</code></pre></div>' if meta["code"] else "")
    keyed = meta["answer"]
    ans_line = f'정답 <strong class="am">{MARK[answer]}</strong>'
    if answer != keyed:
        ans_line += f' <span class="was">(PDF의 정답은 {MARK[keyed]})</span>'
    ans_line += f' <span class="badge v-{VERDICTS[verdict]}">{esc(verdict)}</span>'
    parts = []
    for s in q["sections"]:
        title = s["title"]
        if title == "함께 보기":
            lis = "".join(f"<li>{link_html(k, t, label, here, (file, no, n), targets)}</li>"
                          for k, t, label, no in s["links"])
            body = f'<ul class="see">{lis}</ul>'
        else:
            body = render_blocks(blocks(s["lines"], (file, n)), (file, n))
        cls = {"고친 곳": " fixnote", "해 보기": " try"}.get(title, "")
        parts.append(f'<div class="part{cls}"><h4>{esc(title)}</h4>\n{body}\n</div>')
    check = inline(q["head"]["확인"][0], (file, q["head"]["확인"][1], n))
    return (f'<article class="q" id="q{n}" data-answer="{answer}">\n'
            f'<div class="qh"><h3>{n}번</h3><span class="tag">{tag}</span></div>\n'
            f'<p class="stem pdf">{esc(meta["stem"])}</p>\n{code}\n'
            f'<ol class="opts pdf">{"".join(opts)}</ol>\n<p class="pick" aria-live="polite" hidden></p>\n'
            f'<details class="sol"><summary>정답과 풀이</summary>\n<div class="sol-body">\n'
            f'<p class="ans">{ans_line}</p>\n'
            f'<div class="orig"><p class="lab">원래 풀이 <span>PDF 「정답과 풀이」에 실린 글 그대로</span></p>'
            f'<p class="pdf">{esc(meta["explanation"])}</p></div>\n'
            f'<p class="chk"><span class="lab">확인</span> {check}</p>\n'
            + "\n".join(parts) + "\n</div>\n</details>\n</article>")


# ------------------------------------------------------------------------------------------------ document
CSS = r"""
:root{
  --paper:#EEF2F4; --sheet:#FFFFFF; --ink:#14202A; --ink-2:#4B5A66; --rule:#C9D3D9; --accent:#0F6B8C;
  --accent-soft:#DCEEF4; --code-bg:#F2F5F7; --bad:#B3261E; --bad-soft:#FBE3E0; --good:#1D7044; --good-soft:#DDF0E4;
  --note-soft:#FFF3D6; --note-ink:#6A4B00;
  --display:"Orbit","IBM Plex Sans KR","Apple SD Gothic Neo","Malgun Gothic",sans-serif;
  --body:"IBM Plex Sans KR","Apple SD Gothic Neo","Malgun Gothic",sans-serif;
  --mono:"IBM Plex Mono",Consolas,"D2Coding","Malgun Gothic",monospace;
  --t-xs:12.5px; --t-sm:14px; --t-md:16px; --t-lg:20px; --t-xl:26px; --t-hero:clamp(28px,4.6vw,40px);
}
@media (prefers-color-scheme:dark){
  :root:not([data-theme="light"]){
    color-scheme:dark;
    --paper:#0E151A; --sheet:#162028; --ink:#E5ECF0; --ink-2:#A2B1BB; --rule:#33424D; --accent:#5CC2E0;
    --accent-soft:#113745; --code-bg:#111A20; --bad:#FF8A80; --bad-soft:#4A1E1B; --good:#73D39C; --good-soft:#143826;
    --note-soft:#3A2F12; --note-ink:#F3D88E;
  }
}
:root[data-theme="dark"]{
  color-scheme:dark;
  --paper:#0E151A; --sheet:#162028; --ink:#E5ECF0; --ink-2:#A2B1BB; --rule:#33424D; --accent:#5CC2E0;
  --accent-soft:#113745; --code-bg:#111A20; --bad:#FF8A80; --bad-soft:#4A1E1B; --good:#73D39C; --good-soft:#143826;
  --note-soft:#3A2F12; --note-ink:#F3D88E;
}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
@media (prefers-reduced-motion:reduce){html{scroll-behavior:auto}}
body{margin:0;background:var(--paper);color:var(--ink);font-family:var(--body);font-size:var(--t-md);line-height:1.75;
  word-break:keep-all;overflow-wrap:break-word;
  padding-left:max(16px,env(safe-area-inset-left,0px));padding-right:max(16px,env(safe-area-inset-right,0px))}
a{color:var(--accent)}
:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
.layout{display:grid;grid-template-columns:220px minmax(0,1fr);gap:40px;max-width:1180px;margin:0 auto;padding-block:28px 80px}
main{min-width:0;max-width:860px}
.toc{position:sticky;top:calc(env(safe-area-inset-top,0px) + 20px);align-self:start;max-height:calc(100vh - 40px);overflow:auto;font-size:var(--t-sm)}
.toc details>summary{display:none}
.toc .toc-title{font-family:var(--display);font-size:var(--t-sm);letter-spacing:.08em;color:var(--ink-2);margin:0 0 8px}
.toc ol{list-style:none;margin:0;padding:0;display:flex;flex-direction:column;gap:2px}
.toc a{display:block;padding:5px 10px;border-radius:6px;color:var(--ink-2);text-decoration:none;line-height:1.4}
.toc a .rng{display:block;font-size:var(--t-xs);opacity:.85}
.toc a:hover{background:var(--sheet);color:var(--ink)}
.toc a.on{background:var(--accent-soft);color:var(--ink);font-weight:600}
@media (max-width:980px){
  .layout{grid-template-columns:minmax(0,1fr);gap:0;padding-top:0}
  .toc{position:sticky;top:env(safe-area-inset-top,0px);z-index:20;max-height:none;overflow:visible;background:var(--paper);
    border-bottom:1px solid var(--rule);margin-inline:calc(-1 * max(16px,env(safe-area-inset-left,0px)));
    padding:8px max(16px,env(safe-area-inset-left,0px))}
  .toc details>summary{display:flex;align-items:center;justify-content:space-between;cursor:pointer;list-style:none;font-weight:600;padding:4px 0}
  .toc details>summary::-webkit-details-marker{display:none}
  .toc details>summary .now{font-weight:400;color:var(--ink-2);font-size:var(--t-xs);overflow:hidden;text-overflow:ellipsis;white-space:nowrap;margin-left:12px}
  .toc details:not([open]) .toc-body{display:none}
  .toc .toc-body{max-height:60vh;overflow:auto;padding-block:6px}
  .toc .toc-title{display:none}
}
.hero{padding-block:8px 18px;border-bottom:1px solid var(--rule);margin-bottom:12px}
.eyebrow{font-size:var(--t-xs);letter-spacing:.12em;color:var(--ink-2);margin:0}
h1{font-family:var(--display);font-size:var(--t-hero);line-height:1.2;margin:6px 0 10px;text-wrap:balance;font-weight:700}
.hero p{max-width:68ch;margin:0 0 8px;color:var(--ink-2)}
h1 .sub{font-size:.6em;color:var(--ink-2);margin-left:8px;white-space:nowrap}
nav.set{margin:14px 0 4px}
nav.set ul{display:flex;flex-wrap:wrap;gap:6px 8px;list-style:none;margin:0;padding:0}
nav.set li{margin:0}
nav.set a,nav.set span.here{display:inline-block;font-size:var(--t-xs);border:1px solid var(--rule);border-radius:999px;padding:3px 11px;
  background:var(--sheet);text-decoration:none;color:var(--ink)}
nav.set span.here{background:var(--accent-soft);border-color:var(--accent);font-weight:600}
.tools{display:flex;flex-wrap:wrap;gap:8px 10px;align-items:center;margin:14px 0 0;font-size:var(--t-sm);color:var(--ink-2)}
.tools button{font:inherit;font-size:var(--t-sm);color:var(--ink);background:var(--sheet);border:1px solid var(--rule);border-radius:6px;padding:5px 12px;cursor:pointer}
.tools button:hover{border-color:var(--accent)}
section.chapter,section.block{padding-block:30px 8px;border-bottom:1px solid var(--rule)}
h2{font-weight:700;font-size:var(--t-xl);line-height:1.3;margin:0 0 6px;text-wrap:balance;scroll-margin-top:70px}
h2 .num{color:var(--accent);margin-right:10px;font-variant-numeric:tabular-nums}
.where{font-size:var(--t-sm);color:var(--ink-2);margin:0 0 14px}
p,li{max-width:70ch}
code{font-family:var(--mono);font-size:.92em;background:var(--code-bg);padding:1px 5px;border-radius:4px}
pre{margin:8px 0;overflow-x:auto;background:var(--code-bg);border-radius:6px;padding:10px 12px;font-family:var(--mono);font-size:13px;line-height:1.55;tab-size:4}
pre code{background:none;padding:0;font-size:inherit}
pre.out{border-left:3px solid var(--accent)}
table{border-collapse:collapse;font-size:var(--t-sm)}
.tbl{overflow-x:auto;max-width:100%;margin:10px 0}
th,td{border-bottom:1px solid var(--rule);padding:6px 10px;text-align:left;vertical-align:top}
th{font-weight:600;color:var(--ink-2)}
.math{overflow-x:auto;overflow-y:hidden;max-width:100%;padding-block:2px}
mjx-container[display="true"]{overflow-x:auto;overflow-y:hidden;max-width:100%;min-width:0!important}
mjx-container.mjx-wide{display:block!important;max-width:100%;overflow-x:auto;overflow-y:hidden;padding-block:4px}
article.q{background:var(--sheet);border:1px solid var(--rule);border-radius:10px;padding:14px 18px 12px;margin:16px 0;scroll-margin-top:70px}
.qh{display:flex;flex-wrap:wrap;align-items:baseline;gap:4px 12px}
.qh h3{margin:0;font-size:var(--t-lg);font-variant-numeric:tabular-nums}
.qh .tag{font-size:var(--t-xs);color:var(--ink-2);border:1px solid var(--rule);border-radius:999px;padding:1px 9px}
.stem{margin:8px 0;white-space:pre-line;font-weight:600;max-width:none}
.qcode pre{margin:8px 0 10px}
ol.opts{list-style:none;margin:8px 0;padding:0;display:flex;flex-direction:column;gap:6px;max-width:none}
ol.opts li{max-width:none}
button.opt{display:flex;gap:10px;align-items:flex-start;width:100%;text-align:left;font:inherit;color:var(--ink);background:transparent;
  border:1px solid var(--rule);border-radius:8px;padding:6px 12px;cursor:pointer;line-height:1.6}
button.opt:hover{border-color:var(--accent);background:var(--accent-soft)}
button.opt .on{font-weight:600;flex:none}
button.opt .ot{white-space:pre-wrap;min-width:0;overflow-wrap:anywhere}
button.opt .ot.mono{font-family:var(--mono);font-size:14px}
button.opt.right{border-color:var(--good);background:var(--good-soft)}
button.opt.wrong{border-color:var(--bad);background:var(--bad-soft)}
button.opt.key{border-color:var(--good);border-style:dashed}
.pick{margin:6px 0 0;font-size:var(--t-sm);font-weight:600}
.pick.right{color:var(--good)} .pick.wrong{color:var(--bad)}
details.sol{margin:10px 0 2px;border-top:1px dashed var(--rule)}
details.sol>summary{cursor:pointer;padding:8px 0 4px;font-weight:600;color:var(--accent);width:max-content;max-width:100%}
.sol-body{padding:2px 0 4px}
.ans{margin:6px 0 10px;font-size:var(--t-md)}
.ans .am{font-size:var(--t-lg)}
.ans .was{font-size:var(--t-sm);color:var(--bad)}
.badge{display:inline-block;font-size:var(--t-xs);font-weight:600;border-radius:999px;padding:1px 10px;margin-left:6px;vertical-align:2px}
.v-ok{color:var(--good);background:var(--good-soft)}
.v-fix{color:var(--note-ink);background:var(--note-soft)}
.v-key,.v-bad{color:var(--bad);background:var(--bad-soft)}
.orig{border-left:3px solid var(--rule);background:var(--paper);border-radius:0 6px 6px 0;padding:6px 12px;margin:8px 0;font-size:var(--t-sm)}
.orig p{margin:2px 0;white-space:pre-line;max-width:none}
.lab{font-weight:600;color:var(--ink-2);font-size:var(--t-xs);letter-spacing:.04em}
.lab span{font-weight:400;margin-left:6px}
.chk{font-size:var(--t-sm);color:var(--ink-2);margin:8px 0}
.chk .lab{margin-right:6px}
.part{margin:14px 0 0}
.part h4{font-size:var(--t-md);margin:0 0 4px;color:var(--ink)}
.part p{margin:4px 0 8px}
.part ol,.part ul{margin:4px 0 8px;padding-left:22px}
.part li{margin:2px 0}
.part.fixnote{background:var(--note-soft);border-radius:8px;padding:10px 14px}
.part.fixnote h4{color:var(--note-ink)}
ul.see{list-style:none;padding-left:0;font-size:var(--t-sm)}
ul.see li{margin:4px 0;max-width:none}
.lk{display:inline-block;min-width:3.6em;text-align:center;font-size:11.5px;color:var(--ink-2);border:1px solid var(--rule);border-radius:4px;padding:0 4px;margin-right:4px}
.akey-part{margin:12px 0 18px}
.akey-part h3{font-size:var(--t-md);margin:0 0 6px}
ol.akey{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(10,minmax(0,1fr));gap:4px;max-width:none}
ol.akey li{max-width:none}
ol.akey a{display:flex;justify-content:space-between;gap:2px;border:1px solid var(--rule);border-radius:5px;padding:2px 6px;background:var(--sheet);
  text-decoration:none;color:var(--ink);font-size:var(--t-sm);font-variant-numeric:tabular-nums}
ol.akey a .n{color:var(--ink-2);font-size:var(--t-xs)}
ol.akey a.fix{border-color:var(--note-ink);background:var(--note-soft)}
ol.akey a.key,ol.akey a.bad{border-color:var(--bad);background:var(--bad-soft)}
@media (max-width:640px){ol.akey{grid-template-columns:repeat(5,minmax(0,1fr))}}
.legend{font-size:var(--t-sm);color:var(--ink-2)}
.legend .sw{display:inline-block;width:14px;height:14px;border-radius:3px;vertical-align:-2px;margin:0 4px 0 10px;border:1px solid var(--rule)}
.legend .sw.fix{background:var(--note-soft);border-color:var(--note-ink)}
.legend .sw.key{background:var(--bad-soft);border-color:var(--bad)}
ul.fixes li{margin:6px 0}
ul.fixes .why{color:var(--ink-2);font-size:var(--t-sm)}
.counts td.n,.counts th.n{text-align:right;font-variant-numeric:tabular-nums}
footer{margin-top:36px;font-size:var(--t-sm);color:var(--ink-2)}
@media print{
  body{background:#fff;color:#000;padding:0}
  .toc,.tools,nav.set,.pick,.snav,.salso,.spages{display:none!important}
  .layout{display:block;padding:0}
  main{max-width:none}
  details.sol::details-content{content-visibility:visible;display:block}
  details.sol>summary{display:none}
  article.q{break-inside:avoid-page;border-color:#999}
  pre{white-space:pre-wrap;overflow:visible}
  a{color:inherit}
  h2{break-after:avoid-page}
}
"""

JS = r"""
(function () {
  'use strict';
  var MARK = ['없음', '①', '②', '③', '④'];
  document.addEventListener('click', function (e) {
    var b = e.target.closest && e.target.closest('button.opt');
    if (b) {
      var art = b.closest('article.q');
      var answer = +art.getAttribute('data-answer');
      var n = +b.getAttribute('data-n');
      art.querySelectorAll('button.opt').forEach(function (o) {
        o.classList.remove('right', 'wrong', 'key');
        if (+o.getAttribute('data-n') === answer && o !== b) o.classList.add('key');
      });
      var right = n === answer;
      b.classList.add(right ? 'right' : 'wrong');
      var p = art.querySelector('.pick');
      p.hidden = false;
      p.className = 'pick ' + (right ? 'right' : 'wrong');
      p.textContent = '고른 답 ' + MARK[n] + ': ' + (right ? '정답입니다.' : (answer ? '정답이 아닙니다. 정답은 ' + MARK[answer] + '입니다.' : '이 문항에는 맞는 보기가 없습니다.'));
      var d = art.querySelector('details.sol');
      if (d) d.open = true;
      return;
    }
    var f = e.target.closest && e.target.closest('button[data-fold]');
    if (f) {
      var open = f.getAttribute('data-fold') === 'open';
      document.querySelectorAll('details.sol').forEach(function (d) { d.open = open; });
      return;
    }
    var t = e.target.closest && e.target.closest('.toc a');
    if (t && window.matchMedia('(max-width:980px)').matches) {
      var td = document.getElementById('toc-details');
      if (td) td.open = false;
    }
  });
  // An inline formula wider than its line becomes a block of its own that scrolls sideways (class mjx-wide). A formula
  // in a closed fold has no width yet, so the check runs again when a fold opens and when the window changes size.
  window.fitMath = function (root) {
    root.querySelectorAll('mjx-container:not([display="true"])').forEach(function (c) {
      c.classList.remove('mjx-wide');
      var box = c.parentElement;
      if (box && c.getBoundingClientRect().width > box.clientWidth + 1) c.classList.add('mjx-wide');
    });
  };
  document.addEventListener('toggle', function (e) {
    if (e.target.open && e.target.querySelector) window.fitMath(e.target);
  }, true);
  var resizing = 0;
  window.addEventListener('resize', function () {
    clearTimeout(resizing);
    resizing = setTimeout(function () { window.fitMath(document); }, 200);
  });
  var saved = null;
  window.addEventListener('beforeprint', function () {
    saved = [];
    document.querySelectorAll('details.sol').forEach(function (d) { saved.push(d.open); d.open = true; });
  });
  window.addEventListener('afterprint', function () {
    if (!saved) return;
    document.querySelectorAll('details.sol').forEach(function (d, i) { d.open = saved[i]; });
    saved = null;
  });
  var td = document.getElementById('toc-details');
  if (td && window.matchMedia('(max-width:980px)').matches) td.open = false;
  var links = [].slice.call(document.querySelectorAll('.toc a[href^="#"]'));
  var heads = links.map(function (a) { return document.getElementById(a.getAttribute('href').slice(1)); });
  var now = document.getElementById('toc-now');
  function mark() {
    var cur = -1;
    for (var i = 0; i < heads.length; i++) { if (heads[i] && heads[i].getBoundingClientRect().top < 120) cur = i; }
    links.forEach(function (a, i) { a.classList.toggle('on', i === cur); });
    if (now) now.textContent = cur >= 0 ? links[cur].getAttribute('data-short') || '' : '';
  }
  var queued = false;
  window.addEventListener('scroll', function () {
    if (queued) return;
    queued = true;
    requestAnimationFrame(function () { queued = false; mark(); });
  }, { passive: true });
  mark();
})();
"""

HEAD = """<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{title}</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&family=IBM+Plex+Sans+KR:wght@400;600;700&family=Orbit&display=swap">
<style>{css}</style>
<script>
window.MathJax = {{
  tex: {{ inlineMath: [['\\\\(', '\\\\)']], displayMath: [['\\\\[', '\\\\]']] }},
  svg: {{ fontCache: 'global' }},
  startup: {{ pageReady: function () {{ return MathJax.startup.defaultPageReady().then(function () {{ if (window.fitMath) window.fitMath(document); }}); }} }},
  options: {{ skipHtmlTags: ['script', 'noscript', 'style', 'textarea', 'pre', 'code', 'select', 'input', 'button'], ignoreHtmlClass: 'pdf' }}
}};
</script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/mathjax/3.2.2/es5/tex-svg.min.js" async></script>
</head>
<body>
"""


def set_nav(here: str, targets: Targets) -> str:
    items = []
    for key, _f, _p, _lo, _hi, short, _t in PAGES:
        if key == here:
            items.append(f'<li><span class="here" aria-current="page">{esc(short)}</span></li>')
        else:
            items.append(f'<li><a {ext_attrs(targets.address(key))}>{esc(short)}</a></li>')
    return f'<nav class="set" aria-label="예상문제 풀이 페이지"><ul>{"".join(items)}</ul></nav>'


def document(title: str, toc: list, main_html: str) -> str:
    toc_items = "".join(f'<li><a href="#{att(i)}" data-short="{att(s)}">{label}</a></li>' for i, label, s in toc)
    return (HEAD.format(title=esc(title), css=CSS) + '<div class="layout">\n<nav class="toc" aria-label="목차">'
            '<p class="toc-title">목차</p><details id="toc-details" open><summary><span>목차</span>'
            f'<span class="now" id="toc-now"></span></summary><div class="toc-body"><ol id="toc-list">{toc_items}'
            f"</ol></div></details></nav>\n<main>\n{main_html}\n</main>\n</div>\n<script>{JS}</script>\n</body>\n</html>\n")


FOOTER = ("<footer><p>2026-12-08 작성. 문항, 보기, 원래 풀이는 학습자의 연습 자료인 예상문제집과 「정답과 풀이」 PDF에서 옮겼습니다. "
          "풀이의 근거는 교재 「파이썬 백과」의 원고(github.com/playideas/python-book, 커밋 ef89393f, 2026-10-25), "
          "이 사이트의 자습 페이지와 교안 슬라이드, Python 3.14.10에서 직접 돌린 코드입니다. "
          "원고의 글은 CC BY-NC-SA 4.0, 코드는 MIT 라이선스를 따릅니다.</p></footer>")


def question_page(key: str, part_id: str, lo: int, hi: int, title: str, short: str, questions: dict, metas: dict,
                  parts: dict, targets: Targets) -> str:
    part = parts[part_id]
    chapters: list = []
    for n in range(lo, hi + 1):
        bc = (metas[n]["book"], metas[n]["chapter"])
        if not chapters or chapters[-1][0] != bc:
            chapters.append((bc, []))
        chapters[-1][1].append(n)
    toc = []
    body = []
    for (book, ch), ns in chapters:
        cid = f"c{book}-{ch}"
        info = targets.books[(book, ch)]
        rng = f"{ns[0]}~{ns[-1]}번" if len(ns) > 1 else f"{ns[0]}번"
        toc.append((cid, f'{ch}장 {esc(short_title(info["title"]))}<span class="rng">{rng}</span>', f"{ch}장"))
        chapter_url = BOOK_REPO + info["path"]
        body.append(f'<section class="chapter"><h2 id="{cid}"><span class="num">{book}권 {ch}장</span>'
                    f'{esc(info["title"])}</h2>\n<p class="where">{rng} · <a {ext_attrs(chapter_url)}>원고 {ch}장</a>'
                    + chapter_site_links(book, ch, targets) + "</p>")
        for n in ns:
            body.append(render_question(metas[n], questions[n], key, targets))
        body.append("</section>")
    fixed = sum(1 for n in range(lo, hi + 1) if questions[n]["head"]["판정"][0] != "맞음")
    hero = (f'<header class="hero"><p class="eyebrow">중간고사 예상문제 풀이 증보 · {PART_MARKS[part_id]} {esc(part["title"])}'
            f' · {esc(part["scope"])}</p>\n<h1>{esc(short)} <span class="sub">{lo}~{hi}번</span></h1>\n'
            f"<p>문제를 먼저 풀어 보고 보기를 누릅니다. 누른 보기가 정답인지 알려 주고 그 문항의 「정답과 풀이」를 엽니다. "
            f"고른 답은 어디에도 저장되지 않습니다.</p>\n"
            f"<p>풀이마다 PDF의 원래 풀이를 그대로 싣고, 그 아래에 핵심, 자세한 풀이, 보기 설명, 더 알 것, 직접 돌려 본 코드, 함께 볼 곳을 "
            f"더했습니다. 이 페이지의 {hi - lo + 1}문항 가운데 {fixed}문항은 원래 풀이에 틀린 곳이 있어 「고친 곳」에 바로잡았습니다.</p>\n"
            + set_nav(key, targets)
            + '\n<div class="tools"><button type="button" data-fold="open">풀이 모두 펴기</button>'
              '<button type="button" data-fold="close">풀이 모두 접기</button>'
              '<span>인쇄하면 모든 풀이가 펴진 채로 나옵니다.</span></div>\n</header>')
    return document(title, toc, hero + "\n" + "\n".join(body) + "\n" + FOOTER)


def short_title(title: str) -> str:
    """A chapter title up to its colon (the book's titles are 'name: subtitle')."""
    return title.split(":", 1)[0].strip()


def chapter_site_links(book: int, ch: int, targets: Targets) -> str:
    entry = next((s for s in targets.sources["site"] if s["vol"] == book and s["chapter"] == ch), None)
    if not entry or not entry["pages"]:
        return ""
    out = []
    for p in entry["pages"]:
        key = p["key"]
        if targets.site_ok(key, ""):
            continue
        anchor = p["anchors"][0]["id"] if p["anchors"] and (len(p["anchors"]) <= 3 and "전체" not in p["why"]) else ""
        if anchor and targets.site_ok(key, anchor):
            anchor = ""
        label = targets.by_key[key]["label"]
        out.append(f'<a {ext_attrs(targets.address(key, anchor))} title="{att(p["why"])}">{esc(label)}</a>')
    return " · 자습서: " + ", ".join(out) if out else ""


def first_sentences(lines: list, count: int = 2) -> str:
    """The first sentences of the first paragraph of a section (raw Markdown), for the list of corrections."""
    text = ""
    for _no, t in lines:
        if t.strip():
            text = t.strip()
            break
    text = re.sub(r"^(\d+\.|-) ", "", text)
    protected = re.sub(r"`[^`]*`|\\\(.*?\\\)", lambda m: "x" * len(m.group(0)), text)
    ends = [m.end() for m in re.finditer(r"[다요]\.(?=\s|$)", protected)]
    if len(ends) >= count:
        return text[:ends[count - 1]]
    return text


def overview_page(questions: dict, metas: dict, parts: dict, data: dict, targets: Targets) -> str:
    key = "midterm"
    title = PAGES[0][6]
    counts = {v: 0 for v in VERDICTS}
    for q in questions.values():
        counts[q["head"]["판정"][0]] += 1
    changed = [n for n in sorted(questions) if ANSWERS[questions[n]["head"]["정답"][0]] != metas[n]["answer"]]
    not_ok = [n for n in sorted(questions) if questions[n]["head"]["판정"][0] != "맞음"]
    toc = [("about", "이 페이지들", "이 페이지들"), ("use", "쓰는 법", "쓰는 법"), ("verify", "정답을 확인한 방법", "확인한 방법"),
           ("key", "정답표 300문항", "정답표"), ("fixes", f"원래 풀이를 고친 문항 {len(not_ok)}개", "고친 문항"),
           ("map", "장별 지도", "장별 지도"), ("sources", "자료와 라이선스", "자료와 라이선스")]
    page_rows = "".join(
        f'<tr><td><a {ext_attrs(targets.address(k))}>{esc(s)}</a></td><td>{esc(parts[p]["title"])}</td>'
        f'<td class="n">{lo}~{hi}번</td><td>{esc(parts[p]["scope"]) if k not in ("midterm4", "midterm5") else ("3권 1~6장" if k == "midterm4" else "3권 7~12장")}</td></tr>'
        for k, _f, p, lo, hi, s, _t in QUESTION_PAGES)
    out = ['<header class="hero"><p class="eyebrow">중간고사 예상문제 풀이 증보</p>\n<h1>예상문제 300제, 풀이를 보충하고 증보했습니다</h1>\n'
           "<p>2026-12-14가 있는 주의 중간고사를 위해 받은 예상문제 300문항의 「정답과 풀이」를 보충하고 증보한 페이지입니다. "
           "PDF의 풀이는 한두 줄이라서 빠진 설명이 많습니다. 여기서는 문항마다 그 풀이를 그대로 보이고, 정답이 나오는 과정을 처음부터 끝까지 적고, "
           "교재 원고와 이 사이트의 자습 페이지와 교안 슬라이드로 이어 두었습니다.</p>\n" + set_nav(key, targets) + "\n</header>",
           '<section class="block"><h2 id="about">이 페이지들</h2>\n'
           "<p>문항은 여섯 페이지에 나뉘어 있습니다. 이 안내 페이지와 아래 다섯 문항 페이지입니다.</p>\n"
           f'<div class="tbl"><table><thead><tr><th>페이지</th><th>부</th><th>문항</th><th>범위</th></tr></thead><tbody>{page_rows}</tbody></table></div>\n'
           "<p>문항 페이지의 문항마다 이런 순서로 적었습니다. 문제와 보기는 문제집에 실린 그대로입니다. 「정답과 풀이」를 펴면 정답과 판정, PDF의 원래 풀이, "
           "정답을 확인한 방법이 나오고, 그 아래에 다음 칸이 이어집니다.</p>\n<ul>"
           "<li><strong>핵심</strong>: 문항이 묻는 규칙이나 생각을 한두 문장으로 적었습니다.</li>"
           "<li><strong>풀이</strong>: 정답에 이르는 과정입니다. 코드 문항은 줄마다 값이 어떻게 바뀌는지, 계산 문항은 모든 단계를 적었습니다.</li>"
           "<li><strong>보기</strong>: 원래 풀이의 보기 설명이 모자라거나 틀린 문항에서 보기마다 다시 적었습니다.</li>"
           "<li><strong>고친 곳</strong>: 원래 풀이에 틀린 문장이 있는 문항에만 있습니다. 무엇이 틀렸고 무엇이 맞는지, 그 근거를 적었습니다.</li>"
           "<li><strong>더 알기</strong>: 시험에 함께 나올 만한 규칙, 자주 하는 실수, 교재와 수업이 보인 숫자입니다.</li>"
           "<li><strong>해 보기</strong>: 직접 돌려 본 짧은 코드와 그 출력입니다. 출력은 Python 3.14.10에서 찍힌 그대로입니다.</li>"
           "<li><strong>함께 보기</strong>: 그 점을 가르치는 교재 원고의 절, 자습서의 절, 교안 쪽, 같은 생각을 묻는 다른 문항입니다.</li></ul>\n</section>",
           '<section class="block"><h2 id="use">쓰는 법</h2>\n<ol>'
           "<li>문항 페이지에서 문제를 먼저 풀고 보기를 누릅니다. 누른 보기가 정답인지 알려 주고, 그 문항의 「정답과 풀이」가 열립니다.</li>"
           "<li>답만 빨리 맞춰 보려면 아래 정답표를 씁니다. 번호를 누르면 그 문항으로 갑니다.</li>"
           "<li>문항 페이지 위의 단추로 모든 풀이를 한꺼번에 펴거나 접습니다. 인쇄하면 모든 풀이가 펴진 채로 나오고, 문항 하나가 한 쪽에 들어가면 쪽이 나뉘지 않습니다.</li>"
           "<li>고른 답은 저장되지 않습니다. 페이지를 다시 열면 처음 상태입니다.</li>"
           "<li>함께 보기의 교재 링크는 GitHub의 원고로, 자습서와 교안 링크는 이 사이트의 페이지로 갑니다.</li></ol>\n</section>",
           '<section class="block"><h2 id="verify">정답을 확인한 방법</h2>\n<ul>'
           "<li>두 PDF를 글자 단위로 읽어 문항 300개를 옮겼습니다. 문제집과 「정답과 풀이」의 문제, 보기가 모두 같고, 「정답과 풀이」 1~3쪽의 정답표도 문항마다 적힌 정답과 같습니다.</li>"
           "<li>코드가 있는 60문항(1~60번)은 문항의 코드를 Python 3.14.10으로 실행해 출력을 정답과 맞춰 보았습니다. 검토 단계에서는 Python 3.12.16과 3.15.2로도 돌려 같은 출력을 얻었습니다.</li>"
           "<li>개념 문항은 교재 원고의 해당 절, 이 사이트의 자습 페이지와 그 검증된 실행 결과, 교안 슬라이드로 확인했습니다. 문항마다 「확인」 줄에 무엇으로 확인했는지 적었습니다.</li>"
           "<li>풀이를 쓴 단계와 따로, 검토 단계가 60문항씩 다시 보았습니다. 검토 단계는 풀이를 읽기 전에 스스로 답을 정했고, 300문항 모두 PDF의 정답과 같았습니다. 「해 보기」의 코드는 다시 돌려 출력이 같은지 보았습니다. 걸린 시간을 찍는 109, 170, 177, 178번은 시간 숫자만 달랐습니다.</li>"
           "<li>판정은 한 가지 기준을 따릅니다. 원래 풀이의 문장이 쓰인 그대로 하나라도 틀리면 「풀이 고침」입니다. 오답 보기가 어떤 착각에서 나왔다는 설명도 그 착각대로 계산해서 그 보기가 나오지 않으면 틀린 것으로 셉니다. 원래 풀이가 말한 것이 모두 맞으면 빠진 설명이 있어도 「맞음」이고, 빠진 것은 「보기」와 「풀이」에서 채웠습니다.</li></ul>\n"
           '<div class="tbl"><table class="counts"><thead><tr><th>판정</th><th class="n">문항</th><th>뜻</th></tr></thead><tbody>'
           f'<tr><td><span class="badge v-ok">맞음</span></td><td class="n">{counts["맞음"]}</td><td>정답과 원래 풀이가 맞습니다.</td></tr>'
           f'<tr><td><span class="badge v-fix">풀이 고침</span></td><td class="n">{counts["풀이 고침"]}</td><td>정답은 맞고, 원래 풀이에 틀린 문장이 있습니다.</td></tr>'
           f'<tr><td><span class="badge v-key">정답 고침</span></td><td class="n">{counts["정답 고침"]}</td><td>PDF의 정답이 틀렸습니다.</td></tr>'
           f'<tr><td><span class="badge v-bad">문항 결함</span></td><td class="n">{counts["문항 결함"]}</td><td>맞는 보기가 없거나 둘 이상이거나, 쓰인 대로는 풀 수 없습니다.</td></tr>'
           "</tbody></table></div>\n"
           + ("<p>PDF의 정답을 바꾼 문항은 없습니다. 300문항 모두 PDF의 정답이 맞습니다.</p>" if not changed else
              f"<p>PDF의 정답을 바꾼 문항은 {len(changed)}개입니다: "
              + ", ".join(f'<a {ext_attrs(q_href(n, key, targets))}>{n}번</a>' for n in changed) + ".</p>")
           + "\n</section>"]
    # answer table
    akey = ['<section class="block"><h2 id="key">정답표 300문항</h2>\n<p class="legend">번호를 누르면 그 문항으로 갑니다.'
            '<span class="sw fix"></span>원래 풀이를 고친 문항<span class="sw key"></span>정답을 바꾸었거나 결함이 있는 문항</p>']
    for k, _f, p, lo, hi, s, _t in QUESTION_PAGES:
        cells = []
        for n in range(lo, hi + 1):
            v = VERDICTS[questions[n]["head"]["판정"][0]]
            a = ANSWERS[questions[n]["head"]["정답"][0]]
            cls = "" if v == "ok" else f' class="{v}"'
            tip = questions[n]["head"]["판정"][0] + (f", PDF의 정답 {MARK[metas[n]['answer']]}" if a != metas[n]["answer"] else "")
            cells.append(f'<li><a {ext_attrs(q_href(n, key, targets))}{cls} title="{att(tip)}">'
                         f'<span class="n">{n}</span><span>{MARK[a]}</span></a></li>')
        akey.append(f'<div class="akey-part"><h3>{esc(s)} ({lo}~{hi}번)</h3><ol class="akey">{"".join(cells)}</ol></div>')
    akey.append("</section>")
    out.append("\n".join(akey))
    # corrections
    fixes = [f'<section class="block"><h2 id="fixes">원래 풀이를 고친 문항 {len(not_ok)}개</h2>\n'
             "<p>판정이 「맞음」이 아닌 문항입니다. 줄마다 그 문항의 「고친 곳」 첫머리를 옮겼습니다. 번호를 누르면 문항으로 가고, 근거와 바른 설명은 문항의 「고친 곳」에 있습니다.</p>\n"
             '<ul class="fixes">']
    for n in not_ok:
        q = questions[n]
        sec = next(s for s in q["sections"] if s["title"] == "고친 곳")
        line = first_sentences(sec["lines"])
        v = q["head"]["판정"][0]
        fixes.append(f'<li><a {ext_attrs(q_href(n, key, targets))}>{n}번</a> <span class="badge v-{VERDICTS[v]}">{esc(v)}</span> '
                     f'<span class="tag">{metas[n]["book"]}권 {metas[n]["chapter"]}장</span><br>'
                     f'<span class="why">{inline(line, (q["file"], sec["line"], n))}</span></li>')
    fixes.append("</ul>\n</section>")
    out.append("\n".join(fixes))
    # chapter map
    rows = []
    for k, _f, p, lo, hi, s, _t in QUESTION_PAGES:
        seen = []
        for n in range(lo, hi + 1):
            bc = (metas[n]["book"], metas[n]["chapter"])
            if bc not in [b for b, _ in seen]:
                seen.append((bc, []))
            seen[-1][1].append(n)
        for (book, ch), ns in seen:
            info = targets.books[(book, ch)]
            rng = f"{ns[0]}~{ns[-1]}번" if len(ns) > 1 else f"{ns[0]}번"
            fixed = sum(1 for n in ns if questions[n]["head"]["판정"][0] != "맞음")
            site = chapter_site_links(book, ch, targets).removeprefix(" · 자습서: ")
            decks = chapter_deck_refs(book, ch, targets)
            rows.append(f'<tr><td>{book}권 {ch}장</td><td><a {ext_attrs(BOOK_REPO + info["path"])}>{esc(info["title"])}</a></td>'
                        f'<td><a {ext_attrs(targets.address(k, f"c{book}-{ch}"))}>{rng}</a></td><td class="n">{len(ns)}</td>'
                        f'<td class="n">{fixed}</td><td>{site or "없음"}{("<br>" + decks) if decks else ""}</td></tr>')
    out.append('<section class="block"><h2 id="map">장별 지도</h2>\n'
               "<p>장마다 문항 수, 원래 풀이를 고친 문항 수, 그 장을 가르치는 자습서 페이지와 교안 쪽입니다. 장 제목은 GitHub의 원고로, 문항 번호는 그 장의 문항으로 갑니다. "
               "1권은 8~10장만, 2권은 몇 장만 자습서에 짝이 있습니다. 3권은 장마다 자습 페이지가 있습니다.</p>\n"
               '<div class="tbl"><table><thead><tr><th>장</th><th>원고</th><th>문항</th><th class="n">수</th><th class="n">고침</th>'
               f'<th>자습서와 교안</th></tr></thead><tbody>{"".join(rows)}</tbody></table></div>\n</section>')
    src = data["source"]
    out.append('<section class="block"><h2 id="sources">자료와 라이선스</h2>\n<ul>'
               f"<li>문항, 보기, 원래 풀이: 학습자가 받은 연습 자료 두 PDF입니다. 예상문제집({src['pages']['questions_pdf']}쪽)과 「정답과 풀이」({src['pages']['answers_pdf']}쪽)입니다. "
               "문제와 보기와 원래 풀이는 PDF에 실린 글자 그대로 옮겼고, 고치지 않았습니다. 다만 PDF에서 줄이 바뀐 자리는 이어 붙였고, 코드 상자가 다음 줄로 넘겨 그린 긴 줄은 한 줄로 되돌렸습니다. 띄어 써도 붙여 써도 되는 이음 14곳은 더 흔한 표기를 골랐습니다. "
               "글자는 PDFium으로 뽑았고, 모든 쪽을 pdftotext와 Ghostscript로 뽑은 글과 맞춰 보았습니다. 두 PDF에는 그림이 없어서 쪽 그림은 싣지 않았습니다. "
               "학습자가 2026-12-08에 이 문항을 사이트에 실어도 된다고 했고, 이 사이트에는 학습자의 공부용 사본으로 들어 있습니다.</li>"
               '<li>교재 원고: 「파이썬 백과」 1권(파이썬), 2권(딥러닝), 3권(로봇)의 원고입니다(<a href="https://github.com/Kwangseok-Won/python-book" target="_blank" rel="noopener">github.com/Kwangseok-Won/python-book</a>). '
               f"2026-10-25의 커밋 {esc(targets.sources['commit'][:8])}에서 읽었습니다. 그때 저장소 이름은 playideas/python-book이었습니다. 링크는 main 브랜치(branch)의 같은 파일로 갑니다. 원고의 글은 CC BY-NC-SA 4.0, 코드는 MIT 라이선스입니다.</li>"
               "<li>자습서와 교안: 이 사이트의 장별 자습 페이지, 수학 기초 페이지, 교안 슬라이드 보기입니다. 교안은 강사의 수업 자료이고, 이 사이트에는 학습자의 공부용 사본으로 들어 있습니다.</li>"
               '<li>파이썬 문서: 몇몇 문항은 Python 3.14 공식 문서(<a href="https://docs.python.org/3.14/" target="_blank" rel="noopener">docs.python.org/3.14</a>)의 절로 잇습니다.</li>'
               "<li>실행: 문항의 코드와 해 보기는 Python 3.14.10(NumPy 2.5, PyTorch 2.15, scikit-learn 1.9)에서 돌렸습니다.</li></ul>\n</section>")
    return document(title, toc, "\n".join(out) + "\n" + FOOTER)


def chapter_deck_refs(book: int, ch: int, targets: Targets) -> str:
    entry = next((s for s in targets.sources["site"] if s["vol"] == book and s["chapter"] == ch), None)
    if not entry or not entry.get("decks"):
        return ""
    refs = []
    for d in entry["decks"]:
        deck, (a, b) = d["id"], d["pages"]
        if deck not in targets.decks or deck in OTHER_EDITIONS:
            continue
        refs.append(f'<span class="lab-deck-ref" data-deck="{att(deck)}" data-deck-page="{int(a)}">'
                    f'{esc(targets.decks[deck]["short"])} {int(a)}쪽~{int(b)}쪽</span>')
    return "교안: " + ", ".join(refs) if refs else ""


# ------------------------------------------------------------------------------------------------ main
def load() -> tuple:
    data = json.loads((HERE / "data" / "questions.json").read_text(encoding="utf-8"))
    metas = {q["n"]: q for q in data["questions"]}
    parts = {p["id"]: p for p in data["parts"]}
    targets = Targets()
    questions: dict = {}
    for path in sorted(CONTENT.glob("*.md")):
        for q in parse_file(path, parts):
            if q["n"] in questions:
                PROBLEMS.add(path.name, q["line"], q["n"], f"question also in {questions[q['n']]['file']}")
            questions[q["n"]] = q
    missing = sorted(set(metas) - set(questions))
    if missing:
        PROBLEMS.add("content", None, None, f"no section for questions {missing}")
    total: dict = {}
    for n in sorted(questions):
        q = questions[n]
        if n not in metas:
            PROBLEMS.add(q["file"], q["line"], n, "no such question in questions.json")
            continue
        part = parts[metas[n]["part"]]
        if not part["range"][0] <= n <= part["range"][1]:
            PROBLEMS.add(q["file"], q["line"], n, "question outside its part")
        check_question(q, targets, total)
    return data, metas, parts, targets, questions, total


def main(argv: list) -> int:
    check_only = "--check" in argv
    data, metas, parts, targets, questions, total = load()
    if PROBLEMS.items:
        print("\n".join(PROBLEMS.items))
        print(f"build.py: {len(PROBLEMS.items)} format errors; nothing written")
        return 1
    pages = {}
    for key, fname, part_id, lo, hi, short, title in QUESTION_PAGES:
        pages[fname] = question_page(key, part_id, lo, hi, title, short, questions, metas, parts, targets)
    pages[PAGES[0][1]] = overview_page(questions, metas, parts, data, targets)
    if PROBLEMS.items:
        print("\n".join(PROBLEMS.items))
        print(f"build.py: {len(PROBLEMS.items)} format errors; nothing written")
        return 1
    links = ", ".join(f"{k} {v}" for k, v in sorted(total.items()))
    if check_only:
        print(f"OK (check only): {len(questions)} questions, links {links}")
        return 0
    OUT.mkdir(exist_ok=True)
    sizes = []
    for fname, text in pages.items():
        (OUT / fname).write_text(text, encoding="utf-8", newline="\n")
        sizes.append(f"{fname} {len(text.encode('utf-8')):,}")
    print("written: " + ", ".join(sizes))
    print(f"OK: {len(questions)} questions on {len(QUESTION_PAGES)} pages and the overview, links {links}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
