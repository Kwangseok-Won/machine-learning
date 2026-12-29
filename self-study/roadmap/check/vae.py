"""Every number of the lesson vae computed again, and the formulas by a second way (standard library only).

    python check/vae.py      prints what was computed; last line OK, or the values that differ

The table of beta comes from check/vae_run.py (PyTorch, MNIST) through check/vae_runs.txt.
"""
import math
import random
import re
import sys
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
failed: list[str] = []


def expect(what: str, value: float, want: float, tolerance: float = 0.00051) -> None:
    good = abs(value - want) <= tolerance
    print(f"{'ok ' if good else 'BAD'} {what}: {value:.6g} (written {want:g})")
    if not good:
        failed.append(what)


def holds(what: str, condition: bool) -> None:
    print(f"{'ok ' if condition else 'BAD'} {what}")
    if not condition:
        failed.append(what)


def kl(mu: float, sigma: float) -> float:
    return 0.5 * (mu**2 + sigma**2 - math.log(sigma**2) - 1)


def kl_by_sum(mu: float, sigma: float) -> float:
    """The definition: q log(q / p) added up over a fine grid."""
    step, total = sigma / 200, 0.0
    for i in range(-2000, 2001):
        z = mu + i * step
        log_q = -((z - mu) ** 2) / (2 * sigma**2) - math.log(sigma)
        total += math.exp(log_q) * (log_q + z * z / 2) * step / math.sqrt(2 * math.pi)
    return total


print("[autoencoder]")
for x, want in (((0.4, 0.6, 0.5), 0.02), ((0.2, 0.5, 0.8), 0.18)):
    z = sum(x) / 3
    expect(f"loss of {x}", sum((z - v) ** 2 for v in x), want, 1e-9)

print("\n[ranges]")
for k, want in ((1, 0.68), (2, 0.95)):
    expect(f"share within {k} sigma", math.erf(k / math.sqrt(2)), want, 0.0051)
expect("sigma from a log variance of -1.386", math.exp(-1.386 / 2), 0.5)
expect("sigma from a log variance of 0", math.exp(0), 1)

print("\n[reparameterization]")
mu, sigma, eps = 0.5, 2.0, 0.3


def loss(m: float, s: float) -> float:
    return (m + s * eps - 2) ** 2


expect("z", mu + sigma * eps, 1.1, 1e-9)
expect("loss", loss(mu, sigma), 0.81, 1e-9)
expect("gradient of mu", (loss(mu + 1e-6, sigma) - loss(mu - 1e-6, sigma)) / 2e-6, -1.8, 1e-6)
expect("gradient of sigma", (loss(mu, sigma + 1e-6) - loss(mu, sigma - 1e-6)) / 2e-6, -0.54, 1e-6)
expect("loss at mu = 0.51", loss(0.51, sigma), 0.7921, 1e-9)
expect("ratio", (loss(0.51, sigma) - loss(mu, sigma)) / 0.01, -1.79, 1e-9)
rng = random.Random(0)
made = [mu + sigma * rng.gauss(0, 1) for _ in range(200000)]
mean = sum(made) / len(made)
expect("mean of mu + sigma eps", mean, 0.5, 0.02)
expect("width of mu + sigma eps", math.sqrt(sum((v - mean) ** 2 for v in made) / len(made)), 2, 0.02)

print("\n[KL]")
for m, s, want in ((1, 1, 0.5), (0, 0.5, 0.318), (2, 1, 2), (0, 1, 0), (0, 2, 0.807), (3, 0.1, 6.308), (1, 0.5, 0.818)):
    expect(f"KL({m}, {s})", kl(m, s), want)
    expect(f"KL({m}, {s}) added up", kl_by_sum(m, s), want)
expect("encoder A", 0.01 + kl(3, 0.1), 6.318)
expect("encoder B", 0.2 + kl(1, 0.5), 1.018)
holds("the sum of A is more than six times that of B", 0.01 + kl(3, 0.1) > 6 * (0.2 + kl(1, 0.5)))
expect("BCE at 0.9", -math.log(0.9), 0.105)
expect("BCE at 0.1", -math.log(0.1), 2.303)

print("\n[ELBO]")
px = 0.5 * 0.2 + 0.5 * 0.6
expect("p(x)", px, 0.4, 1e-9)
expect("log p(x)", math.log(px), -0.916)


def elbo(q: float) -> float:
    return q * math.log(0.2) + (1 - q) * math.log(0.6) - q * math.log(q / 0.5) - (1 - q) * math.log((1 - q) / 0.5)


expect("ELBO at one half", elbo(0.5), -1.060)
expect("the true posterior", 0.5 * 0.2 / px, 0.25, 1e-9)
expect("ELBO at the true posterior", elbo(0.25), -0.916)
holds("no q gives more than log p(x)", all(elbo(i / 1000) <= math.log(px) + 1e-12 for i in range(1, 1000)))
expect("gap = KL to the true posterior", math.log(px) - elbo(0.5), 0.5 * math.log(0.5 / 0.25) + 0.5 * math.log(0.5 / 0.75), 1e-12)

print("\n[between two pictures, ACT]")
expect("a quarter of the way, first number", 0.75 * -2 + 0.25 * 2, -1, 1e-9)
expect("a quarter of the way, second number", 0.75 * 1 + 0.25 * -1, 0.5, 1e-9)
expect("numbers in a chunk", 100 * 14, 1400, 0)
expect("weight against a sum", 1400 * 10, 14000, 0)

print("\n[runs]")
runs = (KIT / "check" / "vae_runs.txt").read_text(encoding="utf-8")
lesson = (KIT / "lessons" / "vae.md").read_text(encoding="utf-8")
measured: dict[float, list[list[float]]] = {}
for beta, bce, div, a, b, width, covered in re.findall(r"^ *(\S+) \d \| +(\S+) +(\S+) \| +(\S+) +(\S+) +(\S+) \| (\S+)", runs, re.M):
    measured.setdefault(float(beta), []).append([float(bce), float(div), (float(a) + float(b)) / 2, float(width), 100 * float(covered)])
rows = re.findall(r"^\| (\d+) \| ([\d.]+) \| ([\d.]+) \| ([\d.]+) \| ([\d.]+) \| ([\d.]+)% \|$", lesson, re.M)
holds("four rows of three seeds", len(rows) == 4 and all(len(v) == 3 for v in measured.values()))
for beta, *cells in rows:
    for name, column, cell in zip(("bce", "KL", "spread of the means", "sigma", "covered"), zip(*measured[float(beta)]), cells):
        digits = len(cell.split(".")[1]) if "." in cell else 0
        expect(f"beta {beta}, {name}", sum(column) / 3, float(cell), 0.5001 * 10**-digits)

print("\n" + ("OK" if not failed else "differs: " + "; ".join(failed)))
sys.exit(1 if failed else 0)
