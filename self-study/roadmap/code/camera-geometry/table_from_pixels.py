"""Read positions on a flat table from pixels, without a depth image.

The five beads are those of b03_K_check.py: known places, and pixels taken from the picture.
Four beads give the homography H, the fifth one checks it.
"""
import numpy as np

np.set_printoptions(suppress=True)
# beads 0, 2, 3, 4: x and y in the robot's frame (m), and their pixels
table = np.array([[0.35, 0.20], [0.70, -0.30], [0.80, 0.35], [0.42, -0.22]])
pixels = np.array([[168.5, 324.0], [471.7, 182.2], [157.0, 157.4], [470.8, 285.6]])


def find_homography(points: np.ndarray, pixels: np.ndarray) -> np.ndarray:
    """Return the 3x3 matrix that maps (x, y, 1) on the plane to s (u, v, 1) in the picture."""
    rows = []
    for (x, y), (u, v) in zip(points, pixels, strict=True):
        rows.append([x, y, 1, 0, 0, 0, -u * x, -u * y, -u])
        rows.append([0, 0, 0, x, y, 1, -v * x, -v * y, -v])
    H = np.linalg.svd(np.array(rows))[2][-1].reshape(3, 3)  # the h closest to rows @ h = 0
    return H / H[2, 2]


def apply(H: np.ndarray, point: tuple[float, float]) -> np.ndarray:
    """Multiply by H, then divide by the third number."""
    a, b, s = H @ [*point, 1.0]
    return np.array([a / s, b / s])


H = find_homography(table, pixels)
print("H =")
print(np.round(H, 2))

bead1 = apply(np.linalg.inv(H), (319.5, 249.1))
print("bead 1 from its pixel:", np.round(bead1, 4), "m, true place [0.5 0. ] m")

cup = apply(np.linalg.inv(H), (235.9, 250.0))
print("red cup from its pixel:", np.round(cup, 3), "m, true place [0.45 0.12] m")
