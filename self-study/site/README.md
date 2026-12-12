# 사이트 키트 (site/)

"로봇 수업 자습서"는 수업 색인과 자습 페이지를 artifact 하나에 묶은 사이트입니다. 주소는 색인 artifact의 주소(`R/published.json`의 `index`)이고, 주 페이지가 색인입니다. 다른 페이지는 같은 artifact의 보조 HTML 파일(`<key>/index.html`)이고, 페이지끼리 상대 링크로 오갑니다. 각 페이지의 빌드는 지금처럼 따로 서는 HTML을 만들고, 이 키트가 그것을 사이트 파일로 바꿉니다. 상태와 근거는 `STATE.md`에 있습니다.

## 1·2장, 용어집, 3D 실습과 코드 편집기

`self-study/site`에서 `python3 -m http.server 3000 --directory out`으로 빌드본을 볼 수 있습니다. 수업 자료가 있는 환경에서는 `decks/img/`의 WebP가 교안에 표시됩니다. 그림 파일이 없을 때는 교안에서 추출한 텍스트와 3D 실습, 편집용 코드를 볼 수 있습니다.

- 1·2장과 용어집의 원본은 `robotics/intro/`, `robotics/glossary/`에 있습니다. 첫날 수업 연결을 바꾸면 `robotics/course-index/`에서 `python3 gen_data.py --study-links`와 `python3 build.py`를 실행합니다.
- 교안별 3D 모델과 코드 예제는 `decks/figures.json`과 `decks/examples.json`에 교안 ID와 쪽 번호로 등록합니다. 모델의 파라미터와 초기값은 `decks/interactive/Scenes.jsx`와 `MoreScenes.jsx`에 있습니다.
- `decks/interactive/`에서 `npm ci`, `npm run build`를 실행하면 `site/out/decks/figures.js`와 `site/out/editor.js`가 생성됩니다. 실습 코드는 브라우저 탭에서 편집합니다. 새로고침하기 전에 수정본을 복사해 두세요. 기존 3장 로컬 실행판은 `robotics/day2/page/`에서 Pyodide 파일을 준비하고 `python3 serve.py --no-browser --port 3000`으로 실행합니다.
- 전체 빌드에는 `decks/README.md`의 교안 이미지와 `robotics/lab/README.md`의 MuJoCo 파일이 필요합니다. `decks/`에서 `python3 decks_site.py`를 실행한 다음 아래 사이트 빌드를 실행합니다. `decks/test_decks.py`는 `ROBOTICS_DOCS` 환경 변수로 교안 PDF 폴더를 지정할 수 있습니다. `site/publish_files.json`의 `from` 경로는 `site/` 기준입니다.

## 파일

| 파일 | 하는 일 |
| --- | --- |
| `pages.json` | 페이지마다 키, 제목, 짧은 이름, 원래 주소, 빌드 파일(`source`), 보조 파일 목록(`assets`), 사이트 경로, 묶음, 합류 여부(`joined`), 영어 낱말, 한 줄 설명. `separate`는 따로 남는 페이지(사다리), `link_only`는 링크만 거는 페이지(실험실 사본)입니다. |
| `nav.py` | 내비게이션 막대, 함께 보기 상자, 주 페이지의 페이지 목록, 테마 전달, 합류 스크립트, 딥 링크(deep link). 학습자가 읽는 낱말은 맨 위 `WORDS` 표에 있습니다. |
| `anchors.py` | 모든 페이지의 절 앵커(id, 제목, 수준)를 `anchors.json`에 적습니다. 다른 스크립트가 쓰는 HTML 훑기 도우미도 여기 있습니다. |
| `links.json`, `see_also.py` | 서로 다른 페이지의 절 사이를 잇는 "다른 페이지에서 함께 보기" 목록과 그 점검, 끼워 넣기. |
| `build_site.py` | 주 페이지(늘)와 이름 준 페이지를 `out/`에 만들고, `out/site.json`과 `publish_files.json`을 씁니다. |
| `test_site.py` | 정적 검사. 마지막 줄이 `ALL CHECKS PASSED`입니다. |
| `check_site.js` | `out/`의 사본을 http로 띄워 headless Edge로 보는 검사. 1280px와 400px, 밝은 테마와 어두운 테마에서 콘솔 오류, 가로 스크롤, 내비게이션, 수식(MathJax), 그림, 데모(`figure.demo`)와 페이지 위젯(`ACTIONS` 표)을 보고, 함께 보기와 내비게이션 링크를 하나씩 눌러 봅니다. 슬라이드 보기 몇 개(`--decks=id,id`)와, 이름 준 장 페이지의 슬라이드 줄과 슬라이드 링크도 봅니다. 줄의 수와 제목과 쪽 범위는 수업 색인 데이터와, 축소판은 교안 기록과 스프라이트 칸과 견주고, 링크를 눌러 슬라이드 보기가 그 쪽에서 멈추는지 확인합니다. 마지막 줄이 `ALL CHECKS PASSED`입니다. |
| `out/` | 사이트 파일. `index.html`(주 페이지, 게시 뼈대 없음), `<key>/index.html`, 페이지의 그림, `lab/`(실험실 파일, 사이트에 한 번), `site.json`. |

## 명령

`SP/site`에서 실행합니다. `PY=C:/opt/sesac/machine-learning/.venv/Scripts/python.exe`이고, `PYTHONDONTWRITEBYTECODE=1`을 붙입니다.

```bash
$PY -X utf8 anchors.py                 # anchors.json (--outline이면 목차도 출력)
$PY -X utf8 see_also.py                # links.json 점검, 마지막 줄이 OK
$PY -X utf8 build_site.py [key ...]    # 주 페이지와 이름 준 페이지(없으면 합류한 페이지 모두)
$PY -X utf8 test_site.py               # 마지막 줄이 ALL CHECKS PASSED
node check_site.js <빈 스크래치 폴더> [key ...]   # 마지막 줄이 ALL CHECKS PASSED, 스크린숏과 report.json
node check_site.js <빈 스크래치 폴더> ch6 --decks=urdf,urdf28 --strips=sample   # 슬라이드 보기를 고르고, 슬라이드 링크는 줄 하나만 누름
```

장 페이지 둘의 슬라이드 줄을 모두 검사하면 20분쯤 걸립니다. `--strips=sample`은 줄과 축소판의 정적 검사는 그대로 하고, 누르는 링크만 페이지마다 줄 하나와 실험실 링크 하나로 줄입니다.

## 페이지를 사이트에 넣거나 고치는 법

1. 페이지의 빌드를 먼저 돌려 따로 서는 HTML을 만듭니다. 사이트만을 위한 표시는 페이지 원본에 넣지 않습니다.
2. 페이지가 보조 파일(그림, `widgets.js`, 실험실 파일)을 쓰면 그 목록 파일을 `pages.json`의 `assets`에 적습니다. 형식은 `{게시 경로: 원본 경로}` 또는 `{게시 경로: {"from": ..., "contentType": ...}}`입니다. `lab/`로 시작하는 파일은 사이트 뿌리의 `lab/`에 한 번만 놓이고, 나머지는 페이지 옆(`<key>/img/...`)에 놓입니다. 실험실 키트의 `LabKit.boot`가 쓰는 `lab/`은 하위 페이지에서 `../lab/`로 바뀝니다.
3. `pages.json`에서 그 페이지의 `joined`를 `true`로 바꿉니다.
4. 절 id를 더하거나 바꿨으면 `anchors.py`를 다시 돌리고, `links.json`의 함께 보기가 맞는지 `see_also.py`로 확인합니다. 함께 보기는 두 절을 읽고 고릅니다. `text`는 목적지를 한국어로 부르고, `why`는 거기서 무엇을 얻는지 한 문장으로 적습니다.
5. `build_site.py <key>`, `test_site.py`, `check_site.js`를 돌리고 스크린숏을 봅니다. 데모가 `figure.demo`가 아닌 위젯이면 `check_site.js`의 `ACTIONS` 표에 누를 요소(`click`), 다른 끝으로 옮길 범위 입력(`slide`), 값을 고를 선택 상자(`pick`과 `value`)와 바뀌어야 할 요소(`watch`)를 적습니다. 새 페이지를 첫 키로 한 번 더 돌리면(`node check_site.js <폴더> <key>`) 테마 전달과 딥 링크도 그 페이지로 확인합니다.

`out/site.json`이 바뀌면 이미 게시한 페이지도 다시 게시할 필요가 없습니다. 페이지마다 든 스크립트가 보는 순간 `site.json`을 읽어 링크를 고칩니다.

## 게시하는 법

1. Artifact `read`로 색인 주소를 읽고, `list_files`로 지금 올라가 있는 파일을 봅니다.
2. 보내는 HTML 파일은 모두 끝까지 읽습니다(`out/index.html`도 포함).
3. `file_path`는 늘 `out/index.html`, `url`은 색인 주소입니다. `files`에는 이번에 더하거나 바뀐 파일만 `publish_files.json`에서 골라 지도 형식으로 넣습니다(`site.json`이 바뀌었으면 함께). 넣지 않은 파일은 그대로 남습니다. `mujoco.wasm`은 `application/wasm`입니다. `capabilities`는 넘기지 않습니다. 제목은 `out/index.html`의 `<title>`인 "로봇 수업 자습서"입니다.
4. 게시한 뒤 `list_files`로 파일과 크기를 확인하고, `R/published.json`과 `STATE.md`에 적습니다.
5. 페이지마다 원래 있던 따로 서는 artifact에는 다시 게시하지 않습니다. 사다리만 예외로, 원래 주소에 게시합니다(CLAUDE.md의 사다리 규칙).

## 사이트 밖에서 사이트로 거는 링크

색인 주소 뒤에 `#<key>` 또는 `#<key>/<anchor>`를 붙이면 그 페이지와 절이 열립니다. 예: `https://claude.ai/code/artifact/6bb4fdba-0d78-4ee1-a976-0da73773178a#linalg/s12`. 보는 화면이 `/`를 걸러 내는 경우를 대비해 `#linalg--s12`도 받습니다. 아직 합류하지 않은 페이지를 가리키면 주 페이지의 페이지 목록에 원래 주소로 가는 안내가 나옵니다.
