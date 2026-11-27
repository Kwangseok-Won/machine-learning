# English rewrite of the course repository file src/06-urdf/로봇 기초 5일차 28보강 코드/그림_dh.py (instructor figure tool for the session-28 supplement deck, untracked in the course repository, file time 2026-11-22; not in the textbook repository)
"""Session-28 DH supplement figures
f9b: the myCobot at 0 degrees read with standard DH (front and side), with row numbers and the direction of each move
f22: the chain of joint origins (3D) when the same table is read with standard DH and with modified DH
"""
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
plt.rcParams.update({"axes.unicode_minus": False, "font.size": 18})
TEAL, YELLOW, GRAY, TEXT, RED = "#0E6B70", "#B07800", "#56656A", "#1C2629", "#C2413A"
OUT_DIR = Path(__file__).parent / "fig"; OUT_DIR.mkdir(exist_ok=True)
pi = np.pi
DH_TABLE = [(131.22, 0, pi/2, 0), (0, -110.4, 0, -pi/2), (0, -96, 0, 0),      # (d, a, alpha, offset), units mm and rad
            (63.4, 0, pi/2, -pi/2), (75.05, 0, -pi/2, pi/2), (45.6, 0, 0, 0)]

def Rz(t): c, s = np.cos(t), np.sin(t); return np.array([[c, -s, 0, 0], [s, c, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]])  # noqa: N802
def Rx(t): c, s = np.cos(t), np.sin(t); return np.array([[1, 0, 0, 0], [0, c, -s, 0], [0, s, c, 0], [0, 0, 0, 1]])  # noqa: N802
def Tz(d): M = np.eye(4); M[2, 3] = d; return M  # noqa: N802, N806
def Tx(a): M = np.eye(4); M[0, 3] = a; return M  # noqa: N802, N806

def chain(convention):
    """Origins after each row, at joint angles 0. Standard: Rz.Tz.Tx.Rx, modified: Rx.Tx.Rz.Tz"""
    A = np.eye(4); points = [A[:3, 3].copy()]  # noqa: N806
    for d, a, al, o in DH_TABLE:
        A = A @ (Rz(o) @ Tz(d) @ Tx(a) @ Rx(al) if convention == "standard" else Rx(al) @ Tx(a) @ Rz(o) @ Tz(d))  # noqa: N806
        points.append(A[:3, 3].copy())
    return np.array(points)

def f9b():
    p = chain("standard")
    fig, (left, right) = plt.subplots(1, 2, figsize=(14, 8.4))
    # Seen from the front (x-z): the move along y ((4) d4) does not show
    left.plot(p[:, 0], p[:, 2], "-o", color=TEAL, lw=4, ms=10)
    left.plot(*p[-1, [0, 2]], "*", ms=26, color=YELLOW)
    for (z0, z1, text) in [(0, 131.22, "(1) d1 = 131.22 up"), (131.22, 241.62, "(2) a2 = −110.4\n→ 110.4 up"),
                           (241.62, 337.62, "(3) a3 = −96\n→ 96 up"), (337.62, 412.67, "(5) d5 = 75.05 up")]:
        left.text(12, (z0 + z1) / 2, text, va="center", fontsize=16, color=TEXT)
    left.text(55, 425, "(6) d6 = 45.6 forward", fontsize=16, color=YELLOW)
    left.text(-150, 330, "(4) is along y:\nnot visible\nfrom the front", fontsize=14, color=GRAY)
    left.set_title("Seen from the front (x-z)", fontsize=19)
    left.set_xlabel("x (mm) · + is forward"); left.set_ylabel("z (mm) · + is up")
    # Seen from the side (y-z)
    right.plot(p[:, 1], p[:, 2], "-o", color=TEAL, lw=4, ms=10)
    right.plot(*p[-1, [1, 2]], "*", ms=26, color=YELLOW)
    right.annotate("(4) d4 = 63.4\ntoward −y", xy=(-32, 337.62), xytext=(-150, 260), fontsize=16, color=YELLOW,
                   arrowprops=dict(arrowstyle="->", color=YELLOW, lw=2))
    right.text(-140, 425, "tip (45.6, −63.4, 412.67)", fontsize=15, color=TEXT)
    right.set_title("Seen from the side (y-z)", fontsize=19)
    right.set_xlabel("y (mm)")
    for ax in (left, right):
        ax.set_xlim(-160, 160); ax.set_ylim(-15, 460); ax.set_aspect("equal"); ax.grid(alpha=0.3)
        for s in ("top", "right"): ax.spines[s].set_visible(False)
    fig.savefig(OUT_DIR / "f9b_mycobot_0deg_rows.png", dpi=150, facecolor="white", bbox_inches="tight"); plt.close(fig)

def f22():
    fig = plt.figure(figsize=(15, 7.4))
    for k, (convention, color) in enumerate([("standard", TEAL), ("modified", RED)]):
        ax = fig.add_subplot(1, 2, k + 1, projection="3d")
        p = chain(convention)
        ax.plot(p[:, 0], p[:, 1], p[:, 2], "-o", color=color, lw=4, ms=8)
        ax.scatter(*p[-1], marker="*", s=500, color=YELLOW, depthshade=False)
        for i, q in enumerate(p[1:], 1):
            ax.text(*q, f" {i}", fontsize=15, color=TEXT)
        xx, yy = np.meshgrid([-200, 100], [-200, 100])
        ax.plot_surface(xx, yy, 0 * xx, alpha=0.12, color=GRAY)      # the floor z = 0
        ax.text(0, 0, 0, " 0 base", fontsize=14, color=GRAY)
        ax.set_xlim(-200, 100); ax.set_ylim(-200, 100); ax.set_zlim(-50, 450)
        ax.set_xticks([-200, -100, 0, 100]); ax.set_yticks([-200, -100, 0, 100]); ax.set_zticks([0, 200, 400])
        ax.tick_params(labelsize=12)
        ax.set_xlabel("x (mm)", labelpad=10); ax.set_ylabel("y (mm)", labelpad=10); ax.set_zlabel("z (mm)", labelpad=10)
        ax.view_init(elev=18, azim=-60); ax.set_box_aspect((1, 1, 1.4))
        end = p[-1]
        ax.set_title(f"Read as {convention} DH\ntip ({end[0]:.1f}, {end[1]:.1f}, {end[2]:.1f})", fontsize=18, color=color)
    fig.text(0.5, 0.02, "number = origin after that row · star = tip · gray plane = floor (z = 0) · same table, different order of multiplication",
             ha="center", fontsize=15, color=GRAY)
    fig.savefig(OUT_DIR / "f22_standard_modified_dh.png", dpi=150, facecolor="white", bbox_inches="tight"); plt.close(fig)

if __name__ == "__main__":
    f9b(); f22()
    for convention in ("standard", "modified"):
        print(convention, np.round(chain(convention), 2).tolist())
