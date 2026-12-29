"""A sensor falls silent or reports a wrong value at 20 s. How wrong is the filter?"""
import numpy as np

DT, RUNS = 0.1, 20
TIMES = np.arange(0, 40, DT)
SPEED = np.where(TIMES < 25, 0.5, 0.0)  # drives, stops at 25 s
POSITION = np.cumsum(SPEED) * DT
F = np.array([[1, DT], [0, 1]])
Q = 0.1 * np.array([[DT**4 / 4, DT**3 / 2], [DT**3 / 2, DT**2]])  # the model of session 3
WHEEL_SIGMA, LANDMARK_SIGMA = 0.05, 0.1  # m/s ten times a second, m twice a second


def run(fault: str, gate: float, seed: int) -> tuple[np.ndarray, np.ndarray, list]:
    """Return the position errors, the stated sigmas and the NIS of the landmark measurements."""
    rng = np.random.default_rng(seed)
    x, P = np.array([0.0, 0.0]), np.diag([0.1**2, 1.0])
    errors, sigmas, nis = [], [], []
    for k, t in enumerate(TIMES):
        x, P = F @ x, F @ P @ F.T + Q
        broken = t >= 20
        if not broken or fault != "wheels frozen":
            wheel = SPEED[k] + rng.normal(0, WHEEL_SIGMA)  # frozen: the last value comes again and again
        landmark = POSITION[k] + rng.normal(0, LANDMARK_SIGMA)
        if broken and fault == "landmark moved":
            landmark += 0.5
        measured = []
        if not (broken and fault == "both silent"):
            measured.append((1, wheel, WHEEL_SIGMA**2))
        if k % 5 == 0 and not (broken and fault in ("landmark silent", "both silent")):
            measured.append((0, landmark, LANDMARK_SIGMA**2))
        for i, z, R in measured:
            S, innovation = P[i, i] + R, z - x[i]
            if i == 0:
                nis.append((t, innovation**2 / S))
                if abs(innovation) > gate * np.sqrt(S):
                    continue  # too far from what the filter expects: thrown away
            K = P[:, i] / S
            x, P = x + K * innovation, P - np.outer(K, P[i])
        errors.append(x[0] - POSITION[k])
        sigmas.append(np.sqrt(P[0, 0]))
    return np.array(errors), np.array(sigmas), nis


if __name__ == "__main__":
    print("from 20 s on           | error at 40 s | sigma stated | NIS 20..22 s | NIS 30..40 s")
    for fault, gate in (("nothing", np.inf), ("landmark silent", np.inf), ("both silent", np.inf),
                        ("landmark moved", np.inf), ("landmark moved", 3), ("wheels frozen", np.inf)):
        results = [run(fault, gate, seed) for seed in range(RUNS)]
        error = np.sqrt(np.mean([errors[-1] ** 2 for errors, _, _ in results]))
        cells = []
        for start, end in ((20, 22), (30, 40)):
            seen = [value for _, _, nis in results for t, value in nis if start <= t < end]
            cells.append(f"{np.mean(seen):12.1f}" if seen else f"{'-':>12s}")
        name = fault + (", gate 3" if np.isfinite(gate) else "")
        print(f"{name:22s} | {error:11.2f} m | {results[0][1][-1]:10.2f} m | {' | '.join(cells)}")
