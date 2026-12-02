"""Build hardware.html, the chapter-7 study page (book chapter 7 "Hardware: servos, sensors, serial communication",
sessions 21-25 of the revised slides, class mornings 2026-11-23, 11-24 and 11-25).

usage: python build.py      writes hardware.html (the page published on claude.ai; it has no Python runner),
                            img/ and publish_files.json (figures and widgets.js, published as supporting files)
Inputs: page.template.html, style.css, page.js, content/*.html (hand-written parts),
content/add/*.html (hand-written additions from the slides, placed by ADD_AT, SESSION_BOXES and SECTION_ADDS;
fig-uart-wave.html is written by fig_uart_wave.py),
R/ch7/notes.md (the study notes; each "## NN차시" section becomes one page section),
R/en/07-hardware/ (the English code, read at build time) and its outputs/ (verified stdout, figures),
R/lab (the class code lab kit: one lab block per session; see R/lab/README.md).
Adapted from R/ch6/page/build.py. Differences: Python files only (the revised/ folder holds instructor revisions),
outputs run either on Windows or in WSL (the fake servo bus needs os.openpty, which Windows lacks), one output from a
pymycobot stand-in (outputs/standin/, first_connection.py needs a real myCobot 280), the chapter-7 name tables of
en/glossary.md (four columns), quiz questions grouped by session, and widgets.js as a separate file (published next
to the page as a supporting file, so a later widget update does not change hardware.html). The chapter-7 lab blocks
have no replay and no live scene, so the lab kit adds no script and no file.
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
CH = "07-hardware"
OUTS = EN / CH / "outputs"
NOTES = HERE.parent / "notes.md"
OUT = HERE / "hardware.html"
HANGUL = re.compile("[\uac00-\ud7a3]")
UPSTREAM_RE = re.compile(r"English rewrite of (https://github\.com/playideas/python-book/\S+)")
GLOSSARY_FILE = EN / "glossary.md"
GLOSSARY_HEAD = ["한국어", "영어", "쓰인 곳", "비고"]

# Korean file names used in the notes headings -> English file (path inside R/en/07-hardware)
KO_FILES = {
    "페테크.py": "feetech.py",
    "가짜서보.py": "fake_servo.py",
    "서보통신.py": "servo_bus.py",
    "가상팔.py": "virtual_arm.py",
    "궤적.py": "trajectory.py",
    "마이코봇프로토콜.py": "mycobot_protocol.py",
    "첫연결.py": "first_connection.py",
    "개정/b09_pty.py": "revised/b09_pty.py",
}
# English files whose notes heading does not name them (heading prefix -> files, shown after the heading's own files)
EXTRA_AT = {
    "직접 실행 (슬라이드 12,": ["lab21a_power.py", "lab21b_wire.py", "lab21c_pwm.py", "lab21d_duty.py"],
}
# figures (paths inside outputs/) shown right after the code block of the file that saved them
FIGS = {
    "b05_pwm_plot.py": [("pwm_servo.png", "폭 1.0, 1.5, 2.0ms의 PWM 파형(주기 20ms). 펄스 폭이 0도, 90도, 180도를 뜻합니다. 이 컴퓨터에서 영문판을 실행해 얻은 그림입니다.")],
    "b16_loop.py": [("servo_loop.png", "50Hz 고리로 돌린 가짜 서보 셋: 한 번에 보낸 계단, 한 주기 5도 제한, 1Hz 사인. WSL에서 영문판을 실행해 얻은 그림입니다.")],
    "lab24a_limit.py": [("lab_servo_loop.png", "한 주기 제한을 10도로 늘린 실습판. 2번 서보가 5도일 때보다 빨리 도착합니다.")],
    "b20_so101_move.py": [("so101_wave.png", "가상 SO-101에 50Hz로 보낸 6초 궤적(쉬는 자세, 준비 자세, 손 흔들기, 다시 쉬는 자세)과 서보가 따라간 각도. 고리는 6.5초(325주기) 동안 돌고, 마지막 0.5초의 목표는 쉬는 자세입니다. WSL에서 영문판을 실행해 얻은 그림입니다.")],
    "lab25b_20hz.py": [("lab_wave.png", "제어 주기를 0.05초(20Hz)로 바꾼 실습판. 같은 궤적을 더 성긴 계단으로 보냅니다.")],
    "b21_so101_faults.py": [("so101_watchdog.png", "나쁜 선과 선 빠짐에서 감시견을 끈 경우와 켠 경우. 왼쪽은 손목 돌림(wrist_roll) 각도, 오른쪽은 가장 빠른 관절의 속도이고, 붉은 띠가 선이 빠진 2.0~2.6초입니다. WSL에서 영문판을 실행해 얻은 그림입니다.")],
}
# figures shown at the end of a notes subsection, before its code blocks: (path in outputs/, caption)
FIG_AT = {}
# English files left off the page on purpose, with the reason shown on the page
NOT_SHOWN = {
    "revised/b05_pwm_plot.py": "개정 판은 한글 글꼴을 운영 체제에 맞춰 고르는 줄만 다릅니다. 영문판 그림에는 한글이 없어 글꼴 줄을 뺐고, 그래서 코드가 위의 b05_pwm_plot.py와 같습니다.",
    "revised/b16_loop.py": "개정 판은 글꼴 줄과 sys.path 줄(위 폴더의 모듈을 찾게 함)만 다릅니다. 영문판은 sys.path 세 줄만 위의 b16_loop.py보다 많고, 출력과 그림이 같습니다.",
    "revised/b20_so101_move.py": "위와 같이 sys.path 세 줄만 b20_so101_move.py보다 많고, 출력과 그림이 같습니다. 11-23판 75쪽의 실행 명령은 이 개정 판을 적었습니다.",
    "revised/b21_so101_faults.py": "위와 같이 sys.path 세 줄만 b21_so101_faults.py보다 많고, 출력과 그림이 같습니다.",
}
def _stale(where: str, source: str, value: str) -> str:
    """Note for a lab file whose comment was copied from the example and not updated with the changed value."""
    return f"{where} {source}에서 그대로 옮겨 온 주석이라 바뀐 값을 따라가지 않았습니다. 값은 {value}입니다. 실행에는 영향이 없습니다."


# a sentence shown under the output label of these files
OUT_NOTE = {
    "b09_pty.py": "리눅스(WSL)에서 돌리면 첫 줄이 False입니다. 원고와 슬라이드 19의 True는 맥의 포트 이름(/dev/ttys003 꼴)일 때입니다. 리눅스와 WSL의 이름은 /dev/pts/3 꼴이라 /dev/tty로 시작하지 않습니다. 아래 revised/b09_pty.py가 고친 판입니다.",
    "revised/b09_pty.py": "포트 이름 검사가 /dev/tty와 /dev/pts를 둘 다 받아 첫 줄이 True입니다. 둘째 줄부터는 위의 b09_pty.py와 같습니다.",
    "b17_retry.py": "WSL에서 약 17초 걸렸습니다. 응답이 사라질 때마다 pyserial이 시간 한계 50ms를 실제 시간으로 다 기다리기 때문입니다(시간 초과 289번 × 0.05초 = 14.5초).",
    "lab24b_retry.py": "WSL에서 약 35초 걸렸습니다(시간 초과 649번 × 0.05초 = 32.5초). " + _stale("7행 주석의 '10%'는", "b17", "0.20"),
    "b21_so101_faults.py": "WSL에서 약 18초 걸렸습니다.",
    "lab21b_wire.py": _stale("5행 주석의 'thin, long wire'는", "b03", "b03의 절반인 0.05옴"),
    "lab21c_pwm.py": _stale("4행 주석(1.0~2.0ms에 0~180도)은", "b04", "0.5~2.5ms에 270도"),
    "lab24a_limit.py": _stale("14행 주석의 '5 degrees'는", "b16", "10도"),
    "lab25a_limit.py": (_stale("13행 주석의 '0.1 s'는", "b21", "0.3초") + " 저장하는 그림 lab_watchdog.png는 위 b21_so101_faults.py의 "
                        "so101_watchdog.png와 바이트까지 같아 다시 싣지 않았습니다. 멈추는 시각(0.1초면 2.08초, 0.3초면 2.28초)이 선이 빠진 "
                        "구간(2.0~2.6초) 안이라, 그동안 어느 쪽도 서보에 명령이 닿지 않기 때문입니다."),
    "b22_mycobot_frames.py": "PYMYCOBOT_SENT(pymycobot이 보낸 바이트)는 원본 파일에 적힌 값입니다. 이 컴퓨터에는 pymycobot이 없어 그 값 자체는 확인하지 못했고, mycobot_protocol.py가 만든 바이트와 같다는 것만 확인했습니다.",
}
HELPERS = {"feetech.py", "fake_servo.py", "servo_bus.py", "virtual_arm.py", "trajectory.py", "mycobot_protocol.py"}
# examples run in WSL (Ubuntu): they open a virtual serial port (os.openpty), which Windows does not have
WSL = {"b09_pty.py", "revised/b09_pty.py", "b12_first_talk.py", "b14_calibrate.py", "b16_loop.py", "b17_retry.py",
       "b19_so101_setup.py", "b20_so101_move.py", "b21_so101_faults.py", "lab23a_tau.py", "lab23c_noalign.py",
       "lab24a_limit.py", "lab24b_retry.py", "lab25a_limit.py", "lab25b_20hz.py"}
# outputs from a stand-in instead of the real hardware: file -> path inside outputs/
STANDIN = {"first_connection.py": "standin/first_connection.txt"}
# widget placed at the end of the subsection whose heading starts with this text (placeholders; widgets.js fills them)
WIDGET_AT = {
    "들어가며: 30도 명령의 실제 모양": "packet",
    "7.1 전선도 저항": "power",
    "7.2 PWM 서보": "pwm",
    "7.2 DC 모터와 모터 드라이버": "dc",
    "7.3 서보 6개 한 주기": "uart",
    "7.3 두 바이트의 함정": "bytes",
    "7.4 체크섬이 잡는 것과 놓치는 것": "checksum",
    "7.5 첫 대화": "step",
    "7.6 보정이 어긋나면": "calib",
    "7.7 50Hz로 서보 셋": "loop",
    "7.8 재시도는 공짜가 아니다": "retry",
    "7.9 가짜 IMU에서 기울기 읽기": "imu",
    "7.12 myCobot 280": "mycobot",
    "7.13 서보 찾고 보정하기": "so101",
    "7.13 선이 나빠지고, 빠지면": "watchdog",
}
SKIP_H2 = ("위젯 제안", "예제 파일 목록")
SKIP_H3_ZERO = ("영어 이름 대응표",)

# Hand-written additions from the slides (content/add/). The notes stay the study notes; what the slides add and the
# notes lack lives in these files ("슬라이드 n" is the revised deck, "11-23판 n" the 11-23 deck).
ADD_DIR = HERE / "content" / "add"
# (session, heading prefix of a notes subsection) -> [(file, where)]: "end" puts the file after the subsection's text,
# figures and code blocks; ("after", text, closing tag) right after the first closing tag that follows `text`.
ADD_AT = {
    (21, "이 차시가 푸는 문제"): [("slide-loop.html", "end"), ("fig-day-map.html", "end")],
    (22, "7.3 UART와 보드레이트"): [("fig-uart-wave.html", "end")],
    (25, "7.11 준비부터 원격 조작까지"): [("slide-resources.html", "end")],
}
# every session opens with its goals (the session's cover slide) and closes with its summary (its last slide),
# followed by its lab block
SESSION_BOXES = {n: (f"s{n}-goals.html", f"s{n}-summary.html") for n in range(21, 26)}
# appended to the end of a non-session section (by its id)
SECTION_ADDS = {"terms": "terms-slides.html"}

# The class code lab (R/lab): one block per session of the revised deck ("hw", sessions 21-25). The kit puts an
# example in the first session whose book range holds its section; the helper modules, which the lab copy lists
# without a session, title or section, go to the session whose notes show their code block.
LAB_MOVES = {
    "lab-07-feetech": 22,
    "lab-07-fake_servo": 23, "lab-07-servo_bus": 23,
    "lab-07-mycobot_protocol": 25, "lab-07-first_connection": 25, "lab-07-virtual_arm": 25, "lab-07-trajectory": 25,
}
LAB_TITLES = {
    "lab-07-feetech": "도우미: Feetech 패킷 만들기와 풀기 (수업 파일 페테크.py)",
    "lab-07-fake_servo": "도우미: 가상 포트 건너편의 가짜 서보와 가짜 버스, 가상 시계 (수업 파일 가짜서보.py)",
    "lab-07-servo_bus": "도우미: 컴퓨터 쪽 서보 버스, 핑과 읽기와 쓰기와 재시도 (수업 파일 서보통신.py)",
    "lab-07-mycobot_protocol": "도우미: myCobot 280 프레임 만들기와 풀기 (수업 파일 마이코봇프로토콜.py)",
    "lab-07-first_connection": "myCobot 280을 처음 켜고 관절 하나 움직이기 (수업 파일 첫연결.py, 실물 팔에서 실행)",
    "lab-07-virtual_arm": "도우미: 가상 SO-101 만들기와 보정, 각도와 눈금 바꾸기 (수업 파일 가상팔.py)",
    "lab-07-trajectory": "도우미: 쉬는 자세에서 준비 자세로, 손 흔들기, 다시 쉬는 자세로 가는 6초 궤적 (수업 파일 궤적.py)",
}
LAB_SECTIONS = {
    "lab-07-feetech": "7.4", "lab-07-fake_servo": "7.5", "lab-07-servo_bus": "7.5",
    "lab-07-mycobot_protocol": "7.12", "lab-07-first_connection": "7.12",
    "lab-07-virtual_arm": "7.13", "lab-07-trajectory": "7.13",
}
# Why the failed class runs stopped, from their recorded stderr (lab copy api/run/07-hardware): the class server ran
# Windows (its paths are C:\Users\...), which has no os.openpty, and it had no pymycobot. Line numbers are those of the
# class files named in the traceback.
_NO_PTY = "강의실 서버는 Windows라서 os.openpty가 없어, "
LAB_REASONS = {
    "lab-07-b09_pty": _NO_PTY + "가상 직렬 포트 한 쌍을 여는 줄(수업 파일 5행)에서 멈췄습니다.",
    "lab-07-b12_first_talk": _NO_PTY + "가짜 서보 버스를 만드는 줄(수업 파일 6행, 가짜서보.py 79행)에서 멈췄습니다.",
    "lab-07-b14_calibrate": _NO_PTY + "가짜 서보 버스를 만드는 줄(수업 파일 9행, 가짜서보.py 79행)에서 멈췄습니다.",
    "lab-07-b16_loop": _NO_PTY + "가짜 서보 버스를 만드는 줄(수업 파일 16행, 가짜서보.py 79행)에서 멈췄습니다.",
    "lab-07-b17_retry": _NO_PTY + "가짜 서보 버스를 만드는 줄(수업 파일 7행, 가짜서보.py 79행)에서 멈췄습니다.",
    "lab-07-b19_so101_setup": _NO_PTY + "가상 팔을 만드는 줄(수업 파일 4행, 가상팔.py 27행)에서 멈췄습니다.",
    "lab-07-b20_so101_move": _NO_PTY + "가상 팔을 만드는 줄(수업 파일 11행, 가상팔.py 27행)에서 멈췄습니다.",
    "lab-07-b21_so101_faults": _NO_PTY + "첫 줄을 찍은 뒤 가상 팔을 만드는 줄(수업 파일 17행, 가상팔.py 27행)에서 멈췄습니다.",
    "lab-07-first_connection": "강의실 서버에는 pymycobot이 깔려 있지 않아, 그 모듈을 불러오는 줄(수업 파일 48행)에서 멈췄습니다.",
}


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


def inline(text: str) -> str:
    """Markdown inline: `code`, $math$, **bold**, [link](url). Code and math are protected first."""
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
    return (f'<figure class="fig"><img src="{{{{IMG:{name}}}}}" alt="{esc(cap)}" width="{width}" height="{height}" loading="lazy">'
            f'<figcaption><code>{esc(Path(name).name)}</code> {esc(cap)}</figcaption></figure>')


def code_id(f: str) -> str:
    """The id of the code block of English file f (a path inside R/en/07-hardware): the lab blocks link to it.
    revised/b09_pty.py and b09_pty.py are both on the page, so the folder is part of the id."""
    return "code-" + f.replace("/", "-")


def lab_kit(shown: list) -> embed.Kit:
    """The lab kit of this page. A block lists its examples in the order their code blocks appear (shown), and a file
    name links to its code block. Every chapter-7 example of the lab copy is a top-level file with a code block here."""
    def rel(ex):
        return ex["en_file"].split("/", 2)[2] if ex["en_file"] else ""

    def href(ex):
        f = rel(ex)
        return "#" + code_id(f) if f in shown else None

    def order(ex):
        f = rel(ex)
        return shown.index(f) if f in shown else len(shown)
    return embed.Kit(CH, code_href=href, moves=LAB_MOVES, titles=LAB_TITLES, sections=LAB_SECTIONS,
                     reasons=LAB_REASONS, order=order)


def read_add(page, name: str) -> str:
    """A hand-written addition from content/add/ (marked as used, so that an unused file stops the build)."""
    p = ADD_DIR / name
    if not p.is_file():
        sys.exit(f"build.py: content/add/{name} is missing")
    page.used_adds.add(name)
    return read(p).strip("\n")


def with_additions(page, session: int, head: str, html: str) -> str:
    """Insert the ADD_AT files of a notes subsection into its HTML."""
    for (num, key), adds in ADD_AT.items():
        if num != session or not head.startswith(key):
            continue
        for name, where in adds:
            add = read_add(page, name)
            if where == "end":
                html = html + "\n" + add
                continue
            _, text, close = where
            start = html.find(text)
            cut = html.find(close, start) if start >= 0 else -1
            if cut < 0:
                sys.exit(f"build.py: ADD_AT {name}: {text!r} or the {close} after it is not in {head!r}")
            cut += len(close)
            html = html[:cut] + "\n" + add + "\n" + html[cut:]
    return html


class Page:
    def __init__(self):
        self.shown = []          # English files shown, in order
        self.used_adds = set()   # ADD_AT, SESSION_BOXES and SECTION_ADDS files placed
        self.kit = lab_kit(self.shown)

    def code_blocks(self, files) -> str:
        html = []
        for f in files:
            if f in self.shown:
                continue
            if any(code_id(f) == code_id(g) for g in self.shown):
                sys.exit(f"build.py: two code blocks would get the id {code_id(f)}")
            self.shown.append(f)
            # the id is the target of the lab blocks' file links (#code-<file>)
            html.append(f'<div class="code" id="{code_id(f)}" data-file="{CH}/{f}"></div>')
            for name, cap in FIGS.get(f, []):
                html.append(figure(name, cap))
        return "\n".join(html)

    def blocks(self, lines, heading_files=None, figs=None) -> str:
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
                    # Korean output quoted from the manuscript or slides, or printed by the Korean class version
                    out.append('<pre class="plain">' + esc("\n".join(body)) + "</pre>")
                    continue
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
        for name, cap in figs or []:
            out.append(figure(name, cap))
        if heading_files:
            out.append(self.code_blocks(heading_files))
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


def heading_figs(title: str):
    return [fig for key, figs in FIG_AT.items() if title.startswith(key) for fig in figs]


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


def subsection(page: Page, session: int, head: str, lines, used_widgets: set) -> str:
    body = with_additions(page, session, head, page.blocks(lines, heading_files(head), heading_figs(head)))
    html = [f"<h3>{inline(head)}</h3>", body]
    for key, widget in WIDGET_AT.items():
        if head.startswith(key):
            used_widgets.add(key)
            html.append(f'<div class="widget" data-widget="{widget}"></div>')
    return "\n".join(h for h in html if h)


def session_section(page: Page, title: str, body, used_widgets: set) -> str:
    m = re.match(r"(\d+)차시: (.*?) \((.*)\)$", title)
    num, name, where = m.group(1), m.group(2), m.group(3)
    subs = split_h(body, "###")
    intro = subs[0][1]
    dates = [ln.strip()[len("수업일:"):].strip() for ln in intro if ln.strip().startswith("수업일:")]
    if len(dates) != 1:
        sys.exit(f"build.py: session {num} needs exactly one '수업일:' line in notes.md, found {len(dates)}")
    intro = [ln for ln in intro if not ln.strip().startswith("수업일:")]
    goals, summary = SESSION_BOXES[int(num)]
    html = ['<section class="chapter">',
            f'<h2 id="s{num}" data-short="{num}차시 {esc(name)}"><span class="num">{num}차시</span>{esc(name)}</h2>',
            f'<p class="where">{inline(where)}</p>',
            f'<p class="date"><span class="date-k">수업일</span><span>{inline(dates[0])}</span></p>',
            read_add(page, goals)]
    html.append(page.blocks(intro))
    for head, lines in subs[1:]:
        html.append(subsection(page, int(num), head, lines, used_widgets))
    # the session's summary slide, then its class code lab block (examples and class run status) close the section
    html.append(read_add(page, summary))
    html.append(page.kit.block(int(num)))
    html.append("</section>")
    return "\n".join(h for h in html if h)


def quiz_section(q_lines, a_lines) -> str:
    """Numbered questions and answers. A short unnumbered line between questions (like '21차시') starts a group."""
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
    if sid in SECTION_ADDS:
        html.append(read_add(page, SECTION_ADDS[sid]))
    html.append("</section>")
    return "\n".join(h for h in html if h)


def notes_html(page: Page) -> str:
    lines = read(NOTES).split("\n")
    parts = split_h(lines, "##")
    sections = {h: b for h, b in parts if h}
    out, used_widgets = [], set()
    zero = next(h for h in sections if h.startswith("0."))
    zsubs = split_h(sections[zero], "###")
    # section 0 without its opening list of local source paths and without the name table meant for the English stage
    # (each code block carries its own name table from en/glossary.md)
    skipped = [h for h, _ in zsubs[1:] if h.startswith(SKIP_H3_ZERO)]
    if len(skipped) != len(SKIP_H3_ZERO):
        sys.exit(f"build.py: section 0 subsections to skip not found: {SKIP_H3_ZERO}")
    zbody = [ln for h, ls in zsubs[1:] if not h.startswith(SKIP_H3_ZERO) for ln in ["### " + h, *ls]]
    out.append(simple_section(page, "before", "읽기 전에", "0", "읽기 전에: 고쳐 읽을 곳, 기호, 쪽수", zbody,
                              "슬라이드와 교재를 볼 때 알아 둘 차이, 두 교안의 차이, 이 페이지가 쓰는 기호입니다."))
    for h, body in parts:
        if h and re.match(r"\d+차시:", h):
            out.append(session_section(page, h, body, used_widgets))
    for h, body in parts:
        if not h or h.startswith(("0.", *SKIP_H2, "스스로 점검")) or re.match(r"\d+차시:", h):
            continue
        if h.startswith("7장 다음"):
            out.append(simple_section(page, "next", "7장 다음", "다음", h, body))
        elif h.startswith("용어집"):
            out.append(simple_section(page, "terms", "용어집", "용어", "용어집", body))
        else:
            sys.exit(f"build.py: unhandled notes section {h!r}")
    q = next(h for h in sections if h == "스스로 점검 문제")
    a = next(h for h in sections if h.startswith("스스로 점검 문제 답"))
    out.append(quiz_section(sections[q], sections[a]))
    heads = [h for s, body in sections.items() if re.match(r"\d+차시:", s) for h, _ in split_h(body, "###") if h]
    for key in list(EXTRA_AT) + list(FIG_AT) + list(WIDGET_AT):
        if sum(h.startswith(key) for h in heads) != 1:
            sys.exit(f"build.py: {sum(h.startswith(key) for h in heads)} notes subsections start with {key!r} (want 1)")
    wanted = {name for adds in ADD_AT.values() for name, _ in adds} | set(SECTION_ADDS.values())
    wanted |= {name for pair in SESSION_BOXES.values() for name in pair}
    if wanted - page.used_adds:
        sys.exit(f"build.py: additions not placed (heading or section not found): {sorted(wanted - page.used_adds)}")
    unused = sorted(p.name for p in ADD_DIR.glob("*.html") if p.name not in wanted)
    if unused:
        sys.exit(f"build.py: content/add files that no table places: {unused}")
    missing = sorted({e["anchor"] for e in page.kit.examples} - page.kit.placed)
    if missing:
        sys.exit(f"build.py: lab examples not placed on the page: {missing}")
    return "\n".join(out)


def parse_glossary():
    """Rows of the chapter-7 name tables in en/glossary.md: (korean, [english names], where used).
    Only the '## 7장' section, and only tables whose header row is GLOSSARY_HEAD (four columns); the table of names
    that mean different things has another header and is skipped."""
    text = read(GLOSSARY_FILE)
    start = text.find("## 7장")
    if start < 0:
        sys.exit("build.py: en/glossary.md has no '## 7장' section")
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
        names = [n.strip('"') for n in re.findall(r"`([^`]+)`", cells[1])]
        if names:
            rows.append((cells[0], names, cells[2]))
    if len(rows) < 50:
        sys.exit(f"build.py: only {len(rows)} chapter-7 name rows found in en/glossary.md")
    return rows


def glossary_for(fname: str, source: str, rows):
    p = Path(fname)
    stem = p.stem
    token = stem.split("_")[0] if re.match(r"(?:b\d\d|lab\d\d[a-z]?)_", stem) else stem
    folder = p.parent.name if p.parent.name else ""
    body = source.split("\n", 1)[1]
    picked = []
    for ko, names, where in rows:
        if not any(re.search(r"(?<![\w.])" + re.escape(nm) + r"\b", body) for nm in names):
            continue
        hit = re.search(r"(?<![\w/])" + re.escape(token) + r"(?![\w])", where)
        if hit or (folder and folder in where) or "모든" in where or "여러" in where:
            picked.append([ko, names])
    return picked


def output_for(f: str):
    """(kind, text) of the verified output shown under the code."""
    p = Path(f)
    if f in HELPERS:
        return "helper", ""
    if f in STANDIN:
        return "standin", read(OUTS / STANDIN[f]).rstrip("\n")
    sub = p.parent.as_posix()
    path = OUTS / (sub if sub != "." else "") / f"{p.stem}.txt"
    if path.is_file():
        return "run", read(path).rstrip("\n")
    sys.exit(f"build.py: no output file for {f}")


def origin_of(head: str) -> str:
    if "instructor lab file" in head:
        return "강사 실습 파일(2026-11-23, 강의 저장소에 커밋되지 않음)의 영문판"
    if "instructor revision" in head:
        return "강사 개정 파일(개정/, 2026-11-23)의 영문판"
    if "class file" in head:
        return "수업용 파일(강의 저장소에 커밋되지 않음)의 영문판"
    if "class version" in head:
        return "수업 판의 영문판(독스트링의 절 번호만 교재 파일과 다름)"
    return "수업 판의 영문판(교재 저장소의 파일과 같음)"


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
        if not head.startswith("# English rewrite of"):
            problems.append(f"no 'English rewrite of' line in {f}")
        m = UPSTREAM_RE.search(head)
        kind, output = output_for(f)
        saves = re.findall(r'savefig\(\s*["\']([^"\'{}]+\.png)', source)
        role = ("도우미 모듈" if f in HELPERS else "개정 파일" if f.startswith("revised/")
                else "실습 파일" if p.stem.startswith("lab") else "예제")
        code[f"{CH}/{f}"] = {
            "upstream": m.group(1) if m else "",
            "origin": origin_of(head),
            "kind": kind,
            "where": "wsl" if f in WSL else "win",
            "lang": "python",
            "role": role,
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


def not_shown_html(shown) -> str:
    all_files = sorted(q.relative_to(EN / CH).as_posix() for pat in ("*.py", "revised/*.py") for q in (EN / CH).glob(pat))
    missing = [f for f in all_files if f not in shown and f not in NOT_SHOWN]
    if missing:
        sys.exit("build.py: English files neither on the page nor in NOT_SHOWN: " + ", ".join(missing))
    items = "".join(f"<li><code>{esc(f)}</code>: {esc(why)}</li>" for f, why in NOT_SHOWN.items())
    return ('<section class="chapter">\n<h2 id="files" data-short="싣지 않은 파일"><span class="num">파일</span>이 페이지에 싣지 않은 영문 파일</h2>\n'
            f'<p class="lede">영문 폴더 <code>self-study/robotics/en/07-hardware/</code>의 파이썬 파일 {len(all_files)}개 가운데 '
            f'코드 블록이 {len(shown)}개 실렸습니다. 나머지 {len(NOT_SHOWN)}개는 강사의 개정 판(<code>revised/</code>)으로, 이렇습니다.</p>\n'
            f'<ul>{items}</ul>\n</section>')


def embed_images(html: str, lab_files: dict) -> str:
    """Figures are copied next to the page as img/<name> (published as supporting files, see publish_files.json),
    so the HTML stays small enough to read in full before publishing. widgets.js is published the same way, and so
    would be lab_files ({published path: {"from", "contentType"}}, from the lab kit; empty for chapter 7)."""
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
    stale = [q.name for q in img.iterdir() if f"img/{q.name}" not in files]
    for name in stale:
        (img / name).unlink()
    files["widgets.js"] = (HERE / "widgets.js").as_posix()
    files.update(lab_files)
    (HERE / "publish_files.json").write_text(json.dumps(files, indent=1), encoding="utf-8")
    return html


def check_links(content: str) -> None:
    """Every id once, every in-page link to an existing id, and every lab example's file name linked to its code."""
    ids = re.findall(r'\sid="([^"]+)"', content)
    doubled = sorted({i for i in ids if ids.count(i) > 1})
    if doubled:
        sys.exit(f"build.py: ids used twice: {doubled}")
    dead = sorted({h for h in re.findall(r'<a href="#([^"]+)"', content) if h not in set(ids)})
    if dead:
        sys.exit(f"build.py: in-page links without a target: {dead}")
    items = re.findall(r'<li class="lab-item" id="([^"]+)">(.*?)</li>', content, flags=re.DOTALL)
    unlinked = [anchor for anchor, body in items if not re.search(r'<code class="lab-file"><a href="#code-', body)]
    if unlinked:
        sys.exit(f"build.py: lab examples whose file name has no code-block link: {unlinked}")


def main():
    page = Page()
    hand = [read(p) for p in sorted((HERE / "content").glob("*.html"))]
    content = hand[0] + "\n" + notes_html(page) + "\n" + "\n".join(hand[1:])
    content += "\n" + not_shown_html(page.shown)
    if page.kit.extras_block():
        sys.exit("build.py: every lab example must have a session block (see LAB_MOVES)")
    content = embed_images(content, page.kit.files())
    check_links(content)
    data, text_blocks = code_data(page.shown)
    page_html = read(HERE / "page.template.html")
    css = web_lines(read(HERE / "style.css"), "style.css") + "\n/* class code lab kit (R/lab/lab.css) */\n" + page.kit.style()
    for key, value in (("{{CSS}}", css), ("{{CONTENT}}", content),
                       ("{{CODE_DATA}}", data), ("{{CODE_TEXT}}", text_blocks), ("{{PAGE_JS}}", read(HERE / "page.js")),
                       ("{{LAB_JS}}", page.kit.scripts())):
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
    print(f"wrote {OUT.name}: {len(page_html.encode('utf-8')):,} bytes, {len(page.shown)} code files, "
          f"{len(widgets)} widget places ({', '.join(widgets)}), {len(re.findall(r'<img ', content))} figures")
    kit = page.kit
    print(f"lab: {len(kit.placed)} examples, {len(kit.used_recs)} replays, live scenes {', '.join(kit.used_scenes) or 'none'}, "
          f"{len(kit.files())} lab files; slide additions {len(page.used_adds)}")


if __name__ == "__main__":
    main()
