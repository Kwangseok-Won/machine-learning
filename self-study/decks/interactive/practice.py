"""Execution helpers loaded once in the chapter's Pyodide worker."""

import ast
import base64
import contextlib
import importlib
import io
import json
import linecache
import os
import sys
import tempfile
import traceback
import types
import warnings
from pathlib import Path

os.environ["MPLBACKEND"] = "Agg"
PACKAGES = {
    "numpy": "numpy",
    "scipy": "scipy",
    "matplotlib": "matplotlib",
    "PIL": "pillow",
    "pandas": "pandas",
    "sklearn": "scikit-learn",
    "cv2": "opencv-python",
    "yaml": "pyyaml",
    "sqlite3": "sqlite3",
    "sympy": "sympy",
}


def imports(raw):
    """Follow imports through the chapter's own helpers before fetching wheels."""
    task = json.loads(raw)
    helpers = {Path(name).stem: text for name, text in task["files"].items()}
    required = set()
    pending = [task["code"]]
    while pending:
        try:
            tree = ast.parse(pending.pop())
        except SyntaxError:
            continue  # Report the exception with the source line when the script runs.
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                names = [alias.name for alias in node.names]
            elif isinstance(node, ast.ImportFrom) and node.module:
                names = [node.module]
            else:
                continue
            for name in names:
                root = name.split(".")[0]
                if root in PACKAGES:
                    required.add(name)
                elif root in helpers:
                    pending.append(helpers.pop(root))
    return required


def packages(raw):
    return sorted({PACKAGES[name.split(".")[0]] for name in imports(raw)})


def warm_packages(raw):
    for name in sorted(imports(raw)):
        root = name.split(".")[0]
        if root == "matplotlib":
            name = "matplotlib.pyplot"
        elif root not in {"scipy", "sklearn"}:
            name = root
        try:
            importlib.import_module(name)
        except ImportError:
            # A typo or missing optional submodule belongs to the user's traceback.
            pass


class Output(io.StringIO):
    limit = 64000

    def write(self, text):
        if self.tell() < self.limit:
            super().write(text[: self.limit - self.tell()])
        return len(text)


async def execute(code, name, namespace, display):
    """Allow await in the browser event loop and show a slide's last expression."""
    tree = ast.parse(code, name)
    if display and tree.body and isinstance(tree.body[-1], ast.Expr):
        last = tree.body[-1]
        tree.body[-1] = ast.copy_location(
            ast.Assign(
                targets=[ast.Name(id="__study_value__", ctx=ast.Store())],
                value=last.value,
            ),
            last,
        )
        ast.fix_missing_locations(tree)
    program = compile(tree, name, "exec", flags=ast.PyCF_ALLOW_TOP_LEVEL_AWAIT)
    pending = eval(program, namespace)  # noqa: S307
    if pending is not None:
        await pending
    value = namespace.get("__study_value__")
    if display and value is not None and "matplotlib." not in type(value).__module__:
        if not (
            isinstance(value, list)
            and value
            and type(value[0]).__module__.startswith("matplotlib.")
        ):
            print(repr(value))


async def run_example(raw, collect_names=None):
    task = json.loads(raw)
    linecache.clearcache()
    out = Output()
    images = []
    error = ""
    names = None
    old_path, old_argv, old_stdin = sys.path[:], sys.argv, sys.stdin
    with tempfile.TemporaryDirectory() as folder, contextlib.chdir(folder):
        name = Path(task["name"]).name
        for filename, text in task["files"].items():
            Path(filename).write_text(text, encoding="utf-8")
        path = Path(name)
        path.write_text(task["code"], encoding="utf-8")
        sys.path.insert(0, folder)
        sys.argv = [name]
        sys.stdin = io.StringIO(task["stdin"])
        previous = sys.modules["__main__"]
        module = types.ModuleType("__main__")
        module.__file__ = str(path.resolve())
        sys.modules["__main__"] = module
        try:
            with (
                contextlib.redirect_stdout(out),
                contextlib.redirect_stderr(out),
                warnings.catch_warnings(),
            ):
                warnings.filterwarnings(
                    "ignore", "FigureCanvasAgg is non-interactive.*", UserWarning
                )
                try:
                    await execute(task["code"], name, vars(module), task.get("display"))
                except SystemExit as stop:
                    if stop.code not in (None, 0):
                        raise
            for file in sorted(Path.cwd().glob("*.png")):
                if len(images) < 4 and file.stat().st_size <= 3000000:
                    images.append(base64.b64encode(file.read_bytes()).decode("ascii"))
            plt = sys.modules.get("matplotlib.pyplot")
            if plt is not None:
                for number in plt.get_fignums()[:4]:
                    if len(images) >= 4:
                        break
                    png = io.BytesIO()
                    plt.figure(number).savefig(png, format="png", dpi=100)
                    if png.tell() <= 3000000:
                        image = base64.b64encode(png.getvalue()).decode("ascii")
                        if image not in images:
                            images.append(image)
            # The script and its helper modules are discarded after this run.
            # Keep only completion labels and their kinds, never Python objects.
            if collect_names:
                with contextlib.suppress(Exception):
                    names = collect_names(vars(module))
        except BaseException as exc:  # noqa: BLE001 - report even SystemExit to the UI.
            # PEP 479 wraps a slide's intentional StopIteration at the coroutine boundary.
            if isinstance(exc, RuntimeError) and isinstance(
                exc.__cause__, StopIteration
            ):
                exc = exc.__cause__
            error = type(exc).__name__
            traceback.print_exception(exc, file=out, limit=-8)
        finally:
            if "matplotlib.pyplot" in sys.modules:
                sys.modules["matplotlib.pyplot"].close("all")
            sys.path[:], sys.argv, sys.stdin = old_path, old_argv, old_stdin
            sys.modules["__main__"] = previous
            for key, module in list(sys.modules.items()):
                if str(getattr(module, "__file__", "")).startswith(folder + os.sep):
                    sys.modules.pop(key, None)
    return json.dumps(
        {
            "text": out.getvalue(),
            "truncated": out.tell() >= out.limit,
            "error": error,
            "images": images,
            "names": names,
        }
    )
