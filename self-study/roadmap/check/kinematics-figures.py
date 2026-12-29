"""The six figures of the two chapter 3 lessons, drawn from the programs that stand on the page (needs numpy).

    python check/kinematics-figures.py        writes figures/forward-kinematics/*.svg and figures/inverse-kinematics/*.svg

Drawn for this site beside the text adapted from the Robotics Roadmap (CC BY-NC-SA 4.0). Change a figure here, never in the SVG file.
"""
import contextlib
import io
import math
import runpy
from pathlib import Path

import numpy as np

KIT = Path(__file__).resolve().parent.parent
DARK = {"bg": "#111A21", "box": "#1A2731", "line": "#2C3B47", "axis": "#6B7D8A", "tick": "#A3B2BC", "text2": "#B3C0C9", "text": "#E8EEF2",
        "blue": "#7EBBE0", "amber": "#E2AC63", "green": "#80CDA7", "red": "#E8A0A0"}


def c(name: str) -> str:
    return f"var(--lf-{name},{DARK[name]})"


def program(name: str) -> dict:
    with contextlib.redirect_stdout(io.StringIO()):
        return runpy.run_path(str(KIT / "code" / name))


class Fig:
    def __init__(self, width: int, height: int):
        self.size = width, height
        self.parts = [f'<rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="12" fill="{c("bg")}" stroke="{c("line")}"/>']

    def text(self, x, y, words, colour="text", size=13, anchor="start"):
        self.parts.append(f'<text x="{x:.1f}" y="{y:.1f}" fill="{c(colour)}" font-size="{size}" text-anchor="{anchor}">{words}</text>')

    def line(self, x1, y1, x2, y2, colour="line", width=1.0, dash=""):
        extra = f' stroke-dasharray="{dash}"' if dash else ""
        self.parts.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{c(colour)}" stroke-width="{width}" stroke-linecap="round"{extra}/>')

    def path(self, points, colour, cls, width=2.2, dash=""):
        extra = f' stroke-dasharray="{dash}"' if dash else ""
        joined = " ".join(f"{x:.1f},{y:.1f}" for x, y in points)
        self.parts.append(f'<polyline class="{cls}" points="{joined}" fill="none" stroke="{c(colour)}" stroke-width="{width}" stroke-linejoin="round" stroke-linecap="round"{extra}/>')

    def dot(self, x, y, colour, r=4.0, hollow=False):
        fill = c("bg") if hollow else c(colour)
        self.parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{fill}" stroke="{c(colour)}" stroke-width="2"/>')

    def arrow(self, x1, y1, x2, y2, colour, width=2.0):
        length = math.hypot(x2 - x1, y2 - y1)
        self.line(x1, y1, x2, y2, colour, width)
        if length > 5:
            ux, uy = (x2 - x1) / length, (y2 - y1) / length
            s = min(8.0, length * 0.5)
            wing = [(x2 - s * ux + s * 0.5 * uy, y2 - s * uy - s * 0.5 * ux), (x2, y2), (x2 - s * ux - s * 0.5 * uy, y2 - s * uy + s * 0.5 * ux)]
            self.parts.append(f'<polygon points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in wing)}" fill="{c(colour)}"/>')

    def arc(self, cx, cy, r, start, end, colour, width=2.0, head=True, dash=""):
        """From start to end (degrees, counter-clockwise, y up)."""
        n = 24
        points = [(cx + r * math.cos(math.radians(start + (end - start) * k / n)), cy - r * math.sin(math.radians(start + (end - start) * k / n))) for k in range(n + 1)]
        self.path(points, colour, "arc", width, dash)
        if head:
            self.arrow(*points[-4], *points[-1], colour, width)

    def save(self, lesson, name):
        w, h = self.size
        out = KIT / "figures" / lesson / f"{name}.svg"
        out.parent.mkdir(parents=True, exist_ok=True)
        head = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" font-family="inherit">'
        out.write_text(head + "\n" + "\n".join(self.parts) + "\n</svg>\n", encoding="utf-8", newline="\n")


def spin(point, centre, degrees):
    a = math.radians(degrees)
    x, y = point[0] - centre[0], point[1] - centre[1]
    return centre[0] + x * math.cos(a) - y * math.sin(a), centre[1] + x * math.sin(a) + y * math.cos(a)


# 1. the product of exponentials on the two-link arm: turn about the noted axes, elbow first
fig = Fig(760, 262)
S, base = 250, 197
poses = [[(0, 0), (0.4, 0), (0.7, 0)]]
poses.append([poses[0][0], poses[0][1], spin(poses[0][2], (0.4, 0), 45)])
poses.append([spin(p, (0, 0), 30) for p in poses[1]])
heads = ["모두 0도인 자세", "1. 팔꿈치 축으로 45도", "2. 어깨 축으로 30도"]
for k, pose in enumerate(poses):
    x0 = 40 + 245 * k
    at = lambda p, x0=x0: (x0 + S * p[0], base - S * p[1])  # noqa: E731
    fig.text(x0 - 12, 32, heads[k], "text", 14)
    if k:
        fig.path([at(p) for p in poses[k - 1]], "axis", "before", 3, "5 6")
    fig.path([at(p) for p in pose], "blue", "arm", 6)
    for p in ((0, 0), (0.4, 0)):
        fig.dot(*at(p), "amber", 6, hollow=True)
    fig.dot(*at(pose[2]), "green", 5)
    tip = at(pose[2])
    label = f"({pose[2][0]:.3f}, {pose[2][1]:.3f})"
    fig.text(*((tip[0] + 4, tip[1] - 14) if k else (tip[0] + 6, tip[1] - 14)), label, "green", 13, "end" if k == 0 else "middle")
    fig.text(at((0, 0))[0], base + 26, "(0, 0)", "amber", 12, "middle")
    fig.text(at((0.4, 0))[0], base + 26, "(0.4, 0)", "amber", 12, "middle")
x0 = 40 + 245
fig.arc(x0 + S * 0.4, base, S * 0.3, 4, 41, "red")
x0 += 245
r = S * math.hypot(*poses[1][2])
a = math.degrees(math.atan2(poses[1][2][1], poses[1][2][0]))
fig.arc(x0, base, r, a + 3, a + 27, "red")
fig.text(28, 246, "주황 고리: 0도 자세에서 한 번 적어 둔 두 축의 자리. 끝까지 바뀌지 않습니다.", "text2", 12.5)
fig.save("forward-kinematics", "fixed-axes")

# 2. calibration: error arrows at the tips
cal = program("forward-kinematics/calibrate.py")
rng = np.random.default_rng(3)
cal["measure"].__globals__["rng"] = rng
few = cal["random_poses"](12)
found = cal["calibrate"](few, cal["measure"](few))
grid = np.deg2rad(np.array([[a, b] for a in range(4, 95, 15) for b in (-125, -100, -75, -50, -30)], dtype=float))
grid = grid[cal["tip"](grid, cal["NOMINAL"])[:, 1] > 0.03]
fig = Fig(760, 318)
cases = [("보정 전", cal["NOMINAL"], 0.0, "red"), ("보정한 뒤", found, 0.0, "green"), ("보정한 뒤 0.5kg을 들면", found, 0.5, "amber")]
for k, (head, numbers, load, colour) in enumerate(cases):
    x0, S, base = 42 + 245 * k, 270, 238
    fig.text(x0 - 14, 32, head, "text", 14)
    fig.line(x0, base, x0 + S * 0.72, base, "axis")
    fig.line(x0, base, x0, base - S * 0.68, "axis")
    fig.dot(x0, base, "axis", 5)
    computed, real = cal["tip"](grid, numbers), cal["measure"](grid, load)
    for p, m in zip(computed, real):
        fig.dot(x0 + S * p[0], base - S * p[1], colour, 1.6)
        fig.arrow(x0 + S * p[0], base - S * p[1], x0 + S * (p[0] + 8 * (m - p)[0]), base - S * (p[1] + 8 * (m - p)[1]), colour, 1.8)
    fig.text(x0 + S * 0.36, base + 24, "어깨에서 앞으로 0.7m까지", "tick", 12, "middle")
fig.text(28, 300, "점은 계산한 손끝이고, 화살표는 실제 손끝 쪽을 가리킵니다. 화살표의 길이는 어긋난 거리의 8배입니다.", "text2", 12.5)
fig.save("forward-kinematics", "calibration")

# 3. transposed Jacobian: distance left per step
tr = program("inverse-kinematics/transpose.py")
fig = Fig(760, 350)
x0, y0, w, h = 66, 26, 540, 262
x_of, y_of = lambda n: x0 + w * n / 60, lambda d: y0 + h * (3 - math.log10(d)) / 3.0
for v in (1000, 100, 10, 1):
    fig.line(x0, y_of(v), x0 + w, y_of(v), "axis" if v == 1 else "line")
    fig.text(x0 - 8, y_of(v) + 4, f"{v}mm", "tick", 12, "end")
for n in range(0, 61, 10):
    fig.line(x_of(n), y0 + h, x_of(n), y0 + h + 4, "axis")
    fig.text(x_of(n), y0 + h + 19, str(n), "tick", 12, "middle")
runs = [("이득 8", tr["fixed_gain"](8), "red"), ("이득 0.5", tr["fixed_gain"](0.5), "axis"), ("이득 3", tr["fixed_gain"](3), "amber"),
        ("걸음마다 정한 이득", tr["best_gain"], "blue"), ("DLS, λ = 0.05", tr["damped"], "green")]
for name, step, colour in runs:
    d = tr["solve"](step, 61)
    fig.path([(x_of(n), y_of(min(max(v, 1), 1000))) for n, v in enumerate(d)], colour, "distance", 1.6 if colour == "red" else 2.4)
for (name, _, colour), (tx, ty) in zip(runs, ((612, 74), (612, 130), (612, 268), (322, 250), (110, 250))):
    fig.text(tx, ty, name, "text2" if colour == "axis" else colour, 13)
fig.text(x0 + w / 2, 334, "걸음", "tick", 12, "middle")
fig.save("inverse-kinematics", "transpose")

# 4. weights: the five-joint arm from above
fig = Fig(760, 208)
wt = program("inverse-kinematics/weights.py")
for k, (weight, head) in enumerate(((1, "가중치 1"), (0.3, "가중치 0.3"), (0.01, "가중치 0.01"))):
    x0, y0, S = 44 + 245 * k, 134, 430
    position, angle, waist = wt["solve"](wt["FIVE"], [0, 30, 60, 30, 0], weight)
    fig.text(x0 - 16, 32, head, "text", 14)
    goal = (x0 + S * 0.4, y0)
    fig.line(x0, y0, x0 + 196, y0, "line", 1.2, "4 5")
    fig.dot(*goal, "amber", 6, hollow=True)
    a = math.radians(waist)          # with one angle to choose, the tip stops where the target stands straight beside the arm
    tip = (0.4 * math.cos(a) ** 2, 0.4 * math.cos(a) * math.sin(a))
    end = (x0 + S * tip[0], y0 - S * tip[1])
    fig.line(x0, y0, *end, "blue", 6)
    fig.dot(x0, y0, "axis", 6)
    fig.dot(*end, "green", 4.5)
    along = lambda p, deg, n: (p[0] + n * math.cos(math.radians(deg)), p[1] - n * math.sin(math.radians(deg)))  # noqa: E731
    fig.arrow(*along(goal, 20, 8), *along(goal, 20, 40), "amber", 2.4)
    fig.arrow(*along(end, waist, 6), *along(end, waist, 34), "green", 2.4)
    fig.text(x0 - 16, 162, f"위치 {position:.1f}mm,", "text", 13)
    fig.text(x0 + 90, 162, f"자세 {angle:.1f}도 남음", "text", 13)
fig.text(28, 192, "위에서 본 팔. 주황 고리와 화살표가 목표의 위치와 자세이고, 초록이 풀이가 멈춘 손끝과 그 자세입니다.", "text2", 12.5)
fig.save("inverse-kinematics", "weights")

# 5. stuck at the shoulder's limit
fig = Fig(620, 292)
x0, y0, S = 250, 224, 330
target = (0.1, 0.5)


def arm(degrees):
    a, b = math.radians(degrees[0]), math.radians(degrees[0] + degrees[1])
    elbow = 0.4 * math.cos(a), 0.4 * math.sin(a)
    return [(0, 0), elbow, (elbow[0] + 0.3 * math.cos(b), elbow[1] + 0.3 * math.sin(b))]


at = lambda p: (x0 + S * p[0], y0 - S * p[1])  # noqa: E731
fig.line(x0 - 200, y0, x0 + 260, y0, "line")
fig.arc(x0, y0, 34, 0, 90, "axis", 2, head=False)
fig.text(x0 + 40, y0 - 16, "어깨의 한계 90도", "tick", 12)
fig.path([at(p) for p in arm((114.7, -87.6))], "axis", "outside", 4, "5 7")
fig.path([at(p) for p in arm((42.7, 87.6))], "green", "answer", 6)
fig.path([at(p) for p in arm((90.0, -102.8))], "red", "stuck", 6)
fig.dot(x0, y0, "axis", 7)
fig.dot(*at(target), "amber", 7, hollow=True)
fig.text(at(target)[0] + 14, at(target)[1] - 4, "목표 (0.1, 0.5)", "amber", 13)
fig.text(at((0.33, 0.3))[0], at((0.33, 0.3))[1], "시작 (60, 60)도: 닿음", "green", 13)
fig.text(at(arm((90.0, -102.8))[2])[0] + 12, at(arm((90.0, -102.8))[2])[1] - 14, "시작 (60, −60)도: 255mm 남음", "red", 13)
fig.text(at((-0.19, 0.42))[0], at((-0.19, 0.42))[1], "어깨 114.7도:", "text2", 13, "end")
fig.text(at((-0.19, 0.42))[0], at((-0.19, 0.42))[1] + 18, "한계 밖의 답", "text2", 13, "end")
fig.text(28, 272, "어깨의 한계는 ±90도입니다. 빨간 팔은 어깨가 90도에 붙은 채 움직이지 못합니다.", "text2", 12.5)
fig.save("inverse-kinematics", "stuck")

# 6. unreachable target: distance per step
un = program("inverse-kinematics/unreachable.py")


def distances(damping, longest, steps=40):
    q, d = np.deg2rad([0.0, 30.0]), []
    for _ in range(steps + 1):
        e = un["TARGET"] - un["tip"](q)
        d.append(1000 * float(np.linalg.norm(e)))
        e = e * min(1, longest / np.linalg.norm(e))
        J = un["jacobian"](q)
        q = q + J.T @ np.linalg.solve(J @ J.T + damping**2 * np.eye(2), e)
    return d


fig = Fig(760, 330)
x0, y0, w, h = 66, 24, 540, 240
x_of, y_of = lambda n: x0 + w * n / 40, lambda d: y0 + h * (500 - d) / 350
for v in (200, 300, 400, 500):
    fig.line(x0, y_of(v), x0 + w, y_of(v), "line")
    fig.text(x0 - 8, y_of(v) + 4, f"{v}mm", "tick", 12, "end")
for n in range(0, 41, 10):
    fig.line(x_of(n), y0 + h, x_of(n), y0 + h + 4, "axis")
    fig.text(x_of(n), y0 + h + 19, str(n), "tick", 12, "middle")
fig.line(x0, y0 + h, x0 + w, y0 + h, "axis")
for damping, longest, colour, width in ((0.05, math.inf, "red", 1.8), (0.1, math.inf, "amber", 2.4), (0.2, math.inf, "green", 2.6)):
    fig.path([(x_of(n), y_of(min(d, 500))) for n, d in enumerate(distances(damping, longest))], colour, "left", width)
for y, words, colour in ((150, "λ = 0.05", "red"), (190, "λ = 0.1", "amber"), (222, "λ = 0.2", "green")):
    fig.text(614, y, words, colour, 13)
fig.text(70, y_of(172), "222mm: 이 팔이 다가갈 수 있는 가장 가까운 거리", "green", 12.5)
fig.text(x0 + w / 2, 314, "걸음", "tick", 12, "middle")
fig.save("inverse-kinematics", "unreachable")
print("OK: 6 figures")
