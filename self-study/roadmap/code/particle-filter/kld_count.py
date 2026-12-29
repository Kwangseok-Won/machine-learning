"""How many particles AMCL draws: it counts the bins that hold one."""
import math

import numpy as np

ERR, Z = 0.05, 0.99                             # pf_err, pf_z
BIN = np.array([0.5, 0.5, math.radians(10)])    # m, m, rad


def needed(k, z=Z):
    """Particles needed when k bins hold at least one."""
    a = 2 / (9 * (k - 1))
    return math.ceil((k - 1) / (2 * ERR) * (1 - a + math.sqrt(a) * z) ** 3)


def drawn(spread, low=500, high=2000):
    """Draw from a cloud (x, y in m, heading in degrees) until there are enough."""
    rng = np.random.default_rng(0)
    sd = np.array([spread[0], spread[1], math.radians(spread[2])])
    bins = set()
    for n in range(1, high + 1):
        bins.add(tuple(np.floor(rng.normal(0, sd) / BIN).astype(int)))
        if len(bins) > 1 and n > min(max(needed(len(bins)), low), high):
            break
    return n, len(bins)


print("bins   needed   needed with z = 2.33")
for k in (2, 50, 100, 183):
    print(f"{k:4d} {needed(k):8d} {needed(k, 2.33):12d}")
print("cloud (m, m, deg)      drawn   bins")
for spread in [(0.1, 0.1, 5), (0.3, 0.3, 9), (0.5, 0.5, 15)]:
    n, k = drawn(spread)
    print(f"{spread!s:20s} {n:7d} {k:6d}")
