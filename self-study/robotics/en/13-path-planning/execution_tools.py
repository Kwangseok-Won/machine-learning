# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c13/%EC%8B%A4%ED%96%89%EB%8F%84%EA%B5%AC.py
"""Chapter 13 lab: simulate while feeding the target pose of each instant to the position actuators, and log the run."""
import mujoco
import numpy as np

from lab_scene import PILLARS, START_POSE, XML


def execute(target_fn, duration: float) -> dict[str, np.ndarray]:
    """target_fn(t) -> the joint targets at that time. Logs the time, joints, targets, tip, number of arm-pillar contacts and arm-pillar distance."""
    model = mujoco.MjModel.from_xml_string(XML())
    data = mujoco.MjData(model)
    data.qpos[:] = START_POSE
    mujoco.mj_forward(model, data)
    arm = {model.geom(f"arm{i}").id for i in (1, 2, 3)}
    pillars = {model.geom(f"pillar{i}").id for i in range(len(PILLARS))}
    log = {"time": [], "q": [], "target": [], "tip": [], "contacts": [], "distance": []}
    while data.time < duration - 1e-9:
        data.ctrl[:] = target_fn(data.time)
        mujoco.mj_step(model, data)
        mujoco.mj_forward(model, data)                    # bring contacts and positions up to the current state
        pairs = [{c.geom1, c.geom2} for c in data.contact[:data.ncon]]
        log["time"].append(data.time)
        log["q"].append(data.qpos.copy())
        log["target"].append(data.ctrl.copy())
        log["tip"].append(data.site("tip").xpos[:2].copy())
        log["contacts"].append(sum(1 for pair in pairs if pair & arm and pair & pillars))
        log["distance"].append(min(mujoco.mj_geomDistance(model, data, a, b, 1.0, None) for a in arm for b in pillars))
    return {k: np.array(v) for k, v in log.items()}
