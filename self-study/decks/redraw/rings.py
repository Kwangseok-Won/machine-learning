"""Find the circled numbers of a page picture (① to ⑩), which the recognizer misses or misreads because they are tiny.

They tie the lines of a code box to the explanations beside it. Each is set again in the deck's own typeface: first a mean
of all ten finds the rings, then the inside of the ring tells the number. Used by scan.py; on its own it adds the numbers
to a reading that exists: python -X utf8 rings.py <deck id> --pdf <file> [--jobs 4]"""
from __future__ import annotations

import argparse
import json
import re
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from pathlib import Path

import cv2
import numpy as np
import pypdfium2 as pdfium
from PIL import Image, ImageDraw

import glyphs as gl
import pagekit as pk

DIGITS = "①②③④⑤⑥⑦⑧⑨⑩"
FONTS = ("IBMPlexSansKR-Regular.ttf", "IBMPlexSansKR-Medium.ttf", "IBMPlexSansKR-Bold.ttf")
SIZES = range(10, 19)  # points
SURE = 0.74  # the fit of a real one is .8 to .95, that of an O, a wheel or a dot in a circle under .7


@lru_cache(maxsize=2000)
def glyph(name, ch, px):
    """(the glyph dark on white with a margin of one pixel, x of its left edge from the origin, rows from its top to the baseline)."""
    S = 4
    im = Image.new("L", (int(px * S * 1.6), int(px * S * 1.6)), 0)
    ImageDraw.Draw(im).text((round(px * S * 0.2), round(px * S * 1.2)), ch, font=gl.font(name, int(round(px * S))), fill=255, anchor="ls")
    a = np.asarray(im, np.float32)
    ys, xs = np.nonzero(a > 40)
    y0, x0 = ys.min(), xs.min()
    h, w = int(np.ceil((ys.max() + 1 - y0) / S)), int(np.ceil((xs.max() + 1 - x0) / S))
    c = np.pad(a[y0:y0 + h * S, x0:x0 + w * S], ((S, 2 * S), (S, 2 * S)))[:(h + 2) * S, :(w + 2) * S]
    c = 255 - c.reshape(h + 2, S, w + 2, S).mean(axis=(1, 3))
    return cv2.GaussianBlur(c, (3, 3), 0.6), x0 / S - px * 0.2 - 1, px * 1.2 - y0 / S + 1


@lru_cache(maxsize=64)
def mean(px):
    pics = [glyph(FONTS[1], ch, px)[0] for ch in DIGITS[:9]]
    h, w = max(p.shape[0] for p in pics), max(p.shape[1] for p in pics)
    return np.mean([np.pad(p, ((0, h - p.shape[0]), (0, w - p.shape[1])), constant_values=255) for p in pics], axis=0).astype(np.float32)


def find(img, s):
    """[(letter, x of its origin, baseline, size in points, fit)] in points, from an RGB picture with s pixels a point."""
    gray = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY).astype(np.float32)
    spots = []
    for fs in SIZES:
        t = mean(fs * s)
        r = cv2.matchTemplate(gray, t, cv2.TM_CCOEFF_NORMED)
        top = (r == cv2.dilate(r, np.ones((9, 9)))) & (r > 0.6)
        spots += [(float(r[y, x]), x + t.shape[1] / 2, y + t.shape[0] / 2, fs) for y, x in zip(*np.nonzero(top))]
    spots.sort(reverse=True)
    kept = []
    for v, cx, cy, fs in spots:
        if all(max(abs(cx - k[1]), abs(cy - k[2])) > 9 * s / 2 for k in kept):
            kept.append((v, cx, cy, fs))
    out = []
    for _, cx, cy, fs0 in kept:
        best = None
        for fs in (fs0 - 1, fs0 - 0.5, fs0, fs0 + 0.5, fs0 + 1):
            for name in FONTS:
                for ch in DIGITS:
                    t, left, up = glyph(name, ch, fs * s)
                    h, w = t.shape
                    x0, y0 = int(round(cx - w / 2)) - 2, int(round(cy - h / 2)) - 2
                    part = gray[max(0, y0):y0 + h + 4, max(0, x0):x0 + w + 4]
                    if x0 < 0 or y0 < 0 or part.shape != (h + 4, w + 4):
                        continue
                    r = cv2.matchTemplate(part, t, cv2.TM_CCOEFF_NORMED)
                    _, v, _, (dx, dy) = cv2.minMaxLoc(r)
                    if v < SURE:
                        continue
                    a, b = round(h * 0.22), round(w * 0.22)
                    inside = part[dy + a:dy + h - a, dx + b:dx + w - b]
                    q = float(cv2.matchTemplate(inside, t[a:h - a, b:w - b], cv2.TM_CCOEFF_NORMED)[0, 0])
                    if best is None or v + q > best[0]:
                        best = (v + q, ch, x0 + dx - left, y0 + dy + up, fs, v, q)
        if best and best[6] > 0.5:
            _, ch, x, y, fs, v, _q = best
            out.append((ch, x / s, y / s, fs, round(v, 3)))
    return out


def place(runs, found):
    """Put the numbers into the runs: a run that stands on one gets the right number, a missing one becomes a run."""
    count = 0
    for ch, x, y, fs, v in found:
        cx, cy = x + 0.46 * fs, y - 0.33 * fs
        on = [r for r in runs if r["x"] - 0.3 * fs < cx < r["x"] + r["w"] + 0.3 * fs and r["y"] - 0.95 * r["fs"] < cy < r["y"] + 0.15 * r["fs"]]
        r = min(on, key=lambda r: abs(r["x"] - x), default=None)
        t = r["t"].strip() if r else ""
        if r and abs(r["x"] - x) < 0.5 * fs:
            r.pop("chart", None)  # scan.py's mark for what looks like a part of a chart
        if r and len(t) <= 2 and not re.search("[가-힣]", t):  # one wrong letter, or the number itself
            if t != ch:
                count += 1
            r.update(t=ch + (" " if r["t"].endswith(" ") else ""), x=round(x, 2), y=round(y + 0.125 * fs, 2), w=round(0.92 * fs, 2), fs=float(fs), face="sans", low=[], fit=max(v, 0.9))
        elif r and abs(r["x"] - x) < 0.5 * fs:
            if t[0] == ch:
                continue
            count += 1
            m = re.match(r"[①-⑳0-9¶$@©®OQ]\s*", t)
            r["t"] = ch + " " + (t[m.end():] if m else t) + (" " if r["t"].endswith(" ") else "")
            r["low"] = []
        elif r:  # inside a run: only another number there can be wrong
            wide = [1.0 if c in DIGITS or "가" <= c <= "힣" else 0.3 if c == " " else 0.55 for c in r["t"]]
            off = lambda i: abs(r["x"] + r["w"] * (sum(wide[:i]) + wide[i] / 2) / sum(wide) - cx)
            here = [i for i, c in enumerate(r["t"]) if (c in DIGITS or c.isdigit()) and off(i) < 0.7 * fs]
            at = min(here, key=off, default=None)
            if at is not None and r["t"][at] != ch:
                r["t"] = r["t"][:at] + ch + r["t"][at + 1:]
                count += 1
        else:
            runs.append({"t": ch, "x": round(x, 2), "y": round(y + 0.125 * fs, 2), "w": round(0.92 * fs, 2), "fs": float(fs), "face": "sans", "bold": False, "hue": "ink", "low": [], "fit": max(v, 0.9), "sure": 1.0})
            count += 1
    return count


def one(job):
    path, n = job
    page = pdfium.PdfDocument(path)[n - 1]
    s = pk.native_scale(page)
    return n, find(np.asarray(page.render(scale=s).to_pil().convert("RGB")).copy(), s)


def main():
    import scan
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("deck")
    ap.add_argument("--pdf", type=Path, required=True)
    ap.add_argument("--jobs", type=int, default=4)
    args = ap.parse_args()
    f = Path(__file__).resolve().parent.parent / "read" / f"{args.deck}.raw.json"
    raw = json.loads(f.read_text(encoding="utf-8"))
    n = 0
    with ProcessPoolExecutor(args.jobs) as pool:
        for p, (k, found) in zip(raw["pages"], pool.map(one, [(str(args.pdf), p["n"]) for p in raw["pages"]])):
            assert p["n"] == k
            c = place(p["runs"], found)
            p["runs"] = scan.order(p["runs"])
            n += c
            if c:
                print(k, " ".join(q[0] for q in found), f"({c} changed)")
    f.write_text(json.dumps(raw, ensure_ascii=False, indent=0) + "\n", encoding="utf-8", newline="\n")
    print(f"{args.deck}: {n} circled numbers added or corrected")


if __name__ == "__main__":
    main()
