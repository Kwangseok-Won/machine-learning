"""Score one scan at three guesses: plain product, chapter 11's rule, AMCL's rule."""
import numpy as np

rng = np.random.default_rng(0)
ROOM = (10.0, 8.0)      # m, an empty room with four walls
TRUE = (3.0, 2.0, 0.0)  # x, y, heading
RANGE_MAX = 10.0
SIGMA = 0.2             # AMCL's sigma_hit
Z_HIT, Z_RAND = 0.5, 0.5


def ranges(pose, angles):
    """Distance to the first wall along every ray."""
    x, y, heading = pose
    c, s = np.cos(heading + angles), np.sin(heading + angles)
    with np.errstate(divide="ignore"):
        to_x = np.where(c > 0, (ROOM[0] - x) / c, -x / c)
        to_y = np.where(s > 0, (ROOM[1] - y) / s, -y / s)
    return np.minimum(to_x, to_y)


def wall_distance(pose, scan, angles):
    """How far every ray would end from the nearest wall, seen from pose."""
    x = pose[0] + scan * np.cos(pose[2] + angles)
    y = pose[1] + scan * np.sin(pose[2] + angles)
    return np.min(np.abs([x, ROOM[0] - x, y, ROOM[1] - y]), axis=0)


angles = np.linspace(0, 2 * np.pi, 60, endpoint=False)
scan = ranges(TRUE, angles) + rng.normal(0, 0.02, 60)
scan[:6] = 1.5          # six rays end on a person who is not on the map

print("guess                plain product   chapter 11    AMCL")
guesses = {
    "true pose": TRUE,
    "0.3 m beside": (3.3, 2.0, 0.0),
    "other end": (7.0, 6.0, 0.0),
}
for name, pose in guesses.items():
    d = wall_distance(pose, scan, angles)
    hit = np.exp(-(d**2) / (2 * SIGMA**2))
    plain = hit.prod()
    cut = np.minimum(d[::4], 0.5)  # chapter 11: 15 rays, cut at 0.5 m
    chapter = np.exp(-0.5 * (cut / 0.3) ** 2).prod()
    amcl = 1 + ((Z_HIT * hit + Z_RAND / RANGE_MAX) ** 3).sum()
    print(f"{name:18s} {plain:14.1e} {chapter:12.1e} {amcl:7.2f}")
