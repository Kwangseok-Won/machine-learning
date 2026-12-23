"""True extents, color and weight of the text runs, and a picture without them."""
from __future__ import annotations

import cv2
import numpy as np

import pagekit as pk

BASELINE = 0.125  # the baseline lies this many ems above the lower edge PDFium gives for a run


adv = pk.adv


def advance(run) -> tuple[float, float]:
    """(width of the whole run in points, horizontal scale). PDFium's box of these glyphless fonts ends .45 em behind the
    start of the last character, whatever its width."""
    t = run.text.strip()
    before = sum(adv(c) for c in t[:-1])
    tz = (run.x1 - run.x0) / (run.fs * (before + 0.45)) if run.fs else 1
    return tz * run.fs * (before + adv(t[-1])), tz


def stem(block, bg, fg, em_px) -> float:
    """Stroke width in ems: twice the ink over its outline, with the ink taken from the anti-aliased coverage."""
    v = np.array(fg, float) - np.array(bg, float)
    n = float((v * v).sum())
    if n < 100:
        return 0.0
    cover = np.clip(((block.astype(float) - np.array(bg, float)) * v).sum(axis=2) / n, 0, 1)
    outline, _ = cv2.findContours(np.pad((cover > 0.5).astype(np.uint8), 1), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    length = sum(cv2.arcLength(c, True) for c in outline)
    return float(2 * cover.sum() / length / em_px) if length else 0.0


def measure(img, runs, s, palette=None):
    """palette: the deck's colors, for a page stored as JPEG, where no two pixels of a letter are alike. Set color, bg, bold, stem and the true right end (x1) of every run from the picture."""
    H, W = img.shape[:2]
    a = img.astype(np.int16)
    for r in runs:
        r.tags["w"], r.tags["tz"] = advance(r)
        r.tags["box"] = (r.x0, r.y0, r.x1, r.y1)
    for r in runs:
        em = r.fs
        right = [q.x0 for q in runs if q is not r and min(q.y1, r.y1) - max(q.y0, r.y0) > 0.4 * min(em, q.fs) and q.x0 > r.x0 + 0.3 * r.tags["w"]]
        # a blank at an end of the run is white: the neighbor's letter that reaches into it is not this run's
        limit = min([r.x0 + r.tags["w"] + 0.7 * em] + [x - (0.1 if r.text[-1:].isspace() else 0.02) * em for x in right])
        x0, x1 = max(0, int((r.x0 + (0.1 if r.text[:1].isspace() else -0.06) * em) * s)), min(W, int(limit * s) + 1)
        y0, y1 = max(0, int((r.y0 - 0.04 * em) * s)), min(H, int((r.y1 + 0.08 * em) * s) + 1)
        if x1 - x0 < 2 or y1 - y0 < 2:
            continue
        b = img[y0:y1, x0:x1]
        bg = pk.mode_color(b) if palette is None else pk.snap(pk.ground_color(b), palette, 9)
        d = np.abs(a[y0:y1, x0:x1] - np.array(bg)).max(axis=2)
        r.bg = bg
        far = d > 40
        through = np.nonzero(far.mean(axis=1) > 0.95)[0]  # a line that runs through the letters from edge to edge
        if 0 < len(through) < 0.3 * len(far):
            far[np.clip(np.concatenate([through - 1, through, through + 1]), 0, len(far) - 1)] = False
            d = np.where(far, d, 0)
        if not far.any():
            r.tags["faint"] = True
            r.color = bg
            continue
        # the text color: the most common flat color that is not the ground, else the farthest one
        vals, counts = np.unique(pk.pack(b)[far], return_counts=True)
        r.color = pk.unpack(vals[counts.argmax()])
        if palette is not None:
            c = tuple(int(v) for v in np.median(b[d >= 0.78 * d.max()], axis=0))
            if s < 2.3 and max(c) - min(c) < 26 and min(bg) > 200:  # thin ink on a small JPEG is pale, but never as pale as the gray letters
                c = (28, 38, 41) if max(c) < 97 else (95, 107, 110)
            r.color = pk.snap(c, palette, 44)
        cd = np.abs(a[y0:y1, x0:x1] - np.array(r.color)).max(axis=2)
        ink = cd < d  # nearer to the text color than to the ground
        cols = np.nonzero(ink.any(axis=0))[0]
        if len(cols):
            want = (r.x0 + r.tags["w"]) * s - x0
            held = cols[cols <= want + 0.36 * em * s]
            end = held[-1] if len(held) else cols[-1]
            for g in np.nonzero(np.diff(cols) > 0.66 * em * s)[0]:
                if want - 0.75 * em * s < cols[g] < end:
                    end = cols[g]
                    break
            r.x1 = min((end + 1 + x0) / s, limit)
            part = ink[:, cols[0]:end + 1].astype(np.uint8)
            r.stem = stem(b[:, cols[0]:end + 1], r.bg, r.color, em * s)
            rows = np.nonzero(part.any(axis=1))[0]
            r.tags["ink"] = ((cols[0] + x0) / s, (rows[0] + y0) / s, r.x1, (rows[-1] + 1 + y0) / s)
    return runs


def erase(img, runs, s, pad=1.6, noise=5, rough=False):
    """The picture with the letters of the runs painted over with their ground."""
    out = img.copy()
    H, W = img.shape[:2]
    for r in runs:
        ix0, iy0, ix1, iy1 = r.tags.get("ink", (r.x0, r.y0, r.x1, r.y1))
        x0, x1 = max(0, int((min(r.x0, ix0) - pad) * s)), min(W, int((max(r.x1, ix1) + pad) * s) + 1)
        y0, y1 = max(0, int((min(r.y0, iy0) - pad) * s)), min(H, int((max(r.y1, iy1) + pad) * s) + 1)
        b = out[y0:y1, x0:x1]
        bg = np.array(r.bg, np.uint8)
        d = np.abs(b.astype(np.int16) - bg).max(axis=2)
        if noise > 5:
            b[d <= noise] = bg  # the halo a JPEG leaves around letters
        # what is not a mixture of the ground and the text's color belongs to a drawing under the letters
        v = np.array(r.color, float) - bg
        vv = max(float((v * v).sum()), 1.0)
        p = b.astype(float) - bg
        u = np.clip((p * v).sum(axis=2) / vv, 0, 1.15)
        other = np.sqrt(((p - u[..., None] * v) ** 2).sum(axis=2)) > (30 if noise <= 5 else 60)
        if rough:  # letters two or three pixels thick in a JPEG: the whole box goes, but for lines that run through it and solid foreign shapes
            far = d > 18
            lines = np.zeros_like(far)
            lines[far.mean(axis=1) > 0.97] = True  # from edge to edge: a stroke of a letter ends inside the box
            lines[:, far.mean(axis=0) > 0.97] = True
            solid = cv2.morphologyEx(other.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
            keep = lines & far | (cv2.dilate(solid, np.ones((3, 3), np.uint8)) > 0) & far
            b[~keep] = bg
            continue
        if noise <= 5 and other.sum() > 0.02 * other.size:
            keep = cv2.morphologyEx(other.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)) > 0
            d = np.where(keep, 0, d)
        n, cc, st, _ = cv2.connectedComponentsWithStats((d > noise).astype(np.uint8), connectivity=8)
        for i in range(1, n):
            x, y, w, h, _a = st[i]
            if x > 0 and y > 0 and x + w < b.shape[1] and y + h < b.shape[0]:
                if noise > 5:
                    zone = cv2.dilate((cc[y:y + h, x:x + w] == i).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
                    b[y:y + h, x:x + w][zone] = bg
                b[cc == i] = bg
            elif w < b.shape[1] and h < b.shape[0]:
                # a letter that reaches the edge of its box: only the part in the text's own color goes
                near = np.abs(b.astype(np.int16) - np.array(r.color)).max(axis=2) < d
                part = (cc == i) & near
                if part.sum() < 0.35 * b.shape[0] * b.shape[1] and h < 1.3 * r.fs * s and w < 1.6 * r.fs * s:
                    b[cc == i] = bg
            elif (noise <= 5 and x == 0 and x + w == b.shape[1] and np.abs(np.array(r.color, int) - bg).max() > 90
                  and u[:, [0, -1]][cc[:, [0, -1]] == i].max(initial=0) < 0.32):
                # a pale rule that runs through the letters: only the letters go
                part = ((cc == i) & (u > 0.32)).astype(np.uint8)
                if part.sum() < 0.35 * b.shape[0] * b.shape[1]:
                    grown = cv2.dilate(part, np.ones((3, 3), np.uint8)) > 0
                    b[(part > 0) | grown & (cc == i) & (u > 0.2)] = bg
    return out
