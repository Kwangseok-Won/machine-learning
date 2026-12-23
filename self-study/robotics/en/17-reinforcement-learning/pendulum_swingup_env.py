# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c17/%EC%A7%84%EC%9E%90%ED%9D%94%EB%93%A4%EA%B8%B0%ED%99%98%EA%B2%BD.py
"""Chapter 17: the pendulum swing-up of chapter 16 wrapped as a Gymnasium environment."""
from collections.abc import Callable

import gymnasium as gym
import mujoco
import numpy as np

from pendulum_scene import TORQUE_LIMIT, make_scene, upright_error


class PendulumSwingUpEnv(gym.Env):
    """Observation [cos(theta), sin(theta), angular velocity], action -1 to 1 (times the torque limit),
    reward the cost of chapter 16's MPPI with a minus sign."""

    metadata = {"render_modes": ["rgb_array"], "render_fps": 100}

    def __init__(self, max_steps: int = 600, reward_fn: Callable[[float, float, float], float] | None = None,
                 render_mode: str | None = None):
        self.model, self.data = make_scene()
        self.max_steps = max_steps
        self.reward_fn = reward_fn or mppi_cost_reward
        self.render_mode = render_mode
        self.observation_space = gym.spaces.Box(-np.inf, np.inf, shape=(3,), dtype=np.float32)
        self.action_space = gym.spaces.Box(-1.0, 1.0, shape=(1,), dtype=np.float32)
        self.renderer = None

    def _observation(self) -> np.ndarray:
        angle, angular_velocity = self.data.qpos[0], self.data.qvel[0]
        return np.array([np.cos(angle), np.sin(angle), angular_velocity], dtype=np.float32)

    def reset(self, *, seed: int | None = None, options: dict | None = None):
        super().reset(seed=seed)                                  # sets self.np_random from the seed
        mujoco.mj_resetData(self.model, self.data)
        self.data.qpos[0] = self.np_random.uniform(-0.1, 0.1)     # a little different each time, near the hanging pose
        self.data.qvel[0] = self.np_random.uniform(-0.1, 0.1)
        mujoco.mj_forward(self.model, self.data)
        self.step_count = 0
        return self._observation(), {}

    def step(self, action: np.ndarray):
        torque = float(np.clip(action[0], -1.0, 1.0)) * TORQUE_LIMIT
        self.data.ctrl[0] = torque
        mujoco.mj_step(self.model, self.data)
        self.step_count += 1
        angle, angular_velocity = self.data.qpos[0], self.data.qvel[0]
        reward = self.reward_fn(angle, angular_velocity, torque)
        truncated = self.step_count >= self.max_steps       # it never falls to an end; only time cuts it
        return self._observation(), reward, False, truncated, {
            "error_deg": np.rad2deg(abs(upright_error(angle)))}

    def render(self) -> np.ndarray:
        if self.renderer is None:
            self.renderer = mujoco.Renderer(self.model, 240, 240)
        self.renderer.update_scene(self.data, camera="side")
        return self.renderer.render()

    def close(self) -> None:
        if self.renderer is not None:
            self.renderer.close()
            self.renderer = None


def mppi_cost_reward(angle: float, angular_velocity: float, torque: float) -> float:
    """Chapter 16's MPPI cost of one step (pose error^2 + 0.1 * angular velocity^2 + 0.01 * torque^2) with a minus sign."""
    return -float(upright_error(angle) ** 2 + 0.1 * angular_velocity ** 2 + 0.01 * torque ** 2)
