"""For which 64-bit functions does NumPy give the bits of the C library, and which functions differ between two libraries?

usage: python numpy_and_c_library.py [<path of ucrtbase.dll>]

One million values each. With a DLL, the C library of this Linux is also compared with the one of Windows.
"""

import math
import os
import sys

import numpy as np
from windows_math import WindowsMath, elementwise

N = 1_000_000
rng = np.random.default_rng(20261222)
angle, exponent = rng.uniform(-np.pi, np.pi, N), rng.uniform(-30, 5, N)
probability, y, x = rng.uniform(1e-6, 1, N), rng.uniform(-10, 10, N), rng.uniform(-10, 10, N)
CASES = {"sin": ("sin", [angle]), "cos": ("cos", [angle]), "tan": ("tan", [angle]), "arctan2": ("atan2", [y, x]),
         "exp": ("exp", [exponent]), "log": ("log", [probability]), "sqrt": ("sqrt", [probability])}


def difference(a: np.ndarray, b: np.ndarray) -> str:
    steps = np.abs(a.view(np.int64) - b.view(np.int64))
    return f"{int((steps > 0).sum()):6d} differ, by {int(steps.max())} step at most"


windows = WindowsMath(sys.argv[1]) if len(sys.argv) > 1 else None
print(f"{N} values each. NPY_DISABLE_CPU_FEATURES: {os.environ.get('NPY_DISABLE_CPU_FEATURES', 'not set')}")
for name, (c_name, arguments) in CASES.items():
    c_library = elementwise(getattr(math, c_name))(*arguments)
    line = f"{name:7} NumPy and the C library: {difference(getattr(np, name)(*arguments), c_library)}"
    if windows is not None:
        line += f" | Windows and the C library: {difference(windows.ufunc(c_name, len(arguments))(*arguments), c_library)}"
    print(line)
