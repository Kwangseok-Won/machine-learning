"""Draw the figure window.svg of the lesson derivatives (standard library only). The lesson's own figures have none on this.

    python check/derivatives-figures.py [<folder>]     writes figures/derivatives/window.svg, or into another folder for a look

The curves are computed from the data's noise and speed; the points are what code/derivatives/difference_window.txt measured.
"""
import math
import re
import sys
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KIT))
sys.dont_write_bytecode = True
import figures  # noqa: E402

OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else KIT / "figures" / "derivatives"
RUN = (KIT / "code" / "derivatives" / "difference_window.txt").read_text(encoding="utf-8")
WIDTH, HEIGHT = 680, 372
LEFT, RIGHT, TOP, BOTTOM = 70, 650, 46, 300
MOST_S, MOST_V = 5.2, 0.4
SCORED = [k / 10 for k in range(50, 250)]


def position(t: float) -> float:
    return .5 * t - .6 * math.cos(.5 * t) + .6


def noise(width: float) -> float:
    return math.sqrt(2) * .1 / width


def lag(width: float) -> float:
    return math.sqrt(sum(((position(t) - position(t - width)) / width - .5 - .3 * math.sin(.5 * t)) ** 2 for t in SCORED) / len(SCORED))


def total(width: float) -> float:
    return math.hypot(noise(width), lag(width))


def x(width: float) -> float:
    return LEFT + (RIGHT - LEFT) * width / MOST_S


def y(speed: float) -> float:
    return BOTTOM - (BOTTOM - TOP) * speed / MOST_V


def c(name: str) -> str:
    return figures.var(name)


def text(px: float, py: float, words: str, colour: str = "text2", anchor: str = "start") -> str:
    return f'<text x="{px:.1f}" y="{py:.1f}" fill="{c(colour)}" font-size="12" text-anchor="{anchor}">{words}</text>'


def line(x1: float, y1: float, x2: float, y2: float, colour: str, width: float = 1, dash: str = "") -> str:
    extra = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{c(colour)}" stroke-width="{width}"{extra}/>'


def curve(of, colour: str, width: float, dash: str = "") -> str:
    widths = [k / 50 for k in range(5, 251) if of(k / 50) <= MOST_V]
    extra = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<polyline points="{" ".join(f"{x(w):.1f},{y(of(w)):.1f}" for w in widths)}" fill="none" stroke="{c(colour)}" stroke-width="{width}"{extra} stroke-linejoin="round"/>'


measured = {float(w): float(v) for w, v in re.findall(r"^\s+([\d.]+) s\s+\|[^|]+\|[^|]+\|\s+([\d.]+)", RUN, re.MULTILINE)}
kalman = float(re.search(r"Kalman filter, past only: ([\d.]+)", RUN)[1])
items = [f'<rect x="1" y="1" width="{WIDTH - 2}" height="{HEIGHT - 2}" rx="12" fill="{c("bg")}" stroke="{c("line")}"/>',
         f'<rect x="{LEFT}" y="{TOP}" width="{RIGHT - LEFT}" height="{BOTTOM - TOP}" fill="{c("plot")}"/>']
for k in range(5):
    items += [line(LEFT, y(k / 10), RIGHT, y(k / 10), "line"), text(LEFT - 8, y(k / 10) + 4, f"{k / 10:.1f}", "tick", "end")]
for k in range(6):
    items += [line(x(k), BOTTOM, x(k), BOTTOM + 5, "axis"), text(x(k), BOTTOM + 20, str(k), "tick", "middle")]
items += [text(LEFT, 30, "속도의 RMS 오차 (m/s)"), text(RIGHT, BOTTOM + 38, "빼는 두 측정의 간격 (초)", anchor="end"),
          curve(noise, "amber", 2, "6 4"), curve(lag, "green", 2, "2 4"), curve(total, "blue", 2.6), line(LEFT, y(kalman), RIGHT, y(kalman), "violet", 2, "10 4")]
items += [f'<circle cx="{x(w):.1f}" cy="{y(v):.1f}" r="4.5" fill="{c("blue")}"/>' for w, v in measured.items() if v <= MOST_V]
items += [text(x(4.98), y(noise(4.98)) - 8, "잡음의 몫", "amber", "end"), text(x(3.5), y(lag(3.5)) + 18, "늦음의 몫", "green"),
          text(x(1.02), y(.285), "두 몫을 합친 오차 (점: 데이터에서 잰 값)", "blue"), text(RIGHT - 6, y(kalman) - 7, f"칼만 필터 {kalman:.3f}", "violet", "end")]
OUT.mkdir(parents=True, exist_ok=True)
svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {HEIGHT}" width="{WIDTH}" height="{HEIGHT}" font-family="{figures.FONT}">' + "\n" + "\n".join(items) + "\n</svg>\n"
(OUT / "window.svg").write_text(svg, encoding="utf-8", newline="\n")
print("OK: window.svg", {w: round(total(w), 3) for w in measured})
