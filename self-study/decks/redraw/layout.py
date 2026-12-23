"""Slide page -> blocks: title, lede, tables, cards, code, terms, text and figures (SVG).

Everything is found from two exact sources: the text runs of the PDF's text layer and the flat-colored shapes of the
page picture. Whatever is not recognized as text furniture stays a figure: its shapes and labels are drawn again as
they stand, so a missed rule costs looks and never content."""
from __future__ import annotations

import html
import re
import unicodedata
from dataclasses import dataclass, field

import cv2
import numpy as np

import labels
import ocr
import pagekit as pk
import shapes as sh
import textkit as tk

BOLD = 0.095      # stem width in ems from which a run counts as bold
BULLET = re.compile(r"^\s*(?:[•▪◦‣·∙]|[-–—]\s|[①-⑳㉠-㉭ⓐ-ⓩ➊-➓]|\(?\d{1,2}[.)]\s|[가나다라마바사]\s)")
# a line that ends like this goes on: particles, connectives, open marks
GOES_ON = re.compile(r"(?:[을를은는에의로고며면서도와과한할된될인게여해,·→(\-+=×]|부터|까지|처럼|보다|지만|하는|있는|없는|같은)$")
CODE_LINE = re.compile(r"^(?:def |class |return\b|import |from \w+ import|for .+:|while .+:|if .+:|else:|elif .+:|try:|with .+:|print\(|@\w+|\$ |#|\"\"\")"
                       r"|^[\w.\[\], ]+ [-+*/@]?= .+|\w\(.*\)?$|^[)\]}]+,?$")
PLAIN_CODE = re.compile(r"^(?:def |class |return\b|import |from \w+ import|(?:for|while|if|elif|with) .+:|else:|try:|@\w+|# |\"\"\")|^[\w.\[\], ]+ [-+*/@]?= \S|^[a-z_][\w.]*\(.*\)$")
# advance widths of the proportional faces of these decks, in ems (IBM Plex Sans KR; the serif is close)
WIDTH = {" ": 0.236, "\xa0": 0.236, ".": 0.285, ",": 0.285, ":": 0.285, ";": 0.285, "'": 0.23, "|": 0.31, "!": 0.29, "(": 0.33, ")": 0.33, "[": 0.33, "]": 0.33,
         "-": 0.40, "·": 0.285, "/": 0.38, "i": 0.26, "l": 0.28, "j": 0.27, "t": 0.36, "f": 0.34, "r": 0.38, "s": 0.50, "c": 0.51, "m": 0.88, "w": 0.77,
         "M": 0.80, "W": 0.92, "I": 0.41, "_": 0.55, '"': 0.41, "%": 0.90, "→": 1.0, "×": 0.6}


def mono(r):
    """Is the run set in a fixed-width face? None when its width cannot tell."""
    if "mono" not in r.tags:
        s = clean(r.text).strip()
        res = None
        if len(s) >= 3 and "ink" in r.tags:
            w = (r.tags["ink"][2] - r.tags["ink"][0]) / r.fs
            wide = sum(1 for ch in s if tk.adv(ch) == 1)
            plain = sum(WIDTH.get(ch, 0.66 if ch.isupper() else 0.56 if ch.isascii() else 0.892) for ch in s) - 0.1
            fixed = [(len(s) - wide) * 0.6 + wide * k - 0.12 for k in ((0.892, 1.0, 1.2) if wide else (0,))]
            d, p = min(abs(w - f) for f in fixed), abs(w - plain)
            apart = min(abs(plain - f) for f in fixed)
            if apart > 0.3 and abs(d - p) > 0.12:
                res = bool(d < p)
        r.tags["mono"] = res
    return r.tags["mono"]


CIRCLED = re.compile(r"^[①-⑳㉠-㉭ⓐ-ⓩ➊-➓]+$")


@dataclass
class Shape:
    i: int
    x0: float; y0: float; x1: float; y1: float
    kind: str
    rgb: tuple
    fa: float
    a: float
    rx: float = 0

    @property
    def w(self): return self.x1 - self.x0
    @property
    def h(self): return self.y1 - self.y0


@dataclass
class Card:
    x0: float; y0: float; x1: float; y1: float
    fill: tuple | None
    border: tuple | None = None
    accent: tuple | None = None
    parts: list = field(default_factory=list)
    role: str = ""
    rx: float = 0

    @property
    def w(self): return self.x1 - self.x0
    @property
    def h(self): return self.y1 - self.y0


@dataclass
class Block:
    kind: str
    x0: float; y0: float; x1: float; y1: float
    html: str = ""
    runs: list = field(default_factory=list)
    data: dict = field(default_factory=dict)


def bb(o): return (o.x0, o.y0, o.x1, o.y1)
def area(b): return max(0, b[2] - b[0]) * max(0, b[3] - b[1])
def light(rgb): return 0.299 * rgb[0] + 0.587 * rgb[1] + 0.114 * rgb[2]


def within(b, a, tol=1.0):
    return b[0] >= a[0] - tol and b[1] >= a[1] - tol and b[2] <= a[2] + tol and b[3] <= a[3] + tol


def gaps(a, b):
    return max(a[0] - b[2], b[0] - a[2], 0), max(a[1] - b[3], b[1] - a[3], 0)


def overlap(a, b):
    return max(0, min(a[2], b[2]) - max(a[0], b[0])) * max(0, min(a[3], b[3]) - max(a[1], b[1]))


def union(boxes):
    boxes = list(boxes)
    return (min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes))


def center_in(r, box, tol=0.0):
    return box[0] - tol <= (r.x0 + r.x1) / 2 <= box[2] + tol and box[1] - tol <= (r.y0 + r.y1) / 2 <= box[3] + tol


def esc(t): return html.escape(t, quote=False)


def clean(t): return t.replace("\xa0", " ").replace("\u200b", "")


# ---------------------------------------------------------------------- colors
def tone(rgb, ground=(255, 255, 255)):
    """The class letter of a text color: '' for the ink, t teal, o orange, r red, g gray, y gold, b blue, v violet."""
    r, g, b = (int(v) for v in rgb)
    hi, lo = max(r, g, b), min(r, g, b)
    if hi - lo <= 26 or (hi < 60):
        if light(rgb) > 200 and light(ground) < 140:
            return ""  # white letters on a dark ground: the box decides
        return "g" if light(rgb) >= 78 else ""
    h = (0 if hi == lo else (60 * ((g - b) / (hi - lo)) if hi == r else 60 * (2 + (b - r) / (hi - lo)) if hi == g else 60 * (4 + (r - g) / (hi - lo)))) % 360
    if h < 18 or h >= 330: return "r"
    if h < 36: return "o"
    if h < 70: return "y"
    if h < 160: return "l"
    if h < 200: return "t"
    if h < 255: return "b"
    return "v"


# ---------------------------------------------------------------------- lines
def split_lines(runs, maxgap=None):
    """Lines of runs that stand on one baseline. maxgap: in ems, a wider blank ends the line."""
    out = []
    lone = [r for r in runs if r.fs >= 40 and r.text.strip() == "Q"]  # the big Q of a question stands beside two lines
    for r in sorted((r for r in runs if r not in lone or len(runs) == 1), key=lambda r: (r.y0 + r.y1, r.x0)):
        for ln in out:
            big = max(ln, key=lambda q: q.fs)
            if min(r.y1, big.y1) - max(r.y0, big.y0) > 0.55 * min(r.y1 - r.y0, big.y1 - big.y0) and abs(r.cy - big.cy) < 0.62 * max(r.fs, big.fs):
                ln.append(r)
                break
        else:
            out.append([r])
    if len(runs) > 1: out += [[r] for r in lone]
    lines = []
    for ln in out:
        ln.sort(key=lambda r: r.x0)
        if maxgap is None:
            lines.append(ln)
            continue
        cur = [ln[0]]
        for r in ln[1:]:
            if r.x0 - max(q.x1 for q in cur) > maxgap * max(r.fs, cur[-1].fs):
                lines.append(cur); cur = [r]
            else:
                cur.append(r)
        lines.append(cur)
    lines.sort(key=lambda ln: (min(r.y0 for r in ln), ln[0].x0))
    return lines


def lbox(ln): return union((r.x0, r.y0, r.x1, r.y1) for r in ln)


def span_html(ln, base_bold=False, ground=(255, 255, 255), plain_tone=None):
    """The runs of one line as HTML with weight, tone, superscripts and subscripts."""
    big = max(r.fs for r in ln)
    ref = max(ln, key=lambda r: (r.fs, len(r.text)))
    out, prev = [], None
    for r in ln:
        t = clean(r.text)
        lead, trail = t[:1].isspace(), t[-1:].isspace()
        t = re.sub(r"\s+", " ", t.strip())
        if not t:
            continue
        space = ""
        if prev is not None:
            g = r.x0 - prev.x1
            if r.tags.get("chip") or prev.tags.get("chip"):
                blank = g > 0.36 * min(r.fs, prev.fs)  # the tint reaches a little beyond the letters
            elif KEEPS_BLANK[0]:
                blank = g > 0.13 * min(r.fs, prev.fs) or lead or prev_trail
            else:  # the text layer writes a blank behind some runs where the slide has none
                white = (r.tags.get("ink", (r.x0,))[0] - prev.tags.get("ink", (0, 0, prev.x1))[2]) / min(r.fs, prev.fs)
                read = "read" in r.tags and "read" in prev.tags  # a text that was read from the picture has no blanks at its ends
                blank = white > (0.2 if lead or prev_trail or read else 0.5)
            if blank:
                space = " "
        mark = ""
        if r.fs < 0.84 * big and len(t) <= 8:
            if r.y1 < ref.y1 - 0.18 * big: mark = "sup"
            elif r.y0 > ref.y0 + 0.30 * big and r.y1 > ref.y1 - 0.06 * big: mark = "sub"
        c = tone(r.color, r.bg)
        if plain_tone is not None and c == plain_tone:
            c = ""
        body = esc(t)
        if r.tags.get("signs"):
            tints = iter(r.tags["signs"])
            body = re.sub("[■●▲◆▪◼▶◀▼]", lambda m: f'<i class="{k}">{m[0]}</i>' if (k := tone(next(tints), r.bg)) else m[0], body)
        if mark: body = f"<{mark}>{body}</{mark}>"
        if r.tags.get("chip"):
            out.append((space, "", f"<code>{body}</code>"))
            prev, prev_trail = r, trail
            continue
        cls = ("b" if r.bold and not base_bold else "") + c
        out.append((space, cls, body))
        prev, prev_trail = r, trail
    # neighbors of one style are one element
    merged = []
    for space, cls, body in out:
        if merged and merged[-1][1] == cls:
            merged[-1][2] += space + body
        else:
            merged.append([space, cls, body])
    parts = []
    for space, cls, body in merged:
        if not cls: parts.append(space + body)
        elif cls == "b": parts.append(f"{space}<b>{body}</b>")
        elif cls[0] == "b" and len(cls) == 2: parts.append(f'{space}<b class="{cls[1]}">{body}</b>')
        else: parts.append(f'{space}<i class="{cls}">{body}</i>')
    return "".join(parts)


def text_width(word, r):
    return sum(tk.adv(c) for c in word) * r.fs * r.tags.get("tz", 0.85)


KEEPS_BLANK = [True]  # does the text layer keep the blank a line was turned at? set per deck
SEEN: dict = {}       # how often each word stands in the textbook and the other decks (redraw.vocabulary), for the others


COMMAND = re.compile(r"^(?:cd|uv|python|pip|docker|ros2|git|colcon|source|export|bash) [\w.\\/-]")


def seam(before: str, after: str) -> str:
    """The blank between two parts of a line that was turned, where the text layer does not say: "" inside a word."""
    core = re.compile(r"[가-힣A-Za-z0-9_.°%²³]+")
    a, b = before.split(" ")[-1], after.split(" ")[0]
    if not a or not b or a[-1] in ",;:!?)]}”’=+→·" or b[0] in "(+=→":
        return " "
    if a[-1] in "([{“‘-/" or b[0] in ",.;:!?)]}”’":
        return ""
    ca, cb = (core.findall(a) or [""])[-1], (core.findall(b) or [""])[0].rstrip(".")
    if a[-1] == ".":
        return " "
    whole, na, nb = SEEN.get(ca + cb, 0), SEEN.get(ca, 0), SEEN.get(cb, 0)
    if whole:
        return "" if whole >= 0.05 * min(na, nb) or not na or not nb else " "
    if re.fullmatch(r"들?(?:을|를|은|는|의|에|와|과|에서|으로)|들이|된", cb):  # never a word of its own
        return ""
    if not na or not nb:
        return "" if re.match(r"(?:을|를|은|는|이|가|에|의|로|와|과|도|만|다|지|고|며|면|서|게|던|인|일|할|될|한|된|임|함|씩|째|개|초|장|쪽|절)\b", cb) or not nb and len(cb) <= 2 else " "
    return " "


def one_word(before: str, after: str) -> bool:
    """Do the end of a line and the start of the next make a word that is known?"""
    core = re.compile(r"[가-힣A-Za-z0-9_.°%²³]+")
    a, b = core.findall(before.split(" ")[-1]), core.findall(after.split(" ")[0])
    return bool(a and b) and SEEN.get(a[-1] + b[0].rstrip("."), 0) > 0


PAIRS: set = set()    # words that stand side by side in the textbook (redraw.vocabulary)
LEANS = re.compile(r"(?:마다|대신|얼마나|가장|아주|매우|거의|또는|그리고|하지만|그래서|때마다|만큼|끼리|먼저|다시|함께|이미|미리|서로|직접|걸쳐|거쳐|통해|따라|위해|대해|의해|비해|및|더|덜|약|큰|작은|모든|각|매|첫|두|세)$")
UNIT = re.compile(r"[−-]?\d[\d.,]*(?:m|cm|mm|km|도|초|분|N|px|장|개|번|배|%|Hz|rad|kg|g|ms|차원|관절)(?![A-Za-z])")
MID_WORD = re.compile(r"(?:았|었|였|겠|습니|으로|에서|에게|까지|부터|처럼|이다)")  # nothing begins like this
LEANT_ON = re.compile(r"(?:안에|안으로|안의|근처|동안|만에|이상|이하|미만|뒤에|뒤의|앞에|앞을|사이에|정도|때문|덕분|중에|쯤|까지|부터)")


def goes_over(before: str, after: str, prose=True) -> bool:
    """Does the sentence at the end of a line go on in the next one? By its last word, by the first word of the next line, or
    because the two are known side by side (in a box that may hold printed output only when both are plain Korean words)."""
    if re.search(r"[.?!:;。…]$|(?:다|요|까|죠|음|함|됨|임|[은는인한된운른큰런]가)$", before):
        return False
    if GOES_ON.search(before) or LEANS.search(before) or LEANT_ON.match(after):
        return True
    a, b = before.split(" ")[-1], after.split(" ")[0]
    if a[-1:] == "가" and SEEN.get(a[:-1], 0) > 0.3 * SEEN.get(a, 0) > 0 or re.search(r"\d[가-힣]*이$|(?:무엇|것)이$|[)\]”\"'][가이]$", a):  # a subject
        return True
    if a[-1:] == "이" and len(a) > 2 and SEEN.get(a[:-1], 0) > 0.5 * SEEN.get(a, 0):
        return True
    if not prose and not re.fullmatch("[가-힣]+", a + b):
        return False
    return (a, b) in PAIRS or (a, re.sub(r"(?:[은는이가을를의에도로와과]|에서|으로)$", "", b)) in PAIRS


def paragraphs(runs, right, base_bold=False, ground=(255, 255, 255), plain_tone=None):
    """[(html, class)] of the text of one box or column. right: the x where its lines have to turn."""
    lines = split_lines(runs)
    far = max((lbox(ln)[2] for ln in lines), default=0)
    printed = max(ground) - min(ground) < 7 and 225 < light(ground) < 251  # the gray of code and output: its lines end where they were printed
    out = []
    prev = None
    for ln in lines:
        b = lbox(ln)
        fs = max(r.fs for r in ln)
        text = "".join(clean(r.text) for r in ln).strip()
        h = span_html(ln, base_bold, ground, plain_tone)
        if not h:
            continue
        if ln[0].tags.get("mark"):
            text = ln[0].tags["mark"] + " " + text; h = ln[0].tags["mark"] + " " + h
        join = brk = False
        if prev is not None:
            pb, pfs, ptext, pl = prev
            lead = b[1] - pb[3]
            same = abs(fs - pfs) < 1.2 and lead < 0.95 * fs
            if same:
                word = text.split(" ")[0]
                open_end = KEEPS_BLANK[0] and not pl[-1].text[-1:].isspace() and not re.match(r"[^\s가-힣]{1,8}\s?=\s", text)  # no word goes on in a new formula
                bullet = bool(BULLET.match(text))
                if bullet and re.match(r"[가나다라마바사]\s", text) and (open_end or not KEEPS_BLANK[0]) and right - pb[2] < 4 * fs and one_word(ptext, text):
                    bullet = False  # "둘 사이 / 가 0.4m": the particle of the word before, no answer to a question
                bold_lead = (ln[0].bold and len(ln) > 1 and not ln[-1].bold and not pl[-1].bold
                             or ln[0].bold and tone(ln[0].color, ln[0].bg) != tone(pl[-1].color, pl[-1].bg)
                             and (bool(re.search(r"[.?!:)다요]$", ptext)) or len(ln) > 1 and not ln[-1].bold and tone(ln[0].color, ln[0].bg) == "t")
                             or bool(COMMAND.match(text)))
                aligned = abs(b[0] - pb[0]) < 3.2 * fs
                room, wide = right - pb[2], pb[2] - pb[0] > 0.55 * (right - pb[0])
                onward = aligned and not bullet and not COMMAND.match(text) and wide and (
                    goes_over(ptext, text, prose=not printed) or not printed and bool(UNIT.match(text)) and not re.search(r"[.?!:;。…=→]$|(?:다|요|까|죠|음|함|됨|임)$", ptext))
                over = KEEPS_BLANK[0] and pl[-1].text[-1:].isspace() and onward
                if over:
                    join, glue = True, " "
                elif open_end and aligned and not bullet and wide and (MID_WORD.match(text) or room < 4.5 * fs and one_word(ptext, text) or not printed and room < 8 * fs and text[0] == "(" and not re.search(r"[.?!:。]$", ptext)):
                    join, glue = True, ""
                elif open_end and min(right, far) - pb[2] < 1.1 * fs and aligned and not bullet and not bold_lead and (right - pb[2] < 5 * fs or not SEEN or one_word(ptext, text)):
                    join, glue = True, " " if re.search(r"[.?!]$", ptext) and not text[:1].isdigit() else ""
                elif not open_end and not bullet and not bold_lead and aligned:
                    full = pb[2] + 0.25 * fs + text_width(word, ln[0]) > right + 0.1 * fs
                    goes_on = bool(GOES_ON.search(ptext)) and pb[2] - pb[0] > 0.5 * (right - pb[0])
                    goes_on |= ptext.rfind("(") > ptext.rfind(")") and bool(re.match(r"[^()]*\)", text)) and not printed  # an open bracket
                    even = (not printed and pb[2] - b[0] > 0.86 * (far - b[0]) and not re.search(r"[.?!:。]$", ptext) and len(ptext) > 14 and lead < 0.75 * fs
                            and bool(re.search(r"[가-힣,(]$", ptext)) and bool(re.match(r"[가-힣(]", text)))
                    even |= not printed and pb[2] - b[0] > 0.8 * (far - b[0]) and text[:1] in "=×÷≈" and lead < 0.75 * fs and not re.search(r"[.?!:。]$", ptext)
                    if not KEEPS_BLANK[0] and not re.search(r"[.?!:。]$", ptext) and (right - pb[2] < 1.5 * fs or not printed and pb[2] - b[0] > 0.93 * (far - b[0]) and len(ptext) > 10):
                        full = True
                    full |= not KEEPS_BLANK[0] and onward
                    if full or goes_on or even:
                        join, glue = True, " " if KEEPS_BLANK[0] else seam(ptext, text)
                whole = lambda l: all(r.bold for r in l)
                if not over and whole(ln) != whole(pl) and (whole(ln) and not pl[-1].bold or whole(pl) and not ln[0].bold):
                    join = False  # a heading, and the text under it
                if not join and lead < 0.62 * fs and not bullet and not BULLET.match(ptext) and not bold_lead and tone(ln[0].color) == tone(pl[-1].color) and ln[0].bold == pl[-1].bold:
                    brk = True
        if join:
            out[-1][0] += glue + h
        elif brk:
            out[-1][0] += "<br>" + h
        else:
            cls = "li" if BULLET.match(text) else ""
            size = "huge" if fs >= 23 else "big" if fs >= 17 else ""
            out.append([h, " ".join(x for x in (cls, size) if x), fs, b])
        prev = (b, fs, text, ln)
    return out


def paras_html(ps):
    return "".join(f'<p class="{c}">{h}</p>' if c else f"<p>{h}</p>" for h, c, _fs, _b in ps)


# ---------------------------------------------------------------------- page
class Page:
    def __init__(self, pdf, n, base=(), jpeg=False):
        self.n = n
        img, runs, s = pk.read(pdf, n)
        self.runs = tk.measure(img, runs, s, palette=[tuple(int(v) for v in c) for c in base] if jpeg else None)
        small = s < 2.3
        if small:
            img = cv2.resize(img, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
            s *= 2
        self.s = s
        for r in self.runs:
            r.bold = r.tags.get("bold", r.stem >= BOLD)
        rough = jpeg and small
        clean_img = tk.erase(img, self.runs, s, noise=26 if jpeg else 5, rough=rough, pad=1.0 if rough else 1.6)
        if ocr.available():  # labels that only the picture has
            seen = labels.find(clean_img, self.runs, s, jpeg)
            clean_img = tk.erase(clean_img, seen, s, pad=1.2, noise=26 if jpeg else 5, rough=rough)
            self.runs += seen
        self.jpeg, self.rough = jpeg, rough
        if jpeg:
            clean_img = cv2.bilateralFilter(clean_img, 5, 24, 3)
            if rough:  # the specks a JPEG leaves on the light grounds
                light_ones = np.array([c for c in base if min(c) > 190], np.int16)
                apart = np.abs(clean_img.astype(np.int16)[:, :, None, :] - light_ones[None, None]).max(axis=3)
                pick = apart.argmin(axis=2)
                close = apart.min(axis=2) <= 8
                clean_img[close] = light_ones[pick[close]].astype(np.uint8)
            self.lab, self.colors = sh.segment(clean_img, tol=14, near=12, base=base, least=300, faint=34)
        else:
            self.lab, self.colors = sh.segment(clean_img, specks=max(2, round(0.42 * s * s)))
        self.img, self.clean = img, clean_img
        self.items = sh.shapes(self.lab, self.colors)
        self.shapes = []
        for i, (fa, k, kind, (x, y, w, h), a) in enumerate(self.items):
            self.shapes.append(Shape(i, x / s, y / s, (x + w) / s, (y + h) / s, kind[0], tuple(int(v) for v in self.colors[k]), fa / s / s, a / s / s,
                                     rx=(kind[1] / s if kind[0] == "rect" else 0)))
        for q in self.shapes:  # a box with a rough edge (pages stored as JPEG) is read as a box; it is drawn as it is
            if q.kind == "poly" and q.a >= 0.9 * q.w * q.h:
                q.kind = "rect"
        first = self.shapes[0] if self.shapes else None
        self.ground = first.rgb if first and first.w > 900 and first.h > 480 else (255, 255, 255)
        self.used: set[int] = {q.i for q in self.shapes if q.w > 940 and q.h > 500}
        self.done: set[int] = set()  # ids of runs that have a place
        self.blocks: list[Block] = []
        self.head = {}
        self.term_box = None
        self.figs = []

    def free(self, box=None, tol=0.0, seen=False):
        """Runs without a place yet. Labels read from the picture belong to figures only: seen=True lists them too."""
        return [r for r in self.runs if id(r) not in self.done and (seen or "seen" not in r.tags) and (box is None or center_in(r, box, tol))]

    def take(self, runs):
        self.done |= {id(r) for r in runs}
        return runs

    # -------------------------------------------------------------- boxes
    def find_cards(self):
        S = [q for q in self.shapes if q.i not in self.used]
        boxes = [q for q in S if q.kind == "rect" and q.w >= 14 and q.h >= 9]
        out, used = [], set()
        for q in boxes:
            if q.i in used:
                continue
            c = Card(q.x0, q.y0, q.x1, q.y1, q.rgb, None, parts=[q.i], rx=q.rx)
            if q.a < 0.5 * q.fa:
                c.fill, c.border = None, q.rgb
                inner = [p for p in boxes if p.i not in used and p is not q and within(bb(p), bb(q), 0.3) and p.fa < q.fa]
                whole = [p for p in inner if p.w > q.w - 6 and p.h > q.h - 6]
                if whole:  # the line around a box may come as two rings, one in the other: the box is what they hold
                    p = max([p for p in whole if p.a >= 0.5 * p.fa] or whole, key=lambda t: t.fa)
                    c.fill = p.rgb
                    for t in whole:
                        if t is p or t.fa > p.fa: used.add(t.i); c.parts.append(t.i)
                elif len([p for p in inner if p.fa > 60]) >= 2:
                    c.role = "grid"
            used.add(q.i)
            if c.border and c.fill and max(abs(a - b) for a, b in zip(c.border, c.fill)) < 40 and self.jpeg:
                c.border = None
            out.append(c)
        for q in S:  # a thin bar along the left edge belongs to its box
            if q.i in used or q.kind != "rect" and not (self.rough and q.a >= 0.7 * q.w * q.h) or not (1.5 <= q.w <= 9 and q.h >= 12):
                continue
            for c in out:
                tall = 2.5 if c.w < 600 else 13  # the bar before a lead sentence may be taller than its box
                if abs(q.y0 - c.y0) < tall and abs(q.y1 - c.y1) < tall and (abs(q.x1 - c.x0) < 1.5 or abs(q.x0 - c.x0) < 1.5) and c.w > 30:
                    c.accent = q.rgb; c.parts.append(q.i); c.x0 = min(c.x0, q.x0); used.add(q.i)
                    break
        if self.rough:
            self.frames(out, S, used)
        elif self.jpeg:  # pieces of the line around a box with words in it: they are no drawing beside it
            wordy = lambda c: sum(len(r.text.strip()) for r in self.runs if "seen" not in r.tags and center_in(r, bb(c))) >= 8
            self.frames([c for c in out if not c.accent and (c.border or c.fill and min(c.fill) > 250) and c.w < 700 and wordy(c)], S, used)
        if self.jpeg:  # what the JPEG makes of the edge of a box: slivers in its corners, a hair along a side or around two of them
            for c in out:
                for q in S:
                    if q.i in used or c.fill is None and not c.border or not within(bb(q), bb(c), 1.6):
                        continue
                    x, y = min(abs(q.x0 - c.x0), abs(q.x1 - c.x1)) < 1.6, min(abs(q.y0 - c.y0), abs(q.y1 - c.y1)) < 1.6
                    corner = x and y and q.a <= 9 and q.w <= 12 and q.h <= 12
                    like = max(abs(a - b) for a, b in zip(q.rgb, c.fill or c.border)) < 40
                    side = q.a < 1.1 * max(q.w, q.h) and (y and q.h <= 9 or x and q.w <= 9) and (like or min(q.rgb) > 225 and q.a < 0.6 * max(q.w, q.h))
                    if corner or side or like and q.w > 0.9 * c.w and q.h > 0.6 * c.h and q.a < 0.6 * (q.w + q.h):
                        self.used.add(q.i)
        for q in S:  # the bar before a quotation: thin, upright, with words right beside it all the way down
            if q.i in used or q.kind != "rect" or not (1.2 <= q.w <= 5.5 and 11 <= q.h <= 130):
                continue
            beside = [r for r in self.runs if 2 <= r.x0 - q.x1 <= 17 and q.y0 - 5 <= r.cy <= q.y1 + 5]
            if beside and min(q.y1, max(r.y1 for r in beside)) - max(q.y0, min(r.y0 for r in beside)) > 0.62 * q.h and all(r.fs >= 9 for r in beside):
                self.used.add(q.i)
        for c in out:  # a folder tree: its lines are letters of the fixed-width face
            if any(center_in(r, bb(c)) and re.search(r"[│├└─┌┐┘┤┬┴┼╭╰]", r.text) for r in self.runs):
                self.used |= {q.i for q in S if q.i not in used and within(bb(q), bb(c), 1) and (min(q.w, q.h) <= 2.6 or q.a < 0.12 * q.fa or q.kind == "poly" and q.w < 60)}
        for c in out:  # the tint behind a piece of code in the middle of a sentence is no box
            if c.border or c.accent or c.fill is None or c.h > 24 or c.role:
                continue
            mine = [r for r in self.runs if center_in(r, bb(c)) and "seen" not in r.tags]
            if len(mine) != 1 or mono(mine[0]) is not True or c.h > 1.9 * mine[0].fs or c.w > text_width(clean(mine[0].text).strip(), mine[0]) * 1.5 + 14:
                continue
            r = mine[0]
            if any(p is not r and "seen" not in p.tags and mono(p) is not True and abs(p.cy - r.cy) < 0.3 * r.fs and (-3 <= p.x0 - c.x1 <= 9 or -3 <= c.x0 - p.x1 <= 9) for p in self.runs):
                c.role = "chip"; r.tags["chip"] = True
                self.used |= set(c.parts)
        self.cards = out
        return out

    def frames(self, cards, S, used):
        """On a small JPEG the border of a box falls into thin pieces along its edges: they are its border."""
        near = lambda a, b: abs(a - b) < 4.2
        for c in cards:
            if c.w < 40 or c.h < 14 or any(o is not c and max(gaps(bb(o), bb(c))) < 3.4 and not within(bb(o), bb(c), 2) and not within(bb(c), bb(o), 2) for o in cards):
                continue  # a cell of a table has neighbors
            tint, most = None, 0
            for p in S:
                if p.i in used or not within(bb(p), (c.x0 - 4.2, c.y0 - 4.2, c.x1 + 4.2, c.y1 + 4.2), 0):
                    continue
                around = p.a < 0.12 * p.w * p.h and near(p.x0, c.x0) and near(p.x1, c.x1) and near(p.y0, c.y0) and near(p.y1, c.y1)
                side = p.w <= 3 and (near(p.x0, c.x0) or near(p.x1, c.x1)) or p.h <= 3 and (near(p.y0, c.y0) or near(p.y1, c.y1))
                bar = c.accent is not None and p.x1 <= c.x0 + 9
                if not (around or side or bar):
                    continue
                self.used.add(p.i)
                if not bar and p.a > most and max(p.rgb) - min(p.rgb) > 30:
                    tint, most = p.rgb, p.a
            if tint is not None and most > 0.25 * (c.w + c.h) and not c.border and not c.accent:
                c.border = tint

    # -------------------------------------------------------------- crumbs
    def drop_crumbs(self):
        """Pieces of letters that the erasing left beside their run are no drawing."""
        plain = [r for r in self.runs if "seen" not in r.tags and len(r.text.strip()) > 3]
        for i, a in enumerate(plain):  # a slide that set one line over another: what is left of both
            for b in plain[i + 1:]:
                o = overlap((a.x0, a.y0, a.x1, a.y1), (b.x0, b.y0, b.x1, b.y1))
                if o > 40 and 0.12 * min(a.fs, b.fs) < min(a.y1, b.y1) - max(a.y0, b.y0) and abs(a.y0 - b.y0) > 2:
                    u = union([(a.x0, a.y0, a.x1, a.y1), (b.x0, b.y0, b.x1, b.y1)])
                    self.used |= {q.i for q in self.shapes if q.h <= 1.3 * max(a.fs, b.fs) and q.w <= 3 * a.fs and within(bb(q), u, 1.5)}
        for r in self.runs:
            if "ink" not in r.tags:
                continue
            x0, y0, x1, y1 = r.tags["ink"]
            x1 = max(x1, r.x0 + r.tags["w"])
            for q in self.shapes:
                if q.i in self.used or q.h > 1.1 * r.fs or q.w > 1.3 * r.fs or q.fa > 0.5 * r.fs * r.fs:
                    continue
                if q.y0 >= y0 - 0.12 * r.fs and q.y1 <= y1 + 0.2 * r.fs and q.x0 >= x0 - 0.5 * r.fs and q.x1 <= x1 + 0.75 * r.fs and max(abs(a - b) for a, b in zip(q.rgb, r.color)) < 24:
                    self.used.add(q.i)

    # -------------------------------------------------------------- list marks
    def find_marks(self):
        """Dots and numbers before lines that the slide draws and the text layer does not name. A dot is a dot; other
        marks in one column are the numbers of a list, counted from 1."""
        small = [q for q in self.shapes if q.i not in self.used and 1.2 <= q.h <= 13 and 1.2 <= q.w <= 12]
        found = []
        numbers = [r for r in self.runs if "seen" in r.tags and re.fullmatch(r"\d{1,2}[.)]?", r.text)]
        for r in self.runs:
            if "seen" in r.tags:
                continue
            read = [q for q in numbers if 1.5 <= r.x0 - q.x1 <= 20 and abs(q.cy - r.cy) < 0.3 * r.fs and id(q) not in self.done]
            if read and not any(p is not r and p not in read and p.x1 <= r.x0 + 1 and r.x0 - p.x1 < 26 and abs(p.cy - r.cy) < 0.4 * r.fs for p in self.runs):
                found.append((round(read[0].x0), r, read, False))
                continue
            near = [q for q in small if 1.5 <= r.x0 - q.x1 <= 20 and abs((q.y0 + q.y1) / 2 - r.cy) < 0.42 * r.fs and q.h < 0.95 * r.fs]
            if not near or any(p is not r and p.x1 <= r.x0 + 1 and r.x0 - p.x1 < 26 and abs(p.cy - r.cy) < 0.4 * r.fs for p in self.runs):
                continue
            box = union(bb(q) for q in near)
            if box[2] - box[0] > 17:
                continue
            around = [q for q in self.shapes if q.i not in self.used and q not in near and max(gaps(bb(q), box)) < 1.5 and not within(box, bb(q), 1)]
            if around:
                continue
            dot = len(near) == 1 and near[0].w < 7 and near[0].h < 7 and abs(near[0].w - near[0].h) < 1.2
            found.append((round(box[0]), r, near, dot))
        cols = {}
        for x, r, near, dot in found:
            key = next((k for k in cols if abs(k[0] - x) < 7 and k[1] == dot), (x, dot))
            cols.setdefault(key, []).append((r, near))
        for (x, dot), rows in cols.items():
            rows.sort(key=lambda t: t[0].y0)
            if len(rows) < 2 and (not dot or self.rough):
                continue
            if not dot and any("." not in q[1][0].text and ")" not in q[1][0].text for q in rows if isinstance(q[1][0], pk.Run)):
                continue  # bare digits beside words: marks of an axis, no list
            n = 0
            for r, near in rows:
                n += 1
                if isinstance(near[0], pk.Run):  # a number that ocr.py read
                    n = int(re.match(r"\d+", near[0].text).group())
                    self.take(near)
                else:
                    self.used |= {q.i for q in near}
                r.tags["mark"] = "•" if dot else f"{n}."

    # -------------------------------------------------------------- tables
    def find_tables(self):
        cells = [c for c in self.cards if c.role != "grid" and not c.border and c.h <= 260 and c.fill is not None and not c.accent]
        if self.rough:  # the blurred line between two dark cells of a head is no accent
            heads = [c for c in self.cards if c.role != "grid" and c.fill is not None and light(c.fill) < 110 and c.h <= 60]
            cells += [c for c in heads if c.accent and not c.border and any(h is not c and h.fill == c.fill and abs(h.y0 - c.y0) < 1.6 and abs(h.y1 - c.y1) < 1.6 and abs(c.x0 - h.x1) < 3.4 for h in heads)]
        if self.rough:  # a pale teal box may stand close to a table, but its cells are white, gray or yellow
            cells = [c for c in cells if not (c.h > 34 and 5 < max(c.fill) - min(c.fill) < 16 and light(c.fill) > 215)]
        rule = 3.4 if self.rough else 2.4  # the line between two cells, with its blur

        def tied(cells):
            """{key: cells} of the boxes that touch each other."""
            parent = list(range(len(cells)))

            def root(i):
                while parent[i] != i:
                    parent[i] = parent[parent[i]]; i = parent[i]
                return i
            for i, a in enumerate(cells):
                for j in range(i):
                    b = cells[j]
                    gx, gy = gaps(bb(a), bb(b))
                    ox, oy = min(a.x1, b.x1) - max(a.x0, b.x0), min(a.y1, b.y1) - max(a.y0, b.y0)
                    if (gx <= rule and gy == 0 and oy > 5 and ox < 1) or (gy <= rule and gx == 0 and ox > 9 and oy < 1):
                        parent[root(i)] = root(j)
            out = {}
            for i, c in enumerate(cells):
                out.setdefault(root(i), []).append(c)
            return out
        groups = tied(cells)
        if self.rough:  # a JPEG blurs a line until the cells behind it stand alone: they fill a hole of the table around them
            for k in sorted(groups, key=lambda k: len(groups[k])):
                b = union(bb(c) for c in groups[k])
                for m, g in groups.items():
                    a = union(bb(c) for c in g)
                    if m != k and within(b, a, 3) and area(a) > 1.5 * area(b) and not any(min(b[2], c.x1) - max(b[0], c.x0) > 4 and min(b[3], c.y1) - max(b[1], c.y0) > 4 for c in g):
                        g += groups.pop(k)
                        break
        tables = []
        todo = list(groups.values())
        while todo:
            g = todo.pop(0)
            if len(g) < 2:
                continue
            box = union(bb(c) for c in g)
            if sum(area(bb(c)) for c in g) < 0.86 * area(box):
                rest = [c for c in g if not (c.h > 44 and self.is_code([r for r in self.runs if center_in(r, bb(c)) and "seen" not in r.tags], c))]
                if len(rest) < len(g):  # the box of a program stands close to a table
                    todo += tied(rest).values()
                continue
            tables.append(self.grid(g, box))
        # rows between rules of one length, with no boxes of their own
        rules = [q for q in self.shapes if q.i not in self.used and q.kind == "rect" and q.h <= 2.2 and q.w >= 60]
        edge = lambda q, c: c.border and abs(q.x0 - c.x0) < 3.2 and abs(q.x1 - c.x1) < 3.2 and min(abs(q.y0 - c.y0), abs(q.y1 - c.y1)) < 2.6
        rules = [q for q in rules if not any(edge(q, c) for c in self.cards)]  # the edges of a box
        seen = set()
        for q in sorted(rules, key=lambda q: q.y0):
            if q.i in seen or any(within(bb(q), t["box"], 2.5) for t in tables):
                continue
            chain = [q]
            for p in sorted(rules, key=lambda p: p.y0):
                if p.i != q.i and p.i not in seen and abs(p.x0 - q.x0) < 1.5 and abs(p.x1 - q.x1) < 1.5 and 8 <= p.y0 - chain[-1].y1 <= 100:
                    chain.append(p)
            same = lambda c: not c.border and abs(c.x0 - q.x0) < 2.2 and abs(c.x1 - q.x1) < 2.2
            head = [c for c in self.cards if same(c) and abs(c.y1 - chain[0].y0) < 2.6]
            if len(chain) < 2 or not (head or len(chain) >= 3):
                continue
            ys = []
            if head:
                ys.append((head[0].y0, head[0].y1, head[0].fill))
            else:
                above = [r for r in self.runs if center_in(r, (q.x0, chain[0].y0 - 32, q.x1, chain[0].y0))]
                if above:
                    ys.append((min(r.y0 for r in above) - 3, chain[0].y0, None))
            for a, b in zip(chain, chain[1:]):
                f = [c for c in self.cards if same(c) and abs(c.y0 - a.y1) < 2.6 and abs(c.y1 - b.y0) < 2.6]
                ys.append((a.y1, b.y0, f[0].fill if f else None))
            seen |= {p.i for p in chain}
            box = (q.x0, ys[0][0], q.x1, chain[-1].y1)
            rows = [[{"x0": q.x0, "x1": q.x1, "y0": a, "y1": b, "fill": f, "c": 0, "cs": 1, "rs": 1}] for a, b, f in ys]
            tables.append({"box": box, "rows": rows, "ys": [(a, b) for a, b, _ in ys], "xs": [(q.x0, q.x1)], "parts": [p.i for p in chain] + [i for c in self.cards if within(bb(c), box, 2) for i in c.parts]})
        # a grid without words is a drawing (the lines of a chart, a map)
        def worded(t):
            rr = [r for r in self.runs if center_in(r, t["box"]) and "seen" not in r.tags]
            rows = sum(1 for a, b in t["ys"] if any(a <= r.cy <= b for r in rr))
            return len(rr) >= 2 and rows >= 0.6 * len(t["ys"])
        self.tables = [t for t in tables if worded(t)]
        if self.rough:  # what a JPEG leaves of the lines, and cells that did not come out as boxes, belong to the table
            for t in self.tables:
                self.used |= {q.i for q in self.shapes if within(bb(q), t["box"], 3.4)}
        return self.tables

    @staticmethod
    def grid(cells, box):
        """Rows and columns of boxes that tile a rectangle, with the cells that span several."""
        def cuts(lo, hi):
            pts = sorted([(v, 0) for v in lo] + [(v, 1) for v in hi])
            groups = []
            for v, _ in pts:
                if groups and v - groups[-1][-1] <= 2.6: groups[-1].append(v)
                else: groups.append([v])
            return [sum(g) / len(g) for g in groups]
        xs = cuts([c.x0 for c in cells], [c.x1 for c in cells]); ys = cuts([c.y0 for c in cells], [c.y1 for c in cells])
        near = lambda v, vs: min(range(len(vs)), key=lambda i: abs(vs[i] - v))
        rows = [[] for _ in range(len(ys) - 1)]
        for c in sorted(cells, key=lambda c: (c.y0, c.x0)):
            i0, i1, j0, j1 = near(c.y0, ys), near(c.y1, ys), near(c.x0, xs), near(c.x1, xs)
            if i1 <= i0 or j1 <= j0:
                continue
            cell = {"x0": c.x0, "x1": c.x1, "y0": c.y0, "y1": c.y1, "fill": c.fill, "c": j0, "cs": j1 - j0, "rs": i1 - i0}
            twin = next((k for k in rows[i0] if (k["c"], k["cs"], k["rs"]) == (j0, j1 - j0, i1 - i0)), None)
            if twin is None:
                rows[i0].append(cell)
            elif (c.x1 - c.x0) * (c.y1 - c.y0) < (twin["x1"] - twin["x0"]) * (twin["y1"] - twin["y0"]):  # a cell and its blurred rim are one: the inner one has the color
                twin.update(cell)
        for r in rows: r.sort(key=lambda c: c["c"])
        return {"box": box, "rows": rows, "ys": list(zip(ys, ys[1:])), "xs": list(zip(xs, xs[1:])), "parts": [i for c in cells for i in c.parts]}

    def text_columns(self, t):
        """Split the one wide column of a table by the blanks that run through all its rows."""
        x0, x1 = t["box"][0], t["box"][2]
        segs = []
        for row in t["rows"]:
            for cell in row:
                rr = [r for r in self.runs if center_in(r, (cell["x0"], cell["y0"], cell["x1"], cell["y1"]))]
                for ln in split_lines(rr, maxgap=0.9):
                    b = lbox(ln); segs.append((b[0], b[2]))
        segs.sort()
        cols = []
        for a, b in segs:
            if cols and a - cols[-1][1] < 4.5: cols[-1][1] = max(cols[-1][1], b)
            else: cols.append([a, b])
        inside = lambda row: [r for c in row for r in self.runs if center_in(r, (c["x0"], c["y0"], c["x1"], c["y1"]))]
        heads = [lbox(ln)[0] for ln in split_lines(inside(t["rows"][0]), maxgap=0.9)]
        body = [inside(row) for row in t["rows"][1:]]
        hits = sum(any(abs(r.x0 - h) < 3 for r in row) for row in body for h in heads)
        if len(heads) > max(1, len(cols)) and body and hits >= 0.85 * len(body) * len(heads):  # columns that stand close: their heads say where each starts
            cols = [[h, h] for h in heads]
            edges = [x0] + [h - 4 for h in heads[1:]] + [x1]
        elif len(cols) < 2:
            return False
        else: edges = [x0] + [(p[1] + q[0]) / 2 if q[0] - p[1] < 26 else q[0] - 9 for p, q in zip(cols, cols[1:])] + [x1]
        t["xs"] = list(zip(edges, edges[1:]))
        rows = []
        for row in t["rows"]:
            c = row[0]
            rows.append([{**c, "x0": a, "x1": b, "c": j} for j, (a, b) in enumerate(t["xs"])])
        t["rows"] = rows
        return True

    @staticmethod
    def fill_rows(t):
        """A cell whose box was not found (letters run over its edge) keeps its place in the row."""
        taken = [set() for _ in t["rows"]]
        for i, row in enumerate(t["rows"]):
            for c in row:
                for k in range(i, min(len(t["rows"]), i + c["rs"])):
                    taken[k] |= set(range(c["c"], c["c"] + c["cs"]))
        for i, row in enumerate(t["rows"]):
            if not row:
                continue
            for j in range(len(t["xs"])):
                if j not in taken[i]:
                    row.append({"x0": t["xs"][j][0], "x1": t["xs"][j][1], "y0": t["ys"][i][0], "y1": t["ys"][i][1], "fill": row[0]["fill"], "c": j, "cs": 1, "rs": 1})
            row.sort(key=lambda c: c["c"])

    def table_html(self, t):
        ncol = len(t["xs"])
        self.fill_rows(t)
        info = []
        for row in t["rows"]:
            cells = []
            row = [k for c in row for k in self.split_cell(t, c)]
            for c in row:
                rr = [r for r in self.runs if center_in(r, (c["x0"], c["y0"], c["x1"], c["y1"]))]
                self.take(rr)
                cells.append((c, rr))
            info.append(cells)
        for i in [i for i, cells in enumerate(info) if not cells][::-1]:  # a row that holds only the lower halves of the cells above
            for k, cells in enumerate(info[:i]):
                for c, _ in cells: c["rs"] -= k + c["rs"] > i
            del info[i]
        first = info[0]
        fills0 = {c["fill"] for c, _ in first}
        fills1 = {c["fill"] for c, _ in info[1]} if len(info) > 1 else set()
        dark = all(f and light(f) < 150 for f in fills0)
        bold0 = all(r.bold for _, rr in first for r in rr) and any(rr for _, rr in first)
        gray0 = all(tone(r.color, r.bg) in ("g", "t") for _, rr in first for r in rr) and any(rr for _, rr in first)
        header = len(info) > 1 and (dark or ((fills0 != fills1) and (bold0 or gray0)) or (bold0 and not all(r.bold for cs in info[1:] for _, rr in cs for r in rr)))
        body = info[1:] if header else info
        col0 = [rr for cs in body for c, rr in cs if c["c"] == 0 and rr]
        sure = [rr for rr in col0 if len("".join(r.text.strip() for r in rr)) > 2]  # one letter alone (k, N) cannot tell its weight
        if len(sure) < 2 or len(sure) < 0.5 * len(col0): sure = col0
        rowhead = ncol > 1 and len(col0) > 1 and all(all(r.bold for r in rr) for rr in sure)
        plain = {c["fill"] for cs in body for c, _ in cs}
        span = t["box"][2] - t["box"][0]
        out = ["<table><colgroup>" + "".join(f'<col style="width:{(b - a) / span * 100:.0f}%">' for a, b in t["xs"]) + "</colgroup>"]
        for i, cells in enumerate(info):
            head = header and i == 0
            out.append(('<thead><tr>' if dark else '<thead class="s"><tr>') if head else ("<tbody><tr>" if i == (1 if header else 0) else "<tr>"))
            for c, rr in cells:
                th = head or (rowhead and c["c"] == 0)
                ground = c["fill"] or (255, 255, 255)
                ps = paragraphs(rr, c["x1"] - 5, base_bold=th, ground=ground, plain_tone="t" if head and not dark else None)
                inner = "<br>".join(h for h, *_ in ps)
                attrs = (f' colspan="{c["cs"]}"' if c["cs"] > 1 else "") + (f' rowspan="{c["rs"]}"' if c["rs"] > 1 else "")
                if th and not head: attrs += ' scope="row"'
                hl = self.highlight(c["fill"])
                if hl and not head: attrs += f' class="{hl}"'
                tag = "th" if th else "td"
                out.append(f"<{tag}{attrs}>{inner}</{tag}>")
            out.append("</tr></thead>" if head else "</tr>")
        out.append("</tbody></table>")
        w = [round(b - a) for a, b in t["xs"]]
        return "".join(out), w

    def split_cell(self, t, c):
        """A cell drawn over several columns whose pieces of text start where those columns start: one cell each."""
        if c["cs"] < 2:
            return [c]
        rr = [r for r in self.runs if center_in(r, (c["x0"], c["y0"], c["x1"], c["y1"]))]
        segs = [lbox(ln) for ln in split_lines(rr, maxgap=0.9)]
        cols = range(c["c"], c["c"] + c["cs"])
        if len(segs) < 2:
            return [c]
        hit = {next((j for j in cols if t["xs"][j][0] - 3 <= (s[0] + s[2]) / 2 <= t["xs"][j][1] + 3), None) for s in segs}
        if None in hit or len(hit) < 2 or any(s[2] > t["xs"][j][1] + 6 for s in segs for j in cols if t["xs"][j][0] - 3 <= s[0] <= t["xs"][j][1]):
            return [c]
        return [{**c, "x0": t["xs"][j][0], "x1": t["xs"][j][1], "c": j, "cs": 1} for j in cols]

    @staticmethod
    def highlight(rgb):
        """Class of a cell or box whose fill says something: k dark, y yellow, r reddish, o orange, t teal tint."""
        if rgb is None: return ""
        r, g, b = (int(v) for v in rgb)
        if light(rgb) < 120: return "k"
        if max(r, g, b) - min(r, g, b) < 6: return ""
        if r > 235 and g > 215 and b < 225: return "y"
        if r > 235 and r - g > 14: return "o" if g - b > 8 else "r"
        if g >= r and b >= r: return "t"
        return "l" if g > r and g > b else ""

    # -------------------------------------------------------------- weight
    def set_weight(self, serif=False):
        """Bold or not. In the SLAM decks the body is a serif face whose bold is as thick as the tables' plain sans."""
        boxes = [t["box"] for t in self.tables]
        for r in self.runs:
            if "bold" in r.tags:
                r.bold = r.tags["bold"]
            elif r.tags.get("seen"):
                r.bold = r.stem >= 0.125
            elif not serif:  # the thin strokes of a ringed number make the letters behind it look thinner than they are
                r.bold = r.stem >= (0.079 if re.match(r"\s*[①-⑳]\s*\S", r.text) else 0.082 if r.fs >= 14 else 0.09)
            elif r.stem > (0.095 if r.fs >= 17.4 else 0.1) or r.stem > 0.087 and re.match(r"\s*[①-⑳]\s*\S", r.text) and tone(r.color, r.bg) == "t":
                r.bold = True
            elif r.stem > 0.0725:  # as thick as plain sans: bold among thin letters, plain where all letters are like it
                thin = [p for p in self.runs if p is not r and "seen" not in p.tags and p.stem < 0.0675 and abs(p.fs - r.fs) < 1.2 and re.search(r"[가-힣A-Za-z]{2}", p.text)]
                beside = any(abs(p.cy - r.cy) < 0.3 * r.fs and max(p.x0 - r.x1, r.x0 - p.x1) < 2.2 * r.fs for p in thin)
                sans = any(center_in(r, b) for b in boxes) or r.fs <= 13 or r.fs >= 17
                r.bold = beside or not sans
            else:
                r.bold = False

        for r in self.runs:  # a lone sign (Δ, τ, √) comes from another face: it is as bold as the letters it touches
            if re.fullmatch(r"\s*[Α-Ωα-ω∇∂√∞Σ∑]{1,2}\s*", r.text) and "seen" not in r.tags and "bold" not in r.tags:
                beside = [p for p in self.runs if p is not r and "seen" not in p.tags and abs(p.cy - r.cy) < 0.3 * r.fs and re.search(r"[가-힣A-Za-z0-9]", p.text) and max(p.x0 - r.x1, r.x0 - p.x1) < 0.5 * r.fs]
                if beside:
                    r.bold = min(beside, key=lambda p: max(p.x0 - r.x1, r.x0 - p.x1)).bold

    # -------------------------------------------------------------- head and foot
    def find_head(self):
        R = self.free()
        h = {"kind": "slide", "title": "", "tag": "", "lede": "", "src": "", "terms": "", "note": ""}
        big = max((r.fs for r in R), default=0)
        colored = self.ground != (255, 255, 255)
        # foot: the source line at the lower edge, and the page number
        for r in R:
            if r.y0 > 484 and r.x0 > 880 and re.fullmatch(r"\s*\d{1,3}\s*", r.text) and int(r.text) == self.n:
                self.done.add(id(r))
        src = [r for r in self.free() if r.y0 > 486 and r.fs <= 12.6 and tone(r.color, r.bg) == "g"]
        if src:
            top = min(r.y0 for r in src)
            low = [r for r in self.free() if r.y0 >= top - 1 and r.fs <= 12.6]
            h["src"] = " ".join(span_html(ln, plain_tone="g") for ln in split_lines(self.take(low)))
            self.foot = top
        else:
            self.foot = 530
        # terms: the row behind the little box that says 용어
        for r in [r for r in self.free() if r.y0 > 320 and r.fs <= 12 and clean(r.text).strip() in ("용어", "용어 풀이", "낱말")]:
            box = next((c for c in self.cards if c.h < 26 and c.w < 80 and center_in(r, bb(c))), None)
            if box:
                self.used |= set(box.parts); box.role = "terms"
                x1, y0, y1 = box.x1, box.y0, box.y1
            else:
                x1, y0, y1 = r.x1 + 10, r.y0 - 3, r.y1 + 3
            self.take([r])
            self.term_box = (r.x0 - 16, y0 - 5, max(x1, r.x1 + 16) + 2, y1 + 6)
            over = [c for c in self.cards if c.role == "" and (c.border or c.fill) and c.x0 > x1 + 40 and c.y0 < y0 - 12 and c.y1 > y0 + 2 and 60 < c.w < 800]  # a box that hangs over the row
            told = [q for q in self.free() if not any(center_in(q, bb(c), 1) for c in over)]
            row = [q for q in told if q.x0 > x1 - 2 and q.y0 > y0 - 9 and q.y1 < self.foot + 1.5]
            row += [q for q in told if q.x0 <= x1 and q.y0 > y1 - 2 and q.y1 < self.foot + 1.5 and q not in row]
            h["terms"] = self.terms_html(self.take(row))
            for q in self.shapes:
                if q.h < 1.6 and (q.w > 700 and q.kind == "rect" or q.x0 < 80 and q.w > 300) and y0 - 16 < q.y0 < y0 + 2 or within(bb(q), (r.x0 - 16, y0 - 3, x1 + 3, y1 + 3), 1): self.used.add(q.i)
        if colored:
            titled = any(r.fs >= 25 and r.y1 < 100 and r.x0 < 120 for r in self.free()) and big < 60  # the page that sums up a day
            h["kind"] = "quiz" if self.ground[2] < 225 and self.ground[0] > 240 else "slide" if titled else "section"
        elif big >= 44 and self.n <= 2:
            h["kind"] = "cover"
        if h["kind"] == "slide":
            t = [r for r in self.free() if r.fs >= 25 and r.y1 < 135]
            if t:
                y0, y1 = min(r.y0 for r in t), max(r.y1 for r in t)
                h["title"] = " ".join(span_html(ln, base_bold=True) for ln in split_lines(self.take(t)))
                note = [r for r in self.free() if r.y1 < y0 + 2 and r.y1 < 60]
                if note:
                    h["note"] = " ".join(span_html(ln, plain_tone="g") for ln in split_lines(self.take(note)))
                tag = [r for r in self.free() if y0 - 6 <= r.cy <= y1 + 6 and (r.x1 > 880 or r.fs <= 17)]
                if tag:
                    h["tag"] = " ".join(span_html(ln, base_bold=True, plain_tone="t") for ln in split_lines(self.take(tag)))
                self.title_low = y1
                tinted = lambda c: self.rough and c.x0 < 80 and c.fill and light(c.fill) > 215 and max(c.fill) - min(c.fill) > 5
                lede = [c for c in self.cards if (c.accent or tinted(c)) and c.w > 600 and y1 - 4 <= c.y0 < y1 + 34 and c.h < 74]
                if lede and not lede[0].accent:
                    c = lede[0]
                    self.used |= {q.i for q in self.shapes if within(bb(q), (c.x0 - 9, c.y0 - 4, c.x1 + 4, c.y1 + 4), 0)}
                bar = [q for q in self.shapes if q.kind == "rect" and q.w <= 6.5 and 14 <= q.h <= 60 and q.x0 < 80 and y1 - 4 <= q.y0 < y1 + 34] if not lede and colored else []
                if bar:  # on a tinted page the band behind the lede cannot be told from the ground
                    q = bar[0]; rr = self.free((q.x1, q.y0 - 2, 930, q.y1 + 2)); self.used.add(q.i)
                    if rr:
                        h["lede"] = "<br>".join(p[0] for p in paragraphs(self.take(rr), 922))
                if lede:
                    c = lede[0]; rr = self.free(bb(c)); c.role = "lede"; self.used |= set(c.parts)
                    ps = paragraphs(self.take(rr), c.x1 - 8, ground=c.fill)
                    h["lede"] = "<br>".join(p[0] for p in ps)
        self.head = h

    def terms_html(self, runs):
        """The row of terms: every bold or teal run opens a term, what follows explains it."""
        out, term, text = [], [], []
        for ln in split_lines(runs):
            for r in ln:
                isterm = tone(r.color, r.bg) == "t" or r.bold and tone(r.color, r.bg) == "g"  # thin teal strokes of a JPEG look gray
                if isterm:
                    if text:
                        out.append((term, text)); term, text = [], []
                    term.append(r)
                else:
                    text.append(r)
        if term or text:
            out.append((term, text))
        res = []
        for a, b in out:
            f = lambda rr: " ".join(re.sub(r"<[^>]+>", "", span_html(ln, base_bold=True, plain_tone="t")) for ln in split_lines(rr)).strip()
            res.append(f"<dt>{f(a)}</dt><dd>{f(b)}</dd>" if a else f"<dd>{f(b)}</dd>")
        return "".join(res)

    # -------------------------------------------------------------- code
    def is_code(self, runs, card=None):
        """Lines set in the fixed-width face: every narrow letter takes .6 em, whatever it is. A gray box whose lines read
        like a program is code too, also where symbols and Korean spoil the measure."""
        white = card is not None and (not card.fill or min(card.fill) >= 251)
        if white and (not card.border or min(card.border) > 215):
            return False  # a program stands on gray or in a drawn box: this is a cell, or the inside of a chart
        if any(r.tags.get("chip") for r in runs):
            return False  # a sentence with pieces of code in it
        if runs and re.fullmatch(r"[가나다라마]", clean(min(runs, key=lambda r: (round(r.y0), r.x0)).text).strip()):
            return False  # one of the answers to a question
        if len(runs) > 3 and sum(bool(re.search("[├└]─", "".join(clean(r.text) for r in ln))) for ln in split_lines(runs)) >= 2:
            return True  # a tree of folders
        if card is not None and card.fill and max(card.fill) - min(card.fill) < 7 and light(card.fill) > 225 and runs and max(r.fs for r in runs if not CIRCLED.match(r.text.strip()) or len(runs) == 1) <= 12.6:
            lines = ["".join(clean(r.text) for r in ln).strip() for ln in split_lines(runs)]
            if len(lines) >= 3 and sum(bool(CODE_LINE.search(s)) for s in lines) >= 0.45 * len(lines):
                return True
        told = [r for r in runs if "read" in r.tags and not CIRCLED.match(r.text.strip())]  # scan.py knows its lines of code, and code stands on gray
        if told and card is not None and card.fill and max(card.fill) - min(card.fill) < 7 and 225 < light(card.fill) < 251:
            lines = ["".join(clean(r.text) for r in ln).strip() for ln in split_lines(told)]
            sure = sum(len(r.text.strip()) for r in told if r.tags.get("code"))
            if sure >= 0.35 * sum(map(len, lines)):
                return True
            if len(lines) >= 2 and sum(bool(PLAIN_CODE.search(s)) for s in lines) >= 0.4 * len(lines) and not any(re.search("[×÷≤≥√−]", s) for s in lines):
                return True
        latin = [r for r in runs if all(tk.adv(ch) < 1 for ch in clean(r.text).strip())]
        tries = ((latin, 12), (runs, 6)) if not white and not all("read" in r.tags for r in runs) else ((runs, 6),)  # scan.py knows the face of Korean too; what a program printed is all of one face
        for rs, least in tries:  # where Korean comes from another face only the Latin runs can tell
            yes = sum(len(r.text.strip()) for r in rs if mono(r) is True)
            no = sum(len(r.text.strip()) for r in rs if mono(r) is False)
            if yes >= least:
                return yes >= 0.72 * (yes + no)
        return False

    def code_html(self, runs):
        """Fixed-width lines with their indents: (class, text) pieces, set by the columns the runs start in."""
        fs = float(np.median([r.fs for r in runs]))
        cw = 0.6 * fs
        start = lambda r: r.tags["ink"][0] if "ink" in r.tags else r.x0
        x0, left = min(start(r) for r in runs), min(r.x0 for r in runs)
        rows = split_lines(runs)
        told = {}  # the blanks before a line, where the text layer has them: {id of its first run: their number}
        for ln in rows:
            r = next((r for r in ln if clean(r.text).strip()), None)
            blanks = 0 if r is None else len(clean(r.text)) - len(clean(r.text).lstrip())
            step = (start(r) - x0) / cw
            if blanks and r.x0 - left < 0.5 * cw and (abs(step - blanks) < 2.5 if blanks > 1 else 0.5 < step < 1.7):
                told[id(r)] = blanks
        out, last = [], None
        tops = [min(r.y0 for r in ln if not CIRCLED.match(r.text.strip()) or len(ln) == 1) if any(not CIRCLED.match(r.text.strip()) for r in ln) else ln[0].y0 for ln in rows]
        steps = [b - a for a, b in zip(tops, tops[1:]) if b - a > 0.8 * fs]
        pitch = float(np.percentile(steps, 30)) if steps else 1.4 * fs
        for ln, top in zip(rows, tops):
            b = lbox(ln)
            if last is not None and top - last > 1.42 * pitch:
                out.append("")
            pieces, col, prev = [], 0, None
            for r in ln:
                raw = clean(r.text)
                t = raw.strip()
                if not t:
                    continue
                want = int(round((start(r) - x0) / cw))
                if CIRCLED.match(t):
                    pad = 2 if prev is not None else 0
                elif prev is None:
                    pad = told.get(id(r), max(0, want))
                else:
                    blank = start(r) - prev.x1
                    between = len(prev_raw) - len(prev_raw.rstrip()) + len(raw) - len(raw.lstrip())
                    pad = between if between > 1 else max(1, want - col) if blank > 1.6 * cw else (1 if between or blank > 0.62 * cw else 0)
                c = tone(r.color, r.bg)
                body = esc(t)
                if r.fs < 0.8 * fs and len(t) <= 8 and not CIRCLED.match(t):  # an exponent or an index in a formula
                    big = [q for q in ln if q.fs > 0.9 * fs]
                    if big and r.y1 < big[0].y1 - 0.18 * fs: body = f"<sup>{body}</sup>"
                    elif big and r.y0 > big[0].y0 + 0.3 * fs: body = f"<sub>{body}</sub>"
                pieces.append((" " * pad, ("i" if c in ("t", "l") else "b" if not c and r.bold else c), body))
                col += pad + columns(t)
                prev, prev_raw = r, raw
            line = ""
            for pad, cls, body in pieces:
                tag = {"": body, "i": f"<i>{body}</i>", "b": f"<b>{body}</b>"}.get(cls, f'<i class="{cls}">{body}</i>')
                line += pad + tag
            out.append(line)
            last = top
        return "\n".join(out)


def columns(text):
    return sum(2 if tk.adv(c) == 1 else 1 for c in text)
