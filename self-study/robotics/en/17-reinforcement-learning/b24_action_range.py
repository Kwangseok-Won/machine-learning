# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c17/b24_action_range.py
import numpy as np
import torch

from rl_tools import GaussianPolicy

torch.manual_seed(0)
policy = GaussianPolicy(3, 1)                             # a fresh policy: mean near 0, standard deviation about 0.61
with torch.no_grad():
    actions = policy.distribution(torch.zeros(10000, 3)).sample().numpy().ravel()
print(f"sampled actions: mean {actions.mean():+.3f}, std {actions.std():.3f}")
for name, limit in [("-1 to 1 (this chapter's pendulum)", 1.0), ("-3 to 3 (InvertedPendulum)", 3.0),
                    ("-2000 to 2000 (torque in mN·m)", 2000.0)]:
    clipped_share = np.mean(np.abs(actions) > limit)
    print(f"{name:33s}: actions cut at the limit {clipped_share:6.1%}, the spread is {actions.std() / (2 * limit):.2%} of the range")
