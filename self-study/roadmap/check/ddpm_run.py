"""Sampling with a network that names the noise exactly, for data at two points or two bells (needs numpy, seconds).

    python check/ddpm_run.py > check/ddpm_runs.txt

T = 1000 with the linear schedule of Ho et al. The answer of the network comes from the data distribution by Bayes' rule.
"""
import numpy as np

T = 1000
beta = np.linspace(1e-4, 0.02, T)
alpha = 1 - beta
bar = np.cumprod(alpha)


def answer(x: np.ndarray, i: int, width: float) -> np.ndarray:
    """Mean of the noise given x at step i + 1, for data at -2 and +2, each spread by width."""
    a, v = np.sqrt(bar[i]), bar[i] * width**2 + 1 - bar[i]
    plus = 1 / (1 + np.exp(np.clip(-4 * a * x / v, -700, 700)))
    x0 = sum(p * (c + a * width**2 / v * (x - a * c)) for p, c in ((plus, 2.0), (1 - plus, -2.0)))
    return (x - a * x0) / np.sqrt(1 - bar[i])


def ddpm(n: int, width: float, seed: int, fresh: bool = True, keep: int = 0) -> tuple[np.ndarray, list]:
    rng = np.random.default_rng(seed)
    x = rng.standard_normal(n)
    paths = [(T, x[:keep].copy())]
    for i in range(T - 1, -1, -1):
        x = (x - beta[i] / np.sqrt(1 - bar[i]) * answer(x, i, width)) / np.sqrt(alpha[i])
        if i > 0 and fresh:
            x = x + np.sqrt(beta[i]) * rng.standard_normal(n)
        if i % 20 == 0:
            paths.append((i, x[:keep].copy()))
    return x, paths


def ddim(n: int, width: float, seed: int, steps: int) -> np.ndarray:
    x = np.random.default_rng(seed).standard_normal(n)
    marks = [round(T * (steps - j) / steps) for j in range(steps + 1)]
    for t, s in zip(marks, marks[1:]):
        e = answer(x, t - 1, width)
        x0 = (x - np.sqrt(1 - bar[t - 1]) * e) / np.sqrt(bar[t - 1])
        x = x0 if s == 0 else np.sqrt(bar[s - 1]) * x0 + np.sqrt(1 - bar[s - 1]) * e
    return x


print("two bells at -2 and +2, each 0.5 wide, 20000 samples: mean and standard deviation of the positive ones")
for fresh in (True, False):
    for seed in (0, 1, 2):
        x, _ = ddpm(20000, 0.5, seed, fresh)
        print(f"fresh noise {fresh!s:5} seed {seed}: {x[x > 0].mean():.2f} {x[x > 0].std():.2f}")
print("two points at -2 and +2, 4000 samples: share at +2, samples between -1.5 and 1.5")
for seed in (0, 1, 2):
    x, paths = ddpm(4000, 0.0, seed, keep=12)
    print(f"ddpm seed {seed}: {(x > 0).mean():.3f} {(abs(x) < 1.5).sum()}")
    if seed == 0:
        kept = paths
print("two points, ddim: steps, share between -1.5 and 1.5, share within 0.1 of a point")
for steps in (1, 2, 3, 5, 10, 20, 50):
    x = ddim(4000, 0.0, 0, steps)
    print(f"ddim {steps:3}: {(abs(x) < 1.5).mean():.3f} {(abs(abs(x) - 2) < 0.1).mean():.3f}")
print("paths of 12 samples (seed 0): step, values")
for t, values in kept:
    print(f"path {t:4} " + " ".join(f"{v:.3f}" for v in values))
