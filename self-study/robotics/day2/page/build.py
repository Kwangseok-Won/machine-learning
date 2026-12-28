"""Build kinematics.html: inline the CSS, scripts, content files and the English code from R/en.

usage: python build.py          writes kinematics.html, the runnable page (open it through serve.py)
       python build.py --web    writes kinematics.web.html, the page published on claude.ai (no Python runner)
Inputs (this folder): page.template.html, style.css, math.js, widgets.js, page.js, content/*.html,
outputs/<example>.txt (stdout of a verified run of each R/en example) and outputs/<figure>.png (the figures that
those runs saved). The code shown on the page is read from R/en at build time, never copied by hand.
runner.js runs the examples in the page with Pyodide; the Pyodide files in pyodide/ sit next to the page
(not inlined), and helper modules that runnable examples import are embedded so Pyodide can import them.
The web build leaves the runner out at build time: claude.ai cannot serve the Pyodide files.
Sources mark lines for one build with whole-line markers in their own comment syntax, for example
'/* @if web */', '// @if runner' or '<!-- @if web -->', each block closed by an '@end' marker line.
'runner' lines go only into kinematics.html, 'web' lines only into kinematics.web.html; marker lines go into neither.

The class code lab (R/lab, embed.py): every content file that shows code blocks of lab examples holds one {{LAB}}
marker, which becomes the lab block of exactly those examples (titles, book sections, class run status, replays and
live scenes). {{CHART:newton}} becomes an SVG chart drawn from outputs/b15_ik_newton2.txt.
Both builds copy the figures to img/ and the lab files to lab/ next to the page, and write web_files.json
({published path: {"from": source, "contentType": type}}): the supporting files published with the page.
"""
import argparse
import json
import math
import re
import shutil
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
EN = HERE.parent.parent / "en"
sys.path.insert(0, str(HERE.parent.parent / "lab"))
import embed  # noqa: E402  (the class code lab kit, R/lab/embed.py)

OUT = {"runner": HERE / "kinematics.html", "web": HERE / "kinematics.web.html"}
FILES_LIST = HERE / "web_files.json"
MARKER = re.compile(r"[ \t]*(?:/\*|//|<!--)[ \t]*@(if (?:runner|web)|end)[ \t]*(?:\*/|-->)?[ \t]*\r?")
# text that only the runner uses; the web build must contain none of it (checked before the lab kit goes in:
# the kit loads three.js from jsDelivr for its 3D views)
RUNNER_ONLY = ("{{RUNNER_JS}}", "PyRunner", "loadPyodide", "jsdelivr", "pyodide/", "runner.js", "wireRunner",
               "run-btn", "reset-btn", "run-bar", "run-status", "run-note", "edit-label", "src-edit", "live-out",
               "<textarea", ">실행</button>", ">원래대로</button>")
CONTENT_TYPES = {".png": "image/png", ".json": "application/json", ".js": "text/javascript", ".wasm": "application/wasm"}

# Date of the verified run behind each output. The first run (2026-11-17) covered b01 to b22; the examples of
# sections 3.9 and 3.10 joined the page on 2026-11-27 (Python 3.14.10, MuJoCo 4.0.1, matplotlib 3.11.2).
FIRST_RUN = "2026-11-17"
LATER_RUNS = {"b23_mujoco_check": "2026-11-27", "b24_mujoco_render": "2026-11-27",
              "b25_draw_heart": "2026-11-27", "b26_draw_line": "2026-11-27"}

# The class code lab. The lab copy gives the helper modules no deck session; each goes to the session of the section
# that shows its code, with a title and a book section of its own.
LAB_FOLDER = "03-kinematics"
LAB_MARKER = "{{LAB}}"
LAB_MOVES = {"lab-03-rotation_tools": 6, "lab-03-arm_tools": 6, "lab-03-two_link": 7,
             "lab-03-jacobian_tools": 7, "lab-03-arm_model": 8}
LAB_TITLES = {
    "lab-03-rotation_tools": "도우미: 회전 행렬 (수업 파일 회전도구.py)",
    "lab-03-arm_tools": "도우미: 변환과 6자유도 순기구학 (수업 파일 팔도구.py)",
    "lab-03-two_link": "도우미: 2링크 팔의 순기구학, 역기구학, 야코비안 (수업 파일 두링크.py)",
    "lab-03-jacobian_tools": "도우미: 6자유도 팔의 야코비안 (수업 파일 야코비안도구.py)",
    "lab-03-arm_model": "도우미: 예제 팔을 MJCF로 옮기기 (수업 파일 팔모델.py)",
}
LAB_SECTIONS = {"lab-03-rotation_tools": "3.1", "lab-03-arm_tools": "3.3", "lab-03-two_link": "3.4",
                "lab-03-jacobian_tools": "3.5", "lab-03-arm_model": "3.9"}
LAB_HEAD = "강의 코드 실험실: {session}차시 예제 ({where})"
CODE_FILE = re.compile(r'class="code" data-file="([^"]+)"')   # the R/en path of each code block
CHART = re.compile(r"\{\{CHART:(\w+)\}\}")


def read(p: Path) -> str:
    return p.read_text(encoding="utf-8")


def for_build(text: str, mode: str, name: str) -> str:
    """The lines of text meant for this build (mode 'runner' or 'web'), without the marker lines."""
    kept, inside = [], None
    for line in text.split("\n"):
        m = MARKER.fullmatch(line)
        if not m:
            if inside in (None, mode):
                kept.append(line)
        elif m.group(1) == "end":
            if inside is None:
                sys.exit(f"build.py: {name}: @end without @if")
            inside = None
        elif inside is not None:
            sys.exit(f"build.py: {name}: @if inside @if {inside}")
        else:
            inside = m.group(1).split()[1]
    if inside is not None:
        sys.exit(f"build.py: {name}: @if {inside} without @end")
    return "\n".join(kept)


def fill_template(mode: str, parts: list[tuple[str, str]], lab_js: str) -> str:
    """page.template.html with each {{KEY}} replaced in order; the web build must come out without runner code.
    The lab kit's script goes in last, after that check."""
    page = for_build(read(HERE / "page.template.html"), mode, "page.template.html")
    for key, value in parts:
        if key not in page:
            sys.exit(f"build.py: page.template.html has no {key} in the {mode} build")
        page = page.replace(key, value)
    if mode == "web":
        found = [w for w in RUNNER_ONLY if w.lower() in page.lower()]
        if found:
            sys.exit("build.py: runner code left in the web build: " + ", ".join(found))
    if "{{LAB_JS}}" not in page:
        sys.exit("build.py: page.template.html has no {{LAB_JS}}")
    return page.replace("{{LAB_JS}}", lab_js)


def parse_glossary() -> list[tuple[str, list[str], str]]:
    """Rows of the chapter 2 and 3 tables at the top of en/glossary.md: (korean, [english names], where used).

    Reading stops at the first chapter heading ('## 4장 ...'): the later chapters reuse file names such as b04,
    and their rows must not leak into this page.
    """
    rows = []
    for line in read(EN / "glossary.md").splitlines():
        if re.match(r"## \d+장", line):
            break
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) != 3 or cells[0] in ("한국어", "---") or set(cells[0]) <= {"-"}:
            continue
        names = [n.strip('"') for n in re.findall(r"`([^`]+)`", cells[1])]
        if names:
            rows.append((cells[0], names, cells[2]))
    return rows


def glossary_for(rel: str, source: str, rows) -> list[list]:
    """Rows whose English name appears in this file and whose 'where used' column covers it."""
    stem = Path(rel).stem
    token = stem.split("_")[0] if re.match(r"b\d\d_", stem) else stem
    chapter2 = rel.startswith("02-")
    body = source.split("\n", 1)[1]                      # skip the upstream URL line
    picked = []
    for ko, names, where in rows:
        if not any(re.search(r"(?<![\w.])" + re.escape(n) + r"\b", body) for n in names):
            continue
        tokens = re.findall(r"[a-z_]+\w*|b\d\d", where)
        in_where = token in tokens and (not chapter2 or "2장" in where) and (chapter2 or "2장 " + token not in where or where.count(token) > 1)
        generic = "쓰는 파일" in where or "모든 파일" in where
        if in_where or generic:
            picked.append([ko, names])
    return picked


NO_BROWSER = {"mujoco": "이 예제는 MuJoCo 시뮬레이터가 필요합니다. MuJoCo는 브라우저 안의 파이썬(Pyodide)에서 돌지 않아 "
                         "실행 버튼이 없습니다. 아래 결과는 학습자 PC에서 실행한 것입니다."}
IMPORT_RE = re.compile(r"^\s*(?:from|import)\s+(\w+)", re.MULTILINE)
SAVE_RE = re.compile(r'(?:savefig|\.save)\(\s*"([^"]+)"')


def local_imports(rel: str) -> list[str]:
    """Helper modules (paths relative to R/en) that rel imports from its own folder, transitively."""
    found, todo = [], [rel]
    while todo:
        cur = todo.pop()
        folder = Path(cur).parent
        for name in IMPORT_RE.findall(read(EN / cur)):
            dep = (folder / f"{name}.py").as_posix()
            if (EN / dep).is_file() and dep not in found:
                found.append(dep)
                todo.append(dep)
    return found


def png_size(path: Path) -> tuple[int, int]:
    head = path.read_bytes()[:24]
    if head[:8] != b"\x89PNG\r\n\x1a\n":
        sys.exit(f"build.py: {path.name} is not a PNG file")
    return struct.unpack(">II", head[16:24])


def add_code_ids(content: str) -> str:
    """Give every code block the id code-<file name>, the target of the lab blocks' file links."""
    names = []

    def add(m):
        name = m.group(1).rsplit("/", 1)[1]
        names.append(name)
        return f'{m.group(0)} id="code-{name}"'
    content = re.sub(r'<div class="code" data-file="([^"]+)"', add, content)
    twice = sorted({n for n in names if names.count(n) > 1})
    if twice:
        sys.exit(f"build.py: two code blocks share a file name: {twice}")
    return content


def size_images(content: str, figures: dict[str, Path]) -> str:
    """Give every <img src="img/..."> of the content its width and height (no layout jump while it loads).
    Content images must be figures that a code block on the page saves (img/ holds only those)."""
    missing = []

    def add(m):
        src = m.group(1)
        if src not in figures:
            missing.append(src)
            return m.group(0)
        w, h = png_size(figures[src])
        return f'{m.group(0)} width="{w}" height="{h}"'
    content = re.sub(r'<img src="(img/[^"]+)"', add, content)
    if missing:
        sys.exit(f"build.py: content images that no code block on the page saves: {missing}")
    return content


def lab_kit(order: list[str]) -> embed.Kit:
    """The lab kit of this page. A block lists its examples in the order their code blocks appear (order)."""
    def position(example):
        rel = example["en_file"].removeprefix("en/") if example["en_file"] else ""
        return order.index(rel) if rel in order else len(order)
    return embed.Kit(LAB_FOLDER, code_href=lambda ex: "#code-" + ex["en_file"].rsplit("/", 1)[1],
                     moves=LAB_MOVES, titles=LAB_TITLES, sections=LAB_SECTIONS, order=position)


def section_label(text: str) -> str:
    """How a lab block names its section: '들어가며' for the introduction, '3.4절' for a book section."""
    m = re.search(r'<h2 [^>]*><span class="num">([^<]*)</span>', text)
    if not m:
        sys.exit("build.py: a content file with a lab block has no numbered h2")
    return "들어가며" if m.group(1) == "0" else f"{m.group(1)}절"


def place_lab(parts: list[tuple[str, str]], kit: embed.Kit) -> list[tuple[str, str]]:
    """Replace the {{LAB}} marker of each content file with the lab block of the examples whose code it shows."""
    by_file = {e["en_file"].removeprefix("en/"): e for e in kit.examples if e["en_file"]}
    out = []
    for name, text in parts:
        shown = [by_file[f] for f in CODE_FILE.findall(text) if f in by_file]
        markers = text.count(LAB_MARKER)
        if not shown:
            if markers:
                sys.exit(f"build.py: {name} has a {LAB_MARKER} marker but shows no lab example")
            out.append((name, text))
            continue
        if markers != 1:
            sys.exit(f"build.py: {name} shows lab examples and needs exactly one {LAB_MARKER} marker")
        sessions = {kit.session_of(e) for e in shown}
        if len(sessions) != 1 or None in sessions:
            sys.exit(f"build.py: {name}: its lab examples belong to the deck sessions {sessions}, not one session")
        session = sessions.pop()
        head = LAB_HEAD.format(session=session, where=section_label(text))
        block = kit.block(session, head, only=[e["file"] for e in shown])
        out.append((name, text.replace(LAB_MARKER, block)))
    missing = sorted({e["anchor"] for e in kit.examples} - kit.placed)
    if missing:
        sys.exit(f"build.py: lab examples whose code is not on the page: {missing}")
    if kit.extras_block():
        sys.exit("build.py: the lab kit has examples without a session left over")
    return out


def newton_chart() -> str:
    """SVG chart of the remaining distance per iteration of b15_ik_newton2.py, read from its verified output
    (slide 24 draws the same two runs). Log scale from 1e-17 m to 1 m."""
    text = read(HERE / "outputs" / "b15_ik_newton2.txt")
    runs = []
    for part in re.split(r"(?m)^(?=start )", text):
        m = re.match(r"start \(shoulder, elbow\) = \((-?[\d.]+), (-?[\d.]+)\) deg", part)
        if not m:
            continue
        dists = [float(x) for x in re.findall(r"remaining distance ([-+.\de]+)m", part)]
        end = re.search(r"-> shoulder (-?[\d.]+) deg, elbow (-?[\d.]+) deg", part)
        runs.append({"start": (float(m.group(1)), float(m.group(2))), "dists": dists,
                     "end": (float(end.group(1)), float(end.group(2)))})
    if len(runs) != 2 or not all(r["dists"] for r in runs):
        sys.exit("build.py: outputs/b15_ik_newton2.txt does not hold two runs")
    width, height, left, right, top, bottom, low = 480, 276, 50, 466, 28, 228, -17
    steps = max(len(r["dists"]) for r in runs) - 1
    if any(not (10.0 ** low < d <= 1.0) for r in runs for d in r["dists"]):
        sys.exit("build.py: a b15 distance falls outside the chart's range")

    def x(i):
        return left + i * (right - left) / steps

    def y(value):
        return top + (-math.log10(value)) / -low * (bottom - top)

    def num(v, spec):
        return format(v, spec).replace("-", "\u2212")    # the page writes negative numbers with a minus sign

    def deg(pair, spec="g"):
        """A pair of angles in degrees: spec 'g' for a start such as (90, -30), '.1f' for an answer such as
        (59.5, -68.0), as the output prints it."""
        return f"({num(pair[0], spec)}, {num(pair[1], spec)})도"

    out = [f'<svg class="nchart" viewBox="0 0 {width} {height}" role="img" aria-labelledby="nchart-t nchart-d">',
           '<title id="nchart-t">수치 역기구학의 남은 거리, 반복마다</title>',
           '<desc id="nchart-d">' + "; ".join(
               f"시작 {deg(r['start'])}: " + ", ".join(f"{d:.2e} m" for d in r["dists"]) for r in runs) + "</desc>",
           f'<text class="nc-t" x="{left}" y="14">남은 거리 (m, 로그 눈금)</text>']
    for power in range(0, low, -4):
        yy = y(10.0 ** power)
        label = "1" if power == 0 else f"1e{power}"
        out.append(f'<line class="nc-g" x1="{left}" x2="{right}" y1="{yy:.1f}" y2="{yy:.1f}"/>'
                   f'<text class="nc-t" x="{left - 6}" y="{yy + 4:.1f}" text-anchor="end">{label}</text>')
    out.append(f'<line class="nc-ax" x1="{left}" x2="{right}" y1="{bottom}" y2="{bottom}"/>')
    out.extend(f'<text class="nc-t" x="{x(i):.1f}" y="{bottom + 16}" text-anchor="middle">{i}</text>'
               for i in range(steps + 1))
    out.append(f'<text class="nc-t" x="{(left + right) / 2:.1f}" y="{height - 6}" text-anchor="middle">반복 횟수</text>')
    legend_y = [186, 208]
    for k, (r, cls) in enumerate(zip(runs, ("nc-a", "nc-b"), strict=True)):
        pts = " ".join(f"{x(i):.1f},{y(d):.1f}" for i, d in enumerate(r["dists"]))
        out.append(f'<polyline class="nc-line {cls}" points="{pts}"/>')
        for i, d in enumerate(r["dists"]):
            tip = f"시작 {deg(r['start'])}, 반복 {i}: 남은 거리 {d:.2e} m"
            if k == 0:
                mark = f'<circle class="nc-dot {cls}" cx="{x(i):.1f}" cy="{y(d):.1f}" r="4.5">'
            else:
                mark = f'<rect class="nc-dot {cls}" x="{x(i) - 4.5:.1f}" y="{y(d) - 4.5:.1f}" width="9" height="9">'
            out.append(mark + f"<title>{tip}</title>" + ("</circle>" if k == 0 else "</rect>"))
        ly = legend_y[k]
        mark = (f'<circle class="nc-dot {cls}" cx="{left + 26}" cy="{ly}" r="4.5"/>' if k == 0 else
                f'<rect class="nc-dot {cls}" x="{left + 21.5}" y="{ly - 4.5}" width="9" height="9"/>')
        out.append(f'<line class="nc-line {cls}" x1="{left + 14}" x2="{left + 38}" y1="{ly}" y2="{ly}"/>' + mark
                   + f'<text class="nc-t nc-k" x="{left + 46}" y="{ly + 4}">시작 {deg(r["start"])}: '
                   f'{len(r["dists"]) - 1}회 만에 {deg(r["end"], ".1f")}</text>')
    out.append("</svg>")
    return "\n".join(out)


def fill_charts(text: str) -> str:
    charts = {"newton": newton_chart}

    def swap(m):
        if m.group(1) not in charts:
            sys.exit(f"build.py: unknown chart {m.group(1)}")
        return charts[m.group(1)]()
    return CHART.sub(swap, text)


def write_files(figures: dict[str, Path], lab_files: dict) -> dict:
    """Copy the figures to img/ and the lab files to lab/ next to the page (stale files there are removed), and
    write web_files.json, the list of supporting files the site publishes with the page."""
    listing = {"_about": "Supporting files of kinematics.web.html (and kinematics.html), written by build.py: "
                         "figures of the verified runs (img/) and class code lab files (lab/)."}
    wanted = dict(figures)
    wanted.update({rel: Path(spec["from"]) for rel, spec in lab_files.items()})
    for rel, src in sorted(wanted.items()):
        dest = HERE / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        if not dest.exists() or dest.read_bytes() != src.read_bytes():
            shutil.copyfile(src, dest)
        listing[rel] = {"from": rel, "contentType": CONTENT_TYPES[dest.suffix]}
    for folder in ("img", "lab"):
        for f in sorted((HERE / folder).rglob("*")) if (HERE / folder).is_dir() else []:
            if f.is_file() and f.relative_to(HERE).as_posix() not in wanted:
                f.unlink()
    FILES_LIST.write_text(json.dumps(listing, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return listing


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--web", action="store_true", help="write kinematics.web.html, the page without the Python runner")
    mode = "web" if parser.parse_args().web else "runner"

    def source_file(name: str) -> str:
        return for_build(read(HERE / name), mode, name)

    parts = [(p.name, for_build(read(p), mode, p.name)) for p in sorted((HERE / "content").glob("*.html"))]
    order = list(dict.fromkeys(f for _, text in parts for f in CODE_FILE.findall(text)))
    kit = lab_kit(order)
    parts = place_lab(parts, kit)
    content = add_code_ids(fill_charts("\n".join(text for _, text in parts)))
    files = list(dict.fromkeys(CODE_FILE.findall(content)))
    rows = parse_glossary()
    code, figures = {}, {}
    problems = []
    for rel in files:
        src_path = EN / rel
        if not src_path.is_file():
            problems.append(f"missing R/en/{rel}")
            continue
        source = read(src_path)
        m = re.match(r"# English rewrite of (\S+)", source)
        stem = src_path.stem
        helper = not re.match(r"b\d\d_", stem)
        out_path = HERE / "outputs" / f"{stem}.txt"
        if not helper and not out_path.is_file():
            problems.append(f"no verified output for {rel}")
        saves = SAVE_RE.findall(source)
        shown = []
        for name in saves:
            png = HERE / "outputs" / name
            if not png.is_file():
                problems.append(f"no verified figure {name} for {rel}")
                continue
            figures[f"img/{name}"] = png
            shown.append([f"img/{name}", *png_size(png)])
        code[rel] = {
            "source": source.rstrip("\n"),
            "upstream": m.group(1) if m else "",
            "output": "" if helper else read(out_path).rstrip("\n"),
            "helper": helper,
            "role": "도우미 모듈" if helper else "예제",
            "saves": ", ".join(saves),
            "figures": shown,
            "verified": LATER_RUNS.get(stem, FIRST_RUN),
            "glossary": glossary_for(rel, source, rows),
        }
        blockers = [NO_BROWSER[mod] for mod in sorted(set(IMPORT_RE.findall(source))) if mod in NO_BROWSER]
        if blockers and not helper:
            code[rel]["blocker"] = blockers[0]
        if not m:
            problems.append(f"no upstream line in {rel}")
    if problems:
        sys.exit("build.py: " + "; ".join(problems))
    content = size_images(content, figures)

    widgets_js = source_file("widgets.js")
    registry = re.search(r"const REGISTRY = \{([^}]*)\}", widgets_js).group(1)
    known = set(re.findall(r"(\w+):", registry))
    for w in re.findall(r'data-widget="([^"]+)"', content):
        if w not in known:
            problems.append(f"unknown widget {w}")
    ids = set(re.findall(r'\sid="([^"]+)"', content))
    dead = sorted({h for h in re.findall(r'<a href="#([^"]+)"', content) if h not in ids})
    if dead:
        problems.append(f"in-page links without a target: {dead}")
    if problems:
        sys.exit("build.py: " + "; ".join(problems))

    # sources and outputs go into plain-text script blocks (readable page source); the rest is a small JSON
    blocks = []
    for rel, item in code.items():
        for kind, text in (("src", item.pop("source")), ("out", item.pop("output"))):
            if "</script" in text.lower():
                sys.exit(f"build.py: {rel} contains </script")
            if text:
                blocks.append(f'<script type="text/plain" data-code-{kind}="{rel}">\n{text}\n</script>')
    # helper modules that runnable examples import but the page does not show (Pyodide needs them to import)
    needed = sorted({dep for rel, item in code.items() if not item["helper"] and "blocker" not in item
                     for dep in local_imports(rel)} - set(code))
    for rel in needed:
        text = read(EN / rel).rstrip("\n")
        if "</script" in text.lower():
            sys.exit(f"build.py: {rel} contains </script")
        blocks.append(f'<script type="text/plain" data-helper-src="{rel}">\n{text}\n</script>')
    if mode == "runner":
        names = read(HERE.parents[2] / "decks" / "interactive" / "runtime_names.py")
        if "</script" in names.lower():
            sys.exit("build.py: runtime_names.py contains </script")
        blocks.append(f'<script type="text/plain" id="runtime-names">\n{names}</script>')
    if mode == "web":                                   # the reason an example has no 실행 button; no buttons here
        for item in code.values():
            item.pop("blocker", None)
    data = "{\n" +",\n".join(f"{json.dumps(k)}: {json.dumps(v, ensure_ascii=False)}" for k, v in code.items()) + "\n}"
    data = data.replace("</", "<\\/")                   # one line per file
    css = source_file("style.css") + "\n/* class code lab kit (R/lab/lab.css) */\n" + kit.style()
    parts = [("{{CSS}}", css), ("{{CONTENT}}", content), ("{{CODE_DATA}}", data),
             ("{{CODE_TEXT}}", "\n".join(blocks)),
             ("{{MATH_JS}}", source_file("math.js")), ("{{WIDGETS_JS}}", widgets_js)]
    if mode == "runner":
        parts.append(("{{RUNNER_JS}}", source_file("runner.js")))
    parts.append(("{{PAGE_JS}}", source_file("page.js")))
    page = fill_template(mode, parts, kit.scripts())
    listing = write_files(figures, kit.files())
    out = OUT[mode]
    out.write_text(page, encoding="utf-8", newline="\n")
    print(f"wrote {out.name}: {len(page.encode('utf-8')):,} bytes, {len(code)} code files, "
          f"{len(re.findall('data-widget=', content))} widgets, extra helper modules: {', '.join(needed) or 'none'}")
    print(f"lab: {len(kit.placed)} examples, {len(kit.used_recs)} replays, live scenes {', '.join(kit.used_scenes) or 'none'}; "
          f"{FILES_LIST.name}: {len(listing) - 1} supporting files ({len(figures)} figures)")


if __name__ == "__main__":
    main()
