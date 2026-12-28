"""Extract browser editor rules from the urdfdom release used by ROS 2 Lyrical."""

import argparse
import hashlib
import json
from pathlib import Path
from xml.etree import ElementTree as ET

HERE = Path(__file__).resolve().parent
VERSION = "6.0.0"
XSD = HERE / f"urdf-{VERSION}.xsd"
SHA256 = "25411c2d5e143fa10344e64535cddcd74913d0d137c3e72acfea45ccfc9c4f29"


def content(group, rule, elements):
    """Read the groups used by this XSD, including the optional choice in sensor."""
    repeated = group.get("maxOccurs") == "unbounded"
    choice = group.tag == "choice"
    options = []
    for child in group:
        if child.tag == "any" and child.get("processContents") == "lax":
            rule["anyChildren"] = True
            continue
        if child.tag == "choice":
            content(child, rule, elements)
            continue
        if child.tag != "element":
            raise ValueError(f"Unsupported URDF particle: {child.tag}")
        name = child.attrib["name"]
        kind = child.get("type")
        if kind is None:
            # Anonymous empty element in the transmission extension.
            kind = name
            elements[kind] = element(child.find("complexType"), elements)
        elif kind.startswith("xs:"):
            elements[kind] = {"children": {}, "attrs": {}, "text": kind}
        rule["children"][name] = kind
        # An unbounded sequence or choice can repeat even children marked maxOccurs=1.
        if not repeated and child.get("maxOccurs", "1") == "1":
            rule.setdefault("singleChildren", []).append(name)
        if choice:
            options.append(name)
        elif group.get("minOccurs") != "0" and child.get("minOccurs") != "0":
            rule.setdefault("requiredChildren", []).append(name)
    if choice and not repeated:
        optional = group.get("minOccurs") == "0" or any(
            c.get("minOccurs") == "0" for c in group
        )
        rule["optionalChoice" if optional else "requiredChoice"] = options


def element(node, elements):
    rule = {"children": {}, "attrs": {}}
    for child in node:
        if child.tag == "attribute":
            name = child.attrib["name"]
            rule["attrs"][name] = child.attrib["type"]
            if child.get("use") == "required":
                rule.setdefault("required", []).append(name)
        elif child.tag in ("all", "sequence", "choice"):
            content(child, rule, elements)
        else:
            raise ValueError(f"Unsupported URDF declaration: {child.tag}")
    return rule


def schema():
    raw = XSD.read_bytes().replace(b"\r\n", b"\n")
    if hashlib.sha256(raw).hexdigest() != SHA256:
        raise ValueError(
            f"Verify {XSD.name} against the urdfdom release and update SHA256"
        )
    root = ET.fromstring(raw)
    for node in root.iter():
        node.tag = node.tag.removeprefix("{http://www.w3.org/2001/XMLSchema}")
    types = {}
    for node in root.findall("simpleType"):
        values = [v.attrib["value"] for v in node.findall("restriction/enumeration")]
        if not values:
            raise ValueError(f"Expected an enumeration for {node.attrib['name']}")
        types[node.attrib["name"]] = {"values": values}
    elements = {}
    for node in root.findall("complexType"):
        elements[node.attrib["name"]] = element(node, elements)
    elements["robot"] = element(
        root.find("element[@name='robot']/complexType"), elements
    )
    return {
        "version": root.attrib["version"],
        "urdfdom": VERSION,
        "elements": elements,
        "types": types,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    rules = schema()
    text = json.dumps(rules, separators=(",", ":")) + "\n"
    path = HERE / "schema.json"
    if args.check:
        if not path.is_file() or path.read_text(encoding="utf-8") != text:
            raise SystemExit(
                "schema.json is out of date. Run python -B urdf/generate.py"
            )
    else:
        path.write_text(text, encoding="utf-8", newline="\n")
    print(f"URDF {rules['version']} editor rules from urdfdom {VERSION}")


if __name__ == "__main__":
    main()
