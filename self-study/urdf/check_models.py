"""Check the complete Chapter 6 models and the three intentional parser errors.

See study-urdf.yml for the isolated environment. Neither lesson Python files
nor arbitrary XML fragments in the decks are executed.
"""

import ast
import json
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

import xacro
from generate import XSD
from lxml import etree

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
EXAMPLES = STUDY / "robotics/en/06-urdf"


def lesson_strings(filename):
    """Read only literal assignments, including b04's constant f-string."""
    tree = ast.parse((EXAMPLES / filename).read_bytes(), filename)

    def literal(node):
        # ast.literal_eval rejects f-strings even when they have no interpolation.
        # Consume only constant parts. Any expression in braces must fail.
        if isinstance(node, ast.JoinedStr):
            return "".join(ast.literal_eval(part) for part in node.values)
        if isinstance(node, ast.Dict):
            return {
                ast.literal_eval(k): literal(v)
                for k, v in zip(node.keys, node.values, strict=True)
            }
        return ast.literal_eval(node)

    return {
        stmt.targets[0].id: literal(stmt.value)
        for stmt in tree.body
        if isinstance(stmt, ast.Assign)
        and isinstance(stmt.targets[0], ast.Name)
        and stmt.targets[0].id in {"text", "TWO_LINKS", "MISTAKES"}
    }


def waist_examples():
    page = STUDY / "robotics/ch6/page/urdf.html"
    doc = etree.HTML(page.read_bytes(), parser=etree.HTMLParser(encoding="utf-8"))
    (chapter,) = doc.xpath('//pre[@data-lang="xml"]/code[contains(., "waist_only")]')
    decks = json.loads((STUDY / "decks/examples.json").read_bytes())
    yield "chapter 6", "".join(chapter.itertext()).encode()
    yield "URDF slide 8", decks["urdf"]["8"]["code"].encode()
    yield "b01", lesson_strings("b01_first_urdf.py")["text"].encode()


def arm_examples():
    yield "two_link_arm.urdf", (EXAMPLES / "two_link_arm.urdf").read_bytes()
    # Default model and the modified arm lengths from labs 26 and 28.
    for filename, arguments in (
        ("example_arm.urdf.xacro", {"tool_length": "0.12"}),
        ("three_joint_arm.urdf.xacro", {"upper": "0.25", "fore": "0.15"}),
        ("revised/three_joint_arm.urdf.xacro", {"upper": "0.25", "fore": "0.15"}),
    ):
        for values in ({}, arguments):
            document = xacro.process_file(
                str(EXAMPLES / filename), mappings=values.copy()
            )
            xml = document.toxml(encoding="utf-8")
            # A valid URDF with the old dimensions would also pass both parsers.
            # Check the offsets that each lab asks the reader to change.
            root = etree.fromstring(xml)
            for parameter, length in values.items():
                joint = "elbow" if parameter == "upper" else "tip_joint"
                xyz = root.find(f"joint[@name='{joint}']/origin").get("xyz")
                if float(xyz.split()[2]) != float(length):
                    raise ValueError(f"{filename}: {parameter} did not update {joint}")
            yield f"{filename} {values or 'default'}", xml


def mistakes():
    data = lesson_strings("b04_urdf_mistakes.py")
    output = (EXAMPLES / "outputs/b04_urdf_mistakes.txt").read_text(encoding="utf-8")
    expected = dict(
        re.findall(r"^\[(.+)\]\n +check_urdf +: (.+)$", output, re.MULTILINE)
    )
    if len(expected) != 3 or expected.keys() != data["MISTAKES"].keys():
        raise ValueError("Expected the three recorded b04 parser failures")
    for label, body in data["MISTAKES"].items():
        xml = f'<robot name="r">{data["TWO_LINKS"]}{body}</robot>'
        yield label, xml.encode(), expected[label]


def main():
    checker = shutil.which("check_urdf")
    if not checker:
        raise RuntimeError("Install cmeel-urdfdom to run check_urdf")
    schema = etree.XMLSchema(etree.parse(str(XSD)))
    parser = etree.XMLParser(resolve_entities=False, no_network=True)
    with tempfile.TemporaryDirectory() as directory:
        path = Path(directory) / "model.urdf"

        def check(name, xml, expected_error=None):
            # The three b04 models also pass the XSD. Their faults require
            # the native parser's joint and kinematic-tree checks.
            root = etree.fromstring(xml, parser)
            if not schema.validate(root):
                raise ValueError(f"{name}: {schema.error_log}")
            path.write_bytes(xml)
            result = subprocess.run(
                [checker, str(path)],
                check=False,
                capture_output=True,
                text=True,
                timeout=15,
            )
            output = result.stdout + result.stderr
            if expected_error:
                if result.returncode == 0 or expected_error not in output:
                    raise ValueError(f"{name}: expected {expected_error}, got {output}")
            elif result.returncode or "root Link: base_link " not in output:
                raise ValueError(f"{name}: {output}")
            print(f"PASS {name}")

        for name, xml in waist_examples():
            check(name, xml)
        for name, xml in arm_examples():
            check(name, xml)
        for name, xml, error in mistakes():
            check(name, xml, error)

    # Guard against a schema that fails to enforce the joint type enumeration.
    arm = etree.parse(str(EXAMPLES / "two_link_arm.urdf"), parser)
    arm.find("joint").set("type", "revolut")
    if schema.validate(arm):
        raise ValueError("The XSD accepted an invalid joint type")
    print("PASS XSD rejects misspelled joint type")


if __name__ == "__main__":
    main()
