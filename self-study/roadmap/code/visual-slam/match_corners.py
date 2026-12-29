"""Pair the corners of two photos by their 256-bit descriptors."""
import numpy as np

rng = np.random.default_rng(1)
BITS = 256
CHANGED = 0.06  # share of bits that come out differently in each photo
MAX_BITS = 50   # pairs further apart than this are never accepted
RATIO = 0.6


def seen_again(descriptors):
    """The same corners in another photo: some bits come out differently."""
    return descriptors ^ (rng.random(descriptors.shape) < CHANGED)


def hamming(a, b):
    """Number of differing bits between every row of a and every row of b."""
    return (a[:, None, :] != b[None, :, :]).sum(axis=2)


# 150 corners that look different, 50 corners of floor tiles that look the same.
single = rng.random((150, BITS)) < 0.5
tile = rng.random(BITS) < 0.5
tiles = np.array([tile ^ (rng.random(BITS) < 0.03) for _ in range(50)])
corners = np.vstack([single, tiles])
photo1, photo2 = seen_again(corners), seen_again(corners)

distance = hamming(photo1, photo2)
order = np.argsort(distance, axis=1)
rows = np.arange(len(corners))
first, second = distance[rows, order[:, 0]], distance[rows, order[:, 1]]
right = order[:, 0] == rows  # corner i of photo 1 is corner i of photo 2

for name, i in [("desk corner", 0), ("tile corner", 160)]:
    a, b = first[i], second[i]
    print(f"{name}: nearest {a} bits, second {b} bits, limit {RATIO * b:.1f}")

near = first <= MAX_BITS
print("rule                 kept  right  wrong")
clear = near & (first < RATIO * second)
for name, keep in [("nearest only", near), ("nearest + ratio test", clear)]:
    good, bad = (keep & right).sum(), (keep & ~right).sum()
    print(f"{name:20s} {keep.sum():4d} {good:6d} {bad:6d}")
