# 5장 ROS 2 기초 코드 영문판 (05-ros2-basics)

이 폴더에는 "파이썬 완전 백과사전 3권" 5장(ROS 2 기초, 19~23차시, 수업일 2026-11-19)의 예제를 영어 이름으로 다시 쓴 파일이 있습니다. 기준은 수업 판입니다. 로봇 과정 저장소의 커밋 `5503f20`(2026-11-19 11:19)에 들어 있는 `src/05-ros2-basics/`를 `git archive`로 꺼내 옮겼습니다. 학습자의 커밋 안 된 수정은 없었습니다. 바뀐 것은 이름, 주석, 독스트링(docstring), 출력 문구, 임시 파일 경로뿐이고 계산과 순서는 원본과 같습니다. 각 파일 첫 줄에 원본 파일 이름이 있습니다.

- 파이썬 29개(본 폴더 26개, `extra/` 3개), 셸 스크립트 20개, PowerShell 1개
- `outputs/`: 이 PC에서 실제로 돌린 영문판의 출력(txt 4개, png 1개)
- 원본 폴더의 `README.md`(수업 안내문)는 옮기지 않았습니다.

## 한글 파일 이름 대응표

| 원본 | 영문판 |
|---|---|
| `첫노드.py` | `first_node.py` |
| `책환경.sh` | `book_env.sh` |
| `정수발행.py` | `int_field_publish.py` |
| `배터리발행.py` | `battery_publisher.py` |
| `배터리구독.py` | `battery_monitor.py` |
| `모터서버.py` | `motor_server.py` |
| `모터스위치.py` | `motor_switch.py` |
| `속도제한노드.py` | `speed_limiter.py` |
| `패키지만들기.sh` | `make_package.sh` |
| `인터페이스패키지.sh` | `interface_package.sh` |
| `점로봇.py` | `pointbot.py` |
| `이동서버.py` | `move_server.py` |
| `이동클라이언트.py` | `move_client.py` |
| `배터리_launch.py` | `battery_launch.py` |
| `센서노드.py` | `sensor_node.py` |
| `판단노드.py` | `judge_node.py` |
| `시뮬레이터노드.py` | `simulator_node.py` |
| `점로봇_launch.py` | `point_robot_launch.py` |
| `로그노드.py` | `log_node.py` |
| `녹화보기.py` | `bag_view.py` |
| `보충/점로봇.py` | `extra/pointbot.py` |
| `보충/록스텝_재현.py` | `extra/lockstep_replay.py` |
| `보충/보충_계산.py` | `extra/extra_calcs.py` |

`b01`~`b26` 파일은 이름이 같습니다. 식별자 대응은 `../glossary.md`의 "5장" 절에 있습니다.

## 차시별 파일

"실행"은 이 PC에서 직접 돌렸는지입니다. 돌리지 못한 파일은 컴파일(`python -m py_compile`) 또는 문법 검사(`bash -n`)만 했습니다.

**19차시: 왜 나누나, 첫 노드**

- `b01_one_program.py`: 카메라 처리와 모터 명령을 한 고리에 넣은 흉내. 4번째 사진에서 전체가 멈춤. (실행함, 숫자 일치)
- `b02_docker_run.sh` / `b02_docker_run_windows.ps1`: 책 이미지 빌드와 컨테이너 실행(bash 판 / PowerShell 판). (Docker 없음)
- `b03_env_check.sh`: ROS 2 배포판, 파이썬 판, 통신 미들웨어(RMW), 패키지 수. (Docker 없음)
- `first_node.py`: 0.5초마다 박자를 세고 세 박자 뒤 끝나는 첫 노드. (ROS 없음)
- `book_env.sh`: 로그 모양과 표준 출력 설정, 뒤에서 띄우는 함수 `run_bg`. (셸 도우미)
- `b04_run_first.sh`: `book_env.sh`를 불러오고 `first_node.py` 실행. (ROS 없음)

**20차시: 토픽**

- `b05_interface_show.sh`: `Float32`, `Twist`, `PointStamped`의 칸과 메시지 타입 수. (ROS 없음)
- `b06_msg_python.py`: 메시지 만들기와 칸 채우기. (ROS 메시지 패키지 필요)
- `int_field_publish.py`, `b07_msg_int.sh`: 실수 칸에 정수 1을 넣고 발행하는 실험. (ROS 없음)
- `battery_publisher.py`: 0.2초마다 전압을 다섯 번 발행. (ROS 없음)
- `battery_monitor.py`: 전압을 구독해 12V 아래면 경고. (ROS 없음)
- `b08_battery_pubsub.sh`: 두 노드를 함께 실행. (ROS 없음)
- `b09_name_rule.py`: 노드 이름과 토픽 이름 규칙 시험. (ROS 없음)
- `b10_topic_cli.sh`: `ros2 node`, `ros2 topic` 명령 모음. (ROS 없음)

**21차시: QoS, 서비스, 파라미터**

- `b11_qos_reliability.py`: 신뢰성 네 조합, 기본 프로파일과 센서 프로파일. (ROS 없음)
- `b12_qos_history.py`: 기록 깊이 3/10, 지속성 VOLATILE/TRANSIENT_LOCAL. (ROS 없음)
- `motor_server.py`: `SetBool` 서비스 서버. 이미 그 상태면 거절. (ROS 없음)
- `motor_switch.py`: 켜기, 다시 켜기, 끄기를 요청하는 클라이언트. 수업 판의 시간 초과 처리 포함. (ROS 없음)
- `b13_service.sh`: 서버를 띄우고 파이썬과 명령줄로 호출. (ROS 없음)
- `speed_limiter.py`: `max_speed` 파라미터와 검사 함수. (ROS 없음)
- `b14_param_cli.sh`: `ros2 param list/get/set/dump`. (ROS 없음)

**22차시: 실행기, 시간, 패키지, 액션**

- `b15_executor.py`: 실행기와 콜백 그룹에 따른 모터 콜백 최대 간격. (ROS 없음, 같은 규칙의 흉내는 `extra/extra_calcs.py`로 실행함)
- `b17_stamp.py`: `PointStamped` 머리말과 "0.3초 전의 세상". (ROS 없음)
- `b16_sim_time.py`: `/clock`과 `use_sim_time`. 수업 판의 import 수정 포함. (ROS 없음)
- `make_package.sh`: ament_python 패키지를 만들어 빌드하는 함수 `make_package`. (셸 도우미)
- `b18_package.sh`: `battery_demo` 패키지 빌드와 `ros2 run`. (ROS 없음)
- `interface_package.sh`: `MoveTo.action` 인터페이스 패키지 빌드. (셸 도우미)
- `pointbot.py`: 1장 점 로봇의 `limit_speed`, `move`, `measure_position`. (불러오기용, `extra/lockstep_replay.py`를 통해 실행함)
- `move_server.py`: 점 로봇을 목표까지 움직이는 액션 서버. 수업 판의 허용 오차와 `abort()` 포함. (ROS 없음)
- `move_client.py`: 끝까지 가기, 너무 먼 목표, 도중 취소. 수업 판의 서버 확인 포함. (ROS 없음)
- `b19_action.sh`: 인터페이스 빌드, 서버, `ros2 action list`, 클라이언트. (ROS 없음)

**23차시: launch, 점 로봇 세 노드, 로그와 녹화**

- `battery_launch.py`, `b20_launch.sh`: 로봇 두 대의 배터리 노드를 이름공간으로 나눠 띄움. (ROS 없음)
- `sensor_node.py`: 진짜 위치에 잡음을 섞어 측정으로 발행(감지). (ROS 없음)
- `judge_node.py`: 잰 위치로 비례 제어 명령 발행(판단). (ROS 없음)
- `simulator_node.py`: 명령을 받아 록스텝(lockstep)으로 한 걸음씩 움직이고 CSV 기록(행동). 수업 판의 `start_wait` 포함. (ROS 없음)
- `point_robot_launch.py`: 세 노드, launch 인자, `float_arg`, `on_exit=Shutdown()`. (ROS 없음)
- `b21_practice_check.sh`: 잡음 없이 1장과 같은 답인지 확인. (ROS 없음, 숫자는 `extra/lockstep_replay.py`로 확인)
- `b22_practice_gains.sh`: 이득 0.5, 1.5, 12로 세 번 돌려 CSV를 남김. (ROS 없음, 숫자는 `extra/lockstep_replay.py`로 확인)
- `b23_practice_plot_host.py`: CSV 세 개로 경로와 남은 거리 그래프, 세 숫자. (실행함, CSV는 록스텝 재현으로 만듦)
- `log_node.py`, `b24_log_levels.sh`: 전압을 DEBUG/INFO/WARN/ERROR로 찍는 노드(once, throttle). (ROS 없음)
- `bag_view.py`, `b25_record.sh`, `b26_replay.sh`: `ros2 bag` 녹화, 녹화 속 로그 보기, 판단 노드만 다시 돌려 비교. (ROS 없음)

**보충 (`extra/`)**

- `extra/pointbot.py`: `pointbot.py`와 같은 내용. `extra/` 안의 파일이 불러 씁니다.
- `extra/lockstep_replay.py`: 세 노드의 계산을 ROS 없이 한 프로세스에서 재현. (실행함, 숫자 일치)
- `extra/extra_calcs.py`: 비례 제어 공비, Float32 반올림, 실행기 흉내, 큐, 신뢰성 규칙. (실행함, 숫자 일치)

## 실행 방법

수업 환경(Windows + Docker Desktop + 책 이미지 `python-book-ros:lyrical`)에서는 수업과 같습니다. 이 폴더를 컨테이너의 `/src`에 연결하고(`b02_docker_run_windows.ps1`), 컨테이너 안에서 `bash /src/b04_run_first.sh`처럼 실행합니다. 셸 스크립트들이 `/src/book_env.sh`, `/src/first_node.py` 같은 영문 이름을 부르도록 함께 바꿨으니 이 폴더를 통째로 연결해야 합니다.

ROS 없이 돌릴 수 있는 것은 다음과 같습니다.

```
python b01_one_program.py
cd extra
python lockstep_replay.py
python extra_calcs.py
```

`b23_practice_plot_host.py`는 `path_gain_0.5.csv`, `path_gain_1.5.csv`, `path_gain_12.0.csv`가 있는 폴더에서 실행합니다. 컨테이너가 없으면 `extra/lockstep_replay.py`의 `run_lockstep(gain, 0.02, 0.2)` 결과를 `np.savetxt(..., delimiter=",", header="x,y", comments="")`로 저장해 같은 CSV를 만들 수 있습니다. 이 폴더의 검증도 그렇게 했습니다.

## 이름과 경로에서 바꾼 것

- PEP 8을 따릅니다. 클래스는 `CapWords`(`FirstNode`, `BatteryMonitor`), 함수와 변수는 `lower_snake_case`, 고정값은 대문자 상수(`WARN_VOLTAGE`, `SAFETY_LIMIT`, `PERIOD`, `GAIN`, `TOLERANCE`)입니다.
- ROS 안의 이름(노드, 토픽, 서비스, 액션, 파라미터, 패키지, 실행 이름)은 원래 영어라 그대로입니다. 예: `first_node`, `battery_voltage`, `enable_motor`, `move_to`, `max_speed`, `point_robot`, `sensor`.
- 1장 모듈은 `point_robot.pointbot`으로 들어갑니다. 패키지 이름과 모듈 이름이 같아지는 것(`point_robot.point_robot`)을 피했습니다.
- 임시 파일 경로도 영어로 바꿨습니다. 같은 경로를 쓰는 줄은 모두 함께 바꿨습니다.

| 원본 | 영문판 | 쓰는 파일 |
|---|---|---|
| `/tmp/구독.txt` | `/tmp/monitor.txt` | b08, b10 |
| `/tmp/발행.txt` | `/tmp/publisher.txt` | b08 |
| `/tmp/서버.txt` | `/tmp/server.txt` | b13 |
| `/tmp/노드.txt` | `/tmp/node.txt` | b14 |
| `/tmp/설정.yaml` | `/tmp/params.yaml` | b14 |
| `/tmp/빌드.txt` | `/tmp/build.txt` | make_package.sh, interface_package.sh, b18 |
| `/tmp/감시.txt` | `/tmp/watch.txt` | b18 |
| `/tmp/이동서버.txt` | `/tmp/move_server.txt` | b19 |
| `/tmp/전부.txt` | `/tmp/all.txt` | b24 |
| `/tmp/녹화` | `/tmp/bag_run` | b25, b26 |
| `/tmp/다시_<이득>` | `/tmp/replay_<gain>` | b26 |

- 출력 문구를 찾는 줄도 함께 바꿨습니다. `b22_practice_gains.sh`의 `grep "마지막 위치"`는 `simulator_node.py`의 로그가 영어가 되었으므로 `grep "Last position"`입니다.
- `bag_view.py`의 명령 인자 `로그`/`비교`는 `logs`/`compare`입니다(`b25`, `b26`에서 함께 바꿈).
- `b09_name_rule.py`의 `"배터리감시"`, `"배터리"`는 한글 이름이 거절되는 것을 보이는 시험 값이라 그대로 두었습니다. 이 폴더의 코드에 남은 ASCII 밖 글자는 이것뿐입니다(첫 줄의 원본 파일 이름 제외).
- `b23_practice_plot_host.py`의 운영 체제별 한글 글꼴 선택 줄(`platform`, `font.family`)은 뺐습니다. 영문판 그림에는 한글이 없습니다. 2일차 영문판과 같은 규칙입니다. `axes.unicode_minus = False`는 남겼습니다.
- `make_package.sh`에서 "bash 변수 이름에는 한글을 쓸 수 없어서 영어로 적었다"는 주석은 뺐습니다. 영문판에서는 뜻이 없습니다.
- 줄 번호: 영문판은 맨 위에 원본 파일 이름 줄이 하나 더 있고, 그 아래는 원본과 줄마다 맞습니다. 예외는 `b23_practice_plot_host.py`(글꼴 관련 5줄 빠짐)와 `make_package.sh`(주석 1줄 빠짐)입니다.
- `b12_qos_history.py`의 메시지 내용 `"지도 1판"`, `"지도 2판"`은 `"map v1"`, `"map v2"`입니다.

## 확인한 방법과 결과

1. 원본(커밋 판)과 영문판을 각각 다른 임시 폴더에 복사하고, 같은 파이썬(`C:/opt/sesac/machine-learning/.venv`, Python 3.14, NumPy)으로 `MPLBACKEND=Agg`에서 실행했습니다. 로봇 과정 `.venv`는 리눅스용이라 이 PC에서 쓸 수 없었습니다.
2. 화면 출력에서 숫자만 정규식으로 뽑아 순서대로 비교했습니다. 4개 모두 같았습니다.

| 파일 | 숫자 일치 | 저장 파일 |
|---|---|---|
| `b01_one_program.py` | 예 (8개) | `outputs/b01_one_program.txt` |
| `extra/lockstep_replay.py` | 예 (69개) | `outputs/lockstep_replay.txt` |
| `extra/extra_calcs.py` | 예 (19개) | `outputs/extra_calcs.txt` |
| `b23_practice_plot_host.py` | 예 (18개) | `outputs/b23_practice_plot_host.txt`, `outputs/ros_point_robot.png` |

3. `b23`의 그림은 크기(1900×760)가 같고 글자가 있는 자리만 다릅니다(전체 화소의 6.83%). 원본은 한글 제목과 범례, 영문판은 영어입니다. 입력 CSV는 ROS 실행 결과가 아니라 록스텝 재현으로 만든 것입니다. 노트(`../../ch5/notes.md`)에 따르면 록스텝 재현의 숫자는 슬라이드의 ROS 실행 숫자와 같습니다.
4. 파이썬 29개 모두 `py_compile` 통과, 셸 스크립트 20개 모두 `bash -n` 통과.
5. ruff 0.17.3으로 로봇 저장소의 규칙(`E, F, I, B, UP, N, RUF, SIM, PERF`)을 적용했습니다. N(이름) 지적은 0개입니다. 남은 것은 원본 모양에서 나온 것이라 고치지 않았습니다.
   - E501(한 줄 88자 초과) 212개: 교재 코드는 한 줄을 길게 쓰고, 영어 문구가 더 깁니다.
   - I001 3개: `b16_sim_time.py`는 import 줄 뒤 주석의 빈칸 수, `sensor_node.py`와 `simulator_node.py`는 `point_robot` 패키지를 따로 묶은 것. `point_robot`은 컨테이너에서 빌드되는 패키지라 ruff가 바깥 패키지로 봅니다. 원본과 같은 묶음입니다.
   - B905 2개, RUF007 1개(`zip()`): 원본과 같은 줄입니다.

## 이 PC에서 돌리지 못한 것

이 PC에는 Docker도 ROS 2도 없습니다(`docker` 명령 없음, 2026-11-24 확인). 그래서 rclpy를 쓰는 파이썬 파일(`first_node.py`, `b06`, `b09`, `b11`, `b12`, `b15`, `b16`, `b17` 등)과 launch 파일, 셸 스크립트 전부는 실행하지 못했습니다. 이 파일들의 출력은 `outputs/`에 없습니다. 원고와 슬라이드에 실린 출력은 `../../ch5/notes.md`의 각 차시 "예제 출력"에 출처와 함께 있습니다. 영문판으로 돌리면 문구만 영어로 바뀌고 숫자는 같아야 합니다. 컨테이너에서 확인해 보는 것이 남은 일입니다.
