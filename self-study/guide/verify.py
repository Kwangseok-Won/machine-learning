"""verify.py - answer-key check for the problem ladder.

Parses the sample table of every saved Programmers lesson page in ./lessons
and runs the matching function s<id> from solutions.py on every sample row.

Those pages are not in git. Run it like this (isolated mode, because they
are downloaded files):

    python -I -B -X utf8 verify.py            # run all samples, short summary
    python -I -B -X utf8 verify.py --list     # id, level, title, headers, row count
    python -I -B -X utf8 verify.py --show ID  # parsed sample rows of one lesson
    python -I -B -X utf8 verify.py --json     # machine-readable result on stdout
"""
import ast
import copy
import importlib.util
import json
import os
import re
import sys
from html.parser import HTMLParser

HERE = os.path.dirname(os.path.abspath(__file__))
LESSON_DIR = os.path.join(HERE, "lessons")
RESULT_NAMES = ("return", "result", "answer")
PAGE_ATTRS = ("data-lesson-id", "data-lesson-title", "data-challenge-level")


class _Page(HTMLParser):
    """Collects the lesson attributes and every table (header + body rows)."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.attrs = {}
        self.tables = []
        self._table = None
        self._row = None
        self._kinds = None
        self._cell = None
        self._kind = None

    def handle_starttag(self, tag, attrs):
        for key, value in attrs:
            if key in PAGE_ATTRS and key not in self.attrs and value is not None:
                self.attrs[key] = value
        if tag == "table":
            self._table = {"head": [], "rows": []}
        elif tag == "tr" and self._table is not None:
            self._row, self._kinds = [], []
        elif tag in ("th", "td") and self._row is not None:
            self._cell, self._kind = [], tag
        elif tag == "br" and self._cell is not None:
            self._cell.append("\n")

    def handle_endtag(self, tag):
        if tag in ("th", "td") and self._cell is not None:
            self._row.append("".join(self._cell).strip())
            self._kinds.append(self._kind)
            self._cell = None
        elif tag == "tr" and self._row is not None:
            if self._row:
                is_head = all(k == "th" for k in self._kinds)
                if is_head and not self._table["head"] and not self._table["rows"]:
                    self._table["head"] = self._row
                else:
                    self._table["rows"].append(self._row)
            self._row = None
        elif tag == "table" and self._table is not None:
            self.tables.append(self._table)
            self._table = None

    def handle_data(self, data):
        if self._cell is not None:
            self._cell.append(data)


def lesson_path(lesson_id):
    return os.path.join(LESSON_DIR, "lesson_%d.html" % int(lesson_id))


def lesson_ids():
    ids = []
    for name in os.listdir(LESSON_DIR):
        m = re.fullmatch(r"lesson_(\d+)\.html", name)
        if m:
            ids.append(int(m.group(1)))
    return sorted(ids)


def parse_page(lesson_id):
    """Returns {"id", "title", "level", "head", "rows"} read from the saved page."""
    with open(lesson_path(lesson_id), encoding="utf-8") as f:
        text = f.read()
    page = _Page()
    page.feed(text)
    page.close()
    title = page.attrs.get("data-lesson-title")
    level = page.attrs.get("data-challenge-level")
    page_id = page.attrs.get("data-lesson-id")
    if title is None or level is None or page_id is None:
        raise ValueError("lesson %s: missing data attributes %r" % (lesson_id, page.attrs))
    if int(page_id) != int(lesson_id):
        raise ValueError("lesson %s: page says id %s" % (lesson_id, page_id))
    sample = None
    for table in page.tables:
        if table["head"] and table["head"][-1].strip().lower() in RESULT_NAMES:
            sample = table
            break
    if sample is None:
        raise ValueError("lesson %s: no sample table found" % lesson_id)
    return {
        "id": int(lesson_id),
        "title": title.strip(),
        "level": int(level),
        "head": [h.strip() for h in sample["head"]],
        "rows": sample["rows"],
    }


_WORDS = {"true": "True", "false": "False", "null": "None"}
# A few pages print string samples without quotes (12973 shows baabaa, cdcd).
# A cell made only of letters can only be a string, so it is read as one and
# the lesson gets a note; anything else that is not a literal stays an error.
BARE_WORD = re.compile(r"[A-Za-z]+")


def is_bare_word(text):
    t = text.replace("\xa0", " ").strip()
    return bool(BARE_WORD.fullmatch(t)) and t not in _WORDS


def to_value(text):
    """Turns one table cell (a Python-like literal, true/false lowercase) into a value."""
    if is_bare_word(text):
        return text.replace("\xa0", " ").strip()
    t = text.replace(" ", " ").strip()
    out = []
    quote = None
    i = 0
    while i < len(t):
        ch = t[i]
        if quote:
            out.append(ch)
            if ch == "\\" and i + 1 < len(t):
                out.append(t[i + 1])
                i += 1
            elif ch == quote:
                quote = None
            i += 1
            continue
        if ch in "\"'":
            quote = ch
            out.append(ch)
            i += 1
            continue
        m = re.match(r"(true|false|null)\b", t[i:])
        if m and (i == 0 or not (t[i - 1].isalnum() or t[i - 1] == "_")):
            out.append(_WORDS[m.group(1)])
            i += len(m.group(1))
            continue
        out.append(ch)
        i += 1
    return ast.literal_eval("".join(out))


def normalize(value):
    """Tuples become lists so that results compare by content."""
    if isinstance(value, (list, tuple)):
        return [normalize(v) for v in value]
    return value


def same(got, want):
    got, want = normalize(got), normalize(want)
    if isinstance(got, bool) != isinstance(want, bool):
        return False
    return got == want


def load_solutions():
    spec = importlib.util.spec_from_file_location("solutions", os.path.join(HERE, "solutions.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def run_all(solutions=None):
    """Runs every sample row. Returns a list of per-lesson result dicts."""
    if solutions is None:
        solutions = load_solutions()
    results = []
    for lesson_id in lesson_ids():
        res = {"id": lesson_id, "title": None, "level": None, "rows": 0, "passed": 0, "errors": [], "notes": []}
        try:
            page = parse_page(lesson_id)
        except Exception as exc:  # report, never hide
            res["errors"].append("parse: %s" % exc)
            results.append(res)
            continue
        res["title"], res["level"], res["rows"] = page["title"], page["level"], len(page["rows"])
        func = getattr(solutions, "s%d" % lesson_id, None)
        if func is None:
            res["errors"].append("no function s%d" % lesson_id)
            results.append(res)
            continue
        if not page["rows"]:
            res["errors"].append("sample table has no rows")
        for n, row in enumerate(page["rows"], 1):
            if len(row) != len(page["head"]):
                res["errors"].append("row %d: %d cells for %d headers" % (n, len(row), len(page["head"])))
                continue
            bare = [cell for cell in row if is_bare_word(cell)]
            if bare:
                res["notes"].append("row %d: unquoted cells read as strings: %s" % (n, ", ".join(bare)))
            try:
                values = [to_value(cell) for cell in row]
            except Exception as exc:
                res["errors"].append("row %d: cell not a literal (%s)" % (n, exc))
                continue
            args, want = values[:-1], values[-1]
            try:
                got = func(*copy.deepcopy(args))
            except Exception as exc:
                res["errors"].append("row %d: %s: %s" % (n, type(exc).__name__, exc))
                continue
            if same(got, want):
                res["passed"] += 1
            else:
                res["errors"].append("row %d: got %r, want %r" % (n, got, want))
        results.append(res)
    return results


def main(argv):
    if "--list" in argv:
        for lesson_id in lesson_ids():
            try:
                p = parse_page(lesson_id)
                print("%6d  Lv.%d  %s  | %s | rows=%d" % (p["id"], p["level"], p["title"], ", ".join(p["head"]), len(p["rows"])))
            except Exception as exc:
                print("%6d  PARSE ERROR: %s" % (lesson_id, exc))
        return 0
    if "--show" in argv:
        lesson_id = int(argv[argv.index("--show") + 1])
        p = parse_page(lesson_id)
        print(p["id"], "Lv.%d" % p["level"], p["title"], p["head"])
        for row in p["rows"]:
            print("  ", [cell if len(cell) <= 160 else cell[:157] + "..." for cell in row])
        return 0
    results = run_all()
    rows = sum(r["rows"] for r in results)
    passed = sum(r["passed"] for r in results)
    clean = [r for r in results if not r["errors"] and r["rows"] > 0 and r["passed"] == r["rows"]]
    if "--json" in argv:
        print(json.dumps({"lessons": len(results), "clean": len(clean), "rows": rows, "passed": passed,
                          "results": results}, ensure_ascii=False))
        return 0 if len(clean) == len(results) else 1
    for r in results:
        if r["errors"]:
            print("FAIL %6d %s (%d/%d)" % (r["id"], r["title"], r["passed"], r["rows"]))
            for e in r["errors"][:5]:
                print("       " + (e if len(e) <= 300 else e[:297] + "..."))
        for note in r["notes"]:
            print("NOTE %6d %s: %s" % (r["id"], r["title"], note))
    levels = {}
    for r in results:
        levels[r["level"]] = levels.get(r["level"], 0) + 1
    print("lessons: %d  fully passing: %d  sample rows: %d  passed: %d" % (len(results), len(clean), rows, passed))
    print("levels:", ", ".join("Lv.%s=%d" % (k, levels[k]) for k in sorted(levels, key=str)))
    return 0 if len(clean) == len(results) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
