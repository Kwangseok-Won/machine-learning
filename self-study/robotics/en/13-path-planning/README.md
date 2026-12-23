# 13장 경로 계획 코드 영문판 (13-path-planning)

이 폴더에는 "파이썬 완전 백과사전 3권" 13장(경로 계획: 부딪히지 않는 길 찾기)의 예제를 영어 이름으로 다시 쓴 파일이 있습니다. 교안(`path2`)의 시간표로는 로봇 추정과 제어 4일차의 16~20차시입니다. 실제 수업은 2026-12-07(월) 오전에 16~18차시(덱 `path`의 57쪽까지), 2026-12-08(화) 오전에 19~20차시(덱 `path2`의 83쪽부터 끝까지)였습니다(학습자의 기록). 기준은 수업 판입니다. 로봇 과정 저장소 커밋 `5a0a40f`의 `src/13-path-planning/` 36개 파일을 2026-12-14에 `git show`로 꺼내 2026-12-15까지 옮겼습니다.

바뀐 것은 이름, 주석, 독스트링(docstring), 출력 문구, 그림 속 글자, 파일 이름입니다. 계산과 순서는 원본과 같습니다. 스크립트 19개 모두 출력의 숫자가 원본과 같았습니다(모두 255개). 그중 `b13_smooth.py`와 `b16_fk_path.py`는 이 PC에서 원본과 영문판이 같은 줄에서 같은 오류로 멈춥니다(아래 "이 PC에서 멈추는 두 예제"). 이 장의 도우미 모듈 10개는 원본과 영문판을 같은 입력으로 불러 보았고 81개 항목이 모두 같았습니다.

- 파이썬 36개: 예제 15개(`b01`~`b20`. 번호 `b06`, `b10`, `b15`, `b17`, `b19`는 수업 폴더에도 없습니다), 실습 정답 4개(`lab19a`, `lab19b`, `lab20a`, `lab20b`), 도우미 모듈 17개(이 장의 것 10개, 앞 장의 파일과 같은 것 7개)
- `outputs/`: 이 PC에서 영문판을 돌린 출력입니다. 화면 출력 19개(`<스크립트 이름>.txt`), 그림 8장, 한 줄을 고친 사본으로 돌린 출력 5개(`*.patched.txt`)와 그림 2장(`*.patched.png`), 도우미 모듈 비교 결과 `_helpers_check.txt`입니다.
- 식별자 대응은 `../glossary.md`의 "13장 (13-path-planning)" 절에 있습니다. 점검 단계(en:check)가 2026-12-15에 이 폴더의 `glossary-additions.md`를 그 절로 옮기고 지웠습니다(맨 아래 "점검 단계가 바꾼 것 (2026-12-15)").
- 13장 학습 노트와 페이지(`../../ch13/`)는 2026-12-08에 수업 코드의 한국어 이름으로 코드 조각을 실었습니다. 그 조각이 영문판의 어느 줄인지는 `../glossary.md` 13장 절의 "노트와 페이지가 쓰는 한국어 이름 (13장)"에 있습니다.

## 수업 판인지 확인한 것

- 2026-12-14에 커밋 `5a0a40f`의 36개를 `git show`로 스크래치 폴더에 꺼냈습니다. 2026-12-15 10:26에 저장소에 새 커밋 `84266b6`이 생겼지만 이 폴더는 그대로입니다(두 커밋에서 `src/13-path-planning`의 트리 id가 `0436f90`으로 같음).
- 13장 노트와 페이지의 기준 커밋은 `9617b9d`입니다. 그 뒤 이 폴더에서 바뀐 것은 커밋 `4b53140`(2026-12-08 17:20, "누락 코드 추가 - path-planning")이 더한 `lab20a_margin.py`와 `lab20b_kp.py` 둘뿐입니다. 나머지 34개는 `9617b9d`와 같습니다. 노트를 쓸 때 이 둘은 스테이징만 되어 있어서 노트는 그 출력을 싣지 못했습니다. 이 폴더의 `outputs/lab20a_margin.txt`, `outputs/lab20b_kp.txt`가 그 출력입니다.
- 작업 폴더에는 학습자가 커밋하지 않고 고친 파일이 여덟 개 있습니다(`b02`, `b03`, `b05`, `b08`, `b09`, `b11`, `b20`, `lab20a`). `b02`와 `b03`에서 본 것은 글꼴을 `"Sarasa Fixed K"`로 바꾸고 긴 줄을 나눈 편집이고, `b02`에는 로봇 반지름을 바꿔 보는 줄이 더해져 있습니다. 나머지 여섯은 줄마다 읽지 않았습니다. 영문판은 커밋된 판만 옮겼습니다.
- 교재 저장소(playideas/python-book)의 이 PC 사본(커밋 `ef89393`)과 견주었습니다. `build-src/vol3/v3c13`에는 파이썬 32개가 있습니다. 31개는 수업 판과 같습니다(줄 끝 문자만 맞추고 비교). `실습계획.py`는 8행의 주석만 다릅니다(교재 "관절마다 rad/s, rad/s²", 수업 판 "관절 속도·가속 벡터 크기의 한계(rad/s, rad/s²)"). 실습 정답 4개는 교재 저장소에 없습니다.
- 앞 장과 같은 파일 7개: `점로봇.py`(5장), `포즈도구.py`, `방장면.py`, `주행데이터.py`, `격자도구.py`(11장), `그림도구.py`(4장, 12장), `두링크.py`(3장, 10장)는 저장소에서 그 장의 파일과 같은 내용입니다(git blob id가 같음). 그래서 영문판도 그 장의 영문판을 그대로 쓰고 첫 줄만 바꾸었습니다.
- 강의 코드 실험실 사본과는 견주지 않았습니다. MuJoCo 3.17.0 환경에서도 영문판을 돌리지 않았습니다. 노트 단계는 원본 다섯 예제를 MuJoCo 3.17.0에서 다시 돌려 같은 출력을 얻었습니다(`../../ch13/notes.md`의 첫머리).
- 교안 26, 49, 75쪽이 말하는 실습판 `lab16a`~`lab18b`는 저장소에 없어서 옮길 것이 없었습니다(노트 0절).

## 첫 줄의 원본 표시

- 교재 저장소에 있는 32개는 첫 줄이 `# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c13/<원래 파일 이름>`입니다. 한글 파일 이름은 퍼센트 인코딩했습니다(`팔공간.py` → `%ED%8C%94%EA%B3%B5%EA%B0%84.py`).
- 그중 앞 장과 같은 7개는 주소 뒤에 괄호로 어느 장의 영문판과 같은지 적었습니다(10장 `two_link.py`와 같은 방식). 예: `(the same file as chapter 11's; this rewrite is ../11-slam/pose_tools.py line for line)`.
- `lab_planner.py`는 주소 뒤에 수업 판을 옮겼다는 것과 교재 파일과 다른 곳(8행 주석)을 적었습니다.
- 실습 정답 4개는 교재 저장소에 없어서 온 곳을 적었습니다. `# English rewrite of the course repository file src/13-path-planning/lab20a_margin.py (session 20 lab answer, commit 5a0a40f; not in the textbook repository)` 꼴입니다.

## 한글 파일 이름 대응표

| 원본 | 영문판 | 하는 일 | 불러 쓰는 파일 |
|---|---|---|---|
| `디귿장면.py` | `u_wall_scene.py` | ㄷ자 벽이 막은 평면, 벽까지 거리, 1장의 규칙 세 줄로 달리는 점 로봇 | b01 b08 b09, potential_field |
| `지도준비.py` | `map_prep.py` | 11장의 점유 격자 지도를 불러와 로봇 반지름만큼 부풀리기(inflation), 좌표와 칸 사이의 변환 | b02 b05 b07 |
| `팔공간.py` | `arm_cspace.py` | 3장의 두 링크 팔과 둥근 장애물 셋: 여유(clearance), 충돌 검사, 관절 공간 지도 | b03 b11 b12 b13 b16 lab19b |
| `격자탐색.py` | `grid_search.py` | 점유 격자 위의 BFS, 다익스트라, A* | b05 b07 b09 |
| `퍼텐셜.py` | `potential_field.py` | ㄷ자 벽 장면의 퍼텐셜 필드(potential field): 높이와 내리막 | b08 b09 |
| `표본계획.py` | `sampling_planners.py` | 표본 기반 계획(PRM, RRT, RRT*)과 지름길 다듬기 | b11 b12 b13 b16 lab19b lab20a, lab_planner |
| `시간매기기.py` | `time_parameterization.py` | 사다리꼴 속도, 3차 스플라인, 경유점(waypoint)마다 멈추는 궤적(trajectory) | b13 b14 b16 lab19a lab19b lab20a, lab_planner |
| `실습장면.py` | `lab_scene.py` | 기둥 셋이 선 탁자 위의 평면 3관절 팔 MJCF와 MuJoCo 거리로 묻는 충돌 검사기 | b18 b20 lab20a lab20b, execution_tools lab_planner |
| `실습계획.py` | `lab_planner.py` | RRT, 지름길, 시간 매기기를 잇는 `plan` | b20 lab20a lab20b |
| `실행도구.py` | `execution_tools.py` | 시각마다 목표 자세를 position 액추에이터에 넣어 돌리고 기록 | b20 lab20a lab20b |
| `점로봇.py` | `pointbot.py` | 1장의 점 로봇(5장과 같은 파일) | b08 b09, u_wall_scene |
| `포즈도구.py` | `pose_tools.py` | 평면 포즈와 3×3 동차 변환(11장과 같은 파일) | drive_data grid_tools |
| `방장면.py` | `room_scene.py` | 벽과 기둥이 있는 방과 흉내 낸 2차원 라이다(11장과 같은 파일) | drive_data |
| `주행데이터.py` | `drive_data.py` | 섬 둘레 한 바퀴의 주행 기록(11장과 같은 파일) | map_prep |
| `격자도구.py` | `grid_tools.py` | 로그 오즈로 갱신하는 점유 격자 지도(11장과 같은 파일) | b02 b05 b07, map_prep |
| `그림도구.py` | `frame_tools.py` | 렌더한 프레임 여러 장을 한 그림에 나란히(4장, 12장과 같은 파일) | b18 |
| `두링크.py` | `two_link.py` | 두 링크 평면 팔의 순기구학, 역기구학, 야코비안(3장, 10장과 같은 파일) | b16, arm_cspace |

- `b01`~`b20`과 `lab19a`~`lab20b`는 이름이 같습니다. 예제가 저장하는 그림 이름 10개(`inflate.png`, `cspace_arm.png`, `grid_search.png`, `potential.png`, `sampling.png`, `smooth.png`, `trapezoid.png`, `fk_path.png`, `arm_scene.png`, `arm_compare.png`)는 원래 영어라 그대로입니다.
- 13장 노트에는 영어 이름 대응표가 없어서 이 장의 모듈 10개 이름은 이 단계에서 정했습니다. `u_wall_scene`은 ㄷ자를 영어권에서 부르는 U자 벽으로, `arm_cspace`는 팔의 구성 공간(configuration space, C-space)으로, `time_parameterization`은 노트 용어집의 시간 매개변수화(time parameterization)로 옮겼습니다. `lab_scene`, `lab_planner`는 11장의 `슬램실습` → `slam_lab`처럼 실습을 `lab`으로 썼습니다.

## 차시별 파일

괄호 안은 이 PC에서 확인한 방법입니다. "RENV"는 로봇 과정 저장소의 `uv.lock`으로 만든 스크래치 환경(파이썬 3.14.10, NumPy 2.5.5, SciPy 1.18.1, MuJoCo 4.0.1, matplotlib 3.11.2)에서 원본과 영문판을 새 스크래치 사본으로 돌려 출력의 숫자를 견준 것입니다. "고친 사본"은 아래 "이 PC에서 멈추는 두 예제"의 한 줄을 양쪽에서 똑같이 고친 사본으로도 돌려 견준 것입니다. "모듈"은 다른 파일이 불러 쓰는 파일이라 혼자 돌리면 아무것도 찍지 않습니다. 이 장의 모듈은 도우미 비교와 그것을 쓰는 스크립트로 확인했습니다. "앞 장과 같은 파일"은 앞 장의 영문판과 첫 줄만 다른 파일입니다. 아래 숫자는 모두 이 PC의 출력입니다.

**16차시: 구성 공간 (2026-12-07, 교안 path2 6~32쪽, 원고 들어가며 ~ 13.1절)**

- `pointbot.py`: 1장의 점 로봇입니다. 가장 빠른 속도 `MAX_SPEED`(0.5m/s), `limit_speed`, `move`, `measure_position`. (모듈, 앞 장과 같은 파일)
- `u_wall_scene.py`: 시작 `START` (0, 1), 목표 `GOAL` (3, 1), 벽 세 개 `WALLS`, 가장 가까운 벽까지의 거리와 바깥 방향 `distance_to_wall`, 규칙 세 줄 `decide`, 규칙으로 달린 경로 `run_rules`. (모듈)
- `b01_trapped.py`: 규칙 세 줄로 60초 달린 로봇이 벽 앞 (1.7, 1.027)에 머물러 목표까지 1.300m를 남깁니다. (RENV)
- `pose_tools.py`, `room_scene.py`, `drive_data.py`, `grid_tools.py`: 11장의 도우미 넷입니다. `map_prep`이 11장의 방 지도를 다시 만들 때 씁니다. (모듈, 앞 장과 같은 파일)
- `map_prep.py`: 11장 지도의 막힌 칸 `blocked_cells`, 로봇 반지름 `ROBOT_RADIUS`(0.2m), 그만큼 벽을 두껍게 하는 `inflate`, 좌표를 칸으로 `point_to_cell`, 칸을 좌표로 `cells_to_points`. (모듈)
- `b02_inflate.py`: 빈칸 26928칸 가운데 부풀린 뒤 로봇 중심을 둘 수 있는 칸은 22186칸입니다. 기둥과 아래 벽 사이의 틈은 막히고 섬 아래 통로는 남습니다. 그림 `inflate.png`. (RENV)
- `two_link.py`: 3장의 두 링크 팔입니다. `arm_cspace`가 링크 길이를, `b16`이 `jacobian2`를 씁니다. (모듈, 앞 장과 같은 파일)
- `arm_cspace.py`: 링크 반지름 `LINK_RADIUS`, 장애물 `OBSTACLES`, 관절 범위 `Q_MIN`, `Q_MAX`, `joint_points`, `segment_distance`, 팔과 장애물 사이의 여유 `clearance`, `in_collision`, 곧은 선을 잘라 검사하는 `segment_in_collision`, `joint_space_map`. (모듈)
- `b03_cspace_arm.py`: 1도 간격 361 × 361 = 130321자세 가운데 28.3%가 부딪힙니다. 자세 A, B의 여유는 0.249m, 0.071m이고 C, D는 부딪힙니다. 그림 `cspace_arm.png`. (RENV)

**17차시: 격자 위의 BFS, 다익스트라, A\* (2026-12-07, 교안 path2 33~55쪽, 원고 13.2절)**

- `grid_search.py`: 여덟 방향 이웃 `NEIGHBORS`, 휴리스틱 `octile`, `manhattan`, 갈 수 있는 이웃 `passable_neighbors`, 세 방법을 한 함수로 쓴 `search`, `path_length`. (모듈)
- `b04_bfs_wave.py`: 6 × 10 글자 지도에 BFS 걸음 수를 칸마다 찍습니다. 목표까지 10걸음입니다. (RENV)
- `b05_grid_search.py`: 방 지도에서 BFS, 다익스트라, A*(옥타일), A*(맨해튼), 가중 A*의 경로 길이(8.143, 7.982, 7.982, 7.982, 8.023m)와 펼친 칸 수(20997, 20993, 3786, 2649, 1446). 그림 `grid_search.png`. (RENV)
- `b07_heuristic.py`: 닿을 수 있는 22176칸에서 옥타일은 한 칸도 넘치지 않고 맨해튼은 21243칸에서 넘칩니다(가장 크게 2.900m). 경로는 11.810, 12.338, 12.379m입니다. (RENV)

**18차시: 퍼텐셜 필드와 거리장, 표본 기반 계획 (2026-12-07, 교안 path2 56~82쪽, 원고 13.3 ~ 13.4절)**

- `potential_field.py`: 당기는 세기 `ATTRACTIVE_GAIN`(1.0), 미는 세기 `REPULSIVE_GAIN`(0.02), 미는 범위 `REPULSIVE_RANGE`(0.4m), 높이 `potential`, 내리막 `negative_gradient`. (모듈)
- `b08_potential.py`: 내리막을 따라 60초 굴린 점이 (1.702, 1.0)에서 섭니다. 목표까지 1.298m가 남고, 둘레 1cm의 여덟 점이 모두 더 높습니다(국소 최소점). (RENV)
- `b09_navfn.py`: 목표에서 퍼뜨린 거리장을 따라 60걸음, 3.704m로 목표 칸에 닿습니다. 그림 `potential.png`. (RENV)
- `sampling_planners.py`: `PRM`, `RRT`(`star=True`이면 RRT*), `path_length`, 부모를 거슬러 경로를 만드는 `reconstruct_path`, `subtree`, 지름길 `shortcut`. (모듈)
- `b11_prm_rrt.py`: PRM은 점 302개, 간선 1491개, 경로 3.684rad입니다. RRT는 617번 뽑아 나무 점 204개, 7.601rad이고 RRT*는 3000번째에 3.536rad입니다. 고친 사본에서는 교안의 숫자(599번, 201개, 6.623rad, 3.528rad)가 나옵니다. 그림 `sampling.png`. (RENV, 고친 사본)
- `b12_rrt_seeds.py`: 씨앗 20개 모두 길을 찾고 길이는 3.95~8.17rad입니다(평균 5.77, 고친 사본과 교안은 5.72). (RENV, 고친 사본)

**19차시: 경로 다듬기, 시간 매기기, 손끝 확인 (2026-12-08, 교안 path2 83~118쪽, 원고 13.5 ~ 13.6절)**

- `time_parameterization.py`: 사다리꼴 속도 `trapezoidal_profile`, 3차 스플라인 `spline`, 가운데 점을 넣어 가며 부딪히지 않는 곡선을 찾는 `safe_spline`, 경유점마다 멈췄다 가는 `stop_and_go_trajectory`. (모듈)
- `b13_smooth.py`: 이 PC에서는 원본과 영문판 모두 `safe_spline`의 `RuntimeError`로 멈춥니다. 고친 사본에서는 교안의 숫자가 나옵니다(꼭짓점 35개 → 4개, 4.953rad, 스플라인의 가장 좁은 여유 -36.6mm, 안전 스플라인 4.7mm). 그림 `smooth.png`는 고친 사본에서만 나옵니다. (RENV에서 같은 오류, 고친 사본)
- `b14_trapezoid.py`: 2.0rad는 2.500초, 0.3rad는 0.775초입니다(등속 없이 가장 빠를 때 0.774rad/s). 그림 `trapezoid.png`. (RENV)
- `b16_fk_path.py`: `b13`과 같은 까닭으로 멈춥니다. 고친 사본에서는 손끝이 지나간 길 1.348m, 받침에서 가장 가까울 때 0.371m, 야코비안 행렬식의 가장 작은 값 0.0600(팔꿈치 30.0도)입니다. 그림 `fk_path.png`는 고친 사본에서만 나옵니다. (RENV에서 같은 오류, 고친 사본)
- `lab19a_trapezoid.py`: 19차시 실습 1의 정답입니다. 2rad를 (v_max, a_max) 네 쌍으로 갑니다(2.500, 2.000, 2.125, 4.250초). (RENV)
- `lab19b_shortcut.py`: 19차시 실습 2, 3의 정답입니다. 지름길을 0, 10, 50, 200번 시도한 꼭짓점 수(40, 24, 5, 5개)와 걸리는 시간(24.086, 16.626, 8.294, 8.294초). 고친 사본에서는 35, 10, 4, 4개입니다. (RENV, 고친 사본)

**20차시: 실습, 기둥 사이로 팔 뻗기 (2026-12-08, 교안 path2 119~157쪽, 원고 13.7 ~ 13.8절)**

- `lab_scene.py`: 링크 길이 `LINK_LENGTHS`, 기둥 `PILLARS`, 관절 한계(joint limits) `JOINT_LIMITS`, `START_POSE`, `GOAL_POSE`, 장면을 만드는 `XML(kp)`, MuJoCo의 `mj_geomDistance`로 묻는 `CollisionChecker`(`distance`, `in_collision`, `segment_in_collision`). (모듈)
- `frame_tools.py`: 4장의 `frame_grid`입니다. (모듈, 앞 장과 같은 파일)
- `b18_scene.py`: 팔과 기둥 사이는 시작 자세에서 179mm, 목표 자세에서 83mm이고, 둘을 관절 공간에서 곧게 이으면 부딪힙니다. 그림 `arm_scene.png`. (RENV)
- `lab_planner.py`: 속도와 가속 한계 `V_MAX`, `A_MAX`, RRT와 지름길과 시간 매기기를 잇는 `plan(seed, margin)`. (모듈)
- `execution_tools.py`: 목표 함수를 0.002초마다 position 액추에이터에 넣어 돌리고 시각, 관절, 목표, 손끝, 접촉 수, 거리를 기록하는 `execute`. (모듈)
- `b20_execute.py`: 목표를 한 번에 주면 팔이 기둥을 51.8mm 파고듭니다. 계획한 궤적은 가장 좁을 때 35.2mm를 남기고, 목표와 실제 관절의 차이는 가장 클 때 [1.85 0.55 0.22]도입니다. 그림 `arm_compare.png`. (RENV)
- `lab20a_margin.py`: 20차시 실습 1의 정답입니다. 여유 0mm로 계획하면 실행 중 가장 좁은 거리가 -0.2mm이고 22걸음 동안 기둥에 닿습니다. 30mm는 35.2mm를 남기고, 60mm는 8000번 안에 길을 찾지 못합니다. (RENV)
- `lab20b_kp.py`: 20차시 실습 2의 정답입니다. kp 50에서 차이가 [1.85 0.55 0.22]도, kp 200에서 [0.85 0.21 0.04]도입니다. (RENV)

## 실행 방법

폴더 안에서 실행합니다. 스크립트가 같은 폴더의 도우미 모듈을 불러 쓰기 때문입니다. 그림을 저장하는 스크립트는 현재 폴더에 png를 씁니다.

```
cd 13-path-planning
python b05_grid_search.py
python b20_execute.py
```

- 필요한 패키지는 numpy, scipy, matplotlib, mujoco입니다. MuJoCo 없이 도는 것은 12개입니다. `b04`는 표준 라이브러리만, `b01`, `b08`, `b12`는 numpy만, `b03`, `b09`, `b11`은 matplotlib도, `lab19a`, `lab19b`는 numpy와 scipy, `b13`, `b14`, `b16`은 scipy와 matplotlib도 씁니다. `b02`, `b05`, `b07`은 `map_prep`이 11장의 방 장면을 다시 만들기 때문에 MuJoCo를 쓰고, `b18`, `b20`, `lab20a`, `lab20b`는 실습 장면 때문에 씁니다.
- 이 PC에서는 RENV의 파이썬으로 `PYTHONIOENCODING=utf-8`, `PYTHONDONTWRITEBYTECODE=1`, `MPLBACKEND=Agg`를 주고 돌렸습니다. 스크립트 하나에 0.1~14.4초 걸렸습니다(`b11`이 가장 길고 다음이 `lab20a` 6.2초).
- 이 폴더에서 `uv run`을 쓰지 마세요. 이 폴더는 자습 저장소 안에 있어서, uv는 저장소 맨 위의 `pyproject.toml`을 찾아 큰 환경(PyTorch 등)을 만듭니다. 위 패키지가 있는 파이썬으로 직접 실행하세요.
- 원본은 로봇 과정 저장소의 `src/13-path-planning`에서 `uv run python b20_execute.py`처럼 돌립니다. 교안 142쪽의 `cd examples\vol3\13-path-planning`은 교안이 같은 폴더를 부르는 이름입니다.

## 이 PC에서 멈추는 두 예제

- `b13_smooth.py`와 `b16_fk_path.py`는 이 PC에서 `RuntimeError`로 멈춥니다. 원본은 `시간매기기.py` 44행의 "안전한 스플라인을 찾지 못했다. 꺾은선 그대로 쓰자", 영문판은 `time_parameterization.py` 45행의 "Could not find a safe spline. Use the polyline as it is"입니다. 종료 코드는 양쪽 모두 1이고, 멈추기 전에 찍는 줄은 없습니다. `outputs/b13_smooth.txt`, `outputs/b16_fk_path.txt`에는 그 오류 글이 들어 있습니다.
- 까닭은 노트 0절이 찾았습니다. `arm_cspace.segment_in_collision`은 검사점 수를 `int(np.ceil(np.linalg.norm(q2 - q1) / resolution)) + 1`로 셉니다. RRT의 한 걸음 0.2rad를 간격 0.02로 나누면 10이어야 하는데 이 PC에서는 10을 아주 조금 넘을 때가 있습니다. 그러면 검사점이 하나 늡니다. 씨앗 0에서는 그 점이 장애물을 0.005mm 파고드는 가지 하나를 막아 그 뒤의 나무가 달라집니다. 뽑는 자세는 같습니다(2026-12-22의 실행, `robotics/ch13/STATE.md`의 `ch13:check` 부분). 무작위를 쓰는 `b11`, `b12`, `b13`, `b16`, `lab19b`가 교안과 다른 까닭입니다.
- 영문판은 이 줄을 고치지 않았습니다. 동작을 바꾸지 않는 것이 규칙이기 때문입니다. 대신 원본 `팔공간.py`와 영문판 `arm_cspace.py`의 그 한 줄만 `... / resolution - 1e-9)) + 1`로 고친 사본을 스크래치에 만들어 다섯 스크립트를 다시 돌렸습니다. 원본과 영문판의 숫자가 같았고(56개), 교안의 숫자가 나왔습니다. 그 출력이 `outputs/*.patched.txt` 5개와 `smooth.patched.png`, `fk_path.patched.png`입니다.
- 노트의 `b13`, `b16` 출력 블록은 교안의 숫자를 실었습니다. 영문판에서는 `outputs/b13_smooth.patched.txt`, `outputs/b16_fk_path.patched.txt`가 그 숫자입니다.

## 이름과 출력에서 바꾼 것

- PEP 8을 따릅니다. 모듈, 함수, 변수는 `lower_snake_case`, 클래스는 `CollisionChecker`, 모듈의 고정값은 대문자 상수입니다(`START`, `GOAL`, `WALLS`, `SENSING_RANGE`, `ROBOT_RADIUS`, `LINK_RADIUS`, `OBSTACLES`, `Q_MIN`, `Q_MAX`, `NEIGHBORS`, `ATTRACTIVE_GAIN`, `REPULSIVE_GAIN`, `REPULSIVE_RANGE`, `LINK_LENGTHS`, `PILLARS`, `JOINT_LIMITS`, `START_POSE`, `GOAL_POSE`, `V_MAX`, `A_MAX` 등). 스크립트 안에서 계산해 얻는 값은 소문자입니다(`start`, `goal`, `passable`).
- `../glossary.md`에 같은 한국어 낱말이 같은 영어 이름으로 있으면 그 이름을 그대로 썼습니다(`Q_MIN`, `Q_MAX`, `rng`, `seed`, `path`, `pose`, `tip`, `elbow`, `fig`, `axes`, `log`, `history`, `duration` 등 95쌍). 새 이름은 111쌍입니다. 위 장들의 표에 같은 한국어 낱말이 다른 영어 이름으로 있는 것은 37쌍이고, 뜻이 달라서 다르게 옮겼습니다(`칸` → `cell`, `줄` → `queue`, `간격` → `resolution` 등). 모두 `glossary-additions.md`에 있습니다. 앞 장과 같은 파일 7개에만 나오는 93쌍은 그 장의 이름 그대로입니다.
- 영어 용어는 `../../hbkb/terms.json`의 표기를 따랐습니다(inflation, waypoint, trajectory, joint limits, planner). 그 표에 없는 낱말은 이 분야의 코드가 흔히 쓰는 이름으로 옮겼습니다. 여유는 `clearance`, 부딪히는지는 `in_collision`, 곧은 선의 검사는 `segment_in_collision`, 검사 간격은 `resolution`, 부모를 거슬러 잇기는 `reconstruct_path`, 목표 쪽으로 뽑는 비율은 `goal_bias`, 당김과 밂은 `ATTRACTIVE_GAIN`, `REPULSIVE_GAIN`, 내리막은 `negative_gradient`, 사다리꼴은 `trapezoidal_profile`, 날것과 짧게는 `raw`, `shortened`입니다.
- 실습 장면의 여유는 `margin`입니다(`CollisionChecker(margin)`, `plan(seed, margin)`). 교안 154쪽의 용어집과 노트는 이 여유를 collision padding이라고 적습니다. 코드는 수업의 파일 이름 `lab20a_margin.py`와 MuJoCo의 낱말 margin에 맞추었습니다. 두 링크 팔의 `여유` 함수는 거리를 돌려주므로 `clearance`입니다.
- 원래 영어인 함수 이름 `PRM`, `RRT`, `XML`과 기호 이름 `U`, `L1`, `L2`, `L3`, `q`, `q1`, `q2`, `h`, `d`는 그대로 두었습니다.
- 키워드 인자 이름도 영어입니다(`n_steps=`, `step_deg=`, `max_iter=`, `star=`, `attempts=`, `step=`, `seed=`, `margin=`, `duration=`, `cols=`). 이 이름으로 부르는 곳도 함께 바꾸었고, 도우미 비교에서 원본과 영문판을 키워드로 불러 같은 결과를 확인했습니다.
- 데이터 문자열: `search`에 넘기는 방법 이름 `"다익스트라"`는 `"Dijkstra"`입니다. 함수는 `"BFS"`와 `"A*"`만 견주므로 다른 글자는 모두 다익스트라로 돕니다(원본과 같음). 자세 이름 가, 나, 다, 라는 `A`, `B`, `C`, `D`입니다. 실행 기록의 열쇠 "시각", "관절", "목표", "손끝", "접촉", "거리"는 `"time"`, `"q"`, `"target"`, `"tip"`, `"contacts"`, `"distance"`이고, 계획 정보의 열쇠 여섯은 `"RRT iterations"`, `"tree points"`, `"RRT vertices"`, `"shortcut vertices"`, `"path length (rad)"`, `"collision checks"`입니다. 순서는 원본과 같습니다.
- MJCF: `lab_scene.XML`에서 한글이던 세 이름만 바꾸었습니다. 모델 이름 "기둥 사이의 3관절 팔"은 `3-joint arm between pillars`, 텍스처 `격자`는 `grid`, 재질 `바닥재`는 `floor_mat`입니다(4장과 같은 이름). 몸체, 관절, 모양, 사이트, 카메라 이름은 원래 영어입니다. 도우미 비교에서 세 이름을 맞춘 글이 같고, 컴파일한 모델의 배열과 이름이 같은지 확인했습니다.
- 출력 문구: 단위 `도`는 `deg`, `초`는 `s`, `→`는 `->`, `×`는 `x`, 범위의 `~`는 `to`로 쓰고, 숫자와 단위 사이를 한 칸 띄웠습니다(`0.249m` → `0.249 m`, `7.601rad` → `7.601 rad`). `N번`, `N개`는 낱말로 풀었습니다(`617 samples drawn`, `302 points`, `35 vertices`). 출력의 숫자를 원본과 순서대로 견줄 수 있게 영어 문구에서도 숫자의 순서를 원본과 같게 했습니다.
- 출력 칸 폭과 숫자 형식(`:7.3f`, `:4d`, `:2d` 등)은 하나도 바꾸지 않았습니다. `b05`의 표 머리말만 영어 글자 수에 맞춰 빈칸을 다시 넣었습니다(`"   Length   Steps Expanded  Method"`).
- 한글 글꼴 줄 `plt.rcParams["font.family"] = "AppleGothic"`은 10개 파일(`b02`, `b03`, `b05`, `b09`, `b11`, `b13`, `b14`, `b16`, `b20`, `frame_tools`)에서 뺐습니다. `axes.unicode_minus = False`는 눈금 모양을 같게 하려고 남겼습니다. 그래서 영문판은 글꼴 경고 없이 돌고, 그림의 글자는 matplotlib 기본 글꼴(DejaVu Sans)입니다.
- 주석과 독스트링의 `×`는 `x`, `→`는 `->`로 썼습니다. 코드에 남은 ASCII 밖 글자는 수식 기호 ², √, ±, θ, π, ∇뿐입니다.
- `from` 줄의 순서: 영어 모듈 이름의 알파벳 순서로 다시 정렬했습니다. 한 줄 안에서는 상수, 클래스, 함수 순서입니다(`from lab_scene import GOAL_POSE, START_POSE, XML, CollisionChecker`). 모듈을 불러올 때 하는 일은 상수 정의와 그래프 설정뿐이라 순서가 결과를 바꾸지 않습니다.
- 줄 번호: 영문판은 맨 위에 원본 표시 줄이 하나 더 있고, 그 아래는 원본과 줄마다 맞습니다(영문판 n+1행이 원본 n행). 글꼴 줄을 뺀 10개는 글꼴 줄 아래부터 원본과 줄 번호가 같습니다. `two_link.py`만 독스트링이 두 줄이라 한 줄 더 밀립니다(3장 영문판과 같음).

## 원본 그대로 옮긴 것

동작에 영향이 없는 아래 것들은 원본과 줄을 맞추려고 고치지 않았습니다.

- `segment_in_collision`의 검사점 수 계산(위 "이 PC에서 멈추는 두 예제").
- `zip()`에 `strict=`가 없는 일곱 곳(ruff B905: `b03`, `b05`, `b11` 두 곳, `frame_tools`, `grid_tools`, `time_parameterization`), 이웃한 쌍을 `zip`으로 도는 `time_parameterization.py` 50행(RUF007), `lab19a_trapezoid.py` 8행의 `2.0 >= accel_distance`(SIM300).
- `b05_grid_search.py`와 `b16_fk_path.py`의 긴 `from` 줄은 원본처럼 한 줄입니다(ruff I001이 여러 줄로 나누라고 알림).
- `lab19a_trapezoid.py`의 독스트링은 원본처럼 (v_max, a_max) 세 가지(three)라고 적지만 목록에는 네 쌍이 있습니다.
- `lab20a_margin.py`의 독스트링은 원본처럼 약 12초(about 12 s)라고 적습니다. 이 PC에서는 6.2초 걸렸습니다.
- `lab20b_kp.py`는 원본처럼 `execution_tools` 모듈의 이름 `XML`을 kp를 고정한 함수로 바꿔 끼웁니다. `lab_scene.py`는 고치지 않습니다.
- `lab_planner.plan`은 원본처럼 RRT가 길을 찾지 못하면 `shortcut`에서 `TypeError`로 멈춥니다(교안 144쪽이 적은 동작). `lab20a_margin.py`가 그 경우를 따로 알리는 까닭입니다.

## 확인한 방법과 결과

1. 실행 비교: 원본 36개와 영문판 36개를 따로 새 스크래치 폴더에 복사해 스크립트 19개를 RENV로 돌렸습니다(마지막 실행 2026-12-15 10:23~10:26). 화면 출력에서 숫자와 `True`, `False`, `inf`를 순서대로 뽑아 견주었습니다. 19개 모두 같았습니다(255개). 종료 코드도 같았습니다(17개는 0, `b13`과 `b16`은 양쪽 1). 영문판의 표준 오류는 끝까지 도는 17개에서 비어 있었습니다. 원본은 그림을 그리는 예제에서 글꼴 경고를 67~624줄 찍습니다.
2. 고친 사본 비교: 위 한 줄을 양쪽에서 고친 사본으로 `b11`, `b12`, `b13`, `b16`, `lab19b`를 돌렸습니다. 다섯 모두 같았고(56개), 교안의 숫자였습니다.
3. 도우미 비교: 이 장의 원본 모듈 10개와 영문판 모듈 10개를 한 파이썬에 함께 불러 같은 인자로 부르고, 돌려준 값의 모양, 자료형, 값이 모두 같은지 보았습니다. 81개 항목이 같았습니다(`outputs/_helpers_check.txt`). 키워드로 부른 호출, PRM과 RRT와 RRT*가 길을 찾지 못하는 경우, `safe_spline`의 `RuntimeError`, MJCF 글과 컴파일한 모델, 충돌 검사 횟수(3729), 접촉이 생기는 실행 기록이 들어 있습니다.
4. 오류로 끝나는 길: `plan(seed=0, margin=0.06)`을 원본과 영문판에서 따로 불렀습니다. 둘 다 `TypeError: len() of unsized object`로 멈추고, 멈춘 줄은 원본 `표본계획.py` 103행과 영문판 `sampling_planners.py` 104행입니다(교안 144쪽이 적은 오류와 같음).
5. 앞 장과 같은 파일 7개는 앞 장의 영문판과 둘째 줄부터 끝까지 같습니다(`diff`로 확인). 그 영문판들은 각 장에서 이미 확인한 것입니다.
6. 코드 모양 비교: 36쌍 모두 토큰에서 이름, 문자열, 주석, import 줄, 글꼴 줄을 빼고 숫자, 연산자, 키워드, 줄 구조, f-string 형식을 견주었습니다. 36쌍 모두 같았습니다. 줄마다 빈 줄, 주석 줄, 코드 줄의 배치도 맞았습니다. import는 이름을 맞춘 뒤 집합으로 같았습니다. 실행으로 지나가지 않는 줄도 이것으로 확인했습니다. 같은 자리에 나온 원본 이름과 영어 이름을 짝지어 대응표를 만들었습니다(한국어 이름 305개, 336쌍).
7. 문자열 짝 읽기: 스크립트와 모듈의 한국어 문자열과 영어 문자열을 나란히 놓고 모두 읽었습니다. 영문판에 한글은 한 글자도 남아 있지 않습니다.
8. 36개 모두 `python -m py_compile`을 통과했습니다(스크래치 사본에서).
9. ruff 0.16.6으로 로봇 과정 저장소의 규칙(`E, F, I, B, UP, N, RUF, SIM, PERF`)을 스크래치 사본에 적용했습니다. 영문판 302개, 원본 567개입니다. 남은 것은 원본 모양에서 나온 것이라 고치지 않았습니다.
   - E501(한 줄 88자 초과) 281개(원본 165개): 교재 코드는 한 줄을 길게 쓰고, 영어 주석과 문구가 더 깁니다.
   - N802 3개(`XML`, `PRM`, `RRT`), N806 5개(`L1`, `L2`, `L3`, `U` 두 곳), N803 2개(`pose_tools`의 `T`): 원래 영어인 이름과 기호입니다. 원본은 한글 이름까지 더해 N806 179개, N803 118개, N802 68개, N801 2개였습니다.
   - B905 7개, SIM300 1개, RUF007 1개: 원본과 같은 자리입니다(위 "원본 그대로 옮긴 것").
   - I001 2개: `b05_grid_search.py` 7행(89자)과 `b16_fk_path.py` 5행(93자)의 `from` 줄입니다. 영어 이름으로 옮기면서 88자를 넘었고, 원본과 줄을 맞추려고 한 줄로 두었습니다. 원본의 I001 4개(`b01`, `b08`, `b09`, `디귿장면.py`에서 `from` 줄 안의 이름 순서)는 영문판에서 이름을 정렬해 없어졌습니다.
   - 원본의 RUF001, RUF002, RUF003 22개(`×` 등)는 영문판에 없습니다.
   - 자습 저장소 맨 위에서 ruff를 돌리면 이 폴더의 모듈을 바깥 패키지로 보아 I001을 더 많이 알립니다. 폴더 안에서 `--isolated`로 돌려야 위 숫자가 나옵니다.
10. 그림 10장은 원본 그림과 크기가 모두 같았습니다. 0.19~2.54%의 화소가 달랐고, 모두 제목, 범례, 축 이름 자리입니다. 원본 그림은 이 PC에 `AppleGothic`이 없어 한글이 빈 네모로 나옵니다. 영문판 그림 10장을 모은 시트 넉 장으로 영어 글자가 잘리거나 겹치지 않는 것을 눈으로 확인했습니다.

| 파일 | 확인 | 숫자 일치 | 출력 |
|---|---|---|---|
| `pointbot.py` | 모듈, 앞 장과 같은 파일 | `../05-ros2-basics/pointbot.py`와 첫 줄만 다름 | 출력 없음 |
| `u_wall_scene.py` | 모듈 | 도우미 비교 5항목 같음 | 출력 없음 |
| `b01_trapped.py` | RENV | 예 (8개) | `outputs/b01_trapped.txt` |
| `pose_tools.py` | 모듈, 앞 장과 같은 파일 | `../11-slam/pose_tools.py`와 첫 줄만 다름 | 출력 없음 |
| `room_scene.py` | 모듈, 앞 장과 같은 파일 | `../11-slam/room_scene.py`와 첫 줄만 다름 | 출력 없음 |
| `drive_data.py` | 모듈, 앞 장과 같은 파일 | `../11-slam/drive_data.py`와 첫 줄만 다름 | 출력 없음 |
| `grid_tools.py` | 모듈, 앞 장과 같은 파일 | `../11-slam/grid_tools.py`와 첫 줄만 다름 | 출력 없음 |
| `map_prep.py` | 모듈 | 도우미 비교 7항목 같음 | 출력 없음 |
| `b02_inflate.py` | RENV | 예 (8개) | `outputs/b02_inflate.txt`, `outputs/inflate.png` (0.85% 다름) |
| `two_link.py` | 모듈, 앞 장과 같은 파일 | `../03-kinematics/two_link.py`와 첫 줄만 다름 | 출력 없음 |
| `arm_cspace.py` | 모듈 | 도우미 비교 10항목 같음 | 출력 없음 |
| `b03_cspace_arm.py` | RENV | 예 (12개) | `outputs/b03_cspace_arm.txt`, `outputs/cspace_arm.png` (1.78% 다름) |
| `grid_search.py` | 모듈 | 도우미 비교 14항목 같음 | 출력 없음 |
| `b04_bfs_wave.py` | RENV | 예 (54개) | `outputs/b04_bfs_wave.txt` |
| `b05_grid_search.py` | RENV | 예 (16개) | `outputs/b05_grid_search.txt`, `outputs/grid_search.png` (1.06% 다름) |
| `b07_heuristic.py` | RENV | 예 (14개) | `outputs/b07_heuristic.txt` |
| `potential_field.py` | 모듈 | 도우미 비교 3항목 같음 | 출력 없음 |
| `b08_potential.py` | RENV | 예 (11개) | `outputs/b08_potential.txt` |
| `b09_navfn.py` | RENV | 예 (3개) | `outputs/b09_navfn.txt`, `outputs/potential.png` (2.54% 다름) |
| `sampling_planners.py` | 모듈 | 도우미 비교 12항목 같음 | 출력 없음 |
| `b11_prm_rrt.py` | RENV, 고친 사본 | 예 (16개, 고친 사본 16개) | `outputs/b11_prm_rrt.txt`, `outputs/b11_prm_rrt.patched.txt`, `outputs/sampling.png` (1.52% 다름) |
| `b12_rrt_seeds.py` | RENV, 고친 사본 | 예 (8개, 고친 사본 8개) | `outputs/b12_rrt_seeds.txt`, `outputs/b12_rrt_seeds.patched.txt` |
| `time_parameterization.py` | 모듈 | 도우미 비교 11항목 같음 | 출력 없음 |
| `b13_smooth.py` | RENV에서 같은 오류, 고친 사본 | 고친 사본에서 예 (11개) | `outputs/b13_smooth.txt` (오류 글), `outputs/b13_smooth.patched.txt`, `outputs/smooth.patched.png` (1.82% 다름) |
| `b14_trapezoid.py` | RENV | 예 (8개) | `outputs/b14_trapezoid.txt`, `outputs/trapezoid.png` (0.84% 다름) |
| `b16_fk_path.py` | RENV에서 같은 오류, 고친 사본 | 고친 사본에서 예 (5개) | `outputs/b16_fk_path.txt` (오류 글), `outputs/b16_fk_path.patched.txt`, `outputs/fk_path.patched.png` (0.19% 다름) |
| `lab19a_trapezoid.py` | RENV | 예 (16개) | `outputs/lab19a_trapezoid.txt` |
| `lab19b_shortcut.py` | RENV, 고친 사본 | 예 (16개, 고친 사본 16개) | `outputs/lab19b_shortcut.txt`, `outputs/lab19b_shortcut.patched.txt` |
| `lab_scene.py` | 모듈 | 도우미 비교 12항목 같음 | 출력 없음 |
| `frame_tools.py` | 모듈, 앞 장과 같은 파일 | `../04-mujoco-basics/frame_tools.py`와 첫 줄만 다름 | 출력 없음 |
| `b18_scene.py` | RENV | 예 (15개) | `outputs/b18_scene.txt`, `outputs/arm_scene.png` (1.58% 다름) |
| `lab_planner.py` | 모듈 | 도우미 비교 4항목 같음 | 출력 없음 |
| `execution_tools.py` | 모듈 | 도우미 비교 3항목 같음 | 출력 없음 |
| `b20_execute.py` | RENV | 예 (22개) | `outputs/b20_execute.txt`, `outputs/arm_compare.png` (2.39% 다름) |
| `lab20a_margin.py` | RENV | 예 (18개) | `outputs/lab20a_margin.txt` |
| `lab20b_kp.py` | RENV | 예 (10개) | `outputs/lab20b_kp.txt` |

- 숫자는 이 PC의 원본 출력과 견준 것입니다. 교안의 숫자와는 아홉 곳이 다릅니다(노트 0절 "이 컴퓨터의 실행과 교안의 숫자"). `b02`, `b05`, `b07`은 칸 수가 1씩 작고, `b11`, `b12`, `lab19b`는 RRT의 숫자가 다르고, `b13`, `b16`은 멈추고, `b20`은 충돌 검사 수가 12231입니다(교안 12219). 영문판의 출력은 이 PC의 원본 출력과 같으니 같은 곳이 교안과 다릅니다.
- `lab20a`, `lab20b`의 숫자는 교안에 채워 보는 빈칸으로 나옵니다(교안 144, 145쪽). 교안이 적은 값과는 맞습니다. `lab20b`의 kp 50 줄은 `b20`의 마지막 줄 [1.85 0.55 0.22]도와 같습니다(교안 145쪽이 확인하라고 한 것). 어깨의 차이는 1.85도에서 0.85도로 줄어 교안 140, 153쪽의 "실제 1.85도 → 0.85도"와 같습니다.

## 이 PC에서 돌리지 못한 것

- 없습니다. 36개 모두 이 PC(Windows)에서 돌렸습니다. 이 장의 스크립트에는 카메라, 화면 창, ROS 2가 필요 없습니다. `b18`의 `mujoco.Renderer`는 창을 띄우지 않고 그림을 만듭니다.
- 다만 `b13`과 `b16`은 원본과 똑같이 오류로 멈추므로, 끝까지 돈 출력과 그림은 한 줄을 고친 사본의 것뿐입니다.
- 교안의 숫자 가운데 `b02`, `b05`, `b07`의 1칸 차이와 `b20`의 충돌 검사 수 차이는 처음에는 까닭을 찾지 못했습니다. 2026-12-22에 실행으로 찾았습니다. 앞의 셋은 라이다 레이 하나가 기둥에 닿기만 하는 자리이고, `b20`은 검사점 수를 올림할 때 하나씩 느는 것입니다(`robotics/ch13/STATE.md`의 `ch13:check` 부분).

## 점검 단계가 바꾼 것 (2026-12-15)

점검 단계(en:check)가 2026-12-15에 1장, 13장, 14장, SLAM 12교시 수업자료의 영문판을 서로, 그리고 앞 장들과 견주고 이 폴더에서 아래를 바꾸었습니다.

- 이름 하나를 바꾸었습니다. `다음`은 `next_cell`에서 `neighbor`로 바꾸었습니다(`grid_search.py`, `b04_bfs_wave.py`, `b09_navfn.py`). 지금 칸의 이웃 칸 하나이고, 14장 `map_tools.py`가 같은 `다음`을 `neighbor`로 옮겼기 때문입니다. 파이썬 토큰 단위로 바꾸어 주석, 출력 문구, 줄 번호는 그대로입니다. 그래서 `../glossary.md`의 "노트와 페이지가 쓰는 한국어 이름 (13장)"이 적은 줄 대응도 그대로 맞습니다.
- `벽까지` → `distance_to_wall`은 그대로입니다. 점검 단계가 한때 11장과 같은 `dist_to_wall`로 바꾸었다가 같은 날 되돌렸습니다. 11장, SLAM 12교시, 이 장의 `map_prep.py`가 `dist_to_wall`이라고 부르는 것은 칸마다의 거리 배열이고, `u_wall_scene.py`의 함수는 (거리, 바깥쪽 단위 벡터)를 돌려주어 쓰임이 다릅니다. 또 같은 때 돌던 퍼텐셜 단계(pot:read)의 실행 파일(`../../ch13/potential/runs/`)이 이 함수를 `distance_to_wall`이라는 이름으로 부릅니다. 되돌린 네 파일(`u_wall_scene.py`, `b01_trapped.py`, `b08_potential.py`, `potential_field.py`)은 바꾸기 전과 바이트까지 같고, `b09_navfn.py`는 위의 `neighbor`만 다릅니다.
- 이름 대응표 `glossary-additions.md`를 `../glossary.md`의 "13장 (13-path-planning)" 절로 옮기고 이 폴더에서 지웠습니다.
- 다시 돌린 것: 원본(커밋 `5a0a40f`)과 영문판을 따로 새 스크래치 폴더에 복사해 RENV로 스크립트 19개를 모두 돌렸습니다. 종료 코드는 모두 같았습니다(17개는 0, `b13`과 `b16`은 양쪽 1로 같은 `RuntimeError`). 화면 출력의 숫자도 같았습니다(원본 쪽 250개). `b07`의 한 줄은 원본이 "옥타일×2", 영문판이 "octile x2"라서 견주는 도구가 원본의 2만 숫자로 읽었고, 그 줄의 다른 숫자는 같습니다. 영문판의 화면 출력은 `outputs/`의 파일과 같았고(`b13`, `b16`은 오류 글의 마지막 줄이 같음), 그림 8장은 `outputs/`의 그림과 바이트까지 같았습니다. 되돌린 뒤 `b01`, `b08`, `b09`를 다시 돌려 같은 결과를 얻었습니다. 도우미 모듈 `lab_planner.py`, `lab_scene.py`도 양쪽 모두 출력 없이 끝났습니다.
