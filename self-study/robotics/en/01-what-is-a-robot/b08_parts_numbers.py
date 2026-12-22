# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c01/b08_parts_numbers.py
import numpy as np

# Encoder: it counts ticks (pulses) as the wheel turns
WHEEL_RADIUS = 0.035                 # m
TICKS_PER_TURN = 1024                # number of ticks in one turn
distance_per_tick = 2 * np.pi * WHEEL_RADIUS / TICKS_PER_TURN
print(f"One tick = {distance_per_tick * 1000:.3f} mm")

ACTUAL_DISTANCE = 0.5                                      # distance the wheel actually rolled (m)
counted_ticks = int(ACTUAL_DISTANCE / distance_per_tick)   # the encoder counts only completed ticks
print(f"After rolling 0.5 m: {counted_ticks} ticks counted -> computed distance {counted_ticks * distance_per_tick:.5f} m")

# Stepper motor: one command turns it by a fixed angle with a 'click'
STEP_ANGLE_DEG = 1.8
print(f"One turn = {360 / STEP_ANGLE_DEG:.0f} steps, 90 deg = {90 / STEP_ANGLE_DEG:.0f} steps")
print(f"Splitting one step into 16 microsteps (microstepping), one turn = {360 / STEP_ANGLE_DEG * 16:.0f} microsteps")
