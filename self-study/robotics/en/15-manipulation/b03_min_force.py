# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c15/b03_min_force.py
g = 9.81


def min_grip_force(mass: float, friction: float, n_fingers: int = 2, accel: float = 0.0) -> float:
    """The smallest normal force each finger must press with (N). Total friction μ·N·n_fingers ≥ m(g + a)."""
    return mass * (g + accel) / (friction * n_fingers)


print("object                    | μ   | min force | safety factor 2")
for name, mass, friction in [("0.2 kg box, rubber pads", 0.2, 1.0), ("0.2 kg box, plastic pads", 0.2, 0.3),
                             ("1 kg bottle, rubber pads", 1.0, 1.0), ("1 kg bottle, wet glass", 1.0, 0.1)]:
    force = min_grip_force(mass, friction)
    print(f"{name:26s}| {friction:.1f} | {force:5.2f} N   | {2 * force:5.2f} N")
print(f"0.2 kg box lifted at 2 m/s²: {min_grip_force(0.2, 1.0, accel=2.0):.2f} N")
