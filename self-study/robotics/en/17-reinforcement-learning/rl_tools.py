# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c17/%EA%B0%95%ED%99%94%EB%8F%84%EA%B5%AC.py
"""Chapter 17: the policy network and the discounted sum of rewards. REINFORCE and PPO both use them."""
import numpy as np
import torch
from torch import nn

torch.set_num_threads(1)          # a small network: one thread, so that every run gives the same result


class GaussianPolicy(nn.Module):
    """A policy that takes a state, gives the mean action and samples around it with a learned standard deviation."""

    def __init__(self, state_dim: int, action_dim: int, hidden: int = 64):
        super().__init__()
        self.mean_net = nn.Sequential(nn.Linear(state_dim, hidden), nn.Tanh(),
                                      nn.Linear(hidden, hidden), nn.Tanh(),
                                      nn.Linear(hidden, action_dim))
        self.log_std = nn.Parameter(torch.full((action_dim,), -0.5))   # the first standard deviation is about 0.6

    def distribution(self, state: torch.Tensor) -> torch.distributions.Normal:
        return torch.distributions.Normal(self.mean_net(state), self.log_std.exp())


def discounted_returns(rewards: list[float], gamma: float) -> np.ndarray:
    """The discounted sum of rewards from each step on, G_t = r_t + gamma * G_(t+1), from the back."""
    returns = np.zeros(len(rewards))
    cumulative = 0.0
    for t in reversed(range(len(rewards))):
        cumulative = rewards[t] + gamma * cumulative
        returns[t] = cumulative
    return returns


def run_episode(env, policy: GaussianPolicy, seed: int | None = None) -> tuple[np.ndarray, np.ndarray, list[float]]:
    """Play one episode to its end with the policy and return the states, the actions and the rewards."""
    state, _ = env.reset(seed=seed)
    states, actions, rewards = [], [], []
    while True:
        with torch.no_grad():
            action = policy.distribution(torch.as_tensor(state, dtype=torch.float32)).sample().numpy()
        next_state, reward, terminated, truncated, _ = env.step(np.clip(action, env.action_space.low, env.action_space.high))
        states.append(state)
        actions.append(action)
        rewards.append(reward)
        state = next_state
        if terminated or truncated:
            return np.array(states, dtype=np.float32), np.array(actions, dtype=np.float32), rewards
