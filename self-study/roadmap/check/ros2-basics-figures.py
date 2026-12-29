"""Two figures of the lesson ros2-basics, drawn from numbers (standard library only).

    python check/ros2-basics-figures.py        writes figures/ros2-basics/packets.svg and discovery.svg; check/ros2-basics.py reads them back

Both are our own; ros2-qos-depth is the Robotics Roadmap's figure (CC BY-NC-SA 4.0). Change a figure here, never in the SVG file.
"""
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "figures" / "ros2-basics"
DARK = {"bg": "#111A21", "box": "#1A2731", "line": "#2C3B47", "axis": "#6B7D8A", "tick": "#A3B2BC", "text2": "#B3C0C9", "text": "#E8EEF2",
        "blue": "#7EBBE0", "amber": "#E2AC63", "green": "#80CDA7", "red": "#E8A0A0"}


def c(name: str) -> str:
    return f"var(--lf-{name},{DARK[name]})"


def text(x, y, words, colour="text", size=13, anchor="start") -> str:
    return f'<text x="{x:g}" y="{y:g}" fill="{c(colour)}" font-size="{size}" text-anchor="{anchor}">{words}</text>'


def save(name: str, w: int, h: int, parts: list[str]) -> None:
    head = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" font-family="'IBM Plex Sans KR','Apple SD Gothic Neo','Noto Sans KR',sans-serif">'''
    ground = f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="12" fill="{c("bg")}" stroke="{c("line")}"/>'
    (OUT / f"{name}.svg").write_text("\n".join([head, ground, *parts, "</svg>"]) + "\n", encoding="utf-8")


def packets() -> None:
    parts = [text(30, 34, "그대로 보낸 사진: 921,600바이트", "text", 14), text(30, 56, "패킷 627개로 나뉩니다. 하나가 빠지면 사진 한 장이 사라집니다", "text2"),
             text(490, 34, "JPEG로 누른 사진: 10만 바이트쯤", "text", 14), text(490, 56, "패킷 68개", "text2")]
    for x0, count, columns, lost in ((30, 627, 42, 395), (490, 68, 24, None)):
        for n in range(count):
            missing = n == lost
            parts.append(f'<rect class="packet" x="{x0 + n % columns * 10}" y="{74 + n // columns * 10}" width="8" height="8" rx="1.5" '
                         f'fill="{c("red" if missing else "blue" if count > 100 else "green")}" fill-opacity="{1 if missing else 0.45}"/>')
    x, y = 30 + 395 % 42 * 10, 74 + 395 // 42 * 10
    parts.append(f'<rect x="{x - 4}" y="{y - 4}" width="16" height="16" rx="3" fill="none" stroke="{c("red")}" stroke-width="2"/>')
    save("packets", 760, 248, parts)


def discovery() -> None:
    parts = [f'<defs><marker id="ros2-basics-discovery-a" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">'
             f'<path d="M0,0 L10,5 L0,10 z" fill="{c("amber")}"/></marker></defs>']

    def node(x, y, words, colour="text"):
        parts.append(f'<rect x="{x - 48}" y="{y - 17}" width="96" height="34" rx="8" fill="{c("box")}" stroke="{c(colour)}" stroke-width="1.8"/>')
        parts.append(text(x, y + 5, words, "text", 13, "middle"))

    def arrow(x1, y1, x2, y2):
        parts.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c("amber")}" stroke-width="2" marker-end="url(#ros2-basics-discovery-a)"/>')

    def talk(x1, y1, x2, y2):
        parts.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c("green")}" stroke-width="2.6"/>')

    parts += [text(30, 34, "DDS: 모두에게 한 번에 알립니다", "text", 14), text(400, 34, "Zenoh: 라우터에게 물어봅니다", "text", 14)]
    node(180, 80, "새 노드", "amber")
    for x in (80, 180, 280):
        node(x, 180, f"노드 {'ABC'[(x - 80) // 100]}")
    arrow(150, 98, 92, 161)
    arrow(180, 98, 180, 161)
    arrow(210, 98, 268, 161)
    parts.append(text(30, 226, "multicast가 막힌 곳에서는 아무도 못 듣습니다", "text2"))
    node(470, 80, "새 노드", "amber")
    node(660, 80, "라우터", "blue")
    node(470, 180, "노드 A")
    node(660, 180, "노드 B")
    arrow(520, 74, 609, 74)
    arrow(609, 88, 520, 88)
    talk(470, 98, 470, 162)
    parts.append(text(482, 134, "메시지는 바로", "green", 12))
    parts.append(text(400, 226, "라우터를 먼저 띄워야 서로를 압니다", "text2"))
    save("discovery", 760, 248, parts)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    packets()
    discovery()
