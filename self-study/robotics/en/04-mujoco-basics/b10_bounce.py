# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c04/b10_bounce.py
import matplotlib.pyplot as plt
import mujoco
import numpy as np

plt.rcParams["axes.unicode_minus"] = False

cases = {"default (0.02 1)": "0.02 1", "less damping (0.02 0.1)": "0.02 0.1", "direct spring (-10000 -10)": "-10000 -10"}
fig, ax = plt.subplots(figsize=(7, 3.2))
for name, solref in cases.items():
    xml = f"""
    <mujoco>
      <worldbody>
        <geom type="plane" size="2 2 0.1"/>
        <body pos="0 0 1"><freejoint/><geom type="sphere" size="0.1" solref="{solref}"/></body>
      </worldbody>
    </mujoco>
    """
    model = mujoco.MjModel.from_xml_string(xml)
    data = mujoco.MjData(model)
    times, heights = [], []
    while data.time < 2.5:
        mujoco.mj_step(model, data)
        times.append(data.time)
        heights.append(data.qpos[2])
    heights = np.array(heights)
    first_contact = int(np.argmax(heights < 0.1))                # first moment the ball goes below its 0.1 m radius
    rebound_height = heights[first_contact:].max() - 0.1         # highest the ball bottom rises after the contact
    print(f"{name}: deepest penetration {0.1 - heights.min():.3f} m, rebound height {max(rebound_height, 0):.3f} m")
    ax.plot(times, heights, label=name)
ax.set_xlabel("time (s)")
ax.set_ylabel("ball center height (m)")
ax.legend()
fig.tight_layout()
fig.savefig("bounce.png", dpi=200)
print("saved: bounce.png")
