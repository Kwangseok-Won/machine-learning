"""Write the numbers the Node test of the step-response widget compares with (chapter-12 page).

usage: <course python> -X utf8 gen_widget_data.py
       The course python needs numpy and mujoco (the shared scratch environment built from the course repository's
       uv.lock, see R/ch4/STATE.md). Run it only when R/en/12-pid changes or the widget offers other settings:
       test_widgets.js reads the file this script writes and needs nothing but Node.

Writes, next to this file:
  step_expected.json   what the class code does on the settings the widget offers: pendulum_scene.run() (MuJoCo) with
                       pid.PID, measured by step_metrics.step_metrics() and printed by metrics_text().
    "plant"   the constants the widget's pendulum needs, read from the MuJoCo model: the joint inertia J (mj_fullM),
              the gravity torque at 90 degrees (qfrc_bias), the joint damping, the time step and the motor limit.
    "named"   the runs of the class examples (b02, b04, b05, b06, b07 and the hands-on task of session 14) with the
              four measures, the printed line, the highest and the last angle; the runs listed in CURVES also carry
              every angle of the log, so that the test can compare whole curves.
    "sample"  the corners of the slider ranges (every gain at its lowest or highest value, with three pairs of control
              period and log length: the first "corners" rows) and then a seeded random sample of the slider grid
              (gains, control period, log length), one row per setting in the order of "sample_columns".
    "replica" how far a plain formula (semi-implicit Euler with implicit joint damping, the one widgets.js uses) is
              from MuJoCo on the named runs, in degrees.
    "format"  [x, digits, format(x, '.<digits>f')] for ties and random numbers, and "round" [x, round(x)]: the
              widget writes its numbers the way Python does, and the test checks that against Python itself.
Nothing in R/en is written: the modules are imported with bytecode writing switched off.
"""

import json
import math
import platform
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
EN = HERE.parent.parent / "en" / "12-pid"
sys.path.insert(0, str(EN))

import mujoco  # noqa: E402
import numpy as np  # noqa: E402
from pendulum_scene import XML, run  # noqa: E402
from pid import PID  # noqa: E402
from step_metrics import metrics_text, step_metrics  # noqa: E402

TARGET_DEG = 60
TARGET = np.deg2rad(TARGET_DEG)             # the target of the session-14 examples
# what the widget offers (widgets.js GRID must say the same; test_widgets.js compares the two)
GRID = {"kp": [0, 100, 1], "ki": [0, 100, 1], "kd": [0, 12, 0.1],
        "periods": [0.002, 0.01, 0.02, 0.04, 0.06, 0.08], "durations": [2.0, 3.0, 4.0]}
SAMPLE_SEED, SAMPLE_DEFAULT, SAMPLE_OTHER = 12, 240, 90
CORNER_TIMES = [(0.01, 4.0), (0.08, 2.0), (0.002, 3.0)]      # (control period, log length) pairs for the corners
# (name, kp, ki, kd, period, duration): the class runs the widget's buttons and the test name
NAMED = [
    ("b02 PID(30, 30, 3), 2 s", 30, 30, 3, 0.01, 2.0),
    ("b04 P only kp=5", 5, 0, 0, 0.01, 4.0),
    ("b04 P only kp=15", 15, 0, 0, 0.01, 4.0),
    ("b04 P only kp=30", 30, 0, 0, 0.01, 4.0),
    ("b05 kd=0", 30, 0, 0, 0.01, 3.0),
    ("b05 kd=1", 30, 0, 1, 0.01, 3.0),
    ("b05 kd=3", 30, 0, 3, 0.01, 3.0),
    ("b05 kd=5.7", 30, 0, 5.7, 0.01, 3.0),
    ("b05 kd=12", 30, 0, 12, 0.01, 3.0),
    ("b06 ki=0", 30, 0, 5.7, 0.01, 4.0),
    ("b06 ki=10", 30, 10, 5.7, 0.01, 4.0),
    ("b06 ki=30", 30, 30, 5.7, 0.01, 4.0),
    ("b06 ki=100", 30, 100, 5.7, 0.01, 4.0),
    ("b07 period 0.002", 30, 30, 5.7, 0.002, 4.0),
    ("b07 period 0.02", 30, 30, 5.7, 0.02, 4.0),
    ("b07 period 0.04", 30, 30, 5.7, 0.04, 4.0),
    ("b07 period 0.06", 30, 30, 5.7, 0.06, 4.0),
    ("b07 period 0.08", 30, 30, 5.7, 0.08, 4.0),
    ("task 14-1 kd=3", 30, 30, 3, 0.01, 4.0),
    ("task 14-1 kd=4", 30, 30, 4, 0.01, 4.0),
    ("task 14-1 kd=8", 30, 30, 8, 0.01, 4.0),
]
# named runs whose whole angle log is written (a stable one, an unstable one, a slow and a fast control period, 2 s)
CURVES = ["b02 PID(30, 30, 3), 2 s", "b04 P only kp=30", "b06 ki=30", "b06 ki=100", "b07 period 0.06", "b07 period 0.002"]
COLUMNS = ["kp", "ki", "kd", "period", "duration", "samples", "rise", "overshoot", "settle", "error", "text", "peak_deg", "end_deg"]


def plant() -> dict:
    """The constants of the pendulum as MuJoCo holds them."""
    model = mujoco.MjModel.from_xml_string(XML)
    data = mujoco.MjData(model)
    mujoco.mj_forward(model, data)
    mass_matrix = np.zeros((1, 1))
    mujoco.mj_fullM(model, data, mass_matrix)
    data.qpos[0] = np.pi / 2
    mujoco.mj_forward(model, data)
    if model.opt.integrator != mujoco.mjtIntegrator.mjINT_EULER or model.opt.disableflags:
        sys.exit("gen_widget_data.py: the pendulum no longer uses the default Euler integrator with implicit damping")
    return {"J": float(mass_matrix[0, 0]), "mgl": float(data.qfrc_bias[0]), "damping": float(model.dof_damping[0]),
            "timestep": float(model.opt.timestep), "torque_limit": float(model.actuator_ctrlrange[0, 1]),
            "target_deg": TARGET_DEG}


def replica(p: dict, kp: float, ki: float, kd: float, period: float, duration: float) -> np.ndarray:
    """The formula of widgets.js in Python: one MuJoCo Euler step with the joint damping taken implicitly is
    v += h (u - mgl sin q - c v) / (J + h c), q += h v; the torque is clipped to the motor limit and held for a period."""
    controller = PID(kp, ki, kd, period)
    q = v = 0.0
    angles = []
    for _ in range(round(duration / period)):
        angles.append(q)
        u = min(max(controller(TARGET, q), -p["torque_limit"]), p["torque_limit"])
        for _ in range(round(period / p["timestep"])):
            v += p["timestep"] * (u - p["mgl"] * math.sin(q) - p["damping"] * v) / (p["J"] + p["timestep"] * p["damping"])
            q += p["timestep"] * v
    return np.array(angles)


def format_cases(rng: np.random.Generator) -> list:
    """Numbers and how Python writes them with 0 to 3 decimals: exact ties (half to even), signs, tiny and large ones."""
    xs = [0.125, 0.375, 0.625, 0.875, 2.5, 3.5, 0.5, 1.5, -0.125, -2.5, 2.675, 1.005, 0.285, 0.005, 0.015, 0.025,
          104.45, 22.05, 0.045, 1234.5678, -0.004, -0.0, 0.0, 1e-12, -1e-12, 7.465, 59.995, 99.95, 0.9995, 1e15 + 0.5]
    xs += [float(x) for x in rng.normal(0, 1, 60)] + [float(x) for x in rng.normal(0, 300, 60)]
    xs += [float(k) / 8 for k in rng.integers(-4000, 4000, 60)]            # many exact ties at 2 decimals
    return [[x, n, format(x, f".{n}f")] for x in xs for n in (0, 1, 2, 3)]


def round_cases() -> list:
    xs = [0.5, 1.5, 2.5, 37.5, 0.49999999999999994, 66.66666666666667]
    xs += [d / per for d in GRID["durations"] for per in [*GRID["periods"], 0.005]] + [per / 0.001 for per in [*GRID["periods"], 0.005]]
    return [[x, round(x)] for x in xs]


def number(x: float) -> float | None:
    return None if np.isnan(x) else float(x)


def measure(kp: float, ki: float, kd: float, period: float, duration: float) -> tuple[dict, np.ndarray]:
    log = run(PID(kp, ki, kd, period), TARGET, duration=duration, period=period)
    metrics = step_metrics(log["time"], log["angle"], 0.0, TARGET)
    record = {"kp": kp, "ki": ki, "kd": kd, "period": period, "duration": duration,
              "samples": len(log["angle"]),
              "rise": number(metrics["rise"]), "overshoot": float(metrics["overshoot"]),
              "settle": number(metrics["settle"]), "error": float(metrics["error"]),
              "text": metrics_text(metrics),
              "peak_deg": float(np.rad2deg(log["angle"].max())), "end_deg": float(np.rad2deg(log["angle"][-1]))}
    return record, log["angle"]


def row(kp: float, ki: float, kd: float, period: float, duration: float) -> list:
    """One sampled setting as a row in the order of COLUMNS."""
    record = measure(kp, ki, kd, period, duration)[0]
    return [record[c] for c in COLUMNS]


def named_runs(p: dict) -> tuple[list, float]:
    """The class runs, and the largest distance of the plain formula from MuJoCo on them (degrees)."""
    named, worst = [], 0.0
    for name, kp, ki, kd, period, duration in NAMED:
        record, angles = measure(kp, ki, kd, period, duration)
        diff = float(np.rad2deg(np.abs(replica(p, kp, ki, kd, period, duration) - angles).max()))
        worst = max(worst, diff)
        named.append({"name": name, **record, "replica_diff_deg": diff}
                     | ({"angles": [float(a) for a in angles]} if name in CURVES else {}))
        print(f"{name:28s} {record['text']}   replica off by {diff:.1e} deg")
    return named, worst


def corner_rows() -> list:
    """All gains off, each gain alone at full strength, and every mix of the extremes, at each pair of CORNER_TIMES."""
    return [row(kp, ki, float(kd), period, duration)
            for period, duration in CORNER_TIMES
            for kp in GRID["kp"][:2] for ki in GRID["ki"][:2] for kd in GRID["kd"][:2]]


def random_rows(rng: np.random.Generator) -> list:
    """Settings drawn from the slider grid: most at 100 Hz and 4 s, the rest at any control period and log length."""
    kd_values = [round(i * GRID["kd"][2], 1) for i in range(round(GRID["kd"][1] / GRID["kd"][2]) + 1)]
    rows = []
    for i in range(SAMPLE_DEFAULT + SAMPLE_OTHER):
        kp = int(rng.integers(GRID["kp"][0], GRID["kp"][1] + 1))
        ki = int(rng.integers(GRID["ki"][0], GRID["ki"][1] + 1))
        kd = kd_values[int(rng.integers(0, len(kd_values)))]
        if i < SAMPLE_DEFAULT:
            period, duration = 0.01, 4.0
        else:
            period = GRID["periods"][int(rng.integers(0, len(GRID["periods"])))]
            duration = GRID["durations"][int(rng.integers(0, len(GRID["durations"])))]
        rows.append(row(kp, ki, kd, period, duration))
    return rows


def main() -> None:
    p = plant()
    named, worst = named_runs(p)
    sample = corner_rows()
    corners = len(sample)
    sample += random_rows(np.random.default_rng(SAMPLE_SEED))
    unsettled = sum(r[COLUMNS.index("settle")] is None for r in sample)
    out = {"made_with": {"python": platform.python_version(), "numpy": np.__version__, "mujoco": mujoco.__version__},
           "plant": p, "grid": GRID, "sample_seed": SAMPLE_SEED,
           "replica": {"largest_angle_difference_deg": worst}, "named": named,
           "sample_columns": COLUMNS, "corners": corners, "sample": sample,
           "format": format_cases(np.random.default_rng(SAMPLE_SEED + 1)), "round": round_cases()}
    if sorted(CURVES) != sorted(r["name"] for r in named if "angles" in r):
        sys.exit("gen_widget_data.py: CURVES names a run that is not in NAMED")
    path = HERE / "step_expected.json"
    path.write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8", newline="\n")
    print(f"plant: {p}")
    print(f"wrote {path.name}: {path.stat().st_size:,} bytes, {len(named)} named runs, {len(sample)} sampled settings "
          f"({corners} corners of the slider ranges first; {unsettled} of all never settle), "
          f"plain formula within {worst:.1e} deg of MuJoCo on the named runs")


if __name__ == "__main__":
    main()
