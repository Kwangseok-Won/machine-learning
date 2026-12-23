"""Write the data of the interactive figure and the reference its checks compare it with.

    <python with torch and mujoco> make_data.py <swingup_policy.pt> [--full <file>]

Run it with robotics/en/17-reinforcement-learning on PYTHONPATH; b26_train_save.py there writes the .pt file (the class's
own file holds the same numbers under Korean names). data.json: all 8,963 numbers as base64 of 32-bit floats, the shapes,
the pendulum's constants as MuJoCo has them, the start of the class's first test episode. ../../check/saving-a-policy.json:
what PyTorch gives for 200 observations, the 20 test episodes in MuJoCo, every 50th step, and which of the 361 start angles
from -180 to 180 degrees end upright there. --full writes every step.
"""
import argparse
import base64
import json
import sys
from pathlib import Path

import mujoco
import numpy as np
import torch
from pendulum_scene import TORQUE_LIMIT, make_scene
from pendulum_swingup_env import PendulumSwingUpEnv
from ppo_tools import ActorCritic
from swingup_test import evaluate, mean_action

HERE = Path(__file__).resolve().parent
parser = argparse.ArgumentParser()
parser.add_argument("policy", type=Path)
parser.add_argument("--full", type=Path)
args = parser.parse_args()

state = torch.load(args.policy, weights_only=True)
model = ActorCritic(3, 1)
model.load_state_dict(state)
numbers = np.concatenate([t.numpy().ravel() for t in state.values()]).astype("<f4")

scene, data = make_scene()
data.qpos[0] = np.pi / 2
mujoco.mj_forward(scene, data)
mass = np.zeros((1, 1))
mujoco.mj_fullM(scene, data, mass)
pendulum = {"inertia": float(mass[0, 0]), "gravity": float(data.qfrc_bias[0]), "damping": float(scene.dof_damping[0]), "limit": TORQUE_LIMIT}
if scene.opt.integrator != mujoco.mjtIntegrator.mjINT_EULER or scene.opt.timestep != 0.01:
    sys.exit("the page's step is written for MuJoCo's Euler step of 0.01 s")

env = PendulumSwingUpEnv()
policy = mean_action(model)
result = evaluate(env, policy)
tests = []
for seed in range(1000, 1020):
    observation, _ = env.reset(seed=seed)
    rows = [[float(env.data.qpos[0]), float(env.data.qvel[0]), float(policy(observation)[0])]]
    for _ in range(600):
        observation, *_ = env.step(policy(observation))
        rows.append([float(env.data.qpos[0]), float(env.data.qvel[0]), float(policy(observation)[0])])
    tests.append(rows)

def stands(degrees: float) -> bool:
    """The class's success rule for a start at this angle, at rest."""
    env.reset(seed=0)
    env.data.qpos[0], env.data.qvel[0] = np.radians(degrees), 0.0
    mujoco.mj_forward(env.model, env.data)
    observation, errors = env._observation(), []
    for _ in range(600):
        observation, _, _, _, info = env.step(policy(observation))
        errors.append(info["error_deg"])
    return max(errors[-100:]) < 10


starts = "".join(str(int(stands(d))) for d in range(-180, 181))
rng = np.random.default_rng(0)
angle, speed = rng.uniform(-np.pi, np.pi, 200), rng.uniform(-10, 10, 200)
seen = np.stack([np.cos(angle), np.sin(angle), speed], 1).astype(np.float32)
with torch.no_grad():
    action, value = model.policy.mean_net(torch.from_numpy(seen)).numpy()[:, 0], model.value(torch.from_numpy(seen)).numpy()

(HERE / "data.json").write_text(json.dumps({
    "tensors": [[name, list(t.shape)] for name, t in state.items()], "numbers": base64.b64encode(numbers.tobytes()).decode(),
    "pendulum": pendulum, "start": {"angle": tests[0][0][0], "speed": tests[0][0][1]}}) + "\n", encoding="utf-8", newline="\n")
reference = {"made_with": {"torch": torch.__version__, "mujoco": mujoco.__version__}, "success_rate": result["success_rate"], "upright_times": [round(t, 2) for t in result["upright_times"]],
             "stands_from_-180_to_180": starts, "every": 50, "tests": [rows[::50] for rows in tests],
             "observations": [[float(x) for x in row] for row in seen], "actions": [float(x) for x in action], "values": [float(x) for x in value]}
(HERE.parents[1] / "check" / "saving-a-policy.json").write_text(json.dumps(reference) + "\n", encoding="utf-8", newline="\n")
if args.full:
    args.full.write_text(json.dumps(reference | {"every": 1, "tests": tests}), encoding="utf-8")
print(f"OK: {numbers.size} numbers, start {np.degrees(tests[0][0][0]):.3f} deg {tests[0][0][1]:.4f} rad/s, success {result['success_rate']:.0%}, {pendulum}")
