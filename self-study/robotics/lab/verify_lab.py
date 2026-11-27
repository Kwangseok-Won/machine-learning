"""Check the lab kit's data against runs of our own, and write the reference files that test_lab.js uses.

Run with a Python that has mujoco and numpy (the scratch environment of ch4/STATE.md, MuJoCo 4.0.1):

    python verify_lab.py --work <empty scratch folder> [--class-code <copy of the class b09_q_effect.py>]

1. Records every chapter-4 English example that has a class 3D recording (recorder.py) and compares scene count,
   frame count, timestep, times and qpos with the class recording (MuJoCo 3.17.0 on the class server).
2. Writes verify/ref_b15.json, ref_b19.json (our English code run with this MuJoCo), ref_b10.json (the English
   b10 functions on a grid of targets), ref_b09.json (the textbook's 1-D Kalman filter in numpy) and checks
   data/rng.json against numpy.
3. With --class-code, runs a copy of the class b09_q_effect.py (isolated mode) and saves its output.
"""
import argparse
import ast
import base64
import json
import os
import shutil
import struct
import subprocess
import sys
from pathlib import Path

import mujoco
import numpy as np

HERE = Path(__file__).resolve().parent
ROBOTICS = HERE.parent
EN = ROBOTICS / "en"
DATA = HERE / "data"
OUT = HERE / "verify"


def f32(text: str) -> np.ndarray:
    raw = base64.b64decode(text)
    return np.array(struct.unpack(f"<{len(raw) // 4}f", raw), dtype=np.float64)


def compare_recording(ours: dict, theirs: dict) -> dict:
    row = {"scenes": [len(theirs["scenes"]), len(ours["scenes"])], "per_scene": []}
    for a, b in zip(theirs["scenes"], ours["scenes"], strict=False):  # counts are compared above
        ma, mb = theirs["models"][a["model"]], ours["models"][b["model"]]
        item = {"frames": [a["frames"], b["frames"]], "timestep": [ma["timestep"], mb["timestep"]],
                "nq": [ma["nq"], mb["nq"]], "ngeom": [ma["ngeom"], mb["ngeom"]], "funcs": [a["funcs"], b["funcs"]]}
        n = min(a["frames"], b["frames"])
        if n:
            item["t_max_diff"] = float(np.max(np.abs(np.array(a["t"][:n]) - np.array(b["t"][:n]))))
            if ma["nq"] == mb["nq"] and ma["nq"]:
                qa, qb = f32(a["qpos"]).reshape(-1, ma["nq"]), f32(b["qpos"]).reshape(-1, mb["nq"])
                item["final_qpos"] = [qa[a["frames"] - 1].tolist(), qb[b["frames"] - 1].tolist()]
                item["final_qpos_max_diff"] = float(np.max(np.abs(qa[n - 1] - qb[n - 1])))
                item["qpos_max_diff"] = float(np.max(np.abs(qa[:n] - qb[:n])))
            if ma["ngeom"] == mb["ngeom"]:
                xa, xb = f32(a["xpos"]).reshape(-1, ma["ngeom"] * 3), f32(b["xpos"]).reshape(-1, mb["ngeom"] * 3)
                item["xpos_max_diff"] = float(np.max(np.abs(xa[:n] - xb[:n])))
        row["per_scene"].append(item)
    return row


def record_chapter4(work: Path) -> list:
    lessons = json.loads((DATA / "lessons.json").read_text(encoding="utf-8"))
    folder = EN / "04-mujoco-basics"
    run_dir = work / "ch4"
    if run_dir.exists():
        shutil.rmtree(run_dir)
    run_dir.mkdir(parents=True)
    for path in folder.glob("*.py"):
        shutil.copy2(path, run_dir / path.name)
    shutil.copy2(HERE / "recorder.py", run_dir / "lab_recorder.py")
    env = dict(os.environ, MPLBACKEND="Agg", PYTHONDONTWRITEBYTECODE="1", PYTHONIOENCODING="utf-8")
    rows = []
    for e in lessons["examples"]:
        if e["folder"] != "04-mujoco-basics" or not e["recording"]:
            continue
        name = Path(e["en_file"]).name
        out = run_dir / "recording.json"
        if out.exists():
            out.unlink()
        run = subprocess.run([sys.executable, "lab_recorder.py", name], cwd=run_dir, env=env,
                             capture_output=True, text=True, encoding="utf-8", timeout=600, check=False)
        row = {"example": e["file"], "english": name, "exit_code": run.returncode}
        if run.returncode != 0 or not out.exists():
            row["error"] = (run.stderr or "")[-400:]
        else:
            ours = json.loads(out.read_text(encoding="utf-8"))
            theirs = json.loads((DATA / e["recording"]["file"]).read_text(encoding="utf-8"))
            row.update(compare_recording(ours, theirs))
        rows.append(row)
        print(summary_line(row))
    return rows


def summary_line(row: dict) -> str:
    if "error" in row:
        return f"{row['english']:<28} ERROR {row['error'][-160:]!r}"
    frames = ";".join(f"{s['frames'][0]}/{s['frames'][1]}" for s in row["per_scene"])
    q = max((s.get("final_qpos_max_diff", 0.0) for s in row["per_scene"]), default=0.0)
    qa = max((s.get("qpos_max_diff", 0.0) for s in row["per_scene"]), default=0.0)
    x = max((s.get("xpos_max_diff", 0.0) for s in row["per_scene"]), default=0.0)
    t = max((s.get("t_max_diff", 0.0) for s in row["per_scene"]), default=0.0)
    same_dt = all(s["timestep"][0] == s["timestep"][1] for s in row["per_scene"])
    return (f"{row['english']:<28} scenes {row['scenes'][0]}/{row['scenes'][1]} frames {frames} "
            f"timestep {'same' if same_dt else 'DIFFERENT'} t {t:.1e} final qpos {q:.2e} all qpos {qa:.2e} xpos {x:.2e}")


def load_functions(path: Path, names: set, globals_: dict) -> dict:
    """Execute only the named top-level assignments and function definitions of an English example."""
    tree = ast.parse(path.read_text(encoding="utf-8"))

    def assigned(node: ast.AST) -> set:
        if not isinstance(node, ast.Assign):
            return set()
        found = set()
        for target in node.targets:
            parts = target.elts if isinstance(target, ast.Tuple) else [target]
            found |= {getattr(part, "id", "") for part in parts}
        return found

    keep = [node for node in tree.body
            if (isinstance(node, ast.FunctionDef) and node.name in names) or assigned(node) & names]
    namespace = dict(globals_)
    exec(compile(ast.Module(body=keep, type_ignores=[]), str(path), "exec"), namespace)  # noqa: S102 (our own English file)
    return namespace


def ref_b15() -> dict:
    ns = load_functions(EN / "04-mujoco-basics" / "b15_position_kp.py", {"xml", "response"}, {"mujoco": mujoco, "np": np})
    cases = [{"target_deg": 60, "kps": [5, 20, 100], "dampratio": "1", "duration": 3.0},
             {"target_deg": 90, "kps": [10, 50, 200], "dampratio": "0.5", "duration": 2.0}]
    out = []
    for case in cases:
        runs = []
        for kp in case["kps"]:
            times, undamped = ns["response"](f'kp="{kp}"', case["target_deg"], case["duration"])
            _, damped = ns["response"](f'kp="{kp}" dampratio="{case["dampratio"]}"', case["target_deg"], case["duration"])
            runs.append({"kp": kp, "steps": len(times), "t_last": times[-1],
                         "undamped_every10": undamped[::10].tolist(), "damped_every10": damped[::10].tolist(),
                         "undamped_min": float(undamped.min()), "undamped_max": float(undamped.max()),
                         "damped_last": float(damped[-1])})
        out.append({"case": case, "runs": runs})
    return {"mujoco": mujoco.__version__, "cases": out}


def ref_b19() -> dict:
    source = (EN / "04-mujoco-basics" / "b19_timestep.py").read_text(encoding="utf-8")
    xml = load_functions(EN / "04-mujoco-basics" / "b19_timestep.py", {"xml"}, {})["xml"]
    assert 'stiffness="10000"' in xml and 'mass="1"' in xml and "data.qpos[0] = 0.1" in source
    cases = [{"dts": [0.002, 0.019, 0.021], "stiffness": 10000, "mass": 1, "x0": 0.1, "duration": 0.5},
             {"dts": [0.005, 0.0099, 0.0101], "stiffness": 40000, "mass": 1, "x0": 0.05, "duration": 0.3},
             {"dts": [0.01, 0.02, 0.03], "stiffness": 2000, "mass": 2.5, "x0": 0.2, "duration": 1.0}]
    out = []
    for case in cases:
        model_xml = xml.replace('stiffness="10000"', f'stiffness="{case["stiffness"]}"').replace(
            '<geom type="sphere" size="0.05" mass="1"/>', f'<geom type="sphere" size="0.05" mass="{case["mass"]}"/>')
        runs = []
        for dt in case["dts"]:
            model = mujoco.MjModel.from_xml_string(model_xml.replace("{dt}", str(dt)))
            data = mujoco.MjData(model)
            data.qpos[0] = case["x0"]
            times, positions = [0.0], [case["x0"]]
            while data.time < case["duration"]:
                mujoco.mj_step(model, data)
                times.append(data.time)
                positions.append(data.qpos[0])
            runs.append({"dt": dt, "steps": len(times), "x": positions, "farthest": float(np.max(np.abs(positions)))})
        out.append({"case": case, "omega": float(np.sqrt(case["stiffness"] / case["mass"])), "runs": runs})
    return {"mujoco": mujoco.__version__, "cases": out}


def ref_b10() -> dict:
    path = EN / "03-kinematics" / "b10_ik2_analytic.py"
    out = []
    for upper, fore in [(0.4, 0.3), (0.3, 0.3), (0.25, 0.45), (0.6, 0.1)]:
        ns = load_functions(path, {"tip", "inverse_kinematics2"}, {"np": np, "UPPER_ARM": upper, "FOREARM": fore})
        for x in np.round(np.arange(-0.8, 0.81, 0.1), 2):
            for y in np.round(np.arange(-0.8, 0.81, 0.2), 2):
                target = (float(x), float(y))
                sols = ns["inverse_kinematics2"](*target)
                out.append({"links": [upper, fore], "target": list(target),
                            "solutions": [[float(s), float(e)] for s, e in sols],
                            "errors": [float(np.linalg.norm(ns["tip"](s, e) - target)) for s, e in sols]})
        # the reach limits: fully stretched and fully folded
        for r in (upper + fore, abs(upper - fore)):
            sols = ns["inverse_kinematics2"](r, 0.0)
            out.append({"links": [upper, fore], "target": [r, 0.0], "solutions": [[float(s), float(e)] for s, e in sols],
                        "errors": [float(np.linalg.norm(ns["tip"](s, e) - (r, 0.0))) for s, e in sols]})
    return {"numpy": np.__version__, "cases": out}


def kalman(seed: int, noise_sigma: float, r_sigma: float, after: float, qs: list) -> dict:
    """The textbook's 1-D Kalman filter (section 8.3), written out in English for the reference."""
    r = r_sigma**2
    truth = np.where(np.arange(200) < 100, 1.0, after)
    measured = truth + np.random.default_rng(seed).normal(0, noise_sigma, 200)
    runs = []
    for q in qs:
        x, p, estimates, gains = 0.0, 100.0, [], []
        for z in measured:
            p = p + q
            k = p / (p + r)
            x = x + k * (z - x)
            p = (1 - k) * p
            estimates.append(x)
            gains.append(k)
        error = np.abs(np.array(estimates[100:]) - after)
        inside = bool((error < 0.01).any())
        runs.append({"q": q, "estimates": estimates, "gains": gains, "final_gain": gains[-1],
                     "catch_up": int(np.argmax(error < 0.01) + 1) if inside else None,
                     "spread": float(np.std(estimates[160:])) if inside else None})
    return {"seed": seed, "noise_sigma": noise_sigma, "r_sigma": r_sigma, "after": after,
            "measured": measured.tolist(), "runs": runs}


def ref_b09() -> dict:
    cases = [kalman(0, 0.02, 0.02, 0.8, [0.0, 1e-6, 1e-5, 1e-4, 1e-3]),
             kalman(7, 0.05, 0.01, 0.95, [0.0, 2e-6, 5e-5, 1e-3, 1e-2]),
             kalman(20, 0.004, 0.1, 0.5, [0.0, 1e-8, 1e-7, 1e-6, 1e-5])]
    return {"numpy": np.__version__, "cases": cases}


def check_rng() -> str:
    data = json.loads((DATA / "rng.json").read_text(encoding="utf-8"))["seeds"]
    bad = [seed for seed, values in data.items()
           if np.random.default_rng(int(seed)).standard_normal(len(values)).tolist() != values]
    return "rng.json equals numpy default_rng(seed).standard_normal(200) for seeds " + (
        f"0 to {len(data) - 1}" if not bad else f"except {bad}")


def run_class_b09(path: Path, work: Path) -> str:
    run_dir = work / "class_b09"
    run_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(path, run_dir / "b09_q_effect.py")
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PYTHONIOENCODING="utf-8")
    run = subprocess.run([sys.executable, "-I", "-X", "utf8", "b09_q_effect.py"], cwd=run_dir, env=env, capture_output=True,
                         text=True, encoding="utf-8", timeout=120, check=True)
    return run.stdout


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--work", required=True, help="scratch folder for the runs (outside the repository)")
    parser.add_argument("--class-code", help="a copy of the class 08-kalman/b09_q_effect.py from the lab zip")
    parser.add_argument("--skip-recordings", action="store_true")
    args = parser.parse_args()
    work = Path(args.work).resolve()
    if ROBOTICS in work.parents:
        sys.exit("verify_lab.py: --work must be outside the repository")
    OUT.mkdir(exist_ok=True)
    print(f"python {sys.version.split()[0]}, mujoco {mujoco.__version__}, numpy {np.__version__}")
    if not args.skip_recordings:
        rows = record_chapter4(work)
        (OUT / "recordings_ch4.json").write_text(json.dumps(
            {"mujoco_ours": mujoco.__version__, "mujoco_class": "3.17.0", "rows": rows}, indent=1), encoding="utf-8")
        (OUT / "recordings_ch4.txt").write_text("\n".join(summary_line(r) for r in rows) + "\n", encoding="utf-8")
    for name, make in (("ref_b15.json", ref_b15), ("ref_b19.json", ref_b19), ("ref_b10.json", ref_b10),
                       ("ref_b09.json", ref_b09)):
        (OUT / name).write_text(json.dumps(make()), encoding="utf-8")
        print("wrote verify/" + name)
    print(check_rng())
    if args.class_code:
        text = run_class_b09(Path(args.class_code), work)
        (OUT / "b09_q_effect.class_code_run.txt").write_text(
            f"# Output of the class file 08-kalman/b09_q_effect.py (lab zip copy), run on this PC with numpy {np.__version__}\n"
            + text, encoding="utf-8")
        print("wrote verify/b09_q_effect.class_code_run.txt")
    print("OK")


if __name__ == "__main__":
    main()
