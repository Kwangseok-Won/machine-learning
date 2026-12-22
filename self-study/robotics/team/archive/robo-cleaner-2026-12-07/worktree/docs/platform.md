# 플랫폼 기록: MuJoCo Menagerie의 SO-101

플랫폼 기록 · 작성 ____(시뮬레이션) · 검토 ____(PM) · 상태 초안 · v0.1 · 파일 scenes/desk_v0.xml, scripts/

**초안입니다.** 2026-12-01에 Claude가 썼습니다. 교안에 이 이름의 양식은 없습니다. 학습자가 2026-12-01에 정한 두 가지(ROS 2를 쓴다, 플랫폼은 MuJoCo Menagerie의 SO-101이다)를 받아, 팔에 관한 사실과 측정을 한곳에 모은 문서입니다. 다른 문서가 팔의 숫자를 적을 때는 이 문서를 출처로 삼습니다. 길이는 m, 질량은 kg, 각도는 rad 또는 도, 힘은 N·m입니다. 실행한 것과 읽기만 한 것, 확인하지 못한 것을 나누어 적었습니다.

## 한눈에

| 항목 | 값 | 어디서 나온 값인가 |
| --- | --- | --- |
| 모델 | `robotstudio_so101`의 `so101.xml` | 패키지 mujoco-menagerie 2026.11.4의 등록부 |
| 관절 | 5개와 집게(gripper) 1개. 이름은 `shoulder_pan`, `shoulder_lift`, `elbow_flex`, `wrist_flex`, `wrist_roll`, `gripper` | `scripts/describe_arm.py` |
| 구동기(actuator) | 위치 제어 6개. kp 998.22, kv 2.731, 힘 한계 ±2.94 N·m | `scripts/describe_arm.py` |
| 팔의 질량 | 0.645 kg(받침 포함) | `scripts/describe_arm.py` |
| 시간 간격 | 0.005 s | `so101.xml`의 option |
| 손끝이 아래를 볼 때 닿는 범위 | 회전축에서 0.098~0.281 m(블록 가운데 높이 셋 모두), 0.103~0.250 m(수납장 위를 지나는 높이). 좌우 110도씩 | `scripts/measure_arm.py` |
| 손끝이 아래를 본 채 오르는 높이 | 책상 위 0.090 m까지 | `scripts/measure_arm.py` |
| 먼 가장자리에서 버티는 짐 | 0.75 kg까지 처짐 1 mm 미만. 1.0 kg에서 12.8 mm 처짐 | `scripts/measure_arm.py` |
| 영역을 가로지르는 시간 | 200도 회전 0.87초, 블록에서 수납장까지 0.61초(계단 명령) | `scripts/measure_arm.py` |
| 블록 하나를 집어 수납장에 넣기 | 다섯 블록 모두 성공. 한 번에 10.4초 | `scripts/pick_place.py` |

회전축은 `shoulder_pan` 관절의 축입니다. 장면에서는 책상 위 (0.0388, 0)에 있습니다.

## 1. 패키지와 모델

### 패키지 mujoco-menagerie

아래는 설치된 패키지의 METADATA, 파이썬 소스 일곱 파일, `registry.json`을 2026-12-01에 읽은 것입니다.

- 판은 2026.11.4입니다. 만든 곳은 Google DeepMind이고 라이선스는 Apache-2.0입니다. 파이썬 3.10.12 이상과 mujoco 3.2.0 이상을 요구합니다. 순수 파이썬 휠 하나(30,259바이트)입니다.
- 패키지 안에는 로봇 모델이 없습니다. 등록부(`registry.json`)만 있습니다. 등록부는 Menagerie 저장소의 커밋 `79a68d43c43bf2a2b281495be4c0fe7759506db2`에서 만든 것이고 모델 72개를 적습니다. 모델마다 폴더의 git tree id(oid), 묶음 파일 이름, 묶음의 sha256과 크기가 있습니다.
- 모델은 처음 쓸 때 받습니다. `mm.get(name)`은 등록부만 읽고, `mm.load(name)`이나 `.path()`, `.model()`, `.spec()`이 묶음을 내려받습니다. 받는 곳은 `https://github.com/google-deepmind/mujoco_menagerie/releases/download/assets/<묶음 이름>`입니다. 받은 묶음의 크기와 sha256이 등록부와 다르면 `ChecksumError`로 멈춥니다. 내려받기는 세 번까지 시도합니다.
- 받은 모델은 캐시(cache) 폴더의 `models/<이름>-<oid 앞 16자>/`에 풀립니다. 그 폴더의 `.complete` 파일이 다 받았다는 표시이고, 파일마다의 sha256을 담습니다. 캐시 폴더의 기본값은 Windows에서 `%LOCALAPPDATA%\mujoco_menagerie\cache`, 리눅스에서 `~/.cache/mujoco_menagerie`, macOS에서 `~/Library/Caches/mujoco_menagerie`입니다.
- 환경 변수 셋이 기본값을 바꿉니다. `MENAGERIE_CACHE_DIR`(캐시 폴더), `MENAGERIE_BASE_URL`(묶음을 받는 주소), `MENAGERIE_ROOT`(받지 않고 쓸 Menagerie 체크아웃)입니다. 코드에서는 `mm.Cache(dir=, base_url=, root=)`로 줍니다.
- 명령줄은 `mujoco-menagerie names | info | path | view | prefetch | verify | prune | clear`입니다. `view`는 MuJoCo 뷰어를 엽니다.
- 판 번호가 모델을 고정합니다. 패키지의 판이 같으면 등록부가 같고, 등록부가 같으면 받는 묶음의 sha256이 같습니다. 이 저장소에서는 `uv.lock`이 패키지의 판과 휠의 sha256을 고정합니다.

PyPI의 프로젝트 페이지(`https://pypi.org/project/mujoco-menagerie/`)는 2026-12-01 07:37에 받았을 때 자바스크립트 확인 화면만 돌려주었습니다. 같은 사이트의 JSON 주소(`https://pypi.org/pypi/mujoco-menagerie/json`)는 읽혔습니다. 거기에 적힌 판, 요약, 만든 곳, 라이선스, 파이썬 요구, 휠의 sha256은 설치된 것과 `uv.lock`의 것과 같습니다. 2026.11.4는 2026-11-27에 올라왔고, 첫 판 2026.9.0은 2026-09-04에 올라왔습니다.

### 모델 robotstudio_so101

아래는 받은 폴더의 파일(XML 셋, README, CHANGELOG, LICENSE)과 Menagerie 저장소의 README(같은 커밋, 2026-12-01 07:37에 받음)를 읽은 것입니다.

- 등록부의 표시 이름은 "The Robot Studio SO101"이고 분류는 arm입니다. Menagerie README의 표는 이 모델을 자유도 6, 라이선스 Apache-2.0으로 적고, 학습자가 준 브라우저 뷰어 주소(`live.mujoco.org`의 `robotstudio_so101/scene.xml`)를 같은 줄에 겁니다.
- 진입점(entry point)은 셋입니다. `so101`(팔만, `so101.xml`), `scene`(팔과 바닥, `scene.xml`, 기본값), `scene_box`(팔과 바닥과 상자 하나, `scene_box.xml`)입니다.
- 폴더는 파일 24개, 17.4 MB입니다. 대부분이 STL 메시 18개입니다. 묶음은 4,043,624바이트입니다.
- 라이선스는 Apache-2.0입니다. 폴더의 LICENSE는 그 전문이고, 모델의 README도 같은 말을 적습니다.
- 만든 곳. 모델의 README는 이 파일이 The Robot Studio의 SO-ARM100 저장소에 있는 `so101_new_calib.xml`에서 나왔다고 적고, 만든 순서 일곱 단계를 적습니다(파일 복사, 숫자 반올림, implicitfast 적분기, 구동기의 힘 범위, 팔과 집게의 충돌 도형, 집게의 접촉 설정, 카메라 받침). 같은 README에 "developed by I2RT Robotics"라는 구절이 있는데 링크 주소가 없고 위의 설명과 맞지 않습니다. 그 구절은 믿지 않았습니다. 교재 원고 6.9절은 SO-101을 RobotStudio가 Hugging Face와 함께 설계한 오픈 소스 팔이라고 적습니다.
- CHANGELOG에는 세 줄이 있습니다. 2025-12-18 첫 공개, 2026-09-18 손목 카메라 기판 추가, 2026-09-27 `wrist_roll` 범위의 위쪽 끝 수정입니다.
- README의 넷째 단계는 구동기에 기본 힘 범위를 쓴다고 적는데, 파일에는 `forcerange="-2.94 2.94"`가 있습니다. 실제로 읽힌 값은 파일의 것입니다.

### MuJoCo가 읽은 값

`uv run python scripts/describe_arm.py`의 출력입니다. MuJoCo 4.0.1에서 2026-12-01에 돌렸습니다.

| 관절 | 종류 | 범위(rad) | 범위(도) | 부모 몸체 |
| --- | --- | --- | --- | --- |
| `shoulder_pan` | hinge | -1.91986 ~ 1.91986 | -110.00 ~ 110.00 | base |
| `shoulder_lift` | hinge | -1.74533 ~ 1.74533 | -100.00 ~ 100.00 | shoulder |
| `elbow_flex` | hinge | -1.69000 ~ 1.69000 | -96.83 ~ 96.83 | upper_arm |
| `wrist_flex` | hinge | -1.65806 ~ 1.65806 | -95.00 ~ 95.00 | lower_arm |
| `wrist_roll` | hinge | -2.74385 ~ 2.84121 | -157.21 ~ 162.79 | wrist |
| `gripper` | hinge | -0.17453 ~ 1.74533 | -10.00 ~ 100.00 | gripper |

- 모든 관절의 감쇠(damping)는 0.6, 마찰 손실(frictionloss)은 0.052, 전기자 관성(armature)은 0.028입니다.
- 구동기는 여섯 개 모두 위치 제어(position)입니다. kp 998.22, kv 2.731이고 힘 한계는 ±2.94 N·m입니다. 제어 범위는 관절 범위와 같습니다. 구동기의 이름은 관절의 이름과 같습니다.
- 옵션은 시간 간격 0.005 s, implicitfast 적분기, 타원 마찰 원뿔(elliptic), impratio 10, iterations 10, ls_iterations 20입니다.
- 몸체의 질량은 base 0.147, shoulder 0.100, upper_arm 0.103, lower_arm 0.104, wrist 0.079, gripper 0.087, camera_mount 0.0134, moving_jaw_so101_v1 0.012 kg이고 합은 0.6454 kg입니다.
- site는 `baseframe`(받침의 원점)과 `gripperframe`(두 턱 사이)입니다. 카메라는 `wrist_cam` 하나이고 세로 시야각은 61도입니다. `so101.xml`에는 키프레임이 없습니다. `scene_box.xml`에 `pickup` 하나가 있습니다.
- 모든 관절이 0인 자세에서 팔은 앞으로 뻗어 있고 `gripperframe`은 받침 원점에서 (0.3914, -0.0010, 0.2463)에 있습니다. 회전축은 받침 원점보다 0.0388 m 앞에 있고, `shoulder_lift` 축은 받침 원점에서 0.1166 m 위에 있습니다.
- 위팔은 0.1160 m, 아래팔은 0.1350 m, `wrist_flex` 축에서 `gripperframe`까지는 턱 방향으로 0.1592 m입니다. 합은 0.4102 m입니다.
- `shoulder_lift`, `elbow_flex`, `wrist_flex`의 축은 서로 나란합니다. 그래서 팔은 세로 평면 하나 안에서 굽고, `shoulder_pan`이 그 평면을 돌립니다. 손끝이 똑바로 아래를 보는 조건은 세 각의 합이 90도인 것입니다.
- 받침에는 충돌 도형이 없습니다. 받침의 메시는 회전축에서 0.0744 m까지 뻗고, 가장 낮은 점은 원점보다 0.0024 m 아래입니다.

**집게.** 턱 하나는 `gripper` 몸체에 붙어 움직이지 않고(고정 턱), 다른 하나(`moving_jaw_so101_v1`)가 `gripper` 관절로 돕니다. 평행 집게와 달리 가위처럼 벌어집니다. `gripperframe`은 고정 턱의 안쪽 면에서 0.020 m 떨어져 있습니다. 폭 4 cm인 물건을 고정 턱에 대면 그 가운데가 `gripperframe`입니다.

| `gripper` 각도(도) | 두 턱 끝 사이(mm) | 움직이는 턱 끝이 고정 턱 면에서 벌어진 거리(mm) | 턱 방향으로 앞선 거리(mm) |
| --- | --- | --- | --- |
| -10 | 4.1 | 2.8 | -0.1 |
| 0 | 16.3 | 16.2 | 3.2 |
| 20 | 43.7 | 43.6 | 2.6 |
| 30 | 57.1 | 56.8 | -1.3 |
| 40 | 70.0 | 69.1 | -7.3 |
| 60 | 94.2 | 89.7 | -25.4 |
| 100 | 133.4 | 107.1 | -76.5 |

표의 뒤 두 열은 고정 턱의 받침을 기준으로 잰 값입니다. 받침은 `gripperframe` 옆에 있는 고정 턱 안쪽 면의 작은 도형(`fixed_jaw_box4`)입니다. 고정 턱의 끝은 그 받침보다 2.8 mm 앞에 있습니다(확인 단계가 2026-12-01에 같은 모델에서 잰 값이고 `describe_arm.py`의 출력에는 없습니다).

가장 넓게 벌리면 두 턱 끝은 133.4 mm 떨어집니다. 그때 움직이는 턱의 끝은 고정 턱의 받침보다 76.5 mm 뒤에 있습니다(마지막 열의 음수). 고정 턱의 끝에서 재면 79.3 mm 뒤입니다. 움직이는 턱의 끝이 받침과 나란한 것은 20도와 30도 사이이고(마지막 열이 0을 지나는 곳), 그때의 틈은 44~57 mm입니다. 집기 시험에서는 폭 3.5 cm, 4 cm, 5 cm인 블록을 46도(0.8 rad)로 벌려 잡았습니다.

### 수업의 SO-101과 견주기

- 6장 28차시의 표(교재 원고 6.9절, URDF `so101_new_calib.urdf`)가 적는 움직이는 관절은 `shoulder_pan`, `shoulder_lift`, `elbow_flex`, `wrist_flex`, `wrist_roll`, `gripper`의 여섯입니다. 이 모델의 여섯 관절과 이름, 순서, 범위(도)가 같습니다. 표의 일곱째 줄 `gripper_frame_joint`는 고정 관절이라 관절 상태에 들어가지 않습니다.
- 그래서 ROS 2의 관절 상태(`/joint_states`)에 넣는 이름은 이 여섯을 그대로 쓸 수 있습니다. 장면은 모델을 접두어 없이 붙이므로 MuJoCo 안의 이름도 같습니다.
- 수업 보강 코드의 실행 기록(`en/06-urdf/outputs/supplement28/so101_calc.txt`, SO-ARM100 커밋 `141aea7`의 `so101_new_calib.xml`)과도 견주었습니다. 일곱 몸체의 질량과 0도 자세의 관절 위치가 같습니다. 다른 곳은 둘입니다. 이 모델에는 `camera_mount`(0.0134 kg)와 `wrist_cam`이 더 있어서 질량의 합이 0.645 kg입니다(그 기록은 0.632 kg). 그리고 `gripperframe`의 높이가 0도 자세에서 0.2463 m로, 그 기록의 0.2265 m보다 0.020 m 높습니다.
- 0도의 뜻. 이 모델은 "새 보정" 파일에서 나왔고 0도가 움직이는 범위의 한가운데입니다. 6장 28차시의 토크 계산(쭉 편 자세가 0도)은 "옛 보정" 파일로 한 것입니다. 각도를 옮겨 적을 때 어느 파일의 0도인지 확인합니다.
- 6장 28차시는 서보 STS3215의 정지 토크를 7.4 V 판 1.91 N·m, 12 V 판 2.94 N·m로, 정격 토크를 0.64 N·m로 적습니다. 이 모델의 힘 한계 2.94 N·m는 12 V 판의 정지 토크와 같은 숫자입니다.

## 2. 파이썬과 실행 환경

- 수업의 ROS 2 컨테이너는 이미지 `python-book-ros:lyrical`입니다(수업 저장소 커밋 `df29467`의 메시지에 있는 실행 명령). 교재 원고 5장은 그 안의 파이썬을 3.14.4로, NumPy를 우분투가 준 2.3으로 적습니다. 2026-12-01 오후에 이 PC의 WSL에서 그 컨테이너를 열어 보았고, 파이썬 3.14.4와 NumPy 2.3.5였습니다. 같은 커밋의 `ros/Dockerfile.sys`는 그 이미지에 `mujoco==3.17.0`을 얹은 이미지 `python-book-ros:lyrical-sys`를 만듭니다([env.md](env.md)의 "ROS 2 환경" 절).
- 학습자의 저장소는 2026-12-01 아침에 파이썬 3.15 이상을 요구했습니다(`pyproject.toml`의 `requires-python`, `.python-version`). 3.14로 낮추는 제안은 [env.md](env.md)의 "파이썬 판" 절에 있습니다.
- 그래서 같은 저장소를 두 가지로 돌려 보았습니다. 하나는 그대로(CPython 3.15.2)이고, 하나는 `requires-python`을 `>=3.14`로, `.python-version`을 `3.14`로 낮추고 `uv lock`을 다시 한 것(CPython 3.14.10)입니다.

| | 낮춘 것 | 지금 그대로 |
| --- | --- | --- |
| 파이썬 | CPython 3.14.10 | CPython 3.15.2 |
| mujoco | 4.0.1 | 4.0.1 |
| mujoco-menagerie | 2026.11.4 | 2026.11.4 |
| numpy | 2.5.5 | 2.5.5 |
| pytest, ruff | 9.2.0, 0.17.6 | 9.2.0, 0.17.6 |

- 두 환경에서 `uv run robo-cleaner`, `uv run pytest -q tests`(9 passed), `fetch_model.py`(네 번), `check_scene.py`(두 번), `describe_arm.py`, `measure_arm.py`, `pick_place.py`(블록 다섯 개), `render_scene.py`(두 번), `ruff check .`, `ruff format --check .`을 돌렸습니다. 열아홉 번의 표준 출력이 두 환경에서 글자까지 같았습니다. 다른 곳은 pytest가 찍는 걸린 시간(0.01초와 0.02초)뿐입니다. 종료 코드도 같았습니다.
- 낮춘 쪽의 `uv.lock`은 3.14용 휠 줄이 더해질 뿐이고 패키지의 판은 그대로입니다.
- 정하는 것은 학습자입니다. ROS 2 노드는 컨테이너의 파이썬(3.14.4)으로 돕니다. 이 PC의 테스트도 같은 3.14로 돌리려면 `requires-python`이 3.14를 받아들여야 합니다. `>=3.14`로 낮춘 환경(Windows의 3.14.10)에서 이 문서의 숫자가 같다는 것까지 확인했습니다.
- 컨테이너 안에서도 돌려 보았습니다(2026-12-01 오후). 수업이 컨테이너에 MuJoCo를 넣는 방식(`ros/Dockerfile.sys`)으로 만든 이미지(MuJoCo 3.17.0, NumPy 2.3.5)에서 확인 코드, 측정, 집기 시험이 모두 통과했습니다. 이 문서의 출력과 다른 곳은 판을 찍는 줄과 집기 시험의 숫자 하나입니다. `describe_arm.py`는 그 이미지에 `mujoco_menagerie`가 없어서 돌지 않았습니다. MuJoCo 4.0.1을 얹은 시험 이미지에서는 이 문서의 출력과 글자까지 같았습니다. 자세한 것은 [env.md](env.md)의 "ROS 2 환경" 절에 있습니다.

## 3. 측정

세 가지 모두 `uv run python scripts/measure_arm.py`의 출력입니다(약 4초). 블록을 뺀 빈 책상에서 쟀습니다. 수납장 둘은 그대로 있습니다. 2026-12-01에 Windows 11, MuJoCo 4.0.1에서 돌렸고, 두 파이썬의 출력이 같았습니다.

### (가) 손끝이 아래를 볼 때 닿는 범위

방법. `shoulder_lift`와 `elbow_flex`를 관절 범위 안에서 0.5도씩 바꿉니다. `wrist_flex`는 손끝이 아래를 보도록 정해지고(세 각의 합 90도), 그 값이 범위를 벗어나면 버립니다. 남는 자세는 81,368개입니다. 자세마다 MuJoCo가 `gripperframe`의 위치와 접촉을 계산합니다. 팔이 책상, 수납장, 다른 링크에 닿는 자세는 버립니다(68,917개. 대부분은 손끝이 책상 아래로 내려가는 자세입니다). 남은 자세를 높이별로 모읍니다(위아래 2 mm). `shoulder_pan`이 이 결과를 돌리므로, 닿는 곳은 회전축을 가운데로 한 고리 조각입니다.

```text
REACH  jaws pointing straight down, empty desk
  grid 0.5 deg over shoulder_lift and elbow_flex
  81368 poses keep wrist_flex inside its range
  68917 of them touch something (most reach below the desk)
  pan axis at x = 0.0388, y = 0.0000
  pan range -110 to 110 deg around the forward direction
  highest gripper frame with jaws down: 0.090 m above desk
  height  role    poses  r_min   r_max   gap_mm  closed form r_min r_max
  0.015   grasp     793  0.098   0.285     0.5   0.068 0.285
  0.020   grasp     779  0.098   0.284     0.5   0.070 0.283
  0.025   grasp     746  0.098   0.281     0.6   0.072 0.281
  0.045   -         660  0.098   0.269     0.8   0.084 0.268
  0.065   carry     525  0.103   0.250     0.9   0.104 0.249
  0.085   -         235  0.138   0.215     1.0   0.142 0.211
```

- height는 책상 윗면에서 `gripperframe`까지의 높이입니다. 0.015, 0.020, 0.025는 파랑, 빨강, 초록 블록의 가운데 높이입니다. 0.065는 블록을 든 채 수납장의 벽(3 cm)을 넘는 높이입니다. 높이 5 cm인 블록의 바닥이 벽보다 1 cm 위에 옵니다.
- r_min과 r_max는 회전축에서 `gripperframe`까지의 수평 거리입니다. gap_mm는 이웃한 자세 사이의 가장 큰 빈틈입니다. 1 mm 이하이므로 구간에 구멍이 없습니다.
- 블록 높이에서는 0.098~0.281 m(세 높이에 모두 닿는 구간), 수납장을 넘는 높이에서는 0.103~0.250 m입니다. 좌우로는 앞 방향에서 110도씩입니다.
- 안쪽 끝 0.098 m는 집게가 `shoulder` 링크에 닿기 시작하는 곳입니다. 관절 범위만 보면 0.07 m까지 들어갑니다(오른쪽 두 열).
- 손끝이 아래를 본 채로는 책상 위 0.090 m보다 높이 오르지 못합니다. `wrist_flex`가 95도까지만 굽기 때문입니다. 더 높이 들려면 손끝을 기울여야 합니다. 기울인 자세의 범위는 재지 않았습니다.
- 오른쪽 두 열은 `scripts/so101_tools.py`의 닫힌 꼴 역기구학(inverse kinematics)이 푸는 구간입니다. 접촉을 보지 않으므로 안쪽 끝이 더 작고, 바깥 끝은 격자의 값과 2 mm 안에서 같습니다(0.085 m에서는 4 mm).

### (나) 먼 가장자리에서 버티는 짐

방법. 팔을 닿는 범위의 바깥 끝에서 2 mm 안쪽 자세로 두고 그 자세를 명령합니다. `gripperframe`에 아래 방향 힘을 겁니다. 몸체를 붙이지 않고 힘만 겁니다. 3초 뒤 `gripperframe`이 명령한 점보다 얼마나 내려갔는지가 처짐입니다. 허용 처짐은 5 mm로 잡았습니다. 2026-11-30의 요구사항 문서가 쓰던 위치 오차 1 cm의 절반입니다. 요구사항의 위치 오차는 그 뒤에 5 mm(잠정)로 줄었습니다([requirements.md](requirements.md)). 블록 하나를 든 처짐 0.32 mm는 어느 값에 견주어도 작습니다.

```text
LOAD  a weight at the gripper frame, pose held for 3.0 s
  actuator force limit 2.94 N m on every joint
  pose              payload_kg  sag_mm  share of the limit (lift elbow wrist)  verdict
  grasp r=0.282 z=0.020    0.00      0.24   0.25 0.12 0.00   holds
  grasp r=0.282 z=0.020    0.10      0.32   0.33 0.17 0.00   holds
  grasp r=0.282 z=0.020    0.20      0.40   0.42 0.22 0.01   holds
  grasp r=0.282 z=0.020    0.30      0.49   0.50 0.27 0.01   holds
  grasp r=0.282 z=0.020    0.50      0.65   0.67 0.36 0.02   holds
  grasp r=0.282 z=0.020    0.75      0.86   0.88 0.49 0.03   holds
  grasp r=0.282 z=0.020    1.00     12.78   1.00 0.54 0.01   sags
  carry r=0.248 z=0.065    0.00      0.18   0.21 0.12 0.00   holds
  carry r=0.248 z=0.065    0.10      0.25   0.28 0.17 0.00   holds
  carry r=0.248 z=0.065    0.20      0.32   0.35 0.22 0.01   holds
  carry r=0.248 z=0.065    0.30      0.39   0.42 0.27 0.01   holds
  carry r=0.248 z=0.065    0.50      0.52   0.57 0.36 0.02   holds
  carry r=0.248 z=0.065    0.75      0.69   0.75 0.48 0.03   holds
  carry r=0.248 z=0.065    1.00      0.86   0.93 0.61 0.04   holds
```

- 블록 하나(0.1 kg)를 든 처짐은 0.32 mm입니다. 그때 `shoulder_lift` 구동기는 한계의 33 %(0.97 N·m)를 씁니다.
- 0.75 kg까지는 처짐이 1 mm 아래입니다. 1.0 kg에서는 `shoulder_lift`가 한계에 닿고 12.8 mm 처집니다. 수납장을 넘는 높이의 바깥 끝(0.248 m)은 팔이 덜 뻗어서 1.0 kg도 버팁니다.
- 실물과의 차이. 짐이 없어도 이 자세의 `shoulder_lift`는 0.25 × 2.94 = 0.74 N·m를 냅니다. 6장 28차시가 적는 정격 토크 0.64 N·m보다 큽니다. 시뮬레이션의 구동기는 한계 안에서 얼마든지 오래 버티지만, 실물 서보는 그렇지 않습니다. 실물로 옮기는 단계에서 다시 볼 숫자입니다.

### (다) 영역을 가로지르는 시간

방법. 명령을 출발 자세에서 도착 자세로 한 번에 바꿉니다(계단 명령). `gripperframe`이 도착점에서 5 mm 안에 들어와 다시 나가지 않는 때까지의 시간(t_5mm_s)과 1 mm에 대한 시간(t_1mm_s)을 잽니다. 높이는 수납장을 넘는 높이이고 손끝은 아래를 봅니다. payload는 손끝에 건 짐(kg)입니다.

```text
MOVE  step command at carry height, jaws down, time until the frame stays near
  move                   payload  path_m  t_5mm_s  t_1mm_s  joint_deg/s  m/s
  pan sweep, 200 deg       0.0   0.347     0.87     0.96        276       0.85
  pan sweep, 200 deg       0.1   0.347     0.87     0.96        276       0.85
  in to out, pan 0         0.0   0.128     0.40     0.48        305       0.65
  in to out, pan 0         0.1   0.128     0.40     0.50        317       0.78
  out to in, pan 0         0.0   0.128     0.40     0.47        300       0.68
  out to in, pan 0         0.1   0.128     0.41     0.46        309       0.82
  block_red_0 to bin_red   0.0   0.354     0.61     0.69        280       1.05
  block_red_0 to bin_red   0.1   0.354     0.61     0.69        288       1.08
```

- 가장 긴 움직임(왼쪽 100도에서 오른쪽 100도까지)이 0.87초입니다. 안쪽 끝에서 바깥 끝까지는 0.40초, 가장 먼 블록 위에서 수납장 위까지는 0.61초입니다. 블록 하나의 짐은 시간을 거의 바꾸지 않습니다.
- 이 표의 짐은 힘으로만 걸었습니다. 그래서 짐의 관성은 들어 있지 않습니다. 확인 단계가 2026-12-01에 스크래치에서 0.1 kg의 몸체를 `gripperframe` 자리에 붙여 다시 쟀습니다. 200도 회전은 0.93초, 안쪽 끝에서 바깥 끝까지는 0.42초, 블록 위에서 수납장 위까지는 0.62초였습니다. 저장소의 코드에는 없는 측정입니다.
- 관절의 최고 속도는 초당 276~317도입니다. 모델에 속도 한계는 따로 없고, 관절 감쇠 0.6과 힘 한계 2.94 N·m가 속도를 묶습니다(2.94 ÷ 0.6 = 초당 4.9 rad, 281도). 6장 28차시가 적는 서보의 무부하 속도(12 V 판 초당 270도, 7.4 V 판 초당 312.5도)와 비슷한 크기입니다.
- 계단 명령은 가장 빠른 경우입니다. 블록을 든 채로는 부드러운 궤적을 써야 하고 더 오래 걸립니다. 아래 집기 시험은 구간마다 0.8~1.5초를 썼습니다.

## 4. 장면이 모델을 쓰는 방법

### 고른 방법

`scenes/desk_v0.xml`은 팔의 사본을 담지 않습니다. MJCF의 `attach`로 모델 파일을 경로로 붙입니다.

```xml
<asset>
  <model name="so101" file="../.menagerie/models/robotstudio_so101-8b739c94709abfe1/so101.xml"/>
</asset>
<worldbody>
  <frame name="arm_mount" pos="0 0 0.4">
    <attach model="so101" body="base" prefix=""/>
  </frame>
</worldbody>
```

- `.menagerie/`는 저장소 맨 위의 폴더이고 커밋하지 않습니다(`.gitignore`). `uv run python scripts/fetch_model.py`가 채웁니다. 이 코드는 패키지의 캐시 기능을 폴더만 바꿔 씁니다(`mm.Cache(dir=...)`). 받은 뒤에는 파일마다의 sha256을 다시 대조합니다.
- 폴더 이름 끝의 16자는 모델의 oid입니다. 패키지를 올려 모델이 바뀌면 폴더 이름이 달라지고, 장면은 없는 경로를 가리키게 되어 바로 멈춥니다. 그때 `fetch_model.py`가 새 경로를 알려 줍니다. 모델이 바뀐 것을 모르고 지나가는 일이 없습니다.
- 접두어(prefix)는 비웠습니다. 그래야 관절 이름이 수업의 SO-101과 같습니다. 대신 장면을 읽을 때마다 MuJoCo가 오류 출력에 경고 한 줄을 찍습니다(`Attaching a spec with an empty prefix may prevent the model from being saved correctly.`). 모델을 XML로 다시 저장할 때의 이야기이고, 이 저장소는 저장하지 않습니다. 같은 줄이 실행한 폴더의 `MUJOCO_LOG.TXT`에도 남습니다.
- 붙인 모델은 자기 옵션을 가져오지 않습니다. 그래서 장면의 `option`에 `so101.xml`과 같은 값을 적었고, `check_scene.py`가 둘이 같은지 봅니다.
- 받침의 원점을 책상 윗면 (0, 0, 0.40)에 두었습니다. 모델의 `scene.xml`이 받침을 바닥에 두는 방식과 같습니다. 받침 메시의 아래 2.4 mm는 책상에 묻힙니다. 받침에는 충돌 도형이 없어서 접촉은 생기지 않습니다.

### 이 방법을 고른 까닭과 다른 방법

기준은 팀원의 PC와 수업의 ROS 2 컨테이너에서 똑같이 도는가입니다.

| 방법 | 좋은 점 | 고르지 않은 까닭 |
| --- | --- | --- |
| 경로로 붙이기(고름) | 장면이 MJCF 파일 하나로 읽힙니다. 4일차 교안 15쪽의 확인 코드를 이 장면에 맞춘 세 줄(`docs/scene.md`)이 그대로 `5 0.5`를 찍습니다. 뷰어 명령도 같은 파일을 읽습니다(뷰어는 열어 보지 않았습니다). 컨테이너는 저장소 폴더를 그대로 보므로(`-v "${PWD}:/src"`) 같은 `.menagerie/`를 씁니다(2026-12-01에 컨테이너에서 확인했습니다). 장면을 읽는 쪽에는 `mujoco`만 있으면 됩니다 | 저장소를 받은 뒤 한 번 `fetch_model.py`를 돌려야 합니다. 그때 네트워크가 필요합니다 |
| 읽을 때 파이썬으로 합치기(`mm.get(...).spec()`과 `MjSpec`의 attach) | 저장소에 경로가 없고 패키지의 기본 캐시를 씁니다 | 장면 파일만으로는 팔이 보이지 않습니다. 뷰어 명령과 교안의 확인 코드가 팔 없는 책상을 읽습니다. 컨테이너를 `--rm`으로 띄우면 캐시가 사라져 띄울 때마다 다시 받습니다. 컨테이너에도 `mujoco-menagerie`가 있어야 합니다 |
| 모델 파일을 저장소에 복사해 커밋 | 받는 단계가 없고 네트워크 없이 됩니다. 패키지 문서도 이 길을 적습니다(`r.files()`와 oid를 적어 두기) | 메시 17 MB가 저장소에 들어갑니다. 패키지의 판과 따로 놀기 시작합니다. 팀이 이 길을 원하면 `.gitignore`의 `.menagerie/` 줄을 지우고 그 폴더를 커밋하면 됩니다. 폴더에 LICENSE가 들어 있습니다 |

### 네트워크가 필요한 때

- 필요한 것은 처음 한 번입니다. `uv sync`(패키지)와 `fetch_model.py`(묶음 4 MB)입니다.
- `.menagerie/`가 있으면 그 뒤로는 받지 않습니다. 받는 주소를 닿지 않는 곳으로 바꾸고 `fetch_model.py`를 돌려도 `PASS found ...`가 나왔습니다(2026-12-01).
- 폴더가 없고 네트워크도 없으면 `fetch_model.py`는 세 번 시도한 뒤 `FAIL could not fetch robotstudio_so101: ...` 한 줄을 찍고 종료 코드 1로 끝납니다. `check_scene.py`는 `FAIL arm model folder ... is missing or incomplete:`와 받는 명령을 찍고 종료 코드 1로 끝납니다.
- 다른 PC에서 네트워크 없이 하려면 `.menagerie/` 폴더를 통째로 옮기면 됩니다. 폴더는 보통 파일뿐이라 Windows에서 받은 것을 리눅스 컨테이너가 읽습니다. 2026-12-01에 컨테이너에서 읽어 보았고, 확인 코드가 PASS 37줄을 찍었습니다.

### 장면의 배치와 여유

- 블록의 가운데는 회전축에서 0.138~0.221 m에 있습니다. 수납장을 넘는 높이에서 닿는 구간(0.103~0.250 m)의 안쪽으로 3.5 cm, 바깥쪽으로 2.9 cm의 여유가 있습니다. 방향은 앞에서 좌우 48.5도 안입니다.
- 수납장의 안쪽 네 귀퉁이는 회전축에서 0.117~0.241 m에 있습니다. 수납장의 안쪽 면에서 회전축에 가장 가까운 점은 0.115 m입니다. 같은 구간에 견주어 안쪽 1.2 cm, 바깥쪽 0.9 cm의 여유입니다. 방향은 가장 먼 귀퉁이가 101.7도라서 110도까지 8.3도가 남습니다. 수납장의 가운데는 0.173 m입니다.
- `check_scene.py`는 블록마다 가운데와 그 둘레 2 cm의 네 점이, 수납장마다 가운데와 둘레 2 cm의 네 점과 안쪽 네 귀퉁이가 손끝이 아래를 보는 자세로 닿는지 봅니다. 수납장 둘(`bin_red`, `bin_green`)과 그 바닥 도형(`bin_red_floor`, `bin_green_floor`, 안쪽 11×11 cm)이 그 이름으로 있는지도 봅니다.
- 블록의 크기와 질량은 바꾸지 않았습니다. 빨강 6×4×4 cm, 초록 5×3.5×5 cm, 파랑 5×5×3 cm, 모두 0.1 kg입니다. 다섯 개 모두 집기 시험에서 잡혔고, 0.1 kg은 버티는 짐(0.75 kg)의 7분의 1쯤입니다.
- 블록 사이는 가운데끼리 0.10 m 넘게 떨어져 있습니다(가장 가까운 쌍이 0.110 m). 움직이는 턱이 벌어진 채 내려오므로 이 거리가 필요합니다.
- 책상은 바꾸지 않았습니다(윗면 0.40 m, 90×100 cm). 팔이 닿는 곳은 책상의 일부입니다.
- 무작위 배치의 구간으로는 회전축에서 0.13~0.23 m, 앞에서 좌우 50도 안을 제안합니다. 이 구간에 블록 다섯 개를 서로 0.10 m 넘게 놓는 것은 빠듯합니다. episode의 초기 배치를 무작위로 생성할 때 다시 정합니다.

### 바뀐 이름과 숫자

다른 문서가 인용하는 이름과 숫자 가운데 이번에 바뀐 것입니다. 블록과 수납장의 이름, 수납장 바닥 도형의 이름, 카메라 `top`과 `overview`, 키프레임 `standby`와 `ready`, 모델 이름 `desk_tidy_v0`, 블록 수 5와 질량 합 0.5 kg(확인 코드의 첫 줄 `5 0.5`)은 그대로입니다.

| 무엇 | 전(2026-11-30) | 지금 |
| --- | --- | --- |
| 팔 | 3장 3.3절의 6자유도 예제 팔(캡슐) | SO-101, 5자유도 |
| 팔 관절 이름 | `waist`, `shoulder`, `elbow`, `wrist1`, `wrist2`, `wrist3` | `shoulder_pan`, `shoulder_lift`, `elbow_flex`, `wrist_flex`, `wrist_roll` |
| 집게 관절 | `finger_left`, `finger_right`(미끄럼 둘) | `gripper`(회전 하나) |
| 구동기 | 7개. 집게 명령 0~0.04 m | 6개. 집게 명령 -0.1745~1.7453 rad |
| 손끝 site | `tcp` | `gripperframe`(모델의 것). `baseframe`도 있습니다 |
| 접촉 센서 | `touch_left`, `touch_right` | 없습니다. 접촉은 `data.contact`에서 턱 몸체 이름으로 읽습니다 |
| 카메라 | `top`, `overview` | `top`, `overview`, `wrist_cam`(모델의 것) |
| 중력 보상 | 링크마다 `gravcomp="1"` | 없습니다. 구동기가 팔의 무게를 버팁니다 |
| 시간 간격 | 0.002 s | 0.005 s. 마찰 원뿔과 impratio 등도 모델의 값 |
| 수납장 | 안쪽 17×17 cm, 가운데 (0.215, -0.29)와 (0.425, -0.29) | 안쪽 11×11 cm, 빨강 (0.07, -0.17), 초록 (0.07, 0.17). 벽 높이 3 cm는 그대로 |
| 블록 위치 | x 0.28~0.52, y 0~0.26의 다섯 곳 | 빨강 (0.185, 0.165)와 (0.165, -0.055), 초록 (0.165, 0.055)와 (0.185, -0.165), 파랑 (0.26, 0) |
| 위 카메라 | 위치 (0.35, 0, 1.30) | 위치 (0.12, 0, 1.05). 시야각 50도는 그대로 |
| 대기 자세의 손끝 | (-0.410, 0, 0.550). 팔을 뒤로 돌림 | (0.046, 0.012, 0.707). 팔을 받침 위로 접고 집게를 위로 |
| 준비 자세의 손끝 | (0.410, 0, 0.550) | (0.219, -0.001, 0.465). 손끝이 아래를 보고 책상 위 6.5 cm |
| 집게가 벌어지는 폭 | 0.4~8.4 cm | 턱 끝 사이 0.4~13.3 cm(위 표) |
| 확인 코드의 PASS 줄 | 25 | 37 |
| `scripts/` | 2개 | 7개 |

SO-101에 손가락 접촉 센서와 손목 힘 센서가 없다는 것은 교재 원고 21.8절도 적습니다. 그 절은 집게 서보의 위치와 부하로 대신한다고 적습니다. 같은 절은 책상 정리 일이 관절 5개와 집게로 된다고 적습니다.

## 5. 집기 시험

`uv run python scripts/pick_place.py`는 블록 하나를 집어 수납장에 넣습니다. 집게와 장면을 시험하는 코드입니다. 프로젝트의 제어기로 쓸 것은 못 됩니다. 카메라도 상태 기계도 학습도 없고, 블록과 수납장의 위치는 시뮬레이션에서 읽습니다.

- 목표 자세는 모두 `so101_tools.jaws_down_ik()`가 줍니다. 3장의 두 링크 역기구학(코사인 법칙)에 손목과 회전을 더한 닫힌 꼴입니다. 링크 길이는 모델에서 읽고 코드에 다시 적지 않았습니다.
- 턱은 블록의 짧은 변을 가로질러 벌립니다. 고정 턱이 블록 옆 8 mm에 내려오고, 움직이는 턱이 블록을 고정 턱까지 밀어 잡습니다.
- 블록은 책상 위 8.5 cm 높이로, 회전축에서 0.18 m인 원을 따라 옮깁니다. 다른 블록(가장 높은 것이 5 cm) 위를 지납니다. 수납장 위에서 6.5 cm로 내려 놓습니다.

2026-12-01의 출력입니다(`block_red_0`을 `bin_red`로).

```text
PASS worst miss of a target 0.2 mm
PASS both jaws touch the block after closing: ['gripper', 'moving_jaw_so101_v1']
PASS block lifted 63 mm
PASS still held over the bin, slipped 1.1 mm
PASS block rests 9 mm from the bin centre
PASS other blocks moved at most 0.11 mm
PASS simulated time 10.4 s
PASS pick and place of block_red_0 into bin_red
```

다섯 블록을 하나씩, 매번 처음 장면에서 시험했습니다(`--block`과 `--bin`).

| 블록 | 수납장 | 잡은 폭 | 옮기는 동안 미끄러진 거리 | 수납장 가운데에서 멈춘 거리 | 걸린 시간 |
| --- | --- | --- | --- | --- | --- |
| `block_red_0` | `bin_red` | 4 cm | 1.1 mm | 9 mm | 10.4초 |
| `block_red_1` | `bin_red` | 4 cm | 0.5 mm | 4 mm | 10.4초 |
| `block_green_0` | `bin_green` | 3.5 cm | 0.4 mm | 3 mm | 10.4초 |
| `block_green_1` | `bin_green` | 3.5 cm | 1.2 mm | 7 mm | 10.4초 |
| `block_blue_0` | `bin_red` | 5 cm | 2.5 mm | 8 mm | 10.4초 |

- 다섯 번 모두 닿았고, 잡았고, 놓았습니다. 다른 블록은 0.11 mm 넘게 움직이지 않았습니다(처음에 책상에 내려앉는 거리입니다).
- 한 블록에 10.4초이면 네 블록에 42초쯤입니다. 이 시간은 구간 길이를 손으로 정한 값이고, 인지와 판단의 시간은 들어 있지 않습니다.
- 처음 두 번의 시도에서는 두 블록(`block_red_1`, `block_blue_0`)이 실패했습니다. 까닭은 역기구학 코드에 있었습니다. 역기구학 함수가 `wrist_roll` 범위를 벗어나는 방향을 받으면 말없이 턱을 뒤집어 풀었고, 고정 턱이 블록 위로 내려왔습니다. 지금은 그런 방향에 답이 없다고 돌려주고, 부르는 쪽이 두 방향 가운데 하나를 고릅니다. `wrist_roll`은 한 바퀴를 다 돌지 못합니다(-157~163도). 턱을 어느 쪽에 둘지는 블록의 방향마다 정해야 합니다.
- 내려갈 때는 `gripperframe`이 수직선을 따라가도록 시간 간격마다 자세를 새로 풉니다. 관절 공간에서 곧게 보간하면 손끝이 수직선에서 2 mm쯤 벗어납니다(네 블록에서 1.7~2.2 mm). 틈 8 mm보다는 작습니다.

시험하지 않은 것. 같은 episode에서 네 블록을 잇달아 옮기는 것, 수납장에 이미 블록이 있을 때 둘째 블록을 놓는 것, 블록의 위치를 조금씩 틀리게 알려 주었을 때, 카메라로 찾은 위치를 쓰는 것, 뷰어로 눈으로 보는 것입니다.

## 6. 아직 모르는 것

- 컨테이너. 2026-12-01 오후에 돌려 보았습니다. 컨테이너에서 장면이 읽히고, Windows에서 받은 `.menagerie/`가 그대로 쓰이고, 관절 상태가 토픽으로 나갑니다([env.md](env.md), [architecture.md](architecture.md)). 남은 것은 컨테이너의 MuJoCo를 어느 판에 맞출지입니다.
- 뷰어. `uv run python -m mujoco.viewer --mjcf=scenes/desk_v0.xml`은 열어 보지 않았습니다. 그림은 `scripts/render_scene.py`로 그렸습니다.
- 그림은 실행할 때마다 조금 다릅니다. 비스듬한 그림(`scene_v0.png`)은 열두 번 그리는 동안 팔 위의 화소가 많게는 16개까지 한 단계씩 달랐습니다. 위 카메라의 그림은 매번 같았습니다. 그림을 체크섬으로 비교하면 안 됩니다. 물리 계산의 출력은 매번 같았습니다.
- 손끝을 기울인 자세. 책상 위 9 cm보다 높은 곳은 손끝을 기울여야 닿습니다. 그 범위와 그때의 집기는 재지 않았습니다.
- 받침. 받침에 충돌 도형이 없어서 팔이나 블록이 받침을 뚫고 지나가도 접촉이 생기지 않습니다. 닿는 범위의 안쪽 끝(0.098 m)이 받침의 끝(0.074 m)보다 바깥이라 지금 장면에서는 문제가 되지 않습니다.
- 실물. 이 문서의 힘과 속도는 모델의 구동기 값입니다. 실물 서보의 정격 토크, 백래시, 통신 지연은 들어 있지 않습니다. 모델의 주석도 구동기 이득이 서보의 이득과 일대일로 맞지 않는다고 적습니다.
- `wrist_cam`. 손목 카메라의 그림은 그려 보지 않았습니다.
- 모델의 README에 있는 "I2RT Robotics" 구절이 무엇을 가리키는지 확인하지 못했습니다.
- PyPI 프로젝트 페이지의 본문은 읽지 못했습니다(자바스크립트 확인 화면). JSON 주소의 값만 읽었습니다.
- 받는 주소를 팀의 미러로 바꾸는 것(`MENAGERIE_BASE_URL`)은 닿지 않는 주소로만 시험했습니다.

## 7. 다시 실행하는 명령

저장소 맨 위에서 실행합니다.

```bash
uv sync
uv run python scripts/fetch_model.py     # 처음 한 번. 모델을 .menagerie/에 받고 대조합니다
uv run python scripts/check_scene.py     # 첫 줄 5 0.5, PASS 37줄
uv run python scripts/describe_arm.py    # 1절의 표
uv run python scripts/measure_arm.py     # 3절의 세 표, PASS 2줄
uv run python scripts/pick_place.py      # 5절, PASS 8줄
uv run python scripts/lockstep_replay.py # 준비 자세를 1초 유지, PASS 1줄(architecture.md)
uv run python scripts/render_scene.py    # docs/img/scene_v0.png
uv run python scripts/render_scene.py --key standby --camera top --width 640 --height 480 --out docs/img/scene_v0_top.png
```

- `scripts/so101_tools.py`는 다른 코드가 불러 쓰는 파일입니다. 관절 이름, 장면 읽기, 모델에서 읽은 팔의 치수, 손끝이 아래를 보는 역기구학이 들어 있습니다.
- `mujoco-menagerie`를 부르는 것은 `fetch_model.py`와 `describe_arm.py`뿐입니다. 나머지는 `mujoco`와 `numpy`만 씁니다. 그래서 수업의 컨테이너 이미지에서는 이 둘만 돌지 않습니다.
- 일부러 망가뜨린 장면 열 가지(블록 겹침, 질량 두 배, 팔을 책상 속으로, 블록을 공중에, 블록 삭제, 블록을 닿지 않는 곳에, 수납장을 닿지 않는 곳에, 시간 간격 바꿈, 모델 폴더 이름 틀림, 모델 파일 고침)에서 `check_scene.py`가 모두 FAIL 줄을 내고 종료 코드 1로 끝났습니다(2026-12-01, 두 파이썬).
- 확인 단계가 같은 날 다른 열한 가지를 따로 심어 보았습니다(블록을 닿는 거리 밖에, 블록을 회전 범위 밖에, 블록 하나를 0.9 kg으로, 블록 둘을 겹치게, 수납장 이름 바꿈, 블록 이름 바꿈, 수납장 삭제, 수납장 바닥 도형의 이름 바꿈, 준비 자세의 명령을 다르게, 수납장을 6 cm 밖으로, 블록 하나 더). 처음에는 셋(수납장 이름 바꿈, 수납장 삭제, 바닥 도형의 이름 바꿈)이 그대로 통과했습니다. 확인 코드가 수납장이 있는지를 보지 않았기 때문입니다. `check_scene.py`가 두 수납장과 바닥 도형의 이름을 보게 고친 뒤에는 열한 가지가 두 파이썬에서 모두 종료 코드 1입니다. 고친 뒤에도 바른 장면의 출력은 글자까지 같습니다.
- 패키지를 올린 뒤에는 `fetch_model.py`, `check_scene.py`, `describe_arm.py`, `measure_arm.py`를 차례로 다시 돌리고 이 문서의 숫자와 견줍니다.
