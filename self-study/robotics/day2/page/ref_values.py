"""Reference values for test_math.js, computed with the verified English code in R/en/03-kinematics.

usage: python ref_values.py <folder holding a copy of R/en/03-kinematics> <output json>
Run it on a copy: importing the example files runs them, and plotting files save figures.
"""
import contextlib
import io
import json
import sys

import numpy as np

sys.path.insert(0, sys.argv[1])
with contextlib.redirect_stdout(io.StringIO()):
    import arm_tools
    import b09_dh
    import b18_pinv_dls
    import b22_redundant
    import two_link

d = np.deg2rad
ref = {}

# forward kinematics (b03 table plus extra poses from the notes)
ref["fk2"] = [{"q_deg": list(qd), "tip": two_link.forward_kinematics2(d(qd)).tolist()}
              for qd in [(0, 0), (90, 0), (30, 45), (0, 90), (0, 180), (90, 90), (45, -90)]]

# analytic IK, both elbows
ref["ik2"] = []
for target in [(0.5, 0.3), (0.7, 0.0), (0.8, 0.2), (0.05, 0.0), (0.3, 0.4), (-0.5, -0.3), (0.0, 0.7)]:
    sols = two_link.inverse_kinematics2(np.array(target))
    ref["ik2"].append({"target": list(target), "solutions": [s.tolist() for s in sols]})

# Jacobian: analytic and finite difference (b12 uses h = 1e-6, central difference)
q = d([30.0, 45.0])
J = two_link.jacobian2(q)
cols = []
for i in range(2):
    dq = np.zeros(2)
    dq[i] = 1e-6
    cols.append((two_link.forward_kinematics2(q + dq) - two_link.forward_kinematics2(q - dq)) / 2e-6)
ref["jacobian2"] = {"q_deg": [30, 45], "J": J.tolist(), "J_num": np.column_stack(cols).tolist(),
                    "qdot": [0.5, -0.2], "v": (J @ np.array([0.5, -0.2])).tolist()}

# Newton IK (b15): errors per iteration from two starts
target = np.array([0.5, 0.3])
ref["newton"] = []
for start_deg in [(90.0, -30.0), (0.0, 30.0), (45.0, 45.0), (60.0, -20.0)]:
    q = d(start_deg)
    errors = []
    for _ in range(8):
        error = target - two_link.forward_kinematics2(q)
        errors.append(float(np.linalg.norm(error)))
        if np.linalg.norm(error) < 1e-9:
            break
        q = q + np.linalg.pinv(two_link.jacobian2(q)) @ error
    ref["newton"].append({"start_deg": list(start_deg), "errors": errors, "q": q.tolist()})

# singular values (b17) and pinv vs DLS (b18) at elbow 1 deg
ref["svd"] = []
for elbow_deg in [90, 45, 10, 1, 0]:
    J = two_link.jacobian2(d([0.0, elbow_deg]))
    ref["svd"].append({"elbow_deg": elbow_deg, "s": np.linalg.svd(J, compute_uv=False).tolist(),
                       "det": float(np.linalg.det(J))})
J = two_link.jacobian2(d([0.0, 1.0]))
ref["dls"] = []
for name, v in [("sideways", [0.0, 0.1]), ("outward", [0.1, 0.0])]:
    for lam in [0.0, 0.01, 0.05, 0.2]:
        inv = np.linalg.pinv(J) if lam == 0 else b18_pinv_dls.damped_inverse(J, lam)
        qdot = inv @ np.array(v)
        ref["dls"].append({"case": name, "lambda": lam, "qdot": qdot.tolist(), "tip": (J @ qdot).tolist()})

# joint limits (b21): DLS lambda 0.01, 50 iterations, from (90, 10) deg
q_min, q_max = d([-90.0, 0.0]), d([90.0, 150.0])
ref["limits"] = []
for keep in [False, True]:
    q = d([90.0, 10.0])
    for _ in range(50):
        J = two_link.jacobian2(q)
        q = q + J.T @ np.linalg.solve(J @ J.T + 0.01**2 * np.eye(2), target - two_link.forward_kinematics2(q))
        if keep:
            q = np.clip(q, q_min, q_max)
    ref["limits"].append({"keep": keep, "q": q.tolist()})

# redundant arm (b22)
tip, jac3 = b22_redundant.tip, b22_redundant.jacobian3
ref["redundant"] = {"solve": []}
for start_deg in [(0, 30, 30), (90, -60, -60), (-30, 90, 60)]:
    q = d(start_deg)
    for _ in range(100):
        q = q + np.linalg.pinv(jac3(q)) @ (target - tip(q))
    ref["redundant"]["solve"].append({"start_deg": list(start_deg), "q": q.tolist()})
walk = []
for step in range(301):
    if step % 100 == 0:
        walk.append({"step": step, "q": q.tolist(), "tip": tip(q).tolist()})
    J = jac3(q)
    null_space = np.eye(3) - np.linalg.pinv(J) @ J
    q = q + null_space @ np.array([0.0, 0.0, 0.002])
    q = q + np.linalg.pinv(jac3(q)) @ (target - tip(q))
ref["redundant"]["walk"] = walk
q0 = np.array(walk[0]["q"])
ref["redundant"]["J0"] = jac3(q0).tolist()
ref["redundant"]["N0"] = (np.eye(3) - np.linalg.pinv(jac3(q0)) @ jac3(q0)).tolist()

# DH (b09) and 6-DOF forward kinematics (b07)
T = np.eye(4)
for row in [(30, 0.0, 0.4, 0.0), (45, 0.0, 0.3, 0.0)]:
    T = T @ b09_dh.DH(*row)
ref["dh"] = {"T": T.tolist()}
T = b09_dh.DH(20, 0.1, 0.25, 90)
ref["dh"]["row_twisted"] = {"row": [20, 0.1, 0.25, 90], "T": T.tolist()}
ref["fk6"] = []
for qd in [(0, 0, 0, 0, 0, 0), (30, 45, 60, 0, 45, 0), (0, 90, 0, 0, 0, 0)]:
    frames = arm_tools.forward_kinematics(d(qd))
    ref["fk6"].append({"q_deg": list(qd), "positions": [f[:3, 3].tolist() for f in frames],
                       "tip_z": frames[-1][:3, 2].tolist()})

with open(sys.argv[2], "w", encoding="utf-8") as f:
    json.dump(ref, f, indent=1)
print("wrote", sys.argv[2])
