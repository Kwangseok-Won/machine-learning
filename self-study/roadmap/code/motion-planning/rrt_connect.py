"""Grow one tree (RRT) or two trees (RRT-Connect) for the two-link arm of chapter 13."""
import numpy as np

UPPER_ARM, FOREARM, LINK_RADIUS = 0.4, 0.3, 0.02                    # m
OBSTACLES = [(0.45, 0.30, 0.10), (-0.20, 0.45, 0.10), (0.10, -0.45, 0.12)]   # x, y, radius (m)
START, GOAL = np.deg2rad([-20.0, 40.0]), np.deg2rad([85.0, 30.0])   # shoulder, elbow (rad)
STEP, RESOLUTION = 0.2, 0.02                                        # rad
poses_checked = 0


def hits(poses):
    """True if the arm overlaps an obstacle at any of the poses (n x 2)."""
    global poses_checked
    poses_checked += len(poses)
    elbow = UPPER_ARM * np.stack([np.cos(poses[:, 0]), np.sin(poses[:, 0])], axis=1)
    total = poses.sum(axis=1)
    tip = elbow + FOREARM * np.stack([np.cos(total), np.sin(total)], axis=1)
    for x, y, radius in OBSTACLES:
        for a, b in ((np.zeros_like(elbow), elbow), (elbow, tip)):
            ab, ap = b - a, np.array([x, y]) - a
            t = np.clip((ap * ab).sum(axis=1) / (ab * ab).sum(axis=1), 0, 1)
            gap = np.linalg.norm(ap - t[:, None] * ab, axis=1) - radius - LINK_RADIUS
            if (gap < 0).any():
                return True
    return False


def free(a, b, *, length=None):
    # A full step has length STEP. Rounded endpoints can lose an interval.
    if length is None:
        length = np.linalg.norm(b - a)
    # Keep the spacing strictly below RESOLUTION, even for exact multiples.
    intervals = int(np.floor(length / RESOLUTION)) + 1
    count = intervals + 1  # include both endpoints
    return not hits(a + np.linspace(0, 1, count)[:, None] * (b - a))


def grow(points, parents, target):
    """One step from the nearest tree point toward the target: 'trapped', 'advanced' or 'reached'."""
    distance = np.linalg.norm(np.array(points) - target, axis=1)
    i = int(distance.argmin())
    new = target if distance[i] <= STEP else points[i] + (target - points[i]) / distance[i] * STEP
    if not free(points[i], new, length=min(distance[i], STEP)):
        return "trapped"
    points.append(new)
    parents.append(i)
    return "reached" if distance[i] <= STEP else "advanced"


def branch(points, parents):
    """From the last point of a tree back to its root."""
    path, i = [], len(points) - 1
    while i is not None:
        path.append(points[i])
        i = parents[i]
    return path


def rrt(rng, max_samples=5000):
    points, parents = [START], [None]
    for n in range(1, max_samples + 1):
        sample = GOAL if rng.random() < 0.1 else rng.uniform(-np.pi, np.pi, 2)
        if grow(points, parents, sample) != "trapped" and np.linalg.norm(points[-1] - GOAL) <= STEP \
                and free(points[-1], GOAL):
            return n, [points], branch(points, parents)[::-1] + [GOAL]


def rrt_connect(rng, max_samples=5000):
    a, b = ([START], [None]), ([GOAL], [None])
    for n in range(1, max_samples + 1):
        if grow(*a, rng.uniform(-np.pi, np.pi, 2)) != "trapped":
            meet = a[0][-1]
            while (state := grow(*b, meet)) == "advanced":          # connect: keep going until something stops it
                pass
            if state == "reached":
                path = branch(*a)[::-1] + branch(*b)[1:]
                return n, [a[0], b[0]], path if path[0] is START else path[::-1]
        a, b = b, a                                                 # the other tree takes the next sample


if __name__ == "__main__":
    print("20 seeds      samples  tree points  poses checked  path length (rad)")
    for name, planner in (("RRT", rrt), ("RRT-Connect", rrt_connect)):
        rows = []
        for seed in range(20):
            poses_checked = 0
            n, trees, path = planner(np.random.default_rng(seed))
            length = np.linalg.norm(np.diff(path, axis=0), axis=1).sum()
            rows.append((n, sum(len(t) for t in trees), poses_checked, length))
        mean = np.mean(rows, axis=0)
        print(f"{name:12} {mean[0]:8.1f} {mean[1]:12.1f} {mean[2]:14.0f}"
              f"  {mean[3]:.2f} ({min(r[3] for r in rows):.2f} to {max(r[3] for r in rows):.2f})")
