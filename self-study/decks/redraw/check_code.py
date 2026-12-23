"""Check the code that snippets.py read from the pictures of a deck: does Python parse it, and does it print what the page
shows beside it?

    python -X utf8 check_code.py py5 py8b        (with numpy and pandas in the environment for the library decks)

A page's code runs in one namespace, in the order of the page, in an empty folder, eight seconds a page. What waits for
input, starts programs or touches the machine is not run. A difference is printed for the eye: code of another page, an
address or a time, a newer Python or library, a slide that is wrong itself, or a letter that was read wrong."""
from __future__ import annotations

import ast
import difflib
import json
import os
import re
import subprocess
import sys
import tempfile
import textwrap
import warnings
from pathlib import Path

READ = Path(__file__).resolve().parent.parent / "read"
SKIP = re.compile(r"\binput\(|\bsubprocess|\bshutil|\bsocket|\brequests|\burllib|\bsmtplib|\bos\.(?:remove|system|rmdir|unlink|chdir|kill)"
                  r"|\bexit\(|\bquit\(|sys\.exit|\btkinter|\bpygame|\bmultiprocessing|^\s*[!%]|globals\(\)|sys\.std", re.M)
RUN = r'''
import ast, contextlib, io, json, sys, warnings
warnings.filterwarnings("ignore")
cells, names, out = json.load(open(sys.argv[1], encoding="utf-8")), {"__name__": "__main__"}, []
for module, short in (("numpy", "np"), ("pandas", "pd")):
    try: names[short] = __import__(module)
    except ImportError: pass
for code in cells:
    f, error = io.StringIO(), ""
    with contextlib.redirect_stdout(f):
        try:
            tree = ast.parse(code)
            last = tree.body.pop() if tree.body and isinstance(tree.body[-1], ast.Expr) else None
            exec(compile(tree, "cell", "exec"), names)
            if last is not None:
                value = eval(compile(ast.Expression(last.value), "cell", "eval"), names)
                if value is not None: print(repr(value))
        except BaseException as e: error = type(e).__name__ + ": " + str(e)
    out.append([f.getvalue(), error])
json.dump(out, open(sys.argv[2], "w", encoding="utf-8"))
'''


def readings(text: str):
    """The block as it stands, and as a piece of a function, a class, an interactive session or a notebook."""
    flat = textwrap.dedent(text)
    yield from (text, flat, "if 1:\n" + textwrap.indent(flat, " "))
    if re.match(r"\s*(?:elif|else)\b", flat): yield "if 1:\n    pass\n" + flat
    if re.match(r"\s*(?:except|finally)\b", flat): yield "try:\n    pass\n" + flat
    if flat.rstrip().endswith(":"): yield flat.rstrip() + " pass"
    session = "\n".join(re.sub(r"^(?:>>>|\.\.\.) ?", "", v) for v in flat.split("\n") if re.match(r">>>|\.\.\.", v))
    if session: yield session
    yield "\n".join(re.sub(r"^\s*[%!].*", "pass", v) for v in flat.split("\n"))
    for head in ("def f():\n", "while 1:\n"): yield head + textwrap.indent(flat, "    ")


def fault(text: str):
    """None, or the first error of the parser."""
    first = None
    for code in readings(text):
        try:
            ast.parse(code)
            return None
        except (SyntaxError, ValueError) as e:
            first = first or e
    return first


def lines(text: str) -> list[str]:
    return [re.sub(r"\s+", " ", v).strip().replace('"', "'") for v in text.split("\n") if v.strip()]


def run(cells: list[str]):
    with tempfile.TemporaryDirectory() as folder:
        box = Path(folder)
        (box / "cells.json").write_text(json.dumps(cells), encoding="utf-8")
        (box / "run.py").write_text(RUN, encoding="utf-8")
        (box / "here").mkdir()
        try:
            subprocess.run([sys.executable, "-I", str(box / "run.py"), str(box / "cells.json"), str(box / "out.json")],
                           cwd=box / "here", timeout=8, capture_output=True, env={k: v for k, v in os.environ.items() if k in ("PATH", "SYSTEMROOT", "TEMP", "TMP")})
            return json.loads((box / "out.json").read_text(encoding="utf-8"))
        except (subprocess.TimeoutExpired, OSError) as e:
            return type(e).__name__


def main() -> None:
    warnings.filterwarnings("ignore")
    for deck in sys.argv[1:]:
        good = bad = cells_out = same = 0
        for page in json.loads((READ / f"{deck}.snips.json").read_text(encoding="utf-8"))["pages"]:
            blocks = [(k, b["kind"], "\n".join(v[3] for v in b["lines"])) for k, q in enumerate(page["pictures"]) if q["kind"] == "code"
                      for b in q["blocks"] if b["kind"] in ("code", "out")]
            codes, want = [], {}
            for k, kind, text in blocks:
                if kind == "code":
                    e = fault(text)
                    good, bad = good + (e is None), bad + (e is not None)
                    if e is not None: print(f"{deck} {page['n']}.{k} does not parse: {getattr(e, 'msg', e)}: {(getattr(e, 'text', '') or '').strip()[:90]}")
                    codes.append("" if SKIP.search(text) else textwrap.dedent(text))
                elif codes:
                    want.setdefault(len(codes) - 1, (k, text))
            if not want:
                continue
            got = run(codes)
            if isinstance(got, str):
                print(f"{deck} {page['n']} did not end: {got}")
                continue
            for i, (k, text) in want.items():
                if not codes[i]: continue
                cells_out += 1
                said, error = got[i]
                if lines(said) == lines(text) or error and error.split(":")[0] in text:
                    same += 1
                    continue
                other = [v[:100] for v in difflib.unified_diff(lines(text), lines(said), lineterm="", n=0) if v[:3] not in ("---", "+++") and v[:2] != "@@"]
                print(f"{deck} {page['n']}.{k} {'stops, ' + error[:80] if error else 'prints otherwise'}: {' | '.join(other[:4])}")
        print(f"{deck}: {good} blocks parse, {bad} do not; {same} of {cells_out} outputs are what a run prints")


if __name__ == "__main__":
    main()
