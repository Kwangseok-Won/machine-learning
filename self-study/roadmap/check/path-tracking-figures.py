"""Draw the seven figures of the lesson path-tracking (standard library only). They are drawn here because the curves are
computed and because figures of the lesson were wrong (check/path-tracking.md, section 5). convert.py leaves them alone; only
with --force does it write the lesson's own versions again, and pt-dynamic-window.svg, which the page does not use.

    python check/path-tracking-figures.py [--against <the lesson's figures folder>]     writes figures/path-tracking/*.svg

Everything is drawn to scale. With --against the curves are held against those of the roadmap (commit 5dc3c08) and the
largest distance is printed. check/path-tracking.py reads the finished figures and compares them with the text.
"""
# ruff: noqa: RUF001
import argparse
import math
import sys
import xml.etree.ElementTree as ET
from itertools import pairwise
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
OUT = KIT / "figures" / "path-tracking"
sys.path.insert(0, str(KIT))
sys.dont_write_bytecode = True
import figures  # noqa: E402

parser = argparse.ArgumentParser()
parser.add_argument("--against", type=Path)
OLD = parser.parse_args().against
FONT = figures.FONT


def c(name: str) -> str:
    return figures.var(name)


def n(value: float) -> str:
    return figures.num(f"{value:.1f}")


class Svg:
    def __init__(self, name: str, width: int, height: int):
        self.name, self.width, self.height, self.items, self.defs = name, width, height, [], {}
        self.items.append(f'<rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="12" fill="{c("bg")}" stroke="{c("line")}"/>')

    def text(self, x: float, y: float, words: str, colour: str = "text2", size: int = 12, anchor: str = "start", bold: bool = False) -> None:
        """`words` may hold _e_ for a lower e: v_R_ -> v with a small R below the line."""
        parts = words.split("_")
        body = parts[0]
        for i in range(1, len(parts) - 1, 2):
            low, rest = parts[i], parts[i + 1]
            body += f'<tspan dy="4">{low}</tspan>' + (f'<tspan dy="-4">{rest}</tspan>' if rest else "")
        weight = ' font-weight="600"' if bold else ""
        self.items.append(f'<text x="{n(x)}" y="{n(y)}" fill="{c(colour)}" font-size="{size}" text-anchor="{anchor}"{weight}>{body}</text>')

    def line(self, x1, y1, x2, y2, colour="text2", width=1.8, dash="", head="") -> None:
        extra = f' stroke-dasharray="{dash}"' if dash else ""
        if head:
            size = 5 if width >= 2.8 else 7
            key = f"{self.name}-{colour}-{size}"
            self.defs[key] = (f'<marker id="path-tracking-{key}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="{size}" markerHeight="{size}" orient="auto-start-reverse">'
                              f'<path d="M0,0 L10,5 L0,10 z" fill="{c(colour)}"/></marker>')
            extra += f' marker-end="url(#path-tracking-{key})"'
        self.items.append(f'<line x1="{n(x1)}" y1="{n(y1)}" x2="{n(x2)}" y2="{n(y2)}" stroke="{c(colour)}" stroke-width="{width}"{extra}/>')

    def poly(self, points, colour, width=2.2, dash="", head=False) -> None:
        extra = f' stroke-dasharray="{dash}"' if dash else ""
        if head:
            size = 5 if width >= 2.8 else 7
            key = f"{self.name}-{colour}-{size}"
            self.defs[key] = (f'<marker id="path-tracking-{key}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="{size}" markerHeight="{size}" orient="auto-start-reverse">'
                              f'<path d="M0,0 L10,5 L0,10 z" fill="{c(colour)}"/></marker>')
            extra += f' marker-end="url(#path-tracking-{key})"'
        self.items.append(f'<polyline points="{" ".join(f"{n(x)},{n(y)}" for x, y in points)}" fill="none" stroke="{c(colour)}" stroke-width="{width}"{extra} stroke-linejoin="round"/>')

    def circle(self, x, y, r, colour, stroke="") -> None:
        extra = f' stroke="{c(stroke)}" stroke-width="1.6"' if stroke else ""
        self.items.append(f'<circle cx="{n(x)}" cy="{n(y)}" r="{n(r)}" fill="{c(colour)}"{extra}/>')

    def arc(self, x, y, r, a0, a1, colour, width=2.0, dash="") -> None:
        """Part of a circle, angles in degrees, counter-clockwise from the right as seen on the page."""
        steps = max(2, round(abs(a1 - a0) / 3))
        self.poly([(x + r * math.cos(math.radians(a0 + (a1 - a0) * i / steps)), y - r * math.sin(math.radians(a0 + (a1 - a0) * i / steps))) for i in range(steps + 1)], colour, width, dash)

    def robot(self, x, y, angle, scale=1.0) -> None:
        """A small robot with two wheels that looks `angle` degrees counter-clockwise from the right."""
        self.items.append(f'<g transform="translate({n(x)},{n(y)}) rotate({n(-angle)}) scale({scale})"><rect x="-18" y="-14" width="36" height="28" rx="6" fill="{c("box")}" stroke="{c("text")}" stroke-width="1.6"/>'
                          f'<rect x="-9" y="-19" width="18" height="5" rx="2" fill="{c("text")}"/><rect x="-9" y="14" width="18" height="5" rx="2" fill="{c("text")}"/><path d="M6,-6 L16,0 L6,6 z" fill="{c("text")}"/></g>')

    def wheel(self, x, y, angle, colour, length=28, width=10) -> None:
        self.items.append(f'<g transform="translate({n(x)},{n(y)}) rotate({n(-angle)})"><rect x="{n(-length / 2)}" y="{n(-width / 2)}" width="{length}" height="{width}" rx="3" fill="{c(colour)}"/></g>')

    def rect(self, x, y, w, h, fill, stroke="", rx=6) -> None:
        extra = f' stroke="{c(stroke)}" stroke-width="1.6"' if stroke else ""
        self.items.append(f'<rect x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}" rx="{rx}" fill="{c(fill)}"{extra}/>')

    def write(self) -> None:
        defs = f"<defs>{''.join(self.defs.values())}</defs>\n" if self.defs else ""
        text = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.width} {self.height}" width="{self.width}" height="{self.height}" font-family="{FONT}">\n'
                + defs + "\n".join(self.items) + "\n</svg>\n")
        found = figures.problems(text)
        (OUT / f"{self.name}.svg").write_text(text, encoding="utf-8", newline="\n")
        print(f"{self.name}.svg {self.width} x {self.height}", "; ".join(found) or "ok")


# ------------------------------------------------------------------ the computation
def move(x, y, a, v, w, t):
    if abs(w) < 1e-12:
        return x + v * t * math.cos(a), y + v * t * math.sin(a), a
    return x + v / w * (math.sin(a + w * t) - math.sin(a)), y - v / w * (math.cos(a + w * t) - math.cos(a)), a + w * t


def straight(law, e0, seconds, v=0.5, period=0.05, late=0):
    """(t, e) on a straight path along x; the command of a period works `late` periods later."""
    x, y, a, out, waiting = 0.0, e0, 0.0, [(0.0, e0)], [0.0] * late
    for k in range(round(seconds / period)):
        waiting.append(law(y, a))
        x, y, a = move(x, y, a, v, waiting.pop(0), period)
        out.append(((k + 1) * period, y))
    return out


def ring(law, seconds, radius=2.0, v=0.5, period=0.05):
    x, y, a, out = 0.0, -radius, 0.0, [(0.0, 0.0)]
    for k in range(round(seconds / period)):
        e = radius - math.hypot(x, y)
        th = math.remainder(a - math.atan2(y, x) - math.pi / 2, 2 * math.pi)
        x, y, a = move(x, y, a, v, law(e, th), period)
        out.append(((k + 1) * period, radius - math.hypot(x, y)))
    return out


def pursue(d, v=0.5):
    return lambda y, a: v * 2 * -(y * math.cos(a) + math.sqrt(max(d * d - y * y, 0)) * math.sin(a)) / d ** 2


def corner(d, v=0.5, before=1.7, after=1.9, period=0.05):
    x, y, a, out = -before, 0.0, 0.0, [(-before, 0.0)]
    while y < after:
        if abs(x) <= d and y + math.sqrt(d * d - x * x) >= 0:
            px, py = 0.0, y + math.sqrt(d * d - x * x)
        else:
            px, py = x + math.sqrt(d * d - y * y), 0.0
        side = -(px - x) * math.sin(a) + (py - y) * math.cos(a)
        x, y, a = move(x, y, a, v, v * 2 * side / d ** 2, period)
        out.append((x, y))
    return out


def old_lines(name):
    if OLD is None:
        return []
    return [[tuple(map(float, q.split(","))) for q in p.get("points").split()] for p in ET.parse(OLD / f"{name}.svg").getroot().iter("{http://www.w3.org/2000/svg}polyline")]


def compare(what, drawn, computed, to_old):
    """Largest distance (px) of the old polyline from the computed curve, in the old figure's own pixels."""
    mine = [to_old(*p) for p in computed]
    worst = 0.0
    for px, py in drawn:
        best = 1e9
        for (x1, y1), (x2, y2) in pairwise(mine):
            length = (x2 - x1) ** 2 + (y2 - y1) ** 2
            t = 0 if length == 0 else min(1, max(0, ((px - x1) * (x2 - x1) + (py - y1) * (y2 - y1)) / length))
            best = min(best, math.hypot(px - x1 - t * (x2 - x1), py - y1 - t * (y2 - y1)))
        worst = max(worst, best)
    print(f"   {what}: the roadmap's curve lies within {worst:.2f} px")


# ------------------------------------------------------------------ 1 two errors
s = Svg("pt-errors", 640, 296)
s.text(36, 36, "제어기가 주기마다 보는 두 오차", "text", 14, "start", True)
s.line(30, 212, 610, 212, "green", 3, head="yes")
s.text(610, 236, "경로", "green", 12, "end")
RX, RY = 112, 137
s.line(RX, RY, RX, 212, "amber", 2, "4 3")
s.text(RX + 12, 190, "옆 오차 e = 0.25m", "amber", 13)
s.robot(RX, RY, 15, 1.2)
s.line(RX, RY, RX + 178 * math.cos(math.radians(15)), RY - 178 * math.sin(math.radians(15)), "blue", 2, head="yes")
s.line(RX, RY, RX + 262, RY, "text2", 1.8, "4 4")
s.arc(RX, RY, 92, 0, 15, "violet")
s.text(RX + 102, RY - 9, "방향 오차 θ_e_ = 15°", "violet", 13)
s.text(RX + 182, RY - 50, "로봇이 보는 방향", "blue")
s.text(RX + 270, RY + 4, "경로가 뻗은 방향")
s.text(392, 198, "경로의 왼쪽: e가 +")
s.text(392, 236, "경로의 오른쪽: e가 −")
s.text(36, 274, "왼쪽으로 벗어나도, 왼쪽으로 틀어져도, 왼쪽으로 돌아도 모두 +입니다")
s.write()

# ------------------------------------------------------------------ 2 two vehicles
s = Svg("pt-kinematics", 720, 350)
s.text(185, 34, "차동 구동 (TurtleBot3 Burger)", "text", 14, "middle", True)
s.text(545, 34, "자전거 모델 (자동차)", "text", 14, "middle", True)
s.line(365, 56, 365, 326, "line", 1.5)
S = 520                                                                  # px per metre, and per m/s for the arrows
x0, y0, half, R = 245, 226, 0.08 * S, 0.3 * S
s.rect(x0 - 34, y0 - 34, 68, 68, "box", "text", 9)
s.items.append(f'<path d="M{n(x0 - 8)},{n(y0 - 16)} L{n(x0)},{n(y0 - 28)} L{n(x0 + 8)},{n(y0 - 16)} z" fill="{c("text")}"/>')
s.arc(x0 - R, y0, R, 0, 68, "green", 2, "5 4")
s.text(x0 - R + R * math.cos(math.radians(68)) - 8, y0 - R * math.sin(math.radians(68)) - 2, "지나갈 길", "green", 12, "end")
s.line(x0 - R, y0, x0 + half, y0 - 0.19 * S, "violet", 1.4, "3 4")      # through the tips of both arrows
s.line(x0 - R, y0, x0 - half - 5, y0, "violet", 1.8, "4 4")
s.circle(x0 - R, y0, 4.5, "violet-f")
s.text(x0 - R, y0 + 24, "회전 중심", "violet", 12, "middle")
s.text(x0 - R + 74, y0 + 17, "R = 0.3m", "violet", 12, "middle")
for side, speed, colour in ((-1, 0.11, "amber"), (1, 0.19, "blue")):
    s.wheel(x0 + side * half, y0, 90, colour + "-f", 34, 10)
    s.line(x0 + side * half, y0 - 16, x0 + side * half, y0 - speed * S, colour, 2.6, head="yes")
s.text(x0 - half - 8, y0 - 0.11 * S - 12, "왼쪽 v_L_ = 0.11m/s", "amber", 12, "end")
s.text(x0 + half - 50, y0 - 0.19 * S - 12, "오른쪽 v_R_ = 0.19m/s", "blue")
s.line(x0 - half, y0 + 50, x0 + half, y0 + 50, "text2", 1.6)
s.line(x0 - half, y0 + 45, x0 - half, y0 + 55, "text2", 1.6)
s.line(x0 + half, y0 + 45, x0 + half, y0 + 55, "text2", 1.6)
s.text(x0, y0 + 70, "b = 0.16m", "text2", 12, "middle")
s.text(185, 324, "v = 0.15m/s, ω = 0.5rad/s", "text", 13, "middle")
P, W = 44, 2.7                                                           # px per metre
R = W / math.tan(math.radians(35))
xr, yr = 612, 270
xf, yf, xc = xr, yr - W * P, xr - R * P
s.arc(xc, yr, R * P, 0, 62, "green", 2, "5 4")
s.line(xc, yr, xr, yr, "violet", 1.8, "4 4")
s.line(xc, yr, xf, yf, "violet", 1.8, "4 4")
s.line(xr, yr, xf, yf, "text", 3)
s.circle(xc, yr, 4.5, "violet-f")
s.text(xc, yr + 20, "회전 중심", "violet", 12, "middle")
s.text(xc + 88, yr - 10, "R = 3.86m", "violet", 12, "middle")
s.wheel(xr, yr, 90, "amber-f")
s.line(xf, yf, xf, yf - 66, "text2", 1.8, "4 4")
s.line(xf, yf, xf - 70 * math.sin(math.radians(35)), yf - 70 * math.cos(math.radians(35)), "blue", 2.2, head="yes")
s.wheel(xf, yf, 125, "blue-f")
s.arc(xf, yf, 48, 90, 125, "blue")
s.text(xf - 46, yf - 58, "δ = 35°", "blue", 13, "end")
s.line(xr + 26, yr, xr + 26, yf, "text2", 1.6)
s.line(xr + 21, yr, xr + 31, yr, "text2", 1.6)
s.line(xr + 21, yf, xr + 31, yf, "text2", 1.6)
s.text(xr + 35, (yr + yf) / 2 + 4, "W = 2.7m", "text2")
s.text(545, 324, "tan δ = W ÷ R", "text", 13, "middle")
s.write()


# ------------------------------------------------------------------ 3 PID on the cross-track error
class Plot:
    def __init__(self, s, x0, x1, y0, y1, tmax, lo, hi):
        self.s, self.x0, self.x1, self.y0, self.y1, self.tmax, self.lo, self.hi = s, x0, x1, y0, y1, tmax, lo, hi
        s.rect(x0, y1, x1 - x0, y0 - y1, "plot", rx=0)

    def at(self, t, v):
        return self.x0 + (self.x1 - self.x0) * t / self.tmax, self.y0 - (self.y0 - self.y1) * (v - self.lo) / (self.hi - self.lo)

    def ticks(self, times, values, unit, name):
        for v, label in values:
            x, y = self.at(0, v)
            self.s.line(self.x0, y, self.x1, y, "axis" if v == 0 else "line", 1.4 if v == 0 else 1)
            self.s.text(x - 7, y + 4, label, "tick", 12, "end")
        for t in times:
            x, y = self.at(t, self.lo)
            self.s.line(x, y, x, y + 5, "axis", 1.4)
            self.s.text(x, y + 19, f"{t:g}" + (unit if t == times[-1] else ""), "tick", 12, "middle")
        self.s.line(self.x0, self.y0, self.x1, self.y0, "axis", 1.4)
        self.s.line(self.x0, self.y0, self.x0, self.y1, "axis", 1.4)
        self.s.text(self.x0 - 4, self.y1 - 9, name, "text2", 12)

    def curve(self, points, colour, width=2.4):
        self.s.poly([self.at(*p) for p in points if p[0] <= self.tmax + 1e-9], colour, width)


def key(s, x, y, colour, words):
    s.line(x, y - 4, x + 22, y - 4, colour, 3)
    s.text(x + 29, y, words, colour)


p_only = straight(lambda y, a: -2 * y, 0.5, 20)
both = straight(lambda y, a: -2 * y - 2 * a, 0.5, 20)
out = ring(lambda e, th: -2 * e - 2 * th, 20)
fed = ring(lambda e, th: 0.25 - 2 * e - 2 * th, 20)
s = Svg("pt-pid-cte", 720, 350)
s.text(190, 32, "곧은 경로, 0.5m 옆에서 출발", "text", 14, "middle", True)
left = Plot(s, 58, 338, 262, 66, 20, -0.7, 0.7)
left.ticks([0, 5, 10, 15, 20], [(0.5, "0.5"), (0, "0"), (-0.5, "−0.5")], "초", "옆 오차 e (m)")
left.curve(p_only, "red")
left.curve(both, "green")
key(s, 58, 306, "red", "옆 오차만: ω = −2e")
key(s, 58, 328, "green", "방향 오차도: ω = −2e − 2θ_e_")
s.text(552, 32, "반지름 2m인 원, 경로 위에서 출발", "text", 14, "middle", True)
right = Plot(s, 420, 700, 262, 66, 20, -0.16, 0.04)
right.ticks([0, 5, 10, 15, 20], [(0, "0"), (-0.05, "−0.05"), (-0.1, "−0.1"), (-0.15, "−0.15")], "초", "옆 오차 e (m)")
right.curve(out, "amber")
right.curve(fed, "green")
s.text(690, right.at(0, -0.118)[1] + 18, "바깥으로 0.12m 밀린 채 돕니다", "amber", 12, "end")
key(s, 420, 306, "amber", "ω = −2e − 2θ_e_")
key(s, 420, 328, "green", "앞먹임을 더함: ω = −2e − 2θ_e_ + vκ")
s.write()
drawn = old_lines("pt-pid-cte")
if drawn:
    compare("옆 오차만", drawn[0], p_only, lambda t, e: (60 + 13.5 * t, 155 - 121.4 * e))
    compare("방향 오차도", drawn[1], both, lambda t, e: (60 + 13.5 * t, 155 - 121.4 * e))
    compare("원", drawn[2], out, lambda t, e: (410 + 13 * t, 100 - 666.7 * e))
    compare("원, 앞먹임", drawn[3], fed, lambda t, e: (410 + 13 * t, 100 - 666.7 * e))

# ------------------------------------------------------------------ 4 pure pursuit
s = Svg("pt-pure-pursuit", 720, 292)
S = 150
d, y, R = 1.0, 0.25, 2.0
ahead = math.sqrt(d * d - y * y)
xr, yr = 24 + R * S, 238                                                 # the centre of the circle at the left edge, to scale
xp, yp = xr - y * S, yr - ahead * S
s.line(xp, 268, xp, 26, "green", 3, head="yes")
s.text(xp - 10, 38, "경로", "green", 12, "end")
s.line(xr - 22, yr, xr - R * S + 6, yr, "violet", 1.8, "4 4")
s.circle(xr - R * S, yr, 4.5, "violet-f")
s.text(xr - R * S - 4, yr + 22, "원의 중심", "violet", 12)
s.text(xr - R * S / 2 - 26, yr - 9, "R = 2m", "violet", 13, "middle")
s.line(xr, yr, xr, yp, "text2", 1.8, "4 4")
s.line(xr, yr, xp, yp, "amber", 2)
s.line(xp, yp, xr, yp, "violet", 2.4)
s.text(xp + 12, yp - 11, "y = 0.25m", "violet", 13)
turn = math.asin(ahead / R)
s.poly([(xr - R * S + R * S * math.cos(turn * i / 30), yr - R * S * math.sin(turn * i / 30)) for i in range(31)], "blue", 2.8)
s.circle(xp, yp, 6, "amber-f")
s.text(xp - 13, yp + 5, "앞을 보는 점", "amber", 13, "end")
ty = yr - 0.45 * ahead * S
s.line(xp - 12, ty, xr - 0.45 * y * S - 3, ty, "amber", 1)
s.text(xp - 17, ty + 4, "d = 1m", "amber", 13, "end")
s.robot(xr, yr, 90, 0.9)
s.text(xr + 26, yr + 5, "로봇", "text")
s.text(xr + 9, yp + 40, "앞 방향")
s.text(430, 60, "κ = 2y ÷ d²", "text", 17, bold=True)
s.text(430, 87, "= 2 × 0.25 ÷ 1² = 0.5", "text", 13)
s.text(430, 112, "R = 1 ÷ κ = 2m", "text", 13)
s.text(430, 148, "0.5m/s로 달리면", "text2")
s.text(430, 169, "ω = v × κ = 0.25rad/s", "blue", 13)
s.text(430, 208, "로봇에서 출발해 앞을 보는 점을 지나는", "text2")
s.text(430, 227, "원호(파란 선) 하나를 고릅니다.", "text2")
s.text(430, 246, "한 주기 뒤에는 점을 새로 고릅니다.", "text2")
s.write()

# ------------------------------------------------------------------ 5 the lookahead distance
COLOURS = {0.3: "red", 0.6: "green", 1.5: "blue"}
late = {d: straight(pursue(d), 0.25, 8, late=6) for d in COLOURS}
turns = {d: corner(d) for d in COLOURS}
s = Svg("pt-lookahead", 720, 350)
s.text(190, 32, "0.25m 옆에서 출발, 지연 0.3초", "text", 14, "middle", True)
left = Plot(s, 58, 338, 262, 66, 8, -0.16, 0.29)
left.ticks([0, 2, 4, 6, 8], [(0.25, "0.25"), (0.1, "0.1"), (0, "0"), (-0.1, "−0.1")], "초", "옆 오차 e (m)")
for d, colour in COLOURS.items():
    left.curve(late[d], colour)
    key(s, 58 + 96 * list(COLOURS).index(d), 312, colour, f"d = {d}m")
s.text(545, 32, "90° 모퉁이, 지연 없음", "text", 14, "middle", True)
K = 112                                                                  # px per metre
cx, cy = 632, 268
s.line(cx - 1.75 * K, cy, cx, cy, "edge", 7)
s.line(cx, cy + 3.5, cx, cy - 1.9 * K, "edge", 7)
for d, colour in COLOURS.items():
    s.poly([(cx + x * K, cy - y * K) for x, y in turns[d]], colour, 2.4)
s.circle(cx, cy, 4.5, "text")
s.text(cx + 10, cy + 5, "꼭짓점", "text")
s.text(cx - 1.75 * K, cy + 24, "경로 (굵은 회색)", "text2")
NEAR = {d: min(turns[d], key=lambda p: math.hypot(*p)) for d in COLOURS}
s.text(420, 90, "꼭짓점에서 떨어진 거리", "text2")
for i, (d, colour) in enumerate(COLOURS.items()):
    s.text(420, 114 + 22 * i, f"d = {d}m: {math.hypot(*NEAR[d]):.2f}m", colour, 13)
s.write()
print("   nearest to the corner:", {d: round(math.hypot(*p), 4) for d, p in NEAR.items()})
drawn = old_lines("pt-lookahead")
for i, d in enumerate(COLOURS):
    if drawn:
        compare(f"지연, d = {d}", drawn[i], late[d], lambda t, e: (60 + 33.75 * t, 184 - 400 * e))
        compare(f"모퉁이, d = {d}", drawn[4 + i], turns[d], lambda x, y: (618.5 + 105 * x, 252.2 - 105 * y))

# ------------------------------------------------------------------ 6 Stanley
s = Svg("pt-stanley", 720, 350)
s.text(40, 44, "δ = −θ_e_ − arctan(k·e ÷ v)", "text", 17, bold=True)
s.text(40, 74, "첫째 항: 앞바퀴를 경로와 나란하게 맞춥니다", "violet", 12)
s.text(40, 96, "둘째 항: 벗어난 만큼 경로 쪽으로 더 꺾습니다", "blue", 12)
s.text(452, 74, "k = 1, e = 0.5m일 때 둘째 항", "text2")
s.text(452, 96, "1m/s이면 26.6°, 10m/s이면 2.9°", "text2")
PATH, FX, FY = 300, 214, 205
S = (PATH - FY) / 0.5                                                    # px per metre: the front axle stands 0.5 m beside the path
base = 138
s.line(30, PATH, 690, PATH, "green", 3, head="yes")
s.text(690, PATH + 24, "경로", "green", 12, "end")
bx, by = FX - base * math.cos(math.radians(20)), FY + base * math.sin(math.radians(20))
s.line(bx, by, FX, FY, "text", 3)
s.wheel(bx, by, 20, "amber-f")
s.text(bx - 24, by + 5, "뒷바퀴", "text2", 12, "end")
s.line(FX, FY, FX, PATH, "amber", 2, "4 3")
s.text(FX - 10, PATH - 26, "e = 0.5m", "amber", 13, "end")
s.line(FX, FY, FX + 175 * math.cos(math.radians(20)), FY - 175 * math.sin(math.radians(20)), "text2", 1.8, "4 4")
s.text(FX + 175 * math.cos(math.radians(20)) + 8, FY - 175 * math.sin(math.radians(20)) + 4, "차가 보는 방향")
s.line(FX, FY, FX + 180, FY, "text2", 1.8, "4 4")
s.text(FX + 188, FY + 4, "경로와 나란한 방향")
second = math.degrees(math.atan(0.5))
s.line(FX, FY, FX + 150 * math.cos(math.radians(second)), FY + 150 * math.sin(math.radians(second)), "blue", 2.6, head="yes")
s.text(FX + 150 * math.cos(math.radians(second)) + 8, FY + 150 * math.sin(math.radians(second)) + 4, "앞바퀴가 향하는 쪽", "blue")
s.arc(FX, FY, 112, 0, 20, "violet", 2.4)
s.text(FX + 122, FY - 16, "θ_e_ = 20°", "violet", 13)
s.arc(FX, FY, 92, -second, 0, "blue", 2.4)
s.text(FX + 100, FY + 25, "26.6°", "blue", 13)
s.wheel(FX, FY, -second, "blue-f", 32, 11)
s.text(40, PATH + 34, "차에서 보면 오른쪽으로 20° + 26.6° = 46.6°. 한계가 35°인 차는 35°만 꺾습니다", "text2")
s.write()

# ------------------------------------------------------------------ 7 MPC
CANDIDATES = {"A": ((0, 0, 0), "text2"), "D": ((-0.5, 0, 0.5), "amber"), "C": ((-1, 0, 1), "blue"), "B": ((-1, -1, -1), "red")}


def roll(orders, fine=20):
    x, y, a, pts, ends, cost = 0.0, 0.3, 0.0, [(0.0, 0.3)], [], 0.0
    for w in orders:
        pts += [move(x, y, a, 0.5, w, 0.5 * i / fine)[:2] for i in range(1, fine + 1)]
        x, y, a = move(x, y, a, 0.5, w, 0.5)
        ends.append((x, y))
        cost += 10 * y * y + a * a + 0.1 * w * w
    return pts, ends, cost


s = Svg("pt-mpc", 700, 350)
s.text(36, 34, "1.5초 앞까지 굴려 본 후보 넷", "text", 14, "start", True)
S = 440                                                                  # px per metre
ox, oy = 62, 210
s.line(24, oy, 672, oy, "green", 3, head="yes")
s.text(672, oy + 22, "경로 (e = 0)", "green", 12, "end")
s.line(ox, oy, ox, oy - 0.3 * S, "text2", 1.4, "3 4")
s.text(ox + 8, oy - 0.1 * S, "e = 0.3m", "text2", 12)
for name, (orders, colour) in CANDIDATES.items():
    pts, ends, cost = roll(orders)
    s.poly([(ox + x * S, oy - y * S) for x, y in pts], colour, 3.4 if name == "C" else 2.4)
    for x, y in ends:
        s.circle(ox + x * S, oy - y * S, 4.2, colour if colour == "text2" else colour + "-f")
    x, y = ends[-1]
    s.text(ox + x * S + 13, oy - y * S + (4 if name != "B" else 6), f"{name}: J = {cost + 1e-9:.2f}" if name != "C" else "C: J = 1.45", colour, 13, bold=name == "C")
s.robot(ox, oy - 0.3 * S, 0, 0.95)
s.text(36, 312, "점은 0.5초마다의 자리입니다.", "text2", 12)
s.text(36, 332, "비용이 가장 작은 C에서 첫 명령 ω = −1rad/s만 보내고, 다음 주기에 다시 계산합니다.", "text2", 12)
s.write()
drawn = old_lines("pt-mpc")
for i, name in enumerate("ABCD"):
    if drawn:
        compare(name, drawn[i], roll(CANDIDATES[name][0])[0], lambda x, y: (60 + 300 * x, 200 - 300 * y))
print("   costs", {k: round(roll(v[0])[2], 4) for k, v in CANDIDATES.items()})
