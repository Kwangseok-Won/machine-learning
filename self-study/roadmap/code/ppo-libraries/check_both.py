"""Two checkers for the class's environment, and for one with a mistake."""
import textwrap
import warnings

import numpy as np
from gymnasium.utils.env_checker import check_env as gymnasium_check
from stable_baselines3.common.env_checker import check_env as sb3_check

from pendulum_swingup_env import PendulumSwingUpEnv


class ForgotFloat32(PendulumSwingUpEnv):
    """The observation leaves as float64, although the observation space says float32."""

    def _observation(self):
        return super()._observation().astype(np.float64)


def show(message):
    first_line = str(message).replace("\x1b[33m", "").replace("\x1b[0m", "").split("\n")[0]
    print(textwrap.fill(first_line, 100, initial_indent="    ", subsequent_indent="      "))


for env_class in (PendulumSwingUpEnv, ForgotFloat32):
    for name, check in [("Gymnasium", gymnasium_check), ("Stable-Baselines3", sb3_check)]:
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            mistake = None
            try:
                check(env_class())
            except AssertionError as error:
                mistake = error
        verdict = "stopped" if mistake else "passed"
        print(f"{env_class.__name__}, {name}: {verdict}, {len(caught)} warnings")
        for message in ([mistake] if mistake else []) + [warning.message for warning in caught]:
            show(message)
