"""Write inventory.json: what Codex's commit e0f6159 added to the site, for the stages that review and translate it.

pages     Codex's three pages (ch1, ch2, glossary): key, source, title and every section of SP/site/anchors.json.
figures   one entry per slide of SP/decks/figures.json (118): deck, page, model (the scene) and params (the scene's
          controls, read from SP/decks/interactive/Scenes.jsx by bundling it with the kit's esbuild).
examples  one entry per slide of SP/decks/examples.json (239): deck, page, language, lines, korean (the code holds
          Hangul) and course_file, the file of the course repository at the commit COURSE_COMMIT that the slide's
          code shows part of (src/<NN-name>/<file>), or null. A file counts when at least half of the example's significant lines
          (stripped, 4 characters or more, not only brackets) occur among the file's stripped lines, and at least
          two of them do; match gives the counts and the share, and nearest names the best file when two or more
          lines agree but fewer than half.
nav       the navigation features and where their code lives.

Run from anywhere with Python 3.12 or later:  python inventory.py
Needs git, node and SP/decks/interactive/node_modules (npm ci in that folder). Reads the course repository with git
only (read-only).

The class commit is pinned (COURSE_COMMIT): the decks in examples.json belong to the chapters taught up to it. On
2026-12-15 at 10:26 the course repository went on to 84266b6, which adds src/15-manipulation; read at that HEAD, the
contact loop of the deck mujoco, page 40 (chapter 4), counted as part of the new b05_friction_cone.py (three shared
lines of five). course_head in inventory.json is the pinned commit.
"""

from __future__ import annotations

import json
import re
import subprocess
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SP = HERE.parent
DECKS = SP / "decks"
KIT = DECKS / "interactive"
COURSE = Path("C:/opt/sesac/robotics")
HANGUL = re.compile("[\uac00-\ud7a3\u3131-\u318e]")
TEXT_SUFFIXES = {".py", ".sh", ".xacro", ".urdf", ".xml", ".ps1", ".md", ".txt", ".yaml", ".yml", ".launch", ".json"}

NAV = [
    {"feature": "previous, up and next links in the bar (site reading order = the order of pages.json, where the pages of a group stand together; slide viewers follow the course index's deck order and go up to the deck's card)",
     "where": "SP/site/nav.py: _page_controls(), nav_html(deck_order=...); SP/decks/decks_site.py: viewer() passes index['decks']; SP/site/test_site.py: check_nav() checks the order and the neighbours"},
    {"feature": "button back to the top (fixed, bottom right; shown once the page is scrolled)",
     "where": "SP/site/nav.py: nav_html() (button.snav-top), CSS, _SCRIPT (toTop, syncTopButton)"},
    {"feature": "link mark '#' after each unit heading with an id (on the heading or its enclosing section or list item)",
     "where": "SP/site/anchors.py: link_units(); SP/site/build_site.py: wrap_page() calls it; SP/site/nav.py: CSS a.snav-anchor"},
    {"feature": "slide number as a link to its own slide (#p<N>), in picture and text-only viewers",
     "where": "SP/decks/decks_site.py: slide_html(), text_slide_html()"},
    {"feature": "list of the slides with a 3D model or a code example at the top of a viewer (details.dk-practice)",
     "where": "SP/decks/decks_site.py: practice_links()"},
    {"feature": "3D mark on slide-strip thumbnails of slides with a model (Codex drew it over the picture; since codex:merge it sits under the picture, at the right end of the number's row, so the pixel check of check_site.js holds)",
     "where": "SP/decks/decks_site.py: strip_html() (data-figure), STRIP_CSS"},
    {"feature": "fallback when a slide picture or thumbnail does not load (text of the slide, or the thumbnail's title)",
     "where": "SP/decks/decks_site.py: VIEWER_JS (showTranscript); SP/site/nav.py: _SCRIPT (missingImage)"},
    {"feature": "ch1, ch2 and glossary in the bar's page list and the reading order, and ch1 and ch2 in the course index",
     "where": "SP/site/pages.json; SP/robotics/course-index/gen_data.py (STUDY_PAGES, STUDY_SECTIONS, CHAPTERS), build.py (header)"},
    {"feature": "code editor (CodeMirror 6) on code blocks of the slide viewers and the study pages",
     "where": "SP/decks/interactive/editor.js -> SP/site/out/editor.js; SP/site/build_site.py: wrap_page() adds it to pages with code; decks_site.viewer() to decks in examples.json"},
    {"feature": "3D models (React Three Fiber) beside 118 slides",
     "where": "SP/decks/interactive/*.jsx -> SP/site/out/decks/figures.js; SP/decks/figures.json; decks_site.slide_html()"},
]


COURSE_COMMIT = "5a0a40f"  # the class state the run codex-1214 names; see the docstring


def git(*args: str, data: bytes | None = None) -> bytes:
    return subprocess.run(["git", "-c", "core.quotepath=false", "-C", str(COURSE), *args],
                          input=data, capture_output=True, check=True).stdout


def course_files() -> dict[str, list[str]]:
    """{path: stripped lines} of every text file under src/ at the course repository's commit COURSE_COMMIT."""
    names = [n for n in git("ls-tree", "-r", "--name-only", COURSE_COMMIT, "src/").decode("utf-8").splitlines()
             if Path(n).suffix.lower() in TEXT_SUFFIXES]
    batch = git("cat-file", "--batch", data="".join(f"{COURSE_COMMIT}:{n}\n" for n in names).encode("utf-8"))
    out, pos = {}, 0
    for name in names:
        header_end = batch.index(b"\n", pos)
        size = int(batch[pos:header_end].split()[2])
        blob = batch[header_end + 1:header_end + 1 + size]
        pos = header_end + 1 + size + 1
        try:
            text = blob.decode("utf-8")
        except UnicodeDecodeError:
            continue
        out[name] = [line.strip() for line in text.splitlines()]
    return out


def significant(code: str) -> list[str]:
    seen, out = set(), []
    for line in code.splitlines():
        s = line.strip()
        if len(s) < 4 or not re.search(r"[0-9A-Za-z\uac00-\ud7a3]", s) or s in seen:
            continue
        seen.add(s)
        out.append(s)
    return out


def best_file(code: str, files: dict[str, set[str]]) -> tuple[str | None, int, int]:
    lines = significant(code)
    if not lines:
        return None, 0, 0
    best, hits = None, 0
    for name, have in files.items():
        n = sum(line in have for line in lines)
        if n > hits:
            best, hits = name, n
    return best, hits, len(lines)


def scene_controls() -> dict:
    """{scene: controls} from the kit's Scenes.jsx, bundled for node with the kit's esbuild."""
    esbuild = KIT / "node_modules" / ".bin" / "esbuild"
    with tempfile.TemporaryDirectory() as tmp:
        entry = Path(tmp) / "entry.jsx"
        entry.write_text(
            f'import {{ scenes }} from {json.dumps((KIT / "Scenes.jsx").as_posix())};\n'
            "const out = {};\nfor (const [name, s] of Object.entries(scenes)) out[name] = s.controls;\n"
            "process.stdout.write(JSON.stringify(out));\n", encoding="utf-8")
        bundle = Path(tmp) / "entry.cjs"
        subprocess.run([str(esbuild) + (".cmd" if Path(str(esbuild) + ".cmd").exists() else ""), str(entry),
                        "--bundle", "--platform=node", "--format=cjs", f"--outfile={bundle}", "--log-level=warning"],
                       check=True, cwd=KIT)
        return json.loads(subprocess.run(["node", str(bundle)], capture_output=True, check=True).stdout)


def main() -> None:
    pages_json = json.loads((SP / "site" / "pages.json").read_text(encoding="utf-8"))
    anchors = json.loads((SP / "site" / "anchors.json").read_text(encoding="utf-8"))
    by_key = {p["key"]: p for p in pages_json["pages"]}
    pages = []
    for key in ("ch1", "ch2", "glossary"):
        page = by_key[key]
        pages.append({"key": key, "source": page["source"], "title": page["title"],
                      "sections": [{k: a[k] for k in ("id", "level", "heading") if k in a}
                                   for a in anchors[key]["anchors"]]})

    controls = scene_controls()
    figures_json = json.loads((DECKS / "figures.json").read_text(encoding="utf-8"))
    figures = []
    for deck, slides in figures_json.items():
        for number, figure in sorted(slides.items(), key=lambda item: int(item[0])):
            if figure["scene"] not in controls:
                raise SystemExit(f"{deck} p{number}: unknown scene {figure['scene']}")
            figures.append({"deck": deck, "page": int(number), "model": figure["scene"], "title": figure["title"],
                            "params": controls[figure["scene"]]})

    files = {name: set(lines) for name, lines in course_files().items()}
    examples_json = json.loads((DECKS / "examples.json").read_text(encoding="utf-8"))
    examples = []
    for deck, slides in examples_json.items():
        for number, example in sorted(slides.items(), key=lambda item: int(item[0])):
            code = example["code"]
            best, hits, total = best_file(code, files)
            shown = best if hits >= 2 and hits * 2 >= total else None
            entry = {"deck": deck, "page": int(number), "language": example["language"],
                     "lines": len(code.splitlines()), "korean": bool(HANGUL.search(code)),
                     "course_file": shown, "match": {"lines": hits, "of": total,
                                                     "share": round(hits / total, 2) if total else 0}}
            if shown is None and hits >= 2:
                entry["nearest"] = best  # some lines agree, fewer than half: a slide's own variant of this file
            examples.append(entry)

    head = git("rev-parse", "--short", COURSE_COMMIT).decode().strip()
    result = {"about": "Codex's commit e0f6159 as joined to the site on 2026-12-14 and 2026-12-15 (stage codex:merge); see inventory.py",
              "course_head": head, "pages": pages, "figures": figures, "examples": examples, "nav": NAV}
    (HERE / "inventory.json").write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    mapped = sum(e["course_file"] is not None for e in examples)
    print(f"OK: {len(pages)} pages, {len(figures)} figures ({len(controls)} scenes), {len(examples)} examples "
          f"({sum(e['korean'] for e in examples)} with Korean, {mapped} mapped to course files at {head})")


if __name__ == "__main__":
    main()
