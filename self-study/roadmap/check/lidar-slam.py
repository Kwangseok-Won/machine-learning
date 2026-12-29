"""Every number of the lesson lidar-slam computed again, and what the class decks say looked up (needs NumPy).

    python check/lidar-slam.py                                     last line OK, or the values that differ

It runs the three programs of code/lidar-slam/, compares what they print, and compares the figures with their values.
Default values and rules of slam_toolbox, Cartographer and Nav2 are read in their code: check/lidar-slam.md names the lines.
"""
import json
import math
import re
import runpy
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
KIT = HERE.parent
CODE = KIT / "code" / "lidar-slam"
TEXT = (KIT / "lessons" / "lidar-slam.md").read_text(encoding="utf-8")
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
    text = json.loads((KIT.parent / "decks" / "data" / f"{name}.json").read_text(encoding="utf-8"))["pages"][page - 1]["text"]
    missing = [w for w in words if w not in re.sub(r"\s+", " ", text)]
    holds(f"{name} page {page}: {', '.join(words)}", not missing, f"lacks {missing}" if missing else "")


print("[programs]")
for name in ("match_all", "skip_groups", "cell_rules"):
    done = subprocess.run([sys.executable, str(CODE / f"{name}.py")], capture_output=True, text=True, encoding="utf-8", check=True)
    holds(f"{name}.py prints {name}.txt", done.stdout == (CODE / f"{name}.txt").read_text(encoding="utf-8"))

print("\n[candidates of slam_toolbox, as ScanMatcher::CorrelateScan counts them]")


def places(offset: float, step: float) -> int:
    return round(offset * 2 / step) + 1


coarse = places(0.5 * (round(0.5 / 0.01) + 1 - 1) * 0.01, 2 * 0.01), places(0.349, 0.0349)
expect("coarse places on a side", coarse[0], 26)
expect("coarse headings", coarse[1], 21)
expect("coarse poses", coarse[0] ** 2 * coarse[1], 14196)
fine = places(0.01, 0.01), places(0.5 * 0.0349, 0.00349)
expect("fine poses", fine[0] ** 2 * fine[1], 99)
expect("fine headings", fine[1], 11)
expect("coarse_search_angle_offset in degrees", math.degrees(0.349), 20, 0.01)
expect("half of it is one coarse step to each side", math.degrees(0.5 * 0.0349), 1, 0.001)
expect("twice the width: places", places(0.5, 0.02) ** 2 / places(0.25, 0.02) ** 2, 4, 0.2)

print("\n[candidates of Cartographer]")
expect("places on a side", 14 / 0.05 + 1, 281)
turn = math.acos(1 - 0.05**2 / (2 * 30**2))
expect("angle step of the paper's formula", turn, 0.05 / 30, 1e-6)
expect("angle step in degrees", math.degrees(turn), 0.1, 0.005)
headings = 2 * math.ceil(math.radians(30) / turn) + 1
expect("headings", headings, 631)
expect("poses, in millions", 281 * 281 * headings / 1e6, 49.8, 0.05)
expect("penalty 25 cm from the guess, percent", 100 * 0.2 * 0.25**2 / 0.5**2, 5)
holds("the text has 4980만", "4980만" in TEXT)
expect("a group of 32 x 32", 32 * 32, 1024)
expect("scans of a submap", 2 * 90, 180)

print("\n[branch and bound: the bound is one, over many scenes]")
s = runpy.run_path(str(CODE / "skip_groups.py"))
rng = np.random.default_rng(5)
worst, same, scored = 9.0, True, []
for _ in range(12):
    stray = rng.random(200) < rng.uniform(0, 0.4)
    seen = np.where(stray[:, None], rng.uniform(0, 8, (200, 2)), s["scan"])
    cell = np.floor((seen + 8) / 0.05).astype(int)
    i, j = rng.integers(-64, 33, 2)
    inside = max(s["score"](cell, a, b) for a in range(i, i + 32) for b in range(j, j + 32))
    worst = min(worst, s["score"](cell, i, j, 5) - inside)
    shift, best, count = s["branch_and_bound"](cell)
    top = max((s["score"](cell, a, b), a, b) for a in range(-64, 64) for b in range(-64, 64))
    same &= (shift == top[1:]) if top[0] > 0.55 else shift is None
    scored.append(count)
holds("no shift of a group beats its bound", worst >= -1e-12, f"smallest gap {worst:.3f}")
holds("the same answer as one by one, or none below 0.55", bool(same), f"scored {min(scored)} to {max(scored)}")

print("\n[cells]")


def trace(x0: int, x1: int, passes: dict[int, int]) -> None:
    """Grid::TraceLine of Karto.h on a level line: both ends are counted."""
    for x in range(min(x0, x1), max(x0, x1) + 1):
        passes[x] = passes.get(x, 0) + 1


def free_after(hits: int) -> int:
    passes, ended = {}, 0
    for _ in range(hits):
        trace(2, 20, passes)      # OccupancyGrid::RayTrace: the line, then the end once more
        passes[20] += 1
        ended += 1
    count = 0
    while ended / passes[20] > 0.1:
        trace(2, 30, passes)
        count += 1
    return count


for hits, want in ((1, 8), (3, 24), (4, 32), (10, 80)):
    expect(f"slam_toolbox, {hits} hits: passes until free", free_after(hits), want)
expect("chapter 11, 10 hits clipped at 5: passes until below 0", math.floor(min(0.85 * 10, 5) / 0.4) + 1, 13)
expect("three hits and nine passes", 3 / (3 * 2 + 9), 0.2)
expect("Cartographer, a hit", math.log(0.55 / 0.45), 0.20, 0.005)
expect("Cartographer, a pass", math.log(0.49 / 0.51), -0.04, 0.0005)

print("\n[how far apart the scans go into the graph: shouldProcessScan, then Mapper::HasMovedEnough]")


def spacing(step: float, least: float) -> float:
    node = mapper = 0.0
    taken = [0.0]
    for n in range(1, 5000):
        x = n * step
        if (x - node) ** 2 < 0.8 * least**2 - 1e-12:
            continue
        node = x
        if (x - mapper) ** 2 >= least**2 - 1e-6:
            mapper = x
            taken.append(x)
    return (taken[-1] - taken[0]) / (len(taken) - 1)


expect("steps of 5 cm, 0.5 m", spacing(0.05, 0.5), 0.9, 0.001)
wide = [spacing(k / 100, 0.5) for k in range(1, 16)]
holds("wider than 0.5 m for most steps from 1 to 15 cm", sum(w > 0.55 for w in wide) > 10, " ".join(f"{w:.2f}" for w in wide))
expect("scans on 6 m, one every 0.5 m", 6 / 0.5, 12)
expect("scans on 6 m, one every 0.9 m", math.ceil(6 / 0.9), 7)

print("\n[the mean point of a scan]")
ways = re.findall(r"way +([\d.]+) m", (HERE / "lidar-slam_runs.txt").read_text(encoding="utf-8"))
holds("the text has the two ways of the run", all(f"{w}m를" in TEXT for w in ways), " ".join(ways))

print("\n[map]")
expect("cells of period 12", 203 * 163, 33089)
expect("  its sides", 203 * 0.05, 10.15)
expect("  its sides", 163 * 0.05, 8.15)
expect("cells at 2.5 cm", 406 * 326, 132356)
expect("50 m x 40 m at 5 cm, in ten thousands", 50 / 0.05 * 40 / 0.05 / 1e4, 80)
expect("one degree at 3 m, cm", 300 * math.sin(math.radians(1)), 5.2, 0.05)
expect("grey 205 read back", 1 - 205 / 255, 0.1961, 5e-5)
expect("white 254 read back", 1 - 254 / 255, 0.004, 1e-4)
holds("0.196 parts them, 0.25 does not", 1 - 254 / 255 <= 0.196 < 1 - 205 / 255 <= 0.25)

print("\n[figures]")
with tempfile.TemporaryDirectory() as folder:
    subprocess.run([sys.executable, str(HERE / "lidar-slam-figures.py"), folder], capture_output=True, check=True)
    for name in ("csm-scores", "branch-bound"):
        drawn = [e.text for e in ET.parse(Path(folder) / f"{name}.svg").iter(SVG + "text")]
        kept = [e.text for e in ET.parse(KIT / f"figures/lidar-slam/{name}.svg").iter(SVG + "text")]
        holds(f"{name}.svg shows what its program computes", drawn == kept)
bounds = [float(e.text) for e in ET.parse(KIT / "figures/lidar-slam/branch-bound.svg").iter(SVG + "text") if re.fullmatch(r"0\.\d\d", e.text)]
expect("tiles in branch-bound", len(bounds), 16 + 4 * 5)
expect("largest of the other 15 bounds", sorted(bounds[:16])[-2], 0.57)
expect("smallest bound", min(bounds[:16]), 0.20)

print("\n[decks]")
deck("slam3", 20, "45도 틀린 출발: ICP 12쌍 중 7, CSM 12쌍 모두")
deck("slam3", 21, "CSM 약 100ms, ICP 약 2ms", "slam_toolbox(2일차 12교시)가 바로 이 방식")

print("\nOK" if not failed else f"\n{len(failed)} differ: " + "; ".join(failed))
sys.exit(bool(failed))
