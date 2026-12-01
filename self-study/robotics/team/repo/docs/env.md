# 개발 환경 명세

> 03 Design · 과정에서 정한 환경 · 모든 설계·개발은 이 환경을 기준으로 한다

위 줄은 5일차 교안 22쪽 예시문의 머리말입니다.

**초안입니다.** 2026-11-30에 Claude가 썼고, 2026-12-01에 학습자의 두 결정(ROS 2를 쓴다, 플랫폼은 MuJoCo Menagerie의 SO-101이다)에 맞춰 고쳤습니다. 교안은 이 문서에 과정에서 준 표를 그대로 넣으라고 합니다(5일차 교안 11쪽). 그 표는 이 초안을 쓸 때 받지 못했습니다. 그래서 왼쪽에는 5일차 교안 22쪽의 예시문을, 오른쪽에는 이 저장소를 실제로 돌려 본 값을 나란히 적었습니다. 강사에게 표를 받으면 왼쪽 열을 바꾸고 오른쪽 열을 맞춥니다.

| 항목 | 5일차 교안 22쪽의 예시문 | 이 저장소에서 확인한 값(2026-12-01) |
| --- | --- | --- |
| 운영 체제 | Windows (강의실 PC) | Windows 11. ROS 2 노드는 Docker 컨테이너에서 돌릴 계획이고, 돌려 보지 못했습니다 |
| 파이썬 환경 | uv, 강의 예제(vol3)와 같은 pyproject | uv 0.13.10. CPython 3.14.10과 3.15.2에서 모두 돌렸고 출력이 같았습니다. `pyproject.toml`이 어느 판을 요구할지는 아래 "파이썬 판" 절의 제안에 달려 있습니다 |
| 시뮬레이터 | MuJoCo 3.17.0 (ROS 는 쓰지 않는다) | MuJoCo 4.0.1. ROS 2 Lyrical을 씁니다(학습자의 결정, 2026-12-01). 예시문과 다릅니다 |
| 주요 라이브러리 | numpy 2.5.4, matplotlib 3.11.2, scipy 1.18.1 | numpy 2.5.5, mujoco-menagerie 2026.11.4. matplotlib과 scipy는 아직 쓰지 않습니다. 개발 도구는 pytest 9.2.0과 ruff 0.17.6입니다 |
| 모델 파일 | MJCF (MuJoCo 3.17 문법) | MJCF. `scenes/desk_v0.xml`이 SO-101 모델(`robotstudio_so101`의 `so101.xml`)을 붙여 읽습니다. MuJoCo 4.0.1과 3.17.0에서 읽혔습니다 |
| 코드 작성 | [과정에서 정한 AI 코딩 에이전트] | ____ |
| 저장소 | GitHub, 팀마다 하나 | ____ |

## 예시문과 다른 선택: ROS 2

5일차 교안 22쪽의 예시문은 시뮬레이터 줄에 "ROS 는 쓰지 않는다"고 적습니다. 학습자는 2026-12-01에 ROS 2를 쓰기로 정했습니다. 이 표는 "세 팀 공통"의 환경이므로, 다른 선택을 하려면 강사의 동의가 필요합니다. 동의를 받기 전에는 제출물에 ROS 2가 들어가도 되는지 알 수 없습니다. ROS 2 없이 도는 부분(코어, 테스트, 확인 코드)은 예시문의 환경에서도 그대로 돕니다. 설계는 [architecture.md](architecture.md)에 있습니다.

## 두 열이 다른 까닭

- 5일차 교안 22쪽의 아래 줄은 "숫자는 설명용 가상의 값"이라고 적습니다. 그 숫자는 교재 원고 1장이 예제를 돌린 판(MuJoCo 3.17.0, NumPy 2.5.4, matplotlib 3.11.2, SciPy 1.18.1)과 같습니다. 원고의 파이썬은 3.12.10입니다.
- 수업 코드 저장소의 `pyproject.toml`과 `uv.lock`은 Python 3.14 이상, MuJoCo 4.0.1, numpy 2.5.5, matplotlib 3.11.2, scipy 1.18.1입니다. 4일차 교안 15쪽도 확인 코드를 MuJoCo 4.0.1에서 돌렸다고 적습니다.
- 이 저장소(robo-cleaner)의 `pyproject.toml`은 MuJoCo 4.0.1 이상, numpy 2.5.5 이상, mujoco-menagerie 2026.11.4 이상을 적습니다. `uv.lock`이 잠근 판은 MuJoCo 4.0.1, numpy 2.5.5, mujoco-menagerie 2026.11.4입니다.
- mujoco-menagerie는 학습자가 2026-11-30에 더한 패키지입니다. 로봇 모델을 처음 쓸 때 내려받는 패키지이고, 판 번호가 모델을 고정합니다([platform.md](platform.md) 1절).
- 과정의 표가 MuJoCo 3.17이어도 지금 코드는 돕니다. 2026-12-01에 CPython 3.14.10, MuJoCo 3.17.0, numpy 2.3.5로 맞춘 환경에서 돌려 보았습니다(아래 "ROS 2 환경" 절).

## 파이썬 판: 3.14로 낮추는 제안

**학습자가 동의해야 하는 변경입니다.** 2026-12-01 아침까지 학습자의 저장소는 Python 3.15 이상을 요구했습니다. 이 초안은 아래 세 파일을 바꾸자고 제안합니다.

| 파일 | 지금(학습자의 저장소) | 제안 |
| --- | --- | --- |
| `.python-version` | `3.15` | `3.14` |
| `pyproject.toml` | `requires-python = ">=3.15"` | `requires-python = ">=3.14"` |
| `uv.lock` | 3.15용으로 잠금 | `uv lock`으로 다시 잠금. 패키지의 판은 그대로이고 3.14용 휠 줄이 더해집니다 |

- 까닭. ROS 2 노드는 컨테이너의 파이썬으로 돕니다. 교재 원고 5장은 그 파이썬을 3.14.4로 적습니다. 노드와 이 PC의 테스트가 같은 코어를 쓰므로, 이 PC에서도 3.14로 돌려야 3.15에서만 되는 코드가 섞이지 않습니다.
- 확인한 것. 같은 저장소를 CPython 3.14.10(낮춘 것)과 3.15.2(그대로)에서 돌렸습니다. `uv run robo-cleaner`, pytest, 확인 코드, 측정, 집기 시험, 그림, ruff까지 열아홉 번의 표준 출력이 두 환경에서 글자까지 같았습니다. 다른 곳은 pytest가 찍는 걸린 시간뿐입니다([platform.md](platform.md) 2절).
- 확인하지 못한 것. 컨테이너의 3.14.4에서는 돌려 보지 못했습니다.
- 동의하지 않을 때. 세 파일을 그대로 두면 이 PC의 테스트는 3.15로 돕니다. 그때는 컨테이너 안에서도 테스트를 돌려 3.14에서 되는지 봅니다. `ros/Dockerfile.sys`의 이미지에는 pytest가 들어 있습니다.

## ROS 2 환경

**이 절의 명령과 이미지는 실행하지 않았습니다.** 이 초안을 쓴 PC에는 Docker와 ROS 2가 없습니다. 아래는 교재 원고 5장과 수업 저장소의 파일(커밋 `df29467`, 2026-11-27)을 읽은 것입니다.

| 항목 | 값 | 어디에 적혀 있나 |
| --- | --- | --- |
| 배포판 | ROS 2 Lyrical Luth. 우분투 26.04, 파이썬 3.14 | 교재 원고 5장(5장 19차시) |
| 기본 이미지 | `python-book-ros:lyrical`. `ros:lyrical-ros-base`에 NumPy, SciPy, robot-state-publisher, joint-state-publisher, tf2-ros-py, xacro, urdfdom-py, cv-bridge, vision-msgs, OpenCV를 더한 것 | 수업 저장소의 `ros/Dockerfile` |
| MuJoCo를 얹은 이미지 | `python-book-ros:lyrical-sys`. 기본 이미지에 control-msgs, pip, pytest, libosmesa6을 더하고 `pip3 install --break-system-packages`로 `mujoco==3.17.0`을 깝니다. NumPy는 우분투가 깐 것을 그대로 씁니다. `MUJOCO_GL=osmesa`로 화면 없이 그립니다 | 수업 저장소의 `ros/Dockerfile.sys`. 머리말은 "3권 24장 예제용"이라고 적습니다 |
| 컨테이너의 파이썬과 NumPy | 3.14.4, NumPy 2.3 | 교재 원고 5장 |
| 띄우는 명령 | `docker run -it --rm -v "${PWD}:/src" -w /src python-book-ros:lyrical`. 수업 판은 `--network none`을 더합니다 | 수업 저장소의 `docker-run.sh`, `src/05-ros2-basics/b02_docker_run_windows.ps1` |

- **이미지를 다시 만들어야 할 수 있습니다.** 공개된 교재 저장소의 `ros/Dockerfile`에는 cv-bridge, vision-msgs, OpenCV 줄이 없습니다(2026-12-01 08:28에 읽음). 수업 저장소의 것에는 있습니다. 2026-11-19 수업 때 만든 이미지는 예전 파일로 만든 것일 수 있습니다.
- **`ros/Dockerfile.sys`가 수업의 방식입니다.** 컨테이너의 파이썬에 MuJoCo를 넣는 방법을 이 파일이 보여 줍니다. 그 이미지를 쓰는 교재 24장은 읽지 못했습니다. 공개된 교재 저장소에는 21장까지만 있습니다.
- **MuJoCo의 판이 다릅니다.** 그 이미지는 3.17.0이고 이 저장소는 4.0.1입니다. 그래서 이 PC에서 컨테이너와 같은 판으로 맞춘 환경을 만들어 돌려 보았습니다(2026-12-01, CPython 3.14.10, MuJoCo 3.17.0, numpy 2.3.5, Windows 11). pytest는 9 passed였고, 확인 코드는 `5 0.5`와 PASS 37줄이었고, `describe_arm.py`, `measure_arm.py`, 집기 시험 다섯 번이 모두 종료 코드 0이었습니다. 4.0.1의 출력과 다른 곳은 판 번호 줄과 집기 시험의 세 숫자입니다. 두 블록의 미끄러진 거리가 0.4 mm와 0.5 mm로 서로 달랐고, `block_green_1`이 수납장 가운데에서 멈춘 거리가 2 mm와 7 mm로 달랐습니다.
- 판이 다르면 같은 명령의 결과가 조금 다릅니다. 그러므로 두 쪽의 판을 맞추는 편이 좋습니다. 길은 둘입니다. (가) `ros/Dockerfile.sys`를 본떠 `mujoco==4.0.1`을 까는 이미지를 따로 만듭니다. 3.14로 다시 잠근 `uv.lock`에는 `mujoco-core` 4.0.1의 리눅스용 파이썬 3.14 휠이 적혀 있고, 설치된 패키지의 METADATA는 NumPy의 판을 묶지 않습니다. 컨테이너에 실제로 깔리는지는 해 보지 않았습니다. (나) 이 저장소를 3.17.0에 맞춥니다. 그러면 [platform.md](platform.md)의 숫자를 3.17.0에서 다시 재야 합니다. 어느 쪽으로 할지는 학습자가 정합니다.
- **`pyproject.toml`의 숫자는 컨테이너에 그대로 적용되지 않습니다.** 수업의 방식에서는 노드를 컨테이너의 `python3`로 돌리고, 패키지는 그 이미지에 깔린 것을 씁니다. `uv sync`는 Windows 쪽의 일입니다.
- **모델 폴더.** 컨테이너는 저장소 폴더를 `/src`로 봅니다. Windows에서 `uv run python scripts/fetch_model.py`로 받아 둔 `.menagerie/`를 그대로 읽습니다. 수업 판의 명령은 네트워크를 끊으므로(`--network none`) 컨테이너 안에서는 받을 수 없습니다. 리눅스에서 이 폴더를 읽어 보지는 못했습니다.
- 컨테이너에서 해 볼 명령과 처음 세 걸음은 [architecture.md](architecture.md)의 "컨테이너에서 해 볼 명령"과 "처음 세 걸음"에 있습니다.

## 검토

교안의 검토 방법입니다(5일차 교안 11쪽).

> 버전 숫자가 같은가

팀원 모두의 PC에서 아래 명령의 출력이 같은지 봅니다. 2026-12-01의 출력은 3.14로 낮춘 환경에서 `3.14.10 4.0.1 2.5.5`, 그대로 둔 환경에서 `3.15.2 4.0.1 2.5.5`였습니다. 이 명령의 꼴은 모범 저장소 multi-product-pick-and-place의 README를 따랐습니다.

```bash
uv run python -c "import sys, mujoco, numpy; print(sys.version.split()[0], mujoco.__version__, numpy.__version__)"
```

컨테이너에서는 `uv run python` 자리에 `python3`를 씁니다. 그 출력은 보지 못했습니다.

## 왜 설계 초기에 적어 두나

5일차 교안 22쪽의 설명입니다.

> 모델 파일 문법, 함수의 입력·출력 형식, 테스트 실행 방법이 모두 이 환경을 따른다. 에이전트에게 일을 맡길 때도 이 표를 함께 준다.
