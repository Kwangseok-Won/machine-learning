# 교안 path의 인터랙티브 실습 계획 (13장)

2026-12-15에 실행 codex-1214의 단계 path:survey가 썼습니다. 계획만 세웠고 아무것도 만들지 않았습니다. 같은 내용을 기계가 읽는 꼴로 `plan.json`에 적었습니다. 만드는 단계(ch13:fig, ch13:widgets, ch13:write)는 두 파일을 함께 읽습니다. 숫자의 전체 목록과 출처는 `plan.json`의 `numbers`에 있습니다.

## 1. 무엇을 하려는가

학습자의 말(2026-12-14)입니다.

> * `C:\opt\sesac\robotics\docs\추정과제어-4일차_보완.pdf` 에서 3차원으로 나타낼만한 자료는 평면 figure 옆에 인터랙티브 r3f 실습 자료로 나란히 배치
> * 미련하게 모든 것을 처음부터 생성하려 하는 것보단 [강의 코드 실험실 (사본)](https://claude.ai/artifact/G5DGdxk36np2qS89j4eXZd) 에서 뽑아낼 수 있는 것이 있다면, 토큰과 작업 시간을 절약할 수 있을 듯
> * 페이지 51의 `13.4 16차시의 자세 가 → 나를 세 방법으로`
> * 페이지 61의 `13.5 스플라인이 장애물을 파고들었다`
> * 그 외 3차원이 아니더라도 인터랙티브 실습 자료를 넣을만한 곳이라면 생성하여 삽입
> * 퍼텐셜 필드 관련 자료는 더욱 자세히 설명해야 함 (modernrobotics 10-6, columbia potentialfield.pdf, mcgill hsafad robotics)

- 교안 path는 `추정과제어-4일차_보완.pdf`(90쪽)이고, 사이트에서는 그림이 있는 교안 `path`입니다. 2026-12-07 수업에서 16~18차시를 57쪽까지 배웠습니다. 90쪽 전체는 16~20차시를 다룹니다.
- 같은 내용의 개정 증보판이 path2(157쪽)입니다. 사이트에서는 글만 보이는 교안이고, 13장 페이지는 path2의 쪽을 인용합니다. 두 교안의 쪽 지도는 9절에 있습니다.
- 학습자가 이름을 댄 51쪽과 61쪽은 어떤 경우에도 평면 그림 옆에 3차원 보기를 받습니다(`sampling`, `smooth`).
- 퍼텐셜 필드(potential field)의 글은 같은 물결의 단계 pot:read가 세 자료를 끝까지 읽고 `robotics/ch13/potential/draft.md`에 씁니다. 이 계획의 퍼텐셜 항목은 그 초안의 실습 제안을 받아들일 자리를 남겨 둡니다.

## 2. 한눈에

| 순서 | id | 종류 | 만드는 단계 | 13장 페이지 자리 | 교안 path 쪽 | 크기 |
|---|---|---|---|---|---|---|
| 1 | `sampling` | 3D 새 보기 | ch13:fig | s18-5 | 48~52, 55 | L |
| 2 | `smooth` | 3D 새 보기 | ch13:fig | s19-2 | 59~61 | L |
| 3 | `potential-explore` | 3D, potential 넓히기 | ch13:fig | s18-2 | 40~44, 55 | M |
| 4 | `forces` | 2D | ch13:widgets | s18-2 | 9, 41, 42, 44 | S |
| 5 | `navfn-anywhere` | 3D, navfn 넓히기 | ch13:fig | s18-3 | 45, 46 | S |
| 6 | `armpot` | 3D 새 보기, 조건부 | ch13:fig | s18-2 끝 | 40, 44, 51 | M |
| 7 | `search` | 2D | ch13:widgets | s17-5 | 26~34, 36 | L |
| 8 | `cspace3` | 3D 새 보기 | ch13:fig | s20-3 | 18, 47, 75~78 | L |
| 9 | `trapezoid` | 2D | ch13:widgets | s19-3 | 62~64, 71 | S |
| 10 | `fkpath` | 3D, smooth 넓히기 | ch13:fig | s19-5 | 67~69 | M |
| 11 | `timing` | 2D | ch13:widgets | s19-4 | 65, 66, 71 | M |
| 12 | `arm3-labs` | 3D, arm3 넓히기 | ch13:fig | s20-5~s20-7 | 77, 79~81, 83 | M |
| 13 | `rule` | 2D | ch13:widgets | s16-2 | 7~10 | S |
| 14 | `bfs-hole` | 3D, bfs 넓히기 | ch13:fig | s17-2 | 24, 25, 36 | XS |
| 15 | `cspace-probe` | 3D, cspace 넓히기 | ch13:fig | s16-5 | 15~17, 20 | XS |

- 크기: 줄 수는 데이터 만들기(maker)와 보기(또는 위젯)를 합친 어림입니다. XS는 100줄이 안 되는 일, S는 100~250줄, M은 250~350줄, L은 450줄이 넘고 데이터 만들기와 시험도 큰 일입니다. 항목마다의 줄 수와 데이터 크기 어림은 `plan.json`의 `size`에 있습니다.
- 3차원 항목은 열(ch13:fig)입니다. 새 보기는 넷(`sampling`, `smooth`, `cspace3`, 조건부 `armpot`)입니다. 나머지 여섯은 다른 보기를 넓힙니다. 기존 보기 다섯(potential, navfn, arm3, bfs, cspace)과 이 계획의 새 보기 smooth입니다.
- 2차원 실습은 다섯(ch13:widgets)입니다. 실험실 사본에서 그대로 싣는 항목(종류 lab)은 없습니다. 까닭은 5절에 있습니다.
- 차례는 값어치 순서입니다. 학습자의 두 쪽이 먼저, 그다음 퍼텐셜 필드, 그다음 나머지입니다. 두 만드는 단계는 같은 물결에서 따로 일하므로, 각자 자기 항목을 이 차례대로 만듭니다.

## 3. 두 가지 실행: 교안의 숫자와 이 컴퓨터의 숫자

- `arm_cspace.segment_in_collision`은 검사점 수를 `int(np.ceil(np.linalg.norm(q2 - q1) / resolution)) + 1`로 셉니다. 이 컴퓨터에서는 RRT의 한 걸음 0.2rad를 간격 0.02로 나눈 값이 10을 아주 조금 넘을 때가 있습니다. 그러면 검사점이 하나 늘고, 씨앗 0에서는 그 점이 장애물을 0.005mm 파고드는 가지 하나를 막아 그 뒤의 나무가 달라집니다. 난수는 그대로입니다(2026-12-22에 고침, `../STATE.md`의 "검사 (ch13:check)").
- 그 한 줄만 `... / resolution - 1e-9)) + 1`로 고친 스크래치 사본(고친 사본)은 b11, b12, b13, b16, lab19b에서 교안의 숫자를 모두 냅니다. `outputs/*.patched.txt`가 그 출력입니다.
- 실험실 사본에 저장된 강사 PC의 실행은 이 컴퓨터의 숫자와 같습니다(b11의 RRT 617번, 나무 점 204개, 7.601rad 등). b13과 b16은 강사 PC에서도 RuntimeError로 멈췄습니다. 그러니 책 그림 13.5와 13.6은 고친 사본으로만 다시 그릴 수 있습니다.
- 그래서 51쪽과 61쪽의 보기는 고친 사본의 실행을 기본으로 보이고, 그 사실을 보기의 글에 밝힙니다. 51쪽 보기에는 '이 컴퓨터 그대로' 실행으로 바꾸는 전환을 둡니다. 61쪽은 수업 코드 그대로면 그림이 없으므로(멈춤) 글로만 밝힙니다.
- 수업 함수는 고치지 않습니다. 고친 사본은 스크래치에만 만듭니다. 반복마다 뽑은 표본처럼 수업 함수가 돌려주지 않는 값은 `np.random.Generator`를 감싸 기록하는 대리 객체로 얻습니다.
- 교안에 숫자가 없는 값(출발점 넷의 결과, w = 1.5, 3, 5의 결과, 구멍 낸 BFS 등)은 우리 실행 값입니다. 페이지에도 그렇게 적습니다.
- 수업 코드는 강의 저장소 `src/13-path-planning`의 HEAD(84266b6)를 스크래치에 꺼내 씁니다. 이 폴더는 4b53140 뒤로 바뀌지 않았습니다. 학습자가 작업 트리에서 고친 파일(b02, b03, b05, b08, b09, b11, b20, lab20a)은 쓰지 않습니다.

## 4. 항목별 계획

### 1. `sampling`: 자세 가 → 나를 세 방법으로 (path 51쪽)

- 자리: s18-5(13.4 표본 기반 계획(sampling-based planning): PRM, RRT, RRT*). s18-6(시드)은 이 보기의 씨앗 막대로 잇습니다.
- 옆 그림: 새 평면 그림 `img/sampling.png`. 책 그림 13.5를 고친 사본의 `b11_prm_rrt.py` 실행으로 다시 그립니다. 세 칸은 PRM 길 지도(roadmap), RRT 나무, 3000번 돈 RRT*이고, 축은 어깨와 팔꿈치 각도(도)입니다.
- 독자가 바꾸는 것: 방법(PRM, RRT, RRT*), 실행(교안과 같은 실행, 이 컴퓨터 그대로), 자라기 막대(반복마다 표본, 가장 가까운 점, 새 점과 버린 표본: path 49쪽의 단계), RRT* 눈금(500, 1000, 2000, 3000번째), PRM 길 지도, 교안 직접 실행 값(PRM 표본 수 30, 100, 300과 RRT 걸음 0.1, 0.2, 0.4rad: path 55쪽, path2 75쪽), 접기(평면, 원기둥, 고리(torus)), 경로 위 자세(재생, 위치 막대), 씨앗 0~19.
- 보는 것: 같은 관절 공간(joint space)에서 세 방법이 찾은 길, 한 걸음씩 뻗는 나무, 경로를 따라 움직이는 점과 그 자세의 팔, 경로 아래 여유(clearance) 그래프(mm, 0 아래는 부딪힘). 고리로 접으면 수업 코드의 계획기(planner)가 정사각형의 끝과 끝이 이어진 길을 쓰지 않는 것도 보입니다.
- 숫자: 곧은 선 1.841rad, 부딪힘 True. PRM 점 302개, 간선 1491개, 3.684rad(두 실행 같음). RRT는 교안 599번, 201개, 6.623rad이고 이 컴퓨터 617번, 204개, 7.601rad. RRT* 가장 좋은 경로는 교안 inf, 4.873, 3.653, 3.528rad이고 이 컴퓨터 inf, 6.168, 3.674, 3.536rad. 씨앗 스무 개는 교안 평균 5.72rad에 아래로 돈 경로 5개, 이 컴퓨터 평균 5.77rad에 6개.
- 수업 코드: `b11_prm_rrt.py`, `b12_rrt_seeds.py`, `sampling_planners.PRM`, `sampling_planners.RRT`(RRT*는 `star=True, max_iter=3000`), `path_length`, `arm_cspace.in_collision`, `segment_in_collision`, `clearance`, `joint_points`, `joint_space_map`.
- 가져다 쓰는 것: FIG의 `CspaceView`에서 관절 공간 면과 접기(`foldAt`, `cspaceTexture`, `densify`), `ArmSketch`, `Range`, `Stage`, `PolyTube`, `InstancedBalls`. 이것을 두 보기가 함께 쓰는 부품으로 꺼냅니다(복사하지 않습니다). `gen_figures.py`의 `make_cspace`가 만드는 격자도 함수 하나로 묶어 함께 씁니다. 실험실 사본의 b11, b12 실행은 '이 컴퓨터 그대로'를 맞춰 보는 기준으로만 씁니다.
- 겹침: cspace 보기(s16-5)가 같은 관절 공간, 곧은 선, PRM 경로를 보입니다. 새 보기는 같은 부품을 쓰는 다른 그림 쌍이고, cspace는 자기 자리와 역할(관절 공간이 고리라는 것)을 그대로 지킵니다.
- 교안 뷰어: path 51쪽 옆에 이 보기, 52쪽 옆에 같은 보기의 씨앗 모드(6절). path2 71, 72쪽에는 링크 한 줄.
- 크기: L. maker 약 250줄, fig3d 약 450줄(공유 부품 정리 포함), 데이터 150~250KB.

### 2. `smooth`: 스플라인이 장애물을 파고든 곳 (path 61쪽)

- 자리: s19-2(13.5 지름길과 3차 스플라인).
- 옆 그림: 새 평면 그림 `img/smooth.png`. 책 그림 13.6이고, 고친 사본에서 `b13_smooth.py` 자신이 그리는 그림입니다(창: 어깨 -60~120도, 팔꿈치 -20~180도).
- 독자가 바꾸는 것: 곡선(RRT 그대로, 지름길(shortcutting), 3차 스플라인(cubic spline), 안전 스플라인) 켜고 끄기, 가운데 점 넣기 횟수 0~3, 접기와 교안 그림의 창으로 당겨 보기, 경로 위 자세, 평면 그림처럼 보기 단추. 선택으로 여유 높이 모드(창 안의 여유 c(q)를 높이로 세우고 0 높이에 물 면을 두는 그림)가 있습니다. 비용이 크면 빼도 됩니다.
- 보는 것: 꼭짓점 4개를 스플라인으로 이으면 꼭짓점 사이에서 곡선이 부풀어 장애물을 36.6mm 파고듭니다. 가운데 점을 세 번 넣으면 곡선이 꺾은선에 붙어 여유 4.7mm로 안전해집니다. 작업 공간(task space) 그림에서는 장애물 원 안으로 들어간 링크 부분을 빨갛게, 깊이를 mm로 보입니다. 아래 띠는 곡선을 따라 잰 여유입니다.
- 숫자: RRT 그대로 꼭짓점 35개, 6.623rad. 지름길 뒤 4개, 4.953rad. 스플라인 5.369rad, 가장 좁은 여유 -36.6mm. 안전 스플라인 4.975rad, 4.7mm, 3번 만에 경유점(waypoint) 4 → 25개, 곧 $(4-1)\times 2^3+1$. 가운데 점 1, 2번 뒤의 여유는 교안에 없으므로 우리 실행 값입니다. 이 컴퓨터 그대로는 `b13_smooth.py`가 RuntimeError로 멈추고, 강사 PC도 종료 코드 1로 같습니다.
- 수업 코드: `b13_smooth.py`, `sampling_planners.RRT`, `shortcut`(attempts 200), `time_parameterization.spline`(count 2000), `safe_spline`(max_rounds 6), `arm_cspace.clearance`.
- 가져다 쓰는 것: `sampling`의 공유 부품. potcut의 `CamMove`와 정면 단추. `outputs/b13_smooth.patched.txt`와 `smooth.patched.png`는 시험의 기준입니다.
- 겹침: `sampling`과 같은 RRT 경로(씨앗 0)를 같은 실행에서 얻습니다. `fkpath`가 이 보기를 넓힙니다.
- 교안 뷰어: path 61쪽 옆에 이 보기. path2 87, 88쪽에는 링크.
- 크기: L. maker 약 150줄, fig3d 약 300줄, 데이터 약 80KB.

### 3. `potential-explore`: 어디서 굴려도, 세기를 바꿔도 (path 40~44쪽)

- 자리: s18-2. 기존 쌍 potential을 넓힙니다. 평면 그림은 그대로입니다.
- 독자가 바꾸는 것: 출발점(교안 직접 실행의 넷 (0, 1), (0, 2.3), (1.5, 2.2), (2.5, 0)과 면을 눌러 고르기), 굴리기(재생, 0~60초), 끌기 세기 $k$(`ATTRACTIVE_GAIN`), 밀기 세기 $\eta$(`REPULSIVE_GAIN`), 밀기 범위 $d_0$(`REPULSIVE_RANGE`)와 '수업 값으로' 단추. pot:read 초안의 실습 제안 가운데 이 보기로 되는 것도 여기에 넣습니다.
- 보는 것: 출발점마다 공이 내리막만 따라 굴러간 길과 멈춘 곳, 그리고 세기에 따라 바뀌는 높이 면과 국소 최소점(local minimum)의 자리와 깊이. 공은 b08처럼 0.01초마다 $-\nabla U$ 쪽으로 움직이고 속도는 0.5m/s에서 깎입니다.
- 숫자: 멈춘 곳 (1.702, 1.0), 목표까지 1.298m, 벽까지 0.198m, 높이 0.90745(path 44쪽). 대입하면 $\tfrac12\cdot1.298^2=0.842$와 $\tfrac12\cdot0.02\,(1/0.198-1/0.4)^2=0.065$, 합 0.907입니다(path 41쪽). 수업 값은 $k=1.0$, $\eta=0.02$, $d_0=0.4$m입니다. 출발점 넷의 결과는 교안에 없으므로 우리 실행 값입니다.
- 수업 코드: `potential_field.potential`, `negative_gradient`, `ATTRACTIVE_GAIN`, `REPULSIVE_GAIN`, `REPULSIVE_RANGE`, `u_wall_scene.distance_to_wall`, `pointbot.limit_speed`, `b08_potential.py`의 걷기.
- 가져다 쓰는 것: `test_fig3d.js`의 potential 절에 있는 JS(퍼텐셜과 벽까지 거리를 수업 코드와 같은 연산 순서로 옮긴 것)를 fig3d.js의 공유 수식으로 옮기고 내리막과 속도 제한을 더합니다. 높이 면을 다시 셀 때 기존의 자르기(벽 항 3)와 정규화를 지킵니다. 실험실 사본이 `potential_field.py`와 `b08_potential.py`에 둔 숫자 목록(api/params: 끌기 세기 1.0, 밀기 세기 0.02, 밀기 범위 0.4, 주기 0.01초, 6000걸음)은 막대로 쓸 숫자를 고른 근거입니다.
- 겹침: potential을 넓힙니다. potcut(줄 y = 1의 단면)은 그대로 둡니다.
- 교안 뷰어: path 44쪽과 46쪽(책 그림 13.4) 옆에 potential 보기. 40쪽은 기존 쌍 potcut.
- 크기: M. fig3d 약 250줄, maker 약 40줄, 데이터 약 20KB 더.

### 4. `forces`: 끌기와 밀기가 비기는 자리 (path 41, 42, 44쪽과 9쪽)

- 자리: s18-2의 potcut 쌍 아래. s16-2의 규칙 로봇 글에서 이리로 링크합니다.
- 독자가 바꾸는 것: 위에서 본 ㄷ자 장면에서 점 옮기기(마우스, 화살표 키), 줄 $y=c$의 높이, $k$, $\eta$, $d_0$, '규칙 로봇과 견주기' 전환.
- 보는 것: 점마다 끌기 $k\,(x_\mathrm{goal}-x)$와 밀기 $\eta\,(1/d-1/d_0)\,(1/d^2)\,\hat n$, 그리고 둘의 합. 줄 위에서는 두 힘의 그래프와 합이 0이 되는 곳(1.702, 1.0). 규칙 로봇은 끌기 0.5와 밀기 0.5가 비기는 $d=0.2$m에서 멈춥니다(path 9쪽).
- 숫자: $d=0.198$m에서 밀기 약 1.30, $d=0.05$m에서 140(path 42쪽). 멈춘 자리의 끌기 1.298. 규칙 1의 1.95 → 0.5, 규칙 2의 0.5(path 9쪽).
- 수업 코드: `potential_field.negative_gradient`, `u_wall_scene.distance_to_wall`, `decide`, `pointbot.limit_speed`.
- 가져다 쓰는 것: `potential-explore`와 같은 수식. 위젯은 fig3d를 쓰지 않으므로 `robotics/ch13/widgets`의 공용 모듈에 같은 수식을 두고, 두 시험이 같은 기준값 파일로 확인합니다.
- 겹침: potcut은 줄 위의 높이를, 이 실습은 같은 줄의 기울기(힘)를 보입니다.
- 크기: S. JS 약 220줄(SVG).

### 5. `navfn-anywhere`: 거리장은 어디서 출발해도 목표로 (path 45, 46쪽)

- 자리: s18-3. 기존 쌍 navfn을 넓힙니다.
- 독자가 바꾸는 것: 출발 칸(면을 누르거나 키보드로), 내려가기 재생.
- 보는 것: 목표에서 잰 남은 거리를 높이로 세운 면, 곧 거리장(navigation function)에서는 어디서 출발해도 가장 작은 이웃을 따라가면 목표에 닿습니다. 목표가 아닌 칸에는 늘 더 작은 이웃이 있기 때문입니다(path 45쪽). 같은 출발점의 퍼텐셜 공이 어디서 멈추는지 글로 견줍니다.
- 숫자: 시작 (0, 1)에서 60걸음, 3.704m(path 45쪽).
- 수업 코드: `b09_navfn.py`의 내려가기(`min`으로 `passable_neighbors` 가운데 남은 거리가 가장 작은 칸), `grid_search.search`(Dijkstra, goal None).
- 주의: navfn.json의 남은 거리는 mm 정수입니다. 반올림한 값에서는 동률이 생길 수 있습니다. 내려가기에 쓸 값은 float32로 싣거나, 여러 출발점에서 수업 함수의 길과 같은지 시험합니다. 이웃은 `NEIGHBORS` 순서로 보고, 같은 값이면 먼저 나온 이웃을 고릅니다(파이썬 `min`과 같게).
- 교안 뷰어: path 45쪽 옆에 navfn 보기.
- 크기: S. fig3d 약 100줄.

### 6. `armpot`: 팔의 퍼텐셜 (조건부)

- 조건: pot:read의 `draft.md`가 Modern Robotics 10.6(관절 공간이나 작업 공간의 퍼텐셜)을 실습 제안에 넣을 때만 만듭니다. 아니면 ch13:fig가 이 항목을 만들지 않은 것으로 BUILD-fig.md에 적습니다.
- 내용: 수업의 두 마디 팔에 관절 공간의 그릇(목표 자세 나로 끄는 항)과 장애물에 가까운 자세를 미는 언덕(여유 `arm_cspace.clearance`로 잰 항)을 세우고, 가에서 공처럼 굴려 국소 최소점에 갇히는지 봅니다. 수업 코드에 없는 조합이므로 모든 숫자는 우리 실행 값이고, 페이지에 '수업 코드에 없는 예'라고 밝힙니다.
- 가져다 쓰는 것: `sampling`의 관절 공간 부품.
- 교안 뷰어: 싣지 않습니다(같은 그림이 교안에 없습니다).
- 크기: M.

### 7. `search`: BFS, 다익스트라, A*가 칸을 꺼내는 순서 (path 26~34, 36쪽)

- 자리: s17-5(세 방법은 꺼내는 순서만 다르다). s17-3, s17-4, s17-6, s17-7에서 이리로 링크합니다.
- 독자가 바꾸는 것: 방법(너비 우선 탐색(BFS), 다익스트라(Dijkstra), A*), 휴리스틱(heuristic: 옥타일, 맨해튼), 가중치 w(1, 1.5, 2, 3, 5), 장면(섬 아래에서 위로: b05, 구석에서 구석으로: b07), 재생 빠르기와 한 칸씩, 칸 위의 g, h, f와 갈 수 있는 이웃(모서리 긁기 금지, path 26쪽), 맨해튼이 크게 어림한 칸 보기(b07).
- 보는 것: 같은 지도에서 방법마다 펼친 칸이 퍼지는 순서와 찾은 길. 다익스트라는 사방으로, A*는 길 근처만, 가중 A*는 거의 길 위만 펼칩니다(path 32쪽, 책 그림 13.3). 첫 화면은 그 그림과 같은 상태입니다.
- 숫자: b05는 이 컴퓨터에서 BFS 20997칸, 다익스트라 20993칸, A* 옥타일 3786칸, A* 맨해튼 2649칸, 가중 A* × 2 1446칸이고, 교안은 BFS 20998칸, 다익스트라 20994칸(지도가 한 칸 다릅니다: 빈칸 26929와 26928). b07은 A* 옥타일 11.810m 8347칸, 맨해튼 12.338m 231칸, 가중 × 2 12.379m 440칸, 맨해튼 넘침 21243칸(교안 21244). 직접 실행의 w = 1.5, 3, 5는 우리 실행 값입니다.
- 수업 코드: `grid_search.search`, `octile`, `manhattan`, `passable_neighbors`, `path_length`, `NEIGHBORS`, `map_prep.blocked_cells`, `inflate`, `point_to_cell`.
- 만드는 법: `search()`가 받는 통과 배열(220 × 180)을 수업 함수로 만들어 그대로 내보냅니다. inflate.json의 막힘 비트를 다시 쓰지 않습니다. 한 칸만 달라도 펼친 칸 수가 바뀝니다. JS의 힙은 (우선순위, i, j)의 사전식 순서로 꺼냅니다. 같은 칸이 같은 우선순위로 두 번 들어가는 일은 없으므로 꺼내는 순서가 파이썬 `heapq`와 같습니다. 우선순위는 같은 연산 순서로 셉니다.
- 겹침: bfs 보기(6 × 10 격자, 네 방향)와 데이터가 겹치지 않습니다.
- 크기: L. JS 약 450줄(캔버스), 기준값 약 40KB.

### 8. `cspace3`: 3관절 팔의 관절 공간 (path 77쪽, path2 128쪽)

- 자리: s20-3(부딪힘 검사는 MuJoCo에게 묻는다). 구성 공간(configuration space)의 높은 차원을 다루는 s16-6과 차원의 저주(curse of dimensionality)를 다루는 s18-4에서 이리로 링크합니다.
- 옆 그림: 새 평면 그림 `img/cspace3.png`. 손목 각 q₃를 시작(35도)과 목표(45도)에 고정한 어깨-팔꿈치 단면 두 칸과, 곧은 선의 진행(%)에 따른 팔-기둥 거리(mm) 그래프입니다(path2 128쪽 그림의 오른쪽과 같은 것).
- 독자가 바꾸는 것: 덩어리 기준(여유 30mm, 0mm), 자르는 면 q₃, 곧은 선과 RRT 경로(꼭짓점 32개)와 지름길 경로(5개) 켜고 끄기, 경로 위 점(그 자세의 3D 팔), 세 관절 막대의 탐침 자세.
- 보는 것: 세 관절의 관절 공간(어깨 ±170도, 팔꿈치와 손목 ±150도의 상자)에서 팔이 기둥에 닿는 자세가 만드는 덩어리. 시작과 목표는 덩어리 밖이고, 곧은 선은 덩어리를 지나며, RRT 경로는 돌아갑니다. 5도 간격의 칸 256,749개를 검사한 시간을 보여 차원의 저주(path 47쪽)와 잇습니다. 셋 이상의 관절은 평면 그림으로 다 그릴 수 없다는 16차시의 물음(path2 24쪽)에 대한 그림이기도 합니다.
- 숫자: 시작 (-70, 25, 35)도 179mm, 목표 (100, -115, 45)도 83mm, 곧게 이으면 부딪힘(path 77쪽). 곧은 선 201곳에서 가장 깊이 -62.7mm(진행 66%), 30mm 아래 구간 17~82%(path2 128쪽). 이 그림을 그린 `그림_20.py`는 저장소에 없으므로 `CollisionChecker.distance`로 다시 재서 확인합니다. 계획은 RRT 반복 1083, 나무 점 596, 꼭짓점 32 → 5, 7.127rad, 충돌 검사 12231(교안 12219).
- 수업 코드: `lab_scene.CollisionChecker`(`distance`, `in_collision`, `segment_in_collision`), `JOINT_LIMITS`, `START_POSE`, `GOAL_POSE`, `PILLARS`, `LINK_LENGTHS`, `lab_planner.plan`, `b18_scene.py`.
- 가져다 쓰는 것: FIG의 `Arm3`(팔, 탁자, 기둥)과 arm3.json의 치수. 덩어리는 겉 칸만 인스턴스 상자로 그립니다. 실험실 사본의 녹화 b18 장면 1(곧은 선 검사 25자세, 첫 부딪힘에서 멈춤)과 b20 장면 1(검사기가 잰 첫 1800자세)은 우리 실행이 같은 자세를 같은 순서로 재는지 맞춰 보는 데만 씁니다.
- 탐침 거리: 기둥은 세로 원기둥이고 팔은 한 평면에서 움직입니다. 그러니 거리는 평면의 선분-원 거리에서 반지름들을 빼서 JS로 셀 수 있습니다. 이것이 `CollisionChecker.distance`와 같은지 시험으로 확인한 뒤에 씁니다.
- 크기: L. maker 약 150줄(RENV에서 MuJoCo 거리 25.7만 번, 1~3분), fig3d 약 350줄, 데이터 약 60KB.

### 9. `trapezoid`: 사다리꼴이냐 삼각형이냐 (path 62~64쪽)

- 자리: s19-3. 수업 그림 trapezoid.png(책 그림 13.7)와 같은 두 경우(2.0rad, 0.3rad)로 열립니다.
- 독자가 바꾸는 것: 거리 d, v최대, a최대 막대와 교안 값 단추 (1, 2), (2, 2), (1, 8), (0.5, 2)(path 71쪽, lab19a), 시간 막대.
- 보는 것: 위는 간 거리, 아래는 속도이고, 속도 그래프 아래 넓이가 간 거리입니다. $d\ge v^2/a$이면 등속 구간이 있는 사다리꼴(trapezoidal velocity profile), 짧으면 최고 속도에 닿지 못하는 삼각형입니다.
- 숫자: 2.0rad 2.500초, 가장 빠를 때 1.000rad/s. 0.3rad 0.775초, 0.774rad/s(식으로는 $\sqrt{0.6}=0.7746$이고, 코드는 2001개 시각에서 어림해 끝자리가 작습니다: path 64쪽). lab19a의 2.500, 2.000, 2.125, 4.250초. 식 $T=d/v+v/a$와 $T=2\sqrt{d/a}$(path 63쪽).
- 수업 코드: `time_parameterization.trapezoidal_profile`, `b14_trapezoid.py`, `lab19a_trapezoid.py`.
- 크기: S.

### 10. `fkpath`: 손끝 자취와 det J (path 67~69쪽)

- 자리: s19-5. 특이점 띠는 s19-6에서도 링크합니다.
- 옆 그림: 새 평면 그림 `img/fkpath.png`. 책 그림 13.8(아홉 자세와 손끝 길)이고, 고친 사본에서 `b16_fk_path.py`가 그리는 그림입니다.
- 3D: `smooth` 보기를 '손끝' 모드로 엽니다(같은 보기, 다른 처음 상태). 경로 위 점을 움직이면 작업 공간의 팔과 지나온 손끝 자취가 그려지고, 아래 띠에는 $\det J$가 나옵니다. '특이점(singularity) 띠'를 켜면 팔꿈치 0 ± 15도(와 ±180도)를 관절 공간에 칠합니다(path 69쪽의 예).
- 숫자: 손끝 길 1.348m, 곧은 거리 1.029m(1.31배), 받침에서 가장 가까울 때 0.371m, $\det J$가 가장 작을 때 0.0600(팔꿈치 30도), 곧 $0.4\times0.3\times\sin30^\circ$(path 67쪽).
- 수업 코드: `b16_fk_path.py`, `two_link.jacobian2`, `arm_cspace.joint_points`.
- 가져다 쓰지 못하는 것: Codex의 장면 reach(basics2 38쪽, DLS)는 esbuild로 묶은 JSX이고 다른 팔이라 가져올 수 없습니다. 글에서 링크만 겁니다.
- 크기: M.

### 11. `timing`: 경로 전체에 시간 매기기 (path 65, 66, 71쪽)

- 자리: s19-4.
- 독자가 바꾸는 것: 지름길 시도 0, 10, 50, 200번(lab19b), 실행(교안과 같은 실행, 이 컴퓨터 그대로), 시간 막대 t(누적 시각 표에서 t가 든 구간 찾기: path2 95쪽), 휘는 곳 계산기(반지름 $r$, 곧 곡률 $\kappa=1/r$과 $a_\max$로 $v\le\sqrt{a_\max/\kappa}$).
- 보는 것: 구간마다 사다리꼴을 이어 붙인 속도 그래프. 꼭짓점마다 속도가 0이 되므로 꼭짓점이 적을수록 빨리 끝납니다. 길이가 25% 줄 때 시간은 얼마나 주는지(path 71쪽의 물음)를 표로 봅니다.
- 숫자: 교안과 같은 실행은 꼭짓점 35, 10, 4, 4개, 길이 6.623, 5.105, 4.953, 4.953rad, 시간 21.086, 8.959, 6.453, 6.453초. 이 컴퓨터 그대로는 40, 24, 5, 5개, 7.601, 6.798, 6.294, 6.294rad, 24.086, 16.626, 8.294, 8.294초. 휘는 곳의 한계(a최대 2)는 r = 1에서 1.41, 0.5에서 1.00, 0.1에서 0.45rad/s(path2 109쪽).
- 수업 코드: `time_parameterization.stop_and_go_trajectory`, `trapezoidal_profile`, `sampling_planners.shortcut`, `lab19b_shortcut.py`.
- 가져다 쓰는 것: `trapezoid`의 구간 하나 그리기.
- 크기: M.

### 12. `arm3-labs`: 곧게 잇기, 여유 0·30·60mm, kp 200 (path 77, 79~81, 83쪽)

- 자리: s20-5, s20-6, s20-7. 기존 쌍 arm3을 넓힙니다.
- 독자가 바꾸는 것: 실행 고르기(계획대로, 한 번에, 곧게 잇기(운동학만, 201곳), 여유 0mm, 여유 60mm(길을 못 찾아 나무만), kp 200), 시간 막대, 뒤처짐(tracking error) 읽기.
- 보는 것: 여유 0이면 계획한 길은 안전해도 실제 팔이 늦게 따라가며 기둥을 스칩니다. 60mm면 8000번 안에 길을 못 찾습니다. kp를 4배로 하면 뒤처짐이 절반쯤으로 줍니다(감쇠비(damping ratio) 1을 지키려고 kv가 2배가 되기 때문).
- 숫자: 여유 0mm는 RRT 1063번, 6.258rad, 9.23초, 가장 좁은 거리 -0.2mm, 22걸음 닿음. 30mm는 1083번, 7.127rad, 35.2mm. 60mm는 길 없음(나무 점 2749개). kp 50은 차이 [1.85 0.55 0.22]도, kp 200은 [0.85 0.21 0.04]도와 34.4mm. 어림 $1.732\times0.946\div50=0.033$rad, 약 1.9도(path 81쪽).
- 수업 코드: `lab20a_margin.py`, `lab20b_kp.py`, `b18_scene.py`, `lab_scene.XML(kp)`, `CollisionChecker`, `lab_planner.plan`, `execution_tools.execute`.
- 가져다 쓰는 것: `Arm3View`와 arm3.json의 runs, `make_arm3`의 `run_frames`, `tip_trail`. 실험실 사본의 녹화 b18 장면 1과 b20 장면 2(한 번에 보낸 실행, 1501걸음, 끝까지 있음)는 우리 실행의 qpos와 float32 안에서 맞춰 보는 데만 씁니다. b20 장면 3(계획대로)은 3.598초에서 잘려 있어 쓰지 않습니다.
- 크기: M. MuJoCo 실행 약 30초, 데이터 약 80KB 더.

### 13. `rule`: 규칙 세 줄은 ㄷ자 벽에 갇힌다 (path 7~10쪽)

- 자리: s16-2. 첫 화면이 path 9쪽 그림(규칙대로 달린 길, 갇힌 자리)과 같습니다.
- 독자가 바꾸는 것: 재생과 시간 막대(0~60초), 출발점 옮기기, 이득(`GAIN`, 1.5)과 감지 범위(`SENSING_RANGE`, 0.4m), 규칙 2, 3 켜고 끄기, 마지막 10초 크게 보기.
- 보는 것: 점 로봇이 안쪽 벽 앞 0.2m에서 위아래로 떠는 모습. 끌기 0.5와 밀기 0.5가 비기는 거리입니다. 출발점을 ㄷ자 밖으로 옮기면 어떻게 되는지 직접 봅니다.
- 숫자: 60초 뒤 (1.7, 1.027), 목표까지 1.300m, 벽과 가장 가까울 때 0.200m, 마지막 10초 범위 x 0.000m, y 0.050m(path 9쪽).
- 수업 코드: `u_wall_scene.decide`, `distance_to_wall`, `run_rules`, `pointbot.limit_speed`, `move`, `b01_trapped.py`.
- 가져다 쓰는 것: Codex의 장면 avoid(`decks/interactive/MoreScenes.jsx` 52~100행, 1장 `avoidance_tools.py`를 옮긴 것)의 `drive()`가 같은 규칙 세 개를 셉니다. 목표 쪽 속도 `limit_speed(GAIN * (GOAL - position))`, 감지 범위 안에서 세기 $0.5\times2\times(1-d/0.4)$로 벽에서 밀기, 같은 세기로 목표 쪽을 고른 옆 방향입니다(`u_wall_scene.decide`와 같습니다). 이것을 평범한 JS로 옮기고, 원기둥 하나(중심 (1, 0.5), 반지름 0.25)를 `WALLS`의 직사각형 셋과 `distance_to_wall`의 가장 가까운 점으로 바꿉니다. 그림은 SVG입니다.
- 크기: S.

### 14. `bfs-hole`: 벽에 구멍을 내면 (path 24, 36쪽)

- bfs 보기에 '벽에 구멍' 전환을 더합니다. 지도 셋째 줄 `.S..#..G..`를 `.S.....G..`로 바꾸고(path 36쪽), 6 × 10 격자의 BFS를 JS로 다시 셉니다. 원래 10걸음이고, 구멍 낸 지도의 걸음 수는 교안에 없으므로 `b04_bfs_wave.py`의 반복문으로 얻은 값과 시험으로 맞춥니다.
- 크기: XS.

### 15. `cspace-probe`: 자세 넷의 여유 (path 20쪽)

- cspace 보기의 어깨, 팔꿈치 막대에 직접 실행의 자세 넷((0, 90), (45, 45), (-90, 0), (85, 100)도) 단추를 더하고, 고른 자세의 여유(m)를 읽기 글로 보입니다. 여유는 `arm_cspace.clearance`와 같은 계산(JS)이고, b03의 넷(0.249m, 0.071m, 부딪힘, 부딪힘)과 직접 실행의 넷(우리 실행 값)으로 시험합니다.
- 크기: XS.

## 5. 강의 코드 실험실(사본)에서 가져올 것

### 무엇을 견줬나

| 파일 | 작업 트리(스크래치에 복사) | HEAD(git show) | 사이트의 아티팩트 |
|---|---|---|---|
| `강의 코드 실험실 (사본).html` | 47,486 B, sha256 `5e746ccd…7998f82` | 44,922 B, `781262a4…b74725`(마지막 커밋 787ab86, 2026-11-26) | `index.html` 하나, 47,486 B, `5e746ccd…7998f82` |
| `강의코드실험실-사본-전체-2026-12-02.zip` | 49,962,670 B, `d44c769e…0845a2`, 항목 2,593개 | 48,952,676 B, `a066a312…79cbe`, 항목 2,447개(마지막 커밋 126f04c, 2026-12-02) | 없음 |

- 아티팩트(https://claude.ai/artifact/G5DGdxk36np2qS89j4eXZd, slug `7a0f9dcc-05bd-45b1-8494-2b5aa82bed54`, 판 `1796184070-ec31`)는 작업 트리의 HTML과 sha256이 같습니다. `get_artifact`와 `list_files`로 크기와 sha256만 봤고 더 읽지 않았습니다. 이 페이지는 읽는 사람이 zip을 넣어야 내용이 보이는 여는 쪽입니다.
- HTML의 작업 트리와 HEAD는 여는 방법만 다릅니다. 작업 트리 판은 어느 날짜의 zip이든 받고, `api/run-defaults.json`으로 실행을 견주고, innerHTML로 들어오는 그림을 고치고, zip에 `ref/self-study-panel.js`가 있으면 돌립니다. 13장 내용은 없습니다.
- zip의 작업 트리 판은 HEAD 판보다 146항목이 많고(`ref/self-study/en/`의 5~7장과 9장 영문판과 출력 142개, `ref/self-study-panel.js`, `ref/self-study.json`, `recorder.py`, `serve.py`), 두 항목이 바뀌었습니다(`README.txt`, `manifest.json`). 빠진 항목은 없고, 13장 항목은 두 판이 같습니다.

### 13장에 있는 것

- `code/13-path-planning`: 32개 파일. 강의 저장소의 HEAD와 바이트까지 같습니다. HEAD에는 `lab19a_trapezoid.py`, `lab19b_shortcut.py`, `lab20a_margin.py`, `lab20b_kp.py`가 더 있습니다.
- `api/params/13-path-planning`: 32개. 실험실이 바꿔 보게 한 숫자 목록입니다. 다시 돌리려면 강사의 서버나 zip의 `serve.py`가 있어야 합니다.
- `api/run/13-path-planning`: 32개의 저장된 실행. 숫자는 이 컴퓨터의 실행과 같습니다(3절). b13과 b16은 종료 코드 1입니다.
- `api/out`: 그림 여덟 장(inflate, cspace_arm, grid_search, potential, sampling, trapezoid, arm_scene, arm_compare). 수업 코드가 그리는 그림입니다. sampling은 b11 실행(이 컴퓨터와 같은 숫자)에서 나왔으므로 교안 51쪽의 그림과 다릅니다.
- MuJoCo 녹화 셋: b02(방 한 프레임), b18(장면 1: 시작에서 목표로 곧게 검사한 25자세, 첫 부딪힘 자세 (-0.7157, 0.0196, 0.6406)rad에서 멈춤; 장면 2: 시작과 목표), b20(장면 1: 검사기가 잰 12231자세 가운데 처음 1800; 장면 2: 한 번에 보낸 실행 1501걸음 3.0초, 끝까지; 장면 3: 계획대로 실행, 1800걸음 = 3.598초에서 잘림. 전체는 9.627초). 꼴은 모델마다 geom의 종류, 크기, 색과 프레임마다 float32 xpos, xmat, qpos(base64)이고, LAB의 `gen_lab.py`(`english_recording`)가 바꾸고 `player.js`가 재생하는 꼴과 같습니다.
- 13장 장면은 없습니다. `scenes/`에는 b09_q_effect, b10_ik2_analytic, b15_position_kp, b19_timestep 넷뿐입니다. `ref/self-study.json`도 13장 예제를 하나도 잇지 않습니다(README.txt: 13~24장은 영문판이 없어 대응 없음).

### LAB, FIG, Codex의 장면과 견주기

- LAB(`robotics/lab`)은 2026-11-25 zip(커밋 5042734)에 묶여 있고, 그 zip의 코드 폴더는 03~08장뿐이라 13장이 없습니다. LAB의 엔진은 three r187을 주소로 부르고, 13장 페이지의 fig3d는 import map으로 three r182를 씁니다.
- FIG(`fig3d`)의 일곱 보기(cspace, bfs, potential, potcut, navfn, inflate, arm3)는 이 계획에서 여섯 항목으로 넓힙니다.
- Codex의 52개 장면에는 13장 장면이 없습니다. avoid의 규칙 계산만 `rule`로 옮깁니다.

### 가져다 쓰는 것

- 실험실이 바꿔 보게 한 숫자 목록: `trapezoid`와 `potential-explore`의 막대를 고른 근거입니다.
- 저장된 출력(b11, b12, b13): `sampling`과 `smooth`의 '이 컴퓨터 그대로'를 맞춰 보는 기준입니다.
- 녹화(b18, b20): `cspace3`와 `arm3-labs`에서 우리 실행을 맞춰 보는 자료입니다.

### 싣지 않는 것과 까닭

- 녹화를 LAB 재생기로 싣지 않습니다(`lab-replay`). arm3가 같은 수업 실행을 같은 숫자로 이미 재생하고, 녹화의 계획대로 실행은 잘려 있으며, 한 페이지에 three가 두 벌 실리고, LAB의 zip에는 13장이 없습니다.
- 13장 실험실 블록을 만들지 않습니다(`lab-blocks`). 페이지가 수업 코드와 출력을 이미 싣습니다.
- 13.7 장면을 MuJoCo WebAssembly로 살려 돌리지 않습니다(`lab-live-scene`). 거리는 JS로 정확히 셀 수 있고 실행은 미리 계산한 기록으로 충분합니다.

한 줄로 줄이면, 실험실 사본에는 13장의 3차원 장면이나 막대 실습이 없습니다. 13장에 대해서는 수업 코드, 그 실행 결과와 그림, MuJoCo 녹화 셋이 있고, 이 계획은 그것을 숫자를 맞춰 보는 자료와 막대로 쓸 숫자의 목록으로 씁니다.

## 6. 놓는 자리

### 13장 페이지

- 3D 보기는 기존 그림 쌍처럼 평면 그림과 나란히 둡니다(넓은 화면에서 두 칸, 좁으면 위아래). ch13:write가 `notes.md`에 「그림 쌍: key.」 줄을 넣고 `page/build.py`의 `FIG_PAIRS`에 항목을 더합니다. 넓히는 항목은 기존 쌍의 글만 고칩니다.
- `fkpath`처럼 같은 보기를 다른 처음 상태로 여는 자리는 키를 하나 더 등록하거나 `data-mode` 속성을 씁니다. 어느 쪽이든 FIG README의 규칙(data-fig, data-src, 대체 문장)에 적습니다.
- 2D 실습은 그 절의 실습 상자에 번호 매긴 단계(무엇을 바꾸고 무엇을 볼지)와 함께 둡니다. 스크립트는 독자가 그 자리에 닿을 때 불러옵니다.
- 새 부분은 처음부터 영문 수업 코드의 이름을 씁니다. 페이지가 지금 인용하는 한글 수업 코드를 영문판으로 바꾸는 일은 ch13:write의 일입니다.

### 교안 뷰어

- 그림 교안 path의 뷰어에서 같은 그림이 있는 슬라이드 옆에 3D 보기를 둡니다. 지금 `decks_site.py`는 figures.json의 Codex 장면(`data-scene`, `../figures.js`)만 놓을 줄 알고, figures.json에는 path와 path2 항목이 없습니다.
- 제안(site:join이 합니다): figures.json의 항목에 `scene` 대신 `fig3d` 키를 둡니다. 예를 들면 `"path": {"51": {"fig3d": "sampling", "title": "...", "note": "..."}}`입니다. `slide_html`은 `.dk-compare` 안에 슬라이드 그림과 `<div class="fig3d" data-fig="sampling" data-src="../../ch13/data/sampling.json">`(대체 문장 포함)을 놓고, 그런 항목이 있는 교안만 머리에 fig3d의 import map을, 끝에 `<script type="module" src="../../ch13/fig3d.js">`를 넣습니다. import map의 글은 13장 `build.py`의 `IMPORT_MAP`과 한 곳에서 읽어 어긋나지 않게 합니다.
- 쪽: 14 inflate, 17 cspace, 24 bfs, 40 potcut, 44와 46 potential, 45 navfn, 51 sampling, 52 sampling(씨앗 모드), 61 smooth, 67과 68 smooth(손끝 모드), 77 cspace3, 80 arm3. 한 슬라이드에는 보기 하나만 둡니다.
- 확인할 것: 뷰어 페이지의 규칙(CSP)이 `cdn.jsdelivr.net/npm/`을 허락하는지, fig3d.js가 화면에 들어온 그림만 늦게 띄우는지(IntersectionObserver, 지금 그렇게 합니다), WebGL이 없는 `check_site.js`에서 대체 문장이 보이는지.
- 2D 실습은 뷰어에 싣지 않고, 해당 슬라이드 아래에 13장 페이지의 그 자리로 가는 링크 한 줄을 둡니다.
- 글만 있는 교안 path2의 뷰어에는 그림을 싣지 않습니다(`path2-figures`). 해당 쪽에 링크 한 줄만 둡니다.

## 7. 만드는 일의 나눔

### ch13:fig (3D, 이 차례로)

1. 공유 부품 정리: `CspaceView`에서 관절 공간 면과 접기, `ArmSketch`를 꺼냅니다. cspace 보기는 그대로 동작해야 합니다.
2. `sampling`, `smooth`, `potential-explore`, `navfn-anywhere`, `armpot`(조건부), `cspace3`, `fkpath`, `arm3-labs`, `bfs-hole`, `cspace-probe`.

- `gen_figures.py`는 수업 코드의 스크래치 사본(HEAD)과 고친 사본을 둘 다 만들어 돌립니다. 새 maker는 sampling, smooth, fkpath, cspace3, armpot이고, potential, navfn, arm3, bfs, cspace의 maker는 데이터를 더합니다. MuJoCo를 쓰는 cspace3과 arm3은 RENV(mujoco 4.0.1)로 돌립니다.
- 시험: `fig3d/test_fig3d.js`가 새 보기의 데이터와 브라우저 안의 계산을 JSON과 맞춥니다. 숫자를 교안과 맞추는 스크립트를 따로 둡니다. `check_fig3d.js`의 사본은 포트 11400~11499로 돌립니다.
- 기록: `robotics/ch13/interactive/BUILD-fig.md`.

### ch13:widgets (2D, 이 차례로)

1. `forces`, `search`, `trapezoid`, `timing`, `rule`.

- `robotics/ch13/widgets/`에 실습마다 평범한 JS 모듈 하나(SVG나 캔버스, 빌드 없음)와 공용 모듈(ㄷ자 장면 그림, 퍼텐셜과 규칙의 수식, 기준값 읽기)을 둡니다.
- 기준값은 수업 함수(RENV, HEAD의 스크래치 사본)로 `widgets/data/`에 내보내고 `test_widgets.js`가 맞춥니다. 교안이 찍은 숫자도 함께 맞춥니다.
- 실험실 사본에서 LAB으로 가져오는 항목은 없습니다.
- 시험: `check_page.js`의 사본을 포트 11600~11699로 돌립니다. 기록: `BUILD-widgets.md`.

### ch13:write (다음 물결)

- 그림 쌍과 실습 상자를 페이지에 넣고, pot:read의 퍼텐셜 글을 넣고, 한글 수업 코드를 영문판으로 바꿉니다. 교안 뷰어의 연결은 site:join이 합니다.

### 시간이 모자랄 때

- 두 만드는 단계는 각자 차례대로 만들고, 못 한 항목은 BUILD-*.md에 까닭과 함께 적습니다. 학습자의 두 쪽(`sampling`, `smooth`)은 빼지 않습니다.

## 8. 만들지 않는 것

| id | 까닭 |
|---|---|
| `corridor` | path 11쪽의 복도 그림은 inflate 보기가 같은 생각을 수업 지도에서 보입니다. r 막대가 틈과 통로의 통과 여부와 통과 칸 수를 알려 주고, path 20쪽 직접 실행의 0.1m와 0.3m도 막대의 한 자리입니다. |
| `dimension-calc` | path 47쪽 차원의 저주 표는 180의 거듭제곱 표라 계산기로 얻는 것이 적습니다. `cspace3`이 25.7만 칸을 실제로 검사한 시간으로 표와 잇습니다. |
| `lab-replay` | 5절. arm3가 같은 실행을 이미 재생하고, 녹화는 잘려 있고, three가 두 벌 실리고, LAB의 zip에는 13장이 없습니다. |
| `lab-blocks` | 5절. 페이지가 수업 코드와 출력을 이미 싣습니다. |
| `lab-live-scene` | 5절. 거리는 JS로 정확히 셀 수 있고 실행은 기록으로 충분합니다. |
| `codex-scenes` | Codex의 장면에는 13장 장면이 없습니다. arm, ik, reach, path는 다른 교안의 팔을 esbuild로 묶은 JSX라 fig3d로 가져올 수 없습니다. avoid의 규칙만 `rule`에 옮깁니다. |
| `path2-figures` | 글만 보이는 교안이라 그림을 싣지 않고 링크만 둡니다. |
| `seeds-widget` | 따로 만들지 않고 `sampling`의 씨앗 막대에 합칩니다. |
| `prm-rrt-params` | 따로 만들지 않고 `sampling`의 직접 실행 값 고르기에 합칩니다. |
| `curvature` | 따로 만들지 않고 `timing`의 휘는 곳 계산기에 합칩니다. |
| `singular-bands` | 따로 만들지 않고 `fkpath`의 특이점 띠에 합칩니다. |
| `lab19a` | 따로 만들지 않고 `trapezoid`의 교안 값 단추에 합칩니다. |

## 9. 교안 쪽 지도

path 쪽, 내용, 수업 코드(영문 이름), 같은 내용의 path2 쪽, 13장 페이지의 절입니다. 기계가 읽는 꼴은 `plan.json`의 `page_map`입니다.

| path | 내용 | 수업 코드 | path2 | 절 |
|---|---|---|---|---|
| 1~5 | 표지, 시간표, 준비, 구조, 방법 미리 보기 | | 1~5 | before |
| 6 | 16차시 표지 | | 6 | s16 |
| 7 | 들어가며: ㄷ자 벽과 규칙 세 줄 | `u_wall_scene` | 7, 8 | s16-2 |
| 8 | 규칙 코드 | `u_wall_scene.decide`, `run_rules`, `pointbot.move` | 9 | s16-2 |
| 9 | 규칙 로봇이 갇힌 자리(그림) | `b01_trapped.py` | 10~12 | s16-2 |
| 10 | 반응형과 숙고형, 경로와 궤적(trajectory) | | 13 | s16-2 |
| 11 | 13.1 구성 공간(복도 그림) | | 14, 15 | s16-3 |
| 12 | 장애물 부풀리기(inflation) 코드 | `map_prep.blocked_cells`, `inflate` | 16 | s16-3 |
| 13 | 부풀리기 조건 | `map_prep.inflate` | 17, 29 | s16-3 |
| 14 | 부풀린 지도(책 그림 13.1) | `b02_inflate.py` | 18 | s16-3, inflate 쌍 |
| 15 | 팔의 구성 공간 | `arm_cspace.joint_points` | 19, 20, 30 | s16-5 |
| 16 | 점과 선분 사이 거리 | `arm_cspace.segment_distance`, `clearance` | 21, 31 | s16-5 |
| 17 | 관절 공간의 장애물(책 그림 13.2) | `b03_cspace_arm.py`, `joint_space_map` | 22 | s16-5, cspace 쌍 |
| 18 | 높은 차원의 구성 공간 | `in_collision`, `segment_in_collision` | 23, 24 | s16-6 |
| 19 | 현장 사례 | | 25 | s16-7 |
| 20 | 직접 실행 | `b01`, `b02`, `clearance` | 26 | s16-7 |
| 21 | 퀴즈 | | 27 | quiz-s16 |
| 22 | 16차시 정리 | | 28(부록 29~32) | s16-7 |
| 23 | 17차시 표지 | | 33 | s17 |
| 24 | BFS 물결(그림) | `b04_bfs_wave.py` | 34, 35 | s17-2, bfs 쌍 |
| 25 | BFS 코드 | `b04_bfs_wave.py` | 36 | s17-2 |
| 26 | 여덟 방향 이웃 | `grid_search.NEIGHBORS`, `passable_neighbors` | 37 | s17-3 |
| 27 | 다익스트라 | `grid_search.search` | 38, 52 | s17-3 |
| 28 | A* | `grid_search.search` | 39, 53 | s17-4 |
| 29 | 옥타일과 맨해튼 | `octile`, `manhattan` | 40, 54 | s17-4 |
| 30 | 세 방법은 꺼내는 순서만 다르다 | `grid_search.search` | 41, 42 | s17-5 |
| 31 | 같은 답, 다른 일의 양 | `b05_grid_search.py` | 43 | s17-5 |
| 32 | 노란 칸(책 그림 13.3) | `b05_grid_search.py` | 44 | s17-5 |
| 33 | 허용성 | `b07_heuristic.py` | 45, 46 | s17-6 |
| 34 | 가중 A* | `b07_heuristic.py` | 47 | s17-6 |
| 35 | 현장 사례 | | 48 | s17-7 |
| 36 | 직접 실행 | `b04`, `b05`, `b07` | 49 | s17-7 |
| 37 | 퀴즈 | | 50 | quiz-s17 |
| 38 | 17차시 정리 | | 51(부록 52~55) | s17-7 |
| 39 | 18차시 표지 | | 56 | s18 |
| 40 | 퍼텐셜 필드(줄 y = 1의 높이) | `potential_field.potential` | 57 | s18-2, potcut 쌍 |
| 41 | 높이를 만드는 식 | `potential_field.potential` | 58, 78 | s18-2 |
| 42 | 기울기와 내리막 | `negative_gradient` | 59, 79 | s18-2 |
| 43 | 퍼텐셜 코드 | `potential_field` | 60 | s18-2 |
| 44 | 국소 최소점 | `b08_potential.py` | 61, 62 | s18-2, potential 쌍 |
| 45 | 거리장 | `b09_navfn.py`, `grid_search.search` | 63 | s18-3 |
| 46 | 거리장 지도(책 그림 13.4) | `b09_navfn.py` | 64, 65 | s18-3, navfn 쌍 |
| 47 | 차원의 저주 | | 66, 80 | s18-4 |
| 48 | 표본 기반 계획(표) | `sampling_planners` | 67 | s18-5 |
| 49 | RRT 반복 한 번(그림) | `sampling_planners.RRT` | 68, 69, 81 | s18-5 |
| 50 | RRT 코드 | `sampling_planners.RRT` | 70 | s18-5 |
| 51 | 자세 가 → 나를 세 방법으로(책 그림 13.5) | `b11_prm_rrt.py`, `PRM`, `RRT` | 71 | s18-5 |
| 52 | 시드(그림) | `b12_rrt_seeds.py` | 72 | s18-6 |
| 53 | 길 찾기 방법 한눈에 | | 73 | s18-7 |
| 54 | 현장 사례 | | 74 | s18-7 |
| 55 | 직접 실행 | `b08`, `b11`(path2의 lab18a, lab18b는 저장소에 없음) | 75 | s18-7 |
| 56 | 퀴즈 | | 76 | quiz-s18 |
| 57 | 18차시 정리 | | 77(부록 78~82) | s18-7 |
| 58 | 19차시 표지 | | 83 | s19 |
| 59 | 지름길 | `sampling_planners.shortcut` | 84 | s19-2 |
| 60 | 3차 스플라인 | `time_parameterization.spline` | 85, 86, 104, 105 | s19-2 |
| 61 | 스플라인이 장애물을 파고들었다(책 그림 13.6) | `b13_smooth.py`, `safe_spline` | 87, 88, 106 | s19-2 |
| 62 | 사다리꼴 속도 | `trapezoidal_profile` | 89, 107 | s19-3 |
| 63 | 시간의 식 | `trapezoidal_profile` | 90, 91, 108 | s19-3 |
| 64 | 2rad와 0.3rad(책 그림 13.7) | `b14_trapezoid.py` | 92 | s19-3 |
| 65 | 경로 전체에 시간, 휘는 곳의 가속 | `stop_and_go_trajectory` | 93, 109 | s19-4 |
| 66 | 멈추며 가는 궤적 코드 | `stop_and_go_trajectory` | 94, 95 | s19-4 |
| 67 | 관절 공간의 길, 작업 공간의 길 | `b16_fk_path.py`, `two_link.jacobian2` | 96, 97, 110, 111 | s19-5 |
| 68 | 팔꿈치를 접어 지난다(책 그림 13.8) | `b16_fk_path.py` | 98 | s19-5 |
| 69 | 특이점은 장애물로 칠한다 | | 99 | s19-6 |
| 70 | 현장 사례 | | 100 | s19-8 |
| 71 | 직접 실행 | `b14`, `lab19a`, `lab19b`(교안의 lab193) | 101 | s19-3, s19-4 |
| 72 | 퀴즈 | | 102 | quiz-s19 |
| 73 | 19차시 정리 | | 103(부록 104~118, 부록 C 114~118) | s19-8, 부록 C는 s19-7 |
| 74 | 20차시 표지 | | 119, 120 | s20, s20-goal |
| 75 | 13.7 장면 | `lab_scene` | 121~123, 148 | s20-2 |
| 76 | 부딪힘 검사는 MuJoCo에게 | `lab_scene.CollisionChecker` | 124~126, 149, 150 | s20-3 |
| 77 | 곧게 이으면 부딪힌다(책 그림 13.9) | `b18_scene.py` | 127, 128 | s20-3 |
| 78 | 계획을 한 줄로 | `lab_planner.plan` | 129, 130 | s20-4 |
| 79 | 한 번에 대 계획대로 | `b20_execute.py`, `execution_tools.execute` | 131~134 | s20-5 |
| 80 | 도착 기록(책 그림 13.10) | `b20_execute.py` | 135, 136 | s20-5, arm3 쌍 |
| 81 | 여유는 오차를 담는 그릇 | `b20_execute.py` | 137~140, 151~153 | s20-6 |
| 82 | 현장 사례 | | 141 | s20-7 |
| 83 | 직접 실행 | `b20`, `lab20a`, `lab20b` | 142~145 | s20-7 |
| 84 | 퀴즈 | | 146 | quiz-s20 |
| 85 | 20차시 정리 | | 147(부록 148~155) | s20-7 |
| 86 | 13.8 13장 정리 | | 156 | s20-8 |
| 87~89 | 용어 사전 | | 차시별 부록 B(32, 55, 82, 112, 113, 154, 155) | terms |
| 90 | 마무리(숙제: 씨앗 0~9, 기둥 더하기) | | 157 | s20-8 |

## 10. 주의할 점

- path2 75쪽의 `lab18a_potential_starts.py`, `lab18b_prm_rrt.py`와 path 71쪽의 `lab193_지름길.py`는 슬라이드의 코드이고 강의 저장소에는 없습니다. 저장소의 `lab19b_shortcut.py`가 lab193과 같은 일을 합니다. 출발점 넷과 표본 수, 걸음의 결과는 수업 함수를 그 값으로 불러 얻습니다.
- path2 128, 130, 136쪽 그림을 그린 `그림_20.py`도 저장소에 없습니다. 한글 파일 이름(`lab193_지름길.py`, `그림_20.py`)은 교안에 찍힌 그대로입니다. 저장소에 없는 파일이라 영문판 이름이 없습니다. -62.7mm와 17~82%는 우리 실행으로 다시 잽니다. 다르면 ch13:fig가 BUILD-fig.md에 적고, ch13:write가 13장 STATE.md에 옮깁니다.
- 교안의 b05, b07 숫자는 지도가 한 칸 달라 끝자리가 다릅니다. 실습은 이 컴퓨터의 수업 실행을 보이고 교안의 값을 함께 적습니다.
- 교안 46쪽 그림은 potential과 navfn을 함께 그립니다. 뷰어에서는 한 슬라이드에 보기 하나라서 44쪽과 46쪽에 potential, 45쪽에 navfn을 둡니다.
- `armpot`은 조건부입니다. pot:read의 초안을 읽은 뒤 ch13:fig가 정하고 까닭을 적습니다.
