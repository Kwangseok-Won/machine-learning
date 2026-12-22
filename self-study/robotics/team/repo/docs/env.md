# 개발 환경 명세

> 03 Design · 과정에서 정한 환경 · 모든 설계·개발은 이 환경을 기준으로 한다

위 줄은 5일차 교안 22쪽 예시문의 머리말입니다.

**초안입니다.** 2026-11-30에 Claude가 썼고, 2026-12-01에 학습자의 두 결정(ROS 2를 쓴다, 플랫폼은 MuJoCo Menagerie의 SO-101이다)에 맞춰 고쳤습니다. 같은 날 오후에 수업의 ROS 2 컨테이너를 개발 PC에서 돌려 보고 "ROS 2 환경" 절을 다시 썼습니다. 교안은 이 문서에 과정에서 준 표를 그대로 넣으라고 합니다(5일차 교안 11쪽). 그 표는 이 초안을 쓸 때 받지 못했습니다. 그래서 왼쪽에는 5일차 교안 22쪽의 예시문을, 오른쪽에는 이 저장소를 실제로 돌려 본 값을 나란히 적었습니다. 강사에게 표를 받으면 왼쪽 열을 바꾸고 오른쪽 열을 맞춥니다.

| 항목 | 5일차 교안 22쪽의 예시문 | 이 저장소에서 확인한 값(2026-12-01) |
| --- | --- | --- |
| 운영 체제 | Windows (강의실 PC) | Windows 11. ROS 2 노드는 WSL 2(Ubuntu 26.04.1)의 Docker 29.10.1에서 수업의 컨테이너로 돌립니다. 돌려 보았습니다(아래 "ROS 2 환경" 절) |
| 파이썬 환경 | uv, 강의 예제(vol3)와 같은 pyproject | uv 0.13.10. CPython 3.14.10과 3.15.2에서 모두 돌렸고 출력이 같았습니다. 컨테이너의 파이썬은 3.14.4이고 거기에는 uv가 없습니다. `pyproject.toml`이 어느 판을 요구할지는 아래 "파이썬 판" 절의 제안에 달려 있습니다 |
| 시뮬레이터 | MuJoCo 3.17.0 (ROS 는 쓰지 않는다) | MuJoCo 4.0.1. 수업의 컨테이너 이미지에는 3.17.0이 들어 있습니다. ROS 2 Lyrical을 씁니다(학습자의 결정, 2026-12-01). 예시문과 다릅니다 |
| 주요 라이브러리 | numpy 2.5.4, matplotlib 3.11.2, scipy 1.18.1 | numpy 2.5.5(컨테이너는 2.3.5), mujoco-menagerie 2026.11.4. matplotlib과 scipy는 아직 쓰지 않습니다. 개발 도구는 pytest 9.2.0(컨테이너는 9.0.2)과 ruff 0.17.6입니다 |
| 모델 파일 | MJCF (MuJoCo 3.17 문법) | MJCF. `scenes/desk_v0.xml`이 SO-101 모델(`robotstudio_so101`의 `so101.xml`)을 붙여 읽습니다. MuJoCo 4.0.1과 3.17.0에서, Windows와 컨테이너에서 읽혔습니다 |
| 코드 작성 | [과정에서 정한 AI 코딩 에이전트] | ____ |
| 저장소 | GitHub, 팀마다 하나 | ____ |

## 예시문과 다른 선택: ROS 2

5일차 교안 22쪽의 예시문은 시뮬레이터 줄에 "ROS 는 쓰지 않는다"고 적습니다. 학습자는 2026-12-01에 ROS 2를 쓰기로 정했습니다. 이 표는 "세 팀 공통"의 환경이므로, 다른 선택을 하려면 강사의 동의가 필요합니다. 강사의 동의는 2026-12-01에 받았습니다. ROS 2 없이 도는 부분(코어, 테스트, 확인 코드)은 예시문의 환경에서도 그대로 돕니다. 설계는 [architecture.md](architecture.md)에 있고, 처음 세 걸음은 컨테이너에서 돌려 보았습니다.

## 두 열이 다른 까닭

- 5일차 교안 22쪽의 아래 줄은 "숫자는 설명용 가상의 값"이라고 적습니다. 그 숫자는 교재 원고 1장이 예제를 돌린 판(MuJoCo 3.17.0, NumPy 2.5.4, matplotlib 3.11.2, SciPy 1.18.1)과 같습니다. 원고의 파이썬은 3.12.10입니다.
- 수업 코드 저장소의 `pyproject.toml`과 `uv.lock`은 Python 3.14 이상, MuJoCo 4.0.1, numpy 2.5.5, matplotlib 3.11.2, scipy 1.18.1입니다. 4일차 교안 15쪽도 확인 코드를 MuJoCo 4.0.1에서 돌렸다고 적습니다.
- 이 저장소(robo-cleaner)의 `pyproject.toml`은 MuJoCo 4.0.1 이상, numpy 2.5.5 이상, mujoco-menagerie 2026.11.4 이상을 적습니다. `uv.lock`이 잠근 판은 MuJoCo 4.0.1, numpy 2.5.5, mujoco-menagerie 2026.11.4입니다.
- mujoco-menagerie는 학습자가 2026-11-30에 더한 패키지입니다. 로봇 모델을 처음 쓸 때 내려받는 패키지이고, 판 번호가 모델을 고정합니다([platform.md](platform.md) 1절).
- 과정의 표가 MuJoCo 3.17이어도 지금 코드는 돕니다. 2026-12-01에 MuJoCo 3.17.0이 든 수업의 컨테이너에서 돌려 보았습니다(아래 "ROS 2 환경" 절).

## 파이썬 판: 3.14로 낮추는 제안

**학습자가 동의해야 하는 변경입니다.** 2026-12-01 아침까지 학습자의 저장소는 Python 3.15 이상을 요구했습니다. 이 초안은 아래 세 파일을 바꾸자고 제안합니다.

| 파일 | 지금(학습자의 저장소) | 제안 |
| --- | --- | --- |
| `.python-version` | `3.15` | `3.14` |
| `pyproject.toml` | `requires-python = ">=3.15"` | `requires-python = ">=3.14"` |
| `uv.lock` | 3.15용으로 잠금 | `uv lock`으로 다시 잠금. 패키지의 판은 그대로이고 3.14용 휠 줄이 더해집니다 |

- 까닭. ROS 2 노드는 컨테이너의 파이썬으로 돕니다. 그 파이썬은 3.14.4입니다(2026-12-01에 컨테이너에서 확인했고, 교재 원고 5장도 그렇게 적습니다). 노드와 개발 PC의 테스트가 같은 코어를 쓰므로, 개발 PC에서도 3.14로 돌려야 3.15에서만 되는 코드가 섞이지 않습니다.
- 확인한 것. 같은 저장소를 CPython 3.14.10(낮춘 것)과 3.15.2(그대로)에서 돌렸습니다. `uv run robo-cleaner`, pytest, 확인 코드, 측정, 집기 시험, 그림, ruff까지 표준 출력이 두 환경에서 글자까지 같았습니다. 다른 곳은 pytest가 찍는 걸린 시간뿐입니다([platform.md](platform.md) 2절). 코어와 노드를 더한 뒤(2026-12-01 오후)에도 두 환경에서 pytest가 23 passed였습니다.
- 컨테이너가 보여 준 것, 첫째. 지금 코드는 컨테이너의 3.14.4에서 그대로 돕니다. pytest 23 passed, 확인 코드의 PASS 37줄, 측정, 집기 시험 다섯 번, 노드 둘이 모두 돌았습니다.
- 컨테이너가 보여 준 것, 둘째. 컨테이너는 `pyproject.toml`을 읽지 않습니다. uv도 가상 환경도 없이 `python3`와 `PYTHONPATH`로 코어를 부릅니다. 그래서 `requires-python`이 3.15여도 컨테이너에서 막히는 것은 없습니다. 탈이 나는 때는 3.15에서만 되는 문법이나 함수가 코어에 들어갈 때입니다. 개발 PC의 테스트를 3.15로만 돌리면 그것을 놓칩니다.
- 컨테이너가 보여 준 것, 셋째. `ruff format`은 3.14와 3.15 어느 설정에서도 노드 파일의 `except (A, B):`를 괄호 없는 `except A, B:`로 고쳤습니다. 이 꼴은 컨테이너의 3.14.4와 개발 PC의 3.14.10, 3.15.2에서 돌았습니다. 더 낮은 판의 파이썬에서는 돌려 보지 않았습니다.
- 동의하지 않을 때. 세 파일을 그대로 두면 개발 PC의 테스트는 3.15로 돕니다. 그때는 컨테이너 안에서도 테스트를 돌려 3.14에서 되는지 봅니다. 명령은 `python3 -m pytest -q tests`이고 2026-12-01에 23 passed였습니다. 코어의 테스트는 `mujoco`가 있는 이미지에서 돕니다. 기본 이미지에는 pytest 9.0.2만 있고 `mujoco`가 없습니다.

## ROS 2 환경

**2026-12-01에 개발 PC에서 돌려 본 것입니다.** 앞 판은 개발 PC에 Docker와 ROS 2가 없다고 적었습니다. Docker는 WSL 안에 있었고, 학습자가 알려 준 명령으로 수업의 컨테이너가 열렸습니다. Windows의 PowerShell과 Git Bash에는 `docker` 명령이 없습니다. 아래 값은 컨테이너 안에서 명령을 돌려 읽은 것입니다.

| 항목 | 값 | 어떻게 보았나 |
| --- | --- | --- |
| WSL | WSL 2, Ubuntu 26.04.1 LTS | WSL의 `/etc/os-release` |
| Docker | 29.10.1. WSL 안에 있습니다 | `docker version` |
| 배포판 | ROS 2 Lyrical. 컨테이너도 Ubuntu 26.04.1입니다 | 컨테이너의 `$ROS_DISTRO`와 `/etc/os-release` |
| 통신 미들웨어 | `rmw_fastrtps_cpp` | 수업의 `b03_env_check.sh` |
| 컨테이너의 파이썬과 NumPy | 3.14.4, NumPy 2.3.5 | `python3 --version`, `numpy.__version__` |
| 기본 이미지 | `python-book-ros:lyrical`. 3.34 GB. 학습자가 2026-11-19에 만든 것입니다. ROS 2 패키지 199개. cv_bridge 4.1.0, vision_msgs 4.2.0, OpenCV 4.10.0, SciPy 1.16.3, pytest 9.0.2가 들어 있습니다. `mujoco`, pip, uv는 없습니다 | `docker images`, 컨테이너 안의 `import`와 `ros2 pkg xml` |
| MuJoCo를 얹은 이미지 | `python-book-ros:lyrical-sys`. 3.76 GB. 2026-12-01에 수업 저장소의 `ros/Dockerfile.sys` 사본으로 만들었고 35초 걸렸습니다. ROS 2 패키지 200개. MuJoCo 3.17.0, control_msgs 6.10.0, pip 25.1.1이 더해지고 `MUJOCO_GL=osmesa`가 걸립니다. `mujoco-menagerie`는 없습니다 | `docker build`의 기록, 컨테이너 안의 명령 |
| 띄우는 명령 | WSL의 셸에서 저장소 맨 위로 간 뒤 `docker run -it --rm -v "${PWD}:/src" -w /src python-book-ros:lyrical-sys`. 수업 판은 `--network none`을 더합니다 | 수업 저장소의 `docker-run.sh`, `src/05-ros2-basics/b02_docker_run_windows.ps1` |

Windows의 `C:` 드라이브는 WSL에서 `/mnt/c`입니다. 이 초안의 실행은 터미널 없이 했습니다. `-it`를 빼고 명령 끝에 `bash <스크립트>`를 붙였습니다. 학습자는 같은 날 저녁에 `-it`를 붙여 컨테이너에 들어가 확인 코드와 두 확인 스크립트를 쳤고, 결과가 같았습니다. 컨테이너에서 돌린 명령과 출력은 [architecture.md](architecture.md)의 "컨테이너에서 실행한 명령"에 있습니다.

### `--network none`이 하는 일

수업의 `b02_docker_run_windows.ps1`은 이 옵션을 "강의실에서 옆자리 노드가 내 목록에 섞이지 않게" 붙인다고 적습니다. 다섯 가지로 돌려 보았습니다. 한 노드가 토픽을 내고 다른 쪽에서 `ros2 topic list`와 `ros2 topic echo --once`로 받아 보는 시험입니다.

| 경우 | 받는 쪽이 토픽을 보나 |
| --- | --- |
| `--network none`으로 띄운 한 컨테이너 안의 두 프로세스 | 봅니다 |
| 같은 컨테이너에 `docker exec`으로 들어간 둘째 셸 | 봅니다 |
| `--network none`으로 따로 띄운 둘째 컨테이너 | 보지 못합니다 |
| 옵션 없이 띄운 두 컨테이너(`ROS_DOMAIN_ID`가 같음) | 봅니다 |
| 옵션 없이 띄운 두 컨테이너(`ROS_DOMAIN_ID`가 다름) | 보지 못합니다 |

- 옵션 없이 컨테이너를 여럿 열면 한 PC 안에서도 노드가 섞입니다. 옵션 없이 열어 둔 다른 컨테이너가 있으면 그 노드도 함께 보입니다.
- 그래서 이 프로젝트의 명령은 `--network none`을 붙입니다. 터미널을 더 쓸 때는 `docker run`을 또 하지 않고 `docker exec -it <이름> bash`로 같은 컨테이너에 들어갑니다(5장 19차시).
- 이 옵션을 붙이면 컨테이너에서 인터넷이 되지 않습니다. 모델 받기처럼 네트워크가 필요한 일은 Windows에서 합니다.

### MuJoCo의 판: 두 이미지에서 돌려 본 결과

수업의 이미지는 MuJoCo 3.17.0이고 이 저장소는 4.0.1입니다. 어느 쪽에 맞출지는 학습자가 정합니다. 정하는 데 쓸 수 있게 두 가지를 모두 돌려 보았습니다. 오른쪽 열은 시험용으로 만든 이미지입니다. 시험이 끝난 뒤 지웠습니다.

| | 수업의 이미지 `python-book-ros:lyrical-sys` | MuJoCo 4.0.1을 얹은 시험 이미지 |
| --- | --- | --- |
| 만드는 법 | `ros/Dockerfile.sys` 그대로 | `lyrical-sys` 위에서 MuJoCo 3.17.0을 지우고 `mujoco==4.0.1`과 `mujoco-menagerie==2026.11.4`를 깝니다. NumPy는 그대로 둡니다 |
| 판(`python3 -c` 한 줄의 출력) | `3.14.4 3.17.0 2.3.5` | `3.14.4 4.0.1 2.3.5` |
| pytest | 23 passed | 23 passed |
| `check_scene.py` | `5 0.5`와 PASS 37줄. 개발 PC의 출력과 마지막 줄(판)만 다릅니다 | 개발 PC의 출력과 글자까지 같습니다 |
| `measure_arm.py` | 첫 줄(판)만 다릅니다 | 글자까지 같습니다 |
| 집기 시험 다섯 번 | 모두 PASS. 한 숫자가 다릅니다. `block_red_1`이 수납장 가운데에서 3 mm에 멈췄습니다(개발 PC는 4 mm) | 모두 PASS. 다섯 번 모두 글자까지 같습니다 |
| `describe_arm.py`, `fetch_model.py` | 돌지 않습니다. `mujoco_menagerie`가 없어서 `ModuleNotFoundError`로 끝납니다 | 돕니다. `describe_arm.py`의 출력이 같습니다 |
| 그림(`render_scene.py`) | 두 장이 그려집니다 | 두 장이 그려집니다 |
| `ros2/check_step2.sh`, `ros2/check_step3.sh` | 끝의 확인 줄 3개와 11개가 모두 PASS | 끝의 확인 줄 3개와 11개가 모두 PASS |

**한 번에 올리면 깨집니다.** `lyrical-sys` 위에서 `pip3 install mujoco==4.0.1`만 하면 설치는 끝나지만 `import mujoco`가 `ImportError`를 냅니다. 오류 글은 `mujoco-core`의 바인딩이 없거나 깨졌다고 적습니다. pip의 기록을 보면 3.17.0은 패키지 하나이고, 4.0.1은 `mujoco`, `mujoco-core`, `mujoco-studio`로 나뉘어 있습니다. 옛 패키지를 먼저 지우고 깔면 됩니다. 시험 이미지의 Dockerfile은 아래 두 명령이었습니다.

```text
FROM python-book-ros:lyrical-sys
RUN pip3 uninstall --break-system-packages -y mujoco \
    && pip3 install --break-system-packages --no-cache-dir mujoco==4.0.1 mujoco-menagerie==2026.11.4 \
        "numpy==$(python3 -c 'import numpy; print(numpy.__version__)')"
```

**판만의 차이는 아닙니다.** 집기 시험의 두 숫자(쥔 채 미끄러진 거리, 수납장 가운데에서 멈춘 거리)를 네 환경에서 견주었습니다. 같은 3.17.0이어도 Windows와 컨테이너의 숫자가 달랐습니다. 4.0.1에서는 Windows와 컨테이너가 같았습니다. Windows의 3.17.0은 앞 단계가 2026-12-01 아침에 맞춰 돌린 환경입니다(CPython 3.14.10, numpy 2.3.5).

| 블록 | Windows 4.0.1 | 컨테이너 4.0.1 | 컨테이너 3.17.0 | Windows 3.17.0 |
| --- | --- | --- | --- | --- |
| `block_red_0` | 1.1 mm, 9 mm | 1.1 mm, 9 mm | 1.1 mm, 9 mm | 1.1 mm, 9 mm |
| `block_red_1` | 0.5 mm, 4 mm | 0.5 mm, 4 mm | 0.5 mm, 3 mm | 0.4 mm, 4 mm |
| `block_green_0` | 0.4 mm, 3 mm | 0.4 mm, 3 mm | 0.4 mm, 3 mm | 0.5 mm, 3 mm |
| `block_green_1` | 1.2 mm, 7 mm | 1.2 mm, 7 mm | 1.2 mm, 7 mm | 1.2 mm, 2 mm |
| `block_blue_0` | 2.5 mm, 8 mm | 2.5 mm, 8 mm | 2.5 mm, 8 mm | 2.5 mm, 8 mm |

**권고.** 급한 결정은 아닙니다. 수업의 이미지(3.17.0)에서 모든 확인이 통과하고, 다른 곳은 집기 시험의 숫자 하나와 `mujoco_menagerie`가 없다는 것뿐입니다. 숫자를 개발 PC와 맞추고 싶어지면 그때 4.0.1 이미지를 따로 만드는 쪽(위의 두 명령)을 권합니다. 까닭은 셋입니다. 출력이 개발 PC와 글자까지 같아집니다. `describe_arm.py`와 `fetch_model.py`가 컨테이너에서도 돕니다. 수업의 이미지는 그대로 남습니다. 치르는 값은 이미지 하나(`docker images`에 3.85 GB로 나오고, `lyrical-sys` 위에 한 층을 얹은 것입니다)와 팀원마다의 빌드 한 번입니다. 저장소를 3.17.0으로 내리는 쪽은 권하지 않습니다. 수업 코드 저장소와 4일차 교안 15쪽이 4.0.1이고, [platform.md](platform.md)의 숫자를 다시 재야 합니다.

### 그 밖에 본 것

- **`ros/Dockerfile.sys`가 수업의 방식입니다.** 컨테이너의 파이썬에 MuJoCo를 넣는 방법을 이 파일이 보여 줍니다. 머리말은 "3권 24장 예제용"이라고 적습니다. 그 이미지를 쓰는 교재 24장은 읽지 못했습니다. 공개된 교재 저장소에는 21장까지만 있습니다(2026-12-01 08:28에 읽음).
- **다른 PC의 이미지는 다를 수 있습니다.** 공개된 교재 저장소의 `ros/Dockerfile`에는 cv-bridge, vision-msgs, OpenCV 줄이 없습니다. 수업 저장소의 것에는 있고, 학습자의 이미지에도 들어 있었습니다. 팀원의 이미지가 예전 파일로 만든 것이면 `vision_msgs`가 없을 수 있습니다. `ros2 interface list | grep vision_msgs`로 봅니다.
- **`pyproject.toml`의 숫자는 컨테이너에 그대로 적용되지 않습니다.** 수업의 방식에서는 노드를 컨테이너의 `python3`로 돌리고, 패키지는 그 이미지에 깔린 것을 씁니다. `uv sync`는 Windows 쪽의 일입니다.
- **모델 폴더.** 컨테이너는 저장소 폴더를 `/src`로 봅니다. Windows에서 `uv run python scripts/fetch_model.py`로 받아 둔 `.menagerie/`를 컨테이너가 고치지 않고 그대로 읽었습니다. 시험 이미지에서는 컨테이너 안에서 받는 것도 해 보았습니다. 네트워크가 있으면 받아졌고, 받은 24개 파일은 Windows에서 받은 것과 바이트가 같았습니다. `--network none`에서는 `FAIL could not fetch ...`와 종료 코드 1이었습니다. 수업의 이미지에는 `mujoco_menagerie`가 없으므로 거기서는 받을 수 없습니다.
- **컨테이너가 저장소에 쓰는 것.** 컨테이너는 root로 돌고 `/src`에 파일을 씁니다. 실행 뒤에 `MUJOCO_LOG.TXT`가 생겼습니다. 장면을 읽을 때 나오는 경고 한 줄이 쌓이는 파일입니다. 파이썬은 `__pycache__` 폴더를, pytest는 `.pytest_cache` 폴더를 만듭니다. 셋 다 `.gitignore`에 있습니다.
- **셸 스크립트의 줄 끝.** 줄 끝이 CRLF인 스크립트는 컨테이너의 bash가 읽지 못했습니다. `.gitattributes`가 `*.sh`를 LF로 둡니다([architecture.md](architecture.md)의 "저장소 배치").
- **시간.** 컨테이너에서 장면을 읽는 데 0.27초, `mj_step` 200번에 0.004초, 640×480 컬러 한 장에 0.10초쯤 걸렸습니다. 저장소의 코드에는 없는 측정입니다.

## 검토

교안의 검토 방법입니다(5일차 교안 11쪽).

> 버전 숫자가 같은가

팀원 모두의 PC에서 아래 명령의 출력이 같은지 봅니다. 2026-12-01의 출력은 3.14로 낮춘 환경에서 `3.14.10 4.0.1 2.5.5`, 그대로 둔 환경에서 `3.15.2 4.0.1 2.5.5`였습니다. 이 명령의 꼴은 모범 저장소 multi-product-pick-and-place의 README를 따랐습니다.

```bash
uv run python -c "import sys, mujoco, numpy; print(sys.version.split()[0], mujoco.__version__, numpy.__version__)"
```

컨테이너에서는 `uv run python` 자리에 `python3`를 씁니다. 수업의 이미지 `python-book-ros:lyrical-sys`에서 `3.14.4 3.17.0 2.3.5`를, MuJoCo 4.0.1을 얹은 시험 이미지에서 `3.14.4 4.0.1 2.3.5`를 찍었습니다.

## 왜 설계 초기에 적어 두나

5일차 교안 22쪽의 설명입니다.

> 모델 파일 문법, 함수의 입력·출력 형식, 테스트 실행 방법이 모두 이 환경을 따른다. 에이전트에게 일을 맡길 때도 이 표를 함께 준다.
