# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c09/b02_pinhole.py
import numpy as np

f = 415.7                       # focal length (in pixels)
cx, cy = 319.5, 239.5           # principal point: where the lens axis meets the image (pixels)


def project(point_camera: np.ndarray) -> np.ndarray:
    """Project a point in camera optical coordinates (x right, y down, z forward, m) to the pixel (u, v)."""
    X, Y, Z = point_camera  # noqa: N806
    return np.array([f * X / Z + cx, f * Y / Z + cy])


for point in [[0.0, 0.0, 1.0], [0.1, 0.0, 1.0], [0.2, 0.0, 2.0], [0.4, 0.0, 4.0], [0.1, -0.05, 0.5]]:
    u, v = project(np.array(point))
    print(f"In the camera frame {point} m -> pixel (u={u:6.1f}, v={v:6.1f})")
