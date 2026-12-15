# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c12/b05_add_d.py
import matplotlib.pyplot as plt
import mujoco
import numpy as np

from pendulum_scene import XML, run
from pid import PID

plt.rcParams["axes.unicode_minus"] = False

# ask MuJoCo for the pendulum's moment of inertia J (the joint-space mass matrix, 1x1 here)
model = mujoco.MjModel.from_xml_string(XML)
data = mujoco.MjData(model)
mujoco.mj_forward(model, data)
mass_matrix = np.zeros((1, 1))
mujoco.mj_fullM(model, data, mass_matrix)
J = mass_matrix[0, 0]
kp = 30
gravity_spring = 9.81 * 0.5025 * np.cos(np.deg2rad(60))      # the spring effect that gravity adds near 60 deg
critical_kd = 2 * np.sqrt(J * (kp + gravity_spring))
print(f"J = {J:.4f} kg·m², kd at which the swinging just disappears ≈ {critical_kd:.2f}")

TARGET = np.deg2rad(60)
fig, ax = plt.subplots(figsize=(7, 3.4))
for kd in [0, 1, 3, round(critical_kd, 1), 12]:
    log = run(PID(kp, 0, kd, period=0.01), TARGET, duration=3.0)
    angle_deg = np.rad2deg(log["angle"])
    settled = angle_deg[-50:].mean()                             # mean of the last 0.5 s
    outside = np.abs(angle_deg - settled) > 1.0
    settle_text = f"{log['time'][np.flatnonzero(outside)[-1] + 1]:.2f} s" if not outside[-1] else " never"
    print(f"kd={kd:4.1f}: highest {angle_deg.max():5.1f} deg, end {settled:5.1f} deg, time to settle within ±1 deg of the end {settle_text}")
    ax.plot(log["time"], angle_deg, label=f"kd={kd}")
ax.axhline(60, color="gray", linestyle="--", linewidth=1)
ax.set_xlabel("time (s)")
ax.set_ylabel("angle (deg)")
ax.set_ylim(-60, 160)
ax.legend(fontsize=8, ncol=5, loc="upper center")
fig.tight_layout()
fig.savefig("add_d.png", dpi=200)
print("Saved: add_d.png")
