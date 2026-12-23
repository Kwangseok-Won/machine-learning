"""Stop the class's PPO in the middle, go on from a file, and see what the file has to hold."""
import gymnasium as gym
import numpy as np
import torch

from pendulum_swingup_env import PendulumSwingUpEnv
from ppo_tools import GAE, ActorCritic, collect, update


def fresh():
    env = gym.wrappers.TransformReward(PendulumSwingUpEnv(), lambda r: 0.1 * r)
    model = ActorCritic(3, 1)
    return env, model, torch.optim.Adam(model.parameters(), lr=3e-4)


def rounds(env, model, optimizer, state, times, epochs=10, minibatch_size=64):
    """The loop of train(): gather 2048 steps, then update 320 times."""
    for _ in range(times):
        batch, state, _, _ = collect(env, model, 2048, state)
        with torch.no_grad():
            value, next_value = model.value(batch["state"]), model.value(batch["next_state"])
        advantage = GAE(batch["reward"], value, next_value, batch["boundary"], 0.99, 0.95)
        update(model, optimizer, batch, advantage, advantage + value, epochs, minibatch_size, 0.2)
    return state


def save(path, env, model, optimizer, state):
    sim = env.unwrapped
    pendulum = {"qpos": sim.data.qpos.tolist(), "qvel": sim.data.qvel.tolist(),
                "step_count": sim.step_count, "rng": sim.np_random.bit_generator.state}
    torch.save({"model": model.state_dict(), "optimizer": optimizer.state_dict(),
                "rng": torch.get_rng_state(), "pendulum": pendulum, "state": state.tolist()}, path)


def load(path, skip=None):
    """Put everything of the file back, except the part named by skip."""
    saved = torch.load(path, weights_only=True)
    torch.manual_seed(0)
    env, model, optimizer = fresh()
    env.reset(seed=0)
    model.load_state_dict(saved["model"])
    if skip != "optimizer":
        optimizer.load_state_dict(saved["optimizer"])
    sim, pendulum = env.unwrapped, saved["pendulum"]
    sim.data.qpos[:], sim.data.qvel[:] = pendulum["qpos"], pendulum["qvel"]
    sim.step_count, sim.np_random.bit_generator.state = pendulum["step_count"], pendulum["rng"]
    if skip != "random generator":
        torch.set_rng_state(saved["rng"])
    return env, model, optimizer, np.array(saved["state"], dtype=np.float32)


def numbers(model):
    return torch.nn.utils.parameters_to_vector(model.parameters()).detach().clone()


torch.manual_seed(0)
env, model, optimizer = fresh()
state = rounds(env, model, optimizer, env.reset(seed=0)[0], 50)
save("training.pt", env, model, optimizer, state)
rounds(env, model, optimizer, state, 5)                     # the run that nobody stopped
print("Five rounds after loading: largest difference from the run that was not stopped")
for skip in (None, "random generator", "optimizer"):
    env, resumed, optimizer, state = load("training.pt", skip)
    rounds(env, resumed, optimizer, state, 5)
    difference = (numbers(model) - numbers(resumed)).abs().max().item()
    print(f"  {'everything loaded' if skip is None else 'without the ' + skip:29s} {difference:.4f}")
print("The first update after loading: how far it moves the numbers (learning rate 0.0003)")
for skip in (None, "optimizer"):
    env, resumed, optimizer, state = load("training.pt", skip)
    before = numbers(resumed)
    rounds(env, resumed, optimizer, state, 1, epochs=1, minibatch_size=2048)
    moved = (numbers(resumed) - before).abs()
    name = "with the saved optimizer" if skip is None else "with a new optimizer"
    print(f"  {name:29s} middle value {moved.median().item():.6f}, largest {moved.max().item():.6f}")
