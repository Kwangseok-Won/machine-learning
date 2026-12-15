# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c14/%EC%8B%9C%ED%97%98%EA%B8%B8.py
"""Chapter 14: the path for testing path tracking. A straight, a right-angle corner and a wave section, one after another."""
import numpy as np

from tracking_tools import resample_path

_polyline = np.array([[0.0, 0.0], [3.0, 0.0], [3.0, 2.0]])
_wave_x = np.linspace(3.0, 7.0, 81)
_wave = np.column_stack([_wave_x, 2.0 + 0.4 * np.sin((_wave_x - 3.0) * np.pi)])
TRIAL_PATH = resample_path(np.vstack([_polyline, _wave[1:]]), 0.05)
