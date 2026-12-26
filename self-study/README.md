# 로봇 자습서 웹 앱

이 폴더에서 기존 자습서와 교안을 함께 검색하고 학습한 위치를 저장할 수 있습니다. [기존 정적 사이트](site/README.md)와 GitHub Pages도 계속 쓸 수 있습니다. 두 판 모두 같은 자습서 원본과 실습 코드를 사용합니다.

## 시작하기

Node.js 24, pnpm 12.26.0, Python 3.12 이상과 uv가 필요합니다. Python 명령 이름이 `python3`인 환경에서는 아래의 `python`을 `python3`로 바꿉니다. 저장소의 `self-study/`에서 실행합니다.

```sh
pnpm install --frozen-lockfile
python -B app_tools/prepare.py
pnpm portal:build
pnpm portal:start
```

[학습 홈](http://127.0.0.1:3000/)을 엽니다. 처음 준비할 때는 교안 그림과 Pyodide 등을 내려받고 전체 링크를 검사하므로 몇 분 걸립니다. 다음부터는 `pnpm portal:start`로 엽니다. 개발 중에는 준비 명령 다음에 `pnpm portal:dev`를 씁니다. 두 서버를 함께 끝내려면 Ctrl+C를 누릅니다.

- 실행 명령이 `api/` 전용 환경에 패키지를 설치하고 Alembic으로 테이블을 만든 뒤 FastAPI와 Next.js를 시작합니다. 기본 포트는 각각 8000과 3000입니다. 기존 머신러닝 프로젝트의 Python 환경에는 설치하지 않습니다.
- `/read/ch1#s2`처럼 단원 주소를 공유할 수 있습니다. 교재 상단에서 노트를 적고 **노트 저장**을 누릅니다. 마지막 읽은 위치와 학습 완료 표시는 따로 기록됩니다. 검색은 Ctrl+K 또는 ⌘+K로 엽니다.
- **최근 학습**에서 자료명이나 노트를 검색하고 미완료, 완료, 북마크, 노트가 있는 자료를 골라 볼 수 있습니다. 표의 열 제목을 누르면 정렬 순서가 바뀝니다. 장별 그래프는 마지막으로 읽은 위치를 보여 줍니다. 완료 여부는 교재에서 직접 표시합니다.
- **실습실**에서 **장별 Python 실습**을 누르면 1~20장의 실습을 고를 수 있습니다. 예를 들어 [16장 실습](http://127.0.0.1:3000/read/ch16#python-practice)에서 비용 가중치를 바꾸고 선택한 입력을 비교합니다. 각 장의 첫 실습은 로봇이나 외부 데이터 없이 실행할 수 있습니다. 3장 기구학 실행판과 실습 노트북도 그대로 쓸 수 있습니다.
- 자습서와 교안의 Python 예제에서 **Python 실행**을 누릅니다. **코드 편집**으로 값을 바꾸고 **수정본 실행**을 누릅니다. `input()`을 쓰는 예제는 **표준 입력과 실행 안내**에 값을 한 줄씩 적습니다. 발췌문은 **함께 실행하는 준비 코드 보기**에서 변수와 가져올 모듈을 확인할 수 있습니다. **브라우저 예제 실행**은 ROS 2, 실제 장치, MuJoCo Python, PyTorch 등이 필요한 원문 옆에 표시한 별도 예제를 실행합니다. **원문으로 실습**을 누르면 원문을 편집기로 불러옵니다. 실습 노트북에서 **예제로 모두 실행**은 빈칸을 채우거나 오류를 고친 예제를 사용합니다. **모두 실행**은 기존 방식으로 실행하므로 원본의 오류가 그대로 나타날 수 있습니다. 3D 실습과 코드 예제를 고르면 원래 교안의 해당 쪽을 엽니다. 전체 화면이 필요하면 교재 오른쪽 위의 새 탭 단추를 씁니다. 코드는 브라우저 안에서 실행됩니다. 페이지 권한을 가지므로 확인한 코드만 실행하세요. 편집한 코드는 새로고침 전에 복사해 두세요.
- 같은 브라우저의 쿠키로 학습 기록을 찾습니다. 계정이나 기기 간 동기화 기능은 없습니다. 개인 메모는 서버의 SQLite 파일에 평문으로 남습니다. 쿠키를 지우면 다시 연결할 수 없습니다. 기존 사다리 등 각 교재 안에서 관리하는 실습 기록은 계속 브라우저에 남습니다. [저장 위치와 초기화 방법](api/README.md)을 확인하세요.

## 데이터 실습

웹 앱의 [데이터 실습](http://127.0.0.1:3000/?view=data)에서 한 가지를 고릅니다. 각 장의 상단과 실습실에도 입구가 있습니다. 실습에서 **본문**을 누르면 수업의 예제나 그래프가 있는 곳으로 돌아갑니다. 기존 진도와 학습 기록은 계속 교재 단위로 계산합니다.

| 장 | 확인할 내용 |
| --- | --- |
| 8장 | 과정 잡음의 분산을 바꾸고 칼만 필터의 추정값이 새 거리를 따라가는 속도를 봅니다. |
| 9장 | 영상에서 네 개의 bounding box를 같이 움직여 IoU를 비교합니다. Point Cloud에서는 높이 구간을 골라 남은 점의 개수를 확인합니다. |
| 10장 | 합성 인물의 관절 17개 중 하나를 골라 영상 좌표와 주석의 거리를 확인합니다. |
| 11장 | 같은 두 스캔에서 초기 방향 오차를 30°와 90°로 바꿉니다. ICP의 반복 횟수와 최종 방향 오차를 비교합니다. |
| 12장 | 비례 이득을 바꾸며 제어기가 요구한 토크와 실제 토크가 달라지는 시점을 찾습니다. |
| 14장 | 속도에 따라 순수 추종(Pure Pursuit)에서 앞을 보는 거리(lookahead distance)와 경로 추종 오차를 비교합니다. |
| 18장 | DAgger의 데이터 수집 5회에서 수업 기록과 재현 기록을 성공률과 횟수로 비교합니다. |

- 실습 화면은 외부 서비스 없이 열립니다. [CloudCompare](https://github.com/CloudCompare/CloudCompare)에서 PLY를 열거나 [CVAT](https://cvat.ai/)에서 ZIP을 가져오려면 [실습 파일 안내](app_tools/vision/README.md)를 따릅니다. [CloudCompare 개요](https://en.wikipedia.org/wiki/CloudCompare)에서 지원하는 작업도 살펴볼 수 있습니다.
- CVAT에서 내보낸 ZIP의 압축을 풉니다. **내 주석 비교**에서 1 MB 이하의 COCO JSON 또는 YOLO TXT를 선택합니다. 이름과 크기가 같은 예제 영상 한 장의 주석을 비교합니다. 이미지와 파일 내용을 서버에 보내지 않습니다. 탭을 새로 고치면 입력한 주석이 사라집니다.
- 9장의 기준은 OpenCV로 찾은 윤곽입니다. 10장의 기준은 3D 관절을 정면에 투영한 값입니다. 한 장의 연습 자료로 모델의 검출 성능을 일반화할 수 없습니다.
- 8·12·14·18장 원본을 바꾸면 `node app_tools/experiments/generate.mjs`로 그래프 수치를 다시 만듭니다. 11장은 기존 ICP 자료를 직접 읽습니다. 9·10·11장의 이미지와 주석, PLY 재생성 방법은 [실습 파일 안내](app_tools/vision/README.md)에 있습니다.

## 교재를 바꾸는 방법

1. [사이트 제작 절차](site/README.md)에 따라 원본을 고치고 해당 페이지를 다시 만듭니다. 기존 정적 페이지의 JS와 CSS만 묶을 때는 `pnpm build`를 씁니다.
2. `python -B app_tools/prepare.py`로 공개 범위, 파일 해시, 페이지와 단원 링크를 확인하고 앱용 복사본을 만듭니다. [준비 과정](app_tools/README.md)에 캐시와 교안 그림을 갱신하는 방법이 있습니다.
3. 앱을 다시 빌드하고 시작합니다. 앱은 `site/pages.json`, `site/anchors.json`, `site/public.json`, 교안 검색 자료와 예제 목록을 읽습니다. 원본 HTML과 앱의 `public/course/`를 직접 고치지 않습니다.

## 검사

```sh
pnpm test
pnpm --filter study-portal check
pnpm format:check
pnpm api:lint
uv run --directory api --locked python export_openapi.py --check
python -B app_tools/test_prepare.py
python -B app_tools/vision/test_exports.py
uv run --directory api --locked pytest -q
```

별도 터미널에서 앱을 실행한 상태로 아래 검사를 실행합니다. 이미 설치한 Chromium을 쓸 때는 첫 줄을 건너뛰고 `BROWSER_EXE`에 실행 파일 경로를 지정합니다. 검사는 새 브라우저 세션을 사용합니다. 테스트 기록을 분리하려면 앱을 시작하기 전에 `STUDY_DB_PATH`에 테스트 전용 파일의 절대 경로를 지정합니다.

```sh
pnpm --filter study-portal exec playwright install chromium
pnpm --filter study-portal test:browser
```

### GitHub Pages 배포 확인

[공개 색인](https://kwangseok-won.github.io/machine-learning/)에 배포가 반영된 뒤 `self-study/`에서 다음 명령을 실행합니다. 위와 같이 Chromium을 준비합니다. 인터넷 연결이 필요하고 로컬 앱을 시작할 필요는 없습니다.

```sh
pnpm --filter study-portal test:pages
```

검사는 `site/public.json`의 공개 주소에서 자습 세트 1~20장 링크를 차례로 클릭합니다. 3장은 `day2/`로 연결됩니다. 각 장에서 Python 실습을 펼치고 처음 제공된 코드를 실행합니다. 실행기가 작업을 마친 뒤 예시 출력과 실제 출력을 비교합니다. 실패한 장의 번호와 주소는 로그에서 확인할 수 있습니다.

공개된 모든 코드 예제와 노트북은 아래 명령으로 검사합니다. GitHub Actions에서 **Pyodide course exercises**를 직접 실행하면 같은 공개 주소에서 실습 예제와 노트북 원문을 각각 검사합니다. PR에서는 변경된 페이지를 임시 서버로 검사합니다.

```sh
node portal/test/published_examples.mjs
node portal/test/published_notebooks.mjs
```

첫 검사는 각 실행 버튼을 누르고 장별 예시 출력, 채점 결과, 그림 파일과 예외 유형을 확인합니다. 두 번째 검사는 수정 예제가 있는 노트북에서 **예제로 모두 실행**을 선택합니다. 원문 그대로의 오류와 네트워크 셀 건너뛰기를 확인하려면 두 번째 명령에 `--original`을 붙입니다. 개별 재검사에는 명령 뒤에 페이지 경로(`ch8`, `decks/py4`) 또는 노트북 이름(`2026-09-23`)을 붙입니다.

## API와 자동 검사

- API를 고치면 `self-study/`에서 `pnpm api:generate`를 실행합니다. FastAPI가 [명세](api/openapi.json)를 만들고 Hey API가 `portal/lib/generated/`에 Zod 검증 코드를 생성합니다. 화면의 TypeScript 타입은 이 코드에서 추론합니다. 메모 등 일부 필드만 바꾸는 요청에는 나머지 필드가 들어가지 않습니다. [API 문서](api/README.md)에 0.2.0의 오류 응답 변경을 적었습니다.
- [Study app checks](../.github/workflows/study-quality.yml)가 PR에서 명세와 생성 코드의 일치 여부, Spectral 규칙, API 동작, 화면 빌드를 확인합니다. 기준 브랜치에 명세가 있으면 oasdiff로 호환성을 비교합니다. Schemathesis 검사는 임시 데이터베이스를 씁니다. 교재 사본 준비와 Chromium 검사는 GitHub Actions에서 직접 실행할 때 추가됩니다.
- 앱과 API, 준비 도구를 바꾸는 PR은 제목을 Conventional Commits 형식으로 씁니다. 예를 들어 `feat(study): 학습 기록 검색 추가`입니다. 로컬에서는 `pnpm exec commitlint --last`로 마지막 커밋을 검사합니다. Git 훅을 설치하지 않습니다.
- [의존성 검사](security/README.md)는 CycloneDX 목록을 만들고 형식을 검사합니다. OSV-Scanner는 매주 한 번 또는 수동 실행으로 공개 보안 권고를 확인합니다.

## 기술 선택과 운영 범위

| 역할 | 적용한 기술과 선택 이유 |
| --- | --- |
| 화면과 검색 | Next.js App Router와 TypeScript를 사용합니다. 각 교재는 같은 출처의 프레임에서 엽니다. 교재마다 다른 수식, 미리 보기, 내비게이션과 실습 스크립트가 독립적으로 동작합니다. 검색은 서버가 공개 자료의 제목, 단원, 교안 본문과 코드 예제에서 찾습니다. |
| 기록 화면 | TanStack Table로 정렬과 필터를 처리합니다. 그리드 엔진을 추가하지 않고 장별 읽은 위치는 CSS 막대로 표시합니다. TanStack Query가 학습 기록을 관리합니다. Query Devtools는 개발 모드에서만 표시합니다. 요청은 브라우저의 fetch로 보내고 페이지를 나갈 때도 저장하도록 keepalive를 사용합니다. |
| 기록 | FastAPI, Pydantic, SQLAlchemy, SQLite와 Alembic으로 입력 검증과 저장, 스키마 변경을 한 곳에서 처리합니다. TypeScript에서 직접 쿼리하지 않아 Drizzle과 관련 Zod, ESLint 플러그인은 쓰지 않습니다. Uvicorn으로 직접 실행합니다. |
| 데이터 시각화 | [D3.js](https://d3js.org/)의 d3-array, d3-scale, d3-shape로 위치, 축과 선을 계산합니다. React가 화면을 그립니다. [소스](https://github.com/d3/d3)와 [개요](https://en.wikipedia.org/wiki/D3.js)를 참고하세요. |
| 도움말 | [Floating UI](https://floating-ui.com/docs/react)의 `@floating-ui/react-dom`이 창 가장자리에 맞게 도움말 위치를 정합니다. 자세한 설명은 클릭과 터치로 열고 Esc로 닫습니다. 교재 내부의 기존 링크 미리 보기는 유지합니다. |
| 3D와 물리 실습 | React Three Fiber와 Three.js로 로봇과 교안의 3D 그림을 그립니다. 로봇 모델은 WebGL을 쓸 수 없으면 정지 그림으로 표시합니다. [Babylon.js](https://www.babylonjs.com/)도 웹 3D 엔진입니다. [코드](https://github.com/BabylonJS/Babylon.js)와 [개요](https://en.wikipedia.org/wiki/Babylon.js)를 검토했습니다. 현재 실습에서는 렌더링 역할이 겹쳐 기존 엔진을 유지합니다. 물리 실습에는 MuJoCo를 쓰므로 Rapier를 더하지 않았습니다. 대규모 지형을 다루는 실습이 없어 Cesium도 제외했습니다. |
| 코드와 교안 | CodeMirror는 기존 편집 기능을 맡습니다. Pyodide는 사용자가 실행할 때 필요한 Python 패키지를 브라우저로 불러옵니다. 교안은 기존 페이지 그림과 교정된 텍스트를 사용합니다. PDF 원본을 공개하거나 PDF.js로 다시 그릴 필요가 없습니다. |
| 작업 공간 | 기존 pnpm, Turborepo, EditorConfig, Prettier와 Tailwind 정렬 플러그인, npm-check-updates 설정을 유지합니다. 앱의 CSS는 교재 안의 Tailwind CSS와 분리했습니다. Next.js와 Turbo의 사용 통계 전송은 실행 명령에서 끕니다. |

라이브러리를 배포하는 작업이 없어 bump-everywhere와 커밋 훅을 추가하지 않았습니다. 의존성을 갱신할 때 `.ncurc.json`의 호환성 제한을 지키고, 필요하면 `pnpm dlx update-browserslist-db@latest`를 실행한 뒤 잠금 파일 변경과 브라우저 검사를 확인합니다.

서버는 기본적으로 로컬에서만 열립니다. 외부 서비스에 올릴 때는 HTTPS와 접근 제어를 제공하는 프록시, 영구 저장소와 백업, 사용자 데이터 삭제 정책이 필요합니다. `STUDY_HOST`는 웹 서버의 바인딩 주소입니다. API는 루프백 주소를 유지하고 웹 앱이 `/api/`를 전달합니다. HTTPS에서는 `STUDY_COOKIE_SECURE=1`을 설정합니다. GitHub Pages에는 이 API를 올릴 수 없습니다.
