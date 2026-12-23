"""Numbers of the page "마찰 원뿔 그림 풀이" (deck learn1b, pages 33 and 34), from runs of the committed class code.

    python -X utf8 gen_data.py --scratch <empty scratch folder> [--repo <course repository>]
    (numpy, matplotlib and mujoco; last line "OK: ...")

What it does
1. Takes the class files of src/15-manipulation (and the slope example of src/04-mujoco-basics) from the course
   repository's HEAD with git show into <scratch>/class and runs b03, b04, b05, lab2 and b09_slope there. Their printed
   lines go into data.json as printed_class; the numbers of the deck pages 29, 32 and 36 (DECK below, typed once from
   the slides) must be the numbers these runs print.
2. The page shows the English rewrite of these files (robotics/en/15-manipulation). It is copied into <scratch>/en and
   run there: every number it prints must equal the class run's, and the MJCF text its bench_xml() builds must be the
   class function's text, character by character. The code the page quotes (code) is read from that copy.
3. Imports the class modules from <scratch>/class and uses the class bench (build, run, lift) for the runs that the
   class code does not make, each under a key of its own: the frames of the contacts, the largest tangential/normal
   ratio of any contact, the four combinations of cone and impratio, the creep while the box is held still, the box
   pulled sideways, and the recorded runs that the bench figure of section 4 replays.
4. Adds a small bench of this page (a box on a plane, pulled along the plane) for the friction limit by direction.
5. Reads data/rapier.json (check/rapier_slope.mjs) for the slope of section 3.
6. Checks every result against the formula it stands for, and writes data.json. build.py fills the page's {{marks}}
   from it, and test_cone.js compares page.js and the WebAssembly engine with it.

Korean names of the class code appear here only as strings (CLASS_NAMES): the class files are run as they are.
"""
import argparse
import hashlib
import importlib
import json
import math
import os
import platform
import re
import subprocess
import sys
from pathlib import Path

import mujoco
import numpy as np

HERE = Path(__file__).resolve().parent
REPOS = tuple(p for p in (os.environ.get("ROBOTICS_DIR"), "C:/opt/sesac/robotics") if p)  # the course repository: as the environment names it, or on the PC
FOLDER = "src/15-manipulation"
FILES = ["집게.py", "집게시험장면.py", "b03_min_force.py", "b04_slip_sweep.py", "b05_friction_cone.py", "lab2.py"]
SLOPE_FILE = "src/04-mujoco-basics/b09_slope.py"
EN_DIR = HERE.parent / "robotics" / "en" / "15-manipulation"
EN_FILES = {"집게.py": "gripper.py", "집게시험장면.py": "gripper_test_scene.py", "b03_min_force.py": "b03_min_force.py",
            "b04_slip_sweep.py": "b04_slip_sweep.py", "b05_friction_cone.py": "b05_friction_cone.py", "lab2.py": "lab2.py"}
# the class module and its functions and keywords, by the names of the English rewrite
CLASS_NAMES = {"module": "집게시험장면", "bench_xml": "시험대_xml", "make_bench": "만들기", "run_for": "흘려보내기", "lift": "들기",
               "grip_force": "쥐는_힘", "box_mass": "상자_질량", "option": "옵션", "min_grip_force": "최소_쥐는_힘",
               "accel": "가속도"}
HANGUL = re.compile("[\uac00-\ud7a3]")
NUMBER = re.compile(r"[-+]?\d+(?:\.\d+)?")

# ---------------- numbers read on the slides of the deck learn1b, typed once here (page: values)
DECK = {
    # page 29: mass (kg), mu, minimum force, with safety factor 2 (N); last: lifting 0.2 kg at 2 m/s^2
    "p29": {"rows": [[0.2, 1.0, 0.98, 1.96], [0.2, 0.3, 3.27, 6.54], [1.0, 1.0, 4.91, 9.81], [1.0, 0.1, 49.05, 98.10]], "accel2": 1.18},
    # page 32: grip force (N), times the minimum, slip with the default settings, slip in the column "elliptic" (mm)
    "p32": [[0.80, 0.82, 65.0, 65.0], [0.95, 0.97, 65.0, 65.0], [1.00, 1.02, 32.7, 9.8], [1.10, 1.12, 25.4, 0.7],
            [1.50, 1.53, 19.1, 0.6], [3.00, 3.06, 10.5, 0.5], [10.00, 10.19, 6.6, 0.3]],
    # page 34: grip force (N), tangential/normal, angle (deg)
    "p34": [[1.1, 0.89, 41.7], [1.5, 0.65, 33.2], [3.0, 0.33, 18.1]],
    # page 36: grip force, normal, tangential (N), tangential/normal (pad_l)
    "p36": [[1.1, 1.100, 0.981, 0.89], [1.5, 1.500, 0.981, 0.65], [3.0, 3.000, 0.981, 0.33]],
    # pages 30 and 42: acceleration at the start of the lift (m/s^2), g + a, force needed there (N)
    "p42": {"accel": 0.39, "g_plus_a": 10.20, "need": 1.02},
    # page 40: the quiz, and page 39: the lab with a 0.5 kg box
    "p40": {"mass": 0.2, "mu": 0.5, "choices": [0.49, 0.98, 1.96, 3.92], "right": 2},
    "p39": {"mass": 0.5, "mu": 1.0, "grips": [2.0, 2.4, 2.6, 3.0, 5.0]},
    # page 33: end points of the lines, measured in the page drawn 1600 px wide: contact point, end of the force, end of
    # the cone's edge
    "p33_px": {"left": {"contact": [431.5, 576], "force": [583, 313.5], "edge": [228.5, 373]},
               "right": {"contact": [1151.5, 576], "force": [1417, 435], "edge": [948.5, 373]}},
    # page 34: the frame of the plot in the same drawing: the pixels of 0 and 3.5 N across, of 2.5 and -1.5 N down
    "p34_px": {"x": [205, 721.5], "x_n": [0.0, 3.5], "y": [228.5, 570.5], "y_n": [2.5, -1.5]},
    # page 35, left picture: the upper left contact point and the ends of its two lines, "pressing (normal)" and "holding
    # along the face (tangential)"; the face of the box is upright there
    "p35_px": {"contact": [174, 342], "normal": [239.5, 323], "tangential": [188, 277.5]},
}
SETTINGS = [
    {"key": "pyr1", "cone": "pyramidal", "impratio": 1, "option": ""},
    {"key": "ell1", "cone": "elliptic", "impratio": 1, "option": 'cone="elliptic"'},
    {"key": "pyr10", "cone": "pyramidal", "impratio": 10, "option": 'impratio="10"'},
    {"key": "ell10", "cone": "elliptic", "impratio": 10, "option": 'cone="elliptic" impratio="10"'},
]
G = 9.81
MASS, MU, LIFT = 0.2, 1.0, 0.065          # b04_slip_sweep.py
GRIPS = [0.8, 0.95, 1.0, 1.1, 1.5, 3.0, 10.0]
# bytes that the reader fetches when a live figure is started. rapier: over the wire from cdn.jsdelivr.net, measured in the
# browser on 2026-12-23 (rapier3d-compat 0.19.2 616,526, react-three-rapier 2.2.0 8,969, BufferGeometryUtils 7,279).
# mujoco: the size of the two engine files that the site serves under lab/ (MuJoCo 3.17.0); test_cone.js compares them.
DOWNLOADS = {"rapier": 616526 + 8969 + 7279, "mujoco_js": 294732, "mujoco_wasm": 10927842}


def git(repo: str, *args: str) -> str:
    return subprocess.run(["git", "-c", "core.quotepath=false", "-C", repo, *args], check=True, capture_output=True).stdout.decode("utf-8")


def export_class(repo: str, scratch: Path) -> dict:
    """The committed class files into scratch/class; their git blob ids and the last commit that changed each folder."""
    code = scratch / "class"
    code.mkdir(parents=True, exist_ok=False)
    blobs = {}
    for name in [*(f"{FOLDER}/{f}" for f in FILES), SLOPE_FILE]:
        raw = subprocess.run(["git", "-C", repo, "show", f"HEAD:{name}"], check=True, capture_output=True).stdout
        (code / Path(name).name).write_bytes(raw)
        blobs[name] = git(repo, "rev-parse", f"HEAD:{name}").strip()
    last = {}
    for name in blobs:
        commit, date = git(repo, "log", "-1", "--format=%H %cI", "HEAD", "--", name).split()
        last[name] = {"commit": commit, "date": date}
    commit, date = git(repo, "log", "-1", "--format=%H %cI", "HEAD", "--", *(f"{FOLDER}/{f}" for f in FILES[:5])).split()
    return {"folder": FOLDER, "commit": commit, "commit_date": date, "files": blobs, "last_change": last, "dir": code}


def export_english(scratch: Path) -> dict:
    """The English rewrite into scratch/en, with the git blob id of every file."""
    code = scratch / "en"
    code.mkdir(parents=True, exist_ok=False)
    files = {}
    for name in EN_FILES.values():
        raw = (EN_DIR / name).read_bytes()
        (code / name).write_bytes(raw)
        files[name] = hashlib.sha1(b"blob %d\0" % len(raw) + raw).hexdigest()
    return {"folder": "self-study/robotics/en/15-manipulation", "from_class": EN_FILES, "files": files, "dir": code}


def run_script(code: Path, name: str) -> list[str]:
    env = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONDONTWRITEBYTECODE="1", MPLBACKEND="Agg", PYTHONPATH=".")
    done = subprocess.run([sys.executable, "-X", "utf8", name], cwd=code, env=env, capture_output=True, timeout=900, check=False)
    assert done.returncode == 0, f"{name} failed: {done.stderr.decode('utf-8', 'replace')[-800:]}"
    return [line for line in done.stdout.decode("utf-8").splitlines() if line.strip()]


def numbers_of(line: str) -> list[float]:
    return [float(m.group(0)) for m in NUMBER.finditer(line)]


def near(got: float, want: float, tol: float, what: str) -> None:
    assert abs(got - want) <= tol, f"{what}: got {got}, want {want} (tolerance {tol})"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--scratch", required=True, help="an empty folder outside the repositories")
    ap.add_argument("--repo", default=next((r for r in REPOS if Path(r).is_dir()), REPOS[0]), help="the course repository (read only)")
    ap.add_argument("--out", default=str(HERE / "data.json"))
    args = ap.parse_args()
    scratch = Path(args.scratch).resolve()
    assert not scratch.exists() or not any(scratch.iterdir()), "the scratch folder must be empty"
    source, english = export_class(args.repo, scratch), export_english(scratch)
    code, en_code = source.pop("dir"), english.pop("dir")

    # ---------------- 1 and 2: the class scripts, the deck's numbers, the English rewrite
    scripts = {"b03": "b03_min_force.py", "b04": "b04_slip_sweep.py", "b05": "b05_friction_cone.py", "lab2": "lab2.py"}
    printed_class = {k: run_script(code, f) for k, f in scripts.items()} | {"b09_slope": run_script(code, "b09_slope.py")}
    printed = {k: run_script(en_code, f) for k, f in scripts.items()}
    for key, lines in printed.items():
        assert len(lines) == len(printed_class[key]), (key, lines, printed_class[key])
        for en_line, class_line in zip(lines, printed_class[key], strict=True):
            assert numbers_of(en_line) == numbers_of(class_line), (key, en_line, class_line)
            assert not HANGUL.search(en_line), (key, en_line)
    b03, b04, b05 = printed_class["b03"], printed_class["b04"], printed_class["b05"]
    for row, line in zip(DECK["p29"]["rows"], b03[1:5], strict=True):
        assert numbers_of(line)[-3:] == row[1:], ("deck page 29", row, line)
    assert numbers_of(b03[5])[-1] == DECK["p29"]["accel2"]
    for row, line in zip(DECK["p32"], b04[2:], strict=True):
        assert numbers_of(line) == row, ("deck page 32", row, line)
    left = [numbers_of(line.replace("pad_l", "").replace("μ = 1.0", "")) for line in b05 if "pad_l" in line]
    assert left == DECK["p36"], ("deck page 36", left)
    lines_of = {name: (en_code / name).read_text(encoding="utf-8").splitlines() for name in EN_FILES.values()}
    shown = {"gripper": lines_of["gripper.py"], "scene": lines_of["gripper_test_scene.py"], "b03": lines_of["b03_min_force.py"],
             "b04": lines_of["b04_slip_sweep.py"], "b05": lines_of["b05_friction_cone.py"]}
    for key, lines in shown.items():
        assert not any(HANGUL.search(line) for line in lines), key

    # ---------------- the class bench, called with its own names
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(code))
    cls = importlib.import_module(CLASS_NAMES["module"])
    sys.path.insert(0, str(en_code))
    en = importlib.import_module("gripper_test_scene")

    def build(grip: float, option: str, mass: float = MASS):
        kwargs = {CLASS_NAMES["grip_force"]: grip, CLASS_NAMES["box_mass"]: mass, CLASS_NAMES["option"]: option}
        assert getattr(cls, CLASS_NAMES["bench_xml"])(**kwargs) == en.bench_xml(grip_force=grip, box_mass=mass, option=option)
        return getattr(cls, CLASS_NAMES["make_bench"])(**kwargs)

    run_for = getattr(cls, CLASS_NAMES["run_for"])
    lift = getattr(cls, CLASS_NAMES["lift"])
    # the bench as a text with four gaps, for the runs in the reader's browser (section 4): the class function fills the
    # force, the mass and the options itself, and the friction of the two pads is the only "1.0 0.005 0.0001"
    template = en.bench_xml(grip_force="{GRIP}", box_mass="{MASS}", option="{OPTION}")
    assert template.count('friction="1.0 0.005 0.0001"') == 2
    template = template.replace('friction="1.0 0.005 0.0001"', 'friction="{PAD} 0.005 0.0001"')

    def filled(grip: float, mass: float, pad: float, option: str) -> str:
        return template.replace("{GRIP}", str(grip)).replace("{MASS}", str(mass)).replace("{PAD}", str(pad)).replace("{OPTION}", option)
    for s in SETTINGS:
        assert filled(1.1, MASS, 1.0, s["option"]) == en.bench_xml(grip_force=1.1, box_mass=MASS, option=s["option"])

    def close(model, data) -> None:
        data.ctrl[model.actuator("grip").id] = 0.0                 # b04 and b05: close all the way

    def gap(data) -> float:
        return float(data.site("tcp").xpos[2] - data.body("box").xpos[2])

    def lifted(grip: float, option: str, every_step=None, mass: float = MASS):
        """b04's experiment, with a call at every step: grip for 0.5 s, lift 6.5 cm in 1 s, wait 0.5 s."""
        model, data = build(grip, option, mass)
        close(model, data)
        run_for(model, data, 0.5, every_step and (lambda d: every_step(model, d)))
        start = gap(data)
        t0, h0, act = data.time, float(data.ctrl[model.actuator("lift").id]), model.actuator("lift").id

        def step(d) -> None:                                         # the class function lift(), which takes no callback
            s = min(d.time - t0, 1.0)
            d.ctrl[act] = h0 + (LIFT - h0) * (3 * s**2 - 2 * s**3)
            if every_step:
                every_step(model, d)
        run_for(model, data, 1.5, step)
        return model, data, start, (gap(data) - start) * 1000

    force6 = np.zeros(6)

    def pad_contacts(model, data, pad: str) -> list[dict]:
        out = []
        for i in range(data.ncon):
            c = data.contact[i]
            if model.geom(pad).id in (c.geom1, c.geom2):
                mujoco.mj_contactForce(model, data, i, force6)
                frame = np.array(c.frame).reshape(3, 3)
                out.append({"geoms": [model.geom(int(c.geom1)).name, model.geom(int(c.geom2)).name], "frame": frame, "force": force6[:3].copy(),
                            "world": frame.T @ force6[:3], "friction": float(c.friction[0]), "dim": int(c.dim)})
        return out

    def pad_force(model, data, pad: str) -> np.ndarray:
        return sum((c["world"] for c in pad_contacts(model, data, pad)), np.zeros(3))

    # ---------------- b04 again: the slip of every setting, and the largest ratio of any contact force on the way
    sweep, ratios = [], {s["key"]: {"contacts": 0, "worst": 0.0, "worst_pyramid": 0.0, "sliding": 0, "least_sliding": 9.0} for s in SETTINGS}
    grid = {s["key"]: [] for s in SETTINGS}
    creep_rate = {s["key"]: [] for s in SETTINGS}
    for grip in GRIPS:
        for s in SETTINGS:
            seen = ratios[s["key"]]

            def watch(model, data, seen=seen, grip=grip) -> None:
                # below the least grip force the box stays on the table: past 0.5 mm the pads slide along it
                slides = grip < MASS * G / (2 * MU) and gap(data) > 0.5e-3 and data.time > 0.5
                for pad in ("pad_l", "pad_r"):
                    for c in pad_contacts(model, data, pad):
                        n, t1, t2 = c["force"]
                        if slides and n > 0.005:
                            seen["sliding"] += 1
                            size = math.hypot(t1, t2) if model.opt.cone == mujoco.mjtCone.mjCONE_ELLIPTIC else abs(t1) + abs(t2)
                            seen["least_sliding"] = min(seen["least_sliding"], size / (c["friction"] * n))
                        if n > 1e-9:
                            seen["contacts"] += 1
                            seen["worst"] = max(seen["worst"], math.hypot(t1, t2) / (c["friction"] * n))
                            seen["worst_pyramid"] = max(seen["worst_pyramid"], (abs(t1) + abs(t2)) / (c["friction"] * n))
            model, data, _, slip = lifted(grip, s["option"], watch)
            grid[s["key"]].append(slip)
            held = data.site("tcp").xpos[2] - data.body("box").xpos[2] < 0.03 and pad_force(model, data, "pad_l")[2] > 0.5
            before = gap(data)
            run_for(model, data, 1.0)
            creep_rate[s["key"]].append((gap(data) - before) * 1000 if held else None)
        sweep.append({"grip": grip, "times": grip / (MASS * G / (2 * MU)), "default": grid["pyr1"][-1], "elliptic": grid["ell10"][-1]})
    for row, line in zip(sweep, b04[2:], strict=True):
        want = numbers_of(line)
        near(round(row["default"], 1), want[2], 1e-9, f"slip at {row['grip']} N, default settings")
        near(round(row["elliptic"], 1), want[3], 1e-9, f"slip at {row['grip']} N, elliptic and impratio 10")
    for key, seen in ratios.items():
        near(seen["worst"], 1.0, 1e-6, f"largest tangential/(mu normal), {key}")
        if key.startswith("pyr"):
            near(seen["worst_pyramid"], 1.0, 1e-6, f"largest (|t1| + |t2|)/(mu normal), {key}")
        assert seen["sliding"] > 500, key
        near(seen["least_sliding"], 1.0, 1e-3, f"while the pads slide every contact force lies on the edge, {key}")

    # ---------------- b05 again: the three arrows of page 34, with the frames of the contacts
    arrows = []
    frames = None
    for grip in (1.1, 1.5, 3.0):
        model, data = build(grip, SETTINGS[3]["option"])
        close(model, data)
        run_for(model, data, 0.5)
        lift(model, data, 0.03)
        f_l, f_r = pad_force(model, data, "pad_l"), pad_force(model, data, "pad_r")
        n, t = abs(float(f_l[1])), float(np.linalg.norm(f_l[[0, 2]]))
        near(n, grip, 1e-3, "normal force = grip force")
        near(t, MASS * G / 2, 1e-3, "tangential force = half the weight")
        near(abs(float(f_r[1])), n, 1e-6, "both pads press alike")
        arrows.append({"grip": grip, "normal": n, "tangential": t, "ratio": t / n, "angle": math.degrees(math.atan2(t, n)),
                       "margin": math.degrees(math.atan(MU) - math.atan2(t, n)),
                       "world_l": [float(x) for x in f_l], "world_r": [float(x) for x in f_r]})
        if grip == 1.5:
            cl, cr = pad_contacts(model, data, "pad_l"), pad_contacts(model, data, "pad_r")
            assert all(c["geoms"][1] == "box" for c in cl + cr), "the box is the second geom: the forces act on the box"
            assert all(np.allclose(c["frame"], cl[0]["frame"], atol=1e-6) for c in cl) and all(np.allclose(c["frame"], cr[0]["frame"], atol=1e-6) for c in cr)
            clean = [[[round(float(x)) for x in row] for row in c[0]["frame"]] for c in (cl, cr)]
            assert all(np.allclose(np.array(a), c[0]["frame"], atol=1e-6) for a, c in zip(clean, (cl, cr), strict=True)), "the frames lie along the world axes"
            frames = {"per_pad": len(cl), "left": clean[0], "right": clean[1], "one_normal": float(cl[0]["force"][0]), "one_tangential": float(np.hypot(*cl[0]["force"][1:]))}
    for a, d in zip(arrows, DECK["p34"], strict=True):
        near(round(a["ratio"], 2), d[1], 1e-9, "page 34, tangential/normal")
        near(round(a["angle"], 1), d[2], 1e-9, "page 34, angle")
    assert frames is not None and frames["per_pad"] == 4
    # gravity (world z) lies along the first tangent axis of both pads, an edge of the pyramid
    assert abs(frames["left"][1][2]) == 1 and abs(frames["right"][1][2]) == 1

    # ---------------- the recorded runs of the bench figure (section 4): one row every 20 ms
    every = 10
    replay = {"dt": every * 0.002, "grips": [g for g in GRIPS if g < 5], "keys": ["pyr1", "ell10"], "runs": {}}
    for s in (SETTINGS[0], SETTINGS[3]):
        for grip in replay["grips"]:
            rows, count = [], [0]

            def record(model, data, rows=rows, count=count) -> None:
                if count[0] % every == 0:
                    f_l, f_r = pad_force(model, data, "pad_l"), pad_force(model, data, "pad_r")
                    assert abs(f_l[1] + f_r[1]) < 2e-3 and abs(f_l[2] - f_r[2]) < 2e-3 and abs(f_l[0]) < 1e-3, "both pads carry the same"
                    rows.append([float(data.joint("finger_l").qpos[0] + data.joint("finger_r").qpos[0]), float(data.site("tcp").xpos[2]) - 0.425,
                                 gap(data), abs(float(f_l[1])), float(f_l[2])])
                count[0] += 1
            model, data, start, slip = lifted(grip, s["option"], record)
            record(model, data) if count[0] % every == 0 else None
            finger, height, gaps, normal, tangential = (np.array(c) for c in zip(*rows, strict=True))
            replay["runs"][f"{s['key']}/{grip}"] = {
                "width": [round(float(x), 5) for x in finger], "lift": [round(float(x), 5) for x in height],
                "slip": [round((float(x) - start) * 1000, 3) for x in gaps], "n": [round(float(x), 3) for x in normal],
                "t": [round(float(x), 3) for x in tangential], "gap0": round(start * 1000, 3), "end": round(slip, 6)}
            near(replay["runs"][f"{s['key']}/{grip}"]["slip"][-1], slip, 1e-3, "the last row is the end of the run")
    replay["n"] = len(replay["runs"]["pyr1/1.1"]["n"])

    # ---------------- creep: the box held still for 3 s after the lift (section 5)
    creep = {"grips": [1.5, 3.0, 10.0], "dt": 0.05, "lift_end": 1.5, "runs": {}, "rate": {}}
    for grip in creep["grips"]:
        for s in SETTINGS:
            rows = [0.0]
            model, data = build(grip, s["option"])
            close(model, data)
            run_for(model, data, 0.5)
            start, t0, act = gap(data), data.time, model.actuator("lift").id
            for _ in range(90):
                run_for(model, data, 0.05, lambda d, t0=t0, act=act: d.ctrl.__setitem__(act, LIFT * (3 * min(d.time - t0, 1.0)**2 - 2 * min(d.time - t0, 1.0)**3)))
                rows.append((gap(data) - start) * 1000)
            key = f"{s['key']}/{grip}"
            creep["runs"][key] = [round(x, 3) for x in rows]
            if rows[-1] < 60:
                creep["rate"][key] = (rows[90] - rows[40]) / 2.5
                near(creep["rate"][key], (rows[90] - rows[65]) / 1.25, 0.02 * creep["rate"][key] + 1e-3, f"the creep of {key} is steady")
            near(rows[30], grid[s["key"]][GRIPS.index(grip)], 1e-6, "the creep run is b04's run, held longer")
            assert all(x > -0.01 for x in rows[21:]), "after the lift no slip is negative"
    creep["ahead"] = -min(min(v) for v in creep["runs"].values())  # largest negative slip on the way up (mm), a rounding of the time step
    assert 0 < creep["ahead"] < 0.35

    # ---------------- the box pulled sideways with a force equal to its weight, both cones with impratio 10 (section 5)
    side = {"grip": 1.6, "pull": MASS * G, "need": math.hypot(MASS * G / 2, MASS * G / 2), "need_pyramid": MASS * G, "runs": {}}
    for s in (SETTINGS[2], SETTINGS[3]):
        model, data = build(side["grip"], s["option"])
        close(model, data)
        run_for(model, data, 0.5)
        lift(model, data, 0.03)
        p0, t0 = data.body("box").xpos.copy(), data.time
        data.xfrc_applied[model.body("box").id, 0] = side["pull"]
        run = side["runs"][s["key"]] = {"above_table": float(p0[2] - 0.4 - 0.025), "landed": None}
        table = {model.geom("box").id, model.geom("table").id}

        def moved(data, p0=p0) -> float:
            d = (data.body("box").xpos - p0) * 1000
            return float(np.hypot(d[0], d[2]))

        def fall(data, t0=t0, run=run, table=table) -> None:             # the first step at which the box touches the table
            if run["landed"] is None and any({int(c.geom1), int(c.geom2)} == table for c in data.contact[:data.ncon]):
                run["landed"] = {"after": float(data.time - t0), "moved": moved(data)}
        run_for(model, data, 0.2, fall)
        run |= {"moved": moved(data), "pad_contacts": sum(len(pad_contacts(model, data, pad)) for pad in ("pad_l", "pad_r"))}
    ell, pyr = side["runs"]["ell10"], side["runs"]["pyr10"]
    assert side["need"] < side["grip"] < side["need_pyramid"], "the cone can hold the pull and the pyramid cannot"
    assert ell["landed"] is None and ell["moved"] < 1 and pyr["landed"] and pyr["landed"]["after"] < 0.2 and pyr["landed"]["moved"] > 30
    assert ell["pad_contacts"] == pyr["pad_contacts"] == 8, "the box is still between the pads in both runs"

    # ---------------- the friction limit by direction: a box on a plane, mu = 1, pulled along the plane (section 5)
    def plane_xml(option: str) -> str:
        return f"""<mujoco><option timestep="0.002" integrator="implicitfast" {option}/><worldbody>
<geom name="floor" type="plane" size="5 5 0.1" friction="1 0.005 0.0001"/>
<body name="box" pos="0 0 0.025"><joint type="slide" axis="1 0 0"/><joint type="slide" axis="0 1 0"/><joint type="slide" axis="0 0 1"/>
<geom name="box" type="box" size="0.04 0.04 0.025" mass="{MASS}" friction="1 0.005 0.0001"/></body></worldbody></mujoco>"""

    def holds(model, angle: float, pull: float) -> bool:
        """Pulled for 1 s at `angle` from the contact axis (world y): is it still slower than 3 cm/s?"""
        data = mujoco.MjData(model)
        for _ in range(150):
            mujoco.mj_step(model, data)
        data.xfrc_applied[model.body("box").id, :2] = pull * np.array([-math.sin(angle), math.cos(angle)])
        for _ in range(500):
            mujoco.mj_step(model, data)
        return math.hypot(data.qvel[0], data.qvel[1]) < 0.03
    limit = {"deg": [7.5 * k for k in range(13)], "mu": 1.0, "rule": "slower than 3 cm/s after 1 s", "cone": [], "pyramid": []}
    weight = MASS * G
    for name, option in (("pyramid", ""), ("cone", 'cone="elliptic"')):
        model = mujoco.MjModel.from_xml_string(plane_xml(option))
        for deg in limit["deg"]:
            lo, hi = 0.3 * weight, 1.3 * weight
            for _ in range(11):
                mid = (lo + hi) / 2
                lo, hi = (mid, hi) if holds(model, math.radians(deg), mid) else (lo, mid)
            limit[name].append((lo + hi) / 2 / weight)
    inside = [1 / (abs(math.cos(math.radians(a))) + abs(math.sin(math.radians(a)))) for a in limit["deg"]]
    for got, want in zip(limit["pyramid"], inside, strict=True):
        near(got, want, 0.006, "the pyramid's limit is the square whose corners touch the circle")
    for got in limit["cone"]:
        near(got, 1.0, 0.006, "the cone's limit is a circle")
    limit["inscribed"] = inside
    limit["worst"] = min(limit["pyramid"])

    # ---------------- the formula 2 mu N >= m(g + a)
    b03_ns: dict = {"__name__": "class_b03"}
    saved = sys.stdout
    try:
        sys.stdout = open(os.devnull, "w", encoding="utf-8")  # noqa: SIM115  the file prints its table when it is run
        exec(compile((code / "b03_min_force.py").read_text(encoding="utf-8"), "b03", "exec"), b03_ns)  # noqa: S102  the class file as it is
    finally:
        sys.stdout.close()
        sys.stdout = saved
    min_force = b03_ns[CLASS_NAMES["min_grip_force"]]
    accel0 = 6 * LIFT / 1.0**2                                     # smoothstep 3s^2 - 2s^3 at s = 0, lifted in 1 s
    need = {
        "base": min_force(MASS, MU), "accel0": accel0, "at_start": min_force(MASS, MU, **{CLASS_NAMES["accel"]: accel0}),
        "examples": [{"mass": r[0], "mu": r[1], "force": min_force(r[0], r[1])} for r in DECK["p29"]["rows"]],
        "accel2": min_force(MASS, MU, **{CLASS_NAMES["accel"]: 2.0}),
        "quiz40": min_force(DECK["p40"]["mass"], DECK["p40"]["mu"]), "lab39": min_force(DECK["p39"]["mass"], DECK["p39"]["mu"]),
    }
    near(round(accel0, 2), DECK["p42"]["accel"], 1e-9, "page 42, acceleration at the start")
    near(round(G + accel0, 2), DECK["p42"]["g_plus_a"], 1e-9, "page 42, g + a")
    near(round(need["at_start"], 2), DECK["p42"]["need"], 1e-9, "page 42, force at the start")
    near(round(need["quiz40"], 2), DECK["p40"]["choices"][DECK["p40"]["right"]], 1e-9, "page 40")
    # what Coulomb's law alone gives for 1.00 N: the box slides from the start until it is as fast as the fingers again
    slack = 2 * MU * 1.0 / MASS - G                                # the largest upward acceleration friction can give (m/s^2)
    dt, v, d, t = 1e-5, 0.0, 0.0, 0.0
    while t < 1.0:
        v += (LIFT * (6 - 12 * t) - slack) * dt
        if v < 0:
            break
        d += v * dt
        t += dt
    ideal = {"grip": 1.0, "slack": slack, "slip": d * 1000, "until": t}

    # ---------------- page 33's two lines, and the slope
    px = {}
    for side_name, p in DECK["p33_px"].items():
        cx, cy = p["contact"]
        px[side_name] = {k: math.degrees(math.atan2(abs(p[k][0] - cx), cy - p[k][1])) for k in ("force", "edge")}
    near(px["left"]["edge"], 45, 0.2, "page 33 draws mu = 1")
    near(px["left"]["force"], 30, 0.2, "page 33, left line")
    near(px["right"]["force"], 62, 0.2, "page 33, right line")
    f = DECK["p34_px"]
    per_x, per_y = (f["x"][1] - f["x"][0]) / (f["x_n"][1] - f["x_n"][0]), (f["y"][1] - f["y"][0]) / (f["y_n"][0] - f["y_n"][1])
    p34 = {"px_per_n": [per_x, per_y], "drawn_edge": math.degrees(math.atan2(per_y, per_x)),
           "drawn": [math.degrees(math.atan2(a["tangential"] * per_y, a["normal"] * per_x)) for a in arrows]}
    f = DECK["p35_px"]
    (cx, cy), (nx, ny), (tx, ty) = f["contact"], f["normal"], f["tangential"]
    p35 = {"normal_off": math.degrees(math.atan2(abs(ny - cy), abs(nx - cx))), "tangential_off": math.degrees(math.atan2(abs(tx - cx), abs(ty - cy)))}
    near(p35["normal_off"], 16.2, 0.3, "page 35 draws the normal force off the normal")
    near(p35["tangential_off"], 12.3, 0.4, "page 35 draws the tangential force off the face")
    rapier = json.loads((HERE / "data" / "rapier.json").read_text(encoding="utf-8"))
    slope_lines = [numbers_of(line) for line in printed_class["b09_slope"]]
    slope = {"rapier": rapier, "class_deg": 20, "class_tan": slope_lines[0][1],
             "class_rows": [{"mu": r[0], "moved": r[2], "formula": r[-1]} for r in slope_lines[1:]]}
    assert slope["class_rows"][1]["mu"] < math.tan(math.radians(20)) < slope["class_rows"][2]["mu"]

    # ---------------- single numbers that a sentence of the page needs
    lab2 = [dict(zip(("grip", "times", "slip"), numbers_of(line), strict=True)) for line in printed_class["lab2"][1:]]
    assert [r["grip"] for r in lab2] == DECK["p39"]["grips"], "page 39, the grip forces of the lab"
    assert lab2[1]["slip"] == 65.0 > lab2[2]["slip"] and lab2[1]["grip"] < need["lab39"] < lab2[2]["grip"], "page 39, the edge lies between 2.4 and 2.6 N"
    # the same lab with MuJoCo's default setting (sections 5 and 8). top: how far the box rose (m); out: the time after the start
    # of the lift at which a box that had risen left the pads (s); most: the largest tangential / (mu normal) while it slid
    lab2_default = []
    for grip, row in zip(DECK["p39"]["grips"], lab2, strict=True):
        path = []

        def follow(model, data, path=path, grip=grip) -> None:
            y, z = pad_force(model, data, "pad_l")[1:]
            path.append((float(data.time) - 0.5, float(data.body("box").xpos[2]), gap(data), abs(y), z))
        _, _, start, slip = lifted(grip, SETTINGS[0]["option"], follow, DECK["p39"]["mass"])
        _, _, _, again = lifted(grip, SETTINGS[3]["option"], None, DECK["p39"]["mass"])
        near(again, row["slip"], 0.05 + 1e-9, f"page 39, {grip} N with the class setting, as lab2.py prints it")
        rest = next(z for t, z, *_ in path if t >= -1e-9)
        slid = [t / (MU * n) for _, _, g, n, t in path if n > 0.02 and 0.95e-3 < g - start < 45e-3]
        touch = max(t for t, *_, n, _ in path if n > 0.02)
        top = max(z for _, z, *_ in path) - rest
        lab2_default.append({"grip": grip, "slip": slip, "top": top, "out": touch if top > 2e-3 and path[-1][3] < 0.02 else None, "most": max(slid)})
    lost = [r["grip"] for r in lab2_default if r["out"] is not None]
    assert lost == [2.6, 3.0] and all(r["slip"] > 60 for r in lab2_default[:4]) and lab2_default[4]["slip"] < 25, "page 39 with the default setting: lifted and lost at 2.6 and 3.0 N"
    derived = {
        "safe2_angle": math.degrees(math.atan(MU / 2)),            # the arrow at twice the least grip force, mu = 1
        "diag_share": 1 / math.sqrt(2),                            # the pyramid's share of mu N halfway between two edges
        "diag_angle": math.degrees(math.atan(MU / math.sqrt(2))),  # and its half angle there
        "mu05_angle": math.degrees(math.atan(0.5)), "mu03_angle": math.degrees(math.atan(0.3)),
        "mu05_below": math.floor(math.degrees(math.atan(0.5))), "mu05_above": math.ceil(math.degrees(math.atan(0.5))),
        "side_pyramid": side["grip"] / math.sqrt(2),               # what the pyramid gives a pull at 45 degrees (N)
        "root2": math.sqrt(2),
        "slip_ratio": grid["pyr1"][3] / grid["ell10"][3], "ell_cone_only": grid["ell1"][3] / grid["ell10"][3],
        "mujoco_mb": (DOWNLOADS["mujoco_js"] + DOWNLOADS["mujoco_wasm"]) / 1e6, "rapier_mb": DOWNLOADS["rapier"] / 1e6,
    }

    # ---------------- the result
    data = {
        "made": __import__("datetime").datetime.now().astimezone().isoformat(timespec="seconds"),
        "python": platform.python_version(), "numpy": np.__version__, "mujoco": mujoco.__version__,
        "source": source | {"en": english}, "deck": DECK, "p33": px, "p34": p34, "p35": p35,
        "params": {"g": G, "mass": MASS, "mu": MU, "lift": LIFT, "lift_s": 1.0, "wait_s": 0.5, "grip_s": 0.5, "pad_mu": 1.0, "box_mu": 0.5,
                   "finger_max": 0.04, "box_half": [0.04, 0.025, 0.025], "table_z": 0.4, "tcp0": 0.425, "timestep": 0.002},
        "weight": MASS * G, "half": MASS * G / 2, "half_angle": math.degrees(math.atan(MU)),
        "angle_at": {f"{g:g}": math.degrees(math.atan2(MASS * G / 2, g)) for g in GRIPS}, "settings": SETTINGS, "grips": GRIPS,
        "arrows": arrows, "frames": frames, "sweep": sweep, "grid": grid, "creep_rate": creep_rate, "ratios": ratios,
        "contacts_seen": sum(r["contacts"] for r in ratios.values()), "replay": replay, "creep": creep, "side": side, "limit": limit,
        "need": need, "ideal": ideal, "slope": slope, "lab2": lab2, "lab2_default": lab2_default, "derived": derived, "downloads": DOWNLOADS, "bench_template": template, "code": shown, "printed": printed, "printed_class": printed_class,
    }
    Path(args.out).write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(f"b04 again: {data['contacts_seen']:,} pad contacts, largest tangential/(mu normal) {max(r['worst'] for r in ratios.values()):.9f}")
    print("slip (mm) by setting: " + "; ".join(f"{k} " + " ".join(f"{x:.1f}" for x in v) for k, v in grid.items()))
    print("creep (mm/s): " + "; ".join(f"{k} " + " ".join("-" if x is None else f"{x:.3f}" for x in v) for k, v in creep_rate.items()))
    print("friction limit of the pyramid by direction: " + " ".join(f"{x:.3f}" for x in limit["pyramid"]))
    print(f"OK: {Path(args.out).name}, MuJoCo {mujoco.__version__}, class code {source['commit'][:7]}, deck pages 29, 32, 34, 36, 40 and 42 reproduced, "
          f"{len(replay['runs'])} recorded runs of {replay['n']} rows")


if __name__ == "__main__":
    main()
