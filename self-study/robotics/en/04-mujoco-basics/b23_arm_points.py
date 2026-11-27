# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c04/b23_arm_points.py
import matplotlib.pyplot as plt
import mujoco
import numpy as np

from arm_scene import XML, tip_position

plt.rcParams["axes.unicode_minus"] = False

model = mujoco.MjModel.from_xml_string(XML)
data = mujoco.MjData(model)
base = data.body("base").xpos[:2].copy()          # (x, y) of the arm base: origin of the forward kinematics formula

targets_deg = [(-45, 45), (-60, 90), (-20, 30), (0, 0)]  # (shoulder, elbow) target angles
hold_time = 1.0
times, tips, joints_deg = [], [], []
for shoulder_deg, elbow_deg in targets_deg:
    data.ctrl[:] = np.deg2rad([shoulder_deg, elbow_deg])    # give the target angles to the position actuators
    t_end = data.time + hold_time
    while data.time < t_end - 1e-9:
        mujoco.mj_step(model, data)
        mujoco.mj_forward(model, data)                # bring the site position up to the current state
        times.append(data.time)
        tips.append(data.site("tip").xpos[:2].copy())
        joints_deg.append(np.rad2deg(data.qpos[:2]))
    target_tip = base + tip_position(*np.deg2rad([shoulder_deg, elbow_deg]))
    error_mm = np.linalg.norm(tips[-1] - target_tip) * 1000
    print(f"target ({shoulder_deg:3d} deg, {elbow_deg:2d} deg) -> tip target {np.round(target_tip, 3) + 0.0}, "
          f"reached {np.round(tips[-1], 3) + 0.0}, error {error_mm:.1f} mm")
tips, joints_deg = np.array(tips), np.array(joints_deg)
print("box position:", np.round(data.body("block").xpos, 3), "(start 0.4 0.15 0.43)")

fig, (left, right) = plt.subplots(1, 2, figsize=(9, 3.6), gridspec_kw={"width_ratios": [1, 1.3]})
left.add_patch(plt.Rectangle((-0.1, -0.35), 0.8, 0.7, color="tan", alpha=0.3, label="table"))
left.add_patch(plt.Rectangle((0.37, 0.12), 0.06, 0.06, color="gold", label="box"))
left.plot(tips[:, 0], tips[:, 1], color="tab:red", label="tip path")
for i, (shoulder_deg, elbow_deg) in enumerate(targets_deg, start=1):
    x, y = base + tip_position(*np.deg2rad([shoulder_deg, elbow_deg]))
    left.plot(x, y, "kx", markersize=8)
    left.annotate(str(i), (x, y), textcoords="offset points", xytext=(6, -12))
left.plot(*base, "ko", markersize=5)                    # arm base (shoulder)
left.set_xlim(-0.15, 0.75)
left.set_ylim(-0.4, 0.4)
left.set_aspect("equal")
left.set_xlabel("x (m)")
left.set_ylabel("y (m)")
left.legend(fontsize=8, loc="upper left")
right.plot(times, joints_deg[:, 0], label="shoulder")
right.plot(times, joints_deg[:, 1], label="elbow")
right.set_xlabel("time (s)")
right.set_ylabel("joint angle (deg)")
right.legend(fontsize=8)
fig.tight_layout()
fig.savefig("arm_points.png", dpi=200)
print("saved: arm_points.png")
