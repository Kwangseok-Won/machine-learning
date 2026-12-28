"""Point-mass pendulum, using the parameters and cost of learn2b slides 125 and 128."""
from itertools import product
from math import degrees, pi, sin

dt = 0.01
mass, length = 1.0, 0.5
inertia = mass * length**2


def predict(angle, speed, plan):
    cost = 0
    for torque in plan:
        for _ in range(25):
            gravity = mass * 9.81 * length * sin(angle)
            speed += (torque - gravity) * dt / inertia
            angle += speed * dt
            error = angle % (2 * pi) - pi
            cost += error**2 + 0.1 * speed**2 + 0.01 * torque**2
    return cost, angle, speed


def swing(horizon):
    angle = speed = 0
    plans = list(product((-2, 0, 2), repeat=horizon))
    print(f"Look ahead {0.25 * horizon:.2f} s")
    for k in range(24):
        best = min(plans, key=lambda seq: predict(angle, speed, seq)[0])
        _, angle, speed = predict(angle, speed, best[:1])
        if k < 4 or (k + 1) % 4 == 0:
            error = abs(degrees(angle % (2 * pi) - pi))
            print(f"{(k + 1) / 4:4.2f} s  torque={best[0]:2}  error={error:5.1f} deg")
    return angle, speed


for n in (1, 4):
    swing(n)
