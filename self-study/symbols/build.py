# ruff: noqa: E501
# Korean page text below; wrapping it at 88 columns would hurt reading more than long lines.
"""Build symbols.html, the page "노름, 그리스 문자, 소프트맥스와 시그모이드", from source.md.

source.md is the learner's Markdown file as saved on 2026-11-30 (README.md says where it came from). The shared
converter SP/site/mdpage.py turns it into a page source in the look of the linalg page, and SP/site/build_site.py
makes the site copy (key symbols). FIXES holds the corrections made on the way; STATE.md lists them with the reason.

python build.py      writes symbols.html and prints the section anchors
"""

from __future__ import annotations

import hashlib
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "site"))
import mdpage  # noqa: E402  (SP/site/mdpage.py, shared with SP/detgrad/build.py)

SOURCE = HERE / "source.md"
OUT = HERE / "symbols.html"

UNNUMBERED = {"결론": "end", "핵심 공식과 기호 한눈에 보기": "formulas", "스스로 점검하기": "check",
              "추천 학습 자료": "reading"}

OMEGA, OHM = "\u03a9", "\u2126"   # GREEK CAPITAL LETTER OMEGA, OHM SIGN
EN, MINUS = "\u2013", "\u2212"     # EN DASH and MINUS SIGN, as the source writes them

# (old, new) corrections; each old text must occur exactly once. The two places that name the ohm sign held the
# Greek capital omega instead (NFC normalization maps U+2126 to U+03A9, as section 5 itself explains).
FIXES: list[tuple[str, str]] = [
    (f"\u03c9{EN}w; {OMEGA}{EN}{OMEGA} (옴 기호)", f"\u03c9{EN}w; {OMEGA}{EN}{OHM} (옴 기호)"),
    (f"옴 기호 {OMEGA}(U+2126)", f"옴 기호 {OHM}(U+2126)"),
    # Section 11: in "d[B]/dt=k[B](C-[B])" Markdown reads "[B](C-[B])" as a link to "C-[B]"; an escaped
    # parenthesis keeps the rate law as text.
    (f"k[B](C{MINUS}[B])", f"k[B]\\(C{MINUS}[B])"),
]

PAGE = {
    "page_title": "노름, 그리스 문자, 소프트맥스와 시그모이드",
    "eyebrow": "수학 기초 · 둘째 보고서",
    "source_line": ("대화 「Determinant와 그레이디언트 개념」에서 나온 두 번째 보고서입니다. "
                    "2026-11-30에 저장한 「노름 그리스 문자 소프트맥스와 시그모이드.md」를 옮겼습니다."),
    "foot": [
        ("원문은 「노름 그리스 문자 소프트맥스와 시그모이드.md」(171,043바이트, 2026-11-30 저장)입니다. "
         "글과 문체는 원문 그대로이고, 원문에서 ^와 _{…}로 적은 첨자만 위첨자와 아래첨자로 보였습니다."),
        (f"고친 곳은 세 곳입니다. 5절의 24자 표에서 옴 기호를 적은 칸과 5절 본문의 '옴 기호 {OMEGA}(U+2126)'에는 "
         "옴 기호 대신 그리스 문자 오메가(U+03A9)가 들어 있어서 옴 기호(U+2126)로 바꿨습니다. "
         "5절이 설명하듯 NFC 정규화가 옴 기호를 오메가로 바꾸므로, 저장하는 과정에서 바뀐 것으로 보입니다."),
        (f"11절의 반응 속도 식 d[B]/dt=k[B](C{MINUS}[B])는 Markdown이 [B](C{MINUS}[B])를 링크로 읽는 꼴이어서, "
         "괄호가 글자로 보이게 바꿨습니다."),
        ("2026-12-02에 본문의 계산 예를 NumPy와 SciPy로 다시 계산했습니다. 노름과 행렬 노름, 조건수, 소프트맥스와 "
         "볼츠만 표, 야코비 행렬, 시그모이드 표, 로지스틱 성장 표, 페르미 디랙 분포 표가 모두 원문과 같았습니다. "
         "난수로 만든 예(라쏘 합성 데이터, 검벨 표본, 어텐션 시뮬레이션)는 같은 수를 다시 만들 수 없어 확인하지 않았습니다."),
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
