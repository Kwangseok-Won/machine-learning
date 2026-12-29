"""Every number of the lesson particle-filter computed again, and what the class decks say looked up (needs NumPy).

    python check/particle-filter.py                                last line OK, or the values that differ

It also runs the two programs of code/particle-filter/ and compares what they print. The numbers of "chapter 11's room" come
from a run of Nav2's own filter files (check/particle-filter_run.py, check/particle-filter_runs.txt); here only the text is
compared with that file. Default values and rules of AMCL are read in its code: check/particle-filter.md names the lines.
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
TEXT = (KIT / "lessons" / "particle-filter.md").read_text(encoding="utf-8")
RUNS = (HERE / "particle-filter_runs.txt").read_text(encoding="utf-8")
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


def written(*words: str) -> None:
    for w in words:
        holds(f"the text says {w!r}", w in TEXT)


print("[first pose] particles of 2000 within 0.3 m and 10 deg of the truth, counted and integrated")
rng = np.random.default_rng(0)
cloud = rng.normal(0, [0.5, 0.5, 15], (4_000_000, 3))
for off, want in ((0.0, 163), (0.5, 103), (1.0, 26), (1.5, 3)):
    near = (np.hypot(cloud[:, 0] - off, cloud[:, 1]) < 0.3) & (np.abs(cloud[:, 2]) < 10)
    expect(f"  {off} m beside", near.mean() * 2000, want, 0.8)
r, a = np.meshgrid(np.linspace(0, 0.3, 601), np.linspace(0, 2 * math.pi, 721), indexing="ij")
density = np.exp(-((r * np.cos(a) - 1) ** 2 + (r * np.sin(a)) ** 2) / 0.5) / (0.5 * math.pi) * r
share = np.trapezoid(np.trapezoid(density, a[0], axis=1), r[:, 0]) * math.erf(10 / 15 / math.sqrt(2))
expect("  1 m beside, integrated", 2000 * share, 26, 0.5)
expect("0.2 rad in degrees", math.degrees(0.2), 11.5, 0.05)

print("\n[noise]")
expect("standard deviation after 0.25 m", math.sqrt(0.2 * 0.25**2), 0.11, 0.005)
expect("one turn, degrees", math.degrees(math.sqrt(0.2 * 0.25**2)), 6.4, 0.05)
turns = rng.normal(0, math.sqrt(0.2 * 0.25**2), (1_000_000, 2)).sum(axis=1)
expect("both turns together, drawn", math.degrees(turns.std()), 9.1, 0.06)
expect("class noise 0.02 rad in degrees", math.degrees(0.02), 1.1, 0.05)
expect("distance: how many times the class", 0.1118 / 0.03, 4, 0.3)
expect("heading: how many times the class", 9.06 / math.degrees(0.02), 8, 0.2)
expect("square root of 0.2", math.sqrt(0.2), 0.45, 0.005)
expect("wheel noise of the class, degrees", math.degrees(0.004), 0.23, 0.005)
expect("question 2, distance", math.sqrt(0.2) * 0.5, 0.22, 0.005)
expect("question 2, heading", math.degrees(math.sqrt(2) * math.sqrt(0.2) * 0.5), 18, 0.2)

print("\n[score]")
expect("a ray on the wall", 0.5 + 0.5 / 10, 0.55)
expect("a ray on a person", 0.5 / 10, 0.05)
expect("10 cm off, sigma 0.2", math.exp(-0.1**2 / (2 * 0.2**2)), 0.88, 0.005)
expect("10 cm off, sigma 0.02", math.exp(-0.1**2 / (2 * 0.02**2)), 0.000004, 5e-7)

print("\n[programs]")
for name in ("scan_score", "kld_count"):
    done = subprocess.run([sys.executable, str(KIT / f"code/particle-filter/{name}.py")], capture_output=True, text=True, encoding="utf-8", check=True)
    holds(f"{name}.py prints {name}.txt", done.stdout == (KIT / f"code/particle-filter/{name}.txt").read_text(encoding="utf-8"))
rows = [line.split() for line in (KIT / "code/particle-filter/scan_score.txt").read_text(encoding="utf-8").splitlines()[1:]]
true, beside, other = ([float(v) for v in row[-3:]] for row in rows)
expect("chapter 11: true over beside", true[1] / beside[1], 7, 0.5)
expect("AMCL: true over beside", true[2] / beside[2], 1.4, 0.05)
expect("plain product: beside over true, a billionth", math.log10(beside[0] / true[0]), -9, 0.3)
written("9.90과 6.95", "10^{-187}")

print("\n[count]")


def needed(k: int, z: float = 0.99, err: float = 0.05) -> int:
    a = 2 / (9 * (k - 1))
    return math.ceil((k - 1) / (2 * err) * (1 - a + math.sqrt(a) * z) ** 3)


for k, want in ((50, 588), (100, 1129)):
    expect(f"{k} bins", needed(k), want)
expect("100 bins with 2.33", needed(100, 2.33), 1348)
expect("per bin at 100", needed(100) / 100, 11.5, 0.5)
expect("probability of z = 0.99", 0.5 * (1 + math.erf(0.99 / math.sqrt(2))), 0.84, 0.005)
expect("probability of z = 2.33", 0.5 * (1 + math.erf(2.33 / math.sqrt(2))), 0.99, 0.0005)
# the approximation against drawn chi-square values: the 0.84 quantile over 2 err
chi = np.quantile(rng.chisquare(99, 400_000), 0.5 * (1 + math.erf(0.99 / math.sqrt(2)))) / (2 * 0.05)
expect("100 bins from chi-square", chi, 1129, 6)
root = ET.parse(KIT / "figures/particle-filter/pf-kld.svg").getroot()
points = [tuple(map(float, p.split(","))) for p in root.findall(SVG + "polyline")[1].get("points").split()]
off = max(abs((270 - y) / 220 * 3000 - min(max(needed(i), 500), 2000)) for i, (x, y) in enumerate(points, 2))
holds("pf-kld: the green line is min(max(needed, 500), 2000)", off < 3, f"largest difference {off:.1f}")
expect("bins of 10 m x 10 m", 20 * 20 * 36, 14400)
expect("bins for one particle", 14400 / 2000, 7, 0.3)
two = np.concatenate([np.zeros(500), np.full(500, 7.0)])
expect("two groups 7 m apart", two.std(), 3.5)

print("\n[chapter 11's room, against particle-filter_runs.txt]")


def run_line(part: str, name: str) -> list[float]:
    block = RUNS[RUNS.index(part):]
    return [float(v) for v in re.search(rf"^\s*{name}\s+(.+)$", block, re.MULTILINE)[1].split()]


expect("effective number after one scan", float(re.search(r"effective (\d+)", RUNS)[1]), 1863)
wide, narrow = "RViz spread, alpha 0.2,", "RViz spread, alpha 0.02,"
at40 = run_line(wide, "step").index(40)
expect("spread, default", run_line(wide, "spread m")[at40], 0.36, 0.006)
expect("spread, 0.02", run_line(narrow, "spread m")[at40], 0.15, 0.006)
expect("particles, default", run_line(wide, "particles")[at40], 807)
expect("particles, 0.02", run_line(narrow, "particles")[at40], 501)
expect("error, default", run_line(wide, "error m")[at40], 0.06, 0.006)
expect("error, 0.02", run_line(narrow, "error m")[at40], 0.04, 0.006)
expect("particles at first", run_line(wide, "particles")[0], 1988)
expect("particles after 10 steps", run_line(wide, "particles")[5], 649)
holds("nobody lost with either noise", RUNS.count("at the end): 0/50") == 2)
for high, first, last in ((500, 29, 36), (2000, 43, 50), (5000, 50, 50)):
    got = re.search(rf"max_particles\s+{high}: (\d+)/50, (\d+)/50", RUNS)
    holds(f"start not known, {high}", (int(got[1]), int(got[2])) == (first, last), f"{got[1]} and {got[2]}")
    holds(f"  and in the table", bool(re.search(rf"\| {high}(\(기본값\))? \| {first}번 \| {last}번 \|", TEXT)))
got = re.findall(r"slow [\d.]+, fast [\d.]+: (\d+)/50, (\d+)/50; .*?until found (\d+)", RUNS)
holds("carried off", got == [("0", "50", "50"), ("0", "48", "50")], str(got))
written("50걸음쯤 뒤에 50번 모두", "48번이었습니다", "입자의 3%쯤")
holds("one step with new poses, about 3 percent", "their share 0.031; steps with new poses in the 25 after: 1;" in RUNS)

print("\n[decks]")
deck("slam4", 12, "20교시", "nav2 AMCL이 더하는 두 장치")
deck("slam4", 14, "5000", "113", "z = 2.326", "25분의 1", "0.020m", "최소 100, 최대 5000")
deck("slam4", 15, "7 / 10", "3 / 10", "늘 5%")

print("\nOK" if not failed else f"\n{len(failed)} differ: " + "; ".join(failed))
sys.exit(bool(failed))
