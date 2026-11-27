# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c04/b21_speed.py
import time

import mujoco


def realtime_factor(xml: str, n_steps: int = 5000) -> float:
    """Simulated time divided by the real time the computation took."""
    model = mujoco.MjModel.from_xml_string(xml)
    data = mujoco.MjData(model)
    start = time.perf_counter()
    for _ in range(n_steps):
        mujoco.mj_step(model, data)
    return data.time / (time.perf_counter() - start)


pendulum = """<mujoco><worldbody><body pos="0 0 1"><joint type="hinge" axis="0 1 0"/>
<geom type="capsule" fromto="0 0 0 0 0 -0.5" size="0.02"/></body></worldbody></mujoco>"""

# A scene that pours 20 boxes: many contacts, so it is on the heavy side to compute
boxes = "".join(
    f'<body pos="{(i % 5) * 0.25 - 0.5} {(i // 5) * 0.25 - 0.4} {0.3 + 0.1 * i}"><freejoint/>'
    f'<geom type="box" size="0.08 0.08 0.08" mass="0.5"/></body>'
    for i in range(20)
)
boxes_scene = f'<mujoco><worldbody><geom type="plane" size="3 3 0.1"/>{boxes}</worldbody></mujoco>'

print(f"one pendulum    : about {realtime_factor(pendulum):,.0f} times real time")
print(f"pouring 20 boxes: about {realtime_factor(boxes_scene):,.0f} times real time")
