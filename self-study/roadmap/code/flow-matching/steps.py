import math
import random

def velocity(x, tau):
    data = 2 * math.tanh(2 * tau * x / (1 - tau) ** 2)
    return (data - x) / (1 - tau)

def sample(noise, steps):
    x = noise
    for i in range(steps):
        x += velocity(x, i / steps) / steps
    return x

random.seed(0)
noises = [random.gauss(0, 1) for _ in range(20000)]
for steps in (1, 2, 3, 5, 10):
    ends = [sample(e, steps) for e in noises]
    between = sum(abs(x) < 1.5 for x in ends) / len(ends)
    print(steps, f"{between:.1%}", round(sample(0.5, steps), 2))
