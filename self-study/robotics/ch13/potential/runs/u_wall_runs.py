"""Section 13.3 by numbers: the ball of b08_potential.py in the U-wall scene.

Run with the chapter 13 code (the class folder or its English rewrite):
    python -X utf8 u_wall_runs.py --code <folder>
Every number comes from the class functions potential(), negative_gradient(),
distance_to_wall() and limit_speed(); this script only calls them.
"""
import class_code
import numpy as np
from scipy.optimize import brentq

cc = class_code.load(class_code.code_folder_from_args())
scene, field, bot = cc.u_wall_scene, cc.potential_field, cc.pointbot
K, ETA, D0 = field.ATTRACTIVE_GAIN, field.REPULSIVE_GAIN, field.REPULSIVE_RANGE
START, GOAL = scene.START.copy(), scene.GOAL.copy()


def roll(start, period=0.01, seconds=60.0):
    """b08's loop: step along the speed-limited negative gradient. Returns all positions."""
    steps = round(seconds / period)
    position, path = np.array(start, dtype=float), [np.array(start, dtype=float)]
    for _ in range(steps):
        position = position + bot.limit_speed(field.negative_gradient(position)) * period
        path.append(position)
    return np.array(path)


def terms(position):
    """The two parts of U and of -grad U at one point, from the class formula."""
    d, outward = scene.distance_to_wall(position)
    u_att = 0.5 * K * np.sum((position - GOAL) ** 2)
    f_att = K * (GOAL - position)
    if d < D0:
        dd = max(d, 1e-3)
        u_rep = 0.5 * ETA * (1 / dd - 1 / D0) ** 2
        f_rep = ETA * (1 / dd - 1 / D0) / dd**2 * outward
    else:
        u_rep, f_rep = 0.0, np.zeros(2)
    return d, u_att, u_rep, f_att, f_rep


print(f"code: {cc.kind} ({cc.folder.name})")
print(f"gains: k = {K}, eta = {ETA}, d0 = {D0} m, speed limit {bot.MAX_SPEED} m/s")

print("\n[1] b08 again: 6000 steps of 0.01 s from", START)
path = roll(START)
end = path[-1]
d_end, u_att, u_rep, f_att, f_rep = terms(end)
print(f"end {end.round(6)}, to goal {np.linalg.norm(GOAL - end):.6f} m, to wall {d_end:.6f} m")
print(f"|-grad U| at the end {np.linalg.norm(field.negative_gradient(end)):.3e}")
print(f"U = {u_att:.6f} (bowl) + {u_rep:.6f} (hill) = {u_att + u_rep:.6f}; "
      f"class potential() = {field.potential(end):.6f}")
print(f"pull k(x_g - x) = {f_att.round(6)}, push = {f_rep.round(6)}, sum = {(f_att + f_rep).round(9)}")
fast = np.array([np.linalg.norm(field.negative_gradient(p)) > bot.MAX_SPEED for p in path[:-1]])
first_slow = int(np.argmin(fast))
print(f"steps at the speed limit: {int(fast.sum())} of {len(fast)}; "
      f"first step below it: {first_slow} (t = {first_slow * 0.01:.2f} s, x = {path[first_slow][0]:.4f})")
x_hist = path[:, 0]
for tol in (1e-2, 1e-3, 1e-6):
    idx = int(np.argmax(np.abs(x_hist - end[0]) < tol))
    print(f"first within {tol:g} m of the end x: t = {idx * 0.01:.2f} s")

print("\n[2] The balance on the line y = 1 (wall face x = 1.9, normal -x)")
print(" x      d      pull   push   net")
for x in np.arange(1.50, 1.851, 0.05):
    d, _, _, fa, fr = terms(np.array([x, 1.0]))
    print(f"{x:.2f}  {d:.3f}  {fa[0]:+.3f}  {fr[0]:+.3f}  {fa[0] + fr[0]:+.3f}")
x_star = brentq(lambda x: field.negative_gradient(np.array([x, 1.0]))[0], 1.55, 1.85, xtol=1e-14)
d_star, ua, ur, fa, fr = terms(np.array([x_star, 1.0]))
print(f"root of the x force: x* = {x_star:.9f}, d* = {d_star:.9f} m")
print(f"pull {fa[0]:.6f}, push {fr[0]:.6f}; U* = {ua:.6f} + {ur:.6f} = {ua + ur:.6f}")
print(f"b08's end minus x*: {end[0] - x_star:.2e} m")

print("\n[3] Curvature at the stop (central differences of the class potential, h = 1e-4)")
h = 1e-4
p0 = np.array([x_star, 1.0])
H = np.zeros((2, 2))
for i in range(2):
    for j in range(2):
        ei, ej = np.eye(2)[i] * h, np.eye(2)[j] * h
        H[i, j] = (field.potential(p0 + ei + ej) - field.potential(p0 + ei - ej)
                   - field.potential(p0 - ei + ej) + field.potential(p0 - ei - ej)) / (4 * h * h)
eig = np.linalg.eigvalsh(H)
lam_x = K + ETA * (1 / d_star**4 + 2 * (1 / d_star - 1 / D0) / d_star**3)
print(f"Hessian {H.round(4).tolist()}, eigenvalues {eig.round(4).tolist()}")
print(f"formula along x: k + eta*(1/d^4 + 2(1/d - 1/d0)/d^3) = {lam_x:.4f}; along y: k = {K}")
print(f"both eigenvalues > 0: a minimum, not a saddle -> {bool(np.all(eig > 0))}")
print(f"explicit step bound h < 2/lambda_max = {2 / eig.max():.4f} s; "
      f"b08 uses 0.01 s (h*lambda = {0.01 * eig.max():.3f})")

print("\n[4] The same roll with other step lengths (60 s each)")
print(" period  steps   end x      end y     x range last 10 s   first |x-x*|<1mm")
for period in (0.10, 0.08, 0.07, 0.05, 0.02, 0.01):
    p = roll(START, period=period)
    tail = p[-round(10 / period):, 0]
    hit = np.abs(p[:, 0] - x_star) < 1e-3
    first = f"{np.argmax(hit) * period:.2f} s" if hit.any() else "never"
    print(f" {period:.2f}   {len(p) - 1:5d}  {p[-1, 0]:.6f}  {p[-1, 1]:.6f}  "
          f"{tail.max() - tail.min():.6f} m          {first}")

print("\n[5] Four starts of the deck's lab18a (path2 p75), b08's walk, 60 s")
for s in ([0.0, 1.0], [0.0, 2.3], [1.5, 2.2], [2.5, 0.0]):
    p = roll(np.array(s))
    walls = min(scene.distance_to_wall(q)[0] for q in p)
    print(f"start {s}: end {p[-1].round(3)}, to goal {np.linalg.norm(GOAL - p[-1]):.3f} m, "
          f"closest to a wall {walls:.3f} m")

print("\n[6] Why 1/d0 is subtracted: jumps at d = d0 without it")
print(f"height jump 0.5*eta/d0^2 = {0.5 * ETA / D0**2:.4f}, force jump eta/d0^3 = {ETA / D0**3:.4f}")
for d in (0.39, 0.399, 0.4):
    u = 0.5 * ETA * (1 / d - 1 / D0) ** 2
    f = ETA * (1 / d - 1 / D0) / d**2
    print(f"d = {d}: hill {u:.6f}, push {f:.6f}")

print("\n[7] Free space: the speed limit makes the pull a cone beyond d* = v_max/k")
d_switch = bot.MAX_SPEED / K
print(f"d* = {d_switch} m")
for p in ([2.8, 1.0], [2.6, 1.3], [0.5, 2.3], [-0.4, 1.0]):
    p = np.array(p)
    rho = np.linalg.norm(p - GOAL)
    clipped = bot.limit_speed(K * (GOAL - p))
    cone = K * (GOAL - p) if rho <= d_switch else d_switch * K * (GOAL - p) / rho
    print(f"x = {p}, rho = {rho:.3f}: limit_speed(k(x_g - x)) = {clipped.round(6)}, "
          f"-grad of quadratic-then-cone = {cone.round(6)}, wall {scene.distance_to_wall(p)[0]:.3f} m")
