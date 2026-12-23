# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c17/b11_variance.py
import numpy as np

rng = np.random.default_rng(0)
mean, std = 0.0, 0.5


def estimate_gradient(reward_offset: float, baseline: bool) -> float:
    """From 16 throws, estimate once which way to move the mean (REINFORCE)."""
    actions = rng.normal(mean, std, 16)
    rewards = -(actions - 1.5) ** 2 + reward_offset
    if baseline:
        rewards = rewards - rewards.mean()               # measured from the mean of this round's rewards
    log_prob_gradient = (actions - mean) / std ** 2      # d log pi(a) / d mean
    return float(np.mean(log_prob_gradient * rewards))


print("true value (how much to raise the mean): 3.0")
for name, offset, baseline in [("rewards as they are", 0, False), ("every reward +100", 100, False),
                               ("+100, minus baseline", 100, True)]:
    estimates = np.array([estimate_gradient(offset, baseline) for _ in range(2000)])
    wrong_way = np.mean(estimates < 0) * 100
    print(f"{name:20s}: mean of the estimates {estimates.mean():6.2f}, std {estimates.std():6.2f}, wrong way {wrong_way:4.1f}%")
