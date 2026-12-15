# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c10/b10_baseline.py
import numpy as np

from camera_tools import make_camera, project, triangulate

wrist_world = np.array([0.0, -0.44, 1.87])
rng = np.random.default_rng(0)
print("Angle between the two cameras -> mean 3D error (mm) and spread per axis (standard deviation, mm)  [pixel noise 2px]")
for angle_deg in [5, 15, 30, 60, 90, 120]:
    half = np.deg2rad(angle_deg / 2)
    # On a circle of radius 3 m around the person, half of the angle to each side of straight ahead (+x)
    Ps = [make_camera([3 * np.cos(sign * half), 3 * np.sin(sign * half), 1.3], [0, 0, 1.2]) for sign in (+1, -1)]
    pixels = [project(P, wrist_world[None])[0] for P in Ps]
    recons = np.array([triangulate(Ps, [p + rng.normal(0, 2.0, 2) for p in pixels]) for _ in range(1000)])
    errors = np.linalg.norm(recons - wrist_world, axis=1) * 1000
    x, y, z = recons.std(axis=0) * 1000
    print(f"  {angle_deg:3d} deg: mean {errors.mean():6.1f}  front-back(x) {x:6.1f}  left-right(y) {y:5.1f}  up-down(z) {z:5.1f}")
