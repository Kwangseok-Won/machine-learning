"""How the joint_trajectory_controller fills the time between two points."""

RATE = 100                             # update_rate of the controller manager, Hz
TIMES = [0.0, 1.0, 2.0]                # s
POSITIONS = [0.0, 0.5, 0.6]            # rad
SPEEDS = [0.0, 0.3, 0.0]               # rad/s


def linear(p0, p1, span, t):
    speed = (p1 - p0) / span
    return p0 + speed * t, speed, 0.0


def cubic(p0, v0, p1, v1, span, t):
    c2 = (3 * (p1 - p0) - (2 * v0 + v1) * span) / span**2
    c3 = (2 * (p0 - p1) + (v0 + v1) * span) / span**3
    position = p0 + v0 * t + c2 * t**2 + c3 * t**3
    speed = v0 + 2 * c2 * t + 3 * c3 * t**2
    return position, speed, 2 * c2 + 6 * c3 * t


def sample(kind, segment, t):
    """Position, speed and acceleration, t seconds after the start of the segment."""
    i, j = segment, segment + 1
    span = TIMES[j] - TIMES[i]
    if kind == "linear":
        return linear(POSITIONS[i], POSITIONS[j], span, t)
    return cubic(POSITIONS[i], SPEEDS[i], POSITIONS[j], SPEEDS[j], span, t)


for kind in ("linear", "cubic"):
    print(kind)
    middle = " ".join(f"{x:7.4f}" for x in sample(kind, 0, 0.5))
    print("  at 0.5 s:", middle, " rad, rad/s, rad/s^2")
    (_, v_before, a_before), (_, v_after, a_after) = sample(kind, 0, 1.0), sample(kind, 1, 0.0)
    print(f"  at 1 s: speed {v_before:.2f} -> {v_after:.2f} rad/s,",
          f"acceleration {a_before:.2f} -> {a_after:.2f} rad/s^2")
    jump = (v_after - v_before) * RATE
    print(f"  the change of speed within one cycle asks for {abs(round(jump)):d} rad/s^2")

commands = [sample("cubic", 0, k / RATE)[0] for k in range(1, 6)]
print("the first five commands (cubic):", " ".join(f"{x:.5f}" for x in commands))
