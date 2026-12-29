"""Build every page of the site's sources again, side by side, and say which built files were not up to date.

python -X utf8 rebuild_all.py [--python <exe>]     last line: OK: <n> builds, nothing changed   (exit 0)
                                                   or: CHANGED: <n> files ...                    (exit 3)
                                                   or: FAILED: ...                               (exit 1)

A page in site/out is made from a built page, and that from a generator, a template or a content file. A change in a
source whose page is not built again stays out of the site without any test failing (2026-12-22: the line on
licenses.txt was in the index's build.py and not on the published main page). So run this before build_site.py.
It compares the working tree before and after the builds with git, so commit or stage other work first if you want a
clear answer. The builders need no network and no course repository beyond what they need anyway.

Not built here: exercise/page/build.py (it needs the learner's own notebook cells), the guide's generators (gen_*.py;
some need the PC), and the pages without a builder (robotics/intro/ch1.html and ch2.html, robotics/glossary/glossary.html).
"""

from __future__ import annotations

import hashlib
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
SP = HERE.parent
PY = sys.argv[sys.argv.index("--python") + 1] if "--python" in sys.argv else sys.executable

# name, folder under self-study, the arguments of each run
BUILDS = [
    *[(c, f"robotics/{c}/page", [["build.py"]]) for c in
      ("ch4", "ch5", "ch6", "ch7", "ch8", "ch9", "ch10", "ch11", "ch12", "ch13", "team")],
    ("day2", "robotics/day2/page", [["build.py"], ["build.py", "--web"]]),
    ("practice", "robotics/practice", [["build.py"]]),
    ("wiki", "robotics/wiki", [["build.py"]]),
    ("materials", "robotics/materials", [["build.py"]]),
    ("depth", "depth", [["build.py"]]),
    ("dwa", "dwa", [["build.py"]]),
    ("cone", "cone", [["build.py"]]),
    ("hbkb", "hbkb/page", [["build.py"]]),
    ("midterm", "midterm", [["build.py"]]),
    ("notebooks", "exercise/page", [["build_notebooks.py", "--from-pages"]]),
    ("solutions", "guide/edge-solutions", [["build_solutions.py"]]),
    ("guide", "guide", [["build.py"]]),
    ("trainer", "trainer", [["build.py"]]),
    *[(m, m, [["build.py"]]) for m in ("detgrad", "symbols", "linalg", "rank")],
]
# Pages made from the pages above, one after the other: roadmap/more/<key>.md puts lessons into a built chapter page.
AFTER = [("roadmap", "roadmap", [["build.py"]])]
LAST = ("index", "robotics/course-index", [["gen_data.py"], ["build.py"]])  # it reads the built pages


def state() -> dict[str, str]:
    """Every changed or new file of self-study with the hash of its content now."""
    names = subprocess.run(["git", "-c", "core.quotepath=false", "ls-files", "-mo", "--exclude-standard", "-z", "."],
                           cwd=SP, capture_output=True, check=True).stdout.decode("utf-8").split("\0")
    return {n: hashlib.sha256((SP / n).read_bytes()).hexdigest() for n in names if n and (SP / n).is_file()}


def run(job: tuple) -> tuple[str, bool, str]:
    name, folder, runs = job
    if not (SP / folder / runs[0][0]).exists():
        return name, True, "no builder"
    for args in runs:
        r = subprocess.run([PY, "-B", "-X", "utf8", *args], cwd=SP / folder, capture_output=True, encoding="utf-8",
                           errors="replace")
        if r.returncode:
            return name, False, (r.stderr or r.stdout).strip().split("\n")[-1][:300]
    lines = r.stdout.strip().split("\n")
    return name, True, lines[-1][:110] if lines else ""


def main() -> None:
    before = state()
    with ThreadPoolExecutor(8) as pool:
        results = list(pool.map(run, BUILDS))
    results += [run(job) for job in (*AFTER, LAST)]
    for name, ok, line in results:
        print(f"{'ok  ' if ok else 'FAIL'} {name}: {line}")
    failed = [name for name, ok, _ in results if not ok]
    if failed:
        print("FAILED: " + ", ".join(failed))
        sys.exit(1)
    after = state()
    changed = [f for f in sorted(set(before) | set(after)) if before.get(f) != after.get(f)]
    if changed:
        print(f"CHANGED: {len(changed)} files were not up to date: " + ", ".join(changed))
        sys.exit(3)
    built = sum(1 for _, _, line in results if line != "no builder")
    print(f"OK: {built} builds, nothing changed")


if __name__ == "__main__":
    main()
