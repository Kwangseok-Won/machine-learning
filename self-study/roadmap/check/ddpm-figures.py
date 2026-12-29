"""Draws figures/ddpm/paths-1d.svg from check/ddpm_runs.txt (standard library only).

    python check/ddpm-figures.py      change this script, never the SVG
"""
import re
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
LEFT, TOP, WIDTH, HEIGHT, HIGH, T = 60, 44, 520, 210, 3.2, 1000
text = (KIT / "check" / "ddpm_runs.txt").read_text(encoding="utf-8")
rows = [(int(t), [float(v) for v in values.split()]) for t, values in re.findall(r"^path +(\d+) (.+)$", text, re.M)]


def x(t: float) -> float:
    return round(LEFT + WIDTH * (T - t) / T, 1)


def y(value: float) -> float:
    return round(TOP + HEIGHT * (1 - (min(max(value, -HIGH), HIGH) + HIGH) / (2 * HIGH)), 1)


def label(px: float, py: float, words: str, colour: str = "tick,#A3B2BC", anchor: str = "middle", size: int = 12) -> str:
    return f'<text x="{px}" y="{py}" fill="var(--lf-{colour})" font-size="{size}" text-anchor="{anchor}">{words}</text>'


BLUE, AMBER = "blue,#7EBBE0", "amber,#E2AC63"
out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 320" width="640" height="320" font-family="\'IBM Plex Sans KR\',\'Apple SD Gothic Neo\',\'Noto Sans KR\',sans-serif">',
       '<rect x="1" y="1" width="638" height="318" rx="12" fill="var(--lf-bg,#111A21)" stroke="var(--lf-line,#2C3B47)"/>',
       f'<rect x="{LEFT}" y="{TOP}" width="{WIDTH}" height="{HEIGHT}" fill="var(--lf-plot,#16212A)" stroke="var(--lf-line,#2C3B47)"/>']
out += [f'<line x1="{LEFT}" y1="{y(v)}" x2="{LEFT + WIDTH}" y2="{y(v)}" stroke="var(--lf-line,#2C3B47)"/>' for v in (-2, 0, 2)]
for i, end in enumerate(rows[-1][1]):
    colour = BLUE if end > 0 else AMBER
    places = " ".join(f"{x(t)},{y(values[i])}" for t, values in rows)
    out.append(f'<polyline points="{places}" fill="none" stroke="var(--lf-{colour})" stroke-width="1.5" stroke-linejoin="round" opacity="0.85"/>')
out += [f'<circle cx="{x(0)}" cy="{y(v)}" r="5" fill="var(--lf-{c})"/>' for v, c in ((2, BLUE), (-2, AMBER))]
out += [label(x(t), TOP + HEIGHT + 18, f"{t:,}") for t in (1000, 750, 500, 250, 0)]
out += [label(LEFT - 8, y(v) + 4, f"{v}".replace("-", "−"), anchor="end") for v in (-2, 0, 2)]
out += [label(LEFT, 30, "만드는 중인 값", "text2,#B3C0C9", "start", 13), label(LEFT + WIDTH / 2, TOP + HEIGHT + 42, "단계 t (1,000에서 0으로 갑니다)", "text2,#B3C0C9", size=13),
        label(x(0) + 12, y(2) + 4, "+2", BLUE, "start", 13), label(x(0) + 12, y(-2) + 4, "−2", AMBER, "start", 13), "</svg>"]
(KIT / "figures" / "ddpm" / "paths-1d.svg").write_text("\n".join(out) + "\n", encoding="utf-8", newline="\n")
print("OK")
