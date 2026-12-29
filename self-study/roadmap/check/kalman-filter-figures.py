"""Draw the two figures of the lesson kalman-filter (faults.svg needs NumPy: it runs code/kalman-filter/sensor_faults.py).

    python check/kalman-filter-figures.py [<folder>]     writes figures/kalman-filter/, or into another folder for a look
"""
import runpy
import sys
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KIT))
sys.dont_write_bytecode = True
import figures  # noqa: E402

OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else KIT / "figures" / "kalman-filter"


def c(name: str) -> str:
    return figures.var(name)


def text(px: float, py: float, words: str, colour: str = "text2", anchor: str = "start", size: int = 12, bold: bool = False) -> str:
    weight = ' font-weight="600"' if bold else ""
    return f'<text x="{px:.1f}" y="{py:.1f}" fill="{c(colour)}" font-size="{size}" text-anchor="{anchor}"{weight}>{words}</text>'


def line(x1: float, y1: float, x2: float, y2: float, colour: str, width: float = 1, extra: str = "") -> str:
    return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{c(colour)}" stroke-width="{width}"{extra}/>'


def save(name: str, width: int, height: int, items: list[str]) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    frame = f'<rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="12" fill="{c("bg")}" stroke="{c("line")}"/>'
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" font-family="{figures.FONT}">'
           + "\n" + "\n".join([frame, *items]) + "\n</svg>\n")
    (OUT / name).write_text(svg, encoding="utf-8", newline="\n")


def panel(run, left: float, top: float, title: str, fault: str, low: float, high: float, step: float) -> list[str]:
    """The error of one run (seed 0) and the band of two sigmas around it, from 15 s to 40 s."""
    width, height = 258, 118
    errors, sigmas, _ = run(fault, float("inf"), 0)

    def x(t: float) -> float:
        return left + width * (t - 15) / 25

    def y(value: float) -> float:
        return top + height * (high - min(max(value, low), high)) / (high - low)

    times = [k / 10 for k in range(150, 400)]
    ticks, value = [], low
    while value <= high + 1e-9:
        ticks += [line(left, y(value), left + width, y(value), "axis" if abs(value) < 1e-9 else "line"),
                  text(left - 7, y(value) + 4, f"{value:g}" if abs(value) > 1e-9 else "0", "tick", "end")]
        value += step
    band = [f"{x(t):.1f},{y(2 * sigmas[round(t * 10)]):.1f}" for t in times]
    band += [f"{x(t):.1f},{y(-2 * sigmas[round(t * 10)]):.1f}" for t in reversed(times)]
    curve = " ".join(f"{x(t):.1f},{y(errors[round(t * 10)]):.1f}" for t in times)
    out = [f'<rect x="{left}" y="{top}" width="{width}" height="{height}" fill="{c("plot")}"/>', *ticks, text(left, top - 10, title, "text", bold=True, size=13),
           f'<polygon points="{" ".join(band)}" fill="{c("blue-soft")}" stroke="{c("blue")}" stroke-width="0.8"/>',
           line(x(20), top, x(20), top + height, "amber", 1.6, ' stroke-dasharray="5 4"'),
           f'<polyline points="{curve}" fill="none" stroke="{c("red")}" stroke-width="2" stroke-linejoin="round"/>']
    for t in (15, 20, 25, 30, 35, 40):
        out += [text(x(t), top + height + 17, str(t), "tick", "middle")]
    return out


def box(left: float, top: float, width: float, height: float, colour: str, title: str, *rows: str) -> list[str]:
    out = [f'<rect x="{left}" y="{top}" width="{width}" height="{height}" rx="8" fill="{c("box")}" stroke="{c(colour)}" stroke-width="1.5"/>',
           text(left + width / 2, top + 22, title, colour, "middle", 13, True)]
    return out + [text(left + width / 2, top + 41 + 18 * k, row, "text2", "middle") for k, row in enumerate(rows)]


run = runpy.run_path(str(KIT / "code" / "kalman-filter" / "sensor_faults.py"))["run"]
items = [text(16, 26, "오차 (m)"), line(400, 22, 424, 22, "red", 2), text(430, 26, "실제 오차", "red"),
         f'<rect x="506" y="15" width="24" height="13" fill="{c("blue-soft")}" stroke="{c("blue")}" stroke-width="0.8"/>', text(536, 26, "필터가 말하는 ±2σ", "blue")]
items += panel(run, 58, 66, "표지가 안 옴", "landmark silent", -.6, .6, .3)
items += panel(run, 382, 66, "표지가 0.5m 옮겨짐", "landmark moved", -.6, .6, .3)
items += panel(run, 58, 242, "표지도 바퀴도 안 옴", "both silent", -4, 8, 4)
items += panel(run, 382, 242, "바퀴 값이 멈춤", "wheels frozen", -1, 3, 1)
items += [text(640, 398, "시각 (초). 점선에서 고장이 납니다. 로봇은 25초에 섭니다", "text2", "end")]
save("faults.svg", 660, 412, items)

arrow = ' marker-end="url(#kalman-filter-fusion-node-a)"'
items = [f'<defs><marker id="kalman-filter-fusion-node-a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="{c("text2")}"/></marker></defs>']
items += box(18, 22, 180, 76, "amber", "바퀴 오도메트리", "앞 속도, 옆 속도 0", "회전 속도")
items += box(18, 116, 180, 58, "violet", "IMU", "회전 속도")
items += box(256, 52, 160, 94, "green", "ekf_node", "예측: 속도를 유지", "갱신: 측정이 올 때", "상태 15개")
items += box(474, 22, 170, 58, "text", "odometry/filtered", "포즈, 속도, 공분산")
items += box(474, 116, 170, 58, "text", "TF", "odom에서 본 base_link")
items += box(18, 204, 180, 58, "blue", "AMCL (라이다와 지도)", "지도 위의 위치")
items += box(474, 204, 170, 58, "text", "TF", "map에서 본 odom")
items += [line(200, 60, 252, 86, "text2", 1.8, arrow), line(200, 145, 252, 112, "text2", 1.8, arrow), line(418, 86, 470, 54, "text2", 1.8, arrow),
          line(418, 112, 470, 142, "text2", 1.8, arrow), line(200, 233, 470, 233, "text2", 1.8, arrow), text(335, 224, "ekf_node를 거치지 않음", "text2", "middle")]
save("fusion-node.svg", 662, 280, items)
print("OK: faults.svg, fusion-node.svg")
