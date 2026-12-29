"""Draw the four figures of the part trajectory-generation (standard library and NumPy). The lesson's own figures show other
moves; these are computed with the programs of code/trajectory-generation.

    python check/trajectory-generation-figures.py [<folder>]     writes figures/trajectory-generation/*.svg, or into another folder for a look

check/trajectory-generation.py reads the finished figures and compares them with the text.
"""
# ruff: noqa: RUF001
import math
import sys
from pathlib import Path

import numpy as np

KIT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(KIT), str(KIT / "code" / "trajectory-generation")]
sys.dont_write_bytecode = True
import arrive_together  # noqa: E402
import figures  # noqa: E402
import jerk_limit  # noqa: E402
import round_corners  # noqa: E402

OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else KIT / "figures" / "trajectory-generation"
OUT.mkdir(parents=True, exist_ok=True)


def c(name: str) -> str:
    return figures.var(name)


def n(value: float) -> str:
    return figures.num(f"{value:.1f}")


class Svg:
    def __init__(self, name: str, width: int, height: int):
        self.name, self.width, self.height, self.items, self.defs = name, width, height, [], {}
        self.items.append(f'<rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="12" fill="{c("bg")}" stroke="{c("line")}"/>')

    def text(self, x: float, y: float, words: str, colour: str = "text2", size: int = 12, anchor: str = "start", bold: bool = False) -> None:
        weight = ' font-weight="600"' if bold else ""
        self.items.append(f'<text x="{n(x)}" y="{n(y)}" fill="{c(colour)}" font-size="{size}" text-anchor="{anchor}"{weight}>{words}</text>')

    def _marks(self, colour: str, width: float, dash: str, head: bool) -> str:
        extra = f' stroke-dasharray="{dash}"' if dash else ""
        if head:
            size = 5 if width >= 2.8 else 7
            key = f"trajectory-generation-{self.name}-{colour}-{size}"
            self.defs[key] = (f'<marker id="{key}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="{size}" markerHeight="{size}" orient="auto-start-reverse">'
                              f'<path d="M0,0 L10,5 L0,10 z" fill="{c(colour)}"/></marker>')
            extra += f' marker-end="url(#{key})"'
        return extra

    def line(self, x1: float, y1: float, x2: float, y2: float, colour: str = "text2", width: float = 1.8, dash: str = "", head: bool = False) -> None:
        self.items.append(f'<line x1="{n(x1)}" y1="{n(y1)}" x2="{n(x2)}" y2="{n(y2)}" stroke="{c(colour)}" stroke-width="{width}"{self._marks(colour, width, dash, head)}/>')

    def poly(self, points: list[tuple[float, float]], colour: str, width: float = 2.2, dash: str = "", head: bool = False) -> None:
        self.items.append(f'<polyline points="{" ".join(f"{n(x)},{n(y)}" for x, y in points)}" fill="none" stroke="{c(colour)}" stroke-width="{width}"{self._marks(colour, width, dash, head)} stroke-linejoin="round"/>')

    def area(self, points: list[tuple[float, float]], colour: str, opacity: float = 1) -> None:
        self.items.append(f'<polygon points="{" ".join(f"{n(x)},{n(y)}" for x, y in points)}" fill="{c(colour)}" fill-opacity="{opacity}"/>')

    def circle(self, x: float, y: float, r: float, colour: str, stroke: str = "") -> None:
        extra = f' stroke="{c(stroke)}" stroke-width="1.8"' if stroke else ""
        self.items.append(f'<circle cx="{n(x)}" cy="{n(y)}" r="{n(r)}" fill="{c(colour) if colour else "none"}"{extra}/>')

    def ellipse(self, x: float, y: float, rx: float, ry: float, colour: str, stroke: str) -> None:
        self.items.append(f'<ellipse cx="{n(x)}" cy="{n(y)}" rx="{n(rx)}" ry="{n(ry)}" fill="{c(colour)}" stroke="{c(stroke)}" stroke-width="1.6"/>')

    def rect(self, x: float, y: float, w: float, h: float, fill: str, stroke: str = "", rx: float = 6, dash: str = "") -> None:
        extra = f' stroke="{c(stroke)}" stroke-width="1.6"' if stroke else ""
        extra += f' stroke-dasharray="{dash}"' if dash else ""
        self.items.append(f'<rect x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}" rx="{rx}" fill="{c(fill) if fill else "none"}"{extra}/>')

    def box(self, x: float, y: float, w: float, h: float, title: str, sub: str = "", colour: str = "blue") -> None:
        """A module: a frame in its colour, the name, and what it does or gives below it."""
        self.rect(x, y, w, h, "box", colour)
        self.text(x + w / 2, y + (h / 2 - 3 if sub else h / 2 + 5), title, "text", 13, "middle", True)
        if sub:
            self.text(x + w / 2, y + h / 2 + 15, sub, "text2", 12, "middle")

    def write(self) -> None:
        defs = f"<defs>{''.join(self.defs.values())}</defs>\n" if self.defs else ""
        text = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.width} {self.height}" width="{self.width}" height="{self.height}" font-family="{figures.FONT}">\n'
                + defs + "\n".join(self.items) + "\n</svg>\n")
        found = figures.problems(text)
        (OUT / f"{self.name}.svg").write_text(text, encoding="utf-8", newline="\n")
        print(f"{self.name}.svg {self.width} x {self.height}", "; ".join(found) or "ok")


def axes(s, x0, y0, w, h, xmax, ymin, ymax, xticks, yticks, xlabel="", unit=""):
    """A plot frame; returns the function (x, y) -> place in the picture."""
    s.rect(x0, y0, w, h, "plot", "", 4)

    def at(x, y):
        return x0 + x / xmax * w, y0 + h - (y - ymin) / (ymax - ymin) * h
    for v in yticks:
        s.line(x0, at(0, v)[1], x0 + w, at(0, v)[1], "axis" if v == 0 else "line", 1)
        s.text(x0 - 8, at(0, v)[1] + 4, f"{v:g}", "tick", 12, "end")
    for v in xticks:
        s.line(at(v, 0)[0], y0 + h, at(v, 0)[0], y0 + h + 4, "axis", 1)
        s.text(at(v, 0)[0], y0 + h + 18, f"{v:g}", "tick", 12, "middle")
    if xlabel:
        s.text(x0 + w, y0 + h + 36, xlabel, "text2", 12, "end")
    if unit:
        s.text(x0, y0 - 9, unit, "text2", 12)
    return at


def thin(points, step):
    return points[::step] + ([] if (len(points) - 1) % step == 0 else [points[-1]])


# ------------------------------------------------------------------ 1 with and without a jerk limit
s = Svg("jerk", 760, 560)
TMAX = 3.6
moves = []
for j, colour in ((math.inf, "red"), (10.0, "blue")):
    ramp, hold, cruise = jerk_limit.phases(2.0, 1.0, 2.0, j)
    peak = 2.0 if j == math.inf else j * ramp
    omega, dt = 2 * math.pi * jerk_limit.FREQUENCY, jerk_limit.DT
    v = bend = rate = 0.0
    acc, vel, sway = [], [], []
    for i in range(int(TMAX / dt)):
        t = i * dt
        a = jerk_limit.acceleration(t, ramp, hold, cruise, peak) if t < 2 * (2 * ramp + hold) + cruise else 0.0
        rate += (-a - omega**2 * bend - 2 * jerk_limit.DAMPING * omega * rate) * dt
        bend += rate * dt
        v += a * dt
        acc.append((t, a)), vel.append((t, v)), sway.append((t, bend * jerk_limit.ARM * 1000))
    moves.append((colour, 2 * (2 * ramp + hold) + cruise, vel, acc, sway))
s.text(24, 32, "2rad를 가는 두 방법", "text", 14, bold=True)
s.line(438, 27, 466, 27, "red", 2.4)
s.text(472, 32, "사다리꼴 2.5초", "red", 12, bold=True)
s.line(588, 27, 616, 27, "blue", 2.4)
s.text(622, 32, "S-curve 2.7초", "blue", 12, bold=True)
rows = [(72, 118, 0, 1.2, (0, 0.5, 1), "속도 (rad/s)"), (226, 118, -2.4, 2.4, (-2, 0, 2), "가속도 (rad/s²)"), (380, 118, -10, 10, (-8, 0, 8), "도구 끝이 관절보다 앞서거나 뒤진 거리 (mm)")]
for k, (y, h, lo, hi, ticks, unit) in enumerate(rows):
    at = axes(s, 70, y, 660, h, TMAX, lo, hi, (0, 0.5, 1, 1.5, 2, 2.5, 3, 3.5) if k == 2 else (), ticks, "시간 (초)" if k == 2 else "", unit)
    for colour, total, *curves in moves:
        s.poly([at(*p) for p in thin(curves[k], 25 if k == 2 else 10)], colour, 2)
        s.line(at(total, 0)[0], y, at(total, 0)[0], y + h, colour, 1, "4 4")
s.write()

# ------------------------------------------------------------------ 2 cubic and quintic
s = Svg("polynomials", 760, 420)
s.text(24, 32, "2rad를 한계 안에서 가장 빨리 가는 네 곡선", "text", 14, bold=True)
curves = []
for name, colour, total in (("trapezoid", "red", 2.5), ("s", "blue", 2.7), ("cubic", "green", 3.0), ("quintic", "violet", 3.75)):
    vel, acc = [], []
    if total in (2.5, 2.7):
        vel, acc = moves[0 if total == 2.5 else 1][2:4]
        vel, acc = [p for p in vel if p[0] <= total], [p for p in acc if p[0] <= total]
    else:
        for i in range(401):
            u = i / 400
            v, a = (6 * u - 6 * u**2, 6 - 12 * u) if name == "cubic" else (30 * u**2 - 60 * u**3 + 30 * u**4, 60 * u - 180 * u**2 + 120 * u**3)
            vel.append((u * total, 2 * v / total)), acc.append((u * total, 2 * a / total**2))
        acc = [(0, 0), *acc, (total, 0)]
    curves.append((colour, total, vel, acc))
for x, words, colour in ((70, "사다리꼴 2.5초", "red"), (238, "S-curve 2.7초", "blue"), (406, "3차 곡선 3.0초", "green"), (574, "5차 곡선 3.75초", "violet")):
    s.line(x, 57, x + 28, 57, colour, 2.4)
    s.text(x + 34, 62, words, colour, 12, bold=True)
for k, (y, h, lo, hi, ticks, unit) in enumerate(((102, 112, 0, 1.2, (0, 0.5, 1), "속도 (rad/s)"), (252, 112, -2.4, 2.4, (-2, 0, 2), "가속도 (rad/s²)"))):
    at = axes(s, 70, y, 660, h, 4.0, lo, hi, (0, 1, 2, 3, 4) if k else (), ticks, "시간 (초)" if k else "", unit)
    for colour, _, *pair in curves:
        points = pair[k]
        s.poly([at(*p) for p in (thin(points, 10) if len(points) > 1000 else thin(points[1:-1], 8) if k == 0 else [points[0], *thin(points[1:-1], 8), points[-1]])], colour, 2)
s.write()

# ------------------------------------------------------------------ 3 apart and together
s = Svg("together", 760, 430)
s.text(24, 32, "관절 공간: 어깨와 팔꿈치", "text", 14, bold=True)
at0 = axes(s, 70, 66, 300, 300, 60, -80, 40, (), (-80, -40, 0, 40), "", "팔꿈치 (°)")
for v in (-80, -60, -40, -20):
    x = at0(v + 80, 0)[0]
    s.line(x, 366, x, 370, "axis", 1)
    s.text(x, 384, f"{v}", "tick", 12, "middle")
s.text(370, 402, "어깨 (°)", "text2", 12, "end")
times = np.linspace(0, 2.136, 200)
for pose, colour in ((arrive_together.together, "blue"), (arrive_together.apart, "red")):
    track = np.rad2deg([pose(t) for t in times])
    s.poly([at0(q[0] + 80, q[1]) for q in track], colour, 2.4)
    for t in np.arange(0.25, 2.1, 0.25):
        q = np.rad2deg(pose(t))
        s.circle(*at0(q[0] + 80, q[1]), 3, f"{colour}-f")
start, end = np.rad2deg(arrive_together.FROM), np.rad2deg(arrive_together.TO)
s.circle(*at0(start[0] + 80, start[1]), 5, "text")
s.text(at0(start[0] + 80, 0)[0] + 10, at0(0, start[1])[1] - 6, "시작", "text", 12, bold=True)
s.circle(*at0(end[0] + 80, end[1]), 5, "text")
s.text(at0(end[0] + 80, 0)[0] - 10, at0(0, end[1])[1] + 8, "첫 꼭짓점", "text", 12, "end", True)
s.text(96, 300, "함께 도착", "blue", 12, bold=True)
s.text(250, 130, "따로 도착", "red", 12, bold=True)

s.text(410, 32, "위에서 본 팔: 1.11초", "text", 14, bold=True)
SCALE, OX, OY = 385, 440, 146


def top(x, y):
    return OX + SCALE * x, OY - SCALE * y


s.rect(410, 66, 326, 300, "plot", "", 4)
for x, y, r in arrive_together.PILLARS:
    if y < 0.3:
        s.circle(*top(x, y), r * SCALE, "amber-soft", "amber")
s.text(top(0.47, 0)[0], top(0, 0.11)[1], "기둥", "amber", 12, "start", True)
for pose, colour in ((arrive_together.together, "blue"), (arrive_together.apart, "red")):
    q, p, heading, joints = pose(1.11), np.zeros(2), 0.0, [(0.0, 0.0)]
    for length, angle in zip(arrive_together.LENGTHS, q, strict=True):
        heading += angle
        p = p + length * np.array([math.cos(heading), math.sin(heading)])
        joints.append(tuple(p))
    s.poly([top(*j) for j in joints], colour, 7)
    for j in joints[1:-1]:
        s.circle(*top(*j), 4.5, "bg", colour)
s.circle(*top(0, 0), 9, "text2")
s.text(OX - 8, OY - 18, "받침", "text2", 12)
s.text(422, top(0, -0.43)[1], "함께 도착:", "blue", 12, bold=True)
s.text(422, top(0, -0.475)[1], f"{arrive_together.clearance(arrive_together.together(1.11)) * 1000:.0f}mm 떨어짐", "blue", 12, bold=True)
s.text(728, top(0, -0.12)[1], "따로 도착:", "red", 12, "end", True)
s.text(728, top(0, -0.165)[1], "16.7mm 파고듦", "red", 12, "end", True)
s.text(410, 402, "기둥 셋 가운데 둘만 그림", "text2", 12)
s.write()

# ------------------------------------------------------------------ 4 a rounded corner and the phase plane
s = Svg("phase-plane", 760, 400)
s.text(24, 32, "모서리 B를 둥글게", "text", 14, bold=True)
place, position, direction, curvature = round_corners.sample(round_corners.round_path(np.array([[0.0, 0.0], [1.0, 0.0], [1.0, 1.0]]), 0.1), 600)
speed2, _ = round_corners.fastest(place, direction, curvature)
s.rect(24, 66, 264, 264, "plot", "", 4)


def joint(x, y):
    return 62 + 190 * x, 292 - 190 * y


s.poly([joint(0, 0), joint(1, 0), joint(1, 1)], "axis", 1.6, "5 4")
s.poly([joint(*p) for p in position[::20]], "blue", 3, head=True)
for name, (x, y), dx, dy in (("A", (0, 0), 0, 22), ("B", (1, 0), 0, 22), ("C", (1, 1), 14, -2)):
    s.circle(*joint(x, y), 4, "text2")
    s.text(joint(x, y)[0] + dx, joint(x, y)[1] + dy, name, "text", 13, "middle", True)
arc = position[(np.abs(curvature).sum(axis=1) > 0)]
centre = (1 - 0.2414, 0.2414)
s.line(*joint(*centre), *joint(centre[0] + 0.2414 * math.cos(-math.pi / 4), centre[1] + 0.2414 * math.sin(-math.pi / 4)), "green", 1.6)
s.circle(*joint(*centre), 3, "green-f")
s.text(joint(*centre)[0] - 8, joint(*centre)[1] + 2, "반지름 0.24rad", "green", 12, "end")
s.text(joint(0.36, 0)[0], joint(0, 0)[1] - 12, "관절 1만 돎", "text2", 12, "middle")
s.text(joint(0.95, 0)[0], joint(0, 0.62)[1], "관절 2만 돎", "text2", 12, "end")
s.text(24, 356, "B와 원호 사이는 0.1rad", "text2", 12)

s.text(320, 32, "길 위의 거리와 빠르기", "text", 14, bold=True)
at = axes(s, 362, 66, 372, 264, 2.0, 0, 1.2, (0, 0.5, 1, 1.5), (0, 0.25, 0.5, 0.75, 1), "길을 따라 간 거리 (rad)", "빠르기 (rad/s)")
limit = []
for i in [*range(0, len(place), 4), len(place) - 1]:
    lo, hi = 0.0, (1.0 / np.abs(direction[i]).max()) ** 2
    d, b = direction[i], curvature[i]
    moving = np.abs(d) > 1e-9

    def allowed(x, d=d, b=b, moving=moving):
        if (np.abs(b[~moving] * x) > 2).any():
            return False
        middle, half = -b[moving] * x / d[moving], 2 / np.abs(d[moving])
        return (middle - half).max() <= (middle + half).min()
    if allowed(hi):
        lo = hi
    else:
        for _ in range(40):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if allowed(mid) else (lo, mid)
    limit.append((place[i], math.sqrt(lo)))
s.area([at(place[0], 1.2), *[at(*p) for p in limit], at(place[-1], 1.2)], "red-soft", 0.9)
s.poly([at(*p) for p in limit], "red", 1.8)
s.poly([at(p, math.sqrt(max(x, 0))) for p, x in [*list(zip(place, speed2, strict=True))[::8], (place[-1], 0.0)]], "blue", 3)
stop = [(0.0, 0.0)]
for start_s in (0.0, 1.0):
    stop += [(start_s + x, math.sqrt(max(0.0, min(1.0, 4 * x, 4 * (1 - x))))) for x in np.linspace(0, 1, 201)]
s.poly([at(min(p, 2.0), v) for p, v in stop], "axis", 1.6, "5 4")
s.text(at(1.0, 0)[0], at(0, 1.1)[1], "관절의 한계를 넘는 곳", "red", 12, "middle", True)
s.text(at(0.46, 0)[0], at(0, 0.84)[1], "둥근 길 2.60초", "blue", 12, "middle", True)
s.text(at(1.13, 0)[0], at(0, 0.3)[1], "B에서 멈춤 3.0초", "text2", 12)
s.write()
print("limit in the arc", min(v for _, v in limit), "middle of the arc", [round(v, 3) for p, v in limit if abs(p - place[-1] / 2) < 0.002], "time", round_corners.travel_time(place, speed2))
