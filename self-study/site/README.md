# 사이트 키트 (site/)

"로봇 수업 자습서"는 수업 색인과 자습 페이지를 artifact 하나에 묶은 사이트입니다. 주소는 색인 artifact의 주소(`R/published.json`의 `index`)이고, 주 페이지가 색인입니다. 다른 페이지는 같은 artifact의 보조 HTML 파일(`<key>/index.html`)이고, 페이지끼리 상대 링크로 오갑니다. 각 페이지의 빌드는 지금처럼 따로 서는 HTML을 만들고, 이 키트가 그것을 사이트 파일로 바꿉니다. 상태와 근거는 `STATE.md`에 있습니다.

## 1·2장, 용어집, 3D 실습과 코드 편집기

`self-study/site`에서 `python3 -m http.server 3000 --directory out`으로 빌드본을 볼 수 있습니다. 수업 자료가 있는 환경에서는 `decks/img/`의 WebP가 교안에 표시됩니다. 그림 파일이 없을 때는 교안에서 추출한 텍스트와 3D 실습, 편집용 코드를 볼 수 있습니다.

- 1·2장과 용어집의 원본은 `robotics/intro/`, `robotics/glossary/`에 있습니다. 첫날 수업 연결을 바꾸면 `robotics/course-index/`에서 `python3 gen_data.py --study-links`와 `python3 build.py`를 실행합니다.
- 교안별 3D 모델과 코드 예제는 `decks/figures.json`과 `decks/examples.json`에 교안 ID와 쪽 번호로 등록합니다. 모델의 파라미터와 초기값은 `decks/interactive/Scenes.jsx`와 `MoreScenes.jsx`에 있습니다.
- `self-study/`에서 `pnpm install --frozen-lockfile`, `pnpm build`를 실행하면 `site/out/decks/figures.js`, `site/out/editor.js`, `site/out/python_worker.js`, `site/out/ui.css`가 생성됩니다(`decks/interactive/README.md`, `site/ui/README.md`). 실습 코드는 브라우저 탭에서 편집합니다. 새로고침하기 전에 수정본을 복사해 두세요. 기존 3장 로컬 실행판은 `robotics/day2/page/`에서 Pyodide 파일을 준비하고 `python3 serve.py --no-browser --port 3000`으로 실행합니다.
- 전체 빌드에는 `decks/README.md`의 교안 이미지와 `robotics/lab/README.md`의 MuJoCo 파일이 필요합니다. `decks/`에서 `python3 decks_site.py`를 실행한 다음 아래 사이트 빌드를 실행합니다. `decks/test_decks.py`는 `ROBOTICS_DOCS` 환경 변수로 교안 PDF 폴더를 지정할 수 있습니다. `site/publish_files.json`의 `from` 경로는 `site/` 기준입니다.

위 절은 Codex가 2026-12-13에 쓴 것입니다. 2026-12-15에 이 브랜치와 합치면서(`SP/codex/MERGE.md`) 아래가 더해졌습니다.

- 이 PC에서는 `python3` 대신 아래 "명령" 절의 `$PY`를 씁니다.
- `pages.json`의 순서가 막대의 이전, 다음 단추가 따르는 읽는 순서입니다. 같은 묶음의 페이지는 붙여 두고, 새 페이지는 제 묶음 안에 넣습니다. `test_site.py`가 묶음이 흩어지지 않았는지와 모든 막대의 이전, 다음, 위로를 봅니다.
- 슬라이드 줄의 3D 표지는 축소판 그림 아래, 쪽 번호 줄의 오른쪽 끝에 둡니다. `check_site.js`가 축소판을 교안 그림과 화소로 견주므로 그림 위에 무엇을 겹치면 그 검사가 실패합니다(`SP/decks/decks_site.py`의 `STRIP_CSS` 끝).
- 묶음 파일 `out/decks/figures.js`, `out/editor.js`, `out/python_worker.js`는 `SP/decks/interactive`의 빌드 결과입니다. `pnpm-lock.yaml`대로 `pnpm install --frozen-lockfile`을 한 뒤 `pnpm build`가 같은 바이트를 냅니다(2026-12-22에 Linux에서 확인, `figures.js` 1,254,606바이트와 `editor.js` 700,273바이트). 그림 묶음은 three 0.182.0을 묶어 쓰고, 13장의 3차원 보기(`SP/fig3d`)는 같은 판을 CDN에서 받습니다. 한 페이지에 둘이 함께 있지는 않습니다. 교안 `path`의 보기는 13장의 것만 부릅니다(`SP/decks/README.md`의 "움직이는 그림과 코드 예제").
- 편집기는 `pre.src`, `pre[data-lang]`, `figure.code`의 `pre`, 3장 로컬 실행판의 `textarea.src-edit`에 붙습니다. 출력 블록(`.snip [data-lang=text]`, `.out` 등)은 건너뜁니다. 그림 풀이와 시험 대비 자료의 Python 예제도 편집하고 실행할 수 있습니다.
- `build_site.py`는 1~20장에 `practice.py`의 첫 실습을 붙입니다. 주소 끝에 `#python-practice`를 붙이면 실습이 펼쳐집니다. 실행은 단추를 눌러 시작합니다. 정적 사이트는 jsDelivr에서 Pyodide를 받으므로 인터넷 연결이 필요합니다. 포털은 `app_tools/prepare.py`에서 검증한 파일을 사용합니다.
- `self-study/`에서 `python -B robotics/course-index/test_index.py`와 `python -B site/test_practice.py`로 20개 장의 링크, 실습 코드와 예시 출력을 확인합니다.

## 파일

| 파일 | 하는 일 |
| --- | --- |
| `pages.json` | 페이지마다 키, 제목, 짧은 이름, 원래 주소, 빌드 파일(`source`), 보조 파일 목록(`assets`), 사이트 경로, 묶음, 합류 여부(`joined`), 영어 낱말, 한 줄 설명. `separate`는 따로 남는 페이지(사다리), `link_only`는 링크만 거는 페이지입니다(2026-12-02부터 없음). 따로 서는 artifact가 없는 페이지(`ch8`, `ch9`, `ch10`, `team`, `detgrad`, `symbols`, `rank`)는 `url`에 사이트의 딥 링크(`<색인 주소>#<key>`)를 적습니다. `families`는 서로 이어 읽는 페이지의 묶음입니다(아래 "묶음 상자"). 원본을 고치지 않고 넣는 페이지가 쓰는 키 넷은 아래 "원본 그대로 넣는 페이지"에 있습니다. `hide_from`은 이 페이지를 보이지 않을 페이지의 키 목록입니다(2026-12-22부터: 사다리의 막대와 단추와 스크립트에는 정답 풀이 `solutions`가 나오지 않습니다). `public_copy`는 학습자만 여는 페이지(사다리)의 누구나 쓰는 판으로 가는 링크입니다. |
| `nav.py` | 내비게이션 막대, 함께 보기 상자, 주 페이지의 페이지 목록, 묶음 상자, 안내 상자, 막대 지킴 스크립트, 테마 전달, 합류 스크립트, 딥 링크(deep link). 2026-12-15부터 막대에 이전, 위로, 다음 단추(`_page_controls()`: 페이지는 `pages.json`의 순서, 슬라이드 보기는 수업 색인의 교안 순서, 위로는 주 페이지의 `#site-pages`나 `#deck-<id>`)와 맨 위로 단추가 있고, 단원 링크(`a.snav-anchor`)의 스타일도 여기 있습니다. 학습자가 읽는 낱말은 맨 위 `WORDS` 표에 있습니다. |
| `mdpage.py` | 학습자가 대화에서 저장한 Markdown 보고서를 linalg 페이지의 모양으로 바꾸는 변환기입니다. `SP/detgrad/build.py`, `SP/symbols/build.py`, `SP/rank/build.py`가 씁니다. `render(quote=...)`는 인용 블록을 그림 상자와 함께 보기 상자로 바꿉니다(`rank`). 다루지 못하는 꼴을 만나면 줄 번호와 함께 멈추고, 빌드는 고칠 곳을 `FIXES`에 적습니다. |
| `ui/` | 단추, 메뉴, 입력 칸, 접이식 줄의 모양(2026-12-23부터). Tailwind CSS로 쓴 `ui/ui.css`를 묶은 `out/ui.css` 하나를 모든 페이지와 교안 보기가 링크합니다(`nav.ui_link()`). 제 디자인을 지키는 페이지는 `pages.json`에 `"ui": "bar"`라고 적습니다. 자세한 것은 `ui/README.md`에 있습니다. |
| `anchors.py` | 모든 페이지의 절 앵커(id, 제목, 수준)를 `anchors.json`에 적습니다. 다른 스크립트가 쓰는 HTML 훑기 도우미도 여기 있습니다. `link_units()`(2026-12-15부터)는 id가 있는 단원의 제목 뒤에 그 단원으로 가는 링크(`#`)를 답니다. `build_site.py`가 다른 것을 다 끼운 뒤에 부릅니다. |
| `links.json`, `see_also.py` | 서로 다른 페이지의 절 사이를 잇는 "다른 페이지에서 함께 보기" 목록과 그 점검, 끼워 넣기. |
| `kb_refs.py` | 우리 절 끝의 「바깥 참고: HB Robotics Knowledge Base」 상자. 데이터는 `SP/hbkb/links.json`이고, 점검과 끼워 넣기와 상자의 스타일(`CSS`)과 학습자가 읽는 낱말(`WORDS`)이 여기 있습니다. 아래 "바깥 참고 상자" 절을 봅니다. |
| `rebuild_all.py` | 사이트에 들어오는 모든 페이지의 빌드를 나란히 다시 돌리고, 원본이 바뀌었는데 다시 만들지 않은 파일의 이름을 알려 줍니다(2026-12-22부터, 12초쯤). 판 46의 첫 화면에 `licenses.txt`로 가는 줄이 빠진 까닭이 이것이었습니다. 실습 페이지(`exercise/page/build.py`)와 사다리의 데이터는 PC에서만 만들 수 있어서 빼 두었습니다. |
| `build_site.py` | 주 페이지(늘)와 이름 준 페이지를 `out/`에 만들고, `out/site.json`과 `publish_files.json`을 씁니다. 2026-12-15부터 미리 보기 파일(`out/preview.js`, `out/outside.json`, 페이지의 데이터 `out/preview.json`과 `out/preview-<이름>.json`)도 씁니다. |
| `preview.py`, `preview.js` | 링크와 그림의 미리 보기(2026-12-15부터). `preview.py`는 공통 스크립트에 붙는 시작 코드, 학습자가 읽는 낱말(`WORDS`), 페이지와 바깥 주소와 교안의 미리 보기 데이터를 만듭니다. `preview.js`는 브라우저에서 도는 모듈이고, 낱말을 넣어 `out/preview.js`로 나갑니다. 아래 "미리 보기" 절을 봅니다. |
| `moved.py` | 우리 원본이 쓰인 뒤에 옮겨 간 바깥 주소의 표(2026-12-22부터). 원본에는 읽을 때의 주소를 그대로 두고, `build_site.py`, `decks_site.py`, `preview.py`가 페이지를 쓸 때 지금 열리는 주소로 바꿉니다. 교재 저장소 `playideas/python-book`은 `Kwangseok-Won/python-book`이 됩니다. |
| `leaks.py` | 낯선 독자가 읽어도 되는지 보는 점검(2026-12-22부터, 학습자가 모든 자료를 공개하기로 한 날). PC의 폴더, 강의실 서버와 내 컴퓨터의 서버 주소, 공유하지 말라는 문장, 전자우편 주소, 비밀 값, 전화번호, 대화와 초대의 링크, 메신저의 파일 이름, 비공개 저장소, 이 사이트를 만든 실행의 이름, 사람의 이름(SHA-256으로만 압니다)을 찾습니다. zip 안의 글도 봅니다(`find_in_zip()`). `test_site.py`(검사 13)는 `out/`에, `build_pages.py`는 공개본에 씁니다. |
| `licenses.txt` | 사이트에 든 공개 소프트웨어(코드 편집기, 3차원 그림, MuJoCo, 실험실의 글꼴)의 저작권 표시와 라이선스(2026-12-22부터). 손으로 고치지 않습니다. `SP/decks/interactive/tools/licenses.mjs`가 묶음에 실제로 든 패키지에서 만들고, `build_site.py`가 `out/licenses.txt`로 옮깁니다. |
| `build_pages.py`, `public.json`, `public_zip.py` | GitHub Pages에 올릴 공개본(2026-12-22부터). `out/`을 읽기만 해서 다른 폴더에 만듭니다. `public.json`에서 페이지와 교안을 한 줄씩 넣고 뺍니다. claude.ai에서 따로 사는 사다리는 여기서 사이트의 한 페이지가 됩니다(`guide_page()`: `SP/guide`의 틀과 데이터로 만들고, 진도는 읽는 사람의 브라우저에만 남습니다). artifact 주소, `leaks.py`가 찾는 것, 깨진 링크가 남으면 멈춥니다. `public_zip.py`는 실험실 zip의 공개판을 만듭니다. 쓰는 법은 각 파일의 머리에 있습니다. |
| `test_preview.js` | `preview.js`의 순수한 부분(링크의 종류, 글 자르기, 차시 찾기, 축소판 자리, 그림 크기)을 Node로 보는 검사. 마지막 줄이 `ALL CHECKS PASSED`입니다. |
| `check_preview/` | 미리 보기의 브라우저 검사(2026-12-22부터 저장소에 둠). Playwright로 `out/`을 띄웁니다. `links.js`는 모든 페이지와 보기의 링크와 그림을 빠짐없이 모듈에 물어 몇 개에 미리 보기가 있고 나머지는 왜 없는지 셉니다. `domcheck.js`는 페이지 데이터(`preview*.json`)의 제목, 글, 코드를 브라우저가 읽은 페이지와 견줍니다. `hover.js`는 종류마다 링크와 그림을 골라 포인터를 올려 자리와 내용을 봅니다. `behave.js`와 `engines.js`는 언제 뜨고 사라지는지 봅니다(키보드, 터치, 스크롤, 글 고르기, 느리거나 끊긴 네트워크, 확대). `engines.js`는 `ENGINE=firefox`나 `ENGINE=webkit`으로 다른 브라우저 엔진에서도 돕니다. `edges.js`와 `room.js`는 창의 가장자리와 작은 창, `stress.js`와 `walk.js`는 마구 움직이는 독자, `realmouse.js`는 다른 출처의 frame 안에서 진짜 마우스 사건(Xvfb와 xdotool 필요)을 봅니다. `NODE_PATH`에 Playwright가 있어야 하고, `BROWSER_EXE`로 브라우저를, `OUT`으로 다른 `out/`(슬라이드 그림이 든 사본)을, `PORT`로 포트를 줄 수 있습니다. 예: `node check_preview/hover.js <빈 스크래치 폴더> --pages=ch5,ch13`. |
| `test_site.py` | 정적 검사. 실험실 블록의 파일 이름 링크(`#code-<파일>`)가 코드 블록에 닿는지, 그 페이지에 접힌 코드 블록을 펴는 스크립트가 있는지도 봅니다. 바깥 참고 상자와, 모든 페이지와 슬라이드 보기의 막대에 `hbkb`가 있는지도 봅니다(검사 11). 미리 보기의 시작 코드와 데이터 파일도 봅니다(검사 12). 모든 페이지가 `ui.css`를 한 번 링크하는지도 봅니다(검사 14). 모든 파일이 낯선 독자에게 맞는지도 봅니다(검사 13, `leaks.py`. 옮겨 간 주소가 남지 않았는지도, `moved.py`). 마지막 줄이 `ALL CHECKS PASSED`입니다. |
| `measure_toc.js`, `measure_land.js` | 누른 링크가 절의 제자리에 서는지 headless Edge로 재는 스크립트. `measure_toc.js`는 같은 페이지의 목차 링크(판 41), `measure_land.js`는 다른 페이지에서 절로 오는 링크와 `#앵커`를 붙인 새 열기(판 44, `--slow`는 느린 네트워크 흉내)를 잽니다. 마지막 줄이 `clicks <n>, misses <m>`, `landings <n>, misses <m>, missing <k>`입니다. `measure_land.js`는 어긋난 것이나 재지 못한 것(링크가 없거나 페이지가 오지 않음)이 있으면 종료 코드 1로 끝납니다. 둘이 재는 코드는 `nav.py`의 공통 스크립트입니다. |
| `check_site.js` | `out/`의 사본을 http로 띄워 headless Edge로 보는 검사. 1280px와 400px, 밝은 테마와 어두운 테마에서 콘솔 오류, 가로 스크롤, 내비게이션, 수식(MathJax), 그림, 데모(`figure.demo`)와 페이지 위젯(`ACTIONS` 표)을 보고, 함께 보기의 링크를 하나씩 눌러 보고, 페이지 목록의 링크는 첫 페이지에서 한 번 눌러 봅니다(2026-12-23부터. 다른 페이지는 목록이 같은지만 봅니다). 슬라이드 보기 몇 개(`--decks=id,id`)와, 이름 준 장 페이지의 슬라이드 줄과 슬라이드 링크도 봅니다. 줄의 수와 제목과 쪽 범위는 수업 색인 데이터와, 축소판은 교안 기록과 스프라이트 칸과 견주고, 링크를 눌러 슬라이드 보기가 그 쪽에서 멈추는지 확인합니다. 실험실 블록의 파일 이름 링크는 모두 눌러, 접혀 있던 코드 블록이 펴지는지 봅니다. 마지막 줄이 `ALL CHECKS PASSED`입니다. |
| `out/` | 사이트 파일. `index.html`(주 페이지, 게시 뼈대 없음), `<key>/index.html`, 페이지의 그림, `lab/`(실험실 파일, 사이트에 한 번), `site.json`. |

## 명령

`SP/site`에서 실행합니다. `PY=C:/opt/sesac/machine-learning/.venv/Scripts/python.exe`이고, `PYTHONDONTWRITEBYTECODE=1`을 붙입니다.

```bash
$PY -X utf8 rebuild_all.py             # 게시 전에 먼저: 모든 페이지를 다시 만듦. 마지막 줄이 OK면 낡은 파일이 없음
$PY -X utf8 anchors.py                 # anchors.json (--outline이면 목차도 출력)
$PY -X utf8 see_also.py                # links.json 점검, 마지막 줄이 OK
$PY -X utf8 build_site.py [key ...]    # 주 페이지와 이름 준 페이지(없으면 합류한 페이지 모두)
$PY -X utf8 test_site.py               # 마지막 줄이 ALL CHECKS PASSED
node test_preview.js                   # 미리 보기 모듈의 순수한 부분, 마지막 줄이 ALL CHECKS PASSED
node check_site.js <빈 스크래치 폴더> [key ...]   # 마지막 줄이 ALL CHECKS PASSED, 스크린숏과 report.json
node check_site.js <빈 스크래치 폴더> ch6 --decks=urdf,urdf28 --strips=sample   # 슬라이드 보기를 고르고, 슬라이드 링크는 줄 하나만 누름
node check_site.js <빈 스크래치 폴더> ch6 --strips=sample --jobs=4   # 화면 넷, 링크, 나머지를 일곱 부분으로 나누어 네 개씩 함께 돌림. 결과는 한데 모아 끝에 나옴
```

장 페이지 둘의 슬라이드 줄을 모두 검사하면 20분쯤 걸립니다. `--strips=sample`은 줄과 축소판의 정적 검사는 그대로 하고, 누르는 링크만 페이지마다 줄 하나와 실험실 링크 하나로 줄입니다.

```bash
# out/에서. 다른 페이지에서 절로 오는 링크: "<출발 페이지>><페이지>#<앵커>", 출발 페이지가 -이면 바로 엽니다
# 페이지는 경로(ch5/index.html)나 키(ch5, decks/est)로 씁니다
node ../measure_land.js . <결과.json> --links="ch5>hbkb#m-ch5,->midterm5#q297" --slow
```

## 절로 가는 링크의 착지

공통 스크립트(`nav.py`)가 두 가지를 맡습니다.

- 같은 페이지의 절로 가는 링크(목차 등): 부드러운 스크롤이 멈출 때마다 절의 자리를 보고, 모자라면 다시 갑니다(판 41).
- 주소에 `#앵커`를 달고 열린 페이지(다른 페이지의 링크, 새로 열기): 착지가 끝날 때까지 페이지의 부드러운 스크롤을 끕니다. 그리고 스크롤이 멈출 때마다 절의 자리를 보고 제자리가 아니면 다시 갑니다(판 44). 휠, 터치, 포인터, 마우스, 키 입력이 있거나, 주소가 다른 절을 가리키거나, 문서와 글꼴과 수식을 다 받은 뒤 1.5초 동안 제자리에 있었거나, 15초가 지나면 끝납니다. 페이지가 움직였는데 절의 위치와 문서 높이와 창 크기가 하나도 바뀌지 않았고 절이 제자리에 있지 않을 때도 끝납니다. 스크롤 앵커링은 무엇인가의 크기가 바뀔 때만 페이지를 움직이므로, 그런 이동은 독자나 스크립트(찾기, 보조 기술)의 것입니다. 이 판정은 프레임마다 합니다. 뒤로 가기, 앞으로 가기, 새로 고침은 브라우저가 되돌린 자리를 그대로 둡니다.

장 페이지의 스크립트(`R/<장>/page/page.js`)도 문서를 읽은 뒤와 수식을 다 그린 뒤 주소의 절로 한 번씩 더 뜁니다(`again()`). 판 44부터 이 이동은 독자의 첫 입력 뒤나 주소가 바뀐 뒤에는 하지 않습니다. 그러지 않으면 읽기 시작한 독자를 끌어당기고, 그동안 누른 목차의 따라가기를 끊습니다.

판 43까지는 브라우저가 문서를 읽은 뒤 절로 가는 첫 이동이 부드러운 스크롤이었습니다. 그 사이에 보정 코드가 한 번에 건너뛰어도 애니메이션이 이어져서 절을 지나쳤습니다(2026-12-10 뷰어에서 5장에서 `hbkb#m-ch5`로 가는 링크가 한두 화면 아래에 섰습니다).

## 페이지 목록 (2026-12-22, codex-1214의 site:join 뒤)

표의 순서가 `pages.json`의 순서이고, 막대의 이전, 다음 단추가 이 순서를 따릅니다.

| 묶음 | 키 (사이트 경로 `<key>/index.html`) | 빌드 |
| --- | --- | --- |
| 색인 | `index` (주 페이지 `index.html`) | `R/course-index` |
| 장별 자습 | `ch1`, `ch2`, `day2`, `ch4`, `ch5`, `ch6`, `ch7`, `ch8`, `ch9`, `ch10`, `depth`, `ch11`, `ch12`, `ch13`, `ch14`, `dwa`, `ch15`, `cone`, `ch16`, `ch17`, `ch18`, `ch19`, `ch20` | `R/<장>/page`. 14~20장의 본문은 `SP/roadmap/build.py`가 만듭니다. `ch1`과 `ch2`(2026-12-15 합류, Codex가 쓴 1장과 2장)는 `R/intro`의 `ch1.html`, `ch2.html`(빌드 없음, 보조 파일 `study.css`)입니다. `depth`(10.6절 깊이 모호성 그림 풀이)만 `SP/depth`(원본 그대로, 빌드 없음). `ch13`은 문서 한 벌이고, 머리의 import map과 보조 파일(`img/`, `data/`, `fig3d.js`)로 3차원 보기를 엽니다. `dwa`(14.5절 동적 창(DWA) 그림 풀이, 2026-12-10 합류)는 `SP/dwa`의 `build.py`가 만든 문서 한 벌 `dwa.html`이고, 3차원 보기 하나를 페이지 안의 모듈 스크립트와 머리의 import map으로 엽니다. `cone`(15.2절 마찰 원뿔 그림 풀이, 2026-12-23 합류)도 같은 꼴로 `SP/cone`의 `build.py`가 만든 `cone.html`입니다. 3차원 보기 둘 말고, 누르면 여는 부분이 둘 있습니다. 3절의 Rapier 비탈은 CDN에서, 4절의 MuJoCo 시험대는 사이트의 `lab/mujoco.js`와 `lab/mujoco.wasm`에서 읽습니다 |
| 장별 자습 | `ch21`~`ch24`, `slamdeep` | `R/practice/build.py`로 교안의 차시별 본문을 만듭니다. |
| 팀프로젝트 | `team` | `R/team/page` |
| 참고 자료 | `parts` | `R/practice/build.py`로 로봇 구성을 정리합니다. |
| 참고 자료 | `glossary`, `wiki`, `materials`, `hbkb` | `R/glossary`, `R/wiki`, `R/materials`, `SP/hbkb/page` (`glossary`는 Codex가 쓴 용어집 `R/glossary/glossary.html`, 빌드 없음, 2026-12-15 합류. `hbkb`는 문서 한 벌 `SP/hbkb/out/hbkb.html`. HB Robotics Knowledge Base를 용어 기준과 읽기 지도로 쓰는 페이지, 2026-12-10 합류) |
| 수학 기초 | `detgrad`, `symbols`, `linalg`, `rank` | `SP/detgrad`, `SP/symbols`, `SP/rank` (셋 다 `mdpage.py`), `SP/linalg` (게시본 그대로) |
| 연습 | `pyreview` | `R/practice/build.py`로 파이썬과 Git을 복습합니다. |
| 연습 | `guide` (따로 있는 artifact), `trainer`, `notebooks`, `notebooks1`~`notebooks5`, `solutions` | `SP/guide`, `SP/trainer`, `SP/exercise/page` (`notebooks`는 노트북 47개를 셀과 출력 그대로 보이고 브라우저의 Pyodide로 돌리는 페이지 여섯, 2026-12-22 합류. 그림은 `notebooks2/nb-img/`), `SP/guide` (`solutions`는 사다리의 정답 풀이, 2026-12-22 합류. 사다리에서는 이름도 링크도 보이지 않습니다) |
| 시험 대비 | `midterm`, `midterm1`~`midterm5`, `exercise`, `exercise1`~`exercise3` | `SP/midterm/out`, `SP/exercise/page/out` (둘 다 문서 한 벌) |
| 함께 쓰는 것 | `labcopy` (강의 코드 실험실 사본, 2026-12-02 합류) | `SP/labcopy` (원본 그대로, 빌드 없음) |

슬라이드 보기 71개(`decks/<id>/index.html`)는 `pages.json`에 없고 `SP/decks/decks_site.py`가 만듭니다. 교안에서 본문으로 가는 링크는 `R/course-index/gen_data.py`에서 정합니다.

## 한 판의 파일 수

사이트의 한 판은 파일 511개와 256MB까지입니다(`SP/decks/decks_site.py`의 `LIMITS`, `test_decks.py`의 검사 7). 파일 수는 `site/out/`에서 셉니다. GitHub Pages용 공개판은 `build_pages.py`가 별도로 검사합니다. 페이지를 추가할 때는 `preview.py`의 `data_path()`와 `preview.js`의 `dataFile()`이 같은 JSON을 고르는지 확인합니다. 20~24장은 `preview-ch2.json`을 함께 씁니다. SLAM 심화와 로봇 구성, 파이썬 복습은 `preview-etc.json`을 함께 씁니다.

## 묶음 상자

`pages.json`의 `families`에 적은 페이지들은 서로 이어 읽는 글입니다. 지금은 "수학 기초 보고서 세 편"(`detgrad`, `symbols`, `linalg`, `rank`) 하나입니다. 셋째 보고서는 그림 페이지(`linalg`)와 본문 페이지(`rank`) 둘입니다. `build_site.py`가 그 페이지마다 첫 `</header>` 바로 뒤에 묶음 상자(`aside.sfam`)를 넣습니다. 상자는 묶음의 페이지를 차례대로 보이고 지금 페이지에 표시를 하며, 페이지마다 다른 한 줄(`notes`)을 덧붙일 수 있습니다. 페이지 원본에는 상자가 없습니다. 묶음에 든 페이지에 `</header>`가 없으면 빌드가 멈춥니다. `test_site.py`가 상자의 수, 순서, 지금 페이지 표시, 문구의 원칙을 봅니다.

## 바깥 참고 상자 (2026-12-10부터)

HB Robotics Knowledge Base(https://wimblerobotics.github.io/, 영어로 쓴 ROS 2 글 모음, 라이선스 없음)는 사이트의 용어 기준이자 참고 자료입니다(실행 `hbkb`, `SP/hbkb/README.md`). 장 페이지와 팀프로젝트 페이지의 절 끝에 그 글로 가는 상자 「바깥 참고: HB Robotics Knowledge Base」가 놓입니다. 함께 보기 상자와 다른 상자입니다.

- **데이터:** `SP/hbkb/links.json`의 `links`입니다. 링크마다 `from`(`<key>#<앵커>`, 우리 절), `kb`(KB 쪽의 경로), `url`(`https://wimblerobotics.github.io/` 뒤에 `kb`), `text`(KB가 적은 쪽 제목 그대로), `why`(거기서 무엇을 얻는지 우리 말로 쓴 한두 문장), `note`(KB의 환경이 수업과 다른 점, 없으면 빈 문자열)가 있습니다. 2026-12-10에 링크 97개, 상자 56개, 페이지 12개였고, 같은 날 dwa의 site:join이 `dwa`의 상자 셋(링크 셋)을 더해 링크 100개, 상자 59개, 페이지 13개였습니다. 2026-12-22에 codex-1214의 site:join이 `ch1`, `ch2`, `ch13`, `ch11`의 링크 13개를 더해 링크 113개, 상자 67개, 페이지 15개입니다. 이 데이터는 `SP/hbkb/tools/build_links.py`가 씁니다.
- **끼워 넣기:** `build_site.py`가 `see_also.insert` 다음에 `kb_refs.insert`를 부릅니다. 상자는 출발 절마다 하나이고 그 절의 끝에 놓이며, 같은 절에 함께 보기 상자가 있으면 그 뒤에 옵니다. KB 링크는 모두 새 탭(`target="_blank" rel="noopener"`)으로 열리고, 상자 끝 줄은 KB가 바깥의 영어 글이라는 것과 `hbkb` 페이지의 그 장 읽기 지도(`#m-<key>`)로 가는 링크입니다. 페이지 원본에는 상자가 없습니다.
- **점검:** `kb_refs.check`(빌드할 때와 `test_site.py` 검사 11)는 출발 페이지가 사이트에 들어왔는지, 앵커가 페이지 원본에 있는지, `kb`가 `SP/hbkb/kb_pages.json`(커밋된 KB 쪽 목록)에 있고 `url`과 `text`가 그 기록과 같은지, 같은 짝이 두 번 없는지, 글이 문구 규칙(`see_also.copy_problems`, `why`와 `note`는 합니다체 문장)을 지키는지 봅니다. 키트는 git이 무시하는 KB 사본 `SP/hbkb/web`을 읽지 않습니다. `test_site.py`는 사이트 파일에서 상자의 수가 페이지마다 `links.json`의 출발 절 수와 같은지, 상자가 앵커 뒤에 있는지, 링크의 순서와 주소도 봅니다.
- **링크를 더하는 법:** 우리 절과 KB 글을 둘 다 끝까지 읽고 고릅니다. KB 글을 옮기거나 문단을 번역하지 않고, `why`는 우리 말의 요약으로 씁니다. 한국어 용어는 `SP/hbkb/terms.json`의 기준을 따릅니다. `SP/hbkb/tools/build_links.py`의 `LINKS`에 줄을 더하고(장별 읽기 지도는 `CHAPTERS`, 새 페이지는 `PAGE_ORDER`와 `SP/hbkb/work/our_sections.tsv`의 절 줄도), 같은 `made` 값으로 그 스크립트를 다시 돌려 `links.json`과 `links.md`를 쓴 뒤 `python kb_refs.py`(마지막 줄이 OK), `SP/hbkb/page`의 `build.py`와 `test_page.py`(읽기 지도의 상자 수가 바뀝니다), `build_site.py <그 페이지> hbkb`, `test_site.py`를 돌립니다.

## 미리 보기 (2026-12-15부터)

링크나 그림 위에 포인터를 잠시 두면 작은 상자가 그 대상을 미리 보여 줍니다(미리 보기, preview). 학습자의 말(2026-12-14)은 "하이퍼링크 또는 <Image />에 onmouseover 를 하면 적절히 preview하는 기능도 넣을 것"입니다. 상자의 자리는 Floating UI가 정합니다.

- **무엇을 보이나:**
  - 사이트의 다른 페이지로 가는 링크: 페이지 제목과 `pages.json`의 한 줄 설명.
  - 절로 가는 링크(같은 페이지나 다른 페이지): 다른 페이지면 그 페이지의 제목, 절 제목, 첫 문장들(데이터는 360자, 화면은 220자까지, 문장 단위로 자름), 절에 그림이 있으면 첫 그림을 작게(높이 120px까지). 그림으로 가는 링크(13장의 그림 쌍)는 그 그림을 더 크게(220px까지) 설명 글과 함께 보입니다.
  - 코드가 알맹이인 대상(실행 결과를 묻는 예상문제, 실습 저장소의 스크립트와 테스트, 노트북의 셀): 코드의 첫 여덟 줄. 빈 줄은 빼고, 긴 줄은 상자 끝에서 줄입니다. 접힌 풀이의 코드와 출력은 보이지 않습니다. 셀은 번호와 노트북의 이름을 제목으로 씁니다.
  - 이름만으로는 내용을 알 수 없는 대상은 링크 글이 그 이름과 같아도 보입니다. 용어(`glossary`와 `hbkb`의 용어 줄)는 뜻을, 번호로만 부르는 예상문제("115번")는 문제를 보입니다. 데이터에 `d` 표시가 있습니다.
  - 예상문제의 장: 문항 번호와 원고, 이어지는 자습서, 문제들. 수업일(주 페이지의 `#d-12-11`): 날짜와 차시. 실험실 예제: 절 번호와 이름, 파일, 실행 결과.
  - 슬라이드로 가는 링크(`decks/<id>/index.html#p<N>`): 그림이 있는 교안이면 축소판, 교안 이름과 쪽 번호, 그 쪽이 든 차시, 그 쪽 글의 첫 네 줄(숫자뿐인 줄과 이미 보인 차시 제목은 뺌). 고친 글이 있는 교안(`est`, `path2`)은 고친 글을 씁니다. 슬라이드 줄의 축소판, 주 페이지의 슬라이드 찾기 결과, 보기의 찾기 결과도 이 꼴입니다.
  - 교안으로 가는 링크(보기 페이지, 주 페이지의 `#deck-<id>`): 첫 쪽의 축소판, 교안 이름, 쪽 수, 수업 날짜.
  - 바깥 주소: 호스트와 경로. 우리 기록이 있으면 제목과 한 줄 요약도 보입니다. 기록은 다섯 곳에서 옵니다. `hbkb` 페이지의 KB 목록, 출처 파일 넷(`R/ch11`, `R/ch13`, `R/team`, `SP/dwa`의 `sources.md`), 페이지의 자료 표(첫 칸이 "자료"이고 "무엇에 좋은가" 같은 칸이 있는 표: `detgrad`, `symbols`, `ch7`), 시험 대비 개요의 원고 표(권과 장마다 제목), 사이트 밖에 남은 페이지(사다리)의 `pages.json` 설명입니다. 링크 곁(같은 표 줄, 목록 항목, 문단)에 이미 적힌 제목과 요약은 되풀이하지 않습니다. 표의 한 줄에 자료가 여럿이면 그 줄의 설명은 하나하나의 요약이 못 됩니다. 그래서 "자료 4개를 묶은 설명"이라고 앞에 적습니다.
  - 제 크기보다 작게 보이는 그림: 같은 그림을 크게, 캡션과 함께. 1.25배 넘게 커질 자리가 없으면 보이지 않습니다. 그래서 400px 화면에서는 거의 나오지 않습니다.
- **미리 보기가 없는 곳:** 막대와 그 페이지 목록, 목차(`nav`, `wiki`와 `materials`의 `.shelf`, `linalg`의 `ol.map`), 단원 `#` 링크, 묶음 상자, 교안 카드, 보기의 슬라이드 그림과 차시 목록과 실습 목록, 단추와 그림 및 위젯의 조작부. 링크 글이 이미 대상의 제목인 링크(절 제목이나 짧은 이름, 페이지 이름, 교안 이름. 용어와 문항 번호는 위처럼 보임)와, 보기 안에서 제 교안으로 가는 링크도 없습니다. 코드 블록으로 가는 링크(`#code-...`)는 접힌 코드를 펴는 단추이므로 없습니다. 더할 것이 없는 바깥 주소(링크 글이 주소 그대로)도 없습니다. 페이지가 스크립트로 채우는 빈 상자(위젯, 데모)로 가는 링크도 보일 글이 없어 뜨지 않습니다.
- **움직임:** 포인터가 링크 위에서 300ms 쉬면 보이고, 떠나거나 Esc를 누르거나 링크를 누르면 사라집니다. 포인터가 움직여서 온 링크만 셉니다. 스크롤이나 새 페이지가 멈춰 있는 포인터 밑에 링크를 가져다 놓아도 뜨지 않습니다. 단추를 누른 채 움직일 때(글을 고르거나 슬라이더를 끌 때)도 뜨지 않습니다. 스크롤은 링크가 자리를 옮긴 때만 미리 보기를 끝냅니다. 위쪽 그림이 커지면서 브라우저가 자리를 지키려고 하는 스크롤은 해당하지 않습니다. 키보드 초점이 링크에 오면(`:focus-visible`) 보이고, 초점이 떠나면 사라집니다. 초점이 있는 링크가 스크롤로 창을 벗어나면 상자도 보이지 않습니다. 인쇄에는 나오지 않습니다. 호버가 없는 기기(`any-hover: none`)는 모듈을 받지도 않고, 손가락은 어느 기기에서도 세지 않습니다. 그래서 길게 누르기에도 아무것도 뜨지 않습니다.
- **자리와 모양:** 링크 아래, 자리가 없으면 위, 둘 다 없으면 옆입니다. 링크를 가리지 않고 창 밖으로 나가지 않습니다. 링크의 상자는 너비가 360px까지입니다. 낮은 창에서는 그림을 빼고 글을 보입니다. 그래도 자리가 모자라면 링크가 가리키는 그림을 줄이고, 코드와 글의 끝 줄을 통째로 뺍니다. 반만 보이는 줄은 없습니다. 찾기 결과처럼 긴 줄은 오른쪽 끝에 맞춰서 다음 줄들의 이름이 보입니다. 상자는 초점을 가져가지 않고 누르기를 막지 않습니다(`pointer-events: none`, `inert`). 동작 줄이기(reduced motion)를 켜면 나타나는 효과가 없습니다. 색은 막대의 색 변수를 따르므로 밝은 테마와 어두운 테마를 따라갑니다. 수식은 MathJax가 있는 페이지에서는 MathJax로, 없는 페이지에서는 TeX 표시 없는 글자로 보입니다. 상자가 떠 있는 동안 링크의 `title`은 떼어 두었다가 되돌립니다. 브라우저의 풍선과 겹치지 않게 하려는 것입니다. 그 글에 상자에 없는 낱말이 있으면 상자 끝에 한 줄로 보입니다. 슬라이드와 교안 링크의 `title`은 키트가 쓴 것이라 되풀이하지 않습니다.
- **파일과 받는 때:**
  - 공통 스크립트(`nav.py`의 `script()`) 끝에 3KB쯤의 시작 코드(`/*site-preview*/`)가 붙습니다. 모든 합류 페이지와 슬라이드 보기에 하나씩이고, 사다리(`guide`)에는 없습니다. 시작 코드는 처음으로 포인터가 링크나 그림 위에서 움직이거나 키보드 초점이 링크에 올 때 `out/preview.js`(약 38KB)를 받습니다. 막대와 목차(`nav`)의 링크 위에서는 아무것도 받지 않습니다.
  - `preview.js`는 Floating UI의 두 파일(`@floating-ui/core`와 `@floating-ui/dom` 1.8.0의 UMD 빌드, 모두 23KB)을 cdn.jsdelivr.net에서 고정 판과 SRI(sha384)로 받습니다. 판을 바꾸려면 `preview.js`의 `FLOATING`에서 주소와 해시를 함께 바꿉니다. 받지 못하면 미리 보기만 없고 링크는 그대로 씁니다. 다음에 포인터가 링크에 멈출 때 다시 받아 봅니다.
  - 데이터는 처음 필요할 때 받아 둡니다. 페이지의 데이터는 `out/preview-<이름>.json`입니다(앵커마다 제목, 첫 문장, 코드의 첫 줄, 첫 그림. 주 페이지는 `out/preview.json`). 폴더 이름의 끝 숫자만 다른 페이지는 한 파일을 함께 씁니다. `preview-ch.json`은 `ch1`~`ch9`, `preview-ch1.json`은 `ch10`~`ch13`, `preview-midterm.json`은 `midterm`~`midterm5`입니다(`preview.py`의 `data_path()`와 `preview.js`의 `dataFile()`이 같은 규칙입니다). 미리 보기가 뜨는 링크가 가리키는 앵커만 담습니다. 막대나 목차에서만 가는 앵커와, 링크 글이 모두 제목과 같은 앵커는 뺍니다. 바깥 주소는 `out/outside.json`, 교안은 `out/decks/preview.json`(교안마다 이름, 쪽 수, 날짜, 축소판 자리, 차시)과 `out/decks/preview-<묶음>.json`(묶음 A~K의 교안마다 쪽의 첫 줄들)입니다. 페이지 데이터는 `build_site.py`가, 교안 데이터는 `SP/decks/decks_site.py`가 `preview.py`로 씁니다. 교안이 바뀌면 `decks_site.py`, 그다음 `build_site.py` 순서로 돌립니다.
  - 글은 `preview.py`가 페이지의 HTML에서 뽑습니다. 코드와 출력, 표, 접힌 글, 상자(함께 보기, 바깥 참고, 실험실 블록), 코드 블록의 이름표, 각주 표시는 뺍니다. 문장으로 끝나지 않는 덩어리(목록 항목, 칸) 사이에는 가운뎃점을 넣습니다. 위 첨자와 아래 첨자는 글자로 옮깁니다(x₁, e^(zᵢ)). 빼는 태그와 클래스는 `SKIP_TAGS`, `SKIP_CLASSES`, `SKIP_SPANS`에 있습니다. 새 페이지의 미리 보기에 군더더기가 보이면 여기에 그 클래스를 더합니다. 이름이 따로 있는 대상(수업일, 실험실 예제, 셀)은 `named_parts()`가 맡습니다. 미리 보기가 없는 링크의 목록은 `preview.js`의 `LINK_OFF`와 `preview.py`의 `LINK_OFF_*`에 함께 있고, 둘이 다르면 `test_site.py`가 실패합니다. `python preview.py <key>`는 그 페이지의 데이터를 보여 줍니다.
  - 학습자가 읽는 낱말(쪽 번호의 꼴 등)은 `preview.py`의 `WORDS`에 있고, `out/preview.js`를 쓸 때 `/*WORDS*/` 자리에 들어갑니다. `preview.js` 원본에는 한국어가 없습니다.
- **끄는 법:** 요소에 `data-no-preview` 속성을 달면 그 요소와 그 안의 링크와 그림에는 미리 보기가 없습니다. 예: `<figure data-no-preview>`, `<a href="..." data-no-preview>`. 페이지 원본에 달면 됩니다.
- **검사:** `test_site.py` 검사 12는 모든 페이지와 보기에 시작 코드가 한 번씩 있는지, 사다리에는 없는지, `out/preview.js`가 `preview.py`가 만드는 것과 같은지, Floating UI가 고정 판과 sha384로 걸렸는지, 미리 보기 파일이 모두 올바르고 있는 앵커와 그림만 가리키는지, 잘린 수식이 없는지, 글과 코드를 뽑는 규칙이 작은 보기에서 맞는지 봅니다. `node test_preview.js`는 모듈의 순수한 부분을 봅니다. 브라우저 검사는 `check_preview/`에 있고, 결과는 `STATE.md`의 "site:preview"와 "preview:check" 절에 있습니다.

## 원본 그대로 넣는 페이지

다른 곳에서 만든 페이지를 고치지 않고 넣을 때 쓰는 것입니다. 지금은 `labcopy`(`SP/labcopy/README.md`)와 `depth`(`SP/depth/README.md`, 2026-12-02 합류) 둘입니다. `dwa`(`SP/dwa/README.md`, 2026-12-10 합류)와 `cone`(`SP/cone/README.md`, 2026-12-23 합류)도 `depth`처럼 `site_css`와 `site_note` 없이 원본을 그대로 넣습니다. 원본의 조작 검사(두 폴더의 `check/drive.js`와 `look.js`, `controls.js`, `extra.js`, `cone`은 `live.js`까지)는 사이트 사본에도 돌릴 수 있습니다. `depth`는 `site_css`와 `site_note` 없이 들어갑니다. 사이트 막대는 화면에 붙지 않고 페이지와 함께 올라가므로, 그 페이지의 위에 붙는 목차와 겹치지 않습니다. 테마는 사이트의 전환을 따릅니다. 원본의 조작 검사(`SP/depth/check/drive.js`와 `check/controls.js`)는 사이트 사본 `out/depth/index.html`에도 그대로 돌릴 수 있습니다.

- **문서 한 벌인 원본.** `source`가 doctype, html, head, body를 모두 가진 문서이면 `build_site.split_document()`가 나눕니다. 사이트 사본은 사이트의 머리 요소 뒤에 원본의 머리 요소(charset과 viewport 메타는 빼고)를 두고, 원본 body의 속성을 사이트 사본의 body에 둡니다. 주 페이지는 이렇게 넣을 수 없습니다.
- **`keeps_nav`.** 페이지 스크립트가 body를 통째로 바꾸는 페이지입니다. 막대 뒤에 `nav.keep_bar_script()`가 들어가 막대가 빠질 때마다 같은 요소를 body 맨 위에 다시 붙이고, 막대 높이를 CSS 변수 `--site-bar-h`에 적습니다.
- **`site_note`.** `{"title": ..., "lines": [...]}`. 막대 아래에 안내 상자(`aside.snote`)를 둡니다. 사이트에서 다르게 동작하는 것을 원본을 고치지 않고 적는 곳입니다. 문구는 학습자가 읽는 한국어이고 `test_site.py`가 문구 규칙을 봅니다.
- **`site_css`.** 그 페이지의 사이트 사본에만 넣는 스타일 파일의 경로(`SP` 기준)입니다. 사이트 CSS 뒤에 들어갑니다.
- **`site_replace`.** `[[원래 글, 사이트의 글], ...]`. 원본은 그대로 두고 사이트 사본에서만 바꾸는 글입니다. 원래 글은 페이지에 꼭 한 번 있어야 하고, 아니면 빌드가 멈춥니다. 2026-12-22부터 `labcopy`에서 강의실 서버의 주소를 뺍니다.

## 교안 슬라이드가 들어오는 곳

교안 슬라이드(교안 PDF의 쪽을 그림과 글로 옮긴 것)는 교안 키트 `SP/decks`가 만듭니다. 그리는 도구, 그림 크기, 교안을 더하거나 빼는 법은 `SP/decks/README.md`에 있습니다. 이 키트와 만나는 곳은 셋입니다.

- **`build_site.py`가 `SP/decks/decks_site.py`를 가져다 씁니다(import).** 장 페이지를 감쌀 때 차시 제목 아래에 슬라이드 줄(`aside.sslide`, 그 차시 쪽의 축소판)을 넣고, 실험실 블록의 슬라이드 쪽 표시(`span.lab-deck-ref`)를 슬라이드 보기 링크(`a.lab-deck-ref`)로 바꿉니다. 그래서 페이지 원본에는 사이트용 표시가 없습니다. 줄의 쪽 범위는 수업 색인 데이터(`R/course-index/data.json`)의 차시 첫 쪽에서 다음 차시 첫 쪽 앞까지이고, 마지막 차시는 교안 끝까지입니다. 차시가 없는 교안(팀프로젝트)은 교안 전체가 자습 절 하나를 가리킬 수 있고(`gen_data.py`의 `DECK_SECTIONS`), 그 절에는 1쪽부터 끝 쪽까지의 줄 하나가 놓입니다. 팀프로젝트 페이지는 본문의 교안 쪽 인용을 같은 `span.lab-deck-ref`로 표시하므로, 그것도 여기서 링크가 됩니다.
- **`decks_site.py`가 `out/decks/`와 `publish_files.json`을 씁니다.** 슬라이드 보기 `out/decks/<id>/index.html`, 그림 묶음(sprite), `search.json`, `covers.webp`입니다. 교안이나 수업 색인이 바뀌었으면 `build_site.py`보다 먼저 돌립니다.
- **주 페이지의 쪽 번호 링크와 슬라이드 찾기는 수업 색인의 빌드(`R/course-index/gen_data.py`, `build.py`)가 넣습니다.** `build_site.py`는 그 페이지를 감싸기만 합니다.

`check_site.js`가 슬라이드에서 보는 것은 두 갈래입니다.

- **`--decks=id,id`(없으면 `basics2,ros2,est`):** 이름 준 슬라이드 보기를 엽니다. `#p<쪽>` 주소가 그 쪽을 위에 붙는 막대 아래에 세우는지, 그림이 묶음의 제 칸을 보여 주는지(첫 쪽, 가운데 쪽, 마지막 쪽), 쪽마다 그림과 대체 글과 텍스트 보기가 있는지, 쪽으로 가기와 다음 쪽과 이 교안에서 찾기와 차시별로 가기가 맞는 쪽에 서는지 봅니다. 주 페이지에서는 슬라이드 글 찾기 결과, 교안 목록의 표지, 쪽 번호 링크를 `search.json`과 수업 색인 데이터에 견줍니다.
- **장 페이지(키로 이름 준 페이지 가운데 교안 차시나 교안 전체가 걸린 것):** 슬라이드 줄의 수, 놓인 절, 제목, 쪽 범위를 `data.json`과 견주고, 축소판의 링크와 번호와 풍선 글을 교안 기록과 견줍니다. 축소판 그림은 묶음의 그 칸과 픽셀로 비교합니다(1280px 밝은 테마에서는 모두, 다른 화면에서는 줄마다 첫째, 둘째, 마지막). 화면을 잘라 견주는 자리는 0.5px 안에서 옮겨 보고 가장 잘 맞는 값을 씁니다. 칸이 놓이는 소수점 자리에 따라 작은 글씨가 많은 쪽의 차이가 달라지기 때문입니다(2026-12-08, `REVIEW.md`의 "판 42" 절). 줄 제목, 줄의 마지막 축소판, 실험실 블록의 슬라이드 링크를 눌러 슬라이드 보기가 그 쪽에서 멈추는지 봅니다. 기대하지 않은 자리에 줄이 있으면 무엇을 찾았는지와 그 자리에 줄이 없어야 한다는 것을 적습니다. 교안 차시가 없는 페이지에는 줄이 하나도 없어야 합니다.

`test_site.py`는 브라우저 없이 사이트 파일만 봅니다. 수업 날짜처럼 교안 쪽의 내용은 `SP/decks/test_decks.py`가 지키므로 둘 다 돌립니다.

### 무엇이 바뀌면 무엇을 다시 돌리나

| 바뀐 것 | 다시 돌릴 것(순서대로) |
| --- | --- |
| 교안 PDF(새 파일, 바뀐 파일, 빼는 파일) | `SP/decks`의 `gen_decks.py`(PDFium 가상 환경), `R/course-index`의 `gen_data.py`와 `build.py`, `SP/decks`의 `decks_site.py`, 여기의 `build_site.py`(키 없이), `test_site.py`, `SP/decks`의 `test_decks.py`, `check_site.js <폴더> <그 교안의 장 페이지> --decks=<그 교안>` |
| 수업 색인(`gen_data.py`의 날짜, 차시, 쪽) | `gen_data.py`와 `build.py`, `decks_site.py`(보기의 수업 날짜와 차시별로 가기가 여기서 나옴), `build_site.py`(키 없이. 줄의 쪽 범위가 바뀔 수 있음), 두 정적 검사, `check_site.js` |
| 장 페이지나 참고 페이지 하나 | 그 페이지의 빌드, `anchors.py`, `see_also.py`, `kb_refs.py`, `build_site.py <key>`, `test_site.py`, `check_site.js <폴더> <key> --strips=sample` |
| `SP/hbkb`의 링크나 용어 | `SP/hbkb/page`의 `build.py`와 `test_page.py`, `kb_refs.py`, `build_site.py hbkb <상자가 바뀐 페이지>`, `test_site.py` |

다시 돌린 뒤에는 `out/`의 파일 해시를 앞뒤로 견주어 바뀐 파일만 게시합니다. 교안을 빼면 게시할 때 그 교안의 경로마다 `null`을 줍니다.

## 페이지를 사이트에 넣거나 고치는 법

1. 페이지의 빌드를 먼저 돌려 따로 서는 HTML을 만듭니다. 사이트만을 위한 표시는 페이지 원본에 넣지 않습니다.
2. 페이지가 보조 파일(그림, `widgets.js`, 실험실 파일)을 쓰면 그 목록 파일을 `pages.json`의 `assets`에 적습니다. 형식은 `{게시 경로: 원본 경로}` 또는 `{게시 경로: {"from": ..., "contentType": ...}}`입니다. `lab/`로 시작하는 파일은 사이트 뿌리의 `lab/`에 한 번만 놓이고, 나머지는 페이지 옆(`<key>/img/...`)에 놓입니다. 실험실 키트의 `LabKit.boot`가 쓰는 `lab/`은 하위 페이지에서 `../lab/`로 바뀝니다.
3. `pages.json`에서 그 페이지의 `joined`를 `true`로 바꿉니다.
4. 절 id를 더하거나 바꿨으면 `anchors.py`를 다시 돌리고, `links.json`의 함께 보기가 맞는지 `see_also.py`로 확인합니다. 함께 보기는 두 절을 읽고 고릅니다. `text`는 목적지를 한국어로 부르고, `why`는 거기서 무엇을 얻는지 한 문장으로 적습니다.
5. `pages.json`에 없던 페이지를 새로 더할 때는 모든 페이지를 다시 만듭니다. 내비게이션 막대의 목록과 페이지마다 든 스크립트의 페이지 표가 빌드할 때 정해지기 때문입니다. `SP/decks`의 `decks_site.py`(슬라이드 보기 모두)를 먼저 돌리고 `build_site.py`를 키 없이 돌린 뒤, 바뀐 HTML을 모두 게시합니다. 따로 서는 artifact가 없는 페이지는 `R/published.json`에 `url` 없이 `site_path`만 적고, `R/course-index/gen_data.py`의 `STUDY_PAGES`에 더합니다.
6. `build_site.py <key>`, `test_site.py`, `check_site.js`를 돌리고 스크린숏을 봅니다. 데모가 `figure.demo`가 아닌 위젯이면 `check_site.js`의 `ACTIONS` 표에 누를 요소(`click`), 다른 끝으로 옮길 범위 입력(`slide`), 값을 고를 선택 상자(`pick`과 `value`)와 바뀌어야 할 요소(`watch`)를 적습니다. 새 페이지를 첫 키로 한 번 더 돌리면(`node check_site.js <폴더> <key>`) 테마 전달과 딥 링크도 그 페이지로 확인합니다.

`out/site.json`이 바뀌면 이미 게시한 페이지도 다시 게시할 필요가 없습니다. 페이지마다 든 스크립트가 보는 순간 `site.json`을 읽어 링크를 고칩니다.

## 게시하는 법

2026-12-02 오후부터 Artifact 도구가 없어서 MCP 서버 `claude-artifacts`로 게시합니다(판 31부터). 아래가 지금의 순서이고, 그 아래 "예전 순서"는 판 30까지의 기록입니다.

1. `get_artifact`로 사이트(slug `6bb4fdba-0d78-4ee1-a976-0da73773178a`)의 지금 판 id를 읽고, `list_files`로 올라가 있는 파일과 sha256을 봅니다.
2. 보내는 HTML 파일은 모두 끝까지 읽습니다(`out/index.html`도 포함). 바뀐 페이지는 게시본과의 차이를 모두 읽습니다. 게시본은 `read_file`에 `paths`를 주면 스크래치 폴더에 파일로 저장되어, 내용을 화면에 쏟지 않고 비교할 수 있습니다.
3. `publish_files`에 `slug`, `base_version`(지금 판 id)과 `files`를 줍니다. `files`에는 `index.html`과 이번에 더하거나 바뀐 파일만 `{as: <게시 경로>, path: <out 아래의 절대 경로>}`로 넣습니다. `publish_files.json`의 `from`은 2026-12-15부터 `site/`에서 본 상대 경로(`out/...`)이므로, 절대 경로는 `site/` 폴더에 `from`을 붙여 만듭니다. 넣지 않은 파일은 그대로 남습니다. `title`, `icon`, `contract`는 넘기지 않고 `mode`도 주지 않습니다. `slug` 없이 부르면 artifact가 하나 더 생기므로 그렇게 부르지 않습니다.
4. **`out/index.html`은 문서 한 벌이어야 합니다.** 이 서버는 파일을 그대로 올립니다. 예전 Artifact 도구는 주 페이지 앞뒤에 doctype, charset과 viewport meta, 작은 기본 스타일을 붙여 주었고, 그래서 `out/index.html`은 `<title>`로 시작하는 조각이었습니다. 2026-12-02부터 `build_site.py`가 그 뼈대(`MAIN_SKELETON`, 판 30의 게시본에서 읽은 바이트 그대로)를 직접 붙여 씁니다. `test_site.py`가 주 페이지가 뼈대 안에 있는지 봅니다. 그 전에 만든 `out/index.html`(`<title>`로 시작)을 게시하면 charset과 viewport가 없는 페이지가 올라가므로, 게시 전에 `build_site.py index`를 한 번 돌립니다.
5. 게시한 뒤 보낸 파일 몇 개를 `read_file`로 받아 `out/`과 바이트가 같은지 보고, 판 id를 `R/published.json`과 `STATE.md`에 적습니다.

클라우드 세션에서는(판 46부터) 위 서버가 없고 Artifact 도구로 게시합니다. 순서는 이렇습니다.

1. `list`에 `url`과 `scope: "files"`를 주어 올라가 있는 파일의 sha256을 받고, 완성된 `out/`과 견주어 새 파일과 바뀐 파일만 고릅니다.
2. `publish`에 `url`(사이트 주소), `file_path`(`out/index.html`의 절대 경로), `root`(`out`의 절대 경로), `files`(`[{"path": ...}]`, 고른 파일만)를 줍니다. `title`, `icon`, `contract`, `capabilities`는 넘기지 않습니다. 슬라이드 그림과 MuJoCo 파일은 보내지 않습니다.
3. 처음에는 "공개된 판을 보지 않았다"며 거절하고, 공개된 첫 화면을 파일로 저장해 줍니다. 그 파일의 sha256이 git의 지난 판과 같은지 보고(다른 사람이 고치지 않았다는 뜻), 그 파일을 Read로 읽은 뒤 같은 명령을 다시 보냅니다.
4. 게시한 뒤 1을 다시 해서 모든 파일의 sha256이 `out/`과 같은지 봅니다.

예전 순서(Artifact 도구, 판 30까지):

1. Artifact `read`로 색인 주소를 읽고, `list_files`로 지금 올라가 있는 파일을 봅니다.
2. 보내는 HTML 파일은 모두 끝까지 읽습니다(`out/index.html`도 포함).
3. `file_path`는 늘 `out/index.html`, `url`은 색인 주소입니다. `files`에는 이번에 더하거나 바뀐 파일만 `publish_files.json`에서 골라 지도 형식으로 넣습니다(`site.json`이 바뀌었으면 함께). 넣지 않은 파일은 그대로 남습니다. `mujoco.wasm`은 `application/wasm`입니다. `capabilities`는 넘기지 않습니다. 제목은 `out/index.html`의 `<title>`인 "로봇 수업 자습서"입니다.
4. 게시한 뒤 `list_files`로 파일과 크기를 확인하고, `R/published.json`과 `STATE.md`에 적습니다.
5. 페이지마다 원래 있던 따로 서는 artifact에는 다시 게시하지 않습니다. 사다리만 예외로, 원래 주소에 게시합니다(CLAUDE.md의 사다리 규칙).

## 사이트 밖에서 사이트로 거는 링크

색인 주소 뒤에 `#<key>` 또는 `#<key>/<anchor>`를 붙이면 그 페이지와 절이 열립니다. 따로 서는 artifact가 없는 페이지는 이 주소가 곧 그 페이지의 주소입니다(`nav.py`의 `page_address()`와 `split_address()`). 예: `https://claude.ai/code/artifact/6bb4fdba-0d78-4ee1-a976-0da73773178a#linalg/s12`. 보는 화면이 `/`를 걸러 내는 경우를 대비해 `#linalg--s12`도 받습니다. 아직 합류하지 않은 페이지를 가리키면 주 페이지의 페이지 목록에 원래 주소로 가는 안내가 나옵니다.
