"""Serve this folder on this computer only, so kinematics.html can run its Python examples.

Opening kinematics.html by double-click (file://) cannot run Python: the browser will not let the page
read the pyodide/ files from disk. Serving the folder over http fixes that. This server also labels the
page as UTF-8; without that label (plain `python -m http.server`) the browser may garble the Korean text.

Usage: python serve.py [--port 8000] [--no-browser]
Needs only Python's standard library. Copy it together with kinematics.html and the pyodide/ folder.
"""

import argparse
import functools
import http.server
import webbrowser
from pathlib import Path

HERE = Path(__file__).resolve().parent
PAGE = "kinematics.html"


class Handler(http.server.SimpleHTTPRequestHandler):
    def translate_path(self, path):
        local = super().translate_path(path)
        if Path(local) == HERE / "editor.js" and not Path(local).exists():
            return str(HERE.parents[2] / "site" / "out" / "editor.js")
        return local

    extensions_map = {
        **http.server.SimpleHTTPRequestHandler.extensions_map,
        ".html": "text/html; charset=utf-8",
        ".js": "text/javascript; charset=utf-8",
        ".json": "application/json",
        ".wasm": "application/wasm",
        ".whl": "application/zip",
        ".zip": "application/zip",
    }

    def log_message(self, *args) -> None:
        """Keep the terminal quiet; the page reports its own progress."""


class LocalServer(http.server.ThreadingHTTPServer):
    allow_reuse_address = False  # on Windows, address reuse would let two servers share one port
    daemon_threads = True


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--no-browser", action="store_true", help="do not open the page in the browser")
    args = parser.parse_args()
    if not (HERE / PAGE).exists() or not (HERE / "pyodide").is_dir():
        raise SystemExit(f"{PAGE} and the pyodide/ folder must sit next to serve.py in {HERE}")
    handler = functools.partial(Handler, directory=str(HERE))
    try:
        server = LocalServer(("127.0.0.1", args.port), handler)
    except OSError:  # port taken: let the system pick a free one
        server = LocalServer(("127.0.0.1", 0), handler)
    url = f"http://127.0.0.1:{server.server_address[1]}/{PAGE}"
    print(f"Serving {HERE}\nOpen {url}  (Ctrl+C to stop)", flush=True)
    if not args.no_browser:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
