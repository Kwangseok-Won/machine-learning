# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c10/b09_triangulate.py
import numpy as np

from camera_tools import make_camera, project, triangulate

# Two cameras 3 m in front of the person, 2.4 m apart left and right, looking at chest height
P_left = make_camera([3.0, 1.2, 1.3], [0, 0, 1.2])
P_right = make_camera([3.0, -1.2, 1.3], [0, 0, 1.2])
wrist_world = np.array([0.0, -0.44, 1.87])               # right wrist of the waving pose (section 10.1)

px_left, px_right = project(P_left, wrist_world[None])[0], project(P_right, wrist_world[None])[0]
print("Left camera pixel:", np.round(px_left, 1), "/ right camera pixel:", np.round(px_right, 1))
recon = triangulate([P_left, P_right], [px_left, px_right])
print("Recovered without noise:", np.round(recon, 4) + 0.0, "/ error", f"{np.linalg.norm(recon - wrist_world) * 1000:.4f}mm")

# Add noise to the pixels and repeat 1000 times to measure the error
rng = np.random.default_rng(0)
for noise_px in [0.5, 1, 2, 5]:
    errors_mm = []
    for _ in range(1000):
        noisy = [px_left + rng.normal(0, noise_px, 2), px_right + rng.normal(0, noise_px, 2)]
        errors_mm.append(np.linalg.norm(triangulate([P_left, P_right], noisy) - wrist_world) * 1000)
    print(f"Pixel noise {noise_px:3}px -> 3D error mean {np.mean(errors_mm):5.1f}mm, 95% {np.percentile(errors_mm, 95):5.1f}mm")
