"""Prove that a rebuild with build_notebooks.py --from-pages changed no notebook cell.

python -X utf8 same_cells.py <folder with the notebook pages before> [<folder after>]     (default after: out/)

Reads notebooks1.html to notebooks5.html of both folders with its own reader (not the builder's) and compares, cell
by cell and byte for byte:
- a text cell: the HTML inside it;
- a code cell: the execution count, the code as text (what a reader sees and copies; its colours may change) and the
  HTML of the saved outputs;
- the pictures in nb-img/.
A cell that differs is accepted only when the difference is exactly the builder's masks (names of persons and lines
of Programmers statements, mask_names() and cut_statements() of build_notebooks.py); these cells are listed. Anything
else is a FAIL. Last line: ALL CELLS THE SAME, with the number of masked cells, or the number of failures.
"""

from __future__ import annotations

import hashlib
import html
import importlib.util
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
PAGES = [f"notebooks{i}.html" for i in range(1, 6)]
TAG = re.compile(r"<(/?)([a-z][a-z0-9]*)\b[^>]*>")


def inner(text: str, start: int) -> tuple[str, int]:
    """The HTML inside the element whose start tag begins at `start`, and the offset after its end tag."""
    first = TAG.match(text, start)
    depth = 0
    for m in TAG.finditer(text, start):
        if m.group(2) != first.group(2):
            continue
        depth += -1 if m.group(1) else 1
        if depth == 0:
            return text[first.end():m.start()], m.end()
    raise SystemExit(f"same_cells.py: an element at {start} never ends")


def text_of(markup: str) -> str:
    """The text of a <pre>: tags out, references resolved, the first line break dropped as an HTML parser does."""
    return html.unescape(re.sub(r"<[^>]+>", "", markup)).removeprefix("\n")


def cells_of(folder: Path) -> dict:
    """{(notebook, cell index): (kind, count, code text, outputs or text HTML)} of the pages in a folder."""
    out = {}
    for name in PAGES:
        page = (folder / name).read_bytes().decode("utf-8")
        for m in re.finditer(r'<section class="nb" data-nb="([^"]+)">', page):
            section, _end = inner(page, m.start())
            at = 0
            index = 0
            while (start := section.find('<div class="cell ', at)) >= 0:
                cell, at = inner(section, start)
                if section.startswith('<div class="cell md">', start):
                    out[m.group(1), index] = ("text", "", "", inner(cell, cell.index('<div class="mdb">'))[0])
                else:
                    count = re.search(r'<span class="pr">In \[([^\]]*)\]:</span>', cell).group(1)
                    code = inner(cell, cell.index('<pre class="nbcode">'))[0]
                    outputs = inner(cell, cell.index('<div class="couts">'))[0] if '<div class="couts">' in cell else ""
                    out[m.group(1), index] = ("code", count, text_of(code), outputs)
                index += 1
    return out


def fingerprint(cells: dict) -> str:
    return hashlib.sha256("\x00".join("\x01".join([*map(str, k), *v]) for k, v in cells.items()).encode("utf-8")).hexdigest()


def main(argv: list) -> int:
    if not argv:
        print(__doc__)
        return 2
    before_dir, after_dir = Path(argv[0]), Path(argv[1]) if len(argv) > 1 else HERE / "out"
    spec = importlib.util.spec_from_file_location("build_notebooks", HERE / "build_notebooks.py")
    build = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(build)
    before, after = cells_of(before_dir), cells_of(after_dir)
    fails, masked = [], []
    if list(before) != list(after):
        fails.append(f"the cells or their order: {len(before)} before, {len(after)} after")
    for key, old in before.items():
        new = after.get(key)
        if new is None or new == old:
            continue
        kind, count, code, shown = old
        if new == (kind, count, build.cut_statements(build.mask_names(code)), build.mask_names(shown)):
            masked.append(f"{key[0]} cell {key[1]}")
        else:
            fails.append(f"{key[0]} cell {key[1]} differs")
    pictures = {f.name: hashlib.sha256(f.read_bytes()).hexdigest() for f in (before_dir / "nb-img").glob("*.png")}
    for name, digest in pictures.items():
        f = after_dir / "nb-img" / name
        if not f.exists() or hashlib.sha256(f.read_bytes()).hexdigest() != digest:
            fails.append(f"picture {name}")
    code = sum(1 for v in before.values() if v[0] == "code")
    print(f"{len(before)} cells ({code} code, {len(before) - code} text), {len(pictures)} pictures compared")
    print(f"sha256 of all cells: before {fingerprint(before)}")
    print(f"                     after  {fingerprint(after)}")
    print(f"masked by the builder ({len(masked)}): {', '.join(masked) if masked else 'none'}")
    for what in fails:
        print("FAIL:", what)
    if fails:
        print(f"{len(fails)} FAILURES")
        return 1
    print(f"ALL CELLS THE SAME, except the {len(masked)} masked ones" if masked else "ALL CELLS THE SAME")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
