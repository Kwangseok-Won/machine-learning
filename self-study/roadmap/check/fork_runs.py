"""Small runs on the class's fork: a dot goes from (0, 0) to (0, 1) around a pillar, half of the demonstrations on each side.

    python fork_runs.py [mse|l1|cvae|steps|ensemble ...]      needs torch and numpy; without words all parts run (15 minutes)

The environment, the networks and the training are those of the class (build-src/vol3/v3c18: the fork, the policies with
several answers and b11, b12), rewritten in English. The first line of the part mse repeats the class's own run.
What the class does not try, and what these runs add:
  mse       chunks of 8 steps learned with the mean squared error
  l1        the absolute error with 50:50 and with 60:40 demonstrations
  cvae      a style number z as in ACT: an encoder sees the demonstrated chunk while learning, z = 0 when the policy runs
  steps     the class's diffusion policy, sampled with DDIM in 50, 10, 5, 2 and 1 steps after one and the same training,
            and how often the start noise alone decides the side
  ensemble  overlapping chunks of the diffusion policy averaged step by step, as temporal ensembling does
"""
import sys
import time

import numpy as np
import torch
from torch import nn

torch.set_num_threads(1)

START, GOAL = np.array([0.0, 0.0]), np.array([0.0, 1.0])
PILLAR, RADIUS = np.array([0.0, 0.3]), 0.15
STRIDE = 0.03                                                 # distance of one step
MAX_STEPS = 60
ROLLOUTS = 100


def demonstrations(count: int = 100, seed: int = 0, left_of_ten: int = 5) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """States, actions and episode numbers. With 5 of 10 the expert alternates left and right, as in the class."""
    rng = np.random.default_rng(seed)
    states, actions, numbers = [], [], []
    for i in range(count):
        left = i % 2 == 0 if left_of_ten == 5 else i % 10 < left_of_ten
        waypoint = np.array([-0.35 if left else 0.35, PILLAR[1]])
        p = START + rng.normal(0, 0.02, 2)
        for _ in range(MAX_STEPS):
            target = waypoint if p[1] < waypoint[1] - 0.05 else GOAL
            a = target - p
            a = a / max(np.linalg.norm(a), 1e-9) * STRIDE
            states.append(p.copy())
            actions.append(a)
            numbers.append(i)
            p = p + a
            if np.linalg.norm(p - GOAL) < STRIDE:
                break
    return np.array(states), np.array(actions), np.array(numbers)


def chunks(actions: np.ndarray, numbers: np.ndarray, k: int) -> np.ndarray:
    """For every step the k actions from there on; past the end of an episode its last action again."""
    out = np.empty((len(actions), k, actions.shape[1]))
    for i in range(len(actions)):
        last = np.searchsorted(numbers, numbers[i], side="right") - 1
        out[i] = actions[np.minimum(np.arange(i, i + k), last)]
    return out


def rollout(policy, count: int = ROLLOUTS) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Paths, successes and hits of the pillar of episodes that all start exactly at the start. Only the direction of an
    action counts. An episode succeeds when it comes within 0.05 of the goal and never touches the pillar."""
    p = np.tile(START, (count, 1))
    paths, hit, there = [p.copy()], np.zeros(count, bool), np.zeros(count, bool)
    for _ in range(MAX_STEPS):
        a = policy(p)
        a = a / np.maximum(np.linalg.norm(a, axis=1, keepdims=True), 1e-9) * STRIDE
        p = np.where(there[:, None], p, p + a)
        hit |= np.linalg.norm(p - PILLAR, axis=1) < RADIUS
        there |= np.linalg.norm(p - GOAL, axis=1) < 0.05
        paths.append(p.copy())
    return np.stack(paths, axis=1), there & ~hit, hit


def mlp(inputs: int, outputs: int, width: int = 128) -> nn.Sequential:
    return nn.Sequential(nn.Linear(inputs, width), nn.ReLU(), nn.Linear(width, width), nn.ReLU(), nn.Linear(width, outputs))


def train(model: nn.Module, loss_of, x: np.ndarray, y: np.ndarray, steps: int = 8000) -> None:
    """Adam on random batches of 256. The model is made after torch.manual_seed, and the batches go on from there."""
    a, b = torch.tensor(x, dtype=torch.float32), torch.tensor(y, dtype=torch.float32)
    optimizer = torch.optim.Adam(model.parameters(), lr=1e-3)
    for _ in range(steps):
        pick = torch.randint(0, len(a), (256,))
        loss = loss_of(a[pick], b[pick])
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()


def in_chunks(draw, k: int):
    """A policy that asks for a chunk every k steps and runs it to its end."""
    kept, step = None, 0

    def policy(p: np.ndarray) -> np.ndarray:
        nonlocal kept, step
        if step % k == 0:
            kept = draw(torch.tensor(p, dtype=torch.float32)).numpy().reshape(len(p), k, 2)
        step += 1
        return kept[:, (step - 1) % k]
    return policy


def report(name: str, paths: np.ndarray, success: np.ndarray, hit: np.ndarray) -> None:
    """Success rate, share of the paths left of the pillar, changes of the sideways direction in the first 25 steps, hits."""
    side = np.sign(np.diff(paths[:, :25, 0], axis=1))
    print(f"{name:42s} success {success.mean():4.0%}  left {np.mean(paths[:, 30, 0] < 0):4.0%}  changes {(np.diff(side, axis=1) != 0).sum(1).mean():4.1f}  pillar {hit.mean():4.0%}", flush=True)


# ------------------------------------------------------------------ one answer: the mean and the median
def one_answer(kind: str) -> None:
    norm = {"mse": lambda e: (e ** 2).mean(), "l1": lambda e: e.abs().mean()}[kind]
    for k, left in ((1, 5), (8, 5)) if kind == "mse" else ((1, 5), (8, 5), (1, 6), (8, 6)):
        states, actions, numbers = demonstrations(left_of_ten=left)
        goals = chunks(actions / STRIDE, numbers, k).reshape(len(actions), -1)
        for seed in range(1 if kind == "mse" else 3):
            torch.manual_seed(seed)
            model = mlp(2, 2 * k)
            train(model, lambda x, y, m=model: norm(m(x) - y), states, goals)
            with torch.no_grad():
                first = model(torch.zeros(1, 2))[0, :2].numpy().round(2)
                report(f"{kind} chunk {k} demos {left}:{10 - left} seed {seed} first {first}", *rollout(in_chunks(model, k)))


# ------------------------------------------------------------------ a style number, as in ACT
class StylePolicy(nn.Module):
    """Encoder (state, chunk) -> mean and log variance of z; decoder (state, z) -> chunk."""

    def __init__(self, k: int, size: int, beta: float):
        super().__init__()
        self.size, self.beta = size, beta
        self.encoder = mlp(2 + 2 * k, 2 * size)
        self.decoder = mlp(2 + size, 2 * k)

    def loss(self, x: torch.Tensor, y: torch.Tensor) -> torch.Tensor:
        mean, log_var = self.encoder(torch.cat([x, y], 1)).chunk(2, dim=1)
        z = mean + (0.5 * log_var).exp() * torch.randn_like(mean)
        kl = (0.5 * (mean ** 2 + log_var.exp() - log_var - 1)).sum(1).mean()
        return (self.decoder(torch.cat([x, z], 1)) - y).abs().mean() + self.beta * kl

    def held_at(self, z: float):
        """The policy with its style number held at z."""
        return lambda x: self.decoder(torch.cat([x, torch.full((len(x), self.size), z)], 1))


def style(k: int = 8, size: int = 1) -> None:
    states, actions, numbers = demonstrations()
    goals = chunks(actions / STRIDE, numbers, k).reshape(len(actions), -1)
    x, y = torch.tensor(states, dtype=torch.float32), torch.tensor(goals, dtype=torch.float32)
    near = (states[:, 1] < 0.05) & (np.abs(states[:, 0]) < 0.02)       # at the start, where the state does not tell the side
    left, right = near & (actions[:, 0] < 0), near & (actions[:, 0] > 0)
    for beta in (0.01, 0.1, 1.0):
        for seed in range(5):
            torch.manual_seed(seed)
            model = StylePolicy(k, size, beta)
            train(model, model.loss, states, goals)
            with torch.no_grad():
                mean, log_var = model.encoder(torch.cat([x, y], 1)).chunk(2, dim=1)
                kl = (0.5 * (mean ** 2 + log_var.exp() - log_var - 1)).sum(1).numpy()
                z = mean.mean(1).numpy()
                paths, success, hit = rollout(in_chunks(model.held_at(0.0), k))
                first = model.held_at(0.0)(torch.zeros(1, 2))[0, :2].numpy().round(2)
                sides = [rollout(in_chunks(model.held_at(float(z[side].mean())), k)) for side in (left, right)]
                print(f"cvae beta {beta} seed {seed}: mean z left {z[left].mean():5.2f} right {z[right].mean():5.2f}  KL at the start {kl[near].mean():.2f}, in all the data {kl.mean():.2f}  "
                      f"first {first}  z = 0: success {success.mean():4.0%} left {np.mean(paths[:, 30, 0] < 0):4.0%} pillar {hit.mean():4.0%}  "
                      f"z of a side: {sides[0][1].mean():.0%} / {sides[1][1].mean():.0%} pillar {sides[0][2].mean():.0%} / {sides[1][2].mean():.0%}", flush=True)


# ------------------------------------------------------------------ the class's diffusion policy
class DiffusionPolicy(nn.Module):
    def __init__(self, outputs: int, noise_steps: int = 50):
        super().__init__()
        self.noise_steps, self.outputs = noise_steps, outputs
        self.beta = torch.linspace(1e-4, 0.2, noise_steps)
        self.alpha = 1 - self.beta
        self.alpha_bar = torch.cumprod(self.alpha, 0)
        self.net = mlp(2 + outputs + 1, outputs, width=256)

    def noise_in(self, x: torch.Tensor, noisy: torch.Tensor, t: torch.Tensor) -> torch.Tensor:
        return self.net(torch.cat([x, noisy, t[:, None] / self.noise_steps], 1))

    def loss(self, x: torch.Tensor, y: torch.Tensor) -> torch.Tensor:
        t = torch.randint(0, self.noise_steps, (len(x),))
        noise = torch.randn_like(y)
        a = self.alpha_bar[t][:, None]
        return ((self.noise_in(x, a.sqrt() * y + (1 - a).sqrt() * noise, t) - noise) ** 2).mean()

    @torch.no_grad()
    def draw(self, x: torch.Tensor, rng: torch.Generator) -> torch.Tensor:
        a = torch.randn(len(x), self.outputs, generator=rng)
        for i in reversed(range(self.noise_steps)):
            guess = self.noise_in(x, a, torch.full((len(x),), i))
            a = (a - self.beta[i] / (1 - self.alpha_bar[i]).sqrt() * guess) / self.alpha[i].sqrt()
            if i > 0:
                a = a + self.beta[i].sqrt() * torch.randn(a.shape, generator=rng)
        return a

    @torch.no_grad()
    def draw_ddim(self, x: torch.Tensor, rng: torch.Generator, count: int) -> torch.Tensor:
        """The same network, only `count` of the steps: from step to step with the estimate of the clean action."""
        a = torch.randn(len(x), self.outputs, generator=rng)
        visited = np.linspace(self.noise_steps - 1, 0, count + 1).round().astype(int)[:-1] if count < self.noise_steps else np.arange(self.noise_steps - 1, -1, -1)
        for i, after in zip(visited, [*visited[1:], None], strict=True):
            guess = self.noise_in(x, a, torch.full((len(x),), int(i)))
            clean = (a - (1 - self.alpha_bar[i]).sqrt() * guess) / self.alpha_bar[i].sqrt()
            a = clean if after is None else self.alpha_bar[after].sqrt() * clean + (1 - self.alpha_bar[after]).sqrt() * guess
        return a


def diffusion(k: int, seed: int = 0) -> DiffusionPolicy:
    states, actions, numbers = demonstrations()
    goals = chunks(actions / STRIDE, numbers, k).reshape(len(actions), -1)
    torch.manual_seed(seed)
    model = DiffusionPolicy(2 * k)
    train(model, model.loss, states, goals)
    return model


def side_of_the_noise(model: DiffusionPolicy, count: int = 2000) -> str:
    """At the start of the fork: how often the action goes to the side on which its own start noise lies."""
    x, shares = torch.zeros(count, 2), []
    for draw in (lambda rng: model.draw_ddim(x, rng, model.noise_steps), lambda rng: model.draw(x, rng)):
        noise = torch.randn(count, model.outputs, generator=torch.Generator().manual_seed(0))      # what draw() takes first
        action = draw(torch.Generator().manual_seed(0))
        shares.append(f"{((noise[:, 0] < 0) == (action[:, 0] < 0)).float().mean():.0%}")
    return f"the action goes to the side of its start noise: DDIM 50 {shares[0]}, DDPM 50 {shares[1]}"


def steps() -> None:
    for k in (1, 8):
        for seed in range(3):
            model = diffusion(k, seed)
            if k == 1:
                print(f"diffusion chunk {k} seed {seed}: {side_of_the_noise(model)}", flush=True)
            rng = torch.Generator().manual_seed(0)
            began = time.perf_counter()
            result = rollout(in_chunks(lambda p, m=model, g=rng: m.draw(p, g), k))
            report(f"diffusion chunk {k} seed {seed} DDPM 50 ({time.perf_counter() - began:.2f} s)", *result)
            for count in (50, 10, 5, 2, 1):
                rng = torch.Generator().manual_seed(0)
                began = time.perf_counter()
                result = rollout(in_chunks(lambda p, m=model, g=rng, c=count: m.draw_ddim(p, g, c), k))
                report(f"diffusion chunk {k} seed {seed} DDIM {count} ({time.perf_counter() - began:.2f} s)", *result)


def ensemble(k: int = 8, m: float = 0.01) -> None:
    """A new chunk at every step; the action is the weighted mean of all chunks that cover the step, the oldest first."""
    for seed in range(3):
        model = diffusion(k, seed)
        for limit in (k, 1):
            rng, kept = torch.Generator().manual_seed(0), []

            def policy(p: np.ndarray, model=model, rng=rng, kept=kept, limit=limit) -> np.ndarray:
                kept.append(model.draw(torch.tensor(p, dtype=torch.float32), rng).numpy().reshape(len(p), k, 2))
                del kept[:-limit]
                votes = [chunk[:, len(kept) - 1 - i] for i, chunk in enumerate(kept)]
                weights = np.exp(-m * np.arange(len(votes)))
                return sum(w * v for w, v in zip(weights, votes, strict=True)) / weights.sum()
            report(f"diffusion chunk {k} seed {seed} " + ("temporal ensembling" if limit == k else "first action of a new chunk each step"), *rollout(policy))


PARTS = {"mse": lambda: one_answer("mse"), "l1": lambda: one_answer("l1"), "cvae": style, "steps": steps, "ensemble": ensemble}

if __name__ == "__main__":
    for name in sys.argv[1:] or PARTS:
        print(f"[{name}]", flush=True)
        PARTS[name]()
    print("OK")
