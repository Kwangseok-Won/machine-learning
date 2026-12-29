"""Prepare the portal's course tree from the checked-in site and public assets."""

import hashlib
import shutil
import sys
import tarfile
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.request import urlopen

TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parent
CACHE = TOOLS / ".cache"
COURSE = ROOT / "portal/public/course"
DAY = ROOT / "robotics/day2/page"
sys.path.insert(0, str(ROOT / "site"))
import build_pages as pages  # noqa: E402

sys.path.insert(0, str(ROOT / "roadmap"))
import build as roadmap  # noqa: E402

# Only missing assets listed in build_pages.records are read from this archive.
ARCHIVE = (
    "https://codeload.github.com/Kwangseok-Won/machine-learning/tar.gz/"
    "dc3ee8771cfd9268faf0be54e798169020971775"
)
PYODIDE = "https://cdn.jsdelivr.net/pyodide/v0.28.3/full/"
CORE = pages.load(TOOLS / "pyodide.json")


def valid(path: Path, digest: str) -> bool:
    return path.is_file() and hashlib.sha256(path.read_bytes()).hexdigest() == digest


def store(path: Path, data: bytes, digest: str) -> None:
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"SHA-256 mismatch: {path.name}")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)


def assets(served: Path) -> None:
    """Keep the lab recording format of this checkout, even across site versions."""
    manifest = pages.load(pages.HERE / "publish_files.json")
    known = pages.records(pages.Plan())
    allowed = {*manifest, *known, "index.html"}
    for source in pages.OUT.rglob("*"):
        if not source.is_file():
            continue
        rel = source.relative_to(pages.OUT).as_posix()
        if rel not in allowed or source.is_symlink():
            raise ValueError(f"Unexpected file in site/out: {rel}")
    for rel in manifest:
        if rel.startswith("lab/rec/"):
            dest = served / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / "robotics/lab/data" / rel[4:], dest)

    missing = {
        rel: record
        for rel, record in known.items()
        if not (pages.OUT / rel).is_file() and not valid(served / rel, record[1])
    }
    if not missing:
        return
    print(f"Fetching {len(missing)} assets from the public site archive", flush=True)
    with (
        urlopen(ARCHIVE, timeout=120) as stream,
        tarfile.open(fileobj=stream, mode="r|gz") as archive,
    ):
        for item in archive:
            rel = item.name.partition("/")[2]
            if not item.isfile() or rel not in missing:
                continue
            size, digest = missing.pop(rel)
            if item.size != size:
                raise ValueError(f"Size mismatch: {rel}")
            store(served / rel, archive.extractfile(item).read(), digest)
    if missing:
        raise ValueError(f"Missing public assets: {list(missing)[:5]}")


# Additional imports used in the slides, exercises and chapter scripts.
EXTRA_PACKAGES = {
    "opencv-python",
    "pyyaml",
    "sqlite3",
    "scikit-learn",
    "pandas",
    "sympy",
}


def pyodide(dest: Path) -> None:
    """Mirror the runner and extra packages using its pinned lockfile."""
    cache = CACHE / "pyodide"
    dest.mkdir(parents=True)

    def fetch(name: str) -> None:
        cached = cache / name
        if not valid(cached, hashes[name]):
            with urlopen(PYODIDE + name, timeout=90) as response:
                store(cached, response.read(), hashes[name])
        shutil.copyfile(cached, dest / name)

    hashes = CORE.copy()
    lock = "pyodide-lock.json"
    fetch(lock)
    packages = pages.load(dest / lock)["packages"]
    hashes.update({p["file_name"]: p["sha256"] for p in packages.values()})
    files = {
        rel.removeprefix("pyodide/")
        for rel in pages.load(DAY / "publish_files.json")
        if rel.startswith("pyodide/")
    }
    pending = list(EXTRA_PACKAGES)
    while pending:
        package = packages[pending.pop()]
        if package["file_name"] not in files:
            files.add(package["file_name"])
            pending.extend(package["depends"])
    with ThreadPoolExecutor(max_workers=5) as pool:
        list(pool.map(fetch, sorted(files - {lock})))


def runner(target: Path, plan: pages.Plan) -> None:
    """Apply the day-2 navigation and public URL rules to its runnable edition."""
    site = pages.build_site
    # Keep the runner's own exercises, plus the standard lesson anchors.
    runner_html, _ = roadmap.more_html(
        ROOT / "roadmap/more/day2.md", base_path=DAY / "kinematics.html"
    )
    text, _ = site.wrap_page(
        "day2",
        plan.site,
        plan.pages,
        site.see_also.load_links(),
        site.kb_refs.load_links(),
        runner_html=runner_html,
    )
    # The wrapper already adds the shared editor. Drop the standalone script.
    text = text.replace('<script defer src="editor.js"></script>', "")
    html = pages.convert("day2/index.html", text, plan, {})
    dest = target / "runner"
    dest.mkdir()
    (dest / "index.html").write_text(html, encoding="utf-8", newline="\n")
    shutil.copytree(target / "day2/img", dest / "img")


def check_course(target: Path, textbook_links: bool) -> None:
    """Reuse the public-copy checks only when inputs and checks are unchanged."""
    check = hashlib.sha256(str(textbook_links).encode())
    for module in (pages, pages.leaks, pages.leaks.gen_data):
        check.update(Path(module.__file__).read_bytes())
    for path in sorted(target.rglob("*")):
        if path.is_file():
            check.update(path.relative_to(target).as_posix().encode() + b"\0")
            check.update(hashlib.sha256(path.read_bytes()).digest())
    stamp = CACHE / "checked.sha256"
    if stamp.exists() and stamp.read_text() == check.hexdigest():
        print("Public content matches the verified build", flush=True)
        return
    print("Checking links, anchors and public content", flush=True)
    problems = pages.check(target, [], textbook_links)
    if problems:
        raise SystemExit("\n".join(problems[:10]))
    stamp.write_text(check.hexdigest())


def main() -> None:
    CACHE.mkdir(exist_ok=True)
    served = CACHE / "served"
    assets(served)
    with tempfile.TemporaryDirectory(dir=CACHE) as stage:
        target = Path(stage) / "course"
        print("Building the public course and runnable chapter", flush=True)
        result = pages.build(target, served, allow_missing=False)
        plan = result["plan"]
        if "day2" in plan.pages:
            runner(target, plan)
        worker = target / "python_worker.js"
        worker.write_bytes(
            b'self.PYODIDE_HOME = "runner/pyodide/";\n' + worker.read_bytes()
        )
        check_course(target, plan.textbook_links)
        print("Preparing Pyodide and its packages", flush=True)
        pyodide(target / "runner/pyodide")
        COURSE.parent.mkdir(parents=True, exist_ok=True)
        previous = Path(stage) / "previous"
        if COURSE.exists():
            if not (COURSE / ".nojekyll").is_file():
                raise SystemExit(f"Unexpected folder at {COURSE}")
            COURSE.rename(previous)
        try:
            target.rename(COURSE)
        except OSError:
            if previous.exists():
                previous.rename(COURSE)
            raise
        print(
            f"OK: {len(plan.pages)} pages, {len(plan.decks)} decks, no missing assets"
        )


if __name__ == "__main__":
    main()
