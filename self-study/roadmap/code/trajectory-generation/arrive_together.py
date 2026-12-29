"""The first leg of the plan of period 20: every joint on its own, then all joints waiting for the slowest one."""
import numpy as np

LENGTHS, RADII = (0.30, 0.25, 0.15), (0.020, 0.018, 0.016)              # the three links (m)
PILLARS = [(0.40, 0.12, 0.045), (0.12, 0.40, 0.045), (0.42, -0.24, 0.045)]    # x, y, radius (m)
FROM, TO = np.deg2rad([-70.0, 25.0, 35.0]), np.deg2rad([-23.79, -68.73, 37.18])
V_MAX, A_MAX = 1.0, 2.0                                                 # rad/s, rad/s^2


def trapezoid(distance, v_max, a_max):
    """(time it takes, function time -> distance covered), as in time_parameterization.py of period 19."""
    speed = min(v_max, np.sqrt(a_max * distance))
    ramp, total = speed / a_max, distance / speed + speed / a_max

    def covered(t):
        t = np.clip(t, 0, total)
        return np.where(t < ramp, a_max * t**2 / 2,
                        np.where(t > total - ramp, distance - a_max * (total - t)**2 / 2, speed * (t - ramp / 2)))
    return total, covered


def clearance(q):
    """Smallest distance (m) between a link and a pillar at the pose q. All of them stand upright, so the top view is enough."""
    joint, heading, smallest = np.zeros(2), 0.0, np.inf
    for length, radius, angle in zip(LENGTHS, RADII, q):
        heading += angle
        link = length * np.array([np.cos(heading), np.sin(heading)])
        for x, y, pillar in PILLARS:
            to_pillar = np.array([x, y]) - joint
            t = np.clip(to_pillar @ link / (link @ link), 0, 1)
            smallest = min(smallest, np.linalg.norm(to_pillar - t * link) - radius - pillar)
        joint = joint + link
    return smallest


def apart(t):
    """Every joint moves as fast as it can and stops when it has arrived."""
    return FROM + np.sign(TO - FROM) * [trapezoid(abs(d), V_MAX, A_MAX)[1](t) for d in TO - FROM]


def together(t):
    """All joints have covered the same share of their way at every moment."""
    longest = np.abs(TO - FROM).max()
    return FROM + (TO - FROM) * trapezoid(longest, V_MAX, A_MAX)[1](t) / longest


if __name__ == "__main__":
    for name, d in zip(("shoulder", "elbow", "wrist"), TO - FROM):
        print(f"{name:8} turns {np.rad2deg(d):6.1f} deg, alone in {trapezoid(abs(d), V_MAX, A_MAX)[0]:.2f} s")
    times = np.linspace(0, trapezoid(np.abs(TO - FROM).max(), V_MAX, A_MAX)[0], 1001)
    for name, pose in (("apart", apart), ("together", together)):
        gaps = [clearance(pose(t)) for t in times]
        i = int(np.argmin(gaps))
        print(f"{name:8} smallest distance to a pillar {gaps[i] * 1000:6.1f} mm at {times[i]:.2f} s")
