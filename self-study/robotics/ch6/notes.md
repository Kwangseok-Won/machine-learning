# 6장 복습 노트: URDF와 시각화 (24~28차시)

작성일 2026-11-26. 수업일은 2026-11-20(금)과 2026-11-23(월) 오전입니다. 11-20 오전에는 5장 교안에 남은 launch 부분을 마친 뒤 25차시를, 오후에는 26차시를 다뤘습니다. 28차시는 11-23 오전에 2026-11-22에 늘린 보강 교안으로 다뤘습니다. 24차시와 27차시는 날짜가 따로 기록되어 있지 않습니다(0절). 이 노트는 다음 단계에서 영문 코드와 웹 페이지로 바뀔 원재료입니다. 이 장의 예제 절반은 Docker 안의 ROS 2(tf2, robot_state_publisher, check_urdf)가 있어야 돕니다. 이 노트를 쓸 때(2026-11-26)는 학습자 PC의 Windows 쪽에서 Docker와 ROS 2를 찾지 못해 그런 예제의 출력을 원고나 슬라이드에서 옮기고 출처를 붙였습니다. ROS 없이 도는 예제(MuJoCo, urdf_parser_py, xacro)는 직접 돌렸습니다. ROS가 필요한 예제도 같은 계산을 ROS 없이 다시 해서 숫자를 확인했습니다. 학습자 PC의 Docker와 ROS 2는 WSL 안에 있습니다. 2026-12-02에 수업 판과 영문판의 ROS 예제를 모두 WSL의 수업 컨테이너에서 돌렸습니다. 결과는 0절의 "컨테이너 실행" 항목에 있습니다.

## 0. 이 노트가 근거로 삼은 자료

- 교안 1: `C:/opt/sesac/robotics/docs/로봇 기초 5일차 URDF와 시각화 (24~28차시).pdf` (113쪽, pdftotext로 추출). 이 노트에서 "슬라이드 n"은 이 교안의 n쪽입니다. 표지는 "5일차"이지만 책 6장이고 수업일은 2026-11-20입니다. 28차시만 2026-11-23 오전입니다. 날짜와 범위의 근거는 학습자가 2026-11-26에 넣은 수업 진도 정리 `C:/opt/sesac/robotics/docs/2026년 11월 16~26일 로봇 AI 수업 정리.md`(같은 반 학생이 수업 기록을 정리한 글)입니다. 거기에는 11-20 오전에 5장 교안의 launch 부분에 이어 25차시(visual, collision, inertial, 예제 팔의 URDF), 11-20 오후에 26차시(xacro, robot_state_publisher가 관절 상태를 TF tree로 바꾸는 법), 11-23 오전에 28차시(SO-101과 myCobot 비교, 손끝 궤적 실습)가 적혀 있습니다. 24차시와 27차시 항목은 없습니다. 그 정리가 적은 교안은 파일 이름 끝이 `_lv1_end_261122`인 나중 판이고, 학습자 PC에는 2026-11-20 07:32에 저장한 이 사본만 있습니다. 파일 시각도 11-20과 맞습니다. PDF 저장 시각 11-20 07:32, 강사가 만든 실습 파일 `lab24.py`~`lab28.py` 11-20 02:18, `개정/` 폴더 11-20 07:29, 그리고 학습자의 커밋 `cf9b115`(11-20 16:14, 메시지 "프로젝트 주제 선정 가이드라인")가 `src/06-urdf/`의 48개 파일을 처음 넣었습니다. 다음 장 폴더 `07-hardware/`는 11-23 09:25에 생겼습니다.
- 교안 2(28차시 보강): `C:/opt/sesac/robotics/docs/로봇 기초 5일차 28차시 SO-101과 myCobot, 손끝 궤적 실습.pdf` (48쪽). 이 노트에서 "보강 n"은 이 교안의 n쪽입니다. 교안 1의 28차시(85~104쪽)를 늘린 판입니다. 사양표 읽기, STS3215 서보 숫자, DH 한 단계씩 그림 4장, 표준 DH와 수정 DH, 역기구학 한 단계씩 그림 2장이 더해졌습니다. 출처 칸에 "확인 2026-11-22"가 여러 번 나오고 PDF 저장 시각은 11-23 09:03입니다. 11-20 수업 뒤에 만든 판입니다. 수업 진도 정리에 따르면 28차시는 11-23 오전에 이 보강 교안으로 다뤘습니다. 28차시 절은 두 교안을 함께 근거로 삼고 쪽수를 둘 다 적습니다.
- 원고: `self-study/guide/web/vol3/06-urdf.md` (1665행). 2026-11-26에 원격 `manuscript-vol3/chapters/06-urdf.md`를 다시 받아 비교했더니 한 글자도 같았습니다. 원고의 절은 6.9 SO-101, 6.10 실습, 6.11 정리입니다. 슬라이드는 그 사이에 6.10 myCobot DH를 끼워 넣어서 실습이 6.11, 정리가 6.12로 밀렸습니다. myCobot과 DH 부분은 원고에 없어서 슬라이드와 예제 파일만 근거로 했습니다.
- 코드: `C:/opt/sesac/robotics/src/06-urdf/` (커밋 판 = 수업 판). 학습자가 커밋하지 않고 고친 파일은 없습니다(`git diff` 비어 있음). 커밋하지 않은 추가는 아래 28보강 폴더 하나입니다. 2026-11-26에 GitHub contents API로 원격 `build-src/vol3/v3c06` 목록을 받아 파일마다 git 해시를 비교했습니다.
  - 교재 예제 32개는 원격과 같습니다. `b01`~`b23`과 도우미 9개(`rotation_tools.py`, `arm_tools.py`, `urdf_kinematics.py`, `arm_urdf.py`, `tf_tools.py`, `two_link_arm.urdf`, `example_arm.urdf.xacro`, `three_joint_arm.urdf.xacro`, `arm_view.launch.py`)입니다. `rotation_tools.py`와 `arm_tools.py`는 3장 폴더의 파일과도 해시가 같습니다.
  - 원격에 없는 수업용 파일: `마이코봇URDF.py`, `b24_mycobot_dh.py`, `b25_mycobot_check.sh`(파일 시각 11-09, DH 부분), `lab24.py`~`lab28.py`(강사가 "원본 교안이 쓰는 실습 파일이 강의 폴더에 없어서 발표자 노트의 설명대로 새로 만들었다"고 적은 직접 실행 파일), `개정/` 폴더(아래 "수업 판과 원고의 차이"), `주제 선정 가이드라인.md`(팀 프로젝트 안내, 이 장 밖이라 다루지 않습니다).
  - 보강 교안이 출처로 적은 `06-urdf/개정/28보강/`의 파일들은 학습자가 2026-11-26 18:05에 `src/06-urdf/로봇 기초 5일차 28보강 코드/`라는 폴더로 넣었습니다. 이 노트를 쓰는 도중에 생겼고 커밋되지 않았습니다(파일 시각은 11-22). 강사의 계산·그림 도구입니다: `so101_계산.py`, `so101_토크.py`, `그림_만들기_28.py`, `그림_dh.py`, `그림_dh_단계.py`, `그림_ik_단계.py`, `렌더_28.py`, `mycobot_메시변환.py`, `pts.npy`, `fig/`(그림 15장). 이 파일들은 `/tmp/soarm`(SO-ARM100 저장소)과 `/tmp/myros2`(mycobot_ros2) 클론을 가정합니다.
- 수업 환경: Windows + Docker Desktop, 5장과 같은 이미지 `python-book-ros:lyrical`. `C:/opt/sesac/robotics/ros/Dockerfile`을 보면 `ros:lyrical-ros-base` 위에 `robot-state-publisher`, `joint-state-publisher`, `tf2-ros-py`, `xacro`, `urdfdom-py`(파이썬 `urdf_parser_py`), NumPy, SciPy를 얹었습니다. `_host`로 끝나는 파일은 Windows의 `uv` 환경에서 돌립니다.
- 이 노트의 실행 환경: `C:/opt/sesac/robotics/.venv`는 11-19부터 리눅스용이라 쓸 수 없습니다. 4장 STATE의 방법대로 스크래치 폴더에 `uv venv --python 3.14`를 만들고 `uv.lock`과 같은 판(Python 3.14.10, MuJoCo 4.0.1, NumPy 2.5.5, SciPy 1.18.1, matplotlib 3.11.2, Pillow 13.0.0)을 깔았습니다. 여기에 PyPI의 `urdf-parser-py 0.0.4`와 `xacro 2.1.1`을 더했습니다. 컨테이너의 ROS 판과 같은 패키지는 아니지만, 아래 출력은 원고와 한 글자도 같았습니다.
  - 수업 판 그대로 돌린 것: `b01`, `b03`, `b06`, `b07`, `b08`, `b09`, `b11`, `b21`, `b24`, `lab25_host.py`. 출력이 원고·슬라이드와 모두 같았습니다.
  - 반만 돌린 것: `b04`(urdf_parser_py 쪽만. check_urdf는 ROS 명령입니다), `b10`(xacro 쪽만).
  - ROS 없이 같은 계산을 다시 한 것(스크래치의 검산 스크립트 `verify_a.py`, `verify_b.py`, `verify_c.py`): `lab24`의 (1)(2), `b05`의 행렬 비교, MuJoCo `euler`의 순서, `b12`의 쿼터니언과 행렬, `b13`(tf2 대신 URDF 순기구학), `b14`, `b15`·`b16`의 행렬 쪽, `b17`·`lab27`(SciPy `Slerp`로 보간), `b19`(tf2 대신 순기구학으로 `arm6_tf.npy`를 만들어 `개정/b20`으로 그림), `b22`(tf2 대신 순기구학으로 `trace.csv`를 만들어 `개정/b23`으로 그림), `lab26`, `lab28`의 세 경우, 슬라이드 30의 collision 여유, 슬라이드 46의 토크 15가지, myCobot 수정 DH와 6자리 반올림 오차, SO-101 파일(2026-11-26에 `TheRobotStudio/SO-ARM100`에서 받은 URDF와 MJCF).
  - 보강 코드: 스크래치 사본에서 `so101_토크.py`(모델 경로만 받은 MJCF로 바꿈), `그림_ik_단계.py`, `그림_dh.py`, `그림_dh_단계.py`를 돌렸고, 찍힌 숫자가 보강 교안·이 노트의 계산과 같았습니다. `렌더_28.py`, `그림_만들기_28.py`, `mycobot_메시변환.py`, `so101_계산.py`는 두 저장소 클론과 메시 파일이 필요해 이 노트 단계에서는 돌리지 않았습니다. 영문 코드 단계(2026-11-26)에서 필요한 파일만 받아(SO-ARM100 커밋 `141aea7`, mycobot_ros2 커밋 `25bec49`) 스크래치에서 경로만 바꿔 네 파일을 모두 돌렸습니다. 렌더를 넣은 F17, F18 그림은 강사의 `fig/` 그림과 글꼴만 다르고, 다시 계산한 화면 좌표는 들어 있는 `pts.npy`와 1.1e-13 화소 안에서 같았습니다. 자세한 결과는 `../en/06-urdf/README.md`에 있습니다.
  - 이 노트를 쓸 때 돌리지 못한 것: rclpy·tf2_ros·robot_state_publisher·check_urdf가 필요한 파일 전부(`b02`, `b05`, `b12`~`b19`, `b22`, `b25`, `lab24`, `lab26`~`lab28`, `arm_view.launch.py`, `b04`와 `b10`의 check_urdf 부분)와 RViz입니다. 학습자 PC의 Windows 쪽에는 Docker, `ros2`, `check_urdf`가 모두 없습니다(`which`로 확인). 그래서 이 파일들의 출력은 원고(`06-urdf.md`)나 슬라이드에서 옮겼고, 절마다 출처를 적었습니다. `개정/그림_만들기.py`, `그림_만들기2.py`(강사의 슬라이드 그림 도구)는 돌리지 않았고, 그 안의 F4·F16 계산만 따로 다시 했습니다.
  - 컨테이너 실행(2026-12-02, fix:ch56 단계): Docker와 ROS 2는 학습자 PC의 WSL 안에 있습니다. 위 파일을 모두 수업 이미지 `python-book-ros:lyrical`에서 돌렸습니다. 수업의 `개정/b00_docker_run_windows.ps1`과 같은 꼴로 예제마다 새 컨테이너(`--network none`, 사본 폴더를 `/src`에 읽기 전용, 결과 폴더를 `/out`)를 썼고, 수업 판과 영문판(`../en/06-urdf/`)을 같은 방법으로 돌렸습니다. 24개 파일(lab28은 세 경우) 모두 종료 코드 0이고, 두 판이 찍은 숫자와 저장한 파일(`arm6_tf.npy`, `trace.csv`, lab28의 CSV)이 같습니다. 원고 출력과는 `b13`의 반올림 오차 한 자리(원고 4.4e-16, 실행 5.6e-16)만 다르고, `lab24`~`lab28`은 강사의 기대 출력과 같습니다. 이미지에 `check_urdf`가 있어서 `b02`, `b04`, `b10`, `b25`의 check_urdf 부분도 진짜 출력을 얻었습니다. `b25`의 출력은 원고와 교안에 없던 것입니다. `b07`, `b08`, `lab25_host.py`는 `python-book-ros:lyrical-sys`(MuJoCo 3.17.0)에서도 Windows와 같은 출력을 냈고, `b21`은 그 이미지에 Pillow가 없어 멈춥니다. 컨테이너의 `b19`, `b22`가 저장한 파일로 `b20`, `b23`을 Windows에서 다시 그리니 대역 입력으로 그린 그림과 바이트까지 같았습니다. 영문판 출력은 `../en/06-urdf/outputs/`에 있습니다(목록은 `container_runs.json`). RViz 화면은 창을 띄우지 않아 보지 못했습니다.
- duck.ai 대화: `docs/duck.ai/`에는 11-16, 11-17 대화만 있고 6장 수업 날의 대화는 없습니다.

### 실행 결과와 교안 숫자의 차이

- 수업 판 그대로 돌린 10개 파일과 반만 돌린 2개 파일의 출력은 원고·슬라이드와 한 글자도 다르지 않았습니다.
- 강사가 `lab24.py`~`lab28.py` 맨 위에 적어 둔 "기대 출력"과, 같은 계산을 ROS 없이 한 값이 모두 같았습니다. 2026-12-02에 컨테이너에서 돌린 실습 파일의 출력도 기대 출력과 같습니다.
- tf2를 거친 값과 순기구학의 차이: 원고의 `b13`은 4.4e-16, `b22`는 1.7e-16(목표 원과)과 2.2e-16(URDF 순기구학과)입니다. ROS 없이 순기구학으로만 하면 차이가 0이거나 8.3e-17입니다. tf2는 관절마다 변환을 쿼터니언 메시지로 받아 다시 곱하므로 계산 순서가 달라져 반올림 오차가 생깁니다. 관절마다 회전을 쿼터니언으로 바꿨다가 되돌려 곱해 보니 7.8e-16이 나왔습니다. 크기는 같은 자리입니다. 숫자가 똑같지 않은 것은 tf2의 계산을 그대로 흉내 내지는 않았기 때문입니다. 2026-12-02에 수업 컨테이너에서 돌리니 `b22`는 원고와 같은 1.7e-16과 2.2e-16, `b13`은 5.6e-16이었습니다. 이 자리의 숫자는 계산 환경에 따라 달라집니다.
- 보강 12의 "0.27 kg 더 들 수 있다"는 다시 계산하면 0.265 kg입니다(반올림 차이). 보강 9의 "어깨 축 → 손끝 40.7 cm"는 0도 자세의 수평 거리이고, 3차원 거리는 40.8 cm입니다.
- 슬라이드 46의 "0.25 N·m까지는 정비례 선과 거의 같다": 0.125~0.25 N·m에서는 차이가 2% 안이지만, 0.1 N·m에서는 4%, 0.05 N·m에서는 29.1도(정비례로는 24.4도)라서 19% 차이가 납니다. 작은 토크 쪽도 정비례는 아닙니다.
- 슬라이드 30의 첫 접촉 각도(12.1도, 12.9도)는 MuJoCo로 0.1도씩 돌려 다시 찾아도 같았습니다. 도형으로 풀면 12.00도와 12.90도입니다(25차시 절).

### 고쳐 읽을 곳

- 원고 6.10절 끝(1650행)의 "원의 반지름을 0.15m로 키워 팔이 닿지 않는 점을 만들어 보는 것도 좋아요": 반지름 0.15m 원의 가장 먼 점은 받침에서 0.37m이고, 손끝이 닿는 가로 거리는 0.377m까지라서 모두 닿습니다. 슬라이드 101과 보강 41이 이것을 바로잡았습니다. 닿지 않는 점은 0.18m부터 생깁니다(73점 중 16점, 최대 2.3cm).
- 날짜 번호: 교안 표지는 "5일차", `개정/b00_docker_run_windows.ps1`의 첫 줄은 "4일차(6장)"이고, 5장 교안은 6장을 "4일차"라고 불렀습니다. 이 장의 슬라이드가 말하는 "2일차 순기구학", "2일차 팔도구.py"는 책 3장(수업일 11-17), "2일차 MuJoCo 장면"은 책 4장(11-18), "3일차"는 책 5장 ROS 2(11-19), "내일 6일차"는 책 7장 하드웨어입니다. 이 노트는 책의 장 번호와 날짜로 적습니다.
- 절 번호: 슬라이드 2는 28차시 범위를 "6.9 ~ 6.12"라고 적었지만 원고는 6.11(정리)에서 끝납니다. 슬라이드에서 6.10 myCobot DH가 끼어들어 생긴 차이입니다. `three_joint_arm.urdf.xacro`의 주석 "6.10절 실습"은 원고 번호이고, `revised/three_joint_arm.urdf.xacro`는 이 주석만 "6.11절"로 고쳤습니다.
- 보강 교안의 그림·계산 출처 `06-urdf/개정/28보강/...py`는 학습자 저장소에서 `06-urdf/로봇 기초 5일차 28보강 코드/`입니다(11-26 추가).
- 슬라이드 34의 `Path(...).read_text()`(인코딩을 적지 않음): 한국어 Windows에서 파이썬의 UTF-8 모드가 꺼져 있으면 cp949로 읽다가 `UnicodeDecodeError`로 멈춥니다. `두관절팔.urdf` 2행의 한글 주석 때문입니다. 학습자 PC에서 환경 변수 `PYTHONUTF8`을 빼고 `b07`, `b08`을 돌려 확인했습니다. 학습자 PC는 `PYTHONUTF8=1`이 켜져 있어서 평소에는 그대로 돕니다. 강사의 `lab25_host.py`는 `read_text(encoding="utf-8")`로 고쳐 두었습니다.
- 보강 6과 22의 "412.67과 281.45는 pymycobot의 손끝 한계값과 같다": 노트를 쓸 때는 pymycobot이 없어 확인하지 못했습니다. 2026-12-02에 `python-book-ros:lyrical-sys` 이미지에 깔린 pymycobot 4.0.7의 `robot_info.py`를 보니 `MyCobot280`의 `coords_max`가 `[281.45, 281.45, 412.67, 180, 180, 180]`이었습니다(`coords_min`은 `[-281.45, -281.45, -70, ...]`). 보강 교안의 말이 맞습니다.

### 수업 판과 원고의 차이

학습자가 고친 것은 없습니다. 강사가 더한 파일과 고친 파일은 이렇습니다.

| 파일 | 원고 판에서는 | 수업 판 | 수업에서 쓴 것 |
|---|---|---|---|
| `개정/b00_docker_run_windows.ps1` | 실행 명령이 맥·리눅스 bash 기준 | PowerShell 명령. `New-Item out`, `docker run --rm --network none -v "${PWD}:/src:ro" -v "${PWD}\out:/out" -w /out python-book-ros:lyrical python3 /src/<파일>`, `.sh`는 `bash /src/<파일>`, cmd에서는 `%cd%` | 슬라이드 3, 23, 45, 64, 82와 보강 40의 명령이 이 파일과 같습니다 |
| `개정/b20_tf_plot_host.py`, `개정/b23_trace_plot_host.py` | 글꼴 `AppleGothic` 고정. Windows에서 한글이 □로 나옴(학습자 PC에서 원본 `b20`을 돌려 "Glyph missing" 경고 확인) | 운영 체제별 글꼴(Windows `Malgun Gothic`, 맥 `AppleGothic`, 그 밖 `NanumGothic`). 나머지는 같음 | 개정판(보강 40 "uv run python ..\개정\b23_trace_plot_host.py", `b00` 16행) |
| `개정/세관절팔.urdf.xacro` | 주석의 절 번호 "6.10절" | 주석만 "6.11절"로 | `b22`, `lab28`은 위쪽 폴더의 원래 파일을 읽습니다. 내용이 같아 결과도 같습니다 |
| `개정/그림_만들기.py`, `그림_만들기2.py`, `fig/f16_collision_먼저.png` | 없음 | 강사가 개정 교안의 그래프·그림(F1~F16)을 만든 도구 | 수업에서 돌리는 예제가 아닙니다. `그림_만들기.py`는 예제가 `06-urdf/src/` 아래에 있다고 가정해서 이 저장소 배치로는 그대로 돌지 않아 보입니다(코드를 읽고 판단, 실행하지 않음) |
| `lab24.py`~`lab28.py` | 없음 | 직접 실행 시간의 실습 파일. 맨 위에 기대 출력을 적어 둠 | 슬라이드 23, 45, 64, 82, 보강 40 |
| `마이코봇URDF.py`, `b24_mycobot_dh.py`, `b25_mycobot_check.sh` | 없음(DH 부분) | myCobot 280의 DH 표로 URDF를 만들고 검산 | 슬라이드 88~93, 보강 20~31 |
| `로봇 기초 5일차 28보강 코드/`(학습자가 11-26에 넣음) | 없음 | 보강 교안의 계산(`so101_계산.py`, `so101_토크.py`)과 그림(`그림_*.py`, `렌더_28.py`) 도구 | 수업에서 돌리는 예제가 아닙니다. 보강 교안의 숫자와 그림의 출처 |

### 영어 이름 대응표 (다음 단계의 영문 코드용)

`회전도구.py`와 `팔도구.py`는 3장 파일과 같은 내용이라 `en/03-kinematics/`의 영문판(`rotation_tools.py`, `arm_tools.py`)과 `en/glossary.md`의 이름을 그대로 씁니다(`깔끔` → `clean`, `변환` → `transform`, `역변환` → `inverse_transform`, `이동` → `translation`, `축_회전` → `axis_rotation`, `예제_팔` → `EXAMPLE_ARM`, `손끝_위치` → `TIP_POSITION`, `순기구학` → `forward_kinematics`). URDF와 ROS 안의 이름(링크, 관절, 토픽, 좌표계)은 이미 영어라 그대로 둡니다. 바꿀 것은 파일 이름, 파이썬 식별자, 주석, 출력 문자열, XML 주석입니다. 아래 노트의 코드 조각은 이 표의 영어 이름으로 적었습니다.

| 한글 파일 | 영문 파일 제안 | 주요 식별자 |
|---|---|---|
| `urdf기구학.py` | `urdf_kinematics.py` | `원점_변환` → `origin_transform`, `관절_움직임` → `joint_motion`, `URDF_순기구학` → `urdf_forward_kinematics`, `로봇` → `robot`, `관절값` → `joint_values`, `시작`/`끝` → `start`/`end` |
| `팔URDF.py` | `arm_urdf.py` | `반지름` → `RADIUS`, `선밀도` → `LINEAR_DENSITY`, `원기둥_관성` → `cylinder_inertia`, `링크` → `link`, `관절` → `joint`, `URDF` → `URDF`(3장 `MJCF`처럼 그대로), `가운데` → `center`, `모양` → `geometry`, `길이들` → `lengths`, `부분들` → `parts`, `줄들` → `lines` |
| `tf도구.py` | `tf_tools.py` | `여기` → `HERE`, `상태_발행기` → `state_publisher`, `행렬로` → `to_matrix`, `팔연결` → `ArmClient`(노드 이름 `arm_client`는 그대로), `연결` → `connect`, `관절_보내기` → `send_joints`, 메서드 `변환` → `lookup`, `발행기` → `publisher`, `버퍼` → `buffer`, `듣개` → `listener`, `마감` → `deadline`, `확인` → `check_frames`, `기준`/`대상` → `target`/`source`, `시각` → `stamp`, `urdf_글` → `urdf_text` |
| `마이코봇URDF.py` | `mycobot_urdf.py` | `DH_표` → `DH_TABLE`, `한계_도` → `LIMITS_DEG`, `DH_한_줄` → `dh_row`, `DH_순기구학` → `dh_forward_kinematics`, `다음_원점` → `next_origin`, `θ`/`α` → `theta`/`alpha`, `오프셋` → `offset`, `아래`/`위` → `lower`/`upper` |
| `두관절팔.urdf` | `two_link_arm.urdf` | XML 주석만 영어로 |
| `예제팔.urdf.xacro` | `example_arm.urdf.xacro` | XML 주석만 영어로 |
| `세관절팔.urdf.xacro` | `three_joint_arm.urdf.xacro` | XML 주석만 영어로(절 번호는 수업 판 6.11) |
| `팔보기.launch.py` | `arm_view.launch.py` | `xacro_파일` → `XACRO_FILE`, `설명` → `description` |
| `개정/b00_docker_run_windows.ps1` | `revised/b00_docker_run_windows.ps1` | 주석을 영어로 |
| `개정/b20`, `개정/b23` | `revised/b20_tf_plot_host.py`, `revised/b23_trace_plot_host.py` | 그림 제목과 축 이름을 영어로 바꾸면 글꼴 문제가 사라짐 |
| `개정/그림_만들기.py`, `그림_만들기2.py` | `revised/make_figures.py`, `revised/make_figures2.py` | 슬라이드 그림 도구. 옮길지는 다음 단계가 정할 일 |
| `b01`~`b25`, `lab24`~`lab28` | 같은 이름 | 아래 표 |

예제 파일 안의 공통 이름입니다. `URDF읽기`(`from urdf_parser_py.urdf import URDF as URDF읽기`)는 `팔URDF.URDF` 함수와 이름이 겹쳐서 붙인 별명입니다. 영문판에서는 `import urdf_parser_py.urdf as urdf_parser`로 모듈을 불러 `urdf_parser.URDF.from_xml_string(...)`처럼 쓰면 겹침도 별명도 없어집니다.

| 한국어 | 영어 | 한국어 | 영어 |
|---|---|---|---|
| 글 | `text` (URDF 글은 `urdf_text`) | 로봇, 관절, 링크 | `robot`, `joint`, `link` |
| 가진것 | `present` | 질량, 범위 | `mass`, `limits_deg` |
| 링크둘, 실수들 | `TWO_LINKS`, `MISTAKES` | 설명, 본문 | `label`, `body` |
| 결과, 첫_오류, 뿌리 | `result`, `first_error`, `root` | 파이썬 (b04의 판정) | `parser_verdict` |
| 롤, 피치, 요 | `roll`, `pitch`, `yaw` | 정적_발행, R_명령줄 | `static_pub`, `R_cli` |
| 후보 | `candidates` | 길이축, 옆축 | `axial`, `transverse` |
| 모델, 데이터, 설정 | `model`, `data`, `settings` | 빠뜨림 (b07) | `stripped` |
| 경우들, 내용 | `cases`, `content` | 어깨, 팔꿈치 | `shoulder`, `elbow` |
| 관절각, 관절각_도 | `q`, `q_deg` | 값들 | `values` |
| 생성기, 최대_차이 | `rng`, `max_diff` | xacro_글, 가, 나 | `xacro_text`, `from_xacro`, `from_python` |
| 관성_차이 | `inertia_diff` | 관절_이름, 좌표계_이름 | `joint_names`, `frame_names` |
| T_바닥_손끝, T_손끝_바닥 | `T_base_tip`, `T_tip_base` | 나무, 사슬 | `tree`, `chain` |
| 메시지 | `msg` | 점_손끝, 점_바닥 | `point_tip`, `point_base` |
| 카메라_설치, T_손목_카메라 | `camera_mount`, `T_wrist_camera` | 컵_카메라, T_바닥_카메라 | `cup_camera`, `T_base_camera` |
| 직접 | `direct` | 변환_메시지 (b17, lab27) | `transform_msg` |
| 부모, 자식, 초, 요_도 | `parent`, `child`, `sec`, `yaw_deg` | 최신, 오류, 경고 | `latest`, `error`, `warning` |
| 행렬들, 이름들, 원점들 | `matrices`, `names`, `origins` | 칸들, 나무 (b20의 칸) | `grid`, `tree_ax` |
| 설계, 카메라, 사진들, 그리개 | `spec`, `camera`, `images`, `renderer` | 어깨_높이 | `SHOULDER_HEIGHT` |
| 역기구학 | `inverse_kinematics` | 목표, 목표들 | `target`, `targets` |
| 가로, 세로 | `horizontal`, `vertical` | 각 (원의 매개변수) | `phase` |
| 기록, 손끝_tf | `records`, `tip_tf` | 반지름, xacro_인자 | `radius`, `xacro_args` |
| 벗어남, 도 | `off_target`, `deg` | 일초_뒤, 토크 | `after_one_second`, `torque` |
| 무거운_아래팔 | `heavy_forearm` | 원래_글, 빠뜨린_글 | `original_text`, `no_axis_text` |
| 앞, 뒤 (lab24의 글 조각) | `head`, `tail` | 원래, 빠뜨림 (lab24) | `original`, `no_axis` |
| 자세, 길이, 손끝 | `pose`, `length`, `tip` | 이름, 도 (b24의 자세 목록) | `label`, `deg` |

셸 스크립트 안의 한글 파일 이름(`두관절팔.urdf`, `예제팔.urdf.xacro`, `팔보기.launch.py`, `마이코봇URDF`)과 `echo` 문구(`--- 노드 ---` 등)도 영어로 바꿉니다. 출력 문자열이 영어가 되므로 영문판 검증은 숫자를 비교해야 합니다.

### 공통 기호

| 기호 | 뜻 | 단위 |
|---|---|---|
| $T_{A\,B}$ | A에서 본 B의 포즈. B 기준 값을 A 기준으로 바꾸는 4×4 동차 변환. tf2의 `lookup_transform("A", "B")` | 없음 |
| $R$, $\mathbf p$ | $T$의 왼쪽 위 3×3 회전과 오른쪽 열의 이동 | 없음, m |
| $\operatorname{Trans}(\mathbf v)$ | $\mathbf v$만큼 옮기는 변환(3장의 `translation`) | m |
| $R_x, R_y, R_z$ | x, y, z축 둘레 기본 회전 | rad |
| $(r, p, y)$ | 롤, 피치, 요. URDF `origin`의 `rpy` | rad |
| $q$ | 관절 값. 회전 관절은 각도, 직선 관절은 거리 | rad, m |
| $m, r, L$ | 원기둥 막대의 질량, 반지름, 길이 | kg, m, m |
| $I_{xx}, I_{xy}, \dots$ | 관성 행렬의 칸(무게중심 기준) | kg·m² |
| $\tau$, $\alpha$ | 토크, 각가속도 | N·m, rad/s² |
| $\theta_i, d_i, a_i, \alpha_i$ | DH 표 $i$번째 줄의 관절 각, z 거리, x 거리, x축 비틀기 | rad, m(교안은 mm), m, rad |
| $L_1, L_2$ | 3관절 팔의 위팔 0.20m, 아래팔 0.18m(28차시) | m |
| $s$ | tf2 버퍼 보간의 시간 비율 | 없음 |

### 슬라이드 쪽수와 원고 위치 한눈에 보기

| 차시 | 슬라이드 | 원고(행) | 주요 예제 |
|---|---|---|---|
| 도입 | 1~5 | 없음 | `revised/b00_docker_run_windows.ps1` |
| 24 | 6~25 | 들어가며, 6.1, 6.2 (14~322) | `b01`, `two_link_arm.urdf`, `b02`, `b03`, `b04`, `b05`, `lab24` |
| 25 | 26~48 | 6.3, 6.4 (323~607) | `b06`, `b07`, `b08`, `lab25_host`, `arm_urdf.py`, `urdf_kinematics.py`, `b09` |
| 26 | 49~66 | 6.5, 6.6 (608~1044) | `example_arm.urdf.xacro`, `b10`, `b11`, `b12`, `tf_tools.py`, `b13`, `arm_view.launch.py`, `b14`, `lab26` |
| 27 | 67~84 | 6.7, 6.8 (1045~1427) | `b15`, `b16`, `b17`, `b18`, `b19`, `b20`, `b21`, `lab27` |
| 28 | 85~104, 보강 1~44 | 6.9 (1428~1450), 6.10 실습 (1452~1650). DH는 원고에 없음 | `mycobot_urdf.py`, `b24`, `b25`, `three_joint_arm.urdf.xacro`, `b22`, `b23`, `lab28` |
| 정리·부록 | 105~113, 보강 45~48 | 6.11 (1652~1665) | 관성 부록(슬라이드 106, 107), 용어 사전 |

---

## 24차시: URDF의 뼈대와 rpy 약속 (슬라이드 1~25, 원고 들어가며 · 6.1 · 6.2)

수업일: 2026-11-20(금)으로 봅니다. 수업 진도 기록에 24차시 항목은 따로 없고, 같은 날 오전에 5장 교안의 launch 부분과 25차시를 다뤘습니다.

### 이 차시가 푸는 문제

3장에서 예제 6자유도 팔을 파이썬 목록(`EXAMPLE_ARM`)으로 적었고, 3.9절과 4장에서는 같은 팔을 MuJoCo의 장면 파일(MJCF)로 다시 적었습니다. 목록은 우리 코드만, MJCF는 MuJoCo만 읽습니다. ROS 2에서는 팔 제어 노드, 카메라 노드, 화면 도구(RViz), 경로 계획 노드, 시뮬레이터, tf2가 모두 "이 로봇은 어떻게 생겼나"를 알아야 합니다. 각자 다른 형식으로 적으면 숫자 하나를 고칠 때마다 서로 어긋납니다. 그래서 모두가 함께 읽는 한 장의 설계도가 필요하고, ROS에서는 그것이 URDF(Unified Robot Description Format)입니다(슬라이드 7). 이 차시는 URDF의 문법과 규칙, 두 검사기, 그리고 `rpy` 세 숫자가 어떤 회전인지를 다룹니다.

### 실습 환경: 컨테이너와 Windows가 파일을 주고받는 길 (슬라이드 3, 4, `revised/b00_docker_run_windows.ps1`)

이 장의 예제는 두 곳에서 돕니다. ROS 2가 필요한 예제는 5장에서 만든 Docker 이미지 안에서, 그림을 그리거나 MuJoCo를 쓰는 `_host` 예제는 Windows의 `uv` 환경에서 돌립니다. PowerShell에서 `06-urdf` 폴더로 가서 이렇게 실행합니다.

```powershell
New-Item -ItemType Directory -Force out | Out-Null      # first time only
docker run --rm --network none -v "${PWD}:/src:ro" -v "${PWD}\out:/out" -w /out python-book-ros:lyrical python3 /src/b01_first_urdf.py
docker run --rm --network none -v "${PWD}:/src:ro" -v "${PWD}\out:/out" -w /out python-book-ros:lyrical bash /src/b12_rsp.sh
uv run python b07_mujoco_urdf_host.py                   # _host examples run on Windows
```

| 옵션 | 뜻 | 왜 |
|---|---|---|
| `--rm` | 끝나면 컨테이너를 지운다 | 실행마다 깨끗한 상태에서 시작 |
| `--network none` | 네트워크를 끊는다 | 옆자리 컨테이너의 ROS 노드와 섞이지 않게(5장에서 본 DDS 자동 탐색 때문) |
| `-v "${PWD}:/src:ro"` | 지금 폴더를 컨테이너의 `/src`에 읽기 전용(read only)으로 잇는다 | 예제 원본을 실수로 고치지 않게 |
| `-v "${PWD}\out:/out"` | Windows의 `out` 폴더를 `/out`에 잇는다 | 컨테이너가 만든 파일을 Windows에서 읽게 |
| `-w /out` | 작업 폴더를 `/out`으로 둔다 | 상대 경로로 저장한 파일이 `out` 폴더에 떨어진다 |

슬라이드가 건너뛴 핵심은 `-w /out`입니다. `b19`와 `b22`는 결과를 상대 경로(`arm6_tf.npy`, `trace.csv`)로 저장합니다. 작업 폴더가 `/out`이라서 파일이 Windows의 `out` 폴더에 나타납니다. 읽기 전용인 `/src`에 쓰려 했다면 쓰기 오류가 났을 것입니다. 그다음 Windows에서 `out` 폴더로 가서 `_host` 그림 예제를 돌립니다(27차시 `b19` → `b20`, 28차시 `b22` → `b23`). 예제 파일이 URDF를 찾을 때 `Path(__file__).with_name(...)`(이 `.py` 파일과 같은 폴더)을 쓰는 것도 같은 이유입니다. 작업 폴더가 `/out`이어도 `/src`의 URDF를 찾습니다.

안 될 때(슬라이드 3): 명령 프롬프트(cmd.exe)에서는 `${PWD}` 대신 `%cd%`를 씁니다. PowerShell에서 긴 명령을 여러 줄로 나눌 때는 줄 끝에 백틱(`` ` ``)을 붙입니다(슬라이드 23). `uv`가 mujoco를 못 찾으면 `examples\vol3`에서 `uv sync`를 합니다.

### 들어가며: 같은 팔을 세 번째로 적기 (슬라이드 7~9, `b01_first_urdf.py`)

| 형식 | 같은 허리 관절을 적은 모양 | 만든 곳 | 읽는 쪽 |
|---|---|---|---|
| 파이썬 목록 | `("허리", [0, 0, 0.10], [0, 0, 1])` | 3장 `arm_tools.py` | 우리 코드만 |
| MJCF | `<body>` 안의 `<joint>` | 3.9절, 4장 | MuJoCo만 |
| URDF | `<link>`와 `<joint>` | 이 장 | ROS 노드 모두(MuJoCo도 읽음) |

첫 URDF는 링크 둘과 그 둘을 잇는 회전 관절 하나입니다. 3장 예제 팔의 첫 관절(허리)만 떼어 낸 것입니다.

```xml
<robot name="waist_only">
  <link name="base_link"/>
  <link name="link1"/>
  <joint name="joint1" type="revolute">
    <parent link="base_link"/>
    <child link="link1"/>
    <origin xyz="0 0 0.1" rpy="0 0 0"/>
    <axis xyz="0 0 1"/>
    <limit lower="-3.14" upper="3.14" effort="10" velocity="2"/>
  </joint>
</robot>
```

| 요소 | 뜻 |
|---|---|
| `<robot name>` | 로봇 하나의 이름 |
| `<link name>` | 뼈 한 토막. 지금은 모양 없이 이름만 |
| `<joint name type>` | 관절의 이름과 종류. `revolute`는 범위가 있는 회전 |
| `<parent>`, `<child>` | 부모 링크에서 자식 링크로 잇는다 |
| `<origin xyz rpy>` | 부모 좌표계에서 본 관절 좌표계의 고정 위치(m)와 자세(rad). 여기서는 위로 0.1m |
| `<axis xyz>` | 관절 좌표계에서 본 회전축. 여기서는 z축 |
| `<limit>` | `lower`, `upper` 범위(rad), `effort` 최대 힘(회전이면 N·m), `velocity` 최고 속도(rad/s) |

3장 목록 한 줄과 견주면 `origin xyz`가 "앞 관절 기준 고정 위치", `axis`가 "회전축"입니다.

`b01_first_urdf.py`는 이 글을 `urdf_parser_py`(ROS 2와 함께 설치되는 URDF 읽기 라이브러리)로 읽어 파이썬 객체로 바꾸고 몇 칸을 찍습니다. 직접 실행 출력입니다(원고, 슬라이드 9와 같음).

```text
로봇 이름: waist_only
링크: ['base_link', 'link1']
관절 joint1: revolute, base_link → link1
  고정 위치 xyz: [0.0, 0.0, 0.1] / 회전축: [0.0, 0.0, 1.0]
3장의 같은 관절: ('허리', [0, 0, 0.10], [0, 0, 1])
```

볼 곳은 넷째 줄입니다. 글의 `"0 0 0.1"`이 실수 목록 `[0.0, 0.0, 0.1]`이 되었고, 3장 목록과 숫자가 같습니다. `joint.parent`와 `joint.child`에는 링크 이름(문자열)이 들어 있습니다. 링크 객체가 필요하면 `robot.link_map[name]`으로 찾습니다.

### 6.1 URDF의 네 규칙과 tree (슬라이드 10)

1. `<robot>` 안에 `<link>`와 `<joint>`를 늘어놓는다. 순서는 상관없다.
2. `<joint>`는 부모 링크 하나와 자식 링크 하나를 잇는다.
3. 링크마다 부모는 많아야 하나다. 부모가 없는 링크(뿌리, root link)는 딱 하나다. 보통 `base_link`다.
4. 자식 링크의 좌표계는 부모 좌표계에서 `origin`만큼 옮기고 돌린 곳에 있다. 관절이 움직이면 그 위에서 `axis`를 따라 더 움직인다.

슬라이드가 건너뛴 이유를 적습니다. 뿌리를 뺀 링크마다 부모가 정확히 하나 있고, 그 부모를 정해 주는 것이 관절 하나입니다. 그래서 관절 수는 늘 링크 수보다 하나 적습니다(`two_link_arm.urdf`는 링크 4, 관절 3). 이런 연결에는 고리가 생길 수 없고, 그래프 이론에서는 이것을 나무(tree)라고 부릅니다. 몸통 아래에 왼팔과 오른팔이 함께 달리는 가지는 괜찮습니다. 두 손으로 상자 하나를 잡으면 상자의 부모가 둘이 되어 고리(closed loop)가 생기므로 URDF로는 적을 수 없습니다. 그런 구조는 시뮬레이터의 구속 조건처럼 URDF 밖에서 따로 다룹니다.

### 6.1 규칙 4는 순기구학 한 걸음 (슬라이드 11)

관절 하나를 지날 때마다 "옮기고(xyz) → 기울이고(rpy) → 관절 값만큼 돈다(axis, q)"를 곱합니다.

$$T_{\text{root},\,\text{자식}} = T_{\text{root},\,\text{부모}}\;\operatorname{Trans}(xyz)\;R(rpy)\;\operatorname{Rot}(axis, q)$$

3장 `arm_tools.py`의 `T = T @ translation(position) @ axis_rotation(axis, angle)`에 `R(rpy)` 칸이 없던 것은 3장 예제 팔의 `rpy`가 모두 0이라서입니다. `rpy`가 0이면 $R(rpy) = I$입니다.

`two_link_arm.urdf`(위팔 0.4m, 아래팔 0.3m, 어깨 높이 0.05m, 두 관절 모두 z축)는 뿌리에서 손끝까지 세 번 곱합니다.

$$T_{\text{base},\,\text{tip}} = \underbrace{\operatorname{Trans}(0, 0, 0.05)\,R_z(q_1)}_{\text{shoulder}}\;\underbrace{\operatorname{Trans}(0.4, 0, 0)\,R_z(q_2)}_{\text{elbow}}\;\underbrace{\operatorname{Trans}(0.3, 0, 0)}_{\text{tip\_joint (fixed)}}$$

이 곱을 손으로 풀어 봅니다. 두 가지 사실을 씁니다. 첫째, 돌린 뒤 옮기는 것은 돌린 방향으로 옮긴 뒤 돌리는 것과 같습니다: $R\,\operatorname{Trans}(\mathbf b) = \operatorname{Trans}(R\mathbf b)\,R$. 둘째, 같은 축 둘레의 회전은 각을 더합니다: $R_z(q_1)R_z(q_2) = R_z(q_1+q_2)$. 그러면

$$T_{\text{base},\,\text{tip}} = \operatorname{Trans}\big(\mathbf a + R_z(q_1)\,\mathbf b + R_z(q_1+q_2)\,\mathbf c\big)\;R_z(q_1+q_2),\qquad \mathbf a = (0,0,0.05),\ \mathbf b = (0.4,0,0),\ \mathbf c = (0.3,0,0)$$

이고, 손끝 위치는

$$\mathbf p_{\text{tip}} = \begin{pmatrix} 0.4\cos q_1 + 0.3\cos(q_1+q_2) \\ 0.4\sin q_1 + 0.3\sin(q_1+q_2) \\ 0.05 \end{pmatrix}$$

입니다. 3장 3.2절 2링크 순기구학에 높이 0.05가 붙었을 뿐입니다. 슬라이드 11의 표를 `urdf_kinematics.py`로 직접 계산한 값과 비교했습니다.

| $(q_1, q_2)$ | 손끝 (m) |
|---|---|
| (0°, 0°) | (0.7, 0, 0.05) |
| (90°, 0°) | (0, 0.7, 0.05) |
| (90°, 90°) | (-0.3, 0.4, 0.05) |
| (30°, 45°) | (0.424, 0.490, 0.05) |

### 6.1 `two_link_arm.urdf` 읽기 (슬라이드 12)

| 부분 | 적힌 것 | 뜻 |
|---|---|---|
| `base_link` | visual만: 원기둥 r 0.06, L 0.05, 가운데 z 0.025 | 받침. 모양만 있고 질량은 없음 |
| `shoulder` | origin z 0.05, axis z, limit ±3.1416 rad, effort 5, velocity 2 | 받침 위 0.05m, z축 회전, ±180도 |
| `upper_arm` | visual r 0.02, collision r 0.025, L 0.4, inertial 0.5kg | 25차시에서 자세히 |
| `elbow` | origin x 0.4, axis z, limit ±2.618 rad, effort 3 | 위팔 좌표계 x축으로 0.4m 나간 곳(위팔 끝), ±150도 |
| `forearm` | r 0.02/0.025, L 0.3, 0.3kg | 아래팔 |
| `tip_joint` | fixed, origin x 0.3 | 아래팔 끝에 손끝 좌표계를 고정 |
| `tip` | 아무것도 없음 | 빈 링크(dummy link). MJCF의 `site`와 같은 역할 |

라디안을 도로 바꾸면 $3.1416 \times 180/\pi = 180.0°$, $2.618 \times 180/\pi = 150.0°$입니다. 움직이지 않는 관절과 빈 링크를 왜 둘까요. "손끝은 어디냐"고 물을 이름이 필요하기 때문입니다. tf2는 링크마다 좌표계 하나를 만들므로, `tip`이라는 링크가 있어야 `tip` 좌표계를 물을 수 있습니다.

위팔 visual의 `rpy="0 1.5708 0"`은 6.2절의 약속으로 읽으면 $R_y(90°)$입니다. URDF의 원기둥은 늘 자기 z축 방향으로 서 있는데, 위팔은 x축 방향으로 뻗어야 합니다. $R_y(90°)\,(0, 0, 1)^\top = (1, 0, 0)^\top$이라서 z축이 x축 자리로 갑니다(직접 계산으로 확인). `xyz="0.2 0 0"`은 길이 0.4m 원기둥의 가운데를 위팔 한가운데에 두려는 것입니다.

### 6.1 check_urdf와 urdf_parser_py (슬라이드 13, 14, `b02_check_urdf.sh`, `b03_parse.py`)

`check_urdf`는 ROS의 URDF 검사 명령입니다. 문법, 부모·자식 연결, 뿌리 링크를 확인하고 tree를 들여쓰기로 그려 줍니다. `b02`의 출력입니다(원고 출력. 2026-12-02 컨테이너 실행도 같습니다).

```text
robot name is: two_link_arm
---------- Successfully Parsed XML ---------------
root Link: base_link has 1 child(ren)
    child(1):  upper_arm
        child(1):  forearm
            child(1):  tip
```

`b03_parse.py`는 같은 파일을 `urdf_parser_py`로 읽어 뿌리, 사슬, 링크마다 가진 요소와 질량, 관절마다 종류·위치·축·범위를 찍습니다. 직접 실행 출력입니다(원고, 슬라이드 13, 14와 같음).

```text
뿌리 링크: base_link
바닥 → 손끝 사슬: ['base_link', 'shoulder', 'upper_arm', 'elbow', 'forearm', 'tip_joint', 'tip']
링크 base_link: visual
링크 upper_arm: visual, collision, inertial, 질량 0.5kg
링크 forearm  : visual, collision, inertial, 질량 0.3kg
링크 tip      : (빈 링크)
관절 shoulder : revolute 위치 [0.0, 0.0, 0.05], 축 [0.0, 0.0, 1.0], 범위 -180.0~180.0도
관절 elbow    : revolute 위치 [0.4, 0.0, 0.0], 축 [0.0, 0.0, 1.0], 범위 -150.0~150.0도
관절 tip_joint: fixed    위치 [0.3, 0.0, 0.0]
```

볼 곳:

- `get_chain(start, end)`은 링크와 관절을 번갈아 돌려줍니다. 3장 순기구학이 반복문으로 따라가던 길입니다. `links=False`를 주면 관절 이름만 줍니다(25차시 `urdf_forward_kinematics`가 씁니다).
- `base_link`는 보이는 모양만 있고, `tip`은 아무것도 없는 빈 링크입니다.
- 범위는 파일에 rad로 적혀 있고, 사람이 읽을 때만 도로 바꿨습니다. `fixed` 관절은 `limit`이 없어서 건너뜁니다.

### 6.1 관절의 종류 (슬라이드 15)

| type | 움직임 | 값의 단위 | limit | 예 |
|---|---|---|---|---|
| `revolute` | 축 둘레 회전, 범위 있음 | rad | 필수(범위, 힘, 속도) | 팔꿈치, 어깨 |
| `continuous` | 축 둘레 끝없는 회전 | rad | 힘, 속도만 | 바퀴, 무한 회전 손목 |
| `prismatic` | 축을 따라 직선 이동 | m | 필수 | 승강대, 레일 |
| `fixed` | 움직이지 않음 | 없음 | 없음 | 손끝 표시, 나사로 고정한 카메라 |

`floating`(공중에 뜬 6자유도)과 `planar`(평면 3자유도)도 있지만 팔 URDF에서는 거의 쓰지 않습니다. 가장 큰 함정은 `axis`의 기본값입니다. URDF에서 `axis`를 적지 않으면 x축 (1, 0, 0)이고, 4장 MJCF의 `hinge`는 적지 않으면 z축 (0, 0, 1)입니다. MJCF 습관대로 빼먹으면 x축으로 도는 팔이 되고, 검사기도 이 실수를 잡지 못합니다(아래 `lab24` (1)).

### 6.1 흔한 실수와 두 검사기 (슬라이드 16, 17, `b04_urdf_mistakes.py`)

`b04`는 일부러 틀린 URDF 셋을 임시 파일로 써서 `check_urdf`(subprocess로 실행)와 `urdf_parser_py`(읽고 `get_root()` 호출)에 각각 넣습니다. 링크 `a`, `b`는 셋 다 같고 관절 부분만 다릅니다. 출력입니다(원고 출력. `urdf_parser_py` 줄은 학습자 PC에서 그 부분만 따로 돌려도 같았습니다).

```text
[회전 관절에 limit 없음]
  check_urdf     : Joint [j] is of type REVOLUTE but it does not specify limits
  urdf_parser_py : 통과(뿌리 a)
[없는 링크 이름(오타)]
  check_urdf     : Failed to build tree: child link [bb] of joint [j] not found
  urdf_parser_py : 거부(Multiple roots detected, invalid URDF.)
[어디에도 안 이어진 링크]
  check_urdf     : Failed to find root link: Two root links found: [a] and [c]
  urdf_parser_py : 거부(Multiple roots detected, invalid URDF.)
```

두 검사기가 다르게 반응하는 이유는 하는 일이 달라서입니다(슬라이드 17).

- `check_urdf`는 ROS의 C++ 해석기 urdfdom으로 만든 명령입니다. 읽으면서 URDF 규칙을 검사합니다: 회전 관절에 `limit`이 있는가, 관절이 가리키는 링크가 있는가, 뿌리가 하나인가. `robot_state_publisher` 같은 ROS 도구도 같은 urdfdom을 씁니다.
- `urdf_parser_py`는 XML 태그를 파이썬 객체로 옮기기만 합니다. 이름이 맞는지는 보지 않습니다. 첫 경우는 `limit`이 `None`으로 남은 채 통과합니다(직접 확인). 둘째와 셋째는 읽기는 통과하고, 뿌리를 찾는 `get_root()`의 `assert`에서 멈춥니다.
- 오타가 왜 "뿌리가 여럿"으로 보일까요. 관절 `j`의 자식이 `bb`라서 링크 `b`를 자식으로 삼는 관절이 하나도 없습니다. 그러면 `b`도 부모 없는 링크가 되어 뿌리 후보가 `a`, `b` 둘이 됩니다.

교훈: 파이썬에서 읽힌다고 ROS 도구에서 읽힌다는 보장은 없습니다. URDF를 고쳤으면 `check_urdf`부터 돌립니다.

### 6.2 origin의 rpy는 어떤 회전인가 (슬라이드 18~22, `b05_rpy_check.py`)

URDF는 `origin`의 자세를 `rpy`, 곧 롤(roll, x축)·피치(pitch, y축)·요(yaw, z축) 세 각도(rad)로 적습니다. 2장 2.4절에서 "롤·피치·요라는 말만으로는 자세가 하나로 정해지지 않는다. 순서와 축 약속을 확인하라"고 했습니다. URDF의 약속은 이렇습니다.

$$R(r, p, y) = R_z(y)\,R_y(p)\,R_x(r)$$

부모의 고정된 축(fixed axes)으로 롤 → 피치 → 요 순서로 돌고, 나중 회전이 왼쪽에 곱해집니다. 점 $\mathbf v$에 쓰면 $R\mathbf v = R_z(y)\big(R_y(p)\,(R_x(r)\,\mathbf v)\big)$이라서 $R_x$가 먼저 적용됩니다.

슬라이드가 건너뛴 유도입니다. 자식 좌표계가 처음에 부모와 같다고 합시다($R = I$). 회전 행렬의 열은 자식의 x, y, z축이 부모에서 가리키는 방향입니다.

1. 부모의 x축으로 $r$만큼 돌리면 $R_1 = R_x(r)$입니다.
2. 이미 돌아간 좌표계를 이번에는 부모의 고정된 y축으로 돌립니다. 좌표계의 세 축(= $R_1$의 세 열)이 모두 $R_y(p)$로 돌아가므로 $R_2 = R_y(p)\,R_1$입니다. 고정 축 회전은 왼쪽에 곱해집니다.
3. 같은 방법으로 $R = R_z(y)\,R_y(p)\,R_x(r)$입니다.

반대로 돌 때마다 방금 돈 자기 축(움직이는 축, moving axes)을 쓰는 약속도 있습니다. $R_1 = R_x(r)$ 다음에 새 y축(= $R_1\mathbf e_y$)으로 돌리는 회전은 $R_1 R_y(p) R_1^\top$이고, 이것을 $R_1$에 곱하면 $R_1 R_y(p) R_1^\top R_1 = R_1 R_y(p)$입니다. 움직이는 축 회전은 오른쪽에 곱해지고, x → y → z 순서면 $R = R_x R_y R_z$가 됩니다. 두 식을 견주면 "고정 축 x → y → z"와 "움직이는 축 z → y → x"는 같은 행렬 $R_z R_y R_x$입니다(SciPy로 `"xyz"(r, p, y)`와 `"ZYX"(y, p, r)`가 같음을 확인).

(90, 0, 90)도를 한 단계씩 따라가 봅니다(슬라이드 18).

- 시작: 자식의 x, y, z축 = (1, 0, 0), (0, 1, 0), (0, 0, 1).
- 부모 x축으로 90도: x는 그대로, y가 위로 (0, 0, 1), z가 (0, -1, 0)으로.
- 피치 0도: 변화 없음.
- 부모 z축으로 90도: x (1, 0, 0) → (0, 1, 0), y (0, 0, 1)은 z축 위라 그대로, z (0, -1, 0) → (1, 0, 0).
- 결과: x축 (0, 1, 0), y축 (0, 0, 1), z축 (1, 0, 0).

MuJoCo의 `euler` 속성은 움직이는 축으로 돕니다: $R = R_x R_y R_z$(SciPy 대문자 `"XYZ"`). 같은 (90, 0, 90)도를 넣으면 x축 (0, 0, 1), y축 (-1, 0, 0), z축 (0, -1, 0)이 되어, 같은 세 숫자인데 x축과 z축이 다른 곳을 가리킵니다(슬라이드 19, 20). 학습자 PC의 MuJoCo 4.0.1에서 `euler`를 준 body를 컴파일해 SciPy와 비교해 확인했습니다.

슬라이드에 없는 함정 하나를 더 적습니다. 글자 크기의 뜻이 도구마다 반대입니다. SciPy는 소문자가 고정 축, 대문자가 움직이는 축입니다. MuJoCo의 `<compiler eulerseq="...">`는 소문자가 움직이는 축, 대문자가 고정 축입니다. MuJoCo 기본값 `eulerseq="xyz"`는 SciPy `"XYZ"`와 같고, MJCF에 `eulerseq="XYZ"`를 적으면 SciPy `"xyz"`, 곧 URDF의 `rpy`와 같아집니다((10, 20, 30)도로 확인). 슬라이드의 "MuJoCo euler = 대문자 XYZ"는 SciPy 이름으로 말한 것입니다.

`b05`는 이 약속을 ROS로 확인합니다. 고정 관절 하나에 `rpy`(10, 20, 30)도만 적은 URDF를 `robot_state_publisher`로 띄우고, 같은 세 숫자를 `static_transform_publisher`(움직이지 않는 변환 하나를 명령줄로 알리는 ROS 명령, 27차시)에도 준 뒤, tf2에 두 회전을 물어 후보 셋과 비교합니다. 출력입니다(원고, 슬라이드 22. 2026-12-02 컨테이너 실행도 같습니다).

```text
Rz(요) @ Ry(피치) @ Rx(롤)  : URDF True  / static_transform_publisher True
scipy 소문자 'xyz'(고정 축)   : URDF True  / static_transform_publisher True
scipy 대문자 'XYZ'(움직이는 축) : URDF False / static_transform_publisher False
```

ROS 없이 확인할 수 있는 부분(후보 셋의 관계)은 직접 계산했습니다. $R_zR_yR_x$는 SciPy `"xyz"`와 같고 `"XYZ"`와는 다릅니다. 두 행렬은 칸마다 최대 0.181 차이가 납니다. 결론: URDF의 `rpy`와 `static_transform_publisher`의 `--roll --pitch --yaw`는 같은 약속(고정 축, $R_zR_yR_x$)이고, MuJoCo의 `euler`와는 다릅니다. URDF를 MJCF로 손으로 옮길 때 가장 많이 틀리는 곳입니다. MJCF에 `eulerseq="XYZ"`를 쓰거나 쿼터니언(`quat`)으로 옮기면 피할 수 있습니다.

### 직접 실행 (슬라이드 23, `lab24.py`)

1. `b01`, `b03`, `b04`를 컨테이너에서 돌려 화면의 출력과 맞춰 본다.
2. `lab24.py` (1): `two_link_arm.urdf`에서 `elbow`의 `<axis>` 줄을 지운다. check_urdf는 통과할까. 어깨 30도, 팔꿈치 45도의 손끝은 어디로 갈까.
3. `lab24.py` (2): rpy (90, 0, 90)도가 소문자 `xyz`인지, `tip`의 x축이 그림과 같은지 확인한다.

`lab24.py` 맨 위에 강사가 적은 기대 출력입니다. 노트를 쓸 때는 파일을 돌리지 못해 check_urdf를 뺀 계산(URDF 순기구학, 회전 행렬)을 ROS 없이 다시 해서 같은 숫자를 얻었습니다. 2026-12-02 컨테이너 실행도 기대 출력과 같습니다.

```text
(1) check_urdf 통과, elbow.axis = None, 손끝 [0.424 0.49 0.05] → [0.606 0.35 0.05]
(2) 소문자 xyz True, 대문자 XYZ False, tip 의 x축 [0. 1. 0.], z축 [1. 0. 0.]
```

(1)을 손으로 풀어 봅니다. `axis`가 없으면 팔꿈치는 기본값인 위팔 좌표계의 x축으로 돕니다. 그런데 위팔 좌표계의 x축은 위팔이 뻗은 방향이고, 아래팔과 손끝(아래팔 좌표계의 (0.3, 0, 0))도 그 선 위에 있습니다. 자기 길이 방향을 축으로 도는 것이라 팔꿈치를 45도 돌려도 아래팔이 제자리에서 비틀릴 뿐이고, 손끝은 쭉 편 팔의 자리에 남습니다.

$$\mathbf p_{\text{tip}} = (0.4 + 0.3)\,(\cos 30°, \sin 30°) = 0.7 \times (0.866, 0.5) = (0.606, 0.35),\quad z = 0.05$$

아래팔의 z축은 (0.354, -0.612, 0.707)로 기울었습니다(직접 계산). `axis`는 빠져도 되는 요소라서 check_urdf도 통과합니다. 검사기가 잡지 못하는 의미의 실수입니다.

### 확인 문제 (슬라이드 24)

"회전 관절에 limit을 빠뜨린 URDF, 무엇이 일어날까요?" 답은 "나: check_urdf는 거부, urdf_parser_py는 통과"입니다. 덧붙인 질문 "URDF를 읽어 좌표계를 계산하는 robot_state_publisher는 어느 쪽에 가까울까?"의 답은 check_urdf 쪽입니다. 둘 다 같은 C++ 해석기 urdfdom을 씁니다(슬라이드 17 표의 마지막 줄).

### 자주 하는 실수 (24차시)

- `axis`를 빼먹음: 기본값 x축으로 돕니다. MJCF의 `hinge`(기본 z축) 습관 때문에 잦고, 검사기도 못 잡습니다.
- `rpy`를 도로 적음: `rpy="0 90 0"`은 90 rad(약 5157도)입니다. URDF의 각도는 모두 rad입니다.
- URDF의 `rpy`를 MJCF의 `euler`에 그대로 옮김: 같은 숫자가 다른 자세가 됩니다. MJCF 쪽에 `eulerseq="XYZ"`를 적거나 쿼터니언으로 옮깁니다.
- 링크 이름 오타: `urdf_parser_py`에서는 "Multiple roots detected"라는 엉뚱해 보이는 말로 나옵니다. 오타 난 관절의 자식 링크가 부모 없는 링크로 남기 때문입니다.
- 파이썬에서 읽혔으니 됐다고 생각함: `robot_state_publisher`는 check_urdf와 같은 엄격한 해석기를 씁니다. 고쳤으면 `check_urdf`부터 돌립니다.
- 실행 환경: cmd.exe에서 `${PWD}`를 씀(→ `%cd%`), `out` 폴더를 만들지 않음, `-w /out`을 빼서 결과 파일이 읽기 전용 `/src`에 쓰이려다 실패함.

### 맞는 위키백과 문서

Euler angles(고정 축과 움직이는 축, 순서), Rotation matrix, Tree (graph theory), XML.

---

## 25차시: visual · collision · inertial, 예제 팔을 URDF로 (슬라이드 26~48, 원고 6.3 · 6.4)

수업일: 2026-11-20(금) 오전. 오전 앞부분에 5장 교안에 남은 launch 부분을 마친 뒤 이 차시를 다뤘습니다.

### 이 차시가 푸는 문제

URDF는 링크 하나에 모양을 두 번(visual, collision), 질량을 한 번(inertial) 적습니다. 이 차시는 왜 셋으로 나누는지, 질량과 관성 숫자는 어디서 오는지, 그 숫자가 틀리면 무엇이 달라지는지를 MuJoCo로 봅니다. 그다음 3장의 6자유도 예제 팔을 파이썬으로 URDF 글로 바꾸고, URDF를 읽어 순기구학을 계산하는 함수를 만들어 3장 함수와 검산합니다. 이 함수가 26차시 `robot_state_publisher`가 안에서 하는 일입니다.

### 6.3 세 요소와 그것을 쓰는 프로그램 (슬라이드 27~29)

| 부분 | 무엇 | 누가 쓰나 | 보통의 모양 |
|---|---|---|---|
| `visual` | 사람 눈에 보이는 모양 | RViz 같은 화면 도구 | 자세한 3D 메시(mesh: STL, DAE 파일) |
| `collision` | 부딪힘을 계산하는 모양 | 시뮬레이터, 충돌 검사, 경로 계획 | 원기둥·상자·공 같은 단순한 모양, 조금 크게 |
| `inertial` | 질량, 무게중심, 관성 | 시뮬레이터, 동역학 계산 | 숫자 |

충돌 계산은 1초에 수백 번 하므로 모양이 단순할수록 빠릅니다. 그리고 실제로 닿기 전에 "닿았다"고 판단하도록 실물보다 조금 크게 잡습니다. `two_link_arm.urdf`의 위팔은 visual 반지름 0.02m, collision 반지름 0.025m이고 자리와 길이는 같습니다.

같은 URDF를 읽어도 프로그램마다 쓰는 요소가 다릅니다(슬라이드 29).

| 요소 | RViz(화면) | MuJoCo(시뮬레이터) | check_urdf | robot_state_publisher |
|---|---|---|---|---|
| visual | 그린다(기본) | 기본 설정이 버린다 | 문법만 | 안 쓴다 |
| collision | "Collision Enabled"를 켜면 그린다 | 접촉 계산. inertial이 없으면 이 부피로 질량까지 만든다 | 문법만 | 안 쓴다 |
| inertial | 안 쓴다 | 움직임 계산(힘 → 각도) | 문법만 | 안 쓴다(joint만 쓴다) |

그래서 세 가지 일이 생깁니다. ① visual만 있는 `base_link`는 MuJoCo 기본 설정에서 사라집니다. ② inertial을 빠뜨려도 MuJoCo는 collision 부피로 질량을 지어 오류 없이 돕니다. ③ RViz 화면이 멀쩡해도 inertial은 틀렸을 수 있습니다. 화면은 visual만 그리니까요. 아래 MuJoCo 절들에서 셋을 직접 확인합니다.

### 6.3 collision의 안전 여유 (슬라이드 30)

강사는 `two_link_arm.urdf`에 기둥(반지름 0.03m, 중심 (0.3, 0.12))을 MjSpec으로 더하고, 어깨를 0도부터 0.1도씩 돌리며 MuJoCo가 접촉을 처음 찾는 각도를 쟀습니다(`revised/make_figures2.py`의 F16). collision(0.025)은 12.1도에 닿고, collision을 visual 크기(0.02)로 줄이면 12.9도에 닿습니다. 반지름 5mm의 여유가 0.8도 먼저 닿게 만듭니다. 학습자 PC에서 같은 계산을 다시 해서 같은 두 각도를 얻었습니다.

슬라이드가 건너뛴 도형 계산입니다. 위에서 보면 위팔은 어깨(원점)에서 각도 $\theta$ 방향으로 뻗은 막대이고, 표면은 중심선에서 $r$만큼 떨어져 있습니다. 기둥 중심 $\mathbf c = (0.3, 0.12)$에서 중심선까지의 거리는 $|\mathbf c|\sin(\varphi - \theta)$입니다($|\mathbf c| = 0.3231$m, $\varphi = \operatorname{atan2}(0.12, 0.3) = 21.80°$). 이 거리가 기둥 반지름 $\rho = 0.03$과 막대 반지름 $r$의 합이 될 때 처음 닿으므로

$$\theta_{\text{접촉}} = \varphi - \arcsin\frac{\rho + r}{|\mathbf c|}$$

입니다. $r = 0.025$이면 $21.80° - \arcsin(0.055/0.3231) = 21.80° - 9.80° = 12.00°$, $r = 0.02$이면 $21.80° - 8.90° = 12.90°$입니다. MuJoCo의 12.1도는 0.1도 간격으로 찾았기 때문입니다(12.0도에서는 표면이 꼭 맞닿기만 해서 접촉으로 세지 않음). 대략으로는 $\Delta\theta \approx \Delta r / |\mathbf c| = 0.005/0.3231 = 0.0155$ rad $\approx 0.89°$입니다.

반지름은 모두 책이 정한 예제 값입니다. 두관절팔만 여유를 보여 주려고 collision을 키웠고, 코드로 만드는 팔은 반지름 변수 하나를 visual과 collision에 함께 넣습니다.

| 파일 | visual 반지름 | collision 반지름 | 관성 계산에 넣은 r |
|---|---|---|---|
| `two_link_arm.urdf` | 0.02 | 0.025 | 0.02 |
| `arm_urdf.py`, `example_arm.urdf.xacro` | 0.02 | 0.02(같은 변수) | 0.02 |
| `three_joint_arm.urdf.xacro` | 0.015 | 0.015(같은 변수) | 0.015 |

실물 SO-101(28차시)은 visual과 collision에 같은 STL 메시를 씁니다. 정확하지만 계산이 무겁습니다.

### 6.3 관성: 돌리기 어려운 정도 (슬라이드 31~33, 부록 106~107, `b06_inertia.py`)

직선 운동에서 질량 $m$이 속도의 변화를 버티듯($F = ma$), 회전 운동에서는 관성(회전 관성, moment of inertia) $I$가 회전 속도의 변화를 버팁니다.

$$\tau = I\alpha,\qquad I = \int r_\perp^2\,dm$$

$r_\perp$는 질량 조각 $dm$에서 회전축까지의 거리입니다. 같은 질량이라도 축에서 멀리 있을수록(거리의 제곱으로) 돌리기 어렵습니다. MJCF는 모양에서 관성을 계산해 줬지만(4장), URDF는 직접 적어야 합니다. 실물 로봇은 CAD가 계산해 내보내고, 이 장의 팔은 원기둥 막대라 공식으로 적습니다.

3차원에서는 축마다 값이 달라서 3×3 관성 행렬(관성 텐서)로 적습니다. 도는 빠르기 $\boldsymbol\omega$를 회전량(각운동량) $\mathbf L$로 바꾸는 행렬입니다(부록 106).

$$\mathbf L = I\boldsymbol\omega,\qquad I = \begin{bmatrix} I_{xx} & I_{xy} & I_{xz} \\ I_{xy} & I_{yy} & I_{yz} \\ I_{xz} & I_{yz} & I_{zz} \end{bmatrix},\qquad I_{xx} = \int (y^2+z^2)\,dm,\quad I_{xy} = -\int xy\,dm$$

대칭이라 아홉 칸 중 여섯 칸(`ixx ixy ixz iyy iyz izz`)만 적습니다. URDF는 대각선 밖 칸에 음수 부호가 붙은 값을 그대로 적습니다. 좌표축을 몸의 대칭축(주축, principal axes)에 맞추면 대각선 밖 셋이 모두 0입니다.

꽉 찬 원기둥(질량 $m$, 반지름 $r$, 길이 $L$)의 공식을 유도합니다. 슬라이드는 결과만 적었습니다.

- 길이 방향 축: 반지름 $s$, 두께 $ds$인 얇은 원통 껍질의 질량은 $dm = \frac{m}{\pi r^2}\,2\pi s\,ds$이고, 모두 축에서 $s$만큼 떨어져 있습니다.
  $$I_{\text{길이}} = \int_0^r s^2\,\frac{2m}{r^2}\,s\,ds = \frac{2m}{r^2}\cdot\frac{r^4}{4} = \frac{m r^2}{2}$$
- 수직인 축: 막대가 x축 방향으로 누워 있다고 합시다. $I_{yy} = \int (x^2 + z^2)\,dm = \int x^2\,dm + \int z^2\,dm$입니다. 길이 방향으로는 질량이 $[-L/2, L/2]$에 고르게 퍼져 있으므로 $\int x^2\,dm = \frac{m}{L}\int_{-L/2}^{L/2} x^2\,dx = \frac{mL^2}{12}$입니다. 단면은 원이라 $\int (y^2+z^2)\,dm = \frac{mr^2}{2}$이고 $y$, $z$가 대칭이라 $\int z^2\,dm = \frac{mr^2}{4}$입니다. 더하면
  $$I_{\text{수직}} = \frac{mL^2}{12} + \frac{mr^2}{4} = \frac{m(3r^2 + L^2)}{12}$$

| | 질량 | 길이 방향 $mr^2/2$ | 수직 $m(3r^2+L^2)/12$ | 비 |
|---|---|---|---|---|
| upper_arm (r 0.02, L 0.4) | 0.5kg | $0.5 \times 0.02^2/2 = 0.0001$ | $0.5 \times 0.1612/12 = 0.00672$ | 67배 |
| forearm (r 0.02, L 0.3) | 0.3kg | 0.00006 | $0.3 \times 0.0912/12 = 0.00228$ | 38배 |

막대를 손가락으로 비비며 돌리기(길이 방향)는 쉽고, 야구 방망이처럼 휘두르기(수직)는 어렵습니다. 수직 축 값은 $L^2$이 좌우합니다. 위팔 길이를 0.4m에서 0.8m로 늘리면 0.02672가 되어 약 4배(3.98배)입니다. 슬라이드 32는 "점 200만 개로 직접 더해 같은 값을 확인"했다고 적었습니다. 학습자 PC에서도 원기둥 안에 무작위 점 200만 개를 뿌려 더했더니 $I_{xx} = 0.000100$, $I_{yy} = 0.006717$, $I_{xy} \approx -1.4\times10^{-7}$(0에 가까움)이었습니다.

`b06_inertia.py`는 URDF에 적힌 관성을 공식과 비교합니다. 직접 실행 출력입니다(원고, 슬라이드 31과 같음).

```text
upper_arm: 질량 0.5kg, 무게중심 [0.2, 0.0, 0.0]
  공식  ixx 0.00010, iyy=izz 0.00672
  URDF  ixx 0.00010, iyy=izz 0.00672
forearm: 질량 0.3kg, 무게중심 [0.15, 0.0, 0.0]
  공식  ixx 0.00006, iyy=izz 0.00228
  URDF  ixx 0.00006, iyy=izz 0.00228
```

볼 곳:

- 위팔은 링크 좌표계의 x축 방향으로 누운 막대라서 `ixx`가 작은 길이 방향 값입니다. 28차시처럼 z축 방향으로 세운 막대(`arm_urdf.py`, xacro 파일들)에서는 `izz`가 작은 값입니다.
- 관성은 무게중심 기준이라 `inertial`의 `origin`에 무게중심(막대 한가운데 0.2m)을 함께 적었습니다.
- `b06`은 collision에서 길이를 읽지만 반지름은 0.02를 직접 넣습니다. 관성은 실제 막대(visual) 크기로 계산했다는 뜻입니다(위 표의 "관성 계산에 넣은 r").

부록 106은 대각선 밖 칸이 0이 아닌 예를 보입니다. 같은 위팔을 xy 평면에서 45도 기울이면 $I' = R\,I\,R^\top$에서 $I'_{xx} = I'_{yy} = (0.0001 + 0.00672)/2 = 0.00341$, $I'_{xy} = (0.0001 - 0.00672)/2 = -0.00331$입니다. x축으로만 돌려도($\boldsymbol\omega = (1, 0, 0)$) $\mathbf L = (0.00341, -0.00331, 0)$이라 y 방향 회전량이 생겨 흔들립니다. 손으로 만든 URDF는 대개 주축에 맞춰 0으로 두고, CAD가 뽑은 실물 팔 파일에는 0이 아닌 값이 자주 나옵니다. 부록 107은 다른 모양의 공식입니다: 상자(변 a, b, c)는 $I_{xx} = m(b^2+c^2)/12$처럼 그 축에 수직인 두 변만 들어가고, 꽉 찬 공은 세 축 모두 $\frac{2}{5}mr^2$입니다.

### 6.3 MuJoCo로 URDF 읽기 (슬라이드 34~36, `b07_mujoco_urdf_host.py`)

MuJoCo는 URDF를 바로 읽습니다. `mujoco.MjModel.from_xml_string`에 MJCF 대신 URDF 글을 넣으면 됩니다. `b07`은 두관절팔을 세 번 읽습니다: 그대로, MuJoCo 전용 설정을 끼워서, 위팔의 `<inertial>`을 잘라 내고. 직접 실행 출력입니다(Windows uv, 원고·슬라이드 34, 36과 같음).

```text
몸체: ['world', 'upper_arm', 'forearm']
관절: ['shoulder', 'elbow'] / 범위(rad): [-2.618  2.618]
모양(geom) 수: 2 / 질량(kg): [0.  0.5 0.3]
설정 뒤 몸체: ['world', 'base_link', 'upper_arm', 'forearm', 'tip'] / 모양 수: 5
위팔 inertial 없음 → 질량 0.785kg, 관성 [0.01059 0.01059 0.00025]
```

읽는 법:

- 움직이지 않는 몸체는 합쳐집니다(`fusestatic`). `base_link`는 바닥(`world`)에 고정되어 있고 `tip`은 아래팔에 고정되어 있어서, 각각 부모에 합쳐져 몸체가 셋입니다.
- 보이는 모양은 버립니다(`discardvisual`). 모양 둘은 위팔과 아래팔의 collision입니다. visual만 있던 `base_link`에는 아무것도 남지 않았습니다.
- 관절 범위(±2.618 rad)와 질량(0.5, 0.3kg)은 그대로 옮겨졌습니다.
- URDF 안에 `<mujoco><compiler discardvisual="false" fusestatic="false"/></mujoco>`를 끼우면 몸체 다섯, 모양 다섯(visual 셋 + collision 둘)이 됩니다. 다른 ROS 도구는 이 `<mujoco>` 요소를 무시합니다. 슬라이드 35는 두 설정으로 그린 그림입니다. 기본 설정에서는 받침이 사라지고 주황 collision 둘만 보입니다.

마지막 줄이 가장 중요합니다. 위팔의 `inertial`을 빠뜨렸더니 오류 없이 0.785kg짜리 위팔이 생겼습니다. 우리가 적은 0.5kg이 아닙니다. MuJoCo가 남은 collision 원기둥(r 0.025, L 0.4)에 물의 밀도(1000kg/m³)를 채워 질량을 지어냈습니다.

$$m = \rho V = 1000 \times \pi \times 0.025^2 \times 0.4 = 1000 \times 7.854\times10^{-4} = 0.785\ \text{kg}$$

관성도 같은 원기둥 공식으로 맞습니다: $0.785 \times (3\times0.025^2 + 0.4^2)/12 = 0.01059$, $0.785 \times 0.025^2/2 = 0.00025$. MuJoCo는 관성을 원기둥 자기 축(주축) 기준으로 적어서 길이 방향 값 0.00025가 셋째 칸에 옵니다. 4장에서 본 "질량을 안 적으면 물의 밀도"가 여기서도 조용히 적용되었습니다. 오류가 나지 않으니 `model.body_mass`를 URDF 숫자와 비교해야 찾을 수 있습니다.

Windows 주의: `b07`과 `b08`은 `read_text()`에 인코딩을 적지 않았습니다. 한국어 Windows에서 파이썬 UTF-8 모드가 꺼져 있으면 `두관절팔.urdf`의 한글 주석에서 `UnicodeDecodeError: 'cp949' codec can't decode ...`로 멈춥니다(학습자 PC에서 확인). `read_text(encoding="utf-8")`로 고치거나 `PYTHONUTF8=1`을 켭니다.

### 6.3 질량이 틀리면 움직임이 틀린다 (슬라이드 37, `b08_inertia_matters_host.py`)

보이는 모양은 똑같고 inertial만 다른 팔 셋에 어깨 토크 0.2N·m를 1초 동안 줍니다(`data.qfrc_applied[0] = 0.2`). 팔꿈치에는 힘을 주지 않아 자유롭게 휘둘립니다. URDF에서 읽은 모델은 timestep 0.002초, 관절 감쇠 0이라 500걸음입니다(학습자 PC에서 확인). 직접 실행 출력입니다(원고, 슬라이드 37과 같음).

```text
올바른 URDF      : 1초 뒤 어깨    97.7도, 팔꿈치 -131.3도
무게중심 origin을 빠뜨림: 1초 뒤 어깨   135.6도, 팔꿈치  -84.6도
질량을 g 단위로 적음  : 1초 뒤 어깨     0.3도, 팔꿈치   -0.9도
```

슬라이드가 건너뛴 계산입니다. 어깨가 느끼는 관성은 무게중심 기준 관성에 평행축 정리(parallel axis theorem)의 항을 더한 것입니다.

$$I_{\text{어깨}} = I_{\text{cm}} + m d^2$$

- 올바른 위팔: $0.00672 + 0.5 \times 0.2^2 = 0.02672$.
- 무게중심 `origin`을 빠뜨린 위팔: 무게중심이 링크 원점(어깨 축 위, $d = 0$)으로 가서 $0.00672$. 4배 작아지니 훨씬 잘 돕니다(135.6도).
- 질량을 500으로 적은 위팔: 관성 칸은 그대로인데 $m d^2 = 500 \times 0.04 = 20$이 됩니다. 어깨 관성이 약 170배가 되어 $\theta \approx \frac{1}{2}\frac{\tau}{I}t^2 = \frac{0.2}{2 \times 20.1} = 0.005$ rad $= 0.3°$입니다.

올바른 팔이 97.7도나 도는 데에도 이유가 있습니다. 팔꿈치를 고정하면 팔 전체가 한 덩어리라서 어깨 관성은

$$I = \underbrace{0.02672}_{\text{위팔}} + \underbrace{0.00228 + 0.3 \times 0.55^2}_{\text{아래팔}} = 0.11975,\qquad \alpha = \frac{0.2}{0.11975} = 1.67\ \text{rad/s}^2,\qquad \theta = \tfrac{1}{2}\alpha t^2 = 0.835\ \text{rad} = 47.8°$$

입니다. `elbow`를 `fixed`로 바꿔 MuJoCo로 돌리니 47.9도였습니다. 팔꿈치가 자유로우면 아래팔이 뒤로 휘둘리며 어깨가 덜 끌고 가도 됩니다. 0도 자세에서 MuJoCo의 질량 행렬은

$$M = \begin{bmatrix} 0.11975 & 0.02703 \\ 0.02703 & 0.00903 \end{bmatrix}$$

입니다($M_{11} = 0.00228 + 0.3\times0.15^2$, $M_{01} = M_{11} + 0.3\times0.4\times0.15$). 팔꿈치 토크가 0이면 둘째 줄에서 $\ddot q_2 = -(M_{10}/M_{11})\ddot q_1$이고, 첫째 줄에 넣으면 어깨가 느끼는 관성은 $M_{00} - M_{01}^2/M_{11} = 0.0388$로 3배 작아집니다. 그래서 어깨는 두 배쯤 더 돌고, 팔꿈치는 반대쪽(-131.3도)으로 휘둘립니다.

화면에 그리면 세 팔은 모양이 똑같습니다. inertial의 실수는 "모터가 생각보다 약하다", "팔이 이상하게 휘청인다"는 모습으로만 드러납니다. 17장의 강화 학습이나 20장의 sim2real에서 이런 숫자 하나가 성패를 가르기도 합니다(원고).

### 직접 실행 (슬라이드 45, 46, `lab25_host.py`)

1. `b07`, `b08`을 Windows에서 실행해 화면 값과 맞춰 본다.
2. `lab25_host.py`: 어깨 토크를 0.4N·m로 두 배 하면 1초 뒤 어깨는 97.7도의 두 배(195도)가 될까.
3. 같은 파일에서 아래팔 질량만 0.3 → 0.6kg으로 바꾸면 어깨와 팔꿈치는 어떻게 달라질까.

직접 실행 출력입니다(`lab25_host.py`의 기대 출력, 슬라이드 46과 같음).

```text
올바른 URDF, 0.2N·m : 어깨   97.7도, 팔꿈치 -131.3도
올바른 URDF, 0.4N·m : 어깨  146.6도, 팔꿈치    7.9도
아래팔 0.6kg, 0.2N·m: 어깨   66.4도, 팔꿈치 -135.1도
```

토크를 두 배로 해도 각도는 두 배가 아닙니다. 팔이 움직이는 식은 $M(q)\ddot q + C(q, \dot q)\dot q = \tau$라서, 팔꿈치 각도에 따라 질량 행렬 $M$이 바뀌고($\cos q_2$ 항), 빨리 돌수록 원심력·코리올리 힘($C$ 항)이 커집니다. 토크를 15가지로 바꿔 같은 계산을 다시 했습니다(슬라이드 46 그래프, `make_figures.py`의 F4와 같은 계산).

| 어깨 토크 (N·m) | 0.05 | 0.10 | 0.15 | 0.20 | 0.25 | 0.30 | 0.35 | 0.40 |
|---|---|---|---|---|---|---|---|---|
| 1초 뒤 어깨 (도) | 29.1 | 50.7 | 73.3 | 97.7 | 120.6 | 137.6 | 146.1 | 146.6 |
| 0.2N·m 값을 정비례로 늘린 값 | 24.4 | 48.9 | 73.3 | 97.7 | 122.1 | 146.6 | 171.0 | 195.4 |
| 1초 뒤 팔꿈치 (도) | -79.0 | -116.3 | -132.6 | -131.3 | -115.2 | -87.1 | -46.9 | 7.9 |

0.125~0.25N·m에서는 정비례 선과 2% 안으로 가깝고, 그 위로는 어깨가 덜 돕니다. 0.1N·m에서는 4%, 0.05N·m에서는 19% 차이가 나서 작은 토크 쪽도 정비례는 아닙니다(표에 없는 0.125N·m는 61.7도, 정비례 61.1도). 아래팔이 무거우면 어깨에서 본 관성이 커져 같은 힘에 덜 돕니다(66.4도).

### 6.4 목록에서 URDF 글로 (슬라이드 38, `arm_urdf.py`)

3장 3.9절에서 `EXAMPLE_ARM` 목록을 MJCF 글로 바꾼 `arm_model.py`처럼, `arm_urdf.py`는 같은 목록을 URDF 글로 바꿉니다. 관절 하나마다 "관절 + 그 뒤 링크"를 만듭니다.

- 관절 i: `joint{i}`, 부모 `link{i-1}`(첫 관절은 `base_link`), `origin xyz` = 목록의 위치, `rpy="0 0 0"`, `axis` = 목록의 축, `limit` ±3.14159 rad, effort 10, velocity 2.
- 링크 i: 자기 z축 방향으로 다음 관절까지 뻗은 막대(원기둥). 길이 = 다음 관절의 z 거리, 마지막 `link6`의 길이는 손끝 거리 0.05. 질량 = 선밀도(1m당 2kg, 예제용으로 정한 값) × 길이. 관성은 위의 원기둥 공식(r 0.02).
- 끝에 `tip_joint`(fixed, 0.05) + 빈 링크 `tip`.

| 링크 | base_link | link1 | link2 | link3 | link4 | link5 | link6 |
|---|---|---|---|---|---|---|---|
| 길이 (m) | 0.10 | 0.10 | 0.30 | 0.25 | 0.05 | 0.05 | 0.05 |
| 질량 (kg) | 0.2 | 0.2 | 0.6 | 0.5 | 0.1 | 0.1 | 0.1 |

예: 목록의 `("어깨", [0, 0, 0.10], [0, 1, 0])` → `joint2`(origin `0 0 0.1`, axis `0 1 0`) + `link2`(길이 0.3, 질량 0.6kg, 관성 (0.00456, 0.00456, 0.00012)). 이름(`base_link`, `link1`~`link6`, `tip`, `joint1`~`joint6`)은 3.9절 MJCF와 맞췄습니다. ROS의 좌표계 이름은 영문 소문자와 밑줄로 짓는 것이 관례입니다.

```python
def cylinder_inertia(mass: float, length: float) -> tuple[float, float, float]:
    """Solid cylinder along z, about its center of mass: (ixx, iyy, izz)."""
    side = mass * (3 * RADIUS**2 + length**2) / 12
    return side, side, mass * RADIUS**2 / 2
```

이 팔은 관절마다 `axis`로 축을 정하고 `rpy`는 모두 0입니다. 28차시의 실물 팔 URDF는 반대로 `axis`를 모두 z로 두고 `rpy`로 관절 좌표계를 돌려 놓습니다. 둘 다 같은 팔을 적는 올바른 방법입니다.

### 6.4 URDF로 순기구학 (슬라이드 39~42, `urdf_kinematics.py`)

24차시 식의 두 조각을 함수로 만듭니다.

```python
def origin_transform(origin) -> np.ndarray:
    """<origin xyz rpy>: Trans(xyz) @ R(rpy), rpy = fixed-axis roll, pitch, yaw (SciPy "xyz")."""
    if origin is None:                                   # no <origin>: stay in place
        return np.eye(4)
    xyz = origin.xyz or [0.0, 0.0, 0.0]
    rpy = origin.rpy or [0.0, 0.0, 0.0]
    return transform(Rotation.from_euler("xyz", rpy).as_matrix(), xyz)


def joint_motion(joint, value: float) -> np.ndarray:
    """Revolute joints turn about the axis, prismatic joints slide along it."""
    axis = np.array(joint.axis if joint.axis is not None else [1.0, 0.0, 0.0])   # default axis: x
    if joint.type in ("revolute", "continuous"):
        return axis_rotation(axis, value)
    if joint.type == "prismatic":
        return translation(axis * value)
    return np.eye(4)                                     # fixed
```

회전 관절은 3장의 `axis_rotation`, 곧 로드리게스 회전 공식(Rodrigues' rotation formula)으로 돕니다. 슬라이드 40의 공식을 유도합니다. 단위 축 $\mathbf k$ 둘레로 벡터 $\mathbf v$를 $q$만큼 돌린다고 합시다. $\mathbf v$를 축 방향 성분 $\mathbf v_\parallel = (\mathbf k\cdot\mathbf v)\mathbf k$와 수직 성분 $\mathbf v_\perp$로 나누면, $\mathbf v_\parallel$은 그대로이고 $\mathbf v_\perp$는 $\mathbf v_\perp$와 $\mathbf k\times\mathbf v$가 만드는 평면에서 돕니다.

$$R\mathbf v = \mathbf v_\parallel + \cos q\,\mathbf v_\perp + \sin q\,(\mathbf k\times\mathbf v)$$

$\mathbf k\times(\mathbf k\times\mathbf v) = (\mathbf k\cdot\mathbf v)\mathbf k - \mathbf v = -\mathbf v_\perp$를 쓰면

$$R\mathbf v = \mathbf v + \sin q\,(\mathbf k\times\mathbf v) + (1-\cos q)\,\mathbf k\times(\mathbf k\times\mathbf v),\qquad R = I + \sin q\,K + (1-\cos q)\,K^2$$

입니다. $K$는 $K\mathbf v = \mathbf k\times\mathbf v$가 되는 3×3 행렬입니다. 예: $\mathbf v = (1,0,0)$, $\mathbf k = z$, $q = 30°$이면 $\mathbf k\times\mathbf v = (0,1,0)$, $\mathbf k\times(\mathbf k\times\mathbf v) = (-1,0,0)$이라 $R\mathbf v = (1,0,0) + 0.5\,(0,1,0) + 0.134\,(-1,0,0) = (0.866, 0.5, 0)$입니다. 축이 z이면 $R = R_z(q)$가 됩니다.

`shoulder`를 30도 돌린 한 관절의 변환입니다(슬라이드 40).

$$\underbrace{\begin{bmatrix}1&0&0&0\\0&1&0&0\\0&0&1&0.05\\0&0&0&1\end{bmatrix}}_{\text{원점\_변환}}\;\underbrace{\begin{bmatrix}0.866&-0.5&0&0\\0.5&0.866&0&0\\0&0&1&0\\0&0&0&1\end{bmatrix}}_{\text{관절\_움직임}} = \begin{bmatrix}0.866&-0.5&0&0\\0.5&0.866&0&0\\0&0&1&0.05\\0&0&0&1\end{bmatrix} = T_{\text{base},\,\text{upper\_arm}}$$

높이 0.05로 옮긴 뒤 z축으로 30도 돈 좌표계입니다. `origin_transform @ joint_motion`의 뜻은 "부모 좌표계에서 관절이 달린 자리로 옮기고(URDF에 적힌 고정 값), 그 자리에서 관절 각도만큼 돈다(실행할 때 바뀌는 값)"이고, 결과는 부모에서 본 자식 좌표계입니다.

`urdf_forward_kinematics(robot, joint_values, end, start=None)`은 뿌리(또는 `start`)에서 `end` 링크까지 `get_chain(..., links=False)`로 지나가는 관절 이름을 얻고, 관절마다 이 한 쌍을 오른쪽에 곱합니다. 값을 주지 않은 관절은 `joint_values.get(name, 0.0)`으로 0도가 됩니다. 27차시의 tf2는 각도를 모르는 관절에서 나무가 끊기는데, 이 함수는 조용히 0도로 계산한다는 점이 다릅니다.

두관절팔을 어깨 30도, 팔꿈치 45도로 따라가면 이렇습니다(슬라이드 42, 직접 계산으로 확인).

| 지나는 관절 | shoulder | elbow | tip_joint (fixed) |
|---|---|---|---|
| `origin_transform`(자리로 옮기기) | (0, 0, 0.05)만큼 이동 | (0.4, 0, 0)만큼 이동 | (0.3, 0, 0)만큼 이동 |
| `joint_motion`(돌기) | $R_z(30°)$ | $R_z(45°)$ | 단위 행렬 |
| 곱한 뒤 T의 위치 | (0, 0, 0.05) | (0.346, 0.200, 0.05) | (0.424, 0.490, 0.05) |
| z축 회전 | 30° | 30 + 45 = 75° | 75° |

"자리로 옮기기"는 앞 관절이 돌려 놓은 방향을 따라갑니다. 그래서 elbow의 0.4는 30도 방향, tip의 0.3은 75도 방향입니다: $(0.4\cos30° + 0.3\cos75°,\ 0.4\sin30° + 0.3\sin75°) = (0.424, 0.490)$. ROS에서는 `robot_state_publisher`가 관절마다 이 한 쌍을 계산해 `/tf`로 보내고, tf2가 물어본 사슬을 따라 곱합니다(26차시).

### 6.4 순기구학 검산 (슬라이드 43, 44, `b09_arm_urdf.py`)

`b09`는 `arm_urdf.py`로 만든 URDF를 읽어 3장 3.3절 자세 (30, 45, 60, 0, 45, 0)도의 손끝을 계산하고, 무작위 자세 100개에서 3장 `forward_kinematics`와 4×4 행렬을 비교합니다. 직접 실행 출력입니다(원고, 슬라이드 43과 같음).

```text
만든 URDF: 86 줄
  <joint name="joint1" type="revolute">
    <parent link="base_link"/><child link="link1"/>
    <origin xyz="0 0 0.1" rpy="0 0 0"/>
    <axis xyz="0 0 1"/>
    <limit lower="-3.14159" upper="3.14159" effort="10" velocity="2"/>
  </joint>
사슬: ['joint1', 'joint2', 'joint3', 'joint4', 'joint5', 'joint6', 'tip_joint']
URDF로 계산한 손끝: [0.478 0.276 0.248]
3장 순기구학 손끝 : [0.478 0.276 0.248]
자세 100개, 4×4 행렬 최대 차이: 0.0e+00
```

차이가 반올림 오차조차 없는 정확한 0인 이유(슬라이드 44): 두 코드가 같은 곱셈을 같은 순서로 합니다. 3장은 `T @ translation(position) @ axis_rotation(axis, angle)`, URDF판은 `T @ origin_transform(…) @ joint_motion(…)`이고, `rpy`가 0이라 `origin_transform(…)`은 `translation(position)`에 단위 행렬을 곱한 것입니다. 단위 행렬을 곱하는 것은 부동소수점에서도 값을 바꾸지 않고, 두 쪽 모두 같은 로드리게스 함수를 씁니다. 목록에서 URDF로 옮기는 동안 정보가 빠지지 않았다는 뜻입니다.

차이가 0이 아니면 그 크기가 왜 나왔는지 설명할 수 있어야 합니다. 이 장에서는 두 번 나옵니다: tf2를 거친 값 4.4e-16(26차시, 쿼터니언 메시지를 거치며 계산 순서가 달라짐)과 DH로 만든 myCobot URDF 1.9e-11(28차시, 숫자를 12자리로 줄여 적음).

### 확인 문제 (슬라이드 47)

"위팔의 `<inertial>`을 통째로 빠뜨리고 MuJoCo로 읽었습니다. 무엇이 일어날까요?" 답은 "다: collision 모양에 물의 밀도를 채운 질량이 생긴다"입니다(0.785kg). 덧붙인 질문 "이런 실수를 어떻게 찾을까?"의 답은 `model.body_mass`(필요하면 `body_inertia`)를 URDF에 적은 숫자와 비교하는 것입니다. 화면은 visual만 그리니 눈으로는 찾을 수 없습니다.

### 자주 하는 실수 (25차시)

- `inertial`의 `origin`(무게중심)을 빠뜨림: 무게중심이 관절 축 위로 가서 팔이 너무 쉽게 돕니다(135.6도).
- 질량을 g로 적음: 1000배 무거운 팔이 거의 안 돕니다(0.3도). 모양은 같아서 화면으로는 못 찾습니다.
- 관성을 관절 축 기준으로 계산해 적음: URDF의 `inertia`는 무게중심 기준입니다. 축까지의 $md^2$는 시뮬레이터가 더합니다.
- `inertial`을 빠뜨림: MuJoCo가 collision 부피에 물의 밀도를 채워 오류 없이 돕니다.
- visual만 있는 링크: MuJoCo 기본 설정에서 사라집니다(`discardvisual`).
- 원기둥 방향: URDF 원기둥은 자기 z축으로 섭니다. x축으로 눕힌 막대는 `rpy`로 돌리고, 관성의 작은 칸도 `ixx`로 옮겨 적어야 합니다.
- 토크와 각도가 정비례할 거라고 기대함: 팔꿈치가 휘둘리면 어깨에서 본 관성이 바뀝니다.
- Windows에서 `read_text()`의 인코딩을 안 적음: cp949로 읽다가 멈출 수 있습니다.

### 맞는 위키백과 문서

Moment of inertia, List of moments of inertia, Parallel axis theorem, Rodrigues' rotation formula, Density.

---

## 26차시: xacro와 robot_state_publisher (슬라이드 49~66, 원고 6.5 · 6.6)

수업일: 2026-11-20(금) 오후.

### 이 차시가 푸는 문제

문제가 둘입니다. 첫째, URDF는 반복이 많습니다. 6자유도 팔이면 [관절 + 링크] 덩어리가 일곱 번 나오고, 막대 반지름 하나를 바꾸려면 visual과 collision의 열네 곳을 고치고 관성까지 다시 계산해야 합니다. 25차시는 파이썬(`arm_urdf.py`)으로 피했는데, ROS에는 같은 일을 URDF 파일 안에서 하는 표준 도구 xacro가 있습니다. 공개 로봇 패키지 대부분이 `.urdf.xacro`로 배포됩니다. 둘째, URDF에는 링크 길이와 관절 축만 있고 지금 관절 각도는 없습니다. "지금 손끝이 어디냐"는 질문에는 각도를 보내는 노드, 변환을 계산하는 노드, 그것을 모으는 tf2가 함께 답합니다.

### 6.5 xacro의 세 요소 (슬라이드 50)

xacro(XML macro)는 URDF를 짧게 쓰게 해 주는 ROS의 매크로 도구입니다. `.urdf.xacro` 파일에 변수와 매크로를 적고, `xacro` 명령으로 펼치면(expand) 보통 URDF가 됩니다.

| 요소 | 하는 일 | 쓰는 법 |
|---|---|---|
| `xacro:property` | 이름 붙인 값(상수) | `<xacro:property name="radius" value="0.02"/>` → `${radius}` |
| `xacro:macro` | 매개변수(params)를 받는 XML 덩어리(함수) | `<xacro:macro name="segment" params="i parent ...">` → `<xacro:segment i="1" .../>` |
| `xacro:arg` | 명령줄에서 바꾸는 값 | `<xacro:arg name="tool_length" default="0.05"/>` → `$(arg tool_length)`, 명령줄 `tool_length:=0.12` |
| `${...}` | 펼칠 때 계산되는 식 | `${-pi}`, `${m * radius**2 / 2}` |

xacro는 파이썬으로 만들어져 있어서 `${...}` 안에 `**`(거듭제곱)이나 `pi` 같은 파이썬 식을 그대로 씁니다. `${...}`는 property와 매개변수로 식을 계산하고, `$(arg 이름)`은 명령줄 인자 값을 글자 그대로 끼워 넣습니다. 둘을 섞어 쓰지 않도록 주의합니다.

### 6.5 `example_arm.urdf.xacro` (슬라이드 51~53)

55줄짜리 파일의 구조입니다.

- 맨 위: `tool_length` 인자(기본 0.05m), 반지름 `radius` 0.02, 선밀도 `density` 2.0(1m당 kg).
- `rod_link` 매크로(params `name length`): 25차시 `arm_urdf.py`의 `link` 함수와 같습니다. 매크로 안에서 `m = ${density * length}`를 만들고, 막대 가운데(`0 0 ${length / 2}`)에 visual, collision, inertial을 둡니다. 관성은 원기둥 공식을 식으로 적었습니다: `ixx = iyy = ${m * (3 * radius**2 + length**2) / 12}`, `izz = ${m * radius**2 / 2}`. 반지름을 바꾸면 모양과 관성이 함께 따라 바뀝니다.
- `segment` 매크로(params `i parent offset axis length`): 마디 하나 = 회전 관절 `joint${i}` + 그 뒤 링크 `link${i}`. 관절의 origin은 `0 0 ${offset}`, 축은 `${axis}`(예: `"0 1 0"`이 글자 그대로 들어감), 범위는 `${-pi}`~`${pi}`. 매크로 안에서 `rod_link` 매크로를 부릅니다.
- 맨 아래 일곱 줄: `base_link`(0.10)와 `segment` 여섯 번. 3장 `EXAMPLE_ARM` 목록과 한 줄씩 맞습니다. 마지막 링크 길이와 `tip_joint`의 z는 `$(arg tool_length)`라서 도구를 바꿔 끼울 때 명령줄에서 고칠 수 있습니다.

link2(길이 0.3m)의 값을 직접 계산하면 질량 $2.0 \times 0.3 = 0.6$kg, $I_{xx} = I_{yy} = 0.6 \times (3\times0.02^2 + 0.3^2)/12 = 0.00456$, $I_{zz} = 0.6 \times 0.02^2/2 = 0.00012$입니다(슬라이드 52와 같음).

### 6.5 펼쳐 보기 (슬라이드 54, `b10_xacro.sh`, `b11_xacro_same.py`)

`b10`은 펼친 결과의 줄 수, `joint3` 부분, check_urdf 결과, 그리고 `tool_length:=0.12`를 줬을 때의 `tip_joint`를 봅니다. 출력입니다(원고 출력. check_urdf를 뺀 xacro 부분은 학습자 PC의 PyPI xacro 2.1.1로 돌려도 한 글자도 같았습니다).

```text
  55 예제팔.urdf.xacro
 190 /tmp/arm6.urdf
 245 total
--- 펼쳐진 joint3 ---
  <joint name="joint3" type="revolute">
    <parent link="link2"/>
    <child link="link3"/>
    <origin rpy="0 0 0" xyz="0 0 0.3"/>
    <axis xyz="0 1 0"/>
    <limit effort="10" lower="-3.141592653589793" upper="3.141592653589793" velocity="2"/>
  </joint>
--- check_urdf ---
root Link: base_link has 1 child(ren)
    child(1):  link1
        child(1):  link2
            child(1):  link3
                child(1):  link4
                    child(1):  link5
                        child(1):  link6
                            child(1):  tip
--- 명령줄에서 tool_length:=0.12 ---
  <joint name="tip_joint" type="fixed">
    <parent link="link6"/>
    <child link="tip"/>
    <origin xyz="0 0 0.12"/>
  </joint>
```

볼 곳:

- 55줄이 190줄이 되었습니다. 25차시 파이썬판(86줄)보다 긴 것은 xacro가 요소마다 줄을 바꿔 적기 때문이고 내용은 같습니다. 속성도 이름순으로 다시 적어서 `origin`이 `rpy`, `xyz` 순서가 되었습니다.
- `${-pi}`가 `-3.141592653589793`으로 계산되어 들어갔고, `$(arg tool_length)`가 0.12로 바뀌었습니다.
- 펼친 파일 맨 위에는 `|` 글자로 테두리를 그린 주석 "This document was autogenerated by xacro from ... EDITING THIS FILE BY HAND IS NOT RECOMMENDED"가 붙습니다. 고칠 때는 늘 `.xacro`를 고치고 다시 펼칩니다. 이 주석의 `|` 글자는 아래 `tf_tools.py`에서 다시 문제가 됩니다.

`b11`은 xacro판과 파이썬판(`arm_urdf.py`)이 같은 팔인지 비교합니다. 직접 실행 출력입니다(PyPI xacro, 원고·슬라이드 54와 같음).

```text
링크 이름이 같은가? True
joint3: 위치 [0.0, 0.0, 0.3] == [0.0, 0.0, 0.3], 축 [0.0, 1.0, 0.0] == [0.0, 1.0, 0.0]
joint6: 위치 [0.0, 0.0, 0.05] == [0.0, 0.0, 0.05], 축 [0.0, 0.0, 1.0] == [0.0, 0.0, 1.0]
tip_joint: 위치 [0.0, 0.0, 0.05] == [0.0, 0.0, 0.05], 축 None == None
관성 값 최대 차이: 3.3e-09
손끝이 같은가? True
```

관성만 3.3e-09 다른 이유는 파이썬판이 숫자를 유효 숫자 여섯 자리(`:.6g`)로 줄여 적었기 때문입니다. 어느 칸인지 찾아보니 `link3`의 `iyy`였습니다: xacro는 0.002654166666666667, 파이썬판은 0.00265417이라 차이가 $3.33\times10^{-9}$입니다. 원고의 Q&A에 따르면 이 장의 세 요소에 `xacro:include`(남의 매크로 파일 불러오기)와 조건문 `xacro:if`만 더하면 공개된 xacro 파일 대부분을 읽을 수 있습니다.

### 6.6 robot_state_publisher와 tf2 (슬라이드 55)

URDF는 설계도일 뿐이고 지금 자세는 모릅니다. ROS 2에서는 노드 둘과 tf2가 함께 일합니다.

1. `joint_state_publisher`: 관절 각도를 `/joint_states` 토픽(`sensor_msgs/msg/JointState`: 관절 이름 목록과 각도 목록)으로 발행합니다. 실물 로봇에서는 7장에서 볼 서보 드라이버 노드가 이 자리를 차지하고, 연습할 때는 이 노드가 정해 둔 각도를 대신 보냅니다.
2. `robot_state_publisher`: URDF(`robot_description` 파라미터)와 `/joint_states`를 받아, 관절마다 "부모 링크에서 본 자식 링크의 포즈"를 계산합니다. 25차시의 `origin_transform @ joint_motion` 한 쌍입니다. 움직이는 관절의 변환은 `/tf`로 계속, 고정 관절의 변환은 `/tf_static`으로 한 번만 보냅니다. 받은 URDF 글은 `/robot_description` 토픽으로도 다시 내보내고, `joint_state_publisher`는 여기서 관절 이름을 읽습니다.
3. tf2: ROS의 좌표계 관리자입니다. 여러 노드가 보낸 "부모 기준 자식" 변환을 모아 TF tree(좌표계를 부모와 자식으로 이은 나무 꼴)를 만들고, "base_link에서 본 tip은?" 같은 질문에 그 나무를 따라 곱해서 답합니다. 2장 2.8절에서 손으로 하던 변환 사슬 곱하기를 대신해 주는 셈입니다. TF tree는 24차시 링크 tree와 같은 모양이고, 좌표계마다 부모가 하나입니다.

### 6.6 명령줄로 띄워 보기 (슬라이드 56~58, `b12_rsp.sh`)

`b12`는 두관절팔로 두 노드를 뒤에서(`&`) 띄우고 들여다봅니다.

- `ros2 run robot_state_publisher robot_state_publisher --ros-args -p robot_description:="$(cat two_link_arm.urdf)"`: 파일 내용을 파라미터로 넘깁니다. 출력은 버리고(`> /dev/null 2>&1`) 뒤에서 돌립니다.
- `ros2 run joint_state_publisher joint_state_publisher --ros-args -p zeros.shoulder:=0.5236 -p zeros.elbow:=0.7854`: `zeros.관절`은 처음 각도(rad)입니다. 0.5236 rad = 30도, 0.7854 rad = 45도.
- `sleep 3`(노드들이 뜨고 서로 찾을 시간), `ros2 node list`, `ros2 topic list`, `ros2 topic echo --once /joint_states --field name`(그리고 `position`), `timeout 3 ros2 run tf2_ros tf2_echo base_link tip`, `kill %1 %2`(뒤에서 띄운 두 작업 종료).

출력입니다(원고 출력, 약 9초. 2026-12-02 컨테이너 실행도 같고, 약 11초 걸렸습니다).

```text
--- 노드 ---
/joint_state_publisher
/robot_state_publisher
--- 토픽 ---
/joint_states
/parameter_events
/robot_description
/rosout
/tf
/tf_static
--- /joint_states 한 번 ---
['shoulder', 'elbow']
---
array('d', [0.5236, 0.7854])
---
--- tf2_echo base_link tip ---
- Translation: [0.424, 0.490, 0.050]
- Rotation: in Quaternion (xyzw) [0.000, 0.000, 0.609, 0.793]
- Rotation: in RPY (radian) [0.000, -0.000, 1.309]
- Rotation: in RPY (degree) [0.000, -0.000, 75.000]
- Matrix:
  0.259 -0.966  0.000  0.424
  0.966  0.259  0.000  0.490
  0.000  0.000  1.000  0.050
  0.000  0.000  0.000  1.000
```

읽는 법:

- `/joint_states`에는 `shoulder`, `elbow`만 있습니다. 고정 관절 `tip_joint`는 움직이지 않으니 각도가 없고, 그 변환은 `/tf_static`으로 갑니다.
- 이동 (0.424, 0.490, 0.050)은 25차시에 손으로 곱한 사슬 계산과 같습니다. 높이 0.05는 어깨가 받침 위 0.05m에 있어서 생겼습니다.
- 회전은 z축으로 75도(어깨 30 + 팔꿈치 45)입니다. 단위 축 $\mathbf u$ 둘레로 $\theta$만큼 도는 회전의 쿼터니언은 $(\mathbf u\sin\frac{\theta}{2}, \cos\frac{\theta}{2})$이므로 $(0, 0, \sin 37.5°, \cos 37.5°) = (0, 0, 0.609, 0.793)$입니다. 행렬의 $\cos 75° = 0.259$, $\sin 75° = 0.966$도 직접 계산과 같았습니다.
- `(xyzw)` 표시를 보세요. ROS의 쿼터니언은 x, y, z, w 순서입니다(2장 2.6절. MuJoCo는 w가 맨 앞).
- 위에서 보면(슬라이드 58) 좌표계의 x축 방향이 `base_link` 0도, `upper_arm` 30도, `forearm` 75도, `tip` 75도입니다. `tip`은 아래팔 끝에 같은 방향으로 붙어 있습니다.

### 6.6 파이썬에서 tf2에 묻기 (슬라이드 59, 60, `tf_tools.py`)

`tf_tools.py`는 6장 내내 쓰는 도구 셋입니다.

- `state_publisher(urdf_text)`: `robot_state_publisher`를 띄웠다가 `with` 블록이 끝나면 내리는 컨텍스트 관리자(1권 15장의 `@contextmanager`)입니다. URDF 글은 파라미터 파일(YAML. JSON도 YAML로 읽히므로 `json.dump`로 씀)로 넘기고 `--ros-args --params-file <파일>`로 띄웁니다.
- `ArmClient`(노드 이름 `arm_client`): `/joint_states` 발행자, tf2의 `Buffer`(받은 변환을 시각과 함께 쌓아 두는 곳, 기본 10초), `TransformListener`(`/tf`, `/tf_static`을 받아 버퍼에 넣는 일꾼)를 함께 들고 있습니다. `spin_thread=True`라서 받는 일은 따로 도는 스레드가 맡고, 우리 코드는 순서대로 짜도 됩니다. 만들 때 받는 쪽(`robot_state_publisher`)이 붙을 때까지 최대 10초 기다립니다.
- `send_joints(names, angles)`와 `lookup(target, source, stamp)`: 각도를 보내고, 그 시각의 변환을 묻습니다.

```python
def send_joints(self, names: list[str], angles, check_frames=("base_link", "tip")) -> Time:
    """Publish joint angles (rad) and return the stamp; resend until tf2 has that moment."""
    while True:
        now = self.get_clock().now()
        msg = JointState(name=list(names), position=[float(a) for a in angles])
        msg.header.stamp = now.to_msg()
        self.publisher.publish(msg)
        if self.buffer.can_transform(*check_frames, now, timeout=Duration(seconds=0.2)):
            return now

def lookup(self, target: str, source: str, stamp: Time | None = None) -> np.ndarray:
    """Ask tf2 for T_target_source as a 4x4 matrix."""
    msg = self.buffer.lookup_transform(target, source, stamp or Time(), timeout=Duration(seconds=5))
    return to_matrix(msg)
```

순서는 ① 노드를 띄우고 ② 각도를 보내고 ③ `robot_state_publisher`가 변환을 계산해 `/tf`로 보내고 ④ 듣는 스레드가 버퍼에 쌓으면 ⑤ `can_transform`이 참이 될 때까지 기다렸다가(아니면 ②로) ⑥ 묻습니다. 다시 보내는 이유: 노드들이 막 서로를 찾은 순간에는 첫 메시지가 상대에게 닿지 않을 수 있습니다. 확인한 그 시각을 돌려받아 그 시각으로 물으면 "바로 그 각도일 때의 변환"을 꺼냅니다. 버퍼에는 앞서 보낸 각도의 변환도 남아 있기 때문입니다.

파라미터 파일로 넘기는 이유(슬라이드 60의 "주의"): xacro가 펼친 URDF는 머리 주석에 `|` 같은 글자가 있어서, 명령줄 `-p`로 넘기면 `Couldn't parse parameter override rule` 오류와 함께 노드가 죽습니다(원고). 손으로 쓴 `two_link_arm.urdf`는 `b12`처럼 `-p`로도 넘어갑니다.

### 6.6 tf2 검산 (슬라이드 61, 62, `b13_tf_vs_fk.py`)

`b13`은 `example_arm.urdf.xacro`를 파이썬에서 `xacro` 명령으로 펼쳐 띄우고, 3장 3.3절 자세를 보내 손끝과 `link3` 원점을 묻고, 무작위 자세 20개에서 tf2와 3장 순기구학을 비교하고, 버퍼가 아는 TF tree를 손끝부터 부모를 따라 올라가며 찍습니다. 출력입니다(원고 출력, 약 6초).

```text
tf2가 알려 준 손끝: [0.478 0.276 0.248]
3장 순기구학 손끝 : [0.478 0.276 0.248]
link3 원점(tf2)   : [0.184 0.106 0.412]
자세 20개, tf2와 3장 순기구학의 최대 차이: 4.4e-16
base_link → link1 → link2 → link3 → link4 → link5 → link6 → tip(정적)
```

읽는 법:

- 손끝이 3장 (0.478, 0.276, 0.248)과 같고, `link3`의 원점은 3장 3.3절의 팔꿈치 관절 위치 (0.184, 0.106, 0.412)입니다. 우리 손으로 짠 순기구학, MuJoCo(3.9절), ROS의 tf2가 모두 같은 팔을 보고 있습니다.
- 4.4e-16은 반올림 오차입니다. 변환이 메시지의 쿼터니언을 거쳐 오가며 계산 순서가 달라집니다. ROS 없이 순기구학으로만 비교하면 정확히 0이고, 관절마다 회전을 쿼터니언으로 바꿨다가 되돌려 곱하면 7.8e-16이 나왔습니다(학습자 PC). 크기가 같은 자리입니다. 2026-12-02에 수업 컨테이너에서 돌린 `b13`은 5.6e-16을 찍었습니다(수업 판과 영문판 모두).
- 마지막 줄의 "(정적)"은 `link6 → tip`이 `/tf_static`으로 왔다는 표시입니다. 버퍼의 `all_frames_as_yaml()`은 좌표계마다 부모와 가장 최근 변환의 시각을 알려 주는데, 정적 변환은 시각 0으로 기록되고 어느 시각에 물어도 같은 값으로 쓰입니다.

### 6.6 launch 파일로 한 번에 (슬라이드 63, `arm_view.launch.py`, `b14_launch.sh`)

노드를 매번 따로 띄우는 대신 5장의 launch 파일로 묶습니다.

- `Command(["xacro ", path])`: launch할 때 xacro를 실행해 그 결과 글을 값으로 씁니다.
- `ParameterValue(..., value_type=str)`: 그 값을 "그냥 문자열"로 못 박습니다. 앞에서 본 파라미터 해석 실패를 피합니다. 공개 로봇 패키지의 launch 파일에서 거의 늘 보는 두 줄입니다.
- `DeclareLaunchArgument("rviz", default_value="true")`와 `IfCondition(LaunchConfiguration("rviz"))`: `rviz:=false`면 RViz를 띄우지 않습니다. 이 수업의 Docker에는 화면이 없어서 끕니다.
- `joint_state_publisher`의 `zeros.joint2 = 0.7854`(45도), `zeros.joint3 = 1.0472`(60도).

`b14`는 `ros2 launch ./arm_view.launch.py rviz:=false`로 띄우고 4초 뒤 노드 목록과 손끝을 봅니다. 출력입니다(원고, 슬라이드 63. 약 7초).

```text
/joint_state_publisher
/robot_state_publisher
- Translation: [0.599, 0.000, 0.309]
```

(0.599, 0, 0.309)를 손으로 풀어 봅니다. 허리(joint1)가 0도라서 팔은 x-z 평면에 있습니다. 어깨 축은 바닥에서 $0.1 + 0.1 = 0.2$m입니다. 어깨(y축)가 45도 돌면 위팔 방향은 $R_y(45°)(0,0,1)^\top = (\sin45°, 0, \cos45°)$이라 팔꿈치는 $(0, 0, 0.2) + 0.3(0.707, 0, 0.707) = (0.212, 0, 0.412)$입니다. 팔꿈치가 60도 더 돌면 그 뒤 방향은 $(\sin105°, 0, \cos105°) = (0.966, 0, -0.259)$이고, 손목 관절들이 0도라 나머지 팔은 곧게 $0.25 + 0.05 + 0.05 + 0.05 = 0.40$m입니다. 손끝은 $(0.212 + 0.40\times0.966,\ 0,\ 0.412 - 0.40\times0.259) = (0.599, 0, 0.309)$입니다. 3장 `forward_kinematics`에 (0, 45, 60, 0, 0, 0)도를 넣어도 같았습니다.

### 직접 실행 (슬라이드 64, `lab26.py`)

1. `b10_xacro.sh`를 돌리고 `tool_length:=0.12`를 줬을 때 `tip_joint`가 바뀌는 것을 본다.
2. `lab26.py` (1): `tool_length` 0.12로 펼친 팔의 손끝은 자세 (30, 45, 60, 0, 45, 0)도에서 어디일까. 펼친 줄 수는 변할까.
3. `lab26.py` (2): 두관절팔을 어깨 90도, 팔꿈치 -90도로 보내면 tf2의 손끝은 어디일까(힌트: 위팔은 어느 방향, 아래팔은 90 - 90 = 몇 도 방향).

`lab26.py`의 기대 출력입니다. 노트를 쓸 때는 파일을 돌리지 못해 PyPI xacro로 펼친 URDF에 URDF 순기구학을 써서 같은 숫자를 얻었습니다. 2026-12-02 컨테이너 실행도 기대 출력과 같습니다.

```text
(1) tool_length 0.05 → 손끝 [0.478 0.276 0.248], 줄 수 190
    tool_length 0.12 → 손끝 [0.508 0.293 0.187], 줄 수 190
(2) 어깨 90, 팔꿈치 -90 → 손끝 [0.3 0.4 0.05], forearm 원점 [0. 0.4 0.05]
```

- 줄 수는 그대로입니다. 인자는 숫자만 바꿉니다.
- 손끝은 도구 방향(손끝 z축)으로 0.07m 더 나갔습니다. 두 손끝의 차이 (0.030, 0.017, -0.061)의 길이가 0.070m입니다. 이 자세에서 도구는 앞아래를 향합니다.
- (2): 위팔이 +y 방향(90도)으로 0.4m라 팔꿈치(= `forearm` 원점)가 (0, 0.4, 0.05)이고, 아래팔은 $90 - 90 = 0$도, 곧 +x 방향으로 0.3m라 손끝이 (0.3, 0.4, 0.05)입니다.

### 확인 문제 (슬라이드 65)

"`ros2 run tf2_ros tf2_echo base_link tip`이 찍은 Translation은 무엇일까요?" 답은 "나: base_link에서 본 tip의 위치"입니다. 덧붙인 질문 "순서를 바꿔 `tf2_echo tip base_link`로 물으면?"의 답은 역변환, 곧 tip에서 본 base_link입니다. 어깨 30도, 팔꿈치 45도라면 이동 부분이 $-R^\top\mathbf p = (-0.583, 0.283, -0.05)$이고 회전은 z축 -75도입니다(직접 계산, 27차시의 역변환 식).

### 자주 하는 실수 (26차시)

- 펼친 URDF를 손으로 고침: 다음에 펼치면 사라집니다. 늘 `.xacro`를 고칩니다.
- `${...}`와 `$(arg ...)`를 헷갈림: property는 `${radius}`, 명령줄 인자는 `$(arg tool_length)`입니다.
- xacro 결과를 명령줄 `-p`로 넘김: 머리 주석 때문에 노드가 죽습니다. 파라미터 파일이나 launch의 `ParameterValue(..., value_type=str)`를 씁니다.
- `zeros.관절`에 도를 넣음: 값은 rad입니다(30도 = 0.5236).
- `/joint_states`에 고정 관절이 없다고 놀람: 고정 관절은 각도가 없고 `/tf_static`으로 갑니다.
- 변환이 버퍼에 들어오기 전에 물음: `can_transform`으로 확인하거나 `timeout`을 주고, 각도를 보낸 그 시각으로 묻습니다.
- `TransformListener`를 만들기만 하고 돌리지 않음: 노드가 spin하지 않으면 버퍼가 비어 있습니다. `tf_tools.py`는 `spin_thread=True`로 따로 돌립니다.

### 맞는 위키백과 문서

Macro (computer science), Quaternions and spatial rotation, Robot Operating System.

---

## 27차시: tf2 들여다보기, RViz와 MuJoCo (슬라이드 67~84, 원고 6.7 · 6.8)

수업일: 확인하지 못했습니다. 수업 진도 기록에 27차시 항목이 없습니다. 앞 차시는 2026-11-20(금) 오후(26차시), 뒤 차시는 2026-11-23(월) 오전(28차시)입니다.

### 이 차시가 푸는 문제

tf2를 쓰면 세 곳에서 실수가 잦습니다. 이름 순서(어느 쪽이 기준인가), 고정 부품(손목에 나사로 단 카메라)을 붙이는 법, 시간(언제의 변환인가)입니다. 이 차시는 셋을 실행으로 확인하고, 흔한 tf2 오류를 일부러 일으켜 봅니다. 그다음 화면 도구 RViz를 소개하고, 화면이 없는 환경에서 TF 좌표계와 MuJoCo로 URDF 팔을 그림으로 확인합니다.

### 6.7 T_A_B와 (target, source) (슬라이드 68)

2장부터 변환에 `T_base_tip`처럼 이름을 붙였습니다. "손끝 기준 값을 바닥 기준 값으로 바꾸는 변환", 다른 말로 "바닥에서 본 손끝의 포즈"입니다. tf2에서는 이것을 `lookup_transform("base_link", "tip", stamp)`으로 묻습니다. 이 함수의 첫째 매개변수 이름은 `target_frame`, 둘째는 `source_frame`이고, "source(손끝) 좌표계의 데이터를 target(바닥) 좌표계로 옮기는 변환"이라는 뜻입니다. 이 책의 이름과 순서가 같습니다. 같은 변환이 곳곳에서 다른 모양으로 나타납니다.

| 어디서 | "A에서 본 B"를 적는 법 |
|---|---|
| 이 책의 이름 | `T_A_B` |
| tf2 파이썬 | `buffer.lookup_transform("A", "B", stamp)` (target, source) |
| 변환 메시지 | `header.frame_id = "A"`, `child_frame_id = "B"` |
| 명령줄 | `ros2 run tf2_ros tf2_echo A B` |
| URDF 관절 | `<parent link="A"/>`, `<child link="B"/>` |
| static_transform_publisher | `--frame-id A --child-frame-id B` |

"앞이 기준, 뒤가 대상"으로 기억합니다. 순서를 바꾸면 역변환입니다. 주의할 곳: `tf2_echo`의 도움말은 첫째 인자를 source_frame, 둘째를 target_frame이라고 부릅니다. 이름이 파이썬과 거꾸로입니다. 도움말 설명을 끝까지 읽으면 위치는 같고 이름만 반대라서, 26차시의 `tf2_echo base_link tip`이 바닥에서 본 손끝을 찍었습니다(원고).

### 6.7 lookup_transform과 역변환, 점 옮기기 (슬라이드 69~71, `b15_names.py`)

`b15`는 두관절팔에 어깨 30도, 팔꿈치 45도를 보내고, `lookup_transform("base_link", "tip")`과 순서를 바꾼 `lookup_transform("tip", "base_link")`를 묻고, 손끝 좌표계의 점 하나(손끝 앞 0.1m)를 `buffer.transform`으로 바닥 좌표계로 옮깁니다. 출력입니다(원고 출력, 1.4초).

```text
lookup_transform('base_link', 'tip')
  header.frame_id = base_link / child_frame_id = tip
  이동 부분 = [0.424 0.49  0.05 ] ← 바닥에서 본 손끝 위치
순서를 바꾼 것은 역변환인가? True
tf2가 옮긴 점    : [0.45  0.586 0.05 ]
T_바닥_손끝 @ 점 : [0.45  0.586 0.05 ]
```

역변환 식을 유도합니다(슬라이드 71, 2장 `inverse_transform`과 같은 식). $T_{AB} = \begin{bmatrix} R & \mathbf p \\ \mathbf 0^\top & 1 \end{bmatrix}$의 역행렬을 $\begin{bmatrix} R' & \mathbf p' \\ \mathbf 0^\top & 1 \end{bmatrix}$로 놓고 곱이 단위 행렬이 되게 하면 $R'R = I$에서 $R' = R^\top$(회전 행렬의 역은 전치), $R'\mathbf p + \mathbf p' = \mathbf 0$에서 $\mathbf p' = -R^\top\mathbf p$입니다.

$$T_{BA} = T_{AB}^{-1} = \begin{bmatrix} R^\top & -R^\top\mathbf p \\ \mathbf 0^\top & 1 \end{bmatrix}$$

$-R^\top\mathbf p$는 "B에서 본 A의 원점"이고, 위치를 B의 축으로 다시 적은 것이라 단순한 부호 반전과 다릅니다. 두관절팔(30, 45)이면 $R = R_z(75°)$, $\mathbf p = (0.424, 0.490, 0.05)$라서 $-R^\top\mathbf p = (-0.583, 0.283, -0.05)$입니다(직접 계산). 27차시 버퍼 예제(1.5초)에서는 손끝이 (0.354, 0.354), x축이 45도라서 $-R_z(-45°)(0.354, 0.354, 0) = (-0.5, 0, 0)$, 곧 "손끝에서 뒤로 0.5m"입니다.

점 옮기기는 동차 좌표(끝에 1)로 곱하는 것과 같습니다: $\mathbf p_{\text{base}} = T_{\text{base,tip}}\,(0.1, 0, 0, 1)^\top$. 손끝 x축이 바닥에서 75도를 향하니 $(0.424 + 0.1\cos75°,\ 0.490 + 0.1\sin75°) = (0.450, 0.586)$입니다(직접 계산으로 확인). tf2의 `transform`에 넣는 점은 좌표계 이름과 시각이 붙은 `PointStamped`이고, `import tf2_geometry_msgs`를 해야 이 메시지 종류의 변환이 등록됩니다(파일에서 쓰지 않는 import라 `noqa: F401`이 붙어 있음).

### 6.7 정적 변환과 동적 변환 (슬라이드 72, 73, `b16_static_camera.py`)

TF tree의 가지는 두 종류입니다. 관절처럼 계속 바뀌는 동적 변환(dynamic transform)은 `/tf`로 바뀔 때마다 새 시각을 붙여 보내고, 나사로 고정한 부품처럼 바뀌지 않는 정적 변환(static transform)은 `/tf_static`으로 한 번만 보냅니다. 정적 변환은 URDF의 `fixed` 관절에서도 오고, URDF 밖에서 `static_transform_publisher`로 따로 보탤 수도 있습니다.

`b16`은 손목(`link6`)에서 x로 4cm, z(도구 방향)로 2cm 떨어진 곳에 카메라를 나사로 달고 손목 축 둘레로 90도 돌렸다고 합니다. URDF는 고치지 않고 `static_transform_publisher --x 0.04 --z 0.02 --yaw 1.5708 --frame-id link6 --child-frame-id camera` 하나만 보탭니다. 같은 설치를 행렬로 쓰면 $T_{\text{link6,camera}} = \operatorname{Trans}(0.04, 0, 0.02)\,R_z(90°)$입니다. 카메라가 렌즈 앞 0.25m에서 컵을 봤을 때(카메라 기준 (0.02, -0.01, 0.25)), 컵의 바닥 기준 위치를 두 자세에서 tf2와 행렬로 각각 구합니다.

$$\mathbf p_{\text{base}} = \underbrace{T_{\text{base,link6}}(q)}_{\text{동적 사슬}}\;\underbrace{T_{\text{link6,camera}}}_{\text{정적}}\;\mathbf p_{\text{camera}}$$

행렬 쪽의 $T_{\text{base,link6}}$은 3장 `forward_kinematics(q)[5]`(여섯째 좌표계)입니다. 출력입니다(원고 출력, 1.8초. 행렬 쪽 숫자는 학습자 PC에서 같았습니다).

```text
자세 [30, 45, 60, 0, 45, 0]
  tf2로 구한 바닥 기준 컵: [0.526 0.327 0.032]
  행렬로 구한 바닥 기준 컵: [0.526 0.327 0.032]
자세 [-20, 30, 70, 0, 60, 0]
  tf2로 구한 바닥 기준 컵: [ 0.484 -0.155  0.09 ]
  행렬로 구한 바닥 기준 컵: [ 0.484 -0.155  0.09 ]
```

정적 변환은 처음에 한 번 보냈을 뿐인데, 팔이 둘째 자세로 움직이자 카메라 좌표계도 따라 움직였습니다. tf2는 질문을 받을 때마다 그 시각의 변환들을 나무를 따라 곱하기 때문입니다. 2장 2.8절에서 `T_room_robot @ T_robot_camera`로 손수 하던 일을 tf2가 시간까지 맞춰 대신합니다. 둘째 자세의 컵 (0.484, -0.155, 0.09)은 6.8절 `b21`의 빨간 공 자리로 다시 쓰입니다.

### 6.7 시간을 기억하는 버퍼 (슬라이드 74~76, `b17_tf_time.py`)

tf2의 버퍼는 변환을 시각과 함께 쌓아 둡니다(기본 10초). 그래서 "0.3초 전 사진을 찍던 순간의 카메라 위치"도 물을 수 있습니다. 카메라 영상처럼 찍힌 시각이 중요한 데이터를 팔의 자세와 맞출 때 씁니다. `b17`은 노드 없이 버퍼만 만들어 시각을 정한 변환을 직접 넣습니다: 1초에 `base_link → link1` 0도, 2초에 90도, 그리고 정적 변환 `link1 → tip`(0.5m 앞). 출력입니다(원고 출력, 0.7초).

```text
1.00초의 손끝: (0.500, 0.000), 허리  0.0도
1.25초의 손끝: (0.462, 0.191), 허리 22.5도
1.50초의 손끝: (0.354, 0.354), 허리 45.0도
2.00초의 손끝: (0.000, 0.500), 허리 90.0도
Time()으로 물으면 가장 최근 것: 2 초
0.5초 → Lookup would require extrapolation into the past
2.5초 → Lookup would require extrapolation into the future
```

두 기록 사이는 보간(interpolation)합니다. 시간 비율을

$$s = \frac{t - t_1}{t_2 - t_1},\qquad 0 \le s \le 1$$

로 놓으면, 이동은 직선으로 $\mathbf p(s) = (1-s)\mathbf p_1 + s\,\mathbf p_2$, 회전은 구면 선형 보간(slerp)으로 잇습니다. 쿼터니언 $q_1, q_2$ 사이의 slerp는

$$q(s) = \frac{\sin\big((1-s)\Omega\big)}{\sin\Omega}\,q_1 + \frac{\sin(s\Omega)}{\sin\Omega}\,q_2,\qquad \cos\Omega = q_1\cdot q_2$$

이고, 같은 축 둘레의 두 회전이면 각도가 시간에 정비례합니다: $\theta(s) = 0° + s\times 90°$. 손끝은 그 회전으로 0.5m를 돌린 곳이라 원 위를 같은 간격으로 갑니다(슬라이드 76, SciPy `Slerp`로 확인).

| 물은 시각 | 1.25초 | 1.50초 | 1.75초 | 2.50초 |
|---|---|---|---|---|
| $s$ | 0.25 | 0.50 | 0.75 | 1.50(범위 밖) |
| 각도 | 22.5도 | 45.0도 | 67.5도 | 없음 |
| 손끝 $0.5(\cos, \sin)$ | (0.462, 0.191) | (0.354, 0.354) | (0.191, 0.462) | 미래 외삽 오류 |

손끝 위치를 직선으로 이었다면 1.5초의 손끝은 (0.25, 0.25)로 원 안쪽(반지름 0.354)에 왔을 것입니다. tf2는 변환(회전)을 잇고 정적 변환이 그 위에 실려 가므로 원을 따라갑니다(슬라이드 75).

- `Time()`(0초)으로 물으면 "가장 최근 것"이라는 뜻이라 2초의 변환이 왔습니다.
- 기록 밖은 답하지 않습니다(외삽, extrapolation). 0.5초는 기록보다 이르고(과거), 2.5초는 늦습니다(미래). 실제로는 "방금 찍은 사진의 시각"으로 물었는데 관절 상태가 아직 도착하지 않았을 때 미래 외삽 오류가 납니다. 그래서 `timeout`을 주고 잠깐 기다리거나, 26차시 `관절_보내기`처럼 데이터가 들어온 것을 확인한 뒤 묻습니다.

### 6.7 tf2 흔한 실수 (슬라이드 77, `b18_tf_mistakes.py`)

`b18`은 실수 둘을 일부러 일으킵니다. 실수 1: 펼친 `example_arm`은 뿌리 `base_link`에도 `inertial`이 있습니다. 이것을 `robot_state_publisher`로 2초 띄우고 경고를 읽습니다. 실수 2: 두관절팔에 `shoulder`만 보내고(`elbow`를 빠뜨림) `tip`을 묻습니다. 출력입니다(원고 출력, 4.5초).

```text
실수 1: The root link base_link has an inertia specified in the URDF, but KDL does not support a root link with an inertia
실수 2: upper_arm까지는 됨 → True
        tip은 → ConnectivityException
        they are not part of the same tree
```

- 실수 1: `robot_state_publisher`가 안에서 쓰는 기구학 라이브러리 KDL(Kinematics and Dynamics Library)이 "관성을 가진 뿌리 링크는 지원하지 않는다"고 경고합니다. TF 계산에는 지장이 없고 뿌리의 질량만 무시됩니다. 질량 없는 빈 링크(흔히 `world`)를 뿌리로 하나 더 두고 `base_link`를 고정 관절로 붙이면 사라집니다.
- 실수 2: `robot_state_publisher`는 각도를 모르는 관절의 변환을 지어내지 않습니다. 그래서 나무가 `upper_arm`까지만 이어지고, `tip`은 `/tf_static`으로 `forearm`에만 붙은 떨어진 섬이 됩니다. tf2는 "같은 나무가 아니다"(`ConnectivityException`)라고 답합니다. 관절 이름 하나만 틀려도 생깁니다. 25차시 `urdf_forward_kinematics`가 빠진 관절을 조용히 0도로 계산한 것과 대조됩니다.
- tf2의 조회 오류는 종류가 여럿(`LookupException`, `ConnectivityException`, `ExtrapolationException` 등)이라 공통 부모 `TransformException`으로 받는 것이 편합니다.

| 실수 | 증상 | 확인법 |
|---|---|---|
| `lookup_transform` 인자 순서를 바꿈 | 역변환이 나옴. 위치가 그럴듯하게 틀림 | "앞이 기준, 뒤가 대상", `T_A_B` = `("A", "B")` |
| `/joint_states`에 관절이 빠짐, 이름 오타 | 그 아래 좌표계가 없음, `ConnectivityException` | `ros2 topic echo /joint_states`, 나무 출력 |
| 데이터보다 늦은 시각으로 물음 | `ExtrapolationException` | `timeout`을 주고 묻기, 시각 확인 |
| 뿌리 링크에 `inertial` | KDL 경고, 뿌리 질량 무시 | 빈 뿌리 링크(`world`) 하나 더 |
| URDF를 명령줄 `-p`로 넘김 | xacro 결과에서 노드가 죽음 | 파라미터 파일, launch의 `ParameterValue` |

### 직접 실행 (슬라이드 82, `lab27.py`)

1. `lab27.py`로 1.75초의 손끝을 묻는다. 그림의 1.75초 점과 같은가. 허리는 몇 도인가.
2. 같은 파일에서 1.5초에 순서를 바꿔 `lookup_transform("tip", "base_link")`로 물으면 이동 부분은 무엇일까. 왜 그런지 말해 본다.
3. `b16`을 복사해 카메라 설치의 `--x 0.04`를 다른 값으로 바꾸고, tf2와 행렬 답이 여전히 같은지 확인한다(힌트: 행렬 쪽 `T_wrist_camera`의 0.04도 함께 바꿔야 한다).

`lab27.py`의 기대 출력입니다. 노트를 쓸 때는 파일을 돌리지 못해 SciPy `Slerp`로 같은 보간을 해서 같은 숫자를 얻었습니다. 2026-12-02 컨테이너 실행도 기대 출력과 같습니다.

```text
1.75초의 손끝: (0.191, 0.462), 허리 67.5도
1.50초 lookup_transform('tip', 'base_link') 이동: (-0.500, 0.000, 0.000)
```

2번의 이유: 1.5초에 손끝은 (0.354, 0.354)에 있고 x축이 45도를 향합니다. 바닥 원점은 손끝에서 보면 자기 x축 방향으로 0.5m 뒤에 있습니다. 식으로는 $-R^\top\mathbf p = -R_z(-45°)(0.354, 0.354, 0)^\top = (-0.5, 0, 0)$입니다. 3번은 두 곳 중 한 곳만 바꾸면 답이 달라집니다. 같은 설치를 두 곳에 적었기 때문입니다.

### 6.8 RViz (슬라이드 78)

RViz(rviz2)는 URDF 모양, TF 좌표계, 카메라 영상, 레이저 점, 계획한 경로를 한 화면에 겹쳐 보는 ROS 표준 도구입니다. 창을 띄우는 프로그램이라 화면이 있는 리눅스(또는 화면을 연결한 컨테이너)에서만 뜹니다. 이 수업의 Docker에는 화면이 없어 명령과 설정만 소개했습니다.

```bash
ros2 launch ./arm_view.launch.py                   # without rviz:=false, RViz opens too
sudo apt install ros-lyrical-joint-state-publisher-gui
ros2 run joint_state_publisher_gui joint_state_publisher_gui    # joint sliders
ros2 run rviz2 rviz2 -d arm_view.rviz              # open a saved display config
ros2 run tf2_tools view_frames                     # TF tree as a PDF (needs graphviz)
```

RViz에서 할 일: ① 왼쪽 위 Fixed Frame을 `base_link`로(모든 것을 이 좌표계 기준으로 그림), ② Add → RobotModel(Description Topic `/robot_description`), ③ Add → TF(좌표축), ④ File → Save Config(다음부터 `-d`로 바로 열기). RobotModel이 그리는 것은 URDF의 visual입니다(25차시). 슬라이더를 움직이면 `joint_state_publisher_gui`가 `/joint_states`를 보내고 팔이 따라 움직입니다.

### 6.8 tf로 받은 좌표계를 그림으로 (슬라이드 79, `b19_frames_save.py`, `b20_tf_plot_host.py`)

화면이 없어도 tf2에 모든 좌표계를 물어 파일로 저장하고 Windows에서 그리면 RViz의 TF 화면을 흉내 낼 수 있습니다.

1. 컨테이너: `b19`가 예제 팔을 (30, 45, 60, 0, 45, 0)도로 보내고 좌표계 8개(`base_link`, `link1`~`link6`, `tip`)의 $T_{\text{base},\text{좌표계}}$를 물어 `arm6_tf.npy`(모양 (8, 4, 4))로 저장합니다. 작업 폴더가 `/out`이라 Windows의 `out` 폴더에 생깁니다.
2. Windows: `out` 폴더에서 `revised/b20_tf_plot_host.py`가 왼쪽에 TF tree(부모 → 자식 화살표, `joint1~6 (revolute → /tf)`, `tip_joint (fixed → /tf_static)`), 오른쪽에 좌표계마다 원점과 축(x 빨강, y 초록, z 파랑, 길이 0.06m)을 3차원으로 그려 `tf_tree.png`로 저장합니다.

`b19`의 출력입니다(원고 출력).

```text
좌표계: ['base_link', 'link1', 'link2', 'link3', 'link4', 'link5', 'link6', 'tip']
저장: arm6_tf.npy (8, 4, 4)
```

학습자 PC에서는 `b19` 대신 URDF 순기구학으로 같은 `arm6_tf.npy`를 만들고(26차시 검산대로 tf2와 같은 값) `개정/b20`을 돌려 그림을 만들었습니다. 좌표계 원점은 이렇습니다.

| 좌표계 | base_link | link1 | link2 | link3 | link4 | link5 | link6 | tip |
|---|---|---|---|---|---|---|---|---|
| 원점 (m) | (0, 0, 0) | (0, 0, 0.1) | (0, 0, 0.2) | (0.184, 0.106, 0.412) | (0.393, 0.227, 0.347) | (0.435, 0.251, 0.334) | (0.456, 0.263, 0.291) | (0.478, 0.276, 0.248) |

그림에서 볼 곳: 좌표계마다 파란 z축 방향으로 링크가 뻗습니다. 이 팔의 링크를 모두 자기 z 방향으로 만들었기 때문입니다. 손끝 근처에 좌표계가 촘촘한 것은 손목 관절 셋이 5cm 간격이라서입니다. 원본 `b20`(글꼴 `AppleGothic`)을 학습자 PC에서 돌리면 "Glyph ... missing from font(s) DejaVu Sans" 경고가 나고 한글이 □로 나옵니다. 그래서 수업에서는 `개정/` 판을 썼습니다.

### 6.8 MuJoCo로 그리기 (슬라이드 80, 81, `b21_mujoco_render_host.py`)

URDF에는 바닥도 조명도 없습니다. 로봇만 적는 파일이니까요. `mujoco.MjSpec`(고칠 수 있는 모델 설계도)으로 읽으면 덧붙인 뒤 컴파일할 수 있습니다.

| 코드 | 하는 일 |
|---|---|
| `mujoco.MjSpec.from_string(URDF())` | `arm_urdf.py`의 URDF를 고칠 수 있는 spec으로 읽기 |
| `spec.worldbody.add_light(...)`, `add_geom(type=mjGEOM_PLANE, ...)` | URDF에 없는 조명과 바닥 |
| `for geom in spec.geoms: ...` | 원기둥만 주황으로 칠하기 |
| `spec.body("link6").add_site(name="tip", pos=[0, 0, 0.05], ...)` | 손끝 위치를 읽을 site |
| `spec.worldbody.add_geom(type=mjGEOM_SPHERE, pos=[0.484, -0.155, 0.09], ...)` | 6.7절 손목 카메라가 본 컵 자리의 빨간 공 |
| `spec.compile()` | 다 붙인 뒤 모델로 |
| `data.qpos[:] = np.deg2rad(q_deg)`, `mujoco.mj_forward(model, data)` | 관절 각도를 넣고 위치만 계산(시간은 안 흐름) |
| `mujoco.Renderer(model, 400, 400)`, `update_scene`, `render` | 400×400 사진 |

직접 실행 출력입니다(Windows uv 0.2초, 원고·슬라이드 81과 같음. 기본 GLFW 렌더러로 `arm6_urdf_mujoco.png`가 만들어졌습니다).

```text
[30, 45, 60, 0, 45, 0] → 손끝 [0.478 0.276 0.248]
[-20, 30, 70, 0, 60, 0] → 손끝 [ 0.451 -0.164  0.314]
저장: arm6_urdf_mujoco.png
```

왼쪽 자세의 손끝은 3장과 같은 (0.478, 0.276, 0.248)입니다. 오른쪽 자세에서는 손끝이 아래를 향한 채 빨간 공(컵)을 내려다봅니다. 원고가 적은 함정 하나: 처음에 컵 공을 "부딪히지 않는 모양"(`contype=0, conaffinity=0`)으로 만들었더니 그림에서 사라졌습니다. URDF에서 시작한 모델은 `discardvisual`이 켜져 있어서, 부딪히지 않는 모양을 "보이기만 하는 모양"으로 여겨 버리기 때문입니다.

### 확인 문제 (슬라이드 83)

"`/joint_states`에 elbow를 빠뜨리고 base_link에서 본 tip을 물었습니다. tf2의 반응은?" 답은 "다: ConnectivityException, 같은 tree가 아니다"입니다(`b18` 실수 2). 0도로 보거나 옛 값을 쓰지 않습니다. 덧붙인 질문 "실물 로봇에서 이 오류가 나면 무엇을 의심할까?"에는 드라이버 노드가 그 관절을 발행하지 않는지, URDF와 드라이버 설정의 관절 이름이 다른지(오타), 서보 통신이 끊겨 드라이버가 멈췄는지를 봅니다. `ros2 topic echo /joint_states`와 `view_frames`로 확인합니다.

### 자주 하는 실수 (27차시)

- `lookup_transform`의 순서를 바꿈: 역변환이 와서 그럴듯하지만 틀린 위치가 나옵니다.
- `tf2_echo` 도움말의 source/target 이름을 파이썬 순서로 오해함: 위치는 같습니다. "앞이 기준, 뒤가 대상".
- `import tf2_geometry_msgs`를 빼먹음: `PointStamped`의 변환이 등록되지 않아 `buffer.transform`이 동작하지 않습니다.
- 같은 정적 설치를 두 곳(명령과 행렬)에 적어 놓고 한 곳만 고침(`lab27` 3번).
- 최신 데이터보다 늦은 시각으로 물음: `ExtrapolationException`. `Time()`은 "가장 최근 것"입니다.
- 뿌리 링크에 `inertial`: KDL 경고. 빈 뿌리 링크를 하나 더 둡니다.
- `/joint_states`의 관절 누락: `ConnectivityException`.
- URDF에서 시작한 MuJoCo 모델에 `contype=0, conaffinity=0` 모양을 더함: 그림에서 사라집니다.
- Windows에서 원본 `b20`, `b23`을 돌림: 한글이 □. `개정/` 판을 씁니다.

### 맞는 위키백과 문서

Slerp, Interpolation, Extrapolation, Transformation matrix(동차 좌표와 역변환).

---

## 28차시: SO-101과 myCobot, 손끝 궤적 실습 (슬라이드 85~104, 보강 1~44, 원고 6.9 · 6.10)

수업일: 2026-11-23(월) 오전. 2026-11-22에 늘린 28차시 보강 교안으로 다뤘고, 같은 날 오전에 7장(하드웨어)으로 넘어갔습니다.

### 이 차시가 푸는 문제

이 과정에서 만날 실물 팔 둘을 이 장의 눈으로 읽습니다. 참고 오픈 소스 팔 SO-101과 실습실 팔 myCobot 280입니다. 보강 교안은 먼저 두 팔의 사양표를 읽고 숫자를 직접 계산합니다. 그다음 SO-101의 URDF 구조를 읽고, 제조사가 URDF 대신 DH 표를 주는 myCobot은 DH 표로 URDF 뼈대를 만들어 검산합니다. 마지막 실습은 작은 3관절 팔 하나를 처음부터 만드는 것입니다: xacro → 역기구학 → `/joint_states` → tf → 파일 → 그림. 그리고 손끝이 닿는 범위와 관절 한계를 따져 봅니다.

### 사양표 읽기 (보강 2~5)

사양표의 앞쪽 숫자는 얼마나 멀리, 얼마나 무겁게, 얼마나 똑같이 움직이는지를 말합니다.

| 사양 | 뜻 | myCobot 280 M5 |
|---|---|---|
| 자유도(DOF) | 따로 움직이는 관절의 수 | 6. 손끝 위치 3 + 방향 3을 모두 정할 수 있음 |
| 작업 반경 | 받침 중심에서 손끝이 닿는 가장 먼 수평 거리 | 280 mm |
| 가반하중(payload) | 손끝에 달고 움직일 수 있는 가장 큰 무게(집게 무게도 여기서 빠짐) | 250 g |
| 반복 정밀도(repeatability) | 같은 명령을 되풀이할 때 도착점이 흩어지는 범위 | ±0.5 mm |
| 관절 범위 | 관절 하나가 도는 각도. URDF `limit`에 들어가는 값 | J1 -168~+168° 등 |
| 관절 최대 속도 | 1초에 도는 가장 큰 각도 | 160°/s(2023 이전 판 사양) |
| 무게 | 팔 자체의 무게 | 800 g |

세 숫자 모두 조건이 붙은 값입니다(보강 4).

- 작업 반경은 닿는 거리일 뿐입니다. 가장자리에서는 팔을 쭉 펴야 해서 힘도 약하고 손끝 방향도 못 바꿉니다.
- 가반하중은 가장 불리한 자세 기준입니다. 같은 무게도 멀리 들수록 관절 토크 $\tau = mgr$가 커지므로, 가장 멀리 뻗은 자세로 정합니다. 250 g을 280 mm에서 들면 $0.25 \times 9.81 \times 0.28 = 0.69$ N·m입니다(물건만의 토크, 팔 무게 제외).
- 반복 정밀도는 "매번 같은 곳에 가는가"만 말합니다. 정확도(accuracy, 명령한 좌표와 실제 도착점의 차이)는 0점과 링크 길이 오차 때문에 더 나쁩니다. 0점은 7장의 보정(calibration)으로 맞춥니다. 링크 길이까지 재서 찾는 방법은 3장 끝의 「더 알아보기」에 있습니다. 기어 이 사이의 헐거움(백래시, backlash)도 정밀도를 깎습니다.

뒤쪽 숫자는 무엇으로 돌리고, 어떻게 재고, 어떻게 명령하는지를 말합니다(보강 5). myCobot은 DC 12 V, 5 A 어댑터를 쓰니 $P = VI = 60$ W까지 쓸 수 있습니다. 관절마다 서보(모터 + 기어 + 센서 + 회로)가 명령 각도로 스스로 돌아가 버티고, 12비트 자기 엔코더가 한 바퀴를 $2^{12} = 4096$칸($0.088°$)으로 잽니다. USB Type-C와 TTL 버스로 통신하고, 수명 500시간은 하루 4시간 쓰면 125일입니다.

### myCobot 280 M5 (보강 6~8)

- 책상 위 6축 팔: 무게 800 g, 가반 250 g, 작업 반경 280 mm, 반복 정밀도 ±0.5 mm, 금속 껍데기와 강철 기어, 12비트 자기 엔코더, DC 12 V 5 A, M5Stack Basic과 Atom(ESP32 둘), 500시간, -5~45 ℃.
- 작업 반경 280 mm는 아래 DH 계산과 맞습니다. 어깨만 -90도로 두면 플랜지(flange, 6번 관절 끝의 부착면)가 앞으로 281.45 mm 나갑니다(`b24` 출력).
- 관절 범위는 자료마다 다릅니다(보강 7). 최신 문서(Atom 펌웨어 7.3 이상)는 J1 ±168, J2 ±140, J3 ±150, J4 ±150, J5 -155~+160, J6 ±180도이고, `mycobot_ros2`의 URDF도 같습니다. pymycobot API 문서는 J2 ±135, J4 ±145이고, 2023 판 사양 페이지는 J1~J5 ±165, J6 ±179입니다. 펌웨어가 바뀌며 안전 한계를 다시 정했고 문서마다 고친 때가 다르기 때문입니다. 그래서 팔에게 직접 묻습니다(`mc.get_joint_min_angle(2)`, `mc.get_joint_max_angle(2)`). URDF의 `limit`은 정보일 뿐이고 실제로 막는 것은 펌웨어입니다. `mycobot_urdf.py`는 pymycobot 4.0.7의 값을 썼습니다.
- 구성(보강 8): PC(파이썬 pymycobot, ROS 1·2, myBlockly) → USB 직렬 → 받침의 Basic(Transponder 펌웨어, PC 명령을 그대로 전달) → 내부 직렬 → 손끝 쪽 Atom(AtomMain 펌웨어, 서보를 직접 움직임) → 서보 버스 J1~J6(엔코더로 각도를 되읽음). 기능은 자유 이동(토크를 풀고 손으로 움직임), 드래그 티칭(손으로 움직인 길을 저장해 재생), 관절 운동(각도로 명령), 직교 좌표 운동(손끝 x, y, z, 방향으로 명령, 역기구학은 팔이 계산), 무선 제어입니다.

### SO-101과 STS3215 서보 (보강 9~13)

SO-101은 3D 프린터로 뽑은 몸(PLA+, 채움 15%)에 Feetech STS3215 서보 6개를 단 오픈 소스 팔입니다. 관절 5개 + 집게(gripper) 1개이고, 서보끼리 3핀 선으로 줄줄이 이어(데이지 체인) 버스 보드를 거쳐 USB로 연결합니다. 서보마다 ID가 있고 통신 속도는 1 Mbps입니다. 7.4 V 판 서보는 5 V 어댑터, 12 V 판은 12 V 어댑터를 쓰고, 판을 섞으면 안 됩니다. 보강 9의 길이(어깨 축 → 손끝 40.7 cm)와 무게(약 0.63 kg)는 강사가 `so101_old_calib.xml`로 계산한 값입니다(`so101_계산.py`). 학습자 PC에서 같은 파일을 받아 다시 계산하니 링크 질량의 합이 0.632 kg, 0도 자세에서 어깨(`shoulder_lift`) 축에서 집게 끝 site까지 수평 거리가 0.407 m(3차원 거리 0.408 m)였습니다.

STS3215 사양(보강 10)입니다.

| 항목 | 7.4 V 판(C001) | 12 V 판 | 뜻 |
|---|---|---|---|
| 동작 전압 | 4~7.4 V | 6~12.6 V | 판을 섞으면 안 됨 |
| 정지 토크(stall torque) | 19.5 kg·cm @7.4 V | 30 kg·cm @12 V | 멈춘 채 낼 수 있는 최대 힘. 오래 못 버팀 |
| 정격 토크 | 6.5 kg·cm @6 V | | 오래 낼 수 있는 힘 |
| 무부하 속도 | 0.192 s/60° (52 RPM) | 0.222 s/60° (45 RPM) | 짐 없이 돌 때 가장 빠른 속도 |
| 정지 전류 | 2.5 A | 2.7 A | 6개가 함께 버티면 2.5 × 6 = 15 A |
| 위치 센서 | 12비트 자기 엔코더, 360°/4096 | 같음 | 닳지 않고 한 바퀴 전체를 잼 |
| 기어 | 1:345 금속 | 같음 | 모터 345바퀴 = 출력축 1바퀴 |
| 통신 | TTL 반이중 직렬, ID 0~253, 기본 1 Mbps | 같음 | 위치·속도·부하·전압·온도를 읽음 |

사양표 숫자를 N·m, °/s, mm로 바꾸면 팔 끝에서 무슨 일이 생기는지 보입니다(보강 11, 직접 계산으로 확인).

1. 토크 단위: kg·cm는 축에서 1 cm 떨어진 곳에 1 kg을 매단 만큼의 토크입니다. $1\ \text{kg·cm} = 9.81\ \text{N} \times 0.01\ \text{m} = 0.0981$ N·m. 정지 토크 $19.5 \times 0.0981 = 1.91$ N·m, 정격 토크 $6.5 \times 0.0981 = 0.64$ N·m.
2. 엔코더 한 칸이 손끝에서 만드는 거리(호의 길이 $s = r\theta$): $\Delta\theta = 360°/4096 = 0.088° = 0.00153$ rad, $s = 0.407 \times 0.00153 = 0.62$ mm.
3. 손끝 속도(선속도 $v = r\omega$): $\omega = 60°/0.192\ \text{s} = 312.5°/\text{s} = 5.45$ rad/s $= 52$ RPM, $v = 0.407 \times 5.45 = 2.2$ m/s(짐 없을 때의 이론값).
4. 기어비: 관절 52 RPM이면 모터는 $52 \times 345 = 17{,}940$ RPM. 토크는 반대로 약 345배(기어 마찰로 조금 줄어듦). 빨리 도는 작은 모터가 느리지만 힘센 관절이 됩니다.

같은 서보라도 팔이 길수록 엔코더 한 칸의 손끝 오차가 크고 손끝이 빠릅니다. 팔 전체를 드는 어깨 서보가 가장 불리합니다.

팔이 제 무게로 버티는 토크(보강 12): SO-101을 수평으로 쭉 편 자세(옛 보정 파일의 0도)에서 어깨 축에 걸리는 중력 토크는

$$\tau = \sum_i m_i\,g\,r_i \qquad (r_i = \text{어깨 축에서 무게중심까지의 수평 거리})$$

입니다. 받은 MJCF로 다시 계산한 값입니다(슬라이드 값과 같음. MuJoCo의 중력 일반화 힘 `qfrc_bias`도 0.855 N·m).

| 링크 | upper_arm | lower_arm | wrist | gripper | 집게 턱 | 합 |
|---|---|---|---|---|---|---|
| 질량 (kg) | 0.103 | 0.104 | 0.079 | 0.087 | 0.012 | |
| 수평 거리 (m) | 0.090 | 0.211 | 0.286 | 0.334 | 0.362 | |
| $mgr$ (N·m) | 0.091 | 0.215 | 0.222 | 0.285 | 0.043 | 0.855 |

정격 토크 0.64 N·m보다 큽니다. 쭉 편 팔은 정지 토크로만 버티고, 정지 토크는 오래 낼 수 없습니다. 정지 토크 1.91 N·m에서 남는 힘으로 손끝(0.407 m)에 더 들 수 있는 질량은 $(1.913 - 0.855)/(9.81 \times 0.407) = 0.265$ kg입니다(슬라이드 0.27 kg). 12 V 판(2.94 N·m)이면 0.52 kg입니다. 그래서 SO-101에는 공식 가반하중이 없고, 팔을 굽혀 몸 가까이 들거나 12 V 판 서보를 씁니다. 강사의 `so101_토크.py`(28보강 폴더)를 받은 MJCF로 돌리면 같은 표(0.8549 N·m = 8.71 kg·cm, 손끝까지 수평 0.4067 m)와 함께, 더 들 수 있는 무게를 정지 토크 7.4 V 265 g, 정지 토크 6 V(16.5 kg·cm) 191 g, 정격 토크 -54 g(제 무게도 못 버팀)으로 찍습니다. 같은 자세에서 팔꿈치(`elbow_flex`)는 0.453 N·m, 손목(`wrist_flex`)은 0.117 N·m를 버팁니다. 어깨가 가장 불리하다는 앞의 말이 숫자로 보입니다.

리더 팔과 팔로워 팔(보강 13): 사람이 리더(손잡이와 방아쇠)를 손으로 움직이면 팔로워(집게)가 같은 각도로 따라 하고, 그 기록이 학습 데이터가 됩니다. 팔로워는 모든 서보가 1:345이고, 리더는 손으로 돌리기 쉽게 기어비를 낮췄습니다(1번 1:191, 2번 1:345, 3번 1:191, 4·5번 1:147, 6번 방아쇠 1:147). 팔 무게를 받는 어깨(2번)만 1:345입니다. LeRobot 명령은 `lerobot-calibrate`(0도 맞추기), `lerobot-teleoperate`(리더 → 팔로워), `lerobot-record`(카메라 2대, 30 fps), `lerobot-train`(ACT 정책 학습), `lerobot-rollout`(팔로워 혼자 실행) 순서입니다.

세 팔의 비교(보강 14): 가반은 myCobot 250 g, SO-101 공식 없음(계산 약 0.27 kg), 공장 협동 로봇 UR5e 5 kg으로 20배, 반복 정밀도는 ±0.5 mm 대 ±0.03 mm로 약 17배($0.5/0.03 = 16.7$) 차이입니다. UR5e는 백래시가 거의 없는 파동 기어(strain wave gear), 단단한 금속 몸, 손목 힘·토크 센서와 안전 기능 17개 덕분에 정밀하지만 무겁고(20.6 kg) 비쌉니다. 보강 15~17은 비슷한 팔과 쓰임새(교육용 탁상 팔, 오픈 소스 학습용 팔, 연구용 팔, 협동 로봇, 산업용 로봇), 2023년부터 싼 팔로 시연을 많이 모아 학습하는 흐름(ALOHA, BridgeData V2, DROID, SmolVLA, LeRobot 해커톤)을 소개합니다. 공통점은 모두 링크와 회전 관절의 tree라서 이 장의 URDF, DH, tf2가 그대로 쓰인다는 것입니다.

### 6.9 SO-101 URDF 둘러보기 (슬라이드 86, 87, 보강 18, 19, 원고 6.9)

SO-101의 설계 파일은 GitHub `TheRobotStudio/SO-ARM100` 저장소의 `Simulation/SO101` 폴더에 Apache-2.0으로 공개되어 있습니다(URDF `so101_new_calib.urdf` 등, MuJoCo용 MJCF, `assets/`의 STL 메시). 교재 저장소에는 남의 파일을 복사해 두지 않았고, 수업은 표로 구조만 읽었습니다. 이 노트를 쓰며 2026-11-26에 그 URDF를 받아 표를 확인했습니다.

| 관절 | 종류 | 부모 → 자식 | 범위(도) |
|---|---|---|---|
| `shoulder_pan` | revolute | `base_link` → `shoulder_link` | -110 ~ 110 |
| `shoulder_lift` | revolute | `shoulder_link` → `upper_arm_link` | -100 ~ 100 |
| `elbow_flex` | revolute | `upper_arm_link` → `lower_arm_link` | -96.8 ~ 96.8 |
| `wrist_flex` | revolute | `lower_arm_link` → `wrist_link` | -95 ~ 95 |
| `wrist_roll` | revolute | `wrist_link` → `gripper_link` | -157.2 ~ 162.8 |
| `gripper` | revolute | `gripper_link` → `moving_jaw_so101_v1_link` | -10 ~ 100 |
| `gripper_frame_joint` | fixed | `gripper_link` → `gripper_frame_link` | 없음 |

이 장에서 배운 눈으로 읽을 곳(슬라이드 87, 보강 19):

- 자유도 5: 허리(pan), 어깨(lift), 팔꿈치(flex), 손목 굽힘(flex), 손목 돌림(roll). 여섯째 서보는 집게 턱 하나를 여닫습니다. 3장 예제 팔보다 하나 적어서 손끝 자세를 마음대로 정할 수는 없습니다(3장 3.1절).
- `gripper_frame_link`는 빈 링크입니다. 24차시 `tip`처럼 집게 끝에 손끝 좌표계를 붙이려고 고정 관절로 달았고, 역기구학의 목표는 보통 이 좌표계로 잡습니다.
- 모든 관절의 `axis`가 `0 0 1`이고 `origin`의 `rpy`가 0이 아닙니다. 예: `shoulder_pan`의 `rpy="3.14159 4.18253e-17 -3.14159"`. 25차시에서 말한 "축은 z로 두고 관절 좌표계를 rpy로 돌려 놓는" 실물 팔 방식입니다. 파일 맨 위 주석 `Generated using onshape-to-robot`은 CAD 프로그램 Onshape의 설계에서 이 도구로 뽑았다는 뜻입니다.
- visual과 collision이 같은 STL 메시입니다. 정확하지만 계산이 무겁습니다(25차시).
- 링크마다 CAD가 계산한 `inertial`이 있고, 질량은 집게 턱과 빈 링크를 빼면 0.079~0.147 kg입니다(받은 파일로 확인). `base_link`에도 질량이 있어서 `robot_state_publisher`로 띄우면 27차시의 KDL 경고가 나올 것이라고 원고는 적었습니다(확인 못 함).

"새 보정(new calib)" 파일은 각 관절의 0도를 움직이는 범위의 한가운데로, "옛 보정(old calib)" 파일은 팔을 수평으로 쭉 편 자세를 0도로 잡았습니다. 같은 팔이라도 "0도가 어떤 자세인가"가 파일마다 다를 수 있습니다. 7장에서 서보 각도를 읽을 때 꼭 확인할 점입니다.

### 6.10 DH 표 (보강 20~22, 27, 슬라이드 88, 89)

DH 표(Denavit-Hartenberg parameters)는 관절 하나를 숫자 넷(θ, d, a, α)으로 적는 로봇 공학의 표준 표기입니다. 제조사가 URDF 대신 이 표를 주는 경우가 많습니다. 표준 DH 한 줄은 네 변환을 차례로 곱한 것이고, 네 번 모두 방금 바뀐 자기 축을 기준으로 합니다.

$$A_i = R_z(\theta_i + o_i)\;T_z(d_i)\;T_x(a_i)\;R_x(\alpha_i)$$

| 기호 | 뜻 | 변환 |
|---|---|---|
| $\theta_i$ (+오프셋 $o_i$) | z축으로 도는 관절 각도. 오프셋은 0도일 때 실제 자세를 맞추려고 더하는 고정 각 | $R_z(\theta_i + o_i)$ |
| $d_i$ | z축을 따라 올라가는 거리 | $T_z(d_i)$ |
| $a_i$ | 새 x축을 따라 뻗는 거리 | $T_x(a_i)$ |
| $\alpha_i$ | x축 둘레로 비트는 각도. 다음 관절의 회전축(z)을 정함 | $R_x(\alpha_i)$ |

한 줄의 행렬을 직접 곱해 봅니다. 앞 둘과 뒤 둘을 먼저 묶으면

$$R_z(\theta)T_z(d) = \begin{bmatrix} c_\theta & -s_\theta & 0 & 0 \\ s_\theta & c_\theta & 0 & 0 \\ 0 & 0 & 1 & d \\ 0&0&0&1 \end{bmatrix},\qquad T_x(a)R_x(\alpha) = \begin{bmatrix} 1 & 0 & 0 & a \\ 0 & c_\alpha & -s_\alpha & 0 \\ 0 & s_\alpha & c_\alpha & 0 \\ 0&0&0&1 \end{bmatrix}$$

이고, 둘을 곱하면

$$A = \begin{bmatrix} c_\theta & -s_\theta c_\alpha & s_\theta s_\alpha & a\,c_\theta \\ s_\theta & c_\theta c_\alpha & -c_\theta s_\alpha & a\,s_\theta \\ 0 & s_\alpha & c_\alpha & d \\ 0&0&0&1 \end{bmatrix}$$

입니다. `mycobot_urdf.py`의 `dh_row`가 이 행렬입니다. 순기구학은 줄마다 곱합니다: $T_{\text{base,flange}} = A_1A_2\cdots A_6$. 움직이는 부분은 $\theta$뿐이고 $d, a, \alpha$, 오프셋은 고정된 부분입니다. 이것이 아래에서 URDF의 다음 관절 `origin`이 됩니다.

제조사(Elephant Robotics 문서 "myCobot 280 algorithm"의 1.1 DH Parameters)가 준 표를 표준 DH, mm로 읽습니다(`mycobot_urdf.py` 11~18행).

| 줄 | d (mm) | a (mm) | α | 오프셋 |
|---|---|---|---|---|
| 1 | 131.22 | 0 | 90° | 0 |
| 2 | 0 | -110.4 | 0 | -90° |
| 3 | 0 | -96 | 0 | 0 |
| 4 | 63.4 | 0 | 90° | -90° |
| 5 | 75.05 | 0 | -90° | 90° |
| 6 | 45.6 | 0 | 0 | 0 |

모든 관절이 0도일 때 줄마다 한 일을 따라가면 손끝이 나옵니다(보강 21~26의 12단계).

1. [1] 1줄 $d_1$: 위로 131.22. [2] $\alpha_1 = 90°$: z축이 옆(-y)으로 눕습니다.
2. [3] 2줄 오프셋 -90°: (옆을 향한) z축 둘레로 돌아 x축이 아래를 봅니다. [4] $a_2 = -110.4$: x(아래) 방향으로 -110.4, 곧 위로 110.4.
3. [5] 3줄 $a_3 = -96$: x가 여전히 아래라서 위로 96.
4. [6] 4줄 오프셋 -90°: x축이 뒤를 봅니다. [7] $d_4 = 63.4$: z가 아직 옆이라 옆으로 63.4(y = -63.4). [8] $\alpha_4 = 90°$: z가 다시 위로.
5. [9] 5줄 오프셋 +90°: x가 옆을 봅니다. [10] $d_5 = 75.05$: z(위)로 75.05, 높이 412.67. [11] $\alpha_5 = -90°$: z가 앞(+x)을 봅니다.
6. [12] 6줄 $d_6 = 45.6$: z(앞)로 45.6. 손끝 (45.6, -63.4, 412.67).

$$z = 131.22 + 110.4 + 96 + 75.05 = 412.67,\qquad y = -63.4,\qquad x = 45.6\ \ (\text{mm})$$

관절 원점을 DH로 직접 계산한 값입니다(보강 22와 같음).

| 지난 줄 | 0 받침 | 1 | 2 | 3 | 4 | 5 | 6 손끝 |
|---|---|---|---|---|---|---|---|
| 원점 (mm) | (0, 0, 0) | (0, 0, 131.22) | (0, 0, 241.62) | (0, 0, 337.62) | (0, -63.4, 337.62) | (0, -63.4, 412.67) | (45.6, -63.4, 412.67) |

$a$가 음수인데 왜 위로 갈까요. $a$는 "그 줄의 x축 방향"으로 가는 거리입니다. 2줄의 오프셋 -90°가 x축을 아래로 돌려 놓았으니 -110.4는 위로 110.4가 됩니다. 손끝의 y = -63.4($d_4$만큼 옆으로 비켜남)를 역기구학에서 빼먹으면 6cm 넘게 어긋납니다(슬라이드 89).

다른 자료와 맞춰 봅니다. 어깨만 -90°이면 손끝이 앞으로 281.45 mm 나가서 작업 반경 280 mm와 거의 같습니다. 슬라이드는 412.67과 281.45가 pymycobot의 손끝 한계값과 같다고 적었습니다. 노트를 쓸 때는 pymycobot이 없어 확인하지 못했고, 2026-12-02에 수업 이미지 `python-book-ros:lyrical-sys`의 pymycobot 4.0.7에서 `MyCobot280`의 `coords_max`가 `[281.45, 281.45, 412.67, 180, 180, 180]`인 것을 확인했습니다(0절). 두 자료가 맞으니 표를 읽은 방법이 맞았다는 판단입니다.

표준 DH와 수정 DH(보강 27): 곱하는 순서가 다른 두 약속이 있습니다.

| | 한 줄의 변환 | 좌표계 위치 | 표 모양 | myCobot 표로 계산한 손끝 |
|---|---|---|---|---|
| 표준 DH(Denavit-Hartenberg 1955) | $R_z(\theta)T_z(d)T_x(a)R_x(\alpha)$, z 먼저 | 링크 끝(다음 관절 쪽) | 마지막 줄의 a, α가 0인 일이 많음 | (45.6, -63.4, 412.67): 제조사 값과 맞음 |
| 수정 DH(modified, Craig 교과서) | $R_x(\alpha)T_x(a)R_z(\theta)T_z(d)$, x 먼저 | 링크 시작(자기 관절) | 첫 줄의 a, α가 0인 일이 많음 | (-173.8, -131.22, -24.65): 받침보다 아래, 틀림 |

수정 DH 쪽 손끝도 같은 표를 순서만 바꿔 곱해 직접 계산했고 보강 27과 같았습니다. 강사의 `그림_dh.py`(28보강 폴더)가 찍는 수정 DH 사슬은 (0, -131.22, 0) → (-110.4, -131.22, 0) → (-110.4, -131.22, 96) → (-173.8, -131.22, 96) → (-173.8, -131.22, 20.95) → (-173.8, -131.22, -24.65)로, 첫 줄부터 옆으로 눕고 손끝이 바닥 아래로 갑니다. 수정 DH는 원래 $i$번째 줄에 $\alpha_{i-1}, a_{i-1}$(앞 링크의 값)을 적는 약속이라 첫 줄의 a, α가 0이 됩니다. myCobot 표는 마지막 줄의 a, α가 0이고 첫 줄의 α가 90°라서 표준 DH 모양입니다. 표를 받으면 ① 표 모양으로 약속을 짐작하고 ② 두 방식으로 손끝을 계산하고 ③ 다른 자료(작업 반경, 라이브러리 한계)와 맞는 쪽을 고릅니다. 3장 예제 폴더에도 DH 예제(`b09_dh.py`)가 있었습니다.

### 6.10 DH 표에서 URDF로 (보강 28~31, 슬라이드 90~93, `mycobot_urdf.py`, `b24_mycobot_dh.py`, `b25_mycobot_check.sh`)

URDF 관절은 자기 축(`axis`)으로만 돌고, 그 앞에 고정된 `origin`이 붙습니다(24차시 규칙 4). DH 한 줄은 [관절 회전 · 고정 부분] 순서입니다. 같은 z축 둘레의 회전은 각을 더한 것과 같으므로 $R_z(\theta_i + o_i) = R_z(\theta_i)R_z(o_i)$이고, 고정 부분을 $F_i = R_z(o_i)\,T_z(d_i)\,T_x(a_i)\,R_x(\alpha_i)$라 하면 $A_i = R_z(\theta_i)F_i$입니다. 그러면

$$\text{DH} = [R_z(\theta_1)F_1]\,[R_z(\theta_2)F_2]\cdots[R_z(\theta_6)F_6] = [R_z(\theta_1)]\,[F_1R_z(\theta_2)]\,[F_2R_z(\theta_3)]\cdots[F_5R_z(\theta_6)]\,[F_6] = \text{URDF}$$

곱하는 순서는 같고 괄호만 옮겼습니다. 오른쪽의 괄호 하나가 URDF 관절 하나([고정 부분(origin) · 관절 회전])입니다. 그래서 `joint1`의 origin은 제자리, `joint(i+1)`의 origin은 $F_i$, 마지막 고정 관절 `flange_joint`의 origin은 $F_6$이고, 모든 `axis`는 `0 0 1`입니다.

```python
def next_origin(d: float, a: float, alpha: float, offset: float) -> tuple[list[float], list[float]]:
    """Fixed part Rz(offset) Tz(d) Tx(a) Rx(alpha) of one DH row as a URDF origin (xyz, rpy)."""
    T = dh_row(offset, d / 1000, a / 1000, alpha)                # only the offset in the theta slot
    rpy = Rotation.from_matrix(T[:3, :3]).as_euler("xyz")       # URDF rpy = SciPy lowercase "xyz"
    return [float(v) for v in T[:3, 3]], [float(v) for v in rpy]
```

`θ` 자리에 오프셋만 넣으면 고정된 부분이 되고, mm를 m로 바꾸고, 회전은 24차시 약속(SciPy 소문자 `"xyz"`)으로 `rpy`가 됩니다. 숫자는 12자리(`.12g`)로 적습니다. 만든 URDF의 관절 origin을 다시 읽어 보면 이렇습니다(직접 계산).

| 관절 | origin xyz (m) | origin rpy (rad) | 들어간 것 |
|---|---|---|---|
| `joint1` | (0, 0, 0) | (0, 0, 0) | 제자리 |
| `joint2` | (0, 0, 0.13122) | (1.5708, 0, 0) | $F_1$: 위로 $d_1$, x축으로 90도 |
| `joint3` | (0, 0.1104, 0) | (0, 0, -1.5708) | $F_2$: $R_z(-90°)$ 뒤 x로 -0.1104 = y로 0.1104 |
| `joint4` | (-0.096, 0, 0) | (0, 0, 0) | $F_3$ |
| `joint5` | (0, 0, 0.0634) | (1.5708, 0, -1.5708) | $F_4$ |
| `joint6` | (0, 0, 0.07505) | (-1.5708, 0, 1.5708) | $F_5$ |
| `flange_joint` (fixed) | (0, 0, 0.0456) | (0, 0, 0) | $F_6$ |

`b24`는 URDF를 만들어 `joint2` 부분을 찍고, 관절 한계 안의 무작위 자세 1000개에서 URDF 순기구학(`flange`까지)과 DH 순기구학의 4×4 차이를 보고, 세 자세의 손끝 위치(mm)와 손끝 z축을 찍습니다. 직접 실행 출력입니다(슬라이드 92, 93, 보강 30, 31과 같음).

```text
만든 URDF: 51 줄
  <link name="link2"/>
  <joint name="joint2" type="revolute">
    <parent link="link1"/><child link="link2"/>
    <origin xyz="0 0 0.13122" rpy="1.57079632679 0 0"/>
    <axis xyz="0 0 1"/>
    <limit lower="-2.44346095279" upper="2.44346095279" effort="1" velocity="2"/>
자세 1000개, DH와 URDF의 4×4 행렬 최대 차이: 1.9e-11
모두 0도    손끝(mm) [ 45.6  -63.4  412.67]  손끝 z축 [1. 0. 0.]
어깨만 -90도 손끝(mm) [281.45 -63.4   85.62]  손끝 z축 [ 0.  0. -1.]
허리만 90도  손끝(mm) [ 63.4   45.6  412.67]  손끝 z축 [0. 1. 0.]
```

읽는 법:

- `joint2`의 origin이 DH 1행입니다: $d_1$ 131.22 mm → z 0.13122 m, $\alpha_1 = \pi/2$ → 롤 1.5708(joint2의 회전축이 옆으로 눕습니다). 한계 ±140도 → ±2.443 rad.
- 1.9e-11은 숫자를 12자리로 줄여 적은 반올림 오차입니다. 슬라이드 93은 "처음 6자리로 적었을 땐 1.4e-5(0.014mm). 12자리로 늘려 없앴다"고 적었습니다. 학습자 PC에서 origin을 6자리로 줄여 다시 해 보니 정말 1.4e-5였습니다.
- 모두 0도: 손끝 z축(도구 방향)이 (1, 0, 0), 곧 앞을 봅니다. 어깨만 -90도: 팔이 앞으로 누워 281.45 mm 나가고 도구가 아래(0, 0, -1)를 봅니다. 허리만 90도: 0도 자세를 z축 둘레로 90도 돌린 것이라 (45.6, -63.4)가 (63.4, 45.6)으로 갑니다.

`b25`는 컨테이너에서 `python3 -c "from mycobot_urdf import URDF; print(URDF())"`로 URDF를 `/tmp/mycobot_280.urdf`에 쓰고 `check_urdf`로 검사합니다. 출력은 원고와 슬라이드에 없습니다. 2026-12-02에 수업 컨테이너에서 돌리니 check_urdf가 통과시키고(`robot name is: mycobot_280`), `base_link → link1 → … → link6 → flange`의 한 줄 사슬을 그렸습니다. 만든 링크는 모두 비어 있어서(visual, collision, inertial 없음) 메시 없는 뼈대입니다.

### 6.11 실습: 3관절 팔로 손끝 궤적 기록하기 (보강 32~39, 슬라이드 94~99, 원고 6.10, `three_joint_arm.urdf.xacro`, `b22_trace.py`, `b23_trace_plot_host.py`)

오늘 배운 것을 모아 작은 팔 하나를 처음부터 다룹니다.

1. xacro로 팔을 적는다(26차시). 위팔·아래팔 길이는 명령줄 인자로 바꿀 수 있게 한다.
2. 원 위의 점마다 관절 각도를 계산한다(역기구학, 3장).
3. 각도를 `/joint_states`로 발행하고(26차시) tf에서 좌표계 원점을 기록한다(27차시). 점 73개마다 2 → 3을 되풀이한다(약 18초).
4. 기록을 `trace.csv`(out 폴더)로 저장하고, Windows에서 `b23`으로 그린다.

팔(`three_joint_arm.urdf.xacro`)은 SO-101의 앞쪽 세 관절처럼 생겼습니다. 허리 `pan`(z축)이 방향을 돌리고, 어깨 `lift`와 팔꿈치 `elbow`(둘 다 y축)가 세로 평면에서 팔을 굽힙니다. 26차시의 `rod_link` 매크로가 질량을 인자로 받게 고쳐졌고, 관절도 `hinge` 매크로(범위까지 인자)로 만들었습니다.

| 부분 | 값 |
|---|---|
| 인자 | `upper`(위팔, 기본 0.20m), `fore`(아래팔, 기본 0.18m) |
| 막대 반지름 | 0.015(visual, collision, 관성 공식 모두) |
| 링크 | `base_link` 0.05m 0.3kg, `shoulder_link` 0.05m 0.1kg, `upper_arm` 0.15kg, `forearm` 0.1kg |
| `pan` | z축, ±π(±180도), origin z 0.05 |
| `lift` | y축, ±π/2(±90도), origin z 0.05 |
| `elbow` | y축, ±2.6 rad(약 ±149도), origin z = `$(arg upper)` |
| `tip_joint` | fixed, origin z = `$(arg fore)` |

어깨(`lift`) 축은 바닥에서 0.1m(받침 0.05 + 어깨 링크 0.05) 위에 있습니다. 그릴 원은 바닥 위 5cm 높이, 중심 (0.22, 0), 반지름 0.08m, 72점입니다(`np.linspace(0, 2π, 73)`이라 처음과 끝이 같은 점까지 73점).

역기구학을 한 단계씩 유도합니다(보강 34~36).

1. 허리: 목표 쪽으로 돌립니다. $\text{pan} = \operatorname{atan2}(y, x)$.
2. 허리가 본 세로 평면의 2링크 문제로 바꿉니다. 가로 거리 $\rho = \sqrt{x^2 + y^2}$, 세로 거리 $h = z - 0.1$(어깨 높이).
3. 팔꿈치: 어깨, 팔꿈치, 손끝이 만드는 삼각형의 세 변은 $L_1$, $L_2$, $D = \sqrt{\rho^2 + h^2}$입니다. 팔꿈치 각 $e$는 위팔을 쭉 늘인 선에서 아래팔이 꺾인 각이라 삼각형의 팔꿈치 안쪽 각은 $\pi - e$입니다. 코사인 법칙으로
   $$D^2 = L_1^2 + L_2^2 - 2L_1L_2\cos(\pi - e) = L_1^2 + L_2^2 + 2L_1L_2\cos e \;\Rightarrow\; \cos e = \frac{\rho^2 + h^2 - L_1^2 - L_2^2}{2L_1L_2}$$
4. 목표 방향 $\gamma$: 이 팔은 똑바로 선 자세가 0도이므로 방향각을 위(z)에서부터 잽니다. y축 둘레로 $\theta$만큼 돌면 $R_y(\theta)(0, 0, 1)^\top = (\sin\theta, 0, \cos\theta)$이라, 각 0이 위, 양의 각이 가로 방향입니다. 그래서 $\gamma = \operatorname{atan2}(\rho, h)$로 가로를 먼저 넣습니다. 3장 2링크 공식 `atan2(y, x)`의 x 자리에 세로, y 자리에 가로를 넣은 셈입니다(`b22`의 주석).
5. 팔꿈치가 굽어 생긴 안쪽 각: $\beta = \operatorname{atan2}(L_2\sin e,\ L_1 + L_2\cos e)$.
6. 어깨: $\text{lift} = \gamma - \beta$.

검산은 순기구학으로 합니다: 세로 평면에서 손끝 $= L_1(\sin\text{lift}, \cos\text{lift}) + L_2(\sin(\text{lift}+e), \cos(\text{lift}+e))$. 해는 둘인데 `arccos`는 $e \in [0, \pi]$인 한쪽만 줍니다. 다른 해는 $e' = -e$, $\text{lift}' = \gamma + \beta$입니다. 닿지 않는 점에서는 $\cos e > 1$이 되어 `arccos`가 `nan`을 내므로 `np.clip(c, -1, 1)`로 1에 묶습니다. 그러면 $e = 0$(쭉 편 자세)이 됩니다.

가장 먼 점 (0.30, 0, 0.05)(원 위의 걸음 0)을 손으로 풀어 봅니다(보강 34, 직접 계산으로 확인).

$$\cos e = \frac{0.09 + 0.0025 - 0.04 - 0.0324}{0.072} = 0.2792 \Rightarrow e = 73.79°$$
$$\text{lift} = \operatorname{atan2}(0.30, -0.05) - \operatorname{atan2}(0.18\sin73.79°,\ 0.20 + 0.18\cos73.79°) = 99.46° - 34.63° = 64.83°$$

순기구학으로 되돌리면 세로 평면의 손끝이 (0.300, -0.050)이라 목표와 같습니다. 다른 해는 $e' = -73.79°$, $\text{lift}' = 134.09°$로 어깨 한계(90도)를 넘습니다. 강사의 `그림_ik_단계.py`(28보강 폴더)도 같은 값(e 73.8, γ 99.5, β 34.6, lift 64.8, 다른 해 lift 134.1)을 찍습니다.

역기구학 함수는 링크 길이를 숫자로 다시 적지 않고 펼친 URDF에서 읽습니다(보강 37).

```python
robot = urdf_parser.URDF.from_xml_string(urdf_text)
L1 = robot.joint_map["elbow"].origin.xyz[2]        # upper arm length, read from the URDF
L2 = robot.joint_map["tip_joint"].origin.xyz[2]    # forearm length
SHOULDER_HEIGHT = 0.1                               # base to the lift axis (written by hand)


def inverse_kinematics(target: np.ndarray) -> np.ndarray:
    """Tip target (x, y, z) -> (pan, lift, elbow); the vertical plane is the chapter 3 two-link formula."""
    pan = np.arctan2(target[1], target[0])
    horizontal, vertical = np.hypot(target[0], target[1]), target[2] - SHOULDER_HEIGHT
    c = (horizontal**2 + vertical**2 - L1**2 - L2**2) / (2 * L1 * L2)
    elbow = np.arccos(np.clip(c, -1, 1))
    lift = np.arctan2(horizontal, vertical) - np.arctan2(L2 * np.sin(elbow), L1 + L2 * np.cos(elbow))
    return np.array([pan, lift, elbow])
```

이 xacro는 막대를 z 방향으로 세워 두므로 다음 관절까지의 거리가 관절 origin의 z입니다(`xyz[2]`). 그래서 xacro 인자로 길이를 바꿔도 역기구학이 따라갑니다. 반면 `SHOULDER_HEIGHT` 0.1은 코드에 직접 적었으므로, xacro의 `pan`·`lift` origin z를 바꾸면 여기도 고쳐야 합니다.

기록: 목표마다 역기구학 → `send_joints`(발행하고 그 시각을 받음) → 좌표계 다섯(`base_link`, `shoulder_link`, `upper_arm`, `forearm`, `tip`)의 원점을 TF로 받아 한 줄에 적습니다. 한 줄 = 각도 3 + 원점 5×3 = 18칸. 팔 전체 모양을 그리려고 손끝 말고도 원점을 다 기록합니다. 끝에 같은 각도로 URDF 순기구학도 계산해 TF와 비교합니다. `b22`의 출력입니다(원고, 보강 39. 2026-12-02 컨테이너 실행도 같습니다).

```text
위팔 0.2m, 아래팔 0.18m / 점 73개를 발행하고 tf로 손끝을 기록
tf 손끝과 목표 원의 최대 차이     : 1.7e-16 m
tf 손끝과 URDF 순기구학의 최대 차이: 2.2e-16 m
허리 pan의 범위: -21.3~21.3도
저장: trace.csv
```

학습자 PC에서는 TF 대신 URDF 순기구학으로 같은 기록을 만들었습니다(PyPI xacro로 펼친 URDF). 손끝과 목표 원의 최대 차이는 8.3e-17 m, 허리는 -21.3~21.3도(최대는 걸음 22, 최소는 걸음 50), 어깨는 49.5~64.8도(최소는 걸음 31), 팔꿈치는 73.8~134.3도(최대는 걸음 36)였습니다. 역기구학, URDF, `robot_state_publisher`, tf2가 한 줄로 맞물렸다는 뜻입니다.

허리 범위 ±21.3도는 계산으로도 나옵니다. 받침에서 원을 볼 때 허리 각도가 가장 큰 곳은 원에 접하는 선의 방향이라 $\sin\varphi_{\max} = r/d = 0.08/0.22$, $\varphi_{\max} = 21.3°$입니다. 링크 길이와 상관없고, 반지름 0.15면 43.0도, 0.18이면 54.9도입니다.

`revised/b23_trace_plot_host.py`는 `trace.csv`를 읽어 세 칸을 그립니다(보강 39 그림. 학습자 PC에서 만든 `trace.csv`로 그려 확인). 왼쪽은 12걸음마다의 팔 모양(회색)과 손끝 궤적(빨강)을 3차원으로, 가운데는 위에서 본 손끝(중심 (0.22, 0), 반지름 0.08m의 원, 검은 네모가 받침), 오른쪽은 걸음마다 발행한 `pan`, `lift`, `elbow` 각도입니다. 손끝이 받침에서 가장 가까운 점(0.14m, 걸음 36)을 지날 때 팔꿈치가 가장 크게 굽고(134.3도), 가장 먼 점(0.30m, 걸음 0)에서 가장 펴집니다(73.8도). 허리는 원의 위쪽 절반에서 +, 아래쪽 절반에서 -로 돕니다. 손끝으로는(작업 공간, task space) 단순한 원인데 관절 공간(joint space)에서는 복잡한 곡선입니다. 3장 3.1절의 두 공간을 다시 눈으로 본 것입니다.

### 직접 실행 (보강 40, 슬라이드 100, `lab28.py`)

1. `b22_trace.py` → `b23_trace_plot_host.py`를 차례로 돌려 `trace.png`를 만든다(`b22`는 18초). 그림은 `cd out` 뒤 `uv run python ..\개정\b23_trace_plot_host.py`.
2. `lab28.py`로 `upper:=0.25 fore:=0.15`를 주어 다시 기록한다(`python3 /src/lab28.py 0.08 upper:=0.25 fore:=0.15`). 역기구학 코드를 고치지 않았는데 원을 그릴까. 허리 범위는?
3. 같은 파일로 반지름을 0.15, 0.18로 키운다(`python3 /src/lab28.py 0.18`). 어느 쪽에서 손끝이 목표를 벗어날까. 관절 범위 limit은 지켜질까.

`lab28.py`는 `b22`에 첫 인자(원의 반지름)와 나머지 인자(xacro 인자)를 받게 하고, 1mm 넘게 벗어난 점의 수, 어깨와 팔꿈치의 최대 각도를 더 찍습니다. 결과는 `lab28_<반지름>.csv`로 저장합니다. 맨 위에 강사가 적은 기대 출력입니다(강사도 "ROS 없이 같은 계산으로 확인"이라고 적음).

```text
0.08, upper 0.25 fore 0.15 : 목표 원과 최대 차이 ~1e-16 m, 허리 -21.3~21.3도
0.15                       : 최대 차이 ~1e-16 m, 허리 -43.0~43.0도, 팔꿈치 최대 154.5도(limit 149도 넘음)
0.18                       : 최대 차이 2.3e-02 m, 1mm 넘게 벗어난 점 16개, 허리 -54.9~54.9도,
                             어깨 lift 최대 97.5도, 팔꿈치 최대 161.6도
```

학습자 PC에서 같은 계산(TF 대신 URDF 순기구학)을 다시 한 값입니다.

| 경우 | 목표와 최대 차이 | 1mm 넘게 벗어난 점 | 허리 | 어깨 lift 최대 | 팔꿈치 범위 |
|---|---|---|---|---|---|
| r 0.08, upper 0.25, fore 0.15 | 6.9e-17 m | 0 | ±21.3도 | 76.3도 | 84.3~147.0도 |
| r 0.15 | 6.9e-17 m | 0 | ±43.0도 | 87.5도 | 21.5~154.5도 |
| r 0.18 | 2.3e-02 m | 16개(최대 2.31cm) | ±54.9도 | 97.5도 | 0.0~161.6도 |

2번의 답: 역기구학이 길이를 URDF에서 읽으므로 코드를 고치지 않아도 원을 그립니다. 허리 범위는 원의 모양만으로 정해지므로 그대로 ±21.3도입니다. `lab28`이 쓰는 파일 이름은 `lab28_<반지름>.csv`이고 `b23`은 `trace.csv`를 읽으므로, `lab28`의 결과를 `b23`으로 그리려면 파일 이름을 바꿔야 합니다.

### 실습 돌아보기: 닿는 범위와 관절 한계 (보강 41, 42, 슬라이드 101, 102)

닿는 범위: 어깨 축에서 팔을 쭉 펴면 $L_1 + L_2 = 0.38$m입니다. 어깨 축(0.1m)과 원(0.05m)의 높이 차가 0.05m이므로, 직각삼각형으로 손끝이 닿는 가로 거리는

$$\rho_{\max} = \sqrt{0.38^2 - 0.05^2} = 0.377\ \text{m}$$

까지입니다. 가장 안쪽 한계는 $|L_1 - L_2| = 0.02$m입니다.

| 반지름 | 0.08 | 0.15 | 0.18 |
|---|---|---|---|
| 가장 먼 점 | 0.30m | 0.37m | 0.40m |
| 결과 | 모두 닿음 | 모두 닿음(원고는 "안 닿는다") | 16점 못 닿음, 최대 2.3cm |

원고 6.10절 끝의 "0.15m로 키워 닿지 않는 점을 만들어 보라"는 실제로는 닿습니다(0.37 < 0.377). 못 닿는 점에서는 `clip`이 팔을 쭉 펴서 손끝이 닿을 수 있는 가장 먼 원호를 따라갑니다. 허리는 방향을 그대로 따르니 방향은 맞고 거리만 짧습니다. 가장 먼 점의 부족분은 $0.40 - 0.377 = 0.023$m입니다.

관절 한계: 반지름 0.18에서 어깨가 97.5도(limit 90), 팔꿈치가 161.6도(limit 149)까지 가는데 아무 경고가 없습니다. 반지름 0.15에서도 모두 닿지만 팔꿈치가 154.5도로 limit을 넘습니다. URDF의 `limit`은 정보일 뿐이고, `robot_state_publisher`는 받은 각도를 검사하지 않고 그대로 씁니다. 지키는 것은 각도를 보내는 쪽입니다: 역기구학 코드, 제어기, 7장의 서보 드라이버, myCobot이라면 펌웨어.

### 확인 문제 (보강 43, 슬라이드 103)

"xacro 인자로 위팔 길이를 0.25m로 바꿨습니다. 역기구학 코드가 저절로 따라온 이유는?" 답은 "나: 역기구학이 링크 길이를 펼친(expand) URDF에서 읽어서"입니다. 설계 교훈: 로봇의 치수는 URDF 한 곳에만 적고 나머지는 거기서 읽습니다. 이 실습에서 이 교훈을 어긴 곳이 하나 있는데, 손으로 적은 `SHOULDER_HEIGHT = 0.1`입니다.

### 자주 하는 실수 (28차시)

- DH 약속을 확인하지 않음: 같은 표를 수정 DH로 읽으면 손끝이 받침 아래로 갑니다. 표 모양으로 짐작하고 다른 자료로 맞춰 봅니다.
- 단위: DH 표는 mm, URDF는 m. 관절 한계는 자료에 따라 도, URDF는 rad.
- 오프셋이나 옆으로 비켜난 $d_4$(63.4 mm)를 빼먹음: 6cm 넘게 어긋납니다.
- 숫자를 짧게 적음: origin을 6자리로 적으면 0.014 mm 오차. 검산 차이의 크기를 설명할 수 있어야 합니다.
- 사양 숫자를 조건 없이 읽음: 가반하중은 가장 멀리 뻗은 자세 기준, 반복 정밀도는 정확도와 다릅니다. 정지 토크는 오래 낼 수 없습니다.
- URDF의 limit이 저절로 지켜질 거라고 믿음: 이 장의 노드들은 막아 주지 않습니다. 7장의 ros2_control은 Lyrical의 기본 설정에서 이 limit으로 명령을 자르지만, Jazzy에서는 이 기능이 기본으로 꺼져 있습니다.
- `arccos`가 한쪽 해만 준다는 것을 잊음, 그리고 `clip`이 닿지 않는 목표를 조용히 바꾼다는 것을 잊음: 벗어난 거리를 따로 검사해야 합니다(`lab28`의 1mm 검사).
- 치수를 코드에 다시 적음: `SHOULDER_HEIGHT`처럼 xacro를 바꿀 때 함께 고쳐야 합니다.
- 0도의 뜻을 확인하지 않음: SO-101은 보정 파일마다 0도 자세가 다릅니다.

### 맞는 위키백과 문서

Denavit-Hartenberg parameters, Law of cosines, Atan2, Inverse kinematics, Servomotor, Rotary encoder, Torque.

---

## 6장 다음 (슬라이드 105, 보강 45, 원고 6.11)

이 장에서 로봇의 몸을 모두가 읽는 한 장의 설계도로 적었습니다.

- 24차시: URDF = `<robot>` 안의 link와 joint, 뿌리가 하나인 tree. 관절 종류는 revolute, continuous, prismatic, fixed이고 `axis` 기본값은 x축. 고쳤으면 `check_urdf`부터. `rpy`는 고정 축 롤 → 피치 → 요, 곧 $R_zR_yR_x$(SciPy 소문자 `"xyz"`)이고, `static_transform_publisher`도 같으며 MuJoCo `euler`와는 다릅니다.
- 25차시: visual은 보이는 모양, collision은 부딪히는 단순한 모양, inertial은 질량·무게중심·관성. inertial이 틀리면 모양은 같아도 움직임이 틀립니다. MuJoCo는 URDF를 바로 읽되 visual을 버리고 고정 몸체를 합치며, inertial이 없으면 물의 밀도로 질량을 지어냅니다.
- 26차시: xacro(property, macro, arg, `${식}`)로 반복을 줄이고, `robot_state_publisher`가 URDF와 `/joint_states`로 움직이는 관절은 `/tf`, 고정 관절은 `/tf_static`에 보냅니다. launch에서는 `Command`와 `ParameterValue(value_type=str)`.
- 27차시: `T_A_B` = `lookup_transform("A", "B")` = `tf2_echo A B`, "앞이 기준, 뒤가 대상". 정적·동적 변환, 시각과 함께 쌓는 버퍼, 보간과 외삽 오류. 화면은 RViz, 없으면 tf를 받아 그리거나 MuJoCo로.
- 28차시: 실물 URDF는 `axis` z + `rpy` 방식. URDF가 없으면 DH 표로 뼈대를 만들고 다른 자료로 맞춰 봅니다. xacro → 역기구학 → `/joint_states` → tf로 손끝 궤적을 기록하고, `robot_state_publisher`는 URDF의 limit을 지켜 주지 않는다는 것을 봤습니다.
- 검산: 3장 순기구학 = URDF 순기구학(차이 0) = tf2(4.4e-16) = MuJoCo. 모두 같은 손끝을 냈습니다.

이 장의 팔은 아직 소프트웨어 속에만 있습니다. `/joint_states`의 각도는 우리가 지어낸 숫자였고, 손끝은 tf2 버퍼 안에서만 움직였습니다. 다음 7장(하드웨어, 2026-11-23 오전 28차시 뒤부터)은 그 숫자 뒤의 부품을 다룹니다: 서보 모터와 센서, 직렬 통신, 라즈베리파이와 Jetson. 실물 서보가 알려 주는 각도를 `/joint_states`로 내보내기만 하면 이 장의 `robot_state_publisher`와 tf2는 아무것도 고치지 않고 그 팔의 TF tree를 그립니다(원고). 보강 45의 숙제(선택)는 직접 실행 중 못 한 것, 특히 `lab28.py`의 반지름 실험이고, Docker 이미지는 다음 날에도 쓰니 지우지 말라고 했습니다.

## 위젯 제안 (웹 페이지 단계용)

ROS가 필요 없는 계산이라 자바스크립트로 옮길 수 있는 것들입니다. 검증 값은 모두 이 노트를 쓰며 직접 계산한 값입니다.

- (가) rpy 약속 비교(24차시): 롤·피치·요 슬라이더(도) → URDF($R_zR_yR_x$)와 MuJoCo `euler`($R_xR_yR_z$)로 돌린 자식 축 셋을 나란히. 검증: (90, 0, 90)도 → URDF x (0, 1, 0), y (0, 0, 1), z (1, 0, 0) / MuJoCo x (0, 0, 1), y (-1, 0, 0), z (0, -1, 0). (10, 20, 30)도 → 두 행렬의 칸 차이 최대 0.181.
- (나) 두관절팔 사슬 계산기(24, 25차시): $q_1, q_2$ 슬라이더와 "elbow의 axis 빠뜨림" 상자 → 좌표계마다 원점과 z축 회전. 검증: (0, 0) → (0.7, 0, 0.05), (90, 0) → (0, 0.7, 0.05), (90, 90) → (-0.3, 0.4, 0.05), (30, 45) → forearm (0.346, 0.200, 0.05), tip (0.424, 0.490, 0.05), (90, -90) → (0.3, 0.4, 0.05), axis 빠뜨림 (30, 45) → (0.606, 0.35, 0.05).
- (다) 원기둥 관성과 물의 밀도(25차시): $m, r, L$ → 길이 방향 $mr^2/2$, 수직 $m(3r^2+L^2)/12$. "inertial 빠뜨림"이면 $m = 1000\pi r^2L$. 검증: upper_arm 0.0001 / 0.00672, forearm 0.00006 / 0.00228, link2 0.00012 / 0.00456, L 0.8 → 0.02672, collision 원기둥 0.785 kg / 0.01059 / 0.00025.
- (라) collision 여유(25차시): 막대 반지름 슬라이더 → 첫 접촉 각도 $\theta = 21.80° - \arcsin\frac{0.03 + r}{0.3231}$. 검증: r 0.025 → 12.00도(MuJoCo 0.1도 간격 12.1), r 0.02 → 12.90도(MuJoCo 12.9).
- (마) 토크와 각도(25차시): MuJoCo가 필요해서 계산 대신 표를 보이는 위젯. 1초 뒤 (어깨, 팔꿈치)도: 0.050 (29.1, -79.0), 0.075 (40.0, -100.7), 0.100 (50.7, -116.3), 0.125 (61.7, -126.8), 0.150 (73.3, -132.6), 0.175 (85.4, -134.0), 0.200 (97.7, -131.3), 0.225 (109.6, -124.9), 0.250 (120.6, -115.2), 0.275 (130.0, -102.5), 0.300 (137.6, -87.1), 0.325 (142.9, -68.8), 0.350 (146.1, -46.9), 0.375 (147.0, -20.8), 0.400 (146.6, 7.9). 팔꿈치를 고정하면 0.2N·m에서 47.9도. 아래팔 0.6kg이면 (66.4, -135.1).
- (바) lookup 순서와 역변환(27차시): 두관절팔 각도와 (A, B) 순서 → 이동 부분. 검증: (30, 45)에서 base_link → tip (0.424, 0.490, 0.05), tip → base_link (-0.583, 0.283, -0.05), 손끝 앞 0.1m 점 → (0.450, 0.586, 0.05).
- (사) tf2 버퍼의 시간(27차시): 물을 시각 슬라이더 0.5~2.5초 → 손끝 또는 외삽 오류, 직선 보간과 비교. 검증: 1.25초 (0.462, 0.191) 22.5도, 1.5초 (0.354, 0.354), 1.75초 (0.191, 0.462) 67.5도, 직선 보간 1.5초 (0.25, 0.25), 1.5초 역순 (-0.5, 0, 0), 0.5초·2.5초 오류.
- (아) myCobot DH 따라가기(28차시): 관절 슬라이더 6개, 표준/수정 DH 전환, 0도 자세 12단계 넘겨 보기. 검증: 0도 자세 원점 (0, 0, 131.22), (0, 0, 241.62), (0, 0, 337.62), (0, -63.4, 337.62), (0, -63.4, 412.67), (45.6, -63.4, 412.67) mm. 어깨만 -90도 → (281.45, -63.4, 85.62), z축 (0, 0, -1). 허리만 90도 → (63.4, 45.6, 412.67). 수정 DH 0도 → (-173.8, -131.22, -24.65).
- (자) 3관절 팔로 원 그리기(28차시): 반지름, upper, fore 슬라이더 → 위에서 본 목표 원과 손끝, 관절 각도 곡선, limit 넘는 구간. 검증: 28차시 절의 표(반지름 0.08/0.15/0.18, upper 0.25 fore 0.15), 걸음 0 (0, 64.83, 73.79)도, 걸음 36 팔꿈치 134.3도, 닿는 가로 거리 0.377m.
- (차) 서보 숫자 계산기(28차시): kg·cm → N·m, 엔코더 한 칸의 손끝 거리, 손끝 속도, 쭉 편 팔의 중력 토크. 검증: 19.5 kg·cm → 1.91 N·m, 0.407 m에서 0.62 mm와 2.2 m/s, 중력 토크 0.855 N·m, 더 들 수 있는 질량 0.265 kg(정지 토크)·0.52 kg(12 V 판).

## 용어집

| 한국어 | 영어 | 처음 나온 차시 |
|---|---|---|
| URDF | Unified Robot Description Format | 24 |
| 링크 | link | 24 |
| 관절 | joint | 24 |
| 뿌리 링크 | root link | 24 |
| 나무 | tree | 24 |
| 닫힌 고리 | closed loop | 24 |
| 빈 링크 | dummy link | 24 |
| 범위 있는 회전 관절 | revolute joint | 24 |
| 끝없는 회전 관절 | continuous joint | 24 |
| 직선 관절 | prismatic joint | 24 |
| 고정 관절 | fixed joint | 24 |
| 관절 원점 | origin (xyz, rpy) | 24 |
| 회전축 | axis | 24 |
| 관절 한계 | limit (lower, upper, effort, velocity) | 24 |
| 롤, 피치, 요 | roll, pitch, yaw (rpy) | 24 |
| 고정 축 | fixed axes (extrinsic) | 24 |
| 움직이는 축 | moving axes (intrinsic) | 24 |
| URDF 해석기 | URDF parser (urdfdom, urdf_parser_py) | 24 |
| 볼륨 | volume (Docker `-v`) | 24 |
| 읽기 전용 | read only (`:ro`) | 24 |
| 보이는 모양 | visual | 25 |
| 부딪히는 모양 | collision | 25 |
| 질량 성질 | inertial | 25 |
| 메시 | mesh | 25 |
| 무게중심 | center of mass | 25 |
| 관성, 회전 관성 | moment of inertia | 25 |
| 관성 행렬, 관성 텐서 | inertia matrix, inertia tensor | 25 |
| 주축 | principal axes | 25 |
| 각운동량 | angular momentum | 25 |
| 평행축 정리 | parallel axis theorem | 25 |
| 밀도 | density | 25 |
| 접촉 | contact | 25 |
| 질량 행렬 | mass matrix | 25 |
| 로드리게스 회전 공식 | Rodrigues' rotation formula | 25 |
| 매크로 | macro (`xacro:macro`) | 26 |
| 속성 | property (`xacro:property`) | 26 |
| 인자 | argument (`xacro:arg`) | 26 |
| 펼치기 | expand | 26 |
| 관절 상태 | joint states (`/joint_states`, `sensor_msgs/JointState`) | 26 |
| TF tree | TF tree | 26 |
| 변환 버퍼 | tf2 buffer (`Buffer`) | 26 |
| 변환 수신기 | transform listener (`TransformListener`) | 26 |
| 파라미터 파일 | parameter file (`--params-file`) | 26 |
| 쿼터니언 | quaternion (ROS 순서 x, y, z, w) | 26 |
| 기준 좌표계, 대상 좌표계 | target frame, source frame | 27 |
| 역변환 | inverse transform | 27 |
| 정적 변환 | static transform (`/tf_static`) | 27 |
| 동적 변환 | dynamic transform (`/tf`) | 27 |
| 보간 | interpolation | 27 |
| 외삽 | extrapolation | 27 |
| 구면 선형 보간 | slerp (spherical linear interpolation) | 27 |
| 기구학·동역학 라이브러리 | KDL (Kinematics and Dynamics Library) | 27 |
| 모델 설계도 | MjSpec | 27 |
| 자유도 | degree of freedom (DOF) | 28 |
| 작업 반경 | reach | 28 |
| 가반하중 | payload | 28 |
| 반복 정밀도 | repeatability | 28 |
| 정확도 | accuracy | 28 |
| 백래시 | backlash | 28 |
| 정지 토크 | stall torque | 28 |
| 정격 토크 | rated torque | 28 |
| 엔코더 | encoder | 28 |
| 액추에이터 | actuator | 28 |
| 버스 서보 | bus servo | 28 |
| 데이지 체인 | daisy chain | 28 |
| 기어비 | gear ratio | 28 |
| 플랜지 | flange | 28 |
| 펌웨어 | firmware | 28 |
| 드래그 티칭 | drag teaching | 28 |
| 리더 팔, 팔로워 팔 | leader arm, follower arm | 28 |
| 원격 조작 | teleoperation | 28 |
| 모방 학습 | imitation learning | 28 |
| 협동 로봇 | collaborative robot (cobot) | 28 |
| 파동 기어 | strain wave gear | 28 |
| DH 파라미터 | Denavit-Hartenberg parameters | 28 |
| 오프셋 | offset | 28 |
| 표준 DH, 수정 DH | standard DH, modified DH | 28 |
| 코사인 법칙 | law of cosines | 28 |
| 작업 공간, 관절 공간 | task space, joint space | 28 |
| 궤적 | trajectory | 28 |

## 예제 파일 목록 (차시별 한 줄)

"직접"은 학습자 PC(Windows)에서 수업 판 그대로 돌린 것, "재현"은 ROS 없이 같은 계산을 다시 한 것, "컨테이너"는 2026-12-02에 WSL의 수업 컨테이너에서 돌린 것입니다. 노트를 쓸 때 "ROS"(돌리지 못함)로 적었던 파일은 모두 그날 컨테이너에서 돌렸습니다.

24차시

- `revised/b00_docker_run_windows.ps1`: Windows PowerShell에서 `out` 폴더를 만들고 `docker run`으로 예제(`.py`는 `python3`, `.sh`는 `bash`)를 돌리는 명령 모음. 실행 안 함.
- `b01_first_urdf.py`: 링크 둘·관절 하나짜리 URDF 글을 `urdf_parser_py`로 읽어 3장 목록 한 줄과 비교. 직접, 컨테이너.
- `two_link_arm.urdf`: 2링크 팔(위팔 0.4m, 아래팔 0.3m, 어깨 높이 0.05m)과 받침, 손끝 빈 링크. visual·collision·inertial 포함.
- `b02_check_urdf.sh`: `check_urdf two_link_arm.urdf`. 컨테이너.
- `b03_parse.py`: 뿌리, 사슬, 링크마다 요소와 질량, 관절마다 종류·위치·축·범위. 직접, 컨테이너.
- `b04_urdf_mistakes.py`: 틀린 URDF 셋을 check_urdf와 urdf_parser_py에 넣어 비교. urdf_parser_py 쪽만 직접, 전체는 컨테이너.
- `b05_rpy_check.py`: rpy (10, 20, 30)도를 URDF와 static_transform_publisher로 보내 tf2의 회전을 후보 셋과 비교. 컨테이너(노트 단계에서는 행렬 비교만 재현).
- `lab24.py`: (1) elbow의 axis를 지운 팔의 손끝, (2) rpy (90, 0, 90)도의 축. 컨테이너(노트 단계에서는 계산 재현).
- `rotation_tools.py`: `Rx`, `Ry`, `Rz`, `clean`. 3장 파일과 같음.

25차시

- `b06_inertia.py`: 원기둥 공식과 URDF의 관성 비교. 직접, 컨테이너.
- `b07_mujoco_urdf_host.py`: MuJoCo로 URDF 읽기, `fusestatic`·`discardvisual`, inertial을 빼면 0.785kg. 직접.
- `b08_inertia_matters_host.py`: inertial만 다른 팔 셋에 0.2N·m를 1초. 직접.
- `lab25_host.py`: 토크 0.4N·m, 아래팔 0.6kg. 직접.
- `arm_tools.py`: 3장 기구학 도구(`transform`, `inverse_transform`, `translation`, `axis_rotation`, `EXAMPLE_ARM`, `forward_kinematics`). 3장 파일과 같음.
- `arm_urdf.py`: `EXAMPLE_ARM` 목록 → URDF 글(86줄). `b09`, `b11`, `b21`이 씀.
- `urdf_kinematics.py`: `origin_transform`, `joint_motion`, `urdf_forward_kinematics`. robot_state_publisher가 하는 일을 파이썬으로.
- `b09_arm_urdf.py`: URDF 순기구학과 3장 순기구학, 자세 100개에서 차이 0. 직접, 컨테이너.

26차시

- `example_arm.urdf.xacro`: 6자유도 예제 팔의 xacro판(`rod_link`, `segment` 매크로, `tool_length` 인자).
- `b10_xacro.sh`: 펼치기, 줄 수, `joint3`, check_urdf, `tool_length:=0.12`. xacro 부분만 직접, 전체는 컨테이너.
- `b11_xacro_same.py`: xacro판과 파이썬판 비교(관성 차이 3.3e-09). 직접(PyPI xacro), 컨테이너(ROS xacro).
- `b12_rsp.sh`: robot_state_publisher와 joint_state_publisher를 뒤에서 띄우고 토픽, `/joint_states`, `tf2_echo`. 컨테이너.
- `tf_tools.py`: `state_publisher`, `ArmClient`(`send_joints`, `lookup`), `connect`, `to_matrix`. 컨테이너(이 파일을 쓰는 예제로).
- `b13_tf_vs_fk.py`: tf2의 손끝과 3장 순기구학, 자세 20개 4.4e-16, TF tree. 컨테이너(5.6e-16. 노트 단계에서는 순기구학으로 재현).
- `arm_view.launch.py`: xacro → robot_state_publisher, joint_state_publisher, (RViz)를 한 번에.
- `b14_launch.sh`: `rviz:=false`로 launch하고 손끝 (0.599, 0, 0.309). 컨테이너(노트 단계에서는 순기구학으로 재현).
- `lab26.py`: `tool_length` 0.12의 손끝, 두관절팔 (90, -90)도. 컨테이너(노트 단계에서는 재현).

27차시

- `b15_names.py`: `lookup_transform`의 순서와 역변환, `PointStamped` 옮기기. 컨테이너(노트 단계에서는 행렬로 재현).
- `b16_static_camera.py`: 손목에 정적 변환으로 단 카메라, 두 자세에서 컵의 바닥 좌표. 컨테이너(노트 단계에서는 행렬 쪽 재현).
- `b17_tf_time.py`: 노드 없는 버퍼, 보간과 외삽 오류. 컨테이너(노트 단계에서는 SciPy Slerp로 재현).
- `b18_tf_mistakes.py`: 뿌리 링크의 inertial(KDL 경고), `/joint_states`의 관절 누락(ConnectivityException). 컨테이너.
- `b19_frames_save.py`: 좌표계 8개의 변환을 `arm6_tf.npy`로. 컨테이너(노트 단계에서는 순기구학으로 대체).
- `b20_tf_plot_host.py`(원본, 개정): TF tree와 좌표축 그림 `tf_tree.png`. 개정판 직접(대체 입력으로). 영문판은 컨테이너의 `b19`가 저장한 입력으로도 같은 그림.
- `b21_mujoco_render_host.py`: MjSpec으로 바닥·조명·site·공을 붙여 두 자세를 그림. 직접.
- `lab27.py`: 1.75초의 손끝, 1.5초에 순서를 바꾼 조회. 컨테이너(노트 단계에서는 재현).

28차시

- `mycobot_urdf.py`: myCobot 280의 DH 표 → URDF(`dh_row`, `dh_forward_kinematics`, `next_origin`, `URDF`).
- `b24_mycobot_dh.py`: DH와 URDF의 4×4 차이(자세 1000개 1.9e-11), 세 자세의 손끝. 직접, 컨테이너.
- `b25_mycobot_check.sh`: 만든 URDF를 `/tmp/mycobot_280.urdf`로 쓰고 check_urdf. 컨테이너.
- `three_joint_arm.urdf.xacro`(와 `revised/` 사본): 3관절 팔(pan, lift, elbow), 인자 `upper`, `fore`.
- `b22_trace.py`: 원 위 73점의 역기구학 → 발행 → TF 기록 → `trace.csv`. 컨테이너(노트 단계에서는 순기구학으로 대체).
- `b23_trace_plot_host.py`(원본, 개정): 팔과 손끝 궤적, 위에서 본 손끝, 관절 각도 → `trace.png`. 개정판 직접(대체 입력으로). 영문판은 컨테이너의 `b22`가 기록한 입력으로도 같은 그림.
- `lab28.py`: 원의 반지름과 xacro 인자를 바꿔 기록, 벗어난 점과 관절 최대각. 컨테이너(세 경우. 노트 단계에서는 재현).
- `로봇 기초 5일차 28보강 코드/`(학습자가 11-26에 넣음): 보강 교안의 계산과 그림 도구. `so101_토크.py`(어깨·팔꿈치·손목이 버티는 토크와 더 들 수 있는 무게, 모델 경로만 바꿔 직접), `so101_계산.py`(SO-101 MJCF의 질량·관절·site 위치, 영문 단계에서 받은 메시로 경로만 바꿔 직접), `그림_dh.py`(표준/수정 DH 사슬, 직접), `그림_dh_단계.py`(DH 12단계 그림, 직접), `그림_ik_단계.py`(역기구학 6단계 그림, 직접), `그림_만들기_28.py`·`렌더_28.py`·`mycobot_메시변환.py`(두 로봇 렌더와 사양 그림, 영문 단계에서 받은 저장소 파일로 경로만 바꿔 직접), `pts.npy`, `fig/`.

그 밖

- `revised/make_figures.py`, `revised/make_figures2.py`, `개정/fig/f16_collision_먼저.png`: 강사의 슬라이드 그림 도구(F1~F16). 실행 안 함(F4, F16 계산만 재현).
- `주제 선정 가이드라인.md`: 팀 프로젝트 주제 선정 안내. 이 장 밖.

## 스스로 점검 문제

24차시

1. 가지 없이 한 줄로 이어진 링크 5개짜리 팔에는 관절이 몇 개 있나요? URDF 로봇에 고리가 생기지 않는 이유는 무엇인가요?
2. `axis`를 빼먹은 revolute 관절은 어느 축으로 도나요? check_urdf는 이 실수를 잡나요?
3. rpy (90, 0, 90)도를 URDF에 적으면 자식의 x축과 z축은 부모에서 어디를 향하나요? 같은 숫자를 MuJoCo `euler`에 넣으면요?
4. 관절의 child를 없는 링크 이름으로 잘못 적었습니다. urdf_parser_py는 어떤 말로 거부하고, 왜 그 말이 나오나요?
5. 두관절팔에서 $(q_1, q_2) = (90°, 90°)$의 손끝을 식으로 구하세요.
6. `docker run`에 `-w /out`을 주는 이유는 무엇인가요?

25차시

7. collision을 visual보다 조금 크게 잡는 이유 두 가지는?
8. upper_arm(0.5kg, r 0.02m, L 0.4m)의 길이 방향 관성과 수직 관성을 계산하세요. 길이를 0.8m로 늘리면 수직 관성은 대략 몇 배가 되나요?
9. MuJoCo로 두관절팔을 읽었더니 몸체가 셋, 모양이 둘뿐입니다. 어떤 설정 때문이고 어떻게 바꾸나요?
10. inertial을 빠뜨린 위팔의 0.785kg은 어떻게 나온 숫자인가요?
11. 무게중심 `origin`을 빠뜨린 팔이 같은 토크에 더 많이 도는 이유를 평행축 정리로 설명하세요.
12. 어깨 토크를 두 배로 해도 1초 뒤 각도가 두 배가 되지 않는 이유는?
13. `b09`에서 URDF 순기구학과 3장 순기구학의 차이가 정확히 0인 이유는?

26차시

14. xacro의 property, macro, arg를 한 줄씩 설명하고, `${radius}`와 `$(arg tool_length)`의 차이를 말하세요.
15. 예제팔을 `tool_length:=0.12`로 펼치면 줄 수는 어떻게 되나요? 자세 (30, 45, 60, 0, 45, 0)도의 손끝은 어느 방향으로 얼마나 움직이나요?
16. `b11`의 관성 차이 3.3e-09는 어디서 왔나요?
17. robot_state_publisher가 `/tf`와 `/tf_static`에 각각 보내는 것은? `/joint_states`에 `tip_joint`가 없는 이유는?
18. `tf2_echo`가 찍은 쿼터니언 (0, 0, 0.609, 0.793)이 z축 75도 회전인 이유를 식으로 보이세요.
19. xacro 결과를 명령줄 `-p robot_description:=...`로 넘기면 왜 실패하나요? 대신 무엇을 쓰나요?
20. `send_joints`가 같은 각도를 되풀이해 보내는 이유와, 돌려받은 시각으로 묻는 이유는?
21. `arm_view.launch.py`의 처음 각도(joint2 45도, joint3 60도)에서 손끝 (0.599, 0, 0.309)를 손으로 구하세요.

27차시

22. `T_A_B`를 tf2 파이썬, 명령줄, 변환 메시지로 각각 어떻게 적나요?
23. $T_{AB} = \begin{bmatrix} R & \mathbf p \\ \mathbf 0^\top & 1\end{bmatrix}$의 역변환을 유도하고, 두관절팔 (30, 45)도에서 `lookup_transform("tip", "base_link")`의 이동 부분을 구하세요.
24. 정적 변환은 한 번만 보냈는데 팔이 움직이자 카메라 좌표계가 따라 움직였습니다. 왜 그런가요?
25. 버퍼에 1초 0도, 2초 90도(손끝은 정적으로 0.5m 앞)가 있을 때 1.6초의 손끝은 어디인가요? 2.2초를 물으면요?
26. `/joint_states`에서 관절 하나를 빠뜨리면 tf2와 25차시 `urdf_forward_kinematics`는 각각 어떻게 반응하나요?
27. 뿌리 링크에 inertial을 적으면 무슨 일이 생기고, 어떻게 고치나요?

28차시

28. 가반하중은 왜 가장 멀리 뻗은 자세 기준인가요? 250g을 0.28m에서 들 때 관절 토크는?
29. STS3215 엔코더 한 칸은 0.407m 팔 끝에서 몇 mm인가요?
30. SO-101을 수평으로 쭉 폈을 때 어깨 서보가 정격 토크로 버틸 수 있나요? 숫자로 답하세요.
31. 표준 DH 한 줄의 네 변환을 순서대로 쓰고, myCobot 0도 자세의 손끝 높이가 412.67mm인 이유를 설명하세요.
32. DH 표를 URDF로 옮길 때 왜 $i$번째 줄의 고정 부분이 $(i+1)$번째 관절의 `origin`으로 가나요?
33. 같은 myCobot 표를 수정 DH로 읽으면 어떻게 되나요? 표준과 수정은 어떻게 가리나요?
34. 3관절 팔의 역기구학에서 `atan2`의 인자 순서가 3장과 바뀐 이유는? 가장 먼 점 (0.30, 0, 0.05)의 lift와 elbow는?
35. 반지름 0.15m와 0.18m 원 가운데 손끝이 닿지 않는 점이 생기는 것은 어느 쪽인가요? 근거 수식을 쓰세요.
36. 반지름 0.18m에서 관절이 limit을 넘는데 경고가 없는 이유는? 누가 지켜야 하나요?

## 스스로 점검 문제 답

1. 4개입니다. 뿌리를 뺀 링크마다 부모가 정확히 하나 있고, 그 부모를 정해 주는 관절이 하나씩이라 관절 수 = 링크 수 - 1입니다. 링크마다 부모가 많아야 하나라서 두 경로가 다시 만나는 고리를 만들 수 없습니다.
2. x축 (1, 0, 0)으로 돕니다(MJCF `hinge`의 기본은 z축). `axis`는 빠져도 되는 요소라 check_urdf는 통과시킵니다. `lab24`에서 손끝이 (0.424, 0.490, 0.05)에서 (0.606, 0.35, 0.05)로 바뀌었습니다.
3. URDF($R_zR_yR_x$): x축 (0, 1, 0), z축 (1, 0, 0). MuJoCo `euler`($R_xR_yR_z$, 기본 `eulerseq="xyz"`): x축 (0, 0, 1), z축 (0, -1, 0).
4. "Multiple roots detected, invalid URDF."입니다. 원래 자식이어야 할 링크를 자식으로 삼는 관절이 없어져서 부모 없는 링크가 둘(진짜 뿌리와 그 링크)이 되기 때문입니다. check_urdf는 "child link [bb] of joint [j] not found"로 정확히 알려 줍니다.
5. $\mathbf p = (0.4\cos90° + 0.3\cos180°,\ 0.4\sin90° + 0.3\sin180°,\ 0.05) = (-0.3, 0.4, 0.05)$.
6. 작업 폴더를 `/out`(= Windows의 `out` 폴더)으로 두어, 예제가 상대 경로로 저장한 파일(`arm6_tf.npy`, `trace.csv`)이 Windows에서 보이게 하려는 것입니다. `/src`는 읽기 전용이라 거기에는 쓸 수 없습니다.
7. 충돌 계산은 1초에 수백 번 하므로 단순한 모양이 빠르고, 실제로 닿기 전에 "닿았다"고 판단하는 안전 여유가 생깁니다. 슬라이드 30의 예에서 반지름 5mm 여유가 0.8도 먼저 닿게 했습니다.
8. 길이 방향 $0.5\times0.02^2/2 = 0.0001$, 수직 $0.5\times(3\times0.02^2 + 0.4^2)/12 = 0.00672$ kg·m²(67배). 0.8m면 0.02672로 약 4배(3.98배)입니다. 수직 관성은 $L^2$이 좌우합니다.
9. `fusestatic`(고정된 `base_link`를 `world`에, `tip`을 `forearm`에 합침)과 `discardvisual`(visual을 버림) 때문입니다. URDF 안에 `<mujoco><compiler discardvisual="false" fusestatic="false"/></mujoco>`를 넣으면 몸체 다섯, 모양 다섯이 됩니다.
10. 남은 collision 원기둥의 부피 $\pi\times0.025^2\times0.4 = 7.854\times10^{-4}$ m³에 물의 밀도 1000kg/m³를 곱한 값입니다.
11. 어깨가 느끼는 관성은 $I_{\text{cm}} + md^2$입니다. 올바른 위팔은 $0.00672 + 0.5\times0.2^2 = 0.02672$인데, 무게중심이 어깨 축 위로 가면 $d = 0$이라 0.00672로 4배 작아집니다. 같은 토크에 각가속도가 커져 135.6도까지 돕니다.
12. 운동 방정식 $M(q)\ddot q + C(q,\dot q)\dot q = \tau$에서 질량 행렬이 팔꿈치 각도에 따라 바뀌고 원심력·코리올리 항이 속도에 따라 커지기 때문입니다. 자유로운 팔꿈치가 휘둘리며 어깨가 느끼는 관성이 바뀝니다(정지 상태에서 0.0388, 팔꿈치를 고정하면 0.11975). 0.4N·m에서 146.6도로 195.4도에 못 미칩니다.
13. 두 함수가 같은 곱셈을 같은 순서로 하고(`translation @ axis_rotation`), `rpy`가 0이라 곱해지는 회전이 정확한 단위 행렬이며, 같은 로드리게스 함수를 쓰기 때문입니다. 부동소수점 결과까지 같습니다.
14. property는 이름 붙인 상수, macro는 매개변수를 받는 XML 덩어리, arg는 명령줄에서 바꾸는 값입니다. `${radius}`는 펼칠 때 property와 매개변수로 식을 계산하고, `$(arg tool_length)`는 명령줄 인자(없으면 기본값)를 글자 그대로 끼웁니다.
15. 줄 수는 190으로 그대로입니다. 손끝은 (0.478, 0.276, 0.248)에서 (0.508, 0.293, 0.187)로, 도구 방향(손끝 z축)을 따라 0.07m 나갑니다(차이 (0.030, 0.017, -0.061), 길이 0.070m).
16. 파이썬판(`arm_urdf.py`)이 관성을 유효 숫자 여섯 자리(`:.6g`)로 적었기 때문입니다. `link3`의 `iyy`가 0.00265417 대 0.002654166666…으로 3.3e-09 차이입니다.
17. `/tf`에는 움직이는 관절의 "부모 기준 자식" 변환을 각도가 올 때마다, `/tf_static`에는 고정 관절의 변환을 한 번 보냅니다. `tip_joint`는 고정 관절이라 각도가 없습니다.
18. 단위 축 $\mathbf u$ 둘레 $\theta$ 회전의 쿼터니언은 $(\mathbf u\sin\frac{\theta}{2}, \cos\frac{\theta}{2})$입니다. $\mathbf u = z$, $\theta = 75°$면 $(0, 0, \sin37.5°, \cos37.5°) = (0, 0, 0.609, 0.793)$이고, ROS는 x, y, z, w 순서로 찍습니다.
19. xacro가 붙인 머리 주석에 `|` 같은 글자가 있어서 명령줄 파라미터 해석이 "Couldn't parse parameter override rule"로 실패하고 노드가 죽습니다. 파라미터 파일(`--params-file`)이나 launch의 `ParameterValue(Command([...]), value_type=str)`를 씁니다.
20. 노드들이 막 서로를 찾은 순간에는 첫 메시지가 닿지 않을 수 있어서, 그 시각의 변환이 버퍼에 생길 때까지(`can_transform`) 다시 보냅니다. 버퍼에는 앞서 보낸 각도의 변환도 남아 있으므로, 돌려받은 시각으로 물어야 바로 그 각도일 때의 변환을 얻습니다.
21. 어깨 축 높이 0.2m. 팔꿈치 $= (0.3\sin45°, 0, 0.2 + 0.3\cos45°) = (0.212, 0, 0.412)$. 나머지 0.40m가 위에서부터 105도 방향이라 손끝 $= (0.212 + 0.4\sin105°, 0, 0.412 + 0.4\cos105°) = (0.599, 0, 0.309)$.
22. `buffer.lookup_transform("A", "B", stamp)`, `ros2 run tf2_ros tf2_echo A B`, `header.frame_id = "A"`·`child_frame_id = "B"`. 모두 "앞이 기준, 뒤가 대상"입니다.
23. 역행렬을 $\begin{bmatrix} R' & \mathbf p' \\ \mathbf 0^\top & 1\end{bmatrix}$로 놓고 곱하면 $R'R = I$, $R'\mathbf p + \mathbf p' = \mathbf 0$이라 $R' = R^\top$, $\mathbf p' = -R^\top\mathbf p$입니다. (30, 45)도에서 $R = R_z(75°)$, $\mathbf p = (0.424, 0.490, 0.05)$라 이동 부분은 $(-0.583, 0.283, -0.05)$입니다.
24. tf2는 물을 때마다 그 시각의 변환들을 나무를 따라 곱합니다. 동적 사슬(그 시각의 `link6` 포즈)에 정적 변환(어느 시각에나 같은 값)을 곱하므로 카메라가 손목을 따라갑니다.
25. $s = 0.6$이라 54도, 손끝 $0.5(\cos54°, \sin54°) = (0.294, 0.405)$입니다. 2.2초는 기록보다 늦어서 미래 외삽 오류(`ExtrapolationException`)가 납니다.
26. robot_state_publisher가 그 관절의 변환을 보내지 않으므로 tf2는 그 아래 좌표계를 이을 수 없어 `ConnectivityException`(같은 나무가 아님)을 냅니다. `urdf_forward_kinematics`는 `joint_values.get(name, 0.0)`이라 조용히 0도로 계산합니다.
27. robot_state_publisher가 KDL 경고("The root link ... has an inertia specified in the URDF, but KDL does not support a root link with an inertia")를 남기고 뿌리의 질량을 무시합니다. 질량 없는 빈 링크(`world`)를 뿌리로 하나 더 두고 `base_link`를 고정 관절로 붙입니다.
28. 같은 무게라도 관절 토크 $\tau = mgr$가 거리에 비례해 커지므로 가장 불리한(가장 멀리 뻗은) 자세로 정합니다. $0.25\times9.81\times0.28 = 0.69$ N·m입니다.
29. $360°/4096 = 0.088° = 0.00153$ rad, $0.407\times0.00153 = 0.62$ mm입니다.
30. 버티지 못합니다. 제 무게의 중력 토크가 $\sum m_igr_i = 0.855$ N·m로 정격 토크 0.64 N·m(6.5 kg·cm)보다 큽니다. 정지 토크 1.91 N·m로는 잠깐 버티지만 오래 낼 수 없습니다.
31. $R_z(\theta + \text{오프셋})\,T_z(d)\,T_x(a)\,R_x(\alpha)$. 높이는 $d_1$ 131.22, 2줄 오프셋 -90도로 x축이 아래를 보아 $a_2 = -110.4$가 위로 110.4, $a_3 = -96$이 위로 96, $d_5$ 75.05를 더해 412.67mm입니다($d_4$는 옆, $d_6$은 앞으로 갑니다).
32. $R_z(\theta_i + o_i) = R_z(\theta_i)R_z(o_i)$이라 DH 한 줄은 $R_z(\theta_i)F_i$(회전 뒤 고정 부분)입니다. 괄호를 옮기면 $[R_z(\theta_1)][F_1R_z(\theta_2)]\cdots[F_6]$이 되고, URDF 관절은 [고정 origin · 축 회전] 순서라서 $F_i$가 $(i+1)$번째 관절 앞에 붙습니다.
33. 손끝이 (-173.8, -131.22, -24.65)mm로 받침 아래에 가서 틀립니다. 표 모양(표준은 마지막 줄의 a, α가 0인 일이 많고 수정은 첫 줄이 그러함)으로 짐작하고, 두 방식으로 계산해, 다른 자료(작업 반경 280mm, 라이브러리 한계)와 맞는 쪽을 고릅니다.
34. 이 팔은 똑바로 선 자세가 0도이고 y축 회전이 z축을 $(\sin\theta, 0, \cos\theta)$로 보내서, 방향각을 위에서부터 재야 하기 때문입니다($\gamma = \operatorname{atan2}(\rho, h)$). (0.30, 0, 0.05)에서 $\cos e = 0.2792$, elbow 73.79도, lift $= 99.46 - 34.63 = 64.83$도입니다.
35. 0.18m 쪽입니다. 손끝이 닿는 가로 거리는 $\sqrt{(L_1+L_2)^2 - 0.05^2} = \sqrt{0.38^2 - 0.05^2} = 0.377$m인데, 가장 먼 점이 0.15m 원은 0.37m(닿음), 0.18m 원은 0.40m(16점 못 닿음, 최대 2.3cm)입니다.
36. URDF의 limit은 정보일 뿐이고 robot_state_publisher는 받은 각도를 검사하지 않고 그대로 씁니다. 각도를 보내는 쪽(역기구학 코드, 제어기, 서보 드라이버, 펌웨어)이 지켜야 합니다. 역기구학에서 한계를 넘는 목표를 거르거나 각도를 한계로 자르는 검사를 넣습니다.
