# ruff: noqa: E501
"""Check the corrected slide text of the decks (SP/decks/fixed; standard library only).

python check_fixed.py [<id> ...] [--fixed <dir>]     every deck in the fix folder when no id is given

For every deck:
1. the deck has a record (data/<id>.json), and fixed/<id>.json corrects the PDF that the record was made from (same
   sha256). A deck whose PDF changed has stale corrections: they must be made again.
2. fixed/<id>.txt parses (kinds and hows from fix_tools.KINDS and HOWS, markers in place), every fix applies, and
   every page 1..N has exactly one block.
3. fixed/<id>.json is what `fix_tools.py build <id>` would write now (its date aside).
4. On every page with fixes (unless it says "@@ notex") the TeX delimiters pair up, a display formula stands on lines
   of its own and the braces balance inside every formula.
5. Every number of the raw text is still in the corrected text, unless a fix of kind number, formula, typo or table
   took it away; the numbers such fixes took away are listed.
6. The Korean notes of the fixes and the slide errors are Korean and pass the site's copy rules
   (see_also.copy_problems); the slide text itself is quoted material and is exempt.
7. The fix folder holds only <id>.txt and <id>.json of decks that have a record; a "@@ same" names a page that exists.
The last line is "OK: <counts>"; on a failure the script lists the problems and exits non-zero.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

import fix_tools

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "site"))
import see_also  # noqa: E402  (the copy rules of the site's Korean text)

HANGUL = re.compile("[가-힣]")


def spans(numbers: list[int]) -> str:
    """[1, 2, 3, 7] as '1-3, 7'."""
    out, start = [], None
    for k, n in enumerate(numbers):
        if start is None:
            start = n
        if k + 1 == len(numbers) or numbers[k + 1] != n + 1:
            out.append(str(start) if start == n else f"{start}-{n}")
            start = None
    return ", ".join(out)


def check_deck(deck_id: str) -> tuple[list[str], dict | None, list[str]]:
    """(problems, the build of the deck or None, numbers that fixes took away as 'p<n> <number> (<kind>)')."""
    folder = fix_tools.FIXED
    where = f"fixed/{deck_id}"
    if not (fix_tools.DATA / f"{deck_id}.json").exists():
        return [f"{where}: no deck {deck_id!r} (no data/{deck_id}.json)"], None, []
    record = fix_tools.load_record(deck_id)
    if not (folder / f"{deck_id}.txt").exists():
        return [f"{where}.txt is missing"], None, []
    problems: list[str] = []
    try:
        data = fix_tools.build_deck(deck_id, folder)
    except fix_tools.FixError as e:
        return [str(e)], None, []
    unread = [p["n"] for p in data["pages"] if not p["read"]]
    if unread:
        problems.append(f"{where}.txt: no block for pages {spans(unread)} (every page gets its '@ <n>' line, "
                        "also a page that needs nothing)")
    built = folder / f"{deck_id}.json"
    if not built.exists():
        problems.append(f"{where}.json is missing; run fix_tools.py build {deck_id}")
    else:
        old = json.loads(built.read_text(encoding="utf-8"))
        if old.get("sha256") != record["sha256"]:
            problems.append(f"{where}.json corrects another version of {record['file']}: the deck's PDF changed "
                            "after the corrections were made, so they are stale; correct the deck again")
        elif fix_tools.without_date(old) != fix_tools.without_date(data):
            keys = sorted(k for k in set(old) | set(data) if k not in ("date", "pages") and old.get(k) != data.get(k))
            pages = [p["n"] for p, q in zip(data["pages"], old.get("pages", []), strict=False) if p != q]
            parts = [", ".join(keys)] if keys else []
            parts += [f"pages {spans(pages)}"] if pages else []
            problems.append(f"{where}.json is not what fix_tools.py build {deck_id} writes now (differs in "
                            f"{'; '.join(parts) or 'its layout'}); build it again")
    went: list[str] = []
    for page in data["pages"]:
        n, raw = page["n"], record["pages"][page["n"] - 1]["text"]
        if page["fixes"] and not page["notex"]:
            try:
                fix_tools.segments(page["text"])
            except fix_tools.TexError as e:
                problems.append(f"{where} p{n}: {e}")
        gone = Counter(fix_tools.NUMBER.findall(raw)) - Counter(fix_tools.NUMBER.findall(page["text"]))
        taken: Counter = Counter()
        for f in page["fixes"]:
            if f["kind"] in fix_tools.NUMBER_KINDS:
                taken += Counter(fix_tools.NUMBER.findall(f["old"]))
        lost = gone - taken
        if lost:
            problems.append(f"{where} p{n}: the numbers {sorted(lost.elements())} of the raw text are gone, and no fix "
                            f"of kind {', '.join(fix_tools.NUMBER_KINDS)} took them away")
        for number in sorted((gone & taken).elements()):
            kinds = sorted({f["kind"] for f in page["fixes"] if f["kind"] in fix_tools.NUMBER_KINDS
                            and number in fix_tools.NUMBER.findall(f["old"])})
            went.append(f"p{n} {number} ({', '.join(kinds)})")
        for k, f in enumerate(page["fixes"], 1):
            if f["note"]:
                problems += note_problems(f["note"], f"{where} p{n} fix {k} note")
        if page.get("same_as"):
            target = fix_tools.DATA / f"{page['same_as']['deck']}.json"
            pages = json.loads(target.read_text(encoding="utf-8"))["page_count"] if target.exists() else 0
            if not 1 <= page["same_as"]["page"] <= pages:
                problems.append(f"{where} p{n}: '@@ same' names {page['same_as']}, a page that does not exist")
    for e in data["slide_errors"]:
        problems += note_problems(e["note"], f"{where} p{e['page']} slide error")
    return problems, data, went


def note_problems(note: str, where: str) -> list[str]:
    out = [] if HANGUL.search(note) else [f"{where}: the note is not Korean: {note!r}"]
    return out + see_also.copy_problems(note, where, sentences=note.endswith("."))


def folder_problems() -> list[str]:
    folder = fix_tools.FIXED
    if not folder.exists():
        return []
    out = []
    for f in sorted(folder.iterdir()):
        if f.is_dir() or f.suffix not in (".txt", ".json"):
            out.append(f"{f.as_posix()}: the fix folder holds only <id>.txt and <id>.json")
        elif not (fix_tools.DATA / f"{f.stem}.json").exists() or f.stem in ("search", "covers"):
            out.append(f"{f.as_posix()}: no deck {f.stem!r} has a record in data/")
    return out


def check(ids: list[str] | None = None) -> tuple[list[str], list[str], dict]:
    """(problems, a line per deck, totals) for the named decks, or for every deck in the fix folder."""
    ids = list(ids) if ids else fix_tools.fixed_ids()
    problems = folder_problems()
    lines: list[str] = []
    totals = Counter()
    for deck_id in ids:
        found, data, went = check_deck(deck_id)
        problems += found
        if data is None:
            continue
        c = data["counts"]
        totals.update(decks=1, pages=c["pages"], read=c["read"], fixed=c["fixed"], fixes=c["fixes"],
                      formulas=c["formulas"], pictures=c["pictures"], slide_errors=c["slide_errors"])
        kinds = ", ".join(f"{k} {v}" for k, v in c["kinds"].items()) or "none"
        lines.append(f"{deck_id}: {c['read']} of {c['pages']} pages read, {c['fixed']} with fixes, {c['fixes']} fixes "
                     f"({kinds}), {c['formulas']} formulas, {c['pictures']} pictures, {c['slide_errors']} slide errors")
        if went:
            lines.append(f"{deck_id}: {len(went)} numbers taken away by fixes: " + "; ".join(went[:30])
                         + (" ..." if len(went) > 30 else ""))
    return problems, lines, dict(totals)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("ids", nargs="*")
    ap.add_argument("--fixed", help="the folder of the fix files (default SP/decks/fixed)")
    args = ap.parse_args()
    if args.fixed:
        fix_tools.FIXED = Path(args.fixed).resolve()
    problems, lines, t = check(args.ids)
    for line in lines:
        print(line)
    if problems:
        print("\n".join(problems))
        print(f"{len(problems)} problems")
        return 1
    if not t:
        print("OK: 0 decks (no deck has corrected text)")
    else:
        print(f"OK: {t['decks']} decks, {t['read']} pages read, {t['fixed']} with fixes, {t['fixes']} fixes, "
              f"{t['formulas']} formulas, {t['pictures']} pictures, {t['slide_errors']} slide errors")
    return 0


if __name__ == "__main__":
    sys.exit(main())
