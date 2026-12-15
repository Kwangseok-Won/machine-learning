"""Measure what the SO-101 of scene v0 can reach, hold and how fast it moves.

A draft written for the learner on 2026-12-01. docs/platform.md quotes its output.

Usage (from the repository root, a few seconds):
    uv run python scripts/measure_arm.py
    uv run python scripts/measure_arm.py --grid-deg 1.0   (coarser and faster)

It prints three tables. The blocks are taken out of the scene first, so the desk is
empty apart from the two bins.

REACH  Where the gripper frame can be with the jaws pointing straight down.
       Method: a grid over shoulder_lift and elbow_flex inside their ranges.
       wrist_flex follows from "jaws down" (lift + elbow + wrist_flex = pi / 2) and
       must lie inside its own range. MuJoCo computes the pose and its contacts.
       A pose that touches the desk, a bin or another link is dropped. The pan joint
       then turns the result, so the region is a ring sector around the pan axis.
       The closed-form solution of so101_tools.py is printed beside it as a cross-check.
LOAD   The arm holds a pose at the far edge of the region while a weight hangs at the
       gripper frame. The weight is a force, not a body. Sag is how far the gripper
       frame ends below the commanded point after HOLD_S seconds.
MOVE   The command jumps from one pose to another (a step). The time is counted until
       the gripper frame stays within 5 mm, and within 1 mm, of the goal.

The last lines start with PASS or FAIL and the exit code is 1 when one fails.
"""

import argparse
import math
import sys

import mujoco
import numpy as np
from so101_tools import (
    ARM_JOINTS,
    GRIPPER_JOINT,
    GRIPPER_SITE,
    JAWS_DOWN,
    ArmGeometry,
    command_arm,
    jaws_down_ik,
    load_scene,
    set_arm,
)

DESK_TOP_Z = 0.40
GRASP_HEIGHTS_M = (0.015, 0.020, 0.025)  # centres of the blue, red and green blocks
CARRY_HEIGHT_M = 0.065  # a block of 0.05 hangs 0.01 above a bin rim of 0.03
OTHER_HEIGHTS_M = (0.045, 0.085)
BAND_M = 0.002  # a grid pose counts for a height when it is this close to it
OPEN_RAD = 1.0  # gripper opening during the reach search
HOLD_S = 3.0
SAG_LIMIT_M = 0.005  # half of the 1 cm position error of 2026-11-30 (now 5 mm)
PAYLOADS_KG = (0.0, 0.1, 0.2, 0.3, 0.5, 0.75, 1.0)
BLOCK_KG = 0.1
MOVE_LIMIT_S = 5.0
G = 9.81


def arm_geoms(model: mujoco.MjModel) -> set[int]:
    """Geoms of the moving arm links (everything below the base body)."""
    base = model.body("base").id
    moving = set()
    for body in range(model.nbody):
        parent = body
        while parent not in (0, base):
            parent = model.body_parentid[parent]
        if parent == base and body != base:
            moving.add(body)
    return {g for g in range(model.ngeom) if model.geom_bodyid[g] in moving}


def arm_touches(model: mujoco.MjModel, data: mujoco.MjData, geoms: set[int]) -> bool:
    """True when an arm link penetrates the desk, a bin or another link."""
    for contact in data.contact[: data.ncon]:
        if contact.dist < 0 and (contact.geom1 in geoms or contact.geom2 in geoms):
            return True
    return False


def reach_grid(model: mujoco.MjModel, arm: ArmGeometry, step_deg: float) -> np.ndarray:
    """Rows of (out, height above the desk, touches) for every jaws-down grid pose."""
    data = mujoco.MjData(model)
    geoms = arm_geoms(model)
    site = model.site(GRIPPER_SITE).id
    step = math.radians(step_deg)
    lifts = np.arange(*arm.ranges["shoulder_lift"], step)
    elbows = np.arange(*arm.ranges["elbow_flex"], step)
    data.qpos[model.joint(GRIPPER_JOINT).qposadr[0]] = OPEN_RAD
    rows = []
    for lift in lifts:
        for elbow in elbows:
            wrist = JAWS_DOWN - lift - elbow
            if not arm.inside("wrist_flex", wrist):
                continue
            set_arm(model, data, np.array([0.0, lift, elbow, wrist, 0.0]))
            mujoco.mj_fwdPosition(model, data)
            frame = data.site_xpos[site]
            out = math.hypot(frame[0] - arm.pan_xy[0], frame[1] - arm.pan_xy[1])
            touches = arm_touches(model, data, geoms)
            rows.append((out, frame[2] - DESK_TOP_Z, float(touches)))
    return np.array(rows)


def closed_form_edge(arm: ArmGeometry, height: float, far: bool) -> float:
    """Smallest or largest distance from the pan axis that jaws_down_ik() solves."""
    z = DESK_TOP_Z + height

    def solved(out: float) -> bool:
        point = (arm.pan_xy[0] + out, arm.pan_xy[1], z)
        return any(
            jaws_down_ik(arm, point, elbow_up=up) is not None for up in (True, False)
        )

    samples = [out for out in np.arange(0.03, 0.45, 0.001) if solved(out)]
    if not samples:
        return math.nan
    inside = max(samples) if far else min(samples)
    outside = inside + (0.001 if far else -0.001)
    for _ in range(30):
        middle = (inside + outside) / 2
        if solved(middle):
            inside = middle
        else:
            outside = middle
    return inside


def print_reach(model: mujoco.MjModel, arm: ArmGeometry, step_deg: float) -> dict:
    rows = reach_grid(model, arm, step_deg)
    free = rows[rows[:, 2] == 0]
    low, high = (math.degrees(v) for v in arm.ranges["shoulder_pan"])
    print("REACH  jaws pointing straight down, empty desk")
    print(f"  grid {step_deg} deg over shoulder_lift and elbow_flex")
    print(f"  {len(rows)} poses keep wrist_flex inside its range")
    print(
        f"  {len(rows) - len(free)} of them touch something (most reach below the desk)"
    )
    print(f"  pan axis at x = {arm.pan_xy[0]:.4f}, y = {arm.pan_xy[1]:.4f}")
    print(f"  pan range {low:.0f} to {high:.0f} deg around the forward direction")
    print(
        f"  highest gripper frame with jaws down: {free[:, 1].max():.3f} m above desk"
    )
    print("  height  role    poses  r_min   r_max   gap_mm  closed form r_min r_max")
    edges = {}
    heights = [(h, "grasp") for h in GRASP_HEIGHTS_M]
    heights += [(OTHER_HEIGHTS_M[0], "-"), (CARRY_HEIGHT_M, "carry")]
    heights += [(OTHER_HEIGHTS_M[1], "-")]
    for height, role in heights:
        band = np.sort(free[np.abs(free[:, 1] - height) <= BAND_M][:, 0])
        gap_mm = float(np.diff(band).max()) * 1000
        near = closed_form_edge(arm, height, far=False)
        far = closed_form_edge(arm, height, far=True)
        edges[height] = (float(band[0]), float(band[-1]))
        print(
            f"  {height:.3f}   {role:6} {len(band):6d}  {band[0]:.3f}   {band[-1]:.3f}"
            f"   {gap_mm:5.1f}   {near:.3f} {far:.3f}"
        )
    return edges


def hold(model: mujoco.MjModel, angles: np.ndarray, payload_kg: float) -> tuple:
    """Hold a pose for HOLD_S with a weight at the gripper frame: sag and loads."""
    data = mujoco.MjData(model)
    site = model.site(GRIPPER_SITE).id
    body = model.site_bodyid[site]
    set_arm(model, data, angles)
    command_arm(model, data, angles)
    mujoco.mj_forward(model, data)
    target = data.site_xpos[site].copy()
    force = np.array([0.0, 0.0, -payload_kg * G])
    for _ in range(round(HOLD_S / model.opt.timestep)):
        data.qfrc_applied[:] = 0
        mujoco.mj_applyFT(
            model,
            data,
            force,
            np.zeros(3),
            data.site_xpos[site],
            body,
            data.qfrc_applied,
        )
        mujoco.mj_step(model, data)
    sag = float(target[2] - data.site_xpos[site][2])
    speed = float(np.abs(data.qvel[:5]).max())
    limits = model.actuator_forcerange[:, 1]
    share = np.abs(data.actuator_force) / limits
    return sag, speed, share


def print_load(model: mujoco.MjModel, arm: ArmGeometry, edges: dict) -> list[bool]:
    print("LOAD  a weight at the gripper frame, pose held for", HOLD_S, "s")
    print(
        f"  actuator force limit {model.actuator_forcerange[0, 1]} N m on every joint"
    )
    names = "lift elbow wrist"
    print(
        f"  pose              payload_kg  sag_mm  share of the limit ({names})  verdict"
    )
    checks = []
    for label, height in (("grasp", GRASP_HEIGHTS_M[1]), ("carry", CARRY_HEIGHT_M)):
        out = edges[height][1] - 0.002
        point = (arm.pan_xy[0] + out, arm.pan_xy[1], DESK_TOP_Z + height)
        angles = jaws_down_ik(arm, point)
        for payload in PAYLOADS_KG:
            sag, speed, share = hold(model, angles, payload)
            still = speed < 0.01
            holds = sag <= SAG_LIMIT_M and still
            verdict = "holds" if holds else ("sags" if still else "falls")
            sag_mm = sag * 1000
            print(
                f"  {label} r={out:.3f} z={height:.3f}  {payload:6.2f}   {sag_mm:7.2f}"
                f"   {share[1]:.2f} {share[2]:.2f} {share[3]:.2f}   {verdict}"
            )
            if payload == BLOCK_KG:
                checks.append(holds)
    return checks


def step_move(
    model: mujoco.MjModel, start: np.ndarray, goal: np.ndarray, payload_kg: float
) -> tuple:
    """Jump the command from start to goal. Returns settling times and peak speeds."""
    data = mujoco.MjData(model)
    geoms = arm_geoms(model)
    site = model.site(GRIPPER_SITE).id
    body = model.site_bodyid[site]
    set_arm(model, data, goal)
    mujoco.mj_kinematics(model, data)
    target = data.site_xpos[site].copy()
    set_arm(model, data, start)
    command_arm(model, data, goal)
    mujoco.mj_forward(model, data)
    distance = float(np.linalg.norm(data.site_xpos[site] - target))
    force = np.array([0.0, 0.0, -payload_kg * G])
    last_over = {0.005: 0.0, 0.001: 0.0}
    peak_joint, peak_frame, touched = 0.0, 0.0, False
    previous = data.site_xpos[site].copy()
    for _ in range(round(MOVE_LIMIT_S / model.opt.timestep)):
        data.qfrc_applied[:] = 0
        mujoco.mj_applyFT(
            model,
            data,
            force,
            np.zeros(3),
            data.site_xpos[site],
            body,
            data.qfrc_applied,
        )
        mujoco.mj_step(model, data)
        frame = data.site_xpos[site]
        error = float(np.linalg.norm(frame - target))
        for limit in last_over:
            if error > limit:
                last_over[limit] = data.time
        peak_joint = max(peak_joint, float(np.abs(data.qvel[:5]).max()))
        frame_speed = float(np.linalg.norm(frame - previous)) / model.opt.timestep
        peak_frame = max(peak_frame, frame_speed)
        previous = frame.copy()
        touched = touched or arm_touches(model, data, geoms)
    return distance, last_over[0.005], last_over[0.001], peak_joint, peak_frame, touched


def print_move(model: mujoco.MjModel, arm: ArmGeometry, edges: dict) -> list[bool]:
    z = DESK_TOP_Z + CARRY_HEIGHT_M
    near, far = edges[CARRY_HEIGHT_M]
    middle = (near + far) / 2
    scene = load_scene()  # with the blocks, only to read two positions

    def at(out: float, heading_deg: float) -> np.ndarray:
        heading = math.radians(heading_deg)
        x = arm.pan_xy[0] + out * math.cos(heading)
        y = arm.pan_xy[1] + out * math.sin(heading)
        return jaws_down_ik(arm, (x, y, z))

    def above(body: str) -> np.ndarray:
        x, y, _ = scene.body(body).pos
        return jaws_down_ik(arm, (x, y, z))

    moves = [
        ("pan sweep, 200 deg", at(middle, 100), at(middle, -100)),
        ("in to out, pan 0", at(near + 0.01, 0), at(far - 0.01, 0)),
        ("out to in, pan 0", at(far - 0.01, 0), at(near + 0.01, 0)),
        ("block_red_0 to bin_red", above("block_red_0"), above("bin_red")),
    ]
    print(
        "MOVE  step command at carry height, jaws down, time until the frame stays near"
    )
    print(
        "  move                   payload  path_m  t_5mm_s  t_1mm_s  joint_deg/s  m/s"
    )
    checks = []
    for name, start, goal in moves:
        for payload in (0.0, BLOCK_KG):
            distance, t5, t1, joint, frame, touched = step_move(
                model, start, goal, payload
            )
            note = "  TOUCHED" if touched else ""
            print(
                f"  {name:22} {payload:5.1f}   {distance:.3f}   {t5:6.2f}   {t1:6.2f}"
                f"   {math.degrees(joint):8.0f}   {frame:8.2f}{note}"
            )
            checks.append(t5 < MOVE_LIMIT_S - 0.5 and not touched)
    return checks


def main() -> int:
    parser = argparse.ArgumentParser(description="Reach, load and speed of the arm.")
    parser.add_argument("--grid-deg", type=float, default=0.5)
    args = parser.parse_args()

    model = load_scene(blocks=False)
    arm = ArmGeometry.from_model(model)
    joints = ", ".join(ARM_JOINTS)
    print(
        f"MuJoCo {mujoco.__version__}, timestep {model.opt.timestep} s, joints {joints}"
    )
    edges = print_reach(model, arm, args.grid_deg)
    holds = print_load(model, arm, edges)
    moves = print_move(model, arm, edges)
    results = [
        (
            all(holds),
            f"one block ({BLOCK_KG} kg) held at both far edges, sag limit 5 mm",
        ),
        (
            all(moves),
            f"every step move settles within {MOVE_LIMIT_S} s without a touch",
        ),
    ]
    for passed, text in results:
        print("PASS" if passed else "FAIL", text)
    return 0 if all(passed for passed, _ in results) else 1


if __name__ == "__main__":
    sys.exit(main())
