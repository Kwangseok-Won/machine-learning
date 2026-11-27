# English rewrite of the course repository file src/04-mujoco-basics/v04_joint_vs_actuator.py (instructor supplement, commit 8f282a7; not in the textbook repository)
"""Day-2 supplementary example: a joint and an actuator are different things (slide 35).

Hold the same 2-joint arm (vertical plane, with gravity) level, then let go.
  - joints only: a joint only "allows turning". It cannot hold the arm up, so the arm sags.
  - joints + position actuators: they push to keep 0 deg, so the arm sags only a little.

How to run (inside the 04-mujoco-basics folder):
    python v04_joint_vs_actuator.py           # print the angles after 1 second
    python v04_joint_vs_actuator.py --image   # also save a picture (v04_joint_vs_actuator.png)
Output:
    joints only : after 1 s shoulder -28.7 deg, elbow -35.4 deg
    actuators   : after 1 s shoulder -2.9 deg, elbow -1.6 deg
"""
import argparse

import mujoco
import numpy as np

TEMPLATE = """
<mujoco>
  <visual><global offwidth="800" offheight="600"/></visual>
  <asset>
    <texture type="skybox" builtin="gradient" rgb1="0.97 0.98 0.98" rgb2="0.85 0.9 0.9" width="256" height="256"/>
    <texture name="grid" type="2d" builtin="checker" rgb1="0.8 0.85 0.85" rgb2="0.92 0.94 0.94" width="256" height="256"/>
    <material name="floor_mat" texture="grid" texrepeat="6 6"/>
  </asset>
  <option timestep="0.002" integrator="implicitfast"/>
  <worldbody>
    <light pos="0 -1.5 2.5" dir="0 0.6 -1"/>
    <geom type="plane" size="2 2 0.1" material="floor_mat"/>
    <geom type="box" pos="0 0 0.4" size="0.04 0.04 0.4" rgba="0.35 0.38 0.4 1"/>   <!-- post -->
    <body pos="0 0 0.85">
      <joint name="shoulder" type="hinge" axis="0 -1 0" damping="0.05"/>
      <geom type="capsule" fromto="0 0 0 0.3 0 0" size="0.025" mass="0.5" rgba="0.05 0.42 0.44 1"/>
      <body pos="0.3 0 0">
        <joint name="elbow" type="hinge" axis="0 -1 0" damping="0.05"/>
        <geom type="capsule" fromto="0 0 0 0.25 0 0" size="0.022" mass="0.3" rgba="0.3 0.65 0.62 1"/>
        <geom type="sphere" pos="0.25 0 0" size="0.035" mass="0.2" rgba="0.95 0.78 0.2 1"/>
      </body>
    </body>
  </worldbody>
  {actuators}
</mujoco>"""

# With actuators: a position motor on both joints (they push to keep the 0 deg target)
ACTUATORS = ('<actuator><position joint="shoulder" kp="60" dampratio="1"/>'
             '<position joint="elbow" kp="30" dampratio="1"/></actuator>')


def measure_sag(motors: bool, seconds: float = 1.0, snapshots: bool = False):
    """Release the arm from level (0 deg), run for `seconds`, and return the joint angles.

    Args:
        motors: True adds the two position actuators. False means joints only.
        seconds: simulated time (seconds).
        snapshots: True also returns two images (number arrays), at 0 s and at the last moment.

    Returns:
        Joint angles (degrees) as an array [shoulder, elbow]. With snapshots=True, (angles, [image_0, image_end]).
    """
    model = mujoco.MjModel.from_xml_string(TEMPLATE.replace("{actuators}", ACTUATORS if motors else ""))
    data = mujoco.MjData(model)
    images = []
    if snapshots:
        renderer = mujoco.Renderer(model, 400, 400)
        camera = mujoco.MjvCamera()
        camera.lookat[:] = [0.2, 0, 0.6]
        camera.distance, camera.azimuth, camera.elevation = 1.9, 90, -8
        mujoco.mj_forward(model, data)
        renderer.update_scene(data, camera=camera)
        images.append(renderer.render())
    while data.time < seconds - 1e-9:
        if model.nu:
            data.ctrl[:] = [0.0, 0.0]                # target: both joints at 0 deg (level)
        mujoco.mj_step(model, data)
    angles = np.rad2deg(data.qpos.copy())
    if snapshots:
        mujoco.mj_forward(model, data)
        renderer.update_scene(data, camera=camera)
        images.append(renderer.render())
        renderer.close()
        return angles, images
    return angles


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="joints only vs joints + actuators")
    parser.add_argument("--image", action="store_true", help="save a picture")
    args = parser.parse_args()
    for name, motors in [("joints only", False), ("actuators", True)]:
        result = measure_sag(motors, snapshots=args.image)
        angles = result[0] if args.image else result
        print(f"{name:12s}: after 1 s shoulder {angles[0]:.1f} deg, elbow {angles[1]:.1f} deg")
        if args.image:
            if not motors:
                left = result[1]                          # [0 s, 1 s] (joints only)
            else:
                from PIL import Image
                Image.fromarray(np.hstack([left[0], left[1], result[1][1]])).save("v04_joint_vs_actuator.png")
                print("image saved: v04_joint_vs_actuator.png (from the left: 0 s, joints only 1 s, actuators 1 s)")
