"""Validate the complete course models with the XSD and their native runtime.

Run with "class" or "team" in separate environments (study-mjcf.yml).
The lesson scripts are inputs, never imported or executed.
"""

import argparse
import ast
import json
import math
import re
import tempfile
from contextlib import chdir
from pathlib import Path

from generate import versions
from lxml import etree

import mujoco

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
ROBOTICS = STUDY / "robotics"


def schema_for(target):
    version = versions()[target]
    if mujoco.__version__ != version:
        raise RuntimeError(
            f"{target} requires MuJoCo {version}, got {mujoco.__version__}"
        )
    return etree.XMLSchema(etree.parse(str(HERE / f"mjcf-{version}.xsd")))


def standalone(text):
    # Some lessons quote XML fragments, abbreviated examples or URDF documents
    # with a nested <mujoco> extension. Dynamic templates need concrete inputs.
    return (
        re.match(r"\s*<mujoco\b", text) is not None
        and text.rstrip().endswith("</mujoco>")
        and "..." not in text
        and "{" not in text
    )


def class_models():
    examples = json.loads((STUDY / "decks/examples.json").read_text(encoding="utf-8"))
    for deck, slides in examples.items():
        for page, example in slides.items():
            if example["language"] == "xml" and standalone(example["code"]):
                yield f"{deck} p{page}", example["code"]

    notes = (ROBOTICS / "ch4/notes.md").read_text(encoding="utf-8")
    for block in re.finditer(r"^```xml\n(.*?)^```", notes, re.MULTILINE | re.DOTALL):
        if standalone(block[1]):
            yield "ch4/notes.md", block[1]

    # Read literal strings only. In particular, never evaluate f-strings.
    for path in sorted((ROBOTICS / "en").rglob("*.py")):
        if any(part in {"tmp", "members"} for part in path.parts):
            continue
        source = path.read_text(encoding="utf-8")
        if "<mujoco" not in source:
            continue
        for node in ast.walk(ast.parse(source)):
            if (
                isinstance(node, ast.Constant)
                and isinstance(node.value, str)
                and standalone(node.value)
            ):
                yield f"{path.relative_to(ROBOTICS)}:{node.lineno}", node.value

    # Expand both live lab templates using the same controls as the browser.
    scenes = json.loads((ROBOTICS / "lab/data/scenes.json").read_text(encoding="utf-8"))
    for name in ("b15_position_kp", "b19_timestep"):
        scene = scenes[name]
        xml, key = scene["xml"], scene["placeholder"]
        source = (ROBOTICS / f"en/04-mujoco-basics/{name}.py").read_text(
            encoding="utf-8"
        )
        if xml not in source or key not in xml:
            raise ValueError(f"Refresh the lab data for {name}")
        defaults = scene["defaults"]
        if name == "b15_position_kp":
            for kp in defaults["kps"]:
                for damping in ("", f' dampratio="{defaults["dampratio"]}"'):
                    value = f'kp="{kp}"{damping}'
                    yield f"{name} {value}", xml.replace(key, value)
        else:
            for dt in defaults["dts"]:
                yield f"{name} dt={dt}", xml.replace(key, str(dt))


def validate(schema, text):
    parser = etree.XMLParser(resolve_entities=False, no_network=True)
    root = etree.fromstring(text.encode(), parser=parser)
    schema.assertValid(root)
    return root


def step(model):
    data = mujoco.MjData(model)
    mujoco.mj_step(model, data)
    if data.time <= 0 or not all(map(math.isfinite, (*data.qpos, *data.qvel))):
        raise ValueError("The model did not advance to a finite state")


def check_class(schema):
    names = set()
    for name, xml in class_models():
        try:
            root = validate(schema, xml)
            if root.xpath("//*[@file]"):
                raise ValueError("Classroom models must be self-contained")
            step(mujoco.MjModel.from_xml_string(xml))
        except Exception as error:
            raise ValueError(f"{name}: {error}") from error
        names.add(name)
    required = {"basics2 p44", "mujoco p12", "ch4/notes.md"}
    if required - names:
        raise ValueError(f"Missing complete models: {sorted(required - names)}")
    print(f"PASS {len(names)} classroom models and lab configurations")


def check_team(schema):
    import mujoco_menagerie as menagerie

    scene = ROBOTICS / "team/repo/scenes/desk_v0.xml"
    text = scene.read_text(encoding="utf-8")
    root = validate(schema, text)
    # Fetch exactly the registered SO-101, never a URL or path supplied by XML.
    # MuJoCo writes warning logs in the working directory.
    with tempfile.TemporaryDirectory() as tmp, chdir(tmp):
        cache = menagerie.Cache(dir=Path(tmp) / ".menagerie")
        robot = menagerie.get("robotstudio_so101")
        arm = robot.path(cache, progress=None) / robot.entry("so101").file
        if cache.verify(robot):
            raise ValueError("SO-101 assets failed the Menagerie integrity check")
        if root.xpath("//@file") != [f"../{arm.relative_to(tmp).as_posix()}"]:
            raise ValueError("Unexpected asset reference in desk_v0.xml")
        copy = Path(tmp) / "scenes" / scene.name
        copy.parent.mkdir()
        copy.write_text(text, encoding="utf-8")
        model = mujoco.MjModel.from_xml_path(str(copy))
        if model.nu != 6:
            raise ValueError("Expected the six actuators of the SO-101")
        step(model)
        print(f"PASS {scene.name} with {arm.name} ({model.nu} actuators)")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", choices=["class", "team"])
    target = parser.parse_args().target
    schema = schema_for(target)
    if target == "class":
        check_class(schema)
    else:
        check_team(schema)
