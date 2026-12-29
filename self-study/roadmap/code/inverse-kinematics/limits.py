"""Joint limits in the step-by-step solver: clip, leave the joint out, start again somewhere else."""
import numpy as np

rng = np.random.default_rng(0)


def tip_and_jacobian(q, links):
    a = np.cumsum(q)
    dx, dy = links * np.cos(a), links * np.sin(a)
    J = np.array([-np.cumsum(dy[::-1])[::-1], np.cumsum(dx[::-1])[::-1]])
    return np.array([dx.sum(), dy.sum()]), J


def solve(target, q, links, low, high, leave_out=False, steps=100):
    """Damped steps (lambda 0.05, at most 0.2 m at a time) with the joints kept inside their limits."""
    for count in range(steps):
        p, J = tip_and_jacobian(q, links)
        e = target - p
        distance = np.linalg.norm(e)
        if distance < 1e-4:
            break
        e = e * min(1, 0.2 / distance)
        free = np.ones(len(q), dtype=bool)
        for _ in range(len(q)):
            used = J * free      # a column of zeros: this joint does not move
            dq = used.T @ np.linalg.solve(used @ used.T + 0.05**2 * np.eye(2), e)
            outside = free & ((q + dq > high) | (q + dq < low))
            if not leave_out or not outside.any() or outside[free].all():
                break
            free &= ~outside
        q = np.clip(q + dq, low, high)
    return q, distance, count


two = (np.array([0.4, 0.3]), np.deg2rad([-90, -150]), np.deg2rad([90, 150]))
target = np.array([0.1, 0.5])
for start in ([60, -60], [60, 60]):
    q, distance, count = solve(target, np.deg2rad(np.array(start, dtype=float)), *two)
    print(f"start {start}: joints at {np.rad2deg(q).round(1)} deg, "
          f"{1000 * distance:.1f} mm left after {count} steps")

three = (np.array([0.4, 0.3, 0.2]), np.deg2rad([-60, -120, -60]), np.deg2rad([60, 120, 60]))
print("targets reached out of 300 (all of them can be reached)")
for name, arm in (("two joints  ", two), ("three joints", three)):
    links, low, high = arm
    start = np.deg2rad(np.full(len(links), 20.0))
    targets = [tip_and_jacobian(rng.uniform(low, high), links)[0] for _ in range(300)]
    clip = [solve(t, start, *arm)[1] < 1e-4 for t in targets]
    out = [solve(t, start, *arm, leave_out=True)[1] < 1e-4 for t in targets]
    again = [ok or any(solve(t, rng.uniform(low, high), *arm)[1] < 1e-4 for _ in range(9))
             for t, ok in zip(targets, clip)]
    print(f"  {name}  clip {sum(clip)}, leave the joint out {sum(out)}, "
          f"clip and up to 9 more starts {sum(again)}")
