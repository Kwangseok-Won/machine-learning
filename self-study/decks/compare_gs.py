"""Compare Ghostscript with the kit's PDFium on the lecture decks.

It compares the text of every page and, on request, the pictures. Run it with the
PDFium venv (README.md says how to build it), from this folder:

    <venv>/Scripts/python.exe -X utf8 compare_gs.py --out DIR [--render ID,ID] [ID ...]

It reads the PDFs and data/<id>.json and writes only under DIR (use a scratch folder).
It changes nothing in the kit. --gs EXE names another gswin64c.exe.

Text: Ghostscript's txtwrite device (-dTextFormat=3: UTF-8, the layout approximated
with spaces) and xpdf pdftotext -layout, each against the text the kit stored (PDFium).
Whitespace is taken out before comparing. A page counts as "same" when the characters
come in the same order, as "order" when they are the same characters in another order,
and as "diff" when a character is missing or extra. DIR/compare.json has the numbers of
every page.

--render draws the named decks 1280 px wide with both renderers (Ghostscript at three
times the size, averaged down with -dDownScaleFactor=3) and prints the time, the WebP
size at the kit's settings and the mean pixel difference.

The result of 2026-12-01 (Ghostscript 10.08.0, PDFium 159.0.8149.0, xpdf 4.06; 19 decks,
1067 pages) is in STATE.md.
"""

from __future__ import annotations

import argparse
import difflib
import json
import subprocess
import sys
import time
from collections import Counter
from pathlib import Path

import pypdfium2 as pdfium

HERE = Path(__file__).resolve().parent
SP = HERE.parent
sys.path.insert(0, str(SP / "robotics" / "course-index"))
import gen_data  # noqa: E402  (the deck table of the course index)

DOCS = gen_data.DOCS
DATA = HERE / "data"
WIDTH = 1280  # as gen_decks.py
QUALITY = 80
METHOD = 6


def find_ghostscript() -> str:
    found = sorted(Path("C:/Program Files/gs").glob("gs*/bin/gswin64c.exe"))
    if not found:
        raise SystemExit(
            "Ghostscript not found under C:/Program Files/gs; pass --gs <gswin64c.exe>"
        )
    return found[-1].as_posix()


def ghostscript(
    exe: str, device_args: list[str], output: Path, pdf: Path
) -> tuple[float, str]:
    """Run Ghostscript on one PDF. Returns the seconds and whatever it printed."""
    start = time.perf_counter()
    run = subprocess.run(
        [
            exe,
            "-q",
            "-dNOPAUSE",
            "-dBATCH",
            "-dSAFER",
            *device_args,
            f"-sOutputFile={output.as_posix()}",
            pdf.as_posix(),
        ],
        capture_output=True,
        check=False,
    )
    seconds = time.perf_counter() - start
    printed = (run.stdout + run.stderr).decode("utf-8", errors="replace").strip()
    return seconds, printed


def compact(text: str) -> str:
    return "".join(text.split())


def page_numbers(kit_text: str, other_text: str) -> dict:
    """How another tool's text of one page differs from the kit's, whitespace aside."""
    a, b = compact(kit_text), compact(other_text)
    if a == b:
        return {"verdict": "same", "ratio": 1.0, "missing": 0, "extra": 0}
    in_kit, in_other = Counter(a), Counter(b)
    missing = sum((in_kit - in_other).values())
    extra = sum((in_other - in_kit).values())
    ratio = difflib.SequenceMatcher(None, a, b, autojunk=False).ratio()
    verdict = "order" if missing == 0 and extra == 0 else "diff"
    return {
        "verdict": verdict,
        "ratio": round(ratio, 4),
        "missing": missing,
        "extra": extra,
    }


def compare_text(deck_id: str, gs_exe: str, out: Path) -> dict:
    record = json.loads((DATA / f"{deck_id}.json").read_text(encoding="utf-8"))
    pdf = DOCS / record["file"]
    kit_pages = [page["text"] for page in record["pages"]]

    start = time.perf_counter()
    document = pdfium.PdfDocument(str(pdf))
    for index in range(len(document)):
        document[index].get_textpage().get_text_range()
    document.close()
    seconds = {"pdfium": time.perf_counter() - start}

    gs_dir = out / "gs" / deck_id
    gs_dir.mkdir(parents=True, exist_ok=True)
    for old in gs_dir.glob("p*.txt"):
        old.unlink()
    seconds["gs"], printed = ghostscript(
        gs_exe, ["-sDEVICE=txtwrite", "-dTextFormat=3"], gs_dir / "p%04d.txt", pdf
    )
    gs_pages = [
        p.read_text(encoding="utf-8", errors="replace")
        for p in sorted(gs_dir.glob("p*.txt"))
    ]

    xpdf_file = out / "xpdf" / f"{deck_id}.txt"
    xpdf_file.parent.mkdir(parents=True, exist_ok=True)
    start = time.perf_counter()
    subprocess.run(
        ["pdftotext", "-layout", "-enc", "UTF-8", str(pdf), str(xpdf_file)],
        capture_output=True,
        check=True,
    )
    seconds["xpdf"] = time.perf_counter() - start
    xpdf_pages = xpdf_file.read_text(encoding="utf-8", errors="replace").split("\f")[
        :-1
    ]

    pages = []
    tally = Counter()
    for index, kit_text in enumerate(kit_pages):
        gs_text = gs_pages[index] if index < len(gs_pages) else ""
        xpdf_text = xpdf_pages[index] if index < len(xpdf_pages) else ""
        row = {
            "n": index + 1,
            "chars": {
                "kit": len(compact(kit_text)),
                "gs": len(compact(gs_text)),
                "xpdf": len(compact(xpdf_text)),
            },
            "raw_chars": {
                "kit": len(kit_text),
                "gs": len(gs_text),
                "xpdf": len(xpdf_text),
            },
            "gs": page_numbers(kit_text, gs_text),
            "xpdf": page_numbers(kit_text, xpdf_text),
        }
        pages.append(row)
        for tool in ("gs", "xpdf"):
            tally[f"{tool}_{row[tool]['verdict']}"] += 1
            tally[f"{tool}_missing"] += row[tool]["missing"]
            tally[f"{tool}_extra"] += row[tool]["extra"]
        for tool in ("kit", "gs", "xpdf"):
            tally[f"chars_{tool}"] += row["chars"][tool]
            tally[f"raw_chars_{tool}"] += row["raw_chars"][tool]
    tally["pages"] = len(kit_pages)
    return {
        "file": record["file"],
        "pages": len(kit_pages),
        "gs_pages": len(gs_pages),
        "xpdf_pages": len(xpdf_pages),
        "tally": dict(tally),
        "seconds": {tool: round(value, 2) for tool, value in seconds.items()},
        "gs_printed": printed[:2000],
        "rows": pages,
    }


def compare_render(deck_id: str, gs_exe: str, out: Path) -> dict:
    from PIL import Image, ImageChops, ImageStat

    record = json.loads((DATA / f"{deck_id}.json").read_text(encoding="utf-8"))
    pdf = DOCS / record["file"]
    work = out / "render" / deck_id
    for name in ("pdfium", "gs"):
        (work / name).mkdir(parents=True, exist_ok=True)

    start = time.perf_counter()
    document = pdfium.PdfDocument(str(pdf))
    width_pt = document[0].get_width()
    drawn = [
        document[i]
        .render(scale=WIDTH / document[i].get_width())
        .to_pil()
        .convert("RGB")
        for i in range(len(document))
    ]
    document.close()
    seconds = {"pdfium": time.perf_counter() - start}

    for old in (work / "gs").glob("p*.png"):
        old.unlink()
    resolution = 3 * WIDTH * 72 / width_pt
    seconds["gs"], printed = ghostscript(
        gs_exe,
        [
            "-sDEVICE=png16m",
            f"-r{resolution:.4f}",
            "-dDownScaleFactor=3",
            "-dTextAlphaBits=4",
            "-dGraphicsAlphaBits=4",
        ],
        work / "gs" / "p%04d.png",
        pdf,
    )
    gs_files = sorted((work / "gs").glob("p*.png"))

    size = Counter()
    differences = []
    for index, image in enumerate(drawn):
        target = work / "pdfium" / f"p{index + 1:04d}.webp"
        image.save(target, "WEBP", quality=QUALITY, method=METHOD)
        size["pdfium"] += target.stat().st_size
        if index >= len(gs_files):
            continue
        with Image.open(gs_files[index]) as raw:
            other = raw.convert("RGB")
        target = work / "gs" / f"p{index + 1:04d}.webp"
        other.save(target, "WEBP", quality=QUALITY, method=METHOD)
        size["gs"] += target.stat().st_size
        if other.size != image.size:
            other = other.resize(image.size, Image.LANCZOS)
        differences.append(
            sum(ImageStat.Stat(ImageChops.difference(image, other)).mean) / 3
        )
    return {
        "pages": len(drawn),
        "gs_pages": len(gs_files),
        "seconds": {tool: round(value, 2) for tool, value in seconds.items()},
        "webp_bytes": dict(size),
        "mean_pixel_difference_of_255": round(
            sum(differences) / max(1, len(differences)), 3
        ),
        "largest_page_difference_of_255": round(max(differences, default=0.0), 3),
        "gs_printed": printed[:2000],
    }


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("ids", nargs="*", help="decks whose text to compare (default: all)")
    ap.add_argument(
        "--out", type=Path, required=True, help="scratch folder for the outputs"
    )
    ap.add_argument(
        "--render", help="comma-separated deck ids to draw with both renderers"
    )
    ap.add_argument(
        "--gs", help="gswin64c.exe (default: the newest under C:/Program Files/gs)"
    )
    args = ap.parse_args()
    gs_exe = args.gs or find_ghostscript()
    known = sorted(
        p.stem for p in DATA.glob("*.json") if p.stem not in ("search", "covers")
    )
    ids = args.ids or known
    unknown = sorted(set(ids) - set(known))
    if unknown:
        raise SystemExit(f"no data/<id>.json for: {', '.join(unknown)}")
    args.out.mkdir(parents=True, exist_ok=True)

    report = {"ghostscript": gs_exe, "text": {}, "render": {}}
    total = Counter()
    page_count_differs = []
    print(
        f"{'deck':8} {'pages':>5} {'kit':>7} {'gs':>7} {'xpdf':>7} | "
        "gs: same order diff | xpdf: same order diff | seconds pdfium gs xpdf"
    )
    for deck_id in ids:
        result = compare_text(deck_id, gs_exe, args.out)
        report["text"][deck_id] = result
        t, s = Counter(result["tally"]), result["seconds"]
        total.update(t)
        if result["gs_pages"] != result["pages"]:
            page_count_differs.append(deck_id)
        print(
            f"{deck_id:8} {result['pages']:>5} {t['chars_kit']:>7} "
            f"{t['chars_gs']:>7} {t['chars_xpdf']:>7} | "
            f"    {t['gs_same']:>4} {t['gs_order']:>5} {t['gs_diff']:>4} | "
            f"      {t['xpdf_same']:>4} {t['xpdf_order']:>5} {t['xpdf_diff']:>4} | "
            f"{s['pdfium']:>6.1f} {s['gs']:>6.1f} {s['xpdf']:>5.1f}"
        )
        for tool in ("pdfium", "gs", "xpdf"):
            total[f"seconds_{tool}"] += s[tool]
    report["text_total"] = {
        key: (round(value, 1) if isinstance(value, float) else value)
        for key, value in total.items()
    }
    print("TOTAL", json.dumps(report["text_total"], ensure_ascii=False))

    for deck_id in [d for d in (args.render or "").split(",") if d]:
        result = compare_render(deck_id, gs_exe, args.out)
        report["render"][deck_id] = result
        print(f"render {deck_id}: {json.dumps(result, ensure_ascii=False)}")

    (args.out / "compare.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8"
    )
    if page_count_differs:
        raise SystemExit(
            "Ghostscript wrote another number of pages than the kit has: "
            + ", ".join(page_count_differs)
        )


if __name__ == "__main__":
    main()
