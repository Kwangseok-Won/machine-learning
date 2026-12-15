"""Add the R-05, R-06 and R-07 rows to the requirements table of robo-cleaner.

Usage: python add_rows.py <project folder> <preview file> [--write]

Day 4, second pass (2026-12-07). The R-04 row went into the working folder at
17:18 and is still uncommitted. This script puts the charter's words at the
front of the R-04 reason cell and inserts the three rows below R-04, as
self-study/robotics/team/context/codes.md, section 7.5, proposes.

Without --write it only writes the new text to <preview file>. With --write it
also writes docs/requirements.md in the project. It never stages or commits.
The project must be at the pushed commit, with only the R-04 row changed.
"""

import hashlib
import subprocess
import sys
from pathlib import Path

HEAD = "bc3b6043983982a10273846c5b422ffb4029236e"
STATUS = [" M docs/requirements.md", "?? .vscode/settings.json"]
PATH = "docs/requirements.md"
BEFORE_SHA256 = "484d55089c26c7e5363271aac3a58f650ee5ccdb637078a6ad52ef776e631fdd"
HEADER = "| ID | 종류 | 요구사항 | 우선 | 근거 | 확인 |"
R04_START = "| R-04 | 기능 |"
R04_OLD = "| Should | 실패해도 episode를 끝내려는 것입니다."
R04_NEW = (
    '| Should | D02의 "집기 실패 시 재시도". 실패해도 episode를 끝내려는 것입니다.'
)
ROWS = [
    (
        "| R-05 | 안전 "
        "| episode 동안 손끝이 작업 영역 밖에 있는 제어 주기가 0회입니다.<br />"
        "영역 밖 목표를 받으면 거절하고 팔을 움직이지 않습니다.<br />"
        '작업 영역은 이 표 아래의 "작업 영역(잠정)"입니다. '
        "| 안전 "
        "| D08의 S-01, S-03. D01에 글자 그대로는 없습니다.<br />"
        "4일차 교안 7쪽은 안전 개념(D08)을 R-05의 근거로 둡니다. "
        "| T-06 |"
    ),
    (
        "| R-06 | 운영 "
        "| 성공과 실패에 관계없이 episode마다 결과를 `logs/`의 results.csv에 "
        "한 행씩 남깁니다. "
        "| Should "
        '| D02의 "여러 판 평가, 결과 기록", D06의 로그와 ⑨. '
        "D01에 글자 그대로는 없습니다. "
        "| T-07 |"
    ),
    (
        "| R-07 | 기능 "
        "| 정리 규칙에 없는 물건(파란 블록)을 정리 대상으로 선택하지 않습니다.<br />"
        "episode의 처음과 끝에 잰 그 물건 중심 위치 사이의 거리가 5 mm 이하입니다. "
        "| Should "
        '| D01의 "정리할 물건이 아니면 그대로 둡니다", D08의 S-05 '
        "| T-08 |"
    ),
]
NEW_STARTS = ["| R-05 | 안전 |", "| R-06 | 운영 |", "| R-07 | 기능 |"]


def git(repo, *args):
    result = subprocess.run(
        ["git", "-C", str(repo), *args], capture_output=True, check=False
    )
    if result.returncode != 0:
        raise SystemExit(f"git {' '.join(args)} failed: {result.stderr!r}")
    return result.stdout


def is_crlf(data):
    return data.count(b"\r") == data.count(b"\r\n") == data.count(b"\n")


def main():
    project, preview = Path(sys.argv[1]), Path(sys.argv[2])
    do_write = "--write" in sys.argv[3:]

    head = git(project, "rev-parse", "HEAD").decode().strip()
    assert head == HEAD, f"HEAD is {head}"
    status = git(project, "status", "--porcelain", "-uall").decode().splitlines()
    assert status == STATUS, f"status is {status}"
    data = (project / PATH).read_bytes()
    sha = hashlib.sha256(data).hexdigest()
    assert sha == BEFORE_SHA256, f"working file changed since 17:18: {sha}"
    assert is_crlf(data), "not CRLF"

    lines = data.decode("utf-8").split("\r\n")
    starts = [i for i, line in enumerate(lines) if line.startswith(R04_START)]
    assert len(starts) == 1, starts
    at = starts[0]
    assert lines[at - 5] == HEADER, lines[at - 5]
    assert lines[at + 1] == "", "R-04 is not the last row of its table"
    blob = git(project, "cat-file", "blob", f"HEAD:{PATH}")
    without = "\n".join([*lines[:at], *lines[at + 1 :]]).encode("utf-8")
    assert without == blob, "the file differs from HEAD by more than the R-04 row"
    for start in NEW_STARTS:
        assert not any(line.startswith(start) for line in lines), f"{start} exists"

    r04 = lines[at]
    assert r04.count(R04_OLD) == 1, "R-04 reason cell not found"
    r04 = r04.replace(R04_OLD, R04_NEW)
    for row, start in zip(ROWS, NEW_STARTS, strict=True):
        assert row.startswith(start), row
        assert row.count("|") == HEADER.count("|") == 7, row
    assert r04.count("|") == 7, r04

    new_lines = [*lines[:at], r04, *ROWS, *lines[at + 1 :]]
    new = "\r\n".join(new_lines).encode("utf-8")
    assert is_crlf(new), "new text is not CRLF"
    preview.write_bytes(new)
    print(f"preview: {preview} ({len(data)} -> {len(new)} bytes)")
    print(f"R-04 reason cell now starts: {R04_NEW}")
    for row in ROWS:
        print(f"inserted: {row}")
    if not do_write:
        print("dry run: project not written")
        return
    (project / PATH).write_bytes(new)
    assert (project / PATH).read_bytes() == new
    print(f"written: {PATH} sha256 {hashlib.sha256(new).hexdigest()}")


if __name__ == "__main__":
    main()
