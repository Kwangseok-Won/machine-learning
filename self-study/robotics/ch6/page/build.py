"""Build urdf.html, the chapter-6 study page (book chapter 6 "URDF and visualization", sessions 24-28,
class days 2026-11-20 and 2026-11-23 morning).

usage: python build.py      writes urdf.html (the page published on claude.ai; it has no Python runner),
                            img/ and publish_files.json (figures, widgets.js and lab files published as supporting files)
Inputs: page.template.html, style.css, page.js, content/*.html (hand-written parts),
content/add/*.html (hand-written additions from the slides, placed by ADD_AT, SESSION_BOXES and SECTION_ADDS),
R/ch6/notes.md (the study notes; each "## NN차시" section becomes one page section),
R/en/06-urdf/ (the English code, read at build time) and its outputs/ (verified stdout, figures),
R/lab (the class code lab kit: one lab block per session with its replays; see R/lab/README.md).
Adapted from R/ch5/page/build.py. Differences: files in subfolders (revised/, supplement28/), URDF and xacro files,
outputs from the ROS stand-in (outputs/ros_standin/, shown as "reproduced without ROS"), figures placed either after
the code block of the script that drew them (FIGS) or at the end of a notes subsection (FIG_AT), the class date line
of each session, and widgets.js as a separate file (published next to the page as a supporting file, so a later widget
update does not change urdf.html). This machine has no ROS 2 and no Docker: the real ROS output of those examples is
the one quoted from the manuscript or slides in notes.md.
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
CH = "06-urdf"
OUTS = EN / CH / "outputs"
NOTES = HERE.parent / "notes.md"
OUT = HERE / "urdf.html"
HANGUL = re.compile("[\uac00-\ud7a3]")
UPSTREAM_RE = re.compile(r"English rewrite of (https://github\.com/playideas/python-book/\S+)")
GLOSSARY_FILE = EN / "glossary.md"

# Korean file names used in the notes headings -> English file (path inside R/en/06-urdf)
KO_FILES = {
    "개정/b00_docker_run_windows.ps1": "revised/b00_docker_run_windows.ps1",
    "두관절팔.urdf": "two_link_arm.urdf",
    "팔URDF.py": "arm_urdf.py",
    "urdf기구학.py": "urdf_kinematics.py",
    "예제팔.urdf.xacro": "example_arm.urdf.xacro",
    "tf도구.py": "tf_tools.py",
    "팔보기.launch.py": "arm_view.launch.py",
    "마이코봇URDF.py": "mycobot_urdf.py",
    "세관절팔.urdf.xacro": "three_joint_arm.urdf.xacro",
}
# English files whose notes heading does not name them (heading prefix -> files, shown after the heading's own files)
EXTRA_AT = {
    "6.2 origin의 rpy는 어떤 회전인가": ["rotation_tools.py"],
    "6.4 목록에서 URDF 글로": ["arm_tools.py"],
    "myCobot 280 M5": ["supplement28/mycobot_mesh_convert.py"],
    "SO-101과 STS3215 서보": ["supplement28/so101_torque.py"],
    "6.9 SO-101 URDF 둘러보기": ["supplement28/so101_calc.py", "supplement28/render_28.py", "supplement28/make_figures_28.py"],
    "6.10 DH 표 (": ["supplement28/fig_dh.py", "supplement28/fig_dh_steps.py"],
    "6.11 실습": ["supplement28/fig_ik_steps.py"],
}
# figures (paths inside outputs/) shown right after the code block of the file that saved them
FIGS = {
    "b20_tf_plot_host.py": [("tf_tree.png", "좌표계 나무와 (30, 45, 60, 0, 45, 0)도 자세의 좌표축. 입력 arm6_tf.npy는 ROS 대신 순기구학으로 만든 것입니다(b19 참고). tf2 값과는 1e-16 자리만 다릅니다.")],
    "b21_mujoco_render_host.py": [("arm6_urdf_mujoco.png", "MuJoCo가 URDF를 읽어 그린 예제 팔의 두 자세. 이 컴퓨터에서 영문판을 실행해 얻은 그림입니다.")],
    "b23_trace_plot_host.py": [("trace.png", "팔과 손끝 궤적, 위에서 본 손끝, 관절 각도. 입력 trace.csv는 ROS 대신 순기구학으로 만든 것입니다(b22 참고).")],
    "supplement28/render_28.py": [
        ("supplement28/so101_render.png", "SO-101을 MuJoCo로 그린 그림(SO-ARM100 저장소의 MJCF와 메시, Apache-2.0)."),
        ("supplement28/mycobot_render.png", "myCobot 280 M5를 MuJoCo로 그린 그림(mycobot_ros2 저장소의 URDF와 메시를 STL로 바꿔 읽음, BSD-2-Clause)."),
    ],
    "supplement28/fig_dh.py": [
        ("supplement28/fig/f9b_mycobot_0deg_rows.png", "F9b. 0도 자세의 myCobot을 표준 DH로 읽은 사슬. 앞(x-z)과 옆(y-z)에서 본 모습과 줄마다 움직인 방향."),
        ("supplement28/fig/f22_standard_modified_dh.png", "F22. 같은 표를 표준 DH와 수정 DH로 읽었을 때의 원점 사슬. 표준은 손끝 (45.6, -63.4, 412.7), 수정은 (-173.8, -131.2, -24.6) mm."),
    ],
    "supplement28/fig_dh_steps.py": [
        (f"supplement28/fig/f23_dh_step_{k}.png", f"F23-{k}. myCobot DH 표를 표준 순서(Rz, Tz, Tx, Rx)로 한 단계씩 따라간 그림 {k}/4. 주황 x축, 청록 z축, 빨강은 이번 움직임입니다.")
        for k in (1, 2, 3, 4)
    ],
    "supplement28/fig_ik_steps.py": [
        ("supplement28/fig/f24_ik_step_1.png", "F24-1. 3관절 팔 역기구학 1~3단계: 허리 각, 세로 평면으로 옮기기, 코사인 법칙으로 팔꿈치 각. 목표 (0.30, 0, 0.05) m."),
        ("supplement28/fig/f24_ik_step_2.png", "F24-2. 4~6단계: 목표 방향 γ, 안쪽 각 β, 어깨 lift = γ - β. 흐린 선은 어깨 한계를 넘는 다른 해입니다."),
    ],
}
# figures shown at the end of a notes subsection, before its code blocks: (path in outputs/, caption)
FIG_AT = {
    "사양표 읽기": [("supplement28/fig/f19_spec_concepts.png",
                   "F19. 사양표의 세 개념: 위에서 본 작업 반경, 가반 무게와 토크 τ = m·g·r, 같은 점으로 10번 보낸 반복 정밀도. 아래 make_figures_28.py가 그렸습니다.")],
    "myCobot 280 M5": [("supplement28/fig/f18_mycobot_labels.png",
                       "F18. myCobot 280 M5의 관절 J1~J6과 한계 각도. render_28.py의 렌더 위에 make_figures_28.py가 이름표를 붙였습니다.")],
    "SO-101과 STS3215 서보": [
        ("supplement28/fig/f17_so101_labels.png", "F17. SO-101의 관절 다섯과 집게, 손끝 좌표계 gripperframe. render_28.py의 렌더 위에 make_figures_28.py가 이름표를 붙였습니다."),
        ("supplement28/fig/f20_holding_torque.png", "F20. 쭉 편 SO-101의 링크 무게중심과 어깨가 버티는 토크 0.85 N·m. 점선은 서보 토크(정격 0.64, 정지 1.62와 1.91 N·m)입니다. make_figures_28.py가 그렸습니다."),
        ("supplement28/fig/f21_timeline.png", "F21. 보강 교안의 사용 사례 쪽 연표(myCobot 280, ALOHA, BridgeData V2, SO-100과 SO-101, LeRobot 해커톤, SmolVLA). make_figures_28.py가 그렸습니다."),
    ],
}
# examples whose output comes from several runs: (command, output file inside outputs/)
OUT_RUNS = {
    "lab28.py": [("python3 /src/lab28.py 0.15", "ros_standin/lab28_0.15.txt"),
                 ("python3 /src/lab28.py 0.18", "ros_standin/lab28_0.18.txt"),
                 ("python3 /src/lab28.py 0.08 upper:=0.25 fore:=0.15", "ros_standin/lab28_0.08_upper0.25_fore0.15.txt")],
}
# English files left off the page on purpose, with the reason shown on the page
NOT_SHOWN = {
    "revised/b20_tf_plot_host.py": "수업에서 쓴 Windows 판입니다. 영문판에서는 한글 글꼴 줄이 빠져 위의 b20_tf_plot_host.py와 코드가 같습니다.",
    "revised/b23_trace_plot_host.py": "수업에서 쓴 Windows 판입니다. 영문판에서는 위의 b23_trace_plot_host.py와 코드가 같습니다.",
    "revised/three_joint_arm.urdf.xacro": "2행 주석의 절 번호(6.11)만 다른 사본입니다. b22와 lab28은 위쪽 폴더의 three_joint_arm.urdf.xacro를 읽습니다.",
    "revised/make_figures.py": "강사가 개정 교안의 그림 F1~F11을 만든 도구입니다. 수업 예제가 아니라서 싣지 않았습니다. 영문판을 돌려 숫자가 원본과 같음을 확인했습니다(en/06-urdf/README.md).",
    "revised/make_figures2.py": "강사가 개정 교안의 그림 F12~F16을 만든 도구입니다. 수업 예제가 아니라서 싣지 않았습니다. 첫 접촉 각도 12.1도와 12.9도를 이 도구로 다시 얻었습니다.",
}
_DOWNLOADED = ("강사의 경로 /tmp/soarm, /tmp/myros2만 2026-11-26에 받은 사본 위치로 바꿔 실행했습니다"
               "(SO-ARM100 커밋 141aea7, mycobot_ros2 커밋 25bec49). 나머지 코드는 위와 같습니다.")
# a sentence shown under the output label of these files
OUT_NOTE = {
    "b10_xacro.sh": "xacro 부분만 실행했습니다. 이 컴퓨터에는 check_urdf가 없어 '--- check_urdf ---' 아래가 비어 있습니다. 원고 출력은 본문에 있습니다.",
    "b20_tf_plot_host.py": "입력 arm6_tf.npy는 b19 대신 ROS 대역으로 만든 것입니다(순기구학 값, tf2 값과 1e-16 자리만 다름).",
    "b23_trace_plot_host.py": "입력 trace.csv는 b22 대신 ROS 대역으로 만든 것입니다(순기구학 값).",
    "supplement28/mycobot_mesh_convert.py": _DOWNLOADED + " 메시 변환에는 trimesh 5.2.2와 pycollada 0.9.3을 썼습니다.",
    "supplement28/so101_torque.py": _DOWNLOADED,
    "supplement28/so101_calc.py": _DOWNLOADED,
    "supplement28/render_28.py": _DOWNLOADED,
    "supplement28/make_figures_28.py": _DOWNLOADED + " 마지막 두 줄의 SO-101 공식 사진은 제조사 제품 사진이라 이 페이지에 싣지 않았습니다.",
}
HELPERS = {"rotation_tools.py", "arm_tools.py", "urdf_kinematics.py", "arm_urdf.py", "tf_tools.py", "mycobot_urdf.py"}
# files that need ROS 2 or Docker and had no stand-in run
NO_RUN = {"b02_check_urdf.sh", "b12_rsp.sh", "b14_launch.sh", "b25_mycobot_check.sh", "arm_view.launch.py",
          "revised/b00_docker_run_windows.ps1"}
# widget placed at the end of the subsection whose heading starts with this text (placeholders; widgets.js fills them)
WIDGET_AT = {
    "6.1 URDF의 네 규칙과 tree": "tree",
    "6.1 규칙 4는 순기구학 한 걸음": "chain",
    "6.2 origin의 rpy는 어떤 회전인가": "rpy",
    "6.3 collision의 안전 여유": "collision",
    "6.3 관성: 돌리기 어려운 정도": "inertia",
    "직접 실행 (슬라이드 45, 46": "torque",
    "6.7 lookup_transform과 역변환": "lookup",
    "6.7 시간을 기억하는 버퍼": "buffer",
    "SO-101과 STS3215 서보": "servo",
    "6.10 DH 표 (": "dh",
    "6.11 실습": "circle",
}
SKIP_H2 = ("위젯 제안", "예제 파일 목록")
SKIP_H3_ZERO = ("영어 이름 대응표",)

# Hand-written additions from the slides (content/add/). The notes stay the study notes; what the slides add and the
# notes lack lives in these files.
ADD_DIR = HERE / "content" / "add"
# (session, heading prefix of a notes subsection) -> [(file, where)]: "end" puts the file after the subsection's text,
# figures and code blocks; ("after", text, closing tag) right after the first closing tag that follows `text`.
ADD_AT = {
    (24, "이 차시가 푸는 문제"): [("fig-day-map.html", "end")],
    (28, "SO-101과 STS3215 서보"): [("slide-arms.html", ("after", "세 팔의 비교(보강 14)", "</p>"))],
}
# every session opens with its goals (the session's cover slide) and closes with its summary (its last slide),
# followed by its lab block
SESSION_BOXES = {n: (f"s{n}-goals.html", f"s{n}-summary.html") for n in range(24, 29)}
# appended to the end of a non-session section (by its id)
SECTION_ADDS = {"terms": "terms-slides.html"}

# The class code lab (R/lab): one block per session of the URDF deck. The kit puts an example in the first session
# whose book range holds its section; the hands-on lab files, the helpers and the files of the revised/ folder, which
# the lab copy lists without a session, go where the notes use them (the code block of a helper, the "직접 실행" part
# of a session, slide 101 for make_figures, the 6.3 collision margin for make_figures2, whose class run recorded the
# first-contact sweep).
LAB_MOVES = {
    "lab-06-lab24": 24, "lab-06-rotation_tools": 24,
    "lab-06-lab25_host": 25, "lab-06-arm_tools": 25, "lab-06-arm_urdf": 25, "lab-06-urdf_kinematics": 25,
    "lab-06-revised-make_figures2": 25,
    "lab-06-lab26": 26, "lab-06-tf_tools": 26, "lab-06-arm_view.launch": 26,
    "lab-06-lab27": 27, "lab-06-revised-b20_tf_plot_host": 27,
    "lab-06-lab28": 28, "lab-06-mycobot_urdf": 28, "lab-06-revised-b23_trace_plot_host": 28,
    "lab-06-revised-make_figures": 28,
}
# Korean titles and book sections for the examples the lab copy lists without them (from the notes and the files).
LAB_TITLES = {
    "lab-06-lab24": "직접 실행 24차시: elbow의 axis를 지우면, rpy (90, 0, 90)도는 어떤 회전인가 (강사 실습 파일)",
    "lab-06-lab25_host": "직접 실행 25차시: 어깨 토크를 두 배로, 아래팔을 두 배 무겁게 (강사 실습 파일)",
    "lab-06-lab26": "직접 실행 26차시: tool_length를 바꾼 손끝, 두관절팔 (90, -90)도의 손끝 (강사 실습 파일)",
    "lab-06-lab27": "직접 실행 27차시: 1.75초의 손끝, 순서를 바꾼 조회 (강사 실습 파일)",
    "lab-06-lab28": "직접 실행 28차시: 원의 반지름과 팔 길이를 바꿔 손끝 궤적 기록 (강사 실습 파일)",
    "lab-06-rotation_tools": "도우미: 회전 행렬 (수업 파일 회전도구.py)",
    "lab-06-arm_tools": "도우미: 3장 기구학 도구 (수업 파일 팔도구.py)",
    "lab-06-arm_urdf": "도우미: 예제 팔 목록을 URDF 글로 (수업 파일 팔URDF.py)",
    "lab-06-urdf_kinematics": "도우미: URDF로 순기구학 (수업 파일 urdf기구학.py)",
    "lab-06-tf_tools": "도우미: tf2에 묻는 도구 셋 (수업 파일 tf도구.py)",
    "lab-06-arm_view.launch": "launch 파일: 예제 팔을 한 번에 띄우기 (수업 파일 팔보기.launch.py)",
    "lab-06-mycobot_urdf": "도우미: myCobot DH 표로 URDF 만들기 (수업 파일 마이코봇URDF.py)",
    "lab-06-revised-b20_tf_plot_host": "tf 좌표계 그림의 Windows 판 (개정 폴더, 영문판 코드는 b20과 같음)",
    "lab-06-revised-b23_trace_plot_host": "손끝 궤적 그림의 Windows 판 (개정 폴더, 영문판 코드는 b23과 같음)",
    "lab-06-revised-make_figures": "강사 그림 도구: 개정 교안 그림 F1~F11 (개정 폴더, 이 페이지에 코드 없음)",
    "lab-06-revised-make_figures2": "강사 그림 도구: 기둥에 처음 닿는 어깨 각도(collision 반지름 0.025와 0.02), "
                                    "개정 교안 그림 F12~F16 (개정 폴더, 이 페이지에 코드 없음)",
}
LAB_SECTIONS = {
    "lab-06-b01_first_urdf": "들어가며",
    "lab-06-lab24": "6.1~6.2", "lab-06-rotation_tools": "6.2",
    "lab-06-lab25_host": "6.3", "lab-06-arm_tools": "6.4", "lab-06-arm_urdf": "6.4", "lab-06-urdf_kinematics": "6.4",
    "lab-06-lab26": "6.5~6.6", "lab-06-tf_tools": "6.6", "lab-06-arm_view.launch": "6.6",
    "lab-06-lab27": "6.7", "lab-06-revised-b20_tf_plot_host": "6.8",
    "lab-06-lab28": "6.11", "lab-06-mycobot_urdf": "6.10", "lab-06-revised-b23_trace_plot_host": "6.11",
}
# Why the failed class runs stopped, from their recorded stderr (lab copy api/run/06-urdf). The skipped ones all need
# ROS 2 modules; the kit says that once per block (group_skipped).
_NO_NPY = "b19가 ROS 2 컨테이너에서 만들어 두는 arm6_tf.npy가 강의실 서버에 없어서, 그 파일을 읽는 줄에서 멈췄습니다."
_NO_CSV = "b22가 ROS 2 컨테이너에서 만들어 두는 trace.csv가 강의실 서버에 없어서, 그 파일을 읽는 줄에서 멈췄습니다."
LAB_REASONS = {
    "lab-06-b04_urdf_mistakes": "강의실 서버에는 ROS 명령 check_urdf가 없어서, 그 명령을 부르는 줄(수업 파일 18행)에서 멈췄습니다.",
    "lab-06-b11_xacro_same": "강의실 서버에는 xacro 명령이 없어서, 그 명령을 부르는 줄(수업 파일 10행)에서 멈췄습니다.",
    "lab-06-b20_tf_plot_host": _NO_NPY,
    "lab-06-revised-b20_tf_plot_host": _NO_NPY,
    "lab-06-b23_trace_plot_host": _NO_CSV,
    "lab-06-revised-b23_trace_plot_host": _NO_CSV,
    "lab-06-revised-make_figures": "이 도구는 예제 파일이 src 폴더 아래에 있다고 보고 src/두관절팔.urdf를 읽는데, "
                                   "강의실 서버의 실행 폴더에는 src 폴더가 없어서 멈췄습니다.",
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

    # a double-backtick span holds a literal backtick (the PowerShell line-continuation character in 24차시)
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


def render_table(rows) -> str:
    cells = [[c.strip() for c in r.strip().strip("|").split("|")] for r in rows]
    head, body = cells[0], cells[2:]
    h = "".join(f"<th>{inline(c)}</th>" for c in head)
    b = "\n".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in row) + "</tr>" for row in body)
    return f'<div class="tbl"><table><thead><tr>{h}</tr></thead><tbody>\n{b}\n</tbody></table></div>'


def figure(name: str, cap: str) -> str:
    return (f'<figure class="fig"><img src="{{{{IMG:{name}}}}}" alt="{esc(cap)}" loading="lazy">'
            f'<figcaption><code>{esc(Path(name).name)}</code> {esc(cap)}</figcaption></figure>')


def lab_kit(shown: list) -> embed.Kit:
    """The lab kit of this page. A block lists its examples in the order their code blocks appear (shown); a file
    name links to its code block, a revised/ copy whose English code equals the main file to that file's block, and
    the two figure tools that are not on the page to the list of files left off the page (#files)."""
    def rel(ex):
        return ex["en_file"].split("/", 2)[2] if ex["en_file"] else ""

    def href(ex):
        f = rel(ex)
        if f in shown:
            return "#" + code_id(f)
        if f.startswith("revised/") and Path(f).name in shown:
            return "#" + code_id(Path(f).name)
        return "#files" if f in NOT_SHOWN else None

    def order(ex):
        f = rel(ex)
        return shown.index(f) if f in shown else len(shown)
    return embed.Kit(CH, code_href=href, moves=LAB_MOVES, titles=LAB_TITLES, sections=LAB_SECTIONS,
                     reasons=LAB_REASONS, order=order, group_skipped=True)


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


def code_id(f: str) -> str:
    """The id of the code block of English file f (a path inside R/en/06-urdf): the lab blocks link to it."""
    return "code-" + Path(f).name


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
                label = {"python": "Python 조각", "xml": "XML 조각", "bash": "터미널", "text": "출력",
                         "powershell": "PowerShell"}.get(lang, lang)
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
    names = re.findall(r"`([^`]+\.(?:py|sh|ps1|urdf|xacro))`", title)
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
    # the session's summary slide, then its class code lab block (examples and replays) close the section
    html.append(read_add(page, summary))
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
                              "슬라이드와 교재를 볼 때 알아 둘 차이, 수업 판과 원고의 차이, 이 페이지가 쓰는 기호입니다."))
    for h, body in parts:
        if h and re.match(r"\d+차시:", h):
            out.append(session_section(page, h, body, used_widgets))
    for h, body in parts:
        if not h or h.startswith(("0.", *SKIP_H2, "스스로 점검")) or re.match(r"\d+차시:", h):
            continue
        if h.startswith("6장 다음"):
            out.append(simple_section(page, "next", "6장 다음", "다음", h, body))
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
    """Rows of the chapter-6 tables in en/glossary.md: (korean, [english names], where used).
    Reads from the "## 6장" heading up to the next "## " heading, so later chapters do not leak in."""
    text = read(GLOSSARY_FILE)
    start = text.find("## 6장")
    if start < 0:
        sys.exit("build.py: en/glossary.md has no '## 6장' section")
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
    p = Path(fname)
    stem = p.name.split(".")[0]
    token = stem.split("_")[0] if re.match(r"(?:b\d\d|lab\d\d)_", stem) else stem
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
    stem = p.name.split(".")[0] if p.suffix in (".urdf", ".xacro") else p.stem
    if f in OUT_RUNS:
        return "standin", "\n\n".join(f"$ {cmd}\n" + read(OUTS / name).rstrip("\n") for cmd, name in OUT_RUNS[f])
    if p.suffix in (".urdf", ".xacro"):
        return "data", ""
    if f in HELPERS:
        return "helper", ""
    if f in NO_RUN:
        return "noros", ""
    sub = p.parent.as_posix()
    for kind, path in (("run", OUTS / (sub if sub != "." else "") / f"{stem}.txt"), ("standin", OUTS / "ros_standin" / f"{stem}.txt")):
        if path.is_file():
            return kind, read(path).rstrip("\n")
    sys.exit(f"build.py: no output file for {f}")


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
        head = "\n".join(source.split("\n", 2)[:2])
        if "English rewrite of" not in head:
            problems.append(f"no 'English rewrite of' line in {f}")
        m = UPSTREAM_RE.search(head)
        kind, output = output_for(f)
        lang = {".py": "python", ".sh": "sh", ".ps1": "ps1", ".urdf": "xml", ".xacro": "xml"}[p.suffix]
        if f.startswith("supplement28/"):
            origin = "28차시 보강 폴더(강의 저장소에 커밋되지 않은 작업 파일, 2026-11-22)의 영문판"
        else:
            origin = "수업 판(강의 저장소 커밋 cf9b115)의 영문판"
        saves = re.findall(r'(?:savefig|save|savetxt)\(\s*(?:OUT_DIR\s*/\s*)?["\']([^"\'{}]+\.(?:png|npy|csv))', source)
        role = ("도우미 모듈" if f in HELPERS else "URDF 파일" if p.suffix == ".urdf" else "xacro 파일" if p.suffix == ".xacro"
                else "셸 스크립트" if lang == "sh" else "PowerShell 명령" if lang == "ps1"
                else "launch 파일" if p.name.endswith(".launch.py")
                else "그림·계산 도구" if f.startswith("supplement28/") else "실습 파일" if p.stem.startswith("lab") else "예제")
        code[f"{CH}/{f}"] = {
            "upstream": m.group(1) if m else "",
            "origin": origin,
            "kind": kind,
            "lang": lang,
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
    data = ("{\n" + ",\n".join(f"{json.dumps(k)}: {json.dumps(v, ensure_ascii=False)}" for k, v in code.items())
            + ',\n"@glossary": [\n' + ",\n".join(json.dumps(pair, ensure_ascii=False) for pair in gloss_rows) + "\n]\n}")
    return data.replace("</", "<\\/"), "\n".join(blocks)


def not_shown_html(shown) -> str:
    all_files = sorted(q.relative_to(EN / CH).as_posix() for pat in ("*.py", "*.sh", "*.ps1", "*.urdf", "*.xacro",
                       "revised/*", "supplement28/*.py") for q in (EN / CH).glob(pat) if q.is_file())
    missing = [f for f in all_files if f not in shown and f not in NOT_SHOWN]
    if missing:
        sys.exit("build.py: English files neither on the page nor in NOT_SHOWN: " + ", ".join(missing))
    items = "".join(f"<li><code>{esc(f)}</code>: {esc(why)}</li>" for f, why in NOT_SHOWN.items())
    return ('<section class="chapter">\n<h2 id="files" data-short="싣지 않은 파일"><span class="num">파일</span>이 페이지에 싣지 않은 영문 파일</h2>\n'
            f'<p class="lede">영문 폴더 <code>self-study/robotics/en/06-urdf/</code>의 파일 가운데 코드 블록이 {len(shown)}개 실렸습니다. '
            'SO-101 공식 사진 두 장(make_figures_28.py가 만드는 SO101_Follower.jpg, SO101_Leader.jpg)은 제조사 제품 사진이라 싣지 않았습니다. '
            '데이터 파일 supplement28/pts.npy(render_28.py가 저장한 관절 축의 화면 좌표)도 코드가 아니라서 싣지 않았습니다. '
            f'나머지 {len(NOT_SHOWN)}개는 이렇습니다.</p>\n<ul>{items}</ul>\n</section>')


def embed_images(html: str, lab_files: dict) -> str:
    """Figures are copied next to the page as img/<name> (published as supporting files, see publish_files.json),
    so the HTML stays small enough to read in full before publishing. widgets.js is published the same way, and so
    are lab_files ({published path: {"from", "contentType"}}, from the lab kit: the class run recordings)."""
    img = HERE / "img"
    img.mkdir(exist_ok=True)
    files = {}

    def link(m):
        name = m.group(1)
        p = OUTS / name
        if not p.is_file():
            sys.exit(f"build.py: missing figure {name}")
        flat = Path(name).name
        if "SO101_" in flat:
            sys.exit("build.py: the SO-101 product photos must not be published")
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


def main():
    page = Page()
    hand = [read(p) for p in sorted((HERE / "content").glob("*.html"))]
    content = hand[0] + "\n" + notes_html(page) + "\n" + "\n".join(hand[1:])
    content += "\n" + not_shown_html(page.shown)
    if page.kit.extras_block():
        sys.exit("build.py: every lab example must have a session block (see LAB_MOVES)")
    content = embed_images(content, page.kit.files())
    ids = re.findall(r'\sid="([^"]+)"', content)
    doubled = sorted({i for i in ids if ids.count(i) > 1})
    if doubled:
        sys.exit(f"build.py: ids used twice: {doubled}")
    dead = sorted({h for h in re.findall(r'<a href="#([^"]+)"', content) if h not in set(ids)})
    if dead:
        sys.exit(f"build.py: in-page links without a target: {dead}")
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
