# English rewrite of the course repository file src/14-navigation/추가/그림_만들기.py (instructor figure tool for the day-5 deck, commit 5a0a40f; not in the textbook repository)
"""Recompute and draw the three new figures used in the day-5 deck (the ones the original deck labels 'newly drawn figure').

Run it from the chapter folder with uv run python extra\\make_figures.py. The figures are written into the chapter folder.
    wheel_pairs.png : trajectories of b01's five wheel pairs, each held for 2 s (session 21)
    progress.png    : the barely creeping robot of b12 and the progress checker (session 24)
    blocked.png     : the run of b15 in which every way is blocked (session 25)
"""
# The figures of this English rewrite have no Korean text, so the font lines (import platform and font.family) are dropped.
import sys
from pathlib import Path

# Import the chapter folder's modules (motion_tools.py and others), and save the figures into the chapter folder too
CHAPTER_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(1, str(CHAPTER_DIR))

import matplotlib
matplotlib.use("Agg")                         # draw into files only, without a display
import matplotlib.pyplot as plt
import numpy as np

from checker_tools import ProgressChecker
from drive_scene import make_scene
from map_tools import MAP_ORIGIN, MAP_SIZE, RESOLUTION, build_occupancy_grid
from motion_tools import unicycle_step, velocity_from_wheels
from nav_lab import ObstacleLayer, navigate_to_goal

plt.rcParams["axes.unicode_minus"] = False


def plot_wheel_pairs() -> None:
    """For each pair of wheel angular velocities find (v, ω) and draw the path of the body center while the pair is held for 2 s."""
    pairs = [(6, 6), (4, 8), (8, 4), (-4, 4), (0, 6)]
    colors = ["#1F2A2C", "#0E6B70", "#B07800", "#7B4FA0", "#9AA5A8"]
    fig, ax = plt.subplots(figsize=(6.4, 5.2))
    print("pair | left, right | (x, y) after 2 s, heading")
    for number, ((left, right), color) in enumerate(zip(pairs, colors), start=1):
        v, omega = velocity_from_wheels(left, right)
        pose, trajectory = np.zeros(3), [np.zeros(3)]
        for _ in range(200):                       # 200 steps of 0.01 s = 2 s
            pose = unicycle_step(pose, v, omega, 0.01)
            trajectory.append(pose)
        trajectory = np.array(trajectory)
        x, y, theta = np.round(trajectory[-1], 3) + 0.0
        print(f"{number} | {left}, {right} | ({x:.3f}, {y:.3f}), {np.rad2deg(theta):.1f} deg")
        ax.plot(trajectory[:, 0], trajectory[:, 1], color=color, lw=2.4, label=f"{number}: left {left}, right {right} rad/s")
        ax.annotate("", xy=trajectory[-1, :2] + 0.06 * np.array([np.cos(theta), np.sin(theta)]), xytext=trajectory[-1, :2],
                    arrowprops=dict(arrowstyle="->", color=color, lw=2))           # the heading at the end
    ax.add_patch(plt.Circle((0, 0), 0.03, color="#7B4FA0", fill=False, lw=2))  # pair 4: spinning in place
    ax.plot(0, 0, "ko", ms=6)
    ax.text(0.02, -0.08, "start (facing right)", fontsize=9)
    ax.set(aspect="equal", xlim=(-0.3, 0.8), ylim=(-0.6, 0.6), xlabel="x (m)", ylabel="y (m)",
           title="Path of the body center while the wheel angular velocities are held for 2 s")
    ax.grid(alpha=0.3)
    ax.legend(fontsize=8, loc="upper left")
    fig.tight_layout()
    fig.savefig(CHAPTER_DIR / "wheel_pairs.png", dpi=200)
    print("Saved: wheel_pairs.png")


def plot_progress() -> None:
    """The same robot as b12: 0.1 m/s for 3 s, then creeping at 0.01 m/s. When does the progress checker report 'stuck'?"""
    checker = ProgressChecker()
    times, positions, stuck_time = [], [], None
    for k in range(121):
        t = k * 0.1
        x = 0.1 * min(t, 3.0) + 0.01 * max(t - 3.0, 0.0)
        times.append(t); positions.append(x)
        if stuck_time is None and checker.is_stuck((x, 0.0), t):
            stuck_time, stuck_x = t, x
    print(f"Stuck: {stuck_time:.1f} s, position x {stuck_x:.2f} m")
    fig, ax = plt.subplots(figsize=(8, 3.6))
    ax.axhspan(0, 0.5, color="#E8F1F1")
    ax.axhline(0.5, color="#0E6B70", ls="--", lw=1.5, label="baseline + radius 0.5 m (only crossing this line counts as 'moved')")
    ax.plot(times, positions, color="#1F2A2C", lw=2.4, label="robot position x")
    ax.axvline(stuck_time, color="#B07800", lw=2, label=f"'stuck' at {stuck_time:.1f} s (inside the circle for more than 10 s)")
    ax.plot(stuck_time, stuck_x, "o", color="#B07800", ms=9)
    ax.annotate("0.1 m/s for 3 s", (1.5, 0.15), fontsize=9)
    ax.annotate("creeping at 0.01 m/s", (5.0, 0.36), fontsize=9)
    ax.set(xlim=(0, 12), ylim=(0, 0.6), xlabel="time (s)", ylabel="position x (m)")
    ax.legend(fontsize=8, loc="lower right")
    fig.tight_layout()
    fig.savefig(CHAPTER_DIR / "progress.png", dpi=200)
    print("Saved: progress.png")


def plot_blocked_run() -> None:
    """The run that heads for destination 'B' in the same scene as b15 (the door is blocked too) and gives up."""
    door_blocker = '<geom type="box" pos="2.6 4 0.3" size="0.45 0.1 0.3" group="1" rgba="0.85 0.2 0.2 1"/>'
    model, data = make_scene((1.5, 1.5, 0.0), door_blocker)
    layer = ObstacleLayer(build_occupancy_grid(model))
    log = navigate_to_goal(model, data, layer, (8.5, 6.8))
    x, y, _ = log["trajectory"][-1]
    print(f"path planning succeeded {len(log['paths'])} times, recoveries {log['recoveries']}, stopped at ({x:.2f}, {y:.2f})")
    extent = [MAP_ORIGIN[0], MAP_ORIGIN[0] + MAP_SIZE[0] * RESOLUTION, MAP_ORIGIN[1], MAP_ORIGIN[1] + MAP_SIZE[1] * RESOLUTION]
    fig, ax = plt.subplots(figsize=(8, 6.4))
    # Gray = occupied cells of the initial map, pink = cells marked after the lidar saw them (including what was not on the map)
    seen_cells = np.ma.masked_where(~layer.seen, layer.seen * 1.0)
    ax.imshow(layer.static.T, origin="lower", extent=extent, cmap="Greys", vmin=0, vmax=1.6)
    ax.imshow(seen_cells.T, origin="lower", extent=extent, cmap="Reds", vmin=0, vmax=2.2, alpha=0.9)
    for k, path in enumerate(log["paths"]):
        ax.plot(*path.T, "--", lw=1.6, color="#B07800" if k == 0 else ("#9AA5A8", "#0E6B70")[k % 2],
                label="first path" if k == 0 else ("replanned path" if k == 1 else None))
    ax.plot(log["trajectory"][:, 0], log["trajectory"][:, 1], color="#1F2A2C", lw=2.2, label="actual trajectory")
    ax.plot(1.5, 1.5, "ko", ms=8, label="start")
    ax.plot(8.5, 6.8, "*", color="#F2C94C", mec="k", ms=18, label="destination B")
    ax.plot(x, y, "X", color="#C0392B", ms=13, label="gave up here")
    ax.annotate("box blocking the door", (2.6, 4.2), fontsize=9)
    ax.annotate("box blocking the corridor", (7.2, 3.6), fontsize=9)
    ax.set(xlabel="x (m)", ylabel="y (m)", title="Every way blocked: plan -> replan -> no path -> 3 recoveries -> give up")
    ax.legend(fontsize=8, loc="upper left", bbox_to_anchor=(1.01, 1))
    fig.tight_layout()
    fig.savefig(CHAPTER_DIR / "blocked.png", dpi=200)
    print("Saved: blocked.png")


if __name__ == "__main__":
    plot_wheel_pairs()
    plot_progress()
    plot_blocked_run()
