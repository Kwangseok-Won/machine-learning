# 3차원 그림 키트 (fig3d/)

13장 경로 계획의 평면 그림 옆에 같은 내용을 3차원으로 세운 그림을 하나씩 두는 키트입니다. 학습자가 2026-12-08에 이렇게 요청했습니다. "joint space 및 potential field와 같은 figure 중에서 3차원으로도 표현할 여지가 있는 것은, r3f로 하나 더 생성해서 나란히 배치해 두었으면 좋겠다. 평면 그래프만 보면서 파악하기 힘듦". 실행 `site-1208b`의 단계 `fig:ch13`이 2026-12-08에 만들었습니다.

- 그림은 리액트 스리 파이버(React Three Fiber, r3f)로 그립니다. 빌드 단계가 없고, 컴포넌트는 JSX 없이 `React.createElement`로만 썼습니다. drei는 쓰지 않습니다.
- 그림의 숫자는 모두 수업 코드(`src/13-path-planning`, 커밋된 판)를 돌린 값입니다. 데이터와 평면 그림은 `../robotics/ch13/figures/gen_figures.py`가 만듭니다.
- 무엇을 돌렸는지, 교안의 숫자와 어디가 같고 다른지, 무엇을 뺐는지는 `../robotics/ch13/STATE.md`의 "fig" 절에 있습니다.

## 파일

| 파일 | 하는 일 |
| --- | --- |
| `fig3d.js` | 페이지에 넣는 스크립트 하나입니다. 그림 열둘을 모두 담고, 표시가 붙은 `div`를 찾아 그림을 띄웁니다. |
| `demo.html` | 그림 열둘을 평면 그림과 나란히 보여 주는 견본 페이지입니다. 13장 페이지가 이 틀을 따릅니다. |
| `test_fig3d.js` | 데이터 시험입니다(Node). 마지막 줄이 `ALL CHECKS PASSED`입니다. |
| `check/check_fig3d.js` | headless Edge 검사입니다. 마지막 줄이 `ALL CHECKS PASSED`입니다. |
| `check/check_contexts.js` | 휴대폰처럼 WebGL 자리가 여덟 개뿐일 때, 자리를 빼앗긴 그림이 다시 그려지는지 보는 검사입니다(Playwright, 2026-12-22). 마지막 줄이 `OK: <수>`입니다. |
| `../robotics/ch13/figures/data/<key>.json` | 그림마다의 데이터입니다. 모두 300KB 아래입니다(가장 큰 `arm3.json`이 249KB, 다음이 `sampling.json` 221KB). `fkpath`는 따로 데이터가 없고 `smooth.json`을 읽습니다. |
| `../robotics/ch13/figures/img/<key>.png` | 옆에 두는 평면 그림입니다. `arm3.png`는 수업 코드 `b20_execute.py`가 그린 그림 그대로이고, 나머지 열하나는 `gen_figures.py`가 그렸습니다. 대부분 수업 그림의 모양으로, `potcut.png`는 교안 57쪽 그림의 모양으로, `cspace3.png`의 아래 칸은 path2 128쪽 그림의 오른쪽 모양으로 그렸습니다. 교안 쪽을 잘라 쓴 그림은 없습니다. |

## 그림 열둘

2026-12-08의 일곱에 2026-12-15 실행 `codex-1214`의 단계 `ch13:fig`가 다섯(`sampling`, `smooth`, `fkpath`, `armpot`, `cspace3`)을 더하고, 다섯(`cspace`, `bfs`, `potential`, `navfn`, `arm3`)에 조작을 더했습니다(계획은 `../robotics/ch13/interactive/plan.json`, 만든 기록은 같은 폴더의 `BUILD-fig.md`). 교안 쪽은 따로 적지 않으면 `path2`(추정과 제어 4일차 보충판)이고, `path`는 그림 교안(4일차 보완판)입니다.

| 키 | 차시 | 교안 쪽 | 3차원 그림 | 움직이는 것 |
| --- | --- | --- | --- | --- |
| `cspace` | 16 | 19~24, 71 | 두 링크 팔의 관절 공간 정사각형을 원기둥으로, 다시 고리(토러스, torus)로 접습니다. 곧은 선 가 → 나의 검사 점 94개(부딪힘 26개)와 PRM 경로 3.684rad가 함께 접힙니다. | 접기 막대와 단추 셋, 어깨 q₁와 팔꿈치 q₂ 막대, 자세 단추 넷, PRM 길 지도 보기. 면을 가리키거나 누르면 그 자세의 팔이 아래 작업 공간 그림에 나옵니다. 2026-12-15: "교안 path 20쪽 자세" 단추 넷((0°, 90°), (45°, 45°), (−90°, 0°), (85°, 100°))과 그 자세의 여유(clearance)를 읽는 글. |
| `potential` | 18 | 57~62, 65 | 퍼텐셜 U(x, y)를 높이로 세웠습니다. 벽 언덕 항은 3에서 잘랐고(벽에서 약 5cm 안), 공이 국소 최소점에서 멈추는 길을 그립니다. | 1장 규칙 길 보기. 2026-12-15: 출발점 단추 여섯(교안 path 55쪽의 넷과 `potential/draft.md`의 깔때기 둘), 출발 x, y 막대와 면 누르기, "굴린 시간" 막대와 "굴리기", 끌기 세기 k, 밀기 세기 η, 밀기 범위 d₀ 막대와 "수업 값으로", 주기 고르기(0.01~0.1초). 값을 바꾸면 면도 다시 셉니다. |
| `potcut` | 18 | 57, 61, 62 | 같은 퍼텐셜 면을 시작 (0, 1)과 목표 (3, 1)을 잇는 곧은 줄 y = 1에 세운 세로 커튼으로 자르고, 커튼 앞쪽 면을 잘라 냈습니다. 잘린 가장자리가 교안 57쪽의 곡선입니다(국소 최소점 (1.702, 1), 높이 0.907). 57쪽 그림의 창처럼 높이 4보다 높은 곳은 4에서 평평하게 잘랐습니다. 2026-12-08 실행 `p57-fig`가 더했습니다. | "평면 그림처럼 보기"(커튼 정면으로, 다시 누르면 처음 시점), 줄 y = c 막대(−0.5~2.5m, 0.05m 간격, 교안의 줄 1에 표시), "가로 단면 보기(x = 1.702)", "공 굴리기"와 시간 막대(`b08_potential.py`의 공, 0~6초) |
| `navfn` | 18 | 63~65 | 목표에서 잰 남은 거리(거리장)를 높이로 세웠습니다. 우묵한 곳이 없고, 내리막 길 60걸음 3.704m를 그립니다. | 2026-12-15: 출발점을 면 누르기나 x, y 막대로 어디서나 고르고, 수업 내리막(이웃 순서, 모서리 자르지 않기, 같은 값이면 앞의 것)을 브라우저에서 다시 내려갑니다. "내려간 걸음" 막대와 "내려가기", 같은 점에서 굴린 퍼텐셜 공의 길을 함께 그립니다. |
| `bfs` | 17 | 34~36 | BFS 걸음 수를 칸마다 기둥 높이로 세웠습니다. | 물결 걸음 막대, 물결 퍼뜨리기 단추. 2026-12-15: "벽에 구멍 내기 (교안 path 36쪽)"(셋째 줄 `.S..#..G..` → `.S.....G..`, 목표까지 6걸음, 가장 먼 칸 11걸음) |
| `inflate` | 16 | 16~18 | 가장 가까운 막힌 칸까지 거리 d(p)를 높이로 세우고 로봇 반지름 높이의 판을 겹쳤습니다. | 로봇 반지름 r 막대(0.05~0.5m). 통과 칸 수가 함께 바뀝니다. |
| `arm3` | 20 | 121, 122, 127, 130, 133, 134 | 세 관절 팔의 MuJoCo 실행 기록을 다시 움직입니다. 계획한 궤적과 한 번에 목표를 준 경우에 2026-12-15부터 곧게 잇기(운동학만, 201곳), 여유 0mm, 여유 60mm(길 못 찾음: 나무 2,749점), kp 200(`lab20a_margin.py`, `lab20b_kp.py`)을 더했습니다. | 실행 기록 고르기(여섯), 재생, 시각(곧은 선은 진행) 막대, 빠르기. 뒤처짐(목표 − 실제)과 어림 kv·q̇/kp(교안 path 81쪽)을 읽는 글 |
| `sampling` | 18 | path 48~52, 55 | 두 링크 팔의 관절 공간(정사각형, 원기둥, 고리)에 PRM(점 302개, 간선 1,491개, 3.684rad), RRT(599번 뽑아 나무 점 201개, 6.623rad), RRT*(500, 1000, 2000, 3000번째의 가장 좋은 경로 없음, 4.873, 3.653, 3.528rad)의 나무와 경로, 씨앗 20개의 경로 길이(3.95~8.17rad, 평균 5.72)를 그립니다. 교안의 숫자는 `팔공간.선분_충돌`의 개수 줄을 고친 실행(`patched`)이 냅니다. | 방법(PRM, RRT, RRT*, 씨앗 20개), 실행(고친 실행, 수업 그대로), 표본 수, 반복 막대, 나무와 길 지도 보기, 경로 위 자세 막대, 여유 띠, 접기 |
| `smooth` | 19 | path 58~62 | RRT 경로(꼭짓점 35개, 6.623rad), 지름길(4개, 4.953rad), 3차 스플라인(5.369rad, 가장 좁은 여유 −36.6mm), 가운데 점을 세 번 넣은 안전 스플라인(경유점 4개 → 25개, 4.975rad, 4.7mm)을 관절 공간과 여유 높이 면에 그립니다. | 따라갈 곡선, 곡선 켜고 끄기, 면(여유 높이, 관절 공간 접기), 곡선 위 자세 막대와 재생, 가운데 점 넣기, "평면 그림처럼 보기", 여유 띠 |
| `fkpath` | 19 | path 66~69 | `smooth`의 "손끝과 det J" 보기입니다. 관절 공간의 곡선을 작업 공간의 손끝 자취로 옮기고, det J = L₁L₂ sin q₂와 특이점 띠(팔꿈치 0°와 ±180° 둘레 15°)를 그립니다. 손끝 길 1.348m, det J가 가장 작을 때 0.0600(팔꿈치 30.0°)입니다. | `smooth`와 같습니다. 아래 띠가 det J입니다. |
| `armpot` | 18 | path 40~44, 51 | 수업 코드에 없는 예입니다. 두 링크 팔의 퍼텐셜(관절 공간의 그릇과, 제어점 넷과 장애물 셋 사이의 언덕)을 높이로 세우고, 가에서 굴린 공이 (−2.47°, 10.6°)에서 서는 길을 그립니다(`../robotics/ch13/potential/runs/arm_potential.py`의 모형, Modern Robotics 10.6.3절). | 출발 자세 단추와 막대, 면 누르기, 굴린 시간과 "굴리기", k, η, d₀와 "수업 값으로", 10도 간격 출발점 935곳이 서는 곳 보기, 접기 |
| `cspace3` | 20 | path 18, 47, 75~78 | 세 관절 팔의 관절 공간(어깨 ±170°, 팔꿈치와 손목 ±150°)을 5° 간격 256,749자세로 나누어 `실습장면.충돌검사기`의 거리로 잰 덩어리(여유 30mm보다 가까움 65,071곳, 닿음 41,857곳)를 상자 안에 그립니다. 이 가운데 10,626곳과 6,762곳은 기둥과 상관없이 팔 자신의 짝(위팔과 손목 마디)이 가까운 자세이고, 어깨 축을 따라 뻗은 두 벽으로 보입니다. 곧은 선, RRT 경로(32점), 지름길(5점, 7.127rad)이 함께 있습니다. | 덩어리 기준(30mm, 0mm), 자르는 면 q₃ 막대와 "면 위쪽 덩어리 감추기", 보일 경로, 점이 따라갈 경로, 경로 위 위치 막대와 "따라가기", 탐침 q₁, q₂, q₃ 막대, 위에서 본 팔, 경로를 따라 잰 거리 띠 |

모든 그림에 공통으로 있는 것은 이렇습니다. 끌어서 돌리기, 휠이나 두 손가락으로 크기 바꾸기, "처음 시점" 단추, 화살표 키와 +, - 키, 장면 안의 글자(눈금, 시작, 목표 같은 이름), 그림 아래의 설명 글입니다.

## 페이지에 넣는 법

1. `<head>`에 아래 "판과 주소"의 import map을 그대로 넣습니다. 한 페이지에 하나만 둡니다.
2. 그림 자리를 이렇게 씁니다. `data-fig`는 위 표의 키이고, `data-src`는 페이지에서 본 데이터 파일의 상대 주소입니다. `fkpath`의 `data-src`는 `smooth.json`입니다. `sampling`은 `data-mode`(`prm`, `rrt`, `star`, `seeds`)로 처음 방법을 고를 수 있습니다(교안 path 52쪽 옆이면 `seeds`). 같은 그림을 한 페이지에 둘 이상 두어도 됩니다. 두 번째 그림은 `window.__fig3d.views`에 `<key>-2`로 들어가고, 단추 묶음(radio)의 이름도 따로 씁니다. 안의 `fig3d-fallback` 문장은 WebGL이 없거나 라이브러리를 받지 못할 때 그대로 남는 글입니다. 그림이 무엇을 보여 주는지 한두 문장으로 씁니다.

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
5. 문서 뿌리의 `data-theme` 값으로 밝은 테마와 어두운 테마를 구분합니다. System을 고르면 기기 설정(`prefers-color-scheme`)을 따릅니다. Black과 Catppuccin은 `data-palette`로 구분합니다. 테마를 바꾸면 현재 시점을 유지한 채 배경, 축, 눈금과 글자 색이 바뀝니다.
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
- 라이브러리는 첫 그림이 화면 가까이(250px) 와서 0.15초 머물 때 동적 `import()`로 받습니다. 그림이 없는 페이지나 그림까지 내려가지 않은 방문에서는 아무것도 받지 않습니다.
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
- 브라우저는 한 페이지에 WebGL 자리(context)를 정해진 수까지만 줍니다. 크로미움(Chromium)은 데스크톱에서 16개, Android에서 8개이고(원본 `webgraphicscontext3d_provider_impl.cc`), 넘으면 쉬던 그림의 자리를 거두어 갑니다. 그림이 열둘인 13장과 열넷인 교안 `path`의 보기를 휴대폰에서 끝까지 내려가면 앞의 그림 넷, 여섯이 비어 있었습니다. 2026-12-22부터 그런 그림은 화면 가까이 돌아올 때 캔버스를 새로 만듭니다(`Stage`의 `renew`). 막대와 단추의 값은 그대로이고, 시점은 처음으로 돌아갑니다.
- 그림은 화면 가까이에서 0.15초를 머물러야 만들기 시작합니다(2026-12-22부터). 빠르게 넘기거나 먼 곳의 링크를 누를 때 지나치는 그림은 만들지 않습니다. 지나치는 길의 그림이 커지며 페이지를 밀어 내리는 일도 줄어듭니다.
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
- 2026-12-15에 더한 `api`: `cspace`의 `state()`(접기, 탐침, 여유), `bfs`의 `setHole(bool)`, `state()`, `potential`의 `setStart(x, y)`, `setGains(k, η, d₀)`, `setPeriod(초)`, `setTime(초)`, `state()`, `navfn`의 `setStart(x, y)`, `setStep(k)`, `state()`, `arm3`의 `state()`(`setRun`이 여섯 실행을 받고, 곧은 선의 `setTime`은 진행 0~1), `sampling`의 `setMethod`, `setRun`, `setVariant`, `setIteration`, `setSeed`, `setPos`, `setFold`, `state()`, `smooth`와 `fkpath`의 `setMode`, `setFollow`, `setSurface`, `setPos`, `setFactor`, `setRound`, `setBands`, `setUnits`, `setFold`, `state()`, `armpot`의 `setStart(q1, q2)`, `setGains(k, η, d₀)`, `setTime(초)`, `setFold`, `setBasin(bool)`, `state()`, `cspace3`의 `setCrit('blocked' 또는 'touch')`, `setSlice(q3)`, `setCut(bool)`, `setPath('line', 'raw', 'short')`, `setShow(key, bool)`, `setS(0~1)`, `setProbe(q1, q2, q3)`, `state()`입니다. 검사는 단추와 막대를 사람처럼 누르고 `api`로는 상태를 읽거나 값을 맞춥니다.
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
- `inflate`, `arm3`, `cspace3`은 MuJoCo를 씁니다(`방장면.py`, `실습장면.py`). 나머지는 numpy와 matplotlib만 있으면 됩니다.
- 2026-12-15에 더한 만드는 함수(`sampling`, `smooth`, `armpot`, `cspace3`, `arm3`의 실습 실행)는 수업 모듈을 영어 이름표(`CLASS_MODULES`, `CLASS_KEYWORDS`, `LAB_CHECKER`, `LOG_KEYS`, `robotics/en/glossary.md`의 이름)로 읽습니다. 한글 이름은 수업 코드의 이름을 문자열로 적은 것뿐입니다. 데이터의 `class_files`, `sources`, `plan`의 열쇠는 2026-12-22부터 영문판의 이름입니다.
- 교안 path 51, 52, 61쪽의 숫자는 `팔공간.선분_충돌`의 개수 줄 하나(`/ 간격` → `/ 간격 - 1e-9`)를 고친 실행이 냅니다. 까닭은 `../robotics/ch13/STATE.md`의 "검사 (ch13:check)"에 있습니다. 두 실행이 뽑는 자세는 같고, 장애물을 0.005mm 파고드는 가지 하나에서 갈립니다. 이 PC에서 고치지 않은 수업 그대로의 실행은 RRT가 617번, 204점, 7.601rad이고 `b13_smooth.py`와 `b16_fk_path.py`는 RuntimeError로 멈춥니다(`../robotics/en/13-path-planning/README.md`, "이 PC에서 멈추는 두 예제"). 두 실행 모두 데이터에 있습니다.
- `arm3`의 실습 실행은 `lab20a_margin.py`의 세 줄과 `lab20b_kp.py`의 바꿔 끼우기를 이 과정 안에서 다시 돌리고, 수업 스크립트 두 개를 따로 돌린 출력과 줄마다 같은지 확인합니다. 여유 30mm와 kp 50의 실행은 `b20_execute.py`의 계획한 궤적과 배열까지 같습니다.
- `cspace3`의 격자 256,749자세는 수업 검사기로 4초 안팎(자세 하나에 14~18마이크로초) 걸립니다. 브라우저 검사를 함께 돌리던 때는 7.7초(30마이크로초)였습니다. 잰 시간(`grid.seconds`, `per_check_us`)과 그것을 적은 설명 글은 돌릴 때마다 조금 다르고, 나머지는 바이트까지 같습니다. 교안 path 47쪽은 칸 하나에 1마이크로초로 쳤습니다(583만 칸에 5.8초). 브라우저의 평면 거리 식은 MuJoCo의 거리와 −50mm 위에서 0.001mm 안으로 같고, 그보다 깊이 파고든 16자세에서만 0.46mm까지 다릅니다(MuJoCo가 깊이를 어림). 30mm와 0mm의 어느 쪽인지는 모든 자세에서 같습니다.
- 2026-12-08에 같은 환경으로 두 번 돌려 데이터 6개와 그림 6개가 바이트까지 같았습니다(43초). 같은 날 `potcut`을 더한 뒤 일곱을 모두 다시 만들어(31초) 앞의 데이터 6개와 그림 6개가 바이트까지 그대로였고, `potcut`의 데이터와 그림도 `--views potcut`으로 따로 만든 것(약 9초)과 같았습니다.
- 데이터의 꼴: 비트 격자는 `np.packbits`(행 우선, 바이트 안에서 높은 비트부터)를 base64로, 높이와 거리는 little-endian uint16을 base64로 담습니다. `inflate`는 거리의 제곱을 칸 단위 정수로 담아(`d2_cells_u16`) d = 0.05·√k가 정확하고, r = 0.05m의 정수배에서 통과 칸 수가 수업 코드와 같습니다.
- `potcut`의 꼴: 줄 y = 1의 높이(x −0.5~3.5, 1mm마다 4001점), 가로 단면(x = 1.701884에서 y −0.5~2.5, 1mm마다 3001점), 막대의 줄 61개(y = −0.5~2.5, 0.05m 간격, 줄마다 x 12.5mm마다 321점)를 uint16으로 0~8 사이에 담고, 면은 2.5cm 격자 161 × 121칸의 min(U, 4)를 uint16으로 0~4 사이에 담습니다. 잘린 칸(U > 4)과 벽 안 칸은 비트 격자입니다. 줄마다 벽 띠, 우묵한 곳(줄을 가로질러 1cm 옮긴 높이 차 포함), 가장 낮은 곳을 1mm 간격으로 훑어 `lines.info`에 숫자로 담습니다. 공은 `b08_potential.py`와 같은 걸음을 도는 `b09_navfn.py`의 `퍼텐셜_길`에서 처음 600걸음(6초)의 x와 U를 0.01초마다 담습니다(y는 모두 1이고, 6초 뒤로는 움직이지 않습니다). 숫자마다 출처가 `sources`에 있습니다.

## 확인하는 법

```bash
cd self-study/fig3d
node test_fig3d.js        # 1389항목(2026-12-22). 마지막 줄 ALL CHECKS PASSED
node check/check_fig3d.js C:/opt/sesac/machine-learning-self-study/self-study fig3d/demo.html <빈 스크래치 폴더>
# 13장 페이지(또는 사이트 사본): 13장 page 폴더에서
node ../../../fig3d/check/check_fig3d.js . ch13.html <빈 스크래치 폴더> --page
# 그림 몇 개만: --views=potcut,cspace  (WebGL이 없을 때의 대체 문장 검사는 언제나 모두)
# 움직임 줄이기를 켜고: --reduced    너비와 테마만: --widths=400 --themes=dark
# 그림이 여덟 개보다 많은 페이지를 휴대폰의 한계로(NODE_PATH에 Playwright, BROWSER_EXE에 Chromium)
node check/check_contexts.js ../site/out ch13/index.html
# 13장, 동적 창, 마찰 원뿔에서 다섯 가지 테마와 시점 유지를 확인합니다.
node check/check_themes.js
```

- `test_fig3d.js`는 데이터를 따로 풀어 다시 계산합니다. 관절 공간 130321칸을 `팔공간.여유`와 같은 식으로, BFS를, 퍼텐셜 높이와 잘린 칸을, 거리장을 다익스트라(8이웃, 모서리 자르지 않기)로, 부풀리기 거리를 표본 칸의 전수 계산으로, 팔의 손끝과 기둥 사이 거리를 순운동학으로 다시 구해 데이터와 견줍니다. 수업 코드가 찍은 줄(`printed`)의 숫자와도 견줍니다. 값 하나를 바꾼 데이터 아홉 가지로 시험이 모두 실패하는 것을 확인했습니다.
- `potcut`은 `퍼텐셜.퍼텐셜`과 `디귿장면.벽까지`를 같은 연산 순서로 옮겨(`np.linalg.norm`은 √(a² + b²)), 1mm 줄과 벽 띠와 높이 4를 넘나드는 곳, b08이 멈춘 곳과 둘레 여덟 점, 공의 6000걸음(속도 제한 포함), 가로 단면, 막대의 줄 61개와 그 `info`, 면과 잘린 칸과 벽 안 칸을 다시 구합니다. 값 하나를 바꾼 `potcut` 데이터 12가지(스크래치 사본)로 시험이 모두 실패하는 것을 확인했습니다.
- 2026-12-15의 검사(`ch13:fig`): `test_fig3d.js`에 `sampling`, `smooth`, `cspace probe poses`, `bfs hole`, `potential explore`, `navfn anywhere`, `armpot`, `arm3 labs`, `cspace3` 절이 있습니다. 수학 블록의 함수(트리 다시 키우기, 스플라인, 내리막, 공 굴리기, 팔의 퍼텐셜, 세 관절 팔의 평면 거리)를 데이터와 수업 코드가 찍은 줄에 견줍니다. `check_fig3d.js`는 `cspace`, `bfs`, `potential`, `navfn`, `armpot`, `arm3`, `cspace3`의 새 조작을 사람처럼 누르고(단추, 라디오, 막대의 화살표 키, 면 누르기, 재생), `--reduced`에서는 재생 단추가 바로 끝으로 가는지 봅니다. `sampling`, `smooth`, `fkpath`는 그림마다의 검사 블록이 따로 있습니다.
- `--page`는 13장 페이지나 그 사이트 사본에 씁니다. 움직임 줄이기를 켜고(페이지가 부드럽게 스크롤해서 끌기가 그림 밖에 떨어지지 않게), MathJax(cdnjs)와 Google Fonts를 허용합니다.
- `check_fig3d.js`는 페이지를 1280px과 400px, 밝은 테마와 어두운 테마로 엽니다. WebGL은 SwiftShader(소프트웨어)가 그립니다(`--use-angle=swiftshader --enable-unsafe-swiftshader`, `--disable-gpu`는 쓰지 않음). 콘솔 오류와 경고, 실패한 요청, 허용하지 않은 주소, React와 three의 판, 캔버스마다 그려졌는지, 끌기와 화살표 키로 시점이 바뀌는지, 접기 막대가 면을 바꾸는지, 자세 막대와 면 누르기, 시각 막대, 테마 전환, 가로 넘침, 입력의 이름표, WebGL이 없을 때의 대체 문장을 확인합니다. `potcut`에서는 단추와 막대를 사람처럼 누릅니다. "평면 그림처럼 보기"(카메라가 커튼 정면에 오고 커튼 짙기 f ≥ 0.99, 자르는 면 (0, 0, −1), 장면 글자가 곡선 y = 1을 가리지 않음), 키보드로 줄 막대를 네 칸 내린 y = 0.80(그림 아래 글 "y가 커지는 쪽으로 0.00195 낮아집니다"), 여섯 칸 더 내린 y = 0.50("우묵한 곳" 이름 둘이 그 곡선을 가리지 않음), "가로 단면 보기"(자르는 면 (−1, 0, 0), 가장 낮은 곳 y = 1.000, y = 0.80과 0.00에서 빈 동그라미와 그 글, 글자가 단면 곡선을 가리지 않음, y = 0.35는 팔 안, y = 0.25는 높이 4.186이라 동그라미 없음), "공 굴리기"와 "멈춤", 시간 0, 2, 6초의 글, 한 번 더 눌러 처음 시점으로 돌아오는지를 봅니다. 글자가 곡선을 가리는지는 눈금 글자 두 개씩으로 곡선을 화면에 옮겨 글자 상자마다 견줍니다. 화면 사진과 `report.json`을 출력 폴더에 씁니다. 2026-12-08에 일곱 그림으로 `demo.html` 약 2분 45초, 13장 페이지 약 2분 20초, `--views=potcut` 하나만은 약 53초 걸렸습니다. 같은 날 검사 단계(p57:check)가 글자 검사와 y = 0.50, 0.00을 더한 뒤로는 `demo.html` 약 3분 15초, 13장 페이지 약 2분 30초입니다.
- 화면 사진은 사람이 읽어야 합니다. `potcut`의 글자가 곡선을 가리는 것은 위의 네 곳에서만 잡고, 글자끼리 겹치거나 잘리는 것은 검사가 잡지 못합니다.
- headless Edge는 게시된 artifact를 열 수 없습니다. 실제 보기 화면(로그인한 브라우저, NoScript가 프레임마다 스크립트를 허용하는지, 휴대폰의 손가락 조작)은 사이트에 넣은 뒤 따로 봐야 합니다.
