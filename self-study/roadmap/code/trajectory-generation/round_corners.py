"""Follow the path of period 20 without stopping at its corners: round them, then find the fastest speed along the path."""
import numpy as np

# start, three corners and goal of the plan of period 20: shoulder, elbow, wrist (deg)
WAYPOINTS = np.deg2rad([[-70.0, 25.0, 35.0], [-23.79, -68.73, 37.18], [5.47, -89.94, -49.80],
                        [109.51, -125.23, -53.72], [100.0, -115.0, 45.0]])
V_MAX, A_MAX = 1.0, 2.0                     # limits of every joint (rad/s, rad/s^2)
GRID = 300                                  # every line and every arc is checked at this many places


def trapezoid_time(distance, v_max, a_max):
    if distance < v_max**2 / a_max:
        return 2 * np.sqrt(distance / a_max)
    return distance / v_max + v_max / a_max


def round_path(points, tolerance):
    """Lines and arcs as pieces (length, position at s, direction at s, curvature vector at s)."""
    pieces, here = [], points[0]

    def add_line(a, b):
        length = np.linalg.norm(b - a)
        way = (b - a) / length
        pieces.append((length, lambda s: a + s * way, lambda s: way, lambda s: 0 * way))

    for before, corner, after in zip(points, points[1:], points[2:]):
        way_in = (corner - before) / np.linalg.norm(corner - before)
        way_out = (after - corner) / np.linalg.norm(after - corner)
        angle = np.arccos(way_in @ way_out)
        cut = min(np.linalg.norm(corner - before) / 2, np.linalg.norm(after - corner) / 2,
                  tolerance * np.sin(angle / 2) / (1 - np.cos(angle / 2)))
        radius = cut / np.tan(angle / 2)
        inward = (way_out - way_in) / np.linalg.norm(way_out - way_in)
        center = corner + inward * radius / np.cos(angle / 2)
        out = (corner - cut * way_in - center) / radius
        add_line(here, corner - cut * way_in)
        pieces.append((angle * radius,
                       lambda s, c=center, r=radius, x=out, y=way_in: c + r * (x * np.cos(s / r) + y * np.sin(s / r)),
                       lambda s, r=radius, x=out, y=way_in: y * np.cos(s / r) - x * np.sin(s / r),
                       lambda s, r=radius, x=out, y=way_in: -(x * np.cos(s / r) + y * np.sin(s / r)) / r))
        here = corner + cut * way_out
    add_line(here, points[-1])
    return pieces


def sample(pieces, count=GRID):
    """Places s along the path with position, direction and curvature vector; a joint of two pieces appears twice."""
    rows, start = [], 0.0
    for length, *parts in pieces:
        for s in np.linspace(0, length, count + 1):
            rows.append((start + s, *(part(s) for part in parts)))
        start += length
    return tuple(np.array(column) for column in zip(*rows))


def fastest(s, direction, curvature, v_max=V_MAX, a_max=A_MAX):
    """Largest squared path speed x at every place: one pass from the end, one from the start (the idea of TOPP-RA)."""
    ds = np.diff(s)

    def acceleration_range(i, x):
        """Path accelerations u that keep every joint within |direction * u + curvature * x| <= a_max."""
        d, bend = direction[i], curvature[i] * x
        moving = np.abs(d) > 1e-9
        if (np.abs(bend[~moving]) > a_max).any():
            return 1.0, -1.0                # no u is allowed
        middle, half = -bend[moving] / d[moving], a_max / np.abs(d[moving])
        return (middle - half).max(), (middle + half).min()

    highest = np.zeros(len(s))              # from here the path can still be finished
    for i in range(len(s) - 2, -1, -1):
        low, high = 0.0, (v_max / np.abs(direction[i]).max()) ** 2
        for step in range(30):              # the allowed values of x are an interval that starts at 0
            x = high if step == 0 else (low + high) / 2
            least, most = acceleration_range(i, x)
            if least <= most and x + 2 * ds[i] * least <= highest[i + 1]:
                low = x
                if step == 0:
                    break
            else:
                high = x
        highest[i] = low
    x = np.zeros(len(s))
    for i in range(len(s) - 1):
        x[i + 1] = min(highest[i + 1], x[i] + 2 * ds[i] * acceleration_range(i, x[i])[1])
    return x, highest


def travel_time(s, x):
    speed = np.sqrt(np.maximum(x, 0))
    moved = np.diff(s) > 0
    return float((2 * np.diff(s)[moved] / (speed[1:] + speed[:-1])[moved]).sum())


if __name__ == "__main__":
    legs = np.diff(WAYPOINTS, axis=0)
    print("stop at every corner (s)")
    print(f"  limits on the length of the arrow, as in period 20  {sum(trapezoid_time(np.linalg.norm(d), V_MAX, A_MAX) for d in legs):.2f}")
    print(f"  limits on every joint                               {sum(trapezoid_time(np.abs(d).max(), V_MAX, A_MAX) for d in legs):.2f}")
    print("round the corners, limits on every joint")
    print("  tolerance (rad)  time (s)  slowest at the corners (rad/s)")
    for tolerance in (0.01, 0.03, 0.1):
        s, position, direction, curvature = sample(round_path(WAYPOINTS, tolerance))
        x, _ = fastest(s, direction, curvature)
        slowest = []
        for corner in WAYPOINTS[1:-1]:
            near = np.linalg.norm(position - corner, axis=1) < 0.3
            slowest.append(np.sqrt(x[near].min()))
        print(f"  {tolerance:15.2f} {travel_time(s, x):9.2f}   " + "  ".join(f"{v:.2f}" for v in slowest))
