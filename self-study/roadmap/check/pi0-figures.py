"""The ten figures of the lesson pi0, drawn from numbers (standard library only).

    python check/pi0-figures.py        writes figures/pi0/*.svg; the numbers are explained in check/pi0.md

Adapted from the figures of the Robotics Roadmap's lesson pi0 (CC BY-NC-SA 4.0): the subjects are the lesson's, the
drawings are new. euler.svg is new. Change a figure here, never in the SVG file.
"""
import math
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "figures" / "pi0"
DARK = {"bg": "#111A21", "box": "#1A2731", "line": "#2C3B47", "axis": "#6B7D8A", "tick": "#A3B2BC", "text2": "#B3C0C9", "text": "#E8EEF2", "ink": "#0B1318",
        "blue": "#7EBBE0", "amber": "#E2AC63", "green": "#80CDA7", "red": "#E8A0A0", "violet": "#BBAEE6"}
DARK |= {f"{k}-f": DARK[k] for k in ("blue", "amber", "green", "red", "violet")} | {"green-soft": "#18402F", "amber-soft": "#46341B", "blue-soft": "#1C3D57"}


def c(name: str) -> str:
    return "none" if name == "none" else f"var(--lf-{name},{DARK[name]})"


class Fig:
    def __init__(self, width: int, height: int):
        self.size = width, height
        self.parts = [f'<rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="12" fill="{c("bg")}" stroke="{c("line")}"/>']

    def text(self, x, y, words, colour="text", size=13, anchor="start", bold=False):
        weight = ' font-weight="600"' if bold else ""
        self.parts.append(f'<text x="{x:g}" y="{y:g}" fill="{c(colour)}" font-size="{size}" text-anchor="{anchor}"{weight}>{words}</text>')

    def rect(self, x, y, w, h, fill="box", stroke=None, rx=4, cls="", dash="", width=1.5):
        edge = f' stroke="{c(stroke)}" stroke-width="{width}"' if stroke else ""
        self.parts.append(f'<rect{f" class={chr(34)}{cls}{chr(34)}" if cls else ""} x="{x:.4g}" y="{y:.4g}" width="{w:.4g}" height="{h:.4g}" rx="{rx}" fill="{c(fill)}"{edge}{f" stroke-dasharray={chr(34)}{dash}{chr(34)}" if dash else ""}/>')

    def line(self, x1, y1, x2, y2, colour="line", width=1.5, dash=""):
        self.parts.append(f'<line x1="{x1:g}" y1="{y1:g}" x2="{x2:g}" y2="{y2:g}" stroke="{c(colour)}" stroke-width="{width}"{f" stroke-dasharray={chr(34)}{dash}{chr(34)}" if dash else ""}/>')

    def arrow(self, x1, y1, x2, y2, colour="axis", width=2):
        a = math.atan2(y2 - y1, x2 - x1)
        bx, by = x2 - 9 * math.cos(a), y2 - 9 * math.sin(a)
        self.line(round(x1, 1), round(y1, 1), round(bx, 1), round(by, 1), colour, width)
        px, py = 5 * math.sin(a), -5 * math.cos(a)
        self.parts.append(f'<polygon points="{x2:.1f},{y2:.1f} {bx + px:.1f},{by + py:.1f} {bx - px:.1f},{by - py:.1f}" fill="{c(colour)}"/>')

    def path(self, points, colour, cls, dash=""):
        joined = " ".join(f"{x:.1f},{y:.1f}" for x, y in points)
        self.parts.append(f'<polyline class="{cls}" points="{joined}" fill="none" stroke="{c(colour)}" stroke-width="2"{f" stroke-dasharray={chr(34)}{dash}{chr(34)}" if dash else ""}/>')

    def dot(self, x, y, colour, r=3.6):
        self.parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{c(colour)}"/>')

    def save(self, name):
        w, h = self.size
        head = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" font-family="'IBM Plex Sans KR','Apple SD Gothic Neo','Noto Sans KR',sans-serif">'''
        (OUT / f"{name}.svg").write_text("\n".join([head, *self.parts, "</svg>"]) + "\n", encoding="utf-8")


def speed():
    """One second on an RTX 4090: OpenVLA at about 6 Hz, pi0's 73 ms and its 50 actions."""
    f, x0, w = Fig(760, 330), 150, 580
    f.text(24, 30, "1초 동안 나오는 행동 (GPU는 RTX 4090 한 장)", size=14)
    for i, words in ((0, "0초"), (.5, "0.5초"), (1, "1초")):
        f.line(x0 + w * i, 48, x0 + w * i, 290, dash="3 4", width=1)
        f.text(x0 + w * i, 312, words, "tick", 12, "end" if i == 1 else "middle")
    f.text(20, 78, "OpenVLA", "blue")
    f.text(20, 96, "약 0.167초에 1개", "text2", 12)
    for k in range(6):
        x = x0 + w * k / 6
        f.rect(x + 1, 60, w / 6 - 2, 28, "box", "blue", cls="infer")
        f.text(x + w / 12, 79, "토큰 7개", "text2", 12, "middle")
        f.rect(x + w / 6 - 3, 94, 6, 14, "blue", rx=0, cls="action-1")
    f.text(x0 + w / 2, 128, "행동 약 6개", "blue", 12.5, "middle")
    f.text(20, 166, "π0", "green")
    f.text(20, 184, "0.073초에 50개", "text2", 12)
    f.rect(x0 + 1, 148, w * .073 - 2, 28, "box", "green", cls="chunk")
    f.text(x0 + w * .073 + 8, 167, "한 번 계산해서 1초 분량을 모두 얻습니다", "text2", 12)
    for k in range(50):
        x = x0 + w * (.073 + .02 * k)
        if x < x0 + w:
            f.rect(x, 182, 3, 14, "green", rx=0, cls="action-50")
    f.text(x0 + w / 2, 216, "0.02초마다 하나씩 꺼내 씁니다. 나머지는 1초 뒤에도 이어집니다", "green", 12.5, "middle")
    f.text(20, 250, "50Hz 로봇에", "amber")
    f.text(20, 268, "필요한 행동", "amber")
    for k in range(50):
        f.rect(x0 + w * k / 50 + 1, 240, 3, 14, "amber", rx=0, cls="need")
    f.text(x0 + w / 2, 276, "0.02초마다 1개, 모두 50개", "amber", 12.5, "middle")
    f.save("speed")


def architecture():
    f = Fig(780, 440)
    f.text(20, 30, "들어가는 토큰", size=14)
    for x, w, name, count, colour in ((20, 92, "사진 1", "256개", "blue-f"), (118, 92, "사진 2", "256개", "blue-f"), (216, 92, "사진 3", "256개", "blue-f"), (314, 92, "지시", "최대 48개", "blue-f"),
                                      (446, 86, "로봇의 상태", "1개", "green-f"), (538, 222, "잡음이 섞인 행동", "50개", "amber-f")):
        f.rect(x, 44, w, 42, colour)
        f.text(x + w / 2, 62, name, "ink", 12.5, "middle", True)
        f.text(x + w / 2, 79, count, "ink", 12, "middle")
    f.arrow(213, 90, 213, 118, "blue")
    f.arrow(603, 90, 603, 118, "amber")
    for x, w, colour, title, rows in ((20, 386, "blue", "PaliGemma", ("파라미터 약 30억 개", "인터넷의 사진과 글로 배운 값에서 출발", "토큰 하나가 숫자 2,048개")),
                                      (446, 314, "amber", "action expert", ("파라미터 약 3억 개", "무작위 값에서 출발", "토큰 하나가 숫자 1,024개"))):
        f.rect(x, 120, w, 116, "box", colour, 8)
        f.text(x + w / 2, 146, title, colour, 15, "middle", True)
        for i, row in enumerate(rows):
            f.text(x + w / 2, 172 + 22 * i, row, "text" if i == 0 else "text2", 13 if i == 0 else 12, "middle")
    f.rect(20, 254, 740, 44, "box", "violet", 8, dash="5 4")
    f.text(213, 281, "층마다 키와 값을 내줍니다", "violet", 12.5, "middle")
    f.arrow(330, 276, 440, 276, "violet", 2.5)
    f.text(603, 281, "18층의 어텐션에서 읽습니다", "violet", 12.5, "middle")
    f.arrow(603, 302, 603, 326, "amber")
    f.rect(446, 328, 314, 44, "box", "green", 8)
    f.text(603, 346, "행동 토큰 50개에서 속도가 나옵니다", "green", 13, "middle", True)
    f.text(603, 364, "50 × 18 = 900개의 숫자", "text2", 12, "middle")
    f.text(213, 340, "글은 쓰지 않습니다.", "text2", 12, "middle")
    f.text(213, 360, "사진과 지시를 읽어 주기만 합니다.", "text2", 12, "middle")
    f.arrow(603, 376, 603, 396, "axis")
    f.text(603, 416, "이 속도를 10번 따라가면 행동 덩어리가 됩니다", size=13, anchor="middle")
    f.save("architecture")


def attention_mask():
    f, x0, y0, s = Fig(700, 420), 150, 84, 40
    names = ["사진", "사진", "지시", "상태", "행동 1", "행동 2", "행동 3"]
    group = [0, 0, 0, 1, 2, 2, 2]
    colours = ["blue", "green", "amber"]
    f.text(x0 + 3.5 * s, 34, "읽히는 토큰", "text2", 13, "middle")
    f.text(20, y0 + 3.4 * s, "읽는", "text2", 13)
    f.text(20, y0 + 3.4 * s + 18, "토큰", "text2", 13)
    for i, name in enumerate(names):
        f.text(x0 + (i + .5) * s, 68, name if i < 4 else name.replace(" ", ""), colours[group[i]], 12, "middle")
        f.text(x0 - 10, y0 + (i + .5) * s + 4, name, colours[group[i]], 12, "end")
        for j in range(7):
            ok = group[j] <= group[i]
            f.rect(x0 + j * s + 2, y0 + i * s + 2, s - 4, s - 4, "green-f" if ok else "box", None if ok else "line", cls="seen" if ok else "hidden", width=1)
            f.text(x0 + (j + .5) * s, y0 + (i + .5) * s + 5, "O" if ok else "×", "ink" if ok else "text2", 13, "middle")
    for a, n in ((0, 3), (3, 1), (4, 3)):
        f.rect(x0 + a * s, y0 + a * s, n * s, n * s, "none", "text", 3, width=2)
    for y, colour, title, words in ((130, "blue", "사진과 지시", "자기들끼리만 읽습니다"), (y0 + 3.4 * s, "green", "로봇의 상태", "앞의 것과 자기를 읽습니다"), (y0 + 5.3 * s, "amber", "행동", "앞의 것과 서로를 모두 읽습니다")):
        f.text(454, y, title, colour, 13, bold=True)
        f.text(454, y + 19, words, "text2", 12)
    f.text(350, 390, "행동의 값이 바뀌어도 위의 네 줄은 그대로입니다. 그래서 한 번만 계산해도 됩니다.", "text", 12.5, "middle")
    f.save("attention-mask")


def two_way(x: float, n: int, goal: float = 2.0) -> list[tuple[float, float, float]]:
    """(time, value, velocity) of n steps when the demonstrations are +goal and -goal, half each, and the network is exact."""
    rows = []
    for i in range(n):
        t = i / n
        mean = goal * math.tanh(goal * t * x / (1 - t) ** 2)
        v = (mean - x) / (1 - t)
        rows.append((t, x, v))
        x += v / n
    return [*rows, (1.0, x, 0.0)]


def euler():
    f = Fig(780, 360)
    f.text(200, 34, "정답이 하나일 때", size=14, anchor="middle", bold=True)
    f.text(580, 34, "정답이 +2와 −2로 갈릴 때", size=14, anchor="middle", bold=True)

    def plot(x0, ticks, low, high):
        fx = lambda t: x0 + 300 * t
        fy = lambda v: 296 - 230 * (v - low) / (high - low)
        for v in ticks:
            f.line(x0, round(fy(v), 1), x0 + 300, round(fy(v), 1), width=1)
            f.text(x0 - 8, fy(v) + 4, f"{v:g}".replace("-", "−"), "tick", 12, "end")  # noqa: RUF001
        for t in (0, .5, 1):
            f.text(fx(t), 316, f"{t:g}", "tick", 12, "middle")
        f.line(x0, 66, x0, 296, "axis", 1)
        f.text(x0 + 150, 338, "τ (0은 잡음, 1은 행동)", "text2", 12, "middle")
        return fx, fy
    fx, fy = plot(56, (-1, 0, 1, 2), -1.2, 2.5)
    points = [(fx(k / 4), fy(-.5 + 2.5 * k / 4)) for k in range(5)]
    f.path(points, "blue", "one")
    for p in points:
        f.dot(*p, "blue-f", 4.5)
    f.text(fx(0) + 12, fy(-.5) + 18, "잡음 −0.5", "text2", 12)
    f.text(fx(1) - 6, fy(2) - 12, "행동 2.0", "blue", 12, "end")
    f.text(fx(.5) + 10, fy(.75) + 18, "속도는 늘 2.5", "blue", 12)
    fx, fy = plot(446, (-2, -1, 0, 1, 2), -2.5, 2.5)
    for start in (.3, -.3):
        points = [(fx(t), fy(x)) for t, x, _ in two_way(start, 10)]
        f.path(points, "green", "ten")
        for p in points:
            f.dot(*p, "green-f")
    f.path([(fx(0), fy(.3)), (fx(1), fy(0))], "red", "single", "6 4")
    f.dot(fx(1), fy(0), "red-f", 4.5)
    f.text(fx(0) + 8, fy(.3) - 10, "잡음 0.3", "text2", 12)
    f.text(fx(0) + 8, fy(-.3) + 20, "잡음 −0.3", "text2", 12)
    f.text(fx(1) - 12, fy(2) - 8, "10단계: +2.0", "green", 12, "end")
    f.text(fx(1) - 12, fy(-2) + 18, "10단계: −2.0", "green", 12, "end")
    f.text(fx(1) - 4, fy(0) - 10, "1단계: 0", "red", 12, "end")
    f.save("euler")


def kv_cache():
    f, x0, k = Fig(780, 280), 150, 600 / 487
    for x, colour, words in ((150, "violet-f", "사진 인코더 14ms"), (310, "blue-f", "사진, 지시, 상태 32ms"), (500, "amber-f", "행동 토큰 2.7ms")):
        f.rect(x, 22, 14, 12, colour, rx=2)
        f.text(x + 20, 33, words, "text2", 12)

    def row(y, blocks):
        x = 0.0
        for ms, colour in blocks:
            f.rect(x0 + k * x, y, max(k * ms - 1, 2), 30, colour, rx=1, cls=colour)
            x += ms
        return x
    f.text(20, 80, "KV 캐시를 씀")
    f.text(20, 98, "합 73ms", "green", 13, bold=True)
    row(66, [(14, "violet-f"), (32, "blue-f")] + [(2.7, "amber-f")] * 10)
    f.text(x0 + k * 73 + 12, 86, "앞의 둘은 한 번, 행동만 10번", "text2", 12)
    f.text(20, 160, "쓰지 않음")
    f.text(20, 178, "합 약 487ms", "red", 13, bold=True)
    row(146, [(14, "violet-f"), (32, "blue-f"), (2.7, "amber-f")] * 10)
    f.text(x0, 198, "단계마다 14 + 32 + 2.7 = 48.7ms", "text2", 12)
    f.line(x0, 230, x0 + 600, 230, "axis", 1)
    for ms in (0, 100, 200, 300, 400, 487):
        f.line(x0 + k * ms, 226, x0 + k * ms, 234, "axis", 1)
        f.text(x0 + k * ms, 252, f"{ms}ms" if ms == 487 else str(ms), "tick", 12, "middle")
    f.save("kv-cache")


def sync_async():
    f, x0, k = Fig(780, 330), 110, 640 / 1200
    x = lambda ms: x0 + k * ms
    f.text(20, 58, "동기")
    f.text(20, 178, "비동기")
    for start in (0, 573):
        n = 500
        f.rect(x(start), 38, k * n - 1, 30, "green-f", rx=3, cls="run")
        f.text(x(start + 250), 58, "행동 25개, 500ms", "ink", 12.5, "middle", True)
        if start + 573 <= 1200:
            f.rect(x(start + 500), 38, k * 73 - 1, 30, "red-f", rx=3, cls="wait")
            f.rect(x(start + 500), 74, k * 73 - 1, 14, "amber-f", rx=3, cls="infer")
            f.text(x(start + 536), 106, "추론 73ms, 팔은 기다림", "red", 12, "middle")
    for start in (0, 500, 1000):
        w = min(500, 1200 - start)
        f.rect(x(start), 158, k * w - 1, 30, "green-f", rx=3, cls="run")
        if start < 1000:
            f.text(x(start + 210), 178, "행동 25개" if start == 0 else "다음 덩어리의 5번째부터 25개", "ink", 12.5, "middle", True)
            f.rect(x(start + 420), 194, k * 73 - 1, 14, "amber-f", rx=3, cls="infer")
            f.line(x(start + 420), 154, x(start + 420), 212, "amber", 1.5, "3 3")
    f.text(x(420), 228, "4개(80ms)가 남았을 때", "amber", 12, "middle")
    f.text(x(420), 244, "사진을 찍고 추론을 시작", "amber", 12, "middle")
    f.line(x(0), 274, x(1200), 274, "axis", 1)
    for ms in (0, 500, 573, 1000, 1200):
        f.line(x(ms), 270, x(ms), 278, "axis", 1)
        f.text(x(ms) + (-4 if ms == 500 else 8 if ms == 573 else 0), 296, f"{ms}" + ("ms" if ms == 1200 else ""), "tick", 12, "end" if ms in (500, 1200) else "start" if ms == 573 else "middle")
    f.text(x(600), 316, "50Hz 로봇에서 행동 하나는 20ms입니다", "text2", 12, "middle")
    f.save("sync-async")


def control_layers():
    f = Fig(800, 350)
    f.text(570, 30, "처음 60ms를 늘려 본 시간", "text2", 12.5, "middle")
    x = lambda ms: 364 + 7 * ms
    for y, colour, title, does, rate in ((46, "violet", "π0의 추론", "사진과 지시 → 행동 덩어리", "0.5초마다 (2Hz)"), (140, "amber", "행동 꺼내기", "대기열에서 목표 각도를 하나씩", "20ms마다 (50Hz)"), (234, "green", "모터의 PID", "목표와의 차이 → 모터의 힘", "예: 1ms마다 (1,000Hz)")):
        f.rect(20, y, 300, 72, "box", colour, 8)
        f.text(170, y + 22, title, colour, 14, "middle", True)
        f.text(170, y + 42, does, "text", 12.5, "middle")
        f.text(170, y + 60, rate, "text2", 12, "middle")
        f.line(x(0), y + 36, x(60), y + 36, "axis", 1)
    f.arrow(170, 119, 170, 138)
    f.arrow(170, 213, 170, 232)
    f.line(x(0), 62, x(0), 102, "violet", 4)
    f.text(x(0) + 12, 74, "덩어리 하나. 다음 것은 500ms에 나옵니다", "violet", 12)
    for i in range(4):
        f.line(x(20 * i), 158, x(20 * i), 194, "amber", 3)
    f.text(x(10), 206, "20ms", "amber", 12, "middle")
    for i in range(61):
        f.line(x(i), 258, x(i), 282, "green", 1.5)
    f.text(x(10), 300, "목표 하나에 20번", "green", 12, "middle")
    for ms in (0, 20, 40, 60):
        f.text(x(ms), 330, f"{ms}ms", "tick", 12, "end" if ms == 60 else "middle")
    f.save("control-layers")


def slow_fast():
    f = Fig(800, 344)
    f.text(20, 128, "느린 쪽", "violet", 12.5)
    f.text(20, 262, "빠른 쪽", "green", 12.5)
    for i, (name, who, slow, fast) in enumerate((("π0", "2024", ("PaliGemma", "약 30억 개", "덩어리마다 1번"), ("action expert", "약 3억 개", "덩어리마다 10번", "행동은 50Hz")),
                                                 ("GR00T N1", "NVIDIA, 2025", ("VLM", "13.4억 개", "10Hz"), ("확산 트랜스포머", "4단계에 행동 16개", "덩어리마다 63.9ms", "행동은 120Hz")),
                                                 ("Helix", "Figure, 2025", ("VLM", "70억 개", "7 ~ 9Hz"), ("트랜스포머", "8천만 개", "행동은 200Hz")),
                                                 ("Gemini Robotics", "Google DeepMind, 2025", ("서버의 VLA", "응답 160ms 미만"), ("로봇 안의 디코더", "사진부터 약 250ms", "행동은 50Hz")))):
        x = 84 + 178 * i
        f.text(x + 84, 32, name, size=14.5, anchor="middle", bold=True)
        f.text(x + 84, 50, who, "text2", 12, "middle")
        f.rect(x, 64, 168, 104, "box", "violet", 8)
        f.rect(x, 196, 168, 116, "box", "green", 8)
        f.arrow(x + 84, 171, x + 84, 194)
        for j, row in enumerate(slow):
            f.text(x + 84, 92 + 23 * j, row, "violet" if j == 0 else "text", 13 if j == 0 else 12, "middle", j == 0)
        for j, row in enumerate(fast):
            f.text(x + 84, 222 + 23 * j, row, "green" if j == 0 else "text", 13 if j == 0 else 12, "middle", j == 0)
    f.text(400, 332, "개수는 파라미터의 수입니다", "text2", 12, "middle")
    f.save("slow-fast")


def recipe():
    f = Fig(780, 270)
    for i, (colour, title, rows) in enumerate((("violet", "1. 사전학습", ("PaliGemma와 무작위 값의 action expert", "직접 모은 로봇 7가지, 과제 68가지", "공개 데이터는 학습의 9.1%", "", "실수에서 돌아오는 법을 배웁니다")),
                                               ("amber", "2. 미세조정", ("과제 하나의 꼼꼼한 시연", "쉬운 과제는 5시간", "어려운 과제는 100시간 이상", "", "매끄럽고 빠르게 하는 법을 배웁니다")),
                                               )):
        x = 20 + 390 * i
        f.rect(x, 24, 350, 176, "box", colour, 8)
        f.text(x + 175, 54, title, colour, 15, "middle", True)
        for j, row in enumerate(rows):
            if row:
                f.text(x + 175, 82 + 25 * j, row, "text" if j < 4 else colour, 12.5, "middle")
    f.arrow(374, 112, 406, 112)
    f.text(390, 232, "둘을 합치면 평소에는 매끄럽게 움직이고, 실수하면 사전학습에서 본 동작으로 돌아옵니다", "text2", 12.5, "middle")
    f.text(390, 252, "(저자들의 설명)", "text2", 12, "middle")
    f.save("train-recipe")


def fast():
    f = Fig(780, 330)
    for x, colour, title, rows in ((20, "blue", "π0", ("action expert (약 3억 개)", "흐름 맞추기 10단계", "행동 50개를 한꺼번에")), (400, "amber", "π0-FAST", ("언어 모델 Gemma 2B", "FAST 토큰 30 ~ 60개", "토큰을 하나씩 차례로"))):
        f.rect(x, 20, 360, 116, "box", colour, 8)
        f.text(x + 180, 46, title, colour, 15, "middle", True)
        for i, row in enumerate(rows):
            f.text(x + 180, 72 + 23 * i, row, size=13, anchor="middle")
    f.text(20, 168, "1초 분량을 만드는 시간 (RTX 4090)", "text2", 12.5)
    for y, name, ms, colour, words in ((180, "π0", 73, "blue", "73ms"), (210, "π0-FAST", 750, "amber", "약 750ms")):
        f.text(100, y + 15, name, colour, 12.5, "end")
        f.rect(112, y, .76 * ms, 20, f"{colour}-f", rx=2, cls="time")
        f.text(112 + .76 * ms + 8, y + 15, words, colour, 12.5)
    f.text(20, 258, "가르치는 데 든 GPU 시간 (π0를 1로)", "text2", 12.5)
    for y, name, part, colour, words in ((268, "π0", 1, "blue", "1"), (294, "π0-FAST", .2, "amber", "약 5분의 1")):
        f.text(100, y + 14, name, colour, 12.5, "end")
        f.rect(112, y, 400 * part, 18, f"{colour}-f", rx=2, cls="hours")
        f.text(112 + 400 * part + 8, y + 14, words, colour, 12.5)
    f.save("fast")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for draw in (speed, architecture, attention_mask, euler, kv_cache, sync_async, control_layers, slow_fast, recipe, fast):
        draw()
    print(f"OK: {len(list(OUT.glob('*.svg')))} figures in figures/pi0")


if __name__ == "__main__":
    main()
