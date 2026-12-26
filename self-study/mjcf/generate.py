"""Extract the MJCF editor rules and configure the shared XML workspace."""

import argparse
import hashlib
import json
import tomllib
from pathlib import Path
from xml.etree import ElementTree as ET

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
SHA256 = {
    "3.17.0": "c46a0d04ebcf2b1bcea2e09332af867cb67c96d0b0c2d60a3256072718524a4e",
    "4.0.1": "82357103334ca30489210c9d56dc09e52bb668d97b94d391963a39632323c27f",
}


def versions():
    lab = json.loads((STUDY / "robotics/lab/data/lessons.json").read_bytes())
    with (STUDY / "robotics/team/repo/uv.lock").open("rb") as lock:
        packages = tomllib.load(lock)["package"]
    team = next(p["version"] for p in packages if p["name"] == "mujoco")
    return {"class": lab["source"]["class_server"]["mujoco"], "team": team}


def simple_type(node):
    items = node.find(".//list")
    restriction = node.find("restriction")
    if restriction is None:
        return {"list": items.attrib["itemType"]}
    values = [e.attrib["value"] for e in restriction.findall("enumeration")]
    if values:
        return {"values": values}
    rule = (
        {"list": items.attrib["itemType"]}
        if items is not None
        else {"base": restriction.attrib["base"]}
    )
    for facet in restriction:
        if facet.tag == "simpleType":
            continue
        if facet.tag not in (
            "length",
            "minLength",
            "maxLength",
            "pattern",
            "minInclusive",
            "maxInclusive",
            "minExclusive",
        ):
            raise ValueError(f"Unsupported constraint: {facet.tag}")
        value = facet.attrib["value"]
        rule[facet.tag] = value if facet.tag == "pattern" else int(value)
    return rule


def schema(version):
    path = HERE / f"mjcf-{version}.xsd"
    raw = path.read_bytes().replace(b"\r\n", b"\n")
    if hashlib.sha256(raw).hexdigest() != SHA256.get(version):
        raise ValueError(
            f"Verify {path.name} against the upstream release and update SHA256"
        )
    root = ET.fromstring(raw)
    for node in root.iter():
        node.tag = node.tag.removeprefix("{http://www.w3.org/2001/XMLSchema}")
    types = {e.attrib["name"]: simple_type(e) for e in root.findall("simpleType")}
    elements = {}
    for e in root.findall("complexType"):
        # A tag such as joint can denote distinct types under body and equality.
        children = {
            c.attrib["name"]: c.attrib["type"] for c in e.findall("choice/element")
        }
        attrs = {}
        required = []
        for attr in e.findall("attribute"):
            name = attr.attrib["name"]
            attrs[name] = attr.get("type") or simple_type(attr.find("simpleType"))
            if attr.get("use") == "required":
                required.append(name)
        rule = {"children": children, "attrs": attrs}
        if required:
            rule["required"] = required
        elements[e.attrib["name"]] = rule
    return {"version": version, "elements": elements, "types": types}


def workspace(targets):
    def association(pattern, path):
        return {
            "pattern": pattern,
            "systemId": "${workspaceFolder}/" + path.relative_to(STUDY).as_posix(),
        }

    (urdf,) = (STUDY / "urdf").glob("urdf-*.xsd")
    return {
        "folders": [{"path": "."}],
        "extensions": {"recommendations": ["redhat.vscode-xml"]},
        "settings": {
            "files.associations": {"*.mjcf": "xml", "*.urdf": "xml"},
            "xml.fileAssociations": [
                association(
                    "**/robotics/team/repo/scenes/*.xml",
                    HERE / f"mjcf-{targets['team']}.xsd",
                ),
                association("**/*.mjcf", HERE / f"mjcf-{targets['class']}.xsd"),
                association("**/*.urdf", urdf),
            ],
        },
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    targets = versions()
    models = {key: schema(version) for key, version in targets.items()}
    outputs = {
        HERE / "schema.json": json.dumps(models, separators=(",", ":")),
        STUDY / "mjcf.code-workspace": json.dumps(workspace(targets), indent=2),
    }
    for path, text in outputs.items():
        text += "\n"
        if args.check:
            if not path.is_file() or path.read_text(encoding="utf-8") != text:
                raise SystemExit(
                    f"{path.name} is out of date. Run python -B mjcf/generate.py"
                )
        else:
            path.write_text(text, encoding="utf-8", newline="\n")
    print("MJCF schemas:", targets)


if __name__ == "__main__":
    main()
