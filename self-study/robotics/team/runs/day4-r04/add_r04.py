"""Add the R-04 row to the requirements table of robo-cleaner (day 4).

Usage: python add_r04.py <project folder> <preview file> [--write]

Without --write it only writes the new text to <preview file>. With --write it
also writes docs/requirements.md in the project. It never stages or commits.
The project must be at the pushed commit with a clean docs/requirements.md.
"""

import hashlib
import subprocess
import sys
from pathlib import Path

HEAD = "bc3b6043983982a10273846c5b422ffb4029236e"
STATUS = ["?? .vscode/settings.json"]
PATH = "docs/requirements.md"
AFTER = "| R-03 | 성능 |"
ROW = (
    "| R-04 | 기능 | 집기에 실패하면 같은 물건을 한 번 더 집습니다.<br />"
    "두 번째에도 실패하면 사유를 기록하고 "
    "다음 대상으로 넘어가거나 episode를 마칩니다.<br />"
    '실패는 집기를 마친 뒤 "잡았는지"(D06의 ④)가 False인 경우입니다. '
    "| Should "
    "| 실패해도 episode를 끝내려는 것입니다. D01에 글자 그대로는 없습니다.<br />"
    "다시 집는 시간도 R-03의 120초에 들어갑니다. "
    "3일차 교안 6쪽의 예시안 A는 2회까지 다시 시도합니다. "
    "| T-05 |"
)


def git(repo, *args):
    result = subprocess.run(
        ["git", "-C", str(repo), *args], capture_output=True, check=False
    )
    if result.returncode != 0:
        raise SystemExit(f"git {' '.join(args)} failed: {result.stderr!r}")
    return result.stdout


def main():
    project, preview = Path(sys.argv[1]), Path(sys.argv[2])
    do_write = "--write" in sys.argv[3:]

    head = git(project, "rev-parse", "HEAD").decode().strip()
    assert head == HEAD, f"HEAD is {head}"
    status = git(project, "status", "--porcelain", "-uall").decode().splitlines()
    assert status == STATUS, f"status is {status}"
    blob = git(project, "cat-file", "blob", f"HEAD:{PATH}")
    data = (project / PATH).read_bytes()
    assert data.count(b"\r") == data.count(b"\r\n") == data.count(b"\n"), "not CRLF"
    assert data.replace(b"\r\n", b"\n") == blob, "working file differs from HEAD"

    lines = data.decode("utf-8").split("\r\n")
    starts = [i for i, line in enumerate(lines) if line.startswith(AFTER)]
    assert len(starts) == 1, starts
    at = starts[0]
    assert lines[at + 1] == "", "R-03 is not the last row of its table"
    assert not any(line.startswith("| R-04 | 기능") for line in lines), "row exists"
    header = lines[at - 4]
    assert header == "| ID | 종류 | 요구사항 | 우선 | 근거 | 확인 |", header
    assert ROW.count("|") == header.count("|") == 7

    new_lines = [*lines[: at + 1], ROW, *lines[at + 1 :]]
    new = "\r\n".join(new_lines).encode("utf-8")
    preview.write_bytes(new)
    print(f"preview: {preview} ({len(data)} -> {len(new)} bytes)")
    print(f"inserted after line {at + 1}: {ROW}")
    if not do_write:
        print("dry run: project not written")
        return
    (project / PATH).write_bytes(new)
    assert (project / PATH).read_bytes() == new
    print(f"written: {PATH} sha256 {hashlib.sha256(new).hexdigest()}")


if __name__ == "__main__":
    main()
