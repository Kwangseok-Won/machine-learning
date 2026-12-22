"""The 85 scans of drive_log and the map of b13_grid_maps.py: where do two settings part?

usage: python rays_and_cells.py save <file.npz>                          (once per setting, from a scratch copy of v3c11)
       python rays_and_cells.py compare <name>=<file.npz> <name>=<file.npz> [...]

"save" keeps, for the lap of chapter 11 with 180 rays, every distance without the noise, the object that the ray hit and
the log-odds of the map drawn with the true poses. "compare" lists
1) the rays that only touch an object: a ray moved sideways by a nanometer to the left and to the right ends at different
   objects (computed here with plane geometry, without MuJoCo), and what they hit in every setting
2) every ray whose distance differs by more than a nanometer between two settings
3) how many of the points that insert_scan puts along the rays lie on a border between two cells
4) the cells of the map that are in another class (occupied, free, unknown)
"""

import sys

import numpy as np

# The room of room_scene.py at the height of the lidar: boxes (x0, x1, y0, y1) and round pillars (x, y, radius)
BOXES = {"island": (3, 7, 3, 5), "box (2.6, 7.6)": (2.0, 3.2, 7.3, 7.9), "box (8.9, 0.5)": (8.5, 9.3, 0.1, 0.9),
         "box (7.4, 7.7)": (7.1, 7.7, 7.5, 7.9)}
PILLARS = {"pillar (0.7, 0.7)": (0.7, 0.7, 0.25), "pillar (5, 0.6)": (5, 0.6, 0.2),
           "pillar (9.2, 4.3)": (9.2, 4.3, 0.3), "pillar (0.7, 5.3)": (0.7, 5.3, 0.2)}
OBJECTS = {0: "floor", 1: "wall y = 0", 2: "wall y = 8", 3: "wall x = 0", 4: "wall x = 10", 5: "island", 6: "pillar (0.7, 0.7)",
           7: "pillar (5, 0.6)", 8: "pillar (9.2, 4.3)", 9: "pillar (0.7, 5.3)", 10: "box (2.6, 7.6)", 11: "box (8.9, 0.5)",
           12: "box (7.4, 7.7)"}
NANOMETER = 1e-9


def save(path: str) -> None:
    import drive_data
    import grid_tools

    import mujoco

    hits, distances, points = [], [], []
    real_multi_ray, real_cell_index = mujoco.mj_multiRay, grid_tools.OccupancyGrid.cell_index

    def multi_ray(*args):
        real_multi_ray(*args)
        hits.append(args[7].copy())
        distances.append(args[8].copy())

    def cell_index(self, xy):
        cells = (xy - grid_tools.MAP_ORIGIN) / grid_tools.RESOLUTION
        points.append((len(xy), int((np.abs(cells - np.round(cells)) < 1e-6).any(axis=1).sum())))
        return real_cell_index(self, xy)

    mujoco.mj_multiRay, grid_tools.OccupancyGrid.cell_index = multi_ray, cell_index
    poses, _, scans = drive_data.drive_log()
    grid = grid_tools.build_map(poses, scans)
    # insert_scan calls cell_index twice: with the ends of the rays, then with the points along them
    np.savez(path, hits=np.array(hits), distances=np.array(distances), values=grid.values,
             points_along=np.sum(points[1::2], axis=0))


def cast(x: float, y: float, dx: float, dy: float) -> tuple[float, str]:
    """The first object on a ray in the plane, with its distance."""
    found = []
    for name, distance in (("wall x = 0", -x / dx if dx < 0 else np.inf), ("wall x = 10", (10 - x) / dx if dx > 0 else np.inf),
                           ("wall y = 0", -y / dy if dy < 0 else np.inf), ("wall y = 8", (8 - y) / dy if dy > 0 else np.inf)):
        found.append((distance, name))
    for name, (x0, x1, y0, y1) in BOXES.items():
        near, far = -np.inf, np.inf
        for position, direction, low, high in ((x, dx, x0, x1), (y, dy, y0, y1)):
            if direction == 0:
                if not low < position < high:
                    near = np.inf
                continue
            a, b = sorted(((low - position) / direction, (high - position) / direction))
            near, far = max(near, a), min(far, b)
        if 0 < near < far:
            found.append((near, name))
    for name, (cx, cy, radius) in PILLARS.items():
        along = (cx - x) * dx + (cy - y) * dy
        across = (cx - x) * dy - (cy - y) * dx
        if along > 0 and abs(across) < radius:
            found.append((along - np.sqrt(radius**2 - across**2), name))
    return min(found)


def touching_rays() -> list[tuple]:
    """Rays of the 85 scans that another nanometer sideways sends to another object. The poses are the exact ones."""
    headings, xy = [0], [np.array([2.75, 1.5])]
    for straight in (18, 12, 18, 12):                    # drive_data.true_increments, with headings in whole degrees
        for turn in [0] * straight + [15] * 6:
            length, angle = (0.25, headings[-1]) if turn == 0 else (2 * np.sin(np.pi / 24), headings[-1] + 7.5)
            xy.append(xy[-1] + length * np.array([np.cos(np.deg2rad(angle)), np.sin(np.deg2rad(angle))]))
            headings.append(headings[-1] + turn)
    rays = []
    for scan, (position, heading) in enumerate(zip(xy, headings, strict=True)):
        for ray in range(180):
            angle = np.deg2rad((heading + 2 * ray) % 360)
            d = np.array([np.cos(angle), np.sin(angle)])
            side = NANOMETER * np.array([-d[1], d[0]])
            left, right = cast(*(position + side), *d), cast(*(position - side), *d)
            if abs(left[0] - right[0]) > 1e-3:
                rays.append((scan, ray, position, (heading + 2 * ray) % 360, min(left, right), max(left, right)))
    return rays


def compare(arguments: list[str]) -> None:
    names, logs = zip(*[(a.split("=", 1)[0], np.load(a.split("=", 1)[1])) for a in arguments], strict=True)

    touching = touching_rays()
    print(f"1) Rays that only touch an object: {len(touching)} of {logs[0]['distances'].size}")
    for scan, ray, position, direction, near, far in touching:
        seen = []
        for name, log in zip(names, logs, strict=True):
            hit = OBJECTS[int(log["hits"][scan, ray])]
            assert hit in (near[1], far[1]) and abs(log["distances"][scan, ray] - (near if hit == near[1] else far)[0]) < 1e-4
            seen.append(f"{name} {'touches' if hit == near[1] else 'passes'}")
        print(f"  scan {scan:2d}, ray {ray:3d}, robot at ({position[0]:.2f}, {position[1]:.2f}), looking to {direction:3.0f} deg: "
              f"{near[1]} at {near[0]:.2f} m or {far[1]} at {far[0]:.2f} m | {', '.join(seen)}")

    print("2) Rays whose distance differs by more than a nanometer")
    for i in range(len(logs)):
        for j in range(i + 1, len(logs)):
            different = np.argwhere(np.abs(logs[i]["distances"] - logs[j]["distances"]) > NANOMETER)
            print(f"  {names[i]} and {names[j]}: " + (", ".join(f"scan {s} ray {r}" for s, r in different) or "none"))

    print("3) Points along the rays that lie on a border between two cells")
    for name, log in zip(names, logs, strict=True):
        total, on_border = log["points_along"]
        print(f"  {name}: {on_border} of {total} ({on_border / total:.1%})")

    print("4) Cells of the map of 85 scans in another class")
    kinds = {1: "occupied", -1: "free", 0: "unknown"}
    classes = [np.sign(np.round(log["values"], 9)).astype(int) for log in logs]
    for name, c in zip(names, classes, strict=True):
        print(f"  {name}: occupied {(c > 0).sum()}, free {(c < 0).sum()}, unknown {(c == 0).sum()}")
    for i in range(len(logs)):
        for j in range(i + 1, len(logs)):
            cells = np.argwhere(classes[i] != classes[j])
            print(f"  {names[i]} and {names[j]}: {len(cells)} cells, other evidence in {int((np.abs(logs[i]['values'] - logs[j]['values']) > 1e-9).sum())}")
            for a, b in cells if len(cells) < 4 else []:
                print(f"    x {a * 0.05 - 0.5:.2f} to {a * 0.05 - 0.45:.2f}, y {b * 0.05 - 0.5:.2f} to {b * 0.05 - 0.45:.2f}: "
                      f"{names[i]} {logs[i]['values'][a, b]:+.2f} ({kinds[classes[i][a, b]]}), {names[j]} {logs[j]['values'][a, b]:+.2f} ({kinds[classes[j][a, b]]})")


if __name__ == "__main__":
    if sys.argv[1] == "save":
        save(sys.argv[2])
    else:
        compare(sys.argv[2:])
