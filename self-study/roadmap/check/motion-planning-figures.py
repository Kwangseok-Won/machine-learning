"""Draw the four figures of the part motion-planning (standard library and NumPy). The lesson's own figures show another arm and
another scene; these use the arm of chapter 13, and everything with a number is computed.

    python check/motion-planning-figures.py [<folder>]     writes figures/motion-planning/*.svg, or into another folder for a look

check/motion-planning.py reads the finished figures and compares them with the text.
"""
# ruff: noqa: RUF001
import math
import sys
from pathlib import Path

import numpy as np

KIT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(KIT), str(KIT / "code" / "motion-planning")]
sys.dont_write_bytecode = True
import figures  # noqa: E402
import rrt_connect  # noqa: E402

OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else KIT / "figures" / "motion-planning"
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
            key = f"motion-planning-{self.name}-{colour}-{size}"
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


# ------------------------------------------------------------------ 1 one round of RRT-Connect, and the two trees of seed 0
s = Svg("rrt-connect", 760, 452)
s.text(24, 32, "한 바퀴에 하는 일", "text", 14, bold=True)
s.text(24, 56, "① 뽑은 자세 쪽으로 한 걸음 (RRT와 같음)", "text2", 12)
tree_a = [(50, 206), (84, 186), (112, 158), (92, 220), (134, 206)]
for i, j in ((0, 1), (1, 2), (0, 3), (3, 4)):
    s.line(*tree_a[i], *tree_a[j], "blue", 2.4)
new = (172, 188)
s.line(*tree_a[4], *new, "blue", 2.4, head=True)
s.line(*new, 286, 134, "axis", 1.4, "4 4")
s.circle(292, 131, 4, "", "text2")
s.text(286, 118, "뽑은 자세", "text2", 12, "middle")
for p in tree_a:
    s.circle(*p, 4, "blue-f")
s.circle(*new, 6, "amber-f", "text")
s.text(new[0] - 2, 174, "새 점", "amber", 12, "end", True)
s.text(50, 234, "시작", "blue", 12, "middle", True)
s.text(24, 276, "② 다른 나무가 그 새 점까지 쉬지 않고 걸음", "text2", 12)
for p, q in (((50, 402), (84, 382)), ((84, 382), (112, 354)), ((50, 402), (92, 416)), ((92, 416), (134, 402)), ((134, 402), (172, 384))):
    s.line(*p, *q, "blue", 2.4)
for p in ((50, 402), (84, 382), (112, 354), (92, 416), (134, 402)):
    s.circle(*p, 4, "blue-f")
tree_b = [(322, 330), (292, 316), (286, 346), (318, 372)]
for i, j in ((0, 1), (0, 2), (0, 3)):
    s.line(*tree_b[i], *tree_b[j], "green", 2.4)
steps = [(286, 346), (257.5, 355.5), (229, 365), (200.5, 374.5), (178, 382)]
for p, q in zip(steps, steps[1:]):
    s.line(*p, *q, "green", 2.4, head=True)
for p in tree_b + steps[1:-1]:
    s.circle(*p, 4, "green-f")
s.circle(172, 384, 6, "amber-f", "text")
s.text(172, 410, "만남", "amber", 12, "middle", True)
s.text(330, 326, "목표", "green", 12, "start", True)
s.text(50, 430, "시작", "blue", 12, "middle", True)

X0, Y0, SIDE = 418, 56, 312


def px(q) -> tuple[float, float]:
    return X0 + (math.degrees(q[0]) + 180) / 360 * SIDE, Y0 + (180 - math.degrees(q[1])) / 360 * SIDE


s.text(X0, 32, "씨앗 0의 두 나무 (걸음 0.2rad)", "text", 14, bold=True)
s.rect(X0, Y0, SIDE, SIDE, "plot", "edge", 0)
cell = SIDE / 120
runs = []
for row in range(120):
    elbow = 180 - 3 * row - 1.5
    blocked = [bool(rrt_connect.hits(np.radians([[-180 + 3 * k + 1.5, elbow]]))) for k in range(120)] + [False]
    start = None
    for k, b in enumerate(blocked):
        if b and start is None:
            start = k
        if not b and start is not None:
            runs.append(f"M{n(X0 + start * cell)},{n(Y0 + row * cell)}h{n((k - start) * cell)}v{n(cell + 0.2)}h{n(-(k - start) * cell)}z")
            start = None
s.items.append(f'<path d="{"".join(runs)}" fill="{c("edge")}"/>')
rng = np.random.default_rng(0)
a, b = ([rrt_connect.START], [None]), ([rrt_connect.GOAL], [None])
samples, trees, path = rrt_connect.rrt_connect(np.random.default_rng(0))
# the program returns the points only: grow the same trees again to draw the branches with their parents
first, second, count = a, b, 0
while True:
    count += 1
    if rrt_connect.grow(*first, rng.uniform(-np.pi, np.pi, 2)) != "trapped":
        meet = first[0][-1]
        while (state := rrt_connect.grow(*second, meet)) == "advanced":
            pass
        if state == "reached":
            break
    first, second = second, first
assert count == samples and sum(map(len, trees)) == len(a[0]) + len(b[0])
for tree, colour in ((a, "blue"), (b, "green")):
    d = "".join(f"M{n(px(tree[0][p])[0])},{n(px(tree[0][p])[1])}L{n(px(q)[0])},{n(px(q)[1])}" for q, p in zip(*tree) if p is not None)
    s.items.append(f'<path d="{d}" stroke="{c(colour)}" stroke-width="1.8" fill="none"/>')
s.poly([px(q) for q in path], "amber", 3.4)
for q, name, colour in ((rrt_connect.START, "가", "blue"), (rrt_connect.GOAL, "나", "green")):
    x, y = px(q)
    s.circle(x, y, 6, f"{colour}-f", "text")
    s.text(x + (12 if name == "나" else -12), y + 5, name, "text", 14, "start" if name == "나" else "end", True)
for deg in (-180, 0, 180):
    s.text(X0 + (deg + 180) / 360 * SIDE, Y0 + SIDE + 17, f"{deg}°".replace("-", "−"), "tick", 12, "middle")
    s.text(X0 - 6, Y0 + (180 - deg) / 360 * SIDE + 4, f"{deg}°".replace("-", "−"), "tick", 12, "end")
s.text(X0 + SIDE / 2, Y0 + SIDE + 34, "어깨각 (세로는 팔꿈치각)", "text2", 12, "middle")
length = float(np.linalg.norm(np.diff(path, axis=0), axis=1).sum())
s.text(X0, Y0 + SIDE + 60, f"표본 {samples}개, 나무의 점 {len(a[0])}개와 {len(b[0])}개, 길 {length:.2f}rad", "text2", 12)
s.write()

# ------------------------------------------------------------------ 2 boxes in boxes
s = Svg("boxes", 720, 330)


def mesh(x: float, y: float, w: float, h: float, colour: str) -> None:
    """A link as a strip of triangles."""
    k = 8
    top, bottom = [(x + w * i / k, y) for i in range(k + 1)], [(x + w * i / k, y + h) for i in range(k + 1)]
    for i in range(k):
        s.poly([bottom[i], top[i], top[i + 1], bottom[i]], colour, 1.2)
        s.poly([bottom[i], bottom[i + 1], top[i + 1]], colour, 1.2)


s.text(24, 32, "멀리 있을 때", "text", 14, bold=True)
s.text(24, 52, "큰 상자끼리 한 번 견주고 끝", "text2", 12)
mesh(40, 96, 128, 30, "blue")
mesh(200, 212, 128, 30, "green")
s.rect(32, 88, 144, 46, "", "blue", 2)
s.rect(192, 204, 144, 46, "", "green", 2)
s.text(104, 80, "링크 1", "blue", 13, "middle", True)
s.text(264, 270, "링크 2", "green", 13, "middle", True)
s.text(180, 304, "1번 견줌, 삼각형은 보지 않음", "text", 13, "middle", True)
s.line(366, 24, 366, 306, "line", 1.4)
s.text(390, 32, "가까이 있을 때", "text", 14, bold=True)
s.text(390, 52, "겹친 상자만 반으로 나눠 다시 견줌", "text2", 12)
s.rect(472, 118, 66, 42, "red-soft", "", 0)
s.rect(490, 152, 66, 42, "red-soft", "", 0)
mesh(406, 124, 128, 30, "blue")
mesh(494, 156, 128, 30, "green")
s.rect(398, 114, 144, 48, "", "blue", 2, "5 4")
s.rect(486, 148, 144, 48, "", "green", 2, "5 4")
s.rect(402, 118, 66, 42, "", "blue", 2)
s.rect(472, 118, 66, 42, "", "blue", 2)
s.rect(490, 152, 66, 42, "", "green", 2)
s.rect(560, 152, 66, 42, "", "green", 2)
s.text(470, 104, "링크 1", "blue", 13, "middle", True)
s.text(558, 216, "링크 2", "green", 13, "middle", True)
s.text(540, 304, "겹친 짝 하나만 더 안으로", "text", 13, "middle", True)
s.write()

# ------------------------------------------------------------------ 3 the pairs of the Panda
LINKS = ["link0", "link1", "link2", "link3", "link4", "link5", "link6", "link7", "hand", "왼 손가락", "오른 손가락"]
# disable_collisions of panda_moveit_config/config/panda.srdf (moveit_resources, branch ros2, e1657c1)
ADJACENT = [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 7), (7, 8), (8, 9), (8, 10)]
DEFAULT = [(9, 10)]
NEVER = [(0, 2), (0, 3), (0, 4), (1, 3), (1, 4), (2, 4), (2, 6), (3, 5), (3, 6), (3, 7), (3, 8), (3, 9), (3, 10), (4, 6), (4, 7), (4, 8), (4, 9), (4, 10), (6, 8), (6, 9), (6, 10), (7, 9), (7, 10)]
s = Svg("pairs", 720, 452)
s.text(24, 32, "Panda의 링크 11개, 짝 55개", "text", 14, bold=True)
CX, CY, W, H = 118, 62, 34, 32
for i, name in enumerate(LINKS):
    s.text(CX - 8, CY + i * H + 21, name, "text2", 12, "end")
    if i < 10:
        s.text(CX + i * W + W / 2, CY + 11 * H + 16, name if i < 8 else ("hand" if i == 8 else "왼손"), "text2", 12 if i != 9 else 12, "middle")
checked = 0
for i in range(11):
    for j in range(i):
        pair = (j, i)
        kind = ("A", "blue-soft", "blue") if pair in ADJACENT else ("N", "green-soft", "green") if pair in NEVER else ("D", "violet-soft", "violet") if pair in DEFAULT else ("", "amber-f", "")
        checked += not kind[0]
        s.rect(CX + j * W + 1.5, CY + i * H + 1.5, W - 3, H - 3, kind[1], "", 4)
        if kind[0]:
            s.text(CX + j * W + W / 2, CY + i * H + 21, kind[0], kind[2], 13, "middle", True)
LX = 524
for k, (letter, soft, tone, title, sub) in enumerate((
        ("A", "blue-soft", "blue", f"Adjacent {len(ADJACENT)}짝", "관절로 이어진 이웃"),
        ("N", "green-soft", "green", f"Never {len(NEVER)}짝", "무작위 자세에서 안 닿음"),
        ("D", "violet-soft", "violet", f"Default {len(DEFAULT)}짝", "기본 자세에서 닿아 있음"),
        ("", "amber-f", "", f"검사할 짝 {checked}개", "나머지 모두"))):
    y = 84 + k * 56
    s.rect(LX, y, 31, 29, soft, "", 4)
    if letter:
        s.text(LX + 15.5, y + 19.5, letter, tone, 13, "middle", True)
    s.text(LX + 42, y + 11, title, "text", 13, bold=True)
    s.text(LX + 42, y + 28, sub, "text2", 12)
s.text(LX, 330, "글자가 적힌 34짝은", "text2", 12)
s.text(LX, 348, "검사에서 뺍니다", "text2", 12)
s.write()

# ------------------------------------------------------------------ 4 a request through the pipeline
s = Svg("pipeline", 720, 520)
s.text(24, 34, "계획 요청 하나가 지나는 길", "text", 14, bold=True)
s.rect(24, 52, 440, 372, "", "axis", 10, "5 5")
s.text(40, 74, "move_group 노드", "text2", 13, bold=True)
stages = [(88, 88, "request adapter", "작업 공간을 채우고, 시작 자세가", "한계를 넘었거나 부딪혔는지 봄", "blue"),
          (200, 88, "계획기", "OMPL의 RRTConnect가 길을 찾고", "남은 시간에 짧고 매끄럽게 다듬음", "green"),
          (312, 96, "response adapter", "TOTG로 시각을 매기고, 나온 궤적의", "점이 부딪히지 않는지 모두 다시 검사", "amber")]
for y, h, title, one, two, colour in stages:
    s.rect(48, y, 250, h, "box", colour)
    s.text(173, y + 26, title, "text", 14, "middle", True)
    s.text(173, y + 48, one, "text2", 12, "middle")
    s.text(173, y + 66, two, "text2", 12, "middle")
s.line(173, 176, 173, 196, "text2", 2, head=True)
s.line(173, 288, 173, 308, "text2", 2, head=True)
s.rect(346, 88, 104, 320, "box", "violet")
s.text(398, 116, "planning", "text", 13, "middle", True)
s.text(398, 134, "scene", "text", 13, "middle", True)
for k, words in enumerate(("로봇의 자세", "놓아둔 물체", "손에 든 물체", "octomap", "검사할 짝")):
    s.text(398, 172 + 24 * k, words, "text2", 12, "middle")
s.text(398, 330, "FCL로", "text2", 12, "middle")
s.text(398, 348, "충돌 검사", "text2", 12, "middle")
for y in (132, 244, 360):
    s.line(302, y, 342, y, "violet", 2, head=True)
s.rect(500, 88, 196, 72, "box", "edge")
s.text(598, 118, "RViz나 내 노드", "text", 13, "middle", True)
s.text(598, 140, "목표 자세, 5초, 1번", "text2", 12, "middle")
s.poly([(496, 108), (480, 108), (480, 46), (276, 46), (276, 84)], "text2", 2, head=True)
s.text(440, 40, "요청", "text2", 12, "middle")
s.rect(500, 212, 196, 90, "box", "edge")
s.text(598, 240, "장면을 알려 주는 것", "text", 13, "middle", True)
s.text(598, 262, "/joint_states, tf2", "text2", 12, "middle")
s.text(598, 282, "/planning_scene, 깊이 카메라", "text2", 12, "middle")
s.line(496, 257, 454, 257, "text2", 2, head=True)
s.rect(48, 446, 402, 54, "box", "edge")
s.text(249, 469, "joint_trajectory_controller (로봇 쪽)", "text", 13, "middle", True)
s.text(249, 489, "FollowJointTrajectory 액션으로 받음", "text2", 12, "middle")
s.line(173, 408, 173, 442, "text2", 2, head=True)
s.text(186, 438, "시각, 속도, 가속도가 붙은 궤적", "text2", 12)
s.write()
