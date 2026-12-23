# 14장 내비게이션 코드 영문판 (14-navigation)

이 폴더에는 "파이썬 완전 백과사전 3권" 14장(내비게이션: 바퀴 로봇을 목적지까지)의 예제를 영어 이름으로 다시 쓴 파일이 있습니다. 교안의 시간표로는 로봇 추정과 제어 5일차의 21~25차시입니다. 수업은 2026-12-09(수) 오전에 21~23차시를 했습니다(학습자의 기록, 교안 `navi2`). 24, 25차시는 수업 기록이 아직 없습니다. 기준은 수업 판입니다. 로봇 과정 저장소 `src/14-navigation`의 커밋 `5a0a40f`(2026-12-09 10:43)에 있는 파이썬 46개를 옮겼습니다.

바뀐 것은 이름, 주석, 독스트링(docstring), 출력 문구, 그림 속 글자, 파일 이름입니다. 계산과 순서는 원본과 같습니다. 화면 출력이 있는 파일 37개 모두 출력의 숫자가 원본과 같았습니다(모두 651개). 도우미 모듈 9개는 원본과 영문판을 같은 입력으로 불러 보았고 54개 항목이 모두 같았습니다.

- 파이썬 46개: 본편 36개와 `extra/` 10개입니다. 본편은 예제 14개(`b01`~`b15`. 번호 `b06`은 수업 폴더에도 없습니다), 교안의 "직접 실행"에 답하는 파일 13개(`lab21a`~`lab25b`), 도우미 모듈 9개입니다. `extra/`(원본 폴더 `추가/`)에는 그림을 그리는 예제의 개정 판 9개와 교안 그림을 만드는 `make_figures.py`가 있습니다.
- `outputs/`: 이 PC에서 영문판을 돌린 출력입니다. 화면 출력 37개(본편 27개는 `outputs/<파일 이름>.txt`, `extra/`의 10개는 `outputs/extra/<파일 이름>.txt`), 그림 13장(본편 10장은 `outputs/`, `make_figures.py`의 3장은 `outputs/extra/`), 도우미 모듈 비교 결과 `_helpers_check.txt`, 예제 14개의 숫자를 강의실 서버의 실행 결과와 원고의 출력에 견준 `_reference_check.txt`입니다. 개정 판 9개의 그림은 본편의 그림과 바이트까지 같아서 따로 두지 않았습니다.
- 식별자 대응은 `../glossary.md`의 "14장 (14-navigation)" 절에 있습니다. 점검 단계(en:check)가 2026-12-15에 이 폴더의 `glossary-additions.md`를 그 절로 옮기고 지웠고, 이 폴더를 `../README.md`의 목록에 더했습니다(맨 아래 "점검 단계가 바꾼 것 (2026-12-15)").
- `dwa` 그림 풀이(`../../../dwa`)가 인용하는 수업 코드의 줄과 이름이 영문판의 어디인지는 아래 "DWA 그림 풀이가 쓰는 이름" 절에 있습니다.

## 수업 판인지 확인한 것

- 2026-12-14에 `git show HEAD:src/14-navigation/<파일>`로 46개를 스크래치 폴더에 꺼냈습니다. 2026-12-15에 다시 견주었을 때 로봇 과정 저장소의 HEAD는 `84266b6`(2026-12-15 10:26)이었습니다. `src/14-navigation`은 `5a0a40f` 뒤로 바뀐 것이 없고(`git diff 5a0a40f HEAD -- src/14-navigation`이 비어 있음), 꺼낸 사본 46개는 HEAD의 파일과 sha1이 모두 같았습니다. 이 폴더에 커밋된 파일은 파이썬 46개가 전부입니다.
- 작업 폴더에는 학습자가 커밋하지 않은 수정이 13개 파일에 있습니다(`b01`, `b02`, `b03`, `b04`, `b08`, `b10`, `b11`, `b12`, `b14`, `b15`, `감시도구.py`, `내비실습.py`, `동적창.py`. 모두 253줄을 더하고 93줄을 뺀 수정). 영문판은 그 수정을 쓰지 않았습니다. 커밋된 판을 옮겼습니다.
- 교재 저장소(playideas/python-book. 이 PC의 사본은 커밋 `ef89393`, 2026-10-26)의 `build-src/vol3/v3c14`에는 파이썬 23개(예제 14개, 도우미 모듈 9개)와 `template.md`가 있습니다. 줄 끝을 맞추어 견주면 22개가 수업 판과 같고, `동적창.py`만 주석 두 곳이 다릅니다. 9행의 주석은 수업 판이 "m. 몸통 0.18m에 여유 0.02m", 교재 저장소 판이 "m"입니다. 38행의 주석은 수업 판이 "부딪히거나, 장애물에 v²/(2×감속)보다 가까이 스치는 후보는 버린다(빠를수록 넓게 비켜 가게)", 교재 저장소 판이 "부딪히거나, 지금 브레이크를 잡아도 장애물 앞에서 못 서는 후보는 버린다"입니다. 코드는 같습니다. 영문판은 수업 판의 주석을 옮겼습니다. "직접 실행"의 답 13개와 `추가` 폴더의 10개는 교재 저장소에 없습니다.
- `바퀴로봇.py`는 8장 수업 폴더의 파일과 같은 파일입니다(HEAD에서 blob이 같음). 그래서 8장의 영문판 `../08-kalman/wheel_robot.py`를 그대로 쓰고 첫 줄만 14장의 주소로 바꾸었습니다. 독스트링이 "Chapter 8"로 시작하는 것도 원본과 같습니다.
- 강의 코드 실험실 사본(`mujoco_webasm/강의코드실험실-사본-전체-2026-12-02.zip`. 강의실 서버에서 2026-12-02 12:32에 받은 것)에는 14장의 코드 23개(예제 14개, 도우미 모듈 9개)와 강의실 서버의 실행 결과 23개가 있습니다. 코드 23개는 수업 판과 같습니다. "직접 실행"의 답과 `추가` 폴더는 사본에 없습니다. 강의실 출력과 견준 결과는 아래 "확인한 방법과 결과"의 9번에 있습니다.

## 첫 줄의 원본 표시

46개 모두 첫 줄이 `# English rewrite of <원본>`입니다. 원본을 적는 꼴은 셋입니다.

- 교재 저장소에 있는 23개(예제 14개, 도우미 모듈 9개): `https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c14/<원래 파일 이름>`입니다. 한글 파일 이름은 퍼센트 인코딩했습니다(`동적창.py` → `%EB%8F%99%EC%A0%81%EC%B0%BD.py`). 23개의 주소를 다시 풀어 교재 저장소 사본의 그 자리에 파일이 있는 것을 확인했습니다.
- "직접 실행"의 답 13개: `the course repository file src/14-navigation/<파일> (instructor lab file, commit 5a0a40f; not in the textbook repository)`입니다.
- `extra/`의 개정 판 9개: `the course repository file src/14-navigation/추가/<파일> (instructor revision, commit 5a0a40f; not in the textbook repository)`입니다. `make_figures.py`는 경로가 `src/14-navigation/추가/그림_만들기.py`이고 괄호 안이 `instructor figure tool for the day-5 deck, commit 5a0a40f; not in the textbook repository`입니다.

## 한글 파일 이름 대응표

| 원본 | 영문판 | 하는 일 | 불러 쓰는 파일 |
|---|---|---|---|
| `이동도구.py` | `motion_tools.py` | 차동 구동(differential drive) 로봇의 기구학: 두 바퀴의 각속도와 몸의 속도 (v, ω) 사이의 변환, 유니사이클 모델(unicycle model)의 한 걸음, 각도 감싸기 | b01 b02 b03 lab21a lab21b lab21c b04 lab22a b10, drive_scene tracking_tools nav_lab, make_figures |
| `주행장면.py` | `drive_scene.py` | 두 바퀴 로봇과 2차원 라이다(lidar)가 있는 MuJoCo 방(11장의 방과 닮은 방), 로봇의 포즈(pose) 읽기, 라이다 점 | b02 lab21b b07 b08 lab23a lab23b b13 b14 b15 lab25a lab25b, nav_lab, make_figures |
| `추종도구.py` | `tracking_tools.py` | 경로 추종: 경로 다시 찍기, 가장 가까운 경로 점, 순수 추종(pure pursuit), 스탠리(Stanley), 명령을 늦게 따르는 바퀴로 달리기, 옆 오차 | b05 lab22b lab22c b10 b11 lab24a, trial_path nav_lab |
| `시험길.py` | `trial_path.py` | 경로 추종을 시험하는 경로(곧은길, 직각 모퉁이, 물결) | b05 lab22b lab22c b11 lab24a |
| `지도도구.py` | `map_tools.py` | 장면의 모양으로 그린 점유 격자(occupancy grid), 부풀린 비용 지도(costmap), 그 위의 A* | b07 b08 lab23a lab23b b14 b15 lab25a lab25b, nav_lab, make_figures |
| `동적창.py` | `dynamic_window.py` | 동적 창 방식(DWA, dynamic window approach): 지금 낼 수 있는 (v, ω) 후보를 짧게 굴려 보고 가장 좋은 것을 고름 | b09 b10 lab23c lab25a, nav_lab |
| `바퀴로봇.py` | `wheel_robot.py` | 8장의 확장 칼만 필터(EKF) 부품: 움직임 모델, 표지 관측, 예측, 갱신 | b11 lab24a |
| `감시도구.py` | `checker_tools.py` | 도착 판정과 진척 감시 | b12 lab24b, nav_lab, make_figures |
| `내비실습.py` | `nav_lab.py` | 14.9절 실습: 전역 A*와 DWA로 MuJoCo 방의 목적지 여러 곳을 차례로 찾아감 | b14 b15 lab25a lab25b, make_figures |
| `추가/` (폴더) | `extra/` | 개정 판 9개와 교안 그림 도구 | |
| `추가/그림_만들기.py` | `extra/make_figures.py` | 5일차 교안의 새 그림 세 장을 다시 계산해 그림 | |

- `b01`~`b15`, `lab21a`~`lab25b`, `추가/`의 개정 판 9개는 파일 이름이 같습니다. 파일이 저장하는 그림 이름 13개(`sideways.png`, `go_to_goal.png`, `pure_pursuit.png`, `costmap.png`, `astar_cost.png`, `dwa_fan.png`, `dwa_vs_pp.png`, `follow_estimate.png`, `nav_scene.png`, `nav_run.png`, `wheel_pairs.png`, `progress.png`, `blocked.png`)는 원래 영어라 그대로입니다. 그림 말고 파일을 쓰는 코드는 없습니다.
- "불러 쓰는 파일"에는 본편과 `make_figures`만 적었습니다. `extra/`의 개정 판 9개는 본편의 같은 이름 파일과 같은 모듈을 불러 씁니다.
- 폴더 이름 `extra`는 5장의 `보충` → `extra`를, 파일 이름 `make_figures`는 6장의 `그림_만들기` → `make_figures`를 따랐습니다.

## 차시별 파일

괄호 안은 이 PC에서 확인한 방법입니다. "RENV"는 이 작업의 스크래치 환경에서 영문판을 돌려 원본 출력과 숫자를 비교한 것입니다. RENV의 판은 파이썬 3.14.10, NumPy 2.5.5, SciPy 1.18.1, matplotlib 3.11.2, MuJoCo 4.0.1이고, 로봇 과정 저장소에 커밋된 `uv.lock`이 적은 판과 같습니다. "모듈"은 다른 파일이 불러 쓰는 파일이라 혼자 돌리면 아무것도 찍지 않습니다(종료 코드 0). 모듈은 아래 "확인한 방법과 결과"의 도우미 비교와, 그것을 쓰는 파일로 확인했습니다. 교안 쪽수는 `navi2`(보충판, 105쪽)와 `navi3`(개정증보판, 148쪽)의 차시 표지 쪽으로 나눈 것입니다.

**21차시: 차동 구동, 옆으로 못 가는 로봇 (2026-12-09 오전, 교안 `navi2` 5~44쪽, `navi3` 5~40쪽, 원고 들어가며, 14.1절)**

- `motion_tools.py`: 바퀴 반지름 `WHEEL_RADIUS`(0.05m), 두 바퀴 사이 거리 `WHEEL_BASE`(0.26m), `wrap_angle`, `velocity_from_wheels`, `wheels_from_velocity`, 원호를 따라 정확히 옮기는 `unicycle_step`. (모듈)
- `b01_wheel_speeds.py`: 바퀴 각속도 다섯 쌍을 몸의 속도로 바꿉니다. (4, 8)rad/s는 v 0.30m/s, ω 0.769rad/s, 회전 반지름 0.390m입니다. 거꾸로 v 0.3, ω 0.5는 왼쪽 4.70, 오른쪽 7.30rad/s입니다. (RENV)
- `drive_scene.py`: 방 장면 `ROOM_XML`, `LIDAR_HEIGHT`(0.3m), `LIDAR_MAX_RANGE`(6m), `make_scene`, `robot_pose`, `lidar_points`(기본 120방향). (모듈)
- `b02_mujoco_check.py`: MuJoCo 로봇에 (v, ω) 명령 셋을 주고 몸의 속도를 잽니다. 명령 (0.3, 0.5)에 몸은 v 0.304, ω 0.491로 움직이고, 옆 속도는 가장 클 때 0.0099m/s입니다. (RENV)
- `b03_sideways.py`: 바로 왼쪽 0.5m로 가는 두 방법(돌고 가고 돌기, 평행 주차)이 모두 x 0.000, y 0.500, θ 0.0도에서 끝납니다. 그림 `sideways.png`. (RENV)
- `lab21a_wheel_pairs.py`: 직접 실행 2의 답. 바퀴 쌍 (5, 7), (-6, -6), (6, 0)의 몸 속도와 회전 반지름입니다. 견주려고 원래 쌍 (0, 6)을 함께 찍어 네 줄이고, (5, 7)의 회전 반지름은 0.780m입니다. (RENV)
- `lab21b_mujoco_cmd.py`: 직접 실행 3의 답. 명령 (0.2, -0.8)에 몸은 v 0.205, ω -0.786으로 움직이고, 옆 속도는 가장 클 때 0.0247m/s입니다. (RENV)
- `lab21c_sideways.py`: 직접 실행 4의 답. 마지막 돌기를 빼면 θ가 90.0도로 남습니다. 오른쪽 0.5m는 오른쪽으로 돌고 가고 왼쪽으로 돌아 y -0.500에서 끝납니다. (RENV)

**22차시: 점으로 가기, 순수 추종과 스탠리 (2026-12-09 오전, 교안 `navi2` 45~75쪽, `navi3` 41~70쪽, 원고 14.2, 14.3절)**

- `b04_go_to_goal.py`: 목표 셋 (2.0, 0.5), (-1.0, 1.0), (0.3, -1.2)에 세 방법(`"just go"`, `"slow by heading"`, `"turn first"`)으로 갑니다. 둘째 목표까지 달린 거리는 2.07, 1.55, 1.37m입니다. 그림 `go_to_goal.png`. (RENV)
- `tracking_tools.py`: `resample_path`(간격 0.05m), `nearest_index`, `pure_pursuit`, `stanley`(k 2.0), `follow_path`(바퀴가 명령을 1차 지연 0.15초로 늦게 따름, 제어 주기 0.1초, 한계 60초), `cross_track_errors`. (모듈)
- `trial_path.py`: 시험 경로 `TRIAL_PATH`. 곧은길, 직각 모퉁이, 물결이 이어집니다. (모듈)
- `b05_pure_pursuit.py`: 앞을 보는 거리 0.15, 0.30, 0.60, 1.20m와 스탠리(k=2)로 시험 경로를 달립니다. 옆 오차의 최댓값은 0.081, 0.061, 0.155, 0.500m와 0.199m입니다. 그림 `pure_pursuit.png`. (RENV)
- `lab22a_behind_goal.py`: 직접 실행 1의 답. 거의 등 뒤의 목표 (-1.0, -0.2)에 세 방법으로 갑니다. 5.7초에 2.12m, 4.8초에 1.14m, 5.5초에 0.97m입니다. (RENV)
- `lab22b_fast_pursuit.py`: 직접 실행 2의 답. v 0.8m/s로 두 배 빠르게 달리면 앞을 보는 거리 0.3, 0.6, 1.2m에서 옆 오차의 최댓값이 0.196, 0.119, 0.458m입니다. (RENV)
- `lab22c_stanley_k.py`: 직접 실행 3의 답. 스탠리의 k를 0.5, 2, 5로 바꿉니다. k 0.5는 한계인 60.0초를 다 쓰고 옆 오차가 12.960m까지 커집니다. k 2와 5는 27.3초와 27.5초에 끝나고 최댓값이 0.199m입니다. (RENV)

**23차시: 비용 지도와 동적 창 방식(DWA) (2026-12-09 오전, 교안 `navi2` 76~105쪽, `navi3` 71~98쪽, 원고 14.4, 14.5절)**

- `map_tools.py`: `RESOLUTION`(0.05m), `MAP_ORIGIN`, `MAP_SIZE`(212 × 172칸), `LETHAL_OBSTACLE`(254), `INSCRIBED_INFLATED_OBSTACLE`(253), `build_occupancy_grid`, `build_costmap`(로봇 반지름 0.2m, 부풀림 반지름 0.55m, 감쇠 10), `to_cell`, `to_point`, `a_star`(비용 무게 3), `dist_to_obstacle`. (모듈)
- `b07_costmap.py`: 212 × 172칸 지도에서 치명 7116칸, 내접 6532칸, 부풀림 7925칸, 빈칸 14891칸입니다. 벽 칸에서 0.0~0.6m 떨어진 칸의 비용은 [254, 253, 253, 92, 34, 12, 0]입니다. 그림 `costmap.png`. (RENV)
- `b08_astar_cost.py`: 비용 무게 0과 3으로 두 목표까지 A* 경로를 찾습니다. 목표 (8.0, 6.5)에서 길이가 9.89m에서 10.45m로 늘고, 장애물까지의 최소 거리가 0.18m에서 0.51m로 늘어납니다. 그림 `astar_cost.png`. (RENV)
- `dynamic_window.py`: 한계 `V_MAX`, `V_MIN`, `OMEGA_MAX`, `V_ACCEL`, `OMEGA_ACCEL`, 주기 `PERIOD`, 내다보는 시간 `HORIZON`, 굴리는 간격 `ROLLOUT_DT`, `BODY_RADIUS`, 점수의 무게 `WEIGHTS`, `rollout_candidates`, `dwa`. (모듈)
- `b09_dwa_fan.py`: 창 안의 후보 105개 가운데 56개를 버리고 v 0.400m/s, ω -0.300rad/s를 고릅니다. 그림 `dwa_fan.png`. (RENV)
- `b10_dwa_vs_pp.py`: 지도에 없는 상자와 길을 건너는 사람이 있는 곧은 경로를 11번씩 달립니다. 순수 추종만 쓰면 11번 모두 부딪히고, DWA는 1번 부딪힙니다. 그림 `dwa_vs_pp.png`. (RENV)
- `lab23a_decay.py`: 직접 실행 1의 답. 감쇠(`cost_scaling_factor`) 5, 10, 20에서 벽에서 0.3m 떨어진 칸의 비용이 152, 92, 34입니다. (RENV)
- `lab23b_cost_weight.py`: 직접 실행 2의 답. 목표 (8.0, 6.5)에서 비용 무게 0, 1, 3, 10의 경로입니다. 길이 9.89, 10.01, 10.45, 10.47m, 최소 여유 0.18, 0.33, 0.51, 0.53m이고, y=4를 지나는 x는 2.63, 2.58, 7.58, 7.58m입니다. (RENV)
- `lab23c_dwa_pillar.py`: 직접 실행 3의 답. 기둥을 y -0.05로 옮기면 ω +0.300(왼쪽)을 고릅니다. 지금 속도가 0.2이면 버리는 후보가 없고 v 0.300, ω -0.171을 고릅니다. (RENV)

**24차시: 위치 추정과 합치기, 막혔을 때, Nav2 (수업 기록 없음, 교안 `navi3` 99~126쪽, 원고 14.6~14.8절)**

- `wheel_robot.py`: 8장의 EKF 부품입니다. `wrap_angle`, `move`, `motion_jacobian`, `motion_noise`, `observe_landmark`, `landmark_jacobian`, `ekf_predict`, `ekf_update`, `LANDMARK_R`. (모듈)
- `b11_follow_estimate.py`: 순수 추종에 세 가지 위치 추정(localization)을 물려 시험 경로를 달립니다. 끝점에서 빗나간 거리는 참 포즈 0.050m, 오도메트리(odometry)만 1.039m, EKF 0.074m입니다. 그림 `follow_estimate.png`. (RENV)
- `checker_tools.py`: 도착 판정 `is_goal_reached`(0.25m 안)와 진척 감시 `ProgressChecker`(10초 동안 0.5m를 못 벗어나면 막힌 것으로 봄). (모듈)
- `b12_progress.py`: 0.1m/s로 3초를 간 뒤 0.01m/s로 꼼지락거리는 로봇을 10.1초에 막힌 것으로 판정합니다(위치 x 0.37m). 목표에서 0.2m 떨어진 곳은 도착이고 0.3m 떨어진 곳은 아직입니다. (RENV)
- `lab24a_odom_bias.py`: 직접 실행 1, 2의 답. 오도메트리의 치우침을 0.001에서 0.003으로 키우면 끝점에서 빗나간 거리가 1.039m에서 2.697m가 됩니다. 표지 넷을 쓰는 EKF는 0.074m와 0.061m이고, 앞의 표지 둘만 쓰면 0.400m입니다. (RENV)
- `lab24b_progress_radius.py`: 직접 실행 3의 답. 진척 감시의 반지름 0.5, 0.3, 0.2m에서 막힌 것으로 판정하는 시각이 10.1, 13.1, 12.1초입니다. (RENV)

**25차시: 실습: 방 안의 네 목적지 돌기 (수업 기록 없음, 교안 `navi3` 127~148쪽, 원고 14.9, 14.10절)**

- `nav_lab.py`: `CONTROL_PERIOD`(0.1초), `BODY_RADIUS`(0.18m), `person_position`, `cell_indices`, 라이다가 본 칸을 쌓는 `ObstacleLayer`, `is_path_blocked`, `drive`, `in_collision`, 목적지 하나까지 가는 `navigate_to_goal`. (모듈)
- `b13_scene_render.py`: 방과 로봇을 렌더합니다. 그림 `nav_scene.png`(640 × 480). (RENV)
- `b14_navigate.py`: 목적지 A (8.5, 1.8), B (8.5, 6.8), C (1.2, 6.5), D (1.5, 1.5)를 차례로 찾아갑니다. 네 곳 모두 도착하고 14.9, 31.4, 16.4, 12.6초가 걸립니다(합계 75.3초). 최소 여유는 0.40, 0.12, 0.30, 0.14m이고 복구 0번, 부딪힘 0번입니다. 그림 `nav_run.png`. (RENV)
- `b15_blocked.py`: 지도에 없는 상자로 왼쪽 문까지 막아 목적지 B로 가는 길이 없는 경우입니다. 경로 계획이 11.1초에 실패하고, 복구를 세 번 한 뒤 21.8초에 포기합니다. (6.84, 2.15)에서 멈추고 부딪힘은 0번입니다. (RENV)
- `lab25a_margin_weight.py`: 직접 실행 2의 답. DWA의 여유 무게를 0.6에서 1.5로 키우고 네 목적지를 다시 돕니다. 합계는 75.3초에서 75.4초가 되고, 최소 여유는 A 0.40m에서 0.43m, C 0.30m에서 0.26m, D 0.14m에서 0.15m가 됩니다. B는 0.12m 그대로입니다. (RENV)
- `lab25b_max_recovery.py`: 직접 실행 3의 답. `max_recoveries`가 3이면 21.8초에 (6.84, 2.15)에서, 1이면 14.7초에 (6.49, 2.40)에서 포기합니다. (RENV)

**`extra/`: 개정 판과 교안 그림 (원본 폴더 `추가/`)**

- 개정 판 9개(`b03_sideways.py`, `b04_go_to_goal.py`, `b05_pure_pursuit.py`, `b07_costmap.py`, `b08_astar_cost.py`, `b09_dwa_fan.py`, `b10_dwa_vs_pp.py`, `b11_follow_estimate.py`, `b14_navigate.py`): 원본은 본편에서 한글 글꼴 줄만 운영 체제에 따라 고르게 바꾼 판입니다. 영문판의 그림에는 한글이 없어서 글꼴 줄을 뺐습니다. 그래서 머리 부분(원본 표시, 주석 두 줄, `sys.path`에 장 폴더를 넣는 줄)을 빼면 본편과 같은 코드입니다. 출력은 본편과 한 글자도 다르지 않고 그림은 바이트까지 같습니다. (RENV)
- `make_figures.py`: 5일차 교안의 새 그림 세 장을 다시 계산해 그립니다. `wheel_pairs.png`(21차시: `b01`의 바퀴 다섯 쌍을 2초씩 유지한 길), `progress.png`(24차시: `b12`의 로봇과 진척 감시), `blocked.png`(25차시: `b15`의 길이 모두 막힌 판)입니다. 바퀴 쌍 2번 (4, 8)은 2초 뒤 (0.390, 0.377)에서 88.1도를 봅니다. (RENV)

## 실행 방법

폴더 안에서 실행합니다. 예제가 같은 폴더의 도우미 모듈을 불러 쓰기 때문입니다. 그림을 저장하는 파일은 현재 폴더에 png를 씁니다. `extra/`의 파일도 원본의 안내처럼 장 폴더에서 실행합니다. `make_figures.py`만 현재 폴더와 상관없이 장 폴더(`extra/`의 위 폴더)에 그림을 씁니다.

```
cd 14-navigation
python b05_pure_pursuit.py
python b14_navigate.py
python extra\b09_dwa_fan.py
python extra\make_figures.py
```

- 필요한 패키지는 numpy, scipy, matplotlib, mujoco입니다. 본편에서 MuJoCo 없이 도는 것은 16개입니다. `b01`, `b12`, `lab21a`, `lab21c`, `lab22a`, `lab22b`, `lab22c`, `lab23c`, `lab24a`, `lab24b`는 numpy만 쓰고, `b03`, `b04`, `b05`, `b09`, `b10`, `b11`은 matplotlib도 씁니다. 나머지 11개는 `drive_scene`을 거쳐 MuJoCo를 씁니다. `extra/`의 파일은 본편의 같은 이름 파일과 같습니다. scipy는 `map_tools`를 불러 쓰는 파일(`b07`, `b08`, `b14`, `b15`, `lab23a`, `lab23b`, `lab25a`, `lab25b`, `make_figures`)에만 필요합니다.
- 이 PC에서는 RENV의 파이썬으로 `PYTHONIOENCODING=utf-8`, `PYTHONDONTWRITEBYTECODE=1`, `MPLBACKEND=Agg`를 주고 돌렸습니다. 파일 하나에 0.2~13.8초가 걸렸고(`lab25a` 13.8초, `b14` 10.3초, `lab25b` 6.6초), 46개를 모두 돌리는 데 103초가 걸렸습니다.
- 이 폴더에서 `uv run`을 쓰지 마세요. 이 폴더는 자습 저장소 안에 있어서, uv는 저장소 맨 위의 `pyproject.toml`을 찾아 큰 환경(PyTorch 등)을 만듭니다. 위 패키지가 있는 파이썬으로 직접 실행하세요. 독스트링과 주석의 `uv run python <파일>` 줄은 원본의 안내를 옮긴 것이고, 로봇 과정 저장소의 장 폴더에서 쓰는 방법입니다.

## 이름과 출력에서 바꾼 것

- PEP 8을 따릅니다. 모듈, 함수, 변수는 `lower_snake_case`, 클래스는 `ProgressChecker`, `ObstacleLayer`, 모듈의 고정값은 대문자 상수(`WHEEL_RADIUS`, `ROOM_XML`, `TRIAL_PATH`, `RESOLUTION`, `V_MAX`, `HORIZON`, `WEIGHTS`, `CONTROL_PERIOD`, `LANDMARKS`, `DOOR_BLOCKER` 등)입니다.
- `../glossary.md`에 같은 한국어 이름과 뜻이 있으면 그 영어 이름을 썼습니다(8장의 `wheel_robot` 이름들, 11장의 `ROOM_XML`, `LIDAR_HEIGHT`, `RESOLUTION`, `MAP_ORIGIN`, `MAP_SIZE` 등). 새 이름과, 같은 한국어 이름을 이 장에서 다르게 옮긴 까닭은 `../glossary.md`의 "14장" 절에 있습니다.
- Nav2에 같은 것의 이름이 있으면 그 이름을 썼습니다. `치명`, `내접` → `LETHAL_OBSTACLE`, `INSCRIBED_INFLATED_OBSTACLE`, `로봇_반지름`, `부풀림_반지름`, `감쇠` → `robot_radius`, `inflation_radius`, `cost_scaling_factor`, `거리_허용` → `xy_goal_tolerance`, 진척 감시의 `반지름`, `허용_초` → `required_movement_radius`, `movement_time_allowance`입니다.
- 그리스 글자 이름은 7장, 8장처럼 풀어 썼습니다(`θ` → `theta`, `ω` → `omega`, `최고_ω` → `OMEGA_MAX`, `새_θ` → `new_theta`). 출력 문구와 독스트링 속의 θ, ω는 그대로입니다. 그래서 `dwa()`가 돌려주는 사전의 키 `"ω"`도 `"omega"`입니다.
- 사전의 키와 견주는 데 쓰는 글도 영어입니다. `dwa()`의 결과는 `"v"`, `"omega"`, `"blocked"`, `"trajectories"`, `"feasible"`, `"best"`, `WEIGHTS`의 키는 `"goal"`, `"clearance"`, `"speed"`, `navigate_to_goal()`의 기록은 `"trajectory"`, `"paths"`, `"min_clearance"`, `"replans"`, `"recoveries"`, `"collisions"`, `"events"`, `"elapsed"`, `"reached"`입니다. 방법 이름(`"just go"`, `"slow by heading"`, `"turn first"`, `"pure pursuit only"`), 위치 추정의 출처(`"true pose"`, `"odometry only"`, `"EKF"`), 사건 이름(`"path planning"`, `"no path -> recovery"`, `"no progress -> recovery"`, `"gave up"`)은 쓰는 곳과 견주는 곳을 함께 바꾸었습니다. 목적지 이름 가, 나, 다, 라는 A, B, C, D입니다.
- MJCF: `ROOM_XML`의 이름은 8장 `wheel_scene`과 같게 옮겼습니다. 몸체 `로봇`, `왼바퀴`, `오른바퀴`는 `robot`, `left_wheel`, `right_wheel`, 관절과 액추에이터 `왼쪽`, `오른쪽`은 `left`, `right`, 모양 `상자`는 `box`, mocap 몸체 `사람`은 `person`입니다. 이름으로 찾는 코드(`nav_lab`의 `in_collision`, `drive_scene`)도 함께 바꾸었고, 도우미 비교에서 모델의 모양 배열과 시뮬레이션 결과가 원본과 같았습니다.
- 출력 문구: 숫자와 단위 사이를 한 칸 띄웠습니다(`0.390m` → `0.390 m`, `25.7초` → `25.7 s`, `0.0도` → `0.0 deg`). `→`는 `->`, `저장:`은 `Saved:`, `예`, `아니요`는 `yes`, `no`입니다. `N번`은 머리글이 뜻을 말해 주는 표에서는 숫자만 남겼습니다(`b14`). 출력의 숫자를 원본과 순서대로 비교할 수 있게 영어 문구에서도 숫자의 순서를 원본과 같게 했습니다.
- 출력 칸 폭: 영어 이름이 길어진 다섯 파일에서 이름 칸만 넓혔습니다. `b04`와 `lab22a`는 9 → 15, `b10`은 6 → 17, `b11`은 6 → 13, `lab24a`는 24 → 35(글자 수)입니다. `extra/`의 `b04`, `b10`, `b11`도 같습니다. 숫자 칸의 형식(`.3f`, `5.1f` 등)은 그대로입니다. `b11`의 이어지는 줄 머리의 빈칸은 넓힌 칸에 맞춰 다시 넣었습니다.
- 한글 글꼴 줄: 본편의 그림 예제 9개(`b03`, `b04`, `b05`, `b07`, `b08`, `b09`, `b10`, `b11`, `b14`)에서 `plt.rcParams["font.family"] = "AppleGothic"`을 뺐습니다. `axes.unicode_minus = False`는 눈금 모양을 같게 하려고 남겼습니다. 그래서 영문판은 글꼴 경고 없이 돌고, 그림의 글자는 matplotlib 기본 글꼴(DejaVu Sans)입니다. `extra/`의 10개에서는 `import platform`과 운영 체제별 글꼴을 고르는 두 줄을 빼고, `import platform` 자리에 글꼴 줄을 뺐다는 주석을 넣었습니다.
- `extra/`의 실행 안내: 원본의 주석과 독스트링은 폴더를 `개정`이라고 적습니다(`uv run python 개정\b03_sideways.py`). 커밋된 폴더 이름은 `추가`입니다. 영문판은 영어 폴더 이름으로 `extra\b03_sideways.py`라고 적었습니다.
- 주석과 독스트링의 `×`는 `x`로 썼습니다(ruff의 RUF002, RUF003이 라틴 문자 x와 헷갈린다고 알리는 글자). 코드에 남은 ASCII 밖 글자는 ω, θ, π, ∂, ≈, ²입니다.
- `from` 줄의 순서: 영어 모듈 이름의 알파벳 순서로 다시 정렬했습니다(예: `b02`에서 `drive_scene`이 `motion_tools`보다 먼저). 모듈을 불러올 때 하는 일은 상수 정의, 장면 글 만들기, 시험 경로 계산뿐이라 순서가 결과를 바꾸지 않고, 출력이 원본과 같았습니다.
- 줄 번호: 영문판은 맨 위에 원본 표시 줄이 하나 더 있고, 그 아래는 원본과 줄마다 맞습니다(영문판 n+1행이 원본 n행). 글꼴 줄을 뺀 본편 9개는 글꼴 줄 아래부터 원본과 줄 번호가 같습니다. `extra/`의 10개는 글꼴 두 줄을 뺀 자리 아래부터 영문판이 한 줄 앞섭니다(영문판 n-1행이 원본 n행).
- 용어 기준(`../../hbkb/terms.md`)과 다른 곳: `바퀴_간격`은 8장과 같은 `WHEEL_BASE`입니다(용어 기준의 낱말은 wheel separation). 원고와 코드의 부풀림은 용어 기준에서 부풀리기(inflation)입니다. 자세한 것은 `glossary-additions.md`의 "용어 기준과 견준 것"에 있습니다.

## 원본 그대로 옮긴 것

동작에 영향이 없는 아래 것들은 원본과 줄을 맞추려고 고치지 않았습니다.

- 쓰지 않는 import 7곳(ruff F401): `b05`, `b15`, `lab25a`, `extra/b05`의 `import numpy as np`, `lab21b`의 `velocity_from_wheels`, `nav_lab`의 `make_scene`과 `build_occupancy_grid`.
- 람다를 이름에 넣는 6곳(E731: `b05`, `b11`, `lab22b`, `lab24a`, `extra/b05`, `extra/b11`)과, 그 람다가 반복 변수 `lookahead`를 쓰는 2곳(B023: `b05`, `extra/b05`).
- `zip()`에 `strict=`가 없는 7곳(B905: `b04`, `b09`, `b14`와 `extra/`의 같은 세 파일, `make_figures`).
- 88자를 넘는 `from` 줄 9곳(I001: `tracking_tools`, `b07`, `b08`, `b11`, `lab24a`, `nav_lab`, `extra/`의 `b07`, `b08`, `b11`). 정렬 도구는 괄호로 여러 줄에 나누라고 하지만 한 줄로 두었습니다.
- `extra/make_figures.py`: `sys.path`를 고친 뒤에 오는 import 8줄(E402), `import matplotlib` 바로 아래의 `matplotlib.use("Agg")`(I001), 세미콜론으로 이은 한 줄(E702), `dict()` 호출 한 곳(C408).
- `wheel_robot.py`의 행렬 기호 이름 `F`, `V`, `M`, `H`, `S`, `K`, `P`, `R`과 `b11`, `lab24a`, `extra/b11`의 `P`(N806, N803)는 8장과 교재의 식에 맞춘 이름입니다.
- `b10_dwa_vs_pp.py`의 순수 추종 줄은 걸린 시간을 "17.1 to 17.1 s"로 찍습니다. 11번의 가장 짧은 시간과 가장 긴 시간이 같아서이고, 원본도 "17.1~17.1초"입니다.

## 확인한 방법과 결과

1. 실행: 수업 판 46개는 2026-12-14에, 영문판 46개는 2026-12-15에 폴더 전체를 새 스크래치 폴더에 복사해서 그 폴더에서 RENV로 돌렸습니다(`extra/`의 파일은 `python extra/<파일>`). 92번 모두 종료 코드 0이었습니다. 영문판은 46개 모두 표준 오류가 비어 있었습니다. 수업 판은 본편의 그림 예제 9개에서 글꼴 경고가 나왔습니다(이 PC에 `AppleGothic`이 없음).
2. 숫자 비교: 화면 출력에서 숫자와 `True`, `False`, `None`, `nan`을 순서대로 뽑아 원본과 견주었습니다. 46개 모두 같았습니다. 출력이 있는 37개의 숫자는 651개이고 줄 수도 같습니다.
3. 코드 모양 비교: 46쌍을 토큰으로 나누어 견주었습니다. 토큰 19,577개가 하나씩 맞물렸고, 이름과 문자열, 주석을 빼면 숫자, 연산자, 키워드, 줄 구조, f-string의 형식이 같았습니다. 다른 곳은 위 "출력 칸 폭"의 다섯 가지뿐이었습니다. 줄마다 빈 줄, 주석 줄, 코드 줄의 배치도 46쌍 모두 맞았습니다(위 "줄 번호"의 규칙대로). 실행으로 지나가지 않는 줄도 이것으로 확인했습니다. 영문판의 둘째 줄부터는 한글이 없습니다. 이 비교에서 이름 480개 가운데 바뀐 251개의 대응과 바뀐 문자열 175쌍을 뽑아 모두 눈으로 읽었습니다.
4. 문자열만 바꾼 판: 원본의 이름과 import를 그대로 두고 문자열만 영문판의 것으로 바꾼 46개를 만들어 돌렸습니다. 출력 46개가 영문판의 출력과 바이트까지 같았고, 그림을 그리는 20개의 그림 22장도 영문판의 그림과 바이트까지 같았습니다. 그림의 차이가 글자에서만 온다는 것을 이것으로 확인했습니다.
5. 도우미 비교: 원본 모듈 9개와 영문판 모듈 9개를 한 파이썬에 함께 불러 같은 인자로 부르고, 돌려준 값의 모양, 자료형, 값이 모두 같은지 보았습니다. 54개 항목이 같았습니다(`outputs/_helpers_check.txt`). 모델의 모양 배열, 라이다 점, 경로 추종 달리기(키워드 인자 전부), 비용 지도와 A*(길이 없는 경우 포함), `dwa`의 네 경우(기둥이 앞에 있음, 장애물 점 없음, 장애물이 3m 밖, 모두 막힘), EKF, 진척 감시, `navigate_to_goal`의 기록과 키의 순서가 들어 있습니다.
6. 46개 모두 `python -m py_compile`을 통과했습니다(스크래치 사본에서).
7. ruff 0.16.6으로 저장소의 규칙(`E, F, I, B, UP, N, RUF, SIM, PERF`)을 적용했습니다. 스크래치 사본을 프로젝트 뿌리로 두고 돌리면 영문판 438개, 원본 648개입니다. 남은 것은 원본 모양에서 나온 것이라 고치지 않았습니다.
   - E501(한 줄 88자 초과) 378개(원본 181개): 교재 코드는 한 줄을 길게 쓰고, 영어 주석과 문구가 더 깁니다.
   - N806 15개, N803 3개: 모두 행렬 기호 이름입니다. 원본은 한글 이름까지 더해 N806 195개, N803 167개, N802 57개, N801 2개였습니다.
   - I001 10개, E402 8개, F401 7개, B905 7개, E731 6개, B023 2개, E702 1개, C408 1개: 위 "원본 그대로 옮긴 것"의 자리입니다. 원본도 I001이 9개인 것만 다르고 나머지 수가 같습니다.
   - 원본의 RUF002 4개와 RUF003 1개(`×`)는 영문판에 없습니다.
   - 이 폴더 안에서 그대로 돌리면 I001이 36개로 늘어납니다. 이 폴더는 저장소의 `src` 뿌리 밖에 있어서, ruff가 같은 폴더의 모듈을 바깥 패키지로 봅니다.
8. 그림: 22장 모두 원본 그림과 크기가 같았습니다. `nav_scene.png`는 원본과 바이트까지 같습니다(글자가 없는 렌더 그림). 본편의 나머지 9장은 0.53~8.70%의 화소가 달랐습니다. `dwa_fan.png`(8.70%)는 그래프 칸 밖의 범례가 영어로 넓어져 그래프 칸이 작아진 그림입니다. 원본 그림은 이 PC에 `AppleGothic`이 없어 한글이 빈 네모로 나옵니다. `extra/`의 개정 판 9장은 한글이 제대로 그려진 원본 그림(맑은 고딕)과 3.51~8.80%가 달랐고, `make_figures`의 3장은 6.50%(`wheel_pairs.png`), 7.60%(`progress.png`), 16.37%(`blocked.png`)가 달랐습니다. `blocked.png`도 범례가 그래프 칸 밖에 있는 그림입니다. 영문판 그림 13장을 시트 넉 장으로 모아 눈으로 보았고, 잘린 영어 글자는 없었습니다. `progress.png`의 범례가 세로선 위에 놓이는 것과 `wheel_pairs.png`의 "start (facing right)"가 3번 곡선과 겹치는 것은 원본 그림에서도 같습니다.
9. 강의실 서버와 원고(`outputs/_reference_check.txt`): 교재의 예제 14개를 세 가지와 견주었습니다.
   - 실험실 사본에 있는 강의실 서버의 출력(파이썬 3.12.14, NumPy 2.5.4, SciPy 1.18.1, MuJoCo 3.17.0): 13개는 이 PC에서 수업 판을 돌린 출력과 글자까지 같고, 영문판의 숫자와도 같습니다. `b14_navigate.py`만 숫자 33개 가운데 7개가 다릅니다(아래 표).
   - 원고(`manuscript-vol3/chapters/14-navigation.md`)의 출력 14개: 12개는 이 PC의 수업 판 출력과 글자까지 같습니다. `b14_navigate.py`는 숫자 7개가, `b15_blocked.py`는 멈춘 곳의 좌표 2개가 다릅니다. 교안 `navi3` 133쪽과 146쪽은 원고의 숫자를 적었습니다("숫자는 책 값").
   - 다른 곳은 모두 MuJoCo로 방 안을 달리는 실습의 숫자입니다. 같은 수업 판 코드가 환경에 따라 조금 다른 숫자를 냅니다.

   | `b14_navigate.py` | 이 PC (MuJoCo 4.0.1) | 강의실 서버 (MuJoCo 3.17.0) | 원고와 교안 |
   |---|---|---|---|
   | A (8.5, 1.8) 시간, 거리, 최소 여유 | 14.9초, 7.06m, 0.40m | 14.9초, 7.06m, 0.40m | 15.0초, 7.07m, 0.40m |
   | B (8.5, 6.8) | 31.4초, 14.39m, 0.12m | 31.6초, 14.40m, 0.12m | 31.5초, 14.42m, 0.12m |
   | C (1.2, 6.5) | 16.4초, 7.04m, 0.30m | 16.4초, 7.05m, 0.29m | 16.4초, 7.05m, 0.29m |
   | D (1.5, 1.5) | 12.6초, 5.62m, 0.14m | 12.5초, 5.62m, 0.15m | 12.6초, 5.62m, 0.14m |
   | 합계 | 75.3초 | 75.4초 | 75.5초 |
   | `b15_blocked.py`의 멈춘 곳 | (6.84, 2.15) | (6.84, 2.15) | (6.83, 2.14) |

10. 첫 줄의 주소: 교재 저장소 주소 23개를 풀어 사본의 파일과 맞추었고(22개는 수업 판과 같은 파일, `동적창.py`는 주석 두 곳이 다름), 나머지 23개의 경로가 수업 폴더에 있는 것을 확인했습니다.

| 파일 | 확인 | 숫자 일치 | 출력 |
|---|---|---|---|
| `motion_tools.py` | 모듈 | 도우미 비교 6항목 같음 | 출력 없음 |
| `b01_wheel_speeds.py` | RENV, 강의실 | 예 (28개) | `outputs/b01_wheel_speeds.txt` |
| `drive_scene.py` | 모듈 | 도우미 비교 7항목 같음 | 출력 없음 |
| `b02_mujoco_check.py` | RENV, 강의실 | 예 (21개) | `outputs/b02_mujoco_check.txt` |
| `b03_sideways.py` | RENV, 강의실 | 예 (6개) | `outputs/b03_sideways.txt`, `outputs/sideways.png` (1.49% 다름) |
| `lab21a_wheel_pairs.py` | RENV | 예 (19개) | `outputs/lab21a_wheel_pairs.txt` |
| `lab21b_mujoco_cmd.py` | RENV | 예 (14개) | `outputs/lab21b_mujoco_cmd.txt` |
| `lab21c_sideways.py` | RENV | 예 (7개) | `outputs/lab21c_sideways.txt` |
| `b04_go_to_goal.py` | RENV, 강의실 | 예 (18개) | `outputs/b04_go_to_goal.txt`, `outputs/go_to_goal.png` (1.17% 다름) |
| `tracking_tools.py` | 모듈 | 도우미 비교 7항목 같음 | 출력 없음 |
| `trial_path.py` | 모듈 | 도우미 비교 1항목 같음 | 출력 없음 |
| `b05_pure_pursuit.py` | RENV, 강의실 | 예 (20개) | `outputs/b05_pure_pursuit.txt`, `outputs/pure_pursuit.png` (0.53% 다름) |
| `lab22a_behind_goal.py` | RENV | 예 (6개) | `outputs/lab22a_behind_goal.txt` |
| `lab22b_fast_pursuit.py` | RENV | 예 (30개) | `outputs/lab22b_fast_pursuit.txt` |
| `lab22c_stanley_k.py` | RENV | 예 (12개) | `outputs/lab22c_stanley_k.txt` |
| `map_tools.py` | 모듈 | 도우미 비교 9항목 같음 | 출력 없음 |
| `b07_costmap.py` | RENV, 강의실 | 예 (26개) | `outputs/b07_costmap.txt`, `outputs/costmap.png` (1.50% 다름) |
| `b08_astar_cost.py` | RENV, 강의실 | 예 (24개) | `outputs/b08_astar_cost.txt`, `outputs/astar_cost.png` (0.75% 다름) |
| `dynamic_window.py` | 모듈 | 도우미 비교 6항목 같음 | 출력 없음 |
| `b09_dwa_fan.py` | RENV, 강의실 | 예 (4개) | `outputs/b09_dwa_fan.txt`, `outputs/dwa_fan.png` (8.70% 다름) |
| `b10_dwa_vs_pp.py` | RENV, 강의실 | 예 (12개) | `outputs/b10_dwa_vs_pp.txt`, `outputs/dwa_vs_pp.png` (1.18% 다름) |
| `lab23a_decay.py` | RENV | 예 (31개) | `outputs/lab23a_decay.txt` |
| `lab23b_cost_weight.py` | RENV | 예 (24개) | `outputs/lab23b_cost_weight.txt` |
| `lab23c_dwa_pillar.py` | RENV | 예 (18개) | `outputs/lab23c_dwa_pillar.txt` |
| `wheel_robot.py` | 모듈 | 도우미 비교 5항목 같음 | 출력 없음 |
| `b11_follow_estimate.py` | RENV, 강의실 | 예 (14개) | `outputs/b11_follow_estimate.txt`, `outputs/follow_estimate.png` (1.64% 다름) |
| `checker_tools.py` | 모듈 | 도우미 비교 3항목 같음 | 출력 없음 |
| `b12_progress.py` | RENV, 강의실 | 예 (12개) | `outputs/b12_progress.txt` |
| `lab24a_odom_bias.py` | RENV | 예 (10개) | `outputs/lab24a_odom_bias.txt` |
| `lab24b_progress_radius.py` | RENV | 예 (15개) | `outputs/lab24b_progress_radius.txt` |
| `nav_lab.py` | 모듈 | 도우미 비교 10항목 같음 | 출력 없음 |
| `b13_scene_render.py` | RENV, 강의실 | 예 (숫자 없는 한 줄) | `outputs/b13_scene_render.txt`, `outputs/nav_scene.png` (원본 그림과 같음, 0.00%) |
| `b14_navigate.py` | RENV | 예 (33개). 강의실 출력과는 7개가 다름 | `outputs/b14_navigate.txt`, `outputs/nav_run.png` (0.56% 다름) |
| `b15_blocked.py` | RENV, 강의실 | 예 (15개) | `outputs/b15_blocked.txt` |
| `lab25a_margin_weight.py` | RENV | 예 (28개) | `outputs/lab25a_margin_weight.txt` |
| `lab25b_max_recovery.py` | RENV | 예 (10개) | `outputs/lab25b_max_recovery.txt` |
| `extra/b03_sideways.py` | RENV | 예 (6개) | `outputs/extra/b03_sideways.txt`. 그림은 `outputs/sideways.png`와 같음 (원본 그림과 3.51% 다름) |
| `extra/b04_go_to_goal.py` | RENV | 예 (18개) | `outputs/extra/b04_go_to_goal.txt`. 그림은 `outputs/go_to_goal.png`와 같음 (3.53% 다름) |
| `extra/b05_pure_pursuit.py` | RENV | 예 (20개) | `outputs/extra/b05_pure_pursuit.txt`. 그림은 `outputs/pure_pursuit.png`와 같음 (4.67% 다름) |
| `extra/b07_costmap.py` | RENV | 예 (26개) | `outputs/extra/b07_costmap.txt`. 그림은 `outputs/costmap.png`와 같음 (8.80% 다름) |
| `extra/b08_astar_cost.py` | RENV | 예 (24개) | `outputs/extra/b08_astar_cost.txt`. 그림은 `outputs/astar_cost.png`와 같음 (6.83% 다름) |
| `extra/b09_dwa_fan.py` | RENV | 예 (4개) | `outputs/extra/b09_dwa_fan.txt`. 그림은 `outputs/dwa_fan.png`와 같음 (8.73% 다름) |
| `extra/b10_dwa_vs_pp.py` | RENV | 예 (12개) | `outputs/extra/b10_dwa_vs_pp.txt`. 그림은 `outputs/dwa_vs_pp.png`와 같음 (4.06% 다름) |
| `extra/b11_follow_estimate.py` | RENV | 예 (14개) | `outputs/extra/b11_follow_estimate.txt`. 그림은 `outputs/follow_estimate.png`와 같음 (3.85% 다름) |
| `extra/b14_navigate.py` | RENV | 예 (33개) | `outputs/extra/b14_navigate.txt`. 그림은 `outputs/nav_run.png`와 같음 (3.84% 다름) |
| `extra/make_figures.py` | RENV | 예 (37개) | `outputs/extra/make_figures.txt`, `outputs/extra/wheel_pairs.png` (6.50% 다름), `outputs/extra/progress.png` (7.60% 다름), `outputs/extra/blocked.png` (16.37% 다름) |

- 표의 "강의실"은 실험실 사본에 있는 강의실 서버의 출력과도 숫자가 같다는 뜻입니다. "직접 실행"의 답과 `extra/`는 사본에 없어서 견줄 것이 없습니다.
- 그림의 %는 같은 크기의 원본 그림과 값이 다른 화소의 비율입니다. `extra/`의 줄에서는 `추가/`의 원본 그림과 견준 값입니다.

## DWA 그림 풀이가 쓰는 이름

`dwa` 그림 풀이(`../../../dwa`, 사이트의 쪽 `dwa`)는 수업 판의 한글 코드를 스크래치 사본에서 돌리고 그 줄을 인용합니다. `gen_data.py`의 `FILES`와 `build.py`의 `CODE_FILES`가 그 파일들입니다. 2026-12-15 현재 그 쪽은 한글 코드를 그대로 씁니다. 영문판으로 바꿀 때 필요한 대응을 여기에 모았습니다.

파일입니다.

| 수업 판 | 영문판 | 그림 풀이가 쓰는 방법 |
|---|---|---|
| `동적창.py` | `dynamic_window.py` | `gen_data.py`가 불러 씀(`dw`). 줄 인용 `code:dwa`. 본문이 파일 이름과 줄 번호를 적음 |
| `이동도구.py` | `motion_tools.py` | `gen_data.py`가 불러 씀(`mv`). 줄 인용 `code:step` |
| `추종도구.py` | `tracking_tools.py` | `gen_data.py`가 불러 씀(`fw`). `b10`도 불러 씀 |
| `b09_dwa_fan.py` | 같은 이름 | 돌려서 찍은 줄을 씀(`printed.b09`). 본문이 18행과 28행을 가리킴 |
| `lab23c_dwa_pillar.py` | 같은 이름 | 돌려서 찍은 줄을 보여 줌(`printed:lab23c`) |
| `b10_dwa_vs_pp.py` | 같은 이름 | 돌려서 찍은 줄을 보여 줌(`printed:b10`). 줄 인용 `code:b10` |

인용하는 줄입니다. `동적창.py`와 `이동도구.py`는 영문판이 한 줄 뒤입니다(첫 줄의 원본 표시). `b09`와 `b10`은 글꼴 줄(원본 6행, 8행)을 뺐으므로 그 아래는 줄 번호가 같습니다.

| 그림 풀이가 적은 줄 (수업 판) | 영문판의 줄 | 내용 |
|---|---|---|
| `동적창.py` 4~10 | `dynamic_window.py` 5~11 | 한계와 무게 |
| `동적창.py` 13~23 | `dynamic_window.py` 14~24 | `rollout_candidates` |
| `동적창.py` 26~30 | `dynamic_window.py` 27~31 | 창과 격자 |
| `동적창.py` 31~39 | `dynamic_window.py` 32~40 | 여유와 버리는 규칙 |
| `동적창.py` 40~45 | `dynamic_window.py` 41~46 | 점수와 고르기 |
| 본문의 `동적창.py` 4~5, 9, 28, 28~29, 38, 39, 40~41, 42, 44~45 | `dynamic_window.py` 5~6, 10, 29, 29~30, 39, 40, 41~42, 43, 45~46 | 속도 한계, 몸 반지름, 창의 끝, 버리는 규칙의 주석과 식, 점수, 버린 후보, 돌려주는 값 |
| `이동도구.py` 24~33, 본문의 31~32 | `motion_tools.py` 25~34, 32~33 | `unicycle_step` |
| `b10_dwa_vs_pp.py` 22~42, 본문의 25~41과 37~38 | 같은 줄 번호 | `run` |
| `b09_dwa_fan.py` 18, 28 | 같은 줄 번호 | 회색 선의 주석과 범례 |

찍은 줄은 `outputs/lab23c_dwa_pillar.txt`, `outputs/b10_dwa_vs_pp.txt`, `outputs/b09_dwa_fan.txt`가 영문판입니다. `gen_data.py`는 `b09`와 `b10`이 찍은 줄을 교안 96쪽의 한글 줄과 견주고 "저장"으로 시작하는 줄을 빼므로, 영문판으로 바꾸면 그 비교도 숫자로 바꾸어야 합니다.

찍는 줄의 대응입니다. 숫자는 모두 같습니다. 영문판은 숫자와 단위 사이를 한 칸 띄우고 `→`를 `->`로 적습니다.

| 파일 | 수업 판이 찍는 줄 | 영문판이 찍는 줄 |
|---|---|---|
| `b09_dwa_fan.py` | `창 안의 후보 105개 중 버린 것 56개` | `Of the 105 candidates in the window, 56 were discarded` |
| `b09_dwa_fan.py` | `고른 명령: v 0.400m/s, ω -0.300rad/s` | `Chosen command: v 0.400 m/s, ω -0.300 rad/s` |
| `b09_dwa_fan.py`, `b10_dwa_vs_pp.py` | `저장: dwa_fan.png`, `저장: dwa_vs_pp.png` | `Saved: dwa_fan.png`, `Saved: dwa_vs_pp.png` |
| `b10_dwa_vs_pp.py` | `순수 추종만: 11번 중 부딪힘 11번, 걸린 시간 17.1~17.1초, 가장 깊이 겹친 여유 -0.400m, 그 순간 로봇 속도 0.40m/s` | `pure pursuit only: of 11 runs 11 collided, time 17.1 to 17.1 s, clearance at the deepest overlap -0.400 m, robot speed at that moment 0.40 m/s` |
| `b10_dwa_vs_pp.py` | `DWA   : 11번 중 부딪힘 1번, 걸린 시간 16.9~18.7초, 가장 깊이 겹친 여유 -0.161m, 그 순간 로봇 속도 0.00m/s` | `DWA              : of 11 runs 1 collided, time 16.9 to 18.7 s, clearance at the deepest overlap -0.161 m, robot speed at that moment 0.00 m/s` |
| `lab23c_dwa_pillar.py` | `기둥 y +0.05, 지금 v 0.4: 버린 후보 56/105, 고른 v 0.400, ω -0.300 → 오른쪽(시계)` | `pillar y +0.05, current v 0.4: discarded 56/105, chosen v 0.400, ω -0.300 -> right (clockwise)` |
| `lab23c_dwa_pillar.py` | `기둥 y -0.05, 지금 v 0.4: 버린 후보 56/105, 고른 v 0.400, ω +0.300 → 왼쪽(반시계)` | `pillar y -0.05, current v 0.4: discarded 56/105, chosen v 0.400, ω +0.300 -> left (counterclockwise)` |
| `lab23c_dwa_pillar.py` | `기둥 y +0.05, 지금 v 0.2: 버린 후보 0/105, 고른 v 0.300, ω -0.171 → 오른쪽(시계)` | `pillar y +0.05, current v 0.2: discarded 0/105, chosen v 0.300, ω -0.171 -> right (clockwise)` |

이름입니다. 본문이 코드 글꼴로 적은 이름은 `유니사이클_걸음`과 `후보_굴리기` 둘이고, 나머지는 인용한 줄과 `gen_data.py`에 나옵니다.

| 한국어 | 영어 | 있는 곳 | 그림 풀이가 쓰는 곳 |
|---|---|---|---|
| `최고_v`, `최저_v` | `V_MAX`, `V_MIN` | dynamic_window | 인용 4~10, `gen_data.py` |
| `최고_ω` | `OMEGA_MAX` | dynamic_window | 인용 4~10, `gen_data.py` |
| `가속_v`, `가속_ω` | `V_ACCEL`, `OMEGA_ACCEL` | dynamic_window | 인용 4~10, `gen_data.py` |
| `주기` | `PERIOD` | dynamic_window | 인용 4~10, `gen_data.py` |
| `내다볼_초`, `굴림_간격` | `HORIZON`, `ROLLOUT_DT` | dynamic_window | 인용 4~10, `gen_data.py` |
| `몸_반지름` | `BODY_RADIUS` | dynamic_window, b10 | 인용 4~10, 본문의 9행, `gen_data.py` |
| `무게`와 키 `"목표"`, `"여유"`, `"속도"` | `WEIGHTS`와 키 `"goal"`, `"clearance"`, `"speed"` | dynamic_window | 인용 4~10과 40~45, `gen_data.py` |
| `후보_굴리기(포즈, v들, ω들)` | `rollout_candidates(pose, vs, omegas)` | dynamic_window | 본문, 인용 13~23, `gen_data.py` |
| `걸음`, `값` | `n_steps`, `value` | dynamic_window | 인용 13~23 |
| `dwa(포즈, 지금_v, 지금_ω, 목표점, 장애물점)` | `dwa(pose, current_v, current_omega, goal_point, obstacle_points)` | dynamic_window | 인용 26~30, `gen_data.py` |
| `v_범위`, `ω_범위` | `v_range`, `omega_range` | dynamic_window | 인용 26~30, `gen_data.py`(지역 변수) |
| `v들`, `ω들` | `vs`, `omegas` | dynamic_window | 인용, `gen_data.py`(지역 변수) |
| `궤적` (후보 전부) | `trajectories` | dynamic_window | 인용 13~23과 31~45, `gen_data.py`(지역 변수) |
| `가까운`, `사이` | `nearby`, `gaps` | dynamic_window | 인용 31~39, `gen_data.py`(`가까운`) |
| `여유` | `clearance` | dynamic_window, b10 | 인용 31~45, `gen_data.py`(지역 변수) |
| `가능` | `feasible` | dynamic_window | 인용 31~45, `gen_data.py`(지역 변수) |
| `끝_거리`, `점수`, `최선` | `end_dist`, `scores`, `best` | dynamic_window | 인용 40~45, `gen_data.py`(지역 변수) |
| 결과의 키 `"v"`, `"ω"`, `"막힘"`, `"궤적"`, `"가능"`, `"최선"` | `"v"`, `"omega"`, `"blocked"`, `"trajectories"`, `"feasible"`, `"best"` | dynamic_window | 인용 40~45, `gen_data.py` |
| `유니사이클_걸음(포즈, v, ω, dt)` | `unicycle_step(pose, v, omega, dt)` | motion_tools | 본문, 인용 `step` 24~33과 `b10`, `gen_data.py` |
| `θ`, `새_θ`, `반지름`, `각도_감싸기` | `theta`, `new_theta`, `radius`, `wrap_angle` | motion_tools | 인용 `step` 24~33 |
| `달리기(방법, 지나는_시각)` | `run(method, pass_time)` | b10 | 인용 `b10` 22~42 |
| `포즈`, `ω`, `번호` | `pose`, `omega`, `idx` | b10 | 인용 `b10` 22~42 |
| `궤적` (한 번 달린 길), `최소` | `trajectory`, `closest` | b10 | 인용 `b10` 22~42 |
| `장애물`, `장애물들` | `obstacles`, `obstacles_at` | b10 | 인용 `b10` 22~42 |
| `경로`, `점들`, `둘레`, `결과` | `path`, `points`, `ring`, `result` | b10 | 인용 `b10` 22~42 |
| `"순수 추종만"` | `"pure pursuit only"` | b10 | 인용 `b10` 22~42, 찍은 줄 |
| `순수_추종` | `pure_pursuit` | tracking_tools | 인용 `b10` 22~42 |
| `가까운_번호` | `nearest_index` | tracking_tools | 인용 `b10` 22~42, `gen_data.py` |
| `다시_찍기` | `resample_path` | tracking_tools | `gen_data.py` |
| `칸`, `"가속 한계 밖의 속도"` | `ax`, `"velocities outside the acceleration limits"` | b09 | 본문 7절이 적은 `b09` 28행의 범례 글 |

- `gen_data.py`는 `dwa()`가 끝날 때의 지역 변수를 이름으로 읽습니다(`sys.setprofile`). 그래서 지역 변수의 영어 이름도 표에 넣었습니다. 코드에 적힌 값을 확인하는 글 조각 `"v_범위 = np.linspace("`, `"np.full(len(v들), 3.0)"`, `"np.minimum(여유, 0.5)"`는 영문판에서 `"v_range = np.linspace("`, `"np.full(len(vs), 3.0)"`, `"np.minimum(clearance, 0.5)"`입니다(`dynamic_window.py` 29, 38, 42행).
- 인용한 줄에 있는 독스트링 세 개(`rollout_candidates`, `dwa`, `unicycle_step`)와 주석은 같은 줄에 영어로 옮겼습니다. 표에는 이름과 문자열만 넣었습니다.
- `궤적`은 뜻에 따라 둘로 옮겼습니다. `dynamic_window`에서는 후보 전부의 궤적 배열이라 `trajectories`, `b10`에서는 한 번 달린 길이라 `trajectory`입니다.
- 수업 판 `동적창.py` 38행의 주석(버리는 규칙)은 영문판 39행에 "Discard candidates that hit an obstacle or pass it closer than v²/(2 x deceleration) (the faster, the wider the berth)"로 옮겼습니다. 그림 풀이 7절이 교재 저장소 판의 주석과 견주는 그 줄입니다.

## 이 PC에서 돌리지 못한 것

- 없습니다. 46개 모두 이 PC(Windows)에서 돌았습니다. 이 장의 코드에는 ROS 2, 화면 창, 실물 센서가 필요 없습니다. `b13`의 `mujoco.Renderer`는 창을 띄우지 않고 그림을 만듭니다.
- 강의실 서버의 숫자(`b14`의 합계 75.4초)와 원고의 숫자(75.5초)를 내는 환경은 이 단계에서 만들어 보지 않았습니다. 이 PC의 숫자는 MuJoCo 4.0.1의 것입니다.
- 학습자의 작업 폴더에 있는 `uv.lock`(커밋하지 않은 수정)은 MuJoCo 4.1.0을 적습니다. 그 판으로는 돌려 보지 않았습니다. MuJoCo로 달리는 `b14`, `b15`, `lab25a`, `lab25b`, `make_figures`의 숫자는 판에 따라 조금 달라질 수 있습니다.

## 점검 단계가 바꾼 것 (2026-12-15)

점검 단계(en:check)가 2026-12-15에 1장, 13장, 14장, SLAM 12교시 수업자료의 영문판을 서로, 그리고 앞 장들과 견주고 이 폴더에서 아래를 바꾸었습니다.

- 이름 둘을 바꾸었습니다. `참`은 `true_pose`에서 `true_state`로 바꾸었습니다(`b11_follow_estimate.py`, `extra/b11_follow_estimate.py`, `lab24a_odom_bias.py`). 이 파일들의 표식 측정 줄 `observe_landmark(true_state, landmark)`는 8장 `wheel_scene.py`의 줄과 같고, 8장이 같은 것(로봇의 참 x, y, θ 하나)을 먼저 `true_state`로 옮겼습니다. 사전 키 `"true_poses"`와 출처 글 `"true pose"`는 데이터 문자열이라 그대로입니다.
- `거리`는 `b04_go_to_goal.py`, `extra/b04_go_to_goal.py`, `lab22a_behind_goal.py`에서 `dist`를 `distance`로 바꾸었습니다. 목표까지 거리 한 값이라서, 11장처럼 한 값은 `distance`, 배열은 `dist`로 가릅니다. `map_tools.py`의 거리 배열 `dist`와 이득 `k_dist`는 그대로입니다.
- 파이썬 토큰 단위로 바꾸었습니다. 주석, 출력 문구, 줄 번호는 그대로입니다. 위 "DWA 그림 풀이가 쓰는 이름" 절의 파일(`dynamic_window.py`, `motion_tools.py`, `tracking_tools.py`, `b09`, `b10`, `lab23c`)은 바꾸지 않았습니다.
- 이름 대응표 `glossary-additions.md`를 `../glossary.md`의 "14장 (14-navigation)" 절로 옮기고 이 폴더에서 지웠습니다. 그 절의 개수 163개는 162개가 되었습니다(`참`이 8장과 같아짐). 이 폴더를 `../README.md`의 목록에 더했습니다.
- 다시 돌린 것: 원본(커밋 `5a0a40f`)과 영문판을 따로 새 스크래치 폴더에 복사해 RENV로 본편 27개와 `extra/` 10개를 모두 돌렸습니다. 37개 모두 종료 코드와 화면 출력의 숫자가 같았습니다(649개). 영문판의 화면 출력은 `outputs/`의 파일과 모두 같았습니다. 그림을 그린 22번(본편 10장, `extra/`의 개정 판 9장, `make_figures.py`의 3장)의 그림도 `outputs/`의 그림 13장과 바이트까지 같았습니다. 원본의 그림과는 글자와 범례 폭 때문에 화소가 최대 16.4% 다르고, 가장 많이 다른 `blocked.png`를 나란히 놓고 보아 같은 자료인 것을 확인했습니다.
