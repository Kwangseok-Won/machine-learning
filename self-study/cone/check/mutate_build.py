"""Mutation test of build.py: each case copies the inputs into a new folder, breaks one thing and expects the build to
stop; the unbroken copy must build. Cases: a typed number that data.json does not give, an em dash, the construction A가
아니라 B, an exclamation mark, the old word for the world frame, a mark without data, a link to a missing id, an unlisted
external link, a deck page out of range, a chapter 4 anchor that does not exist, nine claims that data.json no longer
supports (page 32's table, the ratio of a contact force, the force while the box slips, in the recorded rows and at every
step, the creep with impratio 10, page 39's box with the default setting, the sideways pull, page 35's lines, the English rewrite's numbers), a count in words that
the list does not have, Korean code in a quoted line, Korean outside a string in the page script, a banned name and an
unbalanced tag.

    python -X utf8 check/mutate_build.py . <scratch folder>      (from the cone folder; every line must start with ok)
"""
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

SRC = Path(sys.argv[1]).resolve()
ROOT = Path(sys.argv[2]) / time.strftime("mut-%H%M%S")
FILES = ["build.py", "data.json", "style.css", "page.js", "cone3d.js", "page.template.html"]


def edit(folder: Path, name: str, old: str, new: str) -> None:
    p = folder / name
    s = p.read_text(encoding="utf-8")
    assert s.count(old) == 1, (name, s.count(old), old)
    p.write_text(s.replace(old, new), encoding="utf-8")


def data_edit(folder: Path, fn) -> None:
    p = folder / "data.json"
    d = json.loads(p.read_text(encoding="utf-8"))
    fn(d)
    p.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")


CASES = {
    "none": lambda f: None,
    "typed number": lambda f: edit(f, "content/02-wedge.html", "한쪽의 몫은 {{half|.3f}} N입니다", "한쪽의 몫은 0.985 N입니다"),
    "em dash": lambda f: edit(f, "content/00-hero.html", "그 두 쪽을 천천히 다시 그립니다.", "그 두 쪽을 — 천천히 다시 그립니다."),
    "A가 아니라 B": lambda f: edit(f, "content/00-hero.html", "그 두 쪽을 천천히 다시 그립니다.", "그 두 쪽을 읽는 것이 아니라 다시 그립니다."),
    "exclamation": lambda f: edit(f, "content/00-hero.html", "그 두 쪽을 천천히 다시 그립니다.", "그 두 쪽을 천천히 다시 그립니다!"),
    "world frame": lambda f: edit(f, "content/04-bench.html", "월드 좌표계(world frame)", "세계 좌표계(world frame)"),
    "bad mark": lambda f: edit(f, "content/02-wedge.html", "한쪽의 몫은 {{half|.3f}} N입니다", "한쪽의 몫은 {{halff|.3f}} N입니다"),
    "missing id": lambda f: edit(f, "content/00-hero.html", 'href="#turn"', 'href="#turns"'),
    "external link": lambda f: edit(f, "content/09-more.html", "oldid=1390799154", "oldid=1390799155"),
    "deck page": lambda f: edit(f, "content/09-more.html", "index.html#p43", "index.html#p143"),
    "chapter 4": lambda f: edit(f, "content/09-more.html", "../ch4/index.html#s15", "../ch4/index.html#s99"),
    "page 32": lambda f: data_edit(f, lambda d: d["sweep"][3].__setitem__("elliptic", 0.81)),
    "contact force": lambda f: data_edit(f, lambda d: d["ratios"]["ell10"].__setitem__("worst", 1.01)),
    "slipping force": lambda f: data_edit(f, lambda d: d["replay"]["runs"]["pyr1/0.95"]["t"].__setitem__(40, 0.5)),
    "every step": lambda f: data_edit(f, lambda d: d["ratios"]["pyr1"].__setitem__("least_sliding", 0.95)),
    "sideways pull": lambda f: data_edit(f, lambda d: d["side"]["runs"]["pyr10"]["landed"].__setitem__("after", 0.3)),
    "page 35": lambda f: data_edit(f, lambda d: d["p35"].__setitem__("normal_off", 5.0)),
    "count in words": lambda f: edit(f, "content/07-fixes.html", "잘못 읽기 쉬운 곳이 여덟 군데", "잘못 읽기 쉬운 곳이 일곱 군데"),
    "creep": lambda f: data_edit(f, lambda d: d["creep_rate"]["ell10"].__setitem__(3, 0.6)),
    "heavy box": lambda f: data_edit(f, lambda d: d["lab2_default"][3].__setitem__("out", None)),
    "english numbers": lambda f: data_edit(f, lambda d: d["printed"]["b04"].__setitem__(5, d["printed"]["b04"][5].replace("0.7", "0.8"))),
    "korean code": lambda f: data_edit(f, lambda d: d["code"]["b04"].__setitem__(12, "    모델, 데이터 = 만들기(쥐는_힘=쥐는_힘)")),
    "korean script": lambda f: edit(f, "page.js", "  const API = window.__cone = window.__cone || {};", "  const 힘 = 1;\n  const API = window.__cone = window.__cone || {};"),
    "banned name": lambda f: edit(f, "content/09-more.html", "2026-12-23 작성.", "2026-12-23 작성(Hermes)."),
    "unbalanced": lambda f: edit(f, "content/08-check.html", "</details>\n</section>", "\n</section>"),
}

failed = False
for name, fn in CASES.items():
    folder = ROOT / "self-study" / name.replace(" ", "_")
    folder.mkdir(parents=True)
    site = ROOT / "self-study" / "site"
    if not site.exists() and (SRC.parent / "site" / "anchors.json").exists():
        site.mkdir()
        shutil.copy2(SRC.parent / "site" / "anchors.json", site / "anchors.json")
    for f in FILES:
        shutil.copy2(SRC / f, folder / f)
    shutil.copytree(SRC / "content", folder / "content")
    fn(folder)
    done = subprocess.run([sys.executable, "-X", "utf8", "build.py"], cwd=folder, capture_output=True, text=True, encoding="utf-8", check=False)
    last = (done.stdout + done.stderr).strip().splitlines()[-1]
    stopped = done.returncode != 0
    expect = name != "none"
    print(f"{'ok  ' if stopped == expect else 'FAIL'} {name:16s} -> {last[:150]}")
    failed = failed or stopped != expect
sys.exit(1 if failed else 0)
