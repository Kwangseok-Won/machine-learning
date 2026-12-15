# English rewrite of src/SLAM12_수업자료/build-src/vol3/v3c11/c02_missing_rays.py (course repository, untracked; not in the textbook repository)
# SLAM in 12 periods, period 2, run it yourself: how many rays fail to return at other positions, and how sparse do the points on a far wall get with fewer rays?
import numpy as np

from room_scene import lidar_scan, make_room

model, data = make_room()

print("1) Rays that did not return, per position (180 rays)")
for position in [(0.5, 7.5), (9.5, 0.5), (5.0, 7.0)]:                 # the first one is as in b03_one_scan.py
    scan = lidar_scan(model, data, (*position, 0.0))
    print(f"  {str(position):>11}: {int(np.isnan(scan).sum())} rays")

print("\n2) Changing the number of rays (at the start position (2.75, 1.5))")
for count in [90, 180, 360]:                                            # 180 is the default of room_scene.py
    scan = lidar_scan(model, data, (2.75, 1.5, 0.0), count=count)
    spacing = 2 * np.pi / count
    print(f"  {count:3d} rays ({np.rad2deg(spacing):.0f} deg apart): {int((~np.isnan(scan)).sum())} rays returned, "
          f"point spacing at 1 m: {1.0 * spacing * 100:.1f} cm, at 7 m: {7.0 * spacing * 100:.1f} cm")
