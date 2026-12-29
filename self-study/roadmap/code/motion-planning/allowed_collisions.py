"""Which pairs of links must be checked? The three-joint arm of the chapter 13 lab, with its base."""
import math
import random
from itertools import combinations

LENGTHS = (0.30, 0.25, 0.15)                             # upper arm, forearm, wrist link (m)
RADIUS = {"base": 0.04, "upper": 0.02, "fore": 0.018, "wrist": 0.016}
LIMITS = [math.radians(d) for d in (170, 150, 150)]      # each joint turns from -limit to +limit
JOINED = {("base", "upper"), ("upper", "fore"), ("fore", "wrist")}


def points(q):
    """Base, elbow, wrist joint and tip, seen from above."""
    x, y, heading, result = 0.0, 0.0, 0.0, [(0.0, 0.0)]
    for length, angle in zip(LENGTHS, q):
        heading += angle
        x, y = x + length * math.cos(heading), y + length * math.sin(heading)
        result.append((x, y))
    return result


def to_segment(p, a, b):
    """Distance from the point p to the segment a-b."""
    ab, ap = (b[0] - a[0], b[1] - a[1]), (p[0] - a[0], p[1] - a[1])
    square = ab[0] ** 2 + ab[1] ** 2
    t = min(1.0, max(0.0, (ap[0] * ab[0] + ap[1] * ab[1]) / square)) if square else 0.0
    return math.dist(p, (a[0] + t * ab[0], a[1] + t * ab[1]))


def side(a, b, p):
    return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])


def between(s, t):
    """Shortest distance between two segments: 0 where they cross, else from one of the four ends."""
    if side(*s, t[0]) * side(*s, t[1]) < 0 and side(*t, s[0]) * side(*t, s[1]) < 0:
        return 0.0
    return min(to_segment(s[0], *t), to_segment(s[1], *t), to_segment(t[0], *s), to_segment(t[1], *s))


def touching(q):
    """The pairs that touch at the pose q."""
    p = points(q)
    links = {"base": (p[0], p[0]), "upper": (p[0], p[1]), "fore": (p[1], p[2]), "wrist": (p[2], p[3])}
    return {(m, n) for m, n in combinations(links, 2) if between(links[m], links[n]) < RADIUS[m] + RADIUS[n]}


if __name__ == "__main__":
    for poses in (10, 100, 10_000):
        rng, count = random.Random(0), dict.fromkeys(combinations(RADIUS, 2), 0)
        for _ in range(poses):
            for pair in touching([rng.uniform(-limit, limit) for limit in LIMITS]):
                count[pair] += 1
        print(f"{poses} random poses")
        for pair, n in count.items():
            reason = "Adjacent" if pair in JOINED else "Never" if n == 0 else "Always" if n >= 0.95 * poses else None
            print(f"  {pair[0]:5}-{pair[1]:5} {100 * n / poses:6.2f}%  {'skip: ' + reason if reason else 'check'}")
