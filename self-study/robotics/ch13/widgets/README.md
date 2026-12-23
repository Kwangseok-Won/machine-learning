# 13장 2D 실습 (widgets)

13장 페이지(경로 계획(path planning))에 들어가는 2D 실습 다섯 개의 소스입니다. 실행 codex-1214의 단계 ch13:widgets가 2026-12-15에 만들었습니다. 빌드 단계는 없습니다. 브라우저가 ES 모듈(ES module)을 그대로 읽습니다. 페이지에 넣는 방법과 검사한 숫자는 `../interactive/BUILD-widgets.md`에 있습니다.

## 실습 다섯 개

| 키 | 모듈 | 들어갈 절 | 수업 코드 |
|---|---|---|---|
| rule | `rule.js` | s16-2 | `u_wall_scene.decide`, `b01_trapped.py` |
| search | `search.js` | s17-5 | `grid_search.search`, `b05_grid_search.py`, `b07_heuristic.py` |
| forces | `forces.js` | s18-2 | `potential_field.negative_gradient`, `b08_potential.py` |
| trapezoid | `trapezoid.js` | s19-3 | `time_parameterization.trapezoidal_profile`, `b14_trapezoid.py`, `lab19a_trapezoid.py` |
| timing | `timing.js` | s19-4 | `time_parameterization.stop_and_go_trajectory`, `lab19b_shortcut.py` |

## 파일

- `loader.js`: 페이지가 한 번 읽는 모듈입니다. 자리 `<div class="widget ch13w" data-widget="<키>">`가 화면에서 약 600px 안으로 들어오면 그때 그 실습의 모듈과 데이터를 읽습니다(IntersectionObserver). 그 전에는 아무것도 읽지 않습니다.
- `models.js`: 수업 함수를 같은 연산 순서로 옮긴 계산만 담습니다(DOM 없음). 이름은 영문판 `en/13-path-planning`의 이름을 따릅니다.
- `ui.js`: 공통 부품입니다. 입력, SVG 그림, 차트, ㄷ자 장면, 테마 색, 줄인 움직임(reduced motion), 실습 CSS를 담습니다. 그림은 담는 칸의 너비에 맞춰 CSS 픽셀로 그리고, 너비가 바뀌면 다시 그립니다(ResizeObserver). 그래서 400px 화면에서도 글자가 11px 아래로 줄지 않습니다.
- `rule.js`, `search.js`, `forces.js`, `trapezoid.js`, `timing.js`: 실습 하나씩입니다. 각각 `mount(place)`를 내보냅니다.
- `places.json`: 페이지에 넣을 자리 HTML(제목, 번호 붙은 단계, 대체 문단)과 들어갈 절, 페이지가 읽을 파일 목록(`runtime_files`)입니다. `html` 필드는 `node check/make_places.js`가 다른 필드에서 다시 만듭니다.
- `data/`: `gen_data.py`의 출력입니다. 실습이 읽는 것은 `search_map.json`과 `timing.json` 둘뿐입니다. `ref_*.json`과 `labcopy.json`은 테스트가 읽습니다. `ref_potential.json`은 3D 보기(fig3d)의 퍼텐셜 그림과 함께 쓸 기준 파일입니다.
- `gen_data.py`: 수업 코드를 scratch 사본에서 돌려 `data/`를 씁니다.
- `test_widgets.js`: Node 테스트입니다. 묶음마다 검사 수를 찍고, 마지막 줄은 `ALL CHECKS PASSED`입니다.
- `check/check_widgets.js`: 다섯 실습을 모두 담은 시험 페이지를 scratch 폴더에 만들고 headless Edge로 검사합니다. `check/places_html.js`와 `check/make_places.js`는 자리 HTML을 만듭니다.
- `package.json`: `"type": "module"`입니다. Node가 이 폴더의 `.js`를 ES 모듈로 읽게 합니다.

## 데이터 다시 만들기

수업 저장소는 읽기 전용입니다. `src/13-path-planning`을 HEAD에서 scratch 폴더로 꺼내고, 그 사본으로 돌립니다.

```bash
git -C C:/opt/sesac/robotics archive HEAD src/13-path-planning | tar -x -C <scratch>/class
PYTHONIOENCODING=utf-8 PYTHONDONTWRITEBYTECODE=1 <python> -X utf8 gen_data.py \
    --code <scratch>/class/src/13-path-planning --scratch <빈 scratch 폴더> \
    [--lab-zip <실험실 zip 사본>] [--lab-html <실험실 html 사본>]
```

- `<python>`은 numpy, scipy, matplotlib, mujoco가 있는 Python 3.14입니다. 수업 `uv.lock`으로 만든 scratch 환경을 씁니다(`fig3d/README.md`에 만드는 법이 있습니다). 2026-12-15에는 13.8초 걸렸습니다.
- 스크립트는 코드를 `--scratch` 안에 두 번 복사합니다. `class`는 그대로이고, `patched`는 `팔공간.py`(arm_cspace.py)의 한 줄만 고칩니다: `개수 = int(np.ceil(np.linalg.norm(q2 - q1) / 간격)) + 1`의 나눗셈 뒤에 `- 1e-9`를 붙입니다. 교안의 숫자는 고친 사본에서 나옵니다. RRT 한 걸음(0.2rad)의 길이를 0.02로 나눈 값은 끝자리 오차 때문에 열에 넷쯤 10을 조금 넘고, 그때 검사점이 하나 늡니다. 씨앗 0의 가지 하나가 장애물을 0.005mm 파고드는데, 교안의 실행은 이 가지를 남겼고 이 컴퓨터의 고치지 않은 실행은 버립니다. 뽑는 자세(난수)는 두 실행이 같고, 이 가지 뒤로 나무가 달라집니다(`../notes.md` 0절의 "이 컴퓨터의 실행과 교안의 숫자", `../STATE.md`의 "검사 (ch13:check)"). 데이터의 `made.patched`는 이 한 줄을 영문판의 이름으로 적습니다.
- 실험실 사본(`C:/opt/sesac/robotics/mujoco_webasm/` 아래 zip과 html)은 scratch로 복사해서 넘깁니다. 주면 `labcopy.json`에 파일의 sha256, 가져온 매개변수 목록, 저장된 실행 출력을 적습니다.

## 검사

```bash
node test_widgets.js                          # 8365 checks, 마지막 줄 ALL CHECKS PASSED
node check/check_widgets.js <빈 scratch 폴더>    # headless Edge, 마지막 줄 ALL CHECKS PASSED
```

- `check_widgets.js`는 1280px과 400px, 밝은 테마와 어두운 테마에서 봅니다. 스크롤 전에 실습 파일을 읽지 않는지, 모두 붙는지, 콘솔 오류, 수식 오류, 가로 스크롤, 페이지보다 넓은 요소, 이름표 없는 입력, 10px보다 작은 SVG 글자를 봅니다. 이어서 포인터, 키, 버튼으로 실습을 움직여 읽음판의 숫자를 확인하고, 줄인 움직임에서는 재생이 끝으로 건너뛰는지 봅니다. 실습마다 스크린숏을 scratch 폴더에 남깁니다.
- Edge 디버깅 포트는 11600~11649, HTTP 포트는 11650~11699입니다. 포트가 겹치는 다른 Edge 검사와 동시에 돌리지 않습니다. 시험 페이지는 `robotics/ch12/page/style.css`(실행기 부분 제외)와 cdnjs의 MathJax를 씁니다.

## 지킬 것

- 모듈은 `eval`이나 `new Function`을 쓰지 않고, 같은 폴더의 파일만 상대 경로로 import합니다. 테스트가 확인합니다.
- 화면에 나오는 한국어는 합니다체로 짧게 씁니다. 줄표, 느낌표, 이모지를 쓰지 않습니다. 테스트가 모듈의 한국어 문자열과 `places.json`을 검사합니다.
- 숫자는 Python처럼 반올림합니다(`pyFixed`, 끝이 정확히 5이면 짝수 쪽). 수업 출력과 같은 글자가 나오게 하기 위해서입니다.
- 수업 코드나 데이터가 바뀌면 `gen_data.py`를 다시 돌리고 테스트를 돌립니다. `data/`의 파일은 손으로 고치지 않습니다.
