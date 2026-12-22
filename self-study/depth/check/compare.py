"""Stage depth:check. Compare every {{path|format}} mark of depth/content/*.html: the text that build.py makes from
depth/data.json against the text made from the check stage's own values (mine.json, written by recheck.py without
gen_data.py and without data.json). One line per mark, then a summary; the last line is "OK: <n> marks compared".
Also runs careful.py on the small cases and on the class example.

    <python with numpy> -X utf8 check/compare.py <depth folder> <folder with the class files>
"""
import importlib.util
import json
import math
import re
import sys
from pathlib import Path

import numpy as np

DEPTH = Path(sys.argv[1])
CLASS_DIR = Path(sys.argv[2]).resolve()
HERE = Path(__file__).resolve().parent
data = json.loads((DEPTH / "data.json").read_text(encoding="utf-8"))
mine = json.loads((HERE / "mine.json").read_text(encoding="utf-8"))

spec = importlib.util.spec_from_file_location("careful", DEPTH / "careful.py")
careful = importlib.util.module_from_spec(spec)
spec.loader.exec_module(careful)
find_careful = careful.find_by_length_careful

e, er, pl = mine["e"], mine["elbow_ray"], mine["planar"]
poses = mine["poses"]


def careful_points(name):
    c = mine["cases"][name]
    return [p.tolist() for p in find_careful(c["start"], [0, 0, 0], c["direction"], c["length"])]


MINE = {
    "setup.push": 0.3, "true_arm.upper": 0.3, "planar.shoulder_z": 1.0, "planar.focal_px": 600.0,
    "planar.arm_default.elbow_mark": 60.0,
    "pixels.elbow": mine["pixels"]["elbow"], "pixels.wrist": mine["pixels"]["wrist"],
    "pushed.from_shoulder": e["pushed_from_shoulder"], "pushed.s": e["pushed_s"], "pushed.point": e["pushed_point"],
    "stretch": e["stretch"], "gap": e["gap"],
    "sweep": [{"length_px": r["length_px"], "gap": r["gap"]} for r in mine["sweep"]],
    "special.psi_tangent_deg": mine["special"]["psi_tangent_deg"], "special.psi_true_deg": mine["special"]["psi_true_deg"],
    "special.tangent.length_px": mine["special"]["tangent"]["length_px"], "special.tangent.gap": mine["special"]["tangent"]["gap"],
    "special.true.length_px": mine["special"]["true"]["length_px"], "special.true.gap": mine["special"]["true"]["gap"],
    "pixel_shift.limit_px": mine["pixel_shift"]["limit_px"],
    "pixel_shift.cases": [{"gap": r["gap"]} for r in mine["pixel_shift"]["cases"]],
    "planar.arm_default_limits": pl["arm_default_limits"], "planar.tangent_mark": pl["tangent_mark"],
    "planar.arm_default_steps": [float(math.ceil(v)) for v in pl["arm_default_limits"]],
    "unfolded.fold_deg": mine["unfolded"]["plane_angle_deg"],
    "unfolded.elbow_angle_3d_deg": poses[3]["elbow_angle_deg"],
    "unfolded.elbow_angle_flat_deg": mine["unfolded"]["flat_elbow_angle_deg"][3],
    "unfolded.angle_shoulder_elbow_deg": er["angle_at_camera_deg"],
    "unfolded.angle_elbow_wrist_deg": mine["wrist_ray"]["angle_to_elbow_ray_deg"],
    "elbow_ray.camera_to_shoulder": er["camera_to_shoulder"], "elbow_ray.s0": er["s0"], "elbow_ray.h": er["h"],
    "elbow_ray.foot": er["foot"], "elbow_ray.half_chord": er["half_chord"], "elbow_ray.heading_deg": er["heading_deg"],
    "elbow_ray.shoulder_depth_limit": er["shoulder_depth_limit"], "elbow_ray.angle_at_camera_deg": er["angle_at_camera_deg"],
    "elbow_candidates": [{"s": e["cand_s"][k], "from_shoulder": e["cand_from_shoulder"][k], "point": e["cand_point"][k]} for k in range(2)],
    "poses": [{"elbow_s": q["elbow_s"], "wrist_s": q["wrist_s"], "wrist": q["wrist"]} for q in poses],
    "wrist_groups": [{"candidates": [{"to_true_wrist": poses[2 * k + j]["to_true_wrist"]} for j in range(2)]} for k in range(2)],
    "s_range": mine["s_range"],
    "orbit_summary.max_phi_deg": mine["orbit_summary"]["max_phi_deg"], "orbit_summary.max_gap_px": mine["orbit_summary"]["max_gap_px"],
    "orbit_summary.gap_at_90_px": mine["orbit_summary"]["gap_at_90_px"], "orbit_summary.first_over_5px_deg": mine["orbit_summary"]["first_over_5px_deg"],
    "second_camera.elbow": mine["second_camera"]["elbow"],
    "size_ratio": mine["size_ratio"],
    "minus_zero.printed_without": mine["minus_zero"]["printed_without"], "minus_zero.printed_with": mine["minus_zero"]["printed_with"],
    "python": mine["env"]["python"], "numpy": mine["env"]["numpy"],
}
for name, c in mine["cases"].items():
    MINE[f"cases.{name}.direction"] = c["direction"]
    MINE[f"cases.{name}.start"] = c["start"]
    MINE[f"cases.{name}.length"] = c["length"]
    MINE[f"cases.{name}.disc"] = c["disc"]
    MINE[f"cases.{name}.class.points"] = c["points"]
    MINE[f"cases.{name}.class.apart"] = c["apart"]
    MINE[f"cases.{name}.class.from_start"] = c["from_start"]
    MINE[f"cases.{name}.careful.points"] = careful_points(name)
MINE["cases.behind_one.class.s"] = mine["cases"]["behind_one"]["s"]


def lookup(tree, path):
    """Longest prefix of the dotted path that is a key of the flat table, then walk the rest."""
    if tree is data:
        node = tree
        for key in path.split("."):
            node = node[int(key)] if isinstance(node, list) else node[key]
        return node
    parts = path.split(".")
    for n in range(len(parts), 0, -1):
        head = ".".join(parts[:n])
        if head in tree:
            node = tree[head]
            for key in parts[n:]:
                node = node[int(key)] if isinstance(node, list) else node[key]
            return node
    raise KeyError(path)


def number(value, spec):
    for unit, factor in {"cm": 100.0, "mm": 1000.0, "nm": 1e9}.items():
        if spec.startswith(unit):
            value, spec = value * factor, spec[len(unit):]
            break
    else:
        if spec.startswith("pct"):
            value, spec = (value - 1.0) * 100.0, spec[3:]
    text = format(value, spec)
    return text[1:] if re.fullmatch(r"-0(\.0*)?", text) else text


def fmt(value, spec):
    if spec is None or spec == "short":
        return str(value)
    if spec.startswith("vec"):
        return "(" + ", ".join(number(float(v), spec[3:] or "g") for v in value) + ")"
    return number(float(value), spec)


bad = unmapped = total = 0
skip = ("output:", "code:", "lines:", "line:", "upstream", "source.commit")
for part in sorted((DEPTH / "content").glob("*.html")):
    for m in re.finditer(r"\{\{([^{}|]+?)(?:\|([^{}]+))?\}\}", part.read_text(encoding="utf-8")):
        body, spec = m.group(1).strip(), m.group(2)
        if body.startswith(skip):
            continue
        total += 1
        theirs = fmt(lookup(data, body), spec)
        try:
            ours = fmt(lookup(MINE, body), spec)
        except KeyError:
            unmapped += 1
            print(f"UNMAPPED {part.name}: {{{{{body}|{spec}}}}} -> {theirs}")
            continue
        flag = "ok " if ours == theirs else "DIFF"
        if ours != theirs:
            bad += 1
        print(f"{flag} {part.name}: {body}|{spec}: page {theirs} / mine {ours}")
print(f"\nmarks {total}, different {bad}, unmapped {unmapped}")

# careful.py on the class example: the same six points as the class function
sys.path.insert(0, str(CLASS_DIR))
import contextlib  # noqa: E402
import io  # noqa: E402

with contextlib.redirect_stdout(io.StringIO()):
    import b11_depth_ambiguity as b11
C, d = b11.광선(b11.P, b11.투영(b11.P, b11.팔꿈치[None])[0])
_, dw = b11.광선(b11.P, b11.투영(b11.P, b11.손목[None])[0])
cls_e = b11.길이로_찾기(b11.어깨, C, d, 0.30)
car_e = find_careful(b11.어깨, C, d, 0.30)
worst = max(float(np.abs(np.array(cls_e) - np.array(car_e)).max()), 0.0)
for a, b in zip(cls_e, car_e):
    worst = max(worst, float(np.abs(np.array(b11.길이로_찾기(a, C, dw, 0.27)) - np.array(find_careful(b, C, dw, 0.27))).max()))
print("careful.py against the class function on the class example: largest difference", worst)
for name in mine["cases"]:
    print(f"  careful {name}: {careful_points(name)}  (class: {mine['cases'][name]['points']})")
# tol = 1e-12 m^2: two crossings 2 sqrt(tol) apart
print("  2 * sqrt(1e-12) m =", 2 * np.sqrt(1e-12), "m")
# careful on a direction of length 2 pointing backwards, and at a touch within tol
print("  careful, touch within tol:", [p.tolist() for p in find_careful([2.0, 0.27 - 1e-13, 0], [0, 0, 0], [1, 0, 0], 0.27)])
print("  careful, camera exactly on the sphere:", [p.tolist() for p in find_careful([0.3, 0, 0], [0, 0, 0], [1, 0, 0], 0.3)])
ok = bad == 0 and unmapped == 0 and worst < 1e-12
print(("OK" if ok else "FAILED") + f": {total} marks compared")
sys.exit(0 if ok else 1)
