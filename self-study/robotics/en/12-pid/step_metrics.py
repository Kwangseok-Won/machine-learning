# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c12/%EA%B3%84%EB%8B%A8%EC%A7%80%ED%91%9C.py
"""Chapter 12: compute the four metrics of a step response directly from a log."""
import numpy as np


def step_metrics(times: np.ndarray, values: np.ndarray, start: float, goal: float,
                 band: float = 0.02) -> dict[str, float]:
    """Return the rise time (10% -> 90%), overshoot (%), settling time (±2% band) and steady-state error.

    The error is goal - value, and the steady-state error is the mean over the last 10% of the log.
    A metric is nan if the response did not settle or did not reach 90%.
    """
    change = goal - start
    progress = (values - start) / change              # starts at 0, and 1 is the goal
    metrics = {"rise": np.nan, "overshoot": max(progress.max() - 1, 0.0) * 100, "settle": np.nan}
    if (progress >= 0.9).any():
        metrics["rise"] = times[np.argmax(progress >= 0.9)] - times[np.argmax(progress >= 0.1)]
    outside = np.abs(progress - 1) > band
    if not outside[-1]:                               # settled only if the last sample is inside the band
        metrics["settle"] = times[np.flatnonzero(outside)[-1] + 1] if outside.any() else times[0]
    metrics["error"] = float(np.mean(goal - values[-max(len(values) // 10, 1):]))
    return metrics


def metrics_text(metrics: dict[str, float]) -> str:
    """One line in degrees, handy for putting in a table."""
    def seconds_text(x: float) -> str:
        return "   -   " if np.isnan(x) else f"{x:5.2f} s"
    return (f"rise {seconds_text(metrics['rise'])}  overshoot {metrics['overshoot']:5.1f}%  "
            f"settling {seconds_text(metrics['settle'])}  steady-state error {np.rad2deg(metrics['error']) + 0.0:6.2f} deg")
