"""Count the words of terms.tsv in the course's own text and write the counts into the table.

    python count_terms.py --book <clone of the textbook>            print what differs from the table (exit 1 if any)
    python count_terms.py --book <clone of the textbook> --write    write the counts

Columns: deck = the decks learn* and field* (SP/decks/data), book = volume 3, chapters 14 to 20 (without code),
vol2 = volume 2 (without code). A cell is "Korean/English": how often the Korean word and how often the English word
stands there. The Korean count is of the letters, so it also counts the word inside longer ones (학습 in 모방 학습).
A term without a Korean word has "-/English". Standard library only.
"""
import argparse
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SP = HERE.parent
TABLE = HERE / "terms.tsv"


def prose(text: str) -> str:
    """A manuscript chapter without its code blocks and inline code."""
    return re.sub(r"`[^`\n]*`", " ", re.sub(r"```[\s\S]*?```", " ", text))


def sources(book: Path) -> dict[str, str]:
    decks = ["\n".join(page["text"] for page in json.loads(path.read_text(encoding="utf-8"))["pages"])
             for path in sorted((SP / "decks" / "data").glob("*.json")) if path.stem.startswith(("learn", "field"))]
    volume3 = [p for p in sorted((book / "manuscript-vol3" / "chapters").glob("*.md")) if "14" <= p.name[:2] <= "20"]
    volume2 = sorted((book / "manuscript-vol2" / "chapters").glob("*.md"))
    assert decks and len(volume3) == 7 and len(volume2) >= 20, "decks or manuscript chapters are missing"
    return {"deck": "\n".join(decks), "book": "\n".join(prose(p.read_text(encoding="utf-8")) for p in volume3),
            "vol2": "\n".join(prose(p.read_text(encoding="utf-8")) for p in volume2)}


def count_english(word: str, text: str) -> int:
    pattern = re.sub(r"\\?[ -]", lambda _: "[ -]", re.escape(word))  # a blank and a hyphen count as the same
    return len(re.findall(rf"(?<![A-Za-z]){pattern}s?(?![A-Za-z])", text, flags=re.IGNORECASE))


def cells(korean: str, english: str, texts: dict[str, str]) -> list[str]:
    return [f"{text.count(korean) if korean else '-'}/{count_english(english, text)}" for text in texts.values()]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--book", type=Path, required=True)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    texts = sources(args.book)
    lines, changed = TABLE.read_text(encoding="utf-8").rstrip("\n").split("\n"), []
    for i, line in enumerate(lines[1:], 1):
        if line.startswith("#"):
            continue
        row = line.split("\t")
        assert len(row) == 9, f"terms.tsv line {i + 1}: {len(row)} cells"
        found = cells(row[1], row[0], texts)
        if row[4:7] != found:
            changed.append(f"{row[0]}: {row[4:7]} -> {found}")
            row[4:7] = found
            lines[i] = "\t".join(row)
    if args.write:
        TABLE.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
        print(f"OK: {len(changed)} rows changed")
        return
    for line in changed:
        print(line)
    print("OK: the counts are those of the table" if not changed else f"{len(changed)} rows differ")
    sys.exit(1 if changed else 0)


if __name__ == "__main__":
    main()
