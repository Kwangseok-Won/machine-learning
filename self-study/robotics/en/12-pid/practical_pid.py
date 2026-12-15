# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c12/%EC%8B%A4%EC%A0%84PID.py
"""Chapter 12: a PID with anti-windup, derivative on measurement, derivative filter, output limit and feedforward."""
import numpy as np


class PracticalPID:
    def __init__(self, kp: float, ki: float, kd: float, period: float, output_limit: float = np.inf,
                 windup: str = "clamping", derivative_on: str = "measurement", filter_alpha: float = 1.0,
                 integral_zone: float = np.inf):
        self.kp, self.ki, self.kd, self.period = kp, ki, kd, period
        self.output_limit, self.windup, self.derivative_on = output_limit, windup, derivative_on
        self.filter_alpha = filter_alpha          # 1 means no filtering; the smaller, the more it filters
        self.integral_zone = integral_zone        # integrate only while the error is inside this zone (rad)
        # back-calculation gain: by a common convention, the geometric mean of the integral and derivative times
        integral_time = kp / ki if ki > 0 else np.inf
        derivative_time = kd / kp if kd > 0 else integral_time
        self.back_calc_gain = 1 / np.sqrt(integral_time * derivative_time)
        self.integral_term = 0.0                  # holds ki x (integral of the error) directly
        self.filtered = None                      # the signal to differentiate, after a first-order low-pass filter

    def __call__(self, target: float, measured: float, feedforward: float = 0.0) -> float:
        error = target - measured
        signal = -measured if self.derivative_on == "measurement" else error      # both change alike while the target is fixed
        if self.filtered is None:
            self.filtered, derivative = signal, 0.0
        else:
            new_value = self.filtered + self.filter_alpha * (signal - self.filtered)
            derivative = (new_value - self.filtered) / self.period
            self.filtered = new_value
        request = self.kp * error + self.integral_term + self.kd * derivative + feedforward
        output = float(np.clip(request, -self.output_limit, self.output_limit))
        error_to_add = error if abs(error) <= self.integral_zone else 0.0
        if self.windup == "none":
            self.integral_term += self.ki * error_to_add * self.period
        elif self.windup == "clamping":             # never accumulate in the direction that deepens the saturation
            if output == request or np.sign(error_to_add) != np.sign(request):
                self.integral_term += self.ki * error_to_add * self.period
        else:                                        # back-calculation: take back from the integral what was cut off
            self.integral_term += (self.ki * error_to_add + self.back_calc_gain * (output - request)) * self.period
        return output
