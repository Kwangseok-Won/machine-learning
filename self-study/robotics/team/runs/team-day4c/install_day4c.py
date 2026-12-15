"""Check the project against the snapshot, install the four scope files, stage them.

Usage: python install_day4c.py <snapshot json> <out json> [--write]

Without --write it only compares. It never commits.
"""

import hashlib
import json
import subprocess
import sys
from pathlib import Path

SCOPE = [
    "README.md",
    "scripts/render_scene.py",
    "scripts/check_scene.py",
    "scripts/fetch_model.py",
]


def git(repo, *args, text=True):
    result = subprocess.run(
        ["git", "-C", str(repo), *args],
        capture_output=True,
        check=False,
        text=text,
        encoding="utf-8" if text else None,
    )
    if result.returncode != 0:
        raise SystemExit(f"git {' '.join(args)} failed: {result.stderr}")
    return result.stdout


def sha(data):
    return hashlib.sha256(data).hexdigest()


def eol_of(data):
    crlf = data.count(b"\r\n")
    lone_lf = data.count(b"\n") - crlf
    if data.count(b"\r") != crlf:
        return "lone CR"
    if crlf and lone_lf:
        return "mixed"
    return "CRLF" if crlf else "LF"


def to_lf(data):
    return data.replace(b"\r\n", b"\n")


def main():
    snapshot = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    out_path = Path(sys.argv[2])
    do_write = "--write" in sys.argv[3:]
    project, clone = Path(snapshot["project"]), Path(snapshot["clone"])
    problems = []

    if git(project, "rev-parse", "HEAD").strip() != snapshot["head"]:
        problems.append("HEAD moved")
    index = {}
    for line in git(project, "ls-files", "-s").splitlines():
        meta, path = line.split("\t", 1)
        mode, blob, _ = meta.split()
        index[path] = {"mode": mode, "blob": blob}
    if index != snapshot["index"]:
        changed = sorted(
            p
            for p in set(index) | set(snapshot["index"])
            if index.get(p) != snapshot["index"].get(p)
        )
        problems.append(f"index differs: {changed}")
    for path, entry in snapshot["worktree_scope"].items():
        if sha((project / path).read_bytes()) != entry["sha256"]:
            problems.append(f"working file {path} differs from the snapshot")
    status = [
        line
        for line in git(project, "status", "--porcelain", "-uall").splitlines()
        if line
    ]
    if status != snapshot["status_porcelain"]:
        extra = sorted(set(status) - set(snapshot["status_porcelain"]))
        gone = sorted(set(snapshot["status_porcelain"]) - set(status))
        problems.append(f"status differs: new {extra}, gone {gone}")

    plan = []
    for path in SCOPE:
        src = (clone / path).read_bytes()
        current = (project / path).read_bytes()
        want, have = eol_of(src), eol_of(current)
        if want != have:
            problems.append(
                f"{path}: line ends {want} in the clone, {have} in the project"
            )
        plan.append((path, src))
        print(f"{path}: {have} -> {want}, {len(current)} -> {len(src)} bytes")

    if problems:
        print("PROBLEMS:")
        for p in problems:
            print("  " + p)
        raise SystemExit(1)
    print("project equals the snapshot")
    if not do_write:
        print("dry run: nothing written")
        return

    record = []
    for path, src in plan:
        (project / path).write_bytes(src)
        got = (project / path).read_bytes()
        assert to_lf(got) == to_lf((clone / path).read_bytes()), path
        record.append({"path": path, "bytes": len(got), "sha256": sha(got)})
    git(project, "add", "--", *SCOPE)
    staged = git(project, "diff", "--cached", "--name-status").splitlines()
    out_path.write_text(
        json.dumps({"installed": record, "staged": staged}, indent=1) + "\n",
        encoding="utf-8",
    )
    print("installed and staged; the index now holds:")
    for line in staged:
        print("  " + line)


if __name__ == "__main__":
    main()
