# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c17/b12_reinforce_ip.py
import gymnasium as gym
import matplotlib.pyplot as plt
import numpy as np
import torch

from rl_tools import GaussianPolicy, discounted_returns, run_episode

plt.rcParams["axes.unicode_minus"] = False


def REINFORCE(baseline: bool, seed: int, total_steps: int = 150_000, gamma: float = 0.99) -> list[tuple[int, float]]:
    """Gather episodes worth 2000 steps, update once, repeat. Record (steps so far, mean episode length then)."""
    torch.manual_seed(seed)
    env = gym.make("InvertedPendulum-v5")
    env.reset(seed=seed)
    policy = GaussianPolicy(4, 1)
    optimizer = torch.optim.Adam(policy.parameters(), lr=3e-3)
    step, curve = 0, []
    while step < total_steps:
        states, actions, returns, lengths = [], [], [], []
        while sum(lengths) < 2000:
            state, action, rewards = run_episode(env, policy)
            states.append(state)
            actions.append(action)
            returns.append(discounted_returns(rewards, gamma))
            lengths.append(len(rewards))
        G = torch.as_tensor(np.concatenate(returns), dtype=torch.float32)
        G = ((G - G.mean()) if baseline else G) / (G.std() + 1e-8)       # the size is matched in both cases
        distribution = policy.distribution(torch.as_tensor(np.concatenate(states)))
        loss = -(distribution.log_prob(torch.as_tensor(np.concatenate(actions))).sum(-1) * G).mean()
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()
        step += sum(lengths)
        curve.append((step, float(np.mean(lengths))))
    return curve


fig, ax = plt.subplots(figsize=(7, 3.2))
for baseline, color in [(False, "tab:gray"), (True, "tab:blue")]:
    last = []
    for seed in range(3):
        curve = np.array(REINFORCE(baseline, seed))
        ax.plot(curve[:, 0], curve[:, 1], color=color, alpha=0.8,
                label=("with baseline" if baseline else "without baseline") if seed == 0 else None)
        last.append(curve[-10:, 1].mean())
    print(f"{'with' if baseline else 'without'} baseline: mean episode length over the last 10 updates "
          + ", ".join(f"{value:.0f}" for value in last) + " steps (seeds 0, 1, 2)")
ax.set_xlabel("steps gathered")
ax.set_ylabel("mean episode length (steps)")
ax.legend()
fig.tight_layout()
fig.savefig("reinforce_curve.png", dpi=200)
print("saved: reinforce_curve.png")
