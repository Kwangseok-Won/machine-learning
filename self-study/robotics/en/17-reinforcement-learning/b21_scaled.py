# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c17/b21_scaled.py
import gymnasium as gym
import matplotlib.pyplot as plt
import numpy as np

from pendulum_swingup_env import PendulumSwingUpEnv
from ppo_tools import train
from swingup_test import evaluate, mean_action

plt.rcParams["axes.unicode_minus"] = False

fig, ax = plt.subplots(figsize=(7, 3.2))
for scale in [1.0, 0.1]:
    env = gym.wrappers.TransformReward(PendulumSwingUpEnv(), lambda r: scale * r)
    model, curve = train(env, total_steps=200_000, seed=0)
    curve = np.array(curve)
    ax.plot(curve[:, 0], curve[:, 1] / scale, label=f"reward x {scale}")   # drawn at the original size
    result = evaluate(env, mean_action(model))
    print(f"reward x {scale}: success rate over 20 test episodes {result['success_rate']:.0%}", end="")
    if result["upright_times"]:
        print(f", mean time to upright {np.mean(result['upright_times']):.2f} s", end="")
    print()
ax.set_xlabel("steps gathered")
ax.set_ylabel("mean reward sum of the last 10 episodes")
ax.legend()
fig.tight_layout()
fig.savefig("reward_scale.png", dpi=200)
print("saved: reward_scale.png")
