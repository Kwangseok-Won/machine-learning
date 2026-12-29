"""Draws the two figures of the lesson lidar-slam that show what its programs compute (needs NumPy).

    python check/lidar-slam-figures.py          writes figures/lidar-slam/csm-scores.svg and branch-bound.svg

csm-scores: the 14,196 scores of code/lidar-slam/match_all.py. branch-bound: the bounds of code/lidar-slam/skip_groups.py.
"""
import runpy
import sys
from pathlib import Path

import numpy as np

KIT = Path(__file__).resolve().parent.parent
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else KIT / "figures" / "lidar-slam"
FONT = "font-family=\"'IBM Plex Sans KR','Apple SD Gothic Neo','Noto Sans KR',sans-serif\""
INK, DIM, LINE = "var(--lf-text,#E8EEF2)", "var(--lf-text2,#B3C0C9)", "var(--lf-line,#2C3B47)"
BLUE, GREEN, AMBER = (f"var(--lf-{n},{c})" for n, c in (("blue", "#7EBBE0"), ("green", "#80CDA7"), ("amber", "#E2AC63")))
BLUE_F, GREEN_F = "var(--lf-blue-f,#7EBBE0)", "var(--lf-green-f,#80CDA7)"


def text(x, y, words, colour=DIM, size=12, anchor="middle", bold=False):
    weight = ' font-weight="600"' if bold else ""
    return f'<text x="{x:g}" y="{y:g}" fill="{colour}" font-size="{size}" text-anchor="{anchor}"{weight}>{words}</text>'


def svg(name, w, h, body):
    head = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" {FONT}>'
    card = f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="12" fill="var(--lf-bg,#111A21)" stroke="{LINE}"/>'
    (OUT / f"{name}.svg").write_text("\n".join([head, card, *body, "</svg>"]) + "\n", encoding="utf-8")


# ---- the scores of match_all.py: the best heading's 26 x 26 places, and the best place of every heading
m = runpy.run_path(str(KIT / "code/lidar-slam/match_all.py"))
m["scan"].__globals__["TRUE"] = true = (2.413, 2.092, np.radians(21.3))
guess = (2.55, 1.95, np.radians(33))
table = m["score_table"](m["place"](m["scan"]((2.0, 2.0, 0.0)), (2.0, 2.0, 0.0)))
points = m["scan"](true)
shift = np.linspace(-0.25, 0.25, 26)
turns = np.linspace(-20, 20, 21)
scores = np.array([[[m["look_up"](table, points, (guess[0] + x, guess[1] + y, guess[2] + np.radians(a))) for a in turns] for y in shift] for x in shift])
u, v, k = np.unravel_index(scores.argmax(), scores.shape)
plane = scores[:, :, k]
body = [text(150, 32, f"방향 {round(33 + turns[k])}도에서 26 × 26자리의 점수", INK, 13, bold=True)]
side, x0, y0 = 9, 33, 48
low = plane.min()
for i in range(26):
    for j in range(26):
        strength = (plane[i, j] - low) / (plane.max() - low)
        body.append(f'<rect x="{x0 + i * side}" y="{y0 + (25 - j) * side}" width="{side - 1}" height="{side - 1}" fill="{BLUE_F}" fill-opacity="{0.06 + 0.94 * strength**2:.2f}"/>')
cx, cy = x0 + 13 * side - 0.5, y0 + 13 * side - 0.5
body += [f'<path d="M{cx - 7},{cy} h14 M{cx},{cy - 7} v14" stroke="{AMBER}" stroke-width="2.5" fill="none"/>',
         f'<rect x="{x0 + u * side - 3}" y="{y0 + (25 - v) * side - 3}" width="{side + 5}" height="{side + 5}" rx="3" fill="none" stroke="{GREEN}" stroke-width="2.5"/>',
         text(150, y0 + 26 * side + 18, "가로와 세로 모두 ±25cm를 2cm 간격으로"),
         f'<path d="M40,{y0 + 26 * side + 35} h12 M46,{y0 + 26 * side + 29} v12" stroke="{AMBER}" stroke-width="2.5" fill="none"/>',
         text(58, y0 + 26 * side + 39, "바퀴의 추측", AMBER, anchor="start"),
         f'<rect x="160" y="{y0 + 26 * side + 29}" width="12" height="12" rx="3" fill="none" stroke="{GREEN}" stroke-width="2.5"/>',
         text(180, y0 + 26 * side + 39, f"가장 높은 자리 {scores.max():.2f}", GREEN, anchor="start"),
         f'<line x1="320" y1="40" x2="320" y2="310" stroke="{LINE}" stroke-width="1.5"/>',
         text(515, 32, "방향마다 가장 높은 점수", INK, 13, bold=True)]
best = scores.max(axis=(0, 1))
bx, base, tall = 362, 282, 220
for t in (0, 0.5, 1):
    y = base - t * tall
    body += [f'<line x1="{bx - 4}" y1="{y:g}" x2="{bx + 21 * 15}" y2="{y:g}" stroke="{LINE}"/>', text(bx - 9, y + 4, f"{t:g}", anchor="end")]
for i, s in enumerate(best):
    colour = GREEN_F if i == k else BLUE_F
    body.append(f'<rect x="{bx + i * 15 + 2}" y="{base - s * tall:.1f}" width="11" height="{s * tall:.1f}" fill="{colour}"/>')
for i in (0, 5, 10, 15, 20):
    body.append(text(bx + i * 15 + 7.5, base + 17, f"{round(33 + turns[i])}도"))
body.append(text(515, base + 37, "바퀴의 추측 33도 둘레로 ±20도를 2도 간격으로"))
svg("csm-scores", 700, 336, body)

# ---- the bounds of skip_groups.py without stray points
s = runpy.run_path(str(KIT / "code/lidar-slam/skip_groups.py"))
cell = np.floor((s["scan"] + 8) / 0.05).astype(int)
bound = s["score"]
HALF = 64
body = [text(150, 32, "32 × 32씩 묶은 16묶음의 상한", INK, 13, bold=True)]
starts = range(-HALF, HALF, 32)
first = {(i, j): bound(cell, i, j, 5) for i in starts for j in starts}
win = max(first, key=first.get)


def tile(x, y, w, value, won, size=12):
    fill = GREEN_F if won else BLUE_F
    edge = GREEN if won else LINE
    return [f'<rect x="{x:g}" y="{y:g}" width="{w - 3}" height="{w - 3}" rx="4" fill="{fill}" fill-opacity="{0.25 if won else 0.12}" stroke="{edge}" stroke-width="{2 if won else 1}"/>',
            text(x + (w - 3) / 2, y + w / 2 + 3, f"{value:.2f}", GREEN if won else DIM, size, bold=won)]


for (i, j), value in first.items():
    body += tile(30 + (i + HALF) / 32 * 60, 50 + (3 - (j + HALF) / 32) * 60, 60, value, (i, j) == win)
body.append(text(150, 312, "한 칸이 옮길 자리 1024개"))
body.append(f'<line x1="300" y1="40" x2="300" y2="310" stroke="{LINE}" stroke-width="1.5"/>')
body.append(text(500, 32, "이긴 묶음만 넷으로 쪼갭니다", INK, 13, bold=True))
i, j = win
for step, h in enumerate((4, 3, 2, 1, 0)):
    w = 2**h
    parts = {(a, b): bound(cell, a, b, h) for a in (i, i + w) for b in (j, j + w)}
    win = max(parts, key=parts.get)
    x, y = 322 + (step % 3) * 125, 52 + (step // 3) * 130
    for (a, b), value in parts.items():
        body += tile(x + (a - i) / w * 46, y + (1 - (b - j) / w) * 46, 46, value, (a, b) == win)
    body.append(text(x + 45, y + 110, f"{w} × {w}" if w > 1 else "한 자리씩", GREEN if h == 0 else DIM))
    i, j = win
body += [text(640, 230, "점수 매긴 것", INK), text(640, 250, f"16 + 4 × 5 = {16 + 20}개", GREEN, bold=True)]
svg("branch-bound", 720, 336, body)
print("shift", win, "heading", round(33 + turns[k]), "best", round(scores.max(), 3))
