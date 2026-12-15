# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c10/b16_practice_track.py
import matplotlib.pyplot as plt
import numpy as np

from retarget_tools import human_arm_angles, low_pass, reconstruct_right_arm
from skeleton_tools import INDEX
from wave_data import CAMERAS, TIMES, measured_pixels, true_keypoints

plt.rcParams["axes.unicode_minus"] = False

# 1) Pixels from the two cameras (noise 2px) -> 2) triangulation
true_arm = true_keypoints()[:, [INDEX["right_shoulder"], INDEX["right_elbow"], INDEX["right_wrist"]]]
recon_arm = reconstruct_right_arm(CAMERAS, measured_pixels(noise_px=2.0))
errors = np.linalg.norm(recon_arm - true_arm, axis=2) * 1000
print("Mean 3D error (mm) of shoulder, elbow, wrist:", errors.mean(axis=0).round(1), "/ largest", round(float(errors.max()), 1))

# 3) Joint angles -> 4) filtering of a different strength for each joint
true_deg = np.rad2deg([human_arm_angles(*arm) for arm in true_arm])
measured_deg = np.rad2deg([human_arm_angles(*arm) for arm in recon_arm])
for alpha in [1.0, 0.7, 0.5, 0.3]:
    filtered = np.column_stack([low_pass(measured_deg[:, j], alpha) for j in range(2)])
    rms = np.sqrt(np.mean((filtered - true_deg) ** 2, axis=0))
    print(f"alpha {alpha}: angle RMS error shoulder {rms[0]:5.2f} deg, elbow {rms[1]:5.2f} deg")
final_deg = np.column_stack([low_pass(measured_deg[:, 0], 0.5), measured_deg[:, 1]])     # filter only the slow shoulder

fig, axes = plt.subplots(2, 1, figsize=(7, 4.7), sharex=True)
for j, (ax, name) in enumerate(zip(axes, ["shoulder angle", "elbow angle"])):
    ax.plot(TIMES, measured_deg[:, j], ".", color="lightgray", label="triangulated as is")
    ax.plot(TIMES, true_deg[:, j], "k-", linewidth=2, label="truth")
    ax.plot(TIMES, final_deg[:, j], color="tab:orange", label="filtered (shoulder alpha 0.5)")
    ax.set_ylabel(f"{name} (deg)")
axes[1].set_xlabel("time (s)")
fig.legend(*axes[0].get_legend_handles_labels(), loc="lower center", ncol=3, fontsize=8)
fig.tight_layout(rect=(0, 0.06, 1, 1))
fig.savefig("practice_angles.png", dpi=200)
print("Saved: practice_angles.png")
