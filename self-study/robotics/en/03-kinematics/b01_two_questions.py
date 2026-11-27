# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c03/b01_two_questions.py
import numpy as np

UPPER_ARM, FOREARM = 0.4, 0.3          # link lengths (m)


def tip(shoulder: float, elbow: float) -> np.ndarray:
    """Joint angles (rad) -> tip position. Section 3.2 derives this formula."""
    return np.array([UPPER_ARM * np.cos(shoulder) + FOREARM * np.cos(shoulder + elbow),
                     UPPER_ARM * np.sin(shoulder) + FOREARM * np.sin(shoulder + elbow)])


# Question 1: if we turn the joints this much, where is the tip? -> one calculation
print("shoulder 30 deg, elbow 45 deg -> tip", np.round(tip(np.deg2rad(30), np.deg2rad(45)), 3))

# Question 2: how do we put the tip at (0.5, 0.3)? -> try every combination in 1-degree steps
target = np.array([0.5, 0.3])
angles = np.deg2rad(np.arange(-180, 180))
solutions = [(a, b) for a in angles for b in angles if np.linalg.norm(tip(a, b) - target) < 0.005]
print("combinations tried:", len(angles) ** 2, "/ combinations within 5mm:", len(solutions))
for name, condition in [("elbow +", lambda b: b > 0), ("elbow -", lambda b: b < 0)]:
    group = np.rad2deg([(a, b) for a, b in solutions if condition(b)])
    print(f"{name} side: {len(group)} solutions, mean: shoulder {group[:, 0].mean():.1f} deg, elbow {group[:, 1].mean():.1f} deg")
