# 3차원 그림 키트 (fig3d/)

13장 경로 계획의 평면 그림 옆에 같은 내용을 3차원으로 세운 그림을 하나씩 두는 키트입니다. 학습자가 2026-12-08에 이렇게 요청했습니다. "joint space 및 potential field와 같은 figure 중에서 3차원으로도 표현할 여지가 있는 것은, r3f로 하나 더 생성해서 나란히 배치해 두었으면 좋겠다. 평면 그래프만 보면서 파악하기 힘듦". 실행 `site-1208b`의 단계 `fig:ch13`이 2026-12-08에 만들었습니다.

- 그림은 리액트 스리 파이버(React Three Fiber, r3f)로 그립니다. 빌드 단계가 없고, 컴포넌트는 JSX 없이 `React.createElement`로만 썼습니다. drei는 쓰지 않습니다.
- 그림의 숫자는 모두 수업 코드(`src/13-path-planning`, 커밋된 판)를 돌린 값입니다. 데이터와 평면 그림은 `../robotics/ch13/figures/gen_figures.py`가 만듭니다.
- 무엇을 돌렸는지, 교안의 숫자와 어디가 같고 다른지, 무엇을 뺐는지는 `../robotics/ch13/STATE.md`의 "fig" 절에 있습니다.

## 파일

| 파일 | 하는 일 |
| --- | --- |
| `fig3d.js` | 페이지에 넣는 스크립트 하나입니다. 그림 일곱을 모두 담고, 표시가 붙은 `div`를 찾아 그림을 띄웁니다. |
| `demo.html` | 그림 일곱을 평면 그림과 나란히 보여 주는 견본 페이지입니다. 13장 페이지가 이 틀을 따릅니다. |
| `test_fig3d.js` | 데이터 시험입니다(Node). 마지막 줄이 `ALL CHECKS PASSED`입니다. |
| `check/check_fig3d.js` | headless Edge 검사입니다. 마지막 줄이 `ALL CHECKS PASSED`입니다. |
| `../robotics/ch13/figures/data/<key>.json` | 그림마다의 데이터입니다. 모두 300KB 아래입니다(가장 큰 `potcut.json`이 145.6KB). |
| `../robotics/ch13/figures/img/<key>.png` | 옆에 두는 평면 그림입니다. `arm3.png`는 수업 코드 `b20_execute.py`가 그린 그림 그대로이고, 나머지 여섯은 `gen_figures.py`가 그렸습니다. 다섯은 수업 그림의 모양으로, `potcut.png`는 교안 57쪽 그림의 모양으로 그렸습니다. 교안 쪽을 잘라 쓴 그림은 없습니다. |

## 그림 일곱

교안은 모두 `path2`(추정과 제어 4일차 보충판)입니다.

| 키 | 차시 | 교안 쪽 | 3차원 그림 | 움직이는 것 |
| --- | --- | --- | --- | --- |
| `cspace` | 16 | 19~24, 71 | 두 링크 팔의 관절 공간 정사각형을 원기둥으로, 다시 고리(토러스, torus)로 접습니다. 곧은 선 가 → 나의 검사 점 94개(부딪힘 26개)와 PRM 경로 3.684rad가 함께 접힙니다. | 접기 막대와 단추 셋, 어깨 q₁와 팔꿈치 q₂ 막대, 자세 단추 넷, PRM 길 지도 보기. 면을 가리키거나 누르면 그 자세의 팔이 아래 작업 공간 그림에 나옵니다. |
| `potential` | 18 | 57~62, 65 | 퍼텐셜 U(x, y)를 높이로 세웠습니다. 벽 언덕 항은 3에서 잘랐고(벽에서 약 5cm 안), 공이 국소 최소점에서 멈추는 길을 그립니다. | 1장 규칙 길 보기 |
| `potcut` | 18 | 57, 61, 62 | 같은 퍼텐셜 면을 시작 (0, 1)과 목표 (3, 1)을 잇는 곧은 줄 y = 1에 세운 세로 커튼으로 자르고, 커튼 앞쪽 면을 잘라 냈습니다. 잘린 가장자리가 교안 57쪽의 곡선입니다(국소 최소점 (1.702, 1), 높이 0.907). 57쪽 그림의 창처럼 높이 4보다 높은 곳은 4에서 평평하게 잘랐습니다. 2026-12-08 실행 `p57-fig`가 더했습니다. | "평면 그림처럼 보기"(커튼 정면으로, 다시 누르면 처음 시점), 줄 y = c 막대(−0.5~2.5m, 0.05m 간격, 교안의 줄 1에 표시), "가로 단면 보기(x = 1.702)", "공 굴리기"와 시간 막대(`b08_potential.py`의 공, 0~6초) |
| `navfn` | 18 | 63~65 | 목표에서 잰 남은 거리(거리장)를 높이로 세웠습니다. 우묵한 곳이 없고, 내리막 길 60걸음 3.704m를 그립니다. | 시점만 |
| `bfs` | 17 | 34~36 | BFS 걸음 수를 칸마다 기둥 높이로 세웠습니다. | 물결 걸음 막대, 물결 퍼뜨리기 단추 |
| `inflate` | 16 | 16~18 | 가장 가까운 막힌 칸까지 거리 d(p)를 높이로 세우고 로봇 반지름 높이의 판을 겹쳤습니다. | 로봇 반지름 r 막대(0.05~0.5m). 통과 칸 수가 함께 바뀝니다. |
| `arm3` | 20 | 121, 122, 127, 130, 133, 134 | 세 관절 팔의 MuJoCo 실행 기록을 다시 움직입니다. 계획한 궤적과 한 번에 목표를 준 경우를 고릅니다. | 실행 기록 고르기, 재생, 시각 막대, 빠르기 |

모든 그림에 공통으로 있는 것은 이렇습니다. 끌어서 돌리기, 휠이나 두 손가락으로 크기 바꾸기, "처음 시점" 단추, 화살표 키와 +, - 키, 장면 안의 글자(눈금, 시작, 목표 같은 이름), 그림 아래의 설명 글입니다.

## 페이지에 넣는 법

1. `<head>`에 아래 "판과 주소"의 import map을 그대로 넣습니다. 한 페이지에 하나만 둡니다.
2. 그림 자리를 이렇게 씁니다. `data-fig`는 위 표의 키이고, `data-src`는 페이지에서 본 데이터 파일의 상대 주소입니다. 안의 `fig3d-fallback` 문장은 WebGL이 없거나 라이브러리를 받지 못할 때 그대로 남는 글입니다. 그림이 무엇을 보여 주는지 한두 문장으로 씁니다.

   ```html
   <div class="fig-pair">
     <figure class="fig-2d">
       <img src="../robotics/ch13/figures/img/cspace.png" width="840" height="750" alt="...">
       <figcaption>평면 그림: ...</figcaption>
     </figure>
     <div class="fig3d" data-fig="cspace" data-src="../robotics/ch13/figures/data/cspace.json">
       <p class="fig3d-fallback">이 자리의 3차원 그림은 WebGL을 쓰는 브라우저에서 보입니다. ...</p>
     </div>
   </div>
   ```

3. 페이지 끝에 `<script type="module" src="<이 폴더>/fig3d.js"></script>`를 한 번 넣습니다.
4. `fig-pair`는 화면 너비 900px 이상에서 두 칸으로 나란히, 그보다 좁으면 위아래로 놓입니다. 그림의 캔버스는 4:3이고 높이가 화면의 72%를 넘지 않으며, 400px 화면에 맞습니다.
5. 색 테마는 문서 뿌리의 `data-theme`(`light` 또는 `dark`)를 따르고, 없으면 기기 설정(`prefers-color-scheme`)을 따릅니다. 사이트의 `nav.py`가 쓰는 방식과 같습니다. 페이지가 테마를 바꾸면 그림도 바로 바뀝니다.
6. 스타일은 `fig3d.js`가 `<style id="fig3d-css">`로 한 번 넣습니다. 선택자는 `:where(.fig3d)` 아래에 있어서 페이지의 스타일이 언제나 이깁니다.

## 판과 주소

모두 cdn.jsdelivr.net의 `+esm` 묶음이고, 판을 고정했습니다. 판의 날짜는 npm 등록소의 게시 날짜이고, 모두 2026-12-08보다 2주 넘게 앞섭니다.

| 꾸러미 | 판 | 게시 |
| --- | --- | --- |
| react, react-dom | 19.3.1 | 2026-10-14 |
| @react-three/fiber | 9.8.2 | 2026-10-14 |
| three | 0.182.0 | 2025-12-10 |

```html
<script type="importmap">
{"imports": {
  "react": "https://cdn.jsdelivr.net/npm/react@19.3.1/+esm",
  "react-dom/client": "https://cdn.jsdelivr.net/npm/react-dom@19.3.1/client/+esm",
  "three": "https://cdn.jsdelivr.net/npm/three@0.182.0/+esm",
  "https://cdn.jsdelivr.net/npm/three@0.186.1/+esm": "https://cdn.jsdelivr.net/npm/three@0.182.0/+esm",
  "three/examples/jsm/controls/OrbitControls.js": "https://cdn.jsdelivr.net/npm/three@0.182.0/examples/jsm/controls/OrbitControls.js",
  "@react-three/fiber": "https://cdn.jsdelivr.net/npm/@react-three/fiber@9.8.2/+esm",
  "https://cdn.jsdelivr.net/npm/react@19.0.0/+esm": "https://cdn.jsdelivr.net/npm/react@19.3.1/+esm",
  "https://cdn.jsdelivr.net/npm/react@19.2.0/+esm": "https://cdn.jsdelivr.net/npm/react@19.3.1/+esm",
  "https://cdn.jsdelivr.net/npm/react@19.2.8/+esm": "https://cdn.jsdelivr.net/npm/react@19.3.1/+esm",
  "https://cdn.jsdelivr.net/npm/react@19.3.0/+esm": "https://cdn.jsdelivr.net/npm/react@19.3.1/+esm"
}}
</script>
```

- 아래 다섯 줄은 주소를 주소로 바꾸는 줄입니다. jsdelivr의 `+esm` 묶음은 의존 꾸러미를 각자 다른 판의 React 주소로 불러옵니다. its-fine 2.1.1은 `react@19.3.0`, react-use-measure 2.1.7은 `react@19.0.0`, zustand 5.0.15는 `react@19.2.8`, use-sync-external-store 1.6.0은 `react@19.2.0`을 부릅니다. 이대로 두면 React가 여러 벌 올라와 훅(hook)이 깨집니다. 그래서 넷을 모두 19.3.1 하나로 모읍니다. 실제로 받는 React 주소는 `react@19.3.1/+esm`, `react@19.3.1/jsx-runtime/+esm`, `react-dom@19.3.1/+esm`, `react-dom@19.3.1/client/+esm` 넷뿐이고, 검사가 이것을 확인합니다.
- r3f 9.8.2의 `+esm` 묶음은 `three@0.186.1/+esm`을 부릅니다. three는 r183부터 `THREE.Clock`을 쓰면 콘솔에 "THREE.Clock: This module has been deprecated" 경고를 냅니다. r3f 9.8.2가 `THREE.Clock`을 쓰므로 0.186.1에서는 그림마다 경고가 납니다. 그래서 three를 0.182.0으로 고정하고 r3f가 부르는 0.186.1 주소도 0.182.0으로 돌렸습니다. r3f가 쓰는 three의 이름 22개가 0.182.0에 모두 있고, 경고 없이 그립니다.
- 라이브러리는 첫 그림이 화면 가까이(250px) 올 때 동적 `import()`로 받습니다. 그림이 없는 페이지나 그림까지 내려가지 않은 방문에서는 아무것도 받지 않습니다.
- 강의 코드 실험실(`../robotics/lab/`)은 three 0.187.0을 씁니다. 한 페이지에 실험실 블록과 이 그림이 함께 있으면 three가 두 벌 올라옵니다. 둘은 서로 다른 장면을 그리므로 동작에는 문제가 없지만 내려받는 양이 늘어납니다. 13장에는 아직 실험실 블록이 없습니다.

## 사이트의 규칙(CSP)과 맞추기

- 스크립트는 페이지 안(import map), 사이트 자신의 파일(`fig3d.js`), `cdn.jsdelivr.net/npm/`에서만 옵니다.
- `fetch`는 사이트 자신의 파일(`data-src`의 JSON)에만 합니다. 그림 파일은 사이트 자신의 PNG이고, `data:` 주소의 그림은 쓰지 않습니다.
- 검사 `check_fig3d.js`는 페이지가 받은 모든 주소가 페이지 자신의 주소 아래나 `https://cdn.jsdelivr.net/npm/` 아래에 있는지 확인합니다.
- `demo.html`의 `<link rel="icon" href="data:,">`는 견본 페이지가 `favicon.ico`를 요청하지 않게 하는 줄입니다. 사이트 페이지에는 필요 없습니다.

## 보기 편하게 한 것

- 휠은 그림을 한 번 누르거나 키보드로 그림을 고른 뒤에만 크기를 바꿉니다. 그 전에는 휠이 페이지를 넘깁니다. 휴대폰에서는 세로로 끌면 페이지가 넘어가고, 가로로 끌면 그림이 돕니다(`touch-action: pan-y`).
- 그림을 고른 뒤 화살표 키로 돌리고 +, - 키로 크기를 바꿉니다. 막대와 단추는 모두 이름표가 있는 보통의 HTML 입력이라 Tab으로 옮겨 다닙니다.
- 기기에서 움직임 줄이기(`prefers-reduced-motion`)를 켜면 접기와 시점의 부드러운 움직임을 끄고 바로 바꿉니다.
- 화면 밖의 그림은 그리지 않습니다(r3f `frameloop`이 `never`). 화면 안에서도 바뀐 것이 있을 때만 다시 그립니다(`demand`).
- WebGL이 없으면 라이브러리를 받지 않고 `fig3d-fallback` 문장을 그대로 둡니다. 데이터나 라이브러리를 받지 못하면 "3차원 그림을 불러오지 못했습니다. 옆의 평면 그림이 같은 내용을 보여 줍니다."를 보이고 콘솔에 오류를 남깁니다.

## 면 자르기와 커튼(`potcut`)

`potcut`이 키트에 더한 것입니다. 다른 여섯 그림의 동작은 바뀌지 않습니다.

- 자르기: three.js의 자르는 면(clipping plane)을 씁니다. `ClipOn`이 `gl.localClippingEnabled`를 켜고, 면과 바닥 테두리의 재질이 `clippingPlanes`로 면 하나를 받습니다. 점 p는 `normal·p + constant ≥ 0`일 때 남습니다. 줄 y = c를 볼 때는 커튼의 카메라 쪽(y < c)을, 가로 단면을 볼 때는 x > 1.702 쪽을 잘라 냅니다. 시작, 목표, 멈춘 곳, 공의 표시는 0.1만큼 더 앞에서 잘라서 커튼 바로 앞의 표시가 남습니다.
- 커튼의 짙기: `CurtainFade`가 프레임마다 카메라 방향과 커튼 법선의 각에서 f = clamp((|cos| − 0.85) / 0.14, 0, 1)을 셉니다. 커튼(0.22 → 0.96), 눈금(0.35 → 0.9), 벽 띠(0.45 → 0.95)의 불투명도가 f를 따라 바뀝니다. 비스듬히 보면 커튼 뒤의 면이 비치고, 정면에서는 평면 그림처럼 바탕이 거의 가려집니다. 불투명도는 props로 넘기지 않고 재질에 바로 써서 React가 다시 그리지 않습니다.
- 그리는 순서: 커튼(`renderOrder` 1), 눈금과 띠(2), 테두리(3)를 모두 투명 재질(`depthWrite: false`)로 두어 같은 판 위에서 이 순서로 겹칩니다.
- 시점 옮기기: `CamMove`가 900ms 동안 easeInOutQuad로 옮깁니다. 바라보는 점은 곧게, 카메라는 그 점 둘레를 구면 좌표로(짧은 쪽 각으로) 돕니다. 움직임 줄이기를 켜면 바로 옮기고, 옮기는 중에 끌면 멈춥니다.
- 장면 글자의 자리: 정면 보기에서 글자가 곡선을 가리지 않게 둡니다. 국소 최소점과 "우묵한 곳"의 이름은 점의 왼쪽 아래(`belowLeft`), 정면의 시작 이름은 U 2.2 높이에 둡니다. 가로 단면에서 줄 y = c가 지나는 곳은 빈 동그라미만 그리고 이름은 그림 아래 글에 씁니다. 동그라미 옆에 둔 이름이 동그라미를 그리는 막대 값 50개 중 42개(1280px), 45개(400px)에서 단면 곡선을 가렸기 때문입니다. 줄이 팔 안을 지나거나 그곳의 높이가 4를 넘으면 동그라미를 그리지 않고 그림 아래 글이 그것을 말합니다. `check/check_fig3d.js`가 정면의 곡선 y = 1, y = 0.50의 곡선, 가로 단면(y = 0.80과 0.00)에서 이것을 봅니다.
- 키트 부품: `Stage`가 `ctlRef`(바깥에서 OrbitControls를 잡음), `onReset`("처음 시점" 뒤에 부름), `help`(도움말 줄 끝에 붙는 글)를 받습니다. `Range`는 `list`(datalist의 id)를 받습니다. 장면 글자의 클래스 `is-pre`는 줄바꿈을 지키고, 붙는 자리 `belowLeft`는 점 아래에 글을 두고 글의 오른쪽 끝을 점에 맞춥니다.

## 시험용 손잡이

- `window.__FIG3D_TEST__ = true`를 스크립트보다 먼저 두면 캔버스를 `preserveDrawingBuffer`로 만들어 검사가 픽셀을 읽을 수 있습니다. 보통 페이지에서는 켜지 않습니다.
- `window.__fig3d.views[<key>]`에 그림마다 `{el, canvas, ready, invalidate, api}`가 있습니다. `api`는 `cspace`의 `setFold(0~200)`, `setProbe(q1, q2)`, `bfs`의 `setWave(k)`, `inflate`의 `setRadiusCells(1~10)`, `passCount()`, `arm3`의 `setTime(초)`, `setRun('planned' 또는 'direct')`, `potcut`의 `setMode('free', 'line' 또는 'cross')`, `setC(y)`(0.05m 격자로 맞춤), `setTime(초)`, `state()`입니다. `state()`는 `{mode, c, t, moving, face: {main, cross}, camera, target, home, clip, ring}`을 돌려줍니다(`face`는 커튼 짙기의 f, `home`은 "처음 시점"의 카메라 자리, `clip`은 자르는 면의 법선과 상수, `ring`은 가로 단면에 빈 동그라미를 그리는지). 검사는 `potcut`의 단추와 막대를 사람처럼 누르고, `api`로는 상태를 읽고 시간만 맞춥니다. `window.__fig3d.react`와 `three`에는 받은 판이 적힙니다.

## 데이터 다시 만들기

```bash
# 수업 판을 스크래치에 옮깁니다(수업 저장소에서 직접 돌리지 않습니다)
for f in $(git -c core.quotepath=false -C C:/opt/sesac/robotics ls-tree --name-only HEAD src/13-path-planning/); do
  git -C C:/opt/sesac/robotics show "HEAD:$f" > "<scratch>/code/$(basename "$f")"; done
# MuJoCo가 있는 환경(수업 uv.lock: mujoco 4.0.1, numpy 2.5.5, scipy 1.18.1, matplotlib 3.11.2)
cd self-study/robotics/ch13/figures
PYTHONIOENCODING=utf-8 PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg <python> -X utf8 gen_figures.py --code <scratch>/code
```

- 그림마다 한 줄씩 요약을 찍고 마지막 줄이 `OK`입니다. `--views cspace,potential`로 일부만 만들고, `--out <폴더>`로 다른 곳에 씁니다.
- `inflate`와 `arm3`는 MuJoCo를 씁니다(`방장면.py`, `실습장면.py`). 나머지 다섯은 numpy와 matplotlib만 있으면 됩니다.
- 2026-12-08에 같은 환경으로 두 번 돌려 데이터 6개와 그림 6개가 바이트까지 같았습니다(43초). 같은 날 `potcut`을 더한 뒤 일곱을 모두 다시 만들어(31초) 앞의 데이터 6개와 그림 6개가 바이트까지 그대로였고, `potcut`의 데이터와 그림도 `--views potcut`으로 따로 만든 것(약 9초)과 같았습니다.
- 데이터의 꼴: 비트 격자는 `np.packbits`(행 우선, 바이트 안에서 높은 비트부터)를 base64로, 높이와 거리는 little-endian uint16을 base64로 담습니다. `inflate`는 거리의 제곱을 칸 단위 정수로 담아(`d2_cells_u16`) d = 0.05·√k가 정확하고, r = 0.05m의 정수배에서 통과 칸 수가 수업 코드와 같습니다.
- `potcut`의 꼴: 줄 y = 1의 높이(x −0.5~3.5, 1mm마다 4001점), 가로 단면(x = 1.701884에서 y −0.5~2.5, 1mm마다 3001점), 막대의 줄 61개(y = −0.5~2.5, 0.05m 간격, 줄마다 x 12.5mm마다 321점)를 uint16으로 0~8 사이에 담고, 면은 2.5cm 격자 161 × 121칸의 min(U, 4)를 uint16으로 0~4 사이에 담습니다. 잘린 칸(U > 4)과 벽 안 칸은 비트 격자입니다. 줄마다 벽 띠, 우묵한 곳(줄을 가로질러 1cm 옮긴 높이 차 포함), 가장 낮은 곳을 1mm 간격으로 훑어 `lines.info`에 숫자로 담습니다. 공은 `b08_potential.py`와 같은 걸음을 도는 `b09_navfn.py`의 `퍼텐셜_길`에서 처음 600걸음(6초)의 x와 U를 0.01초마다 담습니다(y는 모두 1이고, 6초 뒤로는 움직이지 않습니다). 숫자마다 출처가 `sources`에 있습니다.

## 확인하는 법

```bash
cd self-study/fig3d
node test_fig3d.js        # 304항목. 마지막 줄 ALL CHECKS PASSED
node check/check_fig3d.js C:/opt/sesac/machine-learning-self-study/self-study fig3d/demo.html <빈 스크래치 폴더>
# 13장 페이지(또는 사이트 사본): 13장 page 폴더에서
node ../../../fig3d/check/check_fig3d.js . ch13.html <빈 스크래치 폴더> --page
# 그림 몇 개만: --views=potcut,cspace  (WebGL이 없을 때의 대체 문장 검사는 언제나 일곱 모두)
```

- `test_fig3d.js`는 데이터를 따로 풀어 다시 계산합니다. 관절 공간 130321칸을 `팔공간.여유`와 같은 식으로, BFS를, 퍼텐셜 높이와 잘린 칸을, 거리장을 다익스트라(8이웃, 모서리 자르지 않기)로, 부풀리기 거리를 표본 칸의 전수 계산으로, 팔의 손끝과 기둥 사이 거리를 순운동학으로 다시 구해 데이터와 견줍니다. 수업 코드가 찍은 줄(`printed`)의 숫자와도 견줍니다. 값 하나를 바꾼 데이터 아홉 가지로 시험이 모두 실패하는 것을 확인했습니다.
- `potcut`은 `퍼텐셜.퍼텐셜`과 `디귿장면.벽까지`를 같은 연산 순서로 옮겨(`np.linalg.norm`은 √(a² + b²)), 1mm 줄과 벽 띠와 높이 4를 넘나드는 곳, b08이 멈춘 곳과 둘레 여덟 점, 공의 6000걸음(속도 제한 포함), 가로 단면, 막대의 줄 61개와 그 `info`, 면과 잘린 칸과 벽 안 칸을 다시 구합니다. 값 하나를 바꾼 `potcut` 데이터 12가지(스크래치 사본)로 시험이 모두 실패하는 것을 확인했습니다.
- `--page`는 13장 페이지나 그 사이트 사본에 씁니다. 움직임 줄이기를 켜고(페이지가 부드럽게 스크롤해서 끌기가 그림 밖에 떨어지지 않게), MathJax(cdnjs)와 Google Fonts를 허용합니다.
- `check_fig3d.js`는 페이지를 1280px과 400px, 밝은 테마와 어두운 테마로 엽니다. WebGL은 SwiftShader(소프트웨어)가 그립니다(`--use-angle=swiftshader --enable-unsafe-swiftshader`, `--disable-gpu`는 쓰지 않음). 콘솔 오류와 경고, 실패한 요청, 허용하지 않은 주소, React와 three의 판, 캔버스마다 그려졌는지, 끌기와 화살표 키로 시점이 바뀌는지, 접기 막대가 면을 바꾸는지, 자세 막대와 면 누르기, 시각 막대, 테마 전환, 가로 넘침, 입력의 이름표, WebGL이 없을 때의 대체 문장을 확인합니다. `potcut`에서는 단추와 막대를 사람처럼 누릅니다. "평면 그림처럼 보기"(카메라가 커튼 정면에 오고 커튼 짙기 f ≥ 0.99, 자르는 면 (0, 0, −1), 장면 글자가 곡선 y = 1을 가리지 않음), 키보드로 줄 막대를 네 칸 내린 y = 0.80(그림 아래 글 "y가 커지는 쪽으로 0.00195 낮아집니다"), 여섯 칸 더 내린 y = 0.50("우묵한 곳" 이름 둘이 그 곡선을 가리지 않음), "가로 단면 보기"(자르는 면 (−1, 0, 0), 가장 낮은 곳 y = 1.000, y = 0.80과 0.00에서 빈 동그라미와 그 글, 글자가 단면 곡선을 가리지 않음, y = 0.35는 팔 안, y = 0.25는 높이 4.186이라 동그라미 없음), "공 굴리기"와 "멈춤", 시간 0, 2, 6초의 글, 한 번 더 눌러 처음 시점으로 돌아오는지를 봅니다. 글자가 곡선을 가리는지는 눈금 글자 두 개씩으로 곡선을 화면에 옮겨 글자 상자마다 견줍니다. 화면 사진과 `report.json`을 출력 폴더에 씁니다. 2026-12-08에 일곱 그림으로 `demo.html` 약 2분 45초, 13장 페이지 약 2분 20초, `--views=potcut` 하나만은 약 53초 걸렸습니다. 같은 날 검사 단계(p57:check)가 글자 검사와 y = 0.50, 0.00을 더한 뒤로는 `demo.html` 약 3분 15초, 13장 페이지 약 2분 30초입니다.
- 화면 사진은 사람이 읽어야 합니다. `potcut`의 글자가 곡선을 가리는 것은 위의 네 곳에서만 잡고, 글자끼리 겹치거나 잘리는 것은 검사가 잡지 못합니다.
- headless Edge는 게시된 artifact를 열 수 없습니다. 실제 보기 화면(로그인한 브라우저, NoScript가 프레임마다 스크립트를 허용하는지, 휴대폰의 손가락 조작)은 사이트에 넣은 뒤 따로 봐야 합니다.
