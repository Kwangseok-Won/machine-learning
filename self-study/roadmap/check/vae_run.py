"""VAE on MNIST with two latent numbers and four weights of the KL term (needs torch and numpy, about ten minutes on a CPU).

    python check/vae_run.py <folder with the four .gz files of MNIST> > check/vae_runs.txt

The net is the one of PyTorch's example (784, 400, latent, 400, 784) with 2 latent numbers instead of 20. The loss is the
sum of BCE over the pixels plus beta times the sum of KL over the latent numbers, both as a mean over the pictures.
"""
import gzip
import sys
from pathlib import Path

import numpy as np
import torch
from torch import nn
from torch.nn import functional as F

torch.set_num_threads(3)
FOLDER = Path(sys.argv[1])
EPOCHS, BATCH, LATENT = 10, 128, 2


def pictures(name: str) -> torch.Tensor:
    raw = np.frombuffer(gzip.open(FOLDER / name).read(), np.uint8, offset=16)
    return torch.tensor(raw.reshape(-1, 784).astype(np.float32) / 255)


def labels(name: str) -> torch.Tensor:
    return torch.tensor(np.frombuffer(gzip.open(FOLDER / name).read(), np.uint8, offset=8).astype(np.int64))


class Net(nn.Module):
    def __init__(self) -> None:
        super().__init__()
        self.body = nn.Linear(784, 400)
        self.mean = nn.Linear(400, LATENT)
        self.logvar = nn.Linear(400, LATENT)
        self.decoder = nn.Sequential(nn.Linear(LATENT, 400), nn.ReLU(), nn.Linear(400, 784))

    def encode(self, x: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor]:
        h = F.relu(self.body(x))
        return self.mean(h), self.logvar(h)


def kl(mean: torch.Tensor, logvar: torch.Tensor) -> torch.Tensor:
    return 0.5 * (mean**2 + logvar.exp() - logvar - 1).sum(1).mean()


def train(beta: float, seed: int, x: torch.Tensor) -> Net:
    torch.manual_seed(seed)
    net = Net()
    optimizer = torch.optim.Adam(net.parameters(), lr=1e-3)
    for _ in range(EPOCHS):
        for batch in torch.randperm(len(x)).split(BATCH):
            mean, logvar = net.encode(x[batch])
            z = mean + (0.5 * logvar).exp() * torch.randn_like(mean)
            bce = F.binary_cross_entropy_with_logits(net.decoder(z), x[batch], reduction="sum") / len(batch)
            optimizer.zero_grad()
            (bce + beta * kl(mean, logvar)).backward()
            optimizer.step()
    return net.eval()


def judge(x: torch.Tensor, y: torch.Tensor) -> nn.Module:
    """A small classifier that says how sure it is which digit a picture shows."""
    torch.manual_seed(0)
    net = nn.Sequential(nn.Linear(784, 256), nn.ReLU(), nn.Linear(256, 10))
    optimizer = torch.optim.Adam(net.parameters(), lr=1e-3)
    for _ in range(3):
        for batch in torch.randperm(len(x)).split(BATCH):
            optimizer.zero_grad()
            F.cross_entropy(net(x[batch]), y[batch]).backward()
            optimizer.step()
    return net.eval()


x_train, x_test = pictures("train-images-idx3-ubyte.gz"), pictures("t10k-images-idx3-ubyte.gz")
y_train, y_test = labels("train-labels-idx1-ubyte.gz"), labels("t10k-labels-idx1-ubyte.gz")
grader = judge(x_train, y_train)
print(f"torch {torch.__version__.split('+')[0]}, {len(x_train)} pictures to learn from, {len(x_test)} to test, {EPOCHS} epochs, latent {LATENT}")
with torch.no_grad():
    score = grader(x_test).softmax(1)
    print(f"grader, real test pictures: right {(score.argmax(1) == y_test).float().mean():.3f}, sure {score.max(1).values.mean():.3f}")
print("beta seed | bce    kl    | std of the means  mean sigma | prior: in a range of a picture, sure, digits drawn 0 to 9")
for beta in (0.0, 1.0, 10.0, 100.0):
    for seed in range(3):
        net = train(beta, seed, x_train)
        with torch.no_grad():
            torch.manual_seed(100)
            mean, logvar = net.encode(x_test)
            sigma = (0.5 * logvar).exp()
            z = mean + sigma * torch.randn_like(mean)
            bce = F.binary_cross_entropy_with_logits(net.decoder(z), x_test, reduction="sum") / len(x_test)
            prior = torch.randn(2000, LATENT)
            # A point of the prior is covered when some test picture has it within two sigma in every latent number.
            covered = torch.cat([((p[:, None] - mean).abs() < 2 * sigma).all(2).any(1) for p in prior.split(200)]).float().mean()
            score = grader(net.decoder(prior).sigmoid()).softmax(1)
            digits = torch.bincount(score.argmax(1), minlength=10).tolist()
            a, b = mean.std(0).tolist()
            print(f"{beta:5} {seed} | {bce:6.1f} {kl(mean, logvar):6.2f} | {a:6.2f} {b:6.2f}  {sigma.mean():.4f} | {covered:.3f} {score.max(1).values.mean():.3f} {digits}", flush=True)
