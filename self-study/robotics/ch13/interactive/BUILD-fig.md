# 13장 3차원 그림 만든 기록 (ch13:fig)

실행 `codex-1214`의 단계 `ch13:fig`가 2026-12-15에 썼습니다(Opus 5.5). 계획은 같은 폴더의 `plan.json`과 `PLAN.md`이고, 이 단계의 항목은 열 개입니다. 열 개를 모두 만들었습니다. 이 문서는 `ch13:write`가 13장 페이지에 평면 그림과 3차원 그림을 나란히 놓을 때 읽는 기록입니다.

- 새 그림 쌍이 다섯입니다: `sampling`, `smooth`, `fkpath`, `armpot`, `cspace3`. 키트의 그림은 일곱에서 열둘이 되었습니다.
- 기존 쌍 다섯(`cspace`, `bfs`, `potential`, `navfn`, `arm3`)에는 조작과 데이터를 더했습니다. 기존 필드의 값과 기존 평면 그림 다섯은 그대로이고, 새 키만 더했습니다.
- 커밋, 게시, 13장 페이지(`page/`)와 `notes.md`는 이 단계가 건드리지 않았습니다.

## 한눈에

| 계획 순서 | 항목 | 그림 키 | 평면 그림 | 데이터 | 놓을 절 |
| --- | --- | --- | --- | --- | --- |
| 1 | sampling | `sampling` (새 쌍) | `img/sampling.png` 840 × 900 | `data/sampling.json` 221KB | s18-5 (씨앗 모드는 s18-6) |
| 2 | smooth | `smooth` (새 쌍) | `img/smooth.png` 840 × 690 | `data/smooth.json` 32KB | s19-2 |
| 3 | potential-explore | `potential` (기존 쌍) | 그대로 | `potential.json`에 `explore` | s18-2 |
| 5 | navfn-anywhere | `navfn` (기존 쌍) | 그대로 | `navfn.json`에 `grid.rem_f64`, `grid.passable_bits`, `descents`, `potential` (16KB → 70KB) | s18-3 |
| 6 | armpot | `armpot` (새 쌍, 조건 충족) | `img/armpot.png` 840 × 780 | `data/armpot.json` 63KB | s18-2 끝 |
| 8 | cspace3 | `cspace3` (새 쌍) | `img/cspace3.png` 840 × 900 | `data/cspace3.json` 93KB | s20-3 (s16-6, s18-4에서 링크) |
| 10 | fkpath | `fkpath` (새 쌍) | `img/fkpath.png` 810 × 750 | `data/smooth.json`을 함께 읽음 | s19-5 (특이점 띠는 s19-6) |
| 12 | arm3-labs | `arm3` (기존 쌍) | 그대로(바이트까지 같음) | `arm3.json`에 실행 넷 (64KB → 249KB) | s20-5, s20-6, s20-7 |
| 14 | bfs-hole | `bfs` (기존 쌍) | 그대로 | `bfs.json`에 `map`, `hole` | s17-2 |
| 15 | cspace-probe | `cspace` (기존 쌍) | 그대로 | `cspace.json`에 `probe_poses` | s16-5 |

데이터 크기는 KiB입니다(키트 README와 같은 단위). 경로는 모두 `self-study/robotics/ch13/figures/` 아래입니다.

## 공통 사항

### 파일

- `fig3d/fig3d.js`: 새 그림 다섯(`SamplingView`, `SmoothView`, `FkpathView`, `ArmpotView`, `Cspace3View`)과 기존 다섯의 새 조작. 계산만 하는 함수는 `// MATH:BEGIN`에서 `// MATH:END` 사이에 모았고, `test_fig3d.js`가 같은 코드를 Node에서 돌립니다.
- `fig3d/test_fig3d.js`: 데이터 시험 1371항목.
- `fig3d/check/check_fig3d.js`: headless Edge 검사. 그림마다의 검사 블록과 `--reduced`, `--widths`, `--themes`, `--views` 선택을 더했습니다. 키트의 포트 줄(9850~9949)은 그대로 두었고, 이 단계는 포트만 11400~11499로 바꾼 스크래치 사본으로 돌렸습니다.
- `fig3d/demo.html`: 열두 그림의 견본. `fig3d/README.md`: 표, `api`, 데이터 메모, 확인하는 법.
- `robotics/ch13/figures/gen_figures.py`: 만드는 함수 `make_sampling`, `make_smooth`(`fkpath.png`도), `make_armpot`, `make_cspace3`과 `arm3_labs`, 기존 함수의 확장.
- `robotics/ch13/figures/check_deck_numbers.py`(새 파일): 데이터의 숫자를 교안 글과 견주는 검사(108항목).

### 다시 만들기와 확인

```bash
# 수업 저장소 HEAD의 src/13-path-planning을 스크래치에 옮긴 뒤, MuJoCo가 있는 환경으로 (fig3d/README.md "데이터 다시 만들기")
PYTHONIOENCODING=utf-8 PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg <python> -X utf8 robotics/ch13/figures/gen_figures.py --code <scratch>/code
# self-study/에서
node fig3d/test_fig3d.js                       # 1371 checks, ALL CHECKS PASSED
cd robotics/ch13/figures && $PY -X utf8 check_deck_numbers.py ../../..   # 108 checks, 마지막 줄 OK: deck path pages ...
node fig3d/check/check_fig3d.js . fig3d/demo.html <빈 스크래치 폴더>     # 마지막 줄 ALL CHECKS PASSED
```

이 단계가 돌린 수업 코드는 수업 저장소 HEAD(`84266b6`)의 `src/13-path-planning` 36개 파일이고, 스크래치 사본이 HEAD와 바이트까지 같음을 확인했습니다. 13장 페이지가 견주는 `9617b9d`와는 실습 스크립트 둘(`lab20a_margin.py`, `lab20b_kp.py`, 2026-12-08 커밋 `4b53140`)만 다릅니다. 페이지가 이 둘의 코드를 인용하려면 `page/build.py`의 `CLASS_COMMIT`을 `4b53140` 이후로 올려야 합니다. `arm3`는 약 26초, `cspace3`는 약 11초 걸립니다. `cspace3`의 잰 시간(`grid.seconds`, `grid.per_check_us`)과 그것을 적은 설명 글만 돌릴 때마다 다르고, 나머지 데이터와 평면 그림은 바이트까지 같습니다.

### 수업 코드를 읽는 법(영어 이름표)

수업 모듈은 이름이 한글입니다. 새 만드는 함수는 영어 이름표로 그 모듈을 읽습니다. `CLASS_MODULES`(모듈과 이름의 짝), `CLASS_KEYWORDS`(키워드 인자, 예: `seed` → `씨앗`, `margin` → `여유`, `duration` → `시간`), `LAB_CHECKER`(`충돌검사기`의 속성), `LOG_KEYS`(`실행`이 돌려주는 기록의 키)입니다. 이름은 `robotics/en/glossary.md`를 따랐고, 한글은 수업 코드의 이름을 문자열로 적은 곳에만 있습니다.

### 교안과 같은 실행과 수업 그대로의 실행

교안 path 51, 52, 61, 67쪽의 숫자는 `팔공간.선분_충돌`의 개수 줄 하나(`/ 간격` → `/ 간격 - 1e-9`)를 고친 사본의 실행이 냅니다. 이 PC에서 고치지 않은 수업 그대로의 실행은 RRT가 617번, 나무 점 204개, 7.601rad이고, `b13_smooth.py`와 `b16_fk_path.py`는 "안전한 스플라인을 찾지 못했다"는 RuntimeError로 멈춥니다(`robotics/en/13-path-planning/README.md`). 두 실행이 갈리는 까닭은 `../STATE.md`의 "검사 (ch13:check)"에 있습니다(장애물을 0.005mm 파고드는 가지 하나). `sampling.json`은 두 실행을 모두 담고(`runs.patched`, `runs.class`), `smooth.json`은 멈춘 기록을 `class_run`에 담습니다. 세 관절 팔의 실행(`arm3`, `cspace3`)은 고친 줄을 쓰지 않습니다.

### 용어

`hbkb/terms.json`에 있는 용어는 그 꼴을 따랐습니다: 경로 계획(path planning), 궤적(trajectory), 부풀리기(inflation), 접촉(contact). 그 표에 없는 용어는 교안과 원고의 한국어에 흔히 쓰는 영어를 붙였습니다: 여유(clearance), 국소 최소점(local minimum), 야코비안 행렬식(Jacobian determinant), 제어점(control point), 고리(토러스, torus). 장면 글자와 조작 이름표는 한국어이고 코드의 이름은 영어입니다.

### 확인한 것

| 검사 | 결과 |
| --- | --- |
| `node fig3d/test_fig3d.js` | 1371항목 모두 통과 |
| `check_deck_numbers.py` | 108항목 통과, 교안 path 20, 24, 36, 44, 45, 47, 51, 52, 55, 61, 67, 77, 79, 81쪽과 path2 128쪽 |
| `check_fig3d.js` 열두 그림 전부 | 1280px과 400px, 밝은 테마와 어두운 테마 모두 ALL CHECKS PASSED (cdn 파일 15개, 다른 출처 0, 콘솔 오류와 경고 0) |
| 움직임 줄이기(`--reduced`, 400px 어두운 테마) | 2026-12-15 15:20 당시의 열 그림, 그 뒤 고친 `armpot`, `arm3`, `cspace3` 각각 통과 |
| 같은 그림 둘(스크래치 `twin_check.js`) | `sampling` 둘(하나는 `data-mode="seeds"`)과 `potential` 둘을 한 페이지에: 16항목 통과 |
| 화면 사진 | 그림마다 1280px과 400px의 사진을 여러 장씩 한 장에 모아 읽었습니다. 고친 것: 장면 글자 겹침 두 곳(15:06), `cspace3`의 덩어리가 경로를 가리던 것, `cspace3.png`의 "목표" 글자가 덩어리 위에 있던 것 |

## 항목별 기록

각 항목의 "페이지 조각"은 13장 페이지에서 본 상대 주소(`data/<키>.json`, `img/<키>.png`)로 썼습니다. `page/build.py`의 `figure_pair()`가 만드는 꼴과 같습니다. 새 쌍은 `FIG_PAIRS`에 넣을 묶음(평면 그림의 alt, 평면 그림 설명, 대체 문장, 위아래 놓기)도 적었습니다. 대체 문장 앞에는 `FALLBACK_HEAD`("이 자리의 3차원 그림은 WebGL을 쓰는 브라우저에서 보입니다. ")가 붙습니다.

### 1. sampling: 관절 공간의 PRM, RRT, RRT*

- 파일: `data/sampling.json`, `img/sampling.png`, `fig3d.js`의 `SamplingView`, `gen_figures.py`의 `make_sampling`.
- 데이터 키: `grid`(두 링크 팔의 부딪힘 격자), `arm`, `start`, `goal`, `straight`, `rrt_defaults`, `star_marks`, `runs.patched`와 `runs.class`(각각 `prm`, `rrt`, `seeds`, `star`, `seed_stats`), `same_prm`, `deck_numbers`, `printed`, `labels`, `title`, `caption`, `alt`, `deck_pages` [48~52, 55], `path2_pages` [67~72, 75, 81].
- 확인한 숫자: 교안 path 51쪽의 곧은 선(True, 1.841rad), PRM(점 302개, 간선 1,491개, 3.684rad), RRT(599번, 나무 점 201개, 6.623rad), RRT*(500번 경로 없음, 1000, 2000, 3000번에 4.873, 3.653, 3.528rad). 52쪽의 씨앗 20개(모두 찾음, 206~788번, 3.95~8.17rad, 평균 5.72, 아래로 돌아간 경로 5개). 55쪽의 변형(PRM 표본 30, 100개, RRT 걸음 0.1, 0.4rad). 교안 글(`check_deck_numbers.py`)과 고친 사본의 `b11_prm_rrt.py`, `b12_rrt_seeds.py`가 찍은 줄에 견주었습니다. `test_fig3d.js`의 `sampling` 절은 저장한 표본으로 RRT와 RRT* 나무를 브라우저 코드로 다시 키워 데이터와 견줍니다.
- 다시 쓴 것: 나무의 자람은 `gen_figures.py`의 `rrt_trace`가 수업 `표본계획.RRT`를 같은 난수로 다시 돌려 기록하고, 수업 함수의 결과와 같은지 assert로 확인합니다. 3차원 그림의 접기(정사각형 → 원기둥 → 고리)는 `cspace` 그림의 접기를 `useFold`, `foldControls`, `JointSurface`로 나누어 다시 썼습니다. 아래의 팔 그림(`ArmWork`)과 여유 띠(`Strip`)는 이 단계에서 공유 부품으로 만들었습니다.
- 3차원 그림의 조작: 방법(PRM, RRT, RRT*, 씨앗 20개), 실행(교안과 같은 실행, 수업 그대로), 표본 수 또는 걸음, 반복 막대와 자라기, 나무와 길 지도 보기, 경로 위 자세 막대, 여유 띠, 접기. `data-mode`(`prm`, `rrt`, `star`, `seeds`)로 처음 방법을 고를 수 있습니다. 교안 path 52쪽 옆이면 `seeds`입니다.
- 페이지 조각:

  ```html
  <div class="fig3d" data-fig="sampling" data-src="data/sampling.json"><p class="fig3d-fallback">이 자리의 3차원 그림은 WebGL을 쓰는 브라우저에서 보입니다. 관절 공간을 접은 면 위에서 PRM의 길 지도, RRT의 나무, RRT*가 고쳐 가는 나무가 자라는 모습과 씨앗 20개의 경로가 보입니다.</p></div>
  ```

  ```python
  "sampling": ("어깨와 팔꿈치 각도의 관절 공간 세 칸에 PRM 길 지도, RRT 나무, RRT* 나무와 각 경로를 그리고, 넷째 칸에 씨앗 20개의 경로 길이를 찍은 그림. 짙은 회색은 부딪히는 자세입니다.",
               "평면 그림: PRM 길 지도(3.68rad), RRT 나무(6.62rad), RRT* 3000번(3.53rad), 씨앗 20개의 경로 길이(평균 5.72rad).",
               "관절 공간을 접은 면 위에서 PRM의 길 지도, RRT의 나무, RRT*가 고쳐 가는 나무가 자라는 모습과 씨앗 20개의 경로가 보입니다.", False),
  ```

- 제안 캡션: 16차시에 곧게 이으면 부딪혔던 가 (−20°, 40°) → 나 (85°, 30°)를 세 방법으로 풉니다(교안 path 51쪽, 책 그림 13.5). 3차원 그림의 '반복' 막대를 움직이면 나무가 한 걸음(0.2rad)씩 자랍니다. '씨앗 20개'를 고르면 52쪽의 경로 길이 분포가 나옵니다. '실행'에서 이 PC가 수업 코드를 그대로 돌린 결과(RRT 617번, 7.601rad)와 견줄 수 있습니다.

### 2. smooth: 지름길과 3차 스플라인

- 파일: `data/smooth.json`, `img/smooth.png`, `SmoothView`, `make_smooth`.
- 데이터 키: `grid`, `arm`, `start`, `goal`, `rrt`(`path`, `vertices`, `length_rad`, `seed`), `shortcut`, `spline`, `rounds`, `safe_rounds`, `window`, `tip`, `singular_band_deg`, `class_run`, `printed`, `deck_numbers`, `fkpath`(손끝 모드의 제목과 설명), `labels`, `title`, `caption`, `alt`.
- 확인한 숫자: 교안 path 61쪽의 RRT(꼭짓점 35개, 6.623rad), 지름길(4개, 4.953rad), 스플라인(5.369rad, 가장 좁은 여유 −36.6mm), 안전 스플라인(4.975rad, 4.7mm), 가운데 점 넣기 3번과 경유점 4개 → 25개((4 − 1) × 2³ + 1 = 25). 고친 사본의 `b13_smooth.py`가 찍은 줄과 교안 글에 견주었습니다. `test_fig3d.js`의 `smooth` 절은 저장한 경유점으로 클램프 3차 스플라인(clamped cubic spline)을 다시 세우고 곡선을 따라 여유를 다시 잽니다.
- 다시 쓴 것: 접기와 `ArmWork`, `Strip`은 `sampling`과 같습니다. 평면 그림의 창(어깨 −60~120°, 팔꿈치 −20~180°)은 `b13_smooth.py`가 그리는 그림과 같고, `robotics/en/13-path-planning/outputs/smooth.patched.png`와 같은 방법입니다.
- 페이지 조각:

  ```html
  <div class="fig3d" data-fig="smooth" data-src="data/smooth.json"><p class="fig3d-fallback">이 자리의 3차원 그림은 WebGL을 쓰는 브라우저에서 보입니다. 지름길로 다듬은 꺾은선과 3차 스플라인을 관절 공간과 여유 높이 면에 그려, 스플라인이 장애물을 파고드는 곳이 보입니다.</p></div>
  ```

  ```python
  "smooth": ("어깨와 팔꿈치 각도의 관절 공간에 RRT 경로, 지름길로 다듬은 꺾은선, 장애물을 파고드는 3차 스플라인(점선)과 안전 스플라인을 그린 그림.",
             "평면 그림: RRT 그대로(35점), 지름길 뒤(4점), 3차 스플라인(여유 −36.6mm), 안전 스플라인(여유 4.7mm).",
             "지름길로 다듬은 꺾은선과 3차 스플라인을 관절 공간과 여유 높이 면에 그려, 스플라인이 장애물을 파고드는 곳이 보입니다.", False),
  ```

- 제안 캡션: RRT 경로를 지름길로 다듬고 3차 스플라인으로 이으면 곡선이 장애물을 36.6mm 파고듭니다(교안 path 61쪽, 책 그림 13.6). 가운데 점을 세 번 넣으면(경유점 4개 → 25개) 여유 4.7mm로 안전해집니다. 3차원 그림에서 곡선 위 점을 움직이면 그 자세의 팔이 어디서 장애물에 들어가는지 보입니다.

### 3. potential-explore: 어디서 굴려도, 세기를 바꿔도 (기존 쌍 `potential`)

- 파일: `potential.json`에 `explore`를 더했습니다. `PotentialView`에 조작을 더했고, 평면 그림은 그대로입니다.
- 데이터 키 `explore`: `steps` 6000, `period` 0.01, `max_speed` 0.5, `deck_starts`(수업의 출발점 (0, 1)과 교안 path 55쪽의 셋), `funnel_starts`(`robotics/ch13/potential/draft.md`의 둘), `periods`(주기 0.01, 0.05, 0.07, 0.08, 0.1초의 끝 위치), `deck_pages`, `alt`, `probe`(시험용 높이와 기울기 값).
- 확인한 숫자: (0, 1)에서 굴린 공은 (1.702, 1)에서 멈추고 높이 0.907, 목표까지 1.298m, 벽까지 0.198m입니다(교안 path 44쪽). 55쪽의 (0, 2.3), (1.5, 2.2), (2.5, 0)은 목표에 닿습니다. 깔때기 출발점 (0, 2.0)은 같은 곳에 멈추고 (0, 2.25)는 목표에 닿습니다. 주기 0.01, 0.05, 0.07초는 x = 1.7019에서, 0.08초는 1.678, 0.1초는 1.674에서 끝납니다. `test_fig3d.js`의 `potential explore` 절이 브라우저의 굴리기(`rollBall`)를 출발점과 주기마다 데이터와 견줍니다.
- 다시 쓴 것: 굴리기와 속도 제한(`rollBall`, `limitSpeed`, `potentialU`, `wallDistance`)은 수업 `퍼텐셜.py`와 `b08_potential.py`의 걸음을 같은 연산 순서로 옮겼습니다.
- 3차원 그림의 조작: 출발점 단추 여섯, 출발 x, y 막대와 면 누르기, 굴린 시간 막대와 굴리기, 끌기 세기 k, 밀기 세기 η, 밀기 범위 d₀와 "수업 값으로", 주기 고르기.
- 페이지 조각: 페이지에 이미 있습니다(`data-fig="potential"`). 바꿀 것이 없습니다.
- 제안 캡션(기존 쌍 설명에 더할 문장): 수업의 출발점 (0, 1)에서 굴린 공은 갇히고, 교안 path 55쪽의 출발점 (0, 2.3), (1.5, 2.2), (2.5, 0)에서는 목표에 닿습니다. 3차원 그림에서 출발점을 누르거나 세기 k, η, d₀와 주기를 바꾸어 다시 굴려 볼 수 있습니다.

### 5. navfn-anywhere: 어디서 출발해도 목표로 (기존 쌍 `navfn`)

- 파일: `navfn.json`에 `grid.rem_f64`(남은 거리, float64), `grid.passable_bits`, `descents`, `potential`(같은 자리에서 굴릴 공의 수업 값 k 1, η 0.02, d₀ 0.4, 최대 속도 0.5, 주기 0.01, 6000걸음)을 더했습니다.
- 확인한 숫자: 교안 path 45쪽의 60걸음, 3.704m, 출발점의 남은 거리 3.704m. `descents`의 출발점 여덟((0, 1) 60걸음 3.704m, (0, 2.3) 60걸음 3.518m, (1.5, 2.2) 30걸음 1.997m, (2.5, 0) 20걸음 1.207m 등)을 수업의 내리막 규칙으로 기록했고, `test_fig3d.js`의 `navfn anywhere` 절이 브라우저의 `navDescent`로 같은 길이 나오는지 봅니다.
- 다시 쓴 것: 내리막 규칙(이웃 순서, 모서리 자르지 않기, 같은 값이면 앞의 것)은 수업 `b09_navfn.py`와 `격자탐색.py`를 옮겼습니다. 공은 3번 항목의 `rollBall`입니다.
- 페이지 조각: 이미 있습니다(`data-fig="navfn"`).
- 제안 캡션(더할 문장): 3차원 그림에서 면을 누르면 그 자리에서 거리장을 따라 내려갑니다. 어디서 출발해도 목표에 닿고, 같은 자리에서 굴린 퍼텐셜 공과 견줄 수 있습니다.

### 6. armpot: 팔의 퍼텐셜, 관절 공간에서 굴리면 (조건부, 새 쌍)

- 조건: 계획은 `pot:read` 초안이 팔의 퍼텐셜을 다룰 때만 만들라고 했습니다. `robotics/ch13/potential/draft.md`의 A5와 그 실습 제안이 Modern Robotics 10.6.3절의 팔 퍼텐셜을 쓰므로 만들었습니다.
- 파일: `data/armpot.json`, `img/armpot.png`, `ArmpotView`, `make_armpot`.
- 데이터 키: `not_in_class_code`(true), `model_script`(`robotics/ch13/potential/runs/arm_potential.py`), `grid`(`n`, `start_deg`, `step_deg`, `order`, `bits`), `arm`, `constants`, `start`, `goal`, `checked_poses`(47), `runs`의 `"0.4"`와 `"0.1"`(d₀마다 `ga_na`, `na_ga`, `na_na`, `basin`), `probes`, `printed`, `labels`, `title`, `caption`, `alt`.
- 확인한 숫자: `arm_potential.py`의 출력과 모두 같습니다. d₀ 0.4m에서 가 → 나는 (−2.47°, 10.60°)에 서고 나까지 1.564rad, 나 → 가는 (62.02°, 36.37°)에 1.433rad, 나 → 나는 (70.23°, 21.29°)로 0.299rad 밀려납니다. 10도 간격 출발점 935곳 가운데 90곳이 나 둘레의 쉼 자리에 닿고, 나머지는 국소 최소점 8곳에 섭니다. d₀ 0.1m에서 가 → 나는 (9.00°, 8.81°)에 1.377rad, 쉼 자리에 닿는 곳은 92곳, 국소 최소점은 10곳입니다. `test_fig3d.js`의 `armpot` 절이 브라우저의 팔 퍼텐셜과 굴리기를 `probes`와 `runs`에 견줍니다.
- 다시 쓴 것: 모형은 `arm_potential.py`의 함수를 그대로 쓰고 값만 사전으로 넘깁니다. 색의 범위는 평면 그림처럼 0에서 자른 높이 8까지입니다.
- 교안의 뷰어에는 싣지 않습니다(교안에 같은 그림이 없습니다).
- 페이지 조각:

  ```html
  <div class="fig3d" data-fig="armpot" data-src="data/armpot.json"><p class="fig3d-fallback">이 자리의 3차원 그림은 WebGL을 쓰는 브라우저에서 보입니다. 팔의 퍼텐셜을 관절 공간의 높이로 세우면, 공이 서는 국소 최소점이 우묵한 곳으로 보입니다.</p></div>
  ```

  ```python
  "armpot": ("어깨와 팔꿈치 각도의 관절 공간에 팔의 퍼텐셜 등고선을 그리고, 자세 가에서 굴린 공이 국소 최소점에서 멈추는 길을 그린 그림.",
             "평면 그림: 팔의 퍼텐셜 등고선(높이 8에서 자름), 가에서 굴린 길(1.564rad 남음), 멈춘 곳, 나 둘레의 쉼 자리.",
             "팔의 퍼텐셜을 관절 공간의 높이로 세우면, 공이 서는 국소 최소점이 우묵한 곳으로 보입니다.", False),
  ```

- 제안 캡션: 수업 코드에 없는 예입니다. 18차시 퍼텐셜의 그릇과 언덕을 두 링크 팔의 관절 공간에 옮기면, 가에서 굴린 공도 국소 최소점 (−2.47°, 10.6°)에서 섭니다. 10도 간격 출발점 935곳 가운데 나 둘레의 쉼 자리에 닿는 곳은 90곳입니다. 같은 가 → 나를 PRM은 3.684rad 경로로 풉니다(교안 path 51쪽).

### 8. cspace3: 3관절 팔의 관절 공간 (새 쌍)

- 파일: `data/cspace3.json`, `img/cspace3.png`, `Cspace3View`와 부품 `CellBoxes`, `Arm3Top`, `make_cspace3`과 `arm3_planar_distances`(2026-12-22에 바꾼 이름. 기둥까지 거리와 팔 자신의 짝을 따로 돌려줍니다).
- 데이터 키: `arm`(`lengths`, `radii`, `base_z`, `limits_deg`, `start_deg`, `goal_deg`), `pillars`, `pillar_z`, `grid`(`step_deg` 5, `axes_deg`, `shape` [69, 61, 61], `count`, `margin_m`, `blocked_bits`, `touch_bits`, `blocked`, `touch`, `seconds`, `per_check_us`, `planar_vs_mujoco`), `samples`(무작위 400자세의 MuJoCo 거리), `plan`, `paths`(`raw_deg`, `short_deg`), `line`, `deck_p47`, `printed`(`b18_scene.py`), `labels`, `title`, `caption`, `alt`.
- 확인한 숫자:
  - 격자: 69 × 61 × 61 = 256,749자세. 여유 30mm보다 가까움 65,071곳(25.3%), 닿음 41,857곳. 거리는 수업 `실습장면.충돌검사기`의 `거리`(MuJoCo)로 쟀습니다.
  - 교안 path 77쪽: 관절 한계, 시작 179mm, 목표 83mm, 곧게 이으면 부딪힘(True). `b18_scene.py`를 따로 돌린 네 줄과 같습니다. 데이터는 0.1mm까지 적어(178.8, 82.5) 반올림 전의 값으로 견주었습니다.
  - 교안 path 79쪽: RRT 반복 1083, 나무 점 596, RRT 꼭짓점 32, 지름길 꼭짓점 5, 경로 7.127rad. 충돌 검사 수는 교안 12219, 이 PC 12231입니다. `b20_execute.py`의 차이와 같습니다. 원인은 2026-12-22에 찾았습니다(검사점 수의 올림, `../STATE.md`의 "검사 (ch13:check)").
  - path2 128쪽: 곧은 선 201곳, 가장 깊이 −62.7mm. 진행 66.5%와 30mm 아래 구간 17~81.5%를 교안은 66%, 17~82%로 적었습니다. 파이썬의 반올림(가까운 짝수로)과 같습니다.
  - 교안 path 47쪽: 3관절 2도 칸 583만 개, 5.8초. 교안은 칸 하나에 1마이크로초로 쳤습니다(쪽에 "걸린다고 친 값"이라고 적혀 있습니다). 이 PC의 수업 검사기는 자세 하나에 14~18마이크로초가 걸려, 그림 아래 글이 같은 빠르기의 583만 칸 시간을 함께 적습니다.
  - 브라우저의 평면 거리 식(`arm3Distance`): MuJoCo 거리와 −50mm 위에서 0.001mm 안으로 같고, 그보다 깊이 파고든 16자세에서만 0.46mm까지 다릅니다. 30mm와 0mm의 어느 쪽인지는 256,749자세 모두에서 같습니다(`test_fig3d.js`의 `cspace3` 절이 모든 자세를 두 비트 격자에 견줍니다).
- 다시 쓴 것: 장면의 값(팔, 기둥, 높이)은 `arm3`와 같은 꼴입니다. `CellBoxes`는 여러 공을 한 번에 그리던 방식(instanced mesh)을 상자로 바꾼 것이고, `Arm3Top`은 `ArmWork`를 세 관절과 기둥 둘레 30mm 고리로 넓힌 것입니다. 경로는 `PolyTube`, 거리 띠는 `Strip`, 따라가기는 `usePlayer`입니다.
- 3차원 그림의 조작: 덩어리 기준(30mm, 0mm), 자르는 면 손목 q₃ 막대와 "면 위쪽 덩어리 감추기", 보일 경로, 점이 따라갈 경로, 경로 위 위치 막대와 따라가기, 탐침 q₁, q₂, q₃ 막대, 위에서 본 팔, 경로를 따라 잰 거리 띠.
- 페이지 조각:

  ```html
  <div class="fig3d" data-fig="cspace3" data-src="data/cspace3.json"><p class="fig3d-fallback">이 자리의 3차원 그림은 WebGL을 쓰는 브라우저에서 보입니다. 어깨, 팔꿈치, 손목 각도의 상자 안에서 팔이 기둥에 닿는 자세가 덩어리로 보이고, 곧은 선이 덩어리를 지나는 것과 RRT 경로가 돌아가는 것이 보입니다.</p></div>
  ```

  ```python
  "cspace3": ("손목 각도를 35도와 45도로 고정한 어깨와 팔꿈치 각도의 단면 두 칸에 기둥에 닿는 자세의 띠 셋과 곧은 선, 지름길 경로를 그리고, 아래 칸에 곧은 선을 따라 잰 팔과 기둥 사이 거리를 그린 그림.",
              "평면 그림: 손목 q₃ = 35°와 45°의 단면(진한 회색은 닿음, 옅은 회색은 여유 30mm 안), 곧은 선(보라 점선)과 지름길 경로(초록), 곧은 선을 따라 잰 거리(가장 깊이 −62.7mm).",
              "어깨, 팔꿈치, 손목 각도의 상자 안에서 팔이 기둥에 닿는 자세가 덩어리로 보이고, 곧은 선이 덩어리를 지나는 것과 RRT 경로가 돌아가는 것이 보입니다.", False),
  ```

- 제안 캡션: 세 관절 팔의 관절 공간은 상자입니다. 5° 간격 256,749자세를 수업 충돌 검사기로 재면 25.3%가 여유 30mm 안에 듭니다. 시작과 목표는 덩어리 밖에 있지만 곧은 선은 덩어리를 지나고(교안 path 77쪽), RRT 경로와 지름길 경로(7.127rad)는 돌아갑니다(79쪽). 교안 47쪽의 차원의 저주(curse of dimensionality)를 3축에서 직접 세어 봅니다.

### 10. fkpath: 관절 공간의 길, 작업 공간의 길 (새 쌍, 데이터는 `smooth.json`)

- 파일: `img/fkpath.png`(`make_smooth`가 함께 그림), `FkpathView`(`SmoothView`를 손끝 모드로 연 것), 데이터는 `smooth.json`의 `fkpath`와 `tip`, `singular_band_deg`.
- 확인한 숫자: 교안 path 67쪽의 손끝 경로 1.348m, 곧은 거리 1.029m(1.31배), 받침에서 가장 가까울 때 0.371m, det J가 가장 작을 때 0.0600(팔꿈치 30.0°). 고친 사본의 `b16_fk_path.py`가 찍은 줄과 교안 글에 견주었습니다. `test_fig3d.js`의 `smooth` 절이 곡선을 따라 순운동학과 det J = L₁L₂ sin q₂를 다시 셉니다.
- 다시 쓴 것: 평면 그림은 `b16_fk_path.py`가 그리는 그림(아홉 자세와 손끝 길)과 같은 방법이고, `outputs/fk_path.patched.png`와 같습니다. 특이점 띠는 팔꿈치 0°와 ±180° 둘레 15°입니다(교안 69쪽의 예).
- `ch13:write`에 알릴 것: `page/build.py`의 `figure_pair()`와 `copy_assets()`는 `data/<키>.json`이 있다고 여깁니다. `fkpath`는 `data/smooth.json`을 읽으므로, 예를 들어 `DATA_OF = {"fkpath": "smooth"}` 같은 짝을 두고 세 곳(파일 확인, `data-src`, 복사)에서 쓰면 됩니다. `smooth.json`은 `smooth` 쌍 때문에 이미 복사됩니다.
- 페이지 조각:

  ```html
  <div class="fig3d" data-fig="fkpath" data-src="data/smooth.json"><p class="fig3d-fallback">이 자리의 3차원 그림은 WebGL을 쓰는 브라우저에서 보입니다. 관절 공간의 안전 스플라인을 작업 공간의 손끝 자취로 옮기고, 곡선을 따라 잰 야코비안 행렬식(det J)을 띠로 보입니다.</p></div>
  ```

  ```python
  "fkpath": ("세 원기둥 장애물 사이에서 두 링크 팔이 안전 스플라인을 따라 움직일 때의 아홉 자세와 손끝이 지나간 길을 위에서 본 그림.",
             "평면 그림: 안전 스플라인을 따라 움직이는 팔의 아홉 자세와 손끝 경로(1.348m). 회색 원은 장애물입니다.",
             "관절 공간의 안전 스플라인을 작업 공간의 손끝 자취로 옮기고, 곡선을 따라 잰 야코비안 행렬식(det J)을 띠로 보입니다.", False),
  ```

- 제안 캡션: 같은 곡선을 손끝으로 보면 손끝은 1.348m를 지나갑니다. 시작과 끝 사이 곧은 거리 1.029m의 1.31배입니다(교안 path 67쪽, 책 그림 13.8). 관절 공간에서 짧게 다듬은 길이 작업 공간에서도 짧은 것은 아닙니다. 아래 띠의 야코비안 행렬식(Jacobian determinant) det J는 팔꿈치 30.0°에서 가장 작은 0.0600입니다.

### 12. arm3-labs: 곧게 잇기, 여유 0, 30, 60mm, kp 200 (기존 쌍 `arm3`)

- 파일: `arm3.json`에 더했고 `arm3.png`는 바이트까지 그대로입니다. `Arm3View`를 다시 썼습니다(실행 여섯).
- 데이터 키: `runs`에 `straight`(종류 `line`, 201곳), `margin0`(종류 `run`, `plan` 포함), `margin60`(종류 `tree`: `tree_cdeg_i16`, `parents_u16`, `tree_n` 2749, `iterations` 8000), `kp200`을 더했습니다. `planned`와 `direct`에는 `qd`, `lag_max_deg`, `kind`, `kp`를, `planned`에는 계획 정보 `plan`을 더했습니다. 맨 위에 `kv`, `lag_example`, `deck_lag`, `lab_files`, `lab_deck_pages`를, `printed`에 `lab20a_margin.py`, `lab20b_kp.py`를 더했습니다.
- 확인한 숫자:
  - `lab20a_margin.py`: 여유 0mm는 RRT 1063번, 경로 6.258rad, 9.23초, 실행 중 가장 좁은 거리 −0.2mm, 기둥과 닿은 걸음 22번. 여유 30mm는 `b20_execute.py`의 계획한 궤적과 배열까지 같습니다(assert). 여유 60mm는 8000번 안에 길을 못 찾고 나무 점 2749개입니다. 교안 path 83쪽의 실습(여유 0.0, 0.06)과 같습니다.
  - `lab20b_kp.py`: kp 50은 뒤처짐 [1.85 0.55 0.22]도, 가장 좁은 거리 35.2mm(교안 path 79쪽과 같음), kp 200은 [0.85 0.21 0.04]도, 34.4mm.
  - 교안 path 81쪽: kv 1.732 / 0.581 / 0.245(MuJoCo가 dampratio 1로 정한 값), 어깨의 어림 1.732 × 0.946 ÷ 50 = 0.033rad ≈ 1.9도. 데이터의 예는 5.018초에 뒤처짐 1.851°, q̇ 0.9455rad/s, 어림 1.877°입니다.
  - path2 128쪽: 곧게 잇기의 −62.7mm, 66.5%, 30mm 아래 17~36%와 50~81.5%, 0 아래 20~32.5%와 54.5~78%.
  - 실습 실행은 이 과정 안에서 수업 함수로 다시 돌리고, 수업 스크립트 두 개를 각자의 프로세스로 돌린 출력과 줄마다 같은지 확인합니다(`robotics/en/13-path-planning/outputs/lab20a_margin.txt`, `lab20b_kp.txt`와도 같습니다). 모든 실행에서 브라우저의 평면 거리 식과 MuJoCo 거리의 차는 가장 커도 0.008mm입니다.
- 다시 쓴 것: 실행 기록을 줄이는 `run_frames`, `pick_frames`, `tip_trail`(2026-12-08)을 그대로 쓰고 `lab_frames`가 관절 속도와 뒤처짐을 더합니다. kp는 `실행도구.XML`을 잠시 바꿔 끼우고 되돌립니다(`lab20b_kp.py`와 같은 방법).
- 3차원 그림의 조작: 실행 기록 여섯(계획한 궤적, 한 번에 목표, 곧게 잇기, 여유 0mm, 여유 60mm, kp 200), 재생, 시각 막대(곧게 잇기는 진행 %, 나무는 막대 없음), 빠르기. 읽는 글에 뒤처짐(목표 − 실제)과 어림 kv·q̇/kp.
- 페이지 조각: 이미 있습니다(`data-fig="arm3"`, 위아래 놓기).
- 제안 캡션(더할 문장): 3차원 그림에 실습 넷을 더했습니다. 곧게 잇기(운동학만)는 진행 66.5%에서 −62.7mm까지 파고듭니다(path2 128쪽). 여유 0mm로 계획하면 실행에서 기둥에 닿고(−0.2mm, 22걸음), 60mm로는 8000번 안에 길을 못 찾습니다(교안 path 83쪽). kp를 200으로 올리면 어깨의 뒤처짐이 1.85°에서 0.85°로 줄고, 뒤처짐은 kv·q̇/kp로 어림됩니다(81쪽).

### 14. bfs-hole: 벽에 구멍을 내면 (기존 쌍 `bfs`)

- 파일: `bfs.json`에 `map`과 `hole`(`row` 2, `from` `.S..#..G..`, `to` `.S.....G..`, `map`, `steps`)을 더했습니다.
- 확인한 숫자: 교안 path 36쪽의 구멍 낸 줄. 목표까지 10걸음이 6걸음으로, 가장 먼 칸은 11걸음입니다. `test_fig3d.js`의 `bfs hole` 절이 브라우저의 BFS(`bfsSteps`)로 두 지도를 다시 셉니다.
- 다시 쓴 것: BFS는 수업 `b04_bfs_wave.py`의 이웃 순서를 따릅니다.
- 페이지 조각: 이미 있습니다(`data-fig="bfs"`).
- 제안 캡션(더할 문장): '벽에 구멍 내기'를 누르면 셋째 줄의 벽 한 칸이 빠지고(교안 path 36쪽), 목표까지 10걸음이 6걸음으로 줄어듭니다.

### 15. cspace-probe: 자세 넷의 여유 재기 (기존 쌍 `cspace`)

- 파일: `cspace.json`에 `probe_poses`(교안 path 20쪽)를 더했습니다.
- 확인한 숫자: 수업 `팔공간.여유`로 잰 여유는 (0°, 90°) −70.0mm, (45°, 45°) 47.2mm, (−90°, 0°) −40.0mm, (85°, 100°) −48.2mm입니다. 교안 path 20쪽은 자세만 적고 값은 적지 않았습니다. `test_fig3d.js`의 `cspace probe poses` 절이 같은 식으로 다시 잽니다.
- 페이지 조각: 이미 있습니다(`data-fig="cspace"`).
- 제안 캡션(더할 문장): 3차원 그림의 '교안 path 20쪽 자세' 단추 넷으로 그 자세의 여유를 바로 읽습니다. 넷 가운데 (45°, 45°)만 장애물에서 47.2mm 떨어져 있고, 나머지 셋은 장애물과 겹칩니다.

## ch13:write와 site:join에 남기는 말

- `fkpath`의 데이터는 `smooth.json`입니다(10번 항목). `page/build.py`에 짝 하나를 더해야 합니다.
- 같은 그림을 한 페이지에 둘 이상 두어도 됩니다. 두 번째 그림은 `window.__fig3d.views`에 `<키>-2`로 들어가고, 단추 묶음의 이름도 따로 씁니다. 이 단계 전에는 `potential`의 주기 단추 묶음이 이름 `period` 하나를 함께 써서, 같은 페이지의 두 그림이 서로의 단추를 끌 수 있었습니다.
- 교안 뷰어(site:join)에 이을 곳은 `plan.json`의 `viewer`에 있습니다. `sampling`(path 51쪽, 52쪽은 `data-mode="seeds"`), `smooth`(61쪽), `fkpath`(67, 68쪽), `potential`(44, 46쪽), `navfn`(45쪽), `cspace3`(77쪽), `arm3`(80쪽), `bfs`(24쪽), `cspace`(17쪽). `armpot`은 싣지 않습니다.
- 새 데이터는 합쳐 약 410KB이고 `arm3.json`이 185KB 늘었습니다(계획의 어림은 80KB). 늘어난 것은 대부분 여유 60mm의 나무(2,749점)와 실행 넷의 기록입니다. 그림은 화면 가까이 올 때만 데이터를 받습니다.
- 3차원 그림의 실제 보기 화면(로그인한 브라우저, 휴대폰의 손가락 조작)은 사이트에 넣은 뒤 따로 봐야 합니다. headless Edge는 게시된 artifact를 열 수 없습니다.

## 사고와 기록 고침

- 2026-12-15 14:48: 이 단계의 패치 스크립트(`patch/gen_ext.py`, 스크래치)가 `gen_figures.py`를 잘못된 `newline` 인자로 열어 파일이 0바이트가 되었습니다. 14:52에 git checkout 없이 되살렸습니다. `git show HEAD:`로 스크래치에 받은 판에 이 단계의 패치를 기록 순서대로 다시 적용하고(`tools/replay.sh`), 고친 `gen_ext.py`를 적용했습니다. 패치가 찍은 줄 번호가 처음 적용 때와 같았고, 모든 그림을 다시 만들어 기존 필드와 그림이 앞서 저장한 사본과 같음을 확인했습니다(14:59).
- 진행 파일의 처음 두 시각(14:35, 14:55)은 어림이었고 실제 시각은 약 20분 앞이었습니다. 14:44 줄에 고쳐 적었습니다.
