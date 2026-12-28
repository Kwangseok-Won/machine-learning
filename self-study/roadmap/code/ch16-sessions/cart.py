"""Cart MPC with three actions, based on learn2b slides 17 and 48."""
from itertools import product

dt = 0.1
wall = 0.05
actions = (-1, 0, 1)


def advance(p, v, u):
    return p + dt * v + 0.5 * dt**2 * u, v + dt * u


def cost(p, v, plan):
    total = 0
    for u in plan:
        p, v = advance(p, v, u)
        if p > wall + 1e-10:
            return float("inf")
        total += p**2 + 0.1 * v**2 + 0.01 * u**2
    return total


def drive(horizon):
    p, v = -0.2, 0.6
    print(f"N = {horizon}")
    for k in range(12):
        plans = product(actions, repeat=horizon)
        score, plan = min((cost(p, v, seq), seq) for seq in plans)
        if score == float("inf"):
            print("No feasible plan")
            break
        p, v = advance(p, v, plan[0])
        print(f"{k + 1:2}  u={plan[0]:2}  p={p:6.3f}  v={v:5.2f}")
    return p, v


for n in (1, 6):
    drive(n)
