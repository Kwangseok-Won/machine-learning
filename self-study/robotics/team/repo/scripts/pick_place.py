"""One scripted pick and place in scene v0: a block from the desk into its bin.

A draft written for the learner on 2026-12-01. It is a trial of the gripper and the
scene, not the controller of the project: there is no camera, no state machine and
no learning. The block and bin positions are read from the simulation.

Usage (from the repository root):
    uv run python scripts/pick_place.py
    uv run python scripts/pick_place.py --block block_green_1 --bin bin_green

How it moves:
    - every target is a jaws-down pose from so101_tools.jaws_down_ik()
    - glide(): the command goes from one pose to the next in joint space (smoothstep)
    - lower_or_raise(): the gripper frame goes straight up or down, with a new
      jaws-down pose for every time step. In joint space the frame strays about
      2 mm sideways on the way down (measured on four blocks: 1.7 to 2.2 mm)
    - the jaws open across the short side of the block. The fixed jaw comes down
      APPROACH_GAP_M beside the block, then the moving jaw pushes the block against it
    - the block travels at TRAVEL_HEIGHT_M, above the other blocks, on a circle
      around the pan axis, and is lowered to CARRY_HEIGHT_M over the bin

The printed lines start with PASS or FAIL and the exit code is 1 when one fails.
"""

import argparse
import math
import sys

import mujoco
import numpy as np
from so101_tools import (
    GRIPPER_JOINT,
    GRIPPER_SITE,
    ArmGeometry,
    command_arm,
    jaws_down_ik,
    load_scene,
)

DESK_TOP_Z = 0.40
CARRY_HEIGHT_M = 0.065
TRAVEL_HEIGHT_M = 0.085
TRAVEL_OUT_M = 0.18  # distance from the pan axis while the block travels
APPROACH_GAP_M = 0.008
FIXED_JAW_M = 0.02  # fixed jaw pad to gripper frame, against the opening direction
OPEN_RAD = 0.8
CLOSED_RAD = -0.17
BIN_INNER_HALF_M = 0.055
REACH_LIMIT_M = 0.005
OTHERS_LIMIT_M = 0.005
TIME_LIMIT_S = 30.0  # R-03 gives 120 s to four blocks


class Trial:
    """The simulation plus what the trial records on the way."""

    def __init__(self, block: str, target_bin: str) -> None:
        self.model = load_scene()
        self.data = mujoco.MjData(self.model)
        self.arm = ArmGeometry.from_model(self.model)
        self.block, self.bin = block, target_bin
        self.site = self.model.site(GRIPPER_SITE).id
        self.gripper = self.model.actuator(GRIPPER_JOINT).id
        self.worst_reach = 0.0
        self.point, self.yaw = None, 0.0  # the last commanded point and jaw direction
        mujoco.mj_resetDataKeyframe(self.model, self.data, self.model.key("ready").id)
        mujoco.mj_forward(self.model, self.data)
        names = [self.model.body(i).name for i in range(self.model.nbody)]
        self.others = [n for n in names if n.startswith("block_") and n != block]
        self.others_start = {n: self.data.body(n).xpos.copy() for n in self.others}

    def frame(self) -> np.ndarray:
        return self.data.site_xpos[self.site].copy()

    def block_pos(self) -> np.ndarray:
        return self.data.body(self.block).xpos.copy()

    def glide(self, point: tuple, jaw_yaw: float, grip: float, seconds: float) -> None:
        """Move the gripper frame to a point with the jaws down, in joint space."""
        goal = jaws_down_ik(self.arm, point, jaw_yaw=jaw_yaw)
        if goal is None:
            raise SystemExit(f"FAIL no jaws-down pose at {np.round(point, 3)}")
        start = self.data.ctrl[:5].copy()
        grip_start = float(self.data.ctrl[self.gripper])
        steps = round(seconds / self.model.opt.timestep)
        for step in range(1, steps + 1):
            share = step / steps
            smooth = share * share * (3 - 2 * share)
            command_arm(self.model, self.data, start + (goal - start) * smooth)
            self.data.ctrl[self.gripper] = grip_start + (grip - grip_start) * share
            mujoco.mj_step(self.model, self.data)
        self.arrive(point, jaw_yaw)

    def lower_or_raise(self, height: float, seconds: float) -> None:
        """Move the gripper frame straight up or down to a world height."""
        x, y, start = self.point
        steps = round(seconds / self.model.opt.timestep)
        for step in range(1, steps + 1):
            share = step / steps
            z = start + (height - start) * share * share * (3 - 2 * share)
            pose = jaws_down_ik(self.arm, (x, y, z), jaw_yaw=self.yaw)
            if pose is None:
                raise SystemExit(f"FAIL no jaws-down pose on the way to z = {height}")
            command_arm(self.model, self.data, pose)
            mujoco.mj_step(self.model, self.data)
        self.arrive((x, y, height), self.yaw)

    def arrive(self, point: tuple, jaw_yaw: float) -> None:
        """Wait 0.2 s, then record how far the gripper frame is from the point."""
        self.wait(0.2)
        miss = float(np.linalg.norm(self.frame() - np.array(point)))
        self.worst_reach = max(self.worst_reach, miss)
        self.point, self.yaw = tuple(point), jaw_yaw

    def wait(self, seconds: float) -> None:
        for _ in range(round(seconds / self.model.opt.timestep)):
            mujoco.mj_step(self.model, self.data)

    def grip(self, angle: float, seconds: float) -> None:
        """Glide the gripper command to an angle while the arm holds its pose."""
        start = float(self.data.ctrl[self.gripper])
        steps = round(seconds / self.model.opt.timestep)
        for step in range(1, steps + 1):
            self.data.ctrl[self.gripper] = start + (angle - start) * step / steps
            mujoco.mj_step(self.model, self.data)
        self.wait(0.2)

    def jaws_on_block(self) -> set[str]:
        """Which of the two jaw bodies touch the block now."""
        block = self.model.body(self.block).id
        touching = set()
        for contact in self.data.contact[: self.data.ncon]:
            bodies = (
                self.model.geom_bodyid[contact.geom1],
                self.model.geom_bodyid[contact.geom2],
            )
            if block in bodies:
                other = bodies[0] if bodies[1] == block else bodies[1]
                touching.add(self.model.body(other).name)
        return touching & {"gripper", "moving_jaw_so101_v1"}

    def in_gripper(self) -> np.ndarray:
        """Block centre in the coordinates of the gripper frame."""
        axes = self.data.site_xmat[self.site].reshape(3, 3)
        return axes.T @ (self.block_pos() - self.frame())


def short_side_yaw(trial: Trial) -> tuple[float, float]:
    """World direction of the shorter horizontal side of the block, and its length."""
    geom = trial.model.geom(trial.block)
    axes = trial.data.body(trial.block).xmat.reshape(3, 3)
    side = 0 if geom.size[0] <= geom.size[1] else 1
    yaw = math.atan2(axes[1, side], axes[0, side])
    return yaw, 2 * float(geom.size[side])


def run(trial: Trial) -> list[tuple[bool, str]]:
    arm, data = trial.arm, trial.data
    start_pos = trial.block_pos()
    yaw, width = short_side_yaw(trial)
    # Of the two ways to hold the block, take the one that turns the wrist less.
    rolls = []
    for candidate in (yaw, yaw + math.pi):
        pose = jaws_down_ik(arm, tuple(start_pos), jaw_yaw=candidate)
        rolls.append((math.inf if pose is None else abs(pose[4]), candidate))
    yaw = min(rolls)[1]
    # The fixed jaw is FIXED_JAW_M behind the gripper frame. Put it APPROACH_GAP_M
    # beside the block: the frame then sits this far from the block centre.
    shift = FIXED_JAW_M - width / 2 - APPROACH_GAP_M
    grasp_x = start_pos[0] + shift * math.cos(yaw)
    grasp_y = start_pos[1] + shift * math.sin(yaw)
    carry_z, travel_z = DESK_TOP_Z + CARRY_HEIGHT_M, DESK_TOP_Z + TRAVEL_HEIGHT_M

    def on_circle(x: float, y: float) -> tuple[float, float]:
        heading = math.atan2(y - arm.pan_xy[1], x - arm.pan_xy[0])
        return (
            arm.pan_xy[0] + TRAVEL_OUT_M * math.cos(heading),
            arm.pan_xy[1] + TRAVEL_OUT_M * math.sin(heading),
        )

    bin_x, bin_y, _ = trial.model.body(trial.bin).pos
    bin_heading = math.atan2(bin_y - arm.pan_xy[1], bin_x - arm.pan_xy[0])
    drop_yaw = bin_heading  # jaws open along the arm: wrist_roll near 0 over the bin

    trial.glide((grasp_x, grasp_y, carry_z), yaw, OPEN_RAD, 1.0)
    trial.lower_or_raise(start_pos[2], 0.8)
    trial.grip(CLOSED_RAD, 0.6)
    jaws = trial.jaws_on_block()
    held_start = trial.in_gripper()
    trial.lower_or_raise(carry_z, 0.8)
    trial.glide((*on_circle(grasp_x, grasp_y), travel_z), yaw, CLOSED_RAD, 0.8)
    lifted = trial.block_pos()[2] - start_pos[2]
    trial.glide((*on_circle(bin_x, bin_y), travel_z), drop_yaw, CLOSED_RAD, 1.5)
    trial.glide((bin_x, bin_y, carry_z), drop_yaw, CLOSED_RAD, 0.8)
    slip = float(np.linalg.norm(trial.in_gripper() - held_start))
    still_held = trial.jaws_on_block()
    trial.grip(OPEN_RAD, 0.5)
    trial.glide((*on_circle(bin_x, bin_y), travel_z), drop_yaw, OPEN_RAD, 0.8)
    trial.wait(1.0)

    end = trial.block_pos()
    offset = end[:2] - np.array([bin_x, bin_y])
    inside = bool(np.all(np.abs(offset) <= BIN_INNER_HALF_M))
    speed = float(np.linalg.norm(data.body(trial.block).cvel))
    others = max(
        float(np.linalg.norm(data.body(n).xpos - trial.others_start[n]))
        for n in trial.others
    )
    reach_mm, slip_mm = trial.worst_reach * 1000, slip * 1000
    distance_mm = float(np.linalg.norm(offset)) * 1000
    return [
        (
            trial.worst_reach <= REACH_LIMIT_M,
            f"worst miss of a target {reach_mm:.1f} mm",
        ),
        (len(jaws) == 2, f"both jaws touch the block after closing: {sorted(jaws)}"),
        (lifted > 0.04, f"block lifted {lifted * 1000:.0f} mm"),
        (len(still_held) == 2, f"still held over the bin, slipped {slip_mm:.1f} mm"),
        (
            inside and speed < 0.01,
            f"block rests {distance_mm:.0f} mm from the bin centre",
        ),
        (
            others <= OTHERS_LIMIT_M,
            f"other blocks moved at most {others * 1000:.2f} mm",
        ),
        (data.time <= TIME_LIMIT_S, f"simulated time {data.time:.1f} s"),
    ]


def main() -> int:
    parser = argparse.ArgumentParser(description="One scripted pick and place.")
    parser.add_argument("--block", default="block_red_0")
    parser.add_argument("--bin", default="bin_red")
    args = parser.parse_args()

    trial = Trial(args.block, args.bin)
    results = run(trial)
    for passed, text in results:
        print("PASS" if passed else "FAIL", text)
    done = all(passed for passed, _ in results)
    print("PASS" if done else "FAIL", f"pick and place of {args.block} into {args.bin}")
    return 0 if done else 1


if __name__ == "__main__":
    sys.exit(main())
