"""Headings and GitHub anchors of the manuscript chapters.

    python -I midterm/tools/headings.py [--check-github]

Reads midterm/web/manifest.json, the chapters of volumes 1 and 2 (midterm/web/) and of volume 3
(guide/web/vol3/, or midterm/web/vol3/ where the manifest says so), and prints a count per volume.
Other tools import `chapter_headings(path)` and `gh_anchor`.

The anchor follows GitHub's rule (github-slugger): the rendered text of the heading in lower case,
every character dropped that is not a letter, a mark, a digit (Nd or Nl; so "①" goes), "_", "-" or a
space (text in `code` marks keeps its underscores), each space turned
into "-", and a heading text met again gets "-1", "-2" and so on. Lines inside fenced code blocks are
not headings. --check-github renders three chapters (one per volume) with GitHub's Markdown API and
compares every anchor.
"""

import json
import re
import sys
import unicodedata
import urllib.request
from pathlib import Path

MID = Path(__file__).resolve().parent.parent
SP = MID.parent
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})")
HEAD = re.compile(r"^ {0,3}(#{1,6})[ \t]+(.*?)(?:[ \t]+#+)?[ \t]*$")


def plain(text: str) -> str:
    """Rendered text of an inline heading: links, code marks and emphasis marks removed."""
    parts = re.split(r"(`+)(.+?)\1", text)
    out = []
    for i in range(0, len(parts), 3):
        t = parts[i]
        t = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", t)
        t = re.sub(r"(\*\*|__)(.+?)\1", r"\2", t)
        t = re.sub(r"(?<!\w)\*(?!\s)(.+?)(?<!\s)\*", r"\1", t)
        t = re.sub(r"\\([\\`*_{}\[\]()#+\-.!])", r"\1", t)
        out.append(t)
        if i + 2 < len(parts):
            out.append(parts[i + 2].strip())
    return "".join(out).strip()


def slug(text: str) -> str:
    out = []
    for ch in plain(text).lower():
        cat = unicodedata.category(ch)
        if ch in "-_ " or cat[0] in "LM" or cat in ("Nd", "Nl"):
            out.append("-" if ch == " " else ch)
    return "".join(out)


def chapter_headings(path) -> list[dict]:
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    heads, seen, fence = [], {}, None
    for i, line in enumerate(lines, 1):
        m = FENCE.match(line)
        if m:
            mark = m.group(1)
            if fence is None:
                fence = mark
            elif (
                mark[0] == fence[0]
                and len(mark) >= len(fence)
                and not line.strip()[len(mark) :].strip()
            ):
                fence = None
            continue
        if fence is not None:
            continue
        h = HEAD.match(line)
        if not h:
            continue
        base = slug(h.group(2))
        n = seen.get(base, 0)
        seen[base] = n + 1
        heads.append(
            {
                "level": len(h.group(1)),
                "text": plain(h.group(2)),
                "anchor": base if n == 0 else f"{base}-{n}",
                "line": i,
            }
        )
    return heads


gh_anchor = slug


def chapter_files() -> list[tuple[int, Path, dict]]:
    manifest = json.loads((MID / "web" / "manifest.json").read_text(encoding="utf-8"))
    out = []
    for vol, entries in manifest["volumes"].items():
        for e in entries:
            if vol == "3":
                base = (
                    SP / "guide" / "web" / "vol3"
                    if e["cache"] == "guide/web/vol3"
                    else MID / "web" / "vol3"
                )
            else:
                base = MID / "web" / f"vol{vol}"
            out.append((int(vol), base / e["name"], e))
    return out


def check_github(paths) -> int:
    bad = 0
    for p in paths:
        body = json.dumps(
            {"text": Path(p).read_text(encoding="utf-8"), "mode": "markdown"}
        ).encode()
        req = urllib.request.Request(
            "https://api.github.com/markdown",
            data=body,
            headers={
                "User-Agent": "study-notes-fetch",
                "Content-Type": "application/json",
            },
        )
        with urllib.request.urlopen(req, timeout=120) as r:
            html = r.read().decode("utf-8")
        theirs = re.findall(r'id="user-content-([^"]+)"', html)
        theirs = [urllib.request.unquote(t) for t in theirs]
        ours = [h["anchor"] for h in chapter_headings(p)]
        diff = [(a, b) for a, b in zip(ours, theirs, strict=False) if a != b]
        print(
            f"{Path(p).name}: ours {len(ours)}, GitHub {len(theirs)}, differing {len(diff)}"
            + ("" if len(ours) == len(theirs) else "  COUNT DIFFERS")
        )
        for a, b in diff[:10]:
            print("   ours", a, "| GitHub", b)
        bad += len(diff) + (len(ours) != len(theirs))
    return bad


def main() -> int:
    files = chapter_files()
    for vol in (1, 2, 3):
        n = sum(len(chapter_headings(p)) for v, p, _ in files if v == vol)
        print(
            f"vol{vol}: {sum(1 for v, *_ in files if v == vol)} chapters, {n} headings"
        )
    if "--check-github" in sys.argv:
        picks = [
            p
            for v, p, _ in files
            if (v, p.name[:2]) in {(1, "01"), (2, "09"), (3, "08")}
        ]
        extra = [a for a in sys.argv[1:] if a.endswith(".md")]
        return 1 if check_github(picks + extra) else 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
