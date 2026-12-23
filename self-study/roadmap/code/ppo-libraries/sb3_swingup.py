"""The class's pendulum trained with Stable-Baselines3 and tested with the class's own test."""
import sys
import time

import gymnasium as gym
from stable_baselines3 import PPO

from pendulum_swingup_env import PendulumSwingUpEnv
from swingup_test import evaluate

steps = int(sys.argv[1]) if len(sys.argv) > 1 else 200_000
for seed in range(3):
    env = gym.wrappers.TransformReward(PendulumSwingUpEnv(), lambda r: 0.1 * r)
    start = time.perf_counter()
    model = PPO("MlpPolicy", env, seed=seed, device="cpu")
    model.learn(total_timesteps=steps)
    elapsed = time.perf_counter() - start
    result = evaluate(PendulumSwingUpEnv(), lambda state: model.predict(state, deterministic=True)[0])
    times = result["upright_times"]
    upright = f", mean time to upright {sum(times) / len(times):.2f} s" if times else ""
    print(f"seed {seed}: {model.num_timesteps} steps in {elapsed:.0f} s, "
          f"success rate over 20 test episodes {result['success_rate']:.0%}{upright}", flush=True)
    model.save(f"swingup_sb3_{seed}")
