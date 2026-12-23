"""Mend what scan.py read: ../read/<id>.raw.json becomes ../read/<id>.json.

    python -X utf8 mend.py <deck id> [--log]
Four steps, each with its own evidence:
0. A line of code in a small picture is compared with the code and the outputs of the textbook's chapter (CHAPTER), where the
   slides take their code from. The same line but for what a recognizer does to code takes the book's text and blanks.
1. A line that another edition of the deck has in its text layer (SISTERS), but for differences a recognizer makes (letters
   of one shape, a dropped dot, a doubled letter), takes that edition's text. Another number or another word stays.
2. A syllable that makes a word nobody writes, where another syllable fits the picture nearly as well and makes a word of the
   textbook or of the other decks, becomes that one (시물레이터 -> 시뮬레이터). The same for O and 0, l and 1.
3. ../read/<id>.fix.tsv: what was corrected by eye. Page, old text, new text, separated by tabs; an old text that is not
   on its page stops the run. An empty new text drops the run (an arrow or an axis read as letters). In the new text a ¦
   parts runs of another weight or color, a ⏎ parts lines, and {12} in front gives the size of the letters in points,
   {12@384,226} their place too (left end and base line). The page 20@360 means only the run of page 20 that starts at x = 360.
   A + as the old text adds a run, with its size and place.
   The page * is a regular expression for all pages, used before the steps 1 and 2 (a letter that the reader always gets wrong)."""
from __future__ import annotations

import argparse
import collections
import difflib
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DECKS = HERE.parent
READ, DATA = DECKS / "read", DECKS / "data"
SISTERS = {"learn2c": ("learn2b", "learn2", "learn1b", "learn1c"), "learn1r": ("learn1b", "learn1c", "learn1", "learn2b"), "slam4": ("slam3",)}
CHAPTER = {"learn1r": 15, "learn2c": 16}  # the chapter of the textbook's third volume
SAME = ["lI1|i", "O0oο", "-–−—·", "·.•,…", "'’′‘`\"“”", "xX×", "vν", "uυ", "BβP", "Σ∑E", "cC(", "sS5", "zZ2", "wW", "pρ", "kκ", "μuᴜ", "ΔA∆", "³3", "²2", "¹1", "ᵀT'⁺+†", "⁻-−", "④4", "①1", "②2", "③3", "₀0o", "₁1", "₂2", "Φф", "≤≦<", "⇒→", "○Oo", "σo", "θ0eoO", "#≠", "″\"", "÷+"]
DROPPED = set(".,:;_-−·'\"`|()[]{}“”‘’…/\\→")  # marks the recognizer loses
ADDED = set("·-'`|.")  # marks it sees where none are
FIXED = re.compile(r"[0-9가-힣①-⑳㉠-㉻ⓐ-ⓩ]")  # letters that carry the meaning: another one is another text


QUOTES = str.maketrans("‘’“”", "''\"\"")


def flat(t):
    return re.sub(r"\s", "", t)


def jamo(ch):
    c = ord(ch) - 0xAC00
    return c // 588, c % 588 // 28, c % 28


def alike(a, b):
    """Two letters a recognizer mixes up."""
    if a == b or any(a in s and b in s for s in SAME):
        return True
    if "가" <= a <= "힣" and "가" <= b <= "힣":
        return sum(x == y for x, y in zip(jamo(a), jamo(b))) == 2
    return a.lower() == b.lower()


def noise(f, q, close):
    """Are all differences between two flat texts of the kind a recognizer makes?"""
    for op, a, b, c, d in difflib.SequenceMatcher(None, f, q, autojunk=False).get_opcodes():
        x, y = f[a:b], q[c:d]
        if op == "equal":
            continue
        if op == "replace":
            if len(x) == len(y) and all(alike(i, j) for i, j in zip(x, y)):
                continue
            if close and not FIXED.search(x + y) and re.search("[A-Za-z]", x + y) and max(len(x), len(y)) <= 2:
                continue
            return False
        if op == "insert" and (set(y) <= DROPPED or close and len(y) == 1 and not FIXED.match(y)):
            continue
        if op == "delete" and (set(x) <= ADDED or len(x) == 1 and (f[a - 1:a] == x or f[b:b + 1] == x) or close and len(x) == 1 and re.match("[A-Za-z]", x)):
            continue
        return False
    return True


class Known:
    """The lines of other editions, to be found by a piece of theirs."""

    def __init__(self, ids):
        self.lines, self.grams, self.where = [], collections.defaultdict(set), collections.defaultdict(list)
        for i in ids:
            for p in json.loads((DATA / f"{i}.json").read_text(encoding="utf-8"))["pages"]:
                for line in p["text"].splitlines():
                    raw = " ".join(line.replace("\xa0", " ").split()).replace("µ", "μ")
                    f = flat(raw)
                    if len(f) >= 4:
                        k = len(self.lines)
                        at = [n for n, ch in enumerate(raw) if ch != " "]
                        self.lines.append((f, raw, at, i, p["n"]))
                        for a in range(len(f) - 2):
                            self.grams[f[a:a + 3]].add(k)
        self.whole = "\n".join(q[0] for q in self.lines)

    def find(self, text):
        """The other edition's words for this text: (words, deck, page), or None. The same letters give their blanks too."""
        f = flat(text)
        if len(f) < 5 or re.fullmatch(r"[\d.,%:\[\]()−+-]+", f):
            return None
        hits = collections.Counter(k for a in range(len(f) - 2) for k in self.grams.get(f[a:a + 3], ()))
        best = None
        for k, _ in hits.most_common(12):
            q, raw, at, deck, page = self.lines[k]
            s = difflib.SequenceMatcher(None, f, q, autojunk=False)
            blocks = [b for b in s.get_matching_blocks() if b.size]
            if not blocks:
                continue
            a, b = blocks[0], blocks[-1]
            lo, hi = max(0, a.b - a.a), min(len(q), b.b + b.size + (len(f) - b.a - b.size))
            part = q[lo:hi]
            same = sum(x.size for x in blocks) / max(len(f), len(part))
            if best and same <= best[0]:
                continue
            if part == f or same >= (0.8 if len(f) >= 12 else 0.74) and noise(f, part, same >= 0.9):
                best = (same, raw[at[lo]:at[hi - 1] + 1], deck, page)
        return best and best[1:]


class Code:
    """The lines of code and of printed output of one chapter of the textbook, and of other editions of the deck."""

    def __init__(self, chapter, ids):
        sys.path.insert(0, str(DECKS.parent / "robotics" / "course-index"))
        import gen_data
        files = sorted((gen_data.BOOK_DIR / "build-src" / "vol3" / f"v3c{chapter:02d}").glob("*.py"))
        if not files:
            raise SystemExit("mend.py: the textbook's example code is not here (BOOK_DIR)")
        lines = [q for f in files for q in f.read_text(encoding="utf-8").splitlines()]
        for f in (gen_data.BOOK_DIR / "manuscript-vol3" / "chapters").glob(f"{chapter:02d}-*.md"):
            for block in re.findall(r"^```[^\n]*\n(.*?)^```", f.read_text(encoding="utf-8"), re.S | re.M):
                lines += block.splitlines()
        self.book = {q.strip() for q in lines}
        for i in ids:
            for p in json.loads((DATA / f"{i}.json").read_text(encoding="utf-8"))["pages"]:
                lines += [re.sub("^용어 +", "", q.replace("\xa0", " ")) for q in p["text"].splitlines() if SIGNS.search(q) or q.startswith("#")]
        self.lines, self.grams = [], collections.defaultdict(set)
        for raw in dict.fromkeys(q.strip() for q in lines):
            f = flat(raw)
            if len(f) >= 5:
                k = len(self.lines)
                self.lines.append((f, raw, [n for n, ch in enumerate(raw) if ch != " "]))
                for a in range(len(f) - 2):
                    self.grams[f[a:a + 3].lower()].add(k)

    def find(self, f):
        """(the book's flat text for the flat text f, its first letter in the line, the line) or None."""
        hits = collections.Counter(k for a in range(len(f) - 2) for k in self.grams.get(f[a:a + 3].lower(), ()))
        best = None
        for k, _ in hits.most_common(20):
            q, raw, at = self.lines[k]
            blocks = [b for b in difflib.SequenceMatcher(None, f, q, autojunk=False).get_matching_blocks() if b.size]
            if not blocks:
                continue
            a, b = blocks[0], blocks[-1]
            lo, hi = max(0, a.b - a.a), min(len(q), b.b + b.size + (len(f) - b.a - b.size))
            if len(f) < 10 and (lo and re.match(r"\w\w", q[lo - 1:lo + 1]) or re.match(r"\w\w", q[hi - 1:hi + 1])):
                continue  # a short piece from the middle of a word proves nothing
            if lo <= 3 and len(q) - (hi - lo) <= 3 and len(f) > 10:
                lo, hi = 0, len(q)  # but for its ends it is the whole line
            if q.startswith('"""') and 0 < lo < 3:
                lo = 0
            part = q[lo:hi]
            near = sum(0.5 for a, b in zip(blocks, blocks[1:]) if b.a - a.a - a.size == b.b - a.b - a.size for i in range(a.size, b.a - a.a) if alike(f[a.a + i], q[a.b + i]))
            same = (sum(x.size for x in blocks) + near) / max(len(f), len(part))
            if (best is None or same > best[0]) and same >= (0.62 if len(f) >= 24 else 0.68 if len(f) >= 14 else 0.75) and self.noise(f, part, 2 if raw in self.book and len(f) >= 16 and same >= 0.78 else 0):
                best = (same, part, lo, k)
        return best and (best[1], best[2], self.lines[best[3]])

    @staticmethod
    def noise(f, q, spare):
        """Are the differences those of a recognizer? spare: syllables that may be another one or missing (in long lines)."""
        for op, a, b, c, d in difflib.SequenceMatcher(None, f, q, autojunk=False).get_opcodes():
            x, y = f[a:b], q[c:d]
            if op == "equal":
                continue
            if re.search("[①-⑳ⓐ-ⓩ㉠-㉻]", x + y):
                return False
            korean = [re.findall("[가-힣]", t) for t in (x, y)]
            if len(korean[0]) != len(korean[1]) or not all(alike(i, j) for i, j in zip(*korean)):
                spare -= max(len(korean[0]), len(korean[1]))
                if spare < 0:
                    return False
            digits = [re.findall(r"\d", t) for t in (x, y)]
            if digits[0] and digits[1] and digits[0] != digits[1] or digits[1] and not digits[0] and not re.search("[A-Za-zθé|]", x) or len(digits[0]) > len(digits[1]) and not re.search("[A-Za-z|]", y):
                return False
            if len(y) - len(x) > 3 or len(x) - len(y) > 4:
                return False
        return True


SIGNS = re.compile(r"[_=\[\]{}<>\"]|\w\(")  # what code has and prose has not


def code_lines(runs, code, log):
    """Step 0 on the runs of one page: the runs of a line of code become one run for each color, with the book's text."""
    rows = []
    for r in sorted(runs, key=lambda r: (r["y"], r["x"])):
        if re.fullmatch("[①-⑳]", r["t"].strip()):
            continue  # the number at the end of a line of code is a mark of its own
        near = [q for q in rows if abs(q[-1]["y"] - r["y"]) < 2.2 and -2 <= r["x"] - (q[-1]["x"] + q[-1]["w"]) < 1.6 * r["fs"]]
        if near:
            near[-1].append(r)
        else:
            rows.append([r])
    done = 0
    for row in rows:
        text = " ".join(r["t"].strip() for r in row)
        f = flat(text)
        if len(f) < 6 or not SIGNS.search(text) and not text.startswith("#") or all(r["fit"] >= 0.93 and r["face"] == "sans" for r in row):
            continue
        got = code.find(f)
        if not got:
            continue
        part, lo, (_, raw, at) = got
        ops = difflib.SequenceMatcher(None, f, part, autojunk=False).get_opcodes()

        def place(i):  # the letter of the book's text that stands where letter i of the text read stands
            for op, a, b, c, d in ops:
                if a <= i < b:
                    return c + min(i - a, d - c) if op == "equal" else c + round((i - a) * (d - c) / (b - a))
            return len(part)
        book = raw in code.book  # a line of code; a line of another edition may be prose, and keeps its weights and faces
        kept, n = [], 0
        for r in row:  # neighbors of one look are one run
            m = len(flat(r["t"]))
            if kept and kept[-1][0].get("hue") == r.get("hue") and (book or kept[-1][0]["bold"] == r["bold"]):
                q = kept[-1][0]
                q["w"] = round(r["x"] + r["w"] - q["x"], 2)
                r["t"] = ""
            else:
                kept.append([r, n])
            n += m
        cuts = [place(k) if i else 0 for i, (_, k) in enumerate(kept)] + [len(part)]
        for (r, _), a, b in zip(kept, cuts, cuts[1:]):
            new = raw[at[lo + a]:at[lo + b - 1] + 1] if b > a else ""
            r.update(t=new + (" " if b < len(part) and new and at[lo + b] - at[lo + b - 1] > 1 else ""), low=[], code="book" if book else "line")
            if book:
                r.update(face="mono", fit=max(r["fit"], 0.9), bold=False)
        done += 1
        if log and part != f:
            print(f"code {log}: {text}  =>  {' ¦ '.join(r['t'] for r, _ in kept)}")
    runs[:] = [r for r in runs if r["t"].strip()]
    return done


def closing_quotes(runs):
    """The three quotes that end a docstring stand alone on a line and are too small for the recognizer: they are set where the
    first empty line before the code is."""
    lines = sorted((r for r in runs if re.match(r'"""', r["t"])), key=lambda r: r["y"])
    for a in lines:
        t = a["t"].strip()
        if not t.startswith('"""') or t.count('"""') > 1 or t == '"""':
            continue
        below = [r for r in runs if a["x"] - 3 < r["x"] < a["x"] + 90 and a["y"] < r["y"] < a["y"] + 200]
        rows = [a] + sorted(below, key=lambda r: r["y"])
        if any(r["t"].strip() == '"""' for r in rows[1:]):
            continue
        pitch = float(min((q["y"] - p["y"] for p, q in zip(rows, rows[1:]) if q["y"] - p["y"] > 8), default=14))
        for p, q in zip(rows, rows[1:]):
            if 1.7 * pitch < q["y"] - p["y"] < 2.4 * pitch and abs(q["x"] - a["x"]) < 6 and not re.match(r"(?:Args|Returns|Ret|Raises|Yields)\b", q["t"].strip()):
                y = round((p["y"] + q["y"]) / 2, 2)
                runs.append({"t": '"""', "x": q["x"], "y": y, "w": round(1.8 * a["fs"], 2), "fs": a["fs"], "face": "mono", "bold": False, "low": [], "fit": 0.9, "sure": 1.0, "from": a.get("from", "book")})
                break


class Words:
    """How often three letters stand together in the textbook and in the decks with a text layer."""

    def __init__(self, but):
        sys.path.insert(0, str(DECKS.parent / "robotics" / "course-index"))
        import gen_data
        self.n = collections.Counter()
        texts = [f.read_text(encoding="utf-8") for v in ("manuscript-vol1", "manuscript-vol2", "manuscript-vol3") for f in sorted((gen_data.BOOK_DIR / v).rglob("*.md"))]
        if not texts:
            raise SystemExit("mend.py: the textbook is not here (BOOK_DIR)")
        for f in DATA.glob("*.json"):
            if f.stem not in ("search", "covers", but):
                texts += [p["text"] for p in json.loads(f.read_text(encoding="utf-8"))["pages"]]
        for t in texts:
            t = " " + re.sub(r"\s+", " ", t.replace("\xa0", " ").replace("**", "").replace("µ", "μ")) + " "
            self.n.update(t[a:a + 3] for a in range(len(t) - 2))

    def support(self, text, i):
        """The rarest three letters around letter i, inside its own word (with the blank at each end of it)."""
        lo, hi = text.rfind(" ", 0, i) + 1, text.find(" ", i)
        word = " " + text[lo:hi if hi >= 0 else len(text)] + " "
        i += 1 - lo
        return min(self.n[word[a:a + 3]] for a in range(max(0, i - 2), min(i, len(word) - 3) + 1))

    def mend(self, text, alts, doubt):
        """(text, changes). alts: {number of the letter, blanks not counted: syllables that fit nearly as well}; doubt:
        {number: how sure the recognizer was} for the letters it was not quite sure of."""
        number, k = [], -1
        for ch in text:
            k += ch != " "
            number.append(k)
        changes = []
        for m in re.finditer(r"\S+", text):
            best = None
            for i in range(m.start(), m.end()):
                ch = text[i]
                korean = "가" <= ch <= "힣"
                if korean:
                    rivals = [c for c in alts.get(str(number[i]), "") if alike(c, ch)]
                else:
                    rivals = {"O": "0", "o": "0", "l": "1", "I": "1l", "V": "v", "X": "x×", "x": "×", "×": "x", "A": "Δ", "C": "c", "S": "s", "W": "w", "Z": "z", "0": "Oo", "1": "l"}.get(ch, "")
                    if ch in "oOl" and not re.search(r"[\d.]", text[max(0, i - 1):i] + text[i + 1:i + 2]):
                        continue
                if not rivals or self.support(text, i):
                    continue
                need = (3 if doubt.get(str(number[i]), 1) < 0.9 else 25) if korean else 6
                for c in rivals:
                    n = self.support(text[:i] + c + text[i + 1:], i)
                    if n >= need and (best is None or n > best[0]):
                        best = (n, i, c)
            if best:
                n, i, c = best
                changes.append(f"{text[max(0, i - 3):i + 4]} -> {c} ({n})")
                text = text[:i] + c + text[i + 1:]
        return text, changes


def breadth(t):
    """The width of a text in the decks' own typeface, in ems."""
    import glyphs as gl
    face = gl.SANS[1]
    return sum(gl.advance(face, ch) if ord(ch) in gl.cmap(face) else 0.6 for ch in t)


def parted(r):
    """A run whose corrected text names several (a ¦ between them: another weight or color) as runs side by side."""
    size = re.match(r"\{([\d.]+)(?:@([\d.]+),([\d.]+))?\}(?!.*⏎)", r["t"])
    if size:
        fs = float(size[1])
        r = {**r, "t": r["t"][size.end():], "fs": fs}
        if size[2]:
            r.update(x=float(size[2]), y=float(size[3]), w=round(breadth(r["t"]) * fs, 2))
    if "⏎" in r["t"]:  # two lines that were read as one: the box is that of the last
        lines = [t.strip() for t in r["t"].split("⏎")]
        n = len(lines) - 1
        return [q for i, t in enumerate(lines) for q in parted({**r, "t": t, "y": round(r["y"] - (n - i) * 1.2 * r["fs"], 2), "w": round(r["w"] * len(t) / max(map(len, lines)), 2)})]
    if "¦" not in r["t"]:
        return [r]
    parts = [t.strip() for t in r["t"].split("¦")]
    whole = breadth("  ".join(parts))
    out, x = [], r["x"]
    for t in parts:
        w = breadth(t) / whole * r["w"]
        out.append({**r, "t": t + " ", "x": round(x, 2), "w": round(w, 2)})
        x += w + 2 * breadth(" ") / whole * r["w"]
    out[-1]["t"] = out[-1]["t"].rstrip()
    return out


def fixes(deck_id):
    f = READ / f"{deck_id}.fix.tsv"
    out: dict = {}
    for i, line in enumerate(f.read_text(encoding="utf-8").splitlines() if f.exists() else [], 1):
        if line.strip() and not line.startswith("#"):
            part = line.split("\t")
            if len(part) != 3:
                raise SystemExit(f"mend.py: {f.name} line {i} has {len(part)} parts, not three")
            if part[0] == "*":
                out.setdefault("*", []).append((re.compile(part[1]), part[2]))
                continue
            n, _, x = part[0].partition("@")
            out.setdefault(int(n), []).append((part[1], part[2], i, float(x) if x else None))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("deck")
    ap.add_argument("--log", action="store_true")
    ap.add_argument("--raw", type=Path, help="mend this file instead of ../read/<id>.raw.json")
    ap.add_argument("--out", type=Path)
    args = ap.parse_args()
    raw = json.loads((args.raw or READ / f"{args.deck}.raw.json").read_text(encoding="utf-8"))
    known, words, byhand = Known(SISTERS[args.deck]), Words(args.deck), fixes(args.deck)
    count, lost = collections.Counter(), []
    plain_quotes = raw["how"] == "pictured" and len(re.findall("[‘’“”]", known.whole)) * 50 < len(re.findall("['\"]", known.whole))  # the other editions hardly write curly ones
    code = Code(CHAPTER[args.deck], SISTERS[args.deck]) if args.deck in CHAPTER else None
    for p in raw["pages"]:
        if code:
            count["code"] += code_lines(p["runs"], code, args.log and p["n"])
        for r in p["runs"]:
            r.pop("hue", None)
            if how := r.pop("code", False):
                r.pop("alts", None), r.pop("doubt", None), r.pop("chart", None)
                r["from"] = f"book:{CHAPTER[args.deck]}" if how == "book" else "sister"
                continue
            tail = " " if r["t"].endswith(" ") else ""
            t = r["t"].strip()
            if re.fullmatch(r"[-−]{0,2} ?\d+(?:\.\d+)?[-−·]?", t):  # a number of an axis with its tick
                t = re.sub(r"^[-−]+ ?", "−", re.sub(r"[-−·]$", "", t))
            alts, doubt = r.pop("alts", {}), r.pop("doubt", {})
            t = re.sub(r"[-−]·(?=[\dA-Z ]|$)", "−", t)
            t = re.sub(r"(?<=\d)−(?=\d+(?:\.\d+)?(?:개|cm|mm|m|초|도|N|%|쪽|배|번|차시|장))", "~", t)  # "3~4개": the wave looks like a minus
            if plain_quotes:
                t = t.translate(QUOTES)
            for pattern, new in byhand.get("*", []):
                t = pattern.sub(new, t)
            t = re.sub(r"(?<=\d )O(?=[초개번쪽주.\d])", "0", t)
            t = re.sub(r"(?<=[가-힣a-z])_([가-힣a-z]+)O(?=$|[\s.,)])", r"_\1()", t)  # the brackets of a call without arguments
            if r["face"] == "mono" or re.search(r"\bfor [x×] in\b|\w\([\w×]+[ ,@]", t):  # a variable, not a sign, unless numbers stand around it
                t = re.sub(r"(?<![\d.] )(?<![\d.])×(?! ?\d)", "x", t)
            if raw["how"] == "pictured":  # the slides set a minus, the recognizer sees a hyphen
                t = re.sub(r"(?<=[A-Z\d)\]]) - (?=[A-Z\d(])", " − ", t)
                t = re.sub(r"(?:(?<=[\s(\[=])|^)- ?(?=\d|[A-Z]{1,2}[ₓ₁₂·x×\s(])", "−", t)
            f = flat(t)
            got = known.find(t)
            if got and any(op == "replace" and re.search("[가-힣]", t[a:b]) and words.support(t, a) for op, a, b, _c, _d in difflib.SequenceMatcher(None, t, got[0], autojunk=False).get_opcodes()):
                got = None  # the words read are words too: this edition says it so
            if got:
                count["known"] += 1
                r["from"] = f"{got[1]}:{got[2]}"
                r.pop("chart", None)  # a line another edition has is no mark of a chart
                if flat(got[0]) != f:
                    count["snapped"] += 1
                    if args.log: print(f"snap {p['n']}: {t}  =>  {got[0]}  ({got[1]} {got[2]})")
                t = got[0]
                r["low"] = []
            else:
                t, changes = words.mend(t, alts, doubt)
                count["words"] += len(changes)
                if changes and args.log: print(f"word {p['n']}: {t}  [{'; '.join(changes)}]")
            r["t"] = t + tail
        p["runs"] = [r for r in p["runs"] if not r.pop("chart", False) or r["t"].strip() == "용어"]
        for old, new, line, x in byhand.get(p["n"], []):
            if old == "+":
                p["runs"].append({"t": new, "x": 0, "y": 0, "w": 0, "fs": 0, "face": "sans", "bold": False, "low": [], "fit": 0.9, "sure": 1.0, "eye": True})
                count["by eye"] += 1
                continue
            dash = lambda t: t.replace("−", "-")
            here = [r for r in p["runs"] if x is None or abs(r["x"] - x) < 6]
            hit = [r for r in here if dash(old) == dash(r["t"].strip())] or [r for r in here if len(old) > 2 and old in r["t"]]
            if not hit and new and any(new in r["t"] for r in p["runs"]):
                continue  # the rules above say so already
            if not hit:
                near = max(here, key=lambda r: difflib.SequenceMatcher(None, old, r["t"].strip(), autojunk=False).ratio(), default=None)
                lost.append(f"line {line}: page {p['n']} has no {old!r}" + (f"; the nearest is {near['t'].strip()!r}" if near else ""))
            for r in hit:
                if new.startswith(old) and r["t"].strip() == old and not re.search("[¦⏎]", new):  # letters that were not seen
                    r["w"] = round(r["w"] * breadth(new) / breadth(old), 2)
                elif new.endswith(old) and r["t"].strip() == old and not re.search("[¦⏎{]", new):
                    more = r["w"] * (breadth(new) / breadth(old) - 1)
                    r["x"], r["w"] = round(r["x"] - more, 2), round(r["w"] + more, 2)
                r["t"] = new + (" " if r["t"].endswith(" ") else "") if dash(old) == dash(r["t"].strip()) else r["t"].replace(old, new)
                r["low"] = []
                r["eye"] = True
                count["by eye"] += 1
        p["runs"] = [q for r in p["runs"] if r["t"].strip() for q in parted(r)]
        for r in p["runs"]:  # an arrow or a line of the drawing beside a word made its box too high
            wide = breadth(r["t"].strip())
            if len(r["t"].strip()) > 1 and r["face"] == "sans" and r["fs"] > 1.45 * r["w"] / wide and not any(q is not r and abs(q["y"] - r["y"]) < 1.5 and abs(q["fs"] - r["fs"]) < 0.1 * r["fs"] for q in p["runs"]):
                r["fs"] = round(2 * 1.04 * r["w"] / wide) / 2
                count["sizes"] += 1
        if code:
            closing_quotes(p["runs"])
    if lost:
        raise SystemExit(f"mend.py: {args.deck}.fix.tsv\n  " + "\n  ".join(lost))
    out = args.out or READ / f"{args.deck}.json"
    out.write_text(json.dumps(raw, ensure_ascii=False, indent=0) + "\n", encoding="utf-8", newline="\n")
    runs = [r for p in raw["pages"] for r in p["runs"]]
    print(f"{args.deck}: {len(runs)} runs; {dict(count)}; {sum(bool(r['low']) for r in runs)} left to look at")


if __name__ == "__main__":
    main()
