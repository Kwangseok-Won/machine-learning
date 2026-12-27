# 교안 3D 그림과 코드 편집기

사이트의 슬라이드 보기와 자습서에 들어가는 세 파일을 만드는 패키지입니다. `self-study/`의 pnpm 작업 공간(workspace)에 속합니다.

- `site/out/decks/figures.js`: 교안 쪽 옆의 3D 그림입니다. React Three Fiber로 그립니다. 어느 쪽에 어떤 장면이 붙는지는 `decks/figures.json`이 정하고, `decks/decks_site.py`가 슬라이드 보기에 그림 자리를 넣습니다.
- `site/out/editor.js`: 코드 블록 위의 편집기입니다(CodeMirror 6). 슬라이드 보기와 코드가 있는 자습 페이지가 씁니다.

- `site/out/python_worker.js`는 Python 전용 Web Worker입니다. 첫 실행 전까지 Pyodide를 불러오지 않습니다. 실행을 중지하면 워커를 종료하고 다음 실행에서 새로 시작합니다.

## 파일

- `viewer.jsx`: 그림 틀입니다. 캔버스, 끌기와 방향키 회전, 초기화 단추, 막대 입력, 읽기 줄이 여기 있습니다.
- `Scenes.jsx`: 장면 목록과 장면마다의 막대 입력입니다. 장면 자체는 `Geometry.jsx`, `Kinematics.jsx`, `Mechanics.jsx`, `MoreScenes.jsx`, `Rotations.jsx`에 있습니다.
- `Formula.jsx`: 읽기 줄의 수식입니다. 페이지에 MathJax가 있으면 그것으로 조판합니다. 없으면 사이트와 같은 MathJax 3.2.2를 수식이 화면에 가까워질 때 불러옵니다. 그 전과 불러오지 못했을 때는 평문 수식이 보입니다.
- `editor.js`는 코드 편집기입니다. `practice.js`는 Python 예제의 실행 단추, 표준 입력과 실행 결과를 관리합니다.
- `completions.js`는 편집할 때 언어별 키워드와 현재 문서의 이름을 제안합니다. Python 라이브러리의 자주 쓰는 항목은 실행 전에도 제안하도록 목록으로 관리합니다. MJCF와 URDF 모델은 `model_xml.js`의 스키마를 사용합니다. 입력 중에 자동으로 뜨는 후보는 `Ctrl+Space`나 자동 완성 버튼으로 다시 볼 수 있습니다.
- `terminal.js`는 텍스트 출력을 읽기 전용 xterm.js로 보여 줍니다. 실행기가 관리하는 원문은 채점과 인쇄에 그대로 사용합니다. 화면 폭에 따라 줄을 다시 나누며 출력이 18줄을 넘으면 세로로 스크롤할 수 있습니다. 스크롤 버퍼가 가득 차면 전체 원문을 표시합니다.
- `python_worker.js`에서 `practice.py`를 읽어 임시 디렉터리에서 예제를 실행합니다. 같은 폴더의 보조 모듈도 수정본을 사용합니다. 출력은 64,000자, 그림은 최대 4장입니다. 코드 실행이 30초를 넘기면 워커를 종료합니다. 실행기를 준비하는 시간은 별도로 최대 3분입니다.
- `recorded.json`: 그림이 되짚는 MuJoCo 실행 기록입니다. `tools/record_scenes.py`가 쓰고, 손으로 고치지 않습니다. 그 스크립트는 수업의 MuJoCo(4.0.1)가 있는 Python으로 돌리고, 사용법은 파일 첫머리에 있습니다.
- `tools/licenses.mjs`, `licenses/`: 묶음에 든 패키지의 저작권 표시와 라이선스를 모아 `site/licenses.txt`를 씁니다. 묶음을 실제로 만들어 보고 든 패키지를 찾으므로 빠지는 것이 없습니다. npm 꾸러미에 라이선스 파일이 없는 것과 묶음 밖의 것(MuJoCo, 실험실 zip의 three.js와 글꼴, `ui.css`의 Tailwind CSS, shadcn/ui, Lucide)은 `licenses/`에 저장소의 파일을 두었습니다.
- `test/scenes.test.js`: 읽기 줄의 숫자와 수식을 교안과 수업 실행의 값과 견줍니다. `Scenes.jsx`를 esbuild로 메모리 안에서 묶어 Node에서 돌립니다.

## 코드와 터미널의 테마

`code_theme.js`에서 CodeMirror와 xterm.js가 함께 쓰는 색을 정합니다. System은 기기 설정을 따릅니다. Light, Dark, Black, Catppuccin을 고르면 해당 색을 유지합니다. Black과 Catppuccin은 어두운 모드에서 색상표만 바뀔 수 있으므로 `data-theme`과 `data-palette`를 모두 확인합니다.

- `editor_theme.js`가 읽기와 편집에 같은 문법 강조 규칙을 적용합니다. 현재 줄, 줄 번호, 커서, 선택 영역, 자동 완성 목록도 테마에 맞게 표시합니다. 편집기를 열어 둔 채로 테마를 바꿔도 편집 기록을 유지합니다.
- `terminal.js`는 출력의 ANSI 16색과 오류 메시지를 구분합니다. 읽기 전용 터미널에 초점이 있을 때만 커서가 보입니다. 왼쪽 번호는 출력의 원래 줄을 따릅니다. 긴 줄이 다음 줄로 넘어가면 이어지는 부분의 번호는 비웁니다. 번호는 복사하거나 채점하는 출력에 포함되지 않습니다.
- `pnpm test`에서 글자와 선택 배경을 포함한 색상 조합의 명암비가 4.5 대 1 이상인지 확인합니다. `node portal/test/published_terminal.mjs`는 Chromium에서 실제 Python 예제를 실행하고 각 테마의 색, 선택 영역, 줄바꿈과 출력 원문을 확인합니다. 로컬 공개본은 `COURSE_URL`로 지정합니다.

## 3D 그림의 테마

System은 기기의 밝은 화면과 어두운 화면 설정을 따릅니다. Light, Dark, Black, Catppuccin을 선택하면 그림의 배경, 격자, 좌표축, 눈금과 글자도 함께 바뀝니다. 축의 방향은 모든 테마에서 x는 빨강, y는 초록, z는 파랑입니다. 다른 슬라이드로 스크롤했다가 돌아오면 막대 입력값과 시점이 유지됩니다. 초기화를 누르면 두 값이 모두 처음 상태로 돌아갑니다.

`Geometry.jsx`는 좌표축과 보조선을 그릴 때 장면의 조명에 따라 색이 달라지지 않도록 합니다. `test/scenes.test.js`에서 배경과의 명암비를 확인합니다. 글자는 4.5 이상, 좌표축과 주 격자는 3 이상입니다. 보조 격자는 주 격자와 구분하며 명암비는 1.5 이상입니다.

사이트를 빌드한 뒤 `self-study/`에서 아래 명령을 실행하면 Playwright의 Chromium으로 교안 45쪽의 WebGL 화면을 검사합니다. 테마마다 배경과 축, 보조선의 색을 확인하고 화면을 벗어났다가 돌아와도 시점과 입력값이 유지되는지 확인합니다.

```bash
NODE_PATH="$PWD/portal/node_modules" node decks/interactive/test/scene_themes.mjs
```

## Pyodide 자동 완성

`runtime_names.py`는 실행이 끝날 때 모듈과 객체에서 이름과 종류만 모읍니다. 예를 들어 `import numpy as vectors`와 `points = vectors.array([1, 2])`를 실행한 뒤 `vectors.`나 `points.`를 입력해 보세요. 배열 속성 `shape`와 메서드 `reshape`가 후보에 나타납니다.

- 자습서와 교안은 예제마다 목록을 따로 둡니다. 노트북은 같은 IPython 커널에서 실행한 셀끼리 목록을 공유합니다. 실행 전에는 기존 CodeMirror 후보와 자주 쓰는 라이브러리 목록을 사용합니다.
- 후보를 만들 때 함수를 실행하거나 `property`, `__dir__`, `__getattr__`을 호출하지 않습니다. 따라서 동적으로 계산되는 속성이나 `make_robot().` 같은 표현식의 결과는 조회하지 않습니다. 결과를 변수에 담아 실행한 뒤 변수 이름 뒤에 점을 찍어 보세요.
- 실행당 최상위 이름은 최대 256개입니다. 공개 멤버는 `robot.arm.move`처럼 두 단계까지 확인합니다. 응답 크기를 제한하기 위해 경로는 최대 64개, 전체 이름은 최대 2,048개까지 수집합니다.
- 공통 워커, 포털의 3장 실행기, 노트북 커널이 같은 수집기를 사용합니다. 수집기를 고치면 아래 명령으로 세 경로를 다시 빌드합니다. 노트북은 저장소에 있는 페이지에서 셀과 출력을 읽습니다.

```bash
# self-study/
pnpm --filter robotics-slide-figures build
python -B robotics/day2/page/build.py
python -B exercise/page/build_notebooks.py --from-pages
python -B site/build_site.py notebooks1 notebooks2 notebooks3 notebooks4 notebooks5
python -B -m unittest discover -s decks/interactive/test
python -B site/test_practice.py
python -B exercise/page/test_notebooks.py --from-pages
node exercise/page/test_notebooks.js
# Run against GitHub Pages or set COURSE_URL to a local site root with a trailing slash.
node portal/test/published_completions.mjs
```

## 명령

`self-study/`에서 돌립니다.

```bash
pnpm install --frozen-lockfile   # 처음 한 번, 그리고 pnpm-lock.yaml이 바뀐 뒤
pnpm build                       # site/out/decks/figures.js, site/out/editor.js, site/out/python_worker.js (site/ui의 site/out/ui.css도 함께)
pnpm test                        # 마지막 줄: OK: <개수> checks
pnpm --filter robotics-slide-figures run licenses   # site/licenses.txt. 패키지나 판이 바뀐 뒤에 돌립니다. pnpm test가 최신인지 봅니다
pnpm format                      # Prettier로 정리합니다. pnpm format:check는 검사만 합니다
pnpm --filter robotics-slide-figures run build --outdir=<빈 폴더>   # site/out 대신 다른 폴더로 빌드
```

- `pnpm build`와 `pnpm test`는 Turborepo로 돌고, 입력이 같으면 캐시(cache)에서 결과를 되살립니다. 캐시는 `self-study/.turbo/`에 있고 지워도 됩니다.
- 원본을 고친 뒤에는 `pnpm format`, `pnpm format:check`, `pnpm test`를 차례로 돌립니다.
- 빌드한 뒤에는 `decks/decks_site.py`와 `site/build_site.py`로 사이트를 다시 만듭니다(`site/README.md`).
