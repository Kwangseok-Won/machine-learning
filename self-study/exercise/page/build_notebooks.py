"""Build the notebook pages: the learner's 47 practice notebooks of the exercise repository as they left them, with a
runner that executes the cells in the reader's browser (Pyodide, loaded only when the reader asks).

python build_notebooks.py           write out/notebooks.html (overview) and out/notebooks1.html ... (by date),
                                    the saved pictures out/nb-img/*.png and out/<key>.files.json (each page's pictures)
python build_notebooks.py --check   build in memory and run the checks only
python build_notebooks.py --needs   print what each notebook needs (files, input(), network), for env/README.md
    --from-pages                    with any of these: take the notebooks from the pages in out/ and not from the
                                    repository. For a machine without the learner's working tree (GitHub's copy is
                                    older: six notebooks are missing and three differ). Every cell and output is taken
                                    over as it stands there; the frame around them, the style, the scripts and the
                                    overview are made again. same_cells.py proves that no cell changed.

Reads, all read-only: SP/exercise/inventory.json and map.json; SP/exercise/runs/notebooks/kernel.json (the kernel run
of env/run_notebooks.py) and browser.json (the browser run, record_browser.py); the notebooks and the data files that
inventory.json names, from C:/opt/sesac/exercise (the members folder and .env are never opened); SP/midterm/build.py
(style, links) and SP/robotics/course-index/gen_data.py (the private-name check); the page sources in nb/ (kernel.py,
worker.js, pure.js, runner.js, nb.css, examples.py). Stdlib only.

What a page shows of a notebook: every cell in order; markdown rendered (no formulas occur, so no MathJax), code
highlighted, the saved outputs (text, tables, pictures as files beside the page, errors) with their execution counts,
long outputs folded. Cell metadata is never shown. Personal data is masked in every cell and output (scrub()), and so
are the lines of Programmers problem statements in the learner's docstrings (cut_statements()).
"""

from __future__ import annotations

import ast
import base64
import builtins
import hashlib
import html
import importlib.util
import io
import json
import keyword
import re
import struct
import sys
import tokenize
from datetime import date
from pathlib import Path

sys.dont_write_bytecode = True

HERE = Path(__file__).resolve().parent
EXD = HERE.parent
SP = EXD.parent
EX = Path("C:/opt/sesac/exercise")
OUT = HERE / "out"
SRC = HERE / "nb"
IMG = "nb-img"
MAX_BYTES = 440 * 1024  # our own budget for one page; notebooks2 is the largest
MADE = "2026-12-15"
REVISED = "2026-12-26"
# The browser runner: Pyodide 314.0.8 (2026-11-13) from jsDelivr, pinned. Its lock (pyodide-lock.json of that
# release, read on 2026-12-15) has these versions; check_notebooks.js checks the Python version in the browser.
PYODIDE = {"url": "https://cdn.jsdelivr.net/pyodide/v314.0.8/full/", "version": "314.0.8", "python": "3.14.2",
           "numpy": "2.4.6", "pandas": "3.0.2", "matplotlib": "3.10.8", "ipython": "9.12.0"}
# What a run downloads (compressed, measured on 2026-12-22): Pyodide 6.2 MB and IPython with its packages 2.5 MB at the
# first run; NumPy 2.9 MB, pandas 4.7 MB and Matplotlib 9.9 MB more where a notebook imports them.
FIRST_LOAD = "약 9MB"
MORE_LOAD = "3~18MB"
EDITOR = "../editor.js"
# Run by hand with Playwright's builds, cell by cell against the Chromium run (STATE.md, "검사 (ex:check)").
OTHER_ENGINES = ("Firefox 155와 WebKit 26.6(Safari가 쓰는 엔진의 리눅스판)에서도 2026-12-22에 오래 걸리는 9월 22일의 노트북을 뺀 "
                 "46개를 끝까지 돌려 보았습니다. 실행할 때마다 바뀌는 값 말고는 셀마다 Chromium에서와 같은 결과가 나왔습니다. "
                 "휴대전화의 브라우저에서는 돌려 보지 못했습니다.")


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


MB = _load("midterm_build", SP / "midterm" / "build.py")
G = _load("gen_data", SP / "robotics" / "course-index" / "gen_data.py")
esc, att, ext_attrs = MB.esc, MB.att, MB.ext_attrs

# key, file, notebooks (dates (first, last) or a list of stems), short label (set navigation), page title.
# Split by size (2026-12-15): every notebook page stays under MAX_BYTES; the dated notebooks by date, the undated
# ones by topic (they came into the repository together on 2026-10-01).
PAGES = [
    ("notebooks", "notebooks.html", None, "노트북 안내", "파이썬 실습 노트북: 안내와 날짜별 목록"),
    ("notebooks1", "notebooks1.html", ("2026-09-07", "2026-09-17"), "9월 7~17일",
     "파이썬 실습 노트북 1: 2026년 9월 7일~17일"),
    ("notebooks2", "notebooks2.html", ("2026-09-18", "2026-10-08"), "9월 18일~10월 8일",
     "파이썬 실습 노트북 2: 2026년 9월 18일~10월 8일"),
    ("notebooks3", "notebooks3.html", ("2026-10-09", "2026-11-30"), "10월 12일~11월 12일",
     "파이썬 실습 노트북 3: 2026년 10월 12일~11월 12일"),
    ("notebooks4", "notebooks4.html", ["4-mutables", "py-practice-01-datatypes-control",
                                       "py-practice-02-datatypes-control"], "실습 문제: 자료형과 제어문",
     "파이썬 실습 노트북 4: 가변 객체, 자료형과 제어문 실습 문제"),
    ("notebooks5", "notebooks5.html", ["py-practice-03-function", "py-practice-04-function"], "실습 문제: 함수",
     "파이썬 실습 노트북 5: 함수 실습 문제"),
]
# The notebooks without a date in their name, in page order: label, topic.
UNDATED = {
    "4-mutables": ("가변 객체 실습", "list와 tuple, 빈칸 채우기"),
    "py-practice-01-datatypes-control": ("실습 문제 01", "자료형과 제어문 1"),
    "py-practice-02-datatypes-control": ("실습 문제 02", "자료형과 제어문 2"),
    "py-practice-03-function": ("실습 문제 03", "함수 1"),
    "py-practice-04-function": ("실습 문제 04", "함수 2"),
}
WEEKDAYS = "월화수목금토일"
# Example addresses that the notebooks type (made-up names on example domains), as in test_page.py.
ALLOWED_EMAILS = {"hong@example.com", "sujin.lee@example.co.kr", "user@example.com", "Hong.GilDong@Example.COM",
                  "hong.gildong@sesac.co.kr"}
REPO_PATH = re.compile(r"[A-Za-z]:(\\\\|\\|/)opt\1sesac\1exercise(?![\w-])", re.IGNORECASE)
USER_DIR = re.compile(r"[A-Za-z]:(\\\\|\\|/)users\1[^\\/\s'\"<>]+", re.IGNORECASE)
COMPARE_KO = {"same": "다시 돌려도 같음", "numbers differ": "다시 돌리면 숫자만 다름", "differs": "다시 돌리면 출력이 다름",
              "not run before": "저장된 출력 없음", "skipped": "네트워크를 써서 다시 돌리지 않음"}
# Why the rerun of a cell differs from its saved output, where a reader needs to be told: (stem of the notebook, number of
# the cell). The runs' own records keep another kind of reason (env/run_notebooks.py: why two of our reruns differ).
CELL_REASONS = {
    ("2026-09-08", 23): "id()의 값은 실행할 때마다 다름",
    ("2026-09-14", 18): "globals()에 든 실행 기록과 메모리 주소가 실행할 때마다 다름",
    ("2026-09-23", 6): "작업 폴더의 경로와 파일 목록이 다름",
    ("2026-09-23", 9): "작업 폴더의 경로와 파일 목록이 다름",
    ("2026-09-23", 10): "Jupyter 커널이 받는 실행 인자가 실행 환경마다 다름",
    ("2026-09-23", 11): "Jupyter 커널이 받는 실행 인자가 실행 환경마다 다름",
    ("2026-09-23", 19): "지금 코드는 from profile과 from pstats 두 줄이 끝나지 않아 SyntaxError로 멈춤. 저장된 출력은 코드를 고치기 전의 것",
    ("2026-09-30", 3): "셋째 표는 난수라서 실행할 때마다 다름",
    ("2026-10-06", 17): "위에서 정의한 vector_sum()이 인자를 받지 않아 TypeError로 멈춤. 저장된 출력은 그 함수를 고치기 전의 것",
    ("4-mutables", 1): "%timeit이 재는 시간은 실행할 때마다 다름",
    ("py-practice-03-function", 13): "저장된 뒤에 위 셀이 바뀌어 지금은 둘째 assert에서 멈춤",
}
VARYING = "실행할 때마다 바뀌는 값(문자열의 hash, 집합의 순서, 시각, 난수)"
# Why a cell gives another output in the browser than in the kernel (browser.json; the runner says it under the result).
WHY_KO = {
    "bits32": "브라우저의 Python은 32비트(WebAssembly)라서 id(), hash(), sys.getsizeof()의 값과 정수 배열의 dtype 표시가 다릅니다.",
    "docs": f"help()가 찍는 글은 Python의 판과 설치된 자리에 따라 다릅니다. 브라우저는 Python {PYODIDE['python']}입니다.",
    "stack": "호출의 깊이(inspect.stack())가 Jupyter 커널과 달라서 들여쓰기가 다릅니다.",
    "zlib": "압축 라이브러리(zlib)의 판이 달라서 압축된 바이트가 다릅니다.",
    "argv": "실행 인자(sys.argv)가 Jupyter 커널의 것과 다릅니다.",
    "path": "작업 폴더가 브라우저 안의 사본이라서 경로가 다르고, 파일 목록에는 노트북이 쓰는 파일만 나옵니다.",
    "names": "브라우저의 커널이 만든 이름과 함수(input)가 보입니다.",
    "each_run": "실행할 때마다 바뀌는 값(시각, 걸린 시간, 난수, 문자열의 hash, 집합의 순서)입니다.",
}
# Paths that must never reach a page, in any case and with any slash (test_notebooks.py checks the same).
PATH_LEAKS = {
    "user folder": r"[a-z]:(\\\\|\\|/)users(\\\\|\\|/)",
    "course folder": r"opt(\\\\|\\|/)(sesac|sesac2026|sesac2~1)(\\\\|\\|/|\b)",
    "members folder": r"(sesac2026|sesac2~1|exercise)(\\\\|\\|/)members",
    "session folder": r"scratchpad|temp(\\\\|\\|/)claude",
    "env file": r"src(\\\\|\\|/)\.env",
}
FOLD_LINES = 40     # an output longer than this many lines (or FOLD_CHARS characters) is folded
FOLD_KEEP = 24      # lines shown before the fold
FOLD_CHARS = 6000


class Problems:
    def __init__(self):
        self.items: list[str] = []

    def add(self, what: str) -> None:
        self.items.append(what)


PROBLEMS = Problems()

# ------------------------------------------------------------------------------------------------ privacy
# Digest of a private name in Latin letters.
LATIN_NAMES_SHA256 = {"30b1748b3bf2aee6e5cd59c220f6f14b1f8161f6490e110c4728020ce9296bf1"}
LATIN_WORD = re.compile(r"[A-Za-z]{4,20}")
# The first 16 digits of the SHA-256 of docstring lines that quote a Programmers problem (without ':param x:' or
# ':return:'). Only digests, so that this file does not carry the statements either.
STATEMENTS_SHA256 = {
    "c48a0c8794c4faa1",  # 2026-09-16#4
    "9a0cd3c16e87e2ed",  # 2026-09-16#6
    "290b8199ed639795",  # 2026-09-16#6
    "3d22b04afeb1852c",  # 2026-09-16#6
    "aa65a3f20a9a9ff6",  # 2026-09-16#6
    "0587914f3006aa72",  # 2026-09-16#6
    "1c3a75be02cf575a",  # 2026-09-16#6
    "c3fe69a75a081529",  # 2026-09-16#7
    "849fbb433df98292",  # 2026-09-16#7
    "03ed98a4341e1974",  # 2026-09-16#7
    "5acc2b4823abdd5a",  # 2026-09-16#8
    "a0d8ecad2f8ccf97",  # 2026-09-16#8
    "17afde29f4fcc9de",  # 2026-09-16#8
    "f0edc9b975bb61c6",  # 2026-09-16#8
    "991c036fd39ac179",  # 2026-09-18#2
    "8e29bbc52919693f",  # 2026-09-18#2
    "e4cd1b46ed8101a7",  # 2026-09-18#2
    "4e5013f7d15339e7",  # 2026-10-06#19
}
DOC_LINE = re.compile(r"^(\s*(?::(?:param \w+|return):)?\s*)(.*?)\s*$")
MARKS = {"repo_path": "<저장소>", "user_dir": "<사용자 폴더>", "email": G.REDACTED["email"], "invite": G.REDACTED["invite"],
         "name": G.REDACTED["name"], "statement": "(문제 글 생략)"}


def digest(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def mask_names(text: str) -> str:
    """The text without the names of LATIN_NAMES_SHA256. Also used on HTML: no tag or class has such a name."""
    return LATIN_WORD.sub(lambda m: MARKS["name"] if digest(m.group(0).lower()) in LATIN_NAMES_SHA256 else m.group(0),
                          text)


def scrub(text: str) -> str:
    """The text without personal data: the repository's path becomes <저장소>, a user's folder <사용자 폴더>,
    e-mail addresses other than the made-up examples, chat invitations and the names of SP/robotics/course-index/
    gen_data.py PRIVATE_NAMES_SHA256 and of LATIN_NAMES_SHA256 become the site's markers (gen_data.REDACTED)."""
    text = REPO_PATH.sub(MARKS["repo_path"], text)
    text = USER_DIR.sub(MARKS["user_dir"], text)
    text = G.EMAIL.sub(lambda m: m.group(0) if m.group(0) in ALLOWED_EMAILS else MARKS["email"], text)
    text = G.INVITE.sub(MARKS["invite"], text)
    for at in reversed(G.private_names(text)):
        text = text[:at] + MARKS["name"] + text[at + G.PRIVATE_NAME_LENGTH:]
    return mask_names(text)


def cut_statements(code: str) -> str:
    """A code cell without the lines of a Programmers problem statement (STATEMENTS_SHA256): their text becomes
    (문제 글 생략), once for lines that follow each other. ':param x:' and the learner's own words stay."""
    out: list[str] = []
    for line in code.split("\n"):
        m = DOC_LINE.match(line)
        if m.group(2) and digest(m.group(2))[:16] in STATEMENTS_SHA256:
            line = m.group(1) + MARKS["statement"]
            if out and out[-1].endswith(MARKS["statement"]) and line.strip() == MARKS["statement"]:
                continue
        out.append(line)
    return "\n".join(out)


def statement_suspects(code: str) -> list[str]:
    """Docstring lines of a cell with a Programmers address that are long enough to be a sentence of its statement."""
    if "programmers.co.kr" not in code:
        return []
    try:
        tree = ast.parse(code)
    except SyntaxError:
        return []
    docs = [ast.get_docstring(n) or "" for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.ClassDef, ast.Module))]
    return [line.strip() for doc in docs for line in doc.split("\n") if not line.lstrip().startswith("http")
            and len(re.findall(r"[가-힣]", line.replace(MARKS["statement"], ""))) > 12]


# ------------------------------------------------------------------------------------------------ Markdown
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")
ATX = re.compile(r"^ {0,3}(#{1,6})(?:[ \t]+(.*?))?(?:[ \t]+#+)?[ \t]*$")
HR = re.compile(r"^ {0,3}(?:(?:-[ \t]*){3,}|(?:\*[ \t]*){3,}|(?:_[ \t]*){3,})$")
SETEXT1 = re.compile(r"^ {0,3}=+[ \t]*$")
SETEXT2 = re.compile(r"^ {0,3}-+[ \t]*$")
QUOTE = re.compile(r"^ {0,3}> ?(.*)$")
ITEM = re.compile(r"^( *)([-*+]|\d{1,9}[.)])(?:( +)(.*))?$")
DELIM = re.compile(r"^ *\|? *:?-+:? *(?:\| *:?-+:? *)*\|? *$")
SUMMARY = re.compile(r"^ {0,3}<summary>(.*)</summary>\s*$")
DETAILS_TAG = re.compile(r"^ {0,3}</?details>\s*$")
URL = re.compile(r"https?://[^\s<>\"']+")
PUA = "\ue000"


def _trim_url(url: str) -> tuple[str, str]:
    """GFM's rule for the end of a bare link: trailing punctuation and unbalanced ')' are not part of it."""
    tail = ""
    while url and (url[-1] in "?!.,:;*_~'\"" or (url[-1] == ")" and url.count("(") < url.count(")"))):
        tail = url[-1] + tail
        url = url[:-1]
    return url, tail


def md_inline(text: str) -> str:
    """Code spans, backslash escapes, links, bare links, ***, **, __, * and _ emphasis; everything else is text."""
    keep: list[str] = []

    def hold(fragment: str) -> str:
        keep.append(fragment)
        return f"{PUA}{len(keep) - 1}{PUA}"

    out, i = [], 0
    while i < len(text):  # code spans first: a run of backticks up to the next run of the same length
        if text[i] == "`":
            j = i
            while j < len(text) and text[j] == "`":
                j += 1
            run = text[i:j]
            end = text.find(run, j)
            while end >= 0 and end + len(run) < len(text) and text[end + len(run)] == "`":
                end = text.find(run, end + len(run) + 1)
            if end >= 0:
                body = text[j:end].replace("\n", " ")
                if body.startswith(" ") and body.endswith(" ") and body.strip():
                    body = body[1:-1]
                out.append(hold(f"<code>{esc(body)}</code>"))
                i = end + len(run)
                continue
            out.append(run)
            i = j
            continue
        out.append(text[i])
        i += 1
    s = "".join(out)
    s = re.sub(r"\\([!-/:-@\[-`{-~])", lambda m: hold(esc(m.group(1))), s)

    def link(m: re.Match) -> str:
        label, url = m.group(1), m.group(2)
        if not re.match(r"https?://", url):
            return m.group(0)
        label = URL.sub(lambda u: hold(esc(u.group(0))), label)  # an address as the label is text, not a second link
        return hold(f'<a {ext_attrs(url)}>') + label + hold("</a>")

    s = re.sub(r"\[([^\[\]]+)\]\(\s*<?(\S+?)>?(?:\s+\"[^\"]*\")?\s*\)", link, s)
    s = re.sub(r"<(https?://[^\s<>]+)>", lambda m: hold(f'<a {ext_attrs(m.group(1))}>{esc(m.group(1))}</a>'), s)

    def bare(m: re.Match) -> str:
        url, tail = _trim_url(m.group(0))
        return hold(f'<a {ext_attrs(url)}>{esc(url)}</a>') + tail

    parts = re.split(f"({PUA}\\d+{PUA})", s)
    s = "".join(p if i % 2 else URL.sub(bare, p) for i, p in enumerate(parts))
    s = esc(s)
    s = re.sub(r"(?<![*\\])\*\*\*(?=\S)(.+?)(?<=\S)\*\*\*(?!\*)", r"<strong><em>\1</em></strong>", s)
    s = re.sub(r"(?<![*\\])\*\*(?=\S)(.+?)(?<=\S)\*\*(?!\*)", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<![\w_])__(?=\S)(.+?)(?<=\S)__(?![\w_])", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<![*\\])\*(?=[^\s*])(.+?)(?<=[^\s*])\*(?!\*)", r"<em>\1</em>", s)
    s = re.sub(r"(?<![\w_])_(?=[^\s_])(.+?)(?<=[^\s_])_(?![\w_])", r"<em>\1</em>", s)
    for _ in range(3):  # held fragments may hold others (a link around code)
        s = re.sub(f"{PUA}(\\d+){PUA}", lambda m: keep[int(m.group(1))], s)
    return s


def _heading(level: int, text: str) -> str:
    return (f'<p class="mdh mdh{level}" role="heading" aria-level="{min(6, level + 2)}">'
            f"{md_inline(text.strip())}</p>")


def _block_start(line: str) -> bool:
    return bool(FENCE.match(line) or ATX.match(line) or HR.match(line) or QUOTE.match(line)
                or DETAILS_TAG.match(line) or SUMMARY.match(line))


def _split_row(line: str) -> list[str]:
    s = line.strip()
    s = s.removeprefix("|")
    if s.endswith("|") and not s.endswith("\\|"):
        s = s[:-1]
    return [c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", s)]


def _align(delimiter: str) -> str:
    if delimiter.startswith(":") and delimiter.endswith(":"):
        return ' class="c"'
    return ' class="r"' if delimiter.endswith(":") else ""


def _table(lines: list[str], i: int) -> tuple[str, int]:
    head = _split_row(lines[i])
    aligns = [_align(c) for c in _split_row(lines[i + 1])]
    i += 2
    rows = []
    while i < len(lines) and lines[i].strip() and "|" in lines[i]:
        rows.append(_split_row(lines[i]))
        i += 1
    width = len(head)
    aligns = (aligns + [""] * width)[:width]
    out = ['<div class="tbl"><table><thead><tr>']
    out += [f"<th{a}>{md_inline(c)}</th>" for c, a in zip(head, aligns, strict=True)]
    out.append("</tr></thead><tbody>")
    for r in rows:
        r = (r + [""] * width)[:width]
        out.append("<tr>" + "".join(f"<td{a}>{md_inline(c)}</td>" for c, a in zip(r, aligns, strict=True)) + "</tr>")
    out.append("</tbody></table></div>")
    return "".join(out), i


def _list(lines: list[str], i: int) -> tuple[str, int]:
    """One list (CommonMark, simplified): items of one marker kind, nested by indentation, lazy continuation lines."""
    first = ITEM.match(lines[i])
    ordered = first.group(2)[0].isdigit()
    bullet = first.group(2)[-1]
    start = int(first.group(2)[:-1]) if ordered else 1
    items: list[list[str]] = []
    loose = False
    n = len(lines)
    while i < n:
        m = ITEM.match(lines[i])
        if not m or m.group(2)[-1] != bullet or m.group(2)[0].isdigit() != ordered:
            break
        indent = len(m.group(1))
        spaces = len(m.group(3) or " ")
        content = indent + len(m.group(2)) + (spaces if spaces <= 4 else 1)
        body = [((" " * (spaces - 5)) if spaces > 4 else "") + (m.group(4) or "")]
        i += 1
        blank = False
        while i < n:
            line = lines[i]
            if not line.strip():
                blank = True
                body.append("")
                i += 1
                continue
            lead = len(line) - len(line.lstrip(" "))
            if lead >= content:
                if blank:
                    loose = True
                blank = False
                body.append(line[content:])
                i += 1
                continue
            if blank or ITEM.match(line) or _block_start(line):
                break
            body.append(line.strip())  # lazy continuation of the item's paragraph
            i += 1
        while body and body[-1] == "":
            body.pop()
        items.append(body)
        if blank and i < n and ITEM.match(lines[i]) and len(ITEM.match(lines[i]).group(1)) <= indent + 3:
            nxt = ITEM.match(lines[i])
            if nxt.group(2)[-1] == bullet and nxt.group(2)[0].isdigit() == ordered:
                loose = True
        if blank and (i >= n or not ITEM.match(lines[i])):
            break
    tag = "ol" if ordered else "ul"
    attrs = f' start="{start}"' if ordered and start != 1 else ""
    out = [f"<{tag}{attrs}>"]
    for body in items:
        inner = md_blocks(body)
        if not loose:
            inner = [b[3:-4] if b.startswith("<p>") and b.endswith("</p>") else b for b in inner]
        out.append("<li>" + "\n".join(inner) + "</li>")
    out.append(f"</{tag}>")
    return "\n".join(out), i


def md_blocks(lines: list[str]) -> list[str]:
    out: list[str] = []
    para: list[str] = []
    i, n = 0, len(lines)

    def flush():
        if para:
            out.append("<p>" + md_inline("\n".join(para)) + "</p>")
            para.clear()

    while i < n:
        line = lines[i]
        if not line.strip():
            flush()
            i += 1
            continue
        m = FENCE.match(line)
        if m:
            flush()
            fence = m.group(1)
            close = re.compile(r"^ {0,3}" + re.escape(fence[0]) + "{" + str(len(fence)) + r",}\s*$")
            body = []
            i += 1
            while i < n and not close.match(lines[i]):
                body.append(lines[i])
                i += 1
            i += 1
            out.append(f"<pre><code>{esc(chr(10).join(body))}</code></pre>")
            continue
        if DETAILS_TAG.match(line):
            flush()
            out.append("<details>" if "/" not in line else "</details>")
            i += 1
            continue
        sm = SUMMARY.match(line)
        if sm:
            flush()
            out.append(f"<summary>{md_inline(sm.group(1))}</summary>")
            i += 1
            continue
        m = ATX.match(line)
        if m:
            flush()
            out.append(_heading(len(m.group(1)), m.group(2) or ""))
            i += 1
            continue
        if para and SETEXT1.match(line):
            out.append(_heading(1, "\n".join(para)))
            para.clear()
            i += 1
            continue
        if para and SETEXT2.match(line):
            out.append(_heading(2, "\n".join(para)))
            para.clear()
            i += 1
            continue
        if HR.match(line):
            flush()
            out.append("<hr>")
            i += 1
            continue
        if QUOTE.match(line):
            flush()
            inner = []
            while i < n and lines[i].strip():
                q = QUOTE.match(lines[i])
                if q:
                    inner.append(q.group(1))
                elif _block_start(lines[i]) or ITEM.match(lines[i]):
                    break
                else:
                    inner.append(lines[i].strip())
                i += 1
            out.append("<blockquote>" + "\n".join(md_blocks(inner)) + "</blockquote>")
            continue
        if "|" in line and i + 1 < n and DELIM.match(lines[i + 1]) and "-" in lines[i + 1]:
            flush()
            html_table, i = _table(lines, i)
            out.append(html_table)
            continue
        m = ITEM.match(line)
        if m and (m.group(4) or not para) and (not para or not m.group(2)[0].isdigit() or m.group(2)[:-1] == "1"):
            flush()
            html_list, i = _list(lines, i)
            out.append(html_list)
            continue
        para.append(line.strip())
        i += 1
    flush()
    return out


def render_md(src: str) -> str:
    """A markdown cell as Jupyter shows it (CommonMark with GFM tables and bare links). The only HTML kept is the
    <details> and <summary> lines that the practice notebooks use; any other HTML is shown as text."""
    blocks = md_blocks(scrub(src).replace("\r\n", "\n").split("\n"))
    opened = 0
    out = []
    for b in blocks:  # keep <details> balanced
        if b == "<details>":
            opened += 1
        elif b == "</details>":
            if not opened:
                continue
            opened -= 1
        out.append(b)
    out.extend("</details>" for _ in range(opened))
    return "\n".join(out)


# ------------------------------------------------------------------------------------------------ code
KEYWORDS = set(keyword.kwlist)
BUILTIN_NAMES = {n for n in dir(builtins) if not n.startswith("_")} - KEYWORDS
STRING_TYPES = {tokenize.STRING}
OPEN_TYPES = {getattr(tokenize, n) for n in ("FSTRING_START", "TSTRING_START") if hasattr(tokenize, n)}
CLOSE_TYPES = {getattr(tokenize, n) for n in ("FSTRING_END", "TSTRING_END") if hasattr(tokenize, n)}
HIGHLIGHT_FALLBACK: list[str] = []


def _plain(html_text: str) -> str:
    return html.unescape(re.sub(r"<[^>]+>", "", html_text))


def highlight(src: str, where: str = "") -> str:
    """Python source as HTML with keyword, string, number, comment, builtin and definition-name classes. A cell
    that does not tokenize (a syntax error the learner left) stays plain text."""
    try:
        toks = list(tokenize.generate_tokens(io.StringIO(src).readline))
    except (tokenize.TokenError, SyntaxError, IndentationError, ValueError):
        HIGHLIGHT_FALLBACK.append(where)
        return esc(src)
    starts = [0]
    for line in src.splitlines(keepends=True):
        starts.append(starts[-1] + len(line))

    def off(pos: tuple[int, int]) -> int:
        row, col = pos
        return starts[row - 1] + col if row - 1 < len(starts) else len(src)

    out, last, prev, depth, span_start = [], 0, None, 0, None
    for t in toks:
        if t.type in OPEN_TYPES:
            if depth == 0:
                span_start = off(t.start)
            depth += 1
            continue
        if t.type in CLOSE_TYPES:
            depth -= 1
            if depth == 0 and span_start is not None and span_start >= last:
                end = off(t.end)
                out.append(esc(src[last:span_start]))
                out.append(f'<span class="hl-s">{esc(src[span_start:end])}</span>')
                last = end
            continue
        if depth:
            continue
        cls = None
        if t.type == tokenize.NAME:
            attribute = prev is not None and prev.type == tokenize.OP and prev.string == "."
            if t.string in KEYWORDS:
                cls = "k"
            elif prev is not None and prev.type == tokenize.NAME and prev.string in ("def", "class"):
                cls = "f"
            elif t.string in BUILTIN_NAMES and not attribute:  # ax.set( and Z.min( are methods
                cls = "b"
        elif t.type in STRING_TYPES:
            cls = "s"
        elif t.type == tokenize.NUMBER:
            cls = "n"
        elif t.type == tokenize.COMMENT:
            cls = "c"
        if t.type not in (tokenize.NL, tokenize.NEWLINE, tokenize.INDENT, tokenize.DEDENT, tokenize.ENDMARKER):
            prev = t
        if cls:
            a, b = off(t.start), off(t.end)
            if a < last:
                continue
            out.append(esc(src[last:a]))
            out.append(f'<span class="hl-{cls}">{esc(src[a:b])}</span>')
            last = b
    out.append(esc(src[last:]))
    result = "".join(out)
    if _plain(result) != src:
        HIGHLIGHT_FALLBACK.append(where + " (round trip)")
        return esc(src)
    return result


def uses_input(src: str) -> bool:
    try:
        tree = ast.parse("\n".join("pass" if ln.lstrip().startswith(("%", "!")) else ln for ln in src.split("\n")))
    except SyntaxError:
        return bool(re.search(r"(?<![\w.])input\s*\(", re.sub(r"#.*", "", src)))
    return any(isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "input"
               for n in ast.walk(tree))


def skip_reason(src: str) -> str:
    """The same rule as nb/pure.js skipReason() and the kernel run (run_notebooks.py)."""
    return "network" if re.search(r"\burlopen\(|\brequests\.get\(", src) else ""


# ------------------------------------------------------------------------------------------------ outputs
ANSI = re.compile(r"\x1b\[([0-9;?]*)([A-Za-z])|\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)|\x1b[()][A-Za-z0-9]|\x1b[=>]")


def ansi_to_html(text: str) -> str:
    """The same as nb/pure.js ansiToHtml(): bold and eight foreground colors kept, other sequences dropped."""
    out, bold, fg, is_open, last = [], False, -1, False, 0
    for m in ANSI.finditer(text):
        out.append(esc(text[last:m.start()]))
        last = m.end()
        if m.group(2) != "m":
            continue
        codes = [0] if m.group(1) == "" else [int(c) if c.isdigit() else 0 for c in m.group(1).split(";")]
        k = 0
        while k < len(codes):
            c = codes[k]
            if c == 0:
                bold, fg = False, -1
            elif c == 1:
                bold = True
            elif c == 22:
                bold = False
            elif 30 <= c <= 37:
                fg = c - 30
            elif 90 <= c <= 97:
                fg = c - 90
            elif c == 39:
                fg = -1
            elif c in (38, 48):
                k += 2 if k + 1 < len(codes) and codes[k + 1] == 5 else 4 if k + 1 < len(codes) and codes[k + 1] == 2 else 0
            k += 1
        if is_open:
            out.append("</span>")
            is_open = False
        cls = (["a-b"] if bold else []) + ([f"a-{fg}"] if fg >= 0 else [])
        if cls:
            out.append(f'<span class="{" ".join(cls)}">')
            is_open = True
    out.append(esc(text[last:]))
    if is_open:
        out.append("</span>")
    return "".join(out)


def apply_cr(text: str) -> str:
    lines = []
    for line in text.replace("\r\n", "\n").split("\n"):
        if "\r" in line:
            cur = ""
            for part in line.split("\r"):
                cur = part + cur[len(part):]
            line = cur
        lines.append(line)
    return "\n".join(lines)


TABLE_TAGS = {"table", "thead", "tbody", "tfoot", "tr", "th", "td"}


def sanitize_table(markup: str) -> str | None:
    """The same rule as nb/pure.js sanitizeTable(): one plain table (pandas' to_html), else None."""
    s = re.sub(r"<style[\s\S]*?</style>", "", markup, flags=re.IGNORECASE)
    s = re.sub(r"<!--[\s\S]*?-->", "", s)
    out, stack, tables = [], [], 0
    for m in re.finditer(r"<(/?)([A-Za-z][A-Za-z0-9]*)([^>]*)>|([^<]+)|(<)", s):
        if m.group(4) is not None or m.group(5) is not None:
            if stack:
                out.append(esc(html.unescape(m.group(4) if m.group(4) is not None else "<").replace("\xa0", " ")))
            continue
        tag = m.group(2).lower()
        if tag in ("div", "br"):
            continue
        if tag not in TABLE_TAGS:
            return None
        if m.group(1):
            if not stack or stack[-1] != tag:
                return None
            stack.pop()
            out.append(f"</{tag}>")
        else:
            if tag == "table":
                tables += 1
            attrs = "".join(f' {a.group(1).lower()}="{a.group(2)}"'
                            for a in re.finditer(r"\b(rowspan|colspan)\s*=\s*\"?(\d{1,3})\"?", m.group(3), re.IGNORECASE))
            stack.append(tag)
            out.append(f"<{tag}{attrs}>")
    if stack or tables != 1:
        return None
    return "".join(out)


def png_size(data: bytes) -> tuple[int, int]:
    if data[:8] != b"\x89PNG\r\n\x1a\n" or data[12:16] != b"IHDR":
        raise SystemExit("build_notebooks.py: a saved picture is not a PNG")
    return struct.unpack(">II", data[16:24])


def pre_block(text: str, cls: str) -> str:
    """<pre> with the leading newline doubled, because an HTML parser drops the first one."""
    lead = "\n" if text.startswith("\n") else ""
    return f'<pre class="{cls}">{lead}{ansi_to_html(text)}</pre>'


def text_output(text: str, cls: str) -> str:
    text = apply_cr(scrub(text)).rstrip("\n")
    lines = text.split("\n")
    if len(lines) <= FOLD_LINES and len(text) <= FOLD_CHARS:
        return pre_block(text, cls)
    keep = FOLD_KEEP
    if len("\n".join(lines[:keep])) > FOLD_CHARS:
        keep = max(1, next((k for k in range(1, keep + 1) if len("\n".join(lines[:k])) > FOLD_CHARS // 2), keep))
    head, rest = "\n".join(lines[:keep]), "\n".join(lines[keep:])
    more = len(lines) - keep
    label = f"나머지 {more}줄 펴기" if more > 1 else "나머지 펴기"
    return (pre_block(head, cls) + f'<details class="fold"><summary>{label}</summary>'
            + pre_block(rest, cls) + "</details>")


class Picture:
    def __init__(self, name: str, data: bytes, alt: str):
        self.name, self.data, self.alt = name, data, alt
        self.width, self.height = png_size(data)


def built_outputs(cell: dict, pictures: list) -> str:
    """The outputs of a cell read back from a built page, with its pictures from out/nb-img/ (--from-pages)."""
    found = re.finditer(r'<img src="' + IMG + r'/([^"]+)"[^>]* alt="([^"]*)"', cell["html"])
    pictures += [Picture(m.group(1), (OUT / IMG / m.group(1)).read_bytes(), html.unescape(m.group(2))) for m in found]
    return mask_names(cell["html"])


def render_outputs(nb: dict, cell: dict, idx: int, pictures: list) -> str:
    """The saved outputs of a code cell, as Jupyter shows them; consecutive streams of one name are merged."""
    merged: list[dict] = []
    for o in cell.get("outputs", []):
        if (o.get("output_type") == "stream" and merged and merged[-1].get("output_type") == "stream"
                and merged[-1].get("name") == o.get("name")):
            merged[-1] = {**merged[-1], "text": merged[-1]["text"] + "".join(o.get("text", ""))}
            continue
        merged.append({**o, "text": "".join(o.get("text", ""))} if o.get("output_type") == "stream" else o)
    parts = []
    for o in merged:
        t = o.get("output_type")
        if t == "stream":
            parts.append(text_output(o["text"], "o stderr" if o.get("name") == "stderr" else "o"))
        elif t in ("execute_result", "display_data"):
            data = o.get("data", {})
            body = ""
            if "image/png" in data:
                raw = base64.b64decode("".join(data["image/png"]))
                k = sum(1 for p in pictures if p.name.startswith(f"{nb['stem']}-c{idx}-"))
                pic = Picture(f"{nb['stem']}-c{idx}-{k + 1}.png", raw,
                              f"{nb['label']} 노트북 셀 {idx}의 그림 (학습자가 저장한 출력)")
                pictures.append(pic)
                body = (f'<div class="figs"><img src="{IMG}/{pic.name}" width="{pic.width}" height="{pic.height}" '
                        f'alt="{att(pic.alt)}" loading="lazy"></div>')
            else:
                table = sanitize_table("".join(data["text/html"])) if "text/html" in data else None
                if table is not None:
                    body = f'<div class="tbl df">{sanitize_table(scrub("".join(data["text/html"])))}</div>'
                elif "text/plain" in data:
                    body = text_output("".join(data["text/plain"]), "o")
            if t == "execute_result":
                count = o.get("execution_count")
                parts.append(f'<div class="orow"><span class="pr po">Out [{count if count else " "}]:</span>'
                             f'<div class="ob">{body}</div></div>')
            else:
                parts.append(body)
        elif t == "error":
            tb = "\n".join(o.get("traceback") or []) or f"{o.get('ename')}: {o.get('evalue')}"
            parts.append(text_output(tb, "o err"))
    return "".join(parts)


# ------------------------------------------------------------------------------------------------ data
def read_json(path: Path) -> dict:
    return json.loads(path.read_bytes().decode("utf-8").removeprefix("\ufeff"))


CODE_CELL = re.compile(
    r'<div class="cell code" id="[^"]*-c(\d+)"[^>]*><div class="cin"><span class="pr">In \[([^\]]*)\]:</span>'
    r'<pre class="nbcode">(.*?)</pre></div>(?:<p class="ktag[^"]*">.*?</p>)?(?:<div class="couts">(.*)</div>)?</div>',
    re.DOTALL)
TEXT_CELL = re.compile(r'<div class="cell md"><div class="mdb">(.*)</div></div>', re.DOTALL)


def built_notebooks() -> tuple[dict, dict]:
    """The notebooks as the pages in out/ show them, and the runner's files (--from-pages). A cell keeps its rendered
    text or outputs in "html"; a code cell's source is read back from its coloured HTML."""
    notebooks, files = {}, {}
    for _key, fname, *_ in PAGES[1:]:
        page = (OUT / fname).read_bytes().decode("utf-8")
        for m in re.finditer(r'<section class="nb" data-nb="([^"]+)">(.*?)\n</section>', page, re.DOTALL):
            cells = []
            for i, part in enumerate(m.group(2).split('\n<div class="cell ')[1:]):
                markup = '<div class="cell ' + part
                text, code = TEXT_CELL.fullmatch(markup), CODE_CELL.fullmatch(markup)
                if text:
                    raw = text.group(1).startswith('<pre class="raw">')
                    cells.append({"cell_type": "raw" if raw else "markdown", "source": "", "html": text.group(1)})
                elif code and int(code.group(1)) == i:
                    count = code.group(2).strip()
                    cells.append({"cell_type": "code", "source": _plain(code.group(3).removeprefix("\n")),
                                  "execution_count": int(count) if count else None, "html": code.group(4) or ""})
                else:
                    raise SystemExit(f"build_notebooks.py: {fname}: cell {i} of {m.group(1)} cannot be read back")
            notebooks[m.group(1)] = {"cells": cells}
        config = re.search(r'<script type="application/json" id="nb-config">(.*?)</script>', page, re.DOTALL)
        files = json.loads(config.group(1))["files"]
    return notebooks, files


def is_stdlib(path: str) -> bool:
    """src/copy.py has the name of a standard module. The notebooks import the standard one, because src is the last
    folder on sys.path, so the runner does not need the file."""
    return path.endswith(".py") and Path(path).stem in sys.stdlib_module_names


class Data:
    def __init__(self, from_pages: bool = False):
        self.inventory = read_json(EXD / "inventory.json")
        self.map = read_json(EXD / "map.json")
        self.kernel = read_json(EXD / "runs" / "notebooks" / "kernel.json")
        browser = EXD / "runs" / "notebooks" / "browser.json"  # missing before the first record_browser.py
        self.browser = read_json(browser) if browser.exists() else {"notebooks": {}}
        self.targets = MB.Targets()
        self.built, self.built_files = built_notebooks() if from_pages else ({}, {})
        rels = [f["path"] for f in self.inventory["files"] if f["path"].endswith(".ipynb")]
        self.notebooks = [self.load(rel) for rel in rels]
        dated = sorted((n for n in self.notebooks if n["date"]), key=lambda n: n["stem"])
        undated = sorted((n for n in self.notebooks if not n["date"]), key=lambda n: list(UNDATED).index(n["stem"]))
        self.notebooks = dated + undated
        for n in self.notebooks:
            n["page"] = self.page_of(n)
        self.files = {p: v for p, v in self.built_files.items() if not is_stdlib(p)} if from_pages else self.runner_files()

    def page_of(self, n: dict) -> str:
        for key, _f, which, _s, _t in PAGES[1:]:
            if isinstance(which, list) and n["stem"] in which:
                return key
            if isinstance(which, tuple) and n["date"] and which[0] <= n["date"] <= which[1]:
                return key
        raise SystemExit(f"build_notebooks.py: no page for {n['stem']}")

    def load(self, rel: str) -> dict:
        stem = Path(rel).stem
        nb = self.built[stem] if self.built else read_json(EX / rel)
        m = re.fullmatch(r"(\d{4}-\d{2}-\d{2})(?:-(\w+))?", stem)
        day = date.fromisoformat(m.group(1)) if m else None
        info = self.map["notebooks"].get(stem, {})
        problems = [p for p in self.map["programmers"]
                    if any(w.split("#")[0] == rel for w in p["where"])]
        if info.get("topic"):
            topic = info["topic"]
        elif problems:
            topic = f"프로그래머스 풀이 {len(problems)}문제"
        else:
            topic = ""
        if day:
            label = f"{day.month}월 {day.day}일 ({WEEKDAYS[day.weekday()]})" + (" 신경망" if m.group(2) == "ml" else "")
        elif stem in UNDATED:
            label, topic = UNDATED[stem]
        else:
            raise SystemExit(f"build_notebooks.py: {stem} has no date and no entry in UNDATED")
        kern = self.kernel["notebooks"].get(stem)
        if not kern:
            raise SystemExit(f"build_notebooks.py: {stem} is not in runs/notebooks/kernel.json")
        return {"stem": stem, "rel": rel, "nb": nb, "date": m.group(1) if m else None, "day": day, "label": label,
                "topic": topic, "problems": problems, "kernel": kern, "anchor": "nb-" + stem,
                "browser": self.browser["notebooks"].get(stem, {"compare": {}, "cells": {}, "seconds": 0})}

    def runner_files(self) -> dict:
        """The files a notebook may open, for the runner's copy, as base64 of their bytes (docs/new-file.txt is
        cp949 with CRLF, as the learner's notebook wrote it): the data files of docs/ and src/ (inventory kind data)
        and the modules of src/ that a notebook imports, the same files env/run_notebooks.py copies. Never .env and
        never src/owm_test.py. A file whose text scrub() would change stops the build."""
        imported = set()
        for n in self.notebooks:
            for c in n["nb"]["cells"]:
                if c["cell_type"] == "code":
                    imported |= set(re.findall(r"^\s*(?:from|import)\s+(\w+)", "".join(c["source"]), re.MULTILINE))
        files = {}
        for f in self.inventory["files"]:
            p = f["path"]
            if Path(p).name in (".env", "owm_test.py") or "members" in Path(p).parts:
                continue
            module = (p.startswith("src/") and p.endswith(".py") and Path(p).stem in imported and "/" not in p[4:]
                      and not is_stdlib(p))
            data = (p.startswith(("docs/", "src/")) and f["kind"] == "data")
            if module or data:
                raw = (EX / p).read_bytes()
                try:
                    text = raw.decode("utf-8")
                except UnicodeDecodeError:
                    text = raw.decode("cp949")
                if scrub(text) != text:
                    raise SystemExit(f"build_notebooks.py: {p} holds personal data; mask it before the runner copies it")
                files[p] = base64.b64encode(raw).decode("ascii")
        return files


# ------------------------------------------------------------------------------------------------ page parts
def needs_of(n: dict) -> dict:
    """What a notebook needs to run: input() cells, data files it names, local modules, network cells, magics."""
    code = [(i, "".join(c["source"])) for i, c in enumerate(n["nb"]["cells"]) if c["cell_type"] == "code"]
    names = {Path(p).name: p for p in DATA_FILES}
    files = sorted({names[k] for _i, s in code for k in names if re.search(r"['\"/\\]" + re.escape(k) + r"['\"]", s)})
    modules = sorted({m for _i, s in code for m in re.findall(r"^\s*(?:from|import)\s+(\w+)", s, re.MULTILINE)
                      if f"src/{m}.py" in RUNNER_FILES})
    return {"input": [i for i, s in code if uses_input(s)], "files": files, "modules": modules,
            "network": [i for i, s in code if skip_reason(s)],
            "magic": [i for i, s in code if any(ln.lstrip().startswith(("%", "!")) for ln in s.split("\n"))],
            "argv": [i for i, s in code if "sys.argv" in s or "argparse" in s],
            "cwd": [i for i, s in code if re.search(r"getcwd|listdir|glob\(|walk\(", s)],
            "help": [i for i, s in code if re.search(r"\bhelp\(", s)],
            "pictures": sum(1 for c in n["nb"]["cells"] for o in c.get("outputs", []) if "image/png" in o.get("data", {}))
            + sum(c.get("html", "").count("<img ") for c in n["nb"]["cells"] if c["cell_type"] == "code"),
            "slow": n["kernel"]["seconds"] > 60}


DATA_FILES: list[str] = []
RUNNER_FILES: dict = {}


def tags_html(n: dict, needs: dict) -> str:
    tags = []
    if needs["input"]:
        tags.append(f"input() 셀 {len(needs['input'])}개")
    if needs["files"]:
        tags.append("파일 " + ", ".join(Path(p).name for p in needs["files"]))
    if needs["modules"]:
        tags.append("모듈 " + ", ".join(needs["modules"]))
    if needs["pictures"]:
        tags.append(f"그림 {needs['pictures']}개")
    if needs["magic"]:
        tags.append("IPython 명령")
    out = "".join(f'<span class="tag">{esc(t)}</span>' for t in tags)
    if needs["network"]:
        out += '<span class="tag warn">네트워크 셀</span>'
    if needs["slow"]:
        out += f'<span class="tag warn">오래 걸림 ({esc(slow_text(n))})</span>'
    return out


def slow_text(n: dict) -> str:
    minutes = round(n["browser"]["seconds"] / 60)
    return f"커널에서 {round(n['kernel']['seconds'])}초" + (f", 브라우저에서 약 {minutes}분" if minutes else "")


def problem_links(n: dict) -> str:
    if not n["problems"]:
        return ""
    items = []
    for p in sorted(n["problems"], key=lambda p: int(p["id"])):
        label = p["title"] or f"문제 {p['id']}"
        items.append(f'<a {ext_attrs(p["url"])}>{esc(label)}</a>')
    return (f'<p class="nbmeta">프로그래머스 문제 {len(items)}개 (문제 글은 옮기지 않고 링크만 둡니다): '
            + ", ".join(items) + "</p>")


def render_notebook(n: dict, pictures: list) -> tuple[str, dict]:
    cells = n["nb"]["cells"]
    kern = n["kernel"]
    needs = needs_of(n)
    md_count = sum(1 for c in cells if c["cell_type"] == "markdown")
    code_count = sum(1 for c in cells if c["cell_type"] == "code")
    same, web = kern["compare"]["same"], n["browser"]["compare"].get("same")
    again = f"{same}개" + (f"(브라우저에서는 {web}개)" if web is not None else "")
    head = (f'<section class="nb" data-nb="{att(n["stem"])}">'
            f'<h2 id="{n["anchor"]}"><span class="num">{esc(n["label"])}</span>{esc(n["topic"] or n["stem"])}</h2>'
            f'<p class="nbmeta"><code>{esc(n["rel"])}</code> · 셀 {len(cells)}개 (마크다운 {md_count}, 코드 {code_count})'
            f" · 다시 돌려도 저장된 출력과 같은 코드 셀 {again}</p>"
            f'<p class="nbmeta">{tags_html(n, needs)}</p>' + problem_links(n)
            + '<div class="nbrun" hidden><button type="button" data-act="all">처음부터 모두 실행</button>'
              '<button type="button" data-act="prepare">실행 준비</button>'
              '<button type="button" data-act="stop" disabled>멈추기</button>'
              '<span class="st" role="status" aria-live="polite">누르면 브라우저에서 이 노트북을 돌립니다. '
              '누르기 전에는 아무것도 받지 않습니다.</span></div>')
    body = [head]
    for idx, c in enumerate(cells):
        src = "".join(c["source"]).replace("\r\n", "\n")
        if c["cell_type"] != "code":
            inner = (mask_names(c["html"]) if "html" in c else render_md(src) if c["cell_type"] == "markdown"
                     else pre_block(scrub(src), "raw"))
            body.append(f'<div class="cell md"><div class="mdb">{inner}</div></div>')
            continue
        code = cut_statements(scrub(src))
        for line in statement_suspects(code):
            PROBLEMS.add(f"{n['stem']} cell {idx}: a docstring line may quote a Programmers statement: {line[:40]!r}. "
                         f"Add its digest to STATEMENTS_SHA256: {digest(DOC_LINE.match(line).group(2))[:16]}")
        count = c.get("execution_count")
        attrs = f' id="{n["anchor"]}-c{idx}"'
        if uses_input(code):
            fed = [a for _p, a in kern["fed"].get(str(idx), [])]
            attrs += f" data-answers='{att(json.dumps(fed, ensure_ascii=False))}'"
        if skip_reason(code):
            attrs += ' data-skip="network"'
        why_web = n["browser"]["cells"].get(str(idx), {}).get("why")
        if why_web:
            attrs += f' data-why="{why_web}"'
        lead = "\n" if code.startswith("\n") else ""
        cell_html = [(f'<div class="cell code"{attrs}><div class="cin"><span class="pr">In [{count if count else " "}]:'
                      f'</span><pre class="nbcode">{lead}{highlight(code, f"{n["stem"]}#{idx}")}</pre></div>')]
        k = kern["cells"].get(str(idx), {})
        if k and k["compare"] != "same":
            reason = CELL_REASONS.get((n["stem"], idx)) or (VARYING if k.get("why") == "hash_or_clock" else "")
            why = f" ({reason})" if reason and k["compare"] != "not run before" else ""
            cls = "ktag diff" if k["compare"] in ("differs", "numbers differ") else "ktag"
            cell_html.append(f'<p class="{cls}">{COMPARE_KO[k["compare"]]}{esc(why)}</p>')
        outs = built_outputs(c, pictures) if "html" in c else render_outputs(n, c, idx, pictures)
        if outs:
            cell_html.append(f'<div class="couts">{outs}</div>')
        cell_html.append("</div>")
        body.append("".join(cell_html))
    body.append("</section>")
    return "\n".join(body), needs


def public_note(key: str) -> str:
    """The claude.ai viewer may block the download of Pyodide; the public copy of the site has the same page without that rule.
    site/build_pages.py drops links of the class public-copy from the public copy itself."""
    return (f' <a class="public-copy" href="https://kwangseok-won.github.io/machine-learning/{key}/index.html" target="_blank" rel="noopener">'
            "claude.ai의 보기 창에서 실행이 막히면 공개 사이트의 같은 페이지에서 돌립니다.</a>")


def set_nav(here: str, d: Data) -> str:
    items = []
    for key, _f, _dates, short, _t in PAGES:
        if key == here:
            items.append(f'<li><span class="here" aria-current="page">{esc(short)}</span></li>')
        else:
            items.append(f'<li><a {ext_attrs(d.targets.address(key))}>{esc(short)}</a></li>')
    items.append(f'<li><a {ext_attrs(d.targets.address("exercise"))}>실습 저장소 안내</a></li>')
    return f'<nav class="set" aria-label="실습 노트북 페이지"><ul>{"".join(items)}</ul></nav>'


def read_source(name: str) -> str:
    return (SRC / name).read_bytes().decode("utf-8").replace("\r\n", "\n")


def read_examples() -> dict:
    """Parse standalone example cells without importing them or changing the archived notebooks."""
    examples = {}
    for part in read_source("examples.py").split("\n# %% ")[1:]:
        label, code = part.split("\n", 1)
        stem, index = label.split()
        cell_id = f"nb-{stem}-c{int(index)}"
        if cell_id in examples:
            raise ValueError(f"Duplicate notebook example: {cell_id}")
        ast.parse(code, filename=cell_id)
        examples[cell_id] = code.strip()
    return examples


EXAMPLES = read_examples()


def document(title: str, toc: list, main_html: str, runner: bool, search: str) -> str:
    html_text = MB.document(title, toc, main_html)
    css = read_source("nb.css")
    html_text = html_text.replace("</style>", css + "</style>", 1)
    # No formulas on these pages: drop MathJax (its config and loader) from the shared head.
    html_text, n = re.subn(r"<script>\nwindow\.MathJax = .*?</script>\n<script src=\"https://cdnjs[^\"]*mathjax[^\"]*\" "
                           r"async></script>\n", "", html_text, count=1, flags=re.DOTALL)
    if n != 1:
        raise SystemExit("build_notebooks.py: the midterm head changed (MathJax block not found)")
    title_tag = f"<title>{esc(title)}</title>"
    html_text = html_text.replace(title_tag, title_tag + f'\n<meta name="claude:search" content="{att(search)}">', 1)
    if runner:
        cfg = {"pyodide": PYODIDE["url"], "files": RUNNER_FILES, "why": WHY_KO}
        cfg["examples"] = {cell: code for cell, code in EXAMPLES.items() if f'id="{cell}"' in main_html}
        names = (SP / "decks/interactive/runtime_names.py").read_text(encoding="utf-8")
        blob = (f'<script defer src="{EDITOR}"></script>\n'
                f'<script type="application/json" id="nb-config">{json_script(cfg)}</script>\n'
                f'<script type="text/plain" id="nb-worker">{script_text(read_source("worker.js"))}</script>\n'
                f'<script type="text/plain" id="nb-kernel">{script_text(read_source("kernel.py"))}\n{script_text(names)}</script>\n'
                f'<script>{script_text(read_source("pure.js"))}\n{script_text(read_source("runner.js"))}</script>\n')
        html_text = html_text.replace("</body>", blob + "</body>", 1)
    return html_text


def json_script(obj) -> str:
    return json.dumps(obj, ensure_ascii=False).replace("<", "\\u003c")


def script_text(text: str) -> str:
    if re.search(r"</script|<!--", text, re.IGNORECASE):
        raise SystemExit("build_notebooks.py: a script source contains </script or <!--")
    return text


FOOTER = (f"<footer><p>{MADE} 작성, {REVISED} 고침. 노트북은 학습자의 실습 저장소(exercise)의 작업 트리에서 그대로 옮겼습니다. "
          "코드와 저장된 출력은 학습자가 남긴 그대로이고, 개인 정보와 프로그래머스 문제 글만 가렸습니다: 저장소 경로는 "
          "<code>&lt;저장소&gt;</code>, 사용자 폴더는 <code>&lt;사용자 폴더&gt;</code>, 사람 이름은 (이름 생략), 문제 글은 "
          "(문제 글 생략)으로 바꿨습니다. 셀의 메타데이터는 싣지 않았습니다. "
          "실습 문제 노트북의 문제 글과 채점 셀은 강사의 수업 자료이고, 이 사이트에는 학습자의 공부용 사본으로 들어 있습니다.</p></footer>")


def toc_topic(topic: str, limit: int = 34) -> str:
    """A topic for the contents list: up to its colon, cut after a whole item of its list when it is long."""
    s = MB.short_title(topic)
    if len(s) <= limit:
        return s
    cut = s.rfind(", ", 0, limit)
    return (s[:cut] if cut > 0 else s[:limit]) + " 등"


def notebook_page(d: Data, key: str, title: str, short: str, pictures: list) -> tuple[str, list]:
    nbs = [n for n in d.notebooks if n["page"] == key]
    toc, body, needs_all = [], [], []
    for n in nbs:
        html_nb, needs = render_notebook(n, pictures)
        body.append(html_nb)
        needs_all.append((n, needs))
        toc.append((n["anchor"], f'{esc(n["label"])}<span class="rng">{esc(toc_topic(n["topic"] or n["stem"]))}</span>',
                    n["label"]))
    first, last = nbs[0], nbs[-1]
    if first["date"]:
        span = f"{first['label']}부터 {last['label']}까지의 노트북 {len(nbs)}개입니다."
    else:
        span = f"날짜가 없는 노트북 {len(nbs)}개입니다. 저장소에는 2026-10-01에 함께 들어왔습니다."
    guide = d.targets.address("notebooks", "browser")
    hero = (f'<header class="hero"><p class="eyebrow">파이썬 실습 노트북 · {esc(short)}</p>\n<h1>{esc(title.split(": ", 1)[1])}</h1>\n'
            f"<p>{esc(span)} 학습자가 Jupyter 노트북(notebook)에 남긴 셀을 순서대로 싣습니다. 마크다운 셀은 글로, 코드 셀은 "
            "<code>In [n]:</code> 실행 번호와 함께 보이고, 그 아래에 학습자가 저장한 출력이 있습니다. 긴 출력은 접어 두었습니다.</p>\n"
            "<p>노트북마다 「처음부터 모두 실행」을 누르면 이 브라우저 안에서 파이썬(Pyodide)이 셀을 차례로 돌립니다. "
            f"누르기 전에는 아무것도 받지 않고, 처음 누를 때 {FIRST_LOAD}를 받습니다. 셀을 고쳐서 다시 돌릴 수도 있습니다. "
            f'자세한 것은 <a {ext_attrs(guide)}>안내 페이지의 「브라우저에서 돌리기」</a>에 있습니다.{public_note(key)}</p>\n'
            "<p>원본에는 오류를 보여 주는 셀과 미완성 풀이가 있습니다. 「예제로 모두 실행」을 누르면 해당 셀에 수정 예제를 넣고 "
            "채점 셀까지 돌립니다. 이미 고치기를 연 셀은 그대로 둡니다. 셀마다 「원래대로」를 누르면 원본으로 돌아갑니다.</p>\n"
            "<p>코드 셀 아래의 작은 글은 2026-12-15에 학습자의 환경과 같은 판으로 다시 돌린 결과가 저장된 출력과 다를 때만 붙였습니다.</p>\n"
            + set_nav(key, d) + "\n</header>")
    search = (f"{title}. 학습자의 파이썬 실습 노트북을 셀과 저장된 출력 그대로 보여 주고, "
              "누르면 브라우저 안의 Pyodide로 셀을 다시 돌려 봅니다.")
    return document(title, toc, hero + "\n" + "\n".join(body) + "\n" + FOOTER, True, search), needs_all


def cell_places(d: Data, places: list) -> str:
    """Links to cells: [(notebook, [cell, ...]), ...] as '9월 8일 (화) 셀 2, 22'."""
    out = []
    for n, cells in places:
        name = n["label"]
        links = [f'<a {ext_attrs(d.targets.address(n["page"], f"{n['anchor']}-c{i}"))}>'
                 f'{esc(f"{name} 셀 {i}") if k == 0 else i}</a>' for k, i in enumerate(cells)]
        out.append(", ".join(links))
    return " · ".join(out)


def browser_reasons(d: Data) -> dict:
    """{reason: [(notebook, [cell, ...]), ...]} of the cells whose output in the browser differs from the kernel's."""
    out: dict = {}
    for n in d.notebooks:
        cells: dict = {}
        for i, c in n["browser"]["cells"].items():
            if c.get("why"):
                cells.setdefault(c["why"], []).append(int(i))
        for why, idx in cells.items():
            out.setdefault(why, []).append((n, sorted(idx)))
    return out


def count_marks(pages: dict) -> dict:
    """How often each marker of MARKS stands in the cells of the notebook pages."""
    cells = "".join(m for text in pages.values() for m in re.findall(r'<section class="nb".*?</section>', text, re.DOTALL))
    return {k: cells.count(esc(v)) for k, v in MARKS.items()}


def overview_page(d: Data, needs_by_stem: dict, marks: dict) -> str:
    key = "notebooks"
    title = PAGES[0][4]
    env, web = d.kernel["env"], d.browser
    kinds = list(COMPARE_KO)
    totals = {k: sum(n["kernel"]["compare"][k] for n in d.notebooks) for k in kinds}
    web_totals = {k: sum(n["browser"]["compare"].get(k, 0) for n in d.notebooks) for k in kinds}
    code_cells = sum(n["kernel"]["code_cells"] for n in d.notebooks)
    rows = []
    for n in d.notebooks:
        needs = needs_by_stem[n["stem"]]
        cells = n["nb"]["cells"]
        md = sum(1 for c in cells if c["cell_type"] == "markdown")
        code = sum(1 for c in cells if c["cell_type"] == "code")
        need = []
        if needs["input"]:
            need.append(f"입력 {len(needs['input'])}")
        if needs["files"] or needs["modules"]:
            need.append("파일")
        if needs["network"]:
            need.append("네트워크")
        if needs["pictures"]:
            need.append(f"그림 {needs['pictures']}")
        if needs["slow"]:
            need.append("오래 걸림")
        rows.append(f'<tr><td><a {ext_attrs(d.targets.address(n["page"], n["anchor"]))}>{esc(n["label"])}</a></td>'
                    f'<td>{esc(n["topic"] or n["stem"])}</td><td class="n">{md}</td><td class="n">{code}</td>'
                    f'<td class="n">{n["kernel"]["compare"]["same"]}</td>'
                    f'<td class="n">{n["browser"]["compare"].get("same", "")}</td><td>{esc(", ".join(need))}</td></tr>')
    page_rows = "".join(f'<tr><td><a {ext_attrs(d.targets.address(k))}>{esc(s)}</a></td>'
                        f'<td class="n">{sum(1 for n in d.notebooks if n["page"] == k)}</td></tr>'
                        for k, _f, _dt, s, _t in PAGES[1:])
    limits = []
    network = [(n, needs_by_stem[n["stem"]]["network"]) for n in d.notebooks if needs_by_stem[n["stem"]]["network"]]
    if network:
        limits.append("<li>네트워크를 쓰는 셀은 브라우저에서 건너뜁니다. 저장된 출력은 그대로 볼 수 있습니다: "
                      + cell_places(d, network) + "</li>")
    reasons = browser_reasons(d)
    limits += [f"<li>{esc(WHY_KO[w])} {cell_places(d, reasons[w])}</li>" for w in WHY_KO if w in reasons]
    for n in (n for n in d.notebooks if needs_by_stem[n["stem"]]["slow"]):
        limits.append(f'<li><a {ext_attrs(d.targets.address(n["page"], n["anchor"]))}>{esc(n["label"])}</a>의 노트북은 오래 '
                      f"걸립니다({esc(slow_text(n))}). 소수를 10만까지 두 가지 방법으로 찾는 두 셀({cell_places(d, [(n, [1, 2])])})이 "
                      "시간의 대부분을 씁니다. 「실행 준비」를 누른 뒤 보고 싶은 셀만 돌려도 됩니다.</li>")
    masks = ", ".join(f"{name} {marks[k]}곳" for k, name in (
        ("repo_path", "저장소 경로"), ("user_dir", "사용자 폴더"), ("name", "사람 이름"), ("email", "전자우편 주소"),
        ("invite", "초대 링크")) if marks[k])
    pv = PYODIDE
    versions = "".join(f'<tr><td>{name}</td><td>{pv[k]}</td><td>{esc(env[k])}</td></tr>'
                       for name, k in (("Python", "python"), ("NumPy", "numpy"), ("pandas", "pandas"),
                                       ("Matplotlib", "matplotlib"), ("IPython", "ipython")))
    results = "".join(f'<tr><td>{esc(COMPARE_KO[k])}</td><td class="n">{totals[k]}</td>'
                      f'<td class="n">{web_totals[k] if web["notebooks"] else ""}</td></tr>' for k in kinds)
    web_run = (f"<p>{web['made']}에 노트북 {len(web['notebooks'])}개를 모두 브라우저({esc(web['browser'])})에서 처음부터 끝까지 "
               f"돌려 보았습니다. 코드 셀 {code_cells}개 가운데 {web_totals['same']}개의 출력이 저장된 출력과 같습니다. 브라우저에서 "
               "그대로 돌릴 수 없거나, 내 컴퓨터의 Jupyter와 다르게 나오는 셀은 다음과 같습니다. 셀 번호는 노트북의 맨 위 셀을 0으로 "
               "놓고 마크다운 셀까지 센 차례입니다. 페이지의 <code>In [n]</code>에 있는 수는 학습자가 실행한 차례라서 이 번호와 다릅니다. "
               "번호를 누르면 그 셀로 갑니다.</p>\n" if web["notebooks"] else
               "<p>브라우저에서 그대로 돌릴 수 없는 셀은 다음과 같습니다.</p>\n")
    web_note = (f" 브라우저에서는 {web['made']}에 돌려서 {web_totals['same']}개입니다." if web["notebooks"] else "")
    sections = [
        (f'<header class="hero"><p class="eyebrow">파이썬 실습 노트북 · 안내</p>\n<h1>파이썬 실습 노트북</h1>\n'
         f"<p>2026-09-07 첫 수업부터 <a href=\"https://github.com/Kwangseok-Won/sesac\" target=\"_blank\" rel=\"noopener\">실습 저장소(GitHub)</a>에 남은 Jupyter 노트북 {len(d.notebooks)}개를 모았습니다. 10월 29일과 30일, 11월 3일, 6일, 9일, 10일의 노트북 여섯 개는 공개된 저장소에 아직 없고 이 페이지에만 있습니다. "
         "학습자가 남긴 셀과 저장된 출력을 그대로 보여 주고, 노트북마다 브라우저에서 다시 돌려 볼 수 있습니다.</p>\n"
         "<p>노트북은 크기에 맞춰 다섯 페이지에 나눠 실었습니다. 날짜가 있는 노트북은 날짜순으로 세 페이지에, 날짜가 없는 가변 객체 "
         "실습과 실습 문제 노트북은 주제에 따라 두 페이지에 있습니다. 아래 목록에서 노트북 이름을 누르면 그 노트북으로 갑니다.</p>\n"
         + set_nav(key, d) + "\n</header>"),
        ('<section class="block"><h2 id="pages">페이지</h2>\n<div class="tbl"><table><thead><tr><th>페이지</th>'
         f'<th class="n">노트북</th></tr></thead><tbody>{page_rows}</tbody></table></div></section>'),
        ('<section class="block"><h2 id="list">날짜별 목록</h2>\n'
         "<p>「커널」과 「브라우저」는 다시 돌렸을 때 저장된 출력과 같게 나온 코드 셀의 수입니다. 커널은 학습자의 환경과 같은 판의 "
         "Jupyter이고, 브라우저는 이 페이지들의 실행 단추입니다. 출력이 없는 셀은 다시 돌려도 출력이 없으면 같은 것으로 셉니다. "
         "「필요한 것」은 그 노트북을 돌릴 때 챙길 것입니다: input()에 줄 답, "
         "읽거나 쓰는 파일, 네트워크, 저장된 그림.</p>\n"
         '<div class="tbl"><table class="wide"><thead><tr><th>노트북</th><th>주제</th><th class="n">마크다운</th>'
         '<th class="n">코드</th><th class="n">커널</th><th class="n">브라우저</th><th>필요한 것</th></tr></thead><tbody>'
         + "".join(rows) + "</tbody></table></div></section>"),
        ('<section class="block"><h2 id="browser">브라우저에서 돌리기</h2>\n'
         f"<p>노트북 제목 아래의 「처음부터 모두 실행」이나 「실행 준비」를 누르면 Pyodide {pv['version']}을 jsDelivr에서 받아 "
         f"브라우저 안에서 파이썬 {pv['python']}를 돌립니다. Pyodide는 웹어셈블리(WebAssembly)로 옮긴 CPython입니다. "
         f"누르기 전에는 아무것도 받지 않습니다. 처음 누를 때 {FIRST_LOAD}를 받고, NumPy나 pandas, Matplotlib을 쓰는 노트북은 "
         f"{MORE_LOAD}를 더 받습니다. 그다음부터는 브라우저가 저장해 둔 것을 씁니다.{public_note('notebooks')}</p>\n"
         "<ul><li>셀은 Jupyter처럼 IPython으로 돌립니다. 마지막 식의 값은 <code>Out [n]:</code>으로, 오류는 traceback으로, "
         "Matplotlib 그림은 셀 아래에 그림으로 나옵니다.</li>"
         "<li>한 번에 한 노트북만 파이썬 상태를 가집니다. 「실행 준비」와 「처음부터 모두 실행」은 늘 Python을 새로 시작합니다. 앞에서 "
         "만든 변수, 불러온 모듈, 그림의 모양 설정은 남지 않습니다. 새로 시작하는 데 몇 초 걸립니다.</li>"
         "<li>「처음부터 모두 실행」은 오류가 난 셀이 있어도 끝까지 돌립니다.</li>"
         "<li>「예제로 모두 실행」은 원본의 오류와 빈칸을 수정한 예제를 편집 칸에 넣고, 원래 채점 셀까지 돌립니다. 이미 고치기를 연 "
         "셀은 건드리지 않습니다. 「원래대로」로 한 셀을 되돌리고, 새로고침으로 모든 수정을 지울 수 있습니다. "
         "9월 22일은 소수를 찾는 범위를 1,000까지로 줄여 시간을 비교합니다. 9월 23일은 실시간으로 시각을 받는 대신 "
         "저장된 세 시각을 JSON으로 읽습니다.</li>"
         "<li>input()을 쓰는 셀에는 답을 적는 칸이 있습니다. 한 줄에 답 하나를 적습니다. 칸에는 2026-12-15에 다시 돌릴 때 준 답이 "
         "미리 들어 있습니다. 답이 모자라면 셀이 돌다가 셀 아래에서 묻습니다. 도는 셀을 세워 두는 기능(JavaScript Promise "
         "Integration)이 없는 브라우저에서는 그 자리에서 <code>EOFError</code>가 나고 답을 적는 칸이 생깁니다.</li>"
         "<li>준비가 끝나면 코드 셀마다 「실행」과 「고치기」 단추가 나옵니다. 「고치기」를 누르면 셀의 코드를 고칠 수 있습니다. 고치는 칸에서 Shift+Enter나 Ctrl+Enter를 누르면 그 셀이 돕니다. "
         "「처음부터 모두 실행」도 고친 코드로 돕니다. 「원래대로」를 누르면 학습자의 코드로 돌아갑니다. 고친 코드는 새로고침하면 "
         "사라집니다.</li>"
         "<li>오래 도는 셀은 「멈추기」로 멈춥니다. 멈추면 파이썬 상태도 지워지므로 「실행 준비」부터 다시 합니다.</li>"
         "<li>한 셀의 출력은 20만 자까지 보입니다.</li>"
         "<li>노트북이 읽는 파일(docs 폴더의 예제 파일과 src 폴더의 account.py, for_dict.py)은 브라우저 안의 사본에 넣어 둡니다. "
         "셀이 쓴 파일은 그 사본에만 남습니다.</li>"
         "<li>브라우저의 파이썬에서 되지 않는 것이 있습니다: 셸 명령(<code>ls</code> 같은 것)과 <code>%pip</code>, 다른 프로그램 "
         "띄우기(subprocess), 스레드(threading), 네트워크(urlopen), <code>sys.stdin</code>. 셀을 고쳐서 이런 것을 쓰면 오류가 "
         "납니다.</li></ul>\n"
         '<div class="tbl"><table><thead><tr><th>패키지</th><th>브라우저(Pyodide)</th><th>학습자 환경(uv.lock)</th></tr>'
         f"</thead><tbody>{versions}</tbody></table></div>\n"
         + web_run + "<ul>" + "".join(limits) + f"</ul>\n<p>{esc(OTHER_ENGINES)}</p></section>"),
        ('<section class="block"><h2 id="local">내 컴퓨터에서 돌리기</h2>\n'
         "<p>이 사이트의 저장소(GitHub)의 <a href=\"https://github.com/Kwangseok-Won/machine-learning/tree/b9f9e7dd8cfe8112e7b33fe5cbc43b832368af84/self-study/exercise/env\" target=\"_blank\" rel=\"noopener\"><code>self-study/exercise/env</code></a> 폴더가 이 노트북들의 실행 환경입니다. 실습 저장소의 "
         "<code>uv.lock</code>과 같은 판을 고정한 uv 프로젝트이고, Jupyter와 커널(ipykernel)이 들어 있습니다. 그 폴더의 "
         "README.md에 순서가 있습니다. 줄이면 이렇습니다.</p>\n"
         "<ol><li><a href=\"https://github.com/Kwangseok-Won/sesac\" target=\"_blank\" rel=\"noopener\">실습 저장소(GitHub)</a>의 docs와 src 폴더를 빈 폴더에 복사합니다. 노트북은 docs 폴더에 있습니다. 실습 저장소에서 바로 돌리면 "
         "셀이 쓴 파일이 저장소에 남습니다.</li>"
         "<li><code>uv sync</code>로 환경을 만들고, <code>uv run jupyter lab</code>으로 복사한 폴더의 노트북을 엽니다. "
         "JupyterLab의 모두 실행(Run All Cells)은 오류가 난 셀에서 멈춥니다. 그다음 셀을 고르고 Run 메뉴의 "
         "Run Selected Cell and All Below를 누르면 이어서 돕니다.</li>"
         "<li>9월 22일과 9월 29일의 노트북은 맨 앞에 셀을 하나 더해 <code>import sys; sys.path.append(\"../src\")</code>를 먼저 돌립니다.</li>"
         "<li>모든 셀을 차례로 돌려 저장된 출력과 견주려면 <code>uv run python run_notebooks.py</code>를 씁니다. 이 스크립트가 "
         "2026-12-15의 다시 돌리기를 했습니다.</li></ol></section>"),
        ('<section class="block"><h2 id="rerun">다시 돌린 결과</h2>\n'
         f"<p>2026-12-15에 노트북 {len(d.notebooks)}개의 코드 셀 {code_cells}개를 학습자의 환경과 같은 판(Python {esc(env['python'])}, "
         f"IPython {esc(env['ipython'])}, ipykernel {esc(env['ipykernel'])}, NumPy {esc(env['numpy'])}, "
         f"pandas {esc(env['pandas'])}, Matplotlib {esc(env['matplotlib'])})의 Jupyter 커널로 사본에서 다시 돌렸습니다. "
         f"저장된 출력과 같은 셀은 {totals['same']}개입니다."
         f"{web_note}</p>\n"
         f'<div class="tbl"><table><thead><tr><th>결과</th><th class="n">커널</th><th class="n">브라우저</th></tr></thead>'
         f"<tbody>{results}</tbody></table></div>\n"
         "<p>다시 돌린 출력이 저장된 출력과 다른 까닭은 넷입니다. 학습자가 출력을 저장한 뒤에 그 셀이나 위의 셀을 고쳤거나 다른 차례로 돌렸습니다. "
         "input()에 다른 답을 넣었습니다. 시각, 걸린 시간, 난수, id()처럼 실행할 때마다 바뀌는 값이 출력에 있습니다. 작업 폴더의 경로와 파일이 다릅니다. "
         "셀마다의 기록은 이 사이트의 저장소(GitHub)의 <a href=\"https://github.com/Kwangseok-Won/machine-learning/tree/main/self-study/exercise/runs/notebooks\" target=\"_blank\" rel=\"noopener\"><code>self-study/exercise/runs/notebooks</code></a> 폴더에 있습니다.</p></section>"),
        ('<section class="block"><h2 id="privacy">가린 것</h2>\n'
         f"<p>노트북의 셀과 출력에서 개인 정보를 가렸습니다: {esc(masks)}. 노트북을 쓴 사람의 이름, 예제 문장에 있던 실제 사람의 "
         "이름, 학습자의 컴퓨터 경로가 여기에 들어갑니다. 예제로 쓴 전자우편 주소(example.com 따위)와 예제 속 이름(철수, 영희 따위)은 "
         "그대로 두었습니다. 셀의 메타데이터는 싣지 않았습니다.</p>\n"
         f"<p>학습자가 함수의 설명 글(docstring)에 옮겨 적은 프로그래머스 문제 글도 가렸습니다({marks['statement']}곳). 문제는 셀에 있는 주소에서 "
         "볼 수 있습니다.</p></section>"),
        FOOTER,
    ]
    search = ("학습자의 파이썬 실습 노트북 47개의 날짜별 목록과 실행 안내입니다. 노트북 페이지에서 셀과 저장된 출력을 보고 "
              "브라우저 안의 Pyodide로 다시 돌려 봅니다.")
    toc = [("pages", "페이지", "페이지"), ("list", "날짜별 목록", "목록"), ("browser", "브라우저에서 돌리기", "브라우저"),
           ("local", "내 컴퓨터에서 돌리기", "내 컴퓨터"), ("rerun", "다시 돌린 결과", "다시 돌린 결과"),
           ("privacy", "가린 것", "가린 것")]
    return document(title, toc, "\n".join(sections), False, search)


# ------------------------------------------------------------------------------------------------ build
def build(from_pages: bool = False) -> dict:
    global RUNNER_FILES, DATA_FILES
    d = Data(from_pages)
    RUNNER_FILES = d.files
    DATA_FILES = [p for p in d.files if not p.endswith(".py")]
    pages, pictures_by_page, needs_by_stem = {}, {}, {}
    for key, fname, _dates, short, title in PAGES[1:]:
        pictures: list = []
        html_page, needs_all = notebook_page(d, key, title, short, pictures)
        pages[fname] = html_page
        pictures_by_page[key] = pictures
        for n, needs in needs_all:
            needs_by_stem[n["stem"]] = needs
    marks = count_marks(pages)
    pages[PAGES[0][1]] = overview_page(d, needs_by_stem, marks)
    check(d, pages, pictures_by_page)
    return {"data": d, "pages": pages, "pictures": pictures_by_page, "needs": needs_by_stem, "marks": marks}


def check(d: Data, pages: dict, pictures: dict) -> None:
    if len(d.notebooks) != 47:
        PROBLEMS.add(f"{len(d.notebooks)} notebooks, expected 47")
    for fname, text in pages.items():
        size = len(text.encode("utf-8"))
        if size > MAX_BYTES:
            PROBLEMS.add(f"{fname}: {size:,} bytes > {MAX_BYTES:,}")
        for name, pattern in PATH_LEAKS.items():
            for m in re.finditer(pattern, text, re.IGNORECASE):
                PROBLEMS.add(f"{fname}: {name}: {text[max(0, m.start() - 40):m.end() + 20]!r}")
        for m in re.finditer("appdata", text, re.IGNORECASE):  # only below the masked user folder
            if not re.search(r"&lt;사용자 폴더&gt;(\\\\|\\|/)$", text[max(0, m.start() - 40):m.start()]):
                PROBLEMS.add(f"{fname}: AppData outside a masked user folder")
        if G.private_names(text) or mask_names(text) != text:
            PROBLEMS.add(f"{fname}: a private name")
        for m in G.EMAIL.finditer(text):
            if m.group(0) not in ALLOWED_EMAILS:
                PROBLEMS.add(f"{fname}: e-mail address {m.group(0)}")
        if G.INVITE.search(text):
            PROBLEMS.add(f"{fname}: chat invitation")
        # Cells use the notebook runner. Do not add a second editor script or the chapter runner.
        for bad in ("<pre data-lang=", "data-code-src", '<figure class="code">', '<pre class="src'):
            if bad in text:
                PROBLEMS.add(f"{fname}: contains {bad!r}, which would load the chapter editor a second time")
    names = [p.name for ps in pictures.values() for p in ps]
    if len(names) != len(set(names)):
        PROBLEMS.add("picture names repeat")
    if HIGHLIGHT_FALLBACK:
        print("plain (not highlighted):", ", ".join(HIGHLIGHT_FALLBACK))


def main(argv: list) -> int:
    result = build("--from-pages" in argv)
    if "--needs" in argv:
        for n in result["data"].notebooks:
            nd = result["needs"][n["stem"]]
            fed = {k: [a for _p, a in v] for k, v in n["kernel"]["fed"].items()}
            print(f"{n['stem']}: input cells {nd['input']} answers {fed}; files {nd['files']}; modules {nd['modules']}; "
                  f"network {nd['network']}; magic {nd['magic']}; argv {nd['argv']}; cwd {nd['cwd']}; help {nd['help']}; "
                  f"pictures {nd['pictures']}; slow {nd['slow']}")
        return 0
    if PROBLEMS.items:
        for p in PROBLEMS.items:
            print("PROBLEM:", p)
        return 1
    if "--check" not in argv:
        OUT.mkdir(exist_ok=True)
        (OUT / IMG).mkdir(exist_ok=True)
        for fname, text in result["pages"].items():
            (OUT / fname).write_text(text, encoding="utf-8", newline="\n")
        keep = set()
        for key, pics in result["pictures"].items():
            manifest = {}
            for p in pics:
                path = OUT / IMG / p.name
                keep.add(p.name)
                if not path.exists() or path.read_bytes() != p.data:
                    path.write_bytes(p.data)
                manifest[f"{IMG}/{p.name}"] = f"{IMG}/{p.name}"  # relative to out/ (site/build_site.py page_assets)
            (OUT / f"{key}.files.json").write_text(json.dumps(manifest, indent=1) + "\n", encoding="utf-8",
                                                   newline="\n")
        for f in (OUT / IMG).glob("*.png"):
            if f.name not in keep:
                f.unlink()
    sizes = ", ".join(f"{f} {len(t.encode('utf-8')):,}" for f, t in result["pages"].items())
    pics = sum(len(p) for p in result["pictures"].values())
    print(f"written: {sizes}; pictures {pics}" if "--check" not in argv else f"checked: {sizes}")
    print(f"markers in the cells: {result['marks']}")
    print(f"OK: {len(PAGES)} pages, {len(result['data'].notebooks)} notebooks, {pics} pictures")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
