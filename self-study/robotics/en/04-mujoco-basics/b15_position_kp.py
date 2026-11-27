# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c04/b15_position_kp.py
import matplotlib.pyplot as plt
import mujoco
import numpy as np

plt.rcParams["axes.unicode_minus"] = False

# A hanging pendulum (y-axis hinge): a 1 kg weight at the end of a 0.5 m rod
xml = """
<mujoco>
  <worldbody>
    <body pos="0 0 1">
      <joint name="pivot" type="hinge" axis="0 1 0"/>
      <geom type="capsule" fromto="0 0 0 0 0 -0.5" size="0.01" mass="0.01"/>
      <geom type="sphere" pos="0 0 -0.5" size="0.04" mass="1"/>
    </body>
  </worldbody>
  <actuator><position name="servo" joint="pivot" {settings}/></actuator>
</mujoco>
"""


def response(settings: str, target_deg: float, duration: float = 3.0) -> tuple[list[float], np.ndarray]:
    """Give a target angle and record the joint angle (degrees) for `duration` seconds."""
    model = mujoco.MjModel.from_xml_string(xml.replace("{settings}", settings))
    data = mujoco.MjData(model)
    data.ctrl[0] = np.deg2rad(target_deg)
    times, angles = [], []
    while data.time < duration:
        mujoco.mj_step(model, data)
        times.append(data.time)
        angles.append(data.qpos[0])
    return times, np.rad2deg(angles)


target_deg = 60
fig, axes = plt.subplots(1, 2, figsize=(8, 3.2), sharey=True)
for kp in [5, 20, 100]:
    times, undamped = response(f'kp="{kp}"', target_deg)
    _, damped = response(f'kp="{kp}" dampratio="1"', target_deg)
    print(f"kp={kp:3d}: no damping -> swings between {round(undamped.min(), 1) + 0.0:5.1f} and {undamped.max():5.1f} deg / "
          f"dampratio=1 -> after 3 s {damped[-1]:5.1f} deg ({target_deg - damped[-1]:4.1f} deg short of the target)")
    axes[0].plot(times, undamped, label=f"kp={kp}")
    axes[1].plot(times, damped, label=f"kp={kp}")
for ax, title in zip(axes, ["kp only (no damping)", "kp + dampratio=1"]):
    ax.axhline(target_deg, color="gray", linestyle="--", linewidth=1)
    ax.set_title(title, fontsize=10)
    ax.set_xlabel("time (s)")
axes[0].set_ylabel("joint angle (deg)")
axes[1].legend(fontsize=8, loc="lower center", ncol=3)   # the colors are the same in both panels
fig.tight_layout()
fig.savefig("position_kp.png", dpi=200)
print("saved: position_kp.png")
