"""Pixels per meter of a camera from two markers, with one pixel read wrong."""
import numpy as np


def scale_and_offset(positions, pixels):
    """Solve s * x + c = pixel for the two unknowns s and c."""
    A = np.column_stack([positions, np.ones(2)])
    return np.linalg.solve(A, pixels)


for second in (0.3, 0.101, 0.1):
    positions = np.array([0.1, second])
    pixels = 500 * positions + 100  # the true camera: s = 500, c = 100
    try:
        s, c = scale_and_offset(positions, pixels)
        s_bad, c_bad = scale_and_offset(positions, pixels + [0, 1])
    except np.linalg.LinAlgError as error:
        print(f"markers 0.1 and {second} m: {error}")
        continue
    print(f"markers 0.1 and {second} m: s = {s:.0f}, c = {c:.0f}",
          f"/ one pixel off: s = {s_bad:.0f}, c = {c_bad:.1f}")
