# English rewrite of the course repository file src/06-urdf/lab25_host.py (instructor lab file, commit cf9b115; not in the textbook repository)
"""Session 25 hands-on run (lab version, host uv environment): double the shoulder torque, make the forearm twice as heavy.

[Revised] The lab file the original deck uses was missing from the course folder, so it was written anew from the presenter notes.
Run (Windows PowerShell, from the 06-urdf folder):
    uv run python lab25_host.py
Expected output:
    correct URDF, 0.2Nm : shoulder 97.7 deg, elbow -131.3 deg (the same as b08)
    correct URDF, 0.4Nm : shoulder 146.6 deg, elbow 7.9 deg (not double)
    forearm 0.6kg, 0.2Nm: shoulder 66.4 deg, elbow -135.1 deg
"""
from pathlib import Path

import mujoco
import numpy as np


def after_one_second(urdf_text: str, torque: float) -> np.ndarray:
    """[shoulder, elbow] angles (deg) after applying torque (Nm) to the shoulder for 1 second. The elbow is free, with no torque."""
    model = mujoco.MjModel.from_xml_string(urdf_text)
    data = mujoco.MjData(model)
    data.qfrc_applied[0] = torque                       # degree of freedom 0 = shoulder
    while data.time < 1.0:                            # 500 steps of timestep 0.002 s
        mujoco.mj_step(model, data)
    return np.rad2deg(data.qpos)


text = Path(__file__).with_name("two_link_arm.urdf").read_text(encoding="utf-8")
heavy_forearm = text.replace('<mass value="0.3"/>', '<mass value="0.6"/>')   # change only the forearm mass
for name, content, torque in [("correct URDF, 0.2Nm ", text, 0.2),
                              ("correct URDF, 0.4Nm ", text, 0.4),
                              ("forearm 0.6kg, 0.2Nm", heavy_forearm, 0.2)]:
    shoulder, elbow = after_one_second(content, torque)
    print(f"{name}: shoulder {shoulder:6.1f} deg, elbow {elbow:6.1f} deg")
