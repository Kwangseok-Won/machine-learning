"""Numbers of the page "동적 창 방식(DWA) 그림 풀이" (deck page 81), from runs of the committed class code.

    python -X utf8 gen_data.py --scratch <empty scratch folder>      (numpy and matplotlib; last line "OK: ...")

What it does
1. Takes the class files of src/14-navigation from the course repository's HEAD with git show (never the learner's
   uncommitted edits) into <scratch>/class, and runs b09_dwa_fan.py, lab23c_dwa_pillar.py and b10_dwa_vs_pp.py there.
   Their printed lines go into data.json as printed_class; b09 and b10 must print what deck page 96 prints. The commit
   recorded is the last one that changed the folder.
1a. The page shows the English rewrite of these files (robotics/en/14-navigation: dynamic_window.py, motion_tools.py,
   tracking_tools.py and the three scripts; same behaviour, English names, one header line more in the modules). They
   are copied into <scratch>/en and the three scripts are run there: their lines go into printed, and every number they
   print must equal the class run's. The code the page quotes (code) is read from that copy.
2. Imports the class modules 동적창 and 이동도구 from that copy and calls the class function dwa() as it is. Its local
   variables are read when it returns (sys.setprofile), so every per-candidate number (clearance, feasibility, goal
   distance, score) is the class function's own value.
3. Adds what the class code does not compute, each under a key that says so: the paper's admissible velocities with
   the distance along the exact arc, exact arcs in place of the Euler rollout, the circle of the Euler points, where
   the 28 "too fast" candidates would touch, and the one DWA run of b10 that touches, followed step by step (b10's
   loop copied with a trace, key b10_hit; the copy must print b10's own DWA line).
4. Compares the result with data/reference.json (the independent reference of stage dwa:ref) and stops on a difference.
5. Writes data.json. build.py fills the page's {{marks}} from it, and test_dwa.js compares page.js with it.
"""
import argparse
import hashlib
import json
import math
import os
import platform
import re
import subprocess
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = "C:/opt/sesac/robotics"
FOLDER = "src/14-navigation"
FILES = ["동적창.py", "이동도구.py", "b09_dwa_fan.py", "lab23c_dwa_pillar.py", "b10_dwa_vs_pp.py", "추종도구.py"]
# the English rewrite the page shows (class file -> English file); the three scripts keep their names
EN_DIR = HERE.parent / "robotics" / "en" / "14-navigation"
EN_FILES = {"동적창.py": "dynamic_window.py", "이동도구.py": "motion_tools.py", "추종도구.py": "tracking_tools.py",
            "b09_dwa_fan.py": "b09_dwa_fan.py", "lab23c_dwa_pillar.py": "lab23c_dwa_pillar.py",
            "b10_dwa_vs_pp.py": "b10_dwa_vs_pp.py"}
HANGUL = re.compile("[\uac00-\ud7a3]")
NUMBER = re.compile(r"[-+]?\d+(?:\.\d+)?")
GOAL = (2.5, 0.0)
PILLAR = {"c": (1.1, 0.05), "r": 0.25, "n": 40}
# constants of the paper, read in its author manuscript (notes/paper.md, check/reference.md section 10); pdf_page is
# the page of that PDF. They are typed here once so that the page fills them from data.json like every other number.
PAPER_FACTS = {
    "cycle_s": {"value": 0.25, "pdf_page": 8, "where": "4: 'such a cycle is performed every 0.25 seconds'"},
    "decel_v_cm": {"value": 50, "pdf_page": 10, "where": "example 1: braking accelerations 50 cm/sec^2"},
    "decel_w_deg": {"value": 60, "pdf_page": 10, "where": "example 1: 60 deg/sec^2"},
    "weights_example": {"value": [2.0, 0.2, 0.2], "pdf_page": 13, "where": "figure 10: alpha, beta, gamma"},
    "weights_runs": {"value": [0.8, 0.1, 0.1], "pdf_page": 18, "where": "5.4 parameter settings: alpha, beta, gamma"},
}
# printed lines of deck page 96 ("부록 A 출력 전체"), quoted from the deck; compared without blanks
DECK_P96 = {
    "b09": ["창 안의 후보 105개 중 버린 것 56개", "고른 명령: v 0.400m/s, ω -0.300rad/s"],
    "b10": ["순수 추종만: 11번 중 부딪힘 11번, 걸린 시간 17.1~17.1초, 가장 깊이 겹친 여유 -0.400m, 그 순간 로봇 속도 0.40m/s",
            "DWA   : 11번 중 부딪힘 1번, 걸린 시간 16.9~18.7초, 가장 깊이 겹친 여유 -0.161m, 그 순간 로봇 속도 0.00m/s"],
}


def git(*args: str) -> str:
    return subprocess.run(["git", "-c", "core.quotepath=false", "-C", REPO, *args], check=True,
                          capture_output=True).stdout.decode("utf-8")


def export_class(scratch: Path) -> dict:
    """The committed class files into scratch/class; their git blob ids and the commit."""
    code = scratch / "class"
    code.mkdir(parents=True, exist_ok=False)
    blobs = {}
    for name in FILES:
        raw = subprocess.run(["git", "-C", REPO, "show", f"HEAD:{FOLDER}/{name}"], check=True, capture_output=True).stdout
        (code / name).write_bytes(raw)
        blobs[name] = git("rev-parse", f"HEAD:{FOLDER}/{name}").strip()
    # the last commit that changed the folder (the files are taken from HEAD, where they are the same)
    commit = git("log", "-1", "--format=%H %cI", "HEAD", "--", FOLDER).split()
    return {"repo": REPO, "folder": FOLDER, "commit": commit[0], "commit_date": commit[1], "files": blobs, "dir": str(code)}


def export_english(scratch: Path) -> dict:
    """The English rewrite of the same files into scratch/en; git blob ids of the copies, and whether each equals the
    version committed in this worktree."""
    code = scratch / "en"
    code.mkdir(parents=True, exist_ok=False)
    files = {}
    for name in EN_FILES.values():
        raw = (EN_DIR / name).read_bytes()
        (code / name).write_bytes(raw)
        blob = hashlib.sha1(b"blob %d\0" % len(raw) + raw).hexdigest()
        done = subprocess.run(["git", "-C", str(EN_DIR), "rev-parse", f"HEAD:./{name}"], capture_output=True, check=False)
        files[name] = {"blob": blob, "committed": done.returncode == 0 and done.stdout.decode().strip() == blob}
    return {"folder": "self-study/robotics/en/14-navigation", "from_class": EN_FILES, "files": files, "dir": str(code)}


def numbers_of(lines: list[str]) -> list[str]:
    return [m.group(0) for line in lines for m in NUMBER.finditer(line)]


def run_script(code: Path, name: str) -> list[str]:
    env = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONDONTWRITEBYTECODE="1", MPLBACKEND="Agg", PYTHONPATH=".")
    done = subprocess.run([sys.executable, "-X", "utf8", name], cwd=code, env=env, capture_output=True, timeout=900, check=False)
    assert done.returncode == 0, f"{name} failed: {done.stderr.decode('utf-8', 'replace')[-800:]}"
    return [line for line in done.stdout.decode("utf-8").splitlines() if line.strip()]


def squeeze(s: str) -> str:
    return re.sub(r"\s+", "", s)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--scratch", required=True, help="an empty folder outside the repositories")
    ap.add_argument("--out", default=str(HERE / "data.json"))
    ap.add_argument("--reference", default=str(HERE / "data" / "reference.json"))
    args = ap.parse_args()
    scratch = Path(args.scratch).resolve()
    assert not scratch.exists() or not any(scratch.iterdir()), "the scratch folder must be empty"
    source = export_class(scratch)
    code = Path(source["dir"])
    english = export_english(scratch)
    en_code = Path(english["dir"])

    scripts = (("b09", "b09_dwa_fan.py"), ("lab23c", "lab23c_dwa_pillar.py"), ("b10", "b10_dwa_vs_pp.py"))
    printed_class = {key: run_script(code, f) for key, f in scripts}
    for key, lines in DECK_P96.items():
        got = [line for line in printed_class[key] if not line.startswith("저장")]
        assert [squeeze(x) for x in got] == [squeeze(x) for x in lines], f"{key} printed {got}, deck page 96 says {lines}"
    # the English rewrite prints the same numbers, line by line, in English
    printed = {key: run_script(en_code, f) for key, f in scripts}
    for key, lines in printed.items():
        assert len(lines) == len(printed_class[key]), (key, lines, printed_class[key])
        for en_line, class_line in zip(lines, printed_class[key], strict=True):
            assert numbers_of([en_line]) == numbers_of([class_line]), (key, en_line, class_line)
            assert not HANGUL.search(en_line), (key, en_line)

    sys.path.insert(0, str(code))
    import 동적창 as dw  # noqa: N813  class module: dynamic window
    import 이동도구 as mv  # noqa: N813  class module: kinematics of the differential-drive robot

    dwa_code = dw.dwa.__code__

    def call(pose, v_now, w_now, pts, goal=GOAL):
        """Call the class dwa() and keep its local variables as they are when it returns."""
        got = {}

        def prof(frame, event, arg):
            if event == "return" and frame.f_code is dwa_code:
                got.update({k: (np.array(v, copy=True) if isinstance(v, np.ndarray) else v) for k, v in frame.f_locals.items()})
        old = sys.getprofile()
        sys.setprofile(prof)
        try:
            res = dw.dwa(np.asarray(pose, dtype=float), v_now, w_now, np.asarray(goal, dtype=float), pts)
        finally:
            sys.setprofile(old)
        return res, got

    def pillar(cy=PILLAR["c"][1]):
        """The pillar of b09_dwa_fan.py: 40 points on its outline (the same expression)."""
        ang = np.linspace(0, 2 * np.pi, PILLAR["n"], endpoint=False)
        return np.column_stack([PILLAR["c"][0] + PILLAR["r"] * np.cos(ang), cy + PILLAR["r"] * np.sin(ang)])

    params = {"v_max": dw.최고_v, "v_min": dw.최저_v, "w_max": dw.최고_ω, "acc_v": dw.가속_v, "acc_w": dw.가속_ω,
              "cycle": dw.주기, "horizon": dw.내다볼_초, "step": dw.굴림_간격, "steps": round(dw.내다볼_초 / dw.굴림_간격),
              "body_r": dw.몸_반지름, "weights": {"goal": dw.무게["목표"], "clear": dw.무게["여유"], "speed": dw.무게["속도"]},
              "n_v": 7, "n_w": 15, "sense_r": 3.0, "clear_cap": 0.5, "clear_none": 3.0}
    src_dwa = (code / "동적창.py").read_text(encoding="utf-8")
    # the constants written in the code where the module does not name them: check that the code still says so, in the
    # class file that runs and in the English file the page shows
    for needle in ("v_범위 = np.linspace(", ", 7)", ", 15)", "< 3.0]", "np.full(len(v들), 3.0)", "np.minimum(여유, 0.5)"):
        assert needle in src_dwa, needle
    shown = {key: (en_code / EN_FILES[name]).read_text(encoding="utf-8").splitlines()
             for key, name in (("dwa", "동적창.py"), ("step", "이동도구.py"), ("b10", "b10_dwa_vs_pp.py"))}
    for needle in ("v_range = np.linspace(", ", 7)", ", 15)", "< 3.0]", "np.full(len(vs), 3.0)", "np.minimum(clearance, 0.5)"):
        assert needle in "\n".join(shown["dwa"]), needle
    for key, lines in shown.items():
        assert not any(HANGUL.search(line) for line in lines), key

    def reason_of(d, v):
        if d <= 0:
            return "contact"
        return "kept" if v <= math.sqrt(2 * dw.가속_v * max(d, 0.0)) else "too_fast"

    def table(loc, full):
        """Per-candidate numbers from the captured locals of dwa(); full=True keeps the rollouts."""
        vs, ws, traj, clear = loc["v들"], loc["ω들"], loc["궤적"], loc["여유"]
        feas, end, score, near = loc["가능"], loc["끝_거리"], loc["점수"], loc["가까운"]
        rows = []
        for i in range(len(vs)):
            v, w, d = float(vs[i]), float(ws[i]), float(clear[i])
            reason = reason_of(d, v)
            assert (reason == "kept") == bool(feas[i])
            dist = np.linalg.norm(traj[i, :, None, :2] - near[None], axis=2)
            k, j = np.unravel_index(int(np.argmin(dist)), dist.shape)
            t_goal = -dw.무게["목표"] * float(end[i])
            t_clear = dw.무게["여유"] * min(d, 0.5)
            t_speed = dw.무게["속도"] * v
            raw = t_goal + t_clear + t_speed
            if reason == "kept":
                assert raw == float(score[i]), (raw, float(score[i]))
            row = {"i": i, "iw": i // 7, "jv": i % 7, "v": v, "w": w, "d": d, "d_step": int(k) + 1, "d_point": int(j),
                   "reason": reason, "v_allow": math.sqrt(2 * dw.가속_v * max(d, 0.0)), "stop": v * v / (2 * dw.가속_v),
                   "end": [float(x) for x in traj[i, -1]], "end_dist": float(end[i]),
                   "t_goal": t_goal, "t_clear": t_clear, "t_speed": t_speed, "raw": raw,
                   "score": float(score[i]) if np.isfinite(score[i]) else None}
            if full:
                row["traj"] = [[round(float(c), 9) for c in p] for p in traj[i]]
            rows.append(row)
        return rows

    def summary(res, loc, rows):
        vr, wr = loc["v_범위"], loc["ω_범위"]
        kept = sorted((r for r in rows if r["reason"] == "kept"), key=lambda r: -r["raw"])
        out = {"window_v": [float(vr[0]), float(vr[-1])], "window_w": [float(wr[0]), float(wr[-1])],
               "grid_v": [float(x) for x in vr], "grid_w": [float(x) for x in wr],
               "step_v": float(vr[1] - vr[0]), "step_w": float(wr[1] - wr[0]), "n": len(rows),
               "n_dropped": sum(r["reason"] != "kept" for r in rows), "n_contact": sum(r["reason"] == "contact" for r in rows),
               "n_too_fast": sum(r["reason"] == "too_fast" for r in rows), "n_kept": len(kept),
               "per_v": [{"v": float(vr[j]), "kept": sum(r["reason"] == "kept" for r in rows if r["jv"] == j),
                          "too_fast": sum(r["reason"] == "too_fast" for r in rows if r["jv"] == j),
                          "contact": sum(r["reason"] == "contact" for r in rows if r["jv"] == j)} for j in range(len(vr))],
               "blocked": bool(res["막힘"]), "best": int(res["최선"]), "cmd": [float(res["v"]), float(res["ω"])],
               "rank": [r["i"] for r in kept[:5]], "reasons": "".join(r["reason"][0].upper() for r in rows),
               "scores": [r["score"] for r in rows]}
        if len(kept) > 1:
            out["runner"] = kept[1]["i"]
            out["gap"] = kept[0]["raw"] - kept[1]["raw"]
        if not res["막힘"]:
            assert kept[0]["i"] == out["best"]
        return out

    pts = pillar()
    res81, loc81 = call(np.zeros(3), 0.4, 0.0, pts)
    assert np.array_equal(dw.후보_굴리기(np.zeros(3), loc81["v들"], loc81["ω들"]), loc81["궤적"])
    rows81 = table(loc81, True)
    p81 = summary(res81, loc81, rows81)
    p81["cand"] = rows81
    assert abs(p81["cmd"][0] - 0.4) < 1e-12 and abs(p81["cmd"][1] + 0.3) < 1e-12 and p81["n_dropped"] == 56, p81["cmd"]

    def index_of(rows, v, w):
        hits = [r["i"] for r in rows if abs(r["v"] - v) < 1e-9 and abs(r["w"] - w) < 1e-9]
        assert len(hits) == 1, (v, w, hits)
        return hits[0]
    gv, gw = p81["grid_v"], p81["grid_w"]
    named = {"current": index_of(rows81, 0.4, 0.0), "choice": p81["best"], "runner": p81["runner"],
             "third": p81["rank"][2], "mirror": index_of(rows81, 0.4, gw[-1]), "straight": index_of(rows81, gv[-1], 0.0),
             "fast_right": index_of(rows81, gv[-1], gw[0]), "v433": index_of(rows81, gv[4], gw[0]),
             "fifth": p81["rank"][4]}
    assert named["mirror"] == p81["rank"][3]

    # ---------------- windows from other current velocities (section 2), with the class function
    windows = {}
    for key, v_now, w_now in (("p81", 0.4, 0.0), ("stand", 0.0, 0.0), ("top", 0.5, 0.0), ("after", 0.4, -0.3),
                              ("turning", 0.4, 1.5)):
        _, loc = call(np.zeros(3), v_now, w_now, pts)
        windows[key] = {"now": [v_now, w_now], "v": [float(loc["v_범위"][0]), float(loc["v_범위"][-1])],
                        "w": [float(loc["ω_범위"][0]), float(loc["ω_범위"][-1])]}
    a = dw.가속_v
    stop = {"from_0.4_time": 0.4 / a, "from_0.4_dist": 0.4 ** 2 / (2 * a), "dv_per_cycle": a * dw.주기,
            "dw_per_cycle": dw.가속_ω * dw.주기, "top_is_exactly_0.5": bool(min(dw.최고_v, 0.4 + a * dw.주기) == 0.5),
            "need": {f"{v:.3f}": v * v / (2 * a) for v in gv}, "v_for_0.1": math.sqrt(2 * a * 0.1),
            "len_0.5": 0.5 * dw.내다볼_초, "len_0.3": 0.3 * dw.내다볼_초,
            "window_area_share": (gv[-1] - gv[0]) * (gw[-1] - gw[0]) / ((dw.최고_v - dw.최저_v) * 2 * dw.최고_ω)}

    # ---------------- the grey fan of b09 (the whole range on a 6 x 13 grid) and how much of it lies in the window
    gvf, gwf = np.linspace(0, dw.최고_v, 6), np.linspace(-dw.최고_ω, dw.최고_ω, 13)
    inside = [(float(v), float(w)) for w in gwf for v in gvf
              if p81["window_v"][0] <= v <= p81["window_v"][1] and p81["window_w"][0] <= w <= p81["window_w"][1]]
    grey = {"n": len(gvf) * len(gwf), "v": [float(x) for x in gvf], "w": [float(x) for x in gwf], "inside": len(inside),
            "inside_list": inside}

    # ---------------- page 87 (lab23c) and the horizon of 3 s
    var = {}
    for key, cy, v_now in (("pillar_dn", -0.05, 0.4), ("start_v02", 0.05, 0.2), ("both", -0.05, 0.2)):
        r, loc = call(np.zeros(3), v_now, 0.0, pillar(cy))
        var[key] = summary(r, loc, table(loc, False))
        var[key]["pillar_y"], var[key]["v_now"] = cy, v_now
    saved = dw.내다볼_초
    try:
        dw.내다볼_초 = 3.0
        r, loc = call(np.zeros(3), 0.4, 0.0, pts)
        var["horizon3"] = summary(r, loc, table(loc, False))
        var["horizon3"]["steps"] = int(loc["궤적"].shape[1])
    finally:
        dw.내다볼_초 = saved

    # ---------------- the class function at every value of the page's controls (stage dwa:check, 2026-12-10), for the
    # browser checks (check/extra.js): each rollout time of section 4's slider (0.5 to 3.0 s), and three weight settings
    # of section 5 set in the module as the class code reads them
    sweeps = {"horizon": {}, "weights": {}}
    saved_h, saved_w = dw.내다볼_초, dict(dw.무게)
    try:
        for k in range(5, 31):
            dw.내다볼_초 = k / 10
            r, loc = call(np.zeros(3), 0.4, 0.0, pts)
            rows = table(loc, False)
            sweeps["horizon"][f"{k / 10:.1f}"] = {
                "n_dropped": sum(x["reason"] != "kept" for x in rows), "n_contact": sum(x["reason"] == "contact" for x in rows),
                "n_too_fast": sum(x["reason"] == "too_fast" for x in rows), "best": int(r["최선"]),
                "cmd": [float(r["v"]), float(r["ω"])], "blocked": bool(r["막힘"])}
        dw.내다볼_초 = saved_h
        for name, (wg, wc, ws) in (("zero", (0.0, 0.0, 0.0)), ("two", (2.0, 2.0, 2.0)), ("goal0", (0.0, 0.6, 0.4))):
            dw.무게 = {"목표": wg, "여유": wc, "속도": ws}
            r = dw.dwa(np.zeros(3), 0.4, 0.0, np.asarray(GOAL, dtype=float), pts)
            sweeps["weights"][name] = {"weights": [wg, wc, ws], "best": int(r["최선"]), "cmd": [float(r["v"]), float(r["ω"])]}
    finally:
        dw.내다볼_초, dw.무게 = saved_h, saved_w
    assert sweeps["horizon"]["1.5"]["n_dropped"] == 56 and sweeps["horizon"]["3.0"]["n_dropped"] == var["horizon3"]["n_dropped"]

    # ---------------- the closed loop: b10_dwa_vs_pp.py's loop on the b09 scene (it has no file of its own)
    dt, every, tol = 0.01, 10, 0.1          # b10_dwa_vs_pp.py: 0.01 s steps (lines 26, 40), dwa() every 10th (32), stop within 0.1 m (30)

    def loop(check_every_substep=True):
        pose, v, w = np.zeros(3), 0.4, 0.0
        goal = np.asarray(GOAL)
        cycles, path, gaps = [], [[0.0, 0.0]], []
        stop_t = None
        for k in range(4000):
            t = k * dt
            gaps.append((float(np.linalg.norm(pose[:2] - np.asarray(PILLAR["c"]))) - PILLAR["r"] - dw.몸_반지름, t,
                         [float(x) for x in pose]))
            if (check_every_substep or k % every == 0) and np.linalg.norm(pose[:2] - goal) < tol:
                stop_t = t
                break
            if k % every == 0:
                res, loc = call(pose, v, w, pts)
                rows = table(loc, False)
                cycles.append({"k": k // every, "t": t, "pose": [float(x) for x in pose], "now": [float(v), float(w)],
                               "window_v": [float(loc["v_범위"][0]), float(loc["v_범위"][-1])],
                               "window_w": [float(loc["ω_범위"][0]), float(loc["ω_범위"][-1])],
                               "n_dropped": sum(r["reason"] != "kept" for r in rows),
                               "n_contact": sum(r["reason"] == "contact" for r in rows),
                               "n_too_fast": sum(r["reason"] == "too_fast" for r in rows),
                               "best": int(res["최선"]), "cmd": [float(res["v"]), float(res["ω"])], "blocked": bool(res["막힘"])})
                v, w = res["v"], res["ω"]
            pose = mv.유니사이클_걸음(pose, v, w, dt)
            path.append([float(pose[0]), float(pose[1])])
        g = min(gaps, key=lambda x: x[0])
        xs = np.array([p[0] for p in path])
        ys = np.array([p[1] for p in path])
        y_at = float(ys[int(np.argmin(np.abs(xs - 1.1)))])     # the path point nearest to x = 1.1 (5 mm apart)
        drops = [c["n_dropped"] for c in cycles]
        zero_from = next(i for i in range(len(drops)) if all(d == 0 for d in drops[i:]))
        # phases of the run, read off the commands (not class code: a description of its output)
        vs = [c["cmd"][0] for c in cycles]
        last_top = max(i for i, v_ in enumerate(vs) if v_ >= dw.최고_v)               # the last cycle at top speed
        top_again = max(i for i in range(1, len(vs)) if vs[i] >= dw.최고_v > vs[i - 1])
        v_low = min(vs[:last_top + 1])
        low = [i for i in range(last_top + 1) if vs[i] == v_low]
        left_from = next(i for i, c in enumerate(cycles) if c["cmd"][1] > 0)
        near_goal = [{"cycle": c["k"] + 1, "t": c["t"], "dist": float(np.linalg.norm(np.asarray(c["pose"][:2]) - goal)),
                      "v": c["cmd"][0], "reach": c["cmd"][0] * dw.내다볼_초} for c in cycles[-14:]]
        phases = {"top_again_cycle": top_again + 1, "top_again_t": cycles[top_again]["t"],
                  "slow_from_cycle": last_top + 2, "slow_from_t": cycles[last_top + 1]["t"],
                  "v_low": v_low, "v_low_from_t": cycles[low[0]]["t"], "v_low_to_t": cycles[low[-1]]["t"],
                  "left_from_cycle": left_from + 1, "left_from_t": cycles[left_from]["t"],
                  "left_stays": all(c["cmd"][1] > 0 for c in cycles[left_from:]),
                  "zero_from_t": cycles[zero_from]["t"], "zero_from_x": cycles[zero_from]["pose"][0], "near_goal": near_goal}
        return {"dt": dt, "call_every": every, "goal_tol": tol, "stop_t": stop_t, "n_calls": len(cycles), "final_pose": [float(x) for x in pose],
                "final_heading_deg": math.degrees(float(pose[2])),
                "final_goal_dist": float(np.linalg.norm(pose[:2] - goal)), "gap_min": g[0], "gap_t": g[1], "gap_pose": g[2],
                "y_at_x_1.1": y_at, "y_min": float(ys.min()),
                "path_len": float(np.sum(np.hypot(np.diff(xs), np.diff(ys)))),
                "w_cmd_range": [min(c["cmd"][1] for c in cycles), max(c["cmd"][1] for c in cycles)],
                "first_v_top_t": next(c["t"] for c in cycles if c["cmd"][0] >= dw.최고_v),
                "any_blocked": any(c["blocked"] for c in cycles), "zero_from_cycle": zero_from + 1,
                "last_v": [c["cmd"][0] for c in cycles[-5:]], "drops": drops, "phases": phases, "cycles": cycles,
                "path": [[round(x, 6), round(y, 6)] for x, y in path]}
    loop_b10 = loop(True)
    loop_cycle = loop(False)
    loop_b10["per_cycle_check"] = {k: loop_cycle[k] for k in ("stop_t", "n_calls", "final_pose", "final_heading_deg",
                                                              "final_goal_dist")}

    # one cycle later (the second cycle of that loop): the window moves with the command just sent
    c1 = loop_b10["cycles"][1]
    r1, l1 = call(np.asarray(c1["pose"]), c1["now"][0], c1["now"][1], pts)
    cycle1 = summary(r1, l1, table(l1, False))
    cycle1["pose"], cycle1["now"] = c1["pose"], c1["now"]

    # ---------------- b10_dwa_vs_pp.py's one DWA collision, followed step by step (stage dwa:check, 2026-12-10).
    # b10 prints the speed at the deepest overlap only. The DWA branch of its 달리기 (lines 11-42) is copied here with a
    # trace; the copy must print b10's own DWA line, so it is the class run.
    import 추종도구 as fw  # noqa: N813  class module: path tools of b10

    route = fw.다시_찍기(np.array([[0.0, 0.0], [7.0, 0.0]]))
    ang24 = np.linspace(0, 2 * np.pi, 24, endpoint=False)
    ring = np.column_stack([np.cos(ang24), np.sin(ang24)])

    def b10_dwa(t_pass):
        pose, v, w, idx, low, trace, blocked = np.zeros(3), 0.0, 0.0, 0, (np.inf, 0.0), [], []
        for k in range(4000):
            t = k * 0.01
            obs = [(np.array([2.5, 0.1]), 0.3), (np.array([5.0, 1.5 * np.sin(0.5 / 1.5 * (t - t_pass))]), 0.2)]
            gap = min(np.linalg.norm(pose[:2] - c) - r for c, r in obs) - dw.몸_반지름
            low = min(low, (gap, v))
            trace.append((t, float(gap), float(v), [float(x) for x in pose]))
            if np.linalg.norm(pose[:2] - route[-1]) < 0.1:
                break
            if k % 10 == 0:
                idx = fw.가까운_번호(route, pose[:2], idx)
                res = dw.dwa(pose, v, w, route[min(idx + 20, len(route) - 1)], np.vstack([c + r * ring for c, r in obs]))
                v, w = res["v"], res["ω"]
                if res["막힘"]:
                    blocked.append(t)
            pose = mv.유니사이클_걸음(pose, v, w, 0.01)
        return t, low, trace, blocked

    runs = {float(tp): b10_dwa(tp) for tp in np.arange(8.0, 18.5, 1.0)}
    hits = {tp: r for tp, r in runs.items() if r[1][0] < 0}
    deepest = min(r[1] for r in hits.values())
    line = (f"{'DWA':6s}: 11번 중 부딪힘 {len(hits)}번, 걸린 시간 {min(r[0] for r in runs.values()):.1f}~"
            f"{max(r[0] for r in runs.values()):.1f}초, 가장 깊이 겹친 여유 {deepest[0]:+.3f}m, 그 순간 로봇 속도 {deepest[1]:.2f}m/s")
    assert line == printed_class["b10"][1], (line, printed_class["b10"][1])
    assert len(hits) == 1
    (t_pass, (t_end, _, trace, blocked)), = hits.items()
    first = next(i for i, x in enumerate(trace) if x[1] < 0)
    deep = min(range(len(trace)), key=lambda i: (trace[i][1], trace[i][2]))
    halt = next(i for i, x in enumerate(trace) if x[0] > blocked[0])     # the first step after the first blocked call
    assert trace[halt - 1][0] == blocked[0]
    v_at_block = trace[halt - 1][2]                                       # the speed the blocked call started from
    b10_hit = {"label": "b10_dwa_vs_pp.py, DWA, the one run that touches: its loop copied with a trace",
               "t_pass": t_pass, "t_end": t_end, "blocked_first_t": blocked[0], "n_blocked": len(blocked),
               "v_at_block": v_at_block, "window_low_at_block": max(dw.최저_v, v_at_block - dw.가속_v * dw.주기),
               "stop_pose": trace[halt][3], "first_contact_t": trace[first][0], "first_contact_v": trace[first][2],
               "first_contact_pose": trace[first][3], "deepest_t": trace[deep][0], "deepest_gap": trace[deep][1],
               "deepest_v": trace[deep][2], "overlap": [trace[first][0], max(x[0] for x in trace if x[1] < 0)],
               "v_during_overlap": sorted({x[2] for x in trace if x[1] < 0})}

    # ---------------- not class code: the paper's admissible velocities, with the distance along the exact arc
    def first_contact(v, w, centres, radius):
        """Arc length from (0, 0, heading 0) along the exact arc of constant (v, w) to the first point where the
        robot centre comes within 'radius' of one of 'centres'; None when the whole circle (or ray) stays clear."""
        best = math.inf
        if abs(w) < 1e-12:
            for qx, qy in centres:
                perp2 = qy * qy
                if perp2 > radius * radius:
                    continue
                s1 = qx - math.sqrt(radius * radius - perp2)
                if s1 >= 0:
                    best = min(best, s1)
            return None if best == math.inf else best
        r = v / w                                    # signed radius; the circle's centre is (0, r)
        big = abs(r)
        a0 = math.atan2(-r, 0.0)                     # the start (0, 0) seen from the centre
        for qx, qy in centres:
            d = math.hypot(qx, qy - r)
            if d > big + radius or d < abs(big - radius):
                continue
            along = (big * big - radius * radius + d * d) / (2 * d)
            half = math.sqrt(max(big * big - along * along, 0.0))
            mx, my = along * qx / d, r + along * (qy - r) / d
            for sgn in (1, -1):
                px, py = mx + sgn * half * (qy - r) / d, my - sgn * half * qx / d
                ap = math.atan2(py - r, px)
                swept = (ap - a0) % (2 * math.pi) if w > 0 else (a0 - ap) % (2 * math.pi)
                best = min(best, big * swept)
        return None if best == math.inf else best

    def sampled(v, w, centres, radius, ds=2e-4):
        s_max = 2 * math.pi * abs(v / w) if abs(w) > 1e-12 else 5.0
        s = np.arange(int(s_max / ds) + 1) * ds
        if abs(w) < 1e-12:
            px, py = s, np.zeros_like(s)
        else:
            r = v / w
            px, py = r * np.sin(s / r), r * (1 - np.cos(s / r))
        c = np.asarray(centres)
        dmin = np.sqrt((px[:, None] - c[None, :, 0]) ** 2 + (py[:, None] - c[None, :, 1]) ** 2).min(axis=1)
        hit = np.nonzero(dmin < radius)[0]
        return None if len(hit) == 0 else float(s[hit[0]])

    pts_list = [tuple(map(float, p)) for p in pts]
    worst = 0.0
    for row in rows81:
        v, w = row["v"], row["w"]
        d40 = first_contact(v, w, pts_list, dw.몸_반지름)
        dc = first_contact(v, w, [PILLAR["c"]], PILLAR["r"] + dw.몸_반지름)
        chk = sampled(v, w, pts_list, dw.몸_반지름)
        assert (d40 is None) == (chk is None), (v, w, d40, chk)
        if d40 is not None:
            worst = max(worst, abs(d40 - chk))
        row["arc40"], row["arc_circle"] = d40, dc
        row["v_ok"] = d40 is None or v <= math.sqrt(2 * d40 * dw.가속_v)
        turn = None if d40 is None or abs(w) < 1e-12 else d40 * abs(w) / v
        row["w_ok_printed"] = d40 is None or w <= math.sqrt(2 * d40 * dw.가속_ω)
        row["w_ok_abs"] = d40 is None or abs(w) <= math.sqrt(2 * d40 * dw.가속_ω)
        row["w_ok_angle"] = turn is None or abs(w) <= math.sqrt(2 * turn * dw.가속_ω)
    assert worst < 5e-4, worst
    fin40 = [r["arc40"] for r in rows81 if r["arc40"] is not None]
    finc = [r["arc_circle"] for r in rows81 if r["arc_circle"] is not None]
    paper = {"label": "not class code: exact arcs from the start pose; dist = arc length until the centre is within 0.2 m "
                      "of one of the 40 pillar points (arc_circle: within 0.45 m of the pillar centre); eq. (14) with "
                      "the class accelerations 1.0 m/s^2 and 3.0 rad/s^2",
             "min_arc40": min(fin40), "min_arc_circle": min(finc),
             "argmin_arc40": [r["i"] for r in rows81 if r["arc40"] == min(fin40)],
             "never": [r["i"] for r in rows81 if r["arc40"] is None],
             "never_circle": [r["i"] for r in rows81 if r["arc_circle"] is None],
             "max_arc40": max(fin40),
             "n_dropped_v": sum(not r["v_ok"] for r in rows81), "n_dropped_w_printed": sum(not r["w_ok_printed"] for r in rows81),
             "n_dropped_w_abs": sum(not r["w_ok_abs"] for r in rows81), "n_dropped_w_angle": sum(not r["w_ok_angle"] for r in rows81),
             "n_touch_in_horizon": sum(r["arc40"] is not None and r["arc40"] <= r["v"] * dw.내다볼_초 for r in rows81),
             "sampled_worst_m": worst, "max_stop": max(r["stop"] for r in rows81)}
    # the shortest dist and the speed eq. (14) allows there, with the class deceleration and with the paper's 50 cm/s^2
    decel_paper = PAPER_FACTS["decel_v_cm"]["value"] / 100.0
    paper["v_allow_at_min"] = math.sqrt(2 * paper["min_arc40"] * dw.가속_v)
    paper["v_allow_at_min_paper_decel"] = math.sqrt(2 * paper["min_arc40"] * decel_paper)
    paper["n_dropped_v_paper_decel"] = sum(r["arc40"] is not None and r["v"] > math.sqrt(2 * r["arc40"] * decel_paper)
                                           for r in rows81)
    paper["decel_paper"] = decel_paper

    # where the 28 'too fast' candidates are closest, and where they would touch (exact arcs, not class code)
    fast = [r for r in rows81 if r["reason"] == "too_fast"]
    kept = [r for r in rows81 if r["reason"] == "kept"]
    beyond = [r["arc40"] - r["v"] * dw.내다볼_초 for r in fast]
    too_fast = {"label": "not class code: the distance along the exact arc is computed separately",
                "n": len(fast), "closest_at_end": sum(r["d_step"] == params["steps"] for r in fast),
                "kept_closest_at_end": sum(r["d_step"] == params["steps"] for r in kept), "n_kept": len(kept),
                "touch_later": sum(r["arc40"] is not None for r in fast), "beyond": [min(beyond), max(beyond)],
                "arc": [min(r["arc40"] for r in fast), max(r["arc40"] for r in fast)],
                "stop": [min(r["stop"] for r in fast), max(r["stop"] for r in fast)],
                "brake_now_hits": sum(r["stop"] >= r["arc40"] for r in fast),
                "brake_at_end_hits": sum(r["v"] * dw.내다볼_초 + r["stop"] >= r["arc40"] for r in fast),
                "kept_touch_later": sum(r["arc40"] is not None for r in kept),
                "all_closest_at_end": sum(r["d_step"] == params["steps"] for r in rows81)}

    # exact arcs in place of the Euler rollout (one call, not class code)
    def rollout_exact(pose, vs, ws):
        steps = round(dw.내다볼_초 / dw.굴림_간격)
        out = np.zeros((len(vs), steps, 3))
        for i, (v, w) in enumerate(zip(vs, ws, strict=True)):
            p = np.asarray(pose, dtype=float)
            for k in range(steps):
                p = mv.유니사이클_걸음(p, float(v), float(w), dw.굴림_간격)
                out[i, k] = p
        return out
    saved_roll = dw.후보_굴리기
    try:
        dw.후보_굴리기 = rollout_exact
        re_, le_ = call(np.zeros(3), 0.4, 0.0, pts)
    finally:
        dw.후보_굴리기 = saved_roll
    rows_e = table(le_, False)
    se = summary(re_, le_, rows_e)
    diff = np.linalg.norm(le_["궤적"][:, -1, :2] - loc81["궤적"][:, -1, :2], axis=1)
    exact = {"label": "not class code: 후보_굴리기 replaced by exact arcs (class 유니사이클_걸음, 0.1 s steps) for one call",
             "n_dropped": se["n_dropped"], "n_contact": se["n_contact"], "n_too_fast": se["n_too_fast"], "cmd": se["cmd"],
             "changed": [[r["i"], rows81[r["i"]]["reason"], r["reason"]] for r in rows_e if r["reason"] != rows81[r["i"]]["reason"]],
             "end_diff_max": float(diff.max()), "end_diff_mean": float(diff.mean())}

    # the circle of the Euler points of the choice (not class code)
    b = rows81[p81["best"]]
    v, w, dt = b["v"], b["w"], dw.굴림_간격
    pts_e = np.vstack([[0.0, 0.0], loc81["궤적"][p81["best"], :, :2]])
    (x1, y1), (x2, y2), (x3, y3) = pts_e[0], pts_e[7], pts_e[15]
    den = 2 * (x1 * (y2 - y3) + x2 * (y3 - y1) + x3 * (y1 - y2))
    ux = ((x1**2 + y1**2) * (y2 - y3) + (x2**2 + y2**2) * (y3 - y1) + (x3**2 + y3**2) * (y1 - y2)) / den
    uy = ((x1**2 + y1**2) * (x3 - x2) + (x2**2 + y2**2) * (x1 - x3) + (x3**2 + y3**2) * (x2 - x1)) / den
    rad = math.hypot(x1 - ux, y1 - uy)
    resid = float(np.max(np.abs(np.hypot(pts_e[:, 0] - ux, pts_e[:, 1] - uy) - rad)))
    exact_end = mv.유니사이클_걸음(np.zeros(3), v, w, dw.내다볼_초)
    euler = {"label": "not class code", "v": v, "w": w, "centre": [float(ux), float(uy)], "radius": rad,
             "formula": v * dt / (2 * math.sin(abs(w) * dt / 2)), "v_over_w": v / abs(w), "residual": resid,
             "turn": math.atan2(0.0 * uy - (v / w) * ux, 0.0 * ux + (v / w) * uy), "half_turn": abs(w) * dt / 2,
             "rel": rad / (v / abs(w)) - 1, "exact_end": [float(x) for x in exact_end],
             "end_diff": float(np.linalg.norm(np.asarray(b["end"][:2]) - exact_end[:2]))}
    assert abs(rad - euler["formula"]) < 1e-12 and resid < 1e-12

    straight = {"x40": first_contact(gv[-1], 0.0, pts_list, dw.몸_반지름),
                "xcircle": first_contact(gv[-1], 0.0, [PILLAR["c"]], PILLAR["r"] + dw.몸_반지름),
                "xcircle_formula": PILLAR["c"][0] - math.sqrt((PILLAR["r"] + dw.몸_반지름) ** 2 - PILLAR["c"][1] ** 2)}
    assert abs(straight["xcircle"] - straight["xcircle_formula"]) < 1e-12

    data = {
        "made": "gen_data.py (stage dwa:page, 2026-12-10; the English code and printed lines since stage pages:en, 2026-12-15)",
        "source": {**{k: v for k, v in source.items() if k != "dir"},
                   "en": {k: v for k, v in english.items() if k != "dir"}},
        "python": platform.python_version(), "numpy": np.__version__,
        # what the page shows: the English rewrite's lines and printed lines (class names and lines: printed_class)
        "code": shown,
        "printed": printed, "printed_class": printed_class, "deck_p96": DECK_P96,
        "params": params,
        "scene": {"pose": [0.0, 0.0, 0.0], "v": 0.4, "w": 0.0, "pillar_c": list(PILLAR["c"]), "pillar_r": PILLAR["r"],
                  "pillar_n": PILLAR["n"], "goal": list(GOAL), "points": [[float(x), float(y)] for x, y in pts],
                  "inflated_r": PILLAR["r"] + dw.몸_반지름},
        "p81": p81, "named": named, "windows": windows, "stop": stop, "grey": grey, "var": var,
        "loop": loop_b10, "cycle1": cycle1, "paper": paper, "too_fast": too_fast, "exact": exact, "euler": euler,
        "straight": straight, "b10_hit": b10_hit, "sweeps": sweeps,
        "paper_facts": PAPER_FACTS,
    }
    data["reference_check"] = compare_reference(data, Path(args.reference))
    Path(args.out).write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"p81: window v {p81['window_v']} w {p81['window_w']}; dropped {p81['n_dropped']} = {p81['n_contact']} + "
          f"{p81['n_too_fast']}; choice {p81['cmd']}; runner-up {rows81[p81['runner']]['v']}, {rows81[p81['runner']]['w']}")
    print(f"loop: {loop_b10['n_calls']} calls, stop {loop_b10['stop_t']} s, gap {loop_b10['gap_min']:.6f} at {loop_b10['gap_t']}")
    print(f"reference: {data['reference_check']['compared']} values equal (largest difference {data['reference_check']['max_diff']:.2e})")
    print(f"OK: data.json written, {Path(args.out).stat().st_size:,} bytes")


def compare_reference(data: dict, ref_path: Path) -> dict:
    """Every number that data/reference.json (stage dwa:ref) also has must agree with ours."""
    ref = json.loads(ref_path.read_text(encoding="utf-8"))
    n, worst = 0, 0.0

    def same(ours, theirs, tol, what):
        nonlocal n, worst
        if isinstance(theirs, (list, tuple)):
            assert len(ours) == len(theirs), (what, ours, theirs)
            for i, (a, b) in enumerate(zip(ours, theirs, strict=True)):
                same(a, b, tol, f"{what}[{i}]")
            return
        if isinstance(theirs, (bool, str)) or theirs is None:
            assert ours == theirs, (what, ours, theirs)
        else:
            d = abs(float(ours) - float(theirs))
            assert d <= tol, (what, ours, theirs)
            worst = max(worst, d)
        n += 1

    t6 = 6e-7                                     # reference.json keeps six decimals
    p, rp = data["p81"], ref["p81"]
    same(p["window_v"], rp["window_v"], t6, "window_v")
    same(p["window_w"], rp["window_omega"], t6, "window_w")
    same(p["grid_v"], rp["grid_v"], t6, "grid_v")
    same(p["grid_w"], rp["grid_omega"], t6, "grid_w")
    for key, rkey in (("n", "n_candidates"), ("n_dropped", "n_dropped"), ("n_contact", "n_contact"),
                      ("n_too_fast", "n_too_fast"), ("n_kept", "n_kept")):
        same(p[key], rp[rkey], 0, key)
    same([[c["v"], c["kept"], c["contact"], c["too_fast"]] for c in p["per_v"]],
         [[c["v"], c["kept"], c["contact"], c["too_fast"]] for c in rp["per_v_from_bottom"]], t6, "per_v")
    same(p["cmd"], [rp["choice"]["v"], rp["choice"]["omega"]], t6, "choice")
    same(p["gap"], rp["score_gap_best_runner_up"], 2e-6, "gap")
    same([[p["cand"][i]["v"], p["cand"][i]["w"], p["cand"][i]["raw"]] for i in p["rank"]],
         [[t["v"], t["omega"], t["total"]] for t in rp["top5"]], t6, "top5")
    names = {"r": "reason", "too_fast_for_clearance": "too_fast"}
    for mine, theirs in zip(p["cand"], ref["p81_candidates"], strict=True):
        same([mine["v"], mine["w"], mine["d"], mine["d_step"] * 0.1, mine["v_allow"], mine["end_dist"], mine["t_goal"],
              mine["t_clear"], mine["t_speed"], mine["stop"]],
             [theirs["v"], theirs["omega"], theirs["clearance_d_min"], theirs["d_min_at_s"], theirs["v_allowed_sqrt_2a_dmin"],
              theirs["goal_dist_end"], theirs["term_goal"], theirs["term_clearance"], theirs["term_speed"],
              theirs["braking_distance_v2_2a"]], t6, f"cand {mine['i']}")
        same(mine["end"], theirs["end_pose"], t6, f"end {mine['i']}")
        same(mine["reason"], names.get(theirs["reason"], theirs["reason"]), 0, f"reason {mine['i']}")
        if theirs["score"] is not None or mine["score"] is not None:
            same(mine["score"], theirs["score_class"], t6, f"score {mine['i']}")
        same(mine["arc40"], theirs["not_class_dist_along_exact_arc_40pts"], t6, f"arc40 {mine['i']}")
        same(mine["arc_circle"], theirs["not_class_dist_along_exact_arc_true_circle"], t6, f"arc circle {mine['i']}")
    grid = ref["p81_reason_grid"]["grid"]
    letters = {"K": "K", "T": "T", "C": "C"}
    same("".join(letters[ch] for row in grid for ch in row), p["reasons"], 0, "reason grid")
    for key, rkey in (("pillar_dn", "pillar_y_-0.05"), ("start_v02", "start_v_0.2"), ("both", "both_changes")):
        mine, theirs = data["var"][key], ref["variations_p87"][rkey]
        same(mine["n_dropped"], theirs["n_dropped"], 0, f"{key} dropped")
        same(mine["cmd"], [theirs["choice"]["v"], theirs["choice"]["omega"]], t6, f"{key} choice")
        same(mine["window_v"], theirs["window_v"], t6, f"{key} window")
        if "per_v_from_bottom" in theirs:
            same([[c["kept"], c["contact"], c["too_fast"]] for c in mine["per_v"]],
                 [[c["kept"], c["contact"], c["too_fast"]] for c in theirs["per_v_from_bottom"]], 0, f"{key} per v")
        if "runner_up" in theirs:
            i = mine["runner"]
            same([mine["grid_v"][i % 7], mine["grid_w"][i // 7]], theirs["runner_up"], t6, f"{key} runner-up")
    h, rh = data["var"]["horizon3"], ref["horizon_3s"]
    same([h["n_dropped"], h["n_contact"], h["n_too_fast"], h["steps"]], [rh["n_dropped"], rh["n_contact"], rh["n_too_fast"],
                                                                     rh["rollout_steps"]], 0, "horizon3")
    same(h["cmd"], [rh["choice"]["v"], rh["choice"]["omega"]], t6, "horizon3 choice")
    c1, rc1 = data["cycle1"], ref["one_cycle_later"]
    same(c1["pose"], rc1["pose"], t6, "cycle1 pose")
    same([c1["window_v"], c1["window_w"]], [rc1["window_v"], rc1["window_omega"]], t6, "cycle1 window")
    same([c1["n_dropped"], c1["n_contact"], c1["n_too_fast"]], [rc1["n_dropped"], rc1["n_contact"], rc1["n_too_fast"]], 0, "cycle1")
    same(c1["cmd"], [rc1["choice"]["v"], rc1["choice"]["omega"]], t6, "cycle1 choice")
    lp, rl = data["loop"], ref["closed_loop"]
    rb = rl["b10_style"]
    same([lp["stop_t"], lp["n_calls"]], [rb["stop_time_s"], rb["n_dwa_calls"]], 1e-9, "loop stop")
    same(lp["final_pose"], rb["final_pose"], t6, "loop final pose")
    same([lp["final_heading_deg"], lp["final_goal_dist"], lp["gap_min"], lp["gap_t"]],
         [rb["final_heading_deg"], rb["final_goal_dist"], rb["min_gap_true_circle_every_0.01s"]["gap"],
          rb["min_gap_true_circle_every_0.01s"]["t"]], t6, "loop numbers")
    same(lp["drops"], rl["discarded_per_cycle"], 0, "loop drops")
    same([[c["t"], c["cmd"][0], c["cmd"][1]] for c in lp["cycles"]], rl["commands_all_t_v_omega"], t6, "loop commands")
    same([lp["y_at_x_1.1"], lp["path_len"]], [rl["details"]["y_at_x_1.1"], rl["details"]["path_length_m"]], 1e-9, "loop path")
    same(lp["w_cmd_range"], rl["details"]["omega_range_cmd"], 1e-12, "loop w range")
    pc, rpc = lp["per_cycle_check"], rl["check_per_cycle"]
    same([pc["stop_t"], pc["n_calls"]] + pc["final_pose"], [rpc["stop_time_s"], rpc["n_dwa_calls"]] + rpc["final_pose"], t6, "loop per cycle")
    pa, rpa = data["paper"], ref["not_class_paper_rule"]
    same([pa["min_arc40"], pa["min_arc_circle"], len(pa["never"]), pa["n_dropped_v"], pa["n_dropped_w_abs"],
          pa["n_dropped_w_angle"], pa["n_touch_in_horizon"]],
         [rpa["min_dist_40pts"], rpa["min_dist_true_circle"], rpa["n_no_contact_full_circle_40pts"], rpa["n_dropped_v_rule"],
          rpa["n_dropped_w_rule_as_printed"], rpa["n_dropped_w_rule_angle_version"], rpa["n_contact_within_1.5s_exact_arc"]],
         t6, "paper")
    same(sorted([data["p81"]["cand"][i]["v"], data["p81"]["cand"][i]["w"]] for i in pa["never"]),
         sorted(rpa["no_contact_full_circle_40pts"]), t6, "paper never")
    ex, rex = data["exact"], ref["not_class_exact_arcs"]
    same([ex["n_dropped"], ex["n_contact"], ex["n_too_fast"]], [rex["n_dropped"], rex["n_contact"], rex["n_too_fast"]], 0, "exact")
    same(ex["cmd"], rex["choice"] if isinstance(rex["choice"], list) else [rex["choice"]["v"], rex["choice"]["omega"]], t6, "exact choice")
    same([ex["end_diff_max"], ex["end_diff_mean"]], [rex["end_point_diff_max_m"], rex["end_point_diff_mean_m"]], 1e-12, "exact ends")
    eu, reu = data["euler"], ref["not_class_euler_circle"]
    same([eu["radius"], eu["formula"], eu["v_over_w"]] + eu["centre"], [reu["fit_radius"], reu["radius_formula"], reu["v_over_w"]]
         + reu["fit_centre"], 1e-9, "euler circle")
    tf, rtf = data["too_fast"], ref["too_fast_analysis"]
    same([tf["n"], tf["closest_at_end"], tf["touch_later"], tf["brake_now_hits"], tf["brake_at_end_hits"],
          tf["kept_closest_at_end"], tf["kept_touch_later"]],
         [rtf["n"], rtf["d_min_at_rollout_end"], rtf["touch_later_on_exact_arc"], rtf["braking_now_would_hit"],
          rtf["braking_at_rollout_end_would_hit"], rtf["kept_with_d_min_at_end"], rtf["kept_that_touch_later"]], 0, "too fast")
    same(tf["beyond"], rtf["touch_beyond_rollout_end_m"], t6, "too fast beyond")
    st, rst = data["straight"], ref["p81_straight_first_touch_x"]
    same([st["x40"], st["xcircle"]], [rst["40_points"], rst["true_circle"]], t6, "straight")
    g, rg = data["grey"], ref["b09_grey_fan"]
    same([g["n"]] + g["v"] + g["w"], [rg["n"]] + rg["v"] + rg["omega"], 1e-15, "grey")
    return {"compared": n, "max_diff": worst}


if __name__ == "__main__":
    main()
