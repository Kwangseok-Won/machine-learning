# 4장 코드 영문판 (04-mujoco-basics)

"파이썬 완전 백과사전 3권" 4장(MuJoCo 입문, 13~18차시, 수업일 2026-11-18)의 코드를 영어 이름으로 다시 쓴 폴더입니다. 계산, 숫자, 저장 파일은 원본과 같습니다. 바뀐 것은 이름, 주석, 독스트링(docstring), 출력 문구, 그림 속 글자입니다. 각 파일 첫 줄에 원본 위치가 있습니다.

- 교재 예제 b01~b24와 한글 이름 도우미 5개는 교재 저장소(playideas/python-book, `build-src/vol3/v3c04`)에도 있는 파일입니다. 첫 줄에 그 주소를 적었습니다.
- v01~v05와 test 세 파일은 강사 보충 예제입니다. 교재 저장소에는 없고 수업 저장소에만 있습니다. 첫 줄에 "course repository file ... (instructor supplement, commit 8f282a7)"라고 적었습니다.
- 교안 표지에는 "로봇 기초 2일차 · 책 4장"이라고 적혀 있습니다. 실제로는 3장 기구학 다음 날(2026-11-18) 수업입니다. 2일차 자습 세트(`../03-kinematics/`)는 3장만 다룹니다. 보충 예제 머리말의 "Day-2 supplementary example"은 교안의 날짜 표기를 그대로 옮긴 것입니다.

## 파일 이름 대응표 (한글 이름 파일)

| 원본 | 영문판 | 하는 일 |
|---|---|---|
| `팔장면.py` | `arm_scene.py` | 탁자 위 평면 2관절 팔과 작은 상자 장면(XML), 손끝 순기구학 `tip_position` |
| `그림도구.py` | `frame_tools.py` | 렌더링한 사진 여러 장을 격자로 붙여 저장하는 `frame_grid` |
| `회전도구.py` | `rotation_tools.py` | `Rx`, `Ry`, `Rz`, `clean`. 3장 영문판(`../03-kinematics/rotation_tools.py`)과 내용이 같습니다 |
| `쿼터니언도구.py` | `quaternion_tools.py` | 쿼터니언 곱(`quat_multiply`), 사이각(`angle_between`) 등 |
| `자이로데이터.py` | `gyro_data.py` | 2장 실습용 자이로 신호, `incremental_quaternion` |

주의: 수업 저장소(`C:/opt/sesac/robotics/src/04-mujoco-basics/`)에는 학습자가 새로 만든 `arm_scene.py`가 따로 있습니다. 그 파일은 슬라이드 21의 뼈대 코드를 친 것이라 이 폴더의 `arm_scene.py`(교재 `팔장면.py`의 영문판)와 내용이 다릅니다.

## 차시별 파일

**13차시: 장면을 글로 적는다**
- `v01_viewer_pendulum.py`: 진자를 대화형 뷰어 창에 띄웁니다. `--headless`는 창 없이 5초 계산 뒤 각도만 출력합니다.
- `b01_hello.py`: 0.5m 진자를 90°에서 놓고 0.2초마다 각도를 출력합니다.
- `v05_pendulum_numbers.py`: 슬라이드 8 그림의 숫자(공 위치, 0.2초 뒤 67.5°)를 출력합니다.
- `b02_first_scene.py`: 첫 장면(바닥 위 1m 공)의 timestep, 중력, 몸체·모양·관절 수, 공의 질량을 읽습니다.
- `arm_scene.py`: 슬라이드 13, 14의 MJCF 구조 예시로 쓰는 팔 장면입니다(18차시에서 다시 씁니다).
- `b05_geom_mass.py`: 모양의 크기와 밀도(density)로 질량이 정해지는 것을 확인합니다.
- `b06_default_asset.py`: 교재에만 있음. `<default>` 클래스와 재질(material)이 geom에 들어가는지 확인합니다.

**14차시: 설계도, 상태, 시간**
- `b03_model_data.py`: MjModel 하나로 MjData 두 개를 만들어 서로 따로 움직이는 것을 봅니다.
- `v03_skeleton.py`: 모든 MuJoCo 프로그램의 뼈대(설계도 → 상태 → 반복 → 읽기)로 팔을 30°, 60°로 보냅니다.
- `b04_joint_types.py`: 관절 종류별로 qpos, qvel 칸이 몇 개이고 어디서 시작하는지 출력합니다.
- `b07_step_forward.py`: `mj_step`과 `mj_forward`의 차이, xpos가 한 걸음 늦는 이유를 봅니다.

**15차시: 사진을 찍고 채점한다**
- `b11_render.py`: 장면 속 카메라와 자유 카메라로 사진 두 장을 찍습니다.
- `b12_frames.py`: 튀는 공을 1/30초마다 찍어 격자 그림과 gif로 저장합니다. `frame_tools.py`를 씁니다.
- `frame_tools.py`: 사진 여러 장을 한 그림에 격자로 놓는 도우미입니다.
- `b08_free_fall.py`: 자유 낙하를 식과 비교해 오차가 timestep에 비례하는 것을 확인합니다.
- `b09_slope.py`: 20° 비탈 위 상자가 마찰 계수에 따라 미끄러지는 거리를 식과 비교합니다.
- `b10_bounce.py`: solref 세 가지로 공이 바닥에 파고드는 깊이와 튀는 높이를 비교합니다.

**16차시: 모터로 관절을 움직인다**
- `v02_control_loop.py`: motor 액추에이터로 P-D 제어 루프를 직접 짜서 막대를 60°로 듭니다. `--kp`, `--kd`로 값을 바꿉니다.
- `b13_pose_read.py`: 문을 30° 열고 body, site의 위치와 자세를 읽어 2장 계산과 비교합니다. `rotation_tools.py`를 씁니다.
- `v04_joint_vs_actuator.py`: 관절만 있을 때와 position 액추에이터를 달았을 때의 처짐을 비교합니다. `--image`는 사진도 저장합니다.
- `b14_actuators.py`: motor, position, velocity 액추에이터 세 종류의 gain, bias와 움직임을 비교합니다.
- `b15_position_kp.py`: position 액추에이터의 kp와 dampratio에 따른 진자 응답을 그립니다.

**17차시: 센서, 접촉, timestep**
- `b16_sensors.py`: 가속도계, 자이로, 접촉, 위치, 관절 센서 값을 0.1초와 1초에 읽습니다.
- `b17_gyro_check.py`: 교재에만 있음. 자이로 값을 2장 방식으로 쌓은 자세와 MuJoCo 자세를 비교합니다. `quaternion_tools.py`, `gyro_data.py`를 씁니다.
- `quaternion_tools.py`, `gyro_data.py`: 2장 도우미의 영문판입니다.
- `b18_contacts.py`: 상자가 바닥에 닿는 순간의 접촉 정보와 수직력을 봅니다.
- `b19_timestep.py`: 용수철 장면에서 timestep을 키우면 시뮬레이션이 폭발하는 것을 봅니다.
- `b20_integrators.py`: 교재에만 있음(슬라이드 41에는 이름만). Euler, implicitfast, RK4 적분기를 큰 감쇠에서 비교합니다.
- `b21_speed.py`: 교재에만 있음. 실제 시간보다 몇 배 빠르게 계산하는지 잽니다.

**18차시: 팔을 조립해 상자를 민다**
- `arm_scene.py`: 탁자 위 2관절 팔 장면과 손끝 순기구학입니다.
- `b22_arm_check.py`: 팔 장면의 관절, 액추에이터를 확인하고 손끝 위치를 순기구학 식과 비교합니다.
- `b23_arm_points.py`: 목표 자세 네 개를 차례로 보내고 손끝 궤적과 관절 각도를 그립니다.
- `b24_arm_push.py`: 어깨를 천천히 돌려 상자를 탁자 밖으로 밀고, 닿은 시각과 사진을 남깁니다.
- `v01_viewer_pendulum.py --arm`: 같은 장면을 뷰어 창에 띄웁니다. `--arm --headless`는 창 없이 상자 위치만 출력합니다.

**테스트 (pytest)**
- `test_v01_viewer.py`, `test_v02_control_loop.py`, `test_v03_v05.py`: 보충 예제의 숫자가 슬라이드와 같은지 확인합니다. 모두 13개입니다.

## 실행 방법

폴더 안에서 실행합니다. 그림을 저장하는 파일은 현재 폴더에 png, gif를 씁니다.

```
cd 04-mujoco-basics
python b01_hello.py
python v04_joint_vs_actuator.py --image
python v01_viewer_pendulum.py --arm --headless
python -m pytest -q test_v01_viewer.py test_v02_control_loop.py test_v03_v05.py
```

- 필요한 패키지: mujoco, numpy, matplotlib, pillow, scipy(b13), pytest(테스트).
- 대화형 뷰어: `python v01_viewer_pendulum.py`(진자), `python v01_viewer_pendulum.py --arm`(팔). macOS에서는 `python` 대신 `mjpython`으로 실행합니다.
- 저장 파일 이름은 원본과 같습니다: `render_cameras.png`(b11), `bounce_frames.png`, `bounce.gif`(b12), `bounce.png`(b10), `v02_control_loop.png`(v02), `v04_joint_vs_actuator.png`(v04 `--image`), `position_kp.png`(b15), `impact.png`(b18), `timestep.png`(b19), `arm_points.png`(b23), `arm_push_frames.png`(b24). b20은 MuJoCo가 불안정 경고를 `MUJOCO_LOG.TXT`에 덧붙여 씁니다(원본과 같은 동작).

## 이 PC에서 실행하지 못한 것

- `v01_viewer_pendulum.py`의 창 모드(`launch_passive`로 여는 대화형 뷰어)와 `python -m mujoco.viewer`: 자동 실행 환경에서는 창을 열고 닫을 수 없어 돌리지 않았습니다. 창 모드가 쓰는 코드(`make_scene`, `control`)는 `--headless` 실행과 `test_v01_viewer.py`로 확인했습니다. 37개 파일 모두 `python -m py_compile`을 통과했습니다.
- 그 밖의 파일은 모두 실행했습니다.

## 렌더링 백엔드

- Windows 11에서 `MUJOCO_GL`을 정하지 않은 기본 상태로 `mujoco.Renderer`가 GLFW 백엔드(`mujoco.glfw.GLContext`, 보이지 않는 GLFW 창)를 골랐고, b11, b12, b24, v04 `--image`의 그림이 모두 정상으로 나왔습니다. 화면에 창은 뜨지 않았습니다.
- `MUJOCO_GL=wgl`도 작은 시험 장면을 렌더링했습니다. `MUJOCO_GL=egl`과 `osmesa`는 리눅스용이라 Windows에서는 "invalid value for environment variable MUJOCO_GL" 오류가 납니다. Windows에서는 `MUJOCO_GL`을 정하지 마세요.

## 이름 규칙

3장 영문판(`../README.md`)의 규칙을 그대로 따릅니다. PEP 8, `lower_snake_case`, 상수는 `UPPER_SNAKE_CASE`입니다. 4장에서 더한 것은 아래와 같습니다. 전체 대응표는 `../glossary.md`의 "4장" 절에 있습니다.

- `model`, `data`, `renderer`는 MuJoCo 공식 예제의 이름입니다. 각도는 `_deg`를 붙이고(`target_deg`, `shoulder_deg`), 시각 목록은 `times`, 끝 시각은 `t_end`로 씁니다.
- 노트 0절의 대응표는 `깔끔`을 `tidy`로 적었지만, 3장 영문판의 `rotation_tools.clean`과 맞추려고 `clean`을 썼습니다.
- `간격`은 쓰임에 따라 둘로 옮겼습니다. 시뮬레이션 한 걸음 시간(b08, b17)은 `timestep`, `gyro_data`의 함수 인자는 3장처럼 `dt`입니다.
- XML 안의 이름도 영어로 바꿨습니다(class, texture, material, body, geom, sensor, 모델 이름). 코드에서 그 이름을 읽는 곳도 함께 바꿨습니다. 예: `class="얼음"` → `class="ice"`, `<accelerometer name="가속도">` → `name="accel"`.
- XML 틀 안의 자리 표시는 `{간격}` → `{timestep}`, `{설정}` → `{settings}`, `{적분기}` → `{integrator}`, `{액추}` → `{actuators}`로 바꾸고, `replace` 호출도 함께 바꿨습니다.
- 명령행 옵션 `--그림`은 `--image`로 바꿨습니다(v04). v02가 돌려주는 사전의 키 `"시각"`, `"각도_도"`, `"토크"`는 `"time"`, `"angle_deg"`, `"torque"`가 되었고, 테스트도 같이 고쳤습니다.
- 주석의 원 숫자 ①~⑧은 `(1)`~`(8)`로, 출력 문구의 `N·m`은 `Nm`, `→`는 `->`로 썼습니다.
- 그림 글꼴 줄 `plt.rcParams["font.family"] = "AppleGothic"`은 뺐습니다(b10, b15, b18, b19, b23, `frame_tools.py`). v02의 한글 글꼴 고르는 반복문(`font_manager`)도 뺐습니다. 모두 한글 글자를 그리기 위한 줄이고, 영문판 그림에는 한글이 없습니다. `axes.unicode_minus = False` 줄은 눈금 모양을 같게 하려고 남겼습니다.
- 코드에 남은 ASCII 밖 글자는 b09 출력 문구의 교재 식 표기 `½at²` 하나뿐입니다.

## 확인한 방법

1. 원본은 수업 저장소의 커밋 판(`git show HEAD:src/04-mujoco-basics/<파일>`, HEAD cf9b115)을 임시 폴더에 복사했습니다. 이 폴더는 수업 커밋 8f282a7 이후 바뀌지 않았습니다. 학습자가 고친 커밋 전 파일은 쓰지 않았습니다. 이 중 교재 파일 29개(b01~b24, 한글 이름 도우미 5개)는 교재 저장소 main의 `build-src/vol3/v3c04` 파일과 바이트까지 같았습니다(2026-11-24 확인).
2. 작업 지시의 파이썬(`C:/opt/sesac/robotics/.venv/Scripts/python.exe`)은 없었습니다. 그 가상 환경이 11-19부터 리눅스용(`bin/python`)이기 때문입니다. 그래서 임시 폴더에 uv로 학습자의 `uv.lock`과 같은 버전을 깔아 썼습니다: Python 3.14.10, MuJoCo 4.0.1, NumPy 2.5.5, matplotlib 3.11.2, Pillow 13.0.0, SciPy 1.18.1.
3. 원본과 영문판을 서로 다른 임시 폴더에서 `MPLBACKEND=Agg`, `PYTHONIOENCODING=utf-8`로 실행했습니다. 화면 출력에서 숫자만 정규식으로 뽑아 순서 그대로 비교했습니다. 원본 출력에 섞인 matplotlib 글꼴 경고(AppleGothic 없음)는 비교 전에 뺐습니다.
4. 저장된 그림은 이름과 크기가 같습니다. MuJoCo 사진만 담긴 `bounce.gif`, `v04_joint_vs_actuator.png`는 바이트까지 같습니다. 글자가 있는 그림은 글자 자리만 다릅니다(아래 표의 %는 전체 화소 중 다른 화소의 비율). 원본은 이 PC에 AppleGothic이 없어 한글이 빈 네모로 나오고 경고가 납니다. 영문판은 경고가 없습니다.
5. 테스트 13개는 원본과 영문판 모두 통과했습니다(`outputs/pytest.txt`).
6. 도우미 5개는 같은 입력으로 원본 함수와 영문판 함수를 불러 결과를 비교했습니다. 36개 항목이 모두 같았습니다(`outputs/_helpers_check.txt`). 팔 장면 XML은 두 판을 컴파일해 질량, 관성, 크기, 마찰, 액추에이터 값, 관절 범위, 카메라 위치가 같은지 봤습니다.
7. ruff 0.17.3으로 로봇 저장소 규칙(`E, F, I, B, UP, N, RUF, SIM, PERF`)을 적용했습니다. N(이름)과 I(import 정렬) 지적은 0개입니다. 남은 지적은 원본 코드의 모양에서 나온 것이라 고치지 않았습니다: E501(한 줄 88자 초과) 180개(원본 94개, 영어 문구가 더 길어 늘었습니다), B905(`zip()`에 `strict=` 없음) 3개, RUF046 1개(원본과 같은 수).

## 파일별 결과

`outputs/`에 영문판의 화면 출력(`<파일>.txt`)과 저장 그림이 있습니다. 옵션을 붙여 돌린 출력은 옵션 이름을 붙여 저장했습니다: `v01_viewer_pendulum_headless.txt`, `v01_viewer_pendulum_arm_headless.txt`, `v04_joint_vs_actuator_image.txt`. 테스트 결과는 `pytest.txt`, 도우미 비교 결과는 `_helpers_check.txt`입니다.

| 파일 | 숫자 일치 | 저장 파일 | 비고 |
|---|---|---|---|
| v01_viewer_pendulum.py `--headless` | 예 (2개) | 없음 | 창 모드는 실행하지 않음 |
| b01_hello.py | 예 (12개) | 없음 | |
| v05_pendulum_numbers.py | 예 (13개) | 없음 | |
| b02_first_scene.py | 예 (10개) | 없음 | |
| b05_geom_mass.py | 예 (9개) | 없음 | |
| b06_default_asset.py | 예 (18개) | 없음 | |
| b03_model_data.py | 예 (8개) | 없음 | 두 판의 이름을 `a`, `b`로 출력 |
| v03_skeleton.py | 예 (5개) | 없음 | |
| b04_joint_types.py | 예 (19개) | 없음 | |
| b07_step_forward.py | 예 (11개) | 없음 | |
| b11_render.py | 예 (4개) | render_cameras.png | 그림 글자만 다름(2.94%) |
| b12_frames.py | 예 (1개) | bounce_frames.png, bounce.gif | 격자 그림은 글자만 다름(0.60%), gif는 바이트까지 같음 |
| b08_free_fall.py | 예 (12개) | 없음 | |
| b09_slope.py | 예 (18개) | 없음 | |
| b10_bounce.py | 예 (12개) | bounce.png | 그림 글자만 다름(1.97%) |
| v02_control_loop.py | 예 (11개) | v02_control_loop.png | 6.07% 다름. 원본은 이 PC의 Malgun Gothic으로 눈금 숫자까지 그려서 글자 폭 차이로 축 자리가 조금 움직였습니다. 곡선은 같습니다 |
| b13_pose_read.py | 예 (18개) | 없음 | |
| v04_joint_vs_actuator.py | 예 (6개) | 없음 | |
| v04_joint_vs_actuator.py `--image` | 예 (10개) | v04_joint_vs_actuator.png | 바이트까지 같음 |
| b14_actuators.py | 예 (36개) | 없음 | |
| b15_position_kp.py | 예 (21개) | position_kp.png | 그림 글자만 다름(1.14%) |
| b16_sensors.py | 예 (40개) | 없음 | 센서 이름이 accel, gyro, touch, box_pos, shoulder_angle, shoulder_vel로 출력됨 |
| b17_gyro_check.py | 예 (6개) | 없음 | |
| b18_contacts.py | 예 (37개) | impact.png | 그림 글자만 다름(0.94%) |
| b19_timestep.py | 예 (12개) | timestep.png | 그림 글자만 다름(1.76%) |
| b20_integrators.py | 예 (30개) | MUJOCO_LOG.TXT | 불안정 경고 두 줄이 원본과 같은 자리에 나옴 |
| b21_speed.py | 아니요 (컴퓨터 속도) | 없음 | 실제 시간 배수는 실행할 때마다 다릅니다. 이번 원본 1,461배·52배, 영문판 1,556배·53배. 원고는 Apple M4 Max에서 1,997배·65배 |
| b22_arm_check.py | 예 (21개) | 없음 | |
| b23_arm_points.py | 예 (34개) | arm_points.png | 그림 글자만 다름(1.16%) |
| b24_arm_push.py | 예 (5개) | arm_push_frames.png | 그림 글자만 다름(0.46%) |
| v01_viewer_pendulum.py `--arm --headless` | 예 (4개) | 없음 | |
| test 세 파일 | 13개 통과 | 없음 | 원본도 13개 통과 |

도우미 `arm_scene`, `frame_tools`, `rotation_tools`, `quaternion_tools`, `gyro_data`는 따로 출력이 없습니다. 위 예제들이 불러 쓰므로 함께 확인되었고, 6번의 함수별 비교도 했습니다.
