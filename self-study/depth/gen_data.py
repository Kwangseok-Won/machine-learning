"""Numbers for the page "사진 한 장의 3D: 깊이 모호성" (book section 10.6, class example b11_depth_ambiguity.py).

Run it with a Python that has numpy (README.md names the scratch environment):

    <python with numpy> -X utf8 gen_data.py [--scratch <empty folder>]

Nothing runs inside the course repository. The class version of the example and its helpers is read with
`git show HEAD:src/10-human-pose/<file>` and written into a scratch folder, next to a copy of the English rewrite
(self-study/robotics/en/10-human-pose). Both are run there, their printed numbers are compared, and every number the
page shows is computed with the functions of the class files (ray and find_by_length of b11, make_camera and project
of the camera helper). The result is data.json. build.py, page.js and test_depth.js read that file.
"""
import argparse
import contextlib
import datetime
import importlib.util
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
COURSE_REPO = Path("C:/opt/sesac/robotics")
CLASS_FOLDER = "src/10-human-pose"
CLASS_FILES = ["b11_depth_ambiguity.py", "카메라도구.py", "사람모델.py", "골격도구.py", "팔도구.py"]
ENGLISH_DIR = HERE.parent / "robotics" / "en" / "10-human-pose"
ENGLISH_FILES = ["b11_depth_ambiguity.py", "camera_tools.py", "human_model.py", "skeleton_tools.py", "arm_tools.py"]
SAVED_OUTPUT = ENGLISH_DIR / "outputs" / "b11_depth_ambiguity.txt"
SLIDE_DECK = HERE.parent / "decks" / "data" / "vision2.json"            # slide 80 = pages[79]
MANUSCRIPT = HERE.parent / "guide" / "web" / "vol3" / "10-human-pose.md"   # a local cache, not in every checkout

# The simplified side view of sections 2 to 4 of the page: everything in one plane.
# Plane coordinates (z, y): z = distance in front of the camera, y = up. The camera centre is the origin.
PLANAR = {
    "shoulder_z": 1.0,        # the camera stands 1 m from the shoulder (the class example: about 3 m)
    "focal_px": 600.0,        # marks on the screen are given in pixels of a camera with the class focal length
    "screen_z": 0.40,         # where the screen line is drawn; it only sets the size of the drawing
    "elbow_mark_range": [0.0, 240.0],
    "wrist_mark_range": [0.0, 420.0],
    "ray_default": {"mark": 120.0, "s": 1.05},              # section 2
    "circle_default": {"elbow_mark": 120.0},                 # section 3
    "arm_default": {"elbow_mark": 60.0, "wrist_mark": 155.0},  # sections 1 and 4
}


def git(*args: str) -> bytes:
    """Output of a read-only git command in the course repository."""
    return subprocess.run(["git", "-c", "core.quotepath=false", "-C", str(COURSE_REPO), *args],
                          check=True, capture_output=True).stdout


def make_scratch(scratch: Path) -> tuple[Path, Path, dict]:
    """Scratch copies of the class files (from the commit) and of the English rewrite."""
    class_dir, english_dir = scratch / "class", scratch / "en"
    class_dir.mkdir(parents=True, exist_ok=True)
    english_dir.mkdir(parents=True, exist_ok=True)
    commit = git("rev-parse", "HEAD").decode().strip()
    blobs = {}
    for name in CLASS_FILES:
        (class_dir / name).write_bytes(git("show", f"HEAD:{CLASS_FOLDER}/{name}"))
        blobs[name] = git("rev-parse", f"HEAD:{CLASS_FOLDER}/{name}").decode().strip()
    for name in ENGLISH_FILES:
        shutil.copyfile(ENGLISH_DIR / name, english_dir / name)
    return class_dir, english_dir, {"commit": commit, "folder": CLASS_FOLDER, "blobs": blobs}


def run_script(folder: Path) -> str:
    """Printed output of b11_depth_ambiguity.py run from its own folder."""
    env = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONDONTWRITEBYTECODE="1", MPLBACKEND="Agg")
    done = subprocess.run([sys.executable, "-X", "utf8", "b11_depth_ambiguity.py"], cwd=folder, env=env,
                          check=True, capture_output=True)
    return done.stdout.decode("utf-8").replace("\r\n", "\n")


def load_quiet(name: str, path: Path):
    """Import a script as a module without showing what it prints."""
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    with contextlib.redirect_stdout(io.StringIO()):
        spec.loader.exec_module(module)
    return module


def numbers(text: str) -> list[str]:
    return re.findall(r"-?\d+(?:\.\d*)?", text)


def unit(v: np.ndarray) -> np.ndarray:
    return v / np.linalg.norm(v)


def lst(v) -> list:
    return [float(x) for x in np.asarray(v, float).ravel()]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--scratch", help="an empty folder for the scratch copies (default: a new temporary folder)")
    args = parser.parse_args()
    scratch = Path(args.scratch).resolve() if args.scratch else Path(tempfile.mkdtemp(prefix="depth-gen-"))
    class_dir, english_dir, source = make_scratch(scratch)

    # ---- 1. run both versions and compare what they print ----
    class_output, english_output = run_script(class_dir), run_script(english_dir)
    saved_output = SAVED_OUTPUT.read_text(encoding="utf-8").replace("\r\n", "\n")
    assert numbers(class_output) == numbers(english_output), "the class version and the English rewrite print different numbers"
    assert english_output.strip() == saved_output.strip(), "the English rewrite no longer prints its saved output"
    # the same five lines stand on slide 80 and in the manuscript (blanks aside); None = that file is not here
    squeeze = lambda text: re.sub(r"\s+", "", text)  # noqa: E731
    printed = [squeeze(line) for line in class_output.splitlines() if line.strip()]
    same_as = {}
    for name, path, read in (("slide", SLIDE_DECK, lambda q: json.loads(q.read_text(encoding="utf-8"))["pages"][79]["text"]),
                             ("manuscript", MANUSCRIPT, lambda q: q.read_text(encoding="utf-8"))):
        same_as[name] = all(line in squeeze(read(path)) for line in printed) if path.exists() else None
    assert len(printed) == 5 and all(v is not False for v in same_as.values()), same_as

    # ---- 2. the class functions themselves ----
    sys.path.insert(0, str(class_dir))
    sys.path.insert(0, str(english_dir))
    b11 = load_quiet("b11_class", class_dir / "b11_depth_ambiguity.py")
    b11_english = load_quiet("b11_english", english_dir / "b11_depth_ambiguity.py")
    import 골격도구  # class helper, from the scratch copy
    import 사람모델
    import 카메라도구
    from careful import find_by_length_careful

    ray, find_by_length = b11.광선, b11.길이로_찾기
    make_camera, project = 카메라도구.카메라_만들기, 카메라도구.투영
    upper, fore = float(사람모델.위팔_길이), float(사람모델.아래팔_길이)
    camera_position, camera_target = [3.0, 0.0, 1.3], [0.0, 0.0, 1.2]      # as in b11
    angles_deg = [120, 0, -90, 60]
    P = b11.P  # noqa: N806  (the class code calls the projection matrix P)
    assert np.array_equal(P, make_camera(camera_position, camera_target))
    shoulder, elbow, wrist = b11.어깨, b11.팔꿈치, b11.손목
    keypoints = 사람모델.키포인트_3d(오른팔_각=[np.deg2rad(v) for v in angles_deg])
    assert np.array_equal(keypoints[골격도구.번호["오른팔꿈치"]], elbow)

    def pix(point, matrix=P) -> list:
        return lst(project(matrix, np.asarray(point, float)[None])[0])

    def inside(start, center, direction, length) -> dict:
        """The numbers inside find_by_length: b, the discriminant, the foot of the perpendicular, its distance."""
        w = center - start
        b = float(direction @ w)
        disc = float(b**2 - (np.sum(w**2) - length**2))
        foot = center + (-b) * direction
        return {"b": b, "disc": disc, "s0": -b, "foot": lst(foot), "h": float(np.linalg.norm(foot - start))}

    def angle_deg(u, v) -> float:
        return float(np.degrees(np.arccos(np.clip(unit(u) @ unit(v), -1.0, 1.0))))

    shoulder_px, elbow_px, wrist_px = pix(shoulder), pix(elbow), pix(wrist)
    center, direction = ray(P, elbow_px)
    _, wrist_direction = ray(P, wrist_px)
    _, shoulder_direction = ray(P, shoulder_px)
    assert np.allclose(center, camera_position)

    # ---- 3. the elbow: pushed point and the two candidates (statement e) ----
    pushed = elbow + 0.3 * direction
    candidates = find_by_length(shoulder, center, direction, upper)
    assert len(candidates) == 2
    elbow_inside = inside(shoulder, center, direction, upper)
    cam_to_shoulder = float(np.linalg.norm(shoulder - center))
    at_camera = angle_deg(shoulder_direction, direction)
    elbow_ray = dict(elbow_inside, center=lst(center), direction=lst(direction), half_chord=float(np.sqrt(elbow_inside["disc"])),
                     camera_to_shoulder=cam_to_shoulder,
                     angle_at_camera_deg=at_camera,
                     tangent_angle_deg=float(np.degrees(np.arcsin(upper / cam_to_shoulder))),
                     # seen from above, the ray is turned this far from the x axis
                     heading_deg=float(np.degrees(np.arctan2(abs(direction[1]), abs(direction[0])))),
                     # were the shoulder farther than this along its own ray, the elbow ray would miss its sphere
                     shoulder_depth_limit=float(upper / np.sin(np.deg2rad(at_camera))))
    elbow_candidates = [{"point": lst(c), "s": float(direction @ (c - center)), "from_camera": float(np.linalg.norm(c - center)),
                         "from_shoulder": float(np.linalg.norm(c - shoulder)), "pixel": pix(c),
                         "arm_to_ray_deg": angle_deg(c - shoulder, direction)} for c in candidates]
    gap = float(np.linalg.norm(candidates[1] - candidates[0]))
    pushed_info = {"point": lst(pushed), "push": 0.3, "s": float(direction @ (pushed - center)),
                   "from_camera": float(np.linalg.norm(pushed - center)),
                   "from_shoulder": float(np.linalg.norm(pushed - shoulder)), "pixel": pix(pushed)}
    true_candidate = int(np.argmin([np.linalg.norm(c - elbow) for c in candidates]))

    # ---- 4. the wrist: two candidates for each elbow candidate, four poses ----
    wrist_groups, poses, all_s = [], [], [c["s"] for c in elbow_candidates]
    for k, candidate in enumerate(candidates):
        found = find_by_length(candidate, center, wrist_direction, fore)
        group = dict(inside(candidate, center, wrist_direction, fore), candidates=[])
        for j, w in enumerate(found):
            s = float(wrist_direction @ (w - center))
            all_s.append(s)
            group["candidates"].append({"point": lst(w), "s": s, "from_elbow": float(np.linalg.norm(w - candidate)),
                                        "pixel": pix(w), "to_true_wrist": float(np.linalg.norm(w - wrist))})
            poses.append({"name": f"{k + 1}-{j + 1}", "elbow": lst(candidate), "wrist": lst(w),
                          "elbow_s": elbow_candidates[k]["s"], "wrist_s": s,
                          "elbow_angle_deg": angle_deg(shoulder - candidate, w - candidate),
                          "is_true": bool(np.linalg.norm(w - wrist) < 1e-9 and np.linalg.norm(candidate - elbow) < 1e-9)})
        wrist_groups.append(group)
    assert len(poses) == 4 and sum(p["is_true"] for p in poses) == 1

    # ---- 5. a second camera (statement h) and its way round the person ----
    def orbit_position(phi_deg: float) -> list:
        r = np.deg2rad(phi_deg)
        return [3.0 * float(np.cos(r)), -3.0 * float(np.sin(r)), 1.3]

    def seen_from(position) -> dict:
        matrix = make_camera(position, camera_target)
        e = [pix(c, matrix) for c in candidates]
        w = [[pix(x["point"], matrix) for x in g["candidates"]] for g in wrist_groups]
        return {"position": lst(position), "P": [lst(row) for row in matrix], "shoulder": pix(shoulder, matrix),
                "elbow": e, "wrist": w, "pushed": pix(pushed, matrix),
                "elbow_gap_px": float(np.linalg.norm(np.subtract(e[1], e[0])))}

    second = seen_from([0.0, -3.0, 1.3])
    orbit = [dict(phi=phi, **{k: v for k, v in seen_from(orbit_position(phi)).items() if k in ("position", "elbow", "elbow_gap_px")})
             for phi in range(0, 91, 5)]
    fine = [(phi / 10, seen_from(orbit_position(phi / 10))["elbow_gap_px"]) for phi in range(901)]
    best = max(fine, key=lambda t: t[1])
    first_over_5 = next(phi for phi, g in fine if g > 5.0)

    # ---- 6. which way the upper arm points (statements f and l) ----
    toward = unit(center - shoulder)                      # from the shoulder to the camera
    side = unit((elbow - shoulder) - ((elbow - shoulder) @ toward) * toward)   # in the plane of camera, shoulder, true elbow

    def arm_case(psi_deg: float) -> dict:
        psi = np.deg2rad(psi_deg)
        x = shoulder + upper * (np.cos(psi) * toward + np.sin(psi) * side)
        px = pix(x)
        _, d = ray(P, px)
        got = find_by_length(shoulder, center, d, upper)
        info = inside(shoulder, center, d, upper)
        return {"psi_deg": float(psi_deg), "elbow": lst(x), "pixel": px,
                "length_px": float(np.linalg.norm(np.subtract(px, shoulder_px))),
                "angle_at_camera_deg": angle_deg(shoulder_direction, d), "arm_to_ray_deg": angle_deg(x - shoulder, d),
                "disc": info["disc"], "h": info["h"], "count_class": len(got),
                "gap": float(2.0 * np.sqrt(max(info["disc"], 0.0))),
                "s": [float(d @ (g - center)) for g in got]}

    psi_tangent = float(np.degrees(np.arccos(upper / cam_to_shoulder)))
    psi_true = angle_deg(elbow - shoulder, toward)
    sweep = [arm_case(v) for v in (0, 15, 30, 45, 60, 75, 90, 105, 120, 135, 150, 165, 180)]
    lengths = [(v / 100, arm_case(v / 100)["length_px"]) for v in range(0, 18001, 5)]
    longest = max(lengths, key=lambda t: t[1])
    special = {"toward_camera": arm_case(0.0), "tangent": arm_case(psi_tangent), "true": arm_case(psi_true),
               "psi_tangent_deg": psi_tangent, "psi_true_deg": psi_true,
               "longest_on_screen": {"psi_deg": longest[0], "length_px": longest[1]}}
    assert abs(special["toward_camera"]["gap"] - 2 * upper) < 1e-9
    assert abs(special["tangent"]["arm_to_ray_deg"] - 90.0) < 1e-6 and special["tangent"]["gap"] < 1e-6

    # ---- 7. the elbow pixel moved a little, away from the shoulder's pixel (exact pixels are an assumption) ----
    away = unit(np.subtract(elbow_px, shoulder_px))

    def shifted(delta: float) -> dict:
        px = lst(np.add(elbow_px, delta * away))
        _, d = ray(P, px)
        info = inside(shoulder, center, d, upper)
        got = find_by_length(shoulder, center, d, upper)
        return {"shift_px": float(delta), "pixel": px, "disc": info["disc"], "h": info["h"], "count": len(got),
                "gap": float(2.0 * np.sqrt(info["disc"])) if info["disc"] >= 0 else None,
                "s": [float(d @ (g - center)) for g in got]}

    lo, hi = 0.0, 3.0
    for _ in range(60):                                   # the shift at which the ray leaves the sphere
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if shifted(mid)["disc"] > 0 else (lo, mid)
    pixel_shift = {"direction": lst(away), "limit_px": float(hi), "cases": [shifted(v) for v in (-2.0, -1.0, -0.5, 0.0, 0.5, 1.0, 2.0)],
                   "screen_length_px": float(np.linalg.norm(np.subtract(elbow_px, shoulder_px)))}

    # ---- 8. tiny cases: what find_by_length does not do (statements g and p) ----
    def tiny(start, center_, direction_, length, about: str) -> dict:
        start, center_, direction_ = (np.array(v, float) for v in (start, center_, direction_))
        info = inside(start, center_, direction_, length)
        got = find_by_length(start, center_, direction_, length)
        same = b11_english.find_by_length(start, center_, direction_, length)
        assert len(got) == len(same) and all(np.array_equal(x, y) for x, y in zip(got, same, strict=True))
        fixed = find_by_length_careful(start, center_, direction_, length)
        d_unit = unit(direction_)
        return {"about": about, "start": lst(start), "center": lst(center_), "direction": lst(direction_), "length": float(length),
                "b": info["b"], "disc": info["disc"],
                "class": {"count": len(got), "points": [lst(g) for g in got],
                          "s": [float(d_unit @ (g - center_)) for g in got],
                          "from_start": [float(np.linalg.norm(g - start)) for g in got],
                          "apart": float(np.linalg.norm(got[1] - got[0])) if len(got) == 2 else None},
                "careful": {"count": len(fixed), "points": [lst(g) for g in fixed],
                            "s": [float(d_unit @ (g - center_)) for g in fixed],
                            "from_start": [float(np.linalg.norm(g - start)) for g in fixed]}}

    cases = {
        "behind_one": tiny([0.1, 0, 0], [0, 0, 0], [1, 0, 0], 0.3, "the camera is inside the sphere: one root is behind it"),
        "behind_both": tiny([-1, 0, 0], [0, 0, 0], [1, 0, 0], 0.3, "the sphere is behind the camera: both roots are behind it"),
        "touch_equal": tiny([3, 0.3, 0], [0, 0, 0], [1, 0, 0], 0.3, "the ray touches the sphere and the discriminant is exactly 0"),
        "touch_negative": tiny([1.26, 2.18, 0], [0, 0, 0], [0.6, 0.8, 0], 0.3, "the ray touches the sphere, rounding makes the discriminant negative"),
        "touch_positive": tiny([2, 0.27, 0], [0, 0, 0], [1, 0, 0], 0.27, "the ray touches the sphere, rounding makes the discriminant positive"),
        "not_unit": tiny([3, 0, 0], [0, 0, 0], [2, 0, 0], 0.3, "the direction is not a unit vector"),
    }
    assert cases["behind_one"]["class"]["count"] == 2 and cases["behind_one"]["class"]["s"][0] < 0 < cases["behind_one"]["class"]["s"][1]
    assert cases["behind_one"]["careful"]["count"] == 1
    assert cases["behind_both"]["class"]["count"] == 2 and cases["behind_both"]["careful"]["count"] == 0
    assert cases["touch_equal"]["disc"] == 0.0 and cases["touch_equal"]["class"]["apart"] == 0.0
    assert cases["touch_negative"]["disc"] < 0 and cases["touch_negative"]["class"]["count"] == 0
    assert cases["touch_positive"]["disc"] > 0 and 0 < cases["touch_positive"]["class"]["apart"] < 1e-6
    assert all(cases[k]["careful"]["count"] == 1 for k in ("touch_equal", "touch_negative", "touch_positive"))
    assert np.allclose(cases["touch_negative"]["careful"]["points"][0], [1.5, 2.0, 0.0])
    assert np.allclose(cases["not_unit"]["careful"]["points"], [[2.7, 0, 0], [3.3, 0, 0]])
    assert not np.allclose(cases["not_unit"]["class"]["from_start"], [0.3, 0.3])
    # the careful version gives the class answers in the class example
    for start, d, length, want in [(shoulder, direction, upper, candidates)] + [
            (c, wrist_direction, fore, [np.array(x["point"]) for x in g["candidates"]]) for c, g in zip(candidates, wrist_groups, strict=True)]:
        got = find_by_length_careful(start, center, d, length)
        assert len(got) == len(want) and all(np.allclose(x, y, atol=1e-12) for x, y in zip(got, want, strict=True))
    rounded = np.round(np.array([-0.0001, 0.0]), 3)
    minus_zero = {"printed_without": str(rounded), "printed_with": str(rounded + 0.0)}

    # ---- 9. the simplified side view: the same class function, with everything in one plane ----
    big, f_px = PLANAR["shoulder_z"], PLANAR["focal_px"]
    origin, shoulder_2d = np.zeros(3), np.array([big, 0.0, 0.0])

    def mark_direction(mark: float) -> np.ndarray:
        return unit(np.array([f_px, mark, 0.0]))

    def planar_state(elbow_mark: float, wrist_mark: float | None = None) -> dict:
        d = mark_direction(elbow_mark)
        info = inside(shoulder_2d, origin, d, upper)
        elbows = find_by_length_careful(shoulder_2d, origin, d, upper)
        state = {"elbow_mark": float(elbow_mark), "h": info["h"], "s0": info["s0"], "disc": info["disc"],
                 "elbow_s": [float(d @ e) for e in elbows], "elbows": [lst(e[:2]) for e in elbows],
                 "gap": float(np.linalg.norm(elbows[1] - elbows[0])) if len(elbows) == 2 else (0.0 if elbows else None),
                 "angle_deg": float(np.degrees(np.arctan2(elbow_mark, f_px))),
                 "arm_to_ray_deg": [angle_deg(e - shoulder_2d, d) for e in elbows]}
        if wrist_mark is not None:
            dw = mark_direction(wrist_mark)
            state["wrist_mark"] = float(wrist_mark)
            state["wrist_s"] = [[float(dw @ w) for w in find_by_length_careful(e, origin, dw, fore)] for e in elbows]
            state["poses"] = sum(len(v) for v in state["wrist_s"])
        return state

    tangent_mark = float(f_px * np.tan(np.arcsin(upper / big)))
    class_like_mark = float(f_px * np.tan(np.arcsin(elbow_inside["h"] / big)))   # the same distance to the ray as in the class example
    arm = PLANAR["arm_default"]
    planar = dict(PLANAR, upper=upper, fore=fore, tangent_mark=tangent_mark, class_like_mark=class_like_mark,
                  through_shoulder=planar_state(0.0), tangent=planar_state(tangent_mark), class_like=planar_state(class_like_mark),
                  miss=planar_state(220.0), circle_default_state=planar_state(PLANAR["circle_default"]["elbow_mark"]),
                  arm_default_state=planar_state(arm["elbow_mark"], arm["wrist_mark"]),
                  states=[planar_state(e, w) for e, w in [(60, 155), (60, 60), (60, 200), (60, 260), (120, 200), (120, 260),
                                                          (150, 150), (150, 330), (185, 300), (200, 250), (0, 0), (0, 120)]])
    assert planar["tangent"]["elbow_s"] and len(planar["tangent"]["elbow_s"]) == 1
    assert abs(planar["tangent"]["arm_to_ray_deg"][0] - 90.0) < 1e-6
    assert abs(planar["through_shoulder"]["gap"] - 2 * upper) < 1e-12
    assert abs(planar["class_like"]["gap"] - gap) < 1e-9
    assert planar["arm_default_state"]["poses"] == 4

    # the two planes of the 3D example (shoulder ray + elbow ray, elbow ray + wrist ray) laid flat into one:
    # the distances along the rays must come out the same as in 3D
    between = angle_deg(direction, wrist_direction)
    flat_shoulder = np.array([cam_to_shoulder, 0.0, 0.0])
    flat_elbow_dir = np.array([np.cos(np.deg2rad(at_camera)), np.sin(np.deg2rad(at_camera)), 0.0])
    flat_wrist_dir = np.array([np.cos(np.deg2rad(at_camera + between)), np.sin(np.deg2rad(at_camera + between)), 0.0])
    flat_elbows = find_by_length(flat_shoulder, origin, flat_elbow_dir, upper)
    flat_s = [float(flat_elbow_dir @ e) for e in flat_elbows]
    flat_ws = [[float(flat_wrist_dir @ w) for w in find_by_length(e, origin, flat_wrist_dir, fore)] for e in flat_elbows]
    want_s = [c["s"] for c in elbow_candidates]
    want_ws = [[x["s"] for x in g["candidates"]] for g in wrist_groups]
    unfolded = {"camera_to_shoulder": cam_to_shoulder, "angle_shoulder_elbow_deg": at_camera, "angle_elbow_wrist_deg": between,
                "elbow_s": flat_s, "wrist_s": flat_ws,
                "largest_difference": float(max(np.max(np.abs(np.subtract(flat_s, want_s))), np.max(np.abs(np.subtract(flat_ws, want_ws)))))}
    assert unfolded["largest_difference"] < 1e-9
    # What the flat drawing does not keep: a value that spans both planes, such as the bend of the elbow.
    # fold_deg = how far the plane of the wrist problem is turned out of the plane of the elbow problem, about the
    # elbow ray (0 would be the flat drawing, with the wrist ray beyond the elbow ray as seen from the shoulder ray).
    flat_true_wrist = find_by_length(flat_elbows[1], origin, flat_wrist_dir, fore)[1]
    unfolded["fold_deg"] = angle_deg(np.cross(shoulder - center, direction), np.cross(direction, wrist_direction))
    unfolded["elbow_angle_3d_deg"] = angle_deg(shoulder - elbow, wrist - elbow)
    unfolded["elbow_angle_flat_deg"] = angle_deg(flat_shoulder - flat_elbows[1], flat_true_wrist - flat_elbows[1])
    assert unfolded["fold_deg"] > 10 and abs(unfolded["elbow_angle_3d_deg"] - 120.0) < 1e-6
    assert abs(unfolded["elbow_angle_flat_deg"] - unfolded["elbow_angle_3d_deg"]) > 10

    # the default arm of the side view: the wrist marks at which poses drop out (the wrist ray touches a circle)
    arm_state = planar["arm_default_state"]
    elbow_angle = np.arctan2(arm["elbow_mark"], f_px)
    planar["arm_default_limits"] = [float(f_px * np.tan(elbow_angle + np.arcsin(fore / s))) for s in reversed(arm_state["elbow_s"])]
    # the slider moves in whole pixels: the first whole mark at which the poses have dropped out
    planar["arm_default_steps"] = [float(np.ceil(v)) for v in planar["arm_default_limits"]]
    assert all(step - limit > 1e-6 for step, limit in zip(planar["arm_default_steps"], planar["arm_default_limits"], strict=True))
    assert planar_state(arm["elbow_mark"], planar["arm_default_steps"][0] - 1)["poses"] == 4
    assert planar_state(arm["elbow_mark"], planar["arm_default_steps"][0])["poses"] == 2
    assert planar_state(arm["elbow_mark"], planar["arm_default_steps"][1] - 1)["poses"] == 2
    assert planar_state(arm["elbow_mark"], planar["arm_default_steps"][1])["poses"] == 0
    assert planar_state(arm["elbow_mark"], planar["arm_default_limits"][0] - 0.5)["poses"] == 4
    assert planar_state(arm["elbow_mark"], planar["arm_default_limits"][0] + 0.5)["poses"] == 2
    assert planar_state(arm["elbow_mark"], planar["arm_default_limits"][1] - 0.5)["poses"] == 2
    assert planar_state(arm["elbow_mark"], planar["arm_default_limits"][1] + 0.5)["poses"] == 0

    names = ["nose", "left_eye", "right_eye", "left_ear", "right_ear", "left_shoulder", "right_shoulder", "left_elbow",
             "right_elbow", "left_wrist", "right_wrist", "left_hip", "right_hip", "left_knee", "right_knee", "left_ankle",
             "right_ankle"]                                   # COCO order, as in skeleton_tools.py
    assert len(names) == len(골격도구.키포인트_이름) == 17
    data = {
        "generated": datetime.datetime.now(tz=datetime.UTC).astimezone().date().isoformat(),
        "python": sys.version.split()[0], "numpy": np.__version__,
        "source": dict(source, english_folder="self-study/robotics/en/10-human-pose",
                       upstream=(ENGLISH_DIR / "b11_depth_ambiguity.py").read_text(encoding="utf-8").splitlines()[0].split("of ", 1)[1].strip()),
        "output": {"class": class_output, "english": english_output, "same_as": same_as},
        "setup": {"camera": camera_position, "target": camera_target, "focal_px": 600.0, "width": 640, "height": 480,
                  "angles_deg": angles_deg, "upper": upper, "fore": fore, "push": 0.3},
        "P": [lst(row) for row in P],
        "points": {"shoulder": lst(shoulder), "elbow": lst(elbow), "wrist": lst(wrist),
                   "keypoints": [lst(p) for p in keypoints], "names": names,
                   "bones": [[골격도구.번호[a], 골격도구.번호[b]] for a, b in 골격도구.뼈]},
        "pixels": {"shoulder": shoulder_px, "elbow": elbow_px, "wrist": wrist_px},
        "true_arm": {"upper": float(np.linalg.norm(elbow - shoulder)), "fore": float(np.linalg.norm(wrist - elbow)),
                     "elbow_from_camera": float(np.linalg.norm(elbow - center)),
                     "elbow_angle_deg": angle_deg(shoulder - elbow, wrist - elbow)},
        "elbow_ray": elbow_ray, "elbow_candidates": elbow_candidates, "true_candidate": true_candidate, "gap": gap,
        "pushed": pushed_info,
        "wrist_ray": {"direction": lst(wrist_direction), "angle_to_elbow_ray_deg": between},
        "wrist_groups": wrist_groups, "poses": poses, "unfolded": unfolded,
        "size_ratio": elbow_candidates[1]["s"] / elbow_candidates[0]["s"],
        "stretch": pushed_info["from_shoulder"] - upper,
        "all_in_front": bool(min(all_s) > 0), "s_range": [float(min(all_s)), float(max(all_s))],
        "second_camera": second, "orbit": orbit,
        "orbit_summary": {"max_phi_deg": best[0], "max_gap_px": best[1], "first_over_5px_deg": first_over_5,
                          "gap_at_90_px": second["elbow_gap_px"]},
        "sweep": sweep, "special": special, "pixel_shift": pixel_shift,
        "cases": cases, "minus_zero": minus_zero,
        "planar": planar,
    }
    text = json.dumps(data, ensure_ascii=False, indent=1)
    (HERE / "data.json").write_text(text + "\n", encoding="utf-8", newline="\n")
    print(class_output, end="")
    print(f"elbow candidates at {elbow_candidates[0]['s']:.4f} m and {elbow_candidates[1]['s']:.4f} m from the camera, {gap * 100:.2f} cm apart")
    print(f"second camera: {second['elbow_gap_px']:.2f} px apart; largest {best[1]:.2f} px at {best[0]} degrees")
    print(f"scratch copies: {scratch}")
    print(f"OK: data.json written, {len(text)} characters")


if __name__ == "__main__":
    main()
