# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c10/%EC%82%AC%EB%9E%8C%EC%9E%A5%EB%A9%B4.py
"""Chapter 10: a scene that dresses 3D keypoints in capsules and draws a 'synthetic person' with MuJoCo."""
import numpy as np

from skeleton_tools import INDEX

SKIN, SHIRT, PANTS = "0.85 0.65 0.5 1", "0.2 0.4 0.75 1", "0.25 0.25 0.3 1"


def capsule(points: np.ndarray, name_a: str, name_b: str, radius: float, rgba: str) -> str:
    a, b = points[INDEX[name_a]], points[INDEX[name_b]]
    return (f'<geom type="capsule" fromto="{a[0]:.4f} {a[1]:.4f} {a[2]:.4f} {b[0]:.4f} {b[1]:.4f} {b[2]:.4f}" '
            f'size="{radius}" rgba="{rgba}"/>')


def human_xml(points: np.ndarray, camera_pos, camera_x_axis, camera_up_axis, fovy_deg: float) -> str:
    """Build a person-shaped scene from 17x3 keypoints. The camera is placed by its position, x axis and up axis."""
    shoulder_mid = (points[INDEX["left_shoulder"]] + points[INDEX["right_shoulder"]]) / 2
    hip_mid = (points[INDEX["left_hip"]] + points[INDEX["right_hip"]]) / 2
    head = (points[INDEX["left_ear"]] + points[INDEX["right_ear"]]) / 2 + [0.0, 0.0, 0.02]
    body = [capsule(points, "left_shoulder", "right_shoulder", 0.06, SHIRT), capsule(points, "left_hip", "right_hip", 0.08, PANTS)]
    body.append(f'<geom type="capsule" fromto="{hip_mid[0]} 0 {hip_mid[2] + 0.05} '
                f'{shoulder_mid[0]} 0 {shoulder_mid[2] - 0.05}" size="0.15" rgba="{SHIRT}"/>')
    body.append(f'<geom type="capsule" fromto="0 0 {shoulder_mid[2]} 0 0 {head[2] - 0.08}" size="0.045" rgba="{SKIN}"/>')
    body.append(f'<geom type="ellipsoid" pos="{head[0]} {head[1]} {head[2]}" size="0.095 0.08 0.11" rgba="{SKIN}"/>')
    for side in ["left", "right"]:
        body.append(capsule(points, side + "_shoulder", side + "_elbow", 0.045, SHIRT))
        body.append(capsule(points, side + "_elbow", side + "_wrist", 0.035, SKIN))
        body.append(capsule(points, side + "_hip", side + "_knee", 0.07, PANTS))
        body.append(capsule(points, side + "_knee", side + "_ankle", 0.055, PANTS))
        hand = points[INDEX[side + "_wrist"]]
        body.append(f'<geom type="sphere" pos="{hand[0]} {hand[1]} {hand[2]}" size="0.045" rgba="{SKIN}"/>')
        foot = points[INDEX[side + "_ankle"]]
        body.append(f'<geom type="box" pos="{foot[0] + 0.06} {foot[1]} 0.04" size="0.11 0.045 0.04" rgba="0.15 0.1 0.1 1"/>')
    x, up = camera_x_axis, camera_up_axis
    return f"""
<mujoco>
  <visual><global offwidth="640" offheight="480"/></visual>
  <asset>
    <texture type="skybox" builtin="gradient" rgb1="0.95 0.95 1" rgb2="0.6 0.7 0.8" width="256" height="256"/>
    <texture name="grid" type="2d" builtin="checker" rgb1="0.55 0.55 0.5" rgb2="0.75 0.75 0.7" width="256" height="256"/>
    <material name="floor_mat" texture="grid" texrepeat="8 8"/>
  </asset>
  <worldbody>
    <light pos="2 1 4" dir="-0.4 -0.2 -1"/>
    <geom type="plane" size="5 5 0.1" material="floor_mat"/>
    <camera name="cam" pos="{camera_pos[0]} {camera_pos[1]} {camera_pos[2]}" fovy="{fovy_deg}"
            xyaxes="{x[0]} {x[1]} {x[2]} {up[0]} {up[1]} {up[2]}"/>
    {chr(10).join(body)}
  </worldbody>
</mujoco>"""
