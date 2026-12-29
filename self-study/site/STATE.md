# 사이트 키트 상태 (site/)

이 파일은 사이트 "로봇 수업 자습서"를 만드는 단계들이 이어 쓰는 상태 기록입니다. 사용법은 `README.md`에 있습니다.

## site:core (2026-11-27)

### 한 일

- 키트: `pages.json`, `nav.py`, `anchors.py`와 `anchors.json`, `links.json`과 `see_also.py`, `build_site.py`, `test_site.py`, `check_site.js`.
- `SP/linalg/source.html`: 벡터 공간 페이지의 게시본입니다. Artifact `read`로 받은 파일과 바이트까지 같습니다(139,174바이트, sha256 `0aa69f8a366231396605cda1d6f06f581261d5bf918027f1147fe13b5e4dd989`). 학습자 사본 `C:/opt/sesac/machine-learning/tmp/벡터 공간에서 노름과 랭크까지.html`과도 바이트까지 같습니다(`cmp`로 확인). 둘 다 게시 뼈대(skeleton)를 앞에 달고 있고, `build_site.py`가 그 뼈대를 떼어 냅니다.
- 첫 판: 주 페이지(수업 색인 + 내비게이션 + 페이지 목록)와 첫 하위 페이지 `linalg/index.html`. 게시 결과는 아래 "게시" 절에 적습니다.

### 근거: 하위 페이지와 런타임 기능 (artifact-capabilities 스킬, 계약 0.2.99)

- 스킬 본문과 형식 정의(`claude.d.ts`, `db.d.ts`, `user.d.ts`, `artifact.d.ts`, `assets.d.ts`, `mcp.d.ts`)에는 보조 HTML 파일(supporting HTML file)이 런타임 기능을 받는지에 대한 문장이 없습니다. 받는다는 약속도, 못 받는다는 말도 없습니다.
- 기능은 화면(view)과 틀(frame) 단위로 주어집니다. `claude.d.ts`: "Inside a viewer the page is framed and `window.claude` exists before any of your script runs. Served top-level by the platform, as its own page on the artifact's own host, it has the same `use`-only `window.claude` before your script too, and every `use()` resolves `null` there for now; any other top-level copy of the page (a saved file, another host) has no `window.claude` at all." 같은 파일: "`use()` answers one question: can this view run the capability's code?" `mcp.d.ts`: "an embedded-but-unserved frame resolves `use("mcp")` `null` within about 10 s."
- 한 artifact가 여러 페이지를 가질 수 있다는 말은 있습니다. `assets.d.ts`: "that root-relative path resolves from every page and version of the artifact", "a stylesheet or script asset takes effect where one of the artifact's own pages references it, same-origin".
- Artifact 도구 설명: "Only the page itself is wrapped in a document skeleton at publish time: an HTML file in `files` is another page served without one". 런타임은 서비스가 페이지를 내줄 때 붙는 것으로 보입니다(최상위로 열어도 `window.claude`가 있다는 위 문장). 하위 페이지에도 붙는지는 문서에 없습니다.
- 데이터는 artifact마다 따로입니다. 스킬의 db 절: "`db` keeps data outside the page ... `data/users/<id>/` is private even from the owner; `<id>` = `await user.id()`". Artifact 도구 설명: "`localStorage`, `sessionStorage` and IndexedDB work, but per artifact origin and only in that viewer's browser".
- 사다리(`G/page.template.html` 488~510행)는 `c.use('db')`와 `c.use('user')`로 `db.doc('data/users/' + uid + '/ladder')`를 읽고 쓰고, 같은 내용을 `localStorage`(키 `KEY`)에도 둡니다. 둘 다 사다리 artifact(`guide_url`)에 묶여 있습니다.

### 결정

- **사다리는 따로 남습니다.** 하위 페이지가 db와 user를 받는다는 근거가 없고, 받더라도 사이트 안의 사본은 사이트 artifact의 빈 데이터베이스와 다른 출처(origin)의 저장소를 읽으므로 학습자가 쌓은 진도를 잃습니다. 이 실행은 어떤 데이터베이스에도 쓰지 않으므로 옮길 수도 없습니다. 그래서 `pages.json`에서 `guide`는 `"separate": true`, `"site_path": null`이고, 사이트는 사다리의 원래 주소로 새 탭에서 엽니다. site:guide는 3b 길(사다리에 내비게이션을 달고 원래 주소에 게시)을 갑니다.
- **사이트는 기능을 선언하지 않습니다.** 게시할 때 `capabilities`를 넘기지 않습니다(색인 artifact에 저장된 선언도 없음).
- **테마 전달:** 보는 화면의 밝은/어두운 선택은 주 페이지의 `<html>`에만 `data-theme`로 찍힌다고 보고 설계했습니다. 주 페이지 스크립트가 그 값을 `localStorage["robot-site-theme"]`에 적고(`dark`, `light`, 시스템이면 지움), `MutationObserver`로 바뀔 때마다 다시 적습니다. 하위 페이지는 `<head>`의 작은 스크립트가 칠하기 전에 그 값을 읽어 `data-theme`를 붙입니다. 값이 없거나 저장소가 막히면 `prefers-color-scheme`를 따릅니다. 모든 저장소 접근은 try/catch 안에 있습니다. 한계: 하위 페이지를 보는 동안 테마를 바꾸면 주 페이지로 돌아간 뒤에 반영됩니다. 보는 화면이 하위 페이지에도 `data-theme`를 찍는다면 그 값이 이깁니다.
- **합류(joining):** `out/site.json`의 `joined`가 사이트에 들어온 페이지입니다. 모든 페이지의 스크립트가 이 파일을 읽어 `data-site-key`가 달린 링크를 고칩니다. 들어온 페이지는 사이트 안 상대 링크, 아직인 페이지는 원래 주소(새 탭, "새 탭" 표시)입니다. 파일을 못 읽으면 빌드할 때의 상태 그대로 둡니다. 그래서 일찍 게시한 페이지를 다시 게시하지 않아도 됩니다.
- **딥 링크(deep link):** 주 페이지가 `location.hash`를 읽습니다. `#<key>`, `#<key>/<anchor>`, 그리고 `/`가 걸러질 때를 대비한 `#<key>--<anchor>`입니다. 들어온 페이지면 그 페이지로 옮기고, 아직이거나 따로 있는 페이지면 페이지 목록 위에 안내와 원래 주소 링크를 보입니다. `#index/<anchor>`는 주 페이지 안의 절입니다. 키가 아닌 해시(`#d-11-26` 등)는 건드리지 않습니다.
- **실험실 파일:** `R/lab/embed.py`는 고치지 않았습니다. 페이지의 `publish_files.json`에서 `lab/`로 시작하는 파일은 사이트 뿌리의 `lab/`에 한 번만 두고, 하위 페이지의 `LabKit.boot({"base": "lab/", ...})`는 `build_site.rebase_lab`이 `"../lab/"`로 바꿉니다(`test_site.py`가 확인).

### 검사 (2026-11-27)

- `python test_site.py`: 811개 확인, ALL CHECKS PASSED. 링크와 앵커, 금지된 artifact(해시로 확인), 내비게이션 12쪽, 문구 규칙, 출력 파일 목록, 도우미 단위 검사.
- `node check_site.js <스크래치>`: headless Edge, 1280px와 400px, 밝은 테마와 어두운 테마. 콘솔 오류 없음, 가로 스크롤 없음, 내비게이션과 페이지 목록(열기, Escape로 닫기), 주 페이지에서 `linalg`로 가는 링크와 돌아오는 링크, 함께 보기 상자 11개, 테마 전달 네 경우(밝은 OS에 어두운 표시, 어두운 OS에 밝은 표시, 표시 없음 둘), 딥 링크(`#linalg/s1`, `#linalg--s1`, 아직 안 들어온 `day2`, 따로 있는 `guide`, `#index/days`, 보통 앵커), 합류(site.json에서 linalg를 빼면 원래 주소로, day2를 더하면 사이트 안으로, site.json이 없으면 빌드 그대로). 모두 통과. 스크린숏을 눈으로 확인했습니다.
- ruff: `--ignore E501`로 깨끗합니다. 줄 길이(E501)는 `R/lab/embed.py`처럼 120자 안팎이라 남겨 두었습니다.

### 게시 (2026-11-27 00:20 KST)

- 색인 주소 `https://claude.ai/code/artifact/6bb4fdba-0d78-4ee1-a976-0da73773178a`에 두 번째 판(version id `1795706548-5c06`)으로 게시했습니다. 게시 전에 `read`(그때 판 `1795688453-9bda`, 보조 파일 없음)와 `list_files`를 했고, `out/index.html`과 `out/linalg/index.html`을 끝까지 읽었습니다. `capabilities`는 넘기지 않았습니다. 제목은 "로봇 수업 자습서"입니다.
- 게시 뒤 `list_files`: `index.html` 157,860바이트(sha256 `299eeabbe969…`, 게시 뼈대 + `out/index.html` 157,314바이트와 같음), `linalg/index.html` 167,960바이트(sha256 `d5eb42d76a1b…`, `out/linalg/index.html`과 같음), `site.json` 113바이트(sha256 `b64699ec9576…`, 같음).
- `R/published.json`: `index`에 `updated` 2026-11-27, `title`, `site_file`을 적고, `linalg`를 더했습니다(`published` 2026-11-10, `updated` 2026-11-27, `site_path` `linalg/index.html`).
- 벡터 공간 페이지의 원래 artifact(`7bcda958-…`)에는 게시하지 않았습니다.

### 남은 일과 다음 단계가 알아야 할 것

- 실제 보는 화면에서만 알 수 있는 것: 하위 HTML 페이지로 옮겨 가는 상대 링크가 틀 안에서 열리는지, `site.json`을 같은 출처 `fetch`로 읽을 수 있는지, 보는 화면이 `data-theme`를 하위 페이지에도 찍는지, `#linalg/s8` 같은 해시가 주 페이지까지 오는지. 학습자가 사이트를 열어 봐야 합니다.
- 게시된 주 페이지는 `게시 뼈대(530바이트) + "\n" + out/index.html + "\n</body></html>"`입니다. 비교할 때 이 모양을 씁니다.
- `pages.json`의 `assets`: 장 페이지의 보조 파일 목록입니다. `day2`는 `null`입니다. `R/day2/page/publish_files.json`은 Pyodide 실행기 목록이라 쓰면 안 됩니다. lab:day2는 `--web` 판의 보조 파일(실험실 파일) 목록을 따로 만들어 `assets`에 적어야 합니다.
- ch6, ch7은 `widgets.js`를 보조 스크립트로 씁니다. 사이트에서는 `ch6/widgets.js`처럼 페이지 옆에 놓입니다.
- 장 페이지의 함께 보기는 `links.json`에 이미 있습니다(모두 64개, site:core:check에서 4개를 더함). 페이지가 합류할 때 `build_site.py`가 넣습니다. 절 id가 바뀌면 `python see_also.py`가 멈추므로 `links.json`을 고칩니다.
- `R/en/glossary.md`에는 새 용어를 더하지 않았습니다. 키트가 새로 쓰는 말은 화면 낱말(함께 보기, 새 탭, 페이지 목록)뿐이고 강의 용어가 아닙니다.
- 사다리에 내비게이션을 달 때: `nav.nav_html("guide", pages, joined, "", external=True)`, `nav.CSS`, `nav.script("guide", pages, joined)`. 외부 모드의 링크는 모두 새 탭이고, 사이트 안 페이지는 주 페이지의 딥 링크로 갑니다. 이때 스크립트는 `site.json`을 읽지 않습니다.

## site:core:check (2026-11-27)

site:core가 한 일을 따로 확인했습니다. 확인한 것과 고친 것입니다.

### 확인한 것

- 게시본: 고치기 전 `list_files`(판 `1795706548-5c06`)의 세 파일을 `read_file`로 받아 비교했습니다. `index.html`은 게시 뼈대(530바이트) + `"\n"` + `out/index.html` + `"\n</body></html>"`과 정확히 같습니다. `linalg/index.html`과 `site.json`은 sha256까지 같습니다.
- `SP/linalg/source.html`: 벡터 공간 artifact(`7bcda958-…`, 판 `1794351776-d106`)를 `read`로 다시 받아 sha256 `0aa69f8a…`이 같음을 확인했고, 학습자 사본과도 `cmp`로 같습니다.
- 스킬 근거: STATE.md가 인용한 `claude.d.ts`(16~30행, 38~43행), `mcp.d.ts`(280행), `assets.d.ts`(120행, 307행)의 문장이 계약 0.2.99 파일에 그대로 있습니다. 보조 HTML 페이지가 런타임을 받는지는 정말로 문서에 없습니다. 받더라도 db는 artifact마다 따로라서 사이트 안 사본은 사다리의 진도를 읽지 못합니다. 사다리를 따로 두는 결정과 테마 전달 설계는 그대로 둡니다.
- `anchors.py`, `see_also.py`, `build_site.py`, `test_site.py`를 다시 돌렸습니다. 고치기 전에는 `anchors.json`, `out/`, `publish_files.json`이 바이트까지 같게 다시 만들어졌습니다.
- `pages.json`의 원래 주소 11개가 `R/published.json`, `G/published.json`과 같습니다. 정답 artifact와 중복 4장 artifact의 id, 정답 파일 이름은 `SP/site`, `SP/linalg`, `out/` 어디에도 없습니다(`lessons/`는 3Blue1Brown 주소의 일부입니다).
- 함께 보기 15개를 두 끝을 열어 읽었습니다. 위키, 자료실, 노름과 랭크 쪽 끝이 각각 셋 이상이고 꺼내는 순서와 사다리로 가는 링크도 넣었습니다. 모두 목적지가 출발 절에 필요한 것을 설명합니다. 꺼내는 순서로 가는 3.6절 링크는 약한 편이지만 되풀이의 틀이 맞아 남겼습니다.
- `check_site.js`를 두 번 돌렸습니다(1280px와 400px, 밝은 테마와 어두운 테마). 모두 통과했고 스크린숏을 보았습니다.

### 고친 것

- `links.json`: 빠진 강한 링크 4개를 더했습니다. 노름과 랭크 12절(특이 자세)에서 3장 3.7 특이점으로, 3장 3.6(의사역행렬 J⁺ = VΣ⁺Uᵀ)에서 노름과 랭크 10절(SVD)로, 3장 3.3(DH 파라미터, b09_dh.py)과 6장 28차시(myCobot DH 표에서 URDF로) 사이 양쪽입니다. 3장 3.7에서 위키의 손목 뒤집힘으로 가는 링크의 설명은 3.7절의 "짐벌 락과 섞는 실수"와 어긋나지 않게 고쳤습니다. 이제 64개입니다.
- `check_site.js`: 합류 검사가 주 페이지만 보았습니다. 하위 페이지(`linalg`)에서도 `site.json`에 따라 `day2` 링크가 원래 주소(새 탭)와 `../day2/index.html#...` 사이를 오가는지, 함께 보기 링크를 누르면 그 경로로 가는지 확인하게 했습니다.
- 다시 빌드한 `out/linalg/index.html`(168,517바이트)은 이전 판과 함께 보기 한 줄만 다릅니다. 스크립트로 확인했습니다: 머리와 내비게이션과 끝 스크립트는 `nav.py`가 만든 것과 같고, 나머지는 함께 보기 상자 11개를 빼면 `source.html`과 같습니다. 함께 보기 상자 11개는 끝까지 읽었습니다.
- 게시: `read`(판 `1795706548-5c06`) 뒤에 `out/index.html`(바뀌지 않음)과 `linalg/index.html`만 보내 판 `1795707217-755f`로 게시했습니다. `capabilities`는 넘기지 않았습니다. 게시 뒤 `list_files`: `index.html` 157,860바이트(sha256 `299eeabb…`, 그대로), `linalg/index.html` 168,517바이트(sha256 `72dc0f68…`, `out/`과 같음), `site.json` 113바이트(`b64699ec…`, 그대로).

### 남은 것

- `R/published.json`의 `linalg.updated`(2026-11-27)는 사이트 사본을 게시한 날입니다. 원래 artifact는 2026-11-10 뒤로 바뀌지 않았으므로 `site_updated` 같은 이름이 더 정확합니다. 이 단계는 `SP/site`와 `SP/linalg`만 고치므로 그대로 두었습니다.
- 위키는 "데나빗-하텐버그", 자료실은 "데나빗-하텐베르크"로 씁니다. 링크 글은 목적지 제목을 따릅니다. 이름을 하나로 맞추는 일은 두 페이지의 빌드에서 합니다. (site:refs에서 맞췄습니다.)

## site:refs (2026-11-27)

참고 자료와 연습 페이지를 사이트에 넣었습니다. 기구학 위키 여덟 편(`wiki`), 변환 행렬 자료실(`materials`), 꺼내는 순서(`trainer`)입니다.

### 한 일

- 기준선(baseline): 위키와 자료실을 고치지 않은 채 다시 빌드했습니다. `R/wiki/wiki-ko.html`(221,888바이트), `R/wiki/sources/revisions.json`, `R/materials/materials-ko.html`(198,862바이트)이 빌드 전과 바이트까지 같았습니다. 빌드 결과는 줄바꿈이 CRLF이고, 사이트 사본은 LF입니다.
- 이름 맞추기: 자료실 원고 `R/materials/content/dh.txt`(4곳)와 `content/mr.txt`(1곳)의 "데나빗-하텐베르크"를 위키 문서 제목과 같은 "데나빗-하텐버그"로 고쳤습니다. 다시 빌드한 `materials-ko.html`은 그 낱말이 든 일곱 줄만 다릅니다. 이전 파일에서 낱말만 바꾸면 새 파일과 바이트까지 같음을 스크립트로 확인했습니다. `links.json`의 같은 링크 글(3장 3.3에서 자료실 DH로 가는 링크)도 고쳤습니다. 그 뒤 두 빌드를 다시 돌려도 결과가 그대로입니다(`revisions.json` 포함).
- 절 id: 함께 보기 64개가 쓰는 위키, 자료실, 꺼내는 순서의 앵커는 모두 빌드된 페이지에 이미 있습니다(`see_also.py` OK). 그래서 빌드 원본에 더한 id는 없습니다. 꺼내는 순서의 앵커는 `frame-title`(네 가지 코드의 같은 틀)입니다.
- 합류: `pages.json`에서 `wiki`, `materials`, `trainer`의 `joined`를 `true`로 바꿨습니다. 꺼내는 순서의 사이트 경로는 `trainer/index.html`이고, 원본은 `SP/trainer/kkeonaeneun.html`을 그대로 씁니다(데이터를 다시 만들지 않았습니다).
- 키트 고침(모든 페이지에 적용):
  - 앵커 착지(`nav.py` 스크립트): 앵커로 들어온 페이지에서 MathJax 수식 조판과 웹 글꼴이 늦게 끝나면 절이 화면 밖으로 밀렸습니다. 고치기 전에는 노름과 랭크, 위키에서 위키와 자료실로 가는 함께 보기 링크 다섯 개가 절에서 196~1,096픽셀 벗어났습니다. 이제 수식 조판(`MathJax.startup.promise`), 글꼴(`document.fonts.ready`), `load`가 끝날 때마다 앵커로 다시 갑니다. 읽는 사람이 그사이 스크롤하거나 누르면 하지 않습니다.
  - 막대 너비(`nav.fit_script()`): 몸체(body)에 좌우 여백을 둔 페이지(위키와 자료실은 16px)에서는 내비게이션 막대가 안쪽으로 들어갔습니다. 막대 바로 뒤의 작은 스크립트가 그 여백만큼 막대를 넓힙니다. `build_site.py`가 넣습니다.
  - 함께 보기 상자: 목록과 항목에 `salso-list`, `salso-item` 클래스를 달고 규칙을 클래스 두 개로 적었습니다. 위키의 `article.wiki ul` 규칙이 상자 목록을 들여 쓰던 문제가 없어졌습니다.
- `check_site.js` 더한 검사: 수식(MathJax 조판 끝, 오류 0, 글 속에 남은 TeX 구분자 0), 깨진 그림, 데모 그림마다 채워졌는지와 슬라이더나 단추, 확인란에 반응하는지, 페이지 위젯(`ACTIONS` 표, 지금은 꺼내는 순서의 끝까지, 처음부터, 단계 단추), 막대가 창 너비를 덮는지, 조판 뒤 가로 스크롤, 함께 보기와 내비게이션 링크를 새로 연 페이지에서 하나씩 눌러 도착 페이지와 절 위치 확인. 절이 페이지 끝에 있어 더 내려갈 수 없으면 화면 안에 보이는 것으로 통과합니다. 끝날 때 `Browser.close`로 headless Edge를 닫습니다(전에는 프로세스가 남았습니다).

### 검사 (2026-11-27)

- `see_also.py` OK 64개, `test_site.py` 1126개 확인 ALL CHECKS PASSED, ruff(`--ignore E501`) 깨끗합니다.
- `node check_site.js <스크래치> linalg wiki materials trainer`: ALL CHECKS PASSED. 사이트 안 링크 26개를 눌러 확인했고, 새 탭 링크 45개를 확인했습니다. 수식은 위키 966개, 자료실 827개가 오류 없이 조판되었습니다. 데모는 위키 8개, 자료실 3개가 모두 반응했고, 꺼내는 순서의 위젯 4개도 반응했습니다.
- 같은 검사를 `wiki`, `materials`, `trainer`를 첫 키로 각각 한 번 더 돌려 테마 전달(네 경우)과 딥 링크를 세 페이지에서도 확인했습니다. 모두 통과했습니다.
- 스크린숏을 보았습니다. 막대가 창 너비를 덮고, 함께 보기 상자의 목록이 바르게 놓이며, 400px에서 데모와 수식이 가로 스크롤 없이 보입니다(넓은 수식은 `.math-block` 안에서만 스크롤). 어두운 테마도 바르게 칠해집니다.

### 게시 (2026-11-27 01:30 KST 무렵)

- 게시 전: `read`(판 `1795707217-755f`, 파일 3개)와 `list_files`. 보내는 HTML 다섯 개(`out/index.html`, `linalg`, `wiki`, `materials`, `trainer`)와 `site.json`을 끝까지 읽었습니다. 긴 줄은 태그 앞에서 나눈 읽기 사본으로 읽었고, 나눈 곳을 빼면 원본과 바이트까지 같음을 스크립트로 확인했습니다.
- 판 4(version id `1795710433-4782`)로 게시했습니다. 보낸 파일: `wiki/index.html`, `materials/index.html`, `trainer/index.html`, `linalg/index.html`(합류 상태, 상자 클래스, 막대 스크립트, 앵커 착지가 바뀜), `site.json`. `capabilities`는 넘기지 않았습니다.
- 게시 뒤 `list_files`: `index.html` 158,482바이트(게시 뼈대 + `out/index.html` 157,936바이트 + 끝맺음, sha256 `62adad40…`), `linalg/index.html` 170,115(`0c4c9556…`), `materials/index.html` 222,741(`a7e7ec17…`), `site.json` 154(`ee0f5d68…`), `trainer/index.html` 152,207(`58041913…`), `wiki/index.html` 248,913(`948af1eb…`). 모두 `out/`과 같습니다.
- `R/published.json`: `wiki`와 `materials`에 `updated` 2026-11-27과 `site_path`를 적었습니다. 위키, 자료실, 꺼내는 순서의 원래 artifact에는 게시하지 않았습니다.

### 남은 일과 다음 단계가 알아야 할 것

- 꺼내는 순서는 지금 단계와 "먼저 맞히기" 같은 설정을 `localStorage`의 `kkeonaeneun.v1`에 둡니다. 저장소는 artifact마다 따로라서 사이트 안의 꺼내는 순서는 원래 artifact의 설정을 읽지 못하고 1단계에서 시작합니다. 답한 기록은 원래도 저장하지 않습니다.
- 주 페이지(수업 색인, 2026-11-26 19:18 빌드)는 6장과 7장 자습을 아직 "제작 중"으로 적습니다. 두 페이지는 2026-11-26에 게시되었습니다. 색인을 다시 만드는 일은 6장과 7장을 사이트에 넣는 단계가 합니다.
- 위키와 자료실의 "수업 페이지" 링크는 3장(`day2`)이 아직 합류하지 않아 원래 주소(새 탭)로 갑니다. `day2`가 합류하면 `site.json`만으로 사이트 안 링크가 됩니다.
- 위키와 자료실의 절 id 대부분은 원고 순서로 매긴 번호(`tm-s14` 등)입니다. 원고에서 절을 더하거나 빼면 번호가 밀려 함께 보기 링크가 다른 절을 가리킬 수 있는데, `see_also.py`는 id가 있는지만 봅니다. 원고를 고친 뒤에는 `anchors.py --outline`으로 제목을 다시 확인합니다.
- 사다리(site:guide): 막대를 달 때 `nav.nav_html(...)` 바로 뒤에 `nav.fit_script()`도 넣습니다.
- headless Edge: 이전 실행들이 남긴 headless Edge 8개(디버그 포트 9813~9948)를 이 단계에서 `Browser.close`로 닫았습니다. `R/ch5/page/check_page.js`는 아직 `edge.kill()`만 하므로 같은 일이 생길 수 있습니다.
- `R/en/glossary.md`에는 더한 낱말이 없습니다. 이 단계의 낱말 변경은 사람 이름 표기 하나이고 코드 이름이 아닙니다.
- `SP/HANDOFF.md`는 이 단계의 쓰기 범위 밖이라 고치지 않았습니다.
- 실제 보는 화면에서만 알 수 있는 것은 site:core와 같습니다(상대 링크, `site.json` fetch, 하위 페이지의 `data-theme`, 해시 전달).

## lab:ch4 (2026-11-27 02:33)

4장 MuJoCo 입문을 사이트에 넣었습니다(`ch4/index.html`). 실험실 파일이 처음으로 사이트 뿌리의 `lab/`에 올라갔습니다.

- `pages.json`에서 `ch4`의 `joined`를 `true`로 바꾸고 `anchors.py`(바뀐 앵커 없음), `see_also.py`(OK 64), `build_site.py ch4`를 돌렸습니다. 함께 보기 상자 3개(13, 16, 18차시), `LabKit.boot`의 base가 `../lab/`로 바뀜. `out/site.json`의 `joined`에 `ch4`가 들어갔습니다.
- `out/index.html`은 4장으로 가는 링크만 바뀌었습니다(원래 주소와 새 탭 표시에서 `ch4/index.html#...`로). 게시 전 판(게시본에서 뼈대를 뗀 것과 바이트까지 같음)과 태그 단위로 비교해 확인했습니다.
- `check_site.js`: `ACTIONS`가 이제 `slide`(범위 입력을 다른 끝으로 옮김)와 `wait`도 받습니다. `ch4`에 위젯 7개와 재생 하나를 적었습니다. `node check_site.js <폴더> ch4 trainer linalg materials wiki` ALL CHECKS PASSED(사이트 안 링크 37개, 새 탭 링크 49개, 테마 전달 네 경우와 딥 링크는 ch4로). `test_site.py` 1397개 확인 ALL CHECKS PASSED.
- 게시: `read`(판 `1795710433-4782`, 파일 6개)와 `list_files` 뒤에 판 5(version id `1795714352-520d`)로 게시했습니다. 보낸 파일: `index.html`(file_path), `ch4/index.html`, `ch4/img/` 11개, `lab/mujoco.js`, `lab/mujoco.wasm`(`application/wasm`), `lab/rec/04-mujoco-basics/` 22개, `site.json`. `capabilities`는 넘기지 않았습니다. 게시 뒤 `list_files`: 파일 42개, `index.html` 156,449바이트(게시 뼈대 + `out/index.html` 155,903바이트 + 끝맺음), `ch4/index.html` 448,607바이트(sha256 `1c952154…`), `site.json` 164바이트(`38760fdd…`), `lab/mujoco.wasm` 10,927,842바이트(`d0a496a9…`). 열 개를 골라 sha256과 크기를 `out/`과 비교해 같음을 확인했습니다.
- 남은 것: 보는 화면에서 하위 페이지가 보조 파일을 `fetch`하고 WebAssembly를 실행하는지는 학습자가 열어 봐야 압니다. 색인(주 페이지)의 "실험실" 번호는 아직 색인 안의 실험실 묶음으로 갑니다. 색인을 다시 만들 때 `ch4/index.html#lab-04-...`로 바로 보낼 수 있습니다.

## site:refs:check (2026-11-27)

site:refs가 한 일을 따로 확인했습니다. 고칠 결함은 찾지 못했고, 다시 게시하지 않았습니다.

### 확인한 것

- 게시본: `list_files`(판 `1795710433-4782`)의 파일 6개를 `read_file`로 받았습니다. `linalg`, `wiki`, `materials`, `trainer`의 `index.html`과 `site.json`은 `out/`과 바이트까지 같습니다. `index.html`은 게시 뼈대 + `"\n"` + `out/index.html` + `"\n</body></html>"`과 같습니다.
- 다시 만들기: 위키와 자료실 빌드를 다시 돌렸더니 `wiki-ko.html`, `sources/revisions.json`, `materials-ko.html`이 바이트까지 그대로였습니다. 이어서 `anchors.py`, `see_also.py`(OK 64), `build_site.py`를 돌렸더니 `out/` 전체가 이전과 같았습니다. `test_site.py`는 1126개 확인 ALL CHECKS PASSED, ruff(`--ignore E501`)는 깨끗합니다.
- 원래 artifact와 비교: 위키(판 `1794953089-6031`)와 꺼내는 순서(판 `1794899622-baeb`)의 게시본은 뼈대를 떼고 줄바꿈을 맞추면 지금 빌드와 같습니다. 자료실(판 `1794954527-dc62`, 판 id를 시각으로 읽으면 2026-11-18 07:29 무렵 게시)은 이름 고침 일곱 줄 말고도 여섯 줄이 다릅니다. 2026-11-18 07:46에 원고(`content/dh.txt`, `ece.txt`, `persp.txt`, `rod.txt`)를 고치고 다시 게시하지 않은 것입니다: 부록 C의 수정 DH 식과 RPP 예제의 DH 표를 인라인 수식 여러 개로 나눔(400px 줄바꿈용), 라이선스 칸 넷에 "다른 사람과 공유하지 않습니다", 맨 끝에 "링크를 다른 사람과 공유하지 마십시오." 이 변경은 사이트 사본에 처음 실렸습니다. 내용은 맞다고 보고 그대로 두었습니다.
- 사이트 사본과 따로 서는 빌드의 차이: 네 페이지를 태그 단위로 비교해 바뀐 곳을 모두 읽었습니다. 머리(doctype, 메타, 작은 reset, 테마 읽기 스크립트, 키트 CSS), 내비게이션 막대와 막대 너비 스크립트, 함께 보기 상자(위키 6, 자료실 3, 꺼내는 순서 1, 노름과 랭크 11), 세트 페이지 링크의 바꿈(위키 17, 자료실 15), 끝 스크립트뿐입니다. 키트 CSS와 끝 스크립트는 네 페이지에서 같습니다. 절 id를 더한 곳은 없습니다.
- 함께 보기: 네 페이지가 원래 주소로 거는 앵커(3장 s31~s38, 4장 s13~s18, 5장 s19~s23, 6장 s24, s27, s28, 자료실, 위키, 노름과 랭크)가 원래 artifact의 게시본에 모두 있습니다. 위키, 자료실, 꺼내는 순서에서 나가는 링크 11개는 목적지 절을 읽어 설명과 맞는지 보았습니다(예: 자료실 `a-rod`의 "표 1: 로드리게스 공식과 그 역", 6장 28차시의 myCobot 280 DH 표, 4장 16차시의 `xquat`).
- 데나빗-하텐버그: 세트의 원고와 빌드에 "하텐베르크"가 더 남아 있지 않습니다(`R/en/glossary.md`에는 이 낱말이 없음).
- `R/published.json`: `wiki`, `materials`, `linalg`가 `url`, `file`, `published`를 지켰고 `site_path`가 맞습니다.
- 저장소 키: 사이트의 같은 출처에서 쓰는 `localStorage` 키는 `robot-site-theme`와 꺼내는 순서의 `kkeonaeneun.v1`뿐이라 겹치지 않습니다.
- headless Edge: `node check_site.js <스크래치> linalg wiki materials trainer` ALL CHECKS PASSED(사이트 안 링크 26개, 새 탭 링크 45개). `materials`를 첫 키로 한 실행도 통과했습니다(테마 전달 네 경우, 딥 링크). 스크린숏(400px와 1280px, 밝은 테마와 어두운 테마의 위키, 자료실, 꺼내는 순서, 노름과 랭크, 테마 표시 두 장)을 보았습니다.

### 남은 것

- 막대 너비 스크립트(`nav.fit_script()`)는 불러올 때 한 번만 잽니다. 위키와 자료실의 몸체 여백은 `max(16px, env(safe-area-inset-*))`라서, 노치가 있는 휴대폰을 가로로 돌리면 막대가 창 너비를 다 덮지 못할 수 있습니다. 고치면 하위 페이지를 모두 다시 게시해야 하므로, 다음에 키트를 고치는 단계에서 `resize`에도 다시 재게 합니다.
- 자료실은 이제 "다른 사람과 공유하지 마십시오"라고 적습니다. 사이트 하나에 모든 페이지가 들어 있으므로, 사이트를 공유하면 자료실도 함께 공유됩니다. 학습자가 알아야 합니다.
- 위키와 자료실의 본문은 3장 페이지를 "2일차 기구학"이라 부릅니다. 사이트 내비게이션은 "3장 손끝과 관절 사이"입니다. 두 페이지 원고의 낱말이라 이 단계에서는 고치지 않았습니다.

## lab:ch4:check (2026-11-27 03:05)

- 실험실 키트의 재생 카메라를 고쳐(`R/lab/engine.js`, `R/lab/player.js`, 자세한 것은 `R/ch4/STATE.md`) 4장을 다시 빌드하고 `build_site.py ch4`를 돌렸습니다. `read`(판 `1795714352-520d`)와 `list_files` 뒤에 판 6(version id `1795716214-1755`)으로 게시했습니다. 보낸 파일은 `index.html`(file_path, 바뀌지 않음: 게시본에서 뼈대를 떼면 `out/index.html`과 같음)과 `ch4/index.html`(449,703바이트, sha256 `74001da8…`)입니다. 게시본과의 차이는 키트 코드 45줄뿐이고 모두 읽었습니다. 게시 뒤 `list_files`: 파일 42개, `ch4/index.html`의 크기와 sha256이 `out/`과 같고 나머지 41개는 판 5와 같습니다.

## lab:day2 (2026-11-27 03:50)

3장 손끝과 관절 사이를 사이트에 넣었습니다(`day2/index.html`). 페이지에는 슬라이드 6~8차시의 내용(차시 목표와 정리, 직접 실행 과제의 답, 수렴 그림, 3.9절과 3.10절)과 절마다 강의 코드 실험실 블록이 더해졌습니다. 자세한 것은 `R/lab/STATE.md`의 lab:day2입니다.

- `pages.json`: `day2`의 `assets`를 `robotics/day2/page/web_files.json`으로, `joined`를 `true`로 바꿨습니다. `web_files.json`은 `day2/page/build.py`가 두 빌드 때마다 쓰는 웹 판 보조 파일 목록입니다(그림 8개 `img/`, 실험실 기록 2개 `lab/`, 맨 앞의 `_about` 키는 `page_assets`가 건너뜀). Pyodide 목록인 `publish_files.json`은 그대로입니다.
- `links.json`: 함께 보기 4개를 더했습니다. 3.9절에서 4장 13차시(MJCF), 14차시(mj_forward 규칙), 15차시(Renderer)로, 3.10절에서 노름과 랭크 12절로 갑니다. 모두 68개입니다. 새 절 id `s39`, `s310`은 `anchors.py`가 읽었습니다.
- `check_site.js`: `ACTIONS`에 `day2`를 더했습니다(범위 입력이 있는 위젯 9개, DH 표와 역기구학 삼각형의 미리 정한 값 단추, 재생 하나). 특이점 위젯의 첫 슬라이더(어깨)는 일부러 det J를 바꾸지 않으므로 팔꿈치 슬라이더(`#sg-t2`)를, 관절 한계 위젯은 반복 보기 슬라이더(`#lm-k`)를 움직입니다.
- `out/index.html`은 3장으로 가는 링크 10개가 원래 주소(새 탭)에서 `day2/index.html#...`로 바뀌고 `BUILT_JOINED`에 `day2`가 들어간 것만 다릅니다(태그 단위 비교). 게시 전 판(`1795716214-1755`)에서 뼈대를 뗀 것은 이 단계를 시작할 때의 `out/index.html`과 바이트까지 같았습니다.
- 검사: `see_also.py` OK 68, `test_site.py` 1584개 확인 ALL CHECKS PASSED, `node check_site.js <폴더> day2 ch4 trainer linalg materials wiki` ALL CHECKS PASSED(사이트 안 링크 81, 새 탭 링크 38, 테마 전달과 딥 링크는 day2로). 마지막 글자 고침 뒤에 `day2`만 다시 돌려 ALL CHECKS PASSED. 스크린숏을 보았습니다.
- 게시: `read`(판 `1795716214-1755`, 파일 42개)와 `list_files` 뒤에 판 7(version id `1795719037-c6c6`)로 게시했습니다. 보낸 파일: `index.html`(file_path), `day2/index.html`(387,346바이트, sha256 `096835c5…`), `day2/img/` 8개, `lab/rec/03-kinematics/` 2개, `site.json`(175바이트, `3bb07fac…`). 보낸 HTML 두 개는 끝까지 읽었습니다(긴 줄은 태그 앞에서 나눈 읽기 사본, 나눈 곳을 빼면 원본과 같음을 스크립트로 확인). `capabilities`는 넘기지 않았습니다. 게시 뒤 `list_files`: 파일 53개, 보낸 11개의 크기와 sha256이 `out/`과 같고 나머지는 판 6과 같습니다. `index.html`(155,447바이트)은 `read_file`로 받아 게시 뼈대 + `out/index.html` + 끝맺음과 같음을 확인했습니다.
- 3장의 원래 artifact(`56aeb32c-…`)에는 게시하지 않았습니다. `R/published.json`의 `day2`에 `updated` 2026-11-27과 `site_path`를 적었습니다.
- 남은 것: 색인(주 페이지)의 실험실 번호는 아직 색인 안의 실험실 묶음으로 갑니다. 색인을 다시 만들 때 `day2/index.html#lab-03-...`로 바로 보낼 수 있습니다. 보는 화면에서 하위 페이지의 그림, 재생 기록 `fetch`, three.js `import()`가 되는지는 학습자가 열어 봐야 압니다.

## lab:day2:check (2026-11-27 04:15)

- 게시본(판 `1795719037-c6c6`)과 `out/`이 같음을 확인했습니다. 그 뒤 3장 8차시 학습 목표 상자의 범위를 교안 29쪽대로 "3.7 ~ 3.11절"로 고쳐 `out/day2/index.html`만 바뀌었습니다(sha256 `5a15b069…`). **아직 게시하지 않았습니다.** 다음 게시 때 `day2/index.html`을 함께 보내야 합니다. 자세한 것은 `R/lab/STATE.md`의 lab:day2:check입니다.
- `build_site.py`를 키 없이 돌리면 합류한 모든 페이지가 다시 만들어집니다. 지금 다시 만들면 ch4, linalg, materials, trainer, wiki의 3장 링크가 새 탭 링크에서 사이트 안 링크로 바뀌어 게시본과 달라집니다(보는 순간 `site.json`이 고쳐 주므로 동작은 같습니다). 이번에는 그 다섯 파일을 게시본으로 되돌려 `out/`을 게시본과 맞춰 두었습니다.

## lab:ch6 (2026-11-27 05:05)

6장 URDF와 시각화를 사이트에 넣었습니다(`ch6/index.html`, 그림 18장과 `widgets.js`는 `ch6/` 옆, 재생 기록 4개는 `lab/rec/06-urdf/`). 페이지에 더한 교안 내용과 실험실 블록은 `R/ch6/STATE.md`의 lab:ch6에 있습니다.

- **색인 다시 만들기:** site:refs의 메모대로 6장을 넣는 이 단계가 색인을 다시 만들었습니다. `R/course-index/gen_data.py`(`UPDATED`만 2026-11-27로. `TODAY`는 2026-11-26 그대로입니다. `build.py`가 "오늘"인 수업일 하나를 요구하고, 수업 정리의 마지막 수업일이 11-26입니다)와 `build.py`를 돌렸습니다. 데이터에서 바뀐 것은 ch6과 ch7이 게시됨(차시마다 자습 링크), 3장의 새 절 s39와 s310, 7장 영문 코드 폴더뿐이었습니다(다시 만들기 전 data.json과 항목 단위로 비교). `build.py`의 출처 목록에서 "6장과 7장 자습 페이지는 만드는 중입니다" 줄은 이제 게시되지 않은 페이지가 있을 때만 나옵니다. 그래서 주 페이지의 6장 링크는 사이트 안(`ch6/index.html#s24` 등)으로, 7장 링크는 원래 주소(새 탭)로 갑니다. "6장 자습 제작 중", "7장 자습 제작 중" 표시는 없어졌습니다.
- **합류:** `pages.json`에서 `ch6.joined`를 true로, `anchors.py`(ch6에 `day-map`, `terms-slides`가 더해짐, 다른 페이지는 그대로), `see_also.py` OK 68, `build_site.py ch6`(주 페이지와 ch6만 다시 만듦, 함께 보기 상자 5개, `LabKit.boot`의 base가 `../lab/`로). `out/site.json`의 joined에 ch6이 들어갔습니다.
- **check_site.js:** `ACTIONS`에 ch6을 더했습니다(위젯 8개는 `R/ch6/page/check_widgets_eval.js`와 같은 조작, 재생 하나). `node check_site.js <폴더> ch6 day2 ch4 trainer linalg materials wiki` ALL CHECKS PASSED(사이트 안 링크 110, 새 탭 링크 31). 마지막 글자 고침 둘(색인의 출처 줄, 6장 용어 사전의 rad 뜻) 뒤에 `ch6`만 다시 돌려 ALL CHECKS PASSED(테마 전달 네 경우와 딥 링크는 ch6으로). `test_site.py` 1878개 확인 ALL CHECKS PASSED. `R/lab/check_lab_page.js --serve ../../site/out ch6/index.html`과 `--csp`도 OK.
- **게시:** `read`(판 `1795719037-c6c6`, 파일 53개)와 `list_files` 뒤에 판 8(version id `1795723418-7201`)로 게시했습니다. 보낸 파일: `index.html`(file_path, `out/index.html` 162,194바이트), `ch6/index.html`(518,269바이트, sha256 `51d43a6e…`), `ch6/img/` 18장, `ch6/widgets.js`(52,007바이트), `lab/rec/06-urdf/` 4개, `site.json`(185바이트, `e8609b7c…`). 보낸 HTML 둘은 끝까지 읽었습니다(긴 줄을 태그 앞에서 나눈 읽기 사본, 나눈 곳을 빼면 원본과 같음을 스크립트로 확인, 읽은 뒤 바뀐 두 줄은 diff로 확인). `capabilities`는 넘기지 않았습니다. 게시 뒤 `list_files`: 파일 77개, 보낸 25개의 sha256이 `out/`과 같고, `index.html`(162,740바이트, `a4f00160…`)은 게시 뼈대 + `out/index.html` + 끝맺음과 같습니다. 나머지 51개는 판 7과 같습니다.
- **보내지 않은 것:** lab:day2:check가 고친 `out/day2/index.html`(교안 29쪽 "3.7 ~ 3.11절")은 이번에도 보내지 않았습니다. 이 단계의 게시 목록에 없고, 보내려면 387KB를 끝까지 읽어야 합니다. 다음 게시 단계가 함께 보내야 합니다.
- **남은 것:** 보는 화면에서 `ch6/widgets.js` 보조 스크립트가 실행되는지(4장과 3장은 스크립트를 모두 페이지 안에 넣음), 재생 기록 `fetch`와 three.js `import()`가 되는지는 학습자가 사이트를 열어 확인해야 합니다. 색인의 실험실 번호를 `ch6/index.html#lab-06-...`로 바로 보내는 일은 아직입니다.

## lab:ch6:check (2026-11-27 05:29)

- 게시본(판 `1795723418-7201`, 파일 77개)과 `out/`이 같음을 확인했습니다(`day2/index.html`만 다름, 위 lab:day2:check). 그 뒤 6장 교안 5쪽 그림의 차시 표시와 설명을 고쳐 `out/ch6/index.html`만 바뀌었습니다(518,794바이트, sha256 `66468360…`). **아직 게시하지 않았습니다.** 다음 게시 단계는 `ch6/index.html`과 `day2/index.html`을 함께 보내야 합니다. 자세한 것은 `R/ch6/STATE.md`의 lab:ch6:check입니다.

## lab:ch5 (2026-11-27 06:23)

5장 ROS 2 기초를 사이트에 넣었습니다(`ch5/index.html`, 그림 1장은 `ch5/img/`). 페이지에 더한 교안 내용과 실험실 블록은 `R/ch5/STATE.md`의 lab:ch5에 있습니다. 5장에는 재생과 실험 장면이 없어 새 실험실 파일은 없습니다.

- **합류:** `pages.json`에서 `ch5.joined`를 true로 바꾸고 `anchors.py`(ch5 앵커 14개: `day-map`, `terms-slides`, `appendix-b`가 더해짐, 다른 페이지는 그대로), `see_also.py`, `build_site.py ch5`(주 페이지와 ch5만 다시 만듦, 함께 보기 상자 4개)를 돌렸습니다. `out/site.json`의 `joined`에 ch5가 들어갔습니다.
- **함께 보기:** `links.json`에 5장에서 나가는 링크 5개를 더했습니다(전에는 21차시에서 사다리로 가는 하나뿐). 19차시에서 7장 24차시(50Hz 제어 고리), 22차시에서 6장 27차시(시간을 기억하는 tf2 버퍼)와 4장 17차시(timestep과 실제 시간보다 몇 배 빠른 시뮬레이션), 23차시에서 6장 26차시(launch 파일로 팔 모델 띄우기)와 4장 16차시(position 액추에이터의 kp)입니다. 두 끝의 노트 절을 읽고 골랐습니다. 모두 73개, `see_also.py` OK. 다른 페이지에서 5장으로 오는 링크는 더하지 않았습니다(그 페이지를 다시 게시해야 하므로).
- **주 페이지:** `out/index.html`은 5장으로 가는 링크 18개가 원래 주소(새 탭)에서 `ch5/index.html#...`로 바뀌고 `BUILT_JOINED`에 ch5가 들어간 것만 다릅니다(게시 전 판에서 뼈대를 뗀 것과 태그 단위 비교, 그 판은 이 단계를 시작할 때의 `out/index.html`과 바이트까지 같았음). 160,773바이트.
- **check_site.js:** `ACTIONS`에 ch5를 더했습니다(위젯 10개: 범위 입력 넷은 `slide`, 단추 다섯은 `click`, 로그 수준 선택 상자는 새 `pick`과 `value`). `node check_site.js <폴더> ch5 day2 ch4 ch6 trainer linalg materials wiki` ALL CHECKS PASSED(사이트 안 링크 130, 새 탭 링크 28, 테마 전달 네 경우와 딥 링크는 ch5로). `test_site.py` 1984개 확인 ALL CHECKS PASSED. `R/lab/check_lab_page.js --serve ../../site/out ch5/index.html`과 `--csp`도 OK.
- **게시:** `read`(판 `1795723418-7201`, 파일 77개, 뼈대를 뗀 주 페이지가 이 단계 전 `out/index.html`과 같음)와 `list_files` 뒤에 판 9(version id `1795728156-50ce`)로 게시했습니다. 보낸 파일: `index.html`(file_path), `ch5/index.html`(404,682바이트, sha256 `b41fa4d4…`), `ch5/img/ros_point_robot.png`(134,954바이트, `d5878126…`), `site.json`(195바이트, `48526ad2…`). 보낸 HTML 둘은 끝까지 읽었습니다(긴 줄을 태그 앞에서 나눈 읽기 사본, 나눈 곳을 빼면 원본과 같음을 스크립트로 확인). `capabilities`는 넘기지 않았고, 갤러리 설명(description)을 한 문장으로 적었습니다. 게시 뒤 `list_files`: 파일 79개, 보낸 4개의 크기와 sha256이 `out/`과 같고(`index.html` 161,319바이트 `54a88225…` = 게시 뼈대 + `out/index.html` + 끝맺음), 나머지 75개는 판 8과 같습니다.
- **보내지 않은 것:** lab:day2:check의 `out/day2/index.html`과 lab:ch6:check의 `out/ch6/index.html`은 이번에도 보내지 않았습니다(이 단계의 게시 목록 밖이고, 보내려면 두 파일 약 900KB를 끝까지 읽어야 함). 게시본은 여전히 고치기 전 판입니다.
- **headless Edge:** 이 단계가 띄운 Edge는 모두 닫혔습니다. 이전 단계들이 남긴 headless Edge 53개(프로세스 106개, 스크래치의 `ch5/`, `ch6page/`, `ch7chk*/`, `labcore/`, `chk/`, `chk-day2/`, `labch6/` 등)는 그대로 있습니다. 닫으려 했으나 이 세션의 권한 검사가 막았습니다. 검사가 느려지는 원인이 될 수 있습니다.

## lab:ch7 (2026-11-27 07:27)

7장 하드웨어: 서보, 센서, 직렬 통신을 사이트에 넣었습니다(`ch7/index.html`, 그림 6장과 `widgets.js`는 `ch7/` 옆). 페이지에 더한 교안 내용과 실험실 블록은 `R/ch7/STATE.md`의 lab:ch7에 있습니다. 7장에는 재생과 실험 장면이 없어 새 실험실 파일은 없습니다. 이제 사이트에 합류하지 않은 페이지는 없습니다(사다리는 따로, 실험실 사본은 링크만).

- **합류:** `pages.json`에서 `ch7.joined`를 true로 바꾸고 `anchors.py`(ch7 앵커 11개에서 14개: `day-map`, `uart-wave`, `terms-slides`가 더해짐, 다른 페이지는 그대로), `see_also.py`, `build_site.py ch7`(주 페이지와 ch7만 다시 만듦, 함께 보기 상자 4개)를 돌렸습니다. `out/site.json`의 `joined`에 ch7이 들어갔습니다.
- **함께 보기:** `links.json`에 23차시에서 3장 3.5(야코비안)로 가는 링크 하나를 더했습니다. 영점이 어긋날 때 손끝이 빗나가는 거리(팔 길이 × 각도 오차)를 자세와 관절마다 넓힌 것이 야코비안이라는 연결이고, 3장 3.5절의 첫 문단("같은 어깨 1도라도 팔을 접으면 손끝이 조금, 펴면 많이 움직입니다")을 읽고 골랐습니다. 모두 74개, `see_also.py` OK. 22차시에서 나가는 링크는 맞는 목적지를 찾지 못해 더하지 않았습니다.
- **주 페이지:** `out/index.html`(158,740바이트)은 7장으로 가는 링크 20개가 원래 주소(새 탭)에서 `ch7/index.html#...`로 바뀌고 `BUILT_JOINED`에 ch7이 들어간 것만 다릅니다(태그 단위 비교). 게시 전 판(`1795728156-50ce`)에서 뼈대를 뗀 것은 이 단계를 시작할 때의 `out/index.html`과 바이트까지 같았습니다.
- **check_site.js:** `ACTIONS`에 ch7을 더했습니다(위젯 15개: 범위 입력 12개는 `slide`, 단추 셋은 `click`, `R/ch7/page/check_widgets_eval.js`와 같은 요소). `node check_site.js <폴더> ch7 ch6 ch5 ch4 day2 trainer linalg materials wiki` ALL CHECKS PASSED(사이트 안 링크 154, 새 탭 링크 19, 테마 전달 네 경우와 딥 링크는 ch7로, ch7 위젯 15개 모두 반응, 수식 402개 오류 0). 7장 용어 표를 고친 뒤 `ch7`만 다시 돌려 ALL CHECKS PASSED. `test_site.py` 2108개 확인 ALL CHECKS PASSED. `R/lab/check_lab_page.js --serve ../../site/out ch7/index.html`과 `--csp`도 OK.
- **게시:** `read`(판 `1795728156-50ce`, 파일 79개)와 `list_files` 뒤에 판 10(version id `1795732009-af86`)으로 게시했습니다. 보낸 파일: `index.html`(file_path), `ch7/index.html`(422,627바이트, sha256 `918cd8c6…`), `ch7/widgets.js`(65,281바이트, `c4c0f69d…`), `ch7/img/` 6장, `site.json`(205바이트, `763d056a…`). 보낸 HTML 둘은 끝까지 읽었습니다(긴 줄을 태그 앞에서 나눈 읽기 사본, 나눈 곳을 빼면 원본과 같음을 스크립트로 확인, 읽은 파일과 보낸 파일의 sha256이 같음). `capabilities`는 넘기지 않았습니다. 게시 뒤 `list_files`: 파일 87개, 보낸 10개의 크기와 sha256이 `out/`과 같고(`index.html` 159,286바이트 `541b3eb9…` = 게시 뼈대 + `out/index.html` + 끝맺음), 나머지 77개는 판 9와 같습니다.
- **보내지 않은 것:** lab:day2:check의 `out/day2/index.html`과 lab:ch6:check의 `out/ch6/index.html`은 이번에도 보내지 않았습니다(이 단계의 게시 목록 밖). 게시본은 여전히 고치기 전 판입니다.
- **남은 것:** 보는 화면에서 `ch7/widgets.js` 보조 스크립트가 실행되는지는 6장과 같이 학습자가 사이트를 열어 봐야 압니다. 색인의 실험실 번호를 `ch7/index.html#lab-07-...`로 바로 보내는 일은 아직입니다. 이 단계도 headless Edge를 모두 `Browser.close`로 닫았습니다(`check_page.js`는 `edge.kill()`만 함). 이 PC에는 msedge 프로세스가 430개 남아 있습니다(학습자가 쓰는 Edge가 섞여 있을 수 있어 건드리지 않음).

## site:guide (2026-11-27 08:15)

혼자 푸는 사다리는 site:core의 결정대로 제 주소(`guide_url`)에 따로 남고, 사이트와는 내비게이션 막대와 딥 링크로 묶었습니다(3b 길). 사이트 파일은 바꾸지 않았고 사이트에 다시 게시하지 않았습니다. 사이트의 막대와 페이지 목록은 이미 사다리의 원래 주소를 새 탭으로 엽니다.

### 기준선

- 고치기 전에 `build.py`와 `node smoke.js`를 돌렸습니다. `honja.html`, `preview.html`, `page_script.js`가 빌드 전과 바이트까지 같았고 `all checks passed`였습니다. `honja.html`과 JSON 다섯 개, `page.template.html`은 `G/edge-published/`의 사본과 바이트까지 같았습니다. 설명할 차이는 없었습니다.
- 게시본: `read`로 받은 판 `1794955073-f2da`(216,029바이트)는 게시 뼈대(530바이트) + `"\n"` + `honja.html`(줄바꿈 CRLF 그대로) + `"\n</body></html>"`과 같았습니다. 저장된 기능 선언은 `db`, `user`입니다.
- 고치기 전에도 `check_robotics.py`는 실패했습니다. lab:day2가 `R/day2/notes.md`의 "3.8절에서 멈췄습니다" 문장을 고쳤고, 3장 페이지에 3.9절과 3.10절이 생겼기 때문입니다. `gen_robotics.py`도 같은 이유와 아래 해석기 문제로 멈췄습니다.

### 로봇까지 탭 (`gen_robotics.py`, `robotics.json`)

- **해석기:** 수업 저장소의 `.venv`는 2026-11-19부터 리눅스 환경이라 이 PC에서 돌지 않습니다. `gen_robotics.py --python <python.exe>`를 더했습니다. 스크립트는 그 해석기에 설치된 numpy, scipy, matplotlib, mujoco의 버전이 수업 저장소 `uv.lock`과 같은지(2.5.5, 1.18.1, 3.11.2, 4.0.1) 먼저 확인하고, `uv.lock`에 sympy와 control이 없는지도 봅니다. 이번에는 스크래치의 `venv314`(ch4/STATE.md의 방법으로 만든 환경, `uv venv --python 3.14` 뒤 `uv pip install mujoco==4.0.1 numpy==2.5.5 matplotlib==3.11.2 pillow==13.0.0 scipy==1.18.1`)를 썼습니다. 스크래치는 지워질 수 있으니 다음에는 같은 방법으로 다시 만듭니다.
- **수업 저장소 안에서 돌리지 않음:** 회전 함수 계산과 패키지 확인은 이제 임시 폴더에서 `-I`로 돌고, `rotation_tools.py`는 복사본을 씁니다. 전에는 수업 저장소 폴더를 현재 폴더로 삼아 돌았습니다.
- **바꾸지 않은 부분:** 강의 코드 폴더 40개의 항목(파이썬 파일 수, 추가 패키지 목록), 나중 폴더 28개, 원고와 Modern Robotics 문장, 1장과 2장 카드는 이전 `robotics.json`과 같습니다(항목 단위로 비교). 원고와 Modern Robotics 캐시를 읽은 날은 그대로 2026-11-17로 적습니다(`CACHE_ASOF`).
- **바꾼 부분:** 첫 문단(2026-11-26(목)까지 로봇 기초 과정에서 1장부터 7장까지, 로봇 추정과 제어 과정에서 8장, 11/23부터 11/26까지 오후 팀프로젝트), 3장 카드(다루는 것 3.1~3.10절, 슬라이드 예제에 b23_mujoco_check.py와 b25_draw_heart.py, 읽는 법은 수업 정리 문서의 "11/17 오후 2일차 교안 마무리"), 3권 목차 표의 표시(1장부터 8장까지 "수업 11/16" 같은 첫 수업일), Modern Robotics 표의 표시(배운 2장과 3장에 "수업에서 배움"), 강의 코드의 "지금" 묶음에 lec15_observability(8장 칼만 필터), 패키지 문장(이제 `pyproject.toml`, `uv.lock` 기준, 2026-11-27 확인), 수학 순서 문장(8장은 5번), 출처 문단. "2일차 복습 자료"(원래 artifact 셋으로 가는 링크)는 `study` 묶음으로 바꿨습니다: 장마다 수업 날짜(색인의 `data.json`과 같은 글), 사이트 페이지로 가는 딥 링크(`<색인 주소>#day2` 등), 실험실 블록과 예제 수(사이트용 페이지 파일에서 셈. 블록과 예제가 3장 11개와 30개, 4장 7개와 37개, 5장 5개와 26개, 6장 5개와 36개, 7장 5개와 30개), 사이트 페이지 목록(설명은 `pages.json`의 `summary`), 실험실과 영문 코드 설명.
- **화면:** 로봇까지 탭의 "지금 수업 진도"에 장별 표(장, 수업 날짜, 자습 페이지)와 사이트 링크를 넣었습니다. 자료 지도 탭의 카드는 "자습 사이트"입니다. 링크는 모두 새 탭입니다.
- **검사 고침:** `check_robotics.py`가 새 문장을 원자료와 맞춰 봅니다(수업 정리 문서, `data.json`, `pages.json`, 사이트 페이지의 실험실 수, 3장 원고 3.1~3.10절, 2일차 슬라이드 머리글). `smoke.js`의 로보틱스 검사도 새 구조로 바꿨습니다(76개).

### 내비게이션 막대 (`page.template.html`, `build.py`)

- 템플릿에 자리 표시 셋(`/*__SITE_NAV_CSS__*/`, `<!--__SITE_NAV__-->`, `<!--__SITE_NAV_SCRIPT__-->`)을 두고, `build.py`가 `SP/site/nav.py`를 불러 `nav.CSS`, `nav.nav_html("guide", pages, joined, "", external=True)` + `nav.fit_script()`, `nav.script("guide", ...)`로 채웁니다. 막대의 링크 12개는 모두 새 탭이고, 사이트 페이지는 `<색인 주소>#<key>`, 실험실 사본은 그 artifact 주소로 갑니다. 지금 페이지(사다리)는 `href="#"`입니다.
- `build.py`가 더 확인하는 것: `pages.json`이 사다리를 따로 두는지, 막대 링크가 모두 새 탭이고 artifact 주소인지, 합류한 페이지마다 딥 링크가 있는지, 정답 artifact id와 정답 파일 이름이 페이지에 없는지. `page_script.js`는 이제 데이터가 든 스크립트 하나만 뽑습니다(막대의 작은 스크립트 둘은 뺌). `preview.html`의 뼈대는 지금 게시 뼈대(`nav.RESET`)와 같게 바꿨습니다.

### 검사 (2026-11-27)

- `check_drills.py` ALL CHECKS PASSED, `check_materials.py` OK, `check_kakao.py` OK, `check_robotics.py` OK, `node smoke.js` all checks passed(76). `verify.py`, `check_ladder.py`는 `ladder.json`이 바뀌지 않아 돌리지 않았습니다.
- 사이트 쪽: `anchors.py`를 다시 돌려도 `anchors.json`이 그대로였고, `see_also.py` OK 74, `test_site.py` 2108개 ALL CHECKS PASSED입니다.
- `look.py robot --y 0`(밝은 테마, `--dark`)의 1280px와 400px 스크린숏을 보았습니다. 스크래치의 CDP 점검(`scratchpad/sguide/guide_check.js`)으로 오늘, 로봇까지, 자료 지도 탭을 1280px와 400px, 밝은 테마와 어두운 테마에서 열었습니다. 12가지 모두 콘솔 오류와 가로 스크롤이 없고, 막대가 창 너비를 덮고, 페이지 목록이 창 안에서 열리고 Escape로 닫혔습니다. 열린 페이지 목록과 자료 지도 탭의 자습 사이트 카드, 목차 표도 스크린숏으로 보았습니다.

### 게시 (2026-11-27 08:13 무렵)

- 게시 전: `read`(판 `1794955073-f2da`), 새 JSON과 `page.template.html`을 `edge-published/`와 비교해 차이를 모두 읽음(바뀐 JSON은 `robotics.json`뿐), 최종 `honja.html`(242,207바이트, sha256 `c4d91995…`)을 끝까지 읽음(긴 줄은 나눈 읽기 사본, 나눈 곳을 빼면 원본과 같음을 스크립트로 확인).
- 사다리 주소에 판 4(version id `1795734858-849e`)로 게시했습니다. `capabilities`는 넘기지 않았고 저장된 `db`, `user` 선언이 그대로 이어졌습니다. 게시 뒤 `read_file`로 받은 페이지(242,753바이트)가 게시 뼈대(530바이트) + `"\n"` + `honja.html` + `"\n</body></html>"`과 같았습니다.
- 게시한 JSON 다섯 개, `page.template.html`, `honja.html`을 `G/edge-published/`에 복사했습니다. `G/published.json`은 바꿀 칸이 없어 그대로입니다.

### 남은 것

- 보는 화면에서만 알 수 있는 것: 사다리의 링크가 여는 `<색인 주소>#ch4` 같은 딥 링크가 주 페이지까지 해시를 넘기는지(넘기지 않으면 색인 첫 화면이 열리고, 페이지 목록에서 옮겨 갈 수 있습니다), 계정 저장이 판 4에서도 이어지는지. 학습자가 사다리를 열어 문제 하나를 표시하고 새로 고쳐 보면 압니다.
- 방법 탭, 연습 탭, 사다리 7단계와 10단계, 그 밖의 링크의 "꺼내는 순서" 링크는 여전히 꺼내는 순서의 원래 artifact로 갑니다(그쪽 `localStorage` 설정이 이어지도록 그대로 둠). 막대에서는 사이트 안의 꺼내는 순서로 갑니다. 원래 artifact를 지울 생각이면 이 링크들을 사이트로 바꿔야 합니다.
- 데이터베이스를 쓰는 페이지라 갤러리 카드에 자동 그림이 없습니다. 학습자가 Share 메뉴에서 정할 수 있습니다.
- ruff: 고친 세 파이썬 파일에 남은 지적은 이전부터 있던 종류(줄 길이 88자, `open` 문맥 관리자, 묵시적 문자열 잇기 등)입니다.
- `SP/HANDOFF.md`는 이 단계의 쓰기 범위 밖이라 고치지 않았습니다. CLAUDE.md의 "`gen_robotics.py` stops at once" 문장은 이제 `--python`으로 풀린다는 내용으로 바꿔야 합니다.

## site:guide:check (2026-11-27 08:25)

site:guide가 한 일을 따로 확인했습니다. 고칠 것은 찾지 못했고, 아무것도 다시 게시하지 않았습니다.

### 확인한 것

- **게시본:** 사다리 주소의 `list_files`는 보조 파일이 없는 한 페이지(판 `1795734858-849e`)입니다. `read_file`로 받은 페이지(242,753바이트)가 게시 뼈대(530바이트) + `"\n"` + 지금의 `honja.html` + `"\n</body></html>"`과 바이트까지 같습니다. 뼈대는 사이트 주 페이지의 뼈대와 같습니다. `G/edge-published/`의 JSON 다섯 개, `page.template.html`, `honja.html`은 지금의 파일과 바이트까지 같습니다. 저장된 기능 선언(`db`, `user`)은 도구가 보여 주지 않아 직접 보지 못했습니다. `capabilities`를 넘기지 않았다는 기록만 있습니다.
- **고치기 전과의 차이:** site:guide가 시작할 때 남긴 사본(`scratchpad/sguide/orig/`)과 비교했습니다. JSON은 `robotics.json`만 바뀌었습니다. `page.template.html`의 차이는 막대 자리 표시 셋과 로봇까지 탭, 자료 지도 탭의 표시 코드뿐입니다. 바뀐 줄을 모두 읽었습니다.
- **로봇까지 탭의 새 사실:** 첫 문단, 장별 수업 날짜, 3권 목차 표의 첫 수업일(1장부터 8장까지)은 `course-index/data.json`의 `chapters`와 `days`와 같습니다. 3장 카드의 3.9절, 3.10절 제목은 원고 캐시(`G/web/vol3/03-kinematics.md`)와 같고, "6차시부터 8차시까지 3장, 9차시와 10차시에 4장"은 `data.json`의 2일차 교안 차시(8차시는 3.7~3.11)와 같습니다. "11/17 오후 2일차 교안 마무리"는 수업 정리 문서 8행과 같습니다. b23 설명(관절 각도 100개, 차이 1e-15 미만)은 `en/03-kinematics/b23_mujoco_check.py`와 출력(가장 큰 차이 8.9e-16)과 같고, b25 설명(점마다 세 번)은 코드의 `range(3)`과 같습니다. 패키지 문장은 수업 저장소 `pyproject.toml`과 `uv.lock`(numpy 2.5.5, scipy 1.18.1, matplotlib 3.11.2, mujoco 4.0.1, sympy와 control 없음)과 같습니다. 실험실 블록과 예제 수(3장 11과 30, 4장 7과 37, 5장 5와 26, 6장 5와 36, 7장 5와 30)는 `out/`의 페이지와 게시된 `day2`, `ch6` 페이지에서 다시 세어 같았습니다. 바뀐 글에 줄표, 느낌표, "아니라", 해요체가 없습니다. 정답 artifact id, `edge-solutions`, `solutions.py`, `crosscheck`, `verify.py`, 지우는 4장 사본 id, `members`는 페이지에 없습니다.
- **다시 만들기:** `gen_robotics.py --python scratchpad/venv314/Scripts/python.exe`로 `robotics.json`을 다시 만들어 바이트까지 같았습니다. 그 뒤 수업 저장소에 새 파일이 생기지 않았습니다.
- **검사:** `check_drills.py` ALL CHECKS PASSED, `check_materials.py` OK, `check_kakao.py` OK, `check_robotics.py` OK, `build.py`로 다시 빌드해도 `honja.html`이 그대로, `node smoke.js` all checks passed.
- **막대와 딥 링크:** 막대 링크 13개(주 페이지, 사이트 페이지 9개는 `<색인 주소>#<key>`, 사다리는 `href="#"`, 꺼내는 순서는 `#trainer`, 실험실 사본은 그 주소)가 모두 새 탭입니다. `out/`을 http로 내주고 주 페이지를 `#day2`, `#ch4`, `#ch5`, `#ch6`, `#ch7`, `#wiki`, `#materials`, `#linalg`, `#trainer`로 열면 모두 그 페이지의 `index.html`로 옮겨 갔고, `#guide`는 주 페이지에 남았습니다. 게시된 `site.json`의 `joined`에 아홉 페이지가 모두 있습니다.
- **headless Edge:** `scratchpad/sguide/chk2.js`로 로봇까지 탭과 오늘 탭을 1280px와 400px에서, OS 밝음과 어두움, 그리고 `data-theme` 표시(밝은 OS에 어두운 표시, 어두운 OS에 밝은 표시)로 열었습니다. 16가지 모두 콘솔 오류와 가로 스크롤이 없고, 막대가 창 너비를 덮고, 바탕과 막대의 밝기가 테마를 따릅니다. 스크린숏을 눈으로 확인했습니다.

### 남은 것

- site:guide의 남은 것(딥 링크 해시가 보는 화면에서 주 페이지까지 가는지, 판 4에서 계정 저장이 이어지는지, 본문의 꺼내는 순서 링크, CLAUDE.md의 `gen_robotics.py` 문장)은 그대로입니다.
- 사다리 페이지의 막대 스크립트에는 사이트 페이지들의 원래 주소 표(`PAGES`)가 들어 있습니다. 외부 모드에서는 쓰이지 않습니다.

## site:index (2026-11-27 08:36)

주 페이지(수업 색인)를 사이트의 중심으로 마무리하고 판 11(version id `1795736156-9fdc`)로 게시했습니다.

- **실험실 예제 링크:** `R/course-index/gen_data.py`가 `R/lab/data/lessons.json`의 `anchor`로 사이트 페이지(`pages.json`에서 사이트 안에 있는 페이지의 `source`)를 훑어, 예제를 보여 주는 페이지를 찾습니다. 그런 예제는 색인의 실험실 절에서 첫 링크가 그 블록(`<key>/index.html#lab-...`, 링크 글은 "3장 자습" 등)이고, 둘째 링크가 "내 컴퓨터"(`http://localhost:8000/#<경로>`)입니다. 자습 페이지에 없는 예제(8장 25개)는 "내 컴퓨터" 링크 하나입니다. 사본에 있는 예제 184개 가운데 159개(3장 30, 4장 37, 5장 26, 6장 36, 7장 30)가 사이트 페이지에 있습니다. 링크는 데이터에서 원래 주소 + 앵커로 적고, `build_site.py`의 `rewrite_links`가 사이트 링크로 바꿉니다(합류 스크립트가 그대로 동작).
- **새 검사(`gen_data.py`):** `lessons.json`이 색인과 같은 zip(바이트 수와 sha256)에서 만들어졌는지, 한 예제가 두 페이지에 나오지 않는지, 페이지가 보여 주는 예제가 zip 목록에 있는지 확인하고 아니면 멈춥니다. 교안 검사(PDF가 바뀌면 멈춤)는 그대로입니다. `build.py`는 여전히 정답 페이지 주소를 거부합니다(사본 data.json에 그 주소를 넣어 확인).
- **실험실 artifact 링크:** 실험실 절의 "Claude artifact로 열기" 상자는 예전 대화 공유 링크 대신 페이지 목록의 "강의 코드 실험실 (사본)" 항목(`#site-page-labcopy`)을 가리킵니다. 그래서 본문에서 실험실 artifact로 바로 가는 링크는 페이지 목록의 한 곳입니다(맨 위 막대의 페이지 목록에도 있음). `pages.json`의 `labcopy` 요약 앞에 "강의 코드 실험실의 artifact 판입니다."를 더했습니다.
- **그 밖의 글:** 머리말에 "자습 페이지는 사다리를 빼고 모두 이 사이트 안에 있습니다.", 실험실 절 설명에 두 링크의 뜻, 장마다 "모두 자습 페이지에 있음" 표시, 출처 목록에 예제 링크를 찾은 방법 한 줄. 그 밖의 자료에 노름과 랭크 페이지(`linalg`)를 더했고, 사다리 설명의 탭 이름을 지금 이름인 "로봇까지"로 고쳤습니다.
- **검사:** `gen_data.py` OK(교안 15, 수업일 9, 장 8, 예제 184 가운데 159가 사이트에), `build.py` OK(236개 claude.ai 링크), `build_site.py index`, `test_site.py` 2589개 확인 ALL CHECKS PASSED, `node check_site.js <폴더> ch4` ALL CHECKS PASSED. `node ../ch5/page/check_page.js course-index.html <폴더> 0 search_eval.js`: 1280px와 400px, 밝은 테마와 어두운 테마에서 콘솔 오류와 가로 스크롤 없음, 찾기 결과 칼만 19, qos 4, b15_position_kp 1, 11/24 18, p.45 3, 없는 말 0(빈 결과 안내가 보임). 400px에서 넓은 것은 교안 표뿐이고 표 자체의 가로 스크롤 상자 안에 있습니다. 주 페이지의 사이트 링크 183개(서로 다른 것)의 앵커가 `out/`의 페이지와 게시본의 `day2`, `ch6`, `ch7`에 모두 있습니다(정적 확인). http로 띄운 사이트 사본에서 새 링크 11개(실험실 블록 5, 차시 절 5, `#site-page-labcopy`)를 눌러 모두 그 페이지와 앵커가 열림을 확인했습니다(`scratchpad/sindex-follow.js`). 실험실 절과 페이지 목록의 스크린숏을 1280px와 400px, 밝은 테마와 어두운 테마에서 보았습니다. ruff: 고친 두 파이썬 파일 모두 깨끗합니다.
- **게시:** `read`(판 `1795732009-af86`, 파일 87개)와 `list_files` 뒤에 `out/index.html`(226,931바이트)만 file_path로 보냈습니다. 보조 파일은 보내지 않았습니다. 보낸 HTML은 긴 줄을 태그 앞에서 나눈 읽기 사본으로 끝까지 읽었습니다(나눈 곳을 빼면 원본과 같음을 스크립트로 확인). `capabilities`는 넘기지 않았습니다. 게시 뒤 `list_files`: 파일 87개, `index.html` 227,477바이트(sha256 `7bf2e858…`)가 게시 뼈대 + `"\n"` + `out/index.html` + `"\n</body></html>"`과 같고, 나머지 86개는 판 10과 같습니다.
- **보내지 않은 것:** `out/day2/index.html`(lab:day2:check), `out/ch6/index.html`(lab:ch6:check), `out/ch7/index.html`(lab:ch7 게시 뒤 07:36에 바뀜)은 게시본과 다르지만 이번에도 보내지 않았습니다(이 단계의 게시 목록 밖이고 셋 합쳐 약 1.3MB를 끝까지 읽어야 함). 주 페이지가 링크하는 앵커는 세 게시본에 모두 있습니다.
- `R/published.json`의 `index.updated`는 2026-11-27 그대로입니다.

## site:review (2026-11-27 08:45)

사이트 전체를 점검했습니다. 결과는 `REVIEW.md`에 있습니다. 게시하지 않았습니다(살아 있는 판은 판 11 `1795736156-9fdc` 그대로).

- `R/en/glossary.md` 5장 `tick` 줄 비고의 금지 구문을 고쳤습니다. 페이지에는 나오지 않는 줄입니다(5장 다시 빌드, 바이트까지 같음).
- `python build_site.py day2 ch6 ch7 index`를 돌렸습니다. `out/day2/index.html`은 386,979바이트(sha256 `f09ecea9…`), `out/ch6/index.html`은 518,428바이트(`4c25886a…`)가 되었습니다. 앞 점검 단계의 고침에 더해, 뒤에 합류한 5~7장으로 가는 링크가 빌드 때부터 사이트 안 링크가 된 것만 다릅니다. `out/ch7/index.html`(423,183바이트, `6062fd18…`), `out/index.html`, `publish_files.json`은 그대로입니다. `test_site.py` 2584개 확인 ALL CHECKS PASSED.
- 게시본과 다른 파일은 여전히 `day2`, `ch6`, `ch7`의 `index.html` 셋입니다. 다음 게시 단계가 보내야 합니다.

## site:linkA (2026-11-27 14:58)

3장(`day2`), 4장(`ch4`), 5장(`ch5`)의 사이트 사본을 다시 게시했습니다. 세 페이지는 이제 교안 슬라이드 링크, 차시별 슬라이드 줄, 합류한 모든 페이지로 가는 사이트 안 링크를 싣고 있습니다. 사이트는 판 16(판 id `1795758822-89c6`, 파일 223개)입니다. 이 단계는 14:17에 시작했습니다.

### 게시한 판

- 사이트 주소: `https://claude.ai/code/artifact/6bb4fdba-0d78-4ee1-a976-0da73773178a`. 게시 전 판은 15(판 id `1795754553-3dd6`, 파일 223개, 65,156,572바이트)였고, 게시 뒤 판은 16(판 id `1795758822-89c6`, 파일 223개, 65,234,875바이트)입니다. 게시한 때는 2026-11-27 14:54입니다.
- 보낸 것: `file_path`로 `SP/site/out/index.html`, `files`로 `day2/index.html`, `ch4/index.html`, `ch5/index.html`(지도 형식, `text/html`, 원본은 `SP/site/out`의 같은 경로). 다른 파일은 보내지 않았습니다. `capabilities`는 넘기지 않았고, 게시 뒤 목록에도 선언된 것이 없다고 나옵니다.

| 파일 | 판 15 | 판 16 | 판 16의 sha256 앞자리 |
| --- | --- | --- | --- |
| `day2/index.html` | 387,346바이트 | 403,324바이트 | `9e9033c320eabf60` |
| `ch4/index.html` | 449,703바이트 | 476,959바이트 | `d35018eb83fda2fd` |
| `ch5/index.html` | 404,682바이트 | 439,751바이트 | `e5ca3ab69c4a56f7` |
| `index.html` | 254,416바이트 | 254,416바이트 | `1a2088f6b62ccf6f` |

- 주 페이지는 바뀌지 않았습니다. 로컬 `out/index.html`(253,870바이트, `4bb61168aad490bc`)에 게시 뼈대를 붙인 것이 판 15의 주 페이지와 바이트까지 같고, 판 16에서도 크기와 sha256이 그대로입니다.
- 게시 뒤 `list_files`: 파일 223개입니다. 판 15의 목록과 견주면 위의 세 장 페이지만 다릅니다. 세 파일의 크기와 sha256 앞 32자리가 로컬 파일과 같습니다. 보내지 않은 파일 가운데 213개도 로컬 `out/`과 같습니다. 남은 6개는 아래 "남은 것"의 여섯 페이지입니다. 두 목록은 스크래치의 `linkA/list-<판 id>.txt`에 있고, 견준 스크립트는 `linkA/listing.py`입니다.

### 세 페이지에 새로 들어간 것

- `build_site.py`의 보고: `day2`는 슬라이드 링크 11개와 슬라이드 줄 3개, `ch4`는 12개와 8개, `ch5`는 5개와 5개입니다. 슬라이드 줄의 축소판은 차례로 39개, 73개, 111개입니다. 슬라이드 보기로 가는 링크는 줄 제목, 축소판, 실험실 블록의 슬라이드 링크를 합쳐 53개, 93개, 121개입니다.
- 게시되어 있던 판 11의 빌드와 태그 단위로 견주었습니다(스크래치의 `linkA/diff-<키>.txt`). 다른 곳은 슬라이드 줄과 그 CSS, 링크가 된 실험실 블록의 슬라이드 문구, 빌드 때부터 사이트 안 링크로 구운 링크, 합류 목록입니다. 3장에는 8차시 학습 목표의 "3.7 ~ 3.11절" 고침이 더해집니다(`REVIEW.md` 4절의 3장 항목). 그 밖의 본문은 같습니다.
- 세 페이지의 링크 가운데 claude.ai 주소로 가는 것은 사다리와 강의 코드 실험실 사본뿐입니다. 둘 다 사이트 밖에 두기로 한 artifact입니다. 합류한 페이지의 원래 주소는 `data-site-url` 속성에만 남아 있고, 새 탭으로 여는 사이트 링크는 없습니다.

### 다시 빌드한 것

- 단독 빌드는 5장만 다시 돌렸습니다(`R/ch5/page/build.py`). 입력인 `R/course-index/data.json`이 11:10 빌드 뒤인 13:24(decks:drop)에 바뀌었기 때문입니다. 결과 `ros2.html`(380,004바이트, sha256 `ecab9b93…`)은 전과 바이트까지 같습니다.
- 3장(`kinematics.web.html`)과 4장(`mujoco.html`)은 11:10 빌드 뒤에 바뀐 소스가 없어서 다시 빌드하지 않았습니다. 두 빌드는 `data.json`을 읽지 않습니다.
- `anchors.py`, `see_also.py`(OK: 74 links), `build_site.py day2 ch4 ch5`를 돌렸습니다. `out/`의 파일 223개는 돌리기 전과 sha256까지 같습니다. 게시한 파일은 decks 단계들이 만들고 검사한 바로 그 파일입니다.
- 바뀐 파일은 `anchors.json` 하나입니다(39,590바이트에서 39,702바이트). 주 페이지의 `slides` 앵커(교안 슬라이드 절)가 더해졌습니다. 08:10 뒤로 다시 만든 적이 없어 낡아 있었습니다. 게시하는 파일은 아닙니다.

### 검사 (2026-11-27)

- `test_site.py` 14,547개 확인 ALL CHECKS PASSED. `test_decks.py` 11,578개 확인 ALL CHECKS PASSED(슬라이드 링크 774개, 페이지 6개). decks:drop 때의 11,580개보다 2개 적은 까닭은 아래 "다음 단계가 알아야 할 것"에 있습니다.
- 페이지별 시험: 3장 `node test_math.js` 83 통과, 4장과 5장 `node test_widgets.js` 통과, `R/lab`의 `embed.py` OK, `node test_lab.js` 2346 통과.
- `node check_site.js <폴더> day2 ch4 ch5 --decks=basics2,mujoco,ros2`: ALL CHECKS PASSED(사이트 안 링크 58개, 새 탭 링크 7개). 1280px와 400px, 밝은 테마와 어두운 테마에서 콘솔 오류, 수식 오류, 가로 스크롤이 없고 위젯이 반응합니다.
- 슬라이드 줄과 슬라이드 링크는 스크래치의 `linkA/strips_check.js`로 같은 네 화면에서 보았습니다. `check_site.js`는 슬라이드 줄을 4장에서만 보기 때문입니다. 결과는 ALL CHECKS PASSED, 6,768개 확인입니다. 줄의 수와 제목과 쪽 범위가 `data.json`과 같은지, 축소판 892개(223개를 네 화면에서)의 링크와 스프라이트 칸이 교안 기록과 같은지 봅니다. 축소판 그림은 스프라이트의 그 칸과 픽셀로 견줍니다(319번: 밝은 1280px 화면에서는 223개 모두, 나머지 세 화면에서는 줄마다 처음과 끝). 링크 240개도 눌러 봅니다. 화면마다 줄 제목 16개, 줄의 마지막 축소판 16개, 실험실 블록의 슬라이드 링크 28개입니다. 슬라이드 보기가 그 쪽에서 멈추고, 그 쪽이 막대 아래에 보이고, 그림이 그려져 있습니다.
- 실험실 블록과 재생: `node check_lab_page.js --serve ../../site/out <키>/index.html <폴더>`를 세 페이지에 `--csp` 없이 한 번, 붙여서 한 번 돌렸습니다. 여섯 번 모두 OK입니다. 3장은 블록 11개, 예제 30개, 재생 2개와 장면 1개(b10)가 준비되고 캔버스 4개가 그려집니다. 4장은 블록 7개, 예제 37개, 재생 3개와 장면 2개(b15, b19)가 준비되고 캔버스 10개가 그려집니다. eval을 막으면 인라인 스크립트 길로 돕니다. 5장은 블록 5개, 예제 26개이고 3D 화면이 없습니다.
- 4장의 재생 22개는 스크래치의 `ch4check/allreplays.js`로 하나씩 열었습니다. 22개 모두 준비되고, 그림이 그려지고, 시간이 흐릅니다. 이 스크립트는 1로 끝났습니다. 스크립트의 임시 서버에 `favicon.ico`가 없어서 난 404 한 줄 때문이고, 페이지의 오류는 없습니다.
- 게시 뒤의 사이트를 흉내 낸 링크 검사(스크래치의 `linkA/linkcheck.py`): 새 `index`, `day2`, `ch4`, `ch5`와 게시본 그대로인 `ch6`, `ch7`, `wiki`, `materials`, `linalg`, `trainer`(판 15에서 받은 사본)를 함께 놓았습니다. 세 페이지의 상대 링크와 그림을 모두 따라가면 파일과 앵커가 다 있습니다. 다른 페이지에서 세 페이지로 오는 링크(주 페이지 274개, 6장 14개, 7장 12개, 위키 21개, 자료실 12개, 노름과 랭크 13개, 꺼내는 순서 4개)의 앵커도 새 빌드에 모두 있습니다. 게시본에 있던 `id`(97개, 92개, 108개)는 하나도 없어지지 않았습니다.
- 본 그림: `check_site.js`의 3장 맨 위(1280px 밝은 테마, 400px 어두운 테마), 4장 슬라이드 줄(1280px 밝은 테마, 400px 어두운 테마), 5장 맨 위(400px 밝은 테마, 1280px 어두운 테마), 함께 보기 상자 둘, 슬라이드 보기 둘(`mujoco` 25쪽, `ros2` 57쪽). `strips_check.js`의 3장과 5장 슬라이드 줄의 처음과 끝(1280px 밝은 테마와 어두운 테마, 400px 밝은 테마). 실험실 화면 넷(3장 첫 블록, 4장 b15 장면 400px 어두운 테마, 5장 20차시 블록 1280px 어두운 테마, 4장 b23 재생). 모두 표시와 맞습니다.

### 게시 전에 읽은 것

- 보낸 HTML 네 개(약 1.57MB)를 처음부터 끝까지 읽었습니다. 긴 줄이 많아서 읽기 사본으로 읽었습니다(스크래치의 `linkA/make_reading.py`). 사본은 29,000바이트 이하 조각으로 나눴고, 주 페이지가 8개, 장 페이지가 14개씩입니다.
- 읽기 사본이 줄여 적는 것은 네 가지이고, 모두 사본을 만들 때 스크립트가 확인합니다. 첫째, 앞 파일의 블록과 바이트까지 같은 블록은 표시만 남깁니다. 둘째, 앞 파일의 CSS나 스크립트와 거의 같은 블록은 줄 단위 차이를 모두 적습니다. 셋째, 사이트 링크의 `data-site-*` 속성 셋은 키 하나로 적습니다(324곳, 원래 주소와 사이트 경로가 `pages.json`과 맞는지 확인). 넷째, 슬라이드 줄의 축소판 항목은 값만 적습니다(223개, 틀에 값을 넣으면 원문과 같은지 확인).
- 주 페이지의 첫 조각은 게시 전 `read`가 돌려준 판 15의 앞부분으로 읽었습니다. 판 15의 주 페이지는 로컬 파일과 바이트까지 같습니다.
- 게시를 막을 것은 없었습니다. 네 파일에 정답 페이지의 주소나 파일 이름이 없습니다(grep으로도 0건).

### 다음 단계가 알아야 할 것

- **교안 폴더가 바뀌었습니다.** `C:/opt/sesac/robotics/docs`의 PDF는 이제 15개입니다. 에이전트 특강 PDF 둘이 없고, 폴더가 바뀐 때는 2026-11-27 14:04:19입니다. 이 단계는 그 폴더를 읽기만 했습니다. `SP/decks/STATE.md`의 "두 PDF는 그대로 있습니다"와 "폴더의 PDF 17개"는 이제 낡은 말입니다. 주 페이지의 "폴더의 PDF 가운데 이 색인이 다루는 교안 15개입니다."는 여전히 맞습니다.
- `test_decks.py`가 11,578개를 세는 것도 이 때문입니다. `check_exclusion_rule()`은 뺀 PDF가 폴더에 하나도 없으면 바로 돌아오므로 확인 2개가 줄었습니다.
- `R/course-index/gen_data.py`(13:26)가 `data.json`과 `course-index.html`(13:24)보다 새 파일입니다. 이 단계는 수업 색인을 다시 만들지 않았습니다. 다음에 색인을 다시 만들면 결과가 같은지 견주어 보아야 합니다.
- `R/published.json`의 `day2`, `ch4`, `ch5`의 `updated`는 2026-11-27 그대로입니다. 오늘 날짜가 이미 적혀 있어 파일을 고치지 않았습니다.
- 스크래치의 `linkA/` 폴더에 검사 스크립트, 로그, 스크린숏, 읽기 사본, 진행 기록(`progress.txt`)이 있습니다. 스크래치는 지워질 수 있습니다.

### 남은 것

- **여섯 페이지는 아직 판 11의 빌드입니다.** `ch6`, `ch7`, `wiki`, `materials`, `linalg`, `trainer`의 `index.html`은 게시본과 `out/`이 다릅니다. 게시본과 `out/`의 크기는 차례로 6장 518,269와 567,183, 7장 422,627과 469,797, 위키 248,913과 246,425, 자료실 222,741과 221,219, 노름과 랭크 170,115와 168,757, 꺼내는 순서 152,207과 151,659바이트입니다. 6장 교안 5쪽 그림과 7장 작은 결함 넷의 고침(`REVIEW.md` 4절)도 여기에 들어 있습니다. 다음 게시 단계의 몫입니다.
- **5장의 파일 이름 링크는 접힌 코드 블록에 닿습니다.** 5장 실험실 블록의 파일 이름 링크 28개는 `#code-<파일>`로 가지만, `R/ch5/page/page.js`에는 그 블록을 펴 주는 코드가 없습니다. 3장, 4장, 6장의 `page.js`에는 있습니다. 링크는 맞는 자리로 가고, 학습자가 한 번 더 눌러 펴야 합니다. 판 11에도 있던 일이고, 고치려면 5장 페이지를 다시 빌드해야 해서 그대로 두었습니다.
- **4장 "읽기 전에" 절에 만드는 사람용 글이 있습니다.** "영어 이름 대응표 (다음 단계의 영문 코드용)" 같은 제목과 README에 한 줄 적으면 좋겠다는 메모입니다. 본문의 en 대시 2개("x-y 평면"과 한 곳 더, `REVIEW.md`에 이미 있음)도 그대로입니다. `notes.md`에서 온 글이라 4장을 다시 빌드할 때 고칠 수 있습니다.
- 4장과 5장 본문은 수업 코드의 한국어 파일 이름과 한국어 출력을 인용합니다(예: 5장의 `첫노드.py`). 페이지에 넣은 코드와 실행 결과는 영문판입니다.
- 팀프로젝트 교안 넷(`team1`~`team4`)이 주 페이지의 교안 목록에 "수업 기록 없음"으로 나오는 것은 그대로입니다(decks:drop의 "남은 것"). `est0`과 `makeup`도 같은 표시인데, 이 둘은 날짜별 진도에 없는 교안이라 맞는 표시입니다.
- `check_site.js`는 슬라이드 줄을 4장에서만 봅니다. 3장과 5장의 줄은 스크래치 스크립트로만 보았습니다. 다음에 `check_site.js`를 고칠 때 `linkA/strips_check.js`의 검사를 옮기면 좋습니다.
- 클로드 화면(claude.ai)에서 판 16을 직접 열어 보지는 못했습니다. 학습자가 3장, 4장, 5장에서 슬라이드 줄의 축소판이 보이는지, 축소판을 누르면 슬라이드 보기가 그 쪽에서 열리는지, 4장 16차시의 b15 장면과 3D 재생이 도는지 확인해야 합니다.
- `SP/HANDOFF.md`와 `CLAUDE.md`에 판 16을 적는 일은 메인 세션의 몫입니다.

## site:linkB (2026-11-27 18:55)

6장(`ch6`)과 7장(`ch7`)의 사이트 사본을 다시 게시했습니다. 두 페이지는 이제 교안 슬라이드 링크, 차시별 슬라이드 줄, 합류한 모든 페이지로 가는 사이트 안 링크를 싣고 있습니다. 사이트는 판 17(판 id `1795773228-f490`, 파일 223개)입니다. 이 단계는 18:22에 시작했습니다. `check_site.js`에는 모든 장 페이지의 슬라이드 줄 검사를 넣었습니다.

### 게시한 판

- 사이트 주소: `https://claude.ai/code/artifact/6bb4fdba-0d78-4ee1-a976-0da73773178a`. 게시 전 판은 16(판 id `1795758822-89c6`, 파일 223개, 65,234,875바이트)이었고, 게시 뒤 판은 17(판 id `1795773228-f490`, 파일 223개, 65,330,959바이트)입니다. 게시한 때는 2026-11-27 18:53입니다.
- 보낸 것: `file_path`로 `SP/site/out/index.html`, `files`로 `ch6/index.html`, `ch7/index.html`(지도 형식, `text/html`, 원본은 `SP/site/out`의 같은 경로). 다른 파일은 보내지 않았습니다. `capabilities`는 넘기지 않았고, 게시 뒤 목록에도 선언된 것이 없다고 나옵니다.

| 파일 | 판 16 | 판 17 | 판 17의 sha256 앞자리 |
| --- | --- | --- | --- |
| `ch6/index.html` | 518,269바이트 | 567,183바이트 | `41aed024c1cbc8c7` |
| `ch7/index.html` | 422,627바이트 | 469,797바이트 | `a8ce6d6444acfa3f` |
| `index.html` | 254,416바이트 | 254,416바이트 | `1a2088f6b62ccf6f` |

- 주 페이지는 바뀌지 않았습니다. 로컬 `out/index.html`(253,870바이트, `4bb61168aad490bc`)에 게시 뼈대를 붙인 것이 게시 전 `read`가 저장한 판 16의 주 페이지와 바이트까지 같고, 판 17에서도 크기와 sha256이 그대로입니다.
- 게시 뒤 `list_files`: 파일 223개입니다. 판 16의 목록과 견주면 위의 두 장 페이지만 다릅니다. 두 파일의 크기와 sha256 앞 32자리가 로컬 파일과 같습니다. 보내지 않은 파일 가운데 217개도 로컬 `out/`과 같습니다. 남은 4개는 아래 "남은 것"의 네 페이지입니다. 두 목록은 스크래치의 `linkB/list-<판 id>.txt`에 있고, 견준 스크립트는 `linkB/listing.py`입니다. 판 16의 목록은 site:linkA가 게시 뒤에 저장한 목록과 바이트까지 같습니다. 그 사이에 사이트를 바꾼 것이 없다는 뜻입니다.

### 두 페이지에 새로 들어간 것

- `build_site.py`의 보고: `ch6`은 슬라이드 링크 6개와 슬라이드 줄 6개, `ch7`은 10개와 10개입니다. 슬라이드 줄의 축소판은 차례로 156개, 142개입니다. 슬라이드 보기로 가는 링크는 줄 제목, 축소판, 실험실 블록의 슬라이드 링크를 합쳐 168개, 162개입니다.
- 6장의 줄은 24~27차시에 하나씩, 28차시에 둘입니다(5일차 URDF 85~113쪽, 28차시 보강 1~48쪽). 7장은 차시마다 둘입니다. 개선본의 21~25차시 줄이 먼저 오고, 11/23 판의 29~33차시 줄이 뒤에 옵니다.
- 게시되어 있던 판 11의 빌드와 조각 단위로 견주었습니다(스크래치의 `linkB/read/diff-<키>.txt`). 다른 곳은 슬라이드 줄과 그 CSS, 링크가 된 실험실 블록의 슬라이드 문구, 그리고 아래의 고침입니다.
  - 6장: 5장과 7장으로 가는 링크 4개(막대의 페이지 목록 2개, 함께 보기 2개)가 빌드 때부터 사이트 안 링크입니다. 합류 목록(`BUILT_JOINED`)에 `ch5`와 `ch7`이 들어갔습니다. 교안 5쪽 "5일차 전체 구조" 그림의 차시 표시, 화살표, 설명이 고쳐졌습니다(lab:ch6:check의 고침, `REVIEW.md` 4절).
  - 7장: lab:ch7 게시 뒤에 고친 네 곳입니다(`REVIEW.md` 4절의 "7장 작은 결함 넷"). "읽기 전에"의 도우미 모듈 설명, 엔코더(encoder) 표기, 네 로봇 사진의 출처 문장, 실험실 블록의 `궤적.py` 이름(6초 궤적)입니다. 7장은 마지막에 합류했기 때문에 링크와 합류 목록은 그대로입니다.
- 두 페이지의 링크 가운데 claude.ai 주소로 가는 것은 사다리와 강의 코드 실험실 사본뿐입니다. 정답 페이지의 주소나 파일 이름은 없습니다(grep 0건).

### 다시 빌드한 것

- 단독 빌드는 다시 돌리지 않았습니다. `urdf.html`과 `hardware.html`(둘 다 11:10 빌드)보다 새 소스가 없습니다(`R/ch6`, `R/ch7`, `R/en/06-urdf`, `R/en/07-hardware`, `R/en/glossary.md`, `R/lab`을 `find -newer`로 확인). 두 빌드는 `data.json`을 읽지 않습니다.
- `anchors.py`, `see_also.py`(OK: 74 links), `build_site.py ch6 ch7`을 돌렸습니다. `out/`의 파일 223개는 돌리기 전과 sha256까지 같고, `anchors.json`과 `publish_files.json`도 그대로입니다. 게시한 두 파일은 decks 단계들이 만들어 둔 바로 그 파일입니다. 주 페이지와 다른 페이지가 바뀌지 않았으므로 따로 알아볼 것이 없었습니다.

### 검사 (2026-11-27)

- `test_site.py` 14,547개 확인 ALL CHECKS PASSED. `test_decks.py` 11,578개 확인 ALL CHECKS PASSED.
- 페이지별 시험: 6장 `node test_widgets.js` 통과(all widget checks passed), 7장 `node test_widgets.js` 68 통과, `R/lab`의 `embed.py` OK, `node test_lab.js` ALL CHECKS PASSED.
- `node check_site.js <폴더> ch6 ch7 --decks=urdf,hw2`: ALL CHECKS PASSED(사이트 안 링크 33개, 새 탭 링크 4개, 18:28~18:47). 1280px와 400px, 밝은 테마와 어두운 테마에서 콘솔 오류와 가로 스크롤이 없습니다. 수식은 6장 366개, 7장 402개이고 오류가 없습니다. 그림은 174개, 148개이고 깨진 것이 없습니다. 위젯은 6장 9개, 7장 15개가 모두 반응합니다.
- 같은 실행의 슬라이드 줄 검사(이 단계가 `check_site.js`에 넣은 것): 네 화면을 합쳐 줄 64개, 축소판 1,192개(298개를 네 화면에서)의 링크와 번호와 대체 글과 풍선 글, 스프라이트 칸이 교안 기록과 같습니다. 축소판 그림 442번을 스프라이트의 그 칸과 픽셀로 견주었습니다(밝은 1280px 화면에서는 298개 모두, 나머지 세 화면에서는 줄마다 첫째, 둘째, 마지막). 링크 200개를 눌렀습니다. 화면마다 줄 제목 16개, 줄의 마지막 축소판 16개, 둘째 축소판 2개, 실험실 블록의 슬라이드 링크 16개입니다. 슬라이드 보기가 그 쪽에서 멈추고, 그 쪽이 막대 아래에 보이고, 그림이 그려져 있습니다.
- 실험실 블록과 재생: `node check_lab_page.js --serve ../../site/out <키>/index.html <폴더>`를 `--csp` 없이 한 번, 붙여서 한 번 돌렸습니다. 네 번 모두 OK입니다. 6장은 `--replays 4`로 블록 5개, 예제 36개, 재생 4개가 모두 준비되고 캔버스 4개가 그려집니다. 7장은 블록 5개, 예제 30개이고 3D 화면이 없습니다.
- 게시 뒤의 사이트를 흉내 낸 링크 검사(스크래치의 `linkB/linkcheck.py`): 새 `ch6`, `ch7`과 이미 게시된 `index`, `day2`, `ch4`, `ch5`(로컬 파일이 게시본과 같음), 게시본 그대로인 `wiki`, `materials`, `linalg`, `trainer`(판 15에서 받은 사본, sha256이 지금 목록과 같음)를 함께 놓았습니다. 두 페이지의 상대 링크와 그림을 모두 따라가면 파일과 앵커가 다 있습니다. 다른 페이지에서 두 페이지로 오는 링크(주 페이지 198개, 3장 6개, 4장 8개, 5장 10개, 위키 5개, 자료실 4개, 노름과 랭크 2개, 꺼내는 순서 2개)의 앵커도 새 빌드에 모두 있습니다. 게시본에 있던 `id`(115개, 105개)는 하나도 없어지지 않았습니다.
- 본 그림: `check_site.js`의 6장 슬라이드 줄 처음과 끝(1280px 밝은 테마), 6장 슬라이드 줄(400px 어두운 테마), 7장 슬라이드 줄 끝(400px 밝은 테마), 7장 맨 위(1280px 어두운 테마), 6장 맨 위(400px 밝은 테마), 6장 25차시 실험실 블록의 b08 재생(400px 어두운 테마). 모두 표시와 맞습니다.

### 게시 전에 읽은 것

- 두 장 페이지는 게시본과 다른 곳을 모두 읽었습니다. 스크래치의 `linkB/diff_read.py`가 게시본과 새 파일을 태그와 줄 단위 조각으로 나누어 견주고, 같지 않은 조각을 모두 적습니다. 같은 조각과 더해진 조각을 이으면 새 파일이, 같은 조각과 빠진 조각을 이으면 게시본이 바이트까지 다시 나오는지 스크립트가 확인합니다. 게시본 사본은 크기와 sha256으로 목록의 파일과 같음을 확인했습니다.
- 6장은 567,183바이트 가운데 515,215바이트가 게시본과 같은 조각이고 51,968바이트가 새 조각입니다(빠진 것 3,054바이트). 7장은 469,797바이트 가운데 420,924바이트가 같고 48,873바이트가 새 조각입니다(빠진 것 1,703바이트). 두 읽기 사본(23KB, 22KB)을 처음부터 끝까지 읽었습니다.
- 읽기 사본이 줄여 적는 것은 슬라이드 줄의 축소판 항목 하나뿐입니다(298개). 값만 적고, 틀에 값을 넣으면 원문과 같은지 확인합니다.
- 주 페이지는 게시본과 바이트까지 같아서 다시 읽지 않았습니다. site:linkA가 끝까지 읽은 파일입니다.
- 게시를 막을 것은 없었습니다.

### check_site.js에 넣은 슬라이드 줄 검사

- 전에는 4장의 줄만 보았습니다. 이제 이름 준 페이지 가운데 수업 색인이 교안 차시를 잇는 페이지(장 페이지)마다, 네 화면에서 같은 검사를 합니다. site:linkA가 스크래치의 `linkA/strips_check.js`로 하던 검사를 옮긴 것입니다.
  - 줄의 수, 자리(차시 제목 아래), 쪽 범위, 제목 글이 `R/course-index/data.json`과 같은지 봅니다.
  - 축소판마다 링크, 번호, 대체 글(alt), 풍선 글(title)이 교안 기록(`SP/decks/data/<id>.json`)과 같은지, 그림 틀이 스프라이트의 제 칸을 정확히 보여 주는지(DOM의 위치와 크기로 계산) 봅니다.
  - 축소판 화면을 스프라이트의 그 칸과 픽셀로 견줍니다. 1280px 밝은 테마에서는 모두, 나머지 화면에서는 줄마다 첫째, 둘째, 마지막입니다. 이웃 칸으로 잘못 통과하지 않는지도 한 번 확인합니다.
  - 실험실 블록의 슬라이드 문구가 모두 링크인지, 그 수가 단독 빌드의 문구 수와 같은지, 있는 쪽을 가리키는지 봅니다.
  - 줄 제목 모두, 줄마다 마지막 축소판, 가운데 줄의 둘째 축소판, 실험실 블록의 슬라이드 링크 모두를 눌러 슬라이드 보기가 그 쪽에서 멈추는지 봅니다.
- 4장만 보던 검사(16차시 줄의 둘째 축소판과 첫 실험실 링크)는 이 검사에 들어 있습니다. 이름 준 페이지의 줄 수가 `data.json`과 같은지는 모든 페이지에서 봅니다. 그래서 차시가 없는 페이지(위키 등)에 줄이 생겨도 잡힙니다.
- `--strips=sample`을 주면 정적 검사는 그대로 하고 링크는 페이지마다 줄 하나와 실험실 링크 하나만 누릅니다. 짧게 돌릴 때 씁니다. 기본은 모두 누르는 쪽입니다.
- 마지막 줄 앞에 슬라이드 줄 검사의 합계를 한 줄 적고, `report.json`에 `stripCount`를 넣습니다.
- 축소판의 픽셀 차이 한계는 10입니다(슬라이드와 표지는 8 그대로). 6장과 7장의 축소판 298개 가운데 가장 큰 차이가 7.94(28차시 보강 11쪽, 1280px 밝은 테마)여서 여유를 두었습니다. 다른 칸을 보여 주는 축소판은 이웃 칸과의 비교에서 걸립니다.
- 3장, 4장, 5장 회귀 검사: `node check_site.js <폴더> day2 ch4 ch5 --decks=urdf28,hw`가 ALL CHECKS PASSED로 끝났습니다(18:54~19:16, 사이트 안 링크 58개, 새 탭 링크 7개). 네 화면을 합쳐 줄 64개, 축소판 892개, 픽셀 비교 367번, 실험실 블록의 슬라이드 링크 112개를 보았고 링크 252개를 눌렀습니다. 세 페이지는 게시본과 같아서 다시 게시하지 않았습니다. 로그는 스크래치의 `linkB/check245.log`입니다.
- 검사기 변이 시험: 6장 사본(스크래치의 `linkB/mut`)에 결함 다섯 개를 심고 `--strips=sample`로 돌렸습니다(19:17~19:22). 다섯 개를 네 화면에서 모두 잡았고, 다른 실패는 없었습니다. 실패는 24줄입니다. 스프라이트 칸 결함은 화면마다 두 줄(칸의 자리, 픽셀 비교)로 나옵니다. 심은 것은 축소판 링크의 쪽 번호(26차시 줄의 첫 축소판), 줄 제목의 쪽 범위(27차시), 풍선 글(28차시 줄의 28번째), 스프라이트 칸(27쪽), 실험실 블록 슬라이드 링크의 쪽 번호입니다. 로그는 스크래치의 `linkB/mutcheck.log`입니다.
- 이 단계는 19:24에 서버 과부하 오류(529)로 끊겨 보고를 돌려주지 못했습니다. 위의 두 줄은 메인 세션이 두 로그를 보고 19:38에 적었습니다. 메인 세션이 그 뒤에 돌린 `test_site.py`는 14,547개 확인 ALL CHECKS PASSED입니다.

### 다음 단계가 알아야 할 것

- `R/published.json`의 `ch6`, `ch7`의 `updated`는 2026-11-27 그대로입니다. 오늘 날짜가 이미 적혀 있어 파일을 고치지 않았습니다.
- 새 검사를 모두 돌리면 장 페이지 둘에 20분쯤 걸립니다(이번 6장과 7장 실행은 19분). 페이지 하나만 볼 때는 `--strips=sample`이 빠릅니다.
- `REVIEW.md`는 08:45의 점검 기록 그대로입니다. 4절 "다음 게시 단계가 할 것"의 세 페이지(3장, 6장, 7장)는 site:linkA와 이 단계가 모두 게시했습니다.
- 스크래치의 `linkB/` 폴더에 검사 로그, 스크린숏, 읽기 사본, 스크립트가 있습니다. 진행 기록은 `run3/site-linkB.progress.md`입니다. 스크래치는 지워질 수 있습니다.

### 남은 것

- **네 페이지는 아직 판 11의 빌드입니다.** `wiki`, `materials`, `linalg`, `trainer`의 `index.html`은 게시본과 `out/`이 다릅니다. 게시본과 `out/`의 크기는 차례로 위키 248,913과 246,425, 자료실 222,741과 221,219, 노름과 랭크 170,115와 168,757, 꺼내는 순서 152,207과 151,659바이트입니다. 다음 게시 단계(site:linkC)의 몫입니다.
- 팀프로젝트 교안 넷(`team1`~`team4`)이 주 페이지의 교안 목록과 슬라이드 보기에 "수업 기록 없음"으로 나오는 것은 그대로입니다. site:linkC가 고칩니다.
- `REVIEW.md` 4절 "다음에 각 페이지를 다시 빌드할 때 할 것"의 항목들과 4장 본문의 두 가지(읽기 전에의 만드는 사람용 글, en 대시 2개)는 이번 실행의 일이 아니어서 그대로입니다. 5장의 파일 이름 링크가 접힌 코드 블록에 닿는 것도 그대로입니다.
- 클로드 화면(claude.ai)에서 판 17을 직접 열어 보지는 못했습니다. 학습자가 6장과 7장에서 슬라이드 줄의 축소판이 보이는지, 축소판을 누르면 슬라이드 보기가 그 쪽에서 열리는지, 두 페이지의 위젯(`widgets.js`)과 6장의 3D 재생이 도는지 확인해야 합니다.
- `SP/HANDOFF.md`와 `CLAUDE.md`에 판 17을 적는 일은 메인 세션의 몫입니다.

## site:linkC (2026-11-27 20:02)

두 가지를 한 번에 게시했습니다. 첫째, 팀프로젝트 교안 넷(`team1`~`team4`)이 주 페이지와 슬라이드 보기에 수업 날짜를 보여 줍니다. 둘째, 위키(`wiki`), 자료실(`materials`), 노름과 랭크(`linalg`), 꺼내는 순서(`trainer`)의 사이트 사본을 다시 게시했습니다. 네 페이지는 이제 합류한 모든 페이지로 가는 사이트 안 링크를 싣고 있습니다. 사이트는 판 18(판 id `1795777160-5bea`, 파일 223개)입니다. 이 단계는 19:40에 시작했습니다. 이것으로 게시본의 파일 223개가 모두 `out/`과 같습니다.

### 게시한 판

- 사이트 주소: `https://claude.ai/code/artifact/6bb4fdba-0d78-4ee1-a976-0da73773178a`. 게시 전 판은 17(판 id `1795773228-f490`, 파일 223개, 65,330,959바이트)이었고, 게시 뒤 판은 18(판 id `1795777160-5bea`, 파일 223개, 65,325,057바이트)입니다. 게시한 때는 2026-11-27 19:59입니다.
- 보낸 것: `file_path`로 `SP/site/out/index.html`, `files`로 아래 표의 여덟 파일(지도 형식, `text/html`, 원본은 `SP/site/out`의 같은 경로). 다른 파일은 보내지 않았습니다. `capabilities`는 넘기지 않았고, 게시 뒤 목록에도 선언된 것이 없다고 나옵니다.

| 파일 | 판 17 | 판 18 | 판 18의 sha256 앞자리 |
| --- | --- | --- | --- |
| `index.html` | 254,416바이트 | 254,476바이트 | `57d2bdd3f6b4c208` |
| `decks/team1/index.html` | 59,638바이트 | 59,623바이트 | `d62f2e361b738efe` |
| `decks/team2/index.html` | 54,183바이트 | 54,175바이트 | `339e50bd54e01308` |
| `decks/team3/index.html` | 60,521바이트 | 60,513바이트 | `9ee9a17942303452` |
| `decks/team4/index.html` | 62,254바이트 | 62,239바이트 | `36a3e8936fbec0ec` |
| `wiki/index.html` | 248,913바이트 | 246,425바이트 | `4fc835e831ff3ec9` |
| `materials/index.html` | 222,741바이트 | 221,219바이트 | `585278fdc4bd8d84` |
| `linalg/index.html` | 170,115바이트 | 168,757바이트 | `85ed8a7a6956796f` |
| `trainer/index.html` | 152,207바이트 | 151,659바이트 | `2dcedbb5e4a70507` |

- 게시된 주 페이지는 게시 뼈대(530바이트), 줄바꿈, 로컬 `out/index.html`(253,930바이트, sha256 `7d7f07c6c6d17340`), 닫는 태그 순서입니다.
- 게시 뒤 `list_files`: 파일 223개입니다. 판 17의 목록과 견주면 위의 아홉 파일만 다르고, 그 아홉이 보낸 파일과 같습니다. 223개 모두 크기와 sha256 앞 32자리가 로컬 `out/`의 파일과 같습니다. 판 17의 목록은 site:linkB가 저장한 목록과 바이트까지 같았습니다. 그 사이에 사이트를 바꾼 것이 없다는 뜻입니다. 두 목록은 스크래치의 `linkC/list-<판 id>.txt`에 있고, 견준 스크립트는 `linkC/listing.py`입니다.

### 팀프로젝트 교안의 수업 날짜

- 원인: `R/course-index/gen_data.py`의 `build_slot()`이 수업 날짜를 차시마다 적었습니다. 차시 없이 교안 전체로 쓴 항목(`"sessions": None`)은 아무 날짜도 남기지 않았습니다.
- 고침: `build_slot()`이 그런 항목도 `(교안, None)` 열쇠로 날짜를 남깁니다. `build_decks()`는 고치지 않았습니다. 교안 id로 시작하는 열쇠의 날짜를 모두 모으는 코드가 이미 있었기 때문입니다. 날짜는 `gen_data.py`의 `DAYS`에서만 옵니다.
- 새 값: `team1`은 11/23, `team2`와 `team3`은 11/24와 11/25, `team4`는 11/26입니다. `DAYS`에 없는 `est0`과 `makeup`은 그대로 "수업 기록 없음"입니다.
- `data.json`에서 바뀐 것은 `decks` 목록의 `team1`~`team4` 항목(11~14번째)의 `dates` 넷뿐입니다. 다른 열쇠는 그대로입니다.
- 화면에서 바뀐 곳은 주 페이지 8곳(교안 슬라이드 목록의 카드 넷, 교안별 쪽 찾기의 카드 머리 넷)과 슬라이드 보기 넷의 "수업" 칸입니다.
- 지키는 검사 둘을 넣었습니다. `gen_data.py`의 `check_deck_dates()`는 `DAYS`가 이름으로 든 교안의 날짜가 `DAYS`와 다르면 실행을 멈춥니다. 고치기 전의 `data.json`을 넣으면 `team1`에서 멈춥니다. `SP/decks/test_decks.py`의 `check_class_dates()`(검사 10)는 `DAYS`에서 날짜를 따로 세어 `data.json`, 주 페이지의 두 곳, 슬라이드 보기와 견줍니다. 고치기 전에 돌리면 20개가 실패합니다(교안 넷에 다섯 가지씩).

### 다시 빌드한 것

- `gen_data.py`와 `build.py`(수업 색인), `decks_site.py`, `anchors.py`, `see_also.py`(OK: 74 links), `build_site.py`(키 없이)를 돌렸습니다.
- `out/`의 파일 223개를 돌리기 전과 뒤에 sha256으로 견주었습니다. 바뀐 것은 `index.html`과 `decks/team1`~`team4`의 `index.html` 다섯뿐입니다. 장 페이지 다섯(`day2`, `ch4`~`ch7`)과 이번에 보낸 네 페이지는 다시 빌드해도 바이트까지 같았습니다. `anchors.json`과 `publish_files.json`도 그대로입니다.
- 수업 색인을 다시 만든 결과는 13:24의 빌드와 위의 8곳만 다릅니다. site:linkA가 적어 둔 걱정(13:26의 `gen_data.py`가 13:24의 `data.json`보다 새 파일)은 이것으로 풀렸습니다.
- 단독 빌드 가운데 `data.json`을 읽는 것은 5장뿐입니다(`R/ch5/page/build.py`, grep으로 확인). 다시 돌렸고 `ros2.html`(380,004바이트), `publish_files.json`, 그림이 전과 바이트까지 같습니다. `R/lab/gen_lab.py`도 `data.json`을 읽지만 차시와 실험실 묶음의 연결만 읽습니다. 그 부분은 바뀌지 않아서 돌리지 않았습니다.
- 네 페이지의 단독 빌드는 다시 돌리지 않았습니다. 빌드 결과보다 새 소스가 없습니다. 위키의 `sources/revisions.json`과 꺼내는 순서의 `page_script.js`, `preview.html`은 같은 빌드가 함께 쓴 출력입니다(시각이 1초 안). 노름과 랭크는 빌드가 없고 `SP/linalg/source.html`을 그대로 씁니다.

### 네 페이지에서 달라진 것

- 게시되어 있던 판 11의 빌드와 조각 단위로 견주었습니다(스크래치의 `linkC/diff2-<키>.txt`). 다른 곳은 3장과 4~7장으로 가는 링크, 그리고 합류 목록(`BUILT_JOINED`) 한 줄뿐입니다. 그 링크들이 원래 주소를 새 탭으로 열던 것에서 사이트 안 상대 링크로 바뀌었습니다.
- 위키 27곳: 막대의 페이지 목록 5, 본문의 수업 페이지 링크 17, 함께 보기 4, 합류 목록 1. 자료실 17곳: 막대 5, 본문 9, 함께 보기 2, 합류 목록 1. 노름과 랭크 16곳: 막대 5, 함께 보기 10, 합류 목록 1. 꺼내는 순서 7곳: 막대 5, 함께 보기 1, 합류 목록 1.
- 노름과 랭크와 꺼내는 순서는 다른 세션이 만든 페이지입니다. 두 페이지의 본문과 스크립트는 게시본과 바이트까지 같습니다.
- 네 페이지의 링크 가운데 claude.ai 주소로 가는 것은 사다리와 강의 코드 실험실 사본뿐입니다. 정답 페이지의 주소나 파일 이름은 없습니다(grep 0건).

### 검사 (2026-11-27)

- `test_site.py` 14,547개 확인 ALL CHECKS PASSED. `test_decks.py` 11,651개 확인 ALL CHECKS PASSED. 전의 11,578개에서 77개가 늘고 4개가 줄었습니다. 는 것은 검사 10입니다. 준 것은 날짜가 없는 교안의 보기에 "수업 기록 없음"이 있는지 보는 검사이고, 그런 교안이 여섯에서 둘이 되었습니다.
- 페이지별 시험: 꺼내는 순서 `node smoke.js page_script.js`가 0으로 끝났습니다. 위키, 자료실, 노름과 랭크는 따로 둔 시험이 없습니다.
- 브라우저: `check_site.js`의 스크래치 사본(`linkC/check_site_linkC.js`)을 `wiki materials linalg trainer --decks=team1,team3`으로 돌렸고 ALL CHECKS PASSED입니다(19:47~19:58). 1280px와 400px, 밝은 테마와 어두운 테마의 네 화면입니다. 사본은 `check_site.js`에 세 가지를 더한 것입니다(만든 스크립트는 `linkC/make_check.py`).
  - 주 페이지의 교안 목록 15칸과 교안 카드 15개가 화면에 보여 주는 날짜 글을 `data.json`과 견줍니다(화면마다 30개, 모두 120개). 팀프로젝트 넷의 날짜와, 날짜 없는 교안이 `est0`과 `makeup` 둘뿐인지도 봅니다.
  - 주 페이지의 슬라이드 링크 다섯 개를 화면마다 더 누릅니다(모두 20번). `team1` 5쪽, `team4` 19쪽, `team2` 카드의 "슬라이드 보기", 교안 목록의 `team3` 칸, `est` 4차시 46쪽입니다. 슬라이드 보기가 그 쪽에서 멈추고 그림이 그려져 있습니다.
  - 슬라이드 보기의 "수업" 칸 글을 `data.json`과 견줍니다(`team1`은 11/23, `team3`은 11/24, 11/25).
  - 페이지의 사이트 링크를 본문 링크까지 모두 눌러 봅니다. `check_site.js`는 함께 보기와 막대의 링크만 누릅니다.
- 같은 실행의 결과: 콘솔 오류와 가로 스크롤이 네 페이지와 주 페이지에 없습니다. 수식은 위키 966개, 자료실 827개이고 오류와 남은 TeX 글이 없습니다. 데모는 위키 8개, 자료실 3개가 모두 반응합니다. 꺼내는 순서는 단계 조작 넷(끝으로, 처음으로, 단원 바꾸기 둘)이 모두 반응합니다. 주 페이지의 찾기는 `robot_state_publisher`로 28쪽을 찾았고 `search.json`으로 센 수와 같습니다.
- 노름과 랭크는 수식 라이브러리를 쓰지 않습니다. 수식을 보통 글자로 적은 페이지라서 조판을 볼 것이 없습니다. 그림은 페이지의 스크립트가 그리는데, `check_site.js`에는 이 페이지의 조작 표가 없습니다. 콘솔 오류가 없는 것과 스크린숏으로만 확인했습니다. 스크립트는 게시본과 바이트까지 같습니다.
- 사이트 안 링크 95개를 눌렀습니다. 위키 33개(막대 9, 본문 17, 함께 보기 7), 자료실 27개(막대 9, 본문 15, 함께 보기 3), 노름과 랭크 25개(막대 9, 함께 보기 16), 꺼내는 순서 10개(막대 9, 함께 보기 1)입니다. 모두 사이트 안의 그 페이지가 열리고 그 절이 화면 위쪽에 옵니다. 새 탭으로 여는 링크 8개는 사다리와 실험실 사본입니다.
- 본 그림 13장: 주 페이지의 교안 목록(1280px 밝은 테마, 400px 어두운 테마), 교안 카드(1280px 어두운 테마), `team1` 보기 맨 위(1280px 밝은 테마), `team3` 보기 맨 위(400px 어두운 테마), 위키 맨 위(1280px 밝은 테마)와 수식(400px 어두운 테마), 자료실 함께 보기(1280px 어두운 테마)와 데모(400px 밝은 테마), 노름과 랭크 맨 위(400px 밝은 테마)와 함께 보기(1280px 어두운 테마), 꺼내는 순서 맨 위(1280px 밝은 테마, 400px 어두운 테마). 모두 표시와 맞습니다.
- 게시 뒤의 사이트는 `out/`과 파일까지 같으므로, `out/`에 돌린 `test_site.py`와 `test_decks.py`의 링크 검사가 곧 게시된 판의 링크 검사입니다.

### 게시 전에 읽은 것

- 보낸 아홉 파일은 게시본과 다른 곳을 모두 읽었습니다. 스크래치의 `linkC/tagdiff2.py`가 게시본과 새 파일을 태그와 줄 단위 조각으로 나누어 견주고, 같지 않은 조각을 모두 적습니다. 같은 조각과 더해진 조각을 이으면 새 파일이, 같은 조각과 빠진 조각을 이으면 게시본이 바이트까지 다시 나오는지 스크립트가 확인합니다. 게시본 사본은 게시 전 `read`와 `read_file`로 받았고, sha256이 목록과 같습니다.
- 주 페이지는 254,476바이트 가운데 8조각이 다릅니다. 슬라이드 보기 넷은 한 조각씩 다릅니다. 네 페이지는 위 "네 페이지에서 달라진 것"의 조각들입니다.
- 주 페이지를 처음부터 끝까지 다시 읽지는 않았습니다. 이 단계의 지시에는 주 페이지가 바뀌므로 끝까지 읽으라는 줄과, 게시본과 군데군데만 다른 파일은 빠짐없는 차이를 읽고 나머지가 같음을 스크립트로 보이면 된다는 줄이 함께 있었습니다. 뒤의 방법을 썼습니다. 바뀌지 않은 부분은 site:linkA가 끝까지 읽은 판 15의 주 페이지와 바이트까지 같습니다.
- 게시를 막을 것은 없었습니다.

### 다음 단계가 알아야 할 것

- `R/published.json`은 고치지 않았습니다. `index`, `wiki`, `materials`, `linalg`의 `updated`에 오늘 날짜(2026-11-27)가 이미 적혀 있습니다. 꺼내는 순서는 이 파일에 열쇠가 없습니다. 그 주소는 `G/published.json`의 `trainer_url`에 있고, `G`는 이 단계가 쓸 수 없는 폴더입니다.
- `G/gen_robotics.py`와 `G/check_robotics.py`는 `data.json`을 읽습니다. 이 단계는 둘을 돌리지 않았습니다. 두 스크립트가 읽는 열쇠는 `docs`, `summary_file`, `days`, `today`, `chapters`, `courses`이고 `decks`는 읽지 않습니다(grep으로 확인). 이 단계가 바꾼 것은 `decks`의 `dates`뿐이라 사다리에 닿는 값은 없습니다. 메인 세션이 `check_robotics.py`를 돌려 확인하면 됩니다.
- 5장의 단독 빌드 `R/ch5/page/ros2.html`은 이 단계가 다시 돌려서 시각이 19:44:19입니다. 사이트 사본 `out/ch5/index.html`(19:44:09)보다 10초 새 파일이지만 내용은 전과 바이트까지 같습니다. 시각만 보고 사본이 낡았다고 볼 필요는 없습니다.
- `SP/decks/test_decks.py`는 줄 끝이 CRLF인 파일입니다. Git Bash의 `sed -i`는 줄 끝을 LF로 바꿉니다. 이 단계에서 한 번 그렇게 되어 `unix2dos`로 되돌렸습니다.
- 이 실행에서 Bash 도구의 heredoc에 적은 역슬래시 두 개는 하나로 줄었습니다. 역슬래시가 든 스크립트는 Write 도구로 쓰는 편이 안전합니다.
- 스크래치의 `linkC/` 폴더에 검사 로그(`check1.log`, `listing.log`), 스크린숏(`check1/`), 차이 기록, 스크립트, 고치기 전 파일(`backup/`)이 있습니다. 진행 기록은 `run3/site-linkC.progress.md`입니다. 스크래치는 지워질 수 있습니다.

### 남은 것

- `REVIEW.md` 4절 "다음에 각 페이지를 다시 빌드할 때 할 것"의 항목들과 4장 본문의 두 가지(읽기 전에의 만드는 사람용 글, en 대시 2개)는 이번 실행의 일이 아니어서 그대로입니다. 5장의 파일 이름 링크가 접힌 코드 블록에 닿는 것도 그대로입니다.
- `check_site.js`에는 이 단계의 덧붙인 검사(화면의 수업 날짜, 본문의 사이트 링크)가 들어 있지 않습니다. 스크래치 사본으로만 돌렸습니다. 수업 날짜는 `test_decks.py`가 HTML에서 확인합니다.
- 노름과 랭크의 그림 조작은 브라우저 검사에 없습니다. `check_site.js`의 `ACTIONS` 표에 이 페이지의 항목을 넣으면 볼 수 있습니다.
- 클로드 화면(claude.ai)에서 판 18을 직접 열어 보지는 못했습니다. 학습자가 주 페이지의 교안 목록에서 팀프로젝트 교안의 날짜가 보이는지, 위키와 자료실에서 "수업 페이지" 단추를 누르면 3장이 같은 화면 안에서 열리는지 확인해야 합니다.
- `SP/HANDOFF.md`와 `CLAUDE.md`에 판 18을 적는 일은 메인 세션의 몫입니다.

## site:chapters:check (2026-11-27 20:41)

site:linkA와 site:linkB가 다시 게시한 장 페이지 다섯(`day2`, `ch4`, `ch5`, `ch6`, `ch7`)을 따로 점검했습니다. 두 단계의 기록은 대부분 맞았습니다. 결함은 하나를 찾았습니다. 5장과 7장에서 실험실 블록의 파일 이름 링크가 접힌 코드 블록을 펴지 못했습니다. 두 페이지를 고쳐 다시 게시했습니다. 사이트는 판 19(판 id `1795779576-b9c0`, 파일 223개)입니다. 이 단계는 20:05에 시작해 21:13에 마쳤습니다.

### 게시한 판

- 사이트 주소: `https://claude.ai/code/artifact/6bb4fdba-0d78-4ee1-a976-0da73773178a`. 게시 전 판은 18(판 id `1795777160-5bea`, 파일 223개, 65,325,057바이트)이었고, 게시 뒤 판은 19(판 id `1795779576-b9c0`, 파일 223개, 65,326,471바이트)입니다. 게시한 때는 2026-11-27 20:39입니다.
- 보낸 것: `file_path`로 `SP/site/out/index.html`, `files`로 `ch5/index.html`, `ch7/index.html`(지도 형식, `text/html`, 원본은 `SP/site/out`의 같은 경로). 다른 파일은 보내지 않았습니다. `capabilities`는 넘기지 않았고, 게시 뒤 목록에도 선언된 것이 없다고 나옵니다.

| 파일 | 판 18 | 판 19 | 판 19의 sha256 앞자리 |
| --- | --- | --- | --- |
| `ch5/index.html` | 439,751바이트 | 440,458바이트 | `2c4d02de2ecf4624` |
| `ch7/index.html` | 469,797바이트 | 470,504바이트 | `527a6dc7af43367b` |
| `index.html` | 254,476바이트 | 254,476바이트 | `57d2bdd3f6b4c208` |

- 게시 뒤 `list_files`는 파일 223개이고, 두 장 페이지의 크기와 sha256 앞자리가 로컬 파일과 같습니다. `read_file`로 다시 받은 `ch5`, `ch7`, `day2`, `ch4`, `ch6`의 `index.html`과 두 `widgets.js`는 `out/`과 바이트까지 같습니다. 주 페이지는 게시 뼈대에 `out/index.html`(253,930바이트, `7d7f07c6c6d17340`)과 닫는 태그를 붙인 것과 같습니다.

### 찾은 결함과 고친 것

- **5장과 7장의 파일 이름 링크가 접힌 코드 블록을 펴지 못했습니다.** 실험실 블록의 파일 이름 링크는 `#code-<파일>`로 갑니다. 코드 블록은 접힌 채 만들어지므로 페이지 스크립트가 펴 주어야 합니다. site:linkA는 5장만 적었습니다. 7장도 같았습니다. 7장에는 이런 링크가 30개 있고 `R/ch7/page/page.js`에 펴는 코드가 없었습니다. 판 18의 사본을 headless Edge로 열어 확인했습니다. 5장 28개와 7장 30개를 네 화면에서 눌렀을 때 232번 모두 블록이 접힌 채였습니다.
- 고침: `R/ch5/page/page.js`와 `R/ch7/page/page.js`의 `start()`에 4장과 같은 13줄을 넣었습니다. 주소의 `#code-<파일>`, `hashchange`, 링크 클릭의 세 길로 그 블록의 `<details>`를 엽니다.
- 다시 빌드한 것: `ros2.html` 380,711바이트(전 380,004), `hardware.html` 400,826바이트(전 400,119). 두 파일은 전 빌드와 그 13줄만 다르고, 두 `publish_files.json`은 그대로입니다. `anchors.py`, `see_also.py`(OK: 74 links), `build_site.py ch5 ch7`을 돌렸습니다. `out/`의 다른 221개 파일과 `anchors.json`, `publish_files.json`은 sha256까지 그대로입니다.
- 게시 전에 읽은 것: 두 사이트 사본은 게시본에 707바이트 블록 하나를 끼운 것과 바이트까지 같습니다(스크래치의 `chk3/prove_diff.py`가 확인). 그 13줄을 모두 읽었습니다. 주 페이지와 나머지 세 장 페이지는 게시본과 같아서 보내거나 다시 읽지 않았습니다.
- 넣은 시험 둘:
  - `check_site.js`: 이름 준 페이지마다 네 화면에서 파일 이름 링크를 모두 누르고, 접어 둔 코드 블록이 펴지는지 봅니다. 링크 수가 단독 빌드와 같은지도 봅니다. 마지막 줄 앞에 합계를 한 줄 적고 `report.json`에 `codeCount`를 넣습니다.
  - `test_site.py`의 `check_code_links()`: 링크가 그 페이지의 코드 블록에 닿는지, 그런 링크가 있는 페이지에 블록을 펴는 스크립트가 있는지 봅니다. 브라우저 없이 도는 검사입니다. 확인 수는 14,547개에서 14,712개가 되었습니다.
  - 두 시험은 고치기 전 파일에서 실패합니다. `check_site.js`는 판 18의 사본에서 8줄(두 페이지, 네 화면)을 냈고 다른 실패는 없었습니다. `test_site.py`의 스크립트 무늬는 판 18의 5장과 7장에 없습니다.
- `README.md`의 `test_site.py`, `check_site.js` 줄에 이 검사를 적었습니다.
- **넣은 검사의 부작용을 하나 고쳤습니다.** 처음 넣은 검사는 링크를 누른 뒤 페이지가 아직 움직이는 채로 끝났습니다. 장 페이지는 부드러운 스크롤(`scroll-behavior:smooth`)을 씁니다. 그래서 아래의 줄임 없는 두 실행에서 맨 위 그림 20장 가운데 5장이 맨 위에서 벗어나 찍혔습니다(5장 1280px 두 장, 4장과 6장 1280px 어두운 테마, 3장 400px 밝은 테마). site:linkB의 같은 그림과 견주어 알았습니다. 검사 결과는 달라지지 않았습니다. 지금 검사는 누르는 동안 스크롤을 바로 옮기게 하고, 끝에 주소와 자리를 되돌립니다. 고친 검사기로 다섯 페이지를 돌리면 맨 위 그림 20장이 site:linkB의 그림과 같습니다(스크래치의 `chk3/cmp_tops.py`). 고친 검사기도 판 18의 사본에서 8줄을 내고(`chk3/red2.log`), 결함을 심은 사본에서 13개를 네 화면에서 모두 잡습니다(`chk3/mutrun2.log`, `--strips=sample`, 68줄).

### 점검한 것 (2026-11-27)

- **게시본과 로컬 파일.** 시작할 때의 판 18에서 다섯 장 페이지, 두 `widgets.js`, `site.json`을 `read_file`로 받아 `out/`과 `cmp`로 견주었습니다. 모두 같았습니다. 목록의 223개도 로컬과 같았습니다. site:linkA와 site:linkB가 적은 크기와 sha256은 판 18에서도 그대로였습니다.
- **슬라이드 줄과 링크의 정적 검사.** 스크래치의 `chk3/static.py`를 새로 썼습니다. 키트를 불러 쓰지 않고 `data.json`과 교안 기록만으로 기댓값을 만듭니다. 받은 게시본에서 6,890개를 확인했고 실패는 없습니다.
  - 줄은 3장 3개, 4장 8개, 5장 5개, 6장 6개, 7장 10개이고 쪽 범위가 `data.json`과 같습니다. 줄은 제 차시 제목 아래에 있고, 줄의 첫 쪽은 그 차시를 여는 슬라이드입니다.
  - 축소판은 39개, 73개, 111개, 156개, 142개입니다. 링크, 번호, 대체 글, 풍선 글, 스프라이트 칸이 쪽 번호와 맞고, 슬라이드 보기에 그 쪽이 있습니다.
  - 실험실 블록의 슬라이드 링크는 11개, 12개, 5개, 6개, 10개이고 모두 있는 쪽으로 갑니다.
  - 다섯 페이지에서 claude.ai 주소로 가는 링크는 사다리와 강의 코드 실험실 사본뿐입니다. 합류한 페이지로 가는 링크는 모두 상대 경로이고 새 탭으로 열지 않습니다. 상대 링크의 파일과 앵커는 모두 `out/`에 있습니다.
- **축소판과 PDF.** 스크래치의 `chk3/pdf_vs_sprite.py`가 PDFium으로 PDF의 그 쪽을 그려 축소판이 보여 주는 스프라이트 칸과 견줍니다. 521개 모두 제 쪽과 가장 가깝고, 가장 큰 평균 차이는 4.19(0~255)입니다. 앞뒤 쪽의 칸과 바뀐 것은 없습니다.
- **사이트 사본과 단독 빌드.** 스크래치의 `chk3/decompose.py`로 단독 빌드와 사이트 사본을 조각 단위로 견주었습니다. 다른 곳은 키트가 넣는 것뿐입니다. 머리와 막대와 그 CSS, 함께 보기 상자, 슬라이드 줄, 링크가 된 슬라이드 문구, 실험실 경로(`../lab/`), 끝의 사이트 스크립트입니다. 본문은 같습니다.
- **`REVIEW.md` 4절의 고침.** 셋 다 게시본에 있습니다. 3장 8차시 학습 목표는 "3.7 ~ 3.11절"이고 교안 29쪽의 글과 같습니다. 6장 교안 5쪽 그림은 검산 상자에 "28차시 전체"가 있고, 설명이 교안의 표시와 이 페이지가 붙인 표시를 나눠 적습니다. 7장의 네 곳(도우미 모듈 설명, 엔코더(encoder) 표기, 사진 출처 문장, `궤적.py`의 6초 궤적)도 고쳐져 있습니다.
- **`widgets.js`.** 6장과 7장의 게시본 `widgets.js`는 `R/ch6/page/widgets.js`, `R/ch7/page/widgets.js`와 바이트까지 같습니다. 두 페이지는 `<script src="widgets.js">`로 부릅니다. 6장과 7장의 `node test_widgets.js`는 통과입니다.
- **headless Edge.** 모두 1280px와 400px, 밝은 테마와 어두운 테마에서 돌렸습니다.
  - `node check_site.js <폴더> ch5 ch7 --decks=ros2,hw,hw2`(고친 뒤의 `out/`, 20:16~20:38): ALL CHECKS PASSED. 콘솔 오류, 수식 오류, 가로 스크롤이 없고 위젯이 반응합니다. 네 화면을 합쳐 줄 60개, 축소판 1,012개, 픽셀 비교 388번, 슬라이드 링크 188개를 눌렀고, 파일 이름 링크 232개가 모두 블록을 폈습니다.
  - `node check_site.js <폴더> day2 ch4 ch6 --decks=basics2,mujoco,urdf28`(20:38~21:02): ALL CHECKS PASSED. 네 화면을 합쳐 줄 68개, 축소판 1,072개, 픽셀 비교 421번, 슬라이드 링크 264개를 눌렀고, 파일 이름 링크 404개가 모두 블록을 폈습니다.
  - `node check_site.js <폴더> day2 ch4 ch5 ch6 ch7 --decks=est --strips=sample`(위에서 고친 마지막 검사기, 20:56~21:11): ALL CHECKS PASSED. 파일 이름 링크 636개(159개를 네 화면에서)가 모두 블록을 폈습니다.
  - 실험실 블록: `node check_lab_page.js --serve ../../site/out <키>/index.html <폴더>`를 다섯 페이지에 `--csp` 없이 한 번, 붙여서 한 번 돌렸습니다. 열 번 모두 OK입니다. 3장은 블록 11개, 예제 30개, 재생 2개와 장면 1개, 4장은 블록 7개, 예제 37개, 재생 3개와 장면 2개, 5장은 블록 5개와 예제 26개, 6장은 블록 5개, 예제 36개, 재생 4개(`--replays 4`), 7장은 블록 5개와 예제 30개입니다. 빈 캔버스는 없습니다.
  - 주소로 바로 열기: 새 5장과 7장을 `#code-<파일>` 주소로 열면 그 블록이 펴져 있습니다(`--dump-dom`). 판 18의 사본에서는 접혀 있었습니다.
- **검사기 변이 시험.** `out/`의 스크래치 사본(`chk3/mut`)에서 7장과 3장에 결함 13개를 심고 `check_site.js`를 줄임 없이 돌렸습니다(`chk3/mutate.py`, `chk3/mutrun.log`). 13개를 네 화면에서 모두 잡았고, 심지 않은 실패는 없었습니다. 실패는 70줄입니다(1280px 밝은 화면 19줄, 나머지 세 화면 17줄씩).
  - 쪽 범위: 마지막 축소판을 뺀 줄, 범위 표시만 바꾼 줄, 다음 차시의 쪽이 하나 더 든 줄, 통째로 없는 줄, 다른 차시 제목 아래로 옮긴 줄.
  - 링크: 다음 쪽으로 가는 축소판, 다른 교안으로 가는 축소판, 다음 쪽으로 가는 줄 제목, 다음 쪽으로 가는 실험실 슬라이드 링크.
  - 그림: 다른 교안의 스프라이트를 쓰는 축소판, 옆 칸을 보여 주는 축소판.
  - 코드 블록: id가 바뀐 블록, 펴지 않는 스크립트.
  - 옆 칸을 보여 준 축소판의 픽셀 차이는 8.4로 한계 10보다 작았습니다. 이웃 칸과의 비교와 칸 자리 검사가 잡았습니다. site:linkB가 한계를 10으로 올린 것은 이 때문에 문제가 되지 않습니다.
- **그 밖의 시험.** `test_site.py` 14,712개 확인 ALL CHECKS PASSED. `test_decks.py` 11,651개 확인 ALL CHECKS PASSED. `R/lab`의 `embed.py` OK, `node test_lab.js` ALL CHECKS PASSED. 5장 `node test_widgets.js` 통과, 7장 68 통과.
- **본 그림.** 5장 슬라이드 줄(1280px 밝은 테마), 7장 슬라이드 줄 처음(400px 밝은 테마)과 끝(1280px 어두운 테마), 5장 맨 위(400px 어두운 테마), 7장 맨 위(1280px 밝은 테마), 5장 20차시 실험실 블록(400px 어두운 테마). 모두 표시와 맞습니다. 3장 슬라이드 줄과 맨 위(1280px 밝은 테마), 4장 슬라이드 줄(1280px 어두운 테마)과 맨 위(400px 밝은 테마), 6장 슬라이드 줄 처음(400px 어두운 테마)과 끝(1280px 밝은 테마), 4장 16차시의 b15 장면(400px 어두운 테마), 6장 25차시의 b08 재생(1280px 밝은 테마, `--csp`)도 보았고 표시와 맞습니다. 6장 교안 5쪽 그림은 따로 그려 슬라이드 그림과 나란히 보았습니다. 상자, 화살표, 차시 표시가 교안과 맞습니다. 교안의 상자 이름은 "2일차 순기구학"이고 이 페이지는 "3장 순기구학"이라고 적습니다.

### 다음 단계가 알아야 할 것

- 5장과 7장의 단독 빌드(`ros2.html`, `hardware.html`)는 이 단계가 다시 만들었습니다. 원래의 단독 artifact에는 게시하지 않았습니다. 합류한 페이지는 사이트로만 게시합니다.
- `R/published.json`은 고치지 않았습니다. `ch5`, `ch7`의 `updated`에 오늘 날짜가 이미 있습니다.
- 줄임 없는 `check_site.js`는 5장과 7장에 22분, 3장과 4장과 6장에 24분 걸렸습니다. 같은 때 다른 검사가 함께 돌고 있었습니다. `--strips=sample`로 다섯 페이지를 돌리면 15분입니다.
- 줄임 없는 두 실행(`green57`, `green246`)은 부작용을 고치기 전의 검사기로 돌았습니다. 슬라이드 줄 검사 코드는 그 뒤로 바뀌지 않았습니다. 두 폴더의 맨 위 그림 5장은 위에 적은 대로 벗어나 있습니다.
- 스크래치의 `chk3/` 폴더에 스크립트(`static.py`, `decompose.py`, `pdf_vs_sprite.py`, `prove_diff.py`, `mutate.py`, `cmp_tops.py`), 로그(`red.log`, `green57.log`, `green246.log`, `fix1.log`, `red2.log`, `mutrun.log`, `mutrun2.log`, `lab.log`), 스크린숏, 고치기 전 파일(`backup/`)이 있습니다. 진행 기록은 `run3/site-chapters-check.progress.md`입니다. 스크래치는 지워질 수 있습니다.
- `chk3/list-1795779576-b9c0.txt`는 판 18의 목록에서 두 줄을 `list_files`에서 본 값으로 바꾼 것입니다. 목록을 그대로 저장한 파일은 없습니다.

### 남은 것

- **슬라이드 줄에 들지 않는 쪽이 있습니다.** 줄의 범위는 `data.json`의 차시 첫 쪽에서 다음 차시 첫 쪽 앞까지입니다. 그래서 교안의 첫 차시보다 앞에 있는 표지와 도입 쪽은 어느 줄에도 없습니다. 2일차 교안 1~2쪽, MuJoCo 보강 1~3쪽, ROS 2 교안 1~3쪽, URDF 교안 1~5쪽, 하드웨어 개선본 1~2쪽, 11/23 판 1~7쪽입니다. 6장 본문이 다시 그린 교안 5쪽 그림도 여기에 듭니다. 슬라이드 보기에서는 모두 볼 수 있습니다.
- **마지막 차시의 줄은 정리와 부록 쪽까지 싣습니다.** 5장 23차시 줄은 91~114쪽인데 절 머리의 범위는 91~109입니다. 6장 28차시는 85~113쪽과 85~104, 보강 1~48쪽과 1~44입니다. 7장 25차시는 52~67쪽과 52~66입니다. 줄 제목은 뒤의 쪽도 그 차시로 적습니다. 고치려면 `decks_site.py`의 규칙이나 `data.json`에 끝 쪽을 넣어야 합니다.
- 7장 `so101_wave.png`의 설명은 "50Hz로 보낸 6.5초 궤적"입니다. `trajectory.py`의 궤적은 6초이고 6.5초는 `b20`이 고리를 도는 시간입니다. `R/ch7/page/build.py`의 설명 글이고, 고치려면 7장을 다시 빌드해야 합니다.
- `check_site.js`는 기대하지 않은 줄을 만나면 제목의 기댓값을 "undefined"로 적습니다. 실패로는 잡지만 글이 어색합니다.
- `REVIEW.md` 4절 "다음에 각 페이지를 다시 빌드할 때 할 것"의 항목들과 4장 본문의 두 가지(읽기 전에의 만드는 사람용 글, en 대시 2개)는 이번 실행의 일이 아니어서 그대로입니다.
- 클로드 화면(claude.ai)에서 판 16부터 19까지를 직접 열어 본 사람은 없습니다. 학습자가 장 페이지에서 슬라이드 줄의 축소판이 보이는지, 축소판을 누르면 슬라이드 보기가 그 쪽에서 열리는지, 5장과 7장의 실험실 블록에서 파일 이름을 누르면 코드 블록이 펴지는지, 6장과 7장의 위젯과 4장의 3D 재생이 도는지 확인해야 합니다.
- `SP/HANDOFF.md`와 `CLAUDE.md`에 판 19를 적는 일은 메인 세션의 몫입니다. 각 장의 `STATE.md`(`R/ch5`, `R/ch7`)에는 이번 고침을 적지 않았습니다.

## site:refs:check 두 번째, site:linkC 점검 (2026-11-27 23:50)

site:linkC가 한 일(팀프로젝트 교안의 수업 날짜 고침, 위키와 자료실과 노름과 랭크와 꺼내는 순서의 다시 게시)을 따로 점검했습니다. 결함을 찾지 못했습니다. 그래서 고친 코드와 다시 게시한 파일이 없습니다. 사이트는 그대로 판 19(판 id `1795779576-b9c0`, 파일 223개, 65,326,471바이트)입니다. 이 단계는 두 번 돌았습니다. 첫 시도는 21:14에 시작해 21:21에 사용 한도로 멈췄고, 둘째 시도는 23:15부터 23:50까지 돌았습니다. 첫 시도가 남긴 결과는 둘째 시도가 다시 확인한 뒤에 썼습니다. 스크립트와 로그는 스크래치의 `refs2/`(첫 시도)와 `refs3/`(둘째 시도)에 있습니다.

### 게시본과 `out/`

- 사이트 주소를 `read`하고 `list_files`를 받았습니다. 판은 `1795779576-b9c0`이고 파일은 223개입니다.
- `refs3/cmp_live.py`(이 단계가 쓴 스크립트)로 목록 전체를 `SP/site/out`과 견주었습니다. 주 페이지를 뺀 222개가 크기와 sha256 앞 32자리까지 같습니다. 빠진 파일과 남는 파일이 없습니다. `publish_files.json`의 222개 항목도 경로와 내용 유형이 목록과 같습니다.
- 게시된 주 페이지(254,476바이트)는 게시 뼈대 530바이트, 줄바꿈, 로컬 `out/index.html`(253,930바이트, sha256 `7d7f07c6c6d17340`), 닫는 태그 순서입니다.
- `read_file`로 아홉 파일(`index.html`, `wiki`, `materials`, `linalg`, `trainer`, `decks/team1`~`team4`의 `index.html`)을 받아 `cmp`로 견주었습니다. 여덟 파일은 `out/`과 바이트까지 같고, 주 페이지는 위의 순서 그대로입니다.
- `decks/` 아래 폴더는 15개입니다. `agent1`, `agent2`로 시작하는 경로가 없고, `out/`의 글 파일 58개에 `agent1`, `agent2`, 에이전트 특강이라는 글이 없습니다. `decks/search.json`은 교안 15개, 872쪽입니다.

### 수업 날짜

- `refs3/mydates.py`가 `gen_data.py`의 `DAYS`를 `ast`로 읽어 교안마다 쓴 날을 따로 셌습니다. 키트의 함수는 부르지 않았습니다.

| 교안 | `DAYS`에서 센 날 |
| --- | --- |
| basics1 | 11/16, 11/17 |
| basics2 | 11/17 |
| mujoco | 11/18 |
| ros2 | 11/19, 11/20 |
| urdf | 11/20 |
| urdf28, hw2, team1 | 11/23 |
| hw, team2, team3 | 11/24, 11/25 |
| est | 11/25, 11/26 |
| team4 | 11/26 |
| est0, makeup | 없음 |

- 게시된 주 페이지의 교안 목록 15칸, 교안 카드 머리 15개, 슬라이드 보기 15개의 "수업" 칸, `data.json`의 `dates`가 모두 이 표와 같습니다. 주 페이지의 날짜별 진도에서 교안 이름이 나오는 날도 이 표와 같습니다. "수업 기록 없음"은 `est0`과 `makeup`에만 있습니다(주 페이지 2곳, 보기 2곳).
- 수업 정리(`C:/opt/sesac/robotics/docs/2026년 11월 16~26일 로봇 AI 수업 정리.md`)의 14~17줄과 31~36줄도 같은 날을 적고 있습니다. 팀프로젝트 1일차는 11/23, 2일차와 3일차는 11/24~25, 4일차는 11/26입니다.
- 고친 코드를 읽었습니다. `build_slot()`이 `(교안, None)` 열쇠로 날짜를 남기고, 이 열쇠를 읽는 곳은 `build_decks()`의 교안 날짜 한 줄뿐입니다. 차시별 날짜를 찾는 코드는 `(교안, 차시)` 열쇠만 보므로 영향이 없습니다.
- 고침을 뺐을 때: 첫 시도가 `SP`의 스크래치 사본(`refs2/sp`)에서 해 보았습니다. 첫 시도의 기록으로는 고친 줄만 빼면 `gen_data.py`가 `deck team1: class dates []`에서 멈춥니다. 지키는 검사를 부르는 줄까지 빼면 `test_decks.py`가 11,655개 가운데 20개 실패합니다(`team1`~`team4`에 다섯 가지씩). 둘째 시도는 그 로그와 해시 목록을 확인했습니다. 고침을 뺀 `out/`은 다섯 파일만 다르고, 그때의 주 페이지 sha256은 판 15~17의 주 페이지(`4bb61168aa...`, 253,870바이트)와 같습니다. 사본을 되돌린 뒤의 전체 빌드는 `out/` 223개를 바이트까지 다시 만듭니다.
- `test_site.py`는 이 결함을 알아채지 못합니다(고침을 빼도 14,712개 통과). 수업 날짜는 `test_decks.py`가 지킵니다.

### 주 페이지의 동작

- `refs3/main_check.js`(이 단계가 쓴 스크립트)를 headless Edge에서 1280px와 400px, 밝은 테마와 어두운 테마로 돌렸습니다. 1,340개 확인이 모두 통과했습니다.
- 교안 목록과 교안 카드: 화면에 보이는 날짜 글 30개가 `data.json`과 같습니다.
- 슬라이드 글 찾기 네 말: `칼만 이득` 17쪽(`est`), `robot_state_publisher` 28쪽(`urdf`), `Feetech` 22쪽(`hw`), `팀 차터` 10쪽(`team1`). 쪽 수와 결과 순서가 `search.json`으로 센 것과 같고, 결과를 누르면 그 교안의 그 쪽이 위에 붙는 막대 아래에 그려져 있습니다.
- 차시 칩: 11/19, 11/25, 11/23의 칩이 글과 링크까지 `data.json`과 같습니다. 11/23에는 "p.28까지" 칩과 팀프로젝트의 "전체 16쪽" 칩이 있습니다. 날마다 첫 칩과 마지막 칩을 눌렀습니다.
- 슬라이드 링크는 화면마다 13번 눌렀습니다(찾기 결과 4, 칩 6, 교안 카드의 쪽 링크 3). 모두 그 쪽에서 멈추고 그림이 그려져 있습니다.
- 자습 링크 셋(`ch5/index.html#s19`, `ch7/index.html#s25`, `ch6/index.html#s28`)과 실험실 링크 셋이 그 자리로 갑니다.
- 실험실 목록: 장 8개, 묶음 34개, 예제 184개가 `data.json`과 순서까지 같습니다. 자습 블록 링크가 있는 예제는 159개입니다. 6장의 예제 링크 하나를 눌러 그 블록이 열리는 것을 보았습니다.
- 콘솔 오류, 없는 파일 요청, 가로 스크롤이 없습니다.
- 첫 실행은 4개가 실패했습니다. 스크립트가 "p.28까지" 칩을 기대값에 넣지 않았기 때문입니다. `data.json`의 `until` 값이 28이라 페이지가 맞습니다. 기대값을 고친 뒤 다시 돌려 모두 통과했습니다.

### 네 페이지

- 링크(`refs3/links.py`, 첫 시도가 쓴 스크립트, 키트를 가져다 쓰지 않음): 네 페이지와 주 페이지의 `<a>` 1,005개를 보았고 3,203개 확인이 통과했습니다. 합류한 페이지로 가는 링크는 모두 상대 경로이고 `target`이 없습니다. 가리키는 파일과 앵커가 게시 목록에 있습니다. claude.ai 주소를 `href`로 가진 링크는 사다리와 강의 코드 실험실 사본뿐입니다.
- 3장과 4~7장으로 가는 링크 수를 따로 셌습니다. 위키 26개, 자료실 16개, 노름과 랭크 15개, 꺼내는 순서 6개입니다. 합류 목록 한 줄을 더하면 site:linkC가 적은 27, 17, 16, 7과 같습니다.
- 브라우저에서 누르기(`refs3/bodylinks_check.js`, 1280px 밝은 테마와 400px 어두운 테마): 막대 밖의 사이트 링크는 위키 24개(본문 17, 함께 보기 7), 자료실 18개(본문 15, 함께 보기 3), 노름과 랭크 16개, 꺼내는 순서 1개입니다. 세 개에 하나꼴로 23개를 화면마다 눌렀습니다. 모두 같은 탭에서 사이트 안의 그 페이지가 열리고 그 절이 화면 위쪽에 옵니다. 100개 확인이 통과했습니다.
- 본문(`refs3/srcdiff.py`, 키트가 감싸는 소스와 조각 단위로 견줌): 노름과 랭크는 `SP/linalg/source.html`과 18조각이 다르고, 모두 감싸는 부분입니다(머리 태그 3, 스타일과 막대 2, 함께 보기 상자 11, 막대 스크립트 1, 끝의 줄바꿈 1). 꺼내는 순서는 `SP/trainer/kkeonaeneun.html`과 5조각이 다르고, 모두 감싸는 부분입니다(머리, 스타일, 막대, 함께 보기 상자 1, 막대 스크립트). 꺼내는 순서의 소스는 줄 끝이 CRLF(692줄)이고 사이트 사본은 LF입니다. `build_site.py`가 읽으면서 바꾼 것이고 글자는 같습니다.
- 꺼내는 순서의 스크립트: 사이트 사본에서 꺼낸 스크립트가 `page_script.js`와 글자까지 같습니다(줄 끝만 다름). 그 스크립트에 `node smoke.js`를 돌리면 0으로 끝나고 출력이 소스의 것과 같습니다.
- 정답 풀이: `out/`의 글 파일 58개에 정답 페이지의 주소, `solutions.py`, `crosscheck.py`, `verify.py`, `edge-solutions`가 없습니다. `lessons/`는 두 번 나오는데 3Blue1Brown과 프로그래머스의 주소입니다. claude.ai 주소는 `pages.json`에 있는 12개뿐입니다.

### 브라우저

- `node check_site.js <폴더> wiki materials linalg trainer --decks=team1,team3`(키트의 스크립트 그대로): ALL CHECKS PASSED입니다. 1280px와 400px, 밝은 테마와 어두운 테마입니다. 콘솔 오류와 가로 스크롤이 없습니다. 수식은 위키 966개, 자료실 827개이고 오류와 남은 TeX 글이 없습니다. 데모는 위키 8개, 자료실 3개가 모두 반응합니다. 사이트 안 링크 63개를 따라갔고 새 탭 링크 8개를 확인했습니다. `team1`과 `team3` 보기의 쪽 바로 가기, 찾기, 다음 쪽이 통과했습니다.
- 노름과 랭크의 그림 조작(`refs3/widgets_check.js`, 1280px 밝은 테마와 400px 어두운 테마): 조작 147개(슬라이더, 단추, 끌 점) 가운데 142개가 그림이나 글을 바꿉니다. 나머지 5개는 바꿀 것이 없는 상태입니다. 이미 눌린 기본값 단추 3개와 화면에 보이지 않는 슬라이더 2개(`fig5-c3`, `fig5-yaw`)입니다. 캔버스 2개가 그려져 있고 콘솔 오류가 없습니다. site:linkC가 남긴 "노름과 랭크의 그림 조작은 브라우저 검사에 없음"은 이것으로 한 번 확인했습니다. 키트에는 넣지 않았습니다.
- 꺼내는 순서의 단계(같은 스크립트): 단원 6개마다 "다음"을 다섯 번, "이전"을 한 번 눌렀습니다. 답을 고르라는 단계에서는 보기나 칸을 눌러 답했습니다. 단계 수가 1에서 6까지 오르고 5로 돌아옵니다. 콘솔 오류와 가로 스크롤이 없습니다. 400px에서 나무 그림이 상자보다 넓은데, 그림 상자(`.fig`)가 제 안에서 가로로 스크롤합니다.
- 본 스크린숏 17장: 위키 맨 위(1280px 밝은 테마)와 수식(400px 어두운 테마), 자료실 맨 위(1280px 어두운 테마)와 함께 보기(400px 밝은 테마), 노름과 랭크 맨 위(1280px 밝은 테마)와 함께 보기(400px 어두운 테마)와 그림 21(1280px 밝은 테마), 꺼내는 순서 맨 위(1280px 어두운 테마, 400px 밝은 테마)와 단계를 넘긴 뒤(400px 어두운 테마), `team1` 보기(1280px 밝은 테마), `team3` 보기(400px 어두운 테마), 주 페이지의 교안 목록(1280px 밝은 테마, 400px 어두운 테마), 교안 카드(1280px 어두운 테마, 1280px 밝은 테마), 찾기 결과(400px 밝은 테마). 모두 표시와 맞습니다. 팀프로젝트 칸에 날짜가 보이고 `est0`과 `makeup` 칸에 "수업 기록 없음"이 보입니다.

### 키트의 검사와 문서

- `test_decks.py` 11,651개 확인 ALL CHECKS PASSED. `test_site.py` 14,712개 확인 ALL CHECKS PASSED. `ruff check`는 `gen_data.py`와 `test_decks.py`에서 깨끗합니다.
- `G/check_robotics.py`를 돌렸습니다(읽기만 하는 스크립트). 마지막 줄이 `OK`로 시작하고 `guide/` 아래 바뀐 파일이 없습니다. site:linkC가 메인 세션에 넘긴 확인입니다.
- `SP/decks/README.md`와 `SP/decks/STATE.md`: 두 에이전트 특강 PDF가 교안 폴더에 있다고 지금 시제로 말하는 문장이 없습니다. 맨 위 문단이 14:04부터 폴더의 PDF는 15개뿐이라고 적고, 앞 단계의 기록에 남은 17개와 994쪽은 그때의 상태라고 밝혀 둡니다. 교안 폴더를 다시 세니 PDF가 15개입니다.
- 이 단계가 고친 문서는 `SP/decks/STATE.md`의 맨 위 "지금 상태" 한 문단입니다. 판 18로 적혀 있던 것을 판 19로 고쳤습니다.

### 알아 둘 것과 남은 것

- `est0`(첫 판)의 교안 카드는 머리에 날짜가 없고 교안 목록에 "수업 기록 없음"으로 나옵니다. 같은 카드의 차시 표에는 "11/25 오전 (추정과 제어 1일차 보강판 교안)"처럼 보강판으로 수업한 날이 적혀 있습니다. `DAYS`가 이 교안을 이름으로 들지 않으므로 규칙대로이고, 전부터 그랬습니다.
- `ruff check`는 `site/test_site.py`에서 77개, `site/build_site.py`에서 33개를 냅니다. 모두 줄 길이(E501)이고 site:linkC가 바꾼 파일이 아닙니다. 그대로 두었습니다.
- 이 단계의 브라우저 스크립트(`main_check.js`, `widgets_check.js`, `bodylinks_check.js`)는 스크래치에만 있습니다. 스크래치는 지워질 수 있습니다.
- 첫 시도의 진행 기록(`run3/site-refs-check.progress.md`)에 적힌 시각은 틀렸습니다. 실제로는 21:14~21:21에 돌았습니다.
- 클로드 화면(claude.ai)에서 직접 열어 보지는 못했습니다. 학습자가 주 페이지의 교안 목록에서 팀프로젝트 교안의 날짜를 보고, 위키와 자료실의 "수업 페이지" 단추가 3장을 같은 화면 안에서 여는지 확인하면 됩니다.
- `REVIEW.md` 4절 "다음에 각 페이지를 다시 빌드할 때 할 것"의 항목들과 4장 본문의 두 가지(읽기 전에의 만드는 사람용 글, en 대시 2개)는 이번 실행의 일이 아니어서 그대로입니다.
- `SP/HANDOFF.md`와 `CLAUDE.md`에 판 19와 이 점검을 적는 일은 메인 세션의 몫입니다.

## decks:review (2026-11-28 00:06)

이번 실행(교안 슬라이드를 사이트에 넣은 실행)이 끝난 뒤의 사이트 전체를 점검했습니다. 결과와 남은 일은 `REVIEW.md`에 있습니다. 이 절은 이 단계가 바꾼 것과 게시한 판의 기록입니다. 이 단계는 2026-11-27 23:52에 시작했습니다.

### 게시한 판

- 사이트 주소: `https://claude.ai/code/artifact/6bb4fdba-0d78-4ee1-a976-0da73773178a`. 게시 전 판은 19(판 id `1795779576-b9c0`, 파일 223개, 65,326,471바이트)였고, 게시 뒤 판은 20(판 id `1795791781-7c91`, 파일 223개, 65,326,705바이트)입니다. 게시한 때는 2026-11-28 00:03입니다.
- 보낸 것: `file_path`로 `SP/site/out/index.html`, `files`로 `ch7/index.html` 하나(지도 형식, `text/html`). `capabilities`는 넘기지 않았고, 게시 뒤 목록에도 선언된 것이 없다고 나옵니다.

| 파일 | 판 19 | 판 20 | 판 20의 sha256 앞자리 |
| --- | --- | --- | --- |
| `ch7/index.html` | 470,504바이트 | 470,738바이트 | `fa137ed952722d22` |
| `index.html` | 254,476바이트 | 254,476바이트 | `57d2bdd3f6b4c208` |

- 게시 뒤 `list_files`는 파일 223개이고 `ch7/index.html`의 크기와 sha256 앞자리가 로컬 파일과 같습니다. `read_file`로 다시 받은 `ch7/index.html`은 sha256 전체(`fa137ed9...d030f00`)가 `out/`과 같고, 주 페이지는 판 19 때와 같은 파일입니다(게시 뼈대, `out/index.html` 253,930바이트 `7d7f07c6c6d17340`, 닫는 태그).
- 게시 전 확인: 판 19의 목록 223개가 `out/`과 같았습니다(스크래치 `review2/cmp_live.py`, 222개는 크기와 sha256 앞자리, 주 페이지는 뼈대를 뗀 비교). 다시 빌드한 뒤 `out/`의 해시를 앞뒤로 견주니 바뀐 파일은 `ch7/index.html` 하나입니다.

### 고친 것

- **7장 `so101_wave.png`의 설명.** "50Hz로 보낸 6.5초 궤적"이라고 적혀 있었습니다. 코드로 확인했습니다. `R/en/07-hardware/trajectory.py`의 궤적은 1.5초(준비 자세로), 3초(손 흔들기), 1.5초(쉬는 자세로)를 더한 6초이고, 그 뒤의 목표는 쉬는 자세에 머뭅니다. `b20_so101_move.py`는 `round(6.5 / PERIOD)`번, 곧 0.02초 주기로 325번 고리를 돕니다. 기록된 출력(`outputs/b20_so101_move.txt`)의 첫 줄도 325주기입니다. 그래서 `R/ch7/page/build.py`의 설명을 "50Hz로 보낸 6초 궤적(쉬는 자세, 준비 자세, 손 흔들기, 다시 쉬는 자세)과 서보가 따라간 각도. 고리는 6.5초(325주기) 동안 돌고, 마지막 0.5초의 목표는 쉬는 자세입니다."로 바꿨습니다. `R/ch7/notes.md`의 파일 목록 줄(1924행)도 "6초 궤적을 50Hz로 6.5초(325주기) 동안 보내고"로 고쳤습니다. 이 줄은 페이지에 실리지 않습니다. 본문의 "$6.5 / 0.02 = 325$주기"와 "4.5~6초에 다시 쉬는 자세로"는 전부터 맞았습니다.
- 다시 빌드한 것: `hardware.html` 401,060바이트(전 400,826), `anchors.py`, `see_also.py`(OK: 74 links), `build_site.py ch7`. 7장의 `publish_files.json`, 사이트의 `publish_files.json`과 `anchors.json`은 그대로입니다.
- 게시 전에 읽은 것: 새 사이트 사본은 게시본의 한 줄(1957행, 그림의 대체 글과 설명)만 다릅니다. 스크래치 `review2/prove_diff.py`가 게시본에 그 한 줄을 바꿔 넣으면 새 파일과 바이트까지 같음을 확인했고, 그 줄을 끝까지 읽었습니다. 주 페이지는 게시본과 같아서 다시 읽지 않았습니다.
- **`check_site.js`의 글.** 기대하지 않은 슬라이드 줄을 만나면 제목의 기댓값을 "undefined"로 적던 줄을 고쳤습니다. 이제 "found a strip that was not expected: <절 교안 차시 쪽>, title ... No strip was expected there ..."라고 적습니다. 스크래치 사본(`review2/mut`)의 7장 용어집 절에 줄 하나를 심어 돌리니 네 화면 모두 이 글이 나왔고 "undefined"는 없었습니다(`review2/mutrun.log`, 실패 12줄, 종료 코드 1).
- `README.md`에 "교안 슬라이드가 들어오는 곳" 절을 넣었습니다. `build_site.py`가 `decks_site.py`를 가져다 쓰는 것, `check_site.js`가 `--decks`와 장 페이지에서 보는 것, 무엇이 바뀌면 무엇을 다시 돌리는지입니다.

### 검사 (2026-11-27 23:55 ~ 2026-11-28 00:05)

- `test_site.py` 14,712개 확인 ALL CHECKS PASSED. `test_decks.py` 11,651개 확인 ALL CHECKS PASSED. 7장 `node test_widgets.js` 68 통과. `R/lab`의 `embed.py` OK, `node test_lab.js` ALL CHECKS PASSED. `ruff check`는 `R/ch7/page/build.py`에서 고치기 전과 같은 153개(줄 길이 151, 글자 2)를 냅니다.
- `node check_site.js <폴더> ch7 --strips=sample --decks=hw,hw2`(고친 검사기, 새 `out/`): ALL CHECKS PASSED. 1280px와 400px, 밝은 테마와 어두운 테마입니다. 줄 40개, 축소판 568개, 픽셀 비교 120번, 슬라이드 링크 16개, 파일 이름 링크 120개가 모두 블록을 폈습니다(네 화면 합계).
- 5장과 7장의 코드 블록 펴기(site:chapters:check의 고침)를 따로 확인했습니다. `R/ch5/page/page.js`와 `R/ch7/page/page.js`의 13줄은 `R/ch4/page/page.js`의 89~101행과 글자까지 같습니다(`diff`). 스크래치 `review2/opener_check.js`로 사이트 사본을 headless Edge에서 열었습니다. `#code-b06_msg_python.py`(5장), `#code-b20_so101_move.py`(7장) 주소로 열면 그 블록만 펴져 있습니다. 주소 없이 열면 누를 두 블록이 접혀 있고, 실험실 블록의 파일 이름 링크를 페이지마다 둘씩 마우스 클릭으로 누르면 그 블록이 펴지고 주소가 바뀝니다. 1280px와 400px에서 50개 확인이 통과했습니다.
- 7장 그림 설명을 네 화면(1280px와 400px, 밝은 테마와 어두운 테마)에서 찍어 보았습니다. 그림의 시간축이 6.5초까지이고 6초 뒤가 평평해서 새 설명과 맞습니다. 가로 스크롤이 없습니다.
- 사이트 전체의 정적 점검(스크래치 `review2/static_review.py`, 키트를 불러 쓰지 않음): 9,924개 확인 통과. 내용은 `REVIEW.md` 2절에 있습니다. `review2/cells.py`는 스프라이트의 칸 1,744개(그림 872, 축소판 872)가 모두 그려져 있음을 확인했습니다.

### 다음 단계가 알아야 할 것

- 7장의 단독 빌드(`hardware.html`)는 이 단계가 다시 만들었습니다. 원래의 단독 artifact에는 게시하지 않았습니다.
- `R/published.json`은 고치지 않았습니다. `ch7`의 `updated`는 2026-11-27이고, 이번 게시는 2026-11-28 00:03입니다. 날짜를 맞추려면 메인 세션이 `ch7`과 `index`의 `updated`를 2026-11-28로 바꾸면 됩니다.
- `SP/decks/STATE.md` 맨 위 "지금 상태" 문단과 `SP/HANDOFF.md`는 아직 판 19로 적혀 있습니다. `R/ch7/STATE.md`에도 이번 고침이 없습니다. 이 단계의 쓰기 범위 밖이라 그대로 두었습니다.
- 400px에서 `#code-<파일>`로 내려가면 위에 붙는 목차 막대가 코드 블록의 파일 이름 줄을 가립니다. 코드는 보입니다. 장 페이지 다섯이 같고, 고치려면 각 페이지의 `style.css`에서 `.code`에 `scroll-margin-top`을 주고 다시 빌드해야 합니다.
- 스크래치의 `review2/` 폴더에 이 단계의 스크립트와 로그, 고치기 전 파일(`backup/`)이 있습니다. 진행 기록은 `run3/decks-review.progress.md`입니다. 스크래치는 지워질 수 있습니다.

## kit:decks, 판 21 (2026-12-01 14:40)

메인 세션이 게시했습니다. `workflow/robotics-team.js`의 `kit:decks` 단계가 사용 한도에 세 번 끊겨서, 단계가 끝낸 일(빌드, 검사, 읽기)을 이어받았습니다. 자세한 기록은 `decks/STATE.md`의 "kit:decks와 판 21"에 있습니다.

- **판:** 21, 판 id `1796103663-1a42`. 파일 252개, 74,191,436바이트입니다(판 20은 223개, 65,326,705바이트).
- **보낸 파일 32개:** `index.html`, `decks/covers.webp`, `decks/search.json`, 그리고 `decks/vision/`(11개), `decks/vision0/`(9개), `decks/team5/`(5개), `decks/team6/`(4개)입니다. 나머지 220개는 판 20 그대로입니다.
- **주 페이지에서 달라진 것:** 교안 19개와 1,067쪽, 2026-11-30 수업일, 책 9장과 10장, 새 교안 넷의 목록과 쪽 찾기입니다.
- **확인:** 게시한 뒤 보낸 32개를 내려받아 `site/out`과 바이트까지 같음을 보았습니다. `test_site.py` 16,626개 검사와 `decks/test_decks.py` 14,077개 검사가 통과했습니다.
- **다음 단계가 알아야 할 것:** 2026-12-01에 생긴 교안 PDF 하나가 아직 키트에 없습니다(`gen_data.py`의 `EXCLUDED_PDFS`에 잠시 적어 둠). `site/out`은 판 21과 같습니다.

## kit:day1201, 판 22 (2026-12-01 18:31)

`workflow/robotics-team.js`의 `kit:day1201` 단계가 게시했습니다. 2026-12-01 아침에 저장된 교안(`vision2`)을 넣은 판입니다. 자세한 기록은 `decks/STATE.md`의 "kit:day1201과 판 22"에 있습니다.

- **판:** 22, 판 id `1796117460-7fd0`. 파일 264개, 79,442,577바이트입니다(판 21은 252개, 74,191,436바이트).
- **보낸 파일 17개:** `index.html`, `decks/covers.webp`, `decks/search.json`, `decks/est/index.html`, `decks/vision/index.html`, 그리고 `decks/vision2/`(12개)입니다. 나머지 247개는 판 21 그대로입니다.
- **주 페이지에서 달라진 것:** 교안 20개와 1,162쪽, 2026-12-01 수업일(오전은 교안 전체만 가리키고 오후는 기록 없음), 새 교안의 카드와 차시 표, 9장과 10장의 교안 줄입니다. 머리말의 기간은 "11월 16일부터 12월 1일까지"처럼 달을 함께 적습니다. 수업 정리에 없는 날을 알리는 두 문장은 날짜 아래 메모를 가리킵니다. 게시된 판 21과의 차이 25곳을 모두 읽었습니다.
- **슬라이드 보기 둘이 달라진 까닭:** `est`와 `vision`의 "텍스트 보기" 글에서 잘못 든 빈칸을 뺐습니다(`decks/gen_decks.py`의 `join_blanks()`). 게시된 판 21의 두 파일과 빈칸만 다름을 확인했습니다. 장 페이지와 다른 슬라이드 보기 17개는 바뀌지 않았습니다.
- **확인:** `test_site.py` 17,418개 검사와 `decks/test_decks.py` 15,072개 검사가 통과했습니다. `check_site.js`는 주 페이지, 꺼내는 순서, 슬라이드 보기 셋(`vision2`, `est`, `vision`)에서 통과했습니다(`--strips=sample`, 18:25~18:29). 게시한 뒤 보낸 파일 여덟 개를 내려받아 `site/out`과 같음을 보았습니다.
- **다음 단계가 알아야 할 것:** `site/out`은 판 22와 같습니다. `site/publish_files.json`은 파일 263개(주 페이지 제외)를 적습니다. 교안 폴더의 PDF 20개가 모두 키트에 있고, `EXCLUDED_PDFS`에는 에이전트 특강 두 이름만 있습니다. 2026-12-01의 진도는 학습자의 답을 기다립니다. 9장과 10장의 자습 페이지는 아직 없어서, 새 교안의 차시에는 자습 링크와 슬라이드 줄이 없습니다.

## team:page, 판 23 (2026-12-01 19:07)

`workflow/robotics-team.js`의 `team:page` 단계가 게시했습니다. 팀프로젝트 세트의 페이지(키 `team`)가 사이트에 들어온 판입니다. 페이지의 기록은 `R/team/STATE.md`의 "team:page" 절에 있습니다.

- **판:** 23, 판 id `1796119638-c2f3`. 파일 267개입니다(판 22의 264개에 `team/index.html`, `team/img/scene_v0.png`, `team/img/scene_v0_top.png`가 더해짐). `out/`은 80,269,308바이트입니다.
- **보낸 파일 34개:** `index.html`, `site.json`, `team/`의 셋, 그리고 다른 페이지 아홉(`ch4`, `ch5`, `ch6`, `ch7`, `day2`, `linalg`, `materials`, `trainer`, `wiki`)과 슬라이드 보기 스무 개의 `index.html`입니다. 그림 묶음과 실험실 파일은 판 22 그대로입니다.
- **모든 HTML을 다시 보낸 까닭:** 페이지가 하나 늘면 내비게이션 막대의 목록과 페이지마다 든 스크립트의 페이지 표가 바뀝니다. 이 둘은 빌드할 때 `pages.json`에서 만들어 넣으므로, 새 페이지를 더하면 모든 페이지와 슬라이드 보기를 다시 만들어 보내야 합니다. `site.json`만으로 되는 것은 이미 `pages.json`에 있는 페이지의 합류 여부입니다.
- **게시 전에 읽은 것:** 게시본(판 22) 서른 파일을 내려받아 새 파일과 태그 단위로 견주었습니다(스크래치 `teampage4/tools/diff_live.py`, 결과 `teampage4/diff_live.txt`). 달라진 곳은 서른세 가지이고 모두 읽었습니다. 내비게이션의 새 항목, 스크립트의 페이지 표와 한 줄, 함께 보기 여섯 줄(4장 하나, 5장 셋, 6장 하나, 7장 하나), 팀프로젝트 교안 여섯의 자습 줄, 주 페이지의 링크들입니다. 새 페이지는 원본을 모두 읽었고, 원본에서 오지 않은 부분은 읽기 사본(`teampage4/team.reading.txt`)으로 읽었습니다.
- **확인:** 게시한 뒤 다섯 파일(`team/index.html`, `team/img/scene_v0_top.png`, `decks/team3/index.html`, `ch5/index.html`, `site.json`)을 내려받아 `out/`과 바이트까지 같음을 보았습니다. `test_site.py` 19,477개 확인과 `decks/test_decks.py` 15,737개 확인이 통과했습니다. `check_site.js`는 `team`과 주 페이지, 슬라이드 보기 둘(`team1`, `team5`)에서 통과했습니다(`--strips=sample`, 18:56~19:02).

### 키트에 더한 것

**따로 서는 artifact가 없는 페이지.** `team`은 사이트에만 있는 첫 페이지입니다. 그런 페이지는 `pages.json`의 `url`에 사이트의 딥 링크(`<색인 주소>#<key>`)를 적습니다. 절의 주소는 `#` 대신 `/`로 잇습니다(`<색인 주소>#team/day3`). 주 페이지의 스크립트가 여는 꼴과 같습니다.

- `nav.py`: `page_address(page, anchor)`가 그 주소를 만들고, `split_address(url, pages)`가 주소를 (페이지, 절)로 되돌립니다. `link_attrs()`와 `external_attrs()`가 `page_address()`를 씁니다. 페이지 스크립트의 `show()`도 같은 규칙으로 주소를 잇습니다.
- `build_site.py`: `rewrite_links()`가 `split_address()`로 링크의 페이지를 찾습니다. 그래서 수업 색인이 적은 `…#team/day1` 링크가 `team/index.html#day1`이 됩니다.
- `R/course-index/gen_data.py`: `published.json`의 항목에 `url`이 없고 `site_path`가 있으면 주소를 딥 링크로 잡습니다. `R/published.json`의 `team`에는 그래서 `url`이 없습니다.

**교안 전체가 가리키는 자습 절.** 팀프로젝트 교안은 차시가 없습니다. 그런 교안이 자습 절 하나를 가리키고, 그 절에 교안 전체의 슬라이드 줄 하나가 놓이게 했습니다.

- `gen_data.py`: `DECK_SECTIONS`(교안 id에서 페이지 키와 절 id로). `data.json`의 교안에 `study`가 생기고(차시의 `study`와 같은 모양), 날짜별 진도의 교안 전체 줄에도 `study`가 생깁니다. `STUDY_PAGES`와 `PAGE_NOTES`에 `team`을 더했습니다.
- `R/course-index/build.py`: 날짜별 진도의 팀프로젝트 칸에 "자습" 줄이, 교안 카드에 "자습 절" 링크가, 머리말의 자습 세트에 "팀프로젝트 따라잡기"가 생겼습니다.
- `SP/decks/decks_site.py`: `study_target()`이 자습 주소를 (페이지, 절)로 풉니다. `session_strips()`가 차시 없는 교안의 `study`를 보고 1쪽부터 끝 쪽까지의 줄을 만듭니다. 그 줄은 `data-session="all"`이고 제목이 "…(교안 전체)"입니다. 슬라이드 보기 머리에 "자습:" 줄이 생깁니다.
- `check_site.js`: `studyOf()`와 `stripsOf()`가 같은 규칙을 따릅니다. `SP/decks/test_decks.py`: `SOURCES`에 `team`을 더했고, 교안 전체 줄이 1쪽부터 끝 쪽까지인지 봅니다.
- 페이지 원본의 교안 쪽 표시는 실험실 블록의 것과 같은 `span.lab-deck-ref`입니다. `link_lab_refs()`는 고치지 않았습니다.

**그 밖에.** `pages.json`에 묶음 "팀프로젝트"와 페이지 `team`을 더했습니다. `links.json`에 함께 보기 19개를 더했습니다(`team`에서 나가는 13개, `team`으로 들어오는 6개. 모두 93개). `README.md`에 따로 서는 artifact가 없는 페이지와 교안 전체의 줄을 적었습니다.

### 다음 단계가 알아야 할 것

- `site/out`은 판 23과 같습니다. `site/publish_files.json`은 파일 266개(주 페이지 제외)를 적습니다.
- 페이지를 새로 더하는 단계(다음은 join:extra)는 모든 페이지와 슬라이드 보기 스무 개를 다시 만들어 보내야 합니다. `decks_site.py`를 먼저 돌리고 `build_site.py`를 키 없이 돌립니다. 게시 전에는 `teampage4/tools/diff_live.py`처럼 게시본과 견주어 달라진 곳만 읽으면 됩니다.
- `check_site.js`의 장 페이지 검사는 교안 쪽 링크(`a.lab-deck-ref`)가 하나 이상 있기를 요구합니다. `team`은 191개입니다.
- `ruff check`는 `nav.py`와 `build_site.py`에서 줄 길이만 152건을 냅니다(고치기 전 147건). 다른 규칙의 지적은 없습니다.
- `guide/check_robotics.py`는 전과 같은 세 줄로 FAIL입니다. 이 단계의 변경으로 달라진 것은 없습니다.

## team:check, 판 24 (2026-12-01 23:50)

`workflow/robotics-team.js`의 `team:check` 단계가 게시했습니다. 검사와 고친 것의 기록은 `R/team/STATE.md`의 "team:check" 절에 있습니다.

- **판:** 24, 판 id `1796136629-dfa8`. 파일은 그대로 267개입니다. `out/`은 80,272,757바이트입니다.
- **보낸 파일 4개:** `index.html`, `team/index.html`, `ch5/index.html`, `decks/vision2/index.html`입니다. 나머지 263개는 판 23 그대로입니다. 빌드 전후의 `out/` 해시를 견주어 바뀐 파일이 이 넷뿐임을 보았습니다.
- **주 페이지에서 달라진 것:** 12/1은 칸 하나("이날")가 두 칸 너비로 놓입니다(`R/course-index/page.template.html`의 CSS 한 줄). 학습자가 이날 보충판 교안까지 진도가 나갔다고 적은 것만 옮겼고, 오전과 오후로 나누지 않았습니다. 날짜 아래 글, 보충판 교안의 설명(카드와 슬라이드 보기), 9장과 10장의 수업일 칸이 같은 내용으로 바뀌었습니다.
- **팀 페이지와 5장 페이지:** 팀 페이지는 강사의 동의, 학습자가 대화형 셸로 친 결과, 학습자의 요구사항 명세 20:34 저장본, "초안과 내 저장소" 상자를 반영했습니다. 5장 페이지는 꼬리말, 머리말 문단, 실행하지 못한 예제의 표시가 "이 컴퓨터에는 ROS 2와 Docker가 없어서"라고 적던 것을 고쳤습니다.
- **게시 전에 읽은 것:** 네 파일 모두 게시본(판 23과 같은 커밋의 `out/`)과 태그 단위로 견주어 달라진 곳을 모두 읽었습니다. 주 페이지 9곳, 슬라이드 보기 1곳, 5장 3곳, 팀 페이지 151줄입니다.
- **확인:** `test_site.py` 19,478개 확인과 `decks/test_decks.py` 15,737개 확인이 통과했습니다. `check_site.js <폴더> team ch5 --decks=vision2 --strips=sample`이 ALL CHECKS PASSED였습니다(23:38~23:45, 1280px와 400px, 밝은 테마와 어두운 테마). 게시한 뒤 `team/index.html`, `ch5/index.html`, `decks/vision2/index.html`을 내려받아 `out/`과 바이트까지 같음을 보았고, 주 페이지는 게시 틀(546바이트) 안에 그대로 들어 있습니다.
- **다음 단계가 알아야 할 것:** `site/out`은 판 24와 같습니다. 6장 페이지(`R/ch6/page`)의 꼬리말과 `page.js`의 표시 둘도 "이 컴퓨터에는 ROS 2(와 Docker)가 없어"라고 적습니다. 이 단계의 쓰기 범위 밖이라 고치지 않았습니다.

## join:docs, 판 25 (2026-12-02)

`workflow/robotics-team.js`의 `join:docs` 단계가 했습니다. 대화 「Determinant와 그레이디언트 개념」에서 나온 보고서 두 편을 사이트의 페이지로 넣고, 이미 있던 `linalg`와 함께 새 묶음 "수학 기초"로 모았습니다. 페이지마다의 기록은 `SP/detgrad/STATE.md`와 `SP/symbols/STATE.md`에 있습니다.

### 새 페이지와 묶음

- **`detgrad`** 「행렬식과 그레이디언트 그리고 다변수 함수」(문서 제목 「선형 근사 하나가 행렬식과 그레이디언트를 잇는다」)와 **`symbols`** 「노름, 그리스 문자, 소프트맥스와 시그모이드」(문서 제목 「기호를 읽으면 길이와 확률이 보인다」)입니다. 둘 다 따로 서는 artifact가 없고, 사이트 밖 주소는 `<색인 주소>#detgrad`, `<색인 주소>#symbols`입니다.
- **변환기 `mdpage.py`:** Markdown(제목, 절과 소절, 문단, 굵은 글씨, 링크, 코드, 파이프 표, 인용, 목록)을 linalg 페이지의 색과 글꼴과 읽기 폭으로 옮깁니다. 넓은 표는 표 상자 안에서 옆으로 밀고, 다루지 못하는 꼴은 줄 번호와 함께 멈춥니다. 정규화로 바뀌는 문자(옴 기호 U+2126 등)는 문자 참조로 씁니다. 두 빌드가 같은 모듈을 씁니다.
- **고친 곳:** `detgrad`는 없습니다. `symbols`는 세 곳입니다(옴 기호 두 곳, Markdown이 링크로 읽는 `k[B](C−[B])` 한 곳). 두 문서의 계산 예는 다시 계산해 모두 맞았습니다.
- **묶음 "수학 기초":** `pages.json`의 묶음 목록에서 "참고 자료" 다음에 두고, `detgrad`, `symbols`, `linalg`를 보고서 차례대로 넣었습니다. `linalg`는 "참고 자료"에서 옮겼습니다.
- **묶음 상자:** `pages.json`의 `families`와 `nav.family_html()`, `build_site.insert_family()`입니다. 세 페이지의 첫 `</header>` 뒤에 세 편의 차례, 한 줄 설명, 지금 페이지 표시가 들어갑니다. `symbols`에는 본문의 "앞선 보고서"와 "후속 보고서"가 어느 페이지인지, `linalg`에는 그 페이지가 말하는 "보고서"가 셋째 편이고 본문은 아직 사이트에 없다는 줄이 붙습니다.
- **함께 보기:** `links.json`에 32개를 더했습니다(모두 125개). `detgrad`에서 11개, `symbols`에서 11개, `linalg`에서 6개, `day2`에서 3개(3.5, 3.6, 3.7), `wiki`의 야코비안 문서에서 1개입니다. 야코비 행렬식과 특이 자세는 `day2`의 3.5와 3.7과 `linalg` 12절로, 행렬식과 랭크는 `linalg` 8절과 10절로, 노름은 `linalg` 6절과 7절과 그림 12, 19, 24로 이었습니다.
- **주 페이지:** "그 밖의 자료"에 두 페이지가 `linalg` 앞에 들어갔고, `linalg`의 설명에 셋째 편이라는 문장이 붙었습니다(`R/course-index/gen_data.py`의 `STUDY_PAGES`, `PAGE_NOTES`, `EXTRAS`). 사이트의 페이지 목록에 "수학 기초" 묶음이 생겼습니다.

### 세 번째 Markdown 파일

`C:/Users/user/Downloads/벡터 공간에서 노름과 랭크까지.md`(145,936바이트, 493줄)는 `linalg` 페이지와 같은 문서가 아닙니다. 제목이 「랭크는 차원을 세고 노름은 크기를 잰다」인 셋째 보고서의 본문이고, `linalg`는 그 보고서의 그림을 옮긴 페이지입니다("보고서와 함께 보는 그림"). 절 제목 1~12가 `linalg`의 절과 같고, 보고서의 그림 25개 가운데 "추가·선택"이 붙은 넷(8, 15, 22, 23)을 뺀 21개가 `linalg`의 그림 번호와 제목입니다. 1절, 8절, 12절의 문단을 견주어 보니 `linalg`는 같은 사실과 수를 짧게 다시 쓴 것이었고, 어느 쪽이 더 새 판이라는 흔적은 찾지 못했습니다. 보고서의 긴 본문, 결론, 핵심 정의, 스스로 점검하기, 추천 학습 경로는 사이트에 없습니다. 페이지는 바꾸지 않았습니다.

### 게시 (2026-12-02 00:39)

- **판:** 25, 판 id `1796139546-eae2`. 파일 269개입니다(판 24의 267개에 `detgrad/index.html`, `symbols/index.html`이 더해짐). `out/`은 80,781,505바이트입니다.
- **보낸 파일 34개:** `index.html`, `site.json`, 새 페이지 둘, 다른 페이지 열(`ch4`, `ch5`, `ch6`, `ch7`, `day2`, `linalg`, `materials`, `team`, `trainer`, `wiki`), 슬라이드 보기 스무 개의 `index.html`입니다. 페이지가 늘어 내비게이션 막대와 페이지 표가 모든 HTML에서 바뀌었기 때문입니다. 그림, 그림 묶음, 실험실 파일은 판 24 그대로입니다. 게시 전 `out/`의 해시가 판 24의 파일과 같음을 `list_files`의 해시로 확인했습니다.
- **게시 전에 읽은 것:** 바뀐 31개 HTML을 판 24에서 내려받아 태그 단위로 견주었습니다(스크래치 `docs4/tools/diff_live.py`, 결과 `docs4/diff_live.txt`). 달라진 곳은 스물두 가지이고 모두 읽었습니다. 페이지 표 스크립트, 사이트 키트의 CSS(묶음 상자), 내비게이션의 "수학 기초" 묶음, 주 페이지의 페이지 목록과 "그 밖의 자료", `linalg`의 묶음 상자와 함께 보기, `day2`와 `wiki`의 함께 보기입니다. 새 페이지 둘은 원본을 끝까지 읽었고, 원본에서 오지 않은 부분은 읽기 사본(`docs4/detgrad.reading.txt`, `docs4/symbols.reading.txt`)으로 읽었습니다. 본문 글은 원본에서 Markdown 표시를 뺀 글과 같음을 스크립트로 견주었습니다(`docs4/tools/reading_copy.py`).
- **확인:** `test_site.py` 20,761개 확인과 `decks/test_decks.py` 15,745개 확인이 통과했습니다. `check_site.js <폴더> detgrad symbols linalg --decks=basics2 --strips=sample`이 두 번 ALL CHECKS PASSED였습니다(00:20~00:26, 00:33~00:38, 1280px와 400px, 밝은 테마와 어두운 테마). 두 번째 검사 뒤에는 두 새 페이지의 꼬리말 문구와 1절 함께 보기 상자의 합침만 바뀌었습니다. 넓은 표는 따로 400px와 1280px에서 그림으로 보았습니다(24자 표, 분야별 의미 표). 게시한 뒤 `detgrad/index.html`, `symbols/index.html`, `linalg/index.html`, `site.json`을 내려받아 `out/`과 바이트까지 같음을 보았습니다.
- **고친 키트:** `nav.py`(묶음 상자와 CSS), `build_site.py`(`insert_family`), `test_site.py`(`check_families`와 묶음 문구의 원칙), `mdpage.py`(새 파일), `pages.json`, `links.json`, `README.md`(파일 표, 페이지 목록, 묶음 상자). `ruff check`는 `mdpage.py`와 두 빌드에서 깨끗합니다(파일 머리의 `noqa: E501`은 `gen_data.py`와 같은 까닭입니다).

### 다음 단계가 알아야 할 것

- `site/out`은 판 25와 같습니다. `site/publish_files.json`은 파일 268개(주 페이지 제외)를 적습니다.
- 다음 단계(join:extra)가 페이지를 더하면 이번처럼 모든 페이지와 슬라이드 보기 스무 개를 다시 만들어 보내야 합니다. 판 25와 견줄 때는 `docs4/tools/diff_live.py`를 쓸 수 있습니다.
- Markdown으로 저장한 다른 보고서도 `mdpage.py`로 같은 꼴의 페이지가 됩니다. 셋째 보고서의 본문(`벡터 공간에서 노름과 랭크까지.md`)을 넣는다면 `families`의 "수학 기초"에 더하면 됩니다. 그 보고서에는 그림 설명을 담은 인용(`> **[그림 N · …]**`)과 "함께 보기" 인용이 많아서, 넣기 전에 그 꼴을 어떻게 보일지 정해야 합니다.
- 이 저장소의 편집 도구는 쓰는 글을 NFC로 바꿉니다. 옴 기호(U+2126) 같은 문자는 코드에서 이스케이프로만 적습니다(`SP/symbols/build.py`).

## join:lab, 판 26 (2026-12-02)

`workflow/robotics-team.js`의 `join:lab` 단계가 했습니다. 학습자의 artifact 「강의 코드 실험실 (사본)」을 사이트의 페이지 `labcopy`로 넣었습니다. 실험실 zip을 고르면 강의실 실험실 화면을 여는 첫 화면(loader)입니다. 페이지의 기록은 `SP/labcopy/README.md`와 `SP/labcopy/STATE.md`에 있습니다.

### 페이지와 키트에 더한 것

- **원본 그대로.** `SP/labcopy/source.html`은 학습자 저장소의 `mujoco_webasm/강의 코드 실험실 (사본).html`(커밋 787ab86)과 게시된 artifact(판 1795603939-3bf1)의 페이지 파일과 바이트까지 같습니다(sha256 `781262a4…74725`). 첫 화면과 실험실이 하는 일은 바꾸지 않았습니다. zip은 사이트에 넣지 않았습니다.
- **문서 한 벌인 원본(`build_site.split_document`).** 원본은 doctype, html, head, body를 모두 가진 문서입니다. `wrap_page`는 그런 원본의 머리 요소(import map, 글꼴, 스타일)를 사이트의 머리 요소 뒤에 두고, body의 속성(`class="cg-on"`)을 사이트 사본의 body에 그대로 둡니다. charset과 viewport는 사이트의 것을 씁니다. 주 페이지에는 쓰지 않습니다(빌드가 멈춤).
- **body를 바꾸는 페이지(`pages.json`의 `keeps_nav`, `nav.keep_bar_script`).** 첫 화면은 실험실을 열 때 `document.body`를 통째로 바꿉니다. 막대 뒤의 짧은 스크립트가 body를 지켜보다가, 막대가 문서에서 빠지면 같은 요소를 body 맨 위에 다시 붙입니다. 막대의 링크와 페이지 목록의 동작이 그대로 남습니다. 막대 높이는 CSS 변수 `--site-bar-h`에 적습니다.
- **안내 상자(`site_note`, `nav.note_html`, CSS `.snote`).** 막대 아래, 첫 화면 위에 "이 사이트에서 열 때" 상자를 둡니다. zip이 사이트에 없다는 것, 보관이 artifact마다 따로라 사이트에서 zip을 한 번 더 골라야 한다는 것, 사이트는 파일 내려받기 권한(downloads capability)을 쓰지 않아 내려받기 단추가 복사 창만 연다는 것, 실험실이 열린 뒤에도 막대로 돌아간다는 것입니다. 문구는 `pages.json`에 있고 `test_site.py`가 문구 규칙을 봅니다.
- **페이지 전용 스타일(`site_css`).** `SP/labcopy/site.css`를 사이트 CSS 뒤에 넣습니다. 실험실이 열린 뒤(`html.cg-app`)에만 적용되는 두 규칙입니다. 1101px 이상에서는 실험실의 두 단 높이를 막대 높이만큼 줄입니다. 줄이지 않으면 페이지가 창보다 막대만큼 길어지고, 실험실이 목차를 스스로 스크롤할 때 막대가 화면 위로 밀려 나갔습니다(첫 시험의 1280px 어두운 테마 그림에서 찾음). 1100px 이하에서는 실험실 머리줄이 줄을 바꿉니다. 원래는 경로 글이 한 글자씩 세로로 쌓여 400px에서 머리줄이 590px쯤 됩니다(원래 artifact도 같음). 바꾼 뒤 109px입니다.
- **`pages.json`.** `labcopy`의 `link_only`를 지우고 `source`(`labcopy/source.html`), `site_path`(`labcopy/index.html`), `joined`, 위 세 키를 적었습니다. 묶음은 그대로 "함께 쓰는 것"입니다. 한 줄 설명에 사이트에서도 zip을 한 번 골라야 하고 코드는 복사만 된다는 것을 넣었습니다. 내비게이션, 주 페이지의 페이지 목록, 페이지마다 든 스크립트의 페이지 표가 이제 사이트 안의 `labcopy/index.html`로 갑니다.
- **수업 색인(`R/course-index`).** `gen_data.py`는 `labcopy`가 `link_only`일 때만 받던 것을 합류한 페이지도 받게 했고, `data.json`의 `lab.artifact`에 `url`과 `in_site`를 적습니다. `build.py`의 "강의 코드 실험실" 구역에서 "Claude artifact로 열기" 상자가 "이 사이트에서 열기"가 되었습니다. 링크는 원래 주소로 적고 `build_site.py`가 사이트 링크로 바꿉니다. 사이트에서 zip을 다시 골라야 한다는 것과 복사만 된다는 것을 같은 상자에 적었습니다. 마지막 갱신 날짜는 2026-12-02입니다. 그 밖의 `data.json`과 페이지는 바뀌지 않았습니다(빌드 전후 비교).
- **점검.** `test_site.py`: `check_documents`(문서 한 벌인 원본이 한 문서가 되는지, 원본의 스크립트와 스타일이 글자 그대로 같은 순서로 있는지, 막대 지킴 스크립트, 안내 상자, 페이지 전용 스타일), 안내 상자의 문구 규칙, body 태그에 속성이 있는 페이지의 머리 검사. `check_site.js`: 절 앵커가 없는 페이지(`labcopy`)는 딥 링크를 키만으로 열고 페이지 맨 위를 봅니다. `SP/labcopy/check_labcopy.js`: zip을 넣는 흐름(아래).

### 확인 (이 PC, headless Edge)

- `SP/labcopy/check_labcopy.js <zip 스크래치 사본> <폴더>`가 ALL CHECKS PASSED였습니다(1280px와 400px, 밝은 테마와 어두운 테마). 첫 화면의 둥근 표시 여섯 개가 모두 정상이고, `window.__cgStart`로 zip을 넣으면 실험실이 열립니다. 목차에 예제 259개, 그 가운데 zip에 있는 184개가 나옵니다. 처음 예제 b15는 브라우저에서 계산한 숫자가 검증된 영문판 출력과 같고(63.5, 30.9, 100.9, 49.3, 116.0, 57.6도), 3D 화면이 그려지고, 슬라이더를 움직이면 다시 계산합니다. b08은 "저장된 실행 결과 · 강사 PC 에서 받아 둔 것"과 강의실 출력 첫 줄, 3D 기록을 보입니다. b05는 저장된 그림(`workspace2.png`)을 zip에서 꺼낸 blob 주소로 보입니다. 그림을 넣을 때 실험실이 먼저 적은 원래 주소(`api/out/...`)가 때에 따라 404 요청 하나를 남깁니다(네 번 가운데 세 번, 첫 화면 원본의 동작이며 그림은 나옴). 점검은 이것만 세어 적고 실패로 치지 않습니다. 내려받기 단추는 복사 단추와 닫기 단추만 있는 "코드 저장" 창을 엽니다. 막대는 실험실 위에 남고, 페이지 목록이 실험실 위로 펴지고, 사이트 이름이 주 페이지로 돌아갑니다. 다시 열면 보관한 zip으로 바로 열립니다. 데스크톱에서는 막대가 창 안에 있고 페이지가 창보다 1px만 깁니다(실험실 머리줄 45px, 원래 artifact도 같음). 위의 404 말고는 콘솔 오류가 없었습니다.
- 같은 점검을 `--csp`(eval을 막고 인라인 스크립트는 허용하는 정책)로도 돌려 통과했습니다. 첫 화면은 인라인 스크립트 길로 엽니다.
- `check_site.js <폴더> labcopy --decks=basics2 --strips=sample`(01:03~01:06)과, 함께 보기 다섯을 더한 뒤 `check_site.js <폴더> ch4 labcopy --decks= --strips=sample`(01:11~01:16)이 ALL CHECKS PASSED였습니다(1280px와 400px, 밝은 테마와 어두운 테마). 절 앵커가 없는 `labcopy`로 테마 전달과 딥 링크(`#labcopy`)를 보았습니다.
- 마지막 빌드에서 `test_site.py` 21,014개 확인과 `SP/decks/test_decks.py` 15,749개 확인이 통과했습니다. `guide/check_robotics.py`는 전과 같은 세 줄로 FAIL입니다(이 단계와 상관없음).

### 함께 보기 다섯

`links.json`에 장 페이지에서 `labcopy`로 가는 함께 보기 다섯을 더했습니다(모두 130개). 각 장의 첫 실험실 블록이 있는 절입니다: `day2#s31`, `ch4#s13`, `ch5#s19`, `ch6#s24`, `ch7#s21`. 문구는 "강의 코드 실험실 (사본): 강의실 화면 그대로"와 "zip을 넣으면 이 장의 예제를 강의실 실험실 화면 그대로, 수업 원본 코드와 함께 봅니다."입니다. 장 페이지의 코드는 영어로 다시 쓴 것이고, 실험실 사본은 수업 원본 코드를 그대로 보입니다. zip에는 3장부터 8장까지의 예제 184개가 있고(1장과 2장은 목록만), 8장 칼만 필터 예제 25개는 아직 이 페이지에서만 볼 수 있습니다.

### 게시 (2026-12-02 01:17)

- **판:** 26, 판 id `1796141853-233c`. 파일 270개입니다(판 25의 269개에 `labcopy/index.html`이 더해짐). `out/`은 80,890,060바이트입니다.
- **보낸 파일 35개:** `index.html`(file_path), `site.json`, 새 페이지 `labcopy/index.html`, 다른 페이지 열둘(`ch4`, `ch5`, `ch6`, `ch7`, `day2`, `detgrad`, `linalg`, `materials`, `symbols`, `team`, `trainer`, `wiki`), 슬라이드 보기 스무 개의 `index.html`입니다. 그림, 그림 묶음, 실험실 파일은 판 25 그대로입니다. 빌드 전후 `out/`의 해시를 견주어 바뀐 파일이 이것뿐임을 보았습니다(스크래치 `labcopy4/out.before.sha256`, `out.after.sha256`). 판 25의 `list_files` 해시가 빌드 전 `out/`과 같았습니다(일곱 파일 견줌).
- **게시 전에 읽은 것:** 바뀐 33개 HTML과 `site.json`을 판 25에서 내려받아 태그 단위로 견주었습니다(스크래치 `labcopy4/tools/diff_live.py`, 결과 `labcopy4/diff_live.txt`, 긴 조각은 `tools/run_diff.py`로 줄 단위). 달라진 곳은 열두 가지이고 모두 읽었습니다. 페이지 표 스크립트(합류 목록과 `labcopy`의 경로), 사이트 CSS(주석과 `.snote`), 내비게이션과 페이지 목록의 `labcopy` 링크(새 탭에서 사이트 링크로), 장 페이지 다섯의 함께 보기 한 줄, 주 페이지의 한 줄 설명, "강의 코드 실험실" 구역의 상자, 마지막 갱신 날짜, 주 페이지 끝의 빈 줄 하나(게시 틀)입니다. 새 페이지는 원본을 끝까지 읽었고, 원본 밖의 부분(머리, 막대, 지킴 스크립트, 안내 상자, 사이트 스크립트)은 원본을 뺀 사본으로 읽었습니다.
- **게시한 뒤:** `labcopy/index.html`, `ch4/index.html`, `decks/vision2/index.html`, `site.json`을 판 26에서 내려받아 `out/`과 바이트까지 같음을 보았습니다.

### 학습자가 claude.ai에서 확인할 것

이 PC에서는 claude.ai 화면을 열 수 없습니다. 사이트의 하위 페이지에 그 화면이 거는 보안 정책(CSP)과 저장소 제한은 학습자만 볼 수 있습니다. 아래를 차례로 해 보고, 다른 것이 있으면 번호와 화면의 글을 알려 주십시오.

1. 사이트 맨 위 "페이지 목록 열기"에서 "함께 쓰는 것"의 "강의 코드 실험실 (사본)"을 누릅니다. 새 탭 없이 같은 화면 안에서 첫 화면이 열리고, 맨 위에 사이트 막대, 그 아래에 "이 사이트에서 열 때" 상자가 보여야 합니다.
2. 첫 화면 아래의 둥근 표시 여섯 개(스크립트, WebAssembly, zip 풀기, 브라우저 보관, 코드 변환기, 3D)를 봅니다. 모두 청록색 점이어야 합니다. "스크립트" 표시에 적힌 글(inline, blob, eval)과, 빨간 점이나 "쓸 수 없음"이 있는지 알려 주십시오. 빨간 점이면 그 기능을 화면이 막은 것입니다.
3. `C:\opt\sesac\robotics\mujoco_webasm\강의코드실험실-사본-전체-2026-11-25.zip`을 큰 칸에 끌어 놓거나 눌러서 고릅니다. 막대가 차고 실험실 화면이 열려야 합니다. 맨 위에는 사이트 막대가 남아 있고, 첫 예제 "position 액추에이터는 용수철"(b15)의 3D 진자 셋과, 어두운 머리줄의 "계산 …ms · MuJoCo WebAssembly"가 보여야 합니다.
4. 목차에서 4.3 `b08_free_fall.py`를 고릅니다. 머리줄에 "저장된 실행 결과 · 강사 PC 에서 받아 둔 것", 실행 출력에 "간격 0.002초: 높이 차이 -9.810mm"로 시작하는 세 줄, 3D 화면에 공 셋이 보여야 합니다. 그림이 있는 예제(예: 3장 `b05_workspace.py`)의 그림이 비면 알려 주십시오(그림은 zip에서 꺼내 blob 주소로 보입니다).
5. "내려받기"를 누르면 "코드 저장" 창에 "클립보드에 복사"와 "닫기"만 있어야 합니다. "클립보드에 복사"를 눌러 편집기에 붙여 넣어 봅니다.
6. 막대의 "로봇 수업 자습서"를 누르면 주 페이지로 돌아옵니다. 실험실 페이지를 다시 열면 zip을 고르지 않아도 바로 실험실이 떠야 합니다(2번에서 "브라우저 보관"이 청록색이었을 때).
7. 열리지 않으면 첫 화면의 빨간 글("열지 못함: …")이나 오른쪽 아래 상자("사본을 열지 못함")의 글을 그대로 알려 주십시오.

### 다음 단계가 알아야 할 것

- `site/out`은 판 26과 같습니다. `site/publish_files.json`은 파일 269개(주 페이지 제외)를 적습니다.
- `labcopy`의 원본은 고치지 않습니다. 사이트에서만 다르게 할 일은 `pages.json`의 `site_note`, `site_css`, `keeps_nav`로 합니다. zip 흐름은 `SP/labcopy/check_labcopy.js <zip> <폴더>`로 다시 볼 수 있습니다(약 30초).
- 사다리(`SP/guide`)의 막대는 아직 실험실 사본의 원래 주소로 갑니다. 사다리를 다시 빌드하면 `nav.py`의 외부 막대 규칙대로 `<색인 주소>#labcopy`로 바뀝니다. 이 단계의 쓰기 범위 밖이라 그대로 두었습니다.
- 원래 artifact(판 1795603939-3bf1)는 학습자의 것으로 남습니다. 파일 내려받기 권한이 있어 코드를 `.py.txt` 파일로 저장할 수 있는 곳은 그쪽입니다.
- `ruff check`는 고친 세 파이썬 파일(`build_site.py`, `nav.py`, `test_site.py`)에서 줄 길이(E501)만 냅니다. 이 단계가 더한 줄은 120자를 넘지 않습니다. `gen_data.py`와 `R/course-index/build.py`는 깨끗합니다.

## site:review, 판 27 (2026-12-02)

`workflow/robotics-team.js`의 `site:review` 단계가 했습니다. 실행이 끝난 사이트를 학습자가 쓰는 길로 다시 보고, 찾은 것을 고쳐 게시했습니다. 점검의 결과와 남은 일은 `REVIEW.md`(같은 날 다시 씀)에 있습니다. 스크래치 폴더는 `review4/`, 진행 기록은 `run4/site-review.progress.md`입니다.

- **시작할 때:** 판 26(`1796141853-233c`, 파일 270개). `list_files`의 해시가 로컬 `out/`과 같았습니다(HTML 표본 일곱, 나머지는 join:lab의 빌드 뒤 해시와 견줌).
- **본 것:** 링크 5,981개(갈 곳 없는 것 0), 페이지마다 들어오는 본문 링크, 수업일 칸마다의 교안, 자습, 실험실 링크, 팀 페이지와 4~7장 사이, 수학 세 편과 3장 사이. headless Edge로 링크 39개를 1280px와 400px에서 눌러 보았습니다(78번). 새 페이지 넷의 머리말과 출처, 넓은 표와 코드 블록(모두 제 상자 안에서 밂), 스크래치의 zip 사본으로 연 실험실 사본.
- **고친 것:** (1) 주 페이지에서 400px일 때 목적지가 찾기 막대 밑으로 28px 들어가던 것. `R/course-index/page.template.html`의 `scroll-margin-top` 여섯 곳이 `var(--jump,64px)`를 읽고, 짧은 스크립트가 막대 높이에 4px를 더해 `--jump`에 적습니다. 320~1280px 아홉 폭에서 목적지가 막대 바로 아래에 섭니다. (2) `links.json`에 장 사이 함께 보기 셋(4장 18차시에서 5장 19차시, 7장 24차시에서 5장 20차시, 3장 3.5에서 7장 23차시). 모두 133개입니다. (3) `pages.json`의 `labcopy.site_note` 첫 줄: 이 페이지가 학습자의 artifact를 고치지 않고 옮긴 것이고 "원래 artifact"가 그것이라는 말. (4) `SP/labcopy/check_labcopy.js`가 안내 상자의 줄 수를 `pages.json`에서 읽게 함. (5) `R/published.json`의 `updated`.
- **빌드:** `R/course-index/build.py`, `see_also.py`(OK 133개), `build_site.py day2 ch4 ch7 labcopy`. 바뀐 `out/` 파일은 다섯입니다: `index.html`, `day2/index.html`, `ch4/index.html`, `ch7/index.html`, `labcopy/index.html`(빌드 전후 해시: 스크래치 `review4/out.start.sha256`, `out.after.sha256`).
- **게시 전에 읽은 것:** 판 26의 다섯 파일을 `read_file`로 받아(`review4/live26/`) 태그 단위로 견주었습니다(`labcopy4/tools/diff_live.py`, 결과 `review4/diff_live.txt`). 차이 일곱 곳을 모두 읽었습니다. 함께 보기 셋, 주 페이지 CSS의 여섯 줄과 새 스크립트, 안내 상자 한 줄, 게시 틀의 빈 줄입니다.
- **검사:** `test_site.py` 21,029개와 `SP/decks/test_decks.py` 15,749개 확인 통과. `check_labcopy.js`(스크래치 zip 사본) ALL CHECKS PASSED. `check_site.js`의 결과와 게시 기록은 아래에 적습니다.
- **확인(headless Edge):** `node check_site.js <폴더> day2 ch4 ch7 labcopy --decks=ros2 --strips=sample`이 ALL CHECKS PASSED였습니다(03:34~03:46, 1280px와 400px, 밝은 테마와 어두운 테마). 사이트 안 링크 93개를 따라갔고 슬라이드 줄 84개, 축소판 1,016개, 실험실 파일 이름 링크 388개가 맞았습니다. 목적지 여백은 `review4/tools/barh.js`로 320~1280px 아홉 폭에서, 고른 링크는 `review4/tools/follow.js`로 다시 보았습니다.

### 게시 (2026-12-02 03:47)

- **판:** 27, 판 id `1796150816-6f51`. 파일은 그대로 270개입니다.
- **보낸 파일 5개:** `index.html`(file_path), `day2/index.html`, `ch4/index.html`, `ch7/index.html`, `labcopy/index.html`. 나머지 265개는 판 26 그대로입니다.
- **게시한 뒤:** `ch4/index.html`, `labcopy/index.html`, `day2/index.html`을 판 27에서 내려받아(`review4/live27/`) `out/`과 바이트까지 같음을 보았습니다.
- **`R/published.json`:** 판 26이 모든 페이지의 사이트 사본을 다시 보냈으므로 합류한 페이지(`day2`, `wiki`, `materials`, `ch4`~`ch7`, `team`)의 `updated`를 2026-12-02로 맞췄습니다. 판 27에서 바뀐 다섯(`index`, `day2`, `ch4`, `ch7`, `labcopy`)에는 `site_version`을 적었습니다. `gen_data.py`는 이 파일의 `url`, `file`, `site_path`만 읽으므로 색인은 바뀌지 않습니다.

### 다음 단계가 알아야 할 것

- `site/out`은 판 27과 같습니다. `site/publish_files.json`은 파일 269개(주 페이지 제외)를 적습니다.
- 주 페이지의 목적지 여백은 이제 스크립트가 잰 `--jump`입니다. 주 페이지 템플릿에 목적지가 될 요소를 더하면 `scroll-margin-top:var(--jump,64px)`를 줍니다.
- `SP/labcopy/check_labcopy.js`는 안내 상자의 줄 수를 `pages.json`에서 읽습니다. 줄을 더하거나 빼도 고칠 것이 없습니다.
- 남은 일, 학습자가 화면에서 볼 것, 학습자나 강사가 정할 것은 `REVIEW.md`의 4~8절에 있습니다.

## site:joinA, 판 28 (2026-12-02)

`workflow/robotics-next.js`의 `site:joinA` 단계가 했습니다. 1차 물결의 두 단계가 다시 만든 페이지를 사이트에 넣고 게시했습니다. 팀프로젝트 페이지(`team:day6`, 6일차 기구 설계)와 5장, 6장 페이지(`fix:ch56`, 수업 컨테이너에서 돌린 출력)입니다. 랭크 페이지(`doc:rank`)는 넣지 않았습니다. 막대가 한 번만 바뀌도록 `site:joinB`가 장 페이지들과 함께 넣습니다. 진행 기록은 `workflow/progress/site-joinA.md`, 스크래치 폴더는 `next/site-joinA/`입니다.

- **시작할 때:** 판 27(`1796150816-6f51`, 파일 270개). `list_files`의 해시가 로컬 `out/`과 같았습니다(`ch4`, `ch5`, `ch6`, `team`, `site.json`을 견줌).
- **6일차 슬라이드 줄:** 새로 고칠 것은 없었습니다. `gen_data.py`의 `DECK_SECTIONS`가 이미 `team1`~`team6`을 팀 페이지의 `day1`~`day6` 절에 잇고, 팀 페이지에 `day6` 절이 생겨 `build_site.py team`이 줄 여섯을 놓았습니다(1~17쪽, 교안 전체).
- **'초안과 내 저장소' 상자(`R/team/page/content/now.html`):** 2026-12-02 7시 10분쯤 문서 여섯이 학습자의 저장소 폴더에 들어갔다는 것과, 저장소 폴더가 이 페이지의 문서와 같고 다른 것은 파이썬 제안 세 파일과 6일차에 더한 것(새 파일 다섯, 고친 초안 다섯)뿐이라는 것을 적었습니다. 쓰기 전에 줄 끝(CRLF)을 무시하고 두 폴더를 견주어 확인했습니다. 저장소에서는 그 파일들이 아직 커밋되지 않았습니다(`git status`, 8시 기준). 팀 페이지를 다시 빌드했고, 빌드 전후 차이는 이 상자뿐이었습니다.
- **문구:** `gen_data.py`의 팀 페이지 한 줄 설명과 `pages.json`의 `team.summary`를 "1일차부터 6일차까지"로 고쳤고, `keywords`에 `mechanism design`을 더했습니다.
- **빌드:** `anchors.py`, `see_also.py`(OK 133개), `R/course-index`의 `gen_data.py`(바뀐 것은 `data.json`의 팀 한 줄 설명뿐, `course-index.html`은 그대로), `decks_site.py`(쓴 파일 0), `build_site.py team ch5 ch6`. 바뀐 `out/` 파일은 일곱입니다: `index.html`, `team/index.html`, `ch5/index.html`, `ch6/index.html`, 새 그림 `team/img/function_blocks.svg`, `modules_d06.svg`, `reach_v1.svg`(빌드 전후 해시: 스크래치 `out.start.sha256`, `out.after.sha256`). `publish_files.json`은 파일 272개를 적습니다.
- **`test_site.py`를 고침:** 코드 블록 링크 검사가 페이지 스크립트의 글(5장, 6장의 `` `<a href="#code-${esc(s)}">` ``)을 링크로 읽었고, 팀 페이지의 코드 카드(`article.draft.code`, 팀 페이지 스크립트의 `openDraft`가 엶)를 몰랐습니다. 이제 스크립트 글은 읽지 않고, 스크립트가 쓰는 링크는 페이지 데이터의 `runby` 이름으로 보고, 코드 카드와 그것을 여는 스크립트도 받아들입니다. 21,312개 확인 통과. `SP/decks/test_decks.py` 15,836개 통과.
- **`check_site.js`를 고침:** 따로 서는 빌드의 링크 수를 `<a href="#code-`만으로 세던 것을, 속성 순서와 상관없이 스크립트 밖의 링크와 `runby` 이름을 세게 했습니다. `day2`, `ch4`, `ch6`, `ch7`의 수는 그대로이고 `ch5`는 59, `team`은 7입니다.
- **확인(headless Edge):** `check_site.js <폴더> team ch5 ch6 --decks=team6 --strips=sample`(08:20에 끝남). 사이트 안 링크 74개, 슬라이드 줄 68개, 축소판 1,484개, 실험실 파일 이름 링크 404개가 모두 코드 블록을 열었습니다. 실패는 위의 링크 수 세기 둘과 아래의 5장 하나였습니다. 고친 뒤 `team ch5 --decks= --strips=sample`을 다시 돌려(08:28에 끝남) 5장의 하나만 남았습니다(4화면에서 하나씩). 6일차 줄과 400px 머리를 스크린숏으로 보았습니다.
- **남은 실패(5장, 고치지 않음):** "1 TeX delimiters left as text". `fix:ch56`이 b20 출력 아래에 붙인 비교 줄의 `grep "^\[battery"`입니다. 코드 표시 밖의 글이라 검사가 MathJax 구분자로 셉니다. 화면의 글은 맞습니다. 고칠 곳은 `R/ch5` 쪽(그 줄을 `code`로 감싸기)이라 이 단계의 쓰기 범위 밖입니다.
- **게시 전에 읽은 것:** 판 27의 `team`, `ch5`, `ch6`을 `read_file`로 받아(`live27/`) 주 페이지와 함께 태그와 줄 단위로 견주었습니다(`tools/linediff.py`, `tools/readable.py`, 결과 `d_*.txt`, `r_*.txt`). 주 페이지는 팀 한 줄 설명 하나, 5장과 6장은 출력의 출처 줄과 비교 줄, 컨테이너 출력, 렌더링 스크립트, 6장의 대역(stand-in) 출력 제거입니다. 팀 페이지는 6일차 절, 기구 설계서 초안, 고친 초안 다섯, 코드 카드 여섯, 그림 셋입니다. 코드 카드 여섯은 `R/team/repo`의 파일과 같고, 그림 셋은 저장소의 그림과 바이트까지 같고 스크립트나 바깥 주소가 없습니다. 더한 줄에서 대시, 이모지, 느낌표, 개인 경로, 답안 파일 이름을 찾았고 나온 것은 초안 머리말의 "Claude가 썼고"(이미 있던 줄, 아래)뿐이었습니다.

### 게시 (2026-12-02)

- **판:** 28, 판 id `1796167295-ec25`. 파일 273개입니다(판 27의 270개에 팀 그림 셋).
- **보낸 파일 7개:** `index.html`(file_path), `team/index.html`, `ch5/index.html`, `ch6/index.html`, `team/img/function_blocks.svg`, `team/img/modules_d06.svg`, `team/img/reach_v1.svg`. `site.json`은 바뀌지 않았습니다.
- **게시한 뒤:** `team/index.html`, `ch5/index.html`, `team/img/reach_v1.svg`를 판 28에서 내려받아(`live28/`) `out/`과 바이트까지 같음을 보았습니다.
- **`R/published.json`:** `index`, `team`, `ch5`, `ch6`에 `site_version` 28을 적었습니다.

### 다음 단계가 알아야 할 것

- `site/out`은 판 28과 같습니다.
- `rank`는 아직 `pages.json`에 없습니다. `site:joinB`가 넣으면 모든 페이지의 막대가 바뀌므로 키 없이 `build_site.py`를 돌리고 바뀐 HTML을 모두 게시합니다.
- 팀 페이지 초안 머리말의 "Claude가 썼고"는 그대로입니다(문서 다섯의 머리말). 학습자 저장소로 옮길 때 문서의 말로 고치는 일은 주 세션의 몫입니다(`team:day6`의 보고).
- 5장의 TeX 구분자 하나는 위에 적었습니다. 고치면 `build_site.py ch5`와 게시가 다시 필요합니다.

## kit:day1202, 판 29 (2026-12-02)

`workflow/robotics-next.js`의 `kit:day1202` 단계가 했습니다. 2026-12-02의 교안(`slampid`, 추정과 제어 3일차, 11~15차시, SLAM과 PID)을 슬라이드 키트와 수업 색인에 넣고 주 페이지와 함께 게시했습니다. 키트 쪽 기록은 `SP/decks/STATE.md`의 "kit:day1202와 판 29"에 있습니다. 진행 기록은 `workflow/progress/kit-day1202.md`입니다.

- **시작할 때:** 판 28(`1796167295-ec25`, 파일 273개). `list_files`의 `ch5`, `ch6`, `team`의 해시가 로컬 `out/`과 같았습니다.
- **빌드:** `R/course-index`의 `gen_data.py`(교안 21개, 수업일 12일, 장 12개)와 `build.py`, `SP/decks/decks_site.py`(슬라이드 보기 21개, 쓴 파일 13개), `build_site.py`. 키 없이 돌려서 모든 페이지가 다시 빌드되었고, 그 가운데 `ch5/index.html`, `ch6/index.html`, `team/index.html`, `team/img/modules_d06.svg`가 판 28과 달라졌습니다. 다른 단계가 그 페이지들의 원본을 판 28 뒤에 고쳤기 때문입니다(5장의 `grep` 줄을 `code`로 감쌈, 팀 그림의 글자 자리 등). 이 단계의 범위가 아니어서 네 파일을 판 28과 같은 내용(git HEAD)으로 되돌렸고 게시하지 않았습니다. 그 변경은 다음 합치기 단계가 다시 빌드해 넣습니다.
- **바뀐 `out/` 파일:** `index.html`, `decks/search.json`, `decks/covers.webp`, 새 `decks/slampid/`(11개). `publish_files.json`은 파일 283개(주 페이지 빼고)를 적습니다.
- **주 페이지의 차이(판 28과, 태그 단위로 모두 읽음):** 머리말 기간 "12월 2일까지", 마지막 수업일 12/2 (수), 교안 슬라이드 21개 1246쪽과 새 표지 카드, 날짜별 진도의 12/2 두 칸(시간표를 따랐다는 메모), 교안별 쪽 찾기의 새 교안 표, 장별 자료의 11장과 12장, 8~10장의 영문 코드 경로(그 폴더가 생겼음), 출처 줄의 "11/30, 12/1, 12/2".
- **확인:** `test_site.py` 22,060개, `SP/decks/test_decks.py` 16,791개 통과. `check_site.js <폴더> trainer --decks=slampid --strips=sample` ALL CHECKS PASSED.

### 게시 (2026-12-02 12:55)

- **판:** 29, 판 id `1796183397-1e30`. 파일 284개입니다.
- **보낸 파일 14개:** `index.html`(file_path), `decks/search.json`, `decks/covers.webp`, `decks/slampid/index.html`, `s01.webp`~`s09.webp`, `t01.webp`.
- **게시한 뒤:** `decks/slampid/index.html`, `decks/slampid/s05.webp`, `decks/covers.webp`를 판 29에서 받아 `out/`과 바이트까지 같음을 보았습니다.
- **`R/published.json`:** `index`의 `site_version`을 29로 적었습니다.

### 다음 단계가 알아야 할 것

- `site/out`은 판 29와 같습니다. 다만 `ch5`, `ch6`, `team`의 원본은 판 29보다 새롭습니다(위). 다음 `build_site.py`가 그 셋을 바꿉니다.
- 3일차 교안의 차시 표지 쪽: 11차시 4쪽, 12차시 21쪽, 13차시 37쪽, 14차시 52쪽, 15차시 69쪽. 교안 id는 `slampid`입니다.

### 학습자가 claude.ai에서 확인할 것

- 주 페이지 맨 위의 "색인의 마지막 수업일"이 12/2 (수)이고, "날짜별 진도에서 보기"가 12/2 칸으로 가는지. 그 칸 아래 메모가 시간표를 따랐다고 말하는지.
- "교안 슬라이드" 목록에 21개가 있고 "로봇 추정과 제어 3일차" 카드의 표지가 "3일차 지도를 그리며 길을 찾고 목표를 따라간다"인지. 누르면 슬라이드 보기가 열려야 합니다.
- 슬라이드 보기의 "차시별로 가기"에서 14차시를 누르면 52쪽(14차시 표지)으로 가는지.
- 주 페이지의 "슬라이드 글에서 찾기"에 "점유 격자"를 넣으면 3일차 교안의 쪽(28쪽 등)이 나오는지.

## site:joinB, 판 30 (2026-12-02)

`workflow/robotics-next.js`의 `site:joinB` 단계가 했습니다. 8장, 9장, 10장 페이지와 셋째 보고서 본문 `rank`를 사이트에 넣고, check:A가 원본에서 고친 `ch5`, `ch6`, `team`을 함께 다시 빌드해 게시했습니다. 진행 기록은 `workflow/progress/site-joinB.md`입니다.

- **시작할 때:** 판 29(`1796183397-1e30`, 파일 284개). `out/`은 판 29와 같았습니다(kit:day1202가 `ch5`, `ch6`, `team`을 판 28 내용으로 되돌려 둔 상태).
- **이름 표:** `R/en/08-kalman`, `09-robot-vision`, `10-human-pose`의 `glossary-additions.md`에서 `## 8장`, `## 9장`, `## 10장` 절을 그대로 `R/en/glossary.md` 끝에 옮겼습니다(1,037줄에서 1,715줄). 겹치는 절은 없었습니다. 합친 뒤 `day2`, `ch4`~`ch10` 페이지를 모두 다시 빌드했고 게시본이 모두 바이트까지 같았습니다(`day2`의 러너 판 `kinematics.html`만 낡은 빌드였다가 새 빌드로 바뀜, 게시하지 않는 파일).
- **`pages.json`:** `ch8`, `ch9`, `ch10`을 "장별 자습"의 `ch7` 뒤에, `rank`를 "수학 기초"의 `linalg` 뒤에 넣었습니다. 넷 다 따로 서는 artifact가 없어서 `url`은 사이트 딥 링크(`<색인 주소>#<key>`)입니다. 짧은 이름은 "8장 칼만 필터", "9장 로봇 비전", "10장 사람 자세", "노름과 랭크 본문"이고, 영어 낱말과 한 줄 설명은 각 페이지 STATE의 제안을 따랐습니다. 묶음은 네 페이지가 되었습니다. 제목을 "수학 기초 보고서 세 편"으로, lede에 "셋째 편은 그림 페이지와 본문 페이지 둘로 나뉘어 있습니다."를 더했고, `symbols`와 `linalg`의 note를 본문이 들어온 것에 맞게 고쳤고, `rank`의 note를 더했습니다.
- **`R/published.json`:** 키 `ch8`, `ch9`, `ch10`, `rank`를 `site_path`와 함께 더했습니다(`url` 없음). 게시한 뒤 `site_version`을 적었습니다.
- **수업 색인(`R/course-index`):**
  - `gen_data.py`: `STUDY_PAGES`에 `ch8`, `ch9`, `ch10`, `rank`, `PAGE_NOTES`에 넷의 설명, `EXTRAS`에 `rank`, 장 8~10의 자습 페이지. `STUDY_SECTIONS`는 `est` 1~5차시를 `ch8#s1`~`s5`, `vision2`와 `vision`의 6~8차시를 `ch9#s6`~`s8`, 9~10차시를 `ch10#s9`, `s10`으로 잇습니다. 첫 판 `est0`, `vision0`은 수업에 쓰지 않았고 내용이 같아서 잇지 않았습니다. `vision`은 11/30, `vision2`는 12/1 수업의 교안이라 둘 다 이었고, 그래서 9장과 10장 페이지의 차시마다 슬라이드 줄이 둘입니다(7장과 같은 꼴).
  - 12/1 칸은 교안 `vision2`를 통째로 적은 칸이라 차시 칩이 없습니다. 수업 기록은 그대로 두고, 통째로 적은 교안이 차시를 가지면 "자습" 줄에 그 교안의 모든 차시(6~10)를 자습 절로 잇게 했습니다(`build_slot`의 `whole_study`, `build.py`의 `ref`). 11/25, 11/26, 11/30 칸은 차시 칩에서 자습 링크가 나옵니다.
  - 실험실 칸: 8장 예제 25개는 자습 페이지에 실험실 블록이 없어서(`R/ch8/STATE.md`의 "실험실") 첫 링크를 사이트의 실험실 사본 페이지(`labcopy`)로 겁니다. 블록 안내 문장과 장 머리의 "자습 페이지의 실험실 블록은 아직 없음"도 그에 맞췄습니다. 실험실 단계가 `lessons.json`의 8장 `en_file`을 채우고 `R/ch8/page/build.py`를 다시 돌리면 블록 링크로 바뀝니다.
  - 머리말의 "자습 세트"에 8~10장을 더했습니다.
- **함께 보기(`links.json`):** 60개를 더해 193개입니다. 두 절을 읽거나 그 절의 낱말을 찾아 확인하고 골랐습니다. 8장: 7장 24차시(IMU 기울기)와 4장 17차시(MuJoCo 자이로와 가속도계)를 서로, 위키 atan2, linalg 10절, detgrad 7절, day2 3.5, 위키 야코비안, 9장 8차시, 10장 10.7절. 9장: 4장 15차시(렌더러)를 서로, 자료실 원근 변환, day2 3.6, 10장 10.5절, 8장 2차시, 6장 27차시(정적 변환)를 서로, 6장 28차시(DH 표), 7장 25차시(myCobot)를 서로, 자료실 로드리게스, linalg 10절, 팀 4일차(perception 노드)를 서로. 10장: day2 3.3(서로), 3.8, 3.4(서로), linalg 6절과 10절, 4장 15차시와 16차시, 9장 7차시와 8차시, 8장 2차시. rank: `SP/rank/STATE.md`의 후보 16줄 모두(linalg에서 rank로 가는 줄은 8, 9, 10, 12절만). 8장 STATE가 제안한 `ch8#s2`, `ch8#s5` → `labcopy`는 넣지 않았습니다. 그 페이지의 차시마다 끝에 실험실 사본으로 가는 상자가 이미 있습니다.
- **고친 것(합류를 막던 것):**
  - `R/ch10/page/build.py`: 쪽 범위 표시 11곳의 링크 글에 첫 쪽이 "58쪽" 꼴로 없어서 `check_site.js`가 실패로 보았습니다. 범위를 "교안 58쪽~74쪽"으로 적고 첫 쪽만 링크하게 고쳤습니다(8장 페이지와 같은 꼴). `R/ch10/STATE.md`에 적었습니다.
  - `check_site.js`의 `ACTIONS`에 8장 위젯 6개, 9장 위젯 5종, 10장 위젯 5개를 더했습니다.
- **빌드:** `SP/decks/decks_site.py`(슬라이드 보기 21개를 다시 씀, 페이지 목록이 바뀌어서), `anchors.py`, `see_also.py`(OK 193), `build_site.py`(키 없이), 뒤에 `ch10`만 한 번 더. `out/`에서 판 29와 다른 파일은 바뀐 37개(모든 페이지, 슬라이드 보기 21개, `site.json`, `team/img/modules_d06.svg`)와 새 29개(`ch8/` 12개, `ch9/` 9개, `ch10/` 7개, 모두 `index.html` 포함, 그리고 `rank/index.html`)입니다.
- **판 29와의 차이(주 페이지와 바뀐 페이지는 태그 단위 차이를 모두 읽음):** 모든 페이지의 내비게이션 목록과 페이지 표에 새 네 페이지, 함께 보기 상자, 묶음 상자 넷째 칸과 고친 문구. `ch5`(노트의 `grep` 줄을 `code`로), `ch6`(pymycobot 한계값을 12/2 컨테이너에서 확인했다는 문장 등), `team`(6일차 표와 `check_reach.py`의 고친 판, `modules_d06.svg`)은 check:A가 원본에서 고친 것입니다. 주 페이지는 날짜별 진도의 자습 링크(11/25, 11/26, 11/30, 12/1), 교안별 표의 자습 링크(`est`, `vision`, `vision2`), 장별 자료 8~10장의 자습 페이지, 11장의 영문 코드 경로(그 폴더가 ch11:english 단계에서 생기는 중), 8장 실험실 예제의 실험실 사본 링크, 그 밖의 자료의 `rank`입니다.
- **새 페이지를 읽은 범위:** 네 페이지의 머리말, 절 목차, 사이트가 넣은 상자(슬라이드 줄, 함께 보기, 묶음 상자)를 모두 읽었고, 본문은 처음 부분과 몇 절을 표본으로 읽었습니다. 기계 검사로 금지 문자(줄표, 느낌표, 그림 문자), 전자 우편 주소, 바깥 스크립트와 요청을 찾았습니다. 금지 문자는 `rank`에만 있었고(37곳, "랭크–퇴화차수 정리" 같은 정리 이름의 줄표), 학습자의 보고서를 바이트 그대로 옮긴 본문이라 그대로 두었습니다. 바깥 스크립트는 MathJax(cdnjs)뿐입니다.
- **확인:** `test_site.py` 26,706개, `SP/decks/test_decks.py` 18,184개 통과. `check_site.js <폴더> ch8 ch9 ch10 rank team ch5 ch6 --decks=est,vision2,vision --strips=sample`(약 3시간): 실패 11개는 모두 첫 화면(1280px 밝은 테마)의 `ch10` 쪽 범위 링크였고, 그 자리에서 고친 뒤 나머지 세 화면(1280px 어두운 테마, 400px 밝은 테마와 어두운 테마)은 고친 `ch10`을 실패 없이 지났습니다. 사이트 안 링크 198개를 눌렀고, 슬라이드 줄 128개, 축소판 2,472개, 슬라이드 링크 2,620개를 보았습니다. 뒤에 머리말 "자습 세트"만 고친 주 페이지는 `test_site.py`로 다시 보았습니다. 스크린숏은 8장 머리, 9장 슬라이드 줄, 10장 400px 어두운 테마의 줄, `rank`의 묶음 상자와 함께 보기, 주 페이지의 페이지 목록을 보았습니다.

### 게시 (2026-12-02 17:50)

- **판:** 30, 판 id `1796188148-db1c`. 파일 313개입니다(판 29의 284개와 새 29개).
- **보낸 파일 66개:** `index.html`(file_path), 바뀐 페이지 13개(`ch4`~`ch7`, `day2`, `team`, `wiki`, `materials`, `detgrad`, `symbols`, `linalg`, `trainer`, `labcopy`), 슬라이드 보기 21개, `site.json`, `team/img/modules_d06.svg`, 새 파일 29개(`ch8/`, `ch9/`, `ch10/`, `rank/index.html`). 판 29의 바뀐 HTML은 모두 `read_file`로 받아 태그 단위로 견주었습니다.
- **게시한 뒤:** `ch10/index.html`, `rank/index.html`, `ch8/img/banana.png`, `team/img/modules_d06.svg`를 판 30에서 받아 `out/`과 해시가 같음을 보았습니다.
- **`R/published.json`:** `index`, `ch5`, `ch6`, `team`, `ch8`, `ch9`, `ch10`, `rank`의 `site_version`을 30으로 적었습니다.

### 다음 단계(site:joinC)가 알아야 할 것

- 11장과 12장 페이지가 들어오면 이번처럼 `pages.json`, `published.json`, `gen_data.py`의 `STUDY_PAGES`, `STUDY_SECTIONS`(교안 `slampid` 11~15차시), `PAGE_NOTES`, 장 11과 12의 자습 페이지, 머리말 "자습 세트"(`build.py`의 목록), `check_site.js`의 `ACTIONS`를 고칩니다. 페이지의 쪽 표시는 링크 글에 "N쪽"이 들어가야 합니다(범위는 "교안 58쪽~74쪽" 꼴).
- 주 페이지의 11장 "영문 코드" 칸은 지금 `R/en/11-slam` 경로를 보입니다. ch11:english 단계가 그 폴더를 만드는 중에 빌드했습니다.
- 8장 실험실 블록은 실험실 단계(`lessons.json`의 8장 `en_file`)를 기다립니다. 그 뒤에는 `R/ch8/page/build.py`, `gen_data.py`, `build.py`, `build_site.py`를 다시 돌리면 색인의 8장 예제 링크가 실험실 사본에서 8장 페이지의 블록으로 바뀝니다.
- `ch8#s4`, `ch8#s5`에서 11장 SLAM 페이지로 가는 함께 보기를 `R/ch8/STATE.md`가 제안합니다.

### 학습자가 claude.ai에서 확인할 것

- 맨 위 "페이지 목록 열기"를 누르면 "장별 자습"에 8장, 9장, 10장이, "수학 기초"에 「랭크는 차원을 세고 노름은 크기를 잰다」가 보이는지. 누르면 그 페이지가 이 사이트 안에서 열려야 합니다.
- 주 페이지 "날짜별 진도"의 11/25와 11/26 칸에서 "자습" 뒤 번호(1~5)를 누르면 8장 페이지의 그 차시로, 11/30 칸의 6, 7은 9장 페이지로, 12/1 칸의 6~10은 9장과 10장 페이지로 가는지.
- 9장 페이지 6차시 제목 아래에 슬라이드 줄이 둘(개정판 4~18쪽, 보충판 4~19쪽) 보이고, 축소판을 누르면 그 쪽의 슬라이드 보기가 열리는지. 본문의 "교안 12쪽" 같은 쪽 번호도 슬라이드 보기로 가야 합니다.
- 10장 페이지에서 위젯(팔, 히트맵, 사이각, 거르기, 리타게팅)의 슬라이더를 움직이면 읽기 칸이 바뀌는지. 8장 페이지의 위젯 여섯도 같습니다.
- `rank` 페이지 위의 묶음 상자에 네 칸이 있고 넷째가 "지금 보는 페이지"인지, 그림 상자의 "그림 페이지에서 그림 6 보기"를 누르면 「벡터 공간에서 노름과 랭크까지」의 그림 6으로 가는지.
- 주 페이지 "강의 코드 실험실"의 8장 예제 뒤 "실험실 사본"을 누르면 실험실 사본 페이지가 열리는지.

## kit:team789, 판 31 (2026-12-02)

`workflow/robotics-next.js`의 `kit:team789` 단계가 했습니다. 팀프로젝트 7일차, 8일차, 9일차 교안의 슬라이드 보기 셋을 사이트에 넣고 주 페이지를 다시 게시했습니다. 교안 쪽 기록(쪽 구성, 글 검사, 교안 안에서 맞지 않는 곳)은 `SP/decks/STATE.md`의 "kit:team789와 판 31"에 있습니다. 진행 기록은 `workflow/progress/kit-team789.md`입니다.

- **시작할 때:** 판 30(`1796188148-db1c`, 파일 313개). `get_artifact`와 `list_files`로 확인했습니다. git에 든 `out/`의 페이지와 슬라이드 보기는 게시본과 sha256이 같았습니다(`ch10/index.html`, `team/index.html`, `decks/team6/index.html`을 견줌). 주 페이지만 달랐고, 까닭은 아래 "주 페이지는 이제 문서 한 벌"에 있습니다.
- **빌드:** `SP/decks/gen_decks.py`(새 교안 셋만 그림), `R/course-index/gen_data.py`와 `build.py`, `SP/decks/decks_site.py`(슬라이드 보기 24개 가운데 새 셋과 `search.json`, `covers.webp`만 바뀜), `build_site.py index`(주 페이지만). 다른 페이지는 다시 만들지 않았습니다.
- **주 페이지에서 바뀐 것(판 30의 게시본과 태그 단위로 견주어 모두 읽음, 10곳):** 표지 스프라이트의 칸 수(21에서 24), "교안 PDF 24개, 1313쪽", 교안 목록의 새 카드 셋(25쪽, 19쪽, 23쪽, "수업 기록 없음"), `makeup` 카드의 표지 자리(cv20에서 cv23), "이 색인이 다루는 교안 24개", 교안별 표의 새 교안 셋(경로, 메모, 부분별 쪽 링크), 12장의 "영문 코드" 칸(이번 빌드 때 `R/en/12-pid` 폴더가 생겨 있어서 경로가 보임, `ch12:english` 단계가 만드는 중), 실험실 칸의 zip 경로(2026-12-02 zip)와 복사 단추, 그 아래 새 한 줄(목록은 2026-11-25 사본의 것).
- **새 슬라이드 보기:** 틀은 `team6`의 보기와 같습니다. 머리에 파일, 쪽 수, 파일 저장 시각(2026-12-01 09:36), "수업 기록 없음", 그리고 강사의 말을 학습자가 전한 것으로 적은 메모가 있습니다. 세 교안의 글을 모두 읽었고, 전자 우편 주소, 전화번호, 바깥 주소는 없습니다.

### 주 페이지는 이제 문서 한 벌 (게시 도구가 바뀌어서)

- 판 30까지는 Artifact 도구가 `out/index.html`(`<title>`로 시작하는 조각)을 게시하면서 앞에 `<!doctype html><html><head><meta charset=utf8><meta name=viewport ...><style>...</style></head><body>`를, 뒤에 `</body></html>`을 붙였습니다. 판 30의 게시본을 `read_file`로 받아 확인했습니다(게시본 318,136바이트는 `out/index.html` 317,590바이트에 그 앞 531바이트와 뒤 15바이트를 더한 것).
- 2026-12-02 오후부터 쓰는 MCP 서버 `claude-artifacts`의 `publish_files`는 파일을 그대로 올립니다. 조각을 그대로 올리면 doctype, charset, viewport가 없는 페이지가 됩니다. 시험해 보지는 않았습니다(게시본을 깨뜨릴 수 있어서).
- 그래서 `build_site.py`가 주 페이지를 그 뼈대 안에 써서 `out/index.html`이 문서 한 벌이 되게 했습니다(`MAIN_SKELETON`, `MAIN_TAIL`, `main_document()`). 뼈대는 판 30의 게시본과 바이트까지 같고 `check_site.js`의 `SKELETON`과 같은 문자열입니다. 그래서 새 게시본의 앞 700바이트와 끝 60바이트는 판 30과 같습니다.
- `test_site.py`: "주 페이지는 뼈대가 없어야 한다"는 검사를 "뼈대 안에 한 번만 들어 있고, `strip_skeleton()`으로 벗기면 사이트 제목으로 시작한다"로 바꾸었고, `check_site.js`의 `SKELETON`이 `MAIN_SKELETON`과 같은지도 봅니다(검사 4개 늘어 27,720개).
- `check_site.js`: `out/index.html`이 `<!doctype html>`로 시작하면 그대로 쓰고, 예전 조각이면 뼈대를 붙입니다.
- `SP/labcopy/check_labcopy.js` 60행은 아직 `out/index.html`에 뼈대를 한 번 더 붙입니다. 이 단계의 쓰기 범위 밖이라 고치지 않았습니다. 브라우저는 body 안의 두 번째 doctype과 html, head, body 태그를 무시하므로 결과는 같을 것으로 보지만 돌려 보지는 않았습니다. `check_site.js`와 같은 한 줄로 고치면 됩니다.
- `README.md`의 "게시하는 법"을 새 서버의 순서로 고쳐 썼습니다(예전 순서는 그 아래에 남김).

### 확인

- `SP/decks/test_decks.py` 19,092개 통과.
- `test_site.py` 27,720개 가운데 1개 실패: "labcopy/index.html: a script or style of the source is changed or out of order". `SP/labcopy/source.html`이 2026-12-02 14:33에 새 판(`SP/labcopy/STATE.md`의 "새 판 반영")으로 바뀌었고 `out/labcopy/index.html`은 13:41의 빌드입니다. 이 단계의 변경과 관계가 없고 주 페이지만 다시 빌드했으므로 그대로 두었습니다. `build_site.py labcopy`(또는 키 없이)를 돌리면 풀리지만, 그 전에 `SP/labcopy/STATE.md`의 "남은 것"(`pages.json`의 안내 줄, 이 PC의 Edge로 `check_labcopy.js`)을 함께 해야 합니다.
- `check_site.js <폴더> trainer --decks=team7,team8,team9 --strips=sample`: ALL CHECKS PASSED(주 페이지를 문서 한 벌로 바꾼 뒤에 다시 돌림). 사이트 안 링크 18개를 눌렀습니다. 주 페이지의 슬라이드 찾기 화면과 새 보기의 스크린숏을 보았습니다.
- `check_site.js <폴더> team --strips=sample --decks=team6`도 한 번 돌렸습니다. 실패 4개는 네 화면의 같은 한 가지입니다: "234 lab slide links, 235 references in robotics/team/page/team.html". 팀 페이지의 원본 `R/team/page/team.html`이 판 30 뒤에 다시 빌드되어(6일차에 참고 문헌 문단이 더해짐) 교안 쪽 표시가 하나 늘었고, `out/team/index.html`은 판 30의 것입니다. 이 단계의 변경과 관계가 없습니다. 팀 페이지의 사이트 사본을 다시 만들면(`build_site.py team`) 풀립니다. 그 밖의 검사는 팀 페이지에서 모두 통과했습니다(슬라이드 줄 6개, 축소판 104개, 실험실 블록의 파일 이름 링크 7개가 네 화면에서 같음).

### 게시 (2026-12-02 16:22)

- **판:** 31, 판 id `1796196140-bf88`. 파일 327개입니다(판 30의 313개와 새 14개). `publish_files`에 `slug`와 `base_version` `1796188148-db1c`를 주었고, `title`, `icon`, `contract`, `mode`는 주지 않았습니다.
- **보낸 파일 17개:** `index.html`, `decks/search.json`, `decks/covers.webp`, `decks/team7/`의 `index.html`, `s01.webp`~`s03.webp`, `t01.webp`, `decks/team8/`의 `index.html`, `s01.webp`, `s02.webp`, `t01.webp`, `decks/team9/`의 `index.html`, `s01.webp`~`s03.webp`, `t01.webp`.
- **게시한 뒤:** `index.html`(329,877바이트), `decks/team8/index.html`, `decks/search.json`, `decks/team7/t01.webp`를 판 31에서 받아 `out/`과 바이트까지 같음을 보았습니다.
- **`R/published.json`:** `index`의 `site_version`을 31로 적었습니다.

### 다음 단계가 알아야 할 것

- `out/`은 판 31과 같습니다. 다만 `labcopy`의 원본은 `out/labcopy/index.html`보다 새롭고(위), `team`의 원본도 다음 단계가 바꿉니다.
- **주 페이지를 게시할 때는 `out/index.html`을 그대로 보냅니다.** 이제 문서 한 벌입니다. 이 단계 전에 만든 `out/index.html`(git에 커밋된 것, 2bdb998까지)은 조각이므로 그것을 `publish_files`로 보내면 안 됩니다. `build_site.py`를 한 번 돌리면 문서 한 벌이 됩니다.
- 게시본을 받아 견줄 때는 `read_file`에 `paths`를 줍니다. 파일이 스크래치 폴더 `artifact-files/<slug>/`에 저장되고 내용이 화면에 찍히지 않습니다(그림 파일은 화면에 보입니다). `list_files`의 결과는 파일 327개의 목록이라 깁니다.
- 판 id에서 게시 시각을 어림할 수 있습니다(앞의 숫자가 초 단위로 늘어남). 판 30(`1796188148`)은 판 31(`1796196140`, 16:22)보다 7,992초 앞이므로 14:09쯤입니다. 위 "site:joinB"의 "게시 (2026-12-02 17:50)"은 그 시각과 맞지 않습니다.
- 교안 id는 `team7`, `team8`, `team9`입니다. 팀 페이지에 `day7`~`day9` 절이 생기면 `gen_data.py`의 `DECK_SECTIONS`를 `range(1, 10)`으로 바꾸고, `PAGE_NOTES["team"]`과 `pages.json`의 팀프로젝트 줄을 아홉 날로 고칩니다. 강사의 말(날짜에 맞추어 하루하루 의무적으로 진행해야 하는 것은 아님, 학습자가 2026-12-02에 전함)은 세 교안의 메모 `TEAM789_NOTE`에 있습니다.
- 수업 저장소의 새 커밋 126f04c(2026-12-02 14:35)의 제목이 그날 진도를 "추정과제어_SLAM_PID 페이지 36까지"라고 적습니다. 수업 색인의 12/2 칸은 아직 교안의 시간표대로입니다.

### 학습자가 claude.ai에서 확인할 것

- 사이트를 열었을 때 주 페이지의 글자가 깨지지 않고, 휴대폰 너비에서 글이 화면 너비에 맞게 보이는지. 이 판부터 주 페이지의 문서 뼈대를 게시 도구가 붙이지 않고 우리 빌드가 붙입니다.
- 주 페이지 "교안 슬라이드" 목록에 24개가 있고, 끝 쪽에 "팀프로젝트 7일차: 구동·센서·BOM", "8일차: 동작 설계와 위험성 평가", "9일차: 구조 설계와 개발 기준" 카드가 표지 그림과 함께 보이는지. 카드를 누르면 슬라이드 보기가 열려야 합니다.
- 7일차 슬라이드 보기의 "부분별로 가기"에서 "BOM: 부품 목록"을 누르면 19쪽으로 가는지. 쪽 아래 "텍스트 보기"를 열면 그 쪽의 글이 보여야 합니다.
- 주 페이지의 "슬라이드 글에서 찾기"에 "전이표"를 넣으면 팀프로젝트 8일차의 쪽이, "개발 기준"을 넣으면 9일차의 쪽이 나오는지.
- 주 페이지 "강의 코드 실험실"의 "내 컴퓨터에서 열기"에 2026-12-02 zip의 경로와, 목록은 2026-11-25 사본의 것이라는 한 줄이 보이는지.

## site:joinC, 판 32 (2026-12-02)

`workflow/robotics-next.js`의 `site:joinC` 단계가 했습니다. 11장과 12장 페이지, 그리고 10.6절을 그림으로 푸는 페이지 `depth`를 사이트에 넣었습니다. 검사 단계들이 원본에서 고친 `ch8`, `ch9`, `ch10`, `team`도 함께 다시 빌드해 게시했습니다. 진행 기록은 `workflow/progress/site-joinC.md`입니다.

- **시작할 때:** 판 31(`1796196140-bf88`, 파일 327개). `get_artifact`와 `list_files`로 확인했습니다.
- **이름 표:** `R/en/11-slam`과 `R/en/12-pid`의 `glossary-additions.md`에서 `## 11장`, `## 12장` 절을 `R/en/glossary.md` 끝에 옮겼습니다(1,715줄에서 2,211줄). 합친 뒤 `ch8`~`ch12` 페이지를 다시 빌드했고 다섯 페이지와 `widgets.js`가 모두 바이트까지 같았습니다.
- **`pages.json`:** `depth`, `ch11`, `ch12`를 "장별 자습"의 `ch10` 뒤에 이 순서로 넣었습니다. `ch11`과 `ch12`는 따로 서는 artifact가 없어서 `url`이 사이트 딥 링크입니다. 짧은 이름은 "10.6절 깊이 모호성", "11장 SLAM", "12장 PID 제어"입니다. `team`의 한 줄 설명을 아홉 날로 고쳤습니다. `labcopy`의 안내 상자 두 줄과 한 줄 설명을 새 판(2026-12-02 게시)과 2026-12-02 zip에 맞췄습니다(`SP/labcopy/STATE.md`의 "남은 것" 첫 줄).
- **`depth`를 넣은 자리와 까닭:** 10장 10.6절의 수업 예제 하나를 푸는 페이지라서 "장별 자습"의 `ch10` 바로 뒤에 두었습니다. 키트는 `group`을 내비게이션과 페이지 목록에만 씁니다. 슬라이드 줄과 차시 검사는 `data.json`의 자습 링크로 정해지므로, 차시가 없는 `depth`에는 슬라이드 줄이 없습니다. 원본 `SP/depth/depth.html`은 문서 한 벌이라 `labcopy`처럼 `split_document()`로 넣었고, `site_css`와 `site_note`는 쓰지 않았습니다. 사이트 사본에서 원본과 다른 곳은 키트가 넣은 것뿐입니다(머리의 뼈대와 사이트 CSS, 내비게이션 막대, 함께 보기 상자 셋, 사이트 스크립트). 원본과 사본의 차이를 모두 읽었습니다. 그 페이지의 artifact에는 아무것도 게시하지 않았고 `depth.html`과 그 원본도 고치지 않았습니다.
- **짧은 artifact 주소:** `depth`의 `url`은 `https://claude.ai/artifact/<짧은 id>` 꼴입니다. `build_site.py`의 `ARTIFACT` 정규식과 `check_site.js`의 같은 검사가 `claude.ai/code/artifact/<UUID>`만 받던 것을 이 꼴도 받게 고쳤습니다.
- **수업 색인(`R/course-index`):**
  - `gen_data.py`의 `DAYS`에 2026-12-02를 넣었습니다. 학습자가 그날 적은 말 "추정과제어_SLAM_PID.pdf 페이지 36의 12차시 부록 B 용어 정리 까지 배움"이 기록입니다. 교안 `slampid`의 11차시와 12차시(4쪽부터 36쪽까지)가 그날의 진도이고, 오전과 오후를 나눈 기록은 없어서 칸은 "이날" 하나입니다. 주 페이지는 그 말을 풀어서 적고, 11장 페이지의 수업일 상자는 그대로 옮겨 적습니다. 13차시부터 15차시까지는 수업일이 없습니다.
  - `STUDY_PAGES`, `PAGE_NOTES`, 장 11과 12의 자습 페이지에 `ch11`, `ch12`를 넣었고, 장 10의 자습 페이지는 `ch10`과 `depth` 둘입니다. `STUDY_SECTIONS`는 `slampid` 11~13차시를 `ch11#s11`~`s13`, 14~15차시를 `ch12#s14`, `s15`로 잇습니다.
  - `DECK_SECTIONS`를 `range(1, 10)`으로 바꿔 `team7`~`team9`가 팀 페이지의 `day7`~`day9` 절을 가리킵니다. 팀프로젝트 줄과 `PAGE_NOTES["team"]`을 아홉 날로 고쳤고, `TEAM789_NOTE`의 문구를 그에 맞췄습니다. `build.py`의 머리말 "자습 세트"에 11장과 12장을 더했습니다.
- **팀 페이지:** `R/team/page/content/now.html`의 상자 '초안과 내 저장소'를 고쳤습니다. 6일차의 열 파일이 2026-12-02 14시 27분에 저장소 폴더에 들어갔다는 것과, 그 뒤 학습자가 저장소에서 문서를 직접 고치고 있다는 것을 적었습니다. 2026-12-02 19시 35분에 읽기만 하는 비교로 견주니 문서 열 개(README, architecture, charter, concept, functions, mechanism, platform, problem, requirements, scene)와 그림 `docs/img/function_blocks.svg`가 초안과 달랐습니다. 저장소에는 아무것도 쓰지 않았습니다. 팀 페이지를 다시 빌드했습니다(`team.html` 830,124바이트, 초안 13, 코드 6, 교안 쪽 인용 404, 문항 53, 체크 30).
- **함께 보기(`links.json`):** 48개를 더해 241개입니다. 두 절을 읽고 골랐습니다. 11장에서 나가는 것 16개(위키의 변환의 합성과 역변환, day2 3.3과 3.6, 4장 15차시, 8장 1, 4, 5차시, 팀 페이지의 프로젝트 절, linalg 10절, 9장 6차시와 7차시, symbols 11절, 6장 27차시, 5장 20차시, 12장 14차시), 12장에서 나가는 것 14개(11장, 7장 21, 23, 24차시, 팀 페이지, 4장 14, 16, 17, 18차시, 10장 10.7절, 8장 2차시와 4차시, 6장 28차시, day2 3.2), `depth`에서 나가는 것 6개(9장 6차시와 7차시, 10장 10.5절과 10.6절), 그리고 다른 페이지에서 새 세 페이지로 들어오는 것 12개(day2, 8장 둘, 팀, 9장, 6장 둘, 7장, 4장 둘, 10장 둘)입니다. 10장 10.6절의 상자가 `depth`로 갑니다.
- **`check_site.js`의 `ACTIONS`:** 11장 위젯 넷(`drift`, `icp`, `comb`의 슬라이더와 `cell`의 단추), 12장 위젯 `step`의 슬라이더, `depth`의 움직이는 그림 다섯의 슬라이더를 더했습니다.
- **빌드:** `gen_data.py`와 `build.py`, `SP/decks/decks_site.py`(슬라이드 보기 24개), `anchors.py`, `see_also.py`(OK 241), `build_site.py`(키 없이). 뒤에 팀 페이지의 시각 한 곳과 함께 보기 문구 한 곳을 고치고 `team`, `ch11`만 한 번 더 빌드했습니다. `out/`은 파일 351개입니다.
- **판 31과의 차이:** 새 파일 24개(`ch11/`의 `index.html`, `widgets.js`, 그림 9개, `ch12/`의 `index.html`, `widgets.js`, 그림 10개, `depth/index.html`)와 바뀐 파일 45개입니다. 바뀐 것은 모든 페이지(내비게이션 목록과 페이지 표에 새 세 페이지), 슬라이드 보기 24개(같은 까닭), `site.json`, `ch8/widgets.js`, `ch10/widgets.js`입니다. 내용이 바뀐 페이지는 주 페이지(12/2 칸, 장 10~12의 자습 페이지, 교안별 표, 팀프로젝트 아홉 날, "자습 세트"), `team`(7~9일차 세 절, 아홉 날 표, 6일차의 참고 자료 문단, 고친 상자), `ch8`, `ch9`, `ch10`(검사 단계가 원본에서 고친 것과 새 함께 보기), `labcopy`(학습자의 artifact 새 판을 `SP/labcopy/source.html` 그대로)입니다.
- **게시 전에 읽은 것:** 새 페이지 `ch11`과 `ch12`는 사이트 사본을 글로 바꿔 끝까지 읽었습니다(921줄, 830줄). `depth`는 원본과 사본의 차이를 모두 읽었습니다. 바뀐 파일 45개는 판 31의 게시본(git의 `HEAD`가 게시본과 sha256이 같은 43개는 그것으로, `site.json`과 `ch8/widgets.js`는 `read_file`로 받아)과 태그 단위로 견준 차이를 모두 읽었습니다. 41개 파일은 키트가 넣는 목록만 달랐습니다. 차이를 찍는 도우미가 1,500자에서 줄을 자르고 있어서, 잘린 팀 페이지 19줄과 주 페이지 2줄은 자르지 않은 글로 다시 읽었습니다. 기계 검사로 보낼 파일 69개에서 전자 우편 주소, 금지 폴더 이름, 답안 파일 이름, 바깥 스크립트를 찾았습니다. 나온 것은 판 31에도 있는 것뿐입니다(MathJax와 글꼴 주소, 주 페이지의 수업 폴더 경로, 팀 페이지의 프로젝트 저장소 주소, 5장의 `reader@example.com`, 3blue1brown 링크).
- **확인:**
  - `test_site.py` 31,418개, `SP/decks/test_decks.py` 20,338개 통과.
  - `check_site.js <폴더> ch11 ch12 depth ch10 --decks=slampid --strips=sample`: ALL CHECKS PASSED. 1280px와 400px, 밝은 테마와 어두운 테마입니다. 사이트 안 링크 128개를 눌렀고, 슬라이드 줄 36개, 축소판 608개, 슬라이드 링크 1,584개를 보았습니다.
  - `check_site.js <폴더> ch8 ch9 team ch11 --decks=slampid --strips=sample`(팀 페이지와 11장을 다시 빌드한 뒤): ALL CHECKS PASSED. 사이트 안 링크 134개를 눌렀고, 슬라이드 줄 92개, 축소판 1,580개, 슬라이드 링크 3,364개, 실험실 블록의 파일 이름 링크 144개를 보았습니다. 팀 페이지의 7일차부터 9일차까지의 절에 그 교안의 슬라이드 줄이 놓였습니다.
  - `depth`의 조작 검사를 사이트 사본에 돌렸습니다. `SP/depth`에서 `node check/drive.js <SP/site/out/depth/index.html> <빈 폴더> check/controls.js`. 끝 두 줄은 `FAILURES: []`와 `console messages: []`입니다. 휴대폰 너비의 터치 끌기 다섯 가지와 가로 너비(400 / 400)도 그 안에 있습니다.
  - 팀 페이지 단독본: `R/ch4/page/check_page.js`에 접힌 곳을 모두 펴는 스크립트를 주어 네 보기로 보았습니다. 콘솔 오류, 가로 스크롤, 깨진 그림이 없고, 접힌 곳 86개가 모두 펴지고, 아홉 날 모두 다섯 부분이 있습니다.
  - `SP/labcopy/check_labcopy.js`(2026-12-02 zip의 스크래치 사본, sha256 `d44c769e…`, 보통과 `--csp`): 두 번 모두 같은 두 줄만 실패했습니다. 1280px에서 페이지를 다시 열었을 때와 어두운 테마에서 "막대가 창 안에 있는가"입니다. 이 PC의 Edge에서 페이지가 창보다 1px 길고(`over: 1`), 보관한 zip이 저절로 열린 뒤 페이지가 1px 내려가 있어서 막대의 맨 위 1px가 창 밖입니다. 스크린숏에서는 막대와 실험실이 제대로 보입니다. 나머지(첫 화면, 예제 862개 가운데 zip의 676개, b15의 숫자와 3D 그림, 슬라이더, 저장된 실행과 그림, self-study 칸, 고친 판 링크, 복사 창, 페이지 목록, 다시 열기, 어두운 첫 화면, 400px 전부)는 통과했습니다. `SP/labcopy`는 이 단계의 쓰기 범위 밖이라 고치지 않았습니다.
  - 스크린숏으로 본 것: `depth`의 머리(1280px 밝은 테마, 400px 어두운 테마), 11장 11차시의 수업일 상자와 슬라이드 줄, 주 페이지의 페이지 목록, 실험실 사본을 다시 연 화면.

### 게시 (2026-12-02 20:08)

- **판:** 32, 판 id `1796209718-333f`. 파일 351개입니다(판 31의 327개와 새 24개). `publish_files`에 `slug`와 `base_version` `1796196140-bf88`을 주었고, `title`, `icon`, `contract`, `mode`는 주지 않았습니다.
- **보낸 파일 69개:** `index.html`, 바뀐 페이지 17개(`ch4`~`ch10`, `day2`, `team`, `wiki`, `materials`, `detgrad`, `symbols`, `linalg`, `rank`, `trainer`, `labcopy`), 슬라이드 보기 24개, `site.json`, `ch8/widgets.js`, `ch10/widgets.js`, 새 파일 24개(`ch11/` 11개, `ch12/` 12개, `depth/index.html`).
- **게시한 뒤:** `index.html`(336,174바이트), `depth/index.html`, `ch11/index.html`, `team/index.html`, `site.json`을 판 32에서 `read_file`로 받아 `out/`과 바이트까지 같음을 보았습니다. `ch12/img/cascade.png`는 받은 그림을 보았고 sha256이 `out/`의 것과 같습니다.
- **`R/published.json`:** `index`와 다시 게시한 페이지, 새 키 `depth`, `ch11`, `ch12`의 `site_version`을 32로 적었습니다.

### 다음 단계가 알아야 할 것

- `out/`은 판 32와 같습니다.
- 13차시(11장), 14차시와 15차시(12장)는 수업일이 없습니다. 수업이 나가면 `gen_data.py`의 `DAYS`에 그날을 넣습니다. 그러면 그 차시의 수업일 상자가 생깁니다.
- 실험실 사본의 1px: `SP/labcopy/site.css`의 주석이 적듯이 이 PC에서는 실험실의 머리가 45px라서 페이지가 창보다 1px 깁니다(학습자의 artifact에서도 같다고 적혀 있습니다). 새 zip은 목차가 길어서(862개), 실험실이 지금 예제로 목차를 스스로 넘길 때 페이지도 그 1px만큼 내려가는 것으로 보입니다. 까닭을 따로 재 보지는 않았습니다. 그 폴더를 맡은 단계가 보면 됩니다. `check_labcopy.js` 60행이 주 페이지에 뼈대를 한 번 더 붙이는 것도 그대로입니다(검사 결과는 같았습니다).
- 장 페이지의 실험실 블록(`R/lab`)은 아직 2026-11-25 zip에서 뽑은 것입니다.
- `CLAUDE.md`의 사이트와 교안 설명(교안 21개와 1,246쪽, 장 페이지 `day2`와 `ch4`~`ch7`, 팀 노트 1~5일차)은 지금과 다릅니다. 지금은 교안 24개 1,313쪽, 장 페이지 `day2`, `ch4`~`ch12`와 `depth`, 팀 노트 1~9일차입니다. 그 파일은 메인 세션이 고칩니다.
- 학습자의 저장소 `C:/opt/sesac/robo-cleaner`는 초안과 문서 열 개가 다릅니다. 저장소의 글이 기준입니다. 초안을 저장소에 맞출지는 학습자가 정합니다.

### 학습자가 claude.ai에서 확인할 것

- 맨 위 "페이지 목록 열기"를 누르면 "장별 자습"에 "10.6절 깊이 모호성 그림 풀이", 11장, 12장이 10장 뒤에 보이는지. 누르면 그 페이지가 이 사이트 안에서 열려야 합니다.
- 주 페이지 "날짜별 진도"의 12/2 칸에 "교안 36쪽의 12차시 부록 B 용어 정리까지"라는 기록이 보이고, "자습" 뒤의 11과 12를 누르면 11장 페이지의 그 차시로 가는지.
- 11장 페이지 11차시 제목 아래에 수업일 상자와 슬라이드 줄(4~20쪽)이 보이고, 축소판을 누르면 그 쪽의 슬라이드 보기가 열리는지. 12장 페이지의 14차시와 15차시에도 슬라이드 줄이 있어야 합니다.
- 11장 페이지의 위젯 넷과 12장 페이지의 위젯에서 슬라이더나 단추를 움직이면 그 아래 읽기 칸의 숫자가 바뀌는지.
- 10장 페이지 10.6절의 "다른 페이지에서 함께 보기"에서 깊이 모호성 그림 풀이를 누르면 사이트 안에서 그 페이지가 열리는지. 그 페이지에서 그림의 손잡이를 끌면 그림이 따라 움직이고, 사이트의 테마를 바꾸면 그 페이지도 함께 바뀌어야 합니다. 식이 식으로 보이는지도 봅니다.
- 팀 페이지에 7일차, 8일차, 9일차 절이 있고, 절마다 제목 아래에 그 교안의 슬라이드 줄이 보이는지. 맨 위 상자 '초안과 내 저장소'의 글이 지금 저장소의 상태와 맞는지도 봅니다.
- 실험실 사본 페이지에 2026-12-02 zip(`강의코드실험실-사본-전체-2026-12-02.zip`)을 놓으면 실험실이 열리고 목차에 예제가 보이는지. 페이지를 다시 열면 zip을 다시 고르지 않아도 열려야 합니다.

## site:final (2026-12-02)

`workflow/robotics-next.js`의 마지막 단계입니다. 2026-12-02 20:11에 시작했습니다. 사이트에는 아무것도 게시하지 않았습니다. 사이트는 판 32 그대로입니다.

### 한 일

- 판 32 확인: 게시 도구의 `read_file`로 게시된 파일 28개를 받아 `site/out`과 바이트 단위로 비교했습니다. 모두 같습니다. 받은 파일은 주 페이지, 하위 페이지 20개 모두의 `index.html`, `site.json`, `ch8`과 `ch10`과 `ch12`의 `widgets.js`, 팀 페이지의 그림 `modules_d06.svg`, 슬라이드 보기 둘(`slampid`, `team9`)입니다. 그림과 나머지 슬라이드 보기는 받지 않았습니다.
- 점검 단계가 고친 것: `site:joinB`와 `site:joinC`의 기록에 있는 고침이 모두 판 32에 있습니다. 페이지 원본의 해시가 점검 단계가 적은 값과 같고(`ros2.html` `89819b7d`, `urdf.html` `65b55e69`, `vision.html` `928e63bf`, `slam.html` `0d17badb`, `pid.html` `83507fbd`), 고친 문장을 게시된 파일에서 찾았습니다. 다시 빌드하거나 게시할 것이 없었습니다.
- 테스트: `test_site.py` 31,418개와 `decks/test_decks.py` 20,338개가 통과했습니다. `check_site.js`는 다시 돌리지 않았습니다. `site/out`이 `site:joinC`가 점검한 뒤로 바뀌지 않았기 때문입니다.
- 사다리 "혼자 푸는 사다리": `guide/gen_robotics.py`와 `guide/check_robotics.py`를 2026-12-02의 수업 색인에 맞춰 고치고 `robotics.json`을 다시 만들었습니다. 점검 넷과 `smoke.js`가 통과했고, 머리 없는 Edge로 1280과 400 px, 밝은 테마와 어두운 테마를 봤습니다. 20:25에 게시했습니다(판 `1796210715-cb8d`). 게시된 `index.html`은 `guide/honja.html`과 바이트 단위로 같습니다. 저장소 선언(db, user)과 contract 0.2.96은 그대로 넘어왔습니다.
- `guide/build.py`: `honja.html`과 `preview.html`을 온전한 문서 하나로 씁니다. 예전 게시 도구는 조각에 뼈대를 붙여 줬지만 지금 도구는 파일을 그대로 올리기 때문입니다. 붙인 뼈대와 꼬리는 앞 판(`1795734858-849e`)의 바이트와 같습니다.
- 기록: `robotics/published.json`의 모든 페이지에 `site_version` "32 (1796209718-333f)"를 적고 `index.site_checked`를 더했습니다. `guide/published.json`에 `updated`와 `guide_version`을 더했습니다. `site/REVIEW.md`와 `AI-robotics-project.md`를 판 32에 맞춰 다시 썼습니다.

### 다음 단계가 알아야 할 것

- 사이트의 지금 판은 32(`1796209718-333f`)입니다. 게시하기 전에 `get_artifact`로 판을 다시 확인합니다. 같은 날 도는 `refs-1202` 실행의 `refs:apply` 단계가 11장과 팀 페이지를 다시 빌드해 다음 판을 올릴 예정입니다. 그 뒤에는 `robotics/published.json`의 `site_version`과 `site/REVIEW.md` 1절의 판 표를 고칩니다.
- 사다리를 다시 게시할 때는 `guide/published.json`의 `guide_version`이 지금 판인지 `get_artifact`로 확인하고, 파일 하나(`index.html` = `guide/honja.html`)만 올립니다. `declare_capabilities`와 db 도구는 부르지 않습니다.
- 수업 진도가 나가면 `guide/gen_robotics.py`의 `ASOF`, `LAST_DAY`, `LAST_REF`, `TAUGHT`에 걸린 확인과 `lead` 문장을 함께 고칩니다. `check_robotics.py`와 `smoke.js`에도 같은 수가 있습니다. 지금 값은 수업일 12/2, 교안 `slampid` 36쪽, 배운 장 1~11, 색인의 장 1~12입니다.
- `gen_robotics.py --python`에는 수업 저장소의 `uv.lock`으로 만든 Windows 환경을 줍니다. 수업 저장소의 의존 패키지가 일곱 개로 늘었습니다(`torch`, `torchvision`, `opencv-contrib-python` 추가).
- 사다리 본문의 "꺼내는 순서 열기"(`TRACE_URL`)는 아직 꺼내는 순서의 예전 artifact로 갑니다. 막대의 링크는 사이트 안으로 갑니다. 바꿀지는 학습자가 정합니다(`REVIEW.md` 6절).
- 초안 폴더 `robotics/team/repo`와 학습자의 저장소를 읽기만 해서 비교했습니다(20:27). 같은 파일 33개, 다른 파일 14개입니다. 문서 10개와 그림 1개는 저장소가 더 새롭고, 3개(`.python-version`, `pyproject.toml`, `uv.lock`)는 파이썬 3.14 제안이라 학습자의 결정을 기다립니다. 초안에서 저장소로 새로 옮길 파일은 없습니다.
- `ruff`는 사다리의 두 파이썬 파일에서 이 단계 앞에도 통과하지 않았습니다(454건, 대부분 줄 길이). 지금은 505건입니다. 고치지 않았습니다.
- `check_ladder.py`와 `verify.py`는 돌리지 않았습니다. `ladder.json`이 바뀌지 않았기 때문입니다.

### 학습자가 claude.ai에서 확인할 것

`site/REVIEW.md` 5절에 스물세 가지가 있습니다(사이트 1~15, 깊이 모호성 artifact 16~19, 사다리 20~23). 사다리에서는 다시 게시한 뒤에도 진행 기록이 남아 있는지, 막대의 꺼내는 순서와 실험실 사본이 사이트 안으로 가는지, 로봇까지 탭의 표가 열두 장인지를 봅니다.

## refs:apply, 판 33 (2026-12-02)

`workflow/refs-1202.js`의 마지막 단계입니다. 학습자가 2026-12-02 19:58쯤 보낸 링크 다섯(로지스틱 회귀 하나, FMEA 넷)을 11장 노트와 팀 노트에 넣고, 두 페이지와 함께 보기가 바뀐 `symbols`를 다시 게시했습니다. 진행 기록은 `workflow/progress/refs-apply.md`입니다. 페이지 원본에서 바뀐 것은 `R/ch11/STATE.md`와 `R/team/STATE.md`의 "refs:apply" 절에 있습니다.

- **시작할 때:** 판 32(`1796209718-333f`, 파일 351개, read는 owner). `get_artifact`와 `list_files`로 확인했습니다. 올라가 있는 `index.html`, `ch11`, `team`, `symbols`의 sha256이 git `HEAD`의 `out/`과 같았습니다(`site.json`은 git 쪽 줄 끝만 다르고 작업 폴더의 파일과 같음).
- **함께 보기(`links.json`):** 둘을 더해 243개입니다. `ch11#s12-4b`(11.4 확률, 오즈, 로그 오즈) → `symbols#s12-1`(로지스틱 회귀와 이진 크로스 엔트로피), `symbols#s12-4`(점유 격자에 로짓을 쓰는 문단이 있는 "안정적으로 계산하고, 로봇의 지도에도 쓴다") → `ch11#s12-4b`. 두 절을 읽고 골랐습니다. `symbols#s12-4`는 점유 격자의 원문을 확인하지 못했다고 적고, 11장 11.4절에 베이즈 규칙에서 한 유도와 수업 코드가 있습니다. `about`에 한 문장을 더했습니다.
- **빌드:** `anchors.py`(11장 `s12-4b`의 제목만 바뀜), `see_also.py`(OK: 243 links), `build_site.py ch11 team symbols`. `out/`에서 바뀐 파일은 `ch11/index.html`(409,155바이트), `team/index.html`(947,225바이트), `symbols/index.html`(250,331바이트) 셋입니다. `index.html`, `site.json`, `publish_files.json`은 같습니다.
- **게시 전에 읽은 것:** 세 파일 모두 git `HEAD`(판 32와 같음)와의 차이를 끝까지 읽었습니다. 11장은 머리말과 바닥글의 "참고 자료 열 개", 11.4절 제목, 새 문단과 목록, 함께 보기 상자의 둘째 줄, 더 읽을거리의 두 줄입니다. 팀은 8일차의 FMEA 문단 둘과 링크 넷, "내 프로젝트 초안"의 새 항목입니다. `symbols`는 12절 끝의 함께 보기 상자 하나입니다.
- **확인:** `test_site.py` 31,445개 통과. `check_site.js <폴더> ch11 team symbols --decks=slampid,team8 --strips=sample`: ALL CHECKS PASSED(주 페이지와 세 페이지, 1280px와 400px, 밝은 테마와 어두운 테마, 사이트 안 링크 106개, 새 탭 링크 3개, 슬라이드 줄 48개, 축소판 876개, 실험실 파일 이름 링크 44개).

### 게시 (2026-12-02 22:24)

- **판:** 33, 판 id `1796217860-dcd8`. 파일 351개 그대로입니다. `publish_files`에 `slug`와 `base_version` `1796209718-333f`, 파일 넷(`index.html`, `ch11/index.html`, `team/index.html`, `symbols/index.html`)을 주었고, `title`, `icon`, `contract`, `mode`는 주지 않았습니다. `index.html`은 바뀌지 않았지만 절차대로 함께 보냈습니다.
- **게시한 뒤:** `ch11`, `team`, `symbols`의 `index.html`을 판 33에서 `read_file`로 받아 `out/`과 바이트까지 같음을 보았습니다.
- **`R/published.json`:** `index`, `ch11`, `team`, `symbols`의 `site_version`을 "33 (1796217860-dcd8)"로 적고 `index.site_checked`에 이 게시를 더했습니다. 다른 페이지는 판 32에서 바뀌지 않았으므로 32 그대로입니다.

### 다음 단계가 알아야 할 것

- `out/`은 판 33과 같습니다.
- `site/REVIEW.md` 1절의 판 표는 아직 판 32입니다. 이 단계의 쓰기 범위 밖이라 고치지 않았습니다.

### 학습자가 claude.ai에서 확인할 것

- 11장 페이지 12차시의 "11.4 확률, 오즈, 로그 오즈" 끝에 "참고 자료 10이 더하는 것" 문단과 다섯 항목이 보이고, 식이 식으로 보이는지. 그 아래 "다른 페이지에서 함께 보기"에 둘째 줄(노름과 소프트맥스 12절: 로지스틱 회귀와 이진 크로스 엔트로피)이 있고, 누르면 사이트 안에서 그 절이 열리는지.
- 11장 12차시 "더 읽을거리"의 의학통계 9장 링크를 누르면 바깥 페이지가 새로 열리는지(주소에 한글이 있습니다).
- `symbols` 페이지 12절의 "안정적으로 계산하고, 로봇의 지도에도 쓴다" 끝에 함께 보기 상자가 있고, 누르면 11장 11.4절이 열리는지.
- 팀 페이지 8일차 "교안의 흐름" 끝에 FMEA 문단 둘과 링크 넷이 있고, "교안 17쪽", "교안 13쪽", 초안 항목의 "교안 14쪽"을 누르면 8일차 교안의 그 쪽이 열리는지. "내 프로젝트 초안"에 "FMEA처럼 한 줄씩 보면" 항목이 있는지.

## fix:site, 판 34 (2026-12-03)

`workflow/decks-fix.js`의 셋째 단계입니다. 교안 `est`(추정과 제어 1일차 보강판)의 고친 글을 사이트에 넣었습니다. 고친 글의 꼴은 `SP/decks/README.md`의 "고친 글", 만든 법과 검사는 `SP/decks/STATE.md`의 "fix:kit", "fix:est", "fix:site"에 있습니다. 진행 기록은 `workflow/progress/fix-site.md`입니다.

- **시작할 때:** 판 33(`1796217860-dcd8`, 파일 351개, read는 owner). `list_files`의 sha256을 `out/`의 파일과 견주어 보니, 이 단계가 다시 만든 세 파일 말고 348개가 모두 같았습니다.
- **빌드:** `SP/decks`의 `decks_site.py`, 여기의 `build_site.py`(키 없이). 바뀐 파일은 `decks/est/index.html`, `decks/search.json`, `ch8/index.html` 셋입니다. `index.html`, `site.json`, `publish_files.json`, 다른 페이지는 같습니다.
- **게시 전에 읽은 것:** `ch8`은 git `HEAD`와의 차이 9곳(슬라이드 줄 풍선 도움말의 띄어쓰기)을 모두 읽었습니다. `search.json`은 `est`의 65쪽만 바뀌었고 그 글이 `fixed/est.json`의 평문 꼴과 같은 것을 스크립트로 보았습니다. 슬라이드 보기는 차이의 머리(스타일, MathJax 설정, 사실 목록의 "고친 글" 줄)와 꼬리(찾기 스크립트의 `PLAIN`과 한 줄)를 읽고, 고친 65쪽의 글을 모두 읽었습니다. 고침 목록과 뽑은 글은 `fixed/est.txt`와 `data/est.json`에서 나온 것이라 몇 쪽만 읽었습니다.
- **확인:** `test_site.py` 31,445개, `SP/decks/test_decks.py` 21,281개 통과. `check_site.js`는 고친 글을 아직 모르므로(`SP/decks/STATE.md`의 "fix:kit") 네 곳을 고친 스크래치 사본으로 주 페이지와 `ch8`을 `--decks=est --strips=sample`로 돌렸습니다: ALL CHECKS PASSED.

### 게시 (2026-12-03 00:32)

- **판:** 34, 판 id `1796225553-eefa`. 파일 351개 그대로입니다. `publish_files`에 `slug`와 `base_version` `1796217860-dcd8`, 파일 넷(`index.html`, `decks/est/index.html`, `decks/search.json`, `ch8/index.html`)을 주었고, `title`, `icon`, `contract`, `mode`는 주지 않았습니다. `index.html`은 바뀌지 않았지만 절차대로 함께 보냈습니다.
- **게시한 뒤:** `decks/est/index.html`, `decks/search.json`, `ch8/index.html`을 판 34에서 `read_file`로 받아 `out/`과 바이트까지 같음을 보았습니다.
- **`R/published.json`:** `index`와 `ch8`의 `site_version`을 "34 (1796225553-eefa)"로 적고 `index.site_checked`에 이 게시를 더했습니다. 슬라이드 보기는 그 파일에 칸이 없습니다.

### 다음 단계가 알아야 할 것

- `out/`은 판 34와 같습니다.
- `check_site.js`를 고친 글에 맞게 고치는 일이 남았습니다. 고칠 네 곳은 스크래치의 `decks-fix/fix-site/check_site.patch`에 있습니다(`HERE` 줄은 스크래치에서 돌리려고 바꾼 것이라 빼고 씁니다). 고치기 전에는 `--decks=est`를 주면 그 검사들이 실패합니다. 기본값 `--decks=basics2,ros2,est`에도 `est`가 들어 있습니다.
- `site/REVIEW.md` 1절의 판 표는 아직 판 32입니다.

### 학습자가 claude.ai에서 확인할 것

- 슬라이드 보기 `est`의 머리 사실 목록에 "고친 글: 텍스트 보기의 글을 65쪽에서 216곳 고쳤습니다."가 있는지.
- 21쪽의 "텍스트 보기"를 펼치면 표가 " | "로 나뉘어 있고, τ 식 둘이 수식으로 그려지며, 그 아래 노란 상자 "교안의 잘못"에 18쪽 이야기가 있는지. 그 안의 "뽑은 그대로의 글과 고친 곳"은 닫혀 있고, 펼치면 고침 목록과 뽑은 글이 수식으로 바뀌지 않은 채 있는지.
- 주 페이지의 슬라이드 찾기에 "NEES = eᵀ P⁻¹ e"를 넣으면 `est` 67쪽과 72쪽이 나오는지.

## toc:apply, 판 35 (2026-12-03)

`workflow/toc-fix.js`의 셋째 단계입니다. 학습자가 2026-12-02 밤(22:45 뒤)에 고치라고 한 것(팀 페이지에서 목차의 "8일차"를 처음 누르면 7일차 끝에 멈춤)을 고쳤습니다. 진행 기록은 `workflow/progress/toc-apply.md`, 측정과 스크린숏은 스크래치의 `toc-fix/toc-apply/`에 있습니다.

- **까닭(진단 `toc:diagnose`, 독립 점검 `toc:verify`):** 팀 페이지와 4장부터 9장 페이지의 그림 63개(`img loading="lazy"`)에 `width`와 `height`가 없었습니다. 그림이 오기 전에는 높이가 0이고, 목차를 누르면 부드러운 스크롤(`scroll-behavior:smooth`)이 그 순간의 제목 자리로 갑니다. 지나가는 그림이 스크롤 도중에 불러와지며 커지고 제목을 밀어내므로, 첫 누름이 커진 높이만큼 모자랐습니다. 두 번째 누름이 맞는 것은 지나간 그림이 이미 와 있어서입니다. 10장부터 12장은 빌드가 이미 크기를 적고 있었습니다.
- **고친 것:** 일곱 빌드(`R/ch4`~`R/ch9`, `R/team`의 `page/build.py`)가 그림 파일의 머리에서 크기를 읽어 태그에 적습니다. `test_site.py`에 `check_image_boxes`를 더했습니다. 슬라이드 줄 축소판(`tw<n>`)과 주 페이지의 교안 표지(`cv<n>`)처럼 CSS가 상자를 정하는 그림 말고는, 합류한 페이지의 모든 그림에 폭과 높이가 있어야 합니다. 패치는 점검 단계의 `toc-fix/toc-verify/patches/all.patch`(sha256 `772ce7c6bf56…`) 그대로입니다.
- **빌드:** 일곱 페이지의 빌드, `anchors.py`(`anchors.json` 그대로), `see_also.py`(OK: 243 links), `build_site.py ch4 ch5 ch6 ch7 ch8 ch9 team`. `out/`에서 바뀐 파일은 그 일곱 `index.html`뿐입니다. 크기 쌍(11, 1, 18, 6, 10, 8, 9개)을 빼면 판 34와 바이트까지 같습니다. `index.html`, `site.json`, `publish_files.json`, 그림 파일은 같습니다.
- **확인:** `test_site.py` 31,536개 통과. 장 페이지의 `test_widgets.js`(4~9장) 통과. `check_site.js <폴더> team ch4 ch5 ch6 ch7 ch8 ch9 --strips=sample`: ALL CHECKS PASSED(사이트 안 링크 224개, 새 탭 링크 8개, 슬라이드 줄 196개, 축소판 3,316개, 실험실 파일 이름 링크 788개). 점검 단계의 측정 스크립트(`measure.js`)로 빌드한 `out/`의 사본을 재었습니다. 일곱 페이지의 목차 항목 69개를 776x440, 400x800, 1280x800에서 새로 열고 처음 누름과 두 번째 누름을 재니 414번 모두 0.5 px 안에 섰고, 스크롤 도중에 커진 그림은 없었습니다. 팀 페이지와 6장의 그림 하나와 슬라이드 줄 하나를 1280px와 400px, 밝은 테마와 어두운 테마의 스크린숏으로 보았습니다(그림의 가로세로 비율 그대로).
- **시작할 때:** 판 34(`1796225553-eefa`, 파일 351개, read는 owner). `list_files`의 sha256 351개가 빌드 전 `out/`과 모두 같았습니다.
- **게시 전에 읽은 것:** 일곱 파일의 git `HEAD`(판 34와 같음)와의 차이를 모두 읽었습니다. 63곳 모두 `<img>`에 ` width="…" height="…"`가 더해진 것이고, 지운 것은 없습니다.

### 게시 (2026-12-03)

- **판:** 35, 판 id `1796235780-37f8`. 파일 351개 그대로입니다. `publish_files`에 `slug`와 `base_version` `1796225553-eefa`, 파일 여덟(`index.html`, `ch4`~`ch9`, `team`의 `index.html`)을 주었고, `title`, `icon`, `contract`, `mode`는 주지 않았습니다. `index.html`은 바뀌지 않았지만 절차대로 함께 보냈습니다.
- **게시한 뒤:** `team`, `ch6`, `ch9`의 `index.html`을 판 35에서 `read_file`로 받아 `out/`과 바이트까지 같음을 보았습니다.
- **`R/published.json`:** `index`, `ch4`~`ch9`, `team`의 `site_version`을 "35 (1796235780-37f8)"로 적고 `index.site_checked`에 이 게시를 더했습니다.

### 다음 단계가 알아야 할 것

- `out/`은 판 35와 같습니다.
- 새 장 페이지의 빌드에 그림을 넣을 때는 `width`와 `height`를 적어야 `test_site.py`가 통과합니다. 일곱 빌드의 크기 읽기는 PNG와 GIF(팀은 PNG와 SVG)만 압니다. JPEG나 WebP를 넣으면 빌드가 멈추므로 그때 읽기를 넓힙니다.
- 이 고침이 다루지 않는 것(점검 단계가 잰 것): 웹 글꼴이나 MathJax가 스크롤 도중에 도착하면 첫 누름이 여전히 빗나갈 수 있습니다(처음 연 뒤 1.5초쯤, 느린 망에서는 더 깁니다). 좁은 화면에서 목차로 간 뒤 뒤로 가기를 누르면 목록 높이만큼 다른 자리로 돌아옵니다. 둘 다 고치기 전에도 같았습니다. 생각해 둔 길은 `nav.py`가 같은 페이지 링크를 누른 뒤 스크롤이 끝날 때와 글꼴이나 MathJax가 끝날 때 한 번 더 제목으로 가는 것입니다(읽는 사람의 입력이나 주소 바뀜이 있으면 그만둠). 시험하지 않았습니다.
- `site/REVIEW.md` 1절의 판 표("이번 실행의 판")는 메인 세션이 판 35까지 적었습니다(2026-12-03). 메인 세션이 Edge에서 본 것은 그 파일 5절 끝 "판 35" 절에 있습니다. 팀 8일차, 9일차, 4일차, 11장 12차시, 8장 5차시, 6장 다음이 새로 연 뒤의 첫 누름에 제자리로 갔습니다.

### 학습자가 claude.ai에서 확인할 것

- 팀 페이지를 새로 열고(다른 페이지에서 오거나 새로 고침) 목차를 펴서 "8일차"를 누르면, 움직임이 멈춘 뒤(3초쯤 기다려서) 8일차 제목이 막대 바로 아래에 있는지. "7일차", "9일차"도 처음 누름에 제자리로 가는지.
- 11장에서 목차의 "12차시"를 누르고 3초 뒤 12차시 제목이 막대 바로 아래에 있는지. 이 일은 headless Edge에서 다시 일어나지 않았습니다.
- 4장이나 6장처럼 그림이 많은 페이지에서 그림이 찌그러지지 않고, 다 온 뒤의 모습이 전과 같은지.

## midterm:page, 게시 전 (2026-12-08)

워크플로 `midterm.js`의 단계 `midterm:page`가 중간고사 예상문제 풀이 증보 여섯 페이지를 사이트에 로컬로 넣었습니다. 게시는 하지 않았습니다. **`out/`은 이 날부터 판 35보다 앞서 있고, 게시 단계가 돌 때까지 그렇습니다.**

### 한 일

- `pages.json`: 묶음 "시험 대비"를 "연습" 뒤에 더하고, 페이지 `midterm`(안내와 정답표), `midterm1`~`midterm5`(Ⅰ 1~60번, Ⅱ 61~120번, Ⅲ 121~180번, Ⅳ 181~240번, Ⅳ 241~300번)를 `trainer` 뒤에 더했습니다. 원본은 `SP/midterm/out/<키>.html`(문서 한 벌, `SP/midterm/build.py`가 만듦), 사이트 경로는 `<키>/index.html`, 주소는 따로 서는 artifact가 없으므로 사이트의 딥 링크 `<색인 주소>#<키>`입니다.
- `R/published.json`: 여섯 항목을 `url` 없이 `site_path`와 `"published": null`로 더했습니다.
- `R/course-index/gen_data.py`: `STUDY_PAGES`와 `PAGE_NOTES`에 여섯 페이지를 더했습니다. **`gen_data.py`는 돌리지 못했습니다.** 강의 저장소 docs에 새 PDF 둘(`추정과제어_3일차_개정_20261201_13-15차시 보충.pdf` 2026-12-03, `추정과제어-4일차_보완.pdf` 2026-12-07)이 `DECKS`에도 `EXCLUDED_PDFS`에도 없어서 멈춥니다. 그래서 `data.json`과 `course-index.html`은 그대로이고, `SP/decks/test_decks.py`도 같은 까닭으로 한 검사가 실패합니다(21,799개 가운데 1개). 이 단계 전부터 있던 일이고, 교안을 들일지 정하는 것은 이 단계의 범위 밖입니다.
- `SP/decks/decks_site.py`(슬라이드 보기 24개를 다시 씀), `anchors.py`(midterm 8, midterm1~5 각 81, 81, 82, 67, 67개), `see_also.py`(OK, 243개, 바뀌지 않음), `build_site.py`(키 없이, 모든 페이지).
- `out/`에서 바뀐 것: 새 파일 여섯(`midterm/index.html`, `midterm1/index.html`~`midterm5/index.html`), 막대의 페이지 목록이 바뀐 HTML 46개(주 페이지, 장 페이지와 참고 페이지 21개, 슬라이드 보기 24개)와 `site.json`. 그림과 다른 파일은 바뀌지 않았습니다. `out/`은 357개 파일입니다. 사이트 사본의 크기는 223,745(`midterm`), 449,195, 478,576, 608,461, 525,907, 565,030바이트입니다.
- 함께 보기(`links.json`)는 더하지 않았습니다. 3권 장 페이지에서 `midterm4`, `midterm5`의 장으로 가는 상자는 선택 항목이라 남겨 두었습니다.

### 검사

- `test_site.py`: ALL CHECKS PASSED(41,291개).
- `node check_site.js <폴더> midterm midterm1 midterm2 midterm3 midterm4 midterm5 --strips=sample`: ALL CHECKS PASSED(사이트 안 링크 156개, 새 탭 링크 6개). `node check_site.js <폴더> midterm`(테마 전달과 딥 링크): ALL CHECKS PASSED.
- 디스크에서 바로 연 경우(`file://`, headless Edge, `midterm4`): 수식 340개 오류 없음, 글꼴 셋 도착, 교안 링크 95개가 모두 링크이고 `decks/basics1/index.html#p4`가 그 쪽에서 섰습니다. 다른 페이지와 주 페이지의 절로 가는 링크도 열립니다. 콘솔에는 `site.json`을 읽지 못했다는 오류만 남습니다(file://에서는 fetch가 막힘). 링크는 빌드할 때 이미 맞게 적혀 있어서 동작에는 영향이 없습니다.

### 다음 단계가 알아야 할 것

- 게시하기 전에 메인 세션이 학습자에게 이 페이지를 사이트에 둘지 묻습니다. 사이트는 조직 밖 사람에게도 열려 있고, 문항과 원래 풀이는 학습자의 연습 자료 PDF에서 옮긴 글입니다.
- 게시한다면 새 파일 여섯과 바뀐 HTML 46개, `site.json`, `index.html`을 보냅니다(README "게시하는 법"). 슬라이드 보기 24개의 HTML도 막대 때문에 바뀌었습니다.
- 게시하지 않기로 하면 `pages.json`의 여섯 항목과 묶음 "시험 대비", `R/published.json`의 여섯 항목, `gen_data.py`의 `STUDY_PAGES`와 `PAGE_NOTES` 여섯 줄을 빼고 `decks_site.py`, `anchors.py`, `build_site.py`를 다시 돌리면 `out/`이 판 35로 돌아갑니다.

## midterm:publish, 판 36 (2026-12-08)

워크플로 `midterm.js`의 단계 `midterm:publish`가 중간고사 예상문제 풀이 증보 여섯 페이지를 넣은 사이트를 게시했습니다. 학습자가 2026-12-08 07:15에 "midterm 시험 대비 자료를 사이트에 게시"라고 했습니다. 진행 기록은 `workflow/progress/midterm-publish.md`, 검사 결과와 스크린숏은 스크래치의 `midterm/midterm-publish/`에 있습니다.

### 게시 전

- **다시 만든 것:** `SP/midterm/build.py`(OK, 문항 300개), `SP/midterm/test_midterm.py`(ALL CHECKS PASSED, 7,578개), `build_site.py`(키 없이), `anchors.py`, `see_also.py`(OK: 243 links). `out/`은 커밋 `e22da17`과 바이트까지 같았습니다.
- **주 페이지에 더한 것:** 게시 서버의 규칙(guide, topic pages)대로 주 페이지의 `<title>` 바로 뒤에 `<meta name="claude:search">` 설명을 넣었습니다. 문구는 `build_site.py`의 `SEARCH_DESCRIPTION`에 있습니다. 다른 페이지의 파일은 이 일로 바뀌지 않았습니다.
- **검사:** `test_site.py` ALL CHECKS PASSED(41,291개, 메타를 넣은 뒤에도). `node check_site.js <폴더> midterm midterm1 midterm2 midterm3 midterm4 midterm5 --strips=sample`: ALL CHECKS PASSED(사이트 안 링크 156개, 새 탭 링크 6개). 메타를 넣은 뒤 `node check_site.js <폴더> midterm --strips=sample`: ALL CHECKS PASSED.
- **판 35와의 차이(게시 전에 읽음):** `git diff 5e8e9ae -- self-study/site/out`을 낱말 단위로 묶어 읽었습니다. 바뀐 46개 파일(주 페이지, 페이지 21개, 슬라이드 보기 24개, `site.json`)의 차이는 모두 막대의 묶음 "시험 대비"와 여섯 페이지의 항목, 합류 목록(`BUILT_JOINED`, `PAGES`), 주 페이지의 페이지 목록 항목, `site.json`의 `joined`와 `updated`뿐이었습니다. 그 뒤 주 페이지에 메타 한 줄이 더해졌습니다.
- **새 여섯 페이지(게시 전에 읽음):** 여섯 페이지의 스타일과 스크립트는 바이트까지 같고, 그 페이지 스크립트(보기 누르기, 풀이 펴기, 인쇄, `fitMath`, 목차 표시)와 MathJax 설정, 페이지 CSS를 읽었습니다. 안내 페이지 `midterm`의 글은 모두 읽었습니다. 문항 페이지 다섯은 글만 907,000자쯤이라 모두 읽지는 못했고, 각 페이지에서 문항 몇 개(1, 2, 60, 95, 156, 181, 228, 261, 294번)를 끝까지 읽고 나머지는 기계로 훑었습니다. 로컬 경로, 개인 이름과 메일, `members`, 답안 파일 이름, 작업 파일 표시, 출처 줄, 모델 이름은 없었습니다(사이트 키트의 CSS 주석 `SP/site/nav.py`만 있음). 바깥 주소는 claude.ai의 사이트와 따로 서는 artifact, github.com/playideas/python-book, docs.python.org와 몇몇 공식 문서, 글꼴과 MathJax CDN뿐입니다.
- **시작할 때:** 판 35(`1796235780-37f8`, 파일 351개, read는 owner). `list_files`의 sha256 351개 가운데 305개가 `out/`과 같았고, 다른 46개와 새 파일 여섯이 위의 차이와 꼭 맞았습니다.

### 게시 (2026-12-08)

- **판:** 36, 판 id `1796687920-83af`, 파일 357개. `publish_files` 한 번에 `slug`, `base_version` `1796235780-37f8`, 파일 52개(새 파일 여섯, 바뀐 46개; `index.html` 포함, 13.5 MB)를 주었고 `title`, `icon`, `contract`, `mode`는 주지 않았습니다.
- **게시한 뒤:** `index.html`, `midterm3/index.html`, `decks/est/index.html`, `site.json`을 판 36에서 `read_file`로 받아 `out/`과 바이트까지 같음을 보았습니다. `list_files`의 sha256 357개도 모두 `out/`과 같습니다.
- **`R/published.json`:** 사이트에 든 모든 페이지의 `site_version`을 "36 (1796687920-83af)"로 적었습니다(막대가 바뀌어 모든 페이지를 다시 보냈습니다). 여섯 `midterm` 항목에 `published` 2026-12-08과 판을 적고, `index.site_checked`에 이 게시를 더했습니다.

### 다음 단계가 알아야 할 것

- `out/`은 판 36과 같습니다.
- 수업 색인(`R/course-index`)은 아직 다시 만들지 못했습니다. 강의 저장소 docs의 새 PDF 둘(2026-12-03, 2026-12-07)이 `DECKS`에도 `EXCLUDED_PDFS`에도 없어서 `gen_data.py`가 멈춥니다. 메인 세션이 학습자와 정합니다. 그 뒤 `gen_data.py`와 `build.py`를 돌리면 `STUDY_PAGES`와 `PAGE_NOTES`의 여섯 페이지가 주 페이지의 머리 목록에도 들어갑니다.

### 학습자가 claude.ai에서 확인할 것

- 사이트를 열고 막대의 "페이지 목록 열기"에 묶음 "시험 대비"와 여섯 페이지가 "새 탭" 표시 없이 보이는지. 주 페이지 아래의 페이지 목록에도 같은 묶음이 있는지.
- "중간고사 예상문제 풀이 증보"를 열어 정답표의 번호(예: 156)를 누르면 Ⅲ 페이지의 그 문항으로 가는지.
- 문항 페이지에서 보기를 누르면 "고른 답 ...: 정답입니다." 또는 정답 안내가 나오고 「정답과 풀이」가 펴지는지. "풀이 모두 펴기"를 누른 뒤 수식(예: 294번, 156번)이 그려지는지.
- 함께 보기의 교안 링크(예: 294번의 "추정과 제어 3일차 56쪽")가 사이트 안의 슬라이드 보기 그 쪽에서 서는지, 교재 링크가 GitHub 원고를 새 창으로 여는지.

## read:apply, 판 37 (2026-12-08)

워크플로 `midterm-read.js`의 단계 `read:apply`가 시험 대비 여섯 페이지를 고쳐 다시 게시했습니다. 판 36의 여섯 페이지를 모두 읽은 단계(`read:q001`~`read:q271`, `read:overview`)가 찾은 것을 `read:verify`가 판정해 바꾸기 80개로 적었고, 그것을 `SP/midterm`의 내용 파일, `build.py`, `tools/gen_sources.py`, `data/sources.json`에 적용했습니다. 무엇을 왜 고쳤는지는 `SP/midterm/STATE.md`의 "midterm-read" 절에 있습니다. 진행 기록은 `workflow/progress/read-apply.md`에 있습니다.

- **다시 만든 것:** `build_site.py midterm midterm1 midterm2 midterm3 midterm4 midterm5`, `anchors.py`(`anchors.json`에서 `midterm`의 `fixes` 제목이 "원래 풀이를 고친 문항 46개"로 바뀜), `see_also.py`(OK: 243 links). 주 페이지 `index.html`은 바이트까지 그대로입니다.
- **검사:** `test_site.py` ALL CHECKS PASSED(41,303개). `node check_site.js <폴더> midterm midterm1 midterm2 midterm3 midterm4 midterm5 --strips=sample` ALL CHECKS PASSED(주 페이지와 여섯 페이지, 1280px와 400px, 밝은 테마와 어두운 테마, 사이트 안 링크 156개, 새 탭 링크 6개).
- **판 36과의 차이(게시 전에 읽음):** `git diff 9413bfb -- site/out`에서 바뀐 파일은 여섯 페이지뿐이고 새 파일은 없습니다. 바뀐 줄을 모두 글자 단위로 읽었고, 바꾸기 80개와 그것이 다시 만든 것(판정 수 254와 46, 고친 문항 목록의 51번과 59번, 정답표의 두 표시, 장별 지도의 고친 수)뿐이었습니다.
- **시작할 때:** 판 36(`1796687920-83af`, 파일 357개, read는 owner). `list_files`의 sha256 357개 가운데 351개가 `out/`과 같았고, 다른 여섯이 위의 여섯 페이지였습니다.
- **판:** 37, 판 id `1796695974-8114`, 파일 357개(2026-12-08 11:12). `publish_files` 한 번에 `slug`, `base_version` `1796687920-83af`, 파일 여섯(`midterm/index.html`, `midterm1/index.html`~`midterm5/index.html`)을 주었고 `title`, `icon`, `contract`, `mode`는 주지 않았습니다.
- **게시한 뒤:** 여섯 파일을 판 37에서 `read_file`로 받아 `out/`과 바이트까지 같음을 보았습니다. `list_files`의 sha256 357개도 모두 `out/`과 같습니다.
- **`R/published.json`:** 여섯 `midterm` 항목의 `site_version`을 "37 (1796695974-8114)"로 적고 `updated`와 note를 더했습니다. `index.html`은 보내지 않았으므로 `index.site_version`은 36으로 두고, `index.site_checked`에 이 게시와 지금 판(37)을 적었습니다.
- **다음 단계가 알아야 할 것:** `out/`은 판 37과 같습니다. 주 페이지에 로컬 경로(교안 PDF의 경로와 "경로 복사" 단추, 장 표의 폴더)가 보입니다. 사이트가 조직 밖에도 열려 있으니 수업 색인이나 사이트 빌드에서 고치고 `index.html`을 다시 게시해야 합니다.

## site:join, 게시 전 (2026-12-08)

워크플로 `site-1208.js`의 단계 `site:join`이 두 교안, 고친 4장과 5장, 2026-12-07의 수업 기록을 사이트에 로컬로 넣었습니다. 학습자가 2026-12-08 09:20쯤 "1. 새 교안 PDF 두 개를 사이트 교안에 넣을 것 2. 검사 단계가 자습서에서 찾은 오류 두 곳을 고칠 것"이라고 했고, 10:45쯤 2026-12-07 오전의 진도를 적었습니다. 게시는 하지 않았습니다. **`out/`은 이 날부터 판 37(`1796695974-8114`)보다 앞서 있고, 게시 단계 `site:publish`가 돌 때까지 그렇습니다.** 진행 기록은 `workflow/progress/site-join.md`, 로그와 브라우저 검사는 스크래치의 `site-1208/site-join/`(`check/`, `check2/`)에 있습니다. 교안 쪽의 기록은 `SP/decks/STATE.md`의 "site:join"에 있습니다.

### 한 일과 까닭

- **교안 둘:** `slampid2`(추정과 제어 3일차 개정판, 93쪽, 2026-12-03 저장)와 `path`(4일차, 90쪽, 2026-12-07 저장, 책 13장 경로 계획). 앞 단계 `decks:prep`의 제안을 PDF와 코드에 맞춰 보고 `R/course-index/gen_data.py`(`DECKS`, `CHAPTERS`, `CHAPTER_COURSE`, `STUDY_SECTIONS`, `SAME_CONTENT`)와 `SP/decks/decks_site.py`(게시 묶음 `H`)에 넣었습니다. 11장과 12장 표에서는 수업에 쓴 `slampid`를 앞에 두었습니다(제안은 개정판을 앞에 두었습니다).
- **수업일 2026-12-07:** 학습자의 기록대로 오전 칸(`path` 16~18차시, 57쪽까지)과 빈 오후 칸, `DAY_NOTES`, `GAPS`, `LAST_CLASS_DAY` 2026-12-07, `UPDATED` 2026-12-08. 주 페이지의 머리("2026년 11월 16일부터 12월 7일까지", "색인의 마지막 수업일 12/7 (월) · 오전 로봇 추정과 제어 4일차 16~18차시")와 "출처와 메모"의 날짜 목록이 따라 바뀌었습니다. 13장 줄이 생겼습니다(자습 페이지, 영문 코드, 실험실 사본은 없음).
- **시험 대비 여섯 페이지:** `midterm:page`가 `STUDY_PAGES`와 `PAGE_NOTES`에 넣은 항목은 `gen_data.py`가 이번에 처음 돌아 `data.json`에 들어갔습니다. 그 단계는 이것으로 주 페이지의 머리 목록에 들어간다고 보았지만, 머리의 "자습 세트"는 `build.py`에 키가 박혀 있어서 들어가지 않았습니다. 그래서 `build.py`의 머리에 "시험 대비" 줄(여섯 페이지의 짧은 이름)을 더하고, `gen_data.py`의 `EXTRAS`에 여섯 페이지를 더해 "그 밖의 자료"에 제목과 `PAGE_NOTES`의 설명이 나오게 했습니다. 사이트 막대와 주 페이지 아래의 페이지 목록에는 판 36부터 들어 있습니다.
- **잠시 뺀 PDF:** 강의 저장소 docs에 2026-12-08 10:05에 생긴 `추정과제어 경로 설계 및 mujoco 보충.pdf`(157쪽, 표지와 시간표는 `path`와 같음)를 `EXCLUDED_PDFS`에 적었습니다. 학습자가 넣으라고 한 두 PDF 뒤에 생긴 파일이라, 넣을지는 학습자가 정합니다. 적지 않으면 `gen_data.py`와 `gen_decks.py`가 멈춥니다.
- **4장과 5장:** 앞 단계 `fix:notes`가 고친 원본(커밋 `eb45e84`)의 사이트 사본을 다시 만들었습니다. 바뀐 곳은 4장의 안정 조건(hω < 2와 등호의 결과, 점검 19, timestep 위젯 설명, 실험실 키트 표시 '흔들림 커짐(hω ≥ 2)')과 5장 19차시의 두 문장입니다. `ch6`과 `day2`는 같은 키트 파일의 옛 표시를 품고 있지만 그 장면이 없어 화면에 나오지 않으므로 다시 만들지 않았습니다.
- **돌린 것:** `gen_decks.py`(새 두 교안만 그림), `gen_data.py`, 색인 `build.py`, `decks_site.py`, `anchors.py`, `see_also.py`(OK: 243 links), `build_site.py`(키 없이).

### out/에서 바뀐 것 (판 37 대비)

- **새 파일 23개:** `decks/slampid2/`(`index.html`, `s01.webp`~`s10.webp`, `t01.webp`, 12개), `decks/path/`(`index.html`, `s01.webp`~`s09.webp`, `t01.webp`, 11개).
- **바뀐 파일 7개:** `index.html`(359,074바이트), `ch4/index.html`, `ch5/index.html`, `ch11/index.html`과 `ch12/index.html`(`slampid2`의 슬라이드 줄 셋과 둘), `decks/search.json`(1,496쪽), `decks/covers.webp`(표지 26개, git이 무시하는 파일).
- 다른 페이지와 슬라이드 보기 24개는 바이트까지 그대로입니다. `site.json`도 그대로입니다. 게시하면 파일은 357개에서 380개가 됩니다. `publish_files.json`의 항목은 379개(`index.html` 빼고)입니다.
- `anchors.json`에 주 페이지의 `deck-slampid2`, `deck-path`가 더해졌습니다.

### 검사

- `test_site.py` ALL CHECKS PASSED(43,444개). `SP/decks/test_decks.py` ALL CHECKS PASSED(24,165개).
- `node check_site.js <폴더> ch4 ch5 ch11 ch12 midterm --decks=slampid2,path --strips=sample`: ALL CHECKS PASSED(1280px와 400px, 밝은 테마와 어두운 테마; 사이트 안 링크 181, 새 탭 링크 6, 슬라이드 줄 92, 축소판 1,420, 실험실 슬라이드 링크 1,124, 실험실 파일 이름 링크 384). 머리의 "시험 대비" 줄을 더한 뒤 `node check_site.js <폴더> midterm --decks=slampid2,path --strips=sample`: ALL CHECKS PASSED.
- 스크린숏으로 본 것: 주 페이지 머리(마지막 수업일 12/7, "시험 대비" 줄), 슬라이드 단(교안 26개, 1496쪽), 새 보기 `path`의 머리, 11장 13차시의 슬라이드 줄 둘. 교안 카드, 날짜별 12/7, 교안별 `slampid2` 표는 색인 `course-index.html`을 헤드리스 Edge로 연 화면에서 보았고, 13장 줄은 `out/index.html`의 글로 읽었습니다.

### 다음 단계가 알아야 할 것

- 게시(`site:publish`): 새 파일 23개와 바뀐 7개(`index.html` 포함)를 판 37 위에 보냅니다. 슬라이드 보기 다른 24개와 다른 페이지는 보내지 않아도 됩니다.
- 13장 줄의 "교재 코드 v3c13" 링크(`build-src/vol3/v3c13`)는 확인하지 않았습니다. 새 교안들은 예제 경로를 `examples\vol3\<NN-name>`으로 적습니다.
- 학습자가 정할 것: 157쪽 PDF를 넣을지, `slampid`와 `slampid2`의 13~15차시와 `path`의 19, 20차시를 배운 날, 2026-12-07 오후의 진도.
- 주 페이지에 로컬 경로(교안 PDF 경로와 "경로 복사" 단추, 장 표의 폴더)가 보이는 일은 그대로입니다(판 37의 기록).

## site:publish, 판 38 (2026-12-08)

워크플로 `site-1208.js`의 단계 `site:publish`가 `site:join`이 로컬에 넣은 것을 게시했습니다. 진행 기록은 `workflow/progress/site-publish.md`, 비교 스크립트와 그림 묶음은 스크래치의 `site-1208/site-publish/`에 있습니다. `out/`은 고치지 않았습니다.

### 게시 전에 읽은 것

- **판 37과의 차이:** `git diff b9698ca -- self-study/site/out`을 낱말 단위로 묶어 모두 읽었습니다. 바뀐 것은 위 "site:join" 절이 적은 것뿐이었습니다. 주 페이지의 머리(12/7, "시험 대비" 줄), 교안 카드 둘, 날짜별 12/7, 13장 줄, 4장의 안정 조건(hω < 2, 등호에서는 흔들림이 커짐; 25걸음 뒤 5.1m, 50걸음 뒤 10.1m, 100걸음 뒤 20.1m를 x_n = (-1)^n x0 (1 + 2n)으로 검산함), 5장 19차시의 두 문장, 11장과 12장의 `slampid2` 슬라이드 줄입니다.
- **`decks/search.json`:** 교안 24개는 판 37과 같고, 빠진 교안은 없고, `slampid2`와 `path`가 더해졌습니다(구조 비교). 게시된 판 37의 파일은 커밋 `b9698ca`의 파일과 끝의 줄바꿈(CRLF)만 다릅니다.
- **새 슬라이드 보기 둘:** 머리, 막대, 끝은 `slampid` 보기와 같은 틀입니다. 쪽마다 글이 `SP/decks/data/<id>.json`과 `search.json`의 글과 같고, 그림 참조(스프라이트, 위치, 높이)가 맞습니다(어긋남 0). 두 교안의 글을 모두 읽었습니다. pdftotext의 글을 쓴 쪽은 `slampid2` 67, 88쪽과 `path` 36, 37, 56쪽입니다.
- **그림:** 두 교안의 183쪽을 네 쪽씩 묶은 47장(`slampid2` 24장, `path` 23장), 축소판 둘, 표지 묶음 `decks/covers.webp`(표지 26개, `cv14`가 `slampid2`, `cv15`가 `path`)를 모두 보았습니다. 강의 슬라이드 밖의 것(개인 정보, 로컬 경로, 다른 수강생의 것)은 없었습니다. 몇몇 쪽에는 출처를 적은 제3자 사진(예: NASA/JPL-Caltech)이 있습니다(사이트 전체의 기록과 같은 조건).

### 게시

- **시작할 때:** 판 37(`1796695974-8114`, 파일 357개, read는 owner). `get_artifact`가 조직 밖 손님이 초대되어 있다고 알렸습니다. `list_files`의 sha256 357개 가운데 350개가 `out/`과 같았고, 다른 7개가 위의 바뀐 파일과 꼭 맞았습니다. 게시된 `index.html`, `ch4`, `ch5`, `ch11`, `ch12`는 커밋 `b9698ca`의 파일과 같았습니다.
- **판:** 38, 판 id `1796698976-4788`, 파일 380개(2026-12-08 12:02). `publish_files` 한 번에 `slug`, `base_version` `1796695974-8114`, 파일 30개(바뀐 7개와 새 23개, 13.1 MB쯤)를 주었습니다. `title`, `icon`, `contract`, `mode`는 주지 않았습니다.
  - 바뀐 7개: `index.html`, `ch4/index.html`, `ch5/index.html`, `ch11/index.html`, `ch12/index.html`, `decks/covers.webp`, `decks/search.json`.
  - 새 23개: `decks/slampid2/`(`index.html`, `s01.webp`~`s10.webp`, `t01.webp`)와 `decks/path/`(`index.html`, `s01.webp`~`s09.webp`, `t01.webp`).
- **게시한 뒤:** `decks/path/index.html`, `decks/slampid2/s01.webp`, `index.html`을 판 38에서 `read_file`로 받아 `out/`과 바이트까지 같음을 `cmp`로 보았습니다. `list_files`의 sha256 380개도 모두 `out/`과 같습니다.
- **`R/published.json`:** `ch4`, `ch5`, `ch11`, `ch12`, `index`의 `site_version`을 "38 (1796698976-4788)"로, `updated`를 2026-12-08로 적고, `index.site_checked`에 이 게시를 더했습니다.

### 다음 단계가 알아야 할 것

- `out/`은 판 38과 같습니다.
- `publish_files.json`에는 주 페이지 `index.html`이 없습니다(항목 379개). 게시 목록을 그 파일만으로 만들면 주 페이지가 빠지니, `index.html`을 따로 더해야 합니다.
- 그대로 남은 것: 157쪽 PDF(`EXCLUDED_PDFS`에 잠시 적음)를 넣을지, `slampid`와 `slampid2`의 13~15차시와 `path`의 19, 20차시를 배운 날, 2026-12-07 오후의 진도는 학습자가 정합니다. 13장 줄의 "교재 코드 v3c13" 링크는 확인하지 않았습니다. 주 페이지의 로컬 경로(판 37의 기록)도 그대로입니다.

### 학습자가 claude.ai에서 확인할 것

- 주 페이지 머리에 "색인의 마지막 수업일 12/7 (월)"과 "시험 대비" 줄이 보이는지, 그 줄의 링크가 여섯 페이지를 여는지.
- 슬라이드 단에 교안 26개와 1496쪽이 적혀 있고, 교안 목록에 `slampid2`(3일차 개정판)와 `path`(4일차)의 카드가 제 표지로 보이는지. 카드를 누르면 보기가 열리는지.
- 날짜별의 12/7 오전 카드(16~18차시, 57쪽까지)와 장 표의 13장 줄.
- 11장 11~13차시와 12장 14, 15차시의 슬라이드 줄에 개정판 줄이 있고, 축소판을 누르면 `decks/slampid2`의 그 쪽(`#pN`)에서 서는지.
- `path` 보기에서 "차시별로 가기"와 "텍스트 보기"가 움직이는지.
- 4장의 timestep 위젯과 점검 19에서 hω = 2가 "흔들림 커짐"으로 나오는지, 5장 19차시의 고친 두 문장.
- 주 페이지의 슬라이드 찾기에서 새 교안의 낱말(예: "릴레이 자동 튜닝", "RRT*")을 찾으면 `slampid2`, `path`의 쪽이 나오는지.

## site:join of site-1208b, 게시 전 (2026-12-08 16:07 ~ 16:45)

워크플로 `site-1208b.js`의 단계 `site:join`이 13장 자습 페이지 `ch13`, 실습 저장소 페이지 넷(`exercise`, `exercise1`~`exercise3`), 글만 옮긴 교안 열한 개(`path2`와 파이썬 과정 교안 열 개)를 사이트에 넣고 로컬에서 검사했습니다. 게시는 하지 않았습니다. **`out/`은 지금 게시된 판 38(`1796698976-4788`, 커밋 `c9f1b50`)보다 앞서 있습니다.** 진행 기록은 `workflow/progress/site-1208b/site-join.md`, 스크립트와 스크린숏은 스크래치의 `site-1208b/site-join/`에 있습니다.

### 한 일과 까닭

- **`pages.json`:** `ch13`을 장별 자습의 `ch12` 뒤에, `exercise`, `exercise1`, `exercise2`, `exercise3`을 시험 대비의 `midterm5` 뒤에 더했습니다. 제목은 각 페이지의 `<title>`, 짧은 이름은 "13장 경로 설계", "실습 안내와 장별 지도", "실습 1권 1~5장", "실습 1권 6~9장", "실습 1권 10~20장과 그 밖"입니다. 다섯 페이지 모두 따로 서는 artifact가 없어 `url`은 사이트의 딥 링크입니다. `ch13`의 `assets`는 `R/ch13/page/publish_files.json`(그림 6, 데이터 6, `fig3d.js`)입니다.
- **`R/published.json`:** 다섯 페이지의 항목(`file`, `built`, `site_path`, `note`)을 더했습니다. `published`와 `site_version`은 게시 단계가 적습니다. 수업 색인의 `gen_data.py`가 이 항목으로 페이지 주소와 절 이름을 읽습니다.
- **수업 색인(`R/course-index`):** `gen_data.py`에서 13장 줄의 자습을 `ch13`으로, `STUDY_PAGES`와 `PAGE_NOTES`에 `ch13`과 실습 페이지 넷을, `STUDY_SECTIONS`에 `path`와 `path2`의 16~20차시를 `ch13`의 `s16`~`s20`으로, `EXTRAS`에 실습 페이지 넷을 더했습니다. `build.py`의 머리에서 "자습 세트"에 `ch13`을, "시험 대비" 줄에 실습 페이지 넷을 더했습니다. 그래서 날짜별 12/7과 12/8 카드, 교안별 `path`와 `path2`, 13장 줄이 `ch13`의 차시 절로 이어집니다.
- **슬라이드 줄:** `path`(그림 있는 교안)의 16~20차시 줄 다섯 개가 `ch13`의 차시 제목 아래에 놓입니다. `path2`는 글만 옮긴 교안이라 줄이 없고, `ch13` 본문의 교안 쪽 표시 144개가 `decks/path2/index.html#pN` 링크가 됩니다. `path2`와 `path`의 보기에서 "차시별로 가기"의 자습 링크도 `ch13`으로 갑니다. `path`의 19, 20차시는 수업에서 `path2`로 배웠지만, 12장처럼 수업 전 차시에도 줄을 둡니다.
- **함께 보기(`links.json`, 243개에서 296개):** 13장 쪽 16개(12장 정리에서 13장으로, 11장 점유 격자와 13.1 부풀리기 양쪽, 3장 순기구학과 13.1 관절 공간 양쪽, 13.2 꺼내는 순서에서 꺼내는 순서 페이지로, 13.2 A*와 실습 3권 13장 양쪽, 3장 특이점과 13.6 양쪽, 부록 C에서 3장 역기구학과 야코비안으로, 13.7 장면에서 4장의 도와 라디안 규칙으로, 13.7에서 12장 12.12, 12.2, 12.9로)와 시험 대비 쪽 37개(예상문제 안내의 장별 지도에서 실습 안내의 장별 지도로, `midterm1`과 `midterm2`의 1권 각 장에서 실습 페이지의 같은 장으로; 실습 항목이 없는 18, 19장은 뺐습니다)입니다. 덱 보기는 `pages.json`의 페이지가 아니라서 함께 보기의 목적지가 될 수 없습니다. `ch13`과 두 덱은 위의 슬라이드 줄, 교안 쪽 링크, 보기의 자습 링크로 이어집니다. 줄 배치를 지키려고 새 줄은 파일 끝에 덧붙였습니다.
- **`README.md`:** 페이지 목록 표에 `ch13`과 시험 대비 줄을 더하고, 슬라이드 보기 수를 서른일곱으로 고쳤습니다.
- **다시 만든 순서:** `gen_decks.py`(PDFium 가상 환경; `decks/data`, `img`, `fixed`의 241개 파일이 그대로), `gen_data.py`와 `build.py`(교안 37개, 수업일 14일, 장 13개), `decks_site.py`(보기 37개를 모두 다시 씀: 막대의 페이지 목록에 새 페이지 다섯이 들어감), `anchors.py`, `see_also.py`(296개 OK), `build_site.py`(키 없이 모든 페이지). `SP/midterm/out/midterm.html`의 오후 수정(F26, 자료와 라이선스의 두 문장)도 이때 들어갔습니다.

### out/에서 바뀐 것

- 이 단계 앞의 `out/`과 견주어: 새 파일 18개(`ch13/` 14개(페이지와 보조 파일 13개), `exercise`~`exercise3`의 4개)와 바뀐 파일 65개(주 페이지, 페이지 27개, `site.json`, 슬라이드 보기 37개). 페이지와 보기는 막대의 페이지 목록과 페이지 표가 바뀌어서 모두 달라졌습니다. 내용이 바뀐 페이지는 `ch11`, `ch12`, `day2`, `ch4`, `trainer`, `midterm`, `midterm1`, `midterm2`(함께 보기 상자), `midterm`(F26), 주 페이지(색인)입니다.
- 게시된 판 38(커밋 `c9f1b50`)과 견주어: 84개 파일, 19.2 MB(바뀐 55개, 새 29개). 목록은 스크래치의 `site-1208b/site-join/to_publish_vs_v38.txt`에 있습니다. `decks/` 38개(보기 37개와 `search.json`), `ch13/` 14개(페이지와 보조 파일 13개), 실습 페이지 4개, 주 페이지, `site.json`, 다른 페이지 27개입니다. `decks/covers.webp`와 그림 파일은 그대로입니다. `publish_files.json`은 408개(주 페이지 빼고)입니다.
- `ch13/index.html`은 문서 한 벌이라 `split_document()`로 넣었습니다. 사이트 사본의 머리에 import map이 하나 있고, 그 앞에는 테마 초기화 스크립트(모듈이 아닌 것) 하나뿐이며, 모듈 스크립트 `fig3d.js`는 body 끝에 하나입니다.

### 검사

- `SP/decks/test_decks.py`: ALL CHECKS PASSED(29,975). `test_site.py`: ALL CHECKS PASSED(57,904).
- `SP/fig3d/test_fig3d.js` 185개, `R/ch13/page/test_page.js` 80개, `SP/exercise/page/test_page.py` 모두 통과.
- `node check_site.js <빈 폴더> ch13 exercise exercise1 exercise2 exercise3 midterm midterm1 ch12 --decks=path2,py6,git --strips=sample`(16:13~16:38): ALL CHECKS PASSED. 사이트 안 링크 294개를 눌렀고, 슬라이드 줄 36개(네 화면 합), 축소판 636개, 픽셀 비교 108개, 교안 쪽 링크 1040개를 보았습니다.
- 3차원 보기: `ch13:page`가 만든 `check_fig3d.js`의 페이지용 사본(줄임 움직임 흉내, cdnjs와 Google Fonts 허용)에 `.webp` 형식을 더한 사본으로 사이트 사본 `out/ch13/index.html`을 1280px와 400px, 밝은 테마와 어두운 테마에서 돌렸습니다. ALL CHECKS PASSED: 보기 6개가 모두 그려지고, React 한 벌, jsdelivr 파일 15개, 콘솔 기록 0, 실패한 요청 0, WebGL이 없을 때의 안내 글. 원본 `SP/fig3d/check/check_fig3d.js`는 장 페이지에서 그대로는 통과하지 못합니다(`ch13:page`의 기록).
- 스크린숏을 네 장씩 묶어 읽었습니다: 주 페이지의 머리(마지막 수업일 12/8, 자습 세트의 13장, 시험 대비 줄의 실습 네 링크), 페이지 목록(장별 자습의 13장, 시험 대비 열 개), 날짜별 12/8 카드(자습 19, 20), 슬라이드 찾기, `ch13`의 머리와 16차시 슬라이드 줄과 함께 보기 상자, 3차원 보기(토러스, 퍼텐셜 곡면, 거리장, 부풀리기, 3관절 팔), `path2` 보기 79쪽(수식), `py6` 보기, 실습 페이지 넷, `midterm1`의 새 함께 보기 상자. 400px와 어두운 테마도 보았습니다. 깨진 곳은 없었습니다.

### 다음 단계가 알아야 할 것

- **`path2` 보기의 사실 줄 "고친 글"이 "텍스트 보기의 글을 59쪽에서 64곳 고쳤습니다."라고 적습니다.** 글만 옮긴 보기에는 "텍스트 보기" 접기가 없어서 맞지 않는 문장입니다. 문구는 `SP/decks/decks_site.py`의 `FACT`(`fixed_n`, 105행)에 있고, 이 단계의 쓰기 범위 밖이라 고치지 않았습니다(`fix:path2`도 같은 것을 적었습니다). 고치면 `decks_site.py`, `build_site.py`(키 없이 돌릴 필요는 없고 보기만 바뀜), `test_decks.py`를 다시 돌립니다.
- `ch13` 페이지는 장 제목을 교안의 말인 "경로 설계"로 적고, 원고와 수업 색인의 13장 줄은 "경로 계획"입니다. 머리 줄의 "교재 13장 경로 설계"는 원고 제목과 다릅니다. 고치지 않았습니다.
- 게시: 위의 84개 파일을 한 번에 보냅니다(파일 256개, 64 MiB 안). 게시 뒤에 `R/published.json`의 새 항목 다섯에 `published`와 `site_version`을 적습니다.
- 게시한 뒤 claude.ai 화면에서 볼 것: `ch13`의 3차원 보기 여섯이 jsdelivr 모듈과 `ch13/data/*.json`을 읽어 그려지는지(이 사이트의 프레임에서 스크립트가 돌아야 합니다), 실습 페이지의 접기와 링크, `path2` 보기의 수식.
- `guide/gen_robotics.py`와 `guide/check_robotics.py`는 수업 색인의 마지막 수업일이 2026-12-08이라 그대로 멈춥니다(`kit:text`의 기록).

## site:publish of site-1208b, 판 39 (2026-12-08 16:57)

워크플로 `site-1208b.js`의 단계 `site:publish`가 위 `site:join` 절이 로컬에 넣은 것을 게시했습니다. 진행 기록은 `workflow/progress/site-1208b/site-publish.md`, 검사 스크립트는 스크래치의 `site-1208b/site-publish/tools/`에 있습니다. `out/`은 고치지 않았습니다.

### 게시 전에 읽은 것

- **새 페이지:** `ch13`(본문, 그림 6장, 데이터 6개, `fig3d.js`)과 실습 페이지 넷(`exercise`, `exercise1`~`exercise3`)을 처음부터 끝까지 읽었습니다. 실습 페이지의 "fixture not found" 오류는 실습 저장소에 `conftest.py`가 없어서 실제로 나는 것입니다.
- **바뀐 페이지:** 판 38(커밋 `c9f1b50`)과의 차이를 읽었습니다. 막대의 페이지 목록, 주 페이지의 색인(12/8 카드, 13장 줄, 시험 대비 줄의 실습 링크), 함께 보기 상자, `midterm`의 F26 문장입니다.
- **새 슬라이드 보기 11개:** `tools/deckcheck.py`로 쪽마다 보기의 글이 `SP/decks/data/<id>.json`과 같음을 보았습니다(어긋남 0). `path2`는 뽑은 글 98쪽, 고친 글 59쪽이고, 고친 글은 `SP/decks/fixed/path2.json`과 같고 접기 안의 원래 글은 뽑은 글과 같습니다. `path2`의 고침 64곳을 모두 읽었습니다. 11개 보기의 머리, 사실 줄, 메모, 끝을 읽었습니다. 가린 자리("(초대 링크 생략)", "(전자우편 주소 생략)", "(이름 생략)")가 남아 있고 전화번호는 없습니다.
- **`decks/search.json`:** 교안 37개. 새 11개의 글은 뽑은 글이거나 `path2`의 고친 글(평문 35쪽)과 같습니다.
- **개인 정보:** 전자우편은 `me@mail.com`(git 교안의 예), pyenv 교안이 말하는 학교 도메인, 실습 1권 노트북의 예시 자료 `hong.gildong@sesac.co.kr`, `@example` 주소뿐입니다. 학습자의 로컬 경로는 없습니다.

### 게시

- **시작할 때:** 판 38(`1796698976-4788`, 파일 380개). `list_files`의 sha256 380개 가운데 325개가 `out/`과 같고, 다른 55개와 새 29개가 `site:join`의 목록 84개와 꼭 맞았습니다.
- **판:** 39, 판 id `1796716634-3121`, 파일 409개(2026-12-08 16:57 KST). `publish_files` 한 번에 `slug`, `base_version` `1796698976-4788`, 파일 84개(19,244,466바이트)를 주었습니다. `title`, `icon`, `contract`, `mode`는 주지 않았습니다.
  - 새 29개: `ch13/` 14개(`index.html`, `fig3d.js`, `data/` 6개, `img/` 6개), `exercise`~`exercise3`의 `index.html` 4개, 슬라이드 보기 11개(`decks/path2`, `git`, `pyenv`, `py3`~`py9`, `py8a`, `py8b`의 `index.html`).
  - 바뀐 55개: 주 페이지 `index.html`, `site.json`, 페이지 27개(막대의 페이지 목록), 슬라이드 보기 26개, `decks/search.json`.
- **게시한 뒤:** `ch13/index.html`, `exercise1/index.html`, `index.html`을 판 39에서 `read_file`로 받아 `out/`과 바이트까지 같음을 `cmp`로 보았습니다. `list_files`의 sha256 409개가 모두 `out/`과 같습니다.
- **`R/published.json`:** 사이트 자리가 있는 31개 항목의 `site_version`을 "39 (1796716634-3121)"로 적고(판 39는 모든 페이지를 다시 보냈습니다), 새 다섯 항목에 `published` 2026-12-08을 더하고, `index.site_checked`에 이 게시를 더했습니다.

### 다음 단계가 알아야 할 것

- `out/`은 판 39와 같습니다. `publish_files.json`에는 주 페이지 `index.html`이 없으니 게시 목록에 따로 더해야 합니다.
- 고치지 않고 남긴 것:
  - `ch13`의 장 제목 "경로 설계"는 교안 1쪽, 원고, 수업 색인의 "책 13장 경로 계획"과 다릅니다.
  - `path2` 보기의 사실 줄이 글만 옮긴 보기에는 없는 "텍스트 보기"를 말합니다(`SP/decks/decks_site.py`, `FACT["fixed_n"]`).
  - `ch13`의 3관절 팔 3차원 보기 설명이 (0.40, 0.12)의 기둥을 "오른쪽 위 기둥"이라 부릅니다. 작은 것입니다.
  - 실습 저장소의 `src/copy.py`가 표준 모듈 `copy`를 가립니다. 그래서 `src/search.py`(실습 1권), `src/py-lab04c-tuple.py`(실습 2권, traceback을 거쳐), `src/map_filter.py`(실습 3권, `help()`를 거쳐)의 출력에 설명 없는 "[1, 2, 3]"과 "[1, 2, 3, 4]" 두 줄이 있습니다. `py-mini04-roster`의 `from solution import`도 `solution.py`의 출력을 함께 찍습니다. 페이지가 이를 설명하지 않습니다.
  - 팀 페이지에 학습자의 공개 저장소 주소가 있습니다(이번 변경 전부터).
- `guide/gen_robotics.py`와 `guide/check_robotics.py`는 그대로 멈춥니다. `fig3d`의 페이지용 검사 사본은 스크래치에만 있습니다.

### 학습자가 claude.ai에서 확인할 것

- `ch13`의 3차원 보기 여섯이 그려지는지. 이 보기는 jsdelivr의 모듈과 `ch13/data/*.json`을 읽으므로 사이트 프레임에서 스크립트가 돌아야 합니다(NoScript는 프레임 도메인마다 허용합니다).
- 실습 페이지의 접기, "모두 펴기"와 "모두 접기", 시험 대비 페이지로 가는 링크.
- `path2` 보기의 고친 글에 있는 수식(MathJax).
- 주 페이지의 12/8 카드와 시험 대비 줄의 실습 링크.

## 판 40 (2026-12-08 17:42, 메인 세션): 판 39 뒤에 고친 넷

판 39의 뷰어 확인과 위 `site:publish` 절의 "고치지 않고 남긴 것"에서 넷을 고쳐 판 40(`1796719331-7b19`)으로 게시했습니다. 자세한 것은 `REVIEW.md`의 "판 40" 절에 있습니다.

### 바꾼 것

- `pages.json`: 13장의 제목과 목록 이름을 "13장 경로 계획: 부딪히지 않는 길 찾기"로 바꿨습니다. 그래서 모든 페이지와 보기의 막대가 바뀌었습니다.
- 13장 페이지와 그림 데이터: 제목과 3관절 팔 설명(`R/ch13/STATE.md`의 "판 40 고침").
- `SP/decks/decks_site.py`: 글만 옮긴 보기의 "고친 글" 문장(`SP/decks/STATE.md`의 "판 40 고침").
- `SP/exercise/page/build.py`: 출력 줄 넷의 설명(`SP/exercise/STATE.md`의 "판 40 고침").
- `SP/fig3d/check/check_fig3d.js`: 장 페이지와 그 사이트 사본을 위한 `--page`를 더했습니다(줄인 움직임을 흉내 내고, cdnjs와 Google Fonts를 허용).
- 다시 만든 순서: 13장 그림 데이터, 13장 페이지, 실습 페이지, 수업 색인(`gen_data.py`, `build.py`), `decks_site.py`, `anchors.py`, `see_also.py`, `build_site.py`.

### 검사와 게시

- 검사: `test_decks.py`(29,977), `test_site.py`, `test_fig3d.js`, 13장 `test_page.js`, 실습 `test_page.py`, `check_site.js`(주 페이지, `ch13`, `exercise1`~`exercise3`, `--decks=path2 --strips=sample`), `check_fig3d.js --page`(사이트 사본 `ch13`)가 모두 통과했습니다.
- 게시 전: `list_files`의 409개 가운데 339개는 `out/`과 같았고 70개는 판 39를 커밋한 상태와 같았습니다. 그 70개를 판 39와 비교해 모두 읽었습니다.
- 게시: `publish_files` 한 번, `base_version` `1796716634-3121`, 파일 70개(16,671,634바이트), 바뀐 것만 보냈고 새 파일은 없습니다. `title`, `icon`, `contract`, `mode`는 주지 않았습니다.
- 게시 뒤: 409개의 sha256이 모두 `out/`과 같습니다. 네 파일은 받아서 `cmp`로 같음을 보았습니다. `R/published.json`의 31개 `site_version`을 "40 (1796719331-7b19)"로 적었습니다.

### 다음 단계가 알아야 할 것

- `out/`은 판 40과 같습니다.
- 13장을 새로 열고 목차의 먼 차시(19, 20차시)를 처음 누르면 일찍 멈춥니다. 3차원 보기가 스크롤 도중에 붙으며 커지기 때문입니다. `nav.py`의 고칠 길은 `REVIEW.md`의 "판 40" 절에 있습니다.

## 판 41 (2026-12-08 20:02, 메인 세션): 목차 클릭이 늦게 커지는 그림을 따라감

판 40의 뷰어 확인에서 찾은 목차 클릭 문제를 고쳐 판 41(`1796727734-d912`)로 게시했습니다. 자세한 것은 `REVIEW.md`의 "판 41" 절에 있습니다.

### 바꾼 것

- `nav.py`: 공통 스크립트에 따라가기 블록(77줄)을 더했습니다. 같은 페이지 안의 절로 가는 링크를 누르면, 스크롤이 멈출 때마다 목표의 자리를 보고 다시 갑니다. 휠, 터치, 포인터, 마우스, 키 입력, 주소의 # 변화, 설명되지 않는 스크롤에서 멈춥니다.
- `measure_toc.js`(새 파일): 새로 연 페이지에서 링크를 누르고 선 자리를 재는 headless Edge 스크립트입니다. 머리 주석에 쓰는 법과 판 41의 결과가 있습니다.
- 다시 만든 순서: `SP/decks/decks_site.py`, `build_site.py`(모든 페이지). HTML 69개(주 페이지, 페이지 31개, 교안 보기 37개)가 바뀌었고, 다른 파일은 그대로입니다.

### 검사와 게시

- 검사: `test_site.py`, `test_decks.py`(29,977), `check_site.js`(주 페이지, `ch13`, `team`, `--decks=path2 --strips=sample`)가 통과했습니다. `measure_toc.js`로 13장 42번(위로 10번 포함), 다른 페이지 82번, 주 페이지 12번, `path2` 보기 12번을 눌러 모두 제자리에 섰습니다.
- 게시: `publish_files` 한 번, `base_version` `1796719331-7b19`, 파일 69개(16,870,918바이트), 새 파일은 없습니다. `title`, `icon`, `contract`, `mode`는 주지 않았습니다.
- 게시 뒤: 409개의 sha256이 모두 `out/`과 같습니다. 세 파일은 받아서 `cmp`로 같음을 보았습니다. `R/published.json`의 31개 `site_version`을 "41 (1796727734-d912)"로 적었습니다.

### 다음 단계가 알아야 할 것

- `out/`은 판 41과 같습니다(판 42까지의 일은 아래 "판 42" 절).
- 판 40 절의 "13장을 새로 열고 목차의 먼 차시를 처음 누르면 일찍 멈춥니다"는 판 41에서 고쳤습니다.
- 실행 `p57-fig`가 13장 페이지에 일곱째 그림 쌍을 만들고 있습니다. 끝나면 메인 세션이 `build_site.py ch13`으로 넣고 판 42로 게시합니다(`workflow/AUTO_RESUME.md`의 "The run p57-fig").

## 판 42 (2026-12-08 22:24, 메인 세션): 13장 일곱째 그림 쌍 potcut

실행 `p57-fig`가 만든 13장의 일곱째 그림 쌍 `potcut`(교안 `path2` 57쪽 그림과 그 3차원 짝)을 넣어 판 42(`1796736260-c48d`)로 게시했습니다. 자세한 것은 `REVIEW.md`의 "판 42" 절에 있습니다.

### 바꾼 것

- 13장: `build_site.py ch13`로 사이트 사본을 다시 만들었습니다. `ch13/index.html`과 `ch13/fig3d.js`가 바뀌고, `ch13/data/potcut.json`과 `ch13/img/potcut.png`가 새로 생겼습니다. 다른 파일은 그대로입니다.
- `check_site.js`: 픽셀 검사가 잘라 견주는 자리를 0.5px 안에서 옮겨 보고 가장 잘 맞는 값을 씁니다. 기준값은 그대로입니다. 까닭은 `REVIEW.md`의 "판 42" 절에 있습니다.

### 검사와 게시

- 검사: `test_site.py`, `test_decks.py`, `check_site.js`(주 페이지와 `ch13`, `--strips=sample`, 고친 픽셀 검사, 가장 나쁜 썸네일 4.24~6.3, 이웃 슬라이드 거부 11.8~16.2), `check_fig3d.js`(사이트 사본, `--page`, 일곱 그림, 1280px과 400px, 밝게와 어둡게)가 모두 통과했습니다. 회귀 검사: `check_site.js`(6장, 7장, 11장, 12장, `--strips=sample`)도 고친 검사로 모두 통과했습니다. 네 화면의 픽셀 비교 312번에서 가장 나쁜 차이는 5.56(`slampid` 38쪽, desktop-dark)입니다. 자기 칸이 다른 칸보다 가장 조금 가까운 곳도 0.87 더 가깝습니다(`hw` 40쪽).
- 게시: `publish_files` 한 번, `base_version` `1796727734-d912`, 파일 4개(519,644바이트). `title`, `icon`, `contract`, `mode`는 주지 않았습니다.
- 게시 뒤: 411개의 sha256이 모두 `out/`과 같습니다. `R/published.json`의 31개 `site_version`을 "42 (1796736260-c48d)"로 적었습니다.

### 다음 단계가 알아야 할 것

- `out/`은 판 42와 같습니다.
- `check_site.js`는 한 번에 하나만 돌리고, `fig3d/check/check_fig3d.js`와도 함께 돌리지 않습니다. 두 스크립트의 디버깅 포트 범위(9800~9949, 9850~9949)가 겹칩니다. 2026-12-08에 두 `check_site.js`가 같은 포트를 골라 한 브라우저를 함께 몰았습니다.

## hbkb의 site:join (2026-12-10, 게시 전): 페이지 hbkb와 바깥 참고 상자

학습자의 요청(2026-12-10 오전) "용어 기준 및 참고 자료 사이트 추가 https://wimblerobotics.github.io/"에 따라, 실행 `hbkb`(`workflow/hbkb.js`)가 HB Robotics Knowledge Base(영어로 쓴 ROS 2 글 모음, 라이선스 없음)를 사이트의 용어 기준과 참고 자료로 넣었습니다. 이 단계는 로컬에서 넣고 검사만 했습니다. **`out/`은 이제 게시된 판 42보다 앞서 있습니다.** 게시는 다음 단계 site:publish가 합니다. (2026-12-10 15:00에 판 43으로 게시했습니다. 아래 절 "판 43"을 보십시오.) 페이지와 데이터의 상태는 `SP/hbkb/STATE.md`에 있습니다.

### 바꾼 것

- `pages.json`: 페이지 `hbkb`(제목 "HB Robotics Knowledge Base: 용어 기준과 읽기 지도", 짧은 이름 "HB 지식 베이스", 묶음 참고 자료의 `materials` 뒤, 원본 `hbkb/out/hbkb.html`, 사이트 경로 `hbkb/index.html`, 따로 서는 artifact 없이 `url`은 `<색인 주소>#hbkb`)를 더했습니다. 원본은 문서 한 벌이라 `split_document()`가 나눕니다.
- `kb_refs.py`(새 파일): 「바깥 참고: HB Robotics Knowledge Base」 상자입니다. `SP/hbkb/links.json`의 링크 97개를 출발 절마다 상자 하나로 묶어 그 절 끝에 넣습니다. 페이지 12개(day2, ch4~ch13, team)에 상자 56개입니다. `build_site.py`는 `see_also.insert` 다음에 부르므로, 같은 절에 함께 보기 상자가 있으면 그 뒤에 옵니다. KB 링크는 모두 새 탭(`target="_blank" rel="noopener"`, `lang="en"`)이고, 상자 끝 줄은 KB가 영어로 쓴 바깥 글이라는 것과 `hbkb`의 그 장 읽기 지도(`#m-<key>`)로 가는 링크입니다. 상자의 스타일(`kb_refs.CSS`)은 상자가 있는 페이지에만 들어갑니다. 점검(`kb_refs.check`)은 `SP/hbkb/kb_pages.json`과 `anchors.json`만 읽고, git이 무시하는 KB 사본 `SP/hbkb/web`은 읽지 않습니다.
- `build_site.py`: `kb_refs`를 가져와 빌드 처음에 점검하고, 페이지마다 상자를 넣습니다. 빌드 줄에 `KB boxes <수>`가 더해졌습니다.
- `test_site.py`: 검사 11을 더했습니다. `kb_refs.check`, 상자 낱말의 문구 규칙, 페이지마다 상자의 수가 `links.json`의 출발 절 수와 같은지, 상자가 앵커 뒤에 있고 같은 절의 함께 보기 상자 뒤에 있는지, KB 링크의 주소와 순서와 새 탭, 읽기 지도 링크, 그리고 모든 페이지와 슬라이드 보기 서른일곱 개의 막대에 `hbkb`가 있는지 봅니다. 일부러 넣은 고장 여덟 가지(링크 하나 뺌, 없는 KB 쪽, 같은 짝 두 번, 없는 앵커, rel 빠짐, 상자 하나 빠짐, 막대에서 `hbkb` 빠짐 등)를 모두 잡았습니다(임시 스크립트 `mutate_kb.py`).
- `anchors.json`: `anchors.py`를 다시 돌렸습니다. `hbkb`의 앵커 38개만 더해졌고 다른 페이지는 그대로입니다.
- `README.md`: 파일 표에 `kb_refs.py`, 페이지 목록에 `hbkb`, 새 절 "바깥 참고 상자", 다시 돌릴 것 표에 `SP/hbkb`의 줄을 더했습니다.
- `out/`: `SP/decks/decks_site.py`(슬라이드 보기 서른일곱 개의 막대)와 `build_site.py`(키 없이, 모든 페이지)를 다시 돌렸습니다. 막대가 모든 페이지에 `hbkb`를 싣기 때문입니다. 판 42와 견주면 새 파일 1개(`hbkb/index.html`, 592,757바이트), 바뀐 파일 70개(HTML 페이지 32개 모두, `site.json`, `decks/<id>/index.html` 37개)입니다. 슬라이드 그림과 그 밖의 파일은 그대로입니다. `publish_files.json`은 411개입니다.
- 장 페이지의 사이트 사본에는 kb:terms와 check:ours가 원본에 넣은 용어 고침도 함께 들어갔습니다(5장, 6장, 11장, 시험 대비 Ⅳ 7~12장 `midterm5`. `SP/hbkb/terms.json`의 `deviations`). 6장 사본은 이제 실습 키트의 새 문자열 "흔들림 커짐(hω ≥ 2)"을 씁니다.

### 검사

- `anchors.py`, `see_also.py`(OK: 296 links), `kb_refs.py`(OK: 97 links in 56 boxes on 12 pages), `SP/hbkb/page`의 `build.py`(OK, 524,327 bytes)와 `test_page.py`(ALL CHECKS PASSED), `test_site.py`(64,253 checks, ALL CHECKS PASSED). ruff는 `kb_refs.py`, `build_site.py`, `test_site.py` 모두 통과입니다.
- 용어 고침이 든 원본의 검사: 5장, 6장, 11장의 `node test_widgets.js` 통과, `SP/midterm`의 `build.py --check` OK와 `test_midterm.py` ALL CHECKS PASSED.
- `check_site.js <임시 폴더> hbkb ch5 ch11 ch13 team --strips=sample`(14:53에 끝남): ALL CHECKS PASSED. 사이트 안 링크 213개를 따라가고 새 탭 링크 6개를 보았습니다. 슬라이드 줄 100개, 축소판 1,856개, 픽셀 비교 300번, 실험실 파일 이름 링크 280개 모두 통과입니다. 이 실행 뒤에 상자 끝 줄의 낱말 하나("이 장의"를 "이 페이지의"로. 팀프로젝트는 장이 아니기 때문)만 바꾸어 12쪽을 다시 만들고 `test_site.py`를 다시 돌렸습니다.
- 상자 화면(임시 스크립트 `boxshot.js`, `ch5#s19`, `team#day4`, `ch11#s12-4b`, 1280px과 400px, 밝게와 어둡게): 열두 경우 모두 콘솔 오류, 가로 스크롤, 넘치는 상자가 없고, 함께 보기 상자 바로 뒤에 놓이며, KB 링크는 모두 `_blank`와 `noopener`입니다. 스크린숏을 읽었습니다. `hbkb`의 머리(1280px 밝게, 400px 어둡게)와 주 페이지의 펼친 막대(참고 자료에 "HB 지식 베이스: 용어 기준과 읽기 지도")도 읽었습니다.
- `SP/decks/test_decks.py`: 29,996개 가운데 1개 실패(아래 "다음 단계가 알아야 할 것"의 새 PDF 셋). 이 단계의 변경과 무관합니다.

### 다음 단계가 알아야 할 것

- 게시할 파일: 위의 71개(새 1개, `index.html`을 포함한 바뀐 70개, 17,609,307바이트)입니다. 한 번에 보낼 수 있는 256개, 64 MiB 안입니다. 목록은 임시 폴더 `site-join/publish_paths.txt`에 있습니다.
- 3장(`day2`) 원본 `R/day2/page/kinematics.web.html`에는 커밋 `eb45e84` 전의 실습 문자열 "폭발(hω > 2)"이 남아 있어 사이트 사본 `day2`에도 있습니다. `R/day2/page`에서 `build.py --web`을 다시 돌린 뒤 `build_site.py day2`를 돌려야 합니다. 이 단계의 쓰기 범위 밖입니다.
- `SP/decks/test_decks.py`는 한 검사에서 실패합니다. 수업 저장소의 docs에 새 PDF 셋(`추정과_제어_5챕터.pdf`, `추정과제어 5챕터 보충(21~23차시).pdf`, `추정과제어 5일차 보충(24-25차시).pdf`, 2026-12-09와 12-10에 생김)이 `DECKS`에도 `EXCLUDED_PDFS`에도 없기 때문입니다. 이 단계의 변경과는 무관하고, 슬라이드 보기는 그대로입니다.
- 주 페이지(수업 색인)의 "참고 자료" 목록(`R/course-index/gen_data.py`의 `STUDY_PAGES`, `PAGE_NOTES`, `EXTRAS`)과 `R/published.json`에는 `hbkb`가 아직 없습니다. 쓰기 범위 밖이라 두었습니다. 주 페이지의 페이지 목록(`set_list_html`)과 막대에는 `hbkb`가 있습니다.
- `check_site.js`는 한 번에 하나만 돌리고, `fig3d/check/check_fig3d.js`와도 함께 돌리지 않습니다.

## 판 43 (2026-12-10 15:00, hbkb의 site:publish): 페이지 hbkb와 바깥 참고 상자 게시

위 절 "hbkb의 site:join"이 로컬에서 넣은 것을 판 43(`1796882440-d1d2`)으로 게시했습니다. 게시 전에 바뀐 것을 모두 읽었습니다.

### 게시 전에 읽은 것

- `out/`의 sha256 412개가 site:join이 마지막에 적은 값(`site-join/out_after2.sha`)과 모두 같았습니다. 판 42의 커밋 `fc9e86d`과 견주면 바뀐 파일 70개와 새 파일 1개로, site:join이 보고한 목록과 같습니다.
- 막대 변경: 페이지 57개(슬라이드 보기 37개, `depth`, `detgrad`, `exercise`~`exercise3`, `labcopy`, `linalg`, `materials`, `midterm`~`midterm4`, `rank`, `symbols`, `trainer`, `wiki`)는 막대의 `hbkb` 항목(`materials` 바로 뒤), `BUILT_JOINED`의 `"hbkb"`, `PAGES`의 `hbkb` 항목 셋만 다릅니다. `wiki`의 차이를 다 읽고, 나머지는 스크립트로 그 셋을 빼면 판 42와 바이트까지 같은지 보았습니다.
- 나머지 14개는 그 셋을 뺀 차이를 줄마다 읽었습니다. 상자 56개(day2 1, ch4 3, ch5 5, ch6 4, ch7 5, ch8 5, ch9 3, ch10 2, ch11 14, ch12 3, ch13 7, team 4)와 링크 97개, 열두 페이지에 똑같이 들어간 상자 CSS 24줄, 상자 끝 줄. 용어 고침(5장 실행기(executor), 6장 tf에서 TF 아홉 곳과 실습 문자열 "흔들림 커짐(hω ≥ 2)", 11장 lidar와 SLAM과 MCL의 소문자, `midterm5`의 SLAM 소문자). 주 페이지는 페이지 목록의 `hbkb` 항목, `site.json`은 `hbkb`와 날짜만 다릅니다.
- 새 페이지 `hbkb`: 보이는 글 전체(용어 표 열두 묶음 186개, 기준과 다르게 쓴 곳 21곳, 장별 읽기 지도 12개, KB 223쪽의 한 줄 요약, 읽은 방법)를 처음부터 끝까지 읽었습니다. 스타일과 스크립트는 사이트 키트의 것과 같고, 페이지 스크립트는 `midterm`의 것과 같으며, 페이지 CSS는 `midterm`의 것에 이 페이지의 규칙을 더한 것입니다. 바깥 자원은 Google Fonts와 막대의 가이드 링크뿐입니다.
- 링크 점검(임시 스크립트 `links.py`): `hbkb`와 상자가 있는 12쪽의 링크 2,484개가 모두 있는 KB 쪽(`SP/hbkb/kb_pages.json`)이나 있는 앵커로 갑니다. 남은 것은 판 42부터 있던 키트의 `#` 링크뿐입니다.
- `test_site.py`: 64,253개, ALL CHECKS PASSED(게시 직전에 다시 돌림).

### 게시

- `get_artifact`: 살아 있는 판이 `1796736260-c48d`(판 42)인 것을 확인했습니다. 조직 밖 사람이 초대되어 있다고 알려 주며, 학습자는 2026-12-10에 그들이 학습 자료를 보아도 된다고 했습니다.
- `list_files`: 게시 전 411개 가운데 341개가 `out/`과 sha256이 같고, 다른 70개가 게시 목록과 같았습니다.
- `publish_files` 한 번, `base_version` `1796736260-c48d`, 파일 71개(바뀐 70개와 새 `hbkb/index.html`, 17,609,307바이트). `title`, `icon`, `contract`, `mode`는 주지 않았습니다. 결과는 판 43, `1796882440-d1d2`, 파일 412개입니다.
- 게시 뒤: `list_files`의 sha256 412개가 모두 `out/`과 같습니다. `read_file`로 `hbkb/index.html`, `ch5/index.html`, `index.html`을 받아 `out/`과 바이트까지 같은 것을 보았습니다. `R/published.json`의 `site_version` 31개를 "43 (1796882440-d1d2)"로 적고, 항목 `hbkb`를 더했습니다.

### 다음 단계가 알아야 할 것

- `out/`은 판 43과 같습니다.
- `hbkb`의 요약 한 줄(software/robot-state-publisher-and-joint-state-publisher)에 마크다운 백틱이 글자 그대로 보입니다(`` `robot_state_publisher` ``). 원본은 `SP/hbkb/digest/sw.json`입니다. 이 단계의 쓰기 범위 밖이라 두었습니다.
- 위 절의 남은 일(3장 `day2`의 옛 실습 문자열, 수업 색인 목록의 `hbkb`, 새 PDF 셋)은 그대로입니다. `trainer`의 기록은 `guide/published.json`에 있어서 고치지 않았습니다.
- 실제 보기 창에서만 볼 수 있는 것(막대의 새 항목, 상자의 새 탭 링크, 읽기 지도 링크)은 아직 확인하지 않았습니다.

## 판 44 (2026-12-10 18:34, 메인 세션): 다른 페이지에서 절로 오는 링크의 착지

판 43의 뷰어 확인에서 찾은 착지 결함(5장 상자의 끝 줄에서 `hbkb#m-ch5`로 가면 절보다 아래에 섬)을 고쳐 판 44(`1796895295-2613`)로 게시했습니다. 원인, 고친 것, 독립 검토(워크플로 `land-review`)와 그 뒤의 고침, 측정, 뷰어 확인은 `REVIEW.md`의 "판 44" 절에 있습니다.

### 바뀐 것

- `nav.py`: 공통 스크립트의 착지(`land()`)를 `landOn()`으로 바꿨습니다. `#앵커`로 열린 페이지는 착지가 끝날 때까지 부드러운 스크롤을 끄고, 스크롤이 멈출 때마다 절의 자리를 다시 봅니다. 프레임마다 입력 없는 이동도 가립니다. 페이지가 움직였는데 절의 위치와 문서 높이와 창 크기가 그대로이고 절이 제자리에 있지 않으면, 독자나 스크립트의 이동(찾기, 보조 기술)으로 보고 착지를 끝냅니다. 뒤로 가기, 앞으로 가기, 새로 고침에서는 착지하지 않습니다. 판 41의 따라가기(같은 페이지 안의 목차 링크)는 그대로입니다. ruff의 E501(긴 줄)은 156개에서 150개가 되었습니다.
- `R/day2/page`, `R/ch4/page`~`R/ch13/page`, `R/team/page`의 `page.js`: 독자가 휠, 터치, 포인터, 마우스, 키를 쓴 뒤나 주소가 다른 곳을 가리키게 된 뒤에는 페이지가 스스로 주소의 절로 뛰지 않습니다(`again()`, 팀 페이지는 카드를 연 뒤의 이동). 열두 페이지를 다시 빌드했고, 바뀐 것은 페이지에 들어간 이 스크립트뿐입니다. 단위 시험이 모두 통과했습니다. 각 장의 `STATE.md`에 절 "사이트 판 44"를 더했습니다.
- `measure_land.js`(새 파일): 다른 페이지의 링크를 누르거나 `#앵커`를 단 주소를 새로 열고 선 자리를 재는 headless Edge 스크립트입니다. 머리 주석에 쓰는 법이 있고, 포트는 10400~10499입니다. 페이지 키(`ch5`)도 받고, 페이지를 다 받은 뒤에 잽니다. 끝 줄은 `landings <n>, misses <m>, missing <k>`이고, 어긋나거나 찾지 못한 링크가 있으면 종료 코드가 1입니다.
- `README.md`: 측정 스크립트 두 개의 줄과 절 "절로 가는 링크의 착지".
- `out/`: `SP/decks/decks_site.py`와 `build_site.py`(키 없이)를 다시 돌렸습니다. 판 43과 견주면 바뀐 파일 70개(주 페이지, 페이지 32개, 슬라이드 보기 37개)이고, 새 파일과 없어진 파일은 없습니다. 57개는 착지 코드 덩어리만 다릅니다. 장 페이지 10개(4~13장)와 팀 페이지는 `page.js`의 고침이 더 있습니다. `hbkb`는 `SP/hbkb/page/content/lines.json`과 `all.html`의 고침(한 줄 요약에 보이던 마크다운 백틱)이, `day2`는 `page.js`의 고침과, `R/day2/page`를 다시 빌드해 들어온 실습 문자열 "흔들림 커짐(hω ≥ 2)"이 더 있습니다.

### 게시

- `get_artifact`: 살아 있는 판이 `1796882440-d1d2`(판 43)인 것을 확인했습니다.
- `list_files`: 게시 전 412개가 판 43의 사본과 모두 같고, `out/`과 다른 70개가 게시 목록과 같았습니다.
- `publish_files` 한 번(18:34), `base_version` `1796882440-d1d2`, 파일 70개(17,863,244바이트). `title`, `icon`, `contract`, `mode`는 주지 않았습니다. 결과는 판 44, `1796895295-2613`, 파일 412개입니다.
- 게시 뒤: `list_files`의 sha256 412개가 모두 `out/`과 같습니다. `read_file`로 `hbkb/index.html`, `ch5/index.html`, `index.html`을 받아 `out/`과 바이트까지 같은 것을 보았습니다. `R/published.json`의 `site_version` 32개를 "44 (1796895295-2613)"로 적었습니다.
- 뷰어 확인(18:36~18:38): 5장 상자의 끝 줄이 `hbkb`의 5장 읽기 지도 제목에 두 번 다 섰고, 뒤로 가기는 읽던 자리로 돌아왔습니다(`REVIEW.md`의 "판 44").

### 다음 단계가 알아야 할 것

- `out/`은 판 44와 같습니다.
- 위 판 43 절의 남은 일 가운데 3장 `day2`의 옛 실습 문자열과 `hbkb`의 백틱은 판 44에서 풀렸습니다. 수업 색인 목록의 `hbkb`와 새 PDF 셋은 실행 dwa의 단계 dwa:kit이 넣습니다(2026-12-10에 그 지시문에 더함).
- 13장만 남은 것: 3차원 보기의 모듈 스크립트가 DOMContentLoaded를 늦추는 동안 독자가 스크롤하면, 문서 읽기가 끝날 때 브라우저가 주소의 절로 한 번 더 갑니다. 고치려면 `fig3d/`의 키트를 바꿔야 합니다(`REVIEW.md`의 "판 44", 남은 것).
- 실행 dwa가 다음 판으로 게시합니다(`workflow/AUTO_RESUME.md`의 "The run dwa").

## dwa의 site:join (2026-12-10, 게시 전): 페이지 dwa, 14장 교안 셋, 수업일 12/9, 14장

학습자가 Hermes를 거쳐 2026-12-10에 청한 교안 81쪽(14.5 DWA)의 풀이 페이지를, 실행 `dwa`(`workflow/dwa.js`)의 단계 site:join이 사이트에 넣고 로컬에서 검사했습니다. **`out/`은 이제 게시된 판 44보다 앞서 있습니다.** 게시는 다음 단계 site:publish가 합니다. 교안 셋(`navi`, `navi2`, `navi3`), 수업일 2026-12-09, 14장은 앞 단계 dwa:kit이 교안 키트와 수업 색인에 넣었고(`SP/decks/STATE.md`의 "dwa:kit"), 이 단계는 페이지 `dwa`와 그 연결을 더하고 사이트를 다시 만들었습니다. 페이지의 상태는 `SP/dwa/STATE.md`에 있습니다.

### 바꾼 것

- `pages.json`: 페이지 `dwa`(제목 "동적 창(DWA) 그림 풀이", 짧은 이름 "14.5절 동적 창(DWA)", 묶음 장별 자습의 `ch13` 바로 뒤, 원본 `dwa/dwa.html`, 사이트 경로 `dwa/index.html`, 따로 서는 artifact 없이 `url`은 `<색인 주소>#dwa`)를 더했습니다. 원본은 문서 한 벌이라 `split_document()`가 나눕니다. `depth`처럼 `site_css`와 `site_note` 없이 원본 그대로 들어갑니다.
- `anchors.json`: `anchors.py`를 다시 돌려 `dwa`의 앵커 11개가 더해졌습니다. 다른 페이지는 그대로입니다.
- `links.json`: 함께 보기 10개를 더했습니다(306개). 13장에서 `dwa`로 넷(`s16-2` 반응형과 숙고형, `s18-3` 전역 계획과 지역 계획, `s19-3` 감속 거리 v²/(2a)에서 4절의 멈춤 거리로, `s20-8` 13장 정리의 "다음은 5일차"), `dwa`에서 나가는 여섯(`glance`에서 13장 A*, `window`에서 8장 5차시 차동 구동의 식, `rollout`에서 11장 11.2 더 깊이의 원호 식, `discard`에서 13장 13.1 부풀리기와 13.5 사다리꼴, `loop`에서 12장 12.5 이산 시간). 두 절을 노트와 페이지에서 읽고 골랐습니다.
- 바깥 참고 상자: `dwa`의 절 셋에 상자 하나씩(`glance`에 DWB Controller Basics and Tuning, `score`에 DWB Critics and Scoring, `loop`에 Nav2 Controller Frequency and Timing). 세 KB 글과 읽기 지도의 넷째 글(Nav2 Controller Selection Guide)을 `SP/hbkb/web/text`의 사본으로 끝까지 읽고, 까닭은 우리 말로 썼습니다. 데이터는 생성기에 넣었습니다: `SP/hbkb/tools/build_links.py`(`LINKS` 셋, `CHAPTERS`의 `dwa` 읽을 차례 넷, `PAGE_ORDER`, `ABOUT`과 `links.md`의 한 줄), `SP/hbkb/work/our_sections.tsv`(`dwa`의 절 10줄). 같은 `made`(`2026-12-10T13:47+09:00`)로 돌려 `links.json`과 `links.md`를 다시 썼고, 고치기 전의 스크립트가 지금 파일을 바이트까지 다시 만드는 것을 먼저 확인했습니다. 그래서 `SP/hbkb/page`의 `build.py`로 `hbkb` 페이지를 다시 만들었습니다(읽기 지도에 "14.5절 동적 창(DWA)", 앵커 `m-dwa`). 상자 끝 줄이 그 앵커로 갑니다. 링크 100개, 상자 59개, 페이지 13개입니다.
- `check_site.js`: `ACTIONS`에 `dwa`(위젯 다섯의 막대 하나씩과 그 위젯의 상태 줄, 굴려 보기 위젯은 시간 막대가 바꾸는 읽기 표)를 더했습니다.
- `README.md`: 페이지 목록, 슬라이드 보기 마흔 개, 원본 그대로 넣는 페이지에 `dwa`, 바깥 참고 상자의 수, KB 링크를 더하는 법(생성기 `tools/build_links.py`를 고친 뒤 다시 돌림)을 고쳤습니다.
- 수업 색인(`R/course-index/gen_data.py`): 14장의 자습 칸에 `dwa`, `STUDY_PAGES`와 `PAGE_NOTES`에 `dwa`, `STUDY_SECTIONS`에 세 교안의 23차시를 `("dwa", None)`(절 없이 페이지로, 링크 글은 페이지 제목)으로 넣었습니다. 그래서 날짜별의 12/9 오전 칸에 "자습 23"이, 교안별 표의 23차시 자습 칸에 "DWA 그림 풀이"가, 장별의 14장 자습에 페이지가 나옵니다. 슬라이드 보기 `navi`, `navi2`, `navi3`의 차시별로 가기의 23차시에도 "자습: 동적 창(DWA) 그림 풀이"가 붙습니다. `R/published.json`에는 아직 `dwa`가 없어서(게시할 때 적습니다), `load_pages()`가 `published.json`에 없는 사이트 합류 페이지의 주소와 빌드 파일을 `pages.json`에서 읽게 했습니다. 머리의 "자습 세트" 목록에는 `depth`처럼 넣지 않았습니다. 14장의 장 자습 세트는 없습니다.
- 페이지 원본(`SP/dwa`, 결함 고침): 학습자의 말(12/9 오전은 `navi2`를 처음부터 끝까지, `navi3`은 그 개정증보판)을 페이지가 말하지 않아서 1절 "교안 81쪽의 글" 상자에 한 문단을 더했습니다. 12/9 수업의 보충판(105쪽), 이 페이지의 쪽 번호는 개정증보판(148쪽)의 것, 개정증보판 1~98쪽은 보충판 105쪽을 차례대로 다듬은 것, 81쪽은 보충판 88쪽과 글이 거의 같고 보충판은 "볼 곳 읽기"라고 쓰며 ①~⑥ 번호가 없다는 것, 보충판 88쪽 보기 링크입니다(두 쪽의 글을 견주어 확인). 꼬리의 근거 줄에는 78~98쪽이 보충판 84~105쪽과 같은 내용이라고 더했습니다(dwa:kit의 쪽 대응). `build.py`는 `../decks/navi2/index.html#p<n>` 링크를 1~105쪽 안에서 받습니다(`TAUGHT_PAGES`).
- `out/`: `SP/decks/decks_site.py`(보기 40개)와 `build_site.py`(키 없이, 모든 페이지)를 다시 돌렸습니다. 막대와 페이지 표가 모든 페이지에 `dwa`를 싣기 때문입니다.

### 게시할 파일 (판 44와 견줌)

76개, 20,800,225바이트. 새 파일 4개(`dwa/index.html`, `decks/navi/index.html`, `decks/navi2/index.html`, `decks/navi3/index.html`)와 바뀐 파일 72개(주 페이지 `index.html`, 페이지 32개, `site.json`, 슬라이드 보기 37개, `decks/search.json`)입니다. 한 번에 보낼 수 있는 256개, 64 MiB 안입니다. 목록은 임시 폴더 `site-join/publish_paths.txt`에 있습니다. 막대만 바뀐 페이지는 막대의 `dwa` 항목, `BUILT_JOINED`의 `"dwa"`, `PAGES`의 `dwa` 항목 셋만 다릅니다(`wiki`로 확인). `ch13`은 함께 보기 상자 넷이 더 있고, 주 페이지는 dwa:kit의 고침(마지막 수업일 12/9, 교안 40개, 14장)과 이 단계의 고침(12/9의 자습 23, 23차시의 자습 칸, 14장 자습, 페이지 목록의 `dwa`)이 있습니다.

### 검사

- `anchors.py`, `see_also.py`(OK: 306 links), `kb_refs.py`(OK: 100 links in 59 boxes on 13 pages), `SP/hbkb/page`의 `build.py`(OK, 528,554 bytes)와 `test_page.py`(ALL CHECKS PASSED), `test_site.py`(67,585 checks, ALL CHECKS PASSED), `SP/decks/test_decks.py`(31,541 checks, ALL CHECKS PASSED). 수업 색인의 `gen_data.py`와 `build.py` OK. ruff는 `gen_data.py`에서 HEAD와 같은 세 가지만 냅니다.
- `SP/dwa`: `build.py` OK(244,085 bytes), `node test_dwa.js` ALL CHECKS PASSED(810개), `check/mutate_build.py . <임시 폴더>` 14줄 ok.
- `check_site.js <임시 폴더> dwa ch13 --decks=navi3 --strips=sample`: 이 단계는 debugging port를 10100~10299에서 잡는 임시 사본(`HERE`와 port 줄, 실패와 따라간 링크를 바로 찍는 줄만 다름)으로 돌렸습니다. 셋째 실행(20:43~20:52쯤)이 ALL CHECKS PASSED입니다. 사이트 안 링크 87개, 새 탭 링크 2개, 슬라이드 줄 20개, 축소판 340개, 픽셀 비교 60번, 실험실 슬라이드 링크 596개, 슬라이드 링크 따라가기 16번. 앞의 두 실행에서 본 것: (1) `ACTIONS`의 굴려 보기 막대 `rol-t`는 그 위젯의 상태 줄을 바꾸지 않습니다(상태 줄은 후보만 말하고, 시간은 읽기 표가 보여 줍니다). 그래서 `.readout`을 보게 고쳤습니다. (2) 둘째 실행에서 `dwa#discard`의 `ch13#s19-3` 링크 하나가 `trainer`를 열었습니다. 같은 클릭을 임시 스크립트로 세 번씩 되풀이하면 모두 `ch13#s19-3`에 닿고, 셋째 실행도 통과해서 검사 환경의 일로 봅니다. (3) 첫 실행은 링크 따라가기 중에 멈췄습니다. 그때 이 PC에는 `msedge.exe`가 600개쯤(4.9 GB) 떠 있었고 bash가 메모리 부족(Win32 error 1455)으로 fork에 실패했습니다. 대부분 이 단계가 띄우지 않은 headless Edge(debugging port 9779, 9790, 9813, 9820, 10351~10489, 10551~10605 등)라 그대로 두었습니다.
- 화면(임시 스크립트, 1280 px와 400 px, 밝게와 어둡게): 막대의 장별 자습에 "14.5절 동적 창(DWA) 그림 풀이", 주 페이지의 12/9 오전 칸 "자습 23", 장별의 14장 "자습 동적 창(DWA) 그림 풀이", `dwa`의 머리, 1절의 새 문단, 함께 보기와 바깥 참고 상자, 슬라이드 보기 `navi3`의 `#p81`(글이 화면 위에 놓임). 가로 스크롤과 콘솔 오류가 없습니다.
- `SP/dwa/check/drive.js`로 사이트 사본 `out/dwa/index.html`을 SwiftShader에서: `controls.js` 75개 모두 통과(목차 링크의 착지 포함), `look.js` 21개 통과 4개 실패. 3D 그림은 네 화면 모두 그려집니다(three 182, React 19.3.1). 실패 넷은 "12 px보다 작은 글자 없음"이 사이트 막대의 11 px 표지("지금 페이지", "새 탭")를 잡은 것입니다. 막대는 모든 사이트 페이지에 같으니 페이지의 결함은 아닙니다.

### 다음 단계가 알아야 할 것

- 게시할 파일은 위의 76개입니다. `R/published.json`에 `dwa`의 기록(사이트 경로 `dwa/index.html`, 원본 `SP/dwa/dwa.html`)을 게시와 함께 적어 주십시오. 그러면 수업 색인의 `load_pages()` 보충 경로는 쓰이지 않습니다.
- 이 단계는 쓰기 범위 밖의 파일도 바꿨습니다. KB 링크의 데이터가 생성기의 출력이라서, `SP/hbkb/tools/build_links.py`와 `SP/hbkb/work/our_sections.tsv`를 고치고 `links.json`, `links.md`, `SP/hbkb/out/hbkb.html`을 다시 만들었습니다.
- `hbkb` 페이지의 머리글은 이제 `dwa`까지 "장 페이지 13개"로 셉니다. `dwa`는 한 절의 풀이라서 그 말을 다듬을 여지가 있습니다.
- `dwa`의 9절 "더 읽을 거리"에 있는 DWB 글 둘이 1절과 5절의 바깥 참고 상자에도 나옵니다. 일부러 겹치게 두었습니다.
- `check_site.js`는 port를 9800~9949에서 잡습니다. 이 PC에 남은 headless Edge가 그 범위(9813, 9820)도 쓰고 있으니, 돌리기 전에 정리하거나 다른 범위를 쓰는 편이 안전합니다.

## 판 45 (2026-12-10 21:06, dwa의 site:publish): 페이지 dwa, 14장 교안 셋, 수업일 12/9 게시

위 절 "dwa의 site:join"이 로컬에서 넣은 것을 판 45(`1796904411-4885`)로 게시했습니다. 게시 전에 바뀐 것을 모두 읽었습니다.

### 게시 전에 읽은 것

- 판 44의 커밋 `7434cdf`과 견주면 `out/`에서 바뀐 파일 72개와 새 파일 4개입니다. site:join의 목록(`site-join/publish_paths.txt`, 76개)과 같습니다.
- 막대 변경: `wiki`의 차이를 다 읽었습니다. 막대의 `dwa` 항목(`ch13` 뒤), `BUILT_JOINED`의 `"dwa"`, `PAGES`의 `dwa` 항목 셋입니다. 스크립트로 차이 조각의 모양을 견주어, 페이지 30개와 옛 슬라이드 보기 37개가 이 셋만 다른 것을 보았습니다(보기는 상대 경로 `../../dwa`).
- 나머지는 조각마다 읽었습니다. `ch13`: 막대와 함께 보기 상자 넷(`dwa`로). `hbkb`: 막대, 읽기 지도 `m-dwa`(상자 셋, 읽을 차례 넷), 수(링크 97에서 100, 상자 56에서 59, 페이지 12에서 13). 주 페이지: 조각 28개(마지막 수업일 12/9 5일차 21~23차시, 페이지 목록의 `dwa`, 교안 40개 2,667쪽 가운데 글만 옮긴 것 14개, 교안 카드와 표의 `navi2`, `navi3`, `navi`, 12/9 날 카드의 "자습 23", 교안별 30개, 14장 줄의 자습 `dwa`, 그 밖의 자료의 `hbkb`, 마지막 갱신 2026-12-10). `site.json`: `"dwa"`.
- `decks/search.json`: 옛 교안 37개는 그대로이고, `path2` 뒤에 `navi2`(105쪽), `navi3`(148쪽), `navi`(66쪽)가 들어갔습니다. 빈 쪽이 없고, 319쪽 모두 보기의 쪽 글과 같습니다.
- 새 보기 셋: 머리(사실 줄, 메모, 차시별로 가기의 23차시 자습 링크)를 `path2`와 견주었고, `navi` 66쪽, `navi3` 148쪽, `navi3`의 어느 쪽과도 같지 않은 `navi2`의 48쪽의 글을 모두 읽었습니다. 전자 우편 주소, 초대 링크, 사람 이름은 없고, 사진의 CC 출처와 회사 이름만 있습니다.
- 새 페이지 `dwa`(296,763바이트): 원본 `SP/dwa/dwa.html`에 키트의 머리 CSS, 막대, 함께 보기 다섯, 바깥 참고 상자 셋, `depth`와 같은 꼬리 스크립트를 더한 것입니다. 보이는 글 전체(머리, 1~9절, 꼬리), 데이터 JSON(숫자만, 글의 수와 맞음), 페이지 스크립트 915줄, 3D 모듈 `score3d` 350줄을 다 읽었고 CSS는 훑었습니다. 바깥으로 나가는 요청은 고정 판의 jsdelivr(React 19.3.1, @react-three/fiber 9.8.2, three 0.182.0; 다른 판은 import map이 이 판으로 돌림), cdnjs의 MathJax 3.2.2, Google Fonts뿐입니다. 저장소, `eval`, `innerHTML`은 쓰지 않습니다. 줄표, 느낌표, 금지한 문형, 채팅 서비스와 모델 이름, ArUco와 AprilTag가 없습니다.
- `test_site.py`: 67,585개, ALL CHECKS PASSED. `SP/dwa/test_dwa.js`: 810개 통과, ALL CHECKS PASSED.

### 게시

- `get_artifact`: 살아 있는 판이 `1796895295-2613`(판 44)인 것을 확인했습니다. read는 owner이고, 조직 밖 사람이 초대되어 있다고 알려 줍니다(학습자는 2026-12-10에 그들이 학습 자료를 보아도 된다고 했습니다).
- `list_files`: 게시 전 412개 가운데 340개가 `out/`과 sha256이 같고, 다른 72개가 게시 목록의 바뀐 파일과 같았습니다.
- `publish_files` 한 번(21:06), `base_version` `1796895295-2613`, 파일 76개(바뀐 72개, 새 4개, 20,800,225바이트). `title`, `icon`, `contract`, `mode`는 주지 않았습니다. 결과는 판 45, `1796904411-4885`, 파일 416개입니다.
- 게시 뒤: `read_file`로 `dwa/index.html`, `decks/navi3/index.html`, `index.html`을 받아 `out/`과 바이트까지 같은 것을 보았습니다. `list_files`의 sha256 416개가 모두 `out/`과 같습니다.
- `R/published.json`: `site_version` 32개를 "45 (1796904411-4885)"로 적고, 항목 `dwa`(사이트 경로 `dwa/index.html`, 원본 `SP/dwa/dwa.html`)를 `ch13` 뒤에 더했습니다. 수업 색인의 `load_pages()`는 이제 이 기록에서 `dwa`를 읽고, 돌려주는 페이지가 지금 `R/course-index/data.json`의 것과 같습니다(다시 빌드할 것은 없습니다). 색인 항목의 `site_checked`에 판 44와 45를 더했습니다.

### 다음 단계가 알아야 할 것

- `out/`은 판 45와 같습니다.
- (풀림, 2026-12-10 21:10~21:19 메인 세션) `list_files`의 sha256 416개를 `out/`과 다시 견주어 모두 같은 것을 보았습니다. 실제 보기 창에서 막대의 새 항목, `dwa`의 위젯과 3D 그림, 주 페이지의 12/9와 14장, 보기 `navi3`의 `#p81`, `dwa`에서 13장으로 가는 함께 보기와 뒤로 가기를 확인했습니다(`REVIEW.md`의 "판 45"). `navi2`의 `#p88`과 `hbkb#m-dwa`는 보지 않았습니다.
- site:join 절의 남은 일(`hbkb` 머리글의 "장 페이지 13개", 9절과 상자의 DWB 글 겹침, `check_site.js`의 포트 범위와 남은 headless Edge)은 그대로입니다.
- `trainer`의 기록은 `guide/published.json`에 있어 고치지 않았습니다.

## codex-1214의 codex:merge (2026-12-14~15, 게시 전): Codex의 1장과 2장, 용어집, 3D 실습, 코드 편집기, 막대의 이전과 위로와 다음

실행 `codex-1214`(`workflow/codex-1214.js`)의 단계 codex:merge가 Codex의 커밋 `e0f6159`(origin/main의 `1fee2fc`)를 이 브랜치와 합치고 사이트를 다시 만들었습니다. **`out/`은 이제 게시된 판 45보다 앞서 있습니다.** 게시는 이 실행의 뒤 단계가 합니다. 충돌과 해결, 시험의 자세한 기록은 `SP/codex/MERGE.md`에 있습니다.

### 바뀐 것

- `pages.json`: 페이지 셋이 들어왔습니다. `ch1`(1장 로봇과 피드백 제어)과 `ch2`(2장 좌표계와 회전)는 묶음 장별 자습의 맨 앞, `glossary`(로봇공학 용어집)는 묶음 참고 자료의 맨 앞입니다. 원본은 `R/intro/ch1.html`, `ch2.html`(보조 파일 `study.css`)과 `R/glossary/glossary.html`이고, 따로 서는 artifact가 없어 `url`은 `<색인 주소>#<key>`입니다. `linalg`의 한 줄 설명은 Codex의 문장으로 바뀌었습니다.
- `pages.json`의 순서가 이제 읽는 순서입니다. 막대의 이전과 다음 단추가 이 순서를 따르므로 같은 묶음의 페이지는 붙여 둡니다. 2026-12-14의 병합 결과에서는 `glossary`가 `ch7`과 `ch8` 사이에 끼어 있었고, 2026-12-15에 옮겼습니다.
- `nav.py`: 막대에 이전, 위로, 다음 단추(`_page_controls()`)와 맨 위로 단추(`.snav-top`)가 생겼습니다. 페이지의 위로는 주 페이지의 `#site-pages`, 슬라이드 보기의 위로는 주 페이지의 `#deck-<id>`이고, 보기의 이전과 다음은 수업 색인의 교안 순서입니다. 400 px에서는 막대가 세 줄이 됩니다(사이트 이름과 목록 단추, 지금 페이지, 세 단추). 축소판 그림이 없을 때 그 자리에 쪽 제목을 두는 처리와 단원 링크(`a.snav-anchor`)의 스타일도 들어왔습니다. 착지 코드(판 41, 판 44)는 그대로입니다.
- `anchors.py`, `build_site.py`: id가 있는 단원의 제목 뒤에 그 단원으로 가는 `#` 링크가 붙습니다(`link_units()`, 모든 페이지). 코드 블록이 있는 페이지 16개(`ch1`, `ch2`, `day2`, `ch4`~`ch13`, `team`, `materials`, `wiki`)에 `editor.js`가 걸립니다. `publish_files.json`의 `from`은 `site/`에서 본 상대 경로(`out/...`)가 되었습니다.
- `SP/decks/decks_site.py`: 교안 12개의 118쪽에 3D 실습(`decks/figures.js`), 교안 13개의 239쪽에 코드 예제와 편집기(`editor.js`), 쪽마다 제 쪽으로 가는 링크, 보기 머리의 실습 목록이 들어왔습니다. 슬라이드 줄의 축소판 가운데 3D 실습이 있는 쪽에는 3D 표지가 붙습니다. 표지는 그림 아래, 쪽 번호 줄의 오른쪽 끝에 있습니다. Codex는 그림 위에 겹쳐 그렸는데, 그러면 `check_site.js`의 화소 비교가 실패해서(4장 mujoco 17쪽이 어두운 화면에서 11.25, 한계 10) 2026-12-15에 옮겼습니다.
- `test_site.py`: Codex의 검사(세 단추, 맨 위로 단추, `publish_files.json`의 원본, 주 페이지의 1장과 2장 링크, 단원 링크)에 둘을 더했습니다. `pages.json`에서 묶음이 흩어지지 않았는지, 모든 막대의 이전과 다음이 목록의 이웃이고 위로가 주 페이지인지 봅니다. 84,244개입니다.
- `README.md`: Codex가 쓴 절 아래에 병합 뒤의 규칙 다섯, 파일 표의 `nav.py`와 `anchors.py`, 페이지 목록(`ch1`, `ch2`, `glossary`), 게시하는 법의 `from`을 적었습니다.
- `out/`: 묶음 파일 둘은 `SP/decks/interactive`에서 `npm ci`, `npm run build`로 만들었습니다(`decks/figures.js` 1,224,705바이트, `editor.js` 699,461바이트, 돌릴 때마다 같은 바이트). 그 뒤 수업 색인, `decks_site.py`, 3장 빌드 둘, `anchors.py`, `see_also.py`, `build_site.py`(모든 페이지)를 돌렸습니다.

### 게시할 파일 (판 45와 견줌, 2026-12-15 11:23의 `out/`)

82개, 21,881,455바이트입니다. 새 파일 7개(`ch1/index.html`, `ch1/study.css`, `ch2/index.html`, `ch2/study.css`, `glossary/index.html`, `decks/figures.js`, `editor.js`)와 바뀐 파일 75개(주 페이지 `index.html`, 페이지 33개, `site.json`, 슬라이드 보기 40개)입니다. `decks/search.json`과 그림 파일은 그대로입니다. 게시하면 파일은 423개가 됩니다. 이 실행의 뒤 단계가 `out/`을 더 바꾸면 이 목록도 바뀝니다.

### 검사

- `test_site.py` 84,244개 ALL CHECKS PASSED. `SP/decks/test_decks.py`는 새 PDF가 없는 교안 폴더 사본을 `ROBOTICS_DOCS`로 주면 37,294개 ALL CHECKS PASSED이고, 그대로 돌리면 한 개 실패입니다(아래).
- `check_site.js <임시 폴더> ch1 ch2 glossary day2 ch4 ch13 --decks=basics1,urdf,ros2 --strips=sample`(2026-12-15 10:21~10:45): ALL CHECKS PASSED. 사이트 안 링크 276개, 새 탭 링크 6개, 슬라이드 줄 84개, 축소판 1,052개, 화소 비교 252번, 실험실 파일 링크 268개. 가장 나쁜 축소판은 5.66입니다. 마지막 빌드는 주 페이지와 `glossary`, 보기 `ros2`로 한 번 더 돌렸습니다(11:23~11:27, ALL CHECKS PASSED).
- `measure_toc.js`: 4장과 13장의 목차 링크 40번, Codex의 세 페이지의 차시 줄과 단원 `#` 링크 48번(`--sel='nav:not(.snav) a[href^="#"], a.snav-anchor'`), 어긋남 없음. `measure_land.js`: 일곱 링크(주 페이지에서 `ch1#s2`, `glossary`에서 `ch2#s5`, `ch1`에서 `glossary#dof`, `ch5`에서 `hbkb#m-ch5`, `ch1`의 위로 단추, 보기 `basics1`의 위로 단추, `ch13#s18` 바로 열기) 28번, 어긋남 없음.
- 이 단계가 쓴 검사 둘(`SP/codex/check/fig_editor_check.js`, `merge_extra_check.js`, SwiftShader, 포트 11000~11099): 보기의 3D 실습과 편집기 54개 통과, 두 쪽이 만나는 자리 83개 통과. 뒤의 것은 8장, 13장, 팀프로젝트 페이지의 편집기와, 맨 위로 단추가 착지 코드와 따라가기를 이기는지(절에 선 뒤, 그리고 목차를 누른 직후)를 봅니다.

### 다음 단계가 알아야 할 것

- `out/`은 판 45보다 앞서 있습니다. 게시 전에 새 페이지 셋을 끝까지 읽어야 합니다. 묶음 파일 둘은 npm 패키지를 묶어 줄인 JavaScript입니다. 원본은 `SP/decks/interactive`의 여덟 파일(1,417줄)과 `package.json`, 잠금 파일입니다.
- 교안 폴더에 표에 없는 PDF가 12개 있어 `gen_data.py`와 `gen_decks.py`가 멈추고 `test_decks.py`가 한 개 실패합니다. SLAM 둘은 이 실행의 kit:slam12가 넣습니다. 2026-12-15 10:01과 10:51에 들어온 열 개(`학습과현장-1일차.pdf`, `학습과현장-1일차_추가 자료.pdf`, `학습과현장-2일차.pdf`~`5일차.pdf`, `현장으로-1일차.pdf`~`4일차.pdf`)는 어느 단계도 넣지 않습니다. 이 단계는 임시 도구가 메모리에서만 폴더 검사에서 빼고 수업 색인을 만들었습니다.
- `R/course-index/data.json`의 장별 영문 코드 칸은 `R/en`에 그 폴더가 있는지를 봅니다. 이 실행의 다른 단계가 13장과 14장의 영문 코드를 쓰므로, 그 단계들이 끝난 뒤에 수업 색인을 다시 만들어야 합니다.
- 슬라이드 줄의 축소판 그림 위에는 아무것도 겹치지 마십시오. `check_site.js`의 화소 비교가 그 그림을 봅니다.
- 편집기는 Codex가 본 적 없는 8~13장과 팀프로젝트의 조각 코드에도 붙습니다. 출력 블록(`.snip [data-lang=text]`)은 건너뜁니다.
- 그림이 있는 보기는 콘솔에 경고 한 줄(`THREE.Clock`은 곧 없어진다는 말, three 0.187.0)을 냅니다. 오류는 아닙니다. 이 실행의 그림 검토 단계가 정합니다.
- 실제 보기 창에서 볼 것이 남았습니다. 세 단추와 맨 위로 단추, 3D 실습(WebGL), 편집기의 복사(틀이 클립보드를 막으면 편집기가 직접 복사하라고 말합니다), 단원 `#` 링크입니다. 보기 창은 주소의 `#이름`만 페이지에 넘기므로, 단원 링크를 복사한 주소가 남에게 쓸모 있는지는 거기서 확인해야 합니다.
- `SP/guide/check_robotics.py`는 12줄로 실패합니다(1장과 2장의 자습 링크, 자습 페이지 메모, 영문 코드 폴더가 새로 더해짐). 사다리를 다시 낼 때 `gen_robotics.py`와 함께 고칩니다.

## codex-1214의 site:preview (2026-12-15, 2026-12-22, 게시 전): 링크와 그림의 미리 보기

실행 `codex-1214`의 단계 site:preview가 사이트의 모든 페이지와 슬라이드 보기에 미리 보기(preview)를 넣었습니다. 링크나 그림 위에 포인터를 잠시 두면 대상의 제목과 첫 문장, 슬라이드, 큰 그림이 작은 상자로 뜹니다. 모듈과 데이터는 2026-12-15에 PC에서 만들었습니다. 사용 한도에 걸려 멈춘 뒤 2026-12-22에 클라우드에서 고치고 검사를 마쳤습니다. 무엇을 보이고 어떻게 끄는지는 `README.md`의 "미리 보기" 절에 있습니다. 게시는 이 실행의 뒤 단계가 합니다.

### 바뀐 것

- 새 파일: `preview.py`(시작 코드, 낱말, 데이터), `preview.js`(브라우저에서 도는 모듈), `test_preview.js`.
- `nav.py`: 사이트 안의 페이지와 슬라이드 보기의 공통 스크립트 끝에 시작 코드(2.8KB)를 붙입니다. 착지와 따라가기 코드(판 41, 판 44)는 그대로입니다. 사다리(`guide`)에는 붙지 않습니다.
- `build_site.py`: 페이지를 다 만든 뒤 `preview.write_site()`로 `out/preview.js`(34KB), `out/outside.json`(바깥 주소 387곳), 페이지마다 `preview.json`(모두 앵커 1,871개, 그림 84개)을 씁니다.
- `SP/decks/decks_site.py`: `out/decks/preview.json`과 `out/decks/preview-A.json`~`preview-K.json`(슬라이드 2,760쪽의 첫 줄)을 쓰고 게시 묶음에 넣습니다. 2026-12-22에 `batch_files()`가 교안 그림이 없는 기계에서도 돌게 고쳤습니다. 그 기계에 없는 그림은 묶음에서 빠집니다.
- `test_site.py`: 검사 12. 2026-12-22에 글을 뽑는 규칙의 작은 보기(`check_preview_rules()`)와 잘린 수식 검사를 더했습니다.
- `SP/decks/interactive`는 바꾸지 않았습니다. Codex의 React 코드와 `fig3d.js`에는 링크도, `img`도, 스스로 띄우는 상자도 없습니다. 모듈은 문서 전체의 사건을 듣습니다. 그래서 React가 나중에 그린 링크에도 미리 보기가 뜹니다(시험함).

### 정한 것과 까닭

- Floating UI는 `core`와 `dom`의 UMD 파일(1.8.0, 모두 23KB)을 씁니다. 사이트의 페이지는 대부분 React를 쓰지 않으므로 `@floating-ui/react`는 쓰지 않았습니다.
- 데이터에는 링크가 걸린 앵커만 담습니다. 데이터는 파일 50개, 1.4MB이고, 한 번에 받는 파일은 109KB까지입니다. 포인터나 키보드 초점이 링크에 오기 전에는 모듈도 데이터도 받지 않습니다.
- 찾기 결과(주 페이지, 슬라이드 보기)에는 미리 보기를 두었습니다. 목차와 차시 목록에는 두지 않았습니다. 슬라이드 보기의 차시 목록에 있는 "자습" 링크는 다른 페이지로 가므로 뜹니다. 다만 그 링크 글이 절의 제목과 같으면 뜨지 않습니다.
- 바깥 주소의 제목과 요약은 이미 가진 기록에서만 가져옵니다. 새로 지어 쓴 글은 없습니다.

### 2026-12-22에 찾아 고친 것

- 데이터를 받는 동안 포인터가 떠나면, 떠난 링크의 미리 보기가 늦게 떴습니다. 이제 떠나면 취소합니다.
- Tab으로 먼 링크에 가면 페이지가 스크롤됩니다. 그때 멈춰 있는 포인터의 사건이 초점의 미리 보기를 껐습니다(여섯 번 가운데 세 번). 이제 포인터가 정말 움직인 때만 셉니다.
- 위쪽의 3차원 그림이 커지면 브라우저가 자리를 지키려고 스크롤합니다. 링크는 제자리인데 미리 보기가 사라졌습니다. 이제 링크가 옮겨 간 때만 끝냅니다.
- 고친 글이 있는 교안의 24쪽(`est`, `path2`)에서 여러 줄로 적은 수식이 잘려 `\[`만 보였습니다. 이제 수식을 통째로 보입니다.
- 위 첨자를 모두 각주 표시로 보고 빼서 `symbols`와 `detgrad`의 식이 달라졌습니다(e^(zᵢ)/Z가 e/Z로). 이제 위 첨자와 아래 첨자를 글자로 옮깁니다.
- 목록 항목과 칸의 글이 붙어 읽혔고, 빈칸의 "없음", 코드 블록의 이름표, 데모의 "불러오는 중" 글이 섞였습니다. 빼거나 가운뎃점으로 나눴습니다.
- 13장의 그림 쌍 12개로 가는 링크는 작은 그림만 보였습니다. 이제 그림이 더 크고 설명 글이 붙습니다.
- 400px 화면에서 오른쪽에 있는 링크의 상자가 좁고 길었습니다. 이제 창의 너비를 씁니다.
- `detgrad`, `symbols`, `ch7`의 자료 표와 시험 대비 개요의 원고 표에 있는 제목과 요약을 쓰지 않았습니다. 이제 씁니다(133곳이 더해져 387곳). "원고 1장" 같은 링크에 그 장의 제목이 보입니다.
- `README.md`가 슬라이드 줄의 축소판에는 미리 보기가 없다고 적었습니다. 축소판은 슬라이드로 가는 링크라서 전부터 떴습니다. 글을 고쳤습니다.

### 검사 (2026-12-22, Chromium 159, 창 1280px과 400px)

- `test_site.py`: 이 기계의 `out/`에서 94,187개, 교안 그림과 MuJoCo 파일을 둔 사본에서 97,375개 ALL CHECKS PASSED. `SP/decks/test_decks.py`: 같은 사본에서 42,695개 통과. `node test_preview.js`: 66개 통과.
- 페이지 데이터 전부: 앵커 1,871개의 제목과 글 12,345조각을 브라우저가 스스로 읽은 페이지와 견주었습니다. 틀린 것은 없습니다.
- 포인터로 하나씩: `index`, `ch13`, `ch5`, `team`, `hbkb`, 보기 `basics2`와 `path2`에서 728번(밝은 화면과 어두운 화면), 다른 페이지 스물과 보기 넷에서 700번(밝은 화면). 모두 창 안에 서고, 링크를 가리지 않고, 페이지의 크기와 초점을 바꾸지 않았습니다. 제목, 글, 축소판의 칸, 쪽 번호, 그림이 대상과 맞았습니다. 화면 사진은 모음 열한 장으로 읽었습니다.
- 창의 가장자리: 창 크기 여섯 가지에서 링크를 위, 가운데, 아래에 두고 576번. 창을 벗어나거나 링크를 가린 것은 없습니다.
- 움직임 46개: 150ms 지나가기, 300ms 쉬기, 떠나기, Esc, 휠, Tab과 Enter, 누르기, 뒤로 가기, 휴대폰과 터치 노트북의 길게 누르기, 동작 줄이기, 테마, Floating UI를 받지 못할 때, 나중에 생긴 링크, 바뀌는 찾기 결과. 모두 통과했습니다.
- 마구 움직이기: 다섯 페이지에서 무작위로 움직이고 135번 쉬었습니다. 둘이 함께 뜨거나 남은 적이 없습니다.
- 보기 창과 같은 조건: 출처와 프로세스가 다른 틀(iframe) 안에서 진짜 마우스 사건(Xvfb와 xdotool)으로 보았습니다. 뜨고, 틀을 벗어나면 사라집니다.
- 착지: `measure_land.js`의 사본 16번, `measure_toc.js`의 사본 20번, 어긋남 없음.
- `check_site.js`의 사본: 주 페이지, `ch5`, `ch11`, 보기 `basics1`, `urdf`, `path2`, `est`에서 ALL CHECKS PASSED. 이때 `decks/figures.js`와 `editor.js`는 지금의 원본으로 새로 묶은 것을 썼습니다. `out/`에 있는 예전 `figures.js`로는 이미 알려진 오류 하나가 납니다. site:join이 묶음을 다시 만들면 사라집니다.
- 공개 사본: `build_pages.py`가 OK로 끝나고, 그 사본의 네 페이지에서도 84번 모두 맞았습니다.

### 다음 단계가 알아야 할 것

- 공통 스크립트가 바뀌어서 모든 페이지와 보기를 다시 보내야 합니다. 새 파일은 51개입니다. `preview.js`, `outside.json`, `preview.json`과 `<페이지>/preview.json` 36개, `decks/preview.json`, `decks/preview-A.json`~`preview-K.json`입니다.
- 순서는 `decks_site.py`, 그다음 `build_site.py`입니다. 페이지 하나만 다시 만들어도 `build_site.py`가 모든 페이지의 데이터를 새로 견주어 씁니다.
- 새 페이지의 표가 첫 칸 "자료"와 "무엇에 좋은가" 칸을 가지면 그 줄이 바깥 주소의 기록이 됩니다. 새 출처 파일은 `preview.py`의 `SOURCE_FILES`에 더합니다.
- 브라우저 검사 스크립트(`hover.js`, `behave.js`, `edges.js`, `stress.js`, `domcheck.js`, `realmouse.js`)는 같은 날 저장소의 `check_preview/`로 옮겼습니다.
- claude.ai의 보기 창에서만 볼 수 있는 것: 틀의 보안 설정이 cdn.jsdelivr.net의 스크립트와 `preview.js`를 받아들이는지(3차원 그림이 같은 곳에서 받으므로 될 것으로 봅니다), 학습자의 NoScript 설정, 진짜 휴대폰에서 길게 누를 때입니다.

## codex-1214의 preview:check (2026-12-22, 게시 전): 미리 보기를 다시 따져 고침

실행 `codex-1214`의 단계 preview:check가 위 절의 미리 보기를 의심하며 다시 보았습니다. 모든 페이지와 슬라이드 보기의 링크와 그림 28,977개를 모듈에 하나씩 물었고, 링크가 걸린 앵커 1,871개를 브라우저가 읽은 글과 견주었습니다. 글을 뽑은 자리와 순서, 슬라이드 2,760쪽의 첫 줄, 수식 494개, KB 글 223편의 제목과 요약, 원고 장 53개의 번호는 모두 맞았습니다. 아래는 틀렸거나 모자라서 고친 것입니다. 무엇을 보이고 어떻게 끄는지는 `README.md`의 "미리 보기" 절을 봅니다.

### 고친 것: 내용

- 링크 글이 "115번"이나 "URDF"이면 대상의 제목과 같다고 보아 아무것도 뜨지 않았습니다(1,031곳). 번호와 용어는 내용을 말해 주지 않습니다. 이제 문제와 뜻을 보입니다(데이터의 `d` 표시).
- 실행 결과를 묻는 예상문제 60개, 실습 저장소의 스크립트와 테스트 44개는 코드가 알맹이인데 코드가 빠져 있었습니다. 60개의 미리 보기가 모두 "다음 코드를 실행했을 때 출력은?"이었습니다. 이제 코드의 첫 여덟 줄을 보입니다. 접힌 풀이와 출력은 보이지 않습니다.
- 곧 합류할 노트북 페이지의 셀은 "In [48]: Out [48]:"만 보였습니다. 이제 "셀 28", 노트북의 이름, 코드의 첫 줄을 보입니다. 여섯 페이지를 합류시킨 임시 사본에서 셀 53개를 보았습니다.
- 예상문제의 장으로 가는 링크는 "1권 10장 · 다음 코드를 실행했을 때 출력은?"을 다섯 번 되풀이했습니다. 이제 문항 번호와 원고, 자습서, 문제를 한 번씩 보입니다.
- 수업일 12/11로 가는 링크의 제목이 날짜 없이 교안 이름이었습니다. 이제 "12/11 금 · SLAM 보충 수업"입니다. 6장의 상자 `#arms-compare`는 상자 이름 대신 안쪽 소제목을 쓰고 있었습니다.
- 주 페이지에서 장 페이지의 실험실 예제로 가는 링크 159개는 절 번호, 이름, 파일, 실행 결과가 한 줄로 붙어 있었습니다. 이제 제목과 글로 나눕니다.
- 용어집의 뜻 끝에 다음 링크의 글("7장 센서")이 붙었고, `hbkb` 용어의 뜻 뒤에 읽을 글의 제목들이 이어졌습니다. 뺐습니다.
- 자료 표의 한 줄에 자료가 여럿이면 그 줄의 설명이 하나하나의 요약처럼 보였습니다. 예를 들어 PyTorch의 SGD 문서에 "로짓을 받는 손실"이라고 나왔습니다. 이제 "자료 4개를 묶은 설명"이라고 앞에 적습니다(46곳).
- 데이터의 43퍼센트(앵커 854개, 388KB)는 어떤 링크도 보이지 않는 것이었습니다. 막대와 목차에서만 가는 앵커와, 링크 글이 모두 제목과 같은 앵커를 뺐습니다. 앵커는 1,204개, 미리 보기 파일은 모두 1.16MB입니다(전에는 1.53MB).

미리 보기가 있는 링크와 그림은 10,189개에서 11,220개로 늘었습니다. 전에 있던 것이 없어진 곳은 없습니다.

### 고친 것: 움직임

- 글을 끌어 고르거나 슬라이더를 끄는 도중에 포인터가 링크 위에 멈추면 미리 보기가 떴습니다. 단추를 누르고 있는 동안에는 뜨지 않습니다.
- Floating UI를 한 번 받지 못하면 새로 고칠 때까지 다시 받지 않았습니다. 이제 다음에 멈출 때 다시 받습니다.
- 보일 것이 없다고 기억한 링크는 스크립트가 주소를 바꾸어도 계속 조용했습니다. 이제 주소까지 기억합니다.
- 초점이 있는 링크를 스크립트가 지우면 상자가 남을 수 있었고, 링크가 창을 벗어나도 상자가 떠 있는 상태로 남았습니다. 이제 함께 사라집니다.
- 떠 있는 미리 보기가 인쇄에 찍혔습니다. 인쇄에서 뺐습니다.
- 작은 창에서는 상자의 마지막 줄이 반만 보일 때가 있었습니다(작은 창 다섯 크기에서 442번 가운데 65번). 이제 링크가 가리키는 그림을 줄이고, 코드와 글의 끝 줄을 통째로 뺍니다.
- 포인터가 막대 위를 지나기만 해도 모듈과 Floating UI를 받았습니다. 이제 막대와 목차 위에서는 받지 않습니다.

### 검사 (Chromium 159, Firefox 155, WebKit 26.6)

- `test_site.py`: 이 기계의 `out/`에서 91,247개(여기서 `build_site.py`가 쓴 `publish_files.json`으로), 슬라이드 그림을 둔 사본에서 94,431개, 노트북 여섯 페이지를 합류시킨 사본에서 99,975개 ALL CHECKS PASSED. `SP/decks/test_decks.py`는 사본에서 42,657개, `node test_preview.js`는 66개 통과. 검사 12에 코드, 셀, 수업일, 용어, 장의 작은 보기와, 두 쪽의 링크 목록(`LINK_OFF`)이 같은지를 더했습니다.
- `check_preview/domcheck.js`: 앵커 1,204개의 글과 코드 7,699조각, 틀린 것 없음(노트북 사본은 1,306개, 틀린 것 없음).
- `check_preview/hover.js`: 일곱 페이지를 두 너비와 두 테마에서 562번, 다른 페이지 24개와 보기 네 개를 두 너비에서 940번. 모두 창 안에 서고, 링크를 가리지 않고, 내용이 대상과 맞았습니다.
- `check_preview/engines.js`(새로 씀): 37개. 세 엔진에서 모두 통과하고, 고치기 전의 모듈로는 여덟 개가 실패합니다.
- `check_preview/walk.js`(새로 씀): 느린 네트워크에서 마구 움직이는 독자. 3,720번 보아 둘이 함께 뜨거나, 다른 링크의 것이거나, 남은 적이 없습니다.
- `behave.js` 46개, `edges.js` 613개, `room.js`(새로 씀, 작은 창) 480개, `stress.js` 두 번, `realmouse.js`(다른 출처의 틀 안에서 진짜 마우스) 통과.
- 착지: `measure_land.js`의 사본 16번, `measure_toc.js`의 사본 16번, 어긋남 없음. `check_site.js`의 사본: `ch5`, `ch13`, `hbkb`, `exercise1`, 보기 `est`, `path2`, `ros2` ALL CHECKS PASSED.
- 공개 사본: `build_pages.py` OK(508개 파일). 주소가 `/machine-learning/`로 시작해도 같고, 강의 코드 실험실을 연 화면에도 끼어들지 않습니다.
- 처음 뜰 때 받는 양: 절 194KB(그 절의 그림 123KB 포함), 용어 113KB, 슬라이드 427KB(교안의 축소판 묶음 288KB 포함, 교안마다 한 번), 바깥 주소 142KB, 그림 60KB. 압축하기 전의 크기입니다. 포인터나 초점이 링크에 오기 전에는 받지 않습니다.

### 다음 단계가 알아야 할 것

- `out/`은 지금의 페이지 원본으로 다시 만들었습니다. 교과서 저장소의 새 주소와 13장의 오늘 고침이 들어갔습니다. 묶음 파일 둘(`decks/figures.js`, `editor.js`)은 예전 것 그대로이고 site:join이 만듭니다.
- 새 페이지를 합류시키면 `build_site.py`가 데이터를 새로 만듭니다. 노트북 페이지에는 따로 할 일이 없습니다.
- `preview.write_site()`와 `nav._page_controls()`를 부르는 꼴은 그대로입니다. 모든 페이지와 보기의 시작 코드가 조금 바뀌었습니다.
- 스크립트가 채우는 상자로 가는 링크(11장과 12장의 위젯, 위키와 자료실의 데모)는 여전히 조용합니다. 페이지에 보일 글이 없기 때문입니다.
- claude.ai의 보기 창에서만 볼 수 있는 것: 틀의 보안 설정이 `preview.js`와 cdn.jsdelivr.net의 두 파일을 받아들이는지, 학습자의 NoScript가 그 틀의 스크립트를 막는지, 진짜 휴대폰에서 길게 누를 때 아무것도 뜨지 않는지입니다. 5장의 "다른 페이지에서 함께 보기" 상자, 슬라이드 축소판, 시험 대비 개요의 문항 번호에 포인터를 올려 보면 됩니다.

## 누구나 읽는 사이트로 고침 (2026-12-22, 게시 전, 클라우드 메인 세션)

학습자가 2026-12-22에 "모든 자료를 모든 사이트에 모두 공개"(19:56)와 "사다리 정답 풀이도 모두 공개할 것"(20:06)이라고 정했습니다. 그래서 원본의 글을 낯선 독자에게 맞게 고쳤습니다. 공개로 바꾸는 일은 학습자가 Share로 합니다.

- **뺀 것:** PC의 폴더 경로(주 페이지의 교안과 장 목록, 자료실, 4장, 5장, `exercise2`), 강의실 서버와 내 컴퓨터의 서버 주소, 공유하지 말라는 문장. 교안과 코드는 저장소 안의 위치(`docs/…`, `src/…`, `self-study/robotics/en/…`)로 적습니다. 다시 들어오면 `test_site.py`의 검사 13(`leaks.py`)이 멈춥니다.
- **주 페이지:** 실험실 상자 둘을 하나로 줄였습니다. "출처와 메모"의 첫 줄에 한 학습자가 만든 비공식 사이트라는 것과 저작권을 적었습니다. 이 사이트의 저장소(GitHub)로 가는 링크를 "책 장별 자료"에 두었습니다.
- **새 페이지 `solutions`:** 사다리에 나오는 51문제의 풀이입니다(`SP/guide/edge-solutions/`, 묶음 연습). 사다리에서는 이 페이지로 가는 길이 없습니다(`hide_from`).
- **사다리:** claude.ai의 페이지는 학습자의 진도가 있어서 학습자만 엽니다. 누구나 쓰는 판은 공개 사본(GitHub Pages)의 `guide/`입니다. 막대, 페이지 목록, 실습 개요에 그 주소를 적었습니다. GitHub Pages가 켜지기 전에는 그 주소가 열리지 않습니다.
- **사다리의 자료 목록:** 파일 이름 하나에 사람의 이름이 들어 있어 이름을 뺐습니다. 사다리(`guide/honja.html`)는 다시 만들었고 게시하지 않았습니다.
- **교안 그림:** 그림으로 실은 교안 26개, 1,496쪽을 Tesseract 5.3.4(한국어와 영어)와 OpenCV의 QR 읽기로 훑었습니다. 전자우편 주소, 전화번호, QR 코드, 등록된 사람 이름은 없습니다. 글자 인식은 놓치는 글자가 있으므로 없다는 증명은 아닙니다.
- **수업 색인의 빌드:** `gen_data.py`가 클라우드에서도 돕니다. 장의 코드 폴더를 `ROBOTICS_DIR`와 이 저장소에서 찾고, pdftotext의 줄 순서가 PC와 다르면 같은 파일(SHA-256)의 교안 기록으로 차시 표지를 확인합니다.
- 확인: 사본에서 `test_site.py` 96,711개, `test_decks.py` 42,767개, `test_preview.js` 66개, `build_pages.py` OK(39쪽, 512개 파일).

## codex-1214의 site:join (2026-12-22, 게시 전): 실행이 만든 것을 모두 사이트에 합류

실행 `codex-1214`의 단계 site:join이 이 실행의 결과를 사이트에 넣고, 모든 페이지와 보기를 다시 만들어 클라우드의 Linux 기계에서 검사했습니다. **`out/`은 게시된 판 45보다 앞서 있습니다.** 게시는 다음 단계 site:publish가 합니다. 학습자가 같은 날 모든 자료를 공개하기로 해서, 읽는 사람을 낯선 독자로 보고 글을 고쳤습니다.

### 바뀐 것

- **노트북 여섯 페이지:** `pages.json`에 `notebooks`(안내)와 `notebooks1`~`notebooks5`를 넣었습니다(묶음 연습, `trainer` 바로 뒤). `SP/exercise/page/notebooks-join.json`의 기록을 따랐습니다. `public.json`에도 여섯 줄을 넣어 공개 사본에 함께 나갑니다. `SP/exercise`의 페이지는 다시 만들지 않았습니다.
- **수업 색인(`R/course-index`):** 마지막 갱신은 2026-12-22입니다. 2026-12-11의 수업일 칸과 11장의 자습 칸이 11장 페이지의 보충 부분(`ch11#slam12`)으로 가고, 두 보충 교안의 1~12교시가 `ch11#slam12-1`~`ch11#slam12-12`로 갑니다. 8장의 자습 칸에는 5교시와 6교시가 더해졌습니다. 13장에는 "움직여 보기"(3차원 그림 12개, 실습 화면 5개)가 생겼습니다. 1장, 11장, 13장, 14장의 영문 코드 칸이 채워졌고, 영문 코드 폴더는 이 저장소의 GitHub 쪽으로 가는 링크가 되었습니다. 용어집과 노트북 페이지가 "그 밖의 자료"에, `trainer`와 노트북이 머리의 "연습" 줄에 있습니다.
- **함께 보기(`links.json`):** 44개를 더해 350개입니다. 11장 보충 부분과 5장, 6장, 8장, 노트북과 실습과 예상문제, 1장과 2장에서 나가고 들어오는 링크, 13장의 퍼텐셜 필드와 3장과 `detgrad`, 용어집과 HB 지식 베이스의 용어 표를 이었습니다. 짝마다 두 절을 읽고 골랐습니다.
- **바깥 참고 상자:** 1장, 2장, 13.3절, 12교시의 링크 13개를 더해 링크 113개, 상자 67개, 페이지 15개입니다(`SP/hbkb/STATE.md`의 13번).
- **교안 `path`와 `path2`의 보기:** `path`의 열네 쪽 옆에 13장의 3차원 그림이 있고, 다섯 쪽 아래에 13장의 실습 화면으로 가는 줄이 있습니다. 글만 있는 `path2`에는 13장의 그림이나 실습 화면으로 가는 줄이 열일곱 쪽에 있습니다. 그림은 13장 페이지의 파일을 그대로 부릅니다(`SP/decks/README.md`의 "움직이는 그림과 코드 예제"). `path2`에 "교안의 잘못" 다섯 개가 더해졌습니다.
- **묶음 파일:** `out/decks/figures.js`(1,254,606바이트)와 `out/editor.js`(700,273바이트)를 `pnpm build`로 다시 만들었습니다. 장면 열네 개가 비고 보기 넷이 오류를 내던 것이 없어졌습니다.
- **미리 보기 데이터를 묶음:** 노트북이 들어오면서 사이트의 파일이 517개가 되었습니다. 한 판에는 511개까지 들어갑니다. 그래서 페이지마다 하나이던 `<페이지>/preview.json`을 `preview-<이름>.json` 20개로 묶었습니다(주 페이지는 그대로 `preview.json`). 폴더 이름의 끝 숫자만 다른 페이지가 한 파일을 함께 씁니다. 규칙은 `preview.py`의 `data_path()`와 `preview.js`의 `dataFile()`에 있습니다. 이제 494개입니다(`README.md`의 "한 판의 파일 수").
- **3차원 그림 키트(`SP/fig3d/fig3d.js`, 결함 고침):** 13장의 그림이 열둘, `path`의 보기가 열넷이 되면서 Android의 한계(한 페이지의 WebGL 자리 8개)를 넘었습니다. 끝까지 내려갔다가 돌아오면 앞의 그림이 비어 있었습니다. 이제 그런 그림은 화면 가까이 오면 다시 그려집니다. 그리고 화면 가까이에서 0.15초를 머문 그림만 만듭니다. 새 검사는 `SP/fig3d/check/check_contexts.js`이고, 기록은 `SP/fig3d/README.md`와 `R/ch13/STATE.md`에 있습니다.
- **교재의 새 주소:** 페이지에 글자로 보이던 옛 주소(`github.com/playideas/python-book`, 23쪽의 24곳)도 `moved.py`가 바꿉니다. `out/`에 옛 주소는 남아 있지 않고, 남으면 `test_site.py`의 검사 13이 멈춥니다. 예상문제 안내에는 그 커밋을 읽을 때의 저장소 이름이 한 번 적혀 있습니다.
- **검사와 도구:** `check_site.js`가 사다리의 공개 사본(`pages.json`의 `public_copy`)을 사이트 밖의 바른 주소로 압니다. 그 전에는 모든 페이지에서 이 링크를 잘못으로 세었습니다. 슬라이드에 닿는 자리는 5초 안에 멈춘 곳으로 판단합니다. 슬라이드 위쪽의 3차원 그림이 커지면 `nav.py`의 착지 코드가 자리를 되찾는 데 2초까지 걸리기 때문입니다. `build_pages.py`는 `is_preview()`가 새 파일 이름을 알아보게만 고쳤습니다. `check_preview/`의 다섯 파일이 새 데이터 파일을 읽습니다.

### 낯선 독자에게 맞지 않아 고친 글

- 6장, 7장, 11장: 수업 코드가 강의 저장소에 커밋되지 않았다는 말(코드 블록의 이름표 42개, 본문과 표)을 뺐습니다. 그 파일들은 2026-11-27과 그 뒤에 커밋되었습니다.
- 11장, 12장: 13~15차시의 "아직 수업 전입니다(2026-12-02 기준)"를 "수업 기록이 없습니다"로 바꾸고, 2026-12-07의 수업이 13장이었다는 것을 적었습니다. 주 페이지의 장별 자료와 같은 말입니다.
- 3장, 4장, 팀프로젝트, `hbkb`: 학습자의 컴퓨터에만 있는 파일을 말하던 문장을 고치거나 뺐습니다.
- 주 페이지의 12/11 칸: 수업 저장소에 아직 커밋되지 않았다는 말을 11장 보충 부분을 알리는 말로 바꿨습니다.
- 예상문제 181~200번과 안내: "사이트에는 1장(2장) 자습 페이지가 없습니다"를 빼고 1장과 2장의 절로 잇습니다.
- 슬라이드 보기 42개의 스크립트에 있던 주석 하나("private course images")를 바꿨습니다.
- 남긴 것: "이 PC"와 "강의실 서버"(실행 결과를 견주는 말이고 주소는 없습니다), 팀프로젝트 문서에 적힌 도구의 이름, 3장의 "AI 답변 점검" 절, "학습자가 보낸 참고 자료"입니다. 뜻은 통합니다. 고칠지는 학습자가 정합니다.

### 게시할 파일 (판 45와 견줌)

163개, 31,285,406바이트입니다. 새 파일 78개와 바뀐 파일 85개이고, 판 45에 있던 파일은 하나도 빠지지 않습니다. 한 번에 보낼 수 있는 256개, 64 MiB 안입니다. 게시하면 사이트의 파일은 416개에서 494개(125,900,000바이트쯤)가 됩니다. 여기에는 이 실행의 앞 단계들이 만든 것도 함께 들어 있습니다.

- 새 파일 78개:
  - 페이지: `ch1/index.html`, `ch1/study.css`, `ch2/index.html`, `ch2/study.css`, `glossary/index.html`, `notebooks/index.html`, `notebooks1/index.html`~`notebooks5/index.html`, `solutions/index.html`.
  - 노트북의 그림 7개: `notebooks2/nb-img/*.png`.
  - 11장의 그림 `ch11/img/map_comparison.png`. 13장의 그림 5개(`ch13/img/`의 `armpot`, `cspace3`, `fkpath`, `sampling`, `smooth`), 데이터 4개(`ch13/data/`의 `armpot`, `cspace3`, `sampling`, `smooth`), 실습 화면의 파일 10개(`ch13/widgets/`).
  - 슬라이드 보기 `decks/slam12a/index.html`, `decks/slam12b/index.html`, 묶음 파일 `decks/figures.js`, `editor.js`.
  - 미리 보기: `preview.js`, `outside.json`, `preview.json`, `preview-<이름>.json` 20개, `decks/preview.json`, `decks/preview-A.json`~`preview-K.json`.
- 바뀐 파일 85개: 주 페이지 `index.html`, `site.json`, 페이지 33개, 슬라이드 보기 40개, `decks/search.json`, `ch11/widgets.js`, `ch13/fig3d.js`, `ch13/data/`의 일곱 개(`arm3`, `bfs`, `cspace`, `inflate`, `navfn`, `potcut`, `potential`). 막대와 공통 스크립트가 바뀌어서 모든 페이지와 보기를 보냅니다.
- git의 HEAD와 견주면 새 파일 34개, 바뀐 파일 86개, 없어진 파일 36개(`<페이지>/preview.json`, 게시된 적 없음)입니다.

### 검사 (2026-12-22, Linux, Chromium)

슬라이드 그림과 MuJoCo 파일을 둔 사본에서 돌렸습니다. 사본의 `out/`은 그 그림과 MuJoCo 파일 말고는 저장소의 것과 같습니다.

- 정적 검사: `test_site.py` 104,149개, `SP/decks/test_decks.py` 48,235개(이 기계에 없는 PDF 8개는 기록으로 봄), `test_preview.js` 73개, 모두 ALL CHECKS PASSED. `build_pages.py` OK(45쪽, 교안 42개, 508개 파일, 빠진 것 0).
- 페이지의 시험: `R/ch13`의 `test_page.js`(238개)와 `widgets/test_widgets.js`, `SP/dwa`, `SP/fig3d`(1,389개), `SP/hbkb/page`, `SP/midterm`(7,630개), `R/day2/page`(83개), `SP/exercise/page`의 `test_page.py`와 `test_notebooks.py --from-pages`(6,077개)와 `test_notebooks.js`(18개), 4장~12장의 위젯, `check_fixed.py`, `see_also.py`(350개), `kb_refs.py`(113개) 통과. `R/lab`은 바뀌지 않아 돌리지 않았습니다.
- `check_site.js`(포트를 바꾼 사본): `notebooks`~`notebooks5`, `solutions`, `hbkb`, `midterm4`와 보기 `path2` ALL CHECKS PASSED. `depth`와 보기 `path`, `basics1` ALL CHECKS PASSED. `ch1`, `ch2`, `glossary`(보기 `basics1`, `urdf`), `ch11`(보기 `slam12a`), `ch13`, `dwa`(보기 `path`), `ch6`, `ch12`는 위에 적은 검사 자체의 두 가지(공개 사본의 주소, 너무 이른 자리 재기)를 빼고 모두 통과했습니다. 따라간 사이트 안 링크는 879개입니다.
- 슬라이드 보기 42개를 모두 열어 끝까지 내려 보았고 페이지 오류가 없습니다.
- 3차원 그림: `SP/fig3d/check/check_fig3d.js --page`가 13장의 그림 12개를 네 화면에서 ALL CHECKS PASSED. `check_contexts.js`(자리 8개)는 13장에서 그림 12개 가운데 4개가, `path`의 보기에서 14개 가운데 6개가 자리를 빼앗겼다가 다시 그려집니다. 고치기 전의 키트로는 13장에서 11개가 실패합니다. `path`의 보기를 빠르게 넘기는 일을 160번 되풀이해도 멈추지 않습니다(고치기 전에는 100번 가운데 여섯 번, `R/ch13/STATE.md`).
- 착지: `measure_toc.js`는 `ch11`, `ch13`, `glossary`의 목차 링크 42번과 마지막 판의 `ch13` 32번, `measure_land.js`는 새 부분으로 가는 링크와 바로 열기 78번(`ch11#slam12-<n>`, 13장의 그림과 실습, `glossary`, `notebooks2`, `midterm3`, 보기 `path`의 45, 46, 52, 67, 68쪽). 어긋남 없음.
- 미리 보기: `domcheck.js` 앵커 1,330개와 글 8,777조각에 틀린 것 없음. `links.js` 링크와 그림 30,494개 가운데 11,526개에 미리 보기, 오류 0. `engines.js` 37개 통과. `hover.js`는 `index`, `ch1`, `ch13`, `notebooks`, `notebooks2`, 보기 `path`에서 두 번에 나누어 765번 올려 보았고 틀린 것이 없습니다. 이 검사는 이제 링크 가까이의 3차원 그림이 다 만들어질 때까지 기다립니다.
- `SP/dwa/check`를 사이트 사본에: `controls.js` 75개 통과, `look.js` 21개 통과와 4개 실패(판 45 때부터 아는 것, 막대의 11px 표지).
- 노트북: 공개 사본의 `/machine-learning/` 아래에서 9월 7일(셀 1개, 오류 0개, 6.2초), 사이트 사본에서 10월 7일(NumPy와 Matplotlib, 셀 10개, 오류 0개, 12.4초)을 브라우저에서 끝까지 돌렸습니다.
- 화면으로 읽은 것(1280px과 400px): 막대의 목록, 주 페이지의 머리와 12/11 칸과 11~14장, 1장, 2장, 용어집, 11장의 보충 부분, 13장의 실습과 퍼텐셜 필드, 보기 `path`(9쪽, 44쪽)와 `path2`(47쪽)와 `basics1`(3D 그림, 영문 코드 편집기), `dwa`, 노트북 안내와 10월 7일, 미리 보기 셋.

### 다음 단계가 알아야 할 것

- **순서:** `decks_site.py`, 그다음 `build_site.py`입니다. 이 기계에는 교안 그림이 없어서 두 스크립트가 쓰는 `publish_files.json`에 그림의 줄이 빠집니다. 커밋된 파일은 그림까지 493줄이고, 슬라이드 그림을 둔 사본이 쓴 목록과 같습니다. 다시 만들면 커밋된 꼴로 되돌립니다.
- **남은 자리는 17개입니다.** 교안을 하나 더하면 글만 옮긴 교안도 파일이 하나 늘고, 새 게시 묶음은 하나를 더합니다. 기다리는 교안 열여섯 개를 넣으면 꼭 511개가 됩니다. 그 전에 `decks/preview-<묶음>.json` 11개를 줄이는 편이 안전합니다.
- 수업 색인과 교안의 보기가 13장의 그림(`fig-*`)과 실습(`w-*`), 11장의 교시(`slam12-<n>`)를 이름으로 부릅니다. 이름이 바뀌면 `gen_data.py`(`CHAPTER_VIEWS`, `CHAPTER_PARTS`)와 `decks_site.py`가 멈춥니다.
- `SP/guide`는 건드리지 않았습니다. `gen_robotics.py`와 `check_robotics.py`는 13장과 그 뒤의 수업일을 모르므로 사다리를 다시 낼 때 함께 고칩니다.
- claude.ai의 보기 창에서만 볼 수 있는 것: 교안 `path`의 44쪽과 `basics1`의 11쪽에서 3차원 그림이 그려지는지, 노트북의 "처음부터 모두 실행"이 Pyodide를 받는지(9월 7일이면 "코드 셀 1개, 오류가 난 셀 0개"), 링크에 포인터를 올릴 때 미리 보기가 뜨는지, 저장소로 가는 링크가 새 탭에서 열리는지, 휴대폰에서 13장을 끝까지 내려갔다가 돌아올 때 첫 그림이 다시 그려지는지입니다.

## 게시 전 마지막 읽기와 고친 것 (2026-12-22, 게시 전, 클라우드 메인 세션)

사이트가 누구에게나 열리므로, 이 실행을 모르는 독자 넷(에이전트)에게 두 사본을 처음부터 끝까지 읽혔습니다. 둘씩 두 번에 나누었습니다. `text1`은 판 45부터 있던 페이지의 바뀐 곳과 첫 화면, `text2`는 1장, 2장, 용어집, 11장의 보충, 13장, `dwa`, `text3`은 노트북, 슬라이드 보기, 공통 스크립트, `stranger`는 낯선 독자로서 두 사본 전체를 브라우저 셋(Chromium, Firefox, WebKit)으로 썼습니다. 게시를 멈출 문제는 하나였습니다. 공개 사본의 실험실 zip에 강의실 서버의 주소와 사용자 폴더의 이름이 남아 있었습니다.

### 고친 것

- **실험실 zip(공개 사본에만 있음):** `public_zip.py`가 서버 주소와 폴더 이름을 바꿔 쓰고, `leaks.py`가 zip 안의 글도 봅니다. `build_pages.py`는 zip을 열어 보고 멈춥니다. `leaks.py`의 꼴도 넓혔습니다(사설 주소 전체, 전화번호, 대화와 초대의 링크, 메신저의 파일 이름, 비공개 저장소, 실행과 단계의 이름).
- **첫 화면:** 비공식 사이트라는 말을 맨 앞에 두었고, 9장부터 14장까지는 실험실 사본(2026-12-02)에 코드가 있다고 바로잡았습니다. 쓸 데 없던 "경로 복사" 단추를 뺐습니다. 공개 사본의 첫 화면은 `lang`, 제목, 설명을 머리에 둡니다.
- **말:** "이 PC"와 "이 컴퓨터"는 읽는 사람의 컴퓨터로 읽혀서 "학습자 PC"로 바꿨습니다(404곳쯤, 팀프로젝트 초안은 "개발 PC"). 누가 누구에게 말했는지 적은 문장, "내 프로젝트" 같은 만든 이의 말, 작업 단계의 이름, 교안의 내부 이름(`path2` 같은 것), "스크래치"와 "RENV"를 뺐습니다.
- **어긋난 문장:** 한글 코드가 영문 코드로 바뀐 뒤에 남은 이름과 경로(4장부터 13장까지), 3장의 실행 방법, 1장의 시간(3초가 아니고 3.9초), 13장의 지도 줄과 실습 제안, 노트북 셀 아래의 까닭 11개와 "다시 돌린 결과"를 고쳤습니다.
- **팀프로젝트:** 다른 사람의 저장소 둘의 이름을 뺐고(첫째, 둘째 모범 저장소), 이 페이지가 2026-12-02까지의 기록이라고 적고 학습자의 저장소로 잇습니다. 초안을 쓴 도구는 "AI 도구"라고 적습니다.
- **라이선스:** `licenses.txt`가 새로 생겼습니다. `editor.js`, `decks/figures.js`, 실험실에 든 공개 소프트웨어의 저작권 표시와 라이선스입니다. `decks/interactive/tools/licenses.mjs`가 실제로 묶인 패키지에서 만들고, `pnpm test`가 최신인지 봅니다. 첫 화면의 출처가 이 파일로 잇습니다.
- **움직임:** 3차원 그림과 13장 실습의 재생이 첫 프레임에서 NaN을 보이던 것을 고쳤습니다(첫 프레임의 시각이 시작보다 앞설 수 있습니다). 위키 번역의 그림 넷은 화살표 키로도 움직입니다. 겹친 이름표 다섯 곳을 옮겼습니다. 슬라이드 보기를 인쇄할 때 슬라이드가 쪽 사이에서 잘리지 않습니다.
- **슬라이드 보기의 코드 예제:** 파일 전체의 영문판(GitHub)으로 잇고, 슬라이드에 나온 부분만 옮겼다고 적습니다.
- **미리 보기:** "용어 용어집"처럼 겹친 제목, 열린 괄호 안에서 끊긴 글을 고쳤습니다.

### 남긴 것

- 번역 페이지의 원문 하나는 PDF 파일 정보에만 이름이 있습니다. 옮긴 글의 하나뿐인 출처 표시라서 그대로 두었습니다.
- claude.ai 사본의 링크에는 예전에 따로 있던 페이지의 주소(`data-site-url`)가 남아 있습니다. 모두 비공개라 열리지 않습니다. 다음에 `nav.py`를 고칠 때 뺍니다.
- `solutions` 페이지와 노트북 안내는 이 브랜치의 폴더로 잇습니다(`tree/self-study/handoff/`). `main`에 합쳐진 뒤 `tree/main/`으로 바꿉니다. (바꾸었습니다. 2026-12-29에 공개본의 링크를 모두 보니 이 브랜치로 가는 것이 없습니다.)
- 정답 페이지의 `verify.py`는 저장해 둔 문제 페이지가 있어야 돌고, 그 페이지는 저장소에 없습니다.

### 게시할 파일 (판 45와 견줌, 위 절의 숫자를 대신합니다)

165개, 31,420,887바이트입니다. 새 파일 79개(`licenses.txt`가 하나 늘었습니다)와 바뀐 파일 86개이고, 판 45에 있던 파일은 하나도 빠지지 않습니다. 게시하면 사이트의 파일은 495개가 됩니다. 남은 자리는 16개입니다.

### 고친 뒤의 검사 (2026-12-22, Linux, Chromium)

- `test_site.py` 104,418개, `test_decks.py` 48,255개, `test_preview.js` 74개, 모두 ALL CHECKS PASSED. `build_pages.py` OK(45쪽, 교안 42개, 500개 파일, 빠진 것 0).
- 고친 페이지의 시험(3장부터 13장까지, `dwa`, `depth`, `hbkb`, 예상문제, 실습, 노트북, 사다리, 실험실, 3차원 그림 키트, 묶음 파일)을 모두 다시 돌렸습니다. 노트북의 셀은 `same_cells.py`로 한 글자도 바뀌지 않았음을 보았습니다.
- 바뀐 문장은 옛 판과 견주어 모두 읽었습니다.

### 게시 (2026-12-22T17:40Z, 클라우드 메인 세션)

- claude.ai의 사이트: 판 46(`1797961206-0dab`)입니다. 파일 165개를 보냈고, 게시된 495개 파일의 sha256이 모두 `out/`과 같습니다. 열 개는 내려받아 한 바이트씩 견주었습니다.
- 게시 전 브라우저 검사: `check_site.js` 네 묶음(3장, 4장, 7장, 11장, 13장, `dwa`, `wiki`, `team`, `hbkb`, `notebooks`, `notebooks2`, `solutions`, `linalg`와 보기 `basics2`, `path`, `slam12a`, `est`) ALL CHECKS PASSED. 13장의 3차원 그림 12개는 `check_fig3d.js --page`로 네 화면에서 ALL CHECKS PASSED.
- GitHub Pages의 공개 사본: 브랜치 `gh-pages`의 `19cfeb6`입니다(45쪽, 교안 42개, 500개 파일, 175MB). `build_pages.py`로 만들었습니다. 켜는 일은 PC가 합니다.
- 게시 도구는 공개된 첫 화면을 먼저 읽어야 새 판을 받습니다. 거절되면 저장해 주는 공개판을 읽고, 그것이 우리가 만든 판과 같은지 sha256으로 확인한 뒤 같은 명령을 다시 보내면 됩니다.

## 판 47: 용어 통일 (2026-12-22T18:01Z, 클라우드 메인 세션)

- 학습자의 용어 결정 둘을 사이트의 모든 글에 넣었습니다. 기준 좌표계의 이름은 **월드 좌표계**, 센서가 재는 점의 모음은 **Point Cloud**입니다. 원고의 소제목, 슬라이드 제목, 예상문제의 문제 글처럼 옮겨 적은 글은 원문 그대로입니다. 용어 기준(`hbkb/terms.json`)도 이 결정을 앞에 둡니다.
- 만든 뒤 원본만 고치고 다시 만들지 않은 페이지 넷을 찾아 다시 만들었습니다(첫 화면의 라이선스 줄, 6장의 주석, `materials`의 화살표 키, `solutions`의 미리 보기). `site/rebuild_all.py`가 이런 페이지를 12초 만에 찾습니다.
- claude.ai의 사이트: 판 47(`1797962494-13d3`), 파일 20개를 보냈습니다. 다섯 개는 내려받아 한 바이트씩 같음을 보았습니다. GitHub Pages: `gh-pages`의 `042c775`이고, 공개된 499개 파일이 모두 사본과 같습니다(2026-12-22T18:06Z).
- 검사: `test_site.py` 104,457개, `test_decks.py` 48,255개, `test_preview.js` 74개, `build_pages.py` OK, `check_site.js` 네 묶음(`materials`, `ch8`, `ch9`, `ch10`, `ch12`, `depth`, `hbkb`, `midterm5`, 보기 `py3`) ALL CHECKS PASSED. 바뀐 문장은 모두 읽었습니다.

## 판 48: 새 교안 열여덟, 다시 그린 교안 서른넷 (2026-12-23, 클라우드 메인 세션)

- **교안:** 60개, 4,151쪽입니다. 새 교안은 18개(1,391쪽)입니다. 로봇 학습과 현장 열하나(책 15~20장)와 로봇 현장으로 넷(책 21~24장)이 새 과정이고, SLAM 24교시의 3일차와 4일차, 팀프로젝트 10일차가 더 들어왔습니다. 교안 하나(1일차 참고용 판)는 파일 이름에 일부 오류가 있다고 적힌 판이라 보기의 이름에도 "참고용"이라고 적었습니다.
- **쪽을 찍은 그림이 없는 교안 34개(2,655쪽)를 다시 그렸습니다.** 표, 상자, 코드, 용어는 글로, 그림은 SVG로 옮겼습니다. 글자 층이 없거나 깨진 교안 셋은 글자를 인식해서, 파이썬 과정 열 개는 코드 화면을 읽어서 글로 만들었습니다. 방법은 `decks/redraw/README.md`, 숫자와 검사는 `decks/STATE.md`의 "kit:redraw"에 있습니다.
- **수업 기록:** 12월 15, 16, 17, 21, 22, 23일을 수업 색인에 넣었습니다. 15일부터 17일까지는 어디까지 배웠는지 기록이 없습니다. 23일은 새 날짜가 적힌 판의 58쪽부터 배웠다고 하는데, 그 PDF가 아직 강의 저장소에 없어서 하루 전 판의 같은 쪽(13차시)에 두었습니다.
- **미리 보기 묶음**은 11개에서 7개로 줄었습니다. 게시된 `decks/preview-H.json`부터 `preview-K.json`까지는 이번 게시에서 뺍니다.
- **검사:** `test_site.py` 121,676개, `test_decks.py` 65,314개, `test_preview.js` 74개, `build_pages.py` OK(45쪽, 교안 60개, 514개 파일, 224.2MB, 빠진 것 0). 브라우저 검사 `check_site.js`는 여섯 묶음이 ALL CHECKS PASSED입니다. 페이지 `day2`, `ch4`, `ch11`, `ch13`, `team`, `dwa`, `linalg`, `hbkb`, `glossary`, `rank`와 교안 보기 열여섯(`learn1b`, `learn1r`, `learn2b`, `learn4`, `field3`, `team10`, `slam3`, `slam4`, `slam12b`, `navi2`, `navi3`, `path2`, `py7`, `py8b`)을 1280과 400 픽셀, 밝은 화면과 어두운 화면에서 보았습니다.
- **휴대폰 너비:** 다시 그린 2,655쪽을 390 픽셀에서 모두 재어, 카드 밖으로 나가는 글이 없습니다. 칸이 셋까지인 표는 화면 너비에 맞추고, 넷부터는 옆으로 밀어 봅니다(`decks/redraw/rd.css`).
- **게시:** claude.ai의 사이트는 판 48(`1798003236-078e`, 2026-12-23T05:20Z)입니다. 파일 49개(55.2MB)를 보내고 네 개를 뺐습니다. 게시된 파일은 509개이고, 한 판의 한도는 511개입니다. 여덟 개는 내려받아 한 바이트씩 같음을 보았습니다. GitHub Pages는 `gh-pages`의 `abcade3`이고, 공개된 513개 파일이 모두 사본과 같습니다(2026-12-23T05:24Z).
- **다음 게시에서 생각할 것:** 새 교안이 셋 이상 더 오면 한 판의 파일 수가 511개를 넘습니다. 그때는 그림 교안의 쪽 그림을 더 큰 묶음으로 합치거나, 미리 보기 묶음을 줄여야 합니다.

## 판 49: 마찰 원뿔 그림 풀이, 선형대수 링크, 용어 규칙, 교안의 수식 (2026-12-23, 클라우드 메인 세션)

- **새 페이지 `cone`** 「마찰 원뿔 그림 풀이」(15.2절). `dwa`처럼 문서 한 벌이 통째로 들어갑니다. 교안 `learn1b`의 33쪽과 34쪽, 2차시가 있는 교안 셋, 4장 15차시와 17차시에서 이 페이지로 오는 링크를 두었습니다.
- **선형대수 책의 링크 일곱 개**를 2장, 3장, 9장, 11장, 선형대수 연표, 랭크 이야기, 행렬식의 기울기에 넣었습니다(학습자의 말, 14시 25분).
- **용어:** 로보틱스 로드맵을 뜻을 풀 때 보는 참고 사이트로 넣었습니다. 15시쯤 정한 규칙(한국어 짝이 불분명하면 영어 그대로)을 용어 기준과 우리 문장에 적용했습니다. 다른 한국어가 남은 용어는 열하나에서 넷으로 줄었습니다(옮긴 말과 띄어쓰기).
- **교안의 수식:** 다시 그린 교안 12개의 수식 411곳을 MathJax로 조판합니다(학습자의 말, 15시 20분: "MathJax 적용"). `decks/read/tex.tsv`, `decks/redraw/tex.py`, `tex.js`, 검사는 `check_tex.js`입니다.
- **고침:** `learn1r`의 97쪽과 103쪽 그래프에서 빠졌던 곡선. 그림을 원본과 견주는 검사에 잃은 선을 세는 수(`lost`)를 더해 찾았습니다. 3차원 보기 셋(`dwa`, `fig3d`, `decks/interactive`)이 화면에 다시 들어왔을 때 멈춰 있던 경우를 고쳤습니다.
- **새 교안 `learn3c`:** 3일차의 12월 23일 판(145쪽)입니다. 학습자가 16시 27분에 붙였습니다. 쪽 그림이 JPEG라서 상자를 읽는 규칙을 하나 더했고, 도식의 범위를 눈으로 정하는 표 `decks/read/figures.fix.tsv`를 만들었습니다. 교안은 61개, 4,296쪽입니다.
- **수업 기록:** 12월 23일 오전, 3일차 13~15차시(`learn3c`의 58쪽부터 끝까지).
- **파일 수:** 데이터가 적은 미리 보기 묶음 열둘을 `preview-etc.json` 하나로 합쳤습니다. 한 판의 한도 511개에 여유가 생겼습니다.
- **검사:** 정적 시험 `test_site.py` 124,570개, `test_decks.py` 67,100개, `test_preview.js` 78개를 모두 통과했습니다. 브라우저 검사 `check_site.js`는 바뀐 페이지를 1280픽셀과 400픽셀, 밝은 화면과 어두운 화면에서 보았습니다. 마지막 빌드에서는 페이지 일곱(`cone`, `ch6`, `hbkb`, `team`, `ch7`, `day2`, `rank`)과 교안 보기 다섯(`learn3c`, `learn1b`, `learn3b`, `path2`, `navi3`)을 다시 보았고 실패가 없습니다. `learn3c`의 그림 51개는 원본과 픽셀로 견주어 가장 큰 차이가 3.6퍼센트입니다. `rebuild_all.py`는 원본보다 오래된 파일이 없다고 답했습니다.
- **게시:** claude.ai의 사이트는 판 49(`1798015336-5fcc`, 2026-12-23T08:42Z)입니다. 두 번에 나누어 보내서 claude.ai가 매기는 번호는 50까지 갔습니다. 다음 판은 번호를 맞추어 51로 적습니다. 바뀐 파일 117개(78 MB)를 두 번에 나누어 보내고 12개를 뺐습니다. 지금 500개 파일입니다. GitHub Pages는 `gh-pages`의 `f261814`입니다.

## 판 51: 단추와 메뉴의 모양, Tailwind CSS와 shadcn/ui (2026-12-23, 클라우드 메인 세션)

- **학습자의 말**(16시 45분쯤, Hermes가 전함): "> Tailwind CSS"와 prettier-plugin-tailwindcss 문서 링크 셋. 읽은 뜻과 결정은 `SP/codex/tooling.md` 11절에 있습니다.
- **새 파일 `ui.css`** 하나가 모든 페이지와 교안 보기의 단추, 메뉴, 입력 칸, 접이식 줄의 모양을 정합니다. 원본은 `ui/`이고, 정한 것과 까닭은 `ui/README.md`에 있습니다. 강의 코드 실험실의 사본과 공개판의 사다리는 제 디자인을 지키고 위쪽 줄만 바뀝니다.
- **페이지 목록:** 묶음이 세로로 이어져서 넓은 화면에서도 빈 칸 없이 네 칸이 고르게 찹니다.
- **고침:** 연습 페이지 「꺼내는 순서」와 사다리의 어두운 화면에서 진한 단추의 글자 대비가 2.95였습니다. 5.65로 올렸습니다. 사다리는 공개판에만 들어갔습니다. claude.ai의 사다리는 PC에서 다음에 게시할 때 바뀝니다. 입력 칸의 안내 글도 어두운 화면에서 또렷해졌습니다.
- **검사 도구:** `ui/check/controls.js`가 새로 생겼습니다. `check_site.js`는 페이지 목록의 링크를 첫 페이지에서 한 번만 누르고, 다른 페이지는 목록이 같은지만 봅니다. 페이지마다 4분쯤 줄었습니다.
- **검사:** 정적 시험 `test_site.py` 125,008개, `test_decks.py` 67,108개, `test_preview.js` 78개를 모두 통과했습니다. `ui.test.js` 248개도 통과했습니다. `controls.js`는 페이지 45개와 교안 보기 61개를 1280픽셀과 400픽셀, 밝은 화면과 어두운 화면에서 재어, 글자 대비 4.5 미만, 잘린 글자, 24픽셀보다 작은 부품, 조작 부품 밖의 변화가 없음을 확인했습니다. 키보드만으로 메뉴를 열고 링크를 모두 지나 닫아 보았고, 고대비 화면(forced colors)에서도 초점이 보입니다. `check_site.js`는 페이지 일곱(`ch4`, `midterm1`, `trainer`, `labcopy`, `notebooks1`, `solutions`, `hbkb`)과 교안 보기 셋(`est`, `py8b`, `learn3c`)을 보았습니다. 실패로 나온 것은 새로 넣은 목록 비교가 지금 페이지의 표시를 다르게 읽은 것뿐이라 비교를 고쳤고, 106개 페이지의 목록이 모두 같은 것을 확인했습니다. 미리 보기 검사(`behave.js`, `edges.js`)도 통과했습니다. `hover.js`가 표본 236개에서 알린 것은 하나이고(네 화면에서 같은 것), 3장 3.2절의 미리 보기가 차례의 짧은 제목을 쓰는 일이라 그대로 둡니다.
- **게시:** claude.ai의 사이트는 판 51(`1798016681-007c`, 2026-12-23T09:05Z)입니다. 바뀐 파일 108개(73 MB)를 두 번에 나누어 보냈습니다. 그래서 claude.ai가 매기는 번호는 52까지 갔고, 다음 판은 53으로 적습니다. 올라간 파일 넷을 내려받아 우리 파일과 같은지 보았습니다. GitHub Pages는 `gh-pages`의 `a50dd00`이고, 505개 파일이 모두 우리 것과 같습니다.

## 판 53: 17장 강화 학습, 18장 모방 학습의 첫 절 (2026-12-23, 클라우드 메인 세션)

- **새 페이지 `ch17`** 「17장 강화 학습: 시행착오로 배우는 로봇」. 일곱 절입니다. 우리가 쓴 절 셋(수업 11~15차시 한눈에, 학습한 정책을 파일로 저장하고 다시 쓰기, 직접 짠 PPO 다음에 볼 코드)과, 확인하고 고쳐 쓴 로보틱스 로드맵의 강의 넷(bandit과 MDP, 정책 경사, PPO, DQN과 SAC)입니다. 학습자가 15시 20분에 보낸 링크(state_dict, 저장과 불러오기, D2L 5.6절, 의회도서관의 형식 설명, CleanRL, Stable-Baselines3)가 다섯째와 여섯째 절에 있습니다.
- **새 페이지 `ch18`** 「18장 모방 학습」은 지금 행동 복제 한 절입니다. 나머지 다섯 절은 다음 판에 들어갑니다.
- **소스는 `roadmap/`** 입니다. 만드는 법은 `roadmap/README.md`, 확인한 기록은 `roadmap/check/`, 읽은 자료는 `roadmap/sources.md`, 라이선스는 `roadmap/LICENSE.md`(강의를 고친 글은 CC BY-NC-SA 4.0)에 있습니다. 17장 수업 코드 31개 파일의 영어판은 `robotics/en/17-reinforcement-learning/`입니다. 원본과 영어판을 돌려 찍힌 수가 같음을 보았습니다(걸린 시간만 다름).
- **실습 화면 하나:** 저장한 정책의 숫자 8,963개를 페이지가 그대로 읽어 진자를 움직입니다. MuJoCo와 견준 기록이 `roadmap/check/saving-a-policy.md`에 있습니다.
- **교안에서 고쳐 읽을 곳:** `learn3c`의 80쪽(`PPO도구.py`가 "150줄 남짓"이라고 적지만 95줄이고, `강화도구.py`를 더하면 141줄)과 115쪽(씨앗이 같으면 결과도 같다는 말은 같은 컴퓨터에서만 맞음).
- **이어지는 곳:** 교안 셋(`learn3c`, `learn3b`, `learn3`)의 11~15차시에서 이 페이지의 차시로 갑니다. 다른 페이지와 잇는 「함께 보기」 13개를 더했습니다. 페이지 `hbkb`의 강의 표에 「우리 글로 읽기」 링크가 다섯 개 생겼습니다.
- **검사:** 정적 시험 `test_site.py` 128,393개, `test_decks.py` 67,432개, `test_preview.js` 78개와 `roadmap/test_roadmap.py`를 모두 통과했습니다. 브라우저 검사 `check_site.js`는 페이지 넷(`ch17`, `ch18`, `hbkb`, `midterm3`)과 교안 보기 둘(`learn3c`, `learn4`)을, `ui/check/controls.js`는 새 페이지 둘과 `hbkb`, 첫 화면의 조작 부품 1,602개를 1280픽셀과 400픽셀, 밝은 화면과 어두운 화면에서 보았고 실패가 없습니다. 미리 보기 검사 셋도 통과했습니다.
- **게시:** claude.ai의 사이트는 판 53(`1798022275-5f5d`, 2026-12-23T10:38Z)입니다. 바뀐 파일 111개(74 MB)를 두 번에 나누어 보냈습니다. 그래서 claude.ai가 매기는 번호는 54까지 갔고, 다음 판은 55로 적습니다. 올라간 파일 넷을 내려받아 우리 파일과 같은지 보았습니다. GitHub Pages는 `gh-pages`의 `917aefa`이고, 507개 파일이 모두 우리 것과 같습니다.

## 판 55: 15장 매니퓰레이션, 슬라이드 아래 「고쳐 읽기」 (2026-12-23, 클라우드 메인 세션)

- **새 페이지 `ch15`** 「15장 매니퓰레이션: 물건을 잡고 옮기기」. 네 절입니다. 1절은 수업 1~5차시에서 배운 것을 교안의 쪽과 이 사이트의 자리에 잇는 찾아가기 표입니다. 2~4절은 확인하고 고쳐 쓴 로보틱스 로드맵의 강의 셋(잡기 계획, 집고 놓기, 힘 제어와 임피던스 제어)입니다. 2차시의 마찰 원뿔은 페이지 `cone`이 그대로 맡습니다. 확인한 기록은 `roadmap/check/`, 만든 과정은 `roadmap/STATE.md`와 `workflow/RUNS.md`에 있습니다.
- **실습 화면 하나:** 단단함(kp)과 목표의 자리를 바꾸며 팔이 탁자를 누르는 힘을 봅니다. 닿으면 멈추는 가드 이동도 켜 볼 수 있습니다.
- **슬라이드 아래 「고쳐 읽기」:** 잘못 읽히는 슬라이드 51쪽(교안 16개) 아래에 한 줄 설명과 우리 페이지로 가는 링크가 붙습니다. 원본은 `decks/read/notes.tsv`이고, 우리 페이지를 만들며 돌리거나 계산하거나 원전에서 확인한 것만 들어갑니다. 교안 `est`와 `path2`의 슬라이드 오류도 접힌 곳에서 밖으로 나왔습니다.
- **이어지는 곳:** 교안 넷(`learn1b`, `learn1r`, `learn1`, `learn1c`)의 1, 3, 4, 5차시에서 15장의 찾아가기 표로 갑니다. 「함께 보기」 29개를 더했습니다(모두 396개). 페이지 `hbkb`의 강의 표에 「우리 글로 읽기」가 여덟 개입니다.
- **넓은 표의 안내:** 17장, 18장, 15장에서 화면보다 넓은 표 아래에 옆으로 밀어 보라는 글이 나옵니다. 그림에는 전부터 있었습니다.
- **파일 수:** 실험실의 3D 기록 28개를 폴더마다 한 파일로 묶어 3개가 됐습니다. 지금 479개이고, 한 판의 한도는 511개입니다.
- **검사:** 정적 시험 `test_site.py` 131,142개, `test_decks.py` 76,582개, `test_preview.js` 78개와 `roadmap/test_roadmap.py` 6,372개를 모두 통과했습니다. 브라우저 검사 `check_site.js`는 페이지 둘(`ch15`, `cone`)과 교안 보기 셋(`learn1b`, `learn1c`, `vision2`)을, `ui/check/controls.js`는 조작 부품 1,200개를 1280픽셀과 400픽셀, 밝은 화면과 어두운 화면에서 보았고 실패가 없습니다. 링크의 미리 보기 212곳도 맞게 떴습니다.
- **게시:** claude.ai의 사이트는 판 55(`1798031015-4254`, 2026-12-23T13:04Z)입니다. 파일 115개(77 MB)를 두 번에 나누어 보내고 28개를 뺐습니다. 그래서 claude.ai가 매기는 번호는 56까지 갔고, 다음 판은 57로 적습니다. 올라간 파일 넷을 내려받아 우리 파일과 같은지 보았습니다. GitHub Pages는 `gh-pages`의 `1516736`이고, 483개 파일이 모두 우리 것과 같습니다.

## 판 57: 18장 모방 학습 전체 (2026-12-23, 클라우드 메인 세션)

- **페이지 `ch18`** 「18장 모방 학습: 보고 따라 하는 로봇」이 끝까지 채워졌습니다. 판 53에는 행동 복제 한 절만 있었습니다. 지금은 일곱 절입니다. 1절은 수업 16~18차시에서 배우는 것을 교안의 쪽과 이 페이지의 자리에 잇는 찾아가기 표와 차시별 풀이입니다. 수업의 코드를 이 컴퓨터에서 다시 돌린 결과가 교안의 숫자 옆에 있습니다. 2~7절은 확인하고 고쳐 쓴 로보틱스 로드맵의 강의 여섯(시연 모으기, 행동 복제, DAgger, ACT, 확산 정책, 시연을 입력으로 넣는 모방 학습)입니다. 그림 80개, 문제 100개입니다. 확인한 기록은 `roadmap/check/`, 만든 과정은 `roadmap/STATE.md`와 `workflow/RUNS.md`에 있습니다.
- **이어지는 곳:** 교안 `learn4`의 16, 17, 18차시에서 이 페이지의 같은 차시로 갑니다. 「함께 보기」 33개를 더했습니다(모두 429개). 딥러닝 예상문제(152, 160, 161, 167, 168번), 7장과 10장의 팔, 11장의 점 맞추기, 노름과 소프트맥스에서 이 페이지로 오고 갑니다. 페이지 `hbkb`의 강의 표에 「우리 글로 읽기」가 열세 개입니다.
- **슬라이드 아래 「고쳐 읽기」:** 교안 `learn4`의 31쪽에 하나를 더했습니다(모두 52쪽, 교안 17개). 확산 정책이 왼쪽과 오른쪽 가운데 어디로 갈지는 출발 잡음만으로 정해지지 않습니다.
- **파일 수:** 그대로 479개입니다. 한 판의 한도는 511개입니다.
- **검사:** 정적 시험 `test_site.py` 132,753개, `test_decks.py` 76,816개, `test_preview.js` 78개와 `roadmap/test_roadmap.py` 10,446개를 모두 통과했습니다. 브라우저 검사 `check_site.js`는 페이지 셋(`ch18`, `midterm3`, `symbols`)과 교안 보기 하나(`learn4`)를, `ui/check/controls.js`는 `ch18`의 조작 부품 774개를 1280픽셀과 400픽셀, 밝은 화면과 어두운 화면에서 보았고 실패가 없습니다. 링크의 미리 보기 228곳도 맞게 떴습니다.
- **게시:** claude.ai의 사이트는 판 57(`1798036452-9844`, 2026-12-23T14:34Z)입니다. 파일 17개(10.7 MB)를 한 번에 보냈습니다. claude.ai가 매기는 번호도 57이라, 다음 판은 58로 적습니다. 올라간 파일 넷을 내려받아 우리 파일과 같은지 보았습니다. GitHub Pages는 `gh-pages`의 `cc0b9fe`이고, 483개 파일이 모두 우리 것과 같습니다.

## 판 58: 20장 sim2real (2026-12-24 KST, 클라우드 메인 세션)

- **새 페이지 `ch20`** 「20장 sim2real: 시뮬레이션에서 현실로」. 세 절입니다. 1절은 수업 21~25차시에서 배우는 것을 찾아가는 표와 차시별 풀이이고, 수업의 코드를 이 컴퓨터에서 다시 돌린 결과를 교안의 숫자 옆에 적었습니다. 2절과 3절은 확인하고 고쳐 쓴 로보틱스 로드맵의 강의 둘입니다(시뮬레이션에서 배운 걷기를 실제 로봇으로, 배운 정책을 실물 팔에서 돌리기). 그림 31개, 문제 45개입니다. 확인한 기록은 `roadmap/check/`, 만든 과정은 `roadmap/STATE.md`와 `workflow/RUNS.md`에 있습니다.
- **안전이 먼저:** 3절은 팔을 움직이기 전에 볼 목록 17개로 시작합니다. 교안과 교재의 부록 C, LeRobot의 코드(커밋 `e536ac5`)를 읽고 썼습니다. 실제 팔로 해 본 것은 없고, 페이지에도 그렇게 적었습니다. 수업이 쓰는 LeRobot의 판이 정해지면 그 판에서 다시 읽어야 합니다.
- **이어지는 곳:** 교안 `learn5`의 21~25차시에서 이 페이지의 같은 차시로 갑니다. 「함께 보기」 25개를 더했습니다(모두 454개). 7장과 12장의 서보와 제어, 15장과 18장, 팀 프로젝트의 요구사항과 위험성 평가에서 이 페이지로 옵니다. 페이지 `hbkb`의 강의 표에 「우리 글로 읽기」가 열다섯 개입니다.
- **슬라이드 아래 「고쳐 읽기」:** 교안 `learn5`의 24, 33, 39, 54쪽에 하나씩 더했습니다(모두 56쪽, 교안 18개).
- **파일 수:** 지금 481개이고, 한 판의 한도는 511개입니다.
- **검사:** 정적 시험 `test_site.py` 135,016개, `test_decks.py` 77,106개, `test_preview.js` 78개와 `roadmap/test_roadmap.py` 12,440개를 모두 통과했습니다. 브라우저 검사 `check_site.js`는 페이지 셋(`ch20`, `ch7`, `team`)과 교안 보기 하나(`learn5`)를, `ui/check/controls.js`는 `ch20`과 `ch7`의 조작 부품 2,116개를 1280픽셀과 400픽셀, 밝은 화면과 어두운 화면에서 보았고 실패가 없습니다. 링크의 미리 보기 290곳도 맞게 떴습니다.
- **게시:** claude.ai의 사이트는 판 58(`1798040983-df24`, 2026-12-23T15:50Z)입니다. 파일 113개(77 MB)를 두 번에 나누어 보냈습니다. 그래서 claude.ai가 매기는 번호는 59까지 갔고, 다음 판은 60으로 적습니다. 올라간 파일 넷을 내려받아 우리 파일과 같은지 보았습니다. GitHub Pages는 `gh-pages`의 `b1fbf54`이고, 485개 파일이 모두 우리 것과 같습니다.

## 판 60: 14장 내비게이션 (2026-12-24 KST, 클라우드 메인 세션)

- **새 페이지 `ch14`** 「14장 내비게이션: 바퀴 로봇을 목적지까지」. 세 절입니다. 1절은 수업 21~25차시에서 배우는 것을 찾아가는 표와 차시별 풀이입니다. 2절은 경로 추종(순수 추종, 스탠리 방법, 모델 예측 제어, Nav2의 제어기 셋)이고, 수업의 시험길에서 앞을 보는 거리와 속도와 지연을 바꿔 보는 움직이는 그림이 있습니다. 3절은 자율주행 stack입니다. 2절과 3절은 확인하고 고쳐 쓴 로보틱스 로드맵의 강의 둘입니다. 그림 15개, 문제 35개입니다. 동적 창(23차시)은 있던 페이지 `dwa`로 이어집니다. 확인한 기록은 `roadmap/check/`, 만든 과정은 `roadmap/STATE.md`와 `workflow/RUNS.md`에 있습니다.
- **확인하지 못한 것:** 실제 TurtleBot3와 ROS 2, Autoware에서는 아무것도 돌려 보지 않았습니다. Nav2와 Autoware의 값은 코드와 설정과 설명서에서 읽었습니다. 24차시와 25차시는 수업 기록이 없어서 교안의 날짜로만 적었습니다.
- **이어지는 곳:** 교안 `navi3`와 `navi`의 21, 22, 24, 25차시와 `navi2`의 21, 22차시에서 이 페이지의 같은 차시로 갑니다. 「함께 보기」 27개를 더했습니다(모두 481개). 1장, 5장, 8장, 9장, 11장, 12장, 13장, 15장, 18장, 20장과 `dwa`에서 이 페이지로 옵니다. 페이지 `hbkb`의 강의 표에 「우리 글로 읽기」가 열일곱 개입니다.
- **슬라이드 아래 「고쳐 읽기」:** `navi3`의 49, 57, 58, 111쪽, `navi2`의 54, 62, 63쪽, `slam3`의 22쪽에 더했습니다(모두 64쪽에 65개, 교안 19개).
- **파일 수:** 지금 482개이고, 한 판의 한도는 511개입니다.
- **검사:** 정적 시험 `test_site.py` 137,513개, `test_decks.py` 77,482개, `test_preview.js` 78개와 `roadmap/test_roadmap.py` 14,279개를 모두 통과했습니다. 브라우저 검사 `check_site.js`는 페이지 셋(`ch14`, `dwa`, `ch13`)과 교안 보기 셋(`navi3`, `navi2`, `slam3`)을 1280픽셀과 400픽셀, 밝은 화면과 어두운 화면에서 보았고 실패가 없습니다. 링크의 미리 보기와 조작 부품의 검사도 통과했습니다.
- **게시:** claude.ai의 사이트는 판 60(`1798048697-968b`, 2026-12-23T17:58Z)입니다. 파일 116개(77 MB)를 두 번에 나누어 보냈습니다. 그래서 claude.ai가 매기는 번호는 61까지 갔고, 다음 판은 62로 적습니다. 올라간 파일 넷을 내려받아 우리 파일과 같은지 보았습니다. GitHub Pages는 `gh-pages`의 `dc3ee87`이고, 486개 파일이 모두 우리 것과 같습니다.

## 판 62: 19장의 강의 다섯, 딥러닝 기초, main의 새 기능 (2026-12-29 KST, 감시 작업이 이어받은 클라우드 세션)

- **페이지 `ch19`** 「19장 로봇 파운데이션 모델과 언어 지시」에 2절부터 6절까지를 더했습니다. 2026-12-26에 main에 들어온 수업 부분(실습 셋)은 그대로 1절입니다. 새 절은 확인하고 고쳐 쓴 로보틱스 로드맵의 강의 다섯(CLIP, RT-1, RT-2와 OpenVLA, π0, GR00T N1)입니다. 그림 58개, 문제 92개입니다.
- **새 페이지 `nn`** 「딥러닝 기초: 직선 하나에서 ResNet-18까지」. 새 묶음 「딥러닝」에 있습니다. 1절은 교재 2권과 시험 문제와 로봇의 정책을 잇는 찾아가기 표이고, 2~7절은 강의 여섯(선형 회귀, 퍼셉트론, 역전파, PyTorch의 학습 루프, CNN, ResNet)입니다. 그림 55개, 문제 42개입니다.
- 두 페이지 모두 글을 쓰지 않은 쪽이 처음부터 끝까지 읽고 숫자를 다시 계산했습니다. 기록은 `roadmap/check/`와 `roadmap/STATE.md`에 있습니다. 로봇의 모델(RT-1, OpenVLA, π0, GR00T)은 돌려 보지 않았습니다.
- **main의 변경:** PR 13~30의 테마와 밝기, 브라우저 Python 실행, 자동 완성, 터미널 출력, 16장 페이지가 claude.ai의 사이트에도 처음 들어갔습니다. GitHub Pages에는 2026-12-27까지 이미 들어가 있었습니다.
- **이어지는 곳:** 「함께 보기」 49개를 더했습니다(모두 530개). 교안 `learn4`의 50, 61, 62쪽에 「고쳐 읽기」 넷을 더했습니다.
- **빌드의 조건:** 수업 저장소는 `9c1ec82`에서 읽었습니다. 교안 그림과 MuJoCo 파일은 `gh-pages` 브랜치에서 꺼내 썼습니다(`git archive origin/gh-pages`).
- **검사:** `test_site.py` 143,946개, `test_decks.py` 77,364개, `test_preview.js` 78개, `roadmap/test_roadmap.py` 18,749개를 통과했습니다. `check_site.js`는 `ch19`와 `nn`을, `ui/check/controls.js`는 두 페이지와 첫 화면의 조작 부품 1,640개를 1280픽셀과 400픽셀, 밝은 화면과 어두운 화면에서 보았고 실패가 없습니다. 다른 페이지는 이번에 브라우저로 다시 보지 않았습니다. claude.ai의 보기 화면에서 새 기능(브라우저 Python 실행, 테마)이 도는지는 확인하지 못했습니다.
- **게시:** claude.ai의 사이트는 판 62(`1798493375-6ba8`, 2026-12-28T21:29Z)입니다. 파일 126개(80 MiB)를 두 번에 나누어 보냈습니다. claude.ai가 매기는 번호는 63까지 갔고, 다음 판은 64로 적습니다. 올라간 487개 파일의 sha256이 모두 `out/`과 같습니다. GitHub Pages는 main에서 게시하므로 이번에 바꾸지 않았습니다.

## 판 64: 트랜스포머, 생성 모델, 19장의 7절과 8절 (2026-12-29 KST, 감시 작업이 이어받은 클라우드 세션)

- **새 페이지 `transformer`** 「트랜스포머: 토큰에서 로봇의 정책까지」. 묶음 「딥러닝」에 있습니다. 교재 2권과 잇는 찾아가기 표와 강의 넷(토크나이저, 트랜스포머, GPT, ViT)입니다. 그림 27개, 문제 35개입니다.
- **새 페이지 `generative`** 「생성 모델: 잡음에서 로봇의 움직임까지」. 같은 묶음입니다. 찾아가기 표, 글마다 다른 글자와 방향을 견준 표, 강의 넷(VAE와 CVAE, DDPM, 흐름 맞추기, 한 단계로 만들기)입니다. 그림 28개, 문제 25개입니다.
- **페이지 `ch19`** 에 7절(스스로 해 보고 나아지는 VLA)과 8절(해 보기 전에 그려 보는 world model)을 더했습니다. 19장은 이제 여덟 절, 그림 78개, 문제 123개입니다. 로드맵의 강의 58개 가운데 38개가 우리 페이지에 있습니다.
- 세 페이지 모두 글을 쓰지 않은 쪽이 처음부터 끝까지 읽고 숫자를 다시 계산했습니다. 계산이 틀린 곳은 없었습니다. 넓게 말한 문장, 없는 자리로 가던 링크, 그림의 이름표를 고쳤습니다. 기록은 `roadmap/check/`와 `roadmap/STATE.md`에 있습니다. 로봇의 모델은 돌려 보지 않았습니다.
- **코드 실습:** 새 페이지의 파이썬 예제 열네 개가 모두 브라우저에서 돕니다. 원문이 PyTorch인 넷에는 NumPy나 표준 라이브러리로 쓴 예제를 붙였습니다(`decks/interactive/chapter_context.js`). 판 62의 `nn`과 `ch19`에서 돌지 않던 예제 셋도 이 판에서 돕니다.
- **이어지는 곳:** 「함께 보기」 57개를 더했습니다(모두 587개).
- **시험을 고친 것:** `roadmap/test_roadmap.py`가 이제 우리 페이지 사이의 링크가 가리키는 자리까지 봅니다. `rebuild_all.py`는 장 페이지를 먼저 만들고 `roadmap/`을 그다음에 만듭니다.
- **검사:** `test_site.py` 148,510개, `test_decks.py` 77,386개, `test_preview.js` 78개, `roadmap/test_roadmap.py` 21,693개를 통과했습니다. 공개본도 문제없이 만들어집니다(페이지 56개, 파일 496개). `check_site.js`는 페이지 넷(`generative`, `ch19`, `transformer`, `nn`)과 교안 `learn4`를, `ui/check/controls.js`는 네 페이지와 첫 화면의 조작 부품 2,792개를 1280픽셀과 400픽셀, 밝은 화면과 어두운 화면에서 보았고 실패가 없습니다.
- **게시:** claude.ai의 사이트는 판 64(`1798497959-01b1`, 2026-12-28T22:45Z)입니다. 파일 124개(80 MiB)를 두 번에 나누어 보냈습니다. claude.ai가 매기는 번호는 65까지 갔고, 다음 판은 66으로 적습니다. 올라간 491개 파일의 sha256이 모두 `out/`과 같습니다. GitHub Pages는 main에서 게시하므로 바꾸지 않았습니다.

## 판 66: 로드맵의 나머지 강의 스물, 페이지끼리의 비교 (2026-12-29 KST, 감시 작업이 이어받은 클라우드 세션)

- **장 페이지 열의 「더 알아보기」.** 2, 3, 4, 5, 7, 8, 9, 11, 12, 13장의 용어집 앞에(2장은 끝에) 절 하나씩을 더했습니다. 로드맵의 남은 강의 스무 개에서 그 페이지에 없던 부분만 넣었습니다. 이미 있는 것은 그 자리로 가는 링크로 두었습니다. 이제 강의 58개가 모두 우리 페이지에 있습니다. 페이지의 `source`는 `roadmap/out/<장>.html`입니다.
  - 2장(vectors-matrices, transforms), 3장(forward-kinematics, inverse-kinematics), 4장(mujoco-sim), 5장(ros2-basics), 7장(ros2-control), 8장(probability, derivatives, kalman-filter), 9장(camera-geometry, hand-eye-calibration, lidar-perception), 11장(lidar-slam, particle-filter, visual-slam), 12장(pid-control), 13장(motion-planning, trajectory-generation, path-planning)
  - 모든 절은 글을 쓰지 않은 쪽이 처음부터 다시 읽고 숫자를 따로 계산했습니다. 기록은 `roadmap/check/`와 `roadmap/STATE.md`에 있습니다.
- **길잡이 줄.** 더한 절은 긴 페이지의 끝에 있습니다. 그래서 본문의 절 끝에 「더 알아보기」와 이어지는 부분의 제목을 한 줄로 두었습니다(`roadmap/more/<장>.md`의 `pointers:`).
- **본문에서 고친 곳.** 확인하다가 원래 본문에서 틀리거나 빠진 것을 찾았습니다.
  - 9장: 고정한 카메라의 손눈 보정에는 손의 포즈를 뒤집어 넣어야 합니다. 그대로 넣으면 오류 없이 1m쯤 틀립니다.
  - 12장: 모서리를 둥글린 궤적도 시간을 늘려야 팔꿈치가 덜 흔들립니다(과제 1의 답).
  - 13장: Nav2의 기본 제어기는 Lyrical에서 MPPI입니다. 교안의 DWB는 예전 판의 기본값입니다.
  - 4장: 공이 0.043m밖에 튀지 않던 까닭(두 모양의 `solref`를 평균함)을 풀었고, 무거운 공이 더 깊이 들어간다는 말을 고쳤습니다.
- **페이지끼리의 비교.** 페이지마다 따로 썼기 때문에, 셋이 주제를 나누어 56개 페이지를 서로 견주고(로봇 소프트웨어, 학습, 기하와 역학), 찾은 24건을 다른 쪽이 하나씩 반박해 보았습니다. 모두 남았고 고쳤습니다. 실제 팔에 관한 것이 넷입니다. LeRobot은 팔에 연결할 때 토크를 껐다 켭니다. 원격 조작은 두 팔을 같은 자세로 두고 시작합니다. 손목 회전은 서보의 한계가 막아 주지 않습니다. SO-101에는 비상 정지 버튼이 없습니다. 기록은 `workflow/handover/codex-1214/lessons/cross/`에 있습니다.
- **용어 페이지.** 용어가 어디에 나오는지를 새 페이지까지 넣어 다시 셌습니다. 「아직 안 씀」이 14개에서 6개로 줄었습니다.
- **화면.** 굵은 글씨 안의 짧은 수식이 줄을 바꿔 따로 서던 것을 장 페이지와 그림 풀이 페이지 열넷에서 고쳤습니다.
- **코드 실습:** 장 페이지 열의 파이썬 예제 459개(더한 절의 것과 본문의 것)가 모두 브라우저에서 돕니다(`portal/test/published_examples.mjs`).
- **이어지는 곳:** 「함께 보기」가 650개가 되었습니다. 교안의 「고쳐 읽기」는 basics1 49쪽과 50쪽, vision2 43쪽과 44쪽, navi3 112쪽을 더했습니다.
- **빌드와 시험을 고친 것:** `turbo.json`의 두 묶음이 자기 결과만 캐시에 둡니다. `roadmap/check/look.js`가 장 페이지도 봅니다. `fig3d/check/check_fig3d.js`는 수식이 다 그려지기를 기다리고, 시작하지 않은 그림으로 돌아갑니다.
- **검사:** `test_site.py` 151,602개, `test_decks.py` 77,483개, `test_preview.js` 78개, `roadmap/test_roadmap.py`를 통과했습니다. 공개본도 문제없이 만들어집니다(페이지 56개, 파일 496개). `check_site.js`는 바뀐 페이지 서른셋과 첫 화면을 1280픽셀과 400픽셀, 밝은 화면과 어두운 화면에서 일곱 묶음으로 나누어 보았고 실패가 없습니다. 링크는 928번 눌러 따라가 보았습니다. 13장의 3차원 그림 열둘은 네 화면에서 모두 켜지고 돌아갑니다(`check_fig3d.js`). `ui/check/controls.js`는 바뀐 페이지 모두에서 실패가 없습니다. 이 검사는 정해진 포트를 써서 둘을 함께 돌릴 수 없습니다.
- **게시:** claude.ai의 사이트는 판 66(`1798510029-fd5d`, 2026-12-29T02:07Z)입니다. 파일 45개(26.2 MiB)를 한 번에 보냈고, 올라간 491개 파일의 sha256이 모두 `out/`과 같습니다. claude.ai가 매기는 번호도 66입니다.
- **GitHub Pages:** 판 66을 올릴 때는 바꾸지 않았습니다. 학습자의 말(2026-12-29 11시 25분쯤)에 따라 PR 31을 `main`에 합치고 그 병합 커밋에서 공개본을 만들어 올립니다. 페이지 56개, 교안 61개, 파일 496개입니다. 2026-12-27의 공개본과 견주면 새 파일이 여섯(`nn`, `transformer`, `generative`와 그 미리 보기), 바뀐 파일이 124개이고 빠지는 파일은 없습니다. 게시한 커밋은 `gh-pages`의 마지막 커밋 제목에 있습니다.
- **판 66 뒤에 브랜치에만 있는 것:** 학습자가 12월 28일의 진도를 직접 확인해 주어서(「학습과 현장 4일차_Simple.pdf」 75~128쪽) 색인의 그날 글과 18장, 19장 줄의 글을 고쳤습니다. 줄을 더하지는 않았습니다. 바뀐 파일은 `index.html`과 `preview.json` 둘이고, claude.ai에는 다음 판에 함께 올립니다.
