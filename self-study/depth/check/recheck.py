"""Independent recomputation for the page depth.html (stage depth:check).

Runs the class version of b11_depth_ambiguity.py from a scratch copy (git show HEAD:...) and derives every number the
page shows, without reading depth/data.json and without depth/gen_data.py. Writes mine.json next to this file.

    <python with numpy> -X utf8 check/recheck.py <folder with the class files>    (last line "OK: mine.json written")
"""
import contextlib
import io
import json
import math
import sys
from pathlib import Path

import numpy as np

CLASS_DIR = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(CLASS_DIR))

captured = io.StringIO()
with contextlib.redirect_stdout(captured):
    import b11_depth_ambiguity as b11          # the class script: importing it runs it and prints its five lines
from 카메라도구 import 카메라_만들기, 투영  # noqa: E402

ray, find = b11.광선, b11.길이로_찾기
P, S, E, Wr = b11.P, b11.어깨, b11.팔꿈치, b11.손목
A, B = 0.30, 0.27
out = {}


def px(P_, X):
    return 투영(P_, np.asarray(X, float)[None])[0]


def ang(u, v):
    return math.degrees(math.acos(max(-1.0, min(1.0, float(u @ v / np.linalg.norm(u) / np.linalg.norm(v))))))


def show(title):
    print("\n== " + title)


# ---------- 0. the printed lines ----------
lines = captured.getvalue().rstrip("\n").split("\n")
out["output"] = lines
show("class output")
print("\n".join(lines))
from 사람모델 import 위팔_길이, 아래팔_길이  # noqa: E402
assert (위팔_길이, 아래팔_길이) == (A, B)

# ---------- j. camera centre, the fibre over a pixel ----------
show("statement j: centre = null space of P, every C + t d gives the same pixel")
M, p = P[:, :3], P[:, 3]
C, d = ray(P, px(P, E))
print("C =", C, " P@[C,1] =", P @ np.append(C, 1.0))
assert np.allclose(C, [3.0, 0.0, 1.3], atol=1e-12) and np.allclose(P @ np.append(C, 1.0), 0, atol=1e-9)
assert abs(np.linalg.norm(d) - 1) < 1e-15
u_, s_, vt = np.linalg.svd(P)
null = vt[-1] / vt[-1][3]
assert np.allclose(null[:3], C, atol=1e-9), null
pix_e = px(P, E)
for t in (0.5, 1.0, 2.9, 3.0468, 10.0, 100.0):
    assert np.allclose(px(P, C + t * d), pix_e, atol=1e-8), t
# third row of P is the depth: M(C + t d) + p = t * M d, and (M d)[2] > 0, so t > 0 is "in front"
Md = M @ d
print("M d =", Md, " -> (M d)[2] =", Md[2], "(positive: t > 0 is in front); pixel from M d:", Md[:2] / Md[2])
assert Md[2] > 0
print("a point behind the camera (t = -1) gives the same quotient:", px(P, C - 1.0 * d), "but its depth is", (P @ np.append(C - d, 1))[2])
out["pixels"] = {"shoulder": px(P, S).tolist(), "elbow": pix_e.tolist(), "wrist": px(P, Wr).tolist()}
out["points"] = {"shoulder": S.tolist(), "elbow": E.tolist(), "wrist": Wr.tolist()}
print("pixels:", out["pixels"])

# ---------- e. two experiments: 30 cm and 10.45 cm ----------
show("statement e")
cands = find(S, C, d, A)
assert len(cands) == 2
pushed = E + 0.3 * d
e = {
    "cand_s": [float(np.linalg.norm(c - C)) for c in cands],
    "cand_from_shoulder": [float(np.linalg.norm(c - S)) for c in cands],
    "cand_pixel": [px(P, c).tolist() for c in cands],
    "cand_point": [c.tolist() for c in cands],
    "gap": float(np.linalg.norm(cands[1] - cands[0])),
    "pushed_s": float(np.linalg.norm(pushed - C)),
    "pushed_from_shoulder": float(np.linalg.norm(pushed - S)),
    "pushed_pixel": px(P, pushed).tolist(),
    "pushed_point": pushed.tolist(),
    "true_elbow_s": float(np.linalg.norm(E - C)),
}
e["stretch"] = e["pushed_from_shoulder"] - A
e["true_is_candidate"] = int(np.argmin([np.linalg.norm(c - E) for c in cands])) + 1
e["cand_arm_to_ray_deg"] = [ang(c - S, d) for c in cands]
out["e"] = e
for k, v in e.items():
    print(f"  {k}: {v}")
assert np.allclose(e["cand_pixel"], [pix_e, pix_e], atol=1e-8)
assert np.allclose(cands[1], E, atol=1e-12)

# ---------- k. the halved quadratic ----------
show("statement k: s^2 + 2 b s + c = 0, s = -b +- sqrt(b^2 - c); disc is the usual one divided by 4")
w = C - S
b = float(d @ w)
c = float(w @ w - A**2)
disc = b * b - c
roots = sorted(np.roots([1.0, 2 * b, c]).real)
print("b =", b, " c =", c, " disc =", disc, " usual discriminant (2b)^2 - 4c =", (2 * b) ** 2 - 4 * c, " /4 =", ((2 * b) ** 2 - 4 * c) / 4)
print("roots by numpy.roots:", roots, " by -b -+ sqrt:", [-b - math.sqrt(disc), -b + math.sqrt(disc)])
assert np.allclose(roots, e["cand_s"], atol=1e-9)
s0, h = -b, math.sqrt(float(w @ w) - b * b)
foot = C + s0 * d
half = math.sqrt(A * A - h * h)
print("s0 =", s0, " h =", h, " sqrt(a^2 - h^2) =", half, " foot =", foot, " |foot - S| =", np.linalg.norm(foot - S))
assert abs(disc - (A * A - h * h)) < 1e-12
out["elbow_ray"] = {"b": b, "disc": disc, "s0": s0, "h": h, "half_chord": half, "foot": foot.tolist(), "direction": d.tolist()}

# ---------- m. the triangle camera, shoulder, elbow (two sides and an angle not between them) ----------
show("statement m: SSA triangle")
D = float(np.linalg.norm(S - C))
gamma = ang(S - C, d)
print("D =", D, " gamma =", gamma, "deg")
bq, cq = -D * math.cos(math.radians(gamma)), D * D - A * A
tri = [-bq - math.sqrt(bq * bq - cq), -bq + math.sqrt(bq * bq - cq)]
print("law of cosines a^2 = s^2 + D^2 - 2 s D cos(gamma): s =", tri, " b = -D cos(gamma) =", bq)
assert np.allclose(tri, e["cand_s"], atol=1e-9) and abs(bq - b) < 1e-12
gamma_max = math.degrees(math.asin(A / D))
print("largest angle at the camera that still meets the sphere: asin(a / D) =", gamma_max, "deg; h = D sin(gamma) =", D * math.sin(math.radians(gamma)))
out["elbow_ray"].update({"camera_to_shoulder": D, "angle_at_camera_deg": gamma, "tangent_angle_deg": gamma_max,
                         "shoulder_depth_limit": A / math.sin(math.radians(gamma)),
                         "heading_deg": math.degrees(math.atan2(abs(d[1]), abs(d[0])))})
print("shoulder depth limit a / sin(gamma) =", out["elbow_ray"]["shoulder_depth_limit"], " heading of the ray seen from above =", out["elbow_ray"]["heading_deg"])

# ---------- a, n. four poses: same three pixels, same bone lengths ----------
show("statements a and n: four poses")
_, dw = ray(P, px(P, Wr))
poses, wrist_s_all = [], []
for k, cand in enumerate(cands):
    ws = find(cand, C, dw, B)
    ww = C - cand
    bb = float(dw @ ww)
    out.setdefault("wrist_groups", []).append({"b": bb, "disc": bb * bb - float(ww @ ww - B * B), "s0": -bb,
                                               "h": math.sqrt(float(ww @ ww) - bb * bb), "count": len(ws)})
    for j, wp in enumerate(ws):
        poses.append({"name": f"{k + 1}-{j + 1}", "elbow_s": float(np.linalg.norm(cand - C)), "wrist_s": float(np.linalg.norm(wp - C)),
                      "wrist_signed_s": float((wp - C) @ dw), "wrist": wp.tolist(), "upper": float(np.linalg.norm(cand - S)),
                      "fore": float(np.linalg.norm(wp - cand)), "to_true_wrist": float(np.linalg.norm(wp - Wr)),
                      "pix": [px(P, S).tolist(), px(P, cand).tolist(), px(P, wp).tolist()],
                      "elbow_angle_deg": ang(S - cand, wp - cand)})
for q in poses:
    print(" ", q["name"], "elbow s", round(q["elbow_s"], 6), "wrist s", round(q["wrist_s"], 6), "upper", q["upper"], "fore", q["fore"],
          "to true wrist cm", round(q["to_true_wrist"] * 100, 3), "wrist", np.round(q["wrist"], 4), "elbow angle", round(q["elbow_angle_deg"], 3))
assert len(poses) == 4
ref = poses[3]["pix"]
for q in poses:
    assert np.allclose(q["pix"], ref, atol=1e-7) and abs(q["upper"] - A) < 1e-9 and abs(q["fore"] - B) < 1e-9
    assert q["wrist_signed_s"] > 0
print("largest pixel difference among the four poses:", max(float(np.abs(np.array(q["pix"]) - np.array(ref)).max()) for q in poses))
six = e["cand_s"] + [q["wrist_s"] for q in poses]
out["poses"] = poses
out["s_range"] = [min(six), max(six)]
print("six distances:", six, " range", out["s_range"])
print("angle between elbow ray and wrist ray:", ang(d, dw), " wrist direction", dw)
out["wrist_ray"] = {"direction": dw.tolist(), "angle_to_elbow_ray_deg": ang(d, dw)}

# the flat drawing with the class angles: shoulder ray at 0, elbow ray at g1, wrist ray at g1 + g2 (plain trigonometry)
show("section 4: two planes laid flat")
g1, g2 = math.radians(gamma), math.radians(ang(d, dw))
flat_e = [D * math.cos(g1) - math.sqrt(A * A - (D * math.sin(g1)) ** 2), D * math.cos(g1) + math.sqrt(A * A - (D * math.sin(g1)) ** 2)]
flat_w = [[se * math.cos(g2) - math.sqrt(B * B - (se * math.sin(g2)) ** 2), se * math.cos(g2) + math.sqrt(B * B - (se * math.sin(g2)) ** 2)] for se in flat_e]
flat_six = flat_e + flat_w[0] + flat_w[1]
print("flat:", flat_six)
print("largest difference to 3D:", max(abs(x - y) for x, y in zip(flat_six, six)))
# what the flat drawing does not keep: the angle at the elbow (it joins two planes)
flat_pts_e = [np.array([se * math.cos(g1), se * math.sin(g1)]) for se in flat_e]
flat_ang = []
for k in range(2):
    for j in range(2):
        wpt = np.array([flat_w[k][j] * math.cos(g1 + g2), flat_w[k][j] * math.sin(g1 + g2)])
        flat_ang.append(ang(np.array([D, 0.0]) - flat_pts_e[k], wpt - flat_pts_e[k]))
print("elbow angle in the flat drawing:", np.round(flat_ang, 3), " in 3D:", [round(q["elbow_angle_deg"], 3) for q in poses])
plane1_n = np.cross(S - C, d)
plane2_n = np.cross(d, dw)
print("angle between the two planes (elbow problem, wrist problem):", ang(plane1_n, plane2_n), "deg")
out["unfolded"] = {"largest_difference": max(abs(x - y) for x, y in zip(flat_six, six)), "flat_elbow_angle_deg": flat_ang,
                   "plane_angle_deg": ang(plane1_n, plane2_n)}

# ---------- f against l: touch and through-the-shoulder, by numbers ----------
show("statements f and l: sweep of the upper arm in the plane (camera, shoulder, true elbow)")
e1 = (C - S) / np.linalg.norm(C - S)                   # from the shoulder towards the camera: psi = 0
t = (E - S) - ((E - S) @ e1) * e1
e2 = t / np.linalg.norm(t)
pix_s = px(P, S)


def arm_at(psi_deg):
    psi = math.radians(psi_deg)
    elbow = S + A * (math.cos(psi) * e1 + math.sin(psi) * e2)
    pixel = px(P, elbow)
    _, dd = ray(P, pixel)
    pts = find(S, C, dd, A)
    ww = C - S
    bb = float(dd @ ww)
    dsc = bb * bb - float(ww @ ww - A * A)
    return {"psi_deg": psi_deg, "length_px": float(np.linalg.norm(pixel - pix_s)), "count": len(pts),
            "gap": float(np.linalg.norm(pts[1] - pts[0])) if len(pts) == 2 else None, "disc": dsc,
            "h": math.sqrt(max(0.0, float(ww @ ww) - bb * bb)), "arm_to_ray_deg": ang(elbow - S, dd),
            "s": [float((q - C) @ dd) for q in pts], "angle_at_camera_deg": ang(S - C, dd)}


sweep = [arm_at(x) for x in range(0, 181, 15)]
for r in sweep:
    print(f"  psi {r['psi_deg']:5.1f}: screen {r['length_px']:7.3f} px, gap {r['gap'] * 100:7.3f} cm, disc {r['disc']:.6f}, arm to ray {r['arm_to_ray_deg']:.3f} deg, h {r['h']:.6f}")
psi_true = ang(E - S, C - S)
psi_tan = 90.0 - gamma_max
tr, tg = arm_at(psi_true), arm_at(psi_tan)
print("true pose: psi", psi_true, tr)
print("touch:     psi", psi_tan, tg)
fine = max((arm_at(x / 100) for x in range(0, 18001)), key=lambda r: r["length_px"])
print("longest on the screen on a 0.01 degree grid: psi", fine["psi_deg"], "length", fine["length_px"], "gap", fine["gap"], "arm to ray", fine["arm_to_ray_deg"])
thr = arm_at(0.0)
print("towards the camera: screen", thr["length_px"], "px, s", thr["s"], "gap", thr["gap"], "disc", thr["disc"], "arm to ray", thr["arm_to_ray_deg"])
# the ray through the shoulder, straight from the shoulder pixel
_, ds = ray(P, pix_s)
through = find(S, C, ds, A)
print("ray of the shoulder pixel: candidates at", [float(np.linalg.norm(q - C)) for q in through], "from the shoulder", [float(np.linalg.norm(q - S)) for q in through],
      "gap", float(np.linalg.norm(through[1] - through[0])), " D - a, D + a =", D - A, D + A)
# a ray that exactly touches, built in the plane from the tangent angle
dt = math.cos(math.radians(gamma_max)) * (-e1) + math.sin(math.radians(gamma_max)) * e2 * 1.0
dt = dt / np.linalg.norm(dt)
# pick the side on which the true elbow lies
if ang(dt, d) > ang(math.cos(math.radians(gamma_max)) * (-e1) - math.sin(math.radians(gamma_max)) * e2, d):
    dt = math.cos(math.radians(gamma_max)) * (-e1) - math.sin(math.radians(gamma_max)) * e2
wt = C - S
bt = float(dt @ wt)
touch_pt = C - bt * dt
print("touching ray: disc =", bt * bt - float(wt @ wt - A * A), " touch point from shoulder", np.linalg.norm(touch_pt - S), " arm to ray",
      ang(touch_pt - S, dt), "deg; (X - S).d =", float((touch_pt - S) @ dt), " class function returns", len(find(S, C, dt, A)), "points")
print("screen length at the touch point:", float(np.linalg.norm(px(P, touch_pt) - pix_s)), "px; true pose:", float(np.linalg.norm(pix_e - pix_s)), "px")
out["sweep"] = sweep
out["special"] = {"psi_true_deg": psi_true, "psi_tangent_deg": psi_tan, "true": tr, "tangent": tg, "longest": fine, "toward": thr,
                  "touch_arm_to_ray_deg": ang(touch_pt - S, dt), "touch_length_px": float(np.linalg.norm(px(P, touch_pt) - pix_s))}
# gap as a function of h: 2 sqrt(a^2 - h^2); screen length grows with h
for r in sweep:
    assert abs(r["gap"] - 2 * math.sqrt(max(0.0, A * A - r["h"] ** 2))) < 1e-7, r

# is "longest on the screen = touch" also true off this plane? Rotate the arm over the whole sphere and look
show("largest screen length over ALL directions of the upper arm (not only this plane)")
best = (0, None)
rng = np.random.default_rng(1)
dirs = rng.normal(size=(200000, 3))
dirs /= np.linalg.norm(dirs, axis=1)[:, None]
elbows = S + A * dirs
pixs = 투영(P, elbows)
lens = np.linalg.norm(pixs - pix_s, axis=1)
i = int(np.argmax(lens))
_, dbest = ray(P, pixs[i])
print("largest screen length among 200000 random directions:", lens[i], "px; arm to its ray:", ang(elbows[i] - S, dbest), "deg; in-plane touch:", tg["length_px"])
# the outline of the sphere on the screen: tangent rays in every plane through the camera and the shoulder
ax0 = -e1
perp1 = e2
perp2 = np.cross(ax0, perp1)
outline = []
for th in np.linspace(0, 2 * math.pi, 3601):
    dd = math.cos(math.radians(gamma_max)) * ax0 + math.sin(math.radians(gamma_max)) * (math.cos(th) * perp1 + math.sin(th) * perp2)
    tp = C + (D * math.cos(math.radians(gamma_max))) * dd
    outline.append(float(np.linalg.norm(px(P, tp) - pix_s)))
print("screen length at the touch, by plane: min", min(outline), "max", max(outline))
out["special"]["outline_px"] = [min(outline), max(outline)]

# ---------- l. a ray that misses: how far may the elbow pixel move ----------
show("statement l: moving the elbow pixel away from the shoulder pixel")
udir = (pix_e - pix_s) / np.linalg.norm(pix_e - pix_s)


def shifted(delta):
    pixel = pix_e + delta * udir
    _, dd = ray(P, pixel)
    pts = find(S, C, dd, A)
    ww = C - S
    bb = float(dd @ ww)
    return {"shift_px": delta, "count": len(pts), "disc": bb * bb - float(ww @ ww - A * A),
            "gap": float(np.linalg.norm(pts[1] - pts[0])) if len(pts) == 2 else None,
            "h": math.sqrt(float(ww @ ww) - bb * bb)}


lo, hi = 0.0, 2.0
for _ in range(200):
    mid = (lo + hi) / 2
    if shifted(mid)["disc"] >= 0:
        lo = mid
    else:
        hi = mid
print("limit:", lo, hi, " direction", udir, " screen length", float(np.linalg.norm(pix_e - pix_s)))
cases = [shifted(x) for x in (-2.0, -1.0, -0.5, 0.0, 0.5, 1.0, 2.0)]
for r in cases:
    print("  ", r)
out["pixel_shift"] = {"limit_px": lo, "cases": cases, "direction": udir.tolist()}
# other directions of the pixel error: the smallest shift (any direction) that makes the ray miss
worst = min(((lambda th: (next((x / 1000 for x in range(0, 5001) if (lambda dd: (float(dd @ (C - S))) ** 2 - float((C - S) @ (C - S) - A * A))(ray(P, pix_e + (x / 1000) * np.array([math.cos(th), math.sin(th)]))[1]) < 0), None), th))(th) for th in np.linspace(0, 2 * math.pi, 73)), key=lambda r: (r[0] is None, r[0]))
print("smallest missing shift over 72 directions (step 0.001 px):", worst[0], "px at", math.degrees(worst[1]), "deg; the direction away from the shoulder pixel is at",
      math.degrees(math.atan2(udir[1], udir[0])) % 360, "deg")

# ---------- h. the second camera ----------
show("statement h: a second camera")
P2 = 카메라_만들기([0.0, -3.0, 1.3], [0, 0, 1.2])
sec = [px(P2, cnd) for cnd in cands]
print("second camera at (0, -3, 1.3):", sec, " apart", float(np.linalg.norm(sec[1] - sec[0])), "px; front camera:", [px(P, cnd) for cnd in cands])
print("  shoulder", px(P2, S), " wrists", [px(P2, np.array(q["wrist"])) for q in poses], " pushed", px(P2, pushed))


def orbit_gap(phi_deg):
    f = math.radians(phi_deg)
    Q = 카메라_만들기([3 * math.cos(f), -3 * math.sin(f), 1.3], [0, 0, 1.2])
    return float(np.linalg.norm(px(Q, cands[1]) - px(Q, cands[0])))


grid = [x / 10 for x in range(0, 901)]
gaps = [orbit_gap(x) for x in grid]
imax = int(np.argmax(gaps))
first5 = next(x for x, g in zip(grid, gaps) if g > 5)
print("gap at 0:", gaps[0], " at 90:", gaps[-1], " largest:", gaps[imax], "at", grid[imax], "deg; first over 5 px:", first5, "deg; at 12:", orbit_gap(12), " at 13:", orbit_gap(13))
# finer
fine_grid = [x / 1000 for x in range(80000, 85001)]
fg = [orbit_gap(x) for x in fine_grid]
print("largest on a 0.001 degree grid:", max(fg), "at", fine_grid[int(np.argmax(fg))])
first5f = next(x / 1000 for x in range(12000, 14001) if orbit_gap(x / 1000) > 5)
print("first over 5 px on a 0.001 degree grid:", first5f)
# monotone up to the maximum?
assert all(gaps[i + 1] >= gaps[i] for i in range(imax)), "gap is not monotone before its maximum"
out["second_camera"] = {"elbow": [q.tolist() for q in sec], "elbow_gap_px": float(np.linalg.norm(sec[1] - sec[0])), "shoulder": px(P2, S).tolist(),
                        "wrist": [px(P2, np.array(q["wrist"])).tolist() for q in poses], "pushed": px(P2, pushed).tolist()}
out["orbit_summary"] = {"max_phi_deg": grid[imax], "max_gap_px": gaps[imax], "gap_at_90_px": gaps[-1], "first_over_5px_deg": first5,
                        "max_fine": [fine_grid[int(np.argmax(fg))], max(fg)], "first5_fine": first5f}
out["orbit_integer"] = {str(x): orbit_gap(x) for x in range(0, 91)}
# the reason for "a little before 90": the ray's heading seen from above
head = out["elbow_ray"]["heading_deg"]
print("heading of the elbow ray from the x axis, seen from above:", head, " -> viewed at right angles from phi =", 90 - head)
# test of that reason: mirror the candidates in the plane y = 0 (heading -8.34): where is the largest gap then?
mir = [cnd * np.array([1, -1, 1]) for cnd in cands]


def orbit_gap_m(phi_deg):
    f = math.radians(phi_deg)
    Q = 카메라_만들기([3 * math.cos(f), -3 * math.sin(f), 1.3], [0, 0, 1.2])
    return float(np.linalg.norm(px(Q, mir[1]) - px(Q, mir[0])))


gm = [orbit_gap_m(x / 10) for x in range(0, 1201)]
print("mirrored ray (heading the other way): largest gap", max(gm), "at", int(np.argmax(gm)) / 10, "deg (expected near", 90 + head, ")")
# and how much of the shift is perspective: gap by angle only (segment seen from far away, orthographic sideways view)
ortho = [abs(math.sin(math.radians(x / 10 + head))) for x in range(0, 901)]
print("orthographic model |sin(phi + heading)| is largest at", int(np.argmax(ortho)) / 10)

# ---------- g. what find_by_length does at the edges ----------
show("statement g: special cases of the class function (camera centre at the origin)")
O = np.zeros(3)


def case(name, start, direction, length):
    start, direction = np.array(start, float), np.array(direction, float)
    ww = O - start
    bb = float(direction @ ww)
    dsc = bb**2 - (np.sum(ww**2) - length**2)
    pts = find(start, O, direction, length)
    r = {"start": start.tolist(), "direction": direction.tolist(), "length": length, "b": bb, "disc": float(dsc), "count": len(pts),
         "points": [q.tolist() for q in pts], "s": [float(q @ direction / (direction @ direction)) for q in pts],
         "from_start": [float(np.linalg.norm(q - start)) for q in pts],
         "apart": float(np.linalg.norm(pts[1] - pts[0])) if len(pts) == 2 else None}
    print(f"  {name}: {r}")
    return r


g = {
    "behind_one": case("behind_one", [0.1, 0, 0], [1, 0, 0], 0.3),
    "behind_both": case("behind_both", [-1, 0, 0], [1, 0, 0], 0.3),
    "touch_equal": case("touch_equal", [3, 0.3, 0], [1, 0, 0], 0.3),
    "touch_negative": case("touch_negative", [1.26, 2.18, 0], [0.6, 0.8, 0], 0.3),
    "touch_positive": case("touch_positive", [2, 0.27, 0], [1, 0, 0], 0.27),
    "not_unit": case("not_unit", [3, 0, 0], [2, 0, 0], 0.3),
}
out["cases"] = g
# by hand: touch_negative: direction (0.6, 0.8), start (1.26, 2.18): s0 = 0.6*1.26 + 0.8*2.18 = 2.5; foot (1.5, 2.0); distance to start = hypot(0.24, -0.18) = 0.3
print("  touch_negative by hand: s0 =", 0.6 * 1.26 + 0.8 * 2.18, " foot = (1.5, 2.0), |foot - start| =", math.hypot(1.5 - 1.26, 2.0 - 2.18))
print("  touch_positive by hand: foot (2, 0, 0), |foot - start| = 0.27 exactly; class points apart", g["touch_positive"]["apart"])
print("  not_unit by hand: unit direction gives 3 -+ 0.3 = 2.7 and 3.3")
print("  class example: signed distances of the six roots:", [round(float((np.array(q) - C) @ d), 6) for q in e["cand_point"]], [round(q["wrist_signed_s"], 6) for q in poses])

# ---------- p. small remarks on the code ----------
show("statement p")
a_ = np.round(np.array([-0.0001, 0.0001]), 3)
print("  without + 0.0:", str(a_), "  with:", str(a_ + 0.0))
out["minus_zero"] = {"printed_without": str(a_), "printed_with": str(a_ + 0.0)}
print("  the rounded true elbow before '+ 0.0':", np.round(E, 3), " candidate 2:", np.round(cands[1], 3), " true wrist:", np.round(Wr, 3))
dw1 = ray(P, px(P, Wr))[1]
print("  wrist direction is the same in both passes of the loop:", bool(np.array_equal(dw1, dw)))

# ---------- section 7: size ratio; section 2: stretch ----------
show("section 7 and section 2")
out["size_ratio"] = e["cand_s"][1] / e["cand_s"][0]
print("  size ratio 3.0469 / 2.9423 =", out["size_ratio"], " depth along the optical axis of the two candidates:", [(P @ np.append(cnd, 1))[2] for cnd in cands],
      " ratio", (P @ np.append(cands[1], 1))[2] / (P @ np.append(cands[0], 1))[2])
print("  stretch of the pushed arm:", e["stretch"])

# ---------- the simplified side view of sections 1 to 4 (plain trigonometry, camera at the origin, shoulder 1 m away) ----------
show("side view: camera 1 m from the shoulder, focal 600 px")
F, DZ = 600.0, 1.0


def side_elbow(mark):
    g_ = math.atan2(mark, F)
    h_ = DZ * math.sin(g_)
    s0_ = DZ * math.cos(g_)
    if h_ > A + 1e-15:
        return {"gamma_deg": math.degrees(g_), "h": h_, "s0": s0_, "s": []}
    hc = math.sqrt(max(0.0, A * A - h_ * h_))
    return {"gamma_deg": math.degrees(g_), "h": h_, "s0": s0_, "s": [s0_ - hc, s0_ + hc] if hc > 1e-9 else [s0_]}


def side_poses(emark, wmark):
    ge, gw = math.atan2(emark, F), math.atan2(wmark, F)
    res = []
    el = side_elbow(emark)
    for k, se in enumerate(el["s"]):
        dlt = gw - ge
        hh = se * abs(math.sin(dlt))
        s0w = se * math.cos(dlt)
        if hh > B:
            continue
        hc = math.sqrt(B * B - hh * hh)
        for j, sw in enumerate([s0w - hc, s0w + hc]):
            if sw > 0:
                res.append((f"{k + 1}-{j + 1}", se, sw))
    return res


pl = {"tangent_mark": F * math.tan(math.asin(A / DZ)), "tangent_gamma_deg": math.degrees(math.asin(A / DZ)),
      "tangent_s": DZ * math.cos(math.asin(A / DZ))}
# the mark at which the gap equals the class gap: 2 sqrt(a^2 - h^2) = gap -> h = class h -> sin(gamma) = h / 1
pl["class_like_mark"] = F * math.tan(math.asin(h / DZ))
pl["class_like"] = side_elbow(pl["class_like_mark"])
for mk in (0, 60, 120, 185, 188, 189, 215, 220, 240):
    r = side_elbow(mk)
    print(f"  elbow mark {mk}: gamma {r['gamma_deg']:.4f}, h {r['h']:.6f}, s {['%.6f' % x for x in r['s']]}, gap {(r['s'][1] - r['s'][0]) * 100 if len(r['s']) == 2 else None}")
print("  tangent mark:", pl["tangent_mark"], " gamma", pl["tangent_gamma_deg"], " s", pl["tangent_s"])
print("  class-like mark:", pl["class_like_mark"], pl["class_like"], " gap", pl["class_like"]["s"][1] - pl["class_like"]["s"][0])
# default arm state: elbow 60, wrist 155; limits where poses vanish
el60 = side_elbow(60)
lim = [F * math.tan(math.atan2(60, F) + math.asin(B / se)) for se in el60["s"]]
pl["arm_default_limits"] = sorted(lim)
print("  default arm (60, 155):", side_poses(60, 155))
print("  limits (far elbow first):", sorted(lim), " poses at 193/194/195:", [len(side_poses(60, m)) for m in (193, 194, 195)], " at 318/319/320:", [len(side_poses(60, m)) for m in (318, 319, 320)],
      " at 0:", len(side_poses(60, 0)), " at 420:", len(side_poses(60, 420)))
# every integer state of the two sliders: which pose counts occur
counts = {}
for em in range(0, 241):
    for wm in range(0, 421):
        n = len(side_poses(em, wm))
        counts[n] = counts.get(n, 0) + 1
print("  pose counts over all integer slider states:", dict(sorted(counts.items())))
# section 2 figure: the point on the ray of mark 120
for s_ in (0.45, 1.05, 1.55):
    g_ = math.atan2(120, F)
    pt = (s_ * math.cos(g_), s_ * math.sin(g_))
    print(f"  ray figure s = {s_}: from shoulder {math.hypot(pt[0] - DZ, pt[1]):.3f} m, mark {F * pt[1] / pt[0]:.0f}")
out["planar"] = pl

out["env"] = {"python": sys.version.split()[0], "numpy": np.__version__}
Path(__file__).with_name("mine.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print("\nOK: mine.json written")
