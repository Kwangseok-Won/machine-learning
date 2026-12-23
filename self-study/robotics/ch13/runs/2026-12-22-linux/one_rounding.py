"""Run a class script with NumPy's uniform(low, high) in one rounding: low + (high - low) * u as a fused multiply-add.

NumPy computes this in C (random_uniform). In its wheels for macOS on Apple silicon the compiler joined the product and
the sum into the instruction fmadd, which rounds once; in the wheels for Linux and Windows they are two instructions
with two roundings (wheel_fmadd.txt). Only the last digit of about half of the numbers changes.
usage: python one_rounding.py <class script>"""

import math
import runpy
import sys

import numpy as np

real_default_rng = np.random.default_rng


class OneRounding:
    """A NumPy generator with another uniform(). Every other method is NumPy's own."""

    def __init__(self, seed: int | None) -> None:
        self.rng = real_default_rng(seed)

    def __getattr__(self, name: str):
        return getattr(self.rng, name)

    def uniform(self, low, high) -> np.ndarray:
        return np.array([math.fma(float(b) - float(a), self.rng.random(), float(a)) for a, b in zip(low, high, strict=True)])


def main() -> None:
    new, old = OneRounding(0), real_default_rng(0)
    low, high = [-np.pi, -np.pi], [np.pi, np.pi]
    pairs = [(new.uniform(low, high), old.uniform(low, high)) for _ in range(2000)]
    print("numbers with another last digit:", sum(int((a != b).sum()) for a, b in pairs), "of 4000, largest difference",
          max(float(np.abs(a - b).max()) for a, b in pairs))
    np.random.default_rng = lambda seed=None: OneRounding(seed)
    sys.argv = sys.argv[1:]
    runpy.run_path(sys.argv[0], run_name="__main__")


if __name__ == "__main__":
    main()
