# English rewrite of the course repository file src/13-path-planning/lab19a_trapezoid.py (session 19 lab answer, commit 5a0a40f; not in the textbook repository)
"""Session 19, lab 1 answer: cover 2 rad with three (v_max, a_max) settings. Expected: acceleration time = v/a, acceleration distance = v²/a."""
from time_parameterization import trapezoidal_profile

for v, a in [(1, 2), (2, 2), (1, 8), (0.5, 2)]:
    total_time, _ = trapezoidal_profile(2.0, v, a)
    accel_distance = v * v / a                       # the distance that the two phases, acceleration and deceleration, use
    shape = "trapezoid" if 2.0 >= accel_distance else "triangle"
    print(f"v_max {v} rad/s, a_max {a} rad/s²: {total_time:.3f} s ({shape}, {min(accel_distance, 2.0):.2f} rad for acceleration and deceleration)")
