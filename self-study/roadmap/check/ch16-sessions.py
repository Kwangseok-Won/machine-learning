"""Reproduce the chapter 16 examples and check the cited numbers on learn2b slides."""

import json
from contextlib import redirect_stdout
from io import StringIO
from math import asin, degrees, isclose, radians, sin, sqrt
from pathlib import Path
from runpy import run_path

KIT = Path(__file__).resolve().parents[1]
CODE = KIT / "code" / "ch16-sessions"
SLIDES = json.loads(
    (KIT.parent / "decks/data/learn2b.json").read_text(encoding="utf-8")
)["pages"]


def slide(page, *phrases):
    text = " ".join(SLIDES[page - 1]["text"].split())
    for phrase in phrases:
        assert phrase in text, (page, phrase)


def example(name):
    output = StringIO()
    with redirect_stdout(output):
        namespace = run_path(str(CODE / name))
    return namespace, output.getvalue()


def gain(steps):
    """Expand slide 31 with P = [[a, b], [b, c]]."""
    a, b, c = 1, 0, 0.1
    for _ in range(steps):
        g = 0.005 * a + 0.1 * b
        h = 0.005 * b + 0.1 * c
        denominator = 0.1 + 0.005 * g + 0.1 * h
        k0, k1 = g / denominator, (h + 0.1 * g) / denominator
        a, b, c = (
            1 + a - g * k0,
            0.1 * a + b - g * k1,
            0.1 + 0.01 * a + 0.2 * b + c - (h + 0.1 * g) * k1,
        )
    return k0, k1


slide(6, "최적 제어 문제와 LQR")
slide(9, "d = v²")
slide(17, "1kg 수레", "0.1초")
slide(31, "P = Q", "200번")
slide(33, "2.762 2.508")
assert round(gain(1)[0], 4) == 0.0495
kp, kv = gain(200)
assert (round(kp, 3), round(kv, 3)) == (2.762, 2.508)
# For a complex conjugate pair, the squared modulus equals the determinant of A - BK.
trace_cl = 2 - 0.005 * kp - 0.1 * kv
det_cl = 1 + 0.005 * kp - 0.1 * kv
assert trace_cl**2 < 4 * det_cl and round(sqrt(det_cl), 3) == 0.874
position = -1 + 0.005 * kp
assert round(position, 5) == -0.98619 and round(abs(position) * 100, 1) == 98.6

slide(48, "위치 ≤ 0.05m", "R = 0.01")
slide(75, "N=20", "2초")
slide(94, "최악의 풀이 시간이 제어 주기 안에")
cart, trace = example("cart.py")
short, long = trace.split("N = 6")
assert isclose(cart["cost"](-0.2, 0.6, (0,)), 0.0556)
assert isclose(cart["cost"](-0.2, 0.6, (-1,)), 0.056025)
assert "4  u= 0  p= 0.015  v= 0.50\nNo feasible plan" in short
assert isclose(cart["advance"](0.015, 0.5, -1)[0], 0.06)
assert "8  u=-1  p= 0.000  v= 0.00" in long and "No feasible plan" not in long
with redirect_stdout(StringIO()) as three:
    p, v = cart["drive"](3)
assert isclose(p, 0.03) and isclose(v, 0, abs_tol=1e-12)
assert "10  u=-1  p= 0.030  v= 0.00" in three.getvalue()
assert isclose(cart["cost"](p, v, (0, 0, 0)), 0.0027)
assert isclose(-0.2 + 0.6**2 / 2, -0.02)

slide(99, "무작위 사격")
slide(107, "가중치 = exp", "가중 평균")
weights, trace = example("weights.py")
assert isclose(sum(weights["weights"]), 1)
assert "u=-0.966  effective count=1.07" in trace
assert "u=-0.243  effective count=2.75" in trace

slide(125, "4.905", "24.1도", "2N·m")
slide(128, "0.1 × ω", "0.01 × u")  # noqa: RUF001 - exact slide text.
slide(132, "후보 128개", "3.56초", "마지막 2초 동안 가장 큰 오차: 2.5도")
swing, trace = example("swing.py")
peak = swing["mass"] * 9.81 * swing["length"]
angle = degrees(asin(2 / peak))
assert (round(angle, 1), round(180 - angle, 1)) == (24.1, 155.9)
assert round(peak * sin(radians(170)), 3) == 0.852
short, long = trace.split("Look ahead 1.00 s")
for section, early, late in ((short, "130.2", "141.5"), (long, "157.7", "2.1")):
    for t, error in (("0.75 s", early), ("6.00 s", late)):
        assert any(
            line.startswith(t) and line.split("error=")[-1].strip() == f"{error} deg"
            for line in section.splitlines()
        )
print("OK")
