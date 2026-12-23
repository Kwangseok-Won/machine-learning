"""What a page of a drawn PDF consists of, in the order it is painted: paths with their colors and exact outlines, pictures
with their boxes, and the letters of the text layer. Everything is in points of the page, y running down."""
from __future__ import annotations

import ctypes
import unicodedata
from dataclasses import dataclass, field

import numpy as np
import pypdfium2 as pdfium
import pypdfium2.raw as c


@dataclass
class Path:
    z: int
    d: list  # [(letter M, L, C or Z, x, y, ...)]
    x0: float
    y0: float
    x1: float
    y1: float
    fill: tuple | None
    stroke: tuple | None
    width: float = 0.0
    dash: tuple = ()
    alpha: float = 1.0
    role: str = ""
    kind: str = "path"

    @property
    def w(self): return self.x1 - self.x0
    @property
    def h(self): return self.y1 - self.y0


@dataclass
class Picture:
    z: int
    raw: object
    x0: float
    y0: float
    x1: float
    y1: float
    full: tuple = ()  # its box before it was cut
    m: tuple = ()  # what places it on the page
    kind: str = "image"
    role: str = ""


@dataclass
class Letter:
    ch: str
    x: float
    y: float  # the baseline
    end: float
    em: float
    rgb: tuple
    bold: bool
    box: tuple = field(default=(0, 0, 0, 0))


def mul(a, b):
    """The matrix that applies a first and then b."""
    return (a[0] * b[0] + a[1] * b[2], a[0] * b[1] + a[1] * b[3], a[2] * b[0] + a[3] * b[2], a[2] * b[1] + a[3] * b[3],
            a[4] * b[0] + a[5] * b[2] + b[4], a[4] * b[1] + a[5] * b[3] + b[5])


def matrix(obj):
    m = c.FS_MATRIX()
    c.FPDFPageObj_GetMatrix(obj, m)
    return m.a, m.b, m.c, m.d, m.e, m.f


def color(obj, get):
    v = [ctypes.c_uint() for _ in range(4)]
    return tuple(x.value for x in v) if get(obj, *v) else None


def segments(segs, m, H):
    """The segments of a path as absolute M, L, C and Z in page points."""
    out, turn = [], []
    x, y = ctypes.c_float(), ctypes.c_float()
    for seg in segs:
        c.FPDFPathSegment_GetPoint(seg, x, y)
        p = (m[0] * x.value + m[2] * y.value + m[4], H - (m[1] * x.value + m[3] * y.value + m[5]))
        kind = c.FPDFPathSegment_GetType(seg)
        if kind == c.FPDF_SEGMENT_MOVETO:
            out.append(("M", *p))
        elif kind == c.FPDF_SEGMENT_LINETO:
            out.append(("L", *p))
        elif kind == c.FPDF_SEGMENT_BEZIERTO:
            turn += p
            if len(turn) == 6:
                out.append(("C", *turn)); turn = []
        if c.FPDFPathSegment_GetClose(seg):
            out.append(("Z",))
    while out and out[-1][0] == "M":  # a move that draws nothing
        out.pop()
    return out


def extent(d):
    """The box of an outline (of its curves, not of their control points)."""
    xs, ys, at = [], [], None
    for s in d:
        if s[0] in "ML":
            xs.append(s[1]); ys.append(s[2]); at = s[1:3]
        elif s[0] == "C":
            for t in (0.25, 0.5, 0.75, 1.0):
                u = 1 - t
                k = (u ** 3, 3 * u * u * t, 3 * u * t * t, t ** 3)
                xs.append(k[0] * at[0] + k[1] * s[1] + k[2] * s[3] + k[3] * s[5])
                ys.append(k[0] * at[1] + k[1] * s[2] + k[2] * s[4] + k[3] * s[6])
            at = s[5:7]
    return (min(xs), min(ys), max(xs), max(ys)) if xs else None


def cuts(obj, m, H):
    """The outlines an object is cut out with."""
    cp = c.FPDFPageObj_GetClipPath(obj)
    n = c.FPDFClipPath_CountPaths(cp) if cp else -1
    out = []
    for k in range(max(0, n)):
        d = segments([c.FPDFClipPath_GetPathSegment(cp, k, j) for j in range(c.FPDFClipPath_CountPathSegments(cp, k))], m, H)
        if d and extent(d):
            out.append(d)
    return out


def meet(boxes):
    """The part that all of some boxes have in common, or None without boxes."""
    boxes = list(boxes)
    return (max(b[0] for b in boxes), max(b[1] for b in boxes), min(b[2] for b in boxes), min(b[3] for b in boxes)) if boxes else None


def plain(d):
    """Is an outline a box with straight sides?"""
    if sum(t[0] == "M" for t in d) != 1 or any(t[0] == "C" for t in d):
        return False
    b = extent(d)
    return all(min(abs(t[1] - b[0]), abs(t[1] - b[2])) < 0.6 and min(abs(t[2] - b[1]), abs(t[2] - b[3])) < 0.6 for t in d if t[0] != "Z")


def turned(d):
    """Is an outline one piece with four straight sides?"""
    pts = {(round(t[1], 1), round(t[2], 1)) for t in d if t[0] in "ML"}
    return sum(t[0] == "M" for t in d) == 1 and not any(t[0] == "C" for t in d) and len(pts) == 4


def holds(d, inner, near=2.0):
    """Do all points of an outline lie in a piece with straight sides that has no dent?"""
    pts = [t[1:3] for t in d if t[0] in "ML"]
    pts = [p for p, q in zip(pts, pts[1:] + pts[:1]) if max(abs(p[0] - q[0]), abs(p[1] - q[1])) > 0.05]
    turn = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1]))
    for a, b in zip(pts, pts[1:] + pts[:1]):
        far = ((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) ** 0.5
        for t in inner:
            if t[0] != "Z" and ((b[0] - a[0]) * (t[-1] - a[1]) - (b[1] - a[1]) * (t[-2] - a[0])) / far * (1 if turn > 0 else -1) < -near:
                return False
    return True


def objects(page):
    """[Path or Picture] in the order they are painted; text objects count in z only."""
    left, _, _, H = page.get_bbox()  # the corner of the page is not always 0
    out, z = [], [0]

    def walk(items, m, held):
        for o in items:
            z[0] += 1
            kind = c.FPDFPageObj_GetType(o)
            here = mul(matrix(o), m)
            if kind == c.FPDF_PAGEOBJ_TEXT:
                continue
            by = held + cuts(o, m, H)
            clip = meet(extent(d) for d in by)
            if kind == c.FPDF_PAGEOBJ_FORM:
                walk([c.FPDFFormObj_GetObject(o, k) for k in range(c.FPDFFormObj_CountObjects(o))], here, by)
            elif kind == c.FPDF_PAGEOBJ_PATH:
                mode, stroked = ctypes.c_int(), ctypes.c_int()
                c.FPDFPath_GetDrawMode(o, mode, stroked)
                d = segments([c.FPDFPath_GetPathSegment(o, k) for k in range(c.FPDFPath_CountSegments(o))], here, H)
                box = extent(d)
                if not box:
                    continue
                fill = color(o, c.FPDFPageObj_GetFillColor) if mode.value else None
                stroke = color(o, c.FPDFPageObj_GetStrokeColor) if stroked.value else None
                width = ctypes.c_float()
                c.FPDFPageObj_GetStrokeWidth(o, width)
                n = c.FPDFPageObj_GetDashCount(o)
                dash = ()
                scale = abs(here[0] * here[3] - here[1] * here[2]) ** 0.5
                if n > 0:
                    v = (ctypes.c_float * n)()
                    c.FPDFPageObj_GetDashArray(o, v, n)
                    dash = tuple(round(t * scale, 2) for t in v)
                fill, stroke = (t if t and t[3] > 7 else None for t in (fill, stroke))
                if not fill and not stroke:
                    continue
                shape = [q for q in by if not plain(q)]
                if fill and shape and (plain(d) or turned(d)):  # a sheet of color cut out with a shape: the shape is what shows
                    inner = min(shape, key=lambda q: (extent(q)[2] - extent(q)[0]) * (extent(q)[3] - extent(q)[1]))
                    e = extent(inner)
                    if e[0] >= box[0] - 2 and e[1] >= box[1] - 2 and e[2] <= box[2] + 2 and e[3] <= box[3] + 2 and (plain(d) or holds(d, inner)):
                        d, box, stroke = inner, e, None
                if clip and (clip[2] <= box[0] or clip[0] >= box[2] or clip[3] <= box[1] or clip[1] >= box[3]) and max(box[2] - box[0], box[3] - box[1]) > 1:
                    continue
                q = Path(z[0], d, *box, fill[:3] if fill else None, stroke[:3] if stroke else None, width.value * scale, dash,
                         min(t[3] for t in (fill, stroke) if t) / 255)
                q.clip = clip
                out.append(q)
            elif kind == c.FPDF_PAGEOBJ_IMAGE:
                pts = [(here[0] * u + here[2] * v + here[4], H - (here[1] * u + here[3] * v + here[5])) for u, v in ((0, 0), (1, 0), (0, 1), (1, 1))]
                box = [min(p[0] for p in pts), min(p[1] for p in pts), max(p[0] for p in pts), max(p[1] for p in pts)]
                full = tuple(box)
                if clip:
                    box = [max(box[0], clip[0]), max(box[1], clip[1]), min(box[2], clip[2]), min(box[3], clip[3])]
                if box[2] - box[0] > 0.5 and box[3] - box[1] > 0.5:
                    out.append(Picture(z[0], o, *box, full=full, m=here))
    walk([c.FPDFPage_GetObject(page.raw, k) for k in range(c.FPDFPage_CountObjects(page.raw))], (1, 0, 0, 1, -left, 0), [])
    return out


def letters(page):
    """[Letter or None] of the text layer; None stands for a turn of the line, a letter ' ' for a blank."""
    tp, (left, _, _, H) = page.get_textpage(), page.get_bbox()
    out = []
    l, r, b, t, x, y = (ctypes.c_double() for _ in range(6))
    m = c.FS_MATRIX()
    name, flags = ctypes.create_string_buffer(96), ctypes.c_int()
    high = 0
    for k in range(c.FPDFText_CountChars(tp.raw)):
        u = c.FPDFText_GetUnicode(tp.raw, k)
        if u == 0xFFFE: u = 0x2D  # how PDFium says a hyphen at the end of a line
        if 0xD800 <= u < 0xDC00:  # the first half of a letter beyond 65,535
            high = u
            continue
        if 0xDC00 <= u < 0xE000:
            u, high = (0x10000 + ((high - 0xD800) << 10) + u - 0xDC00 if high else 0), 0
        ch = "" if not u or u >= 0x1F000 else unicodedata.normalize("NFKC", chr(u)) if u > 0xFFFF else chr(u)  # an emoji goes, a letter of a formula is that letter
        if c.FPDFText_IsGenerated(tp.raw, k) or not ch or ch in "\r\n\u200b\ufeff":
            if ch in ("\r", "\n") and out and out[-1] is not None:
                out.append(None)
            elif ch == " " and out and out[-1] is not None:
                out.append(Letter(" ", *(getattr(out[-1], a) for a in ("end", "y", "end", "em", "rgb", "bold"))))
                out[-1].made = True  # the reader of the PDF put it in, because of a gap
            continue
        c.FPDFText_GetCharBox(tp.raw, k, l, r, b, t)
        c.FPDFText_GetCharOrigin(tp.raw, k, x, y)
        em = c.FPDFText_GetFontSize(tp.raw, k)
        if c.FPDFText_GetMatrix(tp.raw, k, m):
            em *= (m.c * m.c + m.d * m.d) ** 0.5 or 1
        rgb = [ctypes.c_uint() for _ in range(4)]
        c.FPDFText_GetFillColor(tp.raw, k, *rgb)
        c.FPDFText_GetFontInfo(tp.raw, k, name, 96, flags)
        bold = c.FPDFText_GetFontWeight(tp.raw, k) >= 600 or b"Bold" in name.value or b"bold" in name.value
        q = Letter("\u00a0" if ch == "\u00a0" else ch, x.value - left, H - y.value, max(r.value, x.value + 0.2 * em) - left, em, tuple(v.value for v in rgb[:3]), bold,
                   (l.value - left, H - t.value, r.value - left, H - b.value))
        q.mono = any(w in name.value.lower() for w in (b"mono", b"consol", b"courier", b"code"))
        q.nameless = not name.value
        last = out[-1] if out else None
        if last is not None and abs(last.x - q.x) < 0.01 * em and abs(last.y - q.y) < 0.01 * em and last.ch in "fF" and q.ch in "fFilt":  # ff and fi are one sign of the font: its letters share a place
            q.x = q.end = last.end
        out.append(q)
    return out


def alone(path, n, z, box, scale):
    """The pixels of a box of page n with nothing painted but the object that was the z-th: a picture with its clear parts
    white, and without what lies over it. box: points of the page; scale: pixels to a point."""
    page = pdfium.PdfDocument(path)[n - 1]
    items = [c.FPDFPage_GetObject(page.raw, k) for k in range(c.FPDFPage_CountObjects(page.raw))]
    at = 0

    def count(o):
        nonlocal at
        at += 1
        first = at
        if c.FPDFPageObj_GetType(o) == c.FPDF_PAGEOBJ_FORM:
            for k in range(c.FPDFFormObj_CountObjects(o)):
                count(c.FPDFFormObj_GetObject(o, k))
        return first, at
    spans = [count(o) for o in items]
    for o, (a, b) in zip(items, spans):
        if not a <= z <= b:
            c.FPDFPage_RemoveObject(page.raw, o)
    page.gen_content()
    img = np.asarray(page.render(scale=scale).to_pil().convert("RGB"))
    x0, y0, x1, y1 = (int(round(v * scale)) for v in box)
    return img[max(0, y0):max(y0 + 1, y1), max(0, x0):max(x0 + 1, x1)].copy()


def bare(img, page, box):
    """Does a picture as it is stored look like the page where it stands? Not when parts of it are clear, or something lies over it."""
    import cv2
    s = min(1.0, 500 / max(box[2] - box[0], box[3] - box[1]))
    shown = np.asarray(page.render(scale=s).to_pil().convert("RGB"))
    x0, y0, x1, y1 = (int(round(v * s)) for v in box)
    shown = shown[y0:y1, x0:x1]
    if min(shown.shape[:2]) < 3:
        return True
    small = cv2.resize(img, (shown.shape[1], shown.shape[0]), interpolation=cv2.INTER_AREA)
    d = np.abs(cv2.GaussianBlur(small, (0, 0), 4).astype(np.int16) - cv2.GaussianBlur(shown, (0, 0), 4)).max(axis=2)
    return float((d > 26).mean()) < 0.02
