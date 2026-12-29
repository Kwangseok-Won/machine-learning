import math

def velocity(x, tau):
    data = 2 * math.tanh(2 * tau * x / (1 - tau) ** 2)
    return (data - x) / (1 - tau)

def place(noise, tau, steps=20000):
    x = noise
    for i in range(steps):
        x += velocity(x, tau * i / steps) * tau / steps
    return x

def mean_velocity(noise, tau):
    return (2 - place(noise, tau)) / (1 - tau)

noise = 0.5
for tau in (0, 0.25, 0.5):
    x = place(noise, tau)
    rate = (mean_velocity(noise, tau + 0.0001) - mean_velocity(noise, tau)) / 0.0001
    v, u = velocity(x, tau), mean_velocity(noise, tau)
    print(tau, f"x={x:.2f} v={v:.2f} rate={rate:.2f}", f"v+left*rate={v + (1 - tau) * rate:.2f} u={u:.2f}")
