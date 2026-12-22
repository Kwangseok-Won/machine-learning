"""The two rays that touch the pillar (0.7, 5.3), given to MuJoCo's ray function with the same bits on every machine.

usage: python one_ray.py

Start and direction are those of ray 45 of scan 36 and of ray 135 of scan 66 in settings B and C (equal in both, to the
bit). The pillar is a cylinder of radius 0.2 m and half height 0.5 m. -1 means: the ray does not hit it.
"""

import platform

import numpy as np

import mujoco

RAYS = {
    "scan 36, ray 45": (["0x1.0800000000001p+3", "0x1.6000000000000p+2"], ["-0x1.0000000000000p+0", "0x1.1a62633145c07p-53"]),
    "scan 66, ray 135": (["0x1.c000000000003p+0", "0x1.6000000000000p+2"], ["-0x1.0000000000000p+0", "-0x1.72cece675d1fdp-52"]),
}
model = mujoco.MjModel.from_xml_string(
    '<mujoco><worldbody><geom type="cylinder" pos="0.7 5.3 0.5" size="0.2 0.5"/></worldbody></mujoco>')
data = mujoco.MjData(model)
mujoco.mj_forward(model, data)
for name, (start, direction) in RAYS.items():
    point = np.array([*(float.fromhex(v) for v in start), 0.3])
    vector = np.array([*(float.fromhex(v) for v in direction), 0.0])
    hit = np.zeros(1, dtype=np.int32)
    distance = mujoco.mj_ray(model, data, point, vector, None, True, -1, hit)
    print(f"{platform.machine():7} MuJoCo {mujoco.__version__}, {name}: distance to the pillar {distance:.6f} m, geom {hit[0]}")
