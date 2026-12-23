"""Every number of the lesson real-robot computed again, and what the class measured looked up (standard library only).

    python check/real-robot.py                                     last line OK, or the values that differ
    python check/real-robot.py --dataset file-000.parquet          also measures the 50 demonstrations again

The values are those of our page. Numbers from papers, documents and code are not computed here: check/real-robot.md
names the place of each. The file of the demonstrations is data/chunk-000/file-000.parquet of the dataset
https://huggingface.co/datasets/lerobot/svla_so101_pickplace (11,939 frames); reading it needs pyarrow.
"""
import argparse
import json
import math
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).resolve().parent
FIGURES = HERE.parent / "figures" / "real-robot"
DECKS = HERE.parent.parent / "decks" / "data"
SVG = "{http://www.w3.org/2000/svg}"
TICK = 1000 / 30                                                       # ms, at 30 frames a second
failed: list[str] = []


def expect(what: str, value: float, want: float, tolerance: float = 1e-9) -> None:
    good = abs(value - want) <= tolerance
    print(f"{'ok ' if good else 'BAD'} {what}: {value:.6g} (written {want:g})")
    if not good:
        failed.append(what)


def near(what: str, value, want, tolerance: float = 1e-9) -> None:
    value, want = list(value), list(want)
    good = len(value) == len(want) and all(abs(v - w) <= tolerance for v, w in zip(value, want, strict=True))
    print(f"{'ok ' if good else 'BAD'} {what}: {', '.join(f'{v:.5g}' for v in value)} (written {', '.join(f'{w:g}' for w in want)})")
    if not good:
        failed.append(what)


def holds(what: str, truth: bool, shown: str = "") -> None:
    print(f"{'ok ' if truth else 'BAD'} {what}{': ' + shown if shown else ''}")
    if not truth:
        failed.append(what)


def section(name: str) -> None:
    print(f"\n[{name}]")


def deck(name: str, page: int, *words: str) -> None:
    text = re.sub(r"\s+", " ", json.loads((DECKS / f"{name}.json").read_text(encoding="utf-8"))["pages"][page - 1]["text"])
    missing = [w for w in words if w not in text]
    holds(f"{name} page {page}: {', '.join(words)[:120]}", not missing, f"lacks {missing}" if missing else "")


parser = argparse.ArgumentParser()
parser.add_argument("--dataset", type=Path)
args = parser.parse_args()

# ------------------------------------------------------------------ sending targets on a beat
section("정해진 박자로 목표 보내기")
expect("one tick (ms)", TICK, 33.3, 0.05)
expect("frames in one demonstration of 8 s", 8 * 30, 240)
expect("frames in 5 x 10 demonstrations", 5 * 10 * 240, 12_000)
expect("one target every 50 ms: how much slower", 50 / TICK, 1.5, 1e-12)
near("a chunk of 100 and of 50 targets lasts (ms)", (100 * TICK, 50 * TICK), (3333, 1667), 0.5)
near("the table: times of the ticks 1, 99, 100 (ms)", (TICK, 99 * TICK, 100 * TICK), (33.3, 3300, 3333), 0.5)
expect("question: inferences in 10 s", 10_000 / (50 * TICK), 6, 1e-9)
expect("the tick of the example in the documentation, 60 a second (ms)", 1000 / 60, 16.7, 0.05)

# ------------------------------------------------------------------ the servo comes late
section("서보는 목표보다 늦게 옵니다")


def late(targets: list[float], start: float, ticks: int = 2) -> list[float]:
    """The angle of an arm that is where the target was so many ticks ago."""
    return [start] * ticks + targets[:-ticks]


targets = [31, 32, 33, 34, 35, 35, 35]
near("the angles of the arm two ticks behind", late(targets, 30), (30, 30, 31, 32, 33, 34, 35))
near("how far it is behind while it moves", [t - a for t, a in list(zip(targets, late(targets, 30), strict=True))[1:5]], (2, 2, 2, 2))
ramp = [37, 38, 39, 40, 46]
expect("where the arm is when the new chunk starts at 46 degrees", late(ramp, 35)[-1], 39)
expect("the difference at that moment", 46 - late(ramp, 35)[-1], 7)
expect("how many times the usual 2 degrees", 7 / 2, 3.5)
expect("the delay of 4 frames in the demonstrations (ms)", 4 * TICK, 133, 0.5)
expect("question: the arm at tick 6 when the target goes on to 37", late([31, 32, 33, 34, 35, 36, 37], 30)[-1], 35)

# ------------------------------------------------------------------ the limit of one step
section("한 번에 보내는 목표의 한도")


def capped(present: float, goal: float, cap: float) -> float:
    return present + max(-cap, min(cap, goal - present))


def run(delay: int, cap: float = 5, start: float = 30, goal: float = 55) -> tuple[list[float], list[float]]:
    """Present angle and sent target at every tick, for an arm that reaches a target `delay` ticks after it was sent."""
    sent: list[float] = []
    present: list[float] = []
    while not present or present[-1] != goal:
        now = start if len(sent) < delay else sent[-delay]
        present.append(now)
        sent.append(capped(now, goal, cap))
    return present, sent


present, sent = run(2)
near("the arm two ticks late: present angles", present, (30, 30, 35, 35, 40, 40, 45, 45, 50, 50, 55))
near("the arm two ticks late: sent targets", sent, (35, 35, 40, 40, 45, 45, 50, 50, 55, 55, 55))
expect("ticks until 55 degrees", len(present) - 1, 10)
expect("in ms", 10 * TICK, 333, 0.5)
expect("mean speed (deg/s)", 25 / (10 * TICK) * 1000, 75, 1e-9)
present, _ = run(1)
near("the arm that gets there in one tick", present, (30, 35, 40, 45, 50, 55))
expect("in ms", 5 * TICK, 167, 0.5)
expect("the largest speed with this limit (deg/s)", 5 * 30, 150)
expect("the same in the class: 5 degrees, 50 times a second", 5 * 50, 250)
expect("0.1 rad (deg)", math.degrees(0.1), 5.7, 0.05)
expect("question: 10 degrees from 20 towards -5", capped(20, -5, 10), 10)
expect("one unit of the dataset in degrees, 200 units over -110 to 110", 2 * math.degrees(1.91986) / 200, 1.1, 1e-3)
near("largest step and largest gap (deg)", (7.27 * 1.1, 28.5 * 1.1), (8, 31.4), 0.06)
expect("how many times larger the gap is", 28.5 / 7.27, 3.9, 0.05)
LAG = 4 / 30                                                           # s, how late the arm of the demonstrations is


def way_back(distance: float, cap: float, seconds: float = 3, rate: int = 50) -> float:
    """How far lerobot-rollout brings the arm back: targets along a straight way, each one cut to `cap` from the present angle."""
    now, parts = 0.0, 20
    for step in range(1, round(seconds * rate) + 1):
        goal = capped(now, distance * step / (seconds * rate), cap)
        for _ in range(parts):
            now += (goal - now) / LAG / rate / parts
    return now


expect("the way back: 96 degrees in 3 s (deg/s)", 96 / 3, 32)
expect("how far ahead the target has to be for that (deg)", 32 * 0.133, 4.3, 0.05)
expect("the same way in the 1 s between two attempts: how far ahead (deg)", 96 * 0.133, 12.8, 0.05)
expect("with a limit of 3 degrees the arm comes back by (deg)", way_back(96, 3), 62, 0.5)
holds("with a limit of 5 degrees it comes back as far as without one", abs(way_back(96, 5) - way_back(96, 1e9)) < 0.1, f"{way_back(96, 5):.1f}")
holds("in 1 s a limit of 10 degrees stops the arm on the way, 12.8 does not", way_back(96, 10, 1) < 0.8 * way_back(96, 1e9, 1) and way_back(96, 12.8, 1) > 0.95 * way_back(96, 1e9, 1), f"{way_back(96, 10, 1):.0f} and {way_back(96, 12.8, 1):.0f} of {way_back(96, 1e9, 1):.0f}")
near("gripper: protection current of 250 units and of the factory's 500 (A)", (250 * 0.0065, 500 * 0.0065), (1.6, 3.25), 0.03)
expect("gripper: 200 units of 10 ms (s)", 200 * 0.01, 2)
if args.dataset:
    import pyarrow.parquet as pq
    table = pq.read_table(args.dataset)
    goal, state, episode = (table[c].to_pylist() for c in ("action", "observation.state", "episode_index"))
    expect("frames", len(goal), 11_939)
    step = [max(abs(b[j] - a[j]) for a, b, e, f in zip(state, state[1:], episode, episode[1:], strict=False) if e == f) for j in range(6)]
    gap = [[abs(g[j] - s[j]) for g, s in zip(goal, state, strict=True)] for j in range(6)]
    expect("shoulder_pan: largest move in one frame", step[0], 7.3, 0.05)
    expect("shoulder_pan: largest gap between target and arm", max(gap[0]), 28.5, 0.05)
    near("the other five: largest gap over largest move, smallest and largest of them", [f(max(gap[j]) / step[j] for j in range(1, 6)) for f in (min, max)], (3.9, 4.5), 0.05)
    expect("a limit 10 % above the largest move: frames clipped, shoulder_pan (%)", 100 * sum(g > 1.1 * step[0] for g in gap[0]) / len(goal), 22.5, 0.05)
    clipped = sum(any(gap[j][i] > 1.1 * step[j] for j in range(6)) for i in range(len(goal)))
    expect("at least one of the six clipped (%)", 100 * clipped / len(goal), 45, 0.05)
    first = {e: s for e, s in reversed(list(zip(episode, state, strict=True)))}
    away = sorted(max(abs(s[1] - first[e][1]) for s, f in zip(state, episode, strict=True) if f == e) for e in first)
    expect("shoulder_lift: farthest from the first pose, median of the 50 demonstrations", (away[24] + away[25]) / 2, 96, 0.5)
else:
    print("--  the 50 demonstrations: not measured again (--dataset)")

# ------------------------------------------------------------------ inference that takes longer than a tick
section("비동기 추론")
expect("300 ms in ticks", 300 / TICK, 9, 1e-9)
expect("synchronous: from one inference to the next (ms)", 50 * TICK + 300, 1967, 0.5)
expect("asynchronous, 10 targets left (ms)", (50 - 10) * TICK, 1333, 0.5)
expect("when the first new chunk takes over (ms)", (50 - 10) * TICK + 300, 1633, 0.5)
expect("10 targets last longer than the inference (ms)", 10 * TICK, 333, 0.5)
expect("g = 0.7 of a chunk of 50", 0.7 * 50, 35, 1e-9)
expect("0.5 s at 30 a second", 0.5 * 30, 15)
near("remote: the threshold after 300 ms and after 600 ms (targets)", [max(0.5 * 30, (ms + TICK) * 30 / 1000) for ms in (300, 600)], (15, 19), 1e-9)
near("the same (ms)", [ms + TICK for ms in (300, 600)], (333, 633), 0.5)
expect("question: 500 ms in ticks", 500 / TICK, 15, 1e-9)

# ------------------------------------------------------------------ joining a late chunk
section("늦게 온 덩어리를 잇기")


def blend(old: float, new: float, share: float = 0.5) -> float:
    return old + share * (new - old)


expect("targets of ticks 20 to 28", len(range(20, 20 + round(300 / TICK))), 9)
expect("half of 40 and 44 degrees", blend(40, 44), 42)
expect("half of -20 and 20 degrees", blend(-20, 20), 0)
near("question: ticks of 200 ms, and the tick when the chunk arrives", (200 / TICK, 40 + 200 / TICK), (6, 46), 1e-9)

# ------------------------------------------------------------------ the size of a model
section("모델의 크기")
MODELS = {"ACT": (0.08, 4), "SmolVLA": (0.45, 2), "π0": (3.3, 2), "OpenVLA": (7.541237184, 2)}          # parameters in billions, bytes of one
memory = {name: count * size for name, (count, size) in MODELS.items()}
near("memory (GB)", memory.values(), (0.32, 0.9, 6.6, 15.1), 0.05)
near("read once at 400 GB a second (ms)", [m / 400 * 1000 for m in memory.values()], (0.8, 2.3, 16.5, 38), 0.35)
expect("OpenVLA: seven readings (ms)", 7 * memory["OpenVLA"] / 400 * 1000, 264, 0.5)
expect("OpenVLA: actions in a second at most", 1000 / (7 * memory["OpenVLA"] / 400 * 1000), 3.8, 0.05)
near("π0: read for one chunk (GB), and the time (ms)", (3 * 2 + 0.3 * 2 * 10, (3 * 2 + 0.3 * 2 * 10) / 400 * 1000), (12, 30), 1e-9)
near("question: memory (GB) and one reading at 200 GB a second (ms)", (2 * 2, 2 * 2 / 200 * 1000), (4, 20))

# ------------------------------------------------------------------ calibration
section("보정")


def degrees(raw: float, low: float, high: float) -> float:
    return (raw - (low + high) / 2) * 360 / 4095


def arc(deg: float, radius: float = 30) -> float:
    return 2 * math.pi * radius * deg / 360


first, second, third = degrees(2500, 1000, 3000), degrees(2500, 1000, 2900), degrees(2500, 1100, 3000)
near("the angle of 2500 after three calibrations", (first, second, third), (43.96, 48.35, 39.56), 0.005)
near("how far they are apart", (second - first, first - third), (4.4, 4.4), 0.01)
expect("30 cm away (cm)", arc(second - first), 2.3, 0.05)
expect("the middle of 0 to 4095", 4095 / 2, 2047.5)
expect("dividing by 4096 instead of 4095 at 110 degrees", 110 - 110 * 4095 / 4096, 0.03, 0.005)

# ------------------------------------------------------------------ the camera
section("카메라 위치와 조명")
pixels = [500 * shift / 0.5 for shift in (0.01, 0.02, 0.05)]
near("shifts of 1, 2 and 5 cm (pixels)", pixels, (10, 20, 50), 1e-9)
near("errors of the joint (deg)", [p / 100 * 20 for p in pixels], (2, 4, 10), 1e-9)
near("30 cm away (cm)", [arc(p / 100 * 20) for p in pixels], (1.0, 2.1, 5.2), 0.05)
near("red of 0.8 and of 0.4 after normalization", [(v - 0.485) / 0.229 for v in (0.8, 0.4)], (1.38, -0.37), 0.005)

# ------------------------------------------------------------------ success rates
section("성공률과 신뢰 구간")


def wilson(good: int, tries: int, z: float = 1.96) -> tuple[float, float]:
    p, square = good / tries, z * z
    centre, half = (p + square / (2 * tries)) / (1 + square / tries), z / (1 + square / tries) * math.sqrt(p * (1 - p) / tries + square / (4 * tries * tries))
    return 100 * (centre - half), 100 * (centre + half)


def simple(good: int, tries: int, z: float = 2) -> tuple[float, float]:
    p = good / tries
    half = z * math.sqrt(p * (1 - p) / tries)
    return 100 * (p - half), 100 * (p + half)


def apart(good: int, other: int, tries: int) -> float:
    """z of the difference of two success rates with the same number of trials."""
    both = (good + other) / (2 * tries)
    return (good - other) / tries / math.sqrt(both * (1 - both) * 2 / tries)


for (good, tries), want in {(9, 10): (60, 98), (20, 25): (61, 91), (25, 25): (87, 100), (80, 100): (71, 87), (8, 10): (49, 94), (320, 400): (76, 84),
                            (15, 25): (41, 77), (60, 100): (50, 69), (66, 100): (56, 75), (7, 10): (40, 89), (1, 10): (2, 40), (56, 80): (59, 79), (24, 25): (80, 99)}.items():
    near(f"Wilson {good} / {tries}", [round(v) for v in wilson(good, tries)], want)
near("Wilson 99 / 100", wilson(99, 100), (94.6, 99.8), 0.05)
near("Wilson 100 / 100", wilson(100, 100), (96.3, 100), 0.05)
near("by hand: 20 / 25, 80 / 100", simple(20, 25) + simple(80, 100), (64, 96, 72, 88), 1e-9)
near("by hand: 99 / 100", simple(99, 100), (97, 101), 0.02)
near("by hand: the upper end of 9 / 10, the width of 25 / 25", (simple(9, 10)[1], simple(25, 25)[1] - simple(25, 25)[0]), (109, 0), 0.05)
expect("what Wilson adds to the successes and to the failures", 1.96 ** 2 / 2, 2, 0.1)
expect("five batches at 70 %: their mean", sum((7, 9, 6, 8, 5)) / 5, 7)
low, high = wilson(20, 25), wilson(80, 100)
near("widths of 20 / 25 and 80 / 100", (round(low[1]) - round(low[0]), round(high[1]) - round(high[0])), (30, 16))
near("20 and 15 of 25 overlap from .. to", (round(wilson(20, 25)[0]), round(wilson(15, 25)[1])), (61, 77))
holds("80 and 60 of 100 do not overlap", wilson(60, 100)[1] < wilson(80, 100)[0])
holds("80 and 66 of 100 overlap", wilson(66, 100)[1] > wilson(80, 100)[0])
expect("80 and 66 of 100: z of the difference", apart(80, 66, 100), 2.23, 0.005)
holds("20 and 15 of 25: the difference is no proof either", apart(20, 15, 25) < 1.96, f"z = {apart(20, 15, 25):.2f}")
holds("1 of 10 outside and 9 of 10 at the demonstrated places: apart", round(wilson(1, 10)[1]) < round(wilson(9, 10)[0]))
holds("question: 1 and then 8 of 10: apart", wilson(1, 10)[1] < wilson(8, 10)[0])
expect("question: four times as many trials", 25 * 4, 100)
expect("failures of the example", 2 + 1 + 1 + 1, 25 - 20)
near("the middle of the bounding box", ((200 + 240) / 2, (220 + 260) / 2), (220, 240))

CODE = HERE.parent / "code" / "real-robot"
run_again = subprocess.run([sys.executable, str(CODE / "wilson.py")], capture_output=True, text=True, encoding="utf-8", check=False)
holds("the code of the page prints what the page shows", run_again.returncode == 0 and run_again.stdout == (CODE / "wilson.txt").read_text(encoding="utf-8"), run_again.stdout.replace("\n", " | "))

# ------------------------------------------------------------------ what the class says
section("교안")
deck("hw2", 46, "2047", "범위의 한가운데")
deck("hw2", 48, "50 × 360 ÷ 4096")                                      # noqa: RUF001
deck("hw2", 53, "주기 = 0.02", "현재에서 5도까지만", "0.02초 = 1초에 50번", "max_relative_target")
deck("hw2", 54, "초당 264도", "초당 83도", "28.7도", "59ms")
deck("hw2", 60, "서보 6개가 각자 안쪽 고리")
deck("hw2", 66, "lerobot-calibrate", "두 단계")
deck("hw2", 68, "읽기만", "한 사람은 전원 스위치에 손", "버튼이 따로 없다", "팔을 손으로 받친다")
deck("hw2", 73, "힘을 빼면 떨어지니 그 자리에서 버티는 것이 안전")
deck("hw2", 74, "토크 끄기가 아니라 버티기", "스스로 다시 출발하지 않는다", "전원 차단")
deck("hw2", 79, "6개 동시 정지", "15A @7.4V", "16.2A", "5V 어댑터로 쓴다", "12V 5A 이상", "리더 팔은 늘 7.4V판")
deck("learn4", 6, "한 걸음 0.1rad(5.7도)까지")
deck("learn5", 8, "100Hz에서 2틱 = 20ms")
deck("learn5", 47, "자동 노출", "화이 트 밸런스를 고정하고 실물 사진 몇 장으로 확인")
deck("learn5", 56, "앞 단계가 기대대로일 때만 다음으로", "한계를 낮게 걸고, 목표를 천천히 주고, 잘 되면 조금씩 푼다")
deck("learn5", 58, "39/40")
deck("field3", 49, "x 2cm, y 1.5cm")
deck("field3", 9, "같은 자리에서 두 번 실패", "더 건드리지 않고 까닭을 남김")
deck("field3", 50, "80/80", "20/20", "56/80", "5/20", "부딪힘 33, 빈손 21, 길을 찾지 못함 2", "한 판은 운이다")
deck("field3", 55, "물건 40/40", "카메라 받침만: 33/40")
deck("field3", 56, "(+2, +1.5)cm", "다시 재도 같은 방향으로 같은 만큼 틀린다")

# ------------------------------------------------------------------ the figures
section("그림")


def figure(name: str) -> ET.Element:
    return ET.parse(FIGURES / f"{name}.svg").getroot()


def labels(name: str) -> str:
    return " | ".join("".join(t.itertext()).strip().replace("−", "-") for t in figure(name).iter(SVG + "text"))  # noqa: RUF001


def curves(name: str) -> list[list[tuple[float, float]]]:
    return [[tuple(map(float, p.split(","))) for p in e.get("points").split()] for e in figure(name).iter(SVG + "polyline")]


def bars(name: str, **wanted: str) -> list[tuple[float, float]]:
    """Left end and width of the bars with these attributes, in the order of the file."""
    return [(float(e.get("x")), float(e.get("width"))) for e in figure(name).iter(SVG + "rect") if all(e.get(k) == v for k, v in wanted.items())]


for name, words in {
        "workflow": ("5자리 × 10번 = 50개", "8초 × 30fps = 240", "프레임 12,000개", "목표 100개", "1초에 30개씩", "3.3초", "20 / 25 = 80%", "61~91%"),  # noqa: RUF001
        "control-loop": ("33.3ms", "목표 100개", "100개 = 약 3.3초"), "servo-tracking": ("2°", "7°", "여기서 새 덩어리"),
        "step-limit": ("5틱(167ms)", "10틱(333ms)", "150°", "75°"), "async-timeline": ("50개(1,667ms)", "1,333ms", "10개가 남았을 때", "추론 300ms"),
        "chunk-merge": ("300ms = 9틱", "틱 29에 도착", "앞 9개", "-20 + 0.5 × (20 - (-20)) = 0°"),  # noqa: RUF001
        "model-size": ("0.32GB", "0.9GB", "6.6GB", "15.1GB", "0.8ms", "2.3ms", "16.5ms", "38ms × 7번 = 264ms", "33.3ms"),  # noqa: RUF001
        "calibration": ("43.96°", "48.35°", "4.4°", "2.3cm", "100눈금"), "camera-shift": ("500 × 0.01 ÷ 0.5 = 10픽셀", "2°", "약 1cm"),  # noqa: RUF001
        "interval-width": ("49%", "94%", "61%", "91%", "71%", "87%", "76%", "84%"), "trial-protocol": ("A: ACT",),
        "failure-types": ("성공 20", "실패 5"), "coverage-test": ("10번 가운데 9번", "10번 가운데 7번", "10번 가운데 1번"),
        "two-setups": ("(200, 220), (240, 260)", "(220, 240)", "크기 40 · 각도 10°")}.items():
    missing = [w for w in words if w not in labels(name)]
    holds(f"{name}: the labels carry the numbers of the text", not missing, f"lacks {missing}" if missing else "")

steps, arm, steps_two, arm_two = curves("servo-tracking")
near("servo-tracking: the arm above (deg)", [30 + (166 - y) / 19 for _, y in arm], late([31, 32, 33, 34, 35, 35, 35, 35], 30))
near("servo-tracking: the target above (deg)", [30 + (166 - y) / 19 for _, y in steps[::2]], (31, 32, 33, 34, 35, 35, 35, 35))
wanted = [37, 38, 39, 40, 46, 47, 48, 49]
near("servo-tracking: the target below (deg)", [35 + (356 - y) / 9.5 for _, y in steps_two[::2]], wanted)
near("servo-tracking: the arm below (deg)", [35 + (356 - y) / 9.5 for _, y in arm_two], [35, 36, *wanted[:-2]])
quick, slow = curves("step-limit")
near("step-limit: the quick arm (deg)", [30 + (222 - y) / 6.4 for _, y in quick], run(1)[0] + [55] * 5)
near("step-limit: the late arm (deg)", [30 + (222 - y) / 6.4 for _, y in slow], run(2)[0])
second_of = 127.5                                                      # pixels of one second in async-timeline
row = bars("async-timeline", height="14")
near("async-timeline: the inferences start at (ms)", [(x - 100) / second_of * 1000 for x, _ in row], (1667, 3633, 1333, 2667), 1)
near("async-timeline: and last (ms)", [w / second_of * 1000 for _, w in row], [300] * 4, 0.1)
sizes = bars("model-size", height="20")
near("model-size: memory (GB)", [w / 12.25 for _, w in sizes[:4]], (0.32, 0.9, 6.6, 15.1), 0.03)
near("model-size: one reading (ms); the first bar is drawn 2 pixels wide to be seen", [w / 1.86 for _, w in sizes[5:8]], (2.25, 16.5, 37.7), 0.03)
expect("model-size: seven readings (ms)", (sizes[7][1] + sizes[8][1]) / 1.86, 264, 0.5)
pixel = bars("calibration", height="22")
near("calibration: the ranges (raw)", [v for x, w in (pixel[1], pixel[3]) for v in ((x - 70) / 520 * 4095, (x + w - 70) / 520 * 4095)], (1000, 3000, 1000, 2900), 0.5)
rows = bars("interval-width", height="18")
grid = sorted(float(e.get("x1")) for e in figure("interval-width").iter(SVG + "line") if e.get("x1") == e.get("x2"))
scale = (grid[-1] - grid[0]) / 60
near("interval-width: the intervals (%)", [40 + (v - grid[0]) / scale for x, w in rows for v in (x, x + w)],
     [v for pair in ((8, 10), (20, 25), (80, 100), (320, 400)) for v in wilson(*pair)], 0.1)
parts = bars("failure-types", height="34")
near("failure-types: failures of 25", [round((w + 2) / 22.4) for _, w in parts], (20, 2, 1, 1, 1))
near("chunk-merge: ticks of the parts", [10 + (x - 70) / 13.25 for x, _ in bars("chunk-merge", height="18")], (10, 29, 20, 29), 1e-6)
order = re.findall(r"\| (\d+) \| ([AB]) \| ([AB])", " | " + labels("trial-protocol").replace(" | ", " |  ").replace("|  ", "| "))
holds("trial-protocol: 25 places, the first one changes each time", [a for _, a, _ in order] == ["A" if n % 2 == 0 else "B" for n in range(25)], f"{len(order)} places")

print("\n" + ("OK" if not failed else "differs: " + "; ".join(failed)))
sys.exit(1 if failed else 0)
