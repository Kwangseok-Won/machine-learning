"""Three figures of the lesson mujoco-sim, drawn from numbers (standard library only).

    python check/mujoco-sim-figures.py        writes three of figures/mujoco-sim/*.svg; check/mujoco-sim.py reads them back

elbow-coupling and position-saturation are the Robotics Roadmap's own figures with other labels (CC BY-NC-SA 4.0); three-clocks is adapted from
its figure timing. The torques come from check/mujoco-sim_runs.txt. Change a figure here, never in the SVG file.
"""
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "figures" / "mujoco-sim"
DARK = {"bg": "#111A21", "box": "#1A2731", "line": "#2C3B47", "axis": "#6B7D8A", "tick": "#A3B2BC", "text2": "#B3C0C9", "text": "#E8EEF2",
        "blue": "#7EBBE0", "amber": "#E2AC63", "green": "#80CDA7", "red": "#E8A0A0"}


def c(name: str) -> str:
    return f"var(--lf-{name},{DARK[name]})"


class Fig:
    def __init__(self, width: int, height: int):
        self.size = width, height
        self.parts = [f'<rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="12" fill="{c("bg")}" stroke="{c("line")}"/>']

    def text(self, x, y, words, colour="text", size=13, anchor="start"):
        self.parts.append(f'<text x="{x:g}" y="{y:g}" fill="{c(colour)}" font-size="{size}" text-anchor="{anchor}">{words}</text>')

    def line(self, x1, y1, x2, y2, colour="line", width=1.0, dash="", head=False):
        more = (f' stroke-dasharray="{dash}"' if dash else "") + (f' marker-end="url(#{head})"' if head else "")
        self.parts.append(f'<line x1="{x1:g}" y1="{y1:g}" x2="{x2:g}" y2="{y2:g}" stroke="{c(colour)}" stroke-width="{width}"{more}/>')

    def raw(self, svg):
        self.parts.append(svg)

    def path(self, points, colour, cls, width=2.0):
        joined = " ".join(f"{x:.1f},{y:.1f}" for x, y in points)
        self.parts.append(f'<polyline class="{cls}" points="{joined}" fill="none" stroke="{c(colour)}" stroke-width="{width}"/>')

    def arrow_head(self, name, colour):
        self.parts.append(f'<defs><marker id="{name}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">'
                          f'<path d="M0,0 L10,5 L0,10 z" fill="{c(colour)}"/></marker></defs>')

    def save(self, name):
        w, h = self.size
        head = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" font-family="'IBM Plex Sans KR','Apple SD Gothic Neo','Noto Sans KR',sans-serif">'''
        (OUT / f"{name}.svg").write_text("\n".join([head, *self.parts, "</svg>"]) + "\n", encoding="utf-8")


def armature():
    runs = (HERE / "mujoco-sim_runs.txt").read_text(encoding="utf-8")
    rows = [json.loads(r) for r in re.findall(r"elbow torque, last 40 steps (\[.*\])", runs)]
    f = Fig(720, 320)
    for (x0, title, under), torque, colour, cls in zip(((70, "armature 0.028 (모델 그대로)", "−0.47N·m로 가만히 버팁니다"), (400, "armature 0", "거의 걸음마다 한계의 끝에서 끝으로 뜁니다")),
                                                       rows, ("green", "red"), ("still", "shaking")):
        y_of = lambda v: 160 - v * 30                                 # noqa: E731
        f.text(x0, 34, title, colour, 14)
        for v, label in ((2.94, "2.94"), (0, "0"), (-2.94, "−2.94")):  # noqa: RUF001
            f.line(x0, y_of(v), x0 + 280, y_of(v), "axis", 1, "" if v == 0 else "4 4")
            f.text(x0 - 6, y_of(v) + 4, label, "tick", 12, "end")
        points = []
        for k, t in enumerate(torque):                                 # held for one step of 5 ms
            points += [(x0 + k * 7, y_of(t)), (x0 + (k + 1) * 7, y_of(t))]
        f.path(points, colour, cls)
        for k in (0, 20, 40):
            f.text(x0 + k * 7, 274, f"{k * 5}ms" if k == 40 else str(k * 5), "tick", 12, "middle")
        f.text(x0, 300, under, "text2", 13)
    f.text(70, 58, "팔꿈치 모터의 토크(N·m)", "text2", 12)
    f.save("armature")


def friction():
    f = Fig(720, 270)
    f.arrow_head("mujoco-sim-friction-a", "amber")
    a = "mujoco-sim-friction-a"
    for x, first, second, third in ((30, "첫째: 미끄러짐", "기본값 1", "condim 3부터 막습니다"), (265, "둘째: 비틀림", "기본값 0.005", "condim 4부터 막습니다"),
                                    (500, "셋째: 구름", "기본값 0.0001", "condim 6이 막습니다")):
        f.text(x, 36, first, "text", 14)
        f.text(x, 206, second, "blue", 13)
        f.text(x, 230, third, "text2", 13)
        f.line(x, 160, x + 190, 160, "axis", 2)
    f.raw(f'<rect x="75" y="104" width="64" height="55" rx="3" fill="{c("box")}" stroke="{c("text")}" stroke-width="2"/>')
    f.line(147, 132, 195, 132, "amber", 2.4, head=a)
    f.raw(f'<rect x="328" y="104" width="64" height="55" rx="3" fill="{c("box")}" stroke="{c("text")}" stroke-width="2"/>')
    f.line(360, 74, 360, 104, "axis", 1.4, "4 3")
    f.raw(f'<path d="M334,88 A26,9 0 1,0 386,84" fill="none" stroke="{c("amber")}" stroke-width="2.4" marker-end="url(#{a})"/>')
    f.raw(f'<circle cx="575" cy="129" r="30" fill="{c("box")}" stroke="{c("text")}" stroke-width="2"/>')
    f.line(575, 129, 575, 101, "text", 2)
    f.raw(f'<path d="M556,91 A42,42 0 0,1 611,107" fill="none" stroke="{c("amber")}" stroke-width="2.4" marker-end="url(#{a})"/>')
    f.line(617, 129, 662, 129, "amber", 2.4, head=a)
    f.save("friction-numbers")


def clocks():
    f = Fig(720, 262)
    x_of = lambda ms: 40 + ms * 6.4                                    # noqa: E731
    f.text(40, 34, "물리 엔진의 한 걸음: 5ms", "text")
    f.line(x_of(0), 60, x_of(100), 60, "line", 1.5)
    for k in range(21):
        f.line(x_of(5 * k), 52, x_of(5 * k), 68, "text", 2)
    f.text(40, 100, "제어: 네 걸음에 한 번, 20ms", "blue")
    f.line(x_of(0), 126, x_of(100), 126, "line", 1.5)
    for k in range(6):
        f.line(x_of(20 * k), 114, x_of(20 * k), 138, "blue", 2.4)
    f.text(40, 170, "사진: 찍을 시각이 지난 첫 걸음", "amber")
    f.line(x_of(0), 200, x_of(100), 200, "line", 1.5)
    for n, taken in enumerate((0, 35, 70, 100)):
        due = n * 100 / 3
        if taken - due > 0.1:
            f.line(x_of(due), 188, x_of(due), 212, "amber", 1.4, "3 3")
        f.raw(f'<rect class="picture" x="{x_of(taken) - 7:.1f}" y="193" width="14" height="14" rx="2" fill="{c("amber")}"/>')
        f.text(x_of(taken), 236, f"{taken}ms" if taken == 100 else str(taken), "tick", 12, "middle")
    f.save("three-clocks")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    armature()
    friction()
    clocks()
