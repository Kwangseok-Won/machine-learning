# English rewrite of the course repository file src/06-urdf/개정/그림_만들기.py (instructor figure tool for the revised deck, commit cf9b115; not in the textbook repository)
"""Make the graphs and figures for the revised day-5 deck (every number comes from a real run of the same calculation as the examples).

Run: (where the 06-urdf files are) python make_figures.py  -> fig/*.png
The colors are those of the original deck: teal #0E6B70, yellow #B07800 (highlight), gray #56656A, text #1C2629.
"""
import subprocess
from pathlib import Path

import matplotlib.pyplot as plt
import mujoco
import numpy as np
from matplotlib.patches import Arc, Circle
from scipy.spatial.transform import Rotation, Slerp
from urdf_parser_py.urdf import URDF

from mycobot_urdf import DH_TABLE, dh_row
from urdf_kinematics import urdf_forward_kinematics

# ---- common look -----------------------------------------------------------------------
plt.rcParams.update({"axes.unicode_minus": False, "font.size": 20, "axes.labelsize": 20, "xtick.labelsize": 18, "ytick.labelsize": 18, "legend.fontsize": 18, "axes.edgecolor": "#9AA8A6",
                     "axes.labelcolor": "#1C2629", "xtick.color": "#56656A", "ytick.color": "#56656A",
                     "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
                     "grid.color": "#E3E9E8", "grid.linewidth": 0.8})
TEAL, YELLOW, GRAY, TEXT, LIGHT_TEAL = "#0E6B70", "#B07800", "#56656A", "#1C2629", "#EAF3F2"
RED, GREEN, BLUE = "#C2413A", "#2E8B3A", "#2A62B8"              # frame axes x, y, z (the same convention as the original figures)
HERE = Path(__file__).parent
SOURCE = HERE.parent / "src"                                      # the 06-urdf example files
OUT_DIR = HERE / "fig"
OUT_DIR.mkdir(exist_ok=True)


def save(fig, name: str) -> None:
    fig.savefig(OUT_DIR / name, dpi=150, facecolor="white", bbox_inches="tight")
    plt.close(fig)
    print("Saved:", name)


two_link = (SOURCE / "two_link_arm.urdf").read_text(encoding="utf-8")


# ---- F1 rpy (90, 0, 90) degrees one step at a time about the fixed axes -------------------------------------
def draw_axes(ax, R, title, faded=True):  # noqa: N803
    """The three columns of the rotation matrix R (the child's x, y, z axes) as arrows. The faded lines are the parent axes."""
    if faded:
        for col, color in zip(np.eye(3), [RED, GREEN, BLUE]):
            ax.quiver(0, 0, 0, *col, color=color, alpha=0.18, linewidth=2, arrow_length_ratio=0.08)
    for k, (color, name) in enumerate(zip([RED, GREEN, BLUE], "xyz")):
        v = R[:, k]
        ax.quiver(0, 0, 0, *v, color=color, linewidth=3.5, arrow_length_ratio=0.15)
        ax.text(*(v * 1.22), name, color=color, fontsize=18, fontweight="bold", ha="center", va="center")
    ax.set_xlim(-1, 1); ax.set_ylim(-1, 1); ax.set_zlim(-1, 1)
    ax.set_box_aspect((1, 1, 1)); ax.view_init(elev=22, azim=35)
    ax.set_xticks([]); ax.set_yticks([]); ax.set_zticks([])
    ax.set_title(title, fontsize=17, color=TEXT, pad=4)


fig = plt.figure(figsize=(16, 4.6))
steps = [(np.eye(3), "(1) start: same as the parent"),
         (Rotation.from_euler("x", 90, degrees=True).as_matrix(), "(2) roll 90° about parent x"),
         (Rotation.from_euler("y", 0, degrees=True).as_matrix() @ Rotation.from_euler("x", 90, degrees=True).as_matrix(),
          "(3) pitch 0° about parent y"),
         (Rotation.from_euler("xyz", [90, 0, 90], degrees=True).as_matrix(), "(4) yaw 90° about parent z")]
for i, (R, title) in enumerate(steps):
    draw_axes(fig.add_subplot(1, 4, i + 1, projection="3d"), R, title)
save(fig, "f1_rpy_steps.png")

# ---- F2 cylinder inertia against length ------------------------------------------------------
L = np.linspace(0.02, 0.5, 200)
m, r = 0.5, 0.02
fig, ax = plt.subplots(figsize=(8.4, 4.6))
ax.plot(L, m * (3 * r**2 + L**2) / 12, color=TEAL, linewidth=3, label="swinging (y, z axes)  m(3r²+L²)/12")
ax.plot(L, np.full_like(L, m * r**2 / 2), color=YELLOW, linewidth=3, label="twirling (x, the long axis)  m·r²/2")
ax.plot([0.4], [m * (3 * r**2 + 0.16) / 12], "o", color=TEAL, markersize=10)
ax.annotate("upper_arm (L = 0.4m)\n0.00672 kg·m²", (0.4, 0.00672), xytext=(0.41, 0.0045), fontsize=19,
            arrowprops=dict(arrowstyle="->", color=GRAY))
ax.annotate("0.0001 kg·m²\n(independent\nof length)", (0.4, 0.0001), xytext=(0.3, 0.0012), fontsize=19,
            arrowprops=dict(arrowstyle="->", color=GRAY))
ax.set_xlabel("rod length L (m)   · mass 0.5kg, radius 0.02m")
ax.set_ylabel("inertia (kg·m²)")
ax.legend(frameon=False, loc="upper left", fontsize=19, bbox_to_anchor=(0, 1.02))
save(fig, "f2_inertia_length.png")


# ---- F3 shoulder angle for the three inertial cases (the original slide-22 graph, redrawn) -------------------------
def time_record(text: str, torque: float = 0.2):
    model = mujoco.MjModel.from_xml_string(text)
    data = mujoco.MjData(model)
    data.qfrc_applied[0] = torque
    t, q = [0.0], [np.rad2deg(data.qpos.copy())]
    while data.time < 1.0:
        mujoco.mj_step(model, data)
        t.append(data.time); q.append(np.rad2deg(data.qpos.copy()))
    return np.array(t), np.array(q)


cases = [("correct URDF", two_link, TEAL, "-"),
         ("center-of-mass origin left out", two_link.replace('<origin xyz="0.2 0 0"/>\n      <mass', '<mass'), YELLOW, "-"),
         ("mass in grams (500)", two_link.replace('<mass value="0.5"/>', '<mass value="500"/>'), GRAY, "--")]
fig, ax = plt.subplots(figsize=(10, 5.2))
for name, text, color, style in cases:
    t, q = time_record(text)
    ax.plot(t, q[:, 0], style, color=color, linewidth=3)
    ax.text(1.02, q[-1, 0], f"{name}\nshoulder {q[-1, 0]:.1f}°", color=color, fontsize=19, va="center")
ax.set_xlim(0, 1.0)
ax.set_xlabel("time (s)   · 0.2N·m on the shoulder for 1 second")
ax.set_ylabel("shoulder angle (deg)")
save(fig, "f3_inertial_mistakes.png")

# ---- F4 changing the torque (extra for lab item 2): the angle after 1 second ------------------------------------
torques = np.linspace(0.05, 0.4, 15)
final = np.array([time_record(two_link, torque)[1][-1] for torque in torques])
fig, ax = plt.subplots(figsize=(10, 4.8))
ax.plot(torques, final[:, 0], "o-", color=TEAL, linewidth=3, markersize=7, label="shoulder")
ax.plot(torques, final[:, 1], "s-", color=YELLOW, linewidth=3, markersize=7, label="elbow (no torque, free)")
ax.plot(torques, final[:, 0][np.argmin(abs(torques - 0.2))] / 0.2 * torques, ":", color=GRAY, linewidth=2,
        label="if proportional (the 0.2N·m value scaled)")
for torque, name in [(0.2, "0.2: 97.7°"), (0.4, "0.4: 146.6°")]:
    i = np.argmin(abs(torques - torque))
    ax.annotate(name, (torques[i], final[i, 0]), xytext=(-60, -45), textcoords="offset points", fontsize=19, color=TEAL)
ax.set_xlabel("shoulder torque (N·m)")
ax.set_ylabel("angle after 1 s (deg)")
ax.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=2)
save(fig, "f4_torque_angle.png")

# ---- F5 tf2 buffer: interpolation and extrapolation --------------------------------------------------------
slerp = Slerp([1.0, 2.0], Rotation.from_euler("z", [[0], [90]], degrees=True))
t = np.linspace(1, 2, 101)
angle = slerp(t).as_euler("xyz", degrees=True)[:, 2]
fig, ax = plt.subplots(figsize=(10, 4.6))
ax.axvspan(0.4, 1.0, color="#F6E7C3", alpha=0.7); ax.axvspan(2.0, 2.6, color="#F6E7C3", alpha=0.7)
ax.text(0.7, 20, "past\nextrapolation\nerror", ha="center", fontsize=19, color=YELLOW, fontweight="bold")
ax.text(2.3, 20, "future\nextrapolation\nerror", ha="center", fontsize=19, color=YELLOW, fontweight="bold")
ax.plot(t, angle, color=TEAL, linewidth=3, label="the range answered by interpolation (slerp)")
ax.plot([1, 2], [0, 90], "s", color=TEXT, markersize=12)
ax.text(1.03, -6, "stored: 1 s, 0°", fontsize=19)
ax.text(1.97, 93, "stored: 2 s, 90°", fontsize=19, ha="right")
for sec in [1.25, 1.5, 1.75]:
    value = slerp([sec]).as_euler("xyz", degrees=True)[0, 2]
    ax.plot([sec], [value], "o", color=YELLOW, markersize=11)
    ax.text(sec + 0.04, value - 7, f"{sec} s → {value:.1f}°", ha="left", fontsize=19)
ax.set_xlim(0.4, 2.6); ax.set_ylim(-10, 105)
ax.set_xlabel("time asked (s)")
ax.set_ylabel("waist angle (deg)")
save(fig, "f5_buffer_interpolation.png")

# ---- the 3-joint arm calculation (the same calculation as b22 and lab28, with URDF forward kinematics in place of tf) -------------------------
def trajectory(radius=0.08, *args):
    text = subprocess.run(["xacro", str(SOURCE / "three_joint_arm.urdf.xacro"), *args], capture_output=True, text=True, check=True).stdout
    robot = URDF.from_xml_string(text)
    L1, L2 = robot.joint_map["elbow"].origin.xyz[2], robot.joint_map["tip_joint"].origin.xyz[2]  # noqa: N806

    def inverse_kinematics(target):
        pan = np.arctan2(target[1], target[0])
        horizontal, vertical = np.hypot(target[0], target[1]), target[2] - 0.1
        c = (horizontal**2 + vertical**2 - L1**2 - L2**2) / (2 * L1 * L2)
        elbow = np.arccos(np.clip(c, -1, 1))
        return np.array([pan, np.arctan2(horizontal, vertical) - np.arctan2(L2 * np.sin(elbow), L1 + L2 * np.cos(elbow)), elbow])

    a = np.linspace(0, 2 * np.pi, 73)
    targets = np.column_stack([0.22 + radius * np.cos(a), radius * np.sin(a), np.full_like(a, 0.05)])
    Q = np.array([inverse_kinematics(p) for p in targets])  # noqa: N806
    tips = np.array([urdf_forward_kinematics(robot, dict(zip(["pan", "lift", "elbow"], q)), "tip")[:3, 3] for q in Q])
    return targets, tips, np.rad2deg(Q)


# F6 the result for radius 0.08 (the original slide-60 figure, redrawn): the tip from above and the joint angles
targets, tips, deg = trajectory(0.08)
fig, (a1, a2) = plt.subplots(1, 2, figsize=(14, 4.8), gridspec_kw={"width_ratios": [1, 1.5]})
a1.plot(targets[:, 0], targets[:, 1], "--", color=GRAY, linewidth=2, label="target circle")
a1.plot(tips[:, 0], tips[:, 1], color=TEAL, linewidth=3, label="tip")
a1.plot(0, 0, "s", color=TEXT, markersize=12); a1.text(0.0, 0.02, "base", fontsize=19)
a1.plot(*tips[36, :2], "o", color=YELLOW, markersize=11); a1.text(tips[36, 0] - 0.005, tips[36, 1] - 0.045, "step 36\nclosest", fontsize=19, ha="right", color=YELLOW)
a1.set_aspect("equal"); a1.set_xlim(-0.02, 0.33); a1.set_ylim(-0.12, 0.12)
a1.set_xlabel("x (m)"); a1.set_ylabel("y (m)")
a1.set_title("tip from above (dashed: target)", fontsize=19)
for k, (name, color) in enumerate([("pan (waist)", GRAY), ("lift (shoulder)", TEAL), ("elbow", YELLOW)]):
    a2.plot(deg[:, k], color=color, linewidth=3, label=name)
a2.axvline(36, color=YELLOW, linestyle=":", linewidth=2)
a2.text(38, deg[36, 2] - 12, f"elbow max {deg[:, 2].max():.1f}°", color=YELLOW, fontsize=19)
a2.text(2, deg[:, 0].max() + 4, f"waist {deg[:, 0].min():.1f} ~ {deg[:, 0].max():.1f}°", color=GRAY, fontsize=19)
a2.set_xlabel("step (point number on the circle, 0-72)"); a2.set_ylabel("joint angle (deg)")
a2.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=3)
save(fig, "f6_trajectory_result.png")

# F7 the reach (seen from above) and three radii
fig, ax = plt.subplots(figsize=(8.6, 7.2))
reach = np.sqrt(0.38**2 - 0.05**2)                             # the farthest horizontal distance reachable with a 0.05m height difference
ax.add_patch(Circle((0, 0), reach, facecolor=LIGHT_TEAL, edgecolor=TEAL, linewidth=2))
ax.text(-0.36, 0.33, f"reach: within {reach:.3f}m horizontally", color=TEAL, fontsize=19, fontweight="bold")
for radius, color, style in [(0.08, GRAY, "--"), (0.15, TEAL, "--"), (0.18, YELLOW, "-")]:
    a = np.linspace(0, 2 * np.pi, 200)
    ax.plot(0.22 + radius * np.cos(a), radius * np.sin(a), style, color=color, linewidth=2.5)
    ax.text(*{0.08: (0.22, 0.0), 0.15: (0.22, -0.125), 0.18: (0.22, 0.19)}[radius], f"r={radius}", color=color, fontsize=19, fontweight="bold", ha={0.08: "center", 0.15: "center", 0.18: "center"}[radius], va="center")
targets, tips, _ = trajectory(0.18)
outside = np.linalg.norm(tips - targets, axis=1) > 1e-3
ax.plot(targets[outside, 0], targets[outside, 1], "x", color=YELLOW, markersize=10, mew=2.5, label=f"{outside.sum()} targets out of reach")
ax.plot(tips[:, 0], tips[:, 1], color=TEXT, linewidth=1.5, label="actual tip for r=0.18")
ax.plot(0, 0, "s", color=TEXT, markersize=12)
ax.set_aspect("equal"); ax.set_xlim(-0.4, 0.45); ax.set_ylim(-0.4, 0.4)
ax.set_xlabel("x (m)"); ax.set_ylabel("y (m)")
ax.legend(frameon=False, fontsize=19, loc="lower left")
save(fig, "f7_reach.png")

# F8 radius 0.18: joint angles and limits
_, _, deg = trajectory(0.18)
fig, ax = plt.subplots(figsize=(11, 4.6))
ax.plot(deg[:, 1], color=TEAL, linewidth=3, label="lift (shoulder)")
ax.plot(deg[:, 2], color=YELLOW, linewidth=3, label="elbow")
ax.axhline(90, color=TEAL, linestyle=":", linewidth=2); ax.text(73, 90, " shoulder limit 90°", color=TEAL, va="center", fontsize=19)
ax.axhline(np.rad2deg(2.6), color=YELLOW, linestyle=":", linewidth=2); ax.text(73, np.rad2deg(2.6), " elbow limit 149°", color=YELLOW, va="center", fontsize=19)
ax.fill_between(range(73), 90, deg[:, 1], where=deg[:, 1] > 90, color=TEAL, alpha=0.25)
ax.fill_between(range(73), np.rad2deg(2.6), deg[:, 2], where=deg[:, 2] > np.rad2deg(2.6), color=YELLOW, alpha=0.25)
ax.text(1, 5, f"shoulder max {deg[:, 1].max():.1f}° · elbow max {deg[:, 2].max():.1f}°, min {deg[:, 2].min():.1f}° (straight)",
        fontsize=19, color=TEXT)
ax.set_xlim(0, 72); ax.set_xlabel("step (point number on the circle)"); ax.set_ylabel("joint angle (deg)")
ax.legend(frameon=False, fontsize=19, loc="upper left", bbox_to_anchor=(0.0, 0.9))
save(fig, "f8_over_limit.png")

# ---- F9 the myCobot at 0 degrees: joint origins (computed with DH) ----------------------------------------
T = np.eye(4)
points = [T[:3, 3].copy()]
for d, a, alpha, offset in DH_TABLE:
    T = T @ dh_row(offset, d / 1000, a / 1000, alpha)
    points.append(T[:3, 3].copy())
points = np.array(points) * 1000                                    # mm
fig, (a1, a2) = plt.subplots(1, 2, figsize=(12, 6.6))
for ax, i, name in [(a1, 0, "x"), (a2, 1, "y")]:
    ax.plot(points[:, i], points[:, 2], "o-", color=TEAL, linewidth=3, markersize=9)
    ax.plot(points[-1, i], points[-1, 2], "*", color=YELLOW, markersize=22)
    ax.set_aspect("equal"); ax.set_xlabel(f"{name} (mm)"); ax.set_ylabel("z (mm)")
    ax.set_xlim(-160, 160); ax.set_ylim(-10, 450)
# Mark the length of each segment: up 131.22 -> 110.4 -> 96, sideways 63.4, up 75.05, forward 45.6
for (z0, z1, text) in [(0, 131.22, "d1 = 131.22"), (131.22, 241.62, "|a2| = 110.4"), (241.62, 337.62, "|a3| = 96"),
                       (337.62, 412.67, "d5 = 75.05")]:
    a1.text(8, (z0 + z1) / 2, text, fontsize=19, va="center", color=TEXT)
a1.text(5, 425, "d6 = 45.6 ahead", fontsize=19, color=YELLOW)
a2.text(-150, 350, "d4 = 63.4\n(sideways)", fontsize=19, color=YELLOW)
a1.set_title(f"front view (x-z): tip z = {points[-1, 2]:.2f}mm", fontsize=19)
a2.set_title(f"side view (y-z): tip y = {points[-1, 1]:.1f}mm", fontsize=19)
save(fig, "f9_mycobot_0deg.png")
print("F9 points (mm):", np.round(points, 2).tolist())

# ---- F10 the 2-link inverse kinematics figure (the vertical plane of the 3-joint arm) ---------------------------------------
L1, L2 = 0.20, 0.18
horizontal, vertical = 0.30, 0.05 - 0.1
c = (horizontal**2 + vertical**2 - L1**2 - L2**2) / (2 * L1 * L2)
e = np.arccos(c)
lift = np.arctan2(horizontal, vertical) - np.arctan2(L2 * np.sin(e), L1 + L2 * np.cos(e))
elbow_point = np.array([L1 * np.sin(lift), L1 * np.cos(lift)])
tip_point = elbow_point + L2 * np.array([np.sin(lift + e), np.cos(lift + e)])
fig, ax = plt.subplots(figsize=(8.4, 6.4))
ax.plot([0, 0], [0, 0.28], ":", color=GRAY); ax.text(0.005, 0.27, "up (z) = 0°", color=GRAY, fontsize=19)
ax.plot([0, elbow_point[0], tip_point[0]], [0, elbow_point[1], tip_point[1]], "o-", color=TEAL, linewidth=5, markersize=12)
ax.plot([0, tip_point[0]], [0, tip_point[1]], "--", color=YELLOW, linewidth=2)
ax.text(0.075, 0.0, "L1 = 0.20", color=TEAL, fontsize=19, fontweight="bold")
ax.text(*((elbow_point + tip_point) / 2 + [0.01, 0.01]), "L2 = 0.18", color=TEAL, fontsize=19, fontweight="bold")
ax.text(0.02, -0.085, "distance² = horiz.² + vert.²", color=YELLOW, fontsize=19)
ax.add_patch(Arc((0, 0), 0.12, 0.12, theta1=90 - np.rad2deg(lift), theta2=90, color=TEXT, linewidth=2))
ax.text(0.03, 0.115, f"lift {np.rad2deg(lift):.1f}°", fontsize=19)
ax.text(elbow_point[0] + 0.01, elbow_point[1] + 0.015, f"elbow {np.rad2deg(e):.1f}°", fontsize=19)
ax.plot(*tip_point, "*", color=YELLOW, markersize=22)
ax.text(tip_point[0] + 0.01, tip_point[1] + 0.03, f"target\n({horizontal}, {vertical:+.2f})", fontsize=19, color=YELLOW)
ax.plot(0, 0, "s", color=TEXT, markersize=12); ax.text(-0.115, 0.02, "shoulder\naxis at\n0.1m high", fontsize=19)
ax.set_aspect("equal"); ax.set_xlim(-0.12, 0.4); ax.set_ylim(-0.1, 0.3)
ax.set_xlabel("horizontal = distance from the waist axis (m)"); ax.set_ylabel("vertical = height − 0.1 (m)")
save(fig, "f10_ik_geometry.png")
print(f"F10 check: lift {np.rad2deg(lift):.2f}, elbow {np.rad2deg(e):.2f}, tip {np.round(tip_point, 4)}")

# ---- F11 tf frames (the original slide-48 figure redrawn with larger text): example arm at (30, 45, 60, 0, 45, 0) degrees ---------
from arm_tools import forward_kinematics  # noqa: E402
frames = forward_kinematics(np.deg2rad([30, 45, 60, 0, 45, 0]))             # link1..link6, tip (the same values as tf2, 4.4e-16 in b13)
names = ["base_link"] + [f"link{i}" for i in range(1, 7)] + ["tip"]
matrices = [np.eye(4)] + frames
fig = plt.figure(figsize=(9, 7.4))
ax = fig.add_subplot(projection="3d")
origins = np.array([T[:3, 3] for T in matrices])
ax.plot(*origins.T, "-", color="#B9C4C2", linewidth=6)
for name, T in zip(names, matrices):
    for k, color in enumerate([RED, GREEN, BLUE]):
        ax.plot(*zip(T[:3, 3], T[:3, 3] + 0.06 * T[:3, k]), color=color, linewidth=2.5)
for name, label_offset in [("base_link", [0.03, -0.05, 0.0]), ("link1", [0.02, -0.06, 0.02]), ("link2", [-0.09, 0.0, 0.02]),
                           ("link3", [0.0, 0.02, 0.04]), ("tip", [0.03, 0.02, -0.03])]:
    ax.text(*(matrices[names.index(name)][:3, 3] + label_offset), name, fontsize=19, color=TEXT)
ax.set_xlim(-0.1, 0.5); ax.set_ylim(-0.1, 0.5); ax.set_zlim(0, 0.6)
ax.set_box_aspect((1, 1, 1)); ax.view_init(elev=20, azim=-60)
ax.set_xlabel("x (m)"); ax.set_ylabel("y (m)"); ax.set_zlabel("z (m)")
save(fig, "f11_tf_frames.png")
