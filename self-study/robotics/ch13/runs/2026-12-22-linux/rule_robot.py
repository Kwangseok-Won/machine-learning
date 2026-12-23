"""The rule robot of b01: where does it stop for other sensing ranges and gains, and from which starts does it reach the goal?
The second part uses the 0.25 m grid of starts of the potential field (potential/runs/basin.txt)."""

import numpy as np
import u_wall_scene as scene


def run(start: tuple[float, float], gain: float = 1.5, sensing_range: float = 0.4) -> np.ndarray:
    scene.START, scene.GAIN, scene.SENSING_RANGE = np.array(start, dtype=float), gain, sensing_range
    return scene.run_rules(n_steps=600)


def main() -> None:
    for gain, sensing_range in ((1.5, 0.4), (0.5, 0.4), (1.0, 0.4), (3.0, 0.4), (1.5, 0.1), (1.5, 0.2), (1.5, 0.6), (1.5, 0.8)):
        path = run((0, 1), gain, sensing_range)
        print(f"gain {gain}, sensing range {sensing_range} m: stops at {path[-1].round(4)}, {scene.distance_to_wall(path[-1])[0]:.4f} m from the wall, "
              f"last 10 s within {np.ptp(path[-100:], axis=0).max():.1e} m")
    counts = {"G": 0, "T": 0, "#": 0}
    for y in np.arange(2.5, -0.51, -0.25):
        row = ""
        for x in np.arange(-0.5, 3.51, 0.25):
            if scene.distance_to_wall(np.array([x, y]))[0] == 0:
                mark = "#"
            else:
                mark = "G" if np.linalg.norm(scene.GOAL - run((x, y))[-1]) < 0.06 else "T"
            counts[mark] += 1
            row += f" {mark}"
        print(f"y {y:5.2f} {row}")
    print("G reaches the goal, T stays in front of the wall, # inside a wall:", counts)


if __name__ == "__main__":
    main()
