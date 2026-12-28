"""Every number of the lesson clip computed again, and every formula by a second way (standard library only).

    python check/clip.py           prints what was computed; last line OK, or the values that differ

Numbers from papers are not computed here: check/clip.md names the place of each. Numbers measured on ten photos are
compared with check/clip_runs.txt, which holds what the released weights printed.
"""
import json
import math
import random
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
FIGURES = KIT / "figures" / "clip"
LESSON = (KIT / "lessons" / "clip.md").read_text(encoding="utf-8")
RUNS = (KIT / "check" / "clip_runs.txt").read_text(encoding="utf-8")
SVG = "{http://www.w3.org/2000/svg}"
failed: list[str] = []
random.seed(0)


def expect(what: str, value: float, want: str, tolerance: float | None = None) -> None:
    """`want` as the lesson writes it. The tolerance is half of its last digit unless another one is given."""
    digits = len(want.partition(".")[2])
    tolerance = (0.5001 * 10 ** -digits if digits else 1e-9) if tolerance is None else tolerance
    good = abs(value - float(want)) <= tolerance
    print(f"{'ok ' if good else 'BAD'} {what}: {value:.6g} (written {want})")
    if not good:
        failed.append(what)


def holds(what: str, condition: bool) -> None:
    print(f"{'ok ' if condition else 'BAD'} {what}")
    if not condition:
        failed.append(what)


def section(name: str) -> None:
    print(f"\n[{name}]")


def root(name: str) -> ET.Element:
    return ET.parse(FIGURES / f"{name}.svg").getroot()


def labels(name: str) -> list[str]:
    return ["".join(e.itertext()).strip().replace("\u2212", "-") for e in root(name).iter(SVG + "text")]


def softmax(row: list[float]) -> list[float]:
    e = [math.exp(v - max(row)) for v in row]
    return [v / sum(e) for v in e]


def loss(row: list[float], right: int) -> float:
    return -math.log(softmax(row)[right])


def columns(table: list[list[float]]) -> list[list[float]]:
    return [list(c) for c in zip(*table, strict=True)]


def both(table: list[list[float]]) -> tuple[float, float]:
    n = len(table)
    return sum(loss(r, i) for i, r in enumerate(table)) / n, sum(loss(c, i) for i, c in enumerate(columns(table))) / n


# ------------------------------------------------------------------ pairs and sizes
section("짝과 크기")
expect("pairs per query on average", 4e8 / 5e5, "800")
expect("patches along one side, B/32", 224 / 32, "7")
expect("tokens, B/32", 7 * 7 + 1, "50")
expect("patches along one side, L/14", 224 / 14, "16")
expect("tokens, L/14", 16 * 16 + 1, "257")


def block(width: int) -> int:
    """One transformer layer: four matrices of the attention, two of the MLP (four times as wide), two layer norms."""
    return 4 * (width * width + width) + 4 * width * width + 4 * width + 4 * width * width + width + 4 * width


vision = 3 * 32 * 32 * 768 + 768 + 50 * 768 + 2 * 768 + 12 * block(768) + 2 * 768 + 768 * 512
text = 49408 * 512 + 77 * 512 + 12 * block(512) + 2 * 512 + 512 * 512
expect("parameters counted from the shapes", vision + text + 1, "151277313")
holds("the weights have as many", "CLIP ViT-B/32 parameters 151277313" in RUNS)
expect("length of [3, 4]", math.hypot(3, 4), "5")
expect("score of [3, 4] and [4, 3]", 0.6 * 0.8 + 0.8 * 0.6, "0.96")
expect("second way: the angle between them", math.cos(math.atan2(4, 3) - math.atan2(3, 4)), "0.96")

# ------------------------------------------------------------------ the table
section("3x3 표")
S = [[0.8, 0.5, 0.1], [0.6, 0.7, 0.2], [0.0, 0.1, 0.9]]
LOGITS = [[v / 0.1 for v in r] for r in S]
for power, want in ((1, "0.3679"), (5, "0.0067"), (2, "0.1353")):
    expect(f"e^-{power}", math.exp(-power), want)
for name, table, sums, ps, losses in (
        ("I", LOGITS, ("1.0507", "1.3746", "1.0005"), ("0.9517", "0.7275", "0.9995"), ("0.049", "0.318", "0.000")),
        ("T", columns(LOGITS), ("1.1357", "1.1378", "1.0012"), ("0.8805", "0.8789", "0.9988"), ("0.127", "0.129", "0.001"))):
    for i, r in enumerate(table):
        expect(f"{name}{i + 1}: sum", sum(math.exp(v - max(r)) for v in r), sums[i])
        expect(f"{name}{i + 1}: probability", softmax(r)[i], ps[i])
        expect(f"{name}{i + 1}: loss", loss(r, i), losses[i])
        holds(f"{name}{i + 1}: its row in the lesson", f"| {sums[i]} | {ps[i]} | {losses[i]} |" in LESSON)
for value, want in zip([loss(r, i) for i, r in enumerate(LOGITS)], ("0.0495", "0.3182", "0.0005"), strict=True):
    expect("a loss with four digits", value, want)
rows, cols = both(LOGITS)
expect("mean over the rows", rows, "0.123")
expect("mean over the columns", cols, "0.086")
expect("loss of the table", (rows + cols) / 2, "0.104")
expect("second way: from the formula, not shifted", sum(-math.log(math.exp(r[i]) / sum(map(math.exp, r))) for i, r in enumerate(LOGITS)) / 3, "0.123")
later = [[v / 0.1 for v in r] for r in ([0.9, 0.2, 0.0], [0.3, 0.9, 0.1], [0.0, 0.1, 0.9])]
expect("loss of the later table", sum(both(later)) / 2, "0.0014")
for i, want in enumerate(("0.2676", "0.7275", "0.0049")):
    expect(f"dog photo, probability {i + 1}", softmax(LOGITS[1])[i], want)
for i, want in enumerate(("0.2676", "-0.2725", "0.0049")):                             # the slope by a finite difference
    up, down = LOGITS[1].copy(), LOGITS[1].copy()
    up[i] += 1e-6
    down[i] -= 1e-6
    expect(f"dog photo, slope of logit {i + 1}", (loss(up, 1) - loss(down, 1)) / 2e-6, want)
holds("the cat caption is pushed more than 50 times as hard", 50 < 0.2676 / 0.0049 < 60)
B = 32768
expect("negatives of one photo", B - 1, "32767")
expect("cells, in hundred millions", B * B / 1e8, "10.7")
expect("first loss", math.log(B), "10.4")
expect("first loss with four pairs", loss([0, 0, 0, 0], 0), "1.386")

# ------------------------------------------------------------------ temperature
section("온도")
for tau, ps, want in ((1, ("0.447", "0.331", "0.222"), "0.805"), (0.1, ("0.952", "0.047", "0.001"), "0.049")):
    row = [v / tau for v in S[0]]
    for i in range(3):
        expect(f"tau {tau}: probability {i + 1}", softmax(row)[i], ps[i])
    expect(f"tau {tau}: loss", loss(row, 0), want)


def least(n: int, tau: float = 1) -> float:
    """The loss when the right scores are 1 and all others are -1/(n - 1)."""
    return math.log1p((n - 1) * math.exp((-1 / (n - 1) - 1) / tau))


expect("three arrows 120 degrees apart: the other scores", math.cos(math.radians(120)), "-0.5")
expect("three pairs: loss at best", least(3), "0.369")
expect("three pairs: probability at best", math.exp(-least(3)), "0.691")
expect("32,768 pairs: loss at best", least(B), "9.40")
expect("so it falls by", math.log(B) - least(B), "1.0")
expect("the same at tau 0.01", least(B, 0.01), "0", 1e-9)


def table_loss(points: list[float]) -> float:
    """Three photos and three captions as directions in the plane."""
    return sum(both([[math.cos(p - c) for c in points[3:]] for p in points[:3]])) / 2


best = 9.0                                                                            # second way: a search
for _ in range(6):
    at = [random.uniform(0, 2 * math.pi) for _ in range(6)]
    now, step = table_loss(at), 1.0
    while step > 1e-5:
        for k in range(6):
            for move in (step, -step):
                new = [*at[:k], at[k] + move, *at[k + 1:]]
                if (value := table_loss(new)) < now:
                    at, now = new, value
                    break
        else:
            pass
        step *= 0.97
    best = min(best, now)
expect("three pairs: the least loss that a search finds", best, "0.369", 1e-3)
expect("logit scale at the start", 1 / 0.07, "14.3")
expect("e^4.6052", math.exp(4.6052), "100", 0.01)
holds("the weights hold 100", "stored logit scale 4.6052 | exp 100.0" in RUNS)
expect("0.31 and 0.15 times 100", 100 * (0.31 - 0.15), "16", 1e-6)
holds("a second place: the loss grows without end as tau shrinks", [round(loss([0.6 / t, 0.7 / t], 0)) for t in (0.1, 0.01, 0.001)] == [1, 10, 100])
expect("logit scale 50: tau", 1 / 50, "0.02")
expect("logit scale 50: difference", 50 * 0.5 - 50 * 0.3, "10")

# ------------------------------------------------------------------ zero-shot
section("zero-shot")
for i, want in enumerate(("0.952", "0.047", "0.000", "0.000")):
    expect(f"prompt {i + 1}", softmax([30, 27, 18, 22])[i], want)
expect("e^-3", math.exp(-3), "0.0498")
expect("e^-12", math.exp(-12), "0.000006")
expect("e^-8", math.exp(-8), "0.0003")
expect("0.25 and 0.23", softmax([25, 23])[0], "0.881")
expect("0.10 and 0.08", softmax([10, 8])[0], "0.881")
expect("length of [0.7, 0.7]", math.hypot(0.7, 0.7), "0.99")
expect("divided by it", 0.7 / math.hypot(0.7, 0.7), "0.707")
holds("check question 2: cosines near 0.3 can give 0.95 and 0.05", abs(softmax([30, 27])[0] - 0.95) < 0.005)

# ------------------------------------------------------------------ relations, appendix table 2 of the paper: relation, CLIP, NegCLIP, questions
section("관계 시험")
SPATIAL = """above .48 .60 269|at .59 .93 75|behind .56 .29 574|below .56 .46 209|beneath .80 .70 10|in .63 .89 708|in front of .54 .75 588
inside .50 .91 58|on .52 .86 1684|on top of .43 .75 201|to the left of .49 .50 7741|to the right of .49 .50 7741|under .64 .43 132"""
table = [r.rsplit(" ", 3) for r in re.split(r"[|\n]", SPATIAL)]
expect("spatial relations, CLIP", 100 * sum(float(r[1]) for r in table) / len(table), "56", 0.5)
expect("spatial relations, NegCLIP", 100 * sum(float(r[2]) for r in table) / len(table), "66", 0.5)
holds("the lesson's rows", "| 56% | 66% |" in LESSON and "| 49% | 50% |" in LESSON and "| 59% | 81% |" in LESSON)

# ------------------------------------------------------------------ SigLIP
section("SigLIP")


def sigma(x: float) -> float:
    return 1 / (1 + math.exp(-x))


for x, want in ((0, "0.5"), (3, "0.953"), (-3, "0.047"), (-1, "0.269"), (4, "0.982"), (-10, "0.00005")):
    expect(f"sigma({x})", sigma(x), want)
CELLS = [["0.049", "0.693", "0.018"], ["1.313", "0.127", "0.049"], ["0.007", "0.018", "0.018"]]
total = 0.0
for i in range(3):
    for j in range(3):
        value = -math.log(sigma((1 if i == j else -1) * (10 * S[i][j] - 5)))
        total += value
        expect(f"cell I{i + 1}-T{j + 1}", value, CELLS[i][j])
expect("nine cells", total, "2.292")
expect("divided by three", total / 3, "0.764")
second = sum(-math.log(sigma(10 * S[i][j] - 5) if i == j else 1 - sigma(10 * S[i][j] - 5)) for i in range(3) for j in range(3))
expect("second way: binary cross-entropy", second / 3, "0.764")
expect("share of the right cells", 1 / B, "0.00003")
expect("share of the loss outside the diagonal at b = 0", 100 * (B * B - B) / (B * B), "99.997")
expect("question: the right cell", -math.log(sigma(4)), "0.018")
expect("question: the other cell", -math.log(sigma(0)), "0.693")
pairs = [[random.uniform(-1, 1) for _ in range(6)] for _ in range(6)]                 # three devices with two pairs each, captions passed round
cell = {(i, j): -math.log(sigma((1 if i == j else -1) * (10 * pairs[i][j] - 10))) for i in range(6) for j in range(6)}
ring = sum(cell[2 * d + a, 2 * ((d + turn) % 3) + b] for turn in range(3) for d in range(3) for a in (0, 1) for b in (0, 1))
expect("captions passed round three devices give every cell once", ring - sum(cell.values()), "0")

# ------------------------------------------------------------------ measured on ten photos
section("사진 열 장")


def run(pattern: str) -> list[float]:
    found = re.search(pattern, RUNS)
    assert found, pattern
    return [float(v) for v in found.groups()]


matched, others = run(r"CLIP: matched pairs mean ([\d.]+).*?other pairs mean ([\d.]+)")
expect("a photo and its caption", matched, "0.31")
expect("its angle", math.degrees(math.acos(matched)), "72", 0.5)
expect("a photo and another caption", others, "0.15", 0.0051)
expect("a photo and a photo", run(r"CLIP: image-image mean ([\d.]+)")[0], "0.49", 0.0051)
holds("English: ten of ten", re.search(r"CLIP: image-image .*best in 10 of 10 rows", RUNS) is not None)
holds("Korean: two of ten", "openai/clip-vit-base-patch32: Korean captions, right one is best in 2 of 10 rows" in RUNS)
cosine, share, score = run(r"a photo of a banana\. +CLIP cosine ([\d.]+) softmax ([\d.]+) \| SigLIP sigmoid ([\d.]+)")
expect("banana: cosine", cosine, "0.20")
expect("banana: share", share, "0.77")
expect("banana: score", score, "0.0001")
share, score = run(r"a photo of a cat\. +CLIP cosine [\d.]+ softmax ([\d.]+) \| SigLIP sigmoid ([\d.]+)")
expect("cat: share", share, "0.996")
expect("cat: score", score, "0.21")
holds("OWLv2: the same score together and alone", all(a == b for a, b in re.findall(r"together ([\d.]+) .*asked alone ([\d.]+)", RUNS)) and RUNS.count("asked alone") == 5)
holds("OWLv2: a red box and a red cube have one box", RUNS.count("[386, 213, 451, 286]") == 2)

# ------------------------------------------------------------------ figures
section("그림")
bars = [float(e.get("height")) for e in root("temperature").iter(SVG + "rect") if e.get("width") == "48"]
holds("temperature: six bars in proportion", len(bars) == 6 and all(abs(h / 150 - p) < 0.008 for h, p in zip(bars, softmax(S[0]) + softmax(LOGITS[0]), strict=True)))
holds("contrastive-matrix: the nine scores", [float(t) for t in labels("contrastive-matrix") if re.fullmatch(r"\d\.\d", t)] == [v for r in S for v in r])
holds("siglip: the nine losses", [t.split()[-1] for t in labels("siglip") if t.startswith("손실")] == [v for r in CELLS for v in r])
holds("siglip: the nine logits", [t for t in labels("siglip") if t.startswith("로짓")] == [f"로짓 {10 * S[i][j] - 5:.0f} · {'짝' if i == j else '아님'}" for i in range(3) for j in range(3)])
holds("row-softmax: the numbers of the row", all(v in labels("row-softmax") for v in ("0.3679", "0.2676", "0.7275", "0.0067", "0.0049")))
holds("zero-shot: the four probabilities", [t for t in labels("zero-shot") if re.fullmatch(r"0\.\d{3}", t)] == ["0.952", "0.047", "0.000", "0.000"])
points = {}
for e in root("embedding-space").iter():
    if name := e.get("data-point"):
        points.setdefault(name, []).append((float(e.get("cx")), float(e.get("cy"))) if e.tag == SVG + "circle" else (float(e.get("x")) + 6, float(e.get("y")) + 6))
for when, side in (("before", 0), ("after", 1)):
    d = [[math.dist(points[f"I{i}"][side], points[f"T{j}"][side]) for j in (1, 2, 3)] for i in (1, 2, 3)]
    right = [r.index(min(r)) == i for i, r in enumerate(d)] + [c.index(min(c)) == i for i, c in enumerate(columns(d))]
    holds(f"embedding-space, {when}: {sum(right)} of 6 nearest ones are the pair", all(right) if side else not any(right))
photos = [points[f"I{i}"][1] for i in (1, 2, 3)]
holds("embedding-space, after: photos lie nearer to each other than to their captions",
      max(math.dist(a, b) for a in photos for b in photos) < min(math.dist(points[f"I{i}"][1], points[f"T{i}"][1]) for i in (1, 2, 3)))

# ------------------------------------------------------------------ the class's pages
section("교안")
pages = json.loads((KIT.parent / "decks" / "data" / "learn4.json").read_text(encoding="utf-8"))["pages"]
for page, words in ((46, ("80개", "닫힌 어휘", "'box' → 없음", "공장처럼")), (48, ("비전 인코더", "874")), (49, ("Is there a red box on the table? No.", "to the right of the green box")),
                    (50, ("한 공간의 화살표", "수억", "a yellow cup → 점수 0.16", "확률이 아니라 순위로")), (51, ("a banana → 0.02 넘는 상자 없음", "a red cube → 점수 0.61", "팔 받침 쪽")),
                    (52, ("깊이",)), (53, ("여러 표현으로",)), (61, ("RT-2", "OpenVLA", "SmolVLA"))):
    holds(f"learn4 page {page}: {', '.join(words)}", all(w in pages[page - 1]["text"] for w in words))
linked = {int(n) for n in re.findall(r"deck:learn4#(\d+)", LESSON)}
holds(f"every linked page is checked above: {sorted(linked)}", linked == {46, 48, 49, 50, 51, 52, 53, 61})

print("\n" + ("OK" if not failed else "differs: " + "; ".join(failed)))
sys.exit(1 if failed else 0)
