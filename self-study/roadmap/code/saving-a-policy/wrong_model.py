"""Load the saved numbers into models that do not fit."""
import textwrap

import torch

from ppo_tools import ActorCritic
from rl_tools import GaussianPolicy

state = torch.load("swingup_policy.pt", weights_only=True)
print(ActorCritic(3, 1).load_state_dict(state))              # the same model: everything fits
tries = {"four inputs instead of three": ActorCritic(4, 1), "the policy alone": GaussianPolicy(3, 1)}
for name, model in tries.items():
    try:
        model.load_state_dict(state)
    except RuntimeError as error:
        print(f"--- {name}")
        for line in str(error).splitlines():
            print(textwrap.fill(line.strip(), 100, initial_indent="  ", subsequent_indent="    "))
