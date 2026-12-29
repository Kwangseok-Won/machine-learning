"""A target outside the ring: where the damped steps of section 3.6 end up."""
import numpy as np

UPPER, FORE = 0.4, 0.3
TARGET = np.array([0.9, 0.2])


def tip(q):
    a, b = q[0], q[0] + q[1]
    return np.array([UPPER * np.cos(a) + FORE * np.cos(b), UPPER * np.sin(a) + FORE * np.sin(b)])


def jacobian(q):
    x, y = tip(q)
    return np.array([[-y, -FORE * np.sin(q[0] + q[1])], [x, FORE * np.cos(q[0] + q[1])]])


def solve(damping, longest, budget=500):
    """Keep the closest pose. Stop after 30 steps without a 0.01 mm improvement."""
    q = np.deg2rad([0.0, 30.0])
    best, reference, last_gain, biggest = np.inf, np.inf, 0, 0.0
    for step in range(budget + 1):
        e = TARGET - tip(q)
        distance = np.linalg.norm(e)
        if distance < best:
            best, best_pose = distance, q.copy()
        if distance < 1e-4:
            return "reached", best_pose, best, distance, biggest
        if distance < reference - 1e-5:
            reference, last_gain = distance, step
        elif step - last_gain >= 30:
            return "no progress", best_pose, best, distance, biggest
        if step == budget:
            return "out of steps", best_pose, best, distance, biggest
        e = e * min(1, longest / distance)
        J = jacobian(q)
        dq = J.T @ np.linalg.solve(J @ J.T + damping**2 * np.eye(2), e)
        biggest = max(biggest, np.rad2deg(np.abs(dq).max()))
        q = q + dq


if __name__ == "__main__":
    closest = np.linalg.norm(TARGET) - UPPER - FORE
    print(f"the closest this arm can get: {1000 * closest:.1f} mm")
    print("lambda  longest e   after 5   max turn in 5   full run")
    for damping in (0.01, 0.05, 0.1, 0.2):
        for longest in (np.inf, 0.05):
            # Compare at a fixed step: rounding can change the later, unstable iterates.
            _, _, _, distance, biggest = solve(damping, longest, budget=5)
            reason, _, _, _, _ = solve(damping, longest)
            limit = "none" if longest == np.inf else f"{longest} m"
            print(
                f"{damping:<6}  {limit:9} {1000 * distance:6.1f} mm "
                f"{biggest:9.1f} deg   {reason}"
            )
