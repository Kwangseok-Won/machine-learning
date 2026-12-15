# 8장 이름 대응표 추가분 (glossary-additions)

이 파일은 `../glossary.md`에 더할 8장 절입니다. 8~10장의 영문 코드 단계가 동시에 돌아서 공용 파일을 고치지 않고 따로 두었습니다. 합치기 단계(site:joinB)가 아래 `## 8장 (08-kalman)` 머리글부터 파일 끝까지를 `../glossary.md`의 7장 절 뒤에 옮깁니다. 옮길 때 절 안의 상대 경로(`08-kalman/README.md`, `../ch8/notes.md`)는 `../glossary.md` 자리에서 맞게 적었습니다.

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
