"""Every number of the lesson ros2-basics computed again (standard library only).

    python check/ros2-basics.py      prints what was computed; last line OK, or the values that differ

ROS 2 was not run. What the lesson says about it is in check/ros2-basics.md with the file and the version it was read in.
"""
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from collections import deque
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
CODE, FIGURES = KIT / "code" / "ros2-basics", KIT / "figures" / "ros2-basics"
SVG = "{http://www.w3.org/2000/svg}"
failed: list[str] = []


def expect(what: str, value: float, want: float, tolerance: float = 0.0051) -> None:
    good = abs(value - want) <= tolerance
    print(f"{'ok ' if good else 'BAD'} {what}: {value:.6g} (written {want:g})")
    if not good:
        failed.append(what)


def holds(what: str, condition: bool) -> None:
    print(f"{'ok ' if condition else 'BAD'} {what}")
    if not condition:
        failed.append(what)


print("[programs]")
for name in ("bandwidth", "domain_ports"):
    out = subprocess.run([sys.executable, str(CODE / f"{name}.py")], capture_output=True, text=True, encoding="utf-8")
    holds(f"{name}.py prints {name}.txt", out.stdout == (CODE / f"{name}.txt").read_text(encoding="utf-8"))

print("[bandwidth]")
picture = 640 * 480 * 3
expect("one picture (bytes)", picture, 921600, 0)
expect("in a second (bytes)", picture * 30, 27648000, 0)
expect("  Mbit/s", picture * 30 * 8 / 1e6, 221, 0.5)
expect("Twist (Mbit/s)", 6 * 8 * 20 * 8 / 1e6, 0.008, 0.0005)
holds("a camera carries nearly 30,000 times as much", 27000 < picture * 30 / (48 * 20) < 30000)
expect("pictures a second through 54 Mbit/s", 54e6 / (picture * 8), 7.3, 0.05)
holds("of 30 pictures 23 stay behind", 30 - round(54e6 / (picture * 8)) == 23)
sizes = (100710, 79838, 71962)                         # JPEG 95 of three photos of the course material at 640 x 480, OpenCV 5.1.0
expect("largest JPEG", max(sizes), 101000, 500)
expect("smallest JPEG", min(sizes), 72000, 500)
expect("a ninth of the picture", picture / max(sizes), 9, 0.5)
expect("a thirteenth of the picture", picture / min(sizes), 13, 0.5)
expect("compressed (Mbit/s)", 100000 * 30 * 8 / 1e6, 24, 1e-9)
for size, packets, whole in ((picture, 627, 0.53), (100000, 68, 0.93)):
    count = size // 1472 + (size % 1472 > 0)
    expect("packets", count, packets, 0)
    chance = 1.0
    for _ in range(count):                             # packet by packet, beside the power in the program
        chance *= 0.999
    expect("  share that arrives whole", chance, whole, 0.005)
expect("depth picture (bytes)", 640 * 480 * 2, 614400, 0)
expect("  Mbit/s", 614400 * 30 * 8 / 1e6, 147, 0.5)


print("[queue]")
for depth, low, high in ((10, 300, 334), (1, 0, 34)):  # a run: pictures at n/30 s, the callback takes one every 0.1 s
    queue, taken, n = deque(maxlen=depth), [], 0
    for k in range(200):
        now = k * 100 + 1
        while n * 1000 / 30 <= now:
            queue.append(n * 1000 / 30)
            n += 1
        if queue:
            taken.append(now - queue.popleft())
    holds(f"depth {depth}: the picture is {min(taken[50:]):.0f} to {max(taken[50:]):.0f} ms old", low <= min(taken[50:]) and max(taken[50:]) <= high)
expect("nine pictures (ms)", 9 * 1000 / 30, 300, 1e-9)
expect("way at 0.5 m/s (m)", 0.5 * 0.3, 0.15, 1e-9)

print("[ports]")
expect("first port of domain 1", 7400 + 250, 7650, 0)
expect("process 120 of domain 1 = first port of domain 2", 7650 + 10 + 2 * 120, 7400 + 500, 0)
bad = [d for d in range(233) if any(32768 <= p <= 60999 for p in (7400 + 250 * d, 7401 + 250 * d, 7410 + 250 * d, 7411 + 250 * d))]
holds("domains 102 to 214 meet the temporary ports", (bad[0], bad[-1]) == (102, 214))
expect("processes of domain 101", (32768 - (7400 + 250 * 101 + 10)) // 2, 54, 0)
expect("highest domain", (65535 - 7411) // 250, 232, 0)
holds("domain 100 has room for 120 processes", 7400 + 25000 + 10 + 2 * 119 + 1 < 32768)

print("[figures]")
drawn = [r for r in ET.parse(FIGURES / "packets.svg").getroot().iter(SVG + "rect") if r.get("class") == "packet"]
left = [r for r in drawn if float(r.get("x")) < 480]
holds(f"packets: {len(left)} and {len(drawn) - len(left)} squares", (len(left), len(drawn) - len(left)) == (627, 68))
holds("packets: one is missing", sum("--lf-red" in r.get("fill") for r in drawn) == 1)
ages = [int(t.text) for t in ET.parse(FIGURES / "ros2-qos-depth.svg").getroot().iter(SVG + "text") if re.fullmatch(r"\d+", t.text or "")]
holds("ros2-qos-depth: the ages", ages == [round(n * 1000 / 30) for n in range(9, -1, -1)])

print("\n" + ("OK" if not failed else "differs: " + "; ".join(failed)))
sys.exit(1 if failed else 0)
