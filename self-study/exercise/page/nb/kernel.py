"""The notebook pages' browser kernel: IPython inside Pyodide, run by nb/worker.js in a Web Worker.

Every output goes to the page through emit(kind, json), a function the worker puts into this namespace before it
runs this file: "result" (Out[n] of the last expression), "display" (display() and Matplotlib figures), "clear",
"error" (the traceback). Printed text reaches the page through Pyodide's stdout and stderr handlers. input() takes
the lines the reader typed for the cell and then asks on the page (ask_page(), the worker's too). The page starts a
new interpreter for every fresh state, so one process serves one notebook, as in Jupyter: In [1] first, a copy of the
data files as the working folder and ../src on sys.path (start()), as the learner's kernel had it in the exercise
repository.
"""

import base64
import builtins
import contextlib
import json
import os
import sys

os.environ["MPLBACKEND"] = "module://matplotlib_inline.backend_inline"

from IPython.core.displayhook import DisplayHook
from IPython.core.displaypub import DisplayPublisher
from IPython.core.interactiveshell import InteractiveShell
from pyodide.ffi import can_run_sync, run_sync
from traitlets.config import Config

KEEP = ("text/plain", "text/html", "image/png")


def _flush():
    for stream in (sys.stdout, sys.stderr):
        with contextlib.suppress(AttributeError, OSError, ValueError):
            stream.flush()


def _bundle(data):
    out = {}
    for key in KEEP:
        if key in data:
            value = data[key]
            if isinstance(value, bytes):
                value = base64.b64encode(value).decode("ascii")
            out[key] = value if isinstance(value, str) else str(value)
    return out


def _send(kind, payload):
    _flush()
    emit(kind, json.dumps(payload, ensure_ascii=False))  # noqa: F821 - put into the namespace by the worker


class PageDisplayHook(DisplayHook):
    """Out[n]: the value of a cell's last expression, in its rich forms."""

    def write_output_prompt(self):
        pass

    def write_format_data(self, format_dict, md_dict=None):
        _send("result", {"data": _bundle(format_dict), "count": self.prompt_count})

    def finish_displayhook(self):
        pass


class PageDisplayPublisher(DisplayPublisher):
    """display() and the figures of the inline Matplotlib backend."""

    def publish(self, data, metadata=None, source=None, *, transient=None, update=False, **kwargs):
        _send("display", {"data": _bundle(data)})

    def clear_output(self, wait=False):
        _send("clear", {"wait": wait})


class PageShell(InteractiveShell):
    def _showtraceback(self, etype, evalue, stb):
        _send("error", {"ename": getattr(etype, "__name__", str(etype)), "evalue": str(evalue),
                        "traceback": list(stb)})

    def enable_gui(self, gui=None):
        """%matplotlib inline, the first line of many notebooks, calls this; there is no window system to start."""

    def ask_exit(self):
        """exit() and quit(), which end a Jupyter kernel."""
        print("exit() and quit() do nothing here: the page has its own stop button")


config = Config()
config.HistoryManager.hist_file = ":memory:"
shell = PageShell.instance(config=config, displayhook_class=PageDisplayHook, display_pub_class=PageDisplayPublisher)
answers = []
asked = {"short": False}


def page_input(prompt=""):
    """input(): the next line the reader typed for this cell, then the reader's answer while the cell waits (in a
    browser that can hold a running cell, WebAssembly stack switching), echoed as a notebook shows it."""
    prompt = str(prompt)
    print(prompt, end="")
    if answers:
        answer = answers.pop(0)
    elif can_run_sync():
        _flush()
        answer = str(run_sync(ask_page()))  # noqa: F821 - put into the namespace by the worker
    else:
        print()
        asked["short"] = True
        raise EOFError("no input left: add a line to the input box of this cell")
    print(answer)
    return answer


builtins.input = page_input


def start(docs, src):
    """The notebook's folders: the copy's docs/ is the working folder, its src/ the last entry of sys.path."""
    os.chdir(docs)
    sys.path.append(src)


def source_of(code):
    """The cell as plain Python (magics turned into calls), to find its imports."""
    return shell.transform_cell(code)


def run(code, lines):
    """Run one cell like Jupyter does; the answers for input() are the given lines."""
    answers[:] = [str(x) for x in lines]
    asked["short"] = False
    count = shell.execution_count
    result = shell.run_cell(code, store_history=True)
    _flush()
    # Even a failed IPython cell can leave new bindings or delete old ones.
    names = None
    with contextlib.suppress(Exception):
        names = runtime_names(shell.user_ns)  # noqa: F821 - included in the kernel by build_notebooks.py
    return json.dumps({"count": count, "ok": bool(result.success), "short": asked["short"], "names": names})
