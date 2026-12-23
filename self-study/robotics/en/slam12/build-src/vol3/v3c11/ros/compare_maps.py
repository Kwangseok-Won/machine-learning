# English rewrite of src/SLAM12_수업자료/build-src/vol3/v3c11/ros/지도비교.py (course repository; in the textbook repository since 2026-12-18)
"""SLAM in 12 periods, period 12: compare room_map.pgm saved by slam_toolbox with the true map and the wheel-odometry map.

From the v3c11 folder: uv run --project ../../../examples/vol3 python ros/compare_maps.py
"""
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from scipy.ndimage import distance_transform_edt

v3c11 = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
sys.path.insert(0, str(v3c11))
import grid_tools  # noqa: E402
from grid_tools import build_map  # noqa: E402
from pose_tools import compose_pose  # noqa: E402
from room_scene import scan_points  # noqa: E402

plt.rcParams["axes.unicode_minus"] = False

OUT_DIR = v3c11 / "ros" / "out"
log = np.load(OUT_DIR / "drive_log.npz")
scans = [scan_points(r) for r in log["ranges"]]
start = log["start"]


def read_pgm(path: Path) -> np.ndarray:
    """A P5 pgm as a 2D array (the first row is the top of the map)."""
    raw = path.read_bytes()
    parts = raw.split(b"\n", 3)                       # P5 / width height / max value / pixels
    width, height = map(int, parts[1].split())
    return np.frombuffer(parts[3], dtype=np.uint8)[: width * height].reshape(height, width)


# slam_toolbox map: 0 occupied, 254 free, 205 unknown (trinary). Map coordinates are relative to the start
settings = dict(line.split(": ", 1) for line in (OUT_DIR / "room_map.yaml").read_text().splitlines() if ": " in line)
origin = [float(v) for v in settings["origin"].strip("[]").split(",")[:2]]
resolution = float(settings["resolution"])
image = read_pgm(OUT_DIR / "room_map.pgm")[::-1]           # flip it so that the bottom row is the small-y side
occ_j, occ_i = np.nonzero(image == 0)
# The heading at the start is 0 degrees, so adding the start position to map coordinates gives room coordinates
occupied_room = np.stack([origin[0] + (occ_i + 0.5) * resolution, origin[1] + (occ_j + 0.5) * resolution], axis=1) + start[:2]

true_map = build_map(log["truth"], scans).probability() > 0.65
wheel_poses = np.array([compose_pose(start, p) for p in log["odom"]])
wheel_map = build_map(wheel_poses, scans).probability() > 0.65

# Put slam_toolbox's occupied cells on the chapter 11 grid, to measure both with the same yardstick
slam_map = np.zeros(grid_tools.MAP_SIZE, dtype=bool)
cells = np.floor((occupied_room - grid_tools.MAP_ORIGIN) / grid_tools.RESOLUTION).astype(int)
inside = (cells[:, 0] >= 0) & (cells[:, 0] < grid_tools.MAP_SIZE[0]) & (cells[:, 1] >= 0) & (cells[:, 1] < grid_tools.MAP_SIZE[1])
slam_map[cells[inside, 0], cells[inside, 1]] = True

true_dist_to_wall = distance_transform_edt(~true_map) * grid_tools.RESOLUTION
for name, occ_map in [("wheel odometry", wheel_map), ("slam_toolbox", slam_map)]:
    dist_to_wall = distance_transform_edt(~occ_map) * grid_tools.RESOLUTION
    coverage = (dist_to_wall[true_map] <= 0.1).mean()            # share of true wall cells drawn within 10 cm (the yardstick of chapter 11's b20)
    precision = (true_dist_to_wall[occ_map] <= 0.1).mean()       # share of drawn occupied cells within 10 cm of a true wall
    print(f"{name:14s}: drew {coverage:.1%} of the true walls within 10 cm; {precision:.1%} of the drawn occupied cells lie within 10 cm of a true wall")
print(f"slam_toolbox map: {image.shape[1]} x {image.shape[0]} cells, occupied {(image == 0).sum()}, free {(image == 254).sum()}, unknown {(image == 205).sum()}")

fig, axes = plt.subplots(1, 2, figsize=(10, 4.2))
wheel_grid = build_map(wheel_poses, scans)
axes[0].imshow(wheel_grid.probability().T, origin="lower", extent=wheel_grid.extent(), cmap="gray_r", vmin=0, vmax=1)
axes[0].plot(wheel_poses[:, 0], wheel_poses[:, 1], color="tab:red", lw=1)
axes[0].set_title("Wheel odometry only")
shade = np.where(image == 0, 1.0, np.where(image == 254, 0.0, 0.5))
extent = [origin[0] + start[0], origin[0] + start[0] + image.shape[1] * resolution,
          origin[1] + start[1], origin[1] + start[1] + image.shape[0] * resolution]
axes[1].imshow(shade, origin="lower", extent=extent, cmap="gray_r", vmin=0, vmax=1)
axes[1].plot(log["truth"][:, 0], log["truth"][:, 1], color="tab:green", lw=1)
axes[1].set_title("slam_toolbox (ROS 2)")
for ax in axes:
    ax.set_xlim(-0.8, 10.8)
    ax.set_ylim(-0.8, 8.8)
    ax.set_aspect("equal")
    ax.set_xticks([])
    ax.set_yticks([])
fig.tight_layout()
fig.savefig(OUT_DIR / "map_comparison.png", dpi=200)
print("Saved: ros/out/map_comparison.png")
