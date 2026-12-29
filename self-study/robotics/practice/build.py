"""Build the course-index lessons from checked prose, never from the finished site."""

import json
import re
import sys
from html import escape
from pathlib import Path
from string import Template

HERE = Path(__file__).resolve().parent
SP = HERE.parents[1]
sys.path.insert(0, str(HERE.parent / "course-index"))
import gen_data  # noqa: E402

DECKS = {d["id"]: d for d in gen_data.DECKS}
GROUPS = {
    **{f"ch{20 + day}": (f"field{day}",) for day in range(1, 5)},
    "slamdeep": ("slam3", "slam4"),
    "parts": ("makeup",),
    "pyreview": ("pyfirst", "pysecond"),
}
PYTHON = {int(anchor[1:]): deck for deck, (page, anchor) in gen_data.DECK_SECTIONS.items()
          if page == "pyreview"}


def destination(deck: str, n: int) -> str:
    """Require the same period number and destination in the lesson and in the index."""
    if deck == "makeup" and 1 <= n <= 6:
        return gen_data.DECK_SECTIONS[deck][0]
    if (deck, n) in gen_data.STUDY_SECTIONS:
        page, anchor = gen_data.STUDY_SECTIONS[deck, n]
    elif deck != "makeup" and deck in gen_data.DECK_SECTIONS:
        page, anchor = gen_data.DECK_SECTIONS[deck]
    else:
        raise ValueError(f"No lesson for {deck} {n}")
    if anchor != f"s{n}":
        raise ValueError(f"Wrong section: {deck} {n} points to {page}#{anchor}")
    return page


def span(deck: str, n: int) -> tuple[int, int]:
    meta = DECKS[deck]
    starts = {period: page for period, _, page, _ in meta.get("sessions", [])}
    if not starts:
        return 1, meta["pages"]
    lo = starts[n]
    return lo, min((p - 1 for p in starts.values() if p > lo), default=meta["pages"])


def prose(value: str) -> str:
    if not value.strip() or value != value.strip() or any(c in value for c in "`\r\n\t"):
        raise ValueError(f"Invalid paragraph: {value!r}")
    if re.search(r"[—–!]|아니라|세계 좌표|점 ?구름", value):
        raise ValueError(f"Check terminology: {value}")
    if re.sub(r"\\\(.*?\\\)", "", value).find("\\") >= 0:
        raise ValueError(f"Unpaired TeX delimiter: {value}")
    return escape(value, quote=False)


def unit(key: str, deck: str, row: dict) -> tuple[str, str]:
    n = row["n"]
    meta = DECKS[deck]
    if destination(deck, n) != key:
        raise ValueError(f"{key} cannot host {deck} {n}")
    if key in {"parts", "pyreview"}:
        label = f"{n}절"
    else:
        label = f"{n}{meta.get('unit', gen_data.UNIT)}"
    lo, hi = span(deck, n)
    pages = [s["page"] for s in row["steps"]]
    if not (3 <= len(pages) <= 5 and sorted(pages) == pages and lo <= pages[0] <= pages[-1] <= hi):
        raise ValueError(f"{deck} {n}: expected ordered references in {lo}..{hi}, got {pages}")
    title = prose(row["title"])
    short = escape(f"{label} {row['title']}")
    toc = f'<li><a href="#s{n}"><span>{label}</span>{title}</a></li>'
    where = escape(meta["short"])
    if meta.get("sessions"):
        where += f" · {lo}~{hi}쪽"
    out = [
        '<section class="lesson">',
        f'<h2 id="s{n}" data-short="{short}"><span>{label}</span> {title}</h2>',
        f'<p class="where">{where}</p>',
        f'<p class="lede">{prose(row["lead"])}</p>',
    ]
    for step in row["steps"]:
        p = step["page"]
        out.append(f'<p>{prose(step["text"])} '
                   f'<span class="lab-deck-ref" data-deck="{deck}" data-deck-page="{p}">교안 {p}쪽</span></p>')
    out.extend([
        f'<p class="exercise"><strong>직접 해 보기</strong>{prose(row["exercise"])}</p>',
        '<details class="check">',
        f'<summary><span>확인 질문</span> {prose(row["question"])}</summary>',
        f'<p>{prose(row["answer"])}</p>',
        '</details>',
        '</section>',
    ])
    return toc, "\n".join(out)


def render(key: str, page: dict) -> str:
    groups, sections = [], []
    for name in GROUPS[key]:
        data = json.loads((HERE / "content" / f"{name}.json").read_text(encoding="utf-8"))
        if set(data) != {"intro", "sessions"}:
            raise ValueError(f"{name}: expected intro and sessions only")
        expected = {"makeup": list(range(1, 7)), "pyfirst": list(range(1, 6)), "pysecond": list(range(6, 11))}
        numbers = expected[name] if name in expected else [s[0] for s in DECKS[name]["sessions"]]
        if [row["n"] for row in data["sessions"]] != numbers:
            raise ValueError(f"{name}: expected sections {numbers}")
        links = []
        for row in data["sessions"]:
            deck = PYTHON[row["n"]] if key == "pyreview" else name
            link, body = unit(key, deck, row)
            links.append(link)
            sections.append(body)
        groups.append(f'<div><p>{prose(data["intro"])}</p><ol>{"".join(links)}</ol></div>')
    body = "\n".join(sections)
    toc = "\n".join(groups)
    math = (HERE / "math.html").read_text(encoding="utf-8") if r"\(" in toc + body else ""
    return Template((HERE / "lesson.html").read_text(encoding="utf-8")).substitute(
        title=escape(page["title"]), group=escape(page["group"]), count=len(sections),
        styles=(HERE / "lesson.css").read_text(encoding="utf-8"), math=math, toc=toc, body=body,
    )


def main() -> None:
    pages = json.loads((SP / "site/pages.json").read_text(encoding="utf-8"))["pages"]
    known = {page["key"]: page for page in pages}
    documents = {key: render(key, known[key]) for key in GROUPS}
    (HERE / "out").mkdir(exist_ok=True)
    for key, text in documents.items():
        path = HERE / "out" / f"{key}.html"
        if SP / known[key]["source"] != path:
            raise ValueError(f"{key}: site page points elsewhere")
        path.write_text(text, encoding="utf-8", newline="\n")
    print(f"{len(documents)} pages, {sum(h.count('<h2 ') for h in documents.values())} units")


if __name__ == "__main__":
    main()
