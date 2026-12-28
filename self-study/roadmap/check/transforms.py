"""Every number of the lesson transforms computed again, and what can be computed in a second way (standard library only).

    python check/transforms.py            prints what was computed; last line OK, or the values that differ

The values are those of our page. The two programs of the page (code/transforms/) use NumPy; their printed text is
compared here with plain Python. Angles are in degrees, quaternions [w, x, y, z].
"""
import cmath
import math
import random
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
FIGURES, CODE = HERE / "figures" / "transforms", HERE / "code" / "transforms"
failed: list[str] = []


def holds(what: str, truth: bool) -> None:
    print(f"{'ok ' if truth else 'BAD'} {what}")
    if not truth:
        failed.append(what)


def flat(a):
    return [a] if isinstance(a, (int, float)) else [v for part in a for v in flat(part)]


def near(what: str, value, want, tolerance: float = 1e-9) -> None:
    a, b = flat(value), flat(want)
    good = len(a) == len(b) and all(abs(x - y) <= tolerance for x, y in zip(a, b, strict=True))
    print(f"{'ok ' if good else 'BAD'} {what}: {[round(v, 4) + 0.0 for v in a]}")
    if not good:
        failed.append(what)


def dot(a, b):
    return sum(x * y for x, y in zip(a, b, strict=True))


def cross(a, b):
    return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]


def times(A, x):
    return [dot(row, x) for row in A]


def T(A):
    return [list(row) for row in zip(*A, strict=True)]


def product(*matrices):
    out = matrices[0]
    for B in matrices[1:]:
        out = [[dot(row, column) for column in T(B)] for row in out]
    return out


def cs(a):
    return math.cos(math.radians(a)), math.sin(math.radians(a))


def R(a):
    c, s = cs(a)
    return [[c, -s], [s, c]]


def Rx(a):
    c, s = cs(a)
    return [[1, 0, 0], [0, c, -s], [0, s, c]]


def Ry(a):
    c, s = cs(a)
    return [[c, 0, s], [0, 1, 0], [-s, 0, c]]


def Rz(a):
    c, s = cs(a)
    return [[c, -s, 0], [s, c, 0], [0, 0, 1]]


def rpy(roll, pitch, yaw):
    return product(Rz(yaw), Ry(pitch), Rx(roll))


def pose(x, y, yaw):
    c, s = cs(yaw)
    return [[c, -s, x], [s, c, y], [0, 0, 1]]


def back(M):
    turned = T([row[:2] for row in M[:2]])
    shift = times(turned, [M[0][2], M[1][2]])
    return [[*turned[0], -shift[0]], [*turned[1], -shift[1]], [0, 0, 1]]


def axis_angle(axis, angle):
    """Rotation matrix by Rodrigues' formula."""
    k = [v / math.hypot(*axis) for v in axis]
    c, s = cs(angle)
    K = [[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]]
    KK = product(K, K)
    return [[(i == j) + s * K[i][j] + (1 - c) * KK[i][j] for j in range(3)] for i in range(3)]


def quat(axis, angle):
    c, s = cs(angle / 2)
    return [c, *(s * v / math.hypot(*axis) for v in axis)]


def qmul(a, b):
    v, w = a[1:], b[1:]
    return [a[0] * b[0] - dot(v, w), *(a[0] * y + b[0] * x + z for x, y, z in zip(v, w, cross(v, w), strict=True))]


def qturn(q, v):
    return qmul(qmul(q, [0, *v]), [q[0], -q[1], -q[2], -q[3]])[1:]


def slerp(a, b, t):
    omega = math.acos(dot(a, b))
    return [(math.sin((1 - t) * omega) * x + math.sin(t * omega) * y) / math.sin(omega) for x, y in zip(a, b, strict=True)]


I3 = [[1, 0, 0], [0, 1, 0], [0, 0, 1]]
r3 = math.sqrt(3) / 2

print("[rotation]")
near("the point at 30 degrees", cs(30), (0.866, 0.5), 5e-4)
near("the table of the figure", [cs(a) for a in (0, 30, 60, 90, 120, 180, 270)], [(1, 0), (r3, 0.5), (0.5, r3), (0, 1), (-0.5, r3), (-1, 0), (0, -1)])
near("R(90)", R(90), [[0, -1], [1, 0]])
turned = cmath.exp(1j * math.radians(37)) * complex(2, 1)
near("R(37) (2, 1) by complex numbers", times(R(37), (2, 1)), (turned.real, turned.imag))
near("R(-37) is the transpose", R(-37), T(R(37)))
near("radians of 360, 90 and 30 degrees", [math.radians(a) for a in (360, 90, 30)], [6.283, 1.5708, 0.5236], 5e-4)

print("\n[frames]")
near("R(90) (2, 1)", times(R(90), (2, 1)), (-1, 2))
near("a turn of 90 degrees on the left moves the robot at (3, 1) to (-1, 3)", [row[2] for row in product(pose(0, 0, 90), pose(3, 1, 90))][:2], (-1, 3))
near("the same turn on the right leaves it at (3, 1)", [row[2] for row in product(pose(3, 1, 90), pose(0, 0, 90))][:2], (3, 1))
near("then the origin (3, 1)", times(pose(3, 1, 90), (2, 1, 1)), (2, 3, 1))
near("walking along the axes of b: 2 up, 1 left", (3 + 2 * 0 + 1 * -1, 1 + 2 * 1 + 1 * 0), (2, 3))
near("the wrong order", times(R(90), (2 + 3, 1 + 1)), (-2, 5))
near("a direction (0 at the end) is only turned", times(pose(3, 1, 90), (2, 1, 0)), (-1, 2, 0))

print("\n[side]")
near("T M", [row[2] for row in product(pose(3, 1, 90), pose(2, 0, 0))][:2], (3, 3))
near("M T", [row[2] for row in product(pose(2, 0, 0), pose(3, 1, 90))][:2], (5, 1))
near("question: y by 1 on the right", [row[2] for row in product(pose(3, 1, 90), pose(0, 1, 0))][:2], (2, 1))

print("\n[inverse]")
near("the way back undoes the way", product(back(pose(3, 1, 90)), pose(3, 1, 90)), I3)
near("its shift", [row[2] for row in back(pose(3, 1, 90))][:2], (-1, 3))
near("(2, 3) goes back to (2, 1)", times(back(pose(3, 1, 90)), (2, 3, 1))[:2], (2, 1))
wrong = [v - p for v, p in zip(times(R(-90), (2, 3)), (3, 1), strict=True)]
near("with -p in place of the shift", wrong, (0, -3))
near("the cup from the robot", times(back(pose(1.5, 0, 90)), (2, 1, 1))[:2], (1, -0.5))
near("the same by the page's formula for the cup", (0.5 * cs(90)[0] + cs(90)[1], -0.5 * cs(90)[1] + cs(90)[0]), (1, -0.5))

print("\n[axes]")
near("Rx, Ry, Rz by Rodrigues", [Rx(33), Ry(33), Rz(33)], [axis_angle(a, 33) for a in ((1, 0, 0), (0, 1, 0), (0, 0, 1))])
near("labels of axes-3d", [times(Rx(90), (0, 1, 0)), times(Rx(90), (0, 0, 1)), times(Ry(90), (0, 0, 1)), times(Ry(90), (1, 0, 0)), times(Rz(90), (1, 0, 0)), times(Rz(90), (0, 1, 0))],
     [(0, 0, 1), (0, -1, 0), (1, 0, 0), (0, 0, -1), (0, 1, 0), (-1, 0, 0)])
holds("a positive turn about y lowers the front", times(Ry(20), (1, 0, 0))[2] < 0)
LINK = [[0, 0, 1], [-1, 0, 0], [0, -1, 0]]
near("optical to camera_link", times(LINK, (0.1, 0.2, 1.0)), (1.0, -0.1, -0.2))
near("its columns are right-handed", cross(T(LINK)[0], T(LINK)[1]), T(LINK)[2])
near("rpy (-90, 0, -90) gives the same matrix", rpy(-90, 0, -90), LINK)
tilt = product(Ry(30), LINK)
near("the class's camera looks down by 30 degrees", T(tilt)[2], (r3, 0, -0.5))

print("\n[rpy]")
near("roll 30 = yaw -30 = (roll 50, yaw 20) at pitch 90", [rpy(0, 90, -30), rpy(50, 90, 20)], [rpy(30, 90, 0)] * 2)
near("the roll axis after pitch 90", times(Ry(90), (1, 0, 0)), (0, 0, -1))
near("only roll less yaw counts, 20 random pairs", *zip(*[(rpy(a, 90, b), rpy(a - b, 90, 0)) for a, b in [(random.uniform(-180, 180), random.uniform(-180, 180)) for _ in range(20)]], strict=True))
holds("not so at pitch 89", max(abs(p - q) for p, q in zip(flat(rpy(30, 89, 0)), flat(rpy(0, 89, -30)), strict=True)) > 1e-3)


def angles(M):
    return [math.degrees(v) for v in (math.atan2(M[2][1], M[2][2]), -math.asin(M[2][0]), math.atan2(M[1][0], M[0][0]))]


jumps = {pitch: max(max(abs(p - q) for p, q in zip(angles(product(turn(0.5), rpy(10, pitch, 0))), (10, pitch, 0), strict=True)) for turn in (Rx, Ry, Rz)) for pitch in (0, 89)}
holds(f"half a degree of turning changes the angles by at most {jumps[0]:.1f} at pitch 0 and up to {jumps[89]:.0f} at pitch 89", jumps[0] < 1 and jumps[89] > 20)
near("(0, 89.5, 0) turned by 1 degree about the world's x reads (63.4, 88.9, 63.4)", angles(product(Rx(1), rpy(0, 89.5, 0))), (63.4, 88.9, 63.4), 0.06)
near("pitch +90 points the front down, pitch -90 up", [[round(v, 9) + 0.0 for v in times(Ry(a), (1, 0, 0))] for a in (90, -90)], [(0, 0, -1), (0, 0, 1)])
near("at pitch -90 only roll plus yaw counts", rpy(30, -90, 20), rpy(50, -90, 0))
near("question 2: (10, 90, 0) and (0, 90, -10)", rpy(10, 90, 0), rpy(0, 90, -10))

print("\n[axis]")
both = product(Rz(90), Rx(90))
near("Rz(90) Rx(90)", both, [[0, 0, 1], [1, 0, 0], [0, 1, 0]])
near("(1, 1, 1) stays", times(both, (1, 1, 1)), (1, 1, 1))
near("three times is nothing", product(both, both, both), I3)
near("the same by Rodrigues", axis_angle((1, 1, 1), 120), both)
near("angle from the trace", math.degrees(math.acos((sum(both[i][i] for i in range(3)) - 1) / 2)), 120, 1e-6)
near("unit axis, angle, rotation vector", [1 / math.sqrt(3), math.radians(120), math.radians(120) / math.sqrt(3)], [0.577, 2.094, 1.209], 5e-4)
for _ in range(50):         # Euler's theorem by numbers: every product of turns leaves the axis read from it where it is
    M = rpy(*(random.uniform(-180, 180) for _ in range(3)))
    v = [M[2][1] - M[1][2], M[0][2] - M[2][0], M[1][0] - M[0][1]]
    if max(abs(p - q) for p, q in zip(times(M, v), v, strict=True)) > 1e-9:
        failed.append("a turn without an axis")
print("ok  50 random turns each have an axis that stays")

print("\n[quaternion]")
qz, qx = quat((0, 0, 1), 90), quat((1, 0, 0), 90)
near("x first, then z", qmul(qz, qx), (0.5, 0.5, 0.5, 0.5))
near("120 about (1, 1, 1)", quat((1, 1, 1), 120), (0.5, 0.5, 0.5, 0.5))
near("z first, then x", qmul(qx, qz), (0.5, 0.5, -0.5, 0.5))
near("turning (1, 0, 0) by qz", qturn(qz, (1, 0, 0)), (0, 1, 0))
near("a quaternion turns as its matrix does", qturn(quat((1, 2, 3), 77), (0.3, -1, 2)), times(axis_angle((1, 2, 3), 77), (0.3, -1, 2)))
near("x cross y is z, y cross x is -z", [cross((1, 0, 0), (0, 1, 0)), cross((0, 1, 0), (1, 0, 0))], [(0, 0, 1), (0, 0, -1)])
near("90 and 450 degrees", quat((0, 0, 1), 450), [-v for v in qz])
holds("0.7 twice: 0.98, out of tf2's 0.01; 0.7071 and 0.707 are in it", abs(2 * 0.7**2 - 0.98) < 1e-12 and abs(2 * 0.7**2 - 1) >= 0.01 > max(abs(2 * v**2 - 1) for v in (0.7071, 0.707)))
near("ROS's (0, 0, 0.7071, 0.7071) read as w first: 180 degrees about (0, 1, 1)", quat((0, 1, 1), 180), (0, 0, 0.7071, 0.7071), 5e-5)

print("\n[slerp]")
column = [0.5, 0.5, 0]
near("mean of the first columns: length", math.hypot(*column), 0.707, 5e-4)
mixed = [(1 - t, t) for t in (0, 0.25, 0.5, 0.75, 1)]
bearing = [math.degrees(math.atan2(s, c)) for c, s in mixed]
near("bearings of the mixed matrices", bearing, (0, 18.4, 45, 71.6, 90), 5e-2)
near("steps of the figure", [b - a for a, b in zip(bearing, bearing[1:], strict=False)], (18.4, 26.6, 26.6, 18.4), 5e-2)
near("sizes of the figure", [math.hypot(*m) for m in mixed], (1, 0.79, 0.71, 0.79, 1), 5e-3)
q0 = [1, 0, 0, 0]
near("Omega", math.degrees(math.acos(dot(q0, qz))), 45)
near("factor at the middle", cs(22.5)[1] / cs(45)[1], 0.541, 5e-4)
near("the middle", slerp(q0, qz, 0.5), (0.924, 0, 0, 0.383), 5e-4)
near("the middle is 45 degrees about z", slerp(q0, qz, 0.5), quat((0, 0, 1), 45))
near("quarter steps of 22.5 degrees", [slerp(q0, qz, t) for t in (0.25, 0.75)], [quat((0, 0, 1), a) for a in (22.5, 67.5)])
near("towards -q without the change of sign: -270 degrees in all", [slerp(q0, [-v for v in qz], t) for t in (0.5, 1)], [quat((0, 0, 1), a) for a in (-135, -270)])

print("\n[odom]")
place = product(pose(5, 3, 90), back(pose(2, 0, 0)))
near("map to odom", place, pose(5, 1, 90))
near("the robot again", product(place, pose(2, 0, 0)), pose(5, 3, 90))
near("one meter later", product(place, pose(3, 0, 0)), pose(5, 4, 90))

print("\n[programs]")
frames, quats = ((CODE / name).read_text(encoding="utf-8") for name in ("frames.txt", "quaternions.txt"))
numbers = [[float(v) for v in re.findall(r"-?\d+(?:\.\d+)?", line.partition(":")[2])] for line in frames.splitlines()]
near("frames.txt", numbers, [(3, 3, 90), (5, 1, 90), (1, -0.5), (5, 1, 90), (5, 4, 90)])
lists = [[float(v) for v in m.split()] for m in re.findall(r"\[([^\]]+)\]", quats)]
near("quaternions.txt", lists, [qmul(qz, qx), quat((1, 1, 1), 120), qmul(qx, qz), (0, 1, 0), *[quat((0, 0, 1), 45)] * 3], 5e-4)

print("\n[figures]")


def words(name: str) -> str:
    return re.sub(r"<[^>]+>", "", (FIGURES / f"{name}.svg").read_text(encoding="utf-8"))


for name, text in (("frame-b-2d", "(2, 3)"), ("order-local-world", "(3, 3)"), ("order-local-world", "(5, 1)"), ("gimbal-lock", "거꾸로 도는 요"), ("quaternion-half", "(−0.707, 0, 0, −0.707)"),
                   ("slerp-hand", "18.4°"), ("map-odom", "(5, 1), 요 90°"), ("optical-frame", "x = (0, −1, 0), y = (0, 0, −1), z = (1, 0, 0)")):  # noqa: RUF001
    holds(f"{name}.svg says {text}", text in words(name))
# gimbal-lock.svg: seen from above, the yaw arrow and the roll arrow of the right half go opposite ways round.
svg = (FIGURES / "gimbal-lock.svg").read_text(encoding="utf-8")
paths = [[tuple(map(float, p.split(","))) for p in re.findall(r"[\d.]+,[\d.]+", d)] for d in re.findall(r'<path d="(M[^"]*)" fill="none"', svg)]


def winding(points):
    return sum(x1 * y2 - x2 * y1 for (x1, y1), (x2, y2) in zip(points, points[1:] + points[:1], strict=True))


right = [p for p in paths if p[0][0] > 400]
holds("gimbal-lock.svg: on the right, roll turns against yaw", len(right) == 2 and winding(right[0]) * winding(right[1]) < 0)

print("\n" + (f"{len(failed)} values differ: " + "; ".join(failed) if failed else "OK"))
sys.exit(bool(failed))
