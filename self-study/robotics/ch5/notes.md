# 5장 복습 노트: ROS 2 기초 (19~23차시)

작성일 2026-11-24. 수업일은 2026-11-19입니다. 이 노트는 다음 단계에서 영문 코드와 웹 페이지로 바뀔 원재료입니다. 이 장의 예제는 대부분 Docker 안의 ROS 2에서만 돌아갑니다. 이 노트를 쓸 때(2026-11-24)는 학습자 PC의 Windows 쪽에서 Docker를 찾지 못해 ROS 2 예제의 출력을 원고나 슬라이드에서 옮겼고, 출처를 붙였습니다. ROS 없이 도는 파일과 보충 계산은 직접 돌려서 확인했습니다. 학습자 PC의 Docker와 ROS 2는 WSL 안에 있습니다. 2026-12-02에 수업 판과 영문판의 예제를 모두 WSL의 수업 컨테이너에서 돌렸습니다. 결과는 0절의 "컨테이너 실행" 항목에 있습니다.

## 0. 이 노트가 근거로 삼은 자료

- 교안: `C:/opt/sesac/robotics/docs/로봇 기초 3일차 ROS 2 기초 (19~23차시)_최종.pdf` (114쪽, pdftotext로 추출). 표지에는 "3일차"라고 적혀 있지만 책 5장이고 실제 수업일은 2026-11-19입니다. 근거: PDF 저장 시각 11-19 09:20, 예제 폴더 파일 시각 11-18 21:41~21:42(강사가 전날 밤 준비), 학습자의 커밋 `5503f20 "https://docs.ros.org/en/lyrical/Get-Started/"`(11-19 11:19). 슬라이드는 4장(MuJoCo)을 "2일차", 6장(URDF)을 "4일차"라고 부릅니다. 이 노트는 책의 장 번호와 날짜로 적습니다.
- 원고: `self-study/guide/web/vol3/05-ros2-basics.md` (원격 `manuscript-vol3`의 5장 로컬 사본, 1779행). 이 사본은 5.12절이 "정리와 다음 장 미리보기"이고 5.13절이 없습니다. 슬라이드 103~106의 로그 수준과 `ros2 bag` 녹화·재생은 이 사본에 없어서, 그 부분은 슬라이드와 예제 파일만 근거로 했습니다.
- 코드: `C:/opt/sesac/robotics/src/05-ros2-basics/` (커밋 판 = 수업 판). 학습자가 이 폴더에서 커밋하지 않고 고친 것은 없습니다(`git diff`, `git status` 모두 비어 있음). 폴더 구성은 이렇습니다.
  - 교재 예제: 한글 이름 파이썬 파일 17개(노드, launch 파일, 1장 사본 `점로봇.py`, `녹화보기.py`)와 셸 도우미 3개(`책환경.sh`, `패키지만들기.sh`, `인터페이스패키지.sh`)
  - 실행 스크립트 b01~b26: 원고의 실행 블록을 파일로 옮긴 것. 파이썬 블록은 `.py`, 셸 블록은 `.sh`
  - 강사 보충: `보충/록스텝_재현.py`, `보충/보충_계산.py`, `보충/점로봇.py` (ROS 없이 도는 계산. 슬라이드 32, 71, 86, 95, 97, 101의 숫자를 만든 코드)
  - 수업 판에서 고친 파일 6개(슬라이드 부록 A, 111쪽): `b02_docker_run_windows.ps1`, `b23_practice_plot_host.py`, `b16_sim_time.py`, `모터스위치.py`, `이동서버.py`, `이동클라이언트.py`. 고친 내용은 아래 "수업 판과 원고의 차이"에 적었습니다.
- 수업 환경: Windows + Docker Desktop, 이미지 `python-book-ros:lyrical` (우분투 26.04, ROS 2 Lyrical Luth, 파이썬 3.14). 학습자 PC의 Windows 쪽에는 `docker` 명령도 ROS 2도 없습니다(2026-11-24에 `which docker` 실패). 둘 다 WSL(Ubuntu 26.04.1, Docker 29.10.1) 안에 있고, 수업 이미지 `python-book-ros:lyrical`도 거기 있습니다(2026-12-01에 확인).
- 이 노트의 실행 환경: 작업 지시에 적힌 `C:/opt/sesac/robotics/.venv/Scripts/python.exe`는 없습니다. 이 가상 환경은 11-19에 리눅스용으로 다시 만들어졌습니다(`.venv/bin/`만 있음, 4장 노트와 같은 상황). 그래서 ROS 없이 도는 파일은 `C:/opt/sesac/machine-learning/.venv/Scripts/python.exe`(Python 3.14.10, NumPy 2.5.4, matplotlib 3.11.2)로 임시 폴더의 사본에서 돌렸습니다.
  - 직접 돌린 것: `b01_one_program.py`, `pointbot.py`(정의만 있어 출력 없음), `extra/lockstep_replay.py`, `extra/extra_calcs.py`, 그리고 이 노트를 위해 만든 검산 스크립트(Float32 반올림, 액션 피드백 숫자, 실습 답, 로그 줄 수. 스크래치 `ch5/verify.py`). 숫자는 모두 슬라이드·원고와 같았습니다.
  - 이 노트를 쓸 때 돌리지 못한 것: rclpy를 쓰는 파일 전부(`first_node.py`, 배터리 노드, QoS, 서비스, 파라미터, 실행기, 시각, 시뮬레이션 시간, 액션, launch, 점 로봇 세 노드, 로그 노드, 녹화)와 셸 스크립트 전부. 이유: Windows 쪽에서 Docker와 ROS 2를 찾지 못했습니다. `b06_msg_python.py`도 `geometry_msgs`가 필요해서 그때는 못 돌렸습니다. `b23_practice_plot_host.py`는 ROS가 필요 없지만, 읽을 CSV(`path_gain_*.csv`)를 컨테이너 실행이 만들어야 해서 그때는 못 돌렸습니다. 같은 세 숫자는 `lockstep_replay.py`가 냅니다.
  - 컨테이너 실행(2026-12-02, fix:ch56 단계): 위 파일을 모두 WSL의 수업 이미지 `python-book-ros:lyrical`에서 돌렸습니다. 예제마다 새 컨테이너(`--network none`, 사본 폴더를 `/src`에 연결)를 썼고, 수업 판과 영문판(`../en/05-ros2-basics/`)을 같은 방법으로 돌렸습니다. 26개 모두 종료 코드 0이고, 두 판이 찍은 숫자가 같습니다. 원고와 숫자가 다른 곳은 패키지 수(199, 원고 197)와 메시지 타입 수(188, 원고 172) 둘이고, 둘 다 슬라이드 17, 27과 같습니다. 나머지는 원고나 슬라이드의 출력과 같습니다. 글이 다른 곳은 수업 판 스크립트가 바꾼 제목 줄, `b07`의 Assertion 줄(원고는 sed로 경로를 자름), 발행 노드 줄도 모으는 `b20`, 그리고 이 이미지의 메시지 정의에 있는 주석 두 줄(`b05`)입니다. 영문판 출력은 `../en/05-ros2-basics/outputs/`에 있습니다(목록은 `container_runs.json`). 컨테이너의 `b22`가 만든 CSV로 `b23`을 Windows에서 다시 돌리니 출력과 그림이 바이트까지 같았습니다. 아래 "직접 실행 답" 가운데 코드를 읽고 판단한 것도 같은 날 컨테이너에서 확인했습니다.
  - 문법 검사: 그때 돌리지 못한 파일도 읽기와 문법 검사는 했습니다. 파이썬 파일 29개(보충 포함)는 모두 컴파일되고, 셸 스크립트 20개는 모두 `bash -n` 검사를 통과했습니다.
- duck.ai 대화: `docs/duck.ai/`에는 11-16, 11-17 대화만 있고 5장 수업 날(11-19)의 대화는 없습니다.

### 실행 결과와 교안 숫자의 차이

- 직접 돌린 `b01_one_program.py`, `lockstep_replay.py`, `extra_calcs.py`의 출력은 슬라이드 5, 32, 71, 86, 95, 97, 99, 101의 숫자와 한 글자도 다르지 않았습니다.
- 환경 확인(b03): 설치된 패키지 수가 원고는 197, 슬라이드 17은 199입니다. 메시지 타입 수(b05)는 원고 172, 슬라이드 27은 188입니다. 이미지를 만든 날과 깔린 패키지에 따라 달라지는 수입니다. 2026-12-02에 수업 이미지 `python-book-ros:lyrical`에서 돌리니 199개와 188개로 슬라이드와 같았습니다. MuJoCo 등을 더 얹은 `lyrical-sys` 이미지에서는 200개와 227개였습니다(2026-12-01).
- 실행기 실험(b15)의 "가장 긴 간격"은 컴퓨터와 실행마다 조금씩 다릅니다. 슬라이드 70은 실측 0.017초(`.1f`로 찍으면 0.0초), 슬라이드 71은 실습 실측 0.202/0.204, 0.216/0.214, 0.012초를 보입니다.

### 슬라이드에서 고쳐 읽을 곳

- 슬라이드 104 "WARN 이 3줄뿐인 이유: 11.8V 아래는 5번 불렸지만": 실제로 경고 분기에 들어가는 것은 **7번**입니다(11.72, 11.64, 11.56, 11.48, 11.40, 11.32, 11.24V). 0.5초 제한 때문에 그중 11.72, 11.48, 11.24V 세 줄만 찍힙니다. 슬라이드의 출력 줄과 "26줄 = DEBUG 20 + INFO 1 + WARN 3 + ERROR 2"는 맞습니다. 검산은 23차시 절에 있습니다.
- 슬라이드 3, 9의 "tf2 는 4일차", 슬라이드 102의 "2일차의 MuJoCo": 슬라이드의 날짜 번호입니다. 책으로는 tf2가 6장(수업일 11-20), MuJoCo가 4장(11-18)입니다.
- 슬라이드 109 "복습: 책 5.10 ~ 5.13절": 내려받은 원고 사본에는 5.13절이 없습니다. 로그 수준과 녹화는 슬라이드와 예제 파일로만 공부할 수 있습니다.
- 슬라이드 2의 시간표 표는 pdftotext로 뽑으면 "책 범위" 칸이 한 줄씩 밀려 보입니다. 바르게 읽으면 19차시 = 들어가며~5.2, 20차시 = 5.3, 21차시 = 5.4~5.6, 22차시 = 5.7~5.9, 23차시 = 5.10~5.13입니다(내려받은 원고 사본에는 5.13절이 없습니다).

### 수업 판(커밋 판)과 원고의 차이

학습자가 고친 것은 없습니다. 강사가 원고의 코드를 고쳐 같은 파일 이름으로 넣어 둔 것이 6개 있습니다(슬라이드 111).

| 파일 | 원고의 문제 | 수업 판에서 고친 것 |
|---|---|---|
| `b02_docker_run.sh` | `"$PWD"`는 bash 표기라 PowerShell에서 경로 오류 | `b02_docker_run_windows.ps1`: `"${PWD}:/src"`, cmd 판(`"%cd%:/src"`)도 적음, `--network none` |
| `b23_practice_plot_host.py` | 글꼴 `AppleGothic` 고정이라 Windows에서 한글이 □ | 운영 체제별 글꼴(Windows `Malgun Gothic`, 맥 `AppleGothic`, 그 밖 `NanumGothic`) |
| `b16_sim_time.py` | `import rclpy`만 하고 `rclpy.executors....`를 씀(우연히 동작) | `from rclpy.executors import SingleThreadedExecutor` |
| `모터스위치.py` | 응답이 시간 안에 안 오면 `None.success`에서 `AttributeError` | `미래.done()` 확인, `remove_pending_request`, 다음 요청으로 넘어감 |
| `이동서버.py` | 100걸음을 다 써도 `succeed()` | `허용_오차 = 0.01` 안에 들어온 경우만 `succeed()`, 아니면 `abort()` |
| `이동클라이언트.py` | `wait_for_server`의 결과를 무시해서 서버가 없으면 영영 기다림 | `False`면 `RuntimeError`, `STATUS_ABORTED`일 때 "실패" 출력 |

그 밖에 수업 판에만 있는 것: `점로봇_launch.py`와 `시뮬레이터노드.py`의 `start_wait` 인자(녹화기가 붙을 때까지 첫 걸음을 늦춤), `로그노드.py`, `녹화보기.py`, `b24`~`b26`. 센서·판단·시뮬레이터 노드 파일에는 `if __name__ == "__main__":`이 없습니다. 일부러 그렇게 만든 설계입니다. 패키지로 빌드해 launch로만 띄우기 때문입니다.

### 영어 이름 대응표 (다음 단계의 영문 코드용)

ROS 안의 이름(노드, 토픽, 서비스, 파라미터, 패키지)은 원래 영어이니 그대로 둡니다. 바꿀 것은 파일 이름과 파이썬 식별자, 출력 문자열입니다.

| 한글 파일 | 영문 파일 제안 | 주요 식별자 |
|---|---|---|
| `첫노드.py` | `first_node.py` | `첫노드` → `FirstNode`, `박자` → `beat`, `박자_세기` → `count_beat`, `타이머` → `timer` |
| `배터리발행.py` | `battery_publisher.py` | `배터리발행` → `BatteryPublisher`, `발행자` → `publisher`, `보낸_수` → `sent_count`, `보내기` → `send` |
| `배터리구독.py` | `battery_monitor.py` | `배터리감시` → `BatteryMonitor`, `경고_전압` → `WARN_VOLTAGE`, `받기` → `on_voltage` |
| `정수발행.py` | `int_field_publish.py` | `노드`, `발행자`, `속도` → `node`, `publisher`, `velocity` |
| `모터서버.py` | `motor_server.py` | `모터드라이버` → `MotorDriver`, `켜짐` → `enabled`, `요청_처리` → `handle_request` |
| `모터스위치.py` | `motor_switch.py` | `클라이언트` → `client`, `켜기` → `enable`, `미래` → `future`, `응답` → `response` |
| `속도제한노드.py` | `speed_limiter.py` | `속도제한` → `SpeedLimiter`, `안전_한계` → `SAFETY_LIMIT`, `바꾸기_전_검사` → `validate_parameters`, `바뀔_것들` → `params` |
| `b15_executor.py` | 같음 | `한몸로봇` → `OneBodyRobot`, `무리_나누기` → `split_groups`, `모터_무리` → `motor_group`, `카메라_무리` → `camera_group`, `모터_시각들` → `motor_times`, `재기` → `measure` |
| `이동서버.py` | `move_server.py` | `이동서버` → `MoveServer`, `목표_검사` → `check_goal`, `실행` → `execute`, `목표_핸들` → `goal_handle`, `주기, 이득` → `PERIOD, GAIN`, `최대_거리` → `MAX_DISTANCE`, `허용_오차` → `TOLERANCE`, `남은` → `remaining` |
| `이동클라이언트.py` | `move_client.py` | `보내기` → `send_goal`, `취소_시점` → `cancel_after`, `피드백_수` → `feedback_count`, `피드백_받기` → `on_feedback`, `결과_미래` → `result_future` |
| `배터리_launch.py` | `battery_launch.py` | `노드들` → `nodes`, `로봇` → `robot` |
| `점로봇.py` (1장 사본) | `pointbot.py` | `최대_속도` → `MAX_SPEED`, `속도_제한` → `limit_speed`, `움직이기` → `move`, `위치_재기` → `measure_position`, `생성기` → `rng`, `미끄러짐` → `slip`, `잡음` → `noise` |
| `센서노드.py` | `sensor_node.py` | `위치센서` → `PositionSensor`, `재기` → `measure`, `씨앗` → `seed` |
| `판단노드.py` | `judge_node.py` | `판단` → `Judge`, `판단하기` → `decide`, `잰` → `measured` |
| `시뮬레이터노드.py` | `simulator_node.py` | `시뮬레이터` → `Simulator`, `지금_시각` → `now_ns`, `위치_알리기` → `publish_position`, `멈췄으면_다시_알리기` → `republish_if_stalled`, `명령_받기` → `on_command`, `끝내기` → `finish`, `시작_대기` → `start_wait`, `경로` → `path` |
| `점로봇_launch.py` | `point_robot_launch.py` | `실수_인자` → `float_arg` |
| `로그노드.py` | `log_node.py` | `배터리로그` → `BatteryLogger`, `시작_전압` → `START_VOLTAGE`, `줄어듦` → `DROP_PER_READING`, `위험_전압` → `CRITICAL_VOLTAGE`, `잴_횟수` → `READINGS`, `경고_간격` → `WARN_INTERVAL` |
| `녹화보기.py` | `bag_view.py` | `읽기` → `read_bag`, `로그_보기` → `show_logs`, `명령들` → `commands`, `비교` → `compare`, 명령 인자 `로그`/`비교` → `logs`/`compare` |
| `책환경.sh` | `book_env.sh` | 함수 `뒤에서` → `run_bg` |
| `패키지만들기.sh` | `make_package.sh` | 함수 `패키지_만들기` → `make_package` |
| `인터페이스패키지.sh` | `interface_package.sh` | (식별자는 이미 영어) |
| `보충/록스텝_재현.py` | `extra/lockstep_replay.py` | |
| `보충/보충_계산.py` | `extra/extra_calcs.py` | `p제어_오차` → `p_control_error`, `p제어_성격` → `p_control_character`, `float32_보내기` → `float32_round_trip`, `executor_흉내` → `executor_sim` |

주의할 점 두 가지입니다. 첫째, 패키지 `point_robot` 안에 1장 모듈을 넣으므로 `from point_robot.점로봇 import 움직이기`가 영문판에서는 `from point_robot.pointbot import move`가 됩니다. 패키지 이름과 모듈 이름을 같게(`point_robot.point_robot`) 하면 헷갈리니 피하는 편이 낫습니다. 둘째, 셸 스크립트 안의 `/tmp/구독.txt`, `/tmp/녹화` 같은 한글 경로도 영어로 바꿉니다(`/tmp/monitor.txt`, `/tmp/bag_run`).

### 공통 기호

| 기호 | 뜻 | 단위 |
|---|---|---|
| $T$ | 한 주기(한 걸음)의 길이. 점 로봇은 0.1 | s |
| $f = 1/T$ | 1초에 몇 번 | Hz |
| $K$ | 비례 제어 이득(gain). 남은 거리 1m당 낼 속도 | 1/s |
| $e_k$ | $k$번째 걸음에서 목표까지 남은 거리(오차) | m |
| $v_{\max}$ | 최대 속도 0.5 | m/s |
| $r = 1 - KT$ | 한 걸음마다 오차에 곱해지는 수(공비) | 없음 |
| $t$, $\Delta t$ | 시각(Time), 시간 간격(Duration) | s |

### 슬라이드 쪽수와 원고 위치 한눈에 보기

| 차시 | 슬라이드 | 원고 | 주요 예제 |
|---|---|---|---|
| 19 | 4~23 | 들어가며, 5.1, 5.2 | b01, b02, b03, first_node.py, book_env.sh, b04 |
| 20 | 24~44 | 5.3 | b05, b06, int_field_publish.py(b07), battery_publisher·battery_monitor(b08), b09, b10 |
| 21 | 45~65 | 5.4, 5.5, 5.6 | b11, b12, motor_server·motor_switch(b13), speed_limiter(b14) |
| 22 | 66~90 | 5.7, 5.8, 5.9 | b15, b17, b16, make_package(b18), interface_package·move_server·move_client(b19) |
| 23 | 91~109 | 5.10, 5.11 (+ 슬라이드에만 있는 로그·녹화) | battery_launch(b20), sensor_node·judge_node·simulator_node, point_robot_launch(b21, b22), b23, log_node(b24), b25, b26 |
| 정리 | 110~114 | 5.12 | 부록 A(달라진 곳), B(보충 예제), C(용어 사전) |

---

## 19차시: 왜 나누나, 그리고 첫 번째 노드 (슬라이드 4~23, 원고 들어가며 · 5.1 · 5.2)

### 이 차시가 푸는 문제

1장의 점 로봇은 고리(loop) 하나가 감지, 판단, 행동을 차례로 했습니다. 진짜 로봇에서는 감지에 무거운 계산(카메라 사진에서 물체 찾기)이 들어가고, 행동에는 0.01초마다 꼬박꼬박 모터 명령을 보내는 일이 들어갑니다. 이 둘을 한 고리에 넣으면 두 가지 문제가 생깁니다. 이 차시는 그 문제를 숫자로 보이고, 해결책인 "역할별 프로그램(노드)과 메시지"를 소개하고, ROS 2 환경을 Docker로 띄워 첫 노드를 돌립니다.

### 들어가며: 한 고리에 다 넣으면 (슬라이드 5~7, `b01_one_program.py`)

프로그램은 진짜로 기다리지 않습니다. 사진 한 장 처리에 걸리는 시간(0.05초)만큼 `t` 변수를 앞으로 돌려 흉내를 냅니다. 4번째 사진에서는 일부러 `ValueError`를 냅니다.

직접 돌린 출력입니다(슬라이드 5, 원고와 같음).

```text
0.20초: 4번째 사진이 깨져 있다 → 프로그램 전체가 멈췄다
모터 명령을 보낸 시각: [0.05, 0.1, 0.15]
명령 사이 간격: [0.05, 0.05] (보내야 하는 간격은 0.01초)
```

슬라이드가 건너뛴 계산을 적으면 이렇습니다.

- 한 바퀴의 길이는 고리 안의 일을 모두 더한 시간입니다. 모터 명령은 한 바퀴에 한 번, 사진 처리가 끝난 뒤에 나가므로 명령 간격이 곧 한 바퀴의 길이입니다(슬라이드 6 "한 바퀴 시간이 곧 명령 간격"). 이 흉내에서 시간을 쓰는 일은 사진 처리뿐이라 명령 간격 = 사진 처리 시간입니다.
  $$T_{\text{명령}} = T_{\text{카메라}} = 0.05\ \text{s} \quad\Rightarrow\quad f_{\text{명령}} = \frac{1}{0.05} = 20\ \text{Hz}$$
  모터가 필요로 하는 것은 $f = 1/0.01 = 100\ \text{Hz}$입니다. 다섯 배 느립니다. 이렇게 가장 느린 단계가 전체 속도를 묶는 곳을 병목(bottleneck)이라고 합니다.
- 멈춘 시각: $k$번째 사진 처리가 끝나는 시각은 $t_k = k \cdot T_{\text{카메라}}$입니다. 4번째 사진에서 오류가 나므로 $t_4 = 4 \times 0.05 = 0.20$초에 멈춥니다. 그 전에 명령은 $t_1, t_2, t_3$ 세 번만 나갔습니다.
- 오류 하나가 전체를 멈춘 이유: `raise`가 `for` 고리 전체를 빠져나와 `except`로 갑니다. 카메라 쪽 오류인데 모터 명령까지 끊깁니다. 달리던 로봇이라면 멈출 명령조차 못 보냅니다.

세 번째 문제도 있습니다(원고 들어가며). 라이다 회사의 드라이버, 남이 짠 경로 계획, 내 판단 코드를 한 프로그램에 섞으려면 서로의 속까지 알아야 합니다.

해결책: 일을 역할별로 나눠 따로 도는 프로그램(노드)으로 만들고, 프로그램끼리 메시지를 주고받게 합니다(슬라이드 7, 8). 그러면 두 가지가 풀립니다.

- 주기 분리: 모터 노드는 자기 주기(0.01초)대로 돌다가 카메라 소식이 오면 반영합니다.
- 고장 격리: 카메라 노드가 죽어도 모터 노드는 살아서 로봇을 세울 수 있습니다.

비유는 라디오 방송입니다. 방송국(발행자)은 누가 듣는지 모르고 정해진 주파수(토픽 이름)로 내보내고, 라디오(구독자)는 주파수만 맞추면 듣습니다. 다른 점이 하나 있습니다. 토픽은 이름에 더해 **메시지 타입**까지 같아야 이어집니다.

> 직접 실행 2번(슬라이드 21): `CAMERA_PROCESS_TIME`을 0.02로 바꾸면? 검산 결과 0.08초에 멈추고, 명령은 [0.02, 0.04, 0.06]에 나가며 간격은 0.02초입니다. 여전히 0.01초를 못 지킵니다. 사진 처리가 0.01초 이하로 줄지 않는 한 한 고리 구조로는 풀리지 않습니다. 0.01로 바꾸면 명령이 [0.01, 0.02, 0.03]에 나가고 간격이 0.01초로 필요한 간격과 같아집니다(2026-12-08 영문판 사본으로 확인). 고리 안에 시간을 쓰는 일이 더 있으면 그 시간까지 모두 더한 한 바퀴가 0.01초 이하여야 합니다.

### 5.1 ROS 2는 무엇인가 (슬라이드 9~11)

ROS(Robot Operating System)는 이름과 달리 윈도우나 리눅스 같은 운영 체제(OS)가 아닙니다. 리눅스(주로 우분투) 위에서 도는 프로그램과 라이브러리의 묶음이고, 세 가지를 줍니다.

1. 통신: 노드끼리 주고받는 방법. 토픽(topic), 서비스(service), 액션(action), 파라미터(parameter)
2. 도구: `ros2` 명령, 여러 노드를 한 번에 띄우는 launch, 빌드 도구 colcon, 녹화 도구 `ros2 bag`, 시각화 도구 RViz
3. 생태계: 센서 드라이버, 좌표 변환(tf2), 경로 계획, 팔 제어처럼 남이 만들어 공개한 패키지

파이썬 노드는 rclpy(ROS Client Library for Python), C++ 노드는 rclcpp로 만듭니다. 두 언어의 노드도 같은 토픽으로 대화합니다. 이름의 2는 통신부터 새로 설계한 두 번째 판이라는 뜻이고, ROS 1의 마지막 판 Noetic은 2025년 5월에 지원이 끝났습니다.

배포판(distribution)은 해마다 5월에 나오고, 짝수 해 판이 오래 지원하는 LTS(Long Term Support, 5년)입니다. 이름은 알파벳 순서의 형용사 + 거북 이름입니다(슬라이드 11).

| 배포판 | 나온 때 | 지원 | 우분투 |
|---|---|---|---|
| Humble Hawksbill | 2022년 5월 | LTS (2027년 5월까지) | 22.04 |
| Jazzy Jalisco | 2024년 5월 | LTS (2029년 5월까지) | 24.04 |
| Kilted Kaiju | 2025년 5월 | 짧은 지원 | 24.04 |
| Lyrical Luth | 2026년 5월 | LTS (2031년 5월까지) | 26.04 |

수업은 Lyrical Luth(우분투 26.04, 파이썬 3.14)를 씁니다. 판마다 작은 차이가 있습니다. 예를 들어 로거의 `warn`이 사라지고 `warning`만 남았습니다. 인터넷 예제가 안 돌면 검색하기 전에 `echo $ROS_DISTRO`로 배포판부터 확인합니다.

### 5.1 내부 층과 DDS (슬라이드 10, 12, 13)

메시지는 층을 따라 내려가며 전송됩니다(슬라이드 10).

```text
내 노드 (first_node.py, battery_publisher.py ...)
  rclpy (파이썬) / rclcpp (C++)      ← 얇은 언어별 껍질
  rcl   (공통 C 라이브러리: 이름 검사, 파라미터, 시간)
  RMW   (ROS MiddleWare, 어댑터: rmw_fastrtps_cpp)
  DDS   (Data Distribution Service 구현: Fast DDS 등)
네트워크 (같은 컴퓨터 또는 다른 컴퓨터)
```

왜 층으로 나눴을까요. 파이썬 노드와 C++ 노드가 같은 rcl을 쓰니 서로 대화할 수 있고, RMW가 어댑터라서 DDS 구현(Fast DDS, Cyclone DDS, Connext DDS)을 바꿔 끼울 수 있습니다. 이 층 그림은 20차시의 함정("실수 칸에 넣은 정수 1을 보낼 때 C 층이 발견한다")을 이해하는 열쇠이기도 합니다.

DDS는 받을 노드를 찾아 메시지를 나르는 통신 표준입니다. 하는 일은 넷입니다(슬라이드 12).

| 하는 일 | 뜻 | 다시 나오는 곳 |
|---|---|---|
| 디스커버리(discovery) | 누가 어떤 토픽을 보내고 받는지 자동으로 알아낸다 | 슬라이드 13 |
| 전달 | 메시지를 바이트로 바꿔 맞는 구독자에게 보낸다 | 20차시 전달 과정 |
| QoS | 재전송, 보관 개수, 늦게 온 쪽 처리 | 21차시 |
| 도메인 | `ROS_DOMAIN_ID`가 같은 노드끼리만 보인다 | 슬라이드 13 |

ROS 1에는 `roscore`라는 중앙 관리 프로그램이 있어서 모든 노드가 여기에 등록하고 서로를 물어봤습니다. `roscore`가 죽으면 새 연결을 못 만들었습니다. ROS 2에는 중앙이 없습니다. 디스커버리 순서는 이렇습니다(슬라이드 13).

1. 발행 노드가 시작하며 "나는 `/battery_voltage`를 `Float32`로 보낸다"고 알립니다.
2. 구독 노드가 시작하며 "나는 `/battery_voltage`를 `Float32`로 받는다"고 알립니다.
3. 서로의 이름, 타입, QoS를 비교해 맞는 짝을 찾습니다.
4. 그 뒤 메시지는 두 노드 사이로 바로 갑니다.

그래서 어느 노드가 먼저 떠도 됩니다. 같은 네트워크면 다른 컴퓨터의 노드도, 한 컴퓨터의 다른 Docker 컨테이너의 노드도 보입니다. 강의실에서 남의 노드와 섞이지 않게 하려면 `ROS_DOMAIN_ID`에 다른 번호(기본 0)를 주거나 `docker run`에 `--network none`을 붙입니다. 수업 판 `b02_docker_run_windows.ps1`은 `--network none`을 씁니다.

### 5.1 Docker로 Lyrical 띄우기 (슬라이드 14~17, `b02`, `b03`)

Docker 용어부터 정리합니다(슬라이드 14, 15).

- 이미지(image): 컨테이너를 만드는 읽기 전용 틀. 설계도는 `examples/vol3/ros/Dockerfile`이고, 만든 이미지 `python-book-ros:lyrical`은 3.17GB입니다.
- 컨테이너(container): 이미지로 찍어 낸 실행 중인 격리된 리눅스 상자.
- `-v "${PWD}:/src"`: 내 PC의 장 폴더를 컨테이너 안 `/src`로 연결합니다. 양쪽에 같은 파일이 보입니다.
- `-w /src`: 그 폴더에서 시작합니다. `-it`: 키보드로 명령하는 대화형 셸. `--rm`: 나오면 컨테이너를 지웁니다.

Dockerfile은 공식 이미지 `ros:lyrical-ros-base`에서 출발해 NumPy, SciPy와 6장에서 쓸 패키지(robot-state-publisher, joint-state-publisher, tf2-ros-py, xacro, urdfdom-py)를 더 깔고, 모든 셸이 `source /opt/ros/lyrical/setup.bash`를 하게 합니다.

Windows에서의 순서(슬라이드 15)입니다.

1. Docker Desktop 켜기. 창 왼쪽 아래에 Engine running이 보이면 됩니다.
2. `cd examples\vol3` 후 `docker build -t python-book-ros:lyrical ros` (처음 한 번, 몇 분). 마지막 줄에 `naming to ...:lyrical`.
3. `cd 05-ros2-basics`
4. `docker run -it --rm -v "${PWD}:/src" -w /src python-book-ros:lyrical` (PowerShell). 명령 프롬프트(cmd)라면 `"%cd%:/src"`.
5. 컨테이너 안에서 `bash b03_env_check.sh`.

어디서 무엇을 하는지가 헷갈리기 쉽습니다(슬라이드 16).

| 하는 일 | 어디서 | 이유 |
|---|---|---|
| 코드 편집 (VS Code 등) | Windows | `-v`로 Windows 폴더 = 컨테이너 `/src` |
| 노드 실행 `python3 /src/...py` | 컨테이너 | rclpy는 컨테이너에만 설치됨 |
| `ros2` 명령, `colcon build` | 컨테이너 | ROS 2 도구 |
| 그래프 그리기(b23) | Windows | matplotlib은 Windows 쪽 uv 환경에 있음 |
| ROS 없는 예제(b01, 보충) | 어디서나 | 보통 파이썬 |

터미널을 하나 더 쓰려면 `docker ps`로 컨테이너 이름을 보고 `docker exec -it <이름> bash`로 **같은** 컨테이너에 들어갑니다. `docker run`을 또 하면 별개의 컨테이너가 생겨서 앞 컨테이너의 `/tmp/ws` 빌드 결과가 안 보입니다. `--rm`이라 컨테이너를 닫으면 `/src` 밖(`/tmp/ws` 등)에 만든 것은 사라지고 `/src` 안 파일만 Windows에 남습니다.

환경 확인(b03) 출력입니다(원고에서 옮김. 슬라이드 17은 패키지 수 199). 2026-12-02에 수업 컨테이너에서 돌린 영문판도 패키지 수가 199개입니다.

```text
ROS 2 배포판: lyrical
Python 3.14.4
통신 미들웨어: rmw_fastrtps_cpp
설치된 패키지 수: 197
```

컨테이너 안의 파이썬(3.14.4)과 NumPy(우분투가 준 2.3)는 Windows uv 환경과 **다른 파이썬**입니다. 1~4장 환경에서 깐 패키지는 컨테이너에 없습니다.

### 5.2 노드와 콜백 (슬라이드 18, 19, `first_node.py`)

노드는 한 가지 일을 맡은 일꾼입니다. 일꾼이 하는 일은 대개 둘입니다. 정해진 박자마다 무언가를 하거나(센서 읽기, 모터 명령), 소식이 오면 반응합니다(메시지 처리). 두 경우 모두 "이때가 되면 이 함수를 불러 줘"라고 맡겨 두는데, 맡겨 둔 함수를 콜백(callback)이라고 합니다. 비유는 식당 진동벨입니다. 주문해 두고(콜백 등록) 자리에서 기다리면(spin) 음식이 나왔을 때 벨이 울립니다(콜백 호출). spin을 하지 않으면 벨을 두고 나간 셈이라 콜백이 불리지 않습니다.

`first_node.py`의 뼈대입니다.

```python
class FirstNode(Node):
    def __init__(self):
        super().__init__("first_node")                      # the name used inside ROS
        self.beat = 0
        self.timer = self.create_timer(0.5, self.count_beat)  # call count_beat every 0.5 s
        self.get_logger().info("Node started")

    def count_beat(self) -> None:
        self.beat += 1
        self.get_logger().info(f"Beat {self.beat}")
        if self.beat == 3:                                   # the book counts only three beats, then stops
            self.get_logger().info("Counted three beats, so stopping")
            rclpy.shutdown()


def main() -> None:
    try:
        with rclpy.init():            # set up ROS 2 communication; clean up when leaving the block
            node = FirstNode()
            rclpy.spin(node)          # wait, calling a callback whenever a timer fires or a message arrives
    except (KeyboardInterrupt, ExternalShutdownException):
        pass                          # treat Ctrl+C or a shutdown request from outside as a normal exit
```

실행 흐름을 시간 순서로 적으면 이렇습니다(슬라이드 19).

1. `rclpy.init()`: 통신을 준비합니다. `with`를 나가면 정리합니다.
2. `FirstNode()`: `__init__`이 돌며 노드 이름을 붙이고 타이머를 등록하고 "노드를 시작했다"를 찍습니다(0.0초).
3. `rclpy.spin(node)`: 기다리다가 0.5초, 1.0초, 1.5초에 `count_beat`를 부릅니다.
4. 1.5초의 세 번째 박자에서 `rclpy.shutdown()`이 불리면 spin이 끝나고 `ExternalShutdownException`이 나는데, `except`가 정상 종료로 받습니다.

`main` 함수를 따로 둔 이유는 22차시 패키지에서 나옵니다. `setup.py`의 `entry_points`가 "모듈:main"을 실행 파일로 등록합니다.

> 원고의 Q: `while True:`로 직접 고리를 돌리면 안 되나요? 타이머 하나뿐이면 됩니다. 노드는 보통 타이머 여러 개와 메시지 여러 종류를 동시에 기다리고, spin은 할 일이 생긴 콜백만 골라 불러 줍니다. 이 일을 직접 짜기는 어렵습니다.

### 5.2 실행과 로그 (슬라이드 20, `book_env.sh`, `b04_run_first.sh`)

`book_env.sh`는 책의 출력이 매번 같도록 하는 설정입니다.

- `RCUTILS_CONSOLE_OUTPUT_FORMAT="[{severity}] [{name}]: {message}"`: 원래 로그는 `[INFO] [1792723499.124885630] [first_node]: ...`처럼 1970년부터 센 초를 찍어 실행마다 달라집니다. 이 시각을 뺍니다.
- `RCUTILS_LOGGING_USE_STDOUT=1`, `PYTHONUNBUFFERED=1`: 로그를 print와 같은 표준 출력으로 보내고 바로 내보내서 순서가 섞이지 않게 합니다.
- `run_bg` 함수: 명령을 백그라운드로 띄웁니다. 스크립트 속 백그라운드 작업은 Ctrl+C 신호(SIGINT)를 무시하도록 되어 있어서, 그 설정을 풀고 띄워야 나중에 `kill -INT %1`로 Ctrl+C를 누른 것처럼 끝낼 수 있습니다. 이 파일에 정의된 함수라서 `source`한 셸에서만 씁니다(리눅스 기본 명령에는 없음).

출력(원고와 슬라이드 20, 0.5초 간격):

```text
[INFO] [first_node]: 노드를 시작했다
[INFO] [first_node]: 1번째 박자
[INFO] [first_node]: 2번째 박자
[INFO] [first_node]: 3번째 박자
[INFO] [first_node]: 세 박자를 셌으니 끝낸다
```

로그 한 줄은 `[수준] [노드 이름]: 내용`입니다. 로그 수준은 DEBUG < INFO < WARN < ERROR < FATAL이고 기본은 INFO 이상만 보입니다(23차시에서 다시 봄).

> 직접 실행 3번(슬라이드 21): 0.2초마다, 다섯 번 세고 끝나게 고치면 로그는 몇 줄? `create_timer(0.2, ...)`, `if self.beat == 5:`로 고치면 시작 1줄 + 박자 5줄 + 끝 1줄 = 7줄입니다(코드를 읽고 센 값. 2026-12-02 컨테이너에서 돌려도 7줄). 일찍 끝낸 사람 과제처럼 `warning`으로 바꾸면 그 줄들이 `[WARN]`으로 찍힙니다.

### 확인 문제 (슬라이드 22)

"ROS 2에 대한 설명으로 맞는 것은?" 가) 윈도우를 대신하는 로봇용 운영 체제다, 나) 중앙 관리 프로그램이 죽으면 새 연결을 못 만든다, 다) 파이썬 노드와 C++ 노드가 같은 토픽으로 대화할 수 있다, 라) spin은 콜백을 한 번 부르고 바로 끝난다. 답과 풀이는 맨 끝 "스스로 점검 문제 답"에 있습니다.

### 자주 하는 실수 (19차시)

- Windows PowerShell에서 원고의 `"$PWD":/src`를 그대로 씀 → 경로 오류. `"${PWD}:/src"`를 씁니다.
- `docker run`을 두 번 해서 컨테이너가 둘이 됨 → 두 번째 터미널은 `docker exec`로 엽니다.
- Windows 파이썬으로 `python first_node.py` 실행 → `ModuleNotFoundError: rclpy`. rclpy는 컨테이너에만 있습니다.
- `rclpy.spin`을 빼먹음 → 타이머를 만들어도 콜백이 한 번도 불리지 않습니다.
- `/src` 밖에 만든 파일을 찾음 → `--rm` 컨테이너를 닫으면 사라집니다.

### 맞는 위키백과 문서

Robot Operating System, Data Distribution Service, Publish–subscribe pattern, Docker (software), Callback (computer programming), Middleware.

---

## 20차시: 토픽, 발행하고 구독하기 (슬라이드 24~44, 원고 5.3)

### 이 차시가 푸는 문제

노드 둘을 토픽으로 잇습니다. 메시지 타입을 읽고 칸을 채우는 법, 발행 노드와 구독 노드를 만드는 법, 이름 규칙, 그리고 "메시지가 안 온다"를 진단하는 `ros2` 명령줄 도구를 익힙니다. 함정 두 개(실수 칸에 정수, Float32 반올림)를 숫자로 봅니다.

### 5.3 토픽이란 (슬라이드 25, 26)

토픽은 이름과 메시지 타입이 정해진 노드 사이의 통로입니다. 성질은 셋입니다.

| 특징 | 뜻 | 그래서 |
|---|---|---|
| 한 방향, 계속 | 보내기만 하고 답을 기다리지 않는다 | 센서 값, 속도 명령에 쓴다 |
| 서로 모름 | 토픽만 알고 상대 노드는 모른다 | 노드를 붙이고 떼도 상대 코드는 그대로 (느슨한 연결, loose coupling) |
| 몇 대 몇 | 발행자와 구독자가 몇 개든 붙는다 (1:N, N:1, N:M) | 모니터와 기록 노드가 같은 전압을 받는다 |

연결 조건은 토픽 이름과 메시지 타입 두 가지가 같은 것입니다. 21차시에 QoS 조건이 하나 더 붙습니다.

### 5.3 메시지 타입 살펴보기 (슬라이드 27, 28, `b05_interface_show.sh`)

메시지 타입 이름은 `패키지/msg/타입` 모양입니다. `ros2 interface show`로 칸을 봅니다(원고 출력).

```text
## std_msgs/msg/Float32
float32 data
## geometry_msgs/msg/Twist
Vector3  linear
	float64 x
	float64 y
	float64 z
Vector3  angular
	float64 x
	float64 y
	float64 z
## geometry_msgs/msg/PointStamped
std_msgs/Header header
	builtin_interfaces/Time stamp
		int32 sec
		uint32 nanosec
	string frame_id
Point point
	float64 x
	float64 y
	float64 z
```

- `Float32`: 실수 하나. 주석에 "Foxy부터 사용 중지 예정(deprecated), 뜻이 드러나는 메시지를 만들어 쓰라"고 적혀 있습니다. 실수 하나로는 전압인지 온도인지 모르니까요. 실제 배터리는 `sensor_msgs/msg/BatteryState`를 씁니다.
- `Twist`: 속도 명령. `linear`(m/s)와 `angular`(rad/s)가 각각 `Vector3`입니다. 칸 안에 또 다른 타입이 들어갑니다.
- `PointStamped`: 점 하나에 머리말(`header`)이 붙은 것. 머리말은 언제 잰 값인지(`stamp`)와 어느 좌표계로 잰 값인지(`frame_id`)를 담습니다. 이름 끝이 `Stamped`면 모두 이 머리말이 있습니다. 2장의 "이름에 기준을 적는 습관"을 메시지에 적어 보내는 셈입니다.

Twist의 방향 약속(REP 103, 슬라이드 28)은 2장 몸 좌표와 같습니다. x 앞, y 왼쪽, z 위(오른손 법칙). `linear.x > 0`은 앞으로, `angular.z > 0`은 위에서 볼 때 반시계 회전입니다. 1 rad ≈ 57.3°이니 `angular.z = 0.5`는 1초에 약 28.6°를 돕니다. 바퀴 둘 달린 로봇은 옆으로 못 가니 `linear.x`와 `angular.z`만 쓰고, 23차시 점 로봇은 옆으로도 가서 `linear.y`까지 씁니다.

### 5.3 파이썬에서 메시지 다루기 (슬라이드 29, `b06_msg_python.py`)

빈 메시지는 모든 칸이 0으로 시작하고, 점(`.`)으로 안쪽 칸까지 찾아 넣습니다. 만들면서 `Point(x=2.0, y=1.0)`처럼 채울 수도 있습니다. 원고 출력입니다. 2026-12-02 컨테이너 실행도 같습니다.

```text
geometry_msgs.msg.Twist(linear=geometry_msgs.msg.Vector3(x=0.3, y=0.0, z=0.0), angular=geometry_msgs.msg.Vector3(x=0.0, y=0.0, z=0.5))
칸과 타입: {'linear': 'geometry_msgs/Vector3', 'angular': 'geometry_msgs/Vector3'}
geometry_msgs.msg.Point(x=2.0, y=1.0, z=0.0)
파이썬 안에서: 12.4
```

마지막 줄이 중요합니다. `Float32(data=12.4)`인데 파이썬 안에서는 12.4 그대로입니다. 32비트로 바뀌는 것은 **보낼 때**입니다.

### 5.3 실수 칸에 정수 1 (슬라이드 30, 31, `int_field_publish.py`, `b07_msg_int.sh`)

`velocity.linear.x = 1`(정수)을 넣고 발행합니다. 원고와 슬라이드의 출력입니다.

```text
## 그냥 실행
넣기는 됐다: 1
Assertion `PyFloat_Check(field)' failed.
프로세스가 끝난 상태: 134
## 칸 검사를 켜고 실행
AssertionError: The 'x' field must be of type 'float'
```

무슨 일이 일어났는지 메시지가 가는 네 단계로 보면 분명합니다(슬라이드 31).

1. 파이썬 객체에 값 넣기: 기본은 검사하지 않습니다(빠르게 하려고).
2. `publish()`: rclpy가 C 층으로 넘깁니다.
3. 직렬화(serialization, 객체를 바이트 줄로 바꾸기): C 코드가 `PyFloat_Check`로 실수인지 확인하다 실패하고 `abort()`로 프로세스를 끝냅니다.
4. DDS로 전송: 도달하지 못합니다.

끝난 상태 134의 뜻: 셸은 신호로 죽은 프로세스의 상태를 $128 + \text{신호 번호}$로 알려 줍니다. `abort()`는 SIGABRT(6번)를 보내므로 $128 + 6 = 134$입니다. C 층이 프로세스를 바로 끝내므로 `try`로 잡을 수 없고, "발행도 됐다"는 끝내 찍히지 않습니다.

해결: 실수 칸에는 늘 `1.0`처럼 소수점을 찍고, 계산 결과는 `float(...)`로 감쌉니다(23차시 판단 노드가 NumPy 값을 `float()`로 감싸는 이유). 개발할 때는 `ROS_PYTHON_CHECK_FIELDS=1`을 켜 두면 1단계에서 바로 파이썬 예외(`AssertionError`)로 알려 줍니다.

### 5.3 Float32 반올림 (슬라이드 32, `extra/extra_calcs.py`)

`ros2 topic echo`로 12.4를 엿보면 `12.399999618530273`이 찍힙니다. 슬라이드가 건너뛴 단계를 채웁니다.

1. 12.4를 2진수로 바꿉니다. 정수부 $12 = 1100_2$. 소수부 0.4는 2를 곱해 정수부를 떼는 일을 되풀이합니다: $0.4 \to 0.8 (0) \to 1.6 (1) \to 1.2 (1) \to 0.4 (0) \to \dots$ 그래서 $0.4 = 0.\overline{0110}_2$로 끝없이 반복됩니다.
2. 정규화합니다: $12.4 = 1100.0110\,0110\dots_2 = 1.1000110\,0110\dots_2 \times 2^3 = 1.55 \times 2^3$.
3. float32는 부호 1비트, 지수 8비트, 가수 23비트입니다. 지수가 3인 구간에서 표현할 수 있는 이웃한 두 수의 간격(눈금 간격)은
   $$\Delta = 2^{3} \times 2^{-23} = 2^{-20} \approx 9.54 \times 10^{-7}$$
   가장 가까운 눈금으로 반올림하므로 최대 오차는 $\Delta/2 \approx 4.77 \times 10^{-7}$입니다.
4. 검산(직접 실행, `struct`로 32비트 왕복):

```text
12.4 -> 12.399999618530273  error -3.81e-07
12.1 -> 12.100000381469727  error +3.81e-07
12.0 -> 12.0  error +0.00e+00
12.5 -> 12.5  error +0.00e+00
```

12.0과 12.5는 2진수로 끝나서($12.5 = 1100.1_2$) 오차가 없습니다. 유효숫자로 말하면 float32는 약 7자리($2^{-23} \approx 1.2\times10^{-7}$), float64는 약 16자리($2^{-52} \approx 2.2\times10^{-16}$)입니다. 소수 7자리까지 안 쓰면 Float32로 충분하고, 정밀도가 중요하면 `Float64`를 씁니다.

### 5.3 발행자와 구독자 (슬라이드 33~37, `battery_publisher.py`, `battery_monitor.py`, `b08_battery_pubsub.sh`)

발행 노드는 `create_publisher(Float32, "battery_voltage", 10)`로 발행자를 만들고(타입, 토픽 이름, 큐 깊이), 0.2초 타이머 콜백에서 `publish`합니다. 전압은 $12.5 - 0.2 \times \text{보낸 수}$로 12.5, 12.3, 12.1, 11.9, 11.7V를 냅니다. `get_subscription_count() == 0`이면 기다리는 줄은 책 전용 장치입니다. 듣는 이가 없을 때 보낸 메시지는 그냥 사라지므로, 책의 결과가 매번 같도록 구독자가 생길 때까지 기다립니다. 진짜 센서 노드는 그냥 보냅니다.

구독 노드는 `create_subscription(Float32, "battery_voltage", self.on_voltage, 10)`으로 같은 타입, 같은 토픽에 콜백을 맡깁니다. 구독 콜백은 받은 메시지 객체 하나를 인자로 받습니다. 12.0V보다 낮으면 `warning`으로 남깁니다.

메시지 하나가 가는 길(슬라이드 36)입니다.

1. 발행 노드의 타이머 콜백이 `Float32(data=12.5)`를 만듭니다.
2. `publish()`가 rclpy에서 C 층(rcl)으로 넘깁니다.
3. 직렬화: 객체 → 바이트, 타입 검사. 정수 1이 여기서 걸립니다.
4. DDS 전송: 이름, 타입, QoS가 맞는 구독자에게만 갑니다. 하나라도 다르면 연결 0개입니다.
5. 구독 쪽 대기열(큐, 깊이 10)에 쌓입니다.
6. 구독 노드의 spin이 콜백 `on_voltage`를 불러야 처리됩니다. spin이 다른 긴 콜백에 묶여 있으면 대기열에서 기다리며 늦어집니다(22차시 Executor).

함께 실행한 출력(원고):

```text
--- 발행 노드 ---
[INFO] [battery_publisher]: 보냄: 12.5V
[INFO] [battery_publisher]: 보냄: 12.3V
[INFO] [battery_publisher]: 보냄: 12.1V
[INFO] [battery_publisher]: 보냄: 11.9V
[INFO] [battery_publisher]: 보냄: 11.7V
--- 구독 노드 ---
[INFO] [battery_monitor]: 받음: 12.5V
[INFO] [battery_monitor]: 받음: 12.3V
[INFO] [battery_monitor]: 받음: 12.1V
[WARN] [battery_monitor]: 받음: 11.9V, 충전이 필요하다
[WARN] [battery_monitor]: 받음: 11.7V, 충전이 필요하다
```

볼 것: 다섯 개를 모두 받았고 12.0V 아래인 11.9V부터 `[WARN]`입니다. 두 노드는 코드 어디에서도 서로를 언급하지 않습니다. 스피커 경고를 더하고 싶으면 구독 노드를 하나 더 만들면 되고 발행 노드는 그대로입니다.

b08 스크립트 읽는 법: `run_bg python3 /src/battery_monitor.py > /tmp/monitor.txt`로 구독 노드를 백그라운드에 띄우고, 발행 노드는 다섯 번 보내면 스스로 끝나고, `sleep 1`로 마지막 메시지가 도착할 시간을 준 뒤 `kill -INT %1 && wait`로 첫 백그라운드 작업에 Ctrl+C를 보냅니다. 직접 할 때는 터미널 둘에서 하나씩 띄우면 됩니다.

### 5.3 이름 규칙과 네임스페이스 (슬라이드 38, 39, `b09_name_rule.py`)

원고 출력:

```text
노드 이름 'battery_monitor': 됨
노드 이름 '배터리감시': 안 됨
노드 이름 'battery-monitor': 안 됨
토픽 이름 'battery_voltage': 됨 → 전체 이름 /battery_voltage
토픽 이름 'robot1/battery_voltage': 됨 → 전체 이름 /robot1/battery_voltage
토픽 이름 '배터리': 안 됨
토픽 이름 '2nd_battery': 안 됨
```

규칙: 노드, 토픽, 서비스, 파라미터 이름에는 영문자(대소문자), 숫자, 밑줄만 씁니다. 한글, 빼기표, 공백은 안 되고 숫자로 시작할 수도 없습니다. 빗금(`/`)으로 겹겹이 나누는 것은 됩니다. 이 책은 파이썬 이름은 한글, ROS 안의 이름은 영어로 지었습니다.

빗금 없이 쓴 이름은 상대 이름이라 노드의 네임스페이스(namespace) 아래에 붙습니다(슬라이드 39). 노드의 네임스페이스가 `/robot2`라면:

| 코드에 쓴 이름 | 종류 | 전체 이름 |
|---|---|---|
| `battery_voltage` | 상대 이름 | `/robot2/battery_voltage` |
| `/battery_voltage` | 절대 이름 | `/battery_voltage` |
| `arm/joint_1` | 겹 이름 | `/robot2/arm/joint_1` |
| `~/status` | 개인 이름(보충) | `/robot2/battery_monitor/status` |

비유: 네임스페이스는 동네, 상대 이름은 번지만, 빗금 시작은 전체 주소입니다. 23차시에 같은 노드를 네임스페이스만 바꿔 로봇 두 대 몫으로 띄울 때 씁니다.

### 5.3 명령줄 도구로 들여다보기 (슬라이드 40, 41, `b10_topic_cli.sh`)

메시지가 안 오면 코드보다 먼저 `ros2` 명령으로 지금 무엇이 떠 있고 무엇이 오가는지 봅니다. 순서는 `node list` → `topic list -t` → `topic info` → `echo` → `hz`입니다.

| 알고 싶은 것 | 명령 | 원고 출력 |
|---|---|---|
| 떠 있는 노드 | `ros2 node list` | `/battery_monitor` |
| 토픽과 타입 | `ros2 topic list -t` | `/battery_voltage [std_msgs/msg/Float32]`, `/parameter_events`, `/rosout` |
| 토픽 하나 자세히 | `ros2 topic info /battery_voltage` (`--verbose`면 QoS까지) | `Publisher count: 1`, `Subscription count: 1` |
| 메시지 엿보기 | `ros2 topic echo --once /battery_voltage` | `data: 12.399999618530273` |
| 1초에 몇 번 | `ros2 topic hz /battery_voltage` | 평균 10Hz |
| 손으로 보내기 | `ros2 topic pub -r 10 /battery_voltage std_msgs/msg/Float32 "{data: 12.4}"` | 1초에 10번 |
| 한 번만 보내기 | `ros2 topic pub --once ... "{data: 11.5}"` | 구독 노드가 `[WARN] ... 11.5V` |

볼 것 넷입니다.

- `ros2 topic pub`도 속으로 `_ros2cli_37` 같은 노드를 만듭니다. 밑줄로 시작하는 이름은 숨은 노드라 목록에 안 나옵니다(`--all`이면 보임).
- 우리가 만들지 않은 `/rosout`(모든 노드의 로그가 모이는 곳)과 `/parameter_events`(파라미터가 바뀐 소식)가 보입니다.
- `echo`의 12.399999618530273은 앞의 Float32 반올림입니다.
- `ros2 daemon start`: 명령줄 도구가 노드 목록을 모아 두는 도우미입니다. 막 띄운 직후 목록이 비어 보일 수 있어 먼저 띄웁니다.

### 직접 실행과 확인 문제 (슬라이드 42, 43)

직접 실행 세 가지의 답은 맨 끝 "스스로 점검 문제 답"에 모았습니다(경고 전압 12.2, Float32/Float64의 12.0과 12.1, 노드 이름 `Robot_1`과 `1robot`). 확인 문제는 "구독 노드에 메시지가 하나도 안 온다. 가장 먼저 확인할 것은?"이고, 답은 `ros2 topic info`의 발행자·구독자 수와 타입입니다. 숫자가 1, 1인데도 안 오면 21차시의 QoS를 봅니다.

### 자주 하는 실수 (20차시)

- 실수 칸에 정수(`= 1`, NumPy 정수) → 발행하는 순간 프로세스가 134로 죽음.
- 토픽 이름 오타, 빗금 유무 차이(`battery_voltage`와 `/robot1/battery_voltage`) → 연결 0개. `topic list`로 전체 이름을 확인합니다.
- 이름은 같은데 타입이 다름(`Float32`와 `Float64`) → 연결되지 않습니다.
- 로거에 `warn` 사용 → Lyrical에서는 없습니다. `warning`을 씁니다.
- 듣는 이가 생기기 전에 보낸 메시지를 기다림 → 기본 QoS(VOLATILE)에서는 그냥 사라집니다.

### 맞는 위키백과 문서

Publish–subscribe pattern, Single-precision floating-point format, IEEE 754, Serialization, Namespace, Exit status.

---

## 21차시: QoS, 서비스, 파라미터 (슬라이드 45~65, 원고 5.4 · 5.5 · 5.6)

### 이 차시가 푸는 문제

20차시의 연결 조건(이름, 타입)을 다 맞췄는데도 메시지가 안 오는 경우가 있습니다. 그 원인인 QoS(Quality of Service, 서비스 품질)를 봅니다. 그리고 토픽으로는 할 수 없는 두 가지, "물어보고 답 듣기"(서비스)와 "코드를 고치지 않고 설정 바꾸기"(파라미터)를 만듭니다.

### 5.4 QoS의 세 정책 (슬라이드 46)

QoS는 토픽마다 정하는 전달 방식입니다. 이 장은 셋을 다룹니다.

| 정책 | 선택지 | 뜻 | 정하는 질문 | 예 |
|---|---|---|---|---|
| 신뢰성(reliability) | `RELIABLE` / `BEST_EFFORT` | 못 받은 메시지를 다시 보낸다 / 보내기만 한다 | 꼭 도착해야 하나? | 모터 멈춤 명령은 RELIABLE, 카메라 30Hz는 BEST_EFFORT |
| 기록 깊이(history depth) | `KEEP_LAST N` | 처리 못 한 메시지를 최근 N개까지 큐에 보관 | 밀리면 몇 개까지 둘까? | 위치처럼 최신 값만 중요하면 작게 |
| 지속성(durability) | `VOLATILE` / `TRANSIENT_LOCAL` | 보관 안 함(기본) / 최근 메시지를 보관했다가 늦게 온 구독자에게 준다 | 늦게 와도 받아야 하나? | 지도는 TRANSIENT_LOCAL |

카메라 사진을 BEST_EFFORT로 보내는 이유: 사진은 곧 다음 장이 옵니다. 빠진 한 장을 다시 보내느라 뒤의 사진까지 늦어지는 것이 더 해롭습니다.

### 5.4 신뢰성: 네 조합 (슬라이드 47~49, `b11_qos_reliability.py`)

발행자와 구독자가 각자 신뢰성을 고르고, 네 조합을 모두 해 봅니다. 원고 출력입니다. 2026-12-02 컨테이너 실행도 같습니다.

```text
발행 RELIABLE    → 구독 RELIABLE   : 연결 1개, 받은 것 [0, 1, 2, 3, 4]
발행 BEST_EFFORT → 구독 BEST_EFFORT: 연결 1개, 받은 것 [0, 1, 2, 3, 4]
발행 RELIABLE    → 구독 BEST_EFFORT: 연결 1개, 받은 것 [0, 1, 2, 3, 4]
발행 BEST_EFFORT → 구독 RELIABLE   : 연결 0개, 받은 것 ['맞지 않는 정책: RELIABILITY']
숫자 10: RELIABLE, KEEP_LAST 10, VOLATILE
qos_profile_sensor_data: BEST_EFFORT, KEEP_LAST 5, VOLATILE
```

규칙은 하나입니다. **발행자가 약속하는 것이 구독자가 요구하는 것 이상이어야 연결됩니다.** 정책 값에 순서를 매기면 식으로 쓸 수 있습니다.

$$\texttt{BEST\_EFFORT} < \texttt{RELIABLE}, \qquad \texttt{VOLATILE} < \texttt{TRANSIENT\_LOCAL}$$
$$\text{연결} \iff \text{발행의 약속} \ge \text{구독의 요구} \quad (\text{정책마다})$$

왜 그럴까요(슬라이드 48). 재전송을 보장하는 발행자는 "재전송 없어도 된다"는 구독자에게 그냥 보내면 됩니다. 재전송을 안 하는 발행자는 "재전송해 달라"는 요구를 들어줄 수 없으니 DDS가 짝을 맺지 않습니다. 비유로는 등기와 전단지입니다. 등기로 보내는 쪽에 "전단지면 돼요"는 되지만, 전단지만 뿌리는 쪽에 "등기로 주세요"는 안 됩니다.

볼 것: 넷째 줄은 **오류 없이** 연결이 0개입니다. 코드는 `SubscriptionEventCallbacks(incompatible_qos=...)`로 사건 콜백을 달아서 이유("맞지 않는 정책: RELIABILITY")를 받아 냈습니다. 직접 띄우면 터미널에 `requesting incompatible QoS. No messages will be sent to it.` 경고도 뜹니다.

실전 함정(슬라이드 49): `create_subscription(..., 10)`처럼 숫자만 쓰면 RELIABLE입니다. 많은 카메라·라이다 드라이버는 BEST_EFFORT로 보내므로 조용히 연결이 안 됩니다. 센서 토픽은 `qos_profile_sensor_data`(BEST_EFFORT, 깊이 5)로 구독하면 어느 발행자와도 연결됩니다.

`extra_calcs.py`의 연결 규칙 표(직접 실행):

```text
## 발행 BEST_EFFORT → 구독 BEST_EFFORT: 연결
## 발행 BEST_EFFORT → 구독 RELIABLE   : 연결 안 됨
## 발행 RELIABLE    → 구독 BEST_EFFORT: 연결
## 발행 RELIABLE    → 구독 RELIABLE   : 연결
```

### 5.4 기록 깊이 (슬라이드 50, `b12_qos_history.py` 앞부분)

구독자가 콜백을 처리하지 않는 동안 메시지 10개를 몰아 보냅니다(원고 출력).

```text
깊이  3: 받은 것 ['7', '8', '9']
깊이 10: 받은 것 ['0', '1', '2', '3', '4', '5', '6', '7', '8', '9']
```

큐는 `KEEP_LAST N`이라 꽉 차면 가장 오래된 것부터 버립니다. $n$개를 몰아 넣으면 남는 것은 마지막 $\min(N, n)$개, 번호로는 $n - \min(N,n), \dots, n-1$입니다. 슬라이드 50은 파이썬 `deque(maxlen=3)`로 같은 일을 보입니다. 직접 실행한 `extra_calcs.py`도 `['7', '8', '9']`를 냈습니다. 비유는 우편함입니다. depth는 칸 수입니다.

언제 작게 둘까요. 위치나 센서 값처럼 최신 값만 중요한 토픽입니다. 오래된 위치로 판단하면 1장 1.4절의 "늦게 도착하는 측정" 문제가 생깁니다. 하나도 놓치면 안 되는 토픽은 크게 둡니다.

### 5.4 지속성 (슬라이드 51, `b12_qos_history.py` 뒷부분)

아무도 구독하지 않을 때 "지도 1판", "지도 2판"을 `TRANSIENT_LOCAL`, 깊이 1로 보낸 뒤 구독자를 붙입니다(원고 출력).

```text
늦게 온 구독자(VOLATILE       ): 받은 것 []
늦게 온 구독자(TRANSIENT_LOCAL): 받은 것 ['지도 2판']
```

발행자가 깊이 1만큼(마지막 "지도 2판")을 들고 있다가 새로 온 TRANSIENT_LOCAL 구독자에게 건넸습니다. VOLATILE 구독자도 연결은 됩니다(발행 TRANSIENT_LOCAL ≥ 구독 VOLATILE). 다만 지나간 메시지를 요구하지 않았으니 못 받습니다. 쓰는 곳은 한 번 정해지면 잘 안 바뀌지만 누구든 언제 와도 알아야 하는 정보입니다. 지도, 로봇 모양 설명(6장의 `robot_description`)이 그렇습니다. 비유는 게시판 공지(TRANSIENT_LOCAL)와 지나가는 말(VOLATILE)입니다.

### 5.4 정리와 연결 점검 순서 (슬라이드 52, 53)

구독 노드에 메시지가 안 오면 이 순서로 봅니다. 어디서든 "아니오"면 연결 0개이고, 오류 메시지는 없습니다.

1. 토픽 이름이 같은가? (`ros2 topic list`)
2. 메시지 타입이 같은가? (`ros2 topic list -t`)
3. 신뢰성: 발행 ≥ 구독인가? (`ros2 topic info --verbose`)
4. 지속성: 발행 ≥ 구독인가? (`ros2 topic info --verbose`)

1, 2는 20차시의 이름 오타, 타입 다름입니다. `topic info`의 발행자·구독자 수가 0이면 여기입니다. 3, 4는 QoS입니다. 수가 1, 1인데 안 오면 여기입니다. 20차시 확인 문제의 "숫자는 1, 1인데 안 온다"의 답이 이것입니다.

### 5.5 토픽, 서비스, 액션, 파라미터 (슬라이드 54)

| | 토픽 | 서비스 | 액션 | 파라미터 |
|---|---|---|---|---|
| 모양 | 한쪽으로 계속 흘려보냄. 답 없음 | 요청 한 번, 응답 한 번. 답이 올 때까지 기다림 | 목표 → 중간 피드백 → 결과, 도중 취소 | 노드 밖으로 꺼낸 설정값 |
| 예 | 센서 값, 속도 명령, 배터리 전압 | 모터 켜기, 카메라 노출 바꾸기, 지도 받기 | 문 앞까지 가기, 물건 잡기 | 최대 속도, 이득, 로봇 이름 |
| 비유 | 라디오 방송 | 전화 문의 | 택배 주문과 배송 조회 | 음량 손잡이 |
| 언제 | 계속 바뀌는 값 | 금방 끝나는 일 | 몇 초 이상 걸리는 일 | 띄울 때, 도는 중에 바꿀 값 |

몇 초씩 걸리는 일을 서비스로 만들면 그동안 부르는 쪽이 아무 소식 없이 기다려야 합니다. 그래서 오래 걸리는 일은 액션으로 만듭니다(22차시).

### 5.5 서비스 서버 (슬라이드 55, 56, `motor_server.py`)

타입은 `std_srvs/srv/SetBool`입니다. `---` 한 줄 위가 요청, 아래가 응답입니다. 서비스 타입은 메시지 두 개를 묶은 것입니다.

```text
bool data       # 요청
---
bool success    # 응답
string message
```

서버는 `create_service(SetBool, "enable_motor", self.handle_request)`로 서비스를 엽니다(타입, 이름, 콜백). 콜백은 요청과 **빈 응답**을 받아, 응답을 채워 돌려줍니다. 이미 그 상태면 `success=False`로 거절하고, 아니면 상태를 바꾸고 `success=True`입니다. `return response`를 빠뜨리면 응답이 가지 않습니다.

### 5.5 서비스 클라이언트와 future (슬라이드 57, `motor_switch.py` 수업 판)

```python
client = node.create_client(SetBool, "enable_motor")
if not client.wait_for_service(timeout_sec=5.0):             # wait until the server is up
    raise RuntimeError("no enable_motor service")
for enable in [True, True, False]:
    future = client.call_async(SetBool.Request(data=enable))  # send the request and return at once
    rclpy.spin_until_future_complete(node, future, timeout_sec=5.0)
    if not future.done():                                     # no answer within 5 s
        client.remove_pending_request(future)                 # clean up the request we were waiting on
        print(f"enable={enable!s:5s} -> no response within 5 s (the server is busy or dead)")
        continue
    response = future.result()
```

`call_async`는 응답을 기다리지 않고 미래(future)를 바로 돌려줍니다. future는 "나중에 결과가 채워지는 상자"이고, 주문하고 받는 번호표와 같습니다. `spin_until_future_complete`가 그 상자가 채워질 때까지 노드를 돌립니다. 응답을 받아 오는 일도 spin이 하기 때문입니다. 원고 판은 시간 초과 때 `미래.result()`가 `None`이라 `None.success`에서 `AttributeError`가 났고, 수업 판은 `done()`을 확인해서 다음 요청으로 넘어갑니다.

### 5.5 실행과 명령줄 (슬라이드 59, `b13_service.sh`)

원고 출력의 핵심입니다.

```text
켜기=True  → 성공 True, '모터를 켰다'
켜기=True  → 성공 False, '이미 켜져 있다'
켜기=False → 성공 True, '모터를 껐다'
## 명령줄에서
/enable_motor
/motor_driver/describe_parameters
/motor_driver/get_parameter_types
/motor_driver/get_parameters
/motor_driver/get_type_description
/motor_driver/list_parameters
/motor_driver/set_parameters
/motor_driver/set_parameters_atomically
...
std_srvs.srv.SetBool_Response(success=True, message='모터를 켰다')
```

볼 것: 우리가 만들지 않은 서비스가 7개 더 있습니다. 모든 노드가 자동으로 가지는 것이고, `get_type_description`을 뺀 6개가 파라미터 서비스입니다. 다음 절의 파라미터는 사실 이 서비스들로 오갑니다. 명령줄에서는 `ros2 service call /enable_motor std_srvs/srv/SetBool "{data: true}"`로 부릅니다. 앞의 클라이언트가 마지막에 껐으니 이 호출은 "모터를 켰다"로 성공합니다.

### 5.5 교착 상태: 콜백 안에서 `call()` (슬라이드 58)

`call()`은 응답이 올 때까지 그 자리에서 멈춰 기다리는 함수입니다. 콜백 안에서 부르면 이렇게 됩니다.

1. spin(스레드 하나)이 콜백 A를 부릅니다.
2. 콜백 A 안의 `call()`이 응답을 기다립니다.
3. 응답이 도착했다는 것을 처리하는 일은 spin이 해야 합니다. 그런데 spin은 콜백 A가 끝나기를 기다립니다.
4. 서로가 서로를 기다려 영원히 멈춥니다. 이것이 교착(deadlock)이고, 오류도 나지 않습니다.

원고에 따르면 타이머 콜백 안에서 `call(..., timeout_sec=3.0)`을 부르면 서버가 멀쩡한데도 3초 뒤 `TimeoutError`가 납니다. 해결은 둘입니다. 콜백 안에서는 `call_async`를 쓰고 결과는 `future.add_done_callback(...)`으로 받거나, 22차시의 콜백 그룹과 다중 스레드 실행기를 씁니다. `call()`은 콜백 밖에서, spin이 다른 스레드에서 돌고 있을 때만 씁니다. 비유는 직원이 한 명뿐인 가게입니다. 그 직원이 계산대에서 음식이 나오기만 기다리면 음식을 만들 사람이 없습니다.

### 5.6 파라미터 (슬라이드 60~62, `speed_limiter.py`, `b14_param_cli.sh`)

1장의 이득 1.5, 최대 속도 0.5m/s 같은 숫자를 코드에서 꺼내 노드 밖 손잡이로 만듭니다.

- `declare_parameter("max_speed", 0.5)`: 이름과 기본값을 선언합니다. **기본값의 타입이 곧 파라미터의 타입**입니다. 0.5를 줬으니 실수(double)입니다.
- `get_parameter("max_speed").value`: 지금 값을 읽습니다.
- `add_on_set_parameters_callback(self.validate_parameters)`: 값이 바뀌기 **직전**에 불릴 검사 함수입니다. `SetParametersResult(successful=False, reason=...)`를 돌려주면 바뀌지 않고 이유가 명령줄까지 전해집니다. 이 노드는 $0 < \text{max\_speed} \le 1.0$만 받습니다.

`ros2 param set`을 하면 일어나는 일(슬라이드 61):

1. `ros2 param set /speed_limiter max_speed 0.8`이 노드의 `set_parameters` 서비스를 부릅니다(자동 서비스).
2. 타입 검사: DOUBLE인가? 아니면 `Wrong parameter type, expected '3' got '4'`로 거절. 타입 번호는 2 = 정수, 3 = 실수, 4 = 문자열입니다.
3. 내 검사 함수: $0 < \text{값} \le 1.0$인가? 아니면 `0보다 크고 1.0 이하여야 한다`로 거절.
4. 반영하고 `/parameter_events` 토픽으로 "바뀌었다"를 알립니다.

원고 출력의 핵심입니다.

```text
## 읽기
Double value is: 0.3
## 바꾸기
Set parameter successful
## 너무 큰 값
Setting parameter failed: 0보다 크고 1.0 이하여야 한다
## 타입이 다른 값
Setting parameter failed: Wrong parameter type, expected '3' got '4'
## 지금 값을 파일로
/speed_limiter:
  ros__parameters:
    max_speed: 0.8
    robot_name: pointbot
    start_type_description_service: true
    use_sim_time: false
## 노드의 로그
[INFO] [speed_limiter]: max_speed = 0.3
[INFO] [speed_limiter]: robot_name = pointbot
[INFO] [speed_limiter]: pointbot의 최대 속도 0.3m/s로 시작
[INFO] [speed_limiter]: max_speed = 0.8
## 시작할 때부터 너무 큰 값
rclpy.exceptions.InvalidParameterValueException: Invalid parameter value (2.0) for parameter. Reason: 0보다 크고 1.0 이하여야 한다: max_speed
```

볼 것 넷입니다.

- `--ros-args -p max_speed:=0.3`으로 띄우며 값을 줬고, 로그의 첫 줄을 보면 시작 값도 검사 함수를 거쳤습니다.
- `param list`에는 선언한 둘 말고 `use_sim_time`(22차시)과 `start_type_description_service`가 있습니다. 모든 노드의 기본 파라미터입니다.
- `param dump`는 지금 값을 YAML로 꺼냅니다. 저장해 두고 `--ros-args --params-file params.yaml`로 같은 설정으로 띄웁니다.
- 마지막 줄: 시작할 때 2.0을 주자 노드가 아예 뜨지 않았습니다. 검사 함수를 `declare_parameter`보다 **먼저** 걸었기 때문입니다. 순서를 바꾸면 시작 값은 검사를 거치지 않아 2.0m/s로 시작해 버립니다(원고가 실제로 바꿔 확인했다고 적음). 안전에 관계된 값은 검사부터 걸고 선언합니다.

### 직접 실행과 확인 문제 (슬라이드 63, 64)

직접 실행 세 가지(sensor_data 구독자, 깊이 5, 요청 순서 `[False, True, False]`, `max_speed` 1.0·0.0·정수 1)와 확인 문제("방 끝까지 30초 이동을 서비스로"가 잘못 고른 것)의 답은 맨 끝에 있습니다.

### 자주 하는 실수 (21차시)

- 센서 토픽을 숫자 10(RELIABLE)으로 구독 → 오류 없이 메시지가 안 옴. `qos_profile_sensor_data`를 씁니다.
- 늦게 띄운 노드가 지도를 못 받음 → 발행과 구독 **둘 다** TRANSIENT_LOCAL이어야 합니다.
- 서비스 콜백에서 `return response`를 빠뜨림 → 클라이언트가 응답을 못 받습니다.
- 콜백 안에서 `client.call()` → 교착. `call_async`를 씁니다.
- 시간 초과 뒤 `future.result()`를 그냥 씀 → `None`. `done()`부터 확인합니다.
- 실수 파라미터에 명령줄로 `1`을 줌 → 정수라 타입 검사에서 거절됩니다. `1.0`으로 씁니다.
- 검사 함수를 선언 뒤에 검 → 시작 값이 검사를 피해 갑니다.

### 맞는 위키백과 문서

Quality of service, Remote procedure call, Futures and promises, Deadlock (computer science), YAML.

---

## 22차시: 시간, 패키지, 액션 (슬라이드 66~90, 원고 5.7 · 5.8 · 5.9)

### 이 차시가 푸는 문제

노드로 나눠도 한 노드 안에 무거운 콜백과 급한 콜백을 섞으면 들어가며의 문제가 노드 안에서 다시 생깁니다. 콜백을 부르는 실행기(executor)를 이해하고, 메시지에 시각을 붙이는 법과 시뮬레이션 시간을 봅니다. 그다음 노드를 패키지로 묶어 빌드하고, 오래 걸리는 일(목표까지 이동)을 액션으로 만듭니다.

### 5.7 Executor: 콜백을 부르는 객체 (슬라이드 67~69, `b15_executor.py`)

`rclpy.spin(node)`는 속으로 `SingleThreadedExecutor`를 만들어 씁니다. 실행기는 준비된 콜백을 골라 스레드(thread, 한 프로그램 안에서 동시에 도는 일의 줄기)에서 실행합니다. 기본은 스레드 하나라서 콜백을 하나씩 차례로 부릅니다. 비유: 콜백은 할 일, 스레드는 직원, 실행기는 일을 나눠 주는 관리자입니다.

실험: 한 노드에 0.01초마다 도는 모터 타이머와, 0.5초마다 돌며 한 번에 0.2초 걸리는(`time.sleep(0.2)`) 카메라 타이머를 넣고, 2초 동안 모터 콜백 사이의 가장 긴 간격을 잽니다. 원고 출력:

```text
SingleThreadedExecutor: 모터 고리의 가장 긴 간격 0.2초
MultiThreadedExecutor : 모터 고리의 가장 긴 간격 0.0초
```

숫자를 따져 보면 이렇습니다.

- 스레드 하나: 카메라 콜백이 도는 0.2초 동안 모터 차례가 오지 않습니다. 가장 긴 간격은 대략 $T_{\text{카메라}} + T_{\text{모터}} \approx 0.2 + 0.01 = 0.21$초입니다(`.1f`로 0.2).
- 놓친 모터 호출 수: 2초 동안 이상적으로는 $2 / 0.01 = 200$번입니다. 카메라가 0.5, 1.0, 1.5초에 세 번 돌며 매번 약 $0.2 / 0.01 = 20$번을 막으니 $200 - 3 \times 20 = 140$번쯤입니다. 슬라이드 70의 실측은 143번입니다.
- 스레드 둘 + 서로 다른 콜백 그룹: 카메라는 다른 스레드가 맡아 모터가 끊기지 않습니다. 실측 198번, 가장 긴 간격 0.017초(`.1f`로 찍어 0.0초)입니다.

`extra_calcs.py`의 실행기 흉내(1ms 칸마다 누가 스레드를 잡고 있나만 따라가는 단순 모델, 직접 실행):

```text
## Executor 스레드 1개, 그룹 안 나눔: 모터 가장 긴 간격 0.21초
## Executor 스레드 2개, 그룹 안 나눔: 모터 가장 긴 간격 0.21초
## Executor 스레드 2개, 그룹 나눔: 모터 가장 긴 간격 0.01초
```

둘째 줄이 핵심입니다. 스레드를 둘로 늘려도 **그룹을 나누지 않으면** 결과가 같습니다.

### 5.7 콜백 그룹 (슬라이드 71, 72)

콜백 그룹은 "이 콜백들은 동시에 돌면 안 된다"는 묶음입니다.

| 그룹 종류 | 뜻 | 언제 |
|---|---|---|
| `MutuallyExclusiveCallbackGroup` | 그룹 안의 콜백은 한 번에 하나. 노드의 기본 그룹도 이 종류 | 같은 데이터를 고치는 콜백끼리 |
| `ReentrantCallbackGroup` | 그룹 안의 콜백도 동시에 돌 수 있음 | 서로 간섭하지 않을 때만 |

| 실행기 | 그룹 | 모터와 카메라가 동시에? | 모터 최대 간격 |
|---|---|---|---|
| Single (스레드 1) | 무엇이든 | 안 됨 | ≈ 0.2초 |
| Multi (스레드 2) | 안 나눔 (기본 그룹 하나) | 안 됨 | ≈ 0.2초 |
| Multi (스레드 2) | 서로 다른 Mutually 그룹 둘 | 됨 | ≈ 0.01초 |

그룹을 주지 않으면 노드의 모든 콜백이 기본 그룹 하나에 들어가서, 직원이 여럿이어도 하나씩만 돕니다. 더 단순한 해법은 들어가며의 결론대로 무거운 일을 다른 노드(다른 프로세스)로 떼어 내는 것입니다. 다중 스레드는 한 노드 안에서 꼭 동시에 돌아야 할 콜백이 있을 때만 씁니다. 21차시의 "콜백 안 `call()`" 교착을 푸는 다른 방법이기도 합니다. 1장 1.4절의 "할 일이 주기보다 오래 걸리면 박자를 놓친다"는 ROS 2 타이머에도 그대로 해당하니, 빠른 고리의 콜백은 짧게 둡니다.

### 5.7 메시지의 시각 (슬라이드 73, 74, `b17_stamp.py`)

카메라가 12.4초에 찍은 사진에서 컵을 찾았고, 처리에 시간이 걸려 12.7초에 판단 노드에 도착했다고 합시다. 원고 출력:

```text
std_msgs.msg.Header(stamp=builtin_interfaces.msg.Time(sec=12, nanosec=400000000), frame_id='camera')
이 측정은 0.3초 전의 세상이다
```

슬라이드 74의 식을 단계로 풀면 이렇습니다.

1. 시각은 정수 두 칸입니다: $t = \text{sec} + \text{nanosec} \times 10^{-9}$. 12.4초는 `sec = 12`, `nanosec = 400000000`입니다.
2. 시각에서 시각을 빼면 시간 간격(Duration)입니다: $\Delta t = t_{\text{지금}} - t_{\text{stamp}} = 12.7 - 12.4 = 0.3$초. 시각 + 간격 = 시각입니다.
3. 그동안 로봇이 속도 $v$로 움직였다면 지금 위치는 대략
   $$p_{\text{지금}} \approx p_{\text{잰}} + v\,\Delta t$$
   $v = 0.5$ m/s면 $0.5 \times 0.3 = 0.15$ m 차이입니다. 1장에서는 측정이 얼마나 늦었는지 몰라서 지나치고 흔들렸지만, 시각을 알면 이만큼을 고려해 판단할 수 있습니다.

왜 시각을 정수 둘로 나눠 적을까요(슬라이드가 결론만 적은 단계). 1970년부터 센 초는 약 $1.8 \times 10^9$입니다. $2^{30} \approx 1.07\times10^9 \le 1.8\times10^9 < 2^{31}$이므로 float64(가수 52비트)의 눈금 간격은
$$2^{30} \times 2^{-52} = 2^{-22} \approx 2.4 \times 10^{-7}\ \text{s} \approx 240\ \text{ns}$$
입니다. 나노초를 담을 수 없습니다. 정수 둘이면 나노초까지 정확합니다.

`frame_id = "camera"`는 카메라 좌표계로 잰 값이라는 이름표입니다. 2장에서 손으로 하던 "카메라 기준을 방 기준으로 바꾸기"를 ROS 2에서는 이 이름표를 보고 tf2가 해 줍니다(6장). 노드 안에서 지금 시각은 `self.get_clock().now()`이고, 같은 시계 종류(`ROS_TIME`)의 시각끼리만 뺄 수 있습니다. 종류가 다르면 `Can't subtract times with different clock types` 오류가 납니다.

### 5.7 시뮬레이션 시간 (슬라이드 75, 76, `b16_sim_time.py`)

4장의 MuJoCo는 진짜 시간과 상관없이 `mj_step` 한 번에 정해진 간격만큼 갑니다. 그러면 노드의 타이머는 어느 시간을 따라야 할까요. 약속은 이렇습니다. 시뮬레이터가 `/clock` 토픽으로 "지금 시뮬레이션 시각"을 발행하고, 노드는 파라미터 `use_sim_time`을 켜면 벽시계 대신 그 시각을 따릅니다. 원고 출력:

```text
타이머: 시뮬레이션 시각 1.0초
타이머: 시뮬레이션 시각 2.0초
타이머: 시뮬레이션 시각 3.0초
제어 노드의 시각: 3.5 초
시계 노드의 시각: True (벽시계: 1970년부터 센 초)
```

`/clock`에 0.1초씩 늘어나는 시각을 35번 보냈더니 1초 타이머가 시뮬레이션 시각 1.0, 2.0, 3.0초에 정확히 불렸습니다. 진짜로 흐른 시간과는 상관없습니다. `use_sim_time`을 켜지 않은 시계 노드는 벽시계를 씁니다. 주의: `/clock`을 보내는 노드가 없으면 시계가 0에 멈춰 타이머가 영영 안 불립니다. 진짜 로봇으로 옮길 때는 `use_sim_time`만 끕니다. 수업 판은 `from rclpy.executors import SingleThreadedExecutor`를 명시적으로 가져오게 고쳤습니다.

### 5.8 패키지 (슬라이드 77~79, `make_package.sh`, `b18_package.sh`)

노드가 늘고 남과 나누려면 "어디 있고, 무엇에 기대고, 어떻게 실행하는가"를 정한 묶음이 필요합니다. 그것이 패키지(package)입니다. 여러 패키지를 모은 폴더가 작업 공간(workspace), 빌드 도구가 colcon, 파이썬 노드 패키지의 빌드 방식이 ament_python입니다.

```text
/tmp/ws/                     ← 작업 공간
├─ src/
│  └─ battery_demo/          ← 패키지
│     ├─ package.xml         명함: 이름, 판, 라이선스, 의존 패키지(<depend>)
│     ├─ setup.py            파이썬 쪽 설치 방법(entry_points)
│     ├─ setup.cfg
│     ├─ resource/battery_demo   "여기 이런 패키지가 있다"는 빈 표시 파일
│     └─ battery_demo/       파이썬 폴더: __init__.py, battery_publisher.py, battery_monitor.py
├─ build/                    빌드 중간물
├─ install/                  설치된 결과
└─ log/                      빌드 기록
```

`make_package` 함수가 하는 네 단계입니다.

1. `ros2 pkg create <이름> --build-type ament_python --dependencies rclpy std_msgs geometry_msgs`로 뼈대를 만듭니다.
2. 노드 파일을 패키지 이름과 같은 안쪽 폴더에 복사합니다.
3. `setup.py`를 새로 씁니다. 핵심은 `entry_points`의 `console_scripts` 한 줄입니다. `'battery_publisher = battery_demo.battery_publisher:main'`은 "`battery_publisher`를 부르면 `battery_demo` 패키지의 `battery_publisher` 모듈에 있는 `main`을 실행하라"는 뜻입니다. 노드 파일마다 `main`을 둔 이유입니다.
4. 작업 공간 맨 위에서 `colcon build --packages-select <이름>`, 그다음 `source /tmp/ws/install/setup.bash`로 새 패키지를 이 셸에 알립니다.

빌드 뒤에는 어느 폴더에서든 `ros2 run battery_demo battery_monitor`로 띄웁니다. 원고 출력의 마지막 줄 `[ros2run]: Received signal: Interrupt`는 `ros2 run`이 Ctrl+C를 받아 노드에 전했다는 알림입니다.

### 5.9 액션: 상태 흐름과 속 구조 (슬라이드 80, 81)

액션은 목표(goal), 피드백(feedback), 결과(result) 세 부분이고 도중에 취소할 수 있습니다. 상태 흐름:

```text
클라이언트 send_goal_async → goal_callback (받을까?)
   ├─ REJECT → REJECTED                        예: (9, 9)는 5m 넘게 멀어서 거절
   └─ ACCEPT → EXECUTING (execute_callback, publish_feedback 여러 번)
                 ├─ succeed()  → SUCCEEDED
                 ├─ canceled() → CANCELED      클라이언트 cancel_goal_async → cancel_callback(ACCEPT)
                 └─ abort()    → ABORTED       수업 판: 시간 안에 못 닿으면
```

액션은 새 통신이 아닙니다. 서비스 3개와 토픽 2개를 묶은 것입니다.

| 통로 | 종류 | 하는 일 |
|---|---|---|
| `_action/send_goal` | 서비스 | 목표를 보내고 받았는지(ACCEPT/REJECT) 응답 |
| `_action/feedback` | 토픽 | 1초마다 남은 거리 |
| `_action/status` | 토픽 | EXECUTING → SUCCEEDED 같은 상태 |
| `_action/get_result` | 서비스 | 최종 결과 요청과 응답 |
| `_action/cancel_goal` | 서비스 | 도중에 취소할 때만 |

그래서 `send_goal_async`의 future는 "받았나", `get_result_async`의 future는 "최종 결과"입니다. 피드백과 상태는 토픽이라 여러 번 옵니다.

### 5.9 액션 타입 만들기 (슬라이드 82, `interface_package.sh`)

```action
# action/MoveTo.action
# Goal: where to go
float64 x
float64 y
---
# Result: distance left to the goal when finished (m)
float64 error
---
# Feedback along the way: distance left now (m)
float64 remaining
```

순서 주의: 파일 안의 순서는 목표 → 결과 → 피드백입니다. 일이 일어나는 순서(목표 → 피드백 → 결과)와 다릅니다. 메시지·서비스·액션 타입은 이 정의에서 파이썬과 C++ 코드를 만들어 내야 해서 ament_cmake 방식의 인터페이스 패키지로 빌드합니다. `CMakeLists.txt`의 `rosidl_generate_interfaces`가 코드를 만들고, `package.xml`의 `member_of_group rosidl_interface_packages`가 인터페이스 패키지라고 알립니다. 빌드 뒤 `from robot_interfaces.action import MoveTo`로 씁니다.

### 5.9 액션 서버 (슬라이드 83, 84, 87, `move_server.py` 수업 판)

1장의 `pointbot.py`를 복사해 `move`를 가져다 씁니다. 주기 0.1초, 이득 1.5, 최대 거리 5.0m, 시간은 10배 빠르게(`time.sleep(PERIOD / 10)`) 흘립니다.

- `goal_callback=self.check_goal`: 지금 위치에서 목표까지 거리가 5m 이하면 ACCEPT, 아니면 REJECT.
- `execute_callback=self.execute`: 최대 100걸음(10초) 동안, 걸음마다 `is_cancel_requested`를 확인해 취소면 `canceled()`, 아니면 한 걸음 움직이고, 10걸음(1초)마다 `publish_feedback`, 남은 거리가 허용 오차 0.01m 아래면 멈춥니다.
- `cancel_callback`: 취소 요청을 늘 받습니다.
- 수업 판의 끝부분: 허용 오차 안에 들어왔을 때만 `succeed()`, 100걸음을 다 쓰고도 못 닿으면 `abort()`. 원고 판은 무조건 `succeed()`였습니다.
- `rclpy.spin(MoveServer(), executor=MultiThreadedExecutor())`: 실행 콜백이 도는 동안 취소 요청을 받는 것도 콜백입니다. 스레드가 하나면 실행 콜백이 끝날 때까지 취소를 처리하지 못합니다. 그래서 액션 서버는 늘 다중 스레드로 돌립니다.

### 5.9 실행 결과 (슬라이드 85, `b19_action.sh`, `move_client.py`)

원고 출력입니다. 같은 계산을 ROS 없이 다시 해서(검산 스크립트, 1장 `move` 사용) 숫자가 모두 같음을 확인했습니다.

```text
목표 (2.0, 1.0) → 받아들여짐
  피드백: 남은 거리 1.736m
  피드백: 남은 거리 1.236m
  피드백: 남은 거리 0.736m
  피드백: 남은 거리 0.243m
  피드백: 남은 거리 0.048m
  피드백: 남은 거리 0.009m
  성공: 남은 거리 0.009m
목표 (9.0, 9.0) → 거절됨
목표 (0.0, 0.0) → 받아들여짐
  피드백: 남은 거리 1.727m
  피드백: 남은 거리 1.227m
  취소를 요청한다
  취소됨: 그 자리에 섰다
```

첫 목표의 피드백은 1장 1.1절 닫힌 고리의 1초마다 남은 거리와 한 자리도 다르지 않습니다. 계산이 다른 프로세스에서 돌고 결과만 메시지로 건너왔을 뿐입니다. 셋째 목표는 서버의 지금 위치(첫 목표 근처)에서 출발하므로 처음 거리가 $2.236 - 0.009 = 2.227$m이고, 그래서 1.727, 1.227이 나옵니다.

### 5.9 피드백 숫자는 어디서 나오나 (슬라이드 86)

판단은 $v = K e$이지만 `move`가 속도 크기를 $v_{\max} = 0.5$ m/s로 자릅니다(포화, clip). 방향은 그대로이니 로봇은 목표를 향해 곧게 갑니다. 한 걸음의 이동은 $\min(K e_k, v_{\max})\,T$이므로 두 구간이 생깁니다.

- 멀 때: $K e_k > v_{\max}$, 즉 $e_k > v_{\max}/K = 0.5/1.5 = 0.333$m면 한 걸음에 $v_{\max} T = 0.05$m씩 줄어듭니다.
  $$e_{k+1} = e_k - 0.05$$
- 가까울 때: $e_k \le 0.333$m면 한 걸음에 $K e_k T = 0.15\,e_k$만큼 가므로
  $$e_{k+1} = (1 - KT)\,e_k = 0.85\,e_k$$

목표 (2, 1)에 적용합니다. $e_0 = \sqrt{2^2 + 1^2} = 2.236$m.

| 시각 | 계산 | 남은 거리 |
|---|---|---|
| 1초 | $2.236 - 0.05 \times 10$ | 1.736 |
| 2초 | $1.736 - 0.5$ | 1.236 |
| 3초 | $1.236 - 0.5$ | 0.736 |
| 4초 | 9걸음은 $-0.05$ ($0.736 \to 0.286$), 마지막 1걸음은 $\times 0.85$ | 0.243 |
| 5초 | $0.243 \times 0.85^{10} = 0.243 \times 0.197$ | 0.048 |
| 6초 | $0.048 \times 0.197$, 0.01 아래라 멈춤 | 0.009 |

4초 칸의 9걸음: 3초 뒤 0.736m에서 8걸음 가면 0.336m로 아직 0.333보다 크니 9번째도 0.05를 갑니다. 0.286m가 되면 그다음부터 0.85배입니다. 5초 칸: $0.85^{10} = 0.1969$(직접 계산). 이 등비수열은 23차시 이득 비교의 기초입니다.

### 직접 실행과 확인 문제 (슬라이드 88, 89)

직접 실행 2번(목표 (4.0, 3.1), (4.0, 3.0), (4.0, 3.1))과 도전 과제(허용 오차 0.2)의 답은 맨 끝에 검산 숫자와 함께 있습니다. 확인 문제 "액션 서버가 기본 Executor(스레드 하나)로 돌면?"의 답은 "나) 실행 중에 온 취소 요청을 실행이 끝날 때까지 처리 못 한다"입니다.

### 자주 하는 실수 (22차시)

- 한 노드에 무거운 콜백과 급한 콜백을 섞고 `rclpy.spin` → 급한 콜백이 0.2초씩 멈춤.
- `MultiThreadedExecutor`만 쓰고 콜백 그룹을 안 나눔 → 효과 없음.
- 종류가 다른 시계의 시각끼리 뺄셈 → `Can't subtract times with different clock types`.
- `use_sim_time`을 켰는데 `/clock`을 보내는 노드가 없음 → 타이머가 안 불림.
- 새 터미널에서 `source /tmp/ws/install/setup.bash`를 안 함 → `Package not found`(슬라이드 79).
- 코드를 고치고 다시 빌드하지 않음 → `install`의 옛 코드가 돕니다.
- 컨테이너를 새로 띄움(`--rm`) → `/tmp/ws`가 사라집니다.
- `.action` 파일 순서를 목표 → 피드백 → 결과로 씀 → 결과와 피드백 칸이 뒤바뀝니다.
- 액션 서버를 스레드 하나로 돌림 → 취소가 실행이 끝난 뒤에야 처리됩니다.

### 맞는 위키백과 문서

Thread (computing), Event loop, Unix time, Double-precision floating-point format, Geometric progression, Saturation arithmetic.

---

## 23차시: launch, 점 로봇 세 노드, 로그와 녹화 (슬라이드 91~109, 원고 5.10 · 5.11, 로그와 녹화는 슬라이드만)

### 이 차시가 푸는 문제

노드가 셋만 돼도 터미널 셋을 열고 각각 `source`하고 파라미터를 붙여 띄우기가 번거롭습니다. launch 파일로 한 번에 띄웁니다. 그리고 이 장의 목표인 실습을 합니다. 1장의 점 로봇을 감지·판단·행동 세 노드로 나눠도 같은 답이 나오는지 확인하고, 판단 노드의 이득 하나만 바꿔 로봇의 성격을 비교합니다. 마지막으로 로그 수준과 녹화(`ros2 bag`)로 지난 일을 다시 보는 법을 익힙니다.

### 5.10 launch 파일 (슬라이드 92, 93, `battery_launch.py`, `b20_launch.sh`)

```python
def generate_launch_description() -> LaunchDescription:
    nodes = []
    for robot in ["robot1", "robot2"]:               # start two copies of the same nodes, changing only the namespace
        nodes.append(Node(package="battery_demo", executable="battery_monitor", namespace=robot, output="screen"))
        nodes.append(Node(package="battery_demo", executable="battery_publisher", namespace=robot, output="screen"))
    return LaunchDescription(nodes)
```

- launch 파일은 파이썬 파일이고 `generate_launch_description` 함수가 있어야 합니다. 이 함수가 띄울 것들의 목록(`LaunchDescription`)을 돌려주면 `ros2 launch`가 모두 띄우고 함께 끝냅니다.
- `Node`의 `package`, `executable`은 `ros2 run`에 주던 두 이름입니다. 그래서 22차시에 만든 `battery_demo` 패키지가 빌드되어 있어야 합니다.
- `namespace`를 주면 20차시의 이름 규칙대로 상대 이름 `battery_voltage`가 `/robot1/battery_voltage`가 됩니다. 코드를 한 줄도 고치지 않고 로봇 두 대 몫을 띄웠고, 두 로봇의 메시지는 섞이지 않습니다.
- `output="screen"`이 없으면 출력이 로그 파일에만 남습니다.

원고 출력(줄임):

```text
## 노드
/robot1/battery_monitor
/robot2/battery_monitor
## 토픽
/robot1/battery_voltage
/robot2/battery_voltage
## 감시 노드의 출력(노드별로 모아서)
[battery_monitor-1] [INFO] [robot1.battery_monitor]: 받음: 12.5V
...
[battery_monitor-3] [WARN] [robot2.battery_monitor]: 받음: 11.7V, 충전이 필요하다
```

볼 것 셋입니다. launch는 줄 앞에 `[battery_monitor-1]`처럼 프로세스 이름과 번호(꼬리표)를 붙입니다. 실제로는 두 로봇의 줄이 도착 순서대로 섞여 나오고 그 순서는 실행마다 달라서, 책은 `sort -s -k1,1`로 노드별로 모아 보였습니다. 노드 목록에 발행 노드가 없는 이유는 다섯 번 보내고 이미 끝났기 때문입니다. launch에 Ctrl+C를 보내면 띄운 노드들에 차례로 Ctrl+C를 전하고 모두 끝날 때까지 기다립니다.

### 5.11 무엇을 만드나 (슬라이드 94)

| 노드 | 맡은 일 | 받는 토픽 | 보내는 토픽 | 1장의 무엇 |
|---|---|---|---|---|
| `position_sensor` | 감지 | `true_position` | `measured_position` | `measure_position` (잡음 `noise`) |
| `judge` | 판단 | `measured_position` | `cmd_vel` | `gain * (goal - measured)` |
| `simulator` | 행동과 진짜 세상 | `cmd_vel` | `true_position` | `move` (미끄러짐 `slip`) |

토픽 타입은 셋 다 머리말이 있는 것(`PointStamped`, `TwistStamped`)입니다. 판단 노드가 진짜 위치를 볼 방법이 아예 없다는 점이 1장보다 분명해졌습니다. 진짜 로봇에서는 시뮬레이터 자리에 모터 드라이버와 센서 드라이버 노드를 끼웁니다. 속도 제한(0.5 m/s)은 시뮬레이터의 `move` 안에 있습니다. 판단 노드에는 없습니다. 모터가 낼 수 있는 속도의 한계는 몸의 성질이기 때문입니다.

### 5.11 록스텝: 결과가 매번 같도록 (슬라이드 95)

노드 셋이 따로 돌면 메시지가 도착하는 때에 따라 결과가 조금씩 달라집니다. 이득끼리 비교하려면 매번 같아야 합니다. 그래서 시뮬레이터가 판단 노드의 명령을 기다렸다가 한 걸음 가게 했습니다. 이 방식을 록스텝(lockstep)이라고 합니다. 한 걸음의 순서입니다.

1. 시뮬레이터가 지금 위치를 `true_position`으로 알립니다. `stamp`에 시뮬레이션 시각 $t_k = k \cdot T$(나노초 정수)를 적습니다.
2. 센서 노드가 잡음을 섞어 `measured_position`으로 보냅니다. 머리말은 그대로 복사하니 `stamp`도 $t_k$입니다.
3. 판단 노드가 `cmd_vel`을 보냅니다. `command.header.stamp = measured.header.stamp`로 "어느 측정을 보고 낸 명령인지"를 표시합니다.
4. 시뮬레이터는 `stamp`가 지금 시각 $t_k$와 같은 명령만 받아 한 걸음 가고 $k \to k+1$. 다른 것은 지난 걸음에 대한 명령이라 버립니다.
5. 80걸음을 채우면 CSV를 쓰고 `rclpy.shutdown()`. launch의 `on_exit=Shutdown()`이 나머지 노드도 끝냅니다.

난수도 고정합니다. 잡음은 `np.random.default_rng([self.seed, Time.from_msg(true_msg.header.stamp).nanoseconds])`, 미끄러짐은 `np.random.default_rng([7, step])`이라 같은 걸음은 늘 같은 값입니다. `republish_if_stalled` 타이머(0.5초)는 막 연결될 때 첫 메시지가 사라지면 지금 위치를 다시 알리는 장치입니다. 같은 걸음을 두 번 알려도 그 시각의 명령은 한 번만 받고 잡음도 같으니 결과는 그대로입니다. 수업 판은 여기에 `start_wait`(첫 걸음 전에 더 기다릴 초)를 더했습니다. 녹화기가 토픽에 다 붙기 전에 80걸음이 순식간에 끝나 버리는 것을 막으려는 것입니다.

강사 보충 `lockstep_replay.py`는 이 계산을 같은 순서, 같은 씨앗으로 한 프로세스에서 합니다. ROS 없이 돌고, 책의 숫자와 한 자리도 다르지 않습니다(직접 실행해 확인).

### 5.11 판단 노드와 launch 인자 (슬라이드 96, 98, `judge_node.py`, `point_robot_launch.py`)

판단 노드는 콜백마다 `gain`과 `goal` 파라미터를 새로 읽습니다. 그래서 도는 중에 `ros2 param set /judge gain 4.0`으로 바꾸면 다음 판단부터 반영됩니다. NumPy 계산 결과는 `float(...)`로 감싸 넣습니다(20차시의 실수 칸 함정).

launch 파일은 인자 넷(`gain`, `noise`, `slip`, `record`, 수업 판은 `start_wait`까지 다섯)을 `DeclareLaunchArgument`로 선언하고, `ros2 launch /src/point_robot_launch.py gain:=4.0`처럼 바꿉니다. `--show-args`를 붙이면 받을 수 있는 인자 목록이 나옵니다. 함정이 하나 있습니다. launch 인자는 글자로 들어오는데, `gain:=2`처럼 소수점 없이 적으면 정수 2가 되어 실수 파라미터 `gain`과 타입이 맞지 않습니다. 그대로 넘기면 판단 노드가 `declare_parameter`에서 오류를 내고 죽습니다(원고). 그래서 `float_arg`로 감싸 늘 실수로 넘깁니다.

```python
def float_arg(name: str) -> ParameterValue:
    """Pass text from the command line on as a float parameter (written as an integer, like gain:=2, it still becomes 2.0)."""
    return ParameterValue(LaunchConfiguration(name), value_type=float)
```

`on_exit=Shutdown()`은 시뮬레이터가 끝나면 모두 끝내라는 뜻입니다.

### 5.11 1장과 같은 답인가 (슬라이드 99, `b21_practice_check.sh`)

잡음과 미끄러짐 없이, 이득 1.5, 주기 0.1초, 80걸음(1장 1.1절과 같은 조건)입니다. 원고 출력과 `록스텝_재현.py` 직접 실행 결과가 같습니다.

```text
1.0초: 위치 [0.447 0.224]
2.0초: 위치 [0.894 0.447]
3.0초: 위치 [1.342 0.671]
4.0초: 위치 [1.783 0.891]
5.0초: 위치 [1.957 0.979]
6.0초: 위치 [1.992 0.996]
7.0초: 위치 [1.998 0.999]
8.0초: 위치 [2. 1.]
```

앞 4초가 곧은 이유(슬라이드 99의 메모를 풀면): 처음에는 남은 거리가 0.333m보다 커서 속도가 0.5 m/s로 잘립니다(22차시 피드백 계산과 같은 식). 방향은 목표 쪽 단위 벡터 $(2, 1)/\sqrt{5}$이므로 1초마다
$$\Delta x = 0.5 \times \frac{2}{\sqrt 5} = 0.447, \qquad \Delta y = 0.5 \times \frac{1}{\sqrt 5} = 0.224$$
씩 갑니다. 1, 2, 3초의 숫자가 정확히 그 배수입니다. 4초째에 0.333m 안으로 들어와 0.85배씩 줄어드는 곡선 구간으로 넘어갑니다. 감지·판단·행동을 세 프로세스로 쪼개고 한 걸음에 메시지가 세 번씩 오갔지만, 계산은 똑같이 이어졌습니다.

### 5.11 이득과 응답: 이산 비례 제어 (슬라이드 97, `extra/extra_calcs.py`)

속도 제한이 걸리지 않는 구간에서 식을 세웁니다. 위치 $p$, 목표 $g$, 오차 $e = g - p$라 하면

1. 판단: $v_k = K e_k$
2. 행동: $p_{k+1} = p_k + v_k T$
3. 빼면: $e_{k+1} = g - p_{k+1} = e_k - K T e_k = (1 - KT)\,e_k$
4. 되풀이하면 등비수열: $e_k = (1 - KT)^k\, e_0 = r^k e_0$

공비 $r = 1 - KT$의 크기로 성격이 정해집니다. 수렴하려면 $|r| < 1$, 즉 $0 < KT < 2$입니다.

| $KT$ 범위 | 공비 $r$ | 로봇의 성격 | 예 ($T = 0.1$) |
|---|---|---|---|
| 0 ~ 1 | $0 < r < 1$ | 차분히 수렴 | $K = 0.5 \to r = 0.95$, $K = 1.5 \to 0.85$, $K = 3 \to 0.70$ |
| 1 | $r = 0$ | 한 걸음에 도착 | $K = 10$ |
| 1 ~ 2 | $-1 < r < 0$ | 넘치며(부호가 바뀌며) 수렴 | $K = 12 \to r = -0.2$ |
| 2 초과 | $r < -1$ | 발산 | $K = 21 \to r = -1.1$ |

`extra_calcs.py`의 둘째 줄(직접 실행): `1 - K*T = 0.85 / converges calmly`(차분히 수렴한다는 뜻). 실제 로봇은 최대 속도 0.5 m/s가 한 걸음을 0.05m로 묶어서 $K = 21$이라도 끝없이 멀어지지는 않습니다(슬라이드 97).

### 5.11 이득 바꿔 보기 (슬라이드 100~102, `b22_practice_gains.sh`, `b23_practice_plot_host.py`)

잡음 0.02m, 미끄러짐 0.2에서 판단 노드의 이득만 0.5, 1.5, 12로 바꿉니다. 다른 노드는 손대지 않고 launch 인자 하나만 바꿉니다. 원고 출력(b22의 마지막 위치, b23의 세 숫자)과 `lockstep_replay.py` 직접 실행 결과가 같습니다.

```text
이득  0.5: 마지막 위치 [1.908 0.995], 8초 뒤 0.092m, 마지막 2초 평균 0.146m, 가장 멀 때 0.217m
이득  1.5: 마지막 위치 [1.996 1.005], 8초 뒤 0.006m, 마지막 2초 평균 0.013m, 가장 멀 때 0.026m
이득 12.0: 마지막 위치 [2.021 1.001], 8초 뒤 0.021m, 마지막 2초 평균 0.023m, 가장 멀 때 0.043m
```

(위 세 줄은 `lockstep_replay.py`의 출력 모양입니다. 원고에서는 b22와 b23이 따로 찍습니다.)

- 이득 0.5: 굼뜹니다. $r = 0.95$라 한 걸음에 5%만 줄어서 8초가 지나도 0.092m가 남았습니다.
- 이득 1.5: 1장에서 쓴 값. 5초 남짓에 목표 근처에 와서 마지막 2초 평균 0.013m 안에 머뭅니다.
- 이득 12: 가장 빨리 다가가지만 도착한 뒤 떱니다. 센서가 2cm 틀리면 그 오차에 12를 곱한 0.24 m/s로 "고치러" 달려갑니다. $KT = 1.2 > 1$이라 한 번에 남은 거리보다 더 많이 고치는 넘침 영역이기도 합니다.

슬라이드가 건너뛴 단계: 잡음이 떨림으로 얼마나 커지나. 잰 위치가 $p_k + n_k$(잡음 표준 편차 $\sigma = 0.02$)이면 명령은 $v_k = K(e_k - n_k)$이고
$$e_{k+1} = (1 - KT)\,e_k + KT\,n_k = r\,e_k + KT\,n_k$$
입니다. 충분히 오래 지나 $e$의 분산이 일정해지면 양변의 분산이 같아야 하므로 $\mathrm{Var}(e) = r^2\,\mathrm{Var}(e) + (KT)^2 \sigma^2$, 정리하면
$$\sigma_e = \frac{KT\,\sigma}{\sqrt{1 - r^2}}$$
입니다(축마다, 미끄러짐과 속도 제한은 무시). $K = 1.5$면 $0.15 \times 0.02 / \sqrt{1 - 0.85^2} = 0.0057$m, $K = 12$면 $1.2 \times 0.02 / \sqrt{1 - 0.04} = 0.0245$m로 네 배 넘게 커집니다. 검산(이 노트용, `lockstep_replay.py`를 미끄러짐 0으로 씨앗 200개 돌려 마지막 1초의 표준 편차): $K = 1.5$는 0.0058/0.0056m, $K = 6$은 0.0130/0.0134m(식 0.0131)로 식과 맞았습니다. $K = 12$는 0.020m로 식보다 작았는데, $K\,|e - n|$이 0.5 m/s를 넘는 걸음에서 속도 제한이 걸리기 때문입니다.

이득을 더 촘촘히 바꿔 본 결과(슬라이드 101의 주장 "이 설정에서는 이득 2~3 근처가 가장 좋았다"를 같은 방법으로 다시 계산, 직접 실행):

| 이득 | 0.5 | 1.0 | 1.5 | 2.0 | 2.5 | 3.0 | 4.0 | 6.0 | 8.0 | 10 | 12 | 16 | 19 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 마지막 2초 평균(m) | 0.146 | 0.033 | 0.013 | 0.009 | 0.009 | 0.010 | 0.011 | 0.013 | 0.017 | 0.020 | 0.023 | 0.025 | 0.026 |

왼쪽 벽(굼뜸) → 바닥(2~3) → 완만한 오르막(떨림)입니다. 씨앗 하나의 결과라 우연이 섞여 있습니다. 이득을 체계적으로 고르는 방법은 책 12장(PID)에서 배웁니다. 이 실험의 요점은 **판단 노드의 파라미터 하나만 바꿔서** 했다는 것입니다. 센서 노드를 진짜 드라이버로, 시뮬레이터를 4장의 MuJoCo로 바꿔도 판단 노드는 그대로 씁니다.

`b23_practice_plot_host.py`는 컨테이너가 `/src`에 남긴 CSV 세 개를 Windows 쪽 uv 환경에서 읽어 그립니다(컨테이너 이미지에는 matplotlib이 없음). 로봇 쪽 컴퓨터는 기록만 하고 분석은 내 컴퓨터에서 하는 나눔입니다. 수업 판은 글꼴을 운영 체제별로 고릅니다.

### 5.12 로그 수준 (슬라이드 103, 104, `log_node.py`, `b24_log_levels.sh`)

로그 수준은 DEBUG < INFO < WARN < ERROR < FATAL이고 기본은 INFO 이상만 보입니다. `log_node.py`는 0.2초마다 전압을 재며(12.60V에서 한 번에 0.08V씩 20번) 네 수준으로 찍습니다.

- `info("Battery monitoring started", once=True)`: 처음 한 번만.
- `debug(...)`: 잴 때마다. 기본 설정에서는 안 보입니다.
- `warning(..., throttle_duration_sec=0.5)`: 11.8V 아래. 0.5초에 한 번까지만.
- `error(...)`: 11.2V 아래.

띄울 때 수준을 바꿉니다. `--ros-args --log-level debug`는 모든 로거(ROS 2 자신 포함), `--log-level battery_logger:=debug`는 이 노드만입니다.

경고가 몇 줄 찍히나 손으로 따라가 봅니다(검산 스크립트로 확인). $k$번째 콜백(시각 $0.2(k+1)$초)의 전압은 $12.6 - 0.08k$입니다.

| $k$ | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 |
|---|---|---|---|---|---|---|---|---|---|
| 전압(V) | 11.72 | 11.64 | 11.56 | 11.48 | 11.40 | 11.32 | 11.24 | 11.16 | 11.08 |
| 분기 | WARN | WARN | WARN | WARN | WARN | WARN | WARN | ERROR | ERROR |
| 찍힘 | 찍힘 | 0.2초 뒤라 버림 | 0.4초 뒤라 버림 | 0.6초 뒤라 찍힘 | 버림 | 버림 | 찍힘 | 찍힘 | 찍힘 |

$k = 10$은 정확히 11.80V라 `< 11.8`이 아닙니다. 경고 분기는 7번 불리고 3줄(11.72, 11.48, 11.24V)만 찍힙니다. 슬라이드 104의 "5번 불렸지만"은 7번이 맞습니다. 슬라이드 출력과 같은 결론:

```text
## 기본 (INFO 이상)
[INFO] [battery_logger]: 배터리 감시 시작
[WARN] [battery_logger]: 11.72V, 충전이 필요하다
[WARN] [battery_logger]: 11.48V, 충전이 필요하다
[WARN] [battery_logger]: 11.24V, 충전이 필요하다
[ERROR] [battery_logger]: 11.16V, 곧 꺼진다. 바로 멈춰야 한다
[ERROR] [battery_logger]: 11.08V, 곧 꺼진다. 바로 멈춰야 한다
```

`battery_logger`만 DEBUG로 낮추면 DEBUG 20 + INFO 1 + WARN 3 + ERROR 2 = 26줄입니다. 이름 없이 `debug`를 주면 ROS 2 자신의 로그(rcl 115줄, rmw_fastrtps_cpp 28줄 등)까지 쏟아져 전체 176줄이 됩니다(슬라이드 104의 숫자. 2026-12-02 컨테이너 실행도 176줄, 26줄, 115줄, 28줄로 같습니다). 교훈: 노드 하나만 수준을 내려서 봅니다.

### 5.12 `ros2 bag` 녹화 (슬라이드 105, `b25_record.sh`)

`ros2 bag record`는 노드 사이에 오간 메시지를 통째로 폴더(bag)에 기록합니다. 비유는 자동차 블랙박스입니다. 순서는 이렇습니다.

1. `rm -rf /tmp/bag_run`: 같은 폴더가 있으면 녹화기가 뜨지 않습니다.
2. `run_bg ros2 bag record -o /tmp/bag_run --topics /true_position /measured_position /cmd_vel /rosout`: 고른 토픽만 녹화합니다(전부는 `-a`).
3. `until ros2 node list | grep -q rosbag2_recorder; do sleep 0.5; done`: 녹화기가 뜬 것을 확인합니다.
4. `ros2 launch /src/point_robot_launch.py noise:=0.02 slip:=0.2 start_wait:=2.0`: 2초 더 기다렸다 출발합니다.
5. `kill -INT %1 && wait`: Ctrl+C로 끝내야 파일이 제대로 닫힙니다.

슬라이드 출력: `Storage id: mcap`, `Messages: 262`, 토픽별 `/cmd_vel 80`, `/measured_position 80`, `/true_position 80`, `/rosout 22`. 녹화는 개수부터 셉니다. 80걸음에 측정, 명령, 진짜 위치가 80개씩이니 빠진 것이 없습니다. $80 \times 3 + 22 = 262$입니다. mcap은 여러 도구가 함께 읽는 녹화 형식입니다.

### 5.12 재생: 판단 노드 하나만 같은 입력으로 (슬라이드 106, `b26_replay.sh`, `bag_view.py`)

녹화의 `/measured_position`만 `ros2 bag play`로 다시 틀고, 시뮬레이터와 센서 없이 판단 노드 하나만 띄워 새 `/cmd_vel`을 녹화합니다. `bag_view.py compare`가 두 녹화의 `/cmd_vel`을 같은 `stamp`끼리 짝지어 비교합니다. 슬라이드 출력의 뜻입니다.

- 이득 1.5(녹화 때와 같은 이득): 같은 도장 80쌍, 가장 큰 차이 0.000 m/s. 같은 입력 → 같은 답입니다.
- 이득 12: 같은 도장 80쌍, 가장 큰 차이 20.927 m/s. 7.9초 명령이 처음 [0.031 −0.009], 다시 [0.247 −0.072]입니다.

20.927이 나오는 이유(슬라이드가 건너뛴 계산): 판단 노드의 명령은 자르지 않은 $K(g - \hat p)$입니다(자르는 것은 시뮬레이터). 첫 걸음의 잰 위치는 원점 근처라 $g - \hat p \approx (2, 1)$이고, 차이는 $(12 - 1.5) \times 2 \approx 21$ m/s입니다. 7.9초의 두 명령은 $12 / 1.5 = 8$배 관계입니다($0.031 \times 8 = 0.248$). 주의: 재생은 고리가 끊긴 시험입니다(open loop). 이득 1.5로 달린 로봇이 본 측정에 이득 12의 판단을 붙여 본 것일 뿐, 이득 12로 달린 로봇의 기록은 없습니다. 코드를 고친 뒤 같은 입력으로 예전 동작이 그대로인지 확인하는 회귀 시험(regression test)에 씁니다.

`bag_view.py`는 `rosbag2_py.SequentialReader`로 녹화를 열고, 토픽 타입을 `get_message`로 찾아 `deserialize_message`로 바이트를 메시지로 되돌립니다. 로그 레벨 숫자는 10 = DEBUG, 20 = INFO, 30 = WARN, 40 = ERROR, 50 = FATAL입니다.

### 직접 실행과 확인 문제 (슬라이드 107, 108)

직접 실행(인자 목록, 이득 3.0과 6.0, `gain:=2`, WARN 수준 줄 수, 통째 재생)과 확인 문제("시뮬레이터를 MuJoCo로 바꾸면 고쳐야 할 노드는?", 답은 다 시뮬레이터 노드만)의 답은 맨 끝에 있습니다.

### 자주 하는 실수 (23차시)

- launch 전에 패키지를 빌드·`source`하지 않음 → `package 'battery_demo' not found`.
- `output="screen"`을 빼먹음 → 화면에 아무것도 안 보입니다(로그 파일에만).
- launch 인자를 정수로 넘김(`gain:=2`) → `ParameterValue(value_type=float)`가 없으면 판단 노드가 죽습니다.
- 명령의 `stamp`를 복사하지 않음 → 명령의 stamp가 늘 0이라 록스텝 시뮬레이터가 첫 걸음 뒤의 명령을 모두 버립니다. 로봇이 한 걸음 가고 멈추고, 시뮬레이터가 끝나지 않으니 launch도 끝나지 않습니다(코드를 읽고 판단).
- 모든 로거를 DEBUG로 → ROS 내부 로그에 묻힙니다. 로거 이름을 지정합니다.
- 녹화 폴더를 지우지 않고 다시 녹화 → 녹화기가 뜨지 않습니다.
- 녹화를 `kill -9`로 끝냄 → 파일이 제대로 닫히지 않습니다. `-INT`(Ctrl+C)로 끝냅니다.
- 재생 결과를 폐루프 결과로 해석 → 재생은 판단 노드 하나의 입력-출력 시험입니다.

### 맞는 위키백과 문서

Proportional control, Geometric progression, Lockstep (computing), Logging (computing), Regression testing, Open-loop controller.

---

## 5장 다음 (슬라이드 110, 원고 5.12)

이 장의 로봇은 여전히 평면 위의 점이었습니다. 진짜 로봇은 부품마다 2장의 좌표계가 하나씩 붙어 있어서, 카메라가 본 컵을 팔의 좌표로 바꾸려면 그 좌표계들이 어떻게 이어져 있는지 누군가 알아야 합니다. 6장(수업일 11-20)에서는 로봇의 몸을 URDF 파일로 적고, ROS 2가 그 파일에서 좌표계 사이의 관계를 계산해 tf2로 알려 주게 합니다. 이 장의 `frame_id`, TRANSIENT_LOCAL(로봇 설명 토픽), launch, 파라미터가 그대로 쓰입니다.

차시별 한 줄 정리(슬라이드 110):

- 19차시: 고리 하나에 다 넣으면 주기와 고장이 엉킨다. 노드로 나누고 메시지로 잇는다.
- 20차시: 토픽은 이름과 타입만 맞추면 이어진다. `ros2` 명령으로 들여다본다.
- 21차시: QoS(발행 ≥ 구독), 요청·응답 서비스, 설정값 파라미터.
- 22차시: Executor·시각·시뮬레이션 시간, 패키지, 오래 걸리는 일은 액션.
- 23차시: launch로 세 노드 → 1장과 같은 답, 로그와 녹화로 지난 일을 다시 본다.

---

## 위젯 제안 (웹 페이지 단계용)

공개 페이지에서는 파이썬을 돌릴 수 없으니, 아래 위젯은 모두 자바스크립트로 같은 계산을 합니다. 괄호 안은 검증 값입니다.

1. 한 고리 vs 노드(19차시): 카메라 처리 시간 슬라이더 → 명령 간격과 멈춘 시각 (0.05 → 간격 0.05, 0.20초 멈춤; 0.02 → 간격 0.02, 0.08초 멈춤).
2. Float32 반올림(20차시): 숫자 입력 → 32비트 값과 오차, 2진 전개 (12.4 → 12.399999618530273, −3.81e−7; 12.1 → 12.100000381469727; 12.5 → 그대로). `Math.fround`로 계산합니다.
3. QoS 짝짓기 표(21차시): 발행·구독의 신뢰성과 지속성을 골라 연결 여부 (BEST_EFFORT 발행 + RELIABLE 구독만 연결 안 됨).
4. 우편함(21차시): 깊이 N과 몰아 보낸 수 n → 남는 번호 (N = 3, n = 10 → 7, 8, 9; N = 5 → 5~9).
5. 실행기 타임라인(22차시): 스레드 1/2, 그룹 나눔 여부 → 모터 콜백 막대와 최대 간격 (0.21, 0.21, 0.01초. 1ms 칸 모델은 `extra_calcs.py`의 `executor_sim`과 같게).
6. 액션 피드백 계산기(22차시): 목표 (x, y), 허용 오차 → 1초마다 남은 거리와 결과 상태 ((2, 1) → 1.736, 1.236, 0.736, 0.243, 0.048, 0.009, 성공; (4, 3) → …, 0.5, 0.113, 실패; (4, 3.1) → 거절).
7. 공비 탐색기(23차시): 이득 슬라이더 → $r = 1 - KT$, 오차 수열 그래프, 성격 (0.5 → 0.95, 12 → −0.2, 21 → −1.1 발산).
8. 록스텝 한 걸음(23차시): true → measured → cmd → step 메시지 순서를 넘겨 보기, stamp가 다르면 버리는 장면.
9. 로그 throttle(23차시): 전압 표와 0.5초 제한 → 찍히는 줄 (WARN 11.72, 11.48, 11.24; ERROR 11.16, 11.08).

---

## 용어집

| 한국어 | 영어 | 한 줄 뜻 |
|---|---|---|
| 노드 | node | 역할 하나를 맡아 따로 도는 프로그램. 보통 프로세스 하나 |
| 토픽 | topic | 이름과 메시지 타입이 정해진, 한쪽으로 계속 흐르는 통로 |
| 메시지, 메시지 타입 | message, message type | 오가는 소식 한 건 / 그 양식(`패키지/msg/타입`) |
| 필드(칸) | field | 메시지 안의 이름 붙은 값 하나 |
| 발행자, 구독자 | publisher, subscriber | 토픽으로 보내는 쪽 / 받는 쪽 |
| 느슨한 연결 | loose coupling | 서로를 직접 부르지 않고 통로로만 이어진 구조 |
| 콜백 | callback | "때가 되면 불러 줘" 하고 맡긴 함수 |
| 스핀 | spin | 콜백 부를 때를 기다리며 도는 일 |
| 배포판 | distribution | 함께 시험해 묶어 낸 ROS 2 패키지 한 벌 (Lyrical Luth) |
| 장기 지원판 | LTS (Long Term Support) | 5년 지원하는 배포판 |
| 미들웨어 | middleware | 프로그램과 네트워크 사이에서 통신을 대신해 주는 층 |
| 데이터 분산 서비스 | DDS (Data Distribution Service) | 중앙 없이 서로 찾는 통신 표준. 구현은 Fast DDS 등 |
| ROS 미들웨어 층 | RMW (ROS MiddleWare) | DDS 구현을 바꿔 끼우는 어댑터 (`rmw_fastrtps_cpp`) |
| 디스커버리 | discovery | 노드가 서로를 자동으로 찾아내는 과정 |
| 도메인 번호 | `ROS_DOMAIN_ID` | 같은 번호끼리만 보이게 나누는 환경 변수 |
| 이미지, 컨테이너 | image, container | Docker의 읽기 전용 틀 / 그 틀로 띄운 격리된 실행 환경 |
| 환경 변수 | environment variable | 셸이 프로그램에 넘기는 이름=값 |
| 로그 수준 | log level (severity) | DEBUG < INFO < WARN < ERROR < FATAL |
| 표준 출력 | standard output (stdout) | print가 글을 내보내는 기본 통로 |
| 직렬화 | serialization | 객체를 전송할 바이트 줄로 바꾸는 일 |
| 단정문 | assertion | 반드시 참이어야 하는 검사. 거짓이면 멈춤 |
| 단정밀도 실수 | single precision (float32) | 가수 23비트, 유효숫자 약 7자리 |
| 네임스페이스 | namespace | 이름 앞에 붙는 폴더 같은 접두어 |
| 절대 이름, 상대 이름 | absolute name, relative name | `/`로 시작하는 이름 / 네임스페이스에 붙는 이름 |
| 서비스 품질 | QoS (Quality of Service) | 신뢰성, 기록 깊이, 지속성 같은 전달 약속 |
| 신뢰성 | reliability | `RELIABLE`(재전송) / `BEST_EFFORT`(보내기만) |
| 기록 깊이 | history depth (`KEEP_LAST N`) | 처리 못 한 메시지를 최근 N개까지 보관 |
| 지속성 | durability | `VOLATILE`(보관 안 함) / `TRANSIENT_LOCAL`(늦게 온 구독자에게 최근 것) |
| QoS 프로파일 | QoS profile | QoS 정책 여러 개를 묶은 설정 한 벌 (`qos_profile_sensor_data`) |
| 서비스 | service | 요청 한 번, 응답 한 번 |
| 서버, 클라이언트 | server, client | 서비스·액션을 제공하는 쪽 / 부르는 쪽 |
| 미래(퓨처) | future | 나중에 결과가 채워지는 객체 |
| 교착 상태 | deadlock | 둘 이상이 서로의 끝을 기다려 영원히 멈춤 |
| 파라미터 | parameter | 노드 밖으로 꺼낸 설정값 |
| 실행기 | executor | 준비된 콜백을 골라 스레드에서 실행하는 객체 |
| 스레드 | thread | 한 프로그램 안에서 동시에 도는 일의 줄기 |
| 콜백 그룹 | callback group | 동시에 돌면 안 되는 콜백 묶음 (MutuallyExclusive / Reentrant) |
| 타임스탬프 | timestamp (`stamp`) | 언제 잰 값인가. `sec` + `nanosec` |
| 좌표계 이름 | `frame_id` | 어느 좌표계로 잰 값인가 |
| 시각, 시간 간격 | Time, Duration | 언제 / 얼마 동안 |
| 시뮬레이션 시간 | simulation time (`/clock`, `use_sim_time`) | 시뮬레이터가 알리는 시각을 따르는 시계 |
| 벽시계 | wall clock | 진짜 세상의 시계 |
| 패키지, 작업 공간 | package, workspace | 노드 묶음 / 패키지를 모은 폴더 |
| 빌드 도구 | colcon | 작업 공간의 패키지를 짓는 도구 |
| 진입점 | entry point (`console_scripts`) | 실행 이름과 실행할 함수(`main`)를 잇는 표 |
| 인터페이스 패키지 | interface package | 메시지·서비스·액션 타입만 담은 패키지 (ament_cmake) |
| 액션 | action | 목표 → 피드백 → 결과, 도중 취소 가능 |
| 목표, 피드백, 결과 | goal, feedback, result | 무엇을 할지 / 하는 동안의 소식 / 끝났을 때의 답 |
| 포화 | saturation (clip) | 값이 한계를 넘으면 한계로 자름 |
| 등비수열, 공비 | geometric sequence, common ratio | 매번 같은 수를 곱하는 수열 / 그 수 |
| 비례 제어 | proportional control | 남은 거리에 이득을 곱해 속도를 정함 |
| 이득 | gain | 비례 제어의 곱하는 수 $K$ |
| 발산 | divergence | 값이 점점 커져 끝없이 멀어짐 |
| launch 파일 | launch file | 어떤 노드를 어떤 설정으로 띄울지 적은 파이썬 파일 |
| launch 인자 | launch argument | `ros2 launch 파일 이름:=값`으로 바꾸는 설정 |
| 록스텝 | lockstep | stamp를 맞춰 발맞춰 한 걸음씩 가기 |
| 녹화 | `ros2 bag` (rosbag) | 토픽 녹화와 재생. 형식은 mcap |
| 회귀 시험 | regression test | 고친 뒤에도 예전 동작이 그대로인지 같은 입력으로 확인 |
| 열린 고리 | open loop | 결과가 입력으로 돌아오지 않는 구조. 재생 시험이 그렇다 |

---

## 예제 파일 목록 (차시별 한 줄)

파일은 이 사이트의 저장소(GitHub)의 `self-study/robotics/en/05-ros2-basics/`에 있습니다. 괄호 안은 어떻게 돌렸는지입니다. "실행함"은 Windows에서 직접 돌린 것, "컨테이너 실행"은 2026-12-02에 WSL의 수업 컨테이너에서 돌린 것입니다.

**19차시**

- `b01_one_program.py`: 카메라 처리와 모터 명령을 한 고리에 넣은 흉내. 명령 간격 0.05초, 0.20초에 전체 정지. (실행함)
- `b02_docker_run.sh` / `b02_docker_run_windows.ps1`: 이미지 빌드와 컨테이너 실행 명령(bash 판 / PowerShell 판). (호스트에서 이미지를 만드는 명령이라 실행하지 않음)
- `b03_env_check.sh`: 배포판, 파이썬 판, RMW, 패키지 수 확인. (컨테이너 실행)
- `first_node.py`: 0.5초 타이머로 세 박자를 세고 끝나는 첫 노드. (컨테이너 실행)
- `book_env.sh`: 로그 모양, 표준 출력, `run_bg` 함수를 정하는 공통 설정. (셸 도우미)
- `b04_run_first.sh`: `book_env.sh`를 불러오고 `first_node.py` 실행. (컨테이너 실행)

**20차시**

- `b05_interface_show.sh`: `Float32`, `Twist`, `PointStamped`의 칸과 설치된 메시지 타입 수. (컨테이너 실행)
- `b06_msg_python.py`: 메시지 만들기, 칸 채우기, 칸 목록. (컨테이너 실행)
- `int_field_publish.py`, `b07_msg_int.sh`: 실수 칸에 정수 1을 넣고 발행하면 134로 죽는 실험. (컨테이너 실행)
- `battery_publisher.py`: 0.2초마다 전압을 5번 발행. (컨테이너 실행)
- `battery_monitor.py`: 전압을 구독해 12V 아래면 경고. (컨테이너 실행)
- `b08_battery_pubsub.sh`: 두 노드를 함께 실행. (컨테이너 실행)
- `b09_name_rule.py`: 노드·토픽 이름 규칙 시험. (컨테이너 실행)
- `b10_topic_cli.sh`: `ros2 node/topic` 명령 모음과 `topic pub`. (컨테이너 실행)

**21차시**

- `b11_qos_reliability.py`: 신뢰성 네 조합과 기본·센서 프로파일 값. (컨테이너 실행)
- `b12_qos_history.py`: 기록 깊이 3/10과 지속성 VOLATILE/TRANSIENT_LOCAL. (컨테이너 실행)
- `motor_server.py`: `SetBool` 서비스 서버(이미 그 상태면 거절). (컨테이너 실행)
- `motor_switch.py`: 켜기, 다시 켜기, 끄기를 요청하는 클라이언트. 수업 판은 시간 초과 처리. (컨테이너 실행)
- `b13_service.sh`: 서버를 띄우고 파이썬·명령줄로 호출. (컨테이너 실행)
- `speed_limiter.py`: `max_speed` 파라미터와 검사 함수. (컨테이너 실행)
- `b14_param_cli.sh`: `ros2 param list/get/set/dump`와 시작 값 검사. (컨테이너 실행)

**22차시**

- `b15_executor.py`: 실행기와 콜백 그룹에 따른 모터 콜백 최대 간격. (컨테이너 실행)
- `b17_stamp.py`: `PointStamped` 머리말과 "0.3초 전의 세상". (컨테이너 실행)
- `b16_sim_time.py`: `/clock`과 `use_sim_time`. 수업 판은 import를 고침. (컨테이너 실행)
- `make_package.sh`: ament_python 패키지를 만들어 빌드하는 함수. (셸 도우미)
- `b18_package.sh`: `battery_demo` 패키지 빌드와 `ros2 run`. (컨테이너 실행)
- `interface_package.sh`: `MoveTo.action` 인터페이스 패키지 빌드. (셸 도우미)
- `pointbot.py`: 1장의 `limit_speed`, `move`, `measure_position` 사본(`extra/pointbot.py`와 같음). (불러오기만 함, 출력 없음)
- `move_server.py`: 점 로봇을 목표까지 움직이는 액션 서버. 수업 판은 허용 오차와 `abort()`. (컨테이너 실행)
- `move_client.py`: 끝까지 가기, 너무 먼 목표, 도중 취소. 수업 판은 서버 확인과 실패 출력. (컨테이너 실행)
- `b19_action.sh`: 인터페이스 빌드, 서버, `ros2 action list`, 클라이언트. (컨테이너 실행)

**23차시**

- `battery_launch.py`, `b20_launch.sh`: 로봇 두 대의 배터리 노드를 네임스페이스로 나눠 띄우는 launch. (컨테이너 실행)
- `sensor_node.py`: 진짜 위치에 잡음을 섞어 측정으로 발행(감지). (컨테이너 실행)
- `judge_node.py`: 잰 위치로 비례 제어 명령 발행(판단). (컨테이너 실행)
- `simulator_node.py`: 명령을 받아 록스텝으로 한 걸음씩 움직이고 CSV 기록(행동). 수업 판은 `start_wait`. (컨테이너 실행)
- `point_robot_launch.py`: 세 노드와 launch 인자, `float_arg`, `on_exit=Shutdown()`. (컨테이너 실행)
- `b21_practice_check.sh`: 잡음 없이 1장과 같은 답인지 확인. (컨테이너 실행, 숫자는 `lockstep_replay.py`와도 같음)
- `b22_practice_gains.sh`: 이득 0.5, 1.5, 12로 세 번 돌려 CSV를 남김. (컨테이너 실행, 숫자는 `lockstep_replay.py`와도 같음)
- `b23_practice_plot_host.py`: CSV 세 개로 경로와 남은 거리 그래프, 세 숫자. 수업 판은 글꼴 자동 선택. (실행함. CSV는 록스텝 재현과 컨테이너의 b22로 만든 두 가지)
- `log_node.py`: 전압을 DEBUG/INFO/WARN/ERROR로 찍는 노드(once, throttle). (컨테이너 실행)
- `b24_log_levels.sh`: 기본, 전체 DEBUG, 노드만 DEBUG, 노드만 ERROR. (컨테이너 실행)
- `b25_record.sh`: 세 노드 한 판을 `ros2 bag`으로 녹화하고 정보와 로그 보기. (컨테이너 실행)
- `b26_replay.sh`: 측정만 다시 틀어 판단 노드 하나를 이득 1.5/12로 시험. (컨테이너 실행)
- `bag_view.py`: `rosbag2_py`로 녹화의 로그를 보거나 두 녹화의 `/cmd_vel` 비교. (컨테이너 실행)

**보충 (강사)**

- `extra/lockstep_replay.py`: 세 노드의 록스텝 계산을 ROS 없이 한 프로세스에서 재현. b21, b22, b23, 실습 2번의 숫자. (실행함)
- `extra/extra_calcs.py`: P 제어 공비, Float32 반올림, 실행기 흉내, QoS 큐와 연결 규칙. (실행함)
- `extra/pointbot.py`: 1장 점 로봇 사본(`lockstep_replay.py`가 가져다 씀).

---

## 스스로 점검 문제

1. 카메라 처리와 모터 명령을 한 고리에 넣으면 생기는 문제 두 가지는 무엇입니까? 노드로 나누면 각각 어떻게 풀립니까?
2. (슬라이드 22) ROS 2에 대한 설명으로 맞는 것은? 가) 윈도우를 대신하는 로봇용 운영 체제다 나) 중앙 관리 프로그램이 죽으면 새 연결을 못 만든다 다) 파이썬 노드와 C++ 노드가 같은 토픽으로 대화할 수 있다 라) spin은 콜백을 한 번 부르고 바로 끝난다. 나와 라는 왜 틀렸습니까?
3. 내 노드에서 DDS까지 메시지가 내려가는 층 넷을 순서대로 적고, RMW가 있어서 좋은 점을 말하십시오.
4. 강의실에서 옆 사람의 노드와 토픽이 내 컨테이너에 보입니다. 막는 방법 두 가지는?
5. `docker run`을 두 번 하면 왜 두 번째 터미널에서 `ros2 run battery_demo ...`이 `Package not found`가 될 수 있습니까?
6. `first_node.py`에서 `rclpy.spin(node)` 줄을 지우면 무엇이 찍힙니까?
7. `Twist`의 `angular.z = 0.5`는 어느 방향으로 1초에 몇 도 도는 명령입니까?
8. `velocity.linear.x = 1`을 넣고 발행하면 프로세스가 끝난 상태 134로 죽습니다. 134는 어떻게 나온 숫자이고, 왜 `try`로 잡을 수 없습니까? 개발 중에 미리 알아채려면?
9. 12.4를 `Float32`로 보내면 `12.399999618530273`이 됩니다. 이 근처에서 float32의 눈금 간격을 식으로 구하십시오. 12.5는 왜 그대로입니까?
10. (슬라이드 43) 구독 노드에 메시지가 하나도 안 옵니다. 가장 먼저 무엇을 확인합니까? 그 숫자가 1, 1인데도 안 오면?
11. 네임스페이스가 `/robot2`인 노드에서 `battery_voltage`, `/battery_voltage`, `~/status`의 전체 이름은?
12. 카메라 드라이버가 BEST_EFFORT로 발행합니다. 내 노드가 `create_subscription(Image, "image", cb, 10)`으로 구독하면 어떻게 됩니까? 고치는 법은?
13. 깊이 3인 큐에 구독자가 처리하지 못하는 동안 0~9를 몰아 넣으면 무엇이 남습니까? 위치 토픽의 깊이를 작게 두는 이유는?
14. 지도 토픽을 늦게 띄운 노드도 받게 하려면 발행자와 구독자의 QoS를 어떻게 둡니까?
15. (슬라이드 64) 통신 방식을 잘못 고른 것은? 가) 라이다 스캔 30Hz → 토픽, BEST_EFFORT 나) 그리퍼 켜기 → 서비스 다) 방 끝까지 30초 이동 → 서비스 라) 최대 속도 설정 → 파라미터
16. 타이머 콜백 안에서 `client.call(...)`을 부르면 왜 멈춥니까? 해결책 두 가지는?
17. `speed_limiter.py`에서 검사 함수를 `declare_parameter` 뒤에 걸면 `--ros-args -p max_speed:=2.0`으로 띄웠을 때 어떻게 됩니까?
18. `ros2 param set /speed_limiter max_speed 1`은 성공합니까? 오류 메시지의 숫자 뜻은?
19. 한 노드에 0.01초 모터 타이머와 0.2초 걸리는 카메라 타이머가 있습니다. `MultiThreadedExecutor(num_threads=2)`만 쓰고 그룹을 나누지 않으면 모터의 최대 간격은 얼마입니까? 왜 그렇습니까?
20. 1970년부터 센 초를 float64 하나로 적으면 왜 나노초를 담을 수 없습니까? 눈금 간격을 구하십시오.
21. `use_sim_time`을 켠 노드의 1초 타이머가 한 번도 불리지 않습니다. 가장 먼저 의심할 것은?
22. `'battery_publisher = battery_demo.battery_publisher:main'` 한 줄의 세 부분은 각각 무엇입니까?
23. `.action` 파일의 세 부분의 순서는? 액션은 속으로 어떤 통로들로 이루어져 있습니까?
24. (슬라이드 89) 액션 서버가 기본 Executor(스레드 하나)로 돌면? 가) 목표를 아예 받지 못한다 나) 실행 중에 온 취소 요청을 실행이 끝날 때까지 처리 못 한다 다) 피드백이 결과보다 늦게 도착한다 라) 아무 차이가 없다
25. 목표 (2, 1)의 피드백 1.736, 1.236, 0.736, 0.243, 0.048, 0.009를 식으로 설명하십시오. 4초 칸이 0.243인 이유는?
26. 점 로봇 세 노드를 록스텝으로 돌리는 방법을 단계로 적으십시오. 명령에 `stamp`를 복사하지 않으면?
27. 이산 비례 제어에서 $e_{k+1} = (1 - KT)e_k$를 유도하고, $T = 0.1$일 때 넘침이 시작되는 이득과 발산하는 이득을 구하십시오.
28. 잡음 0.02m에서 이득 12가 이득 1.5보다 떨리는 이유를 식으로 설명하십시오.
29. (슬라이드 108) 시뮬레이터를 MuJoCo로 바꾸면 고쳐야 할 노드는? 가) 판단 노드 나) 센서 노드 다) 시뮬레이터 노드만 라) 세 노드 모두. 진짜 로봇이면 무엇을 더 확인합니까?
30. `log_node.py`의 경고 분기는 몇 번 불리고 몇 줄 찍힙니까? `battery_logger`를 WARN 수준으로 띄우면 몇 줄입니까?
31. 녹화 정보의 `Messages: 262`는 어떻게 나온 수입니까? 이득 12로 재생했을 때 가장 큰 차이 20.927 m/s는 왜 나옵니까?

---

## 스스로 점검 문제 답

1. 첫째, 느린 일이 박자를 정합니다. 명령 간격이 카메라 처리 시간 0.05초가 되어 100Hz가 필요한 모터가 20Hz로 돕니다. 둘째, 한 곳의 오류가 전체를 멈춥니다. 4번째 사진의 예외가 고리를 빠져나와 0.20초에 모터 명령도 끊깁니다. 노드로 나누면 모터 노드는 자기 주기를 지키고(주기 분리), 카메라 노드가 죽어도 모터 노드는 살아 있습니다(고장 격리).
2. 다. 가는 틀렸습니다. ROS 2는 리눅스 위에서 도는 프로그램 묶음입니다. 나는 ROS 1(`roscore`)의 설명입니다. ROS 2는 DDS로 중앙 없이 서로 찾습니다. 라는 틀렸습니다. spin은 shutdown이나 Ctrl+C까지 끝없이 기다리며 콜백을 부릅니다.
3. rclpy → rcl → RMW → DDS. RMW가 어댑터라서 DDS 구현(Fast DDS, Cyclone DDS 등)을 코드 수정 없이 바꿔 끼울 수 있습니다.
4. `ROS_DOMAIN_ID`에 서로 다른 번호를 주거나, `docker run`에 `--network none`을 붙입니다.
5. `docker run`을 또 하면 별개의 컨테이너가 생깁니다. 앞 컨테이너의 `/tmp/ws` 빌드 결과는 거기에 없습니다. 같은 컨테이너에 들어가려면 `docker exec -it <이름> bash`를 쓰고, 새 셸마다 `source /tmp/ws/install/setup.bash`를 합니다.
6. `__init__`의 "노드를 시작했다" 한 줄만 찍히고 끝납니다. 타이머는 등록됐지만 콜백을 불러 줄 spin이 없습니다(2026-12-02 컨테이너에서 확인).
7. 위에서 볼 때 반시계(왼쪽)로, $0.5\ \text{rad/s} \times 57.3 \approx 28.6°$를 돕니다.
8. 셸은 신호로 죽은 프로세스를 $128 + \text{신호 번호}$로 알립니다. C 코드의 `abort()`가 SIGABRT(6)를 내므로 134입니다. C 층이 직렬화하다 프로세스를 끝낸 것이라 `try`로 잡을 수 없습니다. `ROS_PYTHON_CHECK_FIELDS=1`을 켜면 값을 넣는 순간 `AssertionError`가 납니다. 실수 칸에는 `1.0`, 계산 결과는 `float(...)`.
9. $12.4 = 1.55 \times 2^3$이라 지수 3. 간격 $= 2^3 \times 2^{-23} = 2^{-20} \approx 9.54\times10^{-7}$, 최대 반올림 오차는 그 절반 $\approx 4.77\times10^{-7}$. 실제 오차는 $-3.81\times10^{-7}$. $12.5 = 1100.1_2$는 2진수로 끝나서 정확히 표현됩니다.
10. `ros2 topic info /토픽`의 발행자·구독자 수와 타입(답 나). 0이면 이름 오타나 타입 차이입니다. 1, 1인데 안 오면 QoS(신뢰성, 지속성)를 `ros2 topic info --verbose`로 봅니다.
11. `/robot2/battery_voltage`, `/battery_voltage`, `/robot2/<노드 이름>/status` (예: `/robot2/battery_monitor/status`).
12. 숫자 10은 RELIABLE이라 BEST_EFFORT 발행자와 연결되지 않습니다. 오류 없이 메시지만 안 옵니다. `qos_profile_sensor_data`(BEST_EFFORT, 깊이 5)로 구독합니다.
13. `['7', '8', '9']`. 위치처럼 최신 값만 중요한 토픽은 밀린 옛날 값을 처리하면 늦은 측정으로 판단하게 됩니다.
14. 둘 다 `TRANSIENT_LOCAL`(깊이는 1이면 마지막 판). 발행자가 최근 메시지를 들고 있다가 늦게 온 구독자에게 건넵니다.
15. 다. 30초 걸리는 이동은 피드백과 취소가 필요하니 액션입니다. 덧붙일 질문(지도처럼 늦게 들어온 노드도 받아야 하는 토픽의 지속성)의 답은 TRANSIENT_LOCAL입니다.
16. `call()`은 응답을 기다리며 멈추는데, 응답 도착을 처리할 spin(스레드 하나)은 그 콜백이 끝나기를 기다립니다. 서로 기다려 교착입니다. 해결: `call_async`와 `add_done_callback`, 또는 콜백 그룹을 나누고 `MultiThreadedExecutor`.
17. 시작 값은 검사를 거치지 않아 2.0m/s로 시작해 버립니다(원고: `pointbot의 최대 속도 2.0m/s로 시작`). 검사를 먼저 걸면 `InvalidParameterValueException`으로 노드가 뜨지 않습니다.
18. 실패합니다. 명령줄의 `1`은 정수라 실수 파라미터의 타입 검사에서 `Wrong parameter type, expected '3' got '2'`로 거절됩니다(2 = 정수, 3 = 실수, 4 = 문자열). 슬라이드 61의 그림대로 검사 함수에 닿기 전에 걸립니다(2026-12-02 컨테이너에서 `ros2 param set /speed_limiter max_speed 1`로 확인).
19. 약 0.2초(정확히는 0.21초 근처). 그룹을 주지 않으면 두 타이머가 노드의 기본 그룹(MutuallyExclusive) 하나에 들어가서, 스레드가 둘이어도 하나씩만 돕니다. 슬라이드 71의 실측 0.216/0.214초, `extra_calcs.py`의 흉내 0.21초.
20. $1.8\times10^9 \approx 2^{30.7}$이라 지수 30. float64 가수 52비트의 눈금 간격은 $2^{30-52} = 2^{-22} \approx 2.4\times10^{-7}$초 = 약 240ns. 그래서 `sec`, `nanosec` 정수 둘로 나눠 적습니다.
21. `/clock`을 발행하는 노드가 없는지. 없으면 시계가 0에 멈춰 타이머가 불리지 않습니다.
22. `battery_publisher` = 실행 이름(`ros2 run`에 쓰는 이름), `battery_demo.battery_publisher` = 패키지.모듈, `main` = 실행할 함수.
23. 목표 → 결과 → 피드백(파일 안 순서). 서비스 3개(`send_goal`, `get_result`, `cancel_goal`)와 토픽 2개(`feedback`, `status`).
24. 나. 취소 요청을 받는 것도 콜백이라 실행 콜백이 끝날 때까지 차례가 오지 않습니다. 덧붙일 질문의 답은 `use_sim_time`.
25. 속도는 $\min(1.5e, 0.5)$. $e > 0.333$이면 한 걸음에 0.05m씩(1초에 0.5m): 2.236 → 1.736 → 1.236 → 0.736. $e \le 0.333$이면 한 걸음에 0.85배. 3초 뒤 0.736에서 9걸음은 0.05씩 가서 0.286, 마지막 한 걸음은 0.85배라 0.243. 그 뒤 1초마다 $0.85^{10} = 0.197$배: 0.048, 0.009(0.01 아래라 멈춤).
26. ① 시뮬레이터가 위치를 stamp $t_k$와 함께 알림 ② 센서가 머리말을 복사해 측정 발행 ③ 판단이 측정의 stamp를 명령에 복사 ④ 시뮬레이터는 stamp가 $t_k$인 명령만 받아 한 걸음, 아니면 버림 ⑤ 80걸음 뒤 CSV, `Shutdown`. 난수는 (씨앗, stamp)와 (7, 걸음)으로 고정. stamp를 복사하지 않으면 명령의 stamp가 0이라 걸음 0 말고는 모두 버려져 로봇이 한 걸음 가고 멈춥니다(코드를 읽고 판단).
27. $v_k = Ke_k$, $p_{k+1} = p_k + v_kT$에서 $e_{k+1} = e_k - KTe_k = (1-KT)e_k$. 넘침은 $KT > 1$, 즉 $K > 10$. 발산은 $KT > 2$, 즉 $K > 20$(속도 제한이 없을 때).
28. 잡음 $n$이 섞이면 $e_{k+1} = re_k + KTn_k$이고 정상 상태 표준 편차는 $\sigma_e = KT\sigma/\sqrt{1-r^2}$. $K = 1.5$: 0.0057m, $K = 12$: 0.0245m(속도 제한 때문에 실제 0.020m). 직관으로는 2cm 잡음에 12를 곱한 0.24 m/s로 고치러 달려갑니다.
29. 다. 시뮬레이터 노드만 바꿉니다. 판단과 센서 노드는 토픽 이름과 타입만 맞으면 그대로 씁니다. 진짜 로봇이면 `use_sim_time`을 끄고, 센서 드라이버의 QoS(BEST_EFFORT인지)를 확인합니다.
30. 7번 불리고(11.72~11.24V) 0.5초 제한으로 3줄. WARN 수준이면 WARN 3 + ERROR 2 = 5줄(INFO "배터리 감시 시작"은 안 보임). ERROR 수준이면 2줄.
31. `/cmd_vel`, `/measured_position`, `/true_position`이 80걸음에 80개씩 240개, `/rosout` 22개, 합 262. 20.927은 첫 걸음 명령 차이입니다. 판단 노드는 자르지 않은 $K(g - \hat p)$를 내고, 첫 측정이 원점 근처라 $(12 - 1.5)\times 2 \approx 21$ m/s.

### 직접 실행 답 (슬라이드 21, 42, 63, 88, 107)

- 19차시 1번: `lyrical`, `Python 3.14.4`(원고). 2번: 0.08초에 멈춤, 명령 [0.02, 0.04, 0.06], 간격 0.02초(직접 계산). 3번: 7줄(2026-12-02 컨테이너에서 확인).
- 20차시 1번: 경고 전압 12.2면 12.1, 11.9, 11.7V가 `[WARN]`이라 3줄(컨테이너에서 확인). 2번: `Float32`로 12.0은 `12.0`, 12.1은 `12.100000381469727`(직접 계산한 32비트 값. 컨테이너에서 메시지를 직렬화해 확인). `Float64`로 12.1을 보내면 `12.1`. 3번: `Robot_1`은 됨(영문자로 시작, 대문자 허용), `1robot`은 숫자로 시작해서 안 됨. 네임스페이스 robot2의 노드에서 `/battery_voltage`는 절대 이름이라 그대로 `/battery_voltage`(슬라이드 38, 39의 규칙. 컨테이너에서 확인).
- 21차시 1번: BEST_EFFORT 발행자 + `qos_profile_sensor_data`(BEST_EFFORT) 구독자는 연결됩니다. 깊이 5에 10개를 몰아 보내면 `['5', '6', '7', '8', '9']`(큐 모델로 직접 계산. 컨테이너에서 `b12`의 깊이를 5로 바꿔 확인). 2번: `[False, True, False]`의 첫 응답은 "이미 꺼져 있다"(`success False`), 그다음 "모터를 켰다", "모터를 껐다"(컨테이너에서 확인). 3번: 1.0은 통과($0 < 1.0 \le 1.0$), 0.0은 검사 함수가 거절, 정수 1은 타입 검사에서 거절(`expected '3' got '2'`, 컨테이너에서 확인).
- 22차시 1번: 스레드 2개 + 그룹 안 나눔은 약 0.2초(슬라이드 71 실측 0.216/0.214, 컨테이너에서도 0.2초). 2번(수업 판 서버, 검산 스크립트로 재현하고 2026-12-02 컨테이너에서 같은 숫자를 확인): (4.0, 3.1)은 거리 5.061m라 거절. (4.0, 3.0)은 거리가 정확히 5.000m라 받아들여지고, 피드백 4.5, 4.0, 3.5, 3.0, 2.5, 2.0, 1.5, 1.0, 0.5, 0.113으로 1초에 0.5m씩 줄다가 100걸음(10초)을 다 써서 **실패: 남은 거리 0.113m**($94$걸음 동안 $-0.05$로 0.3m, 그다음 $0.3 \times 0.85^6 = 0.113$). 원고 판 서버라면 "성공: 0.113m"로 나왔을 것입니다. 셋째 (4.0, 3.1)은 서버의 지금 위치 (3.909, 2.932)에서 0.191m라 받아들여지고, 피드백 0.038 뒤 19걸음 만에 성공 0.009m. 도전(허용 오차 0.2): 둘째 목표가 97걸음에 0.184m가 되어 성공 0.184m, 셋째는 0.257m에서 2걸음 만에 성공 0.186m.
- 23차시 1번: `--show-args`는 `gain`, `noise`, `slip`, `record`, `start_wait`(수업 판)를 보입니다(컨테이너에서 확인). 2번: 이득 3.0은 8초 뒤 0.003m, 마지막 2초 평균 0.010m, 가장 멀 때 0.018m. 이득 6.0은 0.004, 0.013, 0.026m(`lockstep_replay.py` 직접 실행). 평균으로 보면 3.0이 1.5(0.013)보다 낫고 6.0은 1.5와 비슷합니다. 3번: 수업 판 launch는 `실수_인자`로 감싸므로 `gain:=2`도 2.0으로 넘어가 판단 노드가 살아남습니다. `ParameterValue` 없이 넘기면 죽습니다(원고). 4번: `battery_logger`를 WARN으로 띄우면 5줄(WARN 3 + ERROR 2). 녹화를 `--topics` 없이 통째로 틀면 녹화 안의 `/cmd_vel` 80개도 함께 재생되므로, 새로 녹화한 `/cmd_vel`에는 판단 노드의 80개와 재생된 80개가 섞여 160개쯤이 됩니다(슬라이드 힌트 "녹화에는 /cmd_vel 도 들어 있다"에서 추론. 2026-12-02 컨테이너에서 녹화 전체를 틀었더니 새 녹화의 `/cmd_vel`이 160개였습니다).
