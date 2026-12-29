# ruff: noqa: E501
# The data tables below hold Korean text; wrapping every string at 88 columns would hurt reading more than long lines.
"""Write data.json for the course index page "로봇 수업 색인".

- The class schedule (dates, morning and afternoon, topics) follows the class summary the learner keeps as
  C:/opt/sesac/robotics/docs/2026년 11월 16~26일 로봇 AI 수업 정리.md. The summary ends on 11/26. A later day comes
  from what the learner wrote on that day; DAY_NOTES names such a day and the page says so under its date.
- Deck file names, page counts and the first page of every session or part come from the PDFs in that folder.
  Every run checks them against the PDFs with pdftotext and stops when a deck has changed, or when the folder holds
  a PDF that is neither in DECKS nor in EXCLUDED_PDFS (the PDFs left out on purpose).
- Links to the self-study pages come from ../../site/pages.json or the standalone publication records. A section link is
  kept only when the built page has that section id; a page that is not published yet gets no link.
- The lecture code lab ("강의 코드 실험실 (사본)") is read from the zip in the course repository without extracting it:
  its lesson list gives every example file and the #path that opens it in the lab.
- The page is the main page of the site "로봇 수업 자습서" (../../site). For every lab example that a page of the site
  shows as a lab block (an element whose id is the example's anchor in ../lab/data/lessons.json), the example also gets
  a link to that block. Links use the page's standalone url; ../../site/build_site.py turns them into site links.
- The learner's lab artifact (the page that asks for the zip) is the page "labcopy" of ../../site/pages.json. Since
  2026-12-02 it is a page of the site; the main page links it by its standalone url, as it does the study pages.
- Every deck that ../../decks/gen_decks.py has rendered from the same PDF (sha256) gets "slides": the path of its
  slide viewer in the site and its cover in the covers sprite. build.py links every page number to its slide.
- Text-only decks (since 2026-12-08): "text_only": True in DECKS, and "root" names their folder in ROOTS when it is
  not the course repository's docs. They get a viewer of their text and no cover. Notes on them live in the deck
  kit: ../../decks/README.md, section "글만 옮긴 교안", and ../../decks/STATE.md, section "kit:text". The personal
  data their text must not carry is defined here (REDACTED, private_data, redact) and applied by gen_decks.py.

Run from this folder:  python gen_data.py      (needs pdftotext)
Refresh study destinations in the existing export without the course PDFs: python gen_data.py --study-links
"""

import hashlib
import html
import io
import json
import os
import re
import subprocess
import sys
import zipfile
from pathlib import Path
from urllib.parse import quote

HERE = Path(__file__).resolve().parent
ROBOTICS = HERE.parent
SELF_STUDY = ROBOTICS.parent
# This machine's copies of the two repositories (read only). A machine other than the learner's PC (a cloud session)
# names its own with ROBOTICS_DIR and EXERCISE_DIR, or has them beside this repository (/home/user/robotics). What the
# index shows is the place inside the repository (since 2026-12-22, when the learner made every material public: a
# folder of one PC says nothing to a stranger). data["docs"] and data["roots"] keep the PC's folders for the guide's
# generator, which runs there; no page shows them.
def _repo_dir(env: str, pc: str, names: tuple[str, ...]) -> Path:
    if os.environ.get(env):
        return Path(os.environ[env])
    if not Path(pc).exists():
        for name in names:
            beside = SELF_STUDY.parent.parent / name
            if beside.exists():
                return beside
    return Path(pc)


ROBOTICS_DIR = _repo_dir("ROBOTICS_DIR", "C:/opt/sesac/robotics", ("robotics",))
EXERCISE_DIR = _repo_dir("EXERCISE_DIR", "C:/opt/sesac/exercise", ("sesac", "exercise"))
BOOK_DIR = _repo_dir("BOOK_DIR", "C:/opt/sesac/python-book", ("python-book",))
PC_ROOTS = {"robotics": "C:\\opt\\sesac\\robotics\\docs", "exercise": "C:\\opt\\sesac\\exercise\\docs",
            "book": "C:\\opt\\sesac\\python-book\\additional"}
DOCS = ROBOTICS_DIR / "docs"
# Where the deck PDFs live (read only). A deck names its folder with "root" (default "robotics", the course
# repository's docs folder, which must hold exactly the decks of that root plus EXCLUDED_PDFS). Since 2026-12-08 the
# Python course PDFs of the learner's exercise repository are decks too (root "exercise"); that folder holds other
# files as well (notebooks, third-party chapters), so only the PDFs that DECKS names are read there.
# Since 2026-12-22 the textbook repository has a root too ("book", its folder additional/): the learner keeps the SLAM
# decks there. Only the PDFs that DECKS names are read there.
ROOTS = {"robotics": DOCS, "exercise": EXERCISE_DIR / "docs", "book": BOOK_DIR / "additional"}
COURSE_SRC = ROBOTICS_DIR / "src"
EN_DIR = ROBOTICS / "en"
BOOK = "https://github.com/playideas/python-book"
# 2026-12-22: the supplement part of the chapter 11 page, the views and exercises of chapter 13, the glossary and the six
# notebook pages (stage site:join of the run codex-1214).
# 2026-12-15: the two SLAM decks of 2026-12-11 and that class day (stage kit:slam12 of the run codex-1214).
# 2026-12-14: Codex's pages ch1, ch2 and glossary joined (stage codex:merge).
UPDATED = "2026-12-29"
# The last class day in DAYS; the page names it as the index's last class day. The class summary (SUMMARY_FILE) ends
# on 2026-11-26. 2026-11-30, 2026-12-01 and 2026-12-02 are entered from the learner's messages of those days, and
# 2026-12-07 and 2026-12-08 from their messages of 2026-12-08, 2026-12-09 from their message of 2026-12-10, and
# 2026-12-11 from their message of 2026-12-14; 2026-12-15 to 2026-12-22 from their commits, 2026-12-23 from their
# message of that day and 2026-12-28 from their own words (see DAYS and DAY_NOTES).
LAST_CLASS_DAY = "2026-12-28"
SUMMARY_FILE = "2026년 11월 16~26일 로봇 AI 수업 정리.md"

LAB_ZIP = ROBOTICS_DIR / "mujoco_webasm" / "강의코드실험실-사본-전체-2026-11-25.zip"
# Since 2026-12-02 14:35 (commit 126f04c of the course repository) that zip is no longer in the folder: the learner
# replaced it with a new copy of the classroom lab, taken on 2026-12-02 (LAB_ZIP_NEW). The lab blocks of the study
# pages (R/lab) and the lab section of this index are still made from the 2026-11-25 copy, so lab_zip_bytes() reads
# that copy from the commit that R/lab/gen_lab.py pins (ZIP_COMMIT there) when the file is gone. The page then gives
# the name of the zip that is in the folder and says in one line (lab["zip_note"]) that the list is the older copy.
# When R/lab is made again from the new zip, point LAB_ZIP at it and drop LAB_ZIP_NEW and the note.
LAB_ZIP_COMMIT = "5042734beb0eb956680feb8c0ee1c28e7e3793e5"
LAB_ZIP_NEW = ROBOTICS_DIR / "mujoco_webasm" / "강의코드실험실-사본-전체-2026-12-02.zip"
LAB_ZIP_NOTE = "아래 예제 목록과 자습 페이지의 실험실 블록은 2026-11-25 사본에서 만든 것입니다."
LAB_LOCAL = "http://localhost:8000/"
LAB_LESSONS = ROBOTICS / "lab" / "data" / "lessons.json"
SITE_PAGES = SELF_STUDY / "site" / "pages.json"
DECKS_DATA = SELF_STUDY / "decks" / "data"  # the slide viewers' data (SP/decks/gen_decks.py)
LAB_ARTIFACT_KEY = "labcopy"  # the learner's own lab artifact in site/pages.json (a page of the site since 2026-12-02)

COURSES = {
    "basics": "로봇 기초",
    "estimation": "로봇 추정과 제어",
    "team": "팀프로젝트",
    "special": "특별 단원",
    # 2026-12-08: the Python part of the bootcamp (2026-09 to 2026-10), whose PDFs are in the learner's exercise
    # repository (ROOTS["exercise"]). The index has no class day of it.
    "python": "파이썬 기초",
    # 2026-12-22: the two courses that follow 로봇 추정과 제어 (their decks' covers: "로봇 학습과 현장 교안", book chapters 15
    # to 20, and "로봇 현장으로 교안", book chapters 21 to 24).
    "learning": "로봇 학습과 현장",
    "field": "로봇 현장으로",
}

# A deck entry may say when its PDF was saved on the learner's PC ("saved": a time or only a day, KST). gen_decks.py writes it
# into the record in place of the file's time, because a clone of the course repository has the time of its checkout
# (2026-12-22, the decks entered by the cloud session; learn2b and team10 have the day of the commit that added them).

# PDFs in DOCS that are left out on purpose: they get no entry in the index, no slides and no search text
# (../../decks/gen_decks.py reads this list too). Give every file its reason and the date of the decision.
# A PDF in DOCS that is neither here nor in DECKS stops this script and gen_decks.py.
# - 2026-11-27: the two agent special-lecture decks (saved on 2026-11-27 10:03, 73 and 49 pages, no class record).
#   The learner said on that day that the agent special lecture is not needed. They had been in the index and in
#   the site as agent1 and agent2 (course "agent") for a few hours; SP/decks/STATE.md, "decks:drop", has the details.
# (The day-2 deck of 2026-12-01 stood here for a few hours on that day, until it was entered in DECKS as vision2.)
# (The longer day-4 deck "추정과제어 경로 설계 및 mujoco 보충.pdf", saved 2026-12-08 10:05, stood here from site:join of
# the run site-1208 until stage kit:text of site-1208b on the same day entered it in DECKS as path2, after the
# learner had asked for it between about 12:20 and 13:20: text only, and the class of that morning from its page 83.)
EXCLUDED_PDFS = [
    "에이전트특강_1부_슬라이드.pdf",
    "에이전트특강_2부_슬라이드.pdf",
    # The sixteen PDFs that stood here from 2026-12-15 to 2026-12-22 are decks now. While a name stands here, no page,
    # record or search text may carry it or its stem (SP/decks/test_decks.py, check 9).
]

# The note of the decks team7, team8 and team9 (see the comment in front of team7 in DECKS). The instructor's remark
# is the learner's message of 2026-12-02 15:39; it is why these decks carry no class date.
TEAM789_NOTE = "12/1에 저장된 교안입니다. 이 교안을 쓴 수업 기록은 없습니다."

# The note that every deck of the Python course shares (course "python", root "exercise"; kit:text of site-1208b,
# 2026-12-08). The decks have no page pictures; their pages are mostly code screenshots, which have been read by OCR and
# drawn again since 2026-12-23 (SP/decks/redraw/pydeck.py). Each deck's note adds what is particular to it.
PY_NOTE = ("2026년 9~10월 파이썬 과정의 교안입니다. 학습자의 실습 저장소 docs 폴더에 있고, 이 색인에 수업 날짜는 없습니다. "
           "쪽을 찍은 그림 대신 글과 코드와 그림으로 다시 그렸습니다. 코드 화면은 글자를 읽어(OCR) 코드로 옮겼습니다.")
# Personal data that a text-only deck's text must not carry, because the site is shared beyond the learner's
# organization (CLAUDE.md: study material only, no personal data, no names of private people). gen_decks.py runs
# redact() on the text of every page of a text-only deck before it stores the text, and SP/decks/test_decks.py checks
# with private_data() that nothing is left in the records, the viewers and the search data. E-mail addresses go
# (except the made-up example that a lesson types, EXAMPLE_EMAILS), invitation links of chat servers go, and the names
# of private people go; each place gets a marker in parentheses (REDACTED). The names are kept only as SHA-256 hashes
# of their exact spelling, as SP/site/build_site.py keeps FORBIDDEN, so that this file does not spread them. Found on
# 2026-12-08 in the ten Python decks: two addresses for questions and a chat invitation on page 2 of seven decks, a
# person's name on page 3 of four decks and in a sample dictionary of py4 (page 30), and the name of the author (the
# deck's word) on every page of git. (A university's mail domain alone, as on page 26 of pyenv, names nobody and stays.)
EXAMPLE_EMAILS = {"me@mail.com"}
PRIVATE_NAMES_SHA256 = {
    "b07983dccb41a710e63e8dc532b90ae4c3b9488e98590cc202fc2d18da25f44f",  # 3 syllables: the name in four Python decks
    "92dca1d7a71508022e3f23ecd2df1ec9989fc8dd431ba09323c6d2f5370ec664",  # 3 syllables: the author of the deck git
    "083058bd3f0328c540c4e033d51279da44fc6a6fdbfa7dafb0e3d90d98c69cd8",  # 3 syllables: in the name of a file that the guide lists (2026-12-22)
}
PRIVATE_NAME_LENGTH = 3
# Possessive runs that start only where a run of address characters starts: no backtracking, linear time.
EMAIL = re.compile(r"(?<![\w.+-])[\w.+-]++@[\w-]++(?:\.[\w-]++)++")
INVITE = re.compile(r"https?://(?:www\.)?(?:discord\.gg|discord(?:app)?\.com/invite)/\S+")
HANGUL_RUN = re.compile(f"(?=[가-힣]{{{PRIVATE_NAME_LENGTH}}})")
REDACTED = {"email": "(전자우편 주소 생략)", "invite": "(초대 링크 생략)", "name": "(이름 생략)"}


def private_names(text: str) -> list[int]:
    """The start of every name of PRIVATE_NAMES_SHA256 in the text."""
    return [m.start() for m in HANGUL_RUN.finditer(text)
            if hashlib.sha256(text[m.start():m.start() + PRIVATE_NAME_LENGTH].encode("utf-8")).hexdigest()
            in PRIVATE_NAMES_SHA256]


def private_data(text: str) -> list[str]:
    """What redact() would take out of the text: e-mail addresses, invitation links and names (as "name")."""
    found = [m.group(0) for m in EMAIL.finditer(text) if m.group(0) not in EXAMPLE_EMAILS]
    found += [m.group(0) for m in INVITE.finditer(text)]
    return found + ["name"] * len(private_names(text))


def portable_paths(text: str) -> str:
    """Keep only the final component of absolute example paths on the slides."""
    return re.sub(r"(?<![\w/])/(?:home|tmp)/(?:[\w.-]+/)+(?=[\w.-])", "", text)


def redact(text: str) -> tuple[str, int]:
    """The text without personal data (see PRIVATE_NAMES_SHA256), and how many places were replaced."""
    count = 0

    def mail(m: re.Match) -> str:
        nonlocal count
        if m.group(0) in EXAMPLE_EMAILS:
            return m.group(0)
        count += 1
        return REDACTED["email"]

    text = EMAIL.sub(mail, text)
    text, links = INVITE.subn(REDACTED["invite"], text)
    starts = private_names(text)
    for at in reversed(starts):  # a name cannot overlap another occurrence of a three-syllable name
        text = text[:at] + REDACTED["name"] + text[at + PRIVATE_NAME_LENGTH:]
    return text, count + links + len(starts)


# Every other PDF in DOCS, in the order it was first used in class.
# sessions: (number, topic from the deck's timetable, first page, book sections)
# unit: the deck's word for one class period where it is not 차시 (UNIT; 교시 in the two SLAM decks of 2026-12-11)
# parts: (label, page, text that the first line of that page must contain)
DECKS = [
    {
        "id": "basics1", "course": "basics", "file": "로봇기초-1일차_수정본.pdf", "pages": 68,
        "name": "로봇 기초 1일차 (수정본)", "short": "1일차 수정본", "lab": {1: "01-what-is-a-robot", 2: "01-what-is-a-robot", 3: "01-what-is-a-robot", 4: "02-frames-rotations", 5: "02-frames-rotations"},
        "note": "11/16 수업과 11/17 오후 재수업의 교안입니다. 수업 정리에는 11/16 교안이 '로봇기초-1일차-수정.pdf'로 적혀 있고, 수업 저장소에는 수정본만 있습니다.",
        "sessions": [
            (1, "로봇이란: 감지·판단·행동 고리", 3, "1장 들어가며~1.1"),
            (2, "로봇의 몸: 자유도, 부품, 제어 주기", 16, "1.2~1.4"),
            (3, "시뮬레이션부터, 안전, 장애물 피하기 실습", 29, "1.5~1.9"),
            (4, "좌표계와 회전: 행렬, 오일러 각, 회전 벡터", 42, "2장 들어가며~2.5"),
            (5, "쿼터니언(quaternion), 동차 변환, 자이로 실습", 55, "2.6~2.12"),
        ],
    },
    {
        "id": "basics2", "course": "basics", "file": "로봇기초-2일차.pdf", "pages": 68,
        "name": "로봇 기초 2일차", "short": "2일차", "lab": {6: "03-kinematics", 7: "03-kinematics", 8: "03-kinematics", 9: "04-mujoco-basics", 10: "04-mujoco-basics"},
        "sessions": [
            (6, "순기구학(forward kinematics): 관절 각도에서 손끝 포즈로", 3, "3장 들어가며~3.3"),
            (7, "역기구학 공식, 야코비안(Jacobian), 수치 역기구학", 16, "3.4~3.6"),
            (8, "특이점, 한계와 여유, 검산, 그림 그리기", 29, "3.7~3.11"),
            (9, "MuJoCo 장면 파일, 시간, 찍기", 42, "4장 들어가며~4.4"),
            (10, "액추에이터, 센서, 접촉, 안정성, 팔 실습", 55, "4.5~4.11"),
        ],
    },
    {
        "id": "mujoco", "course": "basics", "file": "로봇기초-2일차-MuJoCo.pdf", "pages": 49,
        "name": "로봇 기초 2일차 보강: MuJoCo", "short": "2일차 MuJoCo 보강",
        # The lab groups chapter 4 by the day-2 deck: sessions 9 (to 4.4) and 10 (from 4.5).
        "lab": {13: ("04-mujoco-basics", "4장 들어가며~4.4"), 14: ("04-mujoco-basics", "4장 들어가며~4.4"), 15: ("04-mujoco-basics", "4장 들어가며~4.4"),
                16: ("04-mujoco-basics", "4.5~4.11"), 17: ("04-mujoco-basics", "4.5~4.11"), 18: ("04-mujoco-basics", "4.5~4.11")},
        "note": "표지에는 2일차로 적혀 있고, 11/18 보강 수업에서 썼습니다.",
        "sessions": [
            (13, "장면을 글로 적는다: 설치, 뷰어, MJCF", 4, "4장 들어가며, 4.1~4.2"),
            (14, "운동: Model과 Data, qpos, step", 18, "4.1~4.3"),
            (15, "사진을 찍고 채점한다: 동영상, 낙하·비탈·공", 24, "4.3~4.4"),
            (16, "모터: 제어 루프, 관절과 액추에이터, kp", 32, "4.5~4.6"),
            (17, "센서, 접촉, timestep 폭발", 38, "4.7~4.9"),
            (18, "조립: 팔을 조립해 상자를 민다", 42, "4.10~4.11"),
        ],
    },
    {
        "id": "ros2", "course": "basics", "file": "로봇 기초 3일차 ROS 2 기초 (19~23차시)_최종.pdf", "pages": 114,
        "name": "로봇 기초 3일차: ROS 2 기초", "short": "3일차 ROS 2", "lab": "05-ros2-basics",
        "sessions": [
            (19, "왜 나누나, ROS 2, Docker와 첫 노드", 4, "5장 들어가며~5.2"),
            (20, "토픽: 발행과 구독, 명령줄 도구", 24, "5.3"),
            (21, "QoS, 서비스, 파라미터", 45, "5.4~5.6"),
            (22, "실행기(Executor)와 시간, 패키지, 액션", 66, "5.7~5.9"),
            (23, "launch, 점 로봇 세 노드, 로그와 녹화", 91, "5.10~5.13"),
        ],
    },
    {
        "id": "urdf", "course": "basics", "file": "로봇 기초 5일차 URDF와 시각화 (24~28차시).pdf", "pages": 113,
        "name": "로봇 기초 5일차: URDF와 시각화", "short": "5일차 URDF", "lab": "06-urdf",
        "note": "수업 정리에 적힌 교안은 11/22 판(_lv1_end_261122)입니다. 수업 저장소에는 11/20에 저장한 판만 있어서 쪽 번호가 조금 다를 수 있습니다.",
        "sessions": [
            (24, "URDF의 뼈대와 rpy 약속", 6, "6장 들어가며~6.2"),
            (25, "링크의 visual · collision · inertial, 예제 팔을 URDF로", 26, "6.3~6.4"),
            (26, "xacro와 robot_state_publisher", 49, "6.5~6.6"),
            (27, "tf2 들여다보기, RViz와 MuJoCo", 67, "6.7~6.8"),
            (28, "SO-101과 myCobot, 손끝 궤적 실습", 85, "6.9~6.12"),
        ],
    },
    {
        "id": "urdf28", "course": "basics", "file": "로봇 기초 5일차 28차시 SO-101과 myCobot, 손끝 궤적 실습.pdf", "pages": 48,
        "name": "28차시 보강: SO-101과 myCobot, 손끝 궤적", "short": "28차시 보강", "lab": "06-urdf",
        "note": "11/23 오전에 쓴 28차시 보강 교안입니다. 그림과 계산 코드는 수업 저장소의 src\\06-urdf\\로봇 기초 5일차 28보강 코드 폴더에 있습니다.",
        "sessions": [(28, "SO-101과 myCobot, 손끝 궤적 실습", 1, "6.9~6.12")],
    },
    {
        "id": "hw2", "course": "basics", "file": "로봇 기초 6일차 하드웨어 (29~33차시)_2.pdf", "pages": 84,
        "name": "로봇 기초 6일차: 하드웨어 (11/23 판)", "short": "6일차 하드웨어 11/23 판", "lab": "07-hardware",
        "note": "11/23 오전에 28쪽(음수 표현)까지 썼습니다. 11/24부터는 개선본으로 바뀌었습니다. 차시 번호 29~33이 개선본의 21~25와 같은 내용입니다.",
        "sessions": [
            (29, "전기 기초와 모터에게 명령하는 세 가지 방법", 8, "7장 들어가며~7.2"),
            (30, "UART 직렬 통신과 Feetech 패킷", 24, "7.3~7.4"),
            (31, "가짜 서보 버스, 눈금과 보정", 38, "7.5~7.6"),
            (32, "제어 고리, 재시도, 센서 통신, 작은 컴퓨터", 52, "7.7~7.10"),
            (33, "SO-101과 myCobot, 가상 팔 실습, 과정 정리", 64, "7.11~7.14"),
        ],
    },
    {
        "id": "hw", "course": "basics", "file": "로봇 기초 6일차.pdf", "pages": 67,
        "name": "로봇 기초 6일차: 하드웨어 (개선본)", "short": "6일차 하드웨어 개선본", "lab": "07-hardware",
        "note": "11/24~25 수업의 교안입니다. 수업 정리에는 '로봇 기초 6일차_개선본_261124.pdf'로 적혀 있습니다. 실습 파일 lab21a~lab25b가 이 차시 번호를 따릅니다.",
        "sessions": [
            (21, "ctrl 한 줄 뒤: 전기 기초, 모터 명령 세 가지", 3, "7장 들어가며~7.2"),
            (22, "직렬 통신과 Feetech 패킷", 15, "7.3~7.4"),
            (23, "가짜 서보 버스, 눈금과 보정", 28, "7.5~7.6"),
            (24, "제어 고리, 재시도, 센서, 작은 컴퓨터", 41, "7.7~7.10"),
            (25, "SO-101, myCobot, 가상 팔 실습, 과정 정리", 52, "7.11~7.14"),
        ],
    },
    {
        "id": "est", "course": "estimation", "file": "추정과제어_1일차_보강.pdf", "pages": 74,
        "name": "로봇 추정과 제어 1일차 (보강판)", "short": "추정과 제어 1일차 보강판", "lab": "08-kalman",
        "note": "11/25~26 수업의 교안입니다.",
        "sessions": [
            (1, "센서는 어떻게 틀리나: 잡음, 치우침, 분포 곱하기", 3, "8장 들어가며~8.1"),
            (2, "상보 필터(complementary filter)와 1차원 칼만 필터(Kalman filter)", 16, "8.2~8.3"),
            (3, "행렬 칼만 필터: 속도와 자이로 치우침", 31, "8.4"),
            (4, "확장 칼만 필터(EKF), UKF와 파티클 필터(particle filter)", 46, "8.5~8.6"),
            (5, "필터 진단, 얼음판 바퀴 로봇 실습", 60, "8.7~8.9"),
        ],
    },
    {
        "id": "est0", "course": "estimation", "file": "로봇 추정과 제어 1일차 (1~5차시).pdf", "pages": 64,
        "name": "로봇 추정과 제어 1일차 (첫 판)", "short": "추정과 제어 1일차 첫 판", "lab": "08-kalman",
        "note": "11/24 아침에 받은 첫 판입니다. 수업 정리에 따르면 수업에서는 보강판을 썼습니다.",
        "sessions": [
            (1, "센서는 어떻게 틀리나", 3, "8장 들어가며~8.1"),
            (2, "상보 필터와 1차원 칼만 필터", 14, "8.2~8.3"),
            (3, "행렬 칼만 필터", 27, "8.4"),
            (4, "확장 칼만 필터, UKF와 파티클 필터", 40, "8.5~8.6"),
            (5, "필터 진단과 얼음판 바퀴 로봇", 52, "8.7~8.9"),
        ],
    },
    # The two day-2 decks of 로봇 추정과 제어 (cover: "2일차 카메라로 세상을 재고 사람을 읽기"), added on 2026-11-30.
    # Topics and book sections are the timetable on page 2 of each deck. The lab copy (zip of 2026-11-25) has no
    # chapter 9 or 10, so these decks carry no "lab".
    {
        "id": "vision", "course": "estimation", "file": "추정과제어_비전_개정.pdf", "pages": 86,
        "name": "로봇 추정과 제어 2일차: 카메라로 세상을 재고 사람을 읽기 (개정판)", "short": "추정과 제어 2일차 개정판",
        "note": "11/30 아침에 저장된 개정판입니다. 학습자가 11/30 오전 수업의 교안으로 적었습니다. 첫 판에 없던 차시별 현장 사례와 부록(수식 풀이, 용어 정리) 쪽이 있어서 쪽 번호가 첫 판과 다릅니다.",
        "sessions": [
            (6, "사진은 숫자, 픽셀은 광선: 카메라 모델과 보정", 4, "9장 들어가며~9.3"),
            (7, "깊이와 색으로 물체 위치 재기", 19, "9.4~9.5"),
            (8, "ArUco, 손눈 보정, 실물 보정, 두 카메라 실습", 36, "9.6~9.11"),
            (9, "사람 몸과 사진 속 2D 자세", 54, "10장 들어가며~10.4"),
            (10, "삼각측량, 거르기, 따라 하는 로봇 팔", 70, "10.5~10.11"),
        ],
    },
    # The edition of 2026-12-01 (file saved on that day at 09:53; cover as above). It is the revised deck with
    # supplementary slides: 95 pages against 86. Topics are the timetable on its page 2, whose wording changed.
    # The note names the added pages; SP/decks/STATE.md ("kit:day1201") has the page-by-page comparison.
    {
        "id": "vision2", "course": "estimation", "file": "추정과제어_2일차_20261201_보충 자료 추가.pdf", "pages": 95,
        "name": "로봇 추정과 제어 2일차: 카메라로 세상을 재고 사람을 읽기 (보충 자료 추가판)", "short": "추정과 제어 2일차 보충판",
        "note": "12/1 아침에 저장된 판입니다. 학습자가 12/1에 이 교안까지 진도가 나갔다고 적었습니다. 개정판(86쪽)에 보충 자료를 더해 95쪽이 되었습니다. 새로 생긴 쪽은 체커보드 카메라 보정(12쪽), AX = XB 풀기의 원리(42쪽)와 식 세우기(57쪽), Keypoint R-CNN에 넣는 것과 돌려받는 것(63쪽), 삼각측량 식의 유도(76쪽), 사이각 오차 식의 유도(79쪽), 거르기의 늦음(82쪽), 외적과 arctan2로 팔 각도 재기(84쪽)입니다. 손눈 보정은 한 쪽이 두 쪽(43, 44쪽)으로 나뉘었습니다. 깊이 영상(22쪽)과 손눈 보정 도입(41쪽)은 다시 쓰였고, myCobot 실물 보정 두 쪽은 두 카메라 실습 뒤(49, 50쪽)로 옮겨졌습니다. 그래서 12쪽부터 쪽 번호가 개정판과 다릅니다. 6차시, 7차시, 9차시, 10차시의 제목도 바뀌었습니다.",
        "sessions": [
            (6, "카메라 모델과 카메라 보정", 4, "9장 들어가며~9.3"),
            (7, "깊이 영상과 색으로 물체 찾기", 20, "9.4~9.5"),
            (8, "ArUco, 손눈 보정, 실물 보정, 두 카메라 실습", 37, "9.6~9.11"),
            (9, "사람 몸 모델과 2D 자세 추정", 58, "10장 들어가며~10.4"),
            (10, "삼각측량, 떨림 줄이기, 리타게팅", 75, "10.5~10.11"),
        ],
    },
    {
        "id": "vision0", "course": "estimation", "file": "추정과제어_비전.pdf", "pages": 69,
        "name": "로봇 추정과 제어 2일차: 카메라로 세상을 재고 사람을 읽기 (첫 판)", "short": "추정과 제어 2일차 첫 판",
        "note": "11/26에 저장된 첫 판입니다. 수업 기록에 이 파일은 없습니다. 차시와 책 범위는 개정판과 같고 쪽 번호는 다릅니다.",
        "sessions": [
            (6, "사진은 숫자, 픽셀은 광선: 카메라 모델과 보정", 3, "9장 들어가며~9.3"),
            (7, "깊이와 색으로 물체 위치 재기", 15, "9.4~9.5"),
            (8, "ArUco, 손눈 보정, 실물 보정, 두 카메라 실습", 28, "9.6~9.11"),
            (9, "사람 몸과 사진 속 2D 자세", 43, "10장 들어가며~10.4"),
            (10, "삼각측량, 거르기, 따라 하는 로봇 팔", 56, "10.5~10.11"),
        ],
    },
    # The day-3 deck of 로봇 추정과 제어 (cover: "3일차 지도를 그리며 길을 찾고 목표를 따라간다"), saved on 2026-12-02
    # at 09:08 and added that day. Topics and book sections are the timetable on its page 2. In the course repository
    # the file, src/11-slam and src/12-pid were staged, not committed, that morning; commit 126f04c of 14:35 that day
    # ("2026-12-02: 추정과제어_SLAM_PID 페이지 36까지 진도 나감") holds the deck and b01 to b13 of chapter 11. The lab
    # copy this index reads (zip of 2026-11-25) has no chapter 11 or 12, so the deck carries no "lab".
    # The class of 2026-12-02 taught sessions 11 and 12 (pages 4 to 36): see DAYS. The note keeps the deck's
    # timetable apart from that record.
    {
        "id": "slampid", "course": "estimation", "file": "추정과제어_SLAM_PID.pdf", "pages": 84,
        "name": "로봇 추정과 제어 3일차: 지도를 그리며 길을 찾고 목표를 따라간다", "short": "추정과 제어 3일차",
        "note": "12/2 아침에 저장된 교안입니다. 교안 2쪽의 시간표는 오전 세 차시(11~13차시)를 책 11장 SLAM 입문에, 오후 두 차시(14, 15차시)를 책 12장 PID 제어에 둡니다. 12/2 수업은 12차시의 끝인 36쪽까지 나갔습니다(학습자가 그날 적은 진도). 13차시부터 15차시까지는 수업 기록이 아직 없습니다. 차시마다 정리, 부록 A 수식 풀이, 부록 B 용어 정리 쪽으로 끝납니다. 84쪽은 3일차 전체의 정리입니다.",
        "sessions": [
            (11, "SLAM의 닭과 달걀, 라이다 흉내, 오도메트리 지도", 4, "11장 들어가며~11.2"),
            (12, "스캔 정합 ICP와 점유 격자 지도", 21, "11.3~11.4"),
            (13, "파티클 필터, 루프 닫기, 방 한 바퀴 SLAM", 37, "11.5~11.9"),
            (14, "PID를 한 항씩: P, D, I, 주기, 와인드업", 52, "12장 들어가며~12.6"),
            (15, "미분 킥, 튜닝, 앞먹임, 2관절 팔 실습", 69, "12.7~12.13"),
        ],
    },
    # The revised day-3 deck of 로봇 추정과 제어 (cover: "3일차 SLAM과 PID 제어"), saved on 2026-12-03 at 16:22 and
    # untracked in the course repository on 2026-12-08 (the file name carries 20261201). Topics and book sections are
    # the timetable on its page 2. Pages 1 to 45 are the pages of slampid with edits (titles, example paths
    # 11-slam\ and 12-pid\ in place of v3c11/ and v3c12/, numbered notes on the code pages, rerun numbers);
    # new are the four "교재 밖 보충" pages 46, 58, 65 and 77, and sections 12.9 to 12.12 grew from four pages
    # (slampid 74 to 77) to nine (78 to 86). It also corrects the quiz of session 15 (page 88; slampid page 79 named
    # 3.1% for PD with feedforward, which its own table on page 74 gives as 0.0%). No class record names this file.
    # The lab copy (zip of 2026-11-25) has no chapter 11 or 12, so the deck carries no "lab". Entered by stage
    # site:join of the run site-1208 (2026-12-08), on the learner's request of that day.
    {
        "id": "slampid2", "course": "estimation", "file": "추정과제어_3일차_개정_20261201_13-15차시 보충.pdf", "pages": 93,
        "name": "로봇 추정과 제어 3일차: SLAM과 PID 제어 (개정판, 13~15차시 보충)", "short": "추정과 제어 3일차 개정판",
        "note": "12/3 오후에 저장된 개정판입니다. 파일 이름의 날짜는 20261201입니다. 첫 판(84쪽)을 고쳐 93쪽이 되었습니다. 표지 제목이 'SLAM과 PID 제어'로 바뀌었고, 예제 경로는 examples\\vol3\\11-slam과 12-pid로, '앞먹임'은 '피드포워드'로 바뀌었습니다. 새로 생긴 쪽은 교재 밖 보충 네 쪽(현장의 SLAM 46쪽, 진짜 모터의 토크 58쪽, 마찰과 적분 65쪽, 자동 튜닝 77쪽)과, 첫 판에서 한 쪽씩이던 12.9절~12.12절을 아홉 쪽으로 늘린 78~86쪽입니다. 코드 쪽에는 번호를 단 풀이가, 실행 결과 쪽에는 다시 실행한 숫자가 더해졌습니다. 15차시 확인 문제(88쪽)의 질문도 고쳐졌습니다. 그래서 46쪽부터 쪽 번호가 첫 판과 다릅니다. 수업 기록에 이 파일은 아직 없습니다.",
        "sessions": [
            (11, "SLAM의 닭과 달걀, 라이다, 바퀴 오도메트리 지도", 4, "11장 들어가며~11.2"),
            (12, "스캔 정합 ICP와 점유 격자 지도", 21, "11.3~11.4"),
            (13, "파티클 필터, 루프 닫기, SLAM 실습", 37, "11.5~11.9"),
            (14, "PID의 P, D, I, 제어 주기, 적분 와인드업", 53, "12장 들어가며~12.6"),
            (15, "미분 킥, 튜닝, 피드포워드(feedforward), 2관절 팔 실습", 72, "12.7~12.13"),
        ],
    },
    # The day-4 deck of 로봇 추정과 제어 (cover: "4일차 부딪히지 않는 길 찾기"), saved on 2026-12-07 at 08:48 and
    # committed in the course repository as 6f9f18a (2026-12-07 14:38, with src/13-path-planning). Topics and book
    # sections are the timetable on its page 2. The lab copy has no chapter 13, so the deck carries no "lab". The class
    # of 2026-12-07 taught sessions 16 to 18 in the morning (pages 6 to 57): see DAYS. Entered by stage site:join of
    # the run site-1208 (2026-12-08), on the learner's request of that day. The longer edition with the same cover,
    # saved on 2026-12-08, is path2 (below): the class of 2026-12-08 taught sessions 19 and 20 from it, so the note
    # says so since stage kit:text of site-1208b (sessions 19 and 20 here show that day through SAME_CONTENT).
    {
        "id": "path", "course": "estimation", "file": "추정과제어-4일차_보완.pdf", "pages": 90,
        "name": "로봇 추정과 제어 4일차: 부딪히지 않는 길 찾기", "short": "추정과 제어 4일차",
        "note": "12/7 아침에 저장된 교안입니다. 파일 이름에 '보완'이 붙어 있습니다. 교안 2쪽의 시간표는 16~20차시를 책 13장 경로 계획(path planning)에 둡니다. 차시마다 직접 실행, 확인 문제, 정리 쪽으로 끝납니다. 87~89쪽은 4일차 용어 사전이고, 90쪽은 4일차 마무리와 숙제입니다. 학습자가 12/7 오전에 18차시 정리인 57쪽까지 배웠다고 적었습니다. 19차시와 20차시는 12/8 오전에 이 교안 대신 보충판(157쪽)의 83쪽부터 끝까지로 배웠습니다.",
        "sessions": [
            (16, "구성 공간(C-space): 규칙이 갇히는 곳, 로봇을 점으로", 6, "13장 들어가며~13.1"),
            (17, "격자 경로 탐색: BFS, 다익스트라, A*", 23, "13.2"),
            (18, "퍼텐셜 필드와 거리장, 표본 기반 계획", 39, "13.3~13.4"),
            (19, "경로 다듬기, 시간 매개변수화(time parameterization), 손끝 확인", 58, "13.5~13.6"),
            (20, "실습: 기둥 사이로 팔 뻗기, 13장 정리", 74, "13.7~13.8"),
        ],
    },
    # The longer day-4 deck (file "추정과제어 경로 설계 및 mujoco 보충.pdf", saved on 2026-12-08 at 10:05, untracked in the
    # course repository that day; cover and the timetable on page 2 as in path). Entered by stage kit:text of the run
    # site-1208b (2026-12-08) as a text-only deck: the learner asked that day for the text of the deck, taken with
    # PDFium, pdftotext and Ghostscript, and no page pictures (SP/decks/README.md, "글만 옮긴 교안"). Measured against
    # path (SP/decks/STATE.md, "kit:text"): pages 1 to 82 (sessions 16 to 18) hold path's pages 1 to 57 except its
    # three "직접 실행 10분" pages, 37 with the same characters and 17 nearly the same (a sign moved or a few words
    # changed), plus three rewritten "직접 실행" pages, twelve pages that show a figure after its code page and the
    # appendices A (formulas) and B (terms) of each session; pages 83 to 157 (sessions 19 and 20) rewrite path's pages
    # 58 to 90 under the same page titles (75 pages for 33), with "그림으로 보기" pages, the appendices A and B and, in
    # session 19, an appendix C that reviews kinematics. The class of 2026-12-08 taught sessions 19 and 20 from it
    # (see DAYS). The lab copy has no chapter 13, so the deck carries no "lab".
    {
        "id": "path2", "course": "estimation", "file": "추정과제어 경로 설계 및 mujoco 보충.pdf", "pages": 157,
        "text_only": True,
        "name": "로봇 추정과 제어 4일차: 부딪히지 않는 길 찾기 (경로 설계와 MuJoCo 보충판)", "short": "추정과 제어 4일차 보충판",
        "note": "12/8 아침에 저장된 판입니다. 파일 이름은 '경로 설계 및 mujoco 보충'입니다. 표지와 2쪽 시간표는 4일차 교안(90쪽)과 같고, 쪽이 157쪽으로 늘었습니다. 16~18차시(1~82쪽)는 4일차 교안의 1~57쪽을 거의 그대로 담았습니다. 더해진 쪽은 코드 쪽 다음에 그 그림을 보이는 쪽 12쪽(8, 11, 12, 15, 20, 24, 35, 42, 46, 62, 64, 69쪽)과, 차시마다 붙은 부록 A 수식 풀이와 부록 B 용어 정리(29~32, 52~55, 78~82쪽)입니다. 직접 실행 쪽 셋도 다시 썼습니다. 19~20차시(83~157쪽)는 같은 쪽 제목으로 다시 쓰여 33쪽이 75쪽이 되었습니다. 그림으로 보기 쪽, 부록 A와 B, 19차시의 부록 C 복습(114~118쪽)이 있습니다. 4일차 교안 끝의 용어 사전(87~89쪽)은 이 판에 없고, 그 자리를 차시마다의 부록 B가 맡습니다. 학습자가 12/8 오전에 이 교안의 83쪽부터 끝까지 배웠다고 적었습니다. 이 교안은 쪽을 찍은 그림 대신 글과 표와 그림으로 다시 그렸습니다.",
        "sessions": [
            (16, "구성 공간(C-space): 규칙이 갇히는 곳, 로봇을 점으로", 6, "13장 들어가며~13.1"),
            (17, "격자 경로 탐색: BFS, 다익스트라, A*", 33, "13.2"),
            (18, "퍼텐셜 필드와 거리장, 표본 기반 계획", 56, "13.3~13.4"),
            (19, "경로 다듬기, 시간 매개변수화(time parameterization), 손끝 확인", 83, "13.5~13.6"),
            (20, "실습: 기둥 사이로 팔 뻗기, 13장 정리", 119, "13.7~13.8"),
        ],
    },
    # The three day-5 decks of 로봇 추정과 제어 (cover: "5일차 바퀴 로봇을 목적지까지, 21~25차시 · 책 14장 내비게이션"),
    # entered by stage dwa:kit of the run dwa (2026-12-10) as text-only decks, by the learner's rule of 2026-12-08 for new
    # decks. Topics and book sections are the timetables on their page 2 (the three agree; navi writes "정리" where the
    # other two write "14장 정리" in session 25). Measured on the kit's text (SP/decks/STATE.md, "dwa:kit"):
    # - navi2 ("추정과제어 5챕터 보충(21~23차시).pdf", saved 2026-12-09 09:20, committed in the course repository as 5a0a40f
    #   on 2026-12-09 10:43 with src/14-navigation) holds sessions 21 to 23 only (pages 5 to 105), rewritten and longer
    #   than navi's pages 3 to 39. The learner wrote on 2026-12-10 that the class of 2026-12-09 morning taught it from
    #   start to end (see DAYS).
    # - navi3 ("추정과제어 5일차 보충(24-25차시).pdf", saved 2026-12-10 10:06, added to the course repository's index but not
    #   committed that day) is, in the learner's words, the revised and expanded edition of navi2: its pages 1 to 98
    #   carry navi2's 105 pages in order (62 with the same characters, 31 nearly the same; navi2's pages 6 and 7 became
    #   one page, three figure pages 16, 20 and 52 went, and 22, 80 and 86 left part of their text in a neighbour), and
    #   pages 99 to 148 are new sessions 24 and 25 (navi's pages 40 to 66 rewritten as 50 pages, with appendices).
    #   Page 98, where the learner's first message put the end of that morning, is navi2's last page (105).
    # - navi ("추정과_제어_5챕터.pdf", saved 2026-12-09 09:25, in the same commit 5a0a40f) is the short form of all five
    #   sessions (66 pages). No class record names it (SP/decks/STATE.md lists the questions for the learner).
    # Order as vision2, vision, vision0: the deck used in class first, the first edition last. The lab copy has no
    # chapter 14, so no deck carries a "lab". None of the three shares a page with path or path2.
    {
        "id": "navi2", "course": "estimation", "file": "추정과제어 5챕터 보충(21~23차시).pdf", "pages": 105,
        "text_only": True,
        "name": "로봇 추정과 제어 5일차: 바퀴 로봇을 목적지까지 (21~23차시 보충판)", "short": "추정과 제어 5일차 보충판",
        "note": "12/9 아침에 저장된 보충판입니다. 파일 이름은 '5챕터 보충(21~23차시)'입니다. 표지와 2쪽 시간표는 5일차 교안(66쪽)과 같이 21~25차시를 책 14장 내비게이션에 두지만, 이 파일에는 21~23차시(5~105쪽)만 있습니다. 3쪽은 실습 환경 준비, 4쪽은 5일차 전체 구조입니다. 21~23차시는 5일차 교안의 3~39쪽(37쪽)을 101쪽으로 다시 쓰고 늘렸습니다. 그림 읽기 쪽, 현장 사례, 차시마다의 부록 A 수식 풀이와 부록 B 용어 정리가 더해졌습니다. 예제 경로는 examples\\vol3\\14-navigation입니다. 학습자가 12/9 오전에 이 교안을 처음부터 끝까지 배웠다고 적었습니다. 12/10에 저장된 개정증보판(148쪽)의 1~98쪽이 이 교안의 내용입니다. 이 교안은 쪽을 찍은 그림 대신 글과 표와 그림으로 다시 그렸습니다.",
        "sessions": [
            (21, "차동 구동(differential drive), 옆으로 못 가는 로봇", 5, "14장 들어가며~14.1"),
            (22, "점으로 가기, 순수 추종(pure pursuit)과 스탠리", 45, "14.2~14.3"),
            (23, "비용 지도(costmap)와 동적 창 방식(DWA, dynamic window approach)", 76, "14.4~14.5"),
        ],
    },
    {
        "id": "navi3", "course": "estimation", "file": "추정과제어 5일차 보충(24-25차시).pdf", "pages": 148,
        "text_only": True,
        "name": "로봇 추정과 제어 5일차: 바퀴 로봇을 목적지까지 (개정증보판, 24~25차시 보충)", "short": "추정과 제어 5일차 개정증보판",
        "note": "12/10 아침에 저장된 개정증보판입니다. 파일 이름은 '5일차 보충(24-25차시)'입니다. 표지와 2~4쪽은 보충판(105쪽)과 같습니다. 1~98쪽은 보충판의 105쪽을 차례대로 담았습니다. 62쪽은 글이 같고 31쪽은 거의 같습니다. 보충판의 6쪽과 7쪽은 한 쪽이 되었고, 그림 쪽 셋(16, 20, 52쪽)은 빠졌고, 22, 80, 86쪽은 글의 일부가 이웃 쪽에 들었습니다. 99~148쪽은 새로 쓴 24~25차시입니다. 5일차 교안(66쪽)의 40~66쪽(27쪽)이 50쪽이 되었고, 24차시의 부록 C 복습(오도메트리, EKF, 좌표계, MCL)과 부록 D-3(실물 TurtleBot3의 ROS 2 실행 순서), 25차시의 부록 C-1 복습(A*)이 있습니다. 141쪽은 5일차 정리, 142쪽은 5일차와 과정 마무리입니다. 학습자는 이 교안을 보충판의 개정증보판이라고 적었고, 12/9 오전에 이 교안의 98쪽까지 배웠다고도 적었습니다. 98쪽은 23차시 부록 B 용어 정리로, 보충판의 마지막 쪽(105쪽)과 글이 같습니다. 24~25차시는 수업 기록이 아직 없습니다. 이 교안은 쪽을 찍은 그림 대신 글과 표와 그림으로 다시 그렸습니다.",
        "sessions": [
            (21, "차동 구동(differential drive), 옆으로 못 가는 로봇", 5, "14장 들어가며~14.1"),
            (22, "점으로 가기, 순수 추종(pure pursuit)과 스탠리", 41, "14.2~14.3"),
            (23, "비용 지도(costmap)와 동적 창 방식(DWA, dynamic window approach)", 71, "14.4~14.5"),
            (24, "위치 추정과 합치기, 막혔을 때, Nav2", 99, "14.6~14.8"),
            (25, "실습: 방 안의 네 목적지 돌기, 14장 정리", 127, "14.9~14.10"),
        ],
    },
    {
        "id": "navi", "course": "estimation", "file": "추정과_제어_5챕터.pdf", "pages": 66,
        "text_only": True,
        "name": "로봇 추정과 제어 5일차: 바퀴 로봇을 목적지까지", "short": "추정과 제어 5일차",
        "note": "12/9 아침에 저장된 교안입니다. 파일 이름은 '추정과_제어_5챕터'입니다. 교안 2쪽의 시간표는 21~25차시를 책 14장 내비게이션에 둡니다. 차시마다 직접 실행, 확인 문제, 정리 쪽으로 끝나고, 66쪽은 5일차와 과정 마무리입니다. 예제 폴더는 build-src/vol3/v3c14로 적혀 있습니다. 같은 차시를 더 길게 담은 판이 둘 있습니다. 21~23차시는 같은 날 저장된 보충판(105쪽)이, 21~25차시는 12/10에 저장된 개정증보판(148쪽)이 담습니다. 수업 기록에 이 파일은 아직 없습니다. 이 교안은 쪽을 찍은 그림 대신 글과 표와 그림으로 다시 그렸습니다.",
        "sessions": [
            (21, "차동 구동(differential drive), 옆으로 못 가는 로봇", 3, "14장 들어가며~14.1"),
            (22, "점으로 가기, 순수 추종(pure pursuit)과 스탠리", 16, "14.2~14.3"),
            (23, "비용 지도(costmap)와 동적 창 방식(DWA, dynamic window approach)", 28, "14.4~14.5"),
            (24, "위치 추정과 합치기, 막혔을 때, Nav2", 40, "14.6~14.8"),
            (25, "실습: 방 안의 네 목적지 돌기, 정리", 53, "14.9~14.10"),
        ],
    },
    # The two decks "로봇 SLAM 12교시" (covers: "로봇 SLAM 12교시 · 책 3권 11장(+8장 일부) 교안, 1일차 왜 어렵고, 무엇이
    # 틀어지나, 1~6교시" and "로봇 SLAM 12교시 · 책 3권 11장 교안, 2일차 맞추고, 칠하고, 찾고, 닫는다, 7~12교시"), saved
    # on 2026-12-11 at 10:11:50 and 10:11:52 and untracked in the course repository on 2026-12-15. Entered by stage
    # kit:slam12 of the run codex-1214 (2026-12-15) as text-only decks, by the learner's rule of 2026-12-08 for new
    # decks. Course: they follow book chapters 11 and 8, the chapters of 로봇 추정과 제어 (CHAPTER_COURSE), as the
    # makeup deck mujoco stands with 로봇 기초.
    # - They count 교시 (a period of 50 minutes, six a day), not 차시: "unit" says so, check_deck() then looks for
    #   "<n>교시" on a period's title page, and the pages write 교시 for these decks.
    # - Topics are the titles on the periods' title pages (the timetable on page 2 of each deck has shorter forms of
    #   them: "닭과 달걀", "바퀴만 믿으면" and so on), with the English term at its first use. Book sections are the
    #   timetable's column 책; the title pages of periods 5 and 6 add "에서 SLAM에 필요한 만큼" to the chapter 8 sections.
    # - Measured on the kit's text (SP/decks/STATE.md, "kit:slam12"; difflib ratio on the text without blanks, best
    #   older page): no page has the characters of a page of slampid, slampid2, est or est0. 18 of slam12a's 45 pages
    #   resemble one (ratio 0.5 or more): 9 a page of session 11 of slampid, 9 a page of est or est0. 20 of slam12b's
    #   48 pages resemble a page of sessions 12 and 13 of slampid. Title pages, exercises, most quizzes, summaries and
    #   the ROS 2 practice of period 12 (slam12b pages 41 to 47) are new.
    # - The decks call the exercises slab01.py to slab11.py; the class folder src\SLAM12_수업자료 (README.txt of
    #   2026-12-09, untracked in the course repository) holds them as c01_wall_offset.py to c11_loop_radius.py.
    # - The class: the learner wrote on 2026-12-14 that they attended the SLAM supplement class on Friday 2026-12-11
    #   and named the class folder, no deck, period or page. So DAYS puts slam12a on that day as a whole, because its
    #   title says 1일차, and slam12b on no day. No "lab": the lab copy has no such examples.
    {
        "id": "slam12a", "course": "estimation", "root": "book", "file": "SLAM 12교시 1일차 (1~6교시).pdf", "pages": 45,
        "text_only": True, "unit": "교시",
        "name": "로봇 SLAM 12교시 1일차: 왜 어렵고, 무엇이 틀어지나 (1~6교시)", "short": "SLAM 12교시 1일차",
        "note": "12/11 오전에 저장된 교안입니다. 표지는 '로봇 SLAM 12교시 · 책 3권 11장(+8장 일부) 교안'이고, 1일차의 제목은 '왜 어렵고, 무엇이 틀어지나'입니다. 다른 교안은 차시로 세지만 이 교안은 교시로 셉니다. 한 교시는 50분이고 하루가 여섯 교시입니다. 2쪽은 1일차 시간표입니다. 1~4교시는 책 11장 들어가며부터 11.2절까지를, 5~6교시는 8.1절, 8.3절, 8.5~8.7절에서 SLAM에 필요한 만큼을 다룹니다. 교시마다 학습 목표 쪽으로 시작하고 직접 실행, 확인 문제, 정리 쪽으로 끝납니다. 45쪽은 1일차 마무리입니다. 추정과 제어 3일차 교안(11차시)과 추정과 제어 1일차 교안이 다룬 주제를 새 쪽으로 다시 쓴 교안입니다. 글이 모두 같은 쪽은 없고, 45쪽 가운데 18쪽은 그 교안들의 쪽과 글이 많이 겹칩니다(추정과 제어 3일차와 9쪽, 추정과 제어 1일차와 9쪽). 교안은 직접 실행 파일을 slab01.py~slab06.py로 적습니다. 수업에서 받은 같은 교시의 파일은 이름이 c01_wall_offset.py부터 c06_banana_wrap.py까지이고, 이 사이트의 11장 자습 페이지도 그 이름을 씁니다. 12/11 보충 수업의 기록에는 교시와 쪽이 없어서 교시별 수업 날짜는 비어 있습니다. 이 교안은 쪽을 찍은 그림 대신 글과 표와 그림으로 다시 그렸습니다.",
        "sessions": [
            (1, "닭과 달걀: 지도와 위치, 무엇이 먼저인가", 3, "11장 들어가며"),
            (2, "라이다(lidar) 흉내 내기: 로봇이 보는 세상", 9, "11.1 앞부분"),
            (3, "스캔을 방으로 옮기고, 포즈를 잇는다", 15, "11.1 뒷부분"),
            (4, "바퀴만 믿으면: 오도메트리(odometry)와 번지는 지도", 22, "11.2"),
            (5, "틀림을 숫자로: 정규분포의 곱과 칼만 필터(Kalman filter)", 28, "8.1, 8.3"),
            (6, "불확실성의 모양: 타원, 바나나, 각도", 37, "8.5~8.7"),
        ],
    },
    {
        "id": "slam12b", "course": "estimation", "root": "book", "file": "SLAM 12교시 2일차 (7~12교시).pdf", "pages": 48,
        "text_only": True, "unit": "교시",
        "name": "로봇 SLAM 12교시 2일차: 맞추고, 칠하고, 찾고, 닫는다 (7~12교시)", "short": "SLAM 12교시 2일차",
        "note": "12/11 오전에 저장된 교안입니다. 표지는 '로봇 SLAM 12교시 · 책 3권 11장 교안'이고, 2일차의 제목은 '맞추고, 칠하고, 찾고, 닫는다'입니다. SLAM 12교시 1일차 교안(45쪽)에서 이어지는 7~12교시입니다. 2쪽은 2일차 시간표입니다. 7~11교시는 책 11.3절부터 11.6절까지와 11.8절을, 12교시는 11.7절과 ROS 2의 slam_toolbox 실습(Docker)을 다룹니다. 교시마다 학습 목표 쪽으로 시작하고 직접 실행(12교시는 직접 해 보기), 확인 문제, 정리 쪽으로 끝납니다. 48쪽은 열두 교시를 돌아보는 쪽입니다. 추정과 제어 3일차 교안의 12~13차시가 다룬 주제를 새 쪽으로 다시 쓴 교안입니다. 글이 모두 같은 쪽은 없고, 48쪽 가운데 20쪽은 추정과 제어 3일차 교안의 쪽과 글이 많이 겹칩니다. 12교시의 ROS 2 실습 쪽(41~47쪽)은 추정과 제어 3일차 교안에 없는 새 쪽입니다. 교안은 직접 실행 파일을 slab07.py~slab11.py로 적습니다. 수업에서 받은 같은 교시의 파일은 이름이 c07_wrong_pairs.py부터 c11_loop_radius.py까지이고, 이 사이트의 11장 자습 페이지도 그 이름을 씁니다. 12교시의 파일은 ros 폴더에 있습니다. 이 교안을 쓴 수업의 기록은 없습니다. 이 교안은 쪽을 찍은 그림 대신 글과 표와 그림으로 다시 그렸습니다.",
        "sessions": [
            (7, "두 스캔 맞추기: 짝과 ICP", 3, "11.3 앞부분"),
            (8, "처음 추측과 스캔 정합 오도메트리(scan-matching odometry)", 11, "11.3 뒷부분"),
            (9, "점유 격자(occupancy grid): 위치를 알 때 지도 그리기", 17, "11.4"),
            (10, "파티클 필터(particle filter): 지도를 알 때 위치 찾기", 24, "11.5"),
            (11, "루프 닫기(loop closure)와 방 한 바퀴 SLAM", 31, "11.6, 11.8"),
            (12, "ROS 2로 지도 그리기: slam_toolbox", 39, "11.7"),
        ],
    },
    # The decks of 로봇 학습과 현장 (book chapters 15 to 20, five days) and 로봇 현장으로 (book chapters 21 to 24, four
    # days). The learner on 2026-12-22: "새 PDF 모두 자습서 사이트에 넣을 것"; text-only by the rule of 2026-12-08, with
    # what text cannot carry drawn again (SP/decks/README.md). Entered by the main session of the cloud run on
    # 2026-12-22 from the course repository's 9e27b44. Topics and book sections are the title pages of the sessions.
    # Several days have more than one edition; the overlap was measured on the kit's text without blanks (difflib ratio,
    # best page of the shorter edition):
    # - day 1: learn1 (62 pages) is the first form. learn1b ("추가 자료", 128) keeps its timetable: 14 pages nearly the
    #   same (0.8 or more), 39 alike (0.5 or more), 75 new, with the appendices A to D and a glossary at the end. learn1c
    #   ("261216_4차시이후", 70) is sessions 4 and 5 of learn1b revised: 39 of its pages are the same or nearly.
    # - day 2: learn2 (62) is the first form, learn2b ("2일차 (6~10차시)", 165) the long one: 19 the same or nearly, 37
    #   alike, 109 new.
    # - day 3: learn3 (59) is the first form, learn3b ("3일차_Simple", 133) the long one: 7 nearly, 32 alike, 94 new.
    #   learn3c ("3일차_Simple_20261223", 145) is learn3b revised a day later: 119 of its pages are the same or nearly,
    #   9 alike, 17 new (eight each in sessions 13 and 14). The learner put it into the course repository on 2026-12-23
    #   (9c1ec82) and sent it to the cloud session the same day.
    # Order as vision2, vision, vision0: the edition used in class first, the first form last.
    {
        "id": "learn1b", "course": "learning", "file": "학습과현장-1일차_추가 자료.pdf", "pages": 128,
        "text_only": True, "saved": "2026-12-15T08:47",
        "name": "로봇 학습과 현장 1일차: 물건을 잡고 옮기기 (추가 자료판)", "short": "학습과 현장 1일차 추가 자료판",
        "note": "12/15 아침에 저장된 판입니다. 파일 이름은 '1일차_추가 자료'입니다. 시간표는 1일차 교안(62쪽)과 같고 128쪽으로 늘었습니다. 14쪽은 1일차 교안과 거의 같고, 39쪽은 비슷하고, 75쪽은 새 내용입니다. 3~6쪽은 실습 환경과 1일차 전체 구조이고, 117~119쪽은 용어 사전, 120~127쪽은 부록 A~D(학습으로 잡을 곳 찾기, 잡기 계획 도구, 흡착 그리퍼, 촉각 센서)입니다.",
        "sessions": [
            (1, "그리퍼(gripper): 로봇의 손", 7, "15장 들어가며~15.1"),
            (2, "잡기의 물리: 마찰 원뿔(friction cone)", 26, "15.2"),
            (3, "잡는 자세 고르기: 팔, 요(yaw), 카메라가 본 점", 44, "15.3"),
            (4, "경로, 접촉과 힘 센서, 부드럽게 내려놓기", 68, "15.4~15.6"),
            (5, "집고 놓기를 상태 기계(state machine)로, 스무 번 실습, MoveIt", 89, "15.7~15.10"),
        ],
    },
    {
        "id": "learn1c", "course": "learning", "file": "학습과현장-1일차_261216_4차시이후.pdf", "pages": 70,
        "text_only": True, "saved": "2026-12-16T09:00",
        "name": "로봇 학습과 현장 1일차: 물건을 잡고 옮기기 (4차시부터 다시 쓴 판)", "short": "학습과 현장 1일차 4차시 이후판",
        "note": "파일 이름에 12/16이 적힌 판입니다. 추가 자료판(128쪽)의 4~5차시와 끝의 용어 사전, 부록 A~D를 70쪽으로 다시 썼습니다. 39쪽은 추가 자료판과 같거나 거의 같습니다. 1~3차시는 이 파일에 없습니다.",
        "sessions": [
            (4, "경로, 접촉과 힘 센서, 부드럽게 내려놓기", 1, "15.4~15.6"),
            (5, "집고 놓기를 상태 기계(state machine)로, 스무 번 실습, MoveIt", 29, "15.7~15.10"),
        ],
    },
    # The edition that came into the course repository on 2026-12-22 (commit e5a80d2); its file name says "for reference, some
    # errors". No text layer: read from the page pictures like learn2c (SP/decks/read/learn1r.json).
    {
        "id": "learn1r", "course": "learning", "file": "학습과 현장 1일차_참고용(일부 오류 있음).pdf", "pages": 146,
        "text_only": True, "saved": "2026-12-22",
        "name": "로봇 학습과 현장 1일차: 물건을 잡고 옮기기 (참고용, 그림을 더한 판)", "short": "학습과 현장 1일차 참고용 판",
        "note": "12/22에 강의 저장소에 들어온 판입니다. 파일 이름에 '참고용(일부 오류 있음)'이라고 적혀 있고, 어디가 틀렸는지는 적혀 있지 않습니다. 추가 자료판(128쪽)의 시간표에 그림과 식 풀이를 더해 146쪽입니다. 47쪽은 다른 판과 글이 거의 같고, 80쪽은 비슷하고, 19쪽은 이 판에만 있습니다. 135~137쪽은 용어 사전, 138~145쪽은 부록 A~D입니다. PDF에 글자 층이 없어서 쪽 그림에서 글을 읽어 옮겼습니다.",
        "sessions": [
            (1, "그리퍼(gripper): 로봇의 손", 7, "15장 들어가며~15.1"),
            (2, "잡기의 물리: 마찰 원뿔(friction cone)", 28, "15.2"),
            (3, "잡는 자세 고르기: 팔, 요(yaw), 카메라가 본 점", 53, "15.3"),
            (4, "경로, 접촉과 힘 센서, 부드럽게 내려놓기", 83, "15.4~15.6"),
            (5, "집고 놓기를 상태 기계(state machine)로, 스무 번 실습, MoveIt", 105, "15.7~15.10"),
        ],
    },
    {
        "id": "learn1", "course": "learning", "file": "학습과현장-1일차.pdf", "pages": 62,
        "text_only": True, "saved": "2026-12-15T09:26",
        "name": "로봇 학습과 현장 1일차: 물건을 잡고 옮기기", "short": "학습과 현장 1일차",
        "note": "12/15 아침에 저장된 첫 판입니다. 2쪽의 시간표는 1~5차시를 책 15장 매니퓰레이션(manipulation)에 둡니다. 같은 차시를 더 길게 담은 추가 자료판(128쪽)이 있습니다.",
        "sessions": [
            (1, "그리퍼(gripper): 로봇의 손", 3, "15장 들어가며~15.1"),
            (2, "잡기의 물리: 마찰 원뿔(friction cone)", 14, "15.2"),
            (3, "잡는 자세 고르기: 팔, 요(yaw), 카메라가 본 점", 25, "15.3"),
            (4, "경로, 접촉과 힘 센서, 부드럽게 내려놓기", 38, "15.4~15.6"),
            (5, "집고 놓기를 상태 기계(state machine)로, 스무 번 실습, MoveIt", 49, "15.7~15.10"),
        ],
    },
    {
        "id": "learn2b", "course": "learning", "file": "학습과 현장 2일차 (6~10차시).pdf", "pages": 165,
        "text_only": True, "saved": "2026-12-21",
        "name": "로봇 학습과 현장 2일차: 앞을 내다보며 움직이기 (긴 판)", "short": "학습과 현장 2일차 긴 판",
        "note": "12/21 수업에 쓴 판입니다. 파일 이름은 '2일차 (6~10차시)'입니다. 시간표는 2일차 교안(62쪽)과 같고 165쪽으로 늘었습니다. 19쪽은 2일차 교안과 같거나 거의 같고, 37쪽은 비슷하고, 109쪽은 새 내용입니다. 절마다 현장에서 볼 요약(cheat sheet) 쪽이 있습니다. 145~149쪽은 용어 사전, 150~155쪽은 부록 A~D, 157~165쪽은 차시마다의 수식 풀이입니다.",
        "sessions": [
            (6, "최적 제어(optimal control) 문제와 LQR", 6, "16장 들어가며~16.2"),
            (7, "MPC(model predictive control): 매 주기 다시 계획하기", 45, "16.3"),
            (8, "예측 구간(prediction horizon)과 계산 시간, 비선형 MPC", 71, "16.4~16.5"),
            (9, "표본 기반 MPC: 무작위 사격과 MPPI", 95, "16.6"),
            (10, "실습: 진자 흔들어 올리기, 16장 정리", 122, "16.7~16.8"),
        ],
    },
    # The edition of the class of 2026-12-17 (its file name has the date): session 6 alone. The PDF has no text layer; the
    # text was read from the page pictures on 2026-12-22 (SP/decks/redraw/scan.py and mend.py, SP/decks/read/learn2c.json).
    # 12 of its 39 pages have (nearly) the text of learn2b's pages 1 to 44, 25 resemble one, pages 23 and 31 are its own.
    {
        "id": "learn2c", "course": "learning", "file": "학습과현장-2일차_261217_1.pdf", "pages": 39,
        "text_only": True, "saved": "2026-12-17",
        "name": "로봇 학습과 현장 2일차: 앞을 내다보며 움직이기 (6차시, 12월 17일 판)", "short": "학습과 현장 2일차 12월 17일 판",
        "note": "파일 이름에 12/17이 적힌 판입니다. 2쪽의 시간표는 6~10차시이지만 6차시만 39쪽에 담았습니다. 12쪽은 긴 판(165쪽)의 같은 차시와 글이 거의 같고, 25쪽은 비슷하고, 2쪽(23쪽의 계획 수 표와 31쪽의 고유값)은 이 판에만 있습니다. PDF에 글자 층이 없어서 쪽 그림에서 글을 읽어 옮겼습니다.",
        "sessions": [
            (6, "최적 제어(optimal control) 문제와 LQR", 5, "16장 들어가며~16.2"),
        ],
    },
    {
        "id": "learn2", "course": "learning", "file": "학습과현장-2일차.pdf", "pages": 62,
        "text_only": True, "saved": "2026-12-15T09:26",
        "name": "로봇 학습과 현장 2일차: 앞을 내다보며 움직이기", "short": "학습과 현장 2일차",
        "note": "12/15 아침에 저장된 첫 판입니다. 2쪽의 시간표는 6~10차시를 책 16장 MPC 맛보기에 둡니다. 같은 차시를 더 길게 담은 긴 판(165쪽)이 있습니다.",
        "sessions": [
            (6, "최적 제어(optimal control) 문제와 LQR", 3, "16장 들어가며~16.2"),
            (7, "MPC(model predictive control): 매 주기 다시 계획하기", 16, "16.3"),
            (8, "예측 구간(prediction horizon)과 계산 시간, 비선형 MPC", 28, "16.4~16.5"),
            (9, "표본 기반 MPC: 무작위 사격과 MPPI", 39, "16.6"),
            (10, "실습: 진자 흔들어 올리기, 16장 정리", 50, "16.7~16.8"),
        ],
    },
    {
        "id": "learn3c", "course": "learning", "file": "학습과 현장 3일차_Simple_20261223.pdf", "pages": 145,
        "text_only": True, "saved": "2026-12-23",
        "name": "로봇 학습과 현장 3일차: 강화 학습, 시행착오로 배우는 로봇 (12월 23일 판)", "short": "학습과 현장 3일차 12월 23일 판",
        "note": "12/23 수업에 쓴 판입니다. 파일 이름은 '3일차_Simple_20261223'입니다. 하루 앞선 Simple 판(133쪽)을 고치고 늘렸습니다. 119쪽은 Simple 판과 거의 같고, 9쪽은 비슷하고, 17쪽은 새 내용입니다. 새 쪽은 13차시(PPO)와 14차시(환경과 보상 설계)에 모여 있습니다. 135~136쪽은 LQR, MPC, MPPI, PPO를 언제 쓰는지, 139~140쪽은 용어 사전, 141~145쪽은 부록 A~E의 수식 풀이입니다.",
        "sessions": [
            (11, "에이전트(agent)와 환경, 보상과 할인과 가치", 5, "17장 들어가며~17.2"),
            (12, "표로 배우기(Q-러닝)와 정책 경사(policy gradient)", 34, "17.3~17.4"),
            (13, "PPO(proximal policy optimization): 가치망, GAE, 클리핑", 58, "17.5"),
            (14, "직접 만든 환경, 보상과 관측과 행동 설계", 87, "17.6~17.7"),
            (15, "씨앗(seed)과 정직한 비교, PPO 대 MPPI", 114, "17.8~17.10"),
        ],
    },
    {
        "id": "learn3b", "course": "learning", "file": "학습과 현장 3일차_Simple.pdf", "pages": 133,
        "text_only": True, "saved": "2026-12-22T09:49",
        "name": "로봇 학습과 현장 3일차: 강화 학습, 시행착오로 배우는 로봇 (Simple 판)", "short": "학습과 현장 3일차 Simple 판",
        "note": "12/22 수업에 쓴 판입니다. 파일 이름은 '3일차_Simple'입니다. 시간표는 3일차 교안(59쪽)과 같고 133쪽으로 늘었습니다. 7쪽은 3일차 교안과 거의 같고, 32쪽은 비슷하고, 94쪽은 새 내용입니다. 123~124쪽은 LQR, MPC, MPPI, PPO를 언제 쓰는지, 127~128쪽은 용어 사전, 129~133쪽은 부록 A~E의 수식 풀이입니다. 하루 뒤에 고치고 늘린 12월 23일 판(145쪽)이 있습니다.",
        "sessions": [
            (11, "에이전트(agent)와 환경, 보상과 할인과 가치", 5, "17장 들어가며~17.2"),
            (12, "표로 배우기(Q-러닝)와 정책 경사(policy gradient)", 34, "17.3~17.4"),
            (13, "PPO(proximal policy optimization): 가치망, GAE, 클리핑", 57, "17.5"),
            (14, "직접 만든 환경, 보상과 관측과 행동 설계", 80, "17.6~17.7"),
            (15, "씨앗(seed)과 정직한 비교, PPO 대 MPPI", 102, "17.8~17.10"),
        ],
    },
    {
        "id": "learn3", "course": "learning", "file": "학습과현장-3일차.pdf", "pages": 59,
        "text_only": True, "saved": "2026-12-15T09:26",
        "name": "로봇 학습과 현장 3일차: 강화 학습, 시행착오로 배우는 로봇", "short": "학습과 현장 3일차",
        "note": "12/15 아침에 저장된 첫 판입니다. 2쪽의 시간표는 11~15차시를 책 17장 강화 학습(reinforcement learning)에 둡니다. 같은 차시를 더 길게 담은 Simple 판(133쪽)과 12월 23일 판(145쪽)이 있습니다.",
        "sessions": [
            (11, "에이전트(agent)와 환경, 보상과 할인과 가치", 3, "17장 들어가며~17.2"),
            (12, "표로 배우기(Q-러닝)와 정책 경사(policy gradient)", 15, "17.3~17.4"),
            (13, "PPO(proximal policy optimization): 가치망, GAE, 클리핑", 26, "17.5"),
            (14, "직접 만든 환경, 보상과 관측과 행동 설계", 37, "17.6~17.7"),
            (15, "씨앗(seed)과 정직한 비교, PPO 대 MPPI", 49, "17.8~17.10"),
        ],
    },
    {
        "id": "learn4b", "course": "learning", "file": "학습과 현장 4일차_Simple.pdf", "pages": 128,
        "text_only": True, "saved": "2026-12-24",
        "name": "로봇 학습과 현장 4일차: 보고 따라 하고, 말로 시키기 (Simple 판)", "short": "학습과 현장 4일차 Simple 판",
        "note": "12/28에 75~128쪽을 배웠습니다. 19차시는 75쪽, 20차시는 99쪽에서 시작합니다. 122쪽은 정리, 123~128쪽은 부록입니다. 70쪽짜리 판과 쪽 번호가 다릅니다.",
        "sessions": [
            (16, "보고 따라 하는 로봇", 6, "18장 들어가며~18.3"),
            (17, "행동 복제와 오차 누적", 24, "18.3~18.5"),
            (18, "답이 여럿인 시연, 그리고 실물로", 53, "18.6~18.11"),
            (19, "말로 시키려면: 보고 찾기", 75, "19장 들어가며~19.4"),
            (20, "말을 계획으로, 검사하고 움직이기", 99, "19.5~19.9"),
        ],
    },
    {
        "id": "learn4stage", "course": "learning", "file": "학습과 현장 4일차 스테이지 실습.pdf", "pages": 76,
        "text_only": True, "saved": "2026-12-24",
        "name": "로봇 학습과 현장 4일차: 로봇 팔 실습 10단계", "short": "학습과 현장 4일차 스테이지 실습",
        "note": "1쪽의 지도에 따라 두 단계씩 묶었습니다. 2~9쪽은 준비입니다. 10쪽부터 시뮬레이션에서 시연을 모으고 물체를 찾아 옮깁니다.",
        "stage_titles": {16: "1단계 시범 팔 움직이기", 17: "3단계 따라 배우기", 18: "5단계 고치기",
                         19: "7단계 말로 물체 찾기", 20: "9단계 계획하고 검사하기"},
        "sessions": [
            (16, "1~2단계: 시범 팔과 시연 모으기", 10, "18장"),
            (17, "3~4단계: 따라 배우고 흔들어 보기", 23, "18장"),
            (18, "5~6단계: 고치기와 갈림길", 36, "18장"),
            (19, "7~8단계: 말로 물체를 찾고 위치 재기", 49, "19장"),
            (20, "9~10단계: 계획하고 검사한 뒤 실행하기", 62, "19장"),
        ],
    },
    {
        "id": "learn4", "course": "learning", "file": "학습과현장-4일차.pdf", "pages": 70,
        "text_only": True, "saved": "2026-12-15T09:26",
        "name": "로봇 학습과 현장 4일차: 보고 따라 하고, 말로 시키기", "short": "학습과 현장 4일차",
        "note": "12/15 아침에 저장된 교안입니다. 2쪽의 시간표는 16~18차시를 책 18장 모방 학습(imitation learning)에, 19~20차시를 책 19장 로봇 파운데이션 모델(foundation model)에 둡니다.",
        "sessions": [
            (16, "모방 학습의 시작: 시연과 스크립트 전문가", 3, "18장 들어가며~18.3"),
            (17, "행동 복제(behavior cloning), 오차 누적과 DAgger", 16, "18.4~18.5"),
            (18, "답이 여럿인 시연, 실물로, 흔들리는 팔 실습", 29, "18.6~18.11"),
            (19, "파운데이션 모델로 장면 보고 물체 찾기", 43, "19장 들어가며~19.4"),
            (20, "말을 계획으로, 검사하고 움직이기", 56, "19.5~19.9"),
        ],
    },
    {
        "id": "learn5b", "course": "learning", "file": "학습과현장-5일차-첫째날.pdf", "pages": 69,
        "text_only": True, "saved": "2026-12-29",
        "name": "로봇 학습과 현장 5일차: 시뮬레이션에서 현실로 (첫째 날)", "short": "학습과 현장 5일차 첫째 날",
        "note": "표지와 시간표를 기준으로 21~23차시만 담았습니다. 강의 3시간과 프로젝트 3시간입니다. 67쪽에서 20.5~20.8절은 둘째 날에 다룬다고 안내합니다.",
        "sessions": [
            (21, "현실 차이와 '현실 역할' 팔", 9, "20장 들어가며~20.1"),
            (22, "현실 차이 재기와 시스템 식별", 25, "20.2~20.3"),
            (23, "도메인 무작위화: 모르는 것을 견디기", 42, "20.4"),
        ],
    },
    {
        "id": "learn5stage", "course": "learning", "file": "학습과 현장 5일차 스테이지 실습.pdf", "pages": 143,
        "text_only": True, "saved": "2026-12-29",
        "name": "로봇 학습과 현장 5일차: 제어기 실습 10단계", "short": "학습과 현장 5일차 스테이지 실습",
        "note": "시뮬레이션에서 두 팔의 차이를 재고 제어기를 고릅니다. 20.2절은 이 판에서 21차시에 들어갑니다. 102쪽은 정리, 103쪽부터는 부록입니다.",
        "sessions": [
            (21, "현실 차이와 '현실 역할' 팔", 9, "20장 들어가며~20.2"),
            (22, "현실 차이 재기와 시스템 식별", 29, "20.3"),
            (23, "도메인 무작위화: 모르는 것을 견디기", 46, "20.4"),
            (24, "지연과 잡음과 행동 필터, 조명이 바뀔 때", 64, "20.5~20.6"),
            (25, "현실 쪽 안전과 세 가지 길", 83, "20.7~20.8, 20.10"),
        ],
    },
    {
        "id": "learn5", "course": "learning", "file": "학습과현장-5일차.pdf", "pages": 64,
        "text_only": True, "saved": "2026-12-15T09:26",
        "name": "로봇 학습과 현장 5일차: 시뮬레이션에서 현실로", "short": "학습과 현장 5일차",
        "note": "12/15 아침에 저장된 교안입니다. 2쪽의 시간표는 21~25차시를 책 20장 sim2real에 둡니다.",
        "sessions": [
            (21, "현실 차이(reality gap)와 '현실 역할' 팔", 3, "20장 들어가며~20.1"),
            (22, "현실 차이 재기와 시스템 식별(system identification)", 15, "20.2~20.3"),
            (23, "도메인 무작위화(domain randomization): 모르는 것을 견디기", 29, "20.4"),
            (24, "지연과 잡음과 행동 필터, 조명이 바뀔 때", 40, "20.5~20.6"),
            (25, "현실 쪽 안전과 세 가지 길, 정리", 51, "20.7~20.8, 20.10"),
        ],
    },
    {
        "id": "field1", "course": "field", "file": "현장으로-1일차.pdf", "pages": 64,
        "text_only": True, "saved": "2026-12-15T09:26",
        "name": "로봇 현장으로 1일차: 임무를 끝까지 해내는 로봇", "short": "현장으로 1일차",
        "note": "12/15 아침에 저장된 교안입니다. 차시 번호는 이 과정에서 1부터 다시 셉니다. 2쪽의 시간표는 1~5차시를 책 21장 운용 설계에 둡니다.",
        "sessions": [
            (1, "무엇이 성공이고, 일을 어떻게 나누나: 시나리오와 과업 분해", 3, "21장 들어가며~21.2"),
            (2, "상태를 표로 적고, 돌리기 전에 검사하기", 17, "21.3"),
            (3, "표가 곧 코드, 행동 트리(behavior tree)", 29, "21.4~21.5"),
            (4, "실패를 알아채고, 복구 사다리를 오른다", 41, "21.6~21.7 앞부분"),
            (5, "고장을 넣고, 여러 판으로 잰다", 53, "21.7 뒷부분~21.9"),
        ],
    },
    {
        "id": "field2", "course": "field", "file": "현장으로-2일차.pdf", "pages": 65,
        "text_only": True, "saved": "2026-12-15T09:26",
        "name": "로봇 현장으로 2일차: 카메라에서 바퀴까지", "short": "현장으로 2일차",
        "note": "12/15 아침에 저장된 교안입니다. 2쪽의 시간표는 6~10차시를 책 22장 실시간 비전-제어 파이프라인(pipeline)에 둡니다.",
        "sessions": [
            (6, "사진 한 장이 토픽(topic)이 되기까지", 3, "22장 들어가며~22.1"),
            (7, "한 번에 보는 검출기, IoU와 NMS", 15, "22.2~22.3"),
            (8, "신뢰도 문턱, 그리고 최신 사진만 보는 노드(node)", 27, "22.4~22.5"),
            (9, "상자에서 행동으로, 끊기면 서는 명령(watchdog)", 39, "22.6~22.7"),
            (10, "작은 장치로(ONNX), 그리고 닫힌 고리", 51, "22.8~22.10"),
        ],
    },
    {
        "id": "field3", "course": "field", "file": "현장으로-3일차.pdf", "pages": 65,
        "text_only": True, "saved": "2026-12-15T09:26",
        "name": "로봇 현장으로 3일차: 책상 정리 로봇 팔", "short": "현장으로 3일차",
        "note": "12/15 아침에 저장된 교안입니다. 2쪽의 시간표는 11~15차시를 책 23장 종합 프로젝트에 둡니다.",
        "sessions": [
            (11, "부품을 한 대의 팔에: 요구사항, 설계, 책상 장면", 3, "23장 들어가며~23.2"),
            (12, "사진에서 목록으로, 목록에서 다음 할 일로", 17, "23.3~23.4"),
            (13, "계획한 길로 집고 놓기", 30, "23.5"),
            (14, "실패에서 돌아오고, 여러 판으로 재기", 43, "23.6~23.7 앞부분"),
            (15, "범인을 찾아 맞추고, 실물로(myCobot 280)", 54, "23.7 뒷부분~23.10"),
        ],
    },
    {
        "id": "field4", "course": "field", "file": "현장으로-4일차.pdf", "pages": 57,
        "text_only": True, "saved": "2026-12-15T09:26",
        "name": "로봇 현장으로 4일차: 팀에서 일하는 로봇", "short": "현장으로 4일차",
        "note": "12/15 아침에 저장된 교안입니다. 2쪽의 시간표는 16~20차시를 책 24장 ROS 2 시스템으로 묶기에 둡니다.",
        "sessions": [
            (16, "어디서 자르고, 무엇으로 잇나: 네 노드와 표준 메시지", 3, "24장 들어가며~24.2"),
            (17, "넷을 한 번에 띄우고 들여다보기: 패키지와 launch", 14, "24.3~24.4"),
            (18, "평소에는 조용히, 볼 때는 자세히: 로그와 녹화", 26, "24.5"),
            (19, "고장 셋을 로그와 녹화만으로 찾기", 36, "24.6"),
            (20, "테스트로 지키고, 실물과 Jetson으로", 46, "24.7~24.10"),
        ],
    },
    # Day 3 of the course "로봇 SLAM 24교시" (cover: "책 3권 11장 심화 교안, 3일차 언제 깨지고, 어떻게 버티나, 13~18교시"),
    # the sequel of the two decks "로봇 SLAM 12교시" (slam12a, slam12b), whose periods it numbers on. The learner put the
    # file into the textbook repository on 2026-12-22 (additional/, commit 7d15f7a; saved on 2026-12-18), so its root is
    # "book". Day 4 (periods 19 to 24) follows as slam4.
    {
        "id": "slam3", "course": "estimation", "root": "book", "file": "SLAM 3일차 (13~18교시).pdf", "pages": 54,
        "text_only": True, "saved": "2026-12-18", "unit": "교시",
        "name": "로봇 SLAM 24교시 3일차: 언제 깨지고, 어떻게 버티나 (13~18교시)", "short": "SLAM 24교시 3일차",
        "note": "12/18에 저장된 교안입니다. 표지는 '로봇 SLAM 24교시 · 책 3권 11장 심화 교안'입니다. SLAM 12교시 1~2일차에서 이어지는 13~18교시입니다. 2쪽의 시간표에 교시마다 이어지는 앞 교시와 직접 실행할 예제가 있습니다. 수업 기록은 없습니다.",
        "sessions": [
            (13, "점-대-점과 점-대-선 ICP", 3, "11.3 심화"),
            (14, "ICP가 깨지는 세 경우: 먼 초기값, 끝없는 복도, 지나가는 사람", 11, "11.3 심화"),
            (15, "짝을 찾지 않고 맞추기: 상관 스캔 매칭(CSM)과 NDT", 19, "11.3~11.4 심화"),
            (16, "루프 후보 찾기: 거리와 Scan Context", 27, "11.6 심화"),
            (17, "포즈 그래프(pose graph)를 가우스-뉴턴으로 직접 풀기", 35, "11.6 심화"),
            (18, "틀린 루프와 강인 커널(robust kernel)", 44, "11.6 심화"),
        ],
    },
    # Day 4: its text layer names no letters, only the place and the length of every line. The letters were read from the
    # page pictures on 2026-12-22 and checked against those lengths (SP/decks/redraw/scan.py and mend.py).
    {
        "id": "slam4", "course": "estimation", "root": "book", "file": "SLAM 4일차 (19~24교시).pdf", "pages": 54,
        "text_only": True, "saved": "2026-12-18", "unit": "교시",
        "name": "로봇 SLAM 24교시 4일차: 같은 문제, 여러 풀이 (19~24교시)", "short": "SLAM 24교시 4일차",
        "note": "SLAM 24교시 3일차 교안에서 이어지는 19~24교시입니다. 2쪽의 시간표에 교시마다 이어지는 앞 교시와 직접 실행할 예제가 있습니다. 49쪽은 4일 동안 본 방식을 한 표로 견준 쪽이고, 54쪽은 4일 마무리입니다. PDF의 글자 층이 깨져 있어서 쪽 그림에서 글을 읽어 옮겼습니다. 수업 기록은 없습니다.",
        "sessions": [
            (19, "EKF-SLAM: 로봇과 기둥을 한 벡터에", 3, "11장 심화"),
            (20, "파티클 필터 실전: nav2 AMCL이 더하는 두 장치", 12, "11장 심화"),
            (21, "FastSLAM, 그리고 필터 대 그래프", 21, "11장 심화"),
            (22, "카메라 기초: 핀홀 투영, ORB와 RANSAC, 스케일", 30, "11장 심화"),
            (23, "ORB-SLAM의 구조", 38, "11장 심화"),
            (24, "단안 시각 주행거리(visual odometry), ATE와 RPE, 4일 정리", 46, "11장 심화"),
        ],
    },
    {
        "id": "team1", "course": "team", "file": "팀프로젝트 1일차 팀 차터와 저장소.pdf", "pages": 16,
        "name": "팀프로젝트 1일차: 팀 차터와 저장소", "short": "팀프로젝트 1일차",
        "parts": [
            ("오늘 할 일과 이유", 5, "오늘 할 일과 이유"),
            ("8개 스테이지와 스테이지별 질문", 6, "8개 스테이지"),
            ("실무의 관문(Gate)", 8, "실무의 관문"),
            ("실무 직무와 팀 역할", 9, "실무 직무와 팀 역할"),
            ("현장 사례: 실제 로봇도 스테이지를 밟는다", 10, "현장 사례"),
            ("팀 차터 예시문 (로봇 A, B, C)", 11, "팀 차터 예시문"),
            ("산출물 목록(register.md) 예시안", 14, "산출물 목록"),
            ("저장소와 환경: 끝난 모습", 15, "저장소와 환경"),
            ("정리", 16, "정리"),
        ],
    },
    {
        "id": "team2", "course": "team", "file": "팀프로젝트 2일차 문제 정의.pdf", "pages": 13,
        "name": "팀프로젝트 2일차: 문제 정의", "short": "팀프로젝트 2일차",
        "parts": [
            ("오늘 할 일과 이유", 4, "오늘 할 일과 이유"),
            ("문제 제안서에서 문제 정의서로", 5, "문제 제안서에서"),
            ("현재 작업 흐름(As-Is) 그리기", 6, "현재 작업 흐름"),
            ("불편을 숫자로", 7, "불편을 숫자로"),
            ("로봇이어야 하는 이유 검사", 8, "로봇이어야 하는 이유"),
            ("문제 정의서 예시문 (로봇 A, B, C)", 9, "문제 정의서 예시문"),
            ("현장 사례: 문제를 정확히 적은 로봇", 12, "현장 사례"),
            ("정리", 13, "정리"),
        ],
    },
    {
        "id": "team3", "course": "team", "file": "팀프로젝트 3일차 요구사항 명세.pdf", "pages": 16,
        "name": "팀프로젝트 3일차: 요구사항 명세", "short": "팀프로젝트 3일차",
        "parts": [
            ("오늘 할 일과 이유", 4, "오늘 할 일과 이유"),
            ("요구사항 계층", 5, "요구사항 계층"),
            ("요구사항 명세 작성 예", 6, "요구사항 명세 작성 예"),
            ("요구사항 숫자의 근거", 7, "요구사항 숫자의 근거"),
            ("우선순위와 범위 밖", 8, "우선순위와 범위 밖"),
            ("요구사항 명세 예시문 (로봇 A, B, C)", 9, "요구사항 명세 예시문"),
            ("판정 함수를 에이전트에게 맡기기", 12, "판정 함수를 에이전트에게"),
            ("판정 함수 예제 (로봇 B, C)", 13, "판정 함수 예제"),
            ("요구사항 추적표", 15, "요구사항 추적표"),
            ("정리", 16, "정리"),
        ],
    },
    {
        "id": "team4", "course": "team", "file": "팀프로젝트 4일차 장면과 시스템 구조.pdf", "pages": 19,
        "name": "팀프로젝트 4일차: 장면과 시스템 구조", "short": "팀프로젝트 4일차",
        "parts": [
            ("오늘 할 일과 이유", 4, "오늘 할 일과 이유"),
            ("모듈과 고리", 5, "모듈과 고리"),
            ("인터페이스 표(ICD 축약판)", 6, "인터페이스 표"),
            ("안전 개념", 7, "안전 개념"),
            ("구조와 안전 예시문 (로봇 A, B, C)", 8, "구조와 안전 예시문"),
            ("장면 구성표(BOM 대신)", 11, "장면 구성표"),
            ("장면 구성표 예시문 (로봇 A, B, C)", 12, "장면 구성표 예시문"),
            ("장면을 에이전트에게 맡기기", 15, "장면을 에이전트에게"),
            ("장면 v0 결과물 예시 (로봇 A, B, C)", 16, "장면 v0 결과물 예시"),
            ("정리", 19, "정리"),
        ],
    },
    # Team-project days 5 and 6 (cover: "팀프로젝트 2주차"), added on 2026-11-30. Both files were saved on 11/30.
    {
        "id": "team5", "course": "team", "file": "팀프로젝트 5일차 기능 분해와 개념 설계.pdf", "pages": 23,
        "name": "팀프로젝트 5일차: 기능 분해와 개념 설계", "short": "팀프로젝트 5일차",
        "parts": [
            ("팀프로젝트 진행 스테이지", 2, "팀프로젝트 진행 스테이지"),
            ("이번 주 안내", 3, "이번 주 안내"),
            ("실무 순서와 우리 프로젝트", 4, "실무 순서와 우리 프로젝트"),
            ("이번 프로젝트에서 배우는 것", 5, "이번 프로젝트에서 배우는 것"),
            ("설계 단계 안의 순서", 6, "설계 단계 안의 순서"),
            ("설계에서 누가 무엇을 하나", 7, "설계에서 누가 무엇을 하나"),
            ("1주차 돌아보기", 8, "1주차 돌아보기"),
            ("오늘 할 일과 이유", 10, "오늘 할 일과 이유"),
            ("직접 쓸 것과 에이전트 도움", 11, "직접 쓸 것과 에이전트 도움"),
            ("기능 분해", 12, "기능 분해"),
            ("기능 분해 예시문 (로봇 A, B, C)", 13, "기능 분해 예시문"),
            ("개념 설계", 16, "개념 설계"),
            ("개념 설계 예시문 (로봇 A, B, C)", 17, "개념 설계 예시문"),
            ("전공자는 이렇게 고른다: 가중치 평가표", 20, "전공자는 이렇게 고른다"),
            ("에이전트에게 맡기는 법", 21, "에이전트에게 맡기는 법"),
            ("개발 환경 명세 (세 팀 공통)", 22, "개발 환경 명세"),
            ("정리", 23, "정리"),
        ],
    },
    {
        "id": "team6", "course": "team", "file": "팀프로젝트 6일차 기구설계.pdf", "pages": 17,
        "name": "팀프로젝트 6일차: 기구 설계", "short": "팀프로젝트 6일차",
        "note": "11/30에 저장된 교안입니다. 이 교안을 쓴 수업 기록은 아직 없습니다.",
        "parts": [
            ("팀프로젝트 진행 스테이지", 2, "팀프로젝트 진행 스테이지"),
            ("오늘 할 일과 이유", 4, "오늘 할 일과 이유"),
            ("직접 할 것과 에이전트에게 맡길 것", 5, "직접 할 것과 에이전트에게 맡길 것"),
            ("기구 설계에서 정하는 것", 6, "기구 설계에서 정하는 것"),
            ("기구 설계 진행 순서", 7, "기구 설계 진행 순서"),
            ("기구 설계서 예시문과 닿는지 확인 그림 (로봇 A, B, C)", 8, "기구 설계서 예시문"),
            ("집기 PoC 결과 (로봇 C)", 14, "집기 PoC 결과"),
            ("전공자는 이렇게 정한다", 15, "전공자는 이렇게 정한다"),
            ("에이전트에게 맡기는 법", 16, "에이전트에게 맡기는 법"),
            ("정리", 17, "정리"),
        ],
    },
    # Team-project days 7, 8 and 9 (covers: "팀프로젝트 2주차" on days 7 and 8, "팀프로젝트 3주차" on day 9), added on
    # 2026-12-02. The three files carry the time 2026-12-01 09:36 and were untracked in the course repository on that
    # day; the learner reported them on 2026-12-02 at 15:39. No slot of DAYS names them, because nobody gave a class
    # day: the learner wrote on 2026-12-02 that the instructor said the team project need not be done day by day on
    # the dates. So they carry no class date (check_deck_dates() wants exactly that), as team6 does.
    # Since site:joinC (2026-12-02) they are in DECK_SECTIONS: the team page has its sections day7 to day9.
    {
        "id": "team7", "course": "team", "file": "팀프로젝트 7일차 구동·센서·BOM.pdf", "pages": 25,
        "name": "팀프로젝트 7일차: 구동·센서·BOM", "short": "팀프로젝트 7일차",
        "note": TEAM789_NOTE,
        "parts": [
            ("팀프로젝트 진행 스테이지", 2, "팀프로젝트 진행 스테이지"),
            ("오늘 할 일과 이유", 4, "오늘 할 일과 이유"),
            ("직접 할 것, 맡길 것, 하지 않을 것", 5, "직접 할 것, 맡길 것, 하지 않을 것"),
            ("구동 설계에서 정하는 것", 6, "구동 설계에서 정하는 것"),
            ("관절마다 필요한 토크 (로봇 A)", 7, "관절마다 필요한 토크"),
            ("구동·전기 설계서 예시문 (로봇 A)", 8, "구동·전기 설계서 예시문"),
            ("전기 설계: 전원, 전력 예산, 연결", 9, "전기 설계"),
            ("구동·전기 설계서와 확인서 예시문 (로봇 B, C)", 10, "구동·전기 설계서 예시문"),
            ("센서 설계에서 정하는 것", 12, "센서 설계에서 정하는 것"),
            ("센서 설계서 예시문과 센서 확인 그림 (로봇 A, B, C)", 13, "센서 설계서 예시문"),
            ("BOM: 부품 목록", 19, "BOM: 부품 목록"),
            ("BOM 예시문 (로봇 A, B, C)", 20, "BOM 예시문"),
            ("전공자는 이렇게 정한다", 23, "전공자는 이렇게 정한다"),
            ("에이전트에게 맡기는 법", 24, "에이전트에게 맡기는 법"),
            ("정리", 25, "정리"),
        ],
    },
    {
        "id": "team8", "course": "team", "file": "팀프로젝트 8일차 동작 설계와 위험성 평가.pdf", "pages": 19,
        "name": "팀프로젝트 8일차: 동작 설계와 위험성 평가", "short": "팀프로젝트 8일차",
        "note": TEAM789_NOTE,
        "parts": [
            ("팀프로젝트 진행 스테이지", 2, "팀프로젝트 진행 스테이지"),
            ("오늘 할 일과 이유", 4, "오늘 할 일과 이유"),
            ("직접 할 것과 에이전트에게 맡길 것", 5, "직접 할 것과 에이전트에게 맡길 것"),
            ("상태 기계: 상태, 조건, 전이", 6, "상태 기계: 상태, 조건, 전이"),
            ("상태 기계 그림과 동작 설계서 예시문 (로봇 A, B, C)", 7, "상태 기계 그림"),
            ("위험성 평가", 13, "위험성 평가"),
            ("위험성 평가서 예시문 (로봇 A, B, C)", 14, "위험성 평가서 예시문"),
            ("전공자는 이렇게 한다", 17, "전공자는 이렇게 한다"),
            ("에이전트에게 맡기는 법", 18, "에이전트에게 맡기는 법"),
            ("정리", 19, "정리"),
        ],
    },
    {
        "id": "team9", "course": "team", "file": "팀프로젝트 9일차 구조 설계와 개발 기준.pdf", "pages": 23,
        "name": "팀프로젝트 9일차: 구조 설계와 개발 기준", "short": "팀프로젝트 9일차",
        "note": TEAM789_NOTE,
        "parts": [
            ("팀프로젝트 진행 스테이지", 2, "팀프로젝트 진행 스테이지"),
            ("이번 주 안내", 3, "이번 주 안내"),
            ("2주차 돌아보기: 설계가 이어진 길", 4, "2주차 돌아보기"),
            ("오늘 할 일과 이유", 6, "오늘 할 일과 이유"),
            ("직접 할 것과 에이전트에게 맡길 것", 7, "직접 할 것과 에이전트에게 맡길 것"),
            ("시스템 구조에서 소프트웨어 구조로", 8, "시스템 구조에서 소프트웨어 구조로"),
            ("소프트웨어 구조에서 정하는 것", 9, "소프트웨어 구조에서 정하는 것"),
            ("소프트웨어 구조서 예시문 (로봇 A, B, C)", 10, "소프트웨어 구조서 예시문"),
            ("시험 목록: 수준별로 모으기", 13, "시험 목록: 수준별로 모으기"),
            ("시험 목록 v2 예시문 (로봇 A, B, C)", 14, "시험 목록 v2 예시문"),
            ("상세 WBS와 개발 기준", 17, "상세 WBS와 개발 기준"),
            ("상세 WBS와 개발 기준 예시문 (로봇 A, B, C)", 18, "상세 WBS와 개발 기준 예시문"),
            ("전공자는 이렇게 한다", 21, "전공자는 이렇게 한다"),
            ("에이전트에게 맡기는 법", 22, "에이전트에게 맡기는 법"),
            ("정리", 23, "정리"),
        ],
    },
    # Team-project day 10 ("팀프로젝트 10일차 모듈 구현.pdf", saved between 2026-12-16 and 2026-12-22; the learner's
    # commit ac01e7b of 2026-12-17 says "project-day10"). Text-only by the rule of 2026-12-08.
    {
        "id": "team10", "course": "team", "file": "팀프로젝트 10일차 모듈 구현.pdf", "pages": 34,
        "text_only": True, "saved": "2026-12-17",
        "name": "팀프로젝트 10일차: 모듈 구현", "short": "팀프로젝트 10일차",
        "note": "팀프로젝트 3주차입니다. 스테이지 04 Development를 시작합니다. 구조 대응표로 저장소를 만들고, 테스트와 코드 명세를 먼저 쓴 뒤, 함수 내용은 에이전트에게 맡기고, 명세로 코드를 점검합니다.",
        "parts": [
            ("오늘 할 일과 이유", 4, "10일차"),
            ("V모델: 설계 단계마다 짝이 되는 시험", 6, "10일차"),
            ("감지, 판단, 행동으로 나누기", 7, "10일차"),
            ("우리 저장소 표준 구조", 8, "10일차"),
            ("구조 대응표 만들기와 예시문 (로봇 A, B, C)", 11, "10일차"),
            ("저장소를 만드는 순서", 15, "10일차"),
            ("테스트 먼저, 명세 먼저, 그다음 코드", 17, "10일차"),
            ("코드 명세 예시문 (로봇 A, B, C)", 19, "10일차"),
            ("요청문 양식과 모듈 예제", 23, "10일차"),
            ("받은 코드 검토하기", 27, "10일차"),
            ("코드 지도와 저장소 읽는 순서", 28, "10일차"),
            ("개발 기록 예시문 (로봇 A, B, C)", 30, "10일차"),
            ("정리", 34, "10일차"),
        ],
    },
    # Source commit dates (6e544a5 and e7f6224) are not class dates. Keep these decks out of DAYS.
    {
        "id": "team11", "course": "team", "file": "팀프로젝트 11일차 통합과 데모.pdf", "pages": 15,
        "text_only": True, "saved": "2026-12-28",
        "name": "팀프로젝트 11일차: 통합과 데모", "short": "팀프로젝트 11일차",
        "note": "모듈을 하나씩 연결합니다. 로봇 B의 상태 전이 시각을 읽고 데모를 다시 돌리려면 무엇을 남길지 정합니다.",
        "parts": [
            ("오늘 할 일과 이유", 4, "11일차"),
            ("통합 순서와 모듈 사이의 약속", 6, "11일차"),
            ("로봇 B의 데모와 로그", 8, "11일차"),
            ("통합 기록 예시문", 9, "11일차"),
            ("데모를 남기는 법", 12, "11일차"),
            ("정리", 15, "11일차"),
        ],
    },
    {
        "id": "team12", "course": "team", "file": "팀프로젝트 12일차 30회 평가.pdf", "pages": 19,
        "text_only": True, "saved": "2026-12-29",
        "name": "팀프로젝트 12일차: 30회 평가", "short": "팀프로젝트 12일차",
        "note": "평가 조건을 먼저 정하고 30판을 비교합니다. 한 판에서 여러 요구사항을 어길 수 있으므로 판마다 결과를 모읍니다.",
        "parts": [
            ("오늘 할 일과 이유", 4, "12일차"),
            ("검증 조건", 6, "12일차"),
            ("로봇 B의 30회 평가", 7, "12일차"),
            ("로봇 A와 C의 평가 예시", 9, "12일차"),
            ("결함 기록과 예시문", 13, "12일차"),
            ("평가 스크립트 검토", 18, "12일차"),
            ("정리", 19, "12일차"),
        ],
    },
    {
        "id": "team13", "course": "team", "file": "팀프로젝트 13일차 결함 수정과 v1.0.pdf", "pages": 19,
        "text_only": True, "saved": "2026-12-29",
        "name": "팀프로젝트 13일차: 결함 수정과 v1.0", "short": "팀프로젝트 13일차",
        "note": "결함이 난 시드에서 수정을 확인합니다. 전체 테스트와 다른 시드의 결과를 비교하고 v1.0에 남은 문제를 적습니다.",
        "parts": [
            ("4주차 안내와 3주차 돌아보기", 3, "13일차"),
            ("오늘 할 일과 이유", 6, "13일차"),
            ("수정 뒤 세 가지 확인", 8, "13일차"),
            ("로봇 B의 수정 전후", 9, "13일차"),
            ("결함 수정 기록 예시문", 11, "13일차"),
            ("릴리스 노트와 알려진 문제", 14, "13일차"),
            ("정리", 19, "13일차"),
        ],
    },
    {
        "id": "team14", "course": "team", "file": "팀프로젝트 14일차 인수 시험과 파일럿 제안.pdf", "pages": 17,
        "text_only": True, "saved": "2026-12-29",
        "name": "팀프로젝트 14일차: 인수 시험과 파일럿 제안", "short": "팀프로젝트 14일차",
        "note": "사용자 역할을 맡아 결과가 쓸 만한지 확인합니다. 시뮬레이션에 오차를 넣고 실물에서 먼저 확인할 조건을 정합니다.",
        "parts": [
            ("오늘 할 일과 이유", 4, "14일차"),
            ("검증과 인수 시험", 6, "14일차"),
            ("인수 시험 기록 예시문", 8, "14일차"),
            ("시뮬레이션의 한계와 오차", 11, "14일차"),
            ("파일럿 제안 예시문", 13, "14일차"),
            ("정리", 17, "14일차"),
        ],
    },
    {
        "id": "team15", "course": "team", "file": "팀프로젝트 15일차 배포와 운영 문서.pdf", "pages": 17,
        "text_only": True, "saved": "2026-12-29",
        "name": "팀프로젝트 15일차: 배포와 운영 문서", "short": "팀프로젝트 15일차",
        "note": "다른 팀원이 설치 안내만 보고 새 환경에서 실행해 봅니다. 런북에 증상과 확인할 로그, 대응 순서를 적습니다.",
        "parts": [
            ("오늘 할 일과 이유", 4, "15일차"),
            ("넘겨줄 것과 설치 시험", 6, "15일차"),
            ("README 예시문", 8, "15일차"),
            ("런북과 증상별 대응", 11, "15일차"),
            ("배포와 문서 검토", 15, "15일차"),
            ("정리", 17, "15일차"),
        ],
    },
    {
        "id": "team16", "course": "team", "file": "팀프로젝트 16일차 운영과 최종 정리.pdf", "pages": 18,
        "text_only": True, "saved": "2026-12-29",
        "name": "팀프로젝트 16일차: 운영과 최종 정리", "short": "팀프로젝트 16일차",
        "note": "운영 기록을 기간과 센서 방향으로 나누어 실패가 몰린 때를 찾습니다. 산출물 목록을 점검하고 다음 판의 요구사항을 정합니다.",
        "parts": [
            ("오늘 할 일과 이유", 4, "16일차"),
            ("운영 지표와 로그 분석", 6, "16일차"),
            ("운영 리포트 예시문", 9, "16일차"),
            ("16일의 산출물과 돌아보기", 12, "16일차"),
            ("프로젝트 역량과 다음 판", 16, "16일차"),
            ("정리", 18, "16일차"),
        ],
    },
    {
        "id": "makeup", "course": "special", "file": "로봇 구성.pdf", "pages": 59,
        "name": "특별 단원: 로봇 구성", "short": "로봇 구성",
        "note": "11/23에 저장된 특별 단원입니다. 수업 정리에는 이 자료를 쓴 날이 적혀 있지 않습니다.",
        "parts": [
            ("이 단원의 지도", 2, "이 단원의 지도"),
            ("역사: 로봇의 시작부터 휴머노이드까지", 3, "역사"),
            ("업계: 숫자로 본 로봇 업계, 한국 로봇 업계", 7, "업계"),
            ("몸: 재료, 구동기, 모터, 감속기, 센서, 전원, 통신, 안전", 11, "몸"),
            ("소프트웨어: 층, ROS 2, 시뮬레이터와 학습 도구", 28, "소프트웨어"),
            ("사례 25대: SO-101부터 휴머노이드까지", 32, "사례"),
        ],
    },
    # The Python course (2026-09 to 2026-10), from the learner's exercise repository (root "exercise"), entered by stage
    # kit:text of the run site-1208b (2026-12-08) on the learner's request of that day ("midterm에 대비하여,
    # C:\opt\sesac\exercise도 self-study 항목으로 통합"). Text-only decks in the order of the course: the environment
    # setup of the first day, the chapters 3 to 9 (the numbers of the file names), and the Git guide of 2026-10-14
    # (the date on its cover). They have review sections, but no recorded dates or picture strips.
    # The kit measured on 2026-12-08 (SP/decks/STATE.md, "kit:text"): the three tools find the same characters (in the
    # same or another order) on all but 12 of the 695 pages, where pdftotext drops a hyphen at a line end (10 pages) or
    # Ghostscript writes emoji or an angle bracket otherwise (2 pages); py8a and py8b keep no Hangul at all (their
    # Korean is drawn as path outlines, not text: PDFium finds no Hangul character on their pages, and a picture of
    # four pages shows the Korean); 288 of the 695 pages hold fewer than 40 characters besides blanks (after the
    # redaction, which made page 2 of py8a short).
    {
        "id": "pyenv", "course": "python", "root": "exercise", "text_only": True, "file": "1차-개발환경세팅.pdf", "pages": 122,
        "name": "파이썬 기초 1차: 개발 환경 세팅(파이썬, Colab, VS Code, PyCharm, uv)", "short": "파이썬 개발 환경",
        "note": PY_NOTE + " 파이썬 설치, 구글 드라이브와 Colab, VS Code, PyCharm, 가상 환경과 uv를 다룹니다. 설치 화면의 캡처가 많아서 글이 짧은 쪽이 많습니다.",
    },
    {
        "id": "py3", "course": "python", "root": "exercise", "text_only": True, "file": "3.불변객체.pptx.pdf", "pages": 84,
        "name": "파이썬 기초 3: 자료형 I, 불변 객체(숫자, 문자열, 튜플)", "short": "파이썬 3 불변 객체",
        "note": PY_NOTE + " 파이썬의 특징과 기본 문법(변수, 식별자, 연산자), 숫자, 문자열, 튜플을 다룹니다. 교안에 적힌 연락처와 사람 이름은 옮기지 않았습니다.",
    },
    {
        "id": "py4", "course": "python", "root": "exercise", "text_only": True, "file": "4.가변객체.pptx.pdf", "pages": 59,
        "name": "파이썬 기초 4: 자료형 II, 가변 객체(리스트, 딕셔너리, 집합)", "short": "파이썬 4 가변 객체",
        "note": PY_NOTE + " 리스트, 딕셔너리, 집합과 가변 객체의 복사를 다룹니다. 교안에 적힌 연락처와 사람 이름은 옮기지 않았습니다.",
    },
    {
        "id": "py5", "course": "python", "root": "exercise", "text_only": True, "file": "5.제어문.pptx.pdf", "pages": 51,
        "name": "파이썬 기초 5: 제어문(조건문과 반복문)", "short": "파이썬 5 제어문",
        "note": PY_NOTE + " 순서도, if와 elif와 else, for와 while, break와 continue, 예외 처리, 리스트 컴프리헨션(list comprehension)을 다룹니다. 교안에 적힌 연락처와 사람 이름은 옮기지 않았습니다.",
    },
    {
        "id": "py6", "course": "python", "root": "exercise", "text_only": True, "file": "6.함수.pptx.pdf", "pages": 96,
        "name": "파이썬 기초 6: 함수", "short": "파이썬 6 함수",
        "note": PY_NOTE + " 함수 만들기와 인자, 중첩 함수와 클로저(closure), 전역 변수와 네임스페이스, 데코레이터, 재귀, 내장 함수, 제너레이터, 람다를 다룹니다. 교안에 적힌 연락처는 옮기지 않았습니다.",
    },
    {
        "id": "py7", "course": "python", "root": "exercise", "text_only": True, "file": "7.알고리즘.pptx.pdf", "pages": 105,
        "name": "파이썬 기초 7: 알고리즘(Big-O, BFS와 DFS, A*)", "short": "파이썬 7 알고리즘",
        "note": PY_NOTE + " 알고리즘과 문제 풀이, 시간 복잡도와 Big-O 표기, 정렬, 큐와 스택과 트리, BFS와 DFS, 최단 경로를 찾는 A* 알고리즘을 다룹니다. 교안에 적힌 연락처와 사람 이름은 옮기지 않았습니다.",
    },
    {
        "id": "py8a", "course": "python", "root": "exercise", "text_only": True, "file": "8.라이브러리1.pptx.pdf", "pages": 45,
        "name": "파이썬 기초 8: 라이브러리 1(표준 라이브러리, NumPy, Matplotlib)", "short": "파이썬 8 라이브러리 1",
        "note": PY_NOTE + " 라이브러리와 패키지와 모듈, 표준 라이브러리, 라이브러리 설치, NumPy와 Matplotlib을 다룹니다. 이 교안의 한글은 도형(선과 면)으로 그려져 있어서 PDF의 글자 층에 없습니다. 그래서 한글은 윤곽을 글꼴과 견주어 글자로 되돌렸습니다. 교안에 적힌 연락처는 옮기지 않았습니다.",
    },
    {
        "id": "py8b", "course": "python", "root": "exercise", "text_only": True, "file": "8.라이브러리2.pptx.pdf", "pages": 56,
        "name": "파이썬 기초 8: 라이브러리 2(Pandas, Pygame, 메일 보내기, 날씨 API)", "short": "파이썬 8 라이브러리 2",
        "note": PY_NOTE + " Pandas의 Series와 DataFrame, Pygame, SMTP로 메일 보내기, PyOWM으로 날씨 정보 받기를 다룹니다. 이 교안의 한글은 도형(선과 면)으로 그려져 있어서 PDF의 글자 층에 없습니다. 그래서 한글은 윤곽을 글꼴과 견주어 글자로 되돌렸습니다.",
    },
    {
        "id": "py9", "course": "python", "root": "exercise", "text_only": True, "file": "9.클래스.pptx.pdf", "pages": 47,
        "name": "파이썬 기초 9: 클래스", "short": "파이썬 9 클래스",
        "note": PY_NOTE + " 객체 지향 프로그래밍, 클래스와 인스턴스, 메서드의 종류, 클래스 변수, 상속, 추상 클래스를 다룹니다. 교안에 적힌 연락처는 옮기지 않았습니다.",
    },
    {
        "id": "git", "course": "python", "root": "exercise", "text_only": True, "file": "Git_사용법.pdf", "pages": 30,
        "name": "Git 사용법 가이드(저장소 만들기부터 브랜치와 협업까지)", "short": "Git 사용법",
        "note": "2026년 10월 14일 날짜가 적힌 Git 강의자료입니다. 학습자의 실습 저장소 docs 폴더에 있고, 이 색인에 수업 날짜는 없습니다. 새 저장소 만들기, 커밋, GitHub 원격 저장소, 브랜치와 병합, 충돌 해결, Pull Request를 실습과 퀴즈로 다룹니다. 쪽을 찍은 그림 대신 글과 코드와 그림으로 다시 그렸습니다. 글은 PDF의 글자 층에서 옮겼습니다. 작성자의 이름은 옮기지 않았습니다.",
    },
]

# The class summary, slot by slot. refs: {"deck", "sessions" (None: the whole deck), "start", "until"}.
# Every ref gives its deck the class day, a whole-deck ref too (check_deck_dates() stops the run otherwise).
DAYS = [
    ("2026-11-16", "월", [
        ("오전", "basics", "로봇 기초 1일차 1~2차시",
         "로봇의 감지·판단·행동, 자유도, 모터와 센서, 제어 주기.",
         [{"deck": "basics1", "sessions": [1, 2]}]),
        ("오후", "basics", "로봇 기초 1일차 3~5차시",
         "MuJoCo 시뮬레이션과 안전, 좌표계와 회전, 동차 변환(homogeneous transformation)으로 물체 위치 구하기. 4~5차시는 강의안을 고친다는 안내가 있었습니다.",
         [{"deck": "basics1", "sessions": [3, 4, 5]}]),
    ]),
    ("2026-11-17", "화", [
        ("오전", "basics", "로봇 기초 2일차 6~10차시 (오후까지)",
         "순기구학과 역기구학, 야코비안, 특이점(singularity), MuJoCo 입문, 모터와 센서를 단 팔로 상자 밀기.",
         [{"deck": "basics2", "sessions": [6, 7, 8, 9, 10]}]),
        ("오후", "basics", "2일차 마무리, 1일차 수정본 3~5차시 재수업",
         "2일차 교안을 마무리하고, 고친 1일차 교안으로 시뮬레이션과 안전, 좌표계와 회전, 쿼터니언·동차 변환·자이로 실습을 다시 했습니다.",
         [{"deck": "basics1", "sessions": [3, 4, 5]}]),
    ]),
    ("2026-11-18", "수", [
        ("오전", "basics", "로봇 기초 2일차 보강: MuJoCo",
         "관절 유형과 상태 변수(qpos, qvel), 형상 크기 설정, 감쇠와 액추에이터 설정.",
         [{"deck": "mujoco", "sessions": [13, 14, 15, 16, 17, 18]}]),
        ("오후", None, None, None, []),
    ]),
    ("2026-11-19", "목", [
        ("오전", "basics", "로봇 기초 3일차: ROS 2 기초",
         "노드, 토픽 발행과 구독, QoS, 서비스, 파라미터, 실행기와 액션. 마지막 launch 사용법은 남았습니다.",
         [{"deck": "ros2", "sessions": [19, 20, 21, 22]}]),
        ("오후", None, None, None, []),
    ]),
    ("2026-11-20", "금", [
        ("오전", "basics", "URDF와 시각화 25차시",
         "링크의 visual, collision, inertial과 예제 로봇 팔의 URDF 모델링. 이날 오전 기록에도 ROS 2 교안의 launch 부분이 남은 범위로 적혀 있습니다.",
         [{"deck": "urdf", "sessions": [25]}, {"deck": "ros2", "sessions": [23]}]),
        ("오후", "basics", "URDF와 시각화 26차시",
         "xacro로 반복 구조를 쓰고, robot_state_publisher로 관절 상태를 TF 트리로 바꾸는 방법.",
         [{"deck": "urdf", "sessions": [26]}]),
    ]),
    ("2026-11-23", "월", [
        ("오전", "basics", "URDF 28차시, 로봇 기초 6일차 하드웨어",
         "SO-101과 myCobot 비교, 로봇 팔의 손끝 궤적 실습. 이어서 하드웨어 교안 28쪽의 음수 표현(부호-크기와 2의 보수)까지 나갔습니다.",
         [{"deck": "urdf28", "sessions": [28]}, {"deck": "hw2", "sessions": [29, 30], "until": 28}]),
        ("오후", "team", "팀프로젝트 1일차",
         "팀 구성, 팀 차터, 산출물 목록, 저장소.",
         [{"deck": "team1", "sessions": None}]),
    ]),
    ("2026-11-24", "화", [
        ("오전", "basics", "로봇 기초 6일차: 하드웨어 (개선본)",
         "개선본 18쪽부터 24차시 정리까지. 바이트 순서와 음수 표현, UART와 Feetech 패킷, 가상 서보 버스와 눈금 보정, 제어 루프, 재시도, 센서 통신.",
         [{"deck": "hw", "sessions": [22, 23, 24], "start": 18}]),
        ("오후", "team", "팀프로젝트 2~3일차 설명과 실습",
         "사용자와 현재 작업 흐름을 바탕으로 문제를 정의하고, 요구사항과 성공 판정 기준을 작성했습니다.",
         [{"deck": "team2", "sessions": None}, {"deck": "team3", "sessions": None}]),
    ]),
    ("2026-11-25", "수", [
        ("오전", "basics estimation", "하드웨어 25차시 마무리, 추정과 제어 1일차 1~3차시",
         "SO-101과 가상 로봇 팔의 핵심. 이어서 센서 잡음과 치우침, 상보 필터, 1차원 칼만 필터와 행렬 칼만 필터.",
         [{"deck": "hw", "sessions": [25]}, {"deck": "est", "sessions": [1, 2, 3]}]),
        ("오후", "team", "팀프로젝트 2~3일차 실습 마무리",
         "문제 정의와 요구사항 명세를 발표하고 피드백을 받았습니다.",
         [{"deck": "team2", "sessions": None}, {"deck": "team3", "sessions": None}]),
    ]),
    ("2026-11-26", "목", [
        ("오전", "estimation", "로봇 추정과 제어 1일차 4~5차시",
         "확장 칼만 필터, UKF, 파티클 필터, 필터 진단과 얼음판 바퀴 로봇 사례.",
         [{"deck": "est", "sessions": [4, 5]}]),
        ("오후", "team", "팀프로젝트 4일차",
         "로봇 시스템을 모듈로 나누고 인터페이스, MuJoCo 장면, 안전 개념을 설계했습니다.",
         [{"deck": "team4", "sessions": None}]),
    ]),
    # 2026-11-30 is not in the class summary (it ends on 11/26). Its only source is the learner's message of
    # 2026-11-30: in the morning 추정과제어_비전_개정.pdf up to page 31 with the code up to
    # src/09-robot-vision/b16_aruco_distance.py, in the afternoon the start of team-project day 5.
    # The two halves of the morning statement do not meet in the revised deck: its page 31 is the quiz that closes
    # session 7 (the last example before it is b14_to_robot.py, pages 29 and 30), and b16_aruco_distance.py is the
    # example of page 39 (session 8, section 9.6). In the first edition (추정과제어_비전.pdf) page 31 is that b16
    # slide. The entry follows the page number as written (sessions 6 and 7, up to page 31) and the text says so.
    # There is no record for 2026-11-27, so that day has no entry (GAPS prints a line for it).
    ("2026-11-30", "월", [
        ("오전", "estimation", "로봇 추정과 제어 2일차 6~7차시",
         "카메라 모델과 보정, 깊이와 색으로 물체 위치 재기. 학습자는 교안을 개정판 31쪽까지, 코드를 b16_aruco_distance.py까지라고 적었습니다. 두 기록은 개정판에서 서로 맞지 않습니다. 개정판 31쪽은 7차시 확인 문제이고, b16_aruco_distance.py는 8차시 39쪽(9.6절)의 예제입니다. 첫 판에서는 31쪽이 이 예제의 쪽입니다.",
         [{"deck": "vision", "sessions": [6, 7], "until": 31}]),
        ("오후", "team", "팀프로젝트 5일차 시작",
         "기능 분해와 개념 설계 교안을 시작했습니다.",
         [{"deck": "team5", "sessions": None}]),
    ]),
    # 2026-12-01 is not in the class summary either. Its only source is the learner's message of that evening:
    # "오늘 추정과제어_2일차_20261201_보충 자료 추가.pdf 까지 진도 나갔음" (the deck vision2, saved that morning at
    # 09:53). Which sessions fell in the morning and which in the afternoon is not known, so the day has one slot
    # for the whole day ("이날") that names the deck as a whole, with no session and no page. Do not split it into
    # a morning and an afternoon slot until the learner says how the day went.
    ("2026-12-01", "화", [
        ("이날", "estimation", "로봇 추정과 제어 2일차 (보충 자료 추가판)",
         "학습자가 2026-12-01에 이 교안까지 진도가 나갔다고 적었습니다. 어느 차시를 오전에 하고 어느 차시를 오후에 했는지는 적지 않았습니다.",
         [{"deck": "vision2", "sessions": None}]),
    ]),
    # 2026-12-02 is not in the class summary either. Its source is the learner's message of that afternoon (14:20):
    # "추정과제어_SLAM_PID.pdf 페이지 36의 12차시 부록 B 용어 정리 까지 배움". Page 36 is the last page of session 12
    # (session 13 starts on page 37), so the class taught sessions 11 and 12 (pages 4 to 36) and did not reach
    # sessions 13, 14 and 15. The learner's commit 126f04c of 14:35 in the course repository says the same in its
    # title ("페이지 36까지 진도 나감"). Until site:joinC (2026-12-02) this entry was the plan on page 2 of the deck
    # (sessions 11 to 13 in the morning, 14 and 15 in the afternoon), which was not what happened.
    # How the two sessions fell into the morning and the afternoon is not known, so the day has one slot ("이날"),
    # as 2026-12-01 has. Sessions 13 to 15 get a class day when the learner names one (SP/HANDOFF.md, section
    # "남은 일을 병렬로: robotics-next", has a line for it; it named none on 2026-12-02).
    ("2026-12-02", "수", [
        ("이날", "estimation", "로봇 추정과 제어 3일차 11~12차시",
         "SLAM 입문: 지도와 위치의 닭과 달걀 문제, 라이다 흉내와 오도메트리 지도, ICP 스캔 정합과 점유 격자 지도. 학습자가 2026-12-02에 교안 36쪽의 12차시 부록 B 용어 정리까지 배웠다고 적었습니다. 36쪽은 12차시의 마지막 쪽입니다. 13차시부터 15차시까지는 이날 배우지 않았습니다. 오전과 오후를 나눈 기록은 없습니다.",
         [{"deck": "slampid", "sessions": [11, 12], "until": 36}]),
    ]),
    # 2026-12-07 is not in the class summary either. Its source is the learner's message of 2026-12-08 (about 10:45):
    # "2026-12-07 / 오전 / - `C:\opt\sesac\robotics\docs\추정과제어-4일차_보완.pdf` 페이지 57 (18차시 정리)까지 배움".
    # Page 57 is the summary page that closes session 18 (session 19 starts on page 58), so the morning taught
    # sessions 16 to 18 (pages 6 to 57). The learner's commit 6f9f18a of 2026-12-07 14:38 in the course repository
    # says the same in its body ("추정과 제어 - 4일차 / - page 57(Potential Field, PRM, RRT, RRT*) 까지"). The learner
    # wrote nothing about the afternoon, so that slot is empty (the page prints "진도 기록이 없습니다."). Sessions 13
    # to 15 of day 3 (slampid, slampid2) still have no class day: the message does not name them.
    ("2026-12-07", "월", [
        ("오전", "estimation", "로봇 추정과 제어 4일차 16~18차시",
         "경로 계획(path planning): 반응형 규칙이 갇히는 곳과 구성 공간, 격자 경로 탐색(BFS, 다익스트라, A*), 퍼텐셜 필드와 거리장, 표본 기반 계획(PRM, RRT, RRT*). 학습자가 2026-12-08에 이날 오전 교안 57쪽의 18차시 정리까지 배웠다고 적었습니다. 57쪽은 18차시의 마지막 쪽입니다. 19차시와 20차시는 이날 오전에 배우지 않았습니다.",
         [{"deck": "path", "sessions": [16, 17, 18], "until": 57}]),
        ("오후", None, None, None, []),
    ]),
    # 2026-12-08 is not in the class summary either. Its source is item 2 of the learner's message of that day (between
    # about 12:20 and 13:20): "2. 오늘 오전 `C:\opt\sesac\robotics\docs\추정과제어 경로 설계 및 mujoco 보충.pdf` 페이지 83부터
    # 끝까지 진도 나감". That file is the deck path2 (entered by stage kit:text of the run site-1208b that day). Page 83
    # is the title page of session 19 and page 157 the last page (4일차에 배운 것), so the morning taught sessions 19
    # and 20 (pages 83 to 157). The learner wrote nothing about the afternoon, so that slot is empty.
    ("2026-12-08", "화", [
        ("오전", "estimation", "로봇 추정과 제어 4일차 19~20차시",
         "경로 다듬기(지름길과 3차 스플라인(cubic spline), 다시 검사), 사다리꼴 속도로 시간 매기기, 관절 공간의 길을 손끝 길로 바꿔 특이점 확인, 그리고 기둥 세 개 사이로 3관절 팔을 보내는 MuJoCo 실습(RRT, 지름길, 시간 매기기를 이어 실행하고 목표를 한 번에 보낸 팔과 비교). 학습자가 2026-12-08에 이날 오전 보충판 교안(157쪽)의 83쪽부터 끝까지 배웠다고 적었습니다. 83쪽은 19차시의 첫 쪽이고, 157쪽은 4일차를 마무리하는 쪽입니다.",
         [{"deck": "path2", "sessions": [19, 20], "start": 83, "until": 157}]),
        ("오후", None, None, None, []),
    ]),
    # 2026-12-09 is not in the class summary either. Its source is the learner's answer to the main session's question,
    # relayed by Hermes on 2026-12-10 at about 14:25: "어제 오전 C:\opt\sesac\robotics\docs\추정과제어 5챕터 보충(21~23차시).pdf
    # 를 처음부터 끝까지 배웠는데, C:\opt\sesac\robotics\docs\추정과제어 5일차 보충(24-25차시).pdf 가 개정증보판임" ("어제" is
    # 2026-12-09). That file is the deck navi2 (sessions 21 to 23, pages 1 to 105). The learner's earlier message of that
    # morning to Hermes put the end at page 98 of navi3, which is navi2's last page (stage dwa:kit compared the text).
    # The learner's commit 5a0a40f of 2026-12-09 10:43 in the course repository ("추정과제어 5챕터 - 보충(21~23차시)") added
    # navi and navi2 during that morning. Nothing is known about the afternoon, so that slot is empty, and nothing about
    # when navi (the first form) was taught or what the afternoon of 2026-12-08 covered (SP/decks/STATE.md, "dwa:kit").
    ("2026-12-09", "수", [
        ("오전", "estimation", "로봇 추정과 제어 5일차 21~23차시",
         "내비게이션(navigation): 차동 구동(differential drive)과 유니사이클 모델(unicycle model), 옆으로 못 가는 바퀴 로봇, 점으로 가기와 순수 추종(pure pursuit), 스탠리 방법, 비용 지도(costmap)와 비용을 따지는 A*, 동적 창(dynamic window) 방식(DWA, dynamic window approach). 학습자가 2026-12-10에 이날 오전 5일차 보충판 교안(105쪽)을 처음부터 끝까지 배웠다고 적었습니다. 이 교안에는 24차시와 25차시가 없습니다. 12/10에 저장된 개정증보판(148쪽)에서는 1~98쪽이 같은 내용입니다.",
         [{"deck": "navi2", "sessions": [21, 22, 23], "start": 1, "until": 105}]),
        ("오후", None, None, None, []),
    ]),
    # 2026-12-11: the learner's note of 2026-12-14 in the main conversation: "2026-12-11 Friday에
    # `C:\opt\sesac\robotics\src\SLAM12_수업자료` 보충 수업 들었음". It names the day and the class folder, and no deck,
    # period or page. The folder's README.txt (2026-12-09) is headed "SLAM 12교시 수업자료 (책 3권 11장 + 8장 일부)"; the
    # two decks "SLAM 12교시 1일차 (1~6교시).pdf" and "SLAM 12교시 2일차 (7~12교시).pdf" were saved in DOCS on 2026-12-11
    # at 10:11. Folder and decks are untracked in the course repository on 2026-12-15. A slot stands on a deck:
    # slam12a is here as a whole, because its title says 1일차. No period is marked, so every period of the deck shows
    # "기록 없음" in its table, and slam12b (2일차) is on no day. Entered by stage kit:slam12 of the run codex-1214
    # (2026-12-15); SP/decks/STATE.md, "kit:slam12", lists what the learner is asked (the periods taught that day, when
    # the second day was or will be, what 2026-12-10 covered).
    ("2026-12-11", "금", [
        ("이날", "estimation", "SLAM 보충 수업",
         "책 11장 SLAM을 8장의 일부와 함께 다시 배우는 보충 수업입니다. 교안은 「로봇 SLAM 12교시」 두 권(1일차 1~6교시, 2일차 7~12교시)입니다. 이날 몇 교시까지 나갔는지 기록이 없어서, 제목이 1일차인 교안을 이 날짜에 두었습니다. 열두 교시의 내용과 직접 실행 코드는 11장 자습 페이지의 보충 부분에 교시마다 정리했습니다.",
         [{"deck": "slam12a", "sessions": None}]),
    ]),
    # 2026-12-15 to 2026-12-22: the source of these days is the learner's commits in the course repository, and for
    # 12-21 and 12-22 also their messages (SP/HANDOFF.md, "수업 기록"):
    # - the message of 2026-12-15 at about 12:20: "오늘 2026-12-15 화요일 오전에 ... 학습과현장-1일차_추가 자료.pdf 를 배우는
    #   도중에 page 33, 34에 나오는 Friction Cone (마찰 원뿔) 내용 이해를 못 했다" (deck learn1b), and the commit 84266b6 of
    #   that day 10:26 "manipulation - 2026-12-15" (chapter 15). How far it went is not known. The next day's deck starts
    #   at session 4 ("261216_4차시이후"), so the day most likely covered sessions 1 to 3; the text says so as a guess.
    # - cf7741d of 2026-12-16 10:13 "누락 코드를 보충함" (the class code of chapters 15 to 24); the deck learn1c has the date
    #   in its file name.
    # - ac01e7b of 2026-12-17 12:12 "MPC/LQR - project-day10": chapter 16 and team-project day 10. A third edition of day
    #   2 has that date in its file name ("2일차_261217_1", 39 pages without a text layer).
    # - 65a3016 of 2026-12-21 15:07 "2026-12-21 - 오전 ... 학습과 현장 2일차 (6~10차시).pdf 페이지 45부터 시작 - 페이지 끝까지
    #   배움": page 45 is the title page of session 7 and page 165 the last page.
    # - c36a33f of 2026-12-22 15:12 "Reinforcement Learning: 2026-12-22 페이지 56까지 배웠음 - Q-Learning": page 56 is the
    #   summary page of session 12 in learn3b.
    # The learner was asked on 2026-12-22 which pages 12-15, 12-16 and 12-17 covered.
    ("2026-12-15", "화", [
        ("오전", "learning", "로봇 학습과 현장 1일차 시작: 매니퓰레이션",
         "책 15장 매니퓰레이션(manipulation)입니다. 학습자는 이날 오전 추가 자료판 교안을 배우다가 33~34쪽(2차시)의 마찰 원뿔(friction cone)에서 질문을 남겼습니다. 몇 쪽까지 나갔는지는 기록이 없습니다. 다음 날의 교안이 4차시부터 시작하므로 1~3차시(그리퍼, 마찰 원뿔, 잡는 자세)로 짐작합니다.",
         [{"deck": "learn1b", "sessions": None}]),
        ("오후", None, None, None, []),
    ]),
    ("2026-12-16", "수", [
        ("이날", "learning", "로봇 학습과 현장 1일차 4차시부터",
         "파일 이름에 이 날짜가 적힌 교안입니다. 4차시(경로, 접촉과 힘 센서, 부드럽게 내려놓기)와 5차시(집고 놓기를 상태 기계로)를 담고 있습니다. 어디까지 나갔는지는 기록이 없습니다. 이날 오전에 학습자가 3권 15~24장의 수업 코드를 강의 저장소에 넣었습니다.",
         [{"deck": "learn1c", "sessions": None}]),
    ]),
    ("2026-12-17", "목", [
        ("이날", "learning team", "로봇 학습과 현장 2일차 시작, 팀프로젝트 10일차",
         "책 16장의 LQR(linear quadratic regulator)과 MPC(model predictive control), 그리고 팀프로젝트 10일차(모듈 구현)입니다. 학습자가 이날 낮에 강의 저장소에 「MPC/LQR - project-day10」이라는 제목으로 커밋했습니다. 파일 이름에 이날의 날짜가 적힌 2일차 교안(39쪽)은 6차시만 담고 있고, 12/21 수업은 7차시부터 시작했습니다. 그래서 6차시로 짐작합니다. 몇 쪽까지 나갔는지는 기록이 없습니다.",
         [{"deck": "learn2c", "sessions": None}, {"deck": "team10", "sessions": None}]),
    ]),
    ("2026-12-21", "월", [
        ("오전", "learning", "로봇 학습과 현장 2일차 7~10차시",
         "MPC(model predictive control)가 매 주기 다시 계획하는 방법, 한계와 벽을 넣은 제어기 비교, 예측 구간과 계산 시간, 비선형 MPC, 무작위 사격과 MPPI, 그리고 진자 흔들어 올리기 실습입니다. 학습자가 이날 오전 긴 판 교안 45쪽부터 끝까지 배웠다고 적었습니다. 45쪽은 7차시의 첫 쪽입니다.",
         [{"deck": "learn2b", "sessions": [7, 8, 9, 10], "start": 45, "until": 165}]),
        ("오후", None, None, None, []),
    ]),
    ("2026-12-22", "화", [
        ("이날", "learning", "로봇 학습과 현장 3일차 11~12차시",
         "강화 학습(reinforcement learning)의 시작입니다. 에이전트와 환경, 정책(policy), 보상과 할인과 가치, 표로 배우는 Q-러닝, 정책 경사(policy gradient)와 기준선입니다. 학습자가 이날 교안 56쪽까지 배웠다고 적었습니다. 56쪽은 12차시의 마지막 쪽입니다. 시작한 쪽과 오전, 오후를 나눈 기록은 없습니다.",
         [{"deck": "learn3b", "sessions": [11, 12], "until": 56}]),
    ]),
    # 2026-12-23, the learner at about 11:00: "2026-12-23 `...\\학습과 현장 3일차_Simple_20261223.pdf` 페이지 58부터 배우기
    # 시작함", and at about 15:20: "오늘 오전 `...\\학습과 현장 3일차_Simple_20261223.pdf` 페이지 58부터 페이지 끝까지
    # 배웠음". The file came into the course repository at 16:24 (9c1ec82): the deck learn3c, 145 pages. Its page 58 is the
    # title page of session 13.
    ("2026-12-23", "수", [
        ("오전", "learning", "로봇 학습과 현장 3일차 13~15차시",
         "PPO(proximal policy optimization)의 가치망과 GAE와 클리핑, MuJoCo 장면을 직접 환경으로 만들고 보상과 관측과 행동을 설계하기, 씨앗(seed) 여러 개로 정직하게 비교하기, 학습한 정책을 저장하고 MPPI와 견주기, 그리고 부록의 수식 풀이입니다. 학습자가 이날 오전 날짜가 적힌 새 판 교안의 58쪽부터 끝까지 배웠다고 적었습니다. 58쪽은 13차시의 첫 쪽입니다.",
         [{"deck": "learn3c", "sessions": [13, 14, 15], "start": 58, "until": 145}]),
        ("오후", None, None, None, []),
    ]),
    # 2026-12-28: the learner confirmed pages 75 through the end of the 128-page Simple edition.
    # Neither the time of day nor the date of sessions 16 to 18 is known.
    ("2026-12-28", "월", [
        ("이날", "learning", "로봇 학습과 현장 4일차 19~20차시",
         "책 19장 로봇 파운데이션 모델(foundation model)입니다. 사진에서 말로 물체를 찾고 깊이로 위치를 재는 법, 지시를 집기와 놓기의 계획으로 바꾸고 실행하기 전에 검사하는 법, 그리고 VLA(vision-language-action) 모델입니다. 학습자가 「학습과 현장 4일차_Simple.pdf」(128쪽)의 75쪽부터 끝까지 나갔다고 적었습니다. 그 교안에서 19차시는 75쪽, 20차시는 99쪽에서 시작합니다. 122쪽은 정리이고 123~128쪽은 부록입니다. 16~18차시를 배운 날은 기록이 없습니다.",
         [{"deck": "learn4b", "sessions": [19, 20], "start": 75, "until": 128}]),
    ]),
]
# Days whose record is not the class summary: the page prints the note under the date and in its sources.
DAY_NOTES = {
    "2026-11-30": "수업 정리에 없는 날입니다. 학습자가 2026-11-30에 적은 진도를 옮겼습니다.",
    "2026-12-01": "수업 정리에 없는 날입니다. 학습자가 2026-12-01에 적은 진도를 옮겼습니다. 오전과 오후를 나눈 기록은 없습니다.",
    "2026-12-02": "수업 정리에 없는 날입니다. 학습자가 2026-12-02에 적은 진도를 옮겼습니다. 오전과 오후를 나눈 기록은 없습니다.",
    "2026-12-07": "수업 정리에 없는 날입니다. 학습자가 2026-12-08에 적은 이날 오전의 진도를 옮겼습니다. 오후의 기록은 없습니다.",
    "2026-12-08": "수업 정리에 없는 날입니다. 학습자가 2026-12-08에 적은 이날 오전의 진도를 옮겼습니다. 오후의 기록은 없습니다.",
    "2026-12-09": "수업 정리에 없는 날입니다. 학습자가 2026-12-10에 적은 이날 오전의 진도를 옮겼습니다. 오후의 기록은 없습니다.",
    "2026-12-11": "수업 정리에 없는 날입니다. 학습자가 2026-12-14에 적은 기록을 옮겼습니다.",
    "2026-12-15": "수업 정리에 없는 날입니다. 학습자가 이날 적은 말과 강의 저장소의 커밋 제목이 근거입니다. 오후의 기록은 없습니다.",
    "2026-12-16": "수업 정리에 없는 날입니다. 교안의 파일 이름에 적힌 날짜가 근거입니다.",
    "2026-12-17": "수업 정리에 없는 날입니다. 학습자가 이날 강의 저장소에 남긴 커밋의 제목이 근거입니다.",
    "2026-12-21": "수업 정리에 없는 날입니다. 학습자가 이날 적은 오전의 진도를 옮겼습니다. 오후의 기록은 없습니다.",
    "2026-12-22": "수업 정리에 없는 날입니다. 학습자가 이날 적은 진도를 옮겼습니다.",
    "2026-12-23": "수업 정리에 없는 날입니다. 학습자가 이날 적은 오전의 진도를 옮겼습니다. 오후의 기록은 없습니다.",
    "2026-12-28": "수업 정리에 없는 날입니다. 학습자가 적은 이날의 진도를 옮겼습니다. 오전과 오후를 나눈 기록은 없습니다. 같은 날 팀프로젝트 11일차 교안도 강의 저장소에 올라왔지만, 그 수업이 이날이었는지는 기록이 없습니다.",
}
# Lines between class days: (the class day the line goes in front of, text).
GAPS = [
    ("2026-11-23", "11/21 (토), 11/22 (일) 주말"),
    ("2026-11-30", "11/27 (금)은 진도 기록이 없습니다. 11/28 (토), 11/29 (일) 주말"),
    ("2026-12-07", "12/3 (목), 12/4 (금)은 진도 기록이 없습니다. 12/5 (토), 12/6 (일) 주말"),
    ("2026-12-11", "12/10 (목)은 진도 기록이 없습니다."),
    ("2026-12-15", "12/12 (토), 12/13 (일) 주말. 12/14 (월)은 진도 기록이 없습니다."),
    ("2026-12-21", "12/18 (금)은 진도 기록이 없습니다. 12/19 (토), 12/20 (일) 주말"),
    ("2026-12-28", "12/24 (목)은 진도 기록이 없습니다. 12/25 (금) 성탄절, 12/26 (토), 12/27 (일) 주말"),
]
WEEKEND = ("2026-11-21", "2026-11-22")  # kept in data.json under its old key; the page prints GAPS

# Book chapters (titles from the manuscript headings).
CHAPTERS = [
    (1, "로봇이란: 감지하고 판단하고 움직이는 기계", "01-what-is-a-robot",
     "11/16 오전·오후, 11/17 오후(3차시 재수업)", [("basics1", [1, 2, 3])], ["ch1"]),
    (2, "좌표계와 회전: 로봇은 세상을 어떻게 재나", "02-frames-rotations",
     "11/16 오후, 11/17 오후(재수업)", [("basics1", [4, 5])], ["ch2", "materials", "wiki"]),
    (3, "기구학: 관절을 돌리면 손끝은 어디로 갈까", "03-kinematics",
     "11/17", [("basics2", [6, 7, 8])], ["day2", "wiki", "materials"]),
    (4, "MuJoCo 입문: 컴퓨터 속 로봇 실험실", "04-mujoco-basics",
     "11/17(9~10차시), 11/18 보강(13~18차시)", [("basics2", [9, 10]), ("mujoco", [13, 14, 15, 16, 17, 18])], ["ch4"]),
    (5, "ROS 2 기초: 로봇 프로그램을 여러 조각으로", "05-ros2-basics",
     "11/19. 11/20 오전 기록에도 launch가 남은 범위로 적혀 있습니다.", [("ros2", [19, 20, 21, 22, 23])], ["ch5"]),
    (6, "URDF와 시각화: 로봇의 몸을 파일로 적기", "06-urdf",
     "11/20(25, 26차시), 11/23 오전(28차시). 24, 27차시는 기록이 없습니다.", [("urdf", [24, 25, 26, 27, 28]), ("urdf28", [28])], ["ch6"]),
    (7, "하드웨어: 서보·센서·직렬 통신·작은 컴퓨터", "07-hardware",
     "11/23 오전(11/23 판 28쪽까지), 11/24 오전, 11/25 오전(25차시)", [("hw", [21, 22, 23, 24, 25]), ("hw2", [29, 30, 31, 32, 33])], ["ch7"]),
    # Chapter 8 also has periods 5 and 6 of the SLAM supplement deck slam12a (stage kit:slam12 of the run codex-1214,
    # 2026-12-15): its timetable puts book sections 8.1, 8.3 and 8.5 to 8.7 there. No record says they were taught.
    (8, "센서와 칼만 필터: 흔들리는 숫자에서 진짜 값 찾기", "08-kalman",
     "11/25 오전(1~3차시), 11/26 오전(4~5차시). 12/11 SLAM 보충 수업의 1일차 교안은 5~6교시에 이 장의 8.1절, 8.3절, 8.5~8.7절을 SLAM에 필요한 만큼 다시 다룹니다. 그 교시를 배웠는지는 기록이 없습니다.", [("est", [1, 2, 3, 4, 5]), ("slam12a", [5, 6])], ["ch8"]),
    # Chapters 9 and 10: titles from the manuscript headings (manuscript-vol3/chapters/09-robot-vision.md and
    # 10-human-pose.md, read on 2026-11-30). The lab copy has neither chapter (build_chapters allows that).
    (9, "로봇 비전: 카메라로 세상을 재기", "09-robot-vision",
     "11/30 오전(6~7차시). 학습자가 적은 진도는 교안 31쪽까지, 코드 b16_aruco_distance.py까지입니다. 이 예제는 개정판 8차시 39쪽, 보충판 40쪽에 있습니다. 12/1에는 보충판 교안까지 나갔다고 학습자가 적었습니다. 차시별 기록은 없습니다.", [("vision2", [6, 7, 8]), ("vision", [6, 7, 8]), ("vision0", [6, 7, 8])], ["ch9"]),
    (10, "사람 자세와 동작 추정: 로봇이 사람을 읽는 법", "10-human-pose",
     "12/1에 보충판 교안까지 나갔다고 학습자가 적었습니다. 차시별 기록은 없습니다.", [("vision2", [9, 10]), ("vision", [9, 10]), ("vision0", [9, 10])], ["ch10", "depth"]),
    # Chapters 11 and 12: titles from the manuscript headings (G/web/vol3/11-slam.md and 12-pid.md, read on
    # 2026-12-02). The dates are the learner's record of 2026-12-02 (see DAYS), not the plan of the deck slampid.
    # Chapter 11 also has the two SLAM supplement decks of 2026-12-11 (stage kit:slam12 of the run codex-1214,
    # 2026-12-15): periods 1 to 4 of slam12a and 7 to 12 of slam12b follow this chapter. The learner's record names the
    # day and the class folder only (see DAYS).
    (11, "SLAM 입문: 지도를 그리며 내 위치 찾기", "11-slam",
     "12/2(11~12차시). 학습자가 교안 36쪽의 12차시 부록 B 용어 정리까지 배웠다고 적었습니다. 13차시는 수업 기록이 아직 없습니다. 12/11에는 SLAM 보충 수업이 있었습니다. 보충 교안 SLAM 12교시는 1~4교시와 7~12교시에 이 장을 다시 다룹니다. 어느 교시를 배웠는지는 기록이 없습니다. SLAM 24교시 3일차와 4일차 교안(13~24교시)은 이 장을 더 깊이 다룹니다. 이 두 교안의 수업 기록은 없습니다.", [("slampid", [11, 12, 13]), ("slampid2", [11, 12, 13]), ("slam12a", [1, 2, 3, 4]), ("slam12b", [7, 8, 9, 10, 11, 12]), ("slam3", [13, 14, 15, 16, 17, 18]), ("slam4", [19, 20, 21, 22, 23, 24])], ["ch11", "slamdeep"]),
    (12, "PID 제어: 목표를 따라가는 가장 오래된 지혜", "12-pid",
     "수업 기록이 아직 없습니다. 12/2 수업은 11장의 12차시(교안 36쪽)에서 끝났습니다. 교안의 시간표는 이 장을 3일차 오후(14~15차시)에 둡니다.", [("slampid", [14, 15]), ("slampid2", [14, 15])], ["ch12"]),
    # Chapter 13 (site:join of the run site-1208, 2026-12-08): title from the manuscript heading
    # (SP/guide/web/vol3/13-path-planning.md, "# Chapter 13. 경로 계획: 부딪히지 않는 길 찾기", cached 2026-11-17).
    # The dates are the learner's records of 2026-12-07 and 2026-12-08 (see DAYS; the 12/8 record and the deck path2
    # since stage kit:text of the run site-1208b). The study page ch13 (stage ch13:page of the run site-1208b, joined in
    # its site:join on 2026-12-08), and the lab copy has no chapter 13. The English code is en/13-path-planning since
    # 2026-12-15 (stage en:13 of the run codex-1214).
    (13, "경로 계획: 부딪히지 않는 길 찾기", "13-path-planning",
     "12/7 오전(16~18차시), 12/8 오전(19~20차시). 학습자가 적은 진도는 12/7에 4일차 교안 57쪽의 18차시 정리까지, 12/8에 보충판 교안의 83쪽부터 끝까지입니다.", [("path", [16, 17, 18, 19, 20]), ("path2", [16, 17, 18, 19, 20])], ["ch13"]),
    # Chapter 14 (stage dwa:kit of the run dwa, 2026-12-10): title from the manuscript heading
    # (C:/opt/sesac/python-book/manuscript-vol3/chapters/14-navigation.md and build-src/vol3/v3c14/template.md,
    # "# Chapter 14. 내비게이션: 바퀴 로봇을 목적지까지"). The date is the learner's record of 2026-12-09 (see DAYS). No lab
    # copy; the English code is en/14-navigation since 2026-12-15 (stage en:14 of the run codex-1214). Its study page is the explainer dwa (section 14.5, deck navi3 page 81), joined to the site in stage
    # site:join of the run dwa on 2026-12-10. The chapter page joined on 2026-12-24.
    (14, "내비게이션: 바퀴 로봇을 목적지까지", "14-navigation",
     "12/9 오전(21~23차시). 학습자가 적은 진도는 5일차 보충판 교안의 처음부터 끝까지입니다. 그 내용은 개정증보판의 1~98쪽입니다. 24~25차시는 수업 기록이 아직 없습니다.", [("navi2", [21, 22, 23]), ("navi3", [21, 22, 23, 24, 25]), ("navi", [21, 22, 23, 24, 25])], ["ch14", "dwa"]),
    # Chapters 15 to 24 (the main session of the cloud run, 2026-12-22): titles of 15 to 20 from the manuscript headings
    # (python-book manuscript-vol3/chapters/, 7d15f7a). The manuscript in the repository ends with "Chapter 21. 종합
    # 프로젝트: 책상 정리 로봇 팔", which the decks and the course folders count as chapter 23; it has no chapter on 21, 22
    # and 24 of the new numbering. Those titles are the decks' covers (CHAPTER_BOOK has the links). The lab copy of
    # 2026-11-25 has none of these chapters. The chapter pages 15 to 20 live in SP/roadmap. Chapter 15 has the explainer cone
    # (section 15.2) and its English code en/15-manipulation since 2026-12-23, and the page ch15 (SP/roadmap) since the same day.
    (15, "매니퓰레이션: 물건을 잡고 옮기기", "15-manipulation",
     "12/15, 12/16. 1일차 교안의 어디까지 나갔는지는 기록이 없습니다.", [("learn1b", [1, 2, 3, 4, 5]), ("learn1c", [4, 5]), ("learn1r", [1, 2, 3, 4, 5]), ("learn1", [1, 2, 3, 4, 5])], ["ch15", "cone"]),
    (16, "MPC 맛보기: 앞을 내다보며 움직이기", "16-mpc",
     "12/17(쪽 기록 없음), 12/21 오전(7~10차시). 학습자가 적은 진도는 12/21에 긴 판 교안의 45쪽부터 끝까지입니다.", [("learn2b", [6, 7, 8, 9, 10]), ("learn2c", [6]), ("learn2", [6, 7, 8, 9, 10])], ["ch16"]),
    (17, "강화 학습: 시행착오로 배우는 로봇", "17-reinforcement-learning",
     "12/22(11~12차시), 12/23 오전(13~15차시). 학습자가 적은 진도는 12/22에 Simple 판 교안의 56쪽까지, 12/23에 12월 23일 판의 58쪽부터 끝까지입니다.", [("learn3c", [11, 12, 13, 14, 15]), ("learn3b", [11, 12, 13, 14, 15]), ("learn3", [11, 12, 13, 14, 15])], ["ch17"]),
    (18, "모방 학습: 보고 따라 하는 로봇", "18-imitation-learning",
     "배운 날의 기록이 없습니다.", [("learn4b", [16, 17, 18]), ("learn4stage", [16, 17, 18]), ("learn4", [16, 17, 18])], ["ch18"]),
    (19, "로봇 파운데이션 모델과 언어 지시: \"빨간 상자를 파란 그릇에 넣어 줘\"", "19-foundation-models",
     "12/28(19~20차시). 학습자가 적은 진도는 「학습과 현장 4일차_Simple.pdf」(128쪽)의 75~128쪽입니다.", [("learn4b", [19, 20]), ("learn4stage", [19, 20]), ("learn4", [19, 20])], ["ch19"]),
    (20, "sim2real: 시뮬레이션에서 현실로", "20-sim2real",
     "수업 기록이 아직 없습니다.", [("learn5b", [21, 22, 23]), ("learn5stage", [21, 22, 23, 24, 25]), ("learn5", [21, 22, 23, 24, 25])], ["ch20"]),
    (21, "운용 설계: 임무를 끝까지 해내는 로봇", "21-mission-design",
     "수업 기록이 아직 없습니다.", [("field1", [1, 2, 3, 4, 5])], ["ch21"]),
    (22, "실시간 비전-제어 파이프라인: 카메라에서 바퀴까지", "22-camera-to-wheels",
     "수업 기록이 아직 없습니다.", [("field2", [6, 7, 8, 9, 10])], ["ch22"]),
    (23, "종합 프로젝트: 책상 정리 로봇 팔", "23-desk-tidy-robot",
     "수업 기록이 아직 없습니다.", [("field3", [11, 12, 13, 14, 15])], ["ch23"]),
    (24, "ROS 2 시스템으로 묶기: 팀에서 일하는 로봇", "24-ros2-system",
     "수업 기록이 아직 없습니다.", [("field4", [16, 17, 18, 19, 20])], ["ch24"]),
]
# Where the textbook repository keeps a chapter whose number has changed since: chapter -> (manuscript, code folder), or
# None where the repository has nothing on it. Every other chapter has the manuscript of its folder's name and v3cNN.
CHAPTER_BOOK = {21: None, 22: None, 23: ("21-desk-tidy-robot", "v3c21"), 24: None}
# Code folders of a chapter besides its own: chapter 11 has the class folder of the supplement of 2026-12-11 and its
# English version (stage en:slam12 of the run codex-1214). The class folder is not in every copy of the course
# repository, so only the English one is looked for.
CHAPTER_CODE = {11: {"src": ["SLAM12_수업자료"], "en": ["slam12"]}}
# Sections of a study page that a chapter's row names besides the pages themselves: (page key, section id).
CHAPTER_PARTS = {8: [("ch11", "slam12-5"), ("ch11", "slam12-6")], 11: [("ch11", "slam12")]}
# What the reader can move on a chapter page: chapter -> (page key, [(kind, [(section id, label), ...]), ...]), in the
# order of the page (chapter 13, stages ch13:fig, ch13:widgets and ch13:write of the run codex-1214). The labels of the
# exercises are their titles on the page; load_views() stops on an id or a title that the page does not have.
CHAPTER_VIEWS = {13: ("ch13", [
    ("3차원 그림", [
        ("fig-inflate", "장애물 부풀리기"), ("fig-cspace", "팔의 관절 공간"), ("fig-bfs", "BFS 물결"),
        ("fig-potcut", "퍼텐셜 단면"), ("fig-potential", "퍼텐셜 필드"), ("fig-armpot", "팔의 퍼텐셜"),
        ("fig-navfn", "거리장"), ("fig-sampling", "PRM, RRT, RRT*"), ("fig-smooth", "지름길과 스플라인"),
        ("fig-fkpath", "손끝 길과 특이점"), ("fig-cspace3", "3관절 팔의 관절 공간"), ("fig-arm3", "기둥 사이로 팔 뻗기"),
    ]),
    ("실습 화면", [
        ("w-rule", "규칙 세 줄로 ㄷ자 벽 지나기"), ("w-search", "세 방법이 칸을 꺼내는 순서"),
        ("w-forces", "끌기와 밀기가 비기는 자리"), ("w-trapezoid", "사다리꼴이냐 삼각형이냐"),
        ("w-timing", "꼭짓점마다 멈추면 얼마나 걸리나"),
    ]),
])}
CHAPTER_COURSE = {8: "estimation", 9: "estimation", 10: "estimation", 11: "estimation", 12: "estimation",
                  13: "estimation", 14: "estimation", **{n: "learning" for n in range(15, 21)}, **{n: "field" for n in range(21, 25)}}

# Self-study pages: key -> (source, key or field, short label)
STUDY_PAGES = {
    "ch1": ("site", "ch1", "1장 자습"),
    "ch2": ("site", "ch2", "2장 자습"),
    "day2": ("robotics", "day2", "3장 자습"),
    "ch4": ("robotics", "ch4", "4장 자습"),
    "ch5": ("robotics", "ch5", "5장 자습"),
    "ch6": ("robotics", "ch6", "6장 자습"),
    "ch7": ("robotics", "ch7", "7장 자습"),
    "ch8": ("robotics", "ch8", "8장 자습"),
    "ch9": ("robotics", "ch9", "9장 자습"),
    "ch10": ("robotics", "ch10", "10장 자습"),
    "depth": ("robotics", "depth", "깊이 모호성 그림 풀이"),
    "ch11": ("robotics", "ch11", "11장 자습"),
    "ch12": ("robotics", "ch12", "12장 자습"),
    "ch13": ("robotics", "ch13", "13장 자습"),
    # 2026-12-24: chapter 14 from two checked lessons of the Robotics Roadmap and a finder table of the class (SP/roadmap).
    "ch14": ("robotics", "ch14", "14장 자습"),
    # 2026-12-10 (site:join of the run dwa): the explainer of deck navi3 page 81 (section 14.5). It lives only in the
    # site; until R/published.json has an entry for it, load_pages() takes its address from SP/site/pages.json.
    "dwa": ("robotics", "dwa", "DWA 그림 풀이"),
    # 2026-12-23 (queue 4 of the run codex-1214): the explainer of deck learn1b pages 33 and 34 (section 15.2).
    "cone": ("robotics", "cone", "마찰 원뿔 그림 풀이"),
    # 2026-12-23: chapter 15 from three checked lessons of the Robotics Roadmap and a finder table of the class (SP/roadmap).
    "ch15": ("robotics", "ch15", "15장 자습"),
    "ch16": ("site", "ch16", "16장 자습"),
    "ch17": ("robotics", "ch17", "17장 자습"),
    "ch18": ("robotics", "ch18", "18장 자습"),
    "ch19": ("site", "ch19", "19장 자습"),
    "ch20": ("robotics", "ch20", "20장 자습"),
    **{f"ch{n}": ("site", f"ch{n}", f"{n}장 자습") for n in range(21, 25)},
    "slamdeep": ("site", "slamdeep", "SLAM 심화"),
    "parts": ("site", "parts", "로봇 구성"),
    "pyreview": ("site", "pyreview", "파이썬과 Git"),
    # 2026-12-22 (site:join of the run codex-1214): Codex's glossary of 40 terms, in the site's group 참고 자료 since
    # stage codex:merge. A page of the source "site" shows the summary of SP/site/pages.json where PAGE_NOTES has none.
    "glossary": ("site", "glossary", "용어집"),
    "wiki": ("robotics", "wiki", "위키"),
    "materials": ("robotics", "materials", "자료실"),
    # 2026-12-10 (stage dwa:kit of the run dwa; open item 11 of SP/hbkb/STATE.md): the HB Robotics Knowledge Base page,
    # in the site since version 43 (run hbkb). It lives only in the site, so load_pages() gives it the site's deep link.
    "hbkb": ("robotics", "hbkb", "HB 지식 베이스"),
    # 2026-12-29: pages on a subject of deep learning from checked lessons of the Robotics Roadmap (SP/roadmap).
    "nn": ("robotics", "nn", "딥러닝 기초"),
    "transformer": ("robotics", "transformer", "트랜스포머"),
    "generative": ("robotics", "generative", "생성 모델"),
    "linalg": ("robotics", "linalg", "노름과 랭크"),
    "detgrad": ("robotics", "detgrad", "행렬식과 그레이디언트"),
    "symbols": ("robotics", "symbols", "노름과 소프트맥스"),
    "rank": ("robotics", "rank", "노름과 랭크 본문"),
    "team": ("robotics", "team", "팀프로젝트 자습"),
    "guide": ("guide", "guide_url", "사다리"),
    "trainer": ("guide", "trainer_url", "꺼내는 순서"),
    # 2026-12-22 (site:join of the run codex-1214): the learner's 47 practice notebooks, which run in the browser.
    "notebooks": ("site", "notebooks", "실습 노트북 안내"),
    "notebooks1": ("site", "notebooks1", "노트북 9월 7~17일"),
    "notebooks2": ("site", "notebooks2", "노트북 9월 18일~10월 8일"),
    "notebooks3": ("site", "notebooks3", "노트북 10월 12일~11월 12일"),
    "notebooks4": ("site", "notebooks4", "노트북 자료형과 제어문"),
    "notebooks5": ("site", "notebooks5", "노트북 함수"),
    # 2026-12-08 (stage midterm:page of workflow midterm.js): the expanded solutions of the midterm practice set.
    "midterm": ("robotics", "midterm", "예상문제 풀이 안내"),
    "midterm1": ("robotics", "midterm1", "예상문제 Ⅰ"),
    "midterm2": ("robotics", "midterm2", "예상문제 Ⅱ"),
    "midterm3": ("robotics", "midterm3", "예상문제 Ⅲ"),
    "midterm4": ("robotics", "midterm4", "예상문제 Ⅳ 1~6장"),
    "midterm5": ("robotics", "midterm5", "예상문제 Ⅳ 7~12장"),
    # 2026-12-08 (stage ex:page of the run site-1208b): the learner's exercise repository mapped to the midterm.
    "exercise": ("robotics", "exercise", "실습 안내와 장별 지도"),
    "exercise1": ("robotics", "exercise1", "실습 1권 1~5장"),
    "exercise2": ("robotics", "exercise2", "실습 1권 6~9장"),
    "exercise3": ("robotics", "exercise3", "실습 1권 10~20장과 그 밖"),
}
PAGE_NOTES = {
    "day2": "3장 기구학 자습 세트입니다. 절은 책의 3.1~3.8을 따릅니다.",
    "ch4": "4장 자습 세트입니다. 절은 MuJoCo 보강 교안의 13~18차시를 따릅니다.",
    "ch5": "5장 자습 세트입니다. 절은 19~23차시를 따릅니다.",
    "ch6": "6장 자습 세트입니다.",
    "ch7": "7장 자습 세트입니다.",
    "ch8": "8장 자습 세트입니다. 절은 추정과 제어 1일차 보강판의 1~5차시를 따릅니다.",
    "ch9": "9장 자습 세트입니다. 절은 추정과 제어 2일차의 6~8차시를 따르고, 교안 쪽 번호는 보충판 기준입니다.",
    "ch10": "10장 자습 세트입니다. 절은 추정과 제어 2일차의 9~10차시를 따릅니다.",
    "depth": "10장 10.6절의 수업 예제 b11_depth_ambiguity.py를 움직이는 그림으로 푸는 페이지입니다. 픽셀 하나는 광선 하나이고, 뼈 길이는 공이며, 둘이 만나는 점이 팔꿈치 후보입니다.",
    "ch11": "11장 자습 세트입니다. 절은 추정과 제어 3일차의 11~13차시를 따릅니다. 12/2 수업은 12차시까지 나갔습니다. 12/11 SLAM 보충 수업의 열두 교시도 한 부분으로 있습니다.",
    "ch12": "12장 자습 세트입니다. 절은 추정과 제어 3일차의 14~15차시를 따릅니다. 12/2 수업은 이 장에 닿지 않았습니다.",
    "ch13": "13장 자습 세트입니다. 절은 추정과 제어 4일차의 16~20차시를 따르고, 교안 쪽 번호는 보충판 기준입니다. 관절 공간과 퍼텐셜 필드 같은 그림 열두 개는 3차원 보기를 옆에 두고, 손으로 움직이는 실습 화면이 다섯 개 있습니다.",
    "ch14": "14장 자습 페이지입니다. 1절은 추정과 제어 5일차의 21~25차시에서 배운 것을 찾아가는 표와 차시별 풀이이고, 뒤의 두 절은 경로를 따라가는 제어와 자율주행 stack을 다룹니다. 교안 쪽 번호는 개정증보판 기준입니다. 23차시의 동적 창은 그림 풀이 페이지가 따로 있습니다.",
    "dwa": "14장 14.5절, 추정과 제어 5일차 개정증보판 81쪽(23차시)의 동적 창(dynamic window) 그림을 수업 예제 동적창.py로 한 단계씩 움직여 보는 페이지입니다. 12/9 수업에 쓴 보충판 교안에서는 88쪽이 같은 그림입니다.",
    "cone": "15장 15.2절, 학습과 현장 1일차 추가 자료판 33쪽과 34쪽(2차시)의 마찰 원뿔(friction cone) 그림을 하나씩 움직여 보는 페이지입니다. 수업 예제 b03, b04, b05를 돌린 값과 직접 집어 보는 시뮬레이션이 있습니다.",
    "ch15": "15장 자습 페이지입니다. 1절은 학습과 현장 1일차의 1~5차시에서 배운 것을 찾아가는 표이고, 뒤의 세 절은 잡기 계획, 집고 놓기, 힘 제어와 임피던스 제어를 다룹니다. 2차시의 마찰 원뿔은 그림 풀이 페이지가 따로 있습니다.",
    "ch17": "17장 자습 페이지입니다. 1절은 학습과 현장 3일차 12월 23일 판의 11~15차시를 따르고, 뒤의 여섯 절은 강화 학습의 기초, 정책 경사, PPO, 정책 저장하기, 학습 라이브러리, off-policy 방법을 다룹니다.",
    "ch20": "20장 자습 페이지입니다. 1절은 학습과 현장 5일차의 21~25차시에서 배우는 것을 찾아가는 표와 차시별 풀이이고, 2절은 시뮬레이션에서 배운 걷기를 실제 로봇으로 옮기는 법, 3절은 배운 정책을 작은 실물 팔에서 돌리는 법과 그 전에 볼 안전 장치입니다.",
    "ch18": "18장 자습 페이지입니다. 1절은 학습과 현장 4일차의 16~18차시에서 배우는 것을 찾아가는 표와 차시별 풀이이고, 뒤의 여섯 절은 시연 모으기, 행동 복제, DAgger, ACT, 확산 정책, 시연을 입력으로 넣는 모방 학습을 다룹니다.",
    "wiki": "변환 행렬, DH 매개변수, 야코비안 행렬, 짐벌 락 등 위키백과 여덟 편의 한국어 번역입니다.",
    "materials": "동차 변환과 DH 자료, Modern Robotics에서 2일차와 같은 곳을 모은 자료실입니다.",
    "hbkb": "HB Robotics Knowledge Base를 자습서의 용어 기준과 참고 자료로 쓰는 페이지입니다. 이 지식 베이스(knowledge base)는 ROS 2로 로봇을 만드는 사람을 위한 짧은 영어 글 모음입니다. 용어 기준 표, 장별 읽기 지도, 모든 글의 한 줄 요약이 있습니다.",
    "linalg": "벡터에서 열공간과 랭크(rank), 노름(norm), 특잇값 분해(SVD)를 지나 로봇 팔의 특이 자세까지 가는 선형대수 페이지입니다. 수학 기초 세 편 가운데 셋째 편을 그림으로 옮겼습니다. 본문은 「랭크는 차원을 세고 노름은 크기를 잰다」 페이지에 있습니다.",
    "detgrad": "행렬식, 편미분, 그레이디언트, 연쇄 법칙을 야코비 행렬(Jacobian) 하나로 잇는 보고서입니다. 수학 기초 세 편의 첫째 편입니다.",
    "symbols": "노름(norm) 기호와 그리스 문자를 읽는 법, 소프트맥스(softmax)와 시그모이드(sigmoid)를 다루는 보고서입니다. 수학 기초 세 편의 둘째 편입니다.",
    "rank": "열공간, 랭크(rank), 영공간, 노름(norm)을 특잇값 분해(SVD)로 잇고 LoRA와 로봇 팔의 특이 자세까지 가는 보고서 본문입니다. 수학 기초 세 편의 셋째 편입니다.",
    # 2026-12-02 (site:joinC): the team page has the notes of days 1 to 9; the project drafts stop at day 6. The
    # instructor's remark is the learner's message of 2026-12-02 15:39.
    "team": "팀프로젝트 1일차부터 16일차까지 교안과 제출 목록을 연결했습니다. robo-cleaner 초안은 6일차까지입니다. 10일차부터는 모듈 시험, 통합, 평가, 인수, 배포와 운영을 교안 예제로 연습합니다.",
    "guide": "파이썬 문제 풀이 사다리입니다. 따로 있는 페이지라 새 탭에서 열리고, 학습자만 열 수 있습니다. 「로봇까지」 탭에 3권 목차와 강의 코드 지도가 있습니다.",
    "trainer": "파이썬 코드의 꺼내는 순서를 연습하는 페이지입니다.",
    "midterm": "중간고사 예상문제 300문항의 「정답과 풀이」를 보충하고 증보한 페이지의 안내와 정답표입니다.",
    "midterm1": "예상문제 1~60번, 1권의 코드 실행 결과를 묻는 문항입니다.",
    "midterm2": "예상문제 61~120번, 1권의 파이썬 개념 문항입니다.",
    "midterm3": "예상문제 121~180번, 2권의 딥러닝 문항입니다.",
    "midterm4": "예상문제 181~240번, 3권 1~6장의 로봇 문항입니다.",
    "midterm5": "예상문제 241~300번, 3권 7~12장의 로봇 문항입니다.",
    "exercise": "실습 저장소의 스크립트, 테스트, 노트북, 실습 문제를 중간고사 예상문제와 장별로 이은 안내입니다.",
    "exercise1": "1권 1~5장의 예상문제, 교안 쪽, 학습자의 코드와 출력, 실습 문제입니다.",
    "exercise2": "1권 6~9장의 예상문제, 교안 쪽, 학습자의 코드와 출력, 실습 문제입니다.",
    "exercise3": "1권 10~20장의 예상문제와 학습자의 코드, 실습 문제입니다. 2권 4~5장, 3권 13장의 A*, 책 밖의 주제도 있습니다.",
}
PENDING = {"ch6": "6장 자습 세트는 만드는 중입니다.", "ch7": "7장 자습 세트는 만드는 중입니다."}

# Where each session is explained in a self-study page: (deck, session) -> (page key, section id)
STUDY_SECTIONS = {
    **{("basics1", n): ("ch1", f"s{n}") for n in range(1, 4)},
    **{("basics1", n): ("ch2", f"s{n}") for n in range(4, 6)},
    ("basics2", 6): ("day2", "s31"), ("basics2", 7): ("day2", "s34"), ("basics2", 8): ("day2", "s37"),
    ("basics2", 9): ("ch4", "s13"), ("basics2", 10): ("ch4", "s16"),
    **{("mujoco", n): ("ch4", f"s{n}") for n in range(13, 19)},
    **{("ros2", n): ("ch5", f"s{n}") for n in range(19, 24)},
    **{("urdf", n): ("ch6", f"s{n}") for n in range(24, 29)},
    ("urdf28", 28): ("ch6", "s28"),
    **{("hw", n): ("ch7", f"s{n}") for n in range(21, 26)},
    **{("hw2", n): ("ch7", f"s{n - 8}") for n in range(29, 34)},
    # Both first editions follow the same sessions. A link to a lesson does not imply attendance.
    **{(deck, n): ("ch8", f"s{n}") for deck in ("est", "est0") for n in range(1, 6)},
    **{(deck, n): ("ch9", f"s{n}") for deck in ("vision2", "vision", "vision0") for n in range(6, 9)},
    **{(deck, n): ("ch10", f"s{n}") for deck in ("vision2", "vision", "vision0") for n in range(9, 11)},
    # Chapters 11 and 12 (site:joinC, 2026-12-02). Sessions 13 to 15 have their study sections and strips although
    # the class had not reached them on 2026-12-02: the pages say so in each session's date line.
    **{("slampid", n): ("ch11", f"s{n}") for n in range(11, 14)},
    **{("slampid", n): ("ch12", f"s{n}") for n in range(14, 16)},
    # The revised day-3 deck (site:join of the run site-1208, 2026-12-08): its sessions get strips beside those of
    # slampid, as vision2 beside vision. The day-4 deck path has no study page (chapter 13), so no strips.
    **{("slampid2", n): ("ch11", f"s{n}") for n in range(11, 14)},
    **{("slampid2", n): ("ch12", f"s{n}") for n in range(14, 16)},
    # Chapter 13 (site:join of the run site-1208b, 2026-12-08): both day-4 decks lead to the sessions of ch13. The
    # picture deck path gets a strip under each session heading; the text-only deck path2 gets none (decks_site.py),
    # and ch13 links its pages itself.
    **{(deck, n): ("ch13", f"s{n}") for deck in ("path2", "path") for n in range(16, 21)},
    # Chapter 14 (site:join of the run dwa, 2026-12-10): session 23 (costmaps and the dynamic window approach, book
    # 14.4 to 14.5) of all three day-5 decks leads to the explainer dwa. Its anchor is None: the link goes to the page
    # itself and carries the page's title (study_link). The text-only decks get no strips.
    **{(deck, 23): ("dwa", None) for deck in ("navi2", "navi3", "navi")},
    # The other sessions lead to the parts of the page ch14 (2026-12-24), which has one part per session.
    **{(deck, n): ("ch14", f"ch14-sessions-{n}") for deck in ("navi3", "navi") for n in (21, 22, 24, 25)},
    **{("navi2", n): ("ch14", f"ch14-sessions-{n}") for n in (21, 22)},
    # Chapter 15 (2026-12-23): session 2 (the friction cone, book 15.2) of the day-1 decks leads to the explainer cone, the other
    # sessions to the finder table of the page ch15, which has one row per topic of every session.
    **{(deck, 2): ("cone", None) for deck in ("learn1b", "learn1r", "learn1")},
    **{(deck, n): ("ch15", "ch15-sessions-map") for deck in ("learn1b", "learn1r", "learn1") for n in (1, 3, 4, 5)},
    **{("learn1c", n): ("ch15", "ch15-sessions-map") for n in (4, 5)},
    # Chapter 16: the short supplement learn2c covers only the first session.
    **{(deck, n): ("ch16", f"ch16-sessions-{n}") for deck in ("learn2b", "learn2") for n in range(6, 11)},
    ("learn2c", 6): ("ch16", "ch16-sessions-6"),
    # Chapter 17 (2026-12-23): sessions 11 to 15 of all three day-3 decks lead to their parts of the page ch17, which follow the
    # edition of 12/23 (learn3c); the other two editions have the same sessions.
    **{(deck, n): ("ch17", f"ch17-sessions-{n}") for deck in ("learn3c", "learn3b", "learn3") for n in range(11, 16)},
    # All day-4 editions split after session 18. The day-5 first-day edition stops at 23.
    **{(deck, n): ("ch18", f"ch18-sessions-{n}") for deck in ("learn4b", "learn4stage", "learn4") for n in (16, 17, 18)},
    **{(deck, n): ("ch19", f"ch19-sessions-{n}") for deck in ("learn4b", "learn4stage", "learn4") for n in (19, 20)},
    **{(deck, n): ("ch20", f"ch20-sessions-{n}") for deck in ("learn5stage", "learn5") for n in range(21, 26)},
    **{("learn5b", n): ("ch20", f"ch20-sessions-{n}") for n in (21, 22, 23)},
    # The SLAM supplement decks of 2026-12-11: each period leads to its own part of the chapter 11 page (stage
    # ch11:slam12 of the run codex-1214; periods 5 and 6 too, whose book sections are in chapter 8). The parts are h3
    # headings, whose labels load_pages() makes from the headings (part_label). Text-only decks get no strips.
    **{("slam12a", n): ("ch11", f"slam12-{n}") for n in range(1, 7)},
    **{("slam12b", n): ("ch11", f"slam12-{n}") for n in range(7, 13)},
    **{(d["id"], n): ("slamdeep", f"s{n}") for d in DECKS if d["id"] in {"slam3", "slam4"}
       for n, *_ in d["sessions"]},
    **{(f"field{day}", n): (f"ch{20 + day}", f"s{n}") for day in range(1, 5)
       for n in range(5 * day - 4, 5 * day + 1)},
}

# A deck used as a whole (no sessions) can name the study section that follows it: deck -> (page key, section id).
# The deck's entry in data.json then carries "study" (as a session does), the slide viewer links to that section,
# and the section gets one strip of all the deck's slides (SP/decks/decks_site.py).
# A text-only deck with periods of its own can name one too: the part of a page that goes through the whole deck (the
# two SLAM supplement decks, 2026-12-22). It gets no strip, and a day that used it as a whole links the part and,
# after it, the periods.
DECK_SECTIONS = {
    **{f"team{n}": ("team", f"day{n}") for n in range(1, 17)},
    **{deck: ("ch11", "slam12") for deck in ("slam12a", "slam12b")},
    "makeup": ("parts", "s1"),
    **{deck: ("pyreview", f"s{n}") for n, deck in enumerate(
        ("pyenv", "py3", "py4", "py5", "py6", "py7", "py8a", "py8b", "py9", "git"), 1)},
}

# Sessions taught from another version of the same deck: (deck, session) -> (deck, session) with the same content.
SAME_CONTENT = {
    ("urdf", 28): ("urdf28", 28),
    **{("hw2", n): ("hw", n - 8) for n in range(29, 34)},
    **{("hw", n): ("hw2", n + 8) for n in range(21, 26)},
    **{("est0", n): ("est", n) for n in range(1, 6)},
    **{("vision0", n): ("vision", n) for n in range(6, 11)},
    **{("vision2", n): ("vision", n) for n in range(6, 11)},
    # Sessions 11 and 12 of the revised day-3 deck keep the content of slampid (pages 1 to 45 are its pages with
    # edits); sessions 13 to 15 gained pages, so they are not mapped.
    **{("slampid2", n): ("slampid", n) for n in (11, 12)},
    # The day-4 deck path and its longer edition path2 (kit:text of the run site-1208b, 2026-12-08) were each taught in
    # part: sessions 16 to 18 from path on 12/7, sessions 19 and 20 from path2 on 12/8. Sessions 16 to 18 of path2 hold
    # path's pages with figure pages and appendices added, as vision2 holds vision's; sessions 19 and 20 of path are the
    # shorter form of path2's under the same page titles and book sections. So each shows the other's class day. Both
    # decks' sessions lead to ch13 (STUDY_SECTIONS, since site:join of the run site-1208b).
    **{("path2", n): ("path", n) for n in (16, 17, 18)},
    **{("path", n): ("path2", n) for n in (19, 20)},
    # The day-5 decks (stage dwa:kit of the run dwa, 2026-12-10): sessions 21 to 23 were taught from navi2 on 12/9.
    # navi3 carries navi2's pages in its pages 1 to 98 (its revised and expanded edition), and navi holds the same
    # sessions in a shorter form under the same titles and book sections. So both show navi2's class day.
    **{(deck, n): ("navi2", n) for deck in ("navi3", "navi") for n in (21, 22, 23)},
    # The editions of 로봇 학습과 현장 days 2 and 3 (2026-12-22, 2026-12-23): sessions 7 to 10 were taught from the long
    # edition learn2b on 12/21, sessions 11 and 12 from learn3b on 12/22 and sessions 13 to 15 from learn3c on 12/23; the
    # other editions of a day have the same sessions, the first forms in short.
    **{("learn2", n): ("learn2b", n) for n in (7, 8, 9, 10)},
    **{(deck, n): ("learn3b", n) for deck in ("learn3c", "learn3") for n in (11, 12)},
    **{(deck, n): ("learn3c", n) for deck in ("learn3b", "learn3") for n in (13, 14, 15)},
    **{("learn4", n): ("learn4b", n) for n in (19, 20)},
}

EXTRAS = [
    # Until 2026-12-22 three files of the class repository stood here (the day-1 handout, its code zip and the class
    # summary). Readers of the public site cannot open them, so they went.
    ("page", "glossary", None),  # 2026-12-22 (site:join of the run codex-1214)
    ("page", "wiki", None),
    ("page", "materials", None),
    ("page", "hbkb", None),  # 2026-12-10 (stage dwa:kit of the run dwa)
    ("page", "nn", None),
    ("page", "transformer", None),
    ("page", "generative", None),
    ("page", "detgrad", None),
    ("page", "symbols", None),
    ("page", "linalg", None),
    ("page", "rank", None),
    ("page", "guide", None),
    ("page", "trainer", None),
    # 2026-12-22 (site:join of the run codex-1214): the learner's practice notebooks.
    *[("page", key, None) for key in ("notebooks", "notebooks1", "notebooks2", "notebooks3", "notebooks4", "notebooks5")],
    # 2026-12-08 (site:join of the run site-1208): the six midterm pages, whose STUDY_PAGES and PAGE_NOTES entries
    # (stage midterm:page) take effect here; PAGE_NOTES shows only through this list.
    *[("page", key, None) for key in ("midterm", "midterm1", "midterm2", "midterm3", "midterm4", "midterm5")],
    # 2026-12-08 (site:join of the run site-1208b): the four exercise pages of the group 시험 대비.
    *[("page", key, None) for key in ("exercise", "exercise1", "exercise2", "exercise3")],
]


def fail(message: str) -> None:
    sys.exit("gen_data.py: " + message)


# Decks whose PDF this machine does not have (a cloud clone lacks the PDFs that the course repository does not track,
# and the learner may move one). Their records in SP/decks/data, made from the PDF, stand in for it.
MISSING_PDFS: list[str] = []


def record_stands_in(deck: dict) -> bool:
    """Whether SP/decks/data has this deck's record, made from a PDF of the same name and page count."""
    path = DECKS_DATA / f"{deck['id']}.json"
    if not path.exists():
        return False
    record = json.loads(path.read_text(encoding="utf-8"))
    return record.get("file") == deck["file"] and record.get("page_count") == deck["pages"]


_LAB_ZIP_BYTES: list[bytes] = []


def lab_zip_bytes() -> bytes:
    """The bytes of the lab zip this index is made from: the file in the folder, or the pinned commit's copy of it."""
    if not _LAB_ZIP_BYTES:
        if LAB_ZIP.exists():
            _LAB_ZIP_BYTES.append(LAB_ZIP.read_bytes())
        else:
            repo = LAB_ZIP.parent.parent
            name = LAB_ZIP.relative_to(repo).as_posix()
            run = subprocess.run(["git", "-C", str(repo), "show", f"{LAB_ZIP_COMMIT}:{name}"], capture_output=True)
            if run.returncode != 0:
                fail(f"lab zip not found: {LAB_ZIP}, and git show {LAB_ZIP_COMMIT[:7]}:{name} failed: "
                     + run.stderr.decode("utf-8", "replace").strip())
            _LAB_ZIP_BYTES.append(run.stdout)
    return _LAB_ZIP_BYTES[0]


def lab_zip_shown() -> tuple[Path, str]:
    """(the zip path the page gives, the note under it): the zip that is in the folder now."""
    if LAB_ZIP.exists():
        return LAB_ZIP, ""
    if not LAB_ZIP_NEW.exists():
        fail(f"no lab zip in the folder: neither {LAB_ZIP.name} nor {LAB_ZIP_NEW.name}")
    return LAB_ZIP_NEW, LAB_ZIP_NOTE


def norm_book(text: str) -> str:
    return text.replace(" ", "").replace("절", "")


def pdf_pages(pdf: Path) -> list[list[str]]:
    run = subprocess.run(["pdftotext", "-enc", "UTF-8", str(pdf), "-"], capture_output=True, check=True)
    chunks = run.stdout.decode("utf-8", errors="replace").split("\f")
    if chunks and not chunks[-1].strip():
        chunks = chunks[:-1]
    return [[line.strip() for line in chunk.splitlines() if line.strip()] for chunk in chunks]


# The word a deck uses for one class period: 차시 in every deck but the two SLAM decks of 2026-12-11, which count 교시
# ("unit" in their DECKS entries). data.json carries the word on every deck, on every deck reference of a day and of
# a chapter, so the pages write "3교시" where the deck does. A period's title page starts with "<n><unit>" and has
# the bare number on its next line, or behind it on the same line (the deck field2 since 2026-12-22): the lines are
# pdftotext's.
UNIT = "차시"
UNITS = ("차시", "교시")
TITLES = {unit: re.compile(rf"^(\d{{1,2}})\s*{unit}(\s+0?\1)?$") for unit in UNITS}
NUMBER = re.compile(r"^0?\d{1,2}$")


def deck_pdf(deck: dict) -> Path:
    """The deck's PDF: its file in the folder of its root (ROOTS; default "robotics", the course repository's docs)."""
    return ROOTS[deck.get("root", "robotics")] / deck["file"]


def record_pages(deck: dict, pdf: Path) -> list[list[str]] | None:
    """The lines of every page in the slide kit's record (self-study/decks/data/<id>.json), when it was made of this very file."""
    path = DECKS_DATA / f"{deck['id']}.json"
    if not path.exists():
        return None
    record = json.loads(path.read_text(encoding="utf-8"))
    if record["size"] != pdf.stat().st_size or record["sha256"] != hashlib.sha256(pdf.read_bytes()).hexdigest():
        return None
    return [[line.strip() for line in page["text"].splitlines() if line.strip()] for page in record["pages"]]


def deck_fault(deck: dict, pages: list[list[str]]) -> str | None:
    """What does not fit between the deck's entry and the lines of its pages; None when all fits."""
    if len(pages) != deck["pages"]:
        return f"{deck['file']}: {len(pages)} pages, expected {deck['pages']}"
    if "sessions" in deck:
        title = TITLES[deck.get("unit", UNIT)]
        found = {}
        for number, lines in enumerate(pages, start=1):
            head = title.match(lines[0]) if len(lines) >= 2 else None
            if head and (head.group(2) or NUMBER.match(lines[1])):
                found.setdefault(int(head.group(1)), number)
        # The day-4 workbook labels its slides by stage. Its map pairs two stages per session.
        for session, heading in deck.get("stage_titles", {}).items():
            matches = [i for i, lines in enumerate(pages, 1) if heading in lines]
            if len(matches) != 1:
                return f"{deck['file']}: expected one {heading!r} heading, found {matches}"
            found[session] = matches[0]
        for session, _topic, page, _book in deck["sessions"]:
            if found.get(session) != page:
                return f"{deck['file']}: session {session} title page is {found.get(session)}, expected {page}"
    for label, page, key in deck.get("parts", []):
        first = pages[page - 1][0] if pages[page - 1] else ""
        if key not in first:
            return f"{deck['file']}: page {page} starts with {first!r}, expected {key!r} ({label})"
    return None


def check_deck(deck: dict) -> None:
    pdf = deck_pdf(deck)
    if not pdf.exists():
        if not record_stands_in(deck):
            fail(f"deck not found: {pdf}, and no matching record in {DECKS_DATA}")
        MISSING_PDFS.append(deck["file"])
        return
    unit = deck.get("unit", UNIT)
    if unit not in TITLES:
        fail(f"{deck['file']}: unknown unit {unit!r}; UNITS has {UNITS}")
    fault = deck_fault(deck, pdf_pages(pdf))
    if fault:
        # The builds of pdftotext differ in the order of the lines (poppler 24.02 puts the running title of basics2
        # before "7차시", the PC's build after it). The kit's record of the same file (same SHA-256) settles it.
        pages = record_pages(deck, pdf)
        if pages is None or deck_fault(deck, pages):
            fail(fault)


def page_title(path: Path) -> str | None:
    found = re.search(r"<title>([^<]*)</title>", path.read_text(encoding="utf-8"))
    return html.unescape(found.group(1)) if found else None


def part_label(html_text: str, anchor: str) -> str | None:
    """A part inside a section (an h3 without data-short) as a short label: its heading without the numbering tail in
    parentheses, "1교시 닭과 달걀, 위치가 틀리면 지도가 틀린다" for "1교시: 닭과 달걀, ... (1일차 교안 3쪽~8쪽, 책 11장 들어가며)"."""
    found = re.search(rf'<h3[^>]*\bid="{re.escape(anchor)}"[^>]*>(.*?)</h3>', html_text, re.DOTALL)
    if not found:
        return None
    text = html.unescape(re.sub(r"<[^>]+>", "", found.group(1))).strip()
    return re.sub(r"\s*\([^()]*\)$", "", text).replace("교시: ", "교시 ", 1)


def load_views(key: str, kinds: list, html_text: str) -> list:
    """CHAPTER_VIEWS of a page with the anchors checked: an exercise carries its title on the page as its label."""
    for _kind, items in kinds:
        for anchor, label in items:
            at = html_text.find(f'id="{anchor}"')
            if at < 0:
                fail(f"CHAPTER_VIEWS: {key} has no place {anchor}")
            if anchor.startswith("w-") and label not in html_text[at:at + 600]:
                fail(f"CHAPTER_VIEWS: the exercise {anchor} of {key} is not titled {label!r}")
    return [{"kind": kind, "items": [{"id": anchor, "label": label} for anchor, label in items]} for kind, items in kinds]


def load_pages() -> dict:
    site = {p["key"]: p for p in load_site()["pages"]}
    robotics = json.loads((ROBOTICS / "published.json").read_text(encoding="utf-8"))
    guide = json.loads((SELF_STUDY / "guide" / "published.json").read_text(encoding="utf-8"))
    # A page joined to the site whose record R/published.json does not have yet (it is written when the site is
    # published) takes its address and its build file from the site's page list (SP/site/pages.json).
    site_pages = json.loads((SELF_STUDY / "site" / "pages.json").read_text(encoding="utf-8"))["pages"]
    for page in site_pages:
        if page["key"] in STUDY_PAGES and page["key"] not in robotics and page.get("joined") and page.get("site_path"):
            robotics[page["key"]] = {"url": page["url"], "file": str(SELF_STUDY / page["source"]),
                                     "site_path": page["site_path"]}
    files = {"guide": SELF_STUDY / "guide" / "honja.html", "trainer": SELF_STUDY / "trainer" / "kkeonaeneun.html"}
    wanted: dict[str, list[str]] = {}  # the parts that a period, a deck or a chapter leads to
    for page_key, anchor in [*STUDY_SECTIONS.values(), *DECK_SECTIONS.values(), *(x for v in CHAPTER_PARTS.values() for x in v)]:
        if anchor:
            wanted.setdefault(page_key, []).append(anchor)
    pages = {}
    for key, (source, field, short) in STUDY_PAGES.items():
        if source == "site":
            url = site[field]["url"] if site[field]["joined"] else None
            path = SELF_STUDY / site[field]["source"]
        elif source == "robotics":
            entry = robotics.get(field)
            url = entry.get("url") if isinstance(entry, dict) else None
            if isinstance(entry, dict) and not url and entry.get("site_path"):
                # A page that lives only in the site has no artifact of its own. Its address is the site's deep
                # link, <site url>#<key>, as SP/site/pages.json writes it (SP/site/nav.py, page_address).
                url = robotics["index"]["url"] + "#" + field
            # The build file that SP/site/pages.json names, relative to SP (2026-12-13, Codex: no absolute
            # paths); a page that the site does not list falls back to the record's file.
            path = (SELF_STUDY / site[key]["source"] if site.get(key, {}).get("source")
                    else Path(entry["file"]) if isinstance(entry, dict) and entry.get("file") else None)
        else:
            url = guide.get(field)
            path = files[key]
        if not url:
            pages[key] = {"published": False, "short": short, "note": PENDING.get(key, "")}
            continue
        text = path.read_text(encoding="utf-8") if path and path.exists() else ""
        sections = {}
        for found in re.finditer(r'<h2[^>]*\bid="([^"]+)"[^>]*\bdata-short="([^"]*)"', text):
            sections[found.group(1)] = found.group(2)
        for anchor in wanted.get(key, []):
            if text and anchor not in sections:
                label = part_label(text, anchor)
                if label is None:
                    fail(f"page {key} has no section or part {anchor}")
                sections[anchor] = label
        pages[key] = {
            "published": True, "url": url, "short": short, "title": page_title(path) if text else short,
            "note": PAGE_NOTES.get(key, site[key]["summary"]), "sections": sections,
        }
        if key == "day2" or re.fullmatch(r"ch[0-9]+", key):
            pages[key]["label"] = site[key]["label"]
        views = [kinds for page_key, kinds in CHAPTER_VIEWS.values() if page_key == key]
        if views and text:
            pages[key]["views"] = load_views(key, views[0], text)
    return pages


def section_url(page: dict, anchor: str) -> str:
    """A section's address: the anchor follows "#", or "/" in the deep link of a page that lives only in the site."""
    return page["url"] + ("/" if "#" in page["url"] else "#") + anchor


def study_link(pages: dict, deck_id: str, session: int | None) -> dict | None:
    """The study section of a deck session, or of a whole deck (session None, see DECK_SECTIONS)."""
    target = DECK_SECTIONS.get(deck_id) if session is None else STUDY_SECTIONS.get((deck_id, session))
    if not target:
        return None
    key, anchor = target
    page = pages[key]
    if not page["published"]:
        return {"page": key, "pending": True}
    label = page["sections"].get(anchor)
    if label is None:
        return {"page": key, "url": page["url"], "label": page["title"]}
    return {"page": key, "url": section_url(page, anchor), "label": label}


def readme_field(readme: str, name: str) -> str:
    for line in readme.splitlines():
        if line.startswith(name + ":"):
            return line.split(":", 1)[1].strip()
    fail(f"lab README has no '{name}:' line")
    return ""


def load_site() -> dict:
    return json.loads(SITE_PAGES.read_text(encoding="utf-8"))


def shown_examples(site: dict) -> dict:
    """{(folder, path): {"page": key, "url": standalone url#anchor}} for every lab example that a page of the site shows.

    The anchors come from ../lab/data/lessons.json, which must have been made from the same zip as this index.
    A page shows an example when its built file has an element with the example's anchor as id."""
    lessons = json.loads(LAB_LESSONS.read_text(encoding="utf-8"))
    source = lessons["source"]
    blob = lab_zip_bytes()
    if source["bytes"] != len(blob) or source["sha256"] != hashlib.sha256(blob).hexdigest():
        fail(f"{LAB_LESSONS} was made from another zip than {LAB_ZIP}; rerun ../lab/gen_lab.py")
    in_site = [p for p in site["pages"] if p.get("site_path") and not p.get("separate") and not p.get("link_only")
               and p["key"] != site["site"]["main"]]
    ids = {}
    for page in in_site:
        text = (SELF_STUDY / page["source"]).read_text(encoding="utf-8")
        ids[page["key"]] = set(re.findall(r'\sid="(lab-[^"]+)"', text))
    shown = {}
    for example in lessons["examples"]:
        where = [p for p in in_site if example["anchor"] in ids[p["key"]]]
        if len(where) > 1:
            fail(f"lab example {example['anchor']} is shown on more than one page: {', '.join(p['key'] for p in where)}")
        if where:
            if not example["present"]:
                fail(f"lab example {example['anchor']} is shown on {where[0]['key']} but is not in the zip")
            shown[(example["folder"], example["path"])] = {"page": where[0]["key"],
                                                           "url": where[0]["url"] + "#" + example["anchor"]}
    return shown


def load_lab(site: dict) -> dict:
    shown = shown_examples(site)
    zip_shown, zip_note = lab_zip_shown()
    artifact = next((p for p in site["pages"] if p["key"] == LAB_ARTIFACT_KEY), None)
    if artifact is None:
        fail(f"{SITE_PAGES} has no page {LAB_ARTIFACT_KEY}")
    with zipfile.ZipFile(io.BytesIO(lab_zip_bytes())) as archive:
        names = archive.namelist()
        lessons = json.loads(archive.read(next(n for n in names if n.endswith("/api/lessons.json"))).decode("utf-8"))
        readme = archive.read(next(n for n in names if n.endswith("/README.txt") and n.count("/") == 1)).decode("utf-8")
        # The top folder name is Korean (stored without the UTF-8 flag), so only the part after code/ is compared.
        after_code = (n.split("/code/", 1)[1] for n in names if "/code/" in n and not n.endswith("/"))
        ascii_code = {path for path in after_code if path.isascii()}
    chapters = []
    for chapter in lessons:
        groups = []
        for index, group in enumerate(chapter["차시"]):
            examples = []
            for example in group.get("예제", []):
                path = example["경로"]
                if example["있음"] and path.isascii() and path not in ascii_code:
                    fail(f"lab lists {path} as present, but the zip has no code/{path}")
                prefix = chapter["폴더"] + "/"
                study = shown.pop((chapter["폴더"], path.removeprefix(prefix)), None) if path.startswith(prefix) else None
                examples.append({
                    "file": example["파일"], "title": example.get("제목", ""), "section": example.get("절", ""),
                    "present": bool(example["있음"]), "url": LAB_LOCAL + "#" + quote(path, safe="/") if example["있음"] else None,
                    "study": study,
                })
            groups.append({"anchor": f"lab-{chapter['폴더']}-{index}", "name": group["이름"], "book": group.get("책", ""),
                           "examples": examples, "present": sum(e["present"] for e in examples)})
        chapters.append({"folder": chapter["폴더"], "chapter": chapter["장"], "course": chapter["과정"], "anchor": f"lab-{chapter['폴더']}",
                         "groups": groups, "present": sum(g["present"] for g in groups),
                         "shown": sum(e["study"] is not None for g in groups for e in g["examples"])})
    if shown:
        fail("lab examples shown on a page but missing from the zip's lesson list: " + ", ".join(v["url"] for v in shown.values()))
    return {
        "zip": zip_shown.name, "zip_note": zip_note, "local": LAB_LOCAL,
        # The lab section links the page by its standalone url; ../../site/build_site.py makes that a site link while
        # the page is joined. A link-only page is linked through the site's page list (id site-page-<key>).
        "artifact": {"key": artifact["key"], "title": artifact["title"], "url": artifact["url"],
                     "in_site": bool(artifact.get("joined") and artifact.get("site_path")
                                     and not artifact.get("link_only") and not artifact.get("separate"))},
        "origin": readme_field(readme, "원본"), "copied": readme_field(readme, "가져온 시각"),
        "contents": readme_field(readme, "내용"), "results": readme_field(readme, "강의실 실행 결과"),
        "chapters": chapters,
    }


def lab_group(lab: dict, deck: dict, session: int, book: str) -> dict | None:
    """The lab group that holds this deck session's examples, matched by chapter folder and book sections."""
    target = deck.get("lab")
    if isinstance(target, dict):
        target = target.get(session)
    if target is None:
        return None
    folder, wanted = target if isinstance(target, tuple) else (target, book)
    chapter = next((c for c in lab["chapters"] if c["folder"] == folder), None)
    if chapter is None:
        fail(f"lab has no chapter folder {folder}")
    group = next((g for g in chapter["groups"] if g["book"] and norm_book(g["book"]) == norm_book(wanted)), None)
    if group is None:
        fail(f"lab {folder} has no session with book sections {wanted!r} (deck {deck['id']} session {session})")
    first = next((e["url"] for e in group["examples"] if e["present"]), None)
    return {"anchor": group["anchor"], "name": group["name"], "count": group["present"], "first": first}


def check_folder() -> None:
    """Stop unless the PDFs in DOCS are the decks of DECKS plus the PDFs left out on purpose (EXCLUDED_PDFS).
    Only the robotics root is checked this way: the exercise folder holds other PDFs too (ROOTS)."""
    listed = sorted(d["file"] for d in DECKS if d.get("root", "robotics") == "robotics")
    twice = sorted(set(listed) & set(EXCLUDED_PDFS))
    if twice:
        fail(f"in DECKS and in EXCLUDED_PDFS at once: {twice}")
    on_disk = {p.name for p in DOCS.glob("*.pdf") if p.name not in EXCLUDED_PDFS}
    new = sorted(on_disk - {d["file"] for d in DECKS})  # a deck of another root may lie here too
    if new:
        fail("a PDF in DOCS is in neither list; add a new deck to DECKS (or, with its reason, to EXCLUDED_PDFS): "
             f"{new}")
    gone = sorted(d["file"] for d in DECKS if d.get("root", "robotics") == "robotics"
                  and d["file"] not in on_disk and not record_stands_in(d))
    if gone:
        fail(f"PDFs of DECKS are neither in DOCS nor recorded in {DECKS_DATA}: {gone}")


def check_sources() -> None:
    for deck in DECKS:
        check_deck(deck)
    check_folder()
    for name in ("수업1일차.md", "1일차-실습코드.zip", SUMMARY_FILE):
        if not (DOCS / name).exists():
            if ROBOTICS_DIR == Path("C:/opt/sesac/robotics"):
                fail(f"missing in docs: {name}")
            print(f"gen_data.py: {name} is not in this copy of the course repository; the index names the PC's")


def link_lab(lab: dict, decks: dict) -> dict:
    """Map every deck session to its lab group, and note on each lab group which deck sessions it serves."""
    labs = {}
    for deck in DECKS:
        for session, _topic, _page, book in deck.get("sessions", []):
            labs[(deck["id"], session)] = lab_group(lab, deck, session, book)
    served: dict[str, list[str]] = {}
    for (deck_id, session), group in labs.items():
        if group and deck_id not in ("est0", "hw2"):
            deck = decks[deck_id]
            served.setdefault(group["anchor"], []).append(f"{deck['short']} {session}{deck.get('unit', UNIT)}")
    for chapter in lab["chapters"]:
        for group in chapter["groups"]:
            group["decks"] = served.get(group["anchor"], [])
    return labs


def build_slot(date: str, label: str, slot: tuple, decks: dict, pages: dict, labs: dict, used: dict) -> dict:
    when, course, title, text, refs = slot
    if course is None:
        return {"when": when, "empty": True}
    out_refs = []
    for ref in refs:
        deck = decks[ref["deck"]]
        known = {s[0]: s for s in deck.get("sessions", [])}
        chips = []
        if ref["sessions"] is None:
            # A deck used as a whole has no session to carry the class day. The key (deck, None) keeps the day for
            # build_decks(), which collects a deck's dates from every key that starts with its id.
            used.setdefault((deck["id"], None), []).append(f"{label} {when}")
        for session in ref["sessions"] or []:
            if session not in known:
                fail(f"{date}: deck {deck['id']} has no session {session}")
            used.setdefault((deck["id"], session), []).append(f"{label} {when}")
            chips.append({"n": session, "page": known[session][2], "study": study_link(pages, deck["id"], session),
                          "lab": labs.get((deck["id"], session))})
        # A deck with sessions used as a whole on one day (vision2 on 12/1): the day names no session, but the study
        # line still links every session of the deck to its study section. The chips stay empty, so the class
        # record (which sessions fell on that day) is not changed.
        whole_study = ([{"n": n, "page": page, "study": study_link(pages, deck["id"], n), "lab": None}
                        for n, _topic, page, _book in deck.get("sessions", [])] if ref["sessions"] is None else [])
        out_refs.append({"deck": deck["id"], "short": deck["short"], "unit": deck.get("unit", UNIT), "chips": chips,
                         "start": ref.get("start"), "until": ref.get("until"), "whole": ref["sessions"] is None,
                         "pages": deck["pages"],
                         "study": study_link(pages, deck["id"], None) if ref["sessions"] is None else None,
                         "whole_study": whole_study})
    return {"when": when, "courses": course.split(), "title": title, "text": text, "refs": out_refs}


def day_label(date: str) -> str:
    """ "2026-11-23" as the page writes it: "11/23"."""
    return date[5:7].lstrip("0") + "/" + date[8:10].lstrip("0")


def check_deck_dates(out_decks: list) -> None:
    """Every deck that a slot of DAYS names, by session or as a whole deck, carries exactly those class days.
    A deck that no slot names has none, and the page then says that it has no class record."""
    named: dict[str, list[str]] = {}
    for date, _weekday, slots in DAYS:
        for _when, _course, _title, _text, refs in slots:
            for ref in refs:
                days = named.setdefault(ref["deck"], [])
                if day_label(date) not in days:
                    days.append(day_label(date))
    for item in out_decks:
        want = named.get(item["id"], [])
        if item["dates"] != want:
            fail(f"deck {item['id']}: class dates {item['dates']}, but DAYS names it on {want} (in that order)")


def build_days(decks: dict, pages: dict, labs: dict, used: dict) -> list:
    days = []
    for date, weekday, slots in DAYS:
        label = day_label(date)
        days.append({"date": date, "label": label, "weekday": weekday, "last": date == LAST_CLASS_DAY,
                     "note": DAY_NOTES.get(date, ""),
                     "slots": [build_slot(date, label, slot, decks, pages, labs, used) for slot in slots]})
    dates = [d["date"] for d in days]
    if dates != sorted(dates) or dates[-1] != LAST_CLASS_DAY:
        fail(f"DAYS must be in order and end on LAST_CLASS_DAY ({LAST_CLASS_DAY}): {dates}")
    for date in [*DAY_NOTES, *(g[0] for g in GAPS)]:
        if date not in dates:
            fail(f"DAY_NOTES or GAPS names {date}, which is not a class day in DAYS")
    return days


def build_decks(pages: dict, labs: dict, used: dict) -> list:
    out = []
    for deck in DECKS:
        item = {k: deck[k] for k in ("id", "course", "file", "pages", "name", "short")}
        item["note"] = deck.get("note", "")
        item["root"] = deck.get("root", "robotics")
        # A text-only deck has a viewer of its text and no page pictures (SP/decks/README.md, "글만 옮긴 교안").
        item["text_only"] = bool(deck.get("text_only"))
        # Since 2026-12-22 a text-only deck can have its pages drawn again (SP/decks/redraw/): tables as tables, figures
        # as SVG. Its viewer then shows more than text, and the pages say so.
        item["redrawn"] = (DECKS_DATA.parent / "redrawn" / f"{deck['id']}.json").exists()
        # A deck without a usable text layer: its text was read from the page pictures (SP/decks/redraw/scan.py, mend.py).
        item["read"] = (DECKS_DATA.parent / "read" / f"{deck['id']}.json").exists()
        # The deck's word for one class period (UNIT): the pages write "3교시" for a deck that counts 교시.
        item["unit"] = deck.get("unit", UNIT)
        item["path"] = ("additional/" if item["root"] == "book" else "docs/") + deck["file"]
        dates = {d.split()[0] for key, values in used.items() if key[0] == deck["id"] for d in values}
        item["dates"] = sorted(dates, key=lambda d: [int(x) for x in d.split("/")])
        item["sessions"] = []
        for n, topic, page, book in deck.get("sessions", []):
            dates, via = used.get((deck["id"], n), []), None
            other = SAME_CONTENT.get((deck["id"], n))
            if not dates and other and used.get(other):
                dates, via = used[other], next(d["short"] for d in DECKS if d["id"] == other[0])
            item["sessions"].append({"n": n, "topic": topic, "page": page, "book": book, "dates": dates, "via": via,
                                     "study": study_link(pages, deck["id"], n), "lab": labs.get((deck["id"], n))})
        item["parts"] = [{"label": label, "page": page} for label, page, _key in deck.get("parts", [])]
        if deck["id"] in DECK_SECTIONS and deck.get("sessions") and not deck.get("text_only"):
            fail(f"deck {deck['id']} has sessions and page pictures; DECK_SECTIONS would give it a second strip")
        item["study"] = study_link(pages, deck["id"], None)
        item["slides"] = slide_viewer(deck)
        out.append(item)
    return out


def slide_viewer(deck: dict) -> dict | None:
    """The deck's slide viewer in the site (SP/decks): its path from the site root, and the deck's cover in the
    covers sprite. None when the deck kit has not rendered this PDF (or rendered an older file)."""
    record_path = DECKS_DATA / f"{deck['id']}.json"
    if not record_path.exists():
        return None
    record = json.loads(record_path.read_text(encoding="utf-8"))
    pdf = deck_pdf(deck)
    if (record["page_count"] != deck["pages"]
            or (pdf.exists() and record.get("sha256") != hashlib.sha256(pdf.read_bytes()).hexdigest())):
        fail(f"{deck['file']}: the rendered slides in {DECKS_DATA} are from another file; run gen_decks.py")
    covers_path = DECKS_DATA / "covers.json"
    cover = None
    if covers_path.exists():
        covers = json.loads(covers_path.read_text(encoding="utf-8"))
        cover = covers["decks"].get(deck["id"])
    return {"path": f"decks/{deck['id']}/index.html", "pages": record["page_count"], "cover": cover}


def chapter_links(number: int, pages: dict) -> dict:
    """The links of a chapter's row besides its study pages: parts of a page, and what moves on it (CHAPTER_PARTS,
    CHAPTER_VIEWS)."""
    parts = [{"page": key, "url": section_url(pages[key], anchor), "label": pages[key]["sections"][anchor]}
             for key, anchor in CHAPTER_PARTS.get(number, []) if pages[key]["published"]]
    views = []
    if number in CHAPTER_VIEWS:
        page = pages[CHAPTER_VIEWS[number][0]]
        views = [{"kind": group["kind"], "items": [{"label": x["label"], "url": section_url(page, x["id"])} for x in group["items"]]}
                 for group in page.get("views", [])]
    return {"parts": parts, "views": views}


def build_chapters(decks: dict, lab: dict, pages: dict) -> list:
    chapters = []
    for number, title, folder, dates, refs, study in CHAPTERS:
        # A chapter that the lab copy does not have (9 and 10 on 2026-11-30) gets count 0: the page then says
        # that the lab copy has no code for it.
        lab_chapter = next((c for c in lab["chapters"] if c["folder"] == folder), None)
        if not (COURSE_SRC / folder).is_dir():
            fail(f"chapter {number}: no course folder {folder} in {COURSE_SRC}")
        book = CHAPTER_BOOK.get(number, (folder, f"v3c{number:02d}"))
        chapters.append({
            "number": number, "title": title, "folder": folder, "dates": dates,
            "course": CHAPTER_COURSE.get(number, "basics"),
            "refs": [{"deck": d, "short": decks[d]["short"], "unit": decks[d].get("unit", UNIT), "first": s[0],
                      "last": s[-1], "page": next(x[2] for x in decks[d]["sessions"] if x[0] == s[0])}
                     for d, s in refs],
            "src": f"src/{folder}",
            "en": f"self-study/robotics/en/{folder}" if (EN_DIR / folder).exists() else None,
            "src_more": [f"src/{name}" for name in CHAPTER_CODE.get(number, {}).get("src", [])],
            "en_more": [f"self-study/robotics/en/{name}" for name in CHAPTER_CODE.get(number, {}).get("en", [])
                        if (EN_DIR / name).exists()],
            "study": study, **chapter_links(number, pages),
            "lab": ({"anchor": lab_chapter["anchor"], "count": lab_chapter["present"]} if lab_chapter
                    else {"anchor": None, "count": 0}),
            "manuscript": f"{BOOK}/blob/main/manuscript-vol3/chapters/{book[0]}.md" if book else None,
            "code": f"{BOOK}/tree/main/build-src/vol3/{book[1]}" if book else None,
            "code_name": book[1] if book else None,
        })
    return chapters


def refresh_study_links() -> None:
    """Rebuild only destinations shared by the timetable, deck sessions and chapter cards."""
    path = HERE / "data.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    pages = load_pages()
    data["updated"] = UPDATED
    data["pages"] = pages
    studies = {number: study for number, *_, study in CHAPTERS}
    for chapter in data["chapters"]:
        chapter["study"] = studies[chapter["number"]]
        chapter.update(chapter_links(chapter["number"], pages))
    for deck in data["decks"]:
        deck["study"] = study_link(pages, deck["id"], None)
        for session in deck["sessions"]:
            session["study"] = study_link(pages, deck["id"], session["n"])
    for day in data["days"]:
        for slot in day["slots"]:
            for ref in slot.get("refs", []):
                for chip in ref["chips"] + ref["whole_study"]:
                    chip["study"] = study_link(pages, ref["deck"], chip["n"])
                if ref["whole"]:
                    ref["study"] = study_link(pages, ref["deck"], None)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def main() -> None:
    if sys.argv[1:] == ["--study-links"]:
        refresh_study_links()
        return
    check_sources()
    pages = load_pages()
    lab = load_lab(load_site())
    decks = {d["id"]: d for d in DECKS}
    labs = link_lab(lab, decks)
    used: dict[tuple[str, int | None], list[str]] = {}  # (deck, session, or None for the whole deck): "11/23 오후"
    days = build_days(decks, pages, labs, used)
    out_decks = build_decks(pages, labs, used)
    check_deck_dates(out_decks)
    chapters = build_chapters(decks, lab, pages)

    extras = []
    for kind, key, text in EXTRAS:
        if kind == "file":
            extras.append({"kind": "file", "name": key, "text": text, "path": "docs/" + key})
        else:
            extras.append({"kind": "page", "page": key})

    data = {
        # "today" keeps its old key name because ../../guide/gen_robotics.py and check_robotics.py read it.
        # Its value is the last class day the index covers, not the day the page is read.
        "updated": UPDATED, "today": LAST_CLASS_DAY, "summary_file": SUMMARY_FILE,
        "docs": PC_ROOTS["robotics"], "weekend": list(WEEKEND),
        "roots": dict(PC_ROOTS),
        "gaps": [{"before": date, "text": text} for date, text in GAPS],
        "courses": COURSES, "pages": pages, "days": days, "decks": out_decks, "chapters": chapters,
        "lab": lab, "extras": extras,
    }
    (HERE / "data.json").write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    published = sorted(k for k, v in pages.items() if v["published"])
    examples = sum(c["present"] for c in lab["chapters"])
    on_pages = sum(c["shown"] for c in lab["chapters"])
    if MISSING_PDFS:
        print(f"gen_data.py: {len(MISSING_PDFS)} deck PDFs are not on this machine; their records in decks/data stand in: "
              + ", ".join(MISSING_PDFS))
    print(f"OK: {len(out_decks)} decks, {len(days)} class days, {len(chapters)} chapters, {examples} lab examples "
          f"({on_pages} shown on site pages), pages published: {', '.join(published)}")


if __name__ == "__main__":
    main()
