"""Mutation test of build.py: each case copies the inputs into a new folder, breaks one thing and expects the build to
stop; the unbroken copy must build. Fifteen cases: a typed number and a typed pair that data.json does not give, an em
dash, the construction A가 아니라 B, an exclamation mark, a mark without data, a link to a missing id, an unlisted
external link, a deck page out of range, three claims that data.json no longer supports (the third: the English
rewrite prints other numbers than the class code), Korean code in a quoted line, a banned name and an unbalanced tag.

    python -X utf8 check/mutate_build.py . <scratch folder>      (from the dwa folder; every line must start with ok)
"""
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

SRC = Path(sys.argv[1])
ROOT = Path(sys.argv[2]) / time.strftime("mut-%H%M%S")
FILES = ["build.py", "data.json", "style.css", "page.js", "score3d.js", "page.template.html"]


def edit(folder: Path, name: str, old: str, new: str) -> None:
    p = folder / name
    s = p.read_text(encoding="utf-8")
    assert s.count(old) == 1, (name, old)
    p.write_text(s.replace(old, new), encoding="utf-8")


def data_edit(folder: Path, fn) -> None:
    p = folder / "data.json"
    d = json.loads(p.read_text(encoding="utf-8"))
    fn(d)
    p.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")


CASES = {
    "none": lambda f: None,
    "typed number": lambda f: edit(f, "content/00-hero.html", "로봇은 0.1초마다", "로봇은 0.137초마다"),
    "typed pair": lambda f: edit(f, "content/02-window.html", "(v₀, ω₀) = (0.4, 0.0)", "(v₀, ω₀) = (0.43, 0.0)"),
    "em dash": lambda f: edit(f, "content/00-hero.html", "그림은 직접 움직일 수 있습니다.", "그림은 직접 — 움직일 수 있습니다."),
    "A가 아니라 B": lambda f: edit(f, "content/00-hero.html", "그림은 직접 움직일 수 있습니다.", "그림은 보는 것이 아니라 움직이는 것입니다."),
    "exclamation": lambda f: edit(f, "content/00-hero.html", "움직일 수 있습니다.", "움직일 수 있습니다!"),
    "bad mark": lambda f: edit(f, "content/00-hero.html", "{{p81.n}}개</li>", "{{p81.nn}}개</li>"),
    "missing id": lambda f: edit(f, "content/01-glance.html", 'href="#window"', 'href="#windo"'),
    "external link": lambda f: edit(f, "content/09-more.html", "https://doi.org/10.1109/100.580977", "https://doi.org/10.1109/100.58097"),
    "deck page": lambda f: edit(f, "content/09-more.html", "index.html#p111", "index.html#p211"),
    "claim": lambda f: data_edit(f, lambda d: d["too_fast"].__setitem__("brake_now_hits", 1)),
    "page96": lambda f: data_edit(f, lambda d: d["printed_class"]["b09"].__setitem__(0, "창 안의 후보 105개 중 버린 것 57개")),
    "english numbers": lambda f: data_edit(f, lambda d: d["printed"]["b09"].__setitem__(0, "Of the 105 candidates in the window, 57 were discarded")),
    "korean code": lambda f: data_edit(f, lambda d: d["code"]["dwa"].__setitem__(4, "최고_v, 최저_v = 0.5, 0.0")),
    "banned name": lambda f: edit(f, "content/09-more.html", "2026-12-10 작성.", "2026-12-10 작성(Hermes)."),
    "unbalanced": lambda f: edit(f, "content/08-check.html", "</details>\n</section>", "\n</section>"),
}

failed = False
for name, fn in CASES.items():
    folder = ROOT / name.replace(" ", "_")
    folder.mkdir(parents=True)
    for f in FILES:
        shutil.copy2(SRC / f, folder / f)
    shutil.copytree(SRC / "content", folder / "content")
    fn(folder)
    done = subprocess.run([sys.executable, "-X", "utf8", "build.py"], cwd=folder, capture_output=True, text=True, encoding="utf-8", check=False)
    last = (done.stdout + done.stderr).strip().splitlines()[-1]
    stopped = done.returncode != 0
    expect = name != "none"
    print(f"{'ok  ' if stopped == expect else 'FAIL'} {name:14s} -> {last[:150]}")
    failed = failed or stopped != expect
sys.exit(1 if failed else 0)
