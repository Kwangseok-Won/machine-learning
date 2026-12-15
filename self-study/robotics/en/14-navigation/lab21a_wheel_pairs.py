# English rewrite of the course repository file src/14-navigation/lab21a_wheel_pairs.py (instructor lab file, commit 5a0a40f; not in the textbook repository)
"""Session 21 hands-on run 2, answer: body velocity and turning radius of the wheel pairs (5, 7), (-6, -6), (6, 0).

From the chapter folder: uv run python lab21a_wheel_pairs.py
"""
from motion_tools import velocity_from_wheels

for left, right in [(0, 6), (5, 7), (-6, -6), (6, 0)]:      # (0, 6) is the original pair, for comparison
    v, omega = velocity_from_wheels(left, right)              # v = r(left+right)/2, ω = r(right-left)/L
    radius = "straight" if omega == 0 else f"{v / omega:.3f} m"   # turning radius = v / ω
    print(f"left {left:3d}, right {right:3d} -> v {v:5.2f} m/s, ω {omega:6.3f} rad/s, turning radius {radius}")
