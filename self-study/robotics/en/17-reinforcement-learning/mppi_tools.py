# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c17/MPPI%EB%8F%84%EA%B5%AC.py
"""Chapter 16: MPPI (model predictive path integral control) with MuJoCo as the predictor. No training: roll out and choose."""
import mujoco
import numpy as np
from mujoco import rollout

from pendulum_scene import TORQUE_LIMIT, upright_error


class MPPI:
    def __init__(self, model: mujoco.MjModel, n_candidates: int = 128, n_steps: int = 100,
                 noise_std: float = 1.0, temperature: float = 1.0, seed: int = 0, n_threads: int = 8):
        self.model, self.K, self.T = model, n_candidates, n_steps
        self.noise_std, self.temperature = noise_std, temperature
        self.rng = np.random.default_rng(seed)
        self.imagined = [mujoco.MjData(model) for _ in range(n_threads)]   # data used for predictions only
        self.state_kind = mujoco.mjtState.mjSTATE_FULLPHYSICS
        self.current = np.empty(mujoco.mj_stateSize(model, self.state_kind))
        self.plan = np.zeros(n_steps)                                      # the best inputs so far (N·m)

    def cost(self, states: np.ndarray, inputs: np.ndarray) -> np.ndarray:
        """For each candidate, 'distance from upright + speed + effort' added up over time."""
        angle, angular_velocity = states[:, :, 1], states[:, :, 2]         # state = [time, qpos, qvel]
        return np.sum(upright_error(angle)**2 + 0.1 * angular_velocity**2 + 0.01 * inputs**2, axis=1)

    def choose(self, real: mujoco.MjData) -> float:
        """Roll out candidates from the present state and correct the plan by a mean weighted towards low cost."""
        mujoco.mj_getState(self.model, real, self.current, self.state_kind)
        noise = self.rng.normal(0, self.noise_std, size=(self.K, self.T))
        candidates = np.clip(self.plan + noise, -TORQUE_LIMIT, TORQUE_LIMIT)
        states, _ = rollout.rollout(self.model, self.imagined, self.current, candidates[:, :, None])
        costs = self.cost(states, candidates)
        weights = np.exp(-(costs - costs.min()) / self.temperature)        # the best candidate gets 1
        weights /= weights.sum()
        self.plan = weights @ candidates                                   # the weighted mean is the new plan
        first_input = float(self.plan[0])
        self.plan = np.r_[self.plan[1:], self.plan[-1]]                    # move one step forward for the next period
        return first_input
