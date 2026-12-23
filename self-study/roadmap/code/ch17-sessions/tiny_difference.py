"""Add 0.0000001 to one of the 8,963 starting numbers and train again: same seed, another result."""
import gymnasium as gym
import torch

import ppo_tools
from pendulum_swingup_env import PendulumSwingUpEnv
from swingup_test import evaluate, mean_action


class Nudged(ppo_tools.ActorCritic):
    """The class's model with one starting number changed by a hair."""

    def __init__(self, *sizes):
        super().__init__(*sizes)
        with torch.no_grad():
            self.policy.mean_net[0].weight[0, 0] += 1e-7


def numbers(model):
    return torch.nn.utils.parameters_to_vector(model.parameters()).detach()


def train(model_class, steps, seed):
    ppo_tools.ActorCritic = model_class
    env = gym.wrappers.TransformReward(PendulumSwingUpEnv(), lambda r: 0.1 * r)
    return ppo_tools.train(env, total_steps=steps, seed=seed)[0]


original = ppo_tools.ActorCritic
for rounds in (1, 2, 5, 10, 20):
    a, b = train(original, rounds * 2048, seed=0), train(Nudged, rounds * 2048, seed=0)
    largest = (numbers(a) - numbers(b)).abs().max().item()
    print(f"seed 0 after {rounds:2d} rounds: largest difference between the two models {largest:.7f}")
for seed in range(5):
    model = train(Nudged, 200_000, seed)
    result = evaluate(PendulumSwingUpEnv(), mean_action(model), n_episodes=20)
    rate = result["success_rate"]
    print(f"seed {seed} with the nudge: success rate of 20 test episodes {rate:.0%}", flush=True)
