# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c04/b07_step_forward.py
import mujoco

xml = """
<mujoco>
  <worldbody>
    <body pos="0 0 1"><freejoint/><geom type="sphere" size="0.1"/></body>
  </worldbody>
</mujoco>
"""
model = mujoco.MjModel.from_xml_string(xml)
data = mujoco.MjData(model)

for _ in range(3):
    mujoco.mj_forward(model, data)              # compute from the current state only: time stays the same
print(f"mj_forward 3 times: time {data.time}, height {data.qpos[2]}, z acceleration {data.qacc[2]:.2f}")

for _ in range(100):
    mujoco.mj_step(model, data)                 # compute, then take one step forward
print(f"mj_step 100 times: time {data.time:.3f}")
print(f"  state qpos z     : {data.qpos[2]:.4f}")
print(f"  computed xpos z  : {data.body(1).xpos[2]:.4f}  <- position one step earlier")
mujoco.mj_forward(model, data)                  # compute again from the current state
print(f"  after forward    : {data.body(1).xpos[2]:.4f}")

data.qpos[2] = 0.3                              # the same happens when you change the state directly
print("xpos z right after changing qpos:", round(float(data.body(1).xpos[2]), 4))
mujoco.mj_forward(model, data)
print("xpos z after forward            :", round(float(data.body(1).xpos[2]), 4))
