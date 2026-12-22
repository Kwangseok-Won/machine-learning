"""Core of the simulator module: scene v0 advanced one control period at a time.

A draft written for the learner on 2026-12-01. Edit it.

This file calls no ROS 2. tests/test_simulation.py tests it on the PC, and
ros2/nodes/simulator_node.py wraps it in a node (the first three steps in
docs/architecture.md).

What it holds:
    - JOINT_NAMES: the six joints in the order of the actuators of the arm model
    - DeskSimulation: owns the MuJoCo model and data. step() writes one joint command
      and runs mj_step for one control period (0.02 s = 4 steps of 0.005 s)
    - time_ns: the simulated time as a whole number of nanoseconds. The simulator and
      the arm node compare this number to keep in lockstep, so it is counted in
      control periods and never read from the floating point clock of MuJoCo
    - keyframe_command(): the six commanded angles of a keyframe of the scene file
    - trace_row(): one line of text per control period. Two runs that computed the
      same numbers give the same text, digit for digit

Units: m, rad, s, N m.
"""

from collections.abc import Sequence
from pathlib import Path
from typing import NamedTuple

import mujoco
import numpy as np

JOINT_NAMES = (
    "shoulder_pan",
    "shoulder_lift",
    "elbow_flex",
    "wrist_flex",
    "wrist_roll",
    "gripper",
)
GRIPPER_SITE = "gripperframe"
CONTROL_PERIOD_S = 0.02
TRACE_HEADER = ",".join(("time_ns", *JOINT_NAMES))


def default_scene() -> Path:
    """scenes/desk_v0.xml of the repository this file lies in."""
    return Path(__file__).resolve().parents[2] / "scenes" / "desk_v0.xml"


def load_model(scene: Path | None = None) -> mujoco.MjModel:
    """Compile the scene file. The arm model must be in .menagerie/ (fetch_model.py)."""
    return mujoco.MjModel.from_xml_path(str(scene or default_scene()))


def key_id(model: mujoco.MjModel, keyframe: str) -> int:
    """The number of a keyframe, or a ValueError that lists the names the scene has."""
    names = [model.key(i).name for i in range(model.nkey)]
    if keyframe not in names:
        raise ValueError(f"no keyframe {keyframe!r} in the scene, it has {names}")
    return names.index(keyframe)


def keyframe_command(keyframe: str, scene: Path | None = None) -> tuple[float, ...]:
    """The commanded joint angles of a keyframe, in the order of JOINT_NAMES."""
    model = load_model(scene)
    ctrl = model.key(key_id(model, keyframe)).ctrl
    return tuple(float(ctrl[model.actuator(name).id]) for name in JOINT_NAMES)


def trace_row(time_ns: int, position: Sequence[float]) -> str:
    """One line for a trace file: the time and six angles with every digit kept."""
    return ",".join((str(time_ns), *(repr(float(angle)) for angle in position)))


class JointReading(NamedTuple):
    """The state of the six joints at one moment, in the order of JOINT_NAMES."""

    position: tuple[float, ...]  # rad
    velocity: tuple[float, ...]  # rad/s
    effort: tuple[float, ...]  # N m, the force of the actuator on the joint


class DeskSimulation:
    """Scene v0 with a clock that counts control periods.

    Only this class calls mj_step. One step() is one control period: the command is
    written to the actuators, then MuJoCo runs period_s / timestep steps.
    """

    def __init__(
        self,
        scene: Path | None = None,
        keyframe: str = "standby",
        period_s: float = CONTROL_PERIOD_S,
    ) -> None:
        self.model = load_model(scene)
        self.data = mujoco.MjData(self.model)
        timestep = float(self.model.opt.timestep)
        self.substeps = round(period_s / timestep)
        if self.substeps < 1 or abs(self.substeps * timestep - period_s) > 1e-9:
            raise ValueError(
                f"control period {period_s} s is not a multiple of the model "
                f"timestep {timestep} s"
            )
        self.period_ns = round(period_s * 1e9)
        self._qpos = [self.model.joint(name).qposadr[0] for name in JOINT_NAMES]
        self._dof = [self.model.joint(name).dofadr[0] for name in JOINT_NAMES]
        self._actuator = [self.model.actuator(name).id for name in JOINT_NAMES]
        self._site = self.model.site(GRIPPER_SITE).id
        self.tick = 0
        self.reset(keyframe)

    def reset(self, keyframe: str = "standby") -> None:
        """Go back to a keyframe of the scene file and set the clock to zero."""
        key = key_id(self.model, keyframe)
        mujoco.mj_resetDataKeyframe(self.model, self.data, key)
        mujoco.mj_forward(self.model, self.data)
        self.tick = 0

    @property
    def time_ns(self) -> int:
        """Simulated time in nanoseconds: control periods counted, never summed."""
        return self.tick * self.period_ns

    def command(self) -> tuple[float, ...]:
        """The joint command the actuators hold now, in the order of JOINT_NAMES."""
        return tuple(float(self.data.ctrl[i]) for i in self._actuator)

    def step(self, command: Sequence[float] | None = None) -> None:
        """Advance one control period. Without a command the last one stays."""
        if command is not None:
            if len(command) != len(JOINT_NAMES):
                raise ValueError(
                    f"a command has {len(JOINT_NAMES)} angles, got {len(command)}"
                )
            for index, angle in zip(self._actuator, command, strict=True):
                self.data.ctrl[index] = angle
        for _ in range(self.substeps):
            mujoco.mj_step(self.model, self.data)
        self.tick += 1

    def joints(self) -> JointReading:
        """Angles, speeds and actuator forces of the six joints."""
        return JointReading(
            position=tuple(float(self.data.qpos[i]) for i in self._qpos),
            velocity=tuple(float(self.data.qvel[i]) for i in self._dof),
            effort=tuple(float(self.data.actuator_force[i]) for i in self._actuator),
        )

    def gripper_frame(self) -> np.ndarray:
        """World position of the gripper frame site (m), for the angles of joints().

        mj_step leaves the site where it was before the last small step, so the
        kinematics are computed again here. That changes nothing in the simulation:
        the next mj_step computes them from the same angles anyway.
        """
        mujoco.mj_kinematics(self.model, self.data)
        return self.data.site_xpos[self._site].copy()

    def trace_row(self) -> str:
        """The line of this moment for a trace file (see trace_row() above)."""
        return trace_row(self.time_ns, self.joints().position)
