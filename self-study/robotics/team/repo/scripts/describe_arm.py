"""Print the facts of the SO-101 model that scene v0 attaches.

A draft written for the learner on 2026-12-01. docs/platform.md quotes its output.
Run it again after an upgrade of the mujoco-menagerie package and compare.

Usage (from the repository root):
    uv run python scripts/describe_arm.py

It reads the model file that scenes/desk_v0.xml names (no network) and prints the
package and model versions, the simulation options, joints, actuators, masses, sites,
cameras and keyframes, the footprint of the base, the link lengths and a table of
the jaw opening against the gripper angle.

Units: m, kg, rad, s, N m unless a column says deg or mm.
"""

import json
import math
from importlib import metadata
from pathlib import Path

import mujoco
import mujoco_menagerie as mm
import numpy as np
from check_scene import arm_file
from so101_tools import DEFAULT_SCENE, GRIPPER_JOINT, GRIPPER_SITE, ArmGeometry

ROBOT = "robotstudio_so101"
JAW_ANGLES_DEG = (-10, 0, 10, 20, 30, 40, 50, 60, 80, 100)
FIXED_TIP, MOVING_TIP = "fixed_jaw_sph_tip1", "moving_jaw_sph_tip1"
FIXED_PAD = "fixed_jaw_box4"


def print_identity(folder: Path) -> None:
    robot = mm.get(ROBOT)
    record = json.loads((folder / ".complete").read_text())
    entries = ", ".join(f"{e.name} ({e.kind}, {e.file})" for e in robot.entry_points)
    print(f"package   mujoco-menagerie {metadata.version('mujoco-menagerie')}")
    print(f"registry  Menagerie commit {mm.commit()}")
    print(f"model     {ROBOT}: {robot.display_name}, licence {robot.license}")
    print(f"          oid {robot.oid}, archive {robot.asset}")
    print(f"          archive sha256 {robot.sha256}, {robot.download_size} bytes")
    print(f"          entry points: {entries}")
    print(f"folder    {folder.name}, {len(record['files'])} files, oid {record['oid']}")


def print_tables(model: mujoco.MjModel) -> None:
    opt = model.opt
    integrator = mujoco.mjtIntegrator(opt.integrator).name
    cone = mujoco.mjtCone(opt.cone).name
    print(
        f"options   timestep {opt.timestep}, {integrator}, {cone},"
        f" impratio {opt.impratio},"
    )
    print(f"          iterations {opt.iterations}, ls_iterations {opt.ls_iterations}")
    print(
        "joints    name            type   range_rad            range_deg       parent"
    )
    for j in range(model.njnt):
        low, high = model.jnt_range[j]
        kind = mujoco.mjtJoint(model.jnt_type[j]).name.removeprefix("mjJNT_").lower()
        parent = model.body(model.body_parentid[model.jnt_bodyid[j]]).name
        print(
            f"          {model.joint(j).name:15} {kind:6} {low:8.5f} {high:8.5f}"
            f"   {math.degrees(low):7.2f} {math.degrees(high):7.2f}   {parent}"
        )
    dof = model.joint(GRIPPER_JOINT).dofadr[0]
    print(
        f"          every joint: damping {model.dof_damping[dof]}, frictionloss"
        f" {model.dof_frictionloss[dof]}, armature {model.dof_armature[dof]}"
    )
    print(
        "actuators name            kp       kv      ctrlrange_rad        forcerange_Nm"
    )
    for a in range(model.nu):
        low, high = model.actuator_ctrlrange[a]
        force = model.actuator_forcerange[a]
        print(
            f"          {model.actuator(a).name:15} {model.actuator_gainprm[a, 0]:7.2f}"
            f"  {-model.actuator_biasprm[a, 2]:6.3f}  {low:8.5f} {high:8.5f}"
            f"   {force[0]:5.2f} {force[1]:5.2f}"
        )
    print("masses    body                   kg")
    for b in range(1, model.nbody):
        print(f"          {model.body(b).name:22} {model.body_mass[b]:.4f}")
    print(f"          total                  {model.body_mass.sum():.4f}")
    sites = ", ".join(model.site(s).name for s in range(model.nsite))
    cameras = ", ".join(
        f"{model.camera(c).name} (fovy {model.cam_fovy[c]:.0f} deg)"
        for c in range(model.ncam)
    )
    keys = [model.key(k).name for k in range(model.nkey)]
    print(f"sites     {sites}")
    print(f"cameras   {cameras}")
    print(f"keyframes {keys or 'none'} in so101.xml")


def print_geometry(model: mujoco.MjModel) -> None:
    data = mujoco.MjData(model)
    mujoco.mj_forward(model, data)
    arm = ArmGeometry.from_model(model)
    reach = [math.hypot(*part) for part in (arm.upper, arm.fore, arm.hand)]
    frame = data.site(GRIPPER_SITE).xpos
    print(
        f"zero pose gripper frame at ({frame[0]:.4f}, {frame[1]:.4f}, {frame[2]:.4f})"
    )
    print(f"          pan axis {arm.pan_xy[0]:.4f} in front of the base origin")
    print(f"          shoulder_lift axis {arm.lift_point[1]:.4f} above the base plane")
    print(
        f"lengths   upper arm {reach[0]:.4f}, forearm {reach[1]:.4f}, wrist_flex axis"
        f" to gripper frame along the jaws {reach[2]:.4f}, sum {sum(reach):.4f}"
    )
    lowest, farthest = math.inf, 0.0
    for g in range(model.ngeom):
        is_mesh = model.geom_type[g] == mujoco.mjtGeom.mjGEOM_MESH
        if not is_mesh or model.body(model.geom_bodyid[g]).name != "base":
            continue
        mesh = model.geom_dataid[g]
        first, count = model.mesh_vertadr[mesh], model.mesh_vertnum[mesh]
        points = model.mesh_vert[first : first + count]
        world = data.geom_xpos[g] + points @ data.geom_xmat[g].reshape(3, 3).T
        lowest = min(lowest, float(world[:, 2].min()))
        away = np.hypot(world[:, 0] - arm.pan_xy[0], world[:, 1] - arm.pan_xy[1])
        farthest = max(farthest, float(away.max()))
    print(
        f"base      lowest point {lowest:.4f}, footprint up to {farthest:.4f} from the"
    )
    print("          pan axis. The base body has no collision shape.")

    print("jaws      gripper_deg  tip_to_tip_mm  moving tip beyond the fixed pad (mm):")
    print("                                      along the opening   along the jaws")
    grip = model.joint(GRIPPER_JOINT).qposadr[0]
    for degrees in JAW_ANGLES_DEG:
        data.qpos[grip] = math.radians(degrees)
        mujoco.mj_forward(model, data)
        axes = data.site(GRIPPER_SITE).xmat.reshape(3, 3)
        moving = data.geom(MOVING_TIP).xpos
        gap = np.linalg.norm(moving - data.geom(FIXED_TIP).xpos)
        pad = data.geom(FIXED_PAD).xpos + axes[:, 2] * model.geom(FIXED_PAD).size[0]
        across, along = (moving - pad) @ axes[:, 2], (moving - pad) @ axes[:, 0]
        print(
            f"          {degrees:6d}       {gap * 1000:7.1f}       {across * 1000:8.1f}"
            f"          {along * 1000:8.1f}"
        )


def main() -> None:
    arm_xml = arm_file(DEFAULT_SCENE)
    model = mujoco.MjModel.from_xml_path(str(arm_xml))
    print(f"MuJoCo {mujoco.__version__}")
    print_identity(arm_xml.parent)
    print_tables(model)
    print_geometry(model)
    box = mujoco.MjModel.from_xml_path(str(arm_xml.with_name("scene_box.xml")))
    names = [box.key(k).name for k in range(box.nkey)]
    print(f"scene_box.xml keyframes {names}: arm joints {box.key_qpos[0, :6].round(4)}")


if __name__ == "__main__":
    main()
