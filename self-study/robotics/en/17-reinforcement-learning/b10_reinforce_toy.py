# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c17/b10_reinforce_toy.py
import torch

torch.manual_seed(0)
mean = torch.zeros(1, requires_grad=True)                 # the policy: a normal distribution with this mean and std 0.5
optimizer = torch.optim.SGD([mean], lr=0.05)


def reward(action: torch.Tensor) -> torch.Tensor:
    return -(action - 1.5) ** 2                          # the closer to 1.5 the better (the agent does not know this)


for iteration in range(1, 201):
    distribution = torch.distributions.Normal(mean, 0.5)
    actions = distribution.sample((16,))                 # throw 16 times
    rewards = reward(actions)
    loss = -(distribution.log_prob(actions) * rewards).mean()   # large reward: raise log_prob
    optimizer.zero_grad()
    loss.backward()
    optimizer.step()
    if iteration in (1, 10, 50, 100, 200):
        print(f"update {iteration:3d}: mean {mean.item():.3f}, "
              f"mean reward of 16 throws {rewards.mean().item():.3f}")
