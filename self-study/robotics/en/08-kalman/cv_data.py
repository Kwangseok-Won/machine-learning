# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c08/%EB%93%B1%EC%86%8D%EB%8D%B0%EC%9D%B4%ED%84%B0.py
"""Section 8.4: a robot running along a straight line and a 10 Hz position sensor (noise 0.1 m)."""
import numpy as np

DT = 0.1
TIMES = np.arange(0, 30, DT)
TRUE_VELOCITY = 0.5 + 0.3 * np.sin(0.5 * TIMES)                       # m/s
TRUE_POSITION = (0.5 * TIMES - 0.6 * np.cos(0.5 * TIMES) + 0.6)         # the integral of the velocity (m)
MEASUREMENTS = TRUE_POSITION + np.random.default_rng(1).normal(0, 0.1, len(TIMES))


def constant_velocity_model(q: float) -> tuple[np.ndarray, np.ndarray]:
    """F for the state [position, velocity], and Q for an acceleration that changes at random with strength q."""
    F = np.array([[1, DT], [0, 1]])
    Q = q * np.array([[DT**4 / 4, DT**3 / 2], [DT**3 / 2, DT**2]])
    return F, Q
