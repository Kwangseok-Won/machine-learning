"""The twelve figures of the lesson groot, drawn from numbers (standard library only).

    python check/groot-figures.py        writes figures/groot/*.svg; the numbers are explained in check/groot.md

Adapted from the figures of the Robotics Roadmap's lesson groot (CC BY-NC-SA 4.0): the subjects are the lesson's, the
drawings are new. Change a figure here, never in the SVG file. The pen (Fig) is the one of check/pi0-figures.py.
"""
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("pi0_figures", HERE / "pi0-figures.py")
pen = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pen)
pen.OUT = HERE.parent / "figures" / "groot"
Fig, c = pen.Fig, pen.c


def box(f, x, y, w, h, colour, title, *rows, bold=True):
    """A box with a coloured edge, its title and up to three quieter lines, all in the middle."""
    f.rect(x, y, w, h, "box", colour, 8)
    top = y + h / 2 - 9 * len(rows) + 5
    f.text(x + w / 2, top, title, "text" if colour == "axis" else colour, 13.5, "middle", bold)
    for i, row in enumerate(rows):
        f.text(x + w / 2, top + 19 * (i + 1), row, "text2", 12, "middle")


def polygon(f, points, fill, stroke):
    f.parts.append(f'<polygon points="{" ".join(f"{x},{y}" for x, y in points)}" fill="{c(fill)}" stroke="{c(stroke)}" stroke-width="1.5"/>')


def data_pyramid():
    f = Fig(760, 350)
    for top, bottom, colour, title, rows in ((24, 112, "amber", "실제 로봇의 시연", ("GR-1 88시간", "+ 다른 로봇의 공개 데이터")),
                                             (118, 206, "green", "만들어 낸 데이터", ("시뮬레이션 기록 54만 개", "만들어 낸 로봇 영상 827시간")),
                                             (212, 300, "blue", "사람 영상, 인터넷의 사진과 글", ("사람 영상 2,517시간", "인터넷의 사진과 글은 System 2가 미리 배운 것"))):
        half = lambda y: 95 + (y - 24) * .75  # noqa: E731
        polygon(f, [(330 - half(top), top), (330 + half(top), top), (330 + half(bottom), bottom), (330 - half(bottom), bottom)], "box", colour)
        f.text(330, top + 28, title, colour, 14, "middle", True)
        for i, row in enumerate(rows):
            f.text(330, top + 50 + 19 * i, row, "text", 12.5, "middle")
    f.text(690, 40, "실제 로봇에", "amber", 12.5, "middle")
    f.text(690, 57, "가깝습니다", "amber", 12.5, "middle")
    f.arrow(690, 160, 690, 70, "amber")
    f.arrow(690, 170, 690, 262, "blue")
    f.text(690, 284, "많습니다", "blue", 12.5, "middle")
    f.text(330, 328, "한 모델을 세 층 모두로 가르칩니다", "text2", 13, "middle")
    f.save("data-pyramid")


def architecture():
    f = Fig(800, 420)
    f.text(150, 32, "System 2", "blue", 15, "middle", True)
    f.text(560, 32, "System 1", "green", 15, "middle", True)
    box(f, 20, 330, 122, 54, "axis", "사진", "한 장에 토큰 64개")
    box(f, 156, 330, 122, 54, "axis", "지시", "글 토큰")
    f.arrow(81, 328, 81, 292, "blue")
    f.arrow(217, 328, 217, 292, "blue")
    box(f, 20, 130, 258, 160, "blue", "Eagle-2 VLM", "사진 인코더와 언어 모델", "파라미터 13.4억 개", "언어 모델은 12번째 층까지")
    f.arrow(280, 180, 396, 180, "violet", 2.5)
    f.text(338, 150, "φ", "violet", 16, "middle", True)
    f.text(338, 168, "교차 어텐션", "violet", 12, "middle")
    f.rect(398, 130, 322, 90, "box", "green", 8)
    f.text(559, 160, "확산 트랜스포머", "green", 14.5, "middle", True)
    f.text(559, 182, "교차 어텐션과 셀프 어텐션을 번갈아", "text2", 12, "middle")
    f.text(559, 201, "block 16개", "text2", 12, "middle")
    box(f, 398, 256, 132, 44, "amber", "상태 인코더")
    box(f, 546, 256, 174, 44, "amber", "행동 인코더")
    f.arrow(464, 254, 464, 224, "axis")
    f.arrow(633, 254, 633, 224, "axis")
    box(f, 398, 330, 132, 54, "axis", "로봇의 상태 q")
    box(f, 546, 330, 174, 54, "axis", "잡음이 섞인 행동", "16개, 시각 τ")
    f.arrow(464, 328, 464, 304, "axis")
    f.arrow(633, 328, 633, 304, "axis")
    box(f, 470, 52, 178, 44, "amber", "행동 디코더 → 속도")
    f.arrow(559, 128, 559, 100, "axis")
    f.line(650, 74, 760, 74, "green", 2)
    f.line(760, 74, 760, 357, "green", 2)
    f.arrow(760, 357, 724, 357, "green")
    f.text(778, 200, "4번", "green", 13, "middle", True)
    f.text(20, 68, "주황색: 로봇마다 따로", "amber", 12.5)
    f.text(20, 88, "나머지: 모든 로봇이 함께", "text2", 12.5)
    f.save("architecture")


def pixel_shuffle():
    f = Fig(720, 290)
    colours = ["blue", "amber", "green", "violet"]
    f.text(130, 32, "토큰 16개, 하나에 숫자 2개", size=13, anchor="middle")
    for i in range(4):
        for j in range(4):
            k = (i // 2) * 2 + j // 2
            f.rect(30 + 50 * j, 50 + 50 * i, 46, 46, "box", colours[k], 4, cls="small")
            f.text(53 + 50 * j, 78 + 50 * i, "○○", colours[k], 13, "middle")
    f.arrow(246, 150, 312, 150, "axis")
    f.text(279, 136, "2×2씩", "text2", 12, "middle")
    f.text(520, 32, "토큰 4개, 하나에 숫자 8개", size=13, anchor="middle")
    for k in range(4):
        x, y = 334 + 190 * (k % 2), 76 + 86 * (k // 2)
        f.rect(x, y, 180, 60, "box", colours[k], 4, cls="big")
        f.text(x + 90, y + 36, "○○ ○○ ○○ ○○", colours[k], 13, "middle")
    f.text(360, 276, "16 × 2 = 4 × 8 = 32개. 버리는 숫자가 없습니다", "text2", 13, "middle")
    f.save("pixel-shuffle")


def attention_compare():
    f = Fig(780, 380)
    f.text(180, 32, "π0: 층마다 만납니다", "text", 14, "middle", True)
    f.text(100, 58, "PaliGemma", "blue", 13, "middle")
    f.text(270, 58, "action expert", "amber", 13, "middle")
    for i in range(4):
        y = 274 - 66 * i
        f.rect(40, y, 120, 44, "box", "blue", 6)
        f.text(100, y + 27, f"층 {i + 1}", "text", 13, "middle")
        f.rect(210, y, 120, 44, "box", "amber", 6)
        f.text(270, y + 27, f"층 {i + 1}", "text", 13, "middle")
        f.arrow(162, y + 22, 208, y + 22, "violet", 2.5)
    f.text(185, 350, "층의 수가 같아야 합니다", "text2", 12.5, "middle")
    f.line(386, 24, 386, 356, "line", 1.5, "4 4")
    f.text(580, 32, "GR00T N1: 출력 하나를 읽습니다", "text", 14, "middle", True)
    f.text(476, 58, "언어 모델", "blue", 13, "middle")
    f.text(676, 58, "확산 트랜스포머", "green", 13, "middle")
    for i, name in enumerate(("층 1", "...", "층 11", "층 12")):
        y = 274 - 46 * i
        f.rect(416, y, 120, 36, "box", "blue", 6)
        f.text(476, y + 23, name, "text", 13, "middle")
    f.text(476, 112, "φ", "violet", 16, "middle", True)
    f.arrow(476, 134, 476, 118, "violet")
    f.line(488, 106, 566, 106, "violet", 2.5)
    f.line(566, 106, 566, 296, "violet", 2.5)
    for i, cross in enumerate((True, False, True, False)):
        y = 274 - 66 * i
        f.rect(606, y, 140, 44, "box", "green", 6)
        f.text(676, y + 27, "교차 어텐션" if cross else "셀프 어텐션", "violet" if cross else "text", 13, "middle")
        if cross:
            f.arrow(566, y + 22, 604, y + 22, "violet", 2.5)
    f.text(580, 350, "층의 수가 달라도 됩니다", "text2", 12.5, "middle")
    f.save("attention-compare")


def dit_block():
    f = Fig(800, 270)
    f.text(24, 34, "시각 τ", "violet", 14, bold=True)
    f.line(76, 30, 478, 30, "violet", 2)
    for x, name, colour in ((24, "교차 어텐션 block", "violet"), (416, "셀프 어텐션 block", "green")):
        f.rect(x, 84, 360, 146, "none", "line", 10)
        f.text(x + 180, 250, name, "text2", 12.5, "middle")
        box(f, x + 10, 112, 148, 70, "amber", "adaptive layer norm", bold=False)
        box(f, x + 174, 112, 96, 70, colour, "어텐션", "φ를 읽음" if colour == "violet" else "서로 읽음")
        box(f, x + 286, 112, 64, 70, "axis", "MLP")
        f.arrow(x + 159, 147, x + 173, 147)
        f.arrow(x + 271, 147, x + 285, 147)
        f.arrow(x + 62, 30, x + 62, 110, "violet")
        f.text(x + 72, 70, "γ, β", "violet", 13)
    f.arrow(385, 147, 415, 147)
    f.save("dit-block")


def embodiment():
    f = Fig(800, 270)
    for x, w, title, colour in ((20, 130, "로봇의 숫자", "text2"), (172, 116, "자기 인코더", "amber"), (306, 188, "모두 함께", "green"), (512, 116, "자기 디코더", "amber"), (650, 130, "그 로봇의 숫자", "text2")):
        f.text(x + w / 2, 32, title, colour, 13, "middle", True)
    f.rect(306, 50, 188, 180, "box", "green", 8)
    f.text(400, 128, "확산 트랜스포머", "green", 14, "middle", True)
    f.text(400, 150, "길이 4의 토큰만", "text2", 12, "middle")
    f.text(400, 168, "들어오고 나갑니다", "text2", 12, "middle")
    for y, name, n, p in ((56, "SO-101", 6, 28), (152, "두 팔 로봇 (예)", 14, 60)):
        box(f, 20, y, 130, 66, "axis", name, f"{n}개")
        box(f, 172, y, 116, 66, "amber", f"{n} → 4", f"파라미터 {p}개")
        box(f, 512, y, 116, 66, "amber", f"4 → {n}")
        box(f, 650, y, 130, 66, "axis", name, f"{n}개")
        for x1, x2 in ((151, 171), (289, 305), (495, 511), (629, 649)):
            f.arrow(x1, y + 33, x2, y + 33)
    f.save("embodiment")


def chunk_timing():
    f, x0, px = Fig(780, 340), 130, 1.0
    step, think = 1000 / 30, 100.5
    for ms in (0, 200, 400, 600):
        f.line(x0 + ms * px, 40, x0 + ms * px, 290, dash="3 4", width=1)
        f.text(x0 + ms * px, 312, f"{ms}ms", "tick", 12, "middle")
    f.text(20, 26, "30Hz 로봇, 계산은 100.5ms", size=14)
    f.text(20, 74, "8개씩", "green", 14, bold=True)
    for chunk in range(3):
        for k in range(8):
            t = (8 * chunk + k) * step
            if t < 620:
                f.rect(x0 + t * px + 1, 56, step * px - 2, 26, "green-f" if chunk % 2 == 0 else "blue-f", rx=3, cls="run8")
    for chunk in range(2):
        t = (8 * chunk + 4) * step
        f.rect(x0 + t * px, 92, think * px, 22, "box", "amber", 3, cls="think8")
        f.text(x0 + t * px + 50, 107, "계산", "amber", 12, "middle")
    f.text(20, 107, "계산", "amber", 13)
    f.text(x0 + 300, 142, "4개가 남았을 때 시작합니다. 다 쓰기 전에 새 덩어리가 나옵니다", "text2", 12.5, "middle")
    f.text(20, 200, "2개씩", "red", 14, bold=True)
    f.text(20, 233, "계산", "amber", 13)
    for chunk in range(6):
        t = chunk * think
        for k in range(2):
            f.rect(x0 + (t + k * step) * px + 1, 182, step * px - 2, 26, "green-f" if chunk % 2 == 0 else "blue-f", rx=3, cls="run2")
        f.rect(x0 + (t + 2 * step) * px + 1, 182, (think - 2 * step) * px - 2, 26, "none", "red", 3, cls="wait", dash="3 3")
        f.rect(x0 + t * px, 218, think * px - 2, 22, "box", "amber", 3, cls="think2")
        f.text(x0 + t * px + 50, 233, "계산", "amber", 12, "middle")
    f.text(x0 + 300, 268, "점선에서 로봇이 약 34ms씩 기다립니다", "red", 12.5, "middle")
    f.save("chunk-timing")


def latent_action():
    f = Fig(800, 300)
    box(f, 20, 60, 110, 56, "axis", "지금 장면")
    box(f, 20, 150, 110, 56, "axis", "뒤의 장면")
    box(f, 172, 92, 96, 82, "blue", "인코더")
    f.arrow(132, 88, 170, 116)
    f.arrow(132, 178, 170, 150)
    f.arrow(270, 133, 304, 133, "blue")
    f.text(345, 128, "e", "blue", 15, "middle", True)
    f.text(345, 147, "(0.8, 0.3)", "text", 12.5, "middle")
    f.arrow(384, 133, 412, 133, "violet")
    f.rect(414, 62, 150, 142, "box", "violet", 8)
    f.text(489, 84, "codebook", "violet", 13, "middle", True)
    for i, (name, value, d) in enumerate((("c₁", "(1, 0)", "0.13"), ("c₂", "(−1, 0)", "3.33"), ("c₃", "(0, 1)", "1.13"))):
        if i == 0:
            f.rect(422, 94, 134, 30, "none", "amber", 5)
        f.text(432, 114 + 34 * i, name, "amber" if i == 0 else "text2", 12.5)
        f.text(456, 114 + 34 * i, value, "text" if i == 0 else "text2", 12.5)
        f.text(550, 114 + 34 * i, d, "text" if i == 0 else "text2", 12.5, "end")
    f.arrow(566, 110, 610, 122, "amber")
    f.text(590, 100, "c₁", "amber", 13, "middle")
    box(f, 612, 92, 76, 82, "blue", "디코더")
    f.arrow(690, 133, 714, 133, "blue")
    box(f, 716, 105, 70, 56, "axis", "되살린", "뒤의 장면", bold=False)
    f.line(75, 58, 75, 40, "axis", 2)
    f.line(75, 40, 650, 40, "axis", 2)
    f.arrow(650, 40, 650, 90, "axis")
    f.text(360, 32, "지금 장면은 디코더도 봅니다", "text2", 12, "middle")
    f.line(345, 158, 345, 232, "green", 2)
    f.arrow(345, 226, 345, 244, "green")
    f.text(345, 264, "다 배운 뒤: 이 숫자 e가 영상의 정답 행동입니다", "green", 13, "middle", True)
    f.save("latent-action")


def neural_trajectory():
    f = Fig(800, 250)
    f.rect(20, 24, 176, 40, "box", "amber", 8)
    f.text(108, 49, "GR-1의 시연 88시간", "amber", 13, "middle", True)
    f.arrow(198, 44, 316, 80, "amber")
    f.text(300, 48, "영상 모델을 더 가르칩니다", "text2", 12)
    for x, name, colour, rows in ((20, "1. 지시 늘리기", "blue", ("첫 장면에서 물체를 찾고", "할 수 있는 지시를 만듦")), (220, "2. 영상 만들기", "green", ("첫 장면 + 새 지시", "→ 827시간")),
                                  (420, "3. 검사하기", "violet", ("8장을 뽑아 지시대로인지", "아니면 설명을 새로 붙임")), (620, "4. 행동 붙이기", "blue", ("latent action", "IDM의 pseudo-action"))):
        box(f, x, 84, 164, 96, colour, name, *rows)
        if x < 600:
            f.arrow(x + 166, 132, x + 198, 132)
    f.text(400, 220, "사람이 조종하지 않은 일의 영상이 학습 데이터가 됩니다", "text", 13, "middle")
    f.save("neural-trajectory")


def dexmimicgen():
    f = Fig(780, 330)
    for x0, title, shift in ((30, "사람의 시연", 0), (420, "사과가 10cm 오른쪽에 있는 새 장면", 60)):
        f.text(x0 + 160, 32, title, "text", 14, "middle", True)
        f.line(x0, 250, x0 + 330, 250, "axis", 2)
        apple, plate = x0 + 90 + shift, x0 + 270
        if shift:
            f.parts.append(f'<circle cx="{x0 + 90}" cy="238" r="11" fill="none" stroke="{c("axis")}" stroke-width="1.5" stroke-dasharray="3 3"/>')
            f.arrow(x0 + 90, 282, apple, 282, "amber")
            f.text(x0 + 120, 302, "10cm", "amber", 12.5, "middle")
        f.dot(apple, 238, "red", 11)
        f.rect(plate - 34, 242, 68, 7, "blue-f", rx=3)
        f.text(apple, 270, "사과", "text2", 12, "middle")
        f.text(plate, 270, "접시", "text2", 12, "middle")
        f.dot(x0 + 20, 84, "text2", 4)
        f.text(x0 + 20, 70, "손", "text2", 12, "middle")
        f.path([(x0 + 20, 84), (apple - 30, 150)], "tick", "join", "5 4" if shift else "")
        f.path([(apple - 30, 150), (apple, 180), (apple, 222), (apple, 150)], "amber", "grasp")
        f.text(apple + 10, 200, "집는 구간", "amber", 12.5)
        f.path([(apple, 150), (plate, 110)], "tick", "join", "5 4" if shift else "")
        f.path([(plate, 110), (plate, 226)], "green", "place")
        f.text(plate + 8, 140, "놓는", "green", 12.5)
        f.text(plate + 8, 157, "구간", "green", 12.5)
    f.arrow(364, 160, 408, 160)
    f.text(390, 322, "주황색은 그대로 옮기고, 점선은 새로 잇습니다", "text2", 12.5, "middle")
    f.save("dexmimicgen")


def real_results():
    f, base, tall = Fig(640, 320), 260, 2.4
    for v in (0, 20, 40, 60, 80):
        f.line(60, base - v * tall, 610, base - v * tall, dash="3 4", width=1)
        f.text(50, base - v * tall + 4, f"{v}%", "tick", 12, "end")
    for x, title, pair in ((110, "시연의 10%만", (10.2, 42.6)), (370, "시연 전부", (46.4, 76.8))):
        for k, v in enumerate(pair):
            f.rect(x + 100 * k, base - v * tall, 80, v * tall, "axis" if k == 0 else "green-f", rx=3, cls="bar")
            f.text(x + 100 * k + 40, base - v * tall - 8, f"{v}%", "text", 13.5, "middle", True)
            f.text(x + 100 * k + 40, base + 18, ("확산 정책", "GR00T N1")[k], "text2", 12.5, "middle")
        f.text(x + 90, base + 42, title, "text", 13.5, "middle", True)
    f.save("real-results")


def relative_action():
    f = Fig(720, 240)
    for x, words in ((40, "움직임"), (300, "목표 각도로 적으면"), (530, "지금에서의 차이로 적으면")):
        f.text(x, 34, words, "text2", 13)
    for y, a, b in ((56, 30, 32), (136, 50, 52)):
        f.rect(24, y, 672, 62, "box", "line", 8)
        f.text(40, y + 37, f"{a}° → {b}°", "text", 16, bold=True)
        f.text(340, y + 38, f"{b}", "amber", 19, "middle", True)
        f.text(600, y + 38, "+2", "green", 19, "middle", True)
    f.text(340, 224, "서로 다른 숫자", "amber", 12.5, "middle")
    f.text(600, 224, "같은 숫자", "green", 12.5, "middle")
    f.save("relative-action")


if __name__ == "__main__":
    pen.OUT.mkdir(parents=True, exist_ok=True)
    for draw in (data_pyramid, architecture, pixel_shuffle, attention_compare, dit_block, embodiment, chunk_timing, latent_action, neural_trajectory, dexmimicgen, real_results, relative_action):
        draw()
    print("OK: 12 figures")
