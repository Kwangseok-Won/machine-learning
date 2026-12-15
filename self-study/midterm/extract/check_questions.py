"""Check midterm/data/questions.json (standard library only).

    python -I -X utf8 check_questions.py [questions.json] [--raw <raw dir>] [--pdf <questions.pdf> <answers.pdf>]

Checks:
- 300 questions numbered 1 to 300 in order, each in the part whose range holds it;
- four non-empty, distinct options per question and an answer from 1 to 4;
- the answer table of the answer PDF (pages 1 to 3) equals the per-question answers;
- the questions PDF and the answer PDF print the same stem, code, options and tag
  (questions_pdf_differences is empty);
- every chapter tag lies inside the scope of its part, and the counts per chapter equal
  the counts recorded on 2026-12-07 (every chapter in scope has questions);
- no stray characters (U+FFFD, control characters) and no leftover tag in a stem.
With --raw it parses the raw PDFium dumps again with parse.py and requires the same JSON
(apart from the time stamp). With --pdf it compares the sha256 of the two PDFs.
The last line is "OK: <counts>"; any failure exits with status 1.
"""

import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT = HERE.parent / "data" / "questions.json"
SCOPE = re.compile(r"(\d)권 (\d+)~(\d+)장")
STRAY = re.compile(r"[�\x00-\x08\x0b-\x1f\x7f]")

# Questions per chapter, counted from the tags on 2026-12-07 (book -> counts of chapter 1, 2, ...).
EXPECTED = {
    1: [5, 6, 7, 7, 7, 7, 7, 7, 7, 8, 6, 7, 6, 4, 7, 5, 5, 4, 4, 4],
    2: [3, 4, 3, 3, 4, 4, 3, 4, 4, 3, 3, 4, 2, 2, 2, 2, 2, 2, 2, 2, 2],
    3: [10] * 12,
}

failures = []


def fail(message):
    failures.append(message)


def check_structure(data):
    qs = data["questions"]
    if [q["n"] for q in qs] != list(range(1, 301)):
        fail("questions are not numbered 1 to 300 in order")
    parts = {p["id"]: p for p in data["parts"]}
    if [p["id"] for p in data["parts"]] != ["I", "II", "III", "IV"]:
        fail(f"parts are {list(parts)}")
    covered = sorted(
        n for p in data["parts"] for n in range(p["range"][0], p["range"][1] + 1)
    )
    if covered != list(range(1, 301)):
        fail("the part ranges do not cover 1 to 300 exactly once")
    for p in data["parts"]:
        if (
            p["scope_pdf"].split(" (")[0] != p["scope"]
            or p["scope"] not in p["heading_pdf"]
        ):
            fail(
                f"part {p['id']}: scope {p['scope']!r} differs from the printed heading"
            )
        count = p["range"][1] - p["range"][0] + 1
        if not p["heading_pdf"].endswith(f"· {count}문항"):
            fail(f"part {p['id']}: heading does not say {count} questions")
    for q in qs:
        n = q["n"]
        part = parts.get(q["part"])
        if part is None or not part["range"][0] <= n <= part["range"][1]:
            fail(f"{n}: part {q['part']} does not hold it")
        opts = q["options"]
        if len(opts) != 4 or not all(isinstance(o, str) and o.strip() for o in opts):
            fail(f"{n}: options are not four non-empty strings")
        elif len(set(opts)) != 4:
            fail(f"{n}: two options are the same")
        if q["answer"] not in (1, 2, 3, 4):
            fail(f"{n}: answer {q['answer']!r}")
        if not q["stem"].strip() or not q["explanation"].strip():
            fail(f"{n}: empty stem or explanation")
        if q["code"] is not None and not q["code"].strip():
            fail(f"{n}: empty code block")
        if re.search(r"\(\d권 \d+장\)", q["stem"]):
            fail(f"{n}: the chapter tag is still in the stem")
        texts = [q["stem"], q["code"] or "", q["explanation"], *opts]
        if any(STRAY.search(t) for t in texts):
            fail(f"{n}: stray character")
        pages = q["pages"]
        if not (
            1 <= pages["questions"] <= data["source"]["pages"]["questions_pdf"]
            and 3 <= pages["answers"] <= data["source"]["pages"]["answers_pdf"]
        ):
            fail(f"{n}: page numbers {pages}")
        if not isinstance(q["notes"], list) or not all(
            isinstance(x, str) for x in q["notes"]
        ):
            fail(f"{n}: notes are not a list of strings")


def check_answers(data):
    table = data["source"]["answer_table"]["answers"]
    keyed = [q["answer"] for q in data["questions"]]
    if table != keyed:
        wrong = [
            i + 1 for i, (a, b) in enumerate(zip(table, keyed, strict=False)) if a != b
        ]
        fail(
            f"answer table differs from the per-question answers (length {len(table)}; at {wrong[:10]})"
        )


def check_pdfs_agree(data):
    diffs = data["source"]["questions_pdf_differences"]
    if diffs:
        fail(
            f"the two PDFs differ in {len(diffs)} fields, first at question {diffs[0]['n']}"
        )


def check_chapters(data):
    counts = Counter()
    for q in data["questions"]:
        part = next(p for p in data["parts"] if p["id"] == q["part"])
        book, first, last = map(int, SCOPE.fullmatch(part["scope"]).groups())
        if q["book"] != book or not first <= q["chapter"] <= last:
            fail(
                f"{q['n']}: tag ({q['book']}권 {q['chapter']}장) is outside {part['scope']}"
            )
        counts[q["book"], q["chapter"]] += 1
    for book, expected in EXPECTED.items():
        got = [counts[book, c] for c in range(1, len(expected) + 1)]
        if got != expected:
            fail(f"book {book}: questions per chapter {got}, recorded {expected}")
    extra = sorted(
        k for k in counts if k[0] not in EXPECTED or k[1] > len(EXPECTED[k[0]])
    )
    if extra:
        fail(f"chapters outside the recorded counts: {extra}")
    return counts


def check_raw(data, raw_dir):
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(HERE))
    import parse

    raws, parsed = parse.parse_all(raw_dir)
    table = parse.parse_table(parse.table_rows(raws["answers"]))
    again = parse.assemble(raws, parsed, table, data["source"]["made"])
    if json.loads(json.dumps(again, ensure_ascii=False)) != data:
        fail("parsing the raw dumps again gives a different questions.json")


def check_pdf_hashes(data, questions_pdf, answers_pdf):
    for key, path in (("questions_pdf", questions_pdf), ("answers_pdf", answers_pdf)):
        digest = hashlib.sha256(Path(path).read_bytes()).hexdigest()
        if digest != data["source"]["sha256"][key]:
            fail(f"{key}: sha256 differs from the one recorded")


def main():
    args = sys.argv[1:]
    raw_dir = pdfs = None
    if "--raw" in args:
        i = args.index("--raw")
        raw_dir = args[i + 1]
        del args[i : i + 2]
    if "--pdf" in args:
        i = args.index("--pdf")
        pdfs = args[i + 1 : i + 3]
        del args[i : i + 3]
    path = Path(args[0]) if args else DEFAULT
    data = json.loads(path.read_text(encoding="utf-8"))

    check_structure(data)
    check_answers(data)
    check_pdfs_agree(data)
    counts = check_chapters(data)
    if raw_dir:
        check_raw(data, raw_dir)
    if pdfs:
        check_pdf_hashes(data, *pdfs)

    if failures:
        for message in failures:
            print("FAIL:", message)
        print(f"{len(failures)} failures")
        sys.exit(1)
    qs = data["questions"]
    answers = Counter(q["answer"] for q in qs)
    per_part = Counter(q["part"] for q in qs)
    extras = [
        x for x, on in (("re-parse equal", raw_dir), ("sha256 equal", pdfs)) if on
    ]
    print(
        f"OK: {len(qs)} questions ("
        + ", ".join(f"{p} {per_part[p]}" for p in ("I", "II", "III", "IV"))
        + f"), {4 * len(qs)} options, answers "
        + " ".join(f"{k}:{answers[k]}" for k in (1, 2, 3, 4))
        + f", answer table equal, 0 PDF differences, {len(counts)} chapters in scope, "
        f"{sum(q['code'] is not None for q in qs)} code blocks, "
        f"{sum(bool(q['notes']) for q in qs)} questions with notes"
        + "".join(", " + x for x in extras)
    )


if __name__ == "__main__":
    main()
