# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c13/b20_execute.py
import matplotlib.pyplot as plt
import numpy as np

from execution_tools import execute
from lab_planner import plan
from lab_scene import GOAL_POSE, PILLARS

plt.rcParams["axes.unicode_minus"] = False

info, total_time, pose = plan(seed=0)
print("Plan:", ", ".join(f"{k} {v}" for k, v in info.items()), f"/ time taken {total_time:.3f} s")

at_once = execute(lambda t: GOAL_POSE, duration=3.0)            # as in chapter 4, give the goal pose all at once from the start
planned = execute(pose, duration=total_time + 0.5)              # follow the planned trajectory and watch for 0.5 s more
fig, (left, right) = plt.subplots(1, 2, figsize=(10, 4.2), gridspec_kw={"width_ratios": [1, 1.3]})
for log, name, color in [(at_once, "Goal at once", "tab:red"), (planned, "Planned trajectory", "tab:blue")]:
    touching = log["contacts"] > 0
    print(f"[{name}] time touching a pillar {touching.sum() * 0.002:.3f} s, smallest distance {log['distance'].min() * 1000:.1f} mm, "
          f"fastest joint {np.abs(np.diff(log['q'], axis=0)).max() / 0.002:.2f} rad/s, "
          f"final joints {np.rad2deg(log['q'][-1]).round(1)} deg")
    left.plot(*log["tip"].T, color=color, label=name)
    right.plot(log["time"], log["distance"] * 1000, color=color, label=name)
print(f"[Planned trajectory] difference between target and actual joints: at most "
      f"{np.rad2deg(np.abs(planned['q'] - planned['target']).max(axis=0)).round(2)} deg")

for x, y, r in PILLARS:
    left.add_patch(plt.Circle((x, y), r, color="sienna"))
left.plot(0, 0, "ks")
left.set(xlim=(-0.45, 0.75), ylim=(-0.65, 0.6), aspect="equal", xlabel="x (m)", ylabel="y (m)",
         title="Tip path seen from above")
left.legend(fontsize=8, loc="lower left")
right.axhline(0, color="k", linewidth=0.8)
right.axhline(30, color="gray", linestyle=":", label="Planning margin 30 mm")
right.set(xlabel="Time (s)", ylabel="Distance between the arm and the pillars (mm)", title="Negative = penetrating a pillar")
right.legend(fontsize=8)
fig.tight_layout()
fig.savefig("arm_compare.png", dpi=200)
print("Saved: arm_compare.png")
