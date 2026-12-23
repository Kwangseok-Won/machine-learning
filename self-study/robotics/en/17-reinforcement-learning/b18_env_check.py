# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c17/b18_env_check.py
import numpy as np
from gymnasium.utils.env_checker import check_env

from pendulum_swingup_env import PendulumSwingUpEnv

env = PendulumSwingUpEnv()
check_env(env)                                           # does it keep Gymnasium's contract? (an error if not)
print("passed / observation space:", env.observation_space, "/ action space:", env.action_space)

state, _ = env.reset(seed=0)
print("first observation [cos(theta), sin(theta), angular velocity]:", state.round(3))
for name, choose_action in [("still", lambda: np.zeros(1)), ("random", env.action_space.sample)]:
    env.action_space.seed(0)
    state, _ = env.reset(seed=0)
    reward_sum, step, truncated = 0.0, 0, False
    while not truncated:
        state, reward, terminated, truncated, info = env.step(choose_action())
        reward_sum += reward
        step += 1
    print(f"{name}: cut after {step} steps, reward sum {reward_sum:.0f}, last error {info['error_deg']:.0f} deg")
