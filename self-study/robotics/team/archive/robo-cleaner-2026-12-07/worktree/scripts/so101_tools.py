"""Shared helpers for the SO-101 arm of scene v0. The other scripts import this file.

A draft written for the learner on 2026-12-01. Edit it.

What it holds:
    - the names of the arm joints, the gripper joint and the gripper frame site
    - load_scene(): the scene, or the scene without the blocks (an empty desk)
    - ArmGeometry: link lengths and offsets read from the compiled model, so that no
      dimension of the arm is typed into this project a second time
    - jaws_down_ik(): the five joint angles that put the gripper frame at a point with
      the jaws pointing straight down. It is the closed-form two-link solution with
      the law of cosines (chapter 3 of the textbook, lab28 of chapter 6)

The arm has five joints, so the gripper cannot take every orientation. With the jaws
pointing down, the free choices are the point (x, y, z) and the direction along which
the jaws open (jaw_yaw).

What was run on 2026-12-01: 20,000 random points with both elbow branches, with a
given jaw direction and without. Forward kinematics of MuJoCo 4.0.1 put the gripper
frame within 1e-9 m of every point that jaws_down_ik() solved. scripts/check_scene.py
repeats a small part of that test on every run.

Units: m, rad.
"""

import math
from dataclasses import dataclass
from pathlib import Path

import mujoco
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_SCENE = ROOT / "scenes" / "desk_v0.xml"

ARM_JOINTS = ("shoulder_pan", "shoulder_lift", "elbow_flex", "wrist_flex", "wrist_roll")
GRIPPER_JOINT = "gripper"
GRIPPER_SITE = "gripperframe"
JAWS_DOWN = math.pi / 2  # lift + elbow + wrist_flex when the jaws point straight down

Pair = tuple[float, float]


def load_scene(scene: Path = DEFAULT_SCENE, blocks: bool = True) -> mujoco.MjModel:
    """Compile the scene file. blocks=False leaves out the blocks and the keyframes."""
    if blocks:
        return mujoco.MjModel.from_xml_path(str(scene))
    spec = mujoco.MjSpec.from_file(str(scene))
    for key in list(spec.keys):
        spec.delete(key)
    for body in list(spec.bodies):
        if body.name.startswith("block_"):
            spec.delete(body)
    return spec.compile()


def wrap(angle: float) -> float:
    """The same angle in the interval (-pi, pi]."""
    return math.atan2(math.sin(angle), math.cos(angle))


def turn(vector: Pair, angle: float) -> Pair:
    """Turn an (out, up) vector the way a positive joint angle turns a link."""
    out, up = vector
    return (
        out * math.cos(angle) + up * math.sin(angle),
        -out * math.sin(angle) + up * math.cos(angle),
    )


@dataclass(frozen=True)
class ArmGeometry:
    """Dimensions of the arm, read from the model at the zero pose.

    The three bending joints (shoulder_lift, elbow_flex, wrist_flex) share one axis
    direction, so the arm moves in a vertical plane that the pan joint turns. In that
    plane "out" is the horizontal distance from the pan axis and "up" is the world
    height. "left" is the horizontal direction across the plane.
    """

    pan_xy: Pair  # where the pan axis crosses the desk, world x and y
    pan_sign: (
        float  # +1: a positive pan angle turns the arm counterclockwise from above
    )
    heading_zero: float  # world direction the arm points to at pan = 0
    lift_point: Pair  # shoulder_lift axis (out, up)
    upper: Pair  # shoulder_lift axis to elbow_flex axis (out, up)
    fore: Pair  # elbow_flex axis to wrist_flex axis (out, up)
    hand: Pair  # wrist_flex axis to the point of the roll axis beside the gripper frame
    roll_axis_left: float  # how far the roll axis lies to the left of the arm plane
    frame_open: (
        float  # gripper frame, off the roll axis, along the jaw opening direction
    )
    frame_across: (
        float  # gripper frame, off the roll axis, across the opening direction
    )
    roll_zero_yaw: float  # opening direction minus heading, jaws down, wrist_roll = 0
    ranges: dict[str, Pair]

    @classmethod
    def from_model(cls, model: mujoco.MjModel) -> ArmGeometry:
        data = mujoco.MjData(model)
        mujoco.mj_kinematics(model, data)  # qpos0: every arm joint at 0

        def anchor(name: str) -> np.ndarray:
            return data.xanchor[model.joint(name).id].copy()

        def axis(name: str) -> np.ndarray:
            return data.xaxis[model.joint(name).id].copy()

        up = np.array([0.0, 0.0, 1.0])
        left = axis("shoulder_lift")
        forward = np.cross(left, up)
        pan = anchor("shoulder_pan")

        def plane(point: np.ndarray) -> Pair:
            return float((point - pan) @ forward), float(point[2])

        def between(first: Pair, second: Pair) -> Pair:
            return second[0] - first[0], second[1] - first[1]

        lift, elbow, wrist = (plane(anchor(name)) for name in ARM_JOINTS[1:4])
        site = model.site(GRIPPER_SITE).id
        frame = data.site_xpos[site].copy()
        axes = (
            data.site_xmat[site].reshape(3, 3).copy()
        )  # columns: approach, across, open
        roll_anchor, roll_axis = anchor("wrist_roll"), axis("wrist_roll")
        beside = roll_anchor + ((frame - roll_anchor) @ roll_axis) * roll_axis
        ranges = {
            name: tuple(float(value) for value in model.jnt_range[model.joint(name).id])
            for name in (*ARM_JOINTS, GRIPPER_JOINT)
        }

        # Opening direction with the jaws down and wrist_roll = 0, from the heading.
        data.qpos[model.joint("wrist_flex").qposadr[0]] = JAWS_DOWN
        mujoco.mj_kinematics(model, data)
        opening = data.site_xmat[site].reshape(3, 3)[:, 2]
        roll_zero_yaw = math.atan2(float(opening @ left), float(opening @ forward))

        return cls(
            pan_xy=(float(pan[0]), float(pan[1])),
            pan_sign=float(np.sign(axis("shoulder_pan")[2])),
            heading_zero=math.atan2(float(forward[1]), float(forward[0])),
            lift_point=lift,
            upper=between(lift, elbow),
            fore=between(elbow, wrist),
            hand=between(wrist, plane(beside)),
            roll_axis_left=float((beside - pan) @ left),
            frame_open=float((frame - beside) @ axes[:, 2]),
            frame_across=float((frame - beside) @ axes[:, 1]),
            roll_zero_yaw=roll_zero_yaw,
            ranges=ranges,
        )

    def inside(self, name: str, angle: float, slack: float = 1e-9) -> bool:
        low, high = self.ranges[name]
        return low - slack <= angle <= high + slack


def bend_angles(
    arm: ArmGeometry, out: float, up: float, elbow_up: bool
) -> tuple | None:
    """shoulder_lift, elbow_flex, wrist_flex for a roll axis point, jaws down."""
    hand = turn(arm.hand, JAWS_DOWN)
    reach = (out - hand[0] - arm.lift_point[0], up - hand[1] - arm.lift_point[1])
    upper_length, fore_length = math.hypot(*arm.upper), math.hypot(*arm.fore)
    cosine = (reach[0] ** 2 + reach[1] ** 2 - upper_length**2 - fore_length**2) / (
        2 * upper_length * fore_length
    )
    if abs(cosine) > 1:
        return None
    solutions = []
    for bend in (math.acos(cosine), -math.acos(cosine)):
        upper_angle = math.atan2(reach[1], reach[0]) - math.atan2(
            fore_length * math.sin(bend), upper_length + fore_length * math.cos(bend)
        )
        lift = wrap(math.atan2(arm.upper[1], arm.upper[0]) - upper_angle)
        fore_angle = upper_angle + bend
        elbow = wrap(math.atan2(arm.fore[1], arm.fore[0]) - fore_angle - lift)
        wrist = wrap(JAWS_DOWN - lift - elbow)
        elbow_height = arm.lift_point[1] + upper_length * math.sin(upper_angle)
        solutions.append((elbow_height, lift, elbow, wrist))
    solutions.sort(reverse=True)  # the higher elbow first
    return solutions[0 if elbow_up else 1][1:]


def jaws_down_ik(
    arm: ArmGeometry,
    point: tuple[float, float, float],
    jaw_yaw: float | None = None,
    elbow_up: bool = True,
) -> np.ndarray | None:
    """Joint angles (ARM_JOINTS order) that put the gripper frame at a world point.

    The jaws point straight down. jaw_yaw is the world direction from the fixed jaw to
    the moving jaw. None means wrist_roll = 0: the jaws open along the arm, the moving
    jaw on the far side. jaw_yaw + pi is the same grasp with the two jaws swapped, and
    the caller chooses between the two: the wrist_roll range allows only one of them
    for some directions. Returns None when a joint would leave its range.
    """
    x, y, z = point
    if jaw_yaw is None:
        # wrist_roll = 0 fixes the yaw only once the heading is known: iterate.
        yaw = math.atan2(y - arm.pan_xy[1], x - arm.pan_xy[0]) + arm.roll_zero_yaw
        rounds = 10
    else:
        yaw, rounds = jaw_yaw, 1
    for _ in range(rounds):
        # The roll axis is vertical. Step from the gripper frame back to it.
        axis_x = x - arm.frame_open * math.cos(yaw) + arm.frame_across * math.sin(yaw)
        axis_y = y - arm.frame_open * math.sin(yaw) - arm.frame_across * math.cos(yaw)
        offset_x, offset_y = axis_x - arm.pan_xy[0], axis_y - arm.pan_xy[1]
        distance = math.hypot(offset_x, offset_y)
        if distance <= abs(arm.roll_axis_left):
            return None
        out = math.sqrt(distance**2 - arm.roll_axis_left**2)
        heading = math.atan2(offset_y, offset_x) - math.atan2(arm.roll_axis_left, out)
        if jaw_yaw is None:
            yaw = heading + arm.roll_zero_yaw
    bends = bend_angles(arm, out, z, elbow_up)
    if bends is None:
        return None
    pan = wrap(heading - arm.heading_zero) * arm.pan_sign
    roll = wrap(yaw - heading - arm.roll_zero_yaw)
    angles = np.array([pan, *bends, roll])
    if all(arm.inside(name, a) for name, a in zip(ARM_JOINTS, angles, strict=True)):
        return angles
    return None


def set_arm(model: mujoco.MjModel, data: mujoco.MjData, angles: np.ndarray) -> None:
    """Write the five arm joint angles into data.qpos."""
    for name, angle in zip(ARM_JOINTS, angles, strict=True):
        data.qpos[model.joint(name).qposadr[0]] = angle


def command_arm(model: mujoco.MjModel, data: mujoco.MjData, angles: np.ndarray) -> None:
    """Write the five arm joint angles into data.ctrl (actuator name = joint name)."""
    for name, angle in zip(ARM_JOINTS, angles, strict=True):
        data.ctrl[model.actuator(name).id] = angle
