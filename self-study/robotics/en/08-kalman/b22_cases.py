# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c08/b22_cases.py
import numpy as np

from ekf_tools import errors, run_ekf
from wheel_scene import drive

log = drive(100.0, np.random.default_rng(0))
cases = {
    "default (4 landmarks)": {},
    "2 landmarks (top)": {"use_landmarks": (0, 1)},
    "1 landmark": {"use_landmarks": (0,)},
    "Q 100 times smaller": {"q_scale": 0.01},
    "Q 100 times larger": {"q_scale": 100.0},
    "R 100 times smaller": {"r_scale": 0.01},
}
print(" case                  | pos mean | pos max  | heading mean | heading max")
for label, settings in cases.items():
    estimates, _ = run_ekf(log, **settings)
    pos_err, heading_err = errors(estimates, log["true"])
    heading_err_deg = np.rad2deg(np.abs(heading_err))
    print(f" {label:21s} | {pos_err.mean():.3f} m  | {pos_err.max():.3f} m  |    {heading_err_deg.mean():5.2f} deg |    {heading_err_deg.max():5.2f} deg")
