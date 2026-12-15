"""Execute the code cells of one notebook in order, in this process.

Usage: python nb_exec.py <notebook.ipynb> <inputs.txt or -> <out.json>
Run with cwd = the folder that holds the notebook copy. Network is disabled.
Each cell's stdout/stderr and the repr of a trailing expression are captured.
"""
import ast
import builtins
import contextlib
import io
import json
import socket
import sys
import time
import traceback
from pathlib import Path

nb_path, inputs_path, out_path = sys.argv[1], sys.argv[2], sys.argv[3]


def _blocked(*args, **kwargs):
    raise OSError("network disabled in this run")


socket.socket.connect = _blocked
socket.create_connection = _blocked
socket.getaddrinfo = _blocked

queues = {}
if inputs_path != "-":
    for raw in Path(inputs_path).read_text(encoding="utf-8").splitlines():
        if not raw.strip() or raw.startswith("#"):
            continue
        key, _, ans = raw.partition("	") if "	" in raw else ("", "", raw)
        queues.setdefault(key, []).append(ans)
fed = []


def fake_input(prompt=""):
    print(prompt, end="")
    key = next((k for k in queues if k and k in str(prompt)), "")
    q = queues.get(key, [])
    if not q:
        raise EOFError("no more sample input")
    a = q.pop(0)
    fed.append([str(prompt), a])
    print(a)
    return a


builtins.input = fake_input


def display(*objs, **kwargs):
    for o in objs:
        print(repr(o))


ns = {"__name__": "__main__", "display": display}
sys.path.insert(0, str(Path.cwd()))
sys.path.append(str(Path.cwd().parent / "src"))  # the course notebooks import modules of src/

try:
    import matplotlib

    matplotlib.use("Agg")
except Exception:
    pass

nb = json.loads(Path(nb_path).read_text(encoding="utf-8"))
results = []
for idx, cell in enumerate(nb["cells"]):
    if cell["cell_type"] != "code":
        continue
    src = "".join(cell["source"])
    # strip IPython magics and shell lines; record them
    kept, magics = [], []
    for line in src.splitlines():
        s = line.lstrip()
        if s.startswith(("%", "!")):
            magics.append(s)
            kept.append(line[: len(line) - len(s)] + "pass")
        else:
            kept.append(line)
    code = "\n".join(kept)
    saved = []
    for o in cell.get("outputs", []):
        t = o.get("output_type")
        if t == "stream":
            saved.append("".join(o.get("text", "")))
        elif t in ("execute_result", "display_data"):
            data = o.get("data", {})
            if "text/plain" in data:
                saved.append("".join(data["text/plain"]) + "\n")
        elif t == "error":
            saved.append(f"[error] {o.get('ename')}: {o.get('evalue')}\n")
    buf = io.StringIO()
    status = "ok"
    if "urlopen(" in code or "requests.get(" in code:
        results.append({"cell": idx, "exec_count": cell.get("execution_count"), "status": "skipped",
                        "error": "uses the network", "magics": magics, "seconds": 0,
                        "saved": "".join(saved), "now": ""})
        continue
    err = None
    t0 = time.time()
    with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
        try:
            tree = ast.parse(code)
            last = None
            if tree.body and isinstance(tree.body[-1], ast.Expr):
                last = ast.Expression(tree.body.pop().value)
            exec(compile(tree, f"<cell {idx}>", "exec"), ns)
            if last is not None:
                val = eval(compile(last, f"<cell {idx}>", "eval"), ns)
                if val is not None:
                    print(repr(val))
        except SystemExit as e:
            status = "error"
            err = f"SystemExit: {e}"
        except BaseException as e:  # noqa: BLE001
            status = "error"
            err = f"{type(e).__name__}: {e}"
            tb = traceback.format_exc().splitlines()
            print("[traceback tail] " + " / ".join(tb[-3:]))
    results.append(
        {
            "cell": idx,
            "exec_count": cell.get("execution_count"),
            "status": status,
            "error": err,
            "magics": magics,
            "seconds": round(time.time() - t0, 3),
            "saved": "".join(saved),
            "now": buf.getvalue(),
        }
    )

Path(out_path).write_text(
    json.dumps({"notebook": nb_path, "inputs_fed": fed, "cells": results}, ensure_ascii=False, indent=1),
    encoding="utf-8",
)
