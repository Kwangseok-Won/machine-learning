"""The eleven figures of the lesson vla-rl, drawn from numbers (standard library only).

    python check/vla-rl-figures.py        writes figures/vla-rl/*.svg; the numbers are explained in check/vla-rl.md

Adapted from the figures of the Robotics Roadmap's lesson vla-rl (CC BY-NC-SA 4.0): the subjects are the lesson's, the
drawings are new; reward-hacking.svg is new, and advantage-label.svg shows what the lesson's recap.svg left out. Change a
figure here, never in the SVG file. The pen (Fig) is the one of check/pi0-figures.py.
"""
import importlib.util
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("pi0_figures", HERE / "pi0-figures.py")
pen = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pen)
pen.OUT = HERE.parent / "figures" / "vla-rl"
Fig, c = pen.Fig, pen.c


def bell(x: float, mean: float = 0, sigma: float = 1) -> float:
    return math.exp(-((x - mean) / sigma) ** 2 / 2) / (sigma * math.sqrt(2 * math.pi))


def box(f, x, y, w, h, colour, title, *rows):
    f.rect(x, y, w, h, "box", colour, 8)
    top = y + h / 2 - 9 * len(rows) + 5
    f.text(x + w / 2, top, title, "text" if colour == "axis" else colour, 13.5, "middle", True)
    for i, row in enumerate(rows):
        f.text(x + w / 2, top + 19 * (i + 1), row, "text2", 12, "middle")


def curve(f, fn, x0, y0, sx, sy, lo, hi, colour, cls, n=120, dash=""):
    f.path([(x0 + sx * (lo + (hi - lo) * i / n), y0 - sy * fn(lo + (hi - lo) * i / n)) for i in range(n + 1)], colour, cls, dash)


def demo_ceiling():
    f, x0, w = Fig(760, 270), 230, 460
    f.text(24, 32, "시연 100개", size=14)
    f.rect(x0, 16, w * .7, 28, "blue-f", cls="demo-center")
    f.rect(x0 + w * .7, 16, w * .3, 28, "amber-f", cls="demo-edge")
    f.text(x0 + w * .35, 35, "가운데를 잡음 70개", "ink", 12.5, "middle", True)
    f.text(x0 + w * .85, 35, "가장자리 30개", "ink", 12.5, "middle", True)
    f.text(24, 82, "성공률", size=14)
    for i in range(0, 101, 25):
        f.line(x0 + w * i / 100, 94, x0 + w * i / 100, 236, "line", 1, "3 4")
        f.text(x0 + w * i / 100, 254, f"{i}%", "tick", 12, "middle")
    for y, words, rate, colour, cls in ((102, "가운데만 잡으면", 95, "blue", "rate-center"), (138, "가장자리만 잡으면", 50, "amber", "rate-edge"), (190, "시연을 따라 하면", 81.5, "green", "rate-copy")):
        f.text(24, y + 18, words, colour, 13)
        f.rect(x0, y, w * rate / 100, 26, f"{colour}-f", cls=cls)
        f.text(x0 + w * rate / 100 - 8, y + 18, f"{rate:g}%", "ink", 13, "end", True)
    f.save("demo-ceiling")


def recovery():
    f, x0, y0, w, h = Fig(760, 320), 70, 266, 480, 220
    for i in range(0, 101, 25):
        f.line(x0, y0 - h * i / 100, x0 + w, y0 - h * i / 100, "line", 1)
        f.text(x0 - 8, y0 - h * i / 100 + 4, f"{i}%", "tick", 12, "end")
    for n in (0, 10, 20, 30, 40):
        f.text(x0 + w * n / 40, y0 + 20, str(n), "tick", 12, "middle")
    f.text(x0 + w / 2, y0 + 42, "작업에 드는 덩어리의 수", "text2", 12.5, "middle")
    f.text(24, 26, "끝까지 성공할 확률", "text2", 12.5)
    for p, colour, cls, words, dy in ((.996, "green", "recovers", ("미끄러져도 80%는", "다시 잡습니다"), 0), (.98, "amber", "fails", ("한 번 미끄러지면", "끝입니다"), 0)):
        f.path([(x0 + w * n / 40, y0 - h * p ** n) for n in range(41)], colour, cls)
        for n in (10, 20, 40):
            f.dot(x0 + w * n / 40, y0 - h * p ** n, colour)
            f.text(x0 + w * n / 40 - (6 if n == 40 else 0), y0 - h * p ** n + (-10 if p > .99 else 22), f"{100 * p ** n:.1f}%", colour, 12.5, "end" if n == 40 else "middle")
        for i, row in enumerate(words):
            f.text(x0 + w + 16, y0 - h * p ** 40 + 18 * i + dy, row, colour, 12.5)
    f.save("recovery")


def sparse_signal():
    f = Fig(760, 330)
    f.text(24, 28, "에피소드 20개를 모은 배치 넷. 점 하나가 에피소드 하나입니다", size=13.5)
    y0, unit = 190, 100
    for k, (wins, note) in enumerate(((0, "배울 것이 없음"), (1, "성공 하나에 몰림"), (6, "양쪽에서 배움"), (19, "실패 하나에 몰림"))):
        x, rate = 60 + 178 * k, wins / 20
        f.line(x - 8, y0, x + 140, y0, "axis", 1)
        f.text(x + 66, 58, f"성공률 {100 * rate:.0f}%", "text", 13.5, "middle", True)
        for i in range(20):
            won = i < wins
            a = (1 if won else 0) - rate
            f.parts.append(f'<circle class="episode-{wins}" cx="{x + 7 * i:g}" cy="{y0 - unit * a:.1f}" r="3.4" fill="{c("green" if won else "axis" if rate == 0 else "red")}"/>')
        if wins:
            f.text(x + (66 if wins == 19 else 7 * wins + 4), y0 - unit * (1 - rate) + (-12 if wins == 19 else 5), f"+{1 - rate:.2f}".rstrip("0"), "green", 12.5, "middle" if wins == 19 else "start")
            low = y0 + unit * rate
            f.text(x + (66 if wins != 19 else 126), low + (20 if wins != 19 else 5), f"−{rate:.2f}".rstrip("0"), "red", 12.5, "middle" if wins != 19 else "end")
        else:
            f.text(x + 66, y0 - 12, "모두 0", "tick", 12.5, "middle")
        f.text(x + 66, 314, note, "text2", 12.5, "middle")
    f.text(8, y0 + 4, "0", "tick", 12)
    f.save("sparse-signal")


def reward_hacking():
    f = Fig(780, 330)
    for x0, title, per_chunk in ((60, "쥐고 있는 덩어리마다 0.1", True), (440, "점수가 바뀐 만큼만", False)):
        y0, w, h = 270, 290, 100
        f.text(x0 + w / 2, 30, title, "text", 14, "middle", True)
        for v in (0, 1, 2):
            f.line(x0, y0 - h * v, x0 + w, y0 - h * v, "line", 1)
            f.text(x0 - 8, y0 - h * v + 4, str(v), "tick", 12, "end")
        for n in (0, 10, 19):
            f.text(x0 + w * n / 19, y0 + 20, str(n), "tick", 12, "middle")
        f.text(x0 + w / 2, y0 + 42, "덩어리 번호", "text2", 12.5, "middle")
        for release, colour, cls in ((3, "green", "place"), (None, "red", "hold")):
            total, old, points = 0, 0, []
            for n in range(20):
                holding = n >= 1 and (release is None or n <= release)
                if per_chunk:
                    total += .1 * holding + (n == release)
                else:
                    score = .1 * (n >= 1) + (release is not None and n >= release)   # ever held, and in its place now
                    total, old = total + score - old, score
                points.append((x0 + w * n / 19, y0 - h * total))
            f.path(points, colour, f"{cls}-{'chunk' if per_chunk else 'difference'}")
            f.dot(*points[-1], colour)
            label = {"place": "3번에 놓음", "hold": "끝까지 쥐고 있음"}[cls]
            f.text(x0 + w - 4, points[-1][1] + (20 if per_chunk and cls == "place" else -10), f"{label}: 합 {total:.1f}", colour, 12.5, "end")
    f.text(16, 30, "모은", "text2", 12)
    f.text(16, 46, "보상", "text2", 12)
    f.save("reward-hacking")


def token_ratio():
    f = Fig(760, 290)
    old, new = (.5, .8, .25), (.6, .8, .25)
    for i, words in enumerate(("관절 1의 토큰", "관절 2의 토큰", "관절 3의 토큰", "행동 전체 (셋의 곱)")):
        f.text(210 + 150 * i, 34, words, "text", 13, "middle", i == 3)
    for y, name, probs, colour in ((56, "옛 정책", old, "axis"), (116, "새 정책", new, "blue")):
        f.text(24, y + 30, name, "text", 13.5)
        for i, p in enumerate((*probs, math.prod(probs))):
            x = 150 + 150 * i
            f.rect(x, y, 120, 46, "box", "line" if i < 3 else colour, 6)
            f.rect(x + 8, y + 32, 104 * p, 7, "blue" if colour == "blue" else "axis", rx=2, cls=f"{'new' if colour == 'blue' else 'old'}-p")
            f.text(x + 60, y + 24, f"{p:.2f}".rstrip("0"), "text", 14, "middle", True)
            if i in (0, 1):
                f.text(x + 135, y + 29, "×", "tick", 14, "middle")
            if i == 2:
                f.text(x + 135, y + 29, "=", "tick", 14, "middle")
    f.line(24, 182, 736, 182, "line", 1)
    f.text(24, 216, "비율 (새 ÷ 옛)", "text", 13.5)
    for i, r in enumerate((1.2, 1, 1, 1.2)):
        f.text(210 + 150 * i, 217, f"{r:g}", "amber" if r > 1 else "text2", 17, "middle", True)
    f.text(380, 262, "자리마다의 비율을 곱해도 1.2 × 1 × 1 = 1.2로 같습니다", "text2", 13, "middle")
    f.save("token-ratio")


def flow_density():
    f = Fig(760, 310)
    s, h = 48, 380
    for x0, fn, lo, hi, a, b, colour, title, cls in ((180, bell, -3, 3, 0, .5, "blue", "잡음 ε", "noise"), (530, lambda x: bell(x, 1, 2), -3, 4, 1, 2, "amber", "행동 a = 2ε + 1", "action")):
        base = 246
        points = [(x0 + s * (a + (b - a) * i / 20), base - h * fn(a + (b - a) * i / 20)) for i in range(21)]
        corners = [(x0 + s * a, base), *points, (x0 + s * b, base)]
        f.parts.append(f'<polygon class="{cls}-area" points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in corners)}" fill="{c(colour + "-f")}"/>')
        curve(f, fn, x0, base, s, h, lo, hi, colour, f"{cls}-curve")
        f.line(x0 + s * lo, base, x0 + s * hi, base, "axis", 1)
        for v in range(math.ceil(lo), math.floor(hi) + 1):
            f.text(x0 + s * v, base + 18, str(v).replace("-", "−"), "tick", 12, "middle")
        f.text(x0 + s * (lo + hi) / 2, base + 44, title, colour, 13.5, "middle", True)
    f.text(214, 84, "ε = 0의 높이 0.399", "blue", 12.5)
    f.text(214, 104, "폭 0.5, 넓이 0.191", "text2", 12.5)
    f.text(600, 140, "a = 1의 높이 0.199", "amber", 12.5)
    f.text(600, 160, "폭 1, 넓이 0.191", "text2", 12.5)
    f.text(380, 32, "폭이 두 배로 늘어나니 높이는 절반이 됩니다. 넓이는 그대로입니다", "text", 13.5, "middle")
    f.save("flow-density")


def method_map():
    f = Fig(780, 400)
    box(f, 20, 60, 200, 56, "blue", "토큰으로 쓰는 VLA", "OpenVLA")
    f.arrow(222, 88, 300, 88, "blue")
    box(f, 302, 60, 458, 56, "blue", "토큰 확률을 곱하면 행동의 확률", "PPO와 GRPO를 그대로 씁니다: VLA-RL, RL4VLA, SimpleVLA-RL")
    box(f, 20, 236, 200, 56, "green", "흐름 맞추기 VLA", "π0, GR00T N1")
    f.line(222, 264, 262, 264, "green", 2)
    f.line(262, 170, 262, 358, "green", 2)
    for y, title, row in ((142, "① 단계마다 잡음을 넣어 확률을 만듭니다", "ReinFlow, πRL (작은 정책에는 DPPO)"),
                          (206, "② 좋은 기록만 골라 다시 따라 합니다", "GR-RL의 첫 단계"),
                          (270, "③ VLA는 두고 출발하는 잡음을 고릅니다", "DSRL"),
                          (334, "④ 좋았는지를 글로 적어 함께 넣습니다", "π*0.6의 RECAP")):
        f.arrow(262, y + 26, 300, y + 26, "green")
        box(f, 302, y, 458, 54, "green", title, row)
    f.text(120, 318, "행동의 확률을 바로", "text2", 12.5, "middle")
    f.text(120, 336, "구하기 어렵습니다", "text2", 12.5, "middle")
    f.text(20, 32, "보상으로 VLA를 고치는 길", "text", 14, bold=True)
    f.save("method-map")


def noisy_path():
    f = Fig(780, 330)
    for x0, title, old, new, got, lo, hi in ((20, "단계 1", .75, .8, .85, .4, 1.2), (400, "단계 2", 2.0, 2.0, 1.95, 1.6, 2.4)):
        left, w, base, h = x0 + 20, 320, 236, 40
        px = lambda v: left + w * (v - lo) / (hi - lo)  # noqa: E731, B023
        f.text(x0 + 180, 30, title, "text", 14, "middle", True)
        f.line(left, base, left + w, base, "axis", 1)
        for i in range(5):
            v = lo + (hi - lo) * i / 4
            f.text(px(v), base + 18, f"{v:.1f}", "tick", 12, "middle")
        for mean, colour, cls, dash in ((old, "axis", "old", "6 4"), (new, "blue", "new", "")):
            f.path([(px(lo + (hi - lo) * i / 100), base - h * bell(lo + (hi - lo) * i / 100, mean, .1)) for i in range(101)], colour, f"{cls}-{title[-1]}", dash)
        f.line(px(got), base, px(got), base - h * bell(got, new, .1), "amber", 2)
        f.dot(px(got), base - h * bell(got, old, .1), "axis", 4.5)
        f.dot(px(got), base - h * bell(got, new, .1), "blue", 4.5)
        f.text(px(got), base + 38, f"뽑힌 점 {got}", "amber", 12.5, "middle")
        side = 1 if got > new else -1
        anchor = "start" if side > 0 else "end"
        f.text(px(got) + 10 * side, base - h * bell(got, new, .1) - 4, f"새 높이 {bell(got, new, .1):.2f}", "blue", 12.5, anchor)
        f.text(px(got) + (28 if side > 0 else -10), base - h * bell(got, old, .1) + (4 if side > 0 else 16), f"옛 높이 {bell(got, old, .1):.2f}", "text2", 12.5, anchor)
        f.text(x0 + 180, 304, f"비율 {bell(got, new, .1) / bell(got, old, .1):.3f}", "text", 14, "middle", True)
    f.line(390, 50, 390, 290, "line", 1)
    f.text(28, 58, "점선은 옛 정책,", "text2", 12)
    f.text(28, 75, "실선은 새 정책", "text2", 12)
    f.save("noisy-path")


def noise_steering():
    f = Fig(780, 320)
    for x0, mean, title, rate in ((30, 0, "보통: 평균 0", "75.0%"), (410, 1, "잡음 정책: 평균 1", "85.2%")):
        s, base, mid, h = 48, 210, x0 + 170, 330
        f.text(mid, 30, title, "text", 14, "middle", True)
        for a, b, colour, cls in ((-3.3, 0, "amber", "left"), (0, 3.3, "green", "right")):
            points = [(mid + s * (a + (b - a) * i / 60), base - h * bell(a + (b - a) * i / 60, mean)) for i in range(61)]
            corners = [(mid + s * a, base), *points, (mid + s * b, base)]
            f.parts.append(f'<polygon class="{cls}-{mean}" points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in corners)}" fill="{c(colour + "-f")}"/>')
        f.line(mid - 160, base, mid + 160, base, "axis", 1)
        for v in range(-3, 4):
            f.text(mid + s * v, base + 18, str(v).replace("-", "−"), "tick", 12, "middle")
        right = .5 * (1 + math.erf(mean / math.sqrt(2)))
        f.text(mid - 160, 64, f"왼쪽 길 {100 * (1 - right):.1f}%", "amber", 12.5)
        f.text(mid + 160, 64, f"오른쪽 길 {100 * right:.1f}%", "green", 12.5, "end")
        f.text(mid, 266, "VLA의 가중치는 그대로", "text2", 12.5, "middle")
        f.text(mid, 294, f"성공률 {rate}", "text", 14, "middle", True)
    f.line(390, 50, 390, 300, "line", 1)
    f.save("noise-steering")


def advantage_label():
    f = Fig(780, 330)
    groups = (("가운데, 성공", 66.5, "blue-f"), ("가운데, 실패", 3.5, "blue-f"), ("가장자리, 성공", 15, "amber-f"), ("가장자리, 실패", 15, "amber-f"))
    x0, w = 170, 580
    for y, title, rows, good, rate in ((60, "끝의 성공만 보면", "성공한 잡기에", (True, False, True, False), "positive에서 가운데 잡기의 몫은 66.5 ÷ 81.5 = 81.6%, 성공률 86.7%"),
                                       (180, "비평가가 견주면", "가치가 오른 잡기에", (True, True, False, False), "positive는 모두 가운데 잡기, 성공률 95%")):
        f.text(20, y + 22, title, "text", 13.5, bold=True)
        f.text(20, y + 42, rows, "text2", 12)
        f.text(20, y + 59, "positive", "text2", 12)
        x = x0
        for (name, n, colour), yes in zip(groups, good, strict=True):
            width = w * n / 100
            f.rect(x + 1, y, width - 2, 40, colour, rx=2, cls=f"{'positive' if yes else 'negative'}-{y}")
            if n > 10:
                f.text(x + width / 2, y + 25, name if n > 20 else name.split(", ")[1], "ink", 12.5, "middle", True)
            f.rect(x + 1, y + 46, width - 2, 10, "green" if yes else "red", rx=2)
            x += width
        f.text(x0, y + 82, rate, "green", 12.5)
    f.text(x0, 34, "잡기 100번 (폭이 횟수)", "text2", 12.5)
    f.text(x0 + w * .7 + 4, 34, "← 가운데 | 가장자리 →", "text2", 12, "middle")
    f.rect(x0, 298, 14, 10, "green", rx=2)
    f.text(x0 + 20, 308, "positive", "text2", 12)
    f.rect(x0 + 100, 298, 14, 10, "red", rx=2)
    f.text(x0 + 120, 308, "negative", "text2", 12)
    f.save("advantage-label")


def intervention():
    f, x0, s = Fig(780, 250), 30, 36
    f.text(30, 30, "덩어리 20개짜리 에피소드 하나", "text", 14, bold=True)
    for n in range(20):
        human = 12 <= n <= 14
        f.rect(x0 + s * n + 1, 62, s - 2, 40, "amber-f" if human else "blue-f", rx=3, cls="human" if human else "policy")
        f.text(x0 + s * (n + .5), 87, str(n), "ink", 12, "middle", human)
    f.arrow(x0 + s * 11.5, 48, x0 + s * 11.5, 60, "red")
    f.text(x0 + s * 11.3, 44, "컵이 미끄러지려 합니다", "red", 12.5, "middle")
    f.text(x0 + s * 6, 124, "정책이 움직임", "blue", 12.5, "middle")
    f.text(x0 + s * 13.5, 124, "사람이 넘겨받음", "amber", 12.5, "middle")
    f.text(x0 + s * 17.6, 124, "정책이 이어 감", "blue", 12.5, "middle")
    box(f, 150, 176, 220, 52, "blue", "로봇이 모은 기록의 buffer", "에피소드 전체")
    box(f, 440, 176, 220, 52, "amber", "시연의 buffer", "처음 시연과 사람의 구간")
    f.arrow(x0 + s * 6, 132, 250, 174, "blue")
    f.arrow(x0 + s * 13.2, 132, 340, 174, "amber")
    f.arrow(x0 + s * 13.8, 132, 550, 174, "amber")
    f.save("intervention")


if __name__ == "__main__":
    pen.OUT.mkdir(parents=True, exist_ok=True)
    for draw in (demo_ceiling, recovery, sparse_signal, reward_hacking, token_ratio, flow_density, method_map, noisy_path, noise_steering, advantage_label, intervention):
        draw()
    print("OK: 11 figures")
