"""Read letters from a picture: the labels inside figures, code on screenshots, and the pages of decks without a text layer.

Models (Apache License 2.0, PaddleOCR's PP-OCRv5 as ONNX files of RapidOCR v3.4.0; not in git):
    det/ch_PP-OCRv5_mobile_det.onnx, rec/korean_PP-OCRv5_rec_mobile_infer.onnx, rec/en_PP-OCRv5_rec_mobile_infer.onnx
from https://www.modelscope.cn/models/RapidAI/RapidOCR/resolve/v3.4.0/onnx/PP-OCRv5/ in the folder OCR_MODELS (default
models/ beside this file). The recognizer names no blanks around punctuation, so spaced() puts them in from the white
between the letters."""
from __future__ import annotations

import os
from pathlib import Path

import cv2
import numpy as np

FOLDER = Path(os.environ.get("OCR_MODELS") or Path(__file__).resolve().parent / "models")
_sessions: dict = {}


def _session(name):
    if name not in _sessions:
        import onnxruntime as ort
        opts = ort.SessionOptions()
        opts.intra_op_num_threads = opts.inter_op_num_threads = 1
        _sessions[name] = ort.InferenceSession(str(FOLDER / name), opts, providers=["CPUExecutionProvider"])
    return _sessions[name]


def available() -> bool:
    return (FOLDER / "korean_PP-OCRv5_rec_mobile_infer.onnx").exists()


def detect(img, longest=1600, low=0.3, high=0.55, grow=1.5):
    """Boxes (x0, y0, x1, y1) of the text lines of an RGB picture, in its pixels, upright and sideways ones."""
    h, w = img.shape[:2]
    k = longest / max(h, w)
    H, W = max(32, round(h * k / 32) * 32), max(32, round(w * k / 32) * 32)
    x = cv2.resize(img, (W, H), interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC)[..., ::-1].astype(np.float32) / 255
    x = ((x - np.array([0.485, 0.456, 0.406], np.float32)) / np.array([0.229, 0.224, 0.225], np.float32)).transpose(2, 0, 1)[None]
    s = _session("ch_PP-OCRv5_mobile_det.onnx")
    p = s.run(None, {s.get_inputs()[0].name: x})[0][0, 0]
    out = []
    cs, _ = cv2.findContours((p > low).astype(np.uint8), cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE)
    for c in cs:
        bx, by, bw, bh = cv2.boundingRect(c)
        if min(bw, bh) < 3:
            continue
        m = np.zeros((bh, bw), np.uint8)
        cv2.drawContours(m, [c - (bx, by)], -1, 1, -1)
        if p[by:by + bh, bx:bx + bw][m > 0].mean() < high:
            continue
        d = cv2.contourArea(c) * grow / max(cv2.arcLength(c, True), 1)
        out.append(((bx - d) * w / W, (by - d) * h / H, (bx + bw + d) * w / W, (by + bh + d) * h / H))
    return [(max(0, a), max(0, b), min(w, c), min(h, d)) for a, b, c, d in out]


def _chars(name):
    s = _session(name)
    return ["blank", *s.get_modelmeta().custom_metadata_map.get("character", "").splitlines(), " "]


_table: dict = {}


def read(img, lang="korean", each=False):
    """(text, confidence of the least sure letter, mean confidence, [x of the middle of every letter]) of one line; with
    `each` the third item is the confidence of every letter."""
    name = f"{'korean' if lang == 'korean' else 'en'}_PP-OCRv5_rec_mobile_infer.onnx"
    if name not in _table:
        _table[name] = _chars(name)
    table, s = _table[name], _session(name)
    h, w = img.shape[:2]
    if h < 4 or w < 4:
        return "", 0.0, 0.0, []
    W = max(16, round(w * 48 / h))
    im = cv2.resize(img, (W, 48), interpolation=cv2.INTER_AREA if h > 48 else cv2.INTER_CUBIC)
    pad = max(320, W)
    x = np.zeros((1, 3, 48, pad), np.float32)
    x[0, :, :, :W] = ((im[..., ::-1].astype(np.float32) / 255 - 0.5) / 0.5).transpose(2, 0, 1)
    p = s.run(None, {s.get_inputs()[0].name: x})[0][0]
    k, c = p.argmax(axis=1), p.max(axis=1)
    text, conf, pos, last = [], [], [], -1
    for t, (i, v) in enumerate(zip(k, c)):
        if i != 0 and i != last:
            text.append(table[i] if i < len(table) else "?"); conf.append(float(v)); pos.append((t + 0.5) / len(k) * pad / W * w)
        elif i != 0 and conf:
            conf[-1] = max(conf[-1], float(v))
        last = i
    return "".join(text), min(conf, default=0.0), conf if each else float(np.mean(conf)) if conf else 0.0, pos


def ink_columns(img):
    """Which columns of a line's picture hold ink (the ground is its most common gray)."""
    g = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY).astype(np.int16)
    bg = int(np.bincount(g.ravel().astype(np.uint8)).argmax())
    d = np.abs(g - bg)
    return (d > max(40, 0.35 * d.max())).any(axis=0)


def spaced(img, text, pos, blank=0.2, em=None):
    """The text with one blank wherever the white between two letters is wider than `blank` ems."""
    if len(text) != len(pos) or not text:
        return text
    cols = ink_columns(img)
    em = em or 0.72 * img.shape[0]
    out = [text[0]]
    for i in range(1, len(text)):
        if text[i] == " " or text[i - 1] == " ":
            out.append(text[i])
            continue
        pair = text[i - 1] + text[i]
        if pair[0] in "0123456789" and pair[1] in "0123456789.,%" or pair[0] in ".," and pair[1] in "0123456789" or i == 1 and pair[0] in "-−+±":
            out.append(text[i])  # inside a number the white of a wide face is no blank
            continue
        a, b = int(pos[i - 1]), int(pos[i])
        gap = run = 0
        for c in range(max(0, a), min(len(cols), b + 1)):
            run = 0 if cols[c] else run + 1
            gap = max(gap, run)
        least = min(blank, 0.24) if pair[0] in ":,);]" else min(blank, 0.3) if pair[1] in "(=" or pair[0] in "=" else blank
        out.append((" " if gap > least * em else "") + text[i])
    return " ".join("".join(out).split())
