"""Data and 2D pictures for the chapter 13 3D views (self-study/fig3d), made from the class code itself.

Usage (from any folder):
    python -X utf8 gen_figures.py --code <copy of src/13-path-planning> [--views cspace,potential] [--out DIR]

--code is a scratch copy of the committed class version
(git -C C:/opt/sesac/robotics show HEAD:src/13-path-planning/<file>), never the course repository itself:
the class scripts save pictures into the current folder, so this script runs them in a temporary folder.
The only change made to a class script before running it is its Mac font name ("AppleGothic"), which is
replaced by a Korean font that exists here, so that the class picture can show its Korean labels.

Views: cspace (16th session), bfs (17th), potential, potcut and navfn (18th), inflate (16th) and arm3 (20th).
potcut is the figure of deck page 57 (the height along the straight line y = 1 from the start to the goal),
drawn again from the class function 퍼텐셜(), with the data of its 3D view (the same cut on the surface U(x, y)).
inflate and arm3 import MuJoCo: run them with an environment built from the course uv.lock
(mujoco 4.0.1, numpy 2.5.5, scipy 1.18.1, matplotlib 3.11.2).

Writes <out>/data/<view>.json and <out>/img/<view>.png, prints one summary line per view and OK last.
"""
import argparse
import base64
import contextlib
import importlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import types
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import font_manager

HERE = Path(__file__).resolve().parent
ALL_VIEWS = ["cspace", "bfs", "potential", "potcut", "navfn", "inflate", "arm3", "sampling", "smooth", "armpot", "cspace3"]
DPI = 150
POTENTIAL_CLIP = 3.0  # the wall (obstacle) term of U is cut at this value where it runs off to infinity
POTCUT_TOP = 4.0  # potcut: the top of the window of deck page 57 (U from 0 to 4); the 3D surface is cut flat here
POTCUT_CAP = 8.0  # potcut: profiles are stored as uint16 over [0, 8] (the start is 4.5, the room's corners 7.25)
# The axes of the figure on deck page 57, measured on a 150 dpi render of the page (Ghostscript): the spines sit
# at x = -0.6 and 3.7 and at U = -0.2 and 4.0 (ticks every 0.5 m and every 1). STATE.md, section p57, has the numbers.
POTCUT_AXES = {"x": [-0.6, 3.7], "U": [-0.2, 4.0]}
POTCUT_COLORS = {"curve": "#0b6b70", "wall": "#5b6567", "min": "#c8462e", "grid": "#e6e6e6"}  # sampled on page 57
FONT_CANDIDATES = ("Malgun Gothic", "AppleGothic", "NanumGothic", "Noto Sans CJK KR", "Noto Sans KR")


def korean_font() -> str | None:
    names = {f.name for f in font_manager.fontManager.ttflist}
    return next((n for n in FONT_CANDIDATES if n in names), None)


def b64(raw: bytes) -> str:
    return base64.b64encode(raw).decode("ascii")


def bits_b64(mask: np.ndarray) -> str:
    """Row-major bits, most significant bit first in each byte (np.packbits)."""
    return b64(np.packbits(np.asarray(mask, dtype=np.uint8).ravel()).tobytes())


def u16_b64(values: np.ndarray) -> str:
    return b64(np.asarray(values, dtype="<u2").ravel().tobytes())


def rounded(a, nd: int):
    return np.round(np.asarray(a, dtype=float), nd).tolist()


class Context:
    """Imports class modules from --code and runs class scripts in a temporary folder."""

    def __init__(self, code: Path, work: Path, font: str | None) -> None:
        self.code, self.work, self.font = code, work, font
        sys.path.insert(0, str(code))
        self.cache: dict[str, tuple[dict, list[str]]] = {}

    def mod(self, name: str):
        return importlib.import_module(name)

    def run(self, script: str) -> tuple[dict, list[str]]:
        """Execute a class script as __main__; return its globals and printed lines (cached)."""
        if script in self.cache:
            return self.cache[script]
        path = self.code / script
        src = path.read_text(encoding="utf-8")
        if self.font:
            src = src.replace('"AppleGothic"', json.dumps(self.font))
        glb = {"__name__": "__main__", "__file__": str(path)}
        buf, old = io.StringIO(), os.getcwd()
        os.chdir(self.work)
        try:
            with contextlib.redirect_stdout(buf):
                exec(compile(src, str(path), "exec"), glb)  # noqa: S102 - runs a class script from --code
        finally:
            os.chdir(old)
            plt.close("all")
        self.cache[script] = (glb, buf.getvalue().splitlines())
        return self.cache[script]


def style_axes(ax) -> None:
    ax.tick_params(labelsize=8)


def save(fig, path: Path) -> None:
    fig.tight_layout()
    fig.savefig(path, dpi=DPI)
    plt.close(fig)


# ---------------------------------------------------------------- 16th session: joint space of the two-link arm

POSES = {"가": (-20, 40), "나": (85, 30), "다": (40, 0), "라": (110, -60)}  # b03_cspace_arm.py
POSE_COLORS = {"가": "tab:blue", "나": "tab:green", "다": "tab:red", "라": "tab:purple"}
DECK_PROBE_POSES = [(0, 90), (45, 45), (-90, 0), (85, 100)]  # deck path page 20: measure the clearance of four poses


def make_cspace(ctx: Context, out: Path) -> tuple[dict, str]:
    arm, plan = ctx.mod("팔공간"), ctx.mod("표본계획")
    link = ctx.mod("두링크")
    _, printed_b03 = ctx.run("b03_cspace_arm.py")
    _, printed_b11 = ctx.run("b11_prm_rrt.py")
    blocked = arm.관절공간_지도(간격_도=1)  # [shoulder index, elbow index], -180..180 deg in 1 deg steps
    assert blocked.shape == (361, 361)
    seam_q1 = bool((blocked[0] == blocked[-1]).all())
    seam_q2 = bool((blocked[:, 0] == blocked[:, -1]).all())

    poses = []
    for name, (a, b) in POSES.items():
        q = np.deg2rad([a, b])
        clearance = float(arm.여유(q))
        poses.append({"name": name, "q": [a, b], "clearance": round(clearance, 4), "hit": clearance < 0})

    start, goal = np.deg2rad([-20.0, 40.0]), np.deg2rad([85.0, 30.0])  # b11_prm_rrt.py: poses 가 and 나
    # the check points of 선분_충돌(start, goal) with its default spacing 0.02 rad (the two lines of 팔공간.py)
    count = int(np.ceil(np.linalg.norm(goal - start) / 0.02)) + 1
    samples = start + np.linspace(0, 1, count)[:, None] * (goal - start)
    hits = arm.여유(samples) < 0
    assert bool(hits.any()) == arm.선분_충돌(start, goal)

    path, points, edges = plan.PRM(start, goal, arm.충돌, arm.선분_충돌, arm.하한, arm.상한,
                                   np.random.default_rng(0))
    pairs = [(i, j) for i, nb in edges.items() for j, _ in nb if i < j]
    n_edges = sum(map(len, edges.values())) // 2
    assert n_edges == len(pairs)

    probe = [{"q": [a, b], "clearance": round(float(arm.여유(np.deg2rad([a, b]))), 6)} for a, b in DECK_PROBE_POSES]

    checks = [(-20, 40), (85, 30), (40, 0), (110, -60), (-180, 0), (180, 180), (0, -90), (-135, 120)]
    elbows, tips = arm.관절_점들(np.deg2rad(np.array(checks, dtype=float)))
    fk = [{"q": list(q), "elbow": rounded(e, 6), "tip": rounded(t, 6)} for q, e, t in zip(checks, elbows, tips, strict=True)]

    data = {
        "view": "cspace", "session": 16, "deck": "path2", "deck_pages": [19, 20, 22, 24, 71],
        "class_files": ["arm_cspace.py", "two_link.py", "b03_cspace_arm.py", "sampling_planners.py", "b11_prm_rrt.py"],
        "grid": {"n": 361, "start_deg": -180, "step_deg": 1, "order": "shoulder-major", "bits": bits_b64(blocked),
                 "blocked_percent": round(float(blocked.mean() * 100), 1),
                 "seam_q1_equal": seam_q1, "seam_q2_equal": seam_q2},
        "arm": {"L1": link.위팔, "L2": link.아래팔, "link_radius": arm.링크_반지름,
                "obstacles": rounded(arm.장애물들, 4)},
        "poses": poses,
        "straight": {"from": "가", "to": "나", "spacing_rad": 0.02, "count": count, "hits": int(hits.sum()),
                     "points": rounded(np.rad2deg(samples), 3), "hit": hits.astype(int).tolist(),
                     "collides": bool(hits.any()), "length_rad": round(float(np.linalg.norm(goal - start)), 3)},
        "prm": {"seed": 0, "n_points": len(points), "n_edges": n_edges,
                "length_rad": round(plan.경로_길이(path), 3), "path": rounded(np.rad2deg(path), 3),
                "points": rounded(np.rad2deg(points), 2), "edges": [k for p in pairs for k in p]},
        "fk_checks": fk,
        "printed": {"b03_cspace_arm.py": printed_b03, "b11_prm_rrt.py": printed_b11},
        "labels": {"q1": "어깨 q₁", "q2": "팔꿈치 q₂", "start": "가 (시작)", "goal": "나 (목표)",
                   "fold": "접기", "flat": "평면", "cylinder": "원기둥", "torus": "고리",
                   "roadmap": "PRM 길 지도 보기", "safe": "안전", "hit": "부딪힘"},
        "title": "관절 공간을 접은 고리",
        "caption": ("어깨 q₁과 팔꿈치 q₂는 −180도와 180도가 같은 자세입니다. 그래서 관절 공간의 정사각형은 "  # noqa: RUF001
                    "왼쪽 끝과 오른쪽 끝, 아래 끝과 위 끝이 이어집니다. 접기 막대로 정사각형을 원기둥으로, "
                    "다시 고리(토러스, torus)로 접어 봅니다. 청록색 선(q₂ = ±180도)끼리 먼저 붙고, 갈색 선"
                    "(q₁ = ±180도)끼리 다음에 붙습니다. 회색은 팔이 장애물에 부딪히는 자세입니다. "
                    "파랑과 빨강 점은 곧은 선 가 → 나를 0.02rad마다 검사한 94점(빨강 26점은 부딪힘)이고, "
                    "주황 선은 PRM(씨앗 0)이 찾은 3.684rad 경로입니다. 수업 코드의 PRM은 정사각형 안에서만 "
                    "점을 뽑고 곧게 이으므로 끝과 끝이 이어진 길은 쓰지 않습니다. 고리는 안쪽이 줄고 바깥이 "
                    "늘어나 넓이가 정사각형과 다릅니다. 이어짐만 보여 줍니다. 점을 가리키거나 아래 막대로 "
                    "각도를 고르면 그 자세의 팔이 작업 공간 그림에 나옵니다."),
        "alt": "어깨와 팔꿈치 각도의 정사각형 관절 공간을 고리 모양으로 접은 3차원 그림",
    }

    fig, ax = plt.subplots(figsize=(5.6, 5.0))
    ax.imshow(blocked.T, origin="lower", extent=[-180, 180, -180, 180], cmap="gray_r", vmin=0, vmax=1.6)
    deg = np.rad2deg(samples)
    ax.plot(*deg[~hits].T, "o", color="tab:blue", markersize=2.5, label="곧은 선 가 → 나: 안전")
    ax.plot(*deg[hits].T, "o", color="tab:red", markersize=2.5, label="곧은 선 가 → 나: 부딪힘")
    ax.plot(*np.rad2deg(path).T, color="tab:orange", linewidth=2, label=f"PRM 경로 {plan.경로_길이(path):.3f}rad")
    for p in poses:
        a, b = p["q"]
        ax.plot(a, b, "o", color=POSE_COLORS[p["name"]], markersize=6)
        ax.annotate(p["name"], (a, b), textcoords="offset points", xytext=(6, 4), color=POSE_COLORS[p["name"]],
                    fontsize=12)
    ax.set(title="관절 공간: 회색은 부딪히는 자세", xlabel="어깨 q₁ (도)", ylabel="팔꿈치 q₂ (도)",
           xticks=[-180, -90, 0, 90, 180], yticks=[-180, -90, 0, 90, 180])
    ax.legend(fontsize=7, loc="lower left")
    style_axes(ax)
    save(fig, out / "img" / "cspace.png")
    data["probe_poses"] = {"deck_page": 20, "poses": probe}
    summary = (f"cspace: blocked {data['grid']['blocked_percent']}%, seams equal {seam_q1}/{seam_q2}, "
               f"straight {count} points {int(hits.sum())} hit, PRM {len(points)} points {n_edges} edges "
               f"{data['prm']['length_rad']} rad")
    return data, summary


# ---------------------------------------------------------------- 17th session: BFS wave

BFS_ROW = ('".S..#..G.."', '".S.....G.."')  # deck path page 36: the third row of the map, then with a hole


def make_bfs(ctx: Context, out: Path) -> tuple[dict, str]:
    g, printed = ctx.run("b04_bfs_wave.py")
    rows, cols, grid_map = g["행수"], g["열수"], g["지도"]
    steps = [[-1 if grid_map[r][c] == "#" else int(g["걸음"][(r, c)]) for c in range(cols)] for r in range(rows)]
    start, goal = g["시작"], g["목표"]
    data = {
        "view": "bfs", "session": 17, "deck": "path2", "deck_pages": [34, 35, 36],
        "class_files": ["b04_bfs_wave.py"],
        "rows": rows, "cols": cols, "steps": steps, "start": list(start), "goal": list(goal),
        "goal_steps": steps[goal[0]][goal[1]], "max_steps": max(max(r) for r in steps),
        "printed": {"b04_bfs_wave.py": printed},
        "labels": {"start": "S 시작 (0)", "goal": "G 목표 (10)", "wall": "벽"},
        "title": "BFS 걸음 수를 높이로",
        "caption": ("BFS가 칸마다 적은 걸음 수를 기둥 높이로 세웠습니다. 시작 S(0)에서 한 겹마다 1씩 높아지고, "
                    "물결은 벽 위아래로 갈라집니다. 위로 돈 물결이 10걸음에 목표 G에 닿고, 아래로 돈 물결과는 G의 오른쪽 "
                    "아래에서 12걸음에 만납니다. G에서 1씩 낮아지는 기둥을 따라 내려가면 가장 짧은 길입니다."),
        "alt": "6행 10열 격자의 BFS 걸음 수를 기둥 높이로 나타낸 3차원 그림",
    }
    data["map"] = list(grid_map)
    src = (ctx.code / "b04_bfs_wave.py").read_text(encoding="utf-8")
    assert src.count(BFS_ROW[0]) == 1
    hg, hole_printed = exec_source(ctx, src.replace(BFS_ROW[0], BFS_ROW[1]), ctx.code / "b04_bfs_wave.py")
    hmap = hg["지도"]
    hsteps = [[-1 if hmap[r][c] == "#" else int(hg["걸음"][(r, c)]) for c in range(cols)] for r in range(rows)]
    data["hole"] = {"row": 2, "from": BFS_ROW[0].strip('"'), "to": BFS_ROW[1].strip('"'), "map": list(hmap),
                    "steps": hsteps, "goal_steps": hsteps[goal[0]][goal[1]], "max_steps": max(max(r) for r in hsteps),
                    "printed": hole_printed, "deck_page": 36}
    arr = np.array(steps, dtype=float)
    shown = np.ma.masked_where(arr < 0, arr)
    fig, ax = plt.subplots(figsize=(5.6, 3.8))
    cmap = plt.get_cmap("YlGnBu_r").copy()
    cmap.set_bad("dimgray")
    ax.imshow(shown, cmap=cmap, vmin=0, vmax=data["max_steps"] + 2)
    for r in range(rows):
        for c in range(cols):
            v = steps[r][c]
            text = "#" if v < 0 else str(v)
            ax.text(c, r, text, ha="center", va="center", fontsize=10,
                    color="white" if v < 0 or v <= 4 else "black")
    for (r, c), color in [(start, "tab:orange"), (goal, "tab:red")]:
        ax.add_patch(plt.Rectangle((c - 0.5, r - 0.5), 1, 1, fill=False, edgecolor=color, linewidth=2.5))
    ax.set(title=f"BFS 걸음 수 지도: 목표까지 {data['goal_steps']}걸음", xticks=[], yticks=[])
    save(fig, out / "img" / "bfs.png")
    return data, (f"bfs: {rows}x{cols}, goal {data['goal_steps']} steps, max {data['max_steps']}; with the hole "
                  f"{data['hole']['goal_steps']} steps, max {data['hole']['max_steps']}")


# ---------------------------------------------------------------- 18th session: potential field and distance field

def draw_walls(ax, walls) -> None:
    for x0, x1, y0, y1 in walls:
        ax.add_patch(plt.Rectangle((x0, y0), x1 - x0, y1 - y0, color="dimgray"))


DECK_STARTS = [(0.0, 1.0), (0.0, 2.3), (1.5, 2.2), (2.5, 0.0)]  # path page 55 (the first is the class START)
FUNNEL_STARTS = [(0.0, 2.0), (0.0, 2.25)]  # potential/draft.md A2: the top end of the funnel at x = 0 lies between
PERIODS = [0.01, 0.05, 0.07, 0.08, 0.1]  # potential/draft.md A3: steps of the walk, 60 s each
ALT_GAINS = {"ATTRACTIVE_GAIN": 0.5, "REPULSIVE_GAIN": 0.05, "REPULSIVE_RANGE": 0.6}  # a second set for the JS check


def walk(pf: ClassModule, pb: ClassModule, start, period: float, steps: int, keep: int = 0):
    """The loop of b08_potential.py from another start or with another period; returns the end and the last x."""
    pos, xs = np.array(start, dtype=float), []
    for _ in range(steps):
        pos = pos + pb.limit_speed(pf.negative_gradient(pos)) * period
        xs.append(float(pos[0]))
    return pos, xs[-keep:] if keep else []


def explore_refs(ctx: Context) -> dict:
    pf, pb, scene = class_module(ctx, "potential_field"), class_module(ctx, "pointbot"), class_module(ctx, "u_wall_scene")
    goal = np.asarray(scene.GOAL)

    def result(pos) -> dict:
        return {"end": [float(v) for v in pos], "to_goal": float(np.linalg.norm(goal - pos)),
                "to_wall": float(scene.distance_to_wall(pos)[0]), "U": float(pf.potential(pos))}

    out = {"steps": 6000, "period": 0.01, "max_speed": pb.MAX_SPEED, "deck_starts": [], "funnel_starts": [],
           "periods": [], "deck_pages": {"starts": 55, "path2_starts": 75}}
    for st in DECK_STARTS:
        out["deck_starts"].append({"start": list(st), **result(walk(pf, pb, st, 0.01, 6000)[0])})
    for st in FUNNEL_STARTS:
        out["funnel_starts"].append({"start": list(st), **result(walk(pf, pb, st, 0.01, 6000)[0])})
    for h in PERIODS:
        pos, xs = walk(pf, pb, DECK_STARTS[0], h, round(60 / h), keep=4)
        out["periods"].append({"period": h, "steps": round(60 / h), "end": [float(v) for v in pos], "last_x": xs})
    saved = {k: getattr(pf, k) for k in ALT_GAINS}
    try:
        for k, v in ALT_GAINS.items():
            set_constant(pf, k, v)
        alt = [{"start": list(st), **result(walk(pf, pb, st, 0.01, 6000)[0])} for st in DECK_STARTS[:2]]
        probe = [[x, y, float(pf.potential(np.array([x, y]))), *[float(v) for v in pf.negative_gradient(np.array([x, y]))]]
                 for x, y in [(0.0, 1.0), (1.75, 1.0), (1.5, 1.45), (2.3, 0.2), (0.9, 0.35)]]
    finally:
        for k, v in saved.items():
            set_constant(pf, k, v)
    out["alt"] = {"gains": {"k": ALT_GAINS["ATTRACTIVE_GAIN"], "eta": ALT_GAINS["REPULSIVE_GAIN"],
                            "d0": ALT_GAINS["REPULSIVE_RANGE"]}, "runs": alt, "probe": probe}
    out["probe"] = [[x, y, float(pf.potential(np.array([x, y]))), *[float(v) for v in pf.negative_gradient(np.array([x, y]))]]
                    for x, y in [(0.0, 1.0), (1.75, 1.0), (1.5, 1.45), (2.3, 0.2), (0.9, 0.35), (1.95, 1.0)]]
    return out


def make_potential(ctx: Context, out: Path) -> tuple[dict, str]:
    pot, scene = ctx.mod("퍼텐셜"), ctx.mod("디귿장면")
    g, printed_b09 = ctx.run("b09_navfn.py")
    _, printed_b08 = ctx.run("b08_potential.py")
    xs = np.round(np.linspace(-0.5, 3.5, 161), 6)
    ys = np.round(np.linspace(-0.5, 2.5, 121), 6)
    pot_u = np.array([[pot.퍼텐셜(np.array([x, y])) for y in ys] for x in xs])  # [ix, iy]
    gx, gy = np.meshgrid(xs, ys, indexing="ij")
    goal = scene.목표
    bowl = 0.5 * pot.당김 * ((gx - goal[0]) ** 2 + (gy - goal[1]) ** 2)  # first term of 퍼텐셜()
    wall = pot_u - bowl  # second term: 0 farther than 밂_범위 from every wall
    assert wall.min() > -1e-9
    clipped = wall > POTENTIAL_CLIP
    shown = bowl + np.minimum(wall, POTENTIAL_CLIP)
    d_clip = 1 / (1 / pot.밂_범위 + np.sqrt(2 * POTENTIAL_CLIP / pot.밂))  # wall distance where the term = clip
    inside = np.array([[scene.벽까지(np.array([x, y]))[0] == 0 for y in ys] for x in xs])
    top = float(shown.max())
    q = np.round(shown / top * 65535).astype(np.uint16)

    ball = np.asarray(g["퍼텐셜_길"])  # 6001 positions, 0.01 s apart (same loop as b08_potential.py)
    rule = np.asarray(g["규칙_길"])  # 601 positions, 0.1 s apart (1st-chapter rules, b01_trapped.py)
    keep = np.unique(np.r_[np.arange(0, len(ball), 10), len(ball) - 1])
    ball_pts = ball[keep]
    ball_u = [pot.퍼텐셜(p) for p in ball_pts]
    rule_u = [pot.퍼텐셜(p) for p in rule]
    stop = ball[-1]
    data = {
        "view": "potential", "session": 18, "deck": "path2", "deck_pages": [57, 58, 61, 62, 65],
        "class_files": ["potential_field.py", "u_wall_scene.py", "b08_potential.py", "b09_navfn.py"],
        "grid": {"nx": len(xs), "ny": len(ys), "x0": -0.5, "y0": -0.5, "dx": 0.025, "dy": 0.025,
                 "order": "x-major", "height_max": round(top, 6), "heights_u16": u16_b64(q),
                 "clipped_bits": bits_b64(clipped), "inside_wall_bits": bits_b64(inside)},
        "clip": {"wall_term_max": POTENTIAL_CLIP, "wall_distance_m": round(float(d_clip), 4),
                 "cells": int(clipped.sum())},
        "constants": {"k_attract": pot.당김, "eta_repel": pot.밂, "d0": pot.밂_범위},
        "walls": rounded(scene.벽들, 3), "start": rounded(scene.시작, 3), "goal": rounded(goal, 3),
        "stop": {"xy": rounded(stop, 4), "U": round(float(pot.퍼텐셜(stop)), 5),
                 "to_goal": round(float(np.linalg.norm(goal - stop)), 3),
                 "to_wall": round(float(scene.벽까지(stop)[0]), 3)},
        "start_U": round(float(pot.퍼텐셜(scene.시작)), 5),
        "ball_path": {"dt": 0.1, "xy": rounded(ball_pts, 4), "U": rounded(ball_u, 5)},
        "rule_path": {"dt": 0.1, "xy": rounded(rule, 4), "U": rounded(rule_u, 5)},
        "printed": {"b08_potential.py": printed_b08, "b09_navfn.py": printed_b09},
        "labels": {"start": "시작 (0, 1)", "goal": "목표 (3, 1)", "stop": "멈춘 곳 (국소 최소점)",
                   "ball": "퍼텐셜 내리막", "rule": "1장 규칙", "x": "x (m)", "y": "y (m)", "U": "높이 U"},
        "title": "퍼텐셜 U(x, y)를 높이로",
        "caption": ("퍼텐셜 U(x, y)를 높이로 세운 그림입니다. 목표 (3, 1)이 가장 낮고(높이 0), ㄷ자 벽 둘레는 "
                    "언덕입니다. 빨간 선은 공이 시작 (0, 1)에서 내리막만 따라 60초 동안 굴러간 길입니다. "
                    "공은 안쪽 벽 앞 (1.702, 1.0)의 우묵한 곳(국소 최소점, 높이 0.907)에서 멈춥니다. 주황 선은 "
                    "1장 규칙 로봇의 길이고, 같은 곳 근처에서 멈춥니다. 벽 언덕 항은 벽에 붙을수록 끝없이 "
                    "커지므로 3에서 잘랐습니다. 벽에서 약 5cm 안쪽이 잘린 곳입니다(옅은 색). 벽 안은 회색입니다."),
        "alt": "ㄷ자 벽 장면의 퍼텐셜을 높이 면으로 나타내고 공이 멈춘 곳을 표시한 3차원 그림",
    }

    fig, ax = plt.subplots(figsize=(5.6, 4.3))
    height = g["높이"]  # the class figure's own heights on its 5 cm grid
    ax.contour(g["X"], g["Y"], np.minimum(height, 4), levels=25, cmap="viridis", linewidths=0.7)
    ax.plot(*rule.T, color="tab:orange", label="1장 규칙")
    ax.plot(*ball.T, "--", color="tab:red", label="퍼텐셜 내리막")
    draw_walls(ax, scene.벽들)
    ax.plot(*scene.시작, "ko")
    ax.plot(*goal, "*", color="gold", markeredgecolor="k", markersize=14)
    ax.plot(*stop, "o", color="tab:red", markersize=6)
    ax.annotate(f"멈춘 곳 ({stop[0]:.3f}, {stop[1]:.1f})\n국소 최소점", stop, textcoords="offset points",
                xytext=(-78, -62), fontsize=8, color="tab:red",
                bbox={"boxstyle": "round,pad=0.25", "fc": "white", "ec": "none", "alpha": 0.9},
                arrowprops={"arrowstyle": "->", "color": "tab:red", "linewidth": 0.8})
    ax.set(xlim=(-0.5, 3.5), ylim=(-0.5, 2.5), aspect="equal", title="퍼텐셜 필드: 우묵한 곳에 갇힌다",
           xlabel="x (m)", ylabel="y (m)")
    ax.legend(fontsize=8, loc="lower left")
    style_axes(ax)
    save(fig, out / "img" / "potential.png")
    data["explore"] = explore_refs(ctx)
    summary = (f"potential: grid {len(xs)}x{len(ys)}, stop {np.round(stop, 3).tolist()} U {data['stop']['U']}, "
               f"clipped {int(clipped.sum())} cells (wall term > {POTENTIAL_CLIP}, d < {d_clip:.4f} m), "
               f"top {top:.3f}")
    return data, summary


def scaled_u16(values, top: float) -> str:
    """uint16 over [0, top]: code = round(min(max(v, 0), top) / top * 65535); 65535 means top or higher."""
    v = np.clip(np.asarray(values, dtype=float), 0.0, top)
    return u16_b64(np.round(v / top * 65535))


def runs_of(flags) -> list[tuple[int, int]]:
    """(first, last) index of every run of True."""
    out, k, n = [], 0, len(flags)
    while k < n:
        if flags[k]:
            s = k
            while k + 1 < n and flags[k + 1]:
                k += 1
            out.append((s, k))
        k += 1
    return out


def make_potcut(ctx: Context, out: Path) -> tuple[dict, str]:
    """Deck page 57: the height U along the straight line y = 1 from the start (0, 1) to the goal (3, 1),
    drawn again from 퍼텐셜(), and the data of its 3D view: the same cut standing on the surface U(x, y)."""
    pot, scene, robot = ctx.mod("퍼텐셜"), ctx.mod("디귿장면"), ctx.mod("점로봇")
    g8, printed_b08 = ctx.run("b08_potential.py")
    g9, printed_b09 = ctx.run("b09_navfn.py")
    height = pot.퍼텐셜
    start, goal = np.asarray(scene.시작), np.asarray(scene.목표)
    assert start[1] == goal[1], "the cut line of page 57 joins the start and the goal"
    y_line = float(start[1])
    walls = np.asarray(scene.벽들)
    wall_names = ["안쪽 벽", "위 팔", "아래 팔"]  # the comments of 디귿장면.벽들, in its order
    assert len(walls) == len(wall_names)

    def at(x, y) -> float:
        return float(height(np.array([x, y])))

    def in_wall(x, y) -> bool:
        return scene.벽까지(np.array([x, y]))[0] == 0

    def bands(coords, inside, fixed: float, along_x: bool) -> list:
        """Intervals of the line inside a wall, each named by the wall rectangle that covers it."""
        found = []
        for s, e in runs_of(inside):
            a, b = float(coords[s]), float(coords[e])
            name = "벽"
            for (x0, x1, y0, y1), wall_name in zip(walls, wall_names, strict=True):
                cover = (x0 <= a and b <= x1 and y0 <= fixed <= y1) if along_x else (y0 <= a and b <= y1 and x0 <= fixed <= x1)
                if cover:
                    name = wall_name
                    break
            found.append([round(a, 4), round(b, 4), name])
        return found

    # the line of page 57 on a 1 mm grid (the curve of the plane picture)
    xs = np.round(-0.5 + 0.001 * np.arange(4001), 6)
    prof = np.array([at(x, y_line) for x in xs])
    inside = np.array([in_wall(x, y_line) for x in xs])
    line_bands = bands(xs, inside, y_line, True)
    k_min = int(np.argmin(np.where(xs < line_bands[0][0], prof, np.inf)))  # the lowest point before the wall
    crossings = [[float(xs[k]), float(xs[k + 1])] for k in np.flatnonzero(np.diff((prof > POTCUT_TOP).astype(int)))]

    # b08's run: its final position and its eight points 1 cm around it; the positions of the same loop, which
    # b09_navfn.py records (6000 steps of 0.01 s, 속도_제한(내리막(위치)) * 0.01, as in b08_potential.py)
    stop = np.asarray(g8["위치"], dtype=float)
    path = np.asarray(g9["퍼텐셜_길"], dtype=float)
    assert len(path) == 6001 and np.array_equal(path[-1], stop), "b09 records the loop of b08"
    y_off = float(np.abs(path[:, 1] - y_line).max())
    x_end = float(path[-1, 0])
    moving = np.flatnonzero(np.abs(path[:, 0] - x_end) >= 1e-5)
    still_from = (int(moving[-1]) + 1) * 0.01 if len(moving) else 0.0
    roll_n = 601  # 0 to 6 s: the ball has stopped (within 0.01 mm) long before
    after = float(np.abs(path[roll_n - 1:, 0] - x_end).max())
    roll_u = [at(*p) for p in path[:roll_n]]
    ring = np.asarray(g8["둘레"], dtype=float)
    ring_u = [at(*p) for p in ring]
    stop_u = at(*stop)
    assert min(ring_u) > stop_u

    # the cross cut through the stop, across the line (x fixed at b08's final x), on a 1 mm grid
    x_cross = float(stop[0])
    ys = np.round(-0.5 + 0.001 * np.arange(3001), 6)
    cprof = np.array([at(x_cross, y) for y in ys])
    cinside = np.array([in_wall(x_cross, y) for y in ys])
    cross_bands = bands(ys, cinside, x_cross, False)
    corridor = (ys > cross_bands[0][1]) & (ys < cross_bands[-1][0])
    k_cmin = int(np.argmin(np.where(corridor, cprof, np.inf)))

    # cut lines y = c for the slider: stored on a 12.5 mm grid; bands and dips found on a 1 mm grid
    cs = np.round(-0.5 + 0.05 * np.arange(61), 6)
    xl = np.round(-0.5 + 0.0125 * np.arange(321), 6)
    stack, info = [], []
    for c in cs:
        stack.append([at(x, c) for x in xl])
        p = np.array([at(x, c) for x in xs])
        ins = np.array([in_wall(x, c) for x in xs])
        dips = []
        for k in range(1, len(xs) - 1):
            if not ins[k] and xs[k] < 2.5 and p[k] < p[k - 1] and p[k] <= p[k + 1]:
                x = float(xs[k])
                dips.append([x, round(float(p[k]), 6), round(at(x, c + 0.01) - p[k], 6), round(at(x, c - 0.01) - p[k], 6)])
        lo = int(np.argmin(p))
        info.append({"c": float(c), "bands": bands(xs, ins, float(c), True), "dips": dips,
                     "lowest": [float(xs[lo]), round(float(p[lo]), 6)]})
    k_line = int(np.flatnonzero(cs == y_line)[0])
    assert np.allclose(stack[k_line], [at(x, y_line) for x in xl])

    # the surface over the room (the grid of the potential view), cut flat at the window top
    xg = np.round(np.linspace(-0.5, 3.5, 161), 6)
    yg = np.round(np.linspace(-0.5, 2.5, 121), 6)
    surf = np.array([[at(x, y) for y in yg] for x in xg])  # [ix, iy]
    surf_inside = np.array([[in_wall(x, y) for y in yg] for x in xg])
    cut = surf > POTCUT_TOP

    def fx(v) -> float:
        return round(float(v), 6)

    data = {
        "view": "potcut", "session": 18, "deck": "path2", "deck_pages": [57, 61, 62],
        "class_files": ["potential_field.py", "u_wall_scene.py", "pointbot.py", "b08_potential.py", "b09_navfn.py"],
        "sources": {
            "line": "potential_field.potential((x, 1.0)) for x = -0.5 + 0.001 k, k = 0..4000 (class function, committed code)",
            "bands": "points where u_wall_scene.distance_to_wall(p)[0] == 0, named by the rectangle of u_wall_scene.WALLS that "
                     "covers them",
            "stop": "b08_potential.py: position after its 6000 steps; ring: its ring (eight points 1 cm around), heights by "
                    "potential()",
            "roll": "b09_navfn.py: potential_path, the same loop as b08_potential.py, positions 0.01 s apart (first 6 s kept)",
            "cross": "potential_field.potential((x_stop, y)) for y = -0.5 + 0.001 k, k = 0..3000",
            "lines": "potential_field.potential((x, c)) for c = -0.5 + 0.05 j and x = -0.5 + 0.0125 k; bands and dips from a 1 mm "
                     "scan",
            "surface": "potential_field.potential((x, y)) on the 0.025 m grid of the potential view, shown as min(U, 4)",
            "slide": "deck path2 page 57: title, axis labels and marks quoted; axes measured on a 150 dpi render",
        },
        "constants": {"k_attract": pot.당김, "eta_repel": pot.밂, "d0": pot.밂_범위},
        "walls": rounded(walls, 3), "wall_names": wall_names,
        "start": rounded(start, 3), "goal": rounded(goal, 3), "start_U": round(at(*start), 6), "goal_U": round(at(*goal), 6),
        "window": {"x": [float(xs[0]), float(xs[-1])], "U": [0.0, POTCUT_TOP], "slide_axes": POTCUT_AXES},
        "line": {"y": y_line, "x0": float(xs[0]), "dx": 0.001, "n": len(xs), "cap": POTCUT_CAP,
                 "u16": scaled_u16(prof, POTCUT_CAP), "bands": line_bands, "crossings": crossings,
                 "grid_min": {"x": float(xs[k_min]), "U": fx(prof[k_min])}, "ends": [fx(prof[0]), fx(prof[-1])]},
        "stop": {"xy": [fx(stop[0]), fx(stop[1])], "U": fx(stop_u), "ring_U": [fx(u) for u in ring_u],
                 "ring_rise_min": fx(min(ring_u) - stop_u), "to_goal": round(float(np.linalg.norm(goal - stop)), 3),
                 "to_wall": round(float(scene.벽까지(stop)[0]), 3)},
        "roll": {"dt": 0.01, "steps": len(path) - 1, "n": roll_n, "x": [fx(v) for v in path[:roll_n, 0]],
                 "U": [fx(u) for u in roll_u], "y_max_offset": y_off, "final_x": fx(x_end),
                 "still_from_s": round(still_from, 2), "after_6s_max_dx": after, "max_speed": float(robot.최대_속도)},
        "cross": {"x": fx(x_cross), "y0": float(ys[0]), "dy": 0.001, "n": len(ys), "cap": POTCUT_CAP,
                  "u16": scaled_u16(cprof, POTCUT_CAP), "bands": cross_bands,
                  "grid_min": {"y": float(ys[k_cmin]), "U": fx(cprof[k_cmin])},
                  "samples": {f"{y:.1f}": fx(at(x_cross, y)) for y in (0.6, 1.4)},
                  "at_lines": [fx(at(x_cross, c)) for c in cs]},  # where each slider line crosses this cut
        "lines": {"c0": float(cs[0]), "dc": 0.05, "nc": len(cs), "x0": float(xl[0]), "dx": 0.0125, "nx": len(xl),
                  "cap": POTCUT_CAP, "u16": scaled_u16(np.array(stack), POTCUT_CAP), "line_index": k_line, "info": info},
        "surface": {"nx": len(xg), "ny": len(yg), "x0": -0.5, "y0": -0.5, "dx": 0.025, "dy": 0.025, "order": "x-major",
                    "top": POTCUT_TOP, "heights_u16": scaled_u16(surf, POTCUT_TOP), "cut_bits": bits_b64(cut),
                    "inside_wall_bits": bits_b64(surf_inside), "cut_cells": int(cut.sum())},
        "printed": {"b08_potential.py": printed_b08, "b09_navfn.py": printed_b09},
        "slide": {"page": 57, "title": "시작에서 목표까지 곧은 줄 위의 높이: 벽 앞에 웅덩이",
                  "xlabel": "x (m), y = 1m 줄을 따라", "ylabel": "높이 U"},
        "labels": {"x": "x (m)", "y": "y (m)", "U": "높이 U", "start": f"시작 ({start[0]:g}, {start[1]:g})",
                   "goal": f"목표 ({goal[0]:g}, {goal[1]:g})", "min": "국소 최소점", "cut": f"{POTCUT_TOP:g}보다 높은 곳은 {POTCUT_TOP:g}에서 자름"},
        "title": "곧은 줄 y = 1을 따라 자른 퍼텐셜 면",
        "caption": "",
        "alt": "ㄷ자 벽 장면의 퍼텐셜 면을 시작과 목표를 잇는 곧은 줄 y = 1을 따라 세운 커튼으로 자르고, 커튼에 그 줄 위의 높이 곡선을 그린 3차원 그림",
    }
    s = data["stop"]
    data["caption"] = (
        f"퍼텐셜 면 U(x, y)를 높이로 세우고, 시작 ({start[0]:g}, {start[1]:g})과 목표 ({goal[0]:g}, {goal[1]:g})을 잇는 곧은 줄 "
        f"y = {y_line:g}에 세로 커튼을 세웠습니다. 커튼 앞쪽의 면은 잘라 냈으므로 커튼과 면이 만나는 선, 곧 잘린 면의 가장자리가 "
        f"평면 그림의 곡선입니다. \"평면 그림처럼 보기\"를 누르면 카메라가 커튼 정면으로 돌아 평면 그림과 같은 모습이 됩니다. "
        f"\"가로 단면 보기\"는 멈춘 곳 x = {x_cross:.3f}를 지나며 줄을 가로지르는 커튼을 세웁니다. 가로질러 보아도 "
        f"y = {ys[k_cmin]:g}이 가장 낮습니다. 막대로 줄 y = c를 옮기면 커튼과 곡선이 함께 바뀌고, 우묵한 곳에서 줄을 가로질러 "
        f"1cm 옮기면 높이가 어떻게 되는지 그림 아래에 나옵니다. \"공 굴리기\"는 b08_potential.py의 공을 0.01초 걸음 그대로 "
        f"움직입니다. "
        f"공은 {still_from:.2f}초쯤 ({s['xy'][0]:.3f}, {s['xy'][1]:g})에서 멈추고, y = {y_line:g} 줄을 한 번도 벗어나지 않습니다. "
        f"평면 그림과 같은 창을 보여 주므로 높이 {POTCUT_TOP:g}보다 높은 곳(왼쪽 끝과 벽 둘레)은 {POTCUT_TOP:g}에서 평평하게 잘라 "
        f"옅게 칠했고, 벽 안은 회색입니다.")

    # the plane picture: page 57's figure drawn again from the class function (no part of the slide is used)
    col = POTCUT_COLORS
    fig, ax = plt.subplots(figsize=(5.6, 3.4))  # axes about 2:1 like the slide's window and the 3D curtain
    ax.grid(True, color=col["grid"], linewidth=0.8)
    ax.set_axisbelow(True)
    for a, b, _ in line_bands:
        ax.axvspan(a, b, color=col["wall"], zorder=1, linewidth=0)
    ax.plot(xs, prof, color=col["curve"], linewidth=2.2, zorder=2)
    ax.plot(s["xy"][0], s["U"], "o", color=col["min"], markersize=8, zorder=4)
    ax.annotate(f"{data['labels']['min']} ({s['xy'][0]:.3f}, {s['xy'][1]:.1f})\n높이 {s['U']:.3f}", (s["xy"][0], s["U"]),
                xytext=(0.0, 0.3), textcoords="data", color=col["min"], fontsize=8.5, ha="left", va="center",
                arrowprops={"arrowstyle": "->", "color": col["min"], "linewidth": 1.0, "shrinkB": 5})
    ax.plot(goal[0], data["goal_U"], "*", color="gold", markeredgecolor="k", markersize=15, zorder=4)
    ax.annotate(f"목표: 높이 {data['goal_U']:g}", (goal[0], data["goal_U"]), xytext=(2.55, 1.25), textcoords="data",
                fontsize=8.5, ha="left", va="center",
                arrowprops={"arrowstyle": "->", "color": "k", "linewidth": 0.9, "shrinkB": 6})
    wall_band = line_bands[0]
    ax.text(wall_band[1] + 0.05, 3.72, f"← {wall_band[2]}", fontsize=8.5, va="center")
    ax.plot(start[0], POTCUT_AXES["U"][1], "^", color="k", markersize=6, clip_on=False, zorder=5)
    ax.text(-0.55, 3.62, f"{data['labels']['start']}\n높이 {data['start_U']:g} ↑", fontsize=8, va="center")
    ax.set(xlim=POTCUT_AXES["x"], ylim=POTCUT_AXES["U"], xticks=np.arange(-0.5, 3.51, 0.5), yticks=range(5),
           title=data["slide"]["title"], xlabel=data["slide"]["xlabel"], ylabel=data["slide"]["ylabel"])
    style_axes(ax)
    save(fig, out / "img" / "potcut.png")
    summary = (f"potcut: line min {xs[k_min]:.3f} U {prof[k_min]:.5f} (b08 {np.round(stop, 3).tolist()} U {stop_u:.5f}), "
               f"bands {line_bands}, crossings {crossings}, roll |y-1| max {y_off}, still from {still_from:.2f} s, "
               f"cross min y {ys[k_cmin]:.3f} U {cprof[k_cmin]:.5f}, surface cut {int(cut.sum())} cells")
    return data, summary


NAVFN_STARTS = [(0.0, 1.0), (0.0, 2.3), (1.5, 2.2), (2.5, 0.0), (1.5, 1.0), (3.3, 2.3), (0.5, -0.3), (2.2, 1.0)]


def make_navfn(ctx: Context, out: Path) -> tuple[dict, str]:
    scene = ctx.mod("디귿장면")
    g, printed = ctx.run("b09_navfn.py")
    res, origin = g["해상도"], np.asarray(g["원점"])
    remaining, passable = np.asarray(g["남은"]), np.asarray(g["통과"])
    valid = passable & np.isfinite(remaining)
    meters = np.where(valid, remaining * res, 0.0)
    mm = np.where(valid, np.round(meters * 1000), 65535).astype(np.uint16)
    path_cells = np.asarray(g["길"])
    path_xy = np.asarray(g["길_점"])
    path_h = [float(remaining[tuple(c)] * res) for c in path_cells]
    start_cell = g["칸"](scene.시작)
    data = {
        "view": "navfn", "session": 18, "deck": "path2", "deck_pages": [63, 64, 65],
        "class_files": ["b09_navfn.py", "grid_search.py", "u_wall_scene.py"],
        "grid": {"nx": remaining.shape[0], "ny": remaining.shape[1], "x0": float(origin[0]), "y0": float(origin[1]),
                 "cell": res, "order": "x-major", "centers": True, "mm_u16": u16_b64(mm), "blocked": 65535},
        "walls": rounded(scene.벽들, 3), "margin_m": 0.15, "start": rounded(scene.시작, 3),
        "goal": rounded(scene.목표, 3),
        "path": {"cells": path_cells.tolist(), "xy": rounded(path_xy, 4), "h": rounded(path_h, 4),
                 "steps": len(path_cells) - 1,
                 "length_m": round(float(np.linalg.norm(np.diff(path_xy, axis=0), axis=1).sum()), 3)},
        "start_remaining_m": round(float(remaining[start_cell] * res), 3),
        "max_m": round(float(meters[valid].max()), 3),
        "printed": {"b09_navfn.py": printed},
        "labels": {"start": "시작 (0, 1)", "goal": "목표 (3, 1)", "path": "거리장 내리막", "x": "x (m)",
                   "y": "y (m)", "h": "남은 거리 (m)"},
        "title": "거리장을 높이로",
        "caption": ("목표에서 물결을 퍼뜨려 잰 남은 거리(거리장)를 높이로 세운 그림입니다. 목표가 가장 낮고, "
                    "목표가 아닌 칸에는 늘 더 낮은 이웃이 있어 우묵한 곳이 없습니다. 흰 선은 시작 (0, 1)에서 "
                    "이웃 중 가장 낮은 칸으로 한 칸씩 내려간 길로, 60걸음 3.704m입니다. 길은 처음부터 ㄷ자를 "
                    "비켜 돌아갑니다. ㄷ자 안쪽에서 출발하면 목표에서 잠시 멀어지는 쪽으로 나왔다가 돌아갑니다. "
                    "벽에서 0.15m 안쪽 칸은 막은 칸이라 비워 두었습니다."),
        "alt": "ㄷ자 벽 장면의 거리장을 높이 면으로 나타내고 내리막 길을 그린 3차원 그림",
    }
    gs = class_module(ctx, "grid_search")
    data["grid"]["rem_f64"] = b64(np.where(valid, remaining, np.inf).astype("<f8").tobytes())
    data["grid"]["passable_bits"] = bits_b64(passable)
    data["descents"] = []
    for st in NAVFN_STARTS:
        cell = g["칸"](st)
        if not (valid[cell]):
            continue
        cur, cells = cell, [cell]
        while remaining[cur] > 0:  # the loop of b09_navfn.py
            cur = min((nxt for nxt, _ in gs.passable_neighbors(passable, cur)), key=lambda c: remaining[c])
            cells.append(cur)
        pts = origin + (np.array(cells) + 0.5) * res
        data["descents"].append({"start": list(st), "cells": [list(c) for c in cells], "steps": len(cells) - 1,
                                 "length_m": round(float(np.linalg.norm(np.diff(pts, axis=0), axis=1).sum()), 6),
                                 "remaining_m": round(float(remaining[cell] * res), 6)})
    pot = class_module(ctx, "potential_field")
    data["potential"] = {"k": pot.ATTRACTIVE_GAIN, "eta": pot.REPULSIVE_GAIN, "d0": pot.REPULSIVE_RANGE,
                         "max_speed": class_module(ctx, "pointbot").MAX_SPEED, "period": 0.01, "steps": 6000}
    fig, ax = plt.subplots(figsize=(5.6, 4.3))
    ax.imshow(np.where(passable, remaining * res, np.nan).T, origin="lower", extent=[-0.5, 3.5, -0.5, 2.5])
    ax.plot(*path_xy.T, color="white", linewidth=2, label="거리장 내리막")
    draw_walls(ax, scene.벽들)
    ax.plot(*scene.시작, "ko")
    ax.plot(*scene.목표, "*", color="gold", markeredgecolor="k", markersize=14)
    ax.set(xlim=(-0.5, 3.5), ylim=(-0.5, 2.5), aspect="equal", title="목표에서 잰 거리장: 어디서든 목표로 내려간다",
           xlabel="x (m)", ylabel="y (m)")
    ax.legend(fontsize=8, loc="lower left")
    style_axes(ax)
    save(fig, out / "img" / "navfn.png")
    summary = (f"navfn: grid {remaining.shape}, path {data['path']['steps']} steps {data['path']['length_m']} m, "
               f"start remaining {data['start_remaining_m']} m, max {data['max_m']} m")
    return data, summary


# ---------------------------------------------------------------- 16th session: inflation distance d(p) (MuJoCo)

def make_inflate(ctx: Context, out: Path) -> tuple[dict, str]:
    from scipy import ndimage

    grid, prep = ctx.mod("격자도구"), ctx.mod("지도준비")
    _, printed = ctx.run("b02_inflate.py")
    blocked = prep.막힌_칸()
    dist = ndimage.distance_transform_edt(~blocked) * grid.해상도  # the first line of 부풀리기()
    passable = prep.부풀리기(blocked, prep.로봇_반지름)
    assert ((dist > prep.로봇_반지름) == passable).all()
    cells2 = np.round((dist / grid.해상도) ** 2)  # squared distance in cells: an integer, so d is kept exactly
    assert np.allclose(np.sqrt(cells2) * grid.해상도, dist, rtol=0, atol=1e-9) and cells2.max() < 65535
    points = []
    for name, xy in [("gap", (5.0, 0.2)), ("corridor", (5.0, 2.0))]:
        i, j = prep.칸(xy)
        points.append({"name": name, "xy": list(xy), "cell": [i, j], "d": round(float(dist[i, j]), 4),
                       "free": bool(not blocked[i, j]), "pass": bool(passable[i, j])})
    data = {
        "view": "inflate", "session": 16, "deck": "path2", "deck_pages": [16, 17, 18],
        "class_files": ["map_prep.py", "grid_tools.py", "drive_data.py", "room_scene.py", "b02_inflate.py"],
        "grid": {"nx": blocked.shape[0], "ny": blocked.shape[1], "x0": grid.지도_원점[0], "y0": grid.지도_원점[1],
                 "cell": grid.해상도, "order": "x-major", "centers": True,
                 "d2_cells_u16": u16_b64(cells2), "blocked_bits": bits_b64(blocked)},
        "robot_radius": prep.로봇_반지름,
        "counts": {"cells": int(blocked.size), "free": int((~blocked).sum()), "pass": int(passable.sum())},
        "points": points,
        "printed": {"b02_inflate.py": printed},
        "labels": {"plane": "r = 0.2m", "gap": "틈 (5.0, 0.2)", "corridor": "통로 (5.0, 2.0)", "x": "x (m)",
                   "y": "y (m)", "d": "d(p) (m)"},
        "title": "벽까지 거리 d(p)를 높이로",
        "caption": ("3일차 지도의 칸마다 가장 가까운 막힌 칸까지 거리 d(p)를 높이로 세운 그림입니다. 막힌 칸은 "
                    "높이 0입니다. 반투명 판은 로봇 반지름 r = 0.2m 높이이고, 판보다 높이 솟은 칸만 로봇 중심을 "
                    "둘 수 있는 통과 칸입니다. 빨강 (5.0, 0.2)는 기둥과 아래 벽 사이 틈으로 판보다 낮아 막히고, "
                    "파랑 (5.0, 2.0)은 섬 아래 통로로 판 위에 있어 통과입니다. 아래 막대로 r을 바꾸면 판 높이와 "
                    "통과 칸 수가 함께 바뀝니다. 수업 코드는 r = 0.2m만 씁니다."),
        "alt": "방 지도의 벽까지 거리를 높이 면으로 나타내고 로봇 반지름 높이의 판을 겹친 3차원 그림",
    }
    fig, ax = plt.subplots(figsize=(5.6, 4.6))
    extent = [-0.5, 10.5, -0.5, 8.5]
    ax.imshow(dist.T, origin="lower", extent=extent, cmap="viridis")
    ax.contour(dist.T, levels=[prep.로봇_반지름], origin="lower", extent=extent, colors="white", linewidths=0.8)
    for p, color in zip(points, ["tab:red", "tab:blue"], strict=True):
        ax.plot(*p["xy"], "o", color=color, markersize=5, markeredgecolor="white")
    ax.set(title="벽까지 거리 d(p): 흰 선 = r 0.2m", xlabel="x (m)", ylabel="y (m)")
    style_axes(ax)
    save(fig, out / "img" / "inflate.png")
    summary = (f"inflate: grid {blocked.shape}, free {data['counts']['free']}, pass {data['counts']['pass']}, "
               f"max d {dist.max():.3f} m, points " + ", ".join(f"{p['name']} d={p['d']} pass={p['pass']}"
                                                              for p in points))
    return data, summary


# ---------------------------------------------------------------- 20th session: three-joint arm replay (MuJoCo)

def pick_frames(record: dict, every: int) -> np.ndarray:
    """Every n-th step, plus every step with contact or negative distance, the closest step and the last."""
    n = len(record["시각"])
    extra = np.flatnonzero((record["접촉"] > 0) | (record["거리"] < 0))
    return np.unique(np.r_[np.arange(0, n, every), extra, int(np.argmin(record["거리"])), n - 1])


def tip_trail(tips: np.ndarray, step: float = 0.003) -> list:
    """The tip path of every simulation step, keeping a point each time the tip has moved `step` metres."""
    keep, last = [0], tips[0]
    for i in range(1, len(tips)):
        if np.linalg.norm(tips[i] - last) >= step:
            keep.append(i)
            last = tips[i]
    if keep[-1] != len(tips) - 1:
        keep.append(len(tips) - 1)
    return rounded(tips[keep], 4)


def run_frames(record: dict, every: int) -> dict:
    k = pick_frames(record, every)
    return {"t": rounded(record["시각"][k], 4), "q": rounded(record["관절"][k], 5), "trail": tip_trail(record["손끝"]),
            "ctrl": rounded(record["목표"][k], 5), "tip": rounded(record["손끝"][k], 5),
            "contact": record["접촉"][k].astype(int).tolist(), "dist_mm": rounded(record["거리"][k] * 1000, 2),
            "min_dist_mm": round(float(record["거리"].min() * 1000), 1),
            "min_dist_t": round(float(record["시각"][int(np.argmin(record["거리"]))]), 3),
            "contact_s": round(float((record["접촉"] > 0).sum() * 0.002), 3),
            "max_joint_speed": round(float(np.abs(np.diff(record["관절"], axis=0)).max() / 0.002), 2),
            "end_q_deg": rounded(np.rad2deg(record["관절"][-1]), 1), "steps": len(record["시각"])}


ARM3_STEP = 0.002  # the time step of the lab scene (s)
ARM3_MARGINS = ((0.0, 8000), (0.03, 8000), (0.06, 8000))  # lab20a_margin.py: (margin in m, at most so many iterations)
ARM3_KPS = (50, 200)  # lab20b_kp.py
ARM3_LINE_POINTS = 201  # path2 page 128: the straight line from start to goal, measured at 201 poses
ARM3_DECK_LAG = {"lag_deg": 1.85, "qd": 0.946, "kv": 1.732, "kp": 50, "estimate_deg": 1.9}  # deck path page 81


def joint_speeds(log: dict, start) -> np.ndarray:
    """The joint speeds of every step (rad/s). implicitfast moves qpos by dt times the new qvel, so the backward
    difference of the logged joints is the joint velocity of that step."""
    q = np.vstack([np.asarray(start, dtype=float), log["q"]])
    return np.diff(q, axis=0) / ARM3_STEP


def english_log(record: dict) -> dict:
    return {key: record[korean] for key, korean in LOG_KEYS.items()}


def lab_frames(record: dict, start, every: int = 10) -> dict:
    """run_frames plus the joint speed of every frame and the largest lag |target - joint| of the run."""
    out = run_frames(record, every)
    log = english_log(record)
    k = pick_frames(record, every)
    out["qd"] = rounded(joint_speeds(log, start)[k], 4)
    out["lag_max_deg"] = rounded(np.rad2deg(np.abs(log["target"] - log["q"]).max(axis=0)), 2)
    return out


def lag_example(log: dict, start, kv: list, kp: float) -> dict:
    """The moment of the largest shoulder lag of a run, with the estimate kv * qd / kp of deck path page 81."""
    lag = log["target"] - log["q"]
    i = int(np.argmax(np.abs(lag[:, 0])))
    qd = joint_speeds(log, start)[i]
    return {"t": round(float(log["time"][i]), 3), "lag_deg": rounded(np.rad2deg(lag[i]), 3), "qd": rounded(qd, 4),
            "estimate_deg": rounded(np.rad2deg(np.asarray(kv) * qd / kp), 3)}


def arm3_labs(ctx: Context, g: dict) -> tuple[dict, dict]:
    """The runs of the two lab answers of session 20 (lab20a_margin.py, lab20b_kp.py) and the straight line of
    path2 page 128, from the class functions in this process. The class scripts run too, in their own process,
    and their printed lines must equal the ones rebuilt here."""
    import mujoco

    lab = class_module(ctx, "lab_scene")
    sp = class_module(ctx, "sampling_planners")
    tp = class_module(ctx, "time_parameterization")
    planner = class_module(ctx, "lab_planner")
    tools = class_module(ctx, "execution_tools")
    lo, hi = lab.JOINT_LIMITS[:, 0], lab.JOINT_LIMITS[:, 1]
    start, goal = lab.START_POSE, lab.GOAL_POSE
    runs, lines = {}, {"lab20a_margin.py": [], "lab20b_kp.py": []}

    for margin, max_iter in ARM3_MARGINS:  # lab20a_margin.py: the three lines of plan() written out
        checker = ClassModule(lab.CollisionChecker(margin), LAB_CHECKER)
        rng = np.random.default_rng(0)
        raw, tree, parents, iterations = sp.RRT(start, goal, checker.segment_in_collision, lo, hi, rng, step=0.3,
                                                max_iter=max_iter)
        head = f"여유 {margin * 1000:2.0f}mm, 최대 {max_iter}번"
        key = f"margin{round(margin * 1000)}"
        if raw is None:
            lines["lab20a_margin.py"].append(f"{head}: {max_iter}번 안에 길을 못 찾음 (나무 점 {len(tree)}개)")
            assert parents[0] in (None, -1) and all(0 <= p < i for i, p in enumerate(parents) if i), "tree parents"
            runs[key] = {"kind": "tree", "margin_mm": round(margin * 1000), "iterations": int(iterations),
                         "tree_n": len(tree), "tree_cdeg_i16": cdeg_i16(tree),
                         "parents_u16": u16_b64(np.array([0, *parents[1:]], dtype=np.uint16))}
            continue
        short = sp.shortcut(raw, checker.segment_in_collision, rng)
        total, pose = tp.stop_and_go_trajectory(short, planner.V_MAX, planner.A_MAX)
        record = tools.execute(pose, duration=total + 0.5)
        log = english_log(record)
        lines["lab20a_margin.py"].append(
            f"{head}: RRT 반복 {iterations}, 경로 {sp.path_length(short):.3f}rad, {total:.2f}초 / 실행 중 가장 좁은 거리 "
            f"{log['distance'].min() * 1000:.1f}mm, 기둥과 닿은 걸음 {int((log['contacts'] > 0).sum())}번")
        info = {"margin_mm": round(margin * 1000), "iterations": int(iterations), "tree_n": len(tree),
                "raw_n": len(raw), "short_n": len(short), "path_rad": round(sp.path_length(short), 3),
                "total_s": round(float(total), 3), "touch_steps": int((log["contacts"] > 0).sum())}
        if margin == 0.03:  # the plan of b20_execute.py: the same run as "planned"
            assert np.array_equal(record["관절"], g["계획대로"]["관절"]), "margin 30 mm = the planned run of b20"
            runs["planned_info"] = info
        else:
            runs[key] = lab_frames(record, start) | {"kind": "run", "plan": info}

    kvs = {}
    raw_tools = tools._module
    keep_xml = raw_tools.XML
    try:
        for kp in ARM3_KPS:  # lab20b_kp.py: execution_tools.XML swapped for one with this kp
            kvs[kp] = [round(-float(v), 4) for v in mujoco.MjModel.from_xml_string(lab.XML(kp)).actuator_biasprm[:, 2]]
            raw_tools.XML = lambda kp=kp: lab.XML(kp)
            record = tools.execute(g["자세"], duration=g["총시간"] + 0.5)
            log = english_log(record)
            lag = np.rad2deg(np.abs(log["q"] - log["target"]).max(axis=0))
            lines["lab20b_kp.py"].append(f"kp {kp:3d}: 목표와 실제 관절의 차이 가장 클 때 {lag.round(2)}도, "
                                         f"가장 좁은 거리 {log['distance'].min() * 1000:.1f}mm")
            if kp == 50:
                assert np.array_equal(record["관절"], g["계획대로"]["관절"]), "kp 50 = the planned run of b20"
                example = lag_example(log, start, kvs[kp], kp)
            else:
                runs[f"kp{kp}"] = lab_frames(record, start) | {"kind": "run", "kp": kp}
    finally:
        raw_tools.XML = keep_xml

    checker = ClassModule(lab.CollisionChecker(0.03), LAB_CHECKER)  # path2 page 128: CollisionChecker.distance
    progress = np.linspace(0, 1, ARM3_LINE_POINTS)
    poses = start + progress[:, None] * (goal - start)
    dist, tips = [], []
    for q in poses:
        dist.append(checker.distance(q))
        tips.append(checker.data.site("tip").xpos[:2].copy())
    dist, tips = np.array(dist), np.array(tips)
    deep = int(np.argmin(dist))
    runs["straight"] = {
        "kind": "line", "t": rounded(progress, 3), "q": rounded(poses, 5), "ctrl": rounded(poses, 5),
        "tip": rounded(tips, 5), "trail": rounded(tips, 4), "contact": (dist < 0).astype(int).tolist(),
        "dist_mm": rounded(dist * 1000, 2), "min_dist_mm": round(float(dist[deep] * 1000), 1),
        "min_dist_t": round(float(progress[deep]), 3), "steps": ARM3_LINE_POINTS,
        "below_margin": [[round(float(progress[a]), 3), round(float(progress[b]), 3)] for a, b in runs_of(dist < 0.03)],
        "below_zero": [[round(float(progress[a]), 3), round(float(progress[b]), 3)] for a, b in runs_of(dist < 0)],
        "collides": bool(checker.segment_in_collision(start, goal))}

    for script, rebuilt in lines.items():  # the class scripts themselves print the same lines
        res = run_script(ctx.code, script, ctx.font, patched=False)
        assert res["returncode"] == 0 and res["stdout"] == rebuilt, (script, res, rebuilt)
    return runs, {"kv": {str(k): v for k, v in kvs.items()}, "lag_example": example, "printed": lines}


def make_arm3(ctx: Context, out: Path) -> tuple[dict, str]:
    import mujoco

    scene = ctx.mod("실습장면")
    g, printed = ctx.run("b20_execute.py")
    shutil.copyfile(ctx.work / "arm_compare.png", out / "img" / "arm3.png")  # the class figure of this run
    model = mujoco.MjModel.from_xml_string(scene.XML())
    table = model.geom("table")
    radii = [float(model.geom(f"arm{i}").size[0]) for i in (1, 2, 3)]
    pillar = model.geom("pillar0")
    data = {
        "view": "arm3", "session": 20, "deck": "path2", "deck_pages": [121, 122, 127, 130, 133, 134],
        "class_files": ["lab_scene.py", "lab_planner.py", "execution_tools.py", "b20_execute.py"],
        "arm": {"lengths": list(scene.길이들), "radii": rounded(radii, 4), "base_z": scene.팔_높이,
                "limits_deg": rounded(np.rad2deg(scene.관절_한계), 1),
                "start_deg": rounded(np.rad2deg(scene.시작_자세), 1), "goal_deg": rounded(np.rad2deg(scene.목표_자세), 1)},
        "table": {"pos": rounded(table.pos, 4), "half": rounded(table.size, 4)},
        "pillars": [{"xy": [x, y], "r": r} for x, y, r in scene.기둥들],
        "pillar_z": [round(float(pillar.pos[2] - pillar.size[1]), 4), round(float(pillar.pos[2] + pillar.size[1]), 4)],
        "plan": {PLAN_KEYS[k]: v for k, v in g["정보"].items()} | {"total_s": round(float(g["총시간"]), 3)},
        "runs": {"planned": lab_frames(g["계획대로"], scene.시작_자세) | {"kind": "run", "kp": 50},
                 "direct": lab_frames(g["한번에"], scene.시작_자세) | {"kind": "run", "kp": 50}},
        "printed": {"b20_execute.py": printed},
        "labels": {"planned": "계획한 궤적", "direct": "한 번에 목표", "play": "재생", "pause": "멈춤",
                   "time": "시각", "dist": "팔과 기둥 사이", "start": "시작 자세", "goal": "목표 자세",
                   "contact": "기둥에 닿음", "straight": "곧게 잇기(운동학만)", "margin0": "여유 0mm",
                   "margin60": "여유 60mm", "kp200": "kp 200", "progress": "진행", "lag": "뒤처짐"},
        "title": "기둥 사이로 팔 뻗기: 실행 기록 다시 보기",
        "caption": ("20차시 실습 장면을 MuJoCo 실행 기록(b20_execute.py)으로 다시 움직인 그림입니다. 계획한 궤적은 "
                    "RRT → 지름길 → 사다리꼴 시간을 따라 9.127초 동안 기둥과 35.2mm 넘게 떨어져 지나갑니다. "
                    "한 번에 목표를 준 팔은 0.06초쯤 (0.40, 0.12)에 선 기둥을 51.8mm 파고들었다가 빠져나옵니다. "
                    "반투명 팔은 그 순간의 목표 자세(ctrl)입니다. 팔의 자세는 0.02초마다 하나씩 골랐고, 닿은 순간은 "
                    "모두 넣었습니다. 손끝 자취(파랑은 계획한 궤적, 빨강은 한 번에 목표)는 0.002초마다 남은 기록에서 "
                    "3mm마다 한 점씩 이었습니다."),
        "alt": "탁자 위 기둥 세 개 사이에서 3관절 팔이 계획한 궤적과 한 번에 보낸 궤적을 따라 움직이는 3차원 그림",
    }
    lab_runs, extra = arm3_labs(ctx, g)  # 2026-12-15, plan item arm3-labs: the lab runs beside the two of b20
    data["runs"]["planned"]["plan"] = lab_runs.pop("planned_info")
    data["runs"] |= lab_runs
    data["kv"], data["lag_example"], data["deck_lag"] = extra["kv"], extra["lag_example"], ARM3_DECK_LAG
    data["printed"] |= extra["printed"]
    data["lab_files"] = ["lab20a_margin.py", "lab20b_kp.py", "b18_scene.py"]
    data["lab_deck_pages"] = {"path": [77, 79, 80, 81, 83],
                              "path2": [127, 128, 133, 134, 135, 136, 137, 138, 139, 140, 143, 144, 145, 151, 152, 153]}
    planned, direct = data["runs"]["planned"], data["runs"]["direct"]
    m0, kp200, line = data["runs"]["margin0"], data["runs"]["kp200"], data["runs"]["straight"]
    summary = (f"arm3: planned {len(planned['t'])} frames min {planned['min_dist_mm']} mm, direct "
               f"{len(direct['t'])} frames min {direct['min_dist_mm']} mm at {direct['min_dist_t']} s, "
               f"plan {data['plan']}; margin 0 {m0['plan']} min {m0['min_dist_mm']} mm; margin 60 tree "
               f"{data['runs']['margin60']['tree_n']}; kp 200 lag {kp200['lag_max_deg']} min {kp200['min_dist_mm']} mm; "
               f"kv {data['kv']}; lag example {data['lag_example']}; line min {line['min_dist_mm']} mm at "
               f"{line['min_dist_t']}, below 30 mm {line['below_margin']}, below 0 {line['below_zero']}")
    return data, summary


# ---------------------------------------------------------------- English names for the class code (makers below)

# The class code names its modules, functions, constants and keyword arguments in Korean. The makers added on
# 2026-12-15 reach them through these tables so that this script stays English. The Korean strings are the class
# code's own names, quoted as data; the pairs are those of robotics/en/glossary.md (section 13장) and of the
# English rewrite robotics/en/13-path-planning. The makers above still use the class names directly.
CLASS_MODULES = {
    "arm_cspace": ("팔공간", {
        "LINK_RADIUS": "링크_반지름", "OBSTACLES": "장애물들", "Q_MIN": "하한", "Q_MAX": "상한",
        "joint_points": "관절_점들", "segment_distance": "선분_거리", "clearance": "여유", "in_collision": "충돌",
        "segment_in_collision": "선분_충돌", "joint_space_map": "관절공간_지도"}),
    "sampling_planners": ("표본계획", {
        "path_length": "경로_길이", "reconstruct_path": "거슬러_잇기", "subtree": "가지", "shortcut": "지름길"}),
    "time_parameterization": ("시간매기기", {
        "trapezoidal_profile": "사다리꼴", "spline": "스플라인", "safe_spline": "안전한_스플라인",
        "stop_and_go_trajectory": "멈추며_가는_궤적"}),
    "two_link": ("두링크", {"UPPER_ARM": "위팔", "FOREARM": "아래팔", "arm_points": "팔_점들", "jacobian2": "야코비안2"}),
    "potential_field": ("퍼텐셜", {
        "potential": "퍼텐셜", "negative_gradient": "내리막", "ATTRACTIVE_GAIN": "당김", "REPULSIVE_GAIN": "밂",
        "REPULSIVE_RANGE": "밂_범위"}),
    "u_wall_scene": ("디귿장면", {"START": "시작", "GOAL": "목표", "WALLS": "벽들", "distance_to_wall": "벽까지"}),
    "pointbot": ("점로봇", {"limit_speed": "속도_제한", "MAX_SPEED": "최대_속도"}),
    "grid_search": ("격자탐색", {"search": "탐색", "passable_neighbors": "갈_수_있는_이웃", "NEIGHBORS": "이웃들"}),
    "lab_scene": ("실습장면", {
        "LINK_LENGTHS": "길이들", "ARM_HEIGHT": "팔_높이", "PILLARS": "기둥들", "JOINT_LIMITS": "관절_한계",
        "START_POSE": "시작_자세", "GOAL_POSE": "목표_자세", "CollisionChecker": "충돌검사기"}),
    "lab_planner": ("실습계획", {"plan": "계획하기", "V_MAX": "v최대", "A_MAX": "a최대"}),
    "execution_tools": ("실행도구", {"execute": "실행"}),
}
CLASS_KEYWORDS = {"n_samples": "표본_수", "n_neighbors": "이웃_수", "step": "걸음", "goal_bias": "목표_쪽",
                  "max_iter": "최대_반복", "star": "별", "radius": "반경", "attempts": "시도", "count": "개수",
                  "max_rounds": "최대_횟수", "resolution": "간격", "step_deg": "간격_도", "seed": "씨앗",
                  "margin": "여유", "duration": "시간"}
# lab_scene.CollisionChecker: its attributes and methods (robotics/en/glossary.md, section 13장)
LAB_CHECKER = {"model": "모델", "data": "데이터", "pairs": "짝들", "margin": "여유", "n_checks": "검사_수",
               "distance": "거리", "in_collision": "충돌", "segment_in_collision": "선분_충돌"}
# lab_planner.plan: the keys of its info, as the English rewrite prints them
PLAN_KEYS = {"RRT 반복": "RRT iterations", "나무 점": "tree points", "RRT 꼭짓점": "RRT vertices",
             "지름길 꼭짓점": "shortcut vertices", "경로 길이(rad)": "path length (rad)", "충돌 검사": "collision checks"}
# execution_tools.execute: the keys of its log
LOG_KEYS = {"time": "시각", "q": "관절", "target": "목표", "tip": "손끝", "contacts": "접촉", "distance": "거리"}
# The one line that the "patched" runs change: the number of check points of arm_cspace.segment_in_collision. A full
# step of 0.2 rad over 0.02 rad comes out a little above 10 for about four steps in ten, on every machine, and then
# has 12 check points, not 11. With seed 0 one branch cuts 0.005 mm into an obstacle: 12 points see it and 11 miss
# it. The run of the deck and the patched copy keep that branch; the class code as it is refuses it here. The random
# draws are the same in both runs (robotics/ch13/STATE.md, section "검사 (ch13:check)").
PATCH_OLD = "개수 = int(np.ceil(np.linalg.norm(q2 - q1) / 간격)) + 1"
PATCH_NEW = "개수 = int(np.ceil(np.linalg.norm(q2 - q1) / 간격 - 1e-9)) + 1"


class ClassModule:
    """A class module read through its English names; keyword arguments are translated too."""

    def __init__(self, module, names: dict) -> None:
        self._module, self._names = module, names

    def __getattr__(self, name):
        value = getattr(self._module, self._names.get(name, name))
        if callable(value) and not isinstance(value, type):
            def call(*args, **kwargs):
                return value(*args, **{CLASS_KEYWORDS.get(k, k): v for k, v in kwargs.items()})
            return call
        return value


def set_constant(module: ClassModule, name: str, value) -> None:
    """Change a module constant of the class code (its functions read it when they run)."""
    setattr(module._module, module._names.get(name, name), value)


def exec_source(ctx: Context, src: str, path: Path) -> tuple[dict, list[str]]:
    """Execute class source text (a class script with one line changed) like Context.run, without the cache."""
    glb = {"__name__": "__main__", "__file__": str(path)}
    buf, old = io.StringIO(), os.getcwd()
    os.chdir(ctx.work)
    try:
        with contextlib.redirect_stdout(buf):
            exec(compile(src, str(path), "exec"), glb)  # noqa: S102
    finally:
        os.chdir(old)
        plt.close("all")
    return glb, buf.getvalue().splitlines()


def class_module(ctx: Context, english: str) -> ClassModule:
    korean, names = CLASS_MODULES[english]
    return ClassModule(ctx.mod(korean), names)


def patched_arm_cspace(ctx: Context) -> ClassModule:
    """arm_cspace with the count line of segment_in_collision patched, loaded as a separate module object."""
    korean, names = CLASS_MODULES["arm_cspace"]
    path = ctx.code / f"{korean}.py"
    src = path.read_text(encoding="utf-8")
    assert src.count(PATCH_OLD) == 1, "the count line of segment_in_collision"
    module = types.ModuleType("arm_cspace_patched")
    module.__file__ = str(path)
    exec(compile(src.replace(PATCH_OLD, PATCH_NEW), str(path), "exec"), module.__dict__)  # noqa: S102
    return ClassModule(module, names)


def run_script(code: Path, script: str, font: str | None, patched: bool) -> dict:
    """Run a class script in a fresh scratch copy of the class folder (patched or not) in its own process."""
    with tempfile.TemporaryDirectory(prefix="fig13run-") as tmp:
        folder = Path(tmp)
        for f in code.glob("*.py"):
            text = f.read_text(encoding="utf-8")
            if font:
                text = text.replace('"AppleGothic"', json.dumps(font))
            if patched and f.name == f"{CLASS_MODULES['arm_cspace'][0]}.py":
                assert text.count(PATCH_OLD) == 1
                text = text.replace(PATCH_OLD, PATCH_NEW)
            (folder / f.name).write_text(text, encoding="utf-8")
        env = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONDONTWRITEBYTECODE="1", MPLBACKEND="Agg")
        res = subprocess.run([sys.executable, "-X", "utf8", script], cwd=folder, env=env, capture_output=True,
                             text=True, encoding="utf-8", timeout=600, check=False)
        err = [line for line in res.stderr.splitlines() if line.strip() and "Glyph" not in line and "font" not in line]
        return {"returncode": res.returncode, "stdout": res.stdout.splitlines(), "error": err[-1] if err else ""}


def cdeg_i16(rad) -> str:
    """Angles in radians as little-endian int16 hundredths of a degree (exact to 0.005 degree)."""
    v = np.round(np.rad2deg(np.asarray(rad, dtype=float)) * 100)
    assert np.abs(v).max() <= 32767
    return b64(v.astype("<i2").ravel().tobytes())


def signed(v: float, nd: int) -> str:
    """A number for Korean text, with a real minus sign."""
    return f"{v:.{nd}f}".replace("-", "\u2212")


def deg4(rad):
    return np.round(np.rad2deg(np.asarray(rad, dtype=float)), 4).tolist()


def joint_grid(arm) -> np.ndarray:
    """The 1-degree joint-space map shared by the views of the two-link arm (as make_cspace uses it)."""
    blocked = arm.joint_space_map(step_deg=1)
    assert blocked.shape == (361, 361)
    return blocked


def arm_block(arm, link) -> dict:
    return {"L1": link.UPPER_ARM, "L2": link.FOREARM, "link_radius": arm.LINK_RADIUS,
            "obstacles": rounded(arm.OBSTACLES, 4)}


# ---------------------------------------------------------------- 18th session: PRM, RRT and RRT* (deck path p51)

POSE_START_DEG, POSE_GOAL_DEG = (-20.0, 40.0), (85.0, 30.0)  # poses ga and na of b11_prm_rrt.py
RRT_STAR_MARKS = (500, 1000, 2000, 3000)  # the iterations that b11_prm_rrt.py prints for RRT*
SINGULAR_BAND_DEG = 15  # deck path page 69: the example band around the elbow angle 0 (det J = 0)


def rrt_trace(sp, start, goal, seg_hit, q_min, q_max, seed: int, step: float = 0.2, goal_bias: float = 0.1,
              max_iter: int = 5000, star: bool = False, radius: float = 0.5, marks=()):
    """sampling_planners.RRT again, line for line, recording every iteration (the class function returns only
    its result). The caller checks that this replay ends exactly where the class function ends."""
    rng = np.random.default_rng(seed)
    goal = np.asarray(goal, float)
    points, parent, cost = [np.asarray(start, float)], [None], [0.0]
    goal_ids, record, log, snaps = [], [], [], {}
    for it in range(1, max_iter + 1):
        drawn_goal = bool(rng.random() < goal_bias)
        sample = goal if drawn_goal else rng.uniform(q_min, q_max)
        arr = np.array(points)
        dist = np.linalg.norm(arr - sample, axis=1)
        i = int(np.argmin(dist))
        new = sample if dist[i] <= step else arr[i] + (sample - arr[i]) / dist[i] * step
        entry = {"sample": np.array(sample, float), "goal": drawn_goal, "nearest": i, "accepted": False}
        if not seg_hit(arr[i], new):
            new_dist = np.linalg.norm(arr - new, axis=1)
            near = np.flatnonzero(new_dist <= radius) if star else []
            i = min((j for j in near if not seg_hit(arr[j], new)), key=lambda j: cost[j] + new_dist[j], default=i)
            points.append(new)
            parent.append(int(i))
            cost.append(cost[i] + new_dist[i])
            new_id = len(points) - 1
            rewired = []
            for j in near:
                gain = cost[j] - (cost[new_id] + new_dist[j])
                if gain > 1e-12 and not seg_hit(new, arr[j]):
                    parent[j] = new_id
                    for k in sp.subtree(parent, int(j)):
                        cost[k] -= gain
                    rewired.append(int(j))
            entry.update(accepted=True, parent=int(i), rewired=rewired)
            if star and np.allclose(new, goal):
                goal_ids.append(new_id)
            elif not star and np.linalg.norm(new - goal) <= step and not seg_hit(new, goal):
                points.append(goal)
                parent.append(new_id)
                log.append(entry)
                return sp.reconstruct_path(points, parent, len(points) - 1), np.array(points), parent, it, log, snaps
        log.append(entry)
        record.append(min((cost[k] for k in goal_ids), default=np.inf))
        if it in marks:
            best = min(goal_ids, key=lambda k: cost[k]) if goal_ids else None
            snaps[it] = {"n_points": len(points), "best": record[-1],
                         "path": None if best is None else sp.reconstruct_path(points, parent, best)}
    if not goal_ids:
        return None, np.array(points), parent, max_iter, log, snaps
    best = min(goal_ids, key=lambda k: cost[k])
    return sp.reconstruct_path(points, parent, best), np.array(points), parent, record, log, snaps


def same_tree(a, b) -> bool:
    """Two results (path, points, parent, iterations or record) of RRT are identical."""
    pa, pb = a[0], b[0]
    same_path = (pa is None and pb is None) or (pa is not None and pb is not None and np.array_equal(pa, pb))
    return bool(same_path and np.array_equal(a[1], b[1]) and list(a[2]) == list(b[2]) and list(np.atleast_1d(a[3]))
                == list(np.atleast_1d(b[3])))


def tree_block(sp, result, log, snaps, star: bool) -> dict:
    path, points, parent, last = result
    accepted = [e for e in log if e["accepted"]]
    flags = np.array([(1 if e["goal"] else 0) | (2 if e["accepted"] else 0) for e in log], dtype=np.uint8)
    out = {
        "iterations": len(log), "n_points": len(points), "found": path is not None,
        "path": None if path is None else deg4(path),
        "length_rad": None if path is None else round(sp.path_length(path), 6),
        "vertices": None if path is None else len(path),
        "points_cdeg_i16": cdeg_i16(points), "samples_cdeg_i16": cdeg_i16([e["sample"] for e in log]),
        "flags_u8": b64(flags.tobytes()),  # bit 0: the goal itself was drawn, bit 1: the new point was added
        "nearest_u16": u16_b64([e["nearest"] for e in log]),
        "parent_u16": u16_b64([e["parent"] for e in accepted]),  # parent chosen when each point was added
    }
    if star:
        out["rewired_count_u8"] = b64(np.array([len(e["rewired"]) for e in accepted], dtype=np.uint8).tobytes())
        out["rewired_u16"] = u16_b64([j for e in accepted for j in e["rewired"]])
        rec = np.asarray(last, dtype=float)
        change = [0] + [k for k in range(1, len(rec)) if rec[k] != rec[k - 1]]
        out["record_steps"] = [[k + 1, None if not np.isfinite(rec[k]) else round(float(rec[k]), 6)] for k in change]
        out["marks"] = [{"iteration": it, "n_points": s["n_points"],
                         "best": None if not np.isfinite(s["best"]) else round(float(s["best"]), 6),
                         "path": None if s["path"] is None else deg4(s["path"])} for it, s in sorted(snaps.items())]
        out["final_parent_sum"] = int(sum((k + 1) * p for k, p in enumerate(parent) if p is not None))
    else:
        out["final_parent"] = [-1 if p is None else int(p) for p in parent]
        assert out["iterations"] == last
    return out


def prm_block(sp, result) -> dict:
    path, points, edges = result
    pairs = [(i, j) for i, nb in edges.items() for j, _ in nb if i < j]
    return {"found": path is not None, "n_points": len(points), "n_edges": len(pairs),
            "path": None if path is None else deg4(path),
            "length_rad": None if path is None else round(sp.path_length(path), 6),
            "points_cdeg_i16": cdeg_i16(points), "edges_u16": u16_b64([k for p in pairs for k in p])}


def make_sampling(ctx: Context, out: Path) -> tuple[dict, str]:
    """Deck path page 51 (book figure 13.5): PRM, RRT and RRT* from pose ga to pose na in the joint space of the
    two-link arm, in the run that gives the deck's numbers (patched count line) and as the class code runs here."""
    arm, sp, link = class_module(ctx, "arm_cspace"), class_module(ctx, "sampling_planners"), class_module(ctx, "two_link")
    fixed = patched_arm_cspace(ctx)
    start, goal = np.deg2rad(POSE_START_DEG), np.deg2rad(POSE_GOAL_DEG)
    blocked = joint_grid(arm)
    runs, summary_parts = {}, []
    for key, mod in (("patched", fixed), ("class", arm)):
        hit, seg = mod.in_collision, mod.segment_in_collision
        run = {"prm": {}, "rrt": {}, "seeds": []}
        for n in (300, 100, 30):
            run["prm"][str(n)] = prm_block(sp, sp.PRM(start, goal, hit, seg, arm.Q_MIN, arm.Q_MAX,
                                                      np.random.default_rng(0), n_samples=n))
        for step in (0.2, 0.1, 0.4):
            result = sp.RRT(start, goal, seg, arm.Q_MIN, arm.Q_MAX, np.random.default_rng(0), step=step)
            *trace, log, snaps = rrt_trace(sp, start, goal, seg, arm.Q_MIN, arm.Q_MAX, 0, step=step)
            assert same_tree(result, trace), f"RRT replay differs ({key}, step {step})"
            run["rrt"][f"{step:g}"] = tree_block(sp, result, log, snaps, star=False)
        result = sp.RRT(start, goal, seg, arm.Q_MIN, arm.Q_MAX, np.random.default_rng(0), max_iter=3000, star=True)
        *trace, log, snaps = rrt_trace(sp, start, goal, seg, arm.Q_MIN, arm.Q_MAX, 0, max_iter=3000, star=True,
                                       marks=RRT_STAR_MARKS)
        assert same_tree(result, trace), f"RRT* replay differs ({key})"
        run["star"] = tree_block(sp, result, log, snaps, star=True)
        for seed in range(20):  # b12_rrt_seeds.py
            path, _, _, iterations = sp.RRT(start, goal, seg, arm.Q_MIN, arm.Q_MAX, np.random.default_rng(seed))
            run["seeds"].append({"seed": seed, "iterations": iterations, "length_rad": round(sp.path_length(path), 6),
                                 "below": bool((path[:, 1] < 0).any()), "path": deg4(path)})
        lengths = [s["length_rad"] for s in run["seeds"]]
        run["seed_stats"] = {"min": min(lengths), "max": max(lengths), "mean": round(float(np.mean(lengths)), 6),
                             "below": sum(s["below"] for s in run["seeds"]),
                             "iterations": [min(s["iterations"] for s in run["seeds"]),
                                            max(s["iterations"] for s in run["seeds"])]}
        runs[key] = run
        r = run["rrt"]["0.2"]
        summary_parts.append(f"{key}: PRM {run['prm']['300']['n_points']}/{run['prm']['300']['n_edges']} "
                             f"{run['prm']['300']['length_rad']:.3f}, RRT {r['iterations']} it {r['n_points']} pts "
                             f"{r['length_rad']:.3f}, RRT* {[m['best'] for m in run['star']['marks']]}, seeds mean "
                             f"{run['seed_stats']['mean']:.2f} below {run['seed_stats']['below']}")
    same_prm = all(runs["patched"]["prm"][n] == runs["class"]["prm"][n] for n in runs["class"]["prm"])
    if same_prm:  # the same roadmaps in both runs: stored once
        runs["class"]["prm"] = "patched"
    printed = {f"{s} ({k})": run_script(ctx.code, s, ctx.font, k == "patched")["stdout"]
               for s in ("b11_prm_rrt.py", "b12_rrt_seeds.py") for k in ("patched", "class")}
    count = int(np.ceil(np.linalg.norm(goal - start) / 0.02)) + 1
    samples = start + np.linspace(0, 1, count)[:, None] * (goal - start)
    data = {
        "view": "sampling", "session": 18, "deck": "path", "deck_pages": [48, 49, 50, 51, 52, 55],
        "path2_pages": [67, 68, 69, 70, 71, 72, 75, 81],
        "class_files": ["arm_cspace.py", "sampling_planners.py", "two_link.py", "b11_prm_rrt.py", "b12_rrt_seeds.py"],
        "grid": {"n": 361, "start_deg": -180, "step_deg": 1, "order": "shoulder-major", "bits": bits_b64(blocked)},
        "arm": arm_block(arm, link), "start": list(POSE_START_DEG), "goal": list(POSE_GOAL_DEG),
        "straight": {"collides": bool(arm.segment_in_collision(start, goal)),
                     "length_rad": round(float(np.linalg.norm(goal - start)), 6), "count": count,
                     "hits": int((arm.clearance(samples) < 0).sum())},
        "rrt_defaults": {"step": 0.2, "goal_bias": 0.1, "max_iter": 5000, "radius": 0.5, "star_iterations": 3000},
        "star_marks": list(RRT_STAR_MARKS),
        "runs": runs, "same_prm": same_prm,
        "deck_numbers": {"page": 51, "straight": "True, 1.841rad", "prm": [302, 1491, 3.684], "rrt": [599, 201, 6.623],
                         "star": [None, 4.873, 3.653, 3.528], "page52": {"iterations": [206, 788],
                                                                          "length": [3.95, 8.17], "mean": 5.72,
                                                                          "below": 5}},
        "printed": printed,
        "labels": {"q1": "어깨 q₁", "q2": "팔꿈치 q₂", "start": "가 (시작)", "goal": "나 (목표)",
                   "patched": "교안과 같은 실행", "class": "이 컴퓨터 그대로", "fold": "접기", "flat": "평면",
                   "cylinder": "원기둥", "torus": "고리"},
        "title": "관절 공간에서 PRM, RRT, RRT*가 찾은 길",
        "caption": "",
        "alt": "두 링크 팔의 관절 공간에서 PRM 길 지도, RRT 나무, RRT* 나무와 각 방법이 찾은 경로를 접을 수 있는 면 위에 그린 3차원 그림",
    }
    p, c = runs["patched"], runs["class"]
    data["caption"] = (
        "16차시에 곧게 이으면 부딪혔던 자세 가 (−20°, 40°) → 나 (85°, 30°)를 세 방법으로 풉니다(교안 path 51쪽, 책 그림 13.5). "  # noqa: RUF001
        f"PRM은 점 {p['prm']['300']['n_points']}개를 미리 엮은 길 지도에서 {p['prm']['300']['length_rad']:.3f}rad 길을, "
        f"RRT는 {p['rrt']['0.2']['iterations']}번 뽑아 나무 하나를 빨리 뻗어 {p['rrt']['0.2']['length_rad']:.3f}rad 길을, "
        f"RRT*는 3000번을 다 돌며 길을 {p['star']['marks'][-1]['best']:.3f}rad까지 줄입니다. "
        "'반복' 막대로 나무가 한 걸음(0.2rad)씩 뻗는 것을 반복마다 보고, 경로 위 점을 움직이면 그 자세의 팔과 아래 여유 그래프가 "
        "함께 바뀝니다. 기본은 교안과 같은 숫자가 나오는 실행입니다. 수업 코드 그대로 이 컴퓨터에서 돌리면 RRT는 "
        f"{c['rrt']['0.2']['iterations']}번, {c['rrt']['0.2']['length_rad']:.3f}rad로 달라집니다. 뽑은 자세는 두 실행이 같습니다. "
        "장애물을 0.005mm 파고드는 가지 하나를 교안의 실행은 남기고 이 컴퓨터는 버려서, 그 뒤로 나무가 다르게 자랍니다(0절). "
        "'실행' 단추로 둘을 견줍니다.")

    # the plane picture: book figure 13.5 (three panels) and the seed chart of deck page 52, from the patched run
    fig, axes = plt.subplots(2, 2, figsize=(5.6, 6.0))
    extent = [-180, 180, -180, 180]
    star_path = np.deg2rad(p["star"]["path"])
    panels = [(axes[0, 0], f"PRM (길 지도): {p['prm']['300']['length_rad']:.2f}rad", "prm"),
              (axes[0, 1], f"RRT: {p['rrt']['0.2']['length_rad']:.2f}rad", "rrt"),
              (axes[1, 0], f"RRT* (3000번): {sp.path_length(star_path):.2f}rad", "star")]
    plain = {"prm": sp.PRM(start, goal, fixed.in_collision, fixed.segment_in_collision, arm.Q_MIN, arm.Q_MAX,
                           np.random.default_rng(0)),
             "rrt": sp.RRT(start, goal, fixed.segment_in_collision, arm.Q_MIN, arm.Q_MAX, np.random.default_rng(0)),
             "star": sp.RRT(start, goal, fixed.segment_in_collision, arm.Q_MIN, arm.Q_MAX, np.random.default_rng(0),
                            max_iter=3000, star=True)}
    for ax, title, key in panels:
        ax.imshow(blocked.T, origin="lower", extent=extent, cmap="gray_r", vmin=0, vmax=1.6)
        res = plain[key]
        if key == "prm":
            pts, pairs = res[1], [(i, j) for i, nb in res[2].items() for j, _ in nb if i < j]
        else:
            pts, pairs = res[1], [(q, k) for k, q in enumerate(res[2]) if q is not None]
        for i, j in pairs:
            ax.plot(*np.rad2deg(pts[[i, j]]).T, color="tab:cyan", linewidth=0.35)
        ax.plot(*np.rad2deg(res[0]).T, color="tab:red", linewidth=1.8)
        ax.plot(*POSE_START_DEG, "ko", markersize=3.5)
        ax.plot(*POSE_GOAL_DEG, "*", color="gold", markeredgecolor="k", markersize=9)
        ax.set(title=title, xlim=(-180, 180), ylim=(-180, 180), xticks=[-180, -90, 0, 90, 180],
               yticks=[-180, -90, 0, 90, 180])
        ax.set_xlabel("어깨 (도)", fontsize=8)
        ax.set_ylabel("팔꿈치 (도)", fontsize=8)
        ax.title.set_fontsize(9)
        style_axes(ax)
    ax = axes[1, 1]
    seeds = p["seeds"]
    for s in seeds:
        ax.plot(s["seed"], s["length_rad"], "s" if s["below"] else "o", color="#b8860b" if s["below"] else "#0b6b70",
                markersize=4.5)
    ax.axhline(p["seed_stats"]["mean"], color="0.5", linestyle="--", linewidth=1)
    ax.set(title=f"씨앗 20개: 평균 {p['seed_stats']['mean']:.2f}rad", xticks=[0, 5, 10, 15, 19], xlim=(-1, 20))
    ax.set_xlabel("씨앗 (● 위로, ■ 아래로)", fontsize=8)
    ax.set_ylabel("경로 길이 (rad)", fontsize=8)
    ax.title.set_fontsize(9)
    ax.grid(True, color="0.9")
    style_axes(ax)
    save(fig, out / "img" / "sampling.png")
    return data, " | ".join(summary_parts) + f" | same PRM in both runs {same_prm}"


# ---------------------------------------------------------------- 19th session: shortcut and spline (deck path p61)

def make_smooth(ctx: Context, out: Path) -> tuple[dict, str]:
    """Deck path page 61 (book figure 13.6) and page 68 (figure 13.8): the RRT path of page 51, its shortcuts, the
    cubic spline that cuts into an obstacle and the safe spline, in the patched run (b13_smooth.py and
    b16_fk_path.py stop with RuntimeError when the class code runs as it is). Also writes img/fkpath.png."""
    arm, sp, link = class_module(ctx, "arm_cspace"), class_module(ctx, "sampling_planners"), class_module(ctx, "two_link")
    tp = class_module(ctx, "time_parameterization")
    fixed = patched_arm_cspace(ctx)
    start, goal = np.deg2rad(POSE_START_DEG), np.deg2rad(POSE_GOAL_DEG)
    seg = fixed.segment_in_collision
    raw, _, _, _ = sp.RRT(start, goal, seg, arm.Q_MIN, arm.Q_MAX, np.random.default_rng(0))
    short = sp.shortcut(raw, seg, np.random.default_rng(1))
    safe, rounds = tp.safe_spline(short, lambda pts: bool((arm.clearance(pts) < 0).any()))
    waypoints, levels = short, []
    for k in range(rounds + 1):  # the waypoints of every round of safe_spline and the spline through them
        curve = tp.spline(waypoints)
        c = arm.clearance(curve)
        levels.append({"round": k, "waypoints": np.asarray(waypoints, float).tolist(), "n_waypoints": len(waypoints),
                       "length_rad": round(sp.path_length(curve), 6), "min_clearance_mm": round(float(c.min() * 1000), 4),
                       "argmin": int(np.argmin(c)), "collides": bool((c < 0).any()),
                       "sample": [[i, *np.rad2deg(curve[i]).round(9).tolist()] for i in range(0, len(curve), 111)]
                       + [[len(curve) - 1, *np.rad2deg(curve[-1]).round(9).tolist()]]})
        if k < rounds:
            mid = (waypoints[:-1] + waypoints[1:]) / 2
            nxt = np.empty((len(waypoints) + len(mid), waypoints.shape[1]))
            nxt[0::2], nxt[1::2] = waypoints, mid
            waypoints = nxt
    assert np.array_equal(tp.spline(waypoints), safe), "the last round is the safe spline"
    elbows, tips = arm.joint_points(safe)
    det = np.array([np.linalg.det(link.jacobian2(q)) for q in safe])
    k_det = int(np.abs(det).argmin())
    tip = {"length_m": round(float(np.linalg.norm(np.diff(tips, axis=0), axis=1).sum()), 6),
           "straight_m": round(float(np.linalg.norm(tips[-1] - tips[0])), 6),
           "closest_m": round(float(np.linalg.norm(tips, axis=1).min()), 6),
           "detj_min": round(float(np.abs(det).min()), 6), "detj_elbow_deg": round(float(np.rad2deg(safe[k_det, 1])), 4),
           "detj_index": k_det}
    printed = {"b13_smooth.py (patched)": run_script(ctx.code, "b13_smooth.py", ctx.font, True)["stdout"],
               "b16_fk_path.py (patched)": run_script(ctx.code, "b16_fk_path.py", ctx.font, True)["stdout"]}
    stops = {s: run_script(ctx.code, s, ctx.font, False) for s in ("b13_smooth.py", "b16_fk_path.py")}
    blocked = joint_grid(arm)
    data = {
        "view": "smooth", "session": 19, "deck": "path", "deck_pages": [59, 60, 61, 67, 68, 69],
        "path2_pages": [84, 85, 86, 87, 88, 96, 97, 98, 99, 104, 105, 106],
        "class_files": ["arm_cspace.py", "sampling_planners.py", "time_parameterization.py", "two_link.py", "b13_smooth.py",
                        "b16_fk_path.py"],
        "grid": {"n": 361, "start_deg": -180, "step_deg": 1, "order": "shoulder-major", "bits": bits_b64(blocked)},
        "arm": arm_block(arm, link), "start": list(POSE_START_DEG), "goal": list(POSE_GOAL_DEG),
        "rrt": {"path": deg4(raw), "vertices": len(raw), "length_rad": round(sp.path_length(raw), 6), "seed": 0},
        "shortcut": {"path": deg4(short), "waypoints": np.asarray(short, float).tolist(), "vertices": len(short),
                     "length_rad": round(sp.path_length(short), 6), "seed": 1, "attempts": 200},
        "spline": {"count": 2000, "bc": "clamped", "parameter": "cumulative distance between waypoints"},
        "rounds": levels, "safe_rounds": rounds,
        "window": {"q1": [-60, 120], "q2": [-20, 180]},  # the axes of b13_smooth.py's figure
        "tip": tip, "singular_band_deg": SINGULAR_BAND_DEG,
        "class_run": {s: {"returncode": r["returncode"], "error": r["error"], "stdout": r["stdout"]} for s, r in stops.items()},
        "printed": printed,
        "deck_numbers": {"page": 61, "rrt": [35, 6.623], "shortcut": [4, 4.953], "spline": [5.369, -36.6],
                         "safe": [4.975, 4.7], "rounds": 3, "waypoints": [4, 25],
                         "page67": {"tip_m": 1.348, "straight_m": 1.029, "closest_m": 0.371, "detj": 0.0600, "elbow": 30.0}},
        "labels": {"q1": "어깨 q₁", "q2": "팔꿈치 q₂", "start": "가 (시작)", "goal": "나 (목표)", "raw": "RRT 그대로",
                   "short": "지름길 뒤", "spline": "스플라인", "safe": "안전 스플라인", "fold": "접기", "flat": "평면",
                   "cylinder": "원기둥", "torus": "고리"},
        "title": "지름길과 스플라인: 관절 공간과 작업 공간에서 함께",
        "caption": "",
        "alt": "두 링크 팔의 관절 공간에서 RRT 경로, 지름길로 다듬은 꺾은선, 장애물을 파고드는 3차 스플라인과 안전 스플라인을 그린 3차원 그림",
    }
    lv0, lvn = levels[0], levels[-1]
    data["caption"] = (
        f"교안 path 51쪽의 RRT 경로(꼭짓점 {len(raw)}개, {sp.path_length(raw):.3f}rad)를 지름길로 다듬으면 꼭짓점 {len(short)}개, "
        f"{sp.path_length(short):.3f}rad가 됩니다(교안 path 59~61쪽, 책 그림 13.6). 그 꺾은선을 3차 스플라인으로 이으면 꼭짓점 사이에서 "
        f"곡선이 부풀어 가장 좁은 여유가 {signed(lv0['min_clearance_mm'], 1)}mm, 곧 장애물을 {-lv0['min_clearance_mm']:.1f}mm 파고듭니다. "
        f"경유점 사이마다 가운데 점을 {rounds}번 넣으면(경유점 {lv0['n_waypoints']}개 → {lvn['n_waypoints']}개) 곡선이 꺾은선에 붙어 "
        f"여유 {signed(lvn['min_clearance_mm'], 1)}mm로 안전해집니다. 경로 위 점을 움직이면 아래 그림에서 그 자세의 팔이 어디서 장애물 안으로 "
        "들어가는지 빨갛게 보이고, 아래 띠는 곡선을 따라 잰 여유입니다. 보기를 '손끝과 det J'로 바꾸면 같은 곡선을 작업 공간의 손끝 자취와 "
        "야코비안 행렬식(Jacobian determinant)으로 봅니다(교안 path 67~69쪽, 책 그림 13.8). 이 숫자는 교안과 같은 실행에서 나옵니다. "
        "수업 코드 그대로 이 컴퓨터에서 돌리면 b13_smooth.py가 안전한 스플라인을 찾지 못하고 멈춥니다.")

    data["fkpath"] = {  # the same view opened in its tip mode (data-fig="fkpath"), beside img/fkpath.png
        "title": "관절 공간의 길을 손끝으로 보면: 손끝 자취와 det J",
        "caption": (
            "교안 path 67~69쪽(책 그림 13.8)의 내용입니다. 안전 스플라인을 따라 움직이는 팔의 손끝은 "
            f"{tip['length_m']:.3f}m를 지나갑니다. 시작과 끝 손끝 사이 곧은 거리 {tip['straight_m']:.3f}m의 "
            f"{tip['length_m'] / tip['straight_m']:.2f}배이고, 손끝이 받침에서 가장 가까울 때는 {tip['closest_m']:.3f}m입니다. "
            "관절 공간에서 짧게 다듬은 길이 작업 공간에서도 짧은 것은 아닙니다. 아래 띠는 곡선을 따라 잰 야코비안 행렬식"
            f"(Jacobian determinant) det J = L₁L₂ sin q₂이고, 가장 작을 때 {tip['detj_min']:.4f}(팔꿈치 "
            f"{tip['detj_elbow_deg']:.1f}°)입니다. '특이점 띠'를 켜면 팔꿈치 0°와 ±180° 둘레 ±{SINGULAR_BAND_DEG}°를 관절 공간 면에 칠합니다"
            "(교안 path 69쪽의 예). 이 숫자는 교안과 같은 실행에서 나옵니다. 수업 코드 그대로 이 컴퓨터에서 돌리면 "
            "b16_fk_path.py가 안전한 스플라인을 찾지 못하고 멈춥니다."),
        "alt": "두 링크 팔이 안전 스플라인을 따라 움직일 때 손끝이 지나가는 길과 야코비안 행렬식을 관절 공간과 작업 공간에서 "
               "함께 보이는 3차원 그림",
    }

    # plane picture 1: b13_smooth.py's figure (the window of book figure 13.6), drawn again from the same run
    fig, ax = plt.subplots(figsize=(5.6, 4.6))
    ax.imshow(blocked.T, origin="lower", extent=[-180, 180, -180, 180], cmap="gray_r", vmin=0, vmax=1.6)
    ax.plot(*np.rad2deg(raw).T, color="tab:cyan", linewidth=1, label=f"RRT 그대로 {len(raw)}점")
    ax.plot(*np.rad2deg(short).T, "o--", color="tab:orange", markersize=4, label=f"지름길 뒤 {len(short)}점")
    curve0 = tp.spline(short)
    ax.plot(*np.rad2deg(curve0).T, ":", color="tab:purple", linewidth=2,
            label=f"스플라인(여유 {lv0['min_clearance_mm']:.1f}mm)")
    ax.plot(*np.rad2deg(safe).T, color="tab:red", linewidth=2, label=f"안전 스플라인(여유 {lvn['min_clearance_mm']:.1f}mm)")
    deep = np.rad2deg(curve0[lv0["argmin"]])
    ax.plot(*deep, "x", color="tab:purple", markersize=9, markeredgewidth=2)
    ax.annotate(f"가장 깊이 파고든 곳\n여유 {lv0['min_clearance_mm']:.1f}mm", deep, xytext=(46, 163), fontsize=8,
                color="tab:purple", bbox={"boxstyle": "round,pad=0.25", "fc": "white", "ec": "none", "alpha": 0.9},
                arrowprops={"arrowstyle": "->", "color": "tab:purple", "linewidth": 0.8})
    ax.plot(*POSE_START_DEG, "ko", markersize=4)
    ax.plot(*POSE_GOAL_DEG, "*", color="gold", markeredgecolor="k", markersize=11)
    ax.set(xlim=(-60, 120), ylim=(-20, 180), xlabel="어깨 (도)", ylabel="팔꿈치 (도)",
           title="스플라인이 장애물을 파고들었다")
    ax.legend(fontsize=7, loc="lower right")
    style_axes(ax)
    save(fig, out / "img" / "smooth.png")

    # plane picture 2: b16_fk_path.py's figure (book figure 13.8): nine poses along the safe spline and the tip path
    fig, ax = plt.subplots(figsize=(5.4, 5.0))
    for x, y, r in arm.OBSTACLES:
        ax.add_patch(plt.Circle((x, y), r, color="dimgray"))
    for k in np.linspace(0, len(safe) - 1, 9).astype(int):
        line = np.array([[0, 0], elbows[k], tips[k]])
        ax.plot(*line.T, "o-", color=plt.cm.viridis(k / len(safe)), linewidth=2, markersize=3)
    ax.plot(*tips.T, color="tab:red", linewidth=1.5, label=f"손끝 경로 {tip['length_m']:.3f}m")
    ax.set(xlim=(-0.8, 0.8), ylim=(-0.6, 0.8), aspect="equal", xlabel="x (m)", ylabel="y (m)",
           title="관절 공간의 길을 손끝으로 보면")
    ax.legend(fontsize=8, loc="lower left")
    style_axes(ax)
    save(fig, out / "img" / "fkpath.png")
    summary = (f"smooth: RRT {len(raw)} {sp.path_length(raw):.3f}, shortcut {len(short)} {sp.path_length(short):.3f}, "
               f"rounds {[(lv['n_waypoints'], lv['min_clearance_mm']) for lv in levels]}, tip {tip}, class run "
               f"{[(s, r['returncode'], r['error']) for s, r in stops.items()]}")
    return data, summary


# ---------------------------------------------------------------- 18th session: a potential for the arm (not in the class code)
# The model of robotics/ch13/potential/runs/arm_potential.py (stage pot:read, after Modern Robotics 10.6.3), built from
# class parts only: two_link (link lengths, arm_points, jacobian2), arm_cspace (obstacles, link radius, clearance) and
# the gains of potential_field. The functions below are that script's, with the model passed as a dict.

ARMPOT_FRACTIONS = ((0, 0.5), (0, 1.0), (1, 0.5), (1, 1.0))  # control points: (link, share along it)
ARMPOT_SPEED, ARMPOT_PERIOD, ARMPOT_STEPS = 1.0, 0.01, 6000  # joint speed limit (rad/s), step (s), 60 s
ARMPOT_CAP = 8.0  # the plane picture draws min(U, 8), as arm_potential.py does
ARMPOT_RANGES = (0.4, 0.1)  # d0 of potential_field and the draft's smaller range of influence (m)


def armpot_model(arm, link, pf, d0: float) -> dict:
    return {"L1": link.UPPER_ARM, "L2": link.FOREARM, "obs": np.asarray(arm.OBSTACLES, dtype=float),
            "lr": arm.LINK_RADIUS, "k": pf.ATTRACTIVE_GAIN, "eta": pf.REPULSIVE_GAIN, "d0": d0}


def armpot_points(m: dict, q):
    """Positions (... x 4 x 2) and Jacobians (... x 4 x 2 x 2) of the control points."""
    q = np.asarray(q, dtype=float)
    s1, c1 = np.sin(q[..., 0]), np.cos(q[..., 0])
    s12, c12 = np.sin(q[..., 0] + q[..., 1]), np.cos(q[..., 0] + q[..., 1])
    zero = np.zeros_like(s1)
    points, jacobians = [], []
    for link, s in ARMPOT_FRACTIONS:
        if link == 0:
            p = np.stack([s * m["L1"] * c1, s * m["L1"] * s1], axis=-1)
            jac = np.stack([np.stack([-s * m["L1"] * s1, zero], -1), np.stack([s * m["L1"] * c1, zero], -1)], -2)
        else:
            p = np.stack([m["L1"] * c1 + s * m["L2"] * c12, m["L1"] * s1 + s * m["L2"] * s12], axis=-1)
            jac = np.stack([np.stack([-m["L1"] * s1 - s * m["L2"] * s12, -s * m["L2"] * s12], -1),
                            np.stack([m["L1"] * c1 + s * m["L2"] * c12, s * m["L2"] * c12], -1)], -2)
        points.append(p)
        jacobians.append(jac)
    return np.stack(points, axis=-2), np.stack(jacobians, axis=-3)


def armpot_distances(m: dict, points):
    """Distance from every control point to every obstacle surface (less the link radius), and the unit vectors."""
    vec = points[..., :, None, :] - m["obs"][:, :2]
    centre = np.linalg.norm(vec, axis=-1)
    return centre - m["obs"][:, 2] - m["lr"], vec / centre[..., None]


def armpot_u(m: dict, q, goal):
    q = np.asarray(q, dtype=float)
    d, _ = armpot_distances(m, armpot_points(m, q)[0])
    dd = np.maximum(d, 1e-3)
    hill = np.where(d < m["d0"], 0.5 * m["eta"] * (1 / dd - 1 / m["d0"]) ** 2, 0.0)
    return 0.5 * m["k"] * np.sum((q - goal) ** 2, axis=-1) + hill.sum(axis=(-1, -2))


def armpot_force(m: dict, q, goal):
    """-grad U: k (q_goal - q) plus, over control points and obstacles, J_i^T F'_ij."""
    q = np.asarray(q, dtype=float)
    points, jacobians = armpot_points(m, q)
    d, unit = armpot_distances(m, points)
    dd = np.maximum(d, 1e-3)
    size = np.where(d < m["d0"], m["eta"] * (1 / dd - 1 / m["d0"]) / dd**2, 0.0)
    linear = (size[..., None] * unit).sum(axis=-2)
    return m["k"] * (goal - q) + np.einsum("...pij,...pi->...j", jacobians, linear)


def armpot_roll(m: dict, arm, starts, goal, keep: int = 0):
    """q_dot = F(q) cut at 1 rad/s, 0.01 s steps for 60 s; the lowest class clearance on the way; the path of the
    first start every keep-th step (keep 0: none)."""
    q = np.array(starts, dtype=float)
    lowest = np.full(q.shape[:-1], np.inf)
    path = [q[0].copy()] if keep else None
    for n in range(1, ARMPOT_STEPS + 1):
        f = armpot_force(m, q, goal)
        size = np.linalg.norm(f, axis=-1, keepdims=True)
        q = q + np.where(size > ARMPOT_SPEED, f * ARMPOT_SPEED / np.maximum(size, 1e-12), f) * ARMPOT_PERIOD
        lowest = np.minimum(lowest, arm.clearance(q))
        if keep and n % keep == 0:
            path.append(q[0].copy())
    return q, lowest, (np.array(path) if keep else None)


def armpot_hessian(m: dict, q, goal, h: float = 1e-4) -> np.ndarray:
    hess = np.zeros((2, 2))
    for i in range(2):
        for j in range(2):
            ei, ej = np.eye(2)[i] * h, np.eye(2)[j] * h
            hess[i, j] = (armpot_u(m, q + ei + ej, goal) - armpot_u(m, q + ei - ej, goal)
                          - armpot_u(m, q - ei + ej, goal) + armpot_u(m, q - ei - ej, goal)) / (4 * h * h)
    return hess


def armpot_runs(m: dict, arm, start, goal) -> dict:
    """The three rolls of the draft (ga -> na, na -> ga, na -> na) and the basin of na from a 10-degree grid."""
    runs = {}
    for name, s, g in (("ga_na", start, goal), ("na_ga", goal, start), ("na_na", goal, goal)):
        q, low, path = armpot_roll(m, arm, s[None], g, keep=10)
        e = q[0]
        runs[name] = {"start": deg4(s), "goal": deg4(g), "end": deg4(e), "to_goal": round(float(np.linalg.norm(g - e)), 6),
                      "U_end": round(float(armpot_u(m, e, g)), 6), "U_goal": round(float(armpot_u(m, g, g)), 6),
                      "lowest": round(float(low[0]), 6), "clearance_end": round(float(arm.clearance(e)), 6),
                      "force_end": float(np.linalg.norm(armpot_force(m, e, g))),
                      "hessian_eig": np.linalg.eigvalsh(armpot_hessian(m, e, g)).round(3).tolist(),
                      "path_every": 10, "path_cdeg_i16": cdeg_i16(path)}
    grid10 = np.deg2rad(np.arange(-180, 180, 10.0))
    starts = np.array([[a, b] for a in grid10 for b in grid10])
    starts = starts[arm.clearance(starts) >= 0]
    rest = np.deg2rad(runs["na_na"]["end"])
    ends, lowest, _ = armpot_roll(m, arm, starts, goal)
    near = np.linalg.norm(ends - rest, axis=1) < 0.01
    moving = np.linalg.norm(armpot_force(m, ends, goal), axis=1) > 1e-3
    clusters, label = [], np.zeros(len(starts), dtype=np.uint8)
    for idx in np.flatnonzero(~near & ~moving):
        for c in clusters:
            if np.linalg.norm(c["q"] - ends[idx]) < 0.01:
                c["members"].append(idx)
                break
        else:
            clusters.append({"q": ends[idx], "members": [idx]})
    clusters.sort(key=lambda c: -len(c["members"]))
    for n, c in enumerate(clusters, start=1):
        label[c["members"]] = n
    label[moving & ~near] = 255
    runs["basin"] = {"step_deg": 10, "count": len(starts), "rest": int(near.sum()), "moving": int((moving & ~near).sum()),
                     "touched": int((lowest < 0).sum()), "starts_cdeg_i16": cdeg_i16(starts),
                     "labels_u8": b64(label.tobytes()),
                     "clusters": [{"end": deg4(c["q"]), "count": len(c["members"]),
                                   "U": round(float(armpot_u(m, c["q"], goal)), 4),
                                   "clearance": round(float(arm.clearance(c["q"])), 4)} for c in clusters]}
    return runs


def make_armpot(ctx: Context, out: Path) -> tuple[dict, str]:
    """Plan item armpot: the potential of the class two-link arm in joint space (not in the class code; the model
    of potential/runs/arm_potential.py). Deck path pages 40 to 44 (the bowl and the hill) and 51 (poses ga, na)."""
    arm, link, pf = class_module(ctx, "arm_cspace"), class_module(ctx, "two_link"), class_module(ctx, "potential_field")
    start, goal = np.deg2rad(POSE_START_DEG), np.deg2rad(POSE_GOAL_DEG)
    models = {d0: armpot_model(arm, link, pf, d0) for d0 in ARMPOT_RANGES}
    m = models[ARMPOT_RANGES[0]]
    # the checks of arm_potential.py: tip and elbow = arm_points, tip Jacobian = jacobian2, force = -grad U
    rng = np.random.default_rng(0)
    checked = 0
    for q in rng.uniform(-np.pi, np.pi, size=(60, 2)):
        pts, jac = armpot_points(m, q)
        if armpot_distances(m, pts)[0].min() < 0.01:
            continue
        checked += 1
        _, elbow, tip = link.arm_points(q)
        assert np.allclose(pts[1], elbow) and np.allclose(pts[3], tip) and np.allclose(jac[3], link.jacobian2(q))
        g = rng.uniform(-np.pi, np.pi, size=2)
        numeric = -np.array([(armpot_u(m, q + e, g) - armpot_u(m, q - e, g)) / 2e-6 for e in np.eye(2) * 1e-6])
        assert np.allclose(numeric, armpot_force(m, q, g), rtol=1e-4, atol=1e-4)
    runs = {f"{d0}": armpot_runs(models[d0], arm, start, goal) for d0 in ARMPOT_RANGES}
    probes = []
    for d0, n in ((0.4, 40), (0.1, 10)):
        probes.extend([d0, *q.tolist(), float(armpot_u(models[d0], q, goal)), *armpot_force(models[d0], q, goal).tolist()]
                      for q in np.random.default_rng(2).uniform(-np.pi, np.pi, size=(n, 2)))
    blocked = joint_grid(arm)
    r, rs = runs["0.4"], runs["0.1"]
    a, b, s = r["ga_na"], r["na_ga"], r["na_na"]
    bas = r["basin"]
    big = bas["clusters"][:2]
    data = {
        "view": "armpot", "session": 18, "deck": "path", "deck_pages": [40, 41, 42, 43, 44, 51],
        "path2_pages": [57, 61, 65, 71], "class_files": ["two_link.py", "arm_cspace.py", "potential_field.py"],
        "not_in_class_code": True, "model_script": "robotics/ch13/potential/runs/arm_potential.py",
        "grid": {"n": 361, "start_deg": -180, "step_deg": 1, "order": "shoulder-major", "bits": bits_b64(blocked)},
        "arm": arm_block(arm, link),
        "constants": {"k": pf.ATTRACTIVE_GAIN, "eta": pf.REPULSIVE_GAIN, "d0": pf.REPULSIVE_RANGE,
                      "small_d0": ARMPOT_RANGES[1], "speed_limit": ARMPOT_SPEED, "period": ARMPOT_PERIOD,
                      "steps": ARMPOT_STEPS, "fractions": [list(f) for f in ARMPOT_FRACTIONS], "cap": ARMPOT_CAP},
        "start": list(POSE_START_DEG), "goal": list(POSE_GOAL_DEG), "checked_poses": checked,
        "runs": runs, "probes": probes,
        "printed": {f"arm_potential.py model, d0 {d0}": [  # in the form of the draft's script (no class script prints these)
            f"{name.replace('_', ' -> ')}: end [{q['end'][0]:.2f} {q['end'][1]:.2f}] deg, {q['to_goal']:.3f} rad from the goal"
            for name, q in ((k, runs[f"{d0}"][k]) for k in ("ga_na", "na_ga", "na_na"))] for d0 in ARMPOT_RANGES},
        "labels": {"q1": "어깨 q₁", "q2": "팔꿈치 q₂", "start": "가 (시작)", "goal": "나 (목표)", "fold": "접기",
                   "flat": "평면", "cylinder": "원기둥", "torus": "고리", "stop": "멈춘 곳", "rest": "나 둘레의 쉼 자리"},
        "title": "팔의 퍼텐셜: 관절 공간에서 굴리면",
        "caption": (
            "수업 코드에 없는 예입니다. 18차시 퍼텐셜(교안 path 40~44쪽)의 그릇과 언덕을 두 마디 팔에 옮겼습니다"
            "(Modern Robotics 10.6.3절). 끄는 쪽은 관절 공간의 ½k|q − q나|²이고, 미는 쪽은 링크마다 가운데와 끝, "  # noqa: RUF001
            "제어점(control point) 넷과 장애물 셋 사이에 교안의 언덕 ½η(1/d − 1/d₀)²을 더했습니다. "  # noqa: RUF001
            f"가 ({signed(a['start'][0], 0)}°, {a['start'][1]:.0f}°)에서 굴리면 ({signed(a['end'][0], 2)}°, {signed(a['end'][1], 1)}°)에서 "
            f"서고 나까지 {a['to_goal']:.3f}rad 남습니다. 나에서 출발해도 ({s['end'][0]:.2f}°, {s['end'][1]:.2f}°)로 "
            f"{s['to_goal']:.3f}rad 밀려납니다. 나가 장애물 가까이 있어 언덕 안에 있기 때문입니다. "
            f"10도 간격의 출발점 {bas['count']}곳 가운데 {bas['rest']}곳만 나 둘레의 쉼 자리에 닿고, 나머지는 국소 최소점 "
            f"{len(bas['clusters'])}곳에 섭니다. 가장 큰 두 곳 ({signed(big[0]['end'][0], 1)}°, {signed(big[0]['end'][1], 1)}°)과 "
            f"({signed(big[1]['end'][0], 1)}°, {signed(big[1]['end'][1], 1)}°)에 {big[0]['count']}곳과 {big[1]['count']}곳이 모입니다. "
            f"d₀를 {ARMPOT_RANGES[1]}m로 줄여도 가 → 나는 ({rs['ga_na']['end'][0]:.1f}°, {rs['ga_na']['end'][1]:.1f}°)에서 섭니다. "
            "같은 가 → 나를 18차시의 PRM은 3.684rad 경로로 풉니다(교안 path 51쪽)."),
        "alt": "두 링크 팔의 관절 공간에 팔의 퍼텐셜을 높이로 세우고, 자세 가에서 굴린 공이 국소 최소점에서 서는 길을 그린 3차원 그림",
    }
    # the plane picture: contour lines of min(U, 8) with the blocked poses, as arm_potential.py --png draws it
    deg = np.arange(-180, 181, 2.0)
    qa, qb = np.meshgrid(np.deg2rad(deg), np.deg2rad(deg), indexing="ij")
    heights = armpot_u(m, np.stack([qa, qb], axis=-1), goal)
    path = np.rad2deg(armpot_roll(m, arm, start[None], goal, keep=10)[2])
    fig, ax = plt.subplots(figsize=(5.6, 5.2))
    cs = ax.contour(deg, deg, np.minimum(heights, ARMPOT_CAP).T, levels=30, linewidths=0.6, cmap="viridis")
    ax.imshow(np.ma.masked_where(~blocked, blocked).T, origin="lower", extent=[-180, 180, -180, 180],
              cmap="gray_r", vmin=0, vmax=1.6, interpolation="nearest")
    ax.plot(*path.T, color="tab:red", linewidth=1.8, label=f"가에서 굴린 길 ({a['to_goal']:.3f}rad 남음)")
    ax.plot(*POSE_START_DEG, "ko", markersize=5, label="가 (시작)")
    ax.plot(*POSE_GOAL_DEG, "*", color="gold", markeredgecolor="k", markersize=13, label="나 (목표)")
    ax.plot(*a["end"], "x", color="tab:red", markersize=10, markeredgewidth=2, label="가에서 굴려 멈춘 곳")
    ax.plot(*s["end"], "x", color="tab:green", markersize=9, markeredgewidth=2, label="나 둘레의 쉼 자리")
    fig.colorbar(cs, ax=ax, shrink=0.8, label=f"높이 U (위는 {ARMPOT_CAP:.0f}에서 자름)")
    ax.set(xlim=(-180, 180), ylim=(-180, 180), aspect="equal", xlabel="어깨 (도)", ylabel="팔꿈치 (도)",
           title="팔의 퍼텐셜: 관절 공간의 등고선")
    ax.legend(fontsize=7, loc="lower left")
    style_axes(ax)
    save(fig, out / "img" / "armpot.png")
    summary = (f"armpot: checked {checked} poses; ga->na end {a['end']} {a['to_goal']} rad U {a['U_end']} eig {a['hessian_eig']}; "
               f"na->ga {b['end']} {b['to_goal']}; rest {s['end']} {s['to_goal']} U(na) {s['U_goal']}; basin {bas['count']} "
               f"rest {bas['rest']} moving {bas['moving']} clusters {[(c['end'], c['count']) for c in bas['clusters']]}; "
               f"d0 0.1: ga->na {rs['ga_na']['end']} {rs['ga_na']['to_goal']}, na->ga {rs['na_ga']['end']} {rs['na_ga']['to_goal']}, "
               f"rest {rs['na_na']['to_goal']}, basin rest {rs['basin']['rest']} clusters {len(rs['basin']['clusters'])}")
    return data, summary


# ---------------------------------------------------------------- 20th session: the joint space of the three-joint arm

CSPACE3_STEP_DEG = 5  # plan item cspace3: a 5 degree grid over the joint limits, 69 x 61 x 61 poses
CSPACE3_SLICE_STEP_DEG = 1  # the two slices of the plane picture
CSPACE3_SAMPLES = 400  # grid poses whose MuJoCo distance is kept for the browser test
CSPACE3_DECK_P47 = {"cells": 5_832_000, "seconds": 5.8, "per_check_us": 1.0}  # deck path page 47: 3 joints, 2 degree cells


def arm3_planar_distances(lengths, radii, pillars, q) -> tuple[np.ndarray, np.ndarray]:
    """The two parts of lab_scene.CollisionChecker.distance in the plane: from the arm to the nearest pillar, and
    between the arm's own upper arm and wrist link (the checker takes the smaller one). The arm moves in a horizontal
    plane at the height of the pillars, so a capsule-cylinder distance is a segment-point distance minus both radii,
    and the upper arm-wrist pair a segment-segment distance minus both radii. q has shape (..., 3) in radians."""
    q = np.asarray(q, dtype=float)
    pts = [np.zeros((*q.shape[:-1], 2))]
    angle = np.zeros(q.shape[:-1])
    for i in range(3):
        angle = angle + q[..., i]
        pts.append(pts[-1] + lengths[i] * np.stack([np.cos(angle), np.sin(angle)], axis=-1))

    def seg_point(a, b, p):
        ab, ap = b - a, p - a
        t = np.clip((ap * ab).sum(-1) / (ab * ab).sum(-1), 0, 1)
        return np.linalg.norm(ap - t[..., None] * ab, axis=-1)

    def cross(u, v):
        return u[..., 0] * v[..., 1] - u[..., 1] * v[..., 0]

    def seg_seg(a, b, c, d):
        d1, d2 = cross(d - c, a - c), cross(d - c, b - c)
        d3, d4 = cross(b - a, c - a), cross(b - a, d - a)
        crossing = (d1 * d2 < 0) & (d3 * d4 < 0)
        best = np.minimum(np.minimum(seg_point(c, d, a), seg_point(c, d, b)),
                          np.minimum(seg_point(a, b, c), seg_point(a, b, d)))
        return np.where(crossing, 0.0, best)

    best = np.full(q.shape[:-1], np.inf)
    for x, y, r in pillars:
        p = np.array([x, y], dtype=float)
        for s in range(3):
            best = np.minimum(best, seg_point(pts[s], pts[s + 1], p) - radii[s] - r)
    return best, seg_seg(pts[0], pts[1], pts[2], pts[3]) - radii[0] - radii[2]


def make_cspace3(ctx: Context, out: Path) -> tuple[dict, str]:
    import time

    import mujoco

    lab = class_module(ctx, "lab_scene")
    sp = class_module(ctx, "sampling_planners")
    model = mujoco.MjModel.from_xml_string(lab.XML())
    radii = [float(model.geom(f"arm{i}").size[0]) for i in (1, 2, 3)]
    pillar = model.geom("pillar0")
    limits = np.rad2deg(lab.JOINT_LIMITS)
    axes = [np.arange(lo, hi + 1e-9, CSPACE3_STEP_DEG) for lo, hi in limits]
    shape = tuple(len(a) for a in axes)
    poses = np.stack(np.meshgrid(*axes, indexing="ij"), axis=-1).reshape(-1, 3)

    checker = ClassModule(lab.CollisionChecker(0.03), LAB_CHECKER)  # the class checker, one pose at a time
    t0 = time.perf_counter()
    dist = np.array([checker.distance(np.deg2rad(q)) for q in poses])
    seconds = time.perf_counter() - t0
    assert checker.n_checks == len(poses) == 69 * 61 * 61
    blocked, touch = dist < 0.03, dist < 0
    # the formula of the browser: equal to MuJoCo's distance except where an arm link is deep inside a pillar
    # (below -50 mm MuJoCo's convex solver estimates the depth, up to about 0.5 mm off); no pose changes side of
    # the 30 mm or the 0 mm line
    to_pillar, own_pair = arm3_planar_distances(lab.LINK_LENGTHS, radii, lab.PILLARS, np.deg2rad(poses))
    planar = np.minimum(to_pillar, own_pair)
    err = np.abs(planar - dist)
    shallow = dist > -0.05
    planar_err = {"max_mm": round(float(err.max()) * 1000, 4), "max_above_minus50_mm": round(float(err[shallow].max()) * 1000, 4),
                  "flips": int(((planar < 0.03) != blocked).sum() + ((planar < 0) != touch).sum())}
    assert err[shallow].max() < 1e-5 and planar_err["flips"] == 0, planar_err
    # poses that count only because the upper arm and the wrist link are close to each other, with every pillar farther
    # away than the limit: the elbow and the wrist are folded far to the same side, whatever the shoulder angle is
    own_only = {"blocked": int((blocked & (to_pillar >= 0.03)).sum()), "touch": int((touch & (to_pillar >= 0)).sum())}
    rng = np.random.default_rng(13)
    pick = np.sort(rng.choice(len(poses), CSPACE3_SAMPLES, replace=False))

    # the plan of b20_execute.py and lab_planner.plan(seed=0): RRT, then shortcut, with the 30 mm checker
    plan_checker = ClassModule(lab.CollisionChecker(0.03), LAB_CHECKER)
    plan_rng = np.random.default_rng(0)
    lo, hi = lab.JOINT_LIMITS[:, 0], lab.JOINT_LIMITS[:, 1]
    start, goal = lab.START_POSE, lab.GOAL_POSE
    raw, tree, _, iterations = sp.RRT(start, goal, plan_checker.segment_in_collision, lo, hi, plan_rng, step=0.3,
                                      max_iter=8000)
    short = sp.shortcut(raw, plan_checker.segment_in_collision, plan_rng)
    plan = {"iterations": int(iterations), "tree_n": len(tree), "raw_n": len(raw), "short_n": len(short),
            "path_rad": round(sp.path_length(short), 3), "raw_rad": round(sp.path_length(raw), 3),
            "checks": int(plan_checker.n_checks)}
    assert (plan["iterations"], plan["tree_n"], plan["raw_n"], plan["short_n"], plan["path_rad"]) == (1083, 596, 32, 5, 7.127)

    # the straight line of path2 page 128 and of b18_scene.py
    progress = np.linspace(0, 1, ARM3_LINE_POINTS)
    line_q = start + progress[:, None] * (goal - start)
    line_d = np.array([checker.distance(q) for q in line_q])
    deep = int(np.argmin(line_d))

    # b18_scene.py prints the limits, the clearance of start and goal and whether the straight line collides
    b18 = run_script(ctx.code, "b18_scene.py", ctx.font, patched=False)
    b18_lines = [line for line in b18["stdout"] if not line.startswith("저장:")]
    assert b18["returncode"] == 0 and len(b18_lines) == 4, b18
    assert b18_lines[1].endswith(f"팔과 기둥 사이 {line_d[0] * 1000:.0f}mm"), b18_lines
    assert b18_lines[2].endswith(f"팔과 기둥 사이 {line_d[-1] * 1000:.0f}mm") and b18_lines[3].endswith("True"), b18_lines

    # the plane picture: two slices of the (q1, q2) plane at the wrist angles of start and goal, at 1 degree
    s_axes = [np.arange(lo_, hi_ + 1e-9, CSPACE3_SLICE_STEP_DEG) for lo_, hi_ in limits[:2]]
    slices = {}
    for q3 in (float(np.rad2deg(start[2])), float(np.rad2deg(goal[2]))):
        grid = np.stack(np.meshgrid(*s_axes, indexing="ij"), axis=-1)
        qq = np.concatenate([grid, np.full((*grid.shape[:2], 1), q3)], axis=-1).reshape(-1, 3)
        d = np.array([checker.distance(np.deg2rad(q)) for q in qq]).reshape(grid.shape[:2])
        slices[q3] = d

    fig = plt.figure(figsize=(5.6, 6.0))
    grid_spec = fig.add_gridspec(2, 2, height_ratios=[1.15, 1])
    for col, (q3, d) in enumerate(slices.items()):
        ax = fig.add_subplot(grid_spec[0, col])
        shade = np.where(d < 0, 2, np.where(d < 0.03, 1, 0)).T
        ax.imshow(shade, origin="lower", extent=[limits[0][0] - 0.5, limits[0][1] + 0.5, limits[1][0] - 0.5,
                                                 limits[1][1] + 0.5], cmap="gray_r", vmin=0, vmax=2.6,
                  interpolation="nearest", aspect="auto")
        ax.plot(*np.rad2deg(line_q[:, :2]).T, "--", color="tab:purple", linewidth=1.2)
        ax.plot(*np.rad2deg(short[:, :2]).T, color="tab:green", linewidth=1.6)
        which, q = ("시작", start) if col == 0 else ("목표", goal)
        ax.plot(*np.rad2deg(q[:2]), "o", color="tab:blue" if col == 0 else "tab:red", markersize=6)
        # the goal sits at the lower end of a band: its name goes to the right, on a white patch, clear of the paths
        ax.annotate(which, np.rad2deg(q[:2]), textcoords="offset points", xytext=(-30, 5) if col == 0 else (6, -4),
                    fontsize=9, bbox=None if col == 0 else {"boxstyle": "round,pad=0.15", "fc": "white", "ec": "none",
                                                           "alpha": 0.85})
        ax.set(title=f"손목 q₃ = {q3:.0f}°의 단면", xlabel="어깨 q₁ (도)", xticks=[-170, -85, 0, 85, 170],
               yticks=[-150, -75, 0, 75, 150])
        if col == 0:
            ax.set_ylabel("팔꿈치 q₂ (도)")
        style_axes(ax)
    ax = fig.add_subplot(grid_spec[1, :])
    pct = progress * 100
    ax.fill_between(pct, -80, 200, where=line_d < 0.03, color="tab:pink", alpha=0.25, linewidth=0,
                    label="30mm 아래")
    ax.plot(pct, line_d * 1000, color="tab:purple", label="곧게 이은 선: 팔과 기둥 사이 거리")
    ax.axhline(30, color="gray", linestyle=":", linewidth=1)
    ax.axhline(0, color="k", linewidth=0.8)
    ax.plot(pct[deep], line_d[deep] * 1000, "o", color="tab:red", markersize=5)
    ax.annotate(f"{line_d[deep] * 1000:.1f}mm ({pct[deep]:.1f}%)", (pct[deep], line_d[deep] * 1000),
                textcoords="offset points", xytext=(8, -2), fontsize=8, color="tab:red")
    ax.set(xlim=(0, 100), ylim=(-80, 200), xlabel="진행 (%)", ylabel="거리 (mm)",
           title="시작 → 목표를 관절 공간에서 곧게 이으면")
    ax.legend(fontsize=7, loc="upper right")
    style_axes(ax)
    from matplotlib.lines import Line2D
    from matplotlib.patches import Patch

    handles = [Patch(color="0.62", label="여유 30mm보다 가까움"), Patch(color="0.25", label="닿음 (0mm 아래)"),
               Line2D([], [], color="tab:purple", linestyle="--", label="곧은 선 (q₁, q₂만)"),
               Line2D([], [], color="tab:green", label=f"지름길 경로 {plan['path_rad']}rad (q₁, q₂만)")]
    fig.legend(handles=handles, loc="lower center", ncol=2, fontsize=7, frameon=False)
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    fig.savefig(out / "img" / "cspace3.png", dpi=DPI)
    plt.close(fig)

    data = {
        "view": "cspace3", "session": 20, "deck": "path", "deck_pages": [18, 47, 75, 76, 77, 78],
        "path2_pages": [23, 24, 66, 121, 124, 125, 126, 127, 128, 129, 130],
        "class_files": ["lab_scene.py", "lab_planner.py", "sampling_planners.py", "b18_scene.py"],
        "arm": {"lengths": list(lab.LINK_LENGTHS), "radii": rounded(radii, 4), "base_z": lab.ARM_HEIGHT,
                "limits_deg": rounded(limits, 1), "start_deg": rounded(np.rad2deg(start), 1),
                "goal_deg": rounded(np.rad2deg(goal), 1)},
        "pillars": [{"xy": [x, y], "r": r} for x, y, r in lab.PILLARS],
        "pillar_z": [round(float(pillar.pos[2] - pillar.size[1]), 4), round(float(pillar.pos[2] + pillar.size[1]), 4)],
        "grid": {"step_deg": CSPACE3_STEP_DEG, "axes_deg": [[float(a[0]), float(a[-1])] for a in axes],
                 "shape": list(shape), "count": len(poses), "margin_m": 0.03,
                 "blocked_bits": bits_b64(blocked.reshape(shape)), "touch_bits": bits_b64(touch.reshape(shape)),
                 "blocked": int(blocked.sum()), "touch": int(touch.sum()), "own_pair_only": own_only,
                 "seconds": round(seconds, 1), "per_check_us": round(seconds / len(poses) * 1e6, 1),
                 "planar_vs_mujoco": planar_err},
        "samples": {"index": pick.tolist(), "dist_mm": rounded(dist[pick] * 1000, 4)},
        "plan": plan,
        "paths": {"raw_deg": rounded(np.rad2deg(raw), 3), "short_deg": rounded(np.rad2deg(short), 3)},
        "line": {"points": ARM3_LINE_POINTS, "min_dist_mm": round(float(line_d[deep] * 1000), 1),
                 "min_dist_t": round(float(progress[deep]), 3), "start_mm": round(float(line_d[0] * 1000), 1),
                 "goal_mm": round(float(line_d[-1] * 1000), 1),
                 "below_margin": [[round(float(progress[a]), 3), round(float(progress[b]), 3)]
                                  for a, b in runs_of(line_d < 0.03)],
                 "below_zero": [[round(float(progress[a]), 3), round(float(progress[b]), 3)] for a, b in runs_of(line_d < 0)],
                 "collides": bool(plan_checker.segment_in_collision(start, goal))},
        "deck_p47": CSPACE3_DECK_P47,
        "printed": {"b18_scene.py": b18_lines},
        "labels": {"q1": "어깨 q₁", "q2": "팔꿈치 q₂", "q3": "손목 q₃", "start": "시작", "goal": "목표",
                   "line": "곧은 선", "raw": "RRT 경로", "short": "지름길 경로", "blocked": "여유 30mm보다 가까움",
                   "touch": "닿음(0mm)", "slice": "자르는 면"},
        "title": "3관절 팔의 관절 공간: 부딪히는 자세의 덩어리",
        "caption": (f"20차시 실습 장면의 관절 공간(어깨 ±170°, 팔꿈치와 손목 ±150°)을 {CSPACE3_STEP_DEG}° 간격 "
                    f"{shape[0]} × {shape[1]} × {shape[2]} = {len(poses):,}자세로 나누어 수업 충돌 검사기(lab_scene.py의 "  # noqa: RUF001
                    f"CollisionChecker)의 거리로 잰 그림입니다. 덩어리는 여유 30mm보다 가까운 자세 {int(blocked.sum()):,}곳"
                    f"({blocked.mean() * 100:.1f}%)입니다. {int(blocked.sum()) - own_only['blocked']:,}곳은 팔이 기둥에 가까운 자세이고, "
                    f"{own_only['blocked']:,}곳은 팔꿈치와 손목이 같은 쪽으로 크게 접혀 위팔과 손목 마디가 서로 가까운 자세입니다. "
                    "뒤의 것은 어깨각과 상관없으므로, 상자의 앞쪽 아래와 뒤쪽 위에 어깨 축을 따라 길게 뻗은 두 벽으로 보입니다. "
                    "시작과 목표는 덩어리 밖에 있지만 곧은 선은 덩어리를 지나고, "
                    f"RRT 경로({len(raw)}점)와 지름길 경로({len(short)}점, {plan['path_rad']}rad)는 돌아갑니다. "
                    f"이 컴퓨터에서 자세 하나를 재는 데 약 {seconds / len(poses) * 1e6:.0f}마이크로초, 모두 {seconds:.1f}초 걸렸습니다"
                    "(잰 시간은 돌릴 때마다 조금 다릅니다)."),
        "alt": "어깨, 팔꿈치, 손목 각도의 상자 안에 여유 30mm보다 가까운 자세의 덩어리와 세 경로를 그린 3차원 그림",
    }
    summary = (f"cspace3: {len(poses)} poses in {seconds:.1f} s ({seconds / len(poses) * 1e6:.1f} us each), blocked "
               f"{int(blocked.sum())} ({blocked.mean() * 100:.1f}%), touch {int(touch.sum())}, planar vs MuJoCo "
               f"{planar_err}; plan {plan}; line {data['line']}")
    return data, summary


MAKERS = {"cspace": make_cspace, "bfs": make_bfs, "potential": make_potential, "potcut": make_potcut,
          "navfn": make_navfn, "inflate": make_inflate, "arm3": make_arm3, "sampling": make_sampling,
          "smooth": make_smooth, "armpot": make_armpot, "cspace3": make_cspace3}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--code", required=True, help="scratch copy of src/13-path-planning (committed version)")
    ap.add_argument("--views", default=",".join(ALL_VIEWS))
    ap.add_argument("--out", default=str(HERE))
    args = ap.parse_args()
    code, out = Path(args.code).resolve(), Path(args.out).resolve()
    if (code / ".git").exists() or "sesac/robotics/src" in code.as_posix():
        sys.exit("--code must be a scratch copy, not the course repository")
    (out / "data").mkdir(parents=True, exist_ok=True)
    (out / "img").mkdir(parents=True, exist_ok=True)
    font = korean_font()
    if font:
        plt.rcParams["font.family"] = font
    plt.rcParams["axes.unicode_minus"] = False
    work = Path(tempfile.mkdtemp(prefix="fig13-"))
    try:
        ctx = Context(code, work, font)
        for view in [v.strip() for v in args.views.split(",") if v.strip()]:
            data, summary = MAKERS[view](ctx, out)
            data["generator"] = {"script": "robotics/ch13/figures/gen_figures.py", "numpy": np.__version__,
                                 "matplotlib": matplotlib.__version__, "font": font}
            text = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
            (out / "data" / f"{view}.json").write_text(text, encoding="utf-8")
            png = out / "img" / f"{view}.png"
            print(f"{summary} | json {len(text.encode()) / 1024:.1f} KB, png {png.stat().st_size / 1024:.1f} KB")
    finally:
        shutil.rmtree(work, ignore_errors=True)
    print("OK")


if __name__ == "__main__":
    main()
