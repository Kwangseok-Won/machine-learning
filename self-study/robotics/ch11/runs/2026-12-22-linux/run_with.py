"""Run one class script of R/en/slam12 with one thing changed, without editing the class code.

usage: python run_with.py [--functions sin,cos --library <c-library | path of ucrtbase.dll>] [--start X Y]
                          [--pass-pillar 36,66] [--map <file.npy>] <script> [its arguments]

--functions, --library  take these NumPy functions of 64-bit numbers from the C library of this Linux (through Python's
                        math module) or from the C runtime of Windows (see windows_math.py)
--start X Y             let the lap start at (X, Y) and not at (2.75, 1.5)
--pass-pillar 36,66     let ray 45 of scan 36 and (or) ray 135 of scan 66 pass the pillar (0.7, 5.3) that they only touch
--map <file.npy>        let build_map give a map with these log-odds (the "values" that rays_and_cells.py saves)
"""

import argparse
import math
import runpy
import sys
from pathlib import Path

import numpy as np

C_NAMES = {"arctan2": ("atan2", 2)}                      # the other names are the same in both, with one argument
BEHIND_THE_PILLAR = {36: (45, 8.25), 66: (135, 1.75)}    # scan: (ray, distance to the wall x = 0). Beyond 8 m is nan


def replace_functions(names: list[str], library: str) -> None:
    from windows_math import WindowsMath, elementwise

    windows = None if library == "c-library" else WindowsMath(library)
    for name in names:
        c_name, n_arguments = C_NAMES.get(name, (name, 1))
        if windows is None:
            setattr(np, name, elementwise(getattr(math, c_name)))
        else:
            setattr(np, name, windows.ufunc(c_name, n_arguments))


def pass_pillar(scans: list[int]) -> None:
    import room_scene

    import mujoco

    state = {"scan": 0}
    real_make_room, real_multi_ray = room_scene.make_room, mujoco.mj_multiRay

    def make_room():
        state["scan"] = 0                                # drive_log makes the room once and then scans pose after pose
        return real_make_room()

    def multi_ray(*args):
        real_multi_ray(*args)
        ranges, count = args[8], args[10]
        if state["scan"] in scans and count == 180:
            ray, distance = BEHIND_THE_PILLAR[state["scan"]]
            ranges[ray] = distance
        state["scan"] += 1

    room_scene.make_room, mujoco.mj_multiRay = make_room, multi_ray


def give_map(path: str) -> None:
    import grid_tools

    def build_map(poses, scans):
        grid = grid_tools.OccupancyGrid()
        grid.values = np.load(path)
        return grid

    grid_tools.build_map = build_map


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--functions")
    parser.add_argument("--library", default="c-library")
    parser.add_argument("--start", nargs=2, type=float)
    parser.add_argument("--pass-pillar")
    parser.add_argument("--map")
    parser.add_argument("script")
    parser.add_argument("arguments", nargs=argparse.REMAINDER)
    options = parser.parse_args()

    if options.functions:
        replace_functions(options.functions.split(","), options.library)
    sys.path.insert(0, str(Path.cwd()))                  # the class modules: run this from a scratch copy of v3c11
    if options.start:
        import drive_data

        drive_data.START_POSE = np.array([*options.start, 0.0])
    if options.pass_pillar:
        pass_pillar([int(scan) for scan in options.pass_pillar.split(",")])
    if options.map:
        give_map(options.map)
    sys.argv = [options.script, *options.arguments]
    sys.path.insert(0, str(Path(options.script).resolve().parent))
    runpy.run_path(options.script, run_name="__main__")


if __name__ == "__main__":
    main()
