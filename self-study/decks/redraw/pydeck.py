"""The pages of the Python-course decks as HTML. They are drawn, not pictures: letters, lines and boxes have places, sizes and
colors of their own (objects.py), and their code is a picture on the page that snippets.py turned into text. So nothing here
is guessed from pixels but the pictures of programs, charts and tables, which are traced (figure SVG) with their words read.

compose() gives the page as the kit's other pages have it: a title, paragraphs and nested lists, code and its output, notes,
frames, and one SVG for every group of things that arrows or shapes tie together, with exact outlines and real letters."""
from __future__ import annotations

import ctypes
import functools
import html
import re

import cv2
import numpy as np
import pypdfium2 as pdfium
import pypdfium2.raw as c

import labels
import objects as ob
import ocr
import outlines
import pagekit as pk
import shapes as sh
import snippets
import textkit as tk
from layout import Page, light, seam, tone

U = 2.0        # units of a figure per point of a page 960 wide
PHOTO = 1500   # more shapes than this in one picture: a photo, which is not drawn
SIGNS = re.compile(r"^\s*([•●○◦▪■◆◇▶►❖✓✔➢➤⁃∙·])\s*")
SAID = "\ue000"  # before a remark that the slide writes beside an output


class Box:
    kind = "box"

    def __init__(self, x0, y0, x1, y1, **more):
        self.x0, self.y0, self.x1, self.y1 = x0, y0, x1, y1
        self.__dict__.update(more)

    @property
    def w(self): return self.x1 - self.x0
    @property
    def h(self): return self.y1 - self.y0
    @property
    def cx(self): return (self.x0 + self.x1) / 2
    @property
    def cy(self): return (self.y0 + self.y1) / 2
    @property
    def b(self): return self.x0, self.y0, self.x1, self.y1


class Run(Box):
    kind = "run"


class Line(Box):
    kind, bullet, bx, z = "line", "", None, 1e9

    def __init__(self, runs):
        self.runs = sorted(runs, key=lambda r: r.x0)
        self.fit()

    def fit(self):
        rr = self.runs
        self.em = max(r.em for r in rr)
        self.base = max(rr, key=lambda r: r.em).base
        super().__init__(rr[0].x0, min(r.y0 for r in rr), max(r.x1 for r in rr), max(r.y1 for r in rr))

    @property
    def text(self): return "".join(r.t for r in self.runs)


class Code(Box):
    """One block of code or output: its lines are [(x, baseline, size, step, text)]."""
    kind = "code"


class Picture(Box):
    kind = "pic"


class Card(Box):
    kind = "card"


class Figure(Box):
    kind = "fig"


class Group(Box):
    """Lines of text that belong together."""
    kind = "text"


MADE = "\u2009"  # a blank that stands in no text, only a gap that is seen
TIES = re.compile("(?:을|를|이|가|은|는|의|로|으로|와|과|에|에서|에게|도|만|까지|부터|란|이란|라고|이라고|처럼|에는|에도|로는|으로는|나|이나|며|이며|입니다)(?![가-힣])")


def gaps(runs):
    """A gap before a full stop, inside brackets or between a word in Latin letters and its particle is no blank."""
    whole, at = "".join(r.t for r in runs), 0
    signs = re.split(f"[ {MADE}]+", whole.strip())
    spaced = len(signs) > 1 and all(len(t) == 1 for t in signs) and sum(bool(re.match("[가-힣A-Z]", t)) for t in signs) > 1  # S E T  W I D E
    for r in runs:
        said = []
        for k, ch in enumerate(r.t, at):
            if ch == " " and "\uac00" <= whole[k - 1:k] <= "\ud7a3" and whole[k + 1:].strip() in tuple(".,?!"):
                continue
            if ch == MADE:
                before, after = whole[k - 1:k], whole[k + 1:]
                if spaced and re.match("[가-힣][가-힣]|[A-Z][A-Z]", before + after[:1]): continue
                if r.mono and (re.match("""[/@:."'(_][가-힣]|[가-힣][/@."')_]|[.][A-Za-z0-9]""", before + after[:1]) or after[:2] == ":/"): continue  # Korean words in code are set in another face
                if (after[:1] in tuple(".,?!)") and not after[1:2].isalnum() and re.match(r"[\w)\]\"']", before)) or before == "(" or (re.match(r"[A-Za-z0-9_)\]]", before) and TIES.match(after)):
                    continue
                ch = " "
            said.append(ch)
        at += len(r.t)
        r.t = "".join(said)


def union(boxes):
    boxes = list(boxes)
    return min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes)


def gap(a, b):
    """The free space between two boxes, 0 where they touch."""
    return max(0.0, a[0] - b[2], b[0] - a[2]), max(0.0, a[1] - b[3], b[1] - a[3])


def inside(a, b, tol=1.0):
    return a[0] >= b[0] - tol and a[1] >= b[1] - tol and a[2] <= b[2] + tol and a[3] <= b[3] + tol


def common(a, b):
    return max(0.0, min(a[2], b[2]) - max(a[0], b[0])) * max(0.0, min(a[3], b[3]) - max(a[1], b[1]))


def size(b): return max(0.01, b[2] - b[0]) * max(0.01, b[3] - b[1])
def center(b, box, tol=0.0): return box[0] - tol <= (b[0] + b[2]) / 2 <= box[2] + tol and box[1] - tol <= (b[1] + b[3]) / 2 <= box[3] + tol
def esc(t): return html.escape(t, quote=False)
def width(text): return sum(1.67 if ord(ch) > 0x2E80 else 1 for ch in text)


# ---------------------------------------------------------------------- reading
class Sheet:
    """One page: its lines, code, pictures and paths in points of a page 960 wide."""

    def __init__(self, path, n, pictures):
        self.path, self.n = path, n
        self.pdf = pdfium.PdfDocument(path)
        page = self.page = self.pdf[n - 1]  # it stays open: the pictures below are handles into it
        self.W, self.H = page.get_size()
        self.f = f = pk.PAGE_W / self.W
        self.high = self.H * f
        self.img = np.asarray(page.render(scale=2 * f).to_pil().convert("RGB"))
        self.paths, self.pics, self.drawn = [], [], []
        things = ob.objects(page)
        drawn = {id(q): g for q in things if isinstance(q, ob.Path) for g in [outlines.read(q)] if g and "가" <= g[0] <= "힣"}
        for q in things:
            if id(q) in drawn:  # a Korean letter that is drawn as a shape
                ch, bold, em, x, y, end, _ = drawn[id(q)]
                self.drawn.append((ch, bold, em * f, x * f, y * f, end * f, q.fill))
                continue
            if isinstance(q, ob.Path):
                q.d = [(s[0], *(v * f for v in s[1:])) for s in q.d]
                q.x0, q.y0, q.x1, q.y1, q.width = q.x0 * f, q.y0 * f, q.x1 * f, q.y1 * f, q.width * f
                q.dash = tuple(v * f for v in q.dash)
                if q.x1 < 0 or q.y1 < 0 or q.x0 > 960 or q.y0 > self.high:
                    continue
                if q.fill and q.x1 - q.x0 > 24 and q.y1 - q.y0 > 12 and boxlike(q.d):
                    self.seen_color(q)
                self.paths.append(q)
            else:
                self.pics.append(Picture(max(0, q.x0 * f), max(0, q.y0 * f), min(960, q.x1 * f), min(self.high, q.y1 * f), z=q.z, raw=q.raw, what="screen", blocks=[], full=(q.full[2] - q.full[0]) * f))
        self.pics = [p for p in self.pics if p.w > 2 and p.h > 2]
        self.codes = []
        for p in pictures:
            b = tuple(v * f for v in p["box"])
            if p["kind"] == "skip" and p.get("say") == "ground": continue
            mine = min((q for q in self.pics if q.what == "screen" and not q.blocks), key=lambda q: max(abs(u - v) for u, v in zip(q.b, b)), default=None)
            if mine is None or max(abs(u - v) for u, v in zip(mine.b, b)) > 3:
                continue
            mine.what, mine.say = p["kind"], p.get("say", "")
            mine.flat = p.get("flat", [])
            if mine.what == "code" and not p["blocks"]: mine.what = "screen"  # nothing was read: better a drawing than a hole
            if mine.what == "shape": mine.what, mine.plain = "screen", True  # a formula, or letters whose form is the point
            for k in p["blocks"] if p["kind"] == "code" else ():
                if k["kind"] == "fig":  # a part of the picture that is a drawing: a chart under its code
                    x0, y0, x1, y1 = (v * f for v in k["box"])
                    self.pics.append(Picture(x0, y0, x1, y1, z=mine.z, raw=mine.raw, what="screen", blocks=[None], full=mine.full))
                    mine.figs = getattr(mine, "figs", []) + [(x0, y0, x1, y1)]
                    continue
                rows = []
                for x, y, em, text in k["lines"]:
                    step = 0.6 * em * f
                    lead = len(text) - len(text.lstrip())
                    if text.strip():
                        low = 0.2 * em if re.search(r"[gjpqy(){}\[\],;_@$|/\\]", text) else 0.02 * em
                        rows.append((x * f, (y - low) * f, em * f, step, text.rstrip()))
                if rows:
                    x1 = max(x + step * width(t) for x, _y, _e, step, t in rows)
                    q = Code(min(x + step * (len(t) - len(t.lstrip())) for x, _y, _e, step, t in rows), rows[0][1] - 0.95 * rows[0][2], x1, rows[-1][1] + 0.3 * rows[-1][2],
                             what=k["kind"], rows=rows, pic=mine, z=mine.z, marks=[], holes=[])
                    mine.blocks.append(q); self.codes.append(q)
        self.lines = self.read_lines(page)
        self.on_light()

    def on_light(self):
        """Code stands on a light ground here: a dark sheet behind the code pictures goes, and what was written or drawn
        in a light color over them gets a dark one."""
        dark = [p.b for p in self.pics if p.what == "code"]
        if not dark:
            return
        for q in list(self.paths):
            if q.fill and light(q.fill) < 90 and q.x1 - q.x0 > 150 and q.y1 - q.y0 > 60 and boxlike(q.d) and any(max(gap((q.x0, q.y0, q.x1, q.y1), b)) < 3 for b in dark):
                self.paths.remove(q)
                dark.append((q.x0, q.y0, q.x1, q.y1))

        def ink(rgb): return (92, 70, 156) if max(rgb) - min(rgb) > 12 else (28, 38, 41)
        for q in self.paths:
            if q.stroke and light(q.stroke) > 165 and any(center((q.x0, q.y0, q.x1, q.y1), b, 3) for b in dark): q.stroke = ink(q.stroke)
        for ln in self.lines:
            for r in ln.runs:
                if light(r.rgb) > 165 and any(center(r.b, b, 6) for b in dark): r.rgb = ink(r.rgb)

    def read_lines(self, page):
        f = self.f
        runs, now = [], None
        letters = ob.letters(page)
        self.weigh(letters)
        for q in letters:
            if q is None:
                now = None
                continue
            x, y, end, em = q.x * f, q.y * f, q.end * f, q.em * f
            if q.ch in " \u00a0":
                if now:
                    now.t += MADE if getattr(q, "made", False) else " "
                continue
            if em < 1.5:
                continue
            mono = getattr(q, "mono", False) or bool(now and now.mono and "\u3131" <= q.ch <= "\ud7a3" and x - now.x1 < 1.2 * em)  # Korean words in code have another face
            look = (q.rgb, q.bold, mono)
            if now and self.drawn and x - now.x1 > 0.5 * em and any(abs(g[4] - y) < 0.3 * em and now.x1 - 0.2 * em < g[3] < x for g in self.drawn):
                now = None  # a drawn letter stands between
            if now and abs(y - now.base) < 0.12 * em and abs(em - now.em) < 0.08 * em and look == now.look and -0.6 * em < x - now.x1 < 1.5 * em:
                if x - now.x1 > 0.24 * em and not now.t.endswith((" ", MADE)):
                    now.t += MADE
                now.t += q.ch
                now.x1 = max(now.x1, end)
            else:
                now = Run(x, y - 0.88 * em, end, y + 0.22 * em, t=q.ch, base=y, em=em, rgb=q.rgb, bold=q.bold, look=look, deco="", mono=mono)
                runs.append(now)
        runs += self.drawn_runs(runs)
        under = [r for r in runs if r.t.strip() and not self.shown(r)]
        runs = [r for r in runs if r.t.strip() and r not in under and not (not re.search(r"\w", r.t) and any(abs(u.base - r.base) < 0.3 * u.em and 0 <= u.x0 - r.x1 < 2 * u.em for u in under))]
        self.paths = [q for q in self.paths if not (max(q.w, q.h) < 14 and any(0 <= u.x0 - q.x1 < 2.6 * u.em and abs((q.y0 + q.y1) / 2 - (u.base - 0.34 * u.em)) < 0.42 * u.em for u in under))]  # its bullet
        self.under = [snippets.neutral(r.t.replace(MADE, " ")).strip() for r in sorted(under, key=lambda r: (round(r.base), r.x0)) if re.search("[가-힣A-Za-z]{2}", r.t)]
        for r in runs: r.t = snippets.neutral(r.t)
        lines = []
        for r in sorted(runs, key=lambda r: (r.base, r.x0)):
            for ln in lines:
                a = ln[-1]
                if abs(a.base - r.base) < 0.3 * min(a.em, r.em) and -0.5 * a.em < r.x0 - max(q.x1 for q in ln) < 1.6 * max(a.em, r.em):
                    if r.x0 - a.x1 > (0.12 if "drawn" in (a.deco, r.deco) else 0.24) * min(a.em, r.em) and not a.t.endswith((" ", MADE)):
                        a.t += MADE
                    ln.append(r)
                    break
            else:
                lines.append([r])
        for ln in lines: gaps(ln)
        return sorted((Line(ln) for ln in lines), key=lambda q: (q.base, q.x0))

    def weigh(self, letters):
        """Korean letters whose face has no name in the file do not say that they are bold: the width of their strokes does
        (over the decks 0.06 to 0.08 of an em for the plain face, 0.095 to 0.13 for the bold one)."""
        mine = [q for q in letters if q is not None and getattr(q, "nameless", False) and "가" <= q.ch <= "힣"]
        if not mine:
            return
        s, last = 4 * self.f, False
        img = np.asarray(self.page.render(scale=s).to_pil().convert("RGB"))
        for q in mine:
            x0, y0, x1, y1 = (int(v * s) for v in q.box)
            b = img[max(0, y0 - 2):y1 + 3, max(0, x0 - 2):x1 + 3]
            w = tk.stem(b, pk.mode_color(b), q.rgb, q.em * s) if b.size else 0
            q.bold = last = w > 0.09 if w > 0.04 else last

    def seen_color(self, q):
        """A box that a browser painted half clear says its full color: take the one that the page shows along its rim."""
        x0, y0, x1, y1 = (int(round(v * 2)) for v in (max(0, q.x0), max(0, q.y0), min(960, q.x1), min(self.high, q.y1)))
        m = 7  # the rim lies a little inside, past round corners and a line around the box
        if x1 - x0 < 4 * m or y1 - y0 < 3 * m:
            return
        rim = np.concatenate([self.img[y0 + m, x0 + 2 * m:x1 - 2 * m], self.img[y1 - m, x0 + 2 * m:x1 - 2 * m]]).reshape(-1, 3)
        most = np.median(rim, axis=0)
        same = np.abs(rim - most).max(axis=1) < 6
        if same.mean() > 0.9 and np.abs(most - np.array(q.fill)).max() > 24 and light(tuple(most)) > light(q.fill) + 20:
            q.fill, q.alpha = tuple(int(v) for v in most), 1.0

    def drawn_runs(self, runs):
        """The letters that are drawn as shapes, as runs on the lines of the letters beside them."""
        rows, out = [], []
        for g in sorted(self.drawn, key=lambda g: g[4]):
            row = next((r for r in rows if abs(r[-1][4] - g[4]) < 0.2 * g[2]), None)
            if row is None: rows.append([g])
            else: row.append(g)
        for row in rows:
            now = None
            for ch, bold, em, x, y, end, rgb in sorted(row, key=lambda g: g[3]):
                between = now and any(abs(r.base - y) < 0.3 * em and now.x1 - 0.3 * em < (r.x0 + r.x1) / 2 < x + 0.3 * em for r in runs)
                if now and not between and rgb == now.rgb and bold == now.bold and abs(em - now.em) < 0.1 * em and x - now.x1 < 1.5 * em:
                    now.t += (" " if x - now.x1 > 0.12 * em else "") + ch
                    now.x1 = end
                    continue
                beside = [r for r in runs if abs(r.base - y) < 0.2 * em and 0.6 < r.em / em < 1.6]
                base = min(beside, key=lambda r: abs(r.base - y)).base if beside else row[0][4]
                now = Run(x, base - 0.88 * em, end, base + 0.22 * em, t=ch, base=base, em=em, rgb=rgb, bold=bold, look=(rgb, bold, False), deco="drawn", mono=False)
                out.append(now)
        return out

    def shown(self, r):
        """Do the letters of a run show on the page, or does something lie over them?"""
        if not re.search(r"[0-9A-Za-z가-힣]", r.t):
            return True
        x0, y0, x1, y1 = (max(0, int(v * 2)) for v in (r.x0, r.base - 0.7 * r.em, r.x1, r.base + 0.05 * r.em))
        part = self.img[y0:y1 + 1, x0:x1 + 1].astype(np.int16)
        if not part.size:
            return False
        d = np.abs(part - np.array(r.rgb)).max(axis=2)
        return bool((d < 70).mean() > 0.012 and (d > 24).any())


# ---------------------------------------------------------------------- what the shapes are for
def boxlike(d):
    """Is an outline a box, with sharp or round corners?"""
    if sum(t[0] == "M" for t in d) != 1 or len(d) < 4:
        return False
    if d[-1][0] != "Z" and max(abs(d[-1][-2] - d[0][1]), abs(d[-1][-1] - d[0][2])) > 1:
        return False  # it does not close: a line with corners
    b = ob.extent(d)
    along, at = 0.0, None
    for t in d:
        if t[0] == "L":
            dx, dy = abs(t[1] - at[0]), abs(t[2] - at[1])
            if min(dx, dy) > 0.8: return False
            along += dx + dy
        elif t[0] == "C" and max(abs(t[5] - at[0]), abs(t[6] - at[1])) > 0.5 * min(b[2] - b[0], b[3] - b[1]) + 1:
            return False
        if t[0] != "Z": at = t[-2:]
    first = d[0][1:3]
    along += abs(at[0] - first[0]) + abs(at[1] - first[1])
    return along > 0.55 * 2 * (b[2] - b[0] + b[3] - b[1])


def hollow(q):
    """Two outlines, one a little inside the other, filled between them: a frame or a ring. (thickness, is it a box)"""
    if not q.fill or sum(t[0] == "M" for t in q.d) != 2:
        return None
    k = max(i for i, t in enumerate(q.d) if t[0] == "M")
    a, b = ob.extent(q.d[:k]), ob.extent(q.d[k:])
    if not a or not b: return None
    if size(a) < size(b): a, b = b, a
    edge = [b[0] - a[0], b[1] - a[1], a[2] - b[2], a[3] - b[3]]
    if min(edge) < 0.1 or max(edge) > 9 or max(edge) > 2.2 * min(edge) + 1:
        return None
    turns = sum(t[0] == "C" for t in q.d)
    straight = max((abs(u[-2] - v[-2]) + abs(u[-1] - v[-1]) for u, v in zip(q.d, q.d[1:]) if v[0] == "L"), default=0)
    return sum(edge) / 4, straight > 0.5 * max(a[2] - a[0], a[3] - a[1]) or not turns


def sort_paths(s: Sheet):
    """Give every path its part on the page: ground, rule, bullet, line under letters, note, frame, mask, or a drawing."""
    lines = s.lines
    for q in s.paths:
        q.hollow = hollow(q)
    for q in s.paths:
        if q.w > 0.93 * 960 and q.h > 0.86 * s.high or q.fill and q.w > 0.98 * 960:
            q.role = "ground"
        elif q.w > 180 and q.h < 3 and q.y0 < 0.28 * s.high and (q.x0 < 12 or any(ln.em > 23 and 0 <= q.y0 - ln.base < 1.2 * ln.em and q.x0 - 5 < ln.x0 and ln.x1 < q.x1 + 5 for ln in lines)):  # under the title
            q.role = "rule"
            for t in s.paths:
                if max(t.w, t.h) < 6 and max(gap((q.x0, q.y0, q.x1, q.y1), (t.x0, t.y0, t.x1, t.y1))) < 3 and min(abs(t.x0 - q.x1), abs(t.x1 - q.x0)) < 6:
                    t.role = "rule"
    for q in s.paths:  # bullets
        if q.role or max(q.w, q.h) > 0.8 * 18 or min(q.w, q.h) < 1.5:
            continue
        if any(t is not q and t.stroke and max(t.w, t.h) > 24 and len(t.d) <= 4 and any(max(gap((x, y, x, y), (q.x0, q.y0, q.x1, q.y1))) < 3 for x, y in ends(t)) for t in s.paths if not t.role):
            continue
        near = [ln for ln in lines if -1 <= ln.x0 - q.x1 < 2.6 * ln.em and abs((q.y0 + q.y1) / 2 - (ln.base - 0.34 * ln.em)) < 0.42 * ln.em and max(q.w, q.h) < 0.62 * ln.em]
        best = min(near, key=lambda ln: ln.x0 - q.x1, default=None)
        if best and not best.bullet:
            best.bullet = "◦" if not q.fill else "•" if len(q.d) > 8 else "▪"
            best.bx = q.x0
            q.role = "bullet"
    for ln in lines:  # bullets that are letters
        m = SIGNS.match(ln.text)
        if m and not ln.bullet and len(ln.text) > len(m[0]):
            first = ln.runs[0]
            ln.bullet, ln.bx = {"○": "◦", "■": "▪", "●": "•", "·": "•", "∙": "•"}.get(m[1], m[1]), ln.x0
            rest = first.t[len(m[0]):] if len(first.t) > len(m[0]) else ""
            if rest.strip():
                first.x0 += (first.x1 - first.x0) * (1 - tk_width(rest) / max(0.1, tk_width(first.t)))
                first.t = rest
            elif len(ln.runs) > 1:
                ln.runs = ln.runs[1:]
            ln.fit()
    for q in s.paths:
        if q.role:
            continue
        box = (q.x0, q.y0, q.x1, q.y1)
        if q.h < 2.6 and q.w > 6 and (q.fill or q.stroke):  # a line under or through letters
            for ln in lines:
                if q.x0 >= ln.x0 - 0.4 * ln.em and q.x1 <= ln.x1 + 0.4 * ln.em and ln.base - 0.62 * ln.em < (q.y0 + q.y1) / 2 < ln.base + 0.36 * ln.em:
                    through = (q.y0 + q.y1) / 2 < ln.base - 0.12 * ln.em
                    for r in ln.runs:
                        if min(r.x1, q.x1) - max(r.x0, q.x0) > 0.5 * r.w:
                            r.deco += "s" if through else "u"
                    q.role = "under"
                    break
        if q.role:
            continue
        held = [p for p in s.pics if p.z > q.z and center(p.b, box) and size(p.b) < 1.2 * size(box)] if q.fill and size(box) > 9000 and boxlike(q.d) else []
        over = [u for u in s.codes if q.z > u.z and common(box, u.b) > 0.4 * min(size(box), size(u.b))] if q.fill and q.alpha > 0.9 and boxlike(q.d) else []
        if held:
            q.role = "sheet"
        elif over and not any(center(ln.b, box, 1) for ln in lines):  # a cover: what is to be filled in
            q.role = "cover"
            for u in over: u.holes.append(box)
        elif q.fill and min(q.fill) > 250 and not q.stroke:
            q.role = "mask"
        elif q.fill and light(q.fill) > 225 and max(q.fill) - min(q.fill) < 8 and not q.stroke and size(box) > 400:
            q.role = "panel"  # a pale gray ground
        elif q.hollow and q.w > 12 and q.h > 9:
            q.role = "frame" if q.hollow[1] else ""
        elif q.stroke and not q.fill and q.w > 12 and q.h > 9 and boxlike(q.d):
            q.role = "frame"
        elif q.fill and q.h > 8 and q.w > 14:
            words = [ln for ln in lines if center(ln.b, box, 1)]
            if words and size(box) < (10 if any(t.role == "card" for t in s.paths) else 6) * sum(size(ln.b) for ln in words) + 1500:
                q.role = "note"


def cards_and_grids(s: Sheet):
    """Decks that are made of cards: a picture that is only the soft shadow of a box goes and the box is a card, and boxes
    that tile a rectangle are a table."""
    s.grids = []
    boxes = [q for q in s.paths if q.fill and q.alpha > 0.9 and q.w > 14 and q.h > 8 and q.w < 0.93 * 960 and boxlike(q.d)]
    for p in s.pics:
        for q in boxes:
            rim = q.x0 - p.x0, q.y0 - p.y0, p.x1 - q.x1, p.y1 - q.y1
            if p.what == "screen" and q.z > p.z and min(rim) > 1 and max(rim) < 24 and size((q.x0, q.y0, q.x1, q.y1)) > 0.7 * size(p.b):
                p.what, q.role = "shadow", "card"
    tiles = [q for q in boxes if not q.role and len(q.d) <= 6]
    parent = list(range(len(tiles)))

    def root(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]; i = parent[i]
        return i
    for i, a in enumerate(tiles):
        for j in range(i):
            b = tiles[j]
            ox, oy = min(a.x1, b.x1) - max(a.x0, b.x0), min(a.y1, b.y1) - max(a.y0, b.y0)
            if abs(ox) < 1.2 and oy > 0.6 * min(a.h, b.h) or abs(oy) < 1.2 and ox > 0.6 * min(a.w, b.w): parent[root(i)] = root(j)
    groups = {}
    for i, q in enumerate(tiles): groups.setdefault(root(i), []).append(q)

    def cuts(values):
        out = []
        for v in sorted(values):
            if not out or v - out[-1] > 2.5: out.append(v)
        return out
    for g in groups.values():
        box = union((q.x0, q.y0, q.x1, q.y1) for q in g)
        xs, ys = cuts([q.x0 for q in g] + [box[2]]), cuts([q.y0 for q in g] + [box[3]])
        if len(xs) < 3 or len(ys) < 3 or len(g) != (len(xs) - 1) * (len(ys) - 1) or sum(q.w * q.h for q in g) < 0.95 * size(box):
            continue
        runs = [r for ln in s.lines for r in ln.runs if center(r.b, box)]
        rows = []
        for y0, y1 in zip(ys, ys[1:]):
            row = []
            for x0, x1 in zip(xs, xs[1:]):
                mine = {}
                for r in runs:
                    if center(r.b, (x0, y0, x1, y1)): mine.setdefault(round(r.base / 3), []).append(r)
                row.append("<br>".join(line_html(Line(v)) for _, v in sorted(mine.items())))
            rows.append(row)
        head = light(min(g, key=lambda q: (q.y0, q.x0)).fill) < 110
        if head: rows[0] = [re.sub(r'<i class="\w">|</i>|</?b>', "", v) for v in rows[0]]
        cells_ = lambda row, tag: "".join(f"<{tag}>{v}</{tag}>" for v in row)
        s.grids.append(Box(*box, kind="grid", html='<div class="tb"><table>' + (f"<thead><tr>{cells_(rows[0], 'th')}</tr></thead>" if head else "") + "<tbody>"
                           + "".join(f"<tr>{cells_(row, 'td')}</tr>" for row in rows[head:]) + "</tbody></table></div>"))
        for q in s.paths:
            if inside((q.x0, q.y0, q.x1, q.y1), box, 1.5): q.role = "grid"
        s.lines = [ln for ln in s.lines if not center(ln.b, box)]


def set_code(s: Sheet):
    """Lines in a fixed-width face on a pale box of their own are code."""
    def share(ln):
        letters = [(ch, r.mono) for r in ln.runs for ch in r.t if not ch.isspace() and not "\u3131" <= ch <= "\ud7a3"]
        return sum(m for _, m in letters) / len(letters) if letters else 0
    for q in s.paths:
        if q.role not in ("panel", "note", "") or not q.fill or light(q.fill) < 200 or not boxlike(q.d) or q.w < 120:
            continue
        box = (q.x0, q.y0, q.x1, q.y1)
        mine = [ln for ln in s.lines if center(ln.b, box, 1)]
        if not mine or sum(share(ln) > 0.7 for ln in mine) < 0.75 * len(mine) or re.search(r"(?:니다|세요|어요|아요)\s*[.?!]\s*$", mine[-1].text):
            continue
        rows = []
        for ln in sorted(mine, key=lambda ln: (round(ln.base / 4), ln.x0)):
            last = rows[-1] if rows else None
            if last and abs(last[1] - ln.base) < 0.4 * ln.em:  # a remark at the right of its line
                rows[-1] = (*last[:4], last[4] + " " * max(1, round((ln.x0 - last[5]) / last[3])) + ln.text.rstrip(), ln.x1)
            else: rows.append((ln.x0, ln.base, ln.em, 0.6 * ln.em, ln.text.rstrip(), ln.x1))
        rows = [r[:5] for r in rows]
        s.codes.append(Code(min(r[0] for r in rows), rows[0][1] - 0.95 * rows[0][2], max(ln.x1 for ln in mine), rows[-1][1] + 0.3 * rows[-1][2],
                            what="code", rows=rows, pic=Box(*box), z=q.z, marks=[], holes=[]))
        q.role = "panel"
        s.lines = [ln for ln in s.lines if ln not in mine]


def remarks(s: Sheet):
    """A remark (# ...) that the slide writes at the right of a line of code or output belongs to that line."""
    said = [ln for ln in s.lines if not ln.bullet and re.match(r"\s*#\s*\S", ln.text)]
    for ln in said:
        if any(o is not ln and abs(o.x0 - ln.x0) < 6 and abs(o.base - ln.base) < 1.8 * ln.em for o in said):
            continue  # one of several lines that stand together
        around = [u for u in s.codes if u.pic.x0 < ln.x0 < u.pic.x1 and u.pic.y0 < ln.base < u.pic.y1]
        near = min(around, key=lambda u: size(u.pic.b)).pic if around else None  # the window it stands in, or stands beside
        rows = [(abs(y - ln.base), u, k) for u in s.codes if u.what in ("code", "out") and (u.pic is near or not near and -1 < ln.x0 - u.pic.x1 < 26)
                for k, (x, y, em, step, text) in enumerate(u.rows) if text.strip() and abs(y - ln.base) < 0.5 * em and -em < ln.x0 - x - step * width(text) < (999 if near else 56)]
        if rows:
            _, u, k = min(rows, key=lambda r: r[0])
            u.rows[k] = (*u.rows[k][:4], u.rows[k][4] + "  " + (SAID if u.what == "out" else "") + ln.text.strip())
            u.x1 = max(u.x1, ln.x1)
            s.lines.remove(ln)
            s.paths = [q for q in s.paths if not (q.fill and q.y1 - q.y0 < 2.2 * ln.em and q.x1 - q.x0 < 1.1 * ln.w and center((q.x0, q.y0, q.x1, q.y1), ln.b))]  # the color behind its words


def numbered(s: Sheet):
    """A number in a colored disc at the left of a text is the number of that text."""
    for q in s.paths:
        if q.role or not q.fill or not 9 < q.w < 34 or abs(q.w - q.h) > 0.12 * q.w or sum(t[0] == "C" for t in q.d) < 4:
            continue
        box = (q.x0, q.y0, q.x1, q.y1)
        sign = [ln for ln in s.lines if center(ln.b, box, 1)]
        if len(sign) != 1 or not re.fullmatch(r"\d", sign[0].text.strip()):
            continue
        cy = (q.y0 + q.y1) / 2
        beside = [ln for ln in s.lines if ln is not sign[0] and 0 < ln.x0 - q.x1 < 2.4 * ln.em and abs((ln.y0 + ln.y1) / 2 - cy) < 1.5 * ln.em]
        if not beside or any(t is not q and not t.role and t.fill and t.w > 34 and t.w < 300 and center(box, (t.x0, t.y0, t.x1, t.y1), 6) for t in s.paths):  # in a box of a drawing it stays where it is
            continue
        first = min(beside, key=lambda ln: ln.base)
        if sign[0].text.strip() == "0":
            continue
        a = first.runs[0]
        first.runs.insert(0, Run(a.x0, a.y0, a.x0, a.y1, t="①②③④⑤⑥⑦⑧⑨"[int(sign[0].text) - 1] + " ", base=a.base, em=a.em, rgb=(28, 38, 41), bold=False, deco="", mono=False))
        s.lines.remove(sign[0])
        q.role = "number"
    rows = []  # 01, 02 ... in a column of their own: each belongs to the text on its line
    for ln in s.lines:
        if re.fullmatch(r"\d{1,2}\.?", ln.text.strip()):
            right = [o for o in s.lines if o is not ln and abs(o.base - ln.base) < 0.25 * ln.em and 0 < o.x0 - ln.x1 < 4 * ln.em]
            if right: rows.append((ln, min(right, key=lambda o: o.x0)))
    if len(rows) > 2 and max(a.x0 for a, _ in rows) - min(a.x0 for a, _ in rows) < 3:
        for a, b in rows:
            a.runs[-1].t = a.runs[-1].t.rstrip() + " "
            b.runs[:0] = a.runs
            b.fit()
            s.lines.remove(a)


def tk_width(text):
    return sum(tk.adv(ch) for ch in text) if hasattr(tk, "adv") else width(text)


# ---------------------------------------------------------------------- pictures
def alone(s: Sheet, pic, limit=2600):
    """The pixels of one picture without what lies over it, pixels to a point (of the 960), whether it is a JPEG, and how many
    pixels it has to a point itself."""
    w, h = ctypes.c_uint(), ctypes.c_uint()
    native = w.value / max(0.5, pic.full) if c.FPDFImageObj_GetImagePixelSize(pic.raw, w, h) and w.value else 3.0
    scale = min(max(2.0, min(native, 4.0)), limit / max(pic.w, pic.h))
    img = ob.alone(s.path, s.n, pic.z, [v / s.f for v in pic.b], scale * s.f)
    name, jpeg = ctypes.create_string_buffer(40), False
    for k in range(c.FPDFImageObj_GetImageFilterCount(pic.raw)):
        c.FPDFImageObj_GetImageFilter(pic.raw, k, name, 40)
        jpeg |= name.value.startswith(b"DCT")
    return img, scale, jpeg, native


def wipe(img, seen, k, jpeg):
    """The picture without the words that were read: every piece of ink that lies in the box of a word goes, whatever its color;
    lines and frames that run through the box stay."""
    out = img.copy()
    H, W = img.shape[:2]
    for r in seen:
        ix0, iy0, ix1, iy1 = r.tags["ink"]
        pad = max(2, 0.1 * r.fs * k)
        x0, y0, x1, y1 = max(0, int(ix0 * k - pad)), max(0, int(iy0 * k - pad)), min(W, int(ix1 * k + pad) + 1), min(H, int(iy1 * k + pad) + 1)
        b = out[y0:y1, x0:x1]
        if min(b.shape[:2]) < 3:
            continue
        bg = np.array(r.bg, np.uint8)
        d = np.abs(b.astype(np.int16) - bg).max(axis=2)
        n, cc, st, _ = cv2.connectedComponentsWithStats((d > (24 if jpeg else 8)).astype(np.uint8), connectivity=8)
        for i in range(1, n):
            x, y, w, h, _a = st[i]
            through = x == 0 and x + w == b.shape[1] and h < 0.3 * b.shape[0] or y == 0 and y + h == b.shape[0] and w < 0.2 * b.shape[0]
            big = (x == 0) + (y == 0) + (x + w == b.shape[1]) + (y + h == b.shape[0]) >= 3 and w * h > 0.6 * b.shape[0] * b.shape[1]
            if not through and not big:
                zone = cv2.dilate((cc[y:y + h, x:x + w] == i).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0 if jpeg else cc[y:y + h, x:x + w] == i
                b[y:y + h, x:x + w][zone] = bg
        if jpeg:
            b[d <= 24] = bg
    return out


def no_shadow(img):
    """The soft shadow of a window on white, a stack of grays, becomes white: from the edges inward as far as the gray only creeps."""
    h, w = img.shape[:2]
    if min(h, w) < 120:
        return img
    gray = img.min(axis=2)
    soft = ((img.max(axis=2).astype(int) - gray < 16) & (gray > 70)).astype(np.uint8)
    out, reached = img.copy(), np.zeros((h + 2, w + 2), np.uint8)
    reached[1:-1, 1:-1] = 1 - soft
    base = cv2.GaussianBlur(img, (3, 3), 0)
    for x, y in [(1, 1), (w - 2, 1), (1, h - 2), (w - 2, h - 2), (w // 2, 1), (w // 2, h - 2), (1, h // 2), (w - 2, h // 2)]:
        if gray[y, x] > 225 and not reached[y + 1, x + 1]:
            cv2.floodFill(base, reached, (x, y), 0, (3, 3, 3), (3, 3, 3), 4 | cv2.FLOODFILL_MASK_ONLY | (2 << 8))
    out[reached[1:-1, 1:-1] == 2] = 255
    return out


def trace(s: Sheet, pic):
    """A picture as shapes and words: (svg of the shapes, words, pixels to a point, number of shapes)."""
    if getattr(pic, "traced", None):
        return pic.traced
    img, k, jpeg, native = alone(s, pic)
    for a, b, c_, d in getattr(pic, "flat", []):  # a photo inside a window: one color
        part = img[int(b / 100 * img.shape[0]):int(d / 100 * img.shape[0]), int(a / 100 * img.shape[1]):int(c_ / 100 * img.shape[1])]
        if part.size: part[:] = np.median(part.reshape(-1, 3), axis=0)
    img = no_shadow(img)
    seen = labels.find(img, [], k, jpeg) if ocr.available() and min(img.shape[:2]) > 12 and not getattr(pic, "plain", False) else []
    clean = wipe(img, seen, k, jpeg)
    words = s.words
    for r in seen: r.text = snippets.neutral(words.get(r.text.strip(), r.text))
    seen = [r for r in seen if r.text.strip()]
    if jpeg:
        clean = cv2.bilateralFilter(clean, 5, 24, 3)
        lab, colors = sh.segment(clean, tol=14, near=12, least=300, faint=34)
    else:
        lab, colors = sh.segment(clean, tol=4, near=9, specks=max(3, round(0.5 * k * k)))
    items = sh.shapes(lab, colors, least=max(4, round(0.5 * k * k)), eps=1.0, smooth=jpeg or native < 1.4 * k, holes=True)
    pic.traced = (items, colors, seen, k, img.shape)
    return pic.traced


# ---------------------------------------------------------------------- figures
def num(v):
    return f"{round(v * 2) / 2:g}"


def path_svg(q, ox, oy):
    d, last = [], ""
    for t in q.d:
        if t[0] == "Z":
            d.append("z"); last = "z"
            continue
        pts = " ".join(num((v - (ox if k % 2 == 0 else oy)) * U) for k, v in enumerate(t[1:]))
        d.append((t[0] if t[0] != last or t[0] == "M" else " ") + pts); last = t[0]
    a = [f'd="{"".join(d)}"', f'fill="{pk.hexc(q.fill)}"' if q.fill else 'fill="none"']
    if q.fill and sum(t[0] == "M" for t in q.d) > 1: a.append('fill-rule="evenodd"')
    if q.stroke:
        a.append(f'stroke="{pk.hexc(q.stroke)}"')
        w = max(0.6, q.width) * U
        if abs(w - 1) > 0.1:
            a.append(f'stroke-width="{w:.1f}"'.replace('.0"', '"'))
        if q.dash:
            a.append('stroke-dasharray="' + " ".join(f"{v * U:.0f}" for v in q.dash) + '"')
    if q.alpha < 0.97:
        a.append(f'opacity="{q.alpha:.2f}"')
    return f"<path {' '.join(a)}/>"


def words_svg(r, ox, oy):
    """One run of a slide's own letters in a figure."""
    t = r.t.strip()
    a = f'x="{num((r.x0 - ox) * U)}" y="{num((r.base - oy) * U)}" font-size="{r.em * U:.0f}"'
    if len(t) > 1:
        a += f' textLength="{(r.x1 - r.x0) * U:.0f}" lengthAdjust="spacingAndGlyphs"'
    if r.bold: a += ' font-weight="600"'
    if r.mono: a += ' class="m"'
    col = pk.hexc(r.rgb)
    if col not in ("#000000", "#1c2629"): a += f' fill="{col}"'
    if "s" in r.deco: a += ' text-decoration="line-through"'
    elif "u" in r.deco: a += ' text-decoration="underline"'
    return f"<text {a}>{esc(t)}</text>"


def label_svg(r, k, dx, dy, m):
    """One word read from a picture: r in points of the picture, dx, dy its corner in units of the figure."""
    t = r.text.strip()
    side = r.tags["side"]
    along = (r.y1 - r.y0 if side else r.x1 - r.x0) * m
    x, y = (r.tags["base"], r.y1) if side else (r.x0, r.tags["base"])
    x, y = dx + x * m, dy + y * m
    a = f'x="{num(x)}" y="{num(y)}" font-size="{r.fs * m:.0f}"'
    if len(t) > 1: a += f' textLength="{along:.0f}" lengthAdjust="spacingAndGlyphs"'
    if side: a += f' transform="rotate(-90 {num(x)} {num(y)})"'
    if r.stem >= 0.125: a += ' font-weight="600"'
    col = pk.hexc(r.color)
    if col != "#1c2629": a += f' fill="{col}"'
    return f"<text {a}>{esc(t)}</text>"


def figure_svg(s: Sheet, fig):
    """The SVG of a group of things, painted in the order of the page."""
    pad = 3
    x0, y0, x1, y1 = max(0, fig.x0 - pad), max(0, fig.y0 - pad), min(960, fig.x1 + pad), min(s.high, fig.y1 + pad)
    out, n = [], 0
    for q in sorted(fig.parts, key=lambda q: q.z):
        if q.kind == "pic":
            items, colors, seen, k, shape = trace(s, q)
            n += len(items)
            skip = {0} if items and items[0][0] >= 0.97 * shape[0] * shape[1] and min(colors[items[0][1]]) > 250 else set()
            m = U / k
            out.append(f'<g transform="translate({num((q.x0 - x0) * U)} {num((q.y0 - y0) * U)}) scale({m:.4g})">{sh.svg(items, colors, skip=skip)}</g>')
            if seen:
                out.append('<g class="tx">' + "".join(label_svg(r, k, (q.x0 - x0) * U, (q.y0 - y0) * U, U) for r in seen) + "</g>")
        elif q.kind == "path":
            out.append(path_svg(q, x0, y0)); n += 1
        elif q.kind == "code":
            if any(p.kind == "pic" and p.z < q.z and common(p.b, q.b) > 0.1 * size(q.b) for p in fig.parts):  # a window over another one hides it
                a = q.pic.b if len(q.pic.blocks) == 1 else (q.x0 - 6, q.y0 - 3, q.x1 + 6, q.y1 + 2)
                out.append(f'<rect x="{num((a[0] - x0) * U)}" y="{num((a[1] - y0) * U)}" width="{num((a[2] - a[0]) * U)}" height="{num((a[3] - a[1]) * U)}" fill="#fff" stroke="#b9c6c2"/>')
            elif q.what == "out" and any(p.kind == "path" and p.fill and light(p.fill) < 170 and common((p.x0, p.y0, p.x1, p.y1), q.b) > 0.5 * size(q.b) for p in fig.parts):
                out.append(f'<rect x="{num((q.x0 - 6 - x0) * U)}" y="{num((q.y0 - 3 - y0) * U)}" width="{num((q.w + 12) * U)}" height="{num((q.h + 5) * U)}" rx="6" fill="#fff"/>')
            if q.what == "code" and q.rows:
                out.append(f'<rect x="{num((q.x0 - 6 - x0) * U)}" y="{num((q.y0 - 3 - y0) * U)}" width="{num((q.w + 12) * U)}" height="{num((q.h + 5) * U)}" rx="6" fill="#f2f5f4"/>')
            tx = []
            for x, y, em, step, t in q.rows:
                t = t.replace(SAID, "")
                for a, y0_, b, y1_ in q.holes:
                    if y0_ < y - 0.35 * em < y1_:
                        a, b = max(0, round((a - x) / step)), max(0, round((b - x) / step))
                        t = (t.ljust(b)[:a] + "_" * max(0, b - a) + t[b:]).rstrip()
                lead = len(t) - len(t.lstrip())
                tx.append(f'<text x="{num((x + lead * step - x0) * U)}" y="{num((y - y0) * U)}" font-size="{em * U:.0f}" textLength="{width(t.strip()) * step * U:.0f}" lengthAdjust="spacingAndGlyphs">{esc(t.strip())}</text>')
            out.append(f'<g class="tx m">{"".join(tx)}</g>')
        elif q.kind == "line":
            sign = f'<text x="{num((q.bx - x0) * U)}" y="{num((q.base - y0) * U)}" font-size="{q.em * U:.0f}">{q.bullet}</text>' if q.bullet and q.bx is not None else ""
            out.append('<g class="tx">' + sign + "".join(words_svg(r, x0, y0) for r in q.runs) + "</g>")
    W, H = (x1 - x0) * U, (y1 - y0) * U
    fig.n, fig.box = n, (x0, y0, x1, y1)
    return f'<svg viewBox="0 0 {W:.0f} {H:.0f}" style="--w:{x1 - x0:.0f}" role="img" aria-label="@@ALT@@">{"".join(out)}</svg>'


def ends(q):
    """The two ends of a line or curve."""
    pts = [t[-2:] for t in q.d if t[0] != "Z"]
    return pts[0], pts[-1]


def under_way(q, u, obstacles):
    """Does something else stand between a block and the output below it?"""
    lane = (max(q.x0, u.x0), u.y1, min(q.x1, u.x1), q.y0)
    return lane[3] - lane[1] > 2 and any(common(lane, b) > 0.15 * size(lane) for b in obstacles)


def find_figures(s: Sheet, notes, frames, cells):
    """Groups of drawings and what they are tied to."""
    draw = [q for q in s.paths if not q.role]
    for q in frames:  # a small box with a word or two is part of a drawing when something points at it
        if q.w < 260 and q.h < 130:
            tips = [t for t in draw if any(max(gap((x, y, x, y), (q.x0, q.y0, q.x1, q.y1))) < 9 for x, y in ends(t)) and (t.stroke and not t.fill or max(t.w, t.h) < 90)]
            if tips: q.role = ""; draw.append(q)
    for q in frames:
        if q.role == "frame" and any(p.what == "screen" and common((q.x0, q.y0, q.x1, q.y1), p.b) > 0.5 * size((q.x0, q.y0, q.x1, q.y1)) and size(p.b) > 0.9 * size((q.x0, q.y0, q.x1, q.y1)) for p in s.pics):
            q.role = ""; draw.append(q)
    pics = [p for p in s.pics if p.what in ("screen", "mark") and not (p.w > 0.98 * 960 and p.h > 0.95 * s.high and s.lines)]
    solid = [q for q in s.lines if not q.role_used] + cells
    # long straight lines that only part the page
    for q in list(draw):
        if q.stroke and min(q.w, q.h) < 1.5 and max(q.w, q.h) > 110 and len(q.d) == 2:
            tips = [t for t in draw if t is not q and max(t.w, t.h) < 16 and any(gap((x, y, x, y), (t.x0, t.y0, t.x1, t.y1)) <= (3, 3) for x, y in ends(q))]
            tied = [t for t in solid + pics if any(max(gap((x, y, x, y), t.b)) < 8 for x, y in ends(q))]
            if not tips and not tied:
                q.role = "parting"; draw.remove(q)
    nodes = draw + pics + solid + notes
    parent = list(range(len(nodes)))

    def root(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]; i = parent[i]
        return i

    def tie(i, j): parent[root(i)] = root(j)
    box = [(q.x0, q.y0, q.x1, q.y1) for q in nodes]
    reach = [union([b] + [k.pic.b for k in q.blocks]) if getattr(q, "kind", "") == "cell" else b for q, b in zip(nodes, box)]  # an arrow points at the edge of a cell
    D, P = len(draw), len(draw) + len(pics)
    for i in range(D):
        a = nodes[i]
        line = a.stroke and not a.fill and (len(a.d) <= 4 or min(a.w, a.h) < 2)
        for j in range(len(nodes)):
            if i == j: continue
            g = max(gap(box[i], box[j]))
            if j < D:
                if g <= 5: tie(i, j)
            elif line:  # what its ends point at
                if any(max(gap((x, y, x, y), reach[j])) <= 14 for x, y in ends(a)) or common(box[i], box[j]) > 0 and nodes[j].kind == "pic": tie(i, j)
            elif g <= (max(7, 0.62 * nodes[j].em) if nodes[j].kind == "line" else 3):
                tie(i, j)
    for i in range(D, P):  # what lies on a picture of a program or a chart
        for j in range(D, len(nodes)):
            if j != i and common(box[i], box[j]) > (0.3 if j >= P else 0.02) * min(size(box[i]), size(box[j])): tie(i, j)
            if D <= j < P and j != i and max(gap(box[i], box[j])) < 2.5 and (abs(box[i][1] - box[j][1]) < 9 and abs(box[i][3] - box[j][3]) < 9 or abs(box[i][0] - box[j][0]) < 9 and abs(box[i][2] - box[j][2]) < 9): tie(i, j)
    groups = {}
    for i, q in enumerate(nodes): groups.setdefault(root(i), []).append(q)
    figs = []
    for g in groups.values():
        if any(q in draw or q in pics for q in g):
            figs.append(Figure(*union((q.x0, q.y0, q.x1, q.y1) for q in g), parts=g, z=0))
    again = True
    while again:  # what lies in the box of a figure is part of it
        again = False
        for a in figs:
            for q in solid + notes + pics:
                if q not in a.parts and not any(q in o.parts for o in figs) and common(a.b, q.b) > 0.5 * size(q.b):
                    a.parts.append(q); a.x0, a.y0, a.x1, a.y1 = union([a.b, q.b]); again = True
            for o in figs:
                if o is not a and common(a.b, o.b) > 0.35 * min(size(a.b), size(o.b)):
                    a.parts += o.parts; a.x0, a.y0, a.x1, a.y1 = union([a.b, o.b]); figs.remove(o); again = True
                    break
            if again: break
    return figs


# ---------------------------------------------------------------------- text
def run_html(r, plain=""):
    k = tone(r.rgb, (0, 0, 0) if light(r.rgb) > 200 else (255, 255, 255))
    t = esc(r.t)
    lead, core, tail = re.match(r"^(\s*)(.*?)(\s*)$", t, re.S).groups()
    if r.mono and len(re.findall("[A-Za-z0-9]", core)) >= len(re.findall("[가-힣]", core)): core = f"<code>{core}</code>"
    if r.bold: core = f"<b>{core}</b>"
    if "s" in r.deco: core = f"<s>{core}</s>"
    if "h" in r.deco: core = f"<mark>{core}</mark>"
    if k and k != plain: core = f'<i class="{k}">{core}</i>'
    return lead + core + tail


def line_html(ln, plain=""):
    """The runs of a line; neighbors of one look are one."""
    merged = []
    for r in ln.runs:
        q = merged[-1] if merged else None
        if q is not None and q.bold == r.bold and q.deco == r.deco and q.mono == r.mono and tone(q.rgb) == tone(r.rgb):
            q.t += r.t
        else:
            merged.append(Run(*r.b, t=r.t, rgb=r.rgb, bold=r.bold, deco=r.deco, em=r.em, base=r.base, mono=r.mono))
    return re.sub(r"\s+", " ", "".join(run_html(r, plain) for r in merged)).strip()


def group_lines(lines, solid=()):
    """Lines that stand under each other are one text."""
    groups = []
    for ln in sorted(lines, key=lambda q: (q.base, q.x0)):
        best = None
        left = ln.bx if ln.bullet else ln.x0
        for g in groups:
            last = g[-1]
            lead = ln.y0 - last.y1
            box = union(q.b for q in g)
            if not -0.5 * ln.em < lead < (3.6 if ln.bullet and any(q.bullet for q in g) else 1.5) * ln.em or min(ln.x1, box[2]) <= max(left, box[0]):
                continue
            if abs(left - (last.bx if last.bullet else last.x0)) > 6.5 * ln.em:
                continue
            u = union([box, ln.b])
            if any(common(u, b) > 4 for b in solid):
                continue
            if any(o is not g and common(u, union(q.b for q in o)) > 2 for o in groups):
                continue
            if best is None or lead < best[0]:
                best = (lead, g)
        if best: best[1].append(ln)
        else: groups.append([ln])
    return [Group(*union((min(q.x0, q.bx or q.x0), q.y0, q.x1, q.y1) for q in g), lines=g) for g in groups]


def text_html(g, plain="", center=False):
    """Paragraphs and nested lists of one group of lines."""
    items = []  # [html, level (0: no list), size, line]
    far = max(q.x1 for q in g.lines)
    wide = far - min(q.x0 for q in g.lines) > 8 * max(q.em for q in g.lines)  # in a narrow box every line ends near the edge
    left, mid = min(q.x0 for q in g.lines), [(q.x0 + q.x1) / 2 for q in g.lines]
    stands = not center and max(mid) - min(mid) > 1.2 * g.lines[0].em and not any(q.bullet for q in g.lines)  # not lines set around one middle
    marks = sorted({round(q.bx, 1) for q in g.lines if q.bullet})
    steps = []
    for x in marks:
        if not steps or x - steps[-1] > 5: steps.append(x)
    prev = None
    for ln in g.lines:
        h = line_html(ln, plain)
        if not h:
            continue
        level = 1 + max((k for k, x in enumerate(steps) if ln.bx >= x - 5), default=0) if ln.bullet else 0
        if prev is not None and not ln.bullet and items:
            lead = ln.base - prev.base
            same = abs(ln.em - prev.em) < 1.5 and lead < (2.6 if items[-1][1] and abs(ln.x0 - prev.x0) < 0.9 * ln.em else 1.75) * ln.em
            hang = abs(ln.x0 - prev.x0) < 0.9 * ln.em
            if same and hang and (wide and prev.x1 > far - 3.2 * ln.em or prev.x1 > 930) and not re.match(r"\s*(?:\d+[.)]|[-–#>]|\w+\s*:)", ln.text) and not center:
                before = prev.text
                glue = " " if before[-1:].isspace() else seam(before.strip(), ln.text.strip())
                items[-1][0] += glue + h
                prev = ln
                continue
            if same and hang and items[-1][1]:
                items[-1][0] += "<br>" + h
                prev = ln
                continue
            if same and items[-1][1] and ln.x0 > prev.x0 + 0.9 * ln.em:
                items[-1][0] += "<br>" + h
                prev = ln
                continue
        items.append([h, level, ln.em, ln])
        prev = ln
    out, open_ = [], 0
    for h, level, em, ln in items:
        while open_ > level: out.append("</li></ul>"); open_ -= 1
        if level:
            if open_ == level: out.append("</li><li>" + h)
            else:
                while open_ < level:
                    out.append("<ul><li>"); open_ += 1
                out.append(h)
        else:
            cls = "huge" if em >= 26 else "big" if em >= 21 else ""
            inset = (ln.x0 - left) / ln.em if stands else 0
            how = (f' class="{cls}"' if cls else "") + (f' style="padding-left:{round(2 * inset) / 2:g}em"' if 0.8 <= inset <= 5 else "")
            out.append(f"<p{how}>{h}</p>")
    out += ["</li></ul>"] * open_
    return "".join(out)


COMMENT = re.compile(r"""("(?:[^"\\\n]|\\.)*"|'(?:[^'\\\n]|\\.)*')|(#.*)$""", re.M)


def code_html(q):
    """The lines of a block, with their blanks; what the slide rings is marked."""
    left = min(round((x - q.x0) / step) + len(t) - len(t.lstrip()) for x, _y, _e, step, t in q.rows)
    rows, last = [], None
    for x, y, em, step, t in q.rows:
        lead = round((x - q.x0) / step) - left
        text = " " * max(0, lead) + t if lead >= 0 else t[-lead:] if not t[:-lead].strip() else t
        if last is not None and y - last > 2.55 * em: rows.append("")
        last = y
        text = text + " " * 60 if q.holes else text
        for a, y0, b, y1 in q.holes:  # covered letters are blanks to fill in
            if y0 - 0.1 * em < y - 0.35 * em < y1 + 0.1 * em:
                a, b = max(0, round((a - x) / step)) + max(0, lead), max(0, round((b - x) / step)) + max(0, lead)
                b = min(b, len(text.rstrip()) + 12)
                if b - a >= 1: text = text[:a] + "\u2581" * (b - a) + text[b:]
        text = text.rstrip()
        spans = sorted((max(0, round((a - x) / step)), round((b - x) / step)) for a, y0, b, y1 in q.marks if y0 - 0.2 * em < y - 0.35 * em < y1 + 0.2 * em and b > x and a < x + step * width(t))
        h, at = "", 0
        for a, b in spans:
            a, b = max(at, a + max(0, lead)), min(len(text), b + max(0, lead))
            while a < b and text[a] == " ": a += 1
            while b > a and text[b - 1] == " ": b -= 1
            if a < b:
                h += esc(text[at:a]) + "<mark>" + esc(text[a:b]) + "</mark>"; at = b
        h += esc(text[at:])
        rows.append(h)
    body = re.sub("\u2581+", lambda m: f'<mark>{"_" * len(m[0])}</mark>', "\n".join(rows))
    if q.what == "code" and "<mark>" not in body:
        body = COMMENT.sub(lambda m: m[0] if m[1] else f"<i>{m[2]}</i>", body)
    return re.sub(SAID + r"(.*)", r"<i>\1</i>", body)


# ---------------------------------------------------------------------- the page
def cells(codes, obstacles=()):
    """Code and the output under it are one piece."""
    out = []

    def fits(q, u, touching):
        """Does a block belong under a piece? touching: the output stands lower than usual, but its window begins where that of the code ends."""
        last = u.blocks[-1]
        if "title" in (last.what, q.what):
            return False
        under = q.y0 - last.y1
        meets = min(q.x1, u.x1) - max(q.x0, u.x0) > 0.3 * min(q.w, u.w)
        step = last.rows[0][3]
        if touching:
            near = q.what == "out" and last.what == "code" and q.pic is not last.pic and abs(q.pic.x0 - last.pic.x0) < 8 and abs(q.pic.y0 - last.pic.y1) < 8
        else:
            near = q.pic is last.pic and under > -4 and (meets or u.x0 - 11 * step <= q.x0 <= u.x1) or q.what == "out" and -4 < under < 34 and (meets or u.x0 - 9 * step <= q.x0 <= u.x0 + step)
        return near and not (under_way(q, u, obstacles)
                             or q.pic is last.pic and any(common(union([u.b, q.b]), b) > 0.2 * size(b) > 0.5 * max(common(u.b, b), common(q.b, b)) for b in getattr(q.pic, "figs", ()))
                             or q.pic is not last.pic and any(o is not u and o.y1 <= q.y0 + 2 and o.y1 > last.y1 and min(q.x1, o.x1) > max(q.x0, o.x0) for o in out))
    for q in sorted(codes, key=lambda q: (q.y0, q.x0)):
        u = next((u for touching in (False, True) for u in out if fits(q, u, touching)), None)
        if u:
            u.blocks.append(q)
            u.x0, u.y0, u.x1, u.y1 = union([u.b, q.b])
        else:
            out.append(Box(*q.b, kind="cell", blocks=[q], z=q.z, over=[], under=[]))
    return out


def cell_html(u):
    parts = [block_html(q) for q in u.blocks]
    over, under = ("".join(text_html(t) for t in sorted(v, key=lambda q: q.y0)) for v in (u.over, u.under))
    return over + (parts[0] if len(parts) == 1 else f'<div class="cell">{"".join(parts)}</div>') + under


def block_html(q):
    """Code, its output, and what else a picture of a page can hold: a heading, a line of text, a list, a table (its first row
    is the head, unless it is empty)."""
    if q.what == "title":  # a page that is one picture: its heading, and a line below it
        head, *more = [esc(t.strip()) for *_, t in q.rows]
        return f"<h3><span>{head}</span></h3>" + "".join(f'<p class="sub">{v}</p>' for v in more)
    if q.what == "text":
        return "<p>" + "<br>".join(re.sub(r"`([^`]+)`", r"<code>\1</code>", esc(t.strip())) for *_, t in q.rows) + "</p>"
    if q.what == "list":
        return "<ul>" + "".join(f"<li>{esc(t.strip())}</li>" for *_, t in q.rows) + "</ul>"
    if q.what == "table":
        def cell(v, tag):  # `code` in a cell, and * before what the slide sets apart
            v = v.strip()
            mark = v[:1] == "*" and v[1:]
            v = v[1:] if mark else v
            how = " ".join(["y"] * bool(mark) + ["n"] * bool(re.fullmatch(r"(?:\d · )?[-\d.,:%]+|NaN", v)))
            how = f' class="{how}"' if how else ""
            return f"<{tag}{how}>" + (f"<code>{esc(v[1:-1])}</code>" if re.fullmatch(r"`[^`]+`", v) else esc(v)) + f"</{tag}>"
        rows = [t.split("|") for *_, t in q.rows]
        head = '<thead class="s"><tr>' + "".join(cell(v, "th") for v in rows[0]) + "</tr></thead>" if any(v.strip() for v in rows[0]) else ""
        return (f'<div class="tb{" d" if len(rows[0]) > 4 else ""}"><table>{head}<tbody>'
                + "".join("<tr>" + "".join(cell(v, "td") for v in r) + "</tr>" for r in rows[1:]) + "</tbody></table></div>")
    return f'<pre class="out">{code_html(q)}</pre>' if q.what == "out" else f"<pre>{code_html(q)}</pre>"


def split(units, axis, need):
    lo = (lambda b: b.x0) if axis == 0 else (lambda b: b.y0)
    hi = (lambda b: b.x1) if axis == 0 else (lambda b: b.y1)
    parts, end = [], None
    for u in sorted(units, key=lo):
        if end is None or lo(u) - end >= need: parts.append([u]); end = hi(u)
        else: parts[-1].append(u); end = max(end, hi(u))
    return parts


def arrange(units, render):
    """Rows and columns as the slide has them: text at the left of its code stays beside it."""
    if not units: return ""
    if len(units) == 1: return render(units[0])
    cols, rows = split(units, 0, 3), split(units, 1, 3)
    talk = [any(u.kind in ("text", "card") for u in p) for p in cols]
    show = [any(u.kind in ("cell", "fig", "grid") for u in p) for p in cols]
    alike = len(cols) > 1 and (all(talk) and all(show) or not any(talk))
    if len(cols) > 1 and (alike or len(rows) < 2):
        ws = [max(u.x1 for u in p) - min(u.x0 for u in p) for p in cols]
        total = sum(ws)
        fr = " ".join(f"{max(w, 0.12 * total) / total * 100:.0f}fr" for w in ws)
        return f'<div class="cols" style="--c:{fr}">' + "".join(f"<div>{arrange(p, render)}</div>" for p in cols) + "</div>"
    if len(rows) > 1:
        return "".join(arrange(p, render) for p in rows)
    return "".join(render(u) for u in in_order(units))


def in_order(units):
    """The blocks of a page that lie into each other, one after the other."""
    def order(a, b):
        """Side by side: the left one first, but a small picture in the corner above a text before it. Otherwise from the top down."""
        lap = min(a.y1, b.y1) - max(a.y0, b.y0)
        if lap > 0.5 * min(a.h, b.h) and min(a.x1, b.x1) - max(a.x0, b.x0) < 0.15 * min(a.w, b.w):
            l, r = (a, b) if a.x0 < b.x0 else (b, a)
            corner = l.kind == "text" and r.kind in ("fig", "photo") and r.y0 < l.y0 - 16 and r.y1 < l.y1
            return -1 if (l is a) != corner else 1
        u, v = (round(a.y0 / 8), a.x0), (round(b.y0 / 8), b.x0)
        return (u > v) - (u < v)
    held = {}  # a remark that stands in the box of some code follows that code
    for u in units:
        if u.kind == "text":
            around = [v for v in units if v.kind == "cell" and center(u.b, v.b)]
            if around: held[id(u)] = min(around, key=lambda v: size(v.b))
    out = []
    for v in sorted((u for u in units if id(u) not in held), key=functools.cmp_to_key(order)):
        out += [v] + sorted((u for u in units if held.get(id(u)) is v), key=lambda u: (u.y0, u.x0))
    return out


def tie_remarks(units):
    """A remark (# ...) right above some code, or else right below it, goes where the code goes."""
    cells_ = [u for u in units if u.kind == "cell"]
    out = []
    for u in units:
        if u.kind == "text" and all(re.match(r"\s*#\s*[^#\s]", ln.text) and not ln.bullet for ln in u.lines):
            above = [(v.y0 - u.y1, 0, v) for v in cells_ if -4 < v.y0 - u.y1 < 24 and v.x0 - 14 < u.x0 < v.x1 and u.x1 < v.x1 + 0.5 * u.w]
            below = [(u.y0 - v.y1, 1, v) for v in cells_ if -4 < u.y0 - v.y1 < 18 and v.x0 - 14 < u.x0 < v.x1]
            near = min(above or below, key=lambda q: q[0], default=None)
            if near:
                v = near[2]
                (v.under if near[1] else v.over).append(u)
                continue
        out.append(u)
    for v in cells_:
        if v.over or v.under: v.x0, v.y0, v.x1, v.y1 = union([v.b] + [u.b for u in v.over + v.under])
    return out


def hollow_ring(q):
    """A frame or a ring that is drawn as two outlines."""
    return bool(hollow(q)) if sum(t[0] == "M" for t in q.d) == 2 else False


def compose(path, n, page):
    """(record of the page, lines without a place). page: what snippets.py wrote of it."""
    s = Sheet(path, n, page.get("pictures", []))
    s.words = page.get("words", {})
    gone = []
    for a, b, c_, d in page.get("drop", []):  # drawings that stay out: percent of the page
        area = (a * 9.6, b / 100 * s.high, c_ * 9.6, d / 100 * s.high)
        s.paths = [q for q in s.paths if not inside((q.x0, q.y0, q.x1, q.y1), area)]
        gone += [q.text for q in s.lines if inside(q.b, area)]
        s.lines = [q for q in s.lines if not inside(q.b, area)]
    for a, b, c_, d in page.get("bare", []):  # arrows and frames without the window they pointed at; the notes stay
        area = (a * 9.6, b / 100 * s.high, c_ * 9.6, d / 100 * s.high)
        s.paths = [q for q in s.paths if not (inside((q.x0, q.y0, q.x1, q.y1), area) and (not q.fill or q.x1 - q.x0 < 14 and q.y1 - q.y0 < 14 or hollow_ring(q)))]
    cards_and_grids(s)
    for ln in s.lines: ln.role_used = False
    numbered(s)
    sort_paths(s)
    ground = max((q for q in s.paths if q.role == "ground" and q.fill), key=lambda q: q.z, default=None)
    if ground and light(ground.fill) < 90:  # light lines on a dark page
        for q in s.paths:
            if q.stroke and light(q.stroke) > 200 and not q.fill: q.stroke = (28, 38, 41)
    set_code(s)
    remarks(s)
    lines = s.lines
    out = {"n": n, "kind": "slide", "photo": False}
    figs_done = []
    # the title
    top = [ln for ln in lines if ln.y0 < 0.2 * s.high and ln.em >= 22 and ln.y1 < 0.24 * s.high]
    biggest = max((ln.em for ln in lines), default=0)
    title = None
    if top:
        big = max(ln.em for ln in top)
        title = sorted((ln for ln in top if ln.em > 0.94 * big and abs(ln.base - next(t for t in top if t.em == big).base) < 0.4 * big), key=lambda q: q.x0)
        for k, (a, b) in enumerate(zip(title, title[1:]), 1):
            if b.x0 - a.x1 > 2.5 * big and b.x0 > 0.33 * 960:  # a heading of its own over the right part
                title = title[:k]
                break
    large = [p for p in s.pics if p.w > 0.9 * 960 and p.h > 0.86 * s.high]
    few = len(lines) <= 5 and biggest >= 34 and not s.codes and not [p for p in s.pics if p not in large and p.w * p.h > 30000]
    if few or n <= 3 and large:
        out["kind"] = "section"
        body = []
        for ln in lines:
            cls = "t1" if ln.em >= 34 else "t2" if ln.em >= 22 else "k" if ln.em >= 15 else ""
            body.append((ln.y0, ln.x0, f'<p class="{cls}">{line_html(ln, "v")}</p>' if cls else f"<p>{line_html(ln)}</p>"))
        out.update(html="".join(h for *_, h in sorted(body)), figs=0, boxes=[])
        return out, []
    head = ""
    if title:
        for ln in title: ln.role_used = True
        head = "<h3><span>" + " ".join(line_html(ln, "v") if tone(title[0].runs[0].rgb) == "v" else line_html(ln) for ln in sorted(title, key=lambda q: q.x0)) + "</span></h3>"
        head = re.sub(r"</?b>", "", head)
        out["title"] = html.unescape(re.sub(r"<[^>]+>", "", head))
        rule = next((q for q in s.paths if q.role == "rule"), None)
        under = [ln for ln in lines if not ln.role_used and not ln.bullet and ln.y0 >= title[0].y1 - 6 and ln.y0 < title[0].y1 + 16 and abs(ln.x0 - title[0].x0) < 24 and tone(ln.runs[0].rgb) == "g"]
        if rule and under:
            sub = under[0]
            sub.role_used = True
            head += f'<p class="sub">{line_html(sub, "g")}</p>'
    # marks on code and words: rings and small frames
    frames = []
    for q in s.paths:
        ring = (q.hollow or q.stroke and not q.fill) and q.w > 5 and q.h > 5
        if not ring or q.role not in ("", "frame"): continue
        box = (q.x0, q.y0, q.x1, q.y1)
        for u in s.codes:
            em = u.rows[0][2]
            if common(box, u.b) > 0.35 * size(box) and size(box) < 0.7 * size(u.b) and (q.role == "frame" or q.hollow or len([t for t in q.d if t[0] == "C"]) >= 4 and q.d[-1][0] == "Z"):
                u.marks.append(box); q.role = "ring"
                break
        if q.role == "frame": frames.append(q)
    frames += [q for q in s.paths if q.role in ("sheet", "card")]
    notes = []
    for q in s.paths:
        if q.role != "note": continue
        words = [ln for ln in lines if not ln.role_used and center(ln.b, (q.x0, q.y0, q.x1, q.y1), 1)]
        whole = [ln for ln in words if inside(ln.b, (q.x0, q.y0, q.x1, q.y1), 6)]
        if not words: q.role = ""; continue
        if len(whole) < len(words):  # a color behind some words of a line
            for ln in words:
                for r in ln.runs:
                    if min(r.x1, q.x1) - max(r.x0, q.x0) > 0.5 * r.w: r.deco += "h"
            q.role = "marker"; continue
        said_ = " ".join(ln.text.strip() for ln in whole)
        if q.x0 > 0.6 * 960 and q.y1 < 0.2 * s.high and len(said_) < 9 and re.sub(r"\s", "", said_) in re.sub(r"\s", "", " ".join(ln.text for ln in lines if ln not in whole and ln.y1 < 0.24 * s.high)):
            for ln in whole: ln.role_used = True  # a label in the corner that says what the head says
            gone.append(said_); q.role = "label"
            continue
        notes.append(Card(q.x0, q.y0, q.x1, q.y1, path=q, z=q.z, words=whole, cls=Page.highlight(q.fill) or "t"))
    for ln in lines:
        if ln.role_used: continue
    in_notes = {id(ln) for t in notes for ln in t.words}
    whole = cells(s.codes, [ln.b for ln in lines if not ln.role_used])
    figs = find_figures(s, notes, frames, whole)
    frames = [q for q in frames if q.role in ("frame", "sheet", "card")]
    # photos and pictures that are only decoration
    said = []
    for p in s.pics:
        if (p.what == "photo" or p.what == "skip" and p.say) and not (p in large and lines and not p.say):
            said.append(p)
    taken = {id(q) for g in figs for q in g.parts}
    for g in figs:
        for q in list(g.parts):
            if q.kind == "card":
                g.parts.remove(q); g.parts.append(q.path); g.parts += [ln for ln in q.words if ln not in g.parts]
                taken |= {id(ln) for ln in q.words}
            elif q.kind == "cell":
                g.parts.remove(q); g.parts += q.blocks
        g.parts = list({id(q): q for q in g.parts}.values())
    units = []
    for g in figs:
        g.svg = figure_svg(s, g)
        if g.n > PHOTO * max(1, sum(q.kind == "pic" for q in g.parts)):
            g.photo = True
        units.append(g); figs_done.append(g)
        for q in g.parts:
            if q.kind == "line": q.role_used = True
    units += [u for u in whole if id(u) not in taken]
    for t in notes:
        if id(t) in taken or any(id(ln) in taken for ln in t.words): continue
        for ln in t.words: ln.role_used = True
        units.append(t)
    for p in said:
        units.append(Box(*p.b, kind="photo", pic=p))
    units += s.grids
    free = [ln for ln in lines if not ln.role_used]
    solid = [u.b for u in units]
    # frames around several things
    cards = []
    for q in sorted(frames, key=lambda q: size((q.x0, q.y0, q.x1, q.y1))):
        box = (q.x0, q.y0, q.x1, q.y1)
        held = [u for u in units if center(u.b, box) and size(u.b) < 1.05 * size(box)]
        words = [ln for ln in free if center(ln.b, box) and not ln.role_used]
        if not held and not words: continue
        for ln in words: ln.role_used = True
        inner = held + group_lines(words, [u.b for u in held])
        if q.role == "sheet":
            back = Page.highlight(q.fill)
            if back in ("k", "") or len(inner) < 2:  # only a dark or gray ground: nothing to say
                for ln in words: ln.role_used = len(words) == 0
                continue
            units = [u for u in units if u not in held] + [Card(*box, path=None, words=[], inner=inner, cls=back)]
            continue
        k = tone(q.stroke or q.fill) if q.role != "card" else ""
        t = Card(*box, path=None, words=[], inner=inner, cls="w" + (" fr" if k == "r" else " fv" if k == "v" else ""))
        units = [u for u in units if u not in held] + [t]
        cards.append(t)
    free = [ln for ln in lines if not ln.role_used]
    for ln in free:
        if ln.text.strip() == str(n) and ln.em <= 12.5 and ln.y0 > 0.92 * s.high: ln.role_used = True  # the number of the page
    free = [ln for ln in free if not ln.role_used]
    src = [ln for ln in free if ln.em <= 12.5 and re.match(r"(?:출처|참고|https?://)", ln.text.strip()) and (ln.y1 > 0.9 * s.high or ln.y1 < 0.06 * s.high) or ln.em <= 11.5 and ln.y0 > 0.93 * s.high]
    for ln in src: ln.role_used = True
    free = [ln for ln in free if ln not in src]
    units += group_lines(free, [u.b for u in units])
    for ln in free: ln.role_used = True

    def render(u):
        if u.kind == "text": return text_html(u)
        if u.kind == "cell": return cell_html(u)
        if u.kind == "grid": return u.html
        if u.kind == "fig": return f"<figure>{u.svg}</figure>"
        if u.kind == "photo": return f'<p class="note">[{esc(u.pic.say)}]</p>' if u.pic.say else '<p class="note">[사진]</p>'
        if u.kind == "card":
            if getattr(u, "inner", None) is not None:
                return f'<div class="card {u.cls}">{arrange(u.inner, render)}</div>'
            mid = all(abs((ln.x0 + ln.x1) / 2 - u.cx) < 0.06 * u.w + 4 for ln in u.words)
            return f'<div class="card {u.cls}">{text_html(Group(*u.b, lines=sorted(u.words, key=lambda q: (q.base, q.x0))), center=mid)}</div>'
        raise ValueError(u.kind)
    body = head + arrange(tie_remarks(units), render)
    body += "".join(f'<p class="note"><b>확인</b> {esc(v)}</p>' for v in page.get("notes", []))
    if s.under: body += f'<p class="note">[다른 것에 가려진 글. {esc(" ".join(s.under))}]</p>'
    if src: body += "".join(f'<p class="src">{line_html(ln, "g")}</p>' for ln in src)
    alt = html.escape("그림: " + (out.get("title") or f"{n}쪽"), quote=True)
    out["html"] = body.replace("@@ALT@@", alt)
    shown = sorted(figs_done, key=lambda g: out["html"].find(g.svg.split('">', 1)[1][:300]))
    out["figs"], out["boxes"] = len(shown), [[round(v, 1) for v in g.box] for g in shown]
    if gone: out["gone"] = gone
    left = [ln.text for ln in lines if not ln.role_used]
    return out, left
