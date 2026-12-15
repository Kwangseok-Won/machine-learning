# English rewrite of src/SLAM12_수업자료/build-src/vol3/v3c11/c01_wall_offset.py (course repository, untracked; not in the textbook repository)
# SLAM in 12 periods, period 1, run it yourself: if the heading or the position is wrong, how far off is the wall, and how much does a position found backwards from the map shake with measurement noise?
import numpy as np

pose = np.array([1.0, 1.0])          # robot position (m). It faces the room's +x

print("1) How far the drawn wall moves when the heading is known wrong")
print(" heading error | 2 m ahead | 5 m ahead | 8 m ahead")
for wrong_deg in [1, 5, 10]:
    angle = np.deg2rad(wrong_deg)
    offsets = []
    for distance in [2.0, 5.0, 8.0]:
        true_wall = pose + [distance, 0.0]
        drawn_wall = pose + distance * np.array([np.cos(angle), np.sin(angle)])
        offsets.append(np.linalg.norm(drawn_wall - true_wall))
    print(f"  {wrong_deg:3d} deg      | " + " | ".join(f"{d:7.3f} m" for d in offsets))

print("\n2) When the position is known 0.3 m wrong: the wall is always 0.3 m off, whatever its distance")

print("\n3) Find my x with a map that puts the wall at x = 3 m (range noise 0.02 m, measured 10 times)")
rng = np.random.default_rng(0)
measured_dist = 2.0 + rng.normal(0, 0.02, 10)
estimated_x = 3.0 - measured_dist
print("  From single measurements:", np.round(estimated_x[:3], 3), "...")
print(f"  Mean of 10: {estimated_x.mean():.3f} m, jitter (std) {estimated_x.std():.3f} m")
