"""A potential field for the class two-link arm, after Modern Robotics 10.6.3.

Run with the chapter 13 code (the class folder or its English rewrite):
    python -X utf8 arm_potential.py --code <folder> [--range <d0>] [--eta <eta>] [--png <file>]
The class code has no arm potential; this run builds one from class parts only:
arm_points() and the link lengths (two_link), the three round obstacles, the link
radius and clearance() (arm_cspace), and the gains of potential_field (k, eta, d0).
- pull in joint space: k (q_goal - q), as Modern Robotics' F_goal with K = k I
- push at four control points (middle and end of each link): the class hill
  eta/2 (1/d - 1/d0)^2 on the distance d from the point to each obstacle's surface
  (centre distance - radius - link radius), turned into joint torques by J_i^T
- motion: q_dot = F(q) limited to 1 rad/s, 0.01 s steps for 60 s (Modern Robotics
  (10.5); the joint speed limit plays the part of b08's 0.5 m/s)
Joint angles are not wrapped: the square [-pi, pi]^2, as the class planners use it.
"""
import sys

import class_code
import numpy as np

cc = class_code.load(class_code.code_folder_from_args())
L1, L2 = cc.two_link.UPPER_ARM, cc.two_link.FOREARM
OBSTACLES = np.asarray(cc.arm_cspace.OBSTACLES, dtype=float)
LINK_RADIUS = cc.arm_cspace.LINK_RADIUS
K, ETA, D0 = (cc.potential_field.ATTRACTIVE_GAIN, cc.potential_field.REPULSIVE_GAIN,
              cc.potential_field.REPULSIVE_RANGE)
if "--range" in sys.argv:          # optional: another range of influence d0 (m) for the hill
    D0 = float(sys.argv[sys.argv.index("--range") + 1])
if "--eta" in sys.argv:            # optional: another push gain eta
    ETA = float(sys.argv[sys.argv.index("--eta") + 1])
FRACTIONS = ((0, 0.5), (0, 1.0), (1, 0.5), (1, 1.0))   # (link, fraction along it)
NAMES = ("upper arm middle", "elbow", "forearm middle", "tip")
SPEED_LIMIT, PERIOD, STEPS = 1.0, 0.01, 6000
POSE_A, POSE_B = np.deg2rad([-20.0, 40.0]), np.deg2rad([85.0, 30.0])   # poses ga and na of b11


def control_points(q):
    """Positions (4 x 2) and Jacobians (4 x 2 x 2) of the control points, batched over q (... x 2)."""
    q = np.asarray(q, dtype=float)
    s1, c1 = np.sin(q[..., 0]), np.cos(q[..., 0])
    s12, c12 = np.sin(q[..., 0] + q[..., 1]), np.cos(q[..., 0] + q[..., 1])
    zero = np.zeros_like(s1)
    points, jacobians = [], []
    for link, s in FRACTIONS:
        if link == 0:
            p = np.stack([s * L1 * c1, s * L1 * s1], axis=-1)
            jac = np.stack([np.stack([-s * L1 * s1, zero], -1), np.stack([s * L1 * c1, zero], -1)], -2)
        else:
            p = np.stack([L1 * c1 + s * L2 * c12, L1 * s1 + s * L2 * s12], axis=-1)
            jac = np.stack([np.stack([-L1 * s1 - s * L2 * s12, -s * L2 * s12], -1),
                            np.stack([L1 * c1 + s * L2 * c12, s * L2 * c12], -1)], -2)
        points.append(p)
        jacobians.append(jac)
    return np.stack(points, axis=-2), np.stack(jacobians, axis=-3)


def surface_distances(points):
    """Distance from every control point to every obstacle surface, and the unit vectors."""
    vec = points[..., :, None, :] - OBSTACLES[:, :2]            # ... x 4 x 3 x 2
    centre = np.linalg.norm(vec, axis=-1)
    return centre - OBSTACLES[:, 2] - LINK_RADIUS, vec / centre[..., None]


def potential(q, goal):
    q = np.asarray(q, dtype=float)
    points, _ = control_points(q)
    d, _ = surface_distances(points)
    dd = np.maximum(d, 1e-3)
    hill = np.where(d < D0, 0.5 * ETA * (1 / dd - 1 / D0) ** 2, 0.0)
    return 0.5 * K * np.sum((q - goal) ** 2, axis=-1) + hill.sum(axis=(-1, -2))


def force(q, goal):
    """-grad U: k (q_goal - q) + sum over points and obstacles of J_i^T F'_ij."""
    q = np.asarray(q, dtype=float)
    points, jacobians = control_points(q)
    d, unit = surface_distances(points)
    dd = np.maximum(d, 1e-3)
    size = np.where(d < D0, ETA * (1 / dd - 1 / D0) / dd**2, 0.0)  # ... x 4 x 3
    linear = (size[..., None] * unit).sum(axis=-2)                  # ... x 4 x 2, force at each point
    torque = np.einsum("...pij,...pi->...j", jacobians, linear)     # J^T F'
    return K * (goal - q) + torque


def roll(starts, goal):
    q = np.array(starts, dtype=float)
    lowest = np.full(q.shape[:-1], np.inf)
    for _ in range(STEPS):
        f = force(q, goal)
        size = np.linalg.norm(f, axis=-1, keepdims=True)
        q = q + np.where(size > SPEED_LIMIT, f * SPEED_LIMIT / np.maximum(size, 1e-12), f) * PERIOD
        lowest = np.minimum(lowest, cc.arm_cspace.clearance(q))
    return q, lowest


def hessian(q, goal, h=1e-4):
    hess = np.zeros((2, 2))
    for i in range(2):
        for j in range(2):
            ei, ej = np.eye(2)[i] * h, np.eye(2)[j] * h
            hess[i, j] = (potential(q + ei + ej, goal) - potential(q + ei - ej, goal)
                          - potential(q - ei + ej, goal) + potential(q - ei - ej, goal)) / (4 * h * h)
    return hess


def report(name, start, goal):
    end, lowest = roll(start[None], goal)
    end, lowest = end[0], float(lowest[0])
    ring = [end + 0.01 * np.array([np.cos(a), np.sin(a)]) for a in np.linspace(0, 2 * np.pi, 8, endpoint=False)]
    higher = all(potential(r, goal) > potential(end, goal) for r in ring)
    eig = np.linalg.eigvalsh(hessian(end, goal))
    points, _ = control_points(end)
    d, _ = surface_distances(points)
    print(f"{name}: end {np.rad2deg(end).round(2)} deg, {np.linalg.norm(goal - end):.3f} rad from the goal, "
          f"|F| {np.linalg.norm(force(end, goal)):.1e}")
    print(f"  U(end) {potential(end, goal):.5f}, U(goal) {potential(goal, goal):.5f}; ring of 0.01 rad all higher: "
          f"{higher}; Hessian eigenvalues {eig.round(3).tolist()}")
    print(f"  lowest class clearance on the way {lowest:.4f} m; clearance at the end "
          f"{float(cc.arm_cspace.clearance(end)):.4f} m")
    i, j = np.unravel_index(np.argmin(d), d.shape)
    print(f"  nearest control point at the end: {NAMES[i]} to obstacle {j} {OBSTACLES[j].tolist()}, {d[i, j]:.4f} m")
    pull = K * (goal - end)
    print(f"  pull k(q_goal - q) = {pull.round(4).tolist()}, push sum J^T F' = {(force(end, goal) - pull).round(4).tolist()}")
    return end


print(f"code: {cc.kind} ({cc.folder.name}); k = {K}, eta = {ETA}, d0 = {D0} m, links {L1}, {L2} m")

# Checks: tip Jacobian equals the class jacobian2, all Jacobians equal finite differences of
# arm_points, and force() is -grad potential()
rng = np.random.default_rng(0)
checked = 0
for q in rng.uniform(-np.pi, np.pi, size=(60, 2)):
    pts, jac = control_points(q)
    if surface_distances(pts)[0].min() < 0.01:
        continue            # inside the 1e-3 floor the class formula's force is not the slope
    checked += 1
    base, elbow, tip = cc.two_link.arm_points(q)
    assert np.allclose(pts[1], elbow) and np.allclose(pts[3], tip) and np.allclose(jac[3], cc.two_link.jacobian2(q))
    h = 1e-6
    for col in range(2):
        e = np.eye(2)[col] * h
        assert np.allclose((control_points(q + e)[0] - control_points(q - e)[0]) / (2 * h), jac[..., col], atol=1e-6)
    g = rng.uniform(-np.pi, np.pi, size=2)
    numeric = -np.array([(potential(q + e, g) - potential(q - e, g)) / (2 * 1e-6) for e in np.eye(2) * 1e-6])
    assert np.allclose(numeric, force(q, g), rtol=1e-4, atol=1e-4), (q, numeric, force(q, g))
print(f"checks on {checked} random free poses: control-point Jacobians, tip = jacobian2, force = -grad U: passed")
print(f"clearance at ga {float(cc.arm_cspace.clearance(POSE_A)):.4f} m, at na {float(cc.arm_cspace.clearance(POSE_B)):.4f} m; "
      f"straight line ga-na collides: {cc.arm_cspace.segment_in_collision(POSE_A, POSE_B)}")

print()
report("ga -> na", POSE_A, POSE_B)
report("na -> ga", POSE_B, POSE_A)
rest = report("na -> na (start at the goal)", POSE_B, POSE_B)

print("\nbasin of na: starts every 10 deg on [-180, 170]^2 that are not in collision")
grid = np.deg2rad(np.arange(-180, 180, 10.0))
starts = np.array([[a, b] for a in grid for b in grid])
starts = starts[cc.arm_cspace.clearance(starts) >= 0]
ends, lowest = roll(starts, POSE_B)
near_rest = np.linalg.norm(ends - rest, axis=1) < 0.01
moving = np.linalg.norm(force(ends, POSE_B), axis=1) > 1e-3
hit = lowest < 0
print(f"free starts {len(starts)}; end at the rest point near na {int(near_rest.sum())}; "
      f"still moving after 60 s {int(moving.sum())}; touched an obstacle on the way {int(hit.sum())}")
clusters = []
for e in ends[~near_rest & ~moving]:
    for c in clusters:
        if np.linalg.norm(c[0] - e) < 0.01:
            c[1] += 1
            break
    else:
        clusters.append([e, 1])
for e, n in sorted(clusters, key=lambda c: -c[1]):
    print(f"  stuck at {np.rad2deg(e).round(1)} deg: {n} starts, U {potential(e, POSE_B):.4f}, "
          f"clearance {float(cc.arm_cspace.clearance(e)):.4f} m")

if "--png" in sys.argv:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    out = sys.argv[sys.argv.index("--png") + 1]
    deg = np.arange(-180, 181, 2.0)
    A, B = np.meshgrid(np.deg2rad(deg), np.deg2rad(deg), indexing="ij")
    Q = np.stack([A, B], axis=-1)
    U = potential(Q, POSE_B)
    blocked = cc.arm_cspace.clearance(Q) < 0
    path_a, _ = roll(POSE_A[None], POSE_B)
    fig, ax = plt.subplots(figsize=(6, 5.4))
    ax.contour(deg, deg, np.minimum(U, 8).T, levels=30, linewidths=0.6, cmap="viridis")
    ax.contourf(deg, deg, blocked.T, levels=[0.5, 1.5], colors=["0.6"])
    ax.plot(*np.rad2deg(POSE_A), "ko", label="start ga")
    ax.plot(*np.rad2deg(POSE_B), "*", color="gold", markeredgecolor="k", markersize=13, label="goal na")
    ax.plot(*np.rad2deg(path_a[0]), "rx", markersize=10, label="stop from ga")
    ax.set_xlabel("shoulder (deg)")
    ax.set_ylabel("elbow (deg)")
    ax.set_aspect("equal")
    ax.legend(fontsize=8, loc="lower left")
    fig.tight_layout()
    fig.savefig(out, dpi=110)
    print("saved", out)
