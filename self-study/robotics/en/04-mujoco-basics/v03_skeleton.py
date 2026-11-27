# English rewrite of the course repository file src/04-mujoco-basics/v03_skeleton.py (instructor supplement, commit 8f282a7; not in the textbook repository)
"""Day-2 supplementary example: the basic skeleton of every MuJoCo program (slide 21, "basic skeleton code").

Sends target angles (shoulder 30 deg, elbow 60 deg) to the 2-joint arm of arm_scene.py,
runs 2 seconds, then reads the joint angles and the tip position.

How to run (inside the 04-mujoco-basics folder):
    python v03_skeleton.py
Output:
    joints [30. 60.] deg | tip [0.26  0.4   0.45]
"""
import mujoco
import numpy as np

from arm_scene import XML  # the XML text inside arm_scene.py


def run_skeleton(targets_deg=(30.0, 60.0), seconds: float = 2.0) -> tuple[np.ndarray, np.ndarray]:
    """Move the arm in the order blueprint -> state -> loop (command, step) -> read.

    Args:
        targets_deg: (shoulder, elbow) target angles (degrees).
        seconds: simulated time (seconds).

    Returns:
        Tuple (2 joint angles in degrees, tip position x, y, z).
    """
    model = mujoco.MjModel.from_xml_string(XML)     # (2) blueprint (once)
    data = mujoco.MjData(model)                     # (3) state (all joints start at 0 deg)
    command = np.deg2rad(targets_deg)               # (4) target angles in radians
    while data.time < seconds - 1e-9:               # (5) 2 s = 1000 steps
        data.ctrl[:] = command                      # (6) put the targets into the 2 motors
        mujoco.mj_step(model, data)                 # (7) advance 0.002 s
    mujoco.mj_forward(model, data)                  # recompute the tip position (xpos) for the current angles
    return np.rad2deg(data.qpos[:2]), data.site("tip").xpos.copy()   # (8) read


if __name__ == "__main__":
    joints_deg, tip = run_skeleton()
    print("joints", np.round(joints_deg, 1), "deg | tip", np.round(tip, 3))
