"""Hybrid-A*: search over (x, y, heading) for a car that cannot turn on the spot. Forward driving only."""
import heapq
import math

CELL, BINS = 0.25, 72                     # m, and 72 headings of 5 degrees each
RADIUS, ARC = 1.5, 0.5                    # smallest turning radius and length of one move (m)
SIZE = 10.0                               # the yard is 10 m x 10 m; the walls are already inflated
WALLS = [(4.0, 0.0, 4.5, 6.5), (6.5, 3.5, 7.0, 10.0)]       # x from, y from, x to, y to (m)
START, GOAL = (1.5, 1.5, math.pi / 2), (8.5, 8.5, math.pi / 2)


def free(x, y):
    return 0 <= x < SIZE and 0 <= y < SIZE and not any(a <= x <= c and b <= y <= d for a, b, c, d in WALLS)


def drive(state, curvature):
    """Follow one arc of length ARC. Returns the end state, or None if the arc leaves the free space."""
    x, y, heading = state
    for _ in range(10):
        ds = ARC / 10
        x += ds * math.cos(heading + curvature * ds / 2)
        y += ds * math.sin(heading + curvature * ds / 2)
        heading += curvature * ds
        if not free(x, y):
            return None
    return x, y, heading % (2 * math.pi)


def cell(state):
    """Only for asking 'have we been here': the state itself keeps its exact coordinates."""
    return int(state[0] / CELL), int(state[1] / CELL), round(state[2] / (2 * math.pi) * BINS) % BINS


def grid_distance():
    """Distance to the goal around the walls for every cell, without any heading: the guess h."""
    start = int(GOAL[0] / CELL), int(GOAL[1] / CELL)
    best, heap = {start: 0.0}, [(0.0, start)]
    while heap:
        d, (i, j) = heapq.heappop(heap)
        if d > best[i, j]:
            continue
        for di, dj in ((0, 1), (1, 0), (0, -1), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)):
            near, new = (i + di, j + dj), d + CELL * math.hypot(di, dj)
            if free((near[0] + 0.5) * CELL, (near[1] + 0.5) * CELL) and new < best.get(near, math.inf):
                best[near] = new
                heapq.heappush(heap, (new, near))
    return best


def arrived(state):
    turn = (state[2] - GOAL[2] + math.pi) % (2 * math.pi) - math.pi
    return math.dist(state[:2], GOAL[:2]) < 0.3 and abs(turn) < math.radians(15)


def plan(use_guess=True):
    h = grid_distance()
    guess = (lambda s: h.get(cell(s)[:2], math.inf)) if use_guess else (lambda s: 0.0)
    heap, parent, expanded = [(guess(START), 0.0, START)], {START: None}, set()
    while heap:
        _, g, state = heapq.heappop(heap)
        if cell(state) in expanded:
            continue
        expanded.add(cell(state))
        if arrived(state):
            path = [state]
            while parent[path[-1]]:
                path.append(parent[path[-1]])
            return path[::-1], g, len(expanded)
        for curvature in (1 / RADIUS, 0.0, -1 / RADIUS):               # left, straight, right
            new = drive(state, curvature)
            if new and cell(new) not in expanded:
                parent[new] = state
                heapq.heappush(heap, (g + ARC + guess(new), g + ARC, new))
    return None, math.inf, len(expanded)


if __name__ == "__main__":
    all_states = int(SIZE / CELL) ** 2 * BINS
    print(f"states (x, y, heading): {all_states}")
    for name, use_guess in (("Dijkstra (h = 0)", False), ("Hybrid-A*", True)):
        path, length, expanded = plan(use_guess)
        print(f"{name:17} expanded {expanded:6d}, path {length:.1f} m in {len(path) - 1} moves")
    print(f"grid distance without turning radius: {grid_distance()[int(START[0] / CELL), int(START[1] / CELL)]:.1f} m")
    print("a few states:", ", ".join(f"({x:.2f}, {y:.2f}, {math.degrees(a):.0f} deg)" for x, y, a in path[::12]))
