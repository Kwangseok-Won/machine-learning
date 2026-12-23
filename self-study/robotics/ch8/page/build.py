"""Build kalman.html, the chapter-8 study page (book chapter 8 "Sensors and the Kalman filter", sessions 1-5 of the
"robot estimation and control" day-1 deck (revised, 74 pages); class mornings 2026-11-25 and 11-26).

usage: python build.py      writes kalman.html (the page published as the site page ch8; it has no Python runner),
                            img/ and publish_files.json (figures, widgets.js and any lab files, published as
                            supporting files)
Inputs: page.template.html, style.css, page.js, widgets.js, content/00-intro.html (hand-written),
R/ch8/notes.md (the study notes; each "## N차시" section becomes one page section),
R/en/08-kalman/ (the English code, read at build time) and its outputs/ (verified stdout, figures),
R/en/glossary.md (its "## 8장" section once the join stage has merged it, else R/en/08-kalman/glossary-additions.md),
R/lab (the class code lab kit: R/lab/data/lessons.json and rng.json are read, nothing in R/lab is written).
Adapted from R/ch7/page/build.py. Differences:
- The first Korean output block of a subsection whose heading names an example is replaced by the code block of that
  example (its verified English output stays visible under the folded source), and the numbers of the two outputs
  are compared in order (the build stops when they differ). Later Korean blocks (runs of edited copies, quotes from
  the manuscript) stay as plain text.
- A figure follows the paragraph that first names it ("그림 `name.png`").
- Slide references "교안 N쪽" (lists and ranges too) become <span class="lab-deck-ref" data-deck="est">, which the site
  kit turns into links to the slide viewer; "0절" links to the section "읽기 전에".
- Lab: until R/lab/data/lessons.json knows the English files of chapter 8 (gen_lab.py rerun, see R/ch8/STATE.md), each
  session ends with a short box that links to the site page labcopy and lists the session's class examples; once it
  does, the kit's lab blocks (replays, the b09 live scene) are embedded as on the chapter-7 page.
"""

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).parent
R = HERE.parent.parent
sys.path.insert(0, str(R / "lab"))
import embed  # noqa: E402  (the lab kit, R/lab/embed.py)

EN = R / "en"
CH = "08-kalman"
OUTS = EN / CH / "outputs"
NOTES = HERE.parent / "notes.md"
OUT = HERE / "kalman.html"
HANGUL = re.compile("[\uac00-\ud7a3]")
UPSTREAM_RE = re.compile(r"English rewrite of (https://github\.com/playideas/python-book/\S+)")
GLOSSARY_FILE = EN / "glossary.md"
GLOSSARY_ADDITIONS = EN / CH / "glossary-additions.md"
GLOSSARY_HEAD = ["한국어", "영어", "쓰인 곳", "비고"]
DECK = "est"            # the revised deck (74 pages) the notes cite as "교안 N쪽"
DECK_PAGES = 74
LABCOPY_URL = "https://claude.ai/code/artifact/7a0f9dcc-05bd-45b1-8494-2b5aa82bed54"   # site page labcopy (pages.json)
NUMBER = re.compile(r"-?\d+(?:\.\d+)?(?:e[-+]?\d+)?")

# Korean file names used in the notes headings -> English file (path inside R/en/08-kalman)
KO_FILES = {
    "흔들판.py": "tilt_plate.py",
    "칼만도구.py": "kalman_tools.py",
    "등속데이터.py": "cv_data.py",
    "바퀴로봇.py": "wheel_robot.py",
    "바퀴장면.py": "wheel_scene.py",
    "실습도구.py": "ekf_tools.py",
}
HELPERS = set(KO_FILES.values())
# English files whose notes heading names them without backticks (heading prefix -> files)
EXTRA_AT = {
    "8.4 칼만도구.py": ["kalman_tools.py"],
    "8.5 바퀴로봇.py": ["wheel_robot.py"],
}
# Figures saved by the examples (outputs/<name>): Korean caption. Each goes after the paragraph that first names it.
FIG_CAPTIONS = {
    "gyro_hist.png": "가만히 놓인 자이로를 10000번 읽고 치우침 0.02rad/s와 잡음 0.01rad/s를 더한 값의 분포입니다.",
    "gauss_product.png": "자이로 짐작 10±4도, 가속도계 16±3도, 두 분포를 곱한 13.8±2.4도입니다.",
    "complementary.png": "참 피치와 자이로만, 가속도계만, 상보 필터(α 0.98)의 피치입니다. 오른쪽은 11~17초를 키운 것입니다.",
    "cv_track.png": "위치만 재는 등속 칼만 필터의 위치 오차(왼쪽)와 한 번도 재지 않은 속도의 추정(오른쪽)입니다.",
    "gyro_bias_kf.png": "상보 필터와 칼만 필터의 피치 오차(왼쪽), 칼만 필터가 추정한 자이로 치우침과 ±2σ 띠(오른쪽)입니다.",
    "ekf_ellipse.png": "5초 예측 동안 1초마다 그린 위치의 2σ 타원과, 표지를 한 번 본 뒤 줄어든 타원입니다.",
    "banana.png": "방향 표준편차 30도로 1m 갈 때 점 5000개, EKF의 2σ 타원, 시그마 점과 그 2σ 타원입니다.",
    "wheel_scene.png": "얼음판과 표지 기둥 네 개가 있는 실습 장면을 MuJoCo로 찍은 사진입니다.",
    "ekf_paths.png": "100초 주행의 참 경로, 오도메트리만 쓴 경로, EKF 경로입니다. MuJoCo 4.0.1의 그림이라 교안 그림과 경로가 조금 다릅니다.",
    "ekf_consistency.png": "x, y, 방향의 EKF 오차와 필터가 말한 ±2σ 띠입니다. MuJoCo 4.0.1의 그림입니다.",
}
FIG_SUFFIX = " 영문판을 학습자 PC에서 실행해 얻은 그림이라 그림 속 글자가 영어입니다."
# a sentence shown under the output label of these files
OUT_NOTE = {
    "b09_q_effect.py": "강의실 서버는 이 파일을 실험 장면으로 보여 줘서 서버 출력이 없습니다. 숫자는 원고와 교안 24쪽의 표와 같습니다.",
    "b12_gyro_bias.py": "셋째 줄의 '(true value 0.0200)'은 원본처럼 코드에 박힌 글자입니다. 치우침을 바꿔도 이 글자는 그대로입니다.",
    "b15_banana.py": "주석의 '7 representative points'는 원본 주석 그대로입니다. 코드는 시그마 점 6개를 옮깁니다(가운데 점의 무게가 0인 경우).",
    "b20_ekf_run.py": "MuJoCo 4.0.1의 출력입니다. 강의실 서버(MuJoCo 3.17.0)는 0.506m와 0.029m, 원고와 교안 66쪽은 0.473m와 0.030m를 냈습니다(읽기 전에의 표).",
    "b21_consistency.py": "MuJoCo 4.0.1의 출력입니다. 강의실 서버(MuJoCo 3.17.0)와 교안 67쪽의 숫자는 조금 다릅니다(읽기 전에의 표).",
    "b22_cases.py": "MuJoCo 4.0.1의 출력입니다. 미끄러지는 장면이라 MuJoCo 판에 따라 숫자가 다릅니다(읽기 전에의 표).",
}
# Korean output blocks whose numbers may differ from the English output, with the reason (none so far)
NUMBER_EXCEPTIONS: dict[str, str] = {}
# widget placed at the end of the subsection whose heading starts with this text (widgets.js fills the place)
WIDGET_AT = {
    "8.1 정규분포를 곱하면": "gauss",
    "8.2 α는 어떻게 정할까": "comp",
    "8.3 Q: 세상이 변한다고": "kgain",
    "8.4 한 번도 재지 않은 속도": "cov",
    "8.6 직선 근사가 무너질 때": "banana",
    "8.7 각도 감싸기를 잊으면": "wrap",
}
SKIP_H2 = ("위젯 제안", "예제 파일 목록")
SKIP_H3_ZERO = ("영어 이름 대응표",)
# Text of the notes that speaks about the notes themselves; the page says it in its own words (exact replacements)
REPLACE = [
    (" 같은 목록이 `STATE.md`의 \"교안과 다른 곳\"에도 있습니다.", ""),
    ("학습자 PC(RENV)의 출력", "학습자 PC의 출력"),
    ("이 노트의 ", "이 페이지의 "),
    ("스크래치의 MuJoCo 3.17.0 환경으로", "따로 만든 MuJoCo 3.17.0 환경으로"),
]

# The class code lab (R/lab). The helper modules have no session in the lab copy: they go to the session whose notes
# show their code block. Keys are the class file names, which stay the same when gen_lab.py renames the anchors.
LAB_MOVES = {"흔들판.py": 2, "칼만도구.py": 3, "등속데이터.py": 3, "바퀴로봇.py": 4, "바퀴장면.py": 5, "실습도구.py": 5}
LAB_TITLES = {
    "흔들판.py": "도우미: 경첩에 매달린 판의 MuJoCo 장면, 100Hz 기록, 센서 오차 더하기 (수업 파일 흔들판.py)",
    "칼만도구.py": "도우미: 선형 칼만 필터의 예측과 갱신 (수업 파일 칼만도구.py)",
    "등속데이터.py": "도우미: 직선 위를 달리는 로봇의 참값과 10Hz 위치 측정, 등속 모델 (수업 파일 등속데이터.py)",
    "바퀴로봇.py": "도우미: 바퀴 로봇 EKF의 부품, 움직임과 표지 측정 모델, 야코비안 (수업 파일 바퀴로봇.py)",
    "바퀴장면.py": "도우미: 얼음판과 표지 네 개의 MuJoCo 장면, 8자 주행 기록 (수업 파일 바퀴장면.py)",
    "실습도구.py": "도우미: 주행 기록으로 EKF를 돌리고 오차를 재는 도구 (수업 파일 실습도구.py)",
}
LAB_SECTIONS = {"b01_two_sensors.py": "들어가며", "흔들판.py": "8.2", "칼만도구.py": "8.4", "등속데이터.py": "8.4",
                "바퀴로봇.py": "8.5", "바퀴장면.py": "8.8", "실습도구.py": "8.8"}
CLASS_TO_EN = {**KO_FILES}     # class file name -> English file (the b-files keep their names)


def read(p: Path) -> str:
    return p.read_text(encoding="utf-8")


MARKER = re.compile(r"[ \t]*/\*[ \t]*@(if (?:runner|web)|end)[ \t]*\*/[ \t]*\r?")


def web_lines(text: str, name: str) -> str:
    """style.css came from the day-2 page, whose '/* @if runner */ ... /* @end */' blocks are for the local page with
    the Python runner: keep the web lines and drop the marker lines (same convention as the day-2 build)."""
    kept, inside = [], None
    for line in text.split("\n"):
        m = MARKER.fullmatch(line)
        if not m:
            if inside in (None, "web"):
                kept.append(line)
        elif m.group(1) == "end":
            if inside is None:
                sys.exit(f"build.py: {name}: @end without @if")
            inside = None
        else:
            inside = m.group(1).split()[1]
    if inside is not None:
        sys.exit(f"build.py: {name}: @if {inside} without @end")
    return "\n".join(kept)


def esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


SLIDE_REF = re.compile(r"교안 ((?:\d+(?:~\d+)?)(?:, \d+(?:~\d+)?)*)쪽")
SECTION_ZERO = re.compile(r"(?<![\d.])0절")
DECK_REFS = []          # every slide page referenced (checked against the deck length)


def slide_refs(text: str) -> str:
    """'교안 6, 7쪽' -> '교안 <6쪽>, <7쪽>' and '교안 3~15쪽' -> '교안 <3쪽>~15쪽', where <n쪽> is the span the site kit
    turns into a link to slide n of the deck (the link text must name its page, so a list or range is split)."""
    def item(part: str) -> str:
        first, _, last = part.partition("~")
        DECK_REFS.append(int(first))
        span = f'<span class="lab-deck-ref" data-deck="{DECK}" data-deck-page="{int(first)}">{first}쪽</span>'
        return span + (f"~{last}쪽" if last else "")
    return SLIDE_REF.sub(lambda m: "교안 " + ", ".join(item(p) for p in m.group(1).split(", ")), text)


def inline(text: str) -> str:
    """Markdown inline: `code`, $math$, **bold**, [link](url), slide references. Code and math are protected first."""
    keep = []

    def stash(html):
        keep.append(html)
        return f"\x00{len(keep) - 1}\x00"

    text = re.sub(r"`` (.+?) ``", lambda m: stash("<code>" + esc(m.group(1)) + "</code>"), text)
    text = re.sub(r"`([^`]+)`", lambda m: stash("<code>" + esc(m.group(1)) + "</code>"), text)
    text = re.sub(r"\$\$(.+?)\$\$", lambda m: stash("\\[" + esc(m.group(1)) + "\\]"), text)
    text = re.sub(r"\$([^$\n]+?)\$", lambda m: stash("\\(" + esc(m.group(1)) + "\\)"), text)
    text = esc(text)
    text = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", r'<a href="\2" target="_blank" rel="noopener">\1</a>', text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = slide_refs(text)
    text = SECTION_ZERO.sub('<a href="#before">0절</a>', text)
    text = re.sub(r"\x00(\d+)\x00", lambda m: keep[int(m.group(1))], text)
    return text


LIST_RE = re.compile(r"^(\s*)([-*]|\d+\.)\s+(.*)$")


def render_list(items) -> str:
    """items: [indent, ordered, number, text]; nested by indent."""
    out, stack = [], []
    for indent, ordered, num, text in items:
        tag = "ol" if ordered else "ul"
        if not stack or indent > stack[-1][0]:
            start = f' start="{num}"' if ordered and num != 1 else ""
            out.append(f"<{tag}{start}>")
            stack.append((indent, tag))
        else:
            while len(stack) > 1 and indent < stack[-1][0]:
                out.append(f"</li></{stack.pop()[1]}>")
            out.append("</li>")
        out.append("\n<li>" + inline(text))
    while stack:
        out.append(f"</li></{stack.pop()[1]}>")
    return "".join(out)


def image_size(path: Path) -> tuple[int, int]:
    """Width and height of a figure file: the IHDR chunk of a PNG, the logical screen of a GIF."""
    head = path.read_bytes()[:24]
    if head[:8] == b"\x89PNG\r\n\x1a\n" and head[12:16] == b"IHDR":
        return int.from_bytes(head[16:20], "big"), int.from_bytes(head[20:24], "big")
    if head[:6] in (b"GIF87a", b"GIF89a"):
        return int.from_bytes(head[6:8], "little"), int.from_bytes(head[8:10], "little")
    sys.exit(f"build.py: {path.name} is neither a PNG nor a GIF file")


def render_table(rows) -> str:
    cells = [[c.strip() for c in r.strip().strip("|").split("|")] for r in rows]
    head, body = cells[0], cells[2:]
    if any(len(row) != len(head) for row in body):
        sys.exit(f"build.py: a table row has another number of cells than its header: {rows[0][:60]!r}")
    h = "".join(f"<th>{inline(c)}</th>" for c in head)
    b = "\n".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in row) + "</tr>" for row in body)
    return f'<div class="tbl"><table><thead><tr>{h}</tr></thead><tbody>\n{b}\n</tbody></table></div>'


def figure(name: str) -> str:
    cap = FIG_CAPTIONS[name] + FIG_SUFFIX
    # width and height keep the figure's place before the lazy picture arrives; without them a click in the
    # contents list stops short of its section, because the figures on the way load and push the text down
    # while the page is still scrolling
    width, height = image_size(OUTS / name)
    return (f'<figure class="fig"><img src="{{{{IMG:{name}}}}}" alt="{esc(FIG_CAPTIONS[name])}" width="{width}" height="{height}" '
            f'loading="lazy">'
            f'<figcaption><code>{esc(name)}</code> {esc(cap)}</figcaption></figure>')


def code_id(f: str) -> str:
    """The id of the code block of English file f: lab blocks and the lab link boxes link to it."""
    return "code-" + f.replace("/", "-")


def numbers(text: str) -> list[str]:
    """The numbers of an output in order, as printed (1.0 and 1.00 differ on purpose: the formats must match)."""
    return NUMBER.findall(text)


def code_only(line: str) -> str:
    """A code line without its trailing comment and without blanks (a '#' inside quotes stays)."""
    out, quote = [], None
    for ch in line:
        if quote:
            if ch == quote:
                quote = None
        elif ch in "\"'":
            quote = ch
        elif ch == "#":
            break
        out.append(ch)
    return re.sub(r"\s+", "", "".join(out))


EN_CODE: list[str] = []      # every English file of the chapter as one string of code without blanks and comments
SNIPPETS = []                # (first line, number of code lines) of the Python snippets compared with the English files


def check_snippet(body: list) -> None:
    """A Python snippet of the notes shows lines of the English files: stop when one of its code lines is in none.
    Comments and the layout may differ (the notes annotate), a line of three dots stands for left-out lines. The
    notes were written before the English rewrite, so their snippets had drifted from it (check:ch8, 2026-12-02)."""
    if not EN_CODE:
        EN_CODE.extend("".join(code_only(ln) for ln in read(f).splitlines()) for f in sorted((EN / CH).glob("*.py")))
    lines = [(raw.strip(), code_only(raw)) for raw in body]
    lines = [(raw, code) for raw, code in lines if code and code != "..."]
    missing = [raw for raw, code in lines if not any(code in text for text in EN_CODE)]
    if missing:
        sys.exit(f"build.py: a Python snippet of notes.md has lines that are in no file of R/en/{CH} "
                 "(use the names and strings of the English rewrite):\n  " + "\n  ".join(missing))
    SNIPPETS.append((body[0].strip() if body else "", len(lines)))


class Page:
    def __init__(self):
        self.shown = []          # English files shown, in order
        self.figs = []           # figures placed
        self.checked = []        # (example, number count) of the Korean output blocks compared with English output
        self.kit = lab_kit(self.shown)
        self.lab_ready = all(e["en_file"] for e in self.kit.examples)

    def code_blocks(self, files) -> str:
        html = []
        for f in files:
            if f in self.shown:
                continue
            self.shown.append(f)
            # the id is the target of the lab blocks' file links (#code-<file>)
            html.append(f'<div class="code" id="{code_id(f)}" data-file="{CH}/{f}"></div>')
        return "\n".join(html)

    def replace_output(self, body: list, examples: list) -> str:
        """The code blocks of the heading's examples in place of the Korean output of the class version."""
        ko = numbers("\n".join(body))
        en = [n for f in examples for n in numbers(read(OUTS / f"{Path(f).stem}.txt"))]
        if ko != en and examples[0] not in NUMBER_EXCEPTIONS:
            sys.exit(f"build.py: the Korean output block for {examples} has other numbers than the English output:\n"
                     f"  notes  : {ko}\n  English: {en}")
        self.checked.append((", ".join(examples), len(ko)))
        return self.code_blocks(examples)

    def blocks(self, lines, heading_files=None) -> str:
        """Markdown block-level conversion of one subsection. heading_files: the English files its heading names;
        the first Korean output block is replaced by the code blocks of the examples among them, and the code blocks
        not placed that way follow at the end."""
        heading_files = heading_files or []
        examples = [f for f in heading_files if f not in HELPERS]
        out, i, n = [], 0, len(lines)
        para = []

        def flush():
            if para:
                text = " ".join(s.strip() for s in para)
                out.append("<p>" + inline(text) + "</p>")
                for name in re.findall(r"그림 `([\w.]+\.png)`", text):
                    if name in FIG_CAPTIONS and name not in self.figs:
                        self.figs.append(name)
                        out.append(figure(name))
                para.clear()

        while i < n:
            line = lines[i]
            s = line.strip()
            if s.startswith("```"):
                flush()
                lang = s[3:].strip() or "text"
                j = i + 1
                while j < n and not lines[j].strip().startswith("```"):
                    j += 1
                body = lines[i + 1:j]
                i = j + 1
                if lang == "text" and any(HANGUL.search(b) for b in body):
                    if examples and not any(f in self.shown for f in examples):
                        out.append(self.replace_output(body, examples))
                    else:
                        # output of an edited copy of the class version, or a quote from the manuscript
                        out.append('<pre class="plain">' + esc("\n".join(body)) + "</pre>")
                    continue
                if lang == "python":
                    check_snippet(body)
                label = {"python": "Python 조각", "bash": "터미널", "text": "출력"}.get(lang, lang)
                out.append(f'<div class="snip"><span class="snip-label">{label}</span>'
                           f'<pre data-lang="{esc(lang)}"><code>{esc(chr(10).join(body))}</code></pre></div>')
                continue
            if s == "$$":
                flush()
                j = i + 1
                while j < n and lines[j].strip() != "$$":
                    j += 1
                out.append('<div class="math">\\[' + esc("\n".join(lines[i + 1:j])) + "\\]</div>")
                i = j + 1
                continue
            if s.startswith("$$") and s.endswith("$$") and len(s) > 4:
                flush()
                out.append('<div class="math">\\[' + esc(s[2:-2].strip()) + "\\]</div>")
                i += 1
                continue
            if s.startswith("|"):
                flush()
                j = i
                while j < n and lines[j].strip().startswith("|"):
                    j += 1
                out.append(render_table(lines[i:j]))
                i = j
                continue
            if LIST_RE.match(line) and not (para and line.startswith(" ")):
                flush()
                items = []
                while i < n:
                    m = LIST_RE.match(lines[i])
                    if m:
                        num = int(m.group(2)[:-1]) if m.group(2)[0].isdigit() else 0
                        items.append([len(m.group(1)), m.group(2)[0].isdigit(), num, m.group(3)])
                        i += 1
                    elif lines[i].startswith("  ") and lines[i].strip() and items:
                        items[-1][3] += " " + lines[i].strip()
                        i += 1
                    else:
                        break
                out.append(render_list(items))
                continue
            if s.startswith("####"):
                flush()
                out.append("<h4>" + inline(s.lstrip("#").strip()) + "</h4>")
            elif s.startswith(">"):
                flush()
                out.append('<blockquote>' + inline(s.lstrip(">").strip()) + "</blockquote>")
            elif s == "---" or not s:
                flush()
            else:
                para.append(line)
            i += 1
        flush()
        rest = [f for f in heading_files if f not in self.shown]
        if rest:
            out.append(self.code_blocks(rest))
        return "\n".join(x for x in out if x)


def heading_files(title: str) -> list[str]:
    names = re.findall(r"`([^`]+\.py)`", title)
    files = []
    for nm in names:
        nm = KO_FILES.get(nm, nm)
        if (EN / CH / nm).is_file():
            files.append(nm)
        else:
            sys.exit(f"build.py: heading names {nm!r}, which is not in R/en/{CH}")
    for key, extra in EXTRA_AT.items():
        if title.startswith(key):
            files += [f for f in extra if f not in files]
    return files


def split_h(lines, mark):
    """[(heading or None, lines)] split at lines starting with mark (not inside code fences)."""
    parts, cur, head = [], [], None
    fence = False
    for line in lines:
        if line.strip().startswith("```"):
            fence = not fence
        if not fence and line.startswith(mark + " "):
            parts.append((head, cur))
            head, cur = line[len(mark) + 1:].strip(), []
        else:
            cur.append(line)
    parts.append((head, cur))
    return parts


def subsection(page: Page, head: str, lines, used_widgets: set) -> str:
    html = [f"<h3>{inline(head)}</h3>", page.blocks(lines, heading_files(head))]
    for key, widget in WIDGET_AT.items():
        if head.startswith(key):
            used_widgets.add(key)
            html.append(f'<div class="widget" data-widget="{widget}"></div>')
    return "\n".join(h for h in html if h)


SESSION_LINE = re.compile(r"^교안: .*?\. 수업일: (.*?)\. 첫 판으로는 (\d+~\d+)쪽입니다\.$")


def session_section(page: Page, title: str, body, used_widgets: set) -> str:
    m = re.match(r"(\d+)차시: (.*?) \((.*)\)$", title)
    num, name, where = m.group(1), m.group(2), m.group(3)
    subs = split_h(body, "###")
    intro = subs[0][1]
    found = [SESSION_LINE.match(ln.strip()) for ln in intro]
    found = [f for f in found if f]
    if len(found) != 1:
        sys.exit(f"build.py: session {num} needs one line '교안: ... 수업일: ... 첫 판으로는 A~B쪽입니다.' in notes.md")
    date, first_deck = found[0].group(1), found[0].group(2)
    intro = [ln for ln in intro if not SESSION_LINE.match(ln.strip())]
    html = ['<section class="chapter">',
            f'<h2 id="s{num}" data-short="{num}차시 {esc(name)}"><span class="num">{num}차시</span>{esc(name)}</h2>',
            f'<p class="where">{inline(where)}. 첫 판(64쪽)으로는 {first_deck}쪽입니다.</p>',
            f'<p class="date"><span class="date-k">수업일</span><span>{inline(date)}</span></p>']
    html.append(page.blocks(intro))
    for head, lines in subs[1:]:
        html.append(subsection(page, head, lines, used_widgets))
    html.append(page.kit.block(int(num)) if page.lab_ready else lab_link_box(page, int(num)))
    html.append("</section>")
    return "\n".join(h for h in html if h)


def quiz_section(q_lines, a_lines) -> str:
    """Numbered questions and answers. A short unnumbered line between questions (like '1차시') starts a group."""
    def items(lines):
        found, cur, group = [], None, ""
        for line in lines:
            m = re.match(r"^(\d+)\.\s+(.*)$", line)
            if m:
                cur = [int(m.group(1)), m.group(2), group]
                found.append(cur)
                group = ""
            elif line.startswith("   ") and line.strip() and cur:
                cur[1] += " " + line.strip()
            elif line.strip() and not line.startswith(" ") and len(line.strip()) <= 30:
                group = line.strip()
                cur = None
        return found
    qs = items(q_lines)
    ans = {num: text for num, text, _ in items(a_lines)}
    out = ['<section class="chapter">', '<h2 id="quiz" data-short="스스로 점검 문제"><span class="num">점검</span>스스로 점검 문제</h2>',
           '<p class="lede">수업 내용을 스스로 확인하는 문제입니다. 먼저 답을 생각한 뒤 펼쳐 보세요.</p>']
    for num, q, group in qs:
        if group:
            out.append(f'<h3>{inline(group)}</h3>')
        a = ans.get(num, "(답 없음)")
        out.append(f'<details class="quiz"><summary>{num}. {inline(q)}</summary><div class="ans">{inline(a)}</div></details>')
    out.append("</section>")
    if len(ans) != len(qs):
        sys.exit(f"build.py: {len(qs)} questions but {len(ans)} answers")
    return "\n".join(out)


def simple_section(page: Page, sid: str, short: str, num: str, title: str, body, lede="") -> str:
    html = ['<section class="chapter">', f'<h2 id="{sid}" data-short="{esc(short)}"><span class="num">{num}</span>{esc(title)}</h2>']
    if lede:
        html.append(f'<p class="lede">{lede}</p>')
    subs = split_h(body, "###")
    html.append(page.blocks(subs[0][1]))
    for head, lines in subs[1:]:
        html.append(f"<h3>{inline(head)}</h3>")
        html.append(page.blocks(lines, heading_files(head)))
    html.append("</section>")
    return "\n".join(h for h in html if h)


def notes_text() -> str:
    text = read(NOTES)
    for old, new in REPLACE:
        if old not in text:
            sys.exit(f"build.py: REPLACE text not in notes.md: {old!r}")
        text = text.replace(old, new)
    return text


def notes_html(page: Page) -> str:
    lines = notes_text().split("\n")
    parts = split_h(lines, "##")
    sections = {h: b for h, b in parts if h}
    out, used_widgets = [], set()
    zero = next(h for h in sections if h.startswith("0."))
    zsubs = split_h(sections[zero], "###")
    # section 0 without its opening list of local source paths (the page header says where things come from) and
    # without the name table meant for the English stage (each code block carries its own name table)
    skipped = [h for h, _ in zsubs[1:] if h.startswith(SKIP_H3_ZERO)]
    if len(skipped) != len(SKIP_H3_ZERO):
        sys.exit(f"build.py: section 0 subsections to skip not found: {SKIP_H3_ZERO}")
    zbody = [ln for h, ls in zsubs[1:] if not h.startswith(SKIP_H3_ZERO) for ln in ["### " + h, *ls]]
    out.append(simple_section(page, "before", "읽기 전에", "0", "읽기 전에: 숫자 차이, 고쳐 읽을 곳, 기호, 쪽수", zbody,
                              "학습자 PC와 강의실 서버, 교안의 숫자가 다른 곳, 교안과 원고에서 고쳐 읽을 곳, 두 교안의 차이, 이 페이지가 쓰는 기호입니다."))
    for h, body in parts:
        if h and re.match(r"\d+차시:", h):
            out.append(session_section(page, h, body, used_widgets))
    for h, body in parts:
        if not h or h.startswith(("0.", *SKIP_H2, "스스로 점검")) or re.match(r"\d+차시:", h):
            continue
        if h.startswith("용어집"):
            out.append(simple_section(page, "terms", "용어집", "용어", "용어집", body))
        else:
            sys.exit(f"build.py: unhandled notes section {h!r}")
    q = next(h for h in sections if h == "스스로 점검 문제")
    a = next(h for h in sections if h.startswith("스스로 점검 문제 답"))
    out.append(quiz_section(sections[q], sections[a]))
    heads = [h for s, body in sections.items() if re.match(r"\d+차시:", s) for h, _ in split_h(body, "###") if h]
    for key in list(EXTRA_AT) + list(WIDGET_AT):
        if sum(h.startswith(key) for h in heads) != 1:
            sys.exit(f"build.py: {sum(h.startswith(key) for h in heads)} notes subsections start with {key!r} (want 1)")
    missing = sorted(set(FIG_CAPTIONS) - set(page.figs))
    if missing:
        sys.exit(f"build.py: figures no paragraph names: {missing}")
    if page.lab_ready:
        unplaced = sorted({e["anchor"] for e in page.kit.examples} - page.kit.placed)
        if unplaced:
            sys.exit(f"build.py: lab examples not placed on the page: {unplaced}")
    return "\n".join(out)


# ------------------------------------------------------------------ the class code lab
def lab_kit(shown: list) -> embed.Kit:
    """The lab kit of this page. A block lists its examples in the order their code blocks appear (shown), and a file
    name links to its code block."""
    def rel(ex):
        return ex["en_file"].split("/", 2)[2] if ex["en_file"] else CLASS_TO_EN.get(ex["file"], ex["file"])

    def href(ex):
        f = rel(ex)
        return "#" + code_id(f) if f in shown else None

    def order(ex):
        f = rel(ex)
        return shown.index(f) if f in shown else len(shown)
    return embed.Kit(CH, code_href=href, moves=LAB_MOVES, titles=LAB_TITLES, sections=LAB_SECTIONS, order=order)


def lab_link_box(page: Page, session: int) -> str:
    """Until the lab data knows the English files of chapter 8: one box per session that names the session's class
    examples (each linked to its code block here) and links to the lab copy page, where the class runs live."""
    kit = page.kit
    examples = kit.session_examples(session)
    if not examples:
        sys.exit(f"build.py: no lab example for session {session}")
    for e in examples:
        kit.placed.add(e["anchor"])

    def name(e):
        en = CLASS_TO_EN.get(e["file"], e["file"])
        if en not in page.shown:
            sys.exit(f"build.py: lab example {e['file']} has no code block on the page")
        link = f'<a href="#{code_id(en)}"><code>{esc(en)}</code></a>'
        return link if en == e["file"] else f"{link}(수업 파일 <code>{esc(e['file'])}</code>)"
    files = ", ".join(name(e) for e in examples)
    recs = [e for e in examples if e["recording"]]
    scenes = [e for e in examples if e["scene"]]
    ran = [e for e in examples if e["run"]["status"] == "ok"]
    parts = [(f"이 차시의 수업 파일 {len(examples)}개({files})는 "
              f'<a href="{LABCOPY_URL}" target="_blank" rel="noopener">강의 코드 실험실 (사본)</a> 페이지에서 수업 판 그대로 볼 수 있습니다.'),
             ("강의실 서버가 이 파일들을 모두 돌렸고, 그 출력과 그림이 실험실에 함께 있습니다." if len(ran) == len(examples) else
              f"강의실 서버는 그 가운데 {len(ran)}개를 돌렸고, 그 출력과 그림이 실험실에 함께 있습니다.")]
    if recs:
        parts.append(", ".join(f"<code>{esc(e['file'])}</code>" for e in recs) + "는 강의실 실행을 3D로 다시 보는 기록(replay)도 있습니다.")
    if scenes:
        parts.append(", ".join(f"<code>{esc(e['file'])}</code>" for e in scenes)
                     + "는 서버가 돌리지 않고 브라우저에서 Q를 바꿔 보는 실험 장면입니다.")
    if session == 5:
        parts.append("강의실 서버는 MuJoCo 3.17.0이라서 얼음판 예제(b20~b22)의 숫자가 이 페이지(MuJoCo 4.0.1)와 다릅니다.")
    parts.append("실험실 사본은 수업 저장소 mujoco_webasm 폴더의 zip 파일을 한 번 골라야 열립니다.")
    return (f'<div class="labnote" data-lab-session="{session}"><p class="labnote-h">강의 코드 실험실</p>'
            f'<p>{" ".join(parts)}</p></div>')


# ------------------------------------------------------------------ code data
def glossary_text() -> tuple[str, str]:
    """The chapter-8 section of the name tables: from en/glossary.md once merged, else from the additions file."""
    head = re.compile(r"^## 8장", re.MULTILINE)
    for path, name in ((GLOSSARY_FILE, "en/glossary.md"), (GLOSSARY_ADDITIONS, "en/08-kalman/glossary-additions.md")):
        m = head.search(read(path))
        if m:
            return read(path)[m.start():], name
    sys.exit("build.py: no '## 8장' section in en/glossary.md or en/08-kalman/glossary-additions.md")


def parse_glossary():
    """Rows of the chapter-8 name tables: (korean, [english names], where used). Only tables whose header row is
    GLOSSARY_HEAD (four columns); the table of names that mean different things has another header and is skipped."""
    text, source = glossary_text()
    end = text.find("\n## ", 1)
    rows, header, prev_table = [], None, False
    for line in text[:end if end > 0 else len(text)].splitlines():
        if not line.strip().startswith("|"):
            prev_table = False
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if not prev_table:
            header, prev_table = cells, True
            continue
        if header != GLOSSARY_HEAD or set("".join(cells)) <= {"-"}:
            continue
        names = [n.strip('"') for n in re.findall(r"`([^`]+)`", cells[1])]
        if names:
            rows.append((cells[0], names, cells[2]))
    if len(rows) < 50:
        sys.exit(f"build.py: only {len(rows)} chapter-8 name rows found in {source}")
    return rows


def glossary_for(fname: str, source: str, rows):
    stem = Path(fname).stem
    token = stem.split("_")[0] if re.match(r"b\d\d_", stem) else stem
    body = source.split("\n", 1)[1]
    picked = []
    for ko, names, where in rows:
        if not any(re.search(r"(?<![\w.])" + re.escape(nm) + r"\b", body) for nm in names):
            continue
        if re.search(r"(?<![\w/])" + re.escape(token) + r"(?![\w])", where) or "모든" in where or "여러" in where:
            picked.append([ko, names])
    return picked


def code_data(files):
    rows = parse_glossary()
    code, blocks, problems = {}, [], []
    gloss_rows = []          # the name pairs used by any file, stored once; each file keeps indices into this list
    for f in files:
        p = EN / CH / f
        if not p.is_file():
            problems.append(f"missing R/en/{CH}/{f}")
            continue
        source = read(p).rstrip("\n")
        head = source.split("\n", 1)[0]
        m = UPSTREAM_RE.search(head)
        if not m:
            problems.append(f"no 'English rewrite of <url>' line in {f}")
        if f in HELPERS:
            kind, output = "helper", ""
        else:
            out_file = OUTS / f"{p.stem}.txt"
            if not out_file.is_file():
                problems.append(f"no output file for {f}")
                continue
            kind, output = "run", read(out_file).rstrip("\n")
        saves = re.findall(r'savefig\(\s*["\']([^"\'{}]+\.png)', source)
        code[f"{CH}/{f}"] = {
            "upstream": m.group(1) if m else "",
            "kind": kind,
            "role": "도우미 모듈" if f in HELPERS else "예제",
            "saves": ", ".join(dict.fromkeys(saves)),
            "note": OUT_NOTE.get(f, ""),
            "glossary": [],
        }
        for pair in glossary_for(f, source, rows):
            if pair not in gloss_rows:
                gloss_rows.append(pair)
            code[f"{CH}/{f}"]["glossary"].append(gloss_rows.index(pair))
        for k, text in (("src", source), ("out", output)):
            if "</script" in text.lower():
                sys.exit(f"build.py: {f} contains </script")
            if text:
                blocks.append(f'<script type="text/plain" data-code-{k}="{CH}/{f}">\n{text}\n</script>')
    if problems:
        sys.exit("build.py: " + "; ".join(problems))
    missing_notes = [f for f in OUT_NOTE if f not in files]
    if missing_notes:
        sys.exit("build.py: OUT_NOTE names files that are not on the page: " + ", ".join(missing_notes))
    data = ("{\n" + ",\n".join(f"{json.dumps(k)}: {json.dumps(v, ensure_ascii=False)}" for k, v in code.items())
            + ',\n"@glossary": [\n' + ",\n".join(json.dumps(pair, ensure_ascii=False) for pair in gloss_rows) + "\n]\n}")
    return data.replace("</", "<\\/"), "\n".join(blocks)


def widget_data() -> str:
    """The 200 standard normal numbers of numpy.random.default_rng(0) (R/lab/data/rng.json), which b09_q_effect.py
    scales by 0.02: the Q widget replays the example with them."""
    rng = json.loads(read(R / "lab" / "data" / "rng.json"))
    if rng.get("formula") != "numpy.random.default_rng(seed).standard_normal(200)":
        sys.exit("build.py: R/lab/data/rng.json holds another sequence than expected")
    data = {"seed0": rng["seeds"]["0"]}           # json keeps every double exactly (shortest round-trip form)
    return json.dumps(data, separators=(",", ":"))


def all_on_page(shown) -> None:
    all_files = sorted(q.name for q in (EN / CH).glob("*.py"))
    missing = [f for f in all_files if f not in shown]
    if missing:
        sys.exit("build.py: English files without a code block on the page: " + ", ".join(missing))


def embed_images(html: str, lab_files: dict) -> str:
    """Figures are copied next to the page as img/<name> (published as supporting files, see publish_files.json),
    so the HTML stays small enough to read in full before publishing. widgets.js is published the same way, and so
    are lab_files ({published path: {"from", "contentType"}}, from the lab kit; empty while the lab link boxes stand
    in for the lab blocks)."""
    img = HERE / "img"
    img.mkdir(exist_ok=True)
    files = {}

    def link(m):
        name = m.group(1)
        p = OUTS / name
        if not p.is_file():
            sys.exit(f"build.py: missing figure {name}")
        (img / name).write_bytes(p.read_bytes())
        files[f"img/{name}"] = (img / name).as_posix()
        return f"img/{name}"
    html = re.sub(r"\{\{IMG:([^}]+)\}\}", link, html)
    for q in img.iterdir():
        if f"img/{q.name}" not in files:
            q.unlink()
    files["widgets.js"] = (HERE / "widgets.js").as_posix()
    files.update(lab_files)
    (HERE / "publish_files.json").write_text(json.dumps(files, indent=1), encoding="utf-8")
    return html


def check_links(content: str, lab_ready: bool) -> None:
    """Every id once, every in-page link to an existing id, every lab example linked to its code block, and every
    slide reference inside the deck."""
    ids = re.findall(r'\sid="([^"]+)"', content)
    doubled = sorted({i for i in ids if ids.count(i) > 1})
    if doubled:
        sys.exit(f"build.py: ids used twice: {doubled}")
    dead = sorted({h for h in re.findall(r'<a href="#([^"]+)"', content) if h not in set(ids)})
    if dead:
        sys.exit(f"build.py: in-page links without a target: {dead}")
    if lab_ready:
        items = re.findall(r'<li class="lab-item" id="([^"]+)">(.*?)</li>', content, flags=re.DOTALL)
        unlinked = [anchor for anchor, body in items if not re.search(r'<code class="lab-file"><a href="#code-', body)]
        if unlinked:
            sys.exit(f"build.py: lab examples whose file name has no code-block link: {unlinked}")
    bad = sorted({p for p in DECK_REFS if not 1 <= p <= DECK_PAGES})
    if bad:
        sys.exit(f"build.py: slide references outside the {DECK_PAGES}-page deck: {bad}")
    spans = re.findall(r'<span class="lab-deck-ref" data-deck="[^"]+" data-deck-page="(\d+)">([^<]*)</span>', content)
    wrong = [(p, t) for p, t in spans if f"{p}쪽" not in t]
    if wrong:
        sys.exit(f"build.py: slide references whose text does not name their page: {wrong[:5]}")


def main():
    page = Page()
    intro = read(HERE / "content" / "00-intro.html")
    content = intro + "\n" + notes_html(page)
    all_on_page(page.shown)
    if page.lab_ready and page.kit.extras_block():
        sys.exit("build.py: every lab example must have a session block (see LAB_MOVES)")
    content = embed_images(content, page.kit.files() if page.lab_ready else {})
    check_links(content, page.lab_ready)
    data, text_blocks = code_data(page.shown)
    page_html = read(HERE / "page.template.html")
    css = web_lines(read(HERE / "style.css"), "style.css")
    if page.lab_ready:
        css += "\n/* class code lab kit (R/lab/lab.css) */\n" + page.kit.style()
    for key, value in (("{{CSS}}", css), ("{{CONTENT}}", content), ("{{CODE_DATA}}", data),
                       ("{{CODE_TEXT}}", text_blocks), ("{{WIDGET_DATA}}", widget_data()),
                       ("{{PAGE_JS}}", read(HERE / "page.js")), ("{{LAB_JS}}", page.kit.scripts() if page.lab_ready else "")):
        if key not in page_html:
            sys.exit(f"build.py: page.template.html has no {key}")
        page_html = page_html.replace(key, value)
    leftover = re.findall(r"(?<![\\\w])\$(?!\s)", re.sub(r"<script[\s\S]*?</script>|<code>[\s\S]*?</code>|<pre[\s\S]*?</pre>", "", page_html))
    if leftover:
        print(f"note: {len(leftover)} '$' signs left outside scripts, code and pre blocks (check math conversion)")
    if not (HERE / "widgets.js").is_file():
        sys.exit("build.py: widgets.js is missing (it is published next to the page)")
    OUT.write_text(page_html, encoding="utf-8", newline="\n")
    widgets = re.findall(r'data-widget="([^"]+)"', content)
    refs = content.count('<span class="lab-deck-ref"')
    print(f"wrote {OUT.name}: {len(page_html.encode('utf-8')):,} bytes, {len(page.shown)} code files, "
          f"{len(widgets)} widget places ({', '.join(widgets)}), {len(page.figs)} figures, {refs} slide references")
    print(f"outputs compared with the notes: {len(page.checked)} examples, {sum(n for _, n in page.checked)} numbers")
    print(f"snippets compared with the English files: {len(SNIPPETS)} snippets, {sum(n for _, n in SNIPPETS)} code lines")
    kit = page.kit
    if page.lab_ready:
        print(f"lab: blocks with {len(kit.placed)} examples, {len(kit.used_recs)} replays, "
              f"live scenes {', '.join(kit.used_scenes) or 'none'}, {len(kit.files())} lab files")
    else:
        print(f"lab: link boxes to labcopy for {len(kit.placed)} examples (R/lab/data/lessons.json has no English "
              "files for chapter 8 yet; see STATE.md)")


if __name__ == "__main__":
    main()
