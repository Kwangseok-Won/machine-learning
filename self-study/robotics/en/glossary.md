# 영문 이름 대응표 (glossary)

교재 3장 코드와 2장 `b20_frames_plot.py`를 영어로 옮길 때 쓴 이름입니다. 같은 한국어 이름은 모든 파일에서 같은 영어 이름으로 옮겼습니다. 뜻이 다른 곳에서 쓰인 단어 두 개(`끝`, `손끝_위치`)는 따로 적었습니다.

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
