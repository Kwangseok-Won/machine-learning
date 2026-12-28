"""Every number of the lesson tokenizer computed again (standard library only).

    python check/tokenizer.py      prints what was computed; last line OK, or the values that differ

Token counts of GPT-2, GPT-4 and GPT-4o and the measurement on English text are read from check/tokenizer_runs.txt
(made by check/tokenizer_run.py with tiktoken). Numbers of papers: check/tokenizer.md names the place of each.
"""
import math
import re
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
LESSON = (KIT / "lessons" / "tokenizer.md").read_text(encoding="utf-8")
RUNS = (KIT / "check" / "tokenizer_runs.txt").read_text(encoding="utf-8")
SVG = "{http://www.w3.org/2000/svg}"
failed: list[str] = []


def expect(what: str, value: float, want: float, tolerance: float = 1e-9) -> None:
    good = abs(value - want) <= tolerance
    print(f"{'ok ' if good else 'BAD'} {what}: {value:.8g} (written {want:g})")
    if not good:
        failed.append(what)


def holds(what: str, condition: bool) -> None:
    print(f"{'ok ' if condition else 'BAD'} {what}")
    if not condition:
        failed.append(what)


def texts(name: str) -> list[str]:
    return ["".join(e.itertext()) for e in ET.parse(KIT / "figures" / "tokenizer" / f"{name}.svg").getroot().iter(SVG + "text")]


# ------------------------------------------------------------------ BPE, written from the three steps of the lesson
def pairs_of(pieces: list[list[int]]) -> Counter:
    return Counter(pair for piece in pieces for pair in zip(piece, piece[1:]))


def replace(piece: list[int], pair: tuple[int, int], new: int) -> list[int]:
    out, i = [], 0
    while i < len(piece):
        if tuple(piece[i:i + 2]) == pair:
            out.append(new)
            i += 2
        else:
            out.append(piece[i])
            i += 1
    return out


def learn(pieces: list[str], count: int):
    now = [list(p.encode()) for p in pieces]
    merges, history = [], []
    for k in range(count):
        found = pairs_of(now)
        best = max(found, key=found.get)                 # the first of equals: Counter keeps the order of the text
        merges.append((best, 256 + k))
        now = [replace(p, best, 256 + k) for p in now]
        history.append((best, found[best], sum(map(len, now))))
    return merges, history, now


def encode(text: str, merges: list) -> list[int]:
    piece = list(text.encode())
    for pair, new in merges:
        piece = replace(piece, pair, new)
    return piece


def decode(ids: list[int], merges: list) -> str:
    table = {i: bytes([i]) for i in range(256)}
    for (a, b), new in merges:
        table[new] = table[a] + table[b]
    return b"".join(table[i] for i in ids).decode()


print("[bytes]")
for letter, want in (("h", [104]), ("안", [236, 149, 136]), ("é", [195, 169])):
    holds(f"UTF-8 of {letter} is {want}, number {ord(letter)}", list(letter.encode()) == want and str(ord(letter)) in " ".join(texts("utf8-bytes")) and all(str(b) in texts("utf8-bytes") for b in want))
holds("every Hangul syllable takes three bytes", all(len(chr(c).encode()) == 3 for c in range(0xAC00, 0xD7A4)))
firsts = {n: sorted({chr(c).encode()[0] for c in codes}) for n, codes in ((1, range(128)), (2, range(128, 2048)), (3, [*range(2048, 0xD800), *range(0xE000, 65536)]))}
holds("first bytes 0 to 127, 194 to 223 and 224 to 239 lie in the ranges of the figure", firsts[1] == list(range(128)) and min(firsts[2]) >= 192 and max(firsts[2]) == 223 and firsts[3] == list(range(224, 240)))
holds("cat hat in bytes", list(b"cat hat") == [99, 97, 116, 32, 104, 97, 116])

print("[merges]")
merges, history, _ = learn(["cat hat cat that"], 3)
first = pairs_of([list(b"cat hat cat that")])
holds("16 bytes, 15 neighbours, counts 4 3 2 2 1 1 1 1", sum(first.values()) == 15 and sorted(first.values(), reverse=True) == [4, 3, 2, 2, 1, 1, 1, 1])
holds("merges at, at_, cat_ with 4, 3, 2 and lengths 12, 9, 7", merges == [((97, 116), 256), ((256, 32), 257), ((99, 257), 258)] and [(n, size) for _, n, size in history] == [(4, 12), (3, 9), (2, 7)])
ab, _, left = learn(["ab ab abc"], 1)
holds("ab ab abc: (a, b), 9 to 6 tokens", ab[0][0] == (97, 98) and len(left[0]) == 6)
banana, _, _ = learn(["banana bandana"], 2)
b_first = pairs_of([replace(list(b"banana bandana"), (97, 110), 256)])
holds("banana bandana: an first (4), then a tie of 2 won by ban", banana[0][0] == (97, 110) and pairs_of([list(b"banana bandana")])[(97, 110)] == 4 and b_first[(98, 256)] == b_first[(256, 97)] == 2 and banana[1][0] == (98, 256))
holds("aaa: the pair counts 2, one place changes", pairs_of([list(b"aaa")])[(97, 97)] == 2 and len(replace(list(b"aaa"), (97, 97), 256)) == 2)
holds("that cat is 116 104 257 99 256 and comes back", encode("that cat", merges) == [116, 104, 257, 99, 256] and decode([116, 104, 257, 99, 256], merges) == "that cat")
holds("its lengths are 8, 6, 5, 5", [len(encode("that cat", merges[:k])) for k in range(4)] == [8, 6, 5, 5])
holds("chat is 99 104 256", encode("chat", merges) == [99, 104, 256])
holds("cat_ in order is one token, backwards three", encode("cat ", merges) == [258] and len(encode("cat ", merges[::-1])) == 3)
pre, _, _ = learn(["cat", " hat", " cat", " that"], 3)
holds("with pieces the merges are at, cat, hat", [decode([new], pre) for _, new in pre] == ["at", "cat", "hat"])
expect("vocabulary of GPT-2", 256 + 50000 + 1, 50257)
expect("merges for 1000 tokens with two special ones", 1000 - 256 - 2, 742)

print("[sizes]")
rows = {int(v): float(b) for v, b in re.findall(r"^vocabulary (\d+) bytes per token (\S+)$", RUNS, re.M)}
for size, want in ((256, 1.00), (512, 1.88), (1024, 2.26), (50257, 3.09)):
    expect(f"bytes per token at {size}", rows[size], want, 0.005)
for size, want in ((256, 20e4), (512, 39e4), (1024, 79e4), (50257, 3860e4)):
    expect(f"numbers of the embedding table at {size}", size * 768 / want, 1, 0.02)
block = 4 * (768 * 768 + 768) + (768 * 3072 + 3072) + (3072 * 768 + 768) + 2 * 2 * 768
total = 50257 * 768 + 1024 * 768 + 12 * block + 2 * 768
expect("parameters of the smallest GPT-2", total, 124439808)
expect("share of its embedding table", 50257 * 768 / total, 0.31, 0.005)
counts = {m[0]: [int(n) for n in m[1:]] for m in re.findall(r"^'(.+)' bytes (\d+) tokens (\d+) (\d+) (\d+)$", RUNS, re.M)}
figure = texts("korean-tokens")
for sentence in ("Pick up the red cup.", "빨간 컵을 집어.", "Put the box in the blue bowl.", "상자를 파란 그릇에 넣어 줘."):
    at = figure.index(sentence)
    holds(f"figure: {sentence} {counts[sentence]}", figure[at + 1] == f"{len(sentence.encode())}바이트" and [int(n) for n in figure[at + 2:at + 5]] == counts[sentence][1:])
holds("unbelievable 4, with a blank 1, misspelt 4, 안녕 6 tokens of 6 bytes, hello 1", counts["unbelievable"][1] == 4 and counts[" unbelievable"][1] == 1 and counts["unbelievabel"][1] == 4 and counts["안녕"][:2] == [6, 6] and counts["hello"][1] == 1)
holds("tokens with a whole Hangul syllable: 0, 299, 2365", re.findall(r"syllable (\d+)", RUNS) == ["0", "299", "2365"])

print("[pictures and actions]")
expect("patches", (224 // 16) ** 2, 196)
expect("numbers of a patch", 16 * 16 * 3, 768)
expect("bin of 3.4 cm", int(3.4 // 1), 3)
expect("two arms, one second", 14 * 50, 700)
expect("one arm at 30 Hz", 7 * 30, 210)
for name, dims, rate, fast, ratio in (("BridgeV2", 7, 5, 20, 1.75), ("DROID", 7, 15, 29, 3.6), ("Bussing", 7, 20, 28, 5.0), ("Shirt Fold", 14, 50, 53, 13.2)):
    expect(f"{name}: tokens before by after", dims * rate / fast, ratio, 0.05)
x = [0.10, 0.12, 0.16, 0.22, 0.30, 0.38, 0.44, 0.48]
N = len(x)
scale = [math.sqrt((1 if k == 0 else 2) / N) for k in range(N)]
wave = [[math.cos(math.pi * (2 * n + 1) * k / (2 * N)) for n in range(N)] for k in range(N)]
c = [scale[k] * sum(a * b for a, b in zip(x, wave[k])) for k in range(N)]
for k, want in enumerate((0.778, -0.388, 0.032, 0.003)):
    expect(f"DCT coefficient {k}", c[k], want, 6e-4)
expect("sum of the values", sum(x), 2.2)
expect("sum with the second wave", sum(a * b for a, b in zip(x, wave[1])), -0.777, 5e-4)
expect("ends of the second wave", wave[1][0], 0.981, 5e-4)
rounded = [round(10 * v) for v in c]
holds("times ten, rounded: 8, -4 and six zeros", rounded == [8, -4, 0, 0, 0, 0, 0, 0])
back = [sum(scale[k] * rounded[k] / 10 * wave[k][n] for k in range(N)) for n in range(N)]
expect("largest difference on the way back", max(abs(a - b) for a, b in zip(x, back)), 0.024, 5e-4)
holds("without rounding the values come back", all(abs(sum(scale[k] * c[k] * wave[k][n] for k in range(N)) - x[n]) < 1e-12 for n in range(N)))

print("\n" + ("OK" if not failed else "differs: " + "; ".join(failed)))
sys.exit(1 if failed else 0)
