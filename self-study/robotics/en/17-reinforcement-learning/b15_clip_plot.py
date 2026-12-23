# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c17/b15_clip_plot.py
import matplotlib.pyplot as plt
import numpy as np

plt.rcParams["axes.unicode_minus"] = False

clip = 0.2
ratio = np.linspace(0.0, 2.0, 401)                       # new policy's probability / old policy's probability
fig, axes = plt.subplots(1, 2, figsize=(7.5, 2.8), sharey=True)
for ax, advantage in zip(axes, [1.0, -1.0]):
    unclipped = ratio * advantage
    clipped = np.clip(ratio, 1 - clip, 1 + clip) * advantage
    objective = np.minimum(unclipped, clipped)             # take the smaller, the pessimistic one
    ax.plot(ratio, unclipped, color="lightgray", linestyle="--", label="ratio x advantage")
    ax.plot(ratio, objective, color="tab:blue", linewidth=2, label="PPO objective")
    ax.axvspan(1 - clip, 1 + clip, color="tab:orange", alpha=0.15)
    ax.set_title(f"advantage {'+1 (a good action)' if advantage > 0 else '-1 (a bad action)'}")
    ax.set_xlabel("probability ratio")
    print(f"advantage {advantage:+.0f}: ratio 0.5->{np.interp(0.5, ratio, objective):+.2f}, 1.0->{np.interp(1.0, ratio, objective):+.2f}, "
          f"1.5->{np.interp(1.5, ratio, objective):+.2f}, 2.0->{np.interp(2.0, ratio, objective):+.2f}")
axes[0].set_ylabel("value of the objective")
axes[0].legend(fontsize=8)
fig.tight_layout()
fig.savefig("ppo_clip.png", dpi=200)
print("saved: ppo_clip.png")
