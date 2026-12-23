"""A slide page as HTML: finds the blocks, arranges them the way the slide does, and accounts for every text run."""
from __future__ import annotations

import hashlib
import html
import inspect
import os
import pickle
import re
import zlib
from pathlib import Path

import numpy as np

import figure as fg
import labels
import ocr
import pagekit as pk
import shapes
import textkit
from layout import (BULLET, CIRCLED, KEEPS_BLANK, PLAIN_CODE, one_word, seam, mono, Block, Page, area, bb, center_in, clean, gaps, lbox, light, overlap, paragraphs, paras_html, span_html,
                    split_lines, tone, union, within)

PHOTO = 900  # more shapes than this in one region: a photo or a rendered scene, not a drawing


def text_block(page, runs, right):
    runs = page.take(runs)
    ps = paragraphs(runs, right, ground=runs[0].bg)
    b = union((r.x0, r.y0, r.x1, r.y1) for r in runs)
    return Block("text", *b, html=paras_html(ps), runs=runs)


def one_formula(page, c):
    """Is the text of the box one line in its middle? 2: with room at both sides and a sign of a formula, 1: a large line."""
    rr = page.free(bb(c), 1)
    if not rr or max(r.fs for r in rr) < 14:
        return 0
    lines = split_lines(rr)
    if len(lines) != 1:
        return 0
    a, b = lbox(lines[0])[0] - c.x0, c.x1 - lbox(lines[0])[2]
    text = "".join(r.text for r in lines[0])
    if min(a, b) > 0.1 * c.w and abs(a - b) < 0.05 * c.w and re.search("[=←≤≥≈∝]", text) and len(re.findall("[가-힣]", text)) < 0.4 * len(re.sub(r"\s", "", text)) and not re.search(r"\b(?:def|import|print|python)\b", text):
        return 2
    return int(max(r.fs for r in rr) >= 17.5 and abs(a - b) < 0.16 * c.w)


def flow(page, box, runs, cards, tables, figs, pad=8, ground=(255, 255, 255)):
    """Blocks of a region: its tables, figures and boxes, and the text between them."""
    out = []
    mine = [c for c in cards if within(bb(c), box, 1.5) and c.role in ("", "grid") and not getattr(c, "done", False)]
    mine = [c for c in mine if not any(c in g["cards"] for g in figs) and not any(within(bb(c), t["box"], 2.2) for t in tables)]
    outer = [c for c in mine if not any(o is not c and within(bb(c), bb(o), 1.0) and area(bb(o)) > area(bb(c)) for o in mine)]
    held = lambda b: any(within(b, bb(c), 2) and area(bb(c)) > 1.02 * area(b) for c in outer)  # what lies in a box is placed there
    for t in tables:
        if t.get("done") or not within(t["box"], box, 2) or held(t["box"]):
            continue
        t["done"] = True
        if len(t["xs"]) == 1:
            page.text_columns(t)
        h, w = page.table_html(t)
        out.append(Block("table", *t["box"], html=h, data={"w": w}))
    for g in figs:
        if g.get("done") or not within(g["box"], box, 6) or held(g["box"]):
            continue
        g["done"] = True
        page.take(g["runs"])
        frame = bb(g["frame"]) if "frame" in g else None
        others = [t["box"] for t in page.tables if not (frame and within(t["box"], frame, 2))]
        others += [bb(c) for c in page.cards if c not in g["cards"] and c.role in ("", "lede", "terms") and not within(g["box"], bb(c), 2) and not (frame and within(bb(c), frame, 2)) and page.free(bb(c))]
        svg, b, n = fg.draw(page, g["box"], g["runs"], avoid=[o for o in others if overlap(o, g["box"]) > 0])
        out.append(Block("fig", *g["box"], html=svg, runs=g["runs"], data={"n": n, "box": b}))
        page.figs.append(out[-1])
    # boxes of one size (or width, when they are low) and color are written alike: a choice whose words fill its box is no formula, a short text among others no program
    kinds = {}
    for c in outer:
        rr = page.free(bb(c), 1)
        code = bool(rr) and page.is_code(rr, c)
        said = ["".join(clean(r.text) for r in ln).strip() for ln in split_lines(rr)]
        kinds[id(c)] = (one_formula(page, c), code, code and (len(said) >= 3 or all(PLAIN_CODE.search(s) for s in said)), bool(rr))
    alike = lambda c: [kinds[id(o)] for o in outer if abs(o.w - c.w) < 2.5 and (abs(o.h - c.h) < 2.5 or c.h < 90 and o.h < 90) and o.fill == c.fill and kinds[id(o)][3]]
    formula = lambda c: kinds[id(c)][0] == 2 or all(k[0] for k in alike(c))
    program = lambda c: kinds[id(c)][2] or kinds[id(c)][1] and 2 * sum(k[1] for k in alike(c)) >= len(alike(c))
    for c in outer:
        c.done = True
        rr = page.free(bb(c), 1)
        inner_t = [t for t in tables if not t.get("done") and within(t["box"], bb(c), 2)]
        inner_f = [g for g in figs if not g.get("done") and within(g["box"], bb(c), 6)]
        inner_c = [k for k in mine if k is not c and within(bb(k), bb(c), 1.0)]
        if not rr and not inner_t and not inner_f:
            continue
        dark = c.fill and light(c.fill) < 140
        if rr and not inner_t and not inner_f and not inner_c:  # a program with notes beside it, in one box
            code = [r for r in rr if mono(r) is True]
            letters = lambda rs: sum(len(r.text.strip()) for r in rs)
            if letters(code) >= 60 and len(split_lines(code)) >= 4:
                size = float(np.median([r.fs for r in code]))
                notes = [r for r in rr if abs(r.fs - size) > 0.6 and not CIRCLED.match(r.text.strip()) and mono(r) is not True]
                body = [r for r in rr if r not in notes]
                if letters(notes) >= 12 and letters(code) >= 0.6 * letters(body) and min(r.x0 for r in notes) > min(r.x0 for r in code) + 60:
                    out.append(Block("code", c.x0, c.y0, max(r.x1 for r in body if not CIRCLED.match(r.text.strip())), c.y1, html=page.code_html(page.take(body)), data={"card": True}))
                    out += columns_of(page, notes, c.x1 - pad)
                    continue
        if rr and not inner_t and not inner_f and not inner_c and program(c) and not (kinds[id(c)][0] == 2 and formula(c)):
            out.append(Block("code", *bb(c), html=page.code_html(page.take(rr)), data={"card": True}))
            continue
        if inner_t or inner_f or inner_c:
            sub = flow(page, bb(c), rr, inner_c, inner_t, inner_f, ground=c.fill or ground)
            inner = arrange(sub, bb(c))
        else:
            if kinds[id(c)][0] and formula(c):
                out.append(Block("formula", *bb(c), html=span_html(split_lines(page.take(rr))[0], base_bold=True, ground=c.fill or ground), data={"cls": cls_of(page, c)}))
                continue
            inset = min(r.x0 for r in rr) - c.x0  # the lines turn as far from the right edge as they start from the left one
            sub = columns_of(page, rr, max(c.x1 - min(max(pad, inset), 24), min(c.x1 - pad, max(lbox(ln)[2] for ln in split_lines(rr)))))
            if len(sub) == 1 and sub[0].kind == "code" and not dark:
                out.append(Block("code", *bb(c), html=sub[0].html, data={"card": True}))
                continue
            inner = arrange(sub, bb(c))
        out.append(Block("card", *bb(c), html=inner, data={"cls": cls_of(page, c), "dark": dark}))
    rest = page.free(box) if box else page.free()
    out += columns_of(page, rest, min(box[2], edge(page)), solid=[bb(b) for b in out])
    for f in [b for b in out if b.kind == "fig"]:  # a short line right under a figure, no wider than it, is its caption
        for t in sorted((b for b in out if b.kind == "text"), key=lambda b: b.y0):
            if f.x0 - 8 <= t.x0 and t.x1 <= f.x1 + 8 and -1 <= t.y0 - f.y1 <= 14 and t.y1 - t.y0 < 34 and not any(o not in (f, t) and overlap((f.x0, f.y0, f.x1, t.y1), bb(o)) > 4 for o in out):
                f.data["said"] = f.data.get("said", "") + t.html
                f.y1 = t.y1; f.x0 = min(f.x0, t.x0); f.x1 = max(f.x1, t.x1); out.remove(t)
    codes = sorted((b for b in out if b.kind == "code"), key=lambda b: b.y0)
    for a, b in zip(codes, codes[1:]):
        if b.x0 >= a.x0 - 1 and b.x1 <= a.x1 + 6 and -2 <= b.y0 - a.y1 <= 9 and not b.data.get("card"):
            b.html = a.html + "\n" + b.html; b.x0, b.y0, b.x1 = a.x0, a.y0, max(a.x1, b.x1); out.remove(a)
    return out


def edge(page):
    """Where the lines of loose text turn: at the right end of the boxes and tables of the page."""
    ends = [c.x1 for c in page.cards if c.w > 120] + [t["box"][2] for t in page.tables]
    return max([v for v in ends if v < 936] + [900]) + 1


def cls_of(page, c):
    k = Page.highlight(c.fill)
    if c.border and not k: k = "w"
    elif c.border: k += " bd"
    a = " a" if c.accent else ""
    return (k + a).strip()


def columns_of(page, runs, right, solid=()):
    """Paragraph blocks of loose text: lines that start at one x and follow each other are one block."""
    runs = [r for r in runs if id(r) not in page.done]
    if not runs:
        return []
    lines = [(lbox(ln), ln) for ln in split_lines(runs, maxgap=1.6)]
    lines.sort(key=lambda t: (t[0][1], t[0][0]))
    groups = []
    for b, ln in lines:
        fs = max(r.fs for r in ln)
        best = None
        for g in groups:
            gb = g["box"]
            lead = b[1] - gb[3]
            same_row = abs(b[1] - g["last"][1]) < 0.5 * fs
            if same_row or lead > 1.9 * fs or lead < -0.6 * fs:
                continue
            if abs(b[0] - gb[0]) < 3.4 * fs and min(b[2], gb[2]) > max(b[0], gb[0]) or abs(b[0] - gb[0]) < 4:
                u = union([gb, b])
                if any(overlap(u, s) > 2 for s in solid):
                    continue
                if any(o is not g and overlap(u, o["box"]) > 1 for o in groups):
                    continue
                if best is None or lead < best[0]:
                    best = (lead, g)
        if best:
            g = best[1]; g["runs"] += ln; g["box"] = union([g["box"], b]); g["last"] = b
        else:
            groups.append({"box": b, "runs": list(ln), "last": b})
    out = []
    for g in groups:
        rr = g["runs"]
        if page.is_code(rr) and len(split_lines(rr)) >= 2 and all(r.fs <= 13 for r in rr) and all(r.stem < 0.075 for r in rr):
            out.append(Block("code", *g["box"], html=page.code_html(page.take(rr))))
            continue
        limit = min([right] + [s[0] - 6 for s in solid if s[0] > g["box"][0] + 20 and min(s[3], g["box"][3]) > max(s[1], g["box"][1])])
        out.append(text_block(page, rr, max(limit, g["box"][2])))
    return out


# ------------------------------------------------------------------ arrangement
def arrange(blocks, box):
    """HTML of blocks in the slide's arrangement: columns where a blank runs from top to bottom, else rows."""
    if not blocks:
        return ""
    if len(blocks) == 1:
        return render(blocks[0])
    for axis in ((1, 0) if rows_first(blocks) else (0, 1)):
        need = 4.5 if axis == 0 else 0.5
        parts = split(blocks, axis, need)
        if len(parts) > 1:
            if axis == 1:
                return "".join(arrange(p, box) for p in parts)
            ws = [max(b.x1 for b in p) - min(b.x0 for b in p) for p in parts]
            total = sum(ws)
            wordy = [any(b.kind in ("text", "card") and len(re.sub(r"<[^>]+>", "", b.html)) > 24 for b in p) for p in parts]  # words need more room than on the slide
            fr = " ".join(f"{max(w, (0.18 if t else 0.08) * total) / total * 100:.0f}fr" for w, t in zip(ws, wordy))
            return f'<div class="cols" style="--c:{fr}">' + "".join(f"<div>{arrange(p, box)}</div>" for p in parts) + "</div>"
    blocks = sorted(blocks, key=lambda b: (round(b.y0 / 6), b.x0))
    return "".join(render(b) for b in blocks)


def rows_first(blocks):
    """A row of boxes with one top and bottom stays together: cut above or below it before cutting columns, when a column
    cut would leave some of its boxes alone and others under something else."""
    cols = split(blocks, 0, 4.5)
    if len(cols) < 2 or len(split(blocks, 1, 0.5)) < 2:
        return False
    for b in blocks:
        row = [o for o in blocks if o.kind == b.kind and abs(o.y0 - b.y0) < 2 and abs(o.y1 - b.y1) < 2]
        if len(row) >= 2:
            alone = [sum(1 for o in p if o not in row) for p in cols if any(o in row for o in p)]
            if len(alone) >= 2 and min(alone) == 0 and max(alone) > 0:
                return True
    return False


def split(blocks, axis, need):
    lo = (lambda b: b.x0) if axis == 0 else (lambda b: b.y0)
    hi = (lambda b: b.x1) if axis == 0 else (lambda b: b.y1)
    parts, end = [], None
    for b in sorted(blocks, key=lo):
        if end is None or lo(b) - end >= need:
            parts.append([b]); end = hi(b)
        else:
            parts[-1].append(b); end = max(end, hi(b))
    return parts


def render(b):
    if b.kind == "text": return b.html
    if b.kind == "table": return f'<div class="tb">{b.html}</div>'
    if b.kind == "fig": return f'<figure>{b.html}</figure>' + b.data.get("said", "")
    if b.kind == "code": return f"<pre>{b.html}</pre>"
    if b.kind == "formula": return f'<p class="fx {b.data["cls"]}">{b.html}</p>'
    if b.kind == "card":
        c = b.data["cls"]
        return f'<div class="card{" " + c if c else ""}">{b.html}</div>'
    raise ValueError(b.kind)


# ------------------------------------------------------------------ page
def read(pdf, n, base, jpeg, name=""):
    """The page with its runs and shapes. With REDRAW_CACHE=<folder> it is kept there: reading a page takes thirty times as long as
    arranging it. A kept page is read again when the code that reads pages, the file or a label put right by hand has changed."""
    keep = os.environ.get("REDRAW_CACHE")
    if not keep or not name:
        return Page(pdf, n, base=base, jpeg=jpeg)
    code = "".join(inspect.getsource(m) for m in (pk, textkit, ocr, labels, shapes, Page.__init__))
    said = repr((code, name, n, jpeg, [tuple(map(int, c)) for c in base], sorted(labels.HAND.items()), pk.STORED.get(n)))
    f = Path(keep) / name.split(" ")[0] / f"{n}-{hashlib.sha256(said.encode()).hexdigest()[:20]}.pkl"
    if f.exists():
        page, used = pickle.loads(zlib.decompress(f.read_bytes()))
        labels.USED |= used
        return page
    page = Page(pdf, n, base=base, jpeg=jpeg)
    f.parent.mkdir(parents=True, exist_ok=True)
    part = f.with_suffix(f".{os.getpid()}")
    part.write_bytes(zlib.compress(pickle.dumps((page, set(labels.USED)), protocol=5), 1))
    part.replace(f)
    return page


def compose(pdf, n, serif=False, jpeg=False, base=(), blanks=True, name="", bounds=()):
    KEEPS_BLANK[0] = blanks
    page = read(pdf, n, base, jpeg, name)
    fg.by_place(page)
    fg.commas(page)
    fg.axis_numbers(page)
    page.find_cards(); page.find_tables(); page.set_weight(serif); page.find_marks(); page.drop_crumbs()
    page.find_head()
    h = page.head
    figs = []
    if h["kind"] == "slide":
        figs = fg.find(page)
        if bounds:
            figs = fg.given(page, figs, bounds)
    elif h["kind"] == "section":  # a small map of the day beside the number, no decoration
        number = [r for r in page.free() if r.fs >= 60]
        page.used |= {q.i for q in page.shapes for r in number if overlap(bb(q), (r.x0, r.y0, r.x1, r.y1 + 4)) > 0.3 * area(bb(q))}
        page.done |= {id(r) for r in number}
        figs = [g for g in fg.find(page) if g["runs"] and len(g["seeds"]) + len(g["cards"]) >= 5 and not any(len(r.text) > 24 and "seen" not in r.tags for r in g["runs"])]
    box = (0, 0, 960, 540)
    if h["kind"] in ("cover", "section"):
        if h["kind"] == "section":
            page.done -= {id(r) for r in number}
        body = opening(page, figs)
    else:
        blocks = flow(page, box, page.free(), page.cards, page.tables, figs)
        body = arrange(blocks, box)
        page.blocks = blocks
    left = [r.text for r in page.runs if id(r) not in page.done]
    return page, h, body, left


def figures(page):
    """The figure blocks of a composed page, at any depth."""
    return page.figs


def opening(page, figs=()):
    """Cover and section pages: the number, the title and the goals, without the decoration."""
    inner = []
    for g in figs:
        page.take(g["runs"])
        svg, b, n = fg.draw(page, g["box"], g["runs"])
        page.figs.append(Block("fig", *g["box"], html=svg, runs=g["runs"], data={"n": n, "box": b}))
        inner.append((g["box"][1], g["box"][0], f"<figure>{svg}</figure>"))
    for r in page.runs:
        if "seen" in r.tags:
            page.done.add(id(r))  # letters in a photo
    cards = [c for c in page.cards if page.free(bb(c)) and c.h > 40]
    for c in cards:
        rr = page.take(page.free(bb(c)))
        inner.append((c.y0, c.x0, f'<div class="card w">{paras_html(paragraphs(rr, c.x1 - 8))}</div>'))
    number = [r for r in page.free() if r.fs >= 60]
    for ln in split_lines(number, maxgap=1) + split_lines([r for r in page.free() if r.fs < 60], maxgap=3):
        page.take(ln)
        fs = max(r.fs for r in ln); b = lbox(ln)
        teal = all(tone(r.color, r.bg) == "t" for r in ln)
        cls = "no" if fs >= 90 else "t1" if fs >= 40 else "t2" if fs >= 24 else "k" if teal else ""
        if fs >= 90 and page.n <= 2: cls = "t1 k"
        last = inner[-1] if inner else None
        if not cls and last and last[2].startswith("<p>") and abs(b[0] - last[1]) < 2.5 and 0 < b[1] - last[0] < 1.75 * fs and getattr(page, "last_fs", 0) == fs and not BULLET.match(ln[0].text) and not (ln[0].bold and tone(ln[0].color, ln[0].bg) == "t"):
            before = re.sub(r"<[^>]+>", "", last[2])
            glue = " " if KEEPS_BLANK[0] and page.last_blank else "" if KEEPS_BLANK[0] and one_word(html.unescape(before), "".join(r.text for r in ln)) else seam(html.unescape(before), "".join(r.text for r in ln))
            inner[-1] = (b[1], last[1], last[2][:-4] + glue + span_html(ln) + "</p>")
        else:
            text = span_html(ln, base_bold=True, plain_tone="t")
            if cls == "no": text = re.sub(r"</?[bi][^>]*>", "", text)  # the bar behind the big number spoils the measure of its color
            inner.append((b[1], b[0], f'<p class="{cls}">{text}</p>' if cls else f"<p>{span_html(ln)}</p>"))
        page.last_fs, page.last_blank = fs, ln[-1].text[-1:].isspace()
    inner.sort()
    big = [t for t in inner if 'class="no"' in t[2]]
    if big:  # the number of the session stands at the left, the rest beside it
        x = big[0][1]
        left = [t[2] for t in inner if t[1] < x + 150 and t[0] < big[0][0] + 160]
        right = [t[2] for t in inner if t[2] not in left]
        return f'<div class="cols" style="--c:22fr 78fr"><div>{"".join(left)}</div><div>{"".join(right)}</div></div>'
    return "".join(h for *_, h in inner)


def page_html(h, body, alt):
    out = []
    if h["note"]: out.append(f'<p class="note">{h["note"]}</p>')
    if h["title"]:
        out.append(f'<h3><span>{h["title"]}</span>' + (f' <small>{h["tag"]}</small>' if h["tag"] else "") + "</h3>")
    if h["lede"]: out.append(f'<p class="lede">{h["lede"]}</p>')
    out.append(body.replace("@@ALT@@", html.escape(alt, quote=True)))
    if h["terms"]: out.append(f'<dl>{h["terms"]}</dl>')
    if h["src"]: out.append(f'<p class="src">{h["src"]}</p>')
    return "".join(out)
