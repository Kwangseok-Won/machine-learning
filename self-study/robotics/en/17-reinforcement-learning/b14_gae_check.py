# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c17/b14_gae_check.py
import torch

from ppo_tools import GAE
from rl_tools import discounted_returns

reward = torch.tensor([0.0, 0.0, 0.0, 1.0])               # a reward at the last step only
value = torch.tensor([0.5, 0.6, 0.8, 0.9])                # what the value network says now (made-up numbers)
next_value = torch.tensor([0.6, 0.8, 0.9, 0.0])           # after the last step the episode is over, so 0
boundary = torch.tensor([0.0, 0.0, 0.0, 1.0])
gamma = 0.9

print("lambda=0           :", GAE(reward, value, next_value, boundary, gamma, 0.0).numpy().round(3))
print("one-step surprise d:", (reward + gamma * next_value - value).numpy().round(3))
print("lambda=1           :", GAE(reward, value, next_value, boundary, gamma, 1.0).numpy().round(3))
print("G - V              :", (torch.tensor(discounted_returns(reward.tolist(), gamma)) - value).numpy().round(3))
print("lambda=0.95        :", GAE(reward, value, next_value, boundary, gamma, 0.95).numpy().round(3))
