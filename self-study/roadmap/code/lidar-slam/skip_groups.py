"""Branch and bound: find the best shift without scoring every one."""
import numpy as np

rng = np.random.default_rng(0)
CELL, HALF = 0.05, 64    # m, cells: the window is 3.2 m to every side
TOP = 5                  # the largest groups are 32 x 32 shifts

# 200 points on the walls of a 10 m x 8 m room, and on a box in it
edge = rng.uniform(0, 1, (200, 1))
start = np.array([(0, 0), (10, 0), (10, 8), (0, 8), (6, 2), (7, 2), (7, 4), (6, 4)])
wall = rng.choice(8, 200, p=[0.23, 0.18, 0.23, 0.18, 0.04, 0.05, 0.04, 0.05])
after = np.where(wall % 4 == 3, wall - 3, wall + 1)
points = start[wall] * (1 - edge) + start[after] * edge
MOVED = np.array([37, -22])                 # cells the scan has to go back
scan = points - MOVED * CELL + rng.normal(0, 0.02, points.shape)

# occupancy of the map: high near a wall, 6 m of margin around it
axis = (np.arange(520) + 0.5) * CELL - 8
d2 = np.full((520, 520), 9.0)
for x, y in points:
    d2 = np.minimum(d2, (axis[:, None] - x) ** 2 + (axis[None, :] - y) ** 2)
grids = [0.1 + 0.8 * np.exp(-d2 / (2 * 0.07**2))]
for h in range(TOP):                         # largest value of 2^h x 2^h cells
    g, w = grids[-1], 2**h
    g = np.maximum(g, np.roll(g, -w, axis=0))
    grids.append(np.maximum(g, np.roll(g, -w, axis=1)))


def score(cell, i, j, h=0):
    """Score of shift (i, j); with h > 0 a bound for the group that starts there."""
    return grids[h][cell[:, 0] + i, cell[:, 1] + j].mean()


def branch_and_bound(cell):
    best, answer, scored = 0.55, None, 0     # a match below 0.55 is not wanted
    starts = range(-HALF, HALF, 2**TOP)
    stack = [(score(cell, i, j, TOP), i, j, TOP) for i in starts for j in starts]
    scored += len(stack)
    stack.sort()
    while stack:
        bound, i, j, h = stack.pop()
        if bound <= best:
            continue                         # nothing in this group can win
        if h == 0:
            best, answer = bound, (i, j)
            continue
        w = 2 ** (h - 1)
        parts = [(score(cell, a, b, h - 1), a, b, h - 1)
                 for a in (i, i + w) for b in (j, j + w)]
        scored += 4
        stack += sorted(parts)               # the most promising part comes next
    return answer, best, scored


print("stray      skipping groups                    one by one")
for stray in (0.0, 0.2, 0.4):
    lost = rng.random(len(scan)) < stray     # these hit people and furniture
    seen = np.where(lost[:, None], rng.uniform(0, 8, scan.shape), scan)
    cell = np.floor((seen + 8) / CELL).astype(int)
    shift, best, scored = branch_and_bound(cell)
    every = {(i, j): score(cell, i, j)
             for i in range(-HALF, HALF) for j in range(-HALF, HALF)}
    top = max(every, key=every.get)
    print(f"{stray:8.0%}   {shift} {best:.3f} {scored:6d} scored"
          f"   {top} {every[top]:.3f} {len(every)} scored")
