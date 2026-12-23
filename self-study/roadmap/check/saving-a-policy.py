"""The numbers of the part saving-a-policy computed again (standard library only).

    python check/saving-a-policy.py            prints what was compared; last line OK, or what differs

The policy of the .pt file runs here a second time, written apart from the script of the page: plain Python, the 8,963
numbers from widgets/saving-a-policy/data.json. It is held against the reference that PyTorch and MuJoCo wrote
(check/saving-a-policy.json) and against what the text says about angles, rounding and speeds. What needs hundreds of
episodes (361 start angles, 100 draws of noise) is done by check/saving-a-policy.js.
"""
import base64
import json
import math
import re
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
KIT = HERE.parent
CODE = KIT / "code" / "saving-a-policy"
LESSON = (KIT / "lessons" / "saving-a-policy.md").read_text(encoding="utf-8")
DECK = json.loads((KIT.parent / "decks" / "data" / "learn3c.json").read_text(encoding="utf-8"))["pages"]
DATA = json.loads((KIT / "widgets" / "saving-a-policy" / "data.json").read_text(encoding="utf-8"))
WANTED = json.loads((HERE / "saving-a-policy.json").read_text(encoding="utf-8"))
failed: list[str] = []


def ok(what: str, good: bool, seen: object = "") -> None:
    print(f"{'ok ' if good else 'BAD'} {what}{'' if good else f': {seen}'}")
    if not good:
        failed.append(what)


def near(what: str, value: float, want: float, tolerance: float) -> None:
    ok(f"{what}: {value:.6g} (written {want:g})", abs(value - want) <= tolerance, value)


def out(name: str) -> str:
    return (CODE / f"{name}.txt").read_text(encoding="utf-8")


def says(what: str, *words: str) -> None:
    missing = [w for w in words if w not in LESSON]
    ok(f"the text says {what}", not missing, missing)


def deck(page: int, *words: str) -> None:
    text = re.sub(r"\s+", " ", DECK[page - 1]["text"])
    missing = [w for w in words if w not in text]
    ok(f"deck page {page}: {', '.join(words)[:110]}", not missing, missing)


def section(name: str) -> None:
    print(f"\n[{name}]")


# ------------------------------------------------------------------ names, shapes, bytes
section("숫자와 파일")


def layers(inputs: int, hidden: int, outputs: int) -> list[int]:
    return [inputs * hidden + hidden, hidden * hidden + hidden, hidden * outputs + outputs]


near("mean network, layer by layer", sum(layers(3, 64, 1)), 4481, 0)
ok("256, 4,160 and 65", layers(3, 64, 1) == [256, 4160, 65], layers(3, 64, 1))
near("the whole model", 2 * sum(layers(3, 64, 1)) + 1, 8963, 0)
near("question: four inputs", sum(layers(4, 64, 1)), 4545, 0)
near("question: layers of 32", 2 * sum(layers(3, 32, 1)) + 1, 2435, 0)
listed = re.findall(r"^(\S+) +(\([\d, ]+\)) +([\d,]+)$", out("list_numbers"), re.MULTILINE)
sizes = [math.prod(int(n) for n in re.findall(r"\d+", shape)) for _, shape, _ in listed]
ok("13 names whose shapes give the numbers beside them", len(listed) == 13 and [f"{n:,}" for n in sizes] == [count for *_, count in listed], listed)
ok("the page's figure reads the same tensors", [[name, [int(n) for n in re.findall(r"\d+", shape)]] for name, shape, _ in listed] == DATA["tensors"])
entries = {name: int(size.replace(",", "")) for name, size in re.findall(r"^  swingup_policy/(\S+) +([\d,]+) bytes  stored$", out("open_as_zip"), re.MULTILINE)}
stored = [entries[f"data/{i}"] for i in range(13)]
ok("19 files in the archive, none compressed", len(entries) == 19, len(entries))
ok("one file per tensor, four bytes per number", stored == [4 * n for n in sizes], stored)
near("bytes of the numbers", sum(stored), 35852, 0)
near("names and lists of the archive", 41217 - sum(stored), 5365, 0)
near("numbers in the second file", 768 / 4, 192, 0)
near("safetensors: length, header, numbers", 8 + 1040 + 35852, 36900, 0)
ok("as the script printed it", "36,900 bytes = 8 + 1,040 (header) + 35,852 (numbers)" in out("safetensors_file"))
deck(123, "8963개 = 평균망 4481 + 로그 표준편차 1 + 가치망 4481", "299008걸음")
deck(125, "설계도(구조)가 저장 때와 다르다")
deck(62, "정책망")
deck(104, "저장할 때 정책과 함께 통계도 저장한다")

# ------------------------------------------------------------------ the policy, in plain Python
section("그림")
raw = base64.b64decode(DATA["numbers"])
NUMBERS = list(struct.unpack(f"<{len(raw) // 4}f", raw))
ok("8,963 numbers in the page", len(NUMBERS) == 8963)
first = [round(x, 4) for x in NUMBERS[1:4]]
ok("read by hand: the first three numbers of data/1", str(first) in out("read_by_hand"), first)
BODY = DATA["pendulum"]


def policy(numbers: list[float], start: int = 1):
    """The function of three inputs behind 4,481 numbers that begin at `start`: 1 for the policy, 4482 for the value network."""
    cut, at = [], start
    for size in (192, 64, 4096, 64, 64, 1):
        cut.append(numbers[at:at + size])
        at += size
    w1, b1, w2, b2, w3, b3 = cut
    rows1 = [(w1[3 * i], w1[3 * i + 1], w1[3 * i + 2], b1[i]) for i in range(64)]
    rows2 = [w2[64 * i:64 * i + 64] for i in range(64)]

    def forward(a: float, b: float, c: float) -> float:
        x = [math.tanh(p * a + q * b + r * c + s) for p, q, r, s in rows1]
        return b3[0] + sum(w * math.tanh(s + sum(p * q for p, q in zip(row, x, strict=True))) for w, s, row in zip(w3, b2, rows2, strict=True))
    return forward


def single(x: float) -> float:
    return struct.unpack("<f", struct.pack("<f", x))[0]


def swing(forward, angle: float, speed: float = 0.0, steps: int = 600) -> list[tuple[float, float, float]]:
    """(angle, speed, torque) before every step of 0.01 s: a rod with a mass, gravity, damping and the policy's torque."""
    trace = []
    for _ in range(steps + 1):
        torque = 2.0 * min(1.0, max(-1.0, forward(single(math.cos(angle)), single(math.sin(angle)), single(speed))))
        trace.append((angle, speed, torque))
        speed += 0.01 * (torque - BODY["damping"] * speed - BODY["gravity"] * math.sin(angle)) / (BODY["inertia"] + 0.01 * BODY["damping"])
        angle += 0.01 * speed
    return trace


def off(angle: float) -> float:
    """Degrees away from upright."""
    return abs(math.degrees(math.remainder(angle - math.pi, 2 * math.pi)))


def stands(trace: list[tuple[float, float, float]]) -> bool:
    return all(off(angle) < 10 for angle, *_ in trace[-100:])


near("inertia of a rod end with 1 kg at 0.5 m and more", BODY["inertia"], 0.2515, 0.00005)
near("gravity's torque lying flat", BODY["gravity"], 4.9295, 0.00005)
mean, critic = policy(NUMBERS), policy(NUMBERS, 4482)
gap = max(abs(mean(*o) - a) for o, a in zip(WANTED["observations"], WANTED["actions"], strict=True))
ok(f"200 observations: the policy within {gap:.1e} of PyTorch", gap < 5e-7, gap)
gap = max(abs(critic(*o) - v) for o, v in zip(WANTED["observations"], WANTED["values"], strict=True))
ok(f"and the value network within {gap:.1e}", gap < 1e-5, gap)
trace = swing(mean, DATA["start"]["angle"], DATA["start"]["speed"])
gap = max(math.degrees(abs(trace[50 * i][0] - row[0])) for i, row in enumerate(WANTED["tests"][0]))
ok(f"the first test episode within {gap:.1e} degrees of MuJoCo", gap < 1.1e-6, gap)
top = next(i for i, (angle, *_) in enumerate(trace[1:], 1) if off(angle) < 10)
near("upright after, in s", top * 0.01, 3.36, 0.001)
near("it comes into the last 10 degrees with, in rad/s", abs(trace[top][1]), 0.35, 0.005)
fast = swing(mean, math.radians(45))
near("from 45 degrees with", abs(fast[next(i for i, (angle, *_) in enumerate(fast[1:], 1) if off(angle) < 10)][1]), 3.12, 0.005)
ok("and goes on turning", not stands(fast) and abs(fast[-1][0] - fast[0][0]) > 2 * math.pi)
stuck = swing(mean, math.radians(-24))
ok("from -24 degrees it stays where it is, pushing with all it has", max(abs(math.degrees(a) + 24) for a, *_ in stuck) < 3 and all(abs(t) == 2.0 for *_, t in stuck), stuck[-1])
near("gravity's torque there", BODY["gravity"] * math.sin(math.radians(24)), 2, 0.01)
for grid, kinds, good in ((0.1, 18, True), (0.25, 7, False)):
    coarse = [round(x / grid) * grid for x in NUMBERS]
    ok(f"rounded to {grid}: {kinds} values, {'stands' if good else 'falls'}", len({round(x, 4) for x in coarse[1:4482]}) == kinds and stands(swing(policy(coarse), DATA["start"]["angle"], DATA["start"]["speed"])) == good)
near("0.1 rad in degrees", math.degrees(0.1), 5.7, 0.05)
ok("MuJoCo: 218 of 361 start angles end upright", WANTED["stands_from_-180_to_180"].count("1") == 218)

# ------------------------------------------------------------------ going on with training
section("이어 가기")
found = dict(re.findall(r"^  (everything loaded|without the [a-z ]+?) +(\d\.\d+)$", out("resume_training"), re.MULTILINE))
ok("everything loaded: 0; without the generator 0.0721, without the optimizer 0.0737", found == {"everything loaded": "0.0000", "without the random generator": "0.0721", "without the optimizer": "0.0737"}, found)
moved = [float(x) for x in re.findall(r"middle value (\d\.\d+)", out("resume_training"))]
near("a new optimizer moves the numbers so many times as far", moved[1] / moved[0], 6, 0.2)
for g in (1e-3, 0.02, -1.5):                                    # Adam's first step: both averages are the gradient itself and its square
    m, v = 0.1 * g / (1 - 0.9), 0.001 * g * g / (1 - 0.999)
    near(f"first step of a new Adam for the gradient {g}", abs(3e-4 * m / (math.sqrt(v) + 1e-8)), 3e-4, 1e-8)
near("file with the optimizer against the file with the policy alone", 128767 / 41217, 3, 0.2)
ok("the model and Adam's two averages are three rows of numbers", 3 * 35852 < 128767 < 4 * 35852)
says("these numbers", "4,481", "8,963", "35,852", "5,365", "41,217", "128,767", "218", "3.36초", "0.35rad", "3.12rad", "18가지")

print()
if failed:
    sys.exit(f"{len(failed)} values differ: " + "; ".join(failed))
print("OK")
