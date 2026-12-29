"""Cross-entropy method: draw, keep the best, draw again around them."""
import random
from statistics import fmean, pstdev


def score(action):
    return -abs(1 + action - 4)  # from cell 1, one move, dock at cell 4


def cem(samples, elites, rounds=10):
    mean, spread = 0.0, 2.0
    for _ in range(rounds):
        drawn = [random.gauss(mean, spread) for _ in range(samples)]
        best = sorted(drawn, key=score, reverse=True)[:elites]
        mean, spread = fmean(best), pstdev(best)
    return mean


random.seed(0)
for samples, elites in ((4, 2), (20, 5), (100, 10)):
    answers = [cem(samples, elites) for _ in range(1000)]
    missed = sum(abs(answer - 3) > 0.5 for answer in answers)
    print(f"{samples:3d} samples, {elites:2d} elites: off by more than 0.5 in {missed} of 1000 runs")
