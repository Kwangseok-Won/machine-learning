"""Draw the pages of a text-only deck again: tables, cards, code and terms as HTML, figures as SVG, nothing as a picture.

Run from this folder with an environment that has numpy, opencv-python-headless and pypdfium2 (README.md):
    python -X utf8 redraw.py <deck id> [...]      one or more decks of ../data/<id>.json that are "text_only"
    python -X utf8 redraw.py --all
    python -X utf8 redraw.py <deck id> --pages 7,9-12 --look <dir>   a page beside its original, for the eye
Writes ../redrawn/<id>.json: {"id", "sha256" (of the PDF), "pages": [{"n", "kind", "html", "figs", "photo"}]}.
Every run stops when a text run of a page has no place in its HTML, so nothing of the slide's text can get lost."""
from __future__ import annotations

import argparse
import hashlib
import html
import json
import os
import re
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from pathlib import Path

import numpy as np
import pypdfium2 as pdfium
import pypdfium2.raw as c

import compose as cp
import labels
import layout
import pagekit as pk

HERE = Path(__file__).resolve().parent
DECKS = HERE.parent
DATA, OUT = DECKS / "data", DECKS / "redrawn"
sys.path.insert(0, str(DECKS.parent / "robotics" / "course-index"))

# The colors all these decks share: they steady the reading of pages stored as JPEG.
BASE = [np.array([int(v[i:i + 2], 16) for i in (0, 2, 4)]) for v in
        "ffffff fff5c7 eaf3f2 f2f5f4 1c2629 0e6b70 ffe066 56656a c9d4d2 5f6b6e d5e0de c96a12".split()]
# Decks whose body is a serif face: its bold is as thick as the plain sans of their tables.
SERIF = {"learn1", "learn2", "learn3", "learn4", "learn5", "field1", "field2", "field3", "field4", "slam12a", "slam12b", "slam3", "slam4", "navi"}
# Decks whose text layer drops the blank a line was turned at.
NO_BLANKS = {"learn1b", "learn1c", "learn1r", "learn2c", "slam4"}


# photos that are not drawn, because a person is in them: what stands in their place
LEFT_OUT = {("navi3", 137): "[사진. 사람이 함께 찍혀 있어 옮기지 않았습니다.]"}
# Two slides set their last box over the terms and the source line: what stands there, from the empty band on, in order.
ENDS = {
    ("learn3b", 90): '<div class="card t"><p class="big"><b class="t">막는 법</b></p><p>학습 곡선 숫자만 믿지 말고 학습한 동작을 직접 본다. 덤은 “원하는 결과”에 주는 것이 안전하다. '
                     '두 보상 모두 0.1 배율로 20만 걸음 학습했다.</p></div><dl><dt>덤</dt><dd>원래 보상에 얹은 추가 보상</dd></dl>'
                     '<p class="src">14차시 · 17.7 보상 해킹 · 교재 17.7절 · 예제 examples\\vol3\\17-reinforcement-learning\\b22_reward_hack.py</p>',
    ("learn3b", 112): '<div class="card t"><p class="big"><b class="t">공정성</b></p><p>MPPI는 모델을 알고 MuJoCo 상태를 통째로 본다. PPO는 관측 셋(cos, sin, 각속도)만 본다.</p></div>'
                      '<dl><dt>시험</dt><dd>학습에 안 쓴 seed로 20판 돌려 보는 일</dd><dt>올라선 시각</dt><dd>처음 10도 안에 들어온 시각</dd></dl>'
                      '<p class="src">15차시 · 17.9 학습하고 저장하고 시험하기 · 교재 17.9절 · 예제 examples\\vol3\\17-reinforcement-learning\\b26_train_save.py, b27_compare.py</p>',
}


def is_jpeg(page) -> bool:
    """The page picture is stored as a JPEG (pages with photos and fine charts)."""
    for obj in page.get_objects(filter=[c.FPDF_PAGEOBJ_IMAGE], max_depth=4):
        n = c.FPDFImageObj_GetImageFilterCount(obj.raw)
        for i in range(n):
            buf = b"\0" * 64
            import ctypes
            b = ctypes.create_string_buffer(64)
            c.FPDFImageObj_GetImageFilter(obj.raw, i, b, 64)
            if b.value == b"DCTDecode":
                return True
    return False


def pdf_path(record) -> Path:
    import gen_data
    deck = next(d for d in gen_data.DECKS if d["id"] == record["id"])
    return gen_data.deck_pdf(deck)


def vocabulary(but: set, volumes="manuscript-vol3") -> dict:
    """How often each word stands in the textbook (its third volume, or all) and in the decks whose text layer keeps its blanks."""
    import gen_data
    seen: dict = {}
    files = sorted(f for folder in gen_data.BOOK_DIR.glob(volumes) for f in folder.rglob("*.md"))
    if not files:
        raise SystemExit("redraw.py: the textbook is not here (BOOK_DIR): the seams of turned lines need its words")
    texts = [f.read_text(encoding="utf-8") for f in files]
    for line in "\n".join(texts).split("\n"):
        ws = line.split()
        layout.PAIRS.update((a, b) for a, b in zip(ws, ws[1:]) if re.search("[가-힣]", a + b))
    for f in DATA.glob("*.json"):
        if f.stem not in ("search", "covers") and f.stem not in but:
            texts += [p["text"] for p in json.loads(f.read_text(encoding="utf-8"))["pages"]]
    for text in texts:
        for w in re.findall(r"[가-힣A-Za-z0-9_.°%²³]+", text):
            seen[w.rstrip(".")] = seen.get(w.rstrip("."), 0) + 1
    return seen


def hyphens(page_html: str) -> str:
    """PDFium writes a hyphen at which a line was turned as U+0002: it becomes a hyphen again, and the word goes on behind it."""
    return re.sub(r"\x02((?:</[ib]>)?)(?: |<br>|</p><p>)?", r"-\1", page_html)


def words(text: str) -> str:
    return re.sub(r"\s+", "", html.unescape(re.sub(r"<[^>]+>", "", text)))


@lru_cache(maxsize=2)
def file_of(deck_id) -> str:
    """The deck and its file, for the pages that are kept between runs (compose.read)."""
    return f'{deck_id} {json.loads((DATA / f"{deck_id}.json").read_text(encoding="utf-8"))["sha256"]}'


@lru_cache(maxsize=2)
def stored_pages(deck_id) -> dict:
    f = DECKS / "read" / f"{deck_id}.json"
    return {p["n"]: p["runs"] for p in json.loads(f.read_text(encoding="utf-8"))["pages"]} if f.exists() else {}


@lru_cache(maxsize=2)
def pictures(deck_id) -> dict:
    """The pages of a deck that is drawn, with code in pictures: what snippets.py read of them. pydeck.py puts them together."""
    f = DECKS / "read" / f"{deck_id}.snips.json"
    return {p["n"]: p for p in json.loads(f.read_text(encoding="utf-8"))["pages"]} if f.exists() else {}


@lru_cache(maxsize=1)
def by_hand() -> dict:
    """{(deck, page): {label of a figure as it was read: right}}: ../read/labels.fix.tsv."""
    out: dict = {}
    for line in (DECKS / "read" / "labels.fix.tsv").read_text(encoding="utf-8").splitlines():
        if line and not line.startswith("#"):
            deck_id, n, read, right = line.split("\t")
            out.setdefault((deck_id, int(n)), {})[read] = right
    return out


@lru_cache(maxsize=1)
def bounds() -> dict:
    """{(deck, page): [box of a figure in points of the page]}: ../read/figures.fix.tsv."""
    out: dict = {}
    for line in (DECKS / "read" / "figures.fix.tsv").read_text(encoding="utf-8").splitlines():
        if line and not line.startswith("#"):
            deck_id, n, *box = line.split("\t")
            out.setdefault((deck_id, int(n)), []).append(tuple(float(v) for v in box))
    return out


@lru_cache(maxsize=1)
def page_rows() -> dict:
    """{(deck, page): [(part of the page's HTML, what stands there instead)]}: ../read/pages.fix.tsv."""
    out: dict = {}
    for line in (DECKS / "read" / "pages.fix.tsv").read_text(encoding="utf-8").splitlines():
        if line and not line.startswith("#"):
            deck_id, n, old, new = line.split("\t")
            out.setdefault((deck_id, int(n)), []).append((old, new.replace("\\n", "\n")))
    return out


def set_right(deck_id, n, page_html: str) -> str:
    """What an eye put right on a page: a figure in another place, a line that the slide set over another one. {{F2}} is its second figure."""
    figs: list = []

    def hide(m):
        figs.append(m[0])
        return f"{{{{F{len(figs)}}}}}"
    rows = page_rows().get((deck_id, n))
    if not rows:
        return page_html
    text = re.sub(r"<figure>.*?</figure>", hide, page_html, flags=re.S)
    for old, new in rows:
        if text.count(old) != 1:
            raise SystemExit(f"redraw.py: pages.fix.tsv: {deck_id} page {n} has {text.count(old)} times: {old[:80]}")
        text = text.replace(old, new)
    return re.sub(r"\{\{F(\d+)\}\}", lambda m: figs[int(m[1]) - 1], text)


def drawn(path, deck_id, n):
    """A page of such a deck."""
    import gen_data
    import pydeck
    if not layout.SEEN:
        layout.SEEN.update(vocabulary(set(), "manuscript*"))
    t0 = time.time()
    labels.HAND, labels.USED = by_hand().get((deck_id, n), {}), set()
    row, left = pydeck.compose(path, n, pictures(deck_id).get(n, {}))
    left += [f"labels.fix.tsv: {text}" for text in labels.HAND if text not in labels.USED]
    row["html"] = hyphens(row["html"])
    said = html.unescape(re.sub(r"<[^>]+>", " ", row["html"]))
    if gen_data.private_data(said):
        raise SystemExit(f"redraw.py: {deck_id} page {n} names a person or a contact: leave it out first ({deck_id}.hand.tsv)")
    return {k: row[k] for k in ("n", "kind", "html", "figs", "boxes", "photo", "gone") if k in row}, left, [], round(time.time() - t0, 1)


def one(job):
    path, deck_id, n = job
    if pictures(deck_id):
        return drawn(path, deck_id, n)
    pk.STORED = stored_pages(deck_id)
    labels.HAND, labels.USED = by_hand().get((deck_id, n), {}), set()
    if not layout.SEEN:
        layout.SEEN.update(vocabulary(NO_BLANKS))
    pdf = pdfium.PdfDocument(path)
    jpeg = is_jpeg(pdf[n - 1])
    t0 = time.time()
    page, head, body, left = cp.compose(pdf, n, serif=deck_id in SERIF, jpeg=jpeg, base=BASE, blanks=deck_id not in NO_BLANKS, name=file_of(deck_id),
                                      bounds=bounds().get((deck_id, n), ()))
    alt = re.sub(r"<[^>]+>", "", head["title"]) or f"{n}쪽"
    out = hyphens(cp.page_html(head, body, "그림: " + html.unescape(alt)))
    if (deck_id, n) in LEFT_OUT:
        out = re.sub(r"<figure>.*?</figure>", f'<p class="note">{LEFT_OUT[deck_id, n]}</p>', out, flags=re.S)
        page.figs.clear()
    if (deck_id, n) in ENDS:
        if not page.figs or page.figs[-1].y0 < 400:
            raise SystemExit(f"redraw.py: {deck_id} page {n}: the empty band before its end was not found")
        page.figs.pop()
        out = out[:out.rindex("<figure>")] + ENDS[deck_id, n]
    out = set_right(deck_id, n, out)
    have = words(out)
    lost = [r.text for r in page.runs if id(r) not in page.done]
    said = [(r.text, words(html.escape(r.text.replace("\x02", "-")))) for r in page.runs]
    missing = [text for text, w in said if w and w not in have and w not in (str(n), "용어")]
    missing += [f"labels.fix.tsv: {text}" for text in labels.HAND if text not in labels.USED]
    import gen_data
    if gen_data.private_data(html.unescape(re.sub(r"<[^>]+>", "", out))) or gen_data.private_data(" ".join(r.text for r in page.runs)):
        raise SystemExit(f"redraw.py: {deck_id} page {n} names a person or a contact: leave it out first (gen_data.redact)")
    out = gen_data.portable_paths(out)
    where = {id(b): out.find(b.html.split('">', 1)[1][:400]) for b in cp.figures(page)}
    figs = sorted((b for b in cp.figures(page) if where[id(b)] >= 0), key=lambda b: where[id(b)])  # in the order of the page
    boxes = [[round(float(v), 1) for v in b.data["box"]] for b in figs]  # the part of the page each figure shows, in points
    return {"n": n, "kind": head["kind"], "html": out, "figs": len(figs), "boxes": boxes, "photo": bool(jpeg)}, lost, missing, round(time.time() - t0, 1)


def pages_of(text, total):
    if not text:
        return list(range(1, total + 1))
    out = []
    for part in text.split(","):
        a, _, b = part.partition("-")
        out += range(int(a), int(b or a) + 1)
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("decks", nargs="*")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--pages")
    ap.add_argument("--look", type=Path)
    ap.add_argument("--jobs", type=int, default=os.cpu_count())
    ap.add_argument("--pdf", type=Path, help="read this file instead of the deck's own")
    args = ap.parse_args()
    ids = args.decks or [p.stem for p in sorted(DATA.glob("*.json")) if p.stem not in ("search", "covers") and json.loads(p.read_text(encoding="utf-8")).get("text_only")]
    OUT.mkdir(exist_ok=True)
    bad = 0
    for deck_id in ids:
        record = json.loads((DATA / f"{deck_id}.json").read_text(encoding="utf-8"))
        path = args.pdf or pdf_path(record)
        sha = hashlib.sha256(path.read_bytes()).hexdigest()
        if sha != record["sha256"]:
            raise SystemExit(f"redraw.py: {deck_id}: the PDF is another one than the record's: run gen_decks.py first")
        want = pages_of(args.pages, record["page_count"])
        t0 = time.time()
        rows = []
        with ProcessPoolExecutor(args.jobs) as pool:
            for row, lost, missing, secs in pool.map(one, [(str(path), deck_id, n) for n in want], chunksize=2):
                rows.append(row)
                if lost or missing:
                    bad += 1
                    print(f"redraw.py: {deck_id} page {row['n']}: no place for {lost or missing}")
        size = sum(len(r["html"].encode()) for r in rows)
        print(f"{deck_id}: {len(rows)} pages, {sum(r['figs'] for r in rows)} figures, {size:,} bytes, {time.time() - t0:.0f} s", flush=True)
        if args.pages and not args.look and (OUT / f"{deck_id}.json").exists():  # the other pages as they are
            new = {r["n"]: r for r in rows}
            rows = [new.get(r["n"], r) for r in json.loads((OUT / f"{deck_id}.json").read_text(encoding="utf-8"))["pages"]]
        if args.look:
            args.look.mkdir(parents=True, exist_ok=True)
            (args.look / f"{deck_id}.json").write_text(json.dumps(rows, ensure_ascii=False), encoding="utf-8")
        else:
            (OUT / f"{deck_id}.json").write_text(json.dumps({"id": deck_id, "sha256": sha, "pages": rows}, ensure_ascii=False, indent=0) + "\n", encoding="utf-8", newline="\n")
    print("OK" if not bad else f"FAILED: {bad} pages lost text")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
