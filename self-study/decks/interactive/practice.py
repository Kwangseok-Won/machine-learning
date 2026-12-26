"""Execution helpers loaded once in the chapter's Pyodide worker."""

import ast
import base64
import contextlib
import io
import json
import os
import sys
import tempfile
import traceback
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


def packages(raw):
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
                    required.add(PACKAGES[root])
                elif root in helpers:
                    pending.append(helpers.pop(root))
    return sorted(required)


class Output(io.StringIO):
    limit = 64000

    def write(self, text):
        if self.tell() < self.limit:
            super().write(text[: self.limit - self.tell()])
        return len(text)


def run_example(raw):
    task = json.loads(raw)
    out = Output()
    images = []
    error = ""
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
        namespace = {"__name__": "__main__", "__file__": str(path.resolve())}
        try:
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
                try:
                    exec(compile(task["code"], name, "exec"), namespace)  # noqa: S102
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
        except BaseException as exc:  # noqa: BLE001 - report even SystemExit to the UI.
            error = type(exc).__name__
            traceback.print_exc(file=out, limit=-8)
        finally:
            if "matplotlib.pyplot" in sys.modules:
                sys.modules["matplotlib.pyplot"].close("all")
            sys.path[:], sys.argv, sys.stdin = old_path, old_argv, old_stdin
            for key, module in list(sys.modules.items()):
                if str(getattr(module, "__file__", "")).startswith(folder + "/"):
                    sys.modules.pop(key, None)
    return json.dumps(
        {
            "text": out.getvalue(),
            "truncated": out.tell() >= out.limit,
            "error": error,
            "images": images,
        }
    )
