"""Weight three sample plans as in learn2b slide 107."""
from math import exp

costs = [10, 11, 14]
first_actions = [-1, 0, 1]
for temperature in (0.3, 1.0, 5.0):
    raw = [exp(-(cost - min(costs)) / temperature) for cost in costs]
    weights = [w / sum(raw) for w in raw]
    action = sum(w * u for w, u in zip(weights, first_actions))
    effective = 1 / sum(w**2 for w in weights)
    print(f"T={temperature}  weights={[round(w, 3) for w in weights]}")
    print(f"u={action:.3f}  effective count={effective:.2f}")
