"""Every number of the lesson visual-slam computed again, and what the class decks say looked up (needs NumPy).

    python check/visual-slam.py                                    last line OK, or the values that differ

It also runs the two programs of code/visual-slam/ and compares what they print. The corners of the smeared picture were
counted with OpenCV (check/visual-slam_run.py, check/visual-slam_runs.txt); here only the table is compared with that file.
Numbers from papers and code are not computed: check/visual-slam.md names the place of each.
"""
import json
import math
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
KIT = HERE.parent
FIGURES = KIT / "figures" / "visual-slam"
DECKS = KIT.parent / "decks" / "data"
TEXT = (KIT / "lessons" / "visual-slam.md").read_text(encoding="utf-8")
SVG = "{http://www.w3.org/2000/svg}"
failed: list[str] = []


def expect(what: str, value: float, want: float, tolerance: float = 1e-9) -> None:
    good = abs(value - want) <= tolerance
    print(f"{'ok ' if good else 'BAD'} {what}: {value:.6g} (written {want:g})")
    if not good:
        failed.append(what)


def holds(what: str, truth: bool, shown: str = "") -> None:
    print(f"{'ok ' if truth else 'BAD'} {what}{': ' + shown if shown else ''}")
    if not truth:
        failed.append(what)


def deck(name: str, page: int, *words: str) -> None:
    text = re.sub(r"\s+", " ", json.loads((DECKS / f"{name}.json").read_text(encoding="utf-8"))["pages"][page - 1]["text"])
    missing = [w for w in words if w not in text]
    holds(f"{name} page {page}: {', '.join(words)}", not missing, f"lacks {missing}" if missing else "")


def rects(name: str, **want: str) -> list[ET.Element]:
    return [e for e in ET.parse(FIGURES / f"{name}.svg").iter(SVG + "rect") if all(e.get(k) == v for k, v in want.items())]


def longest(ring: list[bool]) -> int:
    best = run = 0
    for bright in ring + ring:
        run = run + 1 if bright else 0
        best = max(best, min(run, len(ring)))
    return best


print("[skeleton]")
expect("local mapping takes the time of so many photos", 383.59 / 50, 7.7, 0.05)

print("\n[corners]")
RING = [(0, -3), (1, -3), (2, -2), (3, -1), (3, 0), (3, 1), (2, 2), (1, 3), (0, 3), (-1, 3), (-2, 2), (-3, 1), (-3, 0), (-3, -1), (-2, -2), (-1, -3)]
runs = [longest([x * math.cos(a) + y * math.sin(a) > off + 1e-9 for x, y in RING]) for a in np.linspace(0, 2 * math.pi, 721) for off in np.linspace(0, 0.99, 34)]
expect("longest run on a sharp straight border, over all directions", max(runs), 8)
ring = [(round((float(e.get("x")) - 60) / 26), round((float(e.get("y")) - 45) / 26)) for e in rects("vslam-orb", stroke="#D97706")]
holds("vslam-orb: the 16 marked pixels are the ring of FAST", sorted((x - 4, y - 4) for x, y in ring) == sorted(RING))
bright = {(round((float(e.get("x")) - 58) / 26), round((float(e.get("y")) - 43) / 26)) for e in rects("vslam-orb", fill="#E8EEF2")}
expect("vslam-orb: bright pixels in a row", longest([(x + 4, y + 4) in bright for x, y in RING]), 11)
bits = "".join(e.text for e in ET.parse(FIGURES / "vslam-orb.svg").iter(SVG + "text") if e.text in ("0", "1"))
one, same, other = bits[:16], bits[16:32], bits[32:48]
expect("vslam-orb: bits that differ, the same point", sum(a != b for a, b in zip(one, same, strict=True)), 2)
expect("vslam-orb: bits that differ, another point", sum(a != b for a, b in zip(one, other, strict=True)), 9)
expect("sizes of the eight pictures", 1.2 ** 7, 3.6, 0.05)
expect("256 bits in bytes", 256 / 8, 32)

print("\n[matching]")
holds("A is kept, B is dropped", 20 < 0.6 * 60 and not 40 < 0.6 * 45, f"{0.6 * 60:g}, {0.6 * 45:g}")
holds("30 against 40 bits is dropped", not 30 < 0.6 * 40, f"{0.6 * 40:g}")
for name in ("match_corners", "small_bundle"):
    run = subprocess.run([sys.executable, "-B", str(KIT / "code" / "visual-slam" / f"{name}.py")], capture_output=True, text=True, timeout=60)
    kept = (KIT / "code" / "visual-slam" / f"{name}.txt").read_text(encoding="utf-8")
    holds(f"{name}.py prints what the page shows", run.stdout.split() == kept.split(), run.stderr[-200:])
expect("right pairs lost to the ratio test", 182 - 151, 31)

print("\n[reprojection]")
f, cx, cy = 500, 320, 240
seen = np.array([f * 0.1 + cx, -f * 0.05 + cy])
drawn = np.array([f * 0.104 + cx, -f * 0.052 + cy])
holds("the pixels", np.allclose(seen, (370, 215)) and np.allclose(drawn, (372, 214)), f"{seen}, {drawn}")
expect("their distance", float(np.linalg.norm(drawn - seen)), 2.24, 0.005)
expect("the square of it", float(np.sum((drawn - seen) ** 2)), 5, 1e-6)
expect("metres between two photos", 0.5 / 20, 0.025)

print("\n[bundle adjustment]")
expect("unknowns (the lesson wrote 6060)", 10 * 6 + 1000 * 3, 3060)
expect("equations", 1000 * 4 * 2, 8000)
rng = np.random.default_rng(0)                                         # the reduced system gives the same step as the whole one
A = np.zeros((400, 12 + 60))
for row in range(0, 400, 2):
    camera, point = rng.integers(0, 2), rng.integers(0, 20)
    A[row:row + 2, 6 * camera:6 * camera + 6] = rng.normal(size=(2, 6))
    A[row:row + 2, 12 + 3 * point:15 + 3 * point] = rng.normal(size=(2, 3))
b = rng.normal(size=400)
N, g = A.T @ A, A.T @ b
off = [(i, j) for i in range(20) for j in range(20) if i != j and np.any(N[12 + 3 * i:15 + 3 * i, 12 + 3 * j:15 + 3 * j])]
holds("no equation holds two points, so each point goes by itself", not off)
inverse = np.linalg.inv(N[12:, 12:])
cameras = np.linalg.solve(N[:12, :12] - N[:12, 12:] @ inverse @ N[12:, :12], g[:12] - N[:12, 12:] @ inverse @ g[12:])
holds("cameras from the small system, points one by one", np.allclose(np.r_[cameras, inverse @ (g[12:] - N[12:, :12] @ cameras)], np.linalg.solve(N, g)))

print("\n[scale]")
for name, moved, x, z in (("small", 0.5, 0.2, 2), ("twice", 1.0, 0.4, 4)):
    expect(f"{name}: first photo", f * x / z + cx, 370, 1e-9)
    expect(f"{name}: second photo", f * (x - moved) / z + cx, 245, 1e-9)

print("\n[VIO]")
expect("way in 1 s at 1 m/s2 (m), added up in small steps", sum((k + 0.5) * 1e-4 * 1e-4 for k in range(10_000)), 0.5, 1e-9)
expect("one unit of the map (m)", 0.5 / 2.0, 0.25)
expect("the question: way (m)", 0.5 * 0.5 * 2 ** 2, 1)
expect("the question: one unit (m)", 1 / 4, 0.25)
expect("bias of 0.01 m/s2 after 5 s (m)", 0.5 * 0.01 * 5 ** 2, 0.125)
expect("after 60 s (m)", 0.5 * 0.01 * 60 ** 2, 18, 1e-9)
leak = 9.81 * math.sin(math.radians(1))
expect("gravity that leaks in at 1 degree (m/s2)", leak, 0.17, 0.005)
expect("after 5 s (m)", 0.5 * leak * 5 ** 2, 2.1, 0.05)
expect("IMU readings between two photos", 200 / 20, 10)
time = np.linspace(0, 2, 50)                                           # reading = scale * (acceleration on the map) + bias
for name, shape, rank in (("constant", np.ones(50), 1), ("changing", np.sin(3 * time), 2)):
    expect(f"{name} acceleration: rank of the system for scale and bias", np.linalg.matrix_rank(np.column_stack([shape, np.ones(50)])), rank)
expect("VINS-Mono to ORB-SLAM3", 0.110 / 0.043, 2.6, 0.05)

print("\n[failure]")
expect("a step of 40 at 30% of the light", 40 * 0.3, 12, 1e-9)
stay = re.findall(r"corners at rest, \d+%, (\d+)%, (\d+)%", (HERE / "visual-slam_runs.txt").read_text(encoding="utf-8"))
expect("pictures of two contrasts in the runs", len(stay), 2)
holds("the text has what stays in them", f"{stay[0][0]}%, 180°/s에서 {stay[0][1]}%" in TEXT and f"{stay[1][0]}%와 {stay[1][1]}%" in TEXT, str(stay))
counted = re.findall(r"(\d+) deg/s: ([\d.]+) pixels, (\d+) corners, small picture (\d+)", (HERE / "visual-slam_runs.txt").read_text(encoding="utf-8"))
for turn, length, corners, small in counted:
    expect(f"smear at {turn} deg/s (pixels)", 458.654 * math.radians(int(turn)) * 0.010, float(length), 0.05)
    row = f"| {turn}°/s | {float(length):g}픽셀 | {corners}개 | {small}개 |"
    holds("the row on the page", row in TEXT, row)
holds("four rows", len(counted) == 4)
expect("f * angle against f * tan(angle), 180 deg/s in 10 ms", 458.654 * math.tan(math.radians(1.8)), 14.4, 0.05)
expect("size of the smallest picture", 1 / 1.2 ** 7, 0.28, 0.005)
expect("question 2: smear (pixels)", 500 * math.radians(60) * 0.020, 10.5, 0.05)
expect("question 2: open shutter for 5 pixels (ms)", 5 / (500 * math.radians(60)) * 1000, 9.5, 0.06)
bars = [float(e.get("width")) for e in rects("vslam-v203", height="20")]
holds("vslam-v203: the bars", np.allclose([w / 400 * 0.6 for w in bars], (0.521, 0.027, 0.024), atol=0.0005), f"{bars}")

print("\n[class decks]")
deck("slam4", 30, "사진 한 장은 거리를 모른다")
deck("slam4", 37, "922", "623", "0.18도", "0.7도")
deck("slam4", 41, "번들 조정", "지도점 60개", "0.48", "0.22")
deck("slam4", 48, "8.919m", "0.285m", "ATE")
deck("slam3", 29, "Scan Context")
deck("slam3", 49, "Huber")

print("\n" + ("OK" if not failed else "differs: " + "; ".join(failed)))
sys.exit(1 if failed else 0)
