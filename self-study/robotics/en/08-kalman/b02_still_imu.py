# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c08/b02_still_imu.py
import matplotlib.pyplot as plt
import mujoco
import numpy as np

plt.rcParams["axes.unicode_minus"] = False

# The IMU of a box lying still on the floor. The gyro has noise="0.01" written on it
xml = """
<mujoco>
  <worldbody>
    <geom type="plane" size="1 1 0.1"/>
    <body pos="0 0 0.05"><freejoint/><geom type="box" size="0.1 0.1 0.05"/><site name="imu"/></body>
  </worldbody>
  <sensor><gyro name="gyro" site="imu" noise="0.01"/></sensor>
</mujoco>
"""
model = mujoco.MjModel.from_xml_string(xml)
data = mujoco.MjData(model)
readings = []
for _ in range(10000):
    mujoco.mj_step(model, data)
    readings.append(data.sensor("gyro").data[1])
readings = np.array(readings)
print(f"MJCF noise {model.sensor_noise[0]} -> std of 10000 MuJoCo gyro readings {readings.std():.6f}")

# We add the noise and the bias ourselves (values imitating a cheap IMU, rad/s)
measured = readings + 0.02 + np.random.default_rng(0).normal(0, 0.01, len(readings))
mean, std = measured.mean(), measured.std()
print(f"After adding: mean {mean:.4f}, std {std:.4f}")
for k in [1, 2, 3]:
    print(f"Share within mean ±{k}σ: {np.mean(np.abs(measured - mean) < k * std):.1%}")

fig, ax = plt.subplots(figsize=(7, 3))
ax.hist(measured, bins=60, density=True, alpha=0.6, label="distribution of the readings")
x = np.linspace(mean - 4 * std, mean + 4 * std, 200)
ax.plot(x, np.exp(-0.5 * ((x - mean) / std) ** 2) / (std * np.sqrt(2 * np.pi)), "k", label="normal curve")
ax.axvline(0, color="tab:green", ls="--", label="true value 0")
ax.axvline(mean, color="tab:red", label=f"mean {mean:.4f}")
ax.set_xlabel("gyro value (rad/s)")
ax.set_ylabel("density")
ax.legend(fontsize=8)
fig.tight_layout()
fig.savefig("gyro_hist.png", dpi=200)
print("Saved: gyro_hist.png")
