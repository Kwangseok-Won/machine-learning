"""Every number of the lesson impedance-control computed again, and every formula by a second way (standard library only).

    python check/impedance-control.py            prints what was computed; last line OK, or the values that differ (a few seconds)

The values are those of our page. Where the roadmap's lesson at 5dc3c08 says something else, the line says so. What the class
measured is looked up in the text of the decks. Numbers from papers, manuals and the code of others are not computed here:
check/impedance-control.md names the place of each. The arm is the one of the lesson: upper arm and forearm 0.5 m, a point of
1 kg at the elbow and one at the tip.
"""
import itertools
import json
import math
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).resolve().parent
FIGURES = HERE.parent / "figures" / "impedance-control"
DECKS = HERE.parent.parent / "decks" / "data"
SVG = "{http://www.w3.org/2000/svg}"
G = 9.81
failed: list[str] = []
Pair = tuple[float, float]
Matrix = tuple[Pair, Pair]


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


def section(name: str) -> None:
    print(f"\n[{name}]")


def deck(name: str, page: int, *words: str) -> None:
    text = re.sub(r"\s+", " ", json.loads((DECKS / f"{name}.json").read_text(encoding="utf-8"))["pages"][page - 1]["text"])
    missing = [w for w in words if w not in text]
    holds(f"{name} page {page}: {', '.join(words)[:120]}", not missing, f"lacks {missing}" if missing else "")


# ------------------------------------------------------------------ two by two, and the arm of the lesson
def times(m: Matrix, v: Pair) -> Pair:
    return (m[0][0] * v[0] + m[0][1] * v[1], m[1][0] * v[0] + m[1][1] * v[1])


def product(a: Matrix, b: Matrix) -> Matrix:
    columns = [times(a, (b[0][j], b[1][j])) for j in (0, 1)]
    return ((columns[0][0], columns[1][0]), (columns[0][1], columns[1][1]))


def turned(m: Matrix) -> Matrix:
    return ((m[0][0], m[1][0]), (m[0][1], m[1][1]))


def determinant(m: Matrix) -> float:
    return m[0][0] * m[1][1] - m[0][1] * m[1][0]


def inverse(m: Matrix) -> Matrix:
    d = determinant(m)
    return ((m[1][1] / d, -m[0][1] / d), (-m[1][0] / d, m[0][0] / d))


def flat(m: Matrix) -> tuple[float, ...]:
    return (*m[0], *m[1])


LINK = 0.5
RIGHT = (0.0, math.pi / 2)                    # the upper arm lies, the forearm stands


def tip(q: Pair) -> Pair:
    return (LINK * (math.cos(q[0]) + math.cos(q[0] + q[1])), LINK * (math.sin(q[0]) + math.sin(q[0] + q[1])))


def jacobian(q: Pair) -> Matrix:
    s1, c1, s12, c12 = math.sin(q[0]), math.cos(q[0]), math.sin(q[0] + q[1]), math.cos(q[0] + q[1])
    return ((LINK * (-s1 - s12), LINK * -s12), (LINK * (c1 + c12), LINK * c12))


def mass(q: Pair, m: float = 1.0) -> Matrix:
    c = math.cos(q[1])
    return ((m * LINK ** 2 * (3 + 2 * c), m * LINK ** 2 * (1 + c)), (m * LINK ** 2 * (1 + c), m * LINK ** 2))


def bias(q: Pair, dq: Pair, m: float = 1.0, weight: bool = True) -> Pair:
    """Torque for the weight and for the velocities, c(q, dq)."""
    h, g = m * LINK ** 2 * math.sin(q[1]), m * G * LINK if weight else 0.0
    c1, c12 = math.cos(q[0]), math.cos(q[0] + q[1])
    return (-h * (2 * dq[0] * dq[1] + dq[1] ** 2) + g * (2 * c1 + c12), h * dq[0] ** 2 + g * c12)


def energy(q: Pair, dq: Pair) -> float:
    """Kinetic and potential energy of the two points, straight from their places."""
    e = (LINK * math.cos(q[0]), LINK * math.sin(q[0]))
    ve = (-LINK * math.sin(q[0]) * dq[0], LINK * math.cos(q[0]) * dq[0])
    w = dq[0] + dq[1]
    vt = (ve[0] - LINK * math.sin(q[0] + q[1]) * w, ve[1] + LINK * math.cos(q[0] + q[1]) * w)
    return 0.5 * (ve[0] ** 2 + ve[1] ** 2 + vt[0] ** 2 + vt[1] ** 2) + G * (e[1] + tip(q)[1])


def rk4(slope, state: tuple[float, ...], t: float, dt: float) -> tuple[float, ...]:
    k1 = slope(t, state)
    k2 = slope(t + dt / 2, tuple(s + dt / 2 * k for s, k in zip(state, k1, strict=True)))
    k3 = slope(t + dt / 2, tuple(s + dt / 2 * k for s, k in zip(state, k2, strict=True)))
    k4 = slope(t + dt, tuple(s + dt * k for s, k in zip(state, k3, strict=True)))
    return tuple(s + dt / 6 * (a + 2 * b + 2 * c + d) for s, a, b, c, d in zip(state, k1, k2, k3, k4, strict=True))


def falling(t: float, x: tuple[float, ...]) -> tuple[float, ...]:
    q, dq = (x[0], x[1]), (x[2], x[3])
    b = bias(q, dq)
    return (*dq, *times(inverse(mass(q)), (-b[0], -b[1])))


# ------------------------------------------------------------------ contact
section("접촉과 위치 제어")
for kp, reach, want in ((3000, 0.5, 12000), (14250, 0.5, 57000), (2000, 0.4, 12500)):
    expect(f"K for {kp} N m/rad at {reach} m", kp / reach ** 2, want)
    turn = 0.001 / reach
    expect("    ... by turning the joint until the tip is 1 mm off: force over way", kp * turn / reach / (reach * math.sin(turn)), want, want * 1e-5)
expect("twice the length, a quarter of the stiffness", (3000 / 1.0 ** 2) / (3000 / 0.5 ** 2), 0.25)
near("1 mm at 500, 3,000, 12,000 and 57,000 N/m (N)", [k * 0.001 for k in (500, 3000, 12000, 57000)], (0.5, 3, 12, 57), 1e-9)
expect("5 mm at 57,000 N/m (N)", 57000 * 0.005, 285)
expect("87 N m at 0.5 m (N)", 87 / 0.5, 174)
expect("the question: 12,500 N/m and 2 mm (N)", 12500 * 0.002, 25)
for k, want, tolerance in ((500, 499.75, 0.005), (57000, 53900, 50)):
    expect(f"arm of {k} N/m on a table of 1e6 N/m: force over depth", k * 1e6 / (k + 1e6), want, tolerance)
    sunk = k * 0.001 / (k + 1e6)                 # the table gives way until both springs carry the same force
    expect("    ... from the balance of the two springs", k * (0.001 - sunk) / 0.001, k * 1e6 / (k + 1e6), 1e-6)
stored, force = 0.0, 0.0
for _ in range(10000):
    stored += 0.001 * 0.001
    force = 12000 * 0.001 + 5000 * stored
holds("with an I term the force goes on growing while the way is blocked", force > 60, f"12 N at first, {force:.0f} N after 10 s with an I gain of 5000 N/(m s)")
deck("learn1b", 81, "11.39N 11.96N", "6.92N 6.96N", "4.01N 3.96N", "2.12N 1.96N", "상자 무게 1.96N + kp × 1cm")  # noqa: RUF001
near("weight of 0.2 kg, and with kp 1000, 500, 200 at 1 cm (N)", [0.2 * G, *[0.2 * G + kp * 0.01 for kp in (1000, 500, 200)]], (1.96, 11.96, 6.96, 3.96), 0.005)

# ------------------------------------------------------------------ the tip's force and the joints' torques
section("손끝 힘과 관절 토크")
near("the tip stands at (m)", tip(RIGHT), (0.5, 0.5), 1e-12)
J = jacobian(RIGHT)
near("J", flat(J), (-0.5, -0.5, 0.5, 0), 1e-12)
h = 1e-6
columns = [[(a - b) / (2 * h) for a, b in zip(tip((RIGHT[0] + h * (i == 0), RIGHT[1] + h * (i == 1))), tip((RIGHT[0] - h * (i == 0), RIGHT[1] - h * (i == 1))), strict=True)] for i in (0, 1)]
near("    ... from small turns of each joint", (columns[0][0], columns[1][0], columns[0][1], columns[1][1]), flat(J), 1e-9)
for f, want in (((0, -10), (-5, 0)), ((10, 0), (-5, -5)), ((0, 20), (10, 0))):
    near(f"J'F for F = {f}", times(turned(J), f), want, 1e-12)
    reach, forearm = tip(RIGHT), (tip(RIGHT)[0] - LINK, tip(RIGHT)[1])
    near("    ... as force times arm about each joint", (reach[0] * f[1] - reach[1] * f[0], forearm[0] * f[1] - forearm[1] * f[0]), want, 1e-12)
straight, along = (0.3, 0.0), (math.cos(0.3), math.sin(0.3))
near("a stretched arm: torques of a push along it, and the determinant of J", (*times(turned(jacobian(straight)), along), determinant(jacobian(straight))), (0, 0, 0), 1e-12)
back = inverse(J)
near("stiffness of the tip, K / 3000", [v / 3000 for v in flat(product(turned(back), product(((3000.0, 0.0), (0.0, 3000.0)), back)))], (4, 4, 4, 8), 1e-9)
near("1 mm sideways: force across and along (N)", times(product(turned(back), product(((3000.0, 0.0), (0.0, 3000.0)), back)), (0.001, 0)), (12, 12), 1e-9)


def held(offset: Pair) -> Pair:
    """Force that holds the tip `offset` away from where two joint springs of 3000 N m/rad rest, without the formula."""
    q = RIGHT
    for _ in range(40):
        now = tip(q)
        step = times(inverse(jacobian(q)), (tip(RIGHT)[0] + offset[0] - now[0], tip(RIGHT)[1] + offset[1] - now[1]))
        q = (q[0] + step[0], q[1] + step[1])
    return times(inverse(turned(jacobian(q))), (3000 * (q[0] - RIGHT[0]), 3000 * (q[1] - RIGHT[1])))


near("    ... from the two joint springs themselves, 1 micrometre across (N/m)", [f / 1e-6 for f in held((1e-6, 0))], (12000, 12000), 1)

# ------------------------------------------------------------------ computed torque
section("계산 토크 제어")
state = (0.4, 0.9, 0.7, -1.1)
start = energy(state[:2], state[2:])
for _ in range(1000):
    state = rk4(falling, state, 0, 0.001)
expect("M and c of this script keep the energy of the two points for 1 s of free fall (J)", energy(state[:2], state[2:]) - start, 0, 1e-6)
M0 = mass((0.0, 0.0))
near("M of the straight arm", flat(M0), (1.25, 0.5, 0.5, 0.25), 1e-12)
near("1 N m at the shoulder (rad/s2)", times(inverse(M0), (1, 0)), (4, -8), 1e-9)
near("M (4, 0) and M (0, 4) (N m)", (*times(M0, (4, 0)), *times(M0, (0, 4))), (5, 2, 2, 1), 1e-12)
expect("kd = 2 sqrt(100)", 2 * math.sqrt(100), 20)
AIM = (0.0, math.pi / 2)


def goal(t: float) -> tuple[Pair, Pair, Pair]:
    """The shoulder goes 60 degrees in 1 s along minimum jerk, the elbow stays."""
    s, way = min(t, 1.0), math.radians(60)
    return ((AIM[0] + way * (10 * s ** 3 - 15 * s ** 4 + 6 * s ** 5), AIM[1]), (way * (30 * s ** 2 - 60 * s ** 3 + 30 * s ** 4), 0.0), (way * (60 * s - 180 * s ** 2 + 120 * s ** 3), 0.0))


def torque(kind: str, t: float, q: Pair, dq: Pair) -> Pair:
    qd, dqd, ddqd = goal(t)
    e, de = (qd[0] - q[0], qd[1] - q[1]), (dqd[0] - dq[0], dqd[1] - dq[1])
    pd = (100 * e[0] + 20 * de[0], 100 * e[1] + 20 * de[1])
    if kind == "PD":
        return pd
    if kind == "PD + gravity":
        g = bias(q, (0.0, 0.0))
        return (pd[0] + g[0], pd[1] + g[1])
    m = 1.0 if kind == "computed torque" else 0.8
    wanted, c = times(mass(q, m), (ddqd[0] + pd[0], ddqd[1] + pd[1])), bias(q, dq, m)
    return (wanted[0] + c[0], wanted[1] + c[1])


def follow(kind: str, dt: float = 0.002) -> list[Pair]:
    """Error of both joints over 2 s, in degrees."""
    def slope(t: float, x: tuple[float, ...]) -> tuple[float, ...]:
        q, dq = (x[0], x[1]), (x[2], x[3])
        u, c = torque(kind, t, q, dq), bias(q, dq)
        return (*dq, *times(inverse(mass(q)), (u[0] - c[0], u[1] - c[1])))
    x, out = (*AIM, 0.0, 0.0), [(0.0, 0.0)]
    for i in range(round(2 / dt)):
        x = rk4(slope, x, i * dt, dt)
        qd = goal((i + 1) * dt)[0]
        out.append((math.degrees(qd[0] - x[0]), math.degrees(qd[1] - x[1])))
    return out


errors = {kind: follow(kind) for kind in ("PD", "PD + gravity", "computed torque", "20 % light")}
for kind, want in (("PD", (6.9, 2.6)), ("PD + gravity", (1.9, 0.9)), ("computed torque", (0, 0)), ("20 % light", (3.2, 3.8))):
    near(f"{kind}: largest errors of shoulder and elbow (deg)", [max(abs(e[i]) for e in errors[kind]) for i in (0, 1)], want, 0.05)
expect("PD: how far the elbow still hangs after 2 s (deg)", -errors["PD"][-1][1], 2.5, 0.05)
end = goal(2)[0]
expect("    ... from the balance: torque of the weight / Kp (deg; the arm itself has moved a little)", -math.degrees(bias(end, (0, 0))[1] / 100), 2.4, 0.1)
deck("learn1b", 50, "qfrc_gravcomp [ 0. −2.786 −1.378 0. 0. 0. ]", "장면 파일에 적은 몸체만 받친다", "든 상자의 무게는 액추에이터 몫")  # noqa: RUF001

# ------------------------------------------------------------------ impedance control
section("임피던스 제어")
near("500 N/m: 1 cm, table 1 mm higher, 1 mm lower (N)", [500 * d for d in (0.010, 0.011, 0.009)], (5, 5.5, 4.5), 1e-9)
expect("1 mm at 12,000 N/m (N)", 12000 * 0.001, 12)
expect("1 N of friction at 500 N/m (mm)", 1000 * 1 / 500, 2)
near("0.5 mm at 12,000 and at 150 N/m (N)", (12000 * 0.0005, 150 * 0.0005), (6, 0.075), 1e-9)
near("the question: 400 N/m at 2 cm and at 1.5 cm (N)", (400 * 0.02, 400 * 0.015), (8, 6), 1e-9)


def press(table: float, k: float = 500.0, damping: float = 63.2, m: float = 2.0) -> Pair:
    """A tip of 2 kg on the spring to a target 1 cm under height 0, the table top at `table` (a spring of 1e6 N/m)."""
    x, v, contact = 0.02, 0.0, 0.0
    for _ in range(60000):
        contact = max(0.0, 1e6 * (table - x) - 400.0 * v) if x < table else 0.0
        v += 2e-5 * (k * (-0.01 - x) - damping * v + contact) / m
        x += 2e-5 * v
    return contact, x


for place, want in ((0.0, 5.0), (0.001, 5.5), (-0.001, 4.5)):
    expect(f"    ... by letting the tip come down on a table at {1000 * place:+.0f} mm (N)", press(place)[0], want, 0.02)
near("without a table it goes to the target and the force is 0 (N, m)", press(-1.0), (0, -0.01), 1e-5)
deck("learn1b", 88, "F = kp × Δx − kd × v", "Δx 목표 − 지금 위치(m)", "실행 11.39N(상자가 조금 밀려 올라간 것으로 보임)", 'dampratio="1"이 kd를 정한다')  # noqa: RUF001
deck("learn1b", 79, "200 4.01N 약 2배. 대신 1cm쯤 처진다")
expect("how far 1.96 N pull a spring of 200 N/m (cm)", 100 * 0.2 * G / 200, 1, 0.02)
deck("learn1c", 21, "kp = 2 ÷ 0.01 = 200N/m", "2N 넘게 더 누르기 싫으면", "5N, kp 500이면 1cm")
expect("2 N over 1 cm (N/m)", 2 / 0.01, 200)

# ------------------------------------------------------------------ stop on contact
section("닿으면 멈추기")
expect("foretold less measured at kp 1000 (N)", 11.96 - 11.39, 0.57, 1e-9)
expect("    ... as a spring that is stretched less, 0.56 mm (N)", 1000 * 0.00056, 0.57, 0.015)
near("0.1 kg: weight and half of it (N)", (0.1 * G, 0.05 * G), (0.98, 0.49), 0.005)
expect("a sensor that scatters by 3.5 N, over that threshold", 3.5 / (0.05 * G), 7, 0.2)
deck("learn1b", 80, "하중 < 0.5 * 질량 * 9.81", "임피던스 제어: 어긋나면 힘이 얼마나 생길지", "어드미턴스 제어: 힘을 재서 그만큼 위치를 물러 준다")
deck("learn1b", 91, "내려놓기 놓을 곳보다 3cm 아래까지(1.6초) 하중이 절반 아래 → 멈추고 놓기", "손목 힘이 2N 넘게 변함(부딪힘)")
deck("learn1b", 101, "TCP 0.426m에서 멈춤: 상자 가운데 높이 0.425m보다 1mm 위", "누르기 전에")


def lower(kp: float, wrong: float, stop: bool, dt: float = 0.0002) -> float:
    """The class's rig b12 as one mass: gripper 0.14 kg and box 0.2 kg go down on a rigid table while the spring kp pulls towards a
    target that ends `wrong` metres under the table. Force on the table at the end (N). The box does not slip here."""
    m, weight, damping = 0.34, 0.2 * G, 2 * math.sqrt(kp * 0.14)
    x, v, held_at, table = 0.06 - weight / kp, 0.0, None, 0.0
    for i in range(round(1.5 / dt)):
        s = min(i * dt, 1.0)
        u = held_at if held_at is not None else 0.06 - (wrong + 0.06) * (3 * s ** 2 - 2 * s ** 3)
        carried = kp * (u - x) - damping * v
        if stop and held_at is None and s > 0.1 and carried < 0.5 * weight and x <= 0:
            held_at = x
        net = carried - weight
        v += dt * net / m
        x += dt * v
        table = 0.0
        if x <= 0:
            x, v, table = 0.0, max(v, 0.0) if net > 0 else 0.0, max(0.0, -net)
    return table


for kp, stop, want in ((1000, False, 11.96), (500, False, 6.96), (200, False, 3.96), (1000, True, 1.96)):
    expect(f"the rig as one mass, kp {kp}{', stop on contact' if stop else ''}: last force (N)", lower(kp, 0.01, stop), want, 0.01)

# ------------------------------------------------------------------ damping and effective mass
section("감쇠비와 effective mass")
for zeta, d, percent, mm in ((0.2, 12.6, 52.7, 5.3), (0.707, 44.7, 4.3, 0.43), (1.0, 63.2, 0.0, 0.0)):
    expect(f"D for a damping ratio of {zeta} (N s/m)", 2 * zeta * math.sqrt(500 * 2), d, 0.06)
    over = math.exp(-math.pi * zeta / math.sqrt(1 - zeta ** 2)) if zeta < 1 else 0.0
    expect("    overshoot (%)", 100 * over, percent, 0.05)
    x, v, lowest = 0.01, 0.0, 0.0
    for _ in range(60000):
        v += 1e-5 * (-500 * x - 2 * zeta * math.sqrt(1000) * v) / 2
        x += 1e-5 * v
        lowest = min(lowest, x)
    expect("    ... by integration (mm)", -1000 * lowest, mm, 0.05)
expect("2 sqrt(500), and over the critical 63.2", 2 * math.sqrt(500) / 63.2, 0.707, 0.001)
M = mass(RIGHT)
near("M with the elbow at 90 degrees", flat(M), (0.75, 0.25, 0.25, 0.25), 1e-12)
mobility = product(J, product(inverse(M), turned(J)))
near("J M^-1 J'", flat(mobility), (1, 0, 0, 0.5), 1e-12)
near("Lambda (kg)", flat(inverse(mobility)), (1, 0, 0, 2), 1e-12)
for name, f, want, turns in (("sideways", (1.0, 0.0), 1, (0, -2)), ("upwards", (0.0, 1.0), 2, (1, -1))):
    ddq = times(inverse(M), times(turned(J), f))
    near(f"push of 1 N {name}: how the joints turn (rad/s2)", ddq, turns, 1e-12)
    a = times(J, ddq)
    expect("    force over acceleration along the push (kg)", 1 / (a[0] * f[0] + a[1] * f[1]), want, 1e-9)
near("damping ratio that 2 sqrt(K) gives at 3.6 and at 6.1 kg", [1 / math.sqrt(m) for m in (3.6, 6.1)], (0.53, 0.40), 0.01)
near("the question: critical damping and ratio for 400 N/m and 4 kg", (2 * math.sqrt(400 * 4), 2 * math.sqrt(400) / 80), (80, 0.5), 1e-9)
expect("question 2: 2 kg", 1 / math.sqrt(2), 0.71, 0.005)
expect("kd of the class's rig at kp 1000 and 0.14 kg (N s/m)", 2 * math.sqrt(1000 * 0.14), 23.7, 0.05)
deck("learn1b", 46, 'kp="400" dampratio="1"', "dampratio 1로 흔들림을 잡는다")
felt = times(mobility, (0.0, 1.0))[1]                                   # at rest on the target the law of the springs asks for nothing
shaped = times(mobility, (0.0, 1.0 + (2.0 - 1.0) * 1.0))[1]             # the measured push of 1 N enters the law with (Lambda - 1)
near("a push of 1 N on an arm whose springs answer like 1 kg: felt mass without and with the measured push (kg)", (1 / felt, 1 / shaped), (2, 1), 1e-9)

# ------------------------------------------------------------------ Franka
section("Franka의 토크 명령")
expect("2 sqrt(150) (N s/m)", 2 * math.sqrt(150), 24.5, 0.05)
expect("150 N/m at 2 cm (N)", 150 * 0.02, 3)


def hamilton(a: tuple[float, ...], b: tuple[float, ...]) -> tuple[float, ...]:
    (w, x, y, z), (p, q, r, s) = a, b
    return (w * p - x * q - y * r - z * s, w * q + x * p + y * s - z * r, w * r - x * s + y * p + z * q, w * s + x * r - y * q + z * p)


now, wanted = (math.cos(0.05), 0.0, 0.0, math.sin(0.05)), (1.0, 0.0, 0.0, 0.0)
error = hamilton((now[0], -now[1], -now[2], -now[3]), wanted)
expect("0.1 rad off: 10 times the vector part of the quaternion (N m; the lesson says 1)", 10 * math.hypot(*error[1:]), 0.5, 0.001)
expect("    ... as 10 sin 0.05", 10 * math.sin(0.05), 0.5, 0.001)
places = [(0.1 * math.sin(a), 0.1 * (math.cos(a) - 1)) for a in (math.pi / 4 * (1 - math.cos(math.pi / 5 * t)) for t in (0, 1, 2.5, 5, 7.5, 10))]
near("the ROS 2 example's target: distance from the point 10 cm under its start (m)", [math.hypot(x, z + 0.1) for x, z in places], [0.1] * 6, 1e-12)
near("    ... it is back at the start after 10 s", places[-1], (0, 0), 1e-12)

# ------------------------------------------------------------------ sensors
section("힘을 재는 자리")
deck("learn1b", 76, "가) 보통 쥔 직후 : 접촉 10.00N / 10.00N, 너비 4.8cm", "나) 상자가 없다 쥔 직후 : 접촉 0.00N / 0.00N, 너비 0.0cm", "다) 너무 약하게 쥔 직후 : 접촉 0.80N / 0.80N, 너비 5.0cm", "6cm 든 뒤: 접촉 0.00N / 0.00N, 너비 0.0cm")
deck("learn1b", 78, "0.20kg | -1.373N | -3.335N | 0.200kg", "토크 0.0686N·m", "손가락은 무게를 모른다")
near("empty gripper (kg), box (N, kg), offset (cm)", (1.373 / G, 3.335 - 1.373, (3.335 - 1.373) / G, 100 * 0.0686 / 1.962), (0.14, 1.962, 0.2, 3.5), 0.005)
deck("learn1b", 82, "신호 잡음 0.1N, 권장 접촉 감지 기준 1N", "정밀도 ±3.5N, 정확도 ±4.0N", "0.1kg 상자(0.98N)는 내장 센서로 구별하기 어렵다", "force mode Universal Robots 팔이 정한 방향으로 힘을 맞추며 움직이는 기능")
deck("learn1b", 83, "상자 가운데에서 2cm 떨어진 곳을 쥐면 손목 토크와 거리", "lab4.py")
expect("the question: 0.2 kg held 2 cm off (N m)", 0.2 * G * 0.02, 0.039, 0.0005)

# ------------------------------------------------------------------ admittance control
section("어드미턴스 제어")
near("5 N at 50 N s/m (m/s), 2 kg over 50 N s/m (s), 4 N at 50, 12 N at 80 (m/s)", (5 / 50, 2 / 50, 4 / 50, 12 / 80), (0.1, 0.04, 0.08, 0.15), 1e-12)
v = 0.0
for _ in range(400):
    v += 0.0001 * (5 - 50 * v) / 2
expect("    ... speed after 0.04 s over the last speed (%)", 100 * v / 0.1, 63, 0.5)
for d, ratio, left in ((50, 4, -3), (200, 1, 0), (400, 0.5, 0.5)):
    near(f"Da {d}: dt Ke / Da, and the place after one period over the depth", (0.002 * 1e5 / d, 1 + 0.002 * (-1e5) / d), (ratio, left), 1e-12)


def glued(ratio: float) -> float:
    """Depth after 100 periods over the depth at the start, for a wall that holds the tip both ways."""
    return abs(1 - ratio) ** 100


holds("a wall that holds the tip: over 2 it grows without end, under 2 it dies out", glued(2.01) > 1 > glued(1.99))


def knocks(push: float, start: float, d: float = 50.0) -> tuple[float, float]:
    """A real wall only pushes. Largest force on it, and the mean, for a tip that starts `start` metres outside."""
    x, forces = -start, []
    for _ in range(4000):
        x += 0.002 * (push - 1e5 * max(x, 0.0)) / d
        forces.append(1e5 * max(x, 0.0))
    return max(forces), sum(forces[2000:]) / 2000


runs = [knocks(10.0, 1e-5 + i * 2e-3 / 300) for i in range(300)]
largest = max(top for top, _ in runs)
holds("a real wall, push of 10 N, 300 starts: no knock over 40 N, some close to it (the lesson: threefold growth)", 39.5 < largest <= 40 + 1e-9, f"{min(t for t, _ in runs):.1f} to {largest:.1f} N")
expect("    ... which is one free step, push x dt / Da, times the wall's stiffness (N)", 1e5 * 10 * 0.002 / 50, 40, 1e-9)
holds("    ... and it goes on: on average the wall carries the push", all(abs(mean - 10) < 0.3 for _, mean in runs))


def last_swing(m: float, d: float) -> float:
    """The depth left after 400 periods with a virtual mass (speed first, then place), wall held both ways, over the start."""
    x, v, tail = 1.0, 0.0, []
    for i in range(400):
        v += 0.002 * (-1e5 * x - d * v) / m
        x += 0.002 * v
        if i >= 350:
            tail.append(abs(x))
    return max(tail)


holds("a virtual mass of 2 kg with the same wall and Da = 50: the swing dies out although the ratio is 4", last_swing(2.0, 50.0) < 0.001, f"{last_swing(2.0, 50.0):.1e} of the depth left")


def follower(bandwidth: float) -> float:
    """First swing out of the wall over the depth, when the arm follows its command with this bandwidth (rad/s); Da 2000."""
    x, command, lowest = 1.0, 1.0, 0.0
    for _ in range(40000):
        command += 1e-4 * (-1e5 * x / 2000)
        x += 1e-4 * bandwidth * (command - x)
        lowest = min(lowest, x)
    return -lowest


holds("an arm that follows later swings more", follower(20) > follower(100) + 0.1, f"{follower(20):.2f} of the depth at 20 rad/s, {follower(100):.2f} at 100 rad/s")
expect("damping by ratio with a stiffness of 0", 2 * 1.0 * math.sqrt(2.0 * 0.0), 0)
expect("5 N over 500 N/m (cm)", 100 * 5 / 500, 1)

# ------------------------------------------------------------------ position and force by axis
section("축마다 위치와 힘을 나누기")
expect("10 N at 12,000 N/m (mm)", 1000 * 10 / 12000, 0.83, 0.005)
expect("    ... 1 mm higher (N)", 12000 * (10 / 12000 + 0.001), 22, 1e-9)
holds("    ... 1 mm lower: the tip is off the table", 10 / 12000 - 0.001 < 0)
near("500 N/m, 2 cm: low, middle, high (N)", [500 * d for d in (0.019, 0.020, 0.021)], (9.5, 10, 10.5), 1e-9)
S, position, by_force = (0, 0, 1), (3.0, -2.0, 40.0), (9.0, 9.0, -10.0)
near("F = (I - S) F_position + S F_force with S = diag(0, 0, 1)", [(1 - s) * p + s * f for s, p, f in zip(S, position, by_force, strict=True)], (3, -2, -10), 1e-12)
expect("weight of 1 kg (N)", G, 9.81)


def pushing(table: bool, damping: float) -> Pair:
    """PI on the error of a force of 10 N, tip of 2 kg, table of 20,000 N/m or none. Force and speed after 3 s."""
    x, v, whole, on = 0.0, 0.0, 0.0, 0.0
    for _ in range(30000):
        on = max(0.0, 20000 * x) if table else 0.0
        whole += 1e-4 * (10 - on)
        v += 1e-4 * (10 + 0.5 * (10 - on) + 2 * whole - damping * v - on) / 2
        x += 1e-4 * v
    return on, v


expect("PI brings the force to 10 N (N)", pushing(True, 200.0)[0], 10, 0.02)
free, slowed = pushing(False, 0.0)[1], pushing(False, 200.0)[1]
holds("with nothing to push the tip gets faster and faster, damping by speed holds it back", free > 20 and slowed < 0.6, f"{free:.0f} m/s and {slowed:.2f} m/s after 3 s")

# ------------------------------------------------------------------ residual
section("관절의 토크로 충돌 알아차리기")
near("1 kg and 2.5 kg at 0.5 m (N m)", (G * 0.5, 2.5 * G * 0.5), (4.9, 12.3), 0.05)
expect("    ... the first over the threshold of 10", G * 0.5 / 10, 0.5, 0.01)
near("the question: torque per kg at 0.4 m, and the mass at 10 N m (kg)", (0.4 * G, 10 / (0.4 * G)), (3.924, 2.55), 0.005)
deck("learn1b", 105, "2.78초 실패 내려가다 부딪힘(6.4N)", "여유는 양쪽 1.5cm인데 1.8cm 틀림")


def observe(gain: float = 50.0, dt: float = 2e-4) -> tuple[float, Pair]:
    """Residual from the momentum M dq without the acceleration, for the arm of the lesson: from 1 s on somebody pushes with (3, -2) N m."""
    q, dq, r, quiet = (0.2, 1.0), (0.0, 0.0), (0.0, 0.0), 0.0
    whole = times(mass(q), dq)
    for i in range(10000):
        t = i * dt
        outside = (3.0, -2.0) if t >= 1.0 else (0.0, 0.0)
        g, c = bias(q, (0.0, 0.0)), bias(q, dq)
        aim = (0.5 + 0.5 * math.sin(3 * t), 1.2)
        tau = tuple(20 * (aim[k] - q[k]) - 5 * dq[k] + g[k] for k in (0, 1))
        ddq = times(inverse(mass(q)), (tau[0] + outside[0] - c[0], tau[1] + outside[1] - c[1]))
        ahead, behind = (mass((q[0] + s * dq[0], q[1] + s * dq[1])) for s in (1e-6, -1e-6))
        change = tuple(tuple((a - b) / 2e-6 for a, b in zip(x, y, strict=True)) for x, y in zip(ahead, behind, strict=True))
        moved = times(change, dq)
        whole = tuple(whole[k] + dt * (tau[k] + moved[k] - c[k] + r[k]) for k in (0, 1))
        q, dq = (q[0] + dt * dq[0], q[1] + dt * dq[1]), (dq[0] + dt * ddq[0], dq[1] + dt * ddq[1])
        p = times(mass(q), dq)
        r = (gain * (p[0] - whole[0]), gain * (p[1] - whole[1]))
        if t < 0.999:
            quiet = max(quiet, abs(r[0]), abs(r[1]))
    return quiet, r


quiet, after = observe()
holds("without the acceleration: the residual stays near 0 while nobody pushes", quiet < 0.03, f"at most {quiet:.3f} N m")
near("    ... and settles at the push (N m)", after, (3, -2), 0.03)

# ------------------------------------------------------------------ changing the stiffness
section("일하는 동안 단단함 바꾸기")
near("torques per target: 1 kHz over 10 Hz; spring at 1 cm and 500 N/m (N)", (1000 / 10, 500 * 0.01), (100, 5), 1e-9)

# ------------------------------------------------------------------ the figures
section("그림")


def figure(name: str) -> ET.Element:
    return ET.parse(FIGURES / f"{name}.svg").getroot()


def labels(name: str) -> str:
    return " | ".join("".join(t.itertext()).strip().replace("−", "-") for t in figure(name).iter(SVG + "text"))  # noqa: RUF001


def lines(name: str) -> list[list[Pair]]:
    return [[tuple(map(float, p.split(","))) for p in e.get("points").split()] for e in figure(name).iter(SVG + "polyline")]


def between(line: list[Pair], x: float) -> float:
    """Height of a drawn line at x."""
    for (x0, y0), (x1, y1) in itertools.pairwise(line):
        if x0 <= x <= x1:
            return y0 if x1 == x0 else y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    raise ValueError(x)


for name, words in {"ic-contact": ("500N/m", "0.5N", "3,000N/m", "12N", "57N", "K × 0.001m"), "ic-jacobian": ("τ₁ = 0.5 × (-10) = -5N·m", "τ₂ = 0", "τ₂ = -0.5 × 10 = -5N·m"), "ic-computed-torque": ("Kp = 100N·m/rad, Kd = 20N·m·s/rad", "kp = 100, kd = 20", "20% 가벼울 때"),  # noqa: RUF001
                    "ic-impedance": ("= 5N", "= 5.5N", "= 4.5N", "1cm 아래"), "class-lowering": ("11.39N", "6.92N", "4.01N", "2.12N", "1.96N"), "ic-damping": ("52.7% · 4.3% · 0%", "D = 12.6", "44.7", "63.2"), "sensors": ("힘 3개와 토크 3개", "접촉 센서", "토크 센서"),
                    "ic-admittance": ("F = K(xd - x) - Dẋ", "Mẍ + Dẋ + K(x - xd) = F"), "ic-wiping": ("0~22N", "9.5~10.5N", "12,000N/m", "500N/m"), "ic-residual": ("+4.9N·m", "충돌 문턱 10N·m", "1kg"), "ic-layers": ("10Hz", "1kHz", "20Hz", "500Hz", "100번")}.items():
    missing = [w for w in words if w not in labels(name)]
    holds(f"{name}: the labels carry the numbers of the text", not missing, f"lacks {missing}" if missing else "")
near("ic-contact: bars of 4.5 per N", [float(e.get("width")) / 4.5 for e in figure("ic-contact").iter(SVG + "rect") if e.get("height") == "30"], (0.5, 3, 12, 57), 0.02)
drawn = lines("ic-computed-torque")
for joint, edge in ((0, 60), (1, 410)):
    for line, kind in zip(drawn[4 * joint:4 * joint + 4], errors, strict=True):
        worst = max(abs((150 - y) / 10 - errors[kind][min(1000, round((x - edge) / 135 / 0.002))][joint]) for x, y in line)
        expect(f"ic-computed-torque: {('shoulder', 'elbow')[joint]}, {kind}: largest distance from the computed error (deg)", worst, 0, 0.04)
for line, zeta in zip(lines("ic-damping"), (0.2, math.sqrt(0.5), 1.0), strict=True):
    w0 = math.sqrt(500 / 2)
    wd = w0 * math.sqrt(max(0.0, 1 - zeta ** 2))
    worst = 0.0
    for x, y in line:
        t = (x - 80) / 650
        true = math.exp(-zeta * w0 * t) * (math.cos(wd * t) + zeta * w0 / wd * math.sin(wd * t)) if zeta < 1 else (1 + w0 * t) * math.exp(-w0 * t)
        worst = max(worst, abs((189.8 - y) / 11.78 - 10 * true))
    expect(f"ic-damping: damping ratio {zeta:.3f}: largest distance from the solution (mm)", worst, 0, 0.02)
stiff, soft, steady = lines("ic-wiping")
near("ic-wiping: least and largest force as drawn, stiff, soft, by force (N)", [f((250 - y) / 7.6 for _, y in line) for line in (stiff, soft, steady) for f in (min, max)], (0, 22, 9.5, 10.5, 10, 10), 0.06)
place = [(x, (250 - y) / 7.6) for x, y in soft]
worst = max(abs((250 - between(stiff, x)) / 7.6 - max(0.0, 12000 * (10 / 12000 + (f - 10) / 500))) for x, f in place)
expect("ic-wiping: the stiff curve belongs to the same table as the soft one (largest distance, N)", worst, 0, 1.3)
residual = [((x - 70) / 112.5, (222 - y) / 9) for x, y in lines("ic-residual")[0]]
middle = [sum(r for t, r in residual if a < t < b) / sum(1 for t, _ in residual if a < t < b) for a, b in ((0.2, 1.4), (1.7, 2.9))]
expect("ic-residual: the step at 1.5 s (N m)", middle[1] - middle[0], 4.9, 0.25)
holds("ic-residual: under 10 before 3 s, over it after", max(r for t, r in residual if t < 2.95) < 10 < max(r for t, r in residual if t > 3))
tick = next(e for e in figure("ic-layers").iter(SVG + "line") if e.get("stroke-width") == "12")
marks = [float(e.get("x1")) for e in figure("ic-layers").iter(SVG + "line") if e.get("stroke-width") == "3"]
near("ic-layers: ticks between two targets", [(b - a) / sum(map(float, tick.get("stroke-dasharray").split())) for a, b in itertools.pairwise(marks)], (100, 100), 0.05)
ends = [(270 - line[-1][1]) / (270 - 62) * 12.5 for line in lines("class-lowering")]
near("class-lowering: where the four curves end (N)", ends, (11.39, 6.92, 4.01, 2.12), 0.02)
touch = [next(0.6 + (x - 70) / 370 * 0.9 for x, y in line if y < 265) for line in lines("class-lowering")]
expect("class-lowering: kp 200 touches earlier than kp 1000 by (s)", touch[0] - touch[2], 0.056, 0.004)
deck("learn1b", 84, "kp 200으로 내려놓으면 kp 1000보다 0.05초쯤 먼저 탁자에 닿았다")

print("\n" + ("OK" if not failed else "differs: " + "; ".join(failed)))
sys.exit(1 if failed else 0)
