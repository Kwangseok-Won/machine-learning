"""Every number of the lesson sim2real-locomotion computed again, and what the class measured looked up (standard library only).

    python check/sim2real-locomotion.py                                  last line OK, or the values that differ
    python check/sim2real-locomotion.py --actuator anydrive_v3_lstm.pt   also runs the published actuator network again

The values are those of our page. Numbers from papers and from the code of legged_gym are not computed here:
check/sim2real-locomotion.md names the place of each. The file of the network is resources/actuator_nets/anydrive_v3_lstm.pt
of https://github.com/leggedrobotics/legged_gym (BSD-3, 16,648 bytes). It is read as a zip archive of raw numbers, so no
code in it runs. Without it, the drawn curve is compared with the values written down below.
"""
import argparse
import json
import math
import re
import sys
import xml.etree.ElementTree as ET
import zipfile
from array import array
from pathlib import Path

HERE = Path(__file__).resolve().parent
FIGURES = HERE.parent / "figures" / "sim2real-locomotion"
DECKS = HERE.parent.parent / "decks" / "data"
SVG = "{http://www.w3.org/2000/svg}"
G = 9.81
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
parser.add_argument("--actuator", type=Path)
args = parser.parse_args()

# ------------------------------------------------------------------ what the policy takes and gives
section("걷는 정책이 받는 것과 내는 것")
expect("numbers in the observation on flat ground", 3 * 4 + 12 * 3, 48)
expect("points of the terrain in the code: 17 x 11", 17 * 11, 187)


def pd(target: float, q: float, dq: float, kp: float, kd: float) -> float:
    return kp * (target - q) - kd * dq


target = -1.5 + 0.25 * 0.4
near("knee of A1, a = 0.4: target (rad), difference (rad), torque (N m)", (target, target + 1.45, pd(target, -1.45, 0, 20, 0.5)), (-1.4, 0.05, 1.0), 1e-12)
target = -1.5 + 0.25 * -0.8
near("the same knee, a = -0.8, moving at -2 rad/s: target, P part, D part, torque", (target, 20 * (target + 1.6), 0.5 * -2, pd(target, -1.6, -2, 20, 0.5)), (-1.7, -2, -1, -1), 1e-12)
expect("question: thigh of A1 (N m)", pd(0.8 + 0.25 * -0.4, 0.75, 0, 20, 0.5), -1, 1e-12)
expect("steps of the physics during one action", 0.02 / 0.005, 4, 1e-12)
expect("one radian (deg)", math.degrees(1), 57.3, 0.05)

# ------------------------------------------------------------------ the reward
section("걷기의 보상")


def tracking(v: float, command: float = 0.5) -> float:
    return math.exp(-(v - command) ** 2 / 0.25)


def reward(v: float, vz: float, torques: float, change: float) -> tuple[float, ...]:
    parts = (tracking(v), -2 * vz ** 2, -0.0002 * torques, -0.01 * change)
    return (*parts, sum(parts))


near("way of walking 1", reward(0.4, 0.1, 500, 2), (0.9608, -0.02, -0.1, -0.02, 0.8208), 5e-5)
near("way of walking 2", reward(0.7, 0.3, 1500, 10), (0.8521, -0.18, -0.3, -0.1, 0.2721), 5e-5)
one, two = reward(0.4, 0.1, 500, 2), reward(0.7, 0.3, 1500, 10)
expect("difference of the two speed scores", one[0] - two[0], 0.11, 0.005)
expect("the first reward over the second", one[4] / two[4], 3, 0.05)
near("speed scores at 0.5, 0.4, 0.3, 0.2, 0 m/s", [tracking(v) for v in (0.5, 0.4, 0.3, 0.2, 0)], (1, 0.9608, 0.8521, 0.6977, 0.3679), 5e-5)
near("0.1 too slow and 0.1 too fast give the same score", (tracking(0.4), tracking(0.6)), (0.9608, 0.9608), 5e-5)
near("feet in the air for 0.7 s and 0.3 s", (0.7 - 0.5, 0.3 - 0.5), (0.2, -0.2), 1e-12)
near("fall: 1000 steps, 100 steps, lost", (0.8208 * 1000, 0.8208 * 100, 0.8208 * 900), (820.8, 82.08, 738.72), 1e-9)
near("a policy with -0.1 per step: 1000 steps, 10 steps", (-0.1 * 1000, -0.1 * 10), (-100, -1), 1e-9)
expect("1000 steps (s)", 1000 * 0.02, 20, 1e-12)
expect("question", reward(0.5, 0.2, 1000, 4)[4], 0.68, 1e-12)

# ------------------------------------------------------------------ the reality gap
section("현실 차이의 다섯 원인")
steps = 1500 * 4096 * 24
near("steps of one iteration, of 1500", (4096 * 24, steps), (98304, 147456000))
expect("one robot at 50 steps a second (days)", steps * 0.02 / 86400, 34, 0.2)
near("weight of 12 kg, half of it (N)", (12 * G, 12 * G / 2), (118, 60), 1.2)
near("friction limits at 1.0, 0.8, 0.7, 0.6 (N)", [mu * 60 for mu in (1.0, 0.8, 0.7, 0.6)], (60, 48, 42, 36), 1e-9)
holds("45 N holds at 1.0 and 0.8, slips at 0.7 and 0.6", [mu * 60 >= 45 for mu in (1.0, 0.8, 0.7, 0.6)] == [True, True, False, False])
near("20% more torque: N m, rad, deg", (6 * 1.2, 1.2 / 20, math.degrees(0.06)), (7.2, 0.06, 3.4), 0.05)
expect("question", 30 / 60, 0.5)


def tilt(strength: float, delay: int, start: float = 4.0, n: int = 9) -> list[float]:
    """The tilt when a command -strength * tilt arrives `delay` steps late; before step 0 the tilt was `start` as well."""
    x = [start] * (delay + 1)
    for _ in range(n - 1):
        x.append(x[-1] - strength * x[-1 - delay])
    return x[delay:]


near("no delay, all of it", tilt(1, 0, n=4), (4, 0, 0, 0))
near("one step late, all of it", tilt(1, 1), (4, 0, -4, -4, 0, 4, 4, 0, -4))
near("one step late, half of it", tilt(0.5, 1, n=8), (4, 2, 0, -1, -1, -0.5, 0, 0.25))
for delay, written in enumerate((2, 1, 0.618, 0.445)):
    limit = 2 * math.cos(delay * math.pi / (2 * delay + 1))
    expect(f"limit of the strength at a delay of {delay} steps", limit, written, 5e-4)
    calm, wild = (max(map(abs, tilt(limit * f, delay, n=6000)[-50:])) for f in (0.99, 1.01))
    holds("   1% under it the tilt dies away, 1% over it it grows", calm < 0.1 and wild > 100, f"{calm:.2g} and {wild:.2g}")
deck("learn5", 5, "동역학", "행동", "센서", "시각")
deck("learn5", 6, "맞추기", "견디기")
deck("learn5", 18, "지연 : 0 → 2 | 3.30도 | 9.38도, 4/4", "마찰 : 0 → 0.25 | 5.03도 | 3.73도, 0/4")
deck("learn5", 10, "평균 오차 3.65도")
deck("learn5", 32, "kp=110, kd=8", "kp=40, kd=4", "39/40", "0/40")

# ------------------------------------------------------------------ the actuator network
section("actuator network")
expect("question: samples of 12 joints, 400 a second, 4 minutes", 400 * 240 * 12, 1152000)
expect("1.5 m/s over 1.2 m/s", 1.5 / 1.2 - 1, 0.25, 1e-12)
expect("the PD formula for 0.1 rad (N m)", 80 * 0.1, 8, 1e-12)
expect("the PD formula for 0.05 rad and 1 rad/s (N m)", 80 * 0.05 - 2 * 1.0, 2, 1e-12)
deck("learn5", 21, "남은 차이 0.31도", "각도 잡음 0.3도")
deck("learn5", 22, "0.34도", "7.04도")
deck("learn5", 23, "들뜸(excitation)", "골고루")
deck("hw2", 60, "SO-101: 서보 6개가 각자 안쪽 고리", "50Hz")

# What the network answered on 2026-12-23: torque after the target jumps by 0.1 rad while the joint is held, every 5 ms from
# the jump on; and for the last input (0.05 rad, 1.0 rad/s) after two different motions.
STEP = [0.14, 0.98, 2.69, 4.84, 7.00, 8.87, 10.27, 11.14, 11.52, 11.50, 11.19, 10.72, 10.19, 9.69, 9.27, 8.95, 8.74, 8.63, 8.59, 8.61,
        8.67, 8.74, 8.82, 8.89, 8.94, 8.98, 9.00, 9.01, 9.01, 9.00, 9.00]
END, APPROACH, CHASE = 8.98, 0.81, -0.36


class Network:
    """Two LSTM layers of 8 and one linear layer, 969 numbers, in plain Python."""

    def __init__(self, path: Path):
        with zipfile.ZipFile(path) as z:
            root = next(n for n in z.namelist() if n.endswith("data.pkl"))[:-len("data.pkl")]
            raw = [array("f", z.read(f"{root}data/{i}")) for i in range(12)]
        self.scale_in, self.scale_out = raw[0], raw[1][0]
        rows = lambda a, width: [a[i:i + width] for i in range(0, len(a), width)]  # noqa: E731
        self.layers = [(rows(raw[2], 2), rows(raw[3], 8), raw[4], raw[5]), (rows(raw[6], 8), rows(raw[7], 8), raw[8], raw[9])]
        self.out, self.bias = raw[10], raw[11][0]
        self.size = sum(len(a) for a in raw[2:])

    def run(self, history: list[tuple[float, float]]) -> list[float]:
        h, c, torque = [[0.0] * 8, [0.0] * 8], [[0.0] * 8, [0.0] * 8], []
        for pair in history:
            x = [v * s for v, s in zip(pair, self.scale_in, strict=True)]
            for k, (wx, wh, bx, bh) in enumerate(self.layers):
                z = [sum(a * b for a, b in zip(wx[r], x, strict=True)) + sum(a * b for a, b in zip(wh[r], h[k], strict=True)) + bx[r] + bh[r] for r in range(32)]
                gate = [1 / (1 + math.exp(-v)) for v in z]
                c[k] = [gate[8 + i] * c[k][i] + gate[i] * math.tanh(z[16 + i]) for i in range(8)]
                h[k] = [gate[24 + i] * math.tanh(c[k][i]) for i in range(8)]
                x = h[k]
            torque.append(self.scale_out * (sum(a * b for a, b in zip(self.out, x, strict=True)) + self.bias))
        return torque


if args.actuator:
    network = Network(args.actuator)
    expect("numbers in the network", network.size, 969)
    after = network.run([(0.0, 0.0)] * 200 + [(0.1, 0.0)] * 200)[200:]
    near("target jumps by 0.1 rad, joint held: every 5 ms (N m)", after[:len(STEP)], STEP, 0.006)
    expect("the same after a second", after[-1], END, 0.006)
    coming = network.run([(0.05 + 0.005 * k, 1.0) for k in range(60, -1, -1)])
    expect("the last input (0.05, 1.0) after coming at 1 rad/s to a target that stands still", coming[-1], APPROACH, 0.006)
    chasing = network.run([(0.05, 1.0)] * 200)
    expect("the same input after chasing a target that runs ahead at 1 rad/s", chasing[-1], CHASE, 0.006)
else:
    print("--  the network was not run again (--actuator <file>); its curve is compared with the values written in this script")
near("written in the text: at once, after 10, 20, 40 ms, in the end (N m)", (STEP[0], STEP[2], STEP[4], max(STEP), END), (0.1, 2.7, 7.0, 11.5, 9), 0.05)
expect("the largest torque comes after (ms)", 5 * STEP.index(max(STEP)), 40)

# ------------------------------------------------------------------ randomization
section("도메인 무작위화")
FORCE = {"A": 55, "B": 45, "C": 35, "D": 10}


def mean(way: str, frictions) -> float:
    return sum(FORCE[way] / 100 if FORCE[way] <= mu * 60 + 1e-9 else -1 for mu in frictions) / len(frictions)


for name, frictions, written, best in (("0.6~1.2", (0.6, 0.8, 1.0, 1.2), (-0.225, 0.0875, 0.35, 0.10), "C"), ("0.95~1.05", (0.95, 1.0, 1.05), (0.55, 0.45, 0.35, 0.10), "A"),
                                       ("0.2~1.4", (0.2, 0.6, 1.0, 1.4), (-0.225, -0.275, 0.0125, 0.10), "D")):
    scores = [mean(w, frictions) for w in FORCE]
    near(f"mean scores of A, B, C, D over {name}", scores, written, 1e-12)
    holds(f"   the best is {best}", max(FORCE, key=lambda w: mean(w, frictions)) == best)
holds("on friction 1.0 alone A is the best", max(FORCE, key=lambda w: mean(w, (1.0,))) == "A")
holds("on friction 0.7: A slips, C and D hold", (mean("A", (0.7,)), mean("C", (0.7,)), mean("D", (0.7,))) == (-1, 0.35, 0.1))
near("C and D slower than A on 1.0 (%)", (100 * (0.55 - 0.35) / 0.55, 100 * (0.55 - 0.10) / 0.55), (36, 82), 0.5)
near("question: A, B, C over 0.7, 1.0, 1.3", [mean(w, (0.7, 1.0, 1.3)) for w in "ABC"], (0.033, -0.033, 0.35), 5e-4)
near("friction range of the flat configuration", ((0 + 1) / 2, (1.5 + 1) / 2), (0.5, 1.25))
near("masses of the figure (kg)", (6 * 1.10, 6 * 0.85, 6 * 1.02), (6.6, 5.1, 6.12), 1e-9)
deck("learn5", 34, "9.44도, 39/40 | 10.62도, 37/40", "8.19도, 32/40 | 9.12도, 27/40", "6.23도, 0/40 | 7.63도, 5/40", "7.29도, 1/40 | 9.13도, 17/40")
deck("learn5", 31, "흔든 팔 20대")
deck("learn5", 58, "궂은 날에 버틴 것은 (라)", "8.68도, 1/40")
deck("learn5", 60, "아는 것은 맞추고, 모르는 것은 흔든다")

# ------------------------------------------------------------------ noise and delay
section("관측 잡음과 지연을 넣고 배우기")
read = (0.04, -0.03, 0.05, -0.05, 0.02)
actions = {g: [-g * r for r in read] for g in (10, 2)}
near("ten times", actions[10], (-0.4, 0.3, -0.5, 0.5, -0.2), 1e-12)
near("twice", actions[2], (-0.08, 0.06, -0.1, 0.1, -0.04), 1e-12)
change = {g: sum((b - a) ** 2 for a, b in zip(actions[g], actions[g][1:], strict=False)) for g in (10, 2)}
near("squared changes, and their ratio", (change[10], change[2], change[10] / change[2]), (2.62, 0.1048, 25), 1e-9)
near("question (rad/s)", (2 - 1.5, 2 + 1.5), (0.5, 3.5))
expect("two steps of delay (s)", 2 * 0.02, 0.04, 1e-12)
deck("learn5", 35, "reset", "self.최대_지연")
deck("learn5", 36, "버틴 걸음 1000", "버틴 걸음 16", "버틴 걸음 13", "버틴 걸음 12", "±30%")
deck("learn5", 42, "늦음")
deck("learn5", 43, "관측 잡음 주입", "행동 지연과 필터", "행동 한계")

# ------------------------------------------------------------------ terrain
section("지형 curriculum")
near("height of a stair at levels 0, 5, 9 (cm)", [100 * (0.05 + 0.18 * i / 10) for i in (0, 5, 9)], (5, 14, 21.2), 1e-9)
expect("terrain kinds together (%)", 10 + 10 + 35 + 25 + 20, 100)


def next_level(distance: float, command: float) -> int:
    """legged_robot.py, _update_terrain_curriculum: +1, 0 or -1."""
    up = distance > 8 / 2
    return 1 if up else -1 if distance < command * 20 * 0.5 else 0


near("the least distance at 0.3 and 0.5 m/s (m)", (0.3 * 20 * 0.5, 0.5 * 20 * 0.5), (3, 5), 1e-12)
holds("0.3 m/s: 2.9 m goes down, 3.5 m stays, 4.1 m goes up", [next_level(d, 0.3) for d in (2.9, 3.5, 4.1)] == [-1, 0, 1])
holds("question: 0.5 m/s, 4.5 m goes up, 3 m goes down", [next_level(d, 0.5) for d in (4.5, 3)] == [1, -1])
holds("from 0.4 m/s on, whoever does not go up goes down", all(next_level(d / 100, 0.41) for d in range(800)))

# ------------------------------------------------------------------ teacher and student
section("teacher-student 학습")
best = [max(mean(w, (mu,)) for w in FORCE) for mu in (0.6, 0.8, 1.0, 1.2)]
near("the best way on every floor, and the mean", (*best, sum(best) / 4), (0.35, 0.45, 0.55, 0.55, 0.475), 1e-12)
near("history: 100 steps and 1 step at 50 a second; 50 steps at 50 and at 100 a second (s)", (100 * 0.02, 0.02, 50 / 50, 50 / 100), (2, 0.02, 1, 0.5), 1e-12)
expect("numbers that RMA shortens", 3 + 12 + 1 + 1, 17)
deck("learn4", 23, "DAgger", "전문가")
deck("learn3c", 53, "ANYmal", "Hwangbo", "actuator network")
deck("learn3c", 109, "Rudin", "4분 안쪽", "9개")
deck("learn5", 56, "토크 끄고 읽기", "약한 힘, 작은 움직임")

# ------------------------------------------------------------------ the figures
section("그림")


def figure(name: str) -> ET.Element:
    return ET.parse(FIGURES / f"{name}.svg").getroot()


def labels(name: str) -> str:
    return " | ".join("".join(t.itertext()).strip().replace("−", "-") for t in figure(name).iter(SVG + "text"))  # noqa: RUF001


def curves(name: str) -> list[list[tuple[float, float]]]:
    return [[tuple(map(float, p.split(","))) for p in e.get("points").split()] for e in figure(name).iter(SVG + "polyline")]


for name, words in {
        "action-to-torque": ("0.4", "× 0.25", "-1.4rad", "0.05rad", "1.0N·m"), "walking-loop": ("관측 48개", "행동 12개", "0.005초에 한 번", "물리 계산 × 4"),  # noqa: RUF001
        "reward-terms": ("0.9608 - 0.02 - 0.1 - 0.02 = 0.8208", "0.8521 - 0.18 - 0.3 - 0.1 = 0.2721"), "fall-return": ("820.8", "82.08", "738.72"),
        "gap-sources": ("60N", "42N", "7.2N·m", "0.06rad", "±0.05rad", "3.55N·m"), "friction-slip": ("60N", "48N", "42N", "36N", "미는 힘 45N"),
        "actuator-net": ("입력 2개", "은닉 상태 8개", "관절 12개"), "actuator-step": ("PD 식", "8N·m", "11.5N·m"),
        "dr-episodes": ("6.6kg", "5.1kg", "6.12kg", "0.6~1.2"), "dr-policies": ("-0.225", "0.0875", "0.35", "미끄러짐 -1"), "dr-range": ("실제 μ 0.7", "0.35m/s", "0.10m/s"),
        "obs-noise": ("-0.40", "0.30", "-0.50", "0.50", "-0.20", "2.62", "0.1048"), "latency": ("k = 2걸음", "0.04초"),
        "terrain-curriculum": ("5cm", "14cm", "21.2cm", "칸의 가운데에서 4m", "단계 0보다 아래는 없음"), "teacher-student": ("100걸음 = 2초", "student만")}.items():
    missing = [w for w in words if w not in labels(name)]
    holds(f"{name}: the labels carry the numbers of the text", not missing, f"lacks {missing}" if missing else "")
drawn = curves("latency-oscillation")
for line, numbers in zip(drawn, (tilt(1, 0), tilt(1, 1), tilt(0.5, 1)), strict=True):
    near("latency-oscillation: a drawn curve (deg)", [(150 - y) / 20 for _, y in line], numbers, 0.011)
bars = [e for e in figure("friction-slip").iter(SVG + "rect") if e.get("width") == "70"]
near("friction-slip: bars (N)", [float(e.get("height")) / 2.6 for e in bars], (60, 48, 42, 36), 0.01)
stairs = [float(e.get("height")) for e in figure("terrain-curriculum").iter(SVG + "rect") if e.get("width") == "30"]
near("terrain-curriculum: stairs of 11 per cm (cm)", [h / 11 for h in stairs], [5 + 1.8 * i for i in range(10)], 0.01)
whole = [float(e.get("width")) / 420 for e in figure("reward-terms").iter(SVG + "rect") if e.get("height") == "32" and e.get("x") == "130"]
near("reward-terms: whole bars", whole, (0.9608, 0.8521), 5e-4)
marks = [(float(e.get("x1")) - 130) / 420 for e in figure("reward-terms").iter(SVG + "line") if e.get("stroke-width") == "2"]
near("reward-terms: where the reward ends", marks, (0.8208, 0.2721), 1e-3)
ranges = [(float(e.get("x")) / 250 - 0.28, (float(e.get("x")) + float(e.get("width"))) / 250 - 0.28) for e in figure("dr-range").iter(SVG + "rect") if e.get("height") == "18"]
near("dr-range: ends of the ranges", [v for r in ranges for v in r], (0.95, 1.05, 0.6, 1.2, 0.2, 1.4), 1e-6)
step = max(curves("actuator-step"), key=len)
near("actuator-step: the drawn curve (N m)", [(260 - y) / 17.5 for _, y in step], STEP, 0.02)
near("actuator-step: its times (ms)", [(x - 70) / 3.6 for x, _ in step], [5 * i for i in range(len(STEP))], 0.02)

print("\n" + ("OK" if not failed else "differs: " + "; ".join(failed)))
sys.exit(1 if failed else 0)
