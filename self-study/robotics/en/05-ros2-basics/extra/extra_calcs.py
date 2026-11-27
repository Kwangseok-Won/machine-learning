# English rewrite of the class version of src/05-ros2-basics/보충/보충_계산.py (course repo commit 5503f20)
"""Day 3 extra calculations (run with Python and NumPy only, no ROS).

Functions that show 'why the slides get those numbers' with formulas and small simulations.
Run: uv run python extra_calcs.py  -> prints the numbers from the slides in order.
"""
from __future__ import annotations

from collections import deque

import numpy as np


# ---------------------------------------------------------------------------
# 1) Discrete-time stability of proportional control: e[k+1] = (1 - K*T) * e[k]
# ---------------------------------------------------------------------------
def p_control_error(gain: float, period: float, initial_error: float = 1.0, num_steps: int = 20) -> np.ndarray:
    """How the remaining error changes when proportional control is applied at every step, with no speed limit.

    With position p, goal g and error e = g - p,
        v[k]   = K * e[k]                 (decide: proportional control)
        p[k+1] = p[k] + v[k] * T          (act: move for one period)
        e[k+1] = e[k] - K*T*e[k] = (1 - K*T) * e[k]
    so e[k] = (1 - K*T)^k * e[0] is a geometric sequence.

    Args:
        gain: K (1/s).
        period: T (s).
        initial_error: e[0] (m).
        num_steps: number of steps to compute.

    Returns:
        The error array e[0..num_steps], of length num_steps + 1.
    """
    ratio = 1.0 - gain * period                  # common ratio of the geometric sequence, r = 1 - K*T
    return initial_error * ratio ** np.arange(num_steps + 1)


def p_control_character(gain: float, period: float) -> str:
    """Classify the robot's behaviour by the value of K*T (it converges only when |r| < 1)."""
    kt = gain * period
    if kt <= 0:
        return "does not move"
    if kt < 1:
        return "converges calmly"            # 0 < r < 1 : approaches from the same side, little by little
    if kt == 1:
        return "arrives in one step"         # r = 0
    if kt < 2:
        return "converges with overshoot"    # -1 < r < 0 : shrinks while passing the goal and coming back again and again
    if kt == 2:
        return "oscillates at a constant amplitude"  # r = -1
    return "diverges"                        # r < -1 : swings wider and wider


# ---------------------------------------------------------------------------
# 2) Float32 messages: the rounding at the moment a Python float (64-bit) becomes 32-bit
# ---------------------------------------------------------------------------
def float32_round_trip(value: float) -> float:
    """The value after sending it as std_msgs/Float32 and receiving it (the value ros2 topic echo prints)."""
    return float(np.float32(value))


# ---------------------------------------------------------------------------
# 3) Executor: simulation of the motor loop gaps by number of threads and callback groups
# ---------------------------------------------------------------------------
def executor_sim(num_threads: int, split_groups: bool, duration: float = 2.0, motor_period: float = 0.01,
                 camera_period: float = 0.5, camera_process: float = 0.2, tick: float = 0.001) -> np.ndarray:
    """Imitate b15_executor.py with a discrete-event simulation in 1 ms ticks.

    Rules (a simplification of the rclpy Executor):
        * If the callback group is the same (split_groups=False -> both in the node's default group), only one runs at a time.
        * With one thread, only one runs at a time, whatever the groups.
        * The motor callback ends instantly (0 s); the camera callback holds a thread for camera_process seconds.
        * If a timer fires several times while delayed, it is called only once (the same as an rclpy timer).

    Returns:
        Array of the times (s) at which the motor callback was called.
    """
    next_motor, next_camera = motor_period, camera_period
    camera_end = -1.0                            # the last time the camera callback holds the thread
    motor_times = []
    for tick_index in range(int(duration / tick) + 1):
        t = round(tick_index * tick, 6)
        camera_running = t < camera_end
        if t >= next_camera and not camera_running:
            camera_end = t + camera_process           # camera callback starts
            next_camera += camera_period
            camera_running = True
        motor_blocked = camera_running and (num_threads == 1 or not split_groups)
        if t >= next_motor and not motor_blocked:
            motor_times.append(t)
            while next_motor <= t:                    # merge the missed beats into one
                next_motor += motor_period
    return np.array(motor_times)


# ---------------------------------------------------------------------------
# 4) QoS history depth (KEEP_LAST): a queue of fixed size
# ---------------------------------------------------------------------------
def queue_leftover(depth: int, sent: list[str]) -> list[str]:
    """Which of the messages that piled up while the subscriber could not take them are left (the oldest are dropped first)."""
    queue = deque(maxlen=depth)                # past maxlen, the left end (the oldest) is pushed out
    for msg in sent:
        queue.append(msg)
    return list(queue)


# ---------------------------------------------------------------------------
# 5) QoS reliability matching rule: the publisher's promise >= the subscriber's demand
# ---------------------------------------------------------------------------
RELIABILITY_RANK = {"BEST_EFFORT": 0, "RELIABLE": 1}


def connects(pub: str, sub: str) -> bool:
    """Whether a pair of reliability policies connects (the same rule as the result of b11_qos_reliability.py)."""
    return RELIABILITY_RANK[pub] >= RELIABILITY_RANK[sub]


if __name__ == "__main__":
    # Check the numbers from the slides in order
    print("## P control: gain 1.5, period 0.1 s -> the number the error is multiplied by at each step")
    print("   1 - K*T =", round(1 - 1.5 * 0.1, 2), "/", p_control_character(1.5, 0.1))
    print("## Sent as Float32, 12.4 becomes", float32_round_trip(12.4))
    for threads, split in [(1, False), (2, False), (2, True)]:
        gap = np.diff(executor_sim(threads, split)).max()
        print(f"## Executor {threads} thread(s), groups {'split' if split else 'not split'}: longest motor gap {gap:.2f} s")
    print("## A depth 3 queue, after pushing 0 to 9 in a burst, holds", queue_leftover(3, [str(i) for i in range(10)]))
    for pub in RELIABILITY_RANK:
        for sub in RELIABILITY_RANK:
            print(f"## pub {pub:11s} -> sub {sub:11s}: {'connects' if connects(pub, sub) else 'does not connect'}")
