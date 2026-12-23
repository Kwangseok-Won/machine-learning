"""Labels that a picture draws and the text layer does not name (axis marks, names inside charts): read by ocr.py and
turned into runs, so that a figure shows them as letters and the find of the viewer reads them. A label counts only when
two readings of different size agree and the recognizer is sure of every letter; anything else stays a traced shape.
fit() then holds the letters against their box; what an eye found wrong stands in ../read/labels.fix.tsv."""
from __future__ import annotations

import re

import cv2
import numpy as np

import ocr
import pagekit as pk
import textkit as tk

TOP = {"hangul": 0.80, "cap": 0.71, "low": 0.54, "tall": 0.75}
KOREAN = re.compile("[가-힣]")


def metrics(text):
    """How far a line of this text reaches over and under its baseline, in ems."""
    up = 0.0
    down = 0.0
    for ch in text:
        if KOREAN.match(ch):
            up, down = max(up, TOP["hangul"]), max(down, 0.09)
        elif ch in "gjpqy":
            up, down = max(up, TOP["low"]), max(down, 0.21)
        elif ch in "()[]{}|/\\_":
            up, down = max(up, 0.76 if ch != "_" else 0), max(down, 0.15)
        elif ch in "acemnorsuvwxz":
            up = max(up, TOP["low"])
        elif ch in "bdfhklit":
            up = max(up, TOP["tall"])
        elif ch in ",;":
            down = max(down, 0.13); up = max(up, 0.3)
        elif ch in "-−–~=+·.:→←×÷°":
            up = max(up, 0.45)
        else:
            up = max(up, TOP["cap"])
    return up or 0.7, down


def ink_box(crop, ground, letters_only=True):
    """The box of the letters in a crop. Rules, axes and ticks that run into the crop are no letters: pieces that reach
    from edge to edge, and thin pieces that hang on an edge."""
    d = np.abs(crop.astype(np.int16) - np.array(ground)).max(axis=2)
    m = (d > max(36, 0.35 * d.max())).astype(np.uint8)
    H, W = m.shape
    n, _cc, st, _ = cv2.connectedComponentsWithStats(m, connectivity=8)
    keep = []
    for x, y, w, h, a in st[1:]:
        edge = x == 0 or y == 0 or x + w == W or y + h == H
        if letters_only and edge and (h >= 0.96 * H or w >= 0.9 * W or min(w, h) <= 0.14 * H or a < 0.3 * w * h):
            continue
        if a >= 3:
            keep.append((x, y, x + w, y + h))
    if not keep:
        return None
    return min(k[0] for k in keep), min(k[1] for k in keep), max(k[2] for k in keep), max(k[3] for k in keep)


HIGH = dict(zip("0123456789-−", "⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁻"))
HAND: dict = {}  # {label as it was read: right} of the page at hand (../read/labels.fix.tsv); "" leaves it a traced shape
USED: set = set()  # what of it a label of the page was


def wide(ch):
    """The usual width of a letter, in ems."""
    if ord(ch) > 0x2E80: return 0.92
    if ch in "0123456789+=<>~×÷−±": return 0.59
    if ch in ".,:;'·|": return 0.28
    if ch in "ijlIrtf()[]/-": return 0.33
    if ch in "mwMW%—…": return 0.86
    return 0.26 if ch == " " else 0.66 if ch.isupper() else 0.55


def padded(crop, box):
    """The part of a crop around a box, with the white the recognizer likes."""
    pad = max(2, int(0.12 * (box[3] - box[1])))
    return crop[max(0, box[1] - pad):box[3] + pad, max(0, box[0] - pad):box[2] + pad]


def fit(crop, ground, ink, text, raw, pos):
    """[(text, box of its letters)]. The letters must fill their box: a box that is too tall holds the tick above a number as
    well; one that is too long, or that has a hole, holds several labels in a row, the sample of a legend, an arrow between two
    names, or a letter that was not read. Those are drawings, or labels of their own. What does not read the same in its new
    box is no label."""
    up, down = metrics(text)
    long, em = ink[2] - ink[0], (ink[3] - ink[1]) / (up + down)
    ratio = long / max(1.0, em * sum(map(wide, text)))
    letters = [(ch, x) for ch, x in zip(raw, pos) if ch != " "] if len(raw) == len(pos) else []
    apart = [x - y - 0.5 * em * (wide(ch) + wide(before)) > 0.8 * em for (before, y), (ch, x) in zip(letters, letters[1:])]
    if len(text) < 2 or 0.8 <= ratio <= 1.25 and not any(apart) or any(c in HIGH.values() for c in text):
        return [(text, ink)]
    d = np.abs(crop.astype(np.int16) - np.array(ground)).max(axis=2)
    m = d > max(36, 0.35 * d[ink[1]:ink[3], ink[0]:ink[2]].max())
    if ratio < 0.8:
        high = max(4, round((up + down) * long / (0.97 * sum(map(wide, text)))))
        rows = m[ink[1]:ink[3], ink[0]:ink[2]].sum(axis=1).astype(float)
        if high >= len(rows): return [(text, ink)]
        held = np.convolve(rows, np.ones(high), "valid")
        top = ink[1] + int(np.median(np.nonzero(held >= held.max() - 1e-6)[0]))
        some = np.nonzero(m[top:top + high, ink[0]:ink[2]].any(axis=1))[0]
        box = (ink[0], top + int(some[0]), ink[2], top + int(some[-1]) + 1)
        return [(text, box)] if ocr.read(padded(crop, box))[0].replace(" ", "") == text.replace(" ", "") else []
    if not letters: return [(text, ink)]
    groups = [[letters[0]]]
    for letter, far in zip(letters[1:], apart):
        if far: groups.append([])
        groups[-1].append(letter)
    cols = np.nonzero(m[ink[1]:ink[3], ink[0]:ink[2]].any(axis=0))[0] + ink[0]
    runs = [[cols[0], cols[0] + 1]]
    for x in cols[1:]:
        if x - runs[-1][1] <= 0.3 * em: runs[-1][1] = x + 1
        else: runs.append([x, x + 1])
    out = []
    for g in groups:
        a, b = g[0][1] - 0.5 * em * wide(g[0][0]), g[-1][1] + 0.5 * em * wide(g[-1][0])
        mine = [r for r in runs if min(r[1], b) - max(r[0], a) > 0.5 * min(r[1] - r[0], b - a) and r[0] > a - 0.6 * em and r[1] < b + 0.6 * em]
        said = "".join(ch for ch, _ in g)
        if not mine or not re.search(r"[0-9A-Za-z가-힣]", said): continue
        x0, x1 = int(mine[0][0]), int(mine[-1][1])
        if not (0.65 if len(said) > 1 else 0) <= (x1 - x0) / em / sum(map(wide, said)) <= 1.4: continue  # a drawing beside the letters
        some = np.nonzero(m[ink[1]:ink[3], x0:x1].any(axis=1))[0]
        box = (x0, ink[1] + int(some[0]), x1, ink[1] + int(some[-1]) + 1)
        part = padded(crop, box)
        again, low, _, places = ocr.read(part)
        if again.replace(" ", "") == said or len(said) == 1:
            out.append((ocr.spaced(part, again, places, blank=0.36, em=em) if len(said) > 1 else said, box))
    return out


def powers(crop, text, pos):
    """10 with small raised digits behind it is a power: its exponent becomes raised digits."""
    m = re.fullmatch(r"([-−]?\d*(?:[×x·] ?)?10)([-−]?\d{1,2})", text)
    if not m or len(pos) != len(text):
        return text
    ground = pk.mode_color(crop)
    d = np.abs(crop.astype(np.int16) - np.array(ground)).max(axis=2)
    ink = d > max(36, 0.35 * d.max())
    k = len(m[1])
    cut = int((pos[k - 1] + pos[k]) / 2)
    rows = [np.nonzero(part.any(axis=1))[0] for part in (ink[:, :cut], ink[:, cut:])]
    if not all(len(r) for r in rows):
        return text
    base, tall = rows[0][-1], rows[0][-1] - rows[0][0]
    if base - rows[1][-1] > 0.2 * tall:
        return m[1] + "".join(HIGH[c] for c in m[2])
    return text


def agree(crop, em):
    """(the text both readings give, its letters, their places), or None for all three."""
    a, low_a, mean_a, pos = ocr.read(crop)
    if not a or mean_a < 0.86:
        return None, "", []
    big = cv2.resize(crop, None, fx=0.62, fy=0.62, interpolation=cv2.INTER_AREA) if crop.shape[0] > 60 else cv2.resize(crop, None, fx=1.6, fy=1.6, interpolation=cv2.INTER_CUBIC)
    b, low_b, mean_b, _ = ocr.read(cv2.copyMakeBorder(big, 2, 2, 4, 4, cv2.BORDER_REPLICATE))
    if a.replace(" ", "") != b.replace(" ", "") or min(low_a, low_b) < 0.62 or max(mean_a, mean_b) < 0.93:
        return None, "", []
    up, down = metrics(a)
    ink = ink_box(crop, pk.mode_color(crop), letters_only=False)
    size = (ink[3] - ink[1]) / (up + down) if ink else em
    raised = powers(crop, a, pos)
    return raised if raised != a else ocr.spaced(crop, a, pos, blank=0.36, em=size), a, pos


def find(img, runs, s, jpeg=False):
    """New runs for the labels of the picture `img` (from which the letters of `runs` are erased), s pixels a point."""
    out = []
    H, W = img.shape[:2]
    boxes = ocr.detect(img, longest=1920)
    singles = []
    for x0, y0, x1, y1 in boxes:
        w, h = x1 - x0, y1 - y0
        side = h > 1.6 * w and h > 9 * s
        thick = (w if side else h) / s
        mine = [min(x1 / s, r.x1) - max(x0 / s, r.x0) for r in runs if min(y1 / s, r.y1) - max(y0 / s, r.y0) > 0.5 * min(r.y1 - r.y0, h / s)]
        if sum(v for v in mine if v > 0) > 0.5 * w / s:
            continue  # what is left of letters that have their run
        if thick < 4.2 or thick > 44:
            continue
        a, b, c, d = max(0, int(x0)), max(0, int(y0)), min(W, int(x1) + 1), min(H, int(y1) + 1)
        crop = img[b:d, a:c]
        if side:
            crop = cv2.rotate(crop, cv2.ROTATE_90_CLOCKWISE)
        ground = pk.mode_color(crop)
        ink = ink_box(crop, ground)
        if ink is None:
            continue
        tight = padded(crop, ink)
        left = ink[0] - max(0, ink[0] - max(2, int(0.12 * (ink[3] - ink[1]))))
        text, raw, pos = agree(tight, 1.05 * (ink[3] - ink[1]))
        if not text and tight.shape[1] > 1.2 * tight.shape[0]:  # a tick mark behind an axis number: once more without the end
            core = tight[:, : -max(3, int(0.3 * tight.shape[0]))]
            again = ink_box(core, ground)
            if again:
                text = agree(core[:, max(0, again[0] - 2):again[2] + 2], 1.05 * (again[3] - again[1]))[0]
                raw, pos = "", []
                if text and re.fullmatch(r"[-−]?[\d.,]+", text):
                    ink = (ink[0], ink[1], ink[0] + again[2], ink[3])
                else:
                    text = None
        if not text or not re.search(r"[0-9A-Za-z가-힣]", text):
            continue
        said = re.sub(r"\s", "", text)
        if any(said in re.sub(r"\s", "", r.text) and min(x1 / s, r.x1) - max(x0 / s, r.x0) > 0.3 * min(w / s, r.x1 - r.x0) and min(y1 / s, r.y1) - max(y0 / s, r.y0) > 0.3 * min(h / s, r.y1 - r.y0) for r in runs):
            continue  # letters under a line of another color: their run is there already
        for text, box in fit(crop, ground, ink, text, raw, [x + ink[0] - left for x in pos]):
            if text in HAND: USED.add(text)
            text = HAND.get(text, text)
            if not text or len(text) == 1 and not re.match(r"[0-9가-힣]", text):
                continue
            up, down = metrics(text)
            fs = (box[3] - box[1]) / s / (up + down)
            if not 4.5 <= fs <= 40:
                continue
            tight = padded(crop, box)
            if side:  # crop (u, v) comes from picture (a + v, d - 1 - u): the label reads upward
                box = (a + box[1], d - box[2], a + box[3], d - box[0])
            else:
                box = (a + box[0], b + box[1], a + box[2], b + box[3])
            r = pk.Run(text, box[0] / s, box[1] / s, box[2] / s, box[3] / s, round(fs, 1))
            far = np.abs(tight.astype(np.int16) - np.array(ground)).max(axis=2)
            r.bg = ground
            r.color = tuple(int(v) for v in np.median(tight[far >= 0.8 * far.max()], axis=0)) if (far > 60).any() else (28, 38, 41)
            r.stem = tk.stem(tight, ground, r.color, fs * s)
            r.tags.update({"seen": True, "side": side, "ink": tuple(v / s for v in box), "w": (box[2] - box[0]) / s, "tz": 0.85, "mono": False,
                           "base": (box[2] / s - down * fs if side else box[3] / s - down * fs)})
            (singles if len(text) == 1 else out).append(r)
    # one digit alone may be a ring or a tick: it counts beside other labels of its size, in a row or a column
    for r in singles:
        mates = [q for q in out + singles if q is not r and abs(q.fs - r.fs) < 0.22 * r.fs and re.fullmatch(r"[-−]?[\d.,]+", q.text)
                 and (abs(q.cy - r.cy) < 0.4 * r.fs or abs(q.x1 - r.x1) < 0.5 * r.fs or abs(q.cx - r.cx) < 0.5 * r.fs)]
        if len(mates) >= 2 or KOREAN.match(r.text):
            out.append(r)
    return out
