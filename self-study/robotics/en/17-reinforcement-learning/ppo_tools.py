# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c17/PPO%EB%8F%84%EA%B5%AC.py
"""Chapter 17: a small PPO with a policy network, a value network, GAE and clipping, and nothing else."""
import gymnasium as gym
import numpy as np
import torch
from torch import nn

from rl_tools import GaussianPolicy


class ActorCritic(nn.Module):
    """The policy that chooses actions (actor) and the network that puts a value on states (critic) in one model."""

    def __init__(self, state_dim: int, action_dim: int, hidden: int = 64):
        super().__init__()
        self.policy = GaussianPolicy(state_dim, action_dim, hidden)
        self.value_net = nn.Sequential(nn.Linear(state_dim, hidden), nn.Tanh(),
                                       nn.Linear(hidden, hidden), nn.Tanh(),
                                       nn.Linear(hidden, 1))

    def value(self, state: torch.Tensor) -> torch.Tensor:
        return self.value_net(state).squeeze(-1)


def collect(env: gym.Env, model: ActorCritic, n_steps: int, state: np.ndarray, reward_sum: float = 0.0):
    """Play n_steps with the present policy; return the record to learn from and the reward sums of finished episodes.
    An episode cut at n_steps goes on in the next call, so its present state and reward sum are returned too."""
    record = {name: [] for name in ["state", "action", "log_prob", "reward", "next_state", "terminated", "boundary"]}
    finished_reward_sums = []
    for _ in range(n_steps):
        with torch.no_grad():
            distribution = model.policy.distribution(torch.as_tensor(state, dtype=torch.float32))
            action = distribution.sample()
        sent_action = np.clip(action.numpy(), env.action_space.low, env.action_space.high)
        next_state, reward, terminated, truncated, _ = env.step(sent_action)
        row = [state, action.numpy(), distribution.log_prob(action).sum().item(), reward, next_state, terminated, terminated or truncated]
        for name, value in zip(record, row):
            record[name].append(value)
        reward_sum += reward
        state = next_state
        if terminated or truncated:               # the episode ended: note its reward sum and start again
            finished_reward_sums.append(reward_sum)
            reward_sum = 0.0
            state, _ = env.reset()
    batch = {name: torch.as_tensor(np.array(value), dtype=torch.float32) for name, value in record.items()}
    return batch, state, reward_sum, finished_reward_sums


def GAE(reward: torch.Tensor, value: torch.Tensor, next_value: torch.Tensor, boundary: torch.Tensor,
        gamma: float, lam: float) -> torch.Tensor:
    """Add up the one-step surprise delta = r + gamma * V(s') - V(s) from the back,
    discounted by gamma * lam. The sum is cut where an episode ends."""
    advantage = torch.zeros_like(reward)
    cumulative = 0.0
    for t in reversed(range(len(reward))):
        delta = reward[t] + gamma * next_value[t] - value[t]
        cumulative = delta + gamma * lam * (1 - boundary[t]) * cumulative
        advantage[t] = cumulative
    return advantage


def update(model: ActorCritic, optimizer: torch.optim.Optimizer, batch: dict, advantage: torch.Tensor,
           target_value: torch.Tensor, epochs: int, minibatch_size: int, clip: float) -> None:
    """Go over the batch several times in small pieces and correct both networks; the ratio is held in 1 +- clip."""
    advantage = (advantage - advantage.mean()) / (advantage.std() + 1e-8)
    for _ in range(epochs):
        for idx in torch.randperm(len(advantage)).split(minibatch_size):
            distribution = model.policy.distribution(batch["state"][idx])
            ratio = torch.exp(distribution.log_prob(batch["action"][idx]).sum(-1) - batch["log_prob"][idx])
            clipped_ratio = torch.clamp(ratio, 1 - clip, 1 + clip)
            policy_loss = -torch.min(ratio * advantage[idx], clipped_ratio * advantage[idx]).mean()
            value_loss = ((model.value(batch["state"][idx]) - target_value[idx]) ** 2).mean()
            optimizer.zero_grad()
            (policy_loss + 0.5 * value_loss).backward()
            nn.utils.clip_grad_norm_(model.parameters(), 0.5)
            optimizer.step()


def train(env: gym.Env, total_steps: int, seed: int = 0, rollout_steps: int = 2048, epochs: int = 10,
          minibatch_size: int = 64, gamma: float = 0.99, lam: float = 0.95, clip: float = 0.2,
          learning_rate: float = 3e-4) -> tuple[ActorCritic, list[tuple[int, float]]]:
    """Train a policy with PPO; also return the record of (steps so far, mean reward sum of the last 10 episodes)."""
    torch.manual_seed(seed)
    model = ActorCritic(env.observation_space.shape[0], env.action_space.shape[0])
    optimizer = torch.optim.Adam(model.parameters(), lr=learning_rate)
    state, _ = env.reset(seed=seed)
    reward_sum, curve, recent = 0.0, [], []
    for iteration in range(1, total_steps // rollout_steps + 1):
        batch, state, reward_sum, finished_reward_sums = collect(env, model, rollout_steps, state, reward_sum)
        with torch.no_grad():
            value = model.value(batch["state"])
            next_value = model.value(batch["next_state"]) * (1 - batch["terminated"])   # nothing follows a real end
        advantage = GAE(batch["reward"], value, next_value, batch["boundary"], gamma, lam)
        update(model, optimizer, batch, advantage, advantage + value, epochs, minibatch_size, clip)
        recent = (recent + finished_reward_sums)[-10:]
        curve.append((iteration * rollout_steps, float(np.mean(recent)) if recent else float("nan")))
    return model, curve
