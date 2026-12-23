"""Figures: which shapes and labels belong together, and their drawing as SVG."""
from __future__ import annotations

import re

import numpy as np

import labels
import pagekit as pk
import shapes as sh
from layout import Block, bb, center_in, clean, esc, gaps, lbox, light, split_lines, union, within, area, overlap


class Mark:
    """A label read from the picture, as a part of the drawing it stands in."""
    kind, rx, i = "label", 0, -1

    def __init__(self, r):
        self.x0, self.y0, self.x1, self.y1 = r.x0, r.y0, r.x1, r.y1
        self.w, self.h = r.x1 - r.x0, r.y1 - r.y0
        self.a = self.fa = self.w * self.h
        self.rgb = r.color
        self.run = r


def seeds(page):
    """Shapes that are no text furniture: everything but boxes, table parts, rules along the page and bars of boxes."""
    furniture = set(page.used)
    for c in page.cards: furniture |= set(c.parts)
    for t in page.tables: furniture |= set(t["parts"])
    boxes = [t["box"] for t in page.tables] + [bb(c) for c in page.cards if c.role in ("lede", "terms")]
    if page.term_box: boxes.append(page.term_box)
    boxes += [(c.x0 - 7, c.y0 - 10, c.x0 + 9, c.y1 + 10) for c in page.cards if c.role == "lede"]  # its bar
    out = []
    signs(page)
    for q in page.shapes:
        if q.i in furniture or q.i in page.used or any(within(bb(q), b, 2.6) for b in boxes):
            continue
        if min(q.rgb) > 195 and q.a < 0.4 * q.w * q.h and sum(overlap(bb(q), t["box"]) for t in page.tables) > 0.6 * q.w * q.h:
            continue  # the lines of two tables that stand side by side
        if q.h < 2 and q.w > 760 or q.h < 6.5 and q.w > 840:
            continue  # a rule across the page
        if q.fa < 0.4:
            continue
        if page.rough and (q.fa < 2.2 or max(q.rgb) - min(q.rgb) < 26 and min(q.rgb) > 206 and (q.fa < 60 or min(q.w, q.h) < 3 or q.fa / max(q.w, q.h) < 3)):
            continue  # specks and halos of a JPEG
        out.append(q)
    marks = [r for r in page.free(seen=True) if "seen" in r.tags]
    for r in marks:  # a label with no drawing near it is text
        near = [q for q in out if max(gaps(bb(q), (r.x0, r.y0, r.x1, r.y1))) <= 40]
        if any(center_in(r, b) for b in boxes) or not near:
            plain(r)
        else:
            out.append(Mark(r))
    return out


SIGN = "■●▲◆▪◼▶◀▼"


def signs(page):
    """The colored squares and dots of a legend that is set as letters: they belong to the letters, not to a drawing."""
    for r in page.runs:
        n = sum(ch in SIGN for ch in r.text)
        if not n or "seen" in r.tags or r.tags.get("signs"):
            continue
        near = [q for q in page.shapes if 0.3 * r.fs < q.h < 1.2 * r.fs and 0.3 * r.fs < q.w < 1.2 * r.fs and r.x0 - 2 <= q.x0 and q.x1 <= r.x1 + 3 and r.y0 - 2 <= q.y0 and q.y1 <= r.y1 + 2]
        near = sorted((q for q in near if not any(o is not q and within(bb(q), bb(o), 0.5) and o.a > q.a for o in near)), key=lambda q: q.x0)
        page.used |= {q.i for q in near}
        if len(near) == n:
            r.tags["signs"] = [q.rgb for q in near]


def remains(page, g):
    """A piece that is no drawing: a lone line, or what is left of letters that stand on something."""
    if g["cards"]:
        return False
    if g["runs"]:  # a line of text that crosses the edge of a table, with nothing drawn beside its letters
        core, lines = g["core"], [r for r in g["runs"] if "seen" not in r.tags]
        if not lines or len(lines) < len(g["runs"]) or core[3] - core[1] > 1.5 * max(r.fs for r in lines):
            return False
        letters = union((r.x0 - 3, r.y0 - 3, r.x1 + 3, r.y1 + 3) for r in lines)
        return within(core, letters, 0) and all(within(q, letters, 1) and q[2] - q[0] < 2.2 * lines[0].fs for q, _ in g["seeds"])
    b = g["box"]
    w, h = b[2] - b[0], b[3] - b[1]
    if h < 6 or w < 4 or w < 13 and h < 64 or h < 12 and w > 7 * h:  # the bar before a lead sentence, a rule
        return True
    if w <= 64 and h <= 14.5:
        for r in page.runs:
            o = overlap(b, (r.x0 - 2, r.y0 - 2, r.x1 + 2, r.y1 + 2))
            if o > 0.5 * w * h:
                return True
    return False


def plain(r):
    """A label read from the picture becomes a run like those of the text layer."""
    r.tags.pop("seen")
    if not r.tags["side"]:
        r.y1 = r.tags["base"] + 0.125 * r.fs
        r.y0 = r.y1 - 0.94 * r.fs


def cluster(items, dist):
    parent = list(range(len(items)))

    def root(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]; i = parent[i]
        return i
    boxes = [bb(q) for q in items]
    order = sorted(range(len(items)), key=lambda i: boxes[i][0])
    for a, i in enumerate(order):
        for j in order[a + 1:]:
            if boxes[j][0] - boxes[i][2] > dist:
                break
            if max(gaps(boxes[i], boxes[j])) <= dist:
                parent[root(i)] = root(j)
    out = {}
    for i, q in enumerate(items):
        out.setdefault(root(i), []).append(q)
    return list(out.values())


ARROW = re.compile(r"^[\s▶►▸➜➔➝→←↑↓⇒⇐⇄⇆↔↕▼▲◀⟶⟵⬇⬆➡⬅+]+$")


def arrows(page):
    """Arrows that the slide sets as letters between boxes: they join the boxes to one drawing."""
    out = []
    tables = [t["box"] for t in page.tables]
    for r in page.free():
        if not ARROW.match(r.text) or not r.text.strip() or any(center_in(r, t) for t in tables):
            continue
        box = (r.x0, r.y0, r.x1, r.y1)
        beside = [c for c in page.cards if c.role == "" and max(gaps(bb(c), box)) <= 24 and not within(box, bb(c), 0) and c.w < 700]
        if len(beside) >= 2:
            out.append((r, box, beside))
    return out


def by_place(page):
    """Labels that an eye read where ocr.py could not: a row of labels.fix.tsv that names a box in points (@x0,y0,x1,y1) instead of a
    text. What stands in the box leaves the picture, and the text takes its place."""
    s = page.s
    for key, text in labels.HAND.items():
        if not key.startswith("@"):
            continue
        x0, y0, x1, y1 = (float(v) for v in key[1:].split(","))
        a, b, c, d = int(x0 * s), int(y0 * s), int(x1 * s) + 1, int(y1 * s) + 1
        crop = page.img[b:d, a:c]
        ground = np.array(pk.mode_color(crop), np.int16)
        far = np.abs(crop.astype(np.int16) - ground).max(axis=2)
        ys, xs = np.where(far > 60)
        if len(ys) < 6:
            raise SystemExit(f"figure.py: page {page.n}: nothing stands at {key} (labels.fix.tsv)")
        labels.USED.add(key)
        box = ((a + xs.min()) / s, (b + ys.min()) / s, (a + xs.max() + 1) / s, (b + ys.max() + 1) / s)
        side = box[3] - box[1] > 1.6 * (box[2] - box[0])
        up, down = labels.metrics(text)
        fs = ((box[2] - box[0]) if side else (box[3] - box[1])) / (up + down)
        part = page.lab[b:d, a:c]
        kinds, counts = np.unique(np.concatenate([part[0], part[-1], part[:, 0], part[:, -1]]), return_counts=True)
        part[...] = kinds[counts.argmax()]
        for q in page.shapes:
            if within(bb(q), (x0, y0, x1, y1), 0.5): page.used.add(q.i)
        page.runs = [r for r in page.runs if not ("seen" in r.tags and center_in(r, (x0, y0, x1, y1)))]
        r = pk.Run(text, *box, round(fs, 1), bg=tuple(int(v) for v in ground), color=tuple(int(v) for v in np.median(crop[far >= 0.8 * far.max()], axis=0)))
        r.tags.update({"seen": True, "side": side, "ink": box, "w": box[2] - box[0], "tz": 0.85, "mono": False, "base": (box[2] if side else box[3]) - down * fs})
        page.runs.append(r)


def commas(page):
    """The blank after a comma, which gets lost when a small label is read: "2초, 1.5rad", "[-70, 25, 35]"."""
    inside = lambda m: m[1] + re.sub(r"\s*,\s*", ", ", m[2]) + m[3] if not re.search(r"\d,\d{3}(?!\d)", m[2]) else m[0]
    for r in page.runs:
        if "seen" in r.tags and "," in r.text:
            t = re.sub(r"(?<=[가-힣A-Za-z)\]]),(?=[\d(\[−-])", ", ", r.text)
            r.text = re.sub(r"([\[(])([-−\d., ]+)([\])])", inside, t)


NUMBER = re.compile(r"[-−]?\d+(?:\.\d+)?")


def axis_numbers(page):
    """The numbers of an axis stand at equal steps. Where one of them was not read (a lone 0 most of all) and there is ink of its
    size and color, it is written like the others."""
    marks = [r for r in page.runs if "seen" in r.tags and not r.tags["side"] and NUMBER.fullmatch(r.text)]
    value = lambda r: float(r.text.replace("−", "-"))
    added = []
    for axis in (0, 1):
        at = (lambda r: r.cx) if axis == 0 else (lambda r: r.cy)
        across = (lambda a, b: abs(a.cy - b.cy) < 0.2 * a.fs) if axis == 0 else (lambda a, b: abs(a.x1 - b.x1) < 0.35 * a.fs or abs(a.cx - b.cx) < 0.2 * a.fs)
        rows = []
        for r in sorted(marks, key=at):
            for row in rows:
                if across(row[-1], r) and abs(row[-1].fs - r.fs) < 0.2 * r.fs:
                    row.append(r)
                    break
            else:
                rows.append([r])
        for row in rows:
            for i in range(len(row) - 2):
                a, b, c = row[i:i + 3]
                dp, dv = at(b) - at(a), value(b) - value(a)
                if dp > 0.8 * a.fs and dv and abs(at(c) - at(b) - dp) < 0.06 * dp and abs(value(c) - value(b) - dv) < 1e-6 * max(1, abs(dv)):
                    break
            else:
                continue
            dp, dv = (at(c) - at(a)) / 2, dv
            digits = max(len(r.text.partition(".")[2]) for r in row)
            have = {round((at(r) - at(a)) / dp) for r in row}
            for k in sorted(set(range(min(have) - 1, max(have) + 2)) - have):
                v = round(value(a) + k * dv, 6)
                text = f"{v + 0:.{digits}f}".replace("-", "−" if any("−" in r.text for r in row) else "-")
                like = min(row, key=lambda r: (abs(len(r.text) - len(text)), abs(at(r) - at(a) - k * dp)))
                w = (like.x1 - like.x0) * len(text) / len(like.text)
                h = like.y1 - like.y0
                cx, cy = (at(a) + k * dp, like.cy) if axis == 0 else (like.cx if abs(row[0].cx - row[-1].cx) < 0.2 * like.fs else like.x1 - w / 2, at(a) + k * dp)
                box = (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)
                if any(overlap(box, (r.x0, r.y0, r.x1, r.y1)) > 0.15 * area(box) for r in page.runs):
                    continue
                r = ink_at(page, box, like)
                if r is not None:
                    r.text = text
                    added.append(r)
    page.runs += added
    return added


def ink_at(page, box, like):
    """A run for what stands in the box, when it is ink of the size and color of the label `like` on one ground: it leaves the picture."""
    s, m = page.s, 0.18 * like.fs
    H, W = page.lab.shape
    x0, y0, x1, y1 = max(0, int((box[0] - m) * s)), max(0, int((box[1] - m) * s)), min(W, int((box[2] + m) * s) + 1), min(H, int((box[3] + m) * s) + 1)
    if x1 - x0 < 4 or y1 - y0 < 4:
        return None
    part = page.lab[y0:y1, x0:x1]
    rim = np.concatenate([part[0], part[-1], part[:, 0], part[:, -1]])
    kinds, counts = np.unique(rim, return_counts=True)
    ground = kinds[counts.argmax()]
    if counts.max() < 0.93 * len(rim):
        return None
    ink = part != ground
    ys, xs = np.where(ink)
    if len(ys) < 6:
        return None
    b = ((x0 + xs.min()) / s, (y0 + ys.min()) / s, (x0 + xs.max() + 1) / s, (y0 + ys.max() + 1) / s)
    h = like.y1 - like.y0
    if not 0.8 * h < b[3] - b[1] < 1.25 * h or not 0.55 * (box[2] - box[0]) < b[2] - b[0] < 1.35 * (box[2] - box[0]):
        return None
    colors = np.array([page.colors[k] for k in part[ink]], float)
    dark = colors[np.abs(colors - np.array(page.colors[ground], float)).max(axis=1).argsort()[-max(4, len(colors) // 4):]].mean(axis=0)
    if np.abs(dark - np.array(like.color, float)).max() > 80:
        return None
    part[ink] = ground
    for q in page.shapes:
        if within(bb(q), (b[0] - 0.6, b[1] - 0.6, b[2] + 0.6, b[3] + 0.6), 0): page.used.add(q.i)
    r = pk.Run("", *b, like.fs, color=like.color, bg=like.bg, bold=like.bold, stem=like.stem)
    r.tags.update({**like.tags, "ink": b, "w": b[2] - b[0], "base": b[3] - (like.y1 - like.tags["base"])})
    return r


def connector(q):
    """Lines, arrows and arrowheads: where one ends at a box, the box belongs to the drawing."""
    return min(q.w, q.h) <= 4 or max(q.w, q.h) < 14 or q.a < 0.45 * q.w * q.h or q.kind == "poly" and max(q.w, q.h) < 44 and q.a < 0.82 * q.w * q.h


def text(ln): return "".join(r.text for r in ln).strip()


def find(page):
    """Figure regions as boxes, with the cards that belong to them."""
    drawn = seeds(page)
    stroke = lambda q, c: not isinstance(q, Mark) and max(q.w, q.h) > 40 and min(q.w, q.h) > 6 and max(q.rgb) - min(q.rgb) > 40 and within(bb(q), bb(c), 1.5)
    code = [c for c in page.cards if c.role in ("", "grid") and page.is_code(page.free(bb(c)), c)]  # a program is text, whatever touches its box
    code = [c for c in code if not any(stroke(q, c) for q in drawn)]  # curves with a legend like "kp=1000" are a chart
    parts = []
    for q in drawn:
        if any(within(bb(q), bb(c), 1.5) for c in code) and (q.h < 15 and q.w < 60 or page.rough and light(q.rgb) > 200):
            if isinstance(q, Mark): plain(q.run)
            continue  # what the letters left behind
        parts.append(q)
    groups = [{"box": union(bb(q) for q in g), "core": union(bb(q) for q in g), "cards": [], "seeds": [(bb(q), connector(q)) for q in g]} for g in cluster(parts, 16 if page.jpeg else 9)]
    code = [c for c in code if not any(within(bb(c), g["box"], 3) and area(g["box"]) > 1.5 * area(bb(c)) for g in groups)]  # the legend of a chart
    for r, box, beside in arrows(page):
        near = sorted((c for c in beside if c not in code), key=lambda c: max(gaps(bb(c), box)))[:2]
        u = union([box] + [bb(c) for c in near])
        groups.append({"box": u, "core": u, "cards": list(near), "seeds": [(box, True)]})
    groups = [g for g in groups if g["box"][2] - g["box"][0] > 9 or g["box"][3] - g["box"][1] > 9]
    cards = [c for c in page.cards if c.role in ("", "grid") and not any(within(bb(c), t["box"], 2.2) for t in page.tables)]
    tables = [t["box"] for t in page.tables]
    # small boxes without text are parts of drawings too
    solid = [bb(c) for c in page.cards if c.role in ("lede", "terms")]
    cards = [c for c in cards if not any(within(bb(c), b, 2.6) for b in solid)]
    for c in cards:
        if (c.w < 60 or c.h < 26 or c.fill and light(c.fill) < 215 and c.h < 120) and not page.free(bb(c)) and not any(c in g["cards"] for g in groups):
            groups.append({"box": bb(c), "core": bb(c), "cards": [c], "seeds": [(bb(c), False)]})
    changed = True
    while changed:
        changed = False
        for g in groups:
            for c in cards:
                if c in g["cards"] or c in code:
                    continue
                b = bb(c)
                if within(g["box"], b, 1.5) and area(b) > 1.05 * area(g["box"]):
                    continue  # the drawing lies in the box: decided below
                touch = any(max(gaps(b, q)) <= (6 if thin else 0.6) for q, thin in g["seeds"])  # a line or an arrow ends at the box
                if touch and not (c.w > 700 and c.h > 60 and overlap(b, g["core"]) < 0.2 * area(g["core"])):
                    g["cards"].append(c); g["box"] = union([g["box"], b]); g["core"] = union([g["core"], b]); changed = True
        for i, g in enumerate(groups):
            for h in groups[i + 1:]:
                shared = any(c in h["cards"] for c in g["cards"]) or any(abs(a.y0 - b.y0) < 1 and abs(a.y1 - b.y1) < 1 and max(gaps(bb(a), bb(b))) < 3.6 for a in g["cards"] for b in h["cards"])  # the pieces of one bar
                if shared or max(gaps(g["core"], h["core"])) <= (11 if not (g["cards"] and h["cards"]) else 2):
                    g["box"] = union([g["box"], h["box"]]); g["core"] = union([g["core"], h["core"]]); g["cards"] += [c for c in h["cards"] if c not in g["cards"]]; g["seeds"] += h["seeds"]
                    groups.remove(h); changed = True
                    break
            if changed: break
    again = True
    while again:  # a lone arrow between two drawings makes them one
        again = False
        for g in groups:
            b = g["core"]
            if b[2] - b[0] > 44 or b[3] - b[1] > 40 or g["cards"]:
                continue
            side = lambda h: min(h["core"][3], b[3]) - max(h["core"][1], b[1]) > 0.5 * (b[3] - b[1])
            left = [h for h in groups if h is not g and h["core"][2] <= b[0] + 2 and b[0] - h["core"][2] < 95 and side(h)]
            right = [h for h in groups if h is not g and h["core"][0] >= b[2] - 2 and h["core"][0] - b[2] < 95 and side(h)]
            if left and right:
                l, r = max(left, key=lambda h: h["core"][2]), min(right, key=lambda h: h["core"][0])
                u = union([l["core"], b, r["core"]])
                if any(overlap(u, t) > 1 for t in tables):
                    continue
                l["parts"] = l.get("parts", [l["core"]]) + r.get("parts", [r["core"]])
                l["core"] = u; l["box"] = union([l["box"], g["box"], r["box"]]); l["cards"] += r["cards"]; l["seeds"] += g["seeds"] + r["seeds"]
                groups.remove(g); groups.remove(r); again = True
                break
    # a box that is only the frame of a drawing is part of it
    for g in groups:
        for c in cards:
            b = bb(c)
            if c in g["cards"] or c in code or not within(g["box"], b, 1.5):
                continue
            inside = page.free(b)
            near = [r for r in inside if center_in(r, g["box"], 14)]
            if len(near) >= 0.6 * len(inside) or area(g["box"]) > 0.42 * area(b):
                g["cards"].append(c); g["frame"] = c; g["box"] = union([g["box"], b])
    again = True
    while again:  # several drawings in one frame are one drawing
        again = False
        for i, g in enumerate(groups):
            for h in groups[i + 1:]:
                if overlap(g["box"], h["box"]) > 0.15 * min(area(g["box"]), area(h["box"])):
                    g["box"] = union([g["box"], h["box"]]); g["core"] = union([g["core"], h["core"]]); g["cards"] += [c for c in h["cards"] if c not in g["cards"]]; g["seeds"] += h["seeds"]
                    groups.remove(h); again = True
                    break
            if again: break
    canvas(page, groups, cards, tables)
    groups = [h for g in groups for h in around(page, g, tables)]
    # labels
    for g in groups:
        x0, y0, x1, y1 = g["core"]
        W = max(x1 - x0, 40)
        labels = []
        loose = split_lines(page.free(), maxgap=1.1)
        lb = [lbox(ln) for ln in loose]
        long = [b for b, ln in zip(lb, loose) if len(text(ln)) > 19]
        talk = lambda b: any(o is not b and o != b and abs(o[0] - b[0]) < 3.5 and max(o[1] - b[3], b[1] - o[3]) < 1.2 * (b[3] - b[1]) for o in long)  # a short line of a text beside the drawing
        for ln in loose:
            b = lbox(ln)
            column = sum(1 for o in lb if o is not b and o != b and abs(o[0] - b[0]) < 3 and max(o[1] - b[3], b[1] - o[3]) < 0.75 * (b[3] - b[1])) >= 1
            c = ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2)
            if any(within(b, t, 2) for t in tables) or any(within(b, bb(k), 1) and k not in g["cards"] and not within(g["box"], bb(k), 2) for k in cards):
                continue
            inside = g["box"][0] - 2 <= c[0] <= g["box"][2] + 2 and g["box"][1] - 2 <= c[1] <= g["box"][3] + 2
            gx, gy = gaps(b, g["core"])
            small = max(r.fs for r in ln) <= 15.5
            close = small and gx <= 13 and gy <= 9 and (b[2] - b[0]) <= max(0.62 * W, 60)
            n = len("".join(r.text for r in ln).strip())
            near_it, close = close, False
            close = close or small and n <= 8 and not column and ((gx <= 34 and gy == 0) or (gy <= 18 and gx == 0))  # the marks of an axis
            close = close or small and n <= 18 and gx <= 40 and gy == 0 and b[2] - b[0] < 0.55 * W and len(ln) == 1 and not column  # a name beside its row
            close = close or small and n <= 12 and gx <= 64 and any(abs((q[1] + q[3]) / 2 - c[1]) < 3.5 and 4 <= q[3] - q[1] <= 40 and q[2] - q[0] > 30 for q, _thin in g["seeds"])  # the name of one bar
            near = small and n <= 24 and not column and any(-2 <= max(q[1] - b[3], b[1] - q[3]) <= (22 if n <= 16 else 12) and (q[0] - 12 <= c[0] <= q[2] + 12 or q[2] - q[0] < 20 and (abs(b[0] - q[0]) < 5 or abs(b[2] - q[2]) < 5)) for q, _thin in g["seeds"])
            close = close or near and g["core"][0] - 25 <= b[0] and b[2] <= g["core"][2] + 45  # a name over or under a part of the drawing
            over = [q for q in g.get("parts", [g["core"]]) if (0 <= q[1] - b[3] <= 24 or "parts" in g and 0 <= g["core"][1] - b[3] <= 24) and abs((q[0] + q[2]) / 2 - c[0]) < 0.14 * (q[2] - q[0]) and b[2] - b[0] < 1.15 * (q[2] - q[0])]
            close = close or bool(over) and max(r.fs for r in ln) <= 16.5 and b[0] > 80 and not column  # a heading centered over a drawing
            pieces = [q for q, thin in g["seeds"] if not thin and abs(q[1] - g["core"][1]) < 1.5 and abs(q[3] - g["core"][3]) < 1.5]
            if len(pieces) >= 4 and len(pieces) == len(g["seeds"]):  # a bar of steps: what stands over or under the start of a piece names it
                close = close or small and gy <= 58 and (any(abs(b[0] - q[0]) < 7 for q in pieces) or abs(b[2] - g["core"][2]) < 7)
            close = near_it or close and not talk(b)
            if close and not inside:
                u = union([g["box"], b])
                close = "frame" not in g and not any(overlap(u, t) > 1 for t in tables) and not any(k not in g["cards"] and overlap(u, bb(k)) > 1 and not within(g["box"], bb(k), 2) for k in cards)
            if inside or close:
                labels += ln
        # an axis title stands under or beside the marks of its axis
        marks = [lbox([r]) for r in labels if len(r.text.strip()) <= 8 and not (g["core"][0] <= r.cx <= g["core"][2] and g["core"][1] <= r.cy <= g["core"][3])]
        if marks:
            wide = union([g["core"]] + marks)
            for ln, b in zip(loose, lb):
                if ln[0] in labels or talk(b) or len(ln) > 2 or max(r.fs for r in ln) > 13.6 or len("".join(r.text for r in ln).strip()) > 18:
                    continue
                gx, gy = gaps(b, wide)
                near = gx == 0 and 0 <= b[1] - wide[3] <= 11 and b[3] < page.foot - 2 or gy == 0 and gx <= 6
                u = union([g["box"], b])
                if near and "frame" not in g and not any(overlap(u, t) > 1 for t in tables) and not any(k not in g["cards"] and overlap(u, bb(k)) > 1 and not within(g["box"], bb(k), 2) for k in cards):
                    labels += ln
        # names in one column stand beside their rows together
        named = [b for ln, b in zip(loose, lb) if ln[0] in labels and gaps(b, g["core"])[0] > 0 and gaps(b, g["core"])[1] == 0]
        for ln, b in zip(loose, lb):
            gx, gy = gaps(b, g["core"])
            if ln[0] in labels or gy > 0 or not 0 < gx <= 110 or len(text(ln)) > 24 or max(r.fs for r in ln) > 15.5 or talk(b):
                continue
            u = union([g["box"], b])
            if any(abs(o[0] - b[0]) < 3 and abs((o[3] - o[1]) - (b[3] - b[1])) < 2.5 for o in named) and "frame" not in g and not any(overlap(u, t) > 1 for t in tables) and not any(k not in g["cards"] and overlap(u, bb(k)) > 1 and not within(g["box"], bb(k), 2) for k in cards):
                labels += ln
        labels += heads(g, loose, lb, labels, cards, tables)
        labels += rows_beside(page, g, loose, lb, labels, cards, tables)
        labels += [r for r in page.free(seen=True) if "seen" in r.tags and center_in(r, g["box"], 2)]
        g["runs"] = labels
        if labels:
            g["box"] = union([g["box"]] + [(r.x0, r.y0, r.x1, r.y1) for r in labels])
    groups = [g for g in groups if g["cards"] or g["runs"] or not any(overlap(g["box"], bb(c)) > 0.7 * area(g["box"]) for c in code)]
    return [g for g in groups if not remains(page, g)]


def given(page, groups, boxes):
    """The figures whose bounds an eye gave (read/figures.fix.tsv): all that stands in such a box is one drawing."""
    out = [g for g in groups if not any(overlap(g["box"], b) > 0.3 * area(g["box"]) for b in boxes)]
    for b in boxes:
        cards = [c for c in page.cards if c.role in ("", "grid") and within(bb(c), b, 2)]
        runs = [r for r in page.free(seen=True) if center_in(r, b)]
        if not runs and not any(within(bb(q), b, 2) for q in page.shapes):
            raise SystemExit(f"figures.fix.tsv: page {page.n} has nothing in {b}")
        out.append({"box": b, "core": b, "cards": cards, "seeds": [], "runs": runs})
    return out


def heads(g, loose, lb, labels, cards, tables):
    """Names in one row over or under a drawing of several parts: each stands at its part, so they stay in the drawing. A lone
    name counts when it stands well inside, away from where the text of the page begins."""
    x0, y0, x1, y1 = g["core"]
    if "frame" in g or x1 - x0 < 300:
        return []
    short = [(ln, b) for ln, b in zip(loose, lb) if ln[0] not in labels and x0 - 12 <= b[0] and b[2] <= x1 + 12 and b[0] > 96 and b[2] - b[0] < 0.45 * (x1 - x0)
             and max(r.fs for r in ln) <= 16.5 and (0 <= y0 - b[3] <= 46 or 0 <= b[1] - y1 <= 46)]
    out = []
    for ln, b in short:
        row = [o for _, o in short if abs(o[3] - b[3]) < 11]
        far = max(y0 - b[3], b[1] - y1)
        if len(row) < 2 and (far > 38 or b[0] < 160 or abs((b[0] + b[2]) / 2 - (x0 + x1) / 2) < 0.14 * (x1 - x0)):
            continue
        u = union([g["core"], b])
        if any(overlap(u, t) > 1 for t in tables) or any(k not in g["cards"] and overlap(u, bb(k)) > 1 and not within(g["box"], bb(k), 2) for k in cards):
            continue
        if any(o is not b and o not in [v for _, v in short] and overlap(u, o) > 0.5 * area(o) and other[0] not in labels for other, o in zip(loose, lb)):
            continue  # other text stands between
        out += ln
    return out


def blocked(u, g, cards, tables, page, also=()):
    """Does something that is no part of the drawing lie in the box u?"""
    if any(overlap(u, t) > 1 for t in tables):
        return True
    for k in cards:
        if k not in g["cards"] and k not in also and overlap(u, bb(k)) > 1 and not within(g["box"], bb(k), 2) and page.free(bb(k)):
            return True
    return False


def canvas(page, groups, cards, tables):
    """Pieces of one drawing that do not touch (circles, bars, points): with nothing but short labels between them they
    are one drawing, and keep their places."""
    lines = [(lbox(ln), ln) for ln in split_lines(page.free(), maxgap=1.1)]
    prose = [b for b, ln in lines if len(text(ln)) > 26 or max(r.fs for r in ln) > 17]
    again = True
    while again:
        again = False
        for i, g in enumerate(groups):
            for h in groups[i + 1:]:
                if "frame" in g or "frame" in h or max(gaps(g["box"], h["box"])) > 210:
                    continue
                u = union([g["box"], h["box"]])
                if blocked(u, g, cards, tables, page, also=h["cards"]) or any(overlap(u, b) > 2 for b in prose):
                    continue
                inside = [c for c in cards if c not in g["cards"] and c not in h["cards"] and within(bb(c), u, 1)]
                g["box"] = u; g["core"] = union([g["core"], h["core"]]); g["cards"] += [c for c in h["cards"] + inside if c not in g["cards"]]
                g["seeds"] += h["seeds"]; g["parts"] = g.get("parts", [g["core"]])
                groups.remove(h); again = True
                break
            if again: break


def around(page, g, tables):
    """A drawing that reaches around a table falls into its parts: what touches stays together, and a box of prose that
    only touches the drawing stands on its own."""
    held = [t for t in tables if overlap(g["box"], t) > 0.5 * area(t)]
    if not held:
        return [g]
    inner = lambda c: any(within(q, bb(c), 0) and not thin for q, thin in g["seeds"])
    prose = [c for c in g["cards"] if sum(len(r.text.strip()) for r in page.free(bb(c))) >= 30 and not inner(c)]
    for loose in ((), prose):
        parts = [(q, thin, None) for q, thin in g["seeds"]] + [(bb(c), False, c) for c in g["cards"] if c not in loose]
        for dist in (8, 4, 1.5):
            sets, left = [], list(parts)
            while left:
                more, grown = [left.pop()], True
                while grown:
                    grown = False
                    for p in list(left):
                        if any(max(gaps(p[0], o[0])) <= dist for o in more):
                            more.append(p); left.remove(p); grown = True
                sets.append(more)
            boxes = [union(q for q, _, _ in s) for s in sets]
            if any(overlap(b, t) > 0.1 * area(t) for b in boxes for t in held):
                continue
            out = [{"box": b, "core": b, "cards": [c for _, _, c in s if c is not None], "seeds": [(q, thin) for q, thin, _ in s]} for s, b in zip(sets, boxes)]
            return [h for h in out if h["cards"] or max(h["box"][2] - h["box"][0], h["box"][3] - h["box"][1]) > 9]
    return [g]


def rows_beside(page, g, loose, lb, labels, cards, tables):
    """Names and numbers that stand in rows beside the bars of a drawing, with the heads over their columns."""
    if "frame" in g:
        return []
    bars = [q for q, thin in g["seeds"] if q[2] - q[0] >= 5 and 4 <= q[3] - q[1] <= 40]
    mid = sorted({round((q[1] + q[3]) / 2) for q in bars})
    if len(mid) < 3:
        return []
    out, box = [], g["box"]
    free = [(b, ln) for b, ln in zip(lb, loose) if ln[0] not in labels and len(text(ln)) <= 24]
    cols = []
    for b, ln in sorted(free, key=lambda t: t[0][0]):
        for col in cols:
            if abs(col[0][0][0] - b[0]) < 4 or abs(col[0][0][2] - b[2]) < 3:
                col.append((b, ln)); break
        else:
            cols.append([(b, ln)])
    long = [b for b, ln in zip(lb, loose) if ln[0] not in labels and len(text(ln)) > 24]
    for col in cols:
        if any(abs(o[0] - b[0]) < 4 and max(o[1] - b[3], b[1] - o[3]) < 1.2 * (b[3] - b[1]) for o in long for b, _ in col):
            continue  # the short lines of a text beside the drawing
        hit = {min(mid, key=lambda m: abs(m - (b[1] + b[3]) / 2)) for b, _ in col if min(abs(m - (b[1] + b[3]) / 2) for m in mid) <= 5}
        if len(hit) < 0.6 * len(mid) or len(hit) < 3:
            continue
        rows = [(b, ln) for b, ln in col if box[1] - 24 <= b[1] and b[3] <= box[3] + 12]
        u = union([box] + [b for b, _ in rows])
        if blocked(u, g, cards, tables, page):
            continue
        for b, ln in rows: out += ln
        box = u
    if out:  # heads of the columns
        top = min(q[1] for q in bars)
        for b, ln in free:
            if ln[0] not in out and 0 <= top - b[3] <= 22 and b[0] >= box[0] - 3 and b[2] <= box[2] + 60:
                out += ln
    return out


FLAT = re.compile(r"(?=.*[0-9A-Za-zΑ-Ωα-ω])[0-9A-PR-Za-fh-ik-or-xzΑ-Ωαδεικλνοπστυω=+−×÷·.%°\s-]+")  # no letter with a tail


TAILED = re.compile(r"[gjpqyQ()\[\]{},;|/@]")


def page_tight(page):
    """Some decks give the foot of the letters as the foot of a line, others the foot of the face: figures tell them apart."""
    if not hasattr(page, "tight"):
        gap = [(float(r.y1) - float(r.tags["ink"][3])) / r.fs for r in page.runs if "ink" in r.tags and "seen" not in r.tags and FLAT.fullmatch(clean(r.text).strip() or "-")]
        page.tight = len(gap) > 1 and sorted(gap)[len(gap) // 2] < 0.05
    return page.tight


def draw(page, box, runs, avoid=(), again=True):
    """The SVG of one region: shapes from the picture, labels as text."""
    s = page.s
    pad = 1.5
    X0, Y0 = max(0, int((box[0] - pad) * s)), max(0, int((box[1] - pad) * s))
    X1, Y1 = min(page.lab.shape[1], int((box[2] + pad) * s) + 1), min(page.lab.shape[0], int((box[3] + pad) * s) + 1)
    items = sh.shapes(page.lab, page.colors, (X0, Y0, X1, Y1), least=max(3, round(0.42 * s * s)), eps=1.1 if page.jpeg else 0.8, smooth=page.jpeg, holes=True)
    ground = set()
    for i, (_fa, k, kind, (x, y, w, h), _a) in enumerate(items):
        if w >= X1 - X0 - 2 and h >= Y1 - Y0 - 2 and tuple(int(v) for v in page.colors[k]) == page.ground:
            ground.add(i)
        break
    for i, (_fa, k, kind, (x, y, w, h), _a) in enumerate(items):
        b = ((X0 + x) / s, (Y0 + y) / s, (X0 + x + w) / s, (Y0 + y + h) / s)
        if any(within(b, a, 2) or overlap(b, a) > 0.6 * area(b) for a in avoid):
            ground.add(i)
    if avoid and again:  # what the page shows elsewhere leaves a hole: the drawing is as large as what is left
        left = [((X0 + x) / s, (Y0 + y) / s, (X0 + x + w) / s, (Y0 + y + h) / s) for i, (_fa, _k, _kind, (x, y, w, h), _a) in enumerate(items) if i not in ground]
        left += [(r.x0, r.y0, r.x1, r.y1) for r in runs]
        if left:
            u = union(left)
            u = (max(u[0], box[0]), max(u[1], box[1]), min(u[2], box[2]), min(u[3], box[3]))
            if 0 < area(u) < 0.85 * area(box):
                return draw(page, u, runs, avoid, again=False)
    el = sh.svg(items, page.colors, skip=ground)
    tx = []
    for r in sorted(runs, key=lambda r: (round(r.y0), r.x0)):
        t = clean(r.text).strip()
        if r.tags.get("seen"):  # a label read from the picture: set on its baseline, sideways where the picture has it so
            c, size = pk.hexc(r.color), r.fs * s
            along = (r.y1 - r.y0 if r.tags["side"] else r.x1 - r.x0) * s
            at = (r.tags["base"] * s - X0, r.y1 * s - Y0) if r.tags["side"] else (r.x0 * s - X0, r.tags["base"] * s - Y0)
            attr = f'x="{at[0]:.0f}" y="{at[1]:.0f}" font-size="{size:.0f}"'
            if len(t) > 1: attr += f' textLength="{along:.0f}" lengthAdjust="spacingAndGlyphs"'
            if r.tags["side"]: attr += f' transform="rotate(-90 {at[0]:.0f} {at[1]:.0f})"'
            if r.bold: attr += ' font-weight="600"'
            if c != "#1c2629": attr += f' fill="{c}"'
            tx.append(f"<text {attr}>{esc(t)}</text>")
            continue
        left = r.tags["ink"][0] - 0.05 * r.fs if r.text[:1].isspace() and "ink" in r.tags else r.x0
        foot = r.y1 - 0.125 * r.fs
        if "ink" in r.tags and (page_tight(page) or FLAT.fullmatch(t)):
            foot = float(r.tags["ink"][3]) - (0.007 if FLAT.fullmatch(t) else 0.18 if TAILED.search(t) else 0.144) * r.fs
        w = (r.x1 - left) * s
        size = r.fs * s
        attr = f'x="{(left * s - X0):.0f}" y="{(foot * s - Y0):.0f}" font-size="{size:.0f}"'
        if len(t) > 1: attr += f' textLength="{w:.0f}" lengthAdjust="spacingAndGlyphs"'
        if r.bold: attr += ' font-weight="600"'
        c = pk.hexc(r.color)
        if c != "#1c2629": attr += f' fill="{c}"'
        tx.append(f"<text {attr}>{esc(t)}</text>")
    W, H = X1 - X0, Y1 - Y0
    return (f'<svg viewBox="0 0 {W} {H}" style="--w:{W / s:.0f}" role="img" aria-label="@@ALT@@">'
            f'{el}<g class="tx">{"".join(tx)}</g></svg>', (X0 / s, Y0 / s, X1 / s, Y1 / s), len(items))
