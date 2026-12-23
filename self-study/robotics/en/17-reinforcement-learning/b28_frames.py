# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c17/b28_frames.py
import numpy as np
import torch

from frame_tools import frame_grid
from pendulum_swingup_env import PendulumSwingUpEnv
from ppo_tools import ActorCritic
from swingup_test import mean_action

model = ActorCritic(3, 1)
model.load_state_dict(torch.load("swingup_policy.pt", weights_only=True))
policy = mean_action(model)
env = PendulumSwingUpEnv()
state, _ = env.reset(seed=1000)                             # the same start as the first test episode
shown_steps = [0, 60, 120, 180, 240, 300, 360, 420]
frames, titles = [], []
for step in range(421):
    if step in shown_steps:
        frames.append(env.render())
        titles.append(f"{step / 100:.1f} s  {np.rad2deg(env.data.qpos[0]):.0f} deg")
    state, _, _, _, _ = env.step(policy(state))
env.close()
frame_grid(frames, titles, "ppo_swingup_frames.png", cols=4)
print("saved: ppo_swingup_frames.png")
