"""Render preview.html with headless Edge and save one screenshot per tab, width and scroll offset.

usage: python look.py [tab ...] [--y 0,1500] [--height 1600] [--dark]
tabs:  today start ladder drills method robot map   (default: all seven)
output: edge-look/<tab>_<desktop|phone>[_dark]_y<Y>.png   (the folder is git-ignored)

Run build.py first. The desktop shot is a 1280px layout and the phone shot a true 400px layout.
Headless Edge on Windows does not lay a window out narrower than about 500px, so a plain
--window-size=400 screenshot shows a 500px layout cut off on the right. The page is therefore
loaded in an iframe of the wanted width, and the grey band on the right of the phone shot is not part of the page.
--y scrolls inside that iframe, so a long tab can be captured in several pieces.
"""
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).parent
OUT = HERE / "edge-look"
TABS = ["today", "start", "ladder", "drills", "method", "robot", "map"]
EDGE = os.environ.get("BROWSER_EXE", "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe")


def edge_path():
    if os.path.isfile(EDGE):
        return EDGE
    found = shutil.which("msedge")
    if not found:
        sys.exit("look.py: Microsoft Edge not found")
    return found


def shoot(url, size, png):
    if png.exists():
        png.unlink()
    subprocess.run(
        [edge_path(), "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run",
         "--allow-file-access-from-files", f"--user-data-dir={OUT / 'profile'}", f"--window-size={size}",
         "--virtual-time-budget=8000", f"--screenshot={png}", url],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=120, check=False)
    for _ in range(40):  # the file can appear a moment after the process returns
        if png.exists() and png.stat().st_size > 0:
            return True
        time.sleep(0.25)
    return False


def main():
    args = sys.argv[1:]
    dark = "--dark" in args
    height, ys, tabs = 1600, [0], []
    i = 0
    while i < len(args):
        a = args[i]
        if a == "--y":
            ys = [int(v) for v in args[i + 1].split(",")]
            i += 1
        elif a == "--height":
            height = int(args[i + 1])
            i += 1
        elif a != "--dark":
            if a not in TABS:
                sys.exit(f"look.py: unknown tab {a}; choose from {' '.join(TABS)}")
            tabs.append(a)
        i += 1
    tabs = tabs or TABS

    src = (HERE / "preview.html").read_text(encoding="utf-8")
    if src.count("<body>") != 1:
        sys.exit("look.py: preview.html has no single <body> tag; run build.py")
    OUT.mkdir(exist_ok=True)
    theme = "document.documentElement.setAttribute('data-theme','dark');" if dark else ""
    suffix = "_dark" if dark else ""
    for tab in tabs:
        for y in ys:
            inject = (f"<script>try{{localStorage.setItem('honja.tab','{tab}')}}catch(e){{}}{theme}"
                      f"addEventListener('load',function(){{setTimeout(function(){{scrollTo(0,{y})}},50)}})</script>")
            page = OUT / f"_page_{tab}_{y}.html"
            page.write_text(src.replace("<body>", "<body>" + inject, 1), encoding="utf-8")
            # Both widths go through an iframe: a scrolled top-level page comes out blank in a headless screenshot.
            for kind, width, window in (("desktop", 1280, 1280), ("phone", 400, 560)):
                wrap = OUT / f"_wrap_{tab}_{y}_{kind}.html"
                wrap.write_text(
                    "<!doctype html><html><head><meta charset=utf8><style>html,body{margin:0;background:#888}"
                    f"iframe{{display:block;width:{width}px;height:{height}px;border:0;background:#fff}}</style></head>"
                    f'<body><iframe src="{page.name}"></iframe></body></html>', encoding="utf-8")
                png = OUT / f"{tab}_{kind}{suffix}_y{y}.png"
                ok = shoot(wrap.resolve().as_uri(), f"{window},{height}", png)
                print(("wrote " if ok else "FAILED ") + str(png))
                wrap.unlink()
            page.unlink()


if __name__ == "__main__":
    main()
