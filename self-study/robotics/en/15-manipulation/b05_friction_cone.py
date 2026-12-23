# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c15/b05_friction_cone.py
import matplotlib.pyplot as plt
import mujoco
import numpy as np

from gripper_test_scene import lift, make_bench, run_for

plt.rcParams["axes.unicode_minus"] = False

FRICTION = 1.0
fig, ax = plt.subplots(figsize=(5.2, 3.6))
ax.fill_between([0, 3.5], [0, 3.5 * FRICTION], [0, -3.5 * FRICTION], color="tab:green", alpha=0.12, label="inside the friction cone")
for grip_force, color in [(1.1, "tab:red"), (1.5, "tab:orange"), (3.0, "tab:blue")]:
    model, data = make_bench(grip_force=grip_force, box_mass=0.2)
    data.ctrl[model.actuator("grip").id] = 0.0
    run_for(model, data, 0.5)
    lift(model, data, 0.03)                                      # lift 3 cm and hold still
    for pad in ["pad_l", "pad_r"]:
        total = np.zeros(3)
        force = np.zeros(6)
        for i, c in enumerate(data.contact[:data.ncon]):
            if model.geom(pad).id in (c.geom1, c.geom2):
                mujoco.mj_contactForce(model, data, i, force)
                total += c.frame.reshape(3, 3).T @ force[:3]         # contact frame -> world frame
        normal = abs(total[1])                                       # the pads press the box along the y axis
        tangential = np.linalg.norm(total[[0, 2]])
        print(f"grip force {grip_force} N, {pad}: normal {normal:.3f} N, tangential {tangential:.3f} N, tangential/normal {tangential / normal:.2f} (μ = {FRICTION})")
        ax.plot(normal, tangential, "o", color=color, label=f"grip force {grip_force} N" if pad == "pad_l" else None)
        ax.annotate("", (normal, tangential), (0, 0), arrowprops={"arrowstyle": "->", "color": color})
ax.set_xlabel("normal force N (the pad presses)")
ax.set_ylabel("tangential force (friction holds)")
ax.set_xlim(0, 3.5)
ax.set_ylim(-1.5, 2.5)
ax.legend(fontsize=8, loc="upper left")
fig.tight_layout()
fig.savefig("friction_cone.png", dpi=200)
print("Saved: friction_cone.png")
