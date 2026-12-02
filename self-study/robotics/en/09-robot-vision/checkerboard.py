# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c09/%EC%B2%B4%EC%BB%A4%EB%B3%B4%EB%93%9C.py
"""Section 9.3: tools that photograph a checkerboard in many poses and apply a known lens distortion."""
import cv2
import mujoco
import numpy as np
from scipy.spatial.transform import Rotation

from vision_scene import make_K, png_bytes

HEIGHT, WIDTH = 480, 640
K_TRUE = make_K(50)                                   # the true intrinsic matrix of this camera
DIST_TRUE = np.array([-0.28, 0.08, 0.0, 0.0, 0.0])    # the true distortion coefficients k1, k2, p1, p2, k3
SQUARES = (9, 7)                                       # 9 squares across, 7 down -> inner corners 8x6
SQUARE_SIZE = 0.03                                     # one square is 3 cm
MARGIN = 1.4                                           # how much wider we photograph, so the distorted image is filled to the edges


def board_image(pixels_per_square: int = 40) -> np.ndarray:
    """A checkerboard image with a white border one square thick."""
    across, down = SQUARES
    image = np.full(((down + 2) * pixels_per_square, (across + 2) * pixels_per_square, 3), 255, np.uint8)
    for row in range(down):
        for col in range(across):
            if (row + col) % 2 == 0:
                image[(row + 1) * pixels_per_square:(row + 2) * pixels_per_square, (col + 1) * pixels_per_square:(col + 2) * pixels_per_square] = 0
    return image


def apply_distortion(wide_photo: np.ndarray) -> np.ndarray:
    """From a wide photo without distortion, make the photo a lens with DIST_TRUE would have taken."""
    v, u = np.mgrid[0:HEIGHT, 0:WIDTH].astype(np.float32)
    distorted_pixels = np.stack([u.ravel(), v.ravel()], axis=1)[:, None, :]
    normalized = cv2.undistortPoints(distorted_pixels, K_TRUE, DIST_TRUE).reshape(HEIGHT, WIDTH, 2)   # the direction each pixel came from
    f, wide_cx, wide_cy = K_TRUE[0, 0], (WIDTH * MARGIN - 1) / 2, (HEIGHT * MARGIN - 1) / 2
    map_x = (f * normalized[..., 0] + wide_cx).astype(np.float32)
    map_y = (f * normalized[..., 1] + wide_cy).astype(np.float32)
    return cv2.remap(wide_photo, map_x, map_y, cv2.INTER_LINEAR)


def board_photos(count: int, spread: float = 1.0, distance=(0.45, 0.8), distort: bool = True, seed: int = 0) -> list[np.ndarray]:
    """Photograph the checkerboard in several poses in front of the camera. With a small spread it sits only in the middle of the image."""
    wide_height, wide_width = int(HEIGHT * MARGIN), int(WIDTH * MARGIN)
    half_width, half_height = (SQUARES[0] + 2) * SQUARE_SIZE / 2, (SQUARES[1] + 2) * SQUARE_SIZE / 2
    fovy = 2 * np.rad2deg(np.arctan(wide_height / 2 / K_TRUE[1, 1]))      # same focal length, only a wider view
    xml = f"""
<mujoco>
  <visual><global offwidth="{wide_width}" offheight="{wide_height}"/></visual>
  <asset><texture type="skybox" builtin="flat" rgb1="0.55 0.6 0.65" width="32" height="32"/>
    <texture name="board" type="2d" file="board.png"/><material name="board" texture="board"/></asset>
  <worldbody>
    <light pos="0 0 2" dir="0 0 -1"/>
    <camera name="cam" pos="0 0 0" xyaxes="1 0 0 0 1 0" fovy="{fovy}"/>
    <body name="board" mocap="true"><geom type="box" size="{half_width} {half_height} 0.002" material="board"/></body>
  </worldbody>
</mujoco>"""
    model = mujoco.MjModel.from_xml_string(xml, assets={"board.png": png_bytes(board_image())})
    data = mujoco.MjData(model)
    rng = np.random.default_rng(seed)
    photos = []
    with mujoco.Renderer(model, wide_height, wide_width) as renderer:
        for _ in range(count):
            direction = rng.uniform(-1, 1, 2) * [0.6, 0.45] * spread      # the direction in which the board center appears
            depth = rng.uniform(*distance)
            data.mocap_pos[0] = [*(direction * depth), -depth]
            tilt = Rotation.from_euler("xyz", rng.uniform(-30, 30, 3) * [1, 1, 0.5], degrees=True)
            data.mocap_quat[0] = tilt.as_quat(scalar_first=True)
            mujoco.mj_forward(model, data)
            renderer.update_scene(data, camera="cam")
            wide = renderer.render()
            center = wide[(wide_height - HEIGHT) // 2:][:HEIGHT, (wide_width - WIDTH) // 2:][:, :WIDTH]
            photos.append(apply_distortion(wide) if distort else center.copy())
    return photos
