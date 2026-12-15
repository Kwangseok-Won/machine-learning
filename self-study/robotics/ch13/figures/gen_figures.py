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
import sys
import tempfile
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import font_manager

HERE = Path(__file__).resolve().parent
ALL_VIEWS = ["cspace", "bfs", "potential", "potcut", "navfn", "inflate", "arm3"]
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

    checks = [(-20, 40), (85, 30), (40, 0), (110, -60), (-180, 0), (180, 180), (0, -90), (-135, 120)]
    elbows, tips = arm.관절_점들(np.deg2rad(np.array(checks, dtype=float)))
    fk = [{"q": list(q), "elbow": rounded(e, 6), "tip": rounded(t, 6)} for q, e, t in zip(checks, elbows, tips, strict=True)]

    data = {
        "view": "cspace", "session": 16, "deck": "path2", "deck_pages": [19, 20, 22, 24, 71],
        "class_files": ["팔공간.py", "두링크.py", "b03_cspace_arm.py", "표본계획.py", "b11_prm_rrt.py"],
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
    summary = (f"cspace: blocked {data['grid']['blocked_percent']}%, seams equal {seam_q1}/{seam_q2}, "
               f"straight {count} points {int(hits.sum())} hit, PRM {len(points)} points {n_edges} edges "
               f"{data['prm']['length_rad']} rad")
    return data, summary


# ---------------------------------------------------------------- 17th session: BFS wave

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
                    "물결은 벽 위아래로 갈라졌다가 목표 G에서 10걸음으로 만납니다. G에서 1씩 낮아지는 기둥을 "
                    "따라 내려가면 가장 짧은 길입니다."),
        "alt": "6행 10열 격자의 BFS 걸음 수를 기둥 높이로 나타낸 3차원 그림",
    }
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
    return data, f"bfs: {rows}x{cols}, goal {data['goal_steps']} steps, max {data['max_steps']}"


# ---------------------------------------------------------------- 18th session: potential field and distance field

def draw_walls(ax, walls) -> None:
    for x0, x1, y0, y1 in walls:
        ax.add_patch(plt.Rectangle((x0, y0), x1 - x0, y1 - y0, color="dimgray"))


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
        "class_files": ["퍼텐셜.py", "디귿장면.py", "b08_potential.py", "b09_navfn.py"],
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
        "class_files": ["퍼텐셜.py", "디귿장면.py", "점로봇.py", "b08_potential.py", "b09_navfn.py"],
        "sources": {
            "line": "퍼텐셜.퍼텐셜((x, 1.0)) for x = -0.5 + 0.001 k, k = 0..4000 (class function, committed code)",
            "bands": "points where 디귿장면.벽까지(p)[0] == 0, named by the rectangle of 디귿장면.벽들 that covers them",
            "stop": "b08_potential.py: 위치 after its 6000 steps; ring: its 둘레 (eight points 1 cm around), heights by 퍼텐셜()",
            "roll": "b09_navfn.py: 퍼텐셜_길, the same loop as b08_potential.py, positions 0.01 s apart (first 6 s kept)",
            "cross": "퍼텐셜.퍼텐셜((x_stop, y)) for y = -0.5 + 0.001 k, k = 0..3000",
            "lines": "퍼텐셜.퍼텐셜((x, c)) for c = -0.5 + 0.05 j and x = -0.5 + 0.0125 k; bands and dips from a 1 mm scan",
            "surface": "퍼텐셜.퍼텐셜((x, y)) on the 0.025 m grid of the potential view, shown as min(U, 4)",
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
        "class_files": ["b09_navfn.py", "격자탐색.py", "디귿장면.py"],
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
                    "이웃 중 가장 낮은 칸으로 한 칸씩 내려간 길로, 60걸음 3.704m입니다. 길은 목표에서 잠시 "
                    "멀어져 ㄷ자 밖으로 돌아갑니다. 벽에서 0.15m 안쪽 칸은 막은 칸이라 비워 두었습니다."),
        "alt": "ㄷ자 벽 장면의 거리장을 높이 면으로 나타내고 내리막 길을 그린 3차원 그림",
    }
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
        "class_files": ["지도준비.py", "격자도구.py", "주행데이터.py", "방장면.py", "b02_inflate.py"],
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
        "class_files": ["실습장면.py", "실습계획.py", "실행도구.py", "b20_execute.py"],
        "arm": {"lengths": list(scene.길이들), "radii": rounded(radii, 4), "base_z": scene.팔_높이,
                "limits_deg": rounded(np.rad2deg(scene.관절_한계), 1),
                "start_deg": rounded(np.rad2deg(scene.시작_자세), 1), "goal_deg": rounded(np.rad2deg(scene.목표_자세), 1)},
        "table": {"pos": rounded(table.pos, 4), "half": rounded(table.size, 4)},
        "pillars": [{"xy": [x, y], "r": r} for x, y, r in scene.기둥들],
        "pillar_z": [round(float(pillar.pos[2] - pillar.size[1]), 4), round(float(pillar.pos[2] + pillar.size[1]), 4)],
        "plan": dict(g["정보"]) | {"total_s": round(float(g["총시간"]), 3)},
        "runs": {"planned": run_frames(g["계획대로"], 10), "direct": run_frames(g["한번에"], 10)},
        "printed": {"b20_execute.py": printed},
        "labels": {"planned": "계획한 궤적", "direct": "한 번에 목표", "play": "재생", "pause": "멈춤",
                   "time": "시각", "dist": "팔과 기둥 사이", "start": "시작 자세", "goal": "목표 자세",
                   "contact": "기둥에 닿음"},
        "title": "기둥 사이로 팔 뻗기: 실행 기록 다시 보기",
        "caption": ("20차시 실습 장면을 MuJoCo 실행 기록(b20_execute.py)으로 다시 움직인 그림입니다. 계획한 궤적은 "
                    "RRT → 지름길 → 사다리꼴 시간을 따라 9.127초 동안 기둥과 35.2mm 넘게 떨어져 지나갑니다. "
                    "한 번에 목표를 준 팔은 0.06초쯤 (0.40, 0.12)에 선 기둥을 51.8mm 파고들었다가 빠져나옵니다. "
                    "반투명 팔은 그 순간의 목표 자세(ctrl)입니다. 팔의 자세는 0.02초마다 하나씩 골랐고, 닿은 순간은 "
                    "모두 넣었습니다. 손끝 자취(파랑은 계획한 궤적, 빨강은 한 번에 목표)는 0.002초마다 남은 기록에서 "
                    "3mm마다 한 점씩 이었습니다."),
        "alt": "탁자 위 기둥 세 개 사이에서 3관절 팔이 계획한 궤적과 한 번에 보낸 궤적을 따라 움직이는 3차원 그림",
    }
    planned, direct = data["runs"]["planned"], data["runs"]["direct"]
    summary = (f"arm3: planned {len(planned['t'])} frames min {planned['min_dist_mm']} mm, direct "
               f"{len(direct['t'])} frames min {direct['min_dist_mm']} mm at {direct['min_dist_t']} s, "
               f"plan {data['plan']}")
    return data, summary


MAKERS = {"cspace": make_cspace, "bfs": make_bfs, "potential": make_potential, "potcut": make_potcut,
          "navfn": make_navfn, "inflate": make_inflate, "arm3": make_arm3}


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
