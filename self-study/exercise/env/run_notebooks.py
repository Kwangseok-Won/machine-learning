"""Run the notebooks of the exercise repository in this environment's Jupyter kernel, from scratch copies.

Usage (from this folder, after uv sync):
    uv run python run_notebooks.py <EX> <empty scratch folder> <EXS> [<stem> ...]      run, write <scratch>/kernel/
    uv run python run_notebooks.py --write <scratch folder> <EXS>                      record the run in EXS/runs/

EX is the exercise repository (read only), EXS is self-study/exercise. The notebook paths and the data files
come from EXS/inventory.json; the repository is never listed. For each notebook the script copies it with the
data files of docs/ and src/ and the modules of src/ (never .env, never owm_test.py) into
<scratch>/run/<stem>/, starts one kernel (kernelspec python3 of this environment) and runs the code cells in order
with a timeout per cell:

- the kernel's working folder is the copy's docs/, and ../src is appended to sys.path, as in the survey of
  2026-12-08 (EXS/tools/run_all.py and nb_exec.py);
- input() is answered from EXS/tools/inputs/<stem>.txt (a part of the prompt, a tab, the answer), and the
  prompt and the answer are printed, as the survey did;
- the network is blocked, and cells that call urlopen( or requests.get( are skipped;
- errors do not stop the run.

Each cell's outputs are flattened the way the survey flattened the saved outputs (stream text, text/plain,
"[error] name: message") and compared with the saved outputs and with the survey's run in
EXS/runs/notebooks/<stem>.txt. The run writes <scratch>/kernel/<stem>.json (every output, pictures as base64).

--write adds a "### kernel" part to the cells of EXS/runs/notebooks/<stem>.txt whose kernel output differs from
the survey's in more than digits, or whose comparison with the saved output changed, with the reason, and writes
EXS/runs/notebooks/kernel.json (per notebook: counts, the answers fed per cell, the comparison of every cell).
"""

from __future__ import annotations

import ast
import copy
import json
import os
import re
import shutil
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

TIMEOUT = 300
MISSING: set = set()  # files of the inventory that this copy of the repository does not have (named at the end)
SETUP = r'''
def _nb_setup(inputs):
    import socket
    import sys
    from pathlib import Path

    def blocked(*args, **kwargs):
        raise OSError("network disabled in this run")

    socket.socket.connect = blocked
    socket.create_connection = blocked
    socket.getaddrinfo = blocked
    sys.path.append(str(Path.cwd().parent / "src"))
    queues = {}
    for raw in inputs.splitlines():
        if not raw.strip() or raw.startswith("#"):
            continue
        key, _, answer = raw.partition("\t") if "\t" in raw else ("", "", raw)
        queues.setdefault(key, []).append(answer)
    fed = []
    shell = get_ipython()

    def fake_input(prompt=""):
        print(prompt, end="")
        key = next((k for k in queues if k and k in str(prompt)), "")
        q = queues.get(key, [])
        if not q:
            raise EOFError("no more sample input")
        answer = q.pop(0)
        fed.append([str(prompt), answer, shell.execution_count])
        print(answer)
        return answer

    shell.kernel.raw_input = fake_input
    shell.kernel._nb_fed = fed


_nb_setup(INPUTS)
del _nb_setup, INPUTS
'''
# Run after the notebook: the answers fed to input() with the execution count of their cell, and the versions
# the kernel itself imports.
PROBE = '''
def _nb_probe():
    import json
    import sys
    from importlib.metadata import version

    names = ("ipython", "ipykernel", "numpy", "pandas", "matplotlib")
    return json.dumps({"fed": get_ipython().kernel._nb_fed,
                       "versions": {"python": sys.version.split()[0], **{n: version(n) for n in names}}},
                      ensure_ascii=False)


print(_nb_probe())
'''

# Why a kernel output differs from the survey's (checked in this order; see reason_of()).
REASONS = {
    "error_format": "the survey printed the last lines of the traceback; the kernel record has '[error] name: "
                    "message' like the saved output",
    "ipython_magic": "the survey replaced the IPython magic (%...) with pass; the kernel runs it",
    "matplotlib_inline": "the kernel's inline backend shows the figure (<Figure ...>) like the saved output; the "
                         "survey's Agg backend only warned",
    "kernel_argv": "sys.argv of a Jupyter kernel (ipykernel_launcher -f <connection file>) like the learner's; the "
                   "survey's argv was its own runner",
    "ipython_namespace": "globals() of an IPython kernel holds In, Out, _ih, _dh and the like",
    "copy_path": "the working folder of the scratch copy",
    "help_text": "help() text: IPython replaces open with its own function, as in the learner's kernel",
    "kernel_stack": "the cell indents by the depth of inspect.stack(), which is deeper in a Jupyter kernel, as in "
                    "the learner's run",
    "hash_or_clock": "a new value each run: hash() of str (hash randomization), set order, the clock or random "
                     "numbers",
    "ipython_compile": "IPython compiles each top-level statement of a cell on its own, so equal constants in two "
                       "statements are two objects (id() and 'is' as in the learner's run)",
    "pandas_version": "pandas 3.0.6 of the repository's lock lays out wide frames like the saved output; the survey "
                      "ran pandas 2.3.3",
    "ipython_display": "the kernel shows the last expression with IPython's pretty printer like Jupyter; the survey "
                       "printed repr()",
    "other": "not classified; read the two outputs",
}


def norm(s: str) -> str:
    """The survey's normalization (EXS/tools/run_all.py)."""
    s = re.sub(r"0x[0-9A-Fa-f]{6,}", "0xADDR", s)
    return "\n".join(ln.rstrip() for ln in s.strip().splitlines())


def compare(saved: str, now: str, exec_count, status: str) -> str:
    a, b = norm(saved), norm(now)
    if status == "skipped":
        return "skipped"
    if a == b:
        return "same"
    if not a and exec_count is None:
        return "not run before"
    if re.sub(r"\d", "#", a) == re.sub(r"\d", "#", b):
        return "numbers differ"
    return "differs"


def flatten(outputs: list) -> str:
    """Stream text, text/plain and errors, as the survey flattened the saved outputs."""
    parts = []
    for o in outputs:
        t = o.get("output_type")
        if t == "stream":
            parts.append("".join(o.get("text", "")))
        elif t in ("execute_result", "display_data"):
            data = o.get("data", {})
            if "text/plain" in data:
                parts.append("".join(data["text/plain"]) + "\n")
        elif t == "error":
            parts.append(f"[error] {o.get('ename')}: {o.get('evalue')}\n")
    return "".join(parts)


def clip(s: str, keep: int = 6000) -> str:
    """Keep the head and the tail of a very long cell output (the survey's rule)."""
    if len(s) <= 3 * keep:
        return s
    return s[:keep] + f"\n[... {len(s) - 2 * keep} characters left out in this file ...]\n" + s[-keep:]


def parse_survey(path: Path) -> dict:
    """{cell index: {"status", "compare", "now"}} from the survey's runs/notebooks/<stem>.txt (its own parts)."""
    cells, cur, part = {}, None, None
    for line in path.read_text(encoding="utf-8").replace("\r\n", "\n").split("\n"):
        m = re.match(r"## cell (\d+) \[(\w+)\] compare=(.*?)(?: error=(.*))?$", line)
        if m:
            cur = {"status": m.group(2), "compare": m.group(3), "now": []}
            cells[int(m.group(1))] = cur
            part = None
            continue
        if cur is not None and line.startswith("### "):
            part = "now" if line == "### now" else None
            continue
        if cur is not None and part:
            cur[part].append(line)
    for c in cells.values():
        c["now"] = "\n".join(c["now"]).strip("\n")
    return cells


def copy_inputs(ex: Path, inv: dict, work: Path, rel: str) -> Path:
    """The notebook, the data files of docs/ and src/, and the modules of src/; nothing else."""
    shutil.rmtree(work, ignore_errors=True)
    (work / "docs").mkdir(parents=True)
    (work / "src").mkdir()
    for f in inv["files"]:
        p = f["path"]
        module = p.startswith("src/") and (p.endswith(".py") or f["kind"] == "data")
        data = p.startswith("docs/") and f["kind"] == "data"
        if not (module or data) or Path(p).name in (".env", "owm_test.py"):
            continue
        if not (ex / p).exists():
            MISSING.add(p)
            continue
        dest = work / p
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ex / p, dest)
    target = work / "docs" / Path(rel).name
    shutil.copy2(ex / rel, target)
    return target


def run_one(ex: Path, inv: dict, exs: Path, w: Path, rel: str) -> dict:
    import nbformat
    from nbclient import NotebookClient

    stem = Path(rel).stem
    nb_path = copy_inputs(ex, inv, w / "run" / stem, rel)
    nb = nbformat.read(nb_path, as_version=4)
    inputs_file = exs / "tools" / "inputs" / f"{stem}.txt"
    inputs = inputs_file.read_text(encoding="utf-8") if inputs_file.exists() else ""
    # nbclient stores every executed cell back into its notebook at the index it is given, so the kernel runs a
    # copy that ends with the setup cell and the probe cell; the saved outputs are read from `nb`.
    work_nb = copy.deepcopy(nb)
    setup = nbformat.v4.new_code_cell(f"INPUTS = {inputs!r}\n" + SETUP)
    probe = nbformat.v4.new_code_cell(PROBE)
    work_nb.cells += [setup, probe]
    n = len(nb.cells)
    client = NotebookClient(work_nb, timeout=TIMEOUT, kernel_name="python3", allow_errors=True,
                            resources={"metadata": {"path": str(nb_path.parent)}})
    results, count_to_cell = [], {}
    t0 = time.time()
    env_backup = os.environ.pop("MPLBACKEND", None)
    try:
        with client.setup_kernel():
            client.execute_cell(setup, n, store_history=False)
            if any(o.get("output_type") == "error" for o in setup.outputs):
                raise RuntimeError(f"{stem}: setup cell failed: {setup.outputs}")
            for idx, cell in enumerate(nb.cells):
                if cell.cell_type != "code":
                    continue
                rec = {"cell": idx, "exec_count": cell.get("execution_count"),
                       "saved": flatten(cell.get("outputs", []))}
                if "urlopen(" in cell.source or "requests.get(" in cell.source:
                    results.append({**rec, "status": "skipped", "error": "uses the network", "seconds": 0,
                                    "now": "", "outputs": []})
                    continue
                run = work_nb.cells[idx]
                c0 = time.time()
                try:
                    client.execute_cell(run, idx)
                    err = next((f"{o.get('ename')}: {o.get('evalue')}" for o in run.outputs
                                if o.get("output_type") == "error"), None)
                    status = "error" if err else "ok"
                except Exception as e:  # noqa: BLE001 (a timeout or a dead kernel is recorded, not raised)
                    status, err = "error", f"{type(e).__name__}: {str(e).splitlines()[0] if str(e) else ''}"
                if run.get("execution_count"):
                    count_to_cell[run["execution_count"]] = idx
                results.append({**rec, "status": status, "error": err, "seconds": round(time.time() - c0, 3),
                                "now": flatten(run.outputs), "outputs": [dict(o) for o in run.outputs]})
            client.execute_cell(probe, n + 1, store_history=False)
            fed_text = flatten(probe.outputs).strip()
    finally:
        if env_backup is not None:
            os.environ["MPLBACKEND"] = env_backup
    try:
        probed = json.loads(fed_text.splitlines()[-1]) if fed_text else {}
    except json.JSONDecodeError:
        probed = {}
    by_cell: dict = {}
    for prompt, answer, count in probed.get("fed", []):
        # IPython 9 counts a cell before running it (InteractiveShell.run_cell_async), so inside the cell
        # shell.execution_count is one more than the cell's In [n].
        by_cell.setdefault(str(count_to_cell.get(count - 1, -1)), []).append([prompt, answer])
    return {"notebook": rel, "seconds": round(time.time() - t0, 2), "kernel": probed.get("versions", {}),
            "cells": results, "fed": by_cell}


def last_is_expression(source: str) -> bool:
    """True when IPython would display the value of the cell's last statement (an expression that is not print())."""
    try:
        body = ast.parse("\n".join("pass" if ln.lstrip().startswith(("%", "!")) else ln
                                   for ln in source.splitlines())).body
    except SyntaxError:
        return False
    if not body or not isinstance(body[-1], ast.Expr):
        return False
    value = body[-1].value
    return not (isinstance(value, ast.Call) and isinstance(value.func, ast.Name) and value.func.id == "print")


def numbers_only(a: str, b: str) -> bool:
    """Equal once every number (with its sign and decimals) is one mark and runs of blanks are one blank."""
    def shape(t: str) -> str:
        return re.sub(r"[ \t]+", " ", re.sub(r"[-+]?\d+(?:[.,]\d+)*", "#", norm(t)))
    return shape(a) == shape(b)


def reason_of(source: str, kernel: str, survey: str) -> str:
    """Why the kernel's output differs from the survey's run (keys of REASONS)."""
    checks = (
        ("error_format", "[traceback tail]" in survey and "[error]" in kernel),
        ("ipython_magic", any(ln.lstrip().startswith("%") for ln in source.splitlines())),
        ("matplotlib_inline", "FigureCanvasAgg is non-interactive" in survey or "<Figure size" in kernel),
        ("kernel_argv", "sys.argv" in source or "argparse" in source),
        ("ipython_namespace", "globals()" in source),
        ("copy_path", "getcwd" in source),
        ("kernel_stack", "inspect.stack" in source),
        ("ipython_display", last_is_expression(source) and "".join(kernel.split()) == "".join(survey.split())),
        ("hash_or_clock", numbers_only(kernel, survey) or sorted(norm(kernel)) == sorted(norm(survey))),
        ("help_text", "help(" in source),
        ("ipython_compile", "id(" in source and " is " in source),
        ("pandas_version", "pandas" in source or "pd." in source),
        ("ipython_display", last_is_expression(source)),
    )
    return next((key for key, hit in checks if hit), "other")


def write_records(w: Path, exs: Path) -> None:
    """Add the kernel run to EXS/runs/notebooks/<stem>.txt and write EXS/runs/notebooks/kernel.json. The records are
    public: names of persons are masked as on the pages (mask_names() of EXS/page/build_notebooks.py)."""
    import importlib.util

    import nbformat

    spec = importlib.util.spec_from_file_location("build_notebooks", exs / "page" / "build_notebooks.py")
    pages = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(pages)
    inv = json.loads((exs / "inventory.json").read_text(encoding="utf-8"))
    env = json.loads((w / "kernel" / "env.json").read_text(encoding="utf-8"))
    out = {"made": datetime.now(timezone(timedelta(hours=9))).date().isoformat(), "env": env, "reasons": REASONS, "notebooks": {}}
    for f in inv["files"]:
        rel = f["path"]
        if not rel.endswith(".ipynb"):
            continue
        stem = Path(rel).stem
        res = json.loads((w / "kernel" / f"{stem}.json").read_text(encoding="utf-8"))
        kv = {**env, **res.get("kernel", {})}  # the versions the kernel imported win over the runner's
        if not out["notebooks"]:
            out["env"] = kv
        txt_path = exs / "runs" / "notebooks" / f"{stem}.txt"
        survey = parse_survey(txt_path)
        sources = {i: c.source for i, c in enumerate(nbformat.read(w / "run" / stem / "docs" / Path(rel).name,
                                                                   as_version=4).cells)}
        cells, added = {}, {}
        for c in res["cells"]:
            s = survey.get(c["cell"], {"compare": None, "now": ""})
            kernel_cmp = compare(c["saved"], c["now"], c["exec_count"], c["status"])
            now = pages.mask_names(c["now"].rstrip())
            now_k = norm(clip(now))
            now_s = norm(s["now"])
            digits_only = re.sub(r"\d", "#", now_k) == re.sub(r"\d", "#", now_s)
            why = None
            if kernel_cmp != s["compare"] or not digits_only:
                why = reason_of(sources.get(c["cell"], ""), c["now"], s["now"])
                added[c["cell"]] = (kernel_cmp, why, mask_paths(clip(now), w / "run" / stem))
            cells[str(c["cell"])] = {"compare": kernel_cmp, "survey": s["compare"], "status": c["status"],
                                     "why": why}
        counts = {k: sum(1 for c in cells.values() if c["compare"] == k)
                  for k in ("same", "numbers differ", "differs", "not run before", "skipped")}
        out["notebooks"][stem] = {"notebook": rel, "seconds": res["seconds"], "code_cells": len(cells),
                                  "errors": sum(1 for c in cells.values() if c["status"] == "error"),
                                  "compare": counts, "survey_same": sum(1 for c in cells.values()
                                                                        if c["survey"] == "same"),
                                  "fed": res["fed"], "cells": cells}
        raw = txt_path.read_bytes().decode("utf-8")
        eol = "\r\n" if "\r\n" in raw else "\n"  # keep the line ends of the working tree
        text = raw.replace("\r\n", "\n")
        ends_nl = text.endswith("\n")
        lines = (text[:-1] if ends_nl else text).split("\n")
        lines = [ln for ln in lines if not ln.startswith("# kernel run")]
        kept, skip = [], False
        for ln in lines:  # drop the kernel parts of an earlier --write
            if ln.startswith("### kernel"):
                skip = True
                continue
            if skip and ln.startswith(("## cell ", "### ")):
                skip = False
            if not skip:
                kept.append(ln)
        head = (f"# kernel run {out['made']}: EXS/env (Python {kv['python']}, IPython {kv['ipython']}, ipykernel "
                f"{kv['ipykernel']}, numpy {kv['numpy']}, pandas {kv['pandas']}, matplotlib {kv['matplotlib']}) "
                f"through nbclient {kv['nbclient']}, one kernel per notebook, same copy, input and network rules; "
                f"same as saved: {counts['same']} of {len(cells)} code cells (the run above: "
                f"{out['notebooks'][stem]['survey_same']}). A cell whose kernel output differs from the run above "
                f"in more than digits, or compares differently with the saved output, has a '### kernel' part.")
        body, cur = [], None
        for ln in kept:
            m = re.match(r"## cell (\d+) ", ln)
            if m:
                if cur is not None and cur in added:
                    body += kernel_part(added[cur], body)
                cur = int(m.group(1))
            body.append(ln)
        if cur is not None and cur in added:
            body += kernel_part(added[cur], body)
        first = next(i for i, ln in enumerate(body) if not ln.startswith("# ")) if body else 0
        body = [*body[:first], head, *body[first:]]
        txt_path.write_text("\n".join(body) + ("\n" if ends_nl else ""), encoding="utf-8", newline=eol)
        print(stem, counts, "kernel parts:", len(added))
    (exs / "runs" / "notebooks" / "kernel.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n",
                                                           encoding="utf-8", newline="\n")


def kernel_part(item: tuple, body: list) -> list:
    """The lines of a '### kernel' part, after one blank line like the survey's cells."""
    kernel_cmp, why, text = item
    return [*([""] if body and body[-1] != "" else []), f"### kernel compare={kernel_cmp} why={why}", text, ""]


def mask_paths(text: str, run_folder: Path) -> str:
    """The scratch copy becomes <사본>, this environment <환경> and a user's folder <사용자 폴더>, in every spelling a
    cell prints (a path, its repr with doubled backslashes, forward slashes)."""
    for folder, mark in ((run_folder, "<사본>"), (Path(sys.prefix), "<환경>")):
        for form in {str(folder), str(folder).replace("\\", "\\\\"), folder.as_posix()}:
            text = re.sub(re.escape(form), mark, text, flags=re.IGNORECASE)
    return re.sub(r"[A-Za-z]:(\\\\|\\|/)users\1[^\\/\s'\"]+", "<사용자 폴더>", text, flags=re.IGNORECASE)


def environment() -> dict:
    import ipykernel
    import IPython
    import matplotlib
    import nbclient
    import numpy
    import pandas

    return {"python": sys.version.split()[0], "ipython": IPython.__version__, "ipykernel": ipykernel.__version__,
            "numpy": numpy.__version__, "pandas": pandas.__version__, "matplotlib": matplotlib.__version__,
            "nbclient": nbclient.__version__}


def main(argv: list) -> int:
    if argv[:1] == ["--write"] and len(argv) == 3:
        write_records(Path(argv[1]), Path(argv[2]))
        return 0
    if len(argv) < 3:
        print(__doc__)
        return 2
    ex, w, exs = Path(argv[0]), Path(argv[1]), Path(argv[2])
    only = set(argv[3:])
    inv = json.loads((exs / "inventory.json").read_text(encoding="utf-8"))
    (w / "kernel").mkdir(parents=True, exist_ok=True)
    (w / "kernel" / "env.json").write_text(json.dumps(environment()), encoding="utf-8")
    for f in inv["files"]:
        rel = f["path"]
        if not rel.endswith(".ipynb") or (only and Path(rel).stem not in only):
            continue
        if not (ex / rel).exists():
            MISSING.add(rel)
            continue
        res = run_one(ex, inv, exs, w, rel)
        (w / "kernel" / f"{Path(rel).stem}.json").write_text(json.dumps(res, ensure_ascii=False, indent=1),
                                                            encoding="utf-8")
        same = sum(1 for c in res["cells"] if compare(c["saved"], c["now"], c["exec_count"], c["status"]) == "same")
        print(Path(rel).stem, f"same {same} of {len(res['cells'])}", f"{res['seconds']} s", flush=True)
    if MISSING:
        print("not in this copy of the repository (left out):", ", ".join(sorted(MISSING)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
