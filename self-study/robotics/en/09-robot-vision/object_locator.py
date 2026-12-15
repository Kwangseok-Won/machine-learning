# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c09/%EC%9C%84%EC%B9%98%EC%B6%94%EC%A0%95.py
"""Section 9.9 practice: estimate the robot-frame positions of the colored objects from one photo (color + depth)."""
import numpy as np

from color_finder import find_objects

RADII = {"red": 0.035, "green": 0.03, "blue": 0.035, "yellow": 0.025}    # sizes written in the object list (m)


def estimate_object_positions(color: np.ndarray, depth: np.ndarray, K: np.ndarray,  # noqa: N803
                              T_robot_camera: np.ndarray) -> dict[str, np.ndarray]:  # noqa: N803
    """Find by color -> 3D from depth -> robot frame by the transform chain -> correct by the radius along the line of sight."""
    result = {}
    for name, obj in find_objects(color).items():
        depths = depth[obj["blob"]]
        depths = depths[depths > 0]                                  # drop the pixels that got no value (0)
        if len(depths) < 20:
            continue
        u, v = obj["center"]
        Z = np.median(depths)  # noqa: N806
        point_camera = np.array([(u - K[0, 2]) / K[0, 0] * Z, (v - K[1, 2]) / K[1, 1] * Z, Z, 1.0])
        point_robot = (T_robot_camera @ point_camera)[:3]
        sight = point_robot - T_robot_camera[:3, 3]
        result[name] = point_robot + RADII[name] * sight / np.linalg.norm(sight)
    return result
