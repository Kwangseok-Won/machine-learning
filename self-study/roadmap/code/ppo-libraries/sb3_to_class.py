"""Put the numbers that Stable-Baselines3 trained into the class's own model: only the names differ."""
import io
import zipfile

import torch

from pendulum_swingup_env import PendulumSwingUpEnv
from ppo_tools import ActorCritic
from swingup_test import evaluate, mean_action

CLASS_NAMES = {"log_std": "policy.log_std",
               "mlp_extractor.policy_net": "policy.mean_net", "action_net": "policy.mean_net.4",
               "mlp_extractor.value_net": "value_net", "value_net": "value_net.4"}


def class_name(name):
    start = next(key for key in CLASS_NAMES if name == key or name.startswith(key + "."))
    return CLASS_NAMES[start] + name[len(start):]


with zipfile.ZipFile("swingup_sb3_2.zip") as archive:
    policy = torch.load(io.BytesIO(archive.read("policy.pth")), weights_only=True)
model = ActorCritic(3, 1)
print(model.load_state_dict({class_name(name): tensor for name, tensor in policy.items()}))
result = evaluate(PendulumSwingUpEnv(), mean_action(model), n_episodes=20)
print(f"success rate over 20 test episodes {result['success_rate']:.0%}")
