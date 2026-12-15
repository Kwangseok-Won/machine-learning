# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c09/b17_hand_eye.py
import mujoco
import numpy as np
from scipy.spatial.transform import Rotation

from aruco_marker import marker_parts, marker_pose, pose_difference
from hand_eye import hand_eye_calibrate
from rotation_tools import Rx, Rz, clean
from vision_scene import capture, look_at, make_K, scene_xml, transform, xyaxes_text

# The true mounting (the robot does not know it): 5 cm to the side of the hand tip, 2 cm back, turned 90 degrees and tilted 15 degrees
T_HAND_CAMERA_TRUE = transform(Rz(90) @ Rx(-15), [0.05, 0.0, -0.02])
MARKER_POS = [0.7, -0.3, 0.751]
assets, body, files = marker_parts(MARKER_POS, yaw_deg=10)
hand = (f'<body name="hand" mocap="true"><geom type="box" size="0.02 0.02 0.04" pos="-0.02 0 -0.06" rgba="0.3 0.3 0.3 1"/>'
        f'<camera name="wrist" pos="{" ".join(map(str, T_HAND_CAMERA_TRUE[:3, 3]))}" '
        f'xyaxes="{xyaxes_text(T_HAND_CAMERA_TRUE[:3, :3])}" fovy="60"/></body>')
model = mujoco.MjModel.from_xml_string(scene_xml(body + hand, assets), assets=files)
data = mujoco.MjData(model)
K = make_K(60)

rng = np.random.default_rng(0)
hand_poses, marker_poses = [], []
for _ in range(12):
    # Move the hand around so the marker stays in view. The robot knows this value (T_world_hand) from forward kinematics
    eye_pos = np.array(MARKER_POS) + [*rng.uniform(-0.15, 0.15, 2), rng.uniform(0.25, 0.4)]
    R_eye = look_at(eye_pos, np.array(MARKER_POS) + [*rng.uniform(-0.04, 0.04, 2), 0]) @ Rz(rng.uniform(-60, 60))
    T_world_hand = transform(R_eye, eye_pos) @ np.linalg.inv(T_HAND_CAMERA_TRUE)
    data.mocap_pos[1] = T_world_hand[:3, 3]                     # mocap 0 is the marker, 1 is the hand
    data.mocap_quat[1] = Rotation.from_matrix(T_world_hand[:3, :3]).as_quat(scalar_first=True)
    color, _ = capture(model, data, "wrist")
    T_camera_marker = marker_pose(color, K)
    if T_camera_marker is not None:
        hand_poses.append(T_world_hand)
        marker_poses.append(T_camera_marker)

T_hand_camera = hand_eye_calibrate(hand_poses, marker_poses)
print(f"Usable poses: {len(hand_poses)}")
print("Estimated camera position (hand frame):", clean(T_hand_camera[:3, 3]), "/ true:", clean(T_HAND_CAMERA_TRUE[:3, 3]))
position_error, angle_error = pose_difference(T_hand_camera, T_HAND_CAMERA_TRUE)
print(f"Error: position {position_error:.2f}cm, orientation {angle_error:.2f}deg")

# A check without the truth: compute the 'marker position in the world frame' from each pose and see how closely they gather
markers_world = np.array([(T_hand @ T_hand_camera @ T_marker)[:3, 3] for T_hand, T_marker in zip(hand_poses, marker_poses)])
print("Spread of the marker positions computed from each pose (standard deviation, mm):", clean(markers_world.std(axis=0) * 1000, 1))

qx, qy, qz, qw = Rotation.from_matrix(T_hand_camera[:3, :3]).as_quat()
x, y, z = T_hand_camera[:3, 3]
print("To register it as a static transform of chapter 6:")
print(f"ros2 run tf2_ros static_transform_publisher --x {x:.4f} --y {y:.4f} --z {z:.4f} "
      f"--qx {qx:.4f} --qy {qy:.4f} --qz {qz:.4f} --qw {qw:.4f} --frame-id link6 --child-frame-id camera")
