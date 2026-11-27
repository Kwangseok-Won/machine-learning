# English rewrite of the class version of src/05-ros2-basics/보충/록스텝_재현.py (course repo commit 5503f20)
"""Session 23 (section 5.11) extra: reproduce the lockstep computation of the three point robot nodes (sensor, judge, simulator) without ROS.

An extra example made so that the numbers of `b22_practice_gains.sh` and `b23_practice_plot_host.py`
can be checked on a classroom PC without the ROS 2 container (the uv environment on Windows or macOS).

How it reproduces them:
    * simulator_node.py : makes the slip random numbers with ``np.random.default_rng([7, step])`` at every step.
    * sensor_node.py    : makes the noise random numbers with ``np.random.default_rng([seed=1, stamp_ns])`` for every measurement.
    * judge_node.py     : ``velocity = gain * (goal - measured_position)`` (proportional control).
    * lockstep          : publish position -> measure -> command -> one step, repeated exactly 80 times in this order.

Only the passing of messages is gone; the order of computation and the random seeds are the same, so not one digit of the result should differ.
"""
from __future__ import annotations

import numpy as np

from pointbot import measure_position, move


def run_lockstep(gain: float = 1.5, noise: float = 0.0, slip: float = 0.0,
                 goal: tuple[float, float] = (2.0, 1.0), period: float = 0.1,
                 num_steps: int = 80, seed: int = 1) -> np.ndarray:
    """Do the computations the three nodes exchange, one after another, in one process.

    Args:
        gain: the judge node's gain parameter (speed in m/s per 1 m of distance left).
        noise: the sensor node's noise parameter (standard deviation of the measurement noise, m).
        slip: the simulator node's slip parameter (0 to 1).
        goal: the judge node's goal parameter (m).
        period: the time of one simulator step (s).
        num_steps: the number of steps the simulator takes.
        seed: the sensor node's seed parameter.

    Returns:
        A path array of shape (num_steps + 1, 2). The first row is the start position (0, 0).
        The same content as the CSV that simulator_node.py writes with the record parameter.
    """
    goal_array = np.array(goal)
    position = np.array([0.0, 0.0])      # the simulator's 'true' position
    path = [position]
    for step in range(num_steps):
        # (1) simulator: publish true_position. stamp = step x period (ns, rounded)
        stamp_ns = round(step * period * 1e9)
        # (2) sensor: seed the random numbers with the same stamp and publish a noisy measured_position
        sensor_rng = np.random.default_rng([seed, stamp_ns])
        measured = measure_position(position, sensor_rng, noise)
        # (3) judge: publish cmd_vel by proportional control (the stamp is copied -> the lockstep key)
        velocity = gain * (goal_array - measured)
        # (4) simulator: if the stamp matches, take one step with the slip fixed by the step number
        slip_rng = np.random.default_rng([7, step])
        position = move(position, velocity, period, slip_rng, slip)
        path.append(position)
    return np.array(path)


def three_numbers(path: np.ndarray, goal: tuple[float, float] = (2.0, 1.0)) -> tuple[float, float, float]:
    """The three numbers b23 prints: distance left after 8 s, last 2 s average, last 2 s maximum."""
    distance = np.linalg.norm(path - np.array(goal), axis=1)
    return float(distance[-1]), float(distance[-20:].mean()), float(distance[-20:].max())


if __name__ == "__main__":
    print("## No noise, no slip (same conditions as b21)")
    path = run_lockstep()
    for second in range(1, 9):
        print(f"{second:.1f} s: position {np.round(path[second * 10], 3)}")
    print("## Noise 0.02, slip 0.2 (same conditions as b22/b23)")
    for gain in (0.5, 1.5, 3.0, 6.0, 12.0):
        path = run_lockstep(gain, 0.02, 0.2)
        end, mean, peak = three_numbers(path)
        print(f"gain {gain:4.1f}: last position {np.round(path[-1], 3)}, "
              f"after 8 s {end:.3f}m, last 2 s average {mean:.3f}m, farthest {peak:.3f}m")
