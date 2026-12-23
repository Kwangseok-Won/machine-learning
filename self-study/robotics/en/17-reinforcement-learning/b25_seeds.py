# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c17/b25_seeds.py
import gymnasium as gym
import matplotlib.pyplot as plt
import numpy as np

from pendulum_swingup_env import PendulumSwingUpEnv
from ppo_tools import train
from swingup_test import evaluate, mean_action

plt.rcParams["axes.unicode_minus"] = False

fig, ax = plt.subplots(figsize=(7, 3.2))
success_rates = []
for seed in range(5):                                     # the same settings, only the seed differs
    env = gym.wrappers.TransformReward(PendulumSwingUpEnv(), lambda r: 0.1 * r)
    model, curve = train(env, total_steps=200_000, seed=seed)
    curve = np.array(curve)
    ax.plot(curve[:, 0], curve[:, 1] / 0.1, label=f"seed {seed}")
    result = evaluate(env, mean_action(model))
    success_rates.append(result["success_rate"])
    print(f"seed {seed}: last mean reward sum {curve[-1, 1] / 0.1:6.0f}, success rate over 20 test episodes {result['success_rate']:4.0%}")
print(f"success rate of five seeds: mean {np.mean(success_rates):.0%}, worst {min(success_rates):.0%}, best {max(success_rates):.0%}")
ax.set_xlabel("steps gathered")
ax.set_ylabel("mean reward sum of the last 10 episodes")
ax.legend(fontsize=8)
fig.tight_layout()
fig.savefig("seeds.png", dpi=200)
print("saved: seeds.png")
