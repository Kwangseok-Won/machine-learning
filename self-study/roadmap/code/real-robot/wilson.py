"""The Wilson interval of a success rate. Put your own counts into RESULTS."""
from math import sqrt

RESULTS = [("ACT", 20, 25), ("policy B", 15, 25)]  # name, successes, trials


def wilson(successes: int, trials: int, z: float = 1.96) -> tuple[float, float]:
    """Return both ends of the 95 % interval as numbers from 0 to 1."""
    rate = successes / trials
    center = rate + z**2 / (2 * trials)
    half = z * sqrt(rate * (1 - rate) / trials + z**2 / (4 * trials**2))
    scale = 1 + z**2 / trials
    return (center - half) / scale, (center + half) / scale


for name, successes, trials in RESULTS:
    low, high = wilson(successes, trials)
    print(f"{name}: {successes}/{trials}, interval {low:.0%} to {high:.0%}")
