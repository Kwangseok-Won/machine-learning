"""Every number of the lesson classical-pick computed again, and every formula by a second way (standard library only).

    python check/classical-pick.py            prints what was computed; last line OK, or the values that differ (a few seconds)

The values are those of our page. Where the roadmap's lesson at 5dc3c08 says something else, the line says so. The numbers
taken from papers, the tutorial's code and the deck are not computed here: check/classical-pick.md names the place of each.
"""
import colorsys
import math
import re
import sys
import xml.etree.ElementTree as ET
from itertools import combinations
from pathlib import Path

FIGURES = Path(__file__).resolve().parent.parent / "figures" / "classical-pick"
SVG = "{http://www.w3.org/2000/svg}"
G = 9.81
failed: list[str] = []
Vector = tuple[float, ...]


def expect(what: str, value: float, want: float, tolerance: float = 1e-9) -> None:
    good = abs(value - want) <= tolerance
    print(f"{'ok ' if good else 'BAD'} {what}: {value:.6g} (written {want:g})")
    if not good:
        failed.append(what)


def near(what: str, value: Vector, want: Vector, tolerance: float = 1e-9) -> None:
    good = len(value) == len(want) and all(abs(v - w) <= tolerance for v, w in zip(value, want, strict=True))
    print(f"{'ok ' if good else 'BAD'} {what}: {', '.join(f'{v:.5g}' for v in value)} (written {', '.join(f'{w:g}' for w in want)})")
    if not good:
        failed.append(what)


def holds(what: str, truth: bool) -> None:
    print(f"{'ok ' if truth else 'BAD'} {what}")
    if not truth:
        failed.append(what)


def section(name: str) -> None:
    print(f"\n[{name}]")


def figure(name: str) -> ET.Element:
    return ET.parse(FIGURES / f"{name}.svg").getroot()


def labels(name: str) -> str:
    return " | ".join("".join(t.itertext()).strip().replace("−", "-") for t in figure(name).iter(SVG + "text"))  # noqa: RUF001


def shapes(name: str, tag: str, **wanted: str) -> list[ET.Element]:
    return [e for e in figure(name).iter(SVG + tag) if all(e.get(k.replace("_", "-")) == v for k, v in wanted.items())]


def points(e: ET.Element) -> list[Vector]:
    return [(float(x), float(y)) for x, y in re.findall(r"(-?[\d.]+)[ ,]+(-?[\d.]+)", e.get("points"))]


deg, rad = math.degrees, math.radians

# ------------------------------------------------------------------ colour
section("사진에서 큐브 찾기: 색")
BRIGHT, SHADED, TABLE, GLARE = (200, 40, 30), (100, 20, 15), (120, 110, 100), (230, 200, 190)


def share(rgb: tuple[int, int, int]) -> float:
    return rgb[0] / sum(rgb)


for name, rgb, want in (("bright cube", BRIGHT, 0.74), ("cube in the shade", SHADED, 0.74), ("table", TABLE, 0.36), ("glare on the table", GLARE, 0.37), ("question: table in the shade", (60, 55, 50), 0.36)):
    expect(f"share of red, {name}", share(rgb), want, 0.005)
holds("the rule with numbers: only the bright cube", [r >= 150 and g <= 80 and b <= 80 for r, g, b in (BRIGHT, SHADED, TABLE, GLARE)] == [True, False, False, False])
holds("the rule with the share: both cubes", [share(c) >= 0.6 for c in (BRIGHT, SHADED, TABLE, GLARE)] == [True, True, False, False])


def hsv(rgb: tuple[int, int, int]) -> Vector:
    h, s, v = colorsys.rgb_to_hsv(*(c / 255 for c in rgb))
    return 360 * h, s, v




def half_light(channel: int) -> float:
    """Half the light, seen through the brightness curve of a camera picture (sRGB)."""
    c = channel / 255
    light = (c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4) / 2
    return 255 * (12.92 * light if light <= 0.0031308 else 1.055 * light ** (1 / 2.4) - 0.055)


expect("with the brightness curve of a real picture the share at half the light", half_light(BRIGHT[0]) / sum(half_light(c) for c in BRIGHT), 0.76, 0.005)
near("half the brightness changes only the value of HSV", (*(a - b for a, b in zip(hsv(SHADED)[:2], hsv(BRIGHT)[:2], strict=True)), hsv(SHADED)[2] / hsv(BRIGHT)[2]), (0, 0, 0.5))
holds(f"the glare has a red hue as well ({hsv(GLARE)[0]:.0f} deg, the cube {hsv(BRIGHT)[0]:.0f}), but little saturation ({hsv(GLARE)[1]:.2f}, the cube {hsv(BRIGHT)[1]:.2f})", hsv(GLARE)[0] < 20 and hsv(GLARE)[1] < 0.3 < hsv(BRIGHT)[1])
holds("red lies at both ends of the circle of hues", hsv((200, 40, 30))[0] < 10 and hsv((200, 30, 40))[0] > 350)

# ------------------------------------------------------------------ the camera and what it sees of the cube
F, CX, CY, CAMERA, HALF = 500.0, 320.0, 240.0, (0.3, 0.0, 0.55), 0.025


def back_project(u: float, v: float, depth: float) -> Vector:
    return CAMERA[0] + (u - CX) / F * depth, CAMERA[1] - (v - CY) / F * depth, CAMERA[2] - depth


def project(p: Vector) -> Vector:
    depth = CAMERA[2] - p[2]
    return CX + F * (p[0] - CAMERA[0]) / depth, CY - F * (p[1] - CAMERA[1]) / depth


def corners(x: float, y: float, yaw: float, height: float) -> list[Vector]:
    c, s = math.cos(rad(yaw)), math.sin(rad(yaw))
    return [(x + c * a - s * b, y + s * a + c * b, height) for a, b in ((-HALF, -HALF), (HALF, -HALF), (HALF, HALF), (-HALF, HALF))]


def hull(pts: list[Vector]) -> list[Vector]:
    def chain(seq: list[Vector]) -> list[Vector]:
        out: list[Vector] = []
        for p in seq:
            while len(out) > 1 and (out[-1][0] - out[-2][0]) * (p[1] - out[-2][1]) - (out[-1][1] - out[-2][1]) * (p[0] - out[-2][0]) <= 1e-12:
                out.pop()
            out.append(p)
        return out[:-1]
    pts = sorted(pts)
    return chain(pts) + chain(pts[::-1])


def middle(poly: list[Vector]) -> Vector:
    pairs = [(p, q, p[0] * q[1] - q[0] * p[1]) for p, q in zip(poly, poly[1:] + poly[:1], strict=True)]
    area = sum(c for _, _, c in pairs) / 2
    return sum((p[0] + q[0]) * c for p, q, c in pairs) / (6 * area), sum((p[1] + q[1]) * c for p, q, c in pairs) / (6 * area)


def rectangle_angle(poly: list[Vector]) -> float:
    """Tilt of the smallest rectangle around the points, seen from above in the base frame, from -45 to 45 degrees."""
    found = []
    for p, q in zip(poly, poly[1:] + poly[:1], strict=True):
        length = math.dist(p, q)
        ex, ey = (q[0] - p[0]) / length, (q[1] - p[1]) / length
        along, away = [x * ex + y * ey for x, y in poly], [y * ex - x * ey for x, y in poly]
        found.append(((max(along) - min(along)) * (max(away) - min(away)), deg(math.atan2(-ey, ex))))
    return (min(found)[1] + 45) % 90 - 45


def seen(x: float, y: float, yaw: float) -> list[Vector]:
    return hull([project(p) for z in (0.0, 0.05) for p in corners(x, y, yaw, z)])


section("사진에서 큐브 찾기: 옆면")
expect("one pixel at 0.5 m (mm)", 1000 * 0.5 / F, 1)
outline, top = seen(0.20, 0.0, 10), [project(p) for p in corners(0.20, 0.0, 10, 0.05)]
near("middle of the top face alone (pixel)", middle(top), (220, 240), 0.02)
near("middle of everything that is red (the roadmap's lesson takes it for the middle of the top)", middle(outline), (223.2, 239.5), 0.05)
shift = math.dist(middle(outline), (220, 240))
expect("the difference (pixels, and mm at 0.5 m)", shift, 3.2, 0.05)
box = [f([p[i] for p in outline]) for f in (min, max) for i in (0, 1)]
near("bounding box of the cube (the roadmap's lesson has 40 x 40 pixels)", tuple(box), (191, 211, 255, 269), 0.5)
near("its middle", ((box[0] + box[2]) / 2, (box[1] + box[3]) / 2), (223, 240), 0.5)
second = middle(seen(0.20, 0.20, 10))
expect("the second cube, middle of the top at (220, 40): the difference (mm)", math.dist(second, (220, 40)), 8.6, 0.05)
red, face = [], []
c10, s10 = math.cos(rad(10)), math.sin(rad(10))
for v in range(200, 280):
    for u in range(180, 266):
        way = ((u + 0.5 - CX) / F, -(v + 0.5 - CY) / F, -1.0)                      # one ray per pixel; its length counts depth
        start = (CAMERA[0] - 0.20, CAMERA[1], CAMERA[2] - HALF)
        at = [(c10 * p[0] + s10 * p[1], -s10 * p[0] + c10 * p[1], p[2]) for p in (start, way)]
        spans = [sorted(((-HALF - o) / d, (HALF - o) / d)) for o, d in zip(*at, strict=True)]
        near_side, far_side = max(s[0] for s in spans), min(s[1] for s in spans)
        if near_side < far_side:
            red.append((u + 0.5, v + 0.5))
            if near_side < 0.5005:
                face.append((u + 0.5, v + 0.5))
near("the same with one ray per pixel: everything red", tuple(sum(p[i] for p in red) / len(red) for i in (0, 1)), middle(outline), 0.05)
near("the same with one ray per pixel: only the points at the height of the top", tuple(sum(p[i] for p in face) / len(face) for i in (0, 1)), (220, 240), 0.05)
near("question: sum and share of (60, 55, 50)", (60 + 55 + 50, 60 / 165), (165, 0.36), 0.005)

# ------------------------------------------------------------------ yaw and the direction of the fingers
section("요와 손가락 방향")
expect("smallest rectangle around the top face (deg)", rectangle_angle(top), 10, 0.01)
expect("smallest rectangle around everything red (deg)", rectangle_angle(outline), 10, 0.01)
expect("88 deg against 2 deg, repeating after 90", abs((88 - 2 + 45) % 90 - 45), 4)
directions = {yaw: sorted((a for k in range(-4, 5) if -180 <= (a := yaw + 90 * k) < 180), key=lambda a: (a < 0, abs(a))) for yaw in (10, 30)}
near("directions for yaw 10", tuple(directions[10]), (10, 100, -80, -170))
near("directions for yaw 30", tuple(directions[30]), (30, 120, -60, -150))
for yaw, now, want in ((10, 0, 10), (10, 70, 100), (30, -50, -60)):
    expect(f"yaw {yaw}, wrist at {now}: the nearest", min(directions[yaw], key=lambda a: abs(a - now)), want)
near("question: distances from -50", tuple(abs(a + 50) for a in directions[30]), (80, 170, 10, 100))
near("question 3 of the end: distances from 70", tuple(abs(a - 70) for a in directions[10]), (60, 30, 150, 240))
expect("class: the two turns of the wrist, 168.4 and 11.6 (deg)", 168.4 + 11.6, 180)
expect("class: -150.1 deg and 30 deg are one axis (deg)", (-150.1 - 30) % 180 - 180, 0, 0.15)


def spread(length: float, width: float) -> Vector:
    """Largest and smallest spread (variance) of points that fill a rectangle turned by 30 deg, from its covariance matrix."""
    n = 60
    pts = [(c * a - s * b, s * a + c * b) for c, s in ((math.cos(rad(30)), math.sin(rad(30))),) for a in ((i + 0.5) / n * length - length / 2 for i in range(n)) for b in ((i + 0.5) / n * width - width / 2 for i in range(n))]
    xx, yy, xy = (sum(p[i] * p[j] for p in pts) / len(pts) for i, j in ((0, 0), (1, 1), (0, 1)))
    half, root = (xx + yy) / 2, math.hypot((xx - yy) / 2, xy)
    return half + root, half - root


holds("points that fill the class's 8 x 5 cm face have a longest direction, those of a square have none", spread(8, 5)[0] > 2 * spread(8, 5)[1] and abs(spread(5, 5)[0] - spread(5, 5)[1]) < 1e-9)

# ------------------------------------------------------------------ from a pixel to a place
section("픽셀에서 3차원 위치로")
near("steps of the table for (220, 240)", (220 - CX, 240 - CY, -100 / F, -0.2 * 0.5), (-100, 0, -0.2, -0.1))
for (u, v), want in {(220, 240): (0.20, 0, 0.05), (420, 290): (0.4, -0.05, 0.05), (220, 40): (0.20, 0.20, 0.05)}.items():
    p = back_project(u, v, 0.5)
    near(f"pixel ({u}, {v}) at 0.5 m", p, want)
    near("and projecting it gives the pixel back", project(p), (u, v))
T = ((1, 0, 0, 0.3), (0, -1, 0, 0), (0, 0, -1, 0.55), (0, 0, 0, 1))
near("the same with a 4 x 4 matrix", tuple(sum(a * b for a, b in zip(row, (-0.1, 0, 0.5, 1), strict=True)) for row in T), (0.20, 0, 0.05, 1))
near("the second cube with it", tuple(sum(a * b for a, b in zip(row, (-0.1, -0.2, 0.5, 1), strict=True)) for row in T), (0.20, 0.20, 0.05, 1))
expect("height of the camera less the height of the top (m)", 0.55 - 0.05, 0.5)
expect("depth 0.51 in place of 0.5 (m)", -0.2 * 0.51, -0.102)
expect("question 2 of the end: 2 % more depth, X times", (-0.2 * 0.51) / (-0.2 * 0.5), 1.02)
expect("class: focal length from 240 pixels and 50 deg", 120 / math.tan(rad(25)), 257.3, 0.05)
expect("class: X for u = 176.7 at 0.75 m (m)", (176.7 - 159.5) * 0.75 / 257.3, 0.05, 0.0005)

section("높이를 안다고 보면")
expect("the ray comes nearer per metre down (m)", (CX - 220) / F, 0.2)
expect("x where it meets the height 0.05 m", 0.3 - 0.2 * 0.5, 0.20)
near("the ray at t = 0.5", tuple(o + 0.5 * d for o, d in zip(CAMERA, (-0.2, 0, -1), strict=True)), (0.20, 0, 0.05))
u_book = project((0.20, 0, 0.10))[0]
expect("cube on the book: pixel", u_book, 209, 0.5)
taken = back_project(u_book, 240, 0.5)
near("what the pipeline takes it for", taken, (0.189, 0, 0.05), 0.0005)
near("wrong by (cm)", ((0.20 - taken[0]) * 100, (0.10 - taken[2]) * 100), (1.1, 5), 0.05)
near("steps of the table", ((209 - 320) / 500, -0.222 * 0.5, 0.3 - 0.111), (-0.222, -0.111, 0.189))
near("with the measured depth 0.45", (-0.222 * 0.45, 0.55 - 0.45, 0.55 - 0.10), (-0.1, 0.10, 0.45), 0.0002)
expect("middle of the cube on the book (m)", 0.05 + 0.025, 0.075)
holds("along the closing direction that is more than the margin of 1 cm, so a finger comes down on the cube", (0.20 - taken[0]) * c10 > 0.01)

# ------------------------------------------------------------------ where the fingers go
section("쥐는 자리와 경유점")
expect("margin on each side (cm)", (7 - 5) / 2, 1)
expect("question: margin (cm)", (8 - 6) / 2, 1)
expect("question: finger over the edge (cm)", 1.5 - 1, 0.5)
expect("class: margin (cm)", (8 - 5) / 2, 1.5)
expect("height of the raised waypoints (m)", 0.025 + 0.2, 0.225)
turn, reach, n = rad(5), 0.0, 1500
for i in range(n + 1):
    side = -2.5 + 5 * i / n                                                  # a point of the cube's right face, turned by 5 deg
    x, y = 2.5 * math.cos(turn) - side * math.sin(turn), 2.5 * math.sin(turn) + side * math.cos(turn)
    if abs(y) <= 1:                                                         # in front of a finger 2 cm wide
        reach = max(reach, x)
expect("margin left with a yaw 5 deg off and fingers 2 cm wide (cm)", 3.5 - reach, 0.9, 0.005)
expect("the same by the formula", 3.5 - (2.5 / math.cos(turn) + math.tan(turn)), 3.5 - reach, 0.0005)

# ------------------------------------------------------------------ inverse kinematics
section("역기구학과 답 고르기")
LINK, HAND, SHOULDER = 0.2, 0.075, 0.1


def tip(t1: float, t2: float, t3: float) -> Vector:
    a, b, c = rad(t1), rad(t1 + t2), rad(t1 + t2 + t3)
    return LINK * (math.cos(a) + math.cos(b)) + HAND * math.cos(c), SHOULDER + LINK * (math.sin(a) + math.sin(b)) + HAND * math.sin(c)


def solve(ahead: float, up: float, elbow: int = -1) -> Vector:
    t2 = elbow * math.acos((ahead ** 2 + up ** 2 - 2 * LINK ** 2) / (2 * LINK ** 2))
    t1 = math.atan2(up, ahead) - math.atan2(LINK * math.sin(t2), LINK + LINK * math.cos(t2))
    return deg(t1), deg(t2), -90 - deg(t1 + t2)


for name, wrist, want, place in (("pre-grasp", (0.2, 0.2), (90, -90, -90), (0.20, 0.225)), ("grasp", (0.2, 0.0), (60, -120, -30), (0.20, 0.025))):
    near(f"{name}: angles", solve(*wrist), want)
    near("and forward kinematics brings the tip there", tip(*want), place)
near("the other answer, elbow down", solve(0.2, 0.2, 1)[:2], (0, 90))
near("it reaches the same tip", tip(*solve(0.2, 0.2, 1)), (0.20, 0.225))
near("how far the arm reaches, the pre-grasp, the place at 0.40, the question (m)", (2 * LINK, math.hypot(0.2, 0.2), math.hypot(0.4, 0.2), math.hypot(0.3, 0.4)), (0.4, 0.283, 0.447, 0.5), 0.0005)
holds("the place at 0.30 of the waypoints is in reach, also raised", max(math.hypot(0.3, 0.2), 0.3) < 0.4)
near("by hand: cosines of the elbow", ((0.08 - 0.08) / 0.08, (0.04 - 0.08) / 0.08), (0, -0.5))
near("by hand: elbow angles", (-deg(math.acos(0)), -deg(math.acos(-0.5))), (-90, -120))
for t2, phi, at_zero, beta, t1, t3 in ((-90, 45, (0.2, -0.2), -45, 90, -90), (-120, 0, (0.1, -0.173), -60, 60, -30)):
    wrist = (LINK * (1 + math.cos(rad(t2))), LINK * math.sin(rad(t2)))
    near("by hand: wrist with the first angle at 0", wrist, at_zero, 0.0005)
    near("by hand: beta, phi - beta, the third angle", (deg(math.atan2(wrist[1], wrist[0])), phi - beta, -90 - t1 - t2), (beta, t1, t3))
near("by hand: elbow of the grasp above the shoulder", (LINK * math.cos(rad(60)), LINK * math.sin(rad(60))), (0.1, 0.173), 0.0005)
expect("the second cube: shoulder_pan", deg(math.atan2(0.20, 0.20)), 45)
near("the second cube: the other joints", solve(math.sqrt(0.08), 0), (45, -90, -45))
expect("the second cube: wrist_roll", 10 - 45, -35)

# ------------------------------------------------------------------ the way between two waypoints
section("경유점 사이의 길")


def progress(tau: float) -> float:
    return 10 * tau ** 3 - 15 * tau ** 4 + 6 * tau ** 5


def joints(t: float) -> Vector:
    return tuple(a + (b - a) * progress(t / 2) for a, b in ((90, 60), (-90, -120), (-90, -30)))


for t, s, want in ((0, 0, (90, -90, -90)), (0.5, 0.104, (86.9, -93.1, -83.8)), (1, 0.5, (75, -105, -60)), (1.5, 0.896, (63.1, -116.9, -36.2)), (2, 1, (60, -120, -30))):
    expect(f"progress at {t} s", progress(t / 2), s, 0.0006)
    near(f"joints at {t} s", joints(t), want, 0.05)
for t, want in ((0, (0.200, 0.225)), (1, (0.225, 0.118)), (2, (0.200, 0.025))):
    near(f"tip at {t} s", tip(*joints(t)), want, 0.0006)
expect("off the straight way at 1 s (cm)", (tip(*joints(1))[0] - 0.2) * 100, 2.5, 0.05)
low, high = 1.0, 2.0
for _ in range(50):
    half = (low + high) / 2
    low, high = (half, high) if tip(*joints(half))[1] > 0.05 else (low, half)
near("the tip passes the height of the top at (s), there x is (m), off by (cm)", (low, tip(*joints(low))[0], (tip(*joints(low))[0] - 0.2) * 100), (1.42, 0.212, 1.2), 0.05)
expect("more exactly the time (s)", low, 1.42, 0.005)
expect("more exactly x (m)", tip(*joints(low))[0], 0.212, 0.0005)
holds("along the closing direction that is more than the margin of 1 cm", (tip(*joints(low))[0] - 0.2) * c10 > 0.01)
near("by hand: elbow at 1 s", (LINK * math.cos(rad(75)), LINK * math.sin(rad(75))), (0.052, 0.193), 0.0005)
near("by hand: forearm at 1 s", (LINK * math.cos(rad(-30)), LINK * math.sin(rad(-30))), (0.173, -0.1), 0.0005)
expect("part of the way in the first 0.5 s (%, written about 10)", 100 * progress(0.25), 10, 0.5)
expect("question: height at 1 s (m)", 0.225 - 0.2 * progress(0.5), 0.125)
straight = [solve(0.2, 0.225 - 0.2 * i / 100 + HAND - SHOULDER) for i in range(101)]
expect("with inverse kinematics at every point the tip stays on the line (largest distance, m)", max(abs(tip(*q)[0] - 0.2) for q in straight), 0)


def derivative(p: list[float]) -> list[float]:
    return [k * c for k, c in enumerate(p)][1:]


def cost_of_jerk(c: float) -> float:
    """Integral of the squared jerk of s(tau) + c tau^3 (1 - tau)^3: such a change keeps place, speed and acceleration at both ends."""
    p = [0, 0, 0, 10 + c, -15 - 3 * c, 6 + 3 * c, -c]
    j = derivative(derivative(derivative(p)))
    return sum(a * b / (i + k + 1) for i, a in enumerate(j) for k, b in enumerate(j))


speed = derivative([0, 0, 0, 10, -15, 6])
near("speed and acceleration at both ends", tuple(sum(p) if end else p[0] for p in (speed, derivative(speed)) for end in (0, 1)), (0, 0, 0, 0))
holds("every such change of the curve has more jerk", all(cost_of_jerk(c) > cost_of_jerk(0) for c in (-5, -1, -0.1, 0.1, 1, 5)))
holds("class: 16.6 mm is more than its margin", 16.6 > 10 * (8 - 5) / 2)

# ------------------------------------------------------------------ carrying it out, stages, errors
section("실행하며 확인하기와 MoveIt Task Constructor")
near("0.1 kg: weight, force for mu 1 and for mu 0.6 (N)", (0.1 * G, 0.1 * G / 2, 0.1 * G / 1.2), (0.981, 0.49, 0.82), 0.005)
near("directions at pi / 12 and pi / 6, answers at most", (2 * math.pi / (math.pi / 12), 2 * math.pi / (math.pi / 6), 12 * 8), (24, 12, 96))

section("쌓이는 오차")
expect("two pixels at 0.5 m (mm)", 2 * 1000 * 0.5 / F, 2)
expect("sum (mm)", 2 + 3 + 3, 8)
expect("with the 3.2 mm of the side face (mm)", 8 + 3.2, 11.2)
expect("circle with a radius of 50 cm (cm)", 2 * math.pi * 50, 314, 0.5)
expect("2 deg of it (cm)", 314 * 2 / 360, 1.7, 0.05)
expect("the same by the tangent (cm)", 50 * math.tan(rad(2)), 1.7, 0.05)
expect("sum with the tilt (mm)", 8 + 17, 25)
expect("the lesson's question: 1 deg at 0.5 m (cm)", 314 / 360, 0.87, 0.005)
expect("question: circle with a radius of 80 cm (cm)", 2 * math.pi * 80, 503, 0.5)
expect("question: 1 deg of the circle (cm)", 503 / 360, 1.4, 0.005)
expect("question: by the tangent (m)", 0.8 * math.tan(rad(1)), 0.014, 0.00005)
near("question 5 of the end: 0.5 m and 1 m (mm)", (500 * math.tan(rad(1)), 1000 * math.tan(rad(1))), (8.7, 17), 0.5)


def turned(p: Vector, axis: str, angle: float) -> Vector:
    """How far a point moves (m) when the camera is taken to look `angle` degrees further: about y (tilt) or about its own axis."""
    c, s = math.cos(rad(angle)), math.sin(rad(angle))
    x, y, z = (a - b for a, b in zip(p, CAMERA, strict=True))
    q = (c * x + s * z, y, -s * x + c * z) if axis == "tilt" else (c * x - s * y, s * x + c * y, z)
    return tuple(a - b for a, b in zip(q, (x, y, z), strict=True))


places = [(0.3, 0, 0.05), (0.2, 0, 0.05), (0.2, 0.2, 0.05), (0.5, -0.2, 0.05)]
tilt = [turned(p, "tilt", 2) for p in places]
holds("a wrong direction moves different pixels by different amounts (the roadmap's lesson says by the same)", max(math.dist(p, q) for p, q in combinations(tilt, 2)) > 0.005 and math.hypot(*turned(places[0], "roll", 2)) < 1e-12 and math.hypot(*turned(places[2], "roll", 2)) > 0.007)
holds("and twice as far away it moves them twice as far", abs(math.hypot(*turned((0.3, 0, -0.45), "tilt", 2)) / math.hypot(*turned((0.3, 0, 0.05), "tilt", 2)) - 2) < 1e-9)
expect("class: chance to miss a margin of 1.5 standard deviations (%)", 100 * (1 - math.erf(1.5 / math.sqrt(2))), 13.4, 0.05)
expect("class: expected in 20 trials", 20 * 0.134, 2.7, 0.05)

# ------------------------------------------------------------------ how often it works
section("성공률과 실패 나누기")
near("41 of 50, one of 50, 45 of 50 (%)", (100 * 41 / 50, 100 / 50, 100 * 45 / 50), (82, 2, 90))
near("the table of failures (%)", tuple(100 * n / 50 for n in (4, 2, 2, 1, 9)), (8, 4, 4, 2, 18))
expect("failures", 4 + 2 + 2 + 1, 9)
near("question: 30 of 40 and 36 of 40 (%)", (100 * 30 / 40, 100 * 36 / 40), (75, 90))


def interval(k: int, n: int, z: float = 1.959964) -> Vector:
    """95 % range of a rate (Wilson), found by halving: the rates that lie no more than z standard deviations from k / n."""
    def far(p: float) -> bool:
        return abs(k / n - p) > z * math.sqrt(p * (1 - p) / n)
    out = []
    for wrong in (0.0, 1.0):
        right = k / n
        for _ in range(60):
            half = (wrong + right) / 2
            wrong, right = (half, right) if far(half) else (wrong, half)
        out.append(100 * right)
    return tuple(out)


near("95 % range of 41 of 50 (%)", interval(41, 50), (69, 90), 0.5)
near("95 % range of the class's 18 of 20 (%)", interval(18, 20), (70, 97), 0.5)

# ------------------------------------------------------------------ what the figures draw
section("그림")
for name, words in {"detector-box": ("(191, 211)", "(255, 269)", "(223.2, 239.5)", "(220, 240)", "(223, 240)", "3.2픽셀"), "error-budget": ("8mm", "25mm", "17mm", "10mm"), "failure-bars": ("41", "82%", "45", "90%"),
                    "height-assumption": ("209", "-0.222", "-0.111", "0.189", "1.1cm", "5cm"), "ik-arm": ("90°", "-120°", "-30°"), "joint-path": ("(75°, -105°, -60°)", "(0.225, 0.118)", "2.5cm", "1.2cm", "0.125"),
                    "pipeline": ("(0.20, 0, 0.05)", "(220, 240)"), "pixel-ray": ("(0.20, 0, 0.05)",), "waypoints": ("0.225",), "yaw": ("4°", "10°", "100°"), "mtc-stages": ("0.10~0.15m", "0.1~0.3m", "최대 8개", "최대 2개", "5초", "π/12")}.items():
    missing = [w for w in words if w not in labels(name)]
    holds(f"{name}: the labels carry the numbers of the text{': lacks ' + ', '.join(missing) if missing else ''}", not missing)
drawn = [[(x, y) for x, y in points(p)] for p in shapes("detector-box", "polygon")]
frame = next(e for e in shapes("detector-box", "rect") if e.get("fill") == "none")
left, upper, wide, tall = (float(frame.get(k)) for k in ("x", "y", "width", "height"))
scale = wide / (box[2] - box[0])
near("detector-box: the drawn top face, back in pixels", tuple(v for x, y in sorted(((x - left) / scale + box[0], (y - upper) / scale + box[1]) for x, y in max(drawn, key=lambda p: len(p) == 4 and abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p, p[1:] + p[:1], strict=True))))) for v in (x, y)), tuple(v for p in sorted(top) for v in p), 0.1)
line = points(shapes("joint-path", "polyline")[0])
path = [tip(*joints(i / 750)) for i in range(1501)]
worst = max(min(math.hypot(0.20 + (x - 200) / 4000 - p, 0.025 + (310 - y) / 1200 - q) for p, q in path) for x, y in line)
expect("joint-path: the red curve lies on the computed way (largest distance, mm)", 1000 * worst, 0, 0.15)
expect("joint-path: across is drawn wider than up by", 4000 / 1200, 3.3, 0.05)
near("error-budget: bars of 12 per mm", tuple(float(e.get("width")) / 12 for e in shapes("error-budget", "rect", height="24")), (2, 3, 3, 2, 3, 3, 17))
cells = [e.get("fill") for e in shapes("failure-bars", "rect", height="34")]
near("failure-bars: cells, and the green ones", (len(cells), sum("green" in c for c in cells)), (50, 41))
arm = [math.hypot(float(e.get("x2")) - float(e.get("x1")), float(e.get("y2")) - float(e.get("y1"))) / 600 for e in shapes("ik-arm", "line", stroke_width="7")]
near("ik-arm: the four links as drawn (m)", tuple(arm), (0.2, 0.2, 0.2, 0.2), 0.0005)

print("\n" + ("OK" if not failed else "differs: " + "; ".join(failed)))
sys.exit(1 if failed else 0)
