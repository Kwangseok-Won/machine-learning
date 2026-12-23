# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c17/b26_train_save.py
import time

import gymnasium as gym
import torch

from pendulum_swingup_env import PendulumSwingUpEnv
from ppo_tools import train

env = gym.wrappers.TransformReward(PendulumSwingUpEnv(), lambda r: 0.1 * r)
start = time.perf_counter()
model, curve = train(env, total_steps=300_000, seed=0)
elapsed = time.perf_counter() - start
print(f"training: {curve[-1][0]} steps ({curve[-1][0] * 0.01 / 60:.0f} minutes inside the simulation), {elapsed:.0f} s on this computer")

torch.save(model.state_dict(), "swingup_policy.pt")   # the numbers only, as in volume 2, chapter 6
print("saved: swingup_policy.pt,", sum(p.numel() for p in model.parameters()), "numbers")
