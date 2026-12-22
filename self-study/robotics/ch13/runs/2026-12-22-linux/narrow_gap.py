"""Why does the summed potential block a 0.30 m gap that the nearest-wall potential passes? And how much does y tremble?

On the center line the wall points nearest to the robot are the two corners (1.4, 1 +- w/2) of the gap. One corner pushes
back with eta (1/d - 1/d0) / d^2 (1.4 - x) / d. With the nearest wall only one corner counts; in the sum both do, so the
push back doubles and the two sideways parts cancel. Prints the largest push minus pull for both cases and the width at
which it becomes 0, then the walk of potential_field.py (nearest wall) through gaps of several widths."""

import numpy as np
import potential_field as field
import u_wall_scene as scene
from pointbot import limit_speed
from scipy.optimize import brentq

FACE = 1.4                        # m. The left face of the wall with the gap
ETA, D0 = field.REPULSIVE_GAIN, field.REPULSIVE_RANGE


def excess(width: float, corners: int) -> tuple[float, float]:
    """The largest (push back - pull) on the center line in front of the gap, and the x where it is."""
    x = np.linspace(0.9, FACE, 200001)
    d = np.hypot(FACE - x, width / 2)
    push = np.where(d < D0, ETA * (1 / d - 1 / D0) / d**2 * (FACE - x) / d, 0.0)
    value = corners * push - (scene.GOAL[0] - x)
    k = int(np.argmax(value))
    return float(value[k]), float(x[k])


def walk(width: float, start: tuple[float, float], steps: int = 6000) -> np.ndarray:
    """The descent of b08_potential.py (0.01 s, at most 0.5 m/s) past a wall with a gap."""
    scene.WALLS = np.array([[FACE, 1.5, -1, 1 - width / 2], [FACE, 1.5, 1 + width / 2, 3]])
    path = [np.array(start, dtype=float)]
    for _ in range(steps):
        path.append(path[-1] + limit_speed(field.negative_gradient(path[-1])) * 0.01)
    return np.array(path)


def main() -> None:
    for width in (0.20, 0.25, 0.30, 0.35, 0.40):
        one, two = excess(width, 1), excess(width, 2)
        print(f"width {width:.2f}: push - pull at most {one[0]:+.3f} with one corner, {two[0]:+.3f} with two")
    for corners in (1, 2):
        width = brentq(lambda w, n=corners: excess(w, n)[0], 0.15, 0.45)
        print(f"{corners} corner(s): blocked below a width of {width:.4f} m")
    for start in ((0.0, 1.0), (0.0, 1.2)):
        for width in (0.25, 0.30, 0.35, 0.40):
            path = walk(width, start)
            inside = (path[:, 0] > 1.3) & (path[:, 0] < 1.6)
            tremble = f"|y - 1| at most {np.abs(path[inside, 1] - 1).max():.4f} for x 1.3 to 1.6" if inside.any() else "never gets to x 1.3"
            steps = np.diff(path[:, 1])
            print(f"start {start}, width {width:.2f}, nearest wall only: ends at {path[-1].round(3)}, {tremble}, "
                  f"last 100 steps {np.abs(path[-100:, 1] - 1).max():.4f}, y turns {int((steps[1:] * steps[:-1] < 0).sum())} times")

if __name__ == "__main__":
    main()
