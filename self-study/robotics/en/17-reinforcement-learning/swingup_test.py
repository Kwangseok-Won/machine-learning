# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c17/%ED%9D%94%EB%93%A4%EA%B8%B0%EC%8B%9C%ED%97%98.py
"""Chapter 17: test a swing-up policy over several episodes and measure the success rate and the time to upright."""
from collections.abc import Callable

import gymnasium as gym
import numpy as np
import torch

from ppo_tools import ActorCritic


def mean_action(model: ActorCritic) -> Callable[[np.ndarray], np.ndarray]:
    """In a test a trained policy does not sample: it uses the mean action only."""
    def policy(state: np.ndarray) -> np.ndarray:
        with torch.no_grad():
            return model.policy.mean_net(torch.as_tensor(state, dtype=torch.float32)).numpy()
    return policy


def evaluate(env: gym.Env, policy: Callable[[np.ndarray], np.ndarray], n_episodes: int = 20) -> dict:
    """Play the seeds 1000, 1001, ... and count 'within 10 degrees during the last second' as a success."""
    upright_times, successes = [], 0
    for episode in range(n_episodes):
        state, _ = env.reset(seed=1000 + episode)
        errors = []
        truncated = False
        while not truncated:
            state, _, _, truncated, info = env.step(policy(state))
            errors.append(info["error_deg"])
        errors = np.array(errors)
        if errors[-100:].max() < 10:
            successes += 1
            upright_times.append((np.argmax(errors < 10) + 1) * 0.01)
    return {"success_rate": successes / n_episodes, "upright_times": upright_times}
