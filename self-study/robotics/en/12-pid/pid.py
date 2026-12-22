# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c12/%ED%94%BC%EC%95%84%EC%9D%B4%EB%94%94.py
"""Chapter 12: the most basic discrete-time PID. Call it once every control period."""


class PID:
    def __init__(self, kp: float, ki: float, kd: float, period: float):
        self.kp, self.ki, self.kd, self.period = kp, ki, kd, period
        self.integral = 0.0             # error x time accumulated so far
        self.prev_error = None          # remembers the error of one period ago for the derivative

    def __call__(self, target: float, measured: float) -> float:
        error = target - measured
        self.integral += error * self.period
        derivative = 0.0 if self.prev_error is None else (error - self.prev_error) / self.period
        self.prev_error = error
        return self.kp * error + self.ki * self.integral + self.kd * derivative
