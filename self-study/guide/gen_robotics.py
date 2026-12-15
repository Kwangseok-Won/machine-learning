"""Build robotics.json: the robotics class that started on 2026-11-16 and the lecture-code map.

Sources (all read-only; nothing under them is written):
- C:/opt/sesac/robotics          the learner's course repository (day-1 handout, slides, practice files,
                                 pyproject.toml and uv.lock, the class summary docs/2026년 11월 16~26일 로봇 AI 수업 정리.md)
- C:/opt/sesac/robotics_python   clone of github.com/kimsooyoung/robotics_python (lecture code)
- web/vol3/*.md                  cached manuscript chapters of "파이썬 완전 백과사전 3권"
- web/mr/hades.html, site.html   cached Modern Robotics pages: the textbook home page and the video-supplements page
                                 (python gen_robotics.py --fetch downloads all of these again)
- ../robotics/course-index/data.json   class days and the chapters taught on them (built from the slides, the class summary
                                 up to 2026-11-26 and, for the days after it, the progress the learner wrote down)
- ../robotics/published.json, ../site/pages.json, ../site/out/   the site "로봇 수업 자습서" and its built pages

Every count, file name and package list in the output is computed here from those sources.
The prose is written by hand, and each sentence that states a fact is tied to a must() below,
so the script stops instead of writing a claim the sources no longer support.

usage: python gen_robotics.py [--python PATH] [--fetch]
The package checks run in the course environment. The course repository's own .venv has been a Linux environment
since 2026-11-19, so on this PC pass --python with the python.exe of an environment built from the course
repository's uv.lock (for example: uv venv --python 3.14, then uv pip install the locked versions of the project's
direct dependencies; torch and torchvision come from the index uv.lock names). The script compares the versions of
the direct dependencies with uv.lock before it uses the interpreter.
"""
import ast
import datetime
import html
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import tomllib
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROB = "C:/opt/sesac/robotics"
LEC = "C:/opt/sesac/robotics_python"
VOL3 = os.path.join(HERE, "web", "vol3")
RAW = "https://raw.githubusercontent.com/playideas/python-book/main/manuscript-vol3/chapters/"
ASOF = "2026-12-02"          # when the course progress, the site links and the course environment were last checked
CACHE_ASOF = "2026-11-17"    # when web/vol3 and web/mr were downloaded; the sentences about them keep this date
DAY2 = "2026-11-17"
START = "2026-11-16"


def option(name):
    """The value after a command-line option such as --python PATH, or None when the option is absent."""
    if name not in sys.argv:
        return None
    i = sys.argv.index(name)
    if i + 1 >= len(sys.argv):
        sys.exit(f"gen_robotics: {name} needs a value")
    return sys.argv[i + 1]


VENV_PY = option("--python") or ROB + "/.venv/Scripts/python.exe"
MR = os.path.join(HERE, "web", "mr")
MR_HOME = "https://hades.mech.northwestern.edu/index.php/Modern_Robotics"
MR_SITE = "https://modernrobotics.northwestern.edu/"
MR_PLAYLIST = "https://youtube.com/playlist?list=PLggLP4f-rq02vX0OQQ5vrCxbJrzamYDfx"
MR_PAGES = {"hades.html": MR_HOME, "site.html": MR_SITE}
SLUGS = [
    "01-what-is-a-robot", "02-frames-rotations", "03-kinematics", "04-mujoco-basics", "05-ros2-basics",
    "06-urdf", "07-hardware", "08-kalman", "09-robot-vision", "10-human-pose", "11-slam", "12-pid",
    "13-path-planning", "14-navigation", "15-manipulation", "16-mpc", "17-reinforcement-learning",
    "18-imitation-learning", "19-foundation-models", "20-sim2real", "21-desk-tidy-robot",
]


def must(cond, msg):
    if not cond:
        sys.exit("gen_robotics: " + msg)


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


if "--fetch" in sys.argv:
    os.makedirs(VOL3, exist_ok=True)
    for slug in SLUGS:
        req = urllib.request.Request(RAW + slug + ".md", headers={"User-Agent": "curl"})
        with urllib.request.urlopen(req, timeout=60) as r, open(os.path.join(VOL3, slug + ".md"), "wb") as f:
            f.write(r.read())
    print("fetched", len(SLUGS), "chapters into", VOL3)
    os.makedirs(MR, exist_ok=True)
    for name, url in MR_PAGES.items():
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=60) as r, open(os.path.join(MR, name), "wb") as f:
            f.write(r.read())
    print("fetched", len(MR_PAGES), "Modern Robotics pages into", MR)

# ---------------------------------------------------------------- volume 3 manuscript
book = []
for i, slug in enumerate(SLUGS, 1):
    path = os.path.join(VOL3, slug + ".md")
    must(os.path.isfile(path), f"missing {path}; run: python gen_robotics.py --fetch")
    text = read(path)
    m = re.search(r"^# Chapter (\d+)\. (.+)$", text, re.M)
    must(m and int(m.group(1)) == i, f"{slug}: chapter heading not found")
    heads = re.findall(r"^## (.+)$", text, re.M)
    book.append({"n": i, "slug": slug, "title": m.group(2).strip(), "heads": heads, "text": text})


def chapter(n):
    return book[n - 1]


def sections(n):
    """Numbered section titles of a chapter, without the number, the intro and the summary."""
    out = []
    for h in chapter(n)["heads"]:
        m = re.match(rf"{n}\.\d+ (.+)$", h)
        if m and not m.group(1).startswith("정리와"):
            out.append(m.group(1).strip())
    return out


def has_head(n, prefix):
    return any(h.startswith(prefix) for h in chapter(n)["heads"])


def count(n, word):
    return chapter(n)["text"].count(word)


def total(word):
    return sum(b["text"].lower().count(word.lower()) for b in book)


# ---------------------------------------------------------------- course repository
handout_rel = "docs/수업1일차.md"
handout = read(os.path.join(ROB, handout_rel))
must("교재 1~2장 중 핵심 실습" in handout, "handout no longer says day 1 covers chapters 1 and 2")
must("예측 3분, 실행·비교 10분, 기록·설명 7분" in handout, "handout timing line changed")
must("지연·속도 제한 없는 1차원 모델" in handout, "handout gain-times-period caveat changed")
must("Ry(90) @ [1,0,0] = [0,0,-1]" in handout and "교재 59쪽" in handout, "handout pitch note changed")
for slug, vdir in (("01-what-is-a-robot", "v3c01"), ("02-frames-rotations", "v3c02")):
    must(f"| {vdir} | {slug} |" in handout, f"handout no longer maps {vdir} to {slug}")

# The class replaced the deck on 2026-11-17 under a new file name, so find it by its prefix.
slide_files = sorted(f for f in os.listdir(os.path.join(ROB, "docs")) if f.startswith("로봇기초-1일차") and f.endswith(".pdf"))
must(len(slide_files) == 1, f"expected exactly one day-1 slide deck in docs, found {slide_files}")
slides_rel = "docs/" + slide_files[0]
must(os.path.isfile(os.path.join(ROB, slides_rel)), "day-1 slide deck missing")
PDFTOTEXT = shutil.which("pdftotext")
must(PDFTOTEXT, "pdftotext not found; it reads the slide deck's timetable")
slides = subprocess.run([PDFTOTEXT, "-enc", "UTF-8", os.path.join(ROB, slides_rel), "-"], capture_output=True,
                        timeout=120).stdout.decode("utf-8", "replace").replace("\r\n", "\n")
must("1~5차시 · 책 1장 ~ 2장" in slides, "slide cover no longer says sessions 1-5 cover chapters 1 and 2")
# Ranges as printed in the revised deck (로봇기초-1일차_수정본.pdf, 2026-11-17). The first deck had narrower ranges.
must("책 2장 들어가며 ~ 2.5절" in slides, "session 4 book range changed")
must("책 2.6절 ~ 2.12절" in slides, "session 5 book range changed")
must("쿼터니언 합성·SLERP·자이로 적분은 덱 뒤쪽 선택 자료" in handout, "handout optional-material line changed")
# ---------------------------------------------------------------- day 2 (2026-11-17)
slides2_rel = "docs/로봇기초-2일차.pdf"
must(os.path.isfile(os.path.join(ROB, slides2_rel)), "day-2 slide deck missing")
slides2 = subprocess.run([PDFTOTEXT, "-enc", "UTF-8", os.path.join(ROB, slides2_rel), "-"], capture_output=True,
                         timeout=120).stdout.decode("utf-8", "replace").replace("\r\n", "\n")
must("6~10차시 · 책 3장 기구학, 4장 MuJoCo 입문" in slides2, "day-2 cover no longer says sessions 6-10 cover chapters 3 and 4")
for k, topic in ((6, "순기구학: 관절 각도에서 손끝 포즈로"), (7, "역기구학 공식, 야코비안, 수치 역기구학"),
                 (8, "특이점, 한계와 여유, 검산, 그림 그리기")):
    must(f"\n{k}\n\n{topic}\n" in slides2, f"day-2 timetable session {k} changed")
must("8차시 · 3.8 관절이 남을 때: 여유 자유도 · 예제 v3c03/b22_redundant.py" in slides2, "day-2 slide for 3.8 and b22 changed")
must("8차시 · 3.9 MuJoCo로 검산하기" in slides2, "day-2 slide for 3.9 changed")
must("책 범위 3장 들어가며 ~ 3.3 3.4 ~ 3.6 3.7 ~ 3.11 4장 들어가며 ~ 4.4 4.5 ~ 4.11" in slides2,
     "day-2 timetable no longer gives sessions 6-8 to the whole of chapter 3 and sessions 9-10 to chapter 4")
must("8차시 · 정리 · 복습: 책 3.7 ~ 3.11절 (3장 전체 요약은 3.11절)" in slides2, "day-2 session 8 summary range changed")
must("무작위 관절 각도 100개 모두 차이 1e-15 미만" in slides2 and "mj_jacSite가 우리 계산과 1e-15 안쪽으로 같았다" in slides2,
     "day-2 slide for 3.9 no longer reports the 1e-15 agreement")
must("요령: 바로 앞 점의 관절 각도에서 출발한다" in slides2 and "3번이면 정확" in slides2, "day-2 slide for 3.10 changed")
# Slide example headers that the chapter-3 card names, with the slide wording each description follows.
DAY2_EXAMPLES = [
    ("b03_fk2_trig.py", "6차시 · 3.2 2링크 팔의 순기구학 · 예제 v3c03/b03_fk2_trig.py",
     "삼각 함수로 2링크 팔의 손끝 위치를 구합니다."),
    ("b10_ik2_analytic.py", "7차시 · 3.4 팔꿈치 위, 팔꿈치 아래 · 예제 v3c03/b10_ik2_analytic.py",
     "손끝 목표에서 관절 각도를 공식으로 구합니다. 답이 팔꿈치 위와 팔꿈치 아래 두 개입니다."),
    ("b12_jac_fd.py", "7차시 · 3.5 유한 차분으로 재기 · 예제 v3c03/b12_jac_fd.py",
     "관절을 조금 돌려 보고 손끝이 움직인 양을 재서 야코비안을 구합니다."),
    ("b15_ik_newton2.py", "7차시 · 3.6 손끝을 목표로 한 걸음씩 · 예제 v3c03/b15_ik_newton2.py",
     "오차를 보고 손끝을 목표로 한 걸음씩 옮기는 수치 역기구학입니다."),
    ("b18_pinv_dls.py", "8차시 · 3.7 의사역행렬이 내놓는 무서운 답 · 예제 v3c03/b18_pinv_dls.py",
     "특이점 근처에서 의사역행렬과 DLS(감쇠 최소 제곱)의 관절 속도를 비교합니다."),
    ("b22_redundant.py", "8차시 · 3.8 관절이 남을 때: 여유 자유도 · 예제 v3c03/b22_redundant.py",
     "링크 셋인 팔로 손끝 (x, y)만 맞추고, I − J⁺J를 곱해 손끝을 붙잡은 채 관절만 움직입니다."),
    ("b23_mujoco_check.py", "8차시 · 3.9 MuJoCo로 검산하기 · 예제 v3c03/팔모델.py, b23_mujoco_check.py",
     "무작위 관절 각도 100개에서 MuJoCo가 계산한 손끝 위치, 자세, 야코비안을 우리 계산과 비교합니다. 차이는 모두 1e-15 미만입니다."),
    ("b25_draw_heart.py", "8차시 · 3.10 실습: 손끝으로 그림 그리기 · 예제 v3c03/b25_draw_heart.py",
     "손끝으로 하트를 그립니다. 바로 앞 점의 관절 각도에서 출발하므로 점마다 세 번만 고치면 됩니다."),
]
for f, header, _ in DAY2_EXAMPLES:
    must(header in slides2, f"day-2 slide header for {f} changed")
must("특이점 근처에서 의사역행렬과 DLS를 비교하고" in slides2, "day-2 pinv/DLS wording changed")
must("I − J⁺J를 곱하면 손끝을 움직이는 성분이 지워" in slides2, "day-2 null-space wording changed")
must("팔꿈치 위·아래" in slides2 and "시작점이 답을 고르고" in slides2, "day-2 session 7 summary changed")
b13v = read(os.path.join(ROB, "src", "03-kinematics", "b13_velocity.py"))
must("간격 = 0.001" in b13v and "# 1hz" in b13v, "the learner's b13_velocity.py comment changed; rewrite the chapter-3 check")
must(abs(1 / 0.001 - 1000) < 1e-9, "1/0.001 should be 1000")


def practice(rel):
    d = os.path.join(ROB, rel)
    names = sorted(f for f in os.listdir(d) if f.endswith(".py"))
    drills = [f for f in names if re.match(r"b\d\d_", f)]
    mods = [f for f in names if f not in drills]
    return d, drills, mods


def run_venv(code, copies=()):
    """Run code in the course interpreter inside a fresh temporary folder that holds copies of `copies`.

    Nothing runs inside the course repository: -I keeps the current folder, the script folder and user
    site-packages off sys.path, so only installed packages and the copied files (put on sys.path here) import."""
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    with tempfile.TemporaryDirectory(prefix="gen_robotics_") as tmp:
        for path in copies:
            shutil.copy(path, tmp)
        prefix = f"import sys\nsys.path.insert(0, {tmp!r})\n" if copies else ""
        r = subprocess.run([VENV_PY, "-I", "-B", "-c", prefix + code], cwd=tmp, env=env, capture_output=True,
                           text=True, encoding="utf-8", timeout=120)
    must(r.returncode == 0, "venv run failed: " + r.stderr.strip()[-300:])
    return r.stdout.strip()


must(os.path.isfile(VENV_PY), f"course interpreter not found: {VENV_PY}. The course .venv is a Linux environment "
                              "since 2026-11-19; pass --python with an environment built from C:/opt/sesac/robotics/uv.lock")
# The interpreter must match the course lock file: the project's direct dependencies at the locked versions.
LOCK = tomllib.loads(read(os.path.join(ROB, "uv.lock")))
LOCKED = {p["name"]: p["version"] for p in LOCK["package"]}
PROJECT_DEPS = sorted(re.match(r"[A-Za-z0-9_.-]+", d).group(0).lower()
                      for d in tomllib.loads(read(os.path.join(ROB, "pyproject.toml")))["project"]["dependencies"])
# Since the vision chapters (9 and 10) the course also depends on OpenCV, torch and torchvision.
must(PROJECT_DEPS == ["matplotlib", "mujoco", "numpy", "opencv-contrib-python", "scipy", "torch", "torchvision"],
     f"course dependencies changed: {PROJECT_DEPS}")
must(all(n in LOCKED for n in PROJECT_DEPS), "uv.lock lacks a direct dependency")
# sympy is not a direct dependency: uv.lock holds it because torch depends on it. control is in neither file.
TORCH_NEEDS = [d["name"] for p in LOCK["package"] if p["name"] == "torch" for d in p.get("dependencies", [])]
must("sympy" in LOCKED and "sympy" in TORCH_NEEDS and "sympy" not in PROJECT_DEPS,
     "sympy is no longer in uv.lock as a dependency of torch only; rewrite the setup text")
must("control" not in LOCKED, "uv.lock now holds control; rewrite the setup text")
env_versions = run_venv("import importlib.metadata as m\n"
                        f"for n in {PROJECT_DEPS!r}:\n    print(n, m.version(n))").splitlines()
must(env_versions == [f"{n} {LOCKED[n]}" for n in PROJECT_DEPS],
     f"{VENV_PY} does not match uv.lock: {env_versions} vs {[(n, LOCKED[n]) for n in PROJECT_DEPS]}")

# chapter 1 facts
d1, drills1, mods1 = practice("src/01-what-is-a-robot")
b04, b13, b23 = (read(os.path.join(d1, f)) for f in ("b04_slip_noise.py", "b13_period.py", "b23_three_tries.py"))
must("range(20)" in b04 and "열린 고리" in b04 and "닫힌 고리" in b04, "b04 changed")
must("for period in [0.02, 0.2, 0.3, 0.4, 0.6]" in b13 and "default=4.0" in b13, "b13 changed")
must(all(f'("{k}. ' in b23 for k in (1, 2, 3)) and '("4. ' not in b23, "b23 no longer compares three rules")
must(all(r in b23 for r in ("목표만 보고 간다", "장애물에서 밀려난다", "밀려나면서 옆으로 돈다")), "b23 rule names changed")
must('"[X] 충돌"' in read(os.path.join(d1, "avoidance_tools.py")) and '"[O] 도착"' in read(os.path.join(d1, "avoidance_tools.py")),
     "avoidance_tools.결과 no longer reports collision and arrival")
must(has_head(12, "12.2 P") and has_head(12, "12.5 이산 시간"), "chapter 12 headings changed")


def section_text(n, k):
    t = chapter(n)["text"]
    a = t.index(f"\n## {n}.{k} ")
    m = re.search(rf"\n## {n}\.{k + 1} ", t)
    return t[a:m.start() if m else len(t)]


s122, s125 = section_text(12, 2), section_text(12, 5)
must("1장 1.4절" in s122 and "1장 1.4절" in s125, "12.2 or 12.5 no longer points back to 1.4")
must('"한 번에 고치는 비율"(이득 × 주기)' in s125, "12.5 no longer reuses the gain-times-period ratio")
must("닫힌 고리" not in s122 + s125, "12.2/12.5 now mention 닫힌 고리; the fit sentence can say so again")


def settles(kt, steps=400):
    """1-D proportional control without delay: x <- x + kt * (1 - x). True when the error dies out."""
    x = 0.0
    for _ in range(steps):
        x = x + kt * (1.0 - x)
    return abs(1.0 - x) < 1e-6


must(all(settles(k) for k in (0.08, 0.8, 1.2, 1.6, 1.9)), "gain*period below 2 should settle")
must(not any(settles(k) for k in (2.0, 2.1, 2.4)), "gain*period of 2 or more should not settle")
must(abs(4.0 * 0.6 - 2.4) < 1e-9 and not settles(2.4), "b13 default at period 0.6 should diverge")
must("끝_시각 = 4.0" in b13 and "velocity = gain * (dest - x)" in b13 and "x = x + velocity * period" in b13, "b13 loop changed")


def b13_end_error(gain, period):
    """The same loop as b13_period.py: run for 4 seconds and return the final distance to the goal."""
    x = 0.0
    for _ in range(round(4.0 / period)):
        x = x + gain * (1.0 - x) * period
    return abs(1.0 - x)


b13_err = b13_end_error(4.0, 0.6)
must(b13_err > 10, f"b13 default at period 0.6 should end more than 10 m off, got {b13_err}")
must(all(b13_end_error(2.0, p) < 1e-3 for p in (0.02, 0.2, 0.3, 0.4, 0.6)), "with --gain 2 every period should settle")

# chapter 2 facts
d2, drills2, mods2 = practice("src/02-frames-rotations")
b08 = read(os.path.join(d2, "b08_order.py"))
b18 = read(os.path.join(d2, "b18_homogeneous.py"))
must("행렬 곱은 오른쪽부터 적용된다" in b08, "b08 comment changed")
must("역변환" in b18 and "컵_방" in b18 and "다시 방 기준" in b18, "b18 changed")
out = run_venv(
    "import numpy as np\nfrom rotation_tools import Rx, Ry, Rz\n"
    "print(np.round(Ry(90) @ np.array([1.0, 0, 0]), 6).tolist())\n"
    "print(np.allclose(Rz(90) @ Rx(90), Rx(90) @ Rz(90)))", [os.path.join(d2, "rotation_tools.py")])
must(out.splitlines() == ["[0.0, 0.0, -1.0]", "False"], "rotation check gave " + out)

for f, opt in (("b04_slip_noise.py", "--slip 0.4"), ("b13_period.py", "--gain 2"),
               ("b23_three_tries.py", "--obstacle-y 0.6"), ("b08_order.py", ""), ("b18_homogeneous.py", "--yaw 180")):
    must(f in handout and opt in handout, f"handout no longer lists {f} {opt}")


def span(drills):
    return f"{drills[0][:3]}~{drills[-1][:3]} 실습 {len(drills)}개, 공용 모듈 {{}}개"


course_chapters = [
    {
        "n": 1, "title": chapter(1)["title"], "dir": "src/01-what-is-a-robot",
        "files": span(drills1).format(len(mods1)), "modules": mods1, "topics": sections(1),
        "must": [
            {"file": "b04_slip_noise.py", "opt": "--slip 0.4",
             "what": "미끄러짐과 센서 잡음이 있을 때 열린 고리와 닫힌 고리의 남은 거리를 20번씩 재서 비교합니다."},
            {"file": "b13_period.py", "opt": "--gain 2",
             "what": "제어 주기 다섯 가지로 1차원 비례 제어를 돌려 목표를 얼마나 지나치는지 봅니다."},
            {"file": "b23_three_tries.py", "opt": "--obstacle-y 0.6",
             "what": "목표만 보고 가기, 장애물에서 밀려나기, 밀려나면서 옆으로 돌기의 세 규칙으로 달려 보고, "
                     "장애물에 부딪혔는지와 목표에 닿았는지를 비교합니다."},
        ],
        "need": ["반복문과 함수", "numpy 배열 계산", "터미널에서 옵션을 붙여 실행하기"],
        "fit": "로봇: 제어. 제어 주기는 3권 12장 PID에서 다시 나옵니다. 12.2절과 12.5절이 1장 1.4절을 다시 부르고, "
               "12.5절은 1.4절의 '한 번에 고치는 비율'(이득 × 주기)을 다시 씁니다.",
        "tip": "실행하기 전에 출력을 예측해 적습니다. 수업 안내문의 순서도 예측 3분, 실행과 비교 10분, 기록과 설명 7분입니다.",
        "check": "수업 안내문은 이득×주기 규칙이 지연과 속도 제한이 없는 1차원 모델에만 맞는다고 적었습니다. "
                 "그 모델에서는 한 번 고칠 때마다 남은 거리가 (1 - 이득×주기)배가 됩니다. "
                 "그래서 이득×주기가 2보다 작으면 목표로 모이고, 2이면 같은 폭으로 계속 흔들리고, 2보다 크면 점점 멀어집니다. "
                 f"b13_period.py의 기본 이득은 4라서 주기 0.6초에서 이득×주기가 2.4가 되고, 4초 뒤 목표에서 {b13_err:.1f}m 떨어져 있습니다. "
                 "--gain 2로 돌리면 다섯 주기 모두 목표로 모입니다.",
    },
    {
        "n": 2, "title": chapter(2)["title"], "dir": "src/02-frames-rotations",
        "files": span(drills2).format(len(mods2)), "modules": mods2, "topics": sections(2),
        "must": [
            {"file": "b08_order.py", "opt": "",
             "what": "회전 두 개의 순서를 바꾸면 결과가 달라지는 것을 확인합니다."},
            {"file": "b18_homogeneous.py", "opt": "--yaw 180",
             "what": "방 좌표로 잰 컵 위치를 로봇 좌표로 옮기고, 되돌려서 검산합니다."},
        ],
        "need": ["행렬과 벡터의 곱", "sin, cos와 도, 라디안", "numpy의 @ 연산"],
        "fit": "수학: 선형대수, 삼각법과 회전. 로봇까지 탭 수학 순서의 1번과 2번입니다.",
        "tip": "행렬을 종이에 먼저 곱해 보고 실행 결과와 맞춥니다. 행렬 곱은 오른쪽 행렬부터 적용됩니다. "
               "고쳐서 다시 나온 1일차 슬라이드는 4차시에 2장 들어가며부터 2.5절까지, 5차시에 2.6절부터 2.12절까지를 둡니다. "
               "그보다 먼저 나온 수업 안내문은 쿼터니언 합성, SLERP, 자이로 적분을 선택 자료로 적었습니다.",
        "check": "수업 안내문에 따르면 교재 59쪽의 '하늘 보기(피치 +90도)'는 배포 코드의 축 약속(+x 앞, +y 왼쪽, +z 위)에서는 아래 보기입니다. "
                 "rotation_tools.py의 Ry(90)을 [1, 0, 0]에 곱하면 [0, 0, -1]이 나옵니다. 직접 실행해 확인했습니다.",
    },
]
# ---------------------------------------------------------------- course progress (robotics/course-index/data.json)
# The course index was built from the slides and from the class summary in the course repository; the learner
# asked for that summary to be the source of the class dates. The summary ends on 2026-11-26. The class days after
# it are in the course index as the progress the learner wrote down on those days. The sentences below are checked
# against both.
CIDX = json.load(open(os.path.join(HERE, "..", "robotics", "course-index", "data.json"), encoding="utf-8"))
must(os.path.normcase(os.path.normpath(CIDX["docs"])) == os.path.normcase(os.path.normpath(os.path.join(ROB, "docs"))),
     "the course index reads another docs folder")
SUMMARY_REL = "docs/" + CIDX["summary_file"]
summary = read(os.path.join(ROB, SUMMARY_REL))
DAYS = [d["date"] for d in CIDX["days"]]
LAST_DAY = DAYS[-1]
SUMMARY_LAST = "2026-11-26"
must(DAYS == sorted(DAYS) and DAYS[0] == START and LAST_DAY == CIDX["today"] == "2026-12-02", f"course index days changed: {DAYS}")
AFTER_SUMMARY = [d for d in CIDX["days"] if d["date"] > SUMMARY_LAST]
must([d["date"] for d in AFTER_SUMMARY] == ["2026-11-30", "2026-12-01", "2026-12-02"], "the days after the summary changed")
must(all("수업 정리에 아직 없는 날입니다. 학습자가 " + d["date"] + "에 적은 진도를 옮겼습니다." in d.get("note", "") for d in AFTER_SUMMARY),
     "a day after the summary is no longer marked as the learner's own record")
must(not any("수업 정리에 아직 없는" in d.get("note", "") for d in CIDX["days"] if d["date"] <= SUMMARY_LAST),
     "a day inside the summary is marked as missing from it")
must("2026년 11월 16일(월)부터 26일(목)까지 확인된 수업 진도입니다." in summary, "the summary no longer covers 11/16 to 11/26")
must("**2일차 교안 마무리" in summary, "the summary no longer says the day-2 deck was finished on 11/17")
must("**로봇 추정과 제어 1일차 1~3차시.**" in summary and "**로봇 추정과 제어 1일차 4~5차시.**" in summary,
     "the summary lost the first day of the estimation course")
must("**팀프로젝트 1일차.**" in summary and "**팀프로젝트 4일차 설명 및 실습.**" in summary, "the summary lost the team-project afternoons")
WEEKDAY = "월화수목금토일"
must(WEEKDAY[datetime.date.fromisoformat(START).weekday()] == "월", "the start date is no longer a Monday")


def short_date(iso):
    """2026-11-23 -> 11/23 and 2026-12-02 -> 12/2, the way the course index writes class dates."""
    _, month, day = iso.split("-")
    return f"{int(month)}/{int(day)}"


must(all(d["label"] == short_date(d["date"]) for d in CIDX["days"]), "the course index writes a class date another way")


def afternoon_courses(day):
    return [c for s in day["slots"] if s["when"] == "오후" for c in s.get("courses", [])]


TEAM_DAYS = [d["date"] for d in CIDX["days"] if "team" in afternoon_courses(d)]
# The course index records team-project afternoons from 11/23 to 11/30. 12/1 and 12/2 are one slot each ("이날"),
# written from the learner's note on the estimation course only.
must(TEAM_DAYS == ["2026-11-23", "2026-11-24", "2026-11-25", "2026-11-26", "2026-11-30"], f"team-project afternoons changed: {TEAM_DAYS}")
must(all([s["when"] for s in d["slots"]] == ["이날"] and afternoon_courses(d) == [] for d in CIDX["days"] if d["date"] > "2026-11-30"),
     "12/1 or 12/2 now has an afternoon slot; rewrite the team-project sentence of the lead")
must(len(TEAM_DAYS) == 5, "the lead says five team-project afternoons")
# INDEXED: every chapter the course index lists. TAUGHT: those whose "dates" text starts with a class date.
INDEXED = {c["number"]: c for c in CIDX["chapters"]}
must(sorted(INDEXED) == list(range(1, 13)), f"the course index lists chapters {sorted(INDEXED)}")
must([INDEXED[n]["course"] for n in range(1, 13)] == ["basics"] * 7 + ["estimation"] * 5, "the course of a chapter changed")
must(CIDX["courses"]["basics"] == "로봇 기초" and CIDX["courses"]["estimation"] == "로봇 추정과 제어", "course names changed")
CLASS_DATE = r"\d\d?/\d\d?"
TAUGHT = {n: c for n, c in INDEXED.items() if re.match(CLASS_DATE, c["dates"])}
must(sorted(TAUGHT) == list(range(1, 12)), f"the chapters with a class date are {sorted(TAUGHT)}")
for n, c in INDEXED.items():
    must(c["title"] == chapter(n)["title"], f"the course index title of chapter {n} differs from the manuscript")
for n, c in TAUGHT.items():
    stamps = re.findall(r"(?<![\d/])(\d\d?)/(\d\d?)(?![\d/])", c["dates"])
    must(bool(stamps), f"chapter {n} dates do not start with a class date")
    must(min((int(m), int(d)) for m, d in stamps) == tuple(int(x) for x in stamps[0]),
         f"chapter {n}: the first date in {c['dates']!r} is not the earliest")
# 2026-12-02, in the learner's words of that day: the class got to page 36 of the deck, the end of session 12.
# So chapter 11 is taught up to session 12; its session 13 and chapter 12 (sessions 14 and 15) have no class day.
LAST_SLOTS = CIDX["days"][-1]["slots"]
must(len(LAST_SLOTS) == 1 and len(LAST_SLOTS[0]["refs"]) == 1, "the last class day is no longer one slot with one deck")
LAST_REF = LAST_SLOTS[0]["refs"][0]
must(LAST_REF["deck"] == "slampid" and LAST_REF["until"] == 36 and [c["n"] for c in LAST_REF["chips"]] == [11, 12]
     and all(c["study"]["page"] == "ch11" for c in LAST_REF["chips"]), "the record of 2026-12-02 changed")
must("12차시 부록 B 용어 정리까지" in LAST_SLOTS[0]["text"] and "13차시부터 15차시까지는 이날 배우지 않았습니다" in LAST_SLOTS[0]["text"],
     "the text of 2026-12-02 no longer gives the learner's record")
must(INDEXED[11]["dates"].startswith("12/2(11~12차시)") and "13차시는 수업 기록이 아직 없습니다" in INDEXED[11]["dates"],
     "chapter 11 is no longer dated 12/2 for sessions 11 and 12 only")
must(INDEXED[12]["dates"].startswith("수업 기록이 아직 없습니다"), "chapter 12 now has a class record; rewrite the lead")


def first_day(n):
    """The first class date the course index gives for chapter n, as MM/DD."""
    return re.match(CLASS_DATE, TAUGHT[n]["dates"]).group(0)


d3, drills3, mods3 = practice("src/03-kinematics")
topics3 = sections(3)
must(len(topics3) == 10 and topics3[7] == "관절 한계와 여유 자유도" and topics3[8] == "MuJoCo로 검산하기"
     and topics3[9] == "실습: 손끝으로 그림 그리기", "chapter 3 sections 3.8 to 3.10 changed")
must(has_head(3, "3.5 야코비안") and "미분한 것" in section_text(3, 5), "3.5 changed")
must(has_head(3, "3.11 정리와"), "3.11 is no longer the chapter summary")
course_chapters.append({
    "n": 3, "title": chapter(3)["title"], "dir": "src/03-kinematics",
    "files": span(drills3).format(len(mods3)), "modules": mods3, "topics": topics3,
    "must": [{"file": f, "opt": "", "what": what} for f, _, what in DAY2_EXAMPLES],
    "need": ["삼각 함수와 2장의 동차 변환", "행렬 곱과 역행렬", "미분의 뜻(작게 바꾸고 변화량 나누기)"],
    "fit": "수학 순서 3번(미적분과 자코비안). 손끝 위치를 관절 각도로 미분한 행렬이 3.5절의 야코비안입니다.",
    "tip": "2일차 슬라이드는 6차시부터 8차시까지 3장 전체를, 9차시와 10차시에 4장을 잡았습니다. "
           "수업 정리 문서에 따르면 11/17 오후에 2일차 교안을 마무리했습니다. "
           "아래 자습 페이지 '손끝과 관절 사이'에서 3.1절부터 3.10절까지 절마다 다시 봅니다.",
    "check": "내 PC의 b13_velocity.py는 '간격 = 0.001' 뒤에 '# 1hz' 주석이 붙어 있습니다. "
             "0.001초 간격은 1초에 1000번이므로 1kHz입니다. 이 줄은 0.001초 동안만 실제로 움직여 보고 거리를 나눠 속도를 잰다는 뜻입니다.",
})
for c in course_chapters:
    c["day"] = 2 if c["n"] == 3 else 1
for c in course_chapters:
    for mfile in c["must"]:
        must(os.path.isfile(os.path.join(ROB, c["dir"], mfile["file"])), "missing " + mfile["file"])

# ---------------------------------------------------------------- book map
must(has_head(3, "3.5 야코비안"), "chapter 3 has no Jacobian section")
must(has_head(14, "14.1 차동 구동"), "chapter 14 has no differential-drive section")
must(has_head(13, "13.2 격자 위에서 길 찾기") and has_head(13, "13.5 경로 다듬기와 시간 매기기"), "chapter 13 headings changed")
for word in ("BFS", "다익스트라", "A*", "deque", "heapq", "사다리꼴"):
    must(count(13, word) > 0, f"chapter 13 no longer mentions {word}")
must("칼만" in chapter(8)["title"] and "PID" in chapter(12)["title"] and "MPC" in chapter(16)["title"], "titles changed")
must("ROS 2" in chapter(5)["title"] and "SLAM" in chapter(11)["title"] and "강화 학습" in chapter(17)["title"], "titles changed")
must(count(16, "LQR") > 0 and count(3, "DH") > 0, "chapter 16 or 3 keywords changed")
must(total("재귀") == 0, "the manuscript now mentions 재귀; rewrite the note")
must(total("라그랑주") == 0 and total("sympy") == 0, "the manuscript now mentions 라그랑주 or sympy; rewrite the note")

template = read(os.path.join(HERE, "page.template.html"))
for k, label in enumerate(("선형대수", "삼각법과 회전", "미적분과 자코비안", "미분방정식과 제어", "확률과 추정", "최적화"), 1):
    must(f'<span class="sn">{k}</span><p>{label}</p>' in template, f"robot tab math order no longer has {k} {label}")
must("미뤄도 된다고 한 것은" in template and "LQR" in template, "robot tab no longer says LQR can wait")
for track in ("<td>ROS 2와 리눅스</td>", "<td>로봇 알고리즘</td>"):
    must(track in template, "robot tab track changed: " + track)
ladder = json.load(open(os.path.join(HERE, "ladder.json"), encoding="utf-8"))["stages"]
must(ladder[7]["title"] == "BFS와 DFS" and ladder[9]["title"].startswith("힙"), "ladder steps 7 and 9 changed")
must("미분한 것" in section_text(3, 5), "3.5 no longer says the Jacobian formula is a derivative")

FIT = {
    1: "수업 1일차. 열린 고리와 닫힌 고리, 제어 주기입니다.",
    2: "수업 1일차. 수학 순서 1번(선형대수)과 2번(삼각법과 회전)입니다.",
    3: "수업 2일차. 수학 순서 3번(미적분과 자코비안)의 야코비안(3.5절). 강의 코드 lec2_kinematics, lec7_jacobian, lec19_3D_manipulator.",
    5: "ROS 2와 리눅스 줄기.",
    8: "수학 순서 5번(확률과 추정). 강의 코드 lec15_observability.",
    11: "로봇 알고리즘 줄기의 SLAM.",
    12: "수학 순서 4번(미분방정식과 제어). 강의 코드 lec12_feedback_linearization.",
    13: "사다리 7단계(BFS)와 9단계(힙). 원고에 BFS, 다익스트라, A*와 함께 deque, heapq가 나옵니다.",
    14: "차동 구동(14.1절). 강의 코드 lec3_dd_mobile_robot.",
    16: "수학 순서 6번(최적화). 강의 코드 lec13_linear_control, advanced_mpc.",
    17: "강의 코드 rl_simple_pendulum.",
}
# A chapter is marked as taught with its first class date from the course index (chapters 1 to 11 by 2026-12-02;
# chapter 11 up to session 12).
book_rows = [{"n": b["n"], "title": b["title"], "taught": b["n"] in TAUGHT,
              "first_day": first_day(b["n"]) if b["n"] in TAUGHT else "", "fit": FIT.get(b["n"], "")} for b in book]
book_note = (
    f"장 제목과 절 제목은 {CACHE_ASOF}에 GitHub의 3권 원고에서 읽었습니다. "
    f"13장 원고에는 BFS가 {count(13, 'BFS')}번, deque가 {count(13, 'deque')}번, heapq가 {count(13, 'heapq')}번 나옵니다. "
    "21개 장 원고 어디에도 '재귀'라는 낱말은 없습니다. "
    f"수업 날짜는 {short_date(SUMMARY_LAST)}까지 수업 저장소의 수업 정리 문서({SUMMARY_REL})를 따랐고, "
    f"{short_date(AFTER_SUMMARY[0]['date'])}부터는 수업 색인에 옮겨 둔 내 진도 기록을 따랐습니다. 표에는 그 장을 처음 배운 날을 적었습니다."
)

# ---------------------------------------------------------------- lecture code repository
readme = read(os.path.join(LEC, "README.md"))
must("Pranav Bhounsule" in readme, "README no longer credits Pranav Bhounsule")
must("Version greater than 3.8.0" in readme and "pip install numpy sympy scipy control matplotlib" in readme, "README setup changed")
must("Lecture 16 - 3D rotations" in readme and "Lecture 17 - 3D dynamics" in readme, "README lecture 16/17 lines changed")
must(os.path.isdir(os.path.join(LEC, "lec16_3D_dynamics")) and os.path.isdir(os.path.join(LEC, "lec17_3D_rotations")), "lec16/lec17 folders changed")
must(os.path.isfile(os.path.join(LEC, "lec16_3D_dynamics", "sim_falling_block.py")), "lec16 files changed")
must(os.path.isfile(os.path.join(LEC, "lec17_3D_rotations", "main_commutativity.py")), "lec17 files changed")

STD = set(sys.stdlib_module_names)
SKIP = {"images", "geogebra"}
folders = sorted(d for d in os.listdir(LEC) if os.path.isdir(os.path.join(LEC, d)) and not d.startswith(".") and d not in SKIP)


def scan(folder):
    """Python files, files that call plt.show, parse failures and third-party imports of one folder."""
    root = os.path.join(LEC, folder)
    local, files = set(), []
    for base, dirs, names in os.walk(root):
        local.update(dirs)
        for f in names:
            if f.endswith(".py"):
                local.add(f[:-3])
                files.append(os.path.join(base, f))
            elif f.endswith((".pyx", ".pxd")):
                local.add(f.rsplit(".", 1)[0])
    third, bad, shows, blocks = set(), 0, 0, 0
    for p in files:
        src = open(p, encoding="utf-8", errors="replace").read()
        try:
            import warnings
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                tree = ast.parse(src)
        except SyntaxError:
            bad += 1
            continue
        for node in ast.walk(tree):
            mods = []
            if isinstance(node, ast.Import):
                mods = [a.name.split(".")[0] for a in node.names]
            elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
                mods = [node.module.split(".")[0]]
            third.update(m for m in mods if m not in STD and m not in local)
        # real plt.show(...) calls; one without block=False waits until the figure window is closed
        calls = [c for c in ast.walk(tree) if isinstance(c, ast.Call) and isinstance(c.func, ast.Attribute)
                 and c.func.attr == "show" and isinstance(c.func.value, ast.Name) and c.func.value.id == "plt"]
        shows += bool(calls)
        blocks += any(not any(k.arg == "block" and isinstance(k.value, ast.Constant) and k.value.value is False
                              for k in c.keywords) for c in calls)
    return {"py": len(files), "bad": bad, "shows": shows, "blocks": blocks, "third": third}


info = {f: scan(f) for f in folders}
n_py = sum(v["py"] for v in info.values())
n_show = sum(v["shows"] for v in info.values())
n_block = sum(v["blocks"] for v in info.values())
must(all(info[f]["py"] > 0 for f in folders), "a lecture folder has no Python file; rewrite the folder count sentence")
skipped_py = sum(1 for s in SKIP for _, _, ns in os.walk(os.path.join(LEC, s)) for n in ns if n.endswith(".py"))
must(skipped_py == 0, "images or geogebra now holds Python files")
must(not any(f.endswith(".py") for f in os.listdir(LEC)), "the lecture repository root now holds Python files")
all_third = sorted(set().union(*(v["third"] for v in info.values())) | {"numpy", "sympy", "scipy", "control", "matplotlib", "mujoco"})
found = run_venv(
    "import importlib.util as u\nnames = " + repr(all_third) + "\n"
    "print(' '.join(n for n in names if u.find_spec(n)))").split()
have = set(found)
must({"numpy", "scipy", "matplotlib", "mujoco", "torch"} <= have, "robotics venv lost a base package")
must("sympy" in have and "control" not in have, "the course environment's sympy or control changed; rewrite the setup text")
BASIC = {"numpy", "scipy", "matplotlib"}
must(BASIC <= have, "robotics venv lost numpy, scipy or matplotlib")
basic = [f for f in folders if info[f]["py"] and not info[f]["bad"] and info[f]["third"] and info[f]["third"] <= BASIC]


def item(folder, title, bookref, tip):
    must(folder in info, "lecture folder missing: " + folder)
    extra = sorted(info[folder]["third"] - have)
    return {"dir": folder, "title": title, "py": info[folder]["py"], "book": bookref,
            "extra": extra, "tip": tip}


must("def rot_mat(theta)" in read(os.path.join(LEC, "lec1_python_basics", "matrix.py")), "lec1 matrix.py changed")
must("def 회전2d(각도_도" in read(os.path.join(d2, "b03_rot2d.py")), "b03_rot2d changed")
fwd = read(os.path.join(LEC, "lec2_kinematics", "manipulator_forward.py"))
must("H_01 @ H_12 @ Q2" in fwd and "input('theta1 : ')" in fwd, "lec2 manipulator_forward changed")
comm = read(os.path.join(LEC, "lec17_3D_rotations", "main_commutativity.py"))
must("R = R_x @ R_y" in comm and "R = R_y @ R_x" in comm and "sympy" not in comm, "lec17 main_commutativity changed")
for f in ("cubic_numeric.py", "quintic_numeric.py"):
    must(os.path.isfile(os.path.join(LEC, "lec11_traj_generation", f)), "lec11 files changed")
dh = read(os.path.join(LEC, "lec19_3D_manipulator", "DH_to_Homogeneous.py"))
must("theta, d, a, alpha = sy.symbols" in dh and "H = H_z_theta * H_z_d * H_x_a * H_x_alpha" in dh, "lec19 DH file changed")
ddfk = read(os.path.join(LEC, "lec3_dd_mobile_robot", "diff_drive_fk.py"))
must("def euler_integration(tspan, z0, u)" in ddfk and "v, omega = u" in ddfk and "phidot_r" in ddfk, "lec3 diff_drive_fk changed")
must(has_head(2, "2.2 평면에서 돌리기") and has_head(2, "2.3 3차원에서 돌리기") and has_head(2, "2.4 오일러 각"), "chapter 2 headings changed")
must(has_head(2, "2.8 동차 변환") and has_head(3, "3.2 2링크 팔의 순기구학") and has_head(8, "8.3 1차원 칼만 필터"), "chapter 2, 3 or 8 headings changed")
s132 = section_text(13, 2)
must("deque([시작])" in s132 and "heapq.heappop" in s132 and "다익스트라" in s132 and "A*" in s132,
     "13.2 no longer implements grid search with deque and heapq")
t13 = chapter(13)["text"]
must("사다리꼴" in t13[t13.index("## 13.5 "):t13.index("## 13.6 ")], "chapter 13.5 no longer uses the trapezoid profile")
must(os.path.isdir(os.path.join(LEC, "lec12_feedback_linearization", "3a_pendulum_pd")), "lec12 folders changed")
pd1 = read(os.path.join(LEC, "lec12_feedback_linearization", "3a_pendulum_pd", "onelink_main.py"))
must("kp" in pd1 and "kd" in pd1, "lec12 3a_pendulum_pd no longer uses PD gains")
must("from spring import spring" in read(os.path.join(LEC, "advanced_mpc", "spring_damper_mpc.py")), "spring_damper_mpc changed")
must(os.path.isfile(os.path.join(LEC, "lec19_3D_manipulator", "DH_to_Homogeneous.py")), "lec19 files changed")
must(os.path.isfile(os.path.join(LEC, "lec13_linear_control", "twolink_lqr.py")), "lec13 files changed")
must(os.path.isfile(os.path.join(LEC, "lec15_observability", "spring_mass_lqe_sim.py")), "lec15 files changed")
must(os.path.isfile(os.path.join(LEC, "advanced_mpc", "spring_damper_mpc.py")), "advanced_mpc files changed")
must(os.path.isfile(os.path.join(LEC, "lec3_dd_mobile_robot", "diff_drive_fk.py")), "lec3 files changed")
for line in ("Lecture 2 - Homogeneous Matrix and Forward Kinematics", "Lecture 3 - Differential Drive robot's FK and IK",
             "Lecture 7 - About Jacobian", "Lecture 11 - Trajectory generation", "Lecture 12 - Control (Feedback Linearization)",
             "Lecture 13 - Control (Linear Control)", "Lecture 15 - Observability and Controllability",
             "Lecture 19 - 3D manipulator modeling and Inverse Kinematics", "Linear MPC with Spring Mass Damper",
             "Reinforcement Learning - Simple Pendulum", "learn how Kalman Filter works", "based on LQR"):
    must(line in readme, "README line changed: " + line)

must(all(d in TAUGHT[8]["dates"] for d in ("11/25", "11/26")) and "칼만" in chapter(8)["title"],
     "chapter 8 (Kalman filter) is no longer dated 11/25 and 11/26")
groups = [
    {"when": "지금", "note": "수업 1일차에 배운 2장의 회전과 동차 변환, 2일차에 배운 3장의 기구학, "
                           "11/25와 11/26에 배운 8장의 칼만 필터가 나오는 폴더입니다.", "items": [
        item("lec1_python_basics", "파이썬 기초: 그래프, 애니메이션, 행렬", "3권 2장 2.2절",
             "matrix.py의 rot_mat은 수업 b03_rot2d.py의 회전2d와 같은 2×2 회전 행렬입니다. rot_mat은 라디안을, 회전2d는 도를 받습니다."),
        item("lec2_kinematics", "동차 변환 행렬과 순기구학", "3권 2장 2.8절, 3장 3.2절",
             "manipulator_forward.py는 링크 두 개짜리 팔의 끝점을 동차 변환 두 개의 곱으로 구합니다. 실행하면 theta1과 theta2를 입력하라고 묻습니다. "
             "수업 b18_homogeneous.py와 b19_chain.py 다음에 읽습니다."),
        item("lec17_3D_rotations", "3차원 회전과 오일러 각", "3권 2장 2.3절, 2.4절",
             "main_commutativity.py는 x축 회전과 y축 회전의 순서를 바꿔 비교합니다. 수업 b08_order.py와 같은 주제이고, 이 파일이 쓰는 외부 패키지는 numpy와 matplotlib뿐입니다."),
        item("lec7_jacobian", "야코비안과 쓰임새", "3권 3장 3.5절",
             "수업 2일차 3.5절 다음에 엽니다. 손끝 위치를 관절 각도로 미분한 행렬이 야코비안입니다."),
        item("lec19_3D_manipulator", "3차원 매니퓰레이터와 역기구학", "3권 3장, 15장",
             "DH_to_Homogeneous.py부터 봅니다. DH 값 네 개(theta, d, a, alpha)로 만든 행렬 네 개를 곱해 동차 변환 하나를 만듭니다."),
        item("lec15_observability", "관측 가능성과 칼만 필터", "3권 8장",
             "8장의 1차원 칼만 필터를 손으로 한 번 돌려 본 뒤에 엽니다."),
    ]},
    {"when": "과정 진도에 맞춰", "note": "수업이 해당 장에 닿았을 때 엽니다.", "items": [
        item("lec12_feedback_linearization", "PD 제어와 피드백 선형화", "3권 12장",
             "3a_pendulum_pd 폴더의 진자 PD 제어부터 봅니다. 수업 1장의 닫힌 고리가 여기로 이어집니다."),
        item("lec11_traj_generation", "궤적 생성: 3차와 5차 다항식", "3권 13장 13.5절",
             "3권 13.5절은 경로에 시간을 매길 때 사다리꼴 속도를 씁니다. 이 폴더에는 3차와 5차 다항식으로 궤적을 만드는 "
             "cubic_numeric.py, quintic_numeric.py가 있습니다. 같은 문제의 다른 풀이로 비교합니다."),
        item("lec3_dd_mobile_robot", "차동 구동 로봇의 순기구학과 역기구학", "3권 14장 14.1절",
             "diff_drive_fk.py는 속도 v와 회전 속도 omega를 받아 로봇의 위치와 방향을 한 걸음씩 적분합니다. 두 바퀴 속도와의 관계식은 주석에 있습니다."),
        item("lec13_linear_control", "선형 제어: LQR", "3권 16장",
             "16장에서 LQR을 읽은 뒤에 엽니다. 로봇까지 탭에 요약한 수학 순서 글은 LQR을 미뤄도 된다고 했습니다."),
        item("advanced_mpc", "선형 MPC", "3권 16장",
             "spring_damper_mpc.py의 스프링과 댐퍼 예제부터 봅니다."),
        item("rl_simple_pendulum", "강화 학습: 단진자", "3권 17장",
             "PyTorch는 수업 환경에 있고, 강화 학습 라이브러리는 따로 설치해야 합니다. 17장을 배운 뒤에 엽니다."),
    ]},
]
listed = [it["dir"] for g in groups for it in g["items"]]
must(len(set(listed)) == len(listed), "a lecture folder is listed twice")
later = [f for f in folders if f not in listed]
n_later_sympy = sum("sympy" in info[f]["third"] for f in later)
must(n_later_sympy * 2 > len(later), "fewer than half of the later folders use sympy; rewrite the later note")
must("pytorch" not in have, "unexpected module name")
must("torch" in info["rl_simple_pendulum"]["third"], "rl_simple_pendulum no longer imports torch")
must(info["rl_simple_pendulum"]["third"] - have, "rl_simple_pendulum needs no extra package any more; rewrite its tip")

lecture = {
    "repo": LEC,
    "lead": [
        "Road Balance의 '모두의 로보틱스' 강의 코드입니다. 내 PC의 robotics_python 폴더에 받아 두었습니다.",
        "README는 원자료가 Pranav Bhounsule의 로보틱스 강의라고 밝힙니다.",
        f"파이썬 파일이 없는 images, geogebra 폴더를 빼면 폴더 {len(folders)}개에 파이썬 파일 {n_py}개가 있습니다.",
    ],
    "links": [
        {"label": "모두의 로보틱스 강의 안내", "url": "https://roadbalance.teachable.com/p/5cee42"},
        {"label": "강의 코드 저장소 (GitHub)", "url": "https://github.com/kimsooyoung/robotics_python"},
    ],
    "setup": [
        "README가 적은 준비물은 3.8.0보다 높은 버전의 Python과 numpy, sympy, scipy, control, matplotlib입니다.",
        f"수업 저장소가 정한 패키지 목록(pyproject.toml)은 {', '.join(PROJECT_DEPS)}입니다. "
        f"sympy는 그 목록에 없지만 torch가 필요로 해서 uv.lock에 들어 있고, control은 두 파일 어디에도 없습니다({ASOF} 확인).",
        "numpy, scipy, matplotlib만 쓰는 폴더는 " + ", ".join(basic) + "입니다. import 문으로 판단했고 실행해 보지는 않았습니다.",
        "강의 코드를 돌릴 때는 robotics_python 폴더에 가상환경을 따로 만들고 필요한 패키지를 설치합니다. 수업 환경은 그대로 둡니다.",
        f"파이썬 파일 {n_py}개 가운데 {n_show}개가 plt.show를 부릅니다. 그중 {n_block}개는 block=False 없이 부르므로 "
        "그림 창을 닫아야 다음 줄로 넘어갑니다.",
    ],
    "groups": groups,
    "later": {
        "dirs": later,
        "why": "폴더 이름과 import 문으로 보면 동역학, 보행 로봇, 최적 제어가 대부분입니다. "
               f"이 {len(later)}개 폴더 가운데 {n_later_sympy}개가 sympy를 씁니다. 3권 원고에는 '라그랑주'와 'sympy'라는 낱말이 없습니다. "
               "수학 순서 4번(미분방정식과 제어)을 지난 뒤에 봅니다.",
    },
    "checks": [
        "README의 강의 목록은 16번을 3차원 회전, 17번을 3차원 동역학으로 적었습니다. 폴더 이름은 lec16_3D_dynamics, lec17_3D_rotations로 반대입니다. "
        "파일 이름을 보면 폴더 이름이 내용과 맞습니다.",
    ],
}

# ---------------------------------------------------------------- Modern Robotics (companion textbook)
def page_text(name):
    """Visible text of a cached Modern Robotics page, with tags removed and whitespace collapsed."""
    path = os.path.join(MR, name)
    must(os.path.isfile(path), f"missing {path}; run: python gen_robotics.py --fetch")
    raw = open(path, encoding="utf-8", errors="replace").read()
    raw = re.sub(r"<(script|style)\b.*?</\1>", " ", raw, flags=re.S)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", raw)))


hades, mrsite = page_text("hades.html"), page_text("site.html")
must("Kevin M. Lynch and Frank C. Park, Cambridge University Press, 2017" in hades, "textbook home page citation changed")
must("free preprint version" in hades and "Practice exercises" in hades and "Linear Algebra Review" in hades, "textbook home page offers changed")
must("The Korean translation by acorn Publishing Korea" in hades, "textbook home page no longer mentions the Korean translation")
must("Appendix C. Denavit-Hartenberg Parameters" in hades, "textbook home page no longer lists appendix C")
must("Video Supplements for Modern Robotics" in mrsite, "supplements page title changed")
MR_TITLES = {3: "Rigid-Body Motions", 4: "Forward Kinematics", 5: "Velocity Kinematics and Statics", 6: "Inverse Kinematics",
             8: "Dynamics of Open Chains", 9: "Trajectory Generation", 10: "Motion Planning", 11: "Robot Control",
             12: "Grasping and Manipulation", 13: "Wheeled Mobile Robots"}
for n, t in MR_TITLES.items():
    must(f"Chapter {n} {t}" in mrsite, f"supplements page no longer lists Chapter {n} {t}")
must("Chapter 2 Configuration Space" in mrsite and "Chapter 14" not in mrsite, "supplements page chapter range changed")
for video in ("3.2.1. Rotation Matrices", "3.3.1. Homogeneous Transformation Matrices",
              "4.1.1. Product of Exponentials Formula in the Space Frame",
              "4.1.2. Product of Exponentials Formula in the End-Effector Frame"):
    must(video in mrsite, "supplements page no longer lists video " + video)
must("### DH 파라미터라는 관례" in chapter(3)["text"] and has_head(3, "3.3 일반 순기구학: 관절마다 곱해 나가기"), "chapter 3 DH section changed")
s33 = section_text(3, 3)
must("### DH 파라미터라는 관례" in s33 and "1955년의 관례" in s33, "the DH passage left 3.3 or no longer calls DH a 1955 convention")
must("T = np.eye(4)" in s33 and "T[:3, :3] = R" in s33 and " @ " in s33, "3.3 no longer multiplies 4x4 transforms")
must("3.2.1. Rotation Matrices (Part 1 of 2)" in mrsite and "3.2.1. Rotation Matrices (Part 2 of 2)" in mrsite, "3.2.1 is no longer two videos")
mr4 = mrsite[mrsite.index("Chapter 4 Autoplay"):mrsite.index("Chapter 5 Autoplay")]
must("Product of Exponentials" in mr4 and "Denavit" not in mr4, "chapter 4 video titles changed")
must("Lecture 4 - Equations of motion" in readme and "Lecture 6 - Dynamics based Double pendulum" in readme, "README lecture 4 and 6 lines changed")


def mr(*chapters):
    return ", ".join(f"{n}장 {MR_TITLES[n]}" for n in chapters)


def vol3(n):
    return f"3권 {n}장 {chapter(n)['title'].split(':')[0]}"


companion = {
    "title": "Modern Robotics",
    "lead": [
        "Kevin M. Lynch와 Frank C. Park의 교재 'Modern Robotics: Mechanics, Planning, and Control'(Cambridge University Press, 2017)입니다.",
        "교재 홈페이지에 무료 preprint와 연습 문제, 선형대수 복습 자료가 있습니다. 한국어 번역판(acorn Publishing Korea)이 있다는 안내도 있습니다.",
        "영상 보충 사이트는 2장부터 13장까지 장별로 강의 영상을 모아 두었습니다.",
        "3권에서 코드로 본 주제를 다른 교재의 설명과 영상으로 다시 볼 때 씁니다. 수업 진도와 같은 주제의 장만 골라 봅니다.",
    ],
    "links": [
        {"label": "교재 홈페이지 (무료 preprint)", "url": MR_HOME},
        {"label": "장별 영상 보충 사이트", "url": MR_SITE},
        {"label": "강의 영상 전체 재생목록", "url": MR_PLAYLIST},
    ],
    # taught: the volume-3 chapter of the row has been taught (course index); the dynamics row has no chapter.
    "rows": [
        {"book": vol3(2), "mr": mr(3), "taught": 2 in TAUGHT},
        {"book": vol3(3), "mr": mr(4, 5, 6), "taught": 3 in TAUGHT},
        {"book": vol3(12), "mr": mr(11), "taught": 12 in TAUGHT},
        {"book": vol3(13), "mr": mr(10, 9), "taught": 13 in TAUGHT},
        {"book": vol3(14), "mr": mr(13), "taught": 14 in TAUGHT},
        {"book": vol3(15), "mr": mr(12), "taught": 15 in TAUGHT},
        {"book": "운동 방정식 세우기 (강의 코드 lec4_dynamics, lec6_db_pendulum. 3권 원고에는 '라그랑주'라는 낱말이 없습니다)",
         "mr": mr(8), "taught": False},
    ],
    "tip": "수업 1일차와 같은 주제의 영상은 3.2.1 Rotation Matrices(두 편)와 3.3.1 Homogeneous Transformation Matrices입니다. "
           "2일차와 같은 주제의 영상은 4.1.1과 4.1.2(순기구학), 5.1.1 Space Jacobian, 5.3 Singularities, "
           "6.2 Numerical Inverse Kinematics(두 편)입니다.",
    "note": f"교재 홈페이지와 영상 보충 사이트에 적힌 장 제목과 영상 제목만 {CACHE_ASOF}에 확인했습니다. "
            "Modern Robotics 본문은 읽지 않았고, 제목이 같은 주제를 가리키는 장끼리 맞대었습니다.",
    "check": "Modern Robotics 4장(Forward Kinematics)의 영상 제목은 지수 곱(Product of Exponentials) 공식입니다(4.1.1, 4.1.2). "
             "DH 파라미터는 부록 C의 제목(Denavit-Hartenberg Parameters)으로 나옵니다. "
             "3권 3장은 3.3절에서 관절마다 4×4 변환 행렬을 곱해 나가고, 같은 절에서 DH 파라미터를 1955년의 관례로 소개합니다. "
             "Modern Robotics 본문은 읽지 않았으므로 두 교재의 풀이가 어떻게 다른지는 확인하지 못했습니다.",
}
for row in companion["rows"][:6]:
    must(re.match(r"3권 \d+장 \S", row["book"]) is not None, "companion row title is empty")
for video in ("5.1.1. Space Jacobian", "5.3. Singularities", "6.2. Numerical Inverse Kinematics (Part 1 of 2)",
              "6.2. Numerical Inverse Kinematics (Part 2 of 2)"):
    must(video in mrsite, "supplements page no longer lists video " + video)
must(os.path.isdir(os.path.join(LEC, "lec4_dynamics")) and os.path.isdir(os.path.join(LEC, "lec6_db_pendulum")), "lec4 or lec6 folder changed")

# ---------------------------------------------------------------- the site "로봇 수업 자습서" (site/pages.json)
# Since 2026-11-27 the course index and the study pages are one artifact, the site. This page stays its own
# artifact (it keeps the learner's saved progress), so it reaches the site's pages through the main page's deep
# links: <site url>#<key> opens that page of the site.
RPUB = os.path.join(HERE, "..", "robotics", "published.json")
rpub = json.load(open(RPUB, encoding="utf-8"))
gpub = json.load(open(os.path.join(HERE, "published.json"), encoding="utf-8"))
SITE = os.path.join(HERE, "..", "site")
spages = json.load(open(os.path.join(SITE, "pages.json"), encoding="utf-8"))
SITE_URL = spages["site"]["url"]
PK = {p["key"]: p for p in spages["pages"]}
must(SITE_URL == rpub["index"]["url"] and spages["site"]["title"] == rpub["index"]["title"],
     "site/pages.json and robotics/published.json disagree on the site")
must(spages["site"]["main"] == "index" and PK["index"]["url"] == SITE_URL, "the course index is no longer the site's main page")
must(PK["guide"].get("separate") and PK["guide"]["url"] == gpub["guide_url"], "site/pages.json no longer keeps this page separate")
# The pages the study card lists: the main page, the chapter pages (with the page that works one example of 10.6),
# the team-project page, the reference pages and the copy of the class code lab.
CHAPTER_PAGE = {3: "day2", 4: "ch4", 5: "ch5", 6: "ch6", 7: "ch7", 8: "ch8", 9: "ch9", 10: "ch10", 11: "ch11", 12: "ch12"}
LAB_CHAPTERS = [3, 4, 5, 6, 7]      # chapter pages that carry class-code-lab blocks
STUDY_KEYS = (["index"] + [CHAPTER_PAGE[n] for n in range(3, 11)] + ["depth", "ch11", "ch12"]
              + ["team", "wiki", "materials", "linalg", "labcopy"])
SITE_HTML = {}
for key in STUDY_KEYS:
    p = PK[key]
    must(p.get("joined") and p.get("site_path") and not p.get("separate") and not p.get("link_only"),
         f"{key} is not a page of the site")
    # A page that was never an artifact of its own has no url in published.json: its url is the site's deep link.
    must(p["url"] == rpub[key].get("url", SITE_URL + "#" + key) and rpub[key].get("site_path", "index.html") == p["site_path"],
         f"site/pages.json and robotics/published.json disagree on {key}")
    must(gpub.get("solutions") not in (p["url"], SITE_URL), "a site link points at the answer-key page")
    SITE_HTML[key] = read(os.path.join(SITE, "out", p["site_path"]))
must([k for k, p in PK.items() if p["group"] == "장별 자습"]
     == [CHAPTER_PAGE[n] for n in range(3, 11)] + ["depth", "ch11", "ch12"],
     "the site's chapter pages are no longer chapters 3 to 12 with the 10.6 page after chapter 10")
for n, key in CHAPTER_PAGE.items():
    must(key in INDEXED[n]["study"], f"the course index no longer names {key} as the study page of chapter {n}")
must("depth" in INDEXED[10]["study"] and "10.6" in PK["depth"]["panel"], "the 10.6 page is no longer a study page of chapter 10")


def site_link(key):
    """The main page's deep link to a page of the site, opened in a new tab from this page."""
    return SITE_URL if key == spages["site"]["main"] else SITE_URL + "#" + key


# Chapter 3 page: the card's tip says it walks 3.1 to 3.10 section by section.
must(PK["day2"]["title"] == "손끝과 관절 사이", "the chapter-3 page title changed")
for sid in ("s31", "s32", "s33", "s34", "s35", "s36", "s37", "s38", "s39", "s310"):
    must(f'<h2 id="{sid}"' in SITE_HTML["day2"], f"the chapter-3 page has no section {sid}")
must('<h2 id="s311"' not in SITE_HTML["day2"], "the chapter-3 page now has 3.11; rewrite the card tip")
# Reference pages: the page list's summaries (shown below) say eight Wikipedia articles and the materials folder.
must("<title>기구학 위키 여덟 편</title>" in SITE_HTML["wiki"], "wiki page title changed")
must(len(set(re.findall(r"en\.wikipedia\.org/wiki/([^\"'#<\s]+)", SITE_HTML["wiki"]))) >= 8,
     "wiki page no longer cites eight English Wikipedia articles")
must("여덟 편" in PK["wiki"]["summary"], "the wiki summary changed")
must("<title>변환 행렬 자료실</title>" in SITE_HTML["materials"] and "docs/materials" in SITE_HTML["materials"], "materials page changed")

# Lab blocks: every example of chapters 3 to 7 has a block item that shows the class run. The pages of chapters
# 8 to 12 have no blocks yet (the lab kit was made from the lab copy of 2026-11-25).
lab_counts = {}
for n, key in CHAPTER_PAGE.items():
    page = SITE_HTML[key]
    blocks, items = page.count('<div class="lab-block'), page.count('class="lab-item"')
    if n in LAB_CHAPTERS:
        must(blocks > 0 and items > 0 and "강의 코드 실험실" in page and "강의실 실행" in page, f"{key} has no lab blocks")
        must(items == INDEXED[n]["lab"]["count"], f"{key} has {items} lab examples, the course index {INDEXED[n]['lab']['count']}")
        lab_counts[n] = (blocks, items)
    else:
        must(blocks == 0 and items == 0, f"{key} now has lab blocks; rewrite the lab sentence of the study card")
must("zip" in PK["labcopy"]["summary"], "the lab copy page is no longer opened with the zip file; rewrite the lab sentence")
n_scenes = sum(SITE_HTML[k].count('class="lab-scene"') for k in CHAPTER_PAGE.values())
n_replay_pages = sum("3D 재생(replay)" in SITE_HTML[k] for k in CHAPTER_PAGE.values())
must(n_scenes == 3 and SITE_HTML["day2"].count('class="lab-scene"') == 1 and SITE_HTML["ch4"].count('class="lab-scene"') == 2,
     "the live scenes are no longer one in chapter 3 and two in chapter 4")
must(n_replay_pages >= 3, "fewer chapter pages show replays")

CARD_CHAPTERS = [c["n"] for c in course_chapters]
study_rows = []
for n in range(1, 13):
    c = INDEXED[n]
    keys = [k for k in c["study"] if k in STUDY_KEYS]
    must(all(k in STUDY_KEYS or k == "guide" for k in c["study"]), f"chapter {n} names an unknown study page: {c['study']}")
    blocks, items = lab_counts.get(n, (0, 0))
    study_rows.append({
        "n": n, "title": chapter(n)["title"].split(":")[0], "dates": c["dates"],
        "links": [{"label": PK[k].get("panel") or PK[k]["title"], "url": site_link(k)} for k in keys],
        "card": n in CARD_CHAPTERS, "blocks": blocks, "examples": items,
    })
must([r["n"] for r in study_rows if not r["links"] and not r["card"]] == [], "a chapter has neither a study page nor a card")
must([r["n"] for r in study_rows if not r["links"]] == [1], "only chapter 1 should have a card and no study page")

EN_DIR = "self-study/robotics/en"
EN_ABS = os.path.join(HERE, "..", "robotics", "en")
must(os.path.isdir(os.path.join(EN_ABS, "03-kinematics")) and os.path.isfile(os.path.join(EN_ABS, "03-kinematics", "b22_redundant.py")),
     "English code folder no longer holds 03-kinematics/b22_redundant.py")
must(os.path.isfile(os.path.join(EN_ABS, "02-frames-rotations", "b20_frames_plot.py")), "English b20_frames_plot.py missing")
n_en3 = len([f for f in os.listdir(os.path.join(EN_ABS, "03-kinematics")) if re.match(r"b\d\d_.+\.py$", f)])
must(n_en3 == len(drills3), f"English chapter-3 folder has {n_en3} examples, the course folder {len(drills3)}")
EN_FOLDERS = sorted(d for d in os.listdir(EN_ABS) if re.match(r"\d\d-", d) and os.path.isdir(os.path.join(EN_ABS, d)))
must(EN_FOLDERS == SLUGS[1:12], f"English code folders changed: {EN_FOLDERS}")
must([f for f in sorted(os.listdir(os.path.join(EN_ABS, "02-frames-rotations"))) if re.match(r"b\d\d_.+\.py$", f)] == ["b20_frames_plot.py"],
     "the English chapter-2 folder no longer holds one example; rewrite the note")
# Each chapter page shows code files from that folder: every English file starts with "# English rewrite of <source>".
must(all(SITE_HTML[k].count("English rewrite of") >= 20 for k in CHAPTER_PAGE.values()),
     "a chapter page no longer shows the English code files")
SCI = spages["site"]["title"]
study = {
    "site": {"title": SCI, "url": SITE_URL},
    "lead": f"수업 색인과 자습 페이지를 artifact 하나에 묶은 사이트 '{SCI}'가 있습니다. "
            "첫 화면인 수업 색인에서 날짜, 교안 쪽, 자습 절, 실험실 예제로 찾아갑니다. 아래 링크는 새 탭에서 사이트의 그 페이지를 엽니다.",
    "rows": study_rows,
    "pages": [{"label": PK[k].get("panel") or PK[k]["title"], "url": site_link(k), "what": PK[k]["summary"]} for k in STUDY_KEYS],
    "lab": "3장부터 7장까지의 자습 페이지에는 예제마다 강의 코드 실험실(class code lab) 블록이 있습니다. "
           "블록은 강의실 서버가 그 예제를 실행한 결과를 보여 주고, 3D 기록이 있는 예제는 재생(replay)으로 다시 봅니다. "
           f"3장과 4장의 예제 {n_scenes}개는 브라우저에서 바로 계산하는 실시간 실험 장면(live scene)입니다. "
           "8장부터 12장까지의 자습 페이지에는 아직 블록이 없습니다. 그 장의 예제는 사이트의 실험실 사본 페이지에 "
           "실험실 zip 파일을 놓아서 엽니다.",
    "note": f"수업 날짜는 수업 색인과 같습니다. 색인은 교안과 수업 저장소의 수업 정리 문서({SUMMARY_REL})로 만들었습니다. "
            f"수업 정리 문서는 {short_date(SUMMARY_LAST)}까지 적혀 있습니다. {short_date(AFTER_SUMMARY[0]['date'])}부터의 "
            "날짜는 내가 그날 적어 둔 진도를 색인에 옮긴 것입니다.",
    "en": EN_DIR,
    "en_note": f"교재 코드를 영어 이름으로 다시 쓴 파일은 저장소의 {EN_DIR} 폴더에 있습니다. "
               "2장은 예제 하나, 3장부터 12장까지는 장마다 폴더가 있고, 자습 페이지의 코드 블록이 이 파일을 보여 줍니다. "
               "이름, 주석, 출력 문구를 영어로 바꾸고 계산은 그대로 두었습니다.",
}

data = {
    "asof": ASOF,
    "start": START,
    "lead": [
        f"과정의 로봇기초 수업이 {START}(월)에 시작됐습니다. 교재는 파이썬 백과 3권입니다. "
        f"{LAST_DAY}({WEEKDAY[datetime.date.fromisoformat(LAST_DAY).weekday()]})까지 로봇 기초 과정에서 3권 1장부터 7장까지, "
        f"로봇 추정과 제어 과정에서 8장 {chapter(8)['title'].split(':')[0]}부터 11장 {chapter(11)['title'].split(':')[0]}까지 나갔습니다. "
        f"11장은 12차시(교안 {LAST_REF['until']}쪽)까지 배웠습니다. "
        f"11장의 13차시와 12장 {chapter(12)['title'].split(':')[0]}는 수업 기록이 아직 없습니다. "
        f"수업 색인에 팀프로젝트가 적힌 오후는 {short_date(TEAM_DAYS[0])}부터 {short_date(TEAM_DAYS[-1])}까지 다섯 번입니다.",
        "실습 코드는 내 PC의 robotics 저장소 src 폴더에 있습니다. 여기에는 무엇을 언제 어떻게 볼지만 적었습니다.",
    ],
    "course": {
        "repo": ROB,
        "handout": handout_rel,
        "slides": slides_rel,
        "slides2": slides2_rel,
        "book": {"label": "파이썬 백과 3권 원고 (GitHub)",
                 "url": "https://github.com/playideas/python-book/tree/main/manuscript-vol3/chapters"},
        "chapters": course_chapters,
    },
    "study": study,
    "book": {"rows": book_rows, "note": book_note},
    "companion": companion,
    "lecture": lecture,
    "plan": [
        "수업 시간에는 로보틱스 실습을 하고, 오전 알고리즘 시간에는 사다리를 그대로 이어 갑니다.",
        "3권 13장 13.2절은 격자 위의 길 찾기를 deque(큐)와 heapq(힙)로 구현합니다. 수업이 그 장에 닿기 전에 사다리 7단계(BFS와 DFS)를 마치는 것을 목표로 잡습니다. "
        "다익스트라와 A*에 쓰는 힙은 9단계에서 다룹니다.",
        "수업에서 막힌 수학은 로봇까지 탭의 수학 순서에서 자리를 찾아 메웁니다. 2장의 회전 행렬은 1번과 2번, 3장의 야코비안은 3번, "
        "8장의 칼만 필터는 5번(확률과 추정), 12장의 PID는 4번(미분방정식과 제어)입니다.",
        "강의 코드는 수업에서 같은 주제를 배운 뒤에 엽니다. 수업 코드로 먼저 예측하고 실행한 다음, 강의 코드에서 같은 계산을 찾아 비교합니다.",
    ],
    "coverage": (
        "수업 저장소는 안내문(docs/수업1일차.md), 실습 파일 이름, 필수 실습 5개의 코드, b03_rot2d.py의 함수 머리를 읽었고, "
        "rotation_tools.py의 회전 함수를 불러 계산해 보았습니다. "
        f"슬라이드({slides_rel})는 표지, 시간표, 차시별 책 범위만 확인했습니다. "
        f"2일차 슬라이드({slides2_rel})는 pdftotext로 뽑은 글에서 표지, 시간표, 예제 머리글과 3.7절부터 3.10절까지의 요약 문장을 확인했습니다. "
        "3장 카드의 확인할 점은 내 PC의 b13_velocity.py를 읽고 적었습니다. "
        f"수업 날짜와 장은 수업 색인의 데이터와 수업 정리 문서({SUMMARY_REL})에서 읽었습니다. "
        f"{short_date(AFTER_SUMMARY[0]['date'])}부터의 수업 날짜는 수업 정리 문서에 없어서 색인에 옮겨 둔 내 진도 기록을 따랐습니다. "
        "자습 페이지의 설명은 사이트의 페이지 목록과 같은 글이고, 실험실 블록과 예제 수는 사이트용으로 만든 페이지 파일에서 셌습니다. "
        "패키지 목록은 수업 저장소의 pyproject.toml과 uv.lock을 읽고, 그 버전대로 만든 환경에서 import할 수 있는지 확인했습니다. "
        "강의 코드 저장소는 README, 폴더와 파일 이름, import 문, 위에 이름을 적은 파일을 읽었고 실행하지는 않았습니다. "
        "3권 원고는 장 제목, 절 제목, 낱말 수와 위에 적은 대목(3.3절의 DH 부분, 3.5절, 12.2절, 12.5절, 13.2절, 13.5절)만 확인했습니다."
    ),
}

blob = json.dumps(data, ensure_ascii=False)
for bad_text, name in (("\u2014", "em dash"), ("!", "exclamation mark"), ("아니라", "the 아니라 construction")):
    must(bad_text not in blob, "text contains " + name)

with open(os.path.join(HERE, "robotics.json"), "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=1)
    f.write("\n")
print(f"wrote robotics.json: {len(course_chapters)} course chapters, {len(book_rows)} book rows, "
      f"{len(listed)} lecture folders listed, {len(later)} later, {len(folders)} folders, {n_py} py files, "
      f"{n_show} with plt.show, basic={basic}")
print("venv has:", " ".join(sorted(have)))
