"""Formulas of the drawn decks as TeX for MathJax (the learner, 2026-12-23: "MathJax 적용").

The drawn pages (SP/decks/redrawn/<id>.json) write a formula with letters: γ^k, G_(t+1), √(dx² + dy²). The table
SP/decks/read/tex.tsv says for each of them how it is written in TeX. decks_site.py calls apply() while it writes a
viewer: the formula keeps its letters and gets the TeX beside them (data-tex), and tex.js sets it with MathJax when it
comes near the screen. Without MathJax the letters stay, so nothing depends on it.

Columns of the table, separated by tabs: kind (line: a formula line of its own, p.fx; in: a formula in running text),
decks (* or ids separated by blanks), the letters as the page has them (with <sub> and <sup> where the page has them),
the TeX. A line without TeX is no formula (a letter of a map, a sentence in a box).

python -X utf8 tex.py            lists formula lines without a row, rows that no page uses, and the number set per deck;
                                 last line OK, or exit code 1
"""

from __future__ import annotations

import html
import json
import re
import sys
from pathlib import Path

DECKS = Path(__file__).resolve().parents[1]
TABLE = DECKS / "read" / "tex.tsv"
LINE = re.compile(r'<p class="fx([^"]*)">(.*?)</p>', re.DOTALL)
TAG = re.compile(r"(<[^>]+>)")
SKIP = ("svg", "pre", "code")


def rows() -> list[tuple[str, str, str, str]]:
    out = []
    for n, line in enumerate(TABLE.read_text(encoding="utf-8").splitlines(), 1):
        if not line or line.startswith("#"):
            continue
        cells = line.split("\t")
        if len(cells) != 4 or cells[0] not in ("line", "in") or (cells[0] == "in" and not cells[3]):
            raise SystemExit(f"tex.tsv:{n}: four columns are needed: kind, decks, letters, TeX")
        if cells[3].count("{") != cells[3].count("}"):
            raise SystemExit(f"tex.tsv:{n}: the braces of the TeX do not match")
        out.append(tuple(cells))
    return out


class Table:
    """The rows for one deck, and what they were used for."""

    def __init__(self, deck: str, table: list | None = None) -> None:
        mine = [r for r in (table if table is not None else rows()) if r[1] == "*" or deck in r[1].split()]
        self.line = {r[2]: r[3] for r in mine if r[0] == "line"}
        self.text = {r[2]: r[3] for r in mine if r[0] == "in"}
        self.used, self.missing, self.count = set(), [], 0
        words = sorted(self.text, key=len, reverse=True)
        # A row is a formula of its own only where no letter goes on at its ends (r_t in r_true is none); behind a number
        # a unit may stand (0.447m/s), but no further digit.
        self.rx = re.compile("|".join(
            (r"(?<![A-Za-z0-9_^])" if re.match(r"[A-Za-z0-9]", w) else "") + re.escape(w)
            + (r"(?![0-9^]|\.[0-9])" if w[-1].isdigit() else r"(?![A-Za-z0-9_^])" if re.search(r"[A-Za-z]$", w) else "")
            for w in words)) if words else None

    def _line(self, m: re.Match) -> str:
        key = html.unescape(m.group(2))
        if key not in self.line:
            self.missing.append(key)
            return m.group(0)
        self.used.add(("line", key))
        if not self.line[key]:
            return m.group(0)
        self.count += 1
        return f'<p class="fx{m.group(1)}" data-tex="{html.escape(self.line[key])}"><span class="tx-p">{m.group(2)}</span></p>'

    def _word(self, m: re.Match) -> str:
        self.used.add(("in", m.group(0)))
        self.count += 1
        return f'\0{html.escape(self.text[m.group(0)])}\1{m.group(0)}\2'

    @staticmethod
    def _span(m: re.Match) -> str:
        """The formula with its letters; what is written onto it (γ^k로) stays on the same line."""
        one = f'<span class="tx" data-tex="{html.unescape(m.group(1))}"><span class="tx-p">{m.group(2)}</span></span>'
        return f'<span class="tx-w">{one}{m.group(3)}</span>' if m.group(3) else one

    def apply(self, page: str) -> str:
        page = LINE.sub(self._line, page)
        if not self.rx or not any(w in letters for letters in (html.unescape(page),) for w in self.text):
            return page
        out, deep, shut = [], [], None
        for part in TAG.split(page):
            if part.startswith("<") and part.endswith(">"):
                name = re.match(r"</?([a-z0-9]+)", part)
                tag = name.group(1) if name else ""
                if shut is None and not part.startswith("</") and (tag in SKIP or 'class="src"' in part or "data-tex=" in part):
                    shut = tag
                    deep = [tag]
                elif shut and tag == shut and not part.endswith("/>"):
                    deep = deep[:-1] if part.startswith("</") else [*deep, tag]
                    if not deep:
                        shut = None
                out.append(part)
            elif shut or not part:
                out.append(part)
            else:
                t = html.escape(self.rx.sub(self._word, html.unescape(part)), quote=False)
                t = re.sub("\0([^\1]*)\1([^\2]*)\2([가-힣]{1,6}[.,)]{0,2}|[.,)]{1,2})?", self._span, t)
                out.append(t)
        return "".join(out)


def main() -> None:
    table, used, bad = rows(), set(), 0
    for path in sorted((DECKS / "redrawn").glob("*.json")):
        t = Table(path.stem, table)
        for n, page in enumerate(json.loads(path.read_text(encoding="utf-8"))["pages"], 1):
            t.missing = []
            t.apply(page["html"])
            for key in t.missing:
                bad += 1
                print(f"{path.stem} {n}: a formula line without a row: {key}")
        used |= t.used
        if t.count:
            print(f"{path.stem}: {t.count}", end="  ")
    print()
    for kind, _decks, key, _tex in table:
        if (kind, key) not in used:
            print(f"no page uses the row: {kind} {key}")
    if bad:
        sys.exit(f"{bad} formula lines have no row in tex.tsv")
    print(f"OK: {len(table)} rows")


if __name__ == "__main__":
    main()
