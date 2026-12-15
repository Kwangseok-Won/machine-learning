"""Hold one pose for some control periods in a single process, without ROS 2.

A draft written for the learner on 2026-12-01. Edit it.

Usage (from the repository root):
    uv run python scripts/lockstep_replay.py
    uv run python scripts/lockstep_replay.py --steps 50 --record logs/replay.csv

In the ROS 2 container the core must be on the path of python3:
    PYTHONPATH=src python3 scripts/lockstep_replay.py

It does in one process what the simulator node and the arm node do together in
lockstep: the simulation starts at a keyframe, and in every control period the
command of the held keyframe is written and the simulation advances once. The
course does the same for its point robot in the supplement of chapter 5.

With --record it writes one line per control period (time in ns and six joint
angles, every digit kept). The simulator node writes the same lines with its
record parameter. ros2/check_step3.sh compares the two files: when the nodes
kept in lockstep the files are equal byte for byte.

The printed lines that start with PASS or FAIL are checks, and the exit code is 1
when one fails.
"""

import argparse
import sys
from pathlib import Path

import numpy as np

from robo_cleaner.simulation import (
    TRACE_HEADER,
    DeskSimulation,
    keyframe_command,
)

MAX_MOVE_M = 0.001  # the gripper frame may move this far while the pose is held


def main() -> int:
    parser = argparse.ArgumentParser(description="Hold a pose without ROS 2.")
    parser.add_argument("--keyframe", default="ready", help="where the run starts")
    parser.add_argument("--hold", default="ready", help="the keyframe to command")
    parser.add_argument("--steps", type=int, default=50)
    parser.add_argument("--record", type=Path, help="write the trace to this file")
    args = parser.parse_args()

    sim = DeskSimulation(keyframe=args.keyframe)
    command = keyframe_command(args.hold)
    start = sim.gripper_frame()
    rows = [TRACE_HEADER, sim.trace_row()]
    for _ in range(args.steps):
        sim.step(command)
        rows.append(sim.trace_row())
    end = sim.gripper_frame()
    moved_mm = float(np.linalg.norm(end - start)) * 1000

    period = sim.period_ns / 1e9
    print(f"start {args.keyframe}, hold {args.hold}, {args.steps} steps of {period} s")
    print("gripper frame at the start ({:.3f}, {:.3f}, {:.3f}) m".format(*start))
    print("gripper frame at the end ({:.3f}, {:.3f}, {:.3f}) m".format(*end))
    print(f"simulated time {sim.time_ns / 1e9:.2f} s")
    if args.record:
        args.record.write_text("\n".join(rows) + "\n", encoding="ascii", newline="\n")
        print(f"wrote {len(rows) - 1} rows to {args.record.as_posix()}")
    held = args.keyframe == args.hold
    if held:
        passed = moved_mm <= MAX_MOVE_M * 1000
        print("PASS" if passed else "FAIL", f"gripper frame moved {moved_mm:.3f} mm")
        return 0 if passed else 1
    print(f"gripper frame moved {moved_mm:.3f} mm (the start is another pose)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
