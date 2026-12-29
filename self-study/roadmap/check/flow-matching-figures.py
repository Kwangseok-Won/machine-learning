"""Draws figures/flow-matching/spacing.svg: the same Euler method with two ways of placing four steps (standard library only).

    python check/flow-matching-figures.py      change this script, never the SVG
"""
import math
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
LEFTS, TOP, WIDTH, HEIGHT, HIGH = (54, 406), 56, 280, 200, 2.6
STARTS = (1.4, 0.7, 0.35, 0.1, -0.1, -0.35, -0.7, -1.4)
BLUE, AMBER, PINK = "blue,#7EBBE0", "amber,#E2AC63", "pink,#DDA7C8"


def share_of_data(t: int) -> float:
    """The time tau at which flow matching has the mix that step t of the linear schedule has."""
    bar = math.prod(1 - (1e-4 + (0.02 - 1e-4) * i / 999) for i in range(t))
    return math.sqrt(bar) / (math.sqrt(bar) + math.sqrt(1 - bar))


def walk(x: float, times: list[float]) -> list[float]:
    places = [x]
    for a, b in zip(times, times[1:]):
        x += (b - a) * (2 * math.tanh(2 * a * x / (1 - a) ** 2) - x) / (1 - a)
        places.append(x)
    return places


def y(value: float) -> float:
    return round(TOP + HEIGHT * (1 - (value + HIGH) / (2 * HIGH)), 1)


def label(px: float, py: float, words: str, colour: str = "tick,#A3B2BC", anchor: str = "middle", size: int = 12) -> str:
    return f'<text x="{px}" y="{py}" fill="var(--lf-{colour})" font-size="{size}" text-anchor="{anchor}">{words}</text>'


def main() -> None:
    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 720 340" width="720" height="340" font-family="\'IBM Plex Sans KR\',\'Apple SD Gothic Neo\',\'Noto Sans KR\',sans-serif">',
           '<rect x="1" y="1" width="718" height="338" rx="12" fill="var(--lf-bg,#111A21)" stroke="var(--lf-line,#2C3B47)"/>']
    plans = (("고르게 나눈 네 단계", [0, 0.25, 0.5, 0.75, 1]), ("linear 일정의 네 단계", [share_of_data(t) for t in (1000, 750, 500, 250)] + [1]))
    for left, (title, times) in zip(LEFTS, plans):
        out += [label(left, 34, title, "text,#E8EEF2", "start", 14),
                f'<rect x="{left}" y="{TOP}" width="{WIDTH}" height="{HEIGHT}" fill="var(--lf-plot,#16212A)" stroke="var(--lf-line,#2C3B47)"/>']
        for v in (-2, 0, 2):
            out += [f'<line x1="{left}" y1="{y(v)}" x2="{left + WIDTH}" y2="{y(v)}" stroke="var(--lf-line,#2C3B47)"/>', label(left - 8, y(v) + 4, f"{v}".replace("-", "−"), anchor="end")]
        xs = [round(left + WIDTH * t, 1) for t in times]
        out += [f'<line x1="{x}" y1="{TOP}" x2="{x}" y2="{TOP + HEIGHT}" stroke="var(--lf-axis,#6B7D8A)" stroke-dasharray="3 4"/>' for x in xs[:-1]]
        for start in STARTS:
            places = walk(start, times)
            colour = PINK if abs(places[-1]) < 1.5 else BLUE if places[-1] > 0 else AMBER
            out.append(f'<polyline points="{" ".join(f"{a},{y(b)}" for a, b in zip(xs, places))}" fill="none" stroke="var(--lf-{colour})" stroke-width="2" stroke-linejoin="round"/>')
            out.append(f'<circle cx="{xs[-1]}" cy="{y(places[-1])}" r="4" fill="var(--lf-{colour})"/>')
        out += [label(left + WIDTH * t, TOP + HEIGHT + 18, f"{t:g}") for t in (0, 0.25, 0.5, 0.75, 1)]
        out += [label(left + WIDTH / 2, TOP + HEIGHT + 40, "시각 τ (0 = 잡음, 1 = 데이터)", "text2,#B3C0C9")]
    out += [label(360, 322, "세로 점선: 신경망에 속도를 묻는 시각. 분홍: 두 답 사이에 떨어진 값", "text2,#B3C0C9"), "</svg>"]
    (KIT / "figures" / "flow-matching" / "spacing.svg").write_text("\n".join(out) + "\n", encoding="utf-8", newline="\n")
    for _, times in plans:
        print([round(t, 3) for t in times], [round(walk(s, times)[-1], 2) for s in STARTS])
    print("OK")


if __name__ == "__main__":
    main()
