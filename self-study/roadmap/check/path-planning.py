"""The numbers of the part path-planning computed again, and its three programs run again (NumPy; SciPy for the corridor).

    python check/path-planning.py            prints what was computed; last line OK, or the values that differ

Without SciPy the corridor is not run again: its printed text is then only compared with the figure. What comes from the code
and the settings of Nav2 is read by eye (check/path-planning.md, section 4).
"""
import importlib.util
import math
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
CODE, FIGURES = HERE / "code" / "path-planning", HERE / "figures" / "path-planning"
sys.path.insert(0, str(CODE))
sys.dont_write_bytecode = True
import hybrid_a_star as hybrid  # noqa: E402

SCIPY = importlib.util.find_spec("scipy") is not None
failed: list[str] = []


def holds(what: str, truth: bool) -> None:
    print(f"{'ok ' if truth else 'BAD'} {what}")
    if not truth:
        failed.append(what)


def near(what: str, value: float, want: float, tolerance: float) -> None:
    holds(f"{what}: {value:.4g}", abs(value - want) <= tolerance)


# ---- the programs print what the page shows
for name in ("corridor", "hybrid_a_star", "behavior_tree"):
    if name == "corridor" and not SCIPY:
        print("--  corridor.py is not run: no SciPy in this Python")
        continue
    done = subprocess.run([sys.executable, str(CODE / f"{name}.py")], capture_output=True, text=True, encoding="utf-8", check=True)
    holds(f"{name}.py prints {name}.txt", done.stdout == (CODE / f"{name}.txt").read_text(encoding="utf-8"))

# ---- the cost of a cell (Nav2's inflation layer and NavFn)
def cost(d: float, radius: float = 0.22, scaling: float = 3.0, reach: float = 0.7) -> int:
    return 254 if d == 0 else 253 if d <= radius else int(252 * math.exp(-scaling * (d - radius))) if d <= reach else 0


near("0.3 m from the wall, example settings", cost(0.3), 198, 0)
near("its price in NavFn", int(50 + 0.8 * cost(0.3)), 208, 0)
holds("about four free cells of 50", 4 <= 208 / 50 < 4.5)
near("the highest price of a free cell", int(50 + 0.8 * 252), 251, 0)

# ---- the corridor: the numbers of the text, the figure and the program agree, and the path runs along the edge of the band
printed = (CODE / "corridor.txt").read_text(encoding="utf-8")
rows = [tuple(map(float, r)) for r in re.findall(r"(\d+\.\d\d) m +(\d\.\d\d) m +(\d\.\d\d) m", printed)]
holds("printed: five settings", len(rows) == 5)
holds("a gentle slope: the nearest wall is the edge of the band", [r[1] for r in rows[:4]] == [0.22, 0.55, 0.70, 1.00])
near("a steep slope: the band of 1 m keeps the path away only by (m)", rows[4][1], 0.57, 0)
near("0.6 m from the wall, slope 3", cost(0.6, reach=1.0), 80, 0)
near("0.6 m from the wall, slope 10", cost(0.6, scaling=10.0, reach=1.0), 5, 0)
figure = (FIGURES / "corridor.svg").read_text(encoding="utf-8")
holds("figure corridor: the same lengths and distances", all(f">{r[0]:.2f}m<" in figure and f">{r[1]:.2f}m<" in figure for r in rows))
near("half of a corridor 1.2 m wide", 1.2 / 2, 0.6, 1e-12)

# ---- the footprint 0.8 m x 0.4 m
near("inner circle (m)", 0.4 / 2, 0.2, 1e-12)
near("outer circle (m)", math.hypot(0.4, 0.2), 0.45, 0.005)
holds("a door of 0.9 m lets the outer circle pass, just", 0 < 0.9 - 2 * math.hypot(0.4, 0.2) < 0.01)
near("left on each side when it drives straight in (m)", (0.9 - 0.4) / 2, 0.25, 1e-12)

# ---- Hybrid-A*: the path can be driven
near("cells of the yard", (10 / 0.25) ** 2, 1600, 0)
near("states with 72 headings", 1600 * 72, 115200, 0)
near("one heading (degrees)", 360 / 72, 5, 0)
holds("one move is longer than the diagonal of a cell, so it leaves the cell", hybrid.ARC > hybrid.CELL * math.sqrt(2))
path, length, expanded = hybrid.plan()
_, plain, more = hybrid.plan(use_guess=False)
near("Hybrid-A*: states expanded", expanded, 1231, 0)
near("Dijkstra: states expanded", more, 16684, 0)
near("both paths (m)", length, 18.0, 0)
near("the other one (m)", plain, 18.0, 0)
tightest, gap = math.inf, 0.0
for a, b in zip(path, path[1:], strict=False):
    turn = (b[2] - a[2] + math.pi) % (2 * math.pi) - math.pi
    if abs(turn) > 1e-9:
        tightest = min(tightest, hybrid.ARC / abs(turn))
    # the end of the arc by the closed form, not by small steps
    k = turn / hybrid.ARC
    x = a[0] + (math.sin(a[2] + turn) - math.sin(a[2])) / k if abs(k) > 1e-9 else a[0] + hybrid.ARC * math.cos(a[2])
    y = a[1] - (math.cos(a[2] + turn) - math.cos(a[2])) / k if abs(k) > 1e-9 else a[1] + hybrid.ARC * math.sin(a[2])
    gap = max(gap, math.dist((x, y), b[:2]))
near("the tightest turn on the path (m)", tightest, 1.5, 1e-9)
holds(f"every move ends where the closed form says ({gap:.1e} m)", gap < 1e-3)
holds("no point of the path is in a wall", all(hybrid.free(x, y) for x, y, _ in path))
start = tuple(int(v / hybrid.CELL) for v in hybrid.START[:2])
near("grid distance without a turning radius (m)", hybrid.grid_distance()[start], 16.7, 0.05)

# ---- two costmaps
near("cells of the local costmap", (3 / 0.05) ** 2, 3600, 1e-9)
near("0.5 m/s for 0.2 s (m)", 0.5 / 5, 0.1, 1e-12)
near("0.5 m/s for 1 s (m)", 0.5 * 1, 0.5, 1e-12)
near("voxel layer: height (m)", 16 * 0.05, 0.8, 1e-12)

# ---- the tree
log = (CODE / "behavior_tree.txt").read_text(encoding="utf-8")
second = log.split("The way stays blocked")[1]
order = re.findall(r"recovery: (\w+)", second)
holds("blocked for good: clear, Spin, Wait, BackUp, clear, Spin, then FAILURE", order == ["clear", "Spin", "Wait", "BackUp", "clear", "Spin"] and "FAILURE" in second)
holds("the first scene: blocked at 1.5 s, driving again at 8.0 s", "1.5 s  FollowPath fails" in log and "8.0 s  ComputePathToPose" in log and "SUCCESS" in log.split("The way stays")[0])
near("paths per second at 0.3 s each", 1 / 0.3, 3.3, 0.05)
near("90 degrees (rad)", math.pi / 2, 1.57, 0.001)

# ---- the layers of the figure
layers = (FIGURES / "layers.svg").read_text(encoding="utf-8")
cells = [int(v) for v in re.findall(r">(\d+)</text>", layers)]
holds("figure layers: 9 and 1 cells of 254 in the first two maps, 10 in the last", cells.count(254) == 20)
want = {cost(0.2 * math.hypot(i, j)) for i in range(4) for j in range(4)} | {0}
holds("figure layers: every value is one of the formula", set(cells) <= want)
holds("figure layers: 253, 208, 146, 127 and 80 are there", {253, 208, 146, 127, 80} <= set(cells))

print(f"{len(failed)} values differ: {failed}" if failed else "OK")
sys.exit(bool(failed))
