# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c04/b24_arm_push.py
import mujoco
import numpy as np

from arm_scene import XML
from frame_tools import frame_grid

model = mujoco.MjModel.from_xml_string(XML)
data = mujoco.MjData(model)
block_id = model.geom("block").id
floor_and_table = {model.geom("floor").id, model.geom("table").id}


def geoms_touching_block() -> set[int]:
    """Ids of the geoms touching the box right now."""
    pairs = ({c.geom1, c.geom2} for c in data.contact[:data.ncon])
    return {g for pair in pairs if block_id in pair for g in pair - {block_id}}


events = {}
snapshot_times = [0.0, 0.4, 0.9, 1.2, 1.5, 2.5]
frames = []
with mujoco.Renderer(model, 240, 320) as renderer:
    while data.time < 2.5 + 1e-9:
        if len(frames) < len(snapshot_times) and data.time >= snapshot_times[len(frames)] - 1e-9:
            mujoco.mj_forward(model, data)
            renderer.update_scene(data, camera="overview")
            frames.append(renderer.render())
        ratio = min(data.time / 2.0, 1.0)                     # move the target from 0 to 100 deg little by little over 2 s
        data.ctrl[:] = [np.deg2rad(100 * ratio), 0.0]
        mujoco.mj_step(model, data)
        touching = geoms_touching_block()
        if touching - floor_and_table:                        # anything that is not the floor or the table = the arm
            events.setdefault("arm", data.time)
        if model.geom("floor").id in touching:
            events.setdefault("floor", data.time)

print(f"first time the arm touches the box: {events['arm']:.3f} s")
print(f"first time the box touches the floor: {events['floor']:.3f} s")
print("final box position:", np.round(data.body("block").xpos, 3))
frame_grid(frames, [f"{t:.1f} s" for t in snapshot_times], "arm_push_frames.png")
print("saved: arm_push_frames.png")
