"""An adapted lesson as HTML (standard library only).

    lesson = Lesson.read(path)                     front matter and lines
    Renderer(lesson, links).section()              the whole lesson as one <section>
    Renderer(lesson, links).section(parts=["policy", "loss"], level=3)     some parts, the lesson's title as an <h3>

What a lesson file may hold. Every other line is a paragraph; a paragraph, an item or a row stands on one line.

    > **출처** ...                                 the credit line, once, before the text
    ### Title {#<lesson>-<part>}                   a part; #### for a heading inside a part
    - item    1. item                              lists, three blanks before a nested item
    | a | b |                                      a table; its second row is | --- | --- |
    \\[ ... \\]                                      a display formula on a line of its own
    ![what it shows](figures/<lesson>/x.svg "caption")
    <details><summary>심화: ...</summary>           a fold, down to </details> on a line of its own
    <details><summary>답 보기</summary>            the answer to the question before it: both become a question card.
                                                   A question starts at **확인 문제.**, **문제 1.** or is one paragraph
    > **오해** ... and > **사실** ...              a misreading and what is true, one box
    > **수업에서** ...                             what the class material has to say to it
    > **교재에서** ...                             what volume 2 of the textbook does with the same thing
    ```python | caption ... ```                    a few lines of code written here; also bash, json, xml and yaml. The caption may be
                                                   left out
    @code en/<folder>/<file>.py#<words> | caption  a verified code file, or the one statement in it that starts with
                                                   these words; #<words> .. <words> goes from one statement to another
    @output en/<folder>/outputs/<file>.txt | caption    what a run printed; #2-5 takes some of its lines
    @widget | caption                              the interactive figure of widgets/<lesson>/, once in a lesson
    **bold**, `code`, \\( ... \\), [text](address)  inside a line; links.py lists the addresses

A line that fits none of this stops the build with its number.

A part of our own (front matter `source: own`) starts with > **자료** ..., a line on what it is made from, in the place of
the credit line. `en` is robotics/en/ (the class code in English), `code` is code/ of this kit (scripts written for a part,
with what they printed). A widget is widget.html, widget.css and widget.js, and data.json where it needs data.
"""
import ast
import html
import json
import keyword
import re
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import unquote

import figures
import korean
from links import LinkError, Links

HERE = Path(__file__).resolve().parent
KEYS = {"id", "title", "title_en", "source", "minutes", "summary", "words", "terms"}
KEPT = re.compile(r"\\\(.*?\\\)|`[^`\n]+`")
LINK = re.compile(r"\[([^\[\]]+)\]\(([^()\s]*(?:\([^()\s]*\)[^()\s]*)*)\)")
ITEM = re.compile(r"( *)(-|\d+\.) (.+)")
FIGURE = re.compile(r'!\[(.*)\]\((figures/[\w./-]+\.svg) "(.*)"\)')
NUMBER = re.compile(r"[+−-]?\d[\d,]*(?:\.\d+)?%?")  # noqa: RUF001
QUESTION = re.compile(r"\*\*(?:확인 문제|문제 \d+)\.\*\* ")
BOXES = {"오해": "only", "사실": "only", "수업에서": "slide", "교재에서": "slide", "주의": "warn"}
FENCES = {"python": "Python", "bash": "터미널", "json": "JSON", "xml": "XML", "yaml": "YAML"}
CODE_ROOTS = {"en": HERE.parent / "robotics" / "en", "code": HERE / "code"}
DIRECTIVE = re.compile(r"@(?:(code|output) ((?:en|code)/[\w./-]+\.(?:py|txt))(?:#(.+?))?|(widget)) \| (.+)")
REWRITE = re.compile(r"# English rewrite of (\S+)\n")
TOKEN = re.compile(r"(#[^\n]*)|((?:\b[fFrRbB]{1,2})?(?:\"\"\"[\s\S]*?\"\"\"|\"(?:\\.|[^\"\\\n])*\"|'(?:\\.|[^'\\\n])*'))|(\b\d[\w.]*)|\b([A-Za-z_]\w*)\b")
KEYWORDS = frozenset(keyword.kwlist)


class LessonError(ValueError):
    pass


def front_matter(text: str, name: str, keys: set[str]) -> tuple[dict[str, str], list[str], int]:
    """(fields, lines after them, number of the first of these lines)."""
    lines = text.rstrip("\n").split("\n")
    if lines[0] != "---" or "---" not in lines[1:]:
        raise LessonError(f"{name}: no front matter between two lines ---")
    end = lines.index("---", 1)
    fields = {}
    for number, line in enumerate(lines[1:end], 2):
        key, colon, value = line.partition(": ")
        if not colon or key not in keys or key in fields:
            raise LessonError(f"{name} line {number}: not one of the fields {', '.join(sorted(keys))}: {line[:50]}")
        fields[key] = value.strip()
    return fields, lines[end + 1:], end + 2


def without_code(lines: list[str]) -> list[str]:
    """The lines with what stands between two fences left empty: code is no text, its caption is. The numbering stays."""
    out, inside = [], False
    for line in lines:
        fence = line.strip().startswith("```")
        caption = line.strip().partition(" | ")[2] if fence else ""
        out.append(f"@ | {caption}" if caption else "" if inside or fence else line)
        inside ^= fence
    return out


def statements(source: str, words: str) -> str:
    """The one statement of a Python source that starts with `words`, or with "a .. b" everything from the statement a
    to the statement b, without the common indentation. LessonError when the words fit no statement or several."""
    lines = source.split("\n")
    spans = {}
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.stmt):
            first = min([node.lineno, *(d.lineno for d in getattr(node, "decorator_list", []))])
            spans.setdefault((first, node.end_lineno), lines[first - 1].strip())
    ends = []
    for part in words.split(" .. "):
        found = [span for span, text in spans.items() if text.startswith(part)]
        if len({first for first, _ in found}) != 1:
            raise LessonError(f"{len(found)} statements start with {part!r}")
        ends.append(max(found))
    body = lines[ends[0][0] - 1:ends[-1][1]]
    if not body:
        raise LessonError(f"{words!r}: the second statement stands before the first")
    margin = min(len(line) - len(line.lstrip()) for line in body if line.strip())
    return "\n".join(line[margin:] for line in body)


def highlight(source: str) -> str:
    """Python source as HTML with spans for comments, strings, numbers and keywords."""
    out, last = [], 0
    for m in TOKEN.finditer(source):
        text = html.escape(m.group(0), quote=False)
        kind = "c" if m.group(1) else "s" if m.group(2) else "n" if m.group(3) else "k" if m.group(4) in KEYWORDS else ""
        out += [html.escape(source[last:m.start()], quote=False), f'<span class="tok-{kind}">{text}</span>' if kind else text]
        last = m.end()
    return "".join(out) + html.escape(source[last:], quote=False)


def script_strings(script: str) -> list[str]:
    """The Korean strings of a widget's script: what it writes on the page."""
    script = re.sub(r"/\*[\s\S]*?\*/|(?<![:\"'])//[^\n]*", "", script)
    found = (next(g for g in m.groups() if g is not None) for m in re.finditer(r"'((?:\\.|[^'\\\n])*)'|\"((?:\\.|[^\"\\\n])*)\"|`((?:\\.|[^`\\])*)`", script))
    return [re.sub(r"\$\{[^}]*\}", " 0 ", s) for s in found if re.search("[가-힣]", s)]


@dataclass
class Lesson:
    name: str                            # file name, for messages
    meta: dict[str, str]
    lines: list[str]
    first: int                           # number of lines[0] in the file

    @classmethod
    def read(cls, path: Path) -> "Lesson":
        meta, lines, first = front_matter(path.read_text(encoding="utf-8"), path.name, KEYS)
        missing = {"id", "title", "title_en", "source", "minutes", "summary"} - set(meta)
        if missing or meta["id"] != path.stem:
            raise LessonError(f"{path.name}: front matter without {', '.join(sorted(missing)) or 'the id of the file name'}")
        return cls(path.name, meta, lines, first)

    @property
    def id(self) -> str:
        return self.meta["id"]

    @property
    def own(self) -> bool:
        """A part written for our pages, not adapted from a lesson of the roadmap."""
        return self.meta["source"] == "own"

    @property
    def text(self) -> list[str]:
        """The lines that hold text, with the numbering of the file."""
        return without_code(self.lines)

    @property
    def allowed(self) -> set[str]:
        """Lower-case English words this lesson may write without a row in terms.tsv."""
        return {w.strip() for w in self.meta.get("words", "").split(",") if w.strip()}

    @property
    def changes(self) -> dict[str, str]:
        """Terms this lesson uses with another word than terms.tsv."""
        return dict(t.strip().split("=", 1) for t in self.meta.get("terms", "").split(";") if t.strip())


@dataclass
class Block:
    kind: str
    line: int
    text: str = ""
    more: str = ""
    rows: list = field(default_factory=list)      # table rows, list items, box lines, blocks of a fold


class Renderer:
    def __init__(self, lesson: Lesson, links: Links):
        self.lesson, self.links = lesson, links
        self.figures: list[tuple[str, str, str]] = []          # (file, alternative text, caption) in reading order
        self.questions = 0
        self.widgets: list[str] = []                           # the lesson, when its interactive figure stands in the text

    def stop(self, line: int, what: str) -> LessonError:
        return LessonError(f"{self.lesson.name} line {line}: {what}")

    # ---------------------------------------------------------------- lines to blocks
    def parse(self, lines: list[str], first: int) -> list[Block]:
        blocks, i = [], 0
        while i < len(lines):
            s, n = lines[i].strip(), first + i
            if not s:
                i += 1
            elif s.startswith("#"):
                m = re.fullmatch(r"(#{3,4}) (.+?) \{#([a-z0-9-]+)\}", s)
                if not m or not m.group(3).startswith(self.lesson.id + "-"):
                    raise self.stop(n, f"a heading is written ### Title {{#{self.lesson.id}-<part>}}: {s[:50]}")
                blocks.append(Block("heading", n, m.group(2), m.group(3), [len(m.group(1))]))
                i += 1
            elif s.startswith("<details"):
                m = re.fullmatch(r"<details><summary>(.+)</summary>", s)
                if not m:
                    raise self.stop(n, "a fold starts with <details><summary>...</summary> on one line")
                depth, j = 1, i + 1
                while j < len(lines) and depth:
                    depth += lines[j].strip().startswith("<details") - (lines[j].strip() == "</details>")
                    j += 1
                if depth:
                    raise self.stop(n, "the fold has no </details>")
                blocks.append(Block("fold", n, m.group(1), rows=self.parse(lines[i + 1:j - 1], n + 1)))
                i = j
            elif s.startswith("|"):
                j = i
                while j < len(lines) and lines[j].strip().startswith("|"):
                    j += 1
                blocks.append(Block("table", n, rows=[self.cells(line, first + i + k) for k, line in enumerate(lines[i:j])]))
                i = j
            elif s.startswith("> "):
                j = i
                while j < len(lines) and lines[j].startswith("> "):
                    j += 1
                blocks.append(Block("box", n, rows=[line[2:].strip() for line in lines[i:j]]))
                i = j
            elif ITEM.fullmatch(lines[i]):
                j, items = i, []
                while j < len(lines) and (m := ITEM.fullmatch(lines[j])):
                    if len(m.group(1)) not in (0, 3, 6):
                        raise self.stop(first + j, "a nested item stands three blanks further in")
                    items.append((len(m.group(1)) // 3, 0 if m.group(2) == "-" else int(m.group(2)[:-1]), m.group(3), first + j))   # the number, 0 for a dash
                    j += 1
                blocks.append(Block("list", n, rows=items))
                i = j
            elif s.startswith("\\["):
                if not s.endswith("\\]"):
                    raise self.stop(n, "a display formula stands on one line, from \\[ to \\]")
                blocks.append(Block("math", n, s))
                i += 1
            elif s.startswith("!["):
                m = FIGURE.fullmatch(s)
                if not m:
                    raise self.stop(n, 'a figure is written ![what it shows](figures/<lesson>/<file>.svg "caption")')
                blocks.append(Block("figure", n, m.group(2), rows=[m.group(1).strip(), m.group(3).strip()]))
                i += 1
            elif s.startswith("```"):
                j = next((k for k in range(i + 1, len(lines)) if lines[k].strip() == "```"), None)
                language, _, caption = s[3:].partition(" | ")
                if language not in FENCES or j is None:
                    raise self.stop(n, f"code stands between ```{'|'.join(FENCES)} and ```")
                blocks.append(Block("fence", n, language, caption, rows=lines[i + 1:j]))
                i = j + 1
            elif s.startswith("@"):
                m = DIRECTIVE.fullmatch(s)
                if not m:
                    raise self.stop(n, "a line for code is written @code en/<folder>/<file>.py#<words> | caption, @output <file>.txt | caption or @widget | caption")
                blocks.append(Block(m.group(1) or m.group(4), n, m.group(2) or "", m.group(3) or "", [m.group(5)]))
                i += 1
            elif s.startswith(("<", "---", "$$")):
                raise self.stop(n, f"this line has no place in a lesson: {s[:50]}")
            else:
                blocks.append(Block("p", n, s))
                i += 1
        return blocks

    def cells(self, line: str, number: int) -> list[str]:
        kept: list[str] = []

        def keep(m: re.Match) -> str:
            kept.append("|" if m.group(0) == "\\|" else m.group(0))           # \\| is a bar inside a cell
            return f"\x00{len(kept) - 1}\x00"
        masked = re.sub(KEPT.pattern + r"|\\\|", keep, line.strip())
        if not masked.endswith("|"):
            raise self.stop(number, "a table row ends with |")
        return [re.sub("\x00(\\d+)\x00", lambda m: kept[int(m.group(1))], c.strip()) for c in masked[1:-1].split("|")]

    # ---------------------------------------------------------------- inside a line
    def inline(self, text: str, line: int) -> str:
        kept: list[str] = []

        def keep(m: re.Match) -> str:
            s = m.group(0)
            kept.append(html.escape(s, quote=False) if s.startswith("\\(") else f"<code>{html.escape(s[1:-1], quote=False)}</code>")
            return f"\x00{len(kept) - 1}\x00"
        out = html.escape(KEPT.sub(keep, text), quote=False)

        def link(m: re.Match) -> str:
            try:
                return self.links.anchor(html.unescape(m.group(2)), m.group(1))
            except LinkError as error:
                raise self.stop(line, str(error)) from error
        out = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", LINK.sub(link, out))
        if "**" in out or "](" in out or "`" in out or re.search(r"\\[()\[\]]", out):
            raise self.stop(line, f"markup without its other half: {text[:60]}")

        def together(m: re.Match) -> str:
            """A short formula stays on one line with what is written right against it: 5.2cm입니다, (y > 0.3)에서는."""
            formula = kept[int(m.group(2))]
            whole = m.group(1) + formula + m.group(3)
            return f'<span class="nw">{whole}</span>' if whole != formula and formula.startswith("\\(") and len(formula) <= 45 else whole
        out = re.sub("([(\"']?)\x00(\\d+)\x00([^\\s<\x00]{0,12})", together, out)
        return re.sub(r"(<[^>]*>)|(?<![A-Za-z0-9-])([A-Z]{2,}-\d+)(?![A-Za-z0-9-])", lambda m: m.group(1) or f'<span class="nw">{m.group(2)}</span>', out)

    # ---------------------------------------------------------------- blocks to HTML
    def html(self, blocks: list[Block], shift: int = 0) -> str:
        """The blocks in order. `shift` lowers the headings: 1 makes a part an <h4>."""
        out: list[str] = []
        i = 0
        while i < len(blocks):
            b = blocks[i]
            answer = next((j for j in range(i + 1, min(i + 6, len(blocks))) if blocks[j].kind == "fold"), None)
            if b.kind == "p" and answer and blocks[answer].text == "답 보기" and (answer == i + 1 or QUESTION.match(b.text)):
                out.append(self.question(blocks[i:answer], blocks[answer], shift))
                i = answer + 1
                continue
            out.append(self.block(b, shift))
            i += 1
        return "\n".join(out)

    def block(self, b: Block, shift: int) -> str:
        if b.kind == "p":
            if QUESTION.match(b.text):
                raise self.stop(b.line, "a question without <details><summary>답 보기</summary> after it")
            return f"<p>{self.inline(b.text, b.line)}</p>"
        if b.kind == "heading":
            tag = f"h{b.rows[0] + shift}"
            return f'<{tag} id="{b.more}">{self.inline(b.text, b.line)}</{tag}>'
        if b.kind == "math":
            return f'<div class="math">{html.escape(b.text, quote=False)}</div>'
        if b.kind == "table":
            return self.table(b)
        if b.kind == "list":
            return self.items(b)
        if b.kind == "figure":
            return self.figure(b)
        if b.kind == "box":
            return self.box(b)
        if b.kind == "fence":
            caption = self.inline(b.more, b.line) if b.more else FENCES[b.text]
            return self.snippet("\n".join(b.rows).strip("\n"), b.text, f"<span>{caption}</span>", b.line)
        if b.kind in ("code", "output"):
            return self.code(b)
        if b.kind == "widget":
            return self.widget(b)
        if b.text == "답 보기":
            raise self.stop(b.line, "an answer without a question right before it")
        return f'<details class="fold"><summary>{self.inline(b.text, b.line)}</summary><div class="inner">\n{self.html(b.rows, shift)}\n</div></details>'

    def table(self, b: Block) -> str:
        head, rule, *body = [*b.rows, [], []]
        body = body[:-2]
        if len({len(r) for r in b.rows}) != 1 or not all(re.fullmatch(r":?-{3,}:?", c) for c in rule) or not body:
            raise self.stop(b.line, "a table has a head, a row | --- | and rows with as many cells")
        numeric = [n > 0 and any(NUMBER.fullmatch(r[n]) for r in body) and all(NUMBER.fullmatch(r[n]) or r[n] in ("", "…") for r in body) for n in range(len(head))]

        def cell(tag: str, text: str, n: int, line: int) -> str:
            marks = (' class="n"' if numeric[n] else "") + (' scope="col"' if tag == "th" else "")
            return f"<{tag}{marks}>{self.inline(text, line)}</{tag}>"
        rows = "\n".join("<tr>" + "".join(cell("td", c, n, b.line + 2 + k) for n, c in enumerate(r)) + "</tr>" for k, r in enumerate(body))
        return ('<div class="tbl"><table>\n<thead><tr>' + "".join(cell("th", c, n, b.line) for n, c in enumerate(head))
                + f"</tr></thead>\n<tbody>\n{rows}\n</tbody></table></div>")

    def items(self, b: Block) -> str:
        return self._items(b.rows, 0, 0)[0]

    def _items(self, items: list, i: int, level: int) -> tuple[str, int]:
        tag = "ol" if items[i][1] else "ul"
        out = [f'<{tag} start="{items[i][1]}">' if items[i][1] > 1 else f"<{tag}>"]
        while i < len(items) and items[i][0] >= level:
            depth, _, text, line = items[i]
            if depth > level:
                nested, i = self._items(items, i, depth)
                out[-1] = out[-1].removesuffix("</li>") + "\n" + nested + "</li>"
                continue
            out.append(f"<li>{self.inline(text, line)}</li>")
            i += 1
        return "\n".join(out) + f"\n</{tag}>", i

    def figure(self, b: Block) -> str:
        alt, caption = b.rows
        path = HERE / b.text
        if not path.is_file():
            raise self.stop(b.line, f"no file {b.text}")
        if len(alt) < 20 or not re.search("[가-힣]", alt):
            raise self.stop(b.line, f"{b.text}: the alternative text has to say what the figure shows")
        if not caption:
            raise self.stop(b.line, f"{b.text}: no caption")
        svg = path.read_text(encoding="utf-8")
        found = figures.problems(svg)
        if found:
            raise self.stop(b.line, f"{b.text}: " + "; ".join(found))
        self.figures.append((b.text, alt, caption))
        width = re.search(r'<svg[^>]* width="([\d.]+)"', svg).group(1)
        return (f'<figure class="lf" id="{self.lesson.id}-fig-{path.stem}" style="--w:{width}px"><div class="lf-scroll">{figures.inline(svg, alt)}</div>\n'
                f"<figcaption>{self.inline(caption, b.line)}</figcaption></figure>")

    # ---------------------------------------------------------------- code, what it printed, the interactive figure
    def snippet(self, source: str, language: str, label: str, line: int) -> str:
        if re.search("[가-힣]", source):
            raise self.stop(line, "code and its output are written in English")
        if not source.strip():
            raise self.stop(line, "no code in this block")
        kind = 'class="out"' if language == "output" else f'data-lang="{language}"'
        if language == "python":
            source = re.sub(r"\n{3,}", "\n\n", source)                 # one empty line between two functions is enough here
        body = highlight(source) if language == "python" else html.escape(source, quote=False)
        return f'<div class="snip"><div class="snip-label">{label}</div><pre {kind} tabindex="0"><code>{body}</code></pre></div>'

    def code(self, b: Block) -> str:
        root, _, rest = b.text.partition("/")
        path = CODE_ROOTS[root] / rest
        if not path.is_file() or ".." in rest:
            raise self.stop(b.line, f"no file {b.text}")
        if path.suffix != (".py" if b.kind == "code" else ".txt"):
            raise self.stop(b.line, f"{b.text}: code is a .py file, an output a .txt file")
        text = path.read_text(encoding="utf-8")
        caption = f"<span>{self.inline(b.rows[0], b.line)}</span>"
        if b.kind == "output":
            lines = text.rstrip("\n").split("\n")
            m = re.fullmatch(r"(\d+)-(\d+)", b.more or f"1-{len(lines)}")
            if not m or not 1 <= int(m.group(1)) <= int(m.group(2)) <= len(lines):
                raise self.stop(b.line, f"{b.text} has the lines 1-{len(lines)}, not {b.more}")
            return self.snippet("\n".join(lines[int(m.group(1)) - 1:int(m.group(2))]), "output", caption, b.line)
        first = REWRITE.match(text)
        if root == "en" and not first:
            raise self.stop(b.line, f"{b.text}: the first line has to be # English rewrite of <source>")
        origin = ""
        if first:
            text = text[first.end():]
            if first.group(1).startswith("https://"):
                name = html.escape(unquote(first.group(1).rsplit("/", 1)[1]))
                origin = f'<a href="{html.escape(first.group(1))}" target="_blank" rel="noopener">수업의 원본 {name}</a>'
        try:
            source = statements(text, b.more) if b.more else text.strip("\n")
        except LessonError as error:
            raise self.stop(b.line, f"{b.text}: {error}") from error
        return self.snippet(source, "python", f'<span class="fname">{html.escape(path.name)}</span>{caption}{origin}', b.line)

    def widget(self, b: Block) -> str:
        folder = HERE / "widgets" / self.lesson.id
        parts = {name: folder / f"widget.{name}" for name in ("html", "css", "js")}
        missing = [p.name for p in parts.values() if not p.is_file()]
        if missing or self.widgets:
            raise self.stop(b.line, f"widgets/{self.lesson.id}/ lacks {', '.join(missing)}" if missing else "a lesson has one interactive figure")
        self.widgets.append(self.lesson.id)
        body, script = parts["html"].read_text(encoding="utf-8").strip(), parts["js"].read_text(encoding="utf-8").strip()
        if re.search(r"</script|<script|<style|\son[a-z]+=", body + script, re.IGNORECASE):
            raise self.stop(b.line, f"widgets/{self.lesson.id}: the script stands in widget.js, the style in widget.css")
        data = ""
        if (folder / "data.json").is_file():
            packed = json.dumps(json.loads((folder / "data.json").read_text(encoding="utf-8")), ensure_ascii=False, separators=(",", ":"))
            data = f'<script type="application/json" id="{self.lesson.id}-data">{packed.replace("<", chr(92) + "u003c")}</script>\n'
        return (f'<figure class="wg" id="{self.lesson.id}-widget">\n{body}\n<figcaption>{self.inline(b.rows[0], b.line)}</figcaption></figure>\n'
                f"{data}<script>\n{script}\n</script>")

    def box(self, b: Block) -> str:
        parts, kind = [], None
        for k, text in enumerate(b.rows):
            m = re.fullmatch(r"\*\*([가-힣]+)\*\* (.+)", text)
            if not m or m.group(1) not in BOXES:
                raise self.stop(b.line + k, f"a box starts with one of {', '.join(BOXES)}: {text[:40]}")
            kind = kind or BOXES[m.group(1)]
            parts.append(f"<p><strong>{m.group(1)}</strong> {self.inline(m.group(2), b.line + k)}</p>")
        return f'<div class="box {kind}">' + "\n".join(parts) + "</div>"

    def question(self, asked: list[Block], answer: Block, shift: int) -> str:
        """확인 문제, 핵심 질문 (the question opens the answer) or 문제 N with choices (the question, then the fold)."""
        self.questions += 1
        inner = f'<div class="ans">\n{self.html(answer.rows, shift)}\n</div>'
        if len(asked) == 1:
            return f'<details class="quiz"><summary>{self.inline(asked[0].text, asked[0].line)}</summary>{inner}</details>'
        parts = []
        for b in asked:
            choices = [re.fullmatch(r"([가-하])\. (.+)", text) for _, _, text, _ in b.rows] if b.kind == "list" else [None]
            if all(choices):
                parts.append('<ol class="choices">\n' + "\n".join(
                    f'<li><span class="k">{m.group(1)}</span><span>{self.inline(m.group(2), row[3])}</span></li>' for m, row in zip(choices, b.rows, strict=True)) + "\n</ol>")
            elif b.kind == "p":
                parts.append(f"<p>{self.inline(b.text, b.line)}</p>")
            else:
                parts.append(self.block(b, shift))
        return '<div class="quiz card">' + "\n".join(parts) + f"\n<details><summary>답 보기</summary>{inner}</details></div>"

    # ---------------------------------------------------------------- the section
    def section(self, parts: list[str] | None = None, level: int = 2, number: str = "") -> str:
        """The lesson as one <section>. `parts` picks parts by the end of their id; the text before the first part is
        "intro". `level` is the level of the lesson's title, `number` stands before it."""
        blocks = self.parse(self.lesson.lines, self.lesson.first)
        opening = "**자료** " if self.lesson.own else "**출처** "
        if not blocks or blocks[0].kind != "box" or not blocks[0].rows[0].startswith(opening) or len(blocks[0].rows) != 1:
            raise self.stop(self.lesson.first, f"a lesson starts with its credit line, > {opening}...")
        credit = f'<p class="credit">{self.inline(blocks[0].rows[0], blocks[0].line)}</p>'
        groups: dict[str, list[Block]] = {"intro": []}
        for b in blocks[1:]:
            if b.kind == "heading" and b.rows[0] == 3:
                groups[b.more.removeprefix(self.lesson.id + "-")] = []
            groups[next(reversed(groups))].append(b)
        unknown = set(parts or []) - set(groups)
        if unknown:
            raise LessonError(f"{self.lesson.name} has no part {', '.join(sorted(unknown))}; it has {', '.join(groups)}")
        body = self.html([b for name, group in groups.items() if parts is None or name in parts for b in group], level - 2)
        meta = self.lesson.meta
        num = f'<span class="num">{html.escape(number)}</span>' if number else ""
        head = (f'<h{level} id="{self.lesson.id}" data-short="{html.escape(meta["title"])}">{num}{html.escape(meta["title"])}'
                f'<span class="en">{html.escape(meta["title_en"])}</span></h{level}>')
        lede = f'<p class="lede">{self.inline(meta["summary"], 1)}</p>'
        rest = ""
        if parts is not None:
            left = [g[0].text for name, g in groups.items() if g and g[0].kind == "heading" and name not in parts]
            if left:
                rest = f'\n<p class="where">{"이 절" if self.lesson.own else "원래 강의"}에는 이 밖에 {html.escape(korean.attach(", ".join(left), "이"))} 더 있습니다.</p>'
        return f'<section class="chapter rm{" own" if self.lesson.own else ""}">\n{head}\n{credit}\n{lede}\n{body}{rest}\n</section>'
