"""Which NumPy functions give other bits when NumPy uses other CPU code paths on the same machine?

usage: python ufunc_bits.py save <file.npz>            (run once per setting of NPY_DISABLE_CPU_FEATURES)
       python ufunc_bits.py compare <a.npz> <b.npz>

"save" evaluates functions that the chapter-11 class code uses on fixed inputs (one million values each, the same
random numbers in every run). "compare" counts the values whose bits differ between two such files.
"""

import sys

import numpy as np


def save(path: str) -> None:
    rng = np.random.default_rng(0)
    x = rng.uniform(-10, 10, 1_000_000)
    y = rng.uniform(-10, 10, 1_000_000)
    p = rng.uniform(0.01, 0.99, 1_000_000)
    results = {
        "sin": np.sin(x),
        "cos": np.cos(x),
        "tan": np.tan(x),
        "arctan2": np.arctan2(y, x),
        "exp": np.exp(x),
        "log": np.log(p),
        "sqrt": np.sqrt(p),
        "hypot": np.hypot(x, y),
        "deg2rad": np.deg2rad(x),
        "sum_and_norm": np.array([x.sum(), (x * y).sum(), np.linalg.norm(x)]),
        "matmul_3x3": rng.uniform(-1, 1, (1000, 3, 3)) @ rng.uniform(-1, 1, (1000, 3, 3)),
        "svd_2x2": np.linalg.svd(rng.uniform(-1, 1, (1000, 2, 2)))[0],
        "normal": np.random.default_rng(1).normal(0, 0.02, 1_000_000),
    }
    np.savez(path, **results)


def compare(path_a: str, path_b: str) -> None:
    a, b = np.load(path_a), np.load(path_b)
    for name in a.files:
        differs = a[name] != b[name]
        count = int(differs.sum())
        largest = float(np.max(np.abs(a[name][differs] - b[name][differs]) / np.abs(a[name][differs]))) if count else 0.0
        print(f"{name:12}: {count:6d} of {a[name].size:7d} values differ, largest relative difference {largest:.2e}")


if __name__ == "__main__":
    if sys.argv[1] == "save":
        save(sys.argv[2])
    else:
        compare(sys.argv[2], sys.argv[3])
