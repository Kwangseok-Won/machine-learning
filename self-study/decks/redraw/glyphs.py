"""Check and correct a line that ocr.py read, by setting it again in the deck's own typeface and comparing letter by letter.

The recognizer mixes up letters that look alike (뿔 and 빨) and drops marks it does not know (a raised digit, a Greek
letter). A slide is set by a browser in open fonts, so the same font at the same size gives the same letters: where the
picture of a letter fits another one of the font better, that one is right.

Fonts (SIL Open Font License, from github.com/google/fonts, not in git) in the folder OCR_FONTS (default fonts/ beside
this file): IBMPlexSansKR-Regular/-Medium/-SemiBold/-Bold, GowunBatang-Regular/-Bold, IBMPlexMono-Regular/-Medium,
NanumGothicCoding-Regular."""
from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

FOLDER = Path(os.environ.get("OCR_FONTS") or Path(__file__).resolve().parent / "fonts")
PX = 26  # pixels per em at which letters are compared
SS = 4  # each of them is drawn this many times larger and averaged
TOP, BOTTOM = 0.95, 0.30  # the cell of a letter reaches this far over and under the baseline, in ems

HANGUL = [chr(c) for c in range(0xAC00, 0xD7A4)]
HANGUL = [h for h in HANGUL if len(h.encode("cp949", "ignore")) == 2 and h.encode("cp949")[0] >= 0xB0 and h.encode("cp949")[1] >= 0xA1]  # the 2,350 common syllables
LATIN = [chr(c) for c in range(33, 127)]
SIGNS = list("·•→←↔⇒×÷±−…°′″²³¹⁰⁴⁵⁶⁷⁸⁹⁻⁺ᵀᵢⱼₖₙ₀₁₂₃₄₅₆₇₈₉½¼¾≤≥≠≈∝∞∂∇∑∏∫√∈∅∩∪∥‖†‡αβγδεζηθικλμνξπρστυφχψωΓΔΘΛΞΠΣΦΨΩϕµ①②③④⑤⑥⑦⑧⑨⑩㉮㉯㉰㉱“”‘’「」『』〈〉《》│├└─▶▼▲◀○●◎■□★☆✓✗ㄱㄴㄷㄹㅁㅂㅅㅇㅈ")
SANS = ["IBMPlexSansKR-Medium.ttf", "IBMPlexSansKR-Regular.ttf", "IBMPlexSansKR-SemiBold.ttf", "IBMPlexSansKR-Bold.ttf"]
SERIF = ["GowunBatang-Regular.ttf", "GowunBatang-Bold.ttf"]
MONO = ["IBMPlexMono-Regular.ttf", "IBMPlexMono-Medium.ttf"]


@lru_cache(maxsize=64)
def font(name, px):
    return ImageFont.truetype(str(FOLDER / name), px)


@lru_cache(maxsize=64)
def cmap(name):
    from fontTools.ttLib import TTFont
    return frozenset(TTFont(str(FOLDER / name), fontNumber=0, lazy=True).getBestCmap())


@lru_cache(maxsize=60000)
def advance(name, ch):
    return font(name, 1000).getlength(ch) / 1000


@lru_cache(maxsize=200000)
def cell(name, ch, q=0):
    """The cell of a letter at PX pixels an em, its origin q quarters of a pixel right of a pixel's edge: (array, x of
    its left edge from the origin). Rows run from TOP over the baseline to BOTTOM under it."""
    f = font(name, PX * SS)
    w = max(1, int(np.ceil(advance(name, ch) * PX)) + 2)
    h = int(round(TOP * PX)) + int(round(BOTTOM * PX))
    im = Image.new("L", (w * SS, h * SS), 0)
    ImageDraw.Draw(im).text((SS + q * SS / 4, int(round(TOP * PX)) * SS), ch, font=f, fill=255, anchor="ls")
    return (np.asarray(im, np.float32).reshape(h, SS, w, SS).mean(axis=(1, 3)) / 255), -1


@lru_cache(maxsize=256)
def stacks(fonts, korean, q):
    """The letters a chain of fonts can set (the common syllables, or Latin letters, digits and signs), by the width of
    their cell: [(width, letters, their cells as rows of unit length)]."""
    by: dict = {}
    for ch in HANGUL if korean else LATIN + SIGNS:
        name = holder(fonts, ch)
        if name:
            g = cell(name, ch, q)[0]
            by.setdefault(g.shape[1], []).append((ch, g.ravel()))
    out = []
    for w, rows in by.items():
        a = np.stack([g for _, g in rows])
        out.append((w, [ch for ch, _ in rows], a / np.maximum(np.linalg.norm(a, axis=1, keepdims=True), 1e-3)))
    return out


@lru_cache(maxsize=60000)
def bearing(name, ch):
    """White between the origin and the letter's first ink, in pixels at PX an em."""
    im = Image.new("L", (300, 220), 0)
    ImageDraw.Draw(im).text((100, 150), ch, font=font(name, 100), fill=255, anchor="ls")
    cols = np.nonzero((np.asarray(im) > 90).any(axis=0))[0]
    return (cols[0] - 100) / 100 * PX if len(cols) else 0.0


def cover(crop, ground, color):
    """How much of every pixel is ink, 0..1."""
    v = np.array(color, float) - np.array(ground, float)
    n = float((v * v).sum())
    if n < 200:
        return None
    return np.clip(((crop.astype(np.float32) - np.array(ground, np.float32)) * v.astype(np.float32)).sum(axis=2) / n, 0, 1).astype(np.float32)


class Line:
    """The ink of one line, resampled to PX pixels an em with its baseline on the edge between two rows (row `base`)."""

    ABOVE = 3 * PX + int(round(TOP * PX))  # rows over the baseline
    BELOW = 3 * PX + int(round(BOTTOM * PX))

    def __init__(self, ink, em, base):
        self.raw, self.em, self.k = ink, em, PX / em
        self.set_base(base)

    def set_base(self, base):
        """base: the baseline's row in the picture's own pixels, with fractions."""
        self.raw_base = base
        k, h, w = self.k, *self.raw.shape
        m = int(np.ceil(max(self.ABOVE, self.BELOW, 3 * PX) / k)) + 4
        pic = Image.fromarray(np.pad(self.raw, m))
        W = int(np.ceil(w * k)) + 6 * PX
        box = (m - 3 * PX / k, m + base - self.ABOVE / k, m - 3 * PX / k + W / k, m + base + self.BELOW / k)
        need = max(0, box[2] - pic.width, box[3] - pic.height)
        if need > 0:
            pic = Image.fromarray(np.pad(self.raw, ((m, m + int(need) + 2), (m, m + int(need) + 2))))
        self.big = np.asarray(pic.resize((W, self.ABOVE + self.BELOW), Image.Resampling.BOX, box=box), np.float32).copy()
        self.base = self.ABOVE - 3 * PX
        self.cols = np.nonzero((self.big[2 * PX:-2 * PX, 3 * PX:-3 * PX] > 0.35).any(axis=0))[0]

    def island(self, center):
        """The first and last column of the ink that stands at `center`, for a letter none of the fonts has."""
        cols = self.cols
        if not len(cols):
            return center - 0.25 * PX, center + 0.25 * PX
        i = int(np.abs(cols - center).argmin())
        a = b = i
        while a > 0 and cols[a] - cols[a - 1] <= 1:
            a -= 1
        while b < len(cols) - 1 and cols[b + 1] - cols[b] <= 1:
            b += 1
        return float(cols[a]), float(cols[b] + 1)

    def fit(self, name, ch, x, reach=2, up=1):
        """Best place of the letter near origin x: (score, x of the origin, row shift)."""
        best = (-1.0, x, 0)
        y = self.base - int(round(TOP * PX)) + 3 * PX
        for q in range(4):
            g, left = cell(name, ch, q)
            h, w = g.shape
            x0 = max(0, int(np.floor(x)) + left + 3 * PX - reach)
            part = self.big[y - up:y + h + up, x0:x0 + w + 2 * reach]
            if part.shape[0] < h or part.shape[1] < w:
                continue
            num = cv2.matchTemplate(part, g, cv2.TM_CCORR)
            own = cv2.matchTemplate(part * part, np.ones_like(g), cv2.TM_CCORR)
            r = num / np.sqrt(np.maximum(own, 1e-2) * max(float((g * g).sum()), 1e-2))
            _, v, _, at = cv2.minMaxLoc(r)
            if v > best[0]:
                best = (float(v), x0 - 3 * PX - left + at[0] + q / 4, at[1] - up)
        return best

    def alone(self, x0, x1):
        """This line with nothing but the ink between two columns: for a letter that is missing between two others."""
        other = Line.__new__(Line)
        other.__dict__.update(self.__dict__)
        other.big = self.big.copy()
        other.big[:, :max(0, int(np.floor(x0)) + 3 * PX)] = 0
        other.big[:, int(np.ceil(x1)) + 3 * PX:] = 0
        return other

    def raised(self, first, last):
        """Whether the ink of a letter's place stands over the line like an exponent: its lower edge lies far over the baseline."""
        a, b = int(first) + 3 * PX, int(last) + 3 * PX
        rows = np.nonzero((self.big[3 * PX:, a:b] > 0.4).any(axis=1))[0]
        if not len(rows):
            return False
        low, high = self.base - rows[-1] - 1, self.base - rows[0]  # over the baseline, in pixels
        return low > 0.2 * PX and high - low > 0.2 * PX and high > 0.52 * PX

    def rivals(self, fonts, korean, x, reach=1, up=1, top=4):
        """The letters that fit best at origin x: [(score, letter, origin, row shift)]. With reach 0 only the quarters of a pixel
        around x are tried."""
        y = self.base - int(round(TOP * PX)) + 3 * PX
        h = int(round(TOP * PX)) + int(round(BOTTOM * PX))
        best: dict = {}
        steps = [(int(np.floor(x)) + dx, q) for dx in range(-reach, reach + 1) for q in range(4)] if reach else \
                [(int(np.floor(v)), int(round((v - np.floor(v)) * 4)) % 4) for v in (x - 0.25, x, x + 0.25)]
        for q in {q for _, q in steps}:
            for w, names, g in stacks(tuple(fonts), korean, q):
                parts, at = [], []
                for px in [p for p, r in steps if r == q]:
                    for dy in range(-up, up + 1):
                        x0 = max(0, px - 1 + 3 * PX)
                        part = self.big[y + dy:y + dy + h, x0:x0 + w]
                        if part.shape == (h, w):
                            parts.append(part.ravel())
                            at.append((x0 + 1 - 3 * PX + q / 4, dy))
                if not parts:
                    continue
                v = np.stack(parts)
                r = (v / np.maximum(np.linalg.norm(v, axis=1, keepdims=True), 0.1)) @ g.T
                place = r.argmax(axis=0)
                peak = r[place, np.arange(r.shape[1])]
                for j in np.argsort(-peak)[:top]:
                    if peak[j] > best.get(names[j], (0,))[0]:
                        best[names[j]] = (float(peak[j]), names[j], *at[place[j]])
        return sorted(best.values(), key=lambda o: -o[0])[:top]

    def duel(self, a, b):
        """Two letters (font, letter, origin, row shift) for one place: their squared errors where they differ. Both are set
        at one origin, so that the strokes they share cancel out, once at the best place of each."""
        h = int(round(TOP * PX)) + int(round(BOTTOM * PX))
        W = int(2.2 * PX)
        out = []
        for _, _, x, dy in (a, b):
            x0 = int(np.floor(x)) - 2
            q = int(round((x - np.floor(x)) * 4)) % 4
            y = self.base - int(round(TOP * PX)) + 3 * PX + dy
            ink = self.big[y:y + h, max(0, x0 + 3 * PX):max(0, x0 + 3 * PX) + W]
            pics = []
            for name, ch, _x, _dy in (a, b):
                g, left = cell(name, ch, q)
                pic = np.zeros((h, W), np.float32)
                c = int(np.floor(x)) + left - x0
                pic[:, c:c + g.shape[1]] = g[:, :W - c]
                pics.append(pic)
            if ink.shape != pics[0].shape:
                continue
            away = np.abs(pics[0] - pics[1])
            away = away * (away > 0.2)
            out.append((float((away * (ink - pics[0]) ** 2).sum()), float((away * (ink - pics[1]) ** 2).sum())))
        return (min(o[0] for o in out), min(o[1] for o in out)) if out else (1.0, 1.0)


def holder(fonts, ch):
    return next((f for f in fonts if ord(ch) in cmap(f)), None)


def track(line, fonts, word, centers=None, x=None, up=1):
    """Follow the letters of a word: [[score, letter, font, origin, row shift, middle, width in ems]]. centers: the middles
    the recognizer names."""
    out = []
    for i, ch in enumerate(word):
        name = holder(fonts, ch)
        if name is None:
            a, b = line.island(centers[i] if centers else (x or 0) + 0.3 * PX)
            out.append([None, ch, None, a - 0.04 * PX, 0, centers[i] if centers else a, (b - a) / PX + 0.08])
            x = b + 0.04 * PX
            continue
        a = advance(name, ch) * PX
        s, at, dy = line.fit(name, ch, x, 2, up) if x is not None else (-1, 0, 0)
        if s < 0.9 and centers:
            t = line.fit(name, ch, centers[i] - a / 2, int(0.4 * PX), up)
            if t[0] > s + 0.04 and not (out and out[-1][0] and out[-1][0] > 0.85 and t[1] < out[-1][3] + 0.8 * out[-1][6] * PX):
                s, at, dy = t
        out.append([s, ch, name, at, dy, centers[i] if centers else at + a / 2, a / PX])
        x = at + a if s > 0.6 or x is None else x + a
    return out


def style(line, families, words, centers, starts, smooth=False):
    """The font of every word: for each family the mean fit of its best weight over all words; the family that fits best
    wins, then each word takes the weight that fits it best. smooth: a change between plain and bold must pay for itself
    (small pictures). Returns (mean fit, family, [(fit, weight, fonts, tracked letters)])."""
    best = None
    for fam in families:
        rows = []
        for w, c, x in zip(words, centers, starts):
            tries = []
            for k, name in enumerate(fam["fonts"]):
                chain = [name, *fam.get("more", [])]
                first = holder(chain, w[0])
                at = x - bearing(first, w[0]) if first else x
                t = track(line, chain, w, c, at)
                v = [q[0] for q in t if q[0] is not None]
                tries.append((float(np.mean(v)) if v else 0.0, k, chain, t))
            rows.append(tries)
        if smooth and len(fam["fonts"]) > 1:
            classes = [[k for k, f in enumerate(fam["fonts"]) if ("Bold" in f) == bold] for bold in (False, True)]
            tops = [[max((r[k] for k in ks), key=lambda q: (q[0], -q[1])) for ks in classes] for r in rows]
            cost, back = [0.0, 0.0], []
            for w, top in zip(words, tops):  # the cheapest way through plain and bold
                step = []
                for c in (0, 1):
                    stay, turn = cost[c], cost[1 - c] + 0.06
                    step.append((min(stay, turn) + (1 - top[c][0]) * min(len(w), 6) ** 0.5, c if stay <= turn else 1 - c))
                cost = [q[0] for q in step]
                back.append([q[1] for q in step])
            c = int(cost[1] < cost[0])
            picks = []
            for top, b in zip(reversed(tops), reversed(back)):
                picks.append(top[c])
                c = b[c]
            picks.reverse()
        else:
            picks = [max(r, key=lambda q: (q[0], -q[1])) for r in rows]
        n = sum(len(w) for w in words)
        mean = sum(p[0] * len(w) for p, w in zip(picks, words)) / max(n, 1)
        if best is None or mean > best[0]:
            best = (mean, fam["name"], picks)
    return best


# Letters of one shape: the recognizer's reading of the context decides between them, the picture only when it is clear.
TWINS = [set("lI|1"), set("O0oο"), set("-–−—"), set("·.•"), set("'’′‘"), set("xX×"), set('"”“″'), set("vν"), set("uυ"), set("Bβ"), set("ΣE∑"), set("cC"), set("sS"), set("zZ"), set("wW"), set("pρ"), set("kκ"), set("µμ"), set("ㅣ|l"), set("ΔA∆"), set("5S"), set("*×")]
FAMILIES = [
    {"name": "sans", "fonts": SANS, "drop": 0.0},
    {"name": "serif", "fonts": SERIF, "more": ["IBMPlexSansKR-Regular.ttf"], "drop": 0.1},
    {"name": "mono", "fonts": ["IBMPlexMono-Regular.ttf", "IBMPlexMono-Medium.ttf", "IBMPlexMono-SemiBold.ttf"], "more": ["NanumGothicCoding-Regular.ttf", "IBMPlexSansKR-Regular.ttf"], "drop": 0.0},
]


ALTS: dict = {}  # syllables that fit nearly as well as the one read, by the origin of the letter in the line
LOG: list = []  # what better() weighed: (letter, rival, fit, the rival's fit, error ratio)


def twins(a, b):
    return a == b or any(a in t and b in t for t in TWINS)


def better(line, fonts, letter, up=1, floor=None, trust=None):
    """The letter that fits best at the place of `letter`: the same one unless another is clearly better. floor: where the
    letter before it ends."""
    s, ch, name, at, dy, mid, _ = letter
    if name is None or s >= 0.985:  # a letter of another font (Greek in most of them): the recognizer's word stands
        return letter
    korean = "가" <= ch <= "힣"
    if s > 0.8:
        options = line.rivals(fonts, korean, at, 0, 0)
        if s < 0.9:
            options += line.rivals(fonts, not korean, at, 1, up)
    else:
        if floor is not None:  # perhaps only the ink of a neighbor is in the way
            a = advance(name, ch) * PX
            v, x, shift = line.alone(floor - 0.03 * PX, max(floor, at) + a + 0.05 * PX).fit(name, ch, max(floor, at), int(0.12 * PX), up)
            if v > 0.86 and x > floor - 0.12 * PX:
                return [v, ch, name, x, shift, mid, advance(name, ch)]
        # it is not this letter: look around the place the recognizer named
        half = int(0.45 * PX)
        options = [o for k in (False, True) for o in line.rivals(fonts, k, mid - 0.3 * PX, half, up, 12)]
        options = [o for o in options if abs(o[2] + advance(holder(fonts, o[1]), o[1]) * PX / 2 - mid) < 0.42 * PX and (floor is None or o[2] > floor - 0.14 * PX)]
    options.sort(key=lambda o: -o[0])
    if korean:
        ALTS[round(at, 2)] = "".join(dict.fromkeys(c for v, c, *_ in options[:6] if c != ch and v > s - 0.07 and "가" <= c <= "힣"))
    for v, c, x, shift in options[:3]:
        if c == ch or v < s + 0.004:
            continue
        k = holder(fonts, c)
        if s <= 0.8:
            if v > max(0.86, s + 0.1):
                return [v, c, k, x, shift, mid, advance(k, c)]
            continue
        v, x, shift = max((v, x, shift), line.fit(k, c, x, 1, 1))
        mine, its = line.duel((name, ch, at, dy), (k, c, x, shift))
        LOG.append((ch, c, round(s, 3), round(v, 3), round(its / max(mine, 1e-6), 2), trust and round(trust, 3)))
        if its < (0.3 if trust is not None and trust > 0.9 else 0.4) * mine and mine > 0.3 and v > (0.9 if s > 0.7 else 0.86):
            return [v, c, k, x, shift, mid, advance(k, c)]
    return letter


def level(line, fonts, words, centers):
    """Put the line's baseline where its letters fit best, to a fifth of a pixel."""
    some = []
    for w, c in zip(words, centers):
        for ch, m in list(zip(w, c))[:4]:
            name = holder(fonts, ch)
            if name and ch not in ".,·-−–—_'":
                some.append((name, ch, m - advance(name, ch) * PX / 2))
        if len(some) >= 9:
            break
    if not some:
        return
    votes = [line.fit(n, ch, x, int(0.3 * PX), 4) for n, ch, x in some]
    good = [v for v in votes if v[0] > 0.75] or votes
    start = line.raw_base + float(np.median([v[2] for v in good])) / line.k
    best = None
    for shift in (0, -0.6, -0.4, -0.2, 0.2, 0.4, 0.6):
        line.set_base(start + shift / line.k)
        s = float(np.mean([line.fit(n, ch, v[1], 1, 0)[0] for (n, ch, _), v in zip(some, votes)]))
        if best is None or s > best[0]:
            best = (s, shift)
    line.set_base(start + best[1] / line.k)


def settle(line, picks, up=1, blank=0.14, trust=None):
    """Read a line whose words are tracked: every letter against its rivals, every gap for a letter that is missing.
    Returns [[score, letter, font, origin, blanks before it]]."""
    out = []
    end = None
    seen = 0
    for w, (_, _, fonts, tracked) in enumerate(picks):
        for i, letter in enumerate(tracked):
            if letter[2] and end is not None and letter[3] - end < -0.4 * letter[6] * PX:
                # two like letters at one place: the second stands behind the first, or the recognizer saw one twice
                s, x, shift = line.fit(letter[2], letter[1], end, int(0.2 * PX), up)
                if s < 0.86:
                    seen += 1
                    continue
                letter = [s, letter[1], letter[2], x, shift, letter[5], letter[6]]
            sure = trust[seen] if trust else None
            letter = better(line, fonts, letter, up, end, sure)
            seen += 1
            s, ch, name, at, dy, _mid, a = letter
            a *= PX
            if out and end is not None:
                # ink between the last letter and this one: a letter the recognizer dropped
                stop = at + (max(-0.05 * PX, bearing(name, ch)) if name else 0) - 0.03 * PX
                for v, c, x, k in missing(line, fonts, end, stop, up):
                    out.append([v, c, k, x, gap(x - end, blank)])
                    end = x + advance(k, c) * PX
            out.append([s, ch, name, at, gap(at - end, blank) if out and end is not None else 0, sure])
            end = at + a
    # ink behind the last letter
    if end is not None and picks and len(line.cols):
        for v, c, x, k in missing(line, picks[-1][2], end, line.cols[-1] + 2, up):
            out.append([v, c, k, x, gap(x - end, blank)])
            end = x + advance(k, c) * PX
    for letter in out:
        if (letter[0] is None or letter[0] < 0.8) and letter[1] in HIGH and line.raised(*line.island(letter[3] + 0.25 * PX)):
            letter[1] = HIGH[letter[1]]
            letter[0] = max(letter[0] or 0, 0.8)
    return out


HIGH = dict(zip("0123456789+-−TtOo°", "⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁻ᵀᵀ⁰⁰°"))


def missing(line, fonts, end, stop, up=1):
    """The letters in the ink between a letter's end and the next one's first column: [(score, letter, origin, font)]."""
    found = []
    while stop - end > 0.1 * PX and len(found) < 9:
        cols = line.cols[(line.cols >= end - 0.02 * PX) & (line.cols < stop)]
        if len(cols) < 2:
            break
        if cols[-1] >= stop - 1 and len(cols) == cols[-1] - cols[0] + 1 and np.isin(cols[-1] + np.arange(1, 4), line.cols).all():
            break  # this ink runs on into the next letter: it is a part of it
        only = line.alone(max(end - 0.02 * PX, cols[0] - 1), stop)
        best = []
        for korean in (False, True):
            if korean and stop - cols[0] < 0.6 * PX:
                continue
            for v, c, x, _ in only.rivals(fonts, korean, cols[0] - 0.1 * PX, int(0.16 * PX), up, 10):
                k = holder(fonts, c)
                first = x + bearing(k, c)
                if abs(first - cols[0]) < 0.1 * PX and x + advance(k, c) * PX < stop + 0.2 * PX:
                    best.append((v, c, x, k))
        best.sort(key=lambda o: -o[0])
        if not best or best[0][0] < 0.84:
            break
        found.append(best[0])
        end = best[0][2] + advance(best[0][3], best[0][1]) * PX
    return found


def gap(px, blank):
    return px / PX if px > blank * PX else 0


def write(letters, mono=False):
    """The text of settled letters, with their blanks (as many as the width asks for in a mono face)."""
    out = ""
    for s, ch, name, at, g, *_ in letters:
        if g:
            out += " " * (max(1, round(g / 0.6)) if mono else 1)
        out += ch
    return out


def sizes(words, mids, height_em):
    """Guesses for the em of a line in pixels: from the distances between the letters of its words, and from its height."""
    got = []
    for w, m in zip(words, mids):
        if len(w) >= 3:
            wide = sum((advance(SANS[1], a) if ord(a) in cmap(SANS[1]) else 0.55) / 2 + (advance(SANS[1], b) if ord(b) in cmap(SANS[1]) else 0.55) / 2 for a, b in zip(w, w[1:]))
            got.append(((m[-1] - m[0]) / wide, len(w)))
    n = sum(g[1] for g in got)
    if n >= 8:
        return sum(g[0] * g[1] for g in got) / n, 0.045
    return height_em, 0.13


def face(ink, ems, base, words, mids, families):
    """The size, the family and the baseline that fit a handful of letters of a line best: [(fit, em, family, baseline)]."""
    flat = [(ch, m) for w, ms in zip(words, mids) for ch, m in zip(w, ms) if ch not in ".,·-−–—_':;`\"~|()[]"]
    if not flat:
        flat = [(ch, m) for w, ms in zip(words, mids) for ch, m in zip(w, ms)]
    pick = flat[::max(1, len(flat) // 8)][:9]
    out = []

    def trial(em, fam, at):
        line = Line(ink, em, at)
        best = (-1.0, at)
        for name in {fam["fonts"][0], fam["fonts"][min(2, len(fam["fonts"]) - 1)]}:
            chain = [name, *fam.get("more", [])]
            v = []
            for ch, m in pick:
                k = holder(chain, ch)
                if k:
                    v.append(line.fit(k, ch, m * line.k - advance(k, ch) * PX / 2, int(0.32 * PX), 4))
            if v:
                good = sorted(v, key=lambda q: -q[0])[:max(1, round(0.7 * len(v)))]
                best = max(best, (float(np.mean([q[0] for q in good])), at + float(np.median([q[2] for q in good])) / line.k))
        return best

    for fam in families:
        tries = [(*trial(em, fam, base(em)), em) for em in ems]
        fit, at, em = max(tries)
        step = (ems[1] - ems[0]) / 2 if len(ems) > 1 else 0
        for d in (-step, step) if step else ():
            v = (*trial(em + d, fam, at), em + d)
            if v[0] > fit:
                fit, at, em = v
        out.append((fit - fam.get("rare", 0), em, fam, at))
    return sorted(out, key=lambda q: -q[0])


PLAIN = "IBMPlexSansKR-Regular.ttf"


@lru_cache(maxsize=60000)
def mass(ch):
    """The ink of a letter in the plain sans, in pixels at PX an em."""
    return float(cell(PLAIN, ch)[0].sum()) if ord(ch) in cmap(PLAIN) else 0.0


def weight(line, letters, tint=None):
    """The ink of a word against that of the same word in the plain sans: about 1.0 to 1.4 for plain and medium letters, 1.55 to
    1.9 for bold ones. Blur moves ink but adds none, so this holds on small JPEGs, where a blurred thin letter fits a bold
    font best. tint: ground, line color and the word's own color, when that is known."""
    own = [q for q in letters if q[2] and mass(q[1])]
    if not own:
        return None
    x0, x1 = own[0][3], own[-1][3] + advance(own[-1][2], own[-1][1]) * PX
    y = line.base - int(round(TOP * PX)) + 3 * PX
    h = int(round(TOP * PX)) + int(round(BOTTOM * PX))
    ink = float(line.big[y:y + h, max(0, int(round(x0)) + 3 * PX):int(round(x1)) + 3 * PX].sum())
    if tint:  # the line's coverage was measured with the color of its darkest letters
        ground, color, mine = (np.array(v, float) for v in tint)
        v = color - ground
        ink /= max(0.3, float(((mine - ground) * v).sum() / max((v * v).sum(), 1)))
    return ink / sum(mass(q[1]) for q in own)


def read_line(crop, ems, base, ground, color, text, centers, smooth=False, families=None, trust=None):
    """Settle a recognized line. crop: the line's picture; ems: its possible sizes, base: its baseline (a number, or a
    function of the size), in the picture's pixels; text and centers: what ocr.spaced and ocr.read give.
    Returns {text, family, letters, mean, em, base, words} or None."""
    ink = cover(crop, ground, color)
    words = text.split()
    if ink is None or not words or sum(map(len, words)) != len(centers):
        return None
    mids, k = [], 0
    for w in words:
        mids.append(centers[k:k + len(w)])
        k += len(w)
    best = None
    if isinstance(ems, (list, tuple)):
        found = face(ink, ems, base, words, mids, families or FAMILIES)
        plans = [(em, fam, at) for fit, em, fam, at in found if fit > found[0][0] - 0.012]
    else:
        plans = [(ems, fam, base + fam["drop"] * ems) for fam in families or FAMILIES]
    if plans:
        for em, fam, at in plans:
            line = Line(ink, em, at)
            cen = [[p * line.k for p in m] for m in mids]
            level(line, [fam["fonts"][0], *fam.get("more", [])], words, cen)
            starts = []
            for m in cen:
                cols = line.cols[line.cols >= m[0] - 0.64 * PX]
                starts.append(float(cols[0]) if len(cols) else m[0] - 0.5 * PX)
            v = style(line, [fam], words, cen, starts, smooth)
            if best is None or v[0] > best[0]:
                best = (*v, line)
    mean, fam, picks, line = best
    letters = settle(line, picks, trust=trust)
    return {"text": write(letters, fam == "mono"), "family": fam, "letters": letters, "mean": mean, "em": line.em, "base": line.raw_base, "line": line}
