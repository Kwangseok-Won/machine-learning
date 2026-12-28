"""The three figures of the lesson pid-control, drawn from numbers (standard library only).

    python check/pid-control-figures.py        writes figures/pid-control/*.svg; check/pid-control.py reads them back

Adapted from the figures min-jerk, ff-track and control-rates of the Robotics Roadmap's lesson pid-control (CC BY-NC-SA 4.0):
the subjects are the lesson's, the numbers are those of the chapter 12 pendulum. Change a figure here, never in the SVG file.
"""
import math
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "figures" / "pid-control"
DARK = {"bg": "#111A21", "box": "#1A2731", "line": "#2C3B47", "axis": "#6B7D8A", "tick": "#A3B2BC", "text2": "#B3C0C9", "text": "#E8EEF2",
        "blue": "#7EBBE0", "amber": "#E2AC63", "green": "#80CDA7", "red": "#E8A0A0"}
J, MGL, DAMPING, KP, KD, GOAL = 0.2515, 4.9295, 0.02, 30, 5.7, math.radians(60)


def c(name: str) -> str:
    return f"var(--lf-{name},{DARK[name]})"


def curve(s: float) -> tuple[float, float, float]:
    """Minimum jerk: share of the way, rate, rate of the rate."""
    s = min(max(s, 0.0), 1.0)
    return 10 * s**3 - 15 * s**4 + 6 * s**5, 30 * s**2 * (1 - s)**2, 60 * s * (1 - s) * (1 - 2 * s)


def track(goal, seconds: float, period: float, speed_term=None, push_term=None) -> list[tuple[float, float, float, float]]:
    """(time, target, angle, torque) every period: PD on the measured angle with gravity, and what the two terms add."""
    angle = speed = old = 0.0
    rows, steps = [], round(period / 0.001)
    for k in range(round(seconds / period)):
        t = k * period
        r = goal(t)
        torque = KP * (r - angle) - KD * (angle - old) / period + MGL * math.sin(r)
        torque += (speed_term(t) if speed_term else 0) + (push_term(t) if push_term else 0)
        rows.append((t, r, angle, torque))
        old = angle
        for _ in range(steps):
            speed += (torque - MGL * math.sin(angle) - DAMPING * speed) / J * 0.001
            angle += speed * 0.001
    return rows


class Fig:
    def __init__(self, width: int, height: int):
        self.size = width, height
        self.parts = [f'<rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="12" fill="{c("bg")}" stroke="{c("line")}"/>']

    def text(self, x, y, words, colour="text", size=13, anchor="start"):
        self.parts.append(f'<text x="{x:g}" y="{y:g}" fill="{c(colour)}" font-size="{size}" text-anchor="{anchor}">{words}</text>')

    def line(self, x1, y1, x2, y2, colour="line", width=1.0, dash=""):
        self.parts.append(f'<line x1="{x1:g}" y1="{y1:g}" x2="{x2:g}" y2="{y2:g}" stroke="{c(colour)}" stroke-width="{width}"{f" stroke-dasharray={chr(34)}{dash}{chr(34)}" if dash else ""}/>')

    def path(self, points, colour, cls, dash="", width=2.2):
        joined = " ".join(f"{x:.1f},{y:.1f}" for x, y in points)
        self.parts.append(f'<polyline class="{cls}" points="{joined}" fill="none" stroke="{c(colour)}" stroke-width="{width}"{f" stroke-dasharray={chr(34)}{dash}{chr(34)}" if dash else ""}/>')

    def dot(self, x, y, colour, r=4):
        self.parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{c(colour)}"/>')

    def axes(self, x0, y0, w, h, xs, ys, x_of, y_of):
        for v, label in ys:
            self.line(x0, y_of(v), x0 + w, y_of(v), "axis" if v == 0 else "line")
            self.text(x0 - 8, y_of(v) + 4, label, "tick", 12, "end")
        for v, label in xs:
            self.line(x_of(v), y0 + h, x_of(v), y0 + h + 4, "axis")
            self.text(x_of(v), y0 + h + 19, label, "tick", 12, "middle")

    def save(self, name):
        w, h = self.size
        head = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" font-family="'IBM Plex Sans KR','Apple SD Gothic Neo','Noto Sans KR',sans-serif">'''
        OUT.mkdir(parents=True, exist_ok=True)
        (OUT / f"{name}.svg").write_text("\n".join([head, *self.parts, "</svg>"]) + "\n", encoding="utf-8")


def targets():
    f = Fig(760, 330)
    times = [(0, "0초"), (0.25, "0.25"), (0.5, "0.5"), (0.75, "0.75"), (1, "1초")]
    for x0, top, title, ys in ((60, 70, "목표 각도 (도)", (0, 20, 40, 60)), (440, 120, "목표의 빠르기 (도/초)", (0, 30, 60, 90))):
        def x_of(v, x0=x0):
            return x0 + 280 * v

        def y_of(v, top=top):
            return 280 - 205 * v / top
        f.text(x0 - 34, 32, title, "text", 13.5)
        f.axes(x0, 75, 280, 205, times, [(v, str(v)) for v in ys], x_of, y_of)
        ts = [i / 100 for i in range(101)]
        if top == 70:
            f.path([(x_of(t), y_of(60 * t)) for t in (0, 1)], "amber", "ramp-angle", "6 4")
            f.path([(x_of(t), y_of(60 * curve(t)[0])) for t in ts], "blue", "jerk-angle")
            for t in (0.25, 0.5):
                f.dot(x_of(t), y_of(60 * curve(t)[0]), "blue")
            f.text(x_of(0.25) + 8, y_of(6.2) + 16, "6.2도", "blue", 12.5)
            f.text(x_of(0.5) + 10, y_of(30) + 14, "30도", "blue", 12.5)
            f.text(x_of(0.2), y_of(29), "경사 목표", "amber", 12.5, "middle")
        else:
            f.path([(x_of(0), y_of(0)), (x_of(0), y_of(60)), (x_of(1), y_of(60)), (x_of(1), y_of(0))], "amber", "ramp-speed", "6 4")
            f.path([(x_of(t), y_of(60 * curve(t)[1])) for t in ts], "blue", "jerk-speed")
            f.dot(x_of(0.5), y_of(112.5), "blue")
            f.text(x_of(0.5), y_of(112.5) - 10, "112.5도/초", "blue", 12.5, "middle")
            f.text(x_of(0.02) + 4, y_of(60) - 8, "60도/초", "amber", 12.5)
            f.text(x_of(0.5), y_of(20), "minimum jerk", "blue", 12.5, "middle")
    f.save("targets")


def tracking():
    f = Fig(760, 380)

    def x_of(v):
        return 66 + 430 * v / 1.6

    def y_of(v):
        return 330 - 270 * v / 65
    f.text(24, 32, "각도 (도)", "text", 13.5)
    f.axes(66, 60, 430, 270, [(v, f"{v:g}초") for v in (0, 0.4, 0.8, 1.2, 1.6)], [(v, str(v)) for v in (0, 20, 40, 60)], x_of, y_of)
    goal = lambda t: GOAL * curve(t)[0]  # noqa: E731
    speed = lambda t: KD * GOAL * curve(t)[1] if t < 1 else 0  # noqa: E731
    push = lambda t: J * GOAL * curve(t)[2] if t < 1 else 0  # noqa: E731
    gravity, plus = track(goal, 1.6, 0.01), track(goal, 1.6, 0.01, speed, push)
    deg = math.degrees
    f.path([(x_of(t), y_of(deg(r))) for t, r, *_ in gravity], "axis", "target", width=7)
    f.path([(x_of(t), y_of(deg(a))) for t, _, a, _ in gravity], "amber", "gravity")
    f.path([(x_of(t), y_of(deg(a))) for t, _, a, _ in plus], "green", "all")
    t, r, a, _ = max(gravity, key=lambda row: abs(row[1] - row[2]))
    f.line(x_of(t), y_of(deg(r)), x_of(t), y_of(deg(a)), "red", 2)
    f.text(x_of(t) + 8, y_of(deg(a)) + 16, f"{deg(r - a):.1f}도 뒤처짐", "red", 12.5)
    for y, colour, first, second in ((92, "tick", "굵은 회색", "움직이는 목표"), (150, "amber", "주황", "중력 토크만 미리 줌"), (208, "green", "초록", "목표의 속도와 가속도에 드는")):
        f.text(520, y, first, colour, 13)
        f.text(520, y + 20, second, "text2", 12.5)
    f.text(520, 246, "토크까지 미리 줌. 가장 크게", "text2", 12.5)
    f.text(520, 264, "벌어진 때가 0.3도입니다", "text2", 12.5)
    f.save("tracking")


def policy_goal(joined: bool):
    def goal(t: float) -> float:
        n, rest = divmod(round(t * 1000) * 30, 1000)
        now, before = GOAL * curve(n / 30)[0], GOAL * curve(max(n - 1, 0) / 30)[0]
        return before + (now - before) * rest / 1000 if joined else now
    return goal


def below_policy():
    f = Fig(760, 430)
    a, b = 0.4, 0.6

    def x_of(t):
        return 66 + 500 * (t - a) / (b - a)

    def y_of(v):
        return 210 - 160 * (v - 15) / 30

    def z_of(v):
        return 390 - 110 * v / 4
    f.text(24, 30, "PID가 받는 목표 (도)", "text", 13.5)
    f.text(24, 256, "PID가 내는 토크 (N·m)", "text", 13.5)
    f.axes(66, 50, 500, 160, [], [(v, str(v)) for v in (15, 25, 35, 45)], x_of, y_of)
    f.axes(66, 280, 500, 110, [(v, f"{v:g}초") for v in (0.4, 0.45, 0.5, 0.55, 0.6)], [(v, str(v)) for v in (0, 2, 4)], x_of, z_of)
    for joined, colour, cls in ((False, "amber", "stairs"), (True, "blue", "lines")):
        rows = [row for row in track(policy_goal(joined), 0.601, 0.001) if a - 1e-9 <= row[0] < b - 1e-9]
        points, torque = [], []
        for t, r, _, u in rows:
            if points and not joined and abs(y_of(math.degrees(r)) - points[-1][1]) > 0.5:
                points.append((x_of(t), points[-1][1]))
                torque.append((x_of(t), torque[-1][1]))
            points.append((x_of(t), y_of(math.degrees(r))))
            torque.append((x_of(t), z_of(u)))
        f.path(points, colour, f"{cls}-target")
        f.path(torque, colour, f"{cls}-torque")
    for y, colour, first, second, third in ((84, "amber", "주황: 계단", "정책이 보낸 목표를", "그대로 붙들고 있음"), (160, "blue", "파랑: 선", "앞의 목표에서 새 목표로", "33ms 동안 이어 감"),
                                            (310, "text", "측정값을 미분한 PD", "계단마다 토크가", "2N·m쯤 뜁니다")):
        f.text(586, y, first, colour, 13)
        f.text(586, y + 20, second, "text2", 12.5)
        f.text(586, y + 38, third, "text2", 12.5)
    f.save("below-policy")


if __name__ == "__main__":
    targets()
    tracking()
    below_policy()
    print("OK: 3 figures")
