"""Draws figures/pytorch-mlp/loss-curve.svg from check/pytorch-mlp_runs.txt (standard library only).

    python check/pytorch-mlp-figures.py      change this script, never the SVG
"""
import re
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
LEFT, TOP, WIDTH, HEIGHT, HIGH = 64, 48, 500, 210, 1.0
text = (KIT / "check" / "pytorch-mlp_runs.txt").read_text(encoding="utf-8")
curve = [(int(e), float(t), float(v)) for e, t, v in re.findall(r"^(\d+) (\S+) (\S+)$", text, re.M)]
best = min(curve, key=lambda row: row[2])


def x(epoch: float) -> float:
    return round(LEFT + WIDTH * epoch / 1000, 1)


def y(loss: float) -> float:
    return round(TOP + HEIGHT * (1 - loss / HIGH), 1)


def label(px: float, py: float, words: str, colour: str = "tick,#A3B2BC", anchor: str = "middle", size: int = 12) -> str:
    return f'<text x="{px}" y="{py}" fill="var(--lf-{colour})" font-size="{size}" text-anchor="{anchor}">{words}</text>'


BLUE, AMBER = "blue,#7EBBE0", "amber,#E2AC63"
out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 320" width="640" height="320" font-family="\'IBM Plex Sans KR\',\'Apple SD Gothic Neo\',\'Noto Sans KR\',sans-serif">',
       '<rect x="1" y="1" width="638" height="318" rx="12" fill="var(--lf-bg,#111A21)" stroke="var(--lf-line,#2C3B47)"/>',
       f'<rect x="{LEFT}" y="{TOP}" width="{WIDTH}" height="{HEIGHT}" fill="var(--lf-plot,#16212A)" stroke="var(--lf-line,#2C3B47)"/>',
       f'<line x1="{x(best[0])}" y1="{TOP}" x2="{x(best[0])}" y2="{TOP + HEIGHT}" stroke="var(--lf-axis,#6B7D8A)" stroke-width="1.5" stroke-dasharray="5 4"/>']
out += [label(x(e), TOP + HEIGHT + 18, f"{e:,}") for e in (0, 200, 400, 600, 800, 1000)]
out += [label(LEFT - 8, y(v) + 4, f"{v:g}", anchor="end") for v in (0, 0.2, 0.4, 0.6, 0.8, 1)]
out += [label(LEFT, 30, "손실", "text2,#B3C0C9", "start", 13), label(LEFT + WIDTH, TOP + HEIGHT + 40, "에폭", "text2,#B3C0C9", "end", 13)]
for column, colour in ((1, BLUE), (2, AMBER)):
    places = " ".join(f"{x(row[0])},{y(row[column])}" for row in curve if row[0] < 100 or row[0] % 4 == 0)
    out.append(f'<polyline points="{places}" fill="none" stroke="var(--lf-{colour})" stroke-width="2.5"/>')
out += [f'<circle cx="{x(best[0])}" cy="{y(best[2])}" r="5" fill="var(--lf-amber-f,#E2AC63)" stroke="var(--lf-{AMBER})" stroke-width="2"/>',
        label(x(best[0]) + 10, TOP + 20, f"에폭 {best[0]}에서 가장 낮음: {best[2]:.3f}", "text,#E8EEF2", "start", 13),
        label(x(1000) + 8, y(curve[-1][2]) + 4, f"{curve[-1][2]:.3f}", AMBER, "start"), label(x(1000) + 8, y(curve[-1][1]) + 4, f"{curve[-1][1]:.3f}", BLUE, "start"),
        label(x(620), y(curve[620][2]) - 12, "검증 손실", AMBER, size=13), label(x(620), y(curve[620][1]) - 10, "학습 데이터의 손실", BLUE, size=13), "</svg>"]
(KIT / "figures" / "pytorch-mlp" / "loss-curve.svg").write_text("\n".join(out) + "\n", encoding="utf-8", newline="\n")
print("OK")
