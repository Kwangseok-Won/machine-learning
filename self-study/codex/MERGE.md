# Codex 변경 병합 기록 (codex-1214, 단계 codex:merge)

2026-12-14 15:56에 시작해 2026-12-15 11:30쯤 마쳤습니다. 커밋과 게시는 하지 않았습니다. 둘 다 메인 세션의 일입니다.

경로 줄임: `SP` = `self-study`, `R` = `SP/robotics`, `SITE` = `SP/site`, `DECKS` = `SP/decks`, `CI` = `R/course-index`, `CODEX` = `SP/codex`, `COURSE` = `C:/opt/sesac/robotics`.

## 1. 무엇을 합쳤나

- Codex의 커밋 `e0f6159`입니다. 부모는 `c6dbf42`이고 origin/main에는 `1fee2fc`로 들어가 있습니다. 파일 73개를 건드립니다. 새 파일 24개, 바뀐 파일 49개이고, 그 가운데 33개는 빌드 결과인 `SITE/out`입니다.
- `git diff c6dbf42 e0f6159 -- self-study`에서 `SP/HANDOFF.md`와 `SITE/out`을 뺀 패치(파일 39개: 새 파일 17개, 바뀐 파일 22개)를 2026-12-14 15:58에 `git apply --3way`로 한 번 적용했습니다. 29개는 그대로 들어왔고 10개가 충돌했습니다. 이 패치는 다시 적용하면 안 됩니다. `DECKS/figures.json`이 있으면 이미 적용된 것입니다.
- `SITE/out`은 받지 않고 이 브랜치의 원본에서 다시 만들었습니다. `SP/HANDOFF.md`에 Codex가 더한 여섯 줄은 메인 세션이 옮깁니다(8절).
- Codex가 출발한 `c6dbf42`는 사이트에 7장까지만 있던 때입니다. 이 브랜치는 그 뒤로 판 45까지 갔습니다(8~13장, `dwa`, 시험 대비, `hbkb`, 교안 40개, 절로 가는 링크의 착지 코드). 그래서 Codex의 기능이 Codex가 본 적 없는 페이지에도 붙습니다. 6절의 브라우저 검사가 그 자리를 봅니다.

## 2. Codex가 더한 것

| 파일 | 내용 |
| --- | --- |
| `R/intro/ch1.html`, `ch2.html` | 새 자습 페이지 둘입니다. 1장 로봇과 피드백 제어(1~3차시), 2장 좌표계와 회전(4~5차시). 짧은 본문, 막대 입력 위젯(1장 둘, 2장 하나), 접어 둔 확인 문제(1장 넷, 2장 셋), 교안 쪽 링크(각 다섯)가 있습니다. |
| `R/intro/study.css`, `assets.json` | 두 페이지의 스타일과 보조 파일 목록입니다. |
| `R/glossary/glossary.html` | 새 페이지 용어집입니다. 여섯 묶음에 용어 40개(한국어, 영어, 약어, 한두 문장의 뜻, 관련 단원 링크)와 찾기 칸이 있습니다. |
| `DECKS/figures.json` | 교안 12개의 118쪽을 3D 모델 38종에 잇는 표입니다(쪽마다 장면 이름, 제목, 설명). |
| `DECKS/examples.json` | 교안 13개의 239쪽에 붙는 코드 예제입니다(언어와 코드). 216개의 코드에 한글이 있습니다. |
| `DECKS/interactive/viewer.jsx`, `Scenes.jsx`, `MoreScenes.jsx`, `Geometry.jsx`, `Kinematics.jsx`, `Mechanics.jsx`, `Rotations.jsx` | React Three Fiber로 그리는 3D 실습입니다. 화면에 들어온 그림만 만들고, 끌기와 방향키로 돌리고, 장면마다 막대 입력과 읽기 줄과 초기화 단추가 있습니다. 묶으면 `SITE/out/decks/figures.js`(1,224,705바이트)가 됩니다. |
| `DECKS/interactive/editor.js` | CodeMirror 6 편집기입니다. 코드 블록 위에 코드 편집, 복사, 원래대로 단추를 답니다. 묶으면 `SITE/out/editor.js`(699,461바이트)가 됩니다. |
| `DECKS/interactive/package.json`, `package-lock.json` | 빌드 설정입니다(React 19.3.1, @react-three/fiber 9.8.2, three 0.187.0, esbuild 0.28.2). 잠금 파일의 패키지 71개는 모두 registry.npmjs.org에서 sha512와 함께 옵니다. |
| `DECKS/decks_site.py` | 슬라이드 보기에 3D 실습 칸(교안 그림 옆, 교안 확대 단추), 접힌 코드 예제, 쪽마다의 링크, 머리의 실습 목록을 넣습니다. 슬라이드 줄의 축소판에 3D 표지를 답니다. |
| `DECKS/test_decks.py`, `DECKS/.gitignore` | 실습과 예제의 검사, 교안 폴더를 정하는 환경 변수 `ROBOTICS_DOCS`, `node_modules` 제외입니다. |
| `CI/gen_data.py`, `build.py` | 1장과 2장의 자습 링크, PDF 없이 자습 링크만 새로 고치는 `--study-links`, 이 PC의 절대 경로에 기대지 않는 경로 읽기입니다. |
| `R/day2/page/*` | 3장 로컬 실행판에 편집기를 붙입니다(`page.template.html`, `serve.py`, `page.js`, `style.css`). `web_files.json`의 `from`이 상대 경로가 됩니다. |
| `SITE/nav.py` | 막대의 이전, 위로, 다음 단추와 맨 위로 단추, 그림이 없을 때 축소판 자리에 글을 두는 처리, 단원 링크의 스타일입니다. |
| `SITE/anchors.py`, `build_site.py` | 단원 제목 뒤의 `#` 링크(`link_units()`), 코드가 있는 페이지에 `editor.js` 걸기, `publish_files.json`의 `from`을 `site/` 기준 상대 경로로 쓰기입니다. |
| `SITE/pages.json` | 페이지 `ch1`, `ch2`, `glossary`의 기록과 `day2`, `ch6`, `ch7`, `linalg`의 한 줄 설명 고침입니다. |
| `SITE/test_site.py`, `README.md` | 새 단추와 1장, 2장의 검사 아홉 줄, 빌드 방법을 적은 절입니다. |
| `CI/course-index.html`, `data.json`, `R/day2/page/kinematics.html`, `SITE/anchors.json`, `publish_files.json`, `SITE/out/**` | 빌드 결과입니다. |
| `SP/HANDOFF.md` | 기록 세 줄입니다(8절). |

## 3. 충돌한 파일 열 개와 해결

원칙은 둘입니다. 빌드 결과는 이 브랜치 쪽을 고른 뒤 다시 만듭니다. 원본은 두 쪽을 다 살립니다.

| 파일 | 해결 |
| --- | --- |
| `SITE/nav.py` | 공통 스크립트의 같은 자리에 두 쪽이 코드를 더했습니다. Codex의 맨 위로 단추와 그림 없음 처리를 먼저 두고, 이 브랜치의 착지 코드(판 41의 따라가기, 판 44의 착지)를 그 뒤에 그대로 두었습니다. `nav_html()`에는 Codex의 인자 `deck_order`가 더해졌습니다. |
| `SITE/build_site.py` | 사이트 안 링크 고쳐 쓰기는 이 브랜치의 것(`ARTIFACT` 정규식과 `split_address`)을 두었습니다. 페이지 주소가 `<색인 주소>#<key>` 꼴인 페이지를 Codex의 주소 맞대기는 찾지 못하기 때문입니다. Codex의 `link_units()` 호출과 `editor.js` 걸기, 보조 파일 경로 읽기, 상대 경로 `from`은 넣었습니다. 주 페이지 머리는 이 브랜치의 것입니다. Codex가 더한 meta 둘은 이 브랜치의 뼈대 `MAIN_SKELETON`에 이미 있습니다. |
| `DECKS/decks_site.py` | 두 쪽을 다 넣었습니다. 이 브랜치의 고친 글 접기와 글만 옮긴 교안, Codex의 3D 실습과 코드 예제와 쪽 링크입니다. 맞물린 곳은 둘입니다. 이 교안에서 찾기가 읽는 글은 `pre:not([data-lang])`으로 골라 예제 코드가 검색에 섞이지 않게 했습니다. 쪽 링크는 글만 옮긴 교안의 쪽에도 달았습니다. |
| `DECKS/test_decks.py` | Codex의 검사와 `ROBOTICS_DOCS`를 넣었습니다. 슬라이드 줄과 실험실 블록을 보는 페이지 표 `SOURCES`는 이름으로 적은 이 브랜치의 표(`team` 포함)에 `ch1`, `ch2`를 더했습니다. Codex의 표는 묶음 장별 자습의 합류한 페이지를 모두 넣는데, 이 브랜치의 그 묶음에는 실험실 블록이 없는 8~13장과 `depth`, `dwa`가 있습니다. |
| `CI/gen_data.py` | Codex의 1장, 2장 자습 링크와 `--study-links`를 넣었습니다. `UPDATED`는 2026-12-14, 마지막 수업일 `LAST_CLASS_DAY`는 이 브랜치의 2026-12-09입니다. 페이지의 빌드 파일은 사이트의 페이지 목록(`pages.json`의 `source`, `SP` 기준 상대 경로)에서 읽고, 목록에 없는 페이지만 게시 기록의 `file`로 갑니다. Codex가 없앤 절대 경로와 이 브랜치의 게시 기록을 함께 둔 것입니다. |
| `CI/build.py` | 한 줄입니다. 이 브랜치의 키 목록에 `ch1`, `ch2`를 더했습니다. |
| `CI/course-index.html`, `CI/data.json`, `SITE/anchors.json`, `SITE/publish_files.json` | 빌드 결과입니다. 이 브랜치 쪽을 고르고 다시 만들었습니다. |

## 4. 충돌 없이 들어온 뒤 고친 것

- `SITE/pages.json`, 주소: Codex는 세 페이지의 `url`을 `./ch1/index.html` 꼴로 적었습니다. 따로 서는 artifact가 없는 페이지의 규칙대로 `<색인 주소>#<key>`로 바꿨습니다.
- `SITE/pages.json`, 읽는 순서(2026-12-15): Codex의 목록에서 `glossary`는 `ch7` 뒤, `wiki` 앞이었습니다. 이 브랜치는 `ch7` 뒤에 `ch8`이 이어지므로, 병합 결과에서 용어집이 7장과 8장 사이에 끼었습니다. 막대의 다음 단추가 7장에서 용어집으로 갔습니다. `glossary`를 제 묶음 참고 자료의 맨 앞(`wiki` 앞)으로 옮겼습니다. `SITE/test_site.py`에 검사 둘을 더했습니다. 묶음이 흩어지지 않았는지, 모든 막대의 이전과 다음이 목록의 이웃이고 위로가 주 페이지인지 봅니다. 고치기 전의 목록은 첫 검사에서 떨어집니다.
- `SITE/pages.json`, 한 줄 설명(2026-12-15): Codex가 고친 넷 가운데 `day2`, `ch6`, `ch7`을 이 브랜치의 문장으로 되돌렸습니다. Codex의 문장은 엔드 이펙터, 프레임 트리, 캘리브레이션, 제어 루프라고 썼습니다. 그 페이지들은 손끝, 좌표계 나무, 눈금 보정, 제어 고리라고 쓰고, 용어 기준(`SP/hbkb/terms.json`)도 그쪽입니다. Codex의 문장은 첫 등장의 영어 병기도 뺐습니다. `linalg`는 Codex의 문장을 두었습니다.
- `DECKS/decks_site.py`, 슬라이드 줄의 3D 표지(2026-12-15): Codex는 표지를 축소판 그림 위 오른쪽 아래에 겹쳐 그렸습니다. `SITE/check_site.js`는 축소판을 교안 그림과 화소로 견줍니다(한계 10). 표지가 겹친 축소판은 점수가 8쯤 올라, 4장의 mujoco 17쪽이 밝은 화면 9.94, 어두운 화면 11.25였습니다. 2026-12-14의 실패 여덟 개가 모두 이것입니다. 표지를 그림 아래, 쪽 번호 줄의 오른쪽 끝으로 옮기고 색을 막대의 테마 색으로 바꿨습니다. 검사는 그대로입니다. 고친 뒤 가장 나쁜 축소판은 5.66입니다.
- `CODEX/inventory.py`(이 단계가 쓴 도구): 수업 저장소의 커밋을 `5a0a40f`로 고정했습니다. 2026-12-15 10:26에 수업 저장소가 `84266b6`으로 갔고(`src/15-manipulation` 추가), 그 HEAD로 읽으면 4장 교안 mujoco 40쪽의 접촉 반복문이 15장의 새 파일에 속한 것으로 잡혔습니다.

## 5. 다시 만든 것

순서대로입니다. 2026-12-15 11:22의 마지막 실행은 모든 결과 파일 430개가 직전과 바이트까지 같았습니다.

1. `DECKS/interactive`: `npm ci`(2026-12-14, 패키지 46개 설치), `npm run build`. 두 묶음 파일은 돌릴 때마다 같은 바이트입니다. (2026-12-22 덧붙임: 지금은 `SP`에서 `pnpm install --frozen-lockfile`, `pnpm build`입니다. `tooling.md` 6절.)
2. `CI`: `gen_data.py`, `build.py`(`course-index.html` 328,410바이트). `gen_data.py`는 교안 폴더의 새 PDF 때문에 그대로는 멈춥니다(8절). 임시 도구가 그 PDF들을 메모리에서만 폴더 검사에서 빼고 돌렸습니다. `gen_data.py`는 고치지 않았습니다.
3. `DECKS/decks_site.py`: 슬라이드 보기 40개.
4. `R/day2/page`: `build.py`, `build.py --web`.
5. `SITE`: `anchors.py`(`ch1` 9개, `ch2` 7개, `glossary` 46개), `see_also.py`(306개), `build_site.py`(모든 페이지).
6. `CODEX/inventory.py`: `inventory.json`.

`SITE/out`은 이제 게시된 판 45보다 앞서 있습니다. 판 45와 견주면 새 파일 7개와 바뀐 파일 75개입니다(`SITE/STATE.md`의 마지막 절).

## 6. 시험과 검사

| 이름 | 결과 |
| --- | --- |
| 병합 상태 | 풀리지 않은 경로 없음. 충돌 표지 없음. Codex가 더한 원본 파일은 모두 Codex의 것과 같고, 바뀐 파일에서 빠진 Codex의 줄은 3절과 4절에 적은 것뿐입니다. |
| `SITE/test_site.py` | 84,244개, ALL CHECKS PASSED |
| `DECKS/test_decks.py` | 교안 폴더의 사본(새 PDF 없음)을 `ROBOTICS_DOCS`로 주면 37,294개, ALL CHECKS PASSED. 그대로 돌리면 한 개 실패(새 PDF 12개, 8절) |
| `R/day2/page`의 `node test_math.js` | 83 passed |
| 페이지 시험 | `R/ch13/page/test_page.js`, `SP/dwa/test_dwa.js`, `SP/depth/test_depth.js`, `SP/fig3d/test_fig3d.js`, `SP/hbkb/page/test_page.py`, `SP/midterm/test_midterm.py`, `SP/exercise/page/test_page.py`, `R/lab/test_lab.js`: 모두 ALL CHECKS PASSED. `R/ch4/page/test_widgets.js`: all passed |
| `gen_data.py --study-links` | 전체 빌드 뒤에 돌리면 `data.json`이 바뀌지 않음 |
| ruff | 병합한 Python 파일에 새 지적 없음. `gen_data.py`의 둘은 병합 전에도 있던 것 |
| `node SITE/check_site.js <임시 폴더> ch1 ch2 glossary day2 ch4 ch13 --decks=basics1,urdf,ros2 --strips=sample` | 2026-12-15 10:21~10:45, ALL CHECKS PASSED. 사이트 안 링크 276개, 새 탭 링크 6개, 슬라이드 줄 84개, 축소판 1,052개, 화소 비교 252번, 실험실 파일 링크 268개. 스크린숏은 1280 px와 400 px, 밝게와 어둡게를 모아 보았습니다. 한 줄 설명을 되돌린 뒤의 마지막 빌드는 주 페이지와 `glossary`, 보기 `ros2`로 한 번 더 돌렸고 ALL CHECKS PASSED입니다. |
| `CODEX/check/fig_editor_check.js`(이 단계가 쓴 검사, SwiftShader, 포트 11000~11099): 3D 실습과 편집기 | 54개 통과. 보기 basics1 11쪽과 urdf 12쪽, 1280 px와 400 px: 그림이 그려지고, 입력이 없으면 화면이 그대로이고, 막대가 읽기 줄과 그림을 바꾸고, 방향키가 그림을 돌리고, 초기화가 되돌립니다. 보기 ros2 5쪽(Python)과 urdf 8쪽(XML): 편집기가 열리고, 친 글이 들어가고, 수정본 복사가 클립보드에 넣고, 원래대로가 되돌립니다. 콘솔 오류는 없습니다. |
| `CODEX/check/merge_extra_check.js`(이 단계가 쓴 검사, 같은 포트): 두 쪽이 만나는 자리 | 83개 통과. Codex가 본 적 없는 페이지의 편집기(13장, 8장, 팀프로젝트, 400 px의 13장과 4장): 코드 블록마다 단추가 붙고 출력 블록에는 붙지 않으며, 편집과 복사와 원래대로가 되고, 가로 스크롤이 없습니다. 맨 위로 단추와 착지 코드(4장 `#s15`, 13장 `#s18`): 절에 선 뒤 단추를 누르면 맨 위로 가서 머물고, 목차를 누른 직후에 눌러도 맨 위로 가서 머물며, 그 뒤의 목차 링크는 제 절에 섭니다. |
| `SITE/measure_toc.js` | 4장과 13장의 목차 링크, 네 크기: clicks 40, misses 0. Codex의 세 페이지의 차시 줄과 단원 `#` 링크, 네 크기: clicks 48, misses 0 |
| `SITE/measure_land.js` | 다른 페이지에서 절로 오는 링크 일곱 개(주 페이지에서 1장 2차시, 용어집에서 2장 5차시, 1장에서 용어집의 자유도, 5장에서 `hbkb#m-ch5`, 1장의 위로 단추, 보기 basics1의 위로 단추, 13장 `#s18` 바로 열기), 두 크기, 두 번씩: landings 28, misses 0, missing 0 |
| `SP/guide/check_robotics.py` | FAIL 12줄. 이 단계의 범위 밖입니다(8절). |

## 7. 검토 단계가 볼 것

페이지 검토(`R/intro`, `R/glossary`)에:

- 용어 기준과 다른 낱말이 있습니다. bias는 기준이 치우침인데 세 페이지는 바이어스라고 씁니다(1장 한 번, 2장 네 번, 용어집은 표제어와 두 번). 용어집의 표제어 엔드 이펙터는 3장 페이지의 손끝과 다릅니다. 용어집의 DH 파라미터 항목은 영어 이름의 두 사람 이름 사이에 줄표(en dash)를 씁니다.
- 세 페이지의 수와 사실(1장의 오차 수치, 용어집의 뜻풀이)이 교안과 원고와 수업 코드에서 왔는지는 이 단계가 보지 않았습니다.
- 세 페이지의 코드 블록은 1장과 2장에 하나씩이고, 그 코드에 한글은 없습니다.
- `SITE/pages.json`의 한 줄 설명 넷(4절)과 새 페이지 셋의 설명도 읽어 주십시오.

그림과 편집기 검토(`DECKS/figures.json`, `DECKS/interactive`, `DECKS/examples.json`)에:

- 그림이 있는 보기는 열 때마다 콘솔에 경고 한 줄을 냅니다. "THREE.Clock: This module has been deprecated. Please use THREE.Timer instead."입니다. three 0.187.0에서 @react-three/fiber 9.8.2가 `THREE.Clock`을 쓰기 때문입니다. 오류는 아닙니다. `SP/fig3d`는 같은 까닭으로 three를 0.182.0에 묶어 두었습니다. 묶음을 0.182.0으로 내릴지 둘지는 그 단계가 정합니다.
- 장면의 읽기 줄에 나오는 수(예: basics1 11쪽의 개루프 0.309 m, 폐루프 0.226 m)는 Codex의 장면 코드가 계산합니다. 교안의 수와 맞는지는 보지 않았습니다.
- `DECKS/figures.json`과 `DECKS/examples.json`의 내용은 Codex가 쓴 그대로입니다. 예제 239개 가운데 216개의 코드에 한글이 있습니다. `CODEX/inventory.json`이 예제마다 수업 저장소(`5a0a40f`)의 파일을 맞대 놓았습니다. 151개가 맞고, 40개는 가장 가까운 파일만 있고, 48개는 없습니다.
- 편집기는 이제 8~13장과 팀프로젝트 페이지의 조각 코드에도 붙습니다. 6절의 검사는 페이지마다 블록 하나를 눌러 보았습니다. 13장은 한글 이름의 수업 코드를 그대로 보여 주므로 편집기에도 한글 코드가 뜹니다.
- 묶음 파일의 크기는 그림 1.22 MB(그림이 있는 보기 12개만), 편집기 0.70 MB(페이지 16개와 보기 13개)입니다.

## 8. 남은 문제와 메인 세션에 넘기는 것

- 교안 폴더 `COURSE/docs`에 표에 없는 PDF가 12개 있습니다. 2026-12-11의 SLAM 둘(이 실행의 kit:slam12가 넣습니다)과, 2026-12-15 10:01과 10:51에 들어온 열 개(`학습과현장-1일차.pdf`, `학습과현장-1일차_추가 자료.pdf`, `학습과현장-2일차.pdf`~`5일차.pdf`, `현장으로-1일차.pdf`~`4일차.pdf`)입니다. 뒤의 열 개는 어느 단계도 넣지 않습니다. `DECKS`나 `EXCLUDED_PDFS`에 들어갈 때까지 `gen_data.py`, `gen_decks.py`가 멈추고 `test_decks.py`가 한 개 실패합니다. 이 단계는 임시 도구로만 비켜 갔습니다.
- 수업 저장소가 2026-12-15 10:26에 `84266b6`(manipulation, `src/15-manipulation` 28개 파일과 docs 2개)으로 갔습니다. 이 실행의 지시문이 말하는 `5a0a40f`는 이제 HEAD가 아닙니다.
- `SP/guide/check_robotics.py`가 12줄로 실패합니다. 13장과 14장, 수업일에 관한 줄은 전부터 있던 것이고, 새로 생긴 것은 자습 페이지 메모, 1장과 2장의 자습 링크, 영문 코드 폴더입니다. `SP/guide`는 이 단계의 범위 밖입니다.
- `SITE/publish_files.json`의 `from`은 이제 `site/`에서 본 상대 경로입니다. 게시할 때 절대 경로는 `site/` 폴더에 붙여 만듭니다(`SITE/README.md`의 게시하는 법에 적었습니다). `R/day2/page/web_files.json`의 `from`은 그 페이지 폴더 기준입니다.
- PR #4(병합 커밋 `eda6e95`)는 이 브랜치의 `dd7e4ac`를 main에 넣었습니다. 2026-12-15에 이 단계가 고친 것(4절)은 그 뒤의 일이고 아직 커밋되지 않았습니다.
- Codex가 `SP/HANDOFF.md`에 더한 것은 제목 "2026-12-12~13 로봇 수업 자습서"와 세 줄입니다. `SP/HANDOFF.md`의 절 "Codex 작업 인계, 한글 코드를 영어로, 12/11 SLAM 보충: codex-1214" 안에 "Codex가 남긴 기록"으로 옮기면 맞습니다. 두 곳은 지금과 다릅니다. Codex가 확인했다는 수(사이트 13개 페이지, 교안 15개)는 3주 전 사이트의 것입니다. "이번 변경의 배포 대상은 GitHub 저장소"라는 말은 Codex 쪽의 사정이고, 이 브랜치의 사이트는 artifact로 게시합니다.
- 브라우저 검사 둘은 `CODEX/check/`에 두었습니다. `node fig_editor_check.js <빈 임시 폴더>`, `node merge_extra_check.js <빈 임시 폴더>`로 돌리고, 마지막 줄이 `ALL CHECKS PASSED`입니다. 사이트를 먼저 빌드하고, 다른 브라우저 검사와 겹치지 않게 하나씩 돌립니다. 그림 묶음의 three 판을 바꾸면 앞의 것을 다시 돌려 보면 됩니다.
- 나머지 임시 도구와 기록은 스크래치 폴더 `c1214/codex-merge`에 있습니다(다시 만드는 순서 `tools2/rebuild.sh`, 새 PDF를 메모리에서 비키는 `tools/gen_data_skip_slam.py`, 측정 결과 `measure/`). 컴퓨터를 다시 켜면 지워질 수 있습니다.

## 9. 사이트에 합류 (2026-12-22, 단계 site:join)

이 병합으로 들어온 것과 그 뒤의 단계가 고친 것을 모두 사이트에 넣고 다시 만들었습니다. 바뀐 파일과 검사는 `SITE/STATE.md`의 "codex-1214의 site:join"에 있습니다. 게시는 다음 단계 site:publish가 합니다.

- **세 페이지:** 1장과 2장은 수업 색인의 "자습 세트"와 장별 자료에, 용어집은 "그 밖의 자료"에 있습니다. 용어집은 그때까지 색인에 없었습니다. 1장과 2장에서 나가고 들어오는 함께 보기 19개, 용어집과 `hbkb`를 잇는 함께 보기 7개, 1장과 2장의 바깥 참고 링크 9개를 더했습니다. 예상문제 181~200번도 이제 1장과 2장의 절로 갑니다.
- **묶음 파일:** 5절의 명령은 이제 `SP`에서 `pnpm install --frozen-lockfile`, `pnpm build`입니다. three는 0.182.0입니다(`tooling.md`, `review-figures.md`). `SITE/out/decks/figures.js`는 1,254,606바이트, `SITE/out/editor.js`는 700,273바이트입니다. 보기 42개가 모두 오류 없이 뜹니다.
- **7절의 물음:** 낱말과 사실은 `review-pages.md`가, 그림과 읽기 줄의 수와 `THREE.Clock` 경고는 `review-figures.md`가, 예제의 한글 코드는 `examples.md`가 답하고 고쳤습니다.
- **8절에서 풀린 것:** 표에 없던 PDF 가운데 SLAM 교안 둘은 교안 키트에 들어왔고(kit:slam12), 나머지는 `EXCLUDED_PDFS`에 이유와 함께 적혀 있어 `gen_data.py`가 멈추지 않습니다. `gen_data.py`는 수업 저장소와 PDF가 없는 기계에서도 돕니다.
- **8절에서 남은 것:** `SP/guide/check_robotics.py`는 그대로입니다. 사다리를 다시 낼 때 고칩니다.
- **Codex의 `DECKS/figures.json`에 새 꼴 둘:** `scene` 말고 `fig3d`(13장 페이지의 3차원 그림)와 `link`(장 페이지의 그림이나 실습으로 가는 줄)가 생겼습니다(`DECKS/README.md`의 "움직이는 그림과 코드 예제").
