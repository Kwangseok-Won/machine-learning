# ruff: noqa: E501
# The HTML, CSS and Korean strings below read better on one line each.
"""Write the slide viewers of the site "로봇 수업 자습서" (standard library only).

python decks_site.py          run from this folder after gen_decks.py (before or after build_site.py)
python decks_site.py --plan   print the publish batches (BATCHES) with their file counts and sizes
python decks_site.py --out <dir> [--decks id,id] [--fixed <dir>]
                              a preview: the viewers (all, or the named ones), their sprites and search.json under
                              <dir>/decks; SP/site/out and publish_files.json stay as they are. --fixed reads the
                              corrected text from another folder than fixed/ (a draft).

For every deck that gen_decks.py rendered (data/<id>.json), writes SP/site/out/decks/<id>/index.html: a full
document in the site's style, with the site's navigation bar, that shows every slide as its image (loaded lazily from
its sprite) under an anchor #p<N>, its page number, previous and next links and its extracted text behind a
"텍스트 보기" control. Above the slides: the deck's sessions (or parts) from the course index data
(R/course-index/data.json) as jumps, each with a link to the study page section of that session where one exists,
a page-number jump and a search over this deck's text.

Also copies the deck's sprites next to its viewer, data/search.json to out/decks/search.json (the main page's slide
search) and img/covers.webp to out/decks/covers.webp, writes the data of the hover previews of slide links
(SP/site/preview.py: out/decks/preview.json for every deck, out/decks/preview-<B>.json with the first lines of every
slide of publish batch B), removes files under out/decks that are no longer produced, and rewrites
SP/site/publish_files.json.

SP/site/build_site.py imports this module for the chapter pages: insert_strips() puts a strip of thumbnails of each
session's slides under that session's heading, and link_lab_refs() turns the slide references of the lab blocks
(spans that R/lab/embed.py marks with data-deck and data-deck-page) into links to the viewer.

Corrected text (fixed/<id>.json, built by fix_tools.py from fixed/<id>.txt; README.md, section "고친 글"): in a deck
that has it, the fold "텍스트 보기" of a page with fixes shows the corrected text, its formulas typeset by MathJax
(loaded only on a viewer whose text has formulas), and inside it a second fold with the fixes and the raw text. The
viewer's facts say how much was corrected; its find, the alt texts, the strips' tooltips and out/decks/search.json
use the plain form of the corrected text (formulas as readable characters). data/search.json stays gen_decks.py's.
A fixed file made for another version of the PDF stops the script. Pages and decks without corrected text are
written exactly as before.

Text-only decks (gen_decks.py records with "text_only"; README.md, "글만 옮긴 교안"; since 2026-12-08): the viewer has no
slide image anywhere. Each page shows its text in the open, under the same #p<N> anchor, page number, session tag and
previous and next links: the corrected text where fixed/<id>.json has fixes for the page (with its formulas, the
slide's errors and the nested fold of the fixes and the raw text, as above), else the text the tools found. A line
above the pages says which of the two the reader sees. A page with fewer than gen_decks.SHORT_PAGE characters gets a
note: where PDFium finds a picture on it, that the rest of its content is in pictures the tools cannot read. The facts
say how the three tools compare and how many places of personal data were left out. Such a deck gets no strip on the
chapter pages and no cover; its sprites and thumbs are empty lists, so out/decks/<id>/ holds only its index.html.

Figures and examples beside a slide (figures.json, examples.json; README.md, "움직이는 그림과 코드 예제"). An entry of
figures.json has one of three keys: "scene" is a model of decks/interactive (figures.js); "fig3d" is a view of the 3D
kit that the chapter 13 page uses (since 2026-12-22, deck path: the viewer loads the page's own ch13/fig3d.js and
ch13/data/*.json, so no view and no data exists twice, and takes the import map and the fallback sentence from the
page's build.py); "link" is one line that leads to a view or an exercise of a study page, named as the course index
names it (gen_data.CHAPTER_VIEWS). A text-only deck takes only links.

The learner-facing Korean words are in WORDS, KIND_WORDS and HOW_WORDS. The slide text is quoted course material.
"""

from __future__ import annotations

import argparse
import html
import importlib.util
import json
import re
import shutil
import sys
from functools import lru_cache
from pathlib import Path
from urllib.parse import quote

import fix_tools
import python_cells

HERE = Path(__file__).resolve().parent
SP = HERE.parent
SITE = SP / "site"
OUT = SITE / "out"
DATA = HERE / "data"
IMG = HERE / "img"
# The pictures are not in git (.gitignore). A machine without img/ (a cloud session) builds everything else: the
# records keep every picture listed, nothing is copied, and the published site keeps the pictures it serves.
HAVE_PICTURES = IMG.exists()
INDEX_DATA = SP / "robotics" / "course-index" / "data.json"
FIGURES = json.loads((HERE / "figures.json").read_text(encoding="utf-8"))
EXAMPLES = json.loads((HERE / "examples.json").read_text(encoding="utf-8"))
REDRAWN = HERE / "redrawn"  # the pages of text-only decks drawn again (redraw/redraw.py)
READ = HERE / "read"  # what was read from pictures: letters (<id>.json) or code (<id>.snips.json)
RD_CSS = (HERE / "redraw" / "rd.css").read_text(encoding="utf-8")
# Formulas of the drawn pages as TeX (read/tex.tsv, since 2026-12-23), set with MathJax by the viewer.
sys.path.insert(0, str(HERE / "redraw"))
import tex  # noqa: E402

TEX_JS = (HERE / "redraw" / "tex.js").read_text(encoding="utf-8")
TEX_ROWS = tex.rows()
REPOSITORY_FILE = "https://github.com/Kwangseok-Won/machine-learning/blob/main/self-study/"  # the English files of the examples
FIG3D_PAGE = "ch13"  # the study page whose views stand beside slides (figures.json, "fig3d")
FIG3D_BUILD = SP / "robotics" / FIG3D_PAGE / "page" / "build.py"
sys.path.insert(0, str(SITE))
import anchors  # noqa: E402
import moved  # noqa: E402
import nav  # noqa: E402
import practice  # noqa: E402
import preview  # noqa: E402

WORDS = {
    "eyebrow": "교안 슬라이드 · 학습자 공부용 사본",
    "title": "{name} 슬라이드",
    "lede": "교안 파일 {file}의 {n}쪽을 모두 그림과 글로 옮겼습니다. 학습자가 자기 공부를 위해 만든 사본입니다. 강사나 수업이 배포한 공식 페이지가 아닙니다.",
    "file": "파일",
    "pages": "쪽 수",
    "pages_n": "{n}쪽",
    "time": "파일 저장",
    "classes": "수업",
    "no_class": "수업 기록 없음",
    "back": "수업 색인에서 이 교안 보기",
    "jump": "쪽으로 가기",
    "go": "가기",
    "find": "이 교안에서 찾기",
    "found": "{n}쪽 찾음",
    "none": "맞는 쪽이 없습니다.",
    "sessions": "{unit}별로 가기",  # unit: the deck's word for one class period (UNIT)
    "parts": "부분별로 가기",
    "session": "{n}{unit}",
    "study": "자습",
    "range": "{a}~{b}쪽",
    "page": "{n}쪽",
    "of": "/ {n}",
    "prev": "이전 쪽",
    "next": "다음 쪽",
    "text": "텍스트 보기",
    "interactive": "3D 실습",
    "example": "코드 예제",
    # The line above a code example (example_note()): the code is the English version of the slide's code, and the
    # class original (mostly with Korean names) is in the slide picture and the course repository. {files} is HTML.
    "example_note": "이 코드는 슬라이드의 코드를 영어로 옮긴 것입니다.{whole} 수업 원본은 위 {n}쪽 슬라이드 그림과 수업 저장소(비공개)의 {files}에 있습니다. 슬라이드에 나온 부분만 옮겼으므로 이것만으로는 돌지 않을 수 있습니다.",
    "example_note_slide": "이 코드는 슬라이드의 코드를 영어로 옮긴 것입니다. 수업 원본은 위 {n}쪽 슬라이드 그림에 있고, 파일로 따로 있지는 않습니다. 슬라이드에 나온 부분만 옮겼으므로 이것만으로는 돌지 않을 수 있습니다.",
    "example_note_same": "이 코드는 위 {n}쪽 슬라이드의 코드입니다.{whole} 수업 파일은 수업 저장소(비공개)의 {files}입니다. 슬라이드에 나온 부분만 옮겼으므로 이것만으로는 돌지 않을 수 있습니다.",
    "example_note_same_slide": "이 코드는 위 {n}쪽 슬라이드의 코드이고, 파일로 따로 있지는 않습니다. 슬라이드에 나온 부분만 옮겼으므로 이것만으로는 돌지 않을 수 있습니다.",
    "example_whole": " 파일 전체는 이 사이트의 저장소(GitHub)의 {files}에 있습니다.",
    "expand": "교안 확대",
    "collapse": "나란히 보기",
    "unavailable": "교안 이미지가 없어 슬라이드의 텍스트를 표시합니다.",
    "loading": "3D 실습을 불러오는 중입니다.",
    "in_page": "{page} 페이지의 그림과 단계 설명",  # after the note of a view that stands beside a slide
    "move": "움직여 보기",
    "move_link": "{page} 페이지의 {kind}: {label}",
    "links": "장 페이지의 그림과 실습",  # in the head of the practice list, where some entries lead to a study page
    "no_text": "이 쪽에는 글자 층이 없습니다.",
    "source": "원본은 {file}({size}바이트, {time} 저장, sha256 {sha})입니다.",
    "render": "그림은 PDFium {pdfium}(pypdfium2 {pypdfium2})으로 {width}px 너비로 그려 WebP로 저장했고, 글은 PDF의 글자 층에서 뽑았습니다.",
    "rights": "슬라이드의 사진과 로고는 각 저작권자의 것입니다.",
    "strip": "교안 슬라이드",
    "strip_head": "교안 슬라이드: {short} {pages}({n}차시)",
    "strip_head_deck": "교안 슬라이드: {short} {pages}(교안 전체)",
    # corrected text (fixed/<id>.json)
    "fixed": "고친 글",
    "fixed_n": "텍스트 보기의 글을 {pages}쪽에서 {fixes}곳 고쳤습니다.",
    "fixed_n_text": "{pages}쪽에서 {fixes}곳을 고쳤습니다.",  # a text-only viewer has no fold 텍스트 보기
    "fixed_part": "{read}쪽을 읽고 그 가운데 {pages}쪽에서 {fixes}곳을 고쳤습니다.",
    "fixed_none": "모든 쪽의 글을 읽었고 고칠 곳은 없었습니다.",
    "raw": "뽑은 그대로의 글과 고친 곳",
    "raw_text": "뽑은 그대로의 글",
    "before": "고치기 전",
    "after": "고친 뒤",
    "whole": "쪽 전체의 글",
    "removed": "(지움)",
    "basis": "근거",
    "slide_error": "고쳐 읽기",  # a slide reads wrong: read/notes.tsv, and the slide errors of fixed/<id>.txt
    "reading_more": "{page}에서 보기",
    "reading": "고쳐 읽을 쪽",
    # text-only decks (no page pictures)
    "lede_text": "교안 파일 {file}의 {n}쪽을 쪽 그림 없이 글로 옮겼습니다. 학습자가 자기 공부를 위해 만든 사본입니다. 강사나 수업이 배포한 공식 페이지가 아닙니다.",
    # a text-only deck whose pages were drawn again (redraw/)
    "lede_redrawn": "교안 파일 {file}의 {n}쪽을 글과 표와 벡터 그림으로 다시 그렸습니다. 쪽을 찍은 그림은 없습니다. 학습자가 자기 공부를 위해 만든 사본입니다. 강사나 수업이 배포한 공식 페이지가 아닙니다.",
    "redrawn_line": "글은 PDF의 글자 층에서 옮겼고, 그림은 교안에 그려진 선과 면을 찾아 SVG로 다시 그렸습니다. 그래프의 선도 원래 자리 그대로입니다. 배치와 글꼴은 교안과 조금 다를 수 있습니다.",
    "redrawn": "다시 그린 그림",
    # a deck whose PDF has no usable text layer: its letters were read from the pictures (redraw/scan.py, mend.py)
    "read": "읽은 방법",
    "read_pictured": "이 PDF에는 글자 층이 없습니다. 쪽 그림에서 글자를 읽고(OCR), 교안과 같은 글꼴로 다시 찍어 글자마다 맞춰 보았습니다. {f}조각은 같은 글이 있는 다른 판의 글자 층과도 맞습니다. 흐린 곳은 그림을 보고 고쳤습니다. 그래도 틀린 글자가 남아 있을 수 있습니다.",
    "read_counted": "이 PDF의 글자 층은 글자가 깨져 있고 줄마다의 자리와 글자 수만 남아 있습니다. 쪽 그림에서 글자를 읽고(OCR), 그 글자 수와 맞추고, 교안과 같은 글꼴로 다시 찍어 글자마다 맞춰 보았습니다. 흐린 곳은 그림을 보고 고쳤습니다. 그래도 틀린 글자가 남아 있을 수 있습니다.",
    "redrawn_line_read": "글은 쪽 그림에서 읽어 옮겼고, 그림은 교안에 그려진 선과 면을 찾아 SVG로 다시 그렸습니다. 그래프의 선도 원래 자리 그대로입니다. 배치와 글꼴은 교안과 조금 다를 수 있습니다.",
    # a deck that is drawn, with its code in pictures of an editor (redraw/snippets.py, pydeck.py)
    "redrawn_line_code": "글은 PDF의 글자 층에서, 코드와 실행 결과는 화면 그림에서 읽어 글로 옮겼습니다. 읽은 코드는 눈으로 고치고, 파이썬 문법 검사와 실행으로 확인했습니다. 그림은 교안에 그려진 선과 면을 찾아 SVG로 다시 그렸습니다. 사진과 개인 정보가 보이는 화면은 싣지 않고 무엇인지 적었습니다. 배치와 글꼴은 교안과 다를 수 있습니다.",
    "code": "글로 옮긴 코드",
    "code_n": "코드 {c}개와 실행 결과 {o}개",
    "render_code": "글과 도형의 자리는 PDFium {pdfium}(pypdfium2 {pypdfium2})으로 PDF에서 읽었습니다. 코드 화면은 PP-OCRv5(ONNX)로 읽고, 글꼴의 칸 너비로 들여쓰기와 빈칸을 되살렸습니다. 쪽 그림은 싣지 않았습니다.",
    "render_read": "글은 PP-OCRv5(ONNX)로 쪽 그림에서 읽었고, 표와 카드와 그림은 쪽 그림의 색면을 OpenCV로 나누어 찾았습니다. 쪽 그림은 PDFium {pdfium}(pypdfium2 {pypdfium2})으로 열었고, 싣지 않았습니다.",
    "redrawn_n": "{n}쪽에 {k}개",
    "redrawn_none": "그림이 있는 쪽이 없습니다.",
    "fixed_more": "수식까지 고친 글",
    "render_redrawn": "글의 자리와 크기는 PDFium {pdfium}(pypdfium2 {pypdfium2})으로 PDF의 글자 층에서 읽었고, 표와 카드와 그림은 쪽 그림의 색면을 OpenCV로 나누어 찾았습니다. 쪽 그림은 싣지 않았습니다.",
    "rights_redrawn": "교안의 글과 그림은 수업 자료에서 옮기거나 다시 그린 것이고, 저작권은 각 저작권자에게 있습니다.",
    "raw_line": "아래 글은 세 도구(PDFium, pdftotext, Ghostscript)가 PDF의 글자 층에서 뽑은 그대로이고, 고치지 않았습니다. 줄의 순서와 띄어쓰기가 교안과 다를 수 있습니다.",
    "fixed_line": "아래 글은 세 도구가 뽑은 글을 읽고 고친 것입니다. 고친 쪽에는 뽑은 그대로의 글과 고친 곳을 접어 두었습니다.",
    "tools": "세 도구",
    "tools_n": "{n}쪽 가운데 pdftotext는 {x}쪽, Ghostscript는 {g}쪽에서 PDFium과 같은 글자를 찾았습니다.",
    "short": "글이 짧은 쪽",
    "short_n": "{n}쪽 가운데 {k}쪽은 빈칸을 빼고 {limit}자가 안 됩니다.",
    "short_none": "빈칸을 빼고 {limit}자가 안 되는 쪽은 없습니다.",
    "private": "개인 정보",
    "private_n": "연락처 {c}곳과 사람 이름 {m}곳은 옮기지 않고 생략 표시를 넣었습니다.",
    "private_c": "연락처 {c}곳은 옮기지 않고 생략 표시를 넣었습니다.",
    "private_m": "사람 이름 {m}곳은 옮기지 않고 생략 표시를 넣었습니다.",
    "short_pic": "세 도구가 이 쪽에서 찾은 글은 이것뿐입니다. 이 쪽의 다른 내용은 그림(코드 화면, 도표, 사진)에 들어 있어 도구가 읽지 못합니다.",
    "empty_pic": "세 도구가 이 쪽에서 찾은 글이 없습니다. 이 쪽의 내용은 그림(코드 화면, 도표, 사진)에 들어 있어 도구가 읽지 못합니다.",
    "empty": "세 도구가 이 쪽에서 찾은 글이 없습니다.",
    "render_text": "글은 PDFium {pdfium}(pypdfium2 {pypdfium2})으로 PDF의 글자 층에서 뽑았습니다. 줄의 순서가 섞인 쪽은 pdftotext의 글을 쓰고, 낱말 안의 빈칸은 Ghostscript의 글을 따라 지웠습니다. 쪽 그림은 옮기지 않았습니다.",
    "rights_text": "교안의 글은 수업 자료에서 옮긴 것이고, 저작권은 각 저작권자에게 있습니다. 쪽 그림과 사진, 로고는 옮기지 않았습니다.",
}
KIND_WORDS = {"order": "순서", "spacing": "띄어쓰기", "typo": "오타", "number": "숫자", "formula": "수식", "table": "표",
              "missing": "빠진 글", "other": "그 밖"}
HOW_WORDS = {"picture": "슬라이드 그림", "pdftotext": "pdftotext의 글", "ghostscript": "Ghostscript의 글",
             "context": "앞뒤 글", "manuscript": "원고", "run": "예제 실행"}
WHOLE = "all"  # a strip of a whole deck carries data-session="all" (a deck used as a whole has no session)
# A deck's word for one class period: the course index data carries it as "unit" on every deck (gen_data.UNIT: 교시
# in the two SLAM decks of 2026-12-11, 차시 in the others and in data written before that key). The viewer's jump list
# and page tags use it. The slide strips keep 차시 (WORDS["strip_head"]; SP/site/check_site.js builds the same title):
# only picture decks have strips, and every picture deck counts 차시.
UNIT = "차시"
SENTENCES = {"lede", "none", "no_text", "source", "render", "rights", "fixed_n", "fixed_n_text", "fixed_part", "fixed_none",
             "read_pictured", "read_counted", "redrawn_line_read", "render_read",
             "redrawn_line_code", "render_code",
             "lede_text", "lede_redrawn", "redrawn_line", "redrawn_none", "render_redrawn", "rights_redrawn",
             "raw_line", "fixed_line", "tools_n", "short_n", "short_none", "private_n", "private_c", "private_m", "short_pic",
             "empty_pic", "empty", "render_text", "rights_text",
             "example_note", "example_note_slide", "example_note_same", "example_note_same_slide"}
# The markers that gen_data.redact() puts where it leaves personal data out of a text-only deck (SP/decks/test_decks.py
# checks that they are gen_data.REDACTED): e-mail addresses and chat invitations are contacts, the rest are names.
REDACTED_MARKS = {"email": "(전자우편 주소 생략)", "invite": "(초대 링크 생략)", "name": "(이름 생략)"}

FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com">'
         '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
         '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500'
         '&family=IBM+Plex+Sans+KR:wght@400;600;700&family=Orbit&display=swap">')

# The viewer's palette and type follow the course index (paper, sheet, ink, teal accent; Orbit, IBM Plex Sans KR).
TOKENS_LIGHT = ("--paper:#EEF2F4;--sheet:#FFFFFF;--ink:#14202A;--ink-2:#4B5A66;--rule:#C9D3D9;--grid:#E3E9EC;"
                "--accent:#0F6B8C;--accent-soft:#DCEEF4;--note-soft:#FFF3D6;--note-ink:#6A4B00;--mark:#FFE58A;")
TOKENS_DARK = ("color-scheme:dark;--paper:#0E151A;--sheet:#162028;--ink:#E5ECF0;--ink-2:#A2B1BB;--rule:#33424D;"
               "--grid:#213039;--accent:#5CC2E0;--accent-soft:#113745;--note-soft:#3A2F12;--note-ink:#F3D88E;"
               "--mark:#5C4A0B;")
VIEWER_CSS = """
:root{""" + TOKENS_LIGHT + """
  --display:"Orbit","IBM Plex Sans KR","Apple SD Gothic Neo","Malgun Gothic",sans-serif;
  --body:"IBM Plex Sans KR","Apple SD Gothic Neo","Malgun Gothic",sans-serif;
  --mono:"IBM Plex Mono",Consolas,"D2Coding","Malgun Gothic",monospace}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]){""" + TOKENS_DARK + """}}
:root[data-theme="dark"]{""" + TOKENS_DARK + """}
*{box-sizing:border-box}
body{background:var(--paper);color:var(--ink);font-family:var(--body);font-size:15.5px;line-height:1.6;
  -webkit-text-size-adjust:100%;word-break:keep-all;overflow-wrap:anywhere}
a{color:var(--accent);text-underline-offset:2px}
a:focus-visible,button:focus-visible,input:focus-visible,summary:focus-visible{outline:2px solid var(--accent);
  outline-offset:2px;border-radius:4px}
code{font-family:var(--mono);font-size:.9em}
.sr{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}
.wrap{max-width:1280px;margin:0 auto;padding-left:max(16px,env(safe-area-inset-left,0px));
  padding-right:max(16px,env(safe-area-inset-right,0px))}
.dk-top{padding-block:24px 14px}
.dk-eyebrow{margin:0;font-size:12.5px;letter-spacing:.06em;color:var(--ink-2)}
.dk-top h1{font-family:var(--display);font-weight:400;font-size:clamp(26px,4vw,38px);line-height:1.2;margin:.15em 0 .35em;
  text-wrap:balance}
.dk-lede{margin:0;max-width:72ch;color:var(--ink-2);font-size:14.5px}
.dk-facts{display:grid;grid-template-columns:auto minmax(0,1fr);gap:4px 14px;margin:12px 0 0;padding:10px 14px;
  background:var(--sheet);border:1px solid var(--grid);border-radius:10px;font-size:14px;max-width:760px}
.dk-facts dt{font-weight:600;white-space:nowrap}
.dk-facts dd{margin:0}
.dk-err{margin:8px 0 0;max-width:80ch;font-size:14px;line-height:1.6;color:var(--note-ink);background:var(--note-soft);border-radius:6px;
  padding:5px 10px}
.dk-err b{font-weight:600;margin-right:8px}
.dk-err a{color:inherit;white-space:nowrap}
.dk-note{margin:10px 0 0;max-width:80ch;font-size:14px;color:var(--note-ink);background:var(--note-soft);border-radius:6px;
  padding:6px 10px}
.dk-back{margin:10px 0 0;font-size:14px}
.dk-bar{position:sticky;top:env(safe-area-inset-top,0px);z-index:20;background:var(--paper);border-bottom:1px solid var(--rule);
  border-top:1px solid var(--rule)}
.dk-bar-in{display:flex;flex-wrap:wrap;align-items:center;gap:8px 18px;padding-block:8px}
.dk-go{display:flex;align-items:center;gap:6px;margin:0;font-size:14px}
.dk-go input{width:5.5em;font:inherit;padding:6px 8px;border:1px solid var(--rule);border-radius:8px;background:var(--sheet);
  color:var(--ink);font-variant-numeric:tabular-nums}
.dk-go button{font:inherit;font-size:14px;padding:6px 12px;border:1px solid var(--rule);border-radius:8px;background:var(--sheet);
  color:var(--accent);font-weight:600;cursor:pointer}
.dk-find{display:flex;align-items:center;gap:8px;flex:1 1 260px;min-width:0}
.dk-find input{flex:1;min-width:0;font:inherit;font-size:14px;padding:6px 12px;border:1px solid var(--rule);border-radius:8px;
  background:var(--sheet);color:var(--ink)}
.dk-count{font-size:12.5px;color:var(--ink-2);white-space:nowrap;font-variant-numeric:tabular-nums}
.dk-hits{list-style:none;margin:0 0 8px;padding:0;max-height:min(50vh,420px);overflow:auto;display:flex;flex-direction:column;
  gap:4px}
.dk-hits a{display:grid;grid-template-columns:4.5em minmax(0,1fr);gap:2px 10px;padding:6px 10px;background:var(--sheet);
  border:1px solid var(--grid);border-radius:8px;text-decoration:none;color:var(--ink);font-size:14px}
.dk-hits a:hover{border-color:var(--accent)}
.dk-hits .h-p{font-family:var(--mono);font-size:12.5px;color:var(--accent);font-variant-numeric:tabular-nums}
.dk-hits .h-s{color:var(--ink-2)}
.dk-hits mark{background:var(--mark);color:var(--ink);border-radius:2px;padding:0 1px}
.dk-index{margin:18px 0 6px}
.dk-index h2{font-family:var(--display);font-weight:400;font-size:21px;margin:0 0 8px}
.dk-jumps{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,340px),1fr));
  gap:6px 16px;font-size:14px}
.dk-jumps li{background:var(--sheet);border:1px solid var(--grid);border-radius:8px;padding:6px 10px;min-width:0}
.dk-jumps .j-a{font-weight:600;text-decoration:none}
.dk-jumps .j-a b{font-family:var(--mono);font-weight:500;margin-right:6px}
.dk-jumps .j-r{color:var(--ink-2);font-size:12.5px;margin-left:6px;white-space:nowrap}
.dk-jumps .j-s{display:block;font-size:13px;color:var(--ink-2)}
.dk-slides{list-style:none;margin:10px 0 0;padding:0;display:flex;flex-direction:column;gap:28px}
.dk-slide{scroll-margin-top:calc(var(--dk-bar-h,58px) + 10px);min-width:0}
@media print{.dk-slide{break-inside:avoid}}
.dk-head{display:flex;flex-wrap:wrap;align-items:baseline;gap:4px 10px;margin:0 0 6px;font-size:14px}
.dk-no{font-family:var(--mono);font-weight:500;font-size:15px;font-variant-numeric:tabular-nums}
.dk-of{color:var(--ink-2);font-size:12.5px;font-variant-numeric:tabular-nums}
.dk-tag{font-size:12.5px;font-weight:600;color:var(--accent);background:var(--accent-soft);border-radius:999px;padding:0 8px}
.dk-pn{margin-left:auto;display:flex;gap:12px;font-size:13.5px}
.dk-frame{position:relative;display:block;overflow:hidden;width:100%;background:var(--grid);border:1px solid var(--grid);
  border-radius:6px}
.dk-frame img{position:absolute;left:0;top:0;width:100%;max-width:none;display:block}
.dk-frame[hidden]{display:none}
.dk-compare{display:grid;grid-template-columns:minmax(0,1.52fr) minmax(360px,1fr);gap:16px;align-items:start}
.dk-compare.is-expanded{grid-template-columns:1fr}
.dk-compare.is-expanded figure{max-width:640px;width:100%;margin:auto}
.dk-original{min-width:0}
.dk-original .dk-text{margin-top:10px}
.dk-zoom,.fig-actions button{font:inherit;font-size:13px;font-weight:600;color:var(--accent);cursor:pointer;
  background:var(--sheet);border:1px solid var(--rule);padding:4px 10px;border-radius:6px}
.dk-zoom{float:right;margin-top:6px}
.dk-compare figure{margin:0;padding:14px;border:1px solid var(--rule);background:var(--sheet);border-radius:8px}
.dk-compare h3{margin:0 0 6px;font-size:17px;line-height:1.4}
.dk-compare figcaption p{font-size:14px;color:var(--ink-2);margin:0 0 12px}
.fig-stage{display:grid;place-items:center;background:#f1f6fa;color:#263e58;aspect-ratio:1.7;
  border-radius:6px;overflow:hidden;cursor:grab}
.fig-stage:active{cursor:grabbing}
.fig-stage:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
.fig-stage canvas{display:block}
.fig-actions,.fig-field{display:flex;align-items:center;gap:10px;font-size:13px;margin-top:8px}
.fig-actions{justify-content:space-between;color:var(--ink-2)}
.fig-field input{min-width:0;flex:1;accent-color:var(--accent);height:28px;margin:0;cursor:pointer}
.fig-field output{min-width:5.5em;text-align:right;font-variant-numeric:tabular-nums}
.fig-readout{font:500 14px/1.5 var(--mono);margin:10px 0 0;padding:8px 10px;border-radius:5px;
  background:var(--accent-soft);color:var(--accent);font-variant-numeric:tabular-nums}
.dk-practice summary{cursor:pointer;width:fit-content;font-weight:600;color:var(--accent);margin-block:14px 8px}
.dk-practice ul{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,280px),1fr));
  list-style:none;gap:6px 14px;padding:0;font-size:14px}
.dk-practice a{text-decoration:none}
.dk-practice a:hover{text-decoration:underline}
.dk-practice b{display:inline-block;min-width:4em;font-variant-numeric:tabular-nums}
.dk-compare .fig3d-title,.dk-compare .fig3d-caption{display:none}
.dk-move{margin:10px 0 0;font-size:14px}
.dk-move b{font-weight:600;margin-right:6px}
.dk-code{margin-top:12px;padding:10px 14px;border:1px solid var(--rule);border-radius:8px;background:var(--sheet)}
.dk-code summary{cursor:pointer;color:var(--accent);font-weight:600;font-size:14px}
.dk-code pre{overflow:auto;font:14px/1.55 var(--mono);tab-size:4}
.dk-code-note{margin:8px 0 6px;font-size:13.5px;line-height:1.55;color:var(--ink-2)}
.dk-code-note code{font:13px var(--mono);overflow-wrap:anywhere}
@media(max-width:820px){.dk-compare{grid-template-columns:1fr;gap:10px}.dk-zoom{display:none}}
/* A view of the 3D kit is taller than the slide beside it: the slide stays in sight while the reader works on it. */
@media(min-width:821px){.dk-compare:not(.is-expanded):has(.fig3d) .dk-original{position:sticky;top:calc(var(--dk-bar-h,58px) + 10px)}}
.dk-text{margin:6px 0 0}
.dk-text summary{cursor:pointer;font-size:13.5px;color:var(--accent);font-weight:600;width:max-content;max-width:100%}
.dk-text pre{margin:6px 0 0;padding:10px 12px;background:var(--sheet);border:1px solid var(--grid);border-radius:8px;
  font-family:var(--body);font-size:14px;line-height:1.55;white-space:pre-wrap;overflow-wrap:anywhere}
.dk-none{margin:6px 0 0;font-size:13.5px;color:var(--ink-2)}
.dk-foot{padding-block:28px 40px;font-size:13px;color:var(--ink-2)}
.dk-foot p{margin:0 0 4px;max-width:90ch}
@media (max-width:520px){.dk-pn{margin-left:0}.dk-facts{grid-template-columns:1fr;gap:0}.dk-facts dd{margin-bottom:4px}}
"""

VIEWER_JS = r"""
(function () {
  'use strict';
  var WORDS = __WORDS__;
  var root = document.documentElement;
  var bar = document.getElementById('dk-bar');
  function setBar() { if (bar) root.style.setProperty('--dk-bar-h', bar.offsetHeight + 'px'); }
  setBar();
  if (window.ResizeObserver && bar) new ResizeObserver(setBar).observe(bar);
  var slides = Array.prototype.slice.call(document.querySelectorAll('.dk-slide'));
  var total = slides.length;
  for (const button of document.querySelectorAll('.dk-zoom')) {
    button.addEventListener('click', () => {
      const expanded = button.closest('.dk-compare').classList.toggle('is-expanded');
      button.textContent = expanded ? WORDS.collapse : WORDS.expand;
      button.setAttribute('aria-expanded', String(expanded));
    });
  }
  // The slide pictures are optional: a copy of the site without them shows the text of each page in their place.
  for (const image of document.querySelectorAll('.dk-frame img')) {
    function showTranscript() {
      const slide = image.closest('.dk-slide');
      image.parentElement.hidden = true;
      const zoom = slide.querySelector('.dk-zoom');
      if (zoom) zoom.hidden = true;
      const transcript = slide.querySelector('.dk-text');
      if (transcript) {
        transcript.open = true;
        transcript.querySelector('summary').textContent = WORDS.unavailable;
      }
    }
    if (image.complete && !image.naturalWidth) showTranscript();
    else image.addEventListener('error', showTranscript, {once:true});
  }
  var form = document.getElementById('dk-go');
  var num = document.getElementById('dk-n');
  function jump(n) {
    n = Math.max(1, Math.min(total, n));
    var id = 'p' + n;
    if (location.hash === '#' + id) {
      var el = document.getElementById(id);
      if (el) el.scrollIntoView();
    } else {
      location.hash = id;
    }
  }
  form.addEventListener('submit', function (e) {
    e.preventDefault();
    var n = parseInt(num.value, 10);
    if (n) jump(n);
  });
  // The page near the top of the window becomes the jump box's placeholder.
  if (window.IntersectionObserver) {
    var seen = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) { if (en.isIntersecting) num.placeholder = en.target.id.slice(1); });
    }, { rootMargin: '-20% 0px -75% 0px' });
    slides.forEach(function (s) { seen.observe(s); });
  }
  // Search: every word typed must occur on the page; case and spaces are ignored.
  var q = document.getElementById('dk-q');
  var hits = document.getElementById('dk-hits');
  var count = document.getElementById('dk-count');
  var pages = null, timer = 0;
  function flatten(text) {
    var s = '', at = [];
    for (var i = 0; i < text.length; i++) {
      var c = text.charAt(i);
      if (/\s/.test(c)) continue;
      s += c.toLowerCase();
      at.push(i);
    }
    return { s: s, at: at };
  }
  function index() {
    if (!pages) {
      pages = slides.map(function (s) {
        var pre = s.querySelector('pre:not([data-lang])');  // not a code example (dk-code)
        var text = pre ? pre.textContent : '';
        return { n: parseInt(s.id.slice(1), 10), text: text, flat: flatten(text) };
      });
    }
    return pages;
  }
  function snippet(p, word) {
    var k = p.flat.s.indexOf(word), from = p.flat.at[k], to = p.flat.at[k + word.length - 1] + 1;
    var a = Math.max(0, from - 30), b = Math.min(p.text.length, to + 60);
    var clean = function (t) { return t.replace(/\s+/g, ' '); };
    var span = document.createElement('span');
    span.className = 'h-s';
    span.appendChild(document.createTextNode((a > 0 ? '… ' : '') + clean(p.text.slice(a, from))));
    var mark = document.createElement('mark');
    mark.textContent = clean(p.text.slice(from, to));
    span.appendChild(mark);
    span.appendChild(document.createTextNode(clean(p.text.slice(to, b)) + (b < p.text.length ? ' …' : '')));
    return span;
  }
  function run() {
    var words = q.value.trim().toLowerCase().split(/\s+/).filter(Boolean);
    hits.textContent = '';
    if (!words.length) { hits.hidden = true; count.textContent = ''; return; }
    var found = index().filter(function (p) {
      return words.every(function (w) { return p.flat.s.indexOf(w) >= 0; });
    });
    found.forEach(function (p) {
      var li = document.createElement('li');
      var a = document.createElement('a');
      a.href = '#p' + p.n;
      var n = document.createElement('span');
      n.className = 'h-p';
      n.textContent = WORDS.page.replace('{n}', p.n);
      a.appendChild(n);
      a.appendChild(snippet(p, words[0]));
      li.appendChild(a);
      hits.appendChild(li);
    });
    hits.hidden = found.length === 0;
    count.textContent = found.length ? WORDS.found.replace('{n}', found.length) : WORDS.none;
  }
  q.addEventListener('input', function () { clearTimeout(timer); timer = setTimeout(run, 120); });
  q.addEventListener('keydown', function (e) { if (e.key === 'Escape') { q.value = ''; run(); } });
  q.addEventListener('focus', function () { if (hits.childNodes.length) hits.hidden = false; });
  hits.addEventListener('click', function (e) {
    var a = e.target.closest('a');
    if (!a) return;
    hits.hidden = true;
    setBar();  // the bar is shorter now; the jump below must use its new height
    if (a.getAttribute('href') === location.hash) {
      e.preventDefault();
      var el = document.getElementById(location.hash.slice(1));
      if (el) el.scrollIntoView();
    }
  });
})();
"""

CODE_LANDING_JS = r"""
(function () {
  'use strict';
  // CodeMirror mounts the slide examples on demand. A cell above the target can grow
  // and shrink between paints, moving the scroll anchor by more than the net change.
  // Follow actual changes in list height only for a new jump, never a restored position.
  if (!window.ResizeObserver) return;
  var list = document.querySelector('.dk-slides'), target, timer, frame;
  var resize = new ResizeObserver(function () {
    cancelAnimationFrame(frame);
    frame = requestAnimationFrame(function () {
      if (location.hash !== target) return stop();
      var slide = document.getElementById(target.slice(1));
      if (slide) slide.scrollIntoView({behavior: 'instant', block: 'start'});
    });
  });
  function stop() {
    resize.disconnect();
    clearTimeout(timer);
    cancelAnimationFrame(frame);
  }
  function track(hash) {
    stop();
    if (!/^#p\d+$/.test(hash)) return;
    target = hash;
    resize.observe(list);
    timer = setTimeout(stop, 2500);
  }
  ['wheel', 'pointerdown', 'touchstart', 'mousedown', 'keydown', 'pagehide'].forEach(function (event) {
    window.addEventListener(event, stop, {capture: true, passive: true});
  });
  document.addEventListener('click', function (event) {
    if (event.button || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    var link = event.target.closest('a[href^="#p"]');
    if (link) track(link.hash);
  });
  document.getElementById('dk-go').addEventListener('submit', function () { track(location.hash); });
  var nav = performance.getEntriesByType('navigation')[0];
  if (!nav || nav.type === 'navigate') track(location.hash);
})();
"""

# A deck with corrected text: the find reads the plain form of a corrected page from PLAIN ({"p<n>": text}) and the
# raw text of the other pages from their <pre>. The two lines of VIEWER_JS on the left become the ones on the right
# (viewer() checks that each occurs once), so the viewers of the other decks keep the script byte for byte.
FIND_FIXED = (("  var WORDS = __WORDS__;\n",
               "  var WORDS = __WORDS__;\n  var PLAIN = __PLAIN__;  // the plain form of the corrected text by slide id\n"),
              ("        var text = pre ? pre.textContent : '';\n",
               "        var text = PLAIN.hasOwnProperty(s.id) ? PLAIN[s.id] : (pre ? pre.textContent : '');\n"))
# A deck drawn again: the find reads the words of div.rd, with a blank between the pieces (a cell, a label, a bold word).
FIND_REDRAWN = (("        var pre = s.querySelector('pre:not([data-lang])');  // not a code example (dk-code)\n",
                 "        var pre = s.querySelector('.rd'), words = [], node, tex = false, was;  // the page drawn again\n"
                 "        for (var walk = document.createTreeWalker(pre, NodeFilter.SHOW_TEXT); (node = walk.nextNode());) {\n"
                 "          if (node.parentNode.closest('.tx-m, .cm-reading')) continue;  // search the original text once\n"
                 "          was = tex; tex = !!node.parentNode.closest('.tx');  // a formula in a line belongs to its neighbours\n"
                 "          if (words.length && (tex || was)) words[words.length - 1] += node.data; else words.push(node.data);\n"
                 "        }\n"),
                ("        var text = pre ? pre.textContent : '';\n",
                 "        var text = words.join(' ');\n"))
# The fold of a corrected page (FIXED_CSS, only in the viewers of decks with corrected text): the corrected text in
# div.dk-fixed with its line breaks; a nested fold with the fixes and the raw text in a <pre>.
FIXED_CSS = """
.dk-fixed{margin:6px 0 0;padding:10px 12px;background:var(--sheet);border:1px solid var(--grid);border-radius:8px;
  font-size:14px;line-height:1.6;white-space:pre-wrap;overflow-wrap:anywhere;overflow-x:auto}
.dk-fixed .dk-dm{margin:2px 0}
.dk-fixed mjx-container[display="true"]{margin:.3em 0}
.dk-raw{margin:8px 0 0}
.dk-raw summary{cursor:pointer;font-size:13px;color:var(--ink-2);font-weight:600;width:max-content;max-width:100%}
.dk-fixes{margin:6px 0 0;padding:0 0 0 1.6em;font-size:13.5px}
.dk-fixes li{margin:0 0 10px;min-width:0}
.dk-fx-h{margin:0}
.dk-fx-h b{font-weight:600;color:var(--accent);margin-right:8px}
.dk-fx-b{font-size:12.5px;color:var(--ink-2);margin-right:8px}
.dk-fx-l{display:block;margin:4px 0 0;font-size:12px;color:var(--ink-2)}
.dk-fx-o,.dk-fx-n{display:block;margin:2px 0 0;padding:4px 8px;border-radius:6px;font-family:var(--body);font-size:13.5px;
  white-space:pre-wrap;overflow-wrap:anywhere}
.dk-fx-o{background:var(--grid)}
.dk-fx-n{background:var(--accent-soft)}
.dk-raw-h{margin:8px 0 0;font-size:12px;color:var(--ink-2)}
"""
# MathJax 3.2.2 (the address the site's pages use), only in a viewer whose corrected text has formulas. It reads
# \( \) and \[ \] only (no dollar signs, no environments or escapes outside a formula), draws SVG, typesets only inside
# div.dk-fixed, and there only the formula elements (dk-tex) inside the ignored container (dk-notex); the nested fold
# with the fixes and the raw text carries dk-notex too, and its <code> and <pre> are skipped anyway.
MATHJAX = (r"<script>window.MathJax={tex:{inlineMath:[['\\(','\\)']],displayMath:[['\\[','\\]']],processEscapes:false,"
           r"processEnvironments:false,processRefs:false},svg:{fontCache:'global'},options:{ignoreHtmlClass:'dk-notex',"
           r"processHtmlClass:'dk-tex',menuOptions:{settings:{inTabOrder:false}}},startup:{elements:['.dk-fixed']}};"
           "</script>\n"
           '<script src="https://cdnjs.cloudflare.com/ajax/libs/mathjax/3.2.2/es5/tex-svg.min.js" async></script>')

# The formulas of a drawn deck are set one by one (redraw/tex.js), so every picture of a formula carries its own letters.
MATHJAX_DRAWN = MATHJAX.replace("svg:{fontCache:'global'}", "svg:{fontCache:'local',mtextInheritFont:true}")

# The page text of a text-only deck (TEXT_CSS, only in those viewers): the text in the open in pre.dk-page, the line on
# what the reader sees above the pages, and the note under a short page.
TEXT_CSS = """
.dk-plain{margin:14px 0 0;max-width:80ch;font-size:14px;color:var(--note-ink);background:var(--note-soft);border-radius:6px;
  padding:6px 10px}
.dk-page{margin:0;padding:12px 14px;background:var(--sheet);border:1px solid var(--grid);border-radius:8px;
  font-family:var(--body);font-size:15px;line-height:1.6;white-space:pre-wrap;overflow-wrap:anywhere}
.dk-short{margin:6px 0 0;max-width:80ch;font-size:13.5px;color:var(--ink-2)}
"""
# A corrected page of a text-only deck shows div.dk-fixed in the open, so its nested fold lies outside .dk-text: the raw
# text's <pre> there gets the wrapping of the fold of a picture deck (TEXT_FIXED_CSS, only in such a viewer).
TEXT_FIXED_CSS = """
.dk-raw pre{margin:6px 0 0;padding:10px 12px;background:var(--sheet);border:1px solid var(--grid);border-radius:8px;
  font-family:var(--body);font-size:14px;line-height:1.55;white-space:pre-wrap;overflow-wrap:anywhere}
"""

STRIP_CSS = """
/* Slide strips (SP/decks/decks_site.py, inserted by build_site.py): thumbnails of a session's slides under its
   heading, each a link into the slide viewer. Scoped to .sslide and reset like the see-also boxes. */
.sslide,.sslide *{all:revert;box-sizing:border-box}
.sslide{display:block;margin:12px 0 18px;padding:10px 12px 6px;border:1px solid var(--snav-rule);border-radius:8px;
  background:var(--snav-bg);color:var(--snav-ink);max-width:100%;clear:both;text-align:left;
  font:14px/1.5 "IBM Plex Sans KR","Apple SD Gothic Neo","Malgun Gothic",system-ui,-apple-system,sans-serif;
  word-break:keep-all;overflow-wrap:anywhere}
.sslide .sslide-h{display:block;margin:0 0 8px;font-size:13px;font-weight:600;color:var(--snav-muted)}
.sslide .sslide-h a{color:var(--snav-accent);text-decoration:underline;text-underline-offset:2px}
.sslide .sslide-list{display:flex;gap:8px;list-style:none;margin:0;padding:0 0 8px;overflow-x:auto;
  overscroll-behavior-x:contain;scroll-snap-type:x proximity}
.sslide .sslide-list > li{display:block;flex:0 0 auto;margin:0;padding:0;scroll-snap-align:start}
.sslide .sslide-a{display:block;width:152px;text-decoration:none;color:var(--snav-muted)}
.sslide .sslide-a:focus-visible{outline:2px solid var(--snav-accent);outline-offset:2px;border-radius:4px}
.sslide .sslide-f{display:block;position:relative;overflow:hidden;width:152px;aspect-ratio:16/9;
  border:1px solid var(--snav-rule);border-radius:4px;background:var(--snav-soft)}
.sslide .sslide-a:hover .sslide-f{border-color:var(--snav-accent)}
.sslide .sslide-caption{padding:8px;font-size:12px;line-height:1.45;overflow-wrap:anywhere}
.sslide .sslide-f img{position:absolute;display:block;max-width:none;margin:0;padding:0;border:0;left:0;top:0}
.sslide .sslide-n{display:block;margin:2px 0 0;font-size:12px;text-align:center;font-variant-numeric:tabular-nums}
.sslide .sslide-f[data-figure]+.sslide-n{position:relative}
.sslide .sslide-f[data-figure]+.sslide-n::after{content:"3D";position:absolute;right:0;top:1px;padding:0 6px;
  border-radius:4px;background:var(--snav-accent);color:var(--snav-bg);font-weight:600;font-size:11px;line-height:16px}
"""
# The 3D mark of a slide with a model (Codex, 2026-12-13) sits under the picture, at the right end of the number's
# row. Codex drew it over the picture's lower right corner; there it hid a part of the slide and added about 8 to
# the score of the pixel check of SP/site/check_site.js, which compares every thumbnail with its sprite cell and
# allows 10 (2026-12-15, stage codex:merge, chapter 4: mujoco page 17 scored 9.94 in the light theme and 11.25 in
# the dark one; without a mark the largest score on record is 6.3). The row keeps its height: the mark is
# positioned, so it takes no part in the line.
THUMB_COLS, THUMB_ROWS = 8, 15  # the thumbnail sprites' largest grid (gen_decks.THUMB_COLS, THUMB_PAGES // THUMB_COLS)

# Publish batches (SP/decks/STATE.md): each must fit one publish (at most 255 files and 64 MB), and the whole site one
# version (at most 511 files and 256 MB). Batch A also sends the main page (file_path), the slide search text and the
# covers sprite. test_decks.py checks the limits; python decks_site.py --plan prints the batches.
# A batch is one publish call and one pack of hover previews (preview-<B>.json). Seven since 2026-12-22 (eleven before):
# a site version holds 511 files, and the eighteen decks of that day need their places.
BATCHES = {
    "A": ["basics1", "basics2", "mujoco", "ros2", "urdf", "urdf28", "hw2", "hw"],  # chapters 1 to 7, with pictures
    "B": ["est", "est0", "makeup", "vision", "vision0", "vision2", "slampid", "slampid2", "path"],  # chapters 8 to 13
    "C": [f"team{n}" for n in range(1, 17)],
    # from here on text only, one file each
    "D": ["path2", "navi2", "navi3", "navi", "slam12a", "slam12b", "slam3", "slam4"],
    "E": ["pyenv", "py3", "py4", "py5", "py6", "py7", "py8a", "py8b", "py9", "git"],
    "F": ["learn1b", "learn1c", "learn1r", "learn1", "learn2b", "learn2c", "learn2", "learn3c", "learn3b", "learn3", "learn4b", "learn4stage", "learn4", "learn5b", "learn5stage", "learn5"],
    "G": ["field1", "field2", "field3", "field4"],
}
BATCH_EXTRAS = {"A": ["decks/search.json", "decks/covers.webp", "decks/figures.js", "decks/preview.json", "editor.js", "python_worker.js", "ui.css", "index.html"]}
LIMITS = {"publish_files": 255, "publish_bytes": 64 * 1024 * 1024, "version_files": 511,
          "version_bytes": 256 * 1024 * 1024, "text_bytes": 16 * 1024 * 1024, "binary_bytes": 15 * 1024 * 1024}
STRIP_CSS += "".join(
    [f".sslide img.tw{c}{{width:{c * 100}%}}" for c in range(1, THUMB_COLS + 1)]
    + [f".sslide img.th{r}{{height:{r * 100}%}}" for r in range(1, THUMB_ROWS + 1)]
    + [f".sslide img.tc{c}{{left:-{c * 100}%}}" for c in range(THUMB_COLS)]
    + [f".sslide img.tr{r}{{top:-{r * 100}%}}" for r in range(THUMB_ROWS)]) + "\n"


def esc(text) -> str:
    return html.escape("" if text is None else str(text), quote=True)


def load_records() -> dict:
    """{deck id: data/<id>.json} in the course index's deck order (decks never rendered are left out). A deck with
    corrected text carries its fixed/<id>.json under "fixed"; a stale one stops the script (fix_tools.load_fixed)."""
    index = json.loads(INDEX_DATA.read_text(encoding="utf-8"))
    out = {}
    for deck in index["decks"]:
        path = DATA / f"{deck['id']}.json"
        if path.exists():
            record = json.loads(path.read_text(encoding="utf-8"))
            try:
                fixed = fix_tools.load_fixed(deck["id"], record)
            except fix_tools.FixError as e:
                raise SystemExit(f"decks_site.py: deck {deck['id']}: {e}") from e
            if fixed:
                record["fixed"] = fixed
            drawn = REDRAWN / path.name
            if drawn.exists():
                if not record.get("text_only"):
                    raise SystemExit(f"decks_site.py: {drawn.name} is for a deck with pictures")
                again = json.loads(drawn.read_text(encoding="utf-8"))
                if again["sha256"] != record["sha256"] or [p["n"] for p in again["pages"]] != [p["n"] for p in record["pages"]]:
                    raise SystemExit(f"decks_site.py: {drawn.name} was drawn from another PDF: run redraw/redraw.py {deck['id']}")
                formulas = tex.Table(deck["id"], TEX_ROWS)
                for p in again["pages"]:
                    p["html"] = formulas.apply(p["html"])
                if formulas.missing:
                    raise SystemExit(f"decks_site.py: deck {deck['id']}: formula lines without a row in read/tex.tsv: {formulas.missing}")
                record["formulas"] = formulas.count
                record["redrawn"] = {p["n"]: p for p in again["pages"]}
                snips = READ / f"{deck['id']}.snips.json"
                if snips.exists():  # its code stood in pictures: the drawing holds more words than the text layer
                    kinds = [b["kind"] for p in json.loads(snips.read_text(encoding="utf-8"))["pages"] for q in p["pictures"] if q["kind"] == "code" for b in q["blocks"]]
                    record["code"] = {"code": kinds.count("code"), "out": kinds.count("out")}
                    record["plain"] = {n: plain_of(p["html"]) for n, p in record["redrawn"].items()}
            out[deck["id"]] = record
    return out


@lru_cache(maxsize=1)
def kept_records() -> dict:
    """load_records() once per run: every page of the site asks for its strips and slide links, and only reads them."""
    return load_records()


def sized(page_html: str) -> str:
    """Every long block of code of a drawn page says how many letters its longest line has: rd.css then sets it smaller where
    the column is narrow, instead of hiding the end of the line."""
    def one(m):
        lines = html.unescape(re.sub(r"<[^>]+>", "", m[2])).split("\n")
        longest = max(sum(1.67 if ord(ch) > 0x2E80 else 1 for ch in line) for line in lines)
        return f'<pre{m[1]} style="--n:{longest:.0f}">{m[2]}</pre>' if longest > 40 else m[0]
    return re.sub(r'<pre((?: class="[^"]*")?)>(.*?)</pre>', one, page_html, flags=re.DOTALL)


def plain_of(page_html: str) -> str:
    """The words of a drawn page, line by line."""
    text = re.sub(r"<br>|</(?:p|h3|li|tr|pre|text|div|dd|figure)>", "\n", re.sub(r"</t[dh]>", "  ", page_html))
    text = html.unescape(re.sub(r"<[^>]+>", "", text))
    return re.sub(r"\n\s*\n+", "\n", re.sub(r"[ \t]+\n", "\n", text)).strip("\n")


def shown_text(record: dict, page: dict) -> str:
    """The text a page shows in alt texts, tooltips and searches: the plain form of its corrected text where the deck
    has one, the words of its drawing where its code stood in pictures, else the extracted text."""
    if record.get("plain"):
        return record["plain"][page["n"]]
    fixed = record.get("fixed")
    return fixed["pages"][page["n"] - 1]["plain"] if fixed else page["text"]


def load_index() -> dict:
    return json.loads(INDEX_DATA.read_text(encoding="utf-8"))


def ranges(starts: list, last: int) -> list:
    """[(start, end)] for items that start at the given pages; each runs to the page before the next start."""
    out = []
    for i, start in enumerate(starts):
        end = starts[i + 1] - 1 if i + 1 < len(starts) else last
        out.append((start, max(start, end)))
    return out


def page_range(a: int, b: int) -> str:
    return WORDS["page"].format(n=a) if a == b else WORDS["range"].format(a=a, b=b)


def first_line(text: str) -> str:
    line = next((x for x in text.split("\n") if x.strip()), "")
    return line if len(line) <= 90 else line[:89] + "…"


def viewer_path(deck_id: str, page: int | None = None) -> str:
    """The viewer's path from the site root (with the slide's anchor)."""
    return f"decks/{deck_id}/index.html" + (f"#p{page}" if page else "")


def study_attrs(study: dict | None, pages: dict, joined: set, root: str) -> tuple[str, str] | None:
    """(link attributes, label) for a session's study section, as a site link (see nav.link_attrs)."""
    target = study_target(study, pages)
    if target is None:
        return None
    page, anchor = target
    return nav.link_attrs(page, anchor, joined, root), study.get("label") or page["title"]


def study_target(study: dict | None, pages: dict) -> tuple[dict, str] | None:
    """(page of the site, anchor) that a study link of the course index data points to (see nav.page_address)."""
    if not study or study.get("pending") or not study.get("url"):
        return None
    return nav.split_address(study["url"], pages)


def load_notes() -> dict:
    """{deck id: {page: [(site page, anchor, note)]}} of read/notes.tsv: where a slide reads wrong, and the place of our
    pages that explains it."""
    out: dict = {}
    for i, line in enumerate((READ / "notes.tsv").read_text(encoding="utf-8").splitlines(), 1):
        if not line or line.startswith("#"):
            continue
        cells = line.split("\t")
        if len(cells) != 5 or not all(c.strip() for c in cells):
            raise SystemExit(f"decks_site.py: read/notes.tsv:{i}: want deck, page, words of the slide, target and note")
        deck, page, _words, target, note = cells
        out.setdefault(deck, {}).setdefault(int(page), []).append((*target.split("#"), note))
    return out


NOTES = load_notes()


# ------------------------------------------------------------------------------------------------ the viewer
def sprite_classes(record: dict) -> str:
    """CSS for the slide images: each sits in its frame at its own offset in its sprite (k<index>, n<count>)."""
    first = record["pages"][0]["image"]
    rules = [f".dk-frame{{aspect-ratio:{first['w']}/{first['h']}}}"]
    counts = {s["pages"][1] - s["pages"][0] + 1 for s in record["sprites"]}
    rules += [f".dk-frame img.n{c}{{height:{c * 100}%}}" for c in sorted(counts)]
    rules += [f".dk-frame img.k{k}{{top:-{k * 100}%}}" for k in range(1, max(counts))]
    return "".join(rules)


def jumps_html(deck: dict, record: dict, pages: dict, joined: set, root: str) -> str:
    n_pages = record["page_count"]
    if deck["sessions"]:
        items = []
        unit = deck.get("unit", UNIT)
        spans = ranges([s["page"] for s in deck["sessions"]], n_pages)
        for s, (a, b) in zip(deck["sessions"], spans, strict=True):
            study = study_attrs(s.get("study"), pages, joined, root)
            study_html = (f'<span class="j-s">{esc(WORDS["study"])}: <a {study[0]}>{esc(study[1])}'
                          f'<span class="snav-out">{esc(nav.WORDS["out"])}</span></a></span>') if study else ""
            items.append(f'<li><a class="j-a" href="#p{a}"><b>{esc(WORDS["session"].format(n=s["n"], unit=unit))}</b>'
                         f'{esc(s["topic"])}</a><span class="j-r">{esc(page_range(a, b))}</span>'
                         f"{study_html}</li>")
        head = WORDS["sessions"].format(unit=unit)
    elif deck["parts"]:
        spans = ranges([p["page"] for p in deck["parts"]], n_pages)
        items = [f'<li><a class="j-a" href="#p{a}">{esc(p["label"])}</a>'
                 f'<span class="j-r">{esc(page_range(a, b))}</span></li>'
                 for p, (a, b) in zip(deck["parts"], spans, strict=True)]
        head = WORDS["parts"]
    else:
        return ""
    return (f'<section class="dk-index" aria-labelledby="dk-index-h"><h2 id="dk-index-h">{esc(head)}</h2>'
            f'<ol class="dk-jumps">{"".join(items)}</ol></section>')


def session_of_pages(deck: dict, n_pages: int) -> dict:
    """{page: session number} for the pages inside a session's range."""
    out = {}
    if deck["sessions"]:
        spans = ranges([s["page"] for s in deck["sessions"]], n_pages)
        for s, (a, b) in zip(deck["sessions"], spans, strict=True):
            for n in range(a, b + 1):
                out.setdefault(n, s["n"])
    return out


def fixed_html(fixed_page: dict) -> str:
    """The corrected text as HTML: the text with its line breaks (div.dk-fixed keeps them), every inline formula in
    span.dk-tex and every display formula in div.dk-tex.dk-dm, which makes its own line, with its delimiters."""
    text = fixed_page["text"]
    segs = fix_tools.segments(text) if fixed_page["formulas"] else [("text", text)]
    out = []
    for k, (kind, value) in enumerate(segs):
        if kind == "text":
            if k and segs[k - 1][0] == "display":
                value = value.removeprefix("\n")
            if k + 1 < len(segs) and segs[k + 1][0] == "display":
                value = value.removesuffix("\n")
            out.append(esc(value))
        elif kind == "inline":
            out.append(f'<span class="dk-tex">{esc(TEX_INLINE[0] + value + TEX_INLINE[1])}</span>')
        else:
            out.append(f'<div class="dk-tex dk-dm">{esc(TEX_DISPLAY[0] + value + TEX_DISPLAY[1])}</div>')
    return "".join(out)


TEX_INLINE, TEX_DISPLAY = ("\\(", "\\)"), ("\\[", "\\]")


def fixed_fold(page: dict, fixed_page: dict) -> str:
    """The fold "텍스트 보기" of a corrected page: the corrected text, and a nested fold with the fixes (kind, basis, note, old
    and new) and the raw text."""
    return f'<details class="dk-text"><summary>{esc(WORDS["text"])}</summary>{fixed_inner(page, fixed_page)}</details>'


def fixed_inner(page: dict, fixed_page: dict) -> str:
    """The corrected text of a page and the nested fold with the fixes and the raw text: inside the fold "텍스트 보기" of a
    picture deck (fixed_fold), in the open on a text-only deck (text_slide_html)."""
    items = []
    for f in fixed_page["fixes"]:
        old = esc(WORDS["whole"]) if f.get("whole") else esc(f["old"])
        new = esc(f["new"]) if f["new"] else esc(WORDS["removed"])
        items.append(f'<li><p class="dk-fx-h"><b>{esc(KIND_WORDS[f["kind"]])}</b><span class="dk-fx-b">'
                     f'{esc(WORDS["basis"])}: {esc(HOW_WORDS[f["how"]])}</span>{esc(f["note"])}</p>'
                     f'<span class="dk-fx-l">{esc(WORDS["before"])}</span><code class="dk-fx-o">{old}</code>'
                     f'<span class="dk-fx-l">{esc(WORDS["after"])}</span><code class="dk-fx-n">{new}</code></li>')
    fixes = f'<ol class="dk-fixes">{"".join(items)}</ol>' if items else ""
    return (f'<div class="dk-fixed dk-notex">{fixed_html(fixed_page)}</div>'
            f'<details class="dk-raw dk-notex"><summary>{esc(WORDS["raw"])}</summary>{fixes}'
            f'<p class="dk-raw-h">{esc(WORDS["raw_text"])}</p>'
            + (f'<pre>{esc(page["text"])}</pre>' if page["text"] else f'<p class="dk-none">{esc(WORDS["no_text"])}</p>')
            + "</details>")


def corrected(record: dict, n: int) -> tuple[dict | None, list]:
    """(the corrected page, the slide's errors on it) where page n has fixes or slide errors, else (None, [])."""
    fixed = record.get("fixed")
    if not fixed:
        return None, []
    errors = [e for e in fixed["slide_errors"] if e["page"] == n]
    page = fixed["pages"][n - 1]
    return (page, errors) if page["fixes"] or errors else (None, [])


_fig3d_build = None


def fig3d_build():
    """The build of the study page with the 3D views (R/ch13/page/build.py), read for its import map, the fallback
    sentence of every view (FIG_PAIRS) and the data file a view reads (data_key): one source for the page and the
    viewers. Importing it builds nothing."""
    global _fig3d_build
    if _fig3d_build is None:
        spec = importlib.util.spec_from_file_location("fig3d_page_build", FIG3D_BUILD)
        _fig3d_build = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(_fig3d_build)
    return _fig3d_build


def chapter_views(index: dict, pages: dict) -> dict:
    """{"<page key>#<anchor>": (kind, label, page, anchor)} of every view and exercise that the course index names in a
    chapter's row (gen_data.CHAPTER_VIEWS)."""
    out = {}
    for chapter in index["chapters"]:
        for group in chapter.get("views", []):
            for item in group["items"]:
                page, anchor = nav.split_address(item["url"], pages)
                out[f"{page['key']}#{anchor}"] = (group["kind"], item["label"], page, anchor)
    return out


def page_name(page: dict) -> str:
    """How a line of a viewer names a study page: "13장" for the pages of a chapter, else its short name."""
    m = re.match(r"\d+장", page["label"])
    return m.group(0) if m else page["label"]


class Figures:
    """The entries of figures.json for one deck, with what their links need."""

    def __init__(self, record: dict, index: dict, pages: dict, joined: set, root: str) -> None:
        self.entries = FIGURES.get(record["id"], {})
        self.notes = NOTES.get(record["id"], {})
        self.root, self.joined, self.pages = root, joined, pages
        self.views = chapter_views(index, pages)
        for n, entry in self.entries.items():
            kinds = [k for k in ("scene", "fig3d", "link") if k in entry]
            if len(kinds) != 1 or (record.get("text_only") and kinds != ["link"]):
                raise SystemExit(f"figures.json: {record['id']} p{n}: an entry has one of scene, fig3d and link (a text-only deck: link)")
            if self.target(entry) not in self.views and kinds != ["scene"]:
                raise SystemExit(f"figures.json: {record['id']} p{n}: the course index names no view {self.target(entry)}")

    @staticmethod
    def target(entry: dict) -> str:
        return entry.get("link") or f"{FIG3D_PAGE}#fig-{entry.get('fig3d')}"

    def has(self, kind: str) -> bool:
        return any(kind in entry for entry in self.entries.values())

    def label(self, n: str) -> str:
        entry = self.entries[n]
        return entry["title"] if "title" in entry else self.views[self.target(entry)][1]

    def link(self, entry: dict, text: str) -> str:
        _kind, _label, page, anchor = self.views[self.target(entry)]
        return f"<a {nav.link_attrs(page, anchor, self.joined, self.root)}>{esc(text)}</a>"

    def line(self, n: int) -> str:
        """The line under a page that leads to the view or exercise of its entry ("" when the entry is no link)."""
        entry = self.entries.get(str(n), {})
        if "link" not in entry:
            return ""
        kind, label, page, _anchor = self.views[self.target(entry)]
        text = WORDS["move_link"].format(page=page_name(page), kind=kind, label=label)
        return f'<p class="dk-move"><b>{esc(WORDS["move"])}</b>{self.link(entry, text)}</p>'

    def reading(self, n: int, errors: list = ()) -> str:
        """How to read page n where the slide is wrong: the errors that its corrected text names and the notes of
        read/notes.tsv with their link ("" on most pages). In the open, so that nobody learns the wrong number."""
        head = f'<p class="dk-err"><b>{esc(WORDS["slide_error"])}</b>'
        out = [f'{head}{esc(e["note"])}</p>' for e in errors]
        for key, anchor, note in self.notes.get(n, []):
            page = nav.by_key(self.pages)[key]
            more = f'<a {nav.link_attrs(page, anchor, self.joined, self.root)}>{esc(WORDS["reading_more"].format(page=page_name(page)))}</a>'
            out.append(f"{head}{esc(note)} {more}</p>")
        return "".join(out)

    def beside(self, n: int) -> str:
        """The figure beside a slide: its caption and the place that figures.js or fig3d.js fills ("" without one)."""
        entry = self.entries.get(str(n), {})
        if "scene" in entry:
            return (f'<figure><figcaption><h3>{esc(entry["title"])}</h3><p>{esc(entry["note"])}</p></figcaption>'
                    f'<div class="fig-interactive" data-scene="{esc(entry["scene"])}">{WORDS["loading"]}</div></figure>')
        if "fig3d" not in entry:
            return ""
        build, key = fig3d_build(), entry["fig3d"]
        _kind, _label, page, _anchor = self.views[self.target(entry)]
        mode = f' data-mode="{esc(entry["mode"])}"' if entry.get("mode") else ""
        more = self.link(entry, WORDS["in_page"].format(page=page_name(page)))
        return (f'<figure><figcaption><h3>{esc(entry["title"])}</h3><p>{esc(entry["note"])} {more}</p></figcaption>'
                f'<div class="fig3d" data-fig="{esc(key)}" data-src="{self.root}{FIG3D_PAGE}/data/{build.data_key(key)}.json"{mode}>'
                f'<p class="fig3d-fallback">{esc(build.FALLBACK_HEAD + build.FIG_PAIRS[key][2])}</p></div></figure>')


def practice_links(deck_id: str, figs: Figures) -> str:
    """One jump per slide that adds a model, a link to one, or an editable code sample."""
    figures = figs.entries
    examples = EXAMPLES.get(deck_id, {})
    links = []
    for number in sorted(figures.keys() | examples.keys(), key=int):
        labels = []
        if number in figures:
            labels.append(esc(figs.label(number)))
        if number in examples:
            labels.append(WORDS["example"])
        links.append(f'<li><a href="#p{number}"><b>{number}쪽</b>{" · ".join(labels)}</a></li>')
    if not links:
        return ""
    title = " · ".join(name for name, there in (
        (WORDS["interactive"], figs.has("scene") or figs.has("fig3d")), (WORDS["links"], figs.has("link")), (WORDS["example"], examples)) if there)
    return f'<details class="dk-practice"><summary>{title} ({len(links)})</summary><ul>{"".join(links)}</ul></details>'


def example_note(example: dict, n: int) -> str:
    """The line above the code example of page n. Since 2026-12-15 (stage examples:en of the run codex-1214; the
    learner: "한글 소스코드를 업계 관례에 맞는 영문자로 번역") the examples are the English versions of the slides'
    code, and source.course_files names the course files the slide shows (none: the code is the slide's own). The
    editor's button 원본 보기 shows this English code before the reader's edits, so the line says where the class
    original (mostly with Korean names) is. An example without source stops the build: the line would guess."""
    source = example.get("source")
    if source is None:
        raise SystemExit(f"examples.json: the example of page {n} has no source field (SP/codex/examples.md, section 3)")
    files = ", ".join(f"<code>{esc(f)}</code>" for f in source["course_files"])
    key = "example_note" + ("" if source["translated"] else "_same") + ("" if files else "_slide")
    # the English file of the whole example is public (this repository); a slide shows only a part of it
    links = ", ".join(f'<a href="{REPOSITORY_FILE}{quote(f)}" target="_blank" rel="noopener"><code>{esc(f.rsplit("/", 1)[1])}</code></a>'
                      for f in source.get("rewrites") or [] if f)
    whole = esc(WORDS["example_whole"]).format(files=links) if links else ""
    return f'<p class="dk-code-note">{esc(WORDS[key]).format(n=n, files=files, whole=whole)}</p>'


def slide_html(record: dict, page: dict, session: int | None, figs: Figures, unit: str = UNIT) -> str:
    n, total = page["n"], record["page_count"]
    img = page["image"]
    sprite = next(s for s in record["sprites"] if s["file"] == img["sprite"])
    k = img["y"] // img["h"]
    count = sprite["pages"][1] - sprite["pages"][0] + 1
    shown = shown_text(record, page)
    alt = WORDS["page"].format(n=n) + (": " + first_line(shown) if shown else "")
    pn = []
    if n > 1:
        pn.append(f'<a href="#p{n - 1}">{esc(WORDS["prev"])}</a>')
    if n < total:
        pn.append(f'<a href="#p{n + 1}">{esc(WORDS["next"])}</a>')
    tag = f'<span class="dk-tag">{esc(WORDS["session"].format(n=session, unit=unit))}</span>' if session else ""
    fixed_page, errors = corrected(record, n)
    if fixed_page:
        text = fixed_fold(page, fixed_page)
    else:
        text = (f'<details class="dk-text"><summary>{esc(WORDS["text"])}</summary><pre>{esc(page["text"])}</pre></details>'
                if page["text"] else f'<p class="dk-none">{esc(WORDS["no_text"])}</p>')
    source = f' data-text-source="{esc(page["source"])}"' if page.get("source") else ""
    frame = (f'<div class="dk-frame"><img class="k{k} n{count}" src="{esc(img["sprite"])}" alt="{esc(alt)}" '
             f'width="{sprite["w"]}" height="{sprite["h"]}" loading="lazy" decoding="async"></div>')
    reading = figs.reading(n, errors)
    content = frame + reading + text + figs.line(n)
    figure = figs.beside(n)
    if figure:
        content = (f'<div class="dk-compare"><div class="dk-original">{frame}'
                   f'<button class="dk-zoom" type="button" aria-expanded="false">{WORDS["expand"]}</button>{reading}{text}</div>'
                   f"{figure}</div>")
    example = EXAMPLES.get(record["id"], {}).get(str(n))
    if example:
        language = esc(example["language"])
        content += (f'<details class="dk-code"><summary>{WORDS["example"]} · {language}</summary>{example_note(example, n)}'
                    f'<pre data-lang="{language}"><code>{esc(example["code"])}</code></pre></details>')
    return (f'<li class="dk-slide" id="p{n}"{source}><div class="dk-head"><a class="dk-no" href="#p{n}">'
            f'{esc(WORDS["page"].format(n=n))}</a><span class="dk-of">{esc(WORDS["of"].format(n=total))}</span>{tag}'
            f'<span class="dk-pn">{"".join(pn)}</span></div>{content}</li>')


def text_slide_html(record: dict, page: dict, session: int | None, figs: Figures, unit: str = UNIT) -> str:
    """A page of a text-only deck: the head of a slide and the page's text in the open (no image, no fold)."""
    n, total = page["n"], record["page_count"]
    pn = []
    if n > 1:
        pn.append(f'<a href="#p{n - 1}">{esc(WORDS["prev"])}</a>')
    if n < total:
        pn.append(f'<a href="#p{n + 1}">{esc(WORDS["next"])}</a>')
    tag = f'<span class="dk-tag">{esc(WORDS["session"].format(n=session, unit=unit))}</span>' if session else ""
    fixed_page, errors = corrected(record, n)
    drawn = record.get("redrawn")
    if drawn:
        body = f'<div class="rd">{sized(drawn[n]["html"])}</div>'
        if fixed_page:  # its formulas in TeX and what was corrected
            body += figs.reading(n, errors) + f'<details class="dk-text"><summary>{esc(WORDS["fixed_more"])}</summary>{fixed_inner(page, fixed_page)}</details>'
    elif fixed_page:
        body = fixed_inner(page, fixed_page) + figs.reading(n, errors)
    else:
        body = f'<pre class="dk-page">{esc(page["text"])}</pre>' if page["text"] else ""
    if not fixed_page:
        body += figs.reading(n)
    if drawn:
        # The drawing and its search text remain intact. The copy below is editable.
        cells = python_cells.programs(record["id"], drawn[n]["html"])
        for i, code in enumerate(cells, 1):
            label = f"Python 실습 · {n}쪽" + (f" · 예제 {i}" if len(cells) > 1 else "")
            body += (f'<details class="dk-code"><summary>{label}</summary>'
                     '<p class="dk-code-note">앞에서 정의한 이름이 필요하면 코드 편집으로 추가하세요.</p>'
                     f'<pre data-lang="python"><code>{esc(code)}</code></pre></details>')
    note = ""
    if n in record["short_pages"] and not drawn:
        if page["pictures"]:
            note = WORDS["short_pic"] if page["text"] else WORDS["empty_pic"]
        elif not page["text"]:
            note = WORDS["empty"]
    note_html = f'<p class="dk-short">{esc(note)}</p>' if note else ""
    source = f' data-text-source="{esc(page["source"])}"' if page.get("source") else ""
    return (f'<li class="dk-slide" id="p{n}"{source}><div class="dk-head"><a class="dk-no" href="#p{n}">'
            f'{esc(WORDS["page"].format(n=n))}</a><span class="dk-of">{esc(WORDS["of"].format(n=total))}</span>{tag}'
            f'<span class="dk-pn">{"".join(pn)}</span></div>{body}{note_html}{figs.line(n)}</li>')


def text_facts(record: dict) -> str:
    """The facts of a text-only deck: how the three tools compare, the short pages, the personal data left out."""
    if record.get("read"):
        figs = [p["figs"] for p in record["redrawn"].values() if p["figs"]]
        fact = private_fact(record)
        return (f'<dt>{esc(WORDS["read"])}</dt><dd>{esc(WORDS["read_" + record["read"]["how"]].format(f=record["read"]["from_other_editions"]))}</dd>'
                f'<dt>{esc(WORDS["redrawn"])}</dt><dd>{esc(WORDS["redrawn_n"].format(n=len(figs), k=sum(figs)) if figs else WORDS["redrawn_none"])}</dd>'
                + (f'<dt>{esc(WORDS["private"])}</dt><dd>{esc(fact)}</dd>' if fact else ""))
    tools = record["text_tools"]
    found = {name: tools[name].get("same", 0) + tools[name].get("order", 0) for name in ("pdftotext", "ghostscript")}
    if record.get("redrawn"):
        figs = [p["figs"] for p in record["redrawn"].values() if p["figs"]]
        out = (f'<dt>{esc(WORDS["tools"])}</dt><dd>{esc(WORDS["tools_n"].format(n=record["page_count"], x=found["pdftotext"], g=found["ghostscript"]))}</dd>'
               f'<dt>{esc(WORDS["redrawn"])}</dt><dd>{esc(WORDS["redrawn_n"].format(n=len(figs), k=sum(figs)) if figs else WORDS["redrawn_none"])}</dd>')
        if record.get("code"):
            out += f'<dt>{esc(WORDS["code"])}</dt><dd>{esc(WORDS["code_n"].format(c=record["code"]["code"], o=record["code"]["out"]))}</dd>'
        fact = private_fact(record)
        return out + (f'<dt>{esc(WORDS["private"])}</dt><dd>{esc(fact)}</dd>' if fact else "")
    k, limit = len(record["short_pages"]), record["render"]["short_page"]
    short = WORDS["short_n"].format(n=record["page_count"], k=k, limit=limit) if k else WORDS["short_none"].format(limit=limit)
    out = (f'<dt>{esc(WORDS["tools"])}</dt><dd>{esc(WORDS["tools_n"].format(n=record["page_count"], x=found["pdftotext"], g=found["ghostscript"]))}</dd>'
           f'<dt>{esc(WORDS["short"])}</dt><dd>{esc(short)}</dd>')
    fact = private_fact(record)
    if fact:
        out += f'<dt>{esc(WORDS["private"])}</dt><dd>{esc(fact)}</dd>'
    return out


def private_fact(record: dict) -> str:
    """What was left out of a text-only deck, counted by kind from the markers in its text ("" when nothing was)."""
    texts = [shown_text(record, page) if record.get("plain") else page["text"] for page in record["pages"]]
    c = sum(text.count(REDACTED_MARKS[kind]) for text in texts for kind in ("email", "invite"))
    m = sum(text.count(REDACTED_MARKS["name"]) for text in texts)
    if c and m:
        return WORDS["private_n"].format(c=c, m=m)
    return WORDS["private_c"].format(c=c) if c else WORDS["private_m"].format(m=m) if m else ""


def viewer(deck: dict, record: dict, index: dict, pages: dict, joined: set) -> str:
    key = f"decks/{deck['id']}"
    root = "../../"
    title = WORDS["title"].format(name=deck["name"])
    sessions = session_of_pages(deck, record["page_count"])
    unit = deck.get("unit", UNIT)
    when = record["time"][:16].replace("T", " ")
    classes = ", ".join(deck["dates"]) if deck["dates"] else WORDS["no_class"]
    fixed = record.get("fixed")
    text_only = bool(record.get("text_only"))
    drawn = bool(record.get("redrawn"))
    figs = Figures(record, index, pages, joined, root)
    facts = (f'<dl class="dk-facts"><dt>{esc(WORDS["file"])}</dt><dd><code>{esc(record["file"])}</code></dd>'
             f'<dt>{esc(WORDS["pages"])}</dt><dd>{esc(WORDS["pages_n"].format(n=record["page_count"]))}</dd>'
             f'<dt>{esc(WORDS["time"])}</dt><dd>{esc(when)}</dd>'
             f'<dt>{esc(WORDS["classes"])}</dt><dd>{esc(classes)}</dd>'
             + (f'<dt>{esc(WORDS["fixed"])}</dt><dd>{esc(fixed_fact(fixed["counts"], text_only))}</dd>' if fixed else "")
             + reading_fact(record)
             + (text_facts(record) if text_only else "")
             + "</dl>")
    note = f'<p class="dk-note">{esc(deck["note"])}</p>' if deck.get("note") else ""
    back = f'<p class="dk-back"><a href="{root}index.html#deck-{esc(deck["id"])}">{esc(WORDS["back"])}</a></p>'
    # A deck used as a whole (no sessions) can name the study section that follows it (gen_data.DECK_SECTIONS).
    study = study_attrs(deck.get("study"), pages, joined, root)
    if study:
        back += (f'<p class="dk-back">{esc(WORDS["study"])}: <a {study[0]}>{esc(study[1])}'
                 f'<span class="snav-out">{esc(nav.WORDS["out"])}</span></a></p>')
    n = record["page_count"]
    bar = (f'<div class="dk-bar" id="dk-bar"><div class="wrap dk-bar-in">'
           f'<form class="dk-go" id="dk-go"><label for="dk-n">{esc(WORDS["jump"])}</label>'
           f'<input id="dk-n" type="number" min="1" max="{n}" inputmode="numeric" placeholder="1">'
           f'<button type="submit">{esc(WORDS["go"])}</button></form>'
           f'<div class="dk-find"><label class="sr" for="dk-q">{esc(WORDS["find"])}</label>'
           f'<input id="dk-q" type="search" placeholder="{esc(WORDS["find"])}" autocomplete="off" spellcheck="false">'
           f'<span class="dk-count" id="dk-count" aria-live="polite"></span></div></div>'
           f'<div class="wrap"><ol class="dk-hits" id="dk-hits" hidden></ol></div></div>')
    v = record["render"]["versions"]
    source_line = f'<p>{esc(WORDS["source"].format(file=record["file"], size=f"{record["size"]:,}", time=when, sha=record["sha256"][:16] + "…"))}</p>'
    if text_only:
        slides = "\n".join(text_slide_html(record, p, sessions.get(p["n"]), figs, unit) for p in record["pages"])
        foot = (f'<footer class="dk-foot wrap">{source_line}'
                f'<p>{esc(WORDS["render_read" if record.get("read") else "render_code" if record.get("code") else "render_redrawn" if drawn else "render_text"].format(pdfium=v["pdfium"].split("@")[0], pypdfium2=v["pypdfium2"]))}</p>'
                f'<p>{esc(WORDS["rights_redrawn" if drawn else "rights_text"])}</p></footer>')
    else:
        slides = "\n".join(slide_html(record, p, sessions.get(p["n"]), figs, unit) for p in record["pages"])
        foot = (f'<footer class="dk-foot wrap">{source_line}'
                f'<p>{esc(WORDS["render"].format(pdfium=v["pdfium"].split("@")[0], pypdfium2=v["pypdfium2"], width=record["render"]["width"]))}</p>'
                f'<p>{esc(WORDS["rights"])}</p></footer>')
    words_js = json.dumps({k: WORDS[k] for k in ("found", "none", "page", "expand", "collapse", "unavailable")}, ensure_ascii=False)
    js, plain, extra_css, head_scripts = VIEWER_JS, {}, "", ""
    if drawn:
        for old, new in FIND_REDRAWN:
            if js.count(old) != 1:
                raise SystemExit(f"decks_site.py: VIEWER_JS no longer holds {old.strip()!r} once; update FIND_REDRAWN")
            js = js.replace(old, new)
    if fixed:
        extra_css = FIXED_CSS
        head_scripts = (MATHJAX_DRAWN if drawn else MATHJAX) if any(p["formulas"] for p in fixed["pages"]) else ""
    if fixed and not drawn:
        plain = {f"p{p['n']}": p["plain"] for p, q in zip(fixed["pages"], record["pages"], strict=True)
                 if p["plain"] != q["text"]}
        if plain:
            for old, new in FIND_FIXED:
                if js.count(old) != 1:
                    raise SystemExit(f"decks_site.py: VIEWER_JS no longer holds {old.strip()!r} once; update FIND_FIXED")
                js = js.replace(old, new)
    if record.get("code"):
        js += CODE_LANDING_JS
    js = js.replace("__WORDS__", words_js)
    if plain:
        js = js.replace("__PLAIN__", json.dumps(plain, ensure_ascii=False))
    script = "<script>" + js.replace("</", "<\\/") + "</script>"
    if record.get("formulas"):
        script += "<script>" + TEX_JS.replace("</", "<\\/") + "</script>"
    if figs.has("scene"):
        script += '<script defer src="../figures.js"></script>'
    if figs.has("fig3d"):
        # The import map stands in the head: a browser takes it only in front of the first module.
        head_scripts += fig3d_build().IMPORT_MAP
        script += f'<script type="module" src="{root}{FIG3D_PAGE}/fig3d.js"></script>'
    script += '<script defer src="../../editor.js"></script>'
    # Offer a self-contained exercise even when the slide needs hardware or a prior cell.
    chapter = next((c["number"] for c in index["chapters"] if c["number"] <= 20
                    and any(ref["deck"] == deck["id"] for ref in c["refs"])), None)
    key_for_practice = ("day2" if chapter == 3 else f"ch{chapter}") if chapter else None
    lede = WORDS["lede_redrawn" if drawn else "lede_text" if text_only else "lede"].format(file=record["file"], n=n)
    # A text-only deck says above its pages whether the reader sees the tools' text or the corrected text.
    plain_line = f'<p class="dk-plain">{esc(WORDS["redrawn_line_read" if record.get("read") else "redrawn_line_code" if record.get("code") else "redrawn_line" if drawn else "fixed_line" if fixed else "raw_line"])}</p>' if text_only else ""
    body = (nav.nav_html(key, pages, joined, root, title=title, deck_order=index["decks"]) + nav.fit_script()
            + f'\n<header class="dk-top"><div class="wrap"><p class="dk-eyebrow">{esc(WORDS["eyebrow"])}</p>'
            f'<h1>{esc(deck["name"])}</h1><p class="dk-lede">{esc(lede)}</p>'
            f"{facts}{note}{back}</div></header>\n{bar}\n"
            f'<main class="wrap">{jumps_html(deck, record, pages, joined, root)}{plain_line}{practice_links(deck["id"], figs)}\n'
            f'{practice.starter(key_for_practice)}\n'
            f'<ol class="dk-slides">\n{slides}\n</ol></main>\n'
            f"{foot}\n{script}\n{nav.script(key, pages, joined)}\n")
    styles = (VIEWER_CSS + (TEXT_CSS + (RD_CSS if drawn else "") + (TEXT_FIXED_CSS if fixed else "") if text_only else sprite_classes(record))
              + extra_css)
    head = ('<!doctype html><html lang="ko"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">'
            f"<style>{nav.RESET}</style>{nav.theme_init_script()}<title>{esc(title)}</title>"
            f"<style>{nav.CSS}</style>{nav.ui_link(root)}{FONTS}<style>{styles}</style>"
            f"{head_scripts}</head><body>\n")
    return moved.current(head + body + "</body></html>\n")


def reading_fact(record: dict) -> str:
    """The fact line with a link to every page that has a note on how to read it ("" for a deck without one)."""
    errors = {e["page"] for e in record["fixed"]["slide_errors"]} if record.get("fixed") else set()
    at = sorted(errors | set(NOTES.get(record["id"], {})))
    links = ", ".join(f'<a href="#p{n}">{esc(WORDS["page"].format(n=n))}</a>' for n in at)
    return f'<dt>{esc(WORDS["reading"])}</dt><dd>{links}</dd>' if at else ""


def fixed_fact(counts: dict, text_only: bool = False) -> str:
    """The viewer's fact line on the corrected text (a text-only viewer has no fold 텍스트 보기 to name)."""
    if counts["read"] < counts["pages"]:
        return WORDS["fixed_part"].format(read=counts["read"], pages=counts["fixed"], fixes=counts["fixes"])
    if not counts["fixes"]:
        return WORDS["fixed_none"]
    return WORDS["fixed_n_text" if text_only else "fixed_n"].format(pages=counts["fixed"], fixes=counts["fixes"])


# ------------------------------------------------------------------------------------------------ chapter pages
def session_strips(key: str, root: str, records: dict | None = None, index: dict | None = None) -> dict:
    """{section anchor: [strip HTML]} for the study page `key`: one strip per deck session whose study link points
    into that page, with a thumbnail of every slide of the session (its page range in the course index data).
    A deck used as a whole (no sessions) whose own study link points into the page gets one strip of all its
    slides."""
    records = kept_records() if records is None else records
    index = load_index() if index is None else index
    pages = anchors.load_pages()
    out: dict[str, list] = {}

    def anchor_in_page(study) -> str:
        target = study_target(study, pages)
        return target[1] if target and target[0]["key"] == key else ""

    for deck in index["decks"]:
        record = records.get(deck["id"])
        if not record or record.get("text_only"):  # a text-only deck has no thumbnails, so no strip
            continue
        if not deck["sessions"]:
            anchor = anchor_in_page(deck.get("study"))
            if anchor:
                out.setdefault(anchor, []).append((None, strip_html(deck, record, None, 1, record["page_count"], root)))
            continue
        spans = ranges([s["page"] for s in deck["sessions"]], record["page_count"])
        for s, (a, b) in zip(deck["sessions"], spans, strict=True):
            anchor = anchor_in_page(s.get("study"))
            if not anchor:
                continue
            out.setdefault(anchor, []).append((s["n"], strip_html(deck, record, s["n"], a, b, root)))
    # The page's own deck first: the session whose number is the section's (s16 for session 16), then the others.
    return {anchor: [html_text for _n, html_text in sorted(items, key=lambda x: f"s{x[0]}" != anchor)]
            for anchor, items in out.items()}


def strip_html(deck: dict, record: dict, session: int | None, a: int, b: int, root: str) -> str:
    items = []
    thumbs = {t["file"]: t for t in record["thumbs"]}
    for page in record["pages"][a - 1:b]:
        t = page["thumb"]
        sprite = thumbs[t["sprite"]]
        cols = sprite["cols"]
        rows = -(-(sprite["pages"][1] - sprite["pages"][0] + 1) // cols)
        c, r = t["x"] // t["w"], t["y"] // t["h"]
        label = WORDS["page"].format(n=page["n"])
        shown = shown_text(record, page)
        tip = label + (": " + first_line(shown) if shown else "")
        href = root + viewer_path(deck["id"], page["n"])
        src = root + f"decks/{deck['id']}/{t['sprite']}"
        badge = " data-figure" if "link" not in FIGURES.get(deck["id"], {}).get(str(page["n"]), {"link": ""}) else ""
        items.append(f'<li><a class="sslide-a" href="{esc(href)}" title="{esc(tip)}"><span class="sslide-f"{badge}>'
                     f'<img class="tw{cols} th{rows} tc{c} tr{r}" src="{esc(src)}" alt="{esc(label)}" loading="lazy" '
                     f'decoding="async"></span><span class="sslide-n">{page["n"]}</span></a></li>')
    if session is None:  # the whole deck
        head = WORDS["strip_head_deck"].format(short=deck["short"], pages=page_range(a, b))
    else:
        head = WORDS["strip_head"].format(short=deck["short"], pages=page_range(a, b), n=session)
    first = root + viewer_path(deck["id"], a)
    return (f'<aside class="sslide" aria-label="{esc(WORDS["strip"])}" data-deck="{esc(deck["id"])}" '
            f'data-session="{WHOLE if session is None else session}" data-pages="{a}-{b}"><p class="sslide-h"><a href="{esc(first)}">{esc(head)}</a></p>'
            f'<ol class="sslide-list">{"".join(items)}</ol></aside>')


HEADING = re.compile(r'<h2\b[^>]*\bid="([^"]+)"[^>]*>.*?</h2>', re.DOTALL)
AFTER = re.compile(r'\s*<p class="(?:lede|where|date)"[^>]*>.*?</p>', re.DOTALL)


def insert_strips(text: str, key: str, root: str) -> tuple[str, int]:
    """Put the strips of each session under its heading (after the heading's lede, where and date lines)."""
    strips = session_strips(key, root)
    if not strips:
        return text, 0
    parts, last, count = [], 0, 0
    for m in HEADING.finditer(text):
        if m.group(1) not in strips:
            continue
        end = m.end()
        while True:
            more = AFTER.match(text, end)
            if not more:
                break
            end = more.end()
        parts.append(text[last:end])
        parts.append("\n" + "\n".join(strips[m.group(1)]))
        count += len(strips[m.group(1)])
        last = end
    parts.append(text[last:])
    missing = sorted(set(strips) - set(HEADING.findall(text)))
    if missing:
        raise SystemExit(f"decks_site.py: {key} has no heading for sessions {missing}")
    return "".join(parts), count


LAB_REF = re.compile(r'<span class="lab-deck-ref" data-deck="([^"]+)" data-deck-page="(\d+)">(.*?)</span>', re.DOTALL)


def link_lab_refs(text: str, root: str, records: dict | None = None) -> tuple[str, int]:
    """The lab blocks' slide references become links to the slide in its viewer."""
    records = kept_records() if records is None else records
    count = 0

    def swap(m):
        nonlocal count
        deck, page = m.group(1), int(m.group(2))
        record = records.get(deck)
        if not record or not 1 <= page <= record["page_count"]:
            return m.group(0)
        count += 1
        return (f'<a class="lab-deck-ref" href="{esc(root + viewer_path(deck, page))}" data-deck="{esc(deck)}" '
                f'data-deck-page="{page}">{m.group(3)}</a>')

    return LAB_REF.sub(swap, text), count


# ------------------------------------------------------------------------------------------------ files
def batch_files(name: str, records: dict | None = None) -> dict:
    """{published path: bytes} of one publish batch, from the files in out/ (index.html is the main page). A machine
    without the pictures (HAVE_PICTURES) sends none, so the ones it lacks are not in its batch."""
    records = kept_records() if records is None else records
    paths = []
    for deck_id in BATCHES[name]:
        record = records[deck_id]
        paths.append(f"decks/{deck_id}/index.html")
        paths += [f"decks/{deck_id}/{item['file']}" for item in record["sprites"] + record["thumbs"]]
    paths.append(f"decks/preview-{name}.json")  # the slide lines of the hover previews (preview.py)
    paths += BATCH_EXTRAS.get(name, [])
    if not HAVE_PICTURES:
        paths = [p for p in paths if not p.endswith(".webp") or (OUT / p).exists()]
    return {p: (OUT / p).stat().st_size for p in paths}


def plan() -> None:
    records = load_records()
    for name, ids in BATCHES.items():
        files = batch_files(name, records)
        print(f"batch {name}: {', '.join(ids)}: {len(files)} files, {sum(files.values()):,} bytes"
              + (f" (with {', '.join(BATCH_EXTRAS[name])})" if name in BATCH_EXTRAS else ""))
    every = [f for f in OUT.rglob("*") if f.is_file()]
    print(f"site after all batches: {len(every)} files, {sum(f.stat().st_size for f in every):,} bytes in out/")


def copy_if_changed(src: Path, dest: Path) -> bool:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.stat().st_size == src.stat().st_size and dest.read_bytes() == src.read_bytes():
        return False
    shutil.copyfile(src, dest)
    return True


def search_json(records: dict) -> str | None:
    """out/decks/search.json where a deck has corrected text, or code that was read from pictures: data/search.json with
    the plain form of the corrected text, or the words of the drawings, over that deck's pages, in gen_decks.py's
    spelling; None when no deck has either (then the file is copied byte for byte)."""
    fixed = {rid: r["fixed"] for rid, r in records.items() if r.get("fixed")}
    plain = {rid: r["plain"] for rid, r in records.items() if r.get("plain")}
    if not fixed and not plain:
        return None
    data = json.loads((DATA / "search.json").read_text(encoding="utf-8"))
    for deck in data["decks"]:
        if deck["id"] in fixed:
            deck["pages"] = [p["plain"] for p in fixed[deck["id"]]["pages"]]
        elif deck["id"] in plain:
            deck["pages"] = [plain[deck["id"]][n] for n in sorted(plain[deck["id"]])]
    return json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n"


def main(out: Path = OUT, only: list | None = None) -> None:
    """Write the viewers, sprites, search.json and covers under out/decks. With out=OUT (the site) also remove what
    is no longer produced and rewrite publish_files.json; another folder is a preview of the decks in `only`."""
    import build_site  # SP/site; imported here so that build_site can import this module

    site = out.resolve() == OUT.resolve()
    if only and site:
        raise SystemExit("decks_site.py: --decks writes a preview and needs --out <another folder>")
    index = load_index()
    records = load_records()
    pages = anchors.load_pages()
    joined = {p["key"] for p in pages["pages"] if p.get("joined")} | {pages["site"]["main"]}
    decks = {d["id"]: d for d in index["decks"]}
    missing = [d for d in decks if d not in records]
    if missing:
        raise SystemExit(f"decks_site.py: not rendered: {missing}; run gen_decks.py")
    unknown = sorted(set(only or []) - set(records))
    if unknown:
        raise SystemExit(f"decks_site.py: no such decks: {unknown}")
    wanted = {"search.json", "covers.webp", "figures.js"}
    written = []
    for deck_id, record in records.items():
        if only and deck_id not in only:
            continue
        folder = out / "decks" / deck_id
        html_text = viewer(decks[deck_id], record, index, pages, joined)
        target = folder / "index.html"
        folder.mkdir(parents=True, exist_ok=True)
        if not target.exists() or target.read_text(encoding="utf-8") != html_text:
            target.write_text(html_text, encoding="utf-8", newline="")
            written.append(f"decks/{deck_id}/index.html")
        wanted.add(f"{deck_id}/index.html")
        for item in record["sprites"] + record["thumbs"]:
            wanted.add(f"{deck_id}/{item['file']}")
            if HAVE_PICTURES and copy_if_changed(IMG / deck_id / item["file"], folder / item["file"]):
                written.append(f"decks/{deck_id}/{item['file']}")
    search = search_json(records)
    if search is None:
        if copy_if_changed(DATA / "search.json", out / "decks" / "search.json"):
            written.append("decks/search.json")
    elif not (out / "decks" / "search.json").exists() or (out / "decks" / "search.json").read_text(encoding="utf-8") != search:
        (out / "decks" / "search.json").write_text(search, encoding="utf-8")  # LF becomes CRLF, as gen_decks.py writes it
        written.append("decks/search.json")
    if HAVE_PICTURES and copy_if_changed(IMG / "covers.webp", out / "decks" / "covers.webp"):
        written.append("decks/covers.webp")
    names, done = preview.write_decks(out / "decks", records, index, BATCHES)
    wanted.update(names)
    written += [f"decks/{name}" for name in done]
    removed = []
    for f in sorted((out / "decks").rglob("*")):
        rel = f.relative_to(out / "decks").as_posix()
        if f.is_file() and rel not in wanted:
            f.unlink()
            removed.append(rel)
    for d in sorted((out / "decks").iterdir()):
        if d.is_dir() and not any(d.iterdir()):
            d.rmdir()
    fixed = [rid for rid, r in records.items() if r.get("fixed")]
    note = f"; corrected text: {', '.join(fixed)}" if fixed else ""
    size = sum(f.stat().st_size for f in (out / "decks").rglob("*") if f.is_file())
    count = sum(1 for f in (out / "decks").rglob("*") if f.is_file())
    if not site:
        print(f"preview: {len(only or records)} viewers, {count} files, {size:,} bytes under {(out / 'decks').as_posix()}; "
              f"written {len(written)}, removed {len(removed)}{note}")
        return
    files = build_site.write_publish_map()
    if not HAVE_PICTURES:
        print("decks: no decks/img on this machine: the pictures were not copied; the published site keeps the ones it serves")
    print(f"decks: {len(records)} viewers, {count} files, {size:,} bytes under out/decks; "
          f"written {len(written)}, removed {len(removed)}; publish_files.json lists {len(files)} files{note}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--plan", action="store_true", help="print the publish batches")
    ap.add_argument("--out", help="write a preview under <dir>/decks instead of SP/site/out/decks")
    ap.add_argument("--decks", help="with --out: only these viewers (comma-separated ids)")
    ap.add_argument("--fixed", help="the folder of the corrected text (default SP/decks/fixed)")
    args = ap.parse_args()
    if args.fixed:
        fix_tools.FIXED = Path(args.fixed).resolve()
    if args.plan:
        plan()
    else:
        main(Path(args.out).resolve() if args.out else OUT, args.decks.split(",") if args.decks else None)
