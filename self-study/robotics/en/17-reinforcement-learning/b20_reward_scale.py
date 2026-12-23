# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c17/b20_reward_scale.py
import gymnasium as gym
import torch

from pendulum_swingup_env import PendulumSwingUpEnv
from ppo_tools import GAE, ActorCritic, collect

for scale in [1.0, 0.1]:
    torch.manual_seed(0)
    env = gym.wrappers.TransformReward(PendulumSwingUpEnv(), lambda r: scale * r)   # a wrapper that scales the reward
    model = ActorCritic(3, 1)
    batch, _, _, _ = collect(env, model, 2048, env.reset(seed=0)[0])
    with torch.no_grad():
        value = model.value(batch["state"])
        advantage = GAE(batch["reward"], value, model.value(batch["next_state"]), batch["boundary"], 0.99, 0.95)
    target_value = advantage + value
    distribution = model.policy.distribution(batch["state"])
    policy_loss = -(distribution.log_prob(batch["action"]).sum(-1) * (advantage - advantage.mean()) / advantage.std()).mean()
    value_loss = 0.5 * ((model.value(batch["state"]) - target_value) ** 2).mean()
    (policy_loss + value_loss).backward()
    policy_norm = torch.cat([p.grad.flatten() for p in model.policy.parameters()]).norm().item()
    value_norm = torch.cat([p.grad.flatten() for p in model.value_net.parameters()]).norm().item()
    print(f"reward x {scale}: mean target value {target_value.mean():8.1f}, gradient norm policy {policy_norm:.3f} / value {value_norm:6.1f}"
          f" -> cut at 0.5, the policy's share {policy_norm * 0.5 / max(0.5, (policy_norm**2 + value_norm**2) ** 0.5):.5f}")
