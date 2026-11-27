# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c04/b18_contacts.py
import matplotlib.pyplot as plt
import mujoco
import numpy as np

plt.rcParams["axes.unicode_minus"] = False

xml = """
<mujoco>
  <worldbody>
    <geom name="floor" type="plane" size="2 2 0.1"/>
    <body name="box" pos="0 0 0.3">
      <freejoint/>
      <geom name="box_geom" type="box" size="0.1 0.1 0.05" mass="2"/>
    </body>
  </worldbody>
</mujoco>
"""
model = mujoco.MjModel.from_xml_string(xml)
data = mujoco.MjData(model)
force = np.zeros(6)
times, heights, normal_forces = [], [], []
while data.time < 1.0:
    mujoco.mj_step(model, data)
    if data.ncon > 0 and not any(normal_forces):     # look into the contacts at the first touch
        print(f"first contact at {data.time:.3f} s, contacts {data.ncon}")
        for c in data.contact[:data.ncon]:
            name1 = mujoco.mj_id2name(model, mujoco.mjtObj.mjOBJ_GEOM, c.geom1)
            name2 = mujoco.mj_id2name(model, mujoco.mjtObj.mjOBJ_GEOM, c.geom2)
            print(f"  {name1}-{name2}: position {np.round(c.pos, 3) + 0.0}, distance {c.dist:+.4f} m, normal {c.frame[:3]}")
    total = 0.0
    for i in range(data.ncon):
        mujoco.mj_contactForce(model, data, i, force)   # in the contact frame: [normal, tangent 1, tangent 2, three torques]
        total += force[0]
    times.append(data.time)
    heights.append(data.qpos[2])
    normal_forces.append(total)

peak = int(np.argmax(normal_forces))
weight = 2 * 9.81
print(f"largest normal force {normal_forces[peak]:.0f} N ({times[peak]:.3f} s), {normal_forces[peak] / weight:.0f} times the weight")
print(f"after 1 s: contacts {data.ncon}, total normal force {normal_forces[-1]:.3f} N, weight mg = {weight:.3f} N")

fig, (top, bottom) = plt.subplots(2, 1, figsize=(7, 4), sharex=True)
top.plot(times, heights)
top.set_ylabel("box center height (m)")
bottom.plot(times, normal_forces, color="tab:red")
bottom.axhline(weight, color="gray", linestyle="--", linewidth=1)
bottom.set_ylabel("total normal force (N)")
bottom.set_xlabel("time (s)")
fig.tight_layout()
fig.savefig("impact.png", dpi=200)
print("saved: impact.png")
