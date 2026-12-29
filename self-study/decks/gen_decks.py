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
On a page where PDFium's order interleaves lines (it leaves a line and continues it later, INTERLEAVE_LIMIT times
or more; see interleaved), the page takes pdftotext's text when that has exactly PDFium's characters, and otherwise
Ghostscript's (txtwrite) under the same condition. Such pages carry "interleaved" and are listed in
text_from_pdftotext or text_from_ghostscript; a page that no tool repairs is listed in text_order_broken.
Last, a blank goes where Ghostscript's text of the page writes the characters around it together (join_blanks):
three decks draw a gap between a digit, a Latin letter or a bracket and Hangul, which PDFium reads as a blank
("1 차시"). Such a page carries "blanks_joined" (the count) and the record text_blanks_joined (their sum). So every
run that extracts text needs Ghostscript (gswin64c.exe under C:/Program Files/gs).
When only the text rule changed, the text is extracted again and the pictures are kept.
--sheets DIR writes contact sheets (every page as a numbered thumbnail) for reviewing; they are never published.
--compare runs xpdf pdftotext on the named decks and writes how its text differs from PDFium's (DIR/compare.json).

Text-only decks (gen_data.DECKS entries with "text_only": True; since 2026-12-08, README.md "글만 옮긴 교안"): the text
of every page by the same rule, and no picture at all: no slide sprite, no thumbnail, no cover, nothing under img/<id>/
("sprites" and "thumbs" stay empty lists). Their record also says, page by page, how the three tools compare
(text_tools: the characters each tool finds once blanks are left out, and whether pdftotext and Ghostscript find the
chosen text's characters in the same order, in another order or other characters), how many picture objects PDFium
finds on the page ("pictures"), which pages have fewer than SHORT_PAGE characters besides blanks (short_pages), and
where personal data was taken out of the text (gen_data.redact: e-mail addresses, chat invitations, names of private
people; "redacted"). A deck can live outside the course repository's docs folder: its "root" names the folder
(gen_data.ROOTS), and the record carries that folder. The check for PDFs in neither list covers the docs folder only.
"""

from __future__ import annotations

import argparse
import ctypes
import datetime
import difflib
import hashlib
import io
import json
import shutil
import subprocess
import sys
import tempfile
import unicodedata
from collections import Counter
from pathlib import Path

import PIL
import pypdfium2 as pdfium
import pypdfium2.raw as pdfium_c
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
SP = HERE.parent
sys.path.insert(0, str(SP / "robotics" / "course-index"))
import gen_data  # noqa: E402  (the deck table of the course index)

DOCS = gen_data.DOCS
deck_pdf = gen_data.deck_pdf  # a deck's PDF in the folder of its root (gen_data.ROOTS)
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
    """The file's name, size, time and sha256. A deck's "saved" (gen_data.DECKS) comes before the time (deck_facts)."""
    st = pdf.stat()
    when = datetime.datetime.fromtimestamp(st.st_mtime, tz=KST)
    return {"file": pdf.name, "size": st.st_size, "time": when.isoformat(timespec="seconds"), "sha256": sha256_of(pdf)}


def deck_facts(deck: dict) -> dict:
    facts = file_facts(deck_pdf(deck))
    return {**facts, "time": deck["saved"]} if deck.get("saved") else facts


def home_folder(deck: dict) -> str:
    """The folder that a record names: the deck's root on the learner's PC (gen_data.PC_ROOTS), on every machine."""
    return gen_data.PC_ROOTS[deck.get("root", "robotics")].replace("\\", "/")


SHORT_PAGE = 40  # a text-only deck's page with fewer characters (blanks left out) is a short page (see text_only_record)
REDACTION_RULE = ("e-mail addresses (except " + ", ".join(sorted(gen_data.EXAMPLE_EMAILS)) + "), chat invitation links and "
                  f"the names of {len(gen_data.PRIVATE_NAMES_SHA256)} private people (SHA-256 list) are replaced by "
                  + ", ".join(gen_data.REDACTED.values()))
TEXT_RULE = ("PDFium text; a page where pdftotext finds characters that PDFium dropped (and PDFium none that "
             "pdftotext lacks) takes the pdftotext text; a page where PDFium continues one line 3 times or more "
             "after text of another line takes the pdftotext text if it has the same characters, else the "
             "Ghostscript txtwrite text if that has; then a blank goes where the Ghostscript text of the page "
             "writes the same 2 characters before it and the same 2 after it without a blank and never with one, "
             "unless the blank follows one of .,:;?!")
INTERLEAVE_LIMIT = 3              # see interleaved(); the rule text above names this number
NOT_INK = {0xA0, 0xFFFE, 0x200B, 0x200C, 0x200D, 0x2060, 0xFEFF, 0x3000}
JOIN_CONTEXT = 2                  # see join_blanks(); the rule text above names this number
KEEP_BLANK_AFTER = ".,:;?!"       # see join_blanks(); the rule text above names these characters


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


def interleaved(textpage) -> int:
    """How often PDFium's order leaves a line and later continues it: the largest count over the lines of the page.

    A character continues a line when it sits on a baseline that was written before, the character before it sat on
    another line, and it starts where that earlier text ended (a gap of at most two character heights). Text read
    column by column does not count, because a new column starts far from the end of the line. In the revised
    vision deck the two-line question of a quiz page comes out in pieces that alternate between its two lines
    (count 3 to 8 on four pages); every other page of the 19 decks counts 0 to 2 (measured 2026-12-01)."""
    tp = textpage.raw
    x, y = ctypes.c_double(), ctypes.c_double()
    left, right, bottom, top = ctypes.c_double(), ctypes.c_double(), ctypes.c_double(), ctypes.c_double()
    lines = []  # [baseline y, right end of the text so far, character height, times continued]
    current = None
    for i in range(pdfium_c.FPDFText_CountChars(tp)):
        code = pdfium_c.FPDFText_GetUnicode(tp, i)
        if code <= 0x20 or code in NOT_INK or pdfium_c.FPDFText_IsGenerated(tp, i) == 1:
            continue
        if not (pdfium_c.FPDFText_GetCharOrigin(tp, i, x, y)
                and pdfium_c.FPDFText_GetCharBox(tp, i, left, right, bottom, top)):
            continue
        height = max(top.value - bottom.value, right.value - left.value, 1e-6)
        found = None
        for k, line in enumerate(lines):
            if abs(line[0] - y.value) <= 0.3 * max(line[2], height):
                found = k
                break
        if found is None:
            lines.append([y.value, right.value, height, 0])
            current = len(lines) - 1
            continue
        line = lines[found]
        if found != current and -0.5 * line[2] <= x.value - line[1] <= 2.0 * line[2]:
            line[3] += 1
        line[1] = max(line[1], right.value)
        line[2] = max(line[2], height)
        current = found
    return max((line[3] for line in lines), default=0)


def find_ghostscript() -> str | None:
    """Ghostscript on the learner's PC, or the program gs of a Linux machine (a cloud session installs it with apt)."""
    found = sorted(Path("C:/Program Files/gs").glob("gs*/bin/gswin64c.exe"))
    return found[-1].as_posix() if found else shutil.which("gs")


def ghostscript_pages(pdf: Path) -> list[str]:
    """The text of every page as Ghostscript's txtwrite device gives it (layout kept with spaces), normalised."""
    exe = find_ghostscript()
    if not exe:
        raise SystemExit(f"gen_decks.py: the text rule needs Ghostscript's text of {pdf.name} (join_blanks and the "
                         "repair of an interleaved page), and neither gswin64c.exe under C:/Program Files/gs nor gs was found")
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run([exe, "-q", "-dNOPAUSE", "-dBATCH", "-dSAFER", "-sDEVICE=txtwrite", "-dTextFormat=3",
                        f"-sOutputFile={Path(tmp).as_posix()}/p%04d.txt", pdf.as_posix()],
                       capture_output=True, check=True)
        return [clean_text(p.read_text(encoding="utf-8", errors="replace")) for p in sorted(Path(tmp).glob("p*.txt"))]


def places(line: str):
    """Every place between two inked characters of a line: (the JOIN_CONTEXT inked characters before it and after
    it, whether a blank stands there, the index of that blank or None)."""
    inked = [(i, ch) for i, ch in enumerate(line) if ch != " "]
    for k in range(1, len(inked)):
        before = "".join(ch for _i, ch in inked[max(0, k - JOIN_CONTEXT):k])
        after = "".join(ch for _i, ch in inked[k:k + JOIN_CONTEXT])
        blank = inked[k][0] - inked[k - 1][0] > 1
        yield (before, after), blank, inked[k - 1][0] + 1 if blank else None


def join_blanks(text: str, gs_text: str) -> tuple[str, int]:
    """Take out the blanks that the PDF draws as a gap and does not mean as a blank. Returns the text and the count.

    Three decks draw their letters as text (est, vision, vision2). Their typesetting leaves a gap as wide as a blank
    wherever the script changes, between a digit, a Latin letter or a bracket and Hangul, so PDFium and pdftotext
    both read "1 차시", "8 장" and "잡음 ( 표준편차 ) 과" (measured on page 3 of est, 2026-12-01: that gap is 0.24 to
    0.25 of the letter height and the gap between two words 0.23, so the width cannot tell them apart).
    Ghostscript's txtwrite reads "1차시" and "잡음(표준편차)과" there. So Ghostscript says which blanks are meant: a blank of our text goes
    when Ghostscript's text of the same page has the same characters around that place and no blank there, in every
    line where it has them. Ghostscript is wrong in one case, the number of a list item ("2.깊이와" for "2. 깊이와"),
    so a blank after sentence punctuation (KEEP_BLANK_AFTER) always stays. On the 17 decks whose pages are pictures
    with a hidden text layer the rule takes out nothing (counted on every page, 2026-12-01)."""
    seen: dict[tuple, set] = {}
    for line in gs_text.split("\n"):
        for signature, blank, _at in places(line):
            seen.setdefault(signature, set()).add(blank)
    out, count = [], 0
    for line in text.split("\n"):
        cut = [at for signature, blank, at in places(line)
               if blank and seen.get(signature) == {False} and line[at - 1] not in KEEP_BLANK_AFTER]
        for at in reversed(cut):
            line = line[:at] + line[at + 1:]
        count += len(cut)
        out.append(line)
    return "\n".join(out), count


def choose_texts(pages: list, pdf_path: Path, other_tools: dict | None = None) -> dict:
    """Replace PDFium's text where the rules say so (TEXT_RULE). pages holds n, text, chars and, where PDFium's order
    is interleaved, interleaved. Returns the page lists and the count of the record. other_tools is for tests: it
    gives the pdftotext and Ghostscript texts instead of running the tools."""
    other_tools = other_tools or {}
    xpdf = other_tools.get("pdftotext") or xpdf_pages(pdf_path)
    gs = other_tools.get("ghostscript") or ghostscript_pages(pdf_path)
    if len(gs) != len(pages):
        raise SystemExit(f"gen_decks.py: Ghostscript gave {len(gs)} pages of {pdf_path.name}, PDFium {len(pages)}")
    from_xpdf, from_gs, broken = [], [], []
    for page, xpdf_text, gs_text in zip(pages, xpdf, gs, strict=True):
        lost = lost_characters(page["text"], xpdf_text)
        if lost:
            page.update(text=xpdf_text, chars=len(xpdf_text), source="pdftotext", pdfium_lost=lost)
            from_xpdf.append(page["n"])
        elif page.get("interleaved", 0) >= INTERLEAVE_LIMIT:
            ours = Counter(compact(page["text"]))
            if Counter(compact(xpdf_text)) == ours:
                page.update(text=xpdf_text, chars=len(xpdf_text), source="pdftotext")
                from_xpdf.append(page["n"])
            elif Counter(compact(gs_text)) == ours:
                page.update(text=gs_text, chars=len(gs_text), source="ghostscript")
                from_gs.append(page["n"])
            else:
                broken.append(page["n"])
    joined = 0
    for page, gs_text in zip(pages, gs, strict=True):
        text, count = join_blanks(page["text"], gs_text)
        if count:
            page.update(text=text, chars=len(text), blanks_joined=count)
            joined += count
    return {"text_from_pdftotext": from_xpdf, "text_from_ghostscript": from_gs, "text_order_broken": broken,
            "text_blanks_joined": joined}


def webp_bytes(image: Image.Image, quality: int) -> bytes:
    buf = io.BytesIO()
    image.save(buf, "WEBP", quality=quality, method=METHOD)
    return buf.getvalue()


def write_file(path: Path, data: bytes) -> dict:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists() or path.read_bytes() != data:
        path.write_bytes(data)
    return {"file": path.name, "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}


def without_text_rule(settings: dict) -> dict:
    return {key: value for key, value in settings.items() if key != "text"}


def up_to_date(deck_id: str, facts: dict) -> bool:
    """Are the pictures of the deck current? The text rule is left out: text_current() answers for the text."""
    path = DATA / f"{deck_id}.json"
    if not path.exists():
        return False
    old = json.loads(path.read_text(encoding="utf-8"))
    if (old.get("sha256") != facts["sha256"]
            or without_text_rule(old.get("render", {})) != without_text_rule(settings_of(deck_id))):
        return False
    for item in old["sprites"] + old["thumbs"]:
        f = IMG / deck_id / item["file"]
        if not f.exists() or f.stat().st_size != item["bytes"]:
            return False
    return True


def text_current(record: dict) -> bool:
    return record.get("render", {}).get("text") == TEXT_RULE


def refresh_text(deck: dict, record: dict) -> dict:
    """Extract the text of every page again under the current rule and keep the pictures as they are."""
    pdf_path = DOCS / deck["file"]
    pdf = pdfium.PdfDocument(str(pdf_path))
    if len(pdf) != len(record["pages"]):
        raise SystemExit(f"gen_decks.py: {deck['file']} has {len(pdf)} pages and the record {len(record['pages'])}")
    pages = []
    for i, old in enumerate(record["pages"]):
        textpage = pdf[i].get_textpage()
        text = clean_text(textpage.get_text_range())
        broken = interleaved(textpage)
        textpage.close()
        page = {"n": old["n"], "text": text, "chars": len(text), "image": old["image"], "thumb": old["thumb"]}
        if broken >= INTERLEAVE_LIMIT:
            page["interleaved"] = broken
        pages.append(page)
    pdf.close()
    lists = choose_texts(pages, pdf_path)
    fresh = {}
    for key, value in record.items():
        if key in ("text_from_ghostscript", "text_order_broken", "text_blanks_joined"):
            continue
        if key == "render":
            value = settings_of(deck["id"])
        elif key == "image_only":
            value = [p["n"] for p in pages if not p["text"]]
        elif key == "pages":
            value = pages
        if key == "text_from_pdftotext":
            fresh.update(lists)
        else:
            fresh[key] = value
    return fresh


def text_only_settings() -> dict:
    return {"text_only": True, "text": TEXT_RULE, "short_page": SHORT_PAGE, "redaction": REDACTION_RULE,
            "versions": VERSIONS}


def agreement(chosen: str, other: str) -> str:
    """How another tool's text compares with the chosen text, blanks left out: "same" (the same characters in the
    same order), "order" (the same characters in another order) or "other" (other characters)."""
    a, b = compact(chosen), compact(other)
    if a == b:
        return "same"
    return "order" if Counter(a) == Counter(b) else "other"


READ = HERE / "read"  # decks whose PDF has no usable text layer: what redraw/scan.py and mend.py read from their pictures


def read_file(deck_id: str) -> Path | None:
    path = READ / f"{deck_id}.json"
    return path if path.exists() else None


def read_texts(deck_id: str) -> tuple[list[str], dict]:
    """The text of every page of such a deck, line by line in reading order, and how it was read."""
    path = read_file(deck_id)
    data = json.loads(path.read_text(encoding="utf-8"))
    out, runs = [], [r for p in data["pages"] for r in p["runs"]]
    for p in data["pages"]:
        lines: list[str] = []
        last = None
        for r in p["runs"]:
            t = r["t"].strip()
            gap = r["x"] - last["x"] - last["w"] if last and abs(r["y"] - last["y"]) < 3 else None
            if gap is not None and -3 < gap < 1.2 * r["fs"]:
                lines[-1] += (" " if gap > 0.13 * r["fs"] or last["t"].endswith(" ") else "") + t
            else:
                lines.append(t)
            last = r
        out.append(clean_text("\n".join(lines)))
    how = {"how": data["how"], "sha256": sha256_of(path), "runs": len(runs), "by_eye": sum(bool(r.get("eye")) for r in runs),
           "from_other_editions": sum(bool(r.get("from")) for r in runs)}
    return out, how


def text_only_current(deck: dict, facts: dict) -> bool:
    path = DATA / f"{deck['id']}.json"
    if not path.exists():
        return False
    old = json.loads(path.read_text(encoding="utf-8"))
    source = read_file(deck["id"])
    if (sha256_of(source) if source else None) != old.get("read", {}).get("sha256"):
        return False
    return (old.get("sha256") == facts["sha256"] and old.get("folder") == home_folder(deck)
            and old.get("render") == text_only_settings())


def text_only_record(deck: dict) -> dict:
    """The record of a text-only deck: the text of every page by TEXT_RULE, then without personal data
    (gen_data.redact), how the three tools compare on each page, and no picture (README.md, "글만 옮긴 교안")."""
    deck_id = deck["id"]
    pdf_path = deck_pdf(deck)
    facts = deck_facts(deck)
    pdf = pdfium.PdfDocument(str(pdf_path))
    count = len(pdf)
    if count != deck["pages"]:
        raise SystemExit(f"gen_decks.py: {deck['file']} has {count} pages; gen_data.py says {deck['pages']}")
    pw, ph = pdf[0].get_size()
    pages = []
    if read_file(deck_id):
        return read_record(deck, facts, pdf, count, (pw, ph))
    for i in range(count):
        page = pdf[i]
        textpage = page.get_textpage()
        text = clean_text(textpage.get_text_range())
        broken = interleaved(textpage)
        textpage.close()
        pictures = sum(1 for _ in page.get_objects(filter=[pdfium_c.FPDF_PAGEOBJ_IMAGE]))
        page.close()
        pages.append({"n": i + 1, "text": text, "chars": len(text), "pictures": pictures})
        if broken >= INTERLEAVE_LIMIT:
            pages[-1]["interleaved"] = broken
    pdf.close()
    pdfium_texts = [p["text"] for p in pages]
    xpdf, gs = xpdf_pages(pdf_path), ghostscript_pages(pdf_path)
    if len(xpdf) != count:
        raise SystemExit(f"gen_decks.py: pdftotext gave {len(xpdf)} pages of {pdf_path.name}, PDFium {count}")
    lists = choose_texts(pages, pdf_path, {"pdftotext": xpdf, "ghostscript": gs})
    tally = {"pdftotext": Counter(), "ghostscript": Counter()}
    redacted, removed = [], 0
    for page, pdfium_text, xpdf_text, gs_text in zip(pages, pdfium_texts, xpdf, gs, strict=True):
        tools = {"chars": [len(compact(pdfium_text)), len(compact(xpdf_text)), len(compact(gs_text))],
                 "pdftotext": agreement(page["text"], xpdf_text), "ghostscript": agreement(page["text"], gs_text)}
        page["tools"] = tools
        tally["pdftotext"][tools["pdftotext"]] += 1
        tally["ghostscript"][tools["ghostscript"]] += 1
        text, n = gen_data.redact(gen_data.portable_paths(page["text"]))
        page.update(text=text, chars=len(text))
        if n:
            page["redacted"] = n
            redacted.append(page["n"])
            removed += n
    both = sum(1 for p in pages if p["tools"]["pdftotext"] == p["tools"]["ghostscript"] == "same")
    record = {"id": deck_id, "title": deck["name"], "short": deck["short"], **facts,
              "folder": home_folder(deck), "page_count": count, "page_size_pt": [round(pw, 2), round(ph, 2)],
              "render": text_only_settings(), "text_only": True, "sprites": [], "thumbs": [],
              "image_only": [p["n"] for p in pages if not p["text"]], **lists,
              "text_tools": {"pdftotext": dict(sorted(tally["pdftotext"].items())),
                             "ghostscript": dict(sorted(tally["ghostscript"].items())), "both_same": both},
              "short_pages": [p["n"] for p in pages if len(compact(p["text"])) < SHORT_PAGE],
              "redacted": {"pages": redacted, "count": removed},
              "pages": pages}
    return record


def read_record(deck: dict, facts: dict, pdf, count: int, size: tuple) -> dict:
    """The record of a text-only deck whose text was read from its pictures: no comparison of tools, but "read"."""
    texts, how = read_texts(deck["id"])
    if len(texts) != count:
        raise SystemExit(f"gen_decks.py: read/{deck['id']}.json has {len(texts)} pages of {count}")
    pages, redacted, removed = [], [], 0
    for i, raw in enumerate(texts):
        text, n = gen_data.redact(raw)
        page = pdf[i]
        pages.append({"n": i + 1, "text": text, "chars": len(text), "pictures": sum(1 for _ in page.get_objects(filter=[pdfium_c.FPDF_PAGEOBJ_IMAGE]))})
        page.close()
        if n:
            pages[-1]["redacted"] = n
            redacted.append(i + 1)
            removed += n
    pdf.close()
    return {"id": deck["id"], "title": deck["name"], "short": deck["short"], **facts, "folder": home_folder(deck), "page_count": count,
            "page_size_pt": [round(v, 2) for v in size], "render": text_only_settings(), "text_only": True, "sprites": [], "thumbs": [],
            "image_only": [p["n"] for p in pages if not p["text"]], "read": how,
            "short_pages": [p["n"] for p in pages if len(compact(p["text"])) < SHORT_PAGE], "redacted": {"pages": redacted, "count": removed}, "pages": pages}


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
        broken = interleaved(textpage)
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
        if broken >= INTERLEAVE_LIMIT:
            pages[-1]["interleaved"] = broken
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
    lists = choose_texts(pages, pdf_path)
    keep = {s["file"] for s in sprites + thumbs}
    for old in (IMG / deck_id).glob("*.webp"):
        if old.name not in keep:
            old.unlink()
    record = {"id": deck_id, "title": deck["name"], "short": deck["short"], **facts, "page_count": count,
              "page_size_pt": [round(pw, 2), round(ph, 2)], "render": settings, "per_sprite": per_sprite,
              "sprites": sprites, "thumbs": thumbs, "image_only": [p["n"] for p in pages if not p["text"]],
              **lists,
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
    theirs = xpdf_pages(Path(record.get("folder") or DOCS) / record["file"])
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
    """img/covers.webp: the first page of every deck in one row, for the deck list on the site's main page. A text-only
    deck has no cover (its card on the main page is text), so the covers of the other decks keep their places."""
    records = [r for r in records if not r.get("text_only")]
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
    gen_data.check_folder()  # stops on a PDF in docs that is in neither list, and on a deck without PDF and record
    DATA.mkdir(exist_ok=True)
    records, missing = [], []
    for deck in decks:
        path = DATA / f"{deck['id']}.json"
        chosen = not args.ids or deck["id"] in args.ids
        if not deck_pdf(deck).exists() and path.exists():
            # A machine that lacks a PDF (a clone has only what is committed) keeps the record made from it.
            records.append(json.loads(path.read_text(encoding="utf-8")))
            print(f"{deck['id']}: its PDF is not on this machine: record kept")
            continue
        facts = deck_facts(deck)
        if deck.get("text_only"):
            if chosen and (args.force or not text_only_current(deck, facts)):
                record = text_only_record(deck)
                path.write_text(json.dumps(record, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
                done = "text extracted"
            elif path.exists():
                record = json.loads(path.read_text(encoding="utf-8"))
                done = "kept" if record["sha256"] == facts["sha256"] else "STALE (PDF changed; extract it)"
            else:
                missing.append(deck["id"])
                continue
            records.append(record)
            tools = record.get("text_tools")
            how = f"pdftotext {tools['pdftotext']}, Ghostscript {tools['ghostscript']}" if tools else f"read from the pictures ({record['read']})"
            print(f"{deck['id']}: {record['page_count']} pages, text only (no pictures), "
                  f"{sum(len(compact(p['text'])) for p in record['pages']):,} characters; {how}; short pages {len(record['short_pages'])}, "
                  f"redacted {record['redacted']['count']}: {done}")
            continue
        if chosen and (args.force or args.sheets or not up_to_date(deck["id"], facts)):
            record = render_deck(deck, args.sheets)
            path.write_text(json.dumps(record, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
            done = "rendered"
        elif chosen and not text_current(json.loads(path.read_text(encoding="utf-8"))):
            record = refresh_text(deck, json.loads(path.read_text(encoding="utf-8")))
            path.write_text(json.dumps(record, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
            moved = record["text_from_pdftotext"] + record["text_from_ghostscript"]
            done = (f"text extracted again, pictures kept (pages from another tool: {moved or 'none'}, "
                    f"blanks joined: {record['text_blanks_joined']})")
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
        if all((IMG / r["id"]).is_dir() for r in records if not r.get("text_only")):
            covers = write_covers(records)
            print(f"covers.webp: {covers['count']} covers (text-only decks have none), {covers['bytes']:,} bytes")
        else:
            print("covers.webp: kept, because the slide pictures (img/, not in git) are not on this machine")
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
