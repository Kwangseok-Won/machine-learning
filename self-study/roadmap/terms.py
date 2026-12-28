"""The term table terms.tsv applied to text (standard library only).

    table = Terms.load()                    the table; Terms.load({"frame": "좌표계"}) with the changes of one lesson
    table.to_korean(text)                   English terms to the course's Korean words, particles fitted
    table.add_glosses(lines)                정책을 -> 정책(policy)을 at the first use of each term
    table.missing_glosses(lines)            first uses in running text that lack the English
    table.english_left(text)                (mapped terms written in English, English words the table does not know)
    protect(text) / restore(text, kept)     formulas, code, addresses and tags out of the way of all of this

`lines` are the lines of an adapted lesson: a paragraph, a list item or a table row stands on one line. Running text is
what a reader reads in order: paragraphs, list items and answers, not headings, tables, figures and fold titles.
"""
import re
from dataclasses import dataclass
from pathlib import Path

import korean

HERE = Path(__file__).resolve().parent
TABLE = HERE / "terms.tsv"
HANGUL = "가-힣"
OPEN, CLOSE = "\uE000", "\uE001"

# What the term rules never touch: display and inline formulas, code, the target of a link, tags.
PROTECTED = re.compile(r"\\\[.*?\\\]|\\\(.*?\\\)|\$\$.*?\$\$|\$[^$\n]+\$|`[^`\n]+`|\]\([^)\s]*(?: \"[^\"]*\")?\)|\{#[^}]*\}|</?[a-z][^>]*>|https?://\S+", re.DOTALL)
UNIT_WORDS = {"m", "cm", "mm", "km", "kg", "g", "s", "ms", "rad", "fps", "x", "y", "z", "a", "b", "o", "u", "v", "w", "n", "i", "j", "k", "t", "d", "p", "q", "r", "c", "e", "f", "h"}


def protect(text: str) -> tuple[str, list[str]]:
    kept: list[str] = []

    def stash(m: re.Match) -> str:
        kept.append(m.group(0))
        return f"{OPEN}{len(kept) - 1}{CLOSE}"
    return PROTECTED.sub(stash, text), kept


def restore(text: str, kept: list[str]) -> str:
    while OPEN in text:
        text = re.sub(f"{OPEN}(\\d+){CLOSE}", lambda m: kept[int(m.group(1))], text)
    return text


@dataclass(frozen=True)
class Term:
    en: str
    ko: str                   # "" when the course has no clear Korean word: the English stays
    also: tuple[str, ...]     # other English spellings
    plain: bool               # an everyday word (관절, 차선): no English at its first use, no line in the glossary
    counts: tuple[str, str, str]
    gloss: str                # one line of plain Korean for the glossary
    note: str

    @property
    def forms(self) -> tuple[str, ...]:
        return (self.en, *self.also)


def is_running(line: str) -> bool:
    """Is this line running text? Headings, table rows, figures, code lines, fold tags, formulas and the source line are not."""
    s = line.strip()
    return bool(s) and not s.startswith(("#", "|", "![", "@", "<", "\\[", "---", "> **출처**", "> **자료**"))


# A Korean verb of its own stands where the English is a noun with 하다: freeze 하면 -> 얼리면.
NATIVE_VERBS = {"얼리기": "얼리"}
CONTRACTED = {"해": "려", "했": "렸", "한": "린", "할": "릴", "합": "립", "함": "림"}


def conjugate(stem: str, tail: str) -> str:
    """얼리 + 하면 -> 얼리면, 얼리 + 해서 -> 얼려서."""
    if tail[0] in CONTRACTED:
        return stem[:-1] + CONTRACTED[tail[0]] + tail[1:]
    return stem + tail[1:]


class Terms:
    def __init__(self, terms: list[Term]):
        self.terms = terms
        self.by_form = {form: t for t in terms for form in t.forms}
        self.by_ko: dict[str, Term] = {}
        for t in terms:
            if t.ko:
                self.by_ko.setdefault(t.ko, t)
        forms = sorted(self.by_form, key=len, reverse=True)
        self._english = re.compile(r"(?<![A-Za-z0-9_\-/.])(" + "|".join(re.escape(f) for f in forms) + r")(?![A-Za-z0-9_\-/]|\.[a-z])(\*{0,2}(?:\([^()]*\))?)([" + HANGUL + "]*)")
        self._form = re.compile(r"(?<![A-Za-z0-9_\-/.])(" + "|".join(re.escape(f) for f in forms) + r")(?![A-Za-z0-9_\-/]|\.[a-z])")
        self._korean = re.compile(rf"(?<![{HANGUL}A-Za-z0-9])(" + "|".join(re.escape(k) for k in sorted(self.by_ko, key=len, reverse=True)) + rf")(\*{{0,2}})(\([^()]*\))?([{HANGUL}]*)")

    @classmethod
    def load(cls, changes: dict[str, str] | None = None, path: Path = TABLE) -> "Terms":
        """The table. `changes` holds the words one lesson uses differently ({"frame": "좌표계"}; "" keeps the English)."""
        terms, seen = [], set()
        for number, line in enumerate(path.read_text(encoding="utf-8").rstrip("\n").split("\n")[1:], 2):
            if line.startswith("#"):
                continue
            cells = line.split("\t")
            assert len(cells) == 9, f"{path.name} line {number}: {len(cells)} cells, 9 wanted"
            en, ko, also, first, deck, book, vol2, gloss, note = cells
            assert gloss, f"{path.name} line {number}: {en} has no explanation"
            forms = (en, *[f for f in also.split(";") if f])
            for form in forms:
                assert form not in seen, f"{path.name} line {number}: {form} stands twice"
                seen.add(form)
            if changes and en in changes:
                ko = changes[en]
            terms.append(Term(en, ko, forms[1:], first == "-", (deck, book, vol2), gloss, note))
        unknown = set(changes or {}) - {t.en for t in terms}
        assert not unknown, f"changes for terms that the table does not have: {sorted(unknown)}"
        return cls(terms)

    # ---------------------------------------------------------------- English to Korean
    def to_korean(self, text: str) -> str:
        """Every mapped English term becomes the Korean word; the particle after it takes the form that fits.
        An English explanation right after a Korean word ("시연(demonstration)") stays as it is."""
        def one(m: re.Match) -> str:
            term = self.by_form[m.group(1)]
            before = text[:m.start()]
            if re.search(rf"[{HANGUL}*]\($", before) and text[m.end():m.end() + 1] in ")," and not m.group(3):
                return m.group(0)                                          # already the explanation in brackets
            note, tail = m.group(2), m.group(3)
            if re.search(f"[{HANGUL}]", note):
                note = self.to_korean(note)                                # an explanation in Korean has terms of its own
            if not term.ko:
                return m.group(1) + note + tail
            if tail and not korean.is_tail(tail):
                return term.ko + note + " " + tail
            if term.ko in NATIVE_VERBS and re.match(korean.HADA, tail):
                return conjugate(NATIVE_VERBS[term.ko], tail)
            return term.ko + note + (korean.josa(term.ko, tail) if tail else "")
        return self._english.sub(one, text)

    # ---------------------------------------------------------------- Korean terms and their first use
    def uses(self, text: str):
        """(term, match, has the English) for every Korean term that stands in `text` as a word of its own."""
        for m in self._korean.finditer(text):
            tail = m.group(4)
            if tail and not is_particle(tail):
                continue
            yield self.by_ko[m.group(1)], m, bool(m.group(3) and re.match(r"\([A-Za-z]", m.group(3)))

    def _walk(self, lines: list[str]):
        """(line number, masked line, kept spans, in a fold) for the running text, in reading order."""
        depth = 0
        for number, line in enumerate(lines):
            if is_running(line):
                masked, kept = protect(line)
                yield number, masked, kept, depth > 0
            depth += len(re.findall(r"<details\b", line)) - line.count("</details>")

    def missing_glosses(self, lines: list[str]) -> list[tuple[int, str]]:
        """First uses without their English: the first in reading order, and the first outside folds."""
        found, seen_any, seen_open = [], set(), set()
        for number, masked, _, folded in self._walk(lines):
            for term, _, has in self.uses(masked):
                if term.plain:
                    continue
                first = term.en not in seen_any or (not folded and term.en not in seen_open)
                if first and not has:
                    found.append((number, term.en))
                seen_any.add(term.en)
                if not folded:
                    seen_open.add(term.en)
        return found

    def add_glosses(self, lines: list[str]) -> list[str]:
        """The lines with the English in brackets at every first use that missing_glosses() would report."""
        out, seen_any, seen_open = list(lines), set(), set()
        for number, masked, kept, folded in self._walk(lines):
            pieces, last = [], 0
            for term, m, has in self.uses(masked):
                if not term.plain and (term.en not in seen_any or (not folded and term.en not in seen_open)) and not has:
                    cut = m.end(2)
                    merged = m.group(3) is not None                       # 프레임(기록의 한 장면) -> 프레임(frame, 기록의 한 장면)
                    pieces += [masked[last:cut], f"({term.en}, " if merged else f"({term.en})"]
                    last = cut + merged
                seen_any.add(term.en)
                if not folded:
                    seen_open.add(term.en)
            if pieces:
                out[number] = restore("".join(pieces) + masked[last:], kept)
        return out

    # ---------------------------------------------------------------- English that is left
    def english_left(self, text: str, allowed: set[str] = frozenset()) -> tuple[list[str], list[str]]:
        """(mapped terms still written in English, lower-case English words without a row in the table)."""
        masked, _ = protect(text)
        masked = re.sub(rf"(?<=[{HANGUL}*A-Za-z0-9])\([A-Za-z][^()]*\)", " ", masked)  # 정책(policy), MSE(mean squared error)
        masked = re.sub(f"{OPEN}\\d+{CLOSE}", " ", masked)
        for form in sorted(allowed, key=len, reverse=True):
            masked = re.sub(rf"(?<![A-Za-z]){re.escape(form)}(?![A-Za-z])", " ", masked)
        mapped, spans = [], []
        for m in self._form.finditer(masked):
            term = self.by_form[m.group(1)]
            spans.append(m.span())
            if term.ko:
                mapped.append(m.group(1))
        rest = list(masked)
        for a, b in spans:
            rest[a:b] = " " * (b - a)
        unknown = [w for w in re.findall(r"(?<![A-Za-zÀ-ÿ0-9_\-/.])[a-z][a-z0-9]*(?:-[a-z0-9]+)*(?![A-Za-zÀ-ÿ0-9_/]|\.[a-z])", "".join(rest)) if w not in UNIT_WORDS]
        return mapped, unknown

    def used(self, text: str) -> list[Term]:
        """The terms of the table that a text uses, Korean or English, in the order of their first use."""
        masked, _ = protect(text)
        order: dict[str, int] = {}
        for term, m, _ in self.uses(masked):
            order.setdefault(term.en, m.start())
        for m in self._form.finditer(masked):
            term = self.by_form[m.group(1)]
            if not term.ko:
                order[term.en] = min(order.get(term.en, m.start()), m.start())
        by_en = {t.en: t for t in self.terms}
        return [by_en[en] for en in sorted(order, key=order.get)]


def is_particle(tail: str) -> bool:
    """A particle or an ending of 이다 (정책은, 정책입니다), not a verb made from the noun (학습한, 학습하면)."""
    return bool(re.fullmatch(rf"{korean.PARTICLE}(?:은|는|도|만|요)?", tail))
