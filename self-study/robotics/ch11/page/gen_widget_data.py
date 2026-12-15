"""Write the data of the ICP and odometry widgets and the numbers their Node test compares with (chapter-11 page).

usage: <course python> -X utf8 gen_widget_data.py
       The course python needs numpy, scipy and mujoco (the shared scratch environment built from the course
       repository's uv.lock, see R/ch4/STATE.md). Run it only when R/en/11-slam changes: build.py and
       test_widgets.js read the two files this script writes and need nothing but the standard library and Node.

Writes, next to this file:
  widget_data.json   put into the page as #widget-data by build.py. "icp": the two scans of the second half of
                     b10_icp_init.py (scans[0] as the fixed target, scans[2] as the source, 0.5 m apart) and their
                     true relative pose, exactly as drive_log() returns them (every double written in full).
                     "drift": the 84 pairs of wheel noise (distance, turn) that drive_log(seed=0) draws, so that the
                     odometry widget replays b05_odom_map.py with another wheel bias and the same noise.
  icp_expected.json  what the Python icp() of R/en/11-slam/icp_tools.py finds on those scans for every first guess
                     the widget's slider offers (heading 0 to 90 degrees off, in steps of 5), an iteration by
                     iteration trace for some of them, the 'did not move' guess, and best_fit_transform() on the data
                     of b07_best_fit.py and on a mirrored point set (the case its matrix D is there for), and the
                     dead-reckoning errors of b05_odom_map.py for four wheel biases.
Nothing in R/en is written: the modules are imported with bytecode writing switched off.
"""

import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
EN = HERE.parent.parent / "en" / "11-slam"
sys.path.insert(0, str(EN))

import numpy as np  # noqa: E402
from drive_data import START_POSE, WHEEL_BIAS, WHEEL_NOISE, drive_log, true_increments  # noqa: E402
from icp_tools import best_fit_transform, icp  # noqa: E402
from pose_tools import chain_poses, matrix_pose, pose_matrix, relative_pose, transform_points, wrap_angle  # noqa: E402
from scipy.spatial import KDTree  # noqa: E402

TARGET, SOURCE = 0, 2            # scan numbers: the 'previous' and the 'current' scan of b10's second experiment
WRONG_DEGREES = list(range(0, 95, 5))
TRACED = [0, 60, 90]         # first guesses whose every iteration is written out
PAIR_LIMIT, MAX_ITER, TOL = 0.5, 60, 1e-6     # the defaults of icp()
BIASES = [0.0, 0.004, 0.006, 0.008]           # wheel biases of the odometry widget's test (0.004 is the class value)
DRIFT_STEPS = [21, 42, 63, 84]                # the steps b05_odom_map.py prints


def pose_error(T: np.ndarray, truth: np.ndarray) -> tuple[float, float]:
    """As in b10_icp_init.py: position error (m) and angle error (deg) of a transform against the true pose."""
    diff = matrix_pose(T) - truth
    return float(np.hypot(diff[0], diff[1])), float(np.rad2deg(abs(wrap_angle(diff[2]))))


def traced_icp(source: np.ndarray, target: np.ndarray, init_T: np.ndarray) -> list[dict]:
    """The loop of icp() once more, keeping what every iteration saw. main() checks that it ends where icp() ends."""
    tree = KDTree(target)
    T = init_T.copy()
    steps = []
    for _ in range(MAX_ITER):
        moved = transform_points(T, source)
        dist, idx = tree.query(moved)
        good = dist < PAIR_LIMIT
        delta = best_fit_transform(moved[good], target[idx[good]])
        steps.append({"mean": float(np.minimum(dist, PAIR_LIMIT).mean()), "kept": int(good.sum()),
                      "idx": [int(i) for i in idx], "T_before": T.tolist()})
        T = delta @ T
        if np.abs(delta - np.eye(3)).max() < TOL:
            break
    steps.append({"T_after": T.tolist()})
    return steps


def wheel_increments_for(bias: float, noise: list) -> np.ndarray:
    """The wheel increments of drive_log() with another bias and the given noise draws (same formulas)."""
    out = []
    for (forward, left, turn), (dist_noise, turn_noise) in zip(true_increments(), noise, strict=True):
        measured_dist = np.hypot(forward, left) + dist_noise
        measured_turn = turn + bias + turn_noise
        out.append([measured_dist * np.cos(measured_turn / 2), measured_dist * np.sin(measured_turn / 2), measured_turn])
    return np.array(out)


def main() -> None:
    true_poses, wheel_increments, scans = drive_log()
    target, source = scans[TARGET], scans[SOURCE]
    truth = relative_pose(true_poses[TARGET], true_poses[SOURCE])

    # the wheel noise of drive_log(seed=0): the same generator, the same order (distance, then turn, per step)
    rng = np.random.default_rng(0)
    noise = [[float(rng.normal(0, WHEEL_NOISE[0])), float(rng.normal(0, WHEEL_NOISE[1]))] for _ in true_increments()]
    if not np.array_equal(wheel_increments_for(WHEEL_BIAS, noise), wheel_increments):
        sys.exit("gen_widget_data.py: the noise draws do not rebuild the wheel increments of drive_log()")
    drift = []
    for bias in BIASES:
        poses = chain_poses(true_poses[0], wheel_increments_for(bias, noise))
        pos_err = np.linalg.norm(poses[:, :2] - true_poses[:, :2], axis=1)
        heading_err = np.rad2deg(np.abs(wrap_angle(poses[:, 2] - true_poses[:, 2])))
        drift.append({"bias": bias, "steps": DRIFT_STEPS, "pos_err": [float(pos_err[k]) for k in DRIFT_STEPS],
                      "heading_err": [float(heading_err[k]) for k in DRIFT_STEPS],
                      "lines": [f"After {k} steps: position error {pos_err[k]:.3f} m, heading error {heading_err[k]:.1f} deg"
                                for k in DRIFT_STEPS]})

    widget = {"icp": {"target": target.tolist(), "source": source.tolist(), "truth": truth.tolist(),
                      "target_scan": TARGET, "source_scan": SOURCE},
              "drift": {"noise": noise, "start": START_POSE.tolist(), "bias": WHEEL_BIAS}}
    (HERE / "widget_data.json").write_text(json.dumps(widget, separators=(",", ":")) + "\n", encoding="utf-8", newline="\n")

    cases = []
    for deg in WRONG_DEGREES:
        guess = pose_matrix(truth + [0, 0, np.deg2rad(deg)])
        T, history = icp(source, target, guess)
        pos, ang = pose_error(T, truth)
        case = {"wrong_deg": deg, "iterations": len(history), "history": history, "T": T.tolist(),
                "pose": matrix_pose(T).tolist(), "pos_err": pos, "ang_err": ang,
                "line": f"  guess with the heading {deg:2d} deg off: position error {pos:.3f} m, angle error {ang:5.2f} deg"}
        if deg in TRACED:
            steps = traced_icp(source, target, guess)
            if not np.array_equal(np.array(steps[-1]["T_after"]), T) or len(steps) - 1 != len(history):
                sys.exit(f"gen_widget_data.py: the traced loop does not end where icp() ends ({deg} deg)")
            case["steps"] = steps
        cases.append(case)

    T, history = icp(source, target)                       # first guess: the robot did not move
    pos, ang = pose_error(T, truth)
    identity = {"iterations": len(history), "history": history, "T": T.tolist(), "pos_err": pos, "ang_err": ang,
                "line": f"  {truth[0]:.2f} m apart: position error {pos:.3f} m, angle error {ang:5.2f} deg"}

    # b07_best_fit.py: pairs known, then pairs shuffled
    rng = np.random.default_rng(0)
    b07_target = rng.uniform(-3, 3, size=(50, 2))
    T_target_source = pose_matrix([0.4, -0.2, np.deg2rad(25)])
    b07_source = transform_points(np.linalg.inv(T_target_source), b07_target)
    b07_source = b07_source + rng.normal(0, 0.02, b07_source.shape)
    T_known = best_fit_transform(b07_source, b07_target)
    shuffled = rng.permutation(50)
    T_shuffled = best_fit_transform(b07_source, b07_target[shuffled])
    b07 = {"source": b07_source.tolist(), "target": b07_target.tolist(), "T": T_known.tolist(),
           "mean_after": float(np.linalg.norm(transform_points(T_known, b07_source) - b07_target, axis=1).mean()),
           "shuffled": [int(i) for i in shuffled], "T_shuffled": T_shuffled.tolist()}

    # a mirrored point set: without the matrix D the SVD answer would be a reflection (determinant -1)
    rng = np.random.default_rng(1)
    m_source = rng.uniform(-1, 1, size=(8, 2))
    m_target = m_source * [-1.0, 1.0] + rng.normal(0, 0.01, (8, 2))
    H = (m_source - m_source.mean(axis=0)).T @ (m_target - m_target.mean(axis=0))
    U, _, Vt = np.linalg.svd(H)
    det_before = float(np.linalg.det(Vt.T @ U.T))
    T_mirror = best_fit_transform(m_source, m_target)
    if det_before > 0 or abs(np.linalg.det(T_mirror[:2, :2]) - 1) > 1e-12:
        sys.exit("gen_widget_data.py: the mirrored set did not exercise the matrix D")
    mirror = {"source": m_source.tolist(), "target": m_target.tolist(), "det_before": det_before, "T": T_mirror.tolist()}

    expected = {"made_with": {"python": sys.version.split()[0], "numpy": np.__version__},
                "pair_limit": PAIR_LIMIT, "max_iter": MAX_ITER, "tol": TOL,
                "n_target": len(target), "n_source": len(source), "truth": truth.tolist(),
                "cases": cases, "identity": identity, "b07": b07, "mirror": mirror,
                "drift": drift, "true_poses": {str(k): true_poses[k].tolist() for k in (0, 24, 60, 84)}}
    (HERE / "icp_expected.json").write_text(json.dumps(expected, separators=(",", ":")) + "\n", encoding="utf-8", newline="\n")

    print(f"scans {TARGET} and {SOURCE}: {len(target)} and {len(source)} points, true relative pose {truth.tolist()}")
    for case in cases:
        print(f"{case['line']}   ({case['iterations']} iterations)")
    print(identity["line"], f"  ({identity['iterations']} iterations, first guess 'did not move')")
    for d in drift:
        print(f"wheel bias {d['bias']}: " + " | ".join(line.replace("After ", "").replace(" steps: position error", ":").replace(" heading error ", " ") for line in d["lines"]))
    print(f"wrote widget_data.json ({(HERE / 'widget_data.json').stat().st_size:,} bytes) and "
          f"icp_expected.json ({(HERE / 'icp_expected.json').stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
