"""Same names, same shapes, another calculation: loading does not notice."""
import torch
from torch import nn

from pendulum_swingup_env import PendulumSwingUpEnv
from ppo_tools import ActorCritic
from swingup_test import evaluate, mean_action

state = torch.load("swingup_policy.pt", weights_only=True)
for name, layer in [("Tanh, as in training", nn.Tanh), ("ReLU instead of Tanh", nn.ReLU)]:
    model = ActorCritic(3, 1)
    model.policy.mean_net[1] = model.policy.mean_net[3] = layer()
    print(name + ":", model.load_state_dict(state))
    result = evaluate(PendulumSwingUpEnv(), mean_action(model))
    print(f"    success rate over 20 test episodes: {result['success_rate']:.0%}")
