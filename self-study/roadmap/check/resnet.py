"""Every number of the lesson resnet computed again (standard library only).

    python check/resnet.py      prints what was computed; last line OK, or the values that differ

The same shapes and parameters came out of a ResNet built with PyTorch 2.16.0 after torchvision's resnet.py on 2026-12-28.
Error rates, settings and numbers of the textbook are not computed here: check/resnet.md names the place of each.
"""
import math
import statistics
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
SVG = "{http://www.w3.org/2000/svg}"
failed: list[str] = []


def expect(what: str, value, want, tolerance: float = 1e-9) -> None:
    good = abs(value - want) <= tolerance if isinstance(want, (int, float)) else value == want
    print(f"{'ok ' if good else 'BAD'} {what}: {value} (written {want})")
    if not good:
        failed.append(what)


def section(name: str) -> None:
    print(f"\n[{name}]")


section("지름길")
expect("F + x", 0.3 + 2, 2.3)
expect("to w = 1", 1 - 0.05, 0.95)
expect("plain got worse", 28.54 - 27.94, 0.60)
expect("ResNet got better", 27.88 - 25.03, 2.85)
for name, f, want in (("plain", lambda x: 0.1 * x, 0.1), ("residual", lambda x: 0.1 * x + x, 1.1)):
    expect(f"{name}, by a difference", (f(2.01) - f(2)) / 0.01, want)
expect("values at 2.01", (round(0.1 * 2.01, 9), round(1.1 * 2.01, 9)), (0.201, 2.211))


def slope(w: float, shortcut: int, blocks: int = 20) -> float:
    """The slope of a chain of blocks, by a difference; the formula is (shortcut + w) ** blocks."""
    def run(x: float) -> float:
        for _ in range(blocks):
            x = w * x + shortcut * x
        return x
    return (run(2.01) - run(2)) / 0.01


for w, plain, residual in ((0.1, 1e-20, 6.73), (-0.1, 1e-20, 0.12), (0, 0, 1)):
    expect(f"20 plain blocks, {w}", slope(w, 0), plain, 1e-25)
    expect(f"20 residual blocks, {w}", slope(w, 1), residual, 5e-3)
expect("question", (slope(0.5, 0, 3), round(slope(0.5, 1, 3), 6)), (slope(0.5, 0, 3), 3.375))
expect("question, plain", slope(0.5, 0, 3), 0.125)

section("배치 정규화")


def normalize(values) -> list[float]:
    mean, spread = statistics.fmean(values), statistics.pstdev(values)
    return [(v - mean) / spread for v in values]


for values in ((1, 2, 3, 6), (10, 20, 30, 60)):
    for got, want in zip(normalize(values), (-1.069, -0.535, 0, 1.604)):
        expect(f"{values}", got, want, 5e-4)
expect("variance", statistics.pvariance((1, 2, 3, 6)), 3.5)
expect("deviation", statistics.pstdev((1, 2, 3, 6)), 1.871, 5e-4)
for got, want in zip(normalize((1, 2, 3, 6)), (-1.14, -0.07, 1, 4.21)):
    expect("gamma 2, beta 1", 2 * got + 1, want, 5e-3)
expect("values of a channel", 32 * 56 * 56, 100352)
expect("running mean", 0.9 * 2 + 0.1 * 12, 3)
for got, want in zip(normalize((0, 4, 4, 8)), (-1.41, 0, 0, 1.41)):
    expect("question", got, want, 5e-3)
expect("batch of two", (normalize((1, 3)), normalize((100, 102))), ([-1, 1], [-1, 1]))
expect("frozen", 3 * (6 - 2) / math.sqrt(4) + 1, 7)
expect("frozen, question", 2 * (7 - 1) / math.sqrt(9) + 0, 4)
expect("a bias goes away", normalize((6, 7, 8, 11)), normalize((1, 2, 3, 6)))

section("구조")


def conv(a: int, b: int, k: int) -> int:
    return a * b * k * k


def stages(widths, blocks, expansion: int):
    """Parameters of the four groups; every convolution is followed by a BatchNorm with two numbers a channel."""
    channels, out = 64, []
    for i, (w, n) in enumerate(zip(widths, blocks)):
        total = 0
        for j in range(n):
            wide = w * expansion
            if expansion == 1:
                total += conv(channels, w, 3) + conv(w, w, 3) + 2 * 2 * w
            else:
                total += conv(channels, w, 1) + conv(w, w, 3) + conv(w, wide, 1) + 2 * (2 * w + wide)
            if channels != wide or (j == 0 and i):
                total += conv(channels, wide, 1) + 2 * wide
            channels = wide
        out.append(total)
    return out, channels


first = conv(3, 64, 7) + 2 * 64
groups, last = stages((64, 128, 256, 512), (2, 2, 2, 2), 1)
expect("first part", first, 9536)
expect("layer1 to layer4", groups, [147968, 525568, 2099712, 8393728])
expect("last layer", last * 1000 + 1000, 513000)
expect("ResNet-18", first + sum(groups) + last * 1000 + 1000, 11689512)
groups, wide = stages((64, 128, 256, 512), (3, 4, 6, 3), 4)
expect("ResNet-50", (first + sum(groups) + wide * 1000 + 1000, wide), (25557032, 2048))
expect("blocks of ResNet-50", 3 + 4 + 6 + 3, 16)
size, sizes = 224, []
for k, p, s in ((7, 3, 2), (3, 1, 2), (3, 1, 1), (3, 1, 2), (3, 1, 2), (3, 1, 2)):
    size = (size + 2 * p - k) // s + 1
    sizes.append(size)
expect("sizes", sizes, [112, 56, 56, 28, 14, 7])
expect("counted layers", 1 + 8 * 2 + 1, 18)
expect("halved five times", 2 ** 5, 32)
expect("two 3 x 3 of 64", 2 * conv(64, 64, 3), 73728)
expect("bottleneck", conv(256, 64, 1) + conv(64, 64, 3) + conv(64, 256, 1), 69632)
expect("two 3 x 3 of 256", 2 * conv(256, 256, 3), 1179648)

section("가져다 쓰기")
expect("new head", 512 * 10 + 10, 5130)
expect("all of it", 11689512 - 513000 + 5130, 11181642)
expect("cells of 480 x 640 and 96 x 96", (480 // 32 * (640 // 32), 96 // 32), (300, 3))

section("그림의 글자")
for name, words in {"identity-distance": ("0.95", "0.05"), "imagenet-error": ("27.94%", "28.54%", "27.88%", "25.03%", "+0.60%p", "−2.85%p"), "residual-nudge": ("y = 2.2", "= 1.1"),
                    "batchnorm-steps": ("−1.069", "1.604", "4.21"), "norm-compare": ("GroupNorm", "= 7"), "basic-block": ("(64, 56, 56)", "(128, 28, 28)"),
                    "resnet18": ("(512, 7, 7)", "(256, 14, 14)"), "robot-encoder": ("512 × 15 × 20", "512 × 3 × 3")}.items():
    text = "\n".join("".join(e.itertext()) for e in ET.parse(KIT / "figures" / "resnet" / f"{name}.svg").getroot().iter(SVG + "text"))
    expect(name, all(word in text for word in words), True)

print("\n" + ("OK" if not failed else "differs: " + "; ".join(failed)))
sys.exit(1 if failed else 0)
