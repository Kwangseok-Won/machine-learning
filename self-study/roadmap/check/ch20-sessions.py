"""What the part ch20-sessions says, held against the deck learn5, the manuscript, the places it leads to and our own runs
of the class code (standard library only).

    python check/ch20-sessions.py                     prints what was compared; last line OK, or what differs
    python check/ch20-sessions.py --class <folder>    also measures again what the class does not measure (needs mujoco
                                                      and numpy; <folder> is a copy of src/20-sim2real of the class)
    python check/ch20-sessions.py --measure <folder>  only prints these measurements, for check/ch20_runs.txt

Three kinds of numbers stand in the part: "class" from the deck (looked up here on the page that the part names), "here"
from check/ch20_runs.txt, which holds what the class examples printed on 2026-12-23 and six measurements of our own, and
numbers that follow from others (computed here).
"""
import argparse
import importlib
import json
import math
import re
import sys
from dataclasses import fields, replace
from pathlib import Path

HERE = Path(__file__).resolve().parent
KIT = HERE.parent
DECKS = {name: json.loads((KIT.parent / "decks" / "data" / f"{name}.json").read_text(encoding="utf-8"))["pages"] for name in ("learn5", "hw2")}
LESSON = (KIT / "lessons" / "ch20-sessions.md").read_text(encoding="utf-8")
RUNS = (HERE / "ch20_runs.txt").read_text(encoding="utf-8")
failed: list[str] = []


def ok(what: str, good: bool, seen: object = "") -> None:
    print(f"{'ok ' if good else 'BAD'} {what}{'' if good else f': {seen}'}")
    if not good:
        failed.append(what)


def near(what: str, value: float, want: float, tolerance: float) -> None:
    ok(f"{what}: {value:.6g} (written {want:g})", abs(value - want) <= tolerance, value)


def text_of(page: int, name: str = "learn5") -> str:
    return re.sub(r"\s+", " ", DECKS[name][page - 1]["text"])


def deck(page: int, *words: str, name: str = "learn5") -> None:
    missing = [w for w in words if w not in text_of(page, name)]
    ok(f"{name} page {page}: {', '.join(words)[:110]}", not missing, missing)


def rows(part: str, table: int = 0) -> list[list[str]]:
    """The cells of a table under the heading with this id, without its two head lines."""
    body = LESSON.split(f"{{#ch20-sessions-{part}}}", 1)[1].split("\n### ", 1)[0]
    tables = [t for t in re.split(r"\n\s*\n", body) if t.lstrip().startswith("| ")]
    return [[cell.strip() for cell in line.strip().strip("|").split(" | ")] for line in tables[table].strip().split("\n")[2:]]


def pages_of(cell: str) -> list[int]:
    """[4, 5] for "[4](deck:learn5#4)~[5](deck:learn5#5)"; a comma parts two places."""
    found: list[int] = []
    for place in cell.split(", "):
        ends = [int(n) for n in re.findall(r"\(deck:learn5#(\d+)\)", place)]
        found += range(ends[0], ends[-1] + 1)
    return found


def numbers(text: str) -> list[float]:
    return [float(x) for x in re.findall(r"\d+(?:\.\d+)?", text)]


def run(name: str) -> str:
    found = re.search(rf"^\[{name}\]\n(.+?)(?=^\[\w+\]\n|\Z)", RUNS, re.MULTILINE | re.DOTALL)
    ok(f"ch20_runs.txt has {name}", found is not None)
    return found.group(1) if found else ""


def line(text: str, start: str) -> str:
    found = [x for x in text.split("\n") if x.strip().startswith(start)]
    ok(f"one line starts with {start}", len(found) == 1, len(found))
    return found[0] if found else ""


def score(text: str) -> tuple[float, int, int]:
    """(9.44, 39, 40) for "9.44도, 39/40"."""
    m = re.search(r"([\d.]+)도, *(\d+)/(\d+)", text)
    return (float(m.group(1)), int(m.group(2)), int(m.group(3))) if m else (math.nan, -1, -1)


def section(name: str) -> None:
    print(f"\n[{name}]")


def measure(folder: Path) -> dict[str, list[str]]:
    """Six measurements of our own with the class's code, as lines of text. The names of its modules and values are Korean."""
    import numpy as np
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(folder.resolve()))
    arm, control, randomize, wrapper = (importlib.import_module(name) for name in ("현실팔", "팔제어", "무작위화", "안전감싸개"))
    real, sim, trial, make, execute, goals = arm.현실_물성, arm.시뮬_물성, control.돌려_보기, control.제어기_만들기, arm.실행, control.목표들
    lines: dict[str, list[str]] = {"tiny": [], "same_arms": [], "wrong_delay": [], "elbow": [], "after_stop": [], "hold_instead": []}

    mass = fields(real)[0].name
    for kp, kd in ((110, 8), (40, 4)):
        for seed in (0, 1):
            got = [trial(kp, kd, sim, replace(real, **{mass: 0.55 * (1 + i * 1e-12)}), seed) for i in range(12)]
            lines["tiny"].append(f"kp {kp} kd {kd} seed {seed}: mean error {min(g[0] for g in got):.3f} to {max(g[0] for g in got):.3f} deg, missed {' or '.join(str(m) for m in sorted({g[1] for g in got}))}")

    rng = np.random.default_rng(0)
    arms = [randomize.무작위_물성(rng) for _ in range(20)]
    for kp, kd in ((110, 8), (40, 4)):
        one, many, ten = trial(kp, kd, sim, sim), [trial(kp, kd, sim, a, i) for i, a in enumerate(arms)], [trial(kp, kd, sim, real, s) for s in range(10)]
        lines["same_arms"].append(f"kp {kp} kd {kd}: one arm {one[0]:.2f} deg, missed {one[1]}/4 | twenty arms {np.mean([m[0] for m in many]):.2f} deg, missed {sum(m[1] for m in many)}/80"
                                  f" | reality {np.mean([m[0] for m in ten]):.2f} deg, missed {sum(m[1] for m in ten)}/40")
        for ticks in (0, 1, 2):
            part = [m for m, a in zip(many, arms, strict=True) if a.지연 == ticks]
            lines["same_arms"].append(f"kp {kp} kd {kd} delay {ticks}: {len(part)} arms, mean {np.mean([m[0] for m in part]):.2f} deg, missed {sum(m[1] for m in part)}")

    def torques(t: float, _: np.ndarray) -> np.ndarray:                 # the excitation of b04
        return np.array([3.0 * np.sin(2 * np.pi * 0.7 * t) + 2.0 * np.sin(2 * np.pi * 1.9 * t), 1.2 * np.sin(2 * np.pi * 1.1 * t) + 0.8 * np.sin(2 * np.pi * 2.7 * t)])

    record, names, seconds = execute(torques, 6.0, real, 1)["잰_각도"], [f.name for f in fields(real)], np.arange(600) * arm.주기
    inner = (seconds > 0.1) & (seconds < 5.9)
    for name, values in (("true", (0.55, 0.3, 0.25, 0.85)), ("fitted", (0.649, 0.309, 0.430, 0.973))):
        model = execute(torques, 6.0, type(real)(**dict(zip(names, values, strict=False))))["잰_각도"]
        off = {ms: np.sqrt(np.mean([(np.interp(seconds[inner] - ms / 1000, seconds, model[:, j]) - record[inner, j]) ** 2 for j in (0, 1)])) for ms in range(-60, 61)}
        lines["wrong_delay"].append(f"{name} values without a delay: {np.rad2deg(np.sqrt(np.mean((model - record) ** 2))):.2f} deg left, the model runs {min(off, key=off.get)} ms ahead of the record")

    for kp, kd in ((110, 8), (40, 4)):                                   # the curves of the figure two-gains
        log = execute(make(kp, kd, sim), 8.0, real, 0)
        angle = np.rad2deg(log["참_각도"][:, 1])
        for i, goal in enumerate(np.rad2deg(goals[:, 1])):
            end, last = 200 * i + 199, angle[200 * i + 149:200 * i + 200]
            lines["elbow"].append(f"kp {kp} kd {kd} goal {i + 1}: {angle[end] - goal:.2f} deg from {goal:.0f} at its end, swings {last.max() - last.min():.1f} deg in the last half second")

    limits, cap = np.deg2rad([[-100, 60], [-90, 90]]), 0.5 * arm.토크_한계

    def guarded(sign: np.ndarray, hold: bool) -> tuple:
        """(wrapper, log) of 4 s to the first goal. When the wrapper stops, it releases the motors, or the arm is held where it is."""
        base, state = make(40, 4, sim, lambda _: goals[0]), {}
        guard = wrapper.안전감싸개(lambda t, q: base(t, q) * sign, limits)

        def command(t: float, q: np.ndarray) -> np.ndarray:
            torque = guard(t, q)
            if not hold or guard.멈춘_시각 is None:
                return torque
            if not state:
                where = q.copy()
                state["pid"] = make(40, 4, sim, lambda _: where)
            return np.clip(state["pid"](t, q) * sign, -cap, cap)
        return guard, execute(command, 4.0, real)

    guard, log = guarded(np.array([1.0, -1.0]), hold=False)
    at, true, seen = round(guard.멈춘_시각 / arm.주기), np.rad2deg(log["참_각도"]), log["잰_각도"][:, 1]
    speed = np.abs(seen[5:] - seen[:-5]) / (5 * arm.주기)
    lines["after_stop"] += [f"released_at {guard.멈춘_시각:.2f} s", f"elbow_at_release {true[at, 1]:.1f} deg", f"elbow_farthest {true[:, 1].min():.1f} deg", f"fastest {speed.max():.2f} rad/s",
                            f"shoulder_end {true[-1, 0]:.1f} deg", f"elbow_end {true[-1, 1]:.1f} deg"]
    for name, sign in (("reversed", -1.0), ("correct", 1.0)):
        guard, log = guarded(np.array([1.0, sign]), hold=True)
        true = np.rad2deg(log["참_각도"][:, 1])
        lines["hold_instead"] += [f"{name}_elbow_at_stop {true[round(guard.멈춘_시각 / arm.주기)]:.1f} deg", f"{name}_elbow_end {true[-1]:.1f} deg"]
    return lines


parser = argparse.ArgumentParser()
parser.add_argument("--class", dest="again", type=Path)
parser.add_argument("--measure", type=Path)
args = parser.parse_args()
if args.measure:
    print("\n\n".join(f"[{part}]\n" + "\n".join(text) for part, text in measure(args.measure).items()))
    sys.exit(0)


# ------------------------------------------------------------------ the lead
section("lead")
deck(1, "시뮬레이션에서 현실로", "21~25차시", "한 차시 50분")
deck(4, "\"현실\"은 일부러 다르게 만든 두 번째 시뮬레이션이 맡는다")
deck(7, "끝 질량 0.4kg 0.55kg", "감쇠 0.5 0.3", "마찰 0 0.25N·m", "토크 배율 1.0 0.85", "지연 0 2틱 = 20ms", "잡음 0 0.3도")
ok("the lead gives these numbers", all(w in LESSON for w in ("명령의 85%만큼만", "0.02초 늦게", "실물 팔에서 잰 숫자는 없습니다")))
deck(25, "장비 없이 먼저: 가짜 팔로")          # the one place that could have been a real arm: a fake arm plays it

# ------------------------------------------------------------------ the finder
section("finder")
WORDS = {4: "둘 사이의 차이 = 현실 차이(reality gap)", 5: "현실 차이의 네 갈래", 6: "이 장의 세 가지 방법", 7: "다를 수 있는 숫자를 한 클래스에", 8: "유격, 토크 배율, 지연을 흉내 내기", 9: "제어기는 12장 실습의 마지막 승자",
         10: "시뮬에서 고른 이득을 현실에 올리면", 11: "같은 제어기, 두 팔의 궤적", 16: "같은 명령, 다른 궤적", 17: "처음엔 겹치다가 점점 어긋난다", 18: "범인 찾기: 차이를 하나씩 켜기", 19: "두 열의 순위가 전혀 다르다", 20: "거꾸로 푸는 시뮬레이션",
         21: "지연은 격자로, 나머지는 최소제곱으로", 22: "잘 맞는다고 맞는 값은 아니다", 23: "흔드는 방법이 식별의 절반", 24: "위치 명령 팔은 무엇을 맞추나 myCobot 280", 25: "가짜 팔로 맞춰 보기", 30: "날씨를 바꿔 가며 연습하기", 31: "흔든 팔 20대",
         32: "한 대의 표와 스무 대의 표", 33: "시뮬 점수를 조금 내주는 거래", 34: "얼마나 넓게 흔들까", 35: "학습하는 정책에 끼우기", 36: "손으로 고른 규칙은 지연 앞에서 넘어진다", 41: "시뮬에서는 보이지 않던 떨림", 42: "필터는 떨림을 사는 대신 늦음을 치른다",
         43: "학습에서 쓰는 세 가지 장치", 44: "9장의 문턱", 45: "방이 어두워지면", 46: "조명을 흔들어 문턱 고르기", 47: "신경망 검출기와 진짜 카메라", 52: "안전감싸개", 53: "모터 바로 앞의 안전층", 54: "팔꿈치 모터를 반대로 단 실수", 55: "네 경우의 팔꿈치 각도",
         56: "실물에 올리는 순서", 57: "네 가지 방법, 세 가지 현실", 58: "궂은 날에 버틴 것은", 59: "떨기와 여유", 60: "표를 한 줄로 줄이면"}
SESSIONS = {"21": range(4, 12), "22": range(16, 26), "23": range(30, 37), "24": range(41, 48), "25": range(52, 61)}
finder = rows("map")
covered: dict[str, list[int]] = {}
for session, topic, places, _ in finder:
    pages = pages_of(places)
    missing = [p for p in pages if WORDS.get(p, "\0") not in text_of(p) or f"{session}차시" not in text_of(p)]
    ok(f"{session}: {topic[:44]}: pages {pages[0]} to {pages[-1]}, {len(pages)} read", not missing, missing)
    covered.setdefault(session, []).extend(pages)
for session, wanted in SESSIONS.items():
    ok(f"{session}: every teaching page has one row", sorted(covered.get(session, [])) == list(wanted), sorted(set(wanted) ^ set(covered.get(session, []))))
for page, name in ((3, "현실 차이와 '현실 역할' 팔"), (15, "현실 차이 재기와 시스템 식별"), (29, "도메인 무작위화: 모르는 것을 견디기"), (40, "지연·잡음·행동 필터, 조명이 바뀔 때"), (51, "현실 쪽 안전과 세 가지 길")):
    deck(page, name, "학습 목표")
OPEN = re.search(r"^직접 실행은 .+$", LESSON, re.MULTILINE).group(0)
for part, head in zip(re.split(r"에, |에 있습니다\. ", OPEN), ("직접 실행 10분", "확인 문제", "정리"), strict=True):
    pages = [int(n) for n in re.findall(r"\(deck:learn5#(\d+)\)", part)]
    ok(f"five pages for {head}", len(pages) == 5 and all(head in text_of(p) and f"{21 + i}차시" in text_of(p) for i, p in enumerate(pages)), pages)
BOOK = json.loads((KIT / "sources.json").read_text(encoding="utf-8"))["book"]["chapters"]["20"]["sections"]
for place, word in {"20.1": "종류", "20.2": "재기", "20.3": "식별", "20.4": "무작위화", "20.5": "행동 필터", "20.6": "조명", "20.7": "안전", "20.8": "실습"}.items():
    ok(f"section {place} of the manuscript: {word}", word in BOOK[place] and f"(book:{place})" in LESSON, BOOK.get(place))
deck(24, "20.9 위치 명령 팔")
ok("the public manuscript has no section on myCobot; its 20.9 sums the chapter up", BOOK["20.9"].startswith("정리") and "20.10" not in BOOK, BOOK["20.9"])

# ------------------------------------------------------------------ where the links lead
section("links")
ANCHORS = {key: {a["id"] for a in value["anchors"]} for key, value in json.loads((KIT.parent / "site" / "anchors.json").read_text(encoding="utf-8")).items()}
HEADINGS: dict[str, str] = {}
NAMES = ("sim2real-locomotion", "ppo-libraries", "classical-pick", "real-robot")
later = []
for name in NAMES:
    path = KIT / "lessons" / f"{name}.md"
    if not path.is_file():
        later.append(name)
        continue
    lesson = path.read_text(encoding="utf-8")
    HEADINGS[name] = re.search(r"^title: (.+)$", lesson, re.MULTILINE).group(1)
    HEADINGS |= {i: title for title, i in re.findall(r"^#{3,4} (.+?) \{#([\w-]+)\}$", lesson, re.MULTILINE)}
WORDING = LESSON.split("{#ch20-sessions-words}", 1)[1].split("\n### ", 1)[0]          # there the link is the statement itself
for label, name, part in re.findall(r"\[([^\]]+)\]\(lesson:([\w-]+)(?:#([\w-]+))?\)", LESSON):
    if name in later:
        print(f"    {name}{'#' + part if part else ''} is not in the kit yet: {label}")
        continue
    heading = HEADINGS.get(f"{name}-{part}" if part else name, "")
    place = f"lesson:{name}{'#' + part if part else ''}"
    named = re.sub(r"\([^)]*\)", "", label) in heading
    ok(f"{place}: {label}", bool(heading) and (named or f"[{label}]({place})" in WORDING), heading)
for label, key, anchor in re.findall(r"\[([^\]]+)\]\(page:([\w-]+)(?:#([\w-]+))?\)", LESSON):
    ok(f"page {key}{'#' + anchor if anchor else ''}: {label}", key in ANCHORS and (not anchor or anchor in ANCHORS[key]))
for anchor in re.findall(r"\]\(#([\w-]+)\)", LESSON):
    ok(f"#{anchor}", f"{{#{anchor}}}" in LESSON)

# ------------------------------------------------------------------ session 21
section("21")
deck(9, "PID", "앞먹임", "8초 동안 목표 자세 넷을 따라간 평균 오차(도), 머무름 끝에 ±2도 밖이던 못 간 목표 수")
deck(10, "[20, 30, 40, 60, 80, 110], [1, 2, 3, 4, 6, 8]", "kp=110, kd=8")
grid = [[float(n) for n in g.split(", ")] for g in re.search(r"\[([\d, ]+)\], \[([\d, ]+)\]", text_of(10)).groups()]
ok("36 pairs, and the chosen one is the largest of both", len(grid[0]) * len(grid[1]) == 36 and (max(grid[0]), max(grid[1])) == (110, 8), grid)
for name, start, cells in (("시뮬레이션 팔", "시뮬에서:", 0), ("현실 역할 팔", "현실에서:", 1)):
    row = rows("21")[cells]
    ok(f"row {name}", row[0] == name, row)
    here = re.search(r"([\d.]+)도, 못 간 목표 (\d)/(\d)", line(run("b01_first_try"), start))
    there = re.search(re.escape(start) + r" 평균 오차 *([\d.]+)도, 못 간 목표 (\d)/(\d)", text_of(10))
    ok(f"class {row[1]}", score(row[1]) == tuple(f(x) for f, x in zip((float, int, int), there.groups(), strict=True)), there.groups())
    ok(f"here {row[2]}", score(row[2]) == tuple(f(x) for f, x in zip((float, int, int), here.groups(), strict=True)), here.groups())

# ------------------------------------------------------------------ session 22
section("22")
deck(16, "제어기를 빼는 까닭: 제어기는 오차를 보고 명령을 고쳐 버려서 차이를 가린다", "열린 고리")
FACTORS = (("감쇠", "감쇠 : 0.5 → 0.3"), ("모터가 내는 힘", "토크_배율 : 1 → 0.85"), ("명령의 지연", "지연 : 0 → 2"))
for (word, start), row in zip(FACTORS, rows("22"), strict=True):
    there = re.search(re.escape(start) + r" \| *([\d.]+)도 \| *([\d.]+도, \d/\d)", text_of(18))
    here = [x for x in run("b03_gap_factors").split("\n") if re.sub(r"\s+", " ", x).startswith(start)]
    ok(f"{word}: {row[1]}, {row[2]}", word in row[0] and float(there.group(1)) == numbers(row[1])[0] and score(there.group(2)) == score(row[2]), there.groups())
    ok("and the same here", len(here) == 1 and f"{there.group(1)}도" in here[0] and score(here[0]) == score(row[2]), here)
deck(19, "지연이 없는 시뮬에서는 이득을 끝까지 올려도 벌을 받지 않았다", "가장 큰 막대")
deck(20, "지연(정수)은 고정, 연속값 넷을 찾는다", "least_squares")
found = re.search(r"지연 2틱: 끝_질량 ([\d.]+), 감쇠 ([\d.]+), 마찰 ([\d.]+), 토크_배율 ([\d.]+) → 남은 차이 ([\d.]+)도", text_of(21)).groups()
table = {row[0]: row for row in rows("22", 1)}
for name, value, true in (("손끝의 질량", found[0], 0.55), ("감쇠", found[1], 0.3), ("마찰", found[2], 0.25), ("모터가 내는 힘의 비율", found[3], 0.85), ("지연", "0.02", 0.02)):
    ok(f"{name}: {table[name][1]} and {table[name][2]}", numbers(table[name][1])[0] == true and table[name][2].startswith(value), (value, true))
ok("the same values here", "끝_질량 0.551, 감쇠 0.300, 마찰 0.252, 토크_배율 0.851" in run("b04_sysid"))
deck(21, "지연 0틱", "지연 4틱", "고른 지연: 2틱(20ms), 남은 차이 0.31도", "남은 차이 0.31도 ≈ 각도 잡음 0.3도")
deck(22, "느린 들뜸으로 맞춤: 맞춘 기록에서 남은 차이 0.34도", "느린 들뜸으로 맞춤: 차이 RMS 7.04도", "빠른 들뜸으로 맞춤: 차이 RMS 0.33도")
ok("the same check here", all(w in re.sub(r" +", " ", run("b05_sysid_check")) for w in ("0.34도 / 끝_질량 0.619", "차이 RMS 7.04도", "차이 RMS 0.33도")))
deck(23, "들뜸(excitation)", "빠르기가 다른 움직임을 골고루 섞어")
deck(24, "'어디로, 얼마나 빨리'만", "질량·마찰 대신 넷을 맞춘다", "지연: 보내고 움직이기 시작할 때까지", "가속:", "최고 빠르기", "남는 오차")

# ------------------------------------------------------------------ session 23
section("23")
deck(30, "그 모두에서 잘 되는 제어기를 고른다 = 도메인 무작위화")
deck(31, "흔든 팔 20대")
same, table = run("same_arms"), rows("23")
MEASURED = {(int(m[1]), k): (float(m[2 + 3 * i]), int(m[3 + 3 * i]), int(m[4 + 3 * i])) for m in re.finditer(r"kp (\d+) kd \d+: one arm ([\d.]+) deg, missed (\d+)/(\d+) \| twenty arms ([\d.]+) deg, missed (\d+)/(\d+) \| reality ([\d.]+) deg, missed (\d+)/(\d+)", same)
            for i, k in enumerate(("one", "twenty", "reality"))}
for column, (kp, kd, chosen) in enumerate(((110, 8, "3.65"), (40, 4, "5.61")), start=1):
    ok(f"kp {kp}: one simulated arm {table[0][column]}", score(table[0][column]) == MEASURED[kp, "one"], MEASURED[kp, "one"])
    ok(f"kp {kp}: twenty arms {table[1][column]}", score(table[1][column]) == MEASURED[kp, "twenty"], MEASURED[kp, "twenty"])
    ok(f"kp {kp}: class {table[2][column]}", f"kp={kp}, kd={kd} (고를 때 점수 {chosen}도) → 현실 10번: 평균 오차 {score(table[2][column])[0]}도, 못 감 {score(table[2][column])[1]}/40" in text_of(32), text_of(32))
    ok(f"kp {kp}: here {table[3][column]}", f"kp={kp}, kd={kd} (고를 때 점수 {chosen}도) → 현실 10번: 평균 오차 {score(table[3][column])[0]}도, 못 감 {score(table[3][column])[1]}/40" in run("b06_dr_grid") and score(table[3][column]) == MEASURED[kp, "reality"], MEASURED[kp, "reality"])
deck(42, "( 40, 4) 1.0 | 4.41도", "(110, 8) 1.0 | 3.65도")                 # the class has the fair pair too, on page 42
near("what the second pair gives away on the simulated arm", 4.41 - 3.65, 0.76, 1e-9)
deck(33, "3.65도 고를 때 점수", "5.61도 고를 때 점수", "시뮬 점수를 조금 내주는 거래")
WIDTHS = re.findall(r"(\d\.\d) \| *kp= *(\d+), kd= *(\d+) \| *([\d.]+도, *\d+/40) \| *([\d.]+도, *\d+/40)", text_of(34))
HERE_WIDTHS = re.findall(r"(\d\.\d) \| *kp= *(\d+), kd= *(\d+) \| *([\d.]+도, *\d+/40) \| *([\d.]+도, *\d+/40)", run("b07_dr_width"))
ok("four widths", len(WIDTHS) == len(HERE_WIDTHS) == 4, (WIDTHS, HERE_WIDTHS))
for row, (width, kp, kd, plain, load) in zip(rows("23", 1), WIDTHS, strict=True):
    ok(f"width {row[0]}: {row[1:]}", (float(row[0]), *numbers(row[1])) == (float(width), float(kp), float(kd)) and (int(row[2]), int(row[3])) == (score(plain)[1], score(load)[1]), (width, kp, kd, plain, load))
ok("here only the 37 became 36", [(score(a[3])[1], score(a[4])[1]) for a in HERE_WIDTHS] == [(39, 36), (32, 27), (0, 5), (1, 17)] and [[score(c) for c in a[3:]] for a in WIDTHS[1:]] == [[score(c) for c in a[3:]] for a in HERE_WIDTHS[1:]], HERE_WIDTHS)
deck(34, "너무 좁으면 현실이 범위 밖, 너무 넓으면 쓸데없이 굼뜬 제어기", "모르는 짐 0.3kg")
deck(35, "gym.Wrapper", "모델.body_mass", "self.최대_지연", "self.생성기.normal(0, self.잡음")
VALUES = {"끝_질량": (0.55, 0.4 * 0.5, 0.4 * 2), "감쇠": (0.3, 0.5 * 0.4, 0.5 * 1.6), "마찰": (0.25, 0, 0.3), "토크_배율": (0.85, 0.8, 1.1), "지연": (2, 0, 2), "잡음": (0.3, 0, 0.4), "유격": (0.5, 0, 0.8)}
ok("with width 1 the 'reality' arm lies inside the range in all seven values", all(low <= value <= high for value, low, high in VALUES.values()))

# ------------------------------------------------------------------ session 24
section("24")
deck(41, "각도 잡음은 0.3도뿐이지만 D 항은 각도 변화를 주기(0.01초) 로 나눈다", "기어를 닳게 하고 모터를 데운다", "알파 1이면 거르지 않는다")
near("0.3 degrees in 0.01 s (degrees per second)", 0.3 / 0.01, 30, 1e-9)
FILTER = re.findall(r"\( *(\d+), (\d)\) ([\d.]+) \| *[\d.]+도, [\d.]+ \| *([\d.]+)도, *(\d+)/20, ([\d.]+)", text_of(42))
HERE_FILTER = re.findall(r"\( *(\d+), (\d)\) ([\d.]+) \| *[\d.]+도, [\d.]+ \| *([\d.]+)도, *(\d+)/20, ([\d.]+)", run("b09_action_filter"))
ok("six rows", len(FILTER) == len(HERE_FILTER) == 6, FILTER)
for row, (kp, kd, alpha, error, missed, jitter) in zip(rows("24"), FILTER, strict=True):
    ok(f"filter {row}", (numbers(row[0]), row[1], row[2], score(row[3])) == ([float(kp), float(kd)], alpha, jitter, (float(error), int(missed), 20)), (kp, kd, alpha, error, missed, jitter))
ok("here five of the six rows are the same", [a == b for a, b in zip(FILTER, HERE_FILTER, strict=True)] == [True, True, True, False, True, True], HERE_FILTER)
deck(44, "채도 120, 밝기 40 이상", "겹친 넓이 / 합친 넓이")
deck(45, "9장 그대로", "IoU 0.98", "어두운 방", "IoU 0.33")
deck(46, "40 | 0.98 | 0.66 | 0.31", "무작위화 40장에서 가장 좋은 문턱: 채도 160, 밝기 5 (IoU 0.79) → 현실 역할 방 IoU 0.77", "밝기=생성기.uniform(0.15, 0.35), 색조=(1.0, 0.75, 0.45)")
ok("the same three values here", "IoU 0.98" in run("b10_light_break") and "IoU 0.33" in run("b10_light_break") and "현실 역할 방 IoU 0.77" in run("b11_threshold_dr"))

# ------------------------------------------------------------------ session 25
section("25")
deck(52, "오차를 줄이려고 미는데 팔은 반대로 간다 → 오차가 커지 니 더 세게 → 더 빨리 멀어진다", "각도가 정한 범위 밖이면 멈춘다", "0.05초 사이 속도가 한계(3rad/s)를 넘으면 멈춘다", "센서 값이 숫자가 아니면 멈춘다", "토크를 모터 힘의 50%로 자른다", "한 주기 토크 변화를 0.5N·m로 묶는다")
near("one radian (degrees)", math.degrees(1), 57, 0.5)
deck(54, "감싸개 없이: 팔꿈치 각도 -3096.6 ~ 0.0도", "안전감싸개: 팔꿈치 각도 -30.8 ~ 0.0도, 가장 빠를 때 6.2rad/s", "0.10초에 멈춤, 까닭: 너무 빠름", "0.0 ~ 21.9도", "0.15초에 멈춤", "멈추지 않음, 4초 뒤 오차 [-0.47 0.67]도", "\"너무 빠름\"으로 힘 빼기", "목표가 계단으로 60도씩 뛰어서")
ok("the four cases are the same here", all(w in re.sub(r" +", " ", run("b12_safety")) for w in ("-3096.6 ~ 0.0도", "-30.8 ~ 0.0도, 가장 빠를 때 6.2rad/s", "0.10초에 멈춤", "0.0 ~ 21.9도", "0.15초에 멈춤", "[-0.47 0.67]도")))
table = rows("25")
ok("the table rounds them", ["3,097도" in table[0][1], "31도" in table[1][1], table[1][2] == "0.10초", "22도" in table[2][1], table[2][2] == "0.15초", "0.67도" in table[3][1]] == [True] * 6, table)
stop = {k: float(v) for k, v in re.findall(r"^(\w+) (-?[\d.]+)", run("after_stop"), re.MULTILINE)}
near("the elbow when the force goes (degrees)", stop["elbow_at_release"], -10, 0.5)
near("how far it turns on (degrees)", stop["elbow_at_release"] - stop["elbow_farthest"], 21, 0.5)
near("its fastest speed (rad/s), about twice the limit", stop["fastest"], 6.2, 0.05)
ok("and then it falls back towards hanging down (shoulder -90, elbow 0)", stop["elbow_end"] > -10 and stop["shoulder_end"] < -85, stop)
deck(74, "팔의 안전한 멈춤은 토크 끄기가 아니라 버티기(끄면 제 무게로 떨어진다)", name="hw2")
deck(76, "통신이 끊긴 로봇 팔에게 가장 안전한 멈춤은?", "지금 자리를 목표로 다시 써서 버틴다", name="hw2")
held = {k: float(v) for k, v in re.findall(r"^(\w+) (-?[\d.]+)", run("hold_instead"), re.MULTILINE)}
ok("held in place, the reversed elbow runs away and the right one stays", held["reversed_elbow_end"] < -1800 and abs(held["correct_elbow_end"] - held["correct_elbow_at_stop"]) < 5, held)
deck(56, "토크 끄고 읽기", "한계 쓰기", "약한 힘, 작은 움직임", "토크 한계를 낮추고 관절 하나씩 몇 도만", "기록하고 재기", "맞추기", "고르고 풀기")
deck(68, "팔이 닿는 반지름(약 28cm) 안을 비운다", name="hw2")
METHODS = re.findall(r"\((.)\) [^|()]+ \| *kp= *(\d+), kd= *(\d+) \| *([\d.]+도, *\d+/40) \| *([\d.]+도, *\d+/40) \| *([\d.]+도, *\d+/40)", text_of(58))
HERE_METHODS = re.findall(r"\((.)\) [^|()]+\| *kp= *(\d+), kd= *(\d+) \| *([\d.]+도, *\d+/40) \| *([\d.]+도, *\d+/40) \| *([\d.]+도, *\d+/40)", run("b13_practice"))
ok("four methods", [m[0] for m in METHODS] == [m[0] for m in HERE_METHODS] == list("가나다라"), (METHODS, HERE_METHODS))
for row, m in zip(rows("25", 1), METHODS, strict=True):
    ok(f"({m[0]}): {row[1:]}", row[0].startswith(f"({m[0]})") and numbers(row[1]) == [float(m[1]), float(m[2])] and [int(c) for c in row[2:]] == [score(c)[1] for c in m[3:]], m)
changed = [(a[0], i) for a, b in zip(METHODS, HERE_METHODS, strict=True) for i in range(3, 6) if score(a[i])[1] != score(b[i])[1]]
ok("here one of the twelve counts is another", changed == [("가", 4)] and score(HERE_METHODS[0][4])[1] == 36, changed)
deck(57, "앞으로 집을 짐 0~0.4kg, 지연 1 틱 더", "짐 + 통신이 붐벼 지연 30ms인 궂은 날")
deck(60, "아는 것은 맞추고, 모르는 것은 흔든다")

# ------------------------------------------------------------------ where the numbers differ
section("differ")
deck(59, "(가)는 목표 둘레에서 쉬지 않고 떤다")
TINY = {(int(kp), int(seed)): (float(a), float(b)) for kp, seed, a, b in re.findall(r"kp (\d+) kd \d+ seed (\d): mean error ([\d.]+) to ([\d.]+) deg", run("tiny"))}
near("the shaking pair, smallest of twelve", TINY[110, 0][0], 8.53, 0.005)
near("the shaking pair, largest of twelve", TINY[110, 0][1], 9.67, 0.005)
ok("the other pair stays at 6.22", all(round(v, 2) == 6.22 for seed in (0, 1) for v in TINY[40, seed]), TINY)
SWINGS = {(int(kp), int(i)): (float(off), float(goal), float(swing)) for kp, i, off, goal, swing in re.findall(r"kp (\d+) kd \d+ goal (\d): (-?[\d.]+) deg from (-?\d+) at its end, swings ([\d.]+) deg", run("elbow"))}
near("the shaking elbow, smallest swing (degrees)", min(SWINGS[110, i][2] for i in range(1, 5)), 17, 0.5)
near("the shaking elbow, largest swing (degrees)", max(SWINGS[110, i][2] for i in range(1, 5)), 33, 0.5)
near("the calm elbow, largest swing (degrees)", max(SWINGS[40, i][2] for i in range(1, 5)), 2, 0.05)
CURVES = [[tuple(map(float, p.split(","))) for p in points.split()] for points in re.findall(r'<polyline points="([^"]+)" fill="none"[^>]*stroke-linejoin="round"', (KIT / "figures" / "ch20-sessions" / "two-gains.svg").read_text(encoding="utf-8"))]
ok("the figure has two curves of 401 points over 8 s", [len(c) for c in CURVES] == [401, 401] and all(abs(c[0][0] - 66) < 0.1 and abs(c[-1][0] - (66 + 73 * 7.99)) < 0.1 for c in CURVES), [len(c) for c in CURVES])
for (kp, top), curve in zip(((110, 34), (40, 210)), CURVES, strict=True):
    degrees = {round((x - 66) / 0.73): (top + 92 - y) / 0.86 for x, y in curve}
    for i in range(1, 5):
        off, goal, swing = SWINGS[kp, i]
        last = [d for k, d in degrees.items() if 200 * i - 51 <= k < 200 * i]
        ok(f"figure, kp {kp}, goal {i}: ends near {goal + off:.1f} and swings {swing}", abs(degrees[max(k for k in degrees if k < 200 * i)] - goal - off) < (3 if kp == 110 else 0.4) and -2.5 < max(last) - min(last) - swing < 0.2, (degrees[max(k for k in degrees if k < 200 * i)], max(last) - min(last)))
EXAMPLES = {"b01_first_try": (10, ("9.29",), ("9.12",)), "b04_sysid": (21, ("0.430", "0.508", "0.801"), ("0.431", "0.507", "0.800")), "b06_dr_grid": (32, ("9.44",), ("9.42",)), "b07_dr_width": (34, ("9.44", "10.62", "37/40"), ("9.42", "10.59", "36/40")),
            "b09_action_filter": (42, ("9.49", "19/20", "5.489"), ("9.44", "18/20", "5.511")), "b10_light_break": (45, ("3725", "1272"), ("3726", "1276")), "b13_practice": (58, ("9.44", "10.62", "37/40"), ("9.42", "10.59", "36/40")), "b14_position_sysid_dry": (25, ("53ms", "400도/초²"), ("55ms", "401도/초²"))}
SHORT = {name[:3]: name for name in EXAMPLES}
fold = {SHORT.get(row[0].strip("`"), row[0]): row for row in rows("differ")}
ok("the fold lists these examples", list(fold) == list(EXAMPLES), list(fold))
for name, (page, there, here) in EXAMPLES.items():
    ok(f"{name}: {fold[name][1]} -> {fold[name][2]}", all(w in text_of(page) for w in there) and all(w in run(name) for w in here) and all(w in fold[name][1] for w in there) and all(w in fold[name][2] for w in here), fold[name])


def printed(text: str) -> list[float]:
    return numbers(re.sub(r"(?<=\d),(?=\d{3}\b)", "", text))


def within(small: list[float], large: list[float]) -> list[float]:
    """The numbers of the first list that the second lacks, each used once."""
    rest = list(large)
    return [n for n in small if n not in rest or rest.remove(n)]


for name, pages in {"b02_gap_open_loop": (16,), "b03_gap_factors": (18,), "b05_sysid_check": (22,), "b08_gym_wrapper": (36,), "b11_threshold_dr": (46,), "b12_safety": (54,)}.items():
    lost = within(printed(run(name)), [n for p in pages for n in printed(text_of(p))])
    ok(f"{name}: every number printed here stands on its page of the deck", not lost, lost)
deck(2, "b07(95초), b13(59초)")
seconds = {k: int(v) for k, v in re.findall(r"(b\d\d) (\d+)", RUNS.split("Seconds:", 1)[1].split("(b08", 1)[0])}
ok("4 minutes 27 seconds and 2 minutes 35 seconds", (seconds["b07"], seconds["b13"]) == (4 * 60 + 27, 2 * 60 + 35), seconds)

# ------------------------------------------------------------------ words and questions
section("words and questions")
deck(5, "동역학", "행동", "센서", "시각")
deck(8, "100Hz에서 2틱 = 20ms", "토크 = np.clip(제어기(t, 잰_각도)")
HEAVY = {int(d): (int(n), float(a), int(d2)) for d, n, a, d2 in re.findall(r"kp 110 kd 8 delay (\d): (\d+) arms, mean ([\d.]+) deg, missed (\d+)", same)}
LIGHT = {int(d): (int(n), float(a), int(d2)) for d, n, a, d2 in re.findall(r"kp 40 kd 4 delay (\d): (\d+) arms, mean ([\d.]+) deg, missed (\d+)", same)}
ok("question 1: five arms without delay 4.26 and 4.81, seven with two ticks 9.88 and 6.64", (HEAVY[0][:2], LIGHT[0][:2], HEAVY[2][:2], LIGHT[2][:2]) == ((5, 4.26), (5, 4.81), (7, 9.88), (7, 6.64)), (HEAVY, LIGHT))
deck(21, "지연 0틱: 끝_질량 0.649, 감쇠 0.309, 마찰 0.430, 토크_배율 0.973 → 남은 차이 2.51도", "틀린 지연을 고정하면 마찰·토크 배율이 그 틀림을 떠안 는다")
AHEAD = {name: (float(left), int(ms)) for name, left, ms in re.findall(r"(\w+) values without a delay: ([\d.]+) deg left, the model runs (-?\d+) ms ahead", run("wrong_delay"))}
ok("question 2: the wrong values halve the lead of 0.02 s", AHEAD["true"][1] == 20 and AHEAD["fitted"] == (2.51, 10), AHEAD)
deck(53, "5주기 = 0.05초", "return self.멈추기(t, \"너무 빠름\")")

if args.again:
    section("measured again")
    for part, texts in measure(args.again).items():
        for text in texts:
            ok(f"{part}: {text}", text in run(part).split("\n"), "another line in ch20_runs.txt")

print("\n" + ("OK" if not failed else "differs: " + "; ".join(failed)))
sys.exit(1 if failed else 0)
