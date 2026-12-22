"""Load the chapter 13 class modules from a folder under English names.

The class code (src/13-path-planning of the course repository) names its modules,
functions and constants in Korean. The English rewrite
(self-study/robotics/en/13-path-planning) uses the names of
self-study/robotics/en/glossary.md. load(folder) returns one view with the English
names for either folder, so every run in this folder can be repeated on both and
must print the same numbers.

The Korean strings below are the class code's own names, quoted as data so that its
modules can be imported unchanged. Nothing here edits the class files: a run that
moves the goal or the walls sets the attribute on the loaded module only.
"""
import importlib
import sys
from pathlib import Path

# English module -> (class module, {English attribute: class attribute})
CLASS_NAMES = {
    "u_wall_scene": ("디귿장면", {
        "START": "시작", "GOAL": "목표", "WALLS": "벽들", "distance_to_wall": "벽까지",
        "SENSING_RANGE": "감지_범위",
    }),
    "pointbot": ("점로봇", {"limit_speed": "속도_제한", "MAX_SPEED": "최대_속도"}),
    "potential_field": ("퍼텐셜", {
        "potential": "퍼텐셜", "negative_gradient": "내리막", "GOAL": "목표",
        "ATTRACTIVE_GAIN": "당김", "REPULSIVE_GAIN": "밂", "REPULSIVE_RANGE": "밂_범위",
    }),
    "grid_search": ("격자탐색", {"search": "탐색", "passable_neighbors": "갈_수_있는_이웃"}),
    "two_link": ("두링크", {
        "UPPER_ARM": "위팔", "FOREARM": "아래팔", "arm_points": "팔_점들", "jacobian2": "야코비안2",
    }),
    "arm_cspace": ("팔공간", {
        "LINK_RADIUS": "링크_반지름", "OBSTACLES": "장애물들", "clearance": "여유",
        "segment_in_collision": "선분_충돌",
    }),
}
# The method name that search() takes for Dijkstra's algorithm
DIJKSTRA = {"english": "Dijkstra", "class": "다익스트라"}


class ModuleView:
    """Read and set a module's attributes by their English names."""

    def __init__(self, module, names):
        object.__setattr__(self, "_module", module)
        object.__setattr__(self, "_names", names)

    def __getattr__(self, name):
        return getattr(self._module, self._names.get(name, name))

    def __setattr__(self, name, value):
        setattr(self._module, self._names.get(name, name), value)


class ClassCode:
    """The six modules of one folder, each as a ModuleView."""

    def __init__(self, folder):
        folder = Path(folder).resolve()
        self.folder = folder
        self.kind = "english" if (folder / "potential_field.py").exists() else "class"
        if self.kind == "class" and not (folder / "퍼텐셜.py").exists():
            raise SystemExit(f"no chapter 13 code in {folder}")
        sys.path.insert(0, str(folder))
        self.dijkstra = DIJKSTRA[self.kind]
        for english, (korean, names) in CLASS_NAMES.items():
            if self.kind == "english":
                view = ModuleView(importlib.import_module(english), {})
            else:
                view = ModuleView(importlib.import_module(korean), names)
            setattr(self, english, view)


def load(folder):
    return ClassCode(folder)


def code_folder_from_args(argv=None):
    """The folder after --code (required), as given on the command line."""
    argv = sys.argv[1:] if argv is None else argv
    if "--code" not in argv:
        raise SystemExit("usage: <script> --code <folder with the chapter 13 code>")
    return argv[argv.index("--code") + 1]
