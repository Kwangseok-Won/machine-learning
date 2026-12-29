"""The run behind the figure loss-curve of the lesson pytorch-mlp: a small net on twelve noisy points, trained too long.

    <python with torch> check/pytorch-mlp_run.py > check/pytorch-mlp_runs.txt      half a minute on a CPU

Twelve points of sin(3x) with noise of standard deviation 0.4 to train on, sixty other points to validate on. Twenty seeds,
one line each; then the whole curve of seed 16, which shows the rise most clearly.
"""
import torch
from torch import nn

SHOWN = 16


def points(n: int) -> tuple[torch.Tensor, torch.Tensor]:
    x = 2 * torch.rand(n, 1) - 1
    return x, torch.sin(3 * x) + 0.4 * torch.randn(n, 1)


def train(seed: int) -> list[tuple[int, float, float]]:
    """(epoch, training loss, validation loss) before the update of each epoch."""
    torch.manual_seed(seed)
    x_train, y_train = points(12)
    x_val, y_val = points(60)
    model = nn.Sequential(nn.Linear(1, 32), nn.ReLU(), nn.Linear(32, 32), nn.ReLU(), nn.Linear(32, 1))
    optimizer = torch.optim.Adam(model.parameters(), lr=0.005)
    loss_function = nn.MSELoss()
    curve = []
    for epoch in range(1001):
        loss = loss_function(model(x_train), y_train)
        with torch.no_grad():
            curve.append((epoch, loss.item(), loss_function(model(x_val), y_val).item()))
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()
    return curve


torch.set_num_threads(1)
print(f"torch {torch.__version__}")
for seed in range(20):
    curve = train(seed)
    best = min(curve, key=lambda row: row[2])
    print(f"seed {seed} best {best[2]:.4f} at {best[0]} end {curve[-1][2]:.4f}")
    if seed == SHOWN:
        shown = curve
print(f"curve of seed {SHOWN}: epoch, training loss, validation loss")
for row in shown:
    print("{} {:.4f} {:.4f}".format(*row))
