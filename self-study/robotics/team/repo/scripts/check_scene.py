"""Check scene v0 against the scene table in docs/scene.md.

A draft written for the learner on 2026-11-30, rebuilt for the SO-101 on 2026-12-01.
Edit it together with docs/scene.md.

Usage (from the repository root):
    uv run python scripts/check_scene.py
    uv run python scripts/check_scene.py scenes/desk_v0.xml

The first printed line is the pair the scene table expects: the number of blocks
and their total mass in kg ("5 0.5"). The lines after it start with PASS or FAIL.
The exit code is 1 when a line fails.

The scene reads the arm from the folder .menagerie/. When that folder is missing,
the script prints one FAIL line that names scripts/fetch_model.py and stops.
Loading prints one warning about an empty prefix on the error stream. It concerns
saving the model to a file, which this project does not do.

What was run on 2026-12-01: this script with MuJoCo 4.0.1 and mujoco-menagerie
2026.11.4 on Windows 11, under Python 3.14.10 and Python 3.15.2. Every line passed
and the two outputs were the same. In the ROS 2 container of the course
(python3 scripts/check_scene.py, Python 3.14.4) every line passed too: with
MuJoCo 4.0.1 the output was the same, with MuJoCo 3.17.0 only the last line differed.
"""

import hashlib
import json
import math
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import mujoco
import numpy as np
from so101_tools import (
    ARM_JOINTS,
    DEFAULT_SCENE,
    GRIPPER_JOINT,
    GRIPPER_SITE,
    ArmGeometry,
    jaws_down_ik,
    set_arm,
)

EXPECTED_BLOCKS = 5
EXPECTED_MASS_KG = 0.5
EXPECTED_ACTUATORS = 6
SETTLE_S = 1.0
MAX_DRIFT_M = 0.001
DESK_TOP_Z = 0.40
CARRY_HEIGHT_M = 0.065  # gripper frame above the desk when a block passes a bin rim
REACH_MARGIN_M = 0.02  # a target must stay reachable when it is off by this much
BIN_INNER_HALF_M = 0.055
EXPECTED_BINS = ("bin_red", "bin_green")  # the bins the tidying rule of R-01 names
OPTION_FIELDS = (
    "timestep",
    "integrator",
    "cone",
    "impratio",
    "iterations",
    "ls_iterations",
)

Result = tuple[bool, str]


def arm_file(scene: Path) -> Path:
    """The arm model file that the scene attaches (asset/model in the scene file)."""
    element = ET.parse(scene).getroot().find("./asset/model")
    return (scene.parent / element.get("file")).resolve()


def check_arm_files(folder: Path) -> Result:
    """Compare the arm model files with the digests recorded when they were fetched."""
    record = json.loads((folder / ".complete").read_text())
    changed = [
        name
        for name, digest in record["files"].items()
        if not (folder / name).is_file()
        or hashlib.sha256((folder / name).read_bytes()).hexdigest() != digest
    ]
    named = folder.name.endswith(record["oid"][:16])
    text = f"arm model {folder.name}: {len(record['files'])} files match their digests"
    return (named and not changed, text if not changed else f"{text}: NOT {changed}")


def check_arm_copy(model: mujoco.MjModel, alone: mujoco.MjModel) -> list[Result]:
    """The arm inside the scene must be the arm of so101.xml, options included."""
    options = all(
        getattr(model.opt, name) == getattr(alone.opt, name) for name in OPTION_FIELDS
    )
    names = [*ARM_JOINTS, GRIPPER_JOINT]
    same = all(
        np.array_equal(model.joint(name).range, alone.joint(name).range)
        and np.array_equal(model.actuator(name).gainprm, alone.actuator(name).gainprm)
        and np.array_equal(model.actuator(name).biasprm, alone.actuator(name).biasprm)
        and np.array_equal(
            model.actuator(name).forcerange, alone.actuator(name).forcerange
        )
        for name in names
    )
    step = model.opt.timestep
    return [
        (options, f"options equal those of so101.xml (timestep {step} s)"),
        (same, "joint ranges, actuator gains and force limits equal so101.xml"),
    ]


def block_names(model: mujoco.MjModel) -> list[str]:
    """Names of the block bodies: every body whose name starts with block_."""
    names = [model.body(i).name for i in range(model.nbody)]
    return [name for name in names if name.startswith("block_")]


def reachable(arm: ArmGeometry, x: float, y: float, heights: list[float]) -> bool:
    """True when the jaws can point down at (x, y) and at four points around it."""
    out = math.atan2(y - arm.pan_xy[1], x - arm.pan_xy[0])
    steps = [(0.0, 0.0), (1.0, 0.0), (-1.0, 0.0), (0.0, 1.0), (0.0, -1.0)]
    for along, across in steps:
        shift_x = (along * math.cos(out) - across * math.sin(out)) * REACH_MARGIN_M
        shift_y = (along * math.sin(out) + across * math.cos(out)) * REACH_MARGIN_M
        for height in heights:
            point = (x + shift_x, y + shift_y, height)
            if jaws_down_ik(arm, point) is None:
                return False
    return True


def check_reach(model: mujoco.MjModel, blocks: list[str]) -> list[Result]:
    """Every block centre and every bin must lie where the jaws can point down."""
    arm = ArmGeometry.from_model(model)
    carry = DESK_TOP_Z + CARRY_HEIGHT_M
    margin = f"{REACH_MARGIN_M} m margin"
    results = []
    for block in blocks:
        x, y, z = model.body(block).pos
        distance = math.hypot(x - arm.pan_xy[0], y - arm.pan_xy[1])
        ok = reachable(arm, x, y, [z, carry])
        text = f"{block}: {distance:.3f} m from the pan axis, jaws-down reach"
        results.append((ok, f"{text} at grasp and carry height, {margin}"))
    bodies = [model.body(i).name for i in range(model.nbody)]
    geoms = [model.geom(i).name for i in range(model.ngeom)]
    found = [name for name in bodies if name.startswith("bin_")]
    # The bins the tidying rule names must exist. A bin of another name is checked too.
    for name in [*EXPECTED_BINS, *(n for n in found if n not in EXPECTED_BINS)]:
        if name not in bodies:
            results.append((False, f"{name}: no body of this name in the scene"))
            continue
        floor = f"{name}_floor"
        inside = floor in geoms and np.allclose(
            model.geom(floor).size[:2], BIN_INNER_HALF_M
        )
        if not inside:
            side = 2 * BIN_INNER_HALF_M
            text = f"{name}: no floor geom {floor} of {side} x {side} m"
            results.append((False, text))
            continue
        x, y, _ = model.body(name).pos
        ok = reachable(arm, x, y, [carry])
        corners = [
            jaws_down_ik(arm, (x + dx, y + dy, carry)) is not None
            for dx in (-BIN_INNER_HALF_M, BIN_INNER_HALF_M)
            for dy in (-BIN_INNER_HALF_M, BIN_INNER_HALF_M)
        ]
        text = f"{name}: centre with {margin} and 4 inner corners"
        results.append(
            (ok and all(corners), f"{text}, jaws-down reach at carry height")
        )
    return results


def check_ik(model: mujoco.MjModel) -> Result:
    """jaws_down_ik() against the forward kinematics of MuJoCo on a grid of points."""
    arm = ArmGeometry.from_model(model)
    data = mujoco.MjData(model)
    site = model.site(GRIPPER_SITE).id
    worst, count = 0.0, 0
    for out in np.arange(0.11, 0.26, 0.02):
        for heading in np.radians(np.arange(-100, 101, 25)):
            for height in (0.02, CARRY_HEIGHT_M):
                x = arm.pan_xy[0] + out * math.cos(heading)
                y = arm.pan_xy[1] + out * math.sin(heading)
                point = np.array([x, y, DESK_TOP_Z + height])
                for jaw_yaw in (None, heading + math.pi / 2):
                    angles = jaws_down_ik(arm, tuple(point), jaw_yaw=jaw_yaw)
                    if angles is None:
                        continue
                    set_arm(model, data, angles)
                    mujoco.mj_kinematics(model, data)
                    down = data.site_xmat[site].reshape(3, 3)[:, 0] - [0, 0, -1]
                    miss = np.linalg.norm(data.site_xpos[site] - point)
                    worst = max(worst, float(miss), float(np.linalg.norm(down)))
                    count += 1
    text = f"jaws_down_ik() at {count} poses: worst gap to MuJoCo {worst:.1e}"
    return (count > 0 and worst < 1e-6, text)


def contact_pairs(model: mujoco.MjModel, data: mujoco.MjData) -> set[tuple[str, str]]:
    """Pairs of body names that touch now (the world body is called world)."""
    pairs = set()
    for contact in data.contact[: data.ncon]:
        first = model.body(model.geom_bodyid[contact.geom1]).name
        second = model.body(model.geom_bodyid[contact.geom2]).name
        pairs.add(tuple(sorted((first, second))))
    return pairs


def is_block_on_desk(pair: tuple[str, str]) -> bool:
    """True for the one kind of contact the scene expects: a block on the desk."""
    return pair[1] == "world" and pair[0].startswith("block_")


def check_state(
    model: mujoco.MjModel, key: int | None, blocks: list[str]
) -> list[Result]:
    """Start from one state, run SETTLE_S of simulated time, look at the result.

    With a key the start is that keyframe. With key None the start is the state the
    body elements describe: every arm joint at 0 (the arm reaches forward at elbow
    height), blocks where their pos attributes put them.
    """
    data = mujoco.MjData(model)
    if key is None:
        name = "as written"
        mujoco.mj_resetData(model, data)
    else:
        name = model.key(key).name
        mujoco.mj_resetDataKeyframe(model, data, key)
    mujoco.mj_forward(model, data)

    start = {block: data.body(block).xpos.copy() for block in blocks}
    gaps = [np.linalg.norm(start[block] - model.body(block).pos) for block in blocks]
    gap_mm = float(max(gaps)) * 1000
    frame_start = data.site(GRIPPER_SITE).xpos.copy()

    for _ in range(round(SETTLE_S / model.opt.timestep)):
        mujoco.mj_step(model, data)

    moves = [np.linalg.norm(data.body(block).xpos - start[block]) for block in blocks]
    drift_mm = float(max(moves)) * 1000
    frame_move = np.linalg.norm(data.site(GRIPPER_SITE).xpos - frame_start)
    frame_mm = float(frame_move) * 1000
    pairs = contact_pairs(model, data)
    resting = {pair[0] for pair in pairs if is_block_on_desk(pair)}
    other = sorted(pair for pair in pairs if not is_block_on_desk(pair))
    lowest = min(float(data.body(block).xpos[2]) for block in blocks)
    frame = "({:.3f}, {:.3f}, {:.3f})".format(*frame_start)
    limit_mm = MAX_DRIFT_M * 1000

    return [
        (gap_mm <= 1e-6, f"{name}: blocks start where the body elements put them"),
        (resting == set(blocks), f"{name}: {len(resting)} blocks rest on the desk"),
        (drift_mm <= limit_mm, f"{name}: blocks moved at most {drift_mm:.3f} mm"),
        (
            frame_mm <= limit_mm,
            f"{name}: gripper frame {frame} m moved {frame_mm:.3f} mm",
        ),
        (not other, f"{name}: contacts other than block on desk: {other or 'none'}"),
        (lowest > DESK_TOP_Z, f"{name}: lowest block centre at z = {lowest:.3f} m"),
    ]


def main() -> int:
    scene = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_SCENE
    arm_xml = arm_file(scene)
    if not (arm_xml.parent / ".complete").is_file():
        print(f"FAIL arm model folder {arm_xml.parent.name} is missing or incomplete:")
        print(
            "     run  uv run python scripts/fetch_model.py  (needs the network once)"
        )
        return 1
    # A syntax error in the scene file stops here with a message.
    model = mujoco.MjModel.from_xml_path(str(scene))
    blocks = block_names(model)
    total_mass = round(sum(float(model.body(block).mass[0]) for block in blocks), 3)
    print(len(blocks), total_mass)

    joints = [model.joint(i).name for i in range(model.njnt)]
    cameras = [model.camera(i).name for i in range(model.ncam)]
    sites = [model.site(i).name for i in range(model.nsite)]
    count, actuators = len(blocks), model.nu
    mass_ok = abs(total_mass - EXPECTED_MASS_KG) < 1e-6
    arm_ok = all(name in joints for name in ARM_JOINTS)
    results: list[Result] = [
        (count == EXPECTED_BLOCKS, f"{count} blocks, expected {EXPECTED_BLOCKS}"),
        (mass_ok, f"total block mass {total_mass} kg, expected {EXPECTED_MASS_KG}"),
        (arm_ok, f"arm joints {list(ARM_JOINTS)}"),
        (GRIPPER_JOINT in joints, f"gripper joint {GRIPPER_JOINT}"),
        (actuators == EXPECTED_ACTUATORS, f"{actuators} actuators"),
        (GRIPPER_SITE in sites, f"sites {sites}"),
        ("top" in cameras, f"cameras {cameras}"),
        (model.nkey >= 1, f"{model.nkey} keyframes"),
        check_arm_files(arm_xml.parent),
        *check_arm_copy(model, mujoco.MjModel.from_xml_path(str(arm_xml))),
        check_ik(model),
        *check_reach(model, blocks),
    ]
    for key in [None, *range(model.nkey)]:
        results.extend(check_state(model, key, blocks))

    for passed, text in results:
        print("PASS" if passed else "FAIL", text)
    print(f"MuJoCo {mujoco.__version__}, scene {scene.name}")
    return 0 if all(passed for passed, _ in results) else 1


if __name__ == "__main__":
    sys.exit(main())
