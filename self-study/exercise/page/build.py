"""Build the exercise pages of the site group 시험 대비 from the learner's exercise repository.

python build.py           build and write out/exercise.html (overview) and out/exercise1.html ... (by chapter)
python build.py --check   build in memory and run the checks only

Reads, all read-only:
- SP/exercise/map.json, inventory.json and runs/ (stage ex:map of site-1208b): concepts per chapter, questions,
  deck pages, the learner's items, the verified outputs of every script, test and notebook cell;
- C:/opt/sesac/exercise (EX): the code of src/*.py and tests/*.py and the four practice notebooks, read as they are
  in the working tree (members/, .env and the left-out files are never opened);
- SP/midterm/data/questions.json and sources.json (questions, chapter titles, manuscript paths);
- the site kit's pages.json and anchors.json and the decks' data/<id>.json to check every link target.

The page style, the fold script and the link rules are the midterm pages' (SP/midterm/build.py is imported): a link
to another page of the site is written as that page's address (<site url>#<key>/<anchor>), which build_site.py turns
into a link inside the site, and a slide is written as <span class="lab-deck-ref" data-deck data-deck-page>, which
build_site.py turns into a link to the text-only slide viewer. Stdlib only.
"""

from __future__ import annotations

import ast
import importlib.util
import json
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True

HERE = Path(__file__).resolve().parent
EXD = HERE.parent
SP = EXD.parent
EX = Path("C:/opt/sesac/exercise")
OUT = HERE / "out"
RUNS = EXD / "runs"
MAX_BYTES = 400 * 1024


def _load_midterm():
    spec = importlib.util.spec_from_file_location("midterm_build", SP / "midterm" / "build.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


MB = _load_midterm()
esc, att, ext_attrs = MB.esc, MB.att, MB.ext_attrs

# key, file, chapters, short title (set navigation), page title
PAGES = [
    ("exercise", "exercise.html", None, "실습 안내", "실습 저장소로 시험 대비: 안내와 장별 지도"),
    ("exercise1", "exercise1.html", ["1.1", "1.2", "1.3", "1.4", "1.5"], "실습 1권 1~5장",
     "실습 저장소로 시험 대비 1: 1권 1~5장"),
    ("exercise2", "exercise2.html", ["1.6", "1.7", "1.8", "1.9"], "실습 1권 6~9장",
     "실습 저장소로 시험 대비 2: 1권 6~9장"),
    ("exercise3", "exercise3.html", ["1.10", "1.11", "1.12", "1.13", "1.14", "1.15", "1.16", "1.17", "1.18",
                                     "1.19", "1.20", "2.4", "2.5", "3.13", "none"],
     "실습 1권 10~20장과 그 밖", "실습 저장소로 시험 대비 3: 1권 10~20장, 2권, 책 밖의 주제"),
]
CHAPTER_PAGES = PAGES[1:]
H1 = {"exercise1": "1권 1~5장의 실습", "exercise2": "1권 6~9장의 실습", "exercise3": "1권 10~20장과 그 밖의 실습"}
ALL_CHAPTERS = [c for p in CHAPTER_PAGES for c in p[2]]

# Deck pages that the first-line titles of ex:map missed, found by reading the deck text (decks/data/<id>.json).
DECK_EXTRA = {
    "c03_identity": {"py3": [(44, 44)]},       # 식별 연산자
    "c10_lambda_map": {"py6": [(94, 96)]},     # lambda, 익명함수
    "c06_copy": {"py4": [(41, 41)]},           # Dictionary: mutable한 객체의 복사
}
PRACTICE_NAMES = {"01": "자료형과 제어문 1", "02": "자료형과 제어문 2", "03": "함수 1", "04": "함수 2"}
# Display only: the scratch folder of the runs is shortened in tracebacks.
SCRATCH_PATH = re.compile(r"[A-Z]:(\\\\|\\)Users\1[^\n\"']*?\1(src|tests)\1")
# Display only: the folder of the learner's repository, where a file holds output that was pasted into it. The pages are
# public since 2026-12-22.
OWN_FOLDER = re.compile(r"[A-Z]:(\\\\|\\|/)opt\1sesac\1exercise\1")


class Problems:
    def __init__(self):
        self.items: list[str] = []

    def add(self, what: str) -> None:
        self.items.append(what)


PROBLEMS = Problems()


# ------------------------------------------------------------------------------------------------ reading
def read_text(path: Path) -> str:
    text = path.read_bytes().decode("utf-8")
    return text.removeprefix("\ufeff").replace("\r\n", "\n")


def shorten(text: str) -> str:
    return SCRATCH_PATH.sub(lambda m: "<사본>" + m.group(1) + m.group(2) + m.group(1), text)


def own_folder(text: str) -> str:
    return OWN_FOLDER.sub(lambda m: "<저장소>" + m.group(1), text)


def parse_script_run(path: Path) -> dict:
    """runs/scripts/*.txt and runs/tests/*.txt: header lines, then ## stdout and ## stderr (scripts) or the runner's
    report (tests)."""
    head, sections, cur = {}, {}, None
    for line in read_text(path).split("\n"):
        m = re.fullmatch(r"# (stdin|exit|mode|run): (.*)", line)
        if cur is None and m:
            head[m.group(1)] = m.group(2)
            continue
        if cur is None and line.startswith("# "):
            continue
        sm = re.fullmatch(r"## (stdout|stderr)", line)
        if sm:
            cur = sm.group(1)
            sections[cur] = []
            continue
        if cur is None:
            cur = "report"
            sections[cur] = []
        sections[cur].append(line)
    out = {k: shorten("\n".join(v).strip("\n")) for k, v in sections.items()}
    out["head"] = head
    return out


def parse_notebook_run(path: Path) -> dict:
    """runs/notebooks/<stem>.txt: per code cell its status, the saved output and this run's output. A cell may also
    have a part '### kernel compare=<...> why=<...>' (the kernel run of env/run_notebooks.py, 2026-12-15): its
    comparison and reason go to "kernel", its text to "kernel_now"."""
    cells: dict = {}
    cur, part = None, None
    for line in read_text(path).split("\n"):
        m = re.match(r"## cell (\d+) \[(\w+)\] compare=(.*?)(?: error=(.*))?$", line)
        if m:
            cur = {"status": m.group(2), "compare": m.group(3), "error": m.group(4), "saved": [], "now": []}
            cells[int(m.group(1))] = cur
            part = None
            continue
        if cur is not None and line in ("### saved", "### now"):
            part = line[4:]
            continue
        k = re.fullmatch(r"### kernel compare=(.*) why=(\w+)", line)
        if cur is not None and k:
            cur["kernel"] = {"compare": k.group(1), "why": k.group(2)}
            cur["kernel_now"] = []
            part = "kernel_now"
            continue
        if cur is not None and part:
            cur[part].append(line)
    for c in cells.values():
        for key in ("saved", "now", "kernel_now"):
            if key in c:
                c[key] = shorten("\n".join(c[key]).strip("\n"))
    return cells


def load_notebook(rel: str) -> list:
    nb = json.loads(read_text(EX / rel))
    return [{"type": c["cell_type"], "source": "".join(c["source"]).replace("\r\n", "\n")} for c in nb["cells"]]


# ------------------------------------------------------------------------------------------------ Markdown
def inline_md(text: str) -> str:
    """`code` and **bold**; everything else is escaped text."""
    out = []
    for i, part in enumerate(re.split(r"(`[^`]*`)", text)):
        if i % 2:
            out.append(f"<code>{esc(part[1:-1])}</code>")
        else:
            out.append(re.sub(r"\*\*(?=\S)(.+?)(?<=\S)\*\*", lambda m: f"<strong>{m.group(1)}</strong>", esc(part)))
    return "".join(out)


def render_md(src: str, skip_heading: bool = True) -> str:
    """The Markdown of a practice statement: paragraphs, lists, tables, fenced code, headings and the notebooks'
    <details><summary>힌트 보기</summary> folds. Any other HTML in the text is shown as text."""
    lines = src.split("\n")
    if skip_heading and lines and lines[0].startswith("#"):
        lines = lines[1:]
    out: list[str] = []
    para: list[str] = []
    list_tag = None
    open_details = 0
    i = 0

    def flush():
        nonlocal list_tag
        if para:
            out.append("<p>" + "<br>".join(inline_md(t) for t in para) + "</p>")
            para.clear()
        if list_tag:
            out.append(f"</{list_tag}>")
            list_tag = None

    while i < len(lines):
        t = lines[i]
        s = t.strip()
        if s == "<details>":
            flush()
            out.append('<details class="hint">')
            open_details += 1
        elif re.fullmatch(r"<summary>(.*)</summary>", s):
            flush()
            out.append(f"<summary>{inline_md(re.fullmatch(r'<summary>(.*)</summary>', s).group(1))}</summary>")
        elif s == "</details>":
            flush()
            if open_details:
                out.append("</details>")
                open_details -= 1
        elif s.startswith("```"):
            flush()
            body = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                body.append(lines[i])
                i += 1
            out.append(f'<pre><code>{esc(chr(10).join(body))}</code></pre>')
        elif s.startswith("|"):
            flush()
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                if not all(re.fullmatch(r":?-+:?", c) for c in cells if c):
                    rows.append(cells)
                i += 1
            i -= 1
            head, body = rows[0], rows[1:]
            out.append('<div class="tbl"><table><thead><tr>' + "".join(f"<th>{inline_md(c)}</th>" for c in head)
                       + "</tr></thead><tbody>" + "".join(
                           "<tr>" + "".join(f"<td>{inline_md(c)}</td>" for c in r) + "</tr>" for r in body)
                       + "</tbody></table></div>")
        elif re.fullmatch(r"-{3,}", s):
            flush()
        elif re.match(r"#{1,6} ", s):
            flush()
            out.append(f'<p class="mdh">{inline_md(s.lstrip("#").strip())}</p>')
        elif re.match(r"(?:[-*]|\d+\.) ", s):
            m = re.match(r"(?:([-*])|\d+\.) (.*)", s)
            tag = "ul" if m.group(1) else "ol"
            if para:
                out.append("<p>" + "<br>".join(inline_md(x) for x in para) + "</p>")
                para.clear()
            if list_tag != tag:
                if list_tag:
                    out.append(f"</{list_tag}>")
                out.append(f"<{tag}>")
                list_tag = tag
            out.append(f"<li>{inline_md(m.group(2))}</li>")
        elif not s:
            flush()
        else:
            if list_tag and t.startswith((" ", "\t")):
                out[-1] = out[-1][:-5] + "<br>" + inline_md(s) + "</li>"
            else:
                if list_tag:
                    out.append(f"</{list_tag}>")
                    list_tag = None
                para.append(s)
        i += 1
    flush()
    out.extend("</details>" for _ in range(open_details))
    return "\n".join(out)


# ------------------------------------------------------------------------------------------------ data
class Data:
    def __init__(self):
        self.map = json.loads(read_text(EXD / "map.json"))
        self.inventory = json.loads(read_text(EXD / "inventory.json"))
        self.status = json.loads(read_text(RUNS / "status.json"))
        q = json.loads(read_text(SP / "midterm" / "data" / "questions.json"))
        self.questions = {int(x["n"]): x for x in q["questions"]}
        self.sources = json.loads(read_text(SP / "midterm" / "data" / "sources.json"))
        self.book_titles = {(b["vol"], c["n"]): c["title"] for b in self.sources["books"] for c in b["chapters"]}
        self.targets = MB.Targets()
        self.deck_records = {}
        for f in (SP / "decks" / "data").glob("*.json"):
            if f.stem not in ("covers", "search", "git"):
                self.deck_records[f.stem] = json.loads(read_text(f))
            elif f.stem == "git":
                self.deck_records["git"] = json.loads(read_text(f))
        self.practice = {p["id"]: p for p in self.map["practice"]}
        self.notebook_runs: dict = {}
        self.notebook_cells: dict = {}
        self.concept_chapter = {k["key"]: ch for ch, c in self.map["chapters"].items() for k in c["concepts"]}
        self.split_practice()

    def nb_run(self, rel: str) -> dict:
        stem = Path(rel).stem
        if stem not in self.notebook_runs:
            self.notebook_runs[stem] = parse_notebook_run(RUNS / "notebooks" / f"{stem}.txt")
        return self.notebook_runs[stem]

    def nb_cells(self, rel: str) -> list:
        if rel not in self.notebook_cells:
            self.notebook_cells[rel] = load_notebook(rel)
        return self.notebook_cells[rel]

    def split_practice(self):
        """The solution and grading cells of every practice problem, taken again from the notebook: the code cells
        after the statement up to the next problem; the last one with an assert is the grading cell."""
        self.split_notes = []
        by_nb: dict = {}
        for p in self.practice.values():
            by_nb.setdefault(p["notebook"], []).append(p)
        for rel, ps in by_nb.items():
            cells = self.nb_cells(rel)
            run = self.nb_run(rel)
            ps.sort(key=lambda p: p["statement_cell"])
            for j, p in enumerate(ps):
                end = ps[j + 1]["statement_cell"] if j + 1 < len(ps) else len(cells)
                code = [i for i in range(p["statement_cell"] + 1, end) if cells[i]["type"] == "code"]
                graded = [i for i in code if re.search(r"^\s*assert ", cells[i]["source"], re.MULTILINE)]
                if not graded:
                    PROBLEMS.add(f"{p['id']}: no grading cell after cell {p['statement_cell']}")
                    continue
                g = graded[-1]
                sols = [i for i in code if i < g]
                if sols != p["solution_cells"] or g != p["grading_cell"]:
                    self.split_notes.append(f"{p['id']}: map.json solution {p['solution_cells']} grading "
                                            f"{p['grading_cell']}, notebook solution {sols} grading {g}")
                p["sol"], p["grade"] = sols, g
                r = run.get(g)
                p["pass"] = bool(r and r["status"] == "ok" and "통과" in r["now"])
                p["fail_line"] = (r["error"] if r and r["error"] else ("채점 셀이 실행되지 않았습니다" if not r else ""))
                p["blank"] = any(re.search(r"=\s*\.\.\.\s*(#.*)?$", cells[i]["source"], re.MULTILINE) for i in sols)


# ------------------------------------------------------------------------------------------------ page parts
def anchor_of(item: str) -> str:
    if item.startswith("src/"):
        return "s-" + re.sub(r"[^A-Za-z0-9]+", "-", Path(item).stem).strip("-").lower()
    if item.startswith("tests/"):
        return "t-" + re.sub(r"[^A-Za-z0-9]+", "-", Path(item).stem).strip("-").lower()
    return item


def chapter_id(ch: str) -> str:
    return "c-none" if ch == "none" else "c" + ch.replace(".", "-")


def chapter_heading(ch: str, d: Data) -> tuple[str, str]:
    if ch == "none":
        return "책 밖", "책 밖의 주제"
    vol, n = (int(x) for x in ch.split("."))
    if (vol, n) == (3, 13):
        return "3권 13장", "경로 계획 (시험 범위 밖)"
    return f"{vol}권 {n}장", d.book_titles[(vol, n)]


def short_q(d: Data, n: int) -> str:
    q = d.questions[n]
    if q.get("code"):
        first = next((ln for ln in q["code"].split("\n") if ln.strip()), "")
        text = first.strip()
        return '<code class="pdf">' + esc(text[:38] + ("…" if len(text) > 38 else "")) + "</code>"
    stem = q["stem"].replace("\n", " ")
    return '<span class="pdf">' + esc(stem[:46] + ("…" if len(stem) > 46 else "")) + "</span>"


def q_page(n: int) -> str:
    return "midterm1" if n <= 60 else "midterm2" if n <= 120 else "midterm3" if n <= 180 else (
        "midterm4" if n <= 240 else "midterm5")


def q_link(d: Data, n: int, label: str | None = None) -> str:
    key = q_page(n)
    err = d.targets.site_ok(key, f"q{n}")
    if err:
        PROBLEMS.add(f"question {n}: {err}")
    return f'<a {ext_attrs(d.targets.address(key, f"q{n}"))}>{label or f"{n}번"}</a>'


def deck_ref(d: Data, deck: str, a: int, b: int) -> str:
    rec = d.deck_records.get(deck)
    if not rec or deck not in d.targets.decks:
        PROBLEMS.add(f"deck {deck} has no viewer in the site")
        return ""
    if not 1 <= a <= b <= rec["page_count"]:
        PROBLEMS.add(f"deck {deck} pages {a}-{b} outside 1-{rec['page_count']}")
    rng = f"{a}쪽" if a == b else f"{a}~{b}쪽"
    return (f'<span class="lab-deck-ref" data-deck="{att(deck)}" data-deck-page="{a}">'
            f'{esc(rec["short"])} {rng}</span>')


def concept_decks(d: Data, concept: dict) -> list:
    refs = []
    for deck, (a, b) in concept["deck_pages"].items():
        refs.append((deck, a, b))
    for deck, ranges in DECK_EXTRA.get(concept["key"], {}).items():
        refs.extend((deck, a, b) for a, b in ranges)
    return refs


def merge_ranges(ranges: list) -> list:
    """Page ranges of one deck as a sorted union (overlapping or touching ranges joined)."""
    out: list = []
    for a, b in sorted(ranges):
        if out and a <= out[-1][1] + 1:
            out[-1] = (out[-1][0], max(out[-1][1], b))
        else:
            out.append((a, b))
    return out


def badge(ok: bool | None, text: str) -> str:
    cls = "v-ok" if ok else ("v-fix" if ok is None else "v-key")
    return f'<span class="badge {cls}">{esc(text)}</span>'


def pre(text: str, cls: str = "") -> str:
    return f'<pre{f" class={chr(34)}{cls}{chr(34)}" if cls else ""}><code>{esc(text)}</code></pre>'


# Output lines that the script itself did not print
# (checked 2026-12-08 with Python 3.14.10 and -X importtime).
_SHADOW = (
    "모듈을 찾는 첫 자리(<code>sys.path[0]</code>)는 실행한 스크립트의 "
    "폴더입니다. 그래서 <code>import copy</code>는 표준 모듈 대신 "
    "이름이 같은 <code>src/copy.py</code>를 찾아 실행하고, 그 파일의 "
    "<code>print</code> 두 줄이 찍힙니다. 표준 모듈과 같은 이름으로 "
    "파일을 만들지 않으면 생기지 않습니다.")
_COPY = (
    "<code>[1, 2, 3]</code>과 <code>[1, 2, 3, 4]</code>는 같은 폴더의 "
    "<code>src/copy.py</code>가 찍은 줄입니다. ")
_CHAIN = (
    "<code>traceback</code>, <code>_colorize</code>, "
    "<code>dataclasses</code>를 차례로 불러오고, "
    "<code>dataclasses</code>가 <code>copy</code>를 불러옵니다. ")
SCRIPT_NOTES = {
    "src/search.py": (
        "출력 끝의 " + _COPY
        + "파이썬 3.14는 오류 메시지를 찍으려고 " + _CHAIN + _SHADOW),
    "src/py-lab04c-tuple.py": (
        "출력 끝의 " + _COPY
        + "마지막 검사의 <code>AssertionError</code>를 찍으려고 "
        + "파이썬 3.14가 " + _CHAIN + _SHADOW),
    "src/map_filter.py": (
        "<code>help(map)</code>의 설명 바로 앞에 찍힌 " + _COPY
        + "<code>help()</code>가 <code>pydoc</code>을 불러오고, 그 안에서 "
        "<code>_colorize</code>, <code>dataclasses</code>를 거쳐 "
        "<code>copy</code>를 불러옵니다. " + _SHADOW),
    "src/py-mini04-roster.py": (
        "출력의 처음 세 줄은 <code>src/solution.py</code>가 찍은 것입니다. "
        "첫 줄의 <code>from solution import sorted_scores</code>는 "
        "<code>solution.py</code>를 처음부터 끝까지 실행한 뒤에 이름을 "
        "가져오고, 그 파일은 맨 바깥에서 <code>print</code>를 세 번 "
        "합니다. 불러와 쓸 파일의 실행 코드는 "
        "<code>if __name__ == \"__main__\":</code> 아래에 두면 불러올 때 "
        "실행되지 않습니다."),
}


def render_script(d: Data, item: str) -> str:
    st = d.status[item]
    code = own_folder(read_text(EX / item))
    if item.startswith("src/"):
        run = parse_script_run(RUNS / "scripts" / (item.replace("/", "__") + ".txt"))
        stdin = ast.literal_eval(run["head"].get("stdin", "None"))
        ok = st["status"] == "ok"
        label = "정상 종료" if ok else f"오류로 끝남 (종료 코드 {st['exit']})"
        body = [pre(code)]
        if stdin:
            body.append('<p class="lab">표준 입력으로 준 값</p>' + pre(stdin.rstrip("\n")))
        body.append('<p class="lab">출력</p>' + pre(run.get("stdout") or "(출력 없음)", "out"))
        if run.get("stderr"):
            body.append('<p class="lab">오류 출력</p>' + pre(run["stderr"], "out err"))
        if item in SCRIPT_NOTES:
            body.append(f'<p class="note">{SCRIPT_NOTES[item]}</p>')
        kind = "스크립트"
    else:
        run = parse_script_run(RUNS / "tests" / (Path(item).stem + ".txt"))
        ok = st["status"] == "ok" and "failed=0 errors=0" in (st.get("summary") or "failed=0 errors=0")
        report = run.get("report", "")
        report = "\n".join(ln for ln in report.split("\n") if not ln.startswith("NOTE pytest is not installed"))
        label = "통과" if ok else "실패나 오류가 있음"
        body = [pre(code), '<p class="lab">대용 실행기로 돌린 결과</p>' + pre(report.strip() or "(출력 없음)", "out")]
        kind = "테스트"
    return (f'<details class="sol item" id="{anchor_of(item)}"><summary><span class="kind">{kind}</span> '
            f'<code>{esc(item)}</code> {badge(ok, label)}</summary>\n<div class="sol-body">'
            + "\n".join(body) + "</div></details>")


def practice_heading(src: str) -> str:
    first = src.split("\n", 1)[0]
    m = re.match(r"#+\s*((?:문제|도전)\s*[\w-]+)", first)
    return m.group(1) if m else ""


def render_practice(d: Data, p: dict, here_chapter: str) -> str:
    cells = d.nb_cells(p["notebook"])
    run = d.nb_run(p["notebook"])
    nb_no = re.search(r"py-practice-(\d\d)", p["notebook"]).group(1)
    stmt_src = cells[p["statement_cell"]]["source"]
    number = practice_heading(stmt_src)
    qs = p.get("questions", [])
    meta = [f"실습 노트북 {nb_no} ({PRACTICE_NAMES[nb_no]})", esc(p["part"].split(" · ")[0]) if p["part"] else "",
            f"{p['minutes']}분" if p.get("minutes") else ""]
    tag = " · ".join(x for x in meta if x)
    body = []
    for i in p["sol"]:
        body.append(f'<p class="lab">내 풀이 <span>노트북 셀 {i}</span></p>' + pre(cells[i]["source"]))
        r = run.get(i)
        if r:
            out = r["now"] or "(출력 없음)"
            if r["status"] != "ok":
                out = (r["now"] or "") + ("\n" if r["now"] else "") + (r["error"] or "")
            body.append('<p class="lab">출력</p>' + pre(out.strip("\n"), "out" + ("" if r["status"] == "ok" else " err")))
    if not p["sol"]:
        body.append('<p class="note">풀이 셀이 따로 없습니다.</p>')
    g = p["grade"]
    body.append(f'<p class="lab">채점 셀 <span>노트북 셀 {g}</span></p>' + pre(cells[g]["source"]))
    r = run.get(g)
    gout = (r["now"] if r and r["status"] == "ok" else ((r["error"] if r else "") or "")) or "(출력 없음)"
    body.append('<p class="lab">채점 결과</p>' + pre(gout, "out" + ("" if p["pass"] else " err")))
    if p["pass"]:
        state = badge(True, "통과")
    elif p["blank"]:
        state = badge(None, "답 자리가 비어 있음")
    else:
        state = badge(False, "채점 셀 실패")
    qline = ""
    if qs:
        qline = '<p class="where">이어지는 예상문제: ' + ", ".join(q_link(d, n) for n in qs) + "</p>"
    return (f'<article class="q pr" id="{att(p["id"])}">\n<div class="qh"><h3>{esc(number)} <span class="src">{esc(p["title"])}</span></h3>'
            f'<span class="tag">{tag}</span></div>\n'
            f'<div class="stmt">{render_md(stmt_src)}</div>\n'
            + qline
            + f'\n<details class="sol"><summary>내 풀이와 출력 {state}</summary>\n<div class="sol-body">'
            + "\n".join(body) + "</div></details>\n</article>")


class Placement:
    """Where every script, test and practice problem is shown in full: the first place in chapter order (for a
    practice problem: the first of its own concepts)."""

    def __init__(self, d: Data):
        self.where: dict = {}
        for page in CHAPTER_PAGES:
            for ch in page[2]:
                for c in d.map["chapters"].get(ch, {"concepts": []})["concepts"]:
                    for item in c["items"]:
                        if item.startswith(("src/", "tests/")) and item not in self.where:
                            self.where[item] = (page[0], ch, c["key"])
        for pid, p in d.practice.items():
            key = p["concepts"][0] if p.get("concepts") else None
            ch = d.concept_chapter.get(key)
            page = next((pg[0] for pg in CHAPTER_PAGES if ch in pg[2]), None)
            if not page:
                PROBLEMS.add(f"practice {pid} has no chapter")
                continue
            self.where[pid] = (page, ch, key)

    def link(self, d: Data, item: str, here: str, label: str) -> str:
        page, ch, _key = self.where[item]
        anchor = anchor_of(item)
        if page == here:
            return f'<a href="#{att(anchor)}">{label}</a>'
        return f'<a {ext_attrs(d.targets.address(page, anchor))}>{label}</a>'


def notebook_topic(d: Data, stem: str) -> str:
    info = d.map["notebooks"].get(stem)
    if info:
        return info["topic"]
    count = sum(1 for p in d.map["programmers"] for w in p["where"] if w.split("#")[0] == f"docs/{stem}.ipynb")
    return f"프로그래머스 풀이 {count}문제" if count else "주제 기록 없음"


def render_concept(d: Data, c: dict, ch: str, here: str, place: Placement) -> str:
    parts = [f'<h3 class="concept" id="k-{att(c["key"].replace("_", "-"))}">{esc(c["label"])}</h3>']
    own = {n for n in c["questions"] if chapter_of_q(d, n) == ch}
    if c["questions"]:
        parts.append('<p class="where"><span class="lab">예상문제</span> ' + ", ".join(
            q_link(d, n) + ("" if n in own else f' <span class="small">({chapter_label_q(d, n)})</span>')
            for n in c["questions"]) + "</p>")
    refs = [deck_ref(d, deck, a, b) for deck, a, b in concept_decks(d, c)]
    if refs:
        parts.append('<p class="where"><span class="lab">교안</span> ' + ", ".join(r for r in refs if r) + "</p>")
    nbs = [i for i in c["items"] if i.startswith("docs/") and i.endswith(".ipynb")]
    if nbs:
        parts.append('<p class="where"><span class="lab">수업 노트북</span> ' + "; ".join(
            f"{esc(Path(i).stem)} ({esc(notebook_topic(d, Path(i).stem))})" for i in nbs) + "</p>")
    shown, linked = [], []
    for item in c["items"]:
        if item.startswith(("src/", "tests/")):
            page, wch, key = place.where[item]
            if (page, wch, key) == (here, ch, c["key"]):
                shown.append(render_script(d, item))
            else:
                linked.append(place.link(d, item, here, f"<code>{esc(item)}</code>"))
    practice_here, practice_linked = [], []
    for pid, p in d.practice.items():
        if c["key"] not in p.get("concepts", []):
            continue
        if place.where.get(pid) == (here, ch, c["key"]):
            practice_here.append(render_practice(d, p, ch))
        else:
            practice_linked.append(place.link(d, pid, here, f'{esc(p["id"])} <span class="src">{esc(p["title"])}</span>'))
    if shown:
        parts.append('<div class="items">' + "\n".join(shown) + "</div>")
    if linked:
        parts.append('<p class="where"><span class="lab">다른 곳에 실은 코드</span> ' + ", ".join(linked) + "</p>")
    if practice_here:
        parts.append("\n".join(practice_here))
    if practice_linked:
        parts.append('<p class="where"><span class="lab">함께 풀 실습 문제</span> ' + ", ".join(practice_linked)
                     + "</p>")
    if not (shown or linked or practice_here or practice_linked or nbs):
        parts.append('<p class="note">실습 저장소에는 이 개념의 코드나 실습 문제가 없습니다.</p>')
    return '<div class="concept-block">' + "\n".join(parts) + "</div>"


def chapter_of_q(d: Data, n: int) -> str:
    q = d.questions[n]
    return f"{int(q['book'])}.{int(q['chapter'])}"


def chapter_label_q(d: Data, n: int) -> str:
    q = d.questions[n]
    return f"{int(q['book'])}권 {int(q['chapter'])}장"


def chapter_questions(d: Data, ch: str) -> list:
    if ch == "none" or ch == "3.13":
        return []
    vol, n = (int(x) for x in ch.split("."))
    if vol == 1:
        return [k for k, q in sorted(d.questions.items()) if int(q["book"]) == 1 and int(q["chapter"]) == n]
    return list(d.map["chapters"].get(ch, {}).get("questions", []))


def midterm_section_links(d: Data, ch: str) -> str:
    if ch in ("none", "3.13"):
        return ""
    vol, n = (int(x) for x in ch.split("."))
    out = []
    for key in ("midterm1", "midterm2", "midterm3"):
        if not d.targets.site_ok(key, f"c{vol}-{n}"):
            out.append(f'<a {ext_attrs(d.targets.address(key, f"c{vol}-{n}"))}>'
                       f'{esc(d.targets.by_key[key]["label"])}의 이 장</a>')
    return ", ".join(out)


def render_chapter(d: Data, ch: str, here: str, place: Placement) -> tuple[str, tuple]:
    head, title = chapter_heading(ch, d)
    cid = chapter_id(ch)
    qs = chapter_questions(d, ch)
    where = []
    if ch not in ("none", "3.13"):
        vol, n = (int(x) for x in ch.split("."))
        book = d.targets.books.get((vol, n))
        if book:
            where.append(f'<a {ext_attrs(MB.BOOK_REPO + book["path"])}>원고 {n}장</a>')
        ms = midterm_section_links(d, ch)
        if ms:
            where.append(ms)
    out = [f'<section class="chapter"><h2 id="{cid}"><span class="num">{esc(head)}</span>{esc(title)}</h2>']
    if where:
        out.append('<p class="where">' + " · ".join(where) + "</p>")
    if ch == "3.13":
        out.append("<p>7.알고리즘 교안의 끝(트리와 최단 경로, A* 알고리즘)과 학습자의 <code>a_star.py</code>는 중간고사 범위 밖입니다. "
                   "3권 13장(경로 계획)의 격자 탐색과 이어지므로 여기에 따로 모았습니다. 13장 교안 보충판의 17차시는 같은 A*를 "
                   "격자 지도에서 다익스트라와 비교합니다: " + deck_ref(d, "path2", 39, 47) + ".</p>")
    if ch == "none":
        out.append("<p>책의 장과 짝이 없는 실습입니다. 정렬 알고리즘, 입력을 받아 푸는 연습 문제, 리눅스 셸 실습, Git 사용법입니다.</p>")
    if qs:
        lis = "".join(f"<li>{q_link(d, n)} {short_q(d, n)}</li>" for n in qs)
        out.append(f'<p class="lab qhead">이 장의 예상문제 {len(qs)}문항</p><ul class="qlist">{lis}</ul>')
    concepts = d.map["chapters"].get(ch, {}).get("concepts", [])
    if not concepts:
        out.append('<p class="note">실습 저장소에는 이 장의 코드, 노트북, 실습 문제가 없습니다. 예상문제의 풀이와 원고로 공부합니다.</p>')
    for c in concepts:
        out.append(render_concept(d, c, ch, here, place))
    out.append("</section>")
    toc_label = f'{esc(head)} {esc(MB.short_title(title))}' if ch != "none" else "책 밖의 주제"
    short = head if ch != "none" else "책 밖"
    return "\n".join(out), (cid, toc_label, short)


EXTRA_CSS = r"""
.concept-block{margin:22px 0 6px}
h3.concept{font-size:var(--t-lg);margin:22px 0 6px;scroll-margin-top:70px}
.where .lab{margin-right:6px}
.small{font-size:var(--t-xs);color:var(--ink-2)}
.note{color:var(--ink-2);font-size:var(--t-sm)}
.qhead{margin:12px 0 4px}
ul.qlist{list-style:none;padding:0;margin:4px 0 10px;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:2px 18px;font-size:var(--t-sm);max-width:none}
ul.qlist li{max-width:none;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
@media (max-width:640px){ul.qlist{grid-template-columns:minmax(0,1fr)}ul.qlist li{white-space:normal}}
.items{display:flex;flex-direction:column;gap:6px;margin:8px 0}
details.item{background:var(--sheet);border:1px solid var(--rule);border-radius:8px;padding:2px 12px;margin:0;scroll-margin-top:70px}
details.item>summary{width:auto;padding:6px 0;color:var(--ink);font-weight:400}
details.item .kind{font-size:var(--t-xs);color:var(--ink-2);margin-right:4px}
pre.err{border-left:3px solid var(--bad)}
article.pr .stmt{font-size:var(--t-sm)}
article.pr .stmt p,article.pr .stmt li{max-width:none}
article.pr .stmt ul,article.pr .stmt ol{padding-left:22px}
article.pr .stmt .mdh{font-weight:600}
details.hint{margin:6px 0;font-size:var(--t-sm)}
details.hint>summary{cursor:pointer;color:var(--accent)}
.sol-body .lab{display:block;margin-top:10px}
td.n,th.n{text-align:right;font-variant-numeric:tabular-nums}
table.wide td,table.wide th{padding:4px 8px}
table.map td:first-child{white-space:nowrap}
"""


def document(title: str, toc: list, main_html: str) -> str:
    html = MB.document(title, toc, main_html)
    if "</style>" not in html:
        raise SystemExit("midterm document has no style element")
    html = html.replace("</style>", EXTRA_CSS + "</style>", 1)
    # These pages have no formulas: drop MathJax (its config and loader) from the shared head.
    html = re.sub(r"<script>\nwindow\.MathJax = .*?</script>\n<script src=\"https://cdnjs[^\"]*mathjax[^\"]*\" async></script>\n",
                  "", html, count=1, flags=re.DOTALL)
    return html


def set_nav(here: str, d: Data) -> str:
    items = []
    for key, _f, _c, short, _t in PAGES:
        if key == here:
            items.append(f'<li><span class="here" aria-current="page">{esc(short)}</span></li>')
        else:
            items.append(f'<li><a {ext_attrs(d.targets.address(key))}>{esc(short)}</a></li>')
    items.append(f'<li><a {ext_attrs(d.targets.address("midterm"))}>예상문제 안내와 정답표</a></li>')
    return f'<nav class="set" aria-label="실습 저장소 페이지"><ul>{"".join(items)}</ul></nav>'


FOOTER = ("<footer><p>2026-12-08 작성. 코드, 테스트, 실습 노트북은 학습자의 실습 저장소에서 작업 트리 그대로 옮겼습니다. "
          "출력은 2026-12-08에 그 사본을 Python 3.14.10으로 다시 돌려 얻은 것입니다. 출력과 오류 메시지에 찍힌 임시 폴더 경로는 "
          "<code>&lt;사본&gt;</code>으로, 코드에 적힌 저장소 폴더는 <code>&lt;저장소&gt;</code>로 줄였습니다. 실습 노트북의 문제 글과 채점 셀, 교안은 강사의 수업 자료이고, 이 사이트에는 "
          "학습자의 공부용 사본으로 들어 있습니다. 교재는 「파이썬 완전 백과사전」이고, 원고(CC BY-NC-SA 4.0)는 github.com/playideas/python-book에서 읽습니다.</p></footer>")


def chapter_page(d: Data, key: str, chapters: list, short: str, title: str, place: Placement) -> str:
    toc, body = [], []
    for ch in chapters:
        html, entry = render_chapter(d, ch, key, place)
        body.append(html)
        toc.append(entry)
    hero = (f'<header class="hero"><p class="eyebrow">실습 저장소로 시험 대비 · {esc(short)}</p>\n<h1>{esc(H1[key])}</h1>\n'
            "<p>장마다 이 장의 예상문제, 개념별 교안 쪽, 수업 노트북의 주제, 학습자가 쓴 스크립트와 테스트, 실습 문제를 모았습니다. "
            "실습 문제는 문제를 먼저 읽고 직접 풀어 본 뒤 「내 풀이와 출력」을 폅니다. 스크립트와 테스트는 이름을 누르면 코드와 출력이 펴집니다.</p>\n"
            "<p>출력은 모두 2026-12-08에 사본에서 다시 돌린 결과입니다. 시각이나 난수를 쓰는 코드는 돌릴 때마다 출력이 다릅니다.</p>\n"
            + set_nav(key, d)
            + '\n<div class="tools"><button type="button" data-fold="open">풀이와 코드 모두 펴기</button>'
              '<button type="button" data-fold="close">모두 접기</button></div>\n</header>')
    return document(title, toc, hero + "\n" + "\n".join(body) + "\n" + FOOTER)


# ------------------------------------------------------------------------------------------------ overview
def guide_label(text: str | None) -> str:
    if not text:
        return ""
    if text == "kit_rest":
        return "단계 밖의 Kit 문제"
    m = re.fullmatch(r"stage (\d+) \((.+)\)", text)
    return f"{m.group(1)}단계 {m.group(2)}" if m else text


def overview_page(d: Data, place: Placement) -> str:
    key = "exercise"
    title = PAGES[0][4]
    st = d.status
    scripts = [k for k in st if k.startswith("src/")]
    inv = {f["path"]: f for f in d.inventory["files"]}
    scripts_in = [k for k in scripts if inv.get(k, {}).get("decision") == "include"]
    ok_scripts = [k for k in scripts_in if st[k]["status"] == "ok"]
    err_scripts = [k for k in scripts_in if st[k]["status"] == "error"]
    tests = sorted(k for k in st if k.startswith("tests/"))
    notebooks = sorted(k for k in st if k.startswith("docs/"))
    practice = list(d.practice.values())
    passed = sum(1 for p in practice if p["pass"])
    blank = sum(1 for p in practice if not p["pass"] and p["blank"])
    toc = [("about", "이 페이지들", "이 페이지들"), ("use", "쓰는 법", "쓰는 법"), ("map", "장별 지도", "장별 지도"),
           ("runs", "돌려 본 방법과 결과", "돌려 본 결과"), ("bugs", "고칠 곳이 보이는 코드", "고칠 곳"),
           ("notebooks", f"수업 노트북 {len(notebooks)}개", "수업 노트북"),
           ("programmers", f"프로그래머스 문제 {len(d.map['programmers'])}개", "프로그래머스"),
           ("noitem", "실습과 짝이 없는 문항", "짝이 없는 문항"), ("left", "싣지 않은 것", "싣지 않은 것")]
    page_rows = "".join(
        f'<tr><td><a {ext_attrs(d.targets.address(k))}>{esc(s)}</a></td><td>{esc(t.split(": ", 1)[1])}</td></tr>'
        for k, _f, _c, s, t in CHAPTER_PAGES)
    out = ['<header class="hero"><p class="eyebrow">실습 저장소로 시험 대비</p>\n'
           "<h1>내 실습 코드로 예상문제를 다시 봅니다</h1>\n"
           "<p>수업 시간에 쓴 실습 저장소의 스크립트, 테스트, 노트북, 실습 문제를 중간고사 예상문제와 장별로 이어 둔 페이지입니다. "
           "예상문제 300문항 가운데 1~120번(1권 파이썬)과 딥러닝 문항 몇 개가 실습과 이어집니다. "
           "코드는 모두 사본에서 다시 돌려, 지금 그대로 돌리면 무엇이 나오는지 함께 실었습니다.</p>\n"
           + set_nav(key, d) + "\n</header>",
           '<section class="block"><h2 id="about">이 페이지들</h2>\n'
           "<p>이 안내 페이지와 장별 페이지 셋입니다. 장별 페이지는 1권의 장 순서를 따르고, 마지막 페이지에 2권(딥러닝)과 책 밖의 주제가 있습니다.</p>\n"
           f'<div class="tbl"><table><thead><tr><th>페이지</th><th>범위</th></tr></thead><tbody>{page_rows}</tbody></table></div>\n'
           "<p>장마다 이런 순서로 적었습니다.</p>\n<ul>"
           "<li><strong>이 장의 예상문제</strong>: 번호를 누르면 예상문제 풀이 페이지의 그 문항으로 갑니다.</li>"
           "<li><strong>개념</strong>: 장을 개념으로 나누고, 개념마다 이어지는 예상문제, 교안 쪽, 수업 노트북의 날짜와 주제를 적었습니다.</li>"
           "<li><strong>스크립트와 테스트</strong>: 학습자가 쓴 코드 그대로입니다. 이름을 누르면 코드, 표준 입력으로 준 값, 출력이 펴집니다.</li>"
           "<li><strong>실습 문제</strong>: 실습 노트북 네 개의 문제 140개입니다. 문제 글이 먼저 보이고, 「내 풀이와 출력」을 펴면 학습자의 풀이, 그 출력, 채점 셀과 그 결과가 나옵니다.</li></ul>\n</section>",
           '<section class="block"><h2 id="use">쓰는 법</h2>\n<ol>'
           "<li>예상문제 풀이 페이지에서 틀린 문항이 있으면, 아래 장별 지도에서 그 장을 찾아 실습 코드를 다시 봅니다.</li>"
           "<li>실습 문제는 문제 글과 힌트만 보고 먼저 풀어 봅니다. 그다음 「내 풀이와 출력」을 펴서 예전 풀이와 견줍니다.</li>"
           "<li>교안 쪽 링크는 이 사이트의 교안 보기로 갑니다. 파이썬 교안 열 개는 글만 옮긴 보기라서, 그림으로 된 코드는 그 쪽에 없습니다. 같은 코드는 이 페이지의 스크립트에서 봅니다.</li>"
           "<li>페이지 위의 단추로 모든 풀이와 코드를 한꺼번에 펴거나 접습니다. 인쇄하면 모두 펴진 채로 나옵니다.</li></ol>\n</section>"]
    # chapter map
    rows = []
    for page_key, _f, chapters, short, _t in CHAPTER_PAGES:
        for ch in chapters:
            head, ctitle = chapter_heading(ch, d)
            qs = chapter_questions(d, ch)
            concepts = d.map["chapters"].get(ch, {}).get("concepts", [])
            items = {i for c in concepts for i in c["items"] if i.startswith(("src/", "tests/"))}
            prs = [p for p in practice if place.where.get(p["id"], (None, None))[1] == ch]
            spans: dict = {}
            for c in concepts:
                for deck, a, b in concept_decks(d, c):
                    spans.setdefault(deck, []).append((a, b))
            refs = [deck_ref(d, deck, a, b) for deck, ranges in spans.items() for a, b in merge_ranges(ranges)]
            link = f'<a {ext_attrs(d.targets.address(page_key, chapter_id(ch)))}>{esc(head)}</a>'
            rows.append(f"<tr><td>{link}</td><td>{esc(MB.short_title(ctitle))}</td><td class=\"n\">{len(qs) or ''}</td>"
                        f'<td class="n">{len(items) or ""}</td><td class="n">{len(prs) or ""}</td>'
                        f'<td>{", ".join(refs)}</td></tr>')
    out.append('<section class="block"><h2 id="map">장별 지도</h2>\n'
               "<p>장 이름을 누르면 그 장의 실습으로 갑니다. 문항은 그 장의 예상문제 수(1~120번과 이어진 딥러닝 문항), 코드는 스크립트와 테스트 수, 실습은 그 장에 실은 실습 문제 수입니다. "
               "교안은 그 장의 개념에 이어 둔 교안 쪽입니다.</p>\n"
               '<div class="tbl"><table class="wide map"><thead><tr><th>장</th><th>제목</th><th class="n">문항</th><th class="n">코드</th>'
               f'<th class="n">실습</th><th>교안</th></tr></thead><tbody>{"".join(rows)}</tbody></table></div>\n</section>')
    # runs
    test_rows = []
    for t in tests:
        s = st[t]
        run = parse_script_run(RUNS / "tests" / (Path(t).stem + ".txt"))
        summary = (s.get("summary") or "").replace("SUMMARY ", "")
        if summary == "passed=0 failed=0 errors=0":
            summary = "test_ 함수 없음. 파일 안의 assert가 모두 통과"
        okk = s["status"] == "ok" and "failed=0 errors=0" in (s.get("summary") or "failed=0 errors=0")
        mode = "스크립트로 실행" if "as a script" in run["head"].get("mode", "") else "대용 실행기"
        test_rows.append(f"<tr><td>{place.link(d, t, key, '<code>' + esc(t) + '</code>')}</td><td>{mode}</td>"
                         f"<td>{badge(okk, '통과' if okk else '실패나 오류')}</td><td>{esc(summary)}</td></tr>")
    nb_pass = {n: sum(1 for p in practice if p["notebook"].endswith(f"py-practice-{n}-" + ("datatypes-control.ipynb" if n in ("01", "02") else "function.ipynb")) and p["pass"]) for n in PRACTICE_NAMES}
    out.append('<section class="block"><h2 id="runs">돌려 본 방법과 결과</h2>\n<ul>'
               "<li>실습 저장소는 읽기만 했습니다. 스크립트, 테스트, 노트북은 임시 폴더의 사본에서 Python 3.14.10으로 돌렸습니다. "
               "스크립트는 하나씩 20초 제한으로 돌리고, <code>input()</code>을 부르는 스크립트에는 표본 입력을 주었습니다. 그 값은 스크립트마다 「표준 입력으로 준 값」에 있습니다.</li>"
               f"<li>스크립트 {len(scripts_in)}개 가운데 {len(ok_scripts)}개가 정상으로 끝났고 {len(err_scripts)}개는 오류로 끝났습니다. "
               "웹 API의 키가 필요한 스크립트 하나는 돌리지 않았고 싣지도 않았습니다.</li>"
               f"<li>노트북 {len(notebooks)}개의 코드 셀 {sum(st[n]['code_cells'] for n in notebooks)}개를 노트북마다 한 프로세스에서 순서대로 다시 돌렸습니다. "
               f"{sum(st[n]['same_as_saved'] for n in notebooks)}개 셀의 출력이 노트북에 저장된 출력과 같습니다. 네트워크는 막았습니다. "
               f"{esc(NOTEBOOK_DIFF_KO)}</li>"
               f"<li>실습 문제 {len(practice)}개 가운데 이번 실행에서 채점 셀을 통과한 문제는 {passed}개입니다"
               f" (노트북 01: {nb_pass['01']}, 02: {nb_pass['02']}, 03: {nb_pass['03']}, 04: {nb_pass['04']}). "
               f"통과하지 못한 문제 가운데 {blank}개는 답 자리에 <code>...</code>가 남아 있습니다.</li>"
               "<li>이 환경에는 pytest가 없습니다. 테스트 파일은 <code>test_*</code> 함수를 직접 부르는 대용 실행기로 돌렸고, <code>pytest.raises</code>만 대신 만들어 주었습니다. "
               "pytest 자체로는 돌려 보지 않았습니다.</li></ul>\n"
               '<div class="tbl"><table class="wide"><thead><tr><th>테스트 파일</th><th>돌린 방법</th><th>결과</th><th>집계</th></tr></thead>'
               f'<tbody>{"".join(test_rows)}</tbody></table></div>\n</section>')
    # bugs
    def sl(item: str) -> str:
        return place.link(d, item, key, f"<code>{esc(item)}</code>")
    out.append('<section class="block"><h2 id="bugs">고칠 곳이 보이는 코드</h2>\n'
               "<p>다시 돌려 보다가 드러난 것입니다. 페이지의 코드는 고치지 않고 그대로 실었습니다.</p>\n<ul>"
               f"<li>{sl('src/py-lab04c-tuple.py')}: 파일 안의 마지막 테스트가 실패합니다. <code>try_change</code>는 오류를 출력만 하고 <code>None</code>을 돌려주는데, 테스트는 바꿀 수 없다는 결과를 기대합니다.</li>"
               f"<li>{sl('src/search.py')}: 표본 입력 <code>a</code>에서 <code>s.index(f\"...\")</code>가 f-string 전체를 찾다가 <code>ValueError</code>를 냅니다. 같은 줄 근처의 <code>find(ch) == 1</code>은 <code>!= -1</code>을 뜻한 것으로 보입니다.</li>"
               f"<li>{sl('src/a_star.py')}: 이웃 방향 목록에 <code>(0, -11)</code>이 있습니다. <code>(0, -1)</code>을 뜻한 것으로 보입니다. 이 격자에서는 그래도 경로를 찾습니다.</li>"
               f"<li>{sl('src/py-mini05-gradebook.py')}: 등급을 <code>if</code> 네 개로 따로 정해서, 마지막 <code>if</code>/<code>else</code>가 앞의 결과를 덮습니다. 70점 이상은 모두 C가 됩니다. <code>elif</code>로 이어야 합니다.</li>"
               f"<li>{sl('src/lx_lab04_textproc.py')}와 {sl('tests/test_lx-lab04-textproc.py')}: 아직 다 쓰지 않은 랩이라 테스트가 실패합니다.</li>"
               f"<li>{sl('tests/test_lx_lab07_script.py')}: 자기 자신을 상대 경로로 import해서 불러올 수 없습니다. "
               f"{sl('tests/test_py-lab04c-tuple.py')}와 {sl('tests/test_py-lab11-inherit.py')}: 첫 줄의 import가 파이썬 문법에 맞지 않습니다. "
               f"{sl('tests/test_py-lab06-condition.py')}: 픽스처 <code>run_solution</code>을 정의한 <code>conftest.py</code>가 없습니다. pytest로 돌려도 같은 까닭으로 실패할 것으로 봅니다.</li>"
               f"<li>{sl('tests/assert_fail.py')}는 일부러 실패하는 예제입니다.</li></ul>\n</section>")
    # notebooks
    nrows = []
    for nbk in notebooks:
        s = st[nbk]
        stem = Path(nbk).stem
        if "py-practice" in stem:
            topic = f"실습 문제 35개 ({PRACTICE_NAMES[re.search(r'(\d\d)', stem).group(1)]})"
        else:
            topic = notebook_topic(d, stem)
        nrows.append(f"<tr><td>{esc(stem)}</td><td>{esc(topic)}</td><td class=\"n\">{s['code_cells']}</td>"
                     f"<td class=\"n\">{s['same_as_saved']}</td><td class=\"n\">{s['cells_with_error'] or ''}</td></tr>")
    out.append(f'<section class="block"><h2 id="notebooks">수업 노트북 {len(notebooks)}개</h2>\n'
               "<p>노트북은 날짜(수업한 날)별 파일입니다. 이 페이지들에는 노트북의 코드를 옮기지 않고, 주제만 개념 옆에 적었습니다. "
               "같은 셀은 다시 돌린 출력이 노트북에 저장된 출력과 같은 코드 셀의 수, 오류는 이번 실행에서 오류가 난 셀의 수입니다. "
               "실습 노트북의 오류는 대부분 아직 풀지 않은 문제의 채점 셀이고, 수업 노트북의 오류는 수업에서 일부러 보인 오류(튜플 항목 바꾸기, 추상 클래스로 객체 만들기)와 셀을 고친 뒤 다시 돌리지 않은 자리입니다.</p>\n"
               '<div class="tbl"><table class="wide"><thead><tr><th>노트북</th><th>주제</th><th class="n">코드 셀</th><th class="n">같은 셀</th>'
               f'<th class="n">오류</th></tr></thead><tbody>{"".join(nrows)}</tbody></table></div>\n</section>')
    # programmers
    guide_url = d.targets.by_key["guide"]["url"]
    prow = []
    for p in sorted(d.map["programmers"], key=lambda x: x["id"]):
        where = ", ".join(sorted({Path(w.split("#")[0]).stem for w in p["where"]}))
        title_html = esc(p["title"]) if p["title"] else '<span class="small">제목 미확인</span>'
        g = guide_label(p.get("guide"))
        prow.append(f'<tr><td class="n"><a {ext_attrs(p["url"])}>{p["id"]}</a></td><td>{title_html}</td>'
                    f'<td>{(f"<a {ext_attrs(guide_url)}>{esc(g)}</a>") if g else ""}</td><td>{esc(where)}</td></tr>')
    titled = sum(1 for p in d.map["programmers"] if p["title"])
    out.append(f'<section class="block"><h2 id="programmers">프로그래머스 문제 {len(d.map["programmers"])}개</h2>\n'
               "<p>노트북에 문제 번호가 적힌 프로그래머스 문제입니다. 번호를 누르면 프로그래머스의 문제로 갑니다. 문제 글은 옮기지 않았습니다. "
               f"{titled}문제는 연습장 「혼자 푸는 사다리」에 들어 있어 제목과 사다리의 단계를 적었습니다. 단계를 누르면 사다리가 열립니다. 그 페이지는 학습자만 열 수 있습니다. "
               '<a class="public-copy" href="https://kwangseok-won.github.io/machine-learning/guide/index.html" target="_blank" '
               'rel="noopener">누구나 쓰는 판</a>은 공개 사이트에 있습니다. '
               "나머지 문제는 제목을 확인하지 않았습니다.</p>\n"
               '<div class="tbl"><table class="wide"><thead><tr><th class="n">번호</th><th>제목</th><th>사다리</th><th>노트북</th></tr></thead>'
               f'<tbody>{"".join(prow)}</tbody></table></div>\n</section>')
    # questions without an item
    nl = d.map["questions_1_120_without_item"]
    out.append('<section class="block"><h2 id="noitem">실습과 짝이 없는 문항</h2>\n'
               f"<p>1~120번 가운데 {len(nl)}문항은 실습 저장소에 같은 개념을 다룬 코드가 없습니다. 예상문제의 풀이와 교재 원고로 공부합니다.</p>\n<ul>"
               + "".join(f"<li>{q_link(d, n)} <span class=\"small\">{esc(chapter_label_q(d, n))}</span> {short_q(d, n)}</li>" for n in nl)
               + "</ul>\n</section>")
    # left out
    tp = d.inventory["third_party"]
    pub = []
    for f in ("docs/AMP-Chapter-11.pdf", "docs/chap6.pdf", "docs/02-backtracking-new.pdf"):
        info = tp[f]
        note = " 저장소의 파일은 같은 장의 다른 판입니다." if "backtracking" in f else ""
        pub.append(f'<li><a {ext_attrs(info["public_url"])}>{esc(info["title"])}</a>{note}</li>')
    out.append('<section class="block"><h2 id="left">싣지 않은 것</h2>\n<ul>'
               "<li>비밀 설정 파일과, 그 파일의 키로 날씨 웹 API를 부르는 스크립트 하나: 열지도 돌리지도 않았습니다.</li>"
               "<li>개인 메모 파일과, 스크립트를 돌리다 저장소에 남은 파일.</li>"
               "<li>팀 프로젝트 기획 메모: 시험 범위 밖입니다.</li>"
               "<li>설정과 뼈대 파일: 프로젝트 설정, 잠금 파일, 편집기 설정, 빈 README, 편집기의 예제 스크립트, 빈 셸 스크립트, 패키지 뼈대.</li>"
               "<li>노트북이 읽고 쓰는 데이터 파일(CSV와 텍스트 파일 열 개): 노트북의 주제만 실었으므로 싣지 않았습니다.</li>"
               "<li>다른 과정의 안내문 두 개와 출처를 모르는 글 하나.</li>"
               "<li>파이썬 교안과 같은 곳에서 나온 선형대수 교안(170쪽): 이번에 넣은 교안 열 개에 들지 않습니다.</li>"
               "<li>다른 사람의 책에서 온 장 세 개: 파일 대신 공개된 곳으로 잇습니다.<ul>" + "".join(pub) + "</ul></li>"
               "<li>사람 이름: 교안과 노트북에 적힌 이름과 연락처는 옮기지 않았습니다. 코드의 예제 이름(철수, 영희 같은 이름)은 지어낸 이름이라 그대로 두었습니다.</li></ul>\n</section>")
    return document(title, toc, "\n".join(out) + "\n" + FOOTER)


NOTEBOOK_DIFF_KO = ("저장된 출력과 다른 셀은 출력을 저장한 뒤 셀을 고쳤거나 순서를 바꿔 돌린 경우, id()와 hash()와 집합의 순서, 난수, 시각, "
                    "이번 실행의 표본 입력, 사본의 경로, Jupyter와 repr()의 표시 차이, pandas와 Matplotlib 그림의 표시, help()의 글, "
                    "IPython에만 있는 값 때문입니다.")


# ------------------------------------------------------------------------------------------------ main
def build() -> dict:
    if not EX.is_dir():
        raise SystemExit(f"{EX} is missing: the pages read the learner's code from there")
    d = Data()
    covered = set(ALL_CHAPTERS)
    for ch in d.map["chapters"]:
        if ch not in covered:
            PROBLEMS.add(f"chapter {ch} of map.json is on no page")
    place = Placement(d)
    pages = {}
    for key, fname, chapters, short, title in CHAPTER_PAGES:
        pages[fname] = chapter_page(d, key, chapters, short, title, place)
    pages[PAGES[0][1]] = overview_page(d, place)
    for fname, text in pages.items():
        size = len(text.encode("utf-8"))
        if size > MAX_BYTES:
            PROBLEMS.add(f"{fname} is {size:,} bytes, over {MAX_BYTES:,}")
    shown = sum(text.count('class="sol item"') for text in pages.values())
    practice = sum(text.count('class="q pr"') for text in pages.values())
    want_items = {i for i, w in place.where.items() if i.startswith(("src/", "tests/"))}
    if shown != len(want_items):
        PROBLEMS.add(f"{shown} code folds for {len(want_items)} scripts and tests")
    if practice != len(d.practice):
        PROBLEMS.add(f"{practice} practice problems shown of {len(d.practice)}")
    return {"pages": pages, "data": d, "place": place, "shown": shown, "practice": practice}


def main(argv: list) -> int:
    result = build()
    d = result["data"]
    PROBLEMS.items.extend("midterm helper: " + x for x in MB.PROBLEMS.items)
    if PROBLEMS.items:
        print("\n".join(PROBLEMS.items))
        print(f"build.py: {len(PROBLEMS.items)} problems; nothing written")
        return 1
    for note in d.split_notes:
        print("practice split differs from map.json: " + note)
    sizes = ", ".join(f"{f} {len(t.encode('utf-8')):,}" for f, t in result["pages"].items())
    if "--check" in argv:
        print(f"sizes: {sizes}")
        print(f"OK (check only): {result['shown']} scripts and tests, {result['practice']} practice problems")
        return 0
    OUT.mkdir(exist_ok=True)
    for fname, text in result["pages"].items():
        (OUT / fname).write_text(text, encoding="utf-8", newline="\n")
    print(f"written: {sizes}")
    print(f"OK: {len(result['pages'])} pages, {result['shown']} scripts and tests, {result['practice']} practice problems")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
