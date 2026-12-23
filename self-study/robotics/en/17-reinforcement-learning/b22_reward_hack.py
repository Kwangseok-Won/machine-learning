# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c17/b22_reward_hack.py
import gymnasium as gym
import matplotlib.pyplot as plt
import numpy as np

from pendulum_swingup_env import PendulumSwingUpEnv
from ppo_tools import train
from swingup_test import mean_action

plt.rcParams["axes.unicode_minus"] = False


def height_reward(angle: float, angular_velocity: float, torque: float) -> float:
    return float(-np.cos(angle))                            # the higher the better: hanging -1, upright +1


def height_speed_reward(angle: float, angular_velocity: float, torque: float) -> float:
    return float(-np.cos(angle) + 0.1 * abs(angular_velocity))   # a bonus for speed, "to encourage swinging"


fig, ax = plt.subplots(figsize=(7, 3.2))
for name, reward_fn in [("height only", height_reward), ("height + speed bonus", height_speed_reward)]:
    env = gym.wrappers.TransformReward(PendulumSwingUpEnv(reward_fn=reward_fn), lambda r: 0.1 * r)
    model, _ = train(env, total_steps=200_000, seed=0)
    policy = mean_action(model)
    state, _ = env.reset(seed=1000)
    angles, rewards, truncated = [], [], False
    while not truncated:
        state, reward, _, truncated, info = env.step(policy(state))
        angles.append(env.unwrapped.data.qpos[0])
        rewards.append(reward / 0.1)
    angles = np.array(angles)
    ax.plot(np.arange(1, 601) * 0.01, np.rad2deg(angles), label=name)
    print(f"{name:20s}: in 6 s {abs(angles[-1] - angles[0]) / (2 * np.pi):4.1f} turns, "
          f"last error {info['error_deg']:5.1f} deg, mean reward per step {np.mean(rewards):.2f}")
ax.set_xlabel("time (s)")
ax.set_ylabel("angle (deg, not wrapped)")
ax.legend()
fig.tight_layout()
fig.savefig("reward_hack.png", dpi=200)
print("saved: reward_hack.png")
