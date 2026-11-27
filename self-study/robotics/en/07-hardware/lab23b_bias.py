# English rewrite of the course repository file src/07-hardware/lab23b_bias.py (instructor lab file, untracked in the course repository, file time 2026-11-23; not in the textbook repository)
"""Session 23 hands-on run 3: add 25 ticks to the list."""
import numpy as np

DEG_PER_TICK = 360 / 4096
ARM_LENGTH = 0.25                # from the shoulder to the tip (m, example)

# If a careless calibration left the zero off by a few ticks, how far does the tip miss?
for offset_error_ticks in [1, 10, 25, 50]:
    angle_error = np.deg2rad(offset_error_ticks * DEG_PER_TICK)
    print(f"Zero off by {offset_error_ticks:2d} ticks = {np.rad2deg(angle_error):.2f} deg -> "
          f"the tip misses by about {ARM_LENGTH * angle_error * 1000:.1f}mm")
