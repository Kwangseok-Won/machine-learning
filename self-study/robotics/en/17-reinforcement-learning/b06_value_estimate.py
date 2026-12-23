# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c17/b06_value_estimate.py
import gymnasium as gym
import numpy as np

from rl_tools import discounted_returns


def estimate_value(policy, n_episodes: int = 20, gamma: float = 0.99) -> tuple[float, float]:
    """Play several episodes with the policy from the first state; mean and standard deviation of the discounted returns."""
    env = gym.make("InvertedPendulum-v5")
    env.action_space.seed(0)
    returns = []
    for episode in range(n_episodes):
        state, _ = env.reset(seed=episode)
        rewards = []
        while True:
            state, reward, terminated, truncated, _ = env.step(policy(env, state))
            rewards.append(reward)
            if terminated or truncated:
                break
        returns.append(discounted_returns(rewards, gamma)[0])
    return float(np.mean(returns)), float(np.std(returns))


at_random = lambda env, state: env.action_space.sample()
by_hand = lambda env, state: np.clip([np.dot([1, 10, 1, 1], state)], -3, 3)
for name, policy in [("random policy", at_random), ("hand-written policy", by_hand)]:
    mean, std = estimate_value(policy)
    print(f"{name}: value of the first state = {mean:6.2f} (between episodes ±{std:.2f})")
