"""Build vision.html, the chapter-9 study page (book chapter 9 "Robot vision: measuring the world with a camera",
sessions 6-8 of the course "robot estimation and control", class days 2026-11-30 morning and, as far as the records
tell, 2026-12-01).

usage: python build.py      writes vision.html (the page; it has no Python runner), img/ (the figures, published next
                            to the page as supporting files) and publish_files.json
Inputs: page.template.html, style.css, page.js, widgets.js (inlined into the page), content/00-intro.html (the
hand-written header), R/ch9/notes.md (the study notes; each "## N차시" section becomes one page section),
R/en/09-robot-vision/ (the English code, read at build time; the file table of its README.md maps the Korean file
names) and its outputs/ (verified stdout and figures of the English runs), the chapter-9 name tables (the "## 9장"
section of R/en/glossary.md, or of R/en/09-robot-vision/glossary-additions.md until the join stage has merged it),
and R/course-index/data.json (the class date of each session and the page counts of the chapter-9 decks).

Adapted from R/ch7/page/build.py (sections, code blocks, quiz, glossary per file) and R/ch5/page/build.py (session
dates from the course index, Korean output blocks replaced by code blocks). Differences:
- A Korean output block of notes.md (printed by the Korean class version) is replaced by the code block of the
  English example, whose verified English output the page shows right there (TEXT_MAP). Blocks quoted from the
  manuscript or slides and blocks of runs the notes changed by hand stay as plain text (TEXT_MAP value None). A Korean
  output block that TEXT_MAP does not name stops the build.
- The code block shows its output open and folds the source (page.js), so the numbers the notes discuss stay visible.
- Slide references. The notes write "교안 N쪽" (the deck of 2026-12-01, course index id vision2), "보충판 N쪽" (the
  same deck), "개정판 N쪽" (vision) and "첫 판 N쪽" (vision0). Each single page becomes
  <span class="lab-deck-ref" data-deck data-deck-page>, the marker the lab blocks of the chapter pages and the
  team-project page use; the site build (SP/site/build_site.py with SP/decks/decks_site.py) turns it into a link to
  that slide. A list "교안 12, 13쪽" is written "교안 12쪽, 13쪽" so that every link names its page; a range
  "교안 4~19쪽" stays plain text. The strip of slide thumbnails under each session heading (ids s6, s7, s8) is put
  there by the site build too. The page source carries no other site markup.
- No class code lab block: the classroom lab copy has no chapter-9 examples.
- Python snippets of the notes quote the English files line for line (check_snippet stops the build otherwise), and
  the name table of a code block also carries the names taken over from earlier chapters (INHERITED, COPIED).
"""

import functools
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).parent
R = HERE.parent.parent
EN = R / "en"
CH = "09-robot-vision"
OUTS = EN / CH / "outputs"
NOTES = HERE.parent / "notes.md"
OUT = HERE / "vision.html"
COURSE_DATA = R / "course-index" / "data.json"
HANGUL = re.compile("[\uac00-\ud7a3]")
UPSTREAM_RE = re.compile(r"English rewrite of (https://github\.com/playideas/python-book/\S+)")
GLOSSARY_FILES = [EN / "glossary.md", EN / CH / "glossary-additions.md"]
GLOSSARY_HEAD = ["한국어", "영어", "쓰인 곳", "비고"]
# Modules, functions and constants whose names the chapter-9 section takes over from earlier chapters. The section
# lists them in the sentence that starts with INHERITED_START and has no table row for them; the build reads their
# English names from that sentence and shows the pair in the name table of every file that imports, calls or
# defines the name. (The same sentence also lists variable names such as 이름 -> name: those are left out, because
# one English word stands for several Korean words there; check:ch9 compared them file by file on 2026-12-02.)
INHERITED = ("회전도구", "마이코봇URDF", "깔끔", "변환", "DH_순기구학", "DH_표", "한계_도")
INHERITED_START = "위 장들과 같은 한국어 이름은"
INHERITED_MARK = "@inherited"
# Modules copied from earlier chapters (only their first lines differ): their other names are rows of the earlier
# chapters' tables in en/glossary.md, found by the module name in the 'where used' cell.
COPIED = {"rotation_tools.py": "rotation_tools", "mycobot_urdf.py": "mycobot_urdf"}

# Korean output block of notes.md (a line of it starts with the key) -> the English example whose code block and
# verified output replace it, or None to keep the block as plain text. Every key must match exactly one block.
TEXT_MAP = {
    "컬러 사진: (480, 640, 3) uint8": "b01_first_look.py",
    "카메라 기준 [0.0, 0.0, 1.0] m": "b02_pinhole.py",
    "구슬0: 깊이 0.551m": "b03_K_check.py",
    "가운데에서 100px 안쪽": "b06_distortion_look.py",
    "가운데만 15장 모두  514.8  514.7": None,            # the manuscript and slide 13 (OpenCV 5.0, MuJoCo 3.17)
    "가운데만 15장 모두  514.8  514.8": "b07_calibrate.py",
    "가운데만 15장 모두  514.7  514.8  318.7": None,     # self-run task 3 of session 6 (spread 0.5), changed copy
    "픽셀 (320,240): 깊이 영상 0.6991m": "b08_depth.py",
    "점 개수: 238080": "b09_pointcloud.py",
    "왼눈: 빨간 픽셀 3229개": "b10_stereo.py",
    "가운데 픽셀 하나: 치우침  -45.65mm": "b11_depth_noise.py",
    "빨강 컵 윗면: RGB": "b12_hsv.py",
    "빨강: 넓이   3614px": "b13_contours.py",
    "빨강: 추정 [0.43": "b14_to_robot.py",
    "왼눈: 빨간 픽셀 3215개": None,                      # self-run task 1 of session 7 (baseline 0.12)
    "가운데 픽셀 하나: 치우침 -137.01mm": None,          # self-run task 2 of session 7 (holes 0.20)
    "추정 위치(카메라 기준): [0.307": "b15_aruco.py",
    "쓸 수 있는 자세 12개": "b17_hand_eye.py",
    "점수 0.05 넘는 검출 4개": None,                     # the manuscript and slide 45
    "점수 0.05 넘는 검출 3개": "b18_detector.py",
    "노랑 | [0.62 0.1  0.06] |   0.34cm |   3.43cm": "b19_practice.py",
    "## 관절 각도 잡음 0.0도": "b20_real_calib_dry.py",
    " 0.3m |  221.7px": None,                            # self-run task 1 of session 8 (marker side 0.16)
    "빨강 | [0.45 0.12 0.05] |   0.65cm |   0.01cm": None,  # self-run tasks 2 and 3 of session 8
}
# English files whose notes heading does not name them (heading prefix -> files, shown after the heading's own files)
EXTRA_AT = {
    "9.1 이 장의 장면과 두 카메라 좌표": ["rotation_tools.py"],
}
# figures saved by the examples (paths inside outputs/), shown right after the file's code block
FIGS = {
    "b01_first_look.py": [("head_view.png", ("머리 카메라로 찍은 첫 사진(640 × 480). 탁자 위에 빨간 원기둥(컵), 노란 원기둥, "
                           "초록 상자, 파란 공이 있습니다."))],
    "b06_distortion_look.py": [("distortion.png", ("같은 체커보드를 이상적인 카메라(왼쪽), 왜곡 있는 렌즈(가운데), cv2.undistort로 "
                                "되돌린 사진(오른쪽)으로 그린 것입니다. 가운데 사진에서 보드의 곧은 가장자리가 바깥으로 볼록하게 "
                                "휩니다(술통 왜곡)."))],
    "b08_depth.py": [("depth.png", ("왼쪽은 컬러 사진, 오른쪽은 깊이 영상(m)입니다. 가까운 탁자 앞쪽이 약 0.5m(보라)이고, 탁자 너머 "
                      "바닥은 2m가 넘습니다(노랑). 3m 이상인 곳은 지워서(nan) 하얗게 비었습니다."))],
    "b09_pointcloud.py": [("pointcloud.png", ("깊이 영상을 월드 기준 Point Cloud로 옮겨 그린 것입니다. 물체마다 뒤쪽에 점이 없는 "
                           "빈자리가 있고, 파란 공은 카메라 쪽 앞면에만 점이 있습니다."))],
    "b12_hsv.py": [("hsv_masks.png", ("네 색의 마스크(빨강 3724, 초록 1880, 파랑 2123, 노랑 2010픽셀)입니다. 그림자와 탁자는 "
                    "채도에서 걸러져 물체 하나씩만 남았습니다."))],
    "b13_contours.py": [("contours.png", "찾은 윤곽(자홍색 선)과 중심(+)입니다.")],
    "b19_practice.py": [("practice.png", ("머리 카메라 사진, 손목 카메라 사진, 위에서 본 정답(○)과 두 카메라의 추정(머리 ×, "
                         "손목 +)입니다. 위에서 본 그림에는 x와 y만 있어서 손목 카메라의 위아래 오차는 보이지 않습니다."))],
    "fake_calib_record.py": [("fake_calib_record_00.png", ("가짜 기록의 첫 사진입니다. 9.3절의 왜곡 있는 렌즈로 찍은 체커보드"
                              "(안쪽 꼭짓점 9 × 6)이고, 수업 판이 만든 사진과 바이트까지 같습니다."))],
}
# modules that other files import: their code block has no output of its own
HELPERS = {"vision_scene.py", "rotation_tools.py", "checkerboard.py", "color_finder.py", "aruco_marker.py",
           "hand_eye.py", "object_locator.py", "mycobot_urdf.py", "fake_calib_record.py"}
# output files that are not <stem>.txt, with the kind of run (page.js words the label)
SPECIAL_OUT = {
    "b20_real_calib_dry.py": ("yaml", "b20_real_calib_dry.txt"),
    "real_calibration.py": ("cli", "real_calibration_solve.txt"),
}
# a sentence shown under the output label of these files
OUT_NOTE = {
    "b07_calibrate.py": "원고와 교안 13쪽의 표(위)와는 끝자리가 다릅니다. 원고는 OpenCV 5.0, MuJoCo 3.17에서, 이 실행은 "
                        "OpenCV 5.1, MuJoCo 4.0.1에서 돌린 값입니다.",
    "b18_detector.py": "torchvision의 Faster R-CNN 가중치(74.2MiB)는 노트 단계에서 받아 둔 것을 썼습니다. 검출은 3개이고, "
                       "원고와 교안 45쪽은 4개입니다. 넷째 상자의 점수가 이 환경에서 0.05 밑으로 내려갔습니다.",
    "b20_real_calib_dry.py": "PyYAML 6.0.4를 따로 받아 붙여 돌렸고 1~2분 걸렸습니다. 수업 판은 학습자 PC의 Windows에서 끝까지 "
                             "돌지 않습니다(PyYAML 없음, 한글 이름의 임시 폴더). 그래서 임시 폴더 이름만 영어로 바꾼 수업 판 "
                             "사본의 출력과 견주었고, 숫자 87개가 같았습니다. 'Left in the folder' 줄의 파일 순서는 파일 이름이 "
                             "영어가 되어 수업 판과 다릅니다.",
    "real_calibration.py": "실물 없이 돌릴 수 있는 solve만, fake_calib_record.py로 만든 가짜 기록 둘로 세 번 돌렸습니다. "
                           "rec_clean은 관절 각도 그대로, rec_zero5는 관절 2의 영점이 5도 어긋난 기록이고, 셋째 실행은 "
                           "joint_zero: [0, 5, 0, 0, 0, 0]을 적은 tidy_test.yaml을 함께 줬습니다. check와 collect는 실물 "
                           "myCobot 280, USB 카메라, pymycobot 4.0.7이 있어야 해서 돌리지 못했고, check는 pymycobot을 "
                           "불러오는 줄에서 멈춥니다(마지막 두 줄). PyYAML이 필요합니다.",
}
ROLE = {"real_calibration.py": "실물 보정 프로그램"}
# widget placed at the end of the subsection whose heading starts with this text: (widget, mode or "")
WIDGET_AT = {
    "9.2 주점과 역투영": ("proj", ""),
    "9.3 카메라 보정": ("dist", ""),
    "9.4 스테레오의 거리 오차": ("zsq", "stereo"),
    "9.4 깊이 잡음과 구멍": ("holes", ""),
    "9.5 색 범위 마스크": ("hsv", ""),
    "9.6 표식이 작게 찍힐수록": ("zsq", "marker"),
}
SKIP_H2 = ("위젯 제안", "예제 파일 목록")
SKIP_H3_ZERO = ("영어 이름 대응표",)

# The deck behind each slide reference word, and the course index deck whose sessions give the class dates
DECK_OF = {"교안": "vision2", "보충판": "vision2", "개정판": "vision", "첫 판": "vision0"}
DATE_DECK = "vision2"
SLIDE_RE = re.compile(r"(?<!\w)(?:(개정판|첫 판|보충판) (?:교안 )?|(교안) )(\d+(?:(?:, |~)\d+)*)쪽")
# the course index has no date for session 8: the notes' reading of the records
SESSION_DATE_FALLBACK = {8: ("2026-12-01(화)", ("로 봅니다. 학습자가 12-01에 보충판 교안까지 나갔다고 적었고, 차시별 기록은 "
                                              "없습니다. 11-30의 기록과 맞지 않는 점은 머리말에 적었습니다."))}


def read(p: Path) -> str:
    return p.read_text(encoding="utf-8")


MARKER = re.compile(r"[ \t]*/\*[ \t]*@(if (?:runner|web)|end)[ \t]*\*/[ \t]*\r?")


def web_lines(text: str, name: str) -> str:
    """style.css came from the chapter-7 page, whose '/* @if runner */ ... /* @end */' blocks are for a local page with
    a Python runner: keep the web lines and drop the marker lines (same convention as the day-2 build)."""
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


def esc_attr(s: str) -> str:
    return esc(s).replace('"', "&quot;")


@functools.cache
def english_lines() -> str:
    """Every line of the English files with its blanks squeezed out, for check_snippet."""
    return "\n".join(re.sub(r"\s+", "", ln) for p in sorted((EN / CH).glob("*.py")) for ln in read(p).split("\n"))


def check_snippet(body) -> None:
    """A python snippet of notes.md quotes the English files (since check:ch9, 2026-12-02): every code line, with its
    blanks squeezed and a trailing comment dropped, must occur in a file of R/en/09-robot-vision. Lines that are
    blank, only a comment or only '...' are free. The English files carry '# noqa' comments the snippets leave out."""
    for ln in body:
        s = ln.strip()
        if not s or s.startswith("#") or s == "...":
            continue
        code = re.sub(r"\s+", "", re.sub(r"\s+#.*$", "", s))
        if code not in english_lines():
            sys.exit(f"build.py: the snippet line {s!r} of notes.md is not in the English files (R/en/{CH}). "
                     "Quote the file as it is, or change the file and its outputs first")


def course_data() -> dict:
    return json.loads(read(COURSE_DATA))


DECK_PAGES = {d["id"]: d["pages"] for d in course_data()["decks"] if d["id"] in set(DECK_OF.values())}
if set(DECK_PAGES) != set(DECK_OF.values()):
    sys.exit(f"build.py: {COURSE_DATA} lacks decks {sorted(set(DECK_OF.values()) - set(DECK_PAGES))}")
SLIDE_COUNT = {deck: 0 for deck in DECK_PAGES}


def slide_refs(text: str) -> str:
    """Mark each single-page slide reference with the site kit's marker (see the module docstring)."""
    def swap(m):
        word = m.group(1) or m.group(2)
        deck = DECK_OF[word]
        prefix = m.group(0)[:m.start(3) - m.start(0)]
        out = []
        for i, token in enumerate(m.group(3).split(", ")):
            lead = prefix if i == 0 else ""
            if "~" in token:
                a, b = (int(x) for x in token.split("~"))
                if not 1 <= a < b <= DECK_PAGES[deck]:
                    sys.exit(f"build.py: slide range {m.group(0)!r} is outside deck {deck} ({DECK_PAGES[deck]} pages)")
                out.append(f"{lead}{token}쪽")
                continue
            n = int(token)
            if not 1 <= n <= DECK_PAGES[deck]:
                sys.exit(f"build.py: slide reference {m.group(0)!r} names no page of deck {deck}")
            SLIDE_COUNT[deck] += 1
            out.append(f'<span class="lab-deck-ref" data-deck="{deck}" data-deck-page="{n}">{lead}{n}쪽</span>')
        return ", ".join(out)
    return SLIDE_RE.sub(swap, text)


def inline(text: str) -> str:
    """Markdown inline: `code`, $math$, **bold**, [link](url), slide references. Code and math are protected first."""
    keep = []

    def stash(html):
        keep.append(html)
        return f"\x00{len(keep) - 1}\x00"

    text = re.sub(r"`([^`]+)`", lambda m: stash("<code>" + esc(m.group(1)) + "</code>"), text)
    text = re.sub(r"\$\$(.+?)\$\$", lambda m: stash("\\[" + esc(m.group(1)) + "\\]"), text)
    text = re.sub(r"\$([^$\n]+?)\$", lambda m: stash("\\(" + esc(m.group(1)) + "\\)"), text)
    text = esc(text)
    text = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", r'<a href="\2" target="_blank" rel="noopener">\1</a>', text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = slide_refs(text)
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
    h = "".join(f"<th>{inline(c)}</th>" for c in head)
    b = "\n".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in row) + "</tr>" for row in body)
    return f'<div class="tbl"><table><thead><tr>{h}</tr></thead><tbody>\n{b}\n</tbody></table></div>'


def figure(name: str, cap: str) -> str:
    # width and height keep the figure's place before the lazy picture arrives; without them a click in the
    # contents list stops short of its section, because the figures on the way load and push the text down
    # while the page is still scrolling
    width, height = image_size(OUTS / name)
    return (f'<figure class="fig"><img src="{{{{IMG:{name}}}}}" alt="{esc_attr(cap)}" width="{width}" height="{height}" '
            f'loading="lazy">'
            f'<figcaption><code>{esc(Path(name).name)}</code> {esc(cap)}</figcaption></figure>')


def code_id(f: str) -> str:
    return "code-" + f


def _ko_files() -> dict:
    """Korean file name -> English file name, from the file table of the English README."""
    text = read(EN / CH / "README.md")
    pairs = re.findall(r"^\|\s*`([^`]+\.py)`\s*\|\s*`([^`]+\.py)`\s*\|", text, flags=re.MULTILINE)
    table = {ko: en for ko, en in pairs if HANGUL.search(ko)}
    if len(table) < 10:
        sys.exit(f"build.py: only {len(table)} Korean file names in R/en/{CH}/README.md")
    return table


KO_FILES = _ko_files()


def session_dates() -> dict:
    """{session: (date, rest of the sentence)} for sessions 6-8, from the course index data (deck DATE_DECK)."""
    data = course_data()
    days = {d["label"]: d for d in data["days"]}
    deck = next((d for d in data["decks"] if d["id"] == DATE_DECK), None)
    if deck is None:
        sys.exit(f"build.py: {COURSE_DATA} has no deck {DATE_DECK!r}")
    out = {}
    for s in deck["sessions"]:
        parts = []
        for when in s["dates"]:
            label, _, part = when.partition(" ")
            if label not in days:
                sys.exit(f"build.py: {COURSE_DATA}: session {s['n']} names an unknown day {when!r}")
            day = days[label]
            parts.append(f"{day['date']}({day['weekday']}) {part}".strip())
        if parts:
            out[s["n"]] = (", ".join(parts), "")
        elif s["n"] in SESSION_DATE_FALLBACK:
            out[s["n"]] = SESSION_DATE_FALLBACK[s["n"]]
    return out


class Page:
    def __init__(self):
        self.shown = []           # English files shown, in order
        self.used_keys = []       # TEXT_MAP keys matched, in order
        self.dates = session_dates()

    def code_blocks(self, files) -> str:
        html = []
        for f in files:
            if f in self.shown:
                continue
            self.shown.append(f)
            html.append(f'<div class="code" id="{code_id(f)}" data-file="{CH}/{f}"></div>')
            for name, cap in FIGS.get(f, []):
                html.append(figure(name, cap))
        return "\n".join(html)

    def text_block(self, body) -> str:
        """A Korean output block: the English example's code block, or the block itself as plain text."""
        keys = [k for k in TEXT_MAP if any(b.startswith(k) for b in body)]
        if len(keys) != 1:
            sys.exit(f"build.py: Korean output block starting {body[0]!r} matches {len(keys)} TEXT_MAP keys (want 1)")
        self.used_keys.append(keys[0])
        target = TEXT_MAP[keys[0]]
        if target is None:
            return '<pre class="plain">' + esc("\n".join(body)) + "</pre>"
        if target in self.shown:
            sys.exit(f"build.py: {target} would get a second code block (TEXT_MAP key {keys[0]!r})")
        return self.code_blocks([target])

    def blocks(self, lines, heading_files=None) -> str:
        """Markdown block-level conversion of one subsection."""
        out, i, n = [], 0, len(lines)
        para = []

        def flush():
            if para:
                out.append("<p>" + inline(" ".join(s.strip() for s in para)) + "</p>")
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
                    out.append(self.text_block(body))
                    continue
                label = {"python": "Python 조각", "bash": "터미널", "text": "출력"}.get(lang)
                if label is None:
                    sys.exit(f"build.py: code fence language {lang!r} is not handled")
                if lang == "python":
                    check_snippet(body)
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
                out.append('<div class="math">\\[' + esc(s[2:-2]) + "\\]</div>")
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
            if s.startswith("#"):
                sys.exit(f"build.py: heading {s!r} inside a subsection is not handled")
            if s.startswith(">"):
                flush()
                out.append('<blockquote>' + inline(s.lstrip(">").strip()) + "</blockquote>")
            elif s == "---" or not s:
                flush()
            else:
                para.append(line)
            i += 1
        flush()
        if heading_files:
            out.append(self.code_blocks(heading_files))
        return "\n".join(x for x in out if x)


def heading_files(title: str) -> list[str]:
    names = re.findall(r"`([^`]+\.py)`", title)
    files = []
    for nm in names:
        nm = KO_FILES.get(nm, nm)
        if not (EN / CH / nm).is_file():
            sys.exit(f"build.py: heading names {nm!r}, which is not in R/en/{CH}")
        files.append(nm)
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
    for key, (widget, mode) in WIDGET_AT.items():
        if head.startswith(key):
            used_widgets.add(key)
            extra = f' data-mode="{mode}"' if mode else ""
            html.append(f'<div class="widget" data-widget="{widget}"{extra}></div>')
    return "\n".join(h for h in html if h)


def session_section(page: Page, title: str, body, used_widgets: set) -> str:
    m = re.match(r"(\d+)차시: (.*?) \((.*)\)$", title)
    if not m:
        sys.exit(f"build.py: session heading {title!r} is not '<n>차시: <name> (<where>)'")
    num, name, where = m.group(1), m.group(2), m.group(3)
    n = int(num)
    if n not in page.dates:
        sys.exit(f"build.py: no class date for session {n} (course index deck {DATE_DECK} or SESSION_DATE_FALLBACK)")
    date, rest = page.dates[n]
    subs = split_h(body, "###")
    intro = subs[0][1]
    said = [ln for ln in intro if "수업일:" in ln]
    if len(said) != 1 or f"수업일: {date}" not in said[0]:
        sys.exit(f"build.py: session {n}: notes.md should say '수업일: {date}' once in the session's opening lines")
    html = ['<section class="chapter">',
            f'<h2 id="s{num}" data-short="{num}차시 {esc(name)}"><span class="num">{num}차시</span>{esc(name)}</h2>',
            f'<p class="where">{inline(where)}</p>',
            f'<p class="date"><span class="date-k">수업일</span><span>{esc(date + rest)}</span></p>',
            page.blocks(intro)]
    for head, lines in subs[1:]:
        html.append(subsection(page, head, lines, used_widgets))
    html.append("</section>")
    return "\n".join(h for h in html if h)


def quiz_section(q_lines, a_lines) -> str:
    """Numbered questions and answers. A short unnumbered line between questions (like '6차시') starts a group."""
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
            out.append(f"<h3>{inline(group)}</h3>")
        a = ans.get(num, "(답 없음)")
        out.append(f'<details class="quiz"><summary>{num}. {inline(q)}</summary><div class="ans">{inline(a)}</div></details>')
    out.append("</section>")
    if len(ans) != len(qs) or set(ans) != {num for num, _, _ in qs}:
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


def notes_html(page: Page) -> str:
    lines = read(NOTES).split("\n")
    parts = split_h(lines, "##")
    sections = {h: b for h, b in parts if h}
    out, used_widgets = [], set()
    zero = next(h for h in sections if h.startswith("0."))
    zsubs = split_h(sections[zero], "###")
    # section 0 without its opening list (local source paths; the header of the page says the essentials) and without
    # the name table meant for the English stage (each code block carries its own name table)
    skipped = [h for h, _ in zsubs[1:] if h.startswith(SKIP_H3_ZERO)]
    if len(skipped) != len(SKIP_H3_ZERO):
        sys.exit(f"build.py: section 0 subsections to skip not found: {SKIP_H3_ZERO}")
    zbody = [ln for h, ls in zsubs[1:] if not h.startswith(SKIP_H3_ZERO) for ln in ["### " + h, *ls]]
    out.append(simple_section(page, "before", "읽기 전에", "0", "읽기 전에: 실행 환경, 고쳐 읽을 곳, 기호, 쪽수", zbody,
                              "예제를 돌린 환경, 원고 숫자와의 차이, 교안과 원고를 볼 때 고쳐 읽을 곳, 세 교안의 차이, 이 페이지가 쓰는 "
                              "기호와 쪽수 대응입니다."))
    for h, body in parts:
        if h and re.match(r"\d+차시:", h):
            out.append(session_section(page, h, body, used_widgets))
    for h, body in parts:
        if not h or h.startswith(("0.", *SKIP_H2, "스스로 점검")) or re.match(r"\d+차시:", h):
            continue
        if h.startswith("9장 다음"):
            out.append(simple_section(page, "next", "9장 다음", "다음", h, body))
        elif h.startswith("용어집"):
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
    for key in TEXT_MAP:
        if page.used_keys.count(key) != 1:
            sys.exit(f"build.py: TEXT_MAP key {key!r} matched {page.used_keys.count(key)} blocks (want 1)")
    return "\n".join(out)


def parse_glossary():
    """Rows of the chapter-9 name tables: (korean, [english names], where used). Read from the '## 9장' section of
    en/glossary.md, or of en/09-robot-vision/glossary-additions.md before the join stage merges it; only tables whose
    header row is GLOSSARY_HEAD (four columns). The table of names that mean different things has another header."""
    for path in GLOSSARY_FILES:
        text = read(path) if path.is_file() else ""
        start = text.find("\n## 9장")
        if start >= 0:
            break
    else:
        sys.exit("build.py: no '## 9장' section in en/glossary.md or en/09-robot-vision/glossary-additions.md")
    end = text.find("\n## ", start + 1)
    rows, header, prev_table = [], None, False
    for line in text[start:end if end > 0 else len(text)].splitlines():
        if not line.strip().startswith("|"):
            prev_table = False
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if not prev_table:
            header, prev_table = cells, True
            continue
        if header != GLOSSARY_HEAD or set("".join(cells)) <= {"-"}:
            continue
        names = [nm.strip('"') for nm in re.findall(r"`([^`]+)`", cells[1])]
        if names:
            rows.append((cells[0], names, cells[2]))
    if len(rows) < 50:
        sys.exit(f"build.py: only {len(rows)} chapter-9 name rows found")
    # names taken over from earlier chapters: the section lists them in one sentence, not in its tables
    sentence = next((p for p in text[start:end if end > 0 else len(text)].split("\n\n") if p.startswith(INHERITED_START)), "")
    said = dict(re.findall(r"`([^`]+)` → `([^`]+)`", sentence.split(")")[0]))
    missing = [ko for ko in INHERITED if ko not in said]
    if missing:
        sys.exit(f"build.py: the chapter-9 glossary section no longer says how it writes {missing} ('{INHERITED_START} ...')")
    rows += [(ko, [said[ko]], INHERITED_MARK) for ko in INHERITED]
    shared = read(GLOSSARY_FILES[0])
    return rows, copied_rows(shared.split("\n## 9장")[0])


def copied_rows(earlier: str) -> dict:
    """For the modules of COPIED: the name rows of the earlier chapters' tables whose 'where used' cell names the module."""
    found = {f: [] for f in COPIED}
    for line in earlier.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")] if line.strip().startswith("|") else []
        if len(cells) < 3 or set("".join(cells)) <= {"-", ":"}:
            continue
        names = [nm.strip('"') for nm in re.findall(r"`([^`]+)`", cells[1])]
        for f, module in COPIED.items():
            if names and re.search(r"(?<![\w/])" + re.escape(module) + r"(?![\w])", cells[2]) and cells[0] not in [k for k, _ in found[f]]:
                found[f].append((cells[0], names))
    return found


def uses_inherited(nm: str, body: str) -> bool:
    """A module, function or constant taken over from earlier chapters counts when the code imports, calls or defines it."""
    e = re.escape(nm)
    return bool(re.search(rf"^(?:from {e} import|import {e}\b)|^from \w+ import [^\n]*\b{e}\b|(?<![\w.]){e}\(|^{e} = ", body, re.MULTILINE))


def glossary_for(fname: str, source: str, rows, copied):
    stem = Path(fname).stem
    token = stem.split("_")[0] if re.match(r"b\d\d_", stem) else stem
    body = source.split("\n", 1)[1]
    picked = []
    for ko, names, where in rows:
        if where == INHERITED_MARK:
            if uses_inherited(names[0], body):
                picked.append([ko, names])
            continue
        if not any(re.search(r"(?<![\w.])" + re.escape(nm) + r"\b", body) for nm in names):
            continue
        if re.search(r"(?<![\w/])" + re.escape(token) + r"(?![\w])", where) or "모든" in where or "여러" in where:
            picked.append([ko, names])
    for ko, names in copied.get(fname, []):
        here = [nm for nm in names if re.search(r"(?<![\w.])" + re.escape(nm) + r"\b", body)]
        shown = {nm for _, shown_names in picked for nm in shown_names}
        if here and not set(here) <= shown:
            picked.append([ko, here])
    if fname in COPIED and len(picked) < 3:
        sys.exit(f"build.py: only {len(picked)} name rows found for {fname} in the earlier chapters' tables of en/glossary.md")
    return picked


def output_for(f: str):
    """(kind, text) of the verified output shown under the code."""
    if f in HELPERS:
        return "helper", ""
    kind, name = SPECIAL_OUT.get(f, ("run", f"{Path(f).stem}.txt"))
    path = OUTS / name
    if not path.is_file():
        sys.exit(f"build.py: no output file {path.name} for {f}")
    # the files as first written on 2026-12-02 ended their lines with CR CR LF (stdout captured on Windows and written
    # in text mode); read as text they would show a blank line after every line. check:ch9 rewrote them with LF the
    # same day, and the replace stays as a guard for a file that is captured that way again
    text = path.read_bytes().decode("utf-8").replace("\r\r\n", "\n").replace("\r\n", "\n")
    if "\r" in text:
        sys.exit(f"build.py: {path.name} has a carriage return that is not part of a line end")
    return kind, text.rstrip("\n")


def origin_of(head: str) -> str:
    if "class file" in head:
        return "수업용 파일(교재 저장소에는 없음, 강의 저장소 커밋 1143bf5)의 영문판"
    return "수업 판의 영문판(교재 저장소의 파일과 같음)"


def code_data(files):
    rows, copied = parse_glossary()
    code, blocks, problems = {}, [], []
    gloss_rows = []          # the name pairs used by any file, stored once; each file keeps indices into this list
    for f in files:
        p = EN / CH / f
        if not p.is_file():
            problems.append(f"missing R/en/{CH}/{f}")
            continue
        source = read(p).rstrip("\n")
        head = source.split("\n", 1)[0]
        if not head.startswith("# English rewrite of"):
            problems.append(f"no 'English rewrite of' line in {f}")
        m = UPSTREAM_RE.search(head)
        kind, output = output_for(f)
        saves = re.findall(r'savefig\(\s*["\']([^"\'{}]+\.png)', source)
        role = ROLE.get(f, "모듈" if f in HELPERS else "예제")
        code[f"{CH}/{f}"] = {
            "upstream": m.group(1) if m else "",
            "origin": origin_of(head),
            "kind": kind,
            "role": role,
            "saves": ", ".join(dict.fromkeys(saves)),
            "note": OUT_NOTE.get(f, ""),
            "glossary": [],
        }
        for pair in glossary_for(f, source, rows, copied):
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


def check_all_shown(shown) -> None:
    all_files = sorted(q.name for q in (EN / CH).glob("*.py"))
    missing = [f for f in all_files if f not in shown]
    if missing:
        sys.exit("build.py: English files without a code block on the page: " + ", ".join(missing))


def embed_images(html: str) -> str:
    """Figures are copied next to the page as img/<name> (published as supporting files, see publish_files.json),
    so the HTML stays small enough to read in full before publishing."""
    img = HERE / "img"
    img.mkdir(exist_ok=True)
    files = {}

    def link(m):
        name = m.group(1)
        p = OUTS / name
        if not p.is_file():
            sys.exit(f"build.py: missing figure {name}")
        flat = Path(name).name
        (img / flat).write_bytes(p.read_bytes())
        files[f"img/{flat}"] = (img / flat).as_posix()
        return f"img/{flat}"
    html = re.sub(r"\{\{IMG:([^}]+)\}\}", link, html)
    for q in img.iterdir():
        if f"img/{q.name}" not in files:
            q.unlink()
    (HERE / "publish_files.json").write_text(json.dumps(files, indent=1) + "\n", encoding="utf-8")
    return html


def check_links(content: str) -> None:
    """Every id once and every in-page link to an existing id."""
    ids = re.findall(r'\sid="([^"]+)"', content)
    doubled = sorted({i for i in ids if ids.count(i) > 1})
    if doubled:
        sys.exit(f"build.py: ids used twice: {doubled}")
    dead = sorted({h for h in re.findall(r'<a href="#([^"]+)"', content) if h not in set(ids)})
    if dead:
        sys.exit(f"build.py: in-page links without a target: {dead}")


def main():
    page = Page()
    hand = [read(p) for p in sorted((HERE / "content").glob("*.html"))]
    content = hand[0] + "\n" + notes_html(page) + "\n" + "\n".join(hand[1:])
    check_all_shown(page.shown)
    content = embed_images(content)
    check_links(content)
    data, text_blocks = code_data(page.shown)
    page_html = read(HERE / "page.template.html")
    for key, value in (("{{CSS}}", web_lines(read(HERE / "style.css"), "style.css")), ("{{CONTENT}}", content),
                       ("{{CODE_DATA}}", data), ("{{CODE_TEXT}}", text_blocks),
                       ("{{WIDGETS_JS}}", read(HERE / "widgets.js")), ("{{PAGE_JS}}", read(HERE / "page.js"))):
        if key not in page_html:
            sys.exit(f"build.py: page.template.html has no {key}")
        page_html = page_html.replace(key, value)
    leftover = re.findall(r"(?<![\\\w])\$(?!\s)", re.sub(r"<script[\s\S]*?</script>|<code>[\s\S]*?</code>|<pre[\s\S]*?</pre>", "", page_html))
    if leftover:
        print(f"note: {len(leftover)} '$' signs left outside scripts, code and pre blocks (check math conversion)")
    OUT.write_text(page_html, encoding="utf-8", newline="\n")
    widgets = re.findall(r'data-widget="([^"]+)"', content)
    print(f"wrote {OUT.name}: {len(page_html.encode('utf-8')):,} bytes, {len(page.shown)} code files, "
          f"{len(widgets)} widget places ({', '.join(widgets)}), {len(re.findall(r'<img ', content))} figures, "
          f"slide references {sum(SLIDE_COUNT.values())} ({', '.join(f'{k} {v}' for k, v in SLIDE_COUNT.items())})")


if __name__ == "__main__":
    main()
