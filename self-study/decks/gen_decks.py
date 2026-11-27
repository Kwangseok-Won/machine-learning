"""Render every lecture deck to WebP sprites and extract the text of every page.

Run it with the PDFium venv (README.md says how to build it), from this folder:

    <venv>/Scripts/python.exe -X utf8 gen_decks.py [--force] [--sheets DIR] [--compare ID,ID,ID --report DIR] [ID ...]

The decks are the PDFs directly in the course repository's docs folder (read only), except the ones left out on
purpose (EXCLUDED_PDFS). Their ids, files and Korean titles come from ../robotics/course-index/gen_data.py (DECKS),
the same table the course index is built from. A PDF that is in neither list stops the run.

Outputs:
- img/<id>/sNN.webp   slide images: pages stacked top to bottom, as many per file as fit in PIXEL_BUDGET pixels
- img/<id>/tNN.webp   thumbnail sprites: a grid of THUMB_COLS columns, up to THUMB_PAGES pages per file
- data/<id>.json      the deck file (name, size, time, sha256), the render settings and library versions, and for
                      every page its text and where its image and its thumbnail sit (sprite, x, y, w, h)
- data/search.json    the text of every page of every deck, for the site's slide search
img/ is git-ignored (outputs); data/ is small and kept.

A deck is rendered again only when its PDF (sha256), its settings or the library versions changed, or with --force.
Text: PDFium's text of the page, with line ends and spaces normalised (clean_text). Nothing else is changed, except
that PDFium's U+FFFE marks (hyphens it took for soft hyphens) are written back as "-". On a page where xpdf pdftotext
finds characters that PDFium dropped (repeated characters such as "//" or "--", see lost_characters), the page takes
pdftotext's text instead; such pages are listed in text_from_pdftotext.
--sheets DIR writes contact sheets (every page as a numbered thumbnail) for reviewing; they are never published.
--compare runs xpdf pdftotext on the named decks and writes how its text differs from PDFium's (DIR/compare.json).
"""

from __future__ import annotations

import argparse
import datetime
import difflib
import hashlib
import io
import json
import subprocess
import sys
import unicodedata
from collections import Counter
from pathlib import Path

import PIL
import pypdfium2 as pdfium
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
SP = HERE.parent
sys.path.insert(0, str(SP / "robotics" / "course-index"))
import gen_data  # noqa: E402  (the deck table of the course index)

DOCS = gen_data.DOCS
# PDFs in DOCS that the kit leaves out on purpose: no images, no text, no search entry. It is the course index's
# list, so that the index and the slides cannot disagree; gen_data.py gives the reason and the date for every file.
# Since 2026-11-27 it holds the two agent special-lecture decks (에이전트특강_1부_슬라이드.pdf and
# 에이전트특강_2부_슬라이드.pdf): the learner said on that day that the agent special lecture is not needed.
# Any other PDF in DOCS that gen_data.DECKS does not list still stops the run (see main).
EXCLUDED_PDFS = gen_data.EXCLUDED_PDFS
DATA = HERE / "data"
IMG = HERE / "img"
KST = datetime.timezone(datetime.timedelta(hours=9))

WIDTH = 1280                      # slide image width in pixels
WIDE = {"est": 1920}              # decks whose smallest text needs more pixels (see README.md)
QUALITY = 80                      # WebP quality of the slide images
PIXEL_BUDGET = 9_300_000          # pixels per slide sprite: 10 pages at 1280x720, 4 pages at 1920x1080
THUMB_W, THUMB_QUALITY = 240, 70  # thumbnails for the slide strips on the chapter pages
THUMB_COLS, THUMB_PAGES = 8, 120  # thumbnail sprite: 8 columns, at most 15 rows (one file per deck up to 120 pages)
METHOD = 6                        # WebP effort (0 fast .. 6 small)
SHEET_COLS, SHEET_ROWS, SHEET_W = 4, 5, 288   # contact sheets: 20 pages per sheet, 288 px wide cells

VERSIONS = {"pypdfium2": str(pdfium.PYPDFIUM_INFO), "pdfium": str(pdfium.PDFIUM_INFO), "pillow": PIL.__version__,
            "python": sys.version.split()[0]}

SPACES = {0x00A0, 0x1680, 0x202F, 0x205F, 0x3000, *range(0x2000, 0x200B)}
DROP = {0x200B, 0x200C, 0x200D, 0x2060, 0xFEFF}


def clean_text(raw: str) -> str:
    """Normalise only line ends and spaces: CRLF and CR become LF, other space characters become a plain space,
    zero-width spaces go, runs of spaces become one, lines are stripped, empty lines go. U+FFFE becomes "-"."""
    out = []
    for ch in raw.replace("\r\n", "\n").replace("\r", "\n"):
        code = ord(ch)
        if code == 0xFFFE:
            out.append("-")
        elif code in DROP:
            continue
        elif ch == "\t" or code in SPACES:
            out.append(" ")
        elif ch != "\n" and unicodedata.category(ch) == "Cc":
            continue
        else:
            out.append(ch)
    lines = [" ".join(line.split()) for line in "".join(out).split("\n")]
    return "\n".join(line for line in lines if line)


def sha256_of(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def file_facts(pdf: Path) -> dict:
    st = pdf.stat()
    when = datetime.datetime.fromtimestamp(st.st_mtime, tz=KST)
    return {"file": pdf.name, "size": st.st_size, "time": when.isoformat(timespec="seconds"), "sha256": sha256_of(pdf)}


TEXT_RULE = ("PDFium text; a page where pdftotext finds characters that PDFium dropped (and PDFium none that "
             "pdftotext lacks) takes the pdftotext text")


def settings_of(deck_id: str) -> dict:
    return {"width": WIDE.get(deck_id, WIDTH), "quality": QUALITY, "method": METHOD, "pixel_budget": PIXEL_BUDGET,
            "thumb_width": THUMB_W, "thumb_quality": THUMB_QUALITY, "thumb_cols": THUMB_COLS,
            "thumb_pages": THUMB_PAGES, "text": TEXT_RULE, "versions": VERSIONS}


def lost_characters(pdfium_text: str, xpdf_text: str) -> str:
    """Characters that pdftotext finds on a page and PDFium does not, when PDFium finds nothing that pdftotext
    lacks. PDFium drops a character that repeats the one before it closely enough to look like overprinted bold.
    The rule was found on the two agent special-lecture decks (left out since 2026-11-27, see EXCLUDED_PDFS): in
    their code font "https://" came out as "https: /" and "--id" as "-id". No page of the other decks needs it."""
    ours, theirs = Counter(compact(pdfium_text)), Counter(compact(xpdf_text))
    if ours - theirs:
        return ""
    return "".join(sorted((theirs - ours).elements()))


def webp_bytes(image: Image.Image, quality: int) -> bytes:
    buf = io.BytesIO()
    image.save(buf, "WEBP", quality=quality, method=METHOD)
    return buf.getvalue()


def write_file(path: Path, data: bytes) -> dict:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists() or path.read_bytes() != data:
        path.write_bytes(data)
    return {"file": path.name, "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}


def up_to_date(deck_id: str, facts: dict) -> bool:
    path = DATA / f"{deck_id}.json"
    if not path.exists():
        return False
    old = json.loads(path.read_text(encoding="utf-8"))
    if old.get("sha256") != facts["sha256"] or old.get("render") != settings_of(deck_id):
        return False
    for item in old["sprites"] + old["thumbs"]:
        f = IMG / deck_id / item["file"]
        if not f.exists() or f.stat().st_size != item["bytes"]:
            return False
    return True


def render_deck(deck: dict, sheets: Path | None) -> dict:
    deck_id = deck["id"]
    pdf_path = DOCS / deck["file"]
    facts = file_facts(pdf_path)
    settings = settings_of(deck_id)
    width = settings["width"]
    pdf = pdfium.PdfDocument(str(pdf_path))
    count = len(pdf)
    if count != deck["pages"]:
        raise SystemExit(f"gen_decks.py: {deck['file']} has {count} pages; gen_data.py says {deck['pages']}")
    pw, ph = pdf[0].get_size()
    height = round(width * ph / pw)
    per_sprite = max(1, PIXEL_BUDGET // (width * height))
    thumb_h = round(THUMB_W * ph / pw)
    pages, sprites, thumbs, sheet_cells = [], [], [], []
    group: list[Image.Image] = []
    thumb_group: list[Image.Image] = []

    def flush_sprite():
        first = len(pages) - len(group) + 1
        canvas = Image.new("RGB", (width, height * len(group)), "white")
        for k, im in enumerate(group):
            canvas.paste(im, (0, height * k))
        name = f"s{len(sprites) + 1:02d}.webp"
        item = write_file(IMG / deck_id / name, webp_bytes(canvas, QUALITY))
        sprites.append({**item, "w": canvas.width, "h": canvas.height, "pages": [first, first + len(group) - 1]})
        group.clear()

    def flush_thumbs():
        first = len(pages) - len(thumb_group) + 1
        cols = min(THUMB_COLS, len(thumb_group))
        rows = -(-len(thumb_group) // THUMB_COLS)
        canvas = Image.new("RGB", (THUMB_W * cols, thumb_h * rows), "white")
        for k, im in enumerate(thumb_group):
            canvas.paste(im, (THUMB_W * (k % THUMB_COLS), thumb_h * (k // THUMB_COLS)))
        name = f"t{len(thumbs) + 1:02d}.webp"
        item = write_file(IMG / deck_id / name, webp_bytes(canvas, THUMB_QUALITY))
        thumbs.append({**item, "w": canvas.width, "h": canvas.height, "cols": cols,
                       "pages": [first, first + len(thumb_group) - 1]})
        thumb_group.clear()

    for i in range(count):
        page = pdf[i]
        w, h = page.get_size()
        if abs(w * ph - h * pw) > 1:
            raise SystemExit(f"gen_decks.py: {deck['file']} page {i + 1} has another shape ({w}x{h})")
        textpage = page.get_textpage()
        text = clean_text(textpage.get_text_range())
        textpage.close()
        image = page.render(scale=width / w, draw_annots=True).to_pil().convert("RGB")
        if image.size != (width, height):
            image = image.resize((width, height), Image.Resampling.LANCZOS)
        page.close()
        k = len(group)
        tk = len(thumb_group)
        n = i + 1
        pages.append({
            "n": n, "text": text, "chars": len(text),
            "image": {"sprite": f"s{len(sprites) + 1:02d}.webp", "x": 0, "y": height * k, "w": width, "h": height},
            "thumb": {"sprite": f"t{len(thumbs) + 1:02d}.webp", "x": THUMB_W * (tk % THUMB_COLS),
                      "y": thumb_h * (tk // THUMB_COLS), "w": THUMB_W, "h": thumb_h},
        })
        group.append(image)
        thumb_group.append(image.resize((THUMB_W, thumb_h), Image.Resampling.LANCZOS))
        if sheets:
            sheet_cells.append(image.resize((SHEET_W, round(SHEET_W * ph / pw)), Image.Resampling.LANCZOS))
        if len(group) == per_sprite:
            flush_sprite()
        if len(thumb_group) == THUMB_PAGES:
            flush_thumbs()
    if group:
        flush_sprite()
    if thumb_group:
        flush_thumbs()
    pdf.close()
    from_xpdf = []
    for page, xpdf_text in zip(pages, xpdf_pages(pdf_path), strict=True):
        lost = lost_characters(page["text"], xpdf_text)
        if lost:
            page.update(text=xpdf_text, chars=len(xpdf_text), source="pdftotext", pdfium_lost=lost)
            from_xpdf.append(page["n"])
    keep = {s["file"] for s in sprites + thumbs}
    for old in (IMG / deck_id).glob("*.webp"):
        if old.name not in keep:
            old.unlink()
    record = {"id": deck_id, "title": deck["name"], "short": deck["short"], **facts, "page_count": count,
              "page_size_pt": [round(pw, 2), round(ph, 2)], "render": settings, "per_sprite": per_sprite,
              "sprites": sprites, "thumbs": thumbs, "image_only": [p["n"] for p in pages if not p["text"]],
              "text_from_pdftotext": from_xpdf,
              "pages": pages}
    if sheets:
        write_sheets(deck_id, deck["name"], sheet_cells, sheets)
    return record


def label_font(size: int):
    try:
        return ImageFont.load_default(size=size)
    except (TypeError, OSError):
        return ImageFont.load_default()


def write_sheets(deck_id: str, title: str, cells: list, folder: Path) -> None:
    """Contact sheets: SHEET_COLS x SHEET_ROWS thumbnails per sheet, each with its page number under it."""
    folder.mkdir(parents=True, exist_ok=True)
    for old in folder.glob(f"{deck_id}-*.png"):
        old.unlink()
    cw, ch = cells[0].size
    pad, label, head = 8, 24, 30
    per = SHEET_COLS * SHEET_ROWS
    font, small = label_font(18), label_font(16)
    for start in range(0, len(cells), per):
        chunk = cells[start:start + per]
        rows = -(-len(chunk) // SHEET_COLS)
        sheet = Image.new("RGB", (pad + SHEET_COLS * (cw + pad), head + rows * (ch + label + pad)), "#e8ecef")
        draw = ImageDraw.Draw(sheet)
        draw.text((pad, 6), f"{deck_id}  pages {start + 1}-{start + len(chunk)} of {len(cells)}", fill="#14202a",
                  font=small)
        for k, im in enumerate(chunk):
            x = pad + (k % SHEET_COLS) * (cw + pad)
            y = head + (k // SHEET_COLS) * (ch + label + pad)
            sheet.paste(im, (x, y))
            draw.rectangle((x - 1, y - 1, x + cw, y + ch), outline="#9aa8b2")
            draw.text((x + 2, y + ch + 2), f"p.{start + k + 1}", fill="#0f3b4c", font=font)
        sheet.save(folder / f"{deck_id}-{start // per + 1:02d}.png", optimize=True)
    _ = title


def xpdf_pages(pdf: Path) -> list[str]:
    run = subprocess.run(["pdftotext", "-enc", "UTF-8", str(pdf), "-"], capture_output=True, check=True)
    chunks = run.stdout.decode("utf-8", errors="replace").split("\f")
    return [clean_text(c) for c in chunks[:-1]]


def compact(text: str) -> str:
    return "".join(text.split())


def compare(deck_id: str) -> dict:
    """How xpdf pdftotext's text of each page differs from PDFium's, after the same normalisation."""
    record = json.loads((DATA / f"{deck_id}.json").read_text(encoding="utf-8"))
    ours = [p["text"] for p in record["pages"]]
    theirs = xpdf_pages(DOCS / record["file"])
    result = {"id": deck_id, "pages": len(ours), "xpdf_pages": len(theirs), "same": 0, "same_without_spaces": 0,
              "same_characters_other_order": 0, "differ": [], "taken_from_pdftotext": record["text_from_pdftotext"]}
    for n, (a, b) in enumerate(zip(ours, theirs, strict=False), start=1):
        if n in result["taken_from_pdftotext"]:
            continue
        if a == b:
            result["same"] += 1
            continue
        ca, cb = compact(a), compact(b)
        if ca == cb:
            result["same_without_spaces"] += 1
            continue
        if sorted(ca) == sorted(cb):
            result["same_characters_other_order"] += 1
            continue
        only_ours = "".join(sorted(set(ca) - set(cb)))
        only_xpdf = "".join(sorted(set(cb) - set(ca)))
        ratio = difflib.SequenceMatcher(None, ca, cb, autojunk=False).ratio()
        result["differ"].append({"page": n, "ratio": round(ratio, 3), "chars": [len(ca), len(cb)],
                                 "only_pdfium": only_ours[:40], "only_xpdf": only_xpdf[:40]})
    return result


def write_covers(records: list) -> dict:
    """img/covers.webp: the first page of every deck in one row, for the deck list on the site's main page."""
    cells = []
    for r in records:
        first = r["pages"][0]["thumb"]
        with Image.open(IMG / r["id"] / first["sprite"]) as sprite:
            cells.append(sprite.convert("RGB").crop((first["x"], first["y"], first["x"] + first["w"],
                                                     first["y"] + first["h"])))
    h = max(c.height for c in cells)
    canvas = Image.new("RGB", (THUMB_W * len(cells), h), "white")
    placed = {}
    for k, (r, cell) in enumerate(zip(records, cells, strict=True)):
        canvas.paste(cell, (THUMB_W * k, 0))
        placed[r["id"]] = {"x": THUMB_W * k, "y": 0, "w": cell.width, "h": cell.height, "index": k}
    item = write_file(IMG / "covers.webp", webp_bytes(canvas, THUMB_QUALITY))
    covers = {**item, "w": canvas.width, "h": canvas.height, "count": len(cells), "decks": placed}
    (DATA / "covers.json").write_text(json.dumps(covers, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return covers


def search_index(records: list) -> dict:
    return {"about": "Text of every slide, extracted with PDFium (see SP/decks/README.md). Quoted course material.",
            "decks": [{"id": r["id"], "title": r["title"], "short": r["short"], "n": r["page_count"],
                       "pages": [p["text"] for p in r["pages"]]} for r in records]}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("ids", nargs="*", help="decks to render (default: all)")
    ap.add_argument("--force", action="store_true", help="render even when nothing changed")
    ap.add_argument("--sheets", type=Path, help="write contact sheets into this folder")
    ap.add_argument("--compare", help="comma-separated deck ids to compare with xpdf pdftotext")
    ap.add_argument("--report", type=Path, help="folder for compare.json (default: --sheets or this folder)")
    args = ap.parse_args()
    decks = gen_data.DECKS
    known = {d["id"] for d in decks}
    unknown = [i for i in args.ids if i not in known]
    if unknown:
        raise SystemExit(f"gen_decks.py: unknown deck ids {unknown}")
    on_disk = sorted(p.name for p in DOCS.glob("*.pdf") if p.name not in EXCLUDED_PDFS)
    listed = sorted(d["file"] for d in decks)
    if on_disk != listed:
        raise SystemExit("gen_decks.py: the PDFs in docs and gen_data.DECKS differ (EXCLUDED_PDFS left out): "
                         f"{sorted(set(on_disk) ^ set(listed))}")
    DATA.mkdir(exist_ok=True)
    records, missing = [], []
    for deck in decks:
        path = DATA / f"{deck['id']}.json"
        chosen = not args.ids or deck["id"] in args.ids
        facts = file_facts(DOCS / deck["file"])
        if chosen and (args.force or args.sheets or not up_to_date(deck["id"], facts)):
            record = render_deck(deck, args.sheets)
            path.write_text(json.dumps(record, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
            done = "rendered"
        elif path.exists():
            record = json.loads(path.read_text(encoding="utf-8"))
            done = "kept" if record["sha256"] == facts["sha256"] else "STALE (PDF changed; render it)"
        else:
            missing.append(deck["id"])
            continue
        records.append(record)
        size = sum(s["bytes"] for s in record["sprites"] + record["thumbs"])
        print(f"{deck['id']}: {record['page_count']} pages, {len(record['sprites'])} sprites + "
              f"{len(record['thumbs'])} thumbnail sprites, {size:,} bytes, width {record['render']['width']}: {done}")
    if missing:
        print(f"not rendered yet: {', '.join(missing)}; search.json not written (run without deck ids)")
    else:
        text = json.dumps(search_index(records), ensure_ascii=False, separators=(",", ":")) + "\n"
        (DATA / "search.json").write_text(text, encoding="utf-8")
        print(f"search.json: {len(text.encode('utf-8')):,} bytes, {sum(r['page_count'] for r in records)} pages")
        covers = write_covers(records)
        print(f"covers.webp: {covers['count']} covers, {covers['bytes']:,} bytes")
    if args.compare:
        report = [compare(i) for i in args.compare.split(",")]
        folder = args.report or args.sheets or HERE
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "compare.json").write_text(json.dumps(report, ensure_ascii=False, indent=1) + "\n",
                                             encoding="utf-8")
        for r in report:
            print(f"compare {r['id']}: {r['pages']} pages (xpdf {r['xpdf_pages']}), same {r['same']}, same without "
                  f"spaces {r['same_without_spaces']}, same characters in another order "
                  f"{r['same_characters_other_order']}, differ {len(r['differ'])}")
    print("versions: " + ", ".join(f"{k} {v}" for k, v in VERSIONS.items()))


if __name__ == "__main__":
    main()
