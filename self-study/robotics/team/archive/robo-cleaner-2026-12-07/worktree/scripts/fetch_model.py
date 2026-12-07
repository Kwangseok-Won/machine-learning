"""Fetch the SO-101 model of MuJoCo Menagerie into the folder .menagerie/.

A draft written for the learner on 2026-12-01. Edit it.

Usage (from the repository root, once after cloning and after every upgrade of the
mujoco-menagerie package):
    uv run python scripts/fetch_model.py

scenes/desk_v0.xml attaches the arm from .menagerie/models/<name>-<oid>/so101.xml.
This script lets the mujoco-menagerie package download that folder and compare it
with the digests in the package's registry. The folder is not committed
(.gitignore). It is plain files, so the same folder serves Windows and the ROS 2
container that mounts the repository (tried on 2026-12-01: a folder fetched on
Windows was read in the container unchanged).

In the container, python3 can run this script only in an image that has the
mujoco-menagerie package. The course image has not (docs/env.md).

The first run needs the network (about 4 MB from the GitHub release of Menagerie).
Later runs find the folder and download nothing.

The printed lines start with PASS or FAIL and the exit code is 1 when one fails.
"""

import sys
import xml.etree.ElementTree as ET
from importlib import metadata
from pathlib import Path

import mujoco_menagerie as mm

ROOT = Path(__file__).resolve().parent.parent
MODELS = ROOT / ".menagerie"
SCENE = ROOT / "scenes" / "desk_v0.xml"
ROBOT = "robotstudio_so101"
ENTRY = "so101"


def main() -> int:
    robot = mm.get(ROBOT)
    cache = mm.Cache(dir=MODELS)
    version = metadata.version("mujoco-menagerie")
    print(f"mujoco-menagerie {version}, Menagerie commit {mm.commit()}")
    print(f"{robot.display_name}: licence {robot.license}, oid {robot.oid}")

    was_there = cache.is_cached(robot)
    try:
        folder = robot.path(cache, progress=None)
    except mm.MenagerieError as error:
        print(f"FAIL could not fetch {ROBOT}: {error}")
        return 1
    changed = cache.verify(robot)
    named = SCENE.parent / ET.parse(SCENE).getroot().find("./asset/model").get("file")
    wanted = folder / robot.entry(ENTRY).file
    how = "found" if was_there else "downloaded"
    results = [
        (True, f"{how} {folder.relative_to(ROOT).as_posix()}"),
        (
            not changed,
            f"files match the digests recorded at download: {changed or 'all'}",
        ),
        (
            named.resolve() == wanted.resolve(),
            f"{SCENE.name} attaches {wanted.name} of it",
        ),
    ]
    for passed, text in results:
        print("PASS" if passed else "FAIL", text)
    if named.resolve() != wanted.resolve():
        print("     the package pins another model version than the scene names.")
        print(f"     Put  ../{wanted.relative_to(ROOT).as_posix()}  into the file")
        print("     attribute of asset/model in the scene, then run check_scene.py")
        print("     and measure_arm.py again.")
    return 0 if all(passed for passed, _ in results) else 1


if __name__ == "__main__":
    sys.exit(main())
