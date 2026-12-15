# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c09/%ED%91%9C%EC%8B%9D.py
"""Section 9.6: tools that put an ArUco marker into the scene, find it in a photo and measure its pose."""
import cv2
import numpy as np
from scipy.spatial.transform import Rotation

from vision_scene import png_bytes, transform

DICTIONARY = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_4X4_50)
MARKER_ID = 7
SIDE_LENGTH = 0.08                               # length of the outer side of the black border (m)


def marker_parts(position, yaw_deg: float = 0.0) -> tuple[str, str, dict]:
    """(asset XML, body XML, texture file contents) of a marker to stick on the table."""
    pixels = 240
    image = np.full((pixels * 5 // 4, pixels * 5 // 4), 255, np.uint8)       # a white margin on every side
    margin = pixels // 8
    image[margin:margin + pixels, margin:margin + pixels] = cv2.aruco.generateImageMarker(DICTIONARY, MARKER_ID, pixels)
    half = SIDE_LENGTH * 5 / 4 / 2
    assets = '<texture name="marker" type="2d" file="aruco.png"/><material name="marker" texture="marker"/>'
    body = (f'<body name="marker" pos="{" ".join(map(str, position))}" euler="0 0 {yaw_deg}" mocap="true">'
            f'<geom type="box" size="{half} {half} 0.001" material="marker"/></body>')
    return assets, body, {"aruco.png": png_bytes(cv2.cvtColor(image, cv2.COLOR_GRAY2RGB))}


_detector = cv2.aruco.ArucoDetector(DICTIONARY, cv2.aruco.DetectorParameters())
_detector_params = _detector.getDetectorParameters()
_detector_params.cornerRefinementMethod = cv2.aruco.CORNER_REFINE_SUBPIX    # corners to sub-pixel accuracy
_detector.setDetectorParameters(_detector_params)
# The four corners in the marker frame: top left, top right, bottom right, bottom left (z=0, origin at the center)
_CORNERS_MARKER = np.array([[-1, 1, 0], [1, 1, 0], [1, -1, 0], [-1, -1, 0]]) * SIDE_LENGTH / 2


def marker_pose(color_rgb: np.ndarray, K: np.ndarray, dist=None) -> np.ndarray | None:  # noqa: N803
    """Find the marker in a photo and return T_camera_marker (4x4). None if it is not found."""
    corners, ids, _ = _detector.detectMarkers(cv2.cvtColor(color_rgb, cv2.COLOR_RGB2GRAY))
    if ids is None or MARKER_ID not in ids.ravel():
        return None
    marker_corners = corners[list(ids.ravel()).index(MARKER_ID)][0]
    _, rvec, tvec = cv2.solvePnP(_CORNERS_MARKER, marker_corners, K, dist, flags=cv2.SOLVEPNP_IPPE_SQUARE)
    return transform(cv2.Rodrigues(rvec)[0], tvec.ravel())


def pose_difference(T_a: np.ndarray, T_b: np.ndarray) -> tuple[float, float]:  # noqa: N803
    """Position difference (cm) and orientation difference (degrees) between two poses."""
    position = np.linalg.norm(T_a[:3, 3] - T_b[:3, 3]) * 100
    angle = np.rad2deg(Rotation.from_matrix(T_a[:3, :3].T @ T_b[:3, :3]).magnitude())
    return float(position), float(angle)
