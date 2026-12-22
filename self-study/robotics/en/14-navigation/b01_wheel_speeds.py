# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c14/b01_wheel_speeds.py
from motion_tools import velocity_from_wheels, wheels_from_velocity

# Turn five pairs of left and right wheel angular velocities (rad/s) into the body's velocity
for left, right in [(6, 6), (4, 8), (8, 4), (-4, 4), (0, 6)]:
    v, omega = velocity_from_wheels(left, right)
    radius = "straight" if omega == 0 else f"{v / omega:.3f} m"
    print(f"left {left:3d}, right {right:3d} -> v {v:.2f} m/s, ω {omega:6.3f} rad/s, turning radius {radius}")

left, right = wheels_from_velocity(0.3, 0.5)
print(f"Inverse: v 0.3, ω 0.5 -> left {left:.2f}, right {right:.2f} rad/s")
