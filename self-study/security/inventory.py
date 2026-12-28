# /// script
# requires-python = ">=3.12"
# dependencies = ["pyyaml==6.0.3"]
# ///
"""Build a CycloneDX inventory from both application locks and the browser runtimes."""

import argparse
import json
import re
import tomllib
from pathlib import Path
from urllib.parse import quote

import yaml

ROOT = Path(__file__).resolve().parents[1]


def locked_packages():
    # pnpm 12 writes two YAML documents. The first only describes pnpm itself.
    with (ROOT / "pnpm-lock.yaml").open(encoding="utf-8") as stream:
        for doc in yaml.safe_load_all(stream):
            if doc["lockfileVersion"] != "9.0":
                raise ValueError("Unsupported pnpm lockfile format")
            for key in doc["packages"]:
                name, version = key.rsplit("@", 1)
                yield "npm", name, version

    with (ROOT / "api/uv.lock").open("rb") as stream:
        for package in tomllib.load(stream)["package"]:
            if package["source"] == {"virtual": "."}:
                continue
            if package["source"].get("registry") != "https://pypi.org/simple":
                raise ValueError("Review new Python dependency source")
            yield "PyPI", package["name"], package["version"]


def library(ecosystem, name, version):
    purl = f"pkg:{ecosystem.lower()}/{quote(name)}@{quote(version, safe='')}"
    return {
        "type": "library",
        "name": name,
        "version": version,
        "purl": purl,
        "bom-ref": purl,
    }


def runtime(name, version, files):
    # The digests identify individual files, not the full npm tarballs.
    return {
        **library("npm", name, version),
        "components": [
            {
                "type": "file",
                "name": filename,
                "hashes": [{"alg": "SHA-256", "content": digest}],
            }
            for filename, digest in sorted(files.items())
        ],
    }


def browser_runtimes():
    lab = json.loads((ROOT / "robotics/lab/data/lessons.json").read_bytes())
    yield runtime(
        "@mujoco/mujoco",
        lab["source"]["class_server"]["mujoco"],
        {name: meta["sha256"] for name, meta in lab["vendor"].items()},
    )
    runner = (ROOT / "robotics/day2/page/runner.js").read_text(encoding="utf-8")
    match = re.search(r"const VERSION = '([\d.]+)'", runner)
    if not match:
        raise ValueError("Cannot determine the runner's Pyodide version")
    files = json.loads((ROOT / "app_tools/pyodide.json").read_bytes())
    yield runtime("pyodide", match[1], files)


def check_scan(report, packages):
    """Reject partial scans, including a scan of only pnpm's first YAML document."""
    scanned = set()
    for source in json.loads(report.read_bytes())["results"]:
        for row in source["packages"]:
            item = row["package"]
            scanned.add((item["ecosystem"], item["name"], item["version"]))
            for advisory in row.get("vulnerabilities", []):
                print(item["name"], item["version"], advisory["id"])
    missing = packages - scanned
    if missing:
        raise ValueError(
            f"OSV missed {len(missing)} packages, including {min(missing)}"
        )
    print(f"OSV checked all {len(packages)} libraries")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--osv-report", type=Path, help="OSV JSON with --all-packages")
    args = parser.parse_args()
    packages = set(locked_packages())
    for ecosystem, required in (("npm", "next"), ("PyPI", "fastapi")):
        names = [name for eco, name, _ in packages if eco == ecosystem]
        if required not in names:
            raise ValueError(f"Missing {required} from dependency lock")
        print(f"{ecosystem}: {len(names)} packages")
    components = [library(*item) for item in sorted(packages)]
    runtimes = list(browser_runtimes())
    components.extend(runtimes)
    bom = {
        "$schema": "http://cyclonedx.org/schema/bom-1.7.schema.json",
        "bomFormat": "CycloneDX",
        "specVersion": "1.7",
        "version": 1,
        "metadata": {"component": {"type": "application", "name": "self-study"}},
        "components": components,
    }
    args.output.write_text(json.dumps(bom, indent=2) + "\n", encoding="utf-8")
    if args.osv_report:
        packages.update(("npm", row["name"], row["version"]) for row in runtimes)
        check_scan(args.osv_report, packages)


if __name__ == "__main__":
    main()
