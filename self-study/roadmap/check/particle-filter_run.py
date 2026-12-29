"""The particle filter of Nav2's AMCL in the room of chapter 11, for the numbers of the lesson particle-filter.

    git clone --depth 1 -b lyrical https://github.com/ros-navigation/navigation2 <nav2>
    python check/particle-filter_run.py <nav2>/nav2_amcl <empty folder> > check/particle-filter_runs.txt

Compiles the filter's own files (pf/*.c, map, likelihood_field_model.cpp, differential_motion_model.cpp; no ROS needed)
with particle-filter_amcl.cpp, which does with a scan what AmclNode::laserReceived does. Room, drive, scans and map come
from the class code (robotics/en/slam12). Default values of nav2_amcl 1.5.4; every step of the drive counts as an update.
map_cspace.cpp pushes the wall cells with a distance it never sets (CellData cell); -ftrivial-auto-var-init=zero gives the
0 that is meant, and line 0 compares the table with exact distances. Needs gcc 12, MuJoCo, SciPy and NumPy. Not run by
the tests.
"""
import ctypes
import subprocess
import sys
from pathlib import Path

import numpy as np
from scipy.ndimage import distance_transform_edt

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "robotics/en/slam12/build-src/vol3/v3c11"))
from drive_data import drive_log  # noqa: E402
from grid_tools import MAP_ORIGIN, MAP_SIZE, RESOLUTION, build_map  # noqa: E402

amcl, out = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
(out / "stub/pluginlib").mkdir(parents=True, exist_ok=True)
(out / "stub/pluginlib/class_list_macros.hpp").write_text("#define PLUGINLIB_EXPORT_CLASS(a, b)\n", encoding="utf-8")
flags = ["-DHAVE_DRAND48", "-D_GNU_SOURCE", "-O2", "-fPIC", "-ftrivial-auto-var-init=zero", f"-I{amcl}/include", f"-I{out}/stub"]
objects = []
for name in ("pf/pf", "pf/pf_kdtree", "pf/pf_pdf", "pf/pf_vector", "pf/eig3", "map/map"):
    objects.append(str(out / (Path(name).name + ".o")))
    subprocess.run(["gcc", *flags, "-c", str(amcl / f"src/{name}.c"), "-o", objects[-1]], check=True)
sources = ("map/map_cspace", "sensors/laser/laser", "sensors/laser/likelihood_field_model", "motion_model/differential_motion_model")
subprocess.run(["g++", "-std=c++17", *flags, "-shared", str(HERE / "particle-filter_amcl.cpp"),
                *[str(amcl / f"src/{s}.cpp") for s in sources], *objects, "-o", str(out / "libamcl.so")], check=True)
lib = ctypes.CDLL(str(out / "libamcl.so"))
D = ctypes.c_double
lib.load_map.argtypes = [ctypes.c_int, ctypes.c_int, D, D, D, ctypes.c_char_p]
lib.table.argtypes = [ctypes.POINTER(D)]
lib.start.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.c_int, D, D, D, ctypes.c_int, D, D, D, D, D, D]
lib.step.argtypes = [ctypes.POINTER(D), ctypes.c_int, ctypes.POINTER(D), D, ctypes.POINTER(D)]

true_poses, wheel_increments, scans = drive_log()
prob = build_map(true_poses, scans).probability()
cells = np.full(prob.shape, -1, np.int8)             # as map_saver and map_server hand it on
cells[prob <= 0.25], cells[prob >= 0.65] = 0, 100
lib.load_map(*MAP_SIZE, RESOLUTION, *MAP_ORIGIN, cells.T.tobytes())


def as_ranges(scan):
    ranges = np.full(180, np.inf)
    index = np.rint(np.rad2deg(np.arctan2(scan[:, 1], scan[:, 0])) / 2).astype(int) % 180
    ranges[index] = np.hypot(scan[:, 0], scan[:, 1])
    return ranges


ranges = [as_ranges(s) for s in scans]
X, Y, HEADING, SHARE_OF_BEST, GROUPS, COUNT, FRESH, VAR_X, VAR_Y, VAR_A, EFFECTIVE, HIGH_LOW = range(12)


def run(seed, order, high=2000, slow=0.0, fast=0.0, alpha=0.2, start=None, sd=(0.5, 0.5, np.pi / 12), kidnap=None, low=500):
    """start None: scattered over the whole map. Returns a row of numbers per step and the errors."""
    at = (0, 0, 0) if start is None else start
    lib.start(seed, low, high, slow, fast, alpha, start is None, *at, *(s * s for s in sd))
    rows = []
    for step, k in enumerate(order):
        inc = None if step == 0 else (D * 3)(*(wheel_increments[0] if step == kidnap else wheel_increments[k - 1]))
        row = (D * 12)()
        lib.step(inc, 180, (D * 180)(*ranges[k]), 8.0, row)
        rows.append(list(row))
    rows = np.array(rows)
    return rows, np.hypot(rows[:, X] - true_poses[list(order), 0], rows[:, Y] - true_poses[list(order), 1])


table = np.empty(MAP_SIZE[0] * MAP_SIZE[1])
lib.start(0, 500, 2000, 0, 0, 0.2, 1, 0, 0, 0, 0, 0, 0)
lib.table(table.ctypes.data_as(ctypes.POINTER(D)))
exact = np.minimum(distance_transform_edt(cells != 100) * RESOLUTION, 2.0).T.ravel()
print(f"0) largest difference of the distance table from the exact one: {np.abs(table - exact).max():.3f} m")

lap = range(85)
print("1) scattered over the map, first scan: effective number of 2000 (median of 50 seeds), best weight / worst weight")
first = np.array([run(s, [0])[0][0] for s in range(50)])
print(f"  effective {np.median(first[:, EFFECTIVE]):.0f}, best / worst {np.median(first[:, HIGH_LOW]):.1f}")

steps = (0, 1, 2, 3, 5, 10, 20, 40, 84)
for alpha in (0.2, 0.02):
    print(f"2) start clicked 0.5 m beside and 10 deg off, RViz spread, alpha {alpha}, medians of 50 seeds, one lap")
    off = true_poses[0] + [0.35, 0.35, np.deg2rad(10)]
    runs = [run(s, lap, alpha=alpha, start=off) for s in range(50)]
    count = np.array([r[0][:, COUNT] for r in runs])
    sd = np.array([np.sqrt(r[0][:, VAR_X] + r[0][:, VAR_Y]) for r in runs])
    err = np.array([r[1] for r in runs])
    print("  step     ", *[f"{k:6d}" for k in steps])
    print("  particles", *[f"{np.median(count[:, k]):6.0f}" for k in steps])
    print("  spread m ", *[f"{np.median(sd[:, k]):6.3f}" for k in steps])
    print("  error m  ", *[f"{np.median(err[:, k]):6.3f}" for k in steps])
    print(f"  lost (over 0.5 m at the end): {(err[:, -1] > 0.5).sum()}/50, fewest particles {count.min():.0f}")

print("3) start not known, 50 seeds: within 0.5 m after 24 steps and after the lap")
for high in (500, 2000, 5000):
    err = np.array([run(s, lap, high=high)[1] for s in range(50)])
    print(f"  max_particles {high:5d}: {(err[:, 24] < 0.5).sum()}/50, {(err[:, 84] < 0.5).sum()}/50, median end error {np.median(err[:, 84]):.3f} m")

print("4) carried from place 29 to place 60 (b17), then on and one more lap, 50 seeds: within 0.5 m 25 steps after the lift and at the end")
order = [*range(30), *range(60, 85), *range(1, 85)]
for slow, fast in ((0.0, 0.0), (0.001, 0.1)):
    runs = [run(s, order, slow=slow, fast=fast, start=true_poses[0], sd=(0.1, 0.1, 0.05), kidnap=30) for s in range(50)]
    err = np.array([r[1] for r in runs])
    fresh = np.array([r[0][:, FRESH] for r in runs])
    after = fresh[:, 30:55]
    found = [int(np.argmax([(e[k:] < 0.5).all() for k in range(30, len(e))])) for e in err if e[-1] < 0.5]
    count = np.median([r[0][:, COUNT] for r in runs], axis=0)
    print(f"  slow {slow}, fast {fast}: {(err[:, 54] < 0.5).sum()}/50, {(err[:, -1] < 0.5).sum()}/50; error before {np.median(err[:, 5:30]):.3f} m; "
          f"steps until found {np.median(found):.0f} ({min(found)} to {max(found)}); particles before {count[29]:.0f}, most after {count[30:55].max():.0f}")
    if fast:
        when = [int(np.argmax(f > 0)) for f in after if f.any()]
        print(f"  first new poses {np.median(when):.0f} steps after the lift, their share {np.median([f[f > 0][0] for f in after if f.any()]):.3f}; "
              f"steps with new poses in the 25 after: {np.median((after > 0).sum(axis=1)):.0f}; before the lift {(fresh[:, :30] > 0).mean():.3f}")
