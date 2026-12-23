"""Draw the seven figures of the lesson driving-stack (standard library only). They are drawn here because four of the lesson's
own figures were wrong (check/driving-stack.md, section 5) and because the curves are computed. convert.py leaves them alone;
only with --force does it write the lesson's versions again.

    python check/driving-stack-figures.py [<folder>]     writes figures/driving-stack/*.svg, or into another folder for a look

Everything with a number is drawn to scale. check/driving-stack.py reads the finished figures and compares them with the text.
"""
# ruff: noqa: RUF001
import math
import random
import sys
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KIT))
sys.dont_write_bytecode = True
import figures  # noqa: E402

OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else KIT / "figures" / "driving-stack"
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
            key = f"driving-stack-{self.name}-{colour}-{size}"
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


# ------------------------------------------------------------------ 1 the modules and their clocks
s = Svg("stack-pipeline", 720, 392)
s.text(24, 34, "값이 흐르는 길", "text", 14, bold=True)
s.text(290, 34, "0.3초 동안 저마다 계산하는 때", "text", 14, bold=True)
ROWS = [("라이다 스캔", "1초에 10번", "blue"), ("위치 추정", "1초에 50번", "violet"), ("인지와 예측", "스캔이 올 때", "amber"), ("계획", "1초에 10번", "green"), ("제어", "0.03초에 한 번", "red")]
TOP, STEP, HIGH, LEFT, WIDE = 52, 60, 46, 24, 150
Y = [TOP + STEP * i + HIGH / 2 for i in range(5)]
T0, SECOND = 300, 1300                                                   # px of 0 s, px per second


def at(t: float) -> float:
    return T0 + SECOND * t


PLANS = [0.035, 0.135, 0.235]
s.rect(at(PLANS[0]), Y[3] - 20, SECOND * 0.1, Y[4] - Y[3] + 40, "green-soft", rx=4)
s.text(at(PLANS[0]) + SECOND * 0.05, (Y[3] + Y[4]) / 2 + 4, "궤적 하나로 세 번", "green", 12, "middle")
for i, (name, when, colour) in enumerate(ROWS):
    s.box(LEFT, Y[i] - HIGH / 2, WIDE, HIGH, name, when, colour)
    s.line(at(0) - 8, Y[i], at(0.3) + 14, Y[i], "line", 1.2)
    if i:
        s.line(LEFT + WIDE / 2, Y[i] - HIGH / 2 - (STEP - HIGH), LEFT + WIDE / 2, Y[i] - HIGH / 2 - 1, "text2", 1.8, head=True)
right = LEFT + WIDE
s.poly([(right, Y[0]), (right + 18, Y[0]), (right + 18, Y[2] - 8), (right + 2, Y[2] - 8)], "blue", 1.8, head=True)
s.poly([(right, Y[1]), (right + 38, Y[1]), (right + 38, Y[4]), (right + 2, Y[4])], "violet", 1.8, head=True)
s.line(right + 38, Y[3], right + 2, Y[3], "violet", 1.8, head=True)
s.text(right + 44, Y[2] + 22, "내 위치", "violet")
for k in range(4):
    if k < 3:
        s.line(at(k * 0.1), Y[0], at(k * 0.1), Y[2], "blue", 1.2, "3 4")
        s.rect(at(k * 0.1), Y[2] - 8, SECOND * 0.055, 16, "amber-f", rx=4)
    s.circle(at(k * 0.1), Y[0], 6, "blue-f")
for k in range(16):
    s.line(at(k * 0.02), Y[1] - 9, at(k * 0.02), Y[1] + 9, "violet", 2.4)
for t in PLANS:
    s.line(at(t), Y[3] - 11, at(t), Y[3] + 11, "green", 4)
for k in range(11):
    s.line(at(k * 0.03), Y[4] - 9, at(k * 0.03), Y[4] + 9, "red", 2.4)
for k in range(4):
    s.line(at(k * 0.1), 352, at(k * 0.1), 358, "axis", 1.4)
    s.text(at(k * 0.1), 374, f"{k * 0.1:g}초", "tick", 12, "middle")
s.line(at(0), 352, at(0.3), 352, "axis", 1.4)
s.write()

# ------------------------------------------------------------------ 2 NDT
s = Svg("ndt-matching", 720, 376)
s.text(24, 34, "2m 칸마다 정규 분포 하나", "text", 14, bold=True)
CELL, M = 120, 60                                                        # px of a cell, px per metre
GX, GY, SIGMA, OFF = 30, 66, 0.1, 0.2
for i in range(4):
    s.line(GX + CELL * i, GY, GX + CELL * i, GY + 2 * CELL, "line", 1.2)
for i in range(3):
    s.line(GX, GY + CELL * i, GX + 3 * CELL, GY + CELL * i, "line", 1.2)
along, across = 1.5 * 2 / math.sqrt(12) * M, 1.5 * SIGMA * M             # 1.5 standard deviations of a wall that fills a cell
WALL_Y, WALL_X = GY + CELL / 2, GX + 2.5 * CELL
for i in range(2):
    s.ellipse(GX + CELL * (i + 0.5), WALL_Y, along, across, "amber-soft", "amber")
    s.ellipse(WALL_X, GY + CELL * (i + 0.5), across, along, "amber-soft", "amber")
rng = random.Random(5)
for i in range(2):
    for _ in range(14):
        s.circle(GX + CELL * (i + rng.uniform(0.04, 0.96)), WALL_Y + max(-2.0, min(2.0, rng.gauss(0, 1))) * SIGMA * M, 1.7, "text2")
        s.circle(WALL_X + max(-2.0, min(2.0, rng.gauss(0, 1))) * SIGMA * M, GY + CELL * (i + rng.uniform(0.04, 0.96)), 1.7, "text2")
for i in range(10):
    s.circle(GX + 12 + 24 * i - OFF * M, WALL_Y + OFF * M, 3.4, "blue-f")
for i in range(9):
    s.circle(WALL_X - OFF * M, GY + 14 + 24 * i + OFF * M, 3.4, "blue-f")
s.line(160, 192, 184, 168, "green", 3, head=True)
s.text(152, 210, "옮길 쪽", "green", 12, "middle")
s.line(GX, GY - 7, GX + CELL, GY - 7, "text2", 1.4)
for x in (GX, GX + CELL):
    s.line(x, GY - 11, x, GY - 3, "text2", 1.4)
s.text(GX + CELL / 2, GY - 13, "2m", "text2", 12, "middle")
s.circle(34, 330, 3.4, "blue-f")
s.text(46, 334, "지금 스캔. 벽에서 0.2m 어긋나 있습니다", "blue")
s.circle(34, 352, 1.9, "text2")
s.text(46, 356, "지도의 점과, 그 점들을 바꾼 타원", "amber")
PX, PY, PM, PH = 566, 300, 400, 200                                      # middle and foot of the plot, px per metre, px of the score 1
NEWTON = 0.1 / math.sqrt(2)
s.text(432, 34, "점 하나가 받는 점수 (σ = 0.1m)", "text", 14, bold=True)
s.rect(PX - NEWTON * PM, PY - PH - 14, 2 * NEWTON * PM, PH + 14, "green-soft", rx=3)
s.text(PX, 62, "7cm 안쪽: 한 걸음에", "green", 12, "middle")
s.text(PX, 78, "벽에 더 가까워지는 곳", "green", 12, "middle")
s.line(PX - 0.3 * PM - 8, PY, PX + 0.3 * PM + 12, PY, "axis", 1.4)
s.line(PX - 0.3 * PM - 8, PY, PX - 0.3 * PM - 8, PY - PH - 10, "axis", 1.4)
for v in (0, 0.5, 1):
    s.text(PX - 0.3 * PM - 14, PY - PH * v + 4, f"{v:g}", "tick", 12, "end")
for i in range(-3, 4):
    s.line(PX + 0.1 * i * PM, PY, PX + 0.1 * i * PM, PY + 5, "axis", 1.4)
    s.text(PX + 0.1 * i * PM, PY + 20, f"{0.1 * i:.1f}".replace("-", "−").replace("0.0", "0"), "tick", 12, "middle")
s.text(PX, PY + 42, "벽에서 떨어진 거리 r (m)", "text2", 12, "middle")
s.poly([(PX + r / 100 * PM, PY - PH * math.exp(-(r / 100) ** 2 / (2 * SIGMA ** 2))) for r in range(-30, 31)], "blue", 2.6)
for r, label in ((0, "1.00"), (0.1, "0.61"), (0.2, "0.14"), (0.3, "0.01")):
    y = PY - PH * math.exp(-r * r / (2 * SIGMA ** 2))
    s.circle(PX + r * PM, y, 5, "amber-f")
    s.text(PX + r * PM + (9 if r else 12), y + {0.2: -5, 0.3: -10}.get(r, 4), label, "amber", 13, "start" if r < 0.25 else "end")
s.write()

# ------------------------------------------------------------------ 3 Lanelet2
s = Svg("lanelet2-map", 720, 344)
LANE, XA, XE, XB, UP = 64, 40, 300, 690, 118                             # lane width, start of A, its end, end of B, left border
LOW = UP + LANE
INNER, OUTER = 50, 50 + LANE
CY = LOW + INNER                                                         # centre of the turn (XE, CY)
turn = [math.radians(90 - 3 * i) for i in range(31)]
left_c = [(XE + OUTER * math.cos(a), CY - OUTER * math.sin(a)) for a in turn] + [(XE + OUTER, 326)]
right_c = [(XE + INNER * math.cos(a), CY - INNER * math.sin(a)) for a in turn] + [(XE + INNER, 326)]
s.area([(XE, UP), (XB, UP), (XB, LOW), (XE, LOW)], "blue-soft")
s.area(left_c + right_c[::-1], "amber-soft")
s.area([(XA, UP), (XE, UP), (XE, LOW), (XA, LOW)], "green-soft")
cross = XE + math.sqrt(OUTER ** 2 - INNER ** 2)                          # where the left border of C crosses the right border of B
s.line(XA, UP, XB, UP, "text", 2.4)
s.line(XA, LOW, XE, LOW, "text", 2.4)
s.line(XE, LOW, cross, LOW, "text2", 2, "2 5")
s.line(cross, LOW, XB, LOW, "text", 2.4)
s.poly([p for p in left_c if p[1] <= LOW] + [(cross, LOW)], "text2", 2, "2 5")
s.poly([(cross, LOW)] + [p for p in left_c if p[1] > LOW], "text", 2.4)
s.poly(right_c, "text", 2.4)
for x in (XA, 128, 214, XE):
    s.circle(x, UP, 4.5, "text")
    s.circle(x, LOW, 4.5, "text")
s.circle(cross, LOW, 4.5, "text")
s.line(XA + 14, (UP + LOW) / 2 + 12, XB - 12, (UP + LOW) / 2 + 12, "green", 2.6, "7 5", head=True)
s.text(XB - 46, (UP + LOW) / 2 + 3, "route: A 다음에 B", "green", 12, "end")
s.text(170, UP + 28, "lanelet A", "green", 14, "middle", True)
s.text(500, UP + 28, "lanelet B (직진)", "blue", 14, "middle", True)
s.text(XE + OUTER + 14, 268, "lanelet C (우회전)", "amber", 14, bold=True)
s.text(XA, UP - 12, "왼쪽 경계: linestring 하나", "text2")
s.text(XA, LOW + 22, "오른쪽 경계: linestring 하나", "text2")
s.text(cross + 12, LOW + 20, "점선: 길에는 그려지지 않은 경계", "text2")
s.line(XE - 9, UP + 5, XE - 9, LOW - 5, "red", 6)
s.rect(XE - 18, 30, 18, 40, "box", "red", 4)
s.circle(XE - 9, 41, 5, "red-f")
s.circle(XE - 9, 58, 5, "edge")
s.text(XE + 10, 46, "신호등", "red")
s.text(XE + 10, 64, "빨간불이면 정지선 앞에 섭니다", "text2")
s.rect(XA, 244, 196, 56, "box", "red")
s.text(XA + 98, 268, "regulatory element", "text", 13, "middle", True)
s.text(XA + 98, 288, "신호등과 정지선을 묶은 규칙", "text2", 12, "middle")
s.poly([(XA + 196, 262), (258, 262), (258, 50), (XE - 22, 50)], "red", 1.8, "5 4", head=True)
s.poly([(XA + 196, 282), (XE - 9, 282), (XE - 9, LOW + 2)], "red", 1.8, "5 4", head=True)
s.line(214, LOW + 6, 214, 242, "green", 1.8, "5 4", head=True)
s.text(206, 228, "A가 가리킴", "green", 12, "end")
s.write()

# ------------------------------------------------------------------ 4 prediction
s = Svg("map-prediction", 720, 300)
s.text(24, 34, "이어지는 lanelet마다 길 하나, 점 하나는 0.5초 뒤의 자리", "text", 14, bold=True)
X0, YC, HALF, GAP, POINTS, SPLIT, R = 48, 112, 22, 20, 30, 22, 50        # car, middle of the lane, half a lane, px of 5 m, points, last shared point, px
XT = X0 + GAP * SPLIT
s.area([(24, YC - HALF), (696, YC - HALF), (696, YC + HALF), (24, YC + HALF)], "blue-soft")
arc = [math.radians(3 * i) for i in range(31)]
s.area([(XT + (R + HALF) * math.sin(a), YC + R - (R + HALF) * math.cos(a)) for a in arc] + [(XT + R + HALF, 286), (XT + R - HALF, 286)]
       + [(XT + (R - HALF) * math.sin(a), YC + R - (R - HALF) * math.cos(a)) for a in arc[::-1]], "violet-soft")
s.line(24, YC - HALF, 696, YC - HALF, "edge", 2)
s.poly([(24, YC + HALF), *[(XT + (R - HALF) * math.sin(a), YC + R - (R - HALF) * math.cos(a)) for a in arc], (XT + R - HALF, 286)], "edge", 2)
s.poly([(696, YC + HALF), (XT + R + HALF, YC + HALF), (XT + R + HALF, 286)], "edge", 2)


def on_turn(way: float) -> tuple[float, float]:
    """A point `way` px along the road that turns right behind XT."""
    if way <= XT - X0:
        return X0 + way, YC
    rest = way - (XT - X0)
    if rest <= R * math.pi / 2:
        return XT + R * math.sin(rest / R), YC + R - R * math.cos(rest / R)
    return XT + R, YC + R + rest - R * math.pi / 2


for k in range(1, POINTS + 1):
    x, y = on_turn(GAP * k)
    s.circle(X0 + GAP * k, YC, 3.6, "blue-f")
    if k <= SPLIT:
        s.circle(x, y, 6, "", "violet")
    else:
        s.circle(x, y, 3.6, "violet-f")
s.rect(X0 - 20, YC - 11, 34, 22, "box", "text", 5)
s.text(X0 - 22, YC - HALF - 9, "1초에 10m", "text")
s.text(696, YC - HALF - 9, "곧게 가는 길: 확률 0.5", "blue", 13, "end", True)
s.text(XT + R - HALF - 12, 262, "오른쪽으로 도는 길: 확률 0.5", "violet", 13, "end", True)
s.line(X0 + GAP * 5, YC + 34, X0 + GAP * 6, YC + 34, "text2", 1.6)
for k in (5, 6):
    s.line(X0 + GAP * k, YC + 29, X0 + GAP * k, YC + 39, "text2", 1.6)
s.text(X0 + GAP * 5.5, YC + 54, "0.5초 = 5m", "text2", 12, "middle")
s.text(24, YC + 90, "길마다 점 30개, 15초 뒤 150m 앞까지", "text2")
s.text(X0 + GAP * POINTS, YC + 40, "15초 뒤", "text2", 12, "middle")
s.write()

# ------------------------------------------------------------------ 5 planning and the stop
V, A, J, GOAL = 4.17, 1.0, 1.0, 25.0


def stop_profile(v: float, a: float, j: float, end: float, steps: int = 4000) -> list[tuple[float, float]]:
    """(metres, m/s) of a stop at `end` with the deceleration a that builds up and lets go again with the jerk j."""
    whole = v / a + a / j
    way, out, last = 0.0, [(0.0, v)], v
    for i in range(1, steps + 1):
        t = whole * i / steps
        speed = v - (j * t * t / 2 if t < a / j else a * a / (2 * j) + a * (t - a / j) if t < v / a else v - j * (whole - t) ** 2 / 2)
        way += (last + speed) / 2 * whole / steps
        last = speed
        if i % 40 == 0:
            out.append((way, speed))
    return [(end - way + x, y) for x, y in out]


s = Svg("planning-layers", 720, 412)
for i, (name, gives, colour) in enumerate((("mission planning", "거쳐 갈 차로 (route)", "blue"), ("behavior planning", "경로와 설 자리", "green"), ("motion planning", "궤적: 시각과 속도까지", "violet"))):
    s.box(24 + 234 * i, 22, 204, 56, name, gives, colour)
    if i:
        s.line(24 + 234 * i - 30, 50, 24 + 234 * i - 2, 50, "text2", 1.8, head=True)
s.text(24, 116, "30m 앞의 장애물 앞에 서는 속도", "text", 14, bold=True)
SX, SY, KX, KY = 62, 356, 20, 44                                         # origin, px per metre, px per m/s


def spot(d: float, v: float) -> tuple[float, float]:
    return SX + KX * d, SY - KY * v


for v in (2, 4):
    s.line(SX, spot(0, v)[1], SX + KX * 32, spot(0, v)[1], "line", 1)
    s.text(SX - 8, spot(0, v)[1] + 4, f"{v}", "tick", 12, "end")
s.text(SX - 8, SY + 4, "0", "tick", 12, "end")
s.text(SX - 38, 142, "속도 (m/s)", "text2")
s.line(SX, SY, SX + KX * 32, SY, "axis", 1.4)
s.line(SX, SY, SX, 150, "axis", 1.4)
for d in range(0, 31, 5):
    s.line(SX + KX * d, SY, SX + KX * d, SY + 5, "axis", 1.4)
    s.text(SX + KX * d, SY + 20, f"{d}" + ("m" if d == 30 else ""), "tick", 12, "middle")
s.text(SX + KX * 16, SY + 42, "달린 거리", "text2", 12, "middle")
plain, smooth = GOAL - V * V / (2 * A), GOAL - V / 2 * (V / A + A / J)
s.poly([spot(0, V), spot(smooth, V), *[spot(*p) for p in stop_profile(V, A, J, GOAL)]], "violet", 3)
s.poly([spot(plain, V), *[spot(plain + (GOAL - plain) * i / 60, math.sqrt(max(0.0, V * V - 2 * A * (GOAL - plain) * i / 60))) for i in range(1, 61)]], "amber", 2.2, "6 4")
s.line(*spot(smooth, V), *spot(smooth, 0), "violet", 1.4, "3 4")
s.line(*spot(plain, V), *spot(plain, 0), "amber", 1.4, "3 4")
s.text(spot(smooth, 0)[0] - 8, 330, "14.2m", "violet", 13, "end", True)
s.text(spot(plain, 0)[0] + 8, 330, "16.3m", "amber", 13)
s.text(spot(1, V)[0], spot(1, V)[1] - 10, "4.17m/s (시속 15km)", "violet")
s.text(432, 152, "굵은 선: 저크의 한계까지 지킴", "violet")
s.text(432, 171, "점선: 저크를 빼고 v² ÷ 2a로 계산", "amber")
s.rect(spot(30, 0)[0], SY - 66, 16, 66, "red-f", rx=3)
s.text(spot(30, 0)[0] + 16, SY - 76, "장애물", "red", 12, "end")
s.line(spot(25, 0)[0] + 2, SY - 22, spot(30, 0)[0] - 3, SY - 22, "text2", 1.6)
for x in (spot(25, 0)[0] + 2, spot(30, 0)[0] - 3):
    s.line(x, SY - 27, x, SY - 17, "text2", 1.6)
s.text((spot(25, 0)[0] + spot(30, 0)[0]) / 2, SY - 32, "5m", "text2", 12, "middle")
s.write()

# ------------------------------------------------------------------ 6 the way in the delay
s = Svg("latency-distance", 720, 350)
s.text(24, 34, "지연 동안 가는 거리", "text", 14, bold=True)
LX, LY, LT, LM = 62, 296, 640, 13                                        # origin, px per second, px per metre
for v in (5, 10, 15):
    s.line(LX, LY - LM * v, LX + LT * 0.6, LY - LM * v, "line", 1)
    s.text(LX - 8, LY - LM * v + 4, f"{v}" + ("m" if v == 15 else ""), "tick", 12, "end")
s.text(LX - 8, LY + 4, "0", "tick", 12, "end")
s.line(LX, LY, LX + LT * 0.6 + 8, LY, "axis", 1.4)
s.line(LX, LY, LX, 62, "axis", 1.4)
for i in range(7):
    s.line(LX + LT * i / 10, LY, LX + LT * i / 10, LY + 5, "axis", 1.4)
    s.text(LX + LT * i / 10, LY + 20, f"{i / 10:g}" + ("초" if i == 6 else ""), "tick", 12, "middle")
s.text(LX + LT * 0.3, LY + 42, "지연", "text2", 12, "middle")
for kmh, colour in ((100, "red"), (50, "amber"), (30, "green")):
    s.line(LX, LY, LX + LT * 0.6, LY - LM * kmh / 3.6 * 0.6, colour, 2.6)
    s.text(LX + LT * 0.6 + 6, LY - LM * kmh / 3.6 * 0.6 + 4, f"시속 {kmh}km", colour)
for t, way in ((0.1, "1.4m"), (0.33, "4.6m"), (1 / 1.8, "7.7m")):
    y = LY - LM * 50 / 3.6 * t
    s.line(LX + LT * t, LY, LX + LT * t, 66, "text2", 1.2, "3 4")
    s.circle(LX + LT * t, y, 5, "amber-f")
    s.text(LX + LT * t - 8, y - (20 if t < 0.2 else 8), way, "amber", 13, "end", True)
s.text(536, 96, "세로 점선", "text", 13, bold=True)
for i, (t, what) in enumerate((("0.1초", "Lin 등이 정한 처리 시간"), ("0.33초", "아래 표의 합"), ("1 ÷ 1.8 = 0.56초", "UniAD가 한 번 계산"))):
    s.text(536, 122 + 44 * i, t, "text", 13)
    s.text(536, 139 + 44 * i, what, "text2")
s.text(536, 262, "시속 50km = 13.89m/s", "text2")
s.write()

# ------------------------------------------------------------------ 7 modules and one network
s = Svg("modular-vs-e2e", 720, 392)
s.text(20, 34, "모듈로 나눈 stack", "text", 14, bold=True)
s.text(150, 34, "사람이 정한 것을 주고받습니다", "text2")
for i, name in enumerate(("인지", "예측", "계획", "제어")):
    s.box(20 + 194 * i, 58, 98, 46, name, "", "amber")
for i, what in enumerate(("물체의 목록", "갈 길과 확률", "궤적")):
    s.line(120 + 194 * i, 81, 212 + 194 * i, 81, "text2", 1.8, head=True)
    s.text(165 + 194 * i, 72, what, "text2", 12, "middle")
s.text(20, 128, "모듈마다 따로 만들고 따로 시험합니다. 앞이 버린 정보는 뒤에 오지 않습니다", "text2")
s.line(20, 150, 700, 150, "line", 1.2)
s.text(20, 182, "UniAD", "text", 14, bold=True)
s.text(76, 182, "신경망 하나가 학습한 벡터를 주고받습니다", "text2")
s.rect(236, 200, 402, 132, "", "green", 10, "6 5")
s.box(20, 244, 84, 46, "카메라", "6대의 사진", "blue")
s.box(128, 244, 92, 46, "BEV", "위에서 본 특징", "blue")
s.box(250, 212, 84, 46, "추적", "", "green")
s.box(250, 274, 84, 46, "지도", "", "green")
s.box(358, 244, 80, 46, "움직임", "", "green")
s.box(458, 244, 76, 46, "점유", "", "green")
s.box(554, 244, 72, 46, "계획", "", "green")
s.line(104, 267, 126, 267, "text2", 1.8, head=True)
s.line(220, 262, 248, 240, "text2", 1.8, head=True)
s.line(220, 272, 248, 294, "text2", 1.8, head=True)
s.line(334, 240, 356, 260, "text2", 1.8, head=True)
s.line(334, 294, 356, 274, "text2", 1.8, head=True)
s.line(438, 267, 456, 267, "text2", 1.8, head=True)
s.line(534, 267, 552, 267, "text2", 1.8, head=True)
s.line(626, 267, 664, 267, "text2", 1.8, head=True)
s.text(670, 271, "경로", "text", 13)
s.text(20, 316, "앞의 두 칸은 둘째", "text2")
s.text(20, 333, "단계의 학습에서 고정", "text2")
s.text(437, 352, "초록 상자: 손실 다섯을 더해 함께 학습", "green", 12, "middle")
s.text(437, 372, "계획의 손실이 추적과 지도까지 거슬러 가 고칩니다", "green", 12, "middle")
s.write()
