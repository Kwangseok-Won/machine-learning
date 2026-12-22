# ruff: noqa: E501, RUF001, RUF002, RUF003
# The tables below map TeX commands to the characters a reader sees (Greek letters, minus, sub- and superscripts).
"""Corrected slide text of the deck kit (SP/decks): the fix files, their tools and the plain form of a formula.

The text that gen_decks.py extracted from a deck (data/<id>.json) is corrected by search-and-replace fixes in a
source file, fixed/<id>.txt, written by hand (by an agent). `build` applies them to the raw text and writes
fixed/<id>.json, which decks_site.py reads for the slide viewers and the site's slide search. README.md, section
"고친 글", describes the format with an example; check_fixed.py checks a deck's files.

python fix_tools.py text <id> <pages>                        raw text of the pages (1-10, 3,5,8, 4-6,9 or all), each
                                                             under a marker line with the page's flags
python fix_tools.py alt <id> <n>                             pdftotext's and Ghostscript's text of page n of the PDF
python fix_tools.py sheet <id> <n> [<n> ...] --out <png>     up to four pages on one sheet (2x2), 960x540 each
python fix_tools.py crop <id> <n> <x0> <y0> <x1> <y1> --out <png>
                                                             one region of a page at the sprite's full resolution
                                                             (page pixels, or fractions of the page when all are <= 1)
python fix_tools.py build <id>                               fixed/<id>.txt -> fixed/<id>.json
python fix_tools.py show <id> <n>                            the corrected text of page n with its fixes
--fixed <dir> (any command) reads and writes the fix files in <dir> instead of SP/decks/fixed, for a draft.
A text-only deck (README.md, "글만 옮긴 교안") keeps no pictures: sheet and crop draw its pages from its PDF at the kit's
width (1280 px), which needs pypdfium2, so run those two with the PDFium environment of README.md for such a deck.

The format (fixed/<id>.txt, UTF-8, LF or CRLF; nothing is escaped, a TeX backslash is written once):

    @ 21                                      a block per page, in page order; a page that needs nothing gets its
    @@ picture                                line too. "@@ picture": the page's picture was looked at.
    @@ fix order picture 수식 줄의 순서         a fix: kind, how it was found, an optional short Korean note;
    τ α α = ·Δt / (1 - )                      then the old text (one or more lines; "@@ page" alone names the
    @@ to                                     whole text of the page), "@@ to", the new text (zero or more lines),
    \\(\\tau = \\alpha \\cdot \\Delta t / (1 - \\alpha)\\)    and "@@ end"
    @@ end
    @@ slide 표의 단위가 빠졌습니다.            an error of the slide itself (a Korean note)
    @@ notex                                  the page's backslashes are literal text: its \\( \\[ are no formulas
    @@ same <deck> <n>                        reserved: the page shares its text with page n of another deck

The old text must occur exactly once in the page's text as the fixes before it left it. Kinds: KINDS; hows: HOWS.
In the corrected text a formula is TeX, \\( ... \\) inline and \\[ ... \\] on lines of its own; a dollar sign is never
math. The slide's line breaks stay; the corrected text has no blank line, no tab and no blank at a line's end.
"""

from __future__ import annotations

import argparse
import contextlib
import datetime
import hashlib
import json
import re
import subprocess
import sys
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
IMG = HERE / "img"
FIXED = HERE / "fixed"  # the fix files; the CLI option --fixed and the scripts that import this module may change it
DOCS = Path("C:/opt/sesac/robotics/docs")  # the course repository's deck PDFs (read only; gen_data.DOCS)
GS = Path("C:/Program Files/gs/gs10.08.0/bin/gswin64c.exe")
KST = datetime.timezone(datetime.timedelta(hours=9))
FORMAT = 1  # the version of fixed/<id>.json

KINDS = ("order", "spacing", "typo", "number", "formula", "table", "missing", "other")
HOWS = ("picture", "pdftotext", "ghostscript", "context", "manuscript", "run")
NUMBER_KINDS = ("number", "formula", "typo", "table")  # fixes that may take a number of the raw text away

TO, END, PAGE, PICTURE, NOTEX = "@@ to", "@@ end", "@@ page", "@@ picture", "@@ notex"
BLOCK = re.compile(r"@ (\d+)")
FIX = re.compile(r"@@ fix (\S+) (\S+)(?: (.*\S))?")
SLIDE = re.compile(r"@@ slide (.*\S)")
SAME = re.compile(r"@@ same ([a-z0-9]+) (\d+)")
MARKERS = (TO, END, PAGE, PICTURE, NOTEX)
# What the corrected text must not hold (the raw text's normalisation, except that indentation and runs of blanks
# inside a line may stay, for code): CR, tab, U+FFFE, special and zero-width spaces, a blank at a line's end.
BAD_TEXT = re.compile("[\r\t\ufffe\u00a0\u200b\u200c\u200d\u2060\ufeff\u3000]| \n| $")
NUMBER = re.compile(r"\d+(?:\.\d+)?")


class FixError(Exception):
    """A fix file that cannot be read or applied; the message says where (file, line, page, fix) and why."""


class TexError(ValueError):
    """Formula delimiters that do not pair up, or braces that do not balance; line is the line of the page."""

    def __init__(self, message: str, line: int):
        super().__init__(f"line {line} of the page: {message}")
        self.line = line


@dataclass
class Fix:
    kind: str
    how: str
    note: str
    old: str | None  # None: the whole text of the page
    new: str
    line: int  # the line of the fix file where the fix starts


@dataclass
class Block:
    n: int
    line: int
    fixes: list[Fix] = field(default_factory=list)
    picture: bool = False
    notex: bool = False
    slide: list[str] = field(default_factory=list)
    same: tuple[str, int] | None = None


# ------------------------------------------------------------------------------------------------ the fix file
def parse(source: str, name: str) -> list[Block]:
    """The blocks of a fix file. Raises FixError on anything it does not understand."""
    source = source.removeprefix("\ufeff").replace("\r\n", "\n")
    if "\r" in source:
        raise FixError(f"{name}: a carriage return without a line feed; save the file with LF or CRLF line ends")
    lines = source.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    blocks: list[Block] = []
    i = 0

    def fail(lineno: int, why: str) -> FixError:
        page = f", page {blocks[-1].n}" if blocks else ""
        return FixError(f"{name} line {lineno}{page}: {why}")

    for k, line in enumerate(lines, 1):
        if line != line.rstrip(" \t"):
            raise fail(k, "a blank or tab at the end of the line; extend the text to a visible character instead")
    while i < len(lines):
        line, lineno = lines[i], i + 1
        i += 1
        if not line:
            continue
        m = BLOCK.fullmatch(line)
        if m:
            n = int(m.group(1))
            if blocks and n <= blocks[-1].n:
                raise fail(lineno, f"block @ {n} after @ {blocks[-1].n}; one block per page, in page order")
            if n < 1:
                raise fail(lineno, "page numbers start at 1")
            blocks.append(Block(n=n, line=lineno))
            continue
        if not blocks:
            raise fail(lineno, f"{line[:60]!r} before the first block; the file starts with a line '@ <page>'")
        block = blocks[-1]
        if line == PICTURE:
            block.picture = True
            continue
        if line == NOTEX:
            block.notex = True
            continue
        m = SLIDE.fullmatch(line)
        if m:
            block.slide.append(m.group(1))
            continue
        m = SAME.fullmatch(line)
        if m:
            block.same = (m.group(1), int(m.group(2)))
            continue
        m = FIX.fullmatch(line)
        if not m and line.startswith("@@ fix"):
            raise fail(lineno, f"{line[:60]!r}: a fix starts with the line '@@ fix <kind> <how> [note]'")
        if not m:
            raise fail(lineno, f"unexpected line {line[:60]!r}; outside a fix a block holds only "
                               "'@@ fix <kind> <how> [note]', '@@ picture', '@@ slide <note>', '@@ notex' and blank lines")
        kind, how, note = m.group(1), m.group(2), m.group(3) or ""
        if kind not in KINDS:
            raise fail(lineno, f"kind {kind!r} is not one of {', '.join(KINDS)}")
        if how not in HOWS:
            raise fail(lineno, f"how {how!r} is not one of {', '.join(HOWS)}")
        old, i = _region(lines, i, TO, fail, "old")
        new, i = _region(lines, i, END, fail, "new")
        if not old:
            raise fail(lineno, "the old text is empty; name the text to replace, or '@@ page' for the whole page")
        whole = old == [PAGE]
        if PAGE in old and not whole:
            raise fail(lineno, "'@@ page' names the whole page and stands alone between the fix line and '@@ to'")
        block.fixes.append(Fix(kind=kind, how=how, note=note, old=None if whole else "\n".join(old),
                               new="\n".join(new), line=lineno))
    return blocks


def _region(lines: list[str], i: int, stop: str, fail, what: str) -> tuple[list[str], int]:
    """The lines of a fix's old or new text, up to the line `stop`."""
    out = []
    start = i
    while i < len(lines):
        line, lineno = lines[i], i + 1
        i += 1
        if line == stop:
            return out, i
        if (line in MARKERS and not (line == PAGE and what == "old")) or FIX.fullmatch(line) or BLOCK.fullmatch(line):
            raise fail(lineno, f"{line!r} inside the {what} text of the fix that starts at line {start}; "
                               f"the {what} text ends with {stop!r}")
        if not line:
            raise fail(lineno, f"a blank line in the {what} text of the fix that starts at line {start} "
                               f"(is its {stop!r} line missing?); the slide text has no blank lines")
        out.append(line)
    raise fail(start, f"the fix has no {stop!r} line")


def occurrences(text: str, part: str) -> list[int]:
    """Every place where `part` starts in `text`, overlapping ones included."""
    out, at = [], text.find(part)
    while at >= 0:
        out.append(at)
        at = text.find(part, at + 1)
    return out


def compact(text: str) -> str:
    return "".join(text.split())


def apply_block(raw: str, block: Block, where: str) -> tuple[str, list[dict]]:
    """The corrected text of a page and its fixes as recorded (the whole-page old text spelled out)."""
    text, done = raw, []
    for k, fix in enumerate(block.fixes, 1):
        here = f"{where} p{block.n} fix {k} (line {fix.line})"
        if fix.old is None:
            old, at = text, 0
        else:
            old = fix.old
            found = occurrences(text, old)
            if len(found) != 1:
                raise FixError(f"{here}: the old text occurs {len(found)} times in the page's text as the fixes "
                               f"before it left it (it must occur once){_hint(raw, text, old, len(found))}: "
                               f"{_preview(old)}")
            at = found[0]
        if fix.new == old:
            raise FixError(f"{here}: the new text is the old text")
        text = text[:at] + fix.new + text[at + len(old):]
        # a fix that takes a whole line away leaves no empty line behind
        text = "\n".join(line for line in text.split("\n") if line)
        done.append({"kind": fix.kind, "how": fix.how, "note": fix.note, "old": old, "new": fix.new,
                     **({"whole": True} if fix.old is None else {})})
    bad = BAD_TEXT.search(text)
    if bad:
        raise FixError(f"{where} p{block.n}: the corrected text holds {bad.group(0)!r} at {bad.start()} "
                       "(no CR, tab, special or zero-width space, no blank at a line's end)")
    return text, done


def _hint(raw: str, text: str, old: str, count: int) -> str:
    if count > 1:
        return "; take more of the text around it"
    if old in raw:
        return "; an earlier fix of this page changed it"
    if compact(old) in compact(text):
        return "; it is there with other blanks or line breaks (copy it from 'fix_tools.py text')"
    return ""


def _preview(text: str) -> str:
    one = text.replace("\n", "⏎")
    return repr(one if len(one) <= 80 else one[:77] + "...")


# ------------------------------------------------------------------------------------------------ formulas
OPEN = {"\\(": "\\)", "\\[": "\\]"}


def segments(text: str) -> list[tuple[str, str]]:
    """The corrected text as ("text", s), ("inline", tex) and ("display", tex) parts, in order.

    \\( opens an inline formula, which ends at the next \\) outside braces on the same line; \\[ opens a display
    formula at the start of a line, which ends at the next \\] outside braces at the end of a line (it may span
    lines). Inside a formula a backslash and the letters after it (or the one character after it) are one token, as
    MathJax reads them. Raises TexError where the delimiters do not pair up or the braces do not balance."""
    out: list[tuple[str, str]] = []
    start = i = 0
    while i < len(text):
        two = text[i:i + 2]
        if two in OPEN:
            display = two == "\\["
            line = text.count("\n", 0, i) + 1
            if display and i > 0 and text[i - 1] != "\n":
                raise TexError("\\[ in the middle of a line; a display formula stands on lines of its own "
                               "(write \\( \\) for a formula inside a line)", line)
            end = _formula_end(text, i + 2, OPEN[two], display, line)
            if display and end + 2 < len(text) and text[end + 2] != "\n":
                raise TexError("text after \\] on its line; a display formula stands on lines of its own",
                               text.count("\n", 0, end) + 1)
            body = text[i + 2:end]
            if not body.strip():
                raise TexError(f"an empty formula {two}{OPEN[two]}", line)
            if i > start:
                out.append(("text", text[start:i]))
            out.append(("display" if display else "inline", body))
            start = i = end + 2
            continue
        if two in ("\\)", "\\]"):
            raise TexError(f"{two} without its {'\\(' if two == '\\)' else '\\['}", text.count("\n", 0, i) + 1)
        i += 1
    if start < len(text):
        out.append(("text", text[start:]))
    return out


def _formula_end(text: str, i: int, close: str, display: bool, line: int) -> int:
    depth = 0
    while i < len(text):
        if text.startswith(close, i):
            if depth:
                raise TexError(f"{depth} {{ without its }} before {close}", line)
            return i
        c = text[i]
        if c == "\\":
            nxt = text[i + 1:i + 2]
            if nxt and nxt in "()[]":
                raise TexError(f"\\{nxt} inside a formula (a formula cannot hold another)", text.count("\n", 0, i) + 1)
            j = i + 1
            while j < len(text) and text[j].isascii() and text[j].isalpha():
                j += 1
            i = j if j > i + 1 else i + 2
            continue
        if c == "{":
            depth += 1
        elif c == "}":
            if not depth:
                raise TexError("a } without its {", text.count("\n", 0, i) + 1)
            depth -= 1
        elif c == "\n" and not display:
            raise TexError("an inline formula \\( \\) runs over a line break; keep it on one line or write \\[ \\]", line)
        i += 1
    raise TexError(f"{'\\(' if close == '\\)' else '\\['} without its {close}", line)


GREEK = {
    "alpha": "α", "beta": "β", "gamma": "γ", "delta": "δ", "epsilon": "ε", "varepsilon": "ε", "zeta": "ζ",
    "eta": "η", "theta": "θ", "vartheta": "θ", "iota": "ι", "kappa": "κ", "varkappa": "κ", "lambda": "λ", "mu": "μ",
    "nu": "ν", "xi": "ξ", "omicron": "ο", "pi": "π", "varpi": "π", "rho": "ρ", "varrho": "ρ", "sigma": "σ",
    "varsigma": "ς", "tau": "τ", "upsilon": "υ", "phi": "φ", "varphi": "φ", "chi": "χ", "psi": "ψ", "omega": "ω",
    "Gamma": "Γ", "Delta": "Δ", "Theta": "Θ", "Lambda": "Λ", "Xi": "Ξ", "Pi": "Π", "Sigma": "Σ", "Upsilon": "Υ",
    "Phi": "Φ", "Psi": "Ψ", "Omega": "Ω", "varGamma": "Γ", "varDelta": "Δ", "varTheta": "Θ", "varLambda": "Λ",
    "varXi": "Ξ", "varPi": "Π", "varSigma": "Σ", "varUpsilon": "Υ", "varPhi": "Φ", "varPsi": "Ψ", "varOmega": "Ω",
}
SYMBOLS = {
    "cdot": "·", "cdotp": "·", "centerdot": "·", "times": "×", "div": "÷", "pm": "±", "mp": "∓", "ast": "∗",
    "star": "⋆", "circ": "∘", "bullet": "•", "oplus": "⊕", "ominus": "⊖", "otimes": "⊗", "odot": "⊙",
    "le": "≤", "leq": "≤", "leqslant": "≤", "ge": "≥", "geq": "≥", "geqslant": "≥", "ne": "≠", "neq": "≠",
    "approx": "≈", "sim": "∼", "simeq": "≃", "cong": "≅", "equiv": "≡", "propto": "∝", "ll": "≪", "gg": "≫",
    "infty": "∞", "partial": "∂", "nabla": "∇", "sum": "Σ", "prod": "Π", "int": "∫", "iint": "∬", "oint": "∮",
    "to": "→", "rightarrow": "→", "longrightarrow": "→", "leftarrow": "←", "gets": "←", "longleftarrow": "←",
    "Rightarrow": "⇒", "Longrightarrow": "⇒", "implies": "⇒", "Leftarrow": "⇐", "impliedby": "⇐",
    "leftrightarrow": "↔", "Leftrightarrow": "⇔", "iff": "⇔", "mapsto": "↦", "uparrow": "↑", "downarrow": "↓",
    "ldots": "…", "dots": "…", "dotsc": "…", "cdots": "⋯", "dotsb": "⋯", "vdots": "⋮", "ddots": "⋱",
    "in": "∈", "notin": "∉", "ni": "∋", "subset": "⊂", "subseteq": "⊆", "supset": "⊃", "supseteq": "⊇",
    "cup": "∪", "cap": "∩", "setminus": "∖", "forall": "∀", "exists": "∃", "emptyset": "∅", "varnothing": "∅",
    "neg": "¬", "lnot": "¬", "land": "∧", "wedge": "∧", "lor": "∨", "vee": "∨", "angle": "∠", "perp": "⊥",
    "parallel": "∥", "mid": "|", "vert": "|", "lvert": "|", "rvert": "|", "Vert": "‖", "lVert": "‖", "rVert": "‖",
    "langle": "⟨", "rangle": "⟩", "lfloor": "⌊", "rfloor": "⌋", "lceil": "⌈", "rceil": "⌉", "prime": "′",
    "top": "⊤", "bot": "⊥", "hbar": "ℏ", "ell": "ℓ", "Re": "ℜ", "Im": "ℑ", "aleph": "ℵ", "degree": "°",
    "triangle": "△", "lbrace": "{", "rbrace": "}", "lbrack": "[", "rbrack": "]", "backslash": "\\", "colon": ":",
    "bmod": " mod ", "mod": " mod ",
}
BLANK_CS = {"quad", "qquad", ",", ":", ";", " ", "enspace", "thinspace", "medspace", "thickspace", "enskip"}
DROP_CS = {"!", "displaystyle", "textstyle", "scriptstyle", "scriptscriptstyle", "limits", "nolimits", "nonumber",
           "notag", "nobreak", "allowbreak", "relax"}
SIZE_CS = {"left", "right", "middle", "big", "Big", "bigg", "Bigg", "bigl", "bigr", "Bigl", "Bigr", "biggl", "biggr",
           "Biggl", "Biggr", "bigm", "Bigm"}
FONT_CS = {"mathrm", "mathbf", "mathit", "mathsf", "mathtt", "mathnormal", "boldsymbol", "bm", "pmb", "mathcal",
           "mathscr", "mathfrak", "operatorname", "mathop", "mathord", "mathbin", "mathrel", "mathopen", "mathclose",
           "mathpunct", "boxed", "cancel", "bcancel", "xcancel", "underline", "overbrace", "underbrace"}
TEXT_CS = {"text", "textrm", "textbf", "textit", "textsf", "texttt", "textnormal", "textup", "mbox", "hbox", "fbox"}
ACCENTS = {"hat": "\u0302", "widehat": "\u0302", "bar": "\u0304", "overline": "\u0304", "tilde": "\u0303",
           "widetilde": "\u0303", "dot": "\u0307", "ddot": "\u0308", "vec": "\u20d7", "overrightarrow": "\u20d7",
           "check": "\u030c", "breve": "\u0306", "acute": "\u0301", "grave": "\u0300", "mathring": "\u030a"}
BLACKBOARD = {"R": "ℝ", "N": "ℕ", "Z": "ℤ", "Q": "ℚ", "C": "ℂ", "P": "ℙ"}
SUP = dict(zip("0123456789+-−=()niTtkxjabcdefghlmoprsuvwyzABDEGHIJKLMNOPRUVW",
               "⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁻⁼⁽⁾ⁿⁱᵀᵗᵏˣʲᵃᵇᶜᵈᵉᶠᵍʰˡᵐᵒᵖʳˢᵘᵛʷʸᶻᴬᴮᴰᴱᴳᴴᴵᴶᴷᴸᴹᴺᴼᴾᴿᵁⱽᵂ", strict=True))
SUP.update({"⊤": "ᵀ", "∘": "°", "°": "°", "′": "′", "'": "′", "*": "*", "∗": "*", "α": "ᵅ", "β": "ᵝ", "γ": "ᵞ",
            "δ": "ᵟ", "θ": "ᶿ", "φ": "ᵠ", "χ": "ᵡ"})
SUB = dict(zip("0123456789+-−=()aehijklmnoprstuvxβγρφχ", "₀₁₂₃₄₅₆₇₈₉₊₋₋₌₍₎ₐₑₕᵢⱼₖₗₘₙₒₚᵣₛₜᵤᵥₓᵦᵧᵨᵩᵪ", strict=True))
WRAPS = {"bmatrix": "[]", "pmatrix": "()", "vmatrix": "||", "Vmatrix": "‖‖", "Bmatrix": "{}", "cases": "{"}


def _tokens(tex: str) -> list[tuple[str, str]]:
    """TeX tokens for the plain form: ("cs", name), ("ch", c) and one-character kinds { } ^ _ & and " "."""
    out: list[tuple[str, str]] = []
    i = 0
    while i < len(tex):
        c = tex[i]
        if c == "\\":
            j = i + 1
            while j < len(tex) and tex[j].isascii() and tex[j].isalpha():
                j += 1
            if j > i + 1:
                out.append(("cs", tex[i + 1:j]))
                # TeX skips the blanks after a control word. The plain form keeps one, except between a Greek
                # letter and a letter or digit ("\Delta t" reads Δt, "\sin x" sin x, "\times 2" × 2).
                k = j
                while k < len(tex) and tex[k] in " \n~":
                    k += 1
                if k > j and not (tex[i + 1:j] in GREEK and k < len(tex) and tex[k].isalnum()):
                    out.append((" ", " "))
                i = k
                continue
            out.append(("cs", tex[i + 1:i + 2]) if i + 1 < len(tex) else ("ch", "\\"))
            i += 2
            continue
        if c in "{}^_&":
            out.append((c, c))
        elif c in " \n\t~":
            if not out or out[-1][0] != " ":
                out.append((" ", " "))
        else:
            out.append(("ch", c))
        i += 1
    return out


class _Plain:
    """TeX to readable characters (see plain_tex). Never raises: what it does not know it writes as it reads."""

    def __init__(self, tex: str):
        self.t = _tokens(tex)
        self.i = 0

    def peek(self) -> tuple[str, str]:
        return self.t[self.i] if self.i < len(self.t) else ("eof", "")

    def seq(self, until: str, text: bool) -> str:
        out = []
        while self.i < len(self.t):
            kind, value = self.t[self.i]
            if kind == "}":
                self.i += 1
                if until == "}":
                    return "".join(out)
                continue
            if until == "end" and kind == "cs" and value == "end":
                return "".join(out)
            out.append(self.atom(text))
        return "".join(out)

    def atom(self, text: bool) -> str:
        kind, value = self.t[self.i]
        self.i += 1
        if kind == "{":
            return self.seq("}", text)
        if kind in ("^", "_"):
            return _script(self.arg(text), kind == "^")
        if kind in ("&", " "):
            return " "
        if kind == "ch":
            return "−" if value == "-" and not text else value
        if kind == "cs":
            return self.command(value, text)
        return ""

    def arg(self, text: bool) -> str:
        while self.peek()[0] == " ":
            self.i += 1
        if self.peek()[0] in ("eof", "}"):
            return ""
        return self.atom(text)

    def optional(self, text: bool) -> str:
        """An optional argument [ ... ] (the root's index)."""
        if self.peek() != ("ch", "["):
            return ""
        self.i += 1
        out = []
        while self.i < len(self.t) and self.peek() != ("ch", "]"):
            out.append(self.atom(text))
        self.i += 1
        return "".join(out)

    def command(self, name: str, text: bool) -> str:
        if name in GREEK:
            return GREEK[name]
        if name in SYMBOLS:
            return SYMBOLS[name]
        if name in BLANK_CS:
            return " "
        if name in DROP_CS:
            return ""
        if name in SIZE_CS:
            if self.peek() == ("ch", "."):
                self.i += 1
            return ""
        if name in FONT_CS:
            if self.peek() == ("ch", "*"):
                self.i += 1
            return self.arg(text)
        if name in TEXT_CS:
            return self.arg(True)
        if name == "mathbb":
            return "".join(BLACKBOARD.get(c, c) for c in self.arg(text))
        if name in ACCENTS:
            body = self.arg(text)
            return body + ACCENTS[name] if body else ""
        if name in ("frac", "dfrac", "tfrac", "cfrac"):
            top, bottom = self.arg(text), self.arg(text)
            return f"{_par(top)}/{_par(bottom)}"
        if name == "sqrt":
            index = self.optional(text)
            return index + "√" + _par(self.arg(text))
        if name in ("binom", "dbinom", "tbinom"):
            top, bottom = self.arg(text), self.arg(text)
            return f"C({top}, {bottom})"
        if name in ("overset", "underset", "stackrel"):
            self.arg(text)
            return self.arg(text)
        if name in ("xrightarrow", "xleftarrow"):
            self.arg(text)
            return "→" if name == "xrightarrow" else "←"
        if name in ("color", "label", "phantom", "hphantom", "vphantom"):
            self.arg(True)
            return ""
        if name == "textcolor":
            self.arg(True)
            return self.arg(text)
        if name in ("hspace", "vspace"):
            self.arg(True)
            return " "
        if name == "tag":
            return "(" + self.arg(True) + ")"
        if name == "pmod":
            return " (mod " + self.arg(text) + ")"
        if name == "not":
            following = self.peek()
            if following == ("ch", "="):
                self.i += 1
                return "≠"
            if following == ("cs", "in"):
                self.i += 1
                return "∉"
            return ""
        if name == "begin":
            env = self.arg(True).strip()
            body = self.seq("end", text)
            if self.peek() == ("cs", "end"):
                self.i += 1
                self.arg(True)
            body = re.sub(r"(\s*;\s*)+$", "", body.strip())
            wrap = WRAPS.get(env.rstrip("*"), "")
            return wrap[:1] + body + wrap[1:]
        if name == "end":
            self.arg(True)
            return ""
        if name == "\\":
            return "; "
        if name == "|":
            return "‖"
        return name  # a function name (sin, log, max), a control symbol (\{ \% \$ \_ \#), or a command not listed


def _par(s: str) -> str:
    """A fraction's part or a root's body in parentheses unless it is one character or a plain number."""
    s = s.strip()
    if len(s) <= 1 or re.fullmatch(r"\d+(?:\.\d+)?", s) or (s[0] == "(" and s[-1] == ")" and s.count("(") == 1):
        return s
    return f"({s})"


def _script(s: str, sup: bool) -> str:
    """A sub- or superscript: Unicode script characters where every character has one, else ^ or _ before it."""
    s = " ".join(s.split())
    if not s:
        return ""
    table = SUP if sup else SUB
    if all(c in table for c in s):
        return "".join(table[c] for c in s)
    return ("^" if sup else "_") + (s if len(s) == 1 or s.isalnum() else f"({s})")


def plain_tex(tex: str) -> str:
    """A formula as readable characters: Greek letters and symbols as characters, \\frac as a/b, \\sqrt as √,
    accents as combining marks, sub- and superscripts as Unicode script characters (else ^(...) and _(...)), font
    and size commands dropped, a matrix as [a b; c d]."""
    out = re.sub(r" {2,}", " ", _Plain(tex).seq("eof", False))
    out = re.sub(r"([(\[{⟨]) ", r"\1", out)
    return re.sub(r" ([)\]}⟩,;])", r"\1", out).strip()


def plain_text(text: str, segs: list[tuple[str, str]] | None = None) -> str:
    """The corrected text with every formula in its plain form (for the search, the find and alt texts)."""
    segs = [("text", text)] if segs is None else segs
    return "".join(value if kind == "text" else plain_tex(value) for kind, value in segs)


# ------------------------------------------------------------------------------------------------ build
def load_record(deck_id: str) -> dict:
    path = DATA / f"{deck_id}.json"
    if not path.exists():
        known = sorted(p.stem for p in DATA.glob("*.json") if p.stem not in ("search", "covers"))
        raise FixError(f"no deck {deck_id!r} (no data/{deck_id}.json); decks: {', '.join(known)}")
    return json.loads(path.read_text(encoding="utf-8"))


def source_text(deck_id: str, fixed: Path | None = None) -> str:
    """fixed/<id>.txt with LF line ends (a checkout with core.autocrlf gives CRLF)."""
    path = (fixed or FIXED) / f"{deck_id}.txt"
    if not path.exists():
        raise FixError(f"no fix file {path.as_posix()}")
    return path.read_text(encoding="utf-8").replace("\r\n", "\n")


def text_sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def build_deck(deck_id: str, fixed: Path | None = None) -> dict:
    """What fixed/<id>.json holds, from fixed/<id>.txt and data/<id>.json. Raises FixError or TexError (with page)."""
    return build_source(deck_id, source_text(deck_id, fixed))


def build_source(deck_id: str, source: str, record: dict | None = None) -> dict:
    """build_deck for the text of a fix file (LF line ends) that need not lie in a file (the tests use this)."""
    record = record or load_record(deck_id)
    name = f"fixed/{deck_id}.txt"
    blocks = parse(source, name)
    total = record["page_count"]
    by_n = {b.n: b for b in blocks}
    beyond = [n for n in by_n if n > total]
    if beyond:
        raise FixError(f"{name} line {by_n[beyond[0]].line}: block @ {beyond[0]}, the deck has {total} pages")
    pages, errors = [], []
    for page in record["pages"]:
        block = by_n.get(page["n"])
        entry = {"n": page["n"], "read": block is not None}
        if block is None:
            entry.update(text=page["text"], plain=page["text"], formulas=0, picture=False, notex=False, fixes=[])
            pages.append(entry)
            continue
        text, fixes = apply_block(page["text"], block, name)
        segs = [("text", text)]
        if fixes and not block.notex:
            try:
                segs = segments(text)
            except TexError as e:
                raise FixError(f"{name} p{page['n']} (block at line {block.line}): {e}") from e
        entry.update(text=text, plain=plain_text(text, segs), formulas=sum(kind != "text" for kind, _v in segs),
                     picture=block.picture or any(f["how"] == "picture" for f in fixes), notex=block.notex,
                     fixes=fixes)
        if block.same:
            entry["same_as"] = {"deck": block.same[0], "page": block.same[1]}
        pages.append(entry)
        errors += [{"page": page["n"], "note": note} for note in block.slide]
    kinds = Counter(f["kind"] for p in pages for f in p["fixes"])
    hows = Counter(f["how"] for p in pages for f in p["fixes"])
    counts = {"pages": total, "read": sum(p["read"] for p in pages), "fixed": sum(bool(p["fixes"]) for p in pages),
              "fixes": sum(len(p["fixes"]) for p in pages), "formulas": sum(p["formulas"] for p in pages),
              "pictures": sum(p["picture"] for p in pages), "slide_errors": len(errors),
              "kinds": {k: kinds[k] for k in KINDS if kinds[k]}, "hows": {h: hows[h] for h in HOWS if hows[h]}}
    return {"about": f"Corrected text of the deck {deck_id}, built by fix_tools.py from fixed/{deck_id}.txt "
                     "(see SP/decks/README.md). Do not edit: edit the .txt and build again.",
            "format": FORMAT, "id": deck_id, "file": record["file"], "sha256": record["sha256"],
            "source_sha256": text_sha256(source), "date": datetime.datetime.now(KST).date().isoformat(),
            "counts": counts, "slide_errors": errors, "pages": pages}


def without_date(data: dict) -> dict:
    return {k: v for k, v in data.items() if k != "date"}


def write_deck(deck_id: str, fixed: Path | None = None) -> tuple[dict, bool]:
    """Build and write fixed/<id>.json; an unchanged build keeps the file and its date. Returns (data, written)."""
    data = build_deck(deck_id, fixed)
    path = (fixed or FIXED) / f"{deck_id}.json"
    if path.exists():
        try:
            old = json.loads(path.read_text(encoding="utf-8"))
        except ValueError:
            old = None
        if old is not None and without_date(old) == without_date(data):
            return old, False
    path.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    return data, True


def load_fixed(deck_id: str, record: dict, fixed: Path | None = None) -> dict | None:
    """fixed/<id>.json for a deck record, or None. Raises FixError when it does not belong to the record's PDF or
    to the present fixed/<id>.txt, so that no stale correction reaches the site."""
    folder = fixed or FIXED
    path, source = folder / f"{deck_id}.json", folder / f"{deck_id}.txt"
    if not path.exists():
        if source.exists():
            raise FixError(f"fixed/{deck_id}.txt has no fixed/{deck_id}.json; run fix_tools.py build {deck_id}")
        return None
    data = json.loads(path.read_text(encoding="utf-8"))
    if data.get("sha256") != record["sha256"]:
        raise FixError(f"fixed/{deck_id}.json corrects another version of {record['file']} (sha256 "
                       f"{str(data.get('sha256'))[:12]}..., the deck's PDF is now {record['sha256'][:12]}...): the "
                       f"corrections are stale; correct the deck again, or move fixed/{deck_id}.* away")
    if not source.exists():
        raise FixError(f"fixed/{deck_id}.json has no source fixed/{deck_id}.txt")
    if data.get("source_sha256") != text_sha256(source_text(deck_id, folder)):
        raise FixError(f"fixed/{deck_id}.txt changed after fixed/{deck_id}.json was built; run fix_tools.py build {deck_id}")
    if data.get("format") != FORMAT or len(data.get("pages", [])) != record["page_count"]:
        raise FixError(f"fixed/{deck_id}.json is not a build of this kit for {record['page_count']} pages; build it again")
    return data


def fixed_ids(fixed: Path | None = None) -> list[str]:
    """The decks that have a fix file or a built file in the fix folder."""
    folder = fixed or FIXED
    if not folder.exists():
        return []
    return sorted({p.stem for p in folder.iterdir() if p.suffix in (".txt", ".json")})


# ------------------------------------------------------------------------------------------------ inspection
def page_numbers(spec: str, total: int) -> list[int]:
    """'1-10', '3,5,8', '4-6,9' or 'all' as page numbers."""
    if spec == "all":
        return list(range(1, total + 1))
    out = []
    for part in spec.split(","):
        m = re.fullmatch(r"(\d+)(?:-(\d+))?", part.strip())
        if not m:
            raise FixError(f"pages {spec!r}: write 1-10, 3,5,8, 4-6,9 or all")
        a, b = int(m.group(1)), int(m.group(2) or m.group(1))
        if not 1 <= a <= b <= total:
            raise FixError(f"pages {part}: the deck has pages 1 to {total}")
        out += range(a, b + 1)
    return out


def flags(record: dict, page: dict) -> str:
    out = [f"{len(page['text'])} chars"]
    if not page["text"]:
        out.append("no text layer")
    if page.get("source"):
        out.append(f"text from {page['source']}")
    if page.get("interleaved"):
        out.append(f"PDFium order interleaved {page['interleaved']}x")
    if page.get("blanks_joined"):
        out.append(f"blanks joined {page['blanks_joined']}")
    if page["n"] in record.get("text_order_broken", []):
        out.append("order not repaired by any tool")
    return ", ".join(out)


def cmd_text(deck_id: str, spec: str) -> None:
    record = load_record(deck_id)
    done = {}
    with contextlib.suppress(FixError, OSError):
        done = {b.n: b for b in parse(source_text(deck_id), deck_id)}
    for n in page_numbers(spec, record["page_count"]):
        page = record["pages"][n - 1]
        block = done.get(n)
        mark = f"; in fixed/{deck_id}.txt with {len(block.fixes)} fixes" if block else ""
        print(f"=== {deck_id} p{n} ({flags(record, page)}{mark}) ===")
        print(page["text"])


def pdf_of(record: dict) -> Path:
    """The deck's PDF, in the folder its record names (a text-only deck of the exercise repository lives outside
    DOCS), else in DOCS."""
    pdf = Path(record.get("folder") or DOCS) / record["file"]
    if not pdf.exists():
        raise FixError(f"{pdf.as_posix()} is missing")
    return pdf


def clean_text(raw: str) -> str:
    """The kit's normalisation of extracted text (gen_decks.clean_text, which needs the PDFium environment)."""
    spaces = {0x00A0, 0x1680, 0x202F, 0x205F, 0x3000, *range(0x2000, 0x200B)}
    out = []
    for ch in raw.replace("\r\n", "\n").replace("\r", "\n"):
        code = ord(ch)
        if code == 0xFFFE:
            out.append("-")
        elif code in (0x200B, 0x200C, 0x200D, 0x2060, 0xFEFF):
            continue
        elif ch == "\t" or code in spaces:
            out.append(" ")
        elif ch != "\n" and (code < 0x20 or 0x7F <= code < 0xA0):
            continue
        else:
            out.append(ch)
    lines = [" ".join(line.split()) for line in "".join(out).split("\n")]
    return "\n".join(line for line in lines if line)


def cmd_alt(deck_id: str, n: int) -> None:
    record = load_record(deck_id)
    if not 1 <= n <= record["page_count"]:
        raise FixError(f"page {n}: the deck has pages 1 to {record['page_count']}")
    pdf = pdf_of(record)
    if hashlib.sha256(pdf.read_bytes()).hexdigest() != record["sha256"]:
        print(f"warning: {pdf.name} is not the file the record was made from (sha256 differs); run gen_decks.py")
    ours = Counter(compact(record["pages"][n - 1]["text"]))
    xpdf = subprocess.run(["pdftotext", "-enc", "UTF-8", "-f", str(n), "-l", str(n), str(pdf), "-"],
                          capture_output=True, check=True).stdout.decode("utf-8", "replace")
    if not GS.exists():
        raise FixError(f"Ghostscript is missing ({GS.as_posix()})")
    gs = subprocess.run([str(GS), "-q", "-dNOPAUSE", "-dBATCH", "-dSAFER", "-sDEVICE=txtwrite", "-dTextFormat=3",
                         f"-dFirstPage={n}", f"-dLastPage={n}", "-sOutputFile=-", str(pdf)],
                        capture_output=True, check=True).stdout.decode("utf-8", "replace")
    for tool, raw in (("pdftotext", xpdf), ("Ghostscript txtwrite", gs)):
        text = clean_text(raw)
        theirs = Counter(compact(text))
        if theirs == ours:
            same = "the same characters as the kit's text"
        else:
            more, less = "".join(sorted((theirs - ours).elements())), "".join(sorted((ours - theirs).elements()))
            same = f"characters differ from the kit's text: +{more[:40]!r} -{less[:40]!r}"
        print(f"=== {deck_id} p{n} {tool} ({same}) ===")
        print(text)


def _sprites(record: dict, deck_id: str):
    from PIL import Image  # only the picture commands need Pillow

    if record.get("text_only"):
        return _drawn(record)
    cache: dict = {}

    def page_image(n: int):
        place = record["pages"][n - 1]["image"]
        if place["sprite"] not in cache:
            with Image.open(IMG / deck_id / place["sprite"]) as im:
                cache[place["sprite"]] = im.convert("RGB")
        sprite = cache[place["sprite"]]
        return sprite.crop((place["x"], place["y"], place["x"] + place["w"], place["y"] + place["h"]))

    return page_image


DRAW_WIDTH = 1280  # the width a text-only deck's page is drawn at: the kit's picture width (gen_decks.WIDTH)


def _drawn(record: dict):
    """page_image for a text-only deck, which keeps no pictures: the page drawn from its PDF, DRAW_WIDTH wide."""
    try:
        import pypdfium2 as pdfium
    except ImportError as e:
        raise FixError("a text-only deck keeps no pictures, and drawing its page from the PDF needs pypdfium2: run "
                       "sheet and crop with the PDFium environment (README.md)") from e
    path = pdf_of(record)
    if hashlib.sha256(path.read_bytes()).hexdigest() != record["sha256"]:
        print(f"warning: {path.name} is not the file the record was made from (sha256 differs); run gen_decks.py")
    pdf = pdfium.PdfDocument(str(path))

    def page_image(n: int):
        page = pdf[n - 1]
        try:
            return page.render(scale=DRAW_WIDTH / page.get_width()).to_pil().convert("RGB")
        finally:
            page.close()

    return page_image


def cmd_sheet(deck_id: str, numbers: list[int], out: Path) -> None:
    from PIL import Image, ImageDraw, ImageFont

    record = load_record(deck_id)
    if not 1 <= len(numbers) <= 4:
        raise FixError("a sheet holds one to four pages")
    for n in numbers:
        if not 1 <= n <= record["page_count"]:
            raise FixError(f"page {n}: the deck has pages 1 to {record['page_count']}")
    page_image = _sprites(record, deck_id)
    cw, ch, gap = 960, 540, 6
    cols = 1 if len(numbers) == 1 else 2
    rows = -(-len(numbers) // cols)
    sheet = Image.new("RGB", (cols * cw + (cols - 1) * gap, rows * ch + (rows - 1) * gap), "#5b6770")
    try:
        font = ImageFont.load_default(size=30)
    except (TypeError, OSError):
        font = ImageFont.load_default()
    sizes = []
    for k, n in enumerate(numbers):
        im = page_image(n)
        sizes.append(im.size)
        scale = min(cw / im.width, ch / im.height)
        im = im.resize((round(im.width * scale), round(im.height * scale)), Image.Resampling.LANCZOS)
        x0, y0 = (k % cols) * (cw + gap), (k // cols) * (ch + gap)
        cell = Image.new("RGB", (cw, ch), "white")
        cell.paste(im, ((cw - im.width) // 2, (ch - im.height) // 2))
        draw = ImageDraw.Draw(cell)
        label = f"p.{n}"  # in the top right corner, where the slides of the kit leave room
        box = draw.textbbox((0, 0), label, font=font)
        w, h = box[2] - box[0] + 16, box[3] - box[1] + 14
        draw.rectangle((cw - w, 0, cw, h), fill="#14202a")
        draw.text((cw - w + 8 - box[0], 7 - box[1]), label, fill="white", font=font)
        sheet.paste(cell, (x0, y0))
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out)
    where = "drawn from the PDF" if record.get("text_only") else "in its sprite"
    print(f"{out.as_posix()}: {deck_id} pages {', '.join(map(str, numbers))}, {sheet.width}x{sheet.height}; a page is "
          f"{sizes[0][0]}x{sizes[0][1]} {where} and {cw}x{ch} here; crop takes page pixels or fractions 0..1")


def cmd_crop(deck_id: str, n: int, box: list[float], out: Path) -> None:
    record = load_record(deck_id)
    if not 1 <= n <= record["page_count"]:
        raise FixError(f"page {n}: the deck has pages 1 to {record['page_count']}")
    full = _sprites(record, deck_id)(n)  # the page at full resolution (its place in the sprite, or drawn)
    w, h = full.size
    if all(0 <= v <= 1 for v in box):
        box = [box[0] * w, box[1] * h, box[2] * w, box[3] * h]
    x0, y0, x1, y1 = (round(v) for v in box)
    if not (0 <= x0 < x1 <= w and 0 <= y0 < y1 <= h):
        raise FixError(f"crop {x0} {y0} {x1} {y1}: the page is {w}x{h} pixels")
    im = full.crop((x0, y0, x1, y1))
    out.parent.mkdir(parents=True, exist_ok=True)
    im.save(out)
    print(f"{out.as_posix()}: {deck_id} p{n} region {x0},{y0}-{x1},{y1} ({im.width}x{im.height}, full resolution)")


def cmd_build(deck_id: str) -> None:
    data, written = write_deck(deck_id)
    c = data["counts"]
    kinds = ", ".join(f"{k} {v}" for k, v in c["kinds"].items()) or "none"
    print(f"fixed/{deck_id}.json {'written' if written else 'unchanged'}: {c['read']} of {c['pages']} pages read, "
          f"{c['fixed']} with fixes, {c['fixes']} fixes ({kinds}), {c['formulas']} formulas, {c['pictures']} "
          f"pictures looked at, {c['slide_errors']} slide errors")


def cmd_show(deck_id: str, n: int) -> None:
    record = load_record(deck_id)
    data = build_deck(deck_id)
    if not 1 <= n <= record["page_count"]:
        raise FixError(f"page {n}: the deck has pages 1 to {record['page_count']}")
    page = data["pages"][n - 1]
    state = ("not read yet" if not page["read"] else f"{len(page['fixes'])} fixes, {page['formulas']} formulas"
             + (", picture looked at" if page["picture"] else "") + (", notex" if page["notex"] else ""))
    print(f"=== {deck_id} p{n} corrected ({state}) ===")
    print(page["text"])
    if page["plain"] != page["text"]:
        print("=== plain form (search, find, alt text) ===")
        print(page["plain"])
    for k, f in enumerate(page["fixes"], 1):
        print(f"--- fix {k}: {f['kind']}, found by {f['how']}" + (f": {f['note']}" if f["note"] else "") + " ---")
        print("old: " + ("(the whole page)" if f.get("whole") else f["old"].replace("\n", "\n     ")))
        print("new: " + f["new"].replace("\n", "\n     "))
    for e in data["slide_errors"]:
        if e["page"] == n:
            print(f"slide error: {e['note']}")


def main(argv: list[str] | None = None) -> int:
    global FIXED
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--fixed", help="the folder of the fix files (default SP/decks/fixed)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("text", help="the raw text of pages")
    p.add_argument("id")
    p.add_argument("pages")
    p = sub.add_parser("alt", help="pdftotext's and Ghostscript's text of a page")
    p.add_argument("id")
    p.add_argument("n", type=int)
    p = sub.add_parser("sheet", help="up to four pages on one sheet")
    p.add_argument("id")
    p.add_argument("n", type=int, nargs="+")
    p.add_argument("--out", required=True)
    p = sub.add_parser("crop", help="a region of a page at full resolution")
    p.add_argument("id")
    p.add_argument("n", type=int)
    p.add_argument("box", type=float, nargs=4)
    p.add_argument("--out", required=True)
    p = sub.add_parser("build", help="fixed/<id>.txt to fixed/<id>.json")
    p.add_argument("id")
    p = sub.add_parser("show", help="the corrected text of a page")
    p.add_argument("id")
    p.add_argument("n", type=int)
    args = ap.parse_args(argv)
    if args.fixed:
        FIXED = Path(args.fixed).resolve()
    try:
        if args.cmd == "text":
            cmd_text(args.id, args.pages)
        elif args.cmd == "alt":
            cmd_alt(args.id, args.n)
        elif args.cmd == "sheet":
            cmd_sheet(args.id, args.n, Path(args.out))
        elif args.cmd == "crop":
            cmd_crop(args.id, args.n, args.box, Path(args.out))
        elif args.cmd == "build":
            FIXED.mkdir(parents=True, exist_ok=True)
            cmd_build(args.id)
        elif args.cmd == "show":
            cmd_show(args.id, args.n)
    except FixError as e:
        print(f"fix_tools.py: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
