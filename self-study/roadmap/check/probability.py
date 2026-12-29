"""Every number of the lesson probability computed again, its two programs run again, its two figures read (needs NumPy).

    python check/probability.py            prints what was computed; last line OK, or the values that differ

Numbers of the UST-10LX and of RViz come from the data sheet and the source code: check/probability.md names the place of each.
"""
import math
import re
import subprocess
import sys
from pathlib import Path

try:
    import numpy as np
except ImportError:
    sys.exit("check/probability.py needs NumPy")

KIT = Path(__file__).resolve().parent.parent
CODE, FIGURES = KIT / "code" / "probability", KIT / "figures" / "probability"
LESSON = (KIT / "lessons" / "probability.md").read_text(encoding="utf-8")
failed: list[str] = []


def near(what: str, value, want, tolerance: float = 1e-9) -> None:
    good = bool(np.allclose(value, want, atol=tolerance, rtol=0))
    print(f"{'ok ' if good else 'BAD'} {what}: {np.round(np.asarray(value, dtype=float), 6).tolist()} (written {want})")
    if not good:
        failed.append(what)


def holds(what: str, condition: bool) -> None:
    print(f"{'ok ' if condition else 'BAD'} {what}")
    if not condition:
        failed.append(what)


def inside(k: float) -> float:
    return math.erf(k / math.sqrt(2))


print("[margin]")
near("inside 1, 2, 3 sigma in percent", [100 * inside(k) for k in (1, 2, 3)], [68.3, 95.4, 99.7], .05)
near("outside 3 sigma, and on one side, in percent", [100 * (1 - inside(3)), 50 * (1 - inside(3))], [.27, .135], .0005)
near("margin in mm", 40 + 3 * 30, 130)
near("points per turn and per second", [270 / .25, 270 / .25 * 1000 / 25], [1080, 43200])
near("points a second read more than 3 sigma too far", 43000 * .00135, 58, .1)
near("the same without rounding", 270 / .25 * 40 * (1 - inside(3)) / 2, 58, .5)
near("question: 3 x 1.5 cm", 3 * 1.5, 4.5)

print("\n[covariance]")
rows = [tuple(map(int, m)) for m in re.findall(r"^\| \d \| ([+-]?\d) \| ([+-]?\d) \| \d \| \d \| [+-]?\d \|$", LESSON, re.MULTILINE)]
near("the five rows of the table", rows, [(2, 1), (-2, -1), (1, 2), (-1, -2), (0, 0)])
E = np.array(rows, dtype=float)
C = E.T @ E / 5
near("means", E.mean(axis=0), [0, 0])
near("covariance matrix", C, [[2, 1.6], [1.6, 2]])
near("correlation", C[0, 1] / math.sqrt(C[0, 0] * C[1, 1]), .8)
near("np.cov divides by n - 1", np.cov(E.T), [[2.5, 2], [2, 2.5]])
near("np.var and np.std divide by n", [np.var(E[:, 0]), np.std(E[:, 0]) ** 2], [2, 2])
near("200 values: difference in percent", 100 * (200 / 199 - 1), .5, .003)
near("question: standard deviations and correlation", [2, 1, 1 / (2 * 1)], [math.sqrt(4), math.sqrt(1), .5])
rng = np.random.default_rng(3)
small = rng.normal(size=(200_000, 5))
near("why n - 1: mean of the variance of 5 draws, divided by 5 and by 4", [small.var(axis=1).mean(), small.var(axis=1, ddof=1).mean()], [.8, 1], .01)

print("\n[share]")
H, R = np.array([[1., 0.]]), 2.
S = (H @ C @ H.T)[0, 0] + R
K = C @ H.T / S
near("S and K", [S, *K[:, 0]], [4, .5, .4])
after = (np.eye(2) - K @ H) @ C
near("variance of y after x was measured", after[1, 1], 1.36)
joseph = (np.eye(2) - K @ H) @ C @ (np.eye(2) - K @ H).T + R * K @ K.T
near("the same by the long formula", joseph, after)
draws = rng.multivariate_normal([0, 0], C, 400_000)
z = draws[:, 0] + rng.normal(0, math.sqrt(R), len(draws))
near("the same counted: slope of y on z, variance left", [np.cov(draws[:, 1], z)[0, 1] / z.var(), np.var(draws[:, 1] - .4 * z)], [.4, 1.36], .01)
D = np.diag([2., 2.])
near("no covariance: gain of y, variance of y", [(D @ H.T / 4)[1, 0], ((np.eye(2) - D @ H.T / 4 @ H) @ D)[1, 1]], [0, 2])

print("\n[ellipse]")
for name, u, variance, std in (("x axis", (1, 0), 2, 1.41), ("up right", (1, 1), 3.6, 1.90), ("up left", (-1, 1), .4, .63)):
    u = np.array(u) / np.linalg.norm(u)
    near(f"{name}: from the points, from the matrix", [np.mean((E @ u) ** 2), u @ C @ u], [variance] * 2)
    near(f"{name}: standard deviation", math.sqrt(u @ C @ u), std, .005)
near("point 1 along the direction, its square", [.707 * 2 + .707, 2.1213 ** 2], [2.12, 4.5], .005)
angles = np.radians(np.arange(0, 180, .5))
spread = [np.array([math.cos(a), math.sin(a)]) @ C @ [math.cos(a), math.sin(a)] for a in angles]
near("directions of the largest and the smallest variance", np.degrees(angles[[np.argmax(spread), np.argmin(spread)]]), [45, 135])
near("eigenvalues", np.linalg.eigvalsh(C), [.4, 3.6])
near("C times (0.707, 0.707)", C @ [.7071, .7071], [2.55, 2.55], .005)
near("inside the 1, 2, 3 sigma ellipse in percent", [100 * (1 - math.exp(-k * k / 2)) for k in (1, 2, 3)], [39.3, 86.5, 98.9], .05)
L = np.linalg.cholesky(C)
near("L times its transpose", L @ L.T, C)
# RViz draws the 3D ellipsoid with radii of 1 sigma. Seen from above, its outline is the 1 sigma ellipse of x and y.
A = rng.normal(size=(3, 3))
C3 = A @ A.T
v = np.array([math.cos(1), math.sin(1), 0])
near("outline of the 3D ellipsoid from above", v @ C3 @ v, v[:2] @ C3[:2, :2] @ v[:2])

print("\n[averaging]")
table = [(int(n), float(a), float(b), float(t)) for n, a, b, t in re.findall(r"^\| (\d+) \| ([\d.]+)cm \| ([\d.]+)cm \| ([\d.]+)초 \|$", LESSON, re.MULTILINE)]
holds("four rows", [r[0] for r in table] == [1, 4, 16, 100])
for n, free, shared, seconds in table:
    near(f"n = {n}", [2 / math.sqrt(n), math.sqrt(1 + 3 / n), n / 40], [free, shared, seconds], .005)
common = rng.normal(0, 1, (100_000, 1))
own = rng.normal(0, math.sqrt(3), (100_000, 16))
near("counted, n = 16", (common + own).mean(axis=1).std(), 1.09, .01)
P, x = 1e6, np.zeros(100_000)
for k in range(16):
    gain = P / (P + 4)
    x, P = x + gain * (common[:, 0] + own[:, k] - x), (1 - gain) * P
near("a filter with Q = 0 that believes in independence: says, is", [math.sqrt(P), x.std()], [.5, 1.09], .01)
near("way in 2.5 s at 0.5 m/s", 2.5 * .5, 1.25)

print("\n[bayes]")


def posterior(prior: float, hit: float = .9, false: float = .05) -> float:
    return prior * hit / (prior * hit + (1 - prior) * false)


near("90 of 135", [posterior(.1), 90 / 135], [2 / 3] * 2)
near("door in 1, 10 and 50 percent", [posterior(p) for p in (.01, .1, .5)], [.15, .67, .95], .005)
near("places of 1000", [[1000 * p * .9, 1000 * (1 - p) * .05] for p in (.01, .1, .5)], [[9, 49.5], [90, 45], [450, 25]])
near("false alarms among the alarms at 1 percent", 100 * (1 - posterior(.01)), 85, .5)
near("question: 1 percent of false alarms", posterior(.1, false=.01), .91, .005)
trials = rng.random((1_000_000, 2))
door, fires = trials[:, 0] < .1, trials[:, 1] < np.where(trials[:, 0] < .1, .9, .05)
near("counted in a million places", door[fires].mean(), 2 / 3, .005)

print("\n[repeat]")
odds, chance = 1 / 9, .1
for want_odds, want in ((2, .67), (36, .97), (648, .998)):
    odds, chance = odds * 18, posterior(chance)
    near("odds and probability after one more", [odds, odds / (1 + odds)], [want_odds, want], .005)
    near("  the same by Bayes' theorem", chance, odds / (1 + odds))
near("factor of an alarm", .9 / .05, 18)
silent = 2 * .1 / .95
near("silence after one alarm: factor, probability", [.1 / .95, silent / (1 + silent)], [.105, .17], .005)
near("walls and doors after two", [100 * .81, 900 * .0025], [81, 2.25])

print("\n[questions]")
near("defects", [200 * .95, 9800 * .03, 190 / 484], [190, 294, .39], .005)

print("\n[programs]")
for name in ("covariance", "door"):
    run = subprocess.run([sys.executable, "-B", str(CODE / f"{name}.py")], capture_output=True, text=True, encoding="utf-8", cwd=CODE, check=True)
    holds(f"{name}.py prints {name}.txt", run.stdout == (CODE / f"{name}.txt").read_text(encoding="utf-8"))
door_run = (CODE / "door.txt").read_text(encoding="utf-8")
near("with posters", [float(v) for v in re.findall(r"door ([\d.]+)", door_run)][3:], [.67, .67, .67], .03)

print("\n[figures]")
svg = (FIGURES / "covariance-ellipse.svg").read_text(encoding="utf-8")
curves = [np.array([list(map(float, p.split(","))) for p in re.findall(r"-?[\d.]+,-?[\d.]+", d)]) for d in re.findall(r'(?:points|d)="([^"]{300,})"', svg)]
dots = np.array([[float(a), float(b)] for a, b in re.findall(r'<circle cx="([\d.]+)" cy="([\d.]+)"', svg)])
print("   ", len(curves), "curves,", len(dots), "points")
words = re.sub(r"<[^>]+>", " ", svg)
holds("the labels say 1.6, 0.8, 1.90, 0.63, 1.41", all(w in words for w in ("[[2, 1.6], [1.6, 2]]", "상관 계수 0.8", "1.90m", "0.63m", "1.41m")))
ellipses = re.findall(r'<ellipse [^>]*?rx="([\d.]+)" ry="([\d.]+)"[^>]*>', svg)
rings = [tuple(map(float, e)) for e in ellipses]
if len(dots) == 10:
    unit = abs(dots[:5, 0] - dots[:5, 0].mean()).max() / 2
    points = (dots - np.repeat([dots[:5].mean(axis=0), dots[5:].mean(axis=0)], 5, axis=0)) / [unit, -unit]
    near("the ten points of the figure: covariance left, right", [points[:5].T @ points[:5] / 5, points[5:].T @ points[5:] / 5], [[[2, 1.6], [1.6, 2]], [[2, 0], [0, 2]]], .01)
    if rings:
        near("its radii in m", sorted(r / unit for ring in rings for r in ring), sorted([1.897, .632, 3.795, 1.265, 1.414, 1.414, 2.828, 2.828]), .02)
    else:
        centres = [dots[:5].mean(axis=0)] * 2 + [dots[5:].mean(axis=0)] * 2
        for curve, centre, matrix, k in zip(curves, centres, (C, C, D, D), (1, 2, 1, 2), strict=True):
            q = (curve - centre) / [unit, -unit]
            r = np.sqrt(np.einsum("ij,ij->i", q, np.linalg.solve(matrix, q.T).T))
            near("a curve of the figure lies on the ellipse of k sigma: least, most", [r.min(), r.max()], [k, k], .03)
else:
    failed.append("points of covariance-ellipse.svg")
words = re.sub(r"<[^>]+>", " ", (FIGURES / "bayes-door.svg").read_text(encoding="utf-8"))
holds("bayes-door.svg holds the counts", all(w in words for w in ("1000곳", "100곳", "900곳", "90곳", "10곳", "45곳", "855곳", "90 + 45 = 135", "0.67")))

print("\n" + (f"{len(failed)} values differ: " + "; ".join(failed) if failed else "OK"))
sys.exit(bool(failed))
