"""Turn the code pictures of the Python-course decks into text: every picture of a page becomes lines of code and of output.

    python -X utf8 snippets.py <deck id> [--pages 3,7-9] [--jobs 4] [--again]
--again reads nothing: it sets the table by hand on what was read before (../read/<id>.snips.raw.json, not in git).
Writes ../read/<id>.snips.json: {"id", "sha256", "pages": [{"n", "pictures": [{"box", "kind", "blocks"}]}]}. kind is "code" (lines
of a fixed-width face: cells, outputs, terminals), "screen" (another picture with letters: a program, a web page, a
diagram), "photo" (many colors, no flat ground) or "mark" (an icon). A block is {"kind": "code" or "out", "box", "lines":
[[x, y, size, text]]}, in points of the page. redraw.py sets the blocks as text and lets the rest go its usual way.

These screenshots are sharp, so the recognizer's letters are right nearly always; its blanks are not. They are counted: in
a fixed-width face the letters stand in columns, and the columns are measured from the white between the letters of all
rows at once. What an eye corrected stands in ../read/<id>.hand.tsv, by tabs:
    12  #2  photo  what the picture shows    the kind of the third picture of page 12 (code, screen, photo, skip), and words for it
    12  #2  blocks  code@10,5,60,30:y = 5¶y * 2§out@10,35,60,50:10    all of its blocks, with their boxes in percent of the picture
    12  old line  new line                   a line of code or output; its indentation stays, unless the new line starts with |
    12  + old line  new line                 a line after it;  12  - old line: the line goes"""
from __future__ import annotations

import argparse
import ast
import builtins
import collections
import difflib
import functools
import hashlib
import importlib
import json
import keyword
import math
import os
import re
import time
import warnings
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import cv2
import numpy as np
import pypdfium2 as pdfium

import objects
import ocr

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "read"
HANGUL = re.compile("[가-힣ㄱ-ㅣ]")
GUTTER = re.compile(r"^(?:\[ ?[\d*]* ?\]:?|[✓√vV/]|\d+(?:\.\d+)?(?:s|초|m|분)|In|Out|→|[▶►●•◎⊙D])$")
NAMES = {n.strip("_") for c in (object, int, str, list, dict, set, frozenset, float, tuple, type) for n in dir(c) if n.startswith("__")} | set(
    "main name file next call enter exit getitem setitem delitem annotations version slots iter del bool all dict weakref missing add radd".split())
DUNDER = re.compile(r"_{1,2} {0,2}([a-z]+(?:_[a-z]+)?) {0,2}_{1,2}(?![A-Za-z])|(?<![A-Za-z0-9_])_{1,2} {0,2}([a-z]+(?:_[a-z]+)?)(?=\()")
TWIN = str.maketrans("“”‘’′—–−×：，（）∗", "\"\"'''---x:,()*")
HOME = re.compile(r"\b([A-Z]:)[\\/#₩]+[Uu]sers[\\/#₩]+[^\\/#₩>\s\"']+")  # the folder of a person: the name stays out
FORCED: set = set()  # (page, picture) that the table by hand calls code
WIDE = 1.67  # the columns a Hangul syllable takes
SHAPES = "XxCcOoSsVvWwZzUu"  # letters that differ in their height only


def read_both(crop):
    """((text, _, confidence, places), mean confidence) of the better of two models; in a row with Korean words, the Latin
    letters before them come from the model that knows Latin letters better."""
    a, b = ocr.read(crop, "korean", True), ocr.read(crop, "en", True)
    ma, mb = (float(np.mean(v[2])) if v[2] else 0.0 for v in (a, b))
    if not (HANGUL.search(a[0]) and ma > 0.6 or ma > mb + 0.03):
        return b, mb
    k = next((i for i, ch in enumerate(a[0]) if HANGUL.match(ch) or ord(ch) > 0x2E80 and ch not in "（）：，"), None)
    if k and k > 3 and HANGUL.search(a[0]):
        edge = a[3][k] - 0.62 * crop.shape[0]
        n = sum(p < edge for p in b[3])
        k = sum(p < edge for p in a[3])
        if n > 2 and np.mean(b[2][:n]) > np.mean(a[2][:k] or [0]) - 0.06 and abs(len(b[0][:n].replace(" ", "")) - len(a[0][:k].replace(" ", ""))) <= 0.2 * k + 1:
            return (b[0][:n] + a[0][k:], 0, list(b[2][:n]) + list(a[2][k:]), list(b[3][:n]) + list(a[3][k:])), ma
    return a, ma


def cells(img):
    """The pieces of text of a picture: [x0, y0, x1, y1, text, mean confidence, [middle of every letter]]."""
    h, w = img.shape[:2]
    k = 2 if h < 90 else 1  # a single line is found better in a larger picture
    big = cv2.resize(img, None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC) if k > 1 else img
    big = cv2.copyMakeBorder(big, 12, 12, 12, 12, cv2.BORDER_REPLICATE)
    out = []
    for b in ocr.detect(big, longest=min(2200, max(736, round(1.3 * max(big.shape[:2]))))):
        x0, y0, x1, y1 = [int(round(v)) for v in b]
        if min(x1 - x0, y1 - y0) < 7:
            continue
        crop = big[max(0, y0):y1, max(0, x0):x1]
        v, m = read_both(crop)
        if not v[0].strip() or m < 0.45:
            continue
        out.append([(x0 - 12) / k, (y0 - 12) / k, (x1 - 12) / k, (y1 - 12) / k, v[0], m, [(max(0, x0) + p - 12) / k for p in v[3]]])
    return out


def exact(c, ink):
    """A piece with the true middles of its letters, where every letter is one island of ink: the recognizer tells them to a third
    of a letter only."""
    x0, x1 = max(0, int(c[0]) - 2), int(c[2]) + 3
    cols = ink[max(0, int(c[1])):int(c[3]) + 1, x0:x1].any(axis=0).astype(int)
    edges = np.flatnonzero(np.diff(np.concatenate([[0], cols, [0]])))
    islands = [(x0 + a, x0 + b) for a, b in zip(edges[::2], edges[1::2])]
    at = [i for i, ch in enumerate(c[4]) if ch != " "]
    text = [c[4][i] for i in at]
    if any(ch == '"' for ch in text) and len(islands) > len(text):  # two strokes
        k = 0
        joined = []
        for ch in text:
            if k >= len(islands):
                break
            if ch == '"' and k + 1 < len(islands) and islands[k + 1][0] - islands[k][1] < 0.35 * (c[3] - c[1]) and islands[k][1] - islands[k][0] < 0.2 * (c[3] - c[1]):
                joined.append((islands[k][0], islands[k + 1][1]))
                k += 2
            else:
                joined.append(islands[k])
                k += 1
        islands = joined + islands[k:]
    if len(islands) != len(text):
        return c
    mid = {i: (a + b) / 2 for i, (a, b) in zip(at, islands)}
    if max(abs(mid[i] - c[6][i]) for i in at) > 0.6 * (c[3] - c[1]):
        return c
    return [*c[:6], [mid.get(i, p) for i, p in enumerate(c[6])]]


def whole(img, ink, r, limit=0):
    """A row read again in one piece, from the start (but not left of limit) to the end of its ink: the detector leaves out
    a mark at either end of a line."""
    y0, y1 = max(0, int(min(c[1] for c in r)) - 1), int(max(c[3] for c in r)) + 1
    x0 = max(0, int(r[0][0]) - 2)
    high = y1 - y0
    first = x0
    for v in np.flatnonzero(ink[y0:y1, max(0, int(limit)):x0].any(axis=0))[::-1] + max(0, int(limit)):
        if first - v > 0.9 * high:
            break
        first = int(v)
    grown = first < x0 - 0.12 * high
    if grown: x0 = max(0, first - 2)
    end = int(r[-1][2])
    cols = np.flatnonzero(ink[y0:y1, end:end + 4 * high].any(axis=0))
    far = end
    for v in cols:  # ink that goes on without a gap wider than two letters
        if end + v - far > 1.2 * high:
            break
        far = end + v
    have = "".join(c[4] for c in r).replace(" ", "")
    if len(r) == 1 and far - end < 0.15 * high and not grown:
        return r
    crop = img[y0:y1, x0:min(img.shape[1], far + 4)]
    if crop.shape[1] > 60 * high:
        return r
    k = 48 / crop.shape[0]
    lang = "korean" if HANGUL.search(have) else "en"
    crop = cv2.resize(crop, None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC) if k > 1.2 else crop
    text, _, conf, pos = read_both(crop)[0] if lang == "korean" else ocr.read(crop, lang, True)
    k = k if k > 1.2 else 1
    new = text.replace(" ", "")
    if len(new) < len(have) or np.mean(conf) < 0.8 or difflib.SequenceMatcher(None, have, new, autojunk=False).ratio() < 0.75:
        return r
    return [[float(x0 + 2) if grown else r[0][0], min(c[1] for c in r), float(far + 1), max(c[3] for c in r), text, float(np.mean(conf)), [x0 + p / k for p in pos]]]


def missed(img, ink, items):
    """Short lines that the detector passed over: a letter or a digit alone in its row."""
    if not items:
        return []
    high = float(np.median([c[3] - c[1] for c in items]))
    free = ink.copy()
    for c in items:
        free[max(0, int(c[1]) - 1):int(c[3]) + 2, max(0, int(c[0]) - 2):int(c[2]) + 3] = False
    glued = cv2.dilate(free.astype(np.uint8), np.ones((3, max(3, int(0.5 * high))), np.uint8))
    n, _, st, _ = cv2.connectedComponentsWithStats(glued)
    left = min(c[0] for c in items)
    out = []
    for x, y, w, h, _a in st[1:]:
        if not 0.38 * high < h < 1.5 * high or w > 6 * high or x < left - 0.5 * high and x + w < left:
            continue
        ys, xs = np.nonzero(free[y:y + h, x:x + w])
        x0, x1, y0, y1 = x + xs.min(), x + xs.max() + 1, y + ys.min(), y + ys.max() + 1
        if x1 - x0 > 5 * high or not 0.3 * high < y1 - y0 < 1.3 * high:
            continue
        if any(min(c[3], y1) - max(c[1], y0) > -0.12 * high for c in items):  # a mark that belongs to a line beside it
            continue
        mid = (y0 + y1) / 2
        a, b = max(0, int(mid - 0.62 * high)), int(mid + 0.62 * high)
        crop = img[a:b, max(0, x0 - int(0.4 * high)):x1 + int(0.4 * high)]
        k = 48 / crop.shape[0]
        text, _, conf, pos = ocr.read(cv2.resize(crop, None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC), "en", True)
        if text.strip() and len(text.strip()) <= 8 and np.mean(conf) > 0.72 and re.search(r"[0-9A-Za-z]", text):
            at = max(0, x0 - int(0.4 * high))
            out.append([float(x0), float(a), float(x1), float(b), text, float(np.mean(conf)), [at + v / k for v in pos]])
    return out


def panels(img):
    """Parts of a picture that show programs side by side: [(x0, y0, x1, y1)], or [] for a picture in one piece."""
    h, w = img.shape[:2]
    if min(h, w) < 60:
        return []
    g, gray = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY), img.max(axis=2).astype(int) - img.min(axis=2) < 24
    body = cv2.morphologyEx(((g < 251) & gray).astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    boxes = []  # what is not white, with the letters in it
    for c in cv2.findContours(body, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)[0]:
        x, y, bw, bh = cv2.boundingRect(c)
        if bw > 0.1 * w and bh > max(20, 0.04 * h) and cv2.contourArea(c) > 0.85 * bw * bh:
            boxes.append((x, y, x + bw, y + bh, float(np.median(g[y:y + bh, x:x + bw]))))
    beside = any(min(a[3], b[3]) - max(a[1], b[1]) > 0.35 * min(a[3] - a[1], b[3] - b[1]) and (a[2] <= b[0] + 3 or b[2] <= a[0] + 3) for i, a in enumerate(boxes) for b in boxes[i + 1:])
    if len(boxes) < 2 or not beside and any(b[4] > 110 for b in boxes):
        return []

    def cut(bb, area):
        for axis in (1, 0):
            s = sorted(bb, key=lambda b: b[axis])
            end = s[0][axis + 2]
            for k in range(1, len(s)):
                if s[k][axis] >= end - 3:
                    at = int((end + s[k][axis]) // 2 if axis == 0 else s[k][axis])  # an output stands under its code
                    lo, hi = list(area), list(area)
                    lo[axis + 2] = hi[axis] = at
                    return cut(s[:k], tuple(lo)) + cut(s[k:], tuple(hi))
                end = max(end, s[k][axis + 2])
        return [area]
    return cut(boxes, (0, 0, w, h))


def rows_of(items):
    rows = []
    for c in sorted(items, key=lambda c: (c[1] + c[3]) / 2):
        mid = (c[1] + c[3]) / 2
        for r in rows:
            if abs((r[0][1] + r[0][3]) / 2 - mid) < 0.45 * min(r[0][3] - r[0][1], c[3] - c[1]):
                r.append(c)
                break
        else:
            rows.append([c])
    for r in rows:
        r.sort(key=lambda c: c[0])
    return sorted(rows, key=lambda r: min(c[1] for c in r))


# ---------------------------------------------------------------- the columns of a fixed-width face
def lattice(ink, rows, base, mids=()):
    """(width of a column, where they start, share of ink on the lines between them). In a fixed-width face the white
    between two letters stands at the same place in every row; in any other face it does not. ink: the ink of the picture;
    rows: boxes (x0, y0, x1, y1) of rows of one size, without what follows their first Hangul syllable; base: about how wide
    a column is; mids: the middles of the letters, which stand in the middle of their columns."""
    rows = [r for r in rows if r[2] - r[0] > 4]
    mids = np.array(mids, float)
    if not rows:
        return None
    x0, x1 = int(min(r[0] for r in rows)), int(max(r[2] for r in rows)) + 1
    dens, live = np.zeros(x1 - x0 + 2), np.zeros(x1 - x0 + 2)
    for a, y0, b, y1 in rows:
        a, b = int(a), int(b) + 1
        cols = ink[max(0, int(y0)):int(y1), max(0, a):b].any(axis=0).astype(float)
        dens[a - x0:a - x0 + len(cols)] += cols
        live[a - x0:a - x0 + len(cols)] += 1
    if dens.sum() < 3:
        return None
    dens = np.convolve(dens, [0.25, 0.5, 0.25], "same")
    mean = dens.sum() / live.sum()
    best = None
    fine = 0.02 if x1 - x0 > 400 else 0.05
    for pitch in np.arange(0.86 * base, 1.14 * base, fine):
        starts = np.arange(-0.6 * pitch, 0.4 * pitch, 0.5)
        k = np.arange(0, int((x1 - x0) / pitch) + 2)
        at = np.clip(np.round(starts[:, None] + k[None] * pitch).astype(int), 0, len(dens) - 1)
        share = dens[at].sum(axis=1) / np.maximum(live[at].sum(axis=1), 1e-6) / mean
        off = np.zeros(len(starts))
        if len(mids) > 2:
            u = (mids[None] - x0 - starts[:, None]) / pitch - 0.5
            off = np.abs(u - np.round(u)).mean(axis=1)
        j = int((share + 2.5 * off).argmin())
        e = float(share[j] + 2.5 * off[j]) + 0.5 * abs(np.log(pitch / base))
        if best is None or e < best[0]:
            best = (e, float(pitch), float(x0 + starts[j]), float(share[j]))
    return best[1:]


def latin(r):
    """The box of a row up to its first Hangul syllable."""
    end = next((p - 0.45 * (c[3] - c[1]) for c in r for ch, p in zip(c[4], c[6]) if HANGUL.match(ch)), r[-1][2])
    return (r[0][0], min(c[1] for c in r), end, max(c[3] for c in r))


def middles(r):
    """The middles of the Latin letters of a row that fill their columns evenly, up to its first Hangul syllable."""
    out = []
    for c in r:
        for ch, p in zip(c[4], c[6]):
            if HANGUL.match(ch): return out
            if ch in "0123456789abcdeghkmnopqsuvwxyzABCDEGHKMNOPQRSUVWXYZ()_=+-*#%\"'": out.append(p)
    return out


def fit_rows(ink, rows):
    """[(width of a column, where they start, share, number of Latin letters)] for every row. Code and output have letters
    of two sizes; rows of one size share their columns."""
    steps = [[q - p for c in r for a, b, p, q in zip(c[4], c[4][1:], c[6], c[6][1:]) if a.isascii() and b.isascii() and a.strip() and b.strip()] for r in rows]
    high = [float(np.median([c[3] - c[1] for c in r])) for r in rows]
    count = [sum(ch.isascii() and ch != " " for c in r for ch in c[4]) for r in rows]
    sizes: list = []  # [width, rows]
    full = [float(np.percentile(steps[i], 35)) / high[i] for i in range(len(rows)) if len(steps[i]) >= 9]
    usual = float(np.median(full)) if full else 0
    for i in sorted(range(len(rows)), key=lambda i: -len(steps[i])):
        if len(steps[i]) < 5:
            break
        base = float(np.percentile(steps[i], 35))
        if usual and base / high[i] > 1.5 * usual:  # 0 1 2 3: a blank after every letter
            base /= 2
        found = lattice(ink, [latin(rows[i])], base, middles(rows[i]))
        if not found:
            continue
        near = min(sizes, key=lambda s: abs(s[0] - found[0]), default=None)
        if near and abs(near[0] - found[0]) < 0.07 * near[0]:
            near[1].append(i)
        else:
            sizes.append([found[0], [i]])
    if len(sizes) > 1:  # a row whose letters were told badly may fit the columns of the others better than its own
        sizes.sort(key=lambda s: -len(s[1]))
        share = lambda i, base: (lattice(ink, [latin(rows[i])], base, middles(rows[i])) or (0, 0, 9.0))
        for s in sizes[1:]:
            for i in list(s[1]):
                own, other = share(i, s[0]), share(i, sizes[0][0])
                if other[2] < own[2] - 0.02 and abs(other[0] - sizes[0][0]) < 0.05 * sizes[0][0] and 0.84 < float(np.median(steps[i])) / other[0] < 1.3:
                    s[1].remove(i)
                    sizes[0][1].append(i)
        sizes = [s for s in sizes if s[1]]
    if not sizes:  # nothing but short rows
        pool = sorted(d for s in steps for d in s)
        usual = 0.5 * float(np.median(high))
        base = min((pool[len(pool) // 5] / k for k in (1, 2, 3)), key=lambda v: abs(np.log(v / usual))) if pool else usual
        sizes.append([base, []])
    known = [(s, float(np.median([high[k] for k in s[1]])) if s[1] else None) for s in sizes]
    for i in range(len(rows)):
        if any(i in s[1] for s in sizes):
            continue
        least = min(steps[i], default=None)

        def cost(q):
            s, tall = q
            return (abs(np.log(high[i] / tall)) if tall else 0) + (min(abs(np.log(least / s[0] / k)) for k in (1, 2, 3)) if least else 0)
        min(known, key=cost)[0][1].append(i)
    out = [None] * len(rows)
    for base, group in sizes:
        found = lattice(ink, [latin(rows[i]) for i in group], base, [p for i in group for p in middles(rows[i])]) or (base, float(min((rows[i][0][0] for i in group), default=0)), 0.0)
        for i in group:
            out[i] = (*found, count[i])
    return out


def dropped(ink, pitch):
    """The mark in a column that the recognizer passed over, or None."""
    ys, xs = np.nonzero(ink)
    if len(ys) < 4:
        return None
    x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    w, h, H = x1 - x0, y1 - y0, ink.shape[0]
    if w < 0.1 * pitch or (x0 == 0 or x1 == ink.shape[1]) and w < 0.25 * pitch:
        return None  # nothing, or the edge of a neighbor
    rows = ink[y0:y1, x0:x1].any(axis=1)
    bars = int(np.sum(np.diff(np.concatenate([[0], rows.astype(int)])) == 1))
    low = y1 / H
    if bars == 2 and w > 0.5 * pitch and h < 0.8 * pitch:
        return "="
    if bars == 2 and 0.12 * pitch < w < 0.4 * pitch and rows.sum() < 0.62 * h and h > 0.4 * pitch and low > 0.6:
        return ":"
    if bars == 1 and h < 0.3 * pitch:
        return ("_" if low > 0.8 else "-") if w > 0.45 * pitch else "." if low > 0.66 else None
    if bars == 1 and h < 0.62 * pitch and low < 0.55:
        return '"' if w > 0.32 * pitch else "'"
    if bars == 1 and h < 0.55 * pitch and w < 0.4 * pitch and low > 0.7:
        return ","
    return None


def blank_run(ink, a, b):
    """The widest white between two letters whose middles are a and b."""
    run = best = 0
    for v in ink[:, max(0, int(a)):int(b) + 1].any(axis=0):
        run = 0 if v else run + 1
        best = max(best, run)
    return best


def setting(row, pitch, start, ink, left):
    """The text of a row: every letter goes into its column. ink: the ink of this row; left: the column the block starts in."""
    text, seen, tall_ones, small_ones = [], [], [], []
    last = None  # (end of the last letter in columns, whether it was Hangul, its middle)
    shift = 0.0
    all_ = [(ch, p) for c in row for ch, p in zip(c[4], c[6]) if ch != " "]
    cut = 0.6 * pitch  # white wider than this beside Hangul is a blank: the widest step in the widths of this row says so
    said, k = set(), 0  # where the recognizer has a blank, or a new piece starts
    for c in row:
        for i, ch in enumerate(c[4]):
            if ch != " ":
                if i == 0 or c[4][i - 1] == " ": said.add(k)
                k += 1
    wide = [(blank_run(ink, a[1], b[1]), i + 1 in said) for i, (a, b) in enumerate(zip(all_, all_[1:])) if ord(a[0]) > 0x2E80 or ord(b[0]) > 0x2E80]
    if os.environ.get("SNIPS_DEBUG") == "2":
        print("  white", [("^" if s else "") + str(v) for v, s in wide], round(pitch, 1), "".join(ch for ch, _ in all_))
    inner = float(np.median([v for v, s in wide if not s] or [0.15 * pitch]))
    if len(wide) >= 4:
        yes, no = sorted(v for v, s in wide if s), sorted(v for v, s in wide if not s)
        if yes:
            low = yes[len(yes) // 5]
            under = [v for v in no if v < 0.8 * low]
            cut = min(0.9 * pitch, max(0.26 * pitch, (low + (under[-1] if under else 0)) / 2 if under else 0.7 * low))
        else:
            jumps = [(b - a, (a + b) / 2) for a, b in zip(no, no[1:]) if 0.2 * pitch < (a + b) / 2 < 1.05 * pitch]
            if jumps and max(jumps)[0] > 0.16 * pitch:
                cut = max(jumps)[1]
    for ch, p in all_:
        w = WIDE if HANGUL.match(ch) or ord(ch) > 0x2E80 else 1.0
        u = (p - start) / pitch - w / 2 - shift  # where it starts, in columns
        if last is None:
            col = float(round(u)) if w == 1 else u
            text += [" "] * max(0, round(col - left))
        elif w > 1 or last[1]:  # around Hangul the letters leave the columns: the white between them counts
            run = blank_run(ink, last[2], p)
            n = max(1, round((run - inner) / pitch)) if run > cut else 0
            col = last[0] + n
            text += [" "] * n
            if w == 1:
                shift += u - col
        else:
            col = float(max(round(u), round(last[0])))
            if shift and col > round(last[0]) and blank_run(ink, last[2], p) < 0.6 * pitch:
                col = float(round(last[0]))
            k = round(last[0])
            while k < col:
                x = start + (k + shift) * pitch
                text.append(dropped(ink[:, max(0, int(round(x))):int(round(x + pitch))], pitch) or " ")
                k += 1
        if w == 1 and (ch in SHAPES or ch in "bdfhklABDEFGHIKLMNPRTY0123456789aemnr"):
            x = start + (col + shift) * pitch
            ys = np.nonzero(ink[:, max(0, int(round(x))):int(round(x + pitch))].any(axis=1))[0]
            if len(ys):
                (seen if ch in SHAPES else small_ones if ch in "aemnr" else tall_ones).append((len(text), (ys[-1] - ys[0] + 1) / pitch))
        text.append(ch)
        last = (col + w, w > 1, p)
    word = lambda i: 0 <= i < len(text) and (text[i].isalnum() or text[i] == "_")
    top = float(np.median([v for _, v in tall_ones])) if len(tall_ones) > 1 else 1.27
    low = float(np.median([v for _, v in small_ones])) if len(small_ones) > 1 else 0.76 * top
    for i, tall in seen:
        if len(tall_ones) > 1 or len(small_ones) > 1:
            mid = (top + low) / 2
            text[i] = text[i].lower() if tall < mid - 0.03 or tall < mid + 0.04 and not word(i - 1) and not word(i + 1) else text[i].upper() if tall > mid + 0.07 and text[i] not in "Oo" else text[i]
        elif tall < 1.02 or tall < 1.1 and not word(i - 1) and not word(i + 1):
            text[i] = text[i].lower()
        elif tall > 1.2 and text[i] not in "Oo":
            text[i] = text[i].upper()
    out = DUNDER.sub(lambda m: f"__{m[1] or m[2]}__" if (m[1] or m[2]) in NAMES else m[0], "".join(text).translate(TWIN))
    return HOME.sub(lambda m: m[1] + "\\Users\\user", re.sub(r"(?<=[A-Za-z:])[#₩](?=[A-Za-z])", r"\\", out) if re.search(r"\b[A-Z]:[#₩]", out) else out)


# ---------------------------------------------------------------- one picture
def ground(img, box):
    x0, y0, x1, y1 = (max(0, int(v)) for v in box)
    part = img[y0:max(y0 + 1, y1), x0:max(x0 + 1, x1)]
    q = (part // 8).astype(np.int32)
    code = q[..., 0] * 1024 + q[..., 1] * 32 + q[..., 2]
    top = np.bincount(code.ravel()).argmax()
    return tuple(int(v) for v in np.median(part[code == top], axis=0))


def colors(img):
    """The share of the picture that its eight fullest colors cover: near 1 for a drawing or a screen, low for a photo."""
    q = (cv2.resize(img, (160, max(8, round(160 * img.shape[0] / img.shape[1]))), interpolation=cv2.INTER_NEAREST) // 16).astype(np.int32)
    n = np.sort(np.bincount((q[..., 0] * 256 + q[..., 1] * 16 + q[..., 2]).ravel()))[::-1]
    return float(n[:8].sum() / n.sum())


def ink_of(img):
    """Which pixels are ink: they differ from the ground of their neighborhood."""
    g = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY)
    around = cv2.medianBlur(g, max(15, min(61, g.shape[0] // 4 | 1)))
    return np.abs(g.astype(np.int16) - around.astype(np.int16)) > 45


def split_number(c):
    """A line number that was read in one piece with the code behind it, as a piece of its own."""
    m = re.match(r"(?:(?:[^\w\s\"'(\[]|[O0QD]) ?)?\[ ?\d* ?\] ?(?=\d{1,3} )", c[4])  # the number of the cell before it
    if m:
        k = len(m[0])
        half = 0.25 * (c[3] - c[1])
        return [[c[0], c[1], c[6][k - 1] + half, c[3], "[ ]", c[5], [c[6][0]] * 3], *split_number([c[6][k] - half, c[1], c[2], c[3], c[4][k:], c[5], c[6][k:]])]
    m = re.match(r"(\d{1,3})( ?[vV˅∨>])?(?= ?[A-Za-z@#\"'(\[_])", c[4])
    if not m or len(c[4]) == len(m[0]):
        return [c]
    at = [i for i, ch in enumerate(c[4]) if ch != " "]
    a, b = len(m[1]) - 1, next(i for i in at if i >= len(m[0]))
    if c[6][b] - c[6][a] < 0.95 * (c[3] - c[1]):
        return [c]
    cut = (c[6][a] + c[6][b]) / 2
    half = 0.25 * (c[3] - c[1])
    return [[c[0], c[1], min(cut, c[6][a] + half), c[3], m[1], c[5], c[6][:len(m[1])]], [max(cut, c[6][b] - half), c[1], c[2], c[3], c[4][b:], c[5], c[6][b:]]]


def line_numbers(rows, pitches):
    """{row: (piece that is its number, the number, its right edge)} of the numbers a notebook writes before its code."""
    number = re.compile(r"(\d{1,3}) ?[vV˅∨>]?")  # the arrow folds a block
    marks = [(i, j, int(m[1]), c[2] if m[0] == m[1] else c[6][len(m[1]) - 1] + 0.4 * pitches[i]) for i, r in enumerate(rows) for j, c in enumerate(r) if (m := number.fullmatch(c[4].strip()))]
    apart = lambda m: len(rows[m[0]]) == m[1] + 1 or rows[m[0]][m[1] + 1][6][0] - rows[m[0]][m[1]][6][len(str(m[2])) - 1] > 1.55 * pitches[m[0]]
    best: list = []
    for _, _, _, x in marks:
        column = [m for m in marks if abs(m[3] - x) < 0.9 * pitches[m[0]] and apart(m)]
        chain = [m for m in column if m[2] == 1 and len(rows[m[0]]) > m[1] + 1 or any(q[0] == m[0] + d and q[2] == m[2] + d for q in column for d in (-1, 1))]
        if chain and min(m[2] for m in chain) != 1 and min(chain)[0] > 0:
            continue
        if len(chain) > len(best):
            best = chain
    if len(best) == 1:  # one numbered line: a run mark stands before it, or a cell number
        i, j, _, _ = best[0]
        if not any(GUTTER.match(c[4].strip()) or c[4].strip() in ("[", "]", "()") for c in rows[i][:j]) and not (j == 0 and len(rows) > 1 and len(rows[i]) > 1 and rows[i][1][0] - rows[i][0][2] > 1.4 * pitches[i]):
            best = []
    return {m[0]: (m[1], m[2], m[3]) for m in best}


def noted(img):
    """Did someone lay colored notes or arrows over the program?"""
    hi, lo = img.max(axis=2).astype(int), img.min(axis=2).astype(int)
    full = ((hi - lo > 110) & (hi > 150)).astype(np.uint8)
    k = max(5, round(0.006 * max(img.shape[:2])))
    n, _, st, _ = cv2.connectedComponentsWithStats(cv2.morphologyEx(full, cv2.MORPH_OPEN, np.ones((k, k), np.uint8)))
    return any(bw > 1.8 * bh and bh > 2.2 * k and a > 0.4 * bw * bh for _x, _y, bw, bh, a in st[1:])


def parse(img):
    """(kind, blocks) of one picture; the places are in its pixels."""
    if noted(img):
        return ("photo" if colors(img) < 0.5 else "screen"), []
    parts = panels(img)
    if len(parts) > 1:
        out = []
        for x0, y0, x1, y1 in parts:
            kind, blocks = parse_one(img[y0:y1, x0:x1].copy())
            if kind in ("screen", "photo"):
                return "screen", out + blocks
            for b in blocks:
                b["box"] = [b["box"][0] + x0, b["box"][1] + y0, b["box"][2] + x0, b["box"][3] + y0]
                b["lines"] = [[q[0] + x0, q[1] + y0, q[2], q[3]] for q in b["lines"]]
            out += blocks
        if out:
            return "code", out
    return parse_one(img)


def parse_one(img, zoom=1, ink=None, force=False):
    h, w = img.shape[:2]
    if h < 14 or w < 14:
        return "mark", []
    items = cells(img)
    if ink is None:
        ink = ink_of(img)
    if zoom == 1 and items and max(h, w) < 1700 and np.median([c[3] - c[1] for c in items]) < 24:  # small print: twice as large
        sharp = cv2.resize(ink.astype(np.uint8), None, fx=2, fy=2, interpolation=cv2.INTER_NEAREST) > 0
        kind, blocks = parse_one(cv2.resize(img, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC), 2, sharp, force)
        for b in blocks:
            b["box"] = [v / 2 for v in b["box"]]
            b["lines"] = [[q[0] / 2, q[1] / 2, q[2] / 2, q[3]] for q in b["lines"]]
        return kind, blocks
    letters = sum(len(c[4].replace(" ", "")) for c in items)
    if not any(re.search(r"[0-9A-Za-z가-힣]", c[4]) and c[4].strip() not in ("0", "O", "o") for c in items):
        return ("photo" if colors(img) < 0.75 and h * w > 20000 else "mark" if h * w < 40000 else "screen"), []
    usual = float(np.median([c[3] - c[1] for c in items])) if items else 0
    items = [c for c in items if c[3] - c[1] >= 0.45 * usual or len(c[4].strip()) > 2]  # quotes and commas: dropped() finds them
    items = [c for c in items if c[3] - c[1] >= 0.64 * usual or not re.fullmatch(r"[\W_1Il!|ij]+", c[4])]
    items += missed(img, ink, items)
    rest = ink.copy()  # what is no letter: the lines of a drawing
    for c in items:
        rest[max(0, int(c[1]) - 3):int(c[3]) + 4, max(0, int(c[0]) - 3):int(c[2]) + 4] = False
    tall = float(np.median([c[3] - c[1] for c in items]))
    n, cc, st, _ = cv2.connectedComponentsWithStats(rest.astype(np.uint8), connectivity=8)
    lines = 0  # rules between cells, and frames around the text
    strokes = []
    ink = ink.copy()
    for k, (x, y, bw, bh, a) in enumerate(st[1:], 1):
        held = any(x < (c[0] + c[2]) / 2 < x + bw and y < (c[1] + c[3]) / 2 < y + bh for c in items)
        if min(bw, bh) < 0.3 * tall or held and a < 0.3 * bw * bh:
            lines += a
            if max(bw, bh) > 2.5 * tall:
                ink[y:y + bh, x:x + bw][cc[y:y + bh, x:x + bw] == k] = False
        elif max(bw, bh) > 2.6 * tall and min(bw, bh) > 0.9 * tall:
            strokes.append((bw, bh))
    drawn = float((rest.sum() - lines) / max(1, ink.sum()))
    if os.environ.get("SNIPS_DEBUG"):
        print([" ".join(c[4] for c in r) for r in rows_of(items)][:8])
        print("drawn", round(drawn, 2), "strokes", len(strokes), "tall", tall)
    if (drawn > 0.45 or drawn > 0.22 and strokes) and not force:
        return ("photo" if colors(img) < 0.6 else "screen"), []
    rows = [[exact(c, ink) for q in r for c in split_number(q)] for r in rows_of(items)]
    rows = [r for r in rows if not all(GUTTER.match(c[4].strip()) and not c[4].strip().isdigit() for c in r)] or rows
    fits = fit_rows(ink, rows)
    pitches, starts = [f[0] for f in fits], [f[1] for f in fits]
    long = [f for f in fits if f[3] >= 6]
    total = sum(f[3] for f in long)
    even = sum(f[3] for f in long if f[2] < (0.55 if f[0] > 9 * zoom else 0.76))  # small letters touch each other
    korean = sum(len(HANGUL.findall(c[4])) for c in items)
    if os.environ.get("SNIPS_DEBUG"):
        print("rows", sorted({(round(f[0], 2), round(f[2], 2)) for f in fits}), "even", even, total, "colors", round(colors(img), 2), "korean", korean, letters)
    said = [" ".join(c[4] for c in r) for r in rows]
    python = not korean and any(re.search(r"[=(\[]|\w [-+*/%<>]{1,2} \w", v) for v in said) and all(whole_line(re.sub(r"^\d+ ", "", v)) for v in said)
    if force or python and colors(img) > 0.8 or re.search("[#\"']", "".join(said)) and compiles("\n".join(said)):
        pass
    elif not any(re.search(r"\w\(|\w ?= ?\S|^(?:for|if|while|import|from|def|class)\b.*", v) and whole_line(re.sub(r"^\d+ ", "", v)) for v in said) and sum(len(HANGUL.findall(re.sub(r"#.*|\"[^\"]*\"|'[^']*'", "", v))) for v in said) > 0.25 * letters:
        return ("photo" if colors(img) < 0.6 else "screen"), []  # Korean words, and no line of Python: a table or a drawing
    elif total and even < 0.6 * total or not total and colors(img) < (0.8 if korean > 0.5 * letters else 0.9):
        return ("photo" if colors(img) < 0.6 else "screen"), []
    number = line_numbers(rows, pitches)
    for i in range(1, len(rows)):  # the next number, read in one piece with its line
        if i in number or i - 1 not in number:
            continue
        _, v, x = number[i - 1]
        c, digits = rows[i][0], str(v + 1)
        if c[4].startswith(digits) and len(c[4]) > len(digits) and not c[4][len(digits)].isdigit() and abs(c[6][len(digits) - 1] + 0.5 * pitches[i] - x) < 1.6 * pitches[i]:
            b = next((k for k in range(len(digits), len(c[4])) if c[4][k] != " "), None)
            if b is not None and c[6][b] - c[6][len(digits) - 1] > 1.25 * pitches[i]:
                cut_at = c[6][b] - 0.5 * pitches[i]
                rows[i][0:1] = [[c[0], c[1], x, c[3], digits, c[5], c[6][:len(digits)]], [cut_at, c[1], c[2], c[3], c[4][b:], c[5], c[6][b:]]]
                number[i] = (0, v + 1, x)
    edge = max((m[2] for m in number.values()), default=None)
    wide = float(np.median([pitches[i] for i in number])) if number else 0
    kept = []  # [whether the row has a number, whether an output starts here, its pieces]
    for i, r in enumerate(rows):
        starts_here = False
        if i in number:
            r = r[number[i][0] + 1:]
        elif edge is not None:  # an output under numbered code: what stands far left of the numbers is no output
            n = len(r)
            r = [c for c in r if c[0] > edge - 8.2 * wide and c[2] > edge - 6 * wide]
            starts_here = len(r) < n
        while r and GUTTER.match(r[0][4].strip()) and (len(r) == 1 and edge is not None or len(r) > 1 and r[1][0] - r[0][2] > 0.7 * pitches[i]):
            starts_here = starts_here or r[0][4].strip() == "→"
            r = r[1:]
        if r and i not in number and edge is not None and len(r[0][4]) > 2 and re.match(r"\S{1,2} +\S", r[0][4]):  # the arrow before an output, read in one piece with it
            c = r[0]
            b = next(k for k in range(1, len(c[4])) if c[4][k - 1] == " " and c[4][k] != " ")
            if c[6][b] - c[6][0] > 1.8 * pitches[i] and c[6][0] < edge - 4.9 * wide and not c[4][0].isdigit():
                r = [[c[6][b] - 0.5 * pitches[i], c[1], c[2], c[3], c[4][b:], c[5], c[6][b:]], *r[1:]]
                starts_here = True
        kept.append([i in number, starts_here, r])
    for i, (isnum, _, r) in enumerate(kept):  # the arrow before an output, read as a letter
        below = [q[2] for q in kept[i + 1:i + 4] if q[2] and not q[0]]
        if not isnum and edge is not None and (i == 0 or kept[i - 1][0]) and len(r) > 1 and len(r[0][4].strip()) <= 2 and r[1][6][0] - r[0][6][-1] > 1.3 * pitches[i] and r[0][6][0] < edge - 4.9 * wide and (not below or r[0][2] < below[0][0][0]):
            kept[i][1:] = [True, r[1:]]
    for i, k in enumerate(kept):
        if k[2]:
            limit = number[i][2] + 0.6 * pitches[i] if i in number else 0 if edge is None and not any(GUTTER.match(c[4].strip()) for c in rows[i][:1]) else k[2][0][0]
            k[2] = [exact(c, ink) for c in whole(img, ink, k[2], limit)]
    blocks: list = []
    for i, ((isnum, starts_here, r), full) in enumerate(zip(kept, rows)):
        y0, y1 = min(c[1] for c in full), max(c[3] for c in full)
        if not r:
            if isnum and blocks:
                blocks[-1]["rows"].append((None, y0, y1, pitches[i], starts[i]))  # an empty line of code
            continue
        g = ground(img, (r[0][0] - 0.5 * pitches[i], y0, max(c[2] for c in r) + 2 * pitches[i], y1))
        tone = "dark" if sum(g) < 330 else "white" if min(g) > 251 else "gray"
        kind = "code" if isnum or tone == "gray" and edge is None else "out"
        last = blocks[-1] if blocks else None
        if tone == "dark":
            tone = f"dark {sum(g) // 3}" if not last or not last["tone"].startswith("dark") or abs(int(last["tone"][5:]) - sum(g) // 3) > 6 else last["tone"]
        gap = y0 - last["rows"][-1][2] if last else 0
        fresh = isnum and number[i][1] == 1 and last and last["num"]
        if last and last["kind"] == kind and last["tone"] == tone and not starts_here and not fresh and gap < 2.6 * (y1 - y0) and (kind == "out" or isnum == last["num"]):
            last["rows"].append((r, y0, y1, pitches[i], starts[i]))
        else:
            blocks.append({"kind": kind, "tone": tone, "num": isnum, "rows": [(r, y0, y1, pitches[i], starts[i])]})
    out = [settle(b, ink) for b in blocks]
    for b, q in zip(blocks, out):
        if b["tone"].startswith("dark") and not b["num"] and pythonic([v[3] for v in q["lines"]]):
            q["kind"] = "code"
    return "code", out


def pythonic(lines):
    """Do these lines look like a program (and not like what one prints)?"""
    lines = [v for v in lines if v.strip()]
    form = [bool(re.search(r"\w\(.*\)|\w ?[-+*/]?= ?\S|^\s*(?:for|if|elif|while|with|def|class)\b.*:|^\s*(?:else|try|finally|except\b.*):|^\s*(?:import|from|return|print|del|break|continue|pass)\b|^\s*#", v)) for v in lines]
    return bool(lines) and sum(form) >= 0.5 * len(lines) and sum(map(whole_line, lines)) >= 0.6 * len(lines) and not re.match(r"\s*(?:Traceback|\w+Error)", lines[0])


def settle(b, ink):
    """One block of rows as {"kind", "box", "lines"}: the rows start from one origin."""
    letters = lambda q: sum(ch.isascii() and ch != " " for c in q[0] or () for ch in c[4])
    guide = max(b["rows"], key=letters)
    near = [q for q in b["rows"] if q[0] and abs(q[3] - guide[3]) < 0.3 * guide[3]]
    again = lattice(ink, [latin(q[0]) for q in near], guide[3], [p for q in near for p in middles(q[0])]) if letters(guide) >= 3 else None
    pitch, at = again[:2] if again else guide[3:5]
    b["rows"] = [(*q[:3], pitch, at) for q in b["rows"]]
    real = [q for q in b["rows"] if q[0]]
    first = lambda q: (q[0][0][6][0] - q[4]) / q[3] - (WIDE / 2 if HANGUL.match(q[0][0][4][0]) else 0.5)
    x = min(q[4] + round(first(q)) * q[3] for q in real)
    lines, last = [], None
    steps = [q[1] - p[1] for p, q in zip(b["rows"], b["rows"][1:])]
    step = float(np.median(steps)) if steps else 0
    for r, y0, y1, own, start in b["rows"]:
        if last is not None and step and not b["num"]:
            for _ in range(max(0, round((y0 - last) / step) - 1)):
                lines.append([round(x, 1), round(last + step, 1), round(pitch / 0.6, 1), ""])
        band = ink[max(0, int(y0)):max(1, int(y1))]
        lines.append([round(x, 1), round(y1, 1), round(pitch / 0.6, 1), setting(r, own, start, band, round((x - start) / own)) if r else ""])
        last = y0
    if any(q[3].startswith("|") for q in lines) and all(q[3][:1] in "| " for q in lines):  # the edge of the cell
        x += pitch
        lines = [[q[0] + pitch, q[1], q[2], q[3][1:]] for q in lines]
    for q in lines:
        q[3] = tidy(q[3], b["kind"] == "code")
    box = [round(x, 1), round(min(q[1] for q in b["rows"]), 1), round(max(c[2] for r, *_ in real for c in r), 1), round(max(q[2] for q in b["rows"]), 1)]
    return {"kind": b["kind"], "box": box, "lines": lines}


# No Korean word looks like these: what the recognizer makes of two syllables, and the word on the slides.
MISREADS = {"슷자": "숫자", "시권스": "시퀀스", "알파벤": "알파벳", "파이쩐": "파이썬", "함소": "함수", "리스토": "리스트", "튜풀": "튜플"}
MISREAD = re.compile("|".join(MISREADS))


def tidy(line, code):
    """What a line cannot be, put right: O for 0 inside a number, and in Python l for 1 as a name, half a pair of quotes."""
    line = re.sub(r"[#₩W](?=[nt](?![a-z]))|(?<=[.!?,])[#₩W](?=[nt])|₩", r"\\", line) if re.search(r"[\"']", line) else line.replace("₩", "\\")  # Korean faces show \ as a won sign
    line = line.replace("′", "'").replace("∗", "*")
    line = MISREAD.sub(lambda m: MISREADS[m[0]], line)
    line = re.sub(r"(?<=[\"']\)) \.(?=[a-z]+\()", ".", line)  # ") .split() after a wide blank inside the quotes
    line = re.sub(r"f아r|f아(?= ?[r문])|fo(?= ?문)", "for", line)  # for beside Korean words
    line = re.sub(r"(?<=[가-힣]) (?=['\"](?:[\]),:}]|$))|(?<=[\[(,:{ ]['\"]) (?=[가-힣])|(?<=\w)(?<!\d) (?=['\"]\])", "", line)  # '사과 ' is '사과'
    line = re.sub(r"(?<=_)[COSUVWXZ](?=[a-z]|\b)", lambda m: m[0].lower(), line)
    if ",  " in line and not re.search(r", ?(?=\S)", line) and "'" not in line:  # small print: every blank came out as two
        line = re.sub(r"(?<=[,=])  (?=\S)", " ", line)
    line = re.sub(r"(?<![\w.])[O°](?=[bxo][0-9A-Fa-f]+\b)|(?<![\w.])[oO](?=\.\d)", "0", line)
    line = re.sub(r"(?<=\d)[oO](?=[\d.])|(?<=\d\.)[oO](?=\d|\b)|(?<=\d)[oO](?=\d)", "0", line)
    if not code:
        return line
    if re.fullmatch(r"\s*[\"'I|l]{3}\s*", line) and re.search("[\"']", line):
        return re.match(r"\s*", line)[0] + ("\'\'\'" if line.count("'") > line.count('"') else '\"\"\"')
    line = re.sub(r"(?<![\w.])1(?=ist\b|en\b|ambda\b|ower\b|og\b)", "l", line)
    line = re.sub(r"(?<=[(\[,])( ?)[oO](?=[)\],:])", r"\g<1>0", line)
    line = re.sub(r"^(\s*[\w.\[\]]+)(?: ([-+*/%]?=)(?=[^\s=])|(?<=\w)([-+*/%]?=) )", lambda m: f"{m[1]} {m[2] or m[3]} ", line)  # a blank on both sides or on none
    if re.match(r"\|(?=[A-Za-z_])", line):  # the cursor
        line = line[1:]
    if whole_line(line):
        return line
    for a, b in (("]", "["), ("[", "]"), (")", "("), ("(", ")"), ("}", "{")):  # a bracket that was read twice
        if line.count(a) == line.count(b) + 1 and a * 2 in line:
            for m in re.finditer(re.escape(a * 2), line):
                new = line[:m.start()] + line[m.start() + 1:]
                if whole_line(new): return new
    tries = [re.sub(r"(?<![\w.])1(?=\s*(?:[-+*/%]?=(?!=)|[\[.]))|(?<=[(, ])1(?=\))", "l", line), re.sub(r"(?<![\w])[oO](?![\w])", "0", line)]
    tries += [line.rstrip("|I "), re.sub(r"(?<![\w])[oO](?![\w])", "0", tries[0]), line + "'", line + '"', line + ")", line + "')", line + '")']
    return next((v for v in tries if v != line and whole_line(v)), line)


def whole_line(line):
    """Does the line parse by itself (a head like `for x in y:` with a body)?"""
    s = re.sub(r"\s*//\s.*", "", line).strip() if "#" not in line else line.strip()  # some slides write their comments with //
    s = re.sub(r"^(?:>>>|\.\.\.) ?", "", s)
    if not s:
        return True
    if re.match(r"(?:elif|else|except|finally)\b", s):
        s = ("if x:\n pass\n" if s.startswith(("elif", "else")) else "try:\n pass\n") + s
    for v in (s, s + "\n pass"):
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                ast.parse(v)
            return True
        except (SyntaxError, ValueError):
            pass
    return False


# ---------------------------------------------------------------- the pictures of a page
def job(a):
    path, n = a
    page = pdfium.PdfDocument(path)[n - 1]
    W, H = page.get_size()
    out = []
    for q in objects.objects(page):
        if q.kind != "image":
            continue
        x0, y0, x1, y1 = max(0, q.x0), max(0, q.y0), min(W, q.x1), min(H, q.y1)
        if x1 - x0 < 6 or y1 - y0 < 6:
            continue
        l, t, r, b = q.full
        img = np.asarray(pdfium.PdfImage(q.raw, page=page, pdf=page.pdf).get_bitmap().to_pil().convert("RGB"))
        if abs(q.m[1]) > 0.01 * abs(q.m[0]):  # turned: the picture as the page shows it
            s = max(1.0, img.shape[1] / max(r - l, b - t))
            img = np.asarray(page.render(scale=s).to_pil().convert("RGB"))[round(max(0, t) * s):round(b * s), round(max(0, l) * s):round(r * s)]
            l, t = max(0, l), max(0, t)
        else:
            if q.m[0] < 0: img = img[:, ::-1]
            if q.m[3] < 0: img = img[::-1]
        kx, ky = img.shape[1] / (r - l), img.shape[0] / (b - t)
        part = img[max(0, round((y0 - t) * ky)):round((y1 - t) * ky), max(0, round((x0 - l) * kx)):round((x1 - l) * kx)]
        if min(part.shape[:2]) < 6:
            continue
        if not objects.bare(part, page, (x0, y0, x1, y1)):
            part = objects.alone(path, n, q.z, (x0, y0, x1, y1), min(kx * max(1, math.ceil(1.9 / kx)), 4200 / max(W, H)))
            kx, ky = part.shape[1] / (x1 - x0), part.shape[0] / (y1 - y0)
        kind, blocks = parse(part.copy())
        if kind == "screen" and not blocks and (n, len(out)) in FORCED:
            kind, blocks = parse_one(part.copy(), force=True)
        for v in blocks:
            v["box"] = [round(x0 + v["box"][0] / kx, 1), round(y0 + v["box"][1] / ky, 1), round(x0 + v["box"][2] / kx, 1), round(y0 + v["box"][3] / ky, 1)]
            v["lines"] = [[round(x0 + x / kx, 1), round(y0 + y / ky, 1), round(fs / kx, 1), text] for x, y, fs, text in v["lines"]]
        out.append({"box": [round(v, 1) for v in (x0, y0, x1, y1)], "kind": kind, "blocks": blocks})
    return n, out


def columns(text):
    return sum(WIDE if ord(ch) > 0x2E80 else 1 for ch in text)


@functools.lru_cache(maxsize=1)
def vocabulary():
    """The words of Python's own documentation, for letters that look alike."""
    words: set = set(keyword.kwlist)
    for name in ("builtins functools itertools collections random os sys math re json datetime time string copy statistics glob shutil argparse urllib.request "
                 "smtplib email.mime.text email.mime.multipart csv pickle pathlib unittest abc types enum decimal fractions zlib timeit").split():
        m = importlib.import_module(name)
        for o in [m] + [getattr(m, k) for k in dir(m) if not k.startswith("_")]:
            words |= set(re.findall(r"[A-Za-z]{3,}", str(getattr(o, "__doc__", "") or "")))
            if isinstance(o, type):
                words |= {w for k in dir(o) for w in re.findall(r"[A-Za-z]{3,}", k)} | {w for k in vars(o).values() for w in re.findall(r"[A-Za-z]{3,}", str(getattr(k, "__doc__", "") or ""))}
        words |= {w for k in dir(m) for w in re.findall(r"[A-Za-z]{3,}", k)}
    return words | {w.lower() for w in words} | set("python pandas numpy matplotlib colab jupyter anaconda pytorch tensorflow github folder install library libraries module apple banana hello world".split())


def spell(line):
    """buiItins is builtins and Iist is list: a word that Python's documentation does not know, but for one letter that looks alike."""
    def one(m):
        w = m[0]
        if w in vocabulary() or w.lower() in vocabulary() or not re.search(r"[Il1|0OT]", w):
            return w
        found = set()
        if w[0] == "T" and "l" + w[1:] in vocabulary():
            return "l" + w[1:]
        tries = [w]
        for _ in range(2):
            tries = [v[:i] + c + v[i + 1:] for v in tries for i, ch in enumerate(v) for c in ({"I": "l1", "l": "I1", "1": "lI", "0": "oO", "O": "o0"}.get(ch, ""))]
            found = {v for v in tries if v in vocabulary()}
            if found:
                break
        return found.pop() if len(found) == 1 else w
    return re.sub(r"(?<![\\\w])[A-Za-z01]{4,}(?![\w])", one, line)


def by_hand(pages, deck):
    """Apply ../read/<deck>.hand.tsv."""
    f = OUT / f"{deck}.hand.tsv"
    rows = [q.split("\t") for q in f.read_text(encoding="utf-8").splitlines() if q.strip() and not q.startswith("#")] if f.exists() else []
    bad = []
    for r in rows:
        page = next((p for p in pages if p["n"] == int(r[0])), None)
        if page is None:
            continue
        if re.fullmatch(r"#\d+", r[1]):
            k = int(r[1][1:])
            if k >= len(page["pictures"]):
                bad.append(r)
                continue
            q = page["pictures"][k]
            if r[2] == "blocks":
                x0, y0, x1, y1 = q["box"]
                q["kind"], q["blocks"] = "code", []
                for part in r[3].split("§"):
                    head, _, body = part.partition(":")
                    kind, _, box = head.partition("@")
                    a, b, c, d = (float(v) / 100 for v in box.split(","))
                    a, b, c, d = x0 + a * (x1 - x0), y0 + b * (y1 - y0), x0 + c * (x1 - x0), y0 + d * (y1 - y0)
                    lines = body.split("¶")
                    step = (d - b) / len(lines)
                    size = min(0.72 * step if len(lines) > 1 else 0.95 * step, (c - a) / max(1, max(columns(v) for v in lines)) / 0.6)
                    step = min(step, 1.7 * size)  # the lines stand close together, from the top of the box
                    q["blocks"].append({"kind": kind, "box": [round(v, 1) for v in (a, b, c, d)], "lines": [[round(a, 1), round(b + (i + 0.9) * step, 1), round(size, 1), v] for i, v in enumerate(lines)]})
                continue
            if r[2] == "flat":  # parts of the picture that are photos: percent of the picture, as x0,y0,x1,y1;x0,...
                q["flat"] = [[float(v) for v in part.split(",")] for part in r[3].split(";")]
                continue
            q["kind"] = r[2]
            if r[2] != "code": q["blocks"] = []
            if len(r) > 3 and r[3]: q["say"] = r[3]
            continue
        if r[1][:2] == "@ ":  # a word in the drawings of the page, or nothing in its place
            page.setdefault("words", {})[r[1][2:].strip()] = r[2] if len(r) > 2 else ""
            continue
        if r[1] == "note":  # what a run of the code, or the page itself, shows to be otherwise
            page.setdefault("notes", []).append(r[2])
            continue
        if r[1] in ("drop", "bare"):  # drop: everything the page draws or writes there stays out; bare: only its arrows and frames. Percent of the page
            page[r[1]] = [[float(v) for v in part.split(",")] for part in r[2].split(";")]
            continue
        how = r[1][0] if r[1][:2] in ("+ ", "- ") else ""
        old = (r[1][2:] if how else r[1]).strip()
        hits = [(b, i) for q in page["pictures"] for b in q["blocks"] for i, v in enumerate(b["lines"]) if v[3].strip() == old]
        if not hits:
            bad.append(r)
            continue
        for b, i in hits[:1] if how == "+" else hits:
            v = b["lines"][i]
            if how == "-":
                v[3] = None
                continue
            new = r[2][1:] if r[2].startswith("|") else (v[3][:len(v[3]) - len(v[3].lstrip())] + r[2])
            if how == "+":
                below = b["lines"][i + 1][1] if i + 1 < len(b["lines"]) else v[1] + 1.4 * v[2]
                b["lines"].insert(i + 1, [v[0], round((v[1] + below) / 2, 1), v[2], new])
            else:
                v[3] = new
        for q in page["pictures"]:
            for b in q["blocks"]:
                b["lines"] = [v for v in b["lines"] if v[3] is not None]
            q["blocks"] = [b for b in q["blocks"] if b["lines"]]
    for r in bad:
        print(f"{deck}.hand.tsv: no such line or picture on page {r[0]}: {r[1:]}")
    return len(rows), len(bad)


KNOWN = {w for w in list(keyword.kwlist) + dir(builtins) + dir(str) + dir(list) + dir(dict) + dir(set) + dir(int) if w.islower()}


def small_words(line):
    """inpUt is input: small print hides whether an o, u or x is a capital."""
    return re.sub(r"(?<![\w'\"])[A-Za-z_]+(?![\w'\"])", lambda m: m[0].lower() if m[0] not in KNOWN and m[0].lower() in KNOWN and re.search(r"[a-z]", m[0]) and re.search(r"[COSUVWXZ]", m[0]) and not re.search(r"[ABD-NP-RTY]", m[0]) else m[0], line)


# Given names and account names that stay out of the pages, by the SHA-256 of their small letters: what stands in their place.
GIVEN = {
    "40e0e71f5e94bdda9e0450e3682bd649857a29758948ecc19c368fb02e917577": "jimin",
    "fbd075c9e9b2bf8de8c3f22cc14ac1d3bc6ec47c03153232eb6e7b34ed2fdaff": "길동",
    "30b1748b3bf2aee6e5cd59c220f6f14b1f8161f6490e110c4728020ce9296bf1": "gildong",
    "efd0491041de473b1556953debe921d9b26313bfe980253f604e6c5a2796d125": "user",
    "6c9ce30754c0b05f83ee3151cecc9cadacc382addf931e8d306024cf828bd787": "user",
    "77a3ef4adbb804362c9f33802584e338398c21d0ad0bddbcd50ce648ba276f16": "user",
    "3c532897b8807e6a9d773a481356832dc12a96c1194a923840c5fd05b5a7e713": "user",
    "9296aba97442ffd3e4361ea53ea999f4529a7b84fde81052e81950784e31ab6a": "user",
    "69189ee30144353b315c60da1f06a715a877143123e45be20e52617084de5f5b": "user",
    "4cdb57e5414b572bc165feb25e80c776054d34fed70fd934bb795142ba3aeaf7": "user",
}


@functools.lru_cache(maxsize=None)
def given(word):
    return GIVEN.get(hashlib.sha256(word.encode()).hexdigest())


def neutral(text):
    """The text without private names: a full name goes as in the other decks, a given name in an example becomes another one."""
    import gen_data
    text = gen_data.redact(text)[0]
    text = re.sub(r"(colab\.research\.google\.com/drive/)\S+", r"\1…", text)  # which notebook it is stays with its owner
    out, k = "", 0
    while k < len(text):
        m = re.match(r"[A-Za-z]{4,}", text[k:]) if k == 0 or not text[k - 1].isalpha() or not text[k - 1].isascii() else None
        if m and given(m[0].lower()):
            new = given(m[0].lower())
            out += new.upper() if m[0].isupper() else new.capitalize() if m[0][0].isupper() else new
            k += len(m[0])
        elif HANGUL.match(text[k]) and given(text[k:k + 2]):
            out += given(text[k:k + 2])
            k += 2
        else:
            out += m[0] if m else text[k]
            k += len(m[0]) if m else 1
    return out


def listing(lines):
    """What dir() prints, one name to a line: the quotes and the four underscores of every name are known."""
    names = [re.sub(r"[^\w]", "", v[3]) for v in lines]
    public = {k for c in (str, list, dict, set, frozenset, int, float, tuple) for k in dir(c) if not k.startswith("_")}
    if len(lines) < 6 or sum(bool(re.fullmatch(r"\s*\[? ?['\"]?[\w. ]+['\"]?\s*[,.]?\s*\]?", v[3])) for v in lines) < 0.8 * len(lines) or sum("_" in n for n in names) < 4:
        return 0
    n = 0
    for k, (v, name) in enumerate(zip(lines, names)):
        core = re.sub("_+", "_", name.strip("_"))
        if not core: continue
        low = core.lower()
        if low not in NAMES and "l" + low[1:] in NAMES: low = "l" + low[1:]
        if low not in NAMES and re.sub(r"^[a-z]{1,2}_", "", low) in NAMES: low = re.sub(r"^[a-z]{1,2}_", "", low)
        if name != core or low in NAMES and low not in public:
            name = f"__{low}__"
        new = ("[" if k == 0 and "[" in v[3] else " ") + f"'{name}'" + ("]" if "]" in v[3] else ",")
        n += new != v[3]
        v[3] = new
    return n


def furniture(pages):
    """What the notebook draws around its code and was read with it: a line number, the arrow before an output, the run button."""
    for p in pages:
        for q in p["pictures"]:
            for b in q["blocks"]:
                if b["kind"] == "out": listing(b["lines"])
                v = b["lines"][0]
                m = re.match(r"(?=[^A-Za-z]*$|[^A-Za-z]*[\[O0Q◎⊙✓V])(?:[O0Q◎⊙✓V]|\d+초?|\[ ?\d* ?\]|\s)*\s1 {1,4}(?=\S)", v[3]) if b["kind"] == "code" else re.match(r"(?:M|\\|→|글|E|H|ㅋ|-+>) {1,4}(?=[\w\[('\"<{-])", v[3])
                if m and len(v[3]) > len(m[0]):
                    v[0] += len(m[0]) * 0.6 * v[2]
                    v[3] = v[3][len(m[0]):]
                elif b["kind"] == "code" and (m := re.match(r"→ {1,6}(?=\S)", v[3])):  # the arrow of a cell that has run
                    v[3] = " " * len(m[0]) + v[3][len(m[0]):]
                apart = r"(?<![가-힣])[가-힣](?: [가-힣]){%s,}(?![가-힣])"  # a blank after every syllable is none
                if any(re.search(apart % 4, v[3]) for v in b["lines"]):
                    for v in b["lines"]:
                        v[3] = re.sub(apart % 1, lambda m: m[0].replace(" ", ""), v[3])
            k = 0
            while k + 1 < len(q["blocks"]):  # a numbered line that was taken for output
                a, b = q["blocks"][k:k + 2]
                m = re.match(r"\s*(\d{1,2}) {1,4}(?=[^\s\d.,:)])", b["lines"][0][3]) if a["kind"] == "code" and b["kind"] == "out" else None
                if m and int(m[1]) == len(a["lines"]) + 1:
                    v = b["lines"].pop(0)
                    a["lines"].append([a["lines"][0][0], v[1], v[2], v[3][len(m[0]):]])
                    a["box"][3] = max(a["box"][3], round(v[1] + 0.2 * v[2], 1))
                    if not b["lines"]: q["blocks"].pop(k + 1)
                    continue
                k += 1


def small_letters(pages):
    """fUnction, adjacenCy and Word_Count: c, o, s, u, v, w, x and z look alike as capitals. A word with one of them inside is
    the word in small letters where the deck or Python's documentation has that word, and in a name with a low line."""
    seen = collections.Counter(w for p in pages for q in p["pictures"] for b in q["blocks"] for v in b["lines"] for w in re.findall(r"[A-Za-z_]+", v[3]))

    def one(m, code):
        w = m[0]
        inner = re.findall(r"(?<=[a-z_])[A-Z]", w)
        if not inner or not set(inner) <= set("COSUVWXZKP") or not re.search(r"[a-z]", w):
            return w
        low = re.sub(r"(?<=[a-z_])[COSUVWXZKP]", lambda k: k[0].lower(), w)
        return low if code and "_" in w.strip("_") or seen[low] or low in vocabulary() else w

    for p in pages:
        for q in p["pictures"]:
            for b in q["blocks"]:
                for v in b["lines"]:
                    v[3] = re.sub(r"(?<![\\\w])[A-Za-z_]{3,}(?!\w)", lambda m: one(m, b["kind"] == "code"), v[3])


def number_names(pages):
    """personl beside person2 is person1, and in a block whose list is called l, sorted(1) is sorted(l): the letter and the
    digit look alike in these faces."""
    n = 0
    for p in pages:
        blocks = [b for q in p["pictures"] for b in q["blocks"]]
        slashes = sum("// " in v[3] for b in blocks for v in b["lines"]) > 2
        for b in blocks:
            for v in b["lines"]:
                new = tidy(v[3], b["kind"] == "code")
                if slashes: new = re.sub(r"(?<=\s)[7/]/ (?=\S)", "// ", new)
                new = re.sub(r"^(\s*)[vV˅](?=(?:class|def|for|while|if|with) )", r"\1 ", new)  # the arrow that folds a block
                new = spell(new)
                n += new != v[3]
                v[3] = new
        for b in blocks:
            lead = min((len(v[3]) - len(v[3].lstrip()) for v in b["lines"] if v[3].strip()), default=0)
            if lead:
                for v in b["lines"]:
                    v[0], v[3] = round(v[0] + lead * 0.6 * v[2], 1), v[3][lead:]
        letters = [w for b in blocks if b["kind"] == "code" for v in b["lines"] for w in re.findall(r"(?<![\w.'\"])[A-Za-z](?![\w'\"])", v[3])]
        for b in blocks:
            for v in b["lines"]:
                new = small_words(v[3]) if b["kind"] == "code" else v[3]
                if b["kind"] == "code":  # x and X on one page are one name, as a rule the small one
                    new = re.sub(r"(?<![\w.'\"])([COSUVWXYZKP])(?![\w'\"])", lambda m: m[1].lower() if letters.count(m[1].lower()) >= letters.count(m[1]) else m[1], new)
                n += new != v[3]
                v[3] = new
        for b in blocks:
            if b["kind"] == "code" and sum(bool(re.search(r"(?<![\w.])l(?![\w'\"])", v[3])) for v in b["lines"]) >= 2:
                for v in b["lines"]:
                    new = re.sub(r"\b(sorted|len|max|min|sum|join|reversed|set|tuple|enumerate|iter|list|print)\(1\)", r"\1(l)", v[3])
                    new = re.sub(r"\bdel 1\[", "del l[", new)
                    new = re.sub(r"^(\s*)1(?=\s*[-+*/]?=[^=]|\.|\[)", r"\1l", new)
                    n += new != v[3]
                    v[3] = new
        words = [w for b in blocks for v in b["lines"] for w in re.findall(r"[A-Za-z_]\w*", v[3])]
        odd = {w for w in words if re.search(r"[a-z][COSUVWXZ]|^[COSUVWXZ][a-z]", w) and not re.search(r"[ABD-NP-RTY]", w) and words.count(w.lower()) > words.count(w)}
        for b in blocks:  # teXt beside text
            for v in b["lines"]:
                new = re.sub(r"[A-Za-z_]\w*", lambda m: m[0].lower() if m[0] in odd else m[0], v[3]) if b["kind"] == "code" else v[3]
                n += new != v[3]
                v[3] = new
        names = {w for b in blocks for v in b["lines"] for w in re.findall(r"[A-Za-z_]\w*", v[3])}
        wrong = {w for w in names if re.search(r"[A-Za-z_]{2,}[lI]$", w) and any(w[:-1] + d in names for d in "1234567890")}
        for b in blocks:
            for v in b["lines"]:
                new = re.sub(r"[A-Za-z_]\w*", lambda m: m[0][:-1] + "1" if m[0] in wrong else m[0], v[3])
                n += new != v[3]
                v[3] = new
    return n


def compiles(text):
    """Is a block of code whole Python? Prompts, magics and shell lines are left out."""
    lines = [re.sub(r"^(>>>|\.\.\.) ?", "", q) for q in text.split("\n")]
    lines = ["pass" if re.match(r"\s*[%!?]", q) else q for q in lines]
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            ast.parse("\n".join(lines))
        return True
    except (SyntaxError, ValueError):
        return False


def main():
    import gen_data
    import redraw
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("deck")
    ap.add_argument("--pages")
    ap.add_argument("--jobs", type=int, default=os.cpu_count())
    ap.add_argument("--out", type=Path)
    ap.add_argument("--again", action="store_true")
    args = ap.parse_args()
    path = gen_data.deck_pdf(next(d for d in gen_data.DECKS if d["id"] == args.deck))
    total = len(pdfium.PdfDocument(path))
    t0 = time.time()
    pages = []
    table = OUT / f"{args.deck}.hand.tsv"
    if table.exists():
        FORCED.update((int(q.split("\t")[0]), int(q.split("\t")[1][1:])) for q in table.read_text(encoding="utf-8").splitlines() if re.match(r"\d+\t#\d+\tcode", q))
    out = args.out or OUT / f"{args.deck}.snips.json"
    raw = out.with_name(out.name.replace(".json", ".raw.json"))
    if args.again:
        pages = json.loads(raw.read_text(encoding="utf-8"))["pages"]
    else:
        with ProcessPoolExecutor(args.jobs) as pool:
            for n, pics in pool.map(job, [(str(path), n) for n in redraw.pages_of(args.pages, total)]):
                pages.append({"n": n, "pictures": pics})
        if args.pages and raw.exists():  # the other pages as they were
            new = {p["n"]: p for p in pages}
            pages = [new.pop(p["n"], p) for p in json.loads(raw.read_text(encoding="utf-8"))["pages"]]
            pages = sorted(pages + list(new.values()), key=lambda p: p["n"])
        raw.write_text(json.dumps({"id": args.deck, "pages": pages}, ensure_ascii=False, indent=0) + "\n", encoding="utf-8", newline="\n")
    furniture(pages)
    number_names(pages)
    small_letters(pages)
    for v in (v for p in pages for q in p["pictures"] for b in q["blocks"] for v in b["lines"]):
        v[3] = neutral(v[3])
    done = by_hand(pages, args.deck)
    out.write_text(json.dumps({"id": args.deck, "sha256": hashlib.sha256(path.read_bytes()).hexdigest(), "pages": pages}, ensure_ascii=False, indent=0) + "\n", encoding="utf-8", newline="\n")
    kinds: dict = {}
    good = bad = 0
    for p in pages:
        for q in p["pictures"]:
            kinds[q["kind"]] = kinds.get(q["kind"], 0) + 1
            for b in q["blocks"]:
                if b["kind"] == "code":
                    ok = compiles("\n".join(v[3] for v in b["lines"]))
                    good, bad = good + ok, bad + (not ok)
    print(f"{args.deck}: {len(pages)} pages, pictures {kinds}, code blocks {good} whole, {bad} not, {done[0]} rows by hand ({done[1]} without a place), {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
