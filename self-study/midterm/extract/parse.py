"""Turn the PDFium dumps of the two midterm PDFs into M/data/questions.json (standard library only).

    python -I -X utf8 parse.py <raw dir> <out questions.json> [--joins-out <tsv>] [--dump <json>]

<raw dir> holds raw_questions.json and raw_answers.json from extract.py. REPORT.md explains the rules:
- Lines: characters with the same baseline in one column (the page splits at x = 297.8). A part header runs
  across both columns, so the columns above it are read before it and those below after it.
- Blanks inside a line come from the gaps between characters (the PDF has no blank glyphs). In code (Menlo,
  11.2 pt in code boxes, 11.73 pt in code-style options) a gap is a whole number of character cells. The
  indentation of a code line is (x of its first character - left edge of the box text) / cell.
- A code line in column 0 may be the rest of the line before it, wrapped by the code box (white-space
  pre-wrap). wrap_kind() decides with the geometry and with Python's syntax; SOFT_WRAPS overrides.
- The PDF keeps no blank at the end of a line, so a join of two prose lines is decided in this order:
  1. tag: inside the chapter tag "(n권 m장)" a blank follows only 권;
  2. rule: the browser breaks a line without a blank only between two Hangul syllables (measured on this
     PDF, see REPORT.md), so a join where neither side is Hangul has a blank;
  3. fit: when the first unit of the new line would have fitted on the line before without a blank, the
     break cannot have been made without one, so the join has a blank;
  4. corpus: the two words appear on one line elsewhere in either PDF in one form only;
  5. joins.tsv: the remaining joins, decided by Korean spacing rules (grammar) or left unsure.
"""

import ast
import json
import re
import sys
from collections import defaultdict
from datetime import datetime
from itertools import pairwise
from pathlib import Path

HERE = Path(__file__).resolve().parent
COL_SPLIT = 297.8
CIRCLED = "①②③④"
ROMAN = {"Ⅰ": "I", "Ⅱ": "II", "Ⅲ": "III", "Ⅳ": "IV"}  # noqa: RUF001
CELL = {"code": 5.06, "ocode": 5.3}
LENIENT = False  # --lenient: go on past undecided joins (to list them all)
BREAK_AFTER = set(
    "/-|?!"
)  # the browser may break after these without a blank (UAX 14: SY, HY, BA, EX)
SLACK = 2.5  # room the padding of an inline code box can take at the end of a unit
CODE_PAD = {
    0: 7.83,
    1: 7.92,
}  # left and right padding of the code boxes, left and right column

# Soft wraps in code blocks that wrap_kind() leaves open: (question, printed line index) -> (joiner, reason).
SOFT_WRAPS = {
    (12, 6): (
        "",
        "a string is open; the options print 문자2, so the f-string has no blank there",
    ),
    (24, 3): (
        " ",
        "a bracket is open; the same line writes a - b and a ^ b with blanks around the operator",
    ),
    (45, 2): (
        "",
        "a string is open; the name 영희 is one word (the options print 영희)",
    ),
    (59, 3): (
        "",
        "a string is open; a URL has no blank, and option ② prints /posts?id=3",
    ),
}


def is_hangul(ch):
    return "가" <= ch <= "힣"


class Ch:
    __slots__ = ("c", "r", "size", "x", "y")

    def __init__(self, row):
        self.c, self.x, self.y, self.r, self.size = (
            row[0],
            row[2],
            row[3],
            row[5],
            row[9],
        )

    @property
    def cls(self):
        if abs(self.size - 11.2) < 0.05:
            return "code"
        if abs(self.size - 11.73) < 0.05:
            return "ocode"
        return "prose"


def gap_blanks(a, b):
    gap = b.x - a.r
    ca, cb = a.cls, b.cls
    if ca == cb and ca in CELL:
        return max(0, round(gap / CELL[ca]))
    if ca in CELL or cb in CELL:
        return 1 if gap > 3.0 else 0
    return 1 if gap > 1.2 else 0


class Line:
    def __init__(self, page, col, chars):
        self.page, self.col = page, col
        self.chars = sorted(chars, key=lambda c: c.x)
        self.y = max(c.y for c in self.chars)
        self.x0 = self.chars[0].x
        self.x1 = self.chars[-1].r
        parts = [self.chars[0].c]
        for a, b in pairwise(self.chars):
            parts.append(" " * gap_blanks(a, b) + b.c)
        self.text = "".join(parts)
        self.box = None  # ("code" | "obox" | "abox", (left, bottom, right, top))

    def __repr__(self):
        return f"<p{self.page} c{self.col} y{self.y:.1f} {self.box[0] if self.box else '-'} {self.text!r}>"


def classify_paths(paths):
    boxes = []
    for left, bottom, right, top, r, g, b, _a in paths:
        if (r, g, b) == (244, 244, 244):
            boxes.append(
                ("code" if right - left > 200 else "obox", (left, bottom, right, top))
            )
        elif (r, g, b) == (238, 245, 244):
            boxes.append(("abox", (left, bottom, right, top)))
    return boxes


def inside(ch, box, tol=0.5):
    left, bottom, right, top = box
    return left - tol <= ch.x <= right + tol and bottom - tol <= ch.y <= top + tol


def page_lines(page):
    # the page number "n / N" (9 pt at the foot of the page) runs across the column split: leave it out
    chars = [
        Ch(row)
        for row in page["chars"]
        if not row[1] and row[0] != " " and not (row[3] < 35 and row[9] == 12.0)
    ]
    boxes = classify_paths(page["paths"])
    lines = []
    for col in (0, 1):
        cs = sorted(
            (c for c in chars if (c.x < COL_SPLIT) == (col == 0)),
            key=lambda c: (-c.y, c.x),
        )
        group = []
        for c in cs:
            if group and abs(group[0].y - c.y) > 3.0:
                lines.append(Line(page["n"], col, group))
                group = []
            group.append(c)
        if group:
            lines.append(Line(page["n"], col, group))
    heads = [ln.y for ln in lines if re.match(r"[ⅠⅡⅢⅣ]\. ", ln.text)]

    def band(ln):
        return sum(1 for y in heads if y >= ln.y - 1)

    lines.sort(key=lambda ln: (band(ln), -1 if ln.y in heads else ln.col, -ln.y))
    for line in lines:
        body = line.chars[1:] if line.chars[0].c in CIRCLED else line.chars
        for kind in ("code", "obox", "abox"):
            hits = (
                [b for k, b in boxes if k == kind and inside(body[0], b)]
                if body
                else []
            )
            if hits:
                line.box = (kind, hits[0])
                break
    return lines


def stream(raw):
    return [ln for page in raw["pages"] for ln in page_lines(page)]


# ---------------------------------------------------------------- joins of prose lines


def first_unit_width(line):
    """Width of the start of a line up to its first break opportunity (a blank or two Hangul syllables)."""
    chars = line.chars
    end = chars[0]
    for a, b in pairwise(chars):
        if gap_blanks(a, b) or (is_hangul(a.c) and is_hangul(b.c)):
            break
        end = b
    return end.r - chars[0].x


class Corpus:
    """Counts of a string within the lines of both PDFs (never across a line end)."""

    def __init__(self, lines):
        self.texts = [ln.text for ln in lines]
        self.cache = {}

    def count(self, s):
        if s not in self.cache:
            self.cache[s] = sum(t.count(s) for t in self.texts)
        return self.cache[s]


class Joiner:
    def __init__(self, corpus, manual, edges):
        self.corpus, self.manual, self.edges = corpus, manual, edges
        self.records = []

    def join(self, prev, nxt, where):
        a_tok, b_tok = prev.text.split(" ")[-1], nxt.text.split(" ")[0]
        c, d = prev.chars[-1], nxt.chars[0]
        right = self.edges[(prev.col, where.split(":")[1][:3])]
        width = first_unit_width(nxt)
        blank = 0.195 * d.size
        key = f"{where}\t{a_tok}|{b_tok}"
        if key in self.manual:
            sep, evidence = self.manual[key]
        elif c.size < 11 and d.size < 11:
            sep, evidence = (" " if c.c == "권" else ""), "tag"
        elif not (is_hangul(c.c) or is_hangul(d.c)) and c.c not in BREAK_AFTER:
            sep, evidence = " ", "rule"
        elif prev.x1 + width <= right:
            if prev.x1 + blank + width <= right - SLACK:
                sep, evidence = None, "conflict"
            else:
                sep, evidence = " ", "fit"
        else:
            joined = self.corpus.count(a_tok + b_tok)
            spaced = self.corpus.count(a_tok + " " + b_tok)
            if joined and not spaced:
                sep, evidence = "", f"corpus:{joined}"
            elif spaced and not joined:
                sep, evidence = " ", f"corpus:{spaced}"
            else:
                sep, evidence = None, f"open:{joined}/{spaced}"
        self.records.append(
            [
                where,
                f"{a_tok}|{b_tok}",
                "?" if sep is None else repr(sep),
                evidence,
                f"p{prev.page}",
                f"{right - prev.x1:.2f}",
                f"{width:.2f}",
            ]
        )
        return sep, evidence


def load_manual(path):
    """joins.tsv: <question>:<field> TAB <a>|<b> TAB '' or ' ' TAB grammar|unsure TAB reason."""
    manual = {}
    if path.exists():
        for row in path.read_text(encoding="utf-8").splitlines():
            if not row.strip() or row.startswith("#"):
                continue
            where, pair, sep, kind = row.split("\t")[:4]
            manual[f"{where}\t{pair}"] = ({"''": "", "' '": " "}[sep], kind)
    return manual


def join_prose(lines, where, joiner, notes):
    text = lines[0].text
    for prev, nxt in pairwise(lines):
        sep, evidence = joiner.join(prev, nxt, where)
        pair = f"{prev.text.split(' ')[-1]}|{nxt.text.split(' ')[0]}"
        if sep is None:
            if not LENIENT:
                raise SystemExit(
                    f"parse.py: decide the join {where} {pair} ({evidence}) in joins.tsv"
                )
            sep = " "
        if evidence == "unsure":
            notes.append(
                f"{where.split(':')[1]}: line join {pair} unsure; joined with {sep!r}"
            )
        text += sep + nxt.text
    return text


# ---------------------------------------------------------------- segmentation

QSTART = re.compile(r"(\d{1,3})\. ?(.*)")
TAG = re.compile(r"\((\d)권 (\d+)장\)$")
PART = re.compile(r"([ⅠⅡⅢⅣ])\. (.+?) (\d권 \d+~\d+장(?: \(.+\))?) · (\d+)문항$")


def is_label(ln):
    """A question starts with its number in a label of fixed width: "8." at the column edge, the stem 20 pt on."""
    dot = next(i for i, c in enumerate(ln.chars) if c.c == ".")
    return (
        ln.x0 - (46.0 if ln.col == 0 else 309.0) < 4
        and ln.chars[dot + 1].x - ln.x0 > 15
    )


def segment(lines):
    """Split the stream into the lines before the first part, part headers and questions."""
    front, parts, questions = [], [], []
    expected, current = 1, None
    for ln in lines:
        m_part = PART.match(ln.text)
        if m_part and not ln.box:
            parts.append(
                {
                    "id": ROMAN[m_part.group(1)],
                    "title_pdf": m_part.group(2),
                    "scope_pdf": m_part.group(3),
                    "count_pdf": int(m_part.group(4)),
                    "heading_pdf": ln.text,
                    "page": ln.page,
                    "first": expected,
                }
            )
            current = None
            continue
        if not parts:
            front.append(ln)
            continue
        m = QSTART.match(ln.text)
        if m and not ln.box and int(m.group(1)) == expected and is_label(ln):
            current = {"n": expected, "lines": []}
            questions.append(current)
            expected += 1
        if current is None:
            raise SystemExit(f"parse.py: line outside a question: {ln}")
        current["lines"].append(ln)
    return front, parts, questions


def roles(q):
    """Give every line of a question a role: stem, code, opt<k> or ans."""
    out, state = [], "stem"
    for ln in q["lines"]:
        if ln.box and ln.box[0] == "abox":
            state = "ans"
        elif ln.box and ln.box[0] == "code":
            state = "code" if state in ("stem", "code") else state + "+code"
        elif ln.text[0] in CIRCLED and state != "ans":
            state = "opt" + str(CIRCLED.index(ln.text[0]) + 1)
        elif state == "code":
            state = "stem-after-code"
        out.append((state, ln))
    return out


def right_edges(questions):
    """The right edge of the text of each role and column: the widest line that role has anywhere."""
    edges = defaultdict(float)
    for q in questions:
        for role, ln in roles(q):
            key = (ln.col, role[:3])
            edges[key] = max(edges[key], ln.x1)
    return edges


# ---------------------------------------------------------------- code blocks


def scan_python(text):
    """Bracket depth and the open quote at the end of text (quotes, escapes and comments only)."""
    depth, quote, i = 0, None, 0
    while i < len(text):
        ch = text[i]
        if quote:
            if ch == "\\":
                i += 1
            elif text.startswith(quote, i):
                i += len(quote) - 1
                quote = None
        elif ch == "#":
            while i < len(text) and text[i] != "\n":
                i += 1
            continue
        elif ch in "'\"":
            quote = ch * 3 if text.startswith(ch * 3, i) else ch
            i += len(quote) - 1
        elif ch in "([{":
            depth += 1
        elif ch in ")]}":
            depth -= 1
        i += 1
    return depth, quote


OPERATOR_END = (
    "+",
    "-",
    "*",
    "/",
    "%",
    "=",
    ",",
    "|",
    "&",
    "^",
    "<",
    ">",
    "\\",
    ".",
    " and",
    " or",
    " in",
    " not",
    " lambda",
    " if",
    " else",
    " for",
)
OPERATOR_START = (
    ")",
    "]",
    "}",
    "+",
    "-",
    "*",
    "/",
    "%",
    "=",
    ",",
    "|",
    "&",
    "^",
    "<",
    ">",
    ".",
    "and ",
    "or ",
    "in ",
    "if ",
    "else ",
    "for ",
)


def wrap_kind(logical, prev, ln, right):
    """Is ln (in column 0) the rest of the line before it, wrapped by the code box? -> (joiner or None, why)."""
    width = first_unit_width(ln)
    space_wrap = prev.x1 + CELL["code"] + width > right + 0.3
    # without a blank the browser can break next to Hangul and after | ? ! / - } (UAX 14 classes BA, EX, SY, HY, CL)
    c, d = prev.chars[-1].c, ln.chars[0].c
    cjk_wrap = (
        is_hangul(c) or is_hangul(d) or c in "|?!/-}"
    ) and prev.x1 + width > right + 0.3
    if not space_wrap and not cjk_wrap:
        return None, "its first word would have fitted on the line before: a new line"
    depth, quote = scan_python(logical)
    tail = logical.rstrip()
    if depth > 0:
        why = "a bracket is open"
    elif quote:
        why = "a string is open"
    elif tail.endswith(":"):
        why = "the line before ends a block header, which needs an indented line"
    elif tail.endswith(OPERATOR_END) or ln.text.startswith(OPERATOR_START):
        why = "an operator stands at the break"
    else:
        return None, "the line before is a complete statement: a new line"
    if space_wrap and cjk_wrap:
        return "?", why
    return (
        (" ", why + "; the break is at a blank")
        if space_wrap
        else ("", why + "; the break is between two characters")
    )


def code_text(q_n, lines, wraps_log, notes):
    box = lines[0].box[1]
    left, right = box[0] + CODE_PAD[lines[0].col], box[2] - CODE_PAD[lines[0].col]
    out, prev, maybe = [], None, []
    for k, ln in enumerate(lines):
        indent = (ln.x0 - left) / CELL["code"]
        if abs(indent - round(indent)) > 0.2:
            raise SystemExit(
                f"parse.py: q{q_n} code indent {indent:.2f} not whole: {ln}"
            )
        indent = round(indent)
        if k and indent == 0:
            sep, why = wrap_kind(out[-1], prev, ln, right)
            if (q_n, k) in SOFT_WRAPS:
                sep, why = SOFT_WRAPS[(q_n, k)]
            wraps_log.append(
                [
                    q_n,
                    k,
                    prev.text,
                    ln.text,
                    f"{right - prev.x1:.2f}",
                    f"{first_unit_width(ln):.2f}",
                    "new line" if sep is None else repr(sep),
                    why,
                ]
            )
            if sep == "?" and not LENIENT:
                raise SystemExit(
                    f"parse.py: q{q_n} code line {k}: decide the soft wrap in SOFT_WRAPS ({why})"
                )
            if sep is not None:
                notes.append(
                    f"code: printed line {k + 1} is the rest of printed line {k} (the code box wrapped it; "
                    f"{why}); joined with {sep!r}"
                )
                out[-1] += sep + ln.text
                prev = ln
                continue
            if why.startswith("the line before is a complete statement"):
                maybe.append((len(out), k))
        out.append(" " * indent + ln.text)
        prev = ln
    # A line in column 0 after a complete statement is a new line, unless the code then does not compile while
    # joining it to the line before makes it compile (question 40: "def __repr__(self): return" + f"P(...)").
    if maybe and not compiles("\n".join(out)):
        for at, k in reversed(maybe):
            trial = [*out[: at - 1], out[at - 1] + " " + out[at], *out[at + 1 :]]
            if compiles("\n".join(trial)):
                notes.append(
                    f"code: printed line {k + 1} is the rest of printed line {k} (the code box wrapped it; as "
                    f"a line of its own the code does not compile, joined it does); joined with ' '"
                )
                wraps_log.append(
                    [q_n, k, "", "", "", "", "' '", "joined: only so the code compiles"]
                )
                out = trial
                break
    return "\n".join(out)


def compiles(source):
    try:
        compile(source, "<question>", "exec", flags=ast.PyCF_ALLOW_TOP_LEVEL_AWAIT)
    except SyntaxError:
        return False
    return True


# ---------------------------------------------------------------- options and questions


def option_text(n, k, lines, joiner, notes):
    first = lines[0]
    if first.text[0] != CIRCLED[k - 1]:
        raise SystemExit(f"parse.py: q{n} option {k} starts {first.text!r}")
    body = first.chars[1:]
    text = first.text[1:].lstrip(" ")
    if not (body and all(c.cls in CELL for c in body)):
        return join_prose(lines, f"{n}:opt{k}", joiner, notes)[1:].lstrip(" ")
    # Code-style output. A line in a pre box (obox) is a printed line of its own, with leading blanks from its
    # x. A line that starts back at the circled number is the inline code box wrapping: joined like prose.
    base, cell = body[0].x, CELL[body[0].cls]
    prev = first
    for ln in lines[1:]:
        if any(c.cls not in CELL for c in ln.chars):
            raise SystemExit(f"parse.py: q{n} option {k} odd line {ln}")
        if ln.box and ln.box[0] == "obox":
            lead = round((ln.x0 - base) / cell)
            if lead < 0:
                raise SystemExit(f"parse.py: q{n} option {k} line left of its box {ln}")
            text += "\n" + " " * lead + ln.text
        elif abs(ln.x0 - first.x0) < 1:
            part = join_prose([prev, ln], f"{n}:opt{k}", joiner, notes)
            sep = part[len(prev.text) : -len(ln.text)]
            notes.append(
                f"option {k}: the printed option wraps in its inline code box; joined with {sep!r}"
            )
            text += sep + ln.text
        else:
            raise SystemExit(f"parse.py: q{n} option {k} odd line {ln}")
        prev = ln
    return text


def build_question(q, joiner, wraps_log, tag):
    notes, groups, order = [], defaultdict(list), []
    for role, ln in roles(q):
        if role not in groups:
            order.append(role)
        groups[role].append(ln)
    expected = (
        ["stem"]
        + (["code"] if "code" in groups else [])
        + ["opt1", "opt2", "opt3", "opt4"]
    )
    if order != expected + (["ans"] if tag == "answers" else []):
        raise SystemExit(f"parse.py: {tag} q{q['n']} roles {order}")
    n = q["n"]
    stem = QSTART.match(join_prose(groups["stem"], f"{n}:stem", joiner, notes)).group(2)
    chapter = TAG.search(stem)
    if not chapter:
        raise SystemExit(f"parse.py: q{n} has no chapter tag: {stem!r}")
    out = {
        "n": n,
        "book": int(chapter.group(1)),
        "chapter": int(chapter.group(2)),
        "stem": stem[: chapter.start()].rstrip(),
        "tag_pdf": chapter.group(0),
        "code": code_text(n, groups["code"], wraps_log, notes)
        if "code" in groups
        else None,
        "options": [
            option_text(n, k, groups[f"opt{k}"], joiner, notes) for k in range(1, 5)
        ],
        "page": q["lines"][0].page,
        "notes": notes,
    }
    if tag == "answers":
        ans = join_prose(groups["ans"], f"{n}:ans", joiner, notes)
        m = re.fullmatch(r"정답 ([①②③④]) — (.*)", ans, re.DOTALL)
        if not m:
            raise SystemExit(f"parse.py: q{n} answer line {ans[:40]!r}")
        out["answer"] = CIRCLED.index(m.group(1)) + 1
        out["explanation"] = m.group(2)
    return out


def table_rows(raw):
    """The answer table on the first pages of the answer PDF runs across both columns: read its rows whole."""
    rows = []
    for page in raw["pages"][:3]:
        chars = sorted(
            (
                Ch(r)
                for r in page["chars"]
                if not r[1] and r[0] != " " and not (r[3] < 35 and r[9] == 12.0)
            ),
            key=lambda c: (-c.y, c.x),
        )
        group = []
        for c in [*chars, None]:
            if group and (c is None or abs(group[0].y - c.y) > 3.0):
                rows.append(Line(page["n"], 0, group))
                group = []
            if c is not None:
                group.append(c)
    return rows


def parse_table(lines):
    nums, answers = [], []
    for ln in lines:
        if PART.match(ln.text):
            break
        if ln.text.startswith("번호 "):
            nums += [int(t) for t in ln.text.split()[1:]]
        elif ln.text.startswith("정답 "):
            answers += [CIRCLED.index(t) + 1 for t in ln.text.split()[1:]]
    if nums != list(range(1, len(nums) + 1)) or len(nums) != len(answers):
        raise SystemExit(
            f"parse.py: answer table has {len(nums)} numbers and {len(answers)} answers"
        )
    return answers


def parse_pdf(lines, corpus, manual, tag):
    front, parts, qs = segment(lines)
    joiner = Joiner(corpus, manual, right_edges(qs))
    wraps_log = []
    questions = [build_question(q, joiner, wraps_log, tag) for q in qs]
    return {
        "front": front,
        "parts": parts,
        "questions": questions,
        "joins": joiner.records,
        "wraps": wraps_log,
    }


def parse_all(raw_dir):
    raws = {
        tag: json.loads((Path(raw_dir) / f"raw_{tag}.json").read_text(encoding="utf-8"))
        for tag in ("questions", "answers")
    }
    streams = {tag: stream(raw) for tag, raw in raws.items()}
    corpus = Corpus(streams["questions"] + streams["answers"])
    manual = load_manual(HERE / "joins.tsv")
    return raws, {
        tag: parse_pdf(lines, corpus, manual, tag) for tag, lines in streams.items()
    }


# ---------------------------------------------------------------- questions.json

PARTS = [
    {
        "id": "I",
        "title": "파이썬 실행 결과 예측",
        "range": [1, 60],
        "scope": "1권 1~20장",
    },
    {"id": "II", "title": "파이썬 개념", "range": [61, 120], "scope": "1권 1~20장"},
    {
        "id": "III",
        "title": "인공지능(딥러닝)",
        "range": [121, 180],
        "scope": "2권 1~21장",
    },
    {"id": "IV", "title": "로봇", "range": [181, 300], "scope": "3권 1~12장"},
]
FIELDS = ("stem", "code", "options")

# What a read of all 300 questions (and runs of the 60 code blocks) found in the
# exam itself. The text in questions.json stays as printed; these notes say where
# it is odd. REPORT.md has the evidence.
LINE_END_MINUS = (
    "a minus sign ends a printed line here; it is in the PDF (PDFium reads it, "
    "the page image shows it), while pdftotext drops it as a hyphen"
)
EXAM_NOTES = {
    11: [
        (
            "code: the real output is 'FB FB F B ' with a trailing blank (every "
            'print uses end=" "); option 4 prints it without the blank, as all '
            "four options do"
        )
    ],
    14: [
        (
            "explanation: writes option 1 as the literal text 'found 4\\nnone' "
            "(backslash n), while option 1 itself is printed on two lines"
        )
    ],
    101: [
        (
            "option 4: '같은 모듈을 import를 두 번 적는다' has two object "
            "particles (을, 를); printed as is"
        )
    ],
    204: [
        "explanation: "
        + LINE_END_MINUS
        + "; the printed formula is (0.25 - 0.16 - 0.09) / 0.24 = 0"
    ],
    245: [
        (
            "explanation: says option 2 ('95 40') reverses the hex digits "
            "character by character, but reversing '0954' gives '4590'; "
            "'95 40' is '0954' shifted left by one hex digit"
        )
    ],
    255: ["stem: " + LINE_END_MINUS + " (in both PDFs)"],
    294: [
        "explanation: " + LINE_END_MINUS,
        (
            "explanation: says option 1 (5.2) comes from taking the derivative "
            "term with a plus sign, '(4 + 1.2 + 2.5)', but that sum is 7.7; 5.2 "
            "is 4 + 1.2, the output without the derivative term"
        ),
    ],
}


def part_of(n):
    return next(p["id"] for p in PARTS if p["range"][0] <= n <= p["range"][1])


def assemble(raws, parsed, table, made):
    qa = {q["n"]: q for q in parsed["answers"]["questions"]}
    qq = {q["n"]: q for q in parsed["questions"]["questions"]}
    parts = []
    for spec in PARTS:
        printed = [p for p in parsed["answers"]["parts"] if p["id"] == spec["id"]]
        printed_q = [p for p in parsed["questions"]["parts"] if p["id"] == spec["id"]]
        if (
            len(printed) != 1
            or len(printed_q) != 1
            or printed[0]["heading_pdf"] != printed_q[0]["heading_pdf"]
        ):
            raise SystemExit(
                f"parse.py: part {spec['id']} heading differs or is missing"
            )
        head = printed[0]
        if (
            head["first"] != spec["range"][0]
            or head["count_pdf"] != spec["range"][1] - spec["range"][0] + 1
        ):
            raise SystemExit(
                f"parse.py: part {spec['id']} range differs from the heading"
            )
        parts.append(
            dict(
                spec,
                title_pdf=head["title_pdf"],
                scope_pdf=head["scope_pdf"],
                heading_pdf=head["heading_pdf"],
            )
        )
    questions, differences = [], []
    for n in sorted(qa):
        a, b = qa[n], qq[n]
        differences += [
            {"n": n, "field": f, "questions_pdf": b[f], "answers_pdf": a[f]}
            for f in (*FIELDS, "book", "chapter")
            if a[f] != b[f]
        ]
        notes = list(a["notes"])
        notes += [f"questions PDF: {x}" for x in b["notes"] if x not in a["notes"]]
        notes += EXAM_NOTES.get(n, [])
        questions.append(
            {
                "n": n,
                "part": part_of(n),
                "book": a["book"],
                "chapter": a["chapter"],
                "stem": a["stem"],
                "code": a["code"],
                "options": a["options"],
                "answer": a["answer"],
                "explanation": a["explanation"],
                "pages": {"questions": b["page"], "answers": a["page"]},
                "notes": notes,
            }
        )
    return {
        "source": {
            "questions_pdf": raws["questions"]["file"],
            "answers_pdf": raws["answers"]["file"],
            "sha256": {
                "questions_pdf": raws["questions"]["sha256"],
                "answers_pdf": raws["answers"]["sha256"],
            },
            "pages": {
                "questions_pdf": len(raws["questions"]["pages"]),
                "answers_pdf": len(raws["answers"]["pages"]),
            },
            "producer": raws["answers"]["meta"].get("Producer", ""),
            "tools": dict(raws["answers"]["tools"], python=sys.version.split()[0]),
            "made": made,
            "answer_table": {"pages": [1, 2, 3], "answers": table},
            "questions_pdf_differences": differences,
        },
        "parts": parts,
        "questions": questions,
    }


def main():
    args = sys.argv[1:]
    raw_dir, out_path = args[0], Path(args[1])
    global LENIENT
    LENIENT = "--lenient" in args
    raws, parsed = parse_all(raw_dir)
    if "--joins-out" in args:
        rows = [[tag, *r] for tag, p in parsed.items() for r in p["joins"]]
        rows += [
            [tag, "WRAP"] + [str(v) for v in r]
            for tag, p in parsed.items()
            for r in p["wraps"]
        ]
        Path(args[args.index("--joins-out") + 1]).write_text(
            "\n".join("\t".join(map(str, r)) for r in rows) + "\n", encoding="utf-8"
        )
    made = datetime.now().astimezone().strftime("%Y-%m-%d %H:%M %z")
    data = assemble(raws, parsed, parse_table(table_rows(raws["answers"])), made)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(
        json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8"
    )
    print(
        "wrote",
        out_path,
        len(data["questions"]),
        "questions;",
        len(data["source"]["questions_pdf_differences"]),
        "differences between the PDFs",
    )


if __name__ == "__main__":
    main()
