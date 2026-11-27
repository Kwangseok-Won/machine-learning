# English rewrite of the course repository file src/06-urdf/로봇 기초 5일차 28보강 코드/그림_ik_단계.py (instructor figure tool for the session-28 supplement deck, untracked in the course repository, file time 2026-11-22; not in the textbook repository)
"""Six panels that draw the inverse kinematics of the 3-joint arm (three_joint_arm.urdf.xacro) one step at a time -> fig/f24_ik_step_1.png (1-3), _2.png (4-6)
Target: the farthest point (0.30, 0, 0.05) m of the radius-0.08 circle (step 0 of b22). L1 = 0.20, L2 = 0.18, shoulder height 0.1.
Angles in the vertical-plane panels are 'measured from up (z) toward horizontal' (0 degrees for this arm = standing straight up)."""
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Arc, Circle
plt.rcParams.update({"axes.unicode_minus": False, "font.size": 16})
TEAL, YELLOW, GRAY, TEXT, RED, LIGHT = "#0E6B70", "#B07800", "#56656A", "#1C2629", "#C2413A", "#B9C4C6"
OUT_DIR = Path(__file__).parent / "fig"; OUT_DIR.mkdir(exist_ok=True)
L1, L2, H = 0.20, 0.18, 0.1
target = np.array([0.30, 0.0, 0.05])
horizontal, vertical = np.hypot(target[0], target[1]), target[2] - H
r = np.hypot(horizontal, vertical)
c = (horizontal**2 + vertical**2 - L1**2 - L2**2) / (2 * L1 * L2)
e = np.arccos(np.clip(c, -1, 1))
gamma = np.arctan2(horizontal, vertical)                       # direction of the target, measured from up
beta = np.arctan2(L2 * np.sin(e), L1 + L2 * np.cos(e))
lift = gamma - beta
D = np.degrees
print(f"horizontal {horizontal:.3f} vertical {vertical:.3f} r {r:.4f} cos e {c:.4f} e {D(e):.1f} gamma {D(gamma):.1f} beta {D(beta):.1f} lift {D(lift):.1f} other-solution lift {D(gamma+beta):.1f}")

def direction(theta):                                      # angle theta measured from up -> unit vector in the plane (horizontal, vertical)
    return np.array([np.sin(theta), np.cos(theta)])
def arc(ax, center, radius, theta1, theta2, color, text, text_pos=None):
    """Draw an arc between the angles theta1 -> theta2 measured from up (clockwise)."""
    a, b = sorted([90 - D(theta1), 90 - D(theta2)])
    ax.add_patch(Arc(center, 2 * radius, 2 * radius, theta1=a, theta2=b, color=color, lw=3))
    m = direction((theta1 + theta2) / 2) * radius * 1.35 + center if text_pos is None else text_pos
    ax.text(*m, text, color=color, fontsize=17, fontweight="bold", ha="center", va="center")
def background(ax, title):
    ax.set_title(title, loc="left", fontsize=17, color=TEXT)
    ax.axhline(0, color=LIGHT, lw=1); ax.axvline(0, color=LIGHT, lw=1)
    ax.plot(0, 0, "s", ms=12, color=TEXT)
    ax.plot(horizontal, vertical, "*", ms=22, color=YELLOW)
    ax.set_xlim(-0.08, 0.36); ax.set_ylim(-0.16, 0.25); ax.set_aspect("equal")
    ax.set_xlabel("horizontal = distance from the waist axis (m)", fontsize=13); ax.set_ylabel("vertical = height − 0.1 (m)", fontsize=13)
    ax.tick_params(labelsize=11)
    ax.plot([0, 0], [0, 0.22], ":", color=GRAY); ax.text(0.005, 0.225, "up = 0°", fontsize=12, color=GRAY)

elbow_point = direction(lift) * L1
tip_point = elbow_point + direction(lift + e) * L2

def f1(ax):
    """Seen from above: the waist faces the target."""
    ax.set_title("[1] Waist: turn toward the target\npan = atan2(y, x)\nthis point has y = 0 → pan = 0°", loc="left", fontsize=17, color=TEXT)
    t = np.linspace(0, 2 * np.pi, 200)
    ax.plot(0.22 + 0.08 * np.cos(t), 0.08 * np.sin(t), "--", color=GRAY)
    ax.plot(0, 0, "s", ms=12, color=TEXT); ax.text(-0.02, -0.03, "base", fontsize=12, color=GRAY)
    ax.plot(0.30, 0, "*", ms=22, color=YELLOW); ax.text(0.305, 0.012, "target (0.30, 0)", fontsize=13, color=YELLOW)
    ax.plot([0, 0.30], [0, 0], color=TEAL, lw=4)
    p2 = np.array([0.22, 0.08]); ax.plot(*p2, "o", ms=9, color=RED)
    ax.plot([0, p2[0]], [0, p2[1]], "--", color=RED, lw=2)
    ax.add_patch(Arc((0, 0), 0.16, 0.16, theta1=0, theta2=np.degrees(np.arctan2(0.08, 0.22)), color=RED, lw=3))
    ax.text(0.0, 0.10, f"another example: (0.22, 0.08)\npan = {np.degrees(np.arctan2(0.08, 0.22)):.1f}°", fontsize=13, color=RED)
    ax.set_xlim(-0.05, 0.36); ax.set_ylim(-0.13, 0.15); ax.set_aspect("equal")
    ax.set_xlabel("x (m) · seen from above", fontsize=13); ax.set_ylabel("y (m)", fontsize=13); ax.tick_params(labelsize=11)
def f2(ax):
    background(ax, f"[2] Move to the vertical plane the waist faces\nhorizontal h = √(x²+y²) = {horizontal:.2f}\nvertical v = z − 0.1 = {vertical:.2f}")
    ax.plot([0, horizontal], [0, vertical], "--", color=YELLOW, lw=2.5)
    ax.text(0.12, -0.075, f"r = √(h² + v²) = {r:.3f}", fontsize=14, color=YELLOW)
    ax.text(0.01, 0.02, "shoulder axis", fontsize=13, color=TEXT)
def f3(ax):
    background(ax, f"[3] Elbow e: law of cosines\ncos e = (r² − L1² − L2²) / (2·L1·L2)\n= {c:.3f} → e = {D(e):.1f}°")
    ax.plot([0, horizontal], [0, vertical], "--", color=YELLOW, lw=2)
    ax.plot([0, elbow_point[0]], [0, elbow_point[1]], color=TEAL, lw=5); ax.plot([elbow_point[0], tip_point[0]], [elbow_point[1], tip_point[1]], color=TEAL, lw=5)
    extension = elbow_point + direction(lift) * 0.08
    ax.plot([elbow_point[0], extension[0]], [elbow_point[1], extension[1]], ":", color=RED, lw=2.5)
    arc(ax, elbow_point, 0.045, lift, lift + e, RED, f"e {D(e):.1f}°")
    ax.text(0.03, 0.075, "L1 0.20", fontsize=13, color=TEAL); ax.text(0.25, 0.04, "L2 0.18", fontsize=13, color=TEAL)
    ax.text(0.17, 0.20, "dotted = the upper\narm, extended\ne = bend from it", fontsize=12, color=RED)
def f4(ax):
    background(ax, f"[4] Angle toward the target γ\nγ = atan2(horizontal, vertical) = {D(gamma):.2f}°\nmeasured from up, so horizontal comes first")
    ax.plot([0, horizontal], [0, vertical], "--", color=YELLOW, lw=2.5)
    arc(ax, (0, 0), 0.07, 0, gamma, YELLOW, f"γ {D(gamma):.1f}°", text_pos=(0.10, 0.07))
def f5(ax):
    background(ax, f"[5] Inner angle β (made by the bent elbow)\nβ = atan2(L2·sin e, L1 + L2·cos e)\n= atan2(0.173, 0.250) = {D(beta):.2f}°")
    ax.plot([0, horizontal], [0, vertical], "--", color=YELLOW, lw=2)
    ax.plot([0, elbow_point[0]], [0, elbow_point[1]], color=TEAL, lw=5); ax.plot([elbow_point[0], tip_point[0]], [elbow_point[1], tip_point[1]], color=TEAL, lw=5)
    arc(ax, (0, 0), 0.11, lift, gamma, RED, f"β {D(beta):.1f}°", text_pos=(0.15, 0.025))
def f6(ax):
    background(ax, f"[6] Shoulder lift = γ − β\n= {D(gamma):.2f} − {D(beta):.2f} = {D(lift):.2f}°\nelbow = e = {D(e):.1f}°")
    o_lift = gamma + beta; o_e = -e                         # the other solution (the elbow bent the other way)
    oe = direction(o_lift) * L1; ot = oe + direction(o_lift + o_e) * L2
    ax.plot([0, oe[0], ot[0]], [0, oe[1], ot[1]], "--", color=LIGHT, lw=3)
    ax.text(0.12, 0.20, f"faded = other solution\n(e −{D(e):.1f}°, lift {D(o_lift):.1f}°)\nnp.arccos gives only +", fontsize=12, color=GRAY)
    ax.plot([0, elbow_point[0]], [0, elbow_point[1]], color=TEAL, lw=5); ax.plot([elbow_point[0], tip_point[0]], [elbow_point[1], tip_point[1]], color=TEAL, lw=5)
    arc(ax, (0, 0), 0.07, 0, lift, TEAL, f"lift {D(lift):.1f}°", text_pos=(0.035, 0.11))
    arc(ax, elbow_point, 0.045, lift, lift + e, RED, f"e {D(e):.1f}°")

for number, panels in [(1, [f1, f2, f3]), (2, [f4, f5, f6])]:
    fig, axs = plt.subplots(1, 3, figsize=(19, 7.2))
    for ax, f in zip(axs, panels): f(ax)
    fig.text(0.5, 0.01, "target (0.30, 0, 0.05) m · black square = shoulder axis · star = target · yellow dotted = shoulder→target · teal = arm · angles are measured from up (z) toward horizontal · lengths in m",
             ha="center", fontsize=14, color=GRAY)
    fig.subplots_adjust(left=0.05, right=0.99, top=0.78, bottom=0.12, wspace=0.28)
    fig.savefig(OUT_DIR / f"f24_ik_step_{number}.png", dpi=130, facecolor="white"); plt.close(fig)
