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
