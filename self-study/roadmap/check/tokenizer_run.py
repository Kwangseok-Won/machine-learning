"""Token counts of the lesson tokenizer from tiktoken, and our own BPE on English text.

    python check/tokenizer_run.py <tinyshakespeare.txt> > check/tokenizer_runs.txt

Needs tiktoken 0.14 and regex (a scratch environment; tiktoken fetches the vocabularies). The text is input.txt of
https://github.com/karpathy/char-rnn/tree/master/data/tinyshakespeare. The first 90 percent train, the last 10 are measured.
"""
import sys
from collections import Counter
from pathlib import Path

import regex
import tiktoken

NAMES = ("gpt2", "cl100k_base", "o200k_base")
SENTENCES = ("Pick up the red cup.", "빨간 컵을 집어.", "Put the box in the blue bowl.", "상자를 파란 그릇에 넣어 줘.", "안녕", "hello", "unbelievable", " unbelievable", "unbelievabel", "하", " cat")
SPLIT = regex.compile(r"'(?:[sdmt]|ll|ve|re)| ?\p{L}+| ?\p{N}+| ?[^\s\p{L}\p{N}]+|\s+(?!\S)|\s+")   # GPT-2's pattern


def merge(word: tuple, pair: tuple, new: int) -> tuple:
    out, i = [], 0
    while i < len(word):
        if word[i:i + 2] == pair:
            out.append(new)
            i += 2
        else:
            out.append(word[i])
            i += 1
    return tuple(out)


def train(words: Counter, count: int) -> dict[tuple, int]:
    merges = {}
    for k in range(count):
        pairs = Counter()
        for word, times in words.items():
            for pair in zip(word, word[1:]):
                pairs[pair] += times
        best = max(pairs, key=pairs.get)
        merges[best] = 256 + k
        changed = Counter()
        for word, times in words.items():
            changed[merge(word, best, 256 + k)] += times
        words = changed
    return merges


def encode(word: tuple, merges: dict[tuple, int]) -> tuple:
    while len(word) > 1:
        best = min(zip(word, word[1:]), key=lambda pair: merges.get(pair, 10**9))
        if best not in merges:
            break
        word = merge(word, best, merges[best])
    return word


def main() -> None:
    encodings = {name: tiktoken.get_encoding(name) for name in NAMES}
    for name, e in encodings.items():
        whole = 0
        for i in range(len(e._mergeable_ranks)):
            text = e.decode_single_token_bytes(i).decode("utf-8", "ignore")
            whole += any("가" <= c <= "힣" for c in text)
        print(f"{name} vocabulary {e.n_vocab} tokens with a whole Hangul syllable {whole}")
    for s in SENTENCES:
        print(f"{s!r} bytes {len(s.encode())} tokens", *(len(e.encode(s)) for e in encodings.values()))
    gpt2 = encodings["gpt2"]
    for s in ("unbelievable", "unbelievabel", "하", " cat", "안녕"):
        print(f"gpt2 {s!r}", *((i, gpt2.decode_single_token_bytes(i)) for i in gpt2.encode(s)))
    text = Path(sys.argv[1]).read_text(encoding="utf-8")
    cut = int(len(text) * 0.9)
    learn, held = text[:cut], text[cut:]
    print("text bytes", len(text.encode()), "held out", len(held.encode()))
    pieces = [Counter(tuple(m.encode()) for m in SPLIT.findall(part)) for part in (learn, held)]
    merges = train(pieces[0], 768)
    for size in (256, 512, 1024):
        known = {pair: i for pair, i in merges.items() if i < size}
        tokens = sum(times * len(encode(word, known)) for word, times in pieces[1].items())
        print(f"vocabulary {size} bytes per token {len(held.encode()) / tokens:.4f}")
    print(f"vocabulary {gpt2.n_vocab} bytes per token {len(held.encode()) / len(gpt2.encode(held)):.4f}")


main()
