# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c17/b03_hand_policy.py
import gymnasium as gym
import numpy as np


def try_out(gains: list[float]) -> str:
    """Play one episode with a hand-written policy: push by the observation times the gains, added up."""
    env = gym.make("InvertedPendulum-v5")
    state, _ = env.reset(seed=0)
    for step in range(1, 2000):
        action = np.clip([np.dot(gains, state)], -3, 3)       # policy: state -> action
        state, reward, terminated, truncated, _ = env.step(action)
        if terminated or truncated:
            return (f"ended at step {step}, terminated={terminated}, truncated={truncated}, "
                    f"cart position {state[0]:+.2f} m, pole angle {state[1]:+.3f} rad")


# order of the observation: [cart position, pole angle, cart velocity, pole angular velocity]
print("PD on the pole only          :", try_out([0, 10, 0, 1]))
print("policy that sees the cart too:", try_out([1, 10, 1, 1]))
