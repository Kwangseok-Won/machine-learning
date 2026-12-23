"""Turn a flat-colored slide picture into vector shapes: rectangles, rounded rectangles, circles and polygons.

The slide pictures are lossless renderings of flat designs, so every pixel is one of about ten colors or lies on an
anti-aliased edge between two of them. label() gives every pixel its color; shapes() takes the connected pieces of
each color, largest first, and draws every piece with its holes filled, so a piece that lies inside another is painted
on top of it and no seam shows."""
from __future__ import annotations

import cv2
import numpy as np

from pagekit import hexc, pack, unpack


def nearest(seed):
    """Flat index of the nearest pixel of `seed` (bool) for every pixel."""
    _, ids = cv2.distanceTransformWithLabels((~seed).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    where = np.flatnonzero(seed)
    lut = np.zeros(int(ids.max()) + 1, np.int64)
    lut[ids.ravel()[where]] = where
    return lut[ids]


def flat_mask(img, tol=0):
    if tol == 0:
        a = pack(img)
        e = (a[:-1, :-1] == a[1:, :-1]) & (a[:-1, :-1] == a[:-1, 1:]) & (a[:-1, :-1] == a[1:, 1:])
    else:
        lo = cv2.erode(img, np.ones((2, 2), np.uint8), anchor=(0, 0))
        hi = cv2.dilate(img, np.ones((2, 2), np.uint8), anchor=(0, 0))
        e = (hi.astype(np.int16) - lo).max(axis=2)[:-1, :-1] <= tol
    m = np.zeros(img.shape[:2], bool)
    m[:-1, :-1] |= e; m[1:, :-1] |= e; m[:-1, 1:] |= e; m[1:, 1:] |= e
    return m


def palette(img, flat, near=6, least=30, base=()):
    """The flat colors of a picture, most common first; colors nearer than `near` levels are one."""
    vals, counts = np.unique(pack(img)[flat], return_counts=True)
    order = np.argsort(-counts)
    out = [np.array(b, float) for b in base]
    weight = [0] * len(out)
    for i in order:
        rgb = np.array(unpack(vals[i]), float)
        if out:
            d = np.abs(np.array(out) - rgb).max(axis=1)
            j = int(d.argmin())
            if d[j] <= near:
                weight[j] += counts[i]
                continue
        if counts[i] < least:
            continue
        out.append(rgb); weight.append(counts[i])
    keep = [k for k in range(len(out)) if weight[k] >= least]
    keep.sort(key=lambda k: -weight[k])
    return np.array([out[k] for k in keep]).round().astype(np.uint8)


def accents(px, colors, far=26, step=20, least=40, chroma=30):
    """More colors for a page stored as JPEG: small parts with a hue of their own (the links of a robot, the dark end of a color
    bar), which the common colors would swallow. px: the pixels of its flat places. A blend of two common colors is an edge."""
    px = px.astype(np.int16)
    px = px[px.max(axis=1) - px.min(axis=1) >= chroma]
    d = np.full(len(px), 999, np.int16)
    for c in colors:
        d = np.minimum(d, np.abs(px - np.asarray(c, np.int16)).max(axis=1))
    px = px[d > far]
    if len(px) < least:
        return []
    q = px // 12
    key = q[:, 0].astype(np.int32) * 484 + q[:, 1] * 22 + q[:, 2]
    kinds, counts = np.unique(key, return_counts=True)
    top = [np.asarray(c, float) for c in colors[:7]]
    out = []
    for i in np.argsort(-counts)[:60]:
        if counts[i] < least:
            break
        m = px[key == kinds[i]].mean(axis=0)
        if any(np.abs(m - o).max() <= step for o in out):
            continue
        blend = False
        for a in range(len(top)):
            for b in range(a):
                v = top[b] - top[a]
                u = float(np.clip((m - top[a]) @ v / max(1.0, v @ v), 0, 1))
                blend |= np.sqrt(((m - top[a] - u * v) ** 2).sum()) < 12
        if not blend or counts[i] >= 8 * least:
            out.append(m)
    return [o.round().astype(np.uint8) for o in out]


def segment(img, tol=0, near=6, base=(), least=30, faint=20, specks=7):
    """(label of every pixel, colors). A pixel on the edge of two flat areas takes the nearer of their colors. A stroke too
    thin to have a flat core of its own (small print and fine lines of a scaled picture) is what lies past half of the
    local contrast, and takes the color its strongest pixels point to."""
    h, w = img.shape[:2]
    a = img.astype(np.int16)
    flat = flat_mask(img, tol)
    colors = [c for c in palette(img, flat, near=near, least=least, base=base)]
    if tol >= 10 and colors:
        colors += accents(img[flat], colors)
    if not colors:  # a photo of a wall and the like has no flat place: its three main colors
        few = img[::max(1, h // 200), ::max(1, w // 200)].reshape(-1, 3).astype(np.float32)
        cv2.setRNGSeed(7)
        _, _, C = cv2.kmeans(few, 3, None, (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 40, 0.5), 3, cv2.KMEANS_PP_CENTERS)
        return np.abs(a[:, :, None, :] - C.astype(np.int16)[None, None]).sum(axis=3).argmin(axis=2).astype(np.int16), C.round().astype(np.uint8)
    lab = np.full((h, w), -1, np.int16)
    packed = pack(img)
    if tol == 0:  # few exact colors: look them up
        vals, inv = np.unique(packed[flat], return_inverse=True)
        rgb = np.stack([vals >> 16 & 255, vals >> 8 & 255, vals & 255], axis=1).astype(np.int16)
        d = np.abs(rgb[:, None, :] - np.array(colors, np.int16)[None]).max(axis=2)
        k = d.argmin(axis=1).astype(np.int16)
        k[d.min(axis=1) > near] = -1
        lab[flat] = k[inv]
    else:
        ys, xs = np.nonzero(flat)
        best = np.full(len(ys), 999, np.int16); pick = np.full(len(ys), -1, np.int16)
        px = a[ys, xs]
        for k, rgb in enumerate(colors):
            d = np.abs(px - rgb.astype(np.int16)).max(axis=1)
            m = d < best
            best[m] = d[m]; pick[m] = k
        pick[best > near + 4] = -1
        lab[ys, xs] = pick
    todo = lab < 0
    if not todo.any():
        return lab, np.array(colors, np.uint8)
    ys, xs = np.nonzero(todo)
    px = a[ys, xs].astype(np.int32)
    # 1. between flat areas: the nearest of the colors that lie flat beside the pixel
    kernel = np.ones((5, 5), np.uint8)
    n = len(ys)
    d1 = np.full(n, 1e9); k1 = np.full(n, -1, np.int16); d2 = np.full(n, 1e9); k2 = np.full(n, -1, np.int16)
    for k, rgb in enumerate(colors):
        m = lab == k
        if not m.any():
            continue
        beside = cv2.dilate(m.astype(np.uint8), kernel)[ys, xs] > 0
        d = np.sqrt(((px - rgb.astype(np.int32)) ** 2).sum(axis=1).astype(float))
        d[~beside] = 1e9
        first = d < d1
        d2[first] = d1[first]; k2[first] = k1[first]
        d1[first] = d[first]; k1[first] = k
        second = ~first & (d < d2)
        d2[second] = d[second]; k2[second] = k
    C = np.array(colors, float)
    two = k2 >= 0
    off = np.full(n, 1e9)
    if two.any():  # distance of the pixel's color from the line between its two neighbors' colors
        A, B, P = C[k1[two]], C[k2[two]], px[two].astype(float)
        v = B - A; vv = np.maximum((v * v).sum(axis=1), 1)
        u = np.clip(((P - A) * v).sum(axis=1) / vv, 0, 1)
        off[two] = np.sqrt(((P - A - u[:, None] * v) ** 2).sum(axis=1))
    edge = two & (off < 26)
    lab[ys[edge], xs[edge]] = k1[edge]
    # 2. thin strokes
    rest = ~edge
    if rest.any():
        ry, rx = ys[rest], xs[rest]
        near_lab = lab.ravel()[nearest(lab >= 0)[ry, rx]]
        G = C[near_lab]
        P = a[ry, rx].astype(float)
        d = np.sqrt(((P - G) ** 2).sum(axis=1))
        field = np.zeros((h, w), np.float32); field[ry, rx] = d
        top = cv2.dilate(field, np.ones((7, 7), np.uint8))
        M = top[ry, rx]
        fg = (d >= 0.5 * M) & (M >= faint)
        peak = fg & (d >= 0.999 * M)
        # colors the peaks point to: a known color in the same direction, else a new one
        py, pxs = ry[peak], rx[peak]
        if len(py):
            GP, PP = G[peak], P[peak]
            v = PP - GP
            res = np.full(len(py), 1e9); pick = np.full(len(py), -1, np.int16)
            def match(cols, start=0):
                for k, rgb in enumerate(cols):
                    if start == 0 and rgb.min() > 190 and rgb.max() > 238 and rgb.min() < 254:
                        continue  # a tint is a ground, no stroke
                    f = rgb - GP
                    ff = np.maximum((f * f).sum(axis=1), 1)
                    u = (v * f).sum(axis=1) / ff
                    e = np.sqrt(((v - u[:, None] * f) ** 2).sum(axis=1)) + 0.3 * np.abs(1 - np.clip(u, 0, 1)) * np.sqrt(ff)
                    e[(u < 0.3) | (u > 1.25) | (ff < 900)] = 1e9
                    m = e < res
                    res[m] = e[m]; pick[m] = start + k
            match(C)
            poor = res > 24
            if poor.sum() > 12:
                q = (PP[poor] // 16).astype(int)
                keys, counts = np.unique(q[:, 0] * 256 + q[:, 1] * 16 + q[:, 2], return_counts=True)
                fresh = []
                for i in np.argsort(-counts)[:24]:
                    if counts[i] < 12: break
                    sel = (q[:, 0] * 256 + q[:, 1] * 16 + q[:, 2]) == keys[i]
                    strong = PP[poor][sel].mean(axis=0)
                    if all(np.abs(strong - f).max() > 22 for f in fresh): fresh.append(strong)
                if fresh:
                    match(np.array(fresh), len(colors))
                    colors += [np.clip(f, 0, 255).round().astype(np.uint8) for f in fresh]
                    C = np.array(colors, float)
            pick[res > 1e8] = near_lab[peak][res > 1e8]
            mark = np.full((h, w), -1, np.int16); mark[py, pxs] = pick
            fy, fx = ry[fg], rx[fg]
            lab[fy, fx] = mark.ravel()[nearest(mark >= 0)[fy, fx]]
        bgm = ~fg
        lab[ry[bgm], rx[bgm]] = near_lab[bgm]
    lab[lab < 0] = 0
    return absorb(lab, specks), np.array(colors, np.uint8)


def absorb(lab, least):
    """Pieces of fewer than `least` pixels take the label of the nearest larger piece."""
    if not least:
        return lab
    small = np.zeros(lab.shape, bool)
    for k in np.unique(lab):
        n, cc, stats, _ = cv2.connectedComponentsWithStats((lab == k).astype(np.uint8), connectivity=8)
        bad = np.nonzero(stats[:, cv2.CC_STAT_AREA] < least)[0]
        bad = bad[bad > 0]
        if len(bad):
            flag = np.zeros(n, bool); flag[bad] = True
            small |= flag[cc]
    if small.any():
        lab = lab.ravel()[nearest(~small)]
    return lab


def _poly(contour, eps):
    return cv2.approxPolyDP(contour, eps, True)[:, 0, :]


def fit(mask):
    """The simplest shape that covers a filled piece (bool mask with a margin of one pixel): ('rect', rx), ('ellipse',) or
    ('poly', points). Coordinates are pixels of the mask."""
    h, w = mask.shape
    area = int(mask.sum())
    full = h * w
    if min(h, w) <= 2:
        return ("rect", 0)
    lack = full - area
    r = np.sqrt(lack / (4 - np.pi))
    corners = not (mask[0, 0] or mask[0, -1] or mask[-1, 0] or mask[-1, -1])
    if corners and 5 <= r <= min(h, w) / 2 + 1 and lack < 0.25 * full:
        rr = min(int(round(r)), min(h, w) // 2)
        test = np.zeros((h, w), np.uint8)
        cv2.rectangle(test, (rr, 0), (w - 1 - rr, h - 1), 1, -1); cv2.rectangle(test, (0, rr), (w - 1, h - 1 - rr), 1, -1)
        for cx in (rr, w - 1 - rr):
            for cy in (rr, h - 1 - rr):
                cv2.circle(test, (cx, cy), rr, 1, -1)
        diff = np.count_nonzero(test.astype(bool) != mask)
        if diff <= max(0.4 * lack, 0.004 * full, 8) and rr < 0.42 * min(h, w):
            return ("rect", rr)
    if area >= 0.9995 * full or lack <= 6:
        return ("rect", 0)
    if area >= 0.97 * full:  # what lacks lies at the corners or in the outermost pixels: a box all the same
        e = 5 if min(h, w) >= 40 else 1
        c = max(e + 2, min(h, w) // 6)
        gone = ~mask[e:h - e, e:w - e]
        k = c - e
        gone[:k, :k] = gone[:k, -k:] = gone[-k:, :k] = gone[-k:, -k:] = False
        if not gone.any():
            return ("rect", 0)
    yy, xx = np.mgrid[0:h, 0:w]
    e = (((xx + .5 - w / 2) / (w / 2)) ** 2 + ((yy + .5 - h / 2) / (h / 2)) ** 2) <= 1
    if np.count_nonzero(e != mask) <= max(6, 0.035 * area) and min(h, w) >= 5:
        return ("ellipse",)
    return None


def shapes(lab, colors, box=None, least=8, eps=0.8, smooth=False, holes=False):
    """[(filled area, color index, kind, data, component area)] largest first, in pixels relative to the box."""
    x0, y0, x1, y1 = box or (0, 0, lab.shape[1], lab.shape[0])
    part = lab[y0:y1, x0:x1]
    out = []
    for k in np.unique(part):
        n, cc, stats, _ = cv2.connectedComponentsWithStats((part == k).astype(np.uint8), connectivity=8)
        for i in range(1, n):
            x, y, w, h, area = stats[i]
            if area < least:
                continue
            m = np.pad((cc[y:y + h, x:x + w] == i).astype(np.uint8), 1)
            if smooth and min(w, h) > 3:
                soft = (cv2.GaussianBlur(np.pad(m, 2) * 255, (0, 0), 0.9)[2:-2, 2:-2] >= 122).astype(np.uint8)
                if abs(int(soft.sum()) - int(m.sum())) < 0.12 * m.sum(): m = soft
            cs, _h = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
            fa = 0
            for c in cs:  # one, or several where the smoothing opened a thin bridge
                bx, by, bw, bh = cv2.boundingRect(c)
                filled = np.zeros((bh, bw), np.uint8); cv2.drawContours(filled, [c - (bx, by)], -1, 1, -1)
                f1 = int(filled.sum())
                if f1 < least:
                    continue
                fa = max(fa, f1)
                own = int(np.count_nonzero(filled & m[by:by + bh, bx:bx + bw]))
                kind = fit(filled.astype(bool))
                if kind is None:
                    kind = ("poly", _poly(c, eps) - 1 + (x, y))
                out.append((f1, int(k), kind, (int(x + bx - 1), int(y + by - 1), int(bw), int(bh)), own))
            if holes and area < 0.6 * fa and fa > 400:
                hs, hh = cv2.findContours(m, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
                for hc, hi in zip(hs, hh[0]):
                    if hi[3] < 0 or len(hc) < 40:
                        continue
                    hx, hy, hw, hhh = cv2.boundingRect(hc)
                    hm = np.zeros((hhh, hw), np.uint8)
                    cv2.drawContours(hm, [hc - (hx, hy)], -1, 1, -1)
                    hm &= 1 - m[hy:hy + hhh, hx:hx + hw]  # OpenCV runs a hole's outline over the piece's own pixels
                    cs2, _ = cv2.findContours(np.pad(hm, 1), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
                    for c2 in cs2:
                        cx, cy, cw, chh = cv2.boundingRect(c2)
                        one = np.zeros((chh, cw), np.uint8)
                        cv2.drawContours(one, [c2 - (cx, cy)], -1, 1, -1)
                        ha = int(one.sum())
                        if ha < 0.02 * fa or ha < 300:
                            continue
                        ox, oy = x + hx - 1 + cx - 1, y + hy - 1 + cy - 1  # the hole's corner in the box
                        inner = part[oy:oy + chh, ox:ox + cw]
                        vals, counts = np.unique(inner[one[:inner.shape[0], :inner.shape[1]] > 0], return_counts=True)
                        if not len(vals) or int(vals[counts.argmax()]) == int(k):
                            continue
                        hk = fit(one.astype(bool)) or ("poly", _poly(c2, eps) - (cx, cy) + (ox, oy))
                        out.append((fa - 0.5, int(vals[counts.argmax()]), hk, (int(ox), int(oy), int(cw), int(chh)), 0))
    out.sort(key=lambda s: -s[0])
    return out


def svg(items, colors, skip=(), color_name=hexc):
    """SVG elements of shapes(), in the order they are painted. skip: indexes of items not drawn (the ground)."""
    out, last = [], None
    for i, (_fa, k, kind, (x, y, w, h), _a) in enumerate(items):
        if i in skip:
            continue
        # everything is drawn through the centers of its outermost pixels, with a line one pixel wide in its own color
        if kind[0] == "rect" and min(w, h) == 1:
            el = f'<path d="M{x} {y - .5:g}v{h}"/>' if w == 1 else f'<path d="M{x - .5:g} {y}h{w}"/>'
        elif kind[0] == "rect":
            el = f'<rect x="{x}" y="{y}" width="{w - 1}" height="{h - 1}"' + (f' rx="{kind[1]}"' if kind[1] else "") + "/>"
        elif kind[0] == "ellipse":
            el = (f'<circle cx="{x + (w - 1) / 2:g}" cy="{y + (h - 1) / 2:g}" r="{(w + h - 2) / 4:g}"/>' if abs(w - h) <= 1 else
                  f'<ellipse cx="{x + (w - 1) / 2:g}" cy="{y + (h - 1) / 2:g}" rx="{(w - 1) / 2:g}" ry="{(h - 1) / 2:g}"/>')
        else:
            pts = kind[1]
            d, px, py = [f"M{pts[0][0]} {pts[0][1]}"], pts[0][0], pts[0][1]
            rel = []
            for qx, qy in pts[1:]:
                rel.append(f"{qx - px} {qy - py}"); px, py = qx, qy
            el = f'<path d="{d[0]}l{" ".join(rel)}z"/>'.replace(" -", "-")
        if k != last:
            if last is not None:
                out.append("</g>")
            c = color_name(colors[k])
            out.append(f'<g fill="{c}" stroke="{c}">')
            last = k
        out.append(el)
    if last is not None:
        out.append("</g>")
    return f'<g transform="translate(.5 .5)">{"".join(out)}</g>' if out else ""
