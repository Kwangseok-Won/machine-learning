"""Build mujoco.html, the chapter-4 study page (book chapter 4 "MuJoCo basics", sessions 13-18; taught on 2026-11-17
with the day-2 deck, sessions 9-10, and again on 2026-11-18 with the MuJoCo supplement deck, sessions 13-18).

usage: python build.py      writes mujoco.html (the page published on claude.ai; it has no Python runner),
                            img/ and publish_files.json (figures and lab files published as supporting files)
Inputs: page.template.html, style.css, widgets.js, page.js, content/*.html (hand-written parts),
content/add/*.html (hand-written additions from the slides, placed by ADD_AT),
R/ch4/notes.md (the study notes; each "## NN차시" section becomes one page section),
R/en/04-mujoco-basics/*.py (the English code, read at build time) and its outputs/ (verified stdout, figures),
R/lab (the class code lab kit: one lab block per session, the replays and the live scenes; see R/lab/README.md).
Korean output blocks in notes.md (output of the Korean-named original code) are replaced by the English
example code and its verified English output (TEXT_MAP below). Figures are copied to img/.
Sources may mark lines with '/* @if web */' ... '/* @end */' (day-2 convention); only 'web' lines are kept.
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
CH = "04-mujoco-basics"
OUTS = EN / CH / "outputs"
NOTES = HERE.parent / "notes.md"
OUT = HERE / "mujoco.html"
MARKER = re.compile(r"[ \t]*(?:/\*|//|<!--)[ \t]*@(if (?:runner|web)|end)[ \t]*(?:\*/|-->)?[ \t]*\r?")
HANGUL = re.compile("[\uac00-\ud7a3]")

# Korean output block in notes.md (first line prefix) -> English files whose code and verified output replace it.
# None keeps the block as plain text (it is a diagram, not program output).
TEXT_MAP = {
    "0.0초: 각도": ["b01_hello.py"],
    "0도  공 위치": ["v05_pendulum_numbers.py"],
    "5.0초 뒤 진자 각도": ["v01_viewer_pendulum.py"],
    "시간 간격  : 0.002": ["b02_first_scene.py"],
    "질량   8.000": ["b05_geom_mass.py"],
    "바닥: 마찰 0.80": ["b06_default_asset.py"],
    "① XML(글자)": None,
    "가: 0.5초": ["b03_model_data.py"],
    "mjJNT_HINGE": ["b04_joint_types.py"],
    "mj_forward 3번": ["b07_step_forward.py"],
    "간격 0.002초: 높이": ["b08_free_fall.py"],
    "tan 20도": ["b09_slope.py"],
    "기본값 (0.02 1)": ["b10_bounce.py"],
    "0.3초 | 각도": ["v02_control_loop.py"],
    "없는 이름이면": ["b13_pose_read.py", "rotation_tools.py"],
    "관절만   :": ["v04_joint_vs_actuator.py"],
    "0.5초 | motor": ["b14_actuators.py"],
    "kp=  5: 감쇠": ["b15_position_kp.py"],
    "센서 수: 6": ["b16_sensors.py"],
    "걸음 전 자이로": ["b17_gyro_check.py", "quaternion_tools.py", "gyro_data.py"],
    "처음 닿은 시각": ["b18_contacts.py"],
    "한 번 떠는 시간": ["b19_timestep.py"],
    "kv= 20, Euler": ["b20_integrators.py"],
    "진자 하나      :": ["b21_speed.py"],
    "관절: ['shoulder'": ["arm_scene.py", "b22_arm_check.py"],
    "목표 (-45도, 45도)": ["b23_arm_points.py"],
    "팔이 상자에 처음": ["b24_arm_push.py"],
}
# Korean helper file names used by the slides and notes -> English rewrite
KO_FILES = {"팔장면.py": "arm_scene.py", "그림도구.py": "frame_tools.py", "회전도구.py": "rotation_tools.py",
            "쿼터니언도구.py": "quaternion_tools.py", "자이로데이터.py": "gyro_data.py"}
# examples whose verified output comes from several runs: (command, output file)
OUT_RUNS = {
    "v01_viewer_pendulum.py": [("python v01_viewer_pendulum.py --headless", "v01_viewer_pendulum_headless.txt"),
                               ("python v01_viewer_pendulum.py --arm --headless", "v01_viewer_pendulum_arm_headless.txt")],
    "v04_joint_vs_actuator.py": [("python v04_joint_vs_actuator.py", "v04_joint_vs_actuator.txt"),
                                 ("python v04_joint_vs_actuator.py --image", "v04_joint_vs_actuator_image.txt")],
}
# figures saved by the examples (in outputs/) with a Korean caption
FIGS = {
    "b10_bounce.py": [("bounce.png", "튀는 공의 높이. 기본 solref와 바꾼 solref를 비교합니다.")],
    "b11_render.py": [("render_cameras.png", "같은 장면을 두 카메라로 찍은 사진")],
    "b12_frames.py": [("bounce_frames.png", "떨어져 튀는 공을 시간 순서로 찍은 장면들"),
                      ("bounce.gif", "같은 장면을 이어 붙인 움직이는 그림")],
    "b15_position_kp.py": [("position_kp.png", "kp를 바꾼 position 액추에이터의 각도 변화")],
    "b18_contacts.py": [("impact.png", "떨어진 상자의 중심 높이(위)와 바닥이 받는 수직 힘의 합(아래). 점선은 상자 무게입니다.")],
    "b19_timestep.py": [("timestep.png", "timestep에 따른 용수철 공의 위치. 큰 간격에서 폭발합니다.")],
    "b23_arm_points.py": [("arm_points.png", "목표 자세를 차례로 보낼 때 관절 각도와 손끝 궤적")],
    "b24_arm_push.py": [("arm_push_frames.png", "팔이 상자를 밀어 탁자 밖으로 떨어뜨리는 장면")],
    "v02_control_loop.py": [("v02_control_loop.png", "motor PD 제어 루프의 각도와 토크")],
    "v04_joint_vs_actuator.py": [("v04_joint_vs_actuator.png", "왼쪽부터 0초, 관절만 1초 뒤, 액추에이터 1초 뒤")],
}
# widget placed at the end of the subsection whose heading starts with this text
WIDGET_AT = {
    "4.3 믿을 수 있나: 자유 낙하": "fall",
    "4.3 믿을 수 있나: 비탈": "slope",
    "4.3 믿을 수 있나: 튀는 공": "bounce",
    "4.6 position 액추에이터의 kp": "servo",
    "4.9 timestep을 키우면": "timestep",
    "4.9 적분기 고르기": "integrator",
    "4.10 조립 ③": "push",
}
SKIP_H2 = ("위젯 제안",)
GLOSSARY_FILE = EN / "glossary.md"

# Hand-written additions from the slides (content/add/), placed in the notes subsection whose heading starts with the
# key: "end" puts the file after the subsection, ("after", text, closing tag) right after the first closing tag that
# follows `text` in the subsection's HTML. The notes stay the study notes; what the slides add lives in these files.
ADD_DIR = HERE / "content" / "add"
ADD_AT = {
    "뷰어로 첫 만남, 진자 하나": [("fig-pendulum.html", ("after", "줄마다 하는 일(슬라이드 8의 번호)", "</p>"))],
    "MJCF 구조: 팔장면.py 뜯어 보기": [("fig-origins.html", ("after", "는 월드 기준 (0, 0, 0.45)", "</ul>"))],
    "4.2 관절 종류와 qpos 배열의 칸": [("fig-qpos.html", ("after", "출력에서 볼 것", "</ul>"))],
    "4.3 mj_step과 mj_forward": [("fig-step.html", ("after", "mj_step 안에서 일어나는 순서", "</ol>"))],
    "4.4 사진 찍기: Renderer": [("fig-camera.html", ("after", "출력에서 볼 것", "</ul>"))],
    "4.6 position 액추에이터의 kp와 dampratio": [("slide-kp-labels.html", "end")],
    "실습: 완성본을 직접 바꿔 본다": [("slide-exercise-folder.html", "end")],
}

# The class code lab (R/lab): one block per session of the MuJoCo deck. By default the kit puts an example in the
# first deck session whose book range holds its section; the notes discuss these examples in other sessions
# (b03, b04: 14차시; b08 to b10: 15차시), and the instructor supplements, helpers and book-only examples, which the
# deck does not map, go where the notes use them. The three tests stay in the extras block of the file list.
LAB_MOVES = {
    "lab-04-b03_model_data": 14, "lab-04-b04_joint_types": 14,
    "lab-04-b08_free_fall": 15, "lab-04-b09_slope": 15, "lab-04-b10_bounce": 15,
    "lab-04-v01_viewer_pendulum": 13, "lab-04-v05_pendulum_numbers": 13, "lab-04-b06_default_asset": 13,
    "lab-04-v03_skeleton": 14, "lab-04-frame_tools": 15,
    "lab-04-v02_control_loop": 16, "lab-04-rotation_tools": 16, "lab-04-v04_joint_vs_actuator": 16,
    "lab-04-b17_gyro_check": 17, "lab-04-quaternion_tools": 17, "lab-04-gyro_data": 17, "lab-04-b21_speed": 17,
    "lab-04-arm_scene": 18,
}
# Korean titles and book sections for the examples the lab copy lists without them (from the notes' headings).
LAB_TITLES = {
    "lab-04-v01_viewer_pendulum": "뷰어로 첫 만남: 진자 하나 (강사 보충, 슬라이드 7)",
    "lab-04-v05_pendulum_numbers": "진자 그림의 숫자 (강사 보충, 슬라이드 8)",
    "lab-04-b06_default_asset": "기본값과 재질 (교재에만 있음)",
    "lab-04-v03_skeleton": "기본 뼈대 코드: 팔을 30°, 60°로 (강사 보충, 슬라이드 21)",
    "lab-04-frame_tools": "도우미: 여러 장을 격자 그림으로 (수업 파일 그림도구.py)",
    "lab-04-v02_control_loop": "제어 루프 설계: 진자와 motor (강사 보충, 슬라이드 33)",
    "lab-04-rotation_tools": "도우미: 회전 행렬 (수업 파일 회전도구.py)",
    "lab-04-v04_joint_vs_actuator": "관절과 액추에이터는 다르다 (강사 보충, 슬라이드 35)",
    "lab-04-b17_gyro_check": "2장 방식으로 자이로 쌓기 (교재에만 있음)",
    "lab-04-quaternion_tools": "도우미: 쿼터니언 계산 (수업 파일 쿼터니언도구.py)",
    "lab-04-gyro_data": "도우미: 자이로 데이터 (수업 파일 자이로데이터.py)",
    "lab-04-b21_speed": "실제 시간보다 몇 배 빠를까 (교재에만 있음)",
    "lab-04-arm_scene": "도우미: 탁자 위 2관절 팔 장면 (수업 파일 팔장면.py)",
    "lab-04-test_v01_viewer": "v01 테스트 (pytest)",
    "lab-04-test_v02_control_loop": "v02 테스트 (pytest)",
    "lab-04-test_v03_v05": "v03, v05 테스트 (pytest)",
}
LAB_SECTIONS = {"lab-04-b06_default_asset": "4.2", "lab-04-b17_gyro_check": "4.7", "lab-04-b21_speed": "4.9"}
# The one class run that did not finish: the lab ran every file with no arguments and a 60-second limit
# (serve.py of the lab copy: RUN_TIMEOUT = 60), and without --headless v01 runs the viewer loop until its window closes.
LAB_REASONS = {
    "lab-04-v01_viewer_pendulum": "강의실 서버는 인자 없이 실행했고, 그러면 이 파일은 창을 닫을 때까지 끝나지 않는 "
                                  "뷰어 반복문을 돌기 때문에 60초 제한에 걸렸습니다.",
}
LAB_EXTRAS_TITLE = "강의 코드 실험실: 보충 예제의 테스트"


def lab_kit(shown: list) -> embed.Kit:
    """The lab kit of this page. A block lists its examples in the order their code blocks appear (shown)."""
    def order(ex):
        name = ex["en_file"].rsplit("/", 1)[1] if ex["en_file"] else ""
        return shown.index(name) if name in shown else len(shown)
    return embed.Kit(CH, code_href=lambda ex: "#code-" + ex["en_file"].rsplit("/", 1)[1], moves=LAB_MOVES,
                     titles=LAB_TITLES, sections=LAB_SECTIONS, reasons=LAB_REASONS, order=order)


def read(p: Path) -> str:
    return p.read_text(encoding="utf-8")


def for_build(text: str, name: str, mode: str = "web") -> str:
    """Lines meant for the web build, without the marker lines (same convention as the day-2 page)."""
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

    text = re.sub(r"`([^`]+)`", lambda m: stash("<code>" + esc(m.group(1)) + "</code>"), text)
    text = re.sub(r"\$([^$\n]+?)\$", lambda m: stash("\\(" + esc(m.group(1)) + "\\)"), text)
    text = esc(text)
    text = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", r'<a href="\2" target="_blank" rel="noopener">\1</a>', text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"\x00(\d+)\x00", lambda m: keep[int(m.group(1))], text)
    return text


LIST_RE = re.compile(r"^(\s*)([-*]|\d+\.)\s+(.*)$")


def render_list(items) -> str:
    """items: [indent, ordered, number, text]; nested by indent."""
    out, stack = [], []  # stack of (indent, tag)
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
        out.append("<li>" + inline(text))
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
    head, body = cells[0], [c for c in cells[2:]]
    h = "".join(f"<th>{inline(c)}</th>" for c in head)
    b = "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in row) + "</tr>" for row in body)
    return f'<div class="tbl"><table><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table></div>'


class Page:
    def __init__(self):
        self.shown = []          # English files shown, in order
        self.used_text_keys = set()
        self.used_adds = set()   # ADD_AT files placed
        self.kit = lab_kit(self.shown)

    def code_blocks(self, files) -> str:
        html = []
        for f in files:
            if f in self.shown:
                continue
            self.shown.append(f)
            # the id is the target of the lab blocks' file links (#code-<file>)
            html.append(f'<div class="code" id="code-{f}" data-file="{CH}/{f}"></div>')
            for name, cap in FIGS.get(f, []):
                # width and height keep the figure's place before the lazy picture arrives; without them a click in the
                # contents list stops short of its section, because the figures on the way load and push the text down
                # while the page is still scrolling
                width, height = image_size(OUTS / name)
                html.append(f'<figure class="fig"><img src="{{{{IMG:{name}}}}}" alt="{esc(cap)}" width="{width}" height="{height}" '
                            f'loading="lazy">'
                            f'<figcaption><code>{esc(name)}</code> {esc(cap)}</figcaption></figure>')
        return "\n".join(html)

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
                    key = next((k for k in TEXT_MAP if any(b.startswith(k) for b in body)), None)
                    if key is None:
                        sys.exit(f"build.py: notes.md has an unmapped Korean output block: {body[0][:40]!r}")
                    self.used_text_keys.add(key)
                    if TEXT_MAP[key] is None:
                        out.append('<pre class="plain">' + esc("\n".join(body)) + "</pre>")
                    else:
                        out.append(self.code_blocks(TEXT_MAP[key]))
                    continue
                label = {"python": "Python 조각", "xml": "MJCF (XML) 조각", "bash": "터미널", "text": "출력"}.get(lang, lang)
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
    return files


def split_h(lines, mark):
    """[(heading or None, lines)] split at lines starting with mark."""
    parts, cur, head = [], [], None
    for line in lines:
        if line.startswith(mark + " "):
            parts.append((head, cur))
            head, cur = line[len(mark) + 1:].strip(), []
        else:
            cur.append(line)
    parts.append((head, cur))
    return parts


def with_additions(page: Page, head: str, html: str) -> str:
    """The subsection HTML with its ADD_AT files placed (see ADD_AT)."""
    for key, adds in ADD_AT.items():
        if not head.startswith(key):
            continue
        for name, where in adds:
            if name in page.used_adds:
                sys.exit(f"build.py: {name} is placed twice")
            page.used_adds.add(name)
            add = for_build(read(ADD_DIR / name), name).strip()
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


def session_section(page: Page, title: str, body) -> str:
    m = re.match(r"(\d+)차시: (.*?) \((.*)\)$", title)
    num, name, where = m.group(1), m.group(2), m.group(3)
    html = ['<section class="chapter">',
            f'<h2 id="s{num}" data-short="{num}차시 {esc(name)}"><span class="num">{num}차시</span>{esc(name)}</h2>',
            f'<p class="where">{inline(where)}</p>']
    subs = split_h(body, "###")
    html.append(page.blocks(subs[0][1]))
    for head, lines in subs[1:]:
        files = heading_files(head)
        html.append(f"<h3>{inline(head)}</h3>")
        html.append(with_additions(page, head, page.blocks(lines, files)))
        for key, widget in WIDGET_AT.items():
            if head.startswith(key):
                html.append(f'<div class="widget" data-widget="{widget}"></div>')
    # the session's class code lab block (its examples, replays and live scenes) closes the section
    html.append(page.kit.block(int(num)))
    html.append("</section>")
    return "\n".join(h for h in html if h)


def quiz_section(q_lines, a_lines) -> str:
    def items(lines):
        found, cur = [], None
        for line in lines:
            m = re.match(r"^(\d+)\.\s+(.*)$", line)
            if m:
                cur = [int(m.group(1)), m.group(2)]
                found.append(cur)
            elif line.startswith("   ") and line.strip() and cur:
                cur[1] += " " + line.strip()
        return found
    qs, ans = items(q_lines), dict(items(a_lines))
    out = ['<section class="chapter">', '<h2 id="quiz" data-short="스스로 점검 문제"><span class="num">점검</span>스스로 점검 문제</h2>',
           '<p class="lede">수업 내용을 스스로 확인하는 문제입니다. 먼저 답을 생각한 뒤 펼쳐 보세요.</p>']
    for num, q in qs:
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


def notes_html(page: Page) -> str:
    lines = read(NOTES).split("\n")
    parts = split_h(lines, "##")
    sections = {h: b for h, b in parts if h}
    out = []
    zero = next(h for h in sections if h.startswith("0."))
    zsubs = split_h(sections[zero], "###")
    # section 0 without its opening list of local source paths (kept in notes.md)
    zbody = [ln for h, ls in zsubs[1:] for ln in ["### " + h, *ls]]
    out.append(simple_section(page, "before", "읽기 전에", "0", "읽기 전에: 고쳐 읽을 곳, 기호, 이름 대응", zbody,
                              "슬라이드와 교재를 볼 때 알아 둘 차이, 이 페이지가 쓰는 기호, 한국어 이름과 영어 이름의 대응입니다."))
    for h, body in parts:
        if h and re.match(r"\d+차시:", h):
            out.append(session_section(page, h, body))
    for h, body in parts:
        if not h or h.startswith(("0.", *SKIP_H2, "스스로 점검")) or re.match(r"\d+차시:", h):
            continue
        if h.startswith("4장 다음"):
            out.append(simple_section(page, "next", "4장 다음", "다음", h, body))
        elif h.startswith("용어집"):
            out.append(simple_section(page, "terms", "용어집", "용어", "용어집", body))
        elif h.startswith("예제 파일 목록"):
            extra = page.code_blocks(["test_v01_viewer.py", "test_v02_control_loop.py", "test_v03_v05.py"])
            lab_extras = page.kit.extras_block(LAB_EXTRAS_TITLE)
            sec = simple_section(page, "files", "예제 파일 목록", "파일", h, body)
            out.append(sec.replace("</section>", "<h3>강사 보충 예제의 테스트 (pytest)</h3>\n" + extra + "\n"
                                   + lab_extras + "\n</section>"))
        else:
            sys.exit(f"build.py: unhandled notes section {h!r}")
    q = next(h for h in sections if h == "스스로 점검 문제")
    a = next(h for h in sections if h.startswith("스스로 점검 문제 답"))
    out.append(quiz_section(sections[q], sections[a]))
    unused = set(TEXT_MAP) - page.used_text_keys
    if unused:
        sys.exit(f"build.py: TEXT_MAP keys not found in notes.md: {sorted(unused)}")
    unplaced = {name for adds in ADD_AT.values() for name, _ in adds} - page.used_adds
    if unplaced:
        sys.exit(f"build.py: ADD_AT files whose heading is not in notes.md: {sorted(unplaced)}")
    missing = sorted({e["anchor"] for e in page.kit.examples} - page.kit.placed)
    if missing:
        sys.exit(f"build.py: lab examples not placed on the page: {missing}")
    return "\n".join(out)


def parse_glossary():
    """Rows of the chapter-4 tables in en/glossary.md: (korean, [english names], where used).
    Reads from the "## 4장" heading up to the next "## " heading, so later chapters do not leak in."""
    text = read(GLOSSARY_FILE)
    start = text.find("## 4장")
    if start < 0:
        sys.exit("build.py: en/glossary.md has no '## 4장' section")
    end = text.find("\n## ", start + 1)
    section = text[start:] if end < 0 else text[start:end]
    rows = []
    for line in section.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) != 3 or cells[0] in ("한국어", "---") or set(cells[0]) <= {"-"}:
            continue
        names = [n.strip('"') for n in re.findall(r"`([^`]+)`", cells[1])]
        if names:
            rows.append((cells[0], names, cells[2]))
    return rows


def glossary_for(fname: str, source: str, rows):
    stem = Path(fname).stem
    token = stem.split("_")[0] if re.match(r"[bv]\d\d_", stem) else stem
    body = source.split("\n", 1)[1]
    picked = []
    for ko, names, where in rows:
        if not any(re.search(r"(?<![\w.])" + re.escape(nm) + r"\b", body) for nm in names):
            continue
        if re.search(r"(?<![\w])" + re.escape(token) + r"(?![\w])", where) or "모든" in where or "여러" in where:
            picked.append([ko, names])
    return picked


def code_data(files):
    rows = parse_glossary()
    code, blocks, problems = {}, [], []
    for f in files:
        p = EN / CH / f
        if not p.is_file():
            problems.append(f"missing R/en/{CH}/{f}")
            continue
        source = read(p).rstrip("\n")
        m = re.match(r"# English rewrite of (\S+)", source)
        stem = p.stem
        test = stem.startswith("test_")
        helper = not re.match(r"[bv]\d\d_", stem) and not test
        if f in OUT_RUNS:
            output = "\n\n".join(f"$ {cmd}\n" + read(OUTS / name).rstrip("\n") for cmd, name in OUT_RUNS[f])
        elif test:
            output = "$ python -m pytest test_v01_viewer.py test_v02_control_loop.py test_v03_v05.py\n" + read(OUTS / "pytest.txt").rstrip("\n")
        elif helper:
            output = ""
        else:
            op = OUTS / f"{stem}.txt"
            if not op.is_file():
                problems.append(f"no verified output for {f}")
                continue
            output = read(op).rstrip("\n")
        saves = re.findall(r'(?:savefig|frame_grid)\([^)]*?"([^"]+\.(?:png|gif))"', source)
        # the first line names the source: a textbook URL, or (instructor supplements v01-v05 and their tests)
        # a file of the course repository that is not in the textbook repository
        first = re.match(r"# English rewrite of (.+)", source)
        origin = first.group(1).strip() if first else ""
        code[f"{CH}/{f}"] = {
            "upstream": m.group(1) if m and m.group(1).startswith("http") else "",
            "origin": "" if origin.startswith("http") else origin,
            "helper": helper,
            "role": "도우미 모듈" if helper else ("테스트" if test else "예제"),
            "saves": ", ".join(saves),
            "glossary": glossary_for(f, source, rows),
        }
        if not m:
            problems.append(f"no upstream line in {f}")
        for kind, text in (("src", source), ("out", output)):
            if "</script" in text.lower():
                sys.exit(f"build.py: {f} contains </script")
            if text:
                blocks.append(f'<script type="text/plain" data-code-{kind}="{CH}/{f}">\n{text}\n</script>')
    if problems:
        sys.exit("build.py: " + "; ".join(problems))
    data = "{\n" + ",\n".join(f"{json.dumps(k)}: {json.dumps(v, ensure_ascii=False)}" for k, v in code.items()) + "\n}"
    return data.replace("</", "<\\/"), "\n".join(blocks)


def embed_images(html: str, lab_files: dict) -> str:
    """Figures are copied next to the page as img/<name> (published as supporting files, see publish_files.json),
    so the HTML stays small enough to read in full before publishing. lab_files ({published path: {"from",
    "contentType"}}, from the lab kit: class run recordings and the MuJoCo WebAssembly build) join the same list."""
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
    files.update(lab_files)
    (HERE / "publish_files.json").write_text(json.dumps(files, indent=1), encoding="utf-8")
    return html


def main():
    page = Page()
    hand = [for_build(read(p), p.name) for p in sorted((HERE / "content").glob("*.html"))]
    content = hand[0] + "\n" + notes_html(page) + "\n" + "\n".join(hand[1:])
    content = embed_images(content, page.kit.files())
    ids = set(re.findall(r'\sid="([^"]+)"', content))
    dead = [h for h in re.findall(r'<a href="#([^"]+)"', content) if h not in ids]
    if dead:
        sys.exit(f"build.py: in-page links without a target: {sorted(set(dead))}")
    data, text_blocks = code_data(page.shown)
    widgets_js = for_build(read(HERE / "widgets.js"), "widgets.js")
    registry = re.search(r"const REGISTRY = \{([^}]*)\}", widgets_js).group(1)
    known = set(re.findall(r"(\w+):", registry))
    missing = [w for w in re.findall(r'data-widget="([^"]+)"', content) if w not in known]
    if missing:
        print("note: widgets not in widgets.js yet (left as empty boxes removed): " + ", ".join(missing))
        for w in missing:
            content = content.replace(f'<div class="widget" data-widget="{w}"></div>', "")
    page_html = for_build(read(HERE / "page.template.html"), "page.template.html")
    css = for_build(read(HERE / "style.css"), "style.css") + "\n/* class code lab kit (R/lab/lab.css) */\n" + page.kit.style()
    for key, value in (("{{CSS}}", css), ("{{CONTENT}}", content),
                       ("{{CODE_DATA}}", data), ("{{CODE_TEXT}}", text_blocks),
                       ("{{WIDGETS_JS}}", widgets_js), ("{{PAGE_JS}}", for_build(read(HERE / "page.js"), "page.js")),
                       ("{{LAB_JS}}", page.kit.scripts())):
        if key not in page_html:
            sys.exit(f"build.py: page.template.html has no {key}")
        page_html = page_html.replace(key, value)
    leftover = re.findall(r"(?<![\\\w])\$(?!\s)", re.sub(r"<script[\s\S]*?</script>", "", page_html))
    if leftover:
        print(f"note: {len(leftover)} '$' signs left outside scripts (check math conversion)")
    all_py = sorted(p.name for p in (EN / CH).glob("*.py"))
    not_shown = [f for f in all_py if f not in page.shown]
    OUT.write_text(page_html, encoding="utf-8", newline="\n")
    kit = page.kit
    print(f"wrote {OUT.name}: {len(page_html.encode('utf-8')):,} bytes, {len(page.shown)} code files, "
          f"{len(re.findall('data-widget=', content))} widgets; English files not on the page: {', '.join(not_shown) or 'none'}")
    print(f"lab: {len(kit.placed)} examples, {len(kit.used_recs)} replays, live scenes {', '.join(kit.used_scenes) or 'none'}, "
          f"{len(kit.files())} lab files; slide additions {len(page.used_adds)}")


if __name__ == "__main__":
    main()
