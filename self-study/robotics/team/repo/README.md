# robo-cleaner: 책상 정리 로봇팔

**초안입니다.** 2026-11-30에 학습자의 프로젝트 구상을 바탕으로 AI 도구가 썼고, 2026-12-01에 학습자의 두 결정(ROS 2를 쓴다, 플랫폼은 MuJoCo Menagerie의 SO-101이다)에 맞춰 고쳤습니다. 같은 날 오후에 ROS 2의 처음 세 걸음을 수업의 컨테이너에서 돌려 보고 그 결과를 더했습니다. 팀프로젝트 1일차부터 5일차까지의 산출물을 이 프로젝트(robo-cleaner)에 맞춰 미리 써 둔 것입니다. 팀이 읽으며 고칩니다. 밑줄(____)은 팀만 아는 내용이라 비워 둔 자리입니다.

## 무엇을 만드나

책상 위에 놓인 로봇팔이 흩어진 물건을 종류별 수납장에 집어 넣습니다.

MuJoCo로 시뮬레이션합니다.

팔은 MuJoCo Menagerie의 SO-101이고, 프로그램은 ROS 2 노드로 나눕니다. 둘 다 학습자가 2026-12-01에 정했습니다.

학습자가 구상한 여러 단계 가운데 1단계입니다.

## 이 초안이 정한 범위

1단계(책상 위 팔의 집고 놓기)만 끝까지 풀어 썼습니다. 바퀴, 신발장, 심부름, 빨래는 [docs/roadmap.md](docs/roadmap.md)에 윤곽으로 두었고, 1단계의 설계가 그 단계들을 막지 않게 인터페이스를 골랐습니다. 이유는 셋입니다. 수업이 아직 집게와 주행을 다루지 않았고, 교안이 한 가지 작업의 숫자를 요구하며, 학습자에게 시간이 적습니다. 이 범위는 학습자가 바꿀 수 있습니다. 학습자는 2026-11-30에 차터의 범위를 0부터 5까지의 묶음으로 고쳤습니다. 요구사항 명세부터 뒤의 문서는 아직 묶음 0과 1만 다룹니다.

MuJoCo + ROS 2 를 사용합니다. 시스템을 ROS 2 노드로 나눈 설계를 [docs/architecture.md](docs/architecture.md)에 두었습니다. 그 설계의 처음 세 걸음은 2026-12-01에 수업의 컨테이너에서 실행했습니다. 노드 둘(`simulator`, `arm`의 첫 판)이 돌고, 나머지는 아직 설계입니다. 5일차 교안 22쪽의 예시 환경은 ROS를 쓰지 않습니다. 이 선택에는 강사의 동의를 받았습니다(2026-12-01).

## 정한 것과 정할 것

- 학습자가 2026-12-01에 정한 것: ROS 2를 씁니다. 플랫폼은 MuJoCo Menagerie의 SO-101입니다.
- 강사의 동의를 받은 것(2026-12-01): ROS 2를 씁니다.
- 강사에게 물을 것: 과정의 개발 환경 표, 5일차 문서의 D 번호.
- 학습자가 정할 것: 파이썬을 3.14로 낮추는 제안과 컨테이너의 MuJoCo 판([docs/env.md](docs/env.md)), 모델 파일을 커밋할지([docs/platform.md](docs/platform.md) 4절), 차터의 묶음 1에서 종류를 무엇으로 나눌지([docs/requirements.md](docs/requirements.md)).

## 폴더

1일차 교안 15쪽의 뼈대를 따랐습니다.

| 폴더 | 들어 있는 것 |
| --- | --- |
| `scenes/` | MuJoCo 장면 XML. `desk_v0.xml`(4일차 장면 v0). 팔은 `.menagerie/`에 받은 SO-101 모델을 붙여 읽습니다 |
| `src/` | 로봇 프로그램. 패키지 `robo_cleaner`(인사말을 찍는 `main()`과 시뮬레이션 코어 `simulation.py`)와 판정 함수 `judge.py`가 있습니다. `judge.py`는 3일차 교안이 `src/judge.py`로 내라고 해서 패키지 옆에 한 파일로 두었습니다 |
| `tests/` | 테스트. `test_judge.py`(3일차 판정 테스트 9개), `test_simulation.py`(코어의 테스트 14개. 모델을 받은 뒤에 돕니다) |
| `docs/` | 산출물 문서 |
| `logs/` | 실행 기록(05 스테이지부터). 지금은 비어 있습니다 |
| `scripts/` | 확인 코드. 교안의 뼈대에는 없는 폴더이고, 두 모범 저장소가 확인 코드를 이 이름의 폴더에 둔 것을 따랐습니다. `fetch_model.py`(모델 받기), `check_scene.py`(장면 확인), `describe_arm.py`(팔의 사실), `measure_arm.py`(닿는 범위, 짐, 속도), `pick_place.py`(집기 시험), `render_scene.py`(그림), `so101_tools.py`(함께 쓰는 도구), `lockstep_replay.py`(두 노드의 계산을 한 프로세스에서), `check_reach.py`(기구 설계서의 닿아야 할 곳 계산) |
| `ros2/` | ROS 2 쪽. 교안의 뼈대에는 없는 폴더입니다. `nodes/`(노드 파일), `robo_cleaner_launch.py`(launch 파일), `build_ws.sh`(컨테이너 안에서 패키지 빌드), `check_step2.sh`와 `check_step3.sh`(증거를 찍는 스크립트). 수업의 컨테이너에서만 돕니다 |
| `.menagerie/` | 받은 로봇 모델. 커밋하지 않습니다(`.gitignore`). `scripts/fetch_model.py`가 채웁니다 |

* 프로젝트 이름은 robo-cleaner이고 Python 3.14 이상, MuJoCo 4.0.1 이상, mujoco-menagerie 2026.11.4 이상, numpy 2.5.5 이상을 씁니다. Python 3.14는 2026-12-01의 제안이고 학습자가 동의해야 합니다([docs/env.md](docs/env.md)).
* 개발 도구는 pytest와 ruff입니다.
* 린트 규칙은 `pyproject.toml`의 `[tool.ruff.lint]`에 있습니다.
* 테스트가 `src/judge.py`를 찾도록 `[tool.pytest.ini_options]`에 `pythonpath = ["src"]`를 두었습니다.

## 문서와 일차

| 일차 | 교안이 내라는 것 | 이 저장소의 파일 |
| --- | --- | --- |
| 1 | docs/charter.md, docs/register.md, 저장소 주소 | [charter.md](docs/charter.md), [register.md](docs/register.md). 저장소 주소는 register.md의 맨 아래 |
| 2 | docs/problem.md | [problem.md](docs/problem.md) |
| 3 | docs/requirements.md, tests/test_judge.py, src/judge.py | [requirements.md](docs/requirements.md), `tests/test_judge.py`, `src/judge.py` |
| 4 | docs/scene.md, scenes/*.xml과 스크린샷, docs/architecture.md | [scene.md](docs/scene.md), `scenes/desk_v0.xml`, `docs/img/scene_v0.png`, [architecture.md](docs/architecture.md) |
| 5 | docs/functions.md, docs/concept.md, docs/env.md, docs/register.md | [functions.md](docs/functions.md), [concept.md](docs/concept.md), [env.md](docs/env.md), register.md |
| 6 | docs/mechanism.md, models/ 모델 파일, 확인 그림, docs/scene.md 갱신 | [mechanism.md](docs/mechanism.md), `scripts/check_reach.py`, `docs/img/reach_v1.svg`, [scene.md](docs/scene.md). `models/`는 없습니다. Menagerie의 모델을 그대로 씁니다(mechanism.md의 "결정") |

교안에 없는 문서가 둘 있습니다. [platform.md](docs/platform.md)는 팔(SO-101)의 사실과 측정을 모은 문서이고, [roadmap.md](docs/roadmap.md)는 뒤 단계의 윤곽입니다.

## 문제에서 개념까지 이어지는 줄

문서들은 번호로 이어집니다. 요구사항은 R, 확인 테스트는 T, 인터페이스는 원 번호, 안전 개념은 S, 기능은 F입니다. 한 줄을 고치면 같은 줄의 다른 칸도 봅니다.

| D01 문제 정의서의 말 | D03 요구사항 | 확인 테스트 | D06 인터페이스 | D08 안전 개념 | 기능 | 개념 설계의 기준 |
| --- | --- | --- | --- | --- | --- | --- |
| "종류에 맞는 수납장에" | R-01 | T-01, T-02 | ①, ②, ③, ⑥, ⑧ | | F-01, F-02, F-04, F-06, F-07 | 기준으로 썼습니다 |
| "떨어뜨리지 않고" | R-02 | T-03 | ⑧ | S-02 | F-04, F-05, F-07 | |
| "2분 안에" | R-03 | T-04 | ③, ⑧ | S-04 | F-03, F-05 | 기준으로 썼습니다 |
| (실패해도 판을 끝냄) | R-04 | T-05 | ④, ⑦ | | F-08 | |
| (안전) | R-05 | T-06 | ⑤, ⑦ | S-01, S-03 | F-09 | 기준으로 썼습니다 |
| (여러 판의 기록) | R-06 | T-07 | ⑨ | | F-10 | |
| "그대로 둡니다" | R-07 | T-08 | ②, ⑧ | S-05 | F-01, F-02, F-07 | |

괄호 안의 말은 문제 정의서에 글자 그대로는 없는 것입니다. 개념 설계는 R-01, R-03, R-05로 형태 후보 셋을 비교했고, 책상 위에 고정한 SO-101(관절 5개와 집게)을 골랐습니다. 인터페이스 ①~⑨는 architecture.md에서 ROS 2의 토픽, 서비스, 액션으로 이어집니다.

## 처음 한 번

```bash
git clone https://github.com/Kwangseok-Won/robo-cleaner.git
cd robo-cleaner
uv sync
uv run python scripts/fetch_model.py
uv run robo-cleaner
uv run pytest -q tests
uv run python scripts/check_scene.py
uv run ruff check .
uv run python -m mujoco.viewer --mjcf=scenes/desk_v0.xml
```

`uv sync`부터 `uv run ruff check .`까지는 2026-12-01에 Windows 11, MuJoCo 4.0.1에서 돌려 보았습니다(`git clone`은 빼고, 폴더를 복사해서 했습니다). 파이썬은 CPython 3.14.10과 3.15.2 두 가지로 했고 출력이 같았습니다.

`fetch_model.py`는 모델(묶음 4 MB)을 `.menagerie/`에 받고 PASS 세 줄을 찍었습니다. 네트워크가 필요한 것은 `uv sync`와 이 줄뿐입니다. `uv run robo-cleaner`는 `Hello from robo-cleaner!`를 찍었고, pytest는 23 passed였고(판정 9개와 코어 14개), 확인 코드는 첫 줄 `5 0.5`와 PASS 37줄이었고, ruff는 `All checks passed!`였습니다. 마지막 줄의 뷰어는 열어 보지 않았습니다.

맥에서는 `python` 자리에 `mjpython`을 씁니다(1일차 교안 15쪽).

## 컨테이너에서(ROS 2)

수업의 ROS 2 컨테이너에서 하는 일입니다. 개발 PC의 Docker는 WSL 안에 있으므로 WSL의 셸에서 칩니다. 첫 줄은 저장소 맨 위에서, 나머지는 컨테이너 안에서 칩니다. 이미지 `python-book-ros:lyrical-sys`를 만드는 법과 `--network none`의 뜻은 [docs/env.md](docs/env.md)에 있습니다.

```bash
docker run -it --rm --network none -v "${PWD}:/src" -w /src python-book-ros:lyrical-sys
python3 scripts/check_scene.py
python3 -m pytest -q tests
bash ros2/check_step2.sh
bash ros2/check_step3.sh
```

2026-12-01에 돌려 보았습니다. 확인 코드는 `5 0.5`와 PASS 37줄, pytest는 23 passed, 두 스크립트는 끝의 확인 줄 3개와 11개가 모두 PASS였습니다. 실행은 터미널 없이 스크립트로 했고, 명령마다의 출력은 [docs/architecture.md](docs/architecture.md)의 "컨테이너에서 실행한 명령"에 있습니다. 같은 날 저녁에 학습자가 `-it`를 붙여 컨테이너에 들어가 확인 코드와 두 스크립트를 한 줄씩 쳤고, 결과가 같았습니다. `check_step3.sh`는 PASS를 모두 12줄 찍습니다. 한 프로세스로 다시 돌린 것의 1줄과 끝의 확인 줄 11개입니다. 모델(`.menagerie/`)은 Windows에서 먼저 받아 둡니다.

## 아직 없는 것

- 프로젝트의 제어기가 없습니다. 인식, 상태 기계, 이동은 04 Development 스테이지의 일입니다. `scripts/pick_place.py`는 집게와 장면을 시험하는 대본이고 제어기로 쓸 것은 못 됩니다.
- ROS 2 노드는 둘뿐입니다. `simulator`와 `arm`의 첫 판이 수업의 컨테이너에서 돕니다([docs/architecture.md](docs/architecture.md)의 "처음 세 걸음"). `MoveArm` 액션과 인식, 상태 기계, 판정, 기록의 노드는 없습니다.
- D04(요구사항 추적표)와 D05(계획·WBS·위험 목록)는 쓰지 않았습니다. 1일차 교안 3쪽은 둘을 5일차 몫으로 적었지만, 5일차 교안 3쪽과 5일차 교안 8쪽은 위험 목록을 8일차에, 시험 목록과 상세 WBS를 9일차에 둡니다.
- 모듈 관계도(`docs/img/modules_d06.svg`)와 기능 블록도(`docs/img/function_blocks.svg`)는 2026-12-02에 SVG로 그렸습니다. 교안의 요청 예는 png 파일을 말합니다.
- `models/` 폴더가 없습니다. 6일차 교안은 모델 파일을 내라고 하지만, 이 저장소는 Menagerie의 SO-101을 그대로 씁니다([docs/mechanism.md](docs/mechanism.md)).
- 뷰어(`python -m mujoco.viewer`)로 장면을 열어 본 적이 아직 없습니다.
