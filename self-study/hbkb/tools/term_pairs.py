"""List every Korean term with an English term in parentheses in the study pages' sources.

The learner-facing Korean writes the English term in parentheses at its first use, for example
야코비안(Jacobian). This scanner finds such pairs (a Korean word or phrase directly followed by a parenthesis
that starts with a Latin letter) and writes hbkb/work/our_terms.tsv: file, line, the Korean words before the
parenthesis (up to 30 characters), the text inside the parenthesis, and the line's text around it.

It is a finder, not a judge: a parenthesis can also hold a code name, a file name or a note. The stage that
uses the list decides which rows are term pairs.

usage: python term_pairs.py [glob ...]   (globs relative to self-study/; the default covers the robotics notes,
                                          the depth page's content and the midterm content)
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SP = HERE.parent.parent
DEFAULT = ["robotics/*/notes.md", "depth/content/*.html", "midterm/content/*.md"]
PAIR = re.compile(r"([가-힣][가-힣A-Za-z0-9 ·\-]{0,29}?)\(([A-Za-z][^()\n]{0,80})\)")


def main() -> None:
    globs = sys.argv[1:] or DEFAULT
    rows = ["file\tline\tkorean\tinside\tcontext"]
    files = sorted({p for g in globs for p in SP.glob(g)})
    for path in files:
        rel = path.relative_to(SP).as_posix()
        for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            for m in PAIR.finditer(line):
                start = max(0, m.start() - 20)
                ctx = line[start:m.end() + 20].replace("\t", " ")
                rows.append("\t".join([rel, str(n), m.group(1).strip(), m.group(2).strip(), ctx]))
    out = HERE.parent / "work" / "our_terms.tsv"
    out.parent.mkdir(exist_ok=True)
    out.write_text("\n".join(rows) + "\n", encoding="utf-8")
    print(f"OK: {len(rows) - 1} pairs in {len(files)} files -> {out}")


if __name__ == "__main__":
    main()
