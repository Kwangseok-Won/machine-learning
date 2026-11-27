# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c03/b22_redundant.py
import numpy as np

LINK_LENGTHS = np.array([0.4, 0.3, 0.2])    # three-link planar arm: 3 joints, matching only the tip position (2 numbers)


def tip(q: np.ndarray) -> np.ndarray:
    cumulative = np.cumsum(q)                  # direction of each link seen from the base
    return np.array([LINK_LENGTHS @ np.cos(cumulative), LINK_LENGTHS @ np.sin(cumulative)])


def jacobian3(q: np.ndarray) -> np.ndarray:
    cumulative = np.cumsum(q)
    J = np.zeros((2, 3))  # noqa: N806
    for i in range(3):                         # joint i turns every link after it
        J[0, i] = -(LINK_LENGTHS[i:] @ np.sin(cumulative[i:]))
        J[1, i] = LINK_LENGTHS[i:] @ np.cos(cumulative[i:])
    return J


target = np.array([0.5, 0.3])
print("same target, different start -> different answer")
for start_deg in [(0, 30, 30), (90, -60, -60), (-30, 90, 60)]:
    q = np.deg2rad(start_deg)
    for _ in range(100):
        q = q + np.linalg.pinv(jacobian3(q)) @ (target - tip(q))
    print(f"  start {start_deg} -> joints {np.round(np.rad2deg(q), 1) + 0.0} deg, tip {np.round(tip(q), 4) + 0.0}")

# Null-space motion: keep the tip where it is and move only the joints
print("move only the joints while holding the tip")
for step in range(301):
    if step % 100 == 0:
        print(f"  step {step:3d}: joints {np.round(np.rad2deg(q), 1) + 0.0} deg, tip {np.round(tip(q), 4) + 0.0}")
    J = jacobian3(q)
    null_space = np.eye(3) - np.linalg.pinv(J) @ J    # keeps only joint velocities that do not move the tip
    q = q + null_space @ np.array([0.0, 0.0, 0.002])  # we want to turn the wrist (third joint) a little at a time
    q = q + np.linalg.pinv(jacobian3(q)) @ (target - tip(q))   # fix the small error that builds up right away
