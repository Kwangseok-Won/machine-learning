"""Install the day-4 result of the scratch clone into the learner's project folder.

Usage: python install_day4.py <clone> <project> <archive manifest> <out json> [--write]

Without --write it only checks the preconditions and prints the plan.
Every existing file keeps the line ends it has on disk now. A new file takes the
line ends of its siblings in the project: Markdown under docs/ is CRLF there,
Python under scripts/ is LF there. Git normalizes both (core.autocrlf=true).
The index is never touched; nothing is committed.
"""

import hashlib
import json
import subprocess
import sys
from pathlib import Path

BASE = "424a238"
HEAD = "893018f"
EXPECTED_PROJECT = {
    "M  .gitignore",
    "A  docs/img/scene_v0.png",
    "A  docs/img/scene_v0_top.png",
    "M  pyproject.toml",
    "M  uv.lock",
    "?? .vscode/settings.json",
    "?? scripts/docker.sh",  # the learner's own file, made at 15:04; left alone
}
STAGED = [
    ".gitignore",
    "docs/img/scene_v0.png",
    "docs/img/scene_v0_top.png",
    "pyproject.toml",
    "uv.lock",
]
EXPECTED_CLONE = {
    " M README.md",
    " M docs/scene.md",
    " M scenes/desk_v0.xml",
    " M scripts/render_scene.py",
    "?? docs/architecture.md",
    "?? scripts/check_scene.py",
    "?? scripts/fetch_model.py",
}
NEW_FILE_EOL = {
    "docs/architecture.md": b"\r\n",
    "scripts/check_scene.py": b"\n",
    "scripts/fetch_model.py": b"\n",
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


def eol_of(data):
    crlf = data.count(b"\r\n")
    lone_lf = data.count(b"\n") - crlf
    lone_cr = data.count(b"\r") - crlf
    if lone_cr:
        raise SystemExit("lone CR found")
    if crlf and lone_lf:
        return None  # mixed
    return b"\r\n" if crlf else b"\n"


def to_lf(data):
    return data.replace(b"\r\n", b"\n")


def main():
    clone, project, manifest_path, out_path = (Path(a) for a in sys.argv[1:5])
    do_write = "--write" in sys.argv[5:]
    problems = []

    # 1. project preconditions
    head = git(project, "rev-parse", "HEAD").strip()
    if not head.startswith(HEAD):
        problems.append(f"project HEAD is {head}")
    status = {
        line
        for line in git(project, "status", "--porcelain", "-uall").splitlines()
        if line
    }
    if status != EXPECTED_PROJECT:
        extra = sorted(status - EXPECTED_PROJECT)
        missing = sorted(EXPECTED_PROJECT - status)
        problems.append(f"project status differs: extra {extra}, missing {missing}")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    by_path = {f["path"]: f for f in manifest["files"]}
    for path in STAGED:
        blob = git(project, "cat-file", "blob", f":{path}", text=False)
        if sha(blob) != by_path[path]["index_sha256"]:
            problems.append(f"staged {path} differs from the archive")

    # 2. clone state
    if not git(clone, "rev-parse", "HEAD").strip().startswith(BASE):
        problems.append("clone HEAD is not the base")
    clone_status = {
        line
        for line in git(clone, "status", "--porcelain", "-uall").splitlines()
        if line
    }
    if clone_status != EXPECTED_CLONE:
        problems.append(
            f"clone status differs: {sorted(clone_status ^ EXPECTED_CLONE)}"
        )
    paths = sorted(line[3:] for line in clone_status)

    # 3. plan
    plan = []
    for path in paths:
        src = (clone / path).read_bytes()
        if b"\0" in src:
            problems.append(f"{path} looks binary")
            continue
        dst = project / path
        if dst.exists():
            current = dst.read_bytes()
            eol = eol_of(current)
            if eol is None:
                problems.append(f"{path} has mixed line ends in the project")
                continue
            # the tracked file must still be unmodified: content equals the index blob
            blob = git(project, "cat-file", "blob", f":{path}", text=False)
            if to_lf(current) != to_lf(blob):
                problems.append(f"{path} was edited in the project")
            kind = "modify"
        else:
            eol = NEW_FILE_EOL[path]
            kind = "add"
        body = to_lf(src)
        data = body if eol == b"\n" else body.replace(b"\n", b"\r\n")
        plan.append(
            {
                "path": path,
                "kind": kind,
                "eol": "CRLF" if eol == b"\r\n" else "LF",
                "data": data,
            }
        )

    for item in plan:
        size = len(item["data"])
        print(f"{item['kind']:6} {item['eol']:4} {size:6} bytes  {item['path']}")
    if problems:
        print("PROBLEMS:")
        for p in problems:
            print("  " + p)
        raise SystemExit(1)
    if not do_write:
        print("dry run: nothing written")
        return

    # 4. write
    for item in plan:
        dst = project / item["path"]
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_bytes(item["data"])

    # 5. verify
    record = []
    for item in plan:
        got = (project / item["path"]).read_bytes()
        want = to_lf((clone / item["path"]).read_bytes())
        assert to_lf(got) == want, item["path"]
        assert eol_of(got) == (b"\r\n" if item["eol"] == "CRLF" else b"\n"), item[
            "path"
        ]
        record.append(
            {
                "path": item["path"],
                "kind": item["kind"],
                "eol": item["eol"],
                "bytes": len(got),
                "sha256": sha(got),
                "sha256_lf": sha(to_lf(got)),
            }
        )
    tracked = [i["path"] for i in plan if i["kind"] == "modify"]
    diff_project = git(project, "diff", "--", *tracked)
    diff_clone = git(clone, "diff", BASE, "--", *tracked)
    assert diff_project == diff_clone, "git diff of the project differs from the clone"
    out_path.write_text(
        json.dumps(
            {"installed": record, "diff_equal_to_clone": True},
            indent=1,
            ensure_ascii=False,
        )
        + "\n",
        encoding="utf-8",
    )
    lines = len(diff_project.splitlines())
    print(
        f"written and verified: {len(record)} files; "
        f"git diff equals the clone's ({lines} lines)"
    )


if __name__ == "__main__":
    main()
