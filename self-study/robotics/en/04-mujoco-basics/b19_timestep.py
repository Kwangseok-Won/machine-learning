# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c04/b19_timestep.py
import matplotlib.pyplot as plt
import mujoco
import numpy as np

plt.rcParams["axes.unicode_minus"] = False

# A 1 kg ball on a spring (no gravity). Stiffness 10000 N/m, so it oscillates about 16 times per second
xml = """
<mujoco>
  <option timestep="{dt}" gravity="0 0 0"/>
  <worldbody>
    <body>
      <joint type="slide" axis="1 0 0" stiffness="10000"/>
      <geom type="sphere" size="0.05" mass="1"/>
    </body>
  </worldbody>
</mujoco>
"""
omega_n = np.sqrt(10000 / 1)                     # sqrt(k/m) = 100 rad/s
print(f"time for one oscillation: {2 * np.pi / omega_n:.4f} s, 2/omega = {2 / omega_n:.3f} s")

fig, axes = plt.subplots(1, 3, figsize=(9, 2.8))
for ax, dt in zip(axes, [0.002, 0.019, 0.021]):
    model = mujoco.MjModel.from_xml_string(xml.replace("{dt}", str(dt)))
    data = mujoco.MjData(model)
    data.qpos[0] = 0.1                           # pull 10 cm, then let go
    times, positions = [0.0], [0.1]
    while data.time < 0.5:
        mujoco.mj_step(model, data)
        times.append(data.time)
        positions.append(data.qpos[0])
    print(f"timestep {dt}: farthest within 0.5 s {np.max(np.abs(positions)):.3g} m")
    ax.plot(times, positions, marker=".", markersize=3)
    ax.set_title(f"timestep = {dt} s", fontsize=10)
    ax.set_xlabel("time (s)")
axes[0].set_ylabel("position (m)")
fig.tight_layout()
fig.savefig("timestep.png", dpi=200)
print("saved: timestep.png")
