"""Learn how a robot moves on a rail, then plan inside the learned model."""
from itertools import product

DOCK = 4
RECORDS = [(1, 1, 2), (2, 1, 3), (3, -1, 2), (2, 0, 2)]  # cell, action, next cell


def learn(records):
    """Fit w in: next = cell + w * action."""
    w = 0.0
    for _ in range(100):
        slope = sum(2 * (z + w * a - after) * a for z, a, after in records)
        w -= 0.1 * slope / len(records)
    return w


def imagine(cell, actions, w):
    """Sum of predicted rewards. The real robot does not move."""
    total = 0.0
    for action in actions:
        cell += w * action
        total -= abs(cell - DOCK)
    return total


def plan(cell, w, horizon=3):
    return max(product((-1, 0, 1), repeat=horizon), key=lambda actions: imagine(cell, actions, w))


def drive(w, replan, cell=1, steps=3):
    cells, actions = [cell], plan(cell, w)
    for step in range(steps):
        cell += plan(cell, w)[0] if replan else actions[step]  # the real move
        cells.append(cell)
    return cells


print(f"learned w = {learn(RECORDS):.3f}")
for w in (1.0, 1.5, 3.0, -1.0):
    print(f"w = {w:4.1f}  plan once {drive(w, False)}  replan every step {drive(w, True)}")
