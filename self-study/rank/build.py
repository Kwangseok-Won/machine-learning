# ruff: noqa: E501
# Korean page text below; wrapping it at 88 columns would hurt reading more than long lines.
"""Build rank.html, the page "랭크는 차원을 세고 노름은 크기를 잰다", from source.md.

source.md is the learner's Markdown file as saved on 2026-11-30 (README.md says where it came from): the body of the
third report of the family "수학 기초", whose figures the page linalg carries (SP/linalg/source.html). The shared
converter SP/site/mdpage.py turns it into a page source in the look of the linalg page, and SP/site/build_site.py
makes the site copy (key rank). FIXES holds the changes made on the way; STATE.md lists them with the reason.

Two kinds of block quote get a form of their own (mdpage.render's quote argument):
  "> **[그림 N · ID]** ..."     a figure box: the quote is its caption. Figure N links to the figure of the same
                                number on the linalg page when that page has it (anchor figN); the four figures the
                                report marks 추가·선택 are not there and keep their text with a line saying so.
  "> **함께 보기** · a · b"      a see-also note: one list item per part (영상, 인터랙티브, 읽기, ...).

python build.py      writes rank.html and prints the section anchors and the figure links
"""

from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SP = HERE.parent
sys.path.insert(0, str(SP / "site"))
import mdpage  # noqa: E402  (SP/site/mdpage.py, shared with SP/detgrad/build.py and SP/symbols/build.py)
import nav  # noqa: E402  (SP/site/nav.py: page_address, the address of a page and an anchor in it)

SOURCE = HERE / "source.md"
OUT = HERE / "rank.html"
LINALG = SP / "linalg" / "source.html"   # the figure page: <figure class="fig" id="figN">
PAGES = SP / "site" / "pages.json"       # read only: the linalg page's address

UNNUMBERED = {"결론": "end", "핵심 정의와 공식 한눈에 보기": "formulas", "스스로 점검하기": "check",
              "추천 학습 경로": "reading"}

SIGMA, TIMES = "\u03c3", "\u00d7"   # GREEK SMALL LETTER SIGMA, MULTIPLICATION SIGN (ruff reads both as look-alikes)

# (old, new) changes; each old text must occur exactly once. The conclusion and the formula table write three
# subscripts with an escaped underscore (sigma\_{k+1}), which mdpage shows as literal text with braces; section 10
# writes the same formulas unescaped, which mdpage shows as subscripts. Unescaping makes the three look like section 10.
FIXES: list[tuple[str, str]] = [
    (f"오차 {SIGMA}\\_{{k+1}}", f"오차 {SIGMA}_{{k+1}}"),   # 결론, first paragraph
    (f"={SIGMA}\\_{{k+1}}", f"={SIGMA}_{{k+1}}"),           # 핵심 정의와 공식 한눈에 보기, row of the Eckart-Young theorem
    ("Σ\\_{i>k}", "Σ_{i>k}"),                               # the same row
    ("조건수(condition number)는 σ₁/σ_r,", "조건수(condition number)는 σ_max/σ_min(σ_min이 0이면 무한대),"),
    ("| 조건수 κ | σ₁/σ_r |", "| 조건수 κ | σ_max/σ_min |"),
    ("앞의 비가 조건수 κ=σ₁/σ_r다.", "앞의 비가 조건수 κ=σ_max/σ_min이다. 랭크가 꽉 차면 σ₁/σ_r와 같고, 랭크가 모자라면 σ_min이 0이라 무한대다."),
    ("κ=σ₁/σ_r | 같은 행렬", "κ=σ_max/σ_min | 같은 행렬"),
    ("랭크와 함께 κ=σ₁/σ_r을 보고한다", "랭크와 함께 남긴 특잇값의 비 σ₁/σ_r을 보고한다"),
]

FIGURE = re.compile(r"\*\*\[그림 (\d+) · ([^\]]+)\]\*\* ")
SEE = "**함께 보기** · "
SEE_PART = re.compile(r"([가-힣]+(?: [가-힣]+)?): ")   # 영상: , 인터랙티브: , 한국어 읽기: , ...
FIGURE_LINK = "그림 페이지에서 그림 {n} 보기"
FIGURE_MISSING = "이 그림은 그림 페이지에 없습니다. 원문의 설명만 둡니다."
FIGURE_COUNT = 25

PAGE = {
    "page_title": "랭크는 차원을 세고 노름은 크기를 잰다",
    "eyebrow": "수학 기초 · 셋째 보고서",
    "source_line": ("앞의 두 보고서에 이어지는 셋째 보고서입니다. 2026-11-30에 저장한 「벡터 공간에서 노름과 랭크까지.md」를 옮겼습니다. "
                    "그림 상자의 링크는 그림 페이지 「벡터 공간에서 노름과 랭크까지」의 같은 번호 그림으로 갑니다."),
    "foot": [
        ("원문은 「벡터 공간에서 노름과 랭크까지.md」(145,936바이트, 2026-11-30 저장)입니다. "
         "글과 문체는 원문 그대로이고, 원문에서 ^와 _{…}로 적은 첨자만 위첨자와 아래첨자로 보였습니다."),
        ("원문의 그림 인용 25개는 그림 상자로 보였습니다. 그림 페이지에 있는 21개에는 같은 번호의 그림으로 가는 링크를 달았습니다. "
         "원문이 추가·선택으로 표시한 그림 8, 15, 22, 23은 그림 페이지에 없어서 설명만 둡니다. "
         "함께 보기 인용 12개는 함께 보기 상자로 보였습니다."),
        ("내용은 조건수의 정의만 고쳤습니다. 원문은 다섯 곳에서 κ를 σ₁/σ_r로 적었는데, 이 값은 랭크가 모자란 행렬에서 무한대가 되지 않아 12절의 표와 맞지 않습니다. 보이는 법은 한 곳 바꿨습니다. 결론과 핵심 정의 표에서 밑줄 앞에 역슬래시를 붙여 적은 아래첨자 세 개를 "
         "10절의 같은 식처럼 아래첨자로 보였습니다."),
        ("2026-12-02에 본문의 계산 예를 NumPy와 SciPy로 다시 계산했습니다. 예제 벡터와 행렬, 기저 표, 노름과 특잇값, 랭크와 네 부분 공간, "
         "저랭크 근사 표, 수치 랭크 표, 그레이스 호퍼 사진 표, 붓꽃 PCA, LoRA의 파라미터 수, 소프트맥스의 야코비 행렬, 2링크 팔과 "
         "3링크 팔의 표가 원문과 같았습니다."),
        (f"반올림 오차 크기의 값은 계산하는 컴퓨터에 따라 다릅니다. 학습자 PC에서는 A(t)의 {SIGMA}₂(t=10⁻¹⁵에서 6.0{TIMES}10⁻¹⁶), "
         f"사영 행렬 P의 특잇값과 hermitian=True일 때의 랭크(2), H₁₂의 조건수(1.8{TIMES}10¹⁶, 정확한 값은 1.7{TIMES}10¹⁶)가 "
         "원문과 달랐습니다. 원문의 값도 한 컴퓨터에서 나온 계산값이어서 그대로 두었습니다."),
        (f"난수로 만든 예(30{TIMES}20 행렬, 무작위 근사 20,000개, 잡음 표, 행렬 완성, 어텐션)와 원반 이미지, 64{TIMES}64 장면은 "
         "같은 수를 다시 만들 수 없어 확인하지 않았습니다. 역사와 인용문, 바깥 자료의 내용은 원문의 출처 링크를 따랐습니다."),
    ],
    "words": {"toc": "차례", "table": "표"},
}


def figure_anchors() -> set[int]:
    """Numbers of the figures the linalg page carries (its <figure class="fig" id="figN"> elements)."""
    return {int(n) for n in re.findall(r'<figure class="fig" id="fig(\d+)"', LINALG.read_text(encoding="utf-8"))}


def linalg_page() -> dict:
    pages = json.loads(PAGES.read_text(encoding="utf-8"))
    return next(p for p in pages["pages"] if p["key"] == "linalg")


def see_items(text: str, line: str) -> list[str]:
    """Split the text after "**함께 보기** · " at the " · " that stand outside brackets and parentheses; each part
    starts with its kind ("영상: "), which becomes bold."""
    parts, depth, start, i = [], 0, 0, 0
    while i < len(text):
        if text[i] in "([":
            depth += 1
        elif text[i] in ")]":
            depth -= 1
        elif depth == 0 and text.startswith(" · ", i):
            parts.append(text[start:i])
            start = i = i + 3
            continue
        i += 1
    parts.append(text[start:])
    if depth != 0:
        raise SystemExit(f"build.py: {line}: brackets do not pair up in a 함께 보기 quote")
    items = []
    for part in parts:
        m = SEE_PART.match(part)
        if not m:
            raise SystemExit(f"build.py: {line}: a 함께 보기 part without its kind: {part[:60]!r}")
        items.append(f"**{m.group(1)}:** {part[m.end():]}")
    return items


def make_quote(anchors: set[int], page: dict, seen: list):
    """The quote function for mdpage.render: figure boxes and see-also notes (module docstring)."""

    def quote(paras: list[str]) -> dict | None:
        first = paras[0]
        m = FIGURE.match(first)
        if m:
            n, tag = int(m.group(1)), m.group(2)
            linked = n in anchors
            if len(paras) != 1 or linked == ("선택" in tag):
                raise SystemExit(f"build.py: figure {n} ({tag}): {len(paras)} paragraphs, on the linalg page: "
                                 f"{linked}; a figure the report marks 선택 must be missing there and every other present")
            seen.append(n)
            return {"kind": "figure", "id": f"fig{n}", "caption": first,
                    "href": nav.page_address(page, f"fig{n}") if linked else None,
                    "text": FIGURE_LINK.format(n=n) if linked else FIGURE_MISSING}
        if first.startswith(SEE):
            if len(paras) != 1:
                raise SystemExit(f"build.py: a 함께 보기 quote of {len(paras)} paragraphs")
            return {"kind": "see", "title": "함께 보기", "items": see_items(first[len(SEE):], first[:40])}
        if first.startswith(("**[그림", "**함께 보기")):
            raise SystemExit(f"build.py: a figure or 함께 보기 quote of an unknown form: {first[:60]!r}")
        return None

    return quote


def main() -> None:
    raw = SOURCE.read_text(encoding="utf-8")
    text = mdpage.apply_fixes(raw, FIXES, SOURCE.name)
    anchors, page, seen = figure_anchors(), linalg_page(), []
    rendered = mdpage.render(text, name=SOURCE.name, unnumbered=UNNUMBERED, quote=make_quote(anchors, page, seen), **PAGE)
    if seen != list(range(1, FIGURE_COUNT + 1)):
        raise SystemExit(f"build.py: figures in the order {seen}, expected 1 to {FIGURE_COUNT}")
    if not anchors <= set(seen):
        raise SystemExit(f"build.py: the linalg page has figures the report lacks: {sorted(anchors - set(seen))}")
    OUT.write_text(rendered, encoding="utf-8", newline="\n")
    print(f"source.md sha256 {hashlib.sha256(raw.encode('utf-8')).hexdigest()} ({len(raw.encode('utf-8'))} bytes), "
          f"{len(FIXES)} fixes")
    for anchor, heading in mdpage.outline(text, SOURCE.name, UNNUMBERED):
        print(f"  {anchor}: {heading}")
    missing = [n for n in seen if n not in anchors]
    print(f"figures: {len(seen)} boxes, {len(seen) - len(missing)} linked to {nav.page_address(page, 'figN')}, "
          f"described only: {missing}")
    notes = rendered.count('<aside class="msee"')
    print(f"see-also notes: {notes}")
    print(f"{OUT.name}: {OUT.stat().st_size} bytes")


if __name__ == "__main__":
    main()
