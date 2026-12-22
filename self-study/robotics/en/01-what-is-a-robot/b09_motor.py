# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c01/b09_motor.py
import numpy as np

PERIOD = 0.001                  # imitate the motor in 1 ms steps

# DC motor: when voltage is applied the speed does not come at once but follows gradually (time constant 0.05 s)
TIME_CONSTANT = 0.05
COMMANDED_SPEED, speed = 10.0, 0.0       # rad/s
history = []
for _ in range(300):
    speed += (COMMANDED_SPEED - speed) * PERIOD / TIME_CONSTANT
    history.append(speed)
history = np.array(history)
for ratio in [0.63, 0.95]:
    print(f"DC motor: {ratio:.0%} of the command reached after {(np.argmax(history >= ratio * COMMANDED_SPEED) + 1) * PERIOD:.3f} s")

# Servo: DC motor + angle sensor + a small controller. A closed loop runs inside
TARGET_ANGLE_DEG, angle_deg, speed = 90.0, 0.0, 0.0
for step in range(1, 601):
    speed_command = np.clip(8.0 * (TARGET_ANGLE_DEG - angle_deg), -360, 360)   # proportional to the angle left, at most 360 deg per second
    speed += (speed_command - speed) * PERIOD / TIME_CONSTANT                # the motor follows the command gradually
    angle_deg += speed * PERIOD
    if step % 100 == 0:
        print(f"Servo at {step * PERIOD:.1f} s: {angle_deg:6.2f} deg")
