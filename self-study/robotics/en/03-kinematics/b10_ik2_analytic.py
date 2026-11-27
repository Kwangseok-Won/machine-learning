# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c03/b10_ik2_analytic.py
import numpy as np

UPPER_ARM, FOREARM = 0.4, 0.3


def tip(shoulder: float, elbow: float) -> np.ndarray:
    return np.array([UPPER_ARM * np.cos(shoulder) + FOREARM * np.cos(shoulder + elbow),
                     UPPER_ARM * np.sin(shoulder) + FOREARM * np.sin(shoulder + elbow)])


def inverse_kinematics2(x: float, y: float) -> list[tuple[float, float]]:
    """Tip target (x, y) -> list of possible (shoulder, elbow) angles (rad). There can be 0, 1 or 2."""
    c2 = (x**2 + y**2 - UPPER_ARM**2 - FOREARM**2) / (2 * UPPER_ARM * FOREARM)    # law of cosines
    if abs(c2) > 1:
        return []                                                       # out of reach
    angle = np.arccos(c2)
    elbows = [angle] if np.isclose(abs(c2), 1) else [-angle, angle]    # fully stretched or folded: one answer
    solutions = []
    for elbow in elbows:
        shoulder = np.arctan2(y, x) - np.arctan2(FOREARM * np.sin(elbow), UPPER_ARM + FOREARM * np.cos(elbow))
        shoulder = (shoulder + np.pi) % (2 * np.pi) - np.pi            # wrap to -180..180 deg
        solutions.append((shoulder, elbow))
    return solutions


for target in [(0.5, 0.3), (0.7, 0.0), (0.8, 0.2), (0.05, 0.0)]:
    solutions = inverse_kinematics2(*target)
    print(f"target {target}: {len(solutions)} solutions")
    for shoulder, elbow in solutions:
        check_error = np.linalg.norm(tip(shoulder, elbow) - target)
        print(f"   shoulder {round(np.rad2deg(shoulder), 1) + 0.0:6.1f} deg, elbow {round(np.rad2deg(elbow), 1) + 0.0:6.1f} deg (check error {check_error:.1e}m)")
