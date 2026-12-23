"""Letters that a PDF draws as shapes. Two of the Python-course decks have every Korean letter as a filled outline of its own, so
their text layer holds the Latin letters only. An outline is compared with the letters of a font that is on this machine
(Noto Sans CJK KR, the face those slides use): the nearest one is the letter, and its place in the font gives the size and
the line it stands on. That is exact where a recognizer would guess.

    python outlines.py py8a py8b        how many outlines are letters, how near they are, and what is left over"""
from __future__ import annotations

import functools
import sys
from collections import Counter
from pathlib import Path

import cv2
import numpy as np

FACES = [("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc", 1, False), ("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", 1, True)]
CACHE = Path.home() / ".cache" / "sesac-glyphs.npz"
N = 24          # an outline is compared as a picture of N x N, stretched to its box
NEAR = 0.075    # mean difference of two pictures, 0 to 1: below it they are one letter
LETTERS = [chr(v) for v in range(0xAC00, 0xD7A4)] + list("ㄱㄴㄷㄹㅁㅂㅅㅇㅈㅊㅋㅌㅍㅎㅏㅑㅓㅕㅗㅛㅜㅠㅡㅣ·•→←↑↓“”‘’…「」『』※～")


def table():
    """(letters, bold, bounds x0 y0 x1 y1 in ems with y up, widths, pictures) of the faces; made once and kept."""
    if CACHE.exists():
        z = np.load(CACHE, allow_pickle=False)
        if int(z["n"]) == N and int(z["count"]) == len(LETTERS):
            return z["ch"], z["bold"], z["bounds"], z["adv"], z["pic"]
    from PIL import Image, ImageDraw, ImageFont
    size, ch, bold, bounds, adv, pic = 200, [], [], [], [], []
    for path, index, heavy in FACES:
        font = ImageFont.truetype(path, size, index=index)
        up = font.getmetrics()[0]
        for w in LETTERS:
            x0, y0, x1, y1 = font.getbbox(w)
            if x1 <= x0 or y1 <= y0:
                continue
            im = Image.new("L", (x1 - x0 + 8, y1 - y0 + 8), 0)
            ImageDraw.Draw(im).text((4 - x0, 4 - y0), w, fill=255, font=font)
            a = np.asarray(im)
            ys, xs = np.where(a > 127)
            a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
            left, top = x0 - 4 + xs.min(), y0 - 4 + ys.min()
            ch.append(w)
            bold.append(heavy)
            bounds.append([left / size, (up - top - a.shape[0]) / size, (left + a.shape[1]) / size, (up - top) / size])
            adv.append(font.getlength(w) / size)
            pic.append(cv2.resize(a, (N, N), interpolation=cv2.INTER_AREA))
    out = np.array(ch), np.array(bold), np.array(bounds, np.float32), np.array(adv, np.float32), np.array(pic, np.uint8)
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(CACHE, n=N, count=len(LETTERS), ch=out[0], bold=out[1], bounds=out[2], adv=out[3], pic=out[4])
    return out


@functools.lru_cache(maxsize=1)
def ready():
    ch, bold, bounds, adv, pic = table()
    w, h = bounds[:, 2] - bounds[:, 0], bounds[:, 3] - bounds[:, 1]
    return ch, bold, bounds, adv, pic.astype(np.float32) / 255, np.log(w / h)


def outline(d, box):
    """An outline as a picture of N x N over its box."""
    x0, y0, x1, y1 = box
    m = 8 * N
    sx, sy = (m - 1) / max(1e-6, x1 - x0), (m - 1) / max(1e-6, y1 - y0)
    rings, ring, at = [], [], None
    for t in d:
        if t[0] == "M":
            if len(ring) > 2: rings.append(ring)
            ring, at = [t[1:3]], t[1:3]
        elif t[0] == "L":
            ring.append(t[1:3]); at = t[1:3]
        elif t[0] == "C":
            a, b, e = t[1:3], t[3:5], t[5:7]
            for k in range(1, 9):
                u = k / 8
                v = 1 - u
                ring.append(tuple(v ** 3 * p + 3 * v * v * u * q + 3 * v * u * u * r + u ** 3 * s for p, q, r, s in zip(at, a, b, e)))
            at = e
    if len(ring) > 2: rings.append(ring)
    a = np.zeros((m, m), np.uint8)
    if rings:
        cv2.fillPoly(a, [np.round(np.array([((x - x0) * sx, (y - y0) * sy) for x, y in r]) * 16).astype(np.int32) for r in rings], 255, cv2.LINE_8, 4)
    return cv2.resize(a, (N, N), interpolation=cv2.INTER_AREA).astype(np.float32) / 255


SEEN: dict = {}


def read(q):
    """(letter, bold, size, x of its origin, y of its line, x where the next one starts, difference) of a path, or None."""
    if not q.fill or q.stroke or q.alpha < 0.5 or len(q.d) < 5:
        return None
    w, h = q.x1 - q.x0, q.y1 - q.y0
    if not (4 < max(w, h) < 160 and min(w, h) > 0.4):
        return None
    ch, bold, bounds, adv, pics, shape = ready()
    s = max(w, h)
    key = (round(w / h, 2), tuple(round(v / s, 2) for t in q.d if len(t) > 1 for v in (t[-2] - q.x0, t[-1] - q.y0)))
    if key not in SEEN:
        near = np.where(np.abs(shape - np.log(w / h)) < 0.07)[0]
        if not len(near):
            SEEN[key] = None
        else:
            diff = np.abs(pics[near] - outline(q.d, (q.x0, q.y0, q.x1, q.y1))).mean(axis=(1, 2))
            k = int(diff.argmin())
            SEEN[key] = int(near[k]), float(diff[k])
    hit = SEEN[key]
    if hit is None or hit[1] > NEAR:
        return None
    k, diff = hit
    x0, y0, x1, y1 = bounds[k]
    em = float(h / (y1 - y0) if h > w else w / (x1 - x0))
    x = q.x0 - float(x0) * em
    return str(ch[k]), bool(bold[k]), em, x, q.y1 + float(y0) * em, x + float(adv[k]) * em, diff


def main():
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "robotics" / "course-index"))
    import gen_data
    import objects as ob
    import pypdfium2 as pdfium
    for i in sys.argv[1:]:
        pdf = pdfium.PdfDocument(str(gen_data.deck_pdf(next(x for x in gen_data.DECKS if x["id"] == i))))
        far, left, count = Counter(), Counter(), 0
        for n in range(len(pdf)):
            text = []
            for q in ob.objects(pdf[n]):
                if not isinstance(q, ob.Path): continue
                g = read(q)
                if g:
                    count += 1
                    text.append(g[0])
                    far[round(g[6], 2)] += 1
                elif q.fill and not q.stroke and len(q.d) > 14 and 8 < max(q.x1 - q.x0, q.y1 - q.y0) < 60:
                    left[(n + 1, len(q.d), round(q.x1 - q.x0), round(q.y1 - q.y0))] += 1
            print(i, n + 1, "".join(text)[:150])
        print(i, count, "letters; difference:", sorted(far.items()), "; not letters:", left.most_common(20))


if __name__ == "__main__":
    main()
