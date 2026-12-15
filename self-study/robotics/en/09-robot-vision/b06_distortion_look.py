# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c09/b06_distortion_look.py
import cv2
import matplotlib.pyplot as plt
import numpy as np

from checkerboard import DIST_TRUE, K_TRUE, board_photos

plt.rcParams["axes.unicode_minus"] = False

straight = board_photos(1, spread=0, distance=(0.34, 0.34), distort=False)[0]     # an ideal camera without distortion
bent = board_photos(1, spread=0, distance=(0.34, 0.34), distort=True)[0]          # same pose, a lens with distortion
undone = cv2.undistort(bent, K_TRUE, DIST_TRUE)                 # if we know the distortion coefficients, we can undo it

# How far distortion pushes pixels: where light from the same direction lands in the ideal camera and in the real lens
v, u = np.mgrid[0:480:20, 0:640:20]
rays = np.stack([(u.ravel() - K_TRUE[0, 2]) / K_TRUE[0, 0], (v.ravel() - K_TRUE[1, 2]) / K_TRUE[1, 1],
                 np.ones(u.size)], axis=1)
real, _ = cv2.projectPoints(rays, np.zeros(3), np.zeros(3), K_TRUE, DIST_TRUE)
shift = np.linalg.norm(real.reshape(-1, 2) - np.stack([u.ravel(), v.ravel()], axis=1), axis=1)
center_distance = np.hypot(u.ravel() - K_TRUE[0, 2], v.ravel() - K_TRUE[1, 2])
for radius in [100, 200, 300, 390]:
    print(f"Within {radius:3d}px of the center: largest pixel shift {shift[center_distance <= radius].max():5.1f}px")

fig, axes = plt.subplots(1, 3, figsize=(10, 2.9))
for ax, photo, title in zip(axes, [straight, bent, undone], ["Ideal camera", "Lens with distortion", "Distortion undone"]):
    ax.imshow(photo)
    ax.set_title(title, fontsize=10)
    ax.axis("off")
fig.tight_layout()
fig.savefig("distortion.png", dpi=200)
print("Saved: distortion.png")
