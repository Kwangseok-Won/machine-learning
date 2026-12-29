"""What the weight of the orientation error does: an arm with five joints and an arm with six."""
import numpy as np

# (position relative to the previous joint (m), axis); the arm of section 3.3, once without wrist1
SIX = [([0, 0, 0.10], "z"), ([0, 0, 0.10], "y"), ([0, 0, 0.30], "y"),
       ([0, 0, 0.25], "z"), ([0, 0, 0.05], "y"), ([0, 0, 0.05], "z")]
FIVE = [([0, 0, 0.10], "z"), ([0, 0, 0.10], "y"), ([0, 0, 0.30], "y"),
        ([0, 0, 0.30], "y"), ([0, 0, 0.05], "z")]
TIP = [0, 0, 0.05]


def turn(axis, angle):
    c, s = np.cos(angle), np.sin(angle)
    if axis == "z":
        return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])


def forward(arm, q):
    """Tip position, tip orientation and the 6 x n Jacobian."""
    p, R, joints = np.zeros(3), np.eye(3), []
    for (offset, axis), angle in zip(arm, q):
        p = p + R @ offset
        joints.append((p, R[:, 2 if axis == "z" else 1]))
        R = R @ turn(axis, angle)
    p = p + R @ TIP
    return p, R, np.array([np.r_[np.cross(z, p - at), z] for at, z in joints]).T


def rotation_vector(R):
    """Axis times angle (rad). Not for turns close to 180 degrees."""
    v = np.array([R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]]) / 2
    sine = np.linalg.norm(v)
    return v if sine < 1e-9 else v / sine * np.arctan2(sine, (np.trace(R) - 1) / 2)


def solve(arm, start_deg, weight):
    q = np.deg2rad(np.array(start_deg, dtype=float))
    w = np.array([1, 1, 1, weight, weight, weight])
    for _ in range(500):
        p, R, J = forward(arm, q)
        e = w * np.r_[GOAL - p, rotation_vector(GOAL_R @ R.T)]
        e = e * min(1, 0.2 / max(np.linalg.norm(e), 1e-12))
        J = w[:, None] * J
        q = q + J.T @ np.linalg.solve(J @ J.T + 0.01**2 * np.eye(6), e)
    p, R, _ = forward(arm, q)
    angle = np.linalg.norm(rotation_vector(GOAL_R @ R.T))
    return 1000 * np.linalg.norm(GOAL - p), np.rad2deg(angle), np.rad2deg(q[0])


# 0.4 m straight ahead, 0.3 m high, but the tool points 20 degrees to the left
GOAL, GOAL_R = np.array([0.4, 0.0, 0.3]), turn("z", np.deg2rad(20)) @ turn("y", np.deg2rad(90))

for arm, start in ((FIVE, [0, 30, 60, 30, 0]), (SIX, [0, 30, 60, 10, 30, 0])):
    print(f"{len(arm)} joints")
    for weight in (1, 0.3, 0.1, 0.01):
        position, angle, waist = solve(arm, start, weight)
        print(f"  weight {weight:<4}  position off by {position:5.1f} mm, "
              f"orientation off by {angle:4.1f} deg, waist at {waist:4.1f} deg")
