"""A person stands in a cell, then leaves: how many passing rays until it is free?"""
import math


def chapter_11(hits, passes):
    """Log-odds +0.85 and -0.4, clipped at 5: free once the sum is below 0."""
    return min(0.85 * hits, 5) - 0.4 * passes < 0


def slam_toolbox(hits, passes):
    """Share of rays that ended here. The code counts a ray that ends here twice."""
    return hits / (2 * hits + passes) <= 0.1


def cartographer(hits, passes):
    """The odds times p / (1 - p) for every ray, p = 0.55 or 0.49."""
    seen = min(hits * math.log(0.55 / 0.45), math.log(0.9 / 0.1))  # clipped at p = 0.9
    return seen + passes * math.log(0.49 / 0.51) < 0


print("hits   chapter 11   slam_toolbox   Cartographer")
for hits in (1, 3, 10):
    counts = []
    for free in (chapter_11, slam_toolbox, cartographer):
        passes = 0
        while not free(hits, passes):
            passes += 1
        counts.append(passes)
    print(f"{hits:4d} {counts[0]:12d} {counts[1]:14d} {counts[2]:14d}")
