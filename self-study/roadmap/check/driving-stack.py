"""Every number of the lesson driving-stack computed again, and every formula by a second way (standard library only).

    python check/driving-stack.py            prints what was computed; last line OK, or the values that differ (some seconds)

The values are those of our page, and `says` looks for the very words in lessons/driving-stack.md, so that a changed sentence
fails here too. Where the roadmap's lesson at 5dc3c08 says something else, the line says so. What the class measured is looked
up in the text of the decks. Settings of Autoware and numbers from papers are not computed: check/driving-stack.md names the
place of each. The last section reads our finished figures and compares them with the text.
"""
import json
import math
import random
import re
import sys
import xml.etree.ElementTree as ET
from itertools import pairwise, product
from pathlib import Path

HERE = Path(__file__).resolve().parent
FIGURES = HERE.parent / "figures" / "driving-stack"
DECKS = HERE.parent.parent / "decks" / "data"
LESSON = re.sub(r"\s+", " ", (HERE.parent / "lessons" / "driving-stack.md").read_text(encoding="utf-8"))
SVG = "{http://www.w3.org/2000/svg}"
failed: list[str] = []
Point = tuple[float, float]


def expect(what: str, value: float, want: float, tolerance: float = 1e-9) -> None:
    good = abs(value - want) <= tolerance
    print(f"{'ok ' if good else 'BAD'} {what}: {value:.6g} (written {want:g})")
    if not good:
        failed.append(what)


def near(what: str, value, want, tolerance: float = 1e-9) -> None:
    good = len(value) == len(want) and all(abs(v - w) <= tolerance for v, w in zip(value, want, strict=True))
    print(f"{'ok ' if good else 'BAD'} {what}: {', '.join(f'{v:.5g}' for v in value)} (written {', '.join(f'{w:g}' for w in want)})")
    if not good:
        failed.append(what)


def holds(what: str, truth: bool, shown: str = "") -> None:
    print(f"{'ok ' if truth else 'BAD'} {what}{': ' + shown if shown else ''}")
    if not truth:
        failed.append(what)


def says(*words: str) -> None:
    missing = [w for w in words if w not in LESSON]
    holds(f"   the lesson says so {len(words)} time(s)", not missing, f"lacks {missing}" if missing else words[0][:90])


def section(name: str) -> None:
    print(f"\n[{name}]")


def deck(name: str, page: int, *words: str) -> None:
    text = re.sub(r"\s+", " ", json.loads((DECKS / f"{name}.json").read_text(encoding="utf-8"))["pages"][page - 1]["text"])
    missing = [w for w in words if w not in text]
    holds(f"{name} page {page}: {', '.join(words)[:120]}", not missing, f"lacks {missing}" if missing else "")


V50, V100, V15 = 50 / 3.6, 100 / 3.6, 4.17                   # m/s; 4.17 is the setting of Autoware, 15 km/h

# ------------------------------------------------------------------ the start and the clocks
section("the start and the clocks")
expect("the class robot at 0.5 m/s in 0.3 s (cm)", 0.5 * 0.3 * 100, 15)
expect("50 km/h in m/s", V50, 13.9, 0.05)
holds("and in 0.3 s", V50 * 0.3 > 4, f"{V50 * 0.3:.2f} m")
says("그사이 15cm를 더 갑니다", "1초에 13.9m를 갑니다. 같은 0.3초 동안 4m 넘게")
expect("600 turns a minute are turns a second", 600 / 60, 10)
near("period of planning, commands on one trajectory", (1 / 10, 0.1 / 0.03), (0.1, 3.3), 0.05)
ticks = {sum(1 for n in range(1000) if int(n * 0.03 / 0.1 + 1e-9) == i) for i in range(200)}
holds("counted over 200 trajectories: three or four times", ticks == {3, 4}, str(sorted(ticks)))
says("1분에 600바퀴 돌립니다. 1초에 10바퀴이니", "같은 궤적으로 세 번이나 네 번 계산합니다", "| 1초에 50번 |", "| 0.03초에 한 번 |")

# ------------------------------------------------------------------ NDT, one point and one wall
section("NDT: the score of one point")
S = 0.1


def score(r: float, s: float = S) -> float:
    return math.exp(-r * r / (2 * s * s))


near("score at 0.3, 0.2, 0.1, 0 m", [score(r) for r in (0.3, 0.2, 0.1, 0)], (0.01, 0.14, 0.61, 1), 0.005)
says("| 0.01 | 0.14 | 0.61 | 1.00 |", r"\(e\)는 약 2.718인")
expect("e", math.e, 2.718, 0.0005)
near("the question: A and B from the table", (0.61 + 0.61 + 0.14, 1.00 + 0.14 + 0.01), (1.36, 1.15))
exact = 2 * score(0.1) + score(0.2), score(0) + score(0.2) + score(0.3)
holds("A wins with the exact scores too", exact[0] > exact[1], f"{exact[0]:.3f} against {exact[1]:.3f}")
expect("exponent at 0.5 m", -0.5 ** 2 / (2 * S * S), -12.5)
holds("there the score and its slope are as good as 0", score(0.5) < 1e-5 and 0.5 / S ** 2 * score(0.5) < 1e-3, f"{score(0.5):.1e}, {0.5 / S ** 2 * score(0.5):.1e} a metre")

section("Newton's method on that score (the roadmap's lesson says that it finds the top, without a limit)")


def newton(r: float, s: float = S, h: float = 1e-5) -> float:
    """The next place: the first and second derivative by differences, then the top of the parabola."""
    slope = (score(r + h, s) - score(r - h, s)) / (2 * h)
    bend = (score(r + h, s) - 2 * score(r, s) + score(r - h, s)) / h ** 2
    return r - slope / bend


near("from 5 cm: two steps (cm)", (100 * newton(0.05), 100 * newton(newton(0.05))), (-1.7, 0), 0.06)
expect("from 20 cm (cm)", 100 * newton(0.20), 27, 0.4)
says("벽 너머 1.7cm로 가고, 둘째 걸음에 벽에 닿습니다", "20cm 떨어진 점은 27cm로 더 멀어집니다", r"\(\sigma\)의 0.7배, 여기서는 7cm")
for r in (0.03, 0.05, 0.069, 0.072, 0.15, 0.3):
    formula = r + r / (r * r / S ** 2 - 1)
    holds(f"   {100 * r:g} cm: the formula r / (r^2/sigma^2 - 1) gives the same, and the way to the wall gets {'shorter' if r < S / math.sqrt(2) else 'longer'}",
          abs(formula - newton(r)) < 1e-4 and (abs(formula) < r) == (r < S / math.sqrt(2)), f"{100 * formula:.1f} cm")
low = min((-1 / S ** 2 + r * r / S ** 4) * score(r) for r in (0.01, 0.05, 0.099))
high = min((-1 / S ** 2 + r * r / S ** 4) * score(r) for r in (0.101, 0.15, 0.3))
holds("beyond sigma the parabola opens upward: its flat place is a trough", low < 0 < high)

section("NDT in the plane: two walls, cells of 2 m, score, gradient and Hessian")
rng = random.Random(3)
CELL = 2.0
Cell = tuple[float, float, float, float, float, float, float]
Grid = dict[tuple[int, int], Cell]
Pose = tuple[float, float, float]


def cells_of(points: list[Point], size: float, shift: float = 0.0) -> Grid:
    """Mean, inverse covariance and the two variances (divided by m - 1) of every cell with at least six points."""
    boxes: dict[tuple[int, int], list[Point]] = {}
    for x, y in points:
        boxes.setdefault((math.floor(x / size), math.floor((y + shift) / size)), []).append((x, y))
    out: Grid = {}
    for key, pts in boxes.items():
        m = len(pts)
        if m < 6:
            continue
        mx, my = sum(p[0] for p in pts) / m, sum(p[1] for p in pts) / m
        sxx = sum((p[0] - mx) ** 2 for p in pts) / (m - 1)
        syy = sum((p[1] - my) ** 2 for p in pts) / (m - 1)
        sxy = sum((p[0] - mx) * (p[1] - my) for p in pts) / (m - 1)
        det = sxx * syy - sxy * sxy
        out[key] = (mx, my, syy / det, -sxy / det, sxx / det, sxx, syy)
    return out


wall_a = [(rng.uniform(0, 12), rng.gauss(0, S)) for _ in range(2400)]           # along x
wall_b = [(rng.gauss(13, S), rng.uniform(-9, -1)) for _ in range(1600)]         # along y
SCAN_A = [(0.25 + 0.5 * i, 0.0) for i in range(24)]
SCAN = SCAN_A + [(13.0, -8.75 + 0.5 * i) for i in range(16)]
both_walls, one_wall = cells_of(wall_a + wall_b, CELL, 1.0), cells_of(wall_a, CELL, 1.0)
one = one_wall[(2, 0)]
holds("a cell with a wall: long along it, thin across it", math.sqrt(one[5]) > 5 * math.sqrt(one[6]), f"{math.sqrt(one[5]):.2f} m and {math.sqrt(one[6]):.2f} m")


def ndt(p: Pose, grid: Grid, pts: list[Point]) -> tuple[float, list[float], list[list[float]]]:
    """Score, gradient and Hessian of the pose p = (x, y, angle)."""
    c, s = math.cos(p[2]), math.sin(p[2])
    total, g, h = 0.0, [0.0] * 3, [[0.0] * 3 for _ in range(3)]
    for x, y in pts:
        rx, ry = c * x - s * y, s * x + c * y
        tx, ty = rx + p[0], ry + p[1]
        cell = grid.get((math.floor(tx / CELL), math.floor((ty + 1.0) / CELL)))
        if not cell:
            continue
        qx, qy = tx - cell[0], ty - cell[1]
        ax, ay = cell[2] * qx + cell[3] * qy, cell[3] * qx + cell[4] * qy
        e = math.exp(-(qx * ax + qy * ay) / 2)
        total += e
        jac = ((1.0, 0.0), (0.0, 1.0), (-ry, rx))
        d = [ax * j[0] + ay * j[1] for j in jac]
        for i, k in product(range(3), range(3)):
            jj = jac[i][0] * (cell[2] * jac[k][0] + cell[3] * jac[k][1]) + jac[i][1] * (cell[3] * jac[k][0] + cell[4] * jac[k][1])
            h[i][k] += e * (d[i] * d[k] - jj + (ax * rx + ay * ry if i == k == 2 else 0.0))
        g = [g[i] - e * d[i] for i in range(3)]
    return total, g, h


def solve(m: list[list[float]], b: list[float]) -> list[float]:
    m = [[*row, v] for row, v in zip(m, b, strict=True)]
    for i in range(3):
        top = max(range(i, 3), key=lambda r: abs(m[r][i]))
        m[i], m[top] = m[top], m[i]
        m[i] = [v / m[i][i] for v in m[i]]
        for r in range(3):
            if r != i:
                m[r] = [v - m[r][i] * w for v, w in zip(m[r], m[i], strict=True)]
    return [m[i][3] for i in range(3)]


def moved(p: Pose, i: int, by: float) -> Pose:
    q = list(p)
    q[i] += by
    return q[0], q[1], q[2]


START: Pose = (0.03, -0.04, math.radians(0.2))
SMALL = (1e-6, 1e-6, 1e-7)
_, gradient, hessian = ndt(START, both_walls, SCAN)
by_score = [(ndt(moved(START, i, d), both_walls, SCAN)[0] - ndt(moved(START, i, -d), both_walls, SCAN)[0]) / (2 * d) for i, d in enumerate(SMALL)]
by_slope = [[(q - r) / (2 * d) for q, r in zip(ndt(moved(START, i, d), both_walls, SCAN)[1], ndt(moved(START, i, -d), both_walls, SCAN)[1], strict=True)] for i, d in enumerate(SMALL)]
holds("gradient and Hessian by hand equal the difference quotients", all(abs(q - r) < 1e-3 * (1 + abs(r)) for q, r in zip(gradient, by_score, strict=True))
      and all(abs(hessian[i][k] - by_slope[i][k]) < 1e-2 * (1 + abs(hessian[i][k])) for i, k in product(range(3), range(3))))


def match(start: Pose, guard: bool) -> tuple[Pose, int]:
    """Newton; with the guards of the text: a direction that leads down is turned round, a step is at most 0.1 long (and halved until the score rises)."""
    p, n = start, 0
    while n < 30:                                                        # max_iterations of Autoware
        n += 1
        now, g, h = ndt(p, both_walls, SCAN)
        step = solve(h, [-q for q in g])
        size = math.sqrt(sum(q * q for q in step))
        if guard:
            if sum(q * r for q, r in zip(step, g, strict=True)) < 0:
                step = [-q for q in step]
            scale = min(1.0, 0.1 / size)
            while scale > 1e-6 and ndt((p[0] + scale * step[0], p[1] + scale * step[1], p[2] + scale * step[2]), both_walls, SCAN)[0] <= now:
                scale /= 2
            step = [scale * q for q in step]
            size *= scale
        p = (p[0] + step[0], p[1] + step[1], p[2] + step[2])
        if size < 1e-6 or max(abs(q) for q in p) > 3:
            break
    return p, n


end, count = match((0.04, -0.04, 0.0), guard=False)
best = max((ndt((i / 200, k / 200, a / 2000), both_walls, SCAN)[0], i / 200, k / 200, a / 2000) for i, k, a in product(range(-6, 7), repeat=3))
holds(f"from 4 cm beside both walls it ends after {count} steps where a search over 2197 poses finds the largest score", max(abs(end[0] - best[1]), abs(end[1] - best[2])) < 0.006 and abs(end[2] - best[3]) < 0.0006, f"{1000 * end[0]:.1f} mm, {1000 * end[1]:.1f} mm")
wild, _ = match((0.2, -0.2, 0.0), guard=False)
calm, count = match((0.2, -0.2, 0.0), guard=True)
holds("from 20 cm plain Newton leaves", math.hypot(wild[0], wild[1]) > 0.2, f"({wild[0]:.2f}, {wild[1]:.2f}) m")
holds(f"   with the two guards it comes home after {count} steps", math.hypot(calm[0] - end[0], calm[1] - end[1]) < 0.002, f"{1000 * calm[0]:.1f} mm, {1000 * calm[1]:.1f} mm")
says("어림이 점수가 작아지는 쪽을 가리키면 방향을 뒤집습니다", "Autoware의 한계는 0.1입니다")
inner = SCAN_A[4:-4]
here, along, across = (ndt(p, one_wall, inner)[0] for p in ((0, 0, 0), (1.0, 0, 0), (0, 0.1, 0)))
holds("one wall: 1 m along it the score stays, 0.1 m across it falls", abs(along / here - 1) < 0.05 and across < 0.7 * here, f"{100 * (along / here - 1):+.1f} % and {100 * (across / here - 1):+.1f} %")
says("벽을 따라 1m 미끄러져도 점수는 거의 그대로입니다")
flat = {size: math.sqrt(cells_of(wall_a, size, size / 2)[(1, 0)][6]) for size in (1.0, 2.0, 4.0)}
holds("a larger cell does not widen the distribution of a flat wall (the roadmap's lesson says so)", max(flat.values()) - min(flat.values()) < 0.01, ", ".join(f"{k:g} m: {v:.3f}" for k, v in flat.items()))
niche = cells_of([(x, y - (0.5 if x % 4 > 3 else 0.0)) for x, y in wall_a], 4.0, 2.0)
holds("   but two shapes in one cell do", max(math.sqrt(c[6]) for c in niche.values()) > 1.5 * S, f"{max(math.sqrt(c[6]) for c in niche.values()):.2f} m")
last = one_wall[(5, 0)]
jump = math.exp(-((12 - last[0]) ** 2 * last[2] + 2 * (12 - last[0]) * -last[1] * last[3] + last[1] ** 2 * last[4]) / 2)
holds("a point that leaves the last cell loses its score at once (slam3 page 22: 'the score is smooth')", jump > 0.1, f"from {jump:.2f} to 0")
pairs = list(product((-1.0, 1.0), repeat=2))                     # every sample of two from a value that is -1 or 1, whose variance is 1
spread = [sum((v - sum(p) / 2) ** 2 for v in p) for p in pairs]
near("the variance of samples of two: divided by m and by m - 1", (sum(spread) / len(pairs) / 2, sum(spread) / len(pairs)), (0.5, 1))


def determinant(points: list[Point], more: float = 0.0) -> float:
    """Of the covariance of the points, with `more` on its diagonal (the class code adds 0.001 there)."""
    m = len(points)
    mx, my = sum(x for x, _ in points) / m, sum(y for _, y in points) / m
    sxx, syy = (sum(d * d for d in ds) / (m - 1) + more for ds in ([x - mx for x, _ in points], [y - my for _, y in points]))
    sxy = sum((x - mx) * (y - my) for x, y in points) / (m - 1)
    return sxx * syy - sxy * sxy


ruler = [(0.125 * i, 0.5) for i in range(16)]
holds("a perfectly straight wall: no inverse, with 0.001 on the diagonal there is one", determinant(ruler) == 0 < determinant(ruler, 0.001), f"determinants {determinant(ruler):g} and {determinant(ruler, 0.001):.1e}")
says("수업의 코드는 그래서 대각선에 0.001을 더합니다", "평균도 같은 점들에서 구했기 때문입니다")

section("into the filter")
near("variance, seconds in 50 steps", (0.15 ** 2, 50 / 50), (0.0225, 1), 1e-12)
gains = [0.0225 / (0.0225 + r) for r in (0.0225 / 4, 0.0225, 0.0225 * 4)]
holds("a smaller R corrects more", gains[0] > gains[1] > gains[2], ", ".join(f"{g:.2f}" for g in gains))
c1, c2 = 10 * (1 - 0.55), 0.55 / CELL ** 3                       # multigrid_ndt_omp_impl.hpp l. 259-263: outlier ratio 0.55, cells of 2 m
expect("the largest score of a point in Autoware", math.log((c1 + c2) / c2), 4.2, 0.05)
holds("the threshold 2.3 is a little over half of it", 0.5 < 2.3 / 4.2 < 0.6, f"{2.3 / 4.2:.2f}")
says("표준편차 0.15m짜리 측정", "이 값의 제곱, 0.0225입니다", "문턱(threshold) 2.3을", "가장 큰 점수가 4.2입니다", "지난 50걸음, 곧 1초 동안")

# ------------------------------------------------------------------ prediction
section("prediction")


def fit(offset: float, yaw: float) -> float:
    return 1 / max((offset / 0.5) ** 2 + (yaw / 5) ** 2, 1e-6)


near("a car 0.5 m off and turned by 5 degrees, one 0.25 m off and straight", (fit(0.5, 5), fit(0.25, 0)), (0.5, 4))
near("keeping and changing the lane out of one lanelet, a car that drives straight on", (1.0 / 1.3, 0.3 / 1.3), (0.77, 0.23), 0.005)
near("changing and keeping, a car that has begun to change", (1.0 / 1.9, 0.9 / 1.9), (0.53, 0.47), 0.005)
holds("beside a lanelet that fits exactly the others get next to nothing", fit(0, 0) / (fit(0, 0) + fit(0.25, 0)) > 0.999)
near("points and metres of a car, of a pedestrian", (15 / 0.5, 10 * 15, 10 / 0.5, 1.39 * 10), (30, 150, 20, 13.9), 1e-9)
says(r"\(15 \div 0.5 = 30\)개", r"\(10 \times 15 = 150\)m 앞", r"\(1.39 \times 10 = 13.9\)m 앞", "두 길의 확률은 0.5씩입니다", r"\(1.0 \div 1.3 = 0.77\)", r"\(0.3 \div 1.3 = 0.23\)", r"\(1.0 \div 1.9 = 0.53\)", r"\(0.9 \div 1.9 = 0.47\)")

# ------------------------------------------------------------------ the stop and the way in the delay
section("the stop (the roadmap's lesson leaves the jerk out)")


def braking(v: float, a: float, jerk: float = math.inf, dt: float = 1e-4) -> list[Point]:
    """Brake step by step, (metres, m/s): the brake builds up and lets go again with the jerk."""
    way, acc, rest, out = 0.0, 0.0, v, [(0.0, v)]
    while rest > 1e-6:
        release = acc * acc / (2 * jerk) if jerk < math.inf else 0.0          # the speed that goes while the brake is let go
        if jerk == math.inf:
            acc = a
        elif rest <= release:
            acc = max(acc - jerk * dt, 1e-3)
        else:
            acc = min(acc + jerk * dt, a)
        new = max(rest - acc * dt, 0.0)
        way += (rest + new) / 2 * dt
        rest = new
        out.append((way, rest))
    return out


def plain_stop(v: float, a: float) -> float:
    return v * v / (2 * a)


def smooth_stop(v: float, a: float, jerk: float) -> float:
    return v / 2 * (v / a + a / jerk)


expect("15 km/h in m/s", 15 / 3.6, V15, 0.005)
near("without jerk: way, brake from", (plain_stop(V15, 1.0), 25 - plain_stop(V15, 1.0)), (8.7, 16.3), 0.05)
near("with the jerk 1.0: way, brake from", (smooth_stop(V15, 1.0, 1.0), 25 - smooth_stop(V15, 1.0, 1.0)), (10.8, 14.2), 0.05)
near("hard, without jerk and with 1.5: ways", (plain_stop(V15, 2.5), smooth_stop(V15, 2.5, 1.5)), (3.5, 7.0), 0.05)
near("   brake from", (25 - plain_stop(V15, 2.5), 25 - smooth_stop(V15, 2.5, 1.5)), (21.5, 18.0), 0.06)
soft = braking(V15, 1.0, 1.0)
near("   the four ways braked step by step", (braking(V15, 1.0)[-1][0], soft[-1][0], braking(V15, 2.5)[-1][0], braking(V15, 2.5, 1.5)[-1][0]), (8.69, 10.78, 3.48, 6.95), 0.02)
first = next(p for p in soft if p[0] and p[1] <= V15 - 0.5)              # where the brake has built up, after 1 s
extra = first[0] - (plain_stop(V15, 1.0) - plain_stop(first[1], 1.0))
near("the jerk costs in all, and in the first second", (smooth_stop(V15, 1, 1) - plain_stop(V15, 1), extra), (2.1, 2.1), 0.07)
says(r"= 8.7\ \text{m}", r"\(25 - 8.7 = 16.3\)m에서", r"\times (4.17 + 1) = 10.8\ \text{m}", "그래서 14.2m에서 시작합니다. 늘어난 2.1m는 거의 모두 처음 1초에", r"= 7.0\)m가 필요하므로 18.0m에서", r"\(25 - 3.5 = 21.5\)m에서")

section("control and the latency budget")
near("horizon (s), way of the late steering at 50 km/h (m)", (50 * 0.1, V50 * 0.24), (5, 3.3), 0.05)
says(r"\(13.89 \times 0.24 = 3.3\)m", "0.1초짜리 50걸음, 5초")
near("the sum, and with a wait for planning (ms)", (100 + 100 + 30 + 100, 100 + 100 + 100 + 30 + 100), (330, 430))
near("50 km/h: way in the delay, braking, both", (V50 * 0.33, plain_stop(V50, 2.5), V50 * 0.33 + plain_stop(V50, 2.5)), (4.6, 38.6, 43.2), 0.05)
expect("   braked step by step", braking(V50, 2.5)[-1][0], 38.6, 0.05)
near("100 km/h: way in the delay, braking", (V100 * 0.33, plain_stop(V100, 2.5)), (9.2, 154), 0.4)
near("   twice and four times", (V100 / V50, plain_stop(V100, 2.5) / plain_stop(V50, 2.5)), (2, 4), 1e-9)
near("the class robot: way in 330 ms, stopping distance, both (cm)", (50 * 0.33, 100 * plain_stop(0.5, 1.0), 50 * 0.33 + 12.5), (17, 12.5, 29), 0.5)
says(r"\(13.89 \times 0.33 = 4.6\)m", r"= 38.6\)m를 더", "43.2m를 가서 섭니다", "9.2m로 두 배가 되고, 줄이는 거리는 154m로 네 배", "330ms 동안 17cm를 갑니다. 멈춤 거리는 12.5cm", "따로 세면 합은 430ms", "적어도 43m 앞은")
near("computations in an hour, one in 10,000 of them", (10 * 3600, 36000 / 10000), (36000, 3.6))
says("한 시간에 36,000번입니다. 그런 일이 한 시간에 서너 번", "1만 번 가운데 9,999번이")
busy, done = [0.0, 0.0, 0.0], []                                          # scans every 0.1 s through three stages of 0.1 s
for k in range(50):
    t = 0.1 * k
    for stage in range(3):
        t = max(t, busy[stage]) + 0.1
        busy[stage] = t
    done.append((t, t - 0.1 * k))
near("three stages of 100 ms: age of a result, time between two", (done[-1][1], done[-1][0] - done[-2][0]), (0.3, 0.1), 1e-9)
near("the questions: 100 km/h in m/s, 0.2 s of it, 20 m/s for 0.25 s, the mistake 72", (V100, V100 * 0.2, 20 * 0.25, 72 * 0.25), (27.78, 5.6, 5, 18), 0.05)

section("one network")
near("UniAD: seconds a frame, how many times 100 ms, metres at 50 km/h", (1 / 1.8, 10 / 1.8, V50 / 1.8), (0.56, 5.6, 7.7), 0.05)
says(r"\(1 \div 1.8 = 0.56\)초", r"\(13.89 \div 1.8 = 7.7\)m")
near("UniAD Table 7: means of 1, 2, 3 s", (sum((0.48, 0.96, 1.65)) / 3, sum((0.05, 0.17, 0.71)) / 3), (1.03, 0.31), 0.0051)
for name, l2, hit, want in (("straight on (ID 7)", (0.38, 0.79, 1.33), (0.15, 0.60, 2.50), (0.83, 1.08)), ("Ego-MLP (ID 8)", (0.15, 0.32, 0.59), (0.00, 0.27, 0.85), (0.35, 0.37)),
                            ("UniAD as released (ID 2)", (0.35, 0.63, 0.99), (0.16, 0.43, 1.27), (0.66, 0.62))):
    near(f"Li et al. Table 1, {name}: means of 1, 2, 3 s", (sum(l2) / 3, sum(hit) / 3), want, 0.0051)
    says(f"| {want[0]:.2f}m | {want[1]:.2f}% |")

# ------------------------------------------------------------------ the class
section("what the class says (text of the decks)")
deck("navi3", 129, "0.1초마다 재기 → 지도 갱신 → 도착 판정 → 다시 계획 → 복구 → 명령", "여섯 단계")
deck("navi3", 133, "네 목적지 모두 도착, 75.5초, 충돌 0번")
deck("navi3", 103, "추정이 왼쪽으로 0.3m 틀리면 오른쪽 0.3m를 달리며")
deck("navi3", 75, "칸마다 '얼마나 가기 싫은지'")
deck("navi3", 130, "레이가 끝난 칸은 칠하고, 지나간 칸은 지운다")
deck("navi3", 85, "11번 모두, DWA는 1번 부딪혔다", "굴려 보는 1.5초 동안 장애물이 그 자리에 있다고 보는 것")
deck("navi3", 131, "while", "a_star")
deck("navi3", 132, "복구하거나, 몬다")
deck("navi3", 112, "행동 트리가 서버들을 부른다")
deck("navi3", 136, "물러서고 돌기 세 번, 21.8초에 포기")
deck("navi3", 138, "EKF 추정값으로 달려 본다")
deck("navi3", 124, "map에서 본 base_link를 직접 내지", "map → odom만")
deck("navi3", 113, "Nav2 Kilted(2025-06)에 Route Server가 처음 들어왔다")
deck("navi3", 80, "전역 계획 (global planner) 지역 계획 (local planner, 제어기)")
deck("navi3", 137, "'길 건너기'가 더 붙는다")
deck("navi3", 83, "멈춤 거리 v 0.5 → 0.25/2 = 0.125m")
deck("navi3", 86, "Collision Monitor")
deck("navi3", 134, "지름 0.36m")
deck("slam3", 17, "긴 복도에서 ICP")
deck("slam3", 22, "짝 찾기가 없고 점수가 매끄럽다", "0.5m 17.7mm", "1.0m 6.1mm", "2.0m 8.8mm")
says("17.7mm, 6.1mm, 8.8mm")

# ------------------------------------------------------------------ where the links lead
section("the places our links lead to (a word of the heading there)")
ANCHORS = {key: {a["id"]: a["heading"] for a in value["anchors"]} for key, value in json.loads((HERE.parent.parent / "site" / "anchors.json").read_text(encoding="utf-8")).items()}
HEADINGS = {i: title for path in (HERE.parent / "lessons").glob("*.md") for title, i in re.findall(r"^#{3,4} (.+?) \{#([\w-]+)\}$", path.read_text(encoding="utf-8"), re.MULTILINE)}
PLACES = {"ch1#closed-loop": "닫힌 고리", "ch5#s22": "시간", "ch8#s2": "1차원 칼만 필터", "ch8#s4": "확장 칼만 필터", "ch9#s8": "8차시", "ch11#s12-3": "두 장의 투명 필름 맞추기", "ch11#s12-3f": "처음 추측",
          "ch12#s14": "PID", "ch12#s15-10": "고리 안의 고리", "ch13#s17-3": "다익스트라", "detgrad#s3": "기울기", "dwa#discard": "버리기", "dwa#loop": "한 주기씩 돌려 보기"}
PARTS = {"ch14-sessions#24": "24차시", "ch14-sessions#25": "25차시", "path-tracking#controller": "제어기", "path-tracking#delay": "지연", "path-tracking#mpc": "모델 예측 제어", "path-tracking#pursuit": "순수 추종", "classical-pick#e2e": "end-to-end", "behavior-cloning#data": "",
         "behavior-cloning#compounding": "오차", "behavior-cloning#end-to-end": "end-to-end", "dagger#gap": "", "diffusion-policy#heads": "head"}
used = set(re.findall(r"\(page:([\w-]+#[\w-]+)\)", LESSON))
holds("other pages of the site", used == set(PLACES) and all(PLACES[u] in ANCHORS[u.split("#")[0]].get(u.split("#")[1], "\0") for u in used), f"{len(used)} places" if used == set(PLACES) else str(used ^ set(PLACES)))
used = set(re.findall(r"\(lesson:([\w-]+#[\w-]+)\)", LESSON))
holds("our own lessons", used == set(PARTS) and all(PARTS[u] in HEADINGS.get(u.replace("#", "-"), "\0") for u in used), f"{len(used)} places" if used == set(PARTS) else str(used ^ set(PARTS)))

# ------------------------------------------------------------------ the figures
section("the figures")


def figure(name: str) -> ET.Element:
    return ET.parse(FIGURES / f"{name}.svg").getroot()


def colour(e: ET.Element, key: str = "stroke") -> str:
    found = re.search(r"--lf-([a-z0-9-]+),", e.get(key, ""))
    return found.group(1) if found else ""


def lines(name: str, want: str, width: str = "") -> list[tuple[float, float, float, float]]:
    return [tuple(float(e.get(k)) for k in ("x1", "y1", "x2", "y2")) for e in figure(name).iter(SVG + "line") if colour(e) == want and (not width or e.get("stroke-width") == width)]


def curves(name: str, want: str) -> list[list[Point]]:
    return [[(float(x), float(y)) for x, y in (q.split(",") for q in p.get("points", "").split())] for p in figure(name).iter(SVG + "polyline") if colour(p) == want]


def dots(name: str, want: str, key: str = "fill", r: str = "") -> list[Point]:
    return [(float(c.get("cx")), float(c.get("cy"))) for c in figure(name).iter(SVG + "circle") if colour(c, key) == want and (not r or c.get("r") == r)]


def words(name: str) -> str:
    return " | ".join("".join(t.itertext()) for t in figure(name).iter(SVG + "text"))


def second(x: float) -> float:
    return (x - 300) / 1300


near("stack-pipeline: scans (s)", [second(x) for x, _ in dots("stack-pipeline", "blue-f")], (0, 0.1, 0.2, 0.3), 1e-3)
near("   poses every", [b - a for a, b in pairwise(second(s[0]) for s in lines("stack-pipeline", "violet", "2.4"))], [0.02] * 15, 1e-3)
plans = [second(s[0]) for s in lines("stack-pipeline", "green", "4")]
orders = [second(s[0]) for s in lines("stack-pipeline", "red", "2.4")]
near("   trajectories every, commands every", (plans[1] - plans[0], plans[2] - plans[1], *(b - a for a, b in pairwise(orders))), (0.1, 0.1, *[0.03] * 10), 1e-3)
near("   commands on the marked trajectory", (sum(plans[0] < t <= plans[1] for t in orders),), (3,))
holds("   and the words say so; no word of 'one after the other'", "궤적 하나로 세 번" in words("stack-pipeline") and "차례로" not in words("stack-pipeline"))

M, PX, PY, PM, PH = 60, 566, 300, 400, 200                                # px a metre of the map; foot of the plot, px a metre, px of the score 1
centre_y, centre_x = 126, 330
scan = dots("ndt-matching", "blue-f", r="3.4")
near("ndt-matching: the scan lies beside both walls by (m)", (abs(scan[0][1] - centre_y) / M, abs(scan[-2][0] - centre_x) / M), (0.2, 0.2), 1e-3)
ovals = [(float(e.get("rx")) / M, float(e.get("ry")) / M) for e in figure("ndt-matching").iter(SVG + "ellipse")]
near("   ellipses: 1.5 standard deviations along and across a wall that fills the cell (m)", ovals[0], (1.5 * 2 / math.sqrt(12), 0.15), 2e-3)
bell = curves("ndt-matching", "blue")[0]
expect("   the bell curve, largest distance (px)", max(abs(y - (PY - PH * score((x - PX) / PM))) for x, y in bell), 0, 0.3)
near("   its four points", [(PY - y) / PH for _, y in dots("ndt-matching", "amber-f")], (1, 0.61, 0.14, 0.01), 0.005)
band = next(e for e in figure("ndt-matching").iter(SVG + "rect") if colour(e, "fill") == "green-soft")
expect("   half the green band (m)", float(band.get("width")) / 2 / PM, 0.0707, 2e-4)

borders = [s for s in lines("lanelet2-map", "text") if s[1] == s[3]]
shared = set(dots("lanelet2-map", "text"))
holds("lanelet2-map: A gives its two end points to B and C", {(300.0, 118.0), (300.0, 182.0)} <= shared and any(s[2] == 300 for s in borders))
outer = [p for c in (*curves("lanelet2-map", "text2"), *curves("lanelet2-map", "text")) for p in c if p[1] < 232 and p[0] > 300 and abs(math.dist(p, (300, 232)) - 114) < 1]
inner_ = [p for c in curves("lanelet2-map", "text") for p in c if p[1] < 232 and abs(math.dist(p, (300, 232)) - 50) < 1]
holds("   the turn keeps the width of the lane", len(outer) > 10 and len(inner_) > 10, f"{len(outer)} and {len(inner_)} points on circles of 114 and 50 px, 64 px apart like the borders of A")
route = lines("lanelet2-map", "green", "2.6")[0]
holds("   the route runs from A into B", route[0] < 300 < route[2] and 118 < route[1] < 182)

straight = dots("map-prediction", "blue-f")
rings, turned = dots("map-prediction", "violet", "stroke"), dots("map-prediction", "violet-f")
near("map-prediction: points of the two paths (the roadmap's figure has 35)", (len(straight), len(rings) + len(turned)), (30, 30))
near("   way to the last point (m), 4 px a metre", ((straight[-1][0] - 48) / 4,), (150,), 1e-6)
gaps = [math.dist(p, q) / 4 for p, q in pairwise([*rings, *turned])]
holds("   5 m from point to point, also in the turn", all(4.9 < g < 5.01 for g in gaps), f"{min(gaps):.2f} to {max(gaps):.2f} m as the crow flies")
holds("   both paths have the probability 0.5", words("map-prediction").count("확률 0.5") == 2)

SX, SY, KX, KY = 62, 356, 20, 44                                          # origin, px a metre, px a m/s
drawn, dashed = curves("planning-layers", "violet")[0], curves("planning-layers", "amber")[0]
near("planning-layers: where the two lines begin to fall, where they end (m)", ((drawn[1][0] - SX) / KX, (dashed[0][0] - SX) / KX, (drawn[-1][0] - SX) / KX, (dashed[-1][0] - SX) / KX), (14.2, 16.3, 25, 25), 0.03)
start = 25 - soft[-1][0]
worst = max(min(math.dist((x, y), (SX + KX * (start + d), SY - KY * v)) for d, v in soft[::20]) for x, y in drawn[2:])
expect("   the thick line against the brake step by step, largest distance (px)", worst, 0, 0.5)
expect("   the dashed line against v^2 = v0^2 - 2ad (px)", max(abs(y - (SY - KY * math.sqrt(max(V15 ** 2 - 2 * (x - dashed[0][0]) / KX, 0)))) for x, y in dashed[:-2]), 0, 1.0)
stone = next(e for e in figure("planning-layers").iter(SVG + "rect") if colour(e, "fill") == "red-f")
expect("   the obstacle (m)", (float(stone.get("x")) - SX) / KX, 30, 1e-6)

LX, LY, LT, LM = 62, 296, 640, 13                                         # origin, px a second, px a metre
for name, kmh in (("red", 100), ("amber", 50), ("green", 30)):
    expect(f"latency-distance: {kmh} km/h after 0.6 s (m)", (LY - lines("latency-distance", name, "2.6")[0][3]) / LM, kmh / 3.6 * 0.6, 0.01)
near("   the three points on the line of 50 km/h (s)", [(x - LX) / LT for x, _ in dots("latency-distance", "amber-f")], (0.1, 0.33, 0.556), 1e-3)
near("   and their metres", [(LY - y) / LM for _, y in dots("latency-distance", "amber-f")], (1.4, 4.6, 7.7), 0.05)
said = words("modular-vs-e2e")
holds("modular-vs-e2e: five losses, and what is frozen (the roadmap's figure sends one loss back through everything)", "손실 다섯을 더해 함께 학습" in said and "단계의 학습에서 고정" in said)

print("\n" + ("OK" if not failed else "differs: " + "; ".join(failed)))
sys.exit(1 if failed else 0)
