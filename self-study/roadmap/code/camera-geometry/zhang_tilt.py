"""How far to tilt the checkerboard: K from three made-up pictures, at five tilts (Zhang 2000)."""
import numpy as np

# 48 corners (m), the middle of the board at 0
board = np.array([[x * 0.03, y * 0.03] for y in range(6) for x in range(8)]) - [0.105, 0.075]
K_TRUE = np.array([[514.7, 0, 319.5], [0, 514.7, 239.5], [0, 0, 1]])
rng = np.random.default_rng(0)


def rotation(axis: np.ndarray, angle: float) -> np.ndarray:
    x, y, z = axis / np.linalg.norm(axis)
    S = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]])
    return np.eye(3) + np.sin(angle) * S + (1 - np.cos(angle)) * S @ S


def find_homography(points: np.ndarray, pixels: np.ndarray) -> np.ndarray:
    """The 3x3 matrix from the board to the picture. Dividing by 300 keeps the numbers small."""
    x, y = points.T
    u, v = ((pixels - 300) / 300).T
    zero, one = np.zeros_like(x), np.ones_like(x)
    rows = np.hstack([[x, y, one, zero, zero, zero, -u * x, -u * y, -u],
                      [zero, zero, zero, x, y, one, -v * x, -v * y, -v]]).T
    H = np.linalg.svd(rows)[2][-1].reshape(3, 3)
    return np.array([[300, 0, 300], [0, 300, 300], [0, 0, 1]]) @ H


def pair(p: np.ndarray, q: np.ndarray) -> np.ndarray:
    """p^T B q as five numbers, to be multiplied by B11, B22, B13, B23, B33."""
    return np.array([p[0] * q[0], p[1] * q[1], p[0] * q[2] + p[2] * q[0], p[1] * q[2] + p[2] * q[1],
                     p[2] * q[2]])


def solve_f(homographies: list[np.ndarray]) -> float:
    """fx from the two conditions of every picture. NaN when no camera fits.

    T takes the middle of the picture off and divides by 500, to keep the numbers small.
    """
    rows = []
    for H in homographies:
        T = np.array([[1 / 500, 0, -319.5 / 500], [0, 1 / 500, -239.5 / 500], [0, 0, 1]])
        a, b, _ = (T @ H).T
        rows += [pair(a, b), pair(a, a) - pair(b, b)]  # right angle, equal length
    B11, B22, B13, B23, B33 = np.linalg.svd(np.array(rows))[2][-1]  # B = K^-T K^-1
    factor = B33 - B13**2 / B11 - B23**2 / B22
    return 500 * np.sqrt(factor / B11) if factor / B11 > 0 and factor / B22 > 0 else np.nan


print("tilt | median error of f | no answer")
for tilt in [2, 5, 15, 30, 45]:
    errors = []
    for _ in range(200):
        homographies = []
        for _ in range(3):
            direction = rng.uniform(0, 2 * np.pi)
            R = rotation(np.array([np.cos(direction), np.sin(direction), 0]), np.deg2rad(tilt))
            camera_points = np.c_[board, np.zeros(48)] @ R.T + [0, 0, 0.5]
            pixels = (camera_points @ K_TRUE.T)[:, :2] / camera_points[:, 2:]
            pixels += rng.normal(0, 0.1, pixels.shape)
            homographies.append(find_homography(board, pixels))
        errors.append(abs(solve_f(homographies) - K_TRUE[0, 0]))
    failed = int(np.isnan(errors).sum())
    print(f"{tilt:3d}  | {np.nanmedian(errors):8.1f} px       | {failed:3d} of 200")
