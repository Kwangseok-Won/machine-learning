"""Every number of the lesson grasping computed again, and every formula by a second way (standard library only).

    python check/grasping.py            prints what was computed; last line OK, or the values that differ (a few seconds)

The values are those of our page. Where the roadmap's lesson at 5dc3c08 says something else, the line says so. The numbers
taken from papers, manuals and the deck are not computed here: check/grasping.md names the place of each.
"""
import math
import random
import re
import sys
import xml.etree.ElementTree as ET
from itertools import combinations
from pathlib import Path

FIGURES = Path(__file__).resolve().parent.parent / "figures" / "grasping"
SVG = "{http://www.w3.org/2000/svg}"
G = 9.81
failed: list[str] = []
Vector = tuple[float, ...]


def expect(what: str, value: float, want: float, tolerance: float = 1e-9) -> None:
    good = abs(value - want) <= tolerance
    print(f"{'ok ' if good else 'BAD'} {what}: {value:.6g} (written {want:g})")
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


def dot(p: Vector, q: Vector) -> float:
    return sum(a * b for a, b in zip(p, q, strict=True))


def minus(p: Vector, q: Vector) -> Vector:
    return tuple(a - b for a, b in zip(p, q, strict=True))


def cross(p: Vector, q: Vector) -> Vector:
    return (p[1] * q[2] - p[2] * q[1], p[2] * q[0] - p[0] * q[2], p[0] * q[1] - p[1] * q[0])


def size(p: Vector) -> float:
    return math.sqrt(dot(p, p))


deg, rad = math.degrees, math.radians

# ------------------------------------------------------------------ a grasp in numbers
section("grasp를 숫자로 적기")
a, b = (0.0, 0.0, -1.0), (math.cos(rad(10)), math.sin(rad(10)), 0.0)
expect("b is at a right angle to a", dot(a, b), 0)
third = cross(a, b)
expect("a, b and a x b make a rotation: determinant", dot(cross(a, b), third), 1)
expect("and all three are at right angles", abs(dot(a, third)) + abs(dot(b, third)), 0)
expect("numbers of a grasp", 3 + 3 + 1, 7)
expect("numbers a planar grasp leaves out", 7 - 4, 3)

# ------------------------------------------------------------------ the pull of a suction cup
section("흡착 컵의 힘")


def pull(diameter: float, pressure: float) -> float:
    return pressure * math.pi * (diameter / 2) ** 2


expect("area of a 30 mm cup (m2)", math.pi * 0.015 ** 2, 7.07e-4, 5e-7)
expect("pull at 60 kPa (N)", pull(0.030, 60e3), 42.4, 0.05)
top, moved, side = (G + 5) * 1.5, (G + 5 / 0.5) * 1.5, 1 / 0.5 * (G + 5) * 2
expect("1 kg on the top face, lifted (N)", top, 22.2, 0.05)
expect("on the top face, moved sideways (N); the roadmap's lesson leaves this case out", moved, 29.7, 0.05)
expect("on a side face (N)", side, 59.2, 0.05)
holds("the 42.4 N cup does for the first two and not for the third", max(top, moved) < pull(0.030, 60e3) < side)
expect("Schmalz's example, 61.33 kg: load cases I, II, III (N)", sum(abs(v - w) for v, w in ((61.33 * top, 1363), (61.33 * moved, 1822), (61.33 * side, 3633))), 0, 3)
expect("class: 0.2 kg at 2 m/s2 with safety factor 2 (N)", 0.2 * (G + 2) * 2, 4.72, 0.005)
expect("class: diameter of the cup for that at 40 kPa (cm)", 200 * math.sqrt(4.724 / 40e3 / math.pi), 1.2, 0.05)
expect("question: area of a 20 mm cup (m2)", math.pi * 0.01 ** 2, 3.14e-4, 5e-7)
expect("question: pull at 50 kPa (N)", pull(0.020, 50e3), 15.7, 0.05)
expect("question: needed for 1 kg (N)", G * 1.5, 14.7, 0.05)

# ------------------------------------------------------------------ the friction cone
section("마찰 원뿔에서 가져올 것")
for mu, want in ((0.2, 11.3), (0.3, 16.7), (0.5, 26.6), (1.0, 45.0)):
    expect(f"half angle for mu {mu} (deg)", deg(math.atan(mu)), want, 0.05)
rng = random.Random(0)
same = True
for _ in range(20000):
    fx, fy, fn = rng.gauss(0, 1), rng.gauss(0, 1), abs(rng.gauss(0, 1))
    tangent = math.hypot(fx, fy)
    same = same and (tangent <= 0.5 * fn) == (math.atan2(tangent, fn) <= math.atan(0.5)) == (math.atan2(10 * tangent, 10 * fn) <= math.atan(0.5))
holds("tangential part <= mu N and angle <= arctan mu say the same, also ten times as hard (20,000 forces)", same)

# ------------------------------------------------------------------ antipodal
section("antipodal grasp")
expect("line across the 5 cm box, 1 cm down and 1 cm up (deg)", deg(math.atan2(2, 5)), 21.8, 0.05)
holds("inside the cone for mu 0.5, outside for 0.3", math.atan(0.3) < math.atan2(2, 5) < math.atan(0.5))
for d, want_angle, want_mu in ((0.5, 9.6, 0.17), (1.0, 19.5, 0.35), (1.5, 30.0, 0.58), (2.0, 41.8, 0.89)):
    expect(f"cylinder of 3 cm, {d} cm off the centre (deg)", deg(math.asin(d / 3)), want_angle, 0.05)
    expect("the least mu", math.tan(math.asin(d / 3)), want_mu, 0.005)
    expect("the same as d / sqrt(r2 - d2)", d / math.sqrt(9 - d * d), math.tan(math.asin(d / 3)), 1e-12)
expect("question: cylinder of 4 cm, 2 cm off (deg)", deg(math.asin(2 / 4)), 30)
expect("question: the least mu", math.tan(rad(30)), 0.58, 0.005)
expect("score at mu 0.1", 1.1 - 0.1, 1)
expect("score at mu 1.0", 1.1 - 1.0, 0.1)
best, worst = (98, 97, 95, 96, 96, 93, 89, 96, 98, 98), (21, 16, 9, 9, 12, 23, 5, 14, 16, 13)
expect("GraspNet-1Billion, table 2, score 1: mean (%)", sum(best) / 10, 96, 0.5)
holds("score 0.1: 5 to 23 %", (min(worst), max(worst)) == (5, 23))


# ------------------------------------------------------------------ force closure and epsilon in the plane
def primitive_wrenches(contacts: list[tuple[Vector, Vector]], mu: float, rho: float) -> list[Vector]:
    """(fx, fy, torque / rho) for a force with normal part 1 along both edges of each cone."""
    out = []
    for (x, y), (nx, ny) in contacts:
        for s in (mu, -mu):
            fx, fy = nx - s * ny, ny + s * nx
            out.append((fx, fy, (x * fy - y * fx) / rho))
    return out


def epsilon(points: list[Vector]) -> float:
    """Distance from the origin to the nearest face of the convex hull, negative when the origin is outside. All planes are tried."""
    found = math.inf
    for i, j, k in combinations(points, 3):
        normal = cross(minus(j, i), minus(k, i))
        length = size(normal)
        if length < 1e-12:
            continue
        offsets = [dot(minus(p, i), normal) / length for p in points]
        distance = dot(i, normal) / length
        if max(offsets) <= 1e-12:
            found = min(found, distance)
        if min(offsets) >= -1e-12:
            found = min(found, -distance)
    return found


def epsilon_by_directions(points: list[Vector]) -> float:
    """The same as the least reach over all directions: directions spread over the sphere, then smaller and smaller steps around the best."""
    def reach(d: Vector) -> float:
        return max(dot(d, p) for p in points)
    n = 20000
    spread = [(math.sqrt(1 - z * z) * math.cos(t), math.sqrt(1 - z * z) * math.sin(t), z) for i in range(n) for z, t in ((1 - (2 * i + 1) / n, i * math.pi * (3 - math.sqrt(5))),)]
    now = min(spread, key=reach)
    step, gen = 0.05, random.Random(1)
    while step > 1e-7:
        trial = tuple(v + step * gen.gauss(0, 1) for v in now)
        trial = tuple(v / size(trial) for v in trial)
        now, step = (trial, step) if reach(trial) < reach(now) else (now, step * 0.998)
    return reach(now)


H = 0.025
CENTRE = [((-H, 0.0), (1.0, 0.0)), ((H, 0.0), (-1.0, 0.0))]
OFFSET = [((-H, -0.01), (1.0, 0.0)), ((H, 0.01), (-1.0, 0.0))]

section("force closure")
agree = tried = 0
gen = random.Random(2)
while tried < 3000:
    p, q = (gen.uniform(-1, 1), gen.uniform(-1, 1)), (gen.uniform(-1, 1), gen.uniform(-1, 1))
    t1, t2, mu = gen.uniform(0, 2 * math.pi), gen.uniform(0, 2 * math.pi), gen.uniform(0.1, 1.5)
    n1, n2 = (math.cos(t1), math.sin(t1)), (math.cos(t2), math.sin(t2))
    line = minus(q, p)
    a1, a2 = (math.acos(max(-1.0, min(1.0, s * dot(line, n) / size(line)))) for s, n in ((1, n1), (-1, n2)))
    limit = math.atan(mu)
    if min(abs(a1 - limit), abs(a2 - limit), abs(math.pi - a1 - limit), abs(math.pi - a2 - limit)) < 0.01:
        continue
    tried += 1
    squeezed, pressed_apart = max(a1, a2) < limit, min(a1, a2) > math.pi - limit
    agree += (epsilon(primitive_wrenches([(p, n1), (q, n2)], mu, 1.0)) > 1e-9) == (squeezed or pressed_apart)
expect("in the plane, line of the contacts inside both cones = force closure (random pairs)", agree, 3000)


def around_zero(forces: tuple[float, float]) -> bool:
    """Does the segment between two forces on one line hold 0 inside?"""
    return min(forces) < 0 < max(forces)


holds("+1 and -1 reach both ways, +1 and +2 do not", around_zero((1, -1)) and not around_zero((1, 2)))


def rank(rows: list[Vector]) -> int:
    rows, found = [list(r) for r in rows], 0
    for column in range(len(rows[0])):
        pivot = max(range(found, len(rows)), key=lambda i: abs(rows[i][column]), default=None)
        if pivot is None or abs(rows[pivot][column]) < 1e-9:
            continue
        rows[found], rows[pivot] = rows[pivot], rows[found]
        for i in range(found + 1, len(rows)):
            factor = rows[i][column] / rows[found][column]
            rows[i] = [v - factor * w for v, w in zip(rows[i], rows[found], strict=True)]
        found += 1
        if found == len(rows):
            break
    return found


def wrenches_in_space(point: Vector, way: float, mu: float, torsion: float = 0.0) -> list[Vector]:
    """Force and torque / H of a contact that presses along x (way +1 or -1): 16 edges of the cone, and with torsion both ways of twisting."""
    out = []
    for i in range(16):
        f = (way, mu * math.cos(math.pi * i / 8), mu * math.sin(math.pi * i / 8))
        out.append(f + tuple(v / H for v in cross(point, f)))
    if torsion:
        f = (way, 0.0, 0.0)
        out += [f + tuple(v / H + s * torsion / H * w for v, w in zip(cross(point, f), f, strict=True)) for s in (1, -1)]
    return out


def balanced(groups: list[tuple[float, list[Vector]]]) -> bool:
    """Force closure shown by hand: the wrenches span all six directions, and weights greater than 0 make their sum 0."""
    rows = [w for _, group in groups for w in group]
    total = [sum(weight * w[k] for weight, group in groups for w in group) for k in range(6)]
    return rank(rows) == 6 and max(abs(v) for v in total) < 1e-9 and all(weight > 0 for weight, _ in groups)


left, right = (-H, 0.0, 0.0), (H, 0.0, 0.0)
hard = wrenches_in_space(left, 1, 0.5) + wrenches_in_space(right, -1, 0.5)
expect("in space: directions that two point contacts reach, of 6", rank(hard), 5)
expect("in space: their largest torque about the line of the contacts", max(abs(w[3]) for w in hard), 0)
holds("with torsional friction at the pads they are force closure", balanced([(1, wrenches_in_space(left, 1, 0.5, 0.002)), (1, wrenches_in_space(right, -1, 0.5, 0.002))]))
three = [(H, 0.01 * math.cos(2 * math.pi * i / 3), 0.01 * math.sin(2 * math.pi * i / 3)) for i in range(3)]
holds("one finger against three also are", balanced([(3, wrenches_in_space(left, 1, 0.5))] + [(1, wrenches_in_space(p, -1, 0.5)) for p in three]))

# ------------------------------------------------------------------ grip force
section("쥐는 힘")


def grip(mass: float, acceleration: float, safety: float, mu: float) -> float:
    return mass * (G + acceleration) * safety / (2 * mu)


for mu, acceleration, safety, want in ((0.5, 0, 1, 4.9), (0.5, 5, 2, 14.8), (0.3, 5, 2, 24.7), (1.0, 5, 2, 7.4)):
    expect(f"0.5 kg, mu {mu}, a {acceleration}, S {safety} (N)", grip(0.5, acceleration, safety, mu), want, 0.05)
expect("from mu 0.5 to 0.3: times", 0.5 / 0.3, 1.7, 0.05)
expect("question: 1 kg, mu 0.4, S 2 (N)", grip(1, 0, 2, 0.4), 24.5, 0.05)
expect("Robotiq, manuals of 2021 and 2024 (N)", 2 * 130 * 0.3 / 2.4, 32.5)
expect("the same in kg", 32.5 / G, 3.3, 0.05)
expect("manual of 2018, on the class's page 38 (N)", 2 * 200 * 0.3 / 2.4, 50)
expect("the same in kg (written 5)", 50 / G, 5, 0.1)

# ------------------------------------------------------------------ away from the centre of mass
section("무게중심에서 벗어나 쥐면")
R = 0.005
needed = 0.5 * G * 0.05
expect("torque of gravity, 0.5 kg at 5 cm (N m)", needed, 0.245, 0.0005)
expect("one pad (N m)", 2 / 3 * 0.5 * 14.8 * R, 0.0247, 0.00005)
expect("two pads (N m)", 4 / 3 * 0.5 * 14.8 * R, 0.049, 0.0005)
expect("part of what is needed (written a fifth)", 4 / 3 * 0.5 * 14.8 * R / needed, 0.2, 0.005)
expect("force for the torque alone (N)", needed / (4 / 3 * 0.5 * R), 73.6, 0.05)
expect("the same while lifting at 5 m/s2 (N)", 0.5 * (G + 5) * 0.05 / (4 / 3 * 0.5 * R), 111, 0.5)
rings = 20000
expect("the sum over 20,000 rings gives 2/3", sum(2 * ((i + 0.5) / rings) ** 2 for i in range(rings)) / rings, 2 / 3, 1e-8)
disc = [(r * math.cos(t), r * math.sin(t), r) for r in ((i + 0.5) / 60 for i in range(60)) for t in ((k + 0.5) * math.pi / 60 for k in range(60))]
whole = sum(w for _, _, w in disc)


def pad(centre: float) -> tuple[float, float]:
    """Friction of an evenly pressed pad that turns about a point `centre` radii away: (force / mu N, torque / mu N R). Upper half by symmetry."""
    force = torque = 0.0
    for x, y, w in disc:
        vx, vy = -y, x - centre
        speed = math.hypot(vx, vy)
        force += w * vy / speed
        torque += w * (x * vy - y * vx) / speed
    return abs(force / whole), abs(torque / whole)


def torque_left(share: float) -> float:
    """Torque / (mu N R) that a pad still has when `share` of its friction already carries a plain force."""
    low, high = 0.0, 50.0
    for _ in range(30):
        middle = (low + high) / 2
        low, high = (middle, high) if pad(middle)[0] < share else (low, middle)
    return pad(low)[1]


expect("a pad that turns about its middle", pad(0.0)[1], 2 / 3, 0.0005)
expect("with S = 2 half of the friction carries the weight: part of the torque that is left", torque_left(0.5) / (2 / 3), 0.81, 0.005)
expect("class b11: 0.2 kg held 3.5 cm off (N m)", 0.2 * G * 0.035, 0.0686, 0.0001)
sides = [[(i + 0.5) / 200 * s - s / 2 for i in range(200)] for s in (0.02, 0.045)]
arm = sum(math.hypot(x, y) for x in sides[0] for y in sides[1]) / 40000
expect("class b11: two pads that touch over 2 x 4.5 cm, 10 N, mu 1 (N m)", 2 * 10 * arm, 0.26, 0.005)
expect("round pads of 5 mm in their place (N m)", 4 / 3 * 10 * 0.005, 0.067, 0.0005)


def fisher(k1: int, n1: int, k2: int, n2: int) -> float:
    """Two-sided exact test: chance of a table at most as likely as this one when both have the same rate."""
    hits = k1 + k2
    p = [math.comb(n1, i) * math.comb(n2, hits - i) / math.comb(n1 + n2, hits) if 0 <= hits - i <= n2 else 0.0 for i in range(min(n1, hits) + 1)]
    return sum(v for v in p if v <= p[k1] * (1 + 1e-9))


holds(f"16 and 11 of 25 slips: such a difference also comes by chance (p = {fisher(16, 25, 11, 25):.2f})", fisher(16, 25, 11, 25) > 0.1)

# ------------------------------------------------------------------ epsilon
section("얼마나 잘 버티나")
table = {}
for name, contacts, mu, want in (("centre", CENTRE, 1.0, 0.58), ("centre", CENTRE, 0.5, 0.33), ("centre", CENTRE, 0.2, 0.14), ("offset", OFFSET, 0.5, 0.07)):
    w = primitive_wrenches(contacts, mu, H)
    table[name, mu] = epsilon(w)
    expect(f"epsilon, {name}, mu {mu}", table[name, mu], want, 0.005)
    expect("the same by directions", epsilon_by_directions(w), table[name, mu], 1e-4)
    if name == "centre":
        expect("the same by the closed form mu / sqrt(mu2 + 2)", mu / math.sqrt(mu * mu + 2), table[name, mu])
holds("offset, mu 0.3: the origin is outside, so epsilon counts as 0", epsilon(primitive_wrenches(OFFSET, 0.3, H)) < 0)
expect("offset over centre at mu 0.5 (written a fifth)", table["offset", 0.5] / table["centre", 0.5], 0.2, 0.01)
holds("another rho gives another epsilon", abs(epsilon(primitive_wrenches(CENTRE, 0.5, 0.05)) - table["centre", 0.5]) > 0.05)
A, B, C, D = primitive_wrenches(CENTRE, 0.5, H)
wrong = sum(abs(v - w) for have, want in ((A, (1, 0.5, -0.5)), (B, (1, -0.5, 0.5)), (C, (-1, -0.5, -0.5)), (D, (-1, 0.5, 0.5))) for v, w in zip(have, want, strict=True))
expect("by hand: A, B, C and D as the text writes them", wrong, 0)
expect("by hand: their sum", sum(abs(sum(v)) for v in zip(A, B, C, D, strict=True)), 0)
normal = cross(minus(B, A), minus(C, A))
expect("by hand: (B - A) x (C - A) = (1, -2, -2)", size(minus(normal, (1, -2, -2))), 0)
expect("by hand: its length", size(normal), 3)
expect("by hand: distance of the face", abs(dot(normal, A)) / 3, 1 / 3)
faces = [abs(dot(cross(minus(j, i), minus(k, i)), i)) / size(cross(minus(j, i), minus(k, i))) for i, j, k in combinations((A, B, C, D), 3)]
expect("by hand: the four faces are equally far", max(faces) - min(faces), 0)


def each_finger_to_one(points: list[Vector]) -> list[Vector]:
    """Each finger presses with 0 to 1 on its own (the first way of Ferrari and Canny)."""
    zero = (0.0, 0.0, 0.0)
    return [tuple(v + w for v, w in zip(p, q, strict=True)) for p in (zero, *points[:2]) for q in (zero, *points[2:])]


other = [epsilon(each_finger_to_one(primitive_wrenches(CENTRE if n == "centre" else OFFSET, mu, H))) for n, mu in table]
holds("the other limit on the forces gives other values", all(v > w + 0.01 for v, w in zip(other, table.values(), strict=True)))

# ------------------------------------------------------------------ what can be counted again in the papers
section("계산으로 고르기와 배워서 고르기")
expect("68 of 69 (%)", 100 * 68 / 69, 99, 0.5)
holds(f"93 % and 95 % of 80 trials: such a difference also comes by chance (p = {fisher(74, 80, 76, 80):.2f})", fisher(74, 80, 76, 80) > 0.1)
expect("GraspNet-1Billion: 190 scenes x 256 places x 2 cameras", 190 * 256 * 2, 97280)
expect("Contact-GraspNet: rotation 3 and width 1", 3 + 1, 4)
c, width, depth = (0.0, 0.0, 0.0), 0.05, 0.10
down, across = (0.0, 0.0, -1.0), (1.0, 0.0, 0.0)
base = tuple(p + width / 2 * v - depth * w for p, v, w in zip(c, across, down, strict=True))
holds("with - d a the base of a gripper that comes from above stands above the contact, with the + of the paper's formula (1) below it", base[2] > 0 > c[2] + depth * down[2])

section("고른 grasp를 실행하기까지")
expect("0.5 m x tan 1 deg (m)", 0.5 * math.tan(rad(1)), 0.0087, 0.00005)
expect("directions at pi / 12", 2 * math.pi / (math.pi / 12), 24)
expect("question: 2 pi (rad)", 2 * math.pi, 6.28, 0.005)
expect("question: 6.28 / 0.1", 6.28 / 0.1, 63, 0.5)

# ------------------------------------------------------------------ what the figures draw
section("그림")
for name, words in {"antipodal": ("21.8°", "26.6°", "16.7°", "30°"), "end-effectors": ("85mm, 20~235N", "42.4N", "관절 16개"), "epsilon-quality": ("0.58", "0.33", "0.14", "0.07"),
                    "grip-force": ("7.4N", "14.8N", "0.245", "0.049"), "dexnet-pipeline": ("0.002", "21.2%", "670만", "1000개")}.items():
    missing = [w for w in words if w not in labels(name)]
    holds(f"{name}: the labels carry the numbers of the text{': lacks ' + ', '.join(missing) if missing else ''}", not missing)


def polygons(name: str) -> list[list[Vector]]:
    return [[tuple(float(v) for v in re.split(r"[ ,]+", pair)) for pair in re.findall(r"-?[\d.]+[ ,]+-?[\d.]+", p.get("points"))] for p in figure(name).iter(SVG + "polygon")]


drawn = []
for tip, one, two in (p[:3] for p in polygons("antipodal")):
    u, v = minus(one, tip), minus(two, tip)
    drawn.append(deg(math.acos(dot(u, v) / size(u) / size(v))) / 2)
expect("antipodal: half angles of the cones as drawn (deg)", max(abs(v - w) for v, w in zip(drawn, (26.6, 26.6, 26.6, 26.6, 16.7, 16.7, 26.6, 26.6), strict=True)), 0, 0.1)
sketch, origin = polygons("epsilon-quality")[0], (170.0, 175.0)
gaps = [abs((q[0] - p[0]) * (origin[1] - p[1]) - (q[1] - p[1]) * (origin[0] - p[0])) / size(minus(q, p)) for p, q in zip(sketch, sketch[1:] + sketch[:1], strict=True)]
circles = [float(e.get("r")) for e in figure("epsilon-quality").iter(SVG + "circle")]
expect("epsilon-quality: the circle reaches the nearest side", min(gaps), max(circles), 0.2)
bars = [float(e.get("width")) for e in figure("epsilon-quality").iter(SVG + "rect") if e.get("height") == "20"]
scale = [bar / value for bar, value in zip(bars, table.values(), strict=True)]
expect("epsilon-quality: the bars have one scale (largest over smallest)", max(scale) / min(scale), 1, 0.02)

print("\n" + ("OK" if not failed else "differs: " + "; ".join(failed)))
sys.exit(1 if failed else 0)
