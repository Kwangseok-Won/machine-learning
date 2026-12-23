"""Read a slide page: its picture at the picture's own resolution, and its text runs with place, size, color and weight."""
from __future__ import annotations

import ctypes
import re
import unicodedata
from dataclasses import dataclass, field

import numpy as np
import pypdfium2 as pdfium
import pypdfium2.raw as c

PAGE_W = 960.0  # every deck is 960 x 540 points


@dataclass
class Run:
    text: str
    x0: float
    y0: float
    x1: float
    y1: float
    fs: float
    color: tuple = (0, 0, 0)
    bg: tuple = (255, 255, 255)
    bold: bool = False
    stem: float = 0.0
    mono: bool = False
    tags: dict = field(default_factory=dict)

    @property
    def cx(self): return (self.x0 + self.x1) / 2

    @property
    def cy(self): return (self.y0 + self.y1) / 2


def adv(ch: str) -> float:
    """The width PDFium gives a letter of the glyphless fonts, in ems."""
    return 1.0 if unicodedata.east_asian_width(ch) in "WF" else 0.5


STORED: dict = {}  # {page: runs} of ../read/<deck>.json (scan.py, mend.py), for a deck without a usable text layer


def stored(r) -> Run:
    """A run that was read from the picture, with the box PDFium would give it: it ends .45 em behind the start of its last letter."""
    s = r["t"].strip()
    before = sum(adv(c) for c in s[:-1])
    x1 = r["x"] + r["w"] * (before + 0.45) / (before + adv(s[-1]))
    run = Run(r["t"].rstrip() + (" " if r["t"].endswith(" ") else ""), r["x"], r["y"] - 0.94 * r["fs"], x1, r["y"], float(r["fs"]))
    run.tags["read"] = True
    run.tags["code"] = r["face"] == "mono" or str(r.get("from", "")).startswith("book:")
    if "bold" in r and r["fit"] >= 0.8:  # the face that fits tells the weight better than the width of the strokes
        run.tags["bold"] = bool(r["bold"])
    if r["face"] == "mono" or r["fit"] >= 0.9:
        run.tags["mono"] = r["face"] == "mono"
    return run


def native_scale(page) -> float:
    """Pixels per point of the page picture (4 for 3840 px, 2.778 for 2667 px)."""
    widths = [obj.get_size()[0] for obj in page.get_objects(filter=[c.FPDF_PAGEOBJ_IMAGE], max_depth=4) if hasattr(obj, "get_size")] if False else []
    best = 0
    for obj in page.get_objects(filter=[c.FPDF_PAGEOBJ_IMAGE], max_depth=4):
        w, h = ctypes.c_uint(), ctypes.c_uint()
        if c.FPDFImageObj_GetImagePixelSize(obj.raw, w, h):
            best = max(best, w.value)
    return best / page.get_size()[0] if best > 200 else 4.0


def text_of(obj, textpage) -> str:
    n = c.FPDFTextObj_GetText(obj.raw, textpage.raw, None, 0)
    buf = ctypes.create_string_buffer(n * 2)
    c.FPDFTextObj_GetText(obj.raw, textpage.raw, ctypes.cast(buf, ctypes.POINTER(ctypes.c_ushort)), n)
    return buf.raw.decode("utf-16le", "ignore").rstrip("\0")


def read(pdf, number: int, scale: float | None = None):
    """(picture as uint8 HxWx3, runs, pixels per point) of page `number` (from 1)."""
    page = pdf[number - 1]
    s = scale or native_scale(page)
    img = np.asarray(page.render(scale=s).to_pil().convert("RGB")).copy()
    if number in STORED:
        return img, [stored(r) for r in STORED[number]], s
    tp = page.get_textpage()
    W, H = page.get_size()
    runs = []
    for obj in page.get_objects(filter=[c.FPDF_PAGEOBJ_TEXT], max_depth=4):
        text = text_of(obj, tp)
        if not text.strip():
            continue
        l, b, r, t = obj.get_bounds()
        fs = ctypes.c_float()
        c.FPDFTextObj_GetFontSize(obj.raw, ctypes.byref(fs))
        runs.append(Run(text, l, H - t, r, H - b, round(fs.value, 2)))
    return img, runs, s


def pack(img):
    return (img[..., 0].astype(np.uint32) << 16) | (img[..., 1].astype(np.uint32) << 8) | img[..., 2]


def unpack(v):
    return (int(v) >> 16 & 255, int(v) >> 8 & 255, int(v) & 255)


def ground_color(block):
    """The ground of a small part of a picture stored as JPEG: the middle of its fullest color cell (pure white is one
    value there, a dark fill many)."""
    q = (block // 20).astype(np.int32)
    code = q[..., 0] * 169 + q[..., 1] * 13 + q[..., 2]
    top = np.bincount(code.ravel()).argmax()
    return tuple(int(v) for v in np.median(block[code == top], axis=0))


def snap(rgb, palette, reach):
    """The nearest color of the palette, when it is near enough."""
    if not len(palette):
        return rgb
    d = [max(abs(int(a) - int(b)) for a, b in zip(rgb, p)) for p in palette]
    i = int(np.argmin(d))
    return tuple(int(v) for v in palette[i]) if d[i] <= reach else rgb


def mode_color(block):
    vals, counts = np.unique(pack(block).ravel(), return_counts=True)
    return unpack(vals[counts.argmax()])


def hexc(rgb):
    return "#%02x%02x%02x" % tuple(int(v) for v in rgb)
