# English rewrite of the course repository file src/06-urdf/개정/그림_만들기2.py (instructor figure tool for the revised deck, commit cf9b115; not in the textbook repository)
"""More figures for the revised day-5 deck: F12 MuJoCo euler step by step, F13 the four joint types.

Run: python make_figures2.py -> fig/f12_mujoco_steps.png, fig/f13_joint_types.png
Colors and fonts are the same as make_figures.py (the original deck's colors).
"""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Arc, FancyArrowPatch, Rectangle
from scipy.spatial.transform import Rotation

# ---- common look (the same settings as make_figures.py) ------------------------------------------
plt.rcParams.update({"axes.unicode_minus": False, "font.size": 20})
TEAL, YELLOW, GRAY, TEXT, LIGHT_TEAL = "#0E6B70", "#B07800", "#56656A", "#1C2629", "#EAF3F2"
RED, GREEN, BLUE = "#C2413A", "#2E8B3A", "#2A62B8"          # frame axes x, y, z
OUT_DIR = Path(__file__).parent / "fig"
OUT_DIR.mkdir(exist_ok=True)


def save(fig, name: str) -> None:
    """Save as a PNG on a white background and close."""
    fig.savefig(OUT_DIR / name, dpi=150, facecolor="white", bbox_inches="tight")
    plt.close(fig)
    print("Saved:", name)


# ---- F12 MuJoCo euler (90, 0, 90) degrees one step at a time about the moving axes -------------------------
def draw_axes(ax, R, title):  # noqa: N803
    """Draw the three columns of the rotation matrix R (the child's x, y, z axes) as thick arrows, and the parent axes faded.

    Args:
        ax: a 3D axes.
        R: a 3x3 rotation matrix. Column k = the direction, in the parent, that the child's k-th axis points to.
        title: the panel title.
    """
    for col, color in zip(np.eye(3), [RED, GREEN, BLUE]):             # faded lines = parent axes
        ax.quiver(0, 0, 0, *col, color=color, alpha=0.18, linewidth=2, arrow_length_ratio=0.08)
    for k, (color, name) in enumerate(zip([RED, GREEN, BLUE], "xyz")):
        v = R[:, k]
        ax.quiver(0, 0, 0, *v, color=color, linewidth=3.5, arrow_length_ratio=0.15)
        ax.text(*(v * 1.22), name, color=color, fontsize=18, fontweight="bold", ha="center", va="center")
    ax.set_xlim(-1, 1); ax.set_ylim(-1, 1); ax.set_zlim(-1, 1)
    ax.set_box_aspect((1, 1, 1)); ax.view_init(elev=22, azim=35)  # the same viewpoint as F1
    ax.set_xticks([]); ax.set_yticks([]); ax.set_zticks([])
    ax.set_title(title, fontsize=17, color=TEXT, pad=4)


Rx = Rotation.from_euler("x", 90, degrees=True).as_matrix()
Ry0 = np.eye(3)                                                  # pitch 0 degrees
Rz = Rotation.from_euler("z", 90, degrees=True).as_matrix()
# Moving axes: each turn about a new axis multiplies on the right -> R = Rx . Ry . Rz
steps = [(np.eye(3), "(1) start: same as the parent"),
         (Rx, "(2) 90° about its own x"),
         (Rx @ Ry0, "(3) 0° about the new y"),
         (Rx @ Ry0 @ Rz, "(4) 90° about the new z")]
assert np.allclose(steps[-1][0], Rotation.from_euler("XYZ", [90, 0, 90], degrees=True).as_matrix())
fig = plt.figure(figsize=(16, 4.6))
for i, (R, title) in enumerate(steps):
    draw_axes(fig.add_subplot(1, 4, i + 1, projection="3d"), R, title)
save(fig, "f12_mujoco_steps.png")
print("MuJoCo result x axis", np.round(steps[-1][0][:, 0], 3) + 0, " z axis", np.round(steps[-1][0][:, 2], 3) + 0)


# ---- F13 the four joint types: how the parent (gray) and the child (teal) move ------------------------
def bar(ax, x, y, w, h, color, text=""):
    """Draw one link as a rectangle. text is the name in the middle."""
    ax.add_patch(Rectangle((x, y), w, h, facecolor=color, edgecolor=TEXT, linewidth=1.5))
    if text:
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=15, color="white")


fig, axes = plt.subplots(1, 4, figsize=(18, 4.4))
for ax in axes:
    ax.set_xlim(-1.3, 1.3); ax.set_ylim(-0.9, 1.5); ax.set_aspect("equal"); ax.axis("off")
    bar(ax, -0.25, -0.85, 0.5, 0.45, GRAY, "parent")             # the same in every panel: the parent link below

# revolute: the child turns about the joint point within limits
ax = axes[0]
for angle, alpha in [(-50, 0.25), (50, 0.25), (15, 1.0)]:            # both ends of the range (faded) and the current pose
    t = np.deg2rad(angle)
    end = np.array([-np.sin(t), np.cos(t)]) * 1.1 + [0, -0.4]
    ax.plot([0, end[0]], [-0.4, end[1]], color=TEAL, linewidth=14, alpha=alpha, solid_capstyle="round")
ax.add_patch(Arc((0, -0.4), 1.6, 1.6, theta1=40, theta2=140, color=YELLOW, linewidth=3))
ax.text(0, 0.55, "lower ~ upper", ha="center", fontsize=20, color=YELLOW)
ax.plot(0, -0.4, "o", color="white", markeredgecolor=TEXT, markersize=14)
ax.set_title("revolute\nlimited turn (rad)", fontsize=24, color=TEXT)

# continuous: turns without end, with no limits (a wheel)
ax = axes[1]
ax.add_patch(plt.Circle((0, 0.3), 0.6, facecolor=LIGHT_TEAL, edgecolor=TEAL, linewidth=6))
ax.plot([0, 0.6], [0.3, 0.3], color=TEAL, linewidth=6)
ax.add_patch(Arc((0, 0.3), 1.6, 1.6, theta1=20, theta2=340, color=YELLOW, linewidth=3))
ax.annotate("", xy=(0.75, 0.04), xytext=(0.79, -0.0),
            arrowprops=dict(arrowstyle="-|>", color=YELLOW, lw=3))
ax.plot([0, 0], [-0.4, 0.3], color=TEXT, linewidth=3)            # shaft
ax.set_title("continuous\nendless turn (rad)", fontsize=24, color=TEXT)

# prismatic: the child slides along the axis
ax = axes[2]
ax.plot([0, 0], [-0.4, 1.45], color=GRAY, linewidth=2, linestyle="--")   # the axis (rail)
for y, alpha in [(-0.3, 0.25), (0.75, 0.25), (0.25, 1.0)]:
    bar(ax, -0.35, y, 0.7, 0.35, TEAL if alpha == 1.0 else "#9CC3C5")
ax.add_patch(FancyArrowPatch((0.6, -0.2), (0.6, 1.1), arrowstyle="<|-|>", mutation_scale=25, color=YELLOW, lw=3))
ax.text(0.75, 0.45, "m", fontsize=22, color=YELLOW)
ax.set_title("prismatic\nslides on axis (m)", fontsize=24, color=TEXT)

# fixed: does not move. Its position and orientation can still be set with origin
ax = axes[3]
bar(ax, -0.15, -0.4, 0.3, 0.9, TEAL)
cam = Rectangle((-0.05, 0.5), 0.5, 0.3, angle=-25, facecolor=YELLOW, edgecolor=TEXT, linewidth=1.5)
ax.add_patch(cam)
ax.text(0.55, 0.95, "camera", fontsize=20, color=YELLOW)
ax.text(0, -0.15, "■", fontsize=18, color="white", ha="center")
ax.text(-0.75, 1.0, "tilted with\norigin rpy", ha="center", fontsize=19, color=GRAY)
ax.set_title("fixed\nno motion", fontsize=24, color=TEXT)
# Frame axes at the bottom left of each panel: x to the right (red), z up (blue), y into the screen (green ⊗)
def frame_axes(ax):
    """Draw the screen frame axes: x to the right, z up, y into the screen (right-hand rule)."""
    o = np.array([-1.0, -0.8])
    ax.annotate("", xy=o + [0.35, 0], xytext=o, arrowprops=dict(arrowstyle="-|>", color=RED, lw=2.5))
    ax.annotate("", xy=o + [0, 0.35], xytext=o, arrowprops=dict(arrowstyle="-|>", color=BLUE, lw=2.5))
    ax.text(*(o + [0.42, -0.05]), "x", color=RED, fontsize=18, fontweight="bold")
    ax.text(*(o + [-0.05, 0.42]), "z", color=BLUE, fontsize=18, fontweight="bold")
    ax.text(*(o + [-0.02, -0.02]), "⊗", color=GREEN, fontsize=20, ha="center", va="center")
    ax.text(*(o + [-0.22, 0.02]), "y", color=GREEN, fontsize=18, fontweight="bold")


for ax in axes:
    frame_axes(ax)
# The axis of each joint
axes[0].text(0.35, -0.75, "axis = y (⊗)", fontsize=17, color=GREEN)
axes[1].text(0.35, -0.75, "axis = y (⊗)", fontsize=17, color=GREEN)
axes[2].text(-0.95, 1.3, "axis = z", fontsize=17, color=BLUE)
axes[3].text(0.35, -0.75, "no axis", fontsize=17, color=GRAY)
save(fig, "f13_joint_types.png")


# ---- F14 inertia: turning the same rod about two axes (twirling vs swinging) -------------------------
from matplotlib.patches import Ellipse  # noqa: E402

fig, (left, right) = plt.subplots(1, 2, figsize=(10, 3.5))
for ax in (left, right):
    ax.set_xlim(-0.32, 0.32); ax.set_ylim(-0.2, 0.2); ax.set_aspect("equal"); ax.axis("off")
    # The upper arm rod: length 0.4 m, radius 0.02 m (the same values as b06), seen from the side (middle = center of mass)
    ax.add_patch(Rectangle((-0.2, -0.02), 0.4, 0.04, facecolor=TEAL, edgecolor=TEXT, lw=1.5))
    ax.add_patch(Ellipse((0.2, 0), 0.016, 0.04, facecolor="#2C8C91", edgecolor=TEXT, lw=1.5))
    ax.plot(0, 0, "o", color="white", markeredgecolor=TEXT, markersize=9)   # center of mass

# Left: twirling about x (along the length). The mass is at most 0.025 m from the axis
left.plot([-0.29, 0.29], [0, 0], color=RED, lw=2.5, ls="--")
left.text(0.295, 0.012, "x", color=RED, fontsize=22, fontweight="bold")
left.add_patch(Arc((-0.24, 0), 0.04, 0.12, theta1=30, theta2=330, color=YELLOW, lw=3))
left.annotate("", xy=(-0.226, -0.05), xytext=(-0.232, -0.055), arrowprops=dict(arrowstyle="-|>", color=YELLOW, lw=3))
left.annotate("within 0.02m of the axis", xy=(0.05, 0.02), xytext=(0.0, 0.12), fontsize=19, color=TEXT,
              ha="center", arrowprops=dict(arrowstyle="->", color=GRAY))
left.text(0, -0.16, "ixx = 0.0001", ha="center", fontsize=22, color=TEAL, fontweight="bold")
left.set_title("twirl about x (long axis)", fontsize=22, color=TEXT)

# Right: swinging about z (perpendicular to the rod, through the center of mass). Both ends are 0.2 m from the axis
# The z axis comes out of the screen (⊙): a view from above
right.plot(0, 0, "o", markersize=26, markerfacecolor="white", markeredgecolor=BLUE, markeredgewidth=2.5)
right.plot(0, 0, "o", markersize=7, color=BLUE)
right.annotate("z axis ⊙ out of the screen", xy=(0, 0.02), xytext=(0, 0.13), fontsize=19, color=BLUE, ha="center",
               arrowprops=dict(arrowstyle="->", color=BLUE))
for end in (0.2, -0.2):
    right.add_patch(Arc((0, 0), 0.4, 0.4, theta1=(-18 if end > 0 else 162), theta2=(18 if end > 0 else 198), color=YELLOW, lw=3))
right.annotate("", xy=(0.19, 0.062), xytext=(0.196, 0.04), arrowprops=dict(arrowstyle="-|>", color=YELLOW, lw=3))
right.annotate("", xy=(-0.19, -0.062), xytext=(-0.196, -0.04), arrowprops=dict(arrowstyle="-|>", color=YELLOW, lw=3))
right.annotate("", xy=(0.2, -0.06), xytext=(0, -0.06), arrowprops=dict(arrowstyle="<->", color=GRAY, lw=1.5))
right.text(0.1, -0.1, "0.2m to the end", ha="center", fontsize=19, color=TEXT)
right.text(0, -0.18, "iyy = izz = 0.00672 (×67)", ha="center", fontsize=22, color=YELLOW, fontweight="bold")
right.set_title("swing about z (across)", fontsize=22, color=TEXT)
save(fig, "f14_inertia_two_axes.png")


# ---- F15 inertia about three axes: read it from the size of the circle the rod end draws ------------------------------------
# Turn the same upper arm rod (along x, length 0.4 m, radius 0.02 m) once about x, y and z each,
# and draw the circle the rod end (the mass) traces. The bigger the circle, the farther the mass must move, so the harder it is to turn.
def rod_3d(ax):
    """The rod lying along the x axis (thick teal line) and its center of mass (white dot)."""
    ax.plot([-0.2, 0.2], [0, 0], [0, 0], color=TEAL, lw=10, solid_capstyle="round", zorder=3)
    ax.scatter([0], [0], [0], s=60, color="white", edgecolor=TEXT, zorder=4)


def circle_3d(ax, center, radius, axis, color):
    """A circle around center in the plane perpendicular to 'axis' (the path of the rod end)."""
    t = np.linspace(0, 2 * np.pi, 200)
    a, b = [k for k in range(3) if k != axis]
    p = np.zeros((3, t.size)); p[:] = np.array(center)[:, None]
    p[a] += radius * np.cos(t); p[b] += radius * np.sin(t)
    ax.plot(*p, color=color, lw=3, zorder=2)


fig = plt.figure(figsize=(18, 5.0))
fig.subplots_adjust(left=0, right=1, top=0.92, bottom=0.12, wspace=0)
panel_info = [(0, "turning about x (ixx)", "circle the rod end draws: radius 0.02m", "easy · ixx = 0.0001", RED),
              (1, "turning about y (iyy)", "circle the rod end draws: radius 0.2m", "hard · iyy = 0.00672 (67 times)", GREEN),
              (2, "turning about z (izz)", "circle the rod end draws: radius 0.2m", "hard · izz = 0.00672 (67 times)", BLUE)]
for i, (axis, title, note, result, color) in enumerate(panel_info):
    ax = fig.add_subplot(1, 3, i + 1, projection="3d")
    rod_3d(ax)
    end = np.zeros(3); end[0] = 0.2                                   # the right end of the rod
    if axis == 0:
        circle_3d(ax, end, 0.02, 0, YELLOW); circle_3d(ax, -end, 0.02, 0, YELLOW)    # the end makes a tiny circle in place
        # direction of turning: an arrow ring around the rod (drawn big enough to see)
        t = np.linspace(0.3, 2 * np.pi - 0.3, 100)
        ax.plot(np.full_like(t, -0.1), 0.05 * np.cos(t), 0.05 * np.sin(t), color=YELLOW, lw=2.5)
        ax.text(-0.1, 0.0, 0.09, "twirls in place", color=YELLOW, fontsize=17, ha="center")
    else:
        circle_3d(ax, np.zeros(3), 0.2, axis, YELLOW)                         # the end draws a big circle around the center of mass
        # the rod partway through the turn, faded: 45, 90, 135 degrees
        a, b = [k for k in range(3) if k != axis]
        for angle in np.deg2rad([45, 90, 135]):
            p = np.zeros((3, 2)); p[a] = [-0.2 * np.cos(angle), 0.2 * np.cos(angle)]; p[b] = [-0.2 * np.sin(angle), 0.2 * np.sin(angle)]
            ax.plot(*p, color=TEAL, lw=8, alpha=0.18, solid_capstyle="round", zorder=2)
    direction = np.zeros(3); direction[axis] = 0.3 if axis != 2 else 0.17                                 # the turning axis (thick dashed)
    ax.plot(*np.c_[-direction, direction], color=color, lw=3, ls="--", zorder=1)
    ax.text(*(direction * 1.12), "xyz"[axis], color=color, fontsize=24, fontweight="bold")
    ax.set_xlim(-0.22, 0.22); ax.set_ylim(-0.22, 0.22); ax.set_zlim(-0.22, 0.22)
    ax.set_box_aspect((1, 1, 1), zoom=1.35); ax.view_init(elev=22, azim=-60)
    ax.set_axis_off()
    ax.set_title(title, fontsize=24, color=TEXT, pad=0)
    ax.text2D(0.5, 0.0, note, transform=ax.transAxes, ha="center", fontsize=18, color=GRAY)
    ax.text2D(0.5, -0.1, result, transform=ax.transAxes, ha="center", fontsize=21,
              color=(TEAL if axis == 0 else YELLOW), fontweight="bold")
save(fig, "f15_inertia_three_axes.png")


# ---- F16 collision touches first: the upper arm and a pillar seen from above ---------------------------------
# Add a pillar (radius 0.03 m, center (0.3, 0.12)) to two_link_arm.urdf with MjSpec, turn the shoulder 0.1 degree at a time
# and find the angle at which MuJoCo first finds a contact (data.ncon > 0). Result: collision 0.025 -> 12.1 degrees, 0.02 -> 12.9 degrees
import mujoco  # noqa: E402
from matplotlib.patches import Circle, Polygon  # noqa: E402

PILLAR = (0.3, 0.12, 0.03)                                             # center x, y, radius (m)


def first_contact(urdf_text: str) -> float:
    """Add the pillar to the URDF, turn the shoulder from 0 degrees in 0.1-degree steps and return the shoulder angle (deg) of the first contact.

    Args:
        urdf_text: the text of two_link_arm.urdf (one with a changed collision radius also works).

    Returns:
        The shoulder angle (deg) at which MuJoCo first reported a contact. nan if nothing touches up to 30 degrees.
    """
    spec = mujoco.MjSpec.from_string(urdf_text)                         # read as an editable blueprint
    spec.worldbody.add_geom(type=mujoco.mjtGeom.mjGEOM_CYLINDER,       # a standing pillar (0.2 m tall)
                            size=[PILLAR[2], 0.1, 0], pos=[PILLAR[0], PILLAR[1], 0.05])
    model = spec.compile()
    data = mujoco.MjData(model)
    for angle in np.arange(0, 30, 0.1):
        data.qpos[:] = [np.deg2rad(angle), 0]                          # turn only the shoulder; the elbow stays at 0 degrees
        mujoco.mj_forward(model, data)                                # positions and contacts (no time passes)
        if data.ncon > 0:                                            # as soon as there is any contact
            return round(float(angle), 1)
    return float("nan")


_candidates = [Path(__file__).parent.parent / "two_link_arm.urdf", Path(__file__).parent.parent / "src" / "two_link_arm.urdf"]
original_text = next(p for p in _candidates if p.exists()).read_text(encoding="utf-8")
angle_original = first_contact(original_text)                                                        # collision 0.025 (line 26)
angle_smaller = first_contact(original_text.replace('radius="0.025" length="0.4"', 'radius="0.02" length="0.4"'))
print(f"First contact: collision 0.025 -> {angle_original} deg, 0.02 -> {angle_smaller} deg")


def upper_arm_from_above(ax, angle_deg: float, radius: float, color, alpha: float, edge: bool = False) -> None:
    """Draw the 0.4 m rod that leaves the shoulder (origin) in the direction angle_deg as a rectangle seen from above.

    Args:
        ax: a 2D axes.
        angle_deg: shoulder angle (deg), counterclockwise from the x axis.
        radius: rod radius (m). From above, the width = 2 x radius.
        color: fill color.
        alpha: the alpha value.
        edge: if True, draw a dark edge.
    """
    t = np.deg2rad(angle_deg)
    forward, side = np.array([np.cos(t), np.sin(t)]), np.array([-np.sin(t), np.cos(t)])   # along the length, across the width
    corners = [side * radius, forward * 0.4 + side * radius, forward * 0.4 - side * radius, -side * radius]
    ax.add_patch(Polygon(corners, closed=True, facecolor=color, alpha=alpha,
                         edgecolor=(color if edge else "none"), lw=2))


fig, axes = plt.subplots(1, 2, figsize=(17, 6.4))
for idx, (ax, (angle, title, note)) in enumerate(zip(axes, [
        (angle_original, f"shoulder {angle_original}°: collision (0.025) touches",
         "MuJoCo reports 1 contact; the visual is still about 5mm away"),
        (angle_smaller, f"collision 0.02 (visual size): touches at {angle_smaller}°",
         f"without the margin it touches {angle_smaller - angle_original:.1f}° later")])):
    thickness = 0.025 if idx == 0 else 0.02                                     # the collision radius in this case
    for panel in ([ax] + ([inset := ax.inset_axes([0.62, 0.03, 0.36, 0.42])])):
        panel.add_patch(Circle(PILLAR[:2], PILLAR[2], facecolor=GRAY, alpha=0.55))       # the obstacle pillar
        upper_arm_from_above(panel, angle, thickness, YELLOW, 0.35, edge=True)                     # collision
        upper_arm_from_above(panel, angle, 0.02, TEAL, 0.85)                                   # visual
    ax.text(PILLAR[0] - 0.06, PILLAR[1] + 0.04, "pillar (radius 0.03m)", fontsize=17, color=GRAY)
    ax.plot(0, 0, "o", color=TEXT, ms=9)
    ax.text(0.005, -0.035, "shoulder axis", fontsize=17, color=TEXT)
    t = np.linspace(0, np.deg2rad(angle), 30)                                     # arc of the shoulder angle
    ax.plot(0.12 * np.cos(t), 0.12 * np.sin(t), color=TEXT, lw=1.5)
    ax.text(0.13, 0.008, f"{angle}°", fontsize=17, color=TEXT)
    # zoom in near the contact = the point 0.03 from the pillar center toward the rod
    inset.set_xlim(0.285, 0.33); inset.set_ylim(0.072, 0.105); inset.set_aspect("equal")
    inset.set_xticks([]); inset.set_yticks([])
    inset.set_title("close-up of the contact", fontsize=15, color=TEXT)
    ax.indicate_inset_zoom(inset, edgecolor=TEXT)
    ax.set_xlim(-0.03, 0.45); ax.set_ylim(-0.1, 0.19); ax.set_aspect("equal")
    ax.set_xlabel("x (m)  · seen from above"); ax.set_ylabel("y (m)")
    ax.set_title(title, fontsize=19, color=TEXT)
    ax.text(0.0, -0.3, note, transform=ax.transAxes, fontsize=17, color=GRAY)
axes[0].legend(handles=[Rectangle((0, 0), 1, 1, facecolor=YELLOW, alpha=0.35, edgecolor=YELLOW),
                        Rectangle((0, 0), 1, 1, facecolor=TEAL, alpha=0.85)],
               labels=["collision", "visual radius 0.02m"], loc="lower left", fontsize=15)
fig.tight_layout()
save(fig, "f16_collision_first.png")
