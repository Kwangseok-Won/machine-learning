# English rewrite of the course repository file src/06-urdf/로봇 기초 5일차 28보강 코드/그림_만들기_28.py (instructor figure tool for the session-28 supplement deck, untracked in the course repository, file time 2026-11-22; not in the textbook repository)
"""Session-28 supplement figures: labels for the two robots, spec concepts, holding torque, timeline.

Run: python render_28.py (render PNGs, joint screen coordinates, pts.npy) -> python make_figures_28.py -> fig/f17 to f21
Colors are the same as day 5's make_figures.py (the original deck's colors). This English rewrite drops the Korean font lines.
"""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Circle, FancyArrowPatch, Rectangle
from PIL import Image

# ---- common look ----------------------------------------------------------------
plt.rcParams.update({"axes.unicode_minus": False, "font.size": 20})
TEAL, YELLOW, GRAY, TEXT, LIGHT_TEAL = "#0E6B70", "#B07800", "#56656A", "#1C2629", "#EAF3F2"
RED = "#C2413A"
OUT_DIR = Path(__file__).parent / "fig"
OUT_DIR.mkdir(exist_ok=True)
points = np.load(Path(__file__).parent / "pts.npy", allow_pickle=True).item()   # screen coordinates saved by render.py


def save(fig, name: str) -> None:
    """Save as a PNG on a white background and close."""
    fig.savefig(OUT_DIR / name, dpi=150, facecolor="white", bbox_inches="tight")
    plt.close(fig)
    print("Saved:", name)


def label(ax, point, text, text_pos, color=TEAL):
    """Mark the point (screen coordinates), put a label at text_pos and join the two with a line."""
    ax.plot(*point, "o", ms=11, mfc="white", mec=color, mew=3, zorder=5)
    ax.annotate(text, xy=point, xytext=text_pos, fontsize=17, color=TEXT, ha="center", va="center",
                bbox=dict(boxstyle="round,pad=0.3", fc="white", ec=color, lw=2),
                arrowprops=dict(arrowstyle="-", color=color, lw=2), zorder=6)


# ---- F17 SO-101 joint labels ------------------------------------------------------
def f17():
    """Mark the six joints and the tip frame on the SO-101 render (new calib)."""
    fig, ax = plt.subplots(figsize=(11, 7.4))
    im = np.array(Image.open("so101_render.png")); im[470:560, :200] = 255   # erase the stripes of the far floor on the left
    ax.imshow(im); p = points["so101"]
    label(ax, p["shoulder_pan"], "(1) shoulder_pan\nwaist: turn left/right", (170, 600))
    label(ax, p["shoulder_lift"], "(2) shoulder_lift\nshoulder: raise the arm", (180, 430))
    label(ax, p["elbow_flex"], "(3) elbow_flex\nelbow: bend", (250, 215))
    label(ax, p["wrist_flex"], "(4) wrist_flex\nwrist: bend", (640, 150))
    label(ax, p["wrist_roll"], "(5) wrist_roll\nwrist: roll", (960, 240))
    label(ax, p["gripper"], "(6) gripper\njaw: open and close", (1010, 420), YELLOW)
    label(ax, p["site:gripperframe"], "gripperframe\ntip frame", (880, 640), GRAY)
    ax.set_xlim(90, 1130); ax.set_ylim(720, 110); ax.axis("off")
    save(fig, "f17_so101_labels.png")


# ---- F18 myCobot 280 joint labels -------------------------------------------------
def f18():
    """Mark J1 to J6 and the flange on the myCobot 280 M5 render. The links are painted in alternating colors."""
    fig, ax = plt.subplots(figsize=(11, 7.4))
    ax.imshow(Image.open("mycobot_render.png")); p = points["mycobot"]
    j1 = (p["joint2_to_joint1"][0] + 2, 605)            # the J1 axis is the vertical axis through the base column -> mark it in the middle of the column
    label(ax, j1, "J1 waist\n−168 ~ +168°", (220, 640))
    label(ax, p["joint3_to_joint2"], "J2 shoulder\n−140 ~ +140°", (210, 470))
    label(ax, p["joint4_to_joint3"], "J3 elbow\n−150 ~ +150°", (300, 290))
    label(ax, p["joint5_to_joint4"], "J4 wrist 1\n−150 ~ +150°", (560, 190))
    label(ax, p["joint6_to_joint5"], "J5 wrist 2\n−155 ~ +160°", (870, 170))
    label(ax, p["joint6output_to_joint6"], "J6 wrist 3 (turns the flange)\n−180 ~ +180°", (960, 470))
    ax.set_xlim(90, 1130); ax.set_ylim(760, 120); ax.axis("off")
    save(fig, "f18_mycobot_labels.png")


# ---- F19 spec concepts: working radius, payload, repeatability ------------------------------------
def f19():
    """Three panels: (a) the working radius seen from above, (b) payload and torque, (c) repeatability and accuracy."""
    fig, axs = plt.subplots(1, 3, figsize=(20, 6.6))
    # (a) working radius: the farthest horizontal distance the tip (flange) reaches from the center of the base
    ax = axs[0]
    ax.add_patch(Circle((0, 0), 280, fc=LIGHT_TEAL, ec=TEAL, lw=3))
    ax.add_patch(Circle((0, 0), 45, fc=GRAY, ec=TEXT, lw=2))
    ax.plot([0, 280 * np.cos(0.5)], [0, 280 * np.sin(0.5)], color=TEXT, lw=6, solid_capstyle="round")
    ax.annotate("", xy=(0, -280), xytext=(0, 0), arrowprops=dict(arrowstyle="<->", color=TEAL, lw=2.5))
    ax.text(18, -150, "working\nradius\n280 mm", fontsize=19, color=TEAL, fontweight="bold", va="center")
    ax.text(0, 330, "(a) working radius seen from above", ha="center", fontsize=20, color=TEXT)
    ax.text(0, 0, "base", ha="center", va="center", fontsize=14, color="white")
    ax.set_xlim(-330, 330); ax.set_ylim(-330, 370); ax.set_aspect("equal"); ax.axis("off")
    # (b) payload: the torque tau = m*g*r that an object at the tip puts on the shoulder
    ax = axs[1]
    ax.add_patch(Rectangle((-0.03, -0.30), 0.06, 0.30, fc=GRAY))
    ax.plot([0, 0.28], [0, 0], color=TEXT, lw=8, solid_capstyle="round")
    ax.plot(0, 0, "o", ms=18, mfc="white", mec=TEAL, mew=4)
    ax.add_patch(Rectangle((0.255, -0.09), 0.05, 0.06, fc=YELLOW))
    ax.plot([0.28, 0.28], [0, -0.03], color=TEXT, lw=2)
    ax.annotate("", xy=(0.28, -0.20), xytext=(0.28, -0.10), arrowprops=dict(arrowstyle="-|>", color=RED, lw=3))
    ax.text(0.29, -0.17, "m·g", color=RED, fontsize=19)
    ax.annotate("", xy=(0.28, 0.05), xytext=(0, 0.05), arrowprops=dict(arrowstyle="<->", color=TEAL, lw=2.5))
    ax.text(0.14, 0.075, "r (arm length)", ha="center", color=TEAL, fontsize=18)
    ax.text(-0.045, 0.0, "shoulder axis", ha="right", va="center", fontsize=15, color=TEAL)
    ax.text(0.14, 0.20, "(b) payload and torque", ha="center", fontsize=20, color=TEXT)
    ax.text(0.14, 0.14, "τ = m · g · r", ha="center", fontsize=22, color=RED, fontweight="bold")
    ax.text(0.20, -0.30, "payload 250 g · r 0.28 m\nτ = 0.25 × 9.81 × 0.28\n   = 0.69 N·m (object only)", fontsize=15, color=TEXT)
    ax.set_xlim(-0.16, 0.42); ax.set_ylim(-0.34, 0.24); ax.set_aspect("equal"); ax.axis("off")
    # (c) repeatability and accuracy: where the arm arrived when sent to the same target 10 times
    ax = axs[2]; rng = np.random.default_rng(3)
    for cx, title, center, spread in [(-1.3, "repeatable, not accurate", (0.45, 0.35), 0.06),
                                      (1.3, "both good", (0.0, 0.0), 0.06)]:
        for r_ in (0.9, 0.6, 0.3):
            ax.add_patch(Circle((cx, 0), r_, fc="none", ec=GRAY, lw=1.5))
        ax.plot(cx, 0, "+", ms=22, mew=3, color=TEXT)
        xy = rng.normal(0, spread, (10, 2)) + np.array(center)
        ax.plot(cx + xy[:, 0], xy[:, 1], "o", ms=8, color=TEAL)
        ax.text(cx, -1.25, title, ha="center", va="top", fontsize=16, color=TEXT)
    ax.text(0, 1.25, "(c) sent to the same point 10 times", ha="center", fontsize=20, color=TEXT)
    ax.text(0, -1.85, "+ = target · ● = where it arrived", ha="center", va="center", fontsize=15, color=GRAY)
    ax.set_xlim(-2.4, 2.4); ax.set_ylim(-2.1, 1.5); ax.set_aspect("equal"); ax.axis("off")
    save(fig, "f19_spec_concepts.png")


# ---- F20 the torque the SO-101 shoulder holds -----------------------------------------------------
def f20():
    """Stack, link by link, the torque shoulder_lift holds at old calib 0 degrees (arm stretched out level),
    and compare it with three servo torques (rated@6V, stall@6V, stall@7.4V). The numbers are the output of so101_torque.py."""
    names = ["upper_arm", "lower_arm", "wrist", "gripper", "moving_jaw"]
    masses = [0.103, 0.104, 0.079, 0.087, 0.012]            # kg (MJCF body mass)
    distances = [0.0898, 0.2106, 0.2861, 0.3338, 0.3620]       # m (horizontal distance from the shoulder axis to the center of mass)
    contributions = [m * 9.81 * r for m, r in zip(masses, distances)]
    fig, (top, bottom) = plt.subplots(2, 1, figsize=(12.5, 8.4), gridspec_kw=dict(height_ratios=[1, 1.05]))
    # top: the arm seen from the side, with the centers of mass
    top.plot([0, 0.4067], [0, 0], color=TEXT, lw=7, solid_capstyle="round")
    top.plot(0, 0, "o", ms=22, mfc="white", mec=TEAL, mew=4)
    top.text(0, 0.035, "shoulder axis", ha="center", fontsize=20, color=TEAL)
    for n, m, r in zip(names, masses, distances):
        top.plot(r, 0, "o", ms=8 + 60 * m, color=YELLOW, mec=TEXT)
        top.annotate("", xy=(r, -0.05), xytext=(r, -0.012), arrowprops=dict(arrowstyle="-|>", color=RED, lw=2))
        y_ = -0.075
        top.text(r + (0.014 if n == "moving_jaw" else (-0.006 if n == "gripper" else 0)), y_, f"{m*1000:.0f} g\n{r*100:.0f} cm", ha="center", va="top", fontsize=17, color=TEXT)
    top.plot(0.4067, 0, "*", ms=22, color=TEAL)
    top.text(0.4067, 0.03, "tip 40.7 cm", ha="center", fontsize=18, color=TEAL)
    top.set_xlim(-0.04, 0.45); top.set_ylim(-0.15, 0.09); top.axis("off")
    top.text(0.2, 0.075, "dots = link centers of mass (size = mass) · labels = mass, distance from the axis", ha="center", fontsize=16, color=GRAY)
    # bottom: the stacked bar and the servo torques
    left = 0; bar_colors = ["#8FB9BB", "#5E9A9D", "#2F7C80", TEAL, "#08474A"]
    for n, c, color in zip(names, contributions, bar_colors):
        bottom.barh(0, c, left=left, color=color, edgecolor="white", height=0.5)
        if c > 0.06: bottom.text(left + c / 2, 0, f"{c:.2f}", ha="center", va="center", color="white", fontsize=17)
        left += c
    bottom.text(left + 0.03, 0.0, f"own weight {left:.2f} N·m", va="center", fontsize=19, color=TEXT, fontweight="bold")
    for value, text, color, y in [(0.638, "rated @6V\n0.64", RED, 0.45), (1.619, "stall @6V\n1.62", YELLOW, 0.45),
                                  (1.913, "stall @7.4V\n1.91", GRAY, 0.45)]:
        bottom.axvline(value, color=color, lw=3, ls="--")
        bottom.text(value, y, text, ha="center", va="bottom", fontsize=17, color=color, bbox=dict(fc="white", ec="none", pad=1))
    bottom.set_xlim(0, 2.15); bottom.set_ylim(-0.6, 1.0); bottom.tick_params(labelsize=17); bottom.set_yticks([])
    bottom.set_xlabel("shoulder joint torque (N·m) · bars = m·g·r per link · dashed = servo torque", fontsize=18)
    for s in ("top", "right", "left"): bottom.spines[s].set_visible(False)
    save(fig, "f20_holding_torque.png")


# ---- F21 timeline: cheap arms and robot learning data ------------------------------------------------
def f21():
    """Events by year. Above = arms (hardware), below = data and models."""
    events = [(2020.5, "first myCobot 280\n(Elephant Robotics)", 1, GRAY),
              (2023.3, "2023-04 ALOHA\ntwo-arm leader-follower, <$20k", 1, TEAL),
              (2023.63, "2023-08 BridgeData V2\nWidowX 250, 60,096 trajectories", -1, YELLOW),
              (2024.04, "2024-01 Mobile ALOHA\nwheels + two arms, $32k", 2, TEAL),
              (2024.36, "2024-05 SO-100 repository\n(TheRobotStudio)", -2, TEAL),
              (2025.32, "2025-04 SO-101\nnew leader gear ratios", 1, TEAL),
              (2025.42, "2025-06 SmolVLA 450M\ntrained on community data", -1, YELLOW),
              (2025.45, "2025-06 LeRobot hackathon\nover 2,500 participants", 2, YELLOW)]
    fig, ax = plt.subplots(figsize=(19, 8))
    ax.plot([2020, 2026], [0, 0], color=TEXT, lw=3)
    for year in range(2020, 2027):
        ax.plot(year, 0, "|", ms=18, color=TEXT); ax.text(year, -0.28, str(year), ha="center", va="top", fontsize=16)
    for x, text, y, color in events:
        ax.plot([x, x], [0, y * 0.95], color=color, lw=2)
        ax.plot(x, 0, "o", ms=12, color=color)
        ax.text(x, y * 1.0, text, ha="center", va="bottom" if y > 0 else "top", fontsize=14, color=TEXT,
                bbox=dict(boxstyle="round,pad=0.3", fc="white", ec=color, lw=2))
    ax.text(2020.0, 3.1, "teal = arms (hardware) · yellow = data · models · events · gray = educational product", fontsize=15, color=GRAY)
    ax.set_xlim(2019.8, 2026.4); ax.set_ylim(-2.8, 3.3); ax.axis("off")
    save(fig, "f21_timeline.png")


# ---- official photos: SO-101 follower and leader (Apache-2.0) ---------------------------------------
def official_photos():
    """Shrink the webp files in TheRobotStudio/SO-ARM100 media/ into jpg files for the deck (the content is not changed)."""
    for name in ["SO101_Follower", "SO101_Leader"]:
        im = Image.open(f"/tmp/soarm/media/{name}.webp").convert("RGB")
        im.thumbnail((1200, 900)); im.save(OUT_DIR / f"{name}.jpg", quality=88)
        print("Saved:", name, im.size)


if __name__ == "__main__":
    f17(); f18(); f19(); f20(); f21(); official_photos()
