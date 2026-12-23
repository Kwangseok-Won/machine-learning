# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c17/b16_ppo_ip.py
import gymnasium as gym
import matplotlib.pyplot as plt
import numpy as np
import torch

from ppo_tools import train

plt.rcParams["axes.unicode_minus"] = False

fig, ax = plt.subplots(figsize=(7, 3.2))
models = []
for seed in range(3):
    model, curve = train(gym.make("InvertedPendulum-v5"), total_steps=150_000, seed=seed)
    curve = np.array(curve)
    ax.plot(curve[:, 0], curve[:, 1], label=f"seed {seed}")         # reward sum = about the steps it stayed up
    first_500 = curve[np.argmax(curve[:, 1] >= 500), 0]
    print(f"seed {seed}: mean reward sum first passed 500 at step {first_500:.0f}, last record {curve[-1, 1]:.0f}")
    models.append(model)
ax.set_xlabel("steps gathered")
ax.set_ylabel("mean reward sum of the last 10 episodes")
ax.legend()
fig.tight_layout()
fig.savefig("ppo_ip_curve.png", dpi=200)
print("saved: ppo_ip_curve.png")

# a trained policy is tested without sampling, with its mean action only
env = gym.make("InvertedPendulum-v5")
for seed, model in enumerate(models):
    lengths = []
    for episode in range(10):
        state, _ = env.reset(seed=100 + episode)
        for step in range(1, 1001):
            with torch.no_grad():
                action = model.policy.mean_net(torch.as_tensor(state, dtype=torch.float32)).numpy()
            state, _, terminated, truncated, _ = env.step(np.clip(action, -3, 3))
            if terminated or truncated:
                break
        lengths.append(step)
    print(f"seed {seed} policy, test of 10 episodes: {lengths}")
