"""Check the numbers of the chapter 13 figure data against the deck text (stage ch13:fig, run codex-1214, 2026-12-15).

Reads decks/data/path.json (the text of every slide, PDFium) and robotics/ch13/figures/data/*.json. For each
slide with a class run printed on it, the numbers are taken from the slide text with regular expressions and
compared with (a) the numbers the generator computed and (b) the lines the class code printed in the run that
the deck shows (the copy with the count line of arm_cspace.segment_in_collision patched). Last line OK on success.

Also reads decks/data/path2.json for page 128 (the straight line of the three-joint arm).

usage: python check_deck_numbers.py <self-study dir>    (from this folder: python check_deck_numbers.py ../../..)
"""
import json
import re
import sys
from pathlib import Path

root = Path(sys.argv[1])
deck = json.loads((root / "decks/data/path.json").read_text(encoding="utf-8"))
page = {n: deck["pages"][n - 1]["text"] for n in (20, 24, 36, 44, 45, 47, 51, 52, 55, 61, 67, 77, 79, 81)}
deck2 = json.loads((root / "decks/data/path2.json").read_text(encoding="utf-8"))
page2 = {n: deck2["pages"][n - 1]["text"] for n in (128,)}
fig = {k: json.loads((root / f"robotics/ch13/figures/data/{k}.json").read_text(encoding="utf-8"))
       for k in ("cspace", "bfs", "potential", "navfn", "sampling", "smooth", "arm3", "cspace3")}
fails, checks = [], 0


def ok(cond: bool, msg: str) -> None:
    global checks
    checks += 1
    if not cond:
        fails.append(msg)
        print("FAIL", msg)


def grab(n: int, pattern: str) -> tuple:
    m = re.search(pattern, page[n])
    ok(m is not None, f"page {n}: pattern {pattern!r} not found")
    return m.groups() if m else ()


def lines_on_page(n: int, printed: list[str]) -> None:
    """Every printed line of the class run stands on the slide as it is (blanks normalized)."""
    flat = re.sub(r"\s+", " ", page[n])
    for line in [x for x in printed if not x.startswith("저장:")]:  # the saved file name is not on the slide
        ok(re.sub(r"\s+", " ", line).strip() in flat, f"page {n}: printed line not on the slide: {line!r}")


# ---- page 24: the BFS table and the goal steps (b04_bfs_wave.py)
b = fig["bfs"]
rows = [r.split() for r in page[24].splitlines()[1:7]]
ok([[-1 if v == "#" else int(v) for v in r] for r in rows] == b["steps"], "page 24: BFS table = bfs.steps")
ok(int(grab(24, r"가장 적은 걸음 수: (\d+)")[0]) == b["goal_steps"], "page 24: goal steps")
lines_on_page(24, b["printed"]["b04_bfs_wave.py"])
# ---- page 36: the hole of the practice row
frm, to = grab(36, r'지도 셋째 줄 "([^"]+)" → "([^"]+)"')
ok((frm, to) == (b["hole"]["from"], b["hole"]["to"]), "page 36: the row with the hole")
# ---- page 20: the four poses of the practice
poses = [tuple(int(v.replace("−", "-")) for v in m) for m in re.findall(r"\(([−-]?\d+)°,\s*([−-]?\d+)°\)", page[20])]  # noqa: RUF001 (the slide writes a real minus sign)
ok(poses == [tuple(p["q"]) for p in fig["cspace"]["probe_poses"]["poses"]], f"page 20: probe poses {poses}")
# ---- page 44: where the ball stops (b08_potential.py)
p = fig["potential"]
x, y, to_goal, to_wall = grab(44, r"60초 뒤 위치 \[([\d.]+) ([\d.]+)\s*\], 목표까지 ([\d.]+)m, 벽까지 ([\d.]+)m")
ok(abs(float(x) - p["stop"]["xy"][0]) < 5e-4 and abs(float(y) - p["stop"]["xy"][1]) < 5e-4, "page 44: stop")
ok(float(to_goal) == p["stop"]["to_goal"] and float(to_wall) == p["stop"]["to_wall"], "page 44: to goal, to wall")
u_here, u_ring = grab(44, r"그 자리 ([\d.]+), 둘레 1cm 중 가장 낮은 곳 ([\d.]+)")
ok(float(u_here) == p["stop"]["U"], "page 44: U at the stop")
e0 = p["explore"]["deck_starts"][0]
ok(round(e0["U"], 5) == float(u_here) and round(e0["to_goal"], 3) == float(to_goal), "page 44: explore walk from (0, 1)")
lines_on_page(44, p["printed"]["b08_potential.py"][:1])
# ---- page 55: the starts of the practice
starts = [tuple(float(v) for v in m) for m in re.findall(r"\(([\d.]+), ([\d.]+)\)", page[55])[:3]]
ok(starts == [tuple(r["start"]) for r in p["explore"]["deck_starts"][1:]], f"page 55: starts {starts}")
nums = re.findall(r"표본 수를 (\d+), (\d+)", page[55]) + re.findall(r"걸음을 ([\d.]+), ([\d.]+)로", page[55])
ok(nums == [("30", "100"), ("0.1", "0.4")], f"page 55: PRM samples and RRT steps {nums}")
s = fig["sampling"]["runs"]["patched"]
ok(sorted(s["prm"]) == ["100", "30", "300"] and sorted(s["rrt"]) == ["0.1", "0.2", "0.4"], "page 55: precomputed runs")
# ---- page 45: the descent of the distance field (b09_navfn.py)
n = fig["navfn"]
steps, length = grab(45, r"(\d+)걸음 만에 목표 칸 도착, 길이 ([\d.]+)m")
ok(int(steps) == n["path"]["steps"] == n["descents"][0]["steps"], "page 45: steps")
ok(float(length) == n["path"]["length_m"] == round(n["descents"][0]["length_m"], 3), "page 45: length")
ok(float(grab(45, r"남은 거리' ([\d.]+)m")[0]) == n["start_remaining_m"], "page 45: remaining at the start")
lines_on_page(45, n["printed"]["b09_navfn.py"])
# ---- page 51: three planners (b11_prm_rrt.py, the deck's run)
c = fig["cspace"]
hit, straight = grab(51, r"곧게 이으면 부딪히는가\? (\w+), 곧은 거리 ([\d.]+)rad")
ok(hit == "True" and float(straight) == round(fig["sampling"]["straight"]["length_rad"], 3) == c["straight"]["length_rad"], "page 51: straight")
pts, edges, plen = grab(51, r"PRM : 점 (\d+)개, 간선 (\d+)개, 경로 ([\d.]+)rad")
prm = s["prm"]["300"]
ok((int(pts), int(edges), float(plen)) == (prm["n_points"], prm["n_edges"], round(prm["length_rad"], 3)), "page 51: PRM")
it, npt, rlen = grab(51, r"RRT : (\d+)번 뽑아 나무 점 (\d+)개, 경로 ([\d.]+)rad")
rrt = s["rrt"]["0.2"]
ok((int(it), int(npt), float(rlen)) == (rrt["iterations"], rrt["n_points"], round(rrt["length_rad"], 3)), "page 51: RRT")
star = grab(51, r"500번째 (\S+), 1000번째 ([\d.]+), 2000번째 ([\d.]+), 3000번째 ([\d.]+)rad")
marks = {m["iteration"]: m["best"] for m in s["star"]["marks"]}
ok(star[0] == "inf" and marks[500] is None, "page 51: RRT* at 500")
ok([float(v) for v in star[1:]] == [round(marks[k], 3) for k in (1000, 2000, 3000)], "page 51: RRT* at 1000, 2000, 3000")
lines_on_page(51, fig["sampling"]["printed"]["b11_prm_rrt.py (patched)"])
# the run as it is on this computer differs from the slide (the count line); that difference is the reason for the patch
cl = fig["sampling"]["runs"]["class"]["rrt"]["0.2"]
ok((cl["iterations"], cl["n_points"]) != (int(it), int(npt)), "page 51: the class run differs from the slide (patched copy needed)")
# ---- page 52: twenty seeds (b12_rrt_seeds.py)
lo, hi = grab(52, r"뽑은 횟수 (\d+)~(\d+)번")
l0, l1, mean = grab(52, r"경로 길이 ([\d.]+)~([\d.]+)rad \(평균 ([\d.]+)\)")
below = grab(52, r"아래로 돌아간 경로: (\d+)개")[0]
st = s["seed_stats"]
ok([int(lo), int(hi)] == st["iterations"] and float(l0) == round(st["min"], 2) and float(l1) == round(st["max"], 2), "page 52: ranges")
ok(float(mean) == round(st["mean"], 2) and int(below) == st["below"], "page 52: mean and the paths below")
lines_on_page(52, fig["sampling"]["printed"]["b12_rrt_seeds.py (patched)"])
# ---- page 61: shortcut and splines (b13_smooth.py, the deck's run)
m = fig["smooth"]
v35, l35 = grab(61, r"RRT 그대로: 꼭짓점 (\d+)개, 길이 ([\d.]+)rad")
ok((int(v35), float(l35)) == (m["rrt"]["vertices"], round(m["rrt"]["length_rad"], 3)), "page 61: RRT as it is")
v4, l4 = grab(61, r"지름길 뒤: 꼭짓점 (\d+)개, 길이 ([\d.]+)rad")
ok((int(v4), float(l4)) == (m["shortcut"]["vertices"], round(m["shortcut"]["length_rad"], 3)), "page 61: shortcut")
sl, sc = grab(61, r"스플라인: 길이 ([\d.]+)rad, 가장 좁은 여유 (-?[\d.]+)mm")
r0, rn = m["rounds"][0], m["rounds"][-1]
ok(float(sl) == round(r0["length_rad"], 3) and float(sc) == round(r0["min_clearance_mm"], 1), "page 61: spline")
al, ac = grab(61, r"안전 스플라인: 길이 ([\d.]+)rad, 가장 좁은 여유 (-?[\d.]+)mm")
ok(float(al) == round(rn["length_rad"], 3) and float(ac) == round(rn["min_clearance_mm"], 1), "page 61: safe spline")
k, w0, w1 = grab(61, r"가운데 점 넣기 (\d+)번 만에 안전: 경유점 (\d+)개 → (\d+)개")
ok((int(k), int(w0), int(w1)) == (m["safe_rounds"], r0["n_waypoints"], rn["n_waypoints"]), "page 61: rounds and waypoints")
ok(int(w1) == (int(w0) - 1) * 2 ** int(k) + 1, "page 61: (4 - 1) x 2^3 + 1")
lines_on_page(61, m["printed"]["b13_smooth.py (patched)"][:5])
ok(m["class_run"]["b13_smooth.py"]["returncode"] == 1, "page 61: the class run stops on this computer")
# ---- page 67: the tip path and det J (b16_fk_path.py, the deck's run)
t1, t2 = grab(67, r"손끝이 지나간 길 ([\d.]+)m \(시작과 끝 손끝 사이 곧은 거리 ([\d.]+)m\)")
t3 = grab(67, r"가장 가까울 때 ([\d.]+)m")[0]
dj, el = grab(67, r"가장 작을 때 ([\d.]+) \(팔꿈치 ([\d.]+)도\)")
tip = m["tip"]
ok([float(t1), float(t2), float(t3)] == [round(tip["length_m"], 3), round(tip["straight_m"], 3), round(tip["closest_m"], 3)], "page 67: tip")
ok(float(dj) == round(tip["detj_min"], 4) and float(el) == tip["detj_elbow_deg"], "page 67: det J")
lines_on_page(67, m["printed"]["b16_fk_path.py (patched)"][:3])

# ---- page 77: the scene of session 20 (b18_scene.py) and the three-joint joint space (cspace3)
c3, a3 = fig["cspace3"], fig["arm3"]
lines_on_page(77, c3["printed"]["b18_scene.py"])
lim = grab(77, r"관절 한계\(도\): (\[\[.*?\]\])")[0]
ok(json.loads(lim) == c3["arm"]["limits_deg"] == c3["grid"]["axes_deg"], "page 77: joint limits = the box of cspace3")
s_mm, g_mm = grab(77, r"팔과 기둥 사이 (\d+)mm\s*목표 자세 .*?팔과 기둥 사이 (\d+)mm")
# the data keep 0.1 mm (82.5); the class prints the unrounded distance with :.0f, which gives 83
ok(abs(int(s_mm) - c3["line"]["start_mm"]) <= 0.5 and abs(int(g_mm) - c3["line"]["goal_mm"]) <= 0.5, f"page 77: 179 and 83 mm vs {c3['line']['start_mm']}, {c3['line']['goal_mm']}")
ok("True" in page[77] and c3["line"]["collides"], "page 77: the straight line collides")
# ---- page 47: three joints, 2 degree cells (the deck's count, set beside our measured time)
cells, secs = grab(47, r"3 (\d+)만 [\d.]+MB ([\d.]+)초")
ok(int(cells) * 10000 == round(c3["deck_p47"]["cells"], -4) and float(secs) == c3["deck_p47"]["seconds"], "page 47: 583만 cells, 5.8 s")
ok(c3["deck_p47"]["cells"] == 180 ** 3, "page 47: 180^3 cells")
# ---- page 79: the plan and the two runs of b20_execute.py (collision checks: 12219 on the slide, 12231 here)
it, tn, rv, sv, pl, ck, tt = grab(79, r"RRT 반복 (\d+), 나무 점 (\d+), RRT 꼭짓점 (\d+), 지름길 꼭짓점 (\d+), 경로 길이\(rad\) ([\d.]+),\s*충돌 검사 (\d+) / 걸리는 시간 ([\d.]+)초")
P = a3["plan"]
ok([int(it), int(tn), int(rv), int(sv), float(pl), float(tt)] == [P["RRT iterations"], P["tree points"], P["RRT vertices"],
                                                                     P["shortcut vertices"], P["path length (rad)"], P["total_s"]],
   "page 79: plan")
ok(int(ck) == 12219 and P["collision checks"] == 12231,
   "page 79: collision checks 12219 on the slide, 12231 in our run (last-digit difference, STATE.md, 검사 (ch13:check))")
ok([c3["plan"][k] for k in ("iterations", "tree_n", "raw_n", "short_n", "path_rad")] == [int(it), int(tn), int(rv), int(sv), float(pl)], "page 79: plan of cspace3")
for line in a3["printed"]["b20_execute.py"][1:4]:
    ok(re.sub(r"\s+", " ", line).strip() in re.sub(r"\s+", " ", page[79]), f"page 79: printed line on the slide: {line!r}")
# ---- page 81: the lag and its estimate kv * qd / kp
lag = grab(81, r"가장 클 때 \[([\d.]+) ([\d.]+) ([\d.]+)\]도")
ok([float(v) for v in lag] == a3["runs"]["planned"]["lag_max_deg"], "page 81: lag [1.85 0.55 0.22]")
kv, qd, kp, est_rad, est_deg = grab(81, r"대입\(어깨\): ([\d.]+) × ([\d.]+) ÷ (\d+) = ([\d.]+)rad ≈ ([\d.]+)도")  # noqa: RUF001
E = a3["lag_example"]
ok(float(kv) == round(a3["kv"]["50"][0], 3) and float(qd) == round(E["qd"][0], 3) and int(kp) == 50, "page 81: kv, qd, kp")
ok(float(est_deg) == round(E["estimate_deg"][0], 1), f"page 81: estimate {est_deg} vs {E['estimate_deg'][0]}")
kvs = grab(81, r"kv가 가장 크다\(([\d.]+) / ([\d.]+) / ([\d.]+)\)")
ok([float(v) for v in kvs] == [round(v, 3) for v in a3["kv"]["50"]], "page 81: kv of the three joints")
# ---- path2 page 128: the straight line measured at 201 poses (the slide rounds 66.5 % to 66 % and 81.5 % to 82 %)
t128 = page2[128]
deep, at = re.search(r"가장 깊이 ([−-][\d.]+)mm", t128), re.search(r"진행 (\d+)%", t128)  # noqa: RUF001
band = re.search(r"\((\d+)~(\d+)%\)", t128)
S = a3["runs"]["straight"]
ok(deep and float(deep.group(1).replace("−", "-")) == S["min_dist_mm"] == c3["line"]["min_dist_mm"], "path2 page 128: deepest -62.7 mm")  # noqa: RUF001
ok(at and int(at.group(1)) == round(S["min_dist_t"] * 100), "path2 page 128: 66 % (66.5 rounded half to even)")
ok(band and (int(band.group(1)), int(band.group(2))) == (round(S["below_margin"][0][0] * 100), round(S["below_margin"][-1][1] * 100)),
   f"path2 page 128: 17~82 % = first entry and last exit below 30 mm {S['below_margin']}")
ok("201곳" in t128 and S["steps"] == 201, "path2 page 128: 201 poses")

print(f"{checks} checks, {len(fails)} failed")
if fails:
    sys.exit(1)
print("OK: deck path pages 20, 24, 36, 44, 45, 47, 51, 52, 55, 61, 67, 77, 79, 81 and path2 page 128")
