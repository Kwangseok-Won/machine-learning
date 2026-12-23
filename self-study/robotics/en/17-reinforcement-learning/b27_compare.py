# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c17/b27_compare.py
import time

import numpy as np
import torch

from mppi_tools import MPPI
from pendulum_scene import TORQUE_LIMIT
from pendulum_swingup_env import PendulumSwingUpEnv
from ppo_tools import ActorCritic
from swingup_test import evaluate, mean_action

model = ActorCritic(3, 1)                                   # build the same model first
model.load_state_dict(torch.load("swingup_policy.pt", weights_only=True))   # then fill in the numbers
env = PendulumSwingUpEnv()
controller = MPPI(env.model, n_candidates=128, n_steps=100)   # the settings of chapter 16
trained_policy = mean_action(model)
elapsed = {"PPO": [], "MPPI": []}


def ppo_policy(state: np.ndarray) -> np.ndarray:
    start = time.perf_counter()
    action = trained_policy(state)
    elapsed["PPO"].append(time.perf_counter() - start)
    return action


def mppi_policy(state: np.ndarray) -> np.ndarray:
    if env.step_count == 0:
        controller.plan[:] = 0.0                            # a new episode: throw the old plan away
    start = time.perf_counter()
    torque = controller.choose(env.data)                    # it sees the whole MuJoCo state, not the observation
    elapsed["MPPI"].append(time.perf_counter() - start)
    return np.array([torque / TORQUE_LIMIT])


print(f"{'method':6s} {'success':>7s} {'time to upright (mean, range)':>30s} {'one choice (median)':>20s}")
for name, policy in [("PPO", ppo_policy), ("MPPI", mppi_policy)]:
    result = evaluate(env, policy, n_episodes=20)
    times = result["upright_times"]
    print(f"{name:6s} {result['success_rate']:6.0%}   {np.mean(times):.2f} s ({min(times):.2f} to {max(times):.2f} s)"
          f"   {np.median(elapsed[name]) * 1000:8.3f} ms")
