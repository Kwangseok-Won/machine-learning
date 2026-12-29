"""How many samples does RRT-Connect need when the only way through is a narrow gap?"""
import math
import random

START, GOAL = (2.0, 3.0), (8.0, 3.0)      # a point robot in a 10 m x 10 m room
WALL, GAP_CENTER = (4.5, 5.5), 7.0        # the wall fills x = 4.5 to 5.5, with one gap around y = 7
STEP, RESOLUTION, LIMIT = 0.5, 0.02, 2000


def free(p, q, gap):
    """Look at points every 2 cm between p and q: none may be in the wall."""
    count = math.ceil(math.dist(p, q) / RESOLUTION) + 1
    for k in range(count + 1):
        x = p[0] + (q[0] - p[0]) * k / count
        y = p[1] + (q[1] - p[1]) * k / count
        if WALL[0] <= x <= WALL[1] and abs(y - GAP_CENTER) >= gap / 2:
            return False
    return True


def grow(tree, target, gap):
    near = min(tree, key=lambda p: math.dist(p, target))
    distance = math.dist(near, target)
    share = min(1.0, STEP / distance) if distance else 1.0
    new = tuple(a + (b - a) * share for a, b in zip(near, target))
    if not free(near, new, gap):
        return "trapped"
    tree.append(new)
    return "reached" if share == 1.0 else "advanced"


def samples_needed(gap, rng):
    """The number of samples until the two trees meet, or None when the limit comes first."""
    a, b = [START], [GOAL]
    for n in range(1, LIMIT + 1):
        if grow(a, (rng.uniform(0, 10), rng.uniform(0, 10)), gap) != "trapped":
            meet = a[-1]
            while (state := grow(b, meet, gap)) == "advanced":
                pass
            if state == "reached":
                return n
        a, b = b, a
    return None


if __name__ == "__main__":
    print(f"20 seeds for each gap, at most {LIMIT} samples each")
    for gap in (2.0, 1.0, 0.5, 0.25, 0.1, 0.0):
        results = [samples_needed(gap, random.Random(seed)) for seed in range(20)]
        found = sorted(n for n in results if n)
        tenth = f"the 10th fastest after {found[9]} samples" if len(found) >= 10 else "no way through"
        print(f"gap {gap:4.2f} m: found in {len(found):2d} of 20 runs, {tenth}")
