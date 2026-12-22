"""The notebook pages' browser kernel: IPython inside Pyodide, run by nb/worker.js in a Web Worker.

Every output goes to the page through emit(kind, json), a function the worker puts into this namespace before it
runs this file: "result" (Out[n] of the last expression), "display" (display() and Matplotlib figures), "clear",
"error" (the traceback). Printed text reaches the page through Pyodide's stdout and stderr handlers. input() is
answered from the lines the reader typed for the cell. A notebook starts in a fresh state (start()): an empty
namespace, In [1] next, its own copy of the data files as the working folder, ../src on sys.path, as the learner's
kernel had it in the exercise repository.
"""

import base64
import builtins
import json
import os
import sys

os.environ["MPLBACKEND"] = "module://matplotlib_inline.backend_inline"

from IPython.core.displayhook import DisplayHook  # noqa: E402
from IPython.core.displaypub import DisplayPublisher  # noqa: E402
from IPython.core.interactiveshell import InteractiveShell  # noqa: E402
from traitlets.config import Config  # noqa: E402

KEEP = ("text/plain", "text/html", "image/png")


def _flush():
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.flush()
        except (AttributeError, OSError, ValueError):
            pass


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


config = Config()
config.HistoryManager.hist_file = ":memory:"
shell = PageShell.instance(config=config, displayhook_class=PageDisplayHook, display_pub_class=PageDisplayPublisher)
answers = []
folders = []


def page_input(prompt=""):
    """input() answered from the lines the reader typed for this cell, echoed as a notebook shows it."""
    prompt = str(prompt)
    print(prompt, end="")
    if not answers:
        print()
        raise EOFError("no input left: add a line to the input box of this cell")
    answer = answers.pop(0)
    print(answer)
    return answer


builtins.input = page_input


def start(docs, src):
    """A fresh state for one notebook: an empty namespace, In [1] next, the copy's docs/ as the working folder."""
    shell.reset(new_session=True)
    shell.execution_count = 1
    for folder in folders:  # the modules of an earlier copy (src/account.py and the like)
        for name, module in list(sys.modules.items()):
            if str(getattr(module, "__file__", "") or "").startswith(folder):
                del sys.modules[name]
        if folder in sys.path:
            sys.path.remove(folder)
    folders[:] = [src, docs]
    plt = sys.modules.get("matplotlib.pyplot")
    if plt is not None:
        plt.close("all")
    os.chdir(docs)
    sys.path.append(src)
    return shell.execution_count


def source_of(code):
    """The cell as plain Python (magics turned into calls), to find its imports."""
    return shell.transform_cell(code)


def run(code, lines):
    """Run one cell like Jupyter does; the answers for input() are the given lines."""
    answers[:] = [str(x) for x in lines]
    count = shell.execution_count
    result = shell.run_cell(code, store_history=True)
    _flush()
    return json.dumps({"count": count, "ok": bool(result.success), "left": len(answers)})
