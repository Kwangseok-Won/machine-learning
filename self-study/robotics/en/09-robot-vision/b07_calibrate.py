# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c09/b07_calibrate.py
import cv2
import numpy as np

from checkerboard import DIST_TRUE, K_TRUE, SQUARE_SIZE, SQUARES, board_photos

INNER_CORNERS = (SQUARES[0] - 1, SQUARES[1] - 1)                 # inner corners 8x6
BOARD_POINTS = np.zeros((INNER_CORNERS[0] * INNER_CORNERS[1], 3), np.float32)   # corner positions in the board frame (z=0 plane)
BOARD_POINTS[:, :2] = np.mgrid[0:INNER_CORNERS[0], 0:INNER_CORNERS[1]].T.reshape(-1, 2) * SQUARE_SIZE
CRITERIA = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 30, 0.001)


def collect_corners(photos: list[np.ndarray]) -> list[np.ndarray]:
    """Find the inner corners in each photo and refine them to sub-pixel accuracy. Photos where they are not found are dropped."""
    result = []
    for photo in photos:
        gray = cv2.cvtColor(photo, cv2.COLOR_RGB2GRAY)
        found, corners = cv2.findChessboardCorners(gray, INNER_CORNERS)
        if found:
            result.append(cv2.cornerSubPix(gray, corners, (5, 5), (-1, -1), CRITERIA))
    return result


# What the lens really does: the direction of the light that reaches each pixel (the whole image, every 20 pixels)
v, u = np.mgrid[0:480:20, 0:640:20]
grid = np.stack([u.ravel(), v.ravel()], axis=1).astype(np.float64)[:, None, :]
rays = np.concatenate([cv2.undistortPoints(grid, K_TRUE, DIST_TRUE).reshape(-1, 2), np.ones((len(grid), 1))], axis=1)

print("                               fx     fy     cx     cy |    k1     k2     k3 | reproj  | largest difference")
print("true                      " + "".join(f"{x:7.1f}" for x in K_TRUE[[0, 1, 0, 1], [0, 1, 2, 2]]) + " |"
      + "".join(f"{x:7.3f}" for x in DIST_TRUE[[0, 1, 4]]))
for name, photos in [("center only", board_photos(15, spread=0.2)), ("corners too", board_photos(30))]:
    pixel_points = collect_corners(photos)
    for lens_model, flags in [("all", 0), ("k3=0", cv2.CALIB_FIX_K3)]:
        error, K, dist, _, _ = cv2.calibrateCamera([BOARD_POINTS] * len(pixel_points), pixel_points, (640, 480),
                                                   None, None, flags=flags)
        # Where does light from the true directions land under the estimated camera model -> difference from the real pixel
        reprojected, _ = cv2.projectPoints(rays, np.zeros(3), np.zeros(3), K, dist)
        difference = np.linalg.norm(reprojected - grid, axis=2).max()
        print(f"{name} {len(pixel_points):2d} photos {lens_model:4s}" + "".join(f"{x:7.1f}" for x in K[[0, 1, 0, 1], [0, 1, 2, 2]])
              + " |" + "".join(f"{x:7.3f}" for x in dist.ravel()[[0, 1, 4]]) + f" | {error:.3f}px | {difference:6.2f}px")
