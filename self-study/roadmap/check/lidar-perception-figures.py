"""Draw figures/lidar-perception/table-objects.svg from the points of code/lidar-perception/table_objects.py (NumPy).

    python check/lidar-perception-figures.py

Both views are to scale: 1 cm is 8 units. On the left every fifth point near the robot from the side, on the right every
other point above the plane from above, one colour per cluster, with the box of its smallest and largest x and y.
"""
import contextlib
import io
import runpy
import sys
from pathlib import Path

import numpy as np

KIT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KIT))
sys.dont_write_bytecode = True
import figures  # noqa: E402

with contextlib.redirect_stdout(io.StringIO()):
    run = runpy.run_path(str(KIT / "code" / "lidar-perception" / "table_objects.py"))
near, objects, label = run["near"], run["objects"], run["label"]


def c(name: str) -> str:
    return figures.var(name)


def text(x: float, y: float, words: str, colour: str = "text2", size: int = 12, anchor: str = "middle", bold: bool = False) -> str:
    return (f'<text x="{x:g}" y="{y:g}" fill="{c(colour)}" font-size="{size}" text-anchor="{anchor}"{" font-weight=" + chr(34) + "600" + chr(34) if bold else ""}>{words}</text>')


def dots(places: list[tuple[float, float]], colour: str, size: float) -> str:
    """Many points as one path of round line ends, each place once."""
    marks = "".join(f"M{x} {y}h0" for x, y in dict.fromkeys((round(x), round(y)) for x, y in places))
    return f'<path d="{marks}" stroke="{c(colour)}" stroke-width="{size}" stroke-linecap="round" fill="none"/>'


SCALE = 800  # units per metre
W, H = 760, 420
out = [f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="12" fill="{c("bg")}" stroke="{c("line")}"/>',
       text(195, 30, "옆에서 본 점: 평면을 찾습니다", "text", 13), text(572, 30, "위에서 본 남은 점: 가까운 점끼리 묶습니다", "text", 13)]

# side view: x from 0.32 to 0.70 to the right, z up; the table is z = 0
left, ground = 40, 250
out.append(f'<rect x="{left}" y="{ground - 0.015 * SCALE:g}" width="312" height="{0.03 * SCALE:g}" fill="{c("green-f")}" fill-opacity="0.25"/>')
side = [(x, z) for x, _, z in near[::5] if 0.32 < x < 0.70 and z > -0.03]
for ink, size, wanted in (("axis", 2.4, False), ("blue-f", 3.4, True)):
    out.append(dots([(left + (x - 0.32) * SCALE, ground - z * SCALE) for x, z in side if (z > 0.015) == wanted], ink, size))
out += [text(195, 300, "초록 띠: 찾은 평면에서 1.5cm 안", "green"), text(195, 320, "이 안의 점을 탁자로 보고 지웁니다"),
        text(195, 380, "가로는 로봇에서 앞으로 32cm부터 70cm까지입니다")]

# top view: robot's x up, y to the left
cx, bottom = 572, 60 + 0.36 * SCALE
place = lambda x, y: (cx - (y - 0.01) * SCALE, bottom - (x - 0.32) * SCALE)  # noqa: E731
colours = {"red": "red", "green": "green", "blue": "blue", "yellow": "amber"}
names = {"red": "빨간 컵", "green": "초록 상자", "blue": "파란 공", "yellow": "노란 원기둥"}
for number in np.flatnonzero(np.bincount(label) >= 20):
    p = objects[label == number]
    low, high = p[:, :2].min(axis=0), p[:, :2].max(axis=0)
    name = min(run["CENTERS"], key=lambda k: np.linalg.norm((low + high) / 2 - run["CENTERS"][k]))
    ink = colours[name]
    out.append(dots([place(x, y) for x, y, _ in p[::2]], ink + "-f", 3.4))
    (x1, y1), (x2, y2) = place(high[0], high[1]), place(low[0], low[1])
    out.append(f'<rect x="{x1:.1f}" y="{y1:.1f}" width="{x2 - x1:.1f}" height="{y2 - y1:.1f}" fill="none" stroke="{c(ink)}" stroke-width="1.5"/>')
    a, b = place(*run["CENTERS"][name])
    out.append(f'<path d="M{a - 6:.1f},{b:.1f} h12 M{a:.1f},{b - 6:.1f} v12" stroke="{c("text")}" stroke-width="2" fill="none"/>')
    out.append(text(round((x1 + x2) / 2), round(y2 + 16), names[name], ink))
out += [text(572, 380, "+는 진짜 중심, 네모는 무리마다 씌운 상자입니다"), text(572, 400, "위쪽이 로봇의 앞입니다")]
svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="{figures.FONT}">\n' + "\n".join(out) + "\n</svg>\n")
target = KIT / "figures" / "lidar-perception" / "table-objects.svg"
target.write_text(svg, encoding="utf-8")
print(f"{target.name}: {len(svg)} bytes")
