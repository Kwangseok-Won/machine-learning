# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c04/b03_model_data.py
import mujoco

xml = """
<mujoco>
  <worldbody>
    <body name="ball" pos="0 0 1">
      <freejoint/>
      <geom type="sphere" size="0.1"/>
    </body>
  </worldbody>
</mujoco>
"""
model = mujoco.MjModel.from_xml_string(xml)       # the blueprint: shapes, masses, rules
data_a = mujoco.MjData(model)                     # one board
data_b = mujoco.MjData(model)                     # another board made from the same blueprint

for _ in range(250):                              # advance only board a by 0.5 s (250 steps)
    mujoco.mj_step(model, data_a)
print(f"a: {data_a.time:.1f} s, height {data_a.qpos[2]:.3f} m")
print(f"b: {data_b.time:.1f} s, height {data_b.qpos[2]:.3f} m")

mujoco.mj_resetData(model, data_a)                # put the board back to its initial state
print(f"a after reset: {data_a.time:.1f} s, height {data_a.qpos[2]:.3f} m")

model.opt.gravity[2] = -1.62                      # changing a rule (moon gravity) applies to every board
for _ in range(250):
    mujoco.mj_step(model, data_a)
print(f"a after 0.5 s on the moon: height {data_a.qpos[2]:.3f} m")
