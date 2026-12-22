# English rewrite of the course repository file src/09-robot-vision/가짜보정기록.py (class file, commit 1143bf5; not in the textbook repository)
"""Section 9.10: make a fake 'collect' record folder whose answer is known, to test real_calibration.py without the hardware.

Put the myCobot in random poses (forward kinematics of section 6.10), keep only the poses where the wrist camera sees the whole board on the desk,
and photograph with the distorting lens of section 9.3. The camera mounting X_TRUE is not used in the calculation, only for comparison.
"""
import json
from pathlib import Path

import cv2
import mujoco
import numpy as np
from scipy.spatial.transform import Rotation

from checkerboard import DIST_TRUE, HEIGHT, K_TRUE, MARGIN, WIDTH, apply_distortion
from mycobot_urdf import LIMITS_DEG, dh_forward_kinematics
from real_calibration import INNER_CORNERS, SQUARE_SIZE
from rotation_tools import Rx, Rz
from vision_scene import png_bytes, transform

X_TRUE = transform(Rz(90) @ Rx(-8), [0.035, 0.0, -0.01])      # the camera seen from the flange (fake mounting)
BOARD_CENTER = np.array([0.17, 0.0, 0.0])                   # in the base frame. Lying flat on the desk
SQUARES = (INNER_CORNERS[0] + 1, INNER_CORNERS[1] + 1)
HALF_WIDTH, HALF_HEIGHT = (SQUARES[0] + 2) * SQUARE_SIZE / 2, (SQUARES[1] + 2) * SQUARE_SIZE / 2
R_MJ_CV = Rx(180)                                       # OpenCV camera (z forward, y down) -> MuJoCo camera (-z forward, y up)


def board_image(pixels_per_square: int = 40) -> np.ndarray:
    image = np.full(((SQUARES[1] + 2) * pixels_per_square, (SQUARES[0] + 2) * pixels_per_square, 3), 255, np.uint8)
    for row in range(SQUARES[1]):
        for col in range(SQUARES[0]):
            if (row + col) % 2 == 0:
                image[(row + 1) * pixels_per_square:(row + 2) * pixels_per_square, (col + 1) * pixels_per_square:(col + 2) * pixels_per_square] = 0
    return image


def is_visible(T_camera_board: np.ndarray) -> bool:  # noqa: N803
    """Do all four board corners fall inside the photo (with a 30-pixel margin at the edges), and is the board not too oblique?"""
    corners = np.array([[sx * HALF_WIDTH, sy * HALF_HEIGHT, 0, 1] for sx in (-1, 1) for sy in (-1, 1)]) @ T_camera_board.T
    if (corners[:, 2] < 0.15).any() or corners[:, 2].max() > 0.45:
        return False
    pixels = corners[:, :3] @ K_TRUE.T
    u, v = pixels[:, 0] / pixels[:, 2], pixels[:, 1] / pixels[:, 2]
    inside = (u > 30).all() and (u < WIDTH - 30).all() and (v > 30).all() and (v < HEIGHT - 30).all()
    return bool(inside and -T_camera_board[2, 2] > np.cos(np.deg2rad(40)))     # the board normal points at the camera


def pick_poses(count: int, seed: int) -> list[np.ndarray]:
    rng = np.random.default_rng(seed)
    lower, upper = np.array(LIMITS_DEG).T
    T_base_board = transform(np.eye(3), BOARD_CENTER)  # noqa: N806
    picked = []
    while len(picked) < count:
        angles = rng.uniform(lower, upper)
        T_camera_board = np.linalg.inv(dh_forward_kinematics(np.deg2rad(angles)) @ X_TRUE) @ T_base_board  # noqa: N806
        if is_visible(T_camera_board):
            picked.append(angles)
    return picked


def make(folder: Path, count: int = 20, seed: int = 0, angle_noise_deg: float = 0.0,
         sign: np.ndarray | None = None, zero: np.ndarray | None = None) -> None:
    """angle_noise_deg: noise (standard deviation) mixed into the recorded joint angles. The photos are taken in the true pose.
    sign, zero: imitate an arm that reads with a convention different from the DH. The chapter 24 driver formula used backwards, read = sign*true + zero."""
    sign = np.ones(6) if sign is None else np.asarray(sign, float)
    zero = np.zeros(6) if zero is None else np.asarray(zero, float)
    folder.mkdir(parents=True, exist_ok=True)
    wide_height, wide_width = int(HEIGHT * MARGIN), int(WIDTH * MARGIN)
    fovy = 2 * np.rad2deg(np.arctan(wide_height / 2 / K_TRUE[1, 1]))
    xml = f"""
<mujoco>
  <visual><global offwidth="{wide_width}" offheight="{wide_height}"/></visual>
  <asset><texture type="skybox" builtin="flat" rgb1="0.55 0.6 0.65" width="32" height="32"/>
    <texture name="board" type="2d" file="board.png"/><material name="board" texture="board"/></asset>
  <worldbody>
    <light pos="0 0 2" dir="0 0 -1" directional="true"/>
    <camera name="cam" pos="0 0 0" xyaxes="1 0 0 0 1 0" fovy="{fovy}"/>
    <body name="board" mocap="true"><geom type="box" size="{HALF_WIDTH} {HALF_HEIGHT} 0.002" material="board"/></body>
  </worldbody>
</mujoco>"""
    model = mujoco.MjModel.from_xml_string(xml, assets={"board.png": png_bytes(board_image())})
    data = mujoco.MjData(model)
    record, rng = [], np.random.default_rng(seed + 1)
    with mujoco.Renderer(model, wide_height, wide_width) as renderer:
        for i, angles in enumerate(pick_poses(count, seed)):
            T_camera_board = np.linalg.inv(dh_forward_kinematics(np.deg2rad(angles)) @ X_TRUE) @ transform(np.eye(3), BOARD_CENTER)  # noqa: N806
            data.mocap_pos[0] = R_MJ_CV @ T_camera_board[:3, 3]
            data.mocap_quat[0] = Rotation.from_matrix(R_MJ_CV @ T_camera_board[:3, :3]).as_quat(scalar_first=True)
            mujoco.mj_forward(model, data)
            renderer.update_scene(data, camera="cam")
            photo = apply_distortion(renderer.render())
            cv2.imwrite(str(folder / f"{i:02d}.png"), cv2.cvtColor(photo, cv2.COLOR_RGB2BGR))
            reading = sign * angles + zero + (rng.normal(0, angle_noise_deg, 6) if angle_noise_deg else 0.0)
            record.append({"photo": f"{i:02d}.png", "angles_deg": [round(float(a), 2) for a in reading]})   # as many digits as the arm reads
    (folder / "record.json").write_text(json.dumps(record, ensure_ascii=False, indent=1))


TRUTH = {"K": K_TRUE, "dist": DIST_TRUE, "X": X_TRUE}
