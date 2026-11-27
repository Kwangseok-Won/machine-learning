# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c06/b08_inertia_matters_host.py
from pathlib import Path

import mujoco
import numpy as np

text = Path(__file__).with_name("two_link_arm.urdf").read_text()
cases = {
    "correct URDF": text,
    "center-of-mass origin left out": text.replace('<origin xyz="0.2 0 0"/>\n      <mass', '<mass'),
    "mass written in grams": text.replace('<mass value="0.5"/>', '<mass value="500"/>'),
}
for name, content in cases.items():
    model = mujoco.MjModel.from_xml_string(content)
    data = mujoco.MjData(model)
    data.qfrc_applied[0] = 0.2                        # a 0.2 Nm torque on the shoulder for 1 second
    while data.time < 1.0:
        mujoco.mj_step(model, data)
    shoulder, elbow = np.rad2deg(data.qpos)
    print(f"{name:30s}: after 1 s shoulder {shoulder:7.1f} deg, elbow {elbow:6.1f} deg")
