"""Run the exercise repository's scripts, tests and notebooks from scratch copies.

Usage: python run_all.py <EX> <scratch W> <EXD> [scripts|tests|notebooks ...]
Never runs anything inside EX. Writes UTF-8 text into EXD/runs/ and a status
file EXD/runs/status.json (merged with what an earlier call wrote).
"""
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

EX, W, EXD = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
parts = sys.argv[4:] or ["scripts", "tests", "notebooks"]
PY = sys.executable
TOOLS = Path(__file__).parent
RUNS = EXD / "runs"
for sub in ("scripts", "tests", "notebooks"):
    (RUNS / sub).mkdir(parents=True, exist_ok=True)
status_path = RUNS / "status.json"
status = json.loads(status_path.read_text(encoding="utf-8")) if status_path.exists() else {}

ENV = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONDONTWRITEBYTECODE="1", MPLBACKEND="Agg")
LEAVE_OUT_SCRIPTS = {"owm_test.py": "uses the network and an API key from src/.env"}
SRC_SKIP = {".env", "backup.sh"}


def copy_src(dest: Path):
    dest.mkdir(parents=True, exist_ok=True)
    for f in (EX / "src").iterdir():
        if f.is_file() and f.name not in SRC_SKIP:
            shutil.copy2(f, dest / f.name)
    pkg = EX / "src" / "exercise"
    shutil.copytree(pkg, dest / "exercise", dirs_exist_ok=True,
                    ignore=shutil.ignore_patterns("__pycache__"))


def run(cmd, cwd, stdin_text=None, timeout=20):
    t0 = time.time()
    try:
        p = subprocess.run(cmd, cwd=cwd, input=stdin_text if stdin_text is not None else "",
                           capture_output=True, text=True, encoding="utf-8", errors="replace",
                           env=ENV, timeout=timeout)
        return p.returncode, p.stdout, p.stderr, round(time.time() - t0, 2)
    except subprocess.TimeoutExpired as e:
        out = e.stdout.decode("utf-8", "replace") if isinstance(e.stdout, bytes) else (e.stdout or "")
        return "timeout", out, "", timeout


def last_error_line(stderr: str) -> str:
    lines = [ln for ln in stderr.strip().splitlines() if ln.strip()]
    return lines[-1] if lines else ""


if "scripts" in parts:
    scripts = sorted((EX / "src").glob("*.py")) + [EX / "src" / "exercise" / "__init__.py", EX / "main.py"]
    for s in scripts:
        rel = s.relative_to(EX).as_posix()
        if s.name in LEAVE_OUT_SCRIPTS:
            status[rel] = {"status": "skipped", "reason": LEAVE_OUT_SCRIPTS[s.name]}
            continue
        work = W / "run" / "py" / rel.replace("/", "__")
        shutil.rmtree(work, ignore_errors=True)
        copy_src(work / "src")
        target = work / "src" / s.name if s.parent == EX / "src" else work / rel
        if not target.exists():
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(s, target)
        inp_file = TOOLS / "py_inputs" / (s.stem + ".txt")
        stdin_text = inp_file.read_text(encoding="utf-8") if inp_file.exists() else None
        code, out, err, secs = run([PY, target.name], target.parent, stdin_text)
        st = "ok" if code == 0 else ("timeout" if code == "timeout" else "error")
        rec = {"status": st, "exit": code, "seconds": secs, "stdin": stdin_text,
               "error": last_error_line(err) if st != "ok" else None}
        status[rel] = rec
        txt = [f"# {rel}", f"# run: python {s.name} (cwd = scratch copy of src/)",
               f"# stdin: {stdin_text!r}", f"# exit: {code}  seconds: {secs}", "", "## stdout", out]
        if err.strip():
            txt += ["## stderr", err]
        (RUNS / "scripts" / (rel.replace("/", "__") + ".txt")).write_text("\n".join(txt), encoding="utf-8")

if "tests" in parts:
    for t in sorted((EX / "tests").glob("*.py")):
        rel = t.relative_to(EX).as_posix()
        work = W / "run" / "tests" / t.stem
        shutil.rmtree(work, ignore_errors=True)
        copy_src(work / "src")
        shutil.copytree(EX / "tests", work / "tests", ignore=shutil.ignore_patterns("__pycache__"))
        if t.name.startswith("test_"):
            code, out, err, secs = run([PY, str(TOOLS / "plain_tests.py"), str(work / "tests"), t.name], work)
            mode = "plain runner (test_* functions called directly; pytest is not installed in PY)"
        else:
            code, out, err, secs = run([PY, t.name], work / "tests")
            mode = "as a script (pytest would not collect this file)"
        m = re.search(r"SUMMARY passed=(\d+) failed=(\d+) errors=(\d+)", out)
        st = "ok" if code == 0 else "error"
        status[rel] = {"status": st, "exit": code, "mode": mode,
                       "summary": m.group(0) if m else None,
                       "error": (last_error_line(err) or out.strip().splitlines()[-1] if out.strip() else "") if st != "ok" else None}
        txt = [f"# {rel}", f"# mode: {mode}", f"# exit: {code}", "", out]
        if err.strip():
            txt += ["## stderr", err]
        (RUNS / "tests" / (t.stem + ".txt")).write_text("\n".join(txt), encoding="utf-8")


def mask_names(text: str) -> str:
    """The records are public: names of persons are masked as on the pages (page/build_notebooks.py)."""
    import importlib.util

    path = Path(__file__).resolve().parents[1] / "page" / "build_notebooks.py"
    spec = importlib.util.spec_from_file_location("build_notebooks", path)
    pages = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(pages)
    return pages.mask_names(text)


def norm(s: str) -> str:
    s = re.sub(r"0x[0-9A-Fa-f]{6,}", "0xADDR", s)
    return "\n".join(ln.rstrip() for ln in s.strip().splitlines())


def clip(s: str, keep: int = 6000) -> str:
    """Keep the head and the tail of a very long cell output."""
    if len(s) <= 3 * keep:
        return s
    return s[:keep] + f"\n[... {len(s) - 2 * keep} characters left out in this file ...]\n" + s[-keep:]


if "notebooks" in parts:
    nbs = sorted((EX / "docs").glob("*.ipynb")) + sorted((EX / "docs" / "함수_예제").glob("*.ipynb"))
    data_files = [f for f in (EX / "docs").iterdir() if f.is_file() and f.suffix in (".csv", ".txt", ".md")]
    for nb in nbs:
        rel = nb.relative_to(EX).as_posix()
        work = W / "run" / "nb" / nb.stem
        shutil.rmtree(work, ignore_errors=True)
        docs = work / "docs"
        docs.mkdir(parents=True)
        for f in data_files:
            shutil.copy2(f, docs / f.name)
        for sub in ("fileio", "os-mkdir"):
            if (EX / "docs" / sub).is_dir():
                shutil.copytree(EX / "docs" / sub, docs / sub)
        copy_src(work / "src")
        nb_copy = docs / nb.name
        shutil.copy2(nb, nb_copy)
        inp = TOOLS / "inputs" / (nb.stem + ".txt")
        out_json = work / "result.json"
        code, out, err, secs = run([PY, str(TOOLS / "nb_exec.py"), nb_copy.name,
                                    str(inp) if inp.exists() else "-", str(out_json)], docs, timeout=180)
        if not out_json.exists():
            status[rel] = {"status": "error", "error": f"runner failed: {code} {last_error_line(err)}", "seconds": secs}
            continue
        res = json.loads(out_json.read_text(encoding="utf-8"))
        cells = res["cells"]
        same = differ = 0
        diff_cells = []
        lines = [f"# {rel}", f"# run: every code cell in order in one process (scratch copy; cwd = docs/, ../src on sys.path, network blocked);"
                 f" sample input: {res['inputs_fed']}", ""]
        for c in cells:
            a, b = norm(c["saved"]), norm(c["now"])
            if c["status"] == "skipped":
                cmp_ = "skipped"
            elif a == b:
                cmp_ = "same"
            elif not a and c["exec_count"] is None:
                cmp_ = "not run before"
            elif re.sub(r"\d", "#", a) == re.sub(r"\d", "#", b):
                cmp_ = "numbers differ"
            else:
                cmp_ = "differs"
            c["compare"] = cmp_
            if cmp_ == "same":
                same += 1
            else:
                differ += 1
                diff_cells.append({"cell": c["cell"], "compare": cmp_, "status": c["status"], "error": c["error"]})
            lines += [f"## cell {c['cell']} [{c['status']}] compare={cmp_}" + (f" error={c['error']}" if c["error"] else ""),
                      "### saved", clip(c["saved"].rstrip()), "### now", clip(c["now"].rstrip()), ""]
        n_err = sum(1 for c in cells if c["status"] == "error")
        status[rel] = {"status": "ok" if n_err == 0 else "error", "code_cells": len(cells),
                       "cells_with_error": n_err, "same_as_saved": same, "other": differ,
                       "diff_cells": diff_cells, "seconds": secs, "inputs_fed": res["inputs_fed"]}
        (RUNS / "notebooks" / (nb.stem + ".txt")).write_text(mask_names("\n".join(lines)), encoding="utf-8")
        (W / "results").mkdir(exist_ok=True)
        (W / "results" / (nb.stem + ".json")).write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")

status_path.write_text(json.dumps(status, ensure_ascii=False, indent=1, sort_keys=True), encoding="utf-8")
print("done", parts, len(status))
