# English rewrite of the course repository file src/06-urdf/로봇 기초 5일차 28보강 코드/그림_dh_단계.py (instructor figure tool for the session-28 supplement deck, untracked in the course repository, file time 2026-11-22; not in the textbook repository)
"""Figures that follow the myCobot 280 DH table one step at a time in the standard DH order (Rz.Tz.Tx.Rx) (only the nonzero steps, 12 panels).
In each panel: the path so far (gray), this step (a thick line or a turning arrow), and the x (orange) and z (teal) arrows of the current frame.
Output: fig/f23_dh_step_1.png (rows 1-3), fig/f23_dh_step_2.png (rows 4-6)"""
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
plt.rcParams.update({"axes.unicode_minus": False, "font.size": 15})
TEAL, YELLOW, GRAY, TEXT, RED = "#0E6B70", "#B07800", "#56656A", "#1C2629", "#C2413A"
OUT_DIR = Path(__file__).parent / "fig"; OUT_DIR.mkdir(exist_ok=True)
pi = np.pi
DH_TABLE = [(131.22, 0, pi/2, 0), (0, -110.4, 0, -pi/2), (0, -96, 0, 0),
            (63.4, 0, pi/2, -pi/2), (75.05, 0, -pi/2, pi/2), (45.6, 0, 0, 0)]
def Rz(t): c, s = np.cos(t), np.sin(t); return np.array([[c, -s, 0, 0], [s, c, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]])  # noqa: N802
def Rx(t): c, s = np.cos(t), np.sin(t); return np.array([[1, 0, 0, 0], [0, c, -s, 0], [0, s, c, 0], [0, 0, 0, 1]])  # noqa: N802
def Tz(d): M = np.eye(4); M[2, 3] = d; return M  # noqa: N802, N806
def Tx(a): M = np.eye(4); M[0, 3] = a; return M  # noqa: N802, N806
def direction(v):
    """A frame axis direction in words: up/down/forward (+x)/back (-x)/+y/-y (side)"""
    k = int(np.argmax(np.abs(v))); s = np.sign(v[k])
    return [["forward (+x)", "back (−x)"], ["+y", "−y (side)"], ["up", "down"]][k][0 if s > 0 else 1]

# Collect only the nonzero steps: (row, kind, value, matrix)
steps = []
for i, (d, a, al, o) in enumerate(DH_TABLE, 1):
    if o: steps.append((i, "theta", o, Rz(o)))
    if d: steps.append((i, "d", d, Tz(d)))
    if a: steps.append((i, "a", a, Tx(a)))
    if al: steps.append((i, "alpha", al, Rx(al)))

def draw(panels, filename):
    fig = plt.figure(figsize=(18, 7.6))
    A = np.eye(4); path = [A[:3, 3].copy()]  # noqa: N806
    # Accumulate the earlier steps first
    for (_, _, _, M) in steps[:panels[0]]:  # noqa: N806
        A = A @ M; path.append(A[:3, 3].copy())  # noqa: N806
    for n, k in enumerate(panels):
        row, kind, value, M = steps[k]  # noqa: N806
        ax = fig.add_subplot(1, 3, n + 1, projection="3d")
        before = A.copy(); A = A @ M; path.append(A[:3, 3].copy())  # noqa: N806
        P = np.array(path)  # noqa: N806
        zc0 = round(A[2, 3] / 50) * 50
        P = P.copy(); P[:, 2] = np.maximum(P[:, 2], zc0 - 140)    # clip so that nothing sticks out below the panel  # noqa: N806
        ax.plot(P[:-1, 0], P[:-1, 1], P[:-1, 2], "-o", color="#B9C4C6", lw=3, ms=4)          # path so far
        if kind in ("d", "a"):
            ax.plot(P[-2:, 0], P[-2:, 1], P[-2:, 2], "-", color=RED, lw=6)                    # the move of this step
        p = A[:3, 3]; L = 70  # noqa: N806
        for col, color, name, width in [(0, YELLOW, "x", 4), (2, TEAL, "z", 4)]:
            if kind in ("theta", "alpha"):   # the axis before turning, faded
                v0 = before[:3, col]
                ax.quiver(*p, *(v0 * L), color=color, alpha=0.25, lw=3, arrow_length_ratio=0.25)
            v = A[:3, col]
            ax.quiver(*p, *(v * L), color=color, lw=width, arrow_length_ratio=0.25)
            ax.text(*(p + v * L * 1.2), name, color=color, fontsize=17, fontweight="bold")
        xs = A[:3, 0]; zs = A[:3, 2]
        if kind == "theta":
            explanation = f"turn {np.degrees(value):+.0f}° about z\nx: {direction(before[:3,0])} → {direction(xs)}"
        elif kind == "alpha":
            explanation = f"twist {np.degrees(value):+.0f}° about x\nz: {direction(before[:3,2])} → {direction(zs)}"
        elif kind == "d":
            explanation = f"{value:g} mm along z ({direction(zs)})"
        else:
            explanation = f"{value:g} mm along x ({direction(xs)})\n→ really {abs(value):g} {direction(-xs) if value < 0 else direction(xs)}"
        label = {"theta": "offset", "d": "d", "a": "a", "alpha": "α"}[kind]
        q = np.where(np.abs(p) < 0.05, 0.0, p)   # avoid showing -0.0
        ax.set_title(f"[{k + 1}] row {row} {label}\n{explanation}\nposition now ({q[0]:.1f}, {q[1]:.1f}, {q[2]:.1f})", fontsize=19, color=TEXT, loc="left")
        zc = round(p[2] / 50) * 50        # look only near the current height, zoomed in
        ax.set_xlim(-110, 110); ax.set_ylim(-110, 110); ax.set_zlim(zc - 140, zc + 80)
        ax.set_xticks([-100, 0, 100]); ax.set_yticks([-100, 0, 100])
        ax.tick_params(labelsize=10); ax.set_box_aspect((1, 1, 1)); ax.view_init(elev=18, azim=-55)
        ax.set_xlabel("x (forward +)", fontsize=11); ax.set_ylabel("y (side −)", fontsize=11); ax.set_zlabel("z (up +)", fontsize=11)
    fig.text(0.5, 0.005, "orange x = a direction · teal z = d direction (joint axis) · faded = before turning · red = this move · gray = path so far · zoomed to the current height · mm",
             ha="center", fontsize=15, color=GRAY)
    fig.subplots_adjust(left=0.02, right=0.98, top=0.80, bottom=0.07, wspace=0.08)
    fig.savefig(OUT_DIR / filename, dpi=130, facecolor="white"); plt.close(fig)

if __name__ == "__main__":
    print(len(steps), [(s[0], s[1]) for s in steps])
    for n in range(4):
        draw(range(3 * n, 3 * n + 3), f"f23_dh_step_{n + 1}.png")
