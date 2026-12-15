# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c13/%EB%91%90%EB%A7%81%ED%81%AC.py (the same file as chapter 3's and chapter 10's; this rewrite is ../03-kinematics/two_link.py line for line)
"""Two-link planar arm: forward kinematics (section 3.2), inverse kinematics
(section 3.4) and the Jacobian, collected in one place. Angles are in rad."""
import numpy as np

UPPER_ARM, FOREARM = 0.4, 0.3          # link lengths (m)


def arm_points(q) -> np.ndarray:
    """Joint angles q = [shoulder, elbow] -> base, elbow and tip points (3x2)."""
    elbow_position = UPPER_ARM * np.array([np.cos(q[0]), np.sin(q[0])])
    tip_position = elbow_position + FOREARM * np.array([np.cos(q[0] + q[1]), np.sin(q[0] + q[1])])
    return np.array([[0.0, 0.0], elbow_position, tip_position])


def forward_kinematics2(q) -> np.ndarray:
    """Joint angles -> tip position."""
    return arm_points(q)[2]


def inverse_kinematics2(target) -> list[np.ndarray]:
    """Tip target -> list of possible joint angles (0 to 2). Analytic solution of section 3.4."""
    x, y = target
    c2 = (x**2 + y**2 - UPPER_ARM**2 - FOREARM**2) / (2 * UPPER_ARM * FOREARM)
    if abs(c2) > 1:
        return []
    angle = np.arccos(c2)
    solutions = []
    for elbow in ([angle] if np.isclose(abs(c2), 1) else [-angle, angle]):
        shoulder = np.arctan2(y, x) - np.arctan2(FOREARM * np.sin(elbow), UPPER_ARM + FOREARM * np.cos(elbow))
        solutions.append(np.array([(shoulder + np.pi) % (2 * np.pi) - np.pi, elbow]))
    return solutions


def jacobian2(q) -> np.ndarray:
    """2x2 Jacobian. Column i is 'the tip velocity when only joint i turns at 1 rad/s'."""
    s1, c1 = np.sin(q[0]), np.cos(q[0])
    s12, c12 = np.sin(q[0] + q[1]), np.cos(q[0] + q[1])
    return np.array([[-UPPER_ARM * s1 - FOREARM * s12, -FOREARM * s12],
                     [UPPER_ARM * c1 + FOREARM * c12, FOREARM * c12]])
