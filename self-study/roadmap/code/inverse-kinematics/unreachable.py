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


def solve(damping, longest):
    """Stop at 0.1 mm, or when 30 steps in a row brought nothing better. Returns the reason first."""
    q, best, best_step, biggest = np.deg2rad([0.0, 30.0]), np.inf, 0, 0.0
    for step in range(500):
        e = TARGET - tip(q)
        distance = np.linalg.norm(e)
        if distance < 1e-4:
            return "reached", step, best, distance, biggest
        if distance < best - 1e-5:
            best, best_step = distance, step
        elif step - best_step >= 30:
            return "no progress", step, best, distance, biggest
        e = e * min(1, longest / distance)
        J = jacobian(q)
        dq = J.T @ np.linalg.solve(J @ J.T + damping**2 * np.eye(2), e)
        biggest = max(biggest, np.rad2deg(np.abs(dq).max()))
        q = q + dq
    return "out of steps", step, best, distance, biggest


print(f"the closest this arm can get: {1000 * (np.linalg.norm(TARGET) - UPPER - FORE):.1f} mm")
print("lambda  longest e   best   end   biggest turn")
for damping in (0.01, 0.05, 0.1, 0.2):
    for longest in (np.inf, 0.05):
        reason, step, best, distance, biggest = solve(damping, longest)
        limit = "none" if longest == np.inf else f"{longest} m"
        print(f"{damping:<6}  {limit:9} {1000 * best:6.1f} {1000 * distance:6.1f} mm "
              f"{biggest:6.0f} deg   {reason}, step {step}")
