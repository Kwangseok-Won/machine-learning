# 영문 이름 대응표 (glossary)

교재 3장 코드와 2장 `b20_frames_plot.py`를 영어로 옮길 때 쓴 이름입니다. 같은 한국어 이름은 모든 파일에서 같은 영어 이름으로 옮겼습니다. 뜻이 다른 곳에서 쓰인 단어 두 개(`끝`, `손끝_위치`)는 따로 적었습니다.

4장부터는 장마다 `## N장 (폴더 이름)` 절이 있습니다. 2026-12-15에 13장, 14장, SLAM 12교시 수업자료, 1장의 절을 이 차례로 12장 절 뒤에 더했습니다. 1장 절은 13장, 14장 절의 이름과 견준 결과를 싣고 있어서 맨 뒤에 두었습니다. 맨 끝의 "장 사이 점검 (2026-12-15)" 절에는 여러 장에 걸쳐 이름을 맞춘 기록이 있습니다.

## 모듈 이름

| 한국어 | 영어 | 쓰인 곳 |
|---|---|---|
| 회전도구 | `rotation_tools` | 2장 b20, 3장 b02 b04 b07 b09 b12 b13 b14 b18 |
| 팔도구 | `arm_tools` | jacobian_tools, arm_model, b07 b08 b14 b16 b23 |
| 팔모델 | `arm_model` | b23 b24 |
| 두링크 | `two_link` | b12 b13 b15 b17 b18 b19 b21 b25 b26 |
| 야코비안도구 | `jacobian_tools` | b14 b16 b20 b23 |

## 함수

| 한국어 | 영어 | 쓰인 곳 |
|---|---|---|
| 깔끔 | `clean` | rotation_tools와 이를 쓰는 파일 |
| Rx, Ry, Rz | `Rx`, `Ry`, `Rz` (그대로) | rotation_tools |
| 변환 | `transform` | arm_tools, 2장 b20, b02 b04 b09 |
| 역변환 | `inverse_transform` | arm_tools |
| 이동 | `translation` | arm_tools, b04 |
| 축_회전 | `axis_rotation` | arm_tools |
| 순기구학 | `forward_kinematics` | arm_tools와 이를 쓰는 파일 |
| 순기구학2 | `forward_kinematics2` | two_link, b03 |
| 역기구학2 | `inverse_kinematics2` | two_link, b10 b25 b26 |
| 역기구학 | `inverse_kinematics` | b16 b21 |
| 야코비안 | `jacobian` | jacobian_tools |
| 야코비안2 | `jacobian2` | two_link |
| 야코비안3 | `jacobian3` | b22 |
| 수치_야코비안 | `numerical_jacobian` | b12 |
| 팔_점들 | `arm_points` | two_link, b05 |
| 손끝 (함수) | `tip` | b01 b10 b22 |
| DH | `DH` (그대로) | b09 |
| MJCF | `MJCF` (그대로) | arm_model |
| 글 | `fmt` | arm_model (벡터를 글자로 바꾸는 함수) |
| 포즈_오차 | `pose_error` | b16 |
| 감쇠_역 | `damped_inverse` | b18 |
| 따라가기 | `track` | b26 |

## 상수

| 한국어 | 영어 | 쓰인 곳 |
|---|---|---|
| 위팔, 아래팔 | `UPPER_ARM`, `FOREARM` | two_link, b01 b03 b04 b05 b10 b11 |
| 예제_팔 | `EXAMPLE_ARM` | arm_tools |
| 손끝_위치 (팔도구의 상수) | `TIP_POSITION` | arm_tools (마지막 관절 기준 손끝 위치) |
| 길이 (b22) | `LINK_LENGTHS` | b22 |
| 하한, 상한 | `Q_MIN`, `Q_MAX` | b21 |
| 주기 | `DT` | b26 |
| 관절 이름 허리, 어깨, 팔꿈치, 손목1~3 | `"waist"`, `"shoulder"`, `"elbow"`, `"wrist1"`~`"wrist3"` | arm_tools (출력되는 문자열) |

## 변수와 인자

| 한국어 | 영어 | 쓰인 곳 |
|---|---|---|
| 관절각 (인자) | `q` | arm_tools, jacobian_tools |
| 관절각_도 | `q_deg` | b07 b08 b20 b24 |
| 정답_도 | `q_true_deg` | b16 |
| 영점 | `q_zero` | b07 |
| 관절_속도 | `qdot` | b13 b18 b26 |
| 관절_기록 | `q_history` | b25 |
| 각도_도 | `angle_deg` | rotation_tools, b02 |
| 각 | `angle` | arm_tools, two_link, b10 |
| 각도들 | `angles` | b01 |
| 어깨, 팔꿈치 | `shoulder`, `elbow` | b01 b03 b05 b10, two_link |
| 어깨_도, 팔꿈치_도 | `shoulder_deg`, `elbow_deg` | b03 b04 b05 b09 b11 b17 b19 |
| 팔꿈치들 | `elbows` | b10 |
| 세타_도, 알파_도 | `theta_deg`, `alpha_deg` | b09 |
| λ | `lambda_` | b16 b18 b26 |
| 팔꿈치_위치 | `elbow_position` | two_link, b03 b05 b11 |
| 손끝_위치 (지역 변수) | `tip_position` | two_link, b03 b05 b11 |
| 손끝 (지역 변수, 인자) | `tip` | arm_tools, b02 b13 |
| 손끝들 | `tips` | b05 b26 |
| 손끝_기록 | `tip_history` | b25 |
| 손끝_속도 | `tip_velocity` | b13 |
| 손끝_관절 | `tip_joint` (관절 좌표계에서 본 손끝) | b02 |
| p_끝 | `p_tip` | jacobian_tools |
| 좌표계들 | `frames` | arm_tools, jacobian_tools, b07 b08 |
| 팔 | `arm` | arm_tools, jacobian_tools, arm_model |
| 축 | `axis` | arm_tools, jacobian_tools, arm_model |
| 위치 | `position` | arm_tools, arm_model, b16 |
| 자세 | `orientation` | b16 |
| 자세_변화 | `R_delta` | b14 |
| 수치 (수치 야코비안 행렬) | `J_num` | b14 |
| T_앞, T_뒤 | `T_plus`, `T_minus` | b14 |
| T_목표, T_지금 | `T_target`, `T_current` | b16 |
| T_바닥_손끝 | `T_base_tip` | b04 b07 |
| T_바닥_위팔, T_위팔_아래팔, T_아래팔_손끝 | `T_base_upper_arm`, `T_upper_arm_forearm`, `T_forearm_tip` | b04 |
| R_몸_카메라 | `R_body_camera` | 2장 b20 |
| T_방_로봇, T_방_카메라 | `T_room_robot`, `T_room_camera` | 2장 b20 |
| 컵_방 | `cup_room` (방에서 본 컵) | 2장 b20 |
| 목표 | `target` | b01 b10 b11 b15 b21 b22 b25 b26 |
| 목표들 | `targets` | b26 |
| 답 | `solutions` | b01 b10, two_link |
| 오차 | `error` | b15 b25 |
| 검산 | `check_error` | b10 |
| 거리 | `distance` | b02 b05 b21 |
| 움직인_거리 | `displacement` | b13 |
| 간격 | `dt` | b13 |
| 시간 | `times` | b26 |
| 시작 | `start` | b26 |
| 시작_도 | `start_deg` | b15 b22 |
| 속도 | `velocity` | b26 |
| 원하는_속도 | `desired_velocity` | b18 |
| 빠르기, 관절_빠르기 | `speeds`, `joint_speeds` | b26 |
| 반복 | `iteration` | b15 b16 |
| 걸음 | `step` | b22 |
| 최대_걸음 | `max_step` | b16 |
| 출력 (인자) | `verbose` | b16 |
| 끝 (b16, 다 끝났는지) | `done` | b16 |
| 끝 (2장 b20, 축 선의 끝점) | `end` | 2장 b20 |
| 끝 (팔모델, 손끝 site 글) | `tip_site` | arm_model |
| 다음 | `next_position` | arm_model |
| 몸체들 | `bodies` | arm_model |
| 벡터, 값 | `vector`, `value` | arm_model |
| 한계_지키기 | `keep_limits` | b21 |
| 안 | `inside` | b21 |
| 제한 | `limited` | b05 |
| 특이값 | `singular_values` | b17 b20 |
| 조건수 | `cond` | b17 |
| 영공간 | `null_space` | b22 |
| 누적 | `cumulative` | b22 |
| 첫_열 | `first_col` | b13 |
| 열, 열들 | `col`, `cols` | b08 b12, 2장 b20 |
| 함수 | `func` | b12 |
| 방법, 역 | `method`, `inverse` | b18 |
| 원, 타원, 선 | `circle`, `ellipse`, `line` | b19 |
| 하트, 경로 | `heart`, `path` | b25 |
| 삼각함수_답 | `trig_answer` | b04 |
| x축 | `x_axis` | b04 |
| DH_표, 줄 | `dh_table`, `row` | b09 |
| 생성기 | `rng` | b05 b23 |
| 표본 | `samples` | b05 |
| 모델, 데이터 | `model`, `data` | b23 b24 |
| 위치_차이, 자세_차이, 야코비안_차이 | `position_diffs`, `orientation_diffs`, `jacobian_diffs` | b23 |
| 카메라, 사진들, 그리개 | `camera`, `images`, `renderer` | b24 |
| 이름 | `name` | b01 b07 b18 b20 b26, 2장 b20 |
| 조건, 무리 | `condition`, `group` | b01 |
| 원점, 길이 (2장 b20) | `origin`, `length` | 2장 b20 |
| 그림 | `fig` | 그림을 그리는 모든 파일 |
| 칸 | `ax` | 그림을 그리는 모든 파일 |
| 왼쪽, 오른쪽 | `left`, `right` | b05 b25 b26 |
| 점, 점들 | `points` | b05 b08 b11 b19 b25 |
| 번호 | `index` | b08 |
| 색 | `color` | b08 b11, 2장 b20 |
| 반지름 | `radius` | b05 b11 |
| 배열, 자리 | `array`, `decimals` | rotation_tools |

### 3장 페이지 빌드와 실험실 블록 (2026-11-27, lab:day2)

3장 페이지(`day2/page`)에 슬라이드 내용과 강의 코드 실험실 블록을 넣을 때 새로 붙인 이름입니다. 교재 코드의 이름이 아니라서 네 칸 표로 적습니다(`day2/page/build.py`의 용어집 읽기는 세 칸 표만 읽습니다).

| 한국어 | 영어 | 쓰인 곳 | 비고 |
|---|---|---|---|
| 검증된 실행이 저장한 그림, 그 실행을 한 날 | `figures`, `verified` | day2/page/build.py, page.js | 코드 블록 데이터의 키 |
| 실험실 블록 자리, 수렴 그림 자리 | `{{LAB}}`, `{{CHART:newton}}` | day2/page/content | build.py가 바꿔 넣는 자리 표시 |
| 웹 판 보조 파일 목록 | `web_files.json` | day2/page/build.py, site/pages.json | 그림(img/)과 실험실 파일(lab/) |
| 차시 학습 목표, 차시 정리 상자 | `box session`, `session-6`, `session-6-summary` | day2/page/content, style.css | 슬라이드 표지와 정리 쪽에서 옮김 |
| 수치 역기구학 수렴 그림 | `newton_chart`, `nchart` | day2/page/build.py, style.css | b15 출력에서 그림 |
| 나중에 검증한 실행의 날짜, 첫 실행 날짜 | `LATER_RUNS`, `FIRST_RUN` | day2/page/build.py | b23~b26은 2026-11-27 |

## 4장 (04-mujoco-basics)

2026-11-24에 더했습니다. 4장 교재 예제 b01~b24, 강사 보충 예제 v01~v05, 테스트 세 파일, 한글 이름 도우미 5개를 옮길 때 쓴 이름입니다. 위 3장 표와 같은 한국어 이름은 같은 영어 이름으로 옮겼습니다(`모델` → `model`, `데이터` → `data`, `그림` → `fig`, `칸` → `ax`, `목표` → `target`, `시작` → `start`, `이름` → `name`, `깔끔` → `clean`). 뜻이 달라 다르게 옮긴 것은 "뜻이 다른 것" 표에 따로 적었습니다.

### 모듈 이름 (4장)

| 한국어 | 영어 | 쓰인 곳 |
|---|---|---|
| 팔장면 | `arm_scene` | v01 v03 b22 b23 b24 |
| 그림도구 | `frame_tools` | b11 b12 b24 |
| 회전도구 | `rotation_tools` (3장 영문판과 같은 내용) | b13 b22 |
| 쿼터니언도구 | `quaternion_tools` | gyro_data, b17 |
| 자이로데이터 | `gyro_data` | b17 |

### 함수 (4장)

| 한국어 | 영어 | 쓰인 곳 |
|---|---|---|
| 손끝_계산 | `tip_position` | arm_scene, b22 b23 |
| 프레임격자 | `frame_grid` | frame_tools, b11 b12 b24 |
| 축각_쿼터니언 | `axis_angle_quaternion` | quaternion_tools |
| 곱 | `quat_multiply` | quaternion_tools, gyro_data, b17 |
| 켤레 | `conjugate` | quaternion_tools |
| 벡터_돌리기 | `rotate_vector` | quaternion_tools |
| 사이각 | `angle_between` | quaternion_tools, b17 |
| 정규화 | `normalize` | quaternion_tools |
| 각속도 (함수) | `angular_velocity` | gyro_data |
| 증분_쿼터니언 | `incremental_quaternion` | gyro_data, b17 |
| 참_자세 | `true_orientation` | gyro_data |
| 읽기 | `read_sensor` | b16 |
| 응답 | `response` | b15 |
| 실시간_배수 | `realtime_factor` | b21 |
| 상자와_닿은_것 | `geoms_touching_block` | b24 |
| 장면_만들기 | `make_scene` | v01 v02, test_v01 test_v02 |
| 제어 | `control` | v01, test_v01 |
| 창_없이_실행 | `run_headless` | v01 |
| 창으로_실행 | `run_with_viewer` | v01 |
| 제어_루프 | `control_loop` | v02, test_v02 |
| 그래프_저장 | `save_plot` | v02 |
| 뼈대_실행 | `run_skeleton` | v03, test_v03_v05 |
| 처짐_재기 | `measure_sag` | v04, test_v03_v05 |
| 공_위치 | `ball_position` | v05, test_v03_v05 |
| 놓고_진행 | `release_and_step` | v05, test_v03_v05 |
| _진행 (테스트 도우미) | `_advance` | test_v01 |

### 테스트 함수 (4장)

| 한국어 | 영어 |
|---|---|
| test_진자_초기상태, test_진자_1초뒤_교안과_같다, test_팔_제어_목표, test_팔_상자_떨어뜨리기 | `test_pendulum_initial_state`, `test_pendulum_after_1s_matches_textbook`, `test_arm_control_target`, `test_arm_drops_box` |
| test_장면_구성, test_처음_토크는_크다, test_2초뒤_각도_처짐, test_2초뒤_토크는_무게_토크, test_kp_키우면_덜_처진다 | `test_scene_setup`, `test_initial_torque_is_large`, `test_sag_after_2s`, `test_torque_after_2s_equals_weight_torque`, `test_larger_kp_sags_less` |
| test_v03_뼈대_출력, test_v04_관절만_처진다, test_v04_액추에이터는_버틴다, test_v05_진자_숫자 | `test_v03_skeleton_output`, `test_v04_joints_only_sag`, `test_v04_actuators_hold`, `test_v05_pendulum_numbers` |

### 상수 (4장)

| 한국어 | 영어 | 쓰인 곳 |
|---|---|---|
| 팔_높이 | `ARM_HEIGHT` | arm_scene |
| L1, L2, XML | `L1`, `L2`, `XML` (그대로) | arm_scene, v02 |
| 진자_XML | `PENDULUM_XML` | v01 |
| 틀, 액추 | `TEMPLATE`, `ACTUATORS` | v04 |
| 주기 | `PERIOD` | gyro_data |
| 시간 (자이로 측정 시각 배열) | `TIMES` | gyro_data |
| 초당_프레임 | `FPS` | b12 |

### 변수와 인자 (4장)

| 한국어 | 영어 | 쓰인 곳 |
|---|---|---|
| 가, 나 (MjData 두 판) | `data_a`, `data_b` | b03 |
| 렌더러 | `renderer` | b11 b12 b24 v04 |
| 앞, 비스듬히 | `front`, `oblique` | b11 |
| 자유 (자유 카메라) | `free_camera` | b11 |
| 카메라 | `camera` | v04 |
| 제목, 제목들 | `title`, `titles` | frame_tools, b11 b15 |
| 프레임, 프레임들 | `frame`, `frames` | frame_tools, b12 b24 |
| 행, 열 | `rows`, `cols` | frame_tools |
| 높이, 너비 (사진 크기) | `height`, `width` | frame_tools |
| 파일 | `filename` | frame_tools, v02 |
| 시각 (기록 목록), 시각들 | `times` | b10 b12 b15 b18 b19 b23 v02 |
| 고른_번호 | `picked` | b12 |
| 그림들 (PIL 그림 목록) | `images` | b12 |
| 사진들 | `images` (3장과 같음) | v04 |
| 사진 (인자: 사진도 찍을지) | `snapshots` | v04 |
| 높이 (높이 기록 목록) | `heights` | b10 b18 |
| 높이_차이_mm, 속도_차이 | `height_error_mm`, `velocity_error` | b08 |
| 기울기_도, θ | `slope_deg`, `theta` | b09 |
| 아래쪽, 법선 | `downhill`, `normal` | b09 |
| 마찰 | `friction` | b09 |
| 간_거리 | `distance` | b09 |
| 식_가속도 | `formula_accel` | b09 |
| 경우들 | `cases` | b10 |
| 처음_닿음, 다시_뜬_높이 | `first_contact`, `rebound_height` | b10 |
| 문 | `door` | b13 |
| 손잡이_방, 손잡이_문, 직접 | `knob_in_room`, `knob_in_door`, `by_hand` | b13 |
| 막대 (XML 조각) | `rod` | b14 |
| 각도, 속도 (qpos, qvel 배열) | `angles`, `velocities` | b14 |
| 설정 | `settings` | b15 |
| 목표_도 | `target_deg` | b15 v02 |
| 시간 (응답을 기록할 길이) | `duration` | b15 |
| 그냥, 감쇠 | `undamped`, `damped` | b15 |
| 언제, 전 | `when`, `before` | b17 |
| 각속도 (자이로 값), 각속도_값 | `omega` | b17, gyro_data |
| 힘, 합 | `force`, `total` | b18 |
| 수직력 | `normal_forces` | b18 |
| 이름1, 이름2 | `name1`, `name2` | b18 |
| 가장_큰, 무게 | `peak`, `weight` | b18 |
| 위, 아래 (그림 칸) | `top`, `bottom` | b18 |
| 고유_각진동수 | `omega_n` | b19 |
| 위치 | `positions` (b19 기록 목록), `position` (v05 공 위치 하나) | b19 v05 |
| 칸들 | `axes` | frame_tools, b15 b19 |
| 적분기, 경고 | `integrator`, `n_warnings` | b20 |
| 걸음_수, 걸음 | `n_steps` | b21, v05 |
| 진자 (XML 글자) | `pendulum` | b21 |
| 상자들, 상자_장면 | `boxes`, `boxes_scene` | b21 |
| 어깨 (어깨 액추에이터) | `shoulder` | b22 |
| 어깨_도, 팔꿈치_도 | `shoulder_deg`, `elbow_deg` | b22 b23 |
| 어깨, 팔꿈치 (함수 인자, rad) | `shoulder`, `elbow` | arm_scene |
| 시뮬, 식 | `simulated`, `formula` | b22 |
| 받침 | `base` | b23 |
| 목표들_도 | `targets_deg` | b23 |
| 머무는_시간 | `hold_time` | b23 |
| 손끝 | `tips` (b23 기록 목록), `tip` (v03) | b23 v03 |
| 관절_도, 관절 | `joints_deg` | b23 v03 |
| 목표_손끝, 오차_mm | `target_tip`, `error_mm` | b23 |
| 상자 (상자 geom 번호) | `block_id` | b24 |
| 바닥_탁자 | `floor_and_table` | b24 |
| 짝들, 짝 | `pairs`, `pair` | b24 |
| 사건 | `events` | b24 |
| 찍을_시각 | `snapshot_times` | b24 |
| 비율 | `ratio` | b24 v01 |
| 닿은_것 | `touching` | b24 |
| 팔 (인자: 팔 장면인지) | `arm` | v01, test_v01 |
| 초 (인자: 시뮬레이션 시간) | `seconds` | v01 v02 v03 v04, 테스트 |
| 뷰어, 남은 | `viewer`, `remaining` | v01 |
| 파서, 인자 | `parser`, `args` | v01 v02 v04 |
| 각도 (지금 각도 하나) | `angle` | v02 v05 |
| 각속도 (지역 변수) | `angular_velocity` | v02 |
| 오차 | `error` | v02 |
| 각도들, 토크들 | `angles_deg`, `torques` | v02 |
| 기록 | `record` | v02, test_v02 |
| 왼, 오 | `left`, `right` | v02 |
| 명령 | `command` | v03 |
| 모터 (인자: 액추에이터를 달지) | `motors` | v04, test_v03_v05 |
| 결과 | `result` | v04, gyro_data |
| 처음_도 | `start_deg` (3장과 같음) | v05 |
| 회전벡터, 각 | `rotation_vector`, `angle` | gyro_data |
| 세분, 작은_간격 | `subdivisions`, `small_dt` | gyro_data |
| 축, 반각 | `axis`, `half_angle` | quaternion_tools |
| 순허수, 내적 | `pure`, `dot` | quaternion_tools |
| 종류, 관절 | `kind`, `joint` | b04 |
| 약함, 셈 | `weak`, `strong` | test_v02 |
| 무게_토크 | `weight_torque` | test_v02 |
| 상자 (테스트의 상자 위치) | `box` | test_v01 |

### 뜻이 다른 것 (4장)

| 한국어 | 영어 | 까닭 |
|---|---|---|
| 간격 | `timestep` (b08 b17), `dt` (gyro_data의 인자, 3장과 같음) | b08, b17에서는 시뮬레이션 한 걸음 시간(`model.opt.timestep`)이라 MuJoCo 이름을 따랐습니다 |
| 목표 | `t_end` (b14 b16) | 이 두 파일의 `목표`는 "여기까지 진행할 시각"입니다 |
| 끝 | `end` (b04의 qpos 칸 끝), `t_end` (b23의 끝 시각) | 쓰임이 달라 나눴습니다 |
| 목표_도 | `target_deg` (b15 v02), `targets_deg` (v03) | v03에서는 두 관절 목표를 묶은 튜플이라 복수형으로 썼습니다 |
| 번호 | `body_id` (b13) | `mj_name2id`가 돌려주는 몸체 번호입니다. 3장 b08의 `index`와 쓰임이 다릅니다 |
| tip_position | arm_scene의 함수(`손끝_계산`) | 3장에서는 지역 변수 `손끝_위치`의 영어 이름이었습니다. 폴더가 달라 겹치지 않습니다 |
| 깔끔 | `clean` | 4장 노트 0절의 대응표는 `tidy`였지만 3장 영문판 `rotation_tools.clean`에 맞췄습니다 |

### XML 안의 이름과 그 밖의 문자열 (4장)

| 한국어 | 영어 | 쓰인 곳 |
|---|---|---|
| 얼음 (default class와 geom 이름) | `ice` | b06 |
| 바닥, 나무, 나무상자, 얼음상자 | `floor`, `wood`, `wood_box`, `ice_box` | b06 |
| 격자 (texture), 바닥재 (material) | `grid`, `floor_mat` | b06 b11 b12 v04 arm_scene |
| 상자, 공, 막대, 스티로폼, 쇠공 (body) | `box`, `ball`, `rod`, `foam_box`, `steel_ball` | b05 |
| 문, 서랍, 눈알, 주사위, 선반 (body) | `door`, `drawer`, `eyeball`, `die`, `shelf` | b04 |
| 경첩, 레일, 구관절, 자유 (joint) | `hinge`, `rail`, `ball_joint`, `free` | b04 |
| 가속도, 자이로, 접촉, 상자위치, 어깨각도, 어깨속도 (sensor) | `accel`, `gyro`, `touch`, `box_pos`, `shoulder_angle`, `shoulder_vel` | b16 |
| 팔 (body), 어깨모터 (motor) | `arm`, `shoulder_motor` | v02 |
| 모델 이름: 첫 장면, 평면 2관절 팔, 진자, 제어 루프 | `first scene`, `planar 2-joint arm`, `pendulum`, `control loop` | b02, arm_scene, v01, v02 |
| XML 틀의 자리 표시: {간격}, {설정}, {적분기}, {액추} | `{timestep}`, `{settings}`, `{integrator}`, `{actuators}` | b08, b15, b20, v04 |
| 사건 사전의 키: "팔", "바닥" | `"arm"`, `"floor"` | b24 |
| 기록 사전의 키: "시각", "각도_도", "토크" | `"time"`, `"angle_deg"`, `"torque"` | v02, test_v02 |
| 명령행 옵션 --그림 | `--image` | v04 |
| 경우들의 이름: 기본값, 덜 감쇠, 스프링 직접 | `default`, `less damping`, `direct spring` | b10 |
| 언제의 값: 걸음 전, 걸음 뒤 | `before step`, `after step` | b17 |
| v04 출력 이름: 관절만, 액추에이터 | `joints only`, `actuators` | v04 |

### 강의 코드 실험실 키트 (lab/)

2026-11-26에 더했습니다. 강의 코드 실험실 사본(zip)의 한국어 키와 화면 낱말을 `robotics/lab/`의 영문 코드와 데이터로 옮길 때 쓴 이름입니다. 실험 장면 b10, b15, b19의 변수 이름은 각 장의 영문판(위 표)을 따릅니다.

| 한국어 | 영어 | 쓰인 곳 |
|---|---|---|
| 기록기 (recorder.py) | `recorder` | lab/recorder.py |
| 실행 결과의 키: 작업, 오류의 마지막 줄, 종료코드, 건너뜀, 걸린시간, 그림, 기록 | `job`, `reason`, `exit_code`, `reason` (건너뛴 까닭), `seconds`, `figures`, `recording` | gen_lab.py, data/lessons.json |
| 기록의 키: 장면, 모델, 생략, 메시, 프레임, 함수 | `scenes`, `models`, `skipped`, `meshes`, `frames`, `funcs` | recorder.py, data/rec |
| 목차의 키: 과정, 장, 폴더, 차시, 이름, 책, 파일, 제목, 절, 경로, 있음, 장면 | `course`, `title` (장), `folder`, `lab_session`, `label`, `book`, `file`, `title`, `book_section`, `path`, `present`, `scene` | gen_lab.py, data/lessons.json |
| 실행 상태: 정상, 실패, 건너뜀, 시간 초과, 실험 장면(기록 없음), 사본에 없음 | `ok`, `failed`, `skipped`, `timeout`, `none`, `missing` | data/lessons.json, embed.py |
| 재생(replay), 강의실 실행 기록(class run) | `mountReplay`, `"source": "class run"` | player.js, data/rec |
| 실시간 실험 장면(live scene) | `LabKit.scenes`, `.lab-scene` | scenes/, embed.py |
| 재생 막대: 재생, 일시정지, 빠르기, 처음 시점 | `createTimeline`: `play`, `pause`, `speed`, `goHome` | engine.js |
| 숫자 바꾸기 칸(슬라이더) | `slider` | engine.js |
| 실험실 블록의 예제 제목, 책의 절, 블록 안의 순서, 실패 까닭 문장 (2026-11-27, lab:ch4) | `titles`, `sections`, `order`, `reasons` | lab/embed.py `Kit`, ch4/page/build.py |
| 사이트 폴더를 통째로 띄워 점검하기 (2026-11-27, lab:ch4) | `--serve` | lab/check_lab_page.js |
| 재생 전체가 화면에 들어오게 카메라 맞추기, 맞출 때 보는 시점 수, 빼는 먼 자리 (2026-11-27, lab:ch4:check) | `fit(visit)`, `FIT_SAMPLES`, `FIT_LIMIT` | lab/engine.js, lab/player.js |

## 5장 (05-ros2-basics)

2026-11-24에 더했습니다. 5장 예제(수업 판, 커밋 `5503f20`)의 파이썬 29개, 셸 20개, PowerShell 1개를 옮길 때 쓴 이름입니다. 파일 이름 대응표는 `05-ros2-basics/README.md`에 있습니다. ROS 안의 이름(노드, 토픽, 서비스, 액션, 파라미터, 패키지)은 원래 영어라 그대로입니다. 위 표와 같은 한국어 이름은 같은 영어 이름으로 옮겼습니다(`이름` → `name`, `그림` → `fig`, `주기` → `period`). 뜻이 달라 다르게 옮긴 것은 "뜻이 다른 것 (5장)" 표에 적었습니다.

### 모듈과 클래스 (5장)

| 한국어 | 영어 | 쓰인 곳 |
|---|---|---|
| 점로봇 (모듈) | `pointbot` (패키지 안에서는 `point_robot.pointbot`) | move_server, sensor_node, simulator_node, extra |
| 첫노드 | `FirstNode` | first_node |
| 배터리발행 | `BatteryPublisher` | battery_publisher |
| 배터리감시 | `BatteryMonitor` | battery_monitor |
| 모터드라이버 | `MotorDriver` | motor_server |
| 속도제한 | `SpeedLimiter` | speed_limiter |
| 한몸로봇 | `OneBodyRobot` | b15 |
| 이동서버 | `MoveServer` | move_server |
| 위치센서 | `PositionSensor` | sensor_node |
| 판단 | `Judge` | judge_node |
| 시뮬레이터 | `Simulator` | simulator_node |
| 배터리로그 | `BatteryLogger` | log_node |

### 함수와 메서드 (5장)

| 한국어 | 영어 | 쓰인 곳 |
|---|---|---|
| 박자_세기 | `count_beat` | first_node |
| 보내기 (배터리) | `send` | battery_publisher |
| 받기 | `on_voltage` | battery_monitor |
| 실험 | `experiment` | b11 |
| 기다리기 | `spin_a_while` | b12 |
| 요청_처리 | `handle_request` | motor_server |
| 바꾸기_전_검사 | `validate_parameters` | speed_limiter |
| 모터, 카메라 (콜백) | `motor`, `camera` | b15 |
| 재기 (실행기 측정) | `measure` | b15 |
| 속도_제한 | `limit_speed` | pointbot |
| 움직이기 | `move` | pointbot |
| 위치_재기 | `measure_position` | pointbot |
| 목표_검사 | `check_goal` | move_server |
| 실행 | `execute` | move_server |
| 보내기 (액션 목표) | `send_goal` | move_client |
| 피드백_받기 | `on_feedback` | move_client |
| 재기 (센서) | `measure` | sensor_node, log_node |
| 판단하기 | `decide` | judge_node |
| 지금_시각 | `now_ns` | simulator_node |
| 위치_알리기 | `publish_position` | simulator_node |
| 멈췄으면_다시_알리기 | `republish_if_stalled` | simulator_node |
| 명령_받기 | `on_command` | simulator_node |
| 끝내기 | `finish` | simulator_node |
| 실수_인자 | `float_arg` | point_robot_launch |
| 읽기 | `read_bag` | bag_view |
| 로그_보기 | `show_logs` | bag_view |
| 명령들 | `commands` | bag_view |
| 비교 | `compare` | bag_view |
| 록스텝_돌리기 | `run_lockstep` | extra/lockstep_replay |
| 세_숫자 | `three_numbers` | extra/lockstep_replay |
| p제어_오차 | `p_control_error` | extra/extra_calcs |
| p제어_성격 | `p_control_character` | extra/extra_calcs |
| float32_보내기 | `float32_round_trip` | extra/extra_calcs |
| executor_흉내 | `executor_sim` | extra/extra_calcs |
| 큐_남은_것 | `queue_leftover` | extra/extra_calcs |
| 연결되나 | `connects` | extra/extra_calcs |
| 뒤에서 (셸 함수) | `run_bg` | book_env.sh, b08 b10 b13 b14 b18 b19 b20 b25 b26 |
| 패키지_만들기 (셸 함수) | `make_package` | make_package.sh, b18 b20 b21 b22 b25 |

### 상수 (5장)

| 한국어 | 영어 | 쓰인 곳 |
|---|---|---|
| 모터_주기 | `MOTOR_PERIOD` | b01 |
| 카메라_처리_시간 | `CAMERA_PROCESS_TIME` | b01 |
| 경고_전압 | `WARN_VOLTAGE` | battery_monitor, log_node |
| 믿음, 최선 | `RELIABLE`, `BEST_EFFORT` | b11 |
| 안전_한계 | `SAFETY_LIMIT` | speed_limiter |
| 최대_속도 | `MAX_SPEED` | pointbot |
| 주기, 이득 | `PERIOD`, `GAIN` | move_server (b23은 `PERIOD`) |
| 최대_거리 | `MAX_DISTANCE` | move_server |
| 허용_오차 | `TOLERANCE` | move_server |
| 목표 (b23) | `GOAL` | b23 |
| 시작_전압 | `START_VOLTAGE` | log_node |
| 줄어듦 | `DROP_PER_READING` | log_node |
| 위험_전압 | `CRITICAL_VOLTAGE` | log_node |
| 잴_횟수 | `READINGS` | log_node |
| 경고_간격 | `WARN_INTERVAL` | log_node |
| 수준_이름 | `LEVEL_NAMES` | bag_view |
| 신뢰성_등급 | `RELIABILITY_RANK` | extra/extra_calcs |

### 변수와 인자 (5장)

| 한국어 | 영어 | 쓰인 곳 |
|---|---|---|
| 시각 (b01) | `t` | b01 |
| 명령_시각들, 간격들 | `command_times`, `gaps` | b01, b15 |
| 사진_번호, 오류 | `photo_number`, `error` | b01 |
| 박자, 타이머 | `beat`, `timer` | first_node |
| 노드 | `node` | 여러 파일 |
| 발행자 | `publisher` | 여러 파일 |
| 메시지 | `msg` | 여러 파일 |
| 보낸_수 | `sent_count` | battery_publisher |
| 속도 | `velocity` | b06, int_field_publish, judge_node, simulator_node |
| 전압 | `voltage` | b06, log_node |
| 토픽 | `topic` | b09, b11, bag_view |
| 발행_쪽, 구독_쪽 | `pub_side`, `sub_side` | b11 |
| 받은 | `received` | b11, b12 |
| 사건, 정보 | `events`, `info` | b11 |
| 번호, 프로파일 | `number`, `profile` | b11 |
| 깊이 | `depth` | b12 |
| 게시판, 판, 지속성 | `bulletin_board`, `edition`, `durability` | b12 |
| 켜짐 | `enabled` | motor_server |
| 요청, 응답 | `request`, `response` | motor_server, motor_switch |
| 클라이언트, 켜기, 미래 | `client`, `enable`, `future` | motor_switch, move_client |
| 바뀔_것들, 최대 | `params`, `max_speed` | speed_limiter |
| 무리_나누기, 모터_무리, 카메라_무리 | `split_groups`, `motor_group`, `camera_group` | b15 |
| 모터_시각들, 실행기, 끝 | `motor_times`, `executor`, `end_time` | b15 |
| 지금, 늦음 | `now`, `delay` | b17 |
| 시계_노드, 시계_발행자, 제어_노드 | `clock_node`, `clock_publisher`, `control_node` | b16 |
| 걸음 | `step` | b16, move_server, simulator_node, lockstep_replay |
| 걸음_수 | `num_steps` | simulator_node, lockstep_replay, extra_calcs |
| 위치, 속도_명령 | `position`, `velocity_command` | pointbot |
| 생성기, 미끄러짐, 잡음 | `rng`, `slip`, `noise` | pointbot, sensor_node, simulator_node, lockstep_replay |
| 크기, 이동 | `magnitude`, `step` | pointbot |
| 덜_감, 옆_비율, 왼쪽 | `travel_ratio`, `side_ratio`, `left` | pointbot |
| 목표_핸들, 핸들 | `goal_handle` | move_server, move_client |
| 거리, 남은 | `distance`, `remaining` | move_server, b23 |
| 취소_시점, 피드백_수, 결과_미래, 결과 | `cancel_after`, `feedback_count`, `result_future`, `result` | move_client |
| 노드들, 로봇 | `nodes`, `robot` | battery_launch |
| 씨앗 | `seed` | sensor_node, lockstep_replay |
| 진짜, 잰_위치, 잰 | `true_msg`, `measured_xy`, `measured` | sensor_node |
| 명령 | `command` | judge_node, simulator_node |
| 기록_파일, 시작_대기, 만든_시각 | `record_file`, `start_wait`, `created_at` | simulator_node |
| 경로, 지난_걸음 | `path`, `last_step` | simulator_node, b23, lockstep_replay |
| 그림, 왼쪽, 오른쪽, 색, 시간 | `fig`, `left`, `right`, `color`, `t` | b23 |
| 횟수, 로거 | `count`, `logger` | log_node |
| 폴더, 읽개, 타입, 바이트 | `folder`, `reader`, `types`, `data` | bag_view |
| 처음, 다시, 짝, 차이 | `first`, `again`, `pairs`, `max_diff` | bag_view |
| 시각_ns, 센서_생성기, 미끄럼_생성기 | `stamp_ns`, `sensor_rng`, `slip_rng` | lockstep_replay |
| 초, 끝, 평균, 최대 | `second`, `end`, `mean`, `peak` | lockstep_replay |
| 공비, 처음_오차 | `ratio`, `initial_error` | extra_calcs |
| 스레드_수, 그룹_나눔, 칸, 단계 | `num_threads`, `split_groups`, `tick`, `tick_index` | extra_calcs |
| 다음_모터, 다음_카메라, 카메라_끝 | `next_motor`, `next_camera`, `camera_end` | extra_calcs |
| 카메라_도는_중, 모터_막힘 | `camera_running`, `motor_blocked` | extra_calcs |
| 큐, 보낸_것들 | `queue`, `sent` | extra_calcs |

### 뜻이 다른 것 (5장)

| 한국어 | 5장 영어 | 다른 장 | 까닭 |
|---|---|---|---|
| 목표 | `goal` | 4장 `target` | ROS 액션의 `Goal`, 판단 노드의 `goal` 파라미터와 맞췄습니다 |
| 칸 (extra_calcs) | `tick` | 4장 `ax` | 여기서는 1ms 시간 칸입니다. 4장의 칸은 그림 칸입니다 |
| 이동 (pointbot) | `step` (한 주기의 이동 벡터) | | 함수 안 지역 변수입니다. 걸음 번호 `step`과 다른 파일에 있습니다 |
| 시각 (b01) | `t` | | 걸린 시간을 더해 세는 시계입니다 |

### 출력과 데이터 문자열 (5장)

| 한국어 | 영어 | 쓰인 곳 |
|---|---|---|
| 셸 명령 인자 로그, 비교 | `logs`, `compare` | bag_view, b25, b26 |
| 로그 "마지막 위치" | `Last position` (b22가 이 글자로 grep) | simulator_node, b22 |
| 메시지 내용 지도 1판, 지도 2판 | `map v1`, `map v2` | b12 |
| 시험 값 배터리감시, 배터리 | 그대로 둠(한글 이름이 거절되는 것을 보이는 값) | b09 |
| 임시 경로 /tmp/구독.txt 등 | `/tmp/monitor.txt` 등, 표는 `05-ros2-basics/README.md` | 셸 스크립트 |

### 5장 페이지 빌드와 실험실 블록 (2026-11-27, lab:ch5)

5장 페이지(`ch5/page`)에 슬라이드 내용과 강의 코드 실험실 블록을 넣을 때 새로 붙인 이름입니다. 교재 코드의 이름이 아니라서 네 칸 표로 적습니다(`ch5/page/build.py`의 용어집 읽기는 이 절의 세 칸 표만 읽습니다). 6장 페이지와 같은 이름은 그대로 썼습니다.

| 한국어 | 영어 | 쓰인 곳 | 비고 |
|---|---|---|---|
| 차시 학습 목표, 차시 정리 상자 | `SESSION_BOXES`, `box session`, `session-19`, `session-19-summary` | ch5/page/build.py, content/add, style.css | 차시 표지 쪽과 정리 쪽에서 옮김(6장 페이지와 같은 모양) |
| 슬라이드에서 더한 글과 그 자리 | `ADD_AT`, `SECTION_ADDS`, `read_add`, `with_additions` | ch5/page/build.py | (차시, 노트 절 제목의 앞부분)이나 절 id로 자리를 정함 |
| 다시 그린 슬라이드 그림, 3일차 전체 구조 | `sfig`, `day-map`, `box-topic`, `box-ask` | content/add/fig-day-map.html, style.css | 토픽 칸과 서비스·액션 칸의 클래스는 이 페이지에서 더함 |
| 교안 쪽 상자, 교안 부록 B, 교안의 용어 줄에만 있는 낱말 | `box slide`, `slide-06`, `slide-26`, `slide-32`, `appendix-b`, `terms-slides` | content/add | |
| 차시의 수업일, 그 출처 | `session_dates`, `COURSE_DATA`, `DECK_ID`, `SESSION_DATE_NOTES` | ch5/page/build.py | `course-index/data.json`의 슬라이드 차시 날짜를 읽음 |
| 코드 블록의 앵커 | `code_id`, `code-<파일 이름>` | ch5/page/build.py | 실험실 블록의 파일 이름 링크가 가는 곳 |
| 실험실 블록의 배치, 제목, 책의 절 | `LAB_MOVES`, `LAB_TITLES`, `LAB_SECTIONS`, `lab_kit`, `lab_rel` | ch5/page/build.py | 키는 `lessons.json`의 앵커. 실행하지 않은 까닭은 `group_skipped`로 블록마다 한 문장 |

## 6장 (06-urdf)

2026-11-26에 더했습니다. 6장 예제(수업 판, 커밋 `cf9b115`)의 파이썬 36개, 셸 5개, PowerShell 1개, URDF·xacro 4개와 28차시 보강 폴더의 파이썬 8개를 옮길 때 쓴 이름입니다. 파일 이름 대응표는 `06-urdf/README.md`에 있습니다. URDF와 ROS 안의 이름(링크, 관절, 토픽, 좌표계, 노드)은 원래 영어라 그대로입니다. 위 표와 같은 한국어 이름은 같은 영어 이름으로 옮겼습니다(`깔끔` → `clean`, `순기구학` → `forward_kinematics`, `모델` → `model`, `그림` → `fig`, `칸` → `ax`, `목표` → `target`). 뜻이 달라 다르게 옮긴 것은 "뜻이 다른 것 (6장)" 표에 적었습니다. 강사의 그림·계산 도구(`revised/`의 그림 도구 둘과 `supplement28/`)에 원래 있던 짧은 ASCII 이름(`m`, `d`, `jid`, `tau`, `W`, `H`, `Rz`, `Tz` 같은 것)은 바꾸지 않았습니다.

### 모듈, 클래스, 폴더 (6장)

| 한국어 | 영어 | 쓰인 곳 |
|---|---|---|
| 회전도구 | `rotation_tools` (3장 영문판과 같은 내용) | b09 b13 b15 b16 b24 lab24 lab26 |
| 팔도구 | `arm_tools` (3장 영문판과 같은 내용) | urdf_kinematics, arm_urdf, b09 b13 b16, revised/make_figures |
| urdf기구학 | `urdf_kinematics` | b09 b11 b22 b24 lab24 lab28, revised/make_figures |
| 팔URDF | `arm_urdf` | b09 b11 b21 |
| tf도구 | `tf_tools` | b05 b13 b15 b16 b18 b19 b22 lab24 lab26 lab28 |
| 마이코봇URDF | `mycobot_urdf` | b24 b25, revised/make_figures |
| 팔보기.launch | `arm_view.launch` | b14 |
| 팔연결 (클래스) | `ArmClient` (노드 이름 `arm_client`는 그대로) | tf_tools |
| 두관절팔.urdf | `two_link_arm.urdf` | b02 b03 b06 b07 b08 b12 b15 b18 lab24 lab25 lab26, revised/make_figures, make_figures2 |
| 예제팔.urdf.xacro | `example_arm.urdf.xacro` | b10 b11 b13 b16 b18 b19 lab26, arm_view.launch |
| 세관절팔.urdf.xacro | `three_joint_arm.urdf.xacro` | b22 lab28, revised/make_figures |
| 개정 (폴더) | `revised` | b00, README |
| 로봇 기초 5일차 28보강 코드 (폴더) | `supplement28` | README |
| 그림_만들기, 그림_만들기2, 그림_만들기_28 | `make_figures`, `make_figures2`, `make_figures_28` | revised, supplement28 |
| 그림_dh, 그림_dh_단계, 그림_ik_단계 | `fig_dh`, `fig_dh_steps`, `fig_ik_steps` | supplement28 |
| 렌더_28, so101_토크, so101_계산, mycobot_메시변환 | `render_28`, `so101_torque`, `so101_calc`, `mycobot_mesh_convert` | supplement28 |

### 함수와 메서드 (6장)

| 한국어 | 영어 | 쓰인 곳 |
|---|---|---|
| 상태_발행기 | `state_publisher` | tf_tools와 이를 쓰는 파일 |
| 연결 | `connect` | tf_tools와 이를 쓰는 파일 |
| 행렬로 | `to_matrix` | tf_tools, b15 |
| 관절_보내기 (메서드) | `send_joints` | tf_tools, b13 b15 b16 b18 b19 b22 lab26 lab28 |
| 변환 (tf도구의 메서드) | `lookup` | tf_tools, b05 b13 b16 b19 b22 lab24 lab26 lab28 |
| 원점_변환 | `origin_transform` | urdf_kinematics |
| 관절_움직임 | `joint_motion` | urdf_kinematics |
| URDF_순기구학 | `urdf_forward_kinematics` | urdf_kinematics와 이를 쓰는 파일 |
| 원기둥_관성 | `cylinder_inertia` | b06, arm_urdf |
| 링크, 관절 (URDF 조각을 만드는 함수) | `link`, `joint` | arm_urdf |
| URDF (URDF 글을 만드는 함수) | `URDF` (그대로, 3장 `MJCF`처럼) | arm_urdf, mycobot_urdf |
| DH_한_줄 | `dh_row` | mycobot_urdf, revised/make_figures |
| DH_순기구학 | `dh_forward_kinematics` | mycobot_urdf, b24 |
| 다음_원점 | `next_origin` | mycobot_urdf |
| 일초_뒤 | `after_one_second` | lab25_host |
| 변환_메시지 | `transform_msg` | b17 lab27 |
| 역기구학 | `inverse_kinematics` (3장과 같음) | b22 lab28, revised/make_figures |
| 저장 | `save` | revised/make_figures, make_figures2, supplement28/make_figures_28 |
| 축_그리기 | `draw_axes` | revised/make_figures, make_figures2 |
| 시간_기록, 궤적 | `time_record`, `trajectory` | revised/make_figures |
| 막대, 좌표축 | `bar`, `frame_axes` | revised/make_figures2 |
| 첫_접촉, 위팔_위에서 | `first_contact`, `upper_arm_from_above` | revised/make_figures2 |
| 막대_3d, 원_3d | `rod_3d`, `circle_3d` | revised/make_figures2 |
| 이름표 (함수), 공식_사진 | `label`, `official_photos` | supplement28/make_figures_28 |
| 사슬 (함수) | `chain` | supplement28/fig_dh |
| 방향 (함수) | `direction` | supplement28/fig_dh_steps, fig_ik_steps |
| 그리기, 호, 바탕 | `draw`, `arc`, `background` | supplement28/fig_dh_steps (draw), fig_ik_steps (arc, background) |

### 상수 (6장)

| 한국어 | 영어 | 쓰인 곳 |
|---|---|---|
| 여기 | `HERE` | tf_tools와 이를 쓰는 파일, revised/make_figures |
| 반지름, 선밀도 (팔URDF) | `RADIUS`, `LINEAR_DENSITY` | arm_urdf |
| 링크둘, 실수들 | `TWO_LINKS`, `MISTAKES` | b04 |
| 어깨_높이 | `SHOULDER_HEIGHT` | b22 lab28 |
| DH_표, 표 (그림 도구) | `DH_TABLE` | mycobot_urdf, revised/make_figures, supplement28/fig_dh, fig_dh_steps |
| 한계_도 | `LIMITS_DEG` | mycobot_urdf, b24 |
| xacro_파일 | `XACRO_FILE` | arm_view.launch |
| 원본 (예제 파일이 있는 폴더) | `SOURCE` | revised/make_figures |
| 출력 (그림 폴더) | `OUT_DIR` | 그림 도구 전부 |
| 청록, 노랑, 회색, 글자, 연청록 | `TEAL`, `YELLOW`, `GRAY`, `TEXT`, `LIGHT_TEAL` | 그림 도구 전부 |
| 빨강, 초록, 파랑, 연 | `RED`, `GREEN`, `BLUE`, `LIGHT` | 그림 도구 |
| 기둥 | `PILLAR` | revised/make_figures2 |

### 변수와 인자 (6장)

| 한국어 | 영어 | 쓰인 곳 |
|---|---|---|
| 글 | `text` | b01 b07 b08 b09 b24 lab25, revised/make_figures |
| urdf_글, xacro_글 | `urdf_text`, `xacro_text` | tf_tools lab25 revised/make_figures2 (urdf_text), b11 (xacro_text) |
| 원래_글, 빠뜨린_글 | `original_text`, `no_axis_text` | lab24 |
| 원문 | `original_text` | revised/make_figures2 |
| 로봇, 관절, 링크 | `robot`, `joint`, `link` | 여러 파일 |
| 가진것 | `present` | b03 |
| 질량, 줄 | `mass`, `line` | b03 |
| 범위 (b03, 관절 한계) | `limits_deg` | b03 |
| 폴더, 파일 (임시 URDF 경로) | `folder`, `path` | b04 lab24 |
| 설명, 본문 (b04) | `label`, `body` | b04 |
| 결과, 첫_오류, 뿌리 | `result`, `first_error`, `root` | b04 lab24 b18 |
| 파이썬 (b04의 판정) | `parser_verdict` | b04 |
| 오류 | `error` | b04 b17 b18 |
| 롤, 피치, 요 | `roll`, `pitch`, `yaw` | b05 lab24 |
| 정적_발행, R_명령줄, 후보 | `static_pub`, `R_cli`, `candidates` | b05 |
| 앞, 뒤 (lab24의 글 조각) | `head`, `tail` | lab24 |
| 원래, 빠뜨림 (lab24) | `original`, `no_axis` | lab24 |
| 각도 (lab24의 관절값 사전) | `angles` | lab24 |
| 모양 (b06의 collision 치수) | `geometry` | b06 |
| 관성, 길이축, 옆축 | `inertia`, `axial`, `transverse` | b06 |
| 모델2, 모델3, 설정, 빠뜨림 (b07) | `model2`, `model3`, `settings`, `stripped` | b07 |
| 위팔 (b07의 몸체) | `upper_arm` | b07 |
| 경우들, 내용 | `cases`, `content` | b08 lab25 |
| 어깨, 팔꿈치, 토크 | `shoulder`, `elbow`, `torque` | b08 lab25 |
| 무거운_아래팔 | `heavy_forearm` | lab25 |
| 관절각 | `q` | b09 b13 b16 |
| 값들 | `values` | b09 |
| 생성기, 최대_차이 | `rng`, `max_diff` | b09 b13 b24 |
| 가, 나 (b11의 두 판) | `from_xacro`, `from_python` | b11 |
| j가, j나 | `j_xacro`, `j_python` | b11 |
| 관성_차이 | `inertia_diff` | b11 |
| l (b11의 반복 변수) | `link` (E741 이름을 바꿈) | b11 |
| 관절_이름, 좌표계_이름 | `joint_names`, `frame_names` | b13 b16 b19 b22 b24 lab26 lab28 |
| 시각 | `stamp` | tf_tools와 이를 쓰는 파일 |
| T_바닥_손끝, T_손끝_바닥 | `T_base_tip`, `T_tip_base` | b13 b15 |
| 나무, 사슬 | `tree`, `chain` | b13 |
| 메시지 | `msg` | tf_tools, b15 b17 lab27 |
| 점_손끝, 점_바닥 | `point_tip`, `point_base` | b15 |
| 카메라_설치, T_손목_카메라 | `camera_mount`, `T_wrist_camera` | b16 |
| 컵_카메라, T_바닥_카메라, 직접 | `cup_camera`, `T_base_camera`, `direct` | b16 (direct는 b22 lab28도) |
| 관절각_도 | `q_deg` | b16 b21 |
| 부모, 자식, 초, 요_도 | `parent`, `child`, `sec`, `yaw_deg` | b17 lab27 |
| 버퍼, 최신, 경고 | `buffer`, `latest`, `warning` | b17 lab27 (buffer), b17 (latest), b18 (warning) |
| 파일 (파라미터 임시 파일) | `param_file` | tf_tools b18 |
| 설정, 명령, 프로세스 (tf도구) | `settings`, `command`, `process` | tf_tools |
| 발행기, 버퍼, 듣개 (팔연결의 속성) | `publisher`, `buffer`, `listener` | tf_tools, b13 b15 b18 |
| 마감, 지금 | `deadline`, `now` | tf_tools |
| 이름들, 각들, 확인 (관절_보내기의 인자) | `names`, `angles`, `check_frames` | tf_tools, b18 |
| 기준, 대상 (변환의 인자) | `target`, `source` | tf_tools |
| 노드 | `node` | tf_tools |
| 행렬들, 이름들 | `matrices`, `names` | b19 b20, revised/make_figures |
| 칸들, 나무 (b20의 그림 칸) | `grid`, `tree_ax` | b20 |
| 설명 (b20의 관절 글) | `label` | b20 |
| 원점들, 열, 색 | `origins`, `col`, `color` | b20 b22 b23 lab28 |
| 설계, 모양 (b21) | `spec`, `geom` | b21 |
| 카메라, 사진들, 그리개 | `camera`, `images`, `renderer` | b21 |
| 가로, 세로 | `horizontal`, `vertical` | b22 lab28, revised/make_figures, supplement28/fig_ik_steps |
| 각 (원의 매개변수) | `phase` | b22 lab28 |
| 목표, 목표들 | `target`, `targets` | b22 lab28, revised/make_figures, supplement28/fig_ik_steps |
| 기록, 손끝_tf, 행 | `records`, `tip_tf`, `row` | b22 b23 lab28 |
| 범위 (b22의 허리 각도 범위) | `pan_range` | b22 lab28 |
| 반지름, xacro_인자 | `radius`, `xacro_args` | lab28 |
| 벗어남, 도 | `off_target`, `deg` | lab28 |
| 파일 (lab28의 CSV 이름) | `filename` | lab28 |
| 관절각 (b23, 도 단위 배열) | `q_deg` | b23 |
| 손끝 (b23의 걸음별 손끝) | `tips` | b23, revised/make_figures |
| 위, 관절 (b23의 그림 칸) | `top`, `joint_ax` | b23 |
| 이름, 도 (b24의 자세 목록) | `label`, `deg` | b24 |
| 아래, 위 (관절 한계) | `lower`, `upper` | b24 mycobot_urdf |
| θ, α | `theta`, `alpha` | mycobot_urdf |
| cθ, sθ, cα, sα | `ct`, `st`, `ca`, `sa` | mycobot_urdf |
| 각도, 오프셋 | `angle`, `offset` | mycobot_urdf, revised/make_figures |
| 줄들 | `lines` | arm_urdf mycobot_urdf |
| 길이들, 부분들, 가운데 | `lengths`, `parts`, `center` | arm_urdf |
| 옆 (팔URDF의 관성) | `transverse` | arm_urdf |
| 길이, 자세, 손끝 (lab26) | `length`, `pose`, `tip` | lab26 |
| 단계, 제목 | `steps`, `title` | 그림 도구 |
| 흐림 (축_그리기의 인자) | `faded` | revised/make_figures |
| 경우, 선 | `cases`, `style` | revised/make_figures |
| 토크들, 끝 (1초 뒤 각도 목록) | `torques`, `final` | revised/make_figures |
| 보간, 값 | `slerp`, `value` | revised/make_figures |
| 점들 | `points` | revised/make_figures (F9) |
| 최대 (닿는 가로 거리), 밖 | `reach`, `outside` | revised/make_figures |
| 팔꿈치, 손끝 (그림의 점) | `elbow_point`, `tip_point` | revised/make_figures, supplement28/fig_ik_steps |
| 좌표계, 위치 (F11 이름표 자리) | `frames`, `label_offset` | revised/make_figures |
| 흐림 (투명도 값) | `alpha` | revised/make_figures2 (F13) |
| 칸정보, 설명, 결과, 방향 | `panel_info`, `note`, `result`, `direction` | revised/make_figures2 (F15) |
| 각_원래, 각_작게 | `angle_original`, `angle_smaller` | revised/make_figures2 |
| 번, 두께, 속 | `idx`, `thickness`, `inset` | revised/make_figures2 |
| 각_도, 투명, 테두리 | `angle_deg`, `alpha`, `edge` | revised/make_figures2 |
| 앞, 옆, 꼭짓점 | `forward`, `side`, `corners` | revised/make_figures2 |
| 대상, 글, 글자리 (이름표의 인자) | `point`, `text`, `text_pos` | supplement28/make_figures_28 |
| 점 (화면 좌표 사전) | `points` | supplement28/make_figures_28 |
| 이름, 질량, 거리, 기여 (F20) | `names`, `masses`, `distances`, `contributions` | supplement28/make_figures_28 |
| 위, 아래, 왼, 색들 (F20) | `top`, `bottom`, `left`, `bar_colors` | supplement28/make_figures_28 |
| 제목, 중심, 퍼짐 (F19) | `title`, `center`, `spread` | supplement28/make_figures_28 |
| 일, 연 (F21) | `events`, `year` | supplement28/make_figures_28 |
| 색 (링크 색 목록) | `colors` | supplement28/render_28 |
| 방식 | `convention` | supplement28/fig_dh |
| 왼, 오 (fig_dh의 그림 칸) | `left`, `right` | supplement28/fig_dh |
| 칸들, 파일 (그리기의 인자) | `panels`, `filename` | supplement28/fig_dh_steps |
| 길, 전, 줄, 종류 | `path`, `before`, `row`, `kind` | supplement28/fig_dh_steps |
| 설명, 이름표, 굵기 | `explanation`, `label`, `width` | supplement28/fig_dh_steps |
| γ, β | `gamma`, `beta` | supplement28/fig_ik_steps |
| 연장, 번호 | `extension`, `number` | supplement28/fig_ik_steps |

### 뜻이 다른 것 (6장)

| 한국어 | 6장 영어 | 다른 장 | 까닭 |
|---|---|---|---|
| 변환 | `lookup` (tf_tools의 메서드) | 3장 `transform` (arm_tools의 함수) | tf도구의 `변환`은 tf2에 묻는 메서드입니다. 6장에서도 arm_tools의 `변환`은 `transform`입니다 |
| 범위 | `limits_deg` (b03), `pan_range` (b22 lab28) | | b03은 URDF의 관절 한계, b22는 실제로 돈 허리 각도의 최솟값과 최댓값입니다 |
| 각 | `phase` (b22 lab28), `angle` (b09 b11의 반복 변수) | 3장 `angle` | b22의 `각`은 원 위의 위치를 정하는 매개변수입니다 |
| 관절각 | `q` (rad), `q_deg` (b23) | | b23의 `관절각`은 도 단위로 바꾼 배열입니다 |
| 손끝 | `tip` (lab26의 위치 하나), `tips` (b23의 걸음별 배열), `tip_point` (그림 도구의 점) | 3장 `tip` | 쓰임에 따라 나눴습니다 |
| 설명 | `label` (b04 b20), `note` (make_figures2), `explanation` (fig_dh_steps) | | b04는 실수의 이름, b20은 관절 글, 그림 도구는 칸 아래 설명 글입니다 |
| 흐림 | `faded` (make_figures, 참/거짓 인자), `alpha` (make_figures2, 투명도 값) | | 한쪽은 부모 축을 그릴지, 한쪽은 matplotlib의 투명도입니다 |
| 파일 | `path` (b04 lab24), `param_file` (tf_tools b18), `filename` (lab28 fig_dh_steps) | 4장 `filename` | 임시 URDF 경로, 열린 파라미터 파일, 저장할 파일 이름으로 쓰임이 다릅니다 |
| 끝 | `end` (urdf_kinematics의 인자, make_figures2), `final` (make_figures F4) | 3장 `end`, `done` | F4의 `끝`은 1초 뒤 각도들입니다 |
| 이름표 | `label` (make_figures_28의 함수, fig_dh_steps의 변수) | | 다른 파일입니다 |
| 방향 | `direction` (fig_dh_steps fig_ik_steps의 함수, make_figures2의 변수) | | 다른 파일입니다 |
| 원문, 원래_글 | `original_text` | | 둘 다 두관절팔.urdf의 원래 글입니다 |

### XML, 출력, 데이터 문자열 (6장)

| 한국어 | 영어 | 쓰인 곳 |
|---|---|---|
| XML 주석(2행, 매크로 앞, 줄 끝) | 영어로 옮김. 2행 주석 맨 앞에 "English rewrite of 원본 주소"를 붙임 | two_link_arm.urdf, example_arm.urdf.xacro, three_joint_arm.urdf.xacro, revised/three_joint_arm.urdf.xacro |
| tf2 authority 값 "실험", "실습" | `"experiment"`, `"lab"` | b17, lab27 |
| echo 문구 "--- 노드 ---" 등 | `--- nodes ---` 등 | b10 b12 |
| 단계 종류 값 "θ", "α" | `"theta"`, `"alpha"` (그림의 이름표는 "offset", "α") | supplement28/fig_dh_steps |
| 방식 값 "표준", "수정" | `"standard"`, `"modified"` | supplement28/fig_dh |
| 그림 파일 이름 f1_rpy_단계.png 등 | `f1_rpy_steps.png` 등, 표는 `06-urdf/README.md` | 그림 도구 |
| 출력 단위 N·m, 도, → | `Nm`, `deg`, `->` (그림 속 글자는 `N·m`, `°`, `→`를 그대로 씀) | 출력 문구 |
| 원 숫자 ①~⑥ | `(1)`~`(6)` | 그림 도구 |

### 6장 페이지 빌드와 실험실 블록 (2026-11-27, lab:ch6)

6장 페이지(`ch6/page`)에 슬라이드 내용과 강의 코드 실험실 블록을 넣을 때 새로 붙인 이름입니다. 교재 코드의 이름이 아니라서 네 칸 표로 적습니다(`ch6/page/build.py`의 용어집 읽기는 이 절의 세 칸 표만 읽습니다).

| 한국어 | 영어 | 쓰인 곳 | 비고 |
|---|---|---|---|
| 차시 학습 목표, 차시 정리 상자 | `SESSION_BOXES`, `box session`, `session-24`, `session-24-summary` | ch6/page/build.py, content/add, style.css | 차시 표지 쪽과 정리 쪽에서 옮김(3장 페이지와 같은 모양) |
| 슬라이드에서 더한 글과 그 자리 | `ADD_AT`, `SECTION_ADDS`, `read_add`, `with_additions` | ch6/page/build.py | (차시, 노트 절 제목의 앞부분)이나 절 id로 자리를 정함 |
| 다시 그린 슬라이드 그림, 5일차 전체 구조 | `sfig`, `day-map` | content/add/fig-day-map.html, style.css | 4장 페이지와 같은 클래스 |
| 보강 교안 13~17쪽 상자, 교안 용어 사전에만 있는 낱말 | `box slide`, `arms-compare`, `terms-slides` | content/add | |
| 코드 블록의 앵커 | `code_id`, `code-<파일 이름>` | ch6/page/build.py, page.js | 실험실 블록의 파일 이름 링크가 가는 곳 |
| 실험실 블록의 배치, 제목, 책의 절, 실패 까닭 | `LAB_MOVES`, `LAB_TITLES`, `LAB_SECTIONS`, `LAB_REASONS`, `lab_kit` | ch6/page/build.py | 키는 `lessons.json`의 앵커 |
| 실행하지 않은 예제의 까닭을 블록마다 한 문장으로 | `group_skipped`, `ROS_MODULES`, `WORDS["skipped_ros"]` | lab/embed.py | `Kit(..., group_skipped=True)`. 기본값은 예전과 같음 |

## 7장 (07-hardware)

2026-11-26에 더했습니다. 7장 예제(수업 판, 로봇 과정 저장소에 커밋되지 않은 작업 폴더의 파일)의 파이썬 48개(본 폴더 43개, `revised/` 5개)를 옮길 때 쓴 이름입니다. 파일 이름 대응표는 `07-hardware/README.md`에 있습니다. 노트(`../ch7/notes.md` 0절)의 "영어 이름 대응표"를 따랐고, 다르게 옮긴 것은 표의 "비고" 칸과 이 절 맨 아래 "노트 대응표와 다른 것 (7장)"에 적었습니다. Feetech 레지스터 상수는 Feetech와 LeRobot의 레지스터 이름을 대문자로 쓴 것입니다. 위 장들과 같은 한국어 이름은 같은 영어 이름으로 옮겼습니다(`그림` → `fig`, `칸` → `ax`, `목표` → `target`, `생성기` → `rng`, `각도_도` → `angle_deg`, `시간` → `times`). 뜻이 달라 다르게 옮긴 것은 "뜻이 다른 것 (7장)" 표에 적었습니다. 원래 영어였던 이름(관절 이름 `shoulder_pan` 등, pymycobot 함수 이름, `b23` 가짜 팔의 인자 `id`, `degree`, `speed`, 짧은 이름 `t`, `k`, `i`, `j`, `u`, `a`, `r`, `v`)은 그대로입니다.

이 절의 이름 표는 열이 넷입니다(한국어, 영어, 쓰인 곳, 비고). 4~6장 페이지의 `build.py`는 자기 장의 머리글부터 파일 끝까지 읽으면서 칸이 셋인 줄을 모두 이름 줄로 씁니다. 7장 줄이 칸 셋이면 4~6장 페이지를 다시 만들 때 7장 이름이 그 장의 코드 블록에 섞여 들어갑니다(2026-11-26에 세 빌드의 사본으로 확인: 4장 10줄, 5장 6줄, 6장 41줄). 칸을 넷으로 해서 그 빌드들이 7장 줄을 건너뛰게 했습니다. 쓰인 곳의 `b16`, `lab24a`, `revised`는 `07-hardware/` 안의 파일입니다.

### 모듈, 클래스, 폴더 (7장)

| 한국어 | 영어 | 쓰인 곳 | 비고 |
|---|---|---|---|
| 페테크 | `feetech` | 여러 파일 | 불러올 때 `ft` |
| 가짜서보 (모듈) | `fake_servo` | virtual_arm b12 b14 b16 b17 lab23a lab23c lab24a lab24b revised | |
| 서보통신 | `servo_bus` | virtual_arm b12 b14 b16 b17 b21 lab23a lab23c lab24a lab24b lab25a revised | |
| 가상팔 | `virtual_arm` | b19 b20 b21 lab25a lab25b revised | |
| 궤적 | `trajectory` | b20 b21 lab25a lab25b revised | |
| 마이코봇프로토콜 | `mycobot_protocol` | b22 | 불러올 때 `mc` |
| 첫연결 (모듈과 함수) | `first_connection` | first_connection b23 | |
| 개정 (폴더) | `revised` | README | |
| 가상시계 | `VirtualClock` | fake_servo virtual_arm b12 b14 b16 b17 lab23a lab23c lab24a lab24b revised | |
| 가짜서보 (클래스) | `FakeServo` | fake_servo virtual_arm b12 b14 b16 b17 lab23a lab23c lab24a lab24b revised | |
| 가짜버스 | `FakeBus` | fake_servo virtual_arm b12 b14 b16 b17 lab23a lab23c lab24a lab24b revised | |
| 서보버스 | `ServoBus` | servo_bus virtual_arm b12 b14 b16 b17 lab23a lab23c lab24a lab24b revised | |
| 통신실패 | `CommError` | servo_bus b17 b21 lab24b lab25a revised | |
| 패킷오류 | `PacketError` | feetech servo_bus b11 b22 | |
| 프레임오류 | `FrameError` | mycobot_protocol | |
| 가짜팔 | `FakeArm` | b23 | |

### 함수와 메서드 (7장)

| 한국어 | 영어 | 쓰인 곳 | 비고 |
|---|---|---|---|
| 체크섬 | `checksum` | feetech | |
| 명령_패킷 | `instruction_packet` | feetech fake_servo servo_bus b10 b14 lab22 | |
| 응답_풀기 | `parse_status` | feetech servo_bus b10 b11 b22 lab22 | 서보의 응답은 Feetech 문서의 상태 패킷(status packet) |
| 값_바이트 | `encode_value` | feetech fake_servo servo_bus b10 b14 lab22 | |
| 바이트_값 | `decode_value` | feetech fake_servo servo_bus b10 b11 lab22 | |
| 진행 (가상시계의 메서드) | `advance` | fake_servo b12 b14 b16 b20 b21 lab23a lab23c lab24a lab25a lab25b revised | |
| 읽기, 쓰기 (가짜서보의 메서드) | `read`, `write` | fake_servo | 레지스터 메모리를 읽고 씀 |
| 현재_갱신 | `update_present` | fake_servo | |
| 움직이기 | `step` | fake_servo | |
| 손으로_돌리기 | `turn_by_hand` | fake_servo virtual_arm b14 | |
| _돌기, _처리, _답 | `_serve`, `_handle`, `_reply` | fake_servo | |
| 따라잡기 | `catch_up` | fake_servo | |
| _받기, _주고받기 | `_receive`, `_transact` | servo_bus | |
| 핑 | `ping` | servo_bus b12 b19 lab23a lab23c | |
| 읽기, 쓰기 (서보버스의 메서드) | `read`, `write` | servo_bus virtual_arm b12 b14 b16 b17 b19 b20 b21 lab23a lab23c lab24a lab24b lab25a lab25b revised | 패킷으로 버스를 읽고 씀 |
| 함께_쓰기, 함께_읽기 | `sync_write`, `sync_read` | servo_bus virtual_arm b16 b19 b20 b21 lab24a lab25a lab25b revised | |
| 펄스_폭 | `pulse_width` | b04 lab21c | |
| 전송_시간_us | `transfer_time_us` | b07 | |
| 보기 | `show` | b10 | |
| 통과하나 | `passes` | b11 | |
| 라디안_눈금, 눈금_라디안 | `rad_to_ticks`, `ticks_to_rad` | b13 | |
| 레지스터_읽기 | `read_registers` | b18 lab24c | |
| 돌리기 | `run` | b21 lab25a revised | |
| 프레임 | `frame` | mycobot_protocol b22 | |
| 각도_바이트, 각도_풀기 | `angles_to_bytes`, `bytes_to_angles` | mycobot_protocol b22 | |
| 각도_보내기_프레임, 그리퍼_프레임 | `send_angles_frame`, `gripper_frame` | mycobot_protocol b22 | |
| 풀기 | `parse_frame` | mycobot_protocol b22 | |
| 각도_읽기 (첫연결의 함수) | `read_angles` | first_connection | |
| _실제_눈금 | `_actual_ticks` | virtual_arm | |
| 만들기 | `make` | virtual_arm b19 b20 b21 lab25a lab25b revised | |
| 참_각도 | `true_angles` | virtual_arm b20 b21 lab25a lab25b revised | |
| 손으로_두기 | `place_by_hand` | virtual_arm | |
| 보정하기 | `calibrate` | virtual_arm b19 b20 b21 lab25a lab25b revised | |
| 각도_눈금, 눈금_각도 | `angles_to_ticks`, `ticks_to_angles` | virtual_arm b19 b20 b21 lab25a lab25b revised | |
| _부드럽게 | `_smooth` | trajectory | |
| 목표_자세 | `target_pose` | trajectory b20 b21 lab25a lab25b revised | |

### 상수 (7장)

| 한국어 | 영어 | 쓰인 곳 | 비고 |
|---|---|---|---|
| PING, READ, WRITE, SYNC_READ, SYNC_WRITE | `PING`, `READ`, `WRITE`, `SYNC_READ`, `SYNC_WRITE` | feetech fake_servo servo_bus b10 b14 lab22 | 원래 영어라 그대로 |
| 방송_ID | `BROADCAST_ID` | feetech servo_bus b10 | |
| 모델번호, 아이디 | `MODEL_NUMBER`, `ID` | feetech fake_servo b12 b19 lab23a lab23c | `ID`는 feetech와 fake_servo만 |
| 최소_위치, 최대_위치 | `MIN_POSITION_LIMIT`, `MAX_POSITION_LIMIT` | feetech fake_servo virtual_arm b14 b19 | |
| 영점_보정 | `HOMING_OFFSET` | feetech fake_servo virtual_arm b14 b19 lab22 | |
| 토크_켜기 | `TORQUE_ENABLE` | feetech fake_servo virtual_arm b12 b14 b16 b20 b21 lab23a lab23c lab24a lab25a lab25b revised | |
| 목표_위치 | `GOAL_POSITION` | feetech fake_servo b10 b12 b14 b16 b20 b21 lab22 lab23a lab23c lab24a lab25a lab25b revised | |
| 잠금 | `LOCK` | feetech | 정의만 있고 쓰는 곳 없음 |
| 현재_위치 | `PRESENT_POSITION` | feetech fake_servo virtual_arm b10 b11 b12 b14 b16 b17 b19 b20 b21 lab22 lab23a lab23c lab24a lab24b lab25a lab25b revised | |
| 부호_비트 | `SIGN_BITS` | feetech | |
| 물리_간격 | `PHYSICS_DT` | fake_servo | |
| 머리, 꼬리 (myCobot 프레임) | `HEADER`, `FOOTER` | mycobot_protocol | |
| 각도_읽기 (명령 번호) | `GET_ANGLES` | mycobot_protocol b22 | |
| 각도_보내기, 멈추기 | `SEND_ANGLES`, `STOP` | mycobot_protocol b22 | |
| 그리퍼_읽기, 그리퍼_보내기 | `GET_GRIPPER_VALUE`, `SET_GRIPPER_VALUE` | mycobot_protocol | |
| 관절 (첫연결) | `JOINT` | first_connection | |
| 움직일_도, 빠르기, 기다림_초 | `STEP_DEG`, `SPEED`, `WAIT_S` | first_connection | |
| 한계_도, 읽기_시도 | `LIMIT_DEG`, `READ_ATTEMPTS` | first_connection | |
| 관절들, 아이디들, 방향들 | `JOINT_NAMES`, `IDS`, `DIRECTIONS` | virtual_arm b19 b20 b21 lab25a lab25b revised | b20 b21 lab25a lab25b는 `IDS = virtual_arm.IDS`로도 씀 |
| 도_눈금 | `TICKS_PER_DEG` | virtual_arm b16 lab24a revised | |
| 쉬는_자세, 준비_자세 | `REST_POSE`, `READY_POSE` | virtual_arm trajectory | |
| _조립_가운데, _관절_범위 | `_ASSEMBLED_CENTER`, `_JOINT_RANGE_DEG` | virtual_arm | |
| 주기_ms, 최소_폭_ms, 최대_폭_ms, 각도_범위_도 | `PERIOD_MS`, `MIN_WIDTH_MS`, `MAX_WIDTH_MS`, `ANGLE_RANGE_DEG` | b04 lab21c | 노트 대응표는 소문자 |
| 비트_per_바이트 | `BITS_PER_BYTE` | b07 | |
| 한바퀴, 가운데 | `TICKS_PER_TURN`, `CENTER` | b13 | |
| 관절_가운데_실제 | `JOINT_CENTER_ACTUAL` | b14 | |
| 눈금_각도_도, 팔_길이 | `DEG_PER_TICK`, `ARM_LENGTH` | b15 lab23b | |
| 주기 | `PERIOD` | b16 b20 b21 lab24a lab25a lab25b revised | |
| 한계_눈금 | `LIMIT_TICKS` | b16 lab24a revised | |
| 감시_한계 | `WATCHDOG_LIMIT` | b21 lab25a revised | |
| _감도, _기울기, _참_가속도 | `_SENSITIVITY`, `_TILT`, `_TRUE_ACCEL` | b18 lab24c | |
| pymycobot이_보낸_것 | `PYMYCOBOT_SENT` | b22 | |

### 변수와 인자 (7장)

| 한국어 | 영어 | 쓰인 곳 | 비고 |
|---|---|---|---|
| 각도_rad | `angle_rad` | b01 b13 | |
| 눈금 | `ticks` | b01 b08 b13 | |
| 몸통 | `body` | b01 feetech | |
| 패킷 | `packet` | b01 b10 b11 feetech fake_servo servo_bus | |
| 전압 | `voltage` | b02 b06 lab21a lab21d | |
| 평소_전류, 정지_전류 | `idle_current`, `stall_current` | b02 lab21a | |
| 서보_수 | `servo_count` | b02 b07 lab21a | |
| 어댑터_전류, 버티는_서보 | `adapter_current`, `servos_held` | b02 lab21a | |
| 용량_mAh, 평균_전류_mA | `capacity_mah`, `mean_current_ma` | b02 lab21a | |
| 어댑터_전압, 전선_저항 | `adapter_voltage`, `wire_resistance` | b03 lab21b | |
| 컴퓨터_최저_전압, 남은_전압 | `computer_min_voltage`, `end_voltage` | b03 lab21b | |
| 전류, 상태 | `current`, `status` | b03 lab21b | |
| 각도_도 | `angle_deg` | b04 b13 lab21c virtual_arm | |
| 각도 (각도 하나) | `angle` | b04 b05 lab21c revised | |
| 폭 | `width` | b04 b05 lab21c revised | |
| 시간_ms, 신호 | `time_ms`, `signal` | b05 revised | |
| 그림, 칸들, 칸 | `fig`, `axes`, `ax` | b05 b16 b20 b21 lab24a lab25a lab25b revised | |
| 전원, PWM_주파수 | `supply`, `pwm_frequency` | b06 lab21d | 노트 표는 `PWM_FREQUENCY` |
| 속도_상수, 시간_상수 | `speed_constant`, `time_constant` | b06 lab21d fake_servo lab23a | |
| 간격 | `dt` | b06 lab21d fake_servo | |
| 듀티, 켜짐, 끝 | `duty`, `on`, `tail` | b06 lab21d | |
| 속도 (회전 속도) | `speed` | b06 b21 lab21d lab25a fake_servo revised | |
| 기록 | `history` | b06 b14 b16 lab21d lab24a revised | |
| 바이트_수, 바이트 | `n_bytes` | b07 | |
| 보드레이트 | `baudrate` | b07 servo_bus | |
| 따로따로, 함께 | `separate`, `synced` | b07 | |
| 이름 (반복 변수, 포트 이름) | `name` | b07 b09 b10 b19 b20 lab25b revised | |
| 시간 (b07의 전송 시간) | `duration_us` | b07 | |
| 부호_크기, 이의_보수 | `sign_magnitude`, `twos_complement` | b08 | |
| 주, 부 | `master_fd`, `slave_fd` | b09 revised | |
| _주, _부 | `_master_fd`, `_slave_fd` | fake_servo | |
| 포트 | `port` | b09 servo_bus revised | |
| 시험들, 기대 | `tests`, `expected` | b10 b22 | |
| 응답 | `reply` | b10 b11 fake_servo | |
| 서보_id, 서보_ids | `servo_id`, `servo_ids` | feetech fake_servo servo_bus b10 lab22 | |
| 오류 (오류 바이트, 예외) | `error` | b10 b22 lab22 | |
| 데이터 | `data` | feetech fake_servo servo_bus mycobot_protocol b10 b22 | |
| 매개변수, 인자 | `params` | feetech fake_servo servo_bus lab22 | |
| 명령 (Feetech) | `instruction` | feetech fake_servo | |
| 레지스터, 값 | `register`, `value` | feetech fake_servo servo_bus mycobot_protocol b18 lab24c | |
| 비트 | `bit` | feetech b11 | |
| 놓친, 자리, 깨진 | `missed`, `pos`, `corrupted` | b11 | |
| 바뀐, 상쇄 | `swapped`, `offsetting` | b11 | |
| 지금, 버스들, 초 | `now`, `buses`, `seconds` | fake_servo | |
| 메모리 | `memory` | fake_servo | |
| 실제_위치, 최대_속도 (가짜서보) | `actual_position`, `max_speed` | fake_servo virtual_arm b12 b14 b16 lab23a lab23c lab24a revised | |
| 주소, 크기 | `address`, `size` | fake_servo | |
| 목표, 남은 (움직이기 안) | `goal`, `remaining` | fake_servo | |
| 서보들 | `servos` | fake_servo virtual_arm | |
| 시계, 가짜, 버스 | `clock`, `fake`, `bus` | fake_servo virtual_arm b12 b14 b16 b17 b19 b20 b21 lab23a lab23c lab24a lab24b lab25a lab25b revised | |
| 손실률, 깨짐률, 끊김, 씨앗 | `loss_rate`, `corrupt_rate`, `outage`, `seed` | fake_servo b17 b21 lab24b lab25a revised | |
| 생성기, 주사위 | `rng`, `dice` | fake_servo | |
| 포트_이름 | `port_name` | fake_servo virtual_arm b12 b14 b16 b17 lab23a lab23c lab24a lab24b revised | |
| _잠금, _받은, 길이 | `_lock`, `_received`, `length` | fake_servo | |
| 속도, 시간_한계, 재시도 (서보버스의 인자) | `baudrate`, `timeout`, `retries` | servo_bus virtual_arm b12 b14 b16 b17 lab23a lab23c lab24a lab24b revised | |
| 통계 | `stats` | servo_bus b17 b20 b21 lab24b lab25a lab25b revised | |
| 머리, 나머지, 응답_id | `head`, `rest`, `reply_id` | servo_bus | |
| 답들, 답, 값들 | `replies`, `reply`, `values` | servo_bus b22 | |
| 단계 | `step` | b12 lab23a lab23c | |
| 방향, 되돌림 | `direction`, `back` | b13 | |
| 각도들 | `angles` | b13 mycobot_protocol | |
| 오차_도 | `error_deg` | b13 | |
| 서보 | `servo` | b14 fake_servo | |
| 읽은, 읽음 | `reading` | b14 b20 b21 lab25a lab25b virtual_arm revised | |
| 영점 | `offset` | b14 b19 | |
| 실제 | `actual` | b14 | |
| 최소, 최대 | `lo`, `hi` | b14 b19 virtual_arm | |
| 음수_영점 | `negative_offset_packet` | b14 | |
| 어긋난_눈금, 각도_오차 | `offset_error_ticks`, `angle_error` | b15 lab23b | |
| 현재 | `present` | b16 lab24a revised | |
| 원하는_1_2, 제한된, 원하는_3 | `desired_12`, `limited`, `desired_3` | b16 lab24a revised | |
| 시간 (시각 배열) | `times` | b16 b20 b21 lab24a lab25a lab25b revised | |
| 이름 (출력 머리말, 그래프 범례) | `label` | b16 b21 lab24a lab25a revised | |
| 열, 도착 | `col`, `arrival` | b16 lab24a revised | |
| 최대_속도 (b16의 지역 변수) | `peak_speed` | b16 lab24a revised | |
| ω, 뒤 | `omega`, `late` | b16 lab24a revised | |
| 사인, 코사인 | `a_sin`, `a_cos` | b16 lab24a revised | |
| 제목 | `title` | b16 lab24a revised | |
| 재시도 (반복 변수), 실패 | `retries`, `failures` | b17 lab24b | |
| 원본, 가속도 | `raw`, `accel` | b18 lab24c | |
| 롤, 피치 | `roll`, `pitch` | b18 lab24c | |
| 시작, 개수 | `start`, `count` | b18 lab24c | |
| _메모리 | `_memory` | b18 lab24c | |
| 찾은, 지금 (b19) | `found`, `now_deg` | b19 | |
| 목표, 목표들 | `target`, `targets` | b20 lab25b first_connection revised | |
| 읽은들, 참들 | `readings`, `truths` | b20 b21 lab25a lab25b revised | |
| 따라가기_오차, 오차 | `tracking_error`, `error` | b20 lab25b revised | |
| 감시견 | `watchdog` | b21 lab25a revised | |
| 마지막_성공, 멈춘_시각 | `last_ok`, `stopped_at` | b21 lab25a revised | |
| 실패_주기 | `failed_cycles` | b21 lab25a revised | |
| 부름, 만든, 우리가_만든_것 | `call`, `made`, `ours` | b22 | |
| 명령 (myCobot), 망가진 | `command`, `damaged` | mycobot_protocol b22 | |
| 받음, 각 | `received`, `angle` | mycobot_protocol | |
| 빠르기 (인자) | `speed` | mycobot_protocol | |
| 팔, 처음 | `arm`, `initial` | first_connection b23 | |
| 묻기, 기다림 | `ask`, `wait` | first_connection b23 | |
| 각도 (관절 여섯 개의 목록) | `angles` | first_connection b23 | |
| 읽은_수, 말 | `read_count`, `message` | b23 | |
| 오류 (만들기의 키워드 인자 묶음) | `faults` | virtual_arm | |
| 각도들_도, 비율, 범위 | `angles_deg`, `fraction`, `joint_range` | virtual_arm | |
| 자세 | `pose` | trajectory | |

### 뜻이 다른 것 (7장)

| 한국어 | 7장 영어 | 다른 장 | 까닭 |
|---|---|---|---|
| 속도 | `speed` (b06 b21, fake_servo의 지역 변수), `baudrate` (ServoBus의 인자) | 3장 `velocity` | 서보버스의 `속도`는 통신 속도(보드레이트)이고, 나머지는 회전 속도입니다 |
| 최대_속도 | `max_speed` (FakeServo의 인자, 눈금/초), `peak_speed` (b16, 도/초) | | 가짜 서보의 속도 한계와 그래프에서 잰 가장 빠른 속도입니다 |
| 각도_읽기 | `GET_ANGLES` (mycobot_protocol의 명령 번호), `read_angles` (first_connection의 함수) | | 같은 한국어 이름이 파일마다 다른 것을 가리킵니다 |
| 읽기, 쓰기 | `read`, `write` | | 가짜서보에서는 레지스터 메모리를, 서보버스에서는 패킷으로 버스를 읽고 씁니다. 클래스가 달라 영어 이름이 같아도 겹치지 않습니다 |
| 명령 | `instruction` (feetech fake_servo), `command` (mycobot_protocol b22) | | Feetech 쪽은 instruction, myCobot 쪽은 command라고 부릅니다 |
| 오류 | `error` (b10 b22 lab22), `faults` (virtual_arm의 `make(**faults)`) | | 응답의 오류 바이트와 예외는 `error`이고, 손실률이나 깨짐률처럼 선의 결함을 넘기는 키워드 인자 묶음은 `faults`입니다 |
| 이름 | `name` (b07 b09 b10 b19 b20), `label` (b16 b21) | 3장 `name` | b16, b21의 `이름`은 출력 머리말과 그래프 범례의 글입니다 |
| 각도 | `angle` (b04 b05, mycobot_protocol의 `각`), `angles` (first_connection b23) | | 첫연결과 b23의 `각도`는 관절 여섯 개의 목록입니다 |
| 시간 | `times` (b16 b20 b21), `duration_us` (b07) | 3장 `times` | b07의 `시간`은 전송 시간 하나(마이크로초)입니다 |
| 영점 | `offset` (b14 b19) | 3장 `q_zero` | 7장의 영점은 영점 보정 값(눈금)입니다 |
| 칸들 | `axes` | 6장 `grid` (b20) | matplotlib의 관례 이름을 따랐습니다(노트 대응표와 같음) |
| 매개변수, 인자 | `params` | | 둘 다 패킷의 매개변수 바이트입니다 |

### 출력과 데이터 문자열 (7장)

| 한국어 | 영어 | 쓰인 곳 | 비고 |
|---|---|---|---|
| 통계 키 "시간 초과", "체크섬 오류" | `"timeout"`, `"checksum error"` | servo_bus b17 b20 b21 lab24b lab25a lab25b revised | 사전을 그대로 찍는 예제가 있음 |
| 예외 문구 "머리가 틀렸다", "체크섬이 틀렸다" | `"bad header"`, `"bad checksum"` | feetech b22 | b22가 "bad checksum"을 찍음 |
| 예외 문구 "다른 서보의 응답" | `"a reply from another servo"` | servo_bus | |
| 예외 문구 "모양이 틀렸다" | `"bad shape"` | mycobot_protocol | |
| 판정 "같음", "다름" | `"same"`, `"different"` | b22 | |
| 출력 머리 "[보냄]" | `"[sent]"` | b23 | |
| "감시견 켬", "감시견 끔" | `"watchdog on"`, `"watchdog off"` | b21 lab25a revised | |
| 출력 단위 도, μs, →, ← | `deg`, `us`, `->`, `<-` | 출력 문구 | 그림 속 글자는 °와 →를 그대로 씀 |
| 2의 보수 (출력 문구) | `2's complement` | b08 | 숫자 2를 남김 |
| 그림 파일 이름 | `pwm_servo.png` 등 7개 | b05 b16 b20 b21 lab24a lab25a lab25b revised | 원래 영어라 그대로 |

### 노트 대응표와 다른 것 (7장)

- `주기_ms`, `최소_폭_ms`, `최대_폭_ms`, `각도_범위_도`(b04, lab21c): 노트의 표와 코드 조각은 소문자(`period_ms` 등)입니다. `pulse_width` 함수 안에서 읽는 고정값이라 2일차 영문판의 규칙(함수 안에서 읽는 고정값은 대문자 상수)에 따라 `PERIOD_MS`, `MIN_WIDTH_MS`, `MAX_WIDTH_MS`, `ANGLE_RANGE_DEG`로 썼습니다.
- `PWM_주파수`(b06, lab21d): 노트의 표는 `PWM_FREQUENCY`, 노트의 코드 조각은 `pwm_frequency`입니다. 함수가 없는 파일이라 같은 묶음의 `supply`, `speed_constant`처럼 소문자 `pwm_frequency`로 썼습니다.
- 노트의 표에 없던 이름은 위 표에 있습니다. `인자` → `params`, `명령`(fake_servo) → `instruction`, `초` → `seconds`, `주소`/`크기` → `address`/`size`, `남은` → `remaining`, `길이` → `length`, `값들`/`답들` → `values`/`replies`, `바이트`(b07) → `n_bytes`, `시간`(b07) → `duration_us`, `오류`(만들기의 `**`) → `faults`, `범위`(가상팔) → `joint_range`, `ω` → `omega`, `제목` → `title`, `자세`(궤적) → `pose`, `서보`(b14) → `servo`, `각`(마이코봇프로토콜) → `angle`입니다.

### 7장 페이지 빌드와 실험실 블록 (2026-11-27, lab:ch7)

7장 페이지(`ch7/page`)에 슬라이드 내용과 강의 코드 실험실 블록을 넣을 때 새로 붙인 이름입니다. 교재 코드에 없는 이름이라서 표의 마지막 머리글을 "비고 (페이지 빌드)"로 적었습니다. `ch7/page/build.py`의 용어집 읽기는 머리 줄이 `| 한국어 | 영어 | 쓰인 곳 | 비고 |`인 표만 읽으므로 이 표를 건너뜁니다. 6장 페이지와 같은 이름은 그대로 썼습니다.

| 한국어 | 영어 | 쓰인 곳 | 비고 (페이지 빌드) |
|---|---|---|---|
| 차시 학습 목표, 차시 정리 상자 | `SESSION_BOXES`, `box session`, `session-21`, `session-21-summary` | ch7/page/build.py, content/add, style.css | 차시 표지 쪽과 정리 쪽에서 옮김(6장 페이지와 같은 모양) |
| 슬라이드에서 더한 글과 그 자리 | `ADD_AT`, `SECTION_ADDS`, `read_add`, `with_additions` | ch7/page/build.py | (차시, 노트 절 제목의 앞부분)이나 절 id로 자리를 정함 |
| 다시 그린 슬라이드 그림: 7장 전체 구조 | `sfig`, `day-map` | content/add/fig-day-map.html, style.css | 11-23판 7쪽 "6일차 전체 구조" |
| 9바이트 패킷의 파형(부록 A2) | `uart-wave`, `wave`, `cell-start`, `cell-stop`, `bit`, `mono` | content/add/fig-uart-wave.html, style.css | 그림 HTML은 `fig_uart_wave.py`가 씀 |
| 파형 그림 생성기 | `fig_uart_wave.py`, `PACKET`, `ROLES`, `bits_of`, `row_path` | ch7/page/fig_uart_wave.py | 시작 비트 0, 데이터 8비트(낮은 비트부터), 정지 비트 1 |
| 도입 상자, 부록 A3 상자, 11-23판 용어 칸에만 있는 낱말 | `box slide`, `slide-loop`, `slide-resources`, `terms-slides` | content/add | |
| 코드 블록의 앵커 | `code_id`, `code-<파일 경로>` | ch7/page/build.py | 경로의 `/`는 `-`로 바꿈(`code-revised-b09_pty.py`). `b09_pty.py`와 `revised/b09_pty.py`가 함께 실려서 폴더도 id에 넣음 |
| 실험실 블록의 배치, 제목, 책의 절, 실패 까닭 | `LAB_MOVES`, `LAB_TITLES`, `LAB_SECTIONS`, `LAB_REASONS`, `lab_kit` | ch7/page/build.py | 키는 실험실 키트(`R/lab/gen_lab.py`)가 `lessons.json`의 파일마다 영문 파일 이름으로 붙이는 앵커. 실패 까닭은 사본의 stderr에서 |
| 앵커와 링크 점검 | `check_links` | ch7/page/build.py | id 겹침, 대상 없는 `#` 링크, 코드 블록 링크가 없는 실험실 예제에서 멈춤 |

## 8장 (08-kalman)

2026-12-02에 더했습니다. 8장 예제(수업 판, 로봇 과정 저장소 커밋 `c8bfd4b`의 `src/08-kalman/`)의 파이썬 25개(예제 19개, 도우미 모듈 6개)를 옮길 때 쓴 이름입니다. 파일 이름 대응표는 `08-kalman/README.md`에 있습니다. 노트(`../ch8/notes.md` 0절)의 "영어 이름 대응표"를 따랐고, 그 표와 다르게 옮긴 이름은 없습니다. 표에 없던 이름은 맨 아래 "노트 대응표와 다른 것 (8장)"에 모았습니다. 위 장들과 같은 한국어 이름은 같은 영어 이름으로 옮겼습니다(`그림` → `fig`, `칸` → `ax`, `칸들` → `axes`, `생성기` → `rng`, `목표` → `target`, `모델`, `데이터` → `model`, `data`, `초` → `seconds`, `렌더러` → `renderer`, `눈금` → `ticks`). 뜻이 달라 다르게 옮긴 것은 "뜻이 다른 것 (8장)" 표에 적었습니다. 행렬과 벡터의 기호 이름(`F`, `P`, `Q`, `R`, `H`, `K`, `S`, `V`, `M`, `B`, `x`, `z`, `u`, `C`, `m`, `h`)과 짧은 이름(`t`, `n`, `i`, `w`)은 그대로입니다.

이 절의 이름 표는 7장처럼 열이 넷입니다(한국어, 영어, 쓰인 곳, 비고). 쓰인 곳의 `b06`, `tilt_plate` 같은 이름은 `08-kalman/` 안의 파일입니다. 이 대응은 코드에서 뽑았습니다. 원본과 영문판을 같은 규칙으로 구문 트리(AST)의 자리표로 바꾸면 두 파일의 모양이 같으므로, 같은 자리표를 받은 원본 이름과 영어 이름이 짝입니다.

### 모듈 (8장)

| 한국어 | 영어 | 쓰인 곳 | 비고 |
|---|---|---|---|
| 흔들판 | `tilt_plate` | b01 b06 b07 b12 | 경첩에 매달린 판의 MuJoCo 장면과 IMU 기록 |
| 칼만도구 | `kalman_tools` | b10 b12 b16 | |
| 등속데이터 | `cv_data` | b10 b16 | cv는 등속(constant velocity) |
| 바퀴로봇 | `wheel_robot` | b13 b14 b15 b17 b20 b21 ekf_tools wheel_scene | |
| 바퀴장면 | `wheel_scene` | b18 b20 b21 b22 ekf_tools | |
| 실습도구 | `ekf_tools` | b20 b21 b22 | 8.8절 실습에서 EKF를 돌리고 오차를 재는 도구 |

### 함수 (8장)

| 한국어 | 영어 | 쓰인 곳 | 비고 |
|---|---|---|---|
| 목표 | `target` | tilt_plate | 판이 따라갈 피치 각도와 각속도 |
| 기록하기 | `record` | tilt_plate b01 b06 b07 b12 | |
| 센서_더하기 | `add_sensor_errors` | tilt_plate b01 b06 b07 b12 | 잡음과 치우침을 더함 |
| 가속도_피치 | `accel_pitch` | tilt_plate b01 b06 b07 b12 | |
| rms_도 | `rms_deg` | tilt_plate b06 b07 b12 | |
| 정규분포 | `normal_pdf` | b05 | 정규분포의 확률 밀도 |
| 상보_필터 | `complementary_filter` | b06 | |
| 예측, 갱신 | `predict`, `update` | kalman_tools b10 b12 b16 | |
| 등속_모델 | `constant_velocity_model` | cv_data b10 b16 | |
| 각도_감싸기 | `wrap_angle` | wheel_robot wheel_scene ekf_tools b17 b21 | |
| 움직이기 | `move` | wheel_robot b13 b14 b15 b20 | |
| 움직임_야코비안 | `motion_jacobian` | wheel_robot b13 b15 | |
| 움직임_잡음 | `motion_noise` | wheel_robot | |
| 표지_보기 | `observe_landmark` | wheel_robot wheel_scene b13 b14 b17 | |
| 표지_야코비안 | `landmark_jacobian` | wheel_robot b13 b17 | |
| ekf_예측, ekf_갱신 | `ekf_predict`, `ekf_update` | wheel_robot ekf_tools b14 | |
| 수치_야코비안 | `numerical_jacobian` | b13 | 중앙 차분 |
| 타원 | `ellipse` | b14 | 2σ 타원을 그림 |
| 모델_만들기 | `make_model` | wheel_scene b18 | |
| 명령 | `command` | wheel_scene | 시각마다의 바퀴 명령(8자 경로) |
| 방향 (함수) | `heading` | wheel_scene | 몸통의 방향(rad) |
| 달리기 | `drive` | wheel_scene b20 b21 b22 | |
| ekf_돌리기 | `run_ekf` | ekf_tools b20 b21 b22 | |
| 오차 (함수) | `errors` | ekf_tools b20 b22 | 걸음마다의 위치 오차와 방향 오차 |

### 상수 (8장)

| 한국어 | 영어 | 쓰인 곳 | 비고 |
|---|---|---|---|
| 주기 | `DT` | tilt_plate cv_data wheel_scene b01 b06 b07 b10 b12 | 흔들판 0.01초, 등속데이터와 바퀴장면 0.1초 |
| 장면 | `SCENE` | tilt_plate wheel_scene | MJCF 글 |
| 시간 (등속데이터) | `TIMES` | cv_data b10 | |
| 참_속도 | `TRUE_VELOCITY` | cv_data b10 | |
| 참_위치 | `TRUE_POSITION` | cv_data b10 b16 | |
| 측정 (등속데이터) | `MEASUREMENTS` | cv_data b10 b16 | |
| 표지_R | `LANDMARK_R` | wheel_robot wheel_scene ekf_tools b14 b17 | 표지 측정의 잡음 공분산 |
| 표지들 | `LANDMARKS` | wheel_scene ekf_tools b20 | 지도에 적힌 표지 위치 |
| 바퀴_반지름, 바퀴_간격 | `WHEEL_RADIUS`, `WHEEL_BASE` | wheel_scene | |
| 한바퀴_눈금 | `TICKS_PER_TURN` | wheel_scene | 엔코더 눈금 |
| 표지_주기 | `LANDMARK_PERIOD` | wheel_scene | |
| 보는_거리, 보는_각 | `VIEW_RANGE`, `VIEW_HALF_ANGLE` | wheel_scene | 방향의 절댓값이 `VIEW_HALF_ANGLE`보다 작으면 보임 |

### 변수와 인자 (8장)

| 한국어 | 영어 | 쓰인 곳 | 비고 |
|---|---|---|---|
| 각도, 각속도, 크기, 크기_변화 | `angle`, `rate`, `amp`, `amp_rate` | tilt_plate | `target` 안의 이름 |
| 초, 한번에 | `seconds`, `steps_per_sample` | tilt_plate wheel_scene b01 | `한번에`는 기록 한 번 사이의 시뮬레이션 걸음 수 |
| 기록 | `log` | tilt_plate wheel_scene ekf_tools b01 b06 b07 b12 b20 b21 b22 | 기록 사전 |
| 자이로, 가속도 | `gyro`, `accel` | tilt_plate b01 b06 b07 b12 | |
| 자이로_잡음, 자이로_치우침, 가속도_잡음 | `gyro_noise`, `gyro_bias`, `accel_noise` | tilt_plate, 가속도_잡음은 b04도 | |
| 오차_rad | `error_rad` | tilt_plate | |
| 이름, 값 (사전을 돌 때) | `name`, `values` | tilt_plate | |
| 모델, 데이터 | `model`, `data` | tilt_plate wheel_scene b02 b18 | |
| 생성기 | `rng` | tilt_plate wheel_scene b04 b08 b14 | |
| 참값 | `truth` | b01 b06 b07 b09 b12 | |
| 자이로_피치 | `gyro_pitch` | b01 | |
| 가속도_피치값 | `accel_pitch_values` | b01 b06 b07 b12 | |
| 읽기, 잰_값 | `readings`, `measured` | b02, 잰_값은 b04도 | |
| 평균, 표준편차 | `mean`, `std` | b02 b05, 평균은 b14 b15도 | |
| 그림, 칸, 칸들 | `fig`, `ax`, `axes` | 그림을 그리는 9개 파일 | `칸들`은 b06 b10 b12 b21 |
| 읽은_피치, 참_피치 | `read_pitch`, `true_pitch` | b04 | |
| 평균1, 평균2, 표준편차1, 표준편차2 | `mean1`, `mean2`, `std1`, `std2` | b05 | |
| 분산, 곱, 수치_평균, 수치_표준편차 | `variance`, `product`, `numeric_mean`, `numeric_std` | b05 | |
| 알파, 결과 | `alpha`, `result` | b06 b07 | |
| 추정, 추정들 | `estimate`, `estimates` | b06 | 필터 하나의 추정과 세 필터의 목록 |
| 시간 | `times` | b06 b12 b21 | |
| 구간, 시작, 끝 | `window`, `start`, `end` | b06 | 확대해 그릴 시간 구간 |
| 색 | `color` | b06 b14 b15 | |
| 피치 | `pitch` | b04 b06 b07 b12 | |
| 시간_상수, 떠는_구간 | `time_constant`, `shaking` | b07 | |
| 오차 | `error` | b07 b09 b12 b21 | 오차 배열 |
| 참_거리, 읽은_값들 | `true_distance`, `readings` | b08 | |
| 측정, 추정 | `measurements`, `estimates` | b09 | 추정은 b10 b12 b16 b21 b22 ekf_tools도 |
| 따라잡기, 흔들림 | `catch_up`, `jitter` | b09 | |
| 차분_속도 | `diff_velocity` | b10 | |
| 표준편차 (배열) | `stds` | b10 b21 | 걸음마다의 표준편차 |
| 치우침_표준편차, 뒤쪽, 상보 | `bias_std`, `late`, `comp` | b12 | |
| 함수, 열들, F_수치, H_수치 | `func`, `columns`, `F_num`, `H_num` | b13 | |
| 상태 | `state` | wheel_robot b13 b20 | |
| 이동, 회전 | `distance`, `turn` | wheel_robot ekf_tools b13 b14 b20 | 오도메트리가 알려 준 한 걸음의 이동 거리(m)와 회전(rad) |
| 가운데 | `mid_heading` | wheel_robot | 걸음 가운데의 방향 |
| θ | `theta` | wheel_robot | |
| 각 | `angle` | wheel_robot | `wrap_angle`의 인자 |
| 표지 | `landmark` | wheel_robot wheel_scene b13 b14 b17 | 표지 하나의 위치 |
| 혁신 | `innovation` | kalman_tools wheel_robot b14 b16 b17 | |
| 혁신들, nis들, 밖, R값 | `innovations`, `nis_values`, `outside`, `r_value` | b16 | |
| Q_배율, R_배율 | `q_scale`, `r_scale` | wheel_robot ekf_tools, R_배율은 ekf_tools만 | b22에서는 설정 사전의 열쇠 |
| 참 | `true_state` (b14 wheel_scene), `true_path` (b20 b21 ekf_tools) | b14 b20 b21 ekf_tools wheel_scene | "뜻이 다른 것" 참고 |
| 참_경로 | `true_path` | b14 | |
| 값, 벡터, 각, 점 | `vals`, `vecs`, `angles`, `pts` | b14 b15, 각은 wheel_scene도 | 고윳값, 고유벡터, 타원을 그릴 각, 타원 위의 점. wheel_scene의 `angles`는 두 바퀴 관절의 각 |
| 옮긴_점, 시그마, 부호 | `moved_points`, `sigma_points`, `sign` | b15 | |
| 예상, 감싸기, 새_x | `expected`, `wrap`, `new_x` | b17 | `wrap`은 감싸기를 켜고 끄는 참/거짓 |
| 카메라, 렌더러 | `camera`, `renderer` | b18 | |
| 눈금, 이전_눈금 | `ticks`, `prev_ticks` | wheel_scene | |
| 왼, 오른 | `left`, `right` | wheel_scene | 엔코더로 센 바퀴 하나의 이동(m) |
| 본_표지 | `seen` | wheel_scene ekf_tools | |
| 기둥 | `posts` | wheel_scene | 표지 기둥 geom의 MJCF 글 |
| 쓸_표지 | `use_landmarks` | ekf_tools | b22에서는 설정 사전의 열쇠 |
| 공분산 | `covariances` | ekf_tools b21 | 걸음마다의 공분산 |
| 오도_경로, ekf_경로, 경로 | `odo_path`, `ekf_path`, `path` | b20 | |
| 얼음 | `ice` | b20 | 그림의 얼음판 사각형 |
| 위치, 방향, 방향_도 | `pos_err`, `heading_err`, `heading_err_deg` | b20 b22 | 위치 오차와 방향 오차 배열 |
| 배율 | `scale` | b21 | 그림의 단위 배율(rad → 도) |
| 경우들, 설정 | `cases`, `settings` | b22 | |
| 이름 | `label` | b06 b12 b14 b15 b16 b20 b21 b22 | 출력 머리말과 그래프 범례의 글 |

### 뜻이 다른 것 (8장)

| 한국어 | 8장 영어 | 다른 장 | 까닭 |
|---|---|---|---|
| 주기 | `DT` (tilt_plate 0.01초, cv_data와 wheel_scene 0.1초) | 3장 `DT`, 4장과 7장 `PERIOD` | 모듈마다 따로 정한 값이고, 두 모듈을 함께 불러오는 파일은 없습니다 |
| 기록 | `log` (사전) | 4장 `record` (v02), 6장 `records`, 7장 `history` | 8장에서는 함수 `기록하기`가 `record`라서 기록 사전은 `log`입니다 |
| 이동 | `distance` | 3장 `translation`, 5장 `step` | 오도메트리가 알려 준 한 걸음의 이동 거리입니다 |
| 방향 | `heading` (wheel_scene의 함수), `heading_err` (b20 b22의 오차 배열), 출력 글 `"heading"` (b21) | 6장, 7장 `direction` | 로봇 몸통이 향한 방향(heading)입니다 |
| 위치 | `pos_err` (b20 b22) | 3장 `position` | 위치 오차 배열입니다 |
| 오차 | `errors` (ekf_tools의 함수), `error` (b07 b09 b12 b21의 배열) | 3장, 4장 `error` | 함수는 위치 오차와 방향 오차 둘을 돌려줍니다 |
| 참 | `true_state` (b14 wheel_scene), `true_path` (b20 b21 ekf_tools), 사전 열쇠 `"true"` (wheel_scene) | | b14에서는 참 상태 하나, b20에서는 참 경로 전체입니다 |
| 각 | `angle` (wheel_robot), `angles` (b14 b15 wheel_scene) | 3장 `angle`, 6장 `phase` | wheel_robot에서는 감쌀 각 하나, 나머지는 각의 배열입니다 |
| 점 | `pts` (b14 b15) | 3장 `points` | 노트 대응표의 이름입니다. 타원 위의 점 배열입니다 |
| 값 | `vals` (b14 b15), `values` (b12 tilt_plate) | | b14 b15는 고윳값(`vecs`와 짝), b12 tilt_plate는 반복에서 꺼낸 값 배열입니다 |
| 표준편차 | `std` (b02 b05), `stds` (b10 b21) | | b10 b21은 걸음마다의 표준편차 배열입니다 |
| 시간 | `TIMES` (cv_data의 상수), `times` (b06 b12 b21), 사전 열쇠 `"time"` | 3장 `times`, 4장 `TIMES` (gyro_data의 상수) | 모듈의 상수는 대문자, 파일 안의 배열은 소문자입니다 |
| 측정 | `MEASUREMENTS` (cv_data의 상수), `measurements` (b09) | | |
| 추정 | `estimate` (b06의 반복 변수), `estimates` (그 밖) | | |
| 이름 | `label` (b06 b12 b14 b15 b16 b20 b21 b22), `name` (tilt_plate) | 3장 `name` | 출력 머리말과 범례의 글은 `label`, 기록 사전의 열쇠는 `name`입니다 |
| 크기 | `amp` (tilt_plate) | 5장 `magnitude` | 흔들림의 진폭(amplitude)입니다 |
| 각속도 | `rate` (tilt_plate) | 4장 `angular_velocity`, `omega` | 노트 대응표의 이름입니다. `target`이 돌려주는 피치 각속도입니다 |
| 기둥 | `posts` | 6장 `PILLAR` | 표지 기둥 geom을 모은 MJCF 글입니다 |
| 표지 | `landmark` (변수), 범례 글 `"landmark"` (b14), 사전 열쇠와 범례 글 `"landmarks"` (wheel_scene b20) | | 하나를 가리키면 단수, 여럿을 가리키면 복수입니다 |

### 출력과 데이터 문자열 (8장)

| 한국어 | 영어 | 쓰인 곳 | 비고 |
|---|---|---|---|
| 기록 사전의 열쇠 "시간", "참_피치", "자이로", "가속도" | `"time"`, `"true_pitch"`, `"gyro"`, `"accel"` | tilt_plate b01 b06 b07 b12 | 순서는 원본과 같음 |
| 기록 사전의 열쇠 "시간", "참", "오도", "표지" | `"time"`, `"true"`, `"odometry"`, `"landmarks"` | wheel_scene ekf_tools b20 b21 b22 | 순서는 원본과 같음 |
| 설정 사전의 열쇠 "Q_배율", "R_배율", "쓸_표지" | `"q_scale"`, `"r_scale"`, `"use_landmarks"` | b22 | `run_ekf`의 키워드 인자 이름과 같음 |
| MJCF 이름 판, 피치, 자이로, 가속도 | `plate`, `pitch`, `gyro`, `accel` | tilt_plate, 자이로는 b02도 | 바디, 관절, 센서 |
| MJCF 이름 얼음, 로봇, 왼바퀴, 오른바퀴 | `ice`, `robot`, `left_wheel`, `right_wheel` | wheel_scene | geom과 바디 |
| MJCF 이름 왼쪽, 오른쪽 | `left`, `right` | wheel_scene, b18이 이름을 찍음 | 관절, 액추에이터, 센서 |
| MJCF 자리표 {표지} | `{landmarks}` | wheel_scene | 표지 기둥을 끼워 넣는 자리 |
| 출력 단위 도, 초, → | `deg`, `s`, `->` | 출력 문구 | 숫자와 단위 사이를 한 칸 띄움 |
| 출력 "저장:" | `Saved:` | 그림을 저장하는 10개 파일 | |
| 감싸기 X, 감싸기 O | `Wrapping off`, `Wrapping on` | b17 | |
| 못 들어옴 | `never` | b09 | 1cm 안으로 들어오지 못함 |
| 그림 파일 이름 | `gyro_hist.png` 등 10개 | b02 b05 b06 b10 b12 b14 b15 b18 b20 b21 | 원래 영어라 그대로 |

### 노트 대응표와 다른 것 (8장)

- 노트 0절의 표와 다르게 옮긴 이름은 없습니다.
- 표에 없던 이름: `θ` → `theta`, `R값` → `r_value`, `각`(wheel_robot) → `angle`, `값`(b12 tilt_plate) → `values`, `경로` → `path`, `구간`, `시작`, `끝` → `window`, `start`, `end`, `기둥` → `posts`, `눈금` → `ticks`, `상태` → `state`, `시간`(b06 b12 b21) → `times`, `왼`, `오른` → `left`, `right`, `오차_rad` → `error_rad`, `이름`(tilt_plate) → `name`, `측정`(b09) → `measurements`, `평균1`, `평균2`, `표준편차1`, `표준편차2` → `mean1`, `mean2`, `std1`, `std2`, `표준편차`(b10 b21) → `stds`, `표지` → `landmark`, `피치` → `pitch`, `참_피치`(b04의 변수) → `true_pitch`, `자이로`, `가속도`(변수) → `gyro`, `accel`, `모델`, `데이터` → `model`, `data`, `생성기` → `rng`, `칸들` → `axes`입니다. 앞의 장과 같은 한국어 이름은 앞의 장의 영어 이름을 따랐습니다.

## 9장 (09-robot-vision)

2026-12-02에 더했습니다. 9장 예제(수업 판, 로봇 과정 저장소 커밋 `1143bf5`)의 파이썬 28개를 옮길 때 쓴 이름입니다. 파일 이름 대응표는 `09-robot-vision/README.md`에 있습니다. 노트(`../ch9/notes.md` 0절)의 "영어 이름 대응표"를 따랐고, 다르게 옮긴 것은 이 절 맨 아래 "노트 대응표와 다른 것 (9장)"에 적었습니다.

위 장들과 같은 한국어 이름은 같은 영어 이름으로 옮겼습니다(`회전도구` → `rotation_tools`, `마이코봇URDF` → `mycobot_urdf`, `깔끔` → `clean`, `변환` → `transform`, `DH_순기구학` → `dh_forward_kinematics`, `DH_표` → `DH_TABLE`, `한계_도` → `LIMITS_DEG`, `생성기` → `rng`, `씨앗` → `seed`, `렌더러` → `renderer`, `모델` → `model`, `데이터` → `data`, `깊이` → `depth`, `그림` → `fig`, `칸` → `ax`, `칸들` → `axes`, `제목` → `title`, `이름` → `name`, `카메라` → `camera`, `위치` → `position`, `오차` → `error`, `거리` → `distance`, `가운데` → `center`, `개수` → `count`, `퍼짐` → `spread`, `결과` → `result`, `기록` → `record`, `만들기` → `make`, `방향` → `direction`, `요_도` → `yaw_deg`, `잰` → `measured`, `찾은` → `found`, `행` → `row`, `열` → `col`, `폴더` → `folder`, `포트` → `port`). `회전도구.py`는 3장, 6장 영문판과 첫 줄만 다르고, `마이코봇URDF.py`는 6장 영문판과 첫 줄과 독스트링 첫 줄만 다르므로 그 안의 이름은 위 장들의 표에 있습니다. 아래 표에는 9장에서 새로 쓴 이름과, 위 장과 다른 영어로 옮긴 이름만 있습니다. 뜻이 달라 다르게 옮긴 것은 "뜻이 다른 것 (9장)" 표에 까닭을 적었습니다.

원래 영어였던 이름은 그대로입니다. 수식 이름(`K`, `R`, `T`, `X`, `P`, `Z`, `U`, `Vt`, `R_X`, `t_X`), 짧은 이름(`f`, `u`, `v`, `x`, `y`, `z`, `p`, `g`, `r`, `t`, `i`, `k`, `hsv`), 드라이버 설정의 키(`joint_sign`, `joint_zero`), MuJoCo 카메라 이름 `cam`, `cv2`, `mujoco`, `torch`의 이름입니다. 수식 이름을 남긴 함수와 변수는 줄 끝의 `# noqa: N802`, `# noqa: N803`, `# noqa: N806`으로 ruff의 이름 규칙을 그 줄에서만 끕니다(2장, 3장, 6장 영문판과 같은 방식, 10개 파일 35곳).

이 절의 이름 표는 7장 절처럼 열이 넷입니다(한국어, 영어, 쓰인 곳, 비고). 까닭은 7장 절에 적은 것과 같습니다(4~6장 페이지의 `build.py`가 칸이 셋인 줄을 이름 줄로 읽음). 쓰인 곳은 `09-robot-vision/` 안의 파일입니다. 모듈은 영문 파일 이름으로, 예제는 앞의 번호(`b07` 등)로 적었습니다.

### 모듈과 파일 (9장)

| 한국어 | 영어 | 쓰인 곳 | 비고 |
|---|---|---|---|
| 비전장면 | `vision_scene` | aruco_marker checkerboard fake_calib_record hand_eye real_calibration b01 b03 b08 b09 b10 b11 b12 b13 b14 b15 b16 b17 b18 b19 | 탁자 장면 XML과 카메라 계산 도구 |
| 체커보드 | `checkerboard` | fake_calib_record b06 b07 | |
| 색찾기 | `color_finder` | object_locator b12 b13 b14 | |
| 표식 (모듈) | `aruco_marker` | b15 b16 b17 b20 | 변수 `표식`은 `marker`(b15) |
| 손눈 (모듈) | `hand_eye` | real_calibration b17 | |
| 위치추정 | `object_locator` | b19 | |
| 실물보정 | `real_calibration` | fake_calib_record b20 | |
| 가짜보정기록 | `fake_calib_record` | b20 | |
| 기록.json, 손눈.json, 카메라정보.yaml, 미리보기.png | `record.json`, `hand_eye.json`, `camera_info.yaml`, `preview.png` | real_calibration fake_calib_record | 기록 폴더에 쓰는 파일. 사진 이름 `00.png` 등은 그대로 |
| 기록_{i} (b20의 임시 폴더) | `record_{i}` | b20 | 수업 판은 Windows에서 이 한글 폴더에 OpenCV가 사진을 쓰지 못해 멈춥니다(`../ch9/STATE.md`의 "교안과 다른 곳" 4) |

### 함수 (9장)

| 한국어 | 영어 | 쓰인 곳 | 비고 |
|---|---|---|---|
| K_만들기 | `make_K` | vision_scene checkerboard b03 b08 b09 b10 b14 b15 b16 b17 b19 | 수식 이름 K를 남김(`# noqa: N802`) |
| T_세계_카메라 | `T_world_camera` | vision_scene b03 b08 b09 b15 b16 | 변환 이름 `T_<기준>_<대상>`(`# noqa: N802`) |
| png_바이트 | `png_bytes` | vision_scene aruco_marker checkerboard fake_calib_record | |
| 바라보기 | `look_at` | vision_scene b16 b17 | |
| 장면_xml | `scene_xml` | vision_scene b01 b03 b08 b09 b10 b11 b12 b13 b14 b15 b17 b18 b19 | 인자 `추가`, `자산`은 `extra`, `assets` |
| 찍기 | `capture` | vision_scene b01 b08 b09 b10 b11 b12 b13 b14 b15 b16 b17 b18 b19 | 컬러 사진과 깊이 영상을 함께 돌려줌 |
| 축_글자 | `xyaxes_text` | vision_scene b10 b16 b17 b19 | MuJoCo 카메라 속성 `xyaxes`의 글자 |
| 투영 | `project` | b02 | |
| 보드_그림 | `board_image` | checkerboard fake_calib_record | |
| 보드_사진들 | `board_photos` | checkerboard b06 b07 | 인자 `개수`, `퍼짐`, `거리`, `왜곡`은 `count`, `spread`, `distance`, `distort` |
| 왜곡_입히기 | `apply_distortion` | checkerboard fake_calib_record | |
| 꼭짓점_모으기 | `collect_corners` | b07 | |
| 점구름 | `point_cloud` | b09 | |
| 깊이_카메라 | `depth_camera` | b11 | 잡음과 구멍이 있는 깊이 카메라 흉내 |
| 색_마스크 | `color_mask` | color_finder b12 | |
| 물체_찾기 | `find_objects` | color_finder object_locator b13 b14 | 인자 `최소_넓이`는 `min_area`. 결과 사전의 키는 아래 문자열 표 |
| 표식_조각 | `marker_parts` | aruco_marker b15 b16 b17 | |
| 표식_자세 | `marker_pose` | aruco_marker b15 b16 b17 | |
| 자세_차이 | `pose_difference` | aruco_marker b15 b16 b17 b20 | 두 포즈의 위치 차이(cm)와 자세 차이(도) |
| 손눈_보정 | `hand_eye_calibrate` | hand_eye real_calibration b17 | |
| 물체_위치_추정 | `estimate_object_positions` | object_locator b19 | |
| 관절_설정 | `joint_settings` | real_calibration | |
| 확인 | `check` | real_calibration | 명령줄 낱말도 `check` |
| 꼭짓점 (함수) | `find_corners` | real_calibration | |
| 한_장_찍기 | `capture_one` | real_calibration | |
| 모으기 | `collect` | real_calibration | 명령줄 낱말도 `collect` |
| 사진과_자세 | `photos_and_poses` | real_calibration | |
| 풀기 | `solve` | real_calibration b20 | 명령줄 낱말도 `solve` |
| 카메라정보_yaml | `camera_info_yaml` | real_calibration | |
| 정적_변환_명령 | `static_transform_command` | real_calibration b20 | |
| 보이는가 | `is_visible` | fake_calib_record | |
| 자세_고르기 | `pick_poses` | fake_calib_record | |

### 상수 (9장)

| 한국어 | 영어 | 쓰인 곳 | 비고 |
|---|---|---|---|
| 높이, 너비 (찍을 사진 크기) | `HEIGHT`, `WIDTH` | vision_scene checkerboard fake_calib_record b03 | 모듈 고정값이라 대문자. `K_만들기`의 같은 이름 인자는 `height`, `width` |
| 머리_fovy | `HEAD_FOVY` | vision_scene b03 b08 b09 b10 b14 b15 b19 | |
| R_몸_광학, R_광학_mj | `R_BODY_OPTICAL`, `R_OPTICAL_MJ` | vision_scene | |
| R_로봇_머리 | `R_ROBOT_HEAD` | vision_scene b10 b14 b19 | |
| 머리_위치_로봇 | `HEAD_POS_ROBOT` | vision_scene b10 b14 b19 | |
| 물체들 | `OBJECTS` | vision_scene b14 b19 | 키는 물체 이름(아래 문자열 표) |
| K_참, 왜곡_참 | `K_TRUE`, `DIST_TRUE` | checkerboard fake_calib_record b06 b07 | |
| 칸_수 | `SQUARES` | checkerboard b07 | |
| 칸_크기 | `SQUARE_SIZE` | checkerboard fake_calib_record real_calibration b07 | |
| 여유 | `MARGIN` | checkerboard fake_calib_record | 왜곡을 입히려고 넓게 찍는 배율 |
| 안쪽 | `INNER_CORNERS` | real_calibration fake_calib_record b07 | 안쪽 꼭짓점의 가로, 세로 수 |
| 보드_점 | `BOARD_POINTS` | real_calibration b07 | 보드 기준 꼭짓점 위치 |
| 멈춤 | `CRITERIA` | real_calibration b07 | `cv2.cornerSubPix`의 멈춤 조건 |
| 색_범위 | `COLOR_RANGES` | color_finder b12 b13 | |
| 사전 | `DICTIONARY` | aruco_marker | ArUco 사전 |
| 표식_번호 | `MARKER_ID` | aruco_marker | |
| 변_길이 | `SIDE_LENGTH` | aruco_marker b16 | |
| _꼭짓점_표식 | `_CORNERS_MARKER` | aruco_marker | 표식 기준 네 꼭짓점. 모듈 안에서만 씀 |
| T_손_카메라_참, 표식_위치 | `T_HAND_CAMERA_TRUE`, `MARKER_POS` | b17 | |
| 반지름 (물체마다) | `RADII` | object_locator | 물체 이름에서 반지름으로 가는 사전 |
| 최소_장수 | `MIN_PHOTOS` | real_calibration | |
| 잠금_대기 | `LOCK_WAIT_S` | real_calibration | 초 |
| 흔들림_한계, 영점_한계 | `SHAKE_LIMIT_DEG`, `ZERO_LIMIT_DEG` | real_calibration | 도 |
| X_참 | `X_TRUE` | fake_calib_record | |
| 보드_중심 | `BOARD_CENTER` | fake_calib_record | |
| 반_가로, 반_세로 (가짜보정기록) | `HALF_WIDTH`, `HALF_HEIGHT` | fake_calib_record | 체커보드의 지역 변수 `반_가로`, `반_세로`는 `half_width`, `half_height` |
| 칸 (가짜보정기록의 칸 수) | `SQUARES` | fake_calib_record | 체커보드의 `칸_수`와 같은 이름 |
| 참값 | `TRUTH` | fake_calib_record b20 | |
| 어깨_5도, 어깨_반대 | `SHOULDER_ZERO_5`, `SHOULDER_FLIPPED` | b20 | |

### 변수와 인자 (9장)

| 한국어 | 영어 | 쓰인 곳 | 비고 |
|---|---|---|---|
| R_광학 | `R_optical` | vision_scene | `축_글자`의 인자 |
| fovy_도 | `fovy_deg` | vision_scene | |
| 물체_xml | `objects_xml` | vision_scene | |
| 이미지 | `image` | vision_scene | `png_바이트`의 인자 |
| 자산 | `assets` | vision_scene aruco_marker b15 b16 b17 | MuJoCo XML의 `<asset>` 조각 |
| 추가 | `extra` | vision_scene b03 | `장면_xml`의 인자 |
| 컬러 | `color` | vision_scene object_locator b01 b08 b09 b10 b11 b12 b13 b14 b15 b16 b17 b18 b19 | 컬러 사진 |
| 컬러_rgb | `color_rgb` | color_finder aruco_marker | |
| 점 (b02의 반복 변수) | `point` | b02 | |
| 점_카메라 (점 하나) | `point_camera` | object_locator b02 b14 | b09의 점 배열은 `points_camera` |
| T_카메라_세계 | `T_camera_world` | b03 | |
| 구슬_세계, 분할 | `beads_world`, `seg` | b03 | |
| 행들 | `rows` | b03 b10 | |
| 가로, 세로 (보드의 칸 수) | `across`, `down` | checkerboard | |
| 그림 (보드와 표식의 그림 배열) | `image` | checkerboard aruco_marker fake_calib_record | matplotlib 그림은 `fig` |
| 칸당_픽셀 | `pixels_per_square` | checkerboard fake_calib_record | |
| 반_가로, 반_세로 (체커보드) | `half_width`, `half_height` | checkerboard | |
| 기울기 | `tilt` | checkerboard | |
| 넓은, 넓은_cx, 넓은_cy, 넓은_사진 | `wide`, `wide_cx`, `wide_cy`, `wide_photo` | checkerboard | 왜곡을 입히려고 넓게 찍은 사진과 그 카메라의 주점 |
| 넓은_너비, 넓은_높이 | `wide_width`, `wide_height` | checkerboard fake_calib_record | |
| 맵_x, 맵_y | `map_x`, `map_y` | checkerboard | `cv2.remap`의 좌표 지도 |
| 정규, 왜곡된_픽셀 | `normalized`, `distorted_pixels` | checkerboard | |
| 사진들 | `photos` | checkerboard b07 b19 | |
| 왜곡 (참거짓 인자) | `distort` | checkerboard b06 | `보드_사진들`의 인자 |
| 방향 (b06의 광선 방향) | `rays` | b06 | |
| 진짜 | `real` | b06 | 실제 렌즈로 찍힌 픽셀 위치 |
| 밀림, 가운데_거리, 반경 | `shift`, `center_distance`, `radius` | b06 | |
| 반듯한, 휜, 편 | `straight`, `bent`, `undone` | b06 | 그림 세 칸: 이상적인 카메라, 왜곡 있는 렌즈, 왜곡을 되돌린 사진 |
| 사진 | `photo` | real_calibration fake_calib_record b06 b07 | |
| 광선 | `rays` | b07 | |
| 다시_찍기 | `reprojected` | b07 | |
| 모형 | `lens_model` | b07 | 출력 글자 "모두"는 "all" |
| 설정 | `flags` | b07 | `cv2.calibrateCamera`의 flags |
| 왜곡 (계수 배열) | `dist` | aruco_marker real_calibration b07 b20 | OpenCV 관례 이름 |
| 차이 | `difference` | b07 | |
| 찾음 | `found` | real_calibration b07 | |
| 픽셀점들 | `pixel_points` | b07 | |
| 회색 | `gray` | real_calibration b07 | 흑백 사진 |
| 광선_카메라, 광선_세계 | `ray_camera`, `ray_world` | b08 | |
| 면 | `im` | b08 | `imshow`가 돌려준 것. matplotlib 관례 이름 |
| 점_카메라 (점 배열), 점_세계 | `points_camera`, `points_world` | b09 | |
| 가까운, 탁자_위, 높이들, 상자_안 | `near`, `on_table`, `heights`, `in_box` | b09 | |
| 고른 | `picked` | fake_calib_record b09 | |
| 기준선, 시차, 열_평균, 깊이_정답 | `baseline`, `disparity`, `col_mean`, `depth_truth` | b10 | |
| 눈 (두 눈 카메라의 XML) | `eyes` | b10 | 카메라 이름 "눈"(b16)은 `"eye"` |
| 빨강 (빨간 픽셀 마스크) | `red` | b10 b11 | |
| 부호 | `sign` | hand_eye b10 | |
| 가운데_행, 가운데_열 | `center_row`, `center_col` | b11 | |
| 결과 (방법마다 잰 값 목록) | `results` | b11 | |
| 참_깊이, 컵 | `true_depth`, `cup` | b11 | |
| 덩어리, 윤곽, 윤곽들, 모멘트 | `blob`, `contour`, `contours`, `moments` | color_finder | |
| 마스크 | `mask` | color_finder b12 | |
| 최소_넓이 | `min_area` | color_finder | |
| 물체 | `obj` | object_locator b13 b14 | 내장 이름 `object`를 피함 |
| 틀린_hsv, 표시 | `wrong_hsv`, `overlay` | b13 | |
| T_로봇_카메라 | `T_robot_camera` | object_locator b14 b19 | |
| T_세계_로봇 | `T_world_robot` | b14 b19 | |
| 시선, 점_로봇 | `sight`, `point_robot` | object_locator b14 | |
| 보정, 정답_로봇 | `corrected`, `truth_robot` | b14 | |
| T_가, T_나 | `T_a`, `T_b` | aruco_marker | `자세_차이`의 인자 |
| _검출기, _검출기_설정 | `_detector`, `_detector_params` | aruco_marker | 모듈 안에서만 씀 |
| 꼭짓점들, 번호들 | `corners`, `ids` | aruco_marker | `detectMarkers`가 돌려준 것 |
| 꼭짓점 (표식 하나의 네 꼭짓점) | `marker_corners` | aruco_marker | |
| 회전벡터, 이동 | `rvec`, `tvec` | aruco_marker | `cv2.solvePnP`의 관례 이름 |
| 몸체 | `body` | aruco_marker b15 b16 b17 | MuJoCo XML의 `<body>` 조각 |
| 반, 여백 | `half`, `margin` | aruco_marker | |
| 픽셀 | `pixels` | aruco_marker fake_calib_record | aruco_marker에서는 표식 그림 한 변의 픽셀 수, fake_calib_record에서는 투영한 동차 픽셀 좌표 |
| T_세계_표식 | `T_world_marker` | b15 | |
| T_정답 | `T_truth` | b15 b16 | |
| T_카메라_표식 | `T_camera_marker` | b15 b17 | |
| 위치_오차 | `position_error` | b15 b16 b17 | |
| 파일 (자산 파일 사전) | `files` | b15 b16 b17 | `MjModel.from_xml_string(assets=...)`에 넘기는 파일 이름과 내용 |
| 표식 (변수) | `marker` | b15 | |
| T_추정 | `T_estimate` | b16 | |
| A들, B들 | `As`, `Bs` | hand_eye | `# noqa: N806` |
| 왼쪽, 오른쪽 (최소제곱 식의 두 변) | `lhs`, `rhs` | hand_eye | |
| 손_자세들 | `hand_poses` | hand_eye real_calibration b17 | |
| 표식_자세들 | `marker_poses` | hand_eye b17 | |
| R_눈, 눈_위치 | `R_eye`, `eye_pos` | b17 | |
| T_세계_손, T_손_카메라 | `T_world_hand`, `T_hand_camera` | b17 b19 | |
| T손 | `T_hand` | real_calibration b17 | |
| T표, 표식_세계 | `T_marker`, `markers_world` | b17 | |
| 손 | `hand` | b17 b19 | |
| 가중치, 검출기, 범주 | `weights`, `detector`, `categories` | b18 | |
| 사진 (검출기에 넣는 텐서) | `image` | b18 | |
| 번호 (검출한 범주 번호) | `label` | b18 | |
| 점수 | `score` | b18 | |
| 깊이들 | `depths` | object_locator | |
| T_로봇_손 | `T_robot_hand` | b19 | |
| 추정들, 카메라들 | `estimates`, `cameras` | b19 | |
| 정답, 참 | `truth`, `true_pos` | b19 | |
| 오차 (카메라마다 오차 사전) | `errors` | b19 | |
| 모양 (그래프 표시 모양) | `symbol` | b19 | |
| 할일, 남은 | `task`, `rest` | real_calibration | 명령줄 인자 |
| 영 | `zero` | real_calibration | 0도 자세에서 읽은 각도 |
| 앞, 뒤 | `before`, `after` | real_calibration | 찍기 전과 뒤에 읽은 각도 |
| 변화 | `change` | real_calibration | |
| 잡이 | `cap` | real_calibration | `cv2.VideoCapture` |
| 읽힘, 미리 | `ok`, `preview` | real_calibration | |
| 항목 | `entry` | real_calibration | `record.json`의 항목 하나 |
| 점, 점들 (꼭짓점) | `corners`, `corner_sets` | real_calibration | 사진 한 장의 꼭짓점과 그 목록 |
| 관절 | `joints` | real_calibration | 관절 각도 여섯 |
| 회전들, 이동들 | `rvecs`, `tvecs` | real_calibration | |
| 보드_자세들, 보드_받침 | `board_poses`, `boards_base` | real_calibration | 받침 기준 보드 위치(자세마다) |
| T보 | `T_board` | real_calibration | |
| 줄 | `block` | real_calibration | YAML의 행렬 한 덩어리를 쓰는 람다 |
| 값 | `values` | real_calibration | `block`의 인자 |
| 칸 (드라이버 설정의 매개변수) | `params` | real_calibration | `ros__parameters` 아래 |
| T_받침_보드, T_카메라_보드 | `T_base_board`, `T_camera_board` | fake_calib_record | |
| 각도_잡음_도 | `angle_noise_deg` | fake_calib_record b20 | |
| 방향 (관절 방향 부호) | `sign` | fake_calib_record real_calibration b20 | 드라이버 설정의 `joint_sign` |
| 영점 | `zero` | fake_calib_record real_calibration b20 | 드라이버 설정의 `joint_zero` |
| 귀 | `corners` | fake_calib_record | 보드 네 귀퉁이 |
| 팔_약속, 알려_줌 | `arm_convention`, `told` | b20 | |
| 임시 | `tmp` | b20 | |

### 뜻이 다른 것 (9장)

| 한국어 | 9장 영어 | 다른 장 | 까닭 |
|---|---|---|---|
| 높이, 너비 | `HEIGHT`, `WIDTH` (모듈 고정값), `height`, `width` (`K_만들기`의 인자) | 4장 `height`, `width` | 같은 뜻입니다. 모듈 고정값만 대문자로 썼습니다 |
| 그림 | `image` (checkerboard aruco_marker fake_calib_record), `fig` (그래프) | 3장, 7장 `fig` | 9장의 그림 셋은 보드와 표식을 그린 픽셀 배열입니다 |
| 사진, 사진들 | `photo`, `photos`, `image` (b18) | 4장 `snapshots`, 3장, 4장, 6장 `images` | 9장은 카메라로 찍은 사진을 모두 `photo`로 옮겼습니다(노트 대응표와 같음). b18의 `사진`은 검출기에 넣는 텐서라 torchvision 관례대로 `image`입니다 |
| 칸 | `ax` (그래프), `SQUARES` (fake_calib_record), `params` (real_calibration) | 3장, 7장 `ax`, 5장 `tick` | 가짜보정기록의 `칸`은 칸 수, 실물보정의 `칸`은 설정 파일의 매개변수 묶음입니다 |
| 왜곡 | `distort` (`보드_사진들`의 참거짓 인자), `dist` (계수 배열) | | 노트 0절 "뜻이 다름"과 같습니다 |
| 방향 | `rays` (b06), `sign` (관절 방향 부호), `direction` | 6장, 7장 `direction` | b06의 `방향`은 광선 방향 벡터들이고, 실물보정의 `방향`은 드라이버 설정의 `joint_sign`입니다 |
| 꼭짓점 | `find_corners` (실물보정의 함수), `marker_corners` (aruco_marker), `corners` (b07) | 6장 `corners` | 표식 하나의 네 꼭짓점은 `detectMarkers`가 돌려준 `corners`(꼭짓점들)와 구별했습니다 |
| 점, 점들 | `point` (b02), `corners`, `corner_sets` (real_calibration) | 3장, 6장 `points` | 실물보정의 `점`은 사진 한 장에서 찾은 보드 꼭짓점입니다 |
| 점_카메라 | `point_camera` (점 하나), `points_camera` (b09의 점 배열) | | 노트 대응표는 `points_camera` 하나입니다 |
| 결과 | `result`, `results` (b11) | 4~6장 `result` | b11의 `결과`는 방법마다 잰 값 목록을 모은 사전입니다 |
| 오차 | `error`, `errors` (b19) | 3장, 4장, 7장 `error` | b19의 `오차`는 카메라마다 오차를 모은 사전입니다 |
| 영점 | `zero` | 3장 `q_zero`, 7장 `offset` | 드라이버 설정의 `joint_zero`(도)입니다 |
| 반지름 | `RADII` (물체마다) | 3장 `radius`, 6장 `RADIUS` | 위치추정의 `반지름`은 물체 이름에서 반지름으로 가는 사전입니다. b06의 `반경`(`radius`)은 다른 이름입니다 |
| 왼쪽, 오른쪽 | `lhs`, `rhs` | 3장, 5장 `left`, `right` | 손눈의 최소제곱 식의 두 변입니다 |
| 앞, 뒤 | `before`, `after` | 4장 `front`, 6장 `head`, `tail`, 7장 `late` | 찍기 전과 뒤에 읽은 관절 각도입니다 |
| 가로, 세로 | `across`, `down` | 6장 `horizontal`, `vertical` | 보드의 가로, 세로 칸 수입니다 |
| 이동, 회전벡터 | `tvec`, `rvec` | 3장 `translation`, 4장 `rotation_vector` | `cv2.solvePnP`의 반환값이라 OpenCV 관례 이름을 썼습니다 |
| 남은 | `rest` | 4장, 5장, 7장 `remaining` | 명령줄 인자의 나머지입니다 |
| 값 | `values` | 3장, 6장, 7장 `value` | YAML 행렬 한 덩어리의 값 전체입니다 |
| 관절 | `joints` | 6장 `joint` | 관절 각도 여섯 개의 배열입니다 |
| 줄 | `block` | 3장, 6장 `row`, 6장 `line` | YAML에 행렬 한 덩어리를 쓰는 람다입니다 |
| 진짜 | `real` | 5장 `true_msg` | 실제 렌즈로 찍힌 픽셀 위치입니다 |
| 회색, 빨강 | `gray`, `red` | 6장 `GRAY`, `RED` (색 상수) | 9장의 `회색`은 흑백 사진, `빨강`은 빨간 픽셀 마스크입니다 |
| 번호 | `label` | 3장 `index`, 4장 `body_id`, 5장, 6장 `number` | 검출 결과의 `labels`에서 꺼낸 범주 번호입니다 |
| 모양 | `symbol` | 6장 `geometry`, `geom` | 그래프의 표시 모양(`marker=` 인자)입니다 |
| 파일 | `files` | 4장 `filename`, 6장 `path`, `param_file` | MuJoCo에 넘기는 자산 파일 사전입니다 |
| 풀기, 확인 | `solve`, `check` | 7장 `parse_frame`, 6장 `check_frames` | 실물보정의 명령 이름입니다 |
| 자세_차이 | `pose_difference` | 3장 `orientation_diffs` | 9장에서는 두 포즈의 차이를 재는 함수입니다 |
| 설정 | `flags` | 4장, 6장 `settings` | `cv2.calibrateCamera`의 flags 인자입니다 |
| 차이 | `difference` | 5장 `max_diff` | 사진 전체에서 가장 큰 픽셀 차이 하나입니다 |
| 여유, 여백 | `MARGIN` (checkerboard fake_calib_record), `margin` (aruco_marker) | | 다른 한국어 이름입니다. `여유`는 넓게 찍는 배율, `여백`은 표식 그림의 흰 테두리 픽셀 수입니다 |
| 광선, 방향 | `rays` (b07의 `광선`, b06의 `방향`) | | 다른 한국어 이름이 같은 것(광선 방향 벡터들)을 가리킵니다 |

### XML, 출력, 데이터 문자열 (9장)

| 한국어 | 영어 | 쓰인 곳 | 비고 |
|---|---|---|---|
| 물체 이름 빨강, 초록, 파랑, 노랑 | `"red"`, `"green"`, `"blue"`, `"yellow"` | vision_scene color_finder object_locator b13 b19 | 사전의 키이자 XML 이름이자 출력 글자 |
| 카메라 이름 머리, 손목, 왼눈, 오른눈, 눈 | `"head"`, `"wrist"`, `"left_eye"`, `"right_eye"`, `"eye"` | vision_scene b01 b03 b08 b09 b10 b11 b12 b13 b14 b15 b16 b17 b18 b19 | |
| XML 이름 탁자, 로봇, 표식, 손, 보드 | `"table"`, `"robot"`, `"marker"`, `"hand"`, `"board"` | vision_scene aruco_marker checkerboard fake_calib_record b15 b17 b19 | geom, body, material 이름 |
| 구슬{i} | `bead{i}` | b03 | |
| 격자, 바닥재 (texture, material) | `"grid"`, `"floor"` | vision_scene | |
| `물체_찾기` 결과의 키 윤곽, 넓이, 덩어리, 중심 | `"contour"`, `"area"`, `"blob"`, `"center"` | color_finder object_locator b13 b14 | |
| `record.json`의 키 사진, 각도_도 | `"photo"`, `"angles_deg"` | real_calibration fake_calib_record | `각도_도`는 관절 여섯의 각도 목록이라 복수 |
| `hand_eye.json`의 키 장수, 재투영_px, 왜곡, T_플랜지_카메라, 보드_흩어짐_mm | `"count"`, `"reprojection_px"`, `"dist"`, `"T_flange_camera"`, `"board_scatter_mm"` | real_calibration b20 | `K`, `joint_sign`, `joint_zero`는 그대로 |
| 명령줄 낱말 확인, 모으기, 풀기 | `check`, `collect`, `solve` | real_calibration | |
| b12의 지점 이름 빨강 컵 윗면, 빨강 컵 옆면, 공 그림자, 탁자 | `"red cup top"`, `"red cup side"`, `"ball shadow"`, `"table"` | b12 | |
| b11의 방법 이름 가운데 픽셀 하나, 컵 픽셀 평균, 컵 픽셀 중앙값, 0을 뺀 중앙값 | `"one center pixel"`, `"cup pixel mean"`, `"cup pixel median"`, `"median without 0s"` | b11 | |
| 그림 제목 컬러 사진, 깊이 영상(m), 이상적인 카메라, 왜곡 있는 렌즈, 왜곡을 되돌린 사진 | `"Color image"`, `"Depth image (m)"`, `"Ideal camera"`, `"Lens with distortion"`, `"Distortion undone"` | b06 b08 | |
| 출력 단위와 기호 도, 장, →, ← | `deg`, `photos`, `->`, `<-` | 출력 문구 | 그림 속 글자(b19)는 `○`, `×`를 그대로 씀 |
| 그림 파일 이름 | `head_view.png` 등 7개 | b01 b06 b08 b09 b12 b13 b19 | 원래 영어라 그대로 |

### 노트 대응표와 다른 것 (9장)

- `점_카메라`: 노트의 표는 `points_camera` 하나입니다. b09의 점 배열은 `points_camera`, 점 하나인 b02, b14, `object_locator.py`는 `point_camera`로 썼습니다.
- `꼭짓점`(`표식.py`의 `표식_자세` 안): 노트의 표에는 없고, `marker_corners`로 썼습니다. 같은 함수의 `꼭짓점들`(`corners`)과 구별하려는 것입니다.
- 노트의 표에 없던 이름은 위 표에 있습니다. 노트 0절이 "뜻이 다름"에 적은 `거리`, `왜곡`, `칸`은 노트대로 옮겼습니다(`distance`, `distort`와 `dist`, `ax`와 `SQUARES`).

## 10장 (10-human-pose)

2026-12-02에 더했습니다. 10장 예제(수업 판, 로봇 과정 저장소 커밋 `1143bf5`)의 파이썬 27개(예제 `b01`~`b17`, 모듈 10개)를 옮길 때 쓴 이름입니다. 파일 이름 대응표는 `10-human-pose/README.md`에 있습니다. 노트(`../ch10/notes.md` 0절)의 "영어 이름 대응표"를 따랐고, 다르게 옮긴 것은 이 절 맨 아래 "노트 대응표와 다른 것 (10장)"에 적었습니다. `arm_tools.py`, `two_link.py`는 3장 영문판 그대로라서 그 안의 이름은 위의 3장 표에 있습니다.

위 장들과 같은 한국어 이름은 같은 영어 이름으로 옮겼습니다(`그림` → `fig`, `칸` → `ax`, `칸들` → `axes`, `생성기` → `rng`, `렌더러` → `renderer`, `목표` → `target`, `이름` → `name`, `위치` → `position`, `모델` → `model`, `장면` → `scene`, `데이터` → `data`, `결과` → `result`, `점들` → `points`, `팔` → `arm`, `팔_점들` → `arm_points`, `관절각` → `q`, `어깨` → `shoulder`, `팔꿈치` → `elbow`, `팔꿈치_도` → `elbow_deg`, `도` → `deg`, `상자` → `box`, `머리` → `head`, `값`, `값들` → `value`, `values`, `경로` → `path`, `요청`, `응답` → `request`, `response`, `씨앗` → `seed`, `시작` → `start`, `길이` → `length`, `방향` → `direction`, `중심`, `가운데` → `center`, `제목` → `title`, `선` → `line`, `너비`, `높이` → `width`, `height`). 뜻이 달라 다르게 옮긴 것은 "뜻이 다른 것 (10장)" 표에 적었습니다. 원래 영어였던 이름(`XML`, MuJoCo 카메라 이름 `cam`, 짧은 이름 `u`, `v`, `d`, `k`, `i`, `j`, `x0`, `y0`, `x1`, `y1`)은 그대로입니다.

이 절의 이름 표는 7장 절처럼 열이 넷입니다(한국어, 영어, 쓰인 곳, 비고). 4~6장 페이지의 `build.py`가 자기 장의 머리글부터 파일 끝까지 칸이 셋인 줄을 이름 줄로 읽기 때문입니다(7장 절의 설명). 쓰인 곳의 `b01`~`b17`과 모듈 이름은 `10-human-pose/` 안의 파일입니다.

### 모듈 (10장)

| 한국어 | 영어 | 쓰인 곳 | 비고 |
|---|---|---|---|
| 골격도구 | `skeleton_tools` | b02 b04 b05 b06 b07 b08 b11 b12 b13 b14 b15 b16 human_model human_scene retarget_tools | |
| 사람모델 | `human_model` | b03 b04 b08 b11 b13 b14 retarget_tools wave_data | |
| 자세모델 | `pose_model` | b05 b06 b07 b08 b15 | |
| 사람장면 | `human_scene` | b08 b17 | |
| 카메라도구 | `camera_tools` | b08 b09 b10 b11 b13 retarget_tools wave_data | |
| 따라하기 | `retarget_tools` | b14 b16 b17 | 리타게팅(retargeting) 도구라는 뜻으로 이름을 지음 |
| 손흔들기데이터 | `wave_data` | b12 b16 b17 | |
| 로봇팔장면 | `robot_arm_scene` | b17 | |
| 팔도구, 두링크 | `arm_tools`, `two_link` | human_model (arm_tools), b14 retarget_tools robot_arm_scene (two_link) | 3장 파일 그대로. 3장 표의 이름 |

### 함수 (10장)

| 한국어 | 영어 | 쓰인 곳 | 비고 |
|---|---|---|---|
| 뼈_색 | `bone_color` | skeleton_tools b04 | |
| 골격_그리기 | `draw_skeleton` | skeleton_tools b06 b08 | 인자 `칸`, `점들`, `보임`, `굵기` → `ax`, `points`, `visible`, `linewidth` |
| 사람_팔 | `human_arm` | human_model | 인자 `쪽` → `side` |
| 팔_점들 (사람모델) | `arm_points` | human_model b03 | 3장 `two_link.arm_points`(b14가 씀)와 이름이 같음. "뜻이 다른 것" 참고 |
| 키포인트_3d | `keypoints_3d` | human_model b04 b08 b11 b13 b14 wave_data | 인자 `오른팔_각`, `왼팔_각` → `right_arm`, `left_arm` |
| 사진_경로 | `photo_path` | pose_model b05 b06 b07 b15 | |
| 장치_고르기 | `pick_device` | pose_model b05 b06 b07 b08 b15 | |
| 모델_불러오기 | `load_model` | pose_model b05 b06 b07 b08 b15 | |
| 자세_찾기 | `find_poses` | pose_model b05 b06 b07 b08 b15 | 돌려주는 사전의 키는 아래 "출력과 데이터 문자열" |
| 캡슐 | `capsule` | human_scene | 인자 `가`, `나`, `굵기`, `색` → `name_a`, `name_b`, `radius`, `rgba` |
| 사람_xml | `human_xml` | human_scene b08 b17 | 인자 `카메라_위치`, `카메라_x축`, `카메라_위축`, `시야각_도` → `camera_pos`, `camera_x_axis`, `camera_up_axis`, `fovy_deg` |
| 바라보기 | `look_at` | camera_tools b08 | 인자 `위치_세계`, `바라볼점_세계` → `position_world`, `target_world` |
| 카메라_만들기 | `make_camera` | camera_tools b08 b09 b10 b11 b13 wave_data | 인자 `초점_px`, `너비`, `높이` → `focal_px`, `width`, `height` |
| 투영 | `project` | camera_tools b08 b09 b10 b11 b13 wave_data | 인자 `점들_세계` → `points_world`, 지역 `동차` → `homogeneous` |
| 삼각측량 | `triangulate` | camera_tools b09 b10 retarget_tools | 인자 `P들`, `픽셀들` → `Ps`, `pixels`, 지역 `줄들` → `rows` |
| 평면_좌표 | `plane_coords` | retarget_tools b14 | 인자 `점` → `point` |
| 사람_팔_각 | `human_arm_angles` | retarget_tools b14 b16 b17 | 지역 `위`, `아래`, `어깨_각`, `팔꿈치_각` → `upper`, `fore`, `shoulder_angle`, `elbow_angle` |
| 손끝_매핑 | `tip_mapping` | retarget_tools b14 | 인자 `기준_각` → `reference`, 지역 `답들` → `solutions` |
| 오른팔_복원 | `reconstruct_right_arm` | retarget_tools b16 b17 | 지역 `세_점` → `arm_ids` |
| 저역통과 | `low_pass` | retarget_tools b16 b17, b12 | b12는 같은 계산을 자기 파일에 따로 정의함. 인자 `값들`, `알파` → `values`, `alpha` |
| 오른팔_각 (손흔들기데이터의 함수) | `right_arm_angles` | wave_data | 시각을 받아 네 관절각을 돌려줌 |
| 참_키포인트 | `true_keypoints` | wave_data b12 b16 b17 | |
| 잰_픽셀 | `measured_pixels` | wave_data b16 b17 | 인자 `잡음_px`, `씨앗` → `noise_px`, `seed` |
| 팔_몸체 | `arm_body` | robot_arm_scene | 인자 `이름`, `색`, `실물` → `name`, `rgba`, `solid`, 지역 `접촉` → `contact` |
| 광선 | `ray` | b11 | |
| 길이로_찾기 | `find_by_length` | b11 | |
| 이동_평균 | `moving_average` | b12 | 인자 `창` → `window` |
| 오차_mm (b12의 함수) | `rms_mm` | b12 | 제곱 평균 제곱근(RMS) 오차를 mm로 |
| 늦음_ms | `lag_ms` | b12 | 지역 `밀기` → `shift` |
| 사이각_도 (b13의 함수) | `angle_between_deg` | b13 | |

### 상수 (10장)

| 한국어 | 영어 | 쓰인 곳 | 비고 |
|---|---|---|---|
| 키포인트_이름 | `KEYPOINT_NAMES` | skeleton_tools b02 b05 | 값도 COCO 영어 이름(`nose`, `left_eye`, ...) |
| 번호 | `INDEX` | skeleton_tools와 이를 쓰는 파일 | 키포인트 이름 → 번호 사전 |
| 뼈 | `BONES` | skeleton_tools b02 b04 | |
| 위팔_길이, 아래팔_길이 | `UPPER_ARM_LENGTH`, `FOREARM_LENGTH` | human_model b11 retarget_tools | 사람 팔(0.30, 0.27m). 3장 `UPPER_ARM`, `FOREARM`은 로봇 팔(0.4, 0.3m) |
| 고정점 | `FIXED_POINTS` | human_model | |
| 데이터_폴더 | `DATA_DIR` | pose_model | |
| 사진_주소 | `PHOTO_URLS` | pose_model | |
| 피부, 셔츠, 바지 | `SKIN`, `SHIRT`, `PANTS` | human_scene | MuJoCo 색(rgba) |
| 배율 | `SCALE` | retarget_tools b14 | |
| 초당_프레임 | `FPS` | wave_data b12 b17 | |
| 시간 | `TIMES` | wave_data b12 b16 b17 | |
| 카메라들 (손흔들기데이터) | `CAMERAS` | wave_data b16 b17 | |
| 사람_문턱, 키포인트_문턱 | `PERSON_THRESHOLD`, `KEYPOINT_THRESHOLD` | b06 | |
| 찍을_프레임 | `SNAP_FRAMES` | b17 | |
| XML | `XML` | robot_arm_scene b17 | 원래 영어라 그대로 |

### 변수와 인자 (10장)

| 한국어 | 영어 | 쓰인 곳 | 비고 |
|---|---|---|---|
| 손목 | `wrist` | b01 b03 b11 b14 human_model retarget_tools | |
| 위팔, 아래팔 (b01의 벡터) | `upper`, `fore` | b01 | 팔꿈치에서 어깨, 손목으로 가는 벡터 |
| 코사인 | `cosine` | b01 b13 | |
| 사이각_도 (변수) | `angle_deg` | b01 b10 | |
| 영어_이름 | `english_names` | b02 | |
| 자세들 | `poses` | b03 b04 b13 | |
| 비틀기 | `twist` | b03 | |
| 각 | `q` | b03 b13 human_model | 관절각 네 개의 목록 |
| 가, 나 | `a`, `b` | skeleton_tools b04 b13 | 뼈 양 끝의 이름(skeleton_tools, b04), 각을 재는 두 점(b13) |
| 장치 | `device` | b05 b06 b07 b08 b15 pose_model | |
| 이미지 | `image` | b05 b06 b07 b08 b15 pose_model | |
| 가중치 | `weights` | pose_model | |
| 텐서 | `tensor` | pose_model | |
| 파일 | `file_name` | b06 | |
| 점수 | `score` | b06 | 사람 한 명의 점수 |
| 점_점수 | `point_scores` | b06 | |
| 보임 | `visible` | skeleton_tools b06 | |
| 굵기 | `linewidth` | skeleton_tools b06 b08 | |
| 담기 | `store` | b07 | 갈고리(hook)가 히트맵을 넣어 두는 사전 |
| 층, 입력, 출력 | `layer`, `inputs`, `output` | b07 | 갈고리 함수의 인자 |
| 히트맵 | `heatmaps` | b07 | |
| 상자_안 | `crop` | b07 | |
| 맵 | `hmap` | b07 | 키포인트 하나의 히트맵 |
| 높은_칸 | `high_cells` | b07 | |
| 초점_px | `focal_px` | b08 camera_tools | |
| 시야각_도 | `fovy_deg` | b08 human_scene | MuJoCo의 세로 시야각(fovy) |
| R_세계_카메라 | `R_world_camera` | b08 | |
| R_카메라_세계 | `R_camera_world` | camera_tools | |
| 상태 | `state` | b08 b17 | 사람 인형 장면의 MuJoCo `MjData` |
| 최고 | `best` | b08 | |
| P왼, P오 | `P_left`, `P_right` | b09 | |
| 픽셀왼, 픽셀오 | `px_left`, `px_right` | b09 | |
| 손목_세계 | `wrist_world` | b09 b10 | |
| 복원 | `recon` | b09 | |
| 흔들린 | `noisy` | b09 | |
| 오차_mm (b09의 변수) | `errors_mm` | b09 | |
| 잡음_px | `noise_px` | b09 b16 b17 wave_data | |
| 반 | `half` | b10 | |
| 부호 | `sign` | b10 b11 | |
| P들 | `Ps` | b10 camera_tools retarget_tools | 투영 행렬 목록 |
| 픽셀들 | `pixels` | b10 camera_tools retarget_tools | |
| 복원들 | `recons` | b10 | |
| 오차 | `errors` | b10 b16 | |
| 손목_방향 | `wrist_direction` | b11 | |
| 픽셀 (b11) | `pixel` | b11 | 픽셀 하나 |
| 판별식 | `disc` | b11 | |
| 밀린_팔꿈치 | `pushed_elbow` | b11 | |
| 후보, 후보들 | `candidate`, `candidates` | b11 | |
| 손목_후보들 | `wrist_candidates` | b11 | |
| 참값들, 잰값들 | `truths`, `measured` | b12 | |
| 창 | `window` | b12 | |
| 걸러진 | `filtered` | b12 b16 | |
| 참값 | `truth` | b12 b17 wave_data | |
| 거르개들, 거르개 | `filters`, `filt` | b12 | 내장 함수 `filter`와 겹치지 않는 이름 |
| 구간 | `first_2s` | b12 | 그림에 그리는 처음 2초를 고르는 참/거짓 배열 |
| 왼, 오른 (b12의 변수) | `left`, `right` | b12 | 두 손목을 거른 값 |
| 카메라들 (b13) | `cameras` | b13 | 카메라 이름 → 위치 사전 |
| 카메라_이름 | `camera_name` | b13 | |
| 세_점 | `arm_ids` | b13 retarget_tools | 오른어깨, 오른팔꿈치, 오른손목의 번호 |
| 참 (b13) | `true_deg` | b13 | |
| 줄 (b13) | `parts` | b13 | 출력 한 줄을 이루는 조각 목록 |
| 픽셀 (b13) | `pixels` | b13 | 세 점을 투영한 픽셀 |
| 관절_매핑 | `joint_map` | b14 | |
| 손끝 (b14) | `tip_q` | b14 | 손끝 매핑이 낸 관절각 |
| 로봇_손 | `robot_hand` | b14 | |
| 얼굴 | `face` | b15 | |
| 반폭 | `half_width` | b15 | |
| 가린 | `blurred` | b15 | |
| 키포인트_기록 | `keypoint_record` | b15 | |
| 판 | `img` | b15 | 그림 칸에 그릴 이미지(원본과 흐린 것) |
| 참_팔, 복원_팔 | `true_arm`, `recon_arm` | b16 | |
| 참_각 | `true_deg` | b16 | |
| 잰_각 (b16) | `measured_deg` | b16 | 도 단위 |
| 최종_각 | `final_deg` | b16 | |
| 잰_각 (b17) | `measured_q` | b17 | rad 단위 |
| 목표_각, 실제_각 | `target_q`, `actual_q` | b17 | rad |
| 프레임, 프레임들 | `image`, `images` | b17 | 렌더러가 그린 그림 |
| 차이 | `diff` | b17 | |
| 쪽 | `side` | human_model human_scene | human_model에서는 +1(왼팔), -1(오른팔), human_scene에서는 `"left"`, `"right"` |
| 오른팔_각, 왼팔_각 (인자) | `right_arm`, `left_arm` | human_model b04 b08 b11 b13 b14 wave_data | `keypoints_3d`의 인자 |
| 어깨_가운데, 엉덩이_가운데 | `shoulder_mid`, `hip_mid` | human_scene | |
| 몸, 손, 발 | `body`, `hand`, `foot` | human_scene | |
| 위 (사람장면) | `up` | human_scene | 카메라의 위쪽 축 |
| 위, 아래 (따라하기) | `upper`, `fore` | retarget_tools | 평면의 위팔, 아래팔 벡터 |
| 픽셀 (따라하기) | `cam_pixels` | retarget_tools | 카메라 한 대의 (프레임, 17, 2) 배열. 목록 `pixels`와 겹치지 않게 지음 |
| 색 | `rgba` | human_scene robot_arm_scene | MuJoCo의 `rgba` 속성 |
| 실물, 접촉 | `solid`, `contact` | robot_arm_scene | `contact`는 반투명 목표 팔의 충돌을 끄는 XML 조각 |

### 뜻이 다른 것 (10장)

| 한국어 | 10장 영어 | 다른 장 | 까닭 |
|---|---|---|---|
| 가, 나 | `a`, `b` (skeleton_tools b04 b13), `name_a`, `name_b` (human_scene) | 4장 `data_a`, `data_b` (MjData 두 판) 등 | 뼈 양 끝의 이름과 두 점입니다. human_scene에서는 캡슐 양 끝의 키포인트 이름이라 `name_`을 붙였습니다 |
| 각 | `q` (b03 b13 human_model) | 3장 `angle` | 10장의 `각`은 관절각 네 개의 목록이라 3장 `관절각` → `q`를 따랐습니다. 3장 파일(arm_tools, two_link) 안의 `각`은 3장대로 `angle`입니다 |
| 팔_점들 | `arm_points` (human_model: 쪽과 네 관절각 → 팔꿈치, 손목의 3D 위치) | 3장 `arm_points` (two_link: 두 관절각 → 바닥, 팔꿈치, 손끝 세 점) | 노트 0절의 제안대로 둘 다 `arm_points`입니다. 모듈이 달라 겹치지 않습니다 |
| 굵기 | `linewidth` (draw_skeleton), `radius` (human_scene의 capsule) | 다른 장 `width` | matplotlib 선 굵기와 MuJoCo 캡슐 반지름입니다 |
| 번호 | `INDEX` | 다른 장 `index`, `number`, `body_id` | 10장의 `번호`는 모듈 상수(이름 → 번호 사전)입니다 |
| 색 | `rgba` | 다른 장 `color`, `colors` | MuJoCo 속성 이름을 따랐습니다 |
| 상태 | `state` (b08 b17) | 7장 `status` | MuJoCo의 `MjData`입니다. b08, b17은 Keypoint R-CNN의 `model`이나 로봇 팔의 `model`, `data`와 함께 쓰여서 사람 인형 쪽을 `scene`, `state`라 불렀습니다(노트 0절) |
| 모델 | `model` | | b05~b08, b15에서는 Keypoint R-CNN, b17에서는 로봇 팔의 MuJoCo `MjModel`입니다. 파일이 달라 같은 이름입니다 |
| 손끝 | `tip_q` (b14) | 3장 `tip` | b14의 `손끝`은 손끝 매핑이 낸 관절각입니다 |
| 위, 아래 | `upper`, `fore` (retarget_tools), `up` (human_scene) | 다른 장 `upper`, `top`, `lower`, `bottom` | 따라하기의 위팔, 아래팔 벡터와 사람장면의 카메라 위쪽 축입니다 |
| 위팔, 아래팔 | `upper`, `fore` (b01의 벡터) | 3장 `UPPER_ARM`, `FOREARM` (로봇 팔 길이) | 10장의 사람 팔 길이는 `UPPER_ARM_LENGTH`, `FOREARM_LENGTH`입니다 |
| 오차, 오차_mm | `errors` (b10 b16), `errors_mm` (b09 배열), `rms_mm` (b12 함수) | 다른 장 `error`, `error_mm` | 여러 값의 배열과 RMS 오차를 내는 함수입니다 |
| 오른팔_각 | `right_arm` (keypoints_3d의 인자), `right_arm_angles` (wave_data의 함수) | | 노트 0절의 제안대로 나눴습니다 |
| 사이각_도 | `angle_deg` (b01 b10 변수), `angle_between_deg` (b13 함수) | | |
| 잰_각 | `measured_deg` (b16), `measured_q` (b17) | | b16은 도, b17은 rad입니다 |
| 카메라들 | `cameras` (b13 지역 사전), `CAMERAS` (wave_data 상수) | | |
| 픽셀 | `pixel` (b11), `pixels` (b13), `cam_pixels` (retarget_tools) | | 픽셀 하나, 세 점의 픽셀, 카메라 한 대의 배열입니다 |
| 줄, 줄들 | `parts` (b13), `rows` (camera_tools) | 다른 장 `line`, `row`, `lines` | b13은 출력 조각, camera_tools는 DLT 행렬의 줄입니다 |
| 답들 | `solutions` (retarget_tools) | 7장 `replies` | 역기구학의 답이라 3장 `답` → `solutions`를 따랐습니다 |
| 차이 | `diff` (b17) | 다른 장 `max_diff` | |
| 출력 | `output` (b07 갈고리의 인자) | 다른 장 `OUT_DIR`, `verbose` | 갈고리 함수의 셋째 인자(층의 출력)입니다 |
| 파일 | `file_name` (b06) | 다른 장 `file`, `filename`, `path` | |
| 판 | `img` (b15) | 다른 장 `edition` | |
| 프레임, 프레임들 | `image`, `images` (b17) | 다른 장 `frame`, `frames` | 렌더러가 그린 그림이라 노트의 표대로 `images`로 썼습니다 |
| 후보 | `candidate` (b11) | 다른 장 `candidates` | 하나라서 단수입니다 |
| 접촉 | `contact` (robot_arm_scene) | 다른 장 `touch` | 목표 팔의 충돌을 끄는 MuJoCo 속성 조각(`contype`, `conaffinity`)입니다 |
| 점 | `point` (retarget_tools) | 다른 장 `points` | 점 하나입니다 |
| 코사인 | `cosine` | 다른 장 `a_cos` | |

### 출력과 데이터 문자열 (10장)

| 한국어 | 영어 | 쓰인 곳 | 비고 |
|---|---|---|---|
| 키포인트 이름 `코`, `왼눈`, `오른눈`, `왼귀`, `오른귀`, `왼어깨`, `오른어깨`, `왼팔꿈치`, `오른팔꿈치`, `왼손목`, `오른손목`, `왼엉덩이`, `오른엉덩이`, `왼무릎`, `오른무릎`, `왼발목`, `오른발목` | `nose`, `left_eye`, `right_eye`, `left_ear`, `right_ear`, `left_shoulder`, `right_shoulder`, `left_elbow`, `right_elbow`, `left_wrist`, `right_wrist`, `left_hip`, `right_hip`, `left_knee`, `right_knee`, `left_ankle`, `right_ankle` | skeleton_tools와 `INDEX`를 쓰는 파일 | COCO와 torchvision의 이름. `KEYPOINT_NAMES`의 값이자 `INDEX`의 키 |
| 쪽 이름 `"왼"`, `"오른"`과 부위 `"어깨"`, `"팔꿈치"`, `"손목"`, `"엉덩이"`, `"무릎"`, `"발목"` | `"left"`, `"right"`와 `"_shoulder"`, `"_elbow"`, `"_wrist"`, `"_hip"`, `"_knee"`, `"_ankle"` | human_model human_scene skeleton_tools | 원본은 `이름 + "어깨"`(사람모델), `쪽 + "어깨"`(사람장면), 영문판은 `name + "_shoulder"`, `side + "_shoulder"`로 키포인트 이름을 만듦. skeleton_tools의 색은 이름의 앞머리(`left`, `right`)로 고름 |
| 사전 키 `"상자"`, `"점수"`, `"키포인트"`, `"키포인트_점수"` | `"boxes"`, `"scores"`, `"keypoints"`, `"keypoint_scores"` | pose_model b05 b06 b07 b08 b15 | `find_poses`가 돌려주는 사전. torchvision 출력의 키에 맞춤 |
| 관절 이름 `"어깨_옆들기"`, `"어깨_앞들기"`, `"어깨_비틀기"`, `"팔꿈치"` | `"shoulder_abduction"`, `"shoulder_flexion"`, `"shoulder_rotation"`, `"elbow"` | human_model | 3장 `팔도구.py` 형식의 팔 사슬 |
| MuJoCo 이름 `격자`, `바닥재` | `grid`, `floor_mat` | human_scene | 카메라 `cam`은 그대로 |
| MuJoCo 이름 `{이름}_위팔`, `{이름}_아래팔`, `{이름}_어깨`, `{이름}_팔꿈치` | `{name}_upper_arm`, `{name}_forearm`, `{name}_shoulder`, `{name}_elbow` | robot_arm_scene | 팔 이름 `로봇`, `목표` → `robot`, `target` |
| MuJoCo 카메라 `정면` | `front` | robot_arm_scene b17 | |
| 카메라 이름표 `"정면"`, `"오른쪽 앞"`, `"왼쪽 앞"`, `"오른쪽 45도"`, `"위"` | `"front"`, `"front right"`, `"front left"`, `"right 45 deg"`, `"above"` | b08 b13 | 출력과 그림 제목 |
| 자세 이름 `"차렷"`, `"손 흔들기"` | `"at attention"`, `"waving"` | b03 b04 b13 | |
| 그림 제목 `"가만히"`, `"흔드는 중"` | `"still"`, `"waving"` | b12 | |
| 출력 머리 `"저장:"` | `"Saved:"` | 그림을 저장하는 예제 | |
| 출력 단위 도, 초, →, ÷ | `deg`, `s`, `->`, `/` | 출력 문구 | 그림 속 글자도 같음 |
| 그림 파일과 사진 파일 이름 | `body3d.png` 등 8개, `athlete_1913.jpg`, `runners_1912.jpg` | b04 b06 b07 b08 b12 b15 b16 b17, pose_model | 원래 영어라 그대로 |

### 노트 대응표와 다른 것 (10장)

- `세_점`(따라하기의 `오른팔_복원` 안): 노트의 표는 `ARM_IDS`입니다. 함수 안의 지역 변수라서 b13과 같은 `arm_ids`로 썼습니다.
- `b02`의 `낱말`, `옮김`, `조각`: 노트의 표는 `words`, `translated`, `part`입니다. 영문판은 이름 목록이 COCO 이름 그대로라서 우리말로 옮기는 세 줄이 없고, 두 목록을 바로 비교합니다(노트 0절의 제안). 그래서 이 세 이름은 쓰이지 않습니다.
- 노트의 표에 없던 이름은 위 표에 있습니다. `가`, `나`(사람장면) → `name_a`, `name_b`, `굵기`(사람장면) → `radius`, `픽셀`(b11, b13, 따라하기) → `pixel`, `pixels`, `cam_pixels`, `점`(따라하기) → `point`, `잰_각`(b17) → `measured_q`, `프레임`(b17) → `image`, `카메라_이름` → `camera_name`, `손목_방향` → `wrist_direction`, `후보` → `candidate`, `오차`(b10, b16) → `errors`, `걸러진` → `filtered`, `왼`, `오른`(b12) → `left`, `right`, `각`(b03, b13, 사람모델) → `q`입니다.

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

## 12장 (12-pid)

2026-12-02에 더했습니다. 12장 예제(수업 판, 로봇 과정 저장소에 스테이징된 `src/12-pid/`)의 파이썬 25개(예제 19개, 도우미 모듈 6개)를 옮길 때 쓴 이름입니다. 파일 이름 대응표는 `12-pid/README.md`에 있습니다. 노트(`../ch12/notes.md` 0절)의 "영어 이름 대응표"와 노트의 코드 조각을 따랐고, 표와 다르게 옮긴 이름은 맨 아래 "노트 대응표와 다른 것 (12장)"에 적었습니다. 위 장들과 같은 한국어 이름은 같은 영어 이름으로 옮겼습니다(`그림` → `fig`, `칸` → `ax`, `칸들` → `axes`, `모델`, `데이터` → `model`, `data`, `생성기` → `rng`, `렌더러` → `renderer`, `경우들` → `cases`, `실제` → `actual`, `비율` → `ratio`, `설정` → `settings`, `프레임` → `frame`, `제목` → `title`). `그림도구.py`는 4장의 파일과 한 글자도 같아서 4장의 영문판 `frame_tools.py`를 그대로 썼습니다(첫 줄의 원본 주소만 12장 폴더). 뜻이 달라 다르게 옮긴 것은 "뜻이 다른 것 (12장)" 표에 적었습니다. 기호 이름(`J`, `Ku`, `Tu`, `L1`, `L2`, `XML`, `kp`, `ki`, `kd`)과 짧은 이름(`x`, `n`, `t`, `k`, `i`, `j`, `a`, `b`)은 그대로입니다.

이 절의 이름 표는 8장처럼 열이 넷입니다(한국어, 영어, 쓰인 곳, 비고). 쓰인 곳의 `b05`, `pendulum_scene` 같은 이름은 `12-pid/` 안의 파일입니다. 이 대응은 코드에서 뽑았습니다. 원본과 영문판을 같은 규칙으로 토큰의 자리표로 바꾸면 두 파일의 모양이 같으므로, 같은 자리에 나온 원본 이름과 영어 이름이 짝입니다(식별자 짝 166개).

### 모듈 (12장)

| 한국어 | 영어 | 쓰인 곳 | 비고 |
|---|---|---|---|
| 피아이디 | `pid` | b02 b03 b04 b05 b06 b07 b08 | 열 줄짜리 이산 PID. 클래스 이름 `PID`는 그대로 |
| 진자장면 | `pendulum_scene` | b02 b03 b04 b05 b06 b07 b08 b09 b10 b11 b13 b14 b15 b16 | 모터 하나로 돌리는 진자의 MJCF와 제어 고리 `run` |
| 계단지표 | `step_metrics` | b02 b06 b07 b08 b09 b11 b13 b15 | 계단 응답(step response)의 지표. 안의 함수 `step_metrics`와 이름이 같음 |
| 실전PID (파일) | `practical_pid` | b09 b10 b11 b13 b15 b16 b18 b19 | 클래스는 `PracticalPID` |
| 세로팔 | `vertical_arm` | b17 b18 b19 | 세로로 선 2관절 팔의 MJCF와 관절별 제어 고리 `run` |
| 그림도구 | `frame_tools` | b17 | 4장의 `frame_tools.py`와 같은 파일(4장 절). 11장의 `그림도구`는 다른 파일이라 `plot_tools` |

### 클래스와 함수 (12장)

| 한국어 | 영어 | 쓰인 곳 | 비고 |
|---|---|---|---|
| PID | `PID` (그대로) | pid b02 b03 b04 b05 b06 b07 b08 | 적분을 먼저 더하고 출력을 냄 |
| 박자PID | `TickPID` | b08 | 주기를 곱하고 나누지 않는 PID. 박자는 제어기를 한 번 부르는 한 주기(tick) |
| 실전PID | `PracticalPID` | practical_pid b09 b10 b11 b13 b15 b16 b18 b19 | 출력을 낸 뒤에 적분을 더함 |
| 실행 (진자장면) | `run` | pendulum_scene b02 b03 b04 b05 b06 b07 b08 b09 b10 b11 b13 b15 | `run(controller, target, duration=3.0, period=0.01, noise=0.0, torque_limit=50.0, seed=0)` |
| 실행 (세로팔) | `run` | vertical_arm b18 b19 | `run(controllers, target, duration, gravity_comp=False, payload=0.0, period=0.01, start=(-np.pi / 2, 0.0))` |
| 계단_지표 | `step_metrics` | step_metrics b02 b06 b07 b08 b09 b11 b13 b15 | `step_metrics(times, values, start, goal, band=0.02)` |
| 지표_글 | `metrics_text` | step_metrics b02 b06 b07 b08 b09 b11 b15 | 지표 넷을 한 줄 글로 |
| 초 (지표_글 안의 함수) | `seconds_text` | step_metrics | 숫자가 없으면 줄표를 돌려줌 |
| 중력_토크 | `gravity_torque` | b01 | |
| 적분항도_적기 | `log_integral_too` | b09 | 제어기를 감싸 적분항을 함께 적는 감싸개(wrapper) |
| 호출 | `call` | b09 | 감싸개가 돌려주는 안쪽 함수 |
| 목표 (함수) | `target` | b10 b18 b19 | 시각을 받아 그때의 목표를 돌려줌 |
| 달리기 | `run_point` | b12 | 0.1초 늦는 1차원 점 로봇 |
| 커지는_비율 | `growth_ratio` | b12 | |
| 중력_계산기 | `gravity_model` | b15 | 각도를 받아 `qfrc_bias`를 돌려주는 함수를 만듦 |
| 중력 (함수) | `gravity` | b15 | `gravity_model` 안의 함수이고 `with_feedforward`의 인자 |
| 앞먹임_붙이기 | `with_feedforward` | b15 | 앞먹임은 피드포워드(feedforward) |
| 계단식 | `cascade` | b16 | 계단식 제어(cascade control) |
| 한_고리 | `single_loop` | b16 | |
| 장면 | `scene` | vertical_arm b17 | `scene(payload=0.0)`. 짐을 받아 MJCF 글을 만드는 함수. 8장의 상수 `장면`은 `SCENE` |
| 프레임격자 | `frame_grid` | frame_tools b17 | 4장과 같음 |
| 제어기들 (b19의 함수) | `make_controllers` | b19 | 값을 담은 `제어기들`은 `controllers` |
| 성적 | `score` | b19 | 목표마다의 도착 시각과 끝 오차 |

### 상수 (12장)

| 한국어 | 영어 | 쓰인 곳 | 비고 |
|---|---|---|---|
| XML | `XML` (그대로) | pendulum_scene b03 b05 b14 b15 b16 | 진자의 MJCF 글. 액추에이터 이름 `모터`만 `motor`로 바뀜 |
| L1, L2 | `L1`, `L2` (그대로) | vertical_arm | 0.30m, 0.25m |
| 토크_한계 (세로팔) | `TORQUE_LIMIT` | vertical_arm b18 b19 | 어깨 20N·m, 팔꿈치 8N·m의 배열. 진자장면의 인자 `토크_한계`는 `torque_limit` |
| 목표 (모듈에서 한 번 정한 값) | `TARGET` | b01 b02 b03 b04 b05 b06 b07 b08 b11 b13 b15 b16 | 노트 대응표는 `target`. 노트의 코드 조각처럼 대문자로 씀. b09만 조각처럼 `target` |
| 최대_속도 | `MAX_SPEED` | b16 | 2.0rad/s |
| 주기 (b12 b19의 고정값) | `PERIOD` | b12 b19 | 0.02초, 0.01초. 인자와 속성 `주기`는 `period` |
| 늦음 | `DELAY` | b12 | 0.1초. 노트 대응표는 `delay` |
| 늦은_박자 | `DELAY_TICKS` | b12 | 노트 대응표는 `delay_ticks` |
| 목표들 | `TARGETS` | b19 | 목표 자세 넷. 노트 대응표는 `targets` |
| 머무름 | `DWELL` | b19 | 한 목표에 머무는 2초. 노트 대응표는 `dwell` |

### 변수와 인자 (12장)

| 한국어 | 영어 | 쓰인 곳 | 비고 |
|---|---|---|---|
| 목표 | `target` | pid pendulum_scene practical_pid vertical_arm b08 b09 b10 b18 b19 | 함수의 인자(pid, practical_pid, 두 `run`, b08의 `TickPID`)와 b09의 값. b10 b18 b19에서는 함수 |
| 목표값 | `target_value` | pendulum_scene vertical_arm b09 b15 | 한 주기의 목표 한 값 |
| 목표값 | `goal` | step_metrics | `step_metrics`의 인자 |
| 시작값 | `start` | step_metrics | `step_metrics`의 인자 |
| 시작 | `start` | vertical_arm | `vertical_arm.run`의 인자. 처음 자세 (어깨, 팔꿈치) |
| 측정 | `measured` | pid practical_pid b08 b09 b15 | 제어기에 넘기는 잰 값 |
| 오차 | `error` | pid practical_pid b08 b12 | |
| 적분 | `integral` (속성 `self.integral`) | pid b08 b12 | 오차 × 시간을 쌓은 값. pid와 b08에서는 속성, b12에서는 지역 변수 |
| 미분 | `derivative` | pid practical_pid b08 b12 | |
| 이전_오차 | `prev_error` (속성 `self.prev_error`) | pid b08 b12 | 한 주기 전의 오차. pid와 b08에서는 속성, b12에서는 지역 변수 |
| 주기 | `period` | pid pendulum_scene practical_pid vertical_arm b02 b03 b04 b05 b06 b07 b08 b09 b10 b11 b13 b16 | 제어 주기(초). 인자, 속성, b07 b08의 반복 변수, b11의 값 |
| 제어기 | `controller` | pendulum_scene vertical_arm b08 b09 b15 b16 | |
| 제어기들 | `controllers` | vertical_arm b18 | 관절마다 하나씩인 목록 |
| 시간 | `duration` | pendulum_scene vertical_arm b02 b03 b04 b05 b06 b07 b08 b09 b10 b11 b13 b15 b16 b18 b19 | 돌리는 길이(초) |
| 잡음 | `noise` | pendulum_scene b11 | 각도 센서 잡음의 표준편차(rad) |
| 토크_한계 | `torque_limit` | pendulum_scene b03 b09 | 진자장면 `run`의 인자 |
| 시드 | `seed` | pendulum_scene | 5장의 `씨앗`과 같은 영어 이름 |
| 모델 | `model` | pendulum_scene vertical_arm b03 b05 b14 b15 b16 b17 | |
| 데이터 | `data` | pendulum_scene vertical_arm b03 b05 b14 b15 b16 b17 | |
| 생성기 | `rng` | pendulum_scene | |
| 한_주기_걸음 | `steps_per_period` | pendulum_scene | 제어 주기 하나에 드는 시뮬레이션 걸음 수 |
| 기록 | `log` | pendulum_scene vertical_arm b02 b04 b05 b06 b07 b08 b09 b10 b11 b12 b13 b15 b16 b18 b19 | 두 `run`과 b16이 돌려주는 사전, b12의 위치 목록 |
| 각도 | `angle` | pendulum_scene b01 b15 | |
| 잰_각도 | `measured_angle` | pendulum_scene | 잡음이 섞인 각도 |
| 요청 | `request` | pendulum_scene practical_pid | 제어기가 달라고 한 토크(자르기 전) |
| 실제 | `actual` | pendulum_scene | 한계로 자른 뒤의 토크 |
| 이름 | `name` | pendulum_scene vertical_arm b08 b10 b12 b13 b15 b16 b17 b18 b19 | 기록의 열쇠, 출력 머리말, 범례의 글 |
| 값 | `value`, `values` | pendulum_scene step_metrics vertical_arm b16 | 한 값은 `value`, 배열이나 목록은 `values` |
| 시각 | `times` | step_metrics b02 | 시각 배열. 기록의 열쇠는 `"time"` |
| 띠 | `band` | step_metrics | 정착을 판정하는 ±2% 띠 |
| 변화 | `change` | step_metrics | |
| 진행 | `progress` | step_metrics | 0에서 출발해 1이 목표 |
| 지표 | `metrics` | step_metrics b02 b13 | 지표 넷을 담은 사전 |
| 밖 | `outside` | step_metrics b05 b12 b19 | 띠 밖에 있는 표본의 참거짓 배열 |
| 출력_한계 | `output_limit` | practical_pid b09 b16 b18 b19 | |
| 와인드업 | `windup` | practical_pid b09 | 와인드업(windup) 방지 방식의 선택지 |
| 미분_대상 | `derivative_on` | practical_pid b10 | 무엇을 미분할지의 선택지 |
| 필터_알파 | `filter_alpha` | practical_pid b11 | 1이면 거르지 않음 |
| 적분_구간 | `integral_zone` | practical_pid b15 b18 b19 | 오차가 이 안일 때만 적분(적분 분리) |
| 적분_시간 | `integral_time` | practical_pid | 적분 시간 `kp / ki` |
| 미분_시간 | `derivative_time` | practical_pid | 미분 시간 `kd / kp` |
| 역계산_이득 | `back_calc_gain` (속성 `self.back_calc_gain`) | practical_pid | 역계산(back-calculation)의 되돌림 이득 |
| 적분항 | `integral_term` (속성 `self.integral_term`) | practical_pid b09 | `PracticalPID`의 속성. ki를 곱한 적분 |
| 적분항 (b09의 목록), 적분항들 | `integral_terms` | b09 | 부를 때마다의 적분항을 모은 목록과 감싸개의 인자 |
| 거른_값 | `filtered` (속성 `self.filtered`) | practical_pid | 저역통과 필터를 거친 미분할 신호 |
| 앞먹임 | `feedforward` | practical_pid vertical_arm b15 | |
| 대상 | `signal` | practical_pid | 미분할 신호(`-measured` 또는 `error`) |
| 대상 | `derivative_on` | b10 | b10의 반복 변수. `derivative_on=`에 그대로 넘김 |
| 새_값 | `new_value` | practical_pid | |
| 출력 | `output` | practical_pid | 한계로 자른 값 |
| 쌓을_오차 | `error_to_add` | practical_pid | |
| 잰_값_도 | `measured_deg` | b01 | 4장에서 잰 각도(도) |
| 멈춘_각도 | `stop_angle` | b01 | |
| 각도_도 | `angle_deg` | b02 b04 b05 b14 b16 | |
| 꼭대기 | `peak` | b02 | 가장 높은 표본의 번호 |
| 비율 | `ratio` | b02 | |
| 우리_것 | `ours` | b03 | |
| 위치_액추에이터 | `position_actuator` | b03 | |
| 차이 | `diff` | b03 | |
| 앞 | `first` | b04 | 처음 1초 |
| 뒤 | `last` | b04 | b04의 마지막 1초 |
| 뒤 | `late` | b11 | b11에서 2초 뒤를 고르는 참거짓 배열. 노트의 코드 조각을 따름 |
| 질량_행렬 | `mass_matrix` | b05 | |
| 중력_용수철 | `gravity_spring` | b05 | |
| 임계_kd | `critical_kd` | b05 | 임계 감쇠가 되는 kd |
| 멈춘 | `settled` | b05 | 마지막 0.5초의 평균 각도 |
| 자리_잡음 | `settle_text` | b05 | |
| ki_박자 | `ki_tick` | b08 | |
| kd_박자 | `kd_tick` | b08 | |
| 방식 | `mode` | b09 | |
| 한계 | `limit` | b09 | |
| 토크 | `torque` | vertical_arm b09 | b09 감싸개 안의 값, `vertical_arm.run`의 목록 |
| 위, 아래 (그래프 칸) | `top`, `bottom` | b09 b10 b16 | |
| 아래, 위, 가운데 (b12) | `low`, `high`, `mid` | b12 | 이분 탐색의 두 끝과 가운데 |
| 바뀐_뒤 | `after_change` | b10 | |
| 알파 | `alpha` | b11 | |
| 시간_상수 | `time_constant` | b11 | |
| 초 | `seconds` | b12 | `run_point`의 인자 |
| 바람 | `wind` | b12 | |
| 속도 | `speed` | b12 | b12의 속도 명령. b16 기록의 열쇠는 `"speed"` |
| 올라가며_지남 | `upward_crossings` | b12 | |
| 처방 | `recipes` | b12 | 지글러-니콜스(Ziegler-Nichols) 표의 세 처방 |
| 정착 | `settle` | b12 b13 | b12의 글자, b13의 배열. 지표의 열쇠도 `"settle"` |
| 오버슈트 | `overshoot` | b13 | b13의 배열. 지표의 열쇠도 `"overshoot"` |
| kp들 | `kp_values` | b13 | |
| kd들 | `kd_values` | b13 | |
| 가장_빠른 | `fastest` | b13 | |
| 가장_빠른_얌전한 | `fastest_gentle` | b13 | |
| 조건 | `masked` | b13 | 오버슈트 5% 이하가 아닌 칸을 nan으로 가린 배열 |
| 그림판 | `image` | b13 | `imshow`가 돌려준 것 |
| 글 | `label` | b13 | 격자 칸에 적는 글 |
| 식 | `formula` | b14 | |
| 질량_배율 | `mass_scale` | b15 | |
| 분리 | `zone` | b15 b18 b19 | 적분 분리의 5도(rad). b19에서는 `make_controllers`의 인자 |
| 경우들 | `cases` | b15 b19 | |
| 속도_제어기 | `velocity_controller` | b16 | |
| 목표_속도 | `target_speed` | b16 | |
| 각속도 | `joint_velocity` | b17 | 두 관절의 `qvel`에 넣는 값 |
| 자세들_도 | `poses_deg` | b17 | |
| 자세 | `pose` | b17 | (어깨, 팔꿈치) 각도 한 쌍 |
| 프레임들 | `frames` | frame_tools b17 | |
| 렌더러 | `renderer` | b17 | |
| 열 | `cols` | frame_tools b17 | |
| 보상 | `comp` | b18 b19 | 중력 보상을 켤지 |
| 중력_보상 | `gravity_comp` | vertical_arm b18 b19 | `vertical_arm.run`의 인자 |
| 짐 | `payload` | vertical_arm b19 | 손끝에 든 짐의 질량(kg) |
| 아는_모델 | `known_model` | vertical_arm | 제어기가 아는 팔(짐 없음) |
| 아는_데이터 | `known_data` | vertical_arm | |
| 팔꿈치_도 | `elbow_deg` | b18 | |
| 든_뒤 | `after_lift` | b18 | |
| ki_배율 | `ki_scale` | b19 | |
| kd_배율 | `kd_scale` | b19 | |
| 오차_도 | `error_deg` | b19 | |
| 도착들 | `arrivals` | b19 | |
| 끝_오차 | `end_errors` | b19 | |
| 구간 | `segment` | b19 | |
| 조각 | `chunk` | b19 | |
| 끝 | `end` | b19 | 머무름이 끝날 때의 오차 평균 |
| 평균_도착 | `mean_arrival` | b19 | |
| 못_감 | `missed` | b19 | |
| 설정 | `settings` | b19 | |
| 도착_글 | `arrival_text` | b19 | |
| 관절 | `joint` | b19 | |
| 그림 | `fig` | frame_tools b02 b04 b05 b06 b09 b10 b13 b16 b19 | |
| 칸 | `ax` | frame_tools b02 b04 b05 b06 b13 | |
| 칸들 | `axes` | frame_tools b19 | |
| 프레임, 제목, 제목들, 파일, 행, 높이, 너비 | `frame`, `title`, `titles`, `filename`, `rows`, `height`, `width` | frame_tools | 4장 `frame_tools.py`와 같음 |

### 뜻이 다른 것 (12장)

| 한국어 | 12장 영어 | 다른 장 | 까닭 |
|---|---|---|---|
| 목표 | `TARGET` (모듈에서 한 번 정한 값), `target` (인자, b09의 값, b10 b18 b19의 함수) | 3장 `target`, 4장 `t_end`, 5장 `GOAL`, `goal`, 8장 `target` | 모듈 맨 위의 목표 각도는 노트의 코드 조각처럼 대문자입니다. 제어기와 `run`의 인자는 소문자입니다. b10 b18 b19의 `목표`는 시각을 받아 목표를 돌려주는 함수입니다 |
| 목표값 | `target_value` (pendulum_scene vertical_arm b09 b15), `goal` (step_metrics) | | 한 주기에 쓰는 목표 한 값과, 계단 응답이 가려는 값입니다(노트 대응표대로) |
| 실행 | `run` (pendulum_scene, vertical_arm) | 5장 `execute` | 두 모듈에 하나씩 있고 인자가 다릅니다. 두 `run`을 함께 불러오는 파일은 없습니다 |
| 제어기들 | `controllers` (vertical_arm의 인자, b18), `make_controllers` (b19의 함수) | | b19의 `제어기들`은 제어기 둘을 만드는 함수입니다 |
| 대상 | `signal` (practical_pid), `derivative_on` (b10) | | 미분할 신호와, 선택지 `derivative_on`에 넘기는 글자입니다 |
| 정착 | `settle` (b12의 글자, b13의 배열, 지표의 열쇠) | | 모두 정착 시간(settling time)을 가리켜 같은 이름입니다. 출력 문구에서는 `settling`입니다 |
| 뒤 | `last` (b04), `late` (b11) | | 마지막 1초의 표본과, 2초 뒤를 고르는 참거짓 배열입니다 |
| 위, 아래 | `top`, `bottom` (b09 b10 b16), `high`, `low` (b12) | 10장 `up` (위) | 위아래 그래프 칸과, 이분 탐색의 두 끝입니다 |
| 초 | `seconds_text` (step_metrics), `seconds` (b12) | 4장 `seconds` | 초를 글자로 바꾸는 안쪽 함수와, 달리는 시간 인자입니다 |
| 주기 | `period` (인자, 속성, 반복 변수), `PERIOD` (b12 b19) | 3장, 8장 `DT`, 4장, 7장 `PERIOD` | 이 장의 낱말은 제어 주기(control period)입니다. 함수가 전역으로 읽는 고정값만 대문자입니다 |
| 적분항 | `integral_term` (practical_pid), `integral_terms` (b09의 목록) | | b09의 `적분항`은 부를 때마다의 적분항을 모은 목록입니다 |
| 값 | `value` (한 값), `values` (배열과 목록) | 8장 `vals`, `values`, 9장 `values`, 11장 `values`, `value` | |
| 토크_한계 | `torque_limit` (pendulum_scene의 인자), `TORQUE_LIMIT` (vertical_arm의 상수) | | 진자의 한계 한 값과, 두 관절의 한계 배열입니다 |
| 시작, 시작값 | `start` (vertical_arm의 인자), `start` (step_metrics의 인자) | 3장 `start` | 처음 자세와, 계단 응답의 출발 값입니다 |
| 속도 | `speed` (b12, b16 기록의 열쇠) | 3장, 5장 `velocity`, 7장 `speed` | 노트 대응표의 이름입니다 |
| 각속도 | `joint_velocity` (b17) | 4장 `angular_velocity`, `omega`, 8장 `rate` | 두 관절의 `qvel`에 넣는 값입니다(노트 대응표대로) |
| 기록 | `log` | 4장 `record`, 6장 `records`, 7장 `history`, 8장 `log` | 8장과 같습니다 |
| 시각 | `times` (배열), 열쇠 `"time"` | 4장 `times`, 5장 `t`, 6장 `stamp` | |
| 시간 | `duration` | 3장, 7장, 8장 `times`, 4장 `duration` | 돌리는 길이라서 4장 b15와 같은 `duration`입니다 |
| 이름 | `name` | 3장, 11장 `name`, 7장, 8장 `label` | 기록의 열쇠와 출력 머리말을 함께 가리킵니다. 노트의 코드 조각처럼 `name`으로 썼습니다 |
| 끝 | `end` (b19) | 3장 `done`, `end`, 4장 `end`, `t_end` | 머무름이 끝날 때의 오차 평균입니다 |
| 그림도구 | `frame_tools` | 4장 `frame_tools`, 11장 `plot_tools` | 4장의 파일과 한 글자도 같은 파일입니다. 11장의 `그림도구.py`는 방의 평면도를 그리는 다른 파일입니다 |
| 장면 | `scene` (vertical_arm의 함수) | 8장 `SCENE` | 8장은 MJCF 글을 담은 상수이고, 이 장은 짐을 받아 MJCF 글을 만드는 함수입니다 |
| 차이 | `diff` (b03) | 9장 `difference`, 10장, 11장 `diff` | |
| 글 | `label` (b13) | 3장 `fmt`, 6장 `text` | 격자 칸에 적는 글입니다(노트 대응표대로) |
| 자세 | `pose` (b17) | 3장 `orientation`, 7장 `pose` | 관절 각도 한 쌍입니다 |
| 관절 | `joint` (b19) | 7장 `JOINT`, 9장 `joints` | 관절 이름 글자 하나입니다 |
| 구간 | `segment` (b19) | 10장 `first_2s` | 목표 하나에 머무는 구간의 번호입니다 |
| 방식 | `mode` (b09) | 6장 `convention` | 와인드업 방지 방식입니다 |
| 출력 | `output` (practical_pid) | 3장 `verbose`, 6장 `OUT_DIR`, 10장 `output` | 한계로 자른 제어기 출력입니다 |
| 변화 | `change` (step_metrics) | 9장 `change`, 11장 `delta` | |
| 가운데 | `mid` (b12) | 8장 `mid_heading` | 이분 탐색의 가운데 값입니다 |
| 측정 | `measured` | 8장 `MEASUREMENTS`, `measurements` | 제어기에 넘기는 잰 값 하나입니다 |
| 시드 | `seed` | 5장 `씨앗`도 `seed` | 한국어가 달라도 같은 영어 이름입니다 |

### 출력과 데이터 문자열 (12장)

| 한국어 | 영어 | 쓰인 곳 | 비고 |
|---|---|---|---|
| 진자 기록의 열쇠 "시각", "목표", "각도", "잰_각도", "요청", "토크" | `"time"`, `"target"`, `"angle"`, `"measured_angle"`, `"request"`, `"torque"` | pendulum_scene b02 b03 b04 b05 b06 b07 b08 b09 b10 b11 b13 b15 | 순서는 원본과 같음. `"request"`는 제어기가 달라고 한 토크, `"torque"`는 한계로 자른 토크 |
| 팔 기록의 열쇠 "시각", "목표", "각도", "토크", "손끝" | `"time"`, `"target"`, `"angle"`, `"torque"`, `"tip"` | vertical_arm b18 b19 | 순서는 원본과 같음 |
| b16 기록의 열쇠 "시각", "각도", "속도", "목표_속도" | `"time"`, `"angle"`, `"speed"`, `"target_speed"` | b16 | |
| 지표 사전의 열쇠 "상승", "오버슈트", "정착", "오차" | `"rise"`, `"overshoot"`, `"settle"`, `"error"` | step_metrics b02 b13 | 상승 시간(rise time), 오버슈트(overshoot), 정착 시간(settling time), 정상 상태 오차(steady-state error) |
| 선택지 `와인드업`의 값 "없음", "클램핑", "역계산" | `"none"`, `"clamping"`, `"back_calculation"` | practical_pid b09 | 기본값 "클램핑"은 `"clamping"`. 코드가 견주는 글자는 앞의 둘이고, 그 밖의 글자는 모두 역계산으로 감(원본과 같음) |
| 선택지 `미분_대상`의 값 "측정", "오차" | `"measurement"`, `"error"` | practical_pid b10 | 기본값 "측정"은 `"measurement"`. 그 글자가 아니면 모두 오차를 미분함(원본과 같음) |
| MJCF 액추에이터 이름 모터 | `motor` | pendulum_scene b03 | b03의 `XML.replace(...)`에 든 두 글자열도 함께 바꿈. 이름으로 찾는 코드는 없음 |
| MJCF 모델 이름 "세로 2관절 팔" | `vertical two-joint arm` | vertical_arm | 이름을 읽는 코드는 없음. 나머지 이름(pivot, base, upper, lower, shoulder, elbow, tip, side)은 원래 영어 |
| 지표 한 줄의 낱말 "상승", "오버슈트", "정착", "정상 오차" | `rise`, `overshoot`, `settling`, `steady-state error` | step_metrics | 숫자가 없을 때의 줄표 글자는 여섯 글자에서 일곱 글자로(단위 앞 빈칸만큼) |
| 출력 단위 도, 초, →, × | `deg`, `s`, `->`, `*` | 출력 문구 | 숫자와 단위 사이를 한 칸 띄움(`2.54 N·m`, `0.87 s`, `100 Hz`, `2 cm`). N·m, kg·m², ±, ≈는 원본 그대로(6장의 출력 문구는 `Nm`) |
| 출력 "저장:" | `Saved:` | b02 b04 b05 b06 b09 b10 b13 b16 b17 b19 | |
| "못 함" | `never` | b05 b12 | 정착하지 못했을 때 |
| "식으로", "4장에서 잰 값", "처짐", "그때 모터 토크" | `by the formula`, `measured in chapter 4`, `droop`, `motor torque there` | b01 | |
| "처음 1초", "마지막 1초", "흔들림의 가운데" | `first 1 s`, `last 1 s`, `center of the swing` | b04 | |
| "가장 높이", "끝", "끝 ±1도 안에 자리 잡음" | `highest`, `end`, `time to settle within ±1 deg of the end` | b05 | `highest`는 b09 b16에서도, `end`는 b12 b16 b18에서도 같은 낱말 |
| 머리말 "주기를 쓰는 PID", "박자 이득 PID " | `PID with the period`, `PID with tick gains` | b08 | 원본은 빈칸 하나로 폭을 맞춤. 영어는 글자 수가 같음 |
| 출력 머리말로 쓰는 선택지 글자(폭 4) | 선택지 글자 그대로(폭 16) | b09 | `{mode:16s}`. 범례는 `anti-windup: none` 꼴 |
| "오차를 미분", "측정값을 미분" | `derivative of the error`, `derivative of the measurement` | b10 | 출력 머리말과 범례 |
| "목표가 바뀐 순간 요청 토크", "모터가 실제로 낸 가장 큰 토크" | `requested torque at the moment the target changed`, `largest torque the motor actually produced` | b10 | |
| 표 머리 "알파", "시간 상수", "토크 떨림", "각도 떨림", "계단 응답" | `alpha`, `time constant`, `torque jitter`, `angle jitter`, `step response` | b11 | 숫자가 머리글 아래에 오도록 줄에 빈칸을 넣음 |
| "한계 이득 Ku", "흔들림 주기 Tu", "가장 멀리", "±2cm 정착" | `Ultimate gain Ku`, `oscillation period Tu`, `farthest`, `time to settle within ±2 cm` | b12 | 한계 이득(ultimate gain) |
| "가장 빨리 정착", "오버슈트 5% 이하 중 가장 빨리", "정착하지 못한 조합: 3개 / 42개" | `Fastest to settle`, `Fastest with overshoot of 5% or less`, `Did not settle: 3 of 42 combinations` | b13 | |
| "식" | `formula` | b14 | 출력 문구 |
| 경우 이름 "PD", "PD + 앞먹임", "PD + 앞먹임(질량 80%)", "PID", "PID + 앞먹임(질량 80%)", "PID + 적분 분리", "PID + 적분 분리 + 앞먹임(80%)" | `PD`, `PD + feedforward`, `PD + feedforward (mass 80%)`, `PID`, `PID + feedforward (mass 80%)`, `PID + integral separation`, `PID + integral separation + feedforward (80%)` | b15 | 사전의 열쇠. 빈칸으로 45글자에 맞춤 |
| "PID 하나", "계단식(위치 P → 속도 PI)", "가장 빠를 때", "바깥 고리가 준 목표 속도" | `single PID`, `cascade (position P -> speed PI)`, `fastest`, `target speed from the outer loop` | b16 | 출력 머리말과 범례 |
| "관절:", "토크 한계:", "멈춤", "어깨가 3rad/s로 도는 중" | `Joints:`, `torque limits:`, `still`, `shoulder turning at 3 rad/s` | b17 | 그림 제목은 `shoulder -90 deg, elbow 0 deg` 꼴 |
| "관절별 PID", "관절별 PID + 중력 보상 + 적분 분리", "들기 전 팔꿈치", "드는 동안 가장 크게" | `per-joint PID`, `per-joint PID + gravity comp + integral separation`, `elbow before the lift`, `widest swing during the lift` | b18 | 노트의 코드 조각과 같은 머리말 |
| 경우 이름 "P만", "PID", "PID + 중력 보상", "PID + 중력 보상 + 적분 분리" | `P only`, `PID`, `PID + gravity comp`, `PID + gravity comp + integral separation` | b19 | 이름 칸의 폭 22 → 40 |
| 표 머리 "제어기", "짐", "평균 도착", "못 감", "끝 오차(어깨, 팔꿈치)" | `controller`, `payload`, `mean arrival`, `missed`, `end error (shoulder, elbow)` | b19 | 도착 칸의 폭 8 → 12. 관절 이름 "어깨", "팔꿈치"는 `shoulder`, `elbow` |
| 그래프 축 "시간(초)", "각도(도)", "적분항(N·m)", "요청 토크(N·m)", "각속도(rad/s)", "정착 시간(초)" | `time (s)`, `angle (deg)`, `integral term (N·m)`, `requested torque (N·m)`, `angular velocity (rad/s)`, `settling time (s)` | b02 b04 b05 b06 b09 b10 b13 b16 b19 | b19는 `shoulder angle (deg)`, `elbow angle (deg)` |
| 범례 "진자 각도", "목표 60도", "±2% 띠", "정착 0.87초", "목표" | `pendulum angle`, `target 60 deg`, `±2% band`, `settling 0.87 s`, `target` | b02 b10 b19 | b02의 화살표 글은 `overshoot 11.6%` |
| 그림 파일 이름 | `step_metrics.png` 등 10개 | b02 b04 b05 b06 b09 b10 b13 b16 b17 b19 | 원래 영어라 그대로 |

### 노트 대응표와 다른 것 (12장)

- 대문자로 쓴 이름: `목표`(모듈에서 한 번 정한 값) → `TARGET`, `늦음`, `늦은_박자` → `DELAY`, `DELAY_TICKS`, `목표들`, `머무름` → `TARGETS`, `DWELL`, `주기`(b12 b19) → `PERIOD`. 노트 0절의 표는 소문자(`target`, `delay`, `delay_ticks`, `targets`, `dwell`)로 적었지만, 노트의 코드 조각이 대문자로 썼습니다. 페이지에서 조각과 전체 코드가 나란히 보이므로 조각에 맞췄습니다. b09의 `목표, 한계`는 조각이 소문자(`target, limit`)라서 소문자입니다.
- 표의 `앞, 뒤` → `first`, `last`는 b04의 것입니다. b11의 `뒤`는 노트의 코드 조각처럼 `late`입니다.
- 표에 없던 이름: `값` → `value`, `values`, `시각`(b02) → `times`, `아래`, `위`, `가운데`(b12) → `low`, `high`, `mid`, `초`(b12의 인자) → `seconds`, `적분`, `이전_오차`, `오차`, `미분`, `기록`(b12) → `integral`, `prev_error`, `error`, `derivative`, `log`, `적분항`(b09의 목록) → `integral_terms`, `토크`(b09, vertical_arm) → `torque`, `오버슈트`(b13의 배열) → `overshoot`, `각도`(b01 b15의 인자) → `angle`, `자세`(b17) → `pose`, `관절`(b19) → `joint`, `그림`, `칸`, `칸들` → `fig`, `ax`, `axes`입니다.
- 노트의 코드 조각 25개에 나오는 식별자는 모두 영문 파일에 있습니다. 머리글이 파일을 가리키는 조각 23개는 그 파일 안에서 찾았습니다(조각의 이름을 뽑아 영문 파일의 이름과 견줌). 조각의 주석과 독스트링은 줄여 쓴 글이라 영문판의 글과 낱말이 다릅니다. 조각은 단위를 `N*m`으로 적었고 영문판은 원본처럼 `N·m`으로 적었습니다.

## 13장 (13-path-planning)

2026-12-15에 더했습니다. 13장 예제(수업 판, 로봇 과정 저장소 커밋 `5a0a40f`의 `src/13-path-planning/`)의 파이썬 36개(예제 15개, 실습 정답 4개, 도우미 모듈 17개)를 옮길 때 쓴 이름입니다. 파일 이름 대응표는 `13-path-planning/README.md`에 있습니다. 13장 노트(`../ch13/notes.md`)에는 영어 이름 대응표가 없어서 이름은 이 단계에서 정했습니다. 위 장들의 표에 같은 한국어 이름이 있으면 그 영어 이름을 먼저 썼습니다. 새 이름은 PEP 8과 `../../hbkb/terms.json`의 영어 표기(inflation, waypoint, trajectory, joint limits, planner, occupancy grid)를 따랐고, 노트 용어집이 적은 영어(heuristic, octile, potential field, sampling-based planning, time parameterization, task space)와도 맞추었습니다. 두 곳에 없는 낱말은 경로 계획 코드가 흔히 쓰는 이름으로 옮겼습니다(`clearance`, `in_collision`, `goal_bias`, `reconstruct_path`, `passable`, `expanded`, `shortcut`).

코드에서 뽑은 한국어 이름은 305개이고, 원본과 영문판의 같은 자리에서 만난 짝은 336쌍입니다.

- 93쌍은 앞 장과 같은 파일 7개(`pointbot`, `pose_tools`, `room_scene`, `drive_data`, `grid_tools`, `frame_tools`, `two_link`)에만 나옵니다. 3장, 4장, 5장, 11장 절의 이름 그대로라서 여기에 다시 적지 않았습니다.
- 95쌍은 위 장들의 표에 같은 한국어 낱말이 같은 영어 이름으로 있습니다. "앞 장과 같은 이름 (13장)"에 모았습니다.
- 111쌍은 새 이름입니다.
- 37쌍은 위 장들의 표에 같은 한국어 낱말이 다른 영어 이름으로 있습니다. 그 가운데 `가장`, `바깥`, `이웃`, `간선` 넷은 위 표들에 출력 문구 속 낱말로만 나와서 변수 표에만 적었습니다. 나머지는 "뜻이 다른 것 (13장)"에도 적었습니다.

원래 영어인 함수 이름 `PRM`, `RRT`, `XML`과 기호 이름(`U`, `X`, `Y`, `L1`, `L2`, `L3`, `q`, `q1`, `q2`, `h`, `d`, `t`, `s`, `v`, `a`, `kp`)은 그대로입니다.

이 절의 이름 표는 8장, 11장처럼 열이 넷입니다(한국어, 영어, 쓰인 곳, 비고). 쓰인 곳의 `b05`, `lab19b`, `grid_search` 같은 이름은 `13-path-planning/` 안의 파일입니다. 이 대응은 코드에서 뽑았습니다. 원본과 영문판을 같은 규칙으로 토큰의 자리표로 바꾸면 두 파일의 모양이 같으므로, 같은 자리에 나온 원본 이름과 영어 이름이 짝입니다.

### 모듈 (13장)

쓰인 곳은 그 모듈을 불러 쓰는 파일입니다.

| 한국어 | 영어 | 쓰인 곳 | 비고 |
|---|---|---|---|
| 디귿장면 | `u_wall_scene` | potential_field b01 b08 b09 | ㄷ자 벽이 막은 평면. 영어권에서는 같은 모양을 U자 벽(U-shaped wall)이라고 부릅니다 |
| 지도준비 | `map_prep` | b02 b05 b07 | 11장의 점유 격자(occupancy grid) 지도를 불러와 부풀리기(inflation) |
| 팔공간 | `arm_cspace` | b03 b11 b12 b13 b16 lab19b | 두 링크 팔의 구성 공간(configuration space, C-space) |
| 격자탐색 | `grid_search` | b05 b07 b09 | BFS, 다익스트라, A* |
| 퍼텐셜 (모듈) | `potential_field` | b08 b09 | 퍼텐셜 필드(potential field). 같은 이름의 함수 `퍼텐셜`은 `potential` |
| 표본계획 | `sampling_planners` | lab_planner b11 b12 b13 b16 lab19b lab20a | 표본 기반 계획(sampling-based planning)의 계획기(planner) 셋과 지름길 다듬기 |
| 시간매기기 | `time_parameterization` | lab_planner b13 b14 b16 lab19a lab19b lab20a | 노트 용어집의 시간 매개변수화(time parameterization) |
| 실습장면 | `lab_scene` | lab_planner execution_tools b18 b20 lab20a lab20b | 11장의 `슬램실습` → `slam_lab`처럼 실습을 `lab`으로 썼습니다 |
| 실습계획 | `lab_planner` | b20 lab20a lab20b |  |
| 실행도구 | `execution_tools` | b20 lab20a lab20b | lab20b는 모듈째 불러와 `execution_tools.XML`을 바꿔 끼웁니다 |
| 점로봇 | `pointbot` | u_wall_scene b08 b09 | 5장과 같은 파일 |
| 포즈도구 | `pose_tools` | drive_data grid_tools | 11장과 같은 파일 |
| 방장면 | `room_scene` | drive_data | 11장과 같은 파일 |
| 주행데이터 | `drive_data` | map_prep | 11장과 같은 파일 |
| 격자도구 | `grid_tools` | map_prep b02 b05 b07 | 11장과 같은 파일 |
| 그림도구 | `frame_tools` | b18 | 4장, 12장과 같은 파일. 11장의 `그림도구`는 다른 파일이라 `plot_tools`입니다 |
| 두링크 | `two_link` | arm_cspace b16 | 3장, 10장과 같은 파일 |

### 클래스와 함수 (13장)

| 한국어 | 영어 | 쓰인 곳 | 비고 |
|---|---|---|---|
| 벽까지 (함수) | `distance_to_wall` | u_wall_scene potential_field b01 b08 b09 | (거리, 벽에서 로봇 쪽을 향한 단위 벡터)를 돌려줍니다 |
| 판단 | `decide` | u_wall_scene | 1장의 규칙 세 줄로 속도를 정합니다 |
| 규칙_달리기 | `run_rules` | u_wall_scene b01 b09 | 인자 `걸음_수`는 `n_steps` |
| 막힌_칸 | `blocked_cells` | map_prep b02 b05 b07 | 11장 지도에서 확률이 0.5 이상인 칸 |
| 부풀리기 | `inflate` | map_prep b02 b05 b07 | 부풀리기(inflation). 인자 `막힘`, `반지름`은 `blocked`, `radius` |
| 칸 (함수) | `point_to_cell` | map_prep b02 b05 b07 b09 | 좌표를 칸 번호로 바꿉니다. b09는 같은 이름의 함수를 따로 둡니다 |
| 점들 (함수) | `cells_to_points` | map_prep b05 | 칸 번호를 칸 가운데의 좌표로 바꿉니다 |
| 관절_점들 | `joint_points` | arm_cspace b03 b16 | 팔꿈치와 손끝의 위치 |
| 선분_거리 | `segment_distance` | arm_cspace | 선분과 점 사이의 가장 짧은 거리 |
| 여유 (함수) | `clearance` | arm_cspace b03 b13 b16 | 팔 표면과 장애물 표면 사이의 거리. 0보다 작으면 부딪힌 것입니다 |
| 충돌 | `in_collision` | arm_cspace sampling_planners lab_scene b11 | 함수, `CollisionChecker`의 메서드, `PRM`의 인자 |
| 선분_충돌 | `segment_in_collision` | arm_cspace sampling_planners lab_scene lab_planner b11 b12 b13 b16 b18 lab19b lab20a | 함수, `CollisionChecker`의 메서드, `PRM`, `RRT`, `shortcut`의 인자 |
| 관절공간_지도 | `joint_space_map` | arm_cspace b03 b11 b13 | 인자 `간격_도`는 `step_deg` |
| 옥타일, 맨해튼 | `octile`, `manhattan` | grid_search b05 b07 | 휴리스틱(heuristic) 둘 |
| 갈_수_있는_이웃 | `passable_neighbors` | grid_search b09 |  |
| 탐색 | `search` | grid_search b05 b07 b09 | 인자 `통과`, `시작`, `목표`, `방법`, `휴리스틱`, `가중치`는 `passable`, `start`, `goal`, `method`, `heuristic`, `weight` |
| 경로_길이 | `path_length` | grid_search sampling_planners lab_planner b05 b07 b11 b12 b13 lab19b lab20a | `grid_search`와 `sampling_planners`에 같은 이름의 함수가 있습니다. 앞의 것은 칸 경로와 `resolution`을 받습니다 |
| 퍼텐셜 (함수), 내리막 | `potential`, `negative_gradient` | potential_field b08 b09 | 높이 U와 -∇U |
| PRM, RRT | `PRM`, `RRT` | sampling_planners lab_planner b11 b12 b13 b16 lab19b lab20a | 원래 영어라 그대로입니다. `PRM`을 부르는 곳은 b11뿐입니다 |
| 거슬러_잇기 | `reconstruct_path` | sampling_planners | 부모를 거슬러 올라가 시작부터의 경로를 만듭니다 |
| 가지 | `subtree` | sampling_planners | 뿌리와 그 아래 모든 점의 번호 |
| 지름길 | `shortcut` | sampling_planners lab_planner b13 b16 lab19b lab20a | 지름길 다듬기(shortcutting). 인자 `시도`는 `attempts` |
| 사다리꼴 | `trapezoidal_profile` | time_parameterization b14 lab19a | 사다리꼴 속도(trapezoidal velocity profile). 인자 `거리`, `v최대`, `a최대`는 `distance`, `v_max`, `a_max` |
| 간_거리 | `distance_at` | time_parameterization b14 | `trapezoidal_profile`이 돌려주는 함수(시각 → 간 거리) |
| 스플라인, 안전한_스플라인 | `spline`, `safe_spline` | time_parameterization b13 b16 | 인자 `경유점들`, `개수`, `부딪힘`, `최대_횟수`는 `waypoints`, `count`, `collides`, `max_rounds` |
| 멈추며_가는_궤적 | `stop_and_go_trajectory` | time_parameterization lab_planner lab19b lab20a | 경유점(waypoint)마다 멈췄다 가는 궤적(trajectory) |
| 자세 (안쪽 함수) | `pose` | time_parameterization lab_planner b20 lab20a lab20b | `stop_and_go_trajectory`가 돌려주는 함수(시각 → 자세). 6장, 7장, 12장의 `자세`와 같은 이름 |
| XML | `XML` | lab_scene execution_tools b18 lab20b | 원래 영어라 그대로입니다. 인자 `kp`도 그대로 |
| 충돌검사기 | `CollisionChecker` | lab_scene lab_planner b18 lab20a | 클래스. 속성 `짝들`, `검사_수`, `여유`는 `pairs`, `n_checks`, `margin` |
| 거리 (메서드) | `distance` | u_wall_scene time_parameterization lab_scene b14 b18 | `CollisionChecker`의 메서드. 같은 이름을 `trapezoidal_profile`의 인자와 지역 변수에도 씁니다 |
| 계획하기 | `plan` | lab_planner b20 lab20b | 인자 `씨앗`, `여유`는 `seed`, `margin` |
| 실행 | `execute` | execution_tools b20 lab20a lab20b | 인자 `목표_함수`, `시간`은 `target_fn`, `duration`. 5장의 `실행`과 같은 이름 |

### 상수 (13장)

| 한국어 | 영어 | 쓰인 곳 | 비고 |
|---|---|---|---|
| 시작, 목표 | `START`, `GOAL` | u_wall_scene potential_field b01 b08 b09 | (0, 1)과 (3, 1). 스크립트 안의 `시작`, `목표`는 `start`, `goal` |
| 벽들 | `WALLS` | u_wall_scene b09 | ㄷ자 벽을 이루는 직사각형 셋 |
| 감지_범위 | `SENSING_RANGE` | u_wall_scene | 0.4m |
| 주기, 이득 | `PERIOD`, `GAIN` | u_wall_scene b08 | 0.1초와 1.5. b08은 `PERIOD`를 0.01로 따로 둡니다. 5장과 같은 이름 |
| 최대_속도 | `MAX_SPEED` | u_wall_scene pointbot | 점 로봇의 0.5m/s. 5장과 같은 이름 |
| 로봇_반지름 | `ROBOT_RADIUS` | map_prep b02 b05 b07 | 0.2m |
| 해상도, 지도_원점 | `RESOLUTION`, `MAP_ORIGIN` | map_prep grid_tools b02 b05 b07 b09 | 11장 `grid_tools`의 상수. b09는 `RESOLUTION`(0.05m)을 따로 둡니다 |
| 원점 | `ORIGIN` | b09 | b09가 ㄷ자 장면에 얹은 격자의 원점 (-0.5, -0.5) |
| 링크_반지름 | `LINK_RADIUS` | arm_cspace | 0.02m |
| 장애물들 | `OBSTACLES` | arm_cspace b03 b16 | (x, y, 반지름) 셋 |
| 하한, 상한 | `Q_MIN`, `Q_MAX` | arm_cspace b11 b12 b13 b16 lab19b | 관절 범위. 3장과 같은 이름 |
| 위팔, 아래팔 | `UPPER_ARM`, `FOREARM` | arm_cspace two_link | 3장 `two_link`의 상수 |
| 이웃들 | `NEIGHBORS` | grid_search | 여덟 방향의 (칸 이동, 비용) |
| 당김, 밂, 밂_범위 | `ATTRACTIVE_GAIN`, `REPULSIVE_GAIN`, `REPULSIVE_RANGE` | potential_field | 1.0, 0.02, 0.4m. 목표가 당기는 세기, 벽이 미는 세기, 미는 범위 |
| v최대, a최대 | `V_MAX`, `A_MAX` | lab_planner b14 lab20a | 1.0rad/s와 2.0rad/s². 함수의 인자는 `v_max`, `a_max` |
| 길이들 (실습장면) | `LINK_LENGTHS` | lab_scene | (0.30, 0.25, 0.15)m |
| 팔_높이 | `ARM_HEIGHT` | lab_scene | 0.45m. 4장과 같은 이름 |
| 기둥들 | `PILLARS` | lab_scene execution_tools b20 | (x, y, 반지름) 셋 |
| 관절_한계 | `JOINT_LIMITS` | lab_scene lab_planner lab20a | 관절 한계(joint limits) |
| 시작_자세, 목표_자세 | `START_POSE`, `GOAL_POSE` | lab_scene lab_planner execution_tools b18 b20 lab20a | `drive_data`의 `START_POSE`(11장의 `시작_포즈`)와는 다른 모듈의 상수입니다 |

### 변수와 인자 (13장)

새 이름과, 위 장들의 표와 다르게 옮긴 이름입니다. 파일 순서로 적었습니다.

| 한국어 | 영어 | 쓰인 곳 | 비고 |
|---|---|---|---|
| 가까운_점들 | `nearest_points` | u_wall_scene | 벽마다 로봇에 가장 가까운 점 |
| 바깥 | `outward` | u_wall_scene potential_field | 벽에서 로봇 쪽을 향한 단위 벡터 |
| 세기 | `strength` | u_wall_scene | 벽에서 미는 세기 |
| 둘레 (디귿장면) | `tangent` | u_wall_scene | 벽을 따라 옆으로 가는 방향. b08의 `둘레`는 `ring` |
| 벽과_가장_가까이, 마지막_10초 | `closest_to_wall`, `last_10s` | b01 |  |
| 막힘 | `blocked` | map_prep b02 b03 b05 b11 | 막힌 칸의 참거짓 배열. b03, b11에서는 관절 공간 지도 |
| 통과 | `passable` | grid_search b02 b05 b07 b09 | 부풀린 뒤에도 로봇 중심을 둘 수 있는 칸. `search`와 `passable_neighbors`의 인자 |
| 벽까지_거리 | `dist_to_wall` | map_prep | 11장 b20의 `벽까지`와 같은 이름 |
| 칸들 (격자 칸) | `cells` | map_prep b07 | 격자 칸 번호의 배열. 그림 칸 `칸들`은 `axes` |
| 부풀림 | `inflated` | b02 | 출력에 넣는 글(`"passable"` 또는 `"blocked"`) |
| 그림칸 | `ax` | b02 b05 b09 b11 | 그림 칸을 도는 반복 변수. `칸`과 같은 이름 |
| 간격 | `resolution` | arm_cspace lab_scene | `segment_in_collision`의 인자. 곧은 선을 잘라 검사하는 간격(rad) |
| 간격_도 | `step_deg` | arm_cspace b03 | `joint_space_map`의 인자 |
| 바닥 | `base` | arm_cspace | 팔의 받침 점 |
| 합 | `q_sum` | arm_cspace | 두 관절 각도의 합 |
| 칸 (격자 칸) | `cell` | grid_search | `search`가 꺼낸 칸, `passable_neighbors`의 인자 |
| 다음 | `neighbor` | grid_search b04 b09 | 다음에 볼 이웃 칸. 14장 `map_tools`의 `다음`과 같은 이름 |
| 비용, 새_비용, 한걸음 | `cost`, `new_cost`, `step_cost` | grid_search sampling_planners | 시작에서 그 칸까지의 비용, 새로 계산한 비용, 한 걸음의 비용 |
| 더미 | `heap` | grid_search sampling_planners | `heapq`로 쓰는 리스트 |
| 펼침 | `expanded` | grid_search b05 b07 | 펼친 칸의 참거짓 배열 |
| 휴리스틱, 가중치 | `heuristic`, `weight` | grid_search b05 b07 | `search`의 인자. 가중 A*의 곱수 |
| 해상도 (인자) | `resolution` | grid_search | `grid_search.path_length`의 인자. 상수는 `RESOLUTION` |
| 행수, 열수 | `n_rows`, `n_cols` | b04 |  |
| 걸음 (b04) | `steps` | b04 | 칸마다의 걸음 수 사전 |
| 줄 | `queue` | b04 | BFS의 큐(`deque`) |
| 방법들 | `methods` | b05 | (이름, 방법, 휴리스틱, 가중치)의 목록 |
| 갈수있음, 넘침 | `reachable`, `overestimate` | b07 |  |
| 둘레 (b08) | `ring` | b08 | 멈춘 곳 둘레 1cm의 여덟 점 |
| 현재 | `current` | b09 | 지금 선 칸 |
| 길_점, 퍼텐셜_길, 규칙_길 | `path_points`, `potential_path`, `rule_path` | b09 |  |
| 표본_수, 이웃_수 | `n_samples`, `n_neighbors` | sampling_planners | `PRM`의 인자 |
| 하한, 상한 (인자) | `q_min`, `q_max` | sampling_planners | `PRM`, `RRT`의 인자. 상수는 `Q_MIN`, `Q_MAX` |
| 간선 | `edges` | sampling_planners | 점 번호마다 (이웃 번호, 길이)의 목록을 담은 사전 |
| 목표_쪽, 최대_반복, 별 | `goal_bias`, `max_iter`, `star` | sampling_planners lab_planner b11 lab20a | `RRT`의 인자. 목표를 그대로 뽑는 비율, 반복 한계, RRT*로 돌릴지 |
| 표본 | `sample` | sampling_planners | 이번에 뽑은 점 하나 |
| 새점, 새번호, 새_거리 | `new_point`, `new_index`, `new_distances` | sampling_planners |  |
| 이웃 | `neighbors` | sampling_planners b11 | RRT*에서 반경 안에 있는 점의 번호들. b11에서는 간선 사전의 값 |
| 줄어듦 | `decrease` | sampling_planners | 다시 이을 때 줄어드는 비용 |
| 목표_번호들, 가장 | `goal_indices`, `best` | sampling_planners | 목표에 닿은 점의 번호들과 그중 비용이 가장 작은 것 |
| 시도 | `attempts` | sampling_planners lab19b | `shortcut`의 인자 |
| 경로_PRM, 점_PRM, 간선_PRM | `path_prm`, `points_prm`, `edges_prm` | b11 |  |
| 경로_RRT, 점_RRT, 부모_RRT | `path_rrt`, `points_rrt`, `parent_rrt` | b11 |  |
| 경로_별, 점_별, 부모_별 | `path_star`, `points_star`, `parent_star` | b11 | RRT*의 결과 |
| 잇기들 | `connections` | b11 | 그림 칸마다 그릴 선분의 목록 |
| 반복들, 아래로 | `iterations`, `n_below` | b12 |  |
| v최대, a최대 (인자) | `v_max`, `a_max` | time_parameterization | `trapezoidal_profile`, `stop_and_go_trajectory`의 인자 |
| 가속_시간, 등속_시간, 총시간 | `accel_time`, `cruise_time`, `total_time` | time_parameterization lab_planner b14 b20 lab19a lab19b lab20a lab20b |  |
| 남은_t | `t_remaining` | time_parameterization |  |
| 경유점들 | `waypoints` | time_parameterization | 경유점(waypoint) |
| 곡선 | `curve` | time_parameterization b13 b16 | 스플라인 위의 점들 |
| 부딪힘, 최대_횟수, 횟수 | `collides`, `max_rounds`, `rounds` | time_parameterization b13 | `safe_spline`의 인자와 가운데 점을 넣은 횟수 |
| 가운데, 끼움 | `midpoints`, `interleaved` | time_parameterization | 경유점 사이의 가운데 점들과, 경유점과 번갈아 끼운 배열 |
| 구간들, 시작_시각 | `segments`, `start_times` | time_parameterization |  |
| 날것, 짧게 | `raw`, `shortened` | lab_planner b13 b16 lab19b lab20a | RRT가 준 경로와 지름길로 다듬은 경로 |
| 안전_곡선 | `safe_curve` | b13 |  |
| 행렬식 | `dets` | b16 | 경로 위 자세마다의 야코비안 행렬식 |
| 가속_거리, 모양 | `accel_distance`, `shape` | lab19a | `shape`는 `"trapezoid"` 또는 `"triangle"` |
| 기둥_글 | `pillar_xml` | lab_scene | 기둥 모양의 MJCF 글 |
| 범위, 한계 (실습장면) | `ranges`, `limits` | lab_scene | MJCF의 `range`에 넣을 글의 목록과 `JOINT_LIMITS`의 한 줄 |
| 기둥 | `pillars` | lab_scene execution_tools | 기둥 모양(geom)의 번호들 |
| 검사_수 | `n_checks` | lab_scene lab_planner | `CollisionChecker`의 속성. 거리를 물은 횟수 |
| 검사기 | `checker` | lab_planner b18 lab20a |  |
| 목표_함수 | `target_fn` | execution_tools | `execute`의 인자. 시각을 받아 관절 목표를 돌려주는 함수 |
| 한번에, 계획대로, 닿음 | `at_once`, `planned`, `touching` | b20 | 두 실행의 기록과 접촉이 있는 걸음의 참거짓 배열 |
| 머리 | `prefix` | lab20a | 출력 줄의 앞머리 글 |

### 앞 장과 같은 이름 (13장)

위 장들의 표에 같은 한국어 낱말이 같은 영어 이름으로 있는 95쌍입니다. 한 줄에 이름이 여럿이면 한국어의 n번째가 영어의 n번째입니다. "앞 장"은 그 줄의 짝들이 있는 절을 모은 것입니다. 쓰인 곳에는 이 장의 파일만 적었습니다(앞 장과 같은 파일 7개는 뺐습니다).

| 한국어 | 영어 | 쓰인 곳 | 앞 장 | 비고 |
|---|---|---|---|---|
| 그림, 칸, 칸들, 색, 이름, 제목, 선, 왼쪽, 오른쪽, 위, 아래, 바탕, 범위 | `fig`, `ax`, `axes`, `color`, `name`, `title`, `line`, `left`, `right`, `top`, `bottom`, `background`, `extent` | b02 b03 b05 b07 b09 b11 b13 b14 b16 b18 b20 | 3장, 4장, 5장, 6장, 7장, 8장, 11장 | 그림 |
| 모델, 데이터, 렌더러, 카메라, 프레임들, 프레임격자, 열, 팔, 짝, 짝들, 팔_높이 | `model`, `data`, `renderer`, `camera`, `frames`, `frame_grid`, `cols`, `arm`, `pair`, `pairs`, `ARM_HEIGHT` | lab_scene execution_tools b11 b18 | 3장, 4장, 5장, 6장, 7장, 8장, 10장, 12장 | MuJoCo와 그림 도구 |
| 위팔, 아래팔, 하한, 상한, 어깨, 팔꿈치, 손끝, 손끝들, 팔꿈치들, 야코비안2, 각도, 자세들, 중심 | `UPPER_ARM`, `FOREARM`, `Q_MIN`, `Q_MAX`, `shoulder`, `elbow`, `tip`, `tips`, `elbows`, `jacobian2`, `angles`, `poses`, `center` | arm_cspace b03 b11 b12 b13 b16 lab19b | 3장, 4장, 6장, 10장 | 두 링크 팔 |
| 최대_속도, 속도_제한, 움직이기, 속도, 위치, 주기, 이득, 힘 | `MAX_SPEED`, `limit_speed`, `move`, `velocity`, `position`, `PERIOD`, `GAIN`, `force` | u_wall_scene potential_field b08 b09 | 3장, 4장, 5장, 7장, 8장, 12장 | 점 로봇의 속도와 힘 |
| 목표 | `GOAL`, `goal` | u_wall_scene grid_search potential_field sampling_planners b01 b04 b05 b07 b08 b09 b11 b12 b13 b16 lab19b | 5장 | 모듈의 상수와, 스크립트의 값이나 함수의 인자 |
| 해상도, 지도_원점, 지도_만들기, 주행_기록, 참_포즈들, 스캔들, 확률, 지도 | `RESOLUTION`, `MAP_ORIGIN`, `build_map`, `drive_log`, `true_poses`, `scans`, `probability`, `grid` | map_prep b02 b04 b05 b07 b09 | 11장 | 11장의 지도 |
| 시작, 방법, 부모, 뿌리, 나무, 순서, 끝, 길이, 길이들, 남은, 높이, 점, 점들 | `start`, `method`, `parent`, `root`, `tree`, `order`, `end`, `length`, `lengths`, `remaining`, `heights`, `point`, `points` | map_prep arm_cspace grid_search sampling_planners lab_planner b02 b04 b05 b07 b09 b11 b12 b13 b16 lab19b lab20a | 3장, 4장, 5장, 6장, 7장, 8장, 9장, 11장, 12장 | 탐색과 나무 |
| 경로, 길 | `path` | u_wall_scene grid_search sampling_planners b01 b05 b07 b09 b11 b12 b13 | 3장, 4장, 5장, 6장, 8장 | 두 낱말 모두 `path` |
| 결과 | `result`, `results` | sampling_planners b05 | 4장, 5장, 6장, 8장, 9장 | `subtree`가 돌려줄 목록과, 방법마다의 결과를 담은 사전(b05) |
| 반지름, 반경 | `radius` | map_prep sampling_planners | 3장, 6장, 9장 | 두 낱말 모두 `radius` |
| 거리 | `distance`, `distances` | u_wall_scene arm_cspace sampling_planners time_parameterization lab_scene b14 b18 | 3장, 5장, 6장 | 한 값과 배열 |
| 걸음, 걸음_수, 반복, 개수, 구간, 누적, 비율 | `step`, `n_steps`, `iteration`, `count`, `segment`, `cumulative`, `ratio` | u_wall_scene arm_cspace sampling_planners time_parameterization lab_scene lab_planner b01 b11 b12 lab20a | 3장, 4장, 5장, 7장, 11장, 12장 | 걸음과 반복 |
| 생성기, 씨앗, 정보, 시간, 실행, 자세, 차이, 배열, 원래 | `rng`, `seed`, `info`, `duration`, `execute`, `pose`, `diff`, `array`, `original` | u_wall_scene sampling_planners time_parameterization lab_planner execution_tools b02 b12 b20 lab20a lab20b | 3장, 4장, 5장, 6장, 7장, 8장, 10장, 11장, 12장 | 난수와 실행 |
| 기록 | `history`, `log` | sampling_planners execution_tools b11 b20 lab20a lab20b | 7장, 8장, 11장, 12장 | `history`는 7장과 11장, `log`는 8장과 12장의 이름 |
| 여유 | `margin` | lab_scene lab_planner b18 lab20a | 9장 | 실습 장면의 여유. 9장의 `margin`은 표식 그림의 흰 테두리(`여백`)라서 뜻이 다릅니다. 아래 "뜻이 다른 것 (13장)"에 적었습니다 |

### 뜻이 다른 것 (13장)

같은 한국어 낱말을 위 장들과 다르게 옮겼거나, 이 장 안에서 두 가지로 옮긴 것입니다. 맨 아래 세 줄은 반대로 한국어 낱말 둘을 영어 이름 하나로 옮긴 것입니다.

| 한국어 | 13장 영어 | 다른 장 | 까닭 |
|---|---|---|---|
| 여유 | `clearance` (arm_cspace의 함수), `margin` (lab_scene lab_planner b18 lab20a) | 9장 `MARGIN` (넓게 찍는 배율). 9장의 `margin`은 `여백`입니다 | 두 링크 팔에서는 팔과 장애물 사이의 거리를 돌려주는 함수이고, 실습 장면에서는 이보다 가까우면 부딪힌 것으로 치는 거리입니다. 교안 154쪽의 용어집과 노트는 뒤의 것을 collision padding이라고 적습니다. 코드는 수업의 파일 이름 `lab20a_margin.py`와 MuJoCo가 쓰는 낱말 margin에 맞추었습니다 |
| 칸 | `cell` (grid_search), `point_to_cell` (map_prep와 b09의 함수), `ax` (b13 b16) | 3장 `ax`, 5장 `tick` | 격자의 칸 하나, 좌표를 칸 번호로 바꾸는 함수, 그림 칸입니다 |
| 칸들 | `cells` (map_prep b07), `axes` (b02 b05 b11) | 4장, 7장, 8장 `axes`, 6장 `grid`, `panels` | 격자 칸 번호의 배열과 그림 칸의 배열입니다 |
| 점들 | `cells_to_points` (map_prep의 함수), `points` (sampling_planners b11 b13 b16) | 3장, 6장 `points`, 9장 `corners` | 칸 번호를 좌표로 바꾸는 함수와 점의 배열입니다 |
| 벽까지 | `distance_to_wall` (u_wall_scene의 함수) | 11장 `dist_to_wall` (b20의 배열) | 함수라서 풀어 썼습니다. map_prep의 배열 `벽까지_거리`는 11장처럼 `dist_to_wall`입니다 |
| 판단 | `decide` (u_wall_scene의 함수) | 5장 `Judge` (클래스) | 속도를 정하는 함수입니다 |
| 시작, 목표 | `START`, `GOAL` (u_wall_scene), `start`, `goal` (스크립트와 인자) | 3장, 7장, 8장, 12장 `start`, 5장 `GOAL`, `goal` | 모듈의 고정값과, 스크립트가 정한 값이나 함수의 인자입니다 |
| 하한, 상한 | `Q_MIN`, `Q_MAX` (arm_cspace), `q_min`, `q_max` (sampling_planners의 인자) | 3장 `Q_MIN`, `Q_MAX` | 모듈의 상수와 함수의 인자입니다 |
| 해상도 | `RESOLUTION` (grid_tools, b09), `resolution` (grid_search.path_length의 인자) | 11장 `RESOLUTION` | 상수와 인자입니다 |
| 간격 | `resolution` (arm_cspace lab_scene) | 3장, 7장 `dt`, 4장 `timestep`, 11장 `steps` | 곧은 선을 잘라 검사하는 간격(rad)입니다. 충돌 검사 코드가 흔히 쓰는 이름으로 옮겼습니다. `간격_도`는 `step_deg`입니다 |
| 걸음 | `steps` (b04), `step` (sampling_planners lab_planner lab20a) | 3장, 5장, 11장 `step`, 11장 `STEP` | b04는 칸마다의 걸음 수를 담은 사전이고, RRT의 `step`은 한 번에 뻗는 거리(rad)입니다 |
| 원점 | `ORIGIN` (b09) | 3장 `origin` | 스크립트 맨 위에 둔 고정값입니다 |
| 길이들 | `LINK_LENGTHS` (lab_scene), `lengths` (b12) | 6장 `lengths` | 링크 길이를 담은 모듈의 상수와, 씨앗마다의 경로 길이 목록입니다 |
| 목표_자세 | `GOAL_POSE` (lab_scene) | 7장 `target_pose` | 계획이 닿으려는 자세(goal)인 모듈의 상수입니다. 제어기에 넣는 목표(target)는 `target_fn`, `"target"`으로 따로 씁니다 |
| 기둥 | `pillars` (lab_scene execution_tools) | 6장 `PILLAR`, 8장 `posts` | 기둥 모양(geom) 번호의 묶음입니다. 상수 `기둥들`은 `PILLARS`입니다 |
| 범위 | `ranges` (lab_scene), `extent` (b02) | 6장 `limits_deg`, `pan_range`, 7장 `joint_range`, 11장 `extent` | MJCF의 `range` 속성에 넣을 글의 목록과 `imshow`의 `extent`입니다 |
| 한계 | `limits` (lab_scene) | 12장 `limit` | `JOINT_LIMITS`의 한 줄(아래, 위)입니다 |
| 바닥 | `base` (arm_cspace) | 4장 `floor` | 팔의 받침 점(원점)입니다 |
| 합 | `q_sum` (arm_cspace) | 4장 `total` | 두 관절 각도의 합입니다 |
| 가중치 | `weight` (grid_search b05 b07) | 9장, 10장, 11장 `weights` | 가중 A*의 곱수 한 값입니다 |
| 다음 | `neighbor` (grid_search b04 b09) | 3장 `next_position` | 다음에 볼 이웃 칸입니다. 14장 `map_tools`도 같은 이름입니다 |
| 줄 | `queue` (b04) | 3장, 6장 `row`, 6장 `line`, 9장 `block` | BFS가 먼저 넣은 칸을 먼저 꺼내는 큐입니다 |
| 현재 | `current` (b09) | 7장 `present` | 지금 선 칸입니다. 7장은 서보에서 읽은 현재 위치입니다 |
| 가운데 | `midpoints` (time_parameterization) | 6장 `center`, 7장 `CENTER`, 8장 `mid_heading`, 12장 `mid` | 경유점 사이의 가운데 점들입니다 |
| 횟수 | `rounds` (time_parameterization b13) | 5장 `count` | 가운데 점을 넣은 횟수입니다. 한 번에 모든 구간에 넣으므로 `rounds`입니다 |
| 표본 | `sample` (sampling_planners) | 3장, 11장 `samples` | RRT가 이번에 뽑은 점 하나입니다 |
| 줄어듦 | `decrease` (sampling_planners) | 5장 `DROP_PER_READING` | RRT*가 다시 이을 때 줄어드는 비용입니다 |
| 간_거리 | `distance_at` (time_parameterization b14) | 4장 `distance` | 시각을 받아 그때까지 간 거리를 돌려주는 함수입니다 |
| 모양 | `shape` (lab19a) | 6장 `geometry`, `geom`, 9장 `symbol`, 11장 `style` | 속도 그래프의 모양을 적은 글입니다 |
| 머리 | `prefix` (lab20a) | 7장 `HEADER`, `head` | 출력 줄의 앞머리 글입니다 |
| 한번에 | `at_once` (b20) | 8장 `steps_per_sample` | 목표 자세를 한 번에 준 실행의 기록입니다 |
| 둘레 | `tangent` (u_wall_scene), `ring` (b08) |  | 벽을 따라 옆으로 가는 방향과, 멈춘 곳을 둘러싼 여덟 점입니다 |
| 기록 | `history` (sampling_planners b11), `log` (execution_tools b20 lab20a lab20b) | 7장, 11장 `history`, 8장, 12장 `log` | RRT*가 반복마다 적은 가장 좋은 길이의 목록과, 실행 기록 사전입니다 |
| 거리 | `distance` (메서드, 인자, 한 값), `distances` (배열) | 3장, 5장 `distance`, 6장 `distances`, 11장 `ranges`, `dist` | 한 값과 배열입니다. 실행 기록의 열쇠도 `"distance"`입니다 |
| 결과 | `results` (b05), `result` (sampling_planners) | 4장 등 `result`, 9장 `results` | 방법마다의 결과를 담은 사전과, `subtree`가 돌려줄 목록입니다 |
| v최대, a최대 | `V_MAX`, `A_MAX` (lab_planner b14 lab20a), `v_max`, `a_max` (time_parameterization의 인자) |  | 모듈이나 스크립트의 고정값과 함수의 인자입니다 |
| 반지름, 반경 | 둘 다 `radius` (map_prep, sampling_planners) | 3장, 6장 `반지름` → `radius`, 9장 `반경` → `radius` | 부풀리는 반지름과 RRT*가 이웃을 찾는 반경입니다 |
| 경로, 길 | 둘 다 `path` | 3장 등 `경로` → `path`, 6장 `길` → `path` | 원본이 두 낱말을 섞어 씁니다 |
| 그림칸, 칸 | 둘 다 `ax` (b02 b05 b09 b11, b13 b16) | 3장 `ax` | 그림 칸 하나입니다 |

### 출력과 데이터 문자열 (13장)

| 한국어 | 영어 | 쓰인 곳 | 비고 |
|---|---|---|---|
| `search`에 넘기는 방법 이름 "BFS", "다익스트라", "A*" | `"BFS"`, `"Dijkstra"`, `"A*"` | grid_search b05 b07 b09 | 함수는 "BFS"와 "A*"만 견줍니다. 다른 글은 모두 다익스트라로 돕니다(원본과 같음) |
| 자세 이름 가, 나, 다, 라 | `A`, `B`, `C`, `D` | b03 | 사전의 열쇠이고 출력과 그림에 그대로 찍힙니다 |
| 실행 기록의 열쇠 "시각", "관절", "목표", "손끝", "접촉", "거리" | `"time"`, `"q"`, `"target"`, `"tip"`, `"contacts"`, `"distance"` | execution_tools b20 lab20a lab20b | 순서는 원본과 같습니다. 12장의 팔 기록은 관절 각도를 `"angle"`로 적었습니다. 이 장은 관절 자세를 q로 적으므로 `"q"`입니다 |
| 계획 정보의 열쇠 "RRT 반복", "나무 점", "RRT 꼭짓점", "지름길 꼭짓점", "경로 길이(rad)", "충돌 검사" | `"RRT iterations"`, `"tree points"`, `"RRT vertices"`, `"shortcut vertices"`, `"path length (rad)"`, `"collision checks"` | lab_planner b20 | b20이 열쇠와 값을 그대로 찍습니다 |
| 출력에 넣는 글 "막힘", "빈칸", "통과" | `"blocked"`, `"free"`, `"passable"` | b02 |  |
| "부딪힘" | `"collision"` | b03 |  |
| "사다리꼴", "삼각형" | `"trapezoid"`, `"triangle"` | lab19a |  |
| 방법 이름 "BFS (걸음 수만 센다)", "다익스트라", "A* (옥타일 휴리스틱)", "A* (맨해튼 휴리스틱)", "가중 A* (옥타일 × 2)" | `BFS (counts steps only)`, `Dijkstra`, `A* (octile heuristic)`, `A* (Manhattan heuristic)`, `Weighted A* (octile x 2)` | b05 | 결과 사전의 열쇠와 그림 제목에도 씁니다 |
| 표 머리말 "경로 길이  걸음 수  펼친 칸  방법" | `"   Length   Steps Expanded  Method"` | b05 | 아래 숫자 칸의 폭(7, 7, 8칸)에 맞춰 빈칸을 다시 넣었습니다 |
| 머리말 "옥타일", "맨해튼", "A* 옥타일", "A* 맨해튼", "가중 A* 옥타일×2" | `Octile`, `Manhattan`, `A* octile`, `A* Manhattan`, `Weighted A* octile x2` | b07 |  |
| 그래프 제목 "11장 지도 (로봇 = 원)", "부풀린 지도 (로봇 = 점)" | `Chapter 11 map (robot = circle)`, `Inflated map (robot = point)` | b02 |  |
| 그래프 제목 "작업 공간: 팔과 장애물", "관절 공간: 회색은 부딪히는 자세" | `Task space: arm and obstacles`, `Joint space: gray = colliding poses` | b03 | 노트 용어집의 작업 공간(task space), 관절 공간(joint space) |
| 범례 "1장 규칙", "퍼텐셜 내리막", "거리장 내리막" | `Chapter 1 rules`, `Potential descent`, `Distance-field descent` | b09 |  |
| 그래프 제목 "퍼텐셜 필드: 우묵한 곳에 갇힌다", "목표에서 잰 거리장: 어디서든 목표로 내려간다" | `Potential field: trapped in a dip`, `Distance field from the goal: downhill from anywhere` | b09 |  |
| 그래프 제목 "PRM (길 지도)", "RRT* (3000번)" | `PRM (roadmap)`, `RRT* (3000 iterations)` | b11 | 제목 뒤에 경로 길이가 붙습니다 |
| 범례 "RRT 그대로", "지름길 뒤", "스플라인(파고듦)", "안전 스플라인" | `RRT as is`, `After shortcuts`, `Spline (cuts in)`, `Safe spline` | b13 | 출력 머리말에는 `Spline`, `Safe spline`도 씁니다 |
| 축 이름 "간 거리 (rad)", "속도 (rad/s)", "시간 (초)" | `Distance covered (rad)`, `Velocity (rad/s)`, `Time (s)` | b14 b20 |  |
| 머리말 "시작", "목표"와 그림 제목 "시작 자세", "시작 자세(위에서)", "목표 자세", "목표 자세(위에서)" | `Start`, `Goal`, `Start pose`, `Start pose (top view)`, `Goal pose`, `Goal pose (top view)` | b18 |  |
| 실행 이름 "한 번에 목표", "계획한 궤적" | `Goal at once`, `Planned trajectory` | b20 | 출력 머리말과 범례에 씁니다 |
| 범례 "계획 여유 30mm"와 그래프 제목 "음수 = 기둥을 파고듦", "위에서 본 손끝 경로" | `Planning margin 30 mm`, `Negative = penetrating a pillar`, `Tip path seen from above` | b20 |  |
| 오류 글 "안전한 스플라인을 찾지 못했다. 꺾은선 그대로 쓰자" | `Could not find a safe spline. Use the polyline as it is` | time_parameterization | `safe_spline`이 올리는 `RuntimeError`의 글 |
| MJCF의 모델 이름 "기둥 사이의 3관절 팔", 텍스처 `격자`, 재질 `바닥재` | `3-joint arm between pillars`, `grid`, `floor_mat` | lab_scene | 4장, 10장과 같은 이름. 몸체, 관절, 모양, 사이트, 카메라의 이름은 원래 영어입니다 |
| 출력 단위 도, 초와 숫자에 붙인 m, rad, mm | `deg`, `s`, `0.249 m`, `7.601 rad`, `35.2 mm` | 출력 문구 | 숫자와 단위 사이를 한 칸 띄웠습니다. `rad/s²`의 ²은 원본 그대로입니다 |
| →, ×, 범위의 ~ | `->`, `x`, `to` | 출력 문구, 주석, 독스트링 | 12장은 `×`를 `*`로 썼습니다. 이 장은 A*의 별표와 섞이지 않게 `x`로 썼습니다 |
| N번, N개, N칸, N걸음 | `N samples drawn`, `N points`, `N edges`, `N vertices`, `N steps`, `N rounds of midpoints`, `N iterations` | 출력 문구 | 세는 말을 낱말로 풀었습니다. 숫자의 순서는 원본과 같습니다 |
| 출력 "저장:" | `Saved:` | b02 b03 b05 b09 b11 b13 b14 b16 b18 b20 | 그림을 저장하는 10개 파일 |
| 그림 파일 이름 | `inflate.png` 등 10개 | b02 b03 b05 b09 b11 b13 b14 b16 b18 b20 | 원래 영어라 그대로 |

### 노트와 페이지가 쓰는 한국어 이름 (13장)

13장 노트(`../ch13/notes.md`), 페이지 머리글(`../ch13/page/content/00-intro.html`), 그림 생성기(`../ch13/figures/gen_figures.py`)는 2026-12-08에 수업 코드의 한국어 이름으로 썼습니다. 페이지의 빌드(`../ch13/page/build.py`)는 노트의 코드 조각을 로봇 과정 저장소 커밋 `9617b9d`의 수업 코드와 한 줄씩 견줍니다(`CLASS_COMMIT`, `CLASS_DIR`). 그 뒤 수업 폴더 `src/13-path-planning`에 더해진 것은 `lab20a_margin.py`, `lab20b_kp.py` 둘뿐이고, 나머지 34개는 `9617b9d`와 같습니다. 페이지를 영문 코드로 바꿀 때 필요한 대응을 아래에 모았습니다. 영문판의 줄 번호는 `13-path-planning/` 안의 파일 기준입니다.

노트의 파이썬 코드 조각 13개입니다. 모두 수업 코드에서 찾았습니다.

| 노트 줄 | 원본 | 영문판 | 내용 | 비고 |
|---|---|---|---|---|
| 84~95 | `디귿장면.py` 25~35행 | `u_wall_scene.py` 26~36행 | `decide` | 조각이 독스트링 줄을 뺐습니다 |
| 119~126 | `지도준비.py` 8~20행 | `map_prep.py` 9~21행 | `ROBOT_RADIUS`, `inflate` | 조각이 사이의 `blocked_cells`를 건너뜁니다 |
| 169~180 | `팔공간.py` 30~39행 | `arm_cspace.py` 31~40행 | `clearance` |  |
| 222~232 | `팔공간.py` 42~50행 | `arm_cspace.py` 43~51행 | `in_collision`, `segment_in_collision` |  |
| 261~271 | `b04_bfs_wave.py` 13~21행 | `b04_bfs_wave.py` 14~22행 | BFS 물결을 퍼뜨리는 반복 |  |
| 293~302 | `격자탐색.py` 22~29행 | `grid_search.py` 23~30행 | `passable_neighbors` |  |
| 326~333 | `격자탐색.py` 49~54행 | `grid_search.py` 50~55행 | `search`의 안쪽 반복 |  |
| 425~443 | `퍼텐셜.py` 11~27행 | `potential_field.py` 12~28행 | `potential`, `negative_gradient` |  |
| 467~473 | `b09_navfn.py` 23~27행 | `b09_navfn.py` 23~27행 | 거리장을 따라 내려가는 반복 |  |
| 567~576 | `표본계획.py` 99~106행 | `sampling_planners.py` 100~107행 | `shortcut` |  |
| 695~704 | `실습장면.py` 5~12행 | `lab_scene.py` 6~13행 | 장면의 상수 여섯 |  |
| 717~727 | `실습장면.py` 77~85행 | `lab_scene.py` 78~86행 | `CollisionChecker`의 `distance`, `in_collision` |  |
| 749~758 | `실습계획.py` 11~18행 | `lab_planner.py` 12~19행 | `plan` |  |

노트의 출력 블록 15개입니다. 영문판 출력의 숫자가 노트의 숫자와 같습니다.

| 노트 줄 | 영문판 출력 (`13-path-planning/` 안) | 비고 |
|---|---|---|
| 99~103 | `outputs/b01_trapped.txt` |  |
| 196~202 | `outputs/b03_cspace_arm.txt` |  |
| 275~283 | `outputs/b04_bfs_wave.txt` |  |
| 345~352 | `outputs/b05_grid_search.txt` |  |
| 367~374 | `outputs/b07_heuristic.txt` |  |
| 447~453 | `outputs/b08_potential.txt` |  |
| 475~478 | `outputs/b09_navfn.txt` |  |
| 521~526 | `outputs/b11_prm_rrt.txt` | 학습자 PC의 숫자 |
| 536~541 | `outputs/b12_rrt_seeds.txt` | 학습자 PC의 숫자 |
| 590~596 | `outputs/b13_smooth.patched.txt` | 교안의 숫자라서 한 줄을 고친 사본의 출력과 같습니다 |
| 612~615 | `outputs/b14_trapezoid.txt` |  |
| 627~632 | `outputs/lab19b_shortcut.txt` | 학습자 PC의 숫자 |
| 640~644 | `outputs/b16_fk_path.patched.txt` | 교안의 숫자라서 한 줄을 고친 사본의 출력과 같습니다 |
| 736~741 | `outputs/b18_scene.txt` |  |
| 772~777 | `outputs/b20_execute.txt` | 학습자 PC의 숫자(충돌 검사 12231) |

노트 본문과 페이지 머리글의 코드 글자 가운데 한글이 든 것입니다. 노트에 29가지가 있고, 그중 하나는 표 아래에 적었습니다.

| 노트의 글 | 영문판 | 있는 곳 |
|---|---|---|
| `팔공간.py` | `arm_cspace.py` | 57, 167행과 페이지 머리글 |
| `디귿장면.py` | `u_wall_scene.py` | 82행 |
| `지도준비.py` | `map_prep.py` | 117행 |
| `격자탐색.py` | `grid_search.py` | 291, 324행 |
| `퍼텐셜.py` | `potential_field.py` | 423행 |
| `표본계획.py` | `sampling_planners.py` | 216, 565행 |
| `시간매기기.py` | `time_parameterization.py` | 582행 |
| `실습장면.py` | `lab_scene.py` | 693행 |
| `실습계획.py` | `lab_planner.py` | 747행 |
| `실행도구.py` | `execution_tools.py` | 764행 |
| `선분_충돌` | `segment_in_collision` | 57, 216, 732행 |
| `int(np.ceil(np.linalg.norm(q2 - q1) / 간격)) + 1` | `int(np.ceil(np.linalg.norm(q2 - q1) / resolution)) + 1` | 57행 |
| `팔공간.여유` | `arm_cspace.clearance` | 64, 212행 |
| `탐색` | `search` | 324행 |
| `if 펼침[칸]: continue` | `if expanded[cell]: continue` | 379행. 파일에서는 두 줄입니다 |
| `퍼텐셜()` | `potential()` | 410행 |
| `목표_쪽` | `goal_bias` | 515행 |
| `지름길` | `shortcut` | 565행 |
| `스플라인` | `spline` | 582행 |
| `안전한_스플라인` | `safe_spline` | 586행 |
| `멈추며_가는_궤적` | `stop_and_go_trajectory` | 621행 |
| `모델.jnt_range` | `model.jnt_range` | 708행 |
| `충돌검사기` | `CollisionChecker` | 715행 |
| `계획하기` | `plan` | 747, 802행 |
| `실행` | `execute` | 764행 |
| `목표_함수(t)` | `target_fn(t)` | 764행 |
| `RuntimeError: 안전한 스플라인을 찾지 못했다` | `RuntimeError: Could not find a safe spline` | 53행과 페이지 머리글. 노트가 글을 줄여 적었습니다 |
| `RuntimeError: 안전한 스플라인을 찾지 못했다. 꺾은선 그대로 쓰자` | `RuntimeError: Could not find a safe spline. Use the polyline as it is` | 598행 |

- 노트 743행의 `그림_20.py`는 교안의 그림을 그린 스크립트 이름입니다. 수업 폴더에 없는 파일이라 영문판도 없습니다.

그림 생성기(`../ch13/figures/gen_figures.py`)는 수업 모듈을 이름으로 불러오고 스크립트를 돌려 전역 이름을 읽습니다.

- 모듈 이름(`ctx.mod("...")`과 `class_files`): `팔공간` → `arm_cspace`, `표본계획` → `sampling_planners`, `두링크` → `two_link`, `퍼텐셜` → `potential_field`, `디귿장면` → `u_wall_scene`, `점로봇` → `pointbot`, `격자도구` → `grid_tools`, `지도준비` → `map_prep`, `실습장면` → `lab_scene`. `class_files`에는 `격자탐색.py` → `grid_search.py`, `주행데이터.py` → `drive_data.py`, `방장면.py` → `room_scene.py`, `실습계획.py` → `lab_planner.py`, `실행도구.py` → `execution_tools.py`도 있습니다.
- `arm_cspace`에서 읽는 이름: `관절공간_지도` → `joint_space_map`, `간격_도` → `step_deg`, `여유` → `clearance`, `선분_충돌` → `segment_in_collision`, `충돌` → `in_collision`, `하한` → `Q_MIN`, `상한` → `Q_MAX`, `관절_점들` → `joint_points`, `링크_반지름` → `LINK_RADIUS`, `장애물들` → `OBSTACLES`
- `two_link`에서 읽는 이름: `위팔` → `UPPER_ARM`, `아래팔` → `FOREARM`
- `sampling_planners`에서 읽는 이름: `경로_길이` → `path_length`
- `potential_field`에서 읽는 이름: `퍼텐셜` → `potential`, `당김` → `ATTRACTIVE_GAIN`, `밂` → `REPULSIVE_GAIN`, `밂_범위` → `REPULSIVE_RANGE`
- `u_wall_scene`에서 읽는 이름: `시작` → `START`, `목표` → `GOAL`, `벽까지` → `distance_to_wall`, `벽들` → `WALLS`
- `pointbot`에서 읽는 이름: `최대_속도` → `MAX_SPEED`
- `grid_tools`에서 읽는 이름: `해상도` → `RESOLUTION`, `지도_원점` → `MAP_ORIGIN`
- `map_prep`에서 읽는 이름: `막힌_칸` → `blocked_cells`, `부풀리기` → `inflate`, `로봇_반지름` → `ROBOT_RADIUS`, `칸` → `point_to_cell`
- `lab_scene`에서 읽는 이름: `길이들` → `LINK_LENGTHS`, `팔_높이` → `ARM_HEIGHT`, `관절_한계` → `JOINT_LIMITS`, `시작_자세` → `START_POSE`, `목표_자세` → `GOAL_POSE`, `기둥들` → `PILLARS`
- `b04_bfs_wave.py`를 돌려 읽는 전역 이름: `행수` → `n_rows`, `열수` → `n_cols`, `지도` → `grid`, `걸음` → `steps`, `시작` → `start`, `목표` → `goal`
- `b08_potential.py`를 돌려 읽는 전역 이름: `위치` → `position`, `둘레` → `ring`
- `b09_navfn.py`를 돌려 읽는 전역 이름: `퍼텐셜_길` → `potential_path`, `규칙_길` → `rule_path`, `높이` → `heights`, `해상도` → `RESOLUTION`, `원점` → `ORIGIN`, `남은` → `remaining`, `통과` → `passable`, `길` → `path`, `길_점` → `path_points`, `칸` → `point_to_cell`
- `b20_execute.py`를 돌려 읽는 전역 이름: `정보` → `info`, `총시간` → `total_time`, `계획대로` → `planned`, `한번에` → `at_once`
- b09의 `X`, `Y`는 원래 영어라 그대로입니다. 실행 기록의 열쇠 "시각", "관절", "목표", "손끝", "접촉", "거리"는 `"time"`, `"q"`, `"target"`, `"tip"`, `"contacts"`, `"distance"`입니다.
- 자세 이름 `POSES = {"가": ...}`의 가, 나, 다, 라는 b03에서 `A`, `B`, `C`, `D`입니다. 생성기가 데이터에 싣는 `printed`(스크립트가 찍은 줄)는 영문판을 돌리면 영어 줄이 됩니다.
- 스크립트 파일 이름 `b02_inflate.py`, `b03_cspace_arm.py`, `b04_bfs_wave.py`, `b08_potential.py`, `b09_navfn.py`, `b11_prm_rrt.py`, `b20_execute.py`는 그대로입니다.

## 14장 (14-navigation)

2026-12-15에 더했습니다. 14장 예제(수업 판, 로봇 과정 저장소 `src/14-navigation`의 커밋 `5a0a40f`)의 파이썬 46개를 옮길 때 쓴 이름입니다. 본편이 36개(예제 14개, 직접 실행의 답 13개, 도우미 모듈 9개)이고 `추가` 폴더가 10개입니다. 파일 이름 대응표는 `14-navigation/README.md`에 있습니다.

- 위 장들과 같은 한국어 이름은 같은 영어 이름으로 옮겼습니다(`그림` → `fig`, `칸` → `ax`, `칸들` → `axes`, `생성기` → `rng`, `모델`, `데이터` → `model`, `data`, `렌더러` → `renderer`, `카메라` → `camera`, `포즈`, `포즈들` → `pose`, `poses`, `경로` → `path`, `궤적` → `trajectory`, `기록` → `log`, `이름` → `name`, `색` → `color`, `오차` → `error`, `초` → `seconds`, `시작` → `start`, `표본` → `samples`, `점들` → `points`, `방법` → `method`, `제어기` → `controller`).
- `바퀴로봇.py`는 8장의 파일과 같아서 8장의 영문판 `wheel_robot.py`를 그대로 썼습니다. 그 안의 이름은 모두 8장과 같습니다.
- 11장과 같은 이름도 그대로 썼습니다(`방_XML` → `ROOM_XML`, `라이다_높이` → `LIDAR_HEIGHT`, `해상도` → `RESOLUTION`, `지도_원점`, `지도_크기` → `MAP_ORIGIN`, `MAP_SIZE`, `거리표` → `dist_table`, `지나감`, `표본`, `비율` → `passed`, `samples`, `ratios`, `방향_오차` → `heading_err`).
- 새 이름은 PEP 8과 용어 기준(`../../hbkb/terms.md`)의 낱말을 따랐습니다(costmap, occupancy grid, obstacle, inflation, recovery, lidar, trajectory, controller, pose, odometry). Nav2에 같은 것의 이름이 있으면 그 이름을 썼습니다(`LETHAL_OBSTACLE`, `INSCRIBED_INFLATED_OBSTACLE`, `robot_radius`, `inflation_radius`, `cost_scaling_factor`, `xy_goal_tolerance`, `required_movement_radius`, `movement_time_allowance`).
- 그리스 글자 이름은 7장, 8장처럼 풀어 썼습니다(`θ` → `theta`, `ω` → `omega`, `최고_ω` → `OMEGA_MAX`). 출력 문구와 독스트링 속의 θ, ω, π는 그대로입니다.
- 원래 영어인 이름(`dwa`, `a_star`, `v`, `x`, `y`, `dt`, `k`, `g`, `z`, `P`, `i`, `j`, `c`, `r`, `t`, `dx`, `dy`, `di`, `dj`)은 그대로입니다.

이 절의 이름 표는 8장, 11장처럼 열이 넷입니다(한국어, 영어, 쓰인 곳, 비고). 쓰인 곳의 `b05`, `lab23c`, `map_tools` 같은 이름은 `14-navigation/` 안의 파일입니다. `extra/` 폴더의 개정 판 9개는 본편과 같은 이름을 쓰므로 표에는 본편만 적었습니다. `make_figures`는 `extra/make_figures.py`입니다. 이 대응은 코드에서 뽑았습니다. 원본과 영문판을 토큰으로 나누면 46쌍 모두 토큰이 하나씩 맞물리므로, 같은 자리에 나온 원본 이름과 영어 이름이 짝입니다. 이름 480개 가운데 바뀐 것이 251개이고, 한 이름이 뜻에 따라 둘 이상으로 갈린 것까지 세면 짝은 266개입니다. 그 가운데 위 장들의 표에 같은 한국어 이름이 없었거나 다른 영어 이름만 있던 것이 162개입니다.

### 모듈과 폴더 (14장)

| 한국어 | 영어 | 쓰인 곳 | 비고 |
|---|---|---|---|
| 이동도구 | `motion_tools` | drive_scene tracking_tools nav_lab b01 b02 b03 lab21a lab21b lab21c b04 lab22a b10 make_figures | 차동 구동(differential drive) 로봇의 기구학: 바퀴 속도와 몸의 속도, 유니사이클 모델의 한 걸음 |
| 주행장면 | `drive_scene` | nav_lab b02 lab21b b07 b08 lab23a lab23b b13 b14 b15 lab25a lab25b make_figures | 두 바퀴 로봇과 2차원 라이다(lidar)가 있는 MuJoCo 방 |
| 추종도구 | `tracking_tools` | trial_path nav_lab b05 lab22b lab22c b10 b11 lab24a | 경로 추종: 순수 추종, 스탠리, 명령이 늦게 듣는 바퀴로 달리기 |
| 시험길 | `trial_path` | b05 lab22b lab22c b11 lab24a | 경로 추종을 시험하는 경로 |
| 지도도구 | `map_tools` | nav_lab b07 b08 lab23a lab23b b14 b15 lab25a lab25b make_figures | 점유 격자, 부풀린 비용 지도(costmap), 그 위의 A* |
| 동적창 | `dynamic_window` | nav_lab b09 b10 lab23c lab25a | 동적 창 방식(DWA) |
| 바퀴로봇 | `wheel_robot` | b11 lab24a | 8장의 파일과 같음. 8장의 영문판을 그대로 씀 |
| 감시도구 | `checker_tools` | nav_lab b12 lab24b make_figures | 도착 판정과 진척 감시 |
| 내비실습 | `nav_lab` | b14 b15 lab25a lab25b make_figures | 14.9절 실습 |
| 추가 (폴더) | `extra` | 개정 판 9개와 make_figures | 5장의 폴더 `보충` → `extra`와 같은 영어 이름. 원본 파일의 주석은 이 폴더를 `개정`이라고 적음 |
| 그림_만들기 | `make_figures` | extra | 교안 그림을 만드는 파일. 6장 `그림_만들기` → `make_figures`와 같은 이름 |

### 클래스와 함수 (14장)

| 한국어 | 영어 | 쓰인 곳 | 비고 |
|---|---|---|---|
| 각도_감싸기 | `wrap_angle` | motion_tools tracking_tools wheel_robot nav_lab b04 lab22a b11 lab24a | 8장과 같은 이름. `motion_tools`와 `wheel_robot`에 하나씩 있음(원본도 두 파일에 있음) |
| 바퀴에서_속도 | `velocity_from_wheels` | motion_tools tracking_tools nav_lab b01 b02 lab21a make_figures | 두 바퀴의 각속도에서 몸의 선속도 v와 각속도 ω로 |
| 속도에서_바퀴 | `wheels_from_velocity` | motion_tools tracking_tools nav_lab b01 b02 lab21b | 원하는 v, ω에서 두 바퀴의 각속도로 |
| 유니사이클_걸음 | `unicycle_step` | motion_tools tracking_tools b03 lab21c b04 lab22a b10 make_figures | 유니사이클 모델(unicycle model)의 한 걸음. `dwa` 그림 풀이가 인용하는 이름 |
| 라이다 | `lidar_points` | drive_scene nav_lab | 함수. 한 바퀴 재서 맞은 점들을 방 좌표로 돌려줌 |
| 로봇_포즈 | `robot_pose` | drive_scene nav_lab b02 lab21b | MuJoCo가 아는 참 포즈를 돌려주는 함수. `make_scene`의 인자 이름도 원본처럼 같음 |
| 장면_만들기 | `make_scene` | drive_scene b02 lab21b b07 b08 lab23a lab23b b13 b14 b15 lab25a lab25b make_figures | 4장과 같은 이름 |
| 가까운_번호 | `nearest_index` | tracking_tools nav_lab b10 | 지난 번호 앞쪽의 창 안에서 가장 가까운 경로 점의 번호 |
| 다시_찍기 | `resample_path` | tracking_tools trial_path nav_lab b10 | 경로를 같은 간격의 점으로 다시 찍음 |
| 따라_달리기 | `follow_path` | tracking_tools b05 lab22b lab22c b11 lab24a | 명령이 늦게 듣는 바퀴로 경로를 따라 달림 |
| 순수_추종 | `pure_pursuit` | tracking_tools b05 lab22b b10 b11 lab24a | 순수 추종(pure pursuit) |
| 스탠리 | `stanley` | tracking_tools b05 lab22c | 스탠리 방법(Stanley method) |
| 옆_오차들 | `cross_track_errors` | tracking_tools b05 lab22b lab22c b11 | 옆 오차(cross-track error)는 경로에서 옆으로 벗어난 거리 |
| 비용_지도 | `build_costmap` | map_tools nav_lab b07 b08 lab23a lab23b | 비용 지도(costmap). Nav2 부풀림 층(inflation layer)의 식 |
| 장애물까지 | `dist_to_obstacle` | map_tools b08 lab23b | 점마다 가장 가까운 찬칸까지의 거리 |
| 점으로 | `to_point` | map_tools | 격자 칸 번호에서 칸 가운데의 방 좌표로 |
| 지도_그리기 | `build_occupancy_grid` | map_tools b07 b08 lab23a lab23b b14 b15 lab25a lab25b make_figures | 장면의 모양에서 점유 격자(occupancy grid)를 칠함 |
| 칸으로 | `to_cell` | map_tools | 방 좌표의 점에서 격자 칸 번호로 |
| 후보_굴리기 | `rollout_candidates` | dynamic_window b09 | 후보 (v, ω)마다 1.5초 앞까지 굴린 궤적. `dwa` 그림 풀이가 인용하는 이름 |
| ekf_갱신 | `ekf_update` | wheel_robot b11 lab24a | 8장과 같은 이름 |
| ekf_예측 | `ekf_predict` | wheel_robot b11 lab24a | 8장과 같은 이름 |
| 움직이기 | `move` | wheel_robot | 8장과 같은 이름 |
| 움직임_야코비안 | `motion_jacobian` | wheel_robot | 8장과 같은 이름 |
| 움직임_잡음 | `motion_noise` | wheel_robot | 8장과 같은 이름 |
| 표지_보기 | `observe_landmark` | wheel_robot b11 lab24a | 8장과 같은 이름 |
| 표지_야코비안 | `landmark_jacobian` | wheel_robot | 8장과 같은 이름 |
| 다시 | `reset_baseline` | checker_tools nav_lab | `ProgressChecker`의 메서드. 기준점을 지금 자리와 시각으로 옮김 |
| 도착했나 | `is_goal_reached` | checker_tools nav_lab b12 | 도착 판정. Nav2의 goal checker가 하는 일 |
| 막혔나 | `is_stuck` | checker_tools nav_lab b12 lab24b make_figures | `ProgressChecker`의 메서드 |
| 진척_감시 | `ProgressChecker` | checker_tools nav_lab b12 lab24b make_figures | 클래스. Nav2의 progress checker가 하는 일 |
| 경로_막혔나 | `is_path_blocked` | nav_lab | 남은 경로가 내접 비용 이상인 칸을 지나는지 |
| 넣기 | `insert_scan` | nav_lab | `ObstacleLayer`의 메서드. 11장 `스캔_넣기`와 같은 영어 이름 |
| 목적지_하나 | `navigate_to_goal` | nav_lab b14 b15 lab25a lab25b make_figures | 목적지 하나까지의 내비게이션 고리 |
| 몰기 | `drive` | nav_lab | 바퀴 명령을 유지하고 시뮬레이션을 초만큼 진행. b03의 `달리기`와 같은 영어 이름(다른 파일) |
| 부딪혔나 | `in_collision` | nav_lab | 로봇이 바닥 말고 다른 것에 닿았는지 |
| 사람_위치 | `person_position` | nav_lab | 아래 복도를 오가는 사람의 시각 t의 자리 |
| 장애물_층 | `ObstacleLayer` | nav_lab b14 b15 lab25a lab25b make_figures | 클래스. 비용 지도의 장애물 층(obstacle layer) |
| 칸_번호들 | `cell_indices` | nav_lab | 점들의 격자 칸 번호(지도 밖은 가장자리로 자름). 11장의 메서드 `칸_번호`는 `cell_index` |
| 달리기 | `drive` | b03 lab21c | 바퀴 명령 목록대로 유니사이클 모델을 굴림. 8장 `drive`와 같은 이름 |
| 점으로_가기 | `go_to_point` | b04 lab22a | 교안 14.2절의 점으로 가기 |
| 달리기 | `run` | b10 | 방법과 사람이 지나는 시각을 받아 한 판을 끝까지 달림 |
| 장애물들 | `obstacles_at` | b10 | 시각 t의 장애물 (중심, 반지름) 목록을 돌려주는 함수. 변수 `장애물`은 `obstacles` |
| 알기 | `localize` | b11 lab24a | `make_localizer` 안의 함수. `follow_path`의 인자 `위치_알기`와 같은 영어 이름 |
| 위치_추정기 | `make_localizer` | b11 lab24a | 제어기에 줄 포즈를 만드는 함수를 만들어 돌려줌 |
| 막힌_판_그림 | `plot_blocked_run` | make_figures | 그림 `blocked.png` |
| 바퀴_다섯_쌍 | `plot_wheel_pairs` | make_figures | 그림 `wheel_pairs.png` |
| 진척_그림 | `plot_progress` | make_figures | 그림 `progress.png` |
| 비용 (장애물_층의 메서드) | `costmap` | nav_lab | 정적 찬칸과 본 칸을 합친 비용 지도를 돌려줌 |
| dwa | `dwa` (그대로) | dynamic_window b09 b10 lab23c nav_lab | 원래 영어 이름 |
| a_star | `a_star` (그대로) | map_tools b08 lab23b nav_lab | 원래 영어 이름 |

### 상수 (14장)

| 한국어 | 영어 | 쓰인 곳 | 비고 |
|---|---|---|---|
| 바퀴_간격 | `WHEEL_BASE` | motion_tools drive_scene | 8장과 같은 이름. 0.26 m. 용어 기준의 낱말은 wheel separation(아래 "용어 기준과 견준 것") |
| 바퀴_반지름 | `WHEEL_RADIUS` | motion_tools drive_scene | 8장과 같은 이름. 0.05 m |
| 라이다_높이 | `LIDAR_HEIGHT` | drive_scene | 11장과 같은 이름. 0.3 m |
| 라이다_최대 | `LIDAR_MAX_RANGE` | drive_scene | 6 m. 11장 `최대_거리`는 `MAX_RANGE` |
| 방_XML | `ROOM_XML` | drive_scene | 11장과 같은 이름. 안의 MJCF 이름은 아래 "MJCF 이름" 표 |
| 시험_경로 | `TRIAL_PATH` | trial_path b05 lab22b lab22c b11 lab24a | 곧은 길, 직각 모퉁이, 물결을 이은 시험 경로 |
| 내접 | `INSCRIBED_INFLATED_OBSTACLE` | map_tools nav_lab b07 | 253. Nav2 비용 지도의 상수 이름 |
| 지도_원점 | `MAP_ORIGIN` | map_tools nav_lab b07 b08 lab23a b14 make_figures | 11장과 같은 이름 |
| 지도_크기 | `MAP_SIZE` | map_tools nav_lab b07 b08 b14 make_figures | 11장과 같은 이름. (212, 172)칸 |
| 치명 | `LETHAL_OBSTACLE` | map_tools b07 | 254. Nav2 비용 지도의 상수 이름 |
| 해상도 | `RESOLUTION` | map_tools nav_lab b07 b08 lab23a b14 make_figures | 11장과 같은 이름. 0.05 m |
| 가속_v | `V_ACCEL` | dynamic_window | 1.0 m/s² |
| 가속_ω | `OMEGA_ACCEL` | dynamic_window | 3.0 rad/s² |
| 굴림_간격 | `ROLLOUT_DT` | dynamic_window | 0.1 s. 굴릴 때의 시간 간격 |
| 내다볼_초 | `HORIZON` | dynamic_window | 1.5 s. 후보를 굴려 보는 시간 |
| 몸_반지름 | `BODY_RADIUS` | dynamic_window nav_lab b10 | `dynamic_window`는 0.2 m(몸 0.18 m와 여유 0.02 m), `nav_lab`은 0.18 m. 원본도 두 모듈에 같은 이름이 따로 있음 |
| 무게 | `WEIGHTS` | dynamic_window lab25a | 점수의 세 무게를 담은 사전. 키는 아래 "사전의 키" 표 |
| 주기 | `PERIOD` | dynamic_window | 0.1 s. 제어 주기. 4장, 7장, 12장의 `PERIOD`와 같은 이름 |
| 최고_v | `V_MAX` | dynamic_window b04 lab22a b09 | 0.5 m/s. b04와 lab22a에도 같은 이름의 값이 따로 있음 |
| 최고_ω | `OMEGA_MAX` | dynamic_window b04 lab22a b09 | 1.5 rad/s |
| 최저_v | `V_MIN` | dynamic_window | 0.0 m/s |
| 표지_R | `LANDMARK_R` | wheel_robot b11 lab24a | 8장과 같은 이름 |
| 제어_주기 | `CONTROL_PERIOD` | nav_lab | 0.1 s |
| 사분_ω | `QUARTER_TURN_OMEGA` | b03 lab21c | 2초에 90도를 도는 각속도(π/4 rad/s) |
| 표지들 | `LANDMARKS` | b11 | 8장과 같은 이름 |
| 네_표지 | `FOUR_LANDMARKS` | lab24a | b11의 `LANDMARKS`와 같은 네 표지. 원본이 다른 이름을 씀 |
| 문_막이 | `DOOR_BLOCKER` | b15 lab25b | 왼쪽 문을 막는 상자의 MJCF 한 줄 |
| 장_폴더 | `CHAPTER_DIR` | make_figures | `extra/`의 위 폴더(장 폴더) |

### 변수와 인자 (14장)

비고가 있는 이름은 한 줄씩 적고, 나머지는 쓰인 파일이 같은 이름끼리 한 줄에 모았습니다.

| 한국어 | 영어 | 쓰인 곳 | 비고 |
|---|---|---|---|
| θ | `theta` | motion_tools drive_scene dynamic_window wheel_robot b02 b03 lab21b lab21c make_figures | 포즈의 방향. 7장, 8장처럼 풀어 씀 |
| ω | `omega` | motion_tools tracking_tools nav_lab b01 b03 lab21a lab21c b10 make_figures | 몸의 각속도. 7장, 8장처럼 풀어 씀 |
| 각 | `angle` | motion_tools wheel_robot |  |
| 반지름 | `radius` | motion_tools b01 lab21a lab24b |  |
| 새_θ, 오른_각속도, 왼_각속도 | `new_theta`, `omega_right`, `omega_left` | motion_tools |  |
| 오른, 왼 | `right`, `left` | motion_tools b01 lab21a make_figures |  |
| 포즈 | `pose` | motion_tools tracking_tools dynamic_window checker_tools nav_lab b03 lab21c b04 b05 lab22a lab22b lab22c b10 b11 lab24a make_figures |  |
| 거리 | `ranges` | drive_scene | 레이마다 잰 거리 배열. 11장 room_scene과 같은 이름 |
| 맞은_것 | `geom_ids` | drive_scene | `mj_multiRay`가 채우는 맞은 geom의 번호 배열 |
| 맞음 | `hit` | drive_scene | 레이가 무엇인가에 맞았는지의 참/거짓 배열 |
| 각도들, 개수, 더할_XML, 방향들 | `angles`, `count`, `extra_xml`, `directions` | drive_scene |  |
| 데이터 | `data` | drive_scene nav_lab b02 lab21b b13 b14 b15 lab25a lab25b make_figures |  |
| 모델 | `model` | drive_scene map_tools nav_lab b02 lab21b b07 b08 lab23a lab23b b13 b14 b15 lab25a lab25b make_figures |  |
| 번호 | `idx` | tracking_tools nav_lab b05 lab22b lab22c b10 b11 lab24a | 경로 점의 번호. 11장 `idx`와 같은 이름 |
| 아는_포즈 | `known_pose` | tracking_tools | 제어기가 아는 포즈(참 포즈이거나 추정 포즈) |
| 앞_거리 | `lookahead` | tracking_tools b05 lab22b | 순수 추종이 앞을 보는 거리(look-ahead distance) |
| 옆_오차 | `cross_track_error` | tracking_tools | 경로의 왼쪽이면 + |
| 위치_알기 | `localize` | tracking_tools b11 lab24a | `follow_path`의 인자. 참 포즈를 받아 제어기에 줄 포즈를 돌려주는 함수 |
| 지연 | `lag` | tracking_tools | 바퀴가 명령을 따라가는 1차 지연의 시간 상수(초) |
| ω_한계, 간격, 거리들, 경로_방향, 곡률, 끝, 넘은, 누적, 명령, 바퀴, 새_누적, 시작_포즈, 알파, 이전, 접선, 조각, 조향, 주기, 창 | `omega_limit`, `spacing`, `dists`, `path_heading`, `curvature`, `end`, `beyond`, `cumulative`, `command`, `wheels`, `new_cumulative`, `start_pose`, `alpha`, `prev`, `tangent`, `segments`, `steer`, `period`, `window` | tracking_tools |  |
| 경로 | `path` | tracking_tools nav_lab b05 lab22b lab22c b08 b10 lab23b b11 lab24a make_figures |  |
| 궤적 | `trajectory` | tracking_tools b03 b04 b05 lab22a lab22b lab22c b10 b11 lab24a make_figures |  |
| 목표 | `goal` | tracking_tools map_tools checker_tools nav_lab b04 lab22a b08 b14 lab25a |  |
| 위치 | `position` | tracking_tools checker_tools |  |
| 점들 | `points` | tracking_tools map_tools nav_lab b10 |  |
| 제어기 | `controller` | tracking_tools b05 lab22b b11 lab24a |  |
| 초 | `seconds` | tracking_tools nav_lab b03 lab21c |  |
| _꺾은선, _물결, _물결_x | `_polyline`, `_wave`, `_wave_x` | trial_path |  |
| 감쇠 | `cost_scaling_factor` | map_tools lab23a | Nav2 부풀림 층의 매개변수 이름. lab23a는 이 이름의 키워드로 부름 |
| 로봇_반지름 | `robot_radius` | map_tools | Nav2 부풀림 층의 매개변수 이름 |
| 부풀림_반지름 | `inflation_radius` | map_tools | Nav2 부풀림 층의 매개변수 이름 |
| 비용 | `costmap` | map_tools nav_lab b07 b08 lab23a lab23b | 비용 지도 배열. `ObstacleLayer`의 메서드 `비용`도 `costmap` |
| 비용_무게 | `cost_weight` | map_tools b08 lab23b | `a_star`의 인자. 비용을 길이에 얼마나 얹을지 |
| 찬칸 | `occupied` | map_tools b07 b08 lab23a lab23b | 점유 격자 배열(True가 찬칸). 11장 `참_찬칸` → `true_occupied`와 같은 낱말 |
| 거리 | `dist` (map_tools의 배열), `distance` (b04 lab22a의 한 값) | map_tools b04 lab22a | 칸마다 장애물까지 거리와, 목표까지 거리 |
| 거리표, 길, 다음, 부모, 새_g, 시작, 열린, 이웃, 점, 지금, 칸 | `dist_table`, `path`, `neighbor`, `parent`, `new_g`, `start`, `open_set`, `neighbors`, `point`, `current`, `cell` | map_tools |  |
| v들 | `vs` | dynamic_window b09 | 후보들의 선속도 배열 |
| ω들 | `omegas` | dynamic_window b09 | 후보들의 각속도 배열 |
| 가까운 | `nearby` | dynamic_window | 로봇에서 3 m 안의 장애물 점들 |
| 가능 | `feasible` | dynamic_window b09 | 버리지 않은 후보의 참/거짓 배열. 사전의 키와 같은 낱말 |
| 걸음 | `n_steps` | dynamic_window | 굴릴 걸음 수. 4장 `n_steps`와 같은 이름 |
| 끝_거리 | `end_dist` | dynamic_window | 궤적의 끝에서 목표점까지의 거리 |
| 목표점 | `goal_point` | dynamic_window nav_lab | 경로에서 1 m 앞의 점. `dwa`의 인자 |
| 사이 | `gaps` | dynamic_window | 궤적의 점과 장애물 점 사이의 거리 배열 |
| 여유 | `clearance` | dynamic_window b08 b10 lab23b | 장애물까지 남은 거리. `dwa` 그림 풀이가 쓰는 이름 |
| 장애물점 | `obstacle_points` | dynamic_window | `dwa`의 인자. 라이다가 본 점들 |
| 점수 | `scores` | dynamic_window | 후보 전체의 점수 배열 |
| 지금_v | `current_v` | dynamic_window nav_lab lab23c | 지금의 선속도. `dwa`의 인자. nav_lab에서는 바퀴 속도에서 구한 값 |
| 지금_ω | `current_omega` | dynamic_window nav_lab | 지금의 각속도. `dwa`의 인자 |
| 최선 | `best` | dynamic_window b09 | 점수가 가장 높은 후보의 번호 |
| v_범위, ω_범위, 값, 궤적 | `v_range`, `omega_range`, `value`, `trajectories` | dynamic_window |  |
| Q_배율 | `q_scale` | wheel_robot | 8장과 같은 이름 |
| 가운데 | `mid_heading` | wheel_robot | 8장과 같은 이름 |
| 이동 | `distance` | wheel_robot b11 lab24a | 오도메트리가 알려 준 한 걸음의 이동 거리. 8장과 같은 이름 |
| 회전 | `turn` | wheel_robot b11 lab24a | 오도메트리가 알려 준 한 걸음의 회전. 8장과 같은 이름 |
| 상태, 혁신 | `state`, `innovation` | wheel_robot |  |
| 표지 | `landmark` | wheel_robot b11 lab24a |  |
| 거리_허용 | `xy_goal_tolerance` | checker_tools | Nav2 goal checker의 매개변수 이름 |
| 기준_시각 | `baseline_time` | checker_tools b12 lab24b | `ProgressChecker`의 속성 |
| 기준_위치 | `baseline_position` | checker_tools b12 lab24b | `ProgressChecker`의 속성 |
| 반지름 | `required_movement_radius` | checker_tools lab24b | Nav2 progress checker의 매개변수 이름. 인자와 속성 |
| 허용_초 | `movement_time_allowance` | checker_tools | Nav2 progress checker의 매개변수 이름. 인자와 속성 |
| 시각 | `t` | checker_tools b12 lab24b b15 lab25b make_figures |  |
| 기록 | `log` | nav_lab b11 lab24a b14 b15 lab25a lab25b make_figures | 기록 사전. 8장, 12장과 같은 이름. 키는 아래 "사전의 키" 표 |
| 본 | `seen` | nav_lab b14 make_figures | `ObstacleLayer`의 속성. 라이다가 본 칸 |
| 정적 | `static` | nav_lab b14 make_figures | `ObstacleLayer`의 속성. 처음 지도의 찬칸 |
| 최대_복구 | `max_recoveries` | nav_lab lab25b | 복구를 몇 번까지 해 볼지. 출력 글 `max_recoveries`도 같음 |
| 감시 | `checker` | nav_lab b12 lab24b make_figures |  |
| 결과 | `result` | nav_lab b09 b10 lab23c |  |
| 길이, 로봇_xy, 로봇들, 몸1, 몸2, 방향_차, 비율, 시작_시각, 정적_찬칸, 지나감, 찾은, 최대_초, 표본 | `lengths`, `robot_xy`, `robot_bodies`, `body1`, `body2`, `heading_diff`, `ratios`, `start_time`, `static_occupied`, `passed`, `found`, `max_seconds`, `samples` | nav_lab |  |
| 이름 | `name` | nav_lab b03 lab21c lab24a b14 lab25a |  |
| 층 | `layer` | nav_lab b14 b15 lab25a lab25b make_figures |  |
| v_명령, ω_명령, 몸_ω, 앞_속도, 옆_속도들 | `v_cmd`, `omega_cmd`, `body_omega`, `forward_speed`, `lateral_speeds` | b02 lab21b |  |
| 바퀴_v, 바퀴_ω | `wheel_v`, `wheel_omega` | b02 |  |
| 그림, 칸 | `fig`, `ax` | b03 b04 b05 b07 b08 b09 b10 b11 b14 make_figures |  |
| 명령들, 방법들 | `commands`, `methods` | b03 lab21c |  |
| 포즈들 | `poses` | b03 |  |
| k_거리, k_방향, 방향_오차 | `k_dist`, `k_heading`, `heading_err` | b04 lab22a |  |
| 결과, 목표들, 칸들 | `results`, `goals`, `axes` | b04 |  |
| 길이 | `length` | b04 lab22a b08 lab23b |  |
| 방법 | `method` | b04 lab22a b10 |  |
| 오차 | `error` | b05 lab22b lab22c b11 |  |
| 면 | `im` | b07 | `imshow`가 돌려준 것. 9장과 같은 이름 |
| 범위 | `extent` | b07 b08 b14 make_figures | `imshow`의 `extent`. 11장과 같은 이름 |
| 벽_끝 | `wall_end` | b07 lab23a |  |
| 무게 | `weight` | b08 lab23b |  |
| 색 | `color` | b08 b10 b11 b14 make_figures |  |
| 각 | `angles` | b09 b10 lab23c |  |
| 궤, 됨 | `traj`, `ok` | b09 |  |
| 기둥 | `pillar` | b09 lab23c |  |
| 둘레 | `ring` | b10 | 단위원 위의 24점. 장애물 둘레를 만드는 데 씀 |
| 시각 | `pass_time` | b10 | b10의 반복 변수. 인자 `지나는_시각`과 같은 것을 가리켜 한 이름으로 옮김 |
| 최소 | `closest` | b10 | 가장 가까웠던 순간의 (여유, 로봇 속도) 쌍 |
| 결과들, 부딪힘, 사람_y, 장애물, 지나는_시각 | `results`, `collisions`, `person_y`, `obstacles`, `pass_time` | b10 |  |
| 기둥_y, 쪽 | `pillar_y`, `side` | lab23c |  |
| 참 | `true_state` | b11 lab24a | 참 포즈 하나(함수 `localize`의 인자). 8장 `wheel_scene`, `b14`와 같은 이름 |
| 출처 | `source` | b11 lab24a | 제어기에 줄 포즈의 출처 글 |
| 고치기_전, 추정_오차 | `before_update`, `estimate_error` | b11 |  |
| 생성기, 추정 | `rng`, `estimate` | b11 lab24a |  |
| 치우침, 표지들 | `bias`, `landmarks` | lab24a |  |
| 렌더러, 카메라 | `renderer`, `camera` | b13 |  |
| 거리, 기록들 | `distance`, `logs` | b14 |  |
| 목적지들 | `destinations` | b14 lab25a |  |
| 사건 | `event` | b15 lab25b |  |
| 동적창 | `dynamic_window` | lab25a | lab25a가 `import dynamic_window`로 모듈째 불러 `dynamic_window.WEIGHTS`를 바꿈 |
| 줄 | `parts` | lab25a | 출력 한 줄에 이어 붙일 조각 목록. 10장 b13과 같은 이름 |
| 여유_무게 | `clearance_weight` | lab25a |  |
| 포기 | `gave_up` | lab25b | 사건 가운데 `"gave up"`의 시각 목록 |
| 문_막이 | `door_blocker` | make_figures | `plot_blocked_run` 안의 지역 변수라 소문자. b15, lab25b의 `DOOR_BLOCKER`와 같은 글 |
| 번호 | `number` | make_figures | 바퀴 쌍의 번호(1~5) |
| 막힌_x, 막힌_시각, 본_칸, 색들, 시각들, 쌍들, 위치들 | `stuck_x`, `stuck_time`, `seen_cells`, `colors`, `times`, `pairs`, `positions` | make_figures |  |

### 사전의 키 (14장)

| 한국어 | 영어 | 쓰인 곳 | 비고 |
|---|---|---|---|
| `dwa`가 돌려주는 사전의 키 "v", "ω", "막힘", "궤적", "가능", "최선" | `"v"`, `"omega"`, `"blocked"`, `"trajectories"`, `"feasible"`, `"best"` | dynamic_window nav_lab b09 b10 lab23c | `"v"`는 그대로. 고른 명령 둘, 모든 후보가 막혔는지, 후보마다 굴린 궤적, 버리지 않은 후보, 고른 후보의 번호 |
| 점수 무게 사전 `무게`의 키 "목표", "여유", "속도" | `"goal"`, `"clearance"`, `"speed"` | dynamic_window lab25a | lab25a가 `dynamic_window.WEIGHTS["clearance"]`를 바꿈 |
| 위치 추정기의 사전 키 "추정", "P", "이전_참", "참들", "추정들", "점프" | `"estimate"`, `"P"`, `"prev_true"`, `"true_poses"`, `"estimates"`, `"jumps"` | b11 lab24a | `"P"`는 그대로. lab24a는 앞의 셋과 "횟수" → `"count"` |
| 목적지 하나의 기록 사전 키 "궤적", "경로들", "최소_여유", "다시_계획", "복구", "부딪힘", "사건", "걸린_초", "도착" | `"trajectory"`, `"paths"`, `"min_clearance"`, `"replans"`, `"recoveries"`, `"collisions"`, `"events"`, `"elapsed"`, `"reached"` | nav_lab b14 b15 lab25a lab25b make_figures | 도우미 비교에서 키의 순서까지 같은지 확인 |

### 견주는 데 쓰는 글 (14장)

코드가 `==`로 견주거나 사전의 키로 쓰는 글입니다. 두 곳을 함께 바꾸었습니다.

| 한국어 | 영어 | 쓰인 곳 | 비고 |
|---|---|---|---|
| 사건 글 "경로 계획", " 실패", "길 없음 → 복구", "진척 없음 → 복구", "포기" | `"path planning"`, `" failed"`, `"no path -> recovery"`, `"no progress -> recovery"`, `"gave up"` | nav_lab lab25b | `log["events"]`에 시각과 함께 쌓는 글. b15가 그대로 찍고 lab25b가 `event == "gave up"`으로 고름 |
| 방법 이름 "그냥 가기", "방향만큼 줄이기", "먼저 돌고 가기" | `"just go"`, `"slow by heading"`, `"turn first"` | b04 lab22a | `go_to_point`가 `method`와 견주는 글. 출력 머리말과 그래프 제목에도 씀 |
| 방법 이름 "순수 추종만", "DWA" | `"pure pursuit only"`, `"DWA"` | b10 | `run`이 `method`와 견주는 글. 출력 머리말과 범례에도 씀 |
| 포즈의 출처 "참 포즈", "오도메트리만", "EKF" | `"true pose"`, `"odometry only"`, `"EKF"` | b11 lab24a | `make_localizer`가 `source`와 견주는 글. lab24a는 "오도메트리" → `"odometry"`와 `"EKF"` |
| 목적지 이름 "가", "나", "다", "라" | `"A"`, `"B"`, `"C"`, `"D"` | b14 lab25a | 출력과 그림 속 글자에도 씀. make_figures의 "목적지 나"는 `destination B` |
| "직진" | `"straight"` | b01 lab21a lab23c | b01, lab21a에서는 ω가 0일 때 회전 반지름 대신 찍는 글, lab23c에서는 어느 쪽으로도 돌지 않을 때의 글 |
| 도는 쪽 "오른쪽(시계)", "왼쪽(반시계)" | `"right (clockwise)"`, `"left (counterclockwise)"` | lab23c |  |
| b03, lab21c의 방법 이름 "돌고·가고·돌기", "평행 주차(뒤로 S자, 앞으로)", "마지막 돌기를 뺌", "오른쪽 0.5m: 오른쪽으로 돌고·가고·왼쪽으로 돌기" | `"turn, drive, turn"`, `"parallel parking (S-curve backward, then forward)"`, `"without the last turn"`, `"0.5 m to the right: turn right, drive, turn left"` | b03 lab21c | 사전의 키이자 출력 머리말과 범례 |

### MJCF 이름 (14장)

| 한국어 | 영어 | 쓰인 곳 | 비고 |
|---|---|---|---|
| geom 이름 상자 | `box` | drive_scene | 지도에 없는 긴 상자(group 1) |
| 몸체 이름 사람 | `person` | drive_scene | mocap 몸체. `nav_lab`의 `drive`가 `data.mocap_pos[0]`으로 옮김 |
| 몸체 이름 로봇, 왼바퀴, 오른바퀴 | `robot`, `left_wheel`, `right_wheel` | drive_scene nav_lab | 8장 wheel_scene과 같은 이름. `lidar_points`의 `model.body("robot")`, `in_collision`의 이름 목록 |
| 관절 이름과 액추에이터 이름 왼쪽, 오른쪽 | `left`, `right` | drive_scene | 8장과 같은 이름. 액추에이터의 순서(왼쪽, 오른쪽)는 그대로 |

### 출력 문구 (14장)

| 한국어 | 영어 | 쓰인 곳 | 비고 |
|---|---|---|---|
| 출력 "저장:" | `Saved:` | 그림을 저장하는 10개 파일과 make_figures |  |
| 단위 m, m/s, rad/s, 초, 도를 숫자에 붙여 쓴 것 | `0.30 m/s`, `0.769 rad/s`, `14.9 s`, `88.1 deg` | 출력 문구 | 숫자와 단위 사이를 한 칸 띄움. 그림의 축 이름 `x(m)`도 `x (m)` |
| → | `->` | 출력 문구, 사건 글 | b14의 범례 "→ 가"는 `to A` |
| N번, N칸, N개 | `2`, `7116 cells`, `105 candidates` | b07 b09 b10 b14 b15 lab25b | b14의 표와 b15의 끝 줄은 숫자만 찍음(머리말이 무엇의 횟수인지 말함) |
| "예", "아니요" | `yes`, `no` | b14 b15 | 도착했는지 |
| "도착", "실패" | `reached`, `failed` | lab25a |  |
| b14의 표 머리말 "목적지 \| 도착 \| 걸린 시간 \| 달린 거리 \| 최소 여유 \| 다시 계획 \| 복구 \| 부딪힘" | `destination \| reached \| time \| distance driven \| min clearance \| replans \| recoveries \| collisions` | b14 |  |
| "앞을 보는 거리", "옆 오차 평균, 최대", "걸린 시간" | `look-ahead`, `cross-track error mean, max`, `time` | b05 lab22b lab22c |  |
| "치명", "내접", "부풀림", "빈칸" | `lethal`, `inscribed`, `inflated`, `free` | b07 | 비용 254, 253, 1~252, 0인 칸의 수 |
| "비용 무게", "장애물까지 최소, 평균", "최소 여유" | `cost weight`, `distance to obstacles min, mean`, `min clearance` | b08 lab23b |  |
| "창 안의 후보 N개 중 버린 것 M개", "고른 명령" | `Of the N candidates in the window, M were discarded`, `Chosen command` | b09 | 숫자의 순서는 원본과 같음 |
| "11번 중 부딪힘 N번", "가장 깊이 겹친 여유", "그 순간 로봇 속도" | `of 11 runs N collided`, `clearance at the deepest overlap`, `robot speed at that moment` | b10 |  |
| "실제 옆 오차", "끝점에서 N m 빗나감", "추정 오차", "측정 한 번에 추정이 뛴 거리 최대" | `actual cross-track error`, `missed the end point by N m`, `estimate error`, `largest jump of the estimate in one measurement` | b11 lab24a |  |
| "'막혔다'", "기준점", "기준 시각" | `'Stuck'`, `baseline`, `baseline time` | b12 lab24b make_figures | lab24b는 줄 가운데라 `'stuck'` |
| 그림 파일 이름 | `sideways.png` 등 13개 | 그림을 저장하는 10개 파일과 make_figures | 원래 영어라 그대로 |

### 뜻이 다른 것 (14장)

| 한국어 | 14장 영어 | 다른 장 | 까닭 |
|---|---|---|---|
| 달리기, 몰기 | `drive` (b03 lab21c의 `달리기`, nav_lab의 `몰기`), `run` (b10의 `달리기`) | 8장 `drive`, 12장 `run_point` | b03과 lab21c는 바퀴 명령 목록대로 모델을 굴리고, nav_lab은 MuJoCo에서 명령을 유지해 몰고, b10은 한 판을 끝까지 달립니다. `drive` 둘은 서로 다른 파일에 있습니다 |
| 거리 | `ranges` (drive_scene), `dist` (map_tools), `distance` (b04 lab22a b14) | 3장 `distance`, 11장 `ranges`, `dist`, `distance` | 레이마다 잰 거리 배열, 칸마다 장애물까지 거리 배열, 목표까지 거리와 달린 거리 한 값입니다. 11장과 같은 세 이름을 같은 구분으로 씁니다 |
| 번호 | `idx` (경로 점의 번호), `number` (make_figures) | 3장 `index`, 5장, 6장 `number`, 11장 `idx` | make_figures의 `번호`는 바퀴 쌍의 번호입니다 |
| 무게 | `weight` (b08 lab23b), `WEIGHTS` (dynamic_window lab25a) | 4장, 11장 `weight` | 반복 변수인 비용 무게 한 값과, 점수의 세 무게를 담은 모듈 사전입니다 |
| 궤적 | `trajectory` (로봇이 지나간 포즈들), `trajectories` (dynamic_window) | 6장, 7장 `trajectory` | `dwa` 안에서는 후보마다 굴린 궤적 전체라 복수입니다. 사전의 키도 `"trajectories"`입니다. 목적지 하나의 기록에서는 `"trajectory"`입니다 |
| 시각, 지나는_시각 | `t` (checker_tools b12 b15 lab24b lab25b make_figures), `pass_time` (b10) | 4장, 12장 `times`, 5장 `t`, 6장 `stamp` | b10의 반복 변수 `시각`은 사람이 길 한가운데를 지나는 시각이고 인자 `지나는_시각`에 그대로 넘깁니다 |
| 반지름 | `radius` (motion_tools b01 lab21a, lab24b의 반복 변수), `required_movement_radius` (checker_tools, lab24b의 키워드) | 3장, 6장 `radius` | 회전 반지름과, 진척 감시가 움직였다고 치는 반지름입니다 |
| 결과, 결과들 | `results` (b04의 `결과`, b10의 `결과들`), `result` (b09 b10 lab23c nav_lab의 `결과`) | 4~6장, 8장 `result`, 9장 `results` | b04의 `결과`는 목표마다의 글 목록이고, 나머지 `결과`는 `dwa`가 돌려준 사전 하나입니다 |
| 각, 각도들 | `angle` (motion_tools wheel_robot의 인자), `angles` (b09 b10 lab23c의 `각`, drive_scene의 `각도들`) | 3장, 8장, 11장 `angle`, 8장 `angles` | 감쌀 각 하나와, 둘레를 도는 각의 배열입니다 |
| 길이 | `length` (b04 b08 lab22a lab23b), `lengths` (nav_lab) | 6장 `length`, `lengths`, 11장 `lengths` | 경로 길이 한 값과 레이마다의 길이 배열입니다 |
| 표지들 | `LANDMARKS` (b11), `landmarks` (lab24a) | 8장 `LANDMARKS` | 모듈의 고정값과 `make_localizer`의 인자입니다 |
| 주기 | `PERIOD` (dynamic_window), `period` (tracking_tools) | 4장, 7장 `PERIOD`, 12장 `period`, `PERIOD`, 3장, 8장 `DT` | 모듈의 고정값과 `follow_path`의 인자입니다. 12장과 같은 가름입니다 |
| 칸 | `ax` (그래프 칸), `cell` (map_tools) | 3장, 7장, 8장, 12장 `ax`, 5장 `tick` | map_tools의 `칸`은 격자 칸의 번호 (i, j)입니다 |
| 길, 경로 | `path` (둘 다) | 6장 `길` → `path` | map_tools의 `길`은 A*가 되짚어 만든 칸 목록이고, `경로`는 방 좌표의 점들입니다. 원본의 두 이름이 영어로는 한 이름입니다(서로 다른 함수 안) |
| 여유 | `clearance` | 9장 `MARGIN` | 장애물까지 남은 거리입니다. 9장의 `여유`는 넓게 찍는 배율입니다 |
| 감쇠 | `cost_scaling_factor` | 4장 `damped` | 부풀림 비용이 거리에 따라 줄어드는 빠르기입니다. Nav2의 매개변수 이름을 썼습니다 |
| 간격 | `spacing` | 3장, 7장 `dt`, 4장 `timestep`, 11장 `steps` | 다시 찍는 경로 점 사이의 거리입니다 |
| 지금, 지금_v, 지금_ω | `current`, `current_v`, `current_omega` | 5장, 6장, 7장, 11장 `now` | A*가 지금 펼치는 칸과 지금의 속도입니다. 다른 장의 `지금`은 시각입니다 |
| 다음, 이웃 | `neighbor`, `neighbors` | 3장 `next_position` | A*에서 `이웃`은 여덟 방향의 칸 걸음 목록이고 `다음`은 그 가운데 한 칸입니다 |
| 최소 | `closest` | 7장 `lo` | b10에서 가장 가까웠던 순간의 (여유, 속도) 쌍입니다 |
| 최선 | `best` | 5장 `BEST_EFFORT` | 점수가 가장 높은 후보의 번호입니다 |
| 다시, 다시_찍기 | `reset_baseline`, `resample_path` | 5장 `again`, 9장 `reprojected` | 진척 감시의 기준점을 다시 잡는 메서드와, 경로를 같은 간격으로 다시 찍는 함수입니다 |
| 가까운 | `nearby` | 9장 `near` | 로봇에서 3 m 안의 장애물 점들입니다(점의 배열) |
| 맞음 | `hit` | 11장 `hit_rate` | 레이가 맞았는지의 참/거짓 배열입니다 |
| 기둥 | `pillar` | 6장 `PILLAR`, 8장 `posts` | 기둥 둘레에 찍은 40점입니다 |
| 사건 | `event` | 4장, 5장 `events` | 반복 변수라 사건 하나입니다. 목록은 사전의 키 `"events"`입니다 |
| 점수 | `scores` | 9장, 10장 `score` | 후보 전체의 점수 배열입니다 |
| 조각 | `segments` | 12장 `chunk` | 꺾은선 조각마다의 길이입니다 |
| 목표, 목표들 | `goal`, `goals` | 5장, 7장 `goal`, 3장, 6장, 8장, 12장 `target` | 내비게이션의 목표(goal)입니다. `목표점`도 `goal_point`입니다 |
| 색들 | `colors` | 6장 `bar_colors` | make_figures의 색 목록입니다 |
| 몸_반지름 | `BODY_RADIUS` (dynamic_window 0.2, nav_lab 0.18) |  | 원본처럼 두 모듈에 같은 이름이 따로 있고, 두 모듈을 함께 불러 이 이름을 쓰는 파일은 없습니다(b10은 dynamic_window의 값) |

### `dwa` 그림 풀이가 쓰는 이름 (14장)

`dwa` 그림 풀이(`../../dwa`)는 수업 판의 `동적창.py`, `이동도구.py`, `추종도구.py`, `b09_dwa_fan.py`, `b10_dwa_vs_pp.py`, `lab23c_dwa_pillar.py`를 돌리고 그 줄을 인용합니다. 그 파일들의 이름은 위 표에 모두 있습니다. 인용한 줄과 영문판 줄의 대응, 그 쪽이 쓰는 이름만 모은 표는 `14-navigation/README.md`의 "DWA 그림 풀이가 쓰는 이름" 절에 있습니다.

### 용어 기준과 견준 것 (14장)

- `바퀴_간격` → `WHEEL_BASE`: 용어 기준(`../../hbkb/terms.md`)의 낱말은 wheel separation(바퀴 사이 거리)입니다. 8장 `wheel_scene`이 같은 한국어 이름을 `WHEEL_BASE`로 옮겼고 14장 원본의 주석도 8장 로봇과 같은 크기라고 적어서, 같은 이름을 다시 썼습니다. 용어 기준에 맞추려면 8장과 14장을 함께 `WHEEL_SEPARATION`으로 바꾸면 됩니다(`08-kalman/wheel_scene.py`, `14-navigation/motion_tools.py`, `drive_scene.py`).
- 부풀림: 14장의 원고와 코드는 부풀림(부풀림 층, `부풀림_반지름`)이라고 쓰고, 용어 기준의 한국어는 부풀리기(inflation)입니다. 영어 이름은 같은 inflation입니다.
- lidar는 용어 기준대로 소문자로 썼습니다(주석과 독스트링). 상수 이름 `LIDAR_HEIGHT`, `LIDAR_MAX_RANGE`는 대문자 상수의 꼴입니다.
- 순수 추종(pure pursuit), 스탠리(Stanley), 동적 창 방식(DWA), 진척 감시(progress checker), 도착 판정(goal checker)은 용어 기준에 없는 낱말이라 Nav2와 논문의 이름을 썼습니다.

## 15장 (15-manipulation)

2026-12-23에 더했습니다. 15.2절 「잡기의 물리: 마찰 원뿔」의 예제(수업 판, 로봇 과정 저장소 `src/15-manipulation`의 커밋 `84266b6`, `lab2.py`는 `cf7741d`)의 파이썬 6개를 옮길 때 쓴 이름입니다. 15장의 나머지 파일은 아직 옮기지 않았습니다. 파일 이름 대응표는 `15-manipulation/README.md`에 있습니다.

- 위 장들과 같은 한국어 이름은 같은 영어 이름으로 옮겼습니다(`모델`, `데이터` → `model`, `data`, `그림` → `fig`, `칸` → `ax`, `색` → `color`, `이름` → `name`, `설정` → `settings`, `초` → `seconds`, `질량` → `mass`, `마찰` → `friction`, `가속도` → `accel`, `힘`, `합` → `force`, `total`, `위치` → `position`, `높이` → `height`).
- 용어는 용어 기준(`../../hbkb/terms.md`)과 MuJoCo 문서의 낱말을 따랐습니다(gripper, finger, pad, grip force, slip, normal, tangential, friction cone). MJCF 안의 이름(`finger_l`, `pad_l`, `box`, `tcp`, `grip`, `lift` 등)은 원본에서도 영어라 그대로입니다.
- 원래 영어인 이름(`g`, `i`, `c`, `s`, `d`, `TCP`)은 그대로입니다.

이 대응은 원본과 영문판을 토큰으로 나누어 같은 자리의 이름을 짝지어 뽑았습니다(이름 448개가 하나씩 맞물림).

### 모듈 (15장)

| 한국어 | 영어 | 쓰인 곳 | 비고 |
|---|---|---|---|
| 집게 | `gripper` | gripper_test_scene | 두 손가락 평행 집게의 MJCF 조각을 만드는 모듈 |
| 집게시험장면 | `gripper_test_scene` | b04 b05 lab2 | 집게가 위아래로만 움직이는 시험대 |

### 함수 (15장)

| 한국어 | 영어 | 쓰인 곳 | 비고 |
|---|---|---|---|
| 집게_몸체 | `gripper_body` | gripper gripper_test_scene | 손바닥과 두 손가락의 몸체 MJCF |
| 집게_부속 | `gripper_parts` | gripper gripper_test_scene | 등식, 힘줄, 액추에이터, 센서 MJCF |
| 시험대_xml | `bench_xml` | gripper_test_scene | 시험대 전체의 MJCF 글. `cone` 그림 풀이의 직접 들어 보기가 이 글을 틀로 씀 |
| 만들기 | `make_bench` | gripper_test_scene b04 b05 lab2 | 시험대의 `model`과 `data`를 만들고 집게를 활짝 엶. 앞 장의 `만들기` → `make`와 다른 이름 |
| 흘려보내기 | `run_for` | gripper_test_scene b04 b05 lab2 | 초만큼 `mj_step`을 되풀이 |
| 들기 | `lift` | gripper_test_scene b04 b05 lab2 | 3s² - 2s³으로 부드럽게 올리고 0.5초 기다림 |
| 한_걸음 | `one_step` | gripper_test_scene | `lift` 안의 함수. 걸음마다 올릴 높이를 정함 |
| 들어_보기 | `try_lift` | b04 lab2 | 쥐고 6.5cm 들어 미끄러진 거리(mm)를 돌려줌 |
| 최소_쥐는_힘 | `min_grip_force` | b03 | N = m(g + a) ÷ (μ × 손가락 수) |

### 상수 (15장)

| 한국어 | 영어 | 쓰인 곳 | 비고 |
|---|---|---|---|
| 손가락_최대 | `FINGER_TRAVEL` | gripper gripper_test_scene | 0.04 m. 손가락 하나가 벌어지는 거리 |
| 탁자_높이 | `TABLE_HEIGHT` | gripper_test_scene | 0.4 m |
| 상자_높이 | `BOX_HEIGHT` | gripper_test_scene | 0.05 m |
| 질량, 마찰, 최소 | `MASS`, `FRICTION`, `MIN_FORCE` | b04 lab2 (`FRICTION`은 b05에도) | 모듈 맨 위의 값. b03의 인자 `질량`, `마찰`은 `mass`, `friction` |

### 변수와 인자 (15장)

| 한국어 | 영어 | 쓰인 곳 | 비고 |
|---|---|---|---|
| 쥐는_힘 | `grip_force` | gripper b04 b05 lab2 | 손가락 하나가 누를 수 있는 가장 큰 힘(N). MJCF의 `forcerange` |
| 상자_질량, 상자_x, 상자_y | `box_mass`, `box_x`, `box_y` | gripper_test_scene b04 b05 lab2 | |
| 옵션 | `option` | gripper_test_scene b04 | MJCF `<option>`에 더하는 속성 글 |
| 묶기 | `coupled` | gripper_test_scene | 두 손가락을 등식으로 묶을지 |
| 들기_kp | `lift_kp` | gripper_test_scene | 올리는 액추에이터의 위치 이득 |
| 부속 | `parts` | gripper_test_scene | `gripper_parts()`의 글 |
| TCP_시작 | `tcp_start` | gripper_test_scene | 지역 변수라 소문자 |
| 손가락, 위치 | `finger`, `position` | gripper gripper_test_scene | |
| 매번 | `every_step` | gripper_test_scene | 걸음마다 부르는 함수 |
| 끝 | `t_end` | gripper_test_scene | 4장 b23의 끝 시각과 같은 이름 |
| 시작, 처음 | `start_time`, `start_height` | gripper_test_scene | `lift`가 시작하는 시각과 높이 |
| 처음 | `start_gap` | b04 lab2 | 들기 전 TCP와 상자의 높이 차. 같은 한국어 이름이 위 줄과 뜻이 달라 나누었음 |
| 손가락_수 | `n_fingers` | b03 | 마찰이 생기는 면의 수 |
| 기본, 타원 | `default`, `elliptic` | b04 | 두 설정에서 미끄러진 거리. 11장의 `타원` → `ellipse`(신뢰 타원)와 다른 뜻 |
| 패드 | `pad` | b05 | `"pad_l"`, `"pad_r"` |
| 수직, 접선 | `normal`, `tangential` | b05 | 수직력과 접선력(N) |

## 17장 (17-reinforcement-learning)

2026-12-23에 더했습니다. 17장 예제(수업 판, 로봇 과정 저장소 `src/17-reinforcement-learning`의 커밋 `cf7741d`)의 파이썬 31개, 곧 예제 24개와 도우미 모듈 7개를 옮길 때 쓴 이름입니다. 직접 실행의 답 9개(`lab11a`부터 `lab14c`까지)와 `개정` 폴더는 옮기지 않았습니다. 파일 이름 대응표는 `17-reinforcement-learning/README.md`에 있습니다.

- 위 장들과 같은 한국어 이름은 같은 영어 이름으로 옮겼습니다(`모델`, `데이터` → `model`, `data`, `그림`, `칸`, `칸들` → `fig`, `ax`, `axes`, `생성기` → `rng`, `씨앗` → `seed`, `걸음` → `step`, `걸음_수` → `n_steps`, `걸린_시간` → `elapsed`, `평균`, `표준편차` → `mean`, `std`, `기록` → `record`, `누적` → `cumulative`, `배율` → `scale`, `렌더러` → `renderer`).
- 강화 학습의 낱말은 Gymnasium과 PyTorch의 문서, PPO 논문이 쓰는 말을 따랐습니다(state, action, reward, terminated, truncated, policy, value, advantage, probability ratio, clip, epoch, minibatch). 수업은 환경이 내주는 값을 `상태`라고 부르므로 변수는 `state`로 두었습니다.
- 원래 영어인 이름(`GAE`, `REINFORCE`, `MPPI`, `G`, `Q`, `K`, `T`, `xml`, `t`, `r`, `p`)은 그대로입니다. 함수 `GAE`와 `REINFORCE`는 PEP 8의 소문자 규칙과 다르지만, 3장의 `DH`처럼 두었습니다.
- MJCF 안의 이름은 관절 `축` → `pivot`(12장과 같음), 카메라 `옆` → `side`입니다.
- 사전의 열쇠: `"상태"`, `"행동"`, `"로그확률"`, `"보상"`, `"다음_상태"`, `"끝남"`, `"경계"` → `"state"`, `"action"`, `"log_prob"`, `"reward"`, `"next_state"`, `"terminated"`, `"boundary"`. `"성공률"`, `"올라선_시각"`, `"오차_도"` → `"success_rate"`, `"upright_times"`, `"error_deg"`.

이 대응은 원본과 영문판을 토큰으로 나누어 같은 자리의 이름을 짝지어 뽑았습니다(이름 3,109개가 하나씩 맞물림).

### 모듈 (17장)

| 한국어 | 영어 | 쓰인 곳 | 비고 |
|---|---|---|---|
| 강화도구 | `rl_tools` | ppo_tools b05 b06 b12 b14 b24 | 정책 신경망과 할인된 보상 합 |
| PPO도구 | `ppo_tools` | swingup_test b14 b16 b20 b21 b22 b23 b25 b26 b27 b28 | 작은 PPO |
| MPPI도구 | `mppi_tools` | b27 | 16장의 MPPI |
| 진자장면 | `pendulum_scene` | pendulum_swingup_env mppi_tools b27 | 12장의 같은 이름과 장면이 다름. 걸음 0.01초, 토크 한계 2N·m |
| 진자흔들기환경 | `pendulum_swingup_env` | b18 b20 b21 b22 b23 b25 b26 b27 b28 | Gymnasium 환경 |
| 흔들기시험 | `swingup_test` | b21 b22 b23 b25 b27 b28 | 20판 시험 |
| 그림도구 | `frame_tools` | b04 b28 | 4장과 같은 파일 |

### 함수와 클래스 (17장)

| 한국어 | 영어 | 쓰인 곳 | 비고 |
|---|---|---|---|
| 가우스정책 | `GaussianPolicy` | b12 b24 ppo_tools rl_tools | 정책 신경망. `mean_net`이 평균, `log_std`가 표준편차의 로그 |
| 행위자비평가 | `ActorCritic` | b20 b27 b28 ppo_tools swingup_test | 정책과 가치망을 한 모델에. `policy`, `value_net`, `value()` |
| 진자흔들기환경 | `PendulumSwingUpEnv` | b18 b20 b21 b22 b23 b25 b26 b27 b28 pendulum_swingup_env | 16장의 진자를 감싼 Gymnasium 환경 |
| 할인_반환값 | `discounted_returns` | b05 b06 b12 b14 rl_tools | 뒤에서부터 더한 할인된 보상 합 |
| 모으기 | `collect` | b20 ppo_tools | 정책으로 걸음을 모음 |
| 고치기 | `update` | ppo_tools | 모은 자료로 여러 번 고침 |
| 장면 | `make_scene` | pendulum_scene pendulum_swingup_env | 진자의 `model`과 `data`를 만듦 |
| 세운_자세_오차 | `upright_error` | mppi_tools pendulum_scene pendulum_swingup_env | 거꾸로 선 자세에서 벗어난 각도(rad) |
| _관측 | `_observation` | pendulum_swingup_env | 환경이 내주는 관측 셋 |
| MPPI_비용_보상 | `mppi_cost_reward` | pendulum_swingup_env | 16장 비용에 음수를 붙인 보상 |
| 가치_어림 | `estimate_value` | b06 |  |
| 기울기_어림 | `estimate_gradient` | b11 |  |
| 높이_보상 | `height_reward` | b22 |  |
| 높이_빠르기_보상 | `height_speed_reward` | b22 |  |
| 각도_그대로 | `raw_angle` | b23 | 관측을 각도 하나와 각속도로 바꿈 |
| 만들기 | `make_env` | b23 | 관측 방식에 맞는 환경을 만듦. 15장의 `make_bench`와 다른 이름 |
| 시험 | `evaluate` | b21 b23 b25 b27 swingup_test | 20판을 돌려 성공률을 잼 |
| 고르기 | `choose` | b27 mppi_tools | MPPI가 토크 하나를 고름 |
| 비용 | `cost` | mppi_tools | MPPI의 메서드 |
| PPO_정책 | `ppo_policy` | b27 |  |
| MPPI_정책 | `mppi_policy` | b27 |  |
| 한_판 | `run_episode` | b12 rl_tools | 에피소드 하나를 끝까지 |
| 평균_행동 | `mean_action` | b21 b22 b23 b25 b27 b28 swingup_test | 시험할 때 쓰는 정책 |
| 해_보기 | `try_out` | b03 |  |
| 한_걸음 | `one_step` | b07 | 격자 방의 환경. 15장과 같은 이름 |
| 프레임격자 | `frame_grid` | b04 b28 frame_tools | 4장과 같음 |
| 학습 | `train` | b16 b21 b22 b23 b25 b26 ppo_tools | PPO의 학습 고리 |

### 상수 (17장)

| 한국어 | 영어 | 쓰인 곳 | 비고 |
|---|---|---|---|
| 토크_한계 | `TORQUE_LIMIT` | b27 mppi_tools pendulum_scene pendulum_swingup_env | 2.0 N·m. 12장 `vertical_arm`과 같은 이름 |

### 변수와 인자 (17장)

| 한국어 | 영어 | 쓰인 곳 | 비고 |
|---|---|---|---|
| 가중치 | `weights` | mppi_tools |  |
| 가치 | `value` | b14 b20 ppo_tools |  |
| 가치_손실 | `value_loss` | b20 ppo_tools |  |
| 가치_크기 | `value_norm` | b20 |  |
| 가치망 | `value_net` | b20 ppo_tools |  |
| 각도 | `angle` | b22 mppi_tools pendulum_scene pendulum_swingup_env |  |
| 각도들 | `angles` | b22 |  |
| 각속도 | `angular_velocity` | b22 mppi_tools pendulum_swingup_env |  |
| 감마 | `gamma` | b05 b06 b07 b12 b14 ppo_tools rl_tools |  |
| 값 | `value` | b12 ppo_tools |  |
| 걸린_시간 | `elapsed` | b26 b27 |  |
| 걸음 | `step_count` (b27 pendulum_swingup_env), `step` (b02 b03 b04 b12 b16 b18 b28) | b02 b03 b04 b12 b16 b18 b27 b28 pendulum_swingup_env | 환경의 속성은 `step()` 메서드와 겹쳐서 `step_count` |
| 걸음_수 | `n_steps` | b27 mppi_tools ppo_tools |  |
| 결과 | `result` | b21 b23 b25 b27 |  |
| 경계 | `boundary` | b14 ppo_tools | 판이 끝났거나 끊긴 걸음 |
| 경로 | `path_length` | b07 | 학습한 표대로 간 걸음 수. 앞 장의 `path`와 뜻이 다름 |
| 계획 | `plan` | b27 mppi_tools |  |
| 곡선 | `curve` | b12 b16 b21 b25 b26 ppo_tools |  |
| 공간 | `space` | b23 |  |
| 관측_방식 | `kind` | b23 |  |
| 그대로 | `unclipped` | b15 | 클리핑하지 않은 목적 |
| 그림 | `fig` | b12 b15 b16 b21 b22 b25 frame_tools |  |
| 기록 | `record` | ppo_tools | 앞 장과 같음 |
| 기준선 | `baseline` | b11 b12 |  |
| 길이들 | `lengths` | b12 b16 |  |
| 끝난_보상합 | `finished_reward_sums` | ppo_tools |  |
| 끝남 | `terminated` | b01 b02 b03 b04 b06 b07 b16 b18 ppo_tools rl_tools | Gymnasium의 이름 |
| 나중_크게 | `large_later` | b05 |  |
| 너비 | `width` | frame_tools |  |
| 높이 | `height` | frame_tools |  |
| 누적 | `cumulative` | ppo_tools rl_tools | 뒤에서부터 쌓는 값 하나 |
| 다음_가치 | `next_value` | b14 ppo_tools |  |
| 다음_상태 | `next_state` | b01 ppo_tools rl_tools |  |
| 다음_칸 | `next_cell` | b07 |  |
| 더하기 | `offset` | b11 |  |
| 데이터 | `data` | b22 b27 b28 pendulum_swingup_env |  |
| 델타 | `delta` | ppo_tools |  |
| 람다 | `lam` | ppo_tools | `lambda`는 파이썬의 예약어 |
| 렌더러 | `renderer` | pendulum_swingup_env |  |
| 로그_표준편차 | `log_std` | rl_tools |  |
| 로그확률_기울기 | `log_prob_gradient` | b11 |  |
| 마지막 | `last` | b12 |  |
| 모델 | `model` | b16 b20 b21 b22 b23 b25 b26 b27 b28 mppi_tools pendulum_scene pendulum_swingup_env ppo_tools swingup_test |  |
| 모델들 | `models` | b16 |  |
| 모으는_걸음 | `rollout_steps` | ppo_tools |  |
| 목적 | `objective` | b15 |  |
| 목표 | `target` | b07 |  |
| 목표_가치 | `target_value` | b20 ppo_tools |  |
| 묶은 | `clipped` | b15 | 클리핑한 목적 |
| 묶은_비율 | `clipped_ratio` | ppo_tools |  |
| 미니배치 | `minibatch_size` | ppo_tools |  |
| 반복 | `epochs` | ppo_tools | 같은 자료를 몇 번 훑는지. 앞 장의 `iteration`과 뜻이 다름 |
| 반환값 | `returns` | rl_tools |  |
| 반환값들 | `returns` | b06 b12 |  |
| 방 | `room` | b07 |  |
| 배율 | `scale` | b20 b21 |  |
| 번호 | `idx` | ppo_tools | 미니배치에 든 줄 번호 |
| 보낼_행동 | `sent_action` | ppo_tools | 범위 안으로 자른 행동 |
| 보상 | `reward` | b01 b02 b03 b06 b07 b10 b14 b18 b22 pendulum_swingup_env ppo_tools rl_tools |  |
| 보상_더하기 | `reward_offset` | b11 |  |
| 보상_함수 | `reward_fn` | b22 pendulum_swingup_env |  |
| 보상들 | `rewards` | b06 b10 b11 b12 b22 rl_tools |  |
| 보상합 | `reward_sum` | b02 b18 ppo_tools | 할인하지 않은 합 |
| 분포 | `distribution` | b10 b12 b20 b24 ppo_tools rl_tools |  |
| 비용들 | `costs` | mppi_tools |  |
| 비율 | `ratio` | b15 ppo_tools |  |
| 상상들 | `imagined` | mppi_tools | 예측에만 쓰는 `MjData`들 |
| 상태 | `state` | b01 b02 b03 b04 b06 b12 b16 b18 b22 b23 b27 b28 ppo_tools rl_tools swingup_test |  |
| 상태_수 | `state_dim` | ppo_tools rl_tools | 관측이 몇 개인지 |
| 상태_종류 | `state_kind` | mppi_tools |  |
| 상태들 | `states` | b12 mppi_tools rl_tools |  |
| 색 | `color` | b12 |  |
| 생성기 | `rng` | b07 b11 mppi_tools |  |
| 성공 | `successes` | swingup_test |  |
| 성공률들 | `success_rates` | b25 |  |
| 손실 | `loss` | b10 b12 |  |
| 손으로_짠 | `by_hand` | b06 |  |
| 스레드 | `n_threads` | mppi_tools |  |
| 시각 | `times` | b27 |  |
| 시간 | `duration` | b08 |  |
| 시작 | `start` | b07 b26 b27 |  |
| 씨앗 | `seed` | b12 b16 b21 b22 b23 b25 b26 mppi_tools ppo_tools rl_tools |  |
| 아무렇게나 | `at_random` | b06 |  |
| 어림들 | `estimates` | b11 |  |
| 열 | `cols` (b04 b28 frame_tools), `col` (b07) | b04 b07 b28 frame_tools | `frame_grid`의 인자는 `cols`, 격자 방에서는 `col` |
| 열_수 | `n_cols` | b07 |  |
| 오차들 | `errors` | swingup_test |  |
| 온도 | `temperature` | mppi_tools |  |
| 올라선_시각 | `upright_times` | swingup_test | 처음 10° 안에 든 시각들 |
| 움직임 | `moves` | b07 |  |
| 은닉 | `hidden` | ppo_tools rl_tools |  |
| 이득 | `gains` | b03 |  |
| 이름 | `name` | b06 b08 b11 b18 b22 b24 b27 ppo_tools |  |
| 이점 | `advantage` | b15 b20 ppo_tools |  |
| 입력들 | `inputs` | mppi_tools |  |
| 자료 | `batch` | b20 ppo_tools | 모은 2048걸음 한 벌. 앞 장의 `raw`와 뜻이 다름 |
| 잘린_비율 | `clipped_share` | b24 | 한계에서 잘린 행동의 비율 |
| 잘림 | `truncated` | b01 b02 b03 b04 b06 b16 b18 b22 pendulum_swingup_env ppo_tools rl_tools swingup_test | Gymnasium의 이름 |
| 잡음 | `noise` | mppi_tools |  |
| 정보 | `info` | b01 b18 b22 swingup_test |  |
| 정책 | `policy` | b06 b12 b16 b20 b22 b24 b27 b28 ppo_tools rl_tools swingup_test |  |
| 정책_손실 | `policy_loss` | b20 ppo_tools |  |
| 정책_크기 | `policy_norm` | b20 |  |
| 제목 | `title` | frame_tools |  |
| 제목들 | `titles` | b04 b28 frame_tools |  |
| 제어기 | `controller` | b27 |  |
| 지금 | `current` | mppi_tools |  |
| 지금_작게 | `small_now` | b05 |  |
| 지수 | `exponent` | b08 |  |
| 진짜 | `real` | mppi_tools | 실제로 움직이는 `MjData` |
| 찍을_걸음 | `shown_steps` | b28 |  |
| 차원 | `dim` | b08 |  |
| 처음_500 | `first_500` | b16 |  |
| 첫_입력 | `first_input` | mppi_tools |  |
| 총_걸음 | `total_steps` | b12 b16 b21 b22 b23 b25 b26 ppo_tools |  |
| 최근 | `recent` | ppo_tools |  |
| 최대_걸음 | `max_steps` | pendulum_swingup_env | 앞 장의 `max_step`과 달리 걸음의 개수 |
| 최적화기 | `optimizer` | b10 b12 ppo_tools |  |
| 충전기 | `charger` | b07 |  |
| 칸 | `ax` (b12 b15 b16 b21 b22 b25 frame_tools), `cell` (b07) | b07 b12 b15 b16 b21 b22 b25 frame_tools | 그림의 칸은 `ax`, 격자 방의 칸은 `cell` |
| 칸들 | `axes` | b15 frame_tools |  |
| 클립 | `clip` | b15 ppo_tools |  |
| 탐험_비율 | `epsilon` | b07 | 입실론 |
| 토크 | `torque` | b22 b27 pendulum_swingup_env |  |
| 틀린_방향 | `wrong_way` | b11 |  |
| 파일 | `filename` | frame_tools |  |
| 판 | `episode` | b02 b04 b06 b07 b16 swingup_test |  |
| 판_수 | `n_episodes` | b06 b27 swingup_test |  |
| 평균 | `mean` | b06 b10 b11 |  |
| 평균망 | `mean_net` | b16 rl_tools swingup_test |  |
| 표준편차 | `std` | b06 b11 |  |
| 프레임 | `frame` | frame_tools |  |
| 프레임들 | `frames` | b04 b28 frame_tools |  |
| 학습률 | `learning_rate` | b07 ppo_tools |  |
| 학습한_정책 | `trained_policy` | b27 |  |
| 한_줄 | `row` | ppo_tools |  |
| 한계 | `limit` | b24 |  |
| 행 | `rows` (frame_tools), `row` (b07) | b07 frame_tools |  |
| 행_수 | `n_rows` | b07 |  |
| 행동 | `action` | b02 b03 b07 b10 b12 b16 b27 pendulum_swingup_env ppo_tools rl_tools |  |
| 행동_고르기 | `choose_action` | b18 |  |
| 행동_수 | `action_dim` | ppo_tools rl_tools | 행동이 몇 개인지 |
| 행동들 | `actions` | b10 b11 b12 b24 rl_tools |  |
| 화살표 | `arrows` | b07 |  |
| 환경 | `env` | b01 b02 b03 b04 b06 b12 b16 b18 b20 b21 b22 b23 b25 b26 b27 b28 ppo_tools rl_tools swingup_test |  |
| 회 | `iteration` | b10 |  |
| 회차 | `iteration` | ppo_tools | 모으기와 고치기 한 벌 |
| 후보_수 | `n_candidates` | b27 mppi_tools |  |
| 후보들 | `candidates` | mppi_tools |  |
| 흔들기 | `noise_std` | mppi_tools | MPPI 잡음의 표준편차 |

## SLAM 12교시 수업자료 (slam12)

2026-12-15에 더했습니다. 2026-12-11 보충 수업의 폴더 `src/SLAM12_수업자료`(로봇 과정 저장소에 커밋되지 않은 폴더)를 옮길 때 쓴 이름입니다. 새로 옮긴 것은 교시별 직접 실행 `c01`~`c11`의 파이썬 11개와 12교시 `ros/`의 파일 6개(파이썬 3개, 셸 스크립트, YAML, Dockerfile)입니다. 책 예제 `b*.py` 20개와 도우미 모듈 10개는 `11-slam/`과 `08-kalman/`의 영문판과 같은 파일이라 이름이 위 8장, 11장 절에 있습니다. 파일 이름 대응표는 `slam12/README.md`에 있습니다.

새 파이썬 14개에 나오는, ASCII 밖 글자가 든 이름은 200개입니다(한글이 든 이름 199개와 `θ`). 129개는 위 장들의 대응표에 같은 뜻으로 있어서 그 영어 이름을 그대로 썼습니다(`주행_기록` → `drive_log`, `포즈_쌓기` → `chain_poses`, `정합_포즈들` → `icp_poses`, `이웃_간선들` → `odom_edges`, `생성기` → `rng`, `버퍼` → `buffer`, `보고` → `report`, `출력` → `OUT_DIR`, `θ` → `theta` 등). 아래 표에는 새 이름 51개와, 뜻이 달라서 위 장들과 다르게 옮긴 이름 20개가 있습니다. 대응은 코드에서 뽑았습니다. 원본과 영문판의 토큰을 자리표로 바꾸면 두 파일의 모양이 같으므로, 같은 자리에 나온 원본 이름과 영어 이름이 짝입니다.

쓰인 곳의 `c01`~`c11`은 `slam12/build-src/vol3/v3c11/`의 `c01_wall_offset.py`~`c11_loop_radius.py`이고, `make_drive_log`, `replay_node`, `compare_maps`, `run_mapping`, `slam_params`는 그 아래 `ros/`의 파일입니다.

### 파일 (slam12)

| 한국어 | 영어 | 쓰인 곳 | 비고 |
|---|---|---|---|
| 주행기록_만들기.py | `make_drive_log.py` | ros/ | 호스트에서 주행 기록을 만듭니다 |
| 재생노드.py | `replay_node.py` | ros/ run_mapping | 컨테이너 안에서 도는 ROS 2 노드 |
| 지도그리기.sh | `run_mapping.sh` | ros/ | slam_toolbox, 재생 노드, 지도 저장을 차례로 돌립니다 |
| 지도비교.py | `compare_maps.py` | ros/ | |
| 슬램설정.yaml | `slam_params.yaml` | ros/ run_mapping | slam_toolbox의 파라미터 파일. 실행 인자 `slam_params_file`과 맞춘 이름 |
| 주행기록.npz | `drive_log.npz` | make_drive_log replay_node compare_maps run_mapping | `ros/out/`에 쓰는 파일 |
| 방지도.pgm, 방지도.yaml | `room_map.pgm`, `room_map.yaml` | run_mapping compare_maps | `map_saver_cli`가 쓰는 지도 |
| 슬램로그.txt | `slam_log.txt` | run_mapping | `ros2 launch`의 출력 |
| 저장로그.txt | `map_saver_log.txt` | run_mapping | `map_saver_cli`의 출력 |
| 지도비교.png | `map_comparison.png` | compare_maps | |

### 클래스와 함수 (slam12)

| 한국어 | 영어 | 쓰인 곳 | 비고 |
|---|---|---|---|
| 재생 | `ReplayNode` | replay_node | `rclpy`의 `Node`를 물려받은 클래스. 노드 이름 `"replay"`는 원래 영어 |
| 시각_메시지 | `time_msg` | replay_node | 초를 시각 메시지로 |
| 회전_쿼터니언 | `yaw_to_quaternion` | replay_node | z축 회전 각을 (x, y, z, w) 쿼터니언으로 |
| 한_번 | `tick` | replay_node | 0.1초 타이머가 부르는 메서드 |
| 레이저_고정 | `publish_laser_tf` | replay_node | 정적 변환(static transform) base_link → laser를 한 번 보냅니다 |
| 내보내기 | `publish_record` | replay_node | 기록 한 줄의 변환, `/odom`, `/scan`을 보냅니다 |
| 기록_만들기 | `make_log` | make_drive_log | |
| pgm_읽기 | `read_pgm` | compare_maps | |
| 오차_재기 | `measure_errors` | c04 | 84걸음 위치 오차, 방향 오차, 가장 큰 위치 오차 |
| 곱하기 | `multiply_gaussians` | c05 | 두 정규분포를 곱한 분포의 평균과 표준편차 |
| 위치_오차 (함수) | `position_errors` | c11 | 포즈마다의 위치 오차 배열. 변수 `위치_오차`는 아래 "뜻이 다른 것" |

### 상수 (slam12)

| 한국어 | 영어 | 쓰인 곳 | 비고 |
|---|---|---|---|
| 토막 | `SUBSTEPS` | make_drive_log | 한 걸음을 나누는 토막 수 5 |
| 더_가는_걸음 | `EXTRA_STEPS` | make_drive_log | 한 바퀴 뒤에 더 가는 24걸음 |
| 시작_시각 | `START_TIME` | make_drive_log | 1.0초 |

`주기`는 8장처럼 `DT`입니다(0.1초).

### 변수와 인자 (slam12)

| 한국어 | 영어 | 쓰인 곳 | 비고 |
|---|---|---|---|
| 참_벽, 그린_벽 | `true_wall`, `drawn_wall` | c01 | 참 벽의 점과 틀린 방향으로 그린 벽의 점 |
| 어긋남 | `offsets` | c01 | 거리 세 가지의 어긋난 거리 목록 |
| 찾은_x | `estimated_x` | c01 | 지도와 잰 거리로 거꾸로 찾은 x |
| 치우침 | `bias` | c04 | 반복 변수. 모듈의 값 `바퀴_치우침`은 11장처럼 `WHEEL_BIAS` |
| 원래_잡음 | `saved_noise` | c04 | 값을 바꿔 끼우기 전에 받아 둔 `WHEEL_NOISE` |
| 틀린_수 | `n_wrong` | c07 | 짝이 틀린 점의 수 |
| 위치_0, 각_0 | `pos_zero`, `ang_zero` | c08 | 처음 추측 없이 맞춘 오차 |
| 위치_바, 각_바 | `pos_wheel`, `ang_wheel` | c08 | 바퀴 추측으로 맞춘 오차 |
| 바퀴_추측 | `wheel_guess` | c08 | 바퀴 증분을 이어 만든 처음 추측 |
| 레이 | `n_rays` | c08 | 반복 변수. 키워드 인자 `레이_개수`의 영어 이름과 같음 |
| 쌍 | `pairs` | c11 | 루프 간선의 번호 쌍을 이은 글 |
| 참_포즈, 바퀴_포즈 | `true_pose`, `wheel_pose` | make_drive_log | 한 순간의 포즈. 같은 이름의 사전 키는 아래 "뜻이 다른 것" |
| 참들, 바퀴들, 거리들 | `true_poses`, `wheel_poses`, `ranges` | make_drive_log | 토막마다 모은 목록 |
| 한_거리, 한_회전 | `sub_dist`, `sub_turn` | make_drive_log | 한 토막의 거리와 회전 |
| 참_끝 | `true_end` | make_drive_log | 출발 자리 기준의 마지막 참 포즈 |
| 이상_보정 | `ideal_map_odom` | make_drive_log | 이상적인 map → odom. npz의 키와 같은 이름 |
| 바퀴_끝_오차 | `wheel_end_err` | make_drive_log | |
| 고정_tf | `static_tf` | replay_node | `StaticTransformBroadcaster`. 속성 `tf`는 원래 영어 |
| 듣기 | `listener` | replay_node | `TransformListener`. 6장의 `듣개` → `listener`와 같은 이름 |
| 오돔 | `odom_pub` (속성), `odom` (메시지) | replay_node | `/odom` 발행자와 `Odometry` 메시지 |
| 이상 | `ideal` | replay_node | 기록에 든 이상적인 map → odom |
| 그 | `fig` | compare_maps | 그래프 전체. 다른 장의 `그림` → `fig`와 같은 뜻 |
| 자료 | `raw` | compare_maps | pgm 파일의 바이트 |
| 찬_j, 찬_i | `occ_j`, `occ_i` | compare_maps | 찬칸의 행 번호와 열 번호 |
| 찬칸_방 | `occupied_room` | compare_maps | 찬칸을 방 좌표로 옮긴 점 |
| 참_지도, 바퀴_지도, 슬램_지도 | `true_map`, `wheel_map`, `slam_map` | compare_maps | 찬칸이 참인 배열 |
| 바퀴_확률 | `wheel_grid` | compare_maps | `build_map`이 돌려준 `OccupancyGrid`. 11장의 `지도` → `grid`를 따름 |
| 참_벽까지 | `true_dist_to_wall` | compare_maps | 11장의 `벽까지` → `dist_to_wall`에 `true_`를 붙임 |
| 덮음, 정확 | `coverage`, `precision` | compare_maps | 참 벽을 10cm 안에 그린 비율과, 그린 찬칸이 참 벽 10cm 안에 있는 비율 |

### 뜻이 다른 것 (slam12)

| 한국어 | slam12 영어 | 다른 장 | 까닭 |
|---|---|---|---|
| 각 | `yaw` (replay_node), `angle` (c01 c07) | 3장, 8장, 11장 `angle` | replay_node의 `각`은 z축 회전 한 값이고, ROS 2 코드는 이 값을 yaw라고 부릅니다 |
| 가로, 세로 | `width`, `height` (compare_maps) | 6장 `horizontal`, `vertical`, 9장 `across`, `down` | pgm 그림의 가로와 세로 화소 수입니다 |
| 간격 | `spacing` (c02) | 3장, 7장 `dt`, 11장 `steps` | 이웃한 레이 사이의 각입니다 |
| 끝 | `done` (replay_node) | 4장 `end`, `t_end`, 5장 `end_time`, 6장 `final` | 기록을 다 틀었는지 알리는 참거짓 값입니다 |
| 머리 | `parts` (compare_maps) | 7장 `HEADER`, `head` | pgm 파일을 줄바꿈에서 넷으로 나눈 것입니다. 머리 세 줄과 화소가 함께 들어 있습니다 |
| 방향_도 | `heading_std_deg` (c06) | 8장 `heading_err_deg` | 방향의 표준편차(도)를 바꿔 보는 반복 변수입니다 |
| 빈칸_증거 | `free_evidence` (c09) | 11장 `FREE_EVIDENCE` | 값을 바꿔 보는 반복 변수입니다. 모듈의 고정값 `FREE_EVIDENCE`와 구별했습니다 |
| 스캔 | `scan` (c02, replay_node의 메시지), `scan_pub` (replay_node의 속성) | 11장 `scan` | 속성은 `/scan` 발행자입니다 |
| 시계 | `clock_pub` (replay_node) | 7장 `clock` | `/clock` 발행자입니다 |
| 시그마 | `sigma` (c10) | 8장 `sigma_points` | 측정의 표준편차 한 값입니다. 8장은 시그마 점들입니다 |
| 위치_오차 | `pos_err` (c04의 배열), `position_errors` (c11의 함수) | 9장 `position_error`, 11장 `pos_err` | 배열은 11장을 따랐고, 함수는 배열을 돌려주어 복수로 썼습니다 |
| 자리 | `position` (c02) | 3장 `decimals`, 7장 `pos` | 라이다를 놓는 (x, y)입니다 |
| 재생 | `ReplayNode` (replay_node) | 실험실 키트 `mountReplay` | 노드 클래스입니다 |
| 지도 | `occ_map` (compare_maps) | 11장 `grid` | 찬칸이 참인 배열입니다. 같은 파일이 내장 함수 `map`을 써서 `map`이라고 하지 않았습니다 |
| 참들 | `true_poses` (make_drive_log) | 7장 `truths` | 참 포즈를 모은 목록입니다 |
| 축 | `ax` (compare_maps) | 3장, 4장 `axis` | 그래프 칸 하나입니다. 다른 장의 `칸` → `ax`와 같은 뜻입니다 |
| 칸 | `cells` (compare_maps) | 3장 등 `ax`, 5장 `tick` | 격자 칸 번호의 배열입니다 |
| 표시 | `shade` (compare_maps) | 9장 `overlay` | 찬칸 1, 빈칸 0, 모름 0.5로 바꾼 밝기 배열입니다 |
| 해상도 | `resolution` (compare_maps의 변수), `RESOLUTION` (grid_tools의 고정값) | 11장 `RESOLUTION` | yaml에서 읽은 값과 모듈의 고정값입니다 |
| 그림 | `image` (compare_maps) | 3장 등 `fig`, 9장 `image` | pgm에서 읽은 화소 배열입니다. 그래프는 `그` → `fig`입니다 |
| 기록 | `log` (make_drive_log replay_node compare_maps), `history` (c07) | 8장 `log`, 7장, 11장 `history` | 주행 기록과 ICP의 반복 기록입니다 |
| 거리 | `distance` (c01 c11), `ranges` (make_drive_log의 사전 키, replay_node) | 3장 `distance`, 11장 `ranges` | 한 값과 레이 거리 배열입니다 |
| 참_포즈, 바퀴_포즈, 시작_포즈 (make_drive_log) | 변수 `true_pose`, `wheel_pose`, 고정값 `START_POSE`, 사전 키 `true_poses`, `wheel_poses`, `start_pose` | 11장 `START_POSE`, `start_pose` | 원본은 변수와 사전 키가 같은 이름입니다. 키에는 토막마다의 포즈가 모두 들어 있어 복수로 썼습니다 |

위 표에서 처음 19줄(`가로`와 `세로`가 한 줄이라 이름은 20개)이 위 장들과 다르게 옮긴 이름이고, 끝의 4줄은 위 장들의 이름을 뜻에 따라 골라 쓴 것입니다.

### 출력과 데이터 문자열 (slam12)

| 한국어 | 영어 | 쓰인 곳 | 비고 |
|---|---|---|---|
| 출력 단위 도, →, 숫자에 붙인 m와 cm | `deg`, `->`, `0.035 m`, `12.2 cm` | 출력 문구 | 11장과 같음. 숫자와 단위 사이를 한 칸 띄움 |
| N개, N번, N걸음 | `N rays`, `N particles`, `N wrong pairs`, `pose N`, `N times`, `N iterations`, `N steps`, `(step N)` | c02 c03 c05 c07 c08 c10 c11 | 무엇을 세는지에 따라 |
| 머리말 "SLAM 12교시 · N교시 직접 실행" | `SLAM in 12 periods, period N, run it yourself` | c01~c11의 첫 주석 | 12교시 파일은 `SLAM in 12 periods, period 12` |
| 표 머리 " 방향 오차 \|  2m 앞 벽 \|  5m 앞 벽 \|  8m 앞 벽" | ` heading error \| 2 m ahead \| 5 m ahead \| 8 m ahead` | c01 | 줄의 빈칸을 영어 머리에 맞춤 |
| 표 머리 '치우침', '잡음 배율', '84걸음 위치', '방향', '가장 클 때 위치' | `bias`, `noise scale`, `pos error at step 84`, `heading`, `max pos error` | c04 | 칸 폭 6, 6, 9, 6, 12를 6, 11, 20, 9, 13으로. `N배`는 `Nx` |
| "N번 만에", "못 들어옴" | `N steps`, `never` | c05 | 1cm 안으로 들어오는 데 걸린 횟수 |
| 표 머리 "방향 표준편차 \| 점들 평균 x \| EKF 평균 x \| 점들 x 표준편차 \| EKF x 표준편차" | `heading std \| points mean x \| EKF mean x \| points x std \| EKF x std` | c06 | |
| "그냥 빼면", "각도_정리" | `plain subtraction`, `with wrap_angle` | c06 | 함수 이름은 영문판의 이름으로 |
| 관측 기록 "빈빈찬찬빈빈빈"과 비교 글자 "찬" | `"FFOOFFF"`, `"O"` | c09 | 11장 `b12`와 같음 |
| 줄 머리 "참 포즈", "바퀴 오도메트리", "스캔 정합" | `true poses`, `wheel odometry`, `scan matching` | c09 | 칸 폭 10을 14로 |
| "엉뚱한 곳 N번" | `wrong place N times` | c10 | |
| 출력 속의 이름 "짝_한계", "측정_시그마", "루프_반경" | `pair_limit`, `MEAS_SIGMA`, `LOOP_RADIUS` | c07 c10 c11 | 영문판 모듈의 이름으로 |
| 사전 키 "시각", "거리", "바퀴_포즈", "참_포즈", "시작_포즈", "이상_보정" | `"times"`, `"ranges"`, `"wheel_poses"`, `"true_poses"`, `"start_pose"`, `"ideal_map_odom"` | make_drive_log | `make_log`가 돌려주는 사전 |
| npz의 키 t, ranges, odom, truth, start, ideal_map_odom | 그대로 | make_drive_log replay_node compare_maps | 원래 영어. 그래서 npz가 원본과 바이트까지 같음 |
| "스캔 540장, 54.0초 주행, 레이 180개" | `540 scans, 54.0 s of driving, 180 rays` | make_drive_log | 숫자의 순서는 그대로 |
| "slam_toolbox의 map → odom", "이상적인 map → odom", "각" | `slam_toolbox map -> odom`, `Ideal map -> odom`, `yaw` | replay_node | |
| "map → odom을 읽지 못함" | `Could not read map -> odom` | replay_node | |
| 토픽 /clock, /scan, /odom, 좌표계 map, odom, base_link, laser, 노드 이름 replay | 그대로 | replay_node slam_params | 원래 영어 |
| "지도 저장 실패. out/저장로그.txt를 본다" | `Saving the map failed. See out/map_saver_log.txt` | run_mapping | |
| 줄 머리 "바퀴 오도메트리", "slam_toolbox" | `wheel odometry`, `slam_toolbox` | compare_maps | 칸 폭 14 그대로 |
| "참 벽의 P%를 10cm 안에 그렸고, 그린 찬칸의 Q%가 참 벽 10cm 안" | `drew P% of the true walls within 10 cm; Q% of the drawn occupied cells lie within 10 cm of a true wall` | compare_maps | |
| "W × H칸, 찬 N, 빈 N, 모름 N" | `W x H cells, occupied N, free N, unknown N` | compare_maps | |
| 그래프 제목 "바퀴 오도메트리만으로" | `Wheel odometry only` | compare_maps | 오른쪽 제목 `slam_toolbox (ROS 2)`는 원래 영어 |
| 출력 "저장:" | `Saved:` | make_drive_log compare_maps | 11장과 같음 |
| Dockerfile 주석의 이미지 이름 python-book-ros:lyrical-slam | 그대로 | Dockerfile.slam | 수업이 붙인 이름 |
| pyproject.toml의 description "파이썬 완전 백과사전 3권(로봇 편) 예제" | `Examples of the Complete Python Encyclopedia, volume 3 (robotics)` | examples/vol3 | 그 밖의 줄은 그대로 |

## 1장 (01-what-is-a-robot)

2026-12-15에 더했습니다. 1장 예제(수업 판, 로봇 과정 저장소 커밋 `5a0a40f`의 `src/01-what-is-a-robot/`)의 파이썬 28개(예제 25개, 도우미 모듈 3개)를 옮길 때 쓴 이름입니다. 수업 폴더의 파일 이름은 처음부터 영어라 파일 이름은 바꾸지 않았습니다. 교재의 한글 모듈 이름과의 대응은 아래 "모듈 (1장)" 표와 `01-what-is-a-robot/README.md`에 있습니다.

- 이 대응은 코드에서 뽑았습니다. 원본과 영문판의 구문 트리를 나란히 걸으면 같은 자리에 나온 원본 이름과 영어 이름이 짝입니다. 한국어 이름 128개가 영어 이름 138쌍이 되었습니다. 한 파일 안에서는 한 한국어 이름이 한 영어 이름으로만 옮겨졌습니다.
- 63쌍은 위 장들(13장, 14장 포함)과 같은 한국어 이름을 같은 영어 이름으로 옮긴 것입니다(맨 아래 "앞 장과 같은 이름 (1장)"). 점 로봇의 이름은 5장 `pointbot`과 같고, 감시견은 7장과 같고, 장애물 규칙의 이름은 13장 `u_wall_scene`과 같습니다.
- 새 이름 75쌍은 "클래스와 함수", "상수", "변수와 인자" 표에 있습니다. 뜻이 달라 다른 장과 다르게 옮긴 것은 "뜻이 다른 것 (1장)" 표에 까닭을 적었습니다.
- 대문자 규칙: 모듈 맨 위에서 한 번 정하는 값(글자 그대로의 값, 다른 상수로 만든 값, 명령줄에서 받은 값)은 도우미 모듈과 예제 모두 대문자 상수입니다. 인자, 속성, 반복 변수, 상태, 결과는 소문자입니다. 그래서 같은 한국어 이름이 자리에 따라 둘로 갈립니다(`주기` → `PERIOD`, `period`; `목표` → `GOAL`, `goal`; `미끄러짐` → `SLIP`, `slip`; `센서_잡음` → `SENSOR_NOISE`, `sensor_noise`; `잡음` → `NOISE`, `noise`).
- 짧은 이름(`x`, `t`, `xml`, `np`, `plt`, `parser`, `args`)과 MuJoCo, NumPy의 이름은 그대로입니다.
- 쓰인 곳의 `b05`, `point_robot` 같은 이름은 `01-what-is-a-robot/` 안의 파일입니다.

### 모듈 (1장)

| 한국어 | 영어 | 쓰인 곳 | 비고 |
|---|---|---|---|
| 점로봇 (교재의 파일 이름) | `point_robot` | b02 b03 b04 b05 b06 b11 b21 avoidance_tools | 수업 폴더의 파일 이름 그대로. 5장, 13장 영문판은 같은 글을 `pointbot`으로 둠(뜻이 다른 것 표) |
| 상자장면 (교재의 파일 이름) | `box_scene` | b16 b17 b19 | 수업 폴더의 파일 이름 그대로 |
| 피하기도구 (교재의 파일 이름) | `avoidance_tools` | b22 b23 b24 b25 | 수업 폴더의 파일 이름 그대로. 1.8절 실습 |

### 클래스와 함수 (1장)

| 한국어 | 영어 | 쓰인 곳 | 비고 |
|---|---|---|---|
| 감지 | `sense` | b06 | `LoopRobot`의 메서드 |
| 결과 | `summarize` | avoidance_tools b23 | 경로를 받아 충돌, 도착을 한 줄 글로 돌려주는 함수(뜻이 다른 것 표) |
| 고리로봇 | `LoopRobot` | b06 | `b06`의 클래스. 감지, 판단, 행동을 메서드 셋으로 나눈 점 로봇 |
| 닫힌_고리 | `closed_loop` | b04 | `b04`의 함수. 매 주기 재고 고침 |
| 열린_고리 | `open_loop` | b04 | `b04`의 함수. 계획한 명령만 보냄 |
| 장애물_감지 | `sense_obstacle` | avoidance_tools b22 | 범위 안이면 (표면까지 거리, 장애물에서 로봇 쪽 단위 벡터), 아니면 None |
| 한_박자 | `tick` | b06 | `LoopRobot`의 메서드. 고리를 한 번 돌고 남은 거리(로봇이 생각하는 값)를 돌려줌 |
| 한번_던지기 | `throw_once` | b19 | `b19`의 함수. 상자를 옆으로 밀며 떨어뜨리고 3초 뒤 위치를 돌려줌 |
| 행동 | `act` | b06 | `LoopRobot`의 메서드 |

### 상수 (1장)

| 한국어 | 영어 | 쓰인 곳 | 비고 |
|---|---|---|---|
| 걸음_각도_도 | `STEP_ANGLE_DEG` | b08 | 스테핑 모터 한 걸음 1.8도 |
| 관절_자유도 | `JOINT_DOF` | b07 | 관절 종류별 자유도 |
| 관절_종류 | `JOINT_TYPES` | b18 | MuJoCo 관절 이름표별 XML 조각 |
| 끝_시각 | `END_TIME` | b13 | 4.0 s |
| 로봇_팔들 | `ROBOT_ARMS` | b07 | 팔 이름별 관절 목록 |
| 명령_속도 | `COMMANDED_SPEED` | b09 | DC 모터에 준 속도 명령 10 rad/s |
| 목표_각도_도 | `TARGET_ANGLE_DEG` | b09 | 서보 목표 90도 |
| 미끄러짐 | `SLIP` | b04 b05 | 0.2. 인자는 `slip`(앞 장과 같은 이름 표) |
| 박자_수 | `N_TICKS` | b12 | 10 |
| 상자_xml | `BOX_XML` | b16 b17 b19 box_scene | MJCF 글. 안에 한글이 없어 글은 원본과 같음 |
| 세탁기_순서 | `WASHER_SEQUENCE` | b01 | (단계, 분) 목록 |
| 센서_끊김 | `SENSOR_OUTAGE` | b21 | 센서 값이 오지 않는 구간 (1.0, 2.5) s |
| 센서_잡음 | `SENSOR_NOISE` | b04 b05 | 0.02 m. 인자는 `sensor_noise` |
| 시간_상수 | `TIME_CONSTANT` | b09 | 모터의 시간 상수(time constant) 0.05 s. 7장, 8장은 소문자 `time_constant`(뜻이 다른 것 표) |
| 시도들 | `TRIALS` | b23 | (이름, 밀어내기, 옆으로) 세 벌 |
| 실제_이동 | `ACTUAL_DISTANCE` | b08 | 바퀴가 실제로 구른 거리 0.5 m |
| 안전_거리 | `SAFE_DISTANCE` | b01 | 0.2 m |
| 앞_거리_측정값 | `FRONT_DISTANCE_READINGS` | b01 | 예제용 앞 벽까지 거리 여섯 개 |
| 잡음 | `NOISE` | b10 | 거리 센서 한 번의 잡음 0.02 m |
| 장애물_반지름 | `OBSTACLE_RADIUS` | avoidance_tools b24 b25 | 0.25 m |
| 장애물_중심 | `OBSTACLE_CENTER` | avoidance_tools b23 b24 b25 | (1.0, 0.5). `b23`이 옵션 `--obstacle-y`로 y를 제자리에서 바꿈 |
| 중력 | `GRAVITY` | b16 b20 | 9.81 m/s^2. 12장의 `gravity`는 함수(뜻이 다른 것 표) |
| 참_거리 | `TRUE_DISTANCE` | b10 | 벽까지 참 거리 1 m. 8장은 소문자 `true_distance`(뜻이 다른 것 표) |

### 변수와 인자 (1장)

| 한국어 | 영어 | 쓰인 곳 | 비고 |
|---|---|---|---|
| 가장_가까이 | `closest` | avoidance_tools |  |
| 가장_멀리 | `farthest` | b21 |  |
| 감시견_켜기 | `watchdog_on` | b21 | 감시견(watchdog)을 켰는지 |
| 감지 | `detection` | avoidance_tools b22 | `장애물_감지`가 돌려준 값과 `판단`의 인자 |
| 걸린_시간 | `elapsed` | b19 |  |
| 공식 | `formula` | b16 b20 | 4장, 12장의 `식`과 같은 영어 |
| 관절들 | `joints` | b07 | 팔 하나의 관절 목록 |
| 남은_거리 | `remaining_distance` | avoidance_tools |  |
| 남은_시간 | `remaining_time` | b12 |  |
| 눈금당_거리 | `distance_per_tick` | b08 |  |
| 늦은_박자 | `delay_ticks` | b14 | 12장 상수 `DELAY_TICKS`와 같은 말. 1장은 반복 안에서 계산하는 값이라 소문자 |
| 다음_박자 | `next_tick` | b12 |  |
| 단계 | `stage` | b01 | 세탁기 단계(뜻이 다른 것 표) |
| 닫힌_경로 | `closed_path` | b05 |  |
| 닿음 | `reached` | b25 | 목표 5 cm 안에 든 걸음(뜻이 다른 것 표) |
| 도착_시각들 | `arrival_times` | b25 |  |
| 두번째 | `second` | b19 |  |
| 마지막_시각 | `last_time` | b21 |  |
| 마지막_측정 | `last_measurement` | b21 |  |
| 멈춘_횟수 | `stop_count` | b21 |  |
| 명령_횟수 | `command_count` | b02 |  |
| 모듈 | `module` | b15 |  |
| 목표_시각 | `t_end` | b16 b17 | 4장 `목표`(여기까지 진행할 시각)와 같은 영어 |
| 밀어내기 | `repel` | avoidance_tools b23 b24 | 규칙 2를 켜는 참거짓 인자 |
| 박자 | `tick` | b12 | 반복 번호(뜻이 다른 것 표) |
| 박자 | `ticks` | b06 | `LoopRobot`의 속성, 돈 횟수(뜻이 다른 것 표) |
| 벽시계_시작 | `wall_clock_start` | b19 |  |
| 분 | `minutes` | b01 |  |
| 센_눈금 | `counted_ticks` | b08 |  |
| 센서_잡음 | `sensor_noise` | avoidance_tools b25 | `run`의 키워드 인자 |
| 속도_명령 | `speed_command` | b09 | 모터 하나의 회전 속도 명령(뜻이 다른 것 표) |
| 열린_경로 | `open_path` | b05 |  |
| 옆_속도 | `lateral_speed` | b19 | 옆으로 던지는 속도. 14장 `옆_속도들` → `lateral_speeds`와 같은 낱말 |
| 옆으로 | `sidestep` | avoidance_tools b23 b24 b25 | 규칙 3을 켜는 참거짓 인자 |
| 잰_x | `measured_x` | b14 |  |
| 잰_값들 | `measurements` | b05 |  |
| 중심_거리 | `center_distance` | avoidance_tools |  |
| 첫번째 | `first` | b19 |  |
| 충돌 | `collisions` | b25 | 충돌한 횟수(뜻이 다른 것 표) |
| 치우침_x | `bias_x` | b11 | 센서의 x 치우침(bias) |
| 평균들 | `means` | b10 |  |
| 표면_거리 | `surface_distance` | avoidance_tools |  |
| 행동 | `action` | b01 | 고른 할 일의 글(뜻이 다른 것 표) |

### 뜻이 다른 것 (1장)

| 한국어 | 1장 영어 | 다른 장 | 까닭 |
|---|---|---|---|
| 점로봇 (모듈) | `point_robot` | 5장, 13장 `pointbot` | 1장 수업 폴더의 파일 이름이 처음부터 `point_robot.py`라서 그대로 두었습니다. 5장과 13장의 수업 폴더는 한글 이름 `점로봇.py`를 씁니다. 첫 줄 아래의 글은 세 장의 영문판이 한 글자도 다르지 않습니다 |
| 결과 | `summarize` (avoidance_tools의 함수) | 4장, 5장, 11장 `result` | 경로를 받아 한 줄 요약 글을 돌려주는 함수라서 동사로 썼습니다. 앞 장의 `result`는 결과를 담는 변수입니다 |
| 감지 | `sense` (b06의 메서드), `detection` (avoidance_tools b22의 변수와 인자) | | 감지하는 일과 감지한 결과입니다 |
| 행동 | `act` (b06의 메서드), `action` (b01의 변수) | | 움직이는 메서드와, 고른 할 일을 담은 글입니다 |
| 박자 | `ticks` (b06, 고리를 돈 횟수), `tick` (b12, 반복 번호) | 5장 `beat` (first_node) | 1장의 박자는 고정 주기 제어 고리의 한 번이라 tick으로 썼습니다. `b06`의 메서드 `한_박자`가 `tick()`이고, 12장도 `늦은_박자`를 `DELAY_TICKS`로 썼습니다. 5장의 `beat`는 타이머가 부를 때마다 세는 노드의 수입니다 |
| 속도 | `velocity` (point_robot avoidance_tools, 평면의 벡터), `speed` (b09 b13, 한 축의 크기) | 3장 `velocity`, 7장 `speed` | 앞 장의 구분과 같습니다 |
| 속도_명령 | `velocity_command` (벡터), `speed_command` (b09, 모터 하나의 회전 속도 명령) | 5장 `velocity_command` | 위 `속도`와 같은 구분입니다 |
| 시간_상수 | `TIME_CONSTANT` (b09) | 7장, 8장 `time_constant` | 1장에서는 모듈에서 한 번 정하는 값이라 대문자입니다 |
| 참_거리 | `TRUE_DISTANCE` (b10) | 8장 `true_distance` | 위와 같은 까닭입니다 |
| 중력 | `GRAVITY` (b16 b20의 9.81) | 12장 `gravity` (함수) | 값과 함수입니다 |
| 충돌 | `collisions` (b25, 충돌한 횟수) | 13장 `in_collision` (함수) | 횟수와 판정 함수입니다 |
| 닿음 | `reached` (b25, 목표 5 cm 안에 든 걸음) | 13장 `touching` (b20) | 목표에 닿은 것과 물체에 닿아 있는 것입니다 |
| 단계 | `stage` (b01, 세탁기의 단계) | 5장 `tick_index`, 6장 `steps` | 세탁 과정의 한 단계입니다 |

### 출력과 데이터 문자열 (1장)

| 한국어 | 영어 | 쓰인 곳 | 비고 |
|---|---|---|---|
| 세탁기 단계 "물 받기", "세탁", "헹굼", "탈수" | `fill`, `wash`, `rinse`, `spin` | b01 | |
| 머리말 "[세탁기]", "[청소기]"와 행동 "앞으로 간다", "제자리에서 돈다" | `[washer]`, `[vacuum]`, `go forward`, `turn in place` | b01 | |
| 관절 종류 "회전", "직선", "공" | `revolute`, `prismatic`, `ball` | b07 | `JOINT_DOF`의 키와 `ROBOT_ARMS`의 목록. 앞의 둘은 KB의 관절 종류(joint type) 이름 |
| 팔 이름 "평면 2관절 팔", "스카라 팔(조립용)", "6축 산업용 팔", "사람 팔(어깨~손목)" | `planar 2-joint arm`, `SCARA arm (assembly)`, `6-axis industrial arm`, `human arm (shoulder to wrist)` | b07 | |
| 방법 이름 "열린 고리", "닫힌 고리" | `open loop`, `closed loop` | b04 b05 | 그림 범례도 같음 |
| MuJoCo 관절 이름표 "hinge(경첩)", "slide(미닫이)", "ball(공)", "free(자유)" | `hinge (revolute)`, `slide (prismatic)`, `ball (spherical)`, `free (floating)` | b18 | 괄호 속 우리말 풀이를 관절의 일반 이름으로 바꿈. XML 조각은 그대로 |
| "감시견 켬", "감시견 끔" | `Watchdog on`, `Watchdog off` | b21 | 7장과 같은 말 |
| 결과 표시 "[X] 충돌", "[O] 도착", "[!] 못 감" | `[X] collision`, `[O] arrived`, `[!] did not get there` | avoidance_tools | 기호는 그대로 |
| 시도 이름 "1. 목표만 보고 간다", "2. 장애물에서 밀려난다", "3. 밀려나면서 옆으로 돈다" | `1. Head for the goal only`, `2. Get pushed away from the obstacle`, `3. Get pushed away and turn sideways` | b23 | |
| 범례 "1. 목표만", "2. 밀려나기", "3. 밀려나며 옆으로" | `1. goal only`, `2. pushed away`, `3. pushed away and sideways` | b24 b25 | |
| 조건 "잡음만", "잡음+미끄러짐" | `noise only`, `noise + slip` | b25 | |
| 그림 범례 "곧은 길", "닫힌 고리가 잰 위치", "목표", "장애물", "감지 범위", "주기 N초" | `straight line`, `positions measured in the closed loop`, `goal`, `obstacle`, `sensing range`, `period N s` | b05 b13 b24 | |
| 저장 알림 "저장: <파일>" | `Saved: <파일>` | b05 b13 b17 b24 | 그림 파일 이름은 원래 영어 |
| 단위 "초", "분", "도", 화살표 "→" | `s`, `min`, `deg`, `->` | 출력하는 모든 파일 | 숫자와 단위 사이를 한 칸 띄움 |

### 앞 장과 같은 이름 (1장)

| 한국어 | 영어 | 쓰인 곳 | 같은 이름을 쓴 장 |
|---|---|---|---|
| 각도_도 | `angle_deg` | b09 | 3장, 7장, 12장 |
| 감시_한계 | `WATCHDOG_LIMIT` | b21 | 7장 |
| 감지_범위 | `SENSING_RANGE` | avoidance_tools b24 | 13장 |
| 거리 | `distance` | avoidance_tools b01 b02 b22 | 3장, 5장, 11장, 13장, 14장 |
| 걸음 | `step` | b03 b09 b21 | 3장, 5장, 11장, 13장 |
| 걸음_수 | `n_steps` | avoidance_tools b25 | 4장, 13장 |
| 경로 | `path` | avoidance_tools b24 b25 | 3장, 5장, 8장, 13장, 14장, 실험실 키트 |
| 관절 | `joint` | b07 b18 | 4장, 6장, 12장 |
| 그림 | `fig` | b05 b13 b24 | 3장, 5장, 7장, 8장, 9장, 12장, 13장, 14장 |
| 기록 | `history` | b09 b13 b14 | 7장, 11장, 13장 |
| 높이 | `height` | b16 | 4장, 9장, 12장 |
| 늦음 | `delay` | b14 | 5장 |
| 달리기 | `run` | avoidance_tools b23 b24 b25 | 14장 |
| 덜_감 | `travel_ratio` | point_robot | 5장 |
| 데이터 | `data` | b16 b17 b19 b20 | 3장, 7장, 8장, 12장, 13장, 14장 |
| 둘레 | `tangent` | avoidance_tools | 13장 |
| 렌더러 | `renderer` | b15 b17 | 4장, 8장, 12장, 13장, 14장 |
| 로봇 | `robot` | b06 | 5장, 6장, 8장, 11장 |
| 마찰 | `friction` | b20 | 4장 |
| 모델 | `model` | b15 b16 b17 b18 b19 b20 | 3장, 8장, 10장, 12장, 13장, 14장 |
| 목표 | `GOAL` | avoidance_tools b02 b03 b04 b05 b11 b13 b14 b21 b24 b25 | 5장, 13장 |
| 목표 | `goal` | b06 | 5장, 7장, 13장, 14장 |
| 미끄러짐 | `slip` | avoidance_tools b06 b25 point_robot | 5장 |
| 바깥 | `outward` | avoidance_tools b22 | 13장 |
| 바퀴_반지름 | `WHEEL_RADIUS` | b08 | 8장, 14장 |
| 방법 | `method` | b04 | 3장, 13장, 14장 |
| 방향 | `direction` | b02 b04 b05 | 6장, 7장, 9장 |
| 비율 | `ratio` | b09 | 4장, 11장, 12장, 13장 |
| 사진들 | `images` | b17 | 3장, 4장, 6장, 11장 |
| 상태 | `status` | avoidance_tools | 7장 |
| 색 | `color` | b24 | 3장, 5장, 6장, 8장, 13장, 14장 |
| 생성기 | `rng` | avoidance_tools b04 b05 b06 b10 b11 b25 point_robot | 3장, 5장, 6장, 7장, 8장, 12장, 13장, 14장 |
| 세기 | `strength` | avoidance_tools | 13장 |
| 속도 | `speed` | b09 b13 | 7장, 12장 |
| 속도 | `velocity` | avoidance_tools point_robot | 3장, 5장, 13장 |
| 속도_명령 | `velocity_command` | avoidance_tools b03 b06 b21 point_robot | 5장 |
| 속도_제한 | `limit_speed` | avoidance_tools point_robot | 5장, 13장 |
| 시작 | `START` | avoidance_tools b02 b04 b05 b24 | 13장 |
| 시작_시각 | `start_time` | b12 | 14장 |
| 옆_비율 | `side_ratio` | point_robot | 5장 |
| 오차 | `errors` | b04 | 8장, 9장, 10장, 11장 |
| 왼쪽 | `left` | point_robot | 3장, 5장, 11장, 13장 |
| 움직이기 | `move` | avoidance_tools b02 b03 b04 b05 b06 b11 b21 point_robot | 5장, 8장, 13장, 14장 |
| 위치 | `position` | avoidance_tools b02 b03 b04 b06 b11 b21 point_robot | 3장, 4장, 5장, 13장, 14장 |
| 위치_재기 | `measure_position` | avoidance_tools b03 b04 b05 b06 b11 point_robot | 5장 |
| 이동 | `step` | point_robot | 5장 |
| 이득 | `GAIN` | avoidance_tools b03 b04 b05 b11 b13 b14 b21 | 5장, 13장 |
| 이름 | `name` | b04 b07 b15 b18 b23 b24 b25 | 3장, 7장, 8장, 11장, 12장, 13장, 14장 |
| 읽기 | `readings` | b10 | 8장 |
| 잡음 | `noise` | b06 point_robot | 5장, 11장, 12장 |
| 잰_위치 | `measured_xy` | avoidance_tools b03 b04 b06 b11 b22 | 5장 |
| 조건 | `condition` | b25 | 3장 |
| 주기 | `PERIOD` | avoidance_tools b02 b03 b04 b05 b09 b11 b12 b14 b21 b25 | 4장, 5장, 7장, 12장, 13장, 14장 |
| 주기 | `period` | b06 b13 point_robot | 12장, 14장 |
| 차이 | `diff` | avoidance_tools | 10장, 11장, 12장, 13장 |
| 최대 | `max_speed` | point_robot | 5장 |
| 최대_속도 | `MAX_SPEED` | avoidance_tools b02 b04 b05 point_robot | 5장, 12장, 13장 |
| 칸 | `ax` | b05 b13 b24 | 3장, 7장, 8장, 9장, 12장, 13장, 14장 |
| 크기 | `magnitude` | point_robot | 5장 |
| 판단 | `decide` | avoidance_tools b06 | 13장 |
| 한바퀴_눈금 | `TICKS_PER_TURN` | b08 | 8장 |
| 합 | `total` | b07 | 4장 |
| 횟수 | `count` | b10 | 5장 |

## 장 사이 점검 (2026-12-15)

2026-12-15에 점검 단계(en:check)가 1장, 13장, 14장, SLAM 12교시 수업자료의 영문판을 서로, 그리고 앞 장들과 견주었습니다. 모든 영문 폴더의 파이썬 475개를 원본과 토큰으로 나란히 놓고 같은 자리의 한국어 이름과 영어 이름을 짝지은 뒤, 한 한국어 이름이 여러 영어 이름으로 옮겨진 곳을 모두 읽었습니다. 대부분은 뜻이나 쓰임이 달라서 각 장의 "뜻이 다른 것" 표에 까닭이 있습니다. 같은 뜻인데 이름이 갈린 여섯 곳은 먼저 쓴 장의 이름이나 이 분야의 코드가 흔히 쓰는 이름으로 맞추었습니다. 위 절들의 표는 바꾼 뒤의 이름입니다.

| 한국어 | 바꾸기 전 | 바꾼 뒤 | 바꾼 파일 | 까닭 |
|---|---|---|---|---|
| 다음 (13장) | `next_cell` | `neighbor` | `13-path-planning/`의 b04_bfs_wave, b09_navfn, grid_search | 지금 칸의 이웃 칸 하나입니다. 14장 `map_tools`의 `다음`과 같은 이름으로 맞추었습니다 |
| 잰_위치 (1장) | `measured_position` | `measured_xy` | `01-what-is-a-robot/`의 avoidance_tools, b03, b04, b06, b11, b22 | 잰 (x, y) 위치입니다. 5장 `sensor_node`가 먼저 쓴 이름입니다 |
| 옆_속도 (1장) | `side_speed` | `lateral_speed` | `01-what-is-a-robot/`의 b19 | 옆으로 던지는 속도입니다. 옆 방향 속도는 lateral이라고 쓰는 것이 이 분야의 관례이고, 14장 `옆_속도들`도 `lateral_speeds`입니다 |
| 참 (14장) | `true_pose` | `true_state` | `14-navigation/`의 b11, extra/b11, lab24a | 로봇의 참 (x, y, θ) 하나입니다. 이 파일들의 표식 측정 줄은 8장 `wheel_scene`의 줄과 같고, 8장이 같은 것을 먼저 `true_state`로 옮겼습니다 |
| 거리 (14장) | `dist` | `distance` | `14-navigation/`의 b04, extra/b04, lab22a | 목표까지 거리 한 값입니다. 11장처럼 한 값은 `distance`, 배열은 `dist`로 가릅니다. `map_tools`의 배열 `dist`는 그대로입니다 |
| 출력 (slam12) | `out_dir` | `OUT_DIR` | `slam12/build-src/vol3/v3c11/ros/`의 compare_maps, make_drive_log | 출력 폴더의 경로를 모듈에서 한 번 정하는 값입니다. 6장의 그림 폴더 `OUT_DIR`과 같은 뜻입니다 |

바꾼 이름은 파이썬 토큰 단위로 바꾸었고(주석과 문자열은 그대로), 바꾼 파일을 쓰는 스크립트는 원본과 다시 돌려 화면 출력의 숫자가 모두 같은 것을 확인했습니다. 각 폴더의 `README.md` 끝 절 "점검 단계가 바꾼 것 (2026-12-15)"에 실행 결과가 있습니다.

여러 장에서 다르게 옮겼지만 그대로 둔 이름도 있습니다.

- `박자`: 1장(`ticks`, `tick`)과 12장(`DELAY_TICKS`, `ki_tick`)은 고정 주기 고리의 한 번을 tick이라고 썼고, 5장 `first_node`는 `beat`, `count_beat`입니다. 5장은 타이머가 부를 때마다 세는 수라 뜻이 조금 다르고, 5장의 노트와 페이지가 `beat`를 보여 주므로 바꾸지 않았습니다(1장 "뜻이 다른 것" 표).
- `벽까지`: 13장 `u_wall_scene`의 함수 `distance_to_wall`은 (거리, 바깥쪽 단위 벡터)를 돌려줍니다. 11장, SLAM 12교시, 13장 `map_prep`의 `dist_to_wall`은 칸마다의 거리 배열입니다. 같은 장 안에서도 함수와 배열을 가르려고 두 이름을 둡니다(13장 "뜻이 다른 것" 표).
- `기둥`: 13장, 14장은 수업 장면의 MJCF 이름(`pillar0` 등)과 수업 파일 이름 `lab23c_dwa_pillar.py`처럼 `pillar`이고, 8장의 `posts`는 표식(landmark)을 단 기둥입니다(14장 "뜻이 다른 것" 표).
- `여유`: 장애물까지 남은 거리는 `clearance`, 13장 실습 장면에서 이보다 가까우면 부딪힌 것으로 치는 거리는 수업 파일 이름 `lab20a_margin.py`처럼 `margin`이고, 9장 `MARGIN`은 넓게 찍는 배율입니다(13장 "뜻이 다른 것" 표).
- `달리기`: 바퀴 명령 목록대로 모델을 굴리는 것은 8장처럼 `drive`, 한 판을 끝까지 돌리는 것은 `run`입니다(14장 "뜻이 다른 것" 표).
