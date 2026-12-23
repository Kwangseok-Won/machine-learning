"""Read a deck whose PDF has no usable text layer: every line of its pages as text runs with place, size, font and color.

    python -X utf8 scan.py <deck id> [--pages 3,7-9] [--jobs 4]
Writes ../read/<id>.raw.json, which mend.py turns into ../read/<id>.json: {"id", "sha256", "how", "pages": [{"n", "runs": [{t, x, y, w, fs, face, bold, low}]}]}. gen_decks.py takes the
text of these decks from there and pagekit.read() its runs, so the rest of the kit treats them like any other deck.

How a line is read: ocr.py finds it and names its letters; glyphs.py sets every letter again in the slide's own typeface
and corrects what does not fit; ../read/<id>.fix.tsv holds what a person or an agent corrected by eye (page, old text, new
text, separated by tabs). `low` lists the letters whose fit is weak: look at those lines before trusting them.

Two kinds of pages: "counted" decks have a text layer that names no letters but still has a box and a length for every
run (SLAM day 4); the others are pictures only."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import cv2
import numpy as np
import pypdfium2 as pdfium

import glyphs as gl
import labels as lb
import ocr
import pagekit as pk
import rings
import textkit as tk

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "read"
COUNTED = {"slam4"}
PLAIN = [dict(f, rare={"sans": 0, "serif": 1, "mono": 0.015}[f["name"]]) for f in gl.FAMILIES if f["name"] != "serif"]  # the picture decks have no serif
WEIGHT = re.compile("Bold")


def tidy(text):
    """One sign for one meaning, and a zero where a round O stands in a number."""
    text = text.replace("∆", "Δ").replace("µ", "μ").replace("∑", "Σ")
    text = re.sub(r"(?<=m/s)2(?![\d.])", "²", text)
    text = re.sub(r"\|(?:시|ㅅ|A|입|x)\|?(?=[는를 (]|$)", "|λ|", text) if "|" in text else text
    text = re.sub(r"(?<=[xABPHJK])['’⁺†](?=[A-Zx])", "ᵀ", text)
    return re.sub(r"(?<![A-Za-z가-힣])O(?=[.\d])|(?<=[\d.])O(?![a-zA-Z])", "0", text)


def counted(pdf, n):
    """Runs of a page whose text layer has boxes and lengths but no letters."""
    img, runs, s = pk.read(pdf, n)
    for r in runs:
        r.tags["length"] = r.text.rstrip().count("\x01")
        r.fs = round((r.y1 - r.y0) / 0.94 * 2) / 2
        r.text = "가" * max(1, r.tags["length"])
    tk.measure(img, runs, s)
    out = []
    for r in runs:
        em, h = r.fs * s, r.y1 - r.y0
        box = r.tags["box"]
        x0, x1 = max(0, int((r.x0 - 1.0) * s)), int((box[2] + 0.62 * r.fs) * s)
        behind = [q.x0 for q in runs if q is not r and min(q.y1, r.y1) - max(q.y0, r.y0) > 0.5 * h and q.x0 > r.x0 + 1]
        if behind:
            x1 = min(x1, max(x0 + 4, int((min(behind) - 0.3) * s)))
        y0 = max(0, int((r.y0 - 0.2 * r.fs) * s))
        crop = img[y0:int((r.y1 + 0.3 * r.fs) * s), x0:x1]
        text, _, trust, pos = ocr.read(crop, each=True)
        q = ocr.spaced(crop, text, pos, em=em)
        v = gl.read_line(crop, em, r.y1 * s - y0 - 0.125 * em, r.bg, r.color, q, [p for p, ch in zip(pos, text) if ch != " "], trust=[c for c, ch in zip(trust, text) if ch != " "])
        bold = v and sum(bool(q[2] and WEIGHT.search(q[2])) for q in v["letters"]) * 2 > len(v["letters"])
        if v:
            k, a, b = gl.PX / v["em"], v["letters"][0], v["letters"][-1]
            first, end = a[3] / k, (b[3] + (gl.advance(b[2], b[1]) if b[2] else 0.5) * gl.PX) / k
        else:
            first, end = 0, x1 - x0
        out.append({"t": tidy(v["text"] if v else q), "x": round((x0 + first) / s, 2), "y": round(box[3], 2), "w": round((end - first) / s, 2), "fs": r.fs, "face": v["family"] if v else "",
                    "bold": bool(bold), "n": r.tags["length"], "low": weak(v), "fit": round(v["mean"], 3) if v else 0})
    return out


def weak(v):
    return [[q[1], round(q[0] or 0, 2)] for q in v["letters"] if (q[0] or 0) < 0.86] if v else [["?", 0]]


# ---------------------------------------------------------------- pages that are pictures only
def boxes_of(img):
    """The text lines of a page picture: the detector's boxes at two sizes (large letters are found on a small picture)."""
    H, W = img.shape[:2]
    found = [b for b in ocr.detect(img, longest=1920)]
    big = [b for b in ocr.detect(img, longest=640) if b[3] - b[1] > 0.075 * H]
    keep = []
    for b in sorted(big, key=lambda b: -(b[2] - b[0]) * (b[3] - b[1])) + sorted(found, key=lambda b: -(b[2] - b[0]) * (b[3] - b[1])):
        w, h = b[2] - b[0], b[3] - b[1]
        if h < 0.012 * H or w < 0.004 * W:
            continue
        inside = False
        for i, k in enumerate(keep):
            ox, oy = min(b[2], k[2]) - max(b[0], k[0]), min(b[3], k[3]) - max(b[1], k[1])
            if ox <= 0 or oy <= 0:
                continue
            if ox * oy > 0.6 * w * h:
                inside = True
                break
            if oy > 0.6 * min(h, k[3] - k[1]) and max(h, k[3] - k[1]) < 1.6 * min(h, k[3] - k[1]):  # one line found in two pieces
                keep[i] = (min(b[0], k[0]), min(b[1], k[1]), max(b[2], k[2]), max(b[3], k[3]))
                inside = True
                break
        if not inside:
            keep.append(b)
    return sorted(keep, key=lambda b: (b[1], b[0]))


def line_ink(crop, ground, inner):
    """The box of a line's letters. inner: where the detector saw the line; rules, the ends of neighboring lines and what
    else reaches in from the edge are no letters of it."""
    d = np.abs(crop.astype(np.int16) - np.array(ground)).max(axis=2)
    m = (d > max(36, 0.35 * d.max())).astype(np.uint8)
    H, W = m.shape
    ix0, iy0, ix1, iy1 = inner
    _, _, st, _ = cv2.connectedComponentsWithStats(m, connectivity=8)
    keep = []
    for x, y, w, h, a in st[1:]:
        if a < 3 or w >= 0.9 * W and w > 2.2 * H or h >= 0.97 * H and w < 0.2 * H:
            continue
        if x == 0 or x + w == W:  # it runs out of the picture at a side
            if min(ix1, x + w) - max(ix0, x) < 0.6 * w:
                continue
        inside = min(iy1, y + h) - max(iy0, y)
        if inside < 0.55 * h or (y == 0 or y + h == H) and inside < 0.8 * h:
            continue
        keep.append((x, y, x + w, y + h))
    if not keep:
        return None
    return tuple(int(v) for v in (min(k[0] for k in keep), min(k[1] for k in keep), max(k[2] for k in keep), max(k[3] for k in keep)))


def shade(crop, ink):
    """The color of the letters: the median of the pixels that are farthest from the ground."""
    d = np.abs(crop.astype(np.int16) - np.array(ink)).max(axis=2)
    far = d >= 0.8 * d.max()
    return tuple(int(v) for v in np.median(crop[far], axis=0))


def hue(rgb):
    r, g, b = rgb
    hi, lo = max(rgb), min(rgb)
    if hi - lo < 34:  # gray and ink are one here: thin letters of a small JPEG waver between them, and textkit.py measures the color of a run anyway
        return "white" if lo > 180 else "ink"
    return "warm" if r == hi else "cool"


def pitched(text, pos):
    """The text of a fixed-width line with its blanks, counted from the distances of its letters; None for other lines."""
    pairs = [(a, b, q - p) for a, b, p, q in zip(text, text[1:], pos, pos[1:]) if a != " " and b != " "]
    latin = [d for a, b, d in pairs if a.isascii() and b.isascii()]
    if len(latin) < 5:
        return None
    pitch = float(np.median([d for d in latin if d < 1.5 * np.percentile(latin, 30)]))
    off = [abs(d / pitch - round(d / pitch)) for d in latin]
    if np.mean(off) > 0.17 or pitch <= 0:
        return None
    korean = [d for a, b, d in pairs if "가" <= a <= "힣" and "가" <= b <= "힣"]
    wide = float(np.median(korean)) if len(korean) >= 2 else 1.75 * pitch
    out, last = "", None
    for ch, p in zip(text, pos):
        if ch == " ":
            continue
        w = pitch if ch.isascii() else wide if "가" <= ch <= "힣" else pitch * 1.2
        if last is not None:
            out += " " * max(0, round((p - last[0] - (w + last[1]) / 2) / pitch))
        out += ch
        last = (p, w)
    return out


def two_lines(crop, ground, ink):
    """Where a box that holds two lines is to be cut (a row of the crop), or None."""
    d = np.abs(crop.astype(np.int16) - np.array(ground)).max(axis=2)
    m = (d > max(36, 0.35 * d.max()))[ink[1]:ink[3], ink[0]:ink[2]]
    h, w = m.shape
    if h < 18 or w < 0.7 * h:
        return None
    empty = m.sum(axis=1) <= 0.004 * w
    best = None
    for y in range(int(0.3 * h), int(0.7 * h) + 1):
        if empty[y]:
            above, below = m[:y].any(axis=0).sum(), m[y:].any(axis=0).sum()
            if above > 0.3 * w and below > 0.3 * w or min(above, below) > 1.2 * h:
                if best is None or abs(y - h / 2) < abs(best - h / 2):
                    best = y
    return None if best is None else ink[1] + best


NUMBER = re.compile(r"[-−+·]{0,2} ?[\d.,]+ ?%? ?[-−·]?")


RINGS = "①②③④⑤⑥⑦⑧⑨⑩㉮㉯㉰㉱"


def ringed(tight, ground, ink_box):
    """The circled number or letter in a small square picture, or None."""
    ink = gl.cover(tight, ground, shade(tight, ground))
    if ink is None:
        return None
    best = None
    h = ink_box[3] - ink_box[1]
    for name in gl.SANS:
        for k in (1.08, 1.14, 1.2):  # a ring is about .86 em high
            line = gl.Line(ink, h * k, ink_box[3] - 0.07 * h * k)
            for ch in RINGS:
                if ord(ch) in gl.cmap(name):
                    s, *_ = line.fit(name, ch, ink_box[0] * line.k - gl.bearing(name, ch), 3, 3)
                    if best is None or s > best[0]:
                        best = (s, ch)
    return best[1] if best and best[0] > 0.8 else None


def read_box(img, box, s, deep=0):
    """The runs of one detected line."""
    H, W = img.shape[:2]
    m = 2 + 0.12 * (box[3] - box[1])  # white around the line, so that no letter touches the edge like a rule does
    x0, y0, x1, y1 = max(0, int(box[0] - m)), max(0, int(box[1] - m)), min(W, int(box[2] + m) + 1), min(H, int(box[3] + m) + 1)
    crop = img[y0:y1, x0:x1]
    if min(crop.shape[:2]) < 5:
        return []
    ground = pk.ground_color(crop)
    ink = line_ink(crop, ground, (box[0] - x0, box[1] - y0, box[2] - x0, box[3] - y0))
    if not ink or ink[3] - ink[1] < 5:
        return []
    cut = two_lines(crop, ground, ink) if deep < 2 else None
    if cut:
        return read_box(img, (box[0], box[1], box[2], y0 + cut), s, deep + 1) + read_box(img, (box[0], y0 + cut, box[2], box[3]), s, deep + 1)
    tall = ink[3] - ink[1]
    pad = max(2, int(0.1 * tall))
    left, top = max(0, ink[0] - pad), max(0, ink[1] - pad)
    tight = crop[top:ink[3] + pad, left:ink[2] + pad]
    text, sure, trust, pos = ocr.read(tight, each=True)
    flat = text.replace(" ", "")
    if len(flat) <= 1 and 0.8 < (ink[2] - ink[0]) / tall < 1.25:
        ring = ringed(crop, ground, ink)
        if ring:
            fs = round(tall * 1.14 / s * 2) / 2
            return [{"t": ring, "alts": {}, "x": round((x0 + ink[0]) / s - 0.07 * fs, 2), "y": round((y0 + ink[3]) / s + 0.05 * fs, 2), "w": fs, "fs": fs, "face": "sans", "bold": False,
                     "low": [] if flat == ring else [[ring, 0.8]], "fit": 0.9, "sure": round(sure, 2)}]
    if not text.strip() or np.mean(trust) < 0.6:
        return []
    up, down = lb.metrics(text)
    high = tall / (up + down)
    spaced = ocr.spaced(tight, text, pos, blank=0.2, em=high)
    words = spaced.split()
    centers = [p for p, ch in zip(pos, text) if ch != " "]
    mids, k = [], 0
    for w in words:
        mids.append(centers[k:k + len(w)])
        k += len(w)
    guess, reach = gl.sizes(words, mids, high)
    step = 0.5 if guess < 24 * s else 1.0  # points
    grid = [v * step * s for v in range(8, 400) if abs(v * step * s - guess) <= max(step * s, (reach + 0.03) * guess)] or [guess]
    color = shade(tight, ground)
    gl.ALTS.clear()
    v = gl.read_line(tight, grid, lambda em: ink[3] - top - down * em, ground, color, spaced, centers, smooth=True, families=PLAIN, trust=[v for v, ch in zip(trust, text) if ch != " "])
    if not v:
        return []
    if v["mean"] < (0.93 if v["family"] == "mono" else 0.8):  # another typeface: the recognizer's own reading, to be looked at
        em = high if v["mean"] < 0.8 else v["em"]  # no face fits: the size comes from the height of the letters
        spaced = pitched(text, pos) or spaced
        width = (ink[2] - ink[0]) / s
        plain = sure > 0.88 and re.fullmatch(r"[\d.,%−+-]+|[가-힣 ]+", spaced)  # numbers and words the recognizer is sure of
        return [{"t": tidy(spaced), "alts": {}, "x": round((x0 + ink[0]) / s, 2), "y": round((y0 + ink[3]) / s - down * em / s + 0.125 * em / s, 2), "w": round(width, 2),
                 "fs": round(em / s * 2) / 2, "face": v["family"], "bold": False, "low": [] if plain else [["?", round(v["mean"], 2)]], "fit": round(v["mean"], 3), "sure": round(sure, 2)}]
    # cut the line where the weight, the face or the color of its words changes, and at wide gaps
    em, k = v["em"], gl.PX / v["em"]
    runs, now, last = [], None, None
    letters = v["letters"]
    starts = [i for i, q in enumerate(letters) if i == 0 or q[4]]
    spans = list(zip(starts, [*starts[1:], len(letters)]))
    ratios = []
    for a, b in spans:
        part = letters[a:b]
        c = tight[:, max(0, int(part[0][3] / k)):max(1, int((part[-1][3] + (gl.advance(part[-1][2], part[-1][1]) if part[-1][2] else 0.5) * gl.PX) / k) + 1)]
        own = shade(c, ground) if len(part) > 1 and c.size else color
        ratios.append(gl.weight(v["line"], part, (ground, color, own)) if v["family"] == "sans" else None)
    thin = [q for q, (a, b) in zip(ratios, spans) if q and q < 1.47 and b - a > 1]
    limit = max(1.47, 1.2 * float(np.median(thin))) if thin else 1.47  # a bold word stands out in its own line
    for (a, b), heavy in zip(spans, ratios):
        part = letters[a:b]
        first, end = part[0][3], part[-1][3] + (gl.advance(part[-1][2], part[-1][1]) if part[-1][2] else 0.5) * gl.PX
        c = tight[:, max(0, int(first / k)):max(1, int(end / k) + 1)]
        tint = shade(c, ground) if c.size else color
        bold = heavy >= limit if heavy is not None else sum(bool(q[2] and WEIGHT.search(q[2])) for q in part) * 2 > len(part)
        if len(part) == 1 and now is not None and heavy is not None and (heavy < 1.75 if now["bold"] else heavy > 1.2):
            bold = now["bold"]  # one letter is little ink: it goes with its neighbor unless it is clear
        color_now = hue(tint)
        if len(part) == 1 and now is not None and bold == now["bold"]:
            lo, before = min(tint), now["key"][1]  # one thin letter is pale, but its paleness has a color or none
            tinted = max(tint) - lo > 0.25 * (255 - lo)
            color_now = before if tinted == (before in ("warm", "cool")) or before == "white" else color_now if tinted else "ink"
        key = (bold, color_now)
        wide = part[0][4] > (2.4 if v["family"] == "mono" else 1.15) if a else False
        if now is None or wide or key != now["key"]:
            if now:
                now["blank"] = 0 if wide else 1
            now = {"key": key, "letters": [], "bold": bold, "tint": tint}
            runs.append(now)
        now["letters"] += part
    out = []
    for r in runs:
        q = r["letters"]
        word = gl.write([[*q[0][:4], 0], *q[1:]], v["family"] == "mono")
        first = q[0][3]
        end = q[-1][3] + (gl.advance(q[-1][2], q[-1][1]) if q[-1][2] else 0.5) * gl.PX
        base = (y0 + top + v["base"]) / s
        fs = round(em / s * 2) / 2
        low = [[c[1], round(c[0] or 0, 2)] for c in q if (c[0] or 0) < (0.8 if s < 2.5 else 0.86)]
        alts = {i: gl.ALTS[round(c[3], 2)] for i, c in enumerate(q) if gl.ALTS.get(round(c[3], 2))}  # by the number of the letter, blanks not counted
        doubt = {i: round(c[5], 2) for i, c in enumerate(q) if len(c) > 5 and c[5] is not None and c[5] < 0.95}
        out.append({"t": tidy(word) + (" " if r.get("blank") else ""), "alts": alts, "doubt": doubt, "x": round((x0 + left + first / k) / s, 2), "y": round(base + 0.125 * fs, 2), "w": round((end - first) / k / s, 2),
                    "fs": fs, "face": v["family"], "bold": r["bold"], "hue": r["key"][1], "low": low, "fit": round(v["mean"], 3), "sure": round(sure, 2)})
    return out


def pictured(pdf, n):
    page = pdf[n - 1]
    s = pk.native_scale(page)
    img = np.asarray(page.render(scale=s).to_pil().convert("RGB")).copy()
    out = []
    for b in boxes_of(img):
        out += read_box(img, b, s)
    sizes = [r["fs"] for r in out if len(r["t"].strip()) > 1]
    for r in out:  # one letter alone: v and V differ in their size only, and the page tells its sizes
        t, small = r["t"].strip(), r["fs"] * 0.71 / 0.54
        if len(t) == 1 and t in "VSXOCWZU" and sum(abs(v - r["fs"]) < 0.8 for v in sizes) < 2 <= sum(abs(v - small) < 0.8 for v in sizes):
            r["t"], r["fs"] = t.lower() if t != "O" else "0", round(small * 2) / 2
    for r in out:  # the little box in front of the terms
        if r["t"].strip() == "용어" and r["y"] > 320:
            r["y"], r["fs"], r["low"] = round(r["y"] - 0.125 * (r["fs"] - 10), 2), 10.0, []
    for r in out:  # the marks of a chart (set in another face, or tiny) belong to its picture: labels.py reads them there
        number = bool(NUMBER.fullmatch(r["t"].strip()))
        if r["t"].strip() != "용어" and (number and r["fit"] < 0.86 or r["fs"] <= 10.4 and (number or r["fit"] < 0.86)):
            r["chart"] = True
    rings.place(out, rings.find(img, s))
    return out


# ---------------------------------------------------------------- the order of reading
def order(runs):
    """Runs in reading order: the page is cut at its widest white bands, rows first, columns inside them."""
    box = [(r["x"], r["y"] - 0.94 * r["fs"], r["x"] + r["w"], r["y"]) for r in runs]

    def cut(ids, depth=0):
        if len(ids) < 2 or depth > 12:
            return sorted(ids, key=lambda i: (round(box[i][3] / 6), box[i][0]))
        for axis in (1, 0):
            spans = sorted((box[i][axis], box[i][axis + 2], i) for i in ids)
            parts, reach = [[spans[0][2]]], spans[0][1]
            for a, b, i in spans[1:]:
                if a > reach + (0.6 if axis == 1 else 12):
                    parts.append([])
                parts[-1].append(i)
                reach = max(reach, b)
            if len(parts) > 1:
                if axis == 1:  # rows that belong to columns side by side are cut as columns first
                    xs = sorted((box[i][0], box[i][2]) for i in ids)
                    reach, gap = xs[0][1], 0
                    for a, b in xs[1:]:
                        gap = max(gap, a - reach)
                        reach = max(reach, b)
                    if gap > 14:
                        continue
                return [i for p in parts for i in cut(p, depth + 1)]
        return sorted(ids, key=lambda i: (round(box[i][3] / 6), box[i][0]))

    return [runs[i] for i in cut(list(range(len(runs))))]


def job(a):
    path, deck_id, n = a
    pdf = pdfium.PdfDocument(path)
    return n, order(counted(pdf, n) if deck_id in COUNTED else pictured(pdf, n))


def main():
    import redraw
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("deck")
    ap.add_argument("--pages")
    ap.add_argument("--jobs", type=int, default=os.cpu_count())
    ap.add_argument("--pdf", type=Path)
    ap.add_argument("--out", type=Path)
    args = ap.parse_args()
    if args.pdf:
        path = args.pdf
    else:
        import gen_data
        path = gen_data.deck_pdf(next(d for d in gen_data.DECKS if d["id"] == args.deck))
    total = len(pdfium.PdfDocument(path))
    t0 = time.time()
    pages = []
    with ProcessPoolExecutor(args.jobs) as pool:
        for n, runs in pool.map(job, [(str(path), args.deck, n) for n in redraw.pages_of(args.pages, total)]):
            pages.append({"n": n, "runs": runs})
    out = args.out or OUT / f"{args.deck}.raw.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps({"id": args.deck, "sha256": hashlib.sha256(path.read_bytes()).hexdigest(), "how": "counted" if args.deck in COUNTED else "pictured", "pages": pages},
                              ensure_ascii=False, indent=0) + "\n", encoding="utf-8", newline="\n")
    runs = [r for p in pages for r in p["runs"]]
    print(f"{args.deck}: {len(pages)} pages, {len(runs)} runs, {sum(len(r['t']) for r in runs)} letters, {sum(bool(r['low']) for r in runs)} runs to look at, {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
