# 11장 이름 대응표 추가분 (glossary-additions)

이 파일은 `../glossary.md`에 더할 11장 절입니다. 11장의 영문 코드 단계(ch11:english)가 다른 단계와 동시에 돌아서 공용 파일을 고치지 않고 따로 두었습니다. 합치기 단계(site:joinC)가 아래 `## 11장 (11-slam)` 머리글부터 파일 끝까지를 `../glossary.md`의 10장 절 뒤에 옮깁니다. 옮길 때 절 안의 상대 경로(`11-slam/README.md`, `../ch11/notes.md`)는 `../glossary.md` 자리에서 맞게 적었습니다.

## 11장 (11-slam)

2026-12-02에 더했습니다. 11장 예제(수업 판, 로봇 과정 저장소에 스테이징된 `src/11-slam/`)의 파이썬 26개(예제 17개, 도우미 모듈 9개)를 옮길 때 쓴 이름입니다. 파일 이름 대응표는 `11-slam/README.md`에 있습니다. 노트(`../ch11/notes.md` 0절)의 "영어 이름 대응표"를 따랐고, 그 표와 다르게 옮긴 이름은 `납치_걸음` 하나입니다(맨 아래 "노트 대응표와 다른 것 (11장)"). 위 장들과 같은 한국어 이름은 같은 영어 이름으로 옮겼습니다(`그림` → `fig`, `칸` → `ax`, `칸들` → `axes`, `생성기` → `rng`, `모델`, `데이터` → `model`, `data`, `씨앗` → `seed`, `렌더러` → `renderer`, `카메라` → `camera`, `사진들` → `images`, `결과` → `result`, `색` → `color`, `이름` → `name`, `제목` → `title`, `표본` → `samples`, `점들` → `points`). `각도_정리`는 8장의 `각도_감싸기`와 같은 일이라 같은 `wrap_angle`입니다. 뜻이 달라 다르게 옮긴 것은 "뜻이 다른 것 (11장)" 표에 적었습니다. 행렬 기호 이름(`T`, `H`, `U`, `Vt`, `D`, `R`)과 짧은 이름(`x`, `y`, `c`, `s`, `d`, `w`, `n`, `k`, `g`, `e`, `z`, `i`, `j`)은 그대로입니다.

이 절의 이름 표는 8장처럼 열이 넷입니다(한국어, 영어, 쓰인 곳, 비고). 쓰인 곳의 `b05`, `pose_tools` 같은 이름은 `11-slam/` 안의 파일입니다. 이 대응은 코드에서 뽑았습니다. 원본과 영문판을 같은 규칙으로 토큰의 자리표로 바꾸면 두 파일의 모양이 같으므로, 같은 자리에 나온 원본 이름과 영어 이름이 짝입니다.

### 모듈 (11장)

| 한국어 | 영어 | 쓰인 곳 | 비고 |
|---|---|---|---|
| 방장면 | `room_scene` | b02 b03 b04 b05 b11 drive_data | 벽과 기둥이 있는 방, MuJoCo 레이 캐스팅으로 흉내 낸 2차원 라이다 |
| 포즈도구 | `pose_tools` | b04 b05 b07 b08 b10 b11 b13 b18 b19 b20 drive_data grid_tools icp_tools particle_tools pose_graph slam_lab | 평면 포즈와 3x3 동차 변환 |
| 주행데이터 | `drive_data` | b02 b05 b08 b10 b11 b13 b15 b16 b17 b19 b20 | |
| 그림도구 | `plot_tools` | b04 b05 b11 | 원고에 실리지 않은 파일 |
| 정합도구 | `icp_tools` | b07 b08 b10 b11 slam_lab | 정합은 스캔 정합(scan matching), 방법은 ICP |
| 격자도구 | `grid_tools` | b12 b13 b15 b16 b17 b20 particle_tools | 점유 격자(occupancy grid) |
| 입자도구 | `particle_tools` | b15 b16 b17 | 파티클 필터(MCL) |
| 포즈그래프 | `pose_graph` | b18 b19 b20 | |
| 슬램실습 | `slam_lab` | b19 b20 | 11.8절 실습 |

### 클래스와 함수 (11장)

| 한국어 | 영어 | 쓰인 곳 | 비고 |
|---|---|---|---|
| 방_만들기 | `make_room` | room_scene drive_data b02 b03 b04 b05 b11 | |
| 로봇_놓기 | `place_robot` | room_scene b02 | mocap 몸체를 포즈에 놓음 |
| 레이_각도 | `ray_angles` | room_scene b03 | |
| 라이다_스캔 | `lidar_scan` | room_scene drive_data b03 b04 | |
| 스캔_점들 | `scan_points` | room_scene drive_data b04 | |
| 각도_정리 | `wrap_angle` | pose_tools particle_tools pose_graph b05 b10 b19 | 8장 `각도_감싸기`와 같은 이름 |
| 포즈_행렬 | `pose_matrix` | pose_tools grid_tools slam_lab b04 b05 b07 b10 b11 | |
| 행렬_포즈 | `matrix_pose` | pose_tools slam_lab b07 b08 b10 b11 | |
| 점_옮기기 | `transform_points` | pose_tools grid_tools icp_tools b04 b05 b07 b08 | |
| 상대_포즈 | `relative_pose` | pose_tools slam_lab b08 b10 b19 | |
| 포즈_잇기 | `compose_pose` | pose_tools drive_data slam_lab b11 b18 | |
| 포즈_쌓기 | `chain_poses` | pose_tools b05 b13 b20 | 추측 항법(dead reckoning) |
| 참_증분들 (함수) | `true_increments` | drive_data | b18에서는 같은 이름의 리스트 |
| 주행_기록 | `drive_log` | drive_data b05 b08 b10 b11 b13 b15 b16 b17 b19 b20 | |
| 방_그리기 | `draw_room` | plot_tools b04 b05 b11 | |
| 최적_변환 | `best_fit_transform` | icp_tools b07 | SVD로 구함 |
| icp | `icp` (그대로) | icp_tools b08 b10 b11 slam_lab | |
| 로그오즈 | `log_odds` | grid_tools b12 | R의 `qlogis`와 같은 계산 |
| 확률로 | `to_probability` | grid_tools b12 | R의 `plogis`와 같은 계산 |
| 점유격자 | `OccupancyGrid` | grid_tools | 클래스 |
| 칸_번호 (점유격자의 메서드) | `cell_index` | grid_tools | |
| 스캔_넣기 | `insert_scan` | grid_tools | |
| 확률 (점유격자의 메서드) | `probability` | grid_tools b13 b15 b16 b17 b20 | |
| 범위 | `extent` | grid_tools b13 b15 b20 | `imshow`의 `extent` |
| 지도_만들기 | `build_map` | grid_tools b13 b15 b16 b17 b20 | |
| 벽까지_거리표 | `distance_table` | particle_tools b15 b16 b17 | |
| 입자_뿌리기 | `scatter_particles` | particle_tools b15 b16 b17 | |
| 입자_움직이기 | `move_particles` | particle_tools b15 b16 b17 | |
| 입자_가중치 | `particle_weights` | particle_tools b15 b16 b17 | |
| 다시_뽑기 | `resample` | particle_tools b15 b16 b17 | 계통 재표본(systematic resampling) |
| 상대_포즈들 | `relative_poses` | pose_graph | 간선 여러 개를 한꺼번에 |
| 그래프_펴기 | `optimize_graph` | pose_graph b18 b19 b20 | |
| 잔차 | `residuals` | pose_graph | `optimize_graph` 안의 함수 |
| 정합_오도메트리 | `scan_matching_odometry` | slam_lab b19 b20 | |
| 루프_찾기 | `find_loops` | slam_lab b19 b20 | |
| 오차 (b10의 함수) | `pose_error` | b10 | |
| 전역_위치추정 | `global_localization` | b16 | |
| 따라가기 | `track` | b17 | |
| 보고 | `report` | b19 | |

### 상수 (11장)

| 한국어 | 영어 | 쓰인 곳 | 비고 |
|---|---|---|---|
| 방_XML | `ROOM_XML` | room_scene | MJCF 글. 안에 한글이 없어 글은 원본과 같음 |
| 레이_수 | `N_RAYS` | room_scene drive_data b03 | 180 |
| 최대_거리 | `MAX_RANGE` | room_scene | 8m |
| 라이다_높이 | `LIDAR_HEIGHT` | room_scene | 0.3m |
| 시작_포즈 | `START_POSE` | drive_data b02 | 인자 `시작_포즈`는 `start_pose` |
| 걸음 (주행데이터) | `STEP` | drive_data | 0.25m. b17의 반복 변수 `걸음`은 `step` |
| 회전_반지름 | `TURN_RADIUS` | drive_data | |
| 스캔_잡음 | `SCAN_NOISE` | drive_data | |
| 바퀴_잡음 | `WHEEL_NOISE` | drive_data | |
| 바퀴_치우침 | `WHEEL_BIAS` | drive_data | |
| 해상도 | `RESOLUTION` | grid_tools particle_tools b20 | |
| 지도_원점 | `MAP_ORIGIN` | grid_tools particle_tools | |
| 지도_크기 | `MAP_SIZE` | grid_tools particle_tools | |
| 찬칸_증거 | `OCCUPIED_EVIDENCE` | grid_tools b12 | |
| 빈칸_증거 | `FREE_EVIDENCE` | grid_tools b12 | |
| 로그오즈_한계 | `LOG_ODDS_LIMIT` | grid_tools | |
| 측정_시그마 | `MEAS_SIGMA` | particle_tools | |
| 움직임_잡음 | `MOTION_NOISE` | particle_tools | |
| 루프_반경 | `LOOP_RADIUS` | slam_lab | |
| 루프_간격 | `LOOP_GAP` | slam_lab | |
| 정합_합격선 | `MATCH_ACCEPT` | slam_lab | |
| 납치_걸음 | `KIDNAP_STEP` | b17 | 노트 대응표는 `kidnap_step` |

### 변수와 인자 (11장)

| 한국어 | 영어 | 쓰인 곳 | 비고 |
|---|---|---|---|
| 포즈, 포즈들 | `pose`, `poses` | pose_tools room_scene drive_data grid_tools pose_graph slam_lab b03 b04 b05 b11 b13 b18 b19 b20 | |
| 포즈_가, 포즈_나 | `pose_a`, `pose_b` | pose_tools | |
| 증분, 증분들 | `increment`, `increments` | pose_tools drive_data particle_tools slam_lab b11 b17 | |
| 각 | `angle` | room_scene pose_tools b01 b07 b08 | |
| 개수 | `count` | room_scene particle_tools b13 | |
| 잡음 | `noise` | room_scene b03 | 키워드 인자 |
| 각도들, 방향들 | `angles`, `directions` | room_scene | |
| 거리 (방장면) | `ranges` | room_scene | 레이 거리 배열 |
| 기하_번호 | `geom_ids` | room_scene | `mj_multiRay`가 채우는 모양 번호 |
| 있음 | `valid` | room_scene | 돌아온 레이 |
| 호_한걸음, 호 | `arc_step`, `arc` | drive_data | |
| 아래, 옆 (주행데이터) | `long_side`, `short_side` | drive_data | 섬 둘레의 긴 변과 짧은 변 |
| 곧은길 | `straight` | drive_data | |
| 레이_개수 | `n_rays` | drive_data b19 b20 | 키워드 인자 |
| 앞, 왼쪽, 회전 | `forward`, `left`, `turn` | drive_data | |
| 앞, 옆, 회전 (입자도구) | `forward`, `left`, `turn` | particle_tools | |
| 잰_거리, 잰_회전 | `measured_dist`, `measured_turn` | drive_data | |
| 참_포즈들, 바퀴_증분들, 스캔들 | `true_poses`, `wheel_increments`, `scans` | drive_data와 이를 쓰는 예제 | |
| 스캔 | `scan` | grid_tools particle_tools b05 | |
| 로봇 | `robot` | plot_tools | 로봇 몸체 번호 |
| 종류, 크기 | `geom_type`, `size` | plot_tools | |
| 원본, 기준 | `source`, `target` | icp_tools b07 b08 | 옮길 점(지금 스캔)과 기준 점(이전 스캔) |
| 원본_중심, 기준_중심 | `source_center`, `target_center` | icp_tools | |
| 초기_T, 반복, 짝_한계, 멈춤 | `init_T`, `max_iter`, `pair_limit`, `tol` | icp_tools | `icp`의 인자 |
| 트리, 옮긴, 좋은, 변화 | `tree`, `moved`, `good`, `delta` | icp_tools | |
| 번호 | `idx` | icp_tools particle_tools | |
| 기록 | `history` | icp_tools slam_lab b08 | 반복마다의 평균 짝 거리 목록 |
| 확률 (로그오즈의 인자, 변수) | `prob` | grid_tools b13 b15 b16 b17 b20 | |
| 로그오즈_값 | `log_odds_value` | grid_tools | `확률로`의 인자 |
| 값 (점유격자) | `values` | grid_tools | 칸마다의 로그 오즈 |
| 안 | `inside` | grid_tools particle_tools | |
| 끝점들, 길이, 간격, 비율 | `endpoints`, `lengths`, `steps`, `ratios` | grid_tools | |
| 지나감, 표본 | `passed`, `samples` | grid_tools | |
| 찬_칸, 빈_칸 | `occupied_cells`, `free_cells` | grid_tools | |
| 평평 | `flat` | grid_tools | 같은 메모리를 1차원으로 보는 창 |
| 지도 | `grid` | grid_tools b13 b15 b16 b17 b20 | `OccupancyGrid` 객체 |
| 점유확률 | `occupancy` | particle_tools | |
| 빈칸, 고른 | `free_cells`, `chosen` | particle_tools | |
| 입자들, 가중치 | `particles`, `weights` | particle_tools b15 b16 b17 | |
| 거리표 | `dist_table` | particle_tools b15 b16 b17 | |
| 로그_점수, 빗 | `log_score`, `comb` | particle_tools | |
| 가, 나 | `i`, `j` | pose_graph | 간선의 두 끝 번호 배열 |
| 처음_포즈들, 간선들 | `initial_poses`, `edges` | pose_graph slam_lab b18 | |
| 위치_시그마, 각_시그마 | `pos_sigma`, `angle_sigma` | pose_graph | 키워드 인자 |
| 잰_값, 무게, 변수, 차 | `measured`, `weight`, `x`, `diff` | pose_graph b19 | `잰_값`은 b19의 반복 변수에도 씀 |
| 시작_포즈 (인자) | `start_pose` | pose_tools slam_lab | |
| T_이전_지금, 상대 | `T_prev_curr`, `rel` | slam_lab b11 | |
| 지금, 후보, 예전, 추측 | `now`, `candidates`, `old`, `guess` | slam_lab b19 b10 | |
| 거리 (슬램실습, 정합도구) | `dist` | slam_lab icp_tools | 거리 배열 |
| T_예전_지금 | `T_old_now` | slam_lab | |
| 거리 (b01), 벽_방, 벽_x, 각_도 | `distance`, `wall_room`, `wall_x`, `angle_deg` | b01 | |
| 사진들, 방위, 고도, 거리 (b02) | `images`, `azimuth`, `elevation`, `distance` | b02 | 카메라 거리 |
| 깨끗, 잡음섞인, 도, 구석 | `clean`, `noisy`, `deg`, `corner` | b03 | |
| 점들_로봇, 점들_방, T_방_로봇 | `points_robot`, `points_room`, `T_room_robot` | b04 | |
| 왼, 오 | `ax_left`, `ax_right` | b04 | 두 그래프 칸 |
| 바퀴_포즈들, 위치_오차, 방향_오차, 점_지도 | `wheel_poses`, `pos_err`, `heading_err`, `point_map` | b05 b11 b13 b20 | |
| T_기준_원본, 섞인_번호 | `T_target_source`, `shuffled` | b07 | |
| 정답, 틀린_도 | `truth`, `wrong_deg` | b10 b19 | |
| 위치, 각 (b10) | `pos`, `ang` | b10 | 위치 오차와 각 오차 한 값 |
| 차이 (b10) | `diff` | b10 | |
| 정합_포즈들 | `icp_poses` | b11 b19 b20 | |
| 오차, 오차들 | `error`, `errors` | b11 b15 b16 b17 b18 | |
| 관측들, 관측, 값, 경과 | `observations`, `obs`, `value`, `history` | b12 | |
| 추정, 퍼짐, 찍을_걸음 | `estimate`, `spread`, `snapshot_steps` | b15 b16 b17 | |
| 칸_번호 (b15) | `ax_index` | b15 | 다음에 그릴 그래프 칸 번호 |
| 입자_수 | `n_particles` | b16 | |
| 순서, 새_입자_비율, 새로, 비율, 걸음 | `order`, `new_ratio`, `n_new`, `ratio`, `step` | b17 | |
| 잰_증분들, 참, 잰 | `measured_increments`, `true_inc`, `measured_inc` | b18 | `참`, `잰`은 반복 변수 |
| 펴진_포즈들, 망친_포즈들 | `optimized_poses`, `broken_poses` | b18 b19 b20 | |
| 모양 | `style` | b18 | matplotlib 선 모양 글 |
| 이웃_간선들, 루프_간선들, 거짓_간선 | `odom_edges`, `loop_edges`, `false_edge` | b19 b20 | |
| 위치, 방향 (b19의 보고) | `pos_err`, `heading_err` | b19 | 오차 배열 |
| 참_찬칸, 벽까지, 맞음 | `true_occupied`, `dist_to_wall`, `hit_rate` | b20 | |

### 뜻이 다른 것 (11장)

| 한국어 | 11장 영어 | 다른 장 | 까닭 |
|---|---|---|---|
| 거리 | `ranges` (room_scene), `dist` (icp_tools slam_lab), `distance` (b01 b02) | 3장 `distance` | 레이 거리 배열, 가까운 점이나 후보까지의 거리 배열, 벽까지 거리 한 값과 카메라 거리입니다 |
| 확률 | `prob` (변수와 인자), `probability` (`OccupancyGrid`의 메서드) | | 메서드가 돌려준 배열을 `prob`에 받습니다 |
| 칸_번호 | `cell_index` (grid_tools의 메서드), `ax_index` (b15) | | 격자 칸의 번호와 그래프 칸의 번호입니다 |
| 값 | `values` (grid_tools), `value` (b12) | 8장 `values`, `vals` | 격자 전체의 로그 오즈 배열과 한 칸의 로그 오즈입니다 |
| 걸음 | `STEP` (drive_data), `step` (b17) | 3장, 5장 `step` | 곧은 길의 한 걸음 거리(상수)와 반복 변수입니다 |
| 시작_포즈 | `START_POSE` (drive_data), `start_pose` (pose_tools slam_lab) | | 모듈의 상수와 함수의 인자입니다 |
| 오차 | `pose_error` (b10의 함수), `error` (b11 b15 b18) | 8장 `errors` (함수), `error` | |
| 위치 | `pos` (b10), `pos_err` (b19) | 8장 `pos_err` | b10은 위치 오차 한 값, b19는 위치 오차 배열입니다 |
| 각 | `angle` (room_scene pose_tools b01 b07 b08), `ang` (b10) | 3장, 8장 `angle` | b10의 `각`은 각 오차 한 값입니다(노트의 코드 조각과 같은 이름) |
| 옆 | `short_side` (drive_data), `left` (particle_tools) | | 짧은 변의 걸음 목록과 옆으로 간 거리입니다 |
| 차이 | `diff` (b10), `delta` (pose_graph) | | 포즈의 차이와 두 위치의 차이입니다(노트 대응표대로) |
| 기록 | `history` (icp_tools slam_lab b08) | 7장 `history`, 8장 `log` | ICP 반복마다의 평균 짝 거리 목록입니다. b12의 `경과`도 `history`입니다 |
| 간격 | `steps` (grid_tools) | 3장, 7장 `dt`, 4장 `timestep` | 레이 위에 점을 찍는 거리(칸 크기의 절반 간격)들입니다 |
| 번호 | `idx` (icp_tools particle_tools) | 3장 `index`, 4장 `body_id`, 9장 `label` | KD 트리와 `searchsorted`가 돌려준 번호 배열입니다 |
| 크기 | `size` (plot_tools) | 5장 `magnitude`, 8장 `amp` | MuJoCo 모양의 `geom_size`입니다 |
| 변화 | `delta` (icp_tools) | 9장 `change` | ICP 한 번에 더한 변환입니다 |
| 범위 | `extent` (grid_tools의 메서드) | 6장 `limits_deg`, `pan_range` | `imshow`의 `extent`입니다 |
| 반복 | `max_iter` (icp_tools의 인자) | 3장 `iteration` | 반복 횟수의 한계입니다 |
| 멈춤 | `tol` (icp_tools의 인자) | 9장 `CRITERIA` | 변화가 이보다 작으면 멈춥니다 |
| 이름 | `name` (b01 b11 b12 b18 b19) | 3장 `name`, 8장 `label` | 출력 머리말과 범례의 글입니다. 노트의 코드 조각처럼 `name`으로 썼습니다 |
| 참_증분들 | `true_increments` (drive_data의 함수, b18의 리스트) | | 같은 이름이지만 b18은 drive_data를 불러오지 않습니다 |

### 출력과 데이터 문자열 (11장)

| 한국어 | 영어 | 쓰인 곳 | 비고 |
|---|---|---|---|
| 관측 기록 "찬찬찬찬찬", "빈빈빈빈빈", "빈빈찬찬빈빈빈"과 비교 글자 "찬" | `"OOOOO"`, `"FFFFF"`, `"FFOOFFF"`, `"O"` | b12 | O는 레이가 그 칸에서 끝남(occupied), F는 지나감(free) |
| 머리말 "벽 칸", "빈 바닥", "지나간 사람" | `wall cell`, `empty floor`, `person passing` | b12 | 빈칸으로 폭을 맞춤 |
| MJCF 몸체 이름 robot | `robot` | room_scene plot_tools | 원래 영어라 그대로 |
| 출력 단위 도, →, 숫자에 붙인 m | `deg`, `->`, `0.242 m` | 출력 문구 | 숫자와 단위 사이를 한 칸 띄움 |
| 출력 "저장:" | `Saved:` | 그림을 저장하는 9개 파일 | |
| N번, N걸음 | `N times`, `N tries`, `Step N`, `After N steps`, `(step N)` | b05 b11 b15 b16 b17 | |
| "구석에서 돌아오지 않은 레이: 11 개" | `Rays that did not return in the corner: 11 rays` | b03 | 인자 셋 그대로 |
| "이웃 간선 84 개, 루프 간선 5 개" | `There are 84 odometry edges and 5 loop edges` | b19 | 인자 다섯 그대로 |
| 범례 "참 궤적", "바퀴 오도메트리", "스캔 정합 오도메트리" | `true path`, `wheel odometry`, `scan matching odometry` | b11 | 뒤의 둘은 출력 머리말에도 씀 |
| 범례 "참", "오도메트리만", "그래프 편 뒤", "루프 닫기 간선" | `true poses`, `odometry only`, `after optimization`, `loop closure edge` | b18 | |
| 범례 "이전 스캔(기준)", "지금 스캔" | `previous scan (target)`, `current scan` | b08 | |
| 그래프 제목 "스캔 1개", "참 포즈로 85개 (매핑)", "바퀴 오도메트리로 85개" | `1 scan`, `True poses, 85 scans (mapping)`, `Wheel odometry, 85 scans` | b13 | 출력 머리말에도 씀 |
| 그래프 제목 "바퀴 오도메트리", "스캔 정합 (루프 닫기 전)", "루프 닫기 후" | `Wheel odometry`, `Scan matching (before loop closure)`, `After loop closure` | b20 | 출력 머리말에도 씀 |
| 보고 머리말 "정합 오도메트리", "루프 닫기 후", "거짓 루프 섞임" | `scan matching odometry`, `after loop closure`, `with a false loop` | b19 | |
| 그림 파일 이름 | `room.png` 등 9개 | b02 b04 b05 b08 b11 b13 b15 b18 b20 | 원래 영어라 그대로 |

### 노트 대응표와 다른 것 (11장)

- 노트 0절의 표와 다르게 옮긴 이름: `납치_걸음` → `KIDNAP_STEP`(표는 `kidnap_step`). 모듈의 고정값이라 대문자로 썼고, 노트의 코드 조각도 `KIDNAP_STEP`입니다.
- 노트의 코드 조각이 줄여 쓴 이름과 다른 것: `inc` → `increment`(`move_particles`의 인자와 b17), `incs` → `increments`(`true_increments` 안), `table` → `dist_table`(`particle_weights`의 인자. 같은 한국어 `거리표`가 b15~b17에서 `dist_table`이라 맞춤), `p`, `l` → `prob`, `log_odds_value`(`log_odds`, `to_probability`의 인자. `l`은 숫자 1과 헷갈려 ruff E741이 막는 이름입니다).
- 표에 없던 이름: `왼`, `오` → `ax_left`, `ax_right`(b04), `칸_번호`(b15) → `ax_index`, `참`, `잰`(b18) → `true_inc`, `measured_inc`, `모양` → `style`, `위치`, `방향`(b19) → `pos_err`, `heading_err`, `빈칸`, `고른` → `free_cells`, `chosen`, `로봇`(plot_tools) → `robot`, `안` → `inside`, `오차`(b11 b15 b18) → `error`, `오차들` → `errors`, `비율`(b17) → `ratio`, `걸음`(b17) → `step`, `증분들` → `increments`, `차이`(b10) → `diff`, `확률`(로그오즈의 인자) → `prob`, `로그오즈_값` → `log_odds_value`입니다. 노트의 코드 조각에 있던 이름(`distance`, `name`, `angle_deg`, `wall_room`, `wall_x`, `deg`, `pos`, `ang`)은 그대로 따랐습니다.
