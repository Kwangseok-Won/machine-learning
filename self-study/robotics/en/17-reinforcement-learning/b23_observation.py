# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c17/b23_observation.py
import gymnasium as gym
import numpy as np

from pendulum_swingup_env import PendulumSwingUpEnv
from ppo_tools import train
from swingup_test import evaluate, mean_action


def raw_angle(state: np.ndarray) -> np.ndarray:
    """Turn [cos, sin, angular velocity] into [theta (-pi to pi), angular velocity]. Upright is then in two places, +pi and -pi."""
    return np.array([np.arctan2(state[1], state[0]), state[2]], dtype=np.float32)


def make_env(kind: str) -> gym.Env:
    env = gym.wrappers.TransformReward(PendulumSwingUpEnv(), lambda r: 0.1 * r)
    if kind == "raw angle":
        space = gym.spaces.Box(-np.inf, np.inf, shape=(2,), dtype=np.float32)
        env = gym.wrappers.TransformObservation(env, raw_angle, space)
    if kind == "cos, sin + normalized":
        env = gym.wrappers.NormalizeObservation(env)             # by the mean and std of the observations seen so far
    return env


for kind in ["raw angle", "cos, sin", "cos, sin + normalized"]:
    env = make_env(kind)
    model, _ = train(env, total_steps=200_000, seed=0)
    if kind == "cos, sin + normalized":
        env.update_running_mean = False                          # in the test the mean and std no longer change
    result = evaluate(env, mean_action(model))
    print(f"{kind:21s}: success rate over 20 test episodes {result['success_rate']:4.0%}")
