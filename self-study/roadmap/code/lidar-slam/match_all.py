"""Correlative scan matching: try every pose around the guess, coarse, then fine."""
import numpy as np

rng = np.random.default_rng(0)
CELL = 0.01      # m, cell of the score table
SPREAD = 0.1     # m, a wall is smeared this wide
# walls of a 6 m x 5 m room and of a box in it, as x0, y0, x1, y1
WALLS = np.array([(0, 0, 6, 0), (6, 0, 6, 5), (6, 5, 0, 5), (0, 5, 0, 0),
                  (4, 3, 5, 3), (5, 3, 5, 4), (5, 4, 4, 4), (4, 4, 4, 3)], float)


def scan(pose, rays=180):
    """Points a lidar at pose sees, in its own frame, with 1 cm of noise."""
    angle = np.arange(rays) * 2 * np.pi / rays
    dx, dy = np.cos(angle + pose[2])[:, None], np.sin(angle + pose[2])[:, None]
    x0, y0, x1, y1 = WALLS.T
    ex, ey, wx, wy = x1 - x0, y1 - y0, x0 - pose[0], y0 - pose[1]
    with np.errstate(divide="ignore", invalid="ignore"):
        cross = dx * ey - dy * ex
        far = (wx * ey - wy * ex) / cross      # along the ray
        part = (wx * dy - wy * dx) / cross     # along the wall
        far = np.where((far > 0) & (part >= 0) & (part <= 1), far, np.inf)
    r = far.min(axis=1) + rng.normal(0, 0.01, rays)
    return np.column_stack([r * np.cos(angle), r * np.sin(angle)])


def place(points, pose):
    c, s = np.cos(pose[2]), np.sin(pose[2])
    return points @ np.array([[c, s], [-s, c]]) + pose[:2]


def score_table(points):
    """Cell by cell exp(-d^2 / 2 s^2), d being the distance to the nearest point."""
    x, y = np.arange(-1, 7, CELL), np.arange(-1, 6, CELL)
    best = np.zeros((len(x), len(y)))
    for px, py in points:
        i = slice(*np.searchsorted(x, [px - 0.3, px + 0.3]))
        j = slice(*np.searchsorted(y, [py - 0.3, py + 0.3]))
        d2 = (x[i, None] - px) ** 2 + (y[None, j] - py) ** 2
        best[i, j] = np.maximum(best[i, j], np.exp(-d2 / (2 * SPREAD**2)))
    return best


def search(table, points, centre, reach, step, turn, turn_step):
    """Score every pose within reach (m) and turn (deg) of centre."""
    shift = np.linspace(-reach, reach, round(2 * reach / step) + 1)
    turns = np.radians(np.linspace(-turn, turn, round(2 * turn / turn_step) + 1))
    scores = np.empty((len(shift), len(shift), len(turns)))
    for k, a in enumerate(turns):
        p = place(points, (centre[0], centre[1], centre[2] + a))
        i = np.rint((p[:, 0, None] + shift + 1) / CELL).astype(int)
        j = np.rint((p[:, 1, None] + shift + 1) / CELL).astype(int)
        scores[:, :, k] = table[i[:, :, None], j[:, None, :]].mean(axis=0)
    u, v, k = np.unravel_index(scores.argmax(), scores.shape)
    pose = (centre[0] + shift[u], centre[1] + shift[v], centre[2] + turns[k])
    return pose, scores.max(), scores.size


def look_up(table, points, pose):
    i, j = np.rint((place(points, pose) + 1) / CELL).astype(int).T
    return table[i, j].mean()


def show(name, pose, score, tried):
    off = np.hypot(pose[0] - TRUE[0], pose[1] - TRUE[1]) * 100
    turn = abs(np.degrees(pose[2] - TRUE[2]))
    print(f"{name:7s} {tried:6d} poses  score {score:.3f}", end="  ")
    print(f"off {off:4.1f} cm {turn:4.1f} deg")


if __name__ == "__main__":
    BEFORE, TRUE = (2.0, 2.0, 0.0), (2.413, 2.092, np.radians(21.3))
    GUESS = (2.55, 1.95, np.radians(33))   # what the wheels say
    table = score_table(place(scan(BEFORE), BEFORE))
    points = scan(TRUE)
    show("guess", GUESS, look_up(table, points, GUESS), 1)
    coarse = search(table, points, GUESS, 0.25, 0.02, 20, 2)
    show("coarse", *coarse)
    show("fine", *search(table, points, coarse[0], 0.01, 0.01, 1, 0.2))
