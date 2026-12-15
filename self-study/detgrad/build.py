# ruff: noqa: E501
# Korean page text below; wrapping it at 88 columns would hurt reading more than long lines.
"""Build detgrad.html, the page "행렬식과 그레이디언트 그리고 다변수 함수", from source.md.

source.md is the learner's Markdown file as saved on 2026-11-30 (README.md says where it came from). The shared
converter SP/site/mdpage.py turns it into a page source in the look of the linalg page, and SP/site/build_site.py
makes the site copy (key detgrad). FIXES holds the corrections made on the way; STATE.md lists them with the reason.

python build.py      writes detgrad.html and prints the section anchors
"""

from __future__ import annotations

import hashlib
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "site"))
import mdpage  # noqa: E402  (SP/site/mdpage.py, shared with SP/symbols/build.py)

SOURCE = HERE / "source.md"
OUT = HERE / "detgrad.html"

# Anchors of the sections without a number; numbered sections are s1, s2, ... and their subsections s1-1, ...
UNNUMBERED = {"결론": "end", "핵심 공식 한눈에 보기": "formulas", "스스로 점검하기": "check", "추천 학습 자료": "reading"}

# (old, new) corrections; each old text must occur exactly once. None were needed (STATE.md: what was checked).
FIXES: list[tuple[str, str]] = []

PAGE = {
    "page_title": "행렬식과 그레이디언트 그리고 다변수 함수",
    "eyebrow": "수학 기초 · 첫째 보고서",
    "source_line": ("대화 「Determinant와 그레이디언트 개념」에서 나온 첫 번째 보고서입니다. "
                    "2026-11-30에 저장한 「행렬식과 그레이디언트 그리고 다변수 함수.md」를 옮겼습니다."),
    "foot": [
        ("원문은 「행렬식과 그레이디언트 그리고 다변수 함수.md」(96,841바이트, 2026-11-30 저장)입니다. "
         "글과 문체는 원문 그대로이고, 원문에서 ^와 _{…}로 적은 첨자만 위첨자와 아래첨자로 보였습니다."),
        ("2026-12-02에 본문의 계산 예를 NumPy와 SciPy로 다시 계산했습니다. 행렬식과 고윳값, 편미분과 방향 미분 표, "
         "경사 하강 두 표, 2링크 팔 표, 역전파 예가 모두 원문과 같았고, 고친 곳은 없습니다."),
    ],
    "words": {"toc": "차례", "table": "표"},
}


def main() -> None:
    raw = SOURCE.read_text(encoding="utf-8")
    text = mdpage.apply_fixes(raw, FIXES, SOURCE.name)
    page = mdpage.render(text, name=SOURCE.name, unnumbered=UNNUMBERED, **PAGE)
    OUT.write_text(page, encoding="utf-8", newline="\n")
    print(f"source.md sha256 {hashlib.sha256(raw.encode('utf-8')).hexdigest()} ({len(raw.encode('utf-8'))} bytes), "
          f"{len(FIXES)} fixes")
    for anchor, heading in mdpage.outline(text, SOURCE.name, UNNUMBERED):
        print(f"  {anchor}: {heading}")
    print(f"{OUT.name}: {OUT.stat().st_size} bytes")


if __name__ == "__main__":
    main()
