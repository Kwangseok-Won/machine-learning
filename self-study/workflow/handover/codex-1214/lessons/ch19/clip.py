"""Every number of the roadmap's lesson clip (commit 5dc3c08) computed again, and every formula by a second way.

    /home/user/scratch/rl/env/.venv/bin/python clip.py [<lesson folder>]      last line OK: <count>, or the values that differ (about 20 s, needs torch)

"BAD" would mean that the lesson's number is wrong. A line whose name starts with "MORE" is a value of our own that the lesson lacks.
What was taken from papers is not computed here: claims-clip.md names the place. What needs the released weights is in run_models.py.
"""
import math
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import torch
import torch.nn.functional as F

LESSON = Path(sys.argv[1] if len(sys.argv) > 1 else "/home/user/scratch/roadmap/lessons/clip")
SVG = "{http://www.w3.org/2000/svg}"
torch.set_default_dtype(torch.float64)
torch.manual_seed(0)
failed, count = [], 0


def expect(what, value, want, tolerance=None):
    """The tolerance is half of the last printed digit unless another one is given."""
    global count
    count += 1
    value, text = float(value.detach() if torch.is_tensor(value) else value), str(want)
    want = float(want)
    if tolerance is None:
        digits = len(text.split(".")[1]) if "." in text and "e" not in text else 0
        tolerance = 0.5 * 10 ** -digits * 1.001 if digits else 1e-9
    good = abs(value - want) <= tolerance
    print(f"{'ok ' if good else 'BAD'} {what}: {value:.6g} (written {text})")
    if not good:
        failed.append(what)


def section(name):
    print(f"\n[{name}]")


def softmax(row):
    top = max(row)
    e = [math.exp(v - top) for v in row]
    return [v / sum(e) for v in e]


# ---------------------------------------------------------------- sizes
section("수집과 크기")
expect("MORE pairs per query on average: 400 million / 500,000", 4e8 / 5e5, 800)
expect("MORE the limit of 20,000 is above the average by", 20000 / 800, 25)
expect("contrastive needs 1/3 of 1/4 of the images of the language model", (1 / 3) * (1 / 4), "0.083")
expect("ViT-B/32 patches per side", 224 / 32, 7)
expect("ViT-B/32 tokens", 7 * 7 + 1, 50)
expect("ViT-L/14 patches per side", 224 / 14, 16)
expect("ViT-L/14 tokens", 16 * 16 + 1, 257)


def block(width):  # one transformer layer: attention (4 matrices with bias), mlp (x4), two layer norms
    return 4 * (width * width + width) + (width * 4 * width + 4 * width) + (4 * width * width + width) + 2 * 2 * width


vision = 3 * 32 * 32 * 768 + 768 + 50 * 768 + 2 * 768 + 12 * block(768) + 2 * 768 + 768 * 512
text = 49408 * 512 + 77 * 512 + 12 * block(512) + 2 * 512 + 512 * 512
expect("parameters of ViT-B/32 counted from its shapes", vision + text + 1, 151277313)
expect("token list 'a photo of a cat.' with start and end", 6 + 2, 8)
v, w = torch.tensor([3.0, 4.0]), torch.tensor([4.0, 3.0])
expect("length of [3, 4]", v.norm(), 5)
expect("cosine of [3, 4] and [4, 3]", 0.6 * 0.8 + 0.8 * 0.6, "0.96")
expect("the same by torch", F.cosine_similarity(v, w, dim=0), "0.96")

# ---------------------------------------------------------------- InfoNCE
section("3x3 표의 InfoNCE")
S = [[0.8, 0.5, 0.1], [0.6, 0.7, 0.2], [0.0, 0.1, 0.9]]
tau = 0.1
rows = [[v / tau for v in r] for r in S]
cols = [list(c) for c in zip(*rows)]
for power, want in ((1, "0.3679"), (5, "0.0067"), (9, "0.0001"), (8, "0.0003"), (7, "0.0009"), (6, "0.0025"), (3, "0.0498"), (2, "0.1353")):
    expect(f"e^-{power}", math.exp(-power), want)
# Five printed values of the lesson come from terms that were rounded first. Exact: row I3 sum 1.0005 (lesson 1.0004) and probability
# 0.9995 (0.9996), column T1 sum 1.1357 (1.1356) and probability 0.8805 (0.8806), mean over the rows 0.123 (0.122).
LESSON_ROUNDED = {"1.0004": 1.000459, "0.9996": 0.999541, "1.1356": 1.135671, "0.8806": 0.880537, "0.122": 0.122697}
for text_, exact in LESSON_ROUNDED.items():
    print(f"FIX lesson {text_}, exact {exact:.6f}")
    assert abs(float(text_) - exact) > 0.5 * 10 ** -len(text_.split(".")[1])
for name, table, sums, probabilities, losses in (
        ("row I", rows, ("1.0507", "1.3746", "1.0005"), ("0.9517", "0.7275", "0.9995"), ("0.049", "0.318", "0.000")),
        ("column T", cols, ("1.1357", "1.1378", "1.0012"), ("0.8805", "0.8789", "0.9988"), ("0.127", "0.129", "0.001"))):
    for i, r in enumerate(table):
        expect(f"{name}{i + 1}: sum of e^s", sum(math.exp(v - max(r)) for v in r), sums[i])
        expect(f"{name}{i + 1}: probability of the right one", softmax(r)[i], probabilities[i])
        expect(f"{name}{i + 1}: loss", -math.log(softmax(r)[i]), losses[i])
row_loss = sum(-math.log(softmax(r)[i]) for i, r in enumerate(rows)) / 3
col_loss = sum(-math.log(softmax(r)[i]) for i, r in enumerate(cols)) / 3
expect("mean over the rows", row_loss, "0.123")
expect("mean over the columns", col_loss, "0.086")
expect("the loss of the table", (row_loss + col_loss) / 2, "0.104")
for i, want in enumerate(("0.2676", "0.7275", "0.0049")):
    expect(f"row I2, probability {i + 1}", softmax(rows[1])[i], want)
s = torch.tensor(S, requires_grad=True)
y = torch.arange(3)
logits = s / tau
logits.retain_grad()
row_ce = F.cross_entropy(logits, y)
expect("rows by torch's cross_entropy", row_ce, "0.123")
expect("columns by torch's cross_entropy", F.cross_entropy(logits.T, y), "0.086")
late = torch.tensor([[0.9, 0.2, 0.0], [0.3, 0.9, 0.1], [0.0, 0.1, 0.9]]) / tau
expect("later table, rows", F.cross_entropy(late, y), "0.0014")
expect("later table, columns", F.cross_entropy(late.T, y), "0.0014")

section("기울기")
row_ce.backward()
for j, want in enumerate(("0.2676", "-0.2725", "0.0049")):
    expect(f"row I2, slope of its loss for logit {j + 1} (autograd)", 3 * logits.grad[1, j], want)
h = 1e-6
for j, want in enumerate(("0.2676", "-0.2725", "0.0049")):
    up, down = list(rows[1]), list(rows[1])
    up[j] += h
    down[j] -= h
    expect(f"the same by a finite difference {j + 1}", (-math.log(softmax(up)[1]) + math.log(softmax(down)[1])) / (2 * h), want)
expect("the near wrong caption is pushed e^4 times as hard as the far one", softmax(rows[1])[0] / softmax(rows[1])[2], "54.6")
expect("MORE the slope for the cosine is 1/tau times the slope for the logit", s.grad[1, 0] / logits.grad[1, 0], 10, 1e-9)
s2 = torch.tensor(S, requires_grad=True)
((F.cross_entropy(s2 / tau, y) + F.cross_entropy(s2.T / tau, y)) / 2).backward()
g = 6 * tau * s2.grad  # row slope + column slope of one cell
expect("MORE cell I2-T1, row slope + column slope", g[1, 0], "0.387")
expect("MORE cell I2-T2, row slope + column slope", g[1, 1], "-0.394")

section("batch")
B = 32768
expect("negatives for one photo", B - 1, 32767)
expect("cells of the matrix", B * B, 1073741824)
expect("first loss, log B", math.log(B), "10.4")
expect("the same by torch for 4 equal scores", F.cross_entropy(torch.zeros(4, 4), torch.arange(4)), "1.386")

# ---------------------------------------------------------------- temperature
section("temperature")
for t, wants, loss in ((1, ("0.447", "0.331", "0.222"), "0.805"), (0.1, ("0.952", "0.047", "0.001"), "0.049")):
    p = softmax([v / t for v in S[0]])
    for i in range(3):
        expect(f"tau {t}: probability {i + 1}", p[i], wants[i])
    expect(f"tau {t}: loss", -math.log(p[0]), loss)


def floor(n, negative, t=1.0):
    """Loss of a row whose right score is 1 and whose n - 1 other scores are all `negative`."""
    return math.log1p((n - 1) * math.exp((negative - 1) / t))


expect("tau 1, one row at 1 and -1, B = 3: probability", math.exp(-floor(3, -1)), "0.787")
expect("tau 1, one row at 1 and -1, B = 32768: probability", math.exp(-floor(B, -1)), "0.000225")
expect("tau 1, one row at 1 and -1, B = 32768: loss", floor(B, -1), "8.4")
expect("the lesson: at best the loss falls by about 2 from 10.4", math.log(B) - floor(B, -1), "2.00", 0.05)
expect("tau 0.01, the same row: loss", floor(B, -1, 0.01), "0.0", 1e-9)
# All rows at once. The other scores cannot all be -1: with u_i the photos and v_i the captions (length 1), the mean of
# (other scores) minus the mean of (right scores) is never below -B/(B-1), reached when u_i = v_i form a simplex.
expect("MORE all rows, B = 3: the other cosines are at best", -1 / 2, "-0.5")
expect("MORE all rows, B = 3: loss at best", floor(3, -0.5), "0.369")
expect("MORE all rows, B = 3: probability at best", math.exp(-floor(3, -0.5)), "0.691")
expect("MORE a row whose right score is second (0.6 against 0.7): loss at tau 0.001", math.log1p(math.exp((0.7 - 0.6) / 0.001)), "100.0", 0.01)
for n, dim in ((3, 2), (3, 8), (6, 16)):
    best = 9.0
    for seed in range(4):
        torch.manual_seed(seed)
        a, b = (torch.randn(n, dim, requires_grad=True) for _ in range(2))
        opt = torch.optim.LBFGS([a, b], lr=0.5, max_iter=400, line_search_fn="strong_wolfe")

        def closure():
            opt.zero_grad()
            m = F.normalize(a, dim=1) @ F.normalize(b, dim=1).T
            loss = (F.cross_entropy(m, torch.arange(n)) + F.cross_entropy(m.T, torch.arange(n))) / 2
            loss.backward()
            return loss
        opt.step(closure)
        best = min(best, closure().item())
    expect(f"MORE the same found by optimising {n} pairs of free vectors in {dim} dimensions", best, round(floor(n, -1 / (n - 1)), 4), 1e-3)
    expect(f"MORE {n} pairs, the loss of the lesson's bound is lower and never reached", float(best > floor(n, -1) + 0.01), 1)
expect("MORE all rows, B = 32768: loss at best (tau 1)", floor(B, -1 / (B - 1)), "9.4")
expect("MORE so the loss can fall by this much from log B", math.log(B) - floor(B, -1 / (B - 1)), "1.00")
expect("MORE all rows, B = 32768, tau 0.01: loss at best", floor(B, -1 / (B - 1), 0.01), "0.0", 1e-9)
x = F.normalize(torch.randn(4096, 512), dim=1)
z = F.normalize(torch.randn(4096, 512), dim=1)
expect("MORE cosines of random directions in 512 dimensions: spread", (x @ z.T).std(), "0.044")
expect("MORE one cosine 0.01 more is one logit more at tau 0.01", 0.01 / 0.01, 1)
expect("logit scale at the start, 1/0.07", 1 / 0.07, "14.3")
expect("e^4.6052", math.exp(4.6052), "100.0", 0.01)
expect("logit scale 50: tau", 1 / 50, "0.02")
expect("logit scale 50: difference of the logits", 0.5 * 50 - 0.3 * 50, 10)

# ---------------------------------------------------------------- zero-shot
section("zero-shot")
c = [0.30, 0.27, 0.18, 0.22]
for scale, wants in ((100, ("0.952", "0.047", "0.000", "0.000")), (1, ("0.265", "0.257", "0.235", "0.244"))):
    for i, p in enumerate(softmax([scale * v for v in c])):
        expect(f"scale {scale}: probability {i + 1}", p, wants[i])
expect("e^-12", math.exp(-12), "0.000006")
expect("e^-8", math.exp(-8), "0.0003")
expect("two prompts 0.25 and 0.23", softmax([25, 23])[0], "0.881")
expect("MORE the same when both fit badly, 0.10 and 0.08", softmax([10, 8])[0], "0.881")
m = torch.tensor([[0.8, 0.6], [0.6, 0.8]]).mean(0)
expect("template mean", m[0], "0.7", 1e-9)
expect("its length", m.norm(), "0.99")
expect("normalised again", F.normalize(m, dim=0)[0], "0.707")
expect("prompt 1.3 and ensemble 3.5 together (paper: almost 5%)", 1.3 + 3.5, "4.8")

# ---------------------------------------------------------------- word order
section("ARO, 부록 Table 2의 CLIP과 NegCLIP")
SPATIAL = """above .48 .60 269|at .59 .93 75|behind .56 .29 574|below .56 .46 209|beneath .80 .70 10|in .63 .89 708|in front of .54 .75 588
inside .50 .91 58|on .52 .86 1684|on top of .43 .75 201|to the left of .49 .50 7741|to the right of .49 .50 7741|under .64 .43 132"""
table = [(r.rsplit(" ", 3)[0], *map(float, r.rsplit(" ", 3)[1:])) for r in re.split(r"[|\n]", SPATIAL)]
expect("spatial relations, mean over the 13 kinds, CLIP", sum(r[1] for r in table) / 13, "0.56")
expect("spatial relations, mean over the 13 kinds, NegCLIP", sum(r[2] for r in table) / 13, "0.66")
total = sum(r[3] for r in table)
expect("MORE left and right hold this share of the spatial questions", 2 * 7741 / total, "0.77")
expect("MORE CLIP, every question counted once", sum(r[1] * r[3] for r in table) / total, "0.50")
expect("MORE NegCLIP, every question counted once", sum(r[2] * r[3] for r in table) / total, "0.55")

# ---------------------------------------------------------------- SigLIP
section("SigLIP")
sg = lambda v: 1 / (1 + math.exp(-v))
for v, want in ((0, "0.5"), (3, "0.953"), (-3, "0.047"), (-1, "0.269"), (4, "0.982"), (-10, "0.00005")):
    expect(f"sigmoid({v})", sg(v), want)
wants = (("0.049", "0.693", "0.018"), ("1.313", "0.127", "0.049"), ("0.007", "0.018", "0.018"))
total_loss = 0.0
for i in range(3):
    for j in range(3):
        value = -math.log(sg((1 if i == j else -1) * (10 * S[i][j] - 5)))
        total_loss += value
        expect(f"cell I{i + 1}-T{j + 1}", value, wants[i][j])
expect("sum of the nine cells", total_loss, "2.292")
expect("divided by 3", total_loss / 3, "0.764")
z3 = 2 * torch.eye(3) - 1
expect("the same by torch's logsigmoid", -F.logsigmoid(z3 * (10 * torch.tensor(S) - 5)).sum() / 3, "0.764")
expect("the same by torch's binary cross-entropy", F.binary_cross_entropy_with_logits(10 * torch.tensor(S) - 5, torch.eye(3), reduction="sum") / 3, "0.764")
expect("share of the right cells, 1/32768", 1 / B, "0.00003")
expect("share of the loss from the other cells at b = 0, percent", 100 * (B * B - B) / (B * B), "99.997")
expect("-log 0.5", -math.log(0.5), "0.693")
zero, ten = B * math.log(2), 10 + math.log1p(math.exp(-10)) + (B - 1) * math.log1p(math.exp(-10))
expect("MORE loss per photo at the start with b = 0", zero, "22713", 0.5)
expect("MORE loss per photo at the start with b = -10", ten, "11.5")
expect("MORE of it from the other cells", (B - 1) * math.log1p(math.exp(-10)), "1.49")
expect("exercise: right cell, cosine 0.9", -math.log(sg(4)), "0.018")
expect("exercise: other cell, cosine 0.5", -math.log(sg(0)), "0.693")
# the chunked loss: 3 devices with 4 pairs each, captions passed round the ring
n, D = 12, 3
a, b = F.normalize(torch.randn(n, 16), dim=1), F.normalize(torch.randn(n, 16), dim=1)
full = -F.logsigmoid((2 * torch.eye(n) - 1) * (10 * a @ b.T - 10)).sum() / n
ring = 0.0
for step in range(D):
    for d in range(D):
        e = (d + step) % D
        zz = (2 * torch.eye(4) - 1) if step == 0 else -torch.ones(4, 4)
        ring += -F.logsigmoid(zz * (10 * a[4 * d:4 * d + 4] @ b[4 * e:4 * e + 4].T - 10)).sum() / n
expect("captions passed round 3 devices give the full loss", ring, float(full), 1e-12)

# ---------------------------------------------------------------- figures
section("그림")


def labels(name):
    return ["".join(t.itertext()).strip().replace("−", "-") for t in ET.parse(LESSON / "figures" / f"{name}.svg").iter(SVG + "text")]


def bars(name):
    return [float(r.get("height")) for r in ET.parse(LESSON / "figures" / f"{name}.svg").iter(SVG + "rect") if r.get("width") == "48"]


heights = bars("temperature")
for h_, p in zip(heights, softmax(S[0]) + softmax(rows[0])):
    expect("temperature.svg: bar height / 150", h_ / 150, round(p, 3), 0.007)
numbers = [t for t in labels("siglip") if "loss" in t]
for got, want in zip([re.search(r"loss ([\d.]+)", t).group(1) for t in numbers], [v for r in wants for v in r]):
    expect("siglip.svg: loss in a cell", float(got), want)
grid = [float(t) for t in labels("contrastive-matrix") if re.fullmatch(r"\d\.\d", t)]
for got, want in zip(grid, [v for r in S for v in r]):
    expect("contrastive-matrix.svg: cell", got, want, 1e-9)
arrows = []
for e in ET.parse(LESSON / "figures" / "embedding-space.svg").iter(SVG + "line"):
    if e.get("marker-end"):
        x1, y1, x2, y2 = (float(e.get(k)) for k in ("x1", "y1", "x2", "y2"))
        arrows.append(math.degrees(math.atan2(y1 - y2, x2 - x1)) % 360)
i1, i2, i3, t1, t2, t3 = arrows[6:]
expect("MORE embedding-space.svg after training: angle cat photo - cat caption", abs(i1 - t1), 22, 0.1)
expect("MORE embedding-space.svg after training: angle cat photo - DOG caption (smaller: the figure would choose wrong)", abs(i1 - t2), 20, 0.1)
expect("MORE embedding-space.svg after training: angle dog photo - dog caption", abs(i2 - t2), 22, 0.1)
expect("MORE embedding-space.svg after training: angle car photo - car caption", abs(i3 - t3), 22, 0.1)

print()
print(f"OK: {count}" if not failed else f"differs ({len(failed)} of {count}): " + "; ".join(failed))
sys.exit(1 if failed else 0)
