"""Draw the four figures of the part path-planning (NumPy and SciPy, because the corridor program needs them). The lesson's own
figures show other maps; these use the programs of the page, and every number and path in them is computed.

    python check/path-planning-figures.py [<folder>]     writes figures/path-planning/*.svg, or into another folder for a look

check/path-planning.py reads the finished figures and compares them with the text.
"""
# ruff: noqa: RUF001
import math
import sys
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(KIT), str(KIT / "code" / "path-planning")]
sys.dont_write_bytecode = True
import corridor  # noqa: E402
import figures  # noqa: E402
import hybrid_a_star as hybrid  # noqa: E402

OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else KIT / "figures" / "path-planning"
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
            key = f"path-planning-{self.name}-{colour}-{size}"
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


# ------------------------------------------------------------------ 1 the layers of a costmap: cells of 0.2 m, Nav2's example settings
s = Svg("layers", 720, 560)
COLS, ROWS, W, H = 10, 6, 32, 30
WALL = {(0, r) for r in range(ROWS)} | {(9, r) for r in range(3, ROWS)}       # the map: a wall on the left, a shelf on the right
BOX = {(5, 1)}                                                                 # seen by the lidar only


def inflated(solid: set) -> dict:
    """Nav2's formula with robot radius 0.22 m, scaling 3 and inflation radius 0.7 m."""
    out = {}
    for col in range(COLS):
        for row in range(ROWS):
            d = 0.2 * min(math.dist((col, row), q) for q in solid)
            out[col, row] = 254 if d == 0 else 253 if d <= 0.22 else int(252 * math.exp(-3 * (d - 0.22))) if d <= 0.7 else 0
    return out


def grid(x: float, y: float, title: str, sub: str, values: dict, show) -> None:
    s.text(x, y - 26, title, "text", 14, bold=True)
    s.text(x, y - 8, sub, "text2", 12)
    for (col, row), v in values.items():
        fill = "red-soft" if v == 254 else "amber-soft" if v == 253 else "blue-soft" if v else "plot"
        s.rect(x + col * W + 0.5, y + row * H + 0.5, W - 1, H - 1, fill, "", 2)
        if show(v):
            s.text(x + col * W + W / 2, y + row * H + 19.5, str(v), "red" if v == 254 else "amber" if v == 253 else "text", 12, "middle")


blank = {(col, row): 0 for col in range(COLS) for row in range(ROWS)}
grid(24, 74, "정적 층", "지도에 있던 벽과 책장", blank | dict.fromkeys(WALL, 254), lambda v: v)
grid(376, 74, "장애물 층", "라이다가 방금 본 상자", blank | dict.fromkeys(BOX, 254), lambda v: v)
master = inflated(WALL | BOX)
grid(24, 342, "부풀리기 층", "254의 둘레에 거리만큼 줄어드는 값", {k: (0 if v == 254 else v) for k, v in master.items()}, lambda v: v)
grid(376, 342, "합친 비용 지도", "칸마다 가장 큰 값", master, lambda v: True)
s.text(24, 546, "칸 한 변 0.2m, 로봇 반지름 0.22m, 부풀리기 반지름 0.7m, 감쇠 3", "text2", 12)
s.write()

# ------------------------------------------------------------------ 2 the corner with five costmaps
s = Svg("corridor", 720, 408)
X0, Y0, SCALE = 32, 52, 330 / corridor.SIZE
s.text(24, 32, "같은 모퉁이, 다섯 가지 비용 지도", "text", 14, bold=True)
w = corridor.WIDTH + 1
side = corridor.SIZE * SCALE
s.rect(X0, Y0, side, side, "edge", "", 0)
s.items.append(f'<path d="M{n(X0 + SCALE)},{n(Y0 + SCALE)}H{n(X0 + side - SCALE)}V{n(Y0 + w * SCALE)}H{n(X0 + w * SCALE)}V{n(Y0 + side - SCALE)}H{n(X0 + SCALE)}z" fill="{c("plot")}"/>')
CASES = (("부풀리지 않음", 0.0, 1.0, "red", ""), ("0.55m, 감쇠 10", 0.55, 10.0, "amber", "7 4"),
         ("0.70m, 감쇠 3", 0.70, 3.0, "green", ""), ("1.00m, 감쇠 3", 1.00, 3.0, "blue", ""),
         ("1.00m, 감쇠 10", 1.00, 10.0, "violet", "2 3"))
s.text(404, 32, "부풀리기 반지름과 감쇠", "text2", 12)
s.text(604, 32, "벽까지", "text2", 12, "middle")
s.text(676, 32, "길이", "text2", 12, "middle")
for k, (label, radius, scaling, colour, dash) in enumerate(CASES):
    path = corridor.cheapest(corridor.costmap(radius, scaling))
    s.poly([(X0 + (col + 0.5) * SCALE, Y0 + (row + 0.5) * SCALE) for row, col in path], colour, 2.6, dash)
    length = corridor.CELL * sum(math.dist(a, b) for a, b in zip(path, path[1:], strict=False))
    nearest = min(corridor.distance[cell] for cell in path)
    y = 66 + k * 34
    s.line(404, y - 4, 436, y - 4, colour, 3, dash)
    s.text(446, y, label, "text", 13)
    s.text(604, y, f"{nearest:.2f}m", "text", 13, "middle")
    s.text(676, y, f"{length:.2f}m", "text", 13, "middle")
sx, sy = X0 + (corridor.START[1] + 0.5) * SCALE, Y0 + (corridor.START[0] + 0.5) * SCALE
gx, gy = X0 + (corridor.GOAL[1] + 0.5) * SCALE, Y0 + (corridor.GOAL[0] + 0.5) * SCALE
s.circle(sx, sy, 5, "text")
s.circle(gx, gy, 5, "text")
s.text(sx, sy + 20, "출발", "text", 12, "middle", True)
s.text(gx, gy - 12, "목표", "text", 12, "middle", True)
s.text(404, 240, "벽까지: 길 위의 점에서 가장 가까운", "text2", 12)
s.text(404, 258, "벽까지의 거리", "text2", 12)
s.text(404, 286, "복도의 폭은 2m, 로봇의 반지름은 0.22m", "text2", 12)
s.write()

# ------------------------------------------------------------------ 3 the grid path and the path of a car
s = Svg("hybrid", 720, 420)
M = 34


def at(x: float, y: float, left: float) -> tuple[float, float]:
    return left + x * M, 58 + (hybrid.SIZE - y) * M


def yard(left: float, title: str) -> None:
    s.text(left, 34, title, "text", 14, bold=True)
    s.rect(left, 58, hybrid.SIZE * M, hybrid.SIZE * M, "plot", "edge", 0)
    for x1, y1, x2, y2 in hybrid.WALLS:
        a, b = at(x1, y2, left)
        s.rect(a, b, (x2 - x1) * M, (y2 - y1) * M, "edge", "", 0)


yard(12, "격자의 A*: 모서리에서 꺾임")
best = hybrid.grid_distance()
cell, path = (int(hybrid.START[0] / hybrid.CELL), int(hybrid.START[1] / hybrid.CELL)), []
heading = None
while True:
    path.append(cell)
    if best[cell] == 0:
        break
    options = [(cell[0] + i, cell[1] + j) for i in (-1, 0, 1) for j in (-1, 0, 1) if (i or j)]
    options = [q for q in options if q in best and abs(best[q] + hybrid.CELL * math.dist(q, cell) - best[cell]) < 1e-9]
    straight = [q for q in options if (q[0] - cell[0], q[1] - cell[1]) == heading]     # among equal steps keep the direction
    step = (straight or options)[0]
    heading, cell = (step[0] - cell[0], step[1] - cell[1]), step
s.poly([at((i + 0.5) * hybrid.CELL, (j + 0.5) * hybrid.CELL, 12) for i, j in path], "red", 2.8)
right = 368
yard(right, "Hybrid-A*: 원호와 직선을 이음")
states, length, expanded = hybrid.plan()
curve = []
for a, b in zip(states, states[1:], strict=False):
    turn = (b[2] - a[2] + math.pi) % (2 * math.pi) - math.pi
    x, y, h = a
    for _ in range(8):
        curve.append(at(x, y, right))
        ds = hybrid.ARC / 8
        x, y, h = x + ds * math.cos(h + turn / 16), y + ds * math.sin(h + turn / 16), h + turn / 8
curve.append(at(*states[-1][:2], right))
s.poly(curve, "blue", 2.8)
for x, y, h in states[::4]:
    px, py = at(x, y, right)
    s.line(px, py, px + 15 * math.cos(h), py - 15 * math.sin(h), "amber", 2, head=True)
for left in (12, right):
    for pose, name, dy in ((hybrid.START, "출발", 20), (hybrid.GOAL, "목표", 4)):
        px, py = at(*pose[:2], left)
        s.circle(px, py, 5, "text")
        s.text(px + (12 if name == "목표" else 0), py + dy, name, "text", 12, "start" if name == "목표" else "middle", True)
s.write()

# ------------------------------------------------------------------ 4 the default tree of Lyrical
s = Svg("tree", 720, 470)
s.text(24, 34, "Nav2의 기본 행동 트리 (Lyrical, 줄여 그림)", "text", 14, bold=True)
s.box(230, 56, 260, 50, "RecoveryNode", "실패하면 복구하고 다시, 6번까지", "violet")
s.box(24, 160, 330, 50, "PipelineSequence", "왼쪽부터 부르기를 되풀이", "blue")
s.box(392, 160, 304, 50, "RoundRobin", "부를 때마다 다음 것 하나", "amber")
s.line(300, 108, 200, 156, "text2", 2, head=True)
s.line(420, 108, 530, 156, "text2", 2, head=True)
s.text(232, 128, "평소", "text2", 12, "end")
s.text(496, 128, "실패했을 때", "text2", 12)
s.box(24, 262, 158, 50, "RateController", "1초에 한 번만", "blue")
s.box(196, 262, 158, 50, "RecoveryNode", "1번까지", "violet")
s.line(130, 212, 106, 258, "text2", 2, head=True)
s.line(250, 212, 272, 258, "text2", 2, head=True)
s.box(24, 364, 158, 72, "ComputePathToPose", "계획기 서버에 부탁", "edge")
s.text(100, 456, "실패하면 전역 비용 지도를 지움", "text2", 12, "middle")
s.box(196, 364, 158, 72, "FollowPath", "제어기 서버에 부탁", "edge")
s.text(277, 456, "실패하면 지역 비용 지도를 지움", "text2", 12, "middle")
s.line(103, 314, 103, 360, "text2", 2, head=True)
s.line(275, 314, 275, 360, "text2", 2, head=True)
for k, (title, sub) in enumerate((("① 비용 지도 둘 다 지우기", ""), ("② Spin 1.57rad", "제자리에서 90° 돌기"), ("③ Wait 5초", "사람이 비키기를 기다리기"), ("④ BackUp 0.30m", "0.15m/s로 물러서기"))):
    y = 236 + k * 54
    s.rect(420, y, 276, 44, "box", "edge")
    s.text(434, y + (27 if not sub else 19), title, "text", 13, bold=True)
    if sub:
        s.text(434, y + 36, sub, "text2", 12)
    s.line(404, y + 22, 416, y + 22, "text2", 2)
s.line(404, 212, 404, 420, "text2", 2)
s.write()
