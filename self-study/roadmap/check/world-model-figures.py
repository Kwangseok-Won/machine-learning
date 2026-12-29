"""The nine figures of the lesson world-model, drawn from numbers (standard library only).

    python check/world-model-figures.py        writes figures/world-model/*.svg; the numbers are explained in check/world-model.md

Adapted from the figures of the Robotics Roadmap's lesson world-model (CC BY-NC-SA 4.0): the subjects are the lesson's, the
drawings are new; the right half of error.svg and the lower half of mpc.svg show what the lesson only says. Change a figure
here, never in the SVG file. The pen (Fig) is the one of check/pi0-figures.py.
"""
import importlib.util
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("pi0_figures", HERE / "pi0-figures.py")
pen = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pen)
pen.OUT = HERE.parent / "figures" / "world-model"
Fig, c = pen.Fig, pen.c
CANDIDATES = {"A": (1, 1, 1), "B": (1, 1, 0), "C": (1, 0, 0), "D": (0, 0, 0)}


def signed(v: float) -> str:
    return f"{v + 0.0:g}".replace("-", "−")  # noqa: RUF001


def imagine(cell: float, actions, w: float = 1) -> tuple[list[float], float]:
    cells = [cell]
    for a in actions:
        cells.append(cells[-1] + w * a)
    return cells, -sum(abs(z - 4) for z in cells[1:])


def photo(f, x, y, cell, s=22, colour="blue-f", cls="photo"):
    """The eight-pixel picture of the rail with the robot in one cell."""
    for i in range(8):
        f.rect(x + i * s, y, s - 2, s - 2, colour if i == cell else "box", None if i == cell else "line", 2, cls=f"{cls}-on" if i == cell else "", width=1)


def rail():
    f, x0, s = Fig(760, 372), 150, 70
    f.text(20, 34, "레일의 칸", "text2", 12.5)
    f.text(20, 88, "사진", "text2", 12.5)
    f.text(20, 128, "보상", "text2", 12.5)
    for i in range(8):
        x = x0 + i * s
        f.text(x + s / 2, 34, str(i), "amber" if i == 4 else "tick", 13, "middle", i == 4)
        f.rect(x + 3, 62, s - 6, 40, "blue-f" if i == 1 else "box", None if i == 1 else "line", 4, width=1)
        f.text(x + s / 2, 87, "로봇 1" if i == 1 else "0", "ink" if i == 1 else "tick", 12.5, "middle", i == 1)
        f.text(x + s / 2, 128, signed(-abs(i - 4)), "amber" if i == 4 else "text2", 13, "middle", i == 4)
    f.text(x0 + 4.5 * s, 52, "충전기", "amber", 12, "middle")
    f.line(20, 148, 740, 148)
    for k, (action, colour) in enumerate(((1, "green"), (-1, "violet"))):
        y, after = 168 + 100 * k, 1 + action
        f.text(20, y + 18, f"행동 {'+' if action > 0 else '−'}1", colour, 13.5, bold=True)  # noqa: RUF001
        photo(f, 20, y + 34, 1)
        f.arrow(206, y + 44, 246, y + 44, colour)
        f.rect(250, y + 16, 150, 56, "box", colour, 8)
        f.text(325, y + 49, "world model", colour, 13.5, "middle", True)
        f.arrow(404, y + 44, 444, y + 44, colour)
        photo(f, 450, y + 34, after, colour=f"{colour}-f", cls=f"after-{k}")
        f.text(640, y + 40, f"칸 {after}", colour, 13)
        f.text(640, y + 60, f"보상 {signed(-abs(after - 4))}", colour, 13)
    f.save("rail")


def latent():
    f = Fig(760, 262)
    for x, words in ((20, "앞 사진"), (222, "지금 사진"), (452, "숫자 둘"), (582, "다음 사진의 예측")):
        f.text(x, 30, words, "text2", 12.5)
    for k, (before, now, colour) in enumerate(((1, 2, "green"), (3, 2, "violet"))):
        y, step = 48 + 100 * k, now - before
        photo(f, 20, y + 22, before, 20)
        photo(f, 222, y + 22, now, 20)
        f.arrow(388, y + 31, 420, y + 31, colour)
        f.rect(426, y, 120, 62, "box", colour, 8)
        f.text(486, y + 25, f"칸 {now}", "text", 13, "middle")
        f.text(486, y + 47, f"속도 {'+' if step > 0 else '−'}1", colour, 13, "middle", True)  # noqa: RUF001
        f.arrow(550, y + 31, 578, y + 31, colour)
        photo(f, 582, y + 22, now + step, 20, f"{colour}-f", f"next-{k}")
        f.text(582 + 20 * (now + step) + 9, y + 58, f"칸 {now + step}", colour, 12.5, "middle")
    f.text(380, 244, "지금 사진은 똑같습니다. 앞 사진까지 봐야 어느 쪽으로 가는 중인지 압니다.", "text", 13, "middle")
    f.save("latent")


def candidates():
    f, x0, y0, sx, sy = Fig(760, 318), 70, 262, 130, 54
    fy = lambda v: y0 - sy * v
    for v in range(5):
        f.line(x0, fy(v), x0 + 3 * sx, fy(v), "amber" if v == 4 else "line", 1.5 if v == 4 else 1, "5 4" if v == 4 else "")
        f.text(x0 - 10, fy(v) + 4, str(v), "amber" if v == 4 else "tick", 12, "end")
    f.text(20, 24, "칸", "text2", 12.5)
    f.text(x0 + 6, fy(4) - 8, "충전기", "amber", 12)
    for k in range(4):
        f.text(x0 + k * sx, y0 + 20, str(k), "tick", 12, "middle")
    f.text(x0 + 1.5 * sx, y0 + 42, "걸음", "text2", 12.5, "middle")
    for name, colour in (("D", "violet"), ("C", "blue"), ("B", "amber"), ("A", "green")):
        cells, total = imagine(1, CANDIDATES[name])
        f.path([(x0 + k * sx, fy(v)) for k, v in enumerate(cells)], colour, f"plan-{name}")
        for k, v in enumerate(cells[1:], 1):
            f.dot(x0 + k * sx, fy(v), f"{colour}-f", 4.5)
        words = f"{name}  ({', '.join('+1' if a else '0' for a in CANDIDATES[name])})  합 {signed(total)}"
        f.text(x0 + 3 * sx + 18, fy(cells[-1]) + 5, words, colour, 13, bold=name == "A")
    f.save("candidates")


ROUNDS = (((0, 2), (-2, -1, 1, 2)), ((1.5, .5), (1, 1.5, 2, 2.5)), ((2.25, .25), (2, 2.25, 2.5, 2.75)))


def cem():
    f, x0, unit = Fig(760, 380), 300, 88
    fx = lambda v: x0 + unit * v
    f.line(fx(3), 34, fx(3), 340, "green", 1.5, "5 4")
    f.text(fx(3), 26, "가장 좋은 값 3", "green", 12.5, "middle")
    for k, ((mean, spread), drawn) in enumerate(ROUNDS):
        y = 128 + 100 * k
        f.line(fx(-3), y, fx(4.2), y, "axis", 1)
        f.text(20, y - 50, f"{k + 1}회", "text", 14, bold=True)
        f.text(20 if k else 60, y - 28 if k else y - 50, f"평균 {mean:g}, 표준편차 {spread:g}", "text2", 12)
        top = 26 + 16 * k
        f.path([(fx(mean + spread * (t / 20 - 3)), y - top * math.exp(-(t / 20 - 3) ** 2 / 2)) for t in range(121) if -3 <= mean + spread * (t / 20 - 3) <= 4.2], "blue", f"bell-{k}")
        best = sorted(drawn, key=lambda a: abs(a - 3))[:2]
        for v in drawn:
            f.parts.append(f'<circle class="drawn-{k}{" best" if v in best else ""}" cx="{fx(v):.1f}" cy="{y}" r="6" fill="{c("amber-f" if v in best else "box")}" stroke="{c("amber" if v in best else "axis")}" stroke-width="1.5"/>')
            f.text(fx(v), y + (24 if k < 2 or v in (2, 2.5) else 38), signed(v), "amber" if v in best else "tick", 12, "middle")
    f.dot(56, 356, "amber-f", 6)
    f.text(70, 361, "남긴 둘. 이 둘의 평균과 표준편차가 다음 회의 종 모양이 됩니다.", "amber", 12.5)
    f.save("cem")


def grown(factor: float, n: int = 5) -> list[float]:
    e = [0.0]
    for _ in range(n):
        e.append(factor * e[-1] + .2)
    return e


def error():
    f = Fig(780, 350)
    f.text(180, 30, "한 칸을 한 칸 반으로 배우면", size=14, anchor="middle", bold=True)
    f.text(560, 30, "앞의 오차가 다음 예측에서 바뀌는 배수", size=14, anchor="middle", bold=True)
    x0, y0, sx, sy = 60, 280, 80, 38
    for v in range(7):
        f.line(x0, y0 - sy * v, x0 + 3 * sx, y0 - sy * v, width=1)
        f.text(x0 - 8, y0 - sy * v + 4, str(v), "tick", 12, "end")
    real, wrong = imagine(1, (1, 1, 1))[0], imagine(1, (1, 1, 1), 1.5)[0]
    for k in range(4):
        x = x0 + k * sx
        f.text(x, y0 + 20, str(k), "tick", 12, "middle")
        if k:
            f.line(x, y0 - sy * real[k], x, y0 - sy * wrong[k], "red", 1.5, "3 3")
            f.text(x + (8 if k > 1 else -8), y0 - sy * (real[k] + wrong[k]) / 2 + (5 if k > 1 else -16), f"{wrong[k] - real[k]:g}", "red", 12.5, "start" if k > 1 else "end")
    for cells, colour, cls in ((real, "green", "real"), (wrong, "amber", "wrong")):
        f.path([(x0 + k * sx, y0 - sy * v) for k, v in enumerate(cells)], colour, cls)
        for k, v in enumerate(cells):
            f.dot(x0 + k * sx, y0 - sy * v, f"{colour}-f", 4.5)
    f.text(x0 + 3 * sx - 12, y0 - sy * 5.5 - 8, "예측", "amber", 12.5, "end")
    f.text(x0 + 2 * sx + 14, y0 - sy * 3 + 24, "실제", "green", 12.5)
    f.text(x0 + 1.5 * sx, y0 + 44, "걸음", "text2", 12.5, "middle")
    x0, sx, sy = 420, 50, 150
    for v in (0, .5, 1, 1.5):
        f.line(x0, y0 - sy * v, x0 + 5 * sx, y0 - sy * v, width=1)
        f.text(x0 - 8, y0 - sy * v + 4, f"{v:g}", "tick", 12, "end")
    for k in range(6):
        f.text(x0 + k * sx, y0 + 20, str(k), "tick", 12, "middle")
    for factor, colour in ((1.2, "red"), (1, "amber"), (.5, "green")):
        e = grown(factor)
        f.path([(x0 + k * sx, y0 - sy * v) for k, v in enumerate(e)], colour, f"grow-{factor:g}".replace(".", "-"))
        for k, v in enumerate(e):
            f.dot(x0 + k * sx, y0 - sy * v, f"{colour}-f")
        f.text(x0 + 5 * sx + 10, y0 - sy * e[-1] + 5, f"{factor:g}배: {e[-1]:.2f}", colour, 12.5)
    f.text(x0 + 2.5 * sx, y0 + 44, "걸음", "text2", 12.5, "middle")
    f.save("error")


def mpc():
    f, x0, s = Fig(760, 360), 200, 78
    f.text(20, 28, "로봇이 있는 칸", "text2", 12.5)
    for i in range(7):
        f.text(x0 + i * s, 28, str(i), "amber" if i == 4 else "tick", 13, "middle", i == 4)
        f.line(x0 + i * s, 40, x0 + i * s, 320, "amber" if i == 4 else "line", 1, "5 4" if i == 4 else "")
    cell = 1
    for step in range(4):
        y = 70 + 66 * step
        name = max(CANDIDATES, key=lambda n: imagine(cell, CANDIDATES[n], 1.5)[1])
        cells, total = imagine(cell, CANDIDATES[name], 1.5)
        move = CANDIDATES[name][0]
        f.text(20, y, f"{step}걸음", "text", 13, bold=True)
        f.text(20, y + 20, f"{name}를 고름 (합 {signed(total)})", "text2", 12)
        f.path([(x0 + z * s, y - 9) for z in cells], "amber", f"dream-{step}", "4 4")
        for z in cells[1:]:
            f.dot(x0 + z * s, y - 9, "amber-f", 3.6)
        f.parts.append(f'<circle class="robot" cx="{x0 + cell * s}" cy="{y + 8}" r="8" fill="{c("blue-f")}"/>')
        if move:
            f.arrow(x0 + cell * s + 11, y + 8, x0 + (cell + move) * s - 4, y + 8, "blue", 2.5)
        else:
            f.text(x0 + cell * s + 16, y + 13, "그대로", "blue", 12.5)
        cell += move
    f.dot(28, 341, "amber-f", 4)
    f.text(40, 346, "상상한 자리 (한 칸 반씩)", "amber", 12.5)
    f.dot(300, 341, "blue-f", 7)
    f.text(314, 346, "실제 로봇. 첫 행동만 하고 다시 봅니다", "blue", 12.5)
    f.save("mpc")


def reward():
    f, x0, y0, sx, sy = Fig(760, 340), 90, 160, 72, 32
    for v in range(-4, 4):
        f.line(x0, y0 - sy * v, x0 + 6 * sx, y0 - sy * v, "axis" if v == 0 else "line", 1)
        f.text(x0 - 10, y0 - sy * v + 4, signed(v), "tick", 12, "end")
    f.text(20, 30, "보상", "text2", 12.5)
    for i in range(7):
        f.text(x0 + i * sx, y0 + 4 * sy + 22, str(i), "amber" if i == 4 else "tick", 12, "middle")
    f.text(x0 + 3 * sx, y0 + 4 * sy + 44, "칸 (4가 충전기)", "text2", 12.5, "middle")
    f.path([(x0, y0 + 4 * sy), (x0 + 3 * sx, y0 + sy)], "red", "line-seen")
    f.path([(x0 + 3 * sx, y0 + sy), (x0 + 6 * sx, y0 - 2 * sy)], "red", "line-guess", "6 4")
    f.path([(x0 + i * sx, y0 + sy * abs(i - 4)) for i in range(3, 7)], "green", "truth")
    for i in range(7):
        f.parts.append(f'<circle class="{"seen" if i < 4 else "unseen"}" cx="{x0 + i * sx}" cy="{y0 + sy * abs(i - 4)}" r="5" fill="{c("blue-f" if i < 4 else "bg")}" stroke="{c("blue" if i < 4 else "green")}" stroke-width="2"/>')
    f.text(x0 + 6 * sx + 14, y0 - 2 * sy + 5, "예측 +2", "red", 13, bold=True)
    f.text(x0 + 6 * sx + 14, y0 + 2 * sy + 5, "실제 −2", "green", 13, bold=True)  # noqa: RUF001
    f.text(x0 + sx + 18, y0 + 3 * sy + 14, "기록이 있는 칸", "blue", 12.5)
    f.save("reward")


def two_ways():
    f = Fig(780, 372)
    for x, colour, title in ((20, "amber", "움직일 때마다 계획하기 (PlaNet)"), (400, "green", "상상 속에서 미리 배워 두기 (Dreamer)")):
        f.text(x + 180, 30, title, colour, 14, "middle", True)
    f.line(390, 16, 390, 356)
    f.text(20, 66, "배울 때", "text2", 12.5)
    f.rect(100, 50, 270, 56, "box", "axis", 8)
    f.text(235, 74, "world model을 가르칩니다", "text", 13, "middle")
    f.text(235, 94, "정책은 따로 없습니다", "text2", 12, "middle")
    f.rect(420, 50, 340, 56, "box", "axis", 8)
    f.text(590, 74, "world model을 가르칩니다", "text", 13, "middle")
    f.text(590, 94, "그 안에서 15걸음씩 상상합니다", "text2", 12, "middle")
    f.arrow(590, 108, 590, 128, "green")
    f.rect(420, 130, 340, 44, "box", "green", 8)
    f.text(590, 157, "상상한 점수로 행위자를 가르칩니다", "green", 13, "middle")
    f.line(20, 194, 760, 194, dash="4 4")
    f.text(20, 222, "움직일 때, 행동을 한 번 고르는 데 드는 계산", "text2", 12.5)
    f.text(420, 222, "움직일 때", "text2", 12.5)
    for k in range(10):
        for j in range(12):
            f.rect(100 + 22.5 * j, 236 + 7 * k, 20, 5, "amber-f", rx=1, cls="round")
    f.text(235, 326, "후보 1,000개 × 12걸음 × 10회", "text", 13, "middle")
    f.text(235, 348, "다음 상태를 120,000번 예측", "amber", 13.5, "middle", True)
    f.rect(500, 252, 180, 40, "green-f", rx=6, cls="actor")
    f.text(590, 277, "행위자를 한 번", "ink", 13.5, "middle", True)
    f.text(590, 326, "상상은 배울 때 다 했습니다", "text", 13, "middle")
    f.text(590, 348, "계획은 다시 하지 않습니다", "green", 13.5, "middle", True)
    f.save("two-ways")


def spaces():
    f = Fig(780, 330)
    rows = (("blue", "다음 영상을 그리기", ("Cosmos를 DROID로", "더 가르친 것"), "다음 영상", "후보 80개씩 10회", 240, "4분"),
            ("green", "잠재 벡터만 예측하기", ("V-JEPA 2-AC",), "다음 사진의 잠재 벡터", "후보 800개씩 10회", 16, "16초"))
    for k, (colour, title, model, output, tries, seconds, words) in enumerate(rows):
        y = 20 + 150 * k
        f.text(20, y + 20, title, colour, 14.5, bold=True)
        f.rect(20, y + 34, 120, 50, "box", "axis", 8)
        f.text(80, y + 55, "지금 사진", "text", 12.5, "middle")
        f.text(80, y + 74, "+ 행동 후보", "text", 12.5, "middle")
        f.arrow(144, y + 59, 174, y + 59, colour)
        f.rect(178, y + 34, 168, 50, "box", colour, 8)
        for i, row in enumerate(model):
            f.text(262, y + 64 + (19 * i - 9 if len(model) > 1 else 0), row, colour, 12.5, "middle")
        f.arrow(350, y + 59, 380, y + 59, colour)
        f.rect(384, y + 34, 170, 50, "box", colour, 8)
        f.text(469, y + 64, output, "text", 12.5, "middle")
        f.arrow(558, y + 59, 588, y + 59, colour)
        f.text(596, y + 54, "목표 사진과", "text2", 12.5)
        f.text(596, y + 74, "견줘 점수를 냅니다", "text2", 12.5)
        f.text(20, y + 108, tries, "text2", 12.5)
        f.text(20, y + 126, "행동 하나에 걸린 시간", "text2", 12.5)
        f.rect(178, y + 100, 2.1 * seconds, 20, f"{colour}-f", rx=3, cls="seconds")
        f.text(178 + 2.1 * seconds + 10, y + 115, words, colour, 13, bold=True)
    f.save("spaces")


if __name__ == "__main__":
    for draw in (rail, latent, candidates, cem, error, mpc, reward, two_ways, spaces):
        draw()
    print("nine figures written")
