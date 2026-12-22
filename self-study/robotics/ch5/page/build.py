"""Build ros2.html, the chapter-5 study page (book chapter 5 "ROS 2 basics", sessions 19-23, class days 2026-11-19
and, for the launch part, 2026-11-20 morning).

usage: python build.py      writes ros2.html (the page published on claude.ai; it has no Python runner),
                            img/ and publish_files.json (figures and lab files published as supporting files)
Inputs: page.template.html, style.css, widgets.js, page.js, content/*.html (hand-written parts),
content/add/*.html (hand-written additions from the slides, placed by ADD_AT, SESSION_BOXES and SECTION_ADDS),
R/ch5/notes.md (the study notes; each "## NN차시" section becomes one page section),
R/en/05-ros2-basics/ (the English code, read at build time) and its outputs/ (verified stdout, figures),
R/course-index/data.json (the class date of each session), and
R/lab (the class code lab kit: one lab block per session; see R/lab/README.md).
Adapted from R/ch4/page/build.py. ROS 2 and Docker run inside WSL on this machine (since 2026-12-01; the Windows side
has neither). On 2026-12-02 (stage fix:ch56) every example of the English rewrite ran in the course image, one fresh
container per example; outputs/container_runs.json lists the runs. A code block shows the container output with a
note (RUN_NOTES) that compares it with the output quoted from the manuscript or slides in notes.md (the quoted blocks
stay as plain text blocks). The node and launch files have no run of their own: their block points to the scripts
that run them (RUN_BY).
upstream_v3c05.txt lists the files of the textbook folder build-src/vol3/v3c05 (GitHub, fetched 2026-11-26), so the
build links each English file to its textbook original without going online.
"""

import json
import re
import sys
from pathlib import Path
from urllib.parse import quote

HERE = Path(__file__).parent
R = HERE.parent.parent
sys.path.insert(0, str(R / "lab"))
import embed  # noqa: E402  (the lab kit, R/lab/embed.py)

EN = R / "en"
CH = "05-ros2-basics"
OUTS = EN / CH / "outputs"
NOTES = HERE.parent / "notes.md"
OUT = HERE / "ros2.html"
MARKER = re.compile(r"[ \t]*(?:/\*|//|<!--)[ \t]*@(if (?:runner|web)|end)[ \t]*(?:\*/|-->)?[ \t]*\r?")
HANGUL = re.compile("[\uac00-\ud7a3]")
UPSTREAM = "https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c05/"
UPSTREAM_NAMES = {ln.strip() for ln in (HERE / "upstream_v3c05.txt").read_text(encoding="utf-8").splitlines()
                  if ln.strip() and not ln.startswith("#")}
# files the instructor changed for the class (notes.md section 0, "\uc218\uc5c5 \ud310(\ucee4\ubc0b \ud310)\uacfc \uc6d0\uace0\uc758 \ucc28\uc774")
CLASS_CHANGED = {"b16_sim_time.py", "b23_practice_plot_host.py", "motor_switch.py", "move_server.py", "move_client.py",
                 "point_robot_launch.py", "simulator_node.py"}
# notes.md wording meant for the English stage -> page wording (each must still be found in notes.md)
NOTES_TEXT = {
    "### \uc601\uc5b4 \uc774\ub984 \ub300\uc751\ud45c (\ub2e4\uc74c \ub2e8\uacc4\uc758 \uc601\ubb38 \ucf54\ub4dc\uc6a9)": "### \uc601\uc5b4 \uc774\ub984 \ub300\uc751\ud45c",
    "| \ud55c\uae00 \ud30c\uc77c | \uc601\ubb38 \ud30c\uc77c \uc81c\uc548 | \uc8fc\uc694 \uc2dd\ubcc4\uc790 |": "| \ud55c\uae00 \ud30c\uc77c | \uc601\ubb38 \ud30c\uc77c | \uc8fc\uc694 \uc2dd\ubcc4\uc790 |",
    "\ubc14\uafc0 \uac83\uc740 \ud30c\uc77c \uc774\ub984\uacfc \ud30c\uc774\uc36c \uc2dd\ubcc4\uc790, \ucd9c\ub825 \ubb38\uc790\uc5f4\uc785\ub2c8\ub2e4.": "\ubc14\uafbc \uac83\uc740 \ud30c\uc77c \uc774\ub984\uacfc \ud30c\uc774\uc36c \uc2dd\ubcc4\uc790, \ucd9c\ub825 \ubb38\uc790\uc5f4\uc785\ub2c8\ub2e4.",
}

# Korean output block in notes.md (first line prefix) -> English files whose code and verified output replace it.
# None keeps the block as plain text (it is a diagram, not program output).
TEXT_MAP = {}
# Korean helper file names used by the slides and notes -> English rewrite
KO_FILES = {}  # filled from R/en/05-ros2-basics/README.md below
# The container runs of 2026-12-02 (stage fix:ch56): file -> [{output, command, image, exit, ...}]
RUNS = json.loads((OUTS / "container_runs.json").read_text(encoding="utf-8"))
# host examples keep their Windows output as the main output (the class runs them on Windows)
HOST = {"b23_practice_plot_host.py"}
# node, launch and helper files that the example scripts run: their output is in the script's code block
RUN_BY = {
    "first_node.py": ["b04_run_first.sh"],
    "int_field_publish.py": ["b07_msg_int.sh"],
    "battery_publisher.py": ["b08_battery_pubsub.sh", "b18_package.sh", "b20_launch.sh"],
    "battery_monitor.py": ["b08_battery_pubsub.sh", "b10_topic_cli.sh", "b18_package.sh", "b20_launch.sh"],
    "motor_server.py": ["b13_service.sh"],
    "motor_switch.py": ["b13_service.sh"],
    "speed_limiter.py": ["b14_param_cli.sh"],
    "move_server.py": ["b19_action.sh"],
    "move_client.py": ["b19_action.sh"],
    "battery_launch.py": ["b20_launch.sh"],
    "sensor_node.py": ["b21_practice_check.sh", "b22_practice_gains.sh", "b25_record.sh"],
    "judge_node.py": ["b21_practice_check.sh", "b22_practice_gains.sh", "b25_record.sh", "b26_replay.sh"],
    "simulator_node.py": ["b21_practice_check.sh", "b22_practice_gains.sh", "b25_record.sh"],
    "point_robot_launch.py": ["b21_practice_check.sh", "b22_practice_gains.sh", "b25_record.sh"],
    "log_node.py": ["b24_log_levels.sh"],
    "bag_view.py": ["b25_record.sh", "b26_replay.sh"],
}
# files that were not run, with the reason shown under the code
NO_RUN = {
    "b02_docker_run.sh": "호스트에서 이미지를 만들고(docker build) 컨테이너를 여는 명령이라 실행하지 않았습니다. 학습자 PC에는 "
                         "수업 이미지가 이미 있어서, 이미지를 다시 만들지 않고 WSL의 docker run으로 다른 예제를 돌렸습니다.",
    "b02_docker_run_windows.ps1": "Windows PowerShell에서 이미지를 만들고 컨테이너를 여는 명령이라 실행하지 않았습니다. 학습자 PC의 "
                                  "Docker는 WSL 안에 있어서 같은 docker run 줄(--network none, 폴더를 /src에 연결)을 WSL에서 썼습니다.",
}
_SAME_MS = "원고 출력과 같습니다. 출력 문구만 영문판의 영어입니다."
# what the container run shows next to the output quoted in notes.md (the Korean class version ran the same way
# and printed the same numbers)
RUN_NOTES = {
    "b01_one_program.py": "원고와 슬라이드 5의 출력과 같고, 2026-11-24에 Windows의 Python 3.14에서 돌린 출력과 글자까지 같습니다.",
    "b03_env_check.sh": "배포판, 파이썬 판, 통신 미들웨어는 원고와 같습니다. 패키지 수는 199개로 슬라이드 17과 같고 원고의 197개와 "
                        "다릅니다. 이 수는 이미지에 깔린 패키지에 따라 달라집니다. 2026-12-01에 lyrical-sys 이미지에서 돌린 수업 판은 "
                        "200개였습니다.",
    "b04_run_first.sh": "원고와 슬라이드 20의 출력과 같습니다(다섯 줄).",
    "b05_interface_show.sh": "칸(field) 줄은 원고 출력과 같습니다. 다른 점은 셋입니다. 메시지 타입 수가 188개로 슬라이드 27과 같고 원고의 "
                             "172개와 다릅니다. 이 이미지의 Twist와 PointStamped 정의에는 원고 블록에 없는 설명 주석이 한 줄씩 있습니다. "
                             "제목 줄(##)은 수업 판 스크립트의 문구라 원고 블록보다 깁니다.",
    "b06_msg_python.py": _SAME_MS,
    "b07_msg_int.sh": "결과는 원고, 슬라이드와 같습니다. 정수 1을 넣는 것은 되고, 발행할 때 C 코드의 검사(Assertion PyFloat_Check)에 "
                      "걸려 프로세스가 상태 134로 끝나고, ROS_PYTHON_CHECK_FIELDS=1이면 넣는 순간 AssertionError가 납니다. 글이 다른 "
                      "곳은 수업 판 스크립트 때문입니다. 원고는 sed로 Assertion 줄 앞의 파일 경로를 잘랐고, 수업 판은 자르지 않습니다. "
                      "[stderr]의 Aborted 줄은 프로세스가 끝났을 때 bash가 찍은 줄입니다.",
    "b08_battery_pubsub.sh": "원고와 슬라이드 37의 출력과 같습니다.",
    "b09_name_rule.py": _SAME_MS + " [stderr]의 RuntimeWarning은 이름이 거절된 노드를 만들다 멈출 때 rclpy가 찍는 경고입니다. "
                        "원고 블록에는 표준 출력만 있습니다.",
    "b10_topic_cli.sh": _SAME_MS + " 평균 10Hz와 12.399999618530273도 같습니다.",
    "b11_qos_reliability.py": _SAME_MS + " [stderr]의 WARN 한 줄은 QoS가 맞지 않는 구독자를 찾았을 때 ROS 2가 찍는 경고입니다. "
                              "book_env.sh를 불러오지 않고 실행해서 시각(1970년부터 센 초)이 함께 찍혔습니다.",
    "b12_qos_history.py": _SAME_MS,
    "b13_service.sh": _SAME_MS,
    "b14_param_cli.sh": _SAME_MS,
    "b15_executor.py": "슬라이드 69의 출력과 같습니다(0.2초와 0.0초). 가장 긴 간격은 컴퓨터와 실행마다 조금씩 다릅니다.",
    "b16_sim_time.py": _SAME_MS,
    "b17_stamp.py": _SAME_MS,
    "b18_package.sh": _SAME_MS + " 패키지 폴더의 파일 이름도 영문판의 이름입니다.",
    "b19_action.sh": _SAME_MS + " 제목 줄(##) 셋은 수업 판 스크립트의 문구라 원고 블록과 다릅니다.",
    "b20_launch.sh": _SAME_MS + " 수업 판 스크립트는 발행 노드의 줄도 함께 모아 찍어서(`grep \"^\\[battery\"`) 원고 블록보다 열 줄이 "
                     "많고, 마지막 제목 줄의 문구도 다릅니다.",
    "b21_practice_check.sh": "원고와 슬라이드 99의 출력과 같습니다.",
    "b22_practice_gains.sh": _SAME_MS + " 이때 만든 CSV 세 개로 b23_practice_plot_host.py를 다시 돌렸습니다.",
    "b24_log_levels.sh": "슬라이드 103, 104의 출력, 숫자와 같습니다(전체 176줄, 그 가운데 battery_logger 26줄, rcl 115줄, "
                         "rmw_fastrtps_cpp 28줄). 내려받은 원고 사본에는 이 절이 없습니다.",
    "b25_record.sh": "슬라이드 105의 숫자와 같습니다(mcap, 메시지 262개, 토픽마다 80, 80, 22, 80개). 녹화에 담긴 로그 줄은 슬라이드에 "
                     "없던 출력입니다. 마지막 위치 [1.996 1.005]는 록스텝 재현(extra/lockstep_replay.py)의 이득 1.5 줄과 같습니다.",
    "b26_replay.sh": "슬라이드 106의 숫자와 같습니다. 이득 1.5는 가장 큰 차이 0.000m/s, 이득 12는 20.927m/s이고, 7.9초 명령은 "
                     "[0.031 -0.009]와 [0.247 -0.072]입니다.",
    "extra/lockstep_replay.py": "2026-11-24에 Windows의 Python 3.14에서 돌린 출력과 글자까지 같습니다.",
    "extra/extra_calcs.py": "2026-11-24에 Windows의 Python 3.14에서 돌린 출력과 글자까지 같습니다.",
    "b23_practice_plot_host.py": "호스트(Windows)에서 돌리는 예제입니다. 2026-11-24에는 입력 CSV를 록스텝 재현으로 만들었습니다. "
                                 "2026-12-02에 컨테이너의 b22_practice_gains.sh가 만든 CSV로 다시 돌렸더니 출력 글과 그림 "
                                 "ros_point_robot.png가 바이트까지 같았습니다.",
}
# figures saved by the examples (in outputs/) with a Korean caption
FIGS = {
    "b23_practice_plot_host.py": [("ros_point_robot.png", "점 로봇 세 노드의 기록을 호스트에서 그린 그림")],
}
# widget placed at the end of the subsection whose heading starts with this text
WIDGET_AT = {
    "들어가며: 한 고리에 다 넣으면": "loop",
    "5.3 Float32 반올림": "float32",
    "5.4 정리와 연결 점검 순서": "qos",
    "5.5 토픽, 서비스, 액션, 파라미터": "channels",
    "5.7 콜백 그룹": "executor",
    "5.7 시뮬레이션 시간": "simtime",
    "5.9 피드백 숫자는 어디서 나오나": "action",
    "5.11 록스텝: 결과가 매번 같도록": "lockstep",
    "5.11 이득과 응답: 이산 비례 제어": "gain",
    "5.12 로그 수준": "throttle",
}
# English files whose notes heading does not name them (heading prefix -> files, shown after the heading's own files)
EXTRA_AT = {
    "5.1 Docker로 Lyrical 띄우기": ["b02_docker_run.sh", "b02_docker_run_windows.ps1", "b03_env_check.sh"],
    "5.9 액션 서버": ["pointbot.py"],
    "5.11 무엇을 만드나": ["sensor_node.py", "simulator_node.py"],
    "5.11 록스텝: 결과가 매번 같도록": ["extra/lockstep_replay.py"],
}
# extra/pointbot.py is the same code as pointbot.py (only its first line differs), so the page shows pointbot.py once
NOT_SHOWN = {"extra/pointbot.py"}
SKIP_H2 = ("위젯 제안",)

# Hand-written additions from the slides (content/add/). The notes stay the study notes; what the slides add and the
# notes lack lives in these files.
ADD_DIR = HERE / "content" / "add"
# (session, heading prefix of a notes subsection) -> [(file, where)]: "end" puts the file after the subsection's text
# and code blocks (before its widget); ("after", text, closing tag) right after the first closing tag after `text`.
ADD_AT = {
    (19, "이 차시가 푸는 문제"): [("fig-day-map.html", "end")],
    (19, "들어가며: 한 고리에 다 넣으면"): [("slide06-timeline.html", ("after", "세 번만 나갔습니다", "</ul>"))],
    (20, "5.3 토픽이란"): [("slide26-terms.html", "end")],
    (20, "5.3 Float32 반올림"): [("slide32-formats.html", ("after", "유효숫자로 말하면", "</p>"))],
}
# every session opens with its goals (the session's cover slide) and closes with its summary (its last slide),
# followed by its lab block
SESSION_BOXES = {n: (f"s{n}-goals.html", f"s{n}-summary.html") for n in range(19, 24)}
# appended to the end of a non-session section (by its id)
SECTION_ADDS = {"terms": "terms-slides.html", "files": "appendix-b.html"}

# The class date of each session comes from the course index data (built from the slides and the classmate's
# summary of the class days); a session listed here gets one more sentence after its date.
COURSE_DATA = R / "course-index" / "data.json"
DECK_ID = "ros2"
SESSION_DATE_NOTES = {
    23: "11-19 수업 기록에 마지막 launch 사용법이 남은 범위로 적혀 있고, 11-20 오전 기록에도 이 교안의 launch 부분이 "
        "남은 범위로 표시되어 있습니다.",
}

# The class code lab (R/lab): one block per session of the ROS 2 deck. The kit puts an example in the first session
# whose book range holds its section; the node files, launch files and the chapter-1 helper, which the lab copy lists
# without a session, go to the session whose notes show their code block.
LAB_MOVES = {
    "lab-05-first_node": 19,
    "lab-05-int_field_publish": 20, "lab-05-battery_publisher": 20, "lab-05-battery_monitor": 20,
    "lab-05-motor_server": 21, "lab-05-motor_switch": 21, "lab-05-speed_limiter": 21,
    "lab-05-pointbot": 22, "lab-05-move_server": 22, "lab-05-move_client": 22,
    "lab-05-battery_launch": 23, "lab-05-sensor_node": 23, "lab-05-judge_node": 23, "lab-05-simulator_node": 23,
    "lab-05-point_robot_launch": 23, "lab-05-log_node": 23, "lab-05-bag_view": 23,
}
# Korean titles and book sections for the examples the lab copy lists without them (from the notes and the files).
LAB_TITLES = {
    "lab-05-first_node": "첫 노드: 0.5초마다 세 박자를 세고 끝내기 (수업 파일 첫노드.py)",
    "lab-05-int_field_publish": "실수 칸에 정수 1을 넣고 발행하기 (수업 파일 정수발행.py)",
    "lab-05-battery_publisher": "발행 노드: 0.2초마다 배터리 전압을 다섯 번 (수업 파일 배터리발행.py)",
    "lab-05-battery_monitor": "구독 노드: 12.0V 아래면 경고 (수업 파일 배터리구독.py)",
    "lab-05-motor_server": "서비스 서버: 모터 켜고 끄기 (수업 파일 모터서버.py)",
    "lab-05-motor_switch": "서비스 클라이언트: 켜기, 다시 켜기, 끄기 (수업 파일 모터스위치.py, 수업 판)",
    "lab-05-speed_limiter": "파라미터 max_speed와 검사 함수 (수업 파일 속도제한노드.py)",
    "lab-05-pointbot": "도우미: 1장 점 로봇의 움직이기와 위치 재기 (수업 파일 점로봇.py)",
    "lab-05-move_server": "액션 서버: 점 로봇을 목표까지 (수업 파일 이동서버.py, 수업 판)",
    "lab-05-move_client": "액션 클라이언트: 끝까지, 너무 먼 목표, 도중 취소 (수업 파일 이동클라이언트.py, 수업 판)",
    "lab-05-battery_launch": "launch 파일: 로봇 두 대 몫의 배터리 노드 (수업 파일 배터리_launch.py)",
    "lab-05-sensor_node": "센서 노드: 진짜 위치에 잡음을 섞어 발행 (수업 파일 센서노드.py)",
    "lab-05-judge_node": "판단 노드: 잰 위치로 비례 제어 명령 (수업 파일 판단노드.py)",
    "lab-05-simulator_node": "시뮬레이터 노드: 록스텝으로 한 걸음씩 (수업 파일 시뮬레이터노드.py, 수업 판)",
    "lab-05-point_robot_launch": "launch 파일: 점 로봇 세 노드와 launch 인자 (수업 파일 점로봇_launch.py, 수업 판)",
    "lab-05-log_node": "로그 수준: DEBUG, INFO, WARN, ERROR (수업 파일 로그노드.py)",
    "lab-05-bag_view": "녹화 보기: 로그와 두 녹화의 /cmd_vel 비교 (수업 파일 녹화보기.py)",
}
LAB_SECTIONS = {
    "lab-05-first_node": "5.2", "lab-05-int_field_publish": "5.3", "lab-05-battery_publisher": "5.3",
    "lab-05-battery_monitor": "5.3", "lab-05-motor_server": "5.5", "lab-05-motor_switch": "5.5",
    "lab-05-speed_limiter": "5.6", "lab-05-pointbot": "5.9", "lab-05-move_server": "5.9", "lab-05-move_client": "5.9",
    "lab-05-battery_launch": "5.10", "lab-05-sensor_node": "5.11", "lab-05-judge_node": "5.11",
    "lab-05-simulator_node": "5.11", "lab-05-point_robot_launch": "5.11", "lab-05-log_node": "5.12",
    "lab-05-bag_view": "5.12",
}


def _ko_files():
    """Korean file name -> English file name, from the table in the English README.
    The notes name the supplements without their folder (보충_계산.py), so the bare name maps too when it is unique."""
    text = (EN / CH / "README.md").read_text(encoding="utf-8")
    pairs = re.findall(r"^\|\s*`([^`]+)`\s*\|\s*`([^`]+)`\s*\|", text, flags=re.MULTILINE)
    table = {ko: en for ko, en in pairs if HANGUL.search(ko)}
    for ko, en in list(table.items()):
        bare = ko.split("/")[-1]
        if bare != ko and bare not in table:
            table[bare] = en
    return table
GLOSSARY_FILE = EN / "glossary.md"
KO_FILES.update(_ko_files())
EN_TO_KO = {en: ko for ko, en in KO_FILES.items() if "/" not in ko}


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
    # chapter-5 notes put display math $$...$$ inside paragraphs and list items: convert it before $...$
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


def code_id(f: str) -> str:
    """The id of the code block of English file f (a path inside R/en/05-ros2-basics): the lab blocks link to it."""
    return "code-" + Path(f).name


def lab_rel(ex: dict) -> str:
    """The English file of a lab example as a path inside R/en/05-ros2-basics ("" when it has none)."""
    return ex["en_file"].split("/", 2)[2] if ex["en_file"] else ""


def lab_kit(shown: list) -> embed.Kit:
    """The lab kit of this page. A file name links to its code block (the build stops on a link without a target);
    a block lists its examples in the order their code blocks appear on the page (shown)."""
    def href(ex):
        f = lab_rel(ex)
        return "#" + code_id(f) if f and (EN / CH / f).is_file() else None

    def order(ex):
        f = lab_rel(ex)
        return shown.index(f) if f in shown else len(shown)
    return embed.Kit(CH, code_href=href, moves=LAB_MOVES, titles=LAB_TITLES, sections=LAB_SECTIONS, order=order,
                     group_skipped=True)


def session_dates() -> dict:
    """{session: "2026-11-19(목) 오전"} for the sessions of this page's deck, from the course index data."""
    data = json.loads(read(COURSE_DATA))
    days = {d["label"]: d for d in data["days"]}
    deck = next((d for d in data["decks"] if d["id"] == DECK_ID), None)
    if deck is None:
        sys.exit(f"build.py: {COURSE_DATA} has no deck {DECK_ID!r}")
    out = {}
    for s in deck["sessions"]:
        parts = []
        for when in s["dates"]:
            label, _, part = when.partition(" ")
            if label not in days:
                sys.exit(f"build.py: {COURSE_DATA}: session {s['n']} names an unknown day {when!r}")
            day = days[label]
            parts.append(f"{day['date']}({day['weekday']}) {part}".strip())
        out[s["n"]] = ", ".join(parts)
    return out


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
        self.used_text_keys = set()
        self.used_adds = set()   # ADD_AT, SESSION_BOXES and SECTION_ADDS files placed
        self.dates = session_dates()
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
                    if key is not None:
                        self.used_text_keys.add(key)
                    if key is None or TEXT_MAP[key] is None:
                        out.append('<pre class="plain">' + esc("\n".join(body)) + "</pre>")
                    else:
                        out.append(self.code_blocks(TEXT_MAP[key]))
                    continue
                label = {"python": "Python 조각", "xml": "XML 조각", "bash": "터미널", "text": "출력", "yaml": "YAML"}.get(lang, lang)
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
    names = re.findall(r"`([^`]+\.(?:py|sh|ps1))`", title)
    files = []
    for nm in names:
        nm = KO_FILES.get(nm, nm)
        if (EN / CH / nm).is_file():
            files.append(nm)
    for key, extra in EXTRA_AT.items():
        if title.startswith(key):
            files += [f for f in extra if f not in files]
    return files


def split_h(lines, mark):
    """[(heading or None, lines)] split at lines starting with mark."""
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


def session_section(page: Page, title: str, body) -> str:
    m = re.match(r"(\d+)차시: (.*?) \((.*)\)$", title)
    num, name, where = m.group(1), m.group(2), m.group(3)
    n = int(num)
    if n not in page.dates:
        sys.exit(f"build.py: {COURSE_DATA.name} has no class date for session {n}")
    date = page.dates[n] + ("으로 봅니다. " + SESSION_DATE_NOTES[n] if n in SESSION_DATE_NOTES else "")
    goals, summary = SESSION_BOXES[n]
    html = ['<section class="chapter">',
            f'<h2 id="s{num}" data-short="{num}차시 {esc(name)}"><span class="num">{num}차시</span>{esc(name)}</h2>',
            f'<p class="where">{inline(where)}</p>',
            f'<p class="date"><span class="date-k">수업일</span><span>{esc(date)}</span></p>',
            read_add(page, goals)]
    subs = split_h(body, "###")
    html.append(page.blocks(subs[0][1]))
    for head, lines in subs[1:]:
        files = heading_files(head)
        html.append(f"<h3>{inline(head)}</h3>")
        html.append(with_additions(page, n, head, page.blocks(lines, files)))
        for key, widget in WIDGET_AT.items():
            if head.startswith(key):
                html.append(f'<div class="widget" data-widget="{widget}"></div>')
    # the session's summary slide, then its class code lab block close the section
    html.append(read_add(page, summary))
    html.append(page.kit.block(n))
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
    text = read(NOTES)
    for old, new in NOTES_TEXT.items():
        if old not in text:
            sys.exit(f"build.py: NOTES_TEXT entry not found in notes.md: {old!r}")
        text = text.replace(old, new)
    lines = text.split("\n")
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
        if h.startswith("5장 다음"):
            out.append(simple_section(page, "next", "5장 다음", "다음", h, body))
        elif h.startswith("용어집"):
            out.append(simple_section(page, "terms", "용어집", "용어", "용어집", body))
        elif h.startswith("예제 파일 목록"):
            out.append(simple_section(page, "files", "예제 파일 목록", "파일", h, body))
        else:
            sys.exit(f"build.py: unhandled notes section {h!r}")
    q = next(h for h in sections if h == "스스로 점검 문제")
    a = next(h for h in sections if h.startswith("스스로 점검 문제 답"))
    out.append(quiz_section(sections[q], sections[a]))
    unused = set(TEXT_MAP) - page.used_text_keys
    if unused:
        sys.exit(f"build.py: TEXT_MAP keys not found in notes.md: {sorted(unused)}")
    # every addition placed exactly where its table says, and every lab example on the page
    for num, key in ADD_AT:
        heads = [h for s, b in sections.items() if s.startswith(f"{num}차시:") for h, _ in split_h(b, "###") if h]
        if sum(h.startswith(key) for h in heads) != 1:
            sys.exit(f"build.py: ADD_AT: {sum(h.startswith(key) for h in heads)} subsections of session {num} "
                     f"start with {key!r} (want 1)")
    wanted = {name for adds in ADD_AT.values() for name, _ in adds} | set(SECTION_ADDS.values())
    wanted |= {name for pair in SESSION_BOXES.values() for name in pair}
    if wanted - page.used_adds:
        sys.exit(f"build.py: additions not placed (heading or section not found): {sorted(wanted - page.used_adds)}")
    unused_files = sorted(p.name for p in ADD_DIR.glob("*.html") if p.name not in wanted)
    if unused_files:
        sys.exit(f"build.py: content/add files that no table places: {unused_files}")
    missing = sorted({e["anchor"] for e in page.kit.examples} - page.kit.placed)
    if missing:
        sys.exit(f"build.py: lab examples not placed on the page: {missing}")
    if page.kit.extras_block():
        sys.exit("build.py: every lab example must have a session block (see LAB_MOVES)")
    off_page = sorted(e["anchor"] for e in page.kit.examples if lab_rel(e) not in page.shown)
    if off_page:
        sys.exit(f"build.py: lab examples whose English file has no code block on the page: {off_page}")
    return "\n".join(out)


def parse_glossary():
    """Rows of the chapter-5 tables in en/glossary.md: (korean, [english names], where used).
    Reads from the "## 5장" heading up to the next "## " heading, so later chapters' rows do not leak in."""
    text = read(GLOSSARY_FILE)
    start = text.find("## 5장")
    if start < 0:
        sys.exit("build.py: en/glossary.md has no '## 5장' section")
    end = text.find("\n## ", start + 1)
    section = text[start:end if end >= 0 else len(text)]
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


def output_for(f: str, stem: str, helper: bool):
    """(kind, output text, label) shown under the code of English file f.
    container: the runs of container_runs.json, each after a "$ command" line; win: the Windows run in outputs/;
    helper, runby (a script runs this file) and norun carry no output."""
    runs = RUNS["runs"].get(f)
    if runs and f not in HOST:
        bad = [r["output"] for r in runs if r["exit"] != 0]
        if bad:
            sys.exit(f"build.py: container run failed for {f}: {bad} (show it as a failure or rerun it)")
        images = sorted({r["image"] for r in runs})
        text = "\n\n".join(f"$ {r['command']}\n" + read(OUTS / r["output"]).rstrip("\n") for r in runs)
        return "container", text, (f"컨테이너 실행 결과 ({RUNS['date']}, WSL의 Docker, 수업 이미지 {', '.join(images)}에서 "
                                   "영문판을 그대로 실행)")
    if helper:
        return "helper", "", "도우미 파일이라 따로 출력이 없습니다. 이 파일을 쓰는 스크립트의 출력을 보세요."
    if f in RUN_BY:
        return "runby", "", "이 파일은 아래 스크립트가 실행합니다. 컨테이너 실행의 출력은 그 코드 블록에 있습니다."
    if f in NO_RUN:
        return "norun", "", NO_RUN[f]
    op = OUTS / f"{stem}.txt"
    if op.is_file():
        return "win", read(op).rstrip("\n"), "검증된 실행 결과 (2026-11-24, 학습자 PC의 Windows, Python 3.14에서 영문판을 그대로 실행)"
    sys.exit(f"build.py: no output, run or reason for {f} (container_runs.json, RUN_BY or NO_RUN)")


def code_data(files):
    rows = parse_glossary()
    code, blocks, problems = {}, [], []
    for f in files:
        p = EN / CH / f
        if not p.is_file() and (EN / CH / "extra" / f).is_file():
            p = EN / CH / "extra" / f
        if not p.is_file():
            problems.append(f"missing R/en/{CH}/{f}")
            continue
        source = read(p).rstrip("\n")
        m = re.match(r"# English rewrite of (\S+)", source)
        stem = p.stem
        helper = stem in ("book_env", "make_package", "interface_package", "pointbot")  # loaded by other examples
        out_kind, output, label = output_for(f, stem, helper)
        saves = re.findall(r'(?:savefig|frame_grid)\([^)]*?"([^"]+\.(?:png|gif))"', source)
        # the first line names the class version in the course repository; the textbook original, when the textbook
        # folder has a file of that name, is linked from upstream_v3c05.txt
        original = EN_TO_KO.get(f, f)
        code[f"{CH}/{f}"] = {
            "upstream": UPSTREAM + quote(original) if original in UPSTREAM_NAMES else "",
            "changed": f in CLASS_CHANGED,
            "helper": helper,
            "role": "도우미 모듈" if helper else "예제",
            "saves": ", ".join(saves),
            "kind": out_kind,
            "label": label,
            "note": RUN_NOTES.get(f, ""),
            "runby": RUN_BY.get(f, []),
            "glossary": glossary_for(f, source, rows),
        }
        if not m:
            problems.append(f"no upstream line in {f}")
        for kind, text in (("src", source), ("out", output)):
            if "</script" in text.lower():
                sys.exit(f"build.py: {f} contains </script")
            if text:
                blocks.append(f'<script type="text/plain" data-code-{kind}="{CH}/{f}">\n{text}\n</script>')
    # every run, note and runner named in the tables belongs to a code block on the page
    for table, keys in (("RUN_NOTES", RUN_NOTES), ("container_runs.json", RUNS["runs"]), ("RUN_BY", RUN_BY),
                        ("RUN_BY values", {s for v in RUN_BY.values() for s in v})):
        off = sorted(set(keys) - set(files))
        if off:
            problems.append(f"{table} names files without a code block: {off}")
    if problems:
        sys.exit("build.py: " + "; ".join(problems))
    data = "{\n" + ",\n".join(f"{json.dumps(k)}: {json.dumps(v, ensure_ascii=False)}" for k, v in code.items()) + "\n}"
    return data.replace("</", "<\\/"), "\n".join(blocks)


def embed_images(html: str, lab_files: dict) -> str:
    """Figures are copied next to the page as img/<name> (published as supporting files, see publish_files.json),
    so the HTML stays small enough to read in full before publishing. lab_files ({published path: {"from",
    "contentType"}}, from the lab kit) join the list; chapter 5 has none (no replay, no live scene)."""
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
    ids = re.findall(r'\sid="([^"]+)"', content)
    doubled = sorted({i for i in ids if ids.count(i) > 1})
    if doubled:
        sys.exit(f"build.py: ids used twice: {doubled}")
    dead = sorted({h for h in re.findall(r'<a href="#([^"]+)"', content) if h not in set(ids)})
    if dead:
        sys.exit(f"build.py: in-page links without a target: {dead}")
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
    # '$' inside <code> is shell syntax (for example "${PWD}:/src"), which MathJax skips
    leftover = re.findall(r"(?<![\\\w])\$(?!\s)", re.sub(r"<script[\s\S]*?</script>|<code>[\s\S]*?</code>", "", page_html))
    if leftover:
        print(f"note: {len(leftover)} '$' signs left outside scripts and code (check math conversion)")
    all_files = sorted(p.relative_to(EN / CH).as_posix() for pat in ("*.py", "*.sh", "*.ps1", "extra/*.py") for p in (EN / CH).glob(pat))
    not_shown = [f for f in all_files if f not in page.shown and f not in NOT_SHOWN]
    OUT.write_text(page_html, encoding="utf-8", newline="\n")
    print(f"wrote {OUT.name}: {len(page_html.encode('utf-8')):,} bytes, {len(page.shown)} code files, "
          f"{len(re.findall('data-widget=', content))} widgets; English files not on the page: {', '.join(not_shown) or 'none'}")
    kit = page.kit
    print(f"lab: {len(kit.placed)} examples, {len(kit.used_recs)} replays, live scenes {', '.join(kit.used_scenes) or 'none'}, "
          f"{len(kit.files())} lab files; slide additions {len(page.used_adds)}")


if __name__ == "__main__":
    main()
