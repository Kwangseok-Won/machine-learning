# 12장 이름 대응표 추가분 (glossary-additions)

이 파일은 `../glossary.md`에 더할 12장 절입니다. 12장의 영문 코드 단계(ch12:english)가 다른 단계와 동시에 돌아서 공용 파일을 고치지 않고 따로 두었습니다. 합치기 단계(site:joinC)가 아래 `## 12장 (12-pid)` 머리글부터 파일 끝까지를 `../glossary.md`의 11장 절 뒤에 옮깁니다. 옮길 때 절 안의 상대 경로(`12-pid/README.md`, `../ch12/notes.md`)는 `../glossary.md` 자리에서 맞게 적었습니다.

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
