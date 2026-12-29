"""One contact point as MuJoCo calculates it, for a ball on a floor. There is no mass in it."""

G = 9.81                                             # m/s2
D0, DW, WIDTH = 0.9, 0.95, 0.001                     # solimp: how strongly the contact pushes, by depth


def push(depth: float, speed: float, timeconst: float, dampratio: float) -> float:
    """Acceleration of the ball. depth > 0: it is inside the floor."""
    if depth <= 0:
        return -G
    x = min(depth / WIDTH, 1.0)
    d = D0 + (DW - D0) * (2 * x * x if x <= 0.5 else 1 - 2 * (1 - x) ** 2)
    b = 2 / (DW * timeconst)
    k = d / (DW * timeconst * dampratio) ** 2
    return max(-(1 - d) * G - d * (b * speed - k * depth), -G)      # a contact pushes, it never pulls


def drop(height: float, timeconst: float, dampratio: float = 1.0, h: float = 0.002) -> tuple[float, float]:
    """(depth at rest in mm, highest rebound in m) of a ball let go at this height."""
    timeconst = max(timeconst, 2 * h)                # MuJoCo does this too (flag refsafe)
    z, speed, touched, rebound = height, 0.0, False, 0.0
    for _ in range(round(4 / h)):
        speed += push(-z, speed, timeconst, dampratio) * h
        z += speed * h
        touched = touched or z < 0
        rebound = max(rebound, z) if touched else 0.0
    return -z * 1000, rebound


print("depth at rest")
for timeconst in (0.02, 0.015, 0.01):
    print(f"  timeconst {timeconst}: {drop(0, timeconst)[0]:.3f} mm")
print("rebound from 0.9 m")
for dampratio in (1.0, 0.55, 0.1):
    print(f"  dampratio {dampratio}: {drop(0.9, 0.02, dampratio)[1]:.3f} m")
print("timeconst 0.01 with a longer time step")
for h in (0.002, 0.005, 0.01):
    print(f"  h {h}: {drop(0, 0.01, h=h)[0]:.3f} mm")
