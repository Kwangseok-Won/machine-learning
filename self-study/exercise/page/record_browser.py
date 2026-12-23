"""Record the browser run of the notebook pages.

python -X utf8 record_browser.py <scratch dir of check_notebooks.js --all> [<another> ...] [--show]

Reads all-<key>.json (every cell's saved and live output as the page shows them), compares each code cell with its
saved output by the rule of env/run_notebooks.py, and with what the Jupyter kernel printed (runs/notebooks/<stem>.txt),
and writes runs/notebooks/browser.json: per notebook the seconds, the counts and every cell's comparison, status and
the reason why the browser gives another output than the kernel (reason(); each_run also for a cell whose value is new
in every run and matched this time). The reasons are the keys of WHY_KO in
build_notebooks.py, which puts them on the pages. A cell without a reason stops the script with both outputs; --show
prints every cell with a reason: read them after a change of the notebooks.
"""

from __future__ import annotations

import importlib.util
import json
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
EXS = HERE.parent
RUNS = EXS / "runs" / "notebooks"
KINDS = ("same", "numbers differ", "differs", "not run before", "skipped")
ERROR_LINE = re.compile(r"^[A-Za-z_][\w.]*(?:Error|Exception|Interrupt|Exit|Warning|StopIteration)\b")
LEFT_OUT = re.compile(r"\n\[\.\.\. \d+ characters left out in this file \.\.\.\]\n")



def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def error_line(text: str) -> str:
    """The line of a traceback that names the error, as the kernel's record writes it."""
    lines = [ln for ln in text.strip().split("\n") if ln.strip()]
    named = [ln for ln in lines if ERROR_LINE.match(ln)]
    return "[error] " + (named[-1] if named else lines[-1] if lines else "")


def flat(parts: list) -> str:
    """The parts of a cell's output as text; the page's own notes are not output."""
    out = []
    for p in parts:
        if p["kind"] == "note":
            continue
        text = error_line(p["text"]) if p["kind"] == "error" else "[picture]" if p["kind"] == "picture" else p["text"]
        out.append(text.rstrip("\n"))
    return "\n".join(out)


def kernel_outputs(stem: str) -> dict:
    """{cell: text} of the kernel run: a cell's '### kernel' part, or the survey's '### now' where they agree."""
    out: dict = {}
    cell, part = None, None
    for line in (RUNS / f"{stem}.txt").read_text(encoding="utf-8").replace("\r\n", "\n").split("\n"):
        m = re.match(r"## cell (\d+) \[", line)
        if m:
            cell, part = int(m.group(1)), None
            out[cell] = {}
        elif cell is not None and re.match(r"### (saved|now|kernel)\b", line):
            part = line.split()[1]
            out[cell][part] = []
        elif part:
            out[cell][part].append(line)
    return {k: "\n".join(v.get("kernel", v.get("now", []))).strip("\n") for k, v in out.items()}


def like_kernel(text: str, kernel: str) -> tuple[str, str]:
    """Both texts ready to compare: errors by their naming line, pictures as text, only the head of a clipped one."""
    if "[error]" in kernel:
        head, _, tail = kernel.partition("[error] ")
        kernel = head + "[error] " + tail.split("\n")[0]
    elif "[traceback tail]" in kernel:
        kernel = kernel.split("[traceback tail]")[0] + error_line(kernel)
    kernel = re.sub(r"(\[error\] SyntaxError: .*) \([\w<>-]+(?:\.py)?, line \d+\)", r"\1", kernel)
    kernel = re.sub(r"<Figure size [^>]*>", "[picture]", kernel)
    cut = LEFT_OUT.search(kernel)
    if cut:
        return text[:cut.start()], kernel[:cut.start()]
    return text, kernel


def reason(code: str, live: str, kernel: str) -> str | None:
    """Why the browser's output is another one than the kernel's: a key of build_notebooks.py WHY_KO, or None."""
    def has(pattern: str) -> bool:
        return re.search(pattern, code) is not None

    def shape(text: str) -> str:
        return re.sub(r"[-+]?\d+(?:[.,]\d+)*", "#", text)

    if has(r"sys\.argv|argparse"):
        return "argv"
    if has(r"inspect\.stack"):
        return "stack"
    if has(r"globals\(\)|\bhelp\(input\)"):
        return "names"
    if shape(live) == shape(kernel):  # only numbers
        return "bits32" if has(r"\bid\(|\bhash\((?!\s*[\"'])|getsizeof") else "each_run"
    if live.replace(", dtype=int64", "") == kernel:
        return "bits32"
    if has(r"\bhelp\("):
        return "docs"
    if sorted(live) == sorted(kernel):  # the order of a set
        return "each_run"
    if has(r"getcwd|listdir|\bglob\.glob\(|os\.walk"):
        return "path"
    if has(r"\bzlib\b"):
        return "zlib"
    return None


def main(argv: list) -> int:
    show = "--show" in argv
    folders = [Path(a) for a in argv if not a.startswith("--")]
    if not folders:
        print(__doc__)
        return 2
    run = load("run_notebooks", EXS / "env" / "run_notebooks.py")
    build = load("build_notebooks", HERE / "build_notebooks.py")
    kernel = json.loads((RUNS / "kernel.json").read_text(encoding="utf-8"))["notebooks"]
    results, browsers = {}, set()
    for folder in folders:
        for f in sorted(folder.glob("all-*.json")):
            data = json.loads(f.read_text(encoding="utf-8"))
            browsers.add(data["browser"])
            results.update(data["notebooks"])
    missing = [s for s in kernel if s not in results]
    if missing or len(browsers) != 1:
        print(f"notebooks without a browser run: {missing}; browsers: {sorted(browsers)}")
        return 1
    name, version = browsers.pop().split("/", 1)
    out = {"made": datetime.now(timezone(timedelta(hours=9))).date().isoformat(),
           "browser": f"{ {'Chrome': 'Chromium', 'Edg': 'Edge'}.get(name, name)} {version.split('.')[0]}",
           "pyodide": build.PYODIDE["version"], "notebooks": {}}
    unexplained = 0
    for stem in kernel:
        r = results[stem]
        texts = kernel_outputs(stem)
        cells = {}
        for c in r["cells"]:
            saved, live = flat(c["saved"]), flat(c["live"])
            status = "skipped" if c["run"] == "skipped" else c["run"]
            compare = run.compare(saved, live, None if c["first"] else 1, status)
            why = None
            a, b = like_kernel(run.norm(live), run.norm(texts.get(c["cell"], "")))
            # The kernel's record has a table of pandas as plain text: there only the two comparisons are set side by side.
            table = any(p["kind"] == "table" for p in c["live"])
            other = not table and re.sub(r"\d", "#", a) != re.sub(r"\d", "#", b)
            if compare not in ("same", "skipped") and (other or kernel[stem]["cells"][str(c["cell"])]["compare"] == "same"):
                why = reason(c["code"], a, b)
                if why is None or show:
                    print(f"--- {stem} cell {c['cell']}: {compare}, {why}\n{c['code'][:300]}\n  browser: {a[:500]!r}"
                          f"\n  kernel:  {b[:500]!r}")
                unexplained += why is None
            # A value that is new in every run may match by chance (the order of a small set), so its reason does not
            # depend on this run. The page shows a reason only where the reader's output differs from the saved one.
            always_new = kernel[stem]["cells"][str(c["cell"])]["why"] == "hash_or_clock" or "%timeit" in c["code"]
            if why is None and always_new and compare != "skipped":
                why = "each_run"
            cells[str(c["cell"])] = {"compare": compare, "status": status, "why": why}
        out["notebooks"][stem] = {
            "seconds": round(r["seconds"], 1), "code_cells": len(cells),
            "errors": sum(1 for c in cells.values() if c["status"] == "error"),
            "compare": {k: sum(1 for c in cells.values() if c["compare"] == k) for k in KINDS}, "cells": cells}
    totals = {k: sum(n["compare"][k] for n in out["notebooks"].values()) for k in KINDS}
    whys: dict = {}
    for n in out["notebooks"].values():
        for c in n["cells"].values():
            if c["why"]:
                whys[c["why"]] = whys.get(c["why"], 0) + 1
    print(f"{out['browser']}: {len(out['notebooks'])} notebooks, {sum(totals.values())} code cells: {totals}")
    print(f"another output than the kernel's: {whys}")
    status = {s: [i for i, c in n["cells"].items() if (c["status"] == "error") != (kernel[s]["cells"][i]["status"] == "error")]
              for s, n in out["notebooks"].items()}
    print("an error only in the browser or only in the kernel:", {s: v for s, v in status.items() if v} or "none")
    if unexplained:
        print(f"{unexplained} cells without a reason: nothing written")
        return 1
    (RUNS / "browser.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    print("OK: written runs/notebooks/browser.json")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
