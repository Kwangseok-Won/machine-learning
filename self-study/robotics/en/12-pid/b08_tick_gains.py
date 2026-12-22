# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c12/b08_tick_gains.py
import numpy as np

from pendulum_scene import run
from pid import PID
from step_metrics import metrics_text, step_metrics


class TickPID:
    """A PID that never multiplies or divides by the period. Its gains are 'per tick', so their meaning changes with the period."""

    def __init__(self, kp: float, ki_tick: float, kd_tick: float):
        self.kp, self.ki_tick, self.kd_tick = kp, ki_tick, kd_tick
        self.integral, self.prev_error = 0.0, None

    def __call__(self, target: float, measured: float) -> float:
        error = target - measured
        self.integral += error                          # not multiplied by the period
        derivative = 0.0 if self.prev_error is None else error - self.prev_error   # not divided by the period
        self.prev_error = error
        return self.kp * error + self.ki_tick * self.integral + self.kd_tick * derivative


TARGET = np.deg2rad(60)
kp, ki, kd = 30, 30, 5.7
# 'per tick' gains chosen so that the pendulum moves exactly the same at 100 Hz
ki_tick, kd_tick = ki * 0.01, kd / 0.01
for period in [0.01, 0.005]:
    for name, controller in [("PID with the period", PID(kp, ki, kd, period)), ("PID with tick gains", TickPID(kp, ki_tick, kd_tick))]:
        log = run(controller, TARGET, duration=4.0, period=period)
        print(f"{1 / period:3.0f} Hz {name}: " + metrics_text(step_metrics(log["time"], log["angle"], 0.0, TARGET)))
