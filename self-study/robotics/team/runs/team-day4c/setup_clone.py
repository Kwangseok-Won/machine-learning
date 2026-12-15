"""Make the scratch clone for the run team-day4c and a snapshot of the project.

Usage: python setup_clone.py <project> <dest folder> <snapshot json>

The clone's commit BASE holds the project's index (the learner's staged day-4
state) exactly: same blob ids. The four files in scope that the learner did not
stage (README.md, scripts/render_scene.py, scripts/check_scene.py,
scripts/fetch_model.py) are copied byte for byte from the project's working
tree as uncommitted changes. .menagerie/ is copied too (git-ignored).
The project is only read.
"""

import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

SCOPE = [
    "README.md",
    "scripts/render_scene.py",
    "scripts/check_scene.py",
    "scripts/fetch_model.py",
]
EXPECTED_CLONE_STATUS = {
    " M README.md",
    " M scripts/render_scene.py",
    "?? scripts/check_scene.py",
    "?? scripts/fetch_model.py",
}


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


def main():
    project, dest, snapshot_path = (Path(a) for a in sys.argv[1:4])
    if dest.exists():
        raise SystemExit(f"{dest} exists already")

    head = git(project, "rev-parse", "HEAD").strip()
    status = [
        line
        for line in git(project, "status", "--porcelain", "-uall").splitlines()
        if line
    ]
    staged = []
    for line in git(project, "diff", "--cached", "--name-status").splitlines():
        kind, path = line.split("\t", 1)
        staged.append((kind, path))
    index = {}
    for line in git(project, "ls-files", "-s").splitlines():
        meta, path = line.split("\t", 1)
        mode, blob, _ = meta.split()
        index[path] = {"mode": mode, "blob": blob}

    git(Path.cwd(), "clone", "--quiet", "--no-hardlinks", str(project), str(dest))
    git(dest, "config", "core.autocrlf", "true")
    git(dest, "checkout", "--quiet", "-b", "day4c")
    for kind, path in staged:
        target = dest / path
        if kind == "D":
            target.unlink()
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(git(project, "cat-file", "blob", f":{path}", text=False))
    git(dest, "add", "-A", "--", *[p for _, p in staged])
    git(
        dest,
        "-c",
        "user.name=scratch",
        "-c",
        "user.email=scratch@localhost",
        "commit",
        "--quiet",
        "-m",
        "base: the learner's staged day-4 state (2026-12-07 16:07)",
    )
    base = git(dest, "rev-parse", "HEAD").strip()
    # The commit must hold exactly the blobs of the project's index.
    for path, entry in index.items():
        got = git(dest, "rev-parse", f"HEAD:{path}").strip()
        if got != entry["blob"]:
            raise SystemExit(f"blob of {path} differs: {got} != {entry['blob']}")
    tree_paths = set(git(dest, "ls-tree", "-r", "--name-only", "HEAD").splitlines())
    if tree_paths != set(index):
        raise SystemExit(f"tree paths differ: {sorted(tree_paths ^ set(index))}")

    for path in SCOPE:
        (dest / path).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(project / path, dest / path)
    clone_status = {
        line
        for line in git(dest, "status", "--porcelain", "-uall").splitlines()
        if line
    }
    if clone_status != EXPECTED_CLONE_STATUS:
        raise SystemExit(f"clone status: {sorted(clone_status)}")
    shutil.copytree(project / ".menagerie", dest / ".menagerie")

    worktree = {}
    for path in [*SCOPE, "scripts/docker.sh"]:
        data = (project / path).read_bytes()
        worktree[path] = {"bytes": len(data), "sha256": sha(data)}
    snapshot = {
        "project": str(project),
        "head": head,
        "status_porcelain": status,
        "staged": [{"kind": k, "path": p} for k, p in staged],
        "index": index,
        "worktree_scope": worktree,
        "clone": str(dest),
        "clone_base": base,
    }
    snapshot_path.write_text(json.dumps(snapshot, indent=1) + "\n", encoding="utf-8")
    print(f"clone {dest} at base {base[:7]}; {len(index)} index entries match")
    print("status of the clone:", sorted(clone_status))


if __name__ == "__main__":
    main()
