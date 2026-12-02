# English rewrite of the course repository file src/09-robot-vision/실물보정.py (class file, commit 1143bf5; not in the textbook repository)
"""Section 9.10: calibrate the wrist camera of a real myCobot 280. One set of photos serves both the camera calibration and the hand-eye calibration.

pymycobot is only needed with the real arm, so it is not in the examples/vol3 environment. On the computer the arm is plugged into, add it like this.
  uv run --project examples/vol3 --with pymycobot==4.0.7 python real_calibration.py check [port]
check:   release the servos and see, with the arm stretched straight, whether get_angles() is near 0 and whether each joint's + direction matches the DH of section 6.10.
  If not, write the values into joint_sign and joint_zero of the chapter 24 driver settings (config/tidy.yaml).
collect: (same beginning) real_calibration.py collect record_folder [port] [camera_number]
  One person supports and moves the arm, the other presses Enter. The servos lock only at the moment of capture, so the photo and the angles belong to the same pose.
solve:   uv run --project examples/vol3 python real_calibration.py solve record_folder [tidy.yaml]
  Find K, the distortion coefficients and T_flange_camera, and leave camera_info.yaml and hand_eye.json in the folder.
  Given tidy.yaml, convert the angles to sign*(read angle - zero) exactly as the driver does before they go into forward kinematics.
"""
import json
import sys
import time
from pathlib import Path

import cv2
import numpy as np
import yaml
from scipy.spatial.transform import Rotation

from hand_eye import hand_eye_calibrate
from mycobot_urdf import dh_forward_kinematics
from vision_scene import transform

# Measure the printed board with a ruler and correct these. One side of the inner corners must be odd, so turning the board 180 degrees cannot confuse the order
INNER_CORNERS = (9, 6)          # inner corners across x down (10x7 in squares)
SQUARE_SIZE = 0.02              # m
BOARD_POINTS = np.zeros((INNER_CORNERS[0] * INNER_CORNERS[1], 3), np.float32)
BOARD_POINTS[:, :2] = np.mgrid[0:INNER_CORNERS[0], 0:INNER_CORNERS[1]].T.reshape(-1, 2) * SQUARE_SIZE
CRITERIA = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 30, 0.001)
MIN_PHOTOS = 12                 # with fewer photos found than this, do not solve
LOCK_WAIT_S = 0.5               # time to wait after locking the servos for the arm's shaking to settle (s)
SHAKE_LIMIT_DEG = 0.5           # if the angles before and after the capture differ by more than this (deg), drop that photo
ZERO_LIMIT_DEG = 3.0            # if the straight pose reads larger than this (deg), suspect the zero
def find_corners(photo: np.ndarray) -> np.ndarray | None:
    gray = cv2.cvtColor(photo, cv2.COLOR_BGR2GRAY)
    found, corners = cv2.findChessboardCorners(gray, INNER_CORNERS)
    return cv2.cornerSubPix(gray, corners, (5, 5), (-1, -1), CRITERIA) if found else None


def joint_settings(path: Path | None) -> tuple[np.ndarray, np.ndarray]:
    """Read joint_sign and joint_zero from the chapter 24 driver settings. Without a file, sign +1 and zero 0."""
    if path is None:
        return np.ones(6), np.zeros(6)
    params = yaml.safe_load(path.read_text())["mycobot_driver"]["ros__parameters"]
    return np.array(params["joint_sign"], float), np.array(params["joint_zero"], float)


def check(port: str = "/dev/ttyACM0") -> None:
    """Look at the zeros and directions before collecting. The board scatter is poor at catching a zero that is a few degrees off (section 9.10)."""
    from pymycobot import MyCobot280            # needed only with the real arm
    arm = MyCobot280(port, 115200)
    input("Support the arm with your hand. Releasing the servos makes the arm drop (the gripper servo may be released too). Press Enter when ready: ")
    arm.release_all_servos()
    try:
        input("Set the arm to the straight-up pose (section 6.10 figure: the 0-degree pose) and press Enter: ")
        zero = np.array(arm.get_angles(), float)
        print("Angles read in the 0-degree pose:", np.round(zero, 1), "<- joint_zero candidates")
        if np.abs(zero).max() > ZERO_LIMIT_DEG:
            print(f"  A joint reads more than {ZERO_LIMIT_DEG} degrees. Check the pose again, or write that value into joint_zero")
        for i in range(6):
            before = np.array(arm.get_angles(), float)
            input(f"Turn only joint {i + 1} in the + direction of section 6.10 (right-hand rule about z) by about 20 degrees and press Enter: ")
            change = float(arm.get_angles()[i] - before[i])
            print(f"  joint {i + 1}: {change:+.1f} deg -> joint_sign {'+1' if change > 0 else '-1'}")
    finally:
        input("Keep supporting the arm and press Enter to power the servos again: ")
        arm.focus_all_servos()


def capture_one(arm, cap: cv2.VideoCapture) -> tuple[np.ndarray | None, list | None]:
    """Lock the servos to hold the arm, read the photo and the angles together, and release again. Drop it if the angles before and after differ."""
    arm.focus_all_servos()
    time.sleep(LOCK_WAIT_S)
    try:
        before = arm.get_angles()
        for _ in range(5):                      # drop old frames queued in the camera buffer
            cap.read()
        ok, photo = cap.read()
        after = arm.get_angles()
    finally:
        arm.release_all_servos()
    if not ok or not all(isinstance(a, list) and len(a) == 6 for a in (before, after)):
        return None, None
    if np.abs(np.subtract(before, after)).max() > SHAKE_LIMIT_DEG:
        print("The arm moved during the capture")
        return None, None
    return photo, after


def collect(folder: Path, port: str = "/dev/ttyACM0", camera: int = 0) -> None:
    from pymycobot import MyCobot280            # needed only with the real arm
    folder.mkdir(parents=True, exist_ok=True)
    arm, cap = MyCobot280(port, 115200), cv2.VideoCapture(camera)
    record = []
    input("Support the arm with your hand. Releasing the servos makes the arm drop (the gripper servo may be released too). Press Enter when ready: ")
    arm.release_all_servos()
    try:
        while input(f"[{len(record)} photos] Point at the board and press Enter (q to stop). The servos lock during the capture: ").strip() != "q":
            photo, angles = capture_one(arm, cap)
            if photo is None:
                print("Could not read the photo or the angles. Again")
                continue
            corners = find_corners(photo)
            preview = photo.copy()
            cv2.drawChessboardCorners(preview, INNER_CORNERS, corners, corners is not None)
            cv2.imwrite(str(folder / "preview.png"), preview)      # OpenCV without a display, so check it in a file
            if corners is None:
                print("Board corners not found (see preview.png). Again, with the whole board in view")
                continue
            print(f"  Found {len(corners)} corners. Drawn in preview.png")
            name = f"{len(record):02d}.png"
            cv2.imwrite(str(folder / name), photo)
            record.append({"photo": name, "angles_deg": angles})
            (folder / "record.json").write_text(json.dumps(record, ensure_ascii=False, indent=1))
    finally:
        input("Keep supporting the arm and press Enter to power the servos again: ")
        arm.focus_all_servos()
        cap.release()


def photos_and_poses(folder: Path, sign: np.ndarray, zero: np.ndarray) -> tuple[list, list, tuple[int, int] | None]:
    """Pair the corners of each recorded photo with T_base_flange. Missing photos are skipped; the size comes from the first photo read."""
    corner_sets, hand_poses, size = [], [], None
    for entry in json.loads((folder / "record.json").read_text()):
        photo = cv2.imread(str(folder / entry["photo"]))
        if photo is None:
            print(f"Could not read {entry['photo']}, skipped")
            continue
        size = size or (photo.shape[1], photo.shape[0])
        corners = find_corners(photo)
        if corners is not None:
            corner_sets.append(corners)
            joints = sign * (np.array(entry["angles_deg"]) - zero)          # same formula as deg_to_rad of the chapter 24 driver
            hand_poses.append(dh_forward_kinematics(np.deg2rad(joints)))   # T_base_flange
    return corner_sets, hand_poses, size


def solve(folder: Path, sign: np.ndarray | None = None, zero: np.ndarray | None = None) -> dict:
    sign = np.ones(6) if sign is None else np.asarray(sign, float)
    zero = np.zeros(6) if zero is None else np.asarray(zero, float)
    corner_sets, hand_poses, size = photos_and_poses(folder, sign, zero)
    if len(corner_sets) < MIN_PHOTOS:
        raise SystemExit(f"Only {len(corner_sets)} photos with corners found. Collect more than {MIN_PHOTOS}")
    error, K, dist, rvecs, tvecs = cv2.calibrateCamera([BOARD_POINTS] * len(corner_sets), corner_sets, size, None, None,  # noqa: N806
                                                       flags=cv2.CALIB_FIX_K3)
    board_poses = [transform(cv2.Rodrigues(r)[0], t.ravel()) for r, t in zip(rvecs, tvecs)]   # T_camera_board
    X = hand_eye_calibrate(hand_poses, board_poses)  # noqa: N806                         # T_flange_camera
    # A check without the truth: the board is fixed on the desk, so the board positions computed from each pose must gather in one place
    boards_base = np.array([(T_hand @ X @ T_board)[:3, 3] for T_hand, T_board in zip(hand_poses, board_poses)])
    result = {"count": len(corner_sets), "reprojection_px": float(error), "K": K.tolist(), "dist": dist.ravel().tolist(),
              "T_flange_camera": X.tolist(), "board_scatter_mm": (boards_base.std(axis=0) * 1000).tolist(),
              "joint_sign": sign.tolist(), "joint_zero": zero.tolist()}
    (folder / "hand_eye.json").write_text(json.dumps(result, ensure_ascii=False, indent=1))
    (folder / "camera_info.yaml").write_text(camera_info_yaml(K, dist.ravel(), size))
    return result


def camera_info_yaml(K: np.ndarray, dist: np.ndarray, size: tuple[int, int]) -> str:  # noqa: N803
    """The layout ROS 2 camera_info_manager reads (the same fields the camera_calibration package writes)."""
    P = np.hstack([K, np.zeros((3, 1))])  # noqa: N806
    block = lambda name, rows, cols, values: (f"{name}:\n  rows: {rows}\n  cols: {cols}\n"
                                              f"  data: [{', '.join(f'{v:.6g}' for v in np.ravel(values))}]\n")
    return (f"image_width: {size[0]}\nimage_height: {size[1]}\ncamera_name: wrist_camera\n"
            + block("camera_matrix", 3, 3, K) + "distortion_model: plumb_bob\n"
            + block("distortion_coefficients", 1, 5, dist) + block("rectification_matrix", 3, 3, np.eye(3))
            + block("projection_matrix", 3, 4, P))


def static_transform_command(X: np.ndarray) -> str:  # noqa: N803
    qx, qy, qz, qw = Rotation.from_matrix(X[:3, :3]).as_quat()
    x, y, z = X[:3, 3]
    return (f"ros2 run tf2_ros static_transform_publisher --x {x:.4f} --y {y:.4f} --z {z:.4f} "
            f"--qx {qx:.4f} --qy {qy:.4f} --qz {qz:.4f} --qw {qw:.4f} --frame-id flange --child-frame-id camera")


if __name__ == "__main__":
    task, rest = sys.argv[1], sys.argv[2:]
    if task == "check":
        check(*rest[:1])
    elif task == "collect":
        collect(Path(rest[0]), *rest[1:2], *(int(c) for c in rest[2:3]))
    else:
        r = solve(Path(rest[0]), *joint_settings(Path(rest[1]) if len(rest) > 1 else None))
        print(f"{r['count']} photos, reprojection {r['reprojection_px']:.3f}px, board scatter {np.round(r['board_scatter_mm'], 1)}mm")
        print(static_transform_command(np.array(r["T_flange_camera"])))
