# 4장 복습 노트: MuJoCo 입문 (13~18차시)

작성일 2026-11-24. 수업일은 2026-11-18입니다(보강 교안 13~18차시). 4장은 그 전날 2026-11-17에도 2일차 교안(`로봇기초-2일차.pdf`) 9~10차시로 한 번 배웠습니다(2026-11-27 고침, 근거: 수업 정리 문서와 `course-index/data.json`). 이 노트는 다음 단계에서 영문 코드와 웹 페이지로 바뀔 원재료입니다. 숫자는 모두 직접 실행해서 확인한 값입니다.

## 0. 이 노트가 근거로 삼은 자료

- 교안: `C:/opt/sesac/robotics/docs/로봇기초-2일차-MuJoCo.pdf` (49쪽, pdftotext로 추출). 표지에는 "로봇 기초 2일차 · 책 4장"이라고 적혀 있지만 실제 수업일은 2026-11-18입니다. 근거: PDF 저장 시각 11-18 10:03, 강사 보충 예제 v02~v05의 시각 11-18 07:11~07:16, 학습자가 예제를 고친 시각 11-18 10:37~15:31, 다음 교안(ROS 2)의 저장 시각 11-19 09:20. 커밋 `8f282a7 "2026-11-19 - mujoco"`는 다음 날 아침(11-19 11:18)에 모아서 올린 것입니다.
- 원고: `self-study/guide/web/vol3/04-mujoco-basics.md` (원격 `manuscript-vol3`의 4장 로컬 사본, 1550행).
- 코드: `C:/opt/sesac/robotics/src/04-mujoco-basics/`의 커밋 판(`git show HEAD:...`)을 임시 폴더에 복사해 돌렸습니다. 폴더 구성은 세 가지입니다.
  - 교재 예제 b01~b24 (원고의 코드와 같음)
  - 강사 보충 예제 v01~v05와 테스트 test_v01, test_v02, test_v03_v05 (파일 머리말에 "2일차 보충 예제"라고 적혀 있고, 슬라이드 7, 8, 21, 33, 35의 숫자를 만든 코드)
  - 한글 이름 도우미 5개: `팔장면.py`, `그림도구.py`, `회전도구.py`, `쿼터니언도구.py`, `자이로데이터.py`
- 실행 환경: 작업 지시에 적힌 `C:/opt/sesac/robotics/.venv/Scripts/python.exe`는 없었습니다. 이 가상 환경이 11-19에 리눅스용으로 다시 만들어졌기 때문입니다(`.venv/bin/python -> /usr/bin/python3.14`, 폴더의 `docker-run.sh`가 ROS 이미지 안에서 `uv sync`를 돌린 흔적으로 보입니다). 그래서 임시 폴더에 uv로 학습자의 `uv.lock`과 같은 버전을 깔아 돌렸습니다: Python 3.14.10, MuJoCo 4.0.1, NumPy 2.5.5, matplotlib 3.11.2, Pillow 13.0.0, SciPy 1.18.1. 원고는 "파이썬 3.12, MuJoCo 3.17, NumPy 2.5, matplotlib 3.11에서 확인"이라고 적었습니다.
- 렌더링: Windows 11에서 `MUJOCO_GL`을 정하지 않은 기본 상태로 `mujoco.Renderer`가 GLFW 백엔드(`mujoco.glfw.GLContext`)를 골라 그대로 동작했습니다. 창이 따로 뜨지 않고 그림 파일만 생깁니다. b11, b12, b24, v04의 그림이 모두 정상으로 나왔습니다. `egl`과 `osmesa`는 리눅스용이니 Windows에서는 `MUJOCO_GL`을 정하지 마세요.
- 글꼴: 원본은 `plt.rcParams["font.family"] = "AppleGothic"`(macOS 글꼴)이라 이 PC에서는 그래프 제목의 한글이 □로 나오고 경고가 많이 찍힙니다. 계산에는 영향이 없습니다. Windows에서는 `"Malgun Gothic"`을 쓰면 됩니다. 학습자는 b10, b15, b19에서 `"Sarasa Fixed K"`로 바꿔 두었습니다.
- 실행하지 못한 것: v01의 창 모드(`launch_passive`로 창을 띄우는 대화형 뷰어)와 `python -m mujoco.viewer`는 자동 실행 환경에서 창을 다룰 수 없어 확인하지 못했습니다. v01은 `--headless`(창 없이 5초 계산)로만 돌렸습니다. 테스트 세 파일은 pytest로 13개 모두 통과했습니다.
- 슬라이드 35의 "보충 render_jointact.py"라는 파일은 폴더에 없습니다. 같은 숫자(−28.7°, −35.4°, −2.9°, −1.6°)를 내는 파일은 `v04_joint_vs_actuator.py`입니다. 슬라이드 33의 "보충 (진자 + motor)"는 `v02_control_loop.py`입니다.
- duck.ai 대화: 4장 수업 날(11-18)의 대화는 없습니다. 11-16 대화의 803~940행이 MJCF와 MuJoCo 좌표계를 짧게 다루지만 1장 시절의 질문이고 4장 예제와 직접 관련이 없어 이 노트에서는 다루지 않았습니다.

### 실행 결과와 교안 숫자의 차이

거의 모든 숫자가 원고, 슬라이드와 같습니다. 다른 것은 아래뿐입니다.

| 예제 | 원고·슬라이드 | 이번 실행 | 판단 |
|---|---|---|---|
| b21 실제 시간 배수 | 진자 1,997배, 상자 20개 65배 (Apple M4 Max) | 1,542배, 52배 | 컴퓨터마다 다른 값. 원고도 "직접 재 보세요"라고 함 |
| 슬라이드 37 kp 표 | kp 50, 200, 1000 | 표의 숫자는 kp 5, 20, 100의 결과 | 슬라이드 표기 오류. 아래 "고쳐 읽을 곳" 1번 |

### 슬라이드에서 고쳐 읽을 곳

1. **슬라이드 37 kp 표의 kp 값.** 표는 "kp 50 → 감쇠 없음 ~63.5°, dampratio=1 30.9°, 처짐 29.1°"처럼 적었지만, 이 숫자들은 코드 b15의 kp = 5, 20, 100에서 나온 값입니다. kp 이름만 10배로 잘못 붙었습니다. 학습자가 b15에 kp 50, 200, 1000을 더해 돌린 결과(이번에 다시 확인)는 다음과 같습니다.

   | kp | 감쇠 없음: 오가는 범위 | dampratio=1: 3초 뒤 | 처짐 |
   |---|---|---|---|
   | 5 | 0.0 ~ 63.5° | 30.9° | 29.1° |
   | 20 | 0.0 ~ 100.9° | 49.3° | 10.7° |
   | 50 | 0.0 ~ 112.1° | 55.4° | 4.6° |
   | 100 | 0.0 ~ 116.0° | 57.6° | 2.4° |
   | 200 | 0.0 ~ 118.0° | 58.8° | 1.2° |
   | 1000 | −0.1 ~ 119.7° | 59.8° | 0.2° |

2. **슬라이드 41 "고치는 법: timestep을 줄이거나 implicitfast".** 이 슬라이드의 용수철 장면에서는 implicitfast가 도움이 되지 않습니다. 학습자가 b19에 `integrator="implicitfast"`를 넣어 돌린 결과가 원래와 똑같습니다(0.101m, 0.32m, 7.86e+05m). implicitfast는 속도에 비례하는 힘(감쇠, 액추에이터의 kv)만 안정하게 다루는데, 이 장면의 힘은 위치에 비례하는 용수철 힘뿐이기 때문입니다. 이 장면을 고치는 방법은 timestep을 2/ω보다 작게 하는 것입니다. implicitfast가 효과를 보는 경우는 b20(큰 감쇠)입니다. 자세한 유도는 17차시에 있습니다.
3. **슬라이드 16 "XML 안에 적는 각도는 도".** 대부분 맞지만 예외가 있습니다. 액추에이터의 `ctrlrange`는 변환되지 않고 적은 숫자 그대로 ctrl과 같은 단위(경첩이면 라디안)로 쓰입니다. 확인 결과: `<joint range="-150 150"/>`은 모델 안에 [−2.618, 2.618]rad로 저장되고, `ctrlrange="-3.14 3.14"`는 [−3.14, 3.14] 그대로 저장됩니다. 팔장면의 `ctrlrange="-3.14 3.14"`가 라디안인 이유입니다.

### 학습자 로컬 파일과 원본의 차이 (`C:/opt/sesac/robotics/src/04-mujoco-basics`)

커밋되지 않은 수정 6개와 새 파일 5개가 있습니다. 대부분 슬라이드의 실습 문제를 직접 해 본 흔적입니다. 이 노트의 설명은 원본(커밋 판) 기준입니다.

- `b05_geom_mass.py`: `small_box`(size 0.05)를 더했습니다. 결과 1.000kg. 슬라이드 29 실습 3의 답입니다(한 변 0.1m, 부피 0.001m³ × 1000 = 1kg).
- `b08_free_fall.py`: 간격 목록에 0.004를 더했습니다. 결과 −19.620mm. 슬라이드 29 실습 1의 답입니다(간격을 2배로 하면 차이도 2배, 약 2cm).
- `b09_slope.py`: 마찰 0.2, 0.35, 0.37을 더했습니다. 결과 0.2 → 0.757m(식 0.756m), 0.35 → 0.074m(식 0.064m), 0.37 → 0.020m(식 0). 슬라이드 29 실습 2의 답입니다. 경계값 tan 20° = 0.364 근처에서는 식과 1cm 넘게 어긋납니다. 0.37은 멈춰야 하는데 2cm를 기어 내려갔습니다. 부드러운 접촉 때문에 생기는 미끄러짐이 경계 근처에서 커집니다.
- `b15_position_kp.py`: kp 목록에 50, 200, 1000을 더했습니다. 위 "고쳐 읽을 곳" 1번의 표가 그 결과입니다. 슬라이드 37의 숫자를 직접 확인하려 한 것으로 보입니다.
- `b19_timestep.py`: `integrator="implicitfast"`를 더했습니다. 결과가 바뀌지 않았습니다. "고쳐 읽을 곳" 2번을 보세요.
- `b10_bounce.py`, `b15`, `b19`: 글꼴을 `Sarasa Fixed K`로 바꾸고 긴 줄을 black 스타일로 나눴습니다.
- 이름 바꾸기: b05, b08, b09, b15에서 `모델` → `model`, `데이터` → `data`, `간격` → `interval`, `시작` → `start`, `아래쪽` → `down`처럼 일부만 영어로 바꿨습니다. 한글과 영어 이름이 섞여 있으니 영문 코드 단계에서 모두 정리합니다.
- 새 파일: `arm_scene.py`는 슬라이드 21의 뼈대 코드를 그대로 친 것입니다(v03과 같은 일). `b01_hello.xml`, `b02_first_schene.xml`(파일 이름 오타 schene), `b05_geom_mass.xml`, `arm_scene.xml`은 예제의 XML을 파일로 저장한 것입니다. 슬라이드 7의 팁(XML을 저장해 `python -m mujoco.viewer` 창에 끌어다 놓기)을 따라 한 것으로 보입니다.
- 저장소 맨 위의 `MUJOCO_LOG.TXT`는 b20의 불안정 경고가 쌓인 파일입니다(4.9절 설명 그대로).

### 영어 이름 대응표 (다음 단계의 영문 코드용)

학습자가 2장에서 이미 `rotation_tools.py`, `quaternion_tools.py`, `gyro_data.py`를 쓰고 있으므로 같은 관례를 따릅니다. XML 안의 이름(body, geom, sensor, class, texture 이름)도 영어로 바꿉니다. 출력 문자열도 영어로 씁니다.

| 원본 | 영어 | 원본 | 영어 |
|---|---|---|---|
| 팔장면.py | arm_scene.py | 그림도구.py / 프레임격자 | frame_tools.py / frame_grid |
| 회전도구.py / 깔끔 | rotation_tools.py / tidy | 쿼터니언도구.py / 곱 / 사이각 | quaternion_tools.py / quat_multiply / angle_between |
| 자이로데이터.py / 증분_쿼터니언 | gyro_data.py / incremental_quaternion | 손끝_계산 | tip_position |
| 모델 / 데이터 / 렌더러 | model / data / renderer | 프레임들 / 시각들 / 초당_프레임 | frames / times / FPS |
| 간격 / 마찰 / 기울기_도 | timestep / friction / slope_deg | 아래쪽 / 법선 / 간_거리 | downhill / normal / distance |
| 상자 / 공 / 막대 / 쇠공 / 스티로폼 | box / ball / rod / steel_ball / foam_box | 문 / 경첩 / 서랍 / 레일 / 눈알 / 구관절 / 주사위 / 자유 / 선반 | door / hinge / drawer / rail / eyeball / ball_joint / die / free / shelf |
| 얼음 / 격자 / 바닥재 / 나무상자 | ice / grid / floor_mat / wood_box | 가속도 / 자이로 / 접촉 / 상자위치 / 어깨각도 / 어깨속도 | accel / gyro / touch / box_pos / shoulder_angle / shoulder_vel |
| 응답 / 그냥 / 감쇠 | response / undamped / damped | 실시간_배수 / 걸음_수 / 상자_장면 | realtime_factor / n_steps / boxes_scene |
| 받침 / 목표들_도 / 머무는_시간 | base / targets_deg / hold_time | 상자와_닿은_것 / 사건 / 찍을_시각 / 비율 | geoms_touching_block / events / snapshot_times / ratio |
| 장면_만들기 / 제어 / 창_없이_실행 / 창으로_실행 | make_scene / control / run_headless / run_with_viewer | 제어_루프 / 그래프_저장 / 뼈대_실행 / 처짐_재기 / 공_위치 / 놓고_진행 | control_loop / save_plot / run_skeleton / measure_sag / ball_position / release_and_step |
| 팔_높이 / L1, L2 | ARM_HEIGHT / L1, L2 | 진자_XML / 틀 / 액추 | PENDULUM_XML / TEMPLATE / ACTUATORS |

주의: 학습자 폴더에는 이미 `arm_scene.py`라는 새 파일(뼈대 코드)이 있습니다. 영문 코드 세트는 `self-study/robotics/en/` 아래에 따로 만들므로 충돌하지 않지만, 학습자가 두 파일을 헷갈리지 않게 README에 한 줄 적어 두면 좋습니다.

### 공통 기호

- $h$: 한 걸음의 시간 간격(`timestep`, 기본 0.002초). $t = nh$는 $n$걸음 뒤의 시각입니다.
- $g = 9.81\,\mathrm{m/s^2}$: 중력 가속도. MuJoCo의 중력 벡터는 $(0, 0, -g)$, $+z$가 위입니다.
- $q$: 관절 값을 모은 배열 `qpos`, $\dot q$: 속도 배열 `qvel`, $\ddot q$: 가속도 `qacc`.
- $u$: 액추에이터 명령 `ctrl`, $\tau$: 관절에 걸리는 토크(N·m).
- $k_p$, $k_v$: position 액추에이터의 단단함과 감쇠. $\zeta$(제타): 감쇠비(damping ratio).
- $\omega$: 각진동수(rad/s), $\omega_n = \sqrt{k/m}$: 고유 각진동수.
- 쿼터니언은 MuJoCo 순서 그대로 $[w, x, y, z]$로 씁니다.

### 슬라이드 쪽수와 원고 위치 한눈에 보기

| 차시 | 슬라이드 쪽 | 원고 위치 (04-mujoco-basics.md 행) | 예제 |
|---|---|---|---|
| 13 | 4 표지, 5 설치, 6 MuJoCo란, 7 뷰어, 8 진자 코드, 9 실행 방식 둘, 10 로봇 부품, 11 XML 문법, 12 첫 장면, 13 MJCF 구조, 14 바디 안의 바디, 15 태그 속성, 16 단위, 17 크기와 질량 | 들어가며 14~59, 4.1 "연극 대본처럼" 63~119, 4.2 "모양의 크기와 질량" 218~263 | v01, b01, v05, b02, arm_scene.py, b05 |
| 14 | 18 표지, 19 4단 구조, 20 Model과 Data, 21 뼈대 코드, 22 qpos 칸, 23 step과 forward | 4.1 "설계도와 지금 상태" 121~168, 4.2 "qpos의 자리" 172~216, 4.3 "mj_step과 mj_forward" 311~366 | b02, b03, v03, b04, b07 |
| 15 | 24 표지, 25 Renderer, 26 동영상, 27 자유 낙하, 28 비탈과 튀는 공, 29 실습, 30 확인, 31 정리 | 4.3 검산 368~508, 4.4 510~675 | b11, b12, b08, b09, b10 |
| 16 | 32 표지, 33 제어 루프, 34 위치와 자세, 35 관절과 액추에이터, 36 액추에이터 세 종류, 37 kp와 dampratio | 4.5 677~744, 4.6 746~888 | v02, b13, v04, b14, b15 |
| 17 | 38 표지, 39 센서, 40 접촉, 41 timestep | 4.7 890~1034, 4.8 1036~1120, 4.9 1122~1281 | b16, b18, b19, b20 |
| 18 | 42 표지, 43 제원표, 44 조립 ①, 45 조립 ②, 46 조립 ③, 47 실습, 48 확인, 49 정리 | 4.10 1283~1533, 4.11 1535~1550 | arm_scene.py, b22, b23, b24, v01 --arm |

교재에만 있고 슬라이드에는 없는 것: 4.2 "기본값과 재질"(265~307행, b06), 4.4 "대화형 뷰어" 일부(663~675행), 4.7 "2장 방식으로 자이로 쌓기"(979~1034행, b17), 4.9 "적분기 고르기"의 표와 설명(1189~1239행, b20은 슬라이드 41 아래에 이름만 있음), 4.9 "실제 시간보다 몇 배 빠를까?"(1241~1281행, b21).

---

## 13차시: 장면을 글로 적는다 (슬라이드 4~17, 원고 들어가며 · 4.1 · 4.2)

- 학습 목표(슬라이드 4): MuJoCo가 무엇이고 왜 쓰는지 말한다. 로봇 부품(링크, 관절, 모터, 센서)을 MJCF 태그와 짝짓는다. XML로 공 하나가 있는 장면을 적고 크기와 질량을 읽는다.
- 예제: `v01_viewer_pendulum.py`, `b01_hello.py`, `v05_pendulum_numbers.py`, `b02_first_scene.py`, `arm_scene.py`, `b05_geom_mass.py` (교재만: `b06_default_asset.py`)

### 이 차시가 푸는 문제

3장에서는 팔을 숫자로만 다뤘습니다. 관절 각도를 넣으면 손끝 위치가 나오는 계산이었고, 시간도 힘도 부딪힘도 없었습니다. 진짜 팔은 무게가 있어서 처지고, 모터가 힘을 내야 움직이고, 탁자 위 물건에 부딪힙니다. 이것을 진짜 로봇 없이 연습하려면 시간, 힘, 충돌을 계산해 주는 프로그램이 필요합니다. 그 프로그램이 물리 엔진(physics engine)이고, MuJoCo는 그중 하나입니다. 13차시는 그 엔진에게 "무대에 무엇이 있는가"를 알려 주는 글, 즉 장면 파일(MJCF)을 적는 법을 배웁니다.

### 설치와 실행 확인 (슬라이드 5)

```bash
pip install mujoco numpy scipy matplotlib pillow     # once, the first time
python -c "import mujoco; print(mujoco.__version__)" # success if a version number prints
```

- 슬라이드는 "Python 3.10 이상(3.11~3.13 권장)"이라고 했지만 학습자 프로젝트는 3.14이고 MuJoCo 4.0.1이 잘 돌아갑니다.
- 예제가 한글 이름 모듈(`팔장면.py`, `그림도구.py`)을 불러 쓰므로 반드시 `04-mujoco-basics` 폴더 안에서 실행합니다. 밖에서 실행하면 `ModuleNotFoundError`가 납니다. 파이썬은 실행한 스크립트가 있는 폴더를 모듈 검색 경로 맨 앞에 넣기 때문입니다.
- 이 PC에서는 학습자의 `.venv`가 리눅스용으로 바뀌어 있습니다(0절). Windows에서 다시 돌리려면 `uv sync`로 Windows용 환경을 새로 만들어야 합니다. 이 노트를 만들 때는 저장소를 건드리지 않으려고 임시 폴더에 따로 깔았습니다.

### MuJoCo란 (슬라이드 6)

물리 엔진은 "지금 상태(위치, 속도)와 힘을 알면 아주 짧은 시간 뒤의 상태를 계산하는 프로그램"입니다. MuJoCo는 Multi-Joint dynamics with Contact의 줄임말로, 관절이 많은 몸과 접촉을 빠르게 계산하는 데 강합니다. 2012년 Emo Todorov가 만들었고, 2021년 Google DeepMind가 Apache 2.0으로 무료 공개했습니다.

시뮬레이터로 먼저 연습하는 이유는 네 가지입니다(슬라이드 6). 부서지지 않는다, 빠르다(실제 시간의 수백~수천 배), 똑같이 반복된다(같은 입력이면 같은 결과), 모든 값이 보인다(힘, 속도, 접촉점까지). 원고의 Q&A 상자는 다른 시뮬레이터(Gazebo, Isaac Sim, PyBullet)도 소개합니다.

### 뷰어로 첫 만남, 진자 하나 (슬라이드 7, 8, 원고 들어가며)

예제 `b01_hello.py`는 천장 1m 높이에 매단 0.5m 진자(pendulum)를 옆으로 90도 들었다가 놓고, 0.2초마다 각도를 찍습니다.

```python
xml = """
<mujoco>
  <worldbody>
    <body pos="0 0 1">                                 <!-- pivot at (0, 0, 1) -->
      <joint type="hinge" axis="0 1 0"/>               <!-- rotates about y -->
      <geom type="sphere" pos="0 0 -0.5" size="0.05"/> <!-- ball 0.5 m below -->
    </body>
  </worldbody>
</mujoco>
"""
model = mujoco.MjModel.from_xml_string(xml)
data = mujoco.MjData(model)
data.qpos[0] = np.deg2rad(90)            # start angle
for _ in range(6):
    print(f"{data.time:.1f} s: angle {np.rad2deg(data.qpos[0]):6.1f} deg")
    for _ in range(100):                 # 100 steps x 0.002 s = 0.2 s
        mujoco.mj_step(model, data)
```

실행 출력(원고와 같음):

```text
0.0초: 각도   90.0도
0.2초: 각도   67.5도
0.4초: 각도    6.6도
0.6초: 각도  -58.7도
0.8초: 각도  -89.2도
1.0초: 각도  -75.3도
```

줄마다 하는 일(슬라이드 8의 번호): ① `body`는 회전 중심 (0, 0, 1), ② `joint`는 도는 축 y, ③ `geom`은 회전 중심에서 0.5m 떨어진 공, ④ `qpos[0]`은 처음 각도 90°, ⑤ `mj_step` 한 번은 0.002초 진행입니다(100번이면 0.2초). 0도는 공이 회전 중심 바로 아래 (0, 0, 0.5)에 매달린 자세입니다.

**수학: 진자 운동 방정식과 주기 (슬라이드가 건너뛴 부분).** 회전 중심에서 공 중심까지 거리를 $\ell = 0.5$m, 공의 반지름을 $r = 0.05$m, 질량을 $m$이라 하면, 중력이 공을 아래로 당겨 만드는 토크는 $-mg\ell\sin\theta$입니다($\theta$는 맨 아래에서 잰 각도). 회전의 뉴턴 법칙 "토크 = 관성 모멘트 × 각가속도"를 쓰면

$$
I\ddot\theta = -mg\ell\sin\theta,\qquad I = m\left(\ell^2 + \tfrac{2}{5}r^2\right)
$$

입니다. $I$의 둘째 항은 공 자체의 크기 때문에 생기는 관성입니다(평행축 정리, parallel axis theorem). 각도가 작으면 $\sin\theta \approx \theta$라서 단진동이 되고 주기는

$$
T_0 = 2\pi\sqrt{\frac{I}{mg\ell}} = 2\pi\sqrt{\frac{0.25 + 0.001}{9.81 \times 0.5}} \approx 1.421\text{초}
$$

입니다. 질량 $m$은 위아래에서 약분되어 주기에 영향을 주지 않습니다. 90도처럼 크게 흔들면 $\sin\theta \approx \theta$가 맞지 않아 주기가 길어집니다. 90도에서 놓은 진자의 주기는 작은 각도 주기의 약 1.18배라서 $1.421 \times 1.18 \approx 1.678$초이고, 맨 아래를 처음 지나는 시각은 그 1/4인 약 0.419초입니다. 실제로 MuJoCo에서 잰 값은 0.420초입니다. 출력에서 "0.4초를 조금 넘겨 0도를 지난다"는 원고 설명의 근거가 이것입니다. 마찰이 없어서 0.8초에 반대편 −89.2°까지 거의 처음 높이만큼 올라갑니다(에너지 보존).

`v05_pendulum_numbers.py`는 슬라이드 8 그림의 숫자를 직접 출력합니다.

```text
0도  공 위치: [0.  0.  0.5]
90도 공 위치: [-0.5  0.   1. ]
0.2초 뒤 각도 67.5도, 공 위치 [-0.462  0.     0.809]
```

90도에서 공이 $-x$쪽으로 가는 이유: y축으로 +90° 돌리는 회전 $R_y(90^\circ)$를 공의 자리 $(0, 0, -0.5)$에 곱하면 $(-0.5, 0, 0)$이 되고, 회전 중심 $(0, 0, 1)$을 더하면 $(-0.5, 0, 1)$입니다. 2장의 $R_y$ 그대로입니다.

**대화형 뷰어.** `v01_viewer_pendulum.py`는 같은 진자를 창에 띄웁니다(`--arm`을 붙이면 18차시의 팔 장면). 핵심 코드는 세 줄입니다.

```python
with mujoco.viewer.launch_passive(model, data) as viewer:
    while viewer.is_running():           # until the window is closed
        mujoco.mj_step(model, data)      # 0.002 s
        viewer.sync()                    # show the new state
```

v01은 여기에 "실제 시간에 맞춰 잠깐 쉬기"(`time.sleep`)를 더했습니다. 계산이 실제보다 수천 배 빠르기 때문에 쉬지 않으면 진자가 눈에 보이지 않을 만큼 빨리 움직입니다. 마우스 조작: 왼쪽 드래그 회전, 오른쪽 드래그 이동, 휠 확대, Space 멈춤, Backspace 처음으로. macOS에서는 `python` 대신 `mjpython`으로 실행해야 창이 열립니다. Windows와 리눅스는 `python`으로 됩니다.

이번에는 창을 띄울 수 없어 `--headless`로만 확인했습니다.

```text
5.0초 뒤 진자 각도: 89.4도          # python v01_viewer_pendulum.py --headless
5.0초 뒤 상자 위치: [0.194 0.461 0.03 ]   # python v01_viewer_pendulum.py --arm --headless
```

v01의 진자는 줄(질량 0인 캡슐)과 바닥을 더한 것 말고는 b01과 같습니다. 5초 뒤 89.4°인 것은 주기 약 1.678초의 거의 3배(5.03초)에 가깝기 때문입니다.

### 두 가지 실행 방식: 보기와 재기 (슬라이드 9)

| | 뷰어(창) | 스크립트(교재 방식) |
|---|---|---|
| 결과 | 눈으로 보는 움직임 | 숫자 출력, PNG·GIF 파일 |
| 정답과 비교 | 어렵다(눈대중) | 공식과 바로 채점 |
| 반복 | 마우스·타이밍마다 다르다 | 매번 같은 숫자 |
| 속도 | 실제 시간에 맞춤 | 실제보다 빠름 |
| 창 없는 환경 | 안 됨 | 어디서나 |

슬라이드의 요약은 "뷰어는 움직인다를 보여 주고, 스크립트는 얼마나, 언제를 잰다"입니다. 장면을 처음 만들 때는 뷰어로 돌려 보며 고치고, 수업 실습과 보고서용 숫자는 스크립트로 얻습니다.

### 로봇은 무엇으로 이루어지나 (슬라이드 10)

| 로봇 부품 | 하는 일 | MJCF 태그 |
|---|---|---|
| 링크(link) | 모양과 무게를 가진 뼈대 | `body` + `geom` |
| 관절(joint) | 링크가 움직일 수 있는 방향 | `joint` |
| 액추에이터(actuator, 모터) | 관절에 힘을 준다 | `actuator` 안의 `motor`, `position`, `velocity` |
| 센서(sensor) | 각도, 가속도, 닿음을 잰다 | `sensor` |
| 측정점 | 위치를 읽을 점(질량 없음) | `site` |
| 제어기(controller) | 목표를 정해 모터에 보낸다 | 우리가 쓰는 파이썬 코드 |
| 로봇 아닌 것 | 상자, 탁자, 바닥 | `body` / `geom` |

### XML 문법 기초 (슬라이드 11)

- `<태그>`로 열고 `</태그>`로 닫습니다. 안에 넣을 것이 없으면 `<freejoint/>`처럼 한 줄로 스스로 닫습니다.
- 속성(attribute)은 `이름="값"`입니다. 값은 항상 큰따옴표로 감싸고, 숫자 여러 개는 띄어쓰기로 구분합니다(`pos="0 0 1"`).
- 태그 안에 넣은 태그는 그 태그의 자식입니다. 파이썬과 달리 들여쓰기는 의미가 없고, 어느 태그 안에 있느냐가 부모와 자식을 정합니다.
- 주석은 `<!-- ... -->`입니다.
- 자주 나는 실수: 닫는 태그 빠짐, 따옴표 빠짐(`size=0.1`), 대소문자 다름(`<Body>`). 실행하면 `XML Error`와 줄 번호가 나옵니다.

### 4.1 첫 장면 파일: 바닥 위 1m에 공 하나 (슬라이드 12, `b02_first_scene.py`)

```xml
<mujoco model="first scene">
  <option timestep="0.002" gravity="0 0 -9.81"/>   <!-- physics settings -->
  <worldbody>
    <light pos="0 0 3" dir="0 0 -1"/>              <!-- used only when rendering -->
    <geom name="floor" type="plane" size="2 2 0.1" rgba="0.8 0.8 0.8 1"/>
    <body name="ball" pos="0 0 1">
      <freejoint/>
      <geom name="ball_geom" type="sphere" size="0.1" rgba="0.9 0.3 0.2 1"/>
    </body>
  </worldbody>
</mujoco>
```

실행 출력:

```text
시간 간격  : 0.002 초
중력       : [ 0.    0.   -9.81]
몸체 수    : 2 (world 포함)
모양 수    : 2
관절 수    : 1
qpos 길이  : 7 / qvel 길이: 6
공의 질량  : 4.189 kg
```

출력에서 볼 것:

- 몸체 수가 2인 이유: 우리가 적은 `ball` 하나와, MuJoCo가 늘 0번으로 두는 `world` 몸체입니다. 바닥 평면은 `worldbody`에 바로 놓인 모양이라 따로 몸체가 없고 세계에 고정됩니다.
- `body`는 위치와 자세만 있고 보이지 않습니다. 그 안에 `geom`을 넣어야 모양과 질량이 생깁니다. 슬라이드의 요약: 링크 = body(위치) + geom(모양). 사람으로 치면 body는 뼈대, geom은 살입니다.
- `qpos` 7칸, `qvel` 6칸: 자유 관절(free joint)은 위치 3개 + 자세 쿼터니언 4개 = 7, 속도는 이동 3개 + 회전 3개 = 6입니다. 자세는 숫자 4개인데 회전 속도가 3개인 이유는 2장에서 본 대로 각속도가 회전 벡터(축 방향 × 빠르기)라서입니다.
- 질량 4.189kg: 질량을 적지 않으면 MuJoCo는 물의 밀도 $\rho = 1000\,\mathrm{kg/m^3}$로 부피에서 질량을 계산합니다. 반지름 0.1m 공은 $\tfrac43\pi(0.1)^3 \times 1000 = 4.189$kg입니다. 볼링공만큼 무겁습니다.

원고 4.1의 요소 표를 줄이면: `<mujoco>` 맨 바깥, `<option>` 물리 설정, `<worldbody>` 무대, `<light>` 조명(그림 찍을 때만), `<geom>` 모양(충돌·질량·겉모습), `<body>` 몸체(위치·자세), `<freejoint/>` 관절.

### MJCF 구조: 팔장면.py 뜯어 보기 (슬라이드 13, 14)

18차시에 완성할 팔 장면의 뼈대를 미리 봅니다.

```xml
<mujoco model="planar 2-joint arm">
  <option timestep="0.002" integrator="implicitfast"/>
  <default> common values for joints and motors (hinge, z axis, kp 50) </default>
  <worldbody>
    <geom name="floor" type="plane" .../>                   <!-- 8 -->
    <geom name="table" type="box" .../>                     <!-- 7 -->
    <body name="base" pos="0 0 0.45">
      <body name="upper">                                   <!-- 1 upper arm -->
        <joint name="shoulder"/>                            <!-- 3 -->
        <geom type="capsule" fromto="0 0 0 0.30 0 0"/>
        <body name="lower" pos="0.30 0 0">                  <!-- 2 forearm -->
          <joint name="elbow"/>                             <!-- 4 -->
          <geom type="capsule" fromto="0 0 0 0.25 0 0"/>
          <site name="tip" pos="0.25 0 0"/>                 <!-- 5 fingertip -->
    ...
    <body name="block" pos="0.4 0.15 0.43"> <freejoint/> <geom type="box" size="0.03 0.03 0.03"/> </body>  <!-- 6 -->
  </worldbody>
  <actuator> <position joint="shoulder"/> <position joint="elbow"/> </actuator>
</mujoco>
```

**바디 안의 바디(슬라이드 14).** body마다 자기 좌표축(빨강 x, 초록 y, 파랑 z)이 붙어 있고, 그 시작점이 원점입니다. 자식 body의 `pos`는 부모 원점에서 부모 축 방향으로 잽니다. 그래서 부모가 돌면 자식도 같이 돕니다. 3장의 변환 사슬과 같은 생각입니다.

$$
T_{\text{world, lower}} = T_{\text{world, base}}\;T_{\text{base, upper}}(\theta_1)\;T_{\text{upper, lower}}(\theta_2)
$$

- `base`는 세계 기준 (0, 0, 0.45)에 있습니다.
- `upper`는 `pos`가 없으니 base 원점과 같은 자리이고, 여기서 `shoulder` 관절이 돕니다.
- `lower`는 upper의 x축으로 0.30m 떨어진 곳(위팔 끝)이고, 여기서 `elbow`가 돕니다.
- `tip` 사이트는 lower의 x축으로 0.25m 떨어진 곳(아래팔 끝)입니다.
- `fromto="0 0 0 0.30 0 0"`은 두 점 사이에 캡슐(양 끝이 둥근 막대)을 그립니다. 굵기는 `size`(반지름)입니다.

**태그별 주요 속성(슬라이드 15)과 안 적었을 때의 기본값.**

| 태그 | 주요 속성 | 안 적으면 |
|---|---|---|
| option | `timestep`, `gravity`, `integrator` | 0.002 · 0 0 −9.81 · Euler |
| body | `name`, `pos`, `euler` | 부모 원점, 회전 없음 |
| geom | `type`(plane, box, sphere, capsule, cylinder), `size`, `fromto`, `rgba`, `mass`, `density`, `friction` | 마찰 1, 밀도 1000 |
| joint | `type`(hinge, slide, ball, free), `axis`, `range`, `damping` | hinge, z축, 범위 없음 |
| site | `name`, `pos`, `size` | 질량 없는 표시점 |
| actuator | `<position joint="..." kp="50"/>`, `motor`, `velocity`, `ctrlrange` | |
| sensor | `<accelerometer site="imu"/>`, `gyro`, `touch`, `jointpos` | |
| default | `<joint damping="0.05"/>`처럼 태그 이름과 속성만 | 아래에서 안 적은 속성의 공통값 |

### 좌표와 단위 약속 (슬라이드 16)

- 길이 m, 질량 kg, 시간 s, 힘 N, 토크 N·m. 1kg의 무게는 $1 \times 9.81 = 9.81$N입니다.
- $z$가 위입니다. 바닥이 $x$–$y$ 평면이고 중력 `"0 0 -9.81"`은 아래($-z$)로 9.81m/s²입니다.
- 코드에서 넣고 읽는 각도는 라디안, XML 안에 적는 각도(`euler`, joint `range`)는 도입니다. `np.deg2rad(90)` = 1.571, `np.rad2deg(q)`로 바꿉니다.
- 예외: 액추에이터의 `ctrlrange`는 바뀌지 않고 ctrl과 같은 단위(경첩이면 라디안)로 읽힙니다. 0절 "고쳐 읽을 곳" 3번에서 확인한 내용입니다.

### 4.2 모양의 크기와 질량 (슬라이드 17, `b05_geom_mass.py`)

`size`는 모양마다 뜻이 다르고, 대부분 **반 길이(반지름)** 입니다.

| type | size의 뜻 |
|---|---|
| sphere | 반지름 |
| capsule | 반지름, 반 길이 (또는 `fromto`로 양 끝점을 주고 반지름만) |
| cylinder | 반지름, 반 높이 |
| box | x, y, z 방향의 반 길이 |
| plane | x, y 방향 반 길이, 그림의 격자 간격 |

실행 출력:

```text
질량   8.000 kg ← 상자
질량   4.189 kg ← 공
질량   0.662 kg ← 막대
질량   0.160 kg ← 스티로폼
질량  30.000 kg ← 쇠공
상자 geom의 size: [0.1 0.1 0.1] → 한 변 0.2 m
```

**수학: 부피에서 질량으로.** 질량 = 밀도 × 부피, 기본 밀도 1000kg/m³입니다.

- 상자 `size="0.1 0.1 0.1"`: 한 변이 $2 \times 0.1 = 0.2$m이므로 $V = 0.2^3 = 0.008\,\mathrm{m^3}$, $m = 8$kg.
- 공 반지름 0.1: $V = \tfrac43\pi r^3 = 0.004189$, $m = 4.189$kg.
- 캡슐 `fromto` 길이 0.5m, 반지름 0.02: 원기둥 부분 $\pi r^2 L = \pi(0.02)^2(0.5) = 0.000628$, 양 끝 반구 두 개를 합치면 공 하나 $\tfrac43\pi(0.02)^3 = 0.0000335$. 합 $0.000662\,\mathrm{m^3}$이라 0.662kg.
- 스티로폼 `density="20"`: $0.008 \times 20 = 0.16$kg.
- 쇠공 `mass="30"`: 적은 값이 그대로 질량. 실제 로봇을 흉내 낼 때는 제조사가 알려 준 질량을 `mass`로 적는 경우가 많습니다.

MuJoCo는 모양에서 질량과 관성(돌리기 어려운 정도)을 함께 계산합니다. 사이트(site)는 모양처럼 몸체에 붙지만 충돌도 질량도 없는 표시점입니다. 손끝 위치를 읽거나 센서를 달 자리에 씁니다.

### 교재에만 있음: 기본값과 재질 (원고 4.2 "기본값과 재질", `b06_default_asset.py`)

```xml
<default>
  <geom friction="0.8 0.005 0.0001" rgba="0.6 0.6 0.6 1"/>
  <default class="ice"> <geom friction="0.05 0.005 0.0001" rgba="0.7 0.9 1 1"/> </default>
</default>
```

실행 출력:

```text
바닥: 마찰 0.80, 색 [0.6 0.6 0.6 1. ], 재질 번호 0
나무: 마찰 0.80, 색 [0.6 0.6 0.6 1. ], 재질 번호 -1
얼음: 마찰 0.05, 색 [0.7 0.9 1.  1. ], 재질 번호 -1
```

- 맨 바깥 `<default>`는 모든 geom에 적용되고, `class="ice"`를 단 geom만 안쪽 묶음 값을 받습니다. 안쪽 묶음은 바깥 값을 물려받고 적은 값만 덮어씁니다. CSS 스타일 묶음과 비슷합니다.
- 마찰 숫자 세 개는 미끄러짐, 비틀림(제자리 돌기), 굴림 마찰입니다. 기본값은 `1 0.005 0.0001`이고 보통 첫째만 바꿉니다. 두 모양이 닿으면 둘 중 큰 값을 씁니다.
- `<asset>`의 texture와 material은 겉모습만 바꿉니다. 바닥의 재질 번호 0은 "0번 material을 입었다", −1은 "재질 없음"입니다. 물리 계산에는 영향이 없습니다.
- MuJoCo Menagerie(Google DeepMind의 공개 저장소)에 유명한 로봇의 MJCF가 이런 식으로 정리되어 있습니다.

### 자주 하는 실수 (13차시)

- `box`의 `size`에 한 변 길이를 적는 실수. `size="0.1 0.1 0.1"`은 한 변 0.2m, 8kg 상자입니다. 한 변 10cm를 원하면 `size="0.05 0.05 0.05"`(1kg)입니다.
- 관절 달린 `body`에 `geom`을 빼먹는 실수. 질량이 0이라 모델을 만들 때 `ValueError: Error: mass and inertia of moving bodies must be larger than mjMINVAL`이 납니다(이번에 직접 확인).
- XML 문법 오류의 실제 메시지(이번에 확인): `<Body>`처럼 대소문자가 틀리면 `XML Error: Schema violation: unrecognized element`, 따옴표를 빼면(`size=0.1`) `XML parse error ... XML_ERROR_PARSING_ATTRIBUTE`, 없는 이름으로 꺼내면(`model.body("nope")`) `KeyError: Invalid name 'nope'. Valid names: [...]`.
- XML의 `euler="0 0 30"`(도)와 코드의 `qpos`(라디안)를 섞는 실수.
- 예제 폴더 밖에서 실행해 `ModuleNotFoundError: 팔장면`을 보는 실수.
- 뷰어를 macOS에서 `python`으로 실행해 창이 안 뜨는 실수(`mjpython`으로 실행).

### 맞는 위키백과 문서

Pendulum (mechanics), Parallel axis theorem, XML, MuJoCo.

---

## 14차시: 설계도, 상태, 시간 (슬라이드 18~23, 원고 4.1 후반 · 4.2 앞부분 · 4.3 앞부분)

- 학습 목표(슬라이드 18): MuJoCo 프로그램의 4단 구조(XML → Model → Data → 반복)를 그린다. MjModel과 MjData의 차이를 설명하고 qpos에서 관절 값을 꺼낸다. mj_step과 mj_forward를 언제 쓰는지 구분한다.
- 예제: `b02_first_scene.py`, `b03_model_data.py`, `v03_skeleton.py`, `b04_joint_types.py`, `b07_step_forward.py`

### 이 차시가 푸는 문제

13차시에 적은 장면은 글자일 뿐입니다. 이것을 계산할 수 있는 객체로 바꾸고, 시간을 흘리고, 결과를 꺼내는 순서가 있어야 합니다. 그리고 꺼낸 값이 "언제의 값인지"를 알아야 합니다. 이 차시의 가장 중요한 내용은 마지막의 mj_step과 mj_forward 차이입니다. 이것을 모르면 센서나 위치가 한 걸음씩 어긋난 값을 읽게 됩니다.

### MuJoCo 프로그램의 4단 구조 (슬라이드 19)

```text
① XML(글자) → ② MjModel(고정값) → ③ MjData(바뀌는 값) → ④ 반복문: ctrl 넣기 → mj_step → 값 읽기
```

| 함수·속성 | 하는 일 | 언제 |
|---|---|---|
| `mujoco.MjModel.from_xml_string(xml)` | XML 글자 → 설계도 | 처음 한 번 |
| `mujoco.MjData(model)` | 설계도로 상태 만들기 | 설계도 바로 다음 |
| `mujoco.mj_step(model, data)` | 상태를 0.002초 뒤로 | 반복문 안, 매 걸음 |
| `data.ctrl` | 모터에 보낼 명령 칸(모터 수만큼) | 매 걸음 mj_step 전 |
| `data.sensordata` | 센서 값이 한 줄로 이어진 칸 | 17차시 |

팔장면은 모터가 2개라 `data.ctrl`이 2칸이고, 센서가 없어 `sensordata`는 0칸입니다.

### 4.1 MjModel과 MjData (슬라이드 20, `b03_model_data.py`)

원고의 비유는 보드게임입니다. **MjModel은 규칙서와 게임판**(모양, 질량, 관절 종류, timestep, 중력. 게임 중에 바뀌지 않음), **MjData는 지금 판의 상황**(시간 `time`, 위치 `qpos`, 속도 `qvel`, 계산 결과. 걸음마다 바뀜)입니다. 같은 규칙으로 판을 여러 개 벌일 수 있고, 판을 엎고 처음부터 다시 할 수도 있습니다.

```python
model = mujoco.MjModel.from_xml_string(xml)   # blueprint (ball at 1 m, no floor)
a = mujoco.MjData(model)                      # one board
b = mujoco.MjData(model)                      # another board from the same blueprint
for _ in range(250):                          # advance only board a by 0.5 s
    mujoco.mj_step(model, a)
mujoco.mj_resetData(model, a)                 # back to the initial state
model.opt.gravity[2] = -1.62                  # change the rule: Moon gravity
```

실행 출력:

```text
가: 0.5초, 높이 -0.231m
나: 0.0초, 높이 1.000m
되돌린 가: 0.0초, 높이 1.000m
달에서 0.5초 뒤 가: 높이 0.797m
```

출력에서 볼 것과 손 계산:

- `data_a`만 진행했으니 `data_b`는 여전히 0초, 1m입니다. 두 데이터는 서로 다른 판입니다.
- 바닥이 없어서 공이 땅 밑까지 떨어졌습니다. 식으로 $1 - \tfrac12 (9.81)(0.5)^2 = -0.226$m이고, 15차시에서 유도할 반암시적 오일러의 오차 $-\tfrac12 g h t = -\tfrac12(9.81)(0.002)(0.5) = -0.0049$m를 더하면 $-0.231$m로 출력과 같습니다.
- 달 중력: $1 - \tfrac12(1.62)(0.5)^2 = 0.7975$, 오차 $-0.0008$를 더해 0.797m.
- `mj_resetData`는 "되감기"입니다. 같은 실험을 조건만 바꿔 여러 번 할 때 씁니다.
- 모델의 값(`model.opt.gravity`, 질량, 마찰)은 실행 중에도 바꿀 수 있고, 그 모델을 쓰는 모든 데이터에 적용됩니다. 원고는 17장 강화 학습, 20장 sim2real에서 마찰이나 질량을 조금씩 바꿔 가며 학습시키는 방법(도메인 무작위화, domain randomization)이 이 원리라고 미리 알려 줍니다.

`model.opt`는 XML `<option>`의 값이 들어 있는 곳입니다(`model.opt.timestep` → 0.002).

### 기본 뼈대 코드: 팔을 30°, 60°로 (슬라이드 21, `v03_skeleton.py`)

모든 예제가 따르는 최소 코드입니다. 설계도와 상태는 한 번, 명령 넣기와 mj_step은 매 걸음입니다.

```python
model = mujoco.MjModel.from_xml_string(XML)    # ② blueprint (once)
data = mujoco.MjData(model)                    # ③ state (all joints start at 0 deg)
command = np.deg2rad([30, 60])                 # ④ targets: shoulder 30, elbow 60 (rad)
while data.time < 2.0 - 1e-9:                  # ⑤ 2 s = 1000 steps
    data.ctrl[:] = command                     # ⑥ targets into the 2 motors
    mujoco.mj_step(model, data)                # ⑦ advance 0.002 s
mujoco.mj_forward(model, data)                 # recompute xpos for the current angles
print(np.rad2deg(data.qpos[:2]), data.site("tip").xpos)   # ⑧ read
```

실행 출력: `관절 [30. 60.] 도 | 손끝 [0.26 0.4  0.45]`.

손 계산(3장 순기구학): 위팔 0.30m, 아래팔 0.25m에서

$$
x = 0.30\cos 30^\circ + 0.25\cos 90^\circ = 0.260,\qquad y = 0.30\sin 30^\circ + 0.25\sin 90^\circ = 0.15 + 0.25 = 0.40
$$

이고, $z = 0.45$는 팔이 움직이는 평면의 높이(`base`의 높이)입니다.

- 처음 자세는 XML대로 모두 0°입니다. 다른 자세에서 출발하려면 반복문 전에 `data.qpos[0] = np.deg2rad(10)`처럼 넣습니다.
- 읽기 직전의 `mj_forward`가 왜 필요한지는 아래 4.3에서 설명합니다.
- `while data.time < 2.0 - 1e-9`의 `- 1e-9`: 0.002를 1000번 더한 값은 부동소수점 때문에 정확히 2.0이 되지 않습니다. 이번 실행에서는 2.0000000000000013이라 `< 2.0`으로 써도 1000걸음이었지만, 합이 아주 조금 작게 남으면 한 걸음을 더 돕니다. 교재가 `- 1e-9`나 `- 간격/2`를 붙이는 이유입니다.
- 학습자의 `arm_scene.py`가 이 슬라이드 코드를 그대로 친 것입니다.

### 4.2 관절 종류와 qpos 배열의 칸 (슬라이드 22, `b04_joint_types.py`)

`qpos`는 장면의 관절 값을 한 줄로 이은 배열입니다. 관절 종류마다 차지하는 칸 수가 다릅니다.

| 관절 | 움직임 | qpos 칸 | qvel 칸 | 예 |
|---|---|---|---|---|
| hinge | 축 하나로 돈다 | 1 (각도) | 1 | 문 경첩 |
| slide | 축 하나로 미끄러진다 | 1 (거리) | 1 | 서랍 레일 |
| ball | 한 점을 중심으로 어느 방향으로든 돈다 | 4 (쿼터니언) | 3 (각속도) | 눈알 |
| free | 어디로든 움직이고 돈다 | 7 (위치 3 + 쿼터니언 4) | 6 | 던진 주사위 |

실행 출력:

```text
mjJNT_HINGE  qpos[0:1] (1칸), qvel 0번부터 ← 경첩
mjJNT_SLIDE  qpos[1:2] (1칸), qvel 1번부터 ← 레일
mjJNT_BALL   qpos[2:6] (4칸), qvel 2번부터 ← 구관절
mjJNT_FREE   qpos[6:13] (7칸), qvel 5번부터 ← 자유
전체 nq = 13 / nv = 11
선반의 관절 수: 0
```

출력에서 볼 것:

- 관절은 XML에 적힌 순서대로 앞에서부터 붙습니다.
- 구관절이 qpos는 4칸, qvel은 3칸이라 그 뒤로는 qpos 번호와 qvel 번호가 어긋납니다(자유 관절이 qpos는 6번부터, qvel은 5번부터). 그래서 "3번 관절의 위치"를 `qpos[3]`처럼 번호로 꺼내면 틀리기 쉽습니다. `qposadr`(qpos 시작 번호), `dofadr`(qvel 시작 번호)를 쓰거나 이름으로 꺼내는 것이 안전합니다: `data.joint("free").qpos`는 주사위의 7칸만 줍니다.
- 관절이 없는 몸체(선반)는 부모에 용접된 것처럼 붙어 움직이지 않습니다. 칸도 없습니다.

**수학: 쿼터니언이 4칸인 이유와 반각.** 단위 축 $\hat n$을 중심으로 $\theta$만큼 돈 자세를 쿼터니언(quaternion)으로 쓰면

$$
q = \left(\cos\tfrac{\theta}{2},\; \hat n \sin\tfrac{\theta}{2}\right) = (w, x, y, z),\qquad w^2 + x^2 + y^2 + z^2 = 1
$$

입니다. 숫자는 4개지만 길이가 1이라는 조건이 하나 있어서 실제 자유도는 3입니다. 그래서 qpos는 4칸, 회전 속도(qvel)는 3칸입니다. 반각($\theta/2$)이 나오는 이유는 벡터를 돌릴 때 $q\,v\,q^{*}$처럼 $q$를 두 번 곱하기 때문입니다(2장). 예: z축으로 30° → $(\cos 15^\circ, 0, 0, \sin 15^\circ) = (0.966, 0, 0, 0.259)$. 돌지 않은 자세는 $(1, 0, 0, 0)$입니다. 같은 자세를 $q$와 $-q$ 두 가지로 쓸 수 있다는 점도 기억해 두세요.

### 4.3 mj_step과 mj_forward (슬라이드 23, `b07_step_forward.py`)

원고의 비유는 사진기와 캠코더입니다. `mj_forward`는 지금 상태로 계산만 하고 시간은 그대로 두는 사진기, `mj_step`은 계산하고 한 걸음 나아가는 캠코더입니다.

실행 출력:

```text
mj_forward 3번: 시간 0.0, 높이 1.0, z 가속도 -9.81
mj_step 100번: 시간 0.200
  상태 qpos z  : 0.8018
  계산값 xpos z: 0.8058  ← 한 걸음 전 위치
  forward 뒤   : 0.8018
qpos를 바꾼 직후 xpos z: 0.8018
forward 뒤 xpos z     : 0.3
```

**mj_step 안에서 일어나는 순서(슬라이드가 그림으로만 보여 준 부분).**

1. 계산(forward): 지금의 `qpos`, `qvel`로 각 몸체의 세계 위치와 자세(`xpos`, `xquat`, `xmat`), 접촉 목록, 센서 값을 계산합니다. `mj_forward`가 하는 일이 이것입니다.
2. 힘 → 가속도: 중력, 접촉 힘, 액추에이터 힘으로 가속도 `qacc`를 구합니다.
3. 진행(적분): 가속도로 `qvel`, `qpos`를 0.002초 뒤 값으로 고치고 `time`을 늘립니다.

적분이 맨 끝이라서, `mj_step`이 끝난 직후의 `xpos`, 센서 값, 접촉 목록은 걸음을 **시작할 때** 상태로 계산된 값입니다. 출력의 0.8058m가 한 걸음 전 위치인 이유입니다. 확인: 한 걸음 전 시각 0.198초의 높이는 $1 - \tfrac12(9.81)(0.198)(0.200) = 0.8058$입니다(15차시의 반암시적 오일러 식 $z_n = z_0 - \tfrac12 g\,t_n\,t_{n+1}$을 쓴 값).

`qpos`를 손으로 0.3으로 바꾼 마지막 부분도 같은 이야기입니다. `xpos`는 `qpos`에서 계산해 낸 값이라 다시 계산하기 전에는 따라오지 않습니다.

**규칙(원고 4.3):** 지금 상태는 `qpos`와 `qvel`에서 읽고, `xpos`나 센서 값을 읽거나 그림을 찍기 전에는 `mj_forward`를 부릅니다.

| 하고 싶은 일 | 부를 함수 |
|---|---|
| 시간을 한 걸음 진행 | `mj_step` |
| `mj_step` 뒤나 `qpos`를 직접 바꾼 뒤, 위치·센서를 읽거나 그림을 찍기 전 | `mj_forward` |
| 처음 상태로 되돌리기 | `mj_resetData` |

`mj_forward`를 세 번 불러도 시간이 0초 그대로인 것, 그리고 가속도 `qacc`가 −9.81로 채워진 것도 보세요. forward는 "지금 이 상태라면 가속도가 얼마인가"까지 계산합니다.

### 자주 하는 실수 (14차시)

- `qpos[3]`처럼 번호로 관절 값을 꺼내는 실수. 구관절이나 자유 관절이 앞에 있으면 번호가 밀립니다. 이름으로 꺼내세요.
- `mj_step` 직후의 `xpos`, `site(...).xpos`, `sensordata`를 "지금 값"으로 믿는 실수. 한 걸음 전 값입니다.
- `qpos`를 바꾸고 `mj_forward` 없이 `xpos`를 읽는 실수.
- 모델 값을 바꾸면 모든 데이터에 적용된다는 점을 잊는 실수. 실험 조건을 바꾼 뒤 원래대로 돌려놓지 않으면 다음 실험까지 영향을 받습니다.
- 쿼터니언 순서. MuJoCo는 $[w, x, y, z]$, SciPy의 `as_quat()` 기본은 $[x, y, z, w]$입니다. 원고 b13은 `as_quat(scalar_first=True)`로 맞췄습니다.

### 맞는 위키백과 문서

Quaternions and spatial rotation, Physics engine.

---

## 15차시: 사진을 찍고 채점한다 (슬라이드 24~31, 원고 4.3 검산 · 4.4)

- 학습 목표(슬라이드 24): Renderer로 장면을 사진(숫자 배열)으로 받고, 여러 장을 모아 동영상을 만든다. 자유 낙하, 비탈, 튀는 공을 공식과 비교해 시뮬레이터 오차를 설명한다. 실행 전에 결과를 예상하고 돌려서 확인한다.
- 예제: `b11_render.py`, `b12_frames.py`, `b08_free_fall.py`, `b09_slope.py`, `b10_bounce.py`, 도우미 `frame_tools.py`

### 이 차시가 푸는 문제

숫자만으로는 장면이 머리에 잘 그려지지 않습니다. 그래서 화면 없이 사진을 찍는 법을 배웁니다. 그리고 시뮬레이터를 믿기 전에 답을 아는 문제(자유 낙하, 비탈, 튀는 공)로 채점합니다. 실험 장비를 쓰기 전에 장비가 얼마나 정확한지 먼저 재 보는 것과 같습니다.

### 4.4 사진 찍기: Renderer (슬라이드 25, `b11_render.py`)

```python
mujoco.mj_forward(model, data)                        # compute positions before rendering
with mujoco.Renderer(model, 240, 320) as renderer:    # height 240, width 320
    renderer.update_scene(data, camera="front")       # a camera written in the XML
    front = renderer.render()                         # (240, 320, 3) uint8 array
    free_cam = mujoco.MjvCamera()                     # a camera made in code
    free_cam.lookat[:] = [0, 0, 0.1]                  # point to look at
    free_cam.distance = 2.0                           # metres from that point
    free_cam.azimuth, free_cam.elevation = 45, -35    # degrees
    renderer.update_scene(data, camera=free_cam)
    oblique = renderer.render()
```

실행 출력: `이미지: (240, 320, 3) uint8`, `저장: render_cameras.png`. 이 PC에서는 GLFW 백엔드로 정상 렌더링됐습니다(0절).

출력에서 볼 것:

- 사진은 (높이, 너비, 3) 모양의 `uint8` 배열입니다. 픽셀마다 빨강, 초록, 파랑이 0~255로 들어 있습니다. 2권의 CNN이 받던 이미지와 같은 정보라서, 9장 로봇 비전과 17장 강화 학습에서 카메라 이미지를 이렇게 얻습니다.
- 두 종류의 카메라: XML의 `<camera>`로 박아 둔 장면 속 카메라, 코드에서 만드는 자유 카메라(`MjvCamera`).
- 자유 카메라의 `azimuth`(방위, 수평으로 돈 각도)와 `elevation`(고도, 음수면 위에서 내려다봄)은 도 단위입니다. 사람이 마우스로 돌리는 값이라 도를 씁니다.
- 렌더 전에 `mj_forward`: 14차시의 규칙 그대로입니다.
- `with` 문: 블록이 끝나면 그래픽 자원을 정리합니다(컨텍스트 매니저).
- 기본으로 찍을 수 있는 크기는 640×480까지입니다. 더 크게 찍으려면 XML에 `<visual><global offwidth="800" offheight="600"/></visual>`를 넣습니다. v04가 이렇게 했습니다.

**수학: 장면 속 카메라의 `xyaxes` 읽기(원고 설명을 풀어 쓴 것).** `xyaxes`의 여섯 숫자는 카메라의 x축(화면 오른쪽)과 y축(화면 위쪽)을 세계 좌표로 적은 것입니다. 카메라는 자기 $-z$축 방향을 봅니다. 그리고 $z = x \times y$입니다. b11의 front 카메라 `pos="0 -2.2 0.9" xyaxes="1 0 0 0 0.35 1"`이면

$$
z = (1, 0, 0) \times (0, 0.35, 1) = (0, -1, 0.35),\qquad -z = (0, 1, -0.35)
$$

이라서 카메라는 $+y$쪽(장면 가운데)을 보면서 살짝 아래를 내려다봅니다. y축 $(0, 0.35, 1)$은 길이가 1이 아니지만 MuJoCo가 정규화하고 x축과 수직이 되게 고쳐서 씁니다. 2장의 "회전 행렬의 열은 새 축의 방향"과 같은 생각입니다.

### 4.4 여러 장 모으면 동영상 (슬라이드 26, `b12_frames.py`, `frame_tools.py`)

계산은 0.002초마다, 사진은 1/30초마다 한 장 찍습니다. 걸음마다 찍으면 1초에 500장이라 쓸데없이 무겁습니다.

```python
fps = 30
with mujoco.Renderer(model, 240, 320) as renderer:
    while data.time < 1.5:
        mujoco.mj_step(model, data)
        if len(frames) < data.time * fps:          # fewer frames than we should have by now
            mujoco.mj_forward(model, data)         # match the picture to the current state
            renderer.update_scene(data, camera="front")
            frames.append(renderer.render())
            times.append(data.time)
```

실행 출력: `찍은 프레임 수: 46`, `저장: bounce_frames.png`, `저장: bounce.gif`.

- 조건 `len(frames) < data.time * fps`는 "지금까지 찍었어야 할 장수보다 적게 찍었으면 한 장 찍는다"는 뜻입니다. 슬라이드 26은 같은 일을 `next_time` 변수로 썼습니다(`if data.time >= next_time: ...; next_time += 1/30`).
- 46장인 이유: 0초 근처의 첫 장부터 1.5초까지 1/30초마다 한 장이라 $1.5 \times 30 + 1 = 46$입니다.
- 공은 `solref="-10000 -10"`으로 잘 튀게 하고 `qvel[0] = 0.8`로 오른쪽으로 굴려 보냈습니다.
- `frame_tools.py`의 `프레임격자(프레임들, 제목들, 파일, 열=3)`는 여러 장을 행×열로 배치해 PNG로 저장합니다. 행 수는 $\lceil \text{장수} / \text{열} \rceil$을 정수 나눗셈 `(len + 열 - 1) // 열`로 계산합니다.
- GIF는 Pillow의 `Image.save(..., save_all=True, append_images=..., duration=1000 // 30, loop=0)`로 저장합니다. 한 장에 33ms, 무한 반복입니다.

### 대화형 뷰어 (원고 4.4 끝, 슬라이드 7)

```bash
python -m mujoco.viewer                  # empty viewer: drag an XML file onto it
python -m mujoco.viewer --mjcf=arm.xml   # open an XML file directly
```

예제 코드 안의 XML은 파일이 아니므로 `open("arm_scene.xml", "w", encoding="utf-8").write(XML)`로 저장한 뒤 끌어다 놓습니다(슬라이드 7 팁). 이번에는 창을 띄울 수 없어 확인하지 못했습니다.

### 4.3 믿을 수 있나: 자유 낙하 (슬라이드 27, `b08_free_fall.py`)

10m 높이에서 공을 놓고 걸음 간격을 바꿔 가며 1초 뒤를 식과 비교합니다.

```text
간격 0.002초: 높이 차이 -9.810mm (예측 -9.810mm), 속도 차이 6.4e-14m/s
간격 0.001초: 높이 차이 -4.905mm (예측 -4.905mm), 속도 차이 9.8e-14m/s
간격 0.0005초: 높이 차이 -2.453mm (예측 -2.452mm), 속도 차이 7.6e-13m/s
```

출력에서 볼 것: 속도는 식과 사실상 같고(1e-13 수준은 부동소수점 반올림), 높이는 늘 식보다 조금 낮습니다. 간격을 절반으로 줄이면 오차도 정확히 절반입니다.

**수학: 반암시적 오일러(semi-implicit Euler)의 오차 유도(슬라이드가 그림으로만 보여 준 부분).** MuJoCo의 기본 적분기 `Euler`는 한 걸음마다 속도를 먼저 고치고, 그 **새 속도**로 위치를 옮깁니다. 아래 방향을 음수로 두고 $v_0 = 0$, 높이 $z_0$에서 시작하면

$$
v_{k+1} = v_k - g h,\qquad z_{k+1} = z_k + h\,v_{k+1}
$$

입니다. 첫 식에서 $v_k = -g k h$입니다. 이것을 둘째 식에 넣고 $n$걸음을 더하면

$$
z_n = z_0 + h\sum_{k=1}^{n} v_k = z_0 - g h^2 \sum_{k=1}^{n} k = z_0 - \tfrac12 g h^2 n(n+1)
$$

이고, $t = nh$를 쓰면

$$
z_n = z_0 - \tfrac12 g t^2 - \tfrac12 g h t
$$

입니다. 앞의 두 항이 정확한 식이고, 마지막 항 $-\tfrac12 g h t$가 오차입니다. $h = 0.002$, $t = 1$이면 $-\tfrac12(9.81)(0.002)(1) = -0.00981$m $= -9.81$mm로 출력과 같습니다. 오차가 $h$에 비례하니 간격을 반으로 하면 오차도 반입니다. 속도는 $v_n = -g n h = -g t$로 정확하므로 차이가 0입니다.

직관: 계단을 내려갈 때 매 계단에서 "이번 계단 끝의 빠르기"로 한 칸을 간 셈이라, 실제보다 조금씩 더 내려갑니다.

슬라이드 27의 표 확인: 칸을 0.2초로 키운 그림에서 $\tfrac12(9.81)(0.2)(1) = 0.981$m $\approx 98$cm, 0.002초 1cm, 0.001초 0.5cm. 슬라이드의 "1초 뒤 높이 공식 5.095m, MuJoCo 5.085m"도 $10 - 4.905 = 5.095$에서 9.8mm를 뺀 값입니다.

### 4.3 믿을 수 있나: 비탈의 마찰 (슬라이드 28, `b09_slope.py`)

```text
tan 20도 = 0.364 (마찰 계수가 이보다 크면 미끄러지지 않는다)
마찰 0.1: 1초 동안 1.219m 내려감 (식 ½at² = 1.217m)
마찰 0.3: 1초 동안 0.297m 내려감 (식 ½at² = 0.295m)
마찰 0.4: 1초 동안 0.004m 내려감 (식 ½at² = 0.000m)
마찰 0.6: 1초 동안 0.002m 내려감 (식 ½at² = 0.000m)
```

**수학: 비탈 위 상자의 식 유도.** 경사각 $\theta$인 비탈에서 무게 $mg$를 비탈 방향과 수직 방향으로 나누면

- 비탈을 따라 끌어내리는 힘: $mg\sin\theta$
- 비탈을 누르는 힘: $mg\cos\theta$, 그래서 바닥이 받치는 수직항력 $N = mg\cos\theta$
- 마찰이 버틸 수 있는 최대 힘: $\mu N = \mu mg\cos\theta$

입니다. 끌어내리는 힘이 최대 마찰보다 작으면($mg\sin\theta \le \mu mg\cos\theta$, 즉 $\mu \ge \tan\theta$) 멈춰 있고, 크면 그 차이로 미끄러집니다.

$$
ma = mg\sin\theta - \mu mg\cos\theta \;\Rightarrow\; a = g(\sin\theta - \mu\cos\theta),\qquad d = \tfrac12 a t^2
$$

질량이 약분되어 무거운 상자나 가벼운 상자나 같습니다. $\mu = 0.1$이면 $a = 9.81(0.342 - 0.094) = 2.433$, 1초에 1.217m. $\mu = 0.3$이면 $a = 0.590$, 0.295m. MuJoCo와 2mm 안에서 맞습니다.

코드 읽기:

- 비탈은 바닥 평면을 `euler="0 20 0"`(y축으로 20°)으로 기울여 만들었습니다. 2장의 $R_y(20^\circ)$를 x축 $(1, 0, 0)$에 곱하면 $(\cos 20^\circ, 0, -\sin 20^\circ)$라서 +x쪽이 아래로 기울고, 이 벡터가 코드의 `downhill`입니다. 면에 수직인 방향은 z축 $(0,0,1)$을 돌린 $(\sin 20^\circ, 0, \cos 20^\circ)$이고 코드의 `normal`입니다.
- 상자 중심을 면에서 0.1m(반 길이) 띄우려고 `start = 0.1 * normal`에 놓았습니다.
- 간 거리는 위치 변화와 `downhill`의 내적입니다(비탈 방향 성분만 뽑기).

**멈춰야 할 상자가 기어 내려가는 이유.** $\mu = 0.4, 0.6$은 $\tan 20^\circ = 0.364$보다 커서 멈춰야 하는데 4mm, 2mm 내려갔고, 시간을 더 주면 같은 빠르기로 계속 내려갑니다. MuJoCo는 계산을 안정적으로 하려고 접촉과 마찰을 일부러 조금 말랑하게(soft) 다룹니다. 그래서 정지 마찰이 완벽하게 붙잡지 못합니다. 원고는 `<option cone="elliptic" impratio="10"/>`을 더하면 0.000m가 된다고 했고, 이번에 확인한 값은 $\mu = 0.37, 0.4, 0.6$ 모두 0.0002m입니다(기본 설정에서는 0.020, 0.0038, 0.0017m). 마찰을 원뿔 모양으로 더 정확히 계산하고 마찰 쪽 제약을 더 단단하게 다루는 설정입니다. 물건을 오래 쥐고 있어야 하는 로봇 손이라면 이 미끄러짐이 문제가 됩니다.

### 4.3 믿을 수 있나: 튀는 공과 부드러운 접촉 (슬라이드 28, `b10_bounce.py`)

```text
기본값 (0.02 1): 가장 깊이 파고듦 0.027m, 다시 뜬 높이 0.000m
덜 감쇠 (0.02 0.1): 가장 깊이 파고듦 0.021m, 다시 뜬 높이 0.043m
스프링 직접 (-10000 -10): 가장 깊이 파고듦 0.039m, 다시 뜬 높이 0.650m
저장: bounce.png
```

- MuJoCo의 접촉은 아주 짧고 단단한 용수철과 완충기(spring-damper)처럼 계산됩니다. 그 성질을 정하는 것이 `solref`(solver reference)입니다.
- 양수 두 개 `"시간상수 감쇠비"`: 기본값 `"0.02 1"`은 "파고든 만큼을 0.02초 정도에 되돌리되 감쇠비 1(튀지 않고 가장 빨리 멈춤)로"라는 뜻입니다.
- 음수 두 개 `"-강성 -감쇠"`: 용수철 강성과 감쇠를 직접 줍니다.
- "가장 깊이 파고듦" 2~4cm: 현실의 단단한 공은 이만큼 파고들지 않습니다. 계산을 안정적으로 하려고 접촉을 일부러 말랑하게 만든 결과이고, 4.2kg짜리 무거운 공이라 더 많이 파고들었습니다. 단단하게 하려면 `solref`, `solimp`를 바꾸지만 너무 단단하면 17차시의 불안정 문제가 생깁니다. 시뮬레이션의 접촉이 현실과 다르다는 점은 20장 sim2real의 주제입니다.

**수학: 감쇠비와 튀는 높이(원고에 없는 보충).** 질량-용수철-완충기 $m\ddot x + b\dot x + kx = 0$의 감쇠비는 $\zeta = \dfrac{b}{2\sqrt{km}}$입니다. $\zeta = 1$이 임계 감쇠(critical damping)로, 출렁이지 않고 가장 빨리 멈춥니다. 그래서 기본값은 튀지 않습니다. $\zeta < 1$이면 한 번 접촉할 때 속도가 반발 계수(coefficient of restitution)

$$
e = \exp\!\left(-\frac{\zeta\pi}{\sqrt{1-\zeta^2}}\right)
$$

배로 줄고, 튀는 높이는 $e^2$배입니다. `"-10000 -10"`은 단위 질량당 강성 10000, 감쇠 10이라 $\zeta = 10/(2\sqrt{10000}) = 0.05$, $e = 0.854$, $e^2 = 0.730$입니다. 공 아랫면이 0.9m 떨어졌으니 $0.9 \times 0.730 = 0.657$m가 예상값이고 실제 0.650m와 1% 안에서 맞습니다. 같은 근사로 `"0.02 0.1"`($\zeta = 0.1$)은 약 0.48m가 나와야 하는데 실제는 0.043m입니다. 걸음을 0.0001초로 줄여도 0.053m라서 걸음 크기 탓은 아닙니다. 이 차이의 원인은 이 노트에서 확인하지 못했습니다(MuJoCo의 접촉은 `solimp`라는 설정과 제약 풀이 방식이 함께 작동해서 단순한 용수철 식과 다를 수 있습니다).

### 실습: 직접 바꿔 보고, 실행 전에 예상한다 (슬라이드 29)

| 실습 | 바꿀 것 | 예상과 실제 |
|---|---|---|
| 1. b08 | 간격 목록 `[0.004, 0.002]` | 오차가 간격에 비례하므로 0.004초면 약 2cm. 실제 −19.620mm |
| 2. b09 | 마찰 목록 `[0.2, 0.35, 0.37]` | 0.2 → 0.757m(식 0.756m), 0.35 → 0.074m(식 0.064m), 0.37 → 0.020m(식 0, 멈춰야 함). 경계 근처에서 식과 1~2cm 어긋남 |
| 3. b05 | 상자 `size="0.05 0.05 0.05"` | 한 변 0.1m, 0.001m³ × 1000 = 1kg. 실제 1.000kg |
| 더 해 보기 | v01 진자 처음 각도 30° | 주기가 짧아진다. 창 없이 잰 값: 30°에서 약 1.446초, 90°에서 약 1.678초(작은 각도 공식 1.421초) |

학습자가 실습 1~3을 모두 해 두었습니다(0절).

### 확인 문제 (슬라이드 30)

`mj_step`을 부른 직후 `data.body(1).xpos`를 읽으면? 정답은 "한 걸음 전 상태의 위치"입니다. `mj_step` 안에서 진행(qpos를 0.002초 뒤 값으로 바꾸기)은 맨 끝에 하기 때문입니다. 지금 위치는 `qpos`를 보거나 `mj_forward`를 한 번 부른 뒤 읽습니다.

### 정리 (슬라이드 31)

장면을 XML로 적고(13), Model·Data와 mj_step으로 시간을 흘리고(14), 사진을 찍어 공식과 비교했습니다(15). 10m에서 떨어뜨린 공은 1초 뒤 공식보다 1cm 더 내려가고(칸을 반으로 하면 차이도 반), 멈춰야 할 상자가 2~4mm 미끄러집니다(접촉이 조금 말랑함).

### 자주 하는 실수 (15차시)

- 렌더 전에 `mj_forward`를 빼먹어 그림이 한 걸음 늦는 실수. 대부분의 그림에서는 눈에 안 보이지만 습관으로 지킵니다.
- 걸음마다 사진을 찍어 느려지는 실수. 필요한 프레임만 찍습니다.
- 640×480보다 큰 그림을 찍으려다 오류를 보는 실수(`offwidth`, `offheight`).
- 자유 카메라의 `azimuth`, `elevation`에 라디안을 넣는 실수(도 단위).
- 시뮬레이터 숫자를 그대로 믿는 실수. 답을 아는 문제로 먼저 채점하고, 오차의 크기와 원인을 알고 씁니다.
- 프레임 리스트에 `render()` 결과를 담을 때는 문제없지만, `xpos` 같은 MuJoCo 배열을 리스트에 모을 때는 `.copy()`가 필요합니다(18차시).

### 맞는 위키백과 문서

Semi-implicit Euler method, Friction, Inclined plane, Coefficient of restitution, Damping.

---

## 16차시: 모터로 관절을 움직인다 (슬라이드 32~37, 원고 4.5 · 4.6)

- 학습 목표(슬라이드 32): 감지 → 판단 → 명령 → 진행의 제어 루프를 설명한다. 이름으로 몸체의 위치와 자세(`xpos`, `xquat`, `xmat`)를 읽는다. 관절과 액추에이터의 차이를 알고 motor, position, velocity를 고른다.
- 예제: `v02_control_loop.py`, `b13_pose_read.py`, `v04_joint_vs_actuator.py`, `b14_actuators.py`, `b15_position_kp.py`

### 이 차시가 푸는 문제

15차시까지는 중력과 처음 속도만으로 움직였습니다. 로봇이 스스로 움직이려면 관절에 힘을 주는 장치(액추에이터)와, 지금 어디 있는지 읽어서 다음 명령을 정하는 코드(제어기)가 필요합니다. 이 차시는 "읽고, 비교하고, 명령하고, 한 걸음 진행"하는 반복을 직접 짜 보고, MuJoCo가 그 일부를 대신해 주는 position 액추에이터를 배웁니다.

### 제어 루프 설계 (슬라이드 33, `v02_control_loop.py`)

장면: 0.5m 막대 끝에 1kg 추(막대 질량 0), 어깨 경첩에 `motor` 하나. 경첩 축을 $-y$로 두어 +각도가 막대 끝을 위로 드는 방향입니다. 수평(0°)에서 출발해 목표 60°로 듭니다.

```python
target = np.deg2rad(60); kp, kd = 40, 4
while data.time < 2.0 - 1e-9:
    angle = data.joint("shoulder").qpos[0]        # 1 sense
    rate = data.joint("shoulder").qvel[0]
    error = target - angle                        # 2 decide
    data.ctrl[0] = kp * error - kd * rate         # 3 command (torque, N m)
    mujoco.mj_step(model, data)                   # 4 advance
```

실행 출력:

```text
0.3초 | 각도  59.0도 | 토크  -1.46N·m
1.0초 | 각도  56.1도 | 토크   2.72N·m
2.0초 | 각도  56.1도 | 토크   2.74N·m
처짐: 3.9도 (중력 때문)
```

- `motor`는 ctrl 값이 곧 토크(N·m)입니다. 토크는 "돌리는 힘 = 힘 × 축까지 거리"입니다.
- $k_p = 40$: 목표와 1rad 틀릴 때마다 40N·m로 밉니다. $k_d = 4$: 빨리 움직일수록 반대로 잡아 주는 브레이크입니다. 이런 제어를 PD 제어(proportional-derivative control)라고 부르고, 12장 PID에서 제대로 배웁니다.
- 0.3초의 토크가 음수인 이유: 막대가 목표 근처까지 빠르게 올라오는 중이라 $-k_d\dot\theta$(브레이크)가 $k_p e$보다 큽니다.

**수학: 2초 뒤에도 3.9°가 모자라는 이유.** 멈춰 있으면 $\dot\theta = 0$이라 명령은 $k_p(\theta^{*} - \theta)$뿐이고, 이 토크가 추의 무게가 만드는 토크와 비겨야 합니다. 막대가 수평에서 $\theta$만큼 들렸을 때 무게 토크는 $mg\ell\cos\theta$입니다(수평일 때 가장 크고, 수직이면 0).

$$
k_p(\theta^{*} - \theta) = mg\ell\cos\theta,\qquad mg\ell = 1 \times 9.81 \times 0.5 = 4.905\,\mathrm{N\,m}
$$

$\theta = 56.1^\circ$를 넣으면 오른쪽은 $4.905\cos 56.1^\circ = 2.74$N·m이고, 왼쪽은 $40 \times 3.9^\circ \times \pi/180 = 2.72$N·m입니다. 출력의 토크 2.74N·m와 같습니다. 남은 3.9°는 "무게를 버틸 토크를 만들려면 그만큼 틀려 있어야 한다"는 뜻입니다. `--kp 200`으로 돌리면 처짐이 0.7°로 줄지만(이번 실행: 59.3°, 2.51N·m) 0이 되지는 않습니다.

슬라이드 33 오른쪽: position 액추에이터는 이 ①~③(읽기, 차이, 토크 계산)을 MuJoCo가 안에서 합니다. 우리는 목표 각도만 ctrl에 넣습니다(팔장면 방식).

### 4.5 위치와 자세 읽기 (슬라이드 34, `b13_pose_read.py`)

경첩으로 도는 문(세계 기준 (1, 0, 0)에 경첩)을 30° 열고 문과 손잡이를 읽습니다.

```python
data.joint("hinge").qpos[0] = np.deg2rad(30)   # open the door 30 degrees
mujoco.mj_forward(model, data)
door = data.body("door")
door.xpos                    # [1. 0. 0.]
door.xquat                   # [0.9659 0. 0. 0.2588]  (w, x, y, z)
door.xmat.reshape(3, 3)      # equals Rz(30)
data.site("knob").xpos       # [1.631 0.307 1.]
```

실행 출력:

```text
mj_name2id: 1 / model.body('door').id: 1
없는 이름이면: -1
문 xpos : [1. 0. 0.]
문 xquat: [0.9659 0.     0.     0.2588] (w x y z)
xmat == Rz(30)? True
xquat == scipy? True
손잡이 site xpos: [1.631 0.307 1.   ] / 직접 계산: [1.631 0.307 1.   ]
```

이름으로 찾는 두 방법: `mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_BODY, "door")`(C 함수 그대로, 없는 이름이면 −1)와 `model.body("door")`(더 짧고, 없는 이름이면 `KeyError`와 함께 있는 이름 목록을 보여 줌). 데이터 쪽에도 `data.body(...)`, `data.joint(...)`, `data.site(...)`가 있어서 관절 번호를 몰라도 `data.joint("hinge").qpos`로 읽고 쓸 수 있습니다.

| 읽을 것 | MuJoCo 이름 | 2장의 표현 |
|---|---|---|
| 몸체 원점의 세계 위치 | `data.body(name).xpos` | $T_{\text{room,body}}$의 오른쪽 열 |
| 몸체의 세계 자세(쿼터니언) | `data.body(name).xquat` | $[w, x, y, z]$ |
| 몸체의 세계 자세(회전 행렬) | `data.body(name).xmat` | 3×3을 9칸으로 편 것, `reshape(3, 3)` |
| 사이트·모양의 세계 위치 | `data.site(name).xpos`, `data.geom(name).xpos` | 사슬 끝의 위치 |
| XML에 적은 부모 기준 위치 | `model.body(name).pos`, `model.site(name).pos` | $p_{\text{parent,child}}$ |

**수학: 손잡이 위치 손 계산.** 손잡이 사이트는 XML에서 문 기준 $p = (0.7, -0.05, 1)$에 적혀 있습니다(설계도에 적힌 값이라 `model` 쪽에 있음). 세계 위치는 2장의 $T_{\text{room,door}}\,p$, 즉

$$
p_{\text{world}} = x_{\text{door}} + R_z(30^\circ)\,p
= \begin{bmatrix}1\\0\\0\end{bmatrix} +
\begin{bmatrix}0.7\cos30^\circ + 0.05\sin30^\circ\\ 0.7\sin30^\circ - 0.05\cos30^\circ\\ 1\end{bmatrix}
= \begin{bmatrix}1.631\\0.307\\1\end{bmatrix}
$$

입니다. MuJoCo가 `mj_forward` 안에서 하는 일이 바로 이 계산입니다. 쿼터니언은 14차시의 반각 공식 그대로 $(\cos 15^\circ, 0, 0, \sin 15^\circ) = (0.9659, 0, 0, 0.2588)$입니다.

### 관절과 액추에이터는 다르다 (슬라이드 35, `v04_joint_vs_actuator.py`)

같은 2관절 팔(세로 평면, 중력 있음: 위팔 0.3m 0.5kg, 아래팔 0.25m 0.3kg, 끝에 0.2kg 공)을 수평으로 들었다 놓습니다.

```text
관절만   : 1초 뒤 어깨 -28.7도, 팔꿈치 -35.4도
액추에이터 : 1초 뒤 어깨 -2.9도, 팔꿈치 -1.6도
```

`--image`를 붙이면 `v04_joint_vs_actuator.png`(0초, 관절만 1초, 액추에이터 1초)도 저장됩니다(이번에 정상 생성).

- `joint`는 "돌 수 있게 허락"만 합니다. 문 경첩처럼 돌 수는 있지만 스스로 버티지 못하고 처집니다.
- `<position kp="60"/>`(어깨), `kp="30"`(팔꿈치)이 0°를 지키려 힘을 냅니다. 목표와의 차이에 비례해 힘을 내므로, 무게를 버티려면 조금 처져야 합니다.
- `model.nu`는 액추에이터 수이자 `ctrl` 칸 수입니다.

손 계산(보충): 수평일 때 어깨가 버텨야 할 무게 토크는 $9.81 \times (0.5 \times 0.15 + 0.3 \times 0.425 + 0.2 \times 0.55) = 3.07$N·m이고, $k_p = 60$이면 $3.07/60 = 0.051$rad $= 2.9^\circ$만큼 처져야 비깁니다. 팔꿈치는 $9.81 \times (0.3 \times 0.125 + 0.2 \times 0.25) = 0.86$N·m, $0.86/30 = 0.029$rad $= 1.6^\circ$입니다. 출력과 같습니다.

### 4.6 액추에이터 세 종류: motor, position, velocity (슬라이드 36, `b14_actuators.py`)

중력이 영향을 주지 않게 바닥에 누운 막대 세 개(z축 경첩, 길이 0.3m, 0.5kg)에 액추에이터를 하나씩 답니다.

| 태그 | ctrl의 뜻 | 힘 | 비유(원고) |
|---|---|---|---|
| `<motor joint="j"/>` | 토크(N·m) | $\tau = u$ | 가속 페달을 일정하게 밟기 |
| `<position joint="j" kp="2"/>` | 목표 각도(rad) | $\tau = k_p(u - q)$ | "저 표지판 앞에 세워 줘" |
| `<velocity joint="j" kv="0.5"/>` | 목표 각속도(rad/s) | $\tau = k_v(u - \dot q)$ | 정속 주행 장치 |

실행 출력:

```text
motor   : gain  1.0, bias [0. 0. 0.]
position: gain  2.0, bias [ 0. -2.  0.]
velocity: gain  0.5, bias [ 0.   0.  -0.5]
0.5초 | motor 각도  0.40 속도  1.59 | position 각도  0.20 | velocity 속도  1.00 | 힘 [0.05  1.579 0.   ]
1.0초 | motor 각도  1.59 속도  3.17 | position 각도  0.72 | velocity 속도  1.00 | 힘 [0.05  0.514 0.   ]
2.0초 | motor 각도  6.35 속도  6.35 | position 각도  1.85 | velocity 속도  1.00 | 힘 [ 0.05  -1.725  0.   ]
```

**수학: 세 액추에이터는 같은 식 하나.** MuJoCo는 모든 액추에이터의 힘을

$$
\tau = \text{gain}\cdot u + b_0 + b_1 q + b_2 \dot q
$$

로 계산합니다(출력의 gain과 bias 세 칸). 숫자를 넣으면 motor는 $\tau = u$, position은 $\tau = 2u - 2q = k_p(u - q)$, velocity는 $\tau = 0.5u - 0.5\dot q = k_v(u - \dot q)$입니다.

**수학: 출력 숫자를 손으로 예측하기(원고에 없는 보충).** 막대의 관성 모멘트는 MuJoCo가 계산한 값으로 $I = 0.01576\,\mathrm{kg\,m^2}$입니다(가는 막대 공식 $mL^2/3 = 0.015$에 캡슐 굵기가 더해진 값).

- motor: 각가속도 $\alpha = \tau/I = 0.05/0.01576 = 3.17\,\mathrm{rad/s^2}$로 일정합니다. 각속도 $\alpha t$ = 1.59, 3.17, 6.35, 각도 $\tfrac12\alpha t^2$ = 0.40, 1.59, 6.35. 출력과 같습니다. 마찰이 없으니 끝없이 빨라집니다.
- position(감쇠 없음): $I\ddot q = k_p(u - q)$는 목표 $u$를 중심으로 한 단진동입니다. 정지 상태에서 출발하면

$$
q(t) = u\,(1 - \cos\omega_n t),\qquad \omega_n = \sqrt{k_p/I} = \sqrt{2/0.01576} = 11.27\,\mathrm{rad/s}
$$

  이라서 0.5, 1.0, 2.0초에 0.20, 0.73, 1.86입니다(출력 0.20, 0.72, 1.85. 차이는 이산 적분 때문). 목표 1rad를 지나 최대 2rad까지 갔다 돌아오기를 반복합니다. 2.0초에 1.85rad로 "지나친" 이유가 이것입니다.
- velocity: $I\dot\omega = k_v(u - \omega)$의 해는 $\omega(t) = u\,(1 - e^{-t/T})$, 시간 상수 $T = I/k_v = 0.0315$초입니다. 0.1초만 지나도 목표에 거의 다 닿으므로 0.5초에는 1.00이고, 목표 속도에 도달했으니 힘이 0입니다.

### 4.6 position 액추에이터의 kp와 dampratio (슬라이드 37, `b15_position_kp.py`)

매달린 진자(y축 경첩, 0.5m 막대 끝에 1kg 추)에 목표 60°를 주고 kp를 바꿉니다. 이번에는 중력이 진자를 아래로 당깁니다.

```text
kp=  5: 감쇠 없음 →   0.0~ 63.5도 사이를 오감 / dampratio=1 → 3초 뒤  30.9도 (목표와 29.1도 차이)
kp= 20: 감쇠 없음 →   0.0~100.9도 사이를 오감 / dampratio=1 → 3초 뒤  49.3도 (목표와 10.7도 차이)
kp=100: 감쇠 없음 →   0.0~116.0도 사이를 오감 / dampratio=1 → 3초 뒤  57.6도 (목표와  2.4도 차이)
저장: position_kp.png
```

슬라이드 37의 표는 이 숫자에 kp 50, 200, 1000이라는 이름을 붙였습니다. 0절 "고쳐 읽을 곳" 1번처럼 kp 5, 20, 100이 맞습니다.

- position 액추에이터는 관절과 목표 사이에 단 용수철입니다. $k_p$는 용수철의 단단함입니다.
- 감쇠가 없으면 그네처럼 끝없이 흔들립니다(왼쪽 그림).
- `dampratio="1"`을 주면 MuJoCo가 그 관절에 맞는 감쇠 $k_v$를 계산해 넣어 흔들림 없이 멈춥니다(오른쪽 그림). 그런데 목표보다 낮은 곳에 멈춥니다.

**수학: 멈추는 자리(처짐) 유도.** 진자가 맨 아래에서 $\theta$만큼 들렸을 때 무게 토크는 $mg\ell_c\sin\theta$입니다. 여기서 $mg\ell_c = 9.81 \times (1 \times 0.5 + 0.01 \times 0.25) = 4.93$N·m(추와 막대). 멈추면 용수철 토크와 비깁니다.

$$
k_p(\theta^{*} - \theta) = mg\ell_c\sin\theta
$$

이 식을 풀면 $k_p = 5, 20, 100$에서 $\theta = 30.9^\circ, 49.3^\circ, 57.6^\circ$로 출력과 같습니다. $k_p$를 키우면 처짐 $\theta^{*} - \theta \approx mg\ell_c\sin\theta / k_p$가 줄지만 0이 되지는 않습니다. 이 남는 차이를 없애는 방법(적분 제어)은 12장 PID에서 배웁니다.

감쇠가 없을 때의 범위도 같은 식으로 읽힙니다. 용수철과 중력이 비기는 자리 $\theta_{\text{eq}}$를 중심으로 흔들리므로, 0°에서 출발하면 반대편 약 $2\theta_{\text{eq}}$까지 갑니다: $2 \times 30.9 = 61.8$(실제 63.5), $2 \times 49.3 = 98.6$(100.9), $2 \times 57.6 = 115.2$(116.0). 중력 토크가 $\sin$이라 완전한 대칭은 아니어서 조금씩 더 갑니다.

**수학: dampratio가 정하는 $k_v$(슬라이드가 건너뛴 부분, 이번에 확인).** 질량-용수철-완충기 $I\ddot q + k_v\dot q + k_p q = 0$의 감쇠비는 $\zeta = k_v / (2\sqrt{k_p I})$입니다. 그래서 $\zeta = 1$(임계 감쇠)이 되는 감쇠는

$$
k_v = 2\zeta\sqrt{k_p\,I_{\text{eff}}}
$$

입니다. MuJoCo는 $I_{\text{eff}}$로 처음 자세(qpos0)에서 질량 행렬 $M$의 역행렬 대각 성분을 뒤집은 값 $1/(M^{-1})_{ii}$를 씁니다. 다른 관절이 자유롭게 움직일 수 있을 때 그 관절이 느끼는 관성입니다. 팔장면에서 확인한 값: 어깨 $I_{\text{eff}} = 0.01466$이라 $k_v = 2\sqrt{50 \times 0.01466} = 1.712$(b22 출력과 같음), 팔꿈치 $0.00138$이라 $0.5245$. 대각 성분 $M_{ii}$를 그대로 쓰면 3.061이 나와 맞지 않습니다.

원고의 Q&A: 취미용 서보 모터는 목표 각도를 받아 안에서 position 액추에이터처럼 움직이고, 산업용 팔도 대개 관절마다 목표 위치나 속도를 받습니다. 진짜 모터는 힘에 한계가 있어서 MJCF에도 `forcerange`(힘 한계)와 `ctrlrange`(명령 한계)를 적습니다. 7장에서 진짜 서보 모터와 다시 만납니다.

### 자주 하는 실수 (16차시)

- motor에 목표 각도를 넣는 실수. motor의 ctrl은 토크라 각도를 넣으면 그 크기의 토크로 계속 가속합니다.
- position 액추에이터를 쓰고 "목표에 정확히 간다"고 믿는 실수. 중력 같은 하중이 있으면 처지고, 감쇠가 없으면 흔들립니다.
- `xmat`을 3×3으로 쓰지 않고 9칸 그대로 행렬 곱에 넣는 실수(`reshape(3, 3)`).
- 사이트의 부모 기준 위치(`model.site(...).pos`)와 세계 위치(`data.site(...).xpos`)를 헷갈리는 실수.
- `ctrl` 칸 수(`model.nu`)와 관절 수(`model.njnt`)를 같다고 보는 실수. 팔장면은 관절 3개(어깨, 팔꿈치, 상자의 자유 관절), 액추에이터 2개입니다.

### 맞는 위키백과 문서

PID controller, Harmonic oscillator, Damping, Torque, Moment of inertia.

---

## 17차시: 센서, 접촉, timestep (슬라이드 38~41, 원고 4.7 · 4.8 · 4.9)

- 학습 목표(슬라이드 38): 센서를 XML에 달고 이름으로 값을 읽는다. 접촉 목록에서 누가 누구와 닿았는지, 힘이 얼마인지 읽는다. timestep이 너무 크면 왜 폭발하는지 설명하고 고친다.
- 예제: `b16_sensors.py`, `b18_contacts.py`, `b19_timestep.py`, `b20_integrators.py` (교재만: `b17_gyro_check.py`, `b21_speed.py`)

### 이 차시가 푸는 문제

`xpos`, `qpos`를 바로 읽는 것은 시뮬레이터의 "정답지"를 보는 것입니다. 진짜 로봇은 정답지가 없고 센서로 재야만 압니다. 그래서 진짜 로봇에 달린 것과 같은 센서를 MJCF에 달고 그 값만 쓰는 연습을 합니다. 그리고 로봇이 물건을 잡고, 걷고, 밀려면 무언가에 닿아야 하니 접촉 정보를 읽습니다. 마지막으로 시뮬레이션을 빨리 돌리려고 걸음을 키우면 왜 망가지는지 봅니다.

### 4.7 센서: 로봇이 느끼는 것 (슬라이드 39, `b16_sensors.py`)

1kg 상자(0.2 × 0.2 × 0.1m)를 0.4m 높이에서 떨어뜨리고, 상자 가운데에 IMU(가속도계와 자이로), 바닥면에 접촉 센서를 답니다. 옆에는 액추에이터 없는 어깨 관절 하나짜리 팔(0.4m, 0.5kg)을 수평으로 놓고 관절 센서를 답니다.

```xml
<site name="imu" pos="0 0 0"/>
<site name="bottom" pos="0 0 -0.05" type="box" size="0.1 0.1 0.01"/>
<sensor>
  <accelerometer name="accel" site="imu"/>
  <gyro          name="gyro"  site="imu"/>
  <touch         name="touch" site="bottom"/>
  <framepos      name="box_pos" objtype="body" objname="box"/>
  <jointpos      name="shoulder_angle" joint="shoulder"/>
  <jointvel      name="shoulder_vel"   joint="shoulder"/>
</sensor>
```

실행 출력:

```text
센서 수: 6 / sensordata 길이: 12
센서별 칸 수: [3 3 1 3 1 1] / 시작 위치: [ 0  3  6  7 10 11]
--- 0.1초 ---
가속도: [0. 0. 0.]
자이로: [0. 0. 0.]
접촉: [0.]
상자위치: [0.   0.   0.35]
어깨각도: [0.17]
어깨속도: [3.47]
--- 1.0초 ---
가속도: [0.   0.   9.81]
자이로: [0. 0. 0.]
접촉: [9.81]
상자위치: [0.   0.   0.05]
어깨각도: [1.03]
어깨속도: [-7.83]
```

| 센서 | 재는 것 | 칸 수 | 붙이는 곳 |
|---|---|---|---|
| `accelerometer` | 선가속도(m/s²), 사이트 좌표 기준 | 3 | site |
| `gyro` | 각속도(rad/s), 사이트 좌표 기준 | 3 | site |
| `touch` | 사이트 부피 안 접촉의 수직력 합(N) | 1 | site |
| `framepos` | 몸체·사이트 등의 세계 위치(m) | 3 | objtype, objname |
| `jointpos` | 관절 각도(rad) 또는 위치(m) | 1 | joint |
| `jointvel` | 관절 각속도 또는 속도 | 1 | joint |

- 모든 센서 값은 `data.sensordata` 한 줄에 차례로 붙습니다. 칸 수 [3, 3, 1, 3, 1, 1]을 누적하면 시작 위치 [0, 3, 6, 7, 10, 11]입니다. 14차시의 qpos와 같은 이야기라 `data.sensor("accel").data`처럼 이름으로 꺼내는 편이 안전합니다.
- 0.1초에 상자 높이 0.35m: $0.4 - \tfrac12(9.81)(0.1)^2 = 0.351$m.
- 1.0초에 상자 높이 0.05m: 반 높이 0.05m 상자가 바닥에 놓인 높이입니다. 접촉 센서 9.81N은 1kg 상자의 무게 그대로입니다.
- 접촉 센서는 사이트의 **부피 안**에서 생긴 접촉만 셉니다. 그래서 바닥면을 덮는 납작한 상자 모양 사이트를 따로 달았습니다. 크기 없는 사이트를 상자 가운데에 두면 바닥 접촉을 하나도 세지 못합니다.
- 옆의 팔은 액추에이터가 없어 중력에 늘어지며 진자처럼 흔들립니다(1초에 1.03rad, −7.83rad/s).

**수학: 가속도계가 떨어질 때 0, 놓여 있을 때 +9.81인 이유.** 가속도계는 몸이 실제로 받는 가속도 $a$에서 중력 가속도 $g_{\text{vec}} = (0, 0, -9.81)$을 뺀 값, 즉 "중력을 뺀 나머지 힘이 주는 가속도"(비력, specific force)를 잽니다.

$$
a_{\text{meas}} = R^{\top}(a - g_{\text{vec}})
$$

($R^{\top}$는 세계 좌표를 센서 좌표로 바꾸는 회전). 자유 낙하 중에는 $a = g_{\text{vec}}$라서 0입니다. 떨어지는 엘리베이터에서 몸이 붕 뜨는 것과 같습니다. 바닥에 가만히 놓이면 $a = 0$이라 $-g_{\text{vec}} = (0, 0, +9.81)$입니다. 바닥이 위로 떠받치는 힘을 느끼는 것입니다. 책상 위의 휴대폰도 위쪽으로 9.8m/s²를 잽니다(슬라이드 48 확인 문제의 답 "다"). 8장 칼만 필터에서 이 값으로 기울기를 알아냅니다.

### 교재에만 있음: 2장 방식으로 자이로 쌓기 (원고 4.7, `b17_gyro_check.py`)

무중력에서 길쭉한 상자를 비스듬히 돌려 던지면(처음 각속도 (0.3, 4.0, 0.5)rad/s) 각속도가 계속 바뀌며 뒤뚱거립니다. 자이로 값을 2장의 방법으로 10초(5000걸음) 동안 쌓은 자세가 MuJoCo의 진짜 자세 `xquat`과 맞는지 채점합니다.

```text
걸음 전 자이로로 쌓은 자세 vs MuJoCo xquat: 0.47769도
걸음 뒤 자이로로 쌓은 자세 vs MuJoCo xquat: 0.00001도
10초 뒤 자이로 값: [ 2.056 -3.229  2.091]
```

**수학: 쿼터니언 증분 곱(2장 복습).** 한 걸음 동안 각속도 $\omega$(몸체 좌표 기준)로 돌면 회전 벡터는 $\omega h$이고, 그만큼 돈 회전은

$$
\Delta q = \left(\cos\frac{\lVert\omega\rVert h}{2},\; \frac{\omega}{\lVert\omega\rVert}\sin\frac{\lVert\omega\rVert h}{2}\right),\qquad q_{k+1} = q_k \otimes \Delta q
$$

입니다. 자이로는 몸체(센서) 좌표 기준으로 재므로 오른쪽에 곱합니다. 두 자세의 차이는 $2\arccos\lvert\langle q_1, q_2\rangle\rvert$입니다(`quaternion_tools.py`의 `angle_between`).

결과가 갈린 이유: MuJoCo는 한 걸음마다 속도를 먼저 고치고 그 **새** 속도로 자세를 옮깁니다(15차시의 반암시적 오일러). 그런데 `mj_step` 직후 `sensordata`에 남은 자이로 값은 걸음을 **시작할 때** 계산한 값입니다(14차시). 그 값으로 쌓으면 한 걸음씩 어긋나 10초에 0.478° 틀립니다. 걸음 뒤 `mj_forward`로 센서를 다시 계산하면 MuJoCo가 실제로 쓴 각속도를 얻고, 2장의 증분 곱이 MuJoCo와 0.00001°까지 일치합니다. 진짜 로봇에서는 "센서가 잰 시각과 프로그램이 받은 시각의 어긋남"이 더 흔합니다. 시뮬레이터에서는 정답지가 있어서 원인을 찾을 수 있었습니다.

이 예제는 2장의 `gyro_data.py`(증분_쿼터니언)와 `quaternion_tools.py`(곱, 사이각)를 이 장 폴더에 복사해 씁니다.

### 4.8 접촉: 닿는 순간 들여다보기 (슬라이드 40, `b18_contacts.py`)

2kg 상자(바닥면 0.2 × 0.2m, 반 높이 0.05m)를 중심 높이 0.3m에서 떨어뜨립니다.

```python
for i, c in enumerate(data.contact[:data.ncon]):
    name1 = model.geom(c.geom1).name           # id -> name
    force = np.zeros(6)
    mujoco.mj_contactForce(model, data, i, force)
    print(name1, c.dist, force[0])             # force[0] = normal force
```

실행 출력:

```text
처음 닿은 시각 0.228초, 접촉 수 4
  floor-box_geom: 위치 [-0.1   -0.1   -0.001], 거리 -0.0027m, 법선 [0. 0. 1.]
  floor-box_geom: 위치 [ 0.1   -0.1   -0.001], 거리 -0.0027m, 법선 [0. 0. 1.]
  floor-box_geom: 위치 [-0.1    0.1   -0.001], 거리 -0.0027m, 법선 [0. 0. 1.]
  floor-box_geom: 위치 [ 0.1    0.1   -0.001], 거리 -0.0027m, 법선 [0. 0. 1.]
가장 큰 수직력 494N (0.228초), 무게의 25배
1초 뒤 접촉 수 4, 수직력 합 19.620N, 무게 mg = 19.620N
저장: impact.png
```

| 코드 | 뜻 |
|---|---|
| `data.ncon` | 지금 닿아 있는 점의 수 |
| `c.geom1`, `c.geom2` | 닿은 두 모양의 번호(`model.geom(번호).name`이나 `mj_id2name`으로 이름) |
| `c.pos` | 접촉 위치. 여기서는 바닥면의 네 모서리 (±0.1, ±0.1) |
| `c.dist` | 두 모양 사이 거리. 음수면 파고든 깊이 |
| `c.frame[:3]` | 접촉 법선. 바닥에서 위로 (0, 0, 1) |
| `mj_contactForce` | 접촉 좌표계 기준 힘 6개: [수직, 접선 2개, 토크 3개]. `force[0]`이 바닥이 밀어 올리는 힘 |

**수학: 닿는 시각 손 계산.** 상자 바닥면은 처음에 $0.3 - 0.05 = 0.25$m 위에 있습니다. 자유 낙하 $\tfrac12 g t^2 = 0.25$에서 $t = \sqrt{2 \times 0.25 / 9.81} = 0.226$초입니다. 출력은 0.228초로 한 걸음(0.002초) 늦습니다. 이유는 둘입니다. `mj_step` 뒤의 접촉 목록은 걸음을 시작할 때 찾은 것인데 `data.time`은 이미 한 걸음 지난 값이고(14차시), MuJoCo는 걸음 단위로만 접촉을 찾으므로 걸음 사이에 상자가 이미 바닥 속으로 들어간 뒤에 발견됩니다. `dist`가 −2.7mm인 이유입니다.

**수학: 왜 순간 힘이 무게의 25배인가(보충).** 닿기 직전 속도는 $v = gt = 9.81 \times 0.226 = 2.21$m/s, 운동량은 $mv = 2 \times 2.21 = 4.43$N·s입니다. 이것을 0으로 만들려면 바닥이 충격량 $\int F\,dt = mv$를 줘야 합니다. 짧은 시간에 멈출수록 힘이 커집니다. 그래서 닿는 순간 494N(무게 19.62N의 25배)까지 치솟았다가 0.04초도 안 돼 무게 근처로 내려옵니다. 로봇 발이 땅을 디딜 때, 그리퍼가 물건을 잡을 때도 이런 순간 힘이 생기고 센서나 기구를 망가뜨리기도 합니다. 1초 뒤 네 접촉의 수직력 합은 19.620N으로 $mg = 2 \times 9.81$과 정확히 같습니다. 정지해 있으면 힘이 비겨야 하기 때문입니다.

### 4.9 timestep을 키우면 폭발한다 (슬라이드 41, `b19_timestep.py`)

무중력에서 1kg 공을 강성 $k = 10000$N/m 용수철(slide 관절의 `stiffness`)에 달고 10cm 당겼다 놓습니다.

```text
한 번 떠는 시간: 0.0628초, 2/ω = 0.020초
timestep 0.002: 0.5초 동안 가장 멀리 0.101m
timestep 0.019: 0.5초 동안 가장 멀리 0.32m
timestep 0.021: 0.5초 동안 가장 멀리 7.86e+05m
저장: timestep.png
```

고유 각진동수는 $\omega = \sqrt{k/m} = 100$rad/s, 한 번 떠는 시간은 $2\pi/\omega = 0.0628$초입니다. 0.002초는 매끄럽게 떨고, 0.019초는 한 주기에 점이 3개 남짓이라 지그재그가 되며 진폭이 0.32m로 부풀고, 0.021초는 0.5초 만에 78만 m로 폭발합니다.

**수학: 경계가 $2/\omega$인 이유(슬라이드가 결론만 적은 부분).** 반암시적 오일러로 $\ddot x = -\omega^2 x$를 한 걸음 계산하면

$$
v_{k+1} = v_k - h\omega^2 x_k,\qquad x_{k+1} = x_k + h v_{k+1} = (1 - h^2\omega^2)x_k + h v_k
$$

입니다. 행렬로 쓰면

$$
\begin{bmatrix} x_{k+1} \\ v_{k+1} \end{bmatrix} = A \begin{bmatrix} x_k \\ v_k \end{bmatrix},\qquad A = \begin{bmatrix} 1 - h^2\omega^2 & h \\ -h\omega^2 & 1 \end{bmatrix}
$$

이고 $\det A = 1$, $\operatorname{tr} A = 2 - h^2\omega^2$입니다. 고윳값 $\lambda$는 $\lambda^2 - (2 - h^2\omega^2)\lambda + 1 = 0$의 해이고, 두 고윳값의 곱이 1입니다. $\lvert\operatorname{tr} A\rvert < 2$이면 두 고윳값이 크기 1인 서로 다른 복소수라 진동이 커지지 않고, $\lvert\operatorname{tr} A\rvert > 2$이면 한 고윳값의 크기가 1보다 커서 걸음마다 곱해져 폭발합니다. 조건 $\lvert 2 - h^2\omega^2\rvert < 2$를 풀면

$$
h\omega < 2 \quad\Longleftrightarrow\quad h < \frac{2}{\omega} = 0.02\text{초}
$$

입니다. 등호인 $h\omega = 2$($h = 0.02$초)는 들어가지 않습니다. 이때 $\operatorname{tr} A = -2$라 고윳값이 $-1$ 하나로 겹치고, 고유벡터가 하나뿐이라 $A$를 대각화할 수 없습니다. $A = -I + N$으로 쓰면 $N^2 = 0$이라 $A^n = (-1)^n (I - nN)$이고, 정지 상태에서 놓은 공의 위치는 $x_n = (-1)^n x_0 (1 + 2n)$입니다. 진폭이 걸음마다 $2x_0$씩, 걸음 수에 비례해 늘어납니다. 곱해져 커지는 폭발보다 느릴 뿐 버티지 못합니다. 0.5초(25걸음) 뒤에는 0.1m가 5.1m가 됩니다(2026-12-08에 확인. 같은 장면을 MuJoCo 4.0.1에서 timestep 0.02초로 돌려도 5.1m이고, 2초 뒤에는 20.1m입니다).

$h = 0.021$이면 $h\omega = 2.1$, 고윳값은 $-1.877$과 $-0.533$입니다. 음수라서 걸음마다 부호가 바뀌고(지그재그), 크기가 1.877배씩 커집니다. 0.5초는 24걸음이고 $1.877^{24} \approx 3.7 \times 10^6$이라 처음 0.1m가 수십만 m까지 커집니다. 이 행렬 $A$를 그대로 24번 곱해 보면 가장 먼 거리가 $7.859 \times 10^5$m로 MuJoCo 출력과 똑같이 나옵니다(이번에 확인. 0.002초와 0.019초도 0.1005m, 0.3202m로 같음). MuJoCo의 기본 적분기가 정확히 이 계산이라는 뜻입니다.

**수학: 0.32m는 어디서 나오나(보충, 이번에 확인).** $\lvert h\omega\rvert < 2$이면 이 방법은 정확한 에너지 대신 조금 찌그러진 양

$$
Q = \omega^2 x^2 - h\omega^2 x v + v^2
$$

를 정확히 지킵니다($A$를 곱해도 $Q$가 그대로임을 대입해 확인할 수 있습니다). $v = 0$, $x = x_0$에서 출발한 점은 이 타원 위를 돌고, 타원에서 가장 큰 $x$는

$$
x_{\max} = \frac{x_0}{\sqrt{1 - (h\omega)^2/4}}
$$

입니다. $h = 0.002$이면 $0.1/\sqrt{0.99} = 0.1005$m, $h = 0.019$이면 $0.1/\sqrt{1 - 0.9025} = 0.320$m로 출력과 같습니다. 0.019초는 "폭발은 안 하지만 숫자는 이미 엉터리"인 상태입니다. 경계에 다가갈수록 타원이 길어져서 $h = 0.0199$초이면 1.001m입니다. $h\omega = 2$에서는 $Q = (\omega x - v)^2$이라 닫힌 타원이 두 평행선으로 바뀌고, 점이 그 선을 따라 멀어집니다.

슬라이드의 "한 칸의 한계 0.020초 = 떠는 시간의 약 1/3"은 $\dfrac{2/\omega}{2\pi/\omega} = \dfrac{1}{\pi} \approx 0.32$입니다.

실제 장면에서는 이 "가장 빠른 떨림"이 어디 숨어 있는지 알기 어렵습니다. 단단한 접촉, 가벼운 부품에 센 액추에이터, 큰 kp가 모두 빠른 떨림을 만듭니다. 원고의 실전 규칙: **기본값 0.002초에서 시작하고, 키울 때는 조금씩 키우며 결과가 그대로인지 확인한다.**

**implicitfast로 고쳐질까(학습자 실험).** 슬라이드 41은 고치는 법으로 "timestep을 줄이거나 implicitfast"를 적었습니다. 학습자가 b19에 `integrator="implicitfast"`를 넣어 돌린 결과는 0.101m, 0.32m, 7.86e+05m로 바뀌지 않았습니다. implicitfast는 속도에 비례하는 힘(감쇠, kv)을 다음 걸음의 속도로 계산해 안정하게 만드는 방법이라, 위치에 비례하는 용수철 힘만 있는 이 장면에서는 기본 Euler와 같은 계산이 됩니다. 이 장면은 timestep을 $2/\omega$보다 작게 하는 것이 답입니다.

### 4.9 적분기 고르기 (원고 4.9, `b20_integrators.py`, 슬라이드 41 아래에 이름만)

| 적분기 | 특징 |
|---|---|
| `Euler` (기본값) | 반암시적 오일러. 빠르고 단순하다 |
| `implicitfast` | 속도에 비례하는 힘(감쇠, 액추에이터 kv)을 안정적으로 다룬다. 비용은 거의 같다 |
| `RK4` | 한 걸음에 네 번 계산하는 4차 룽게-쿠타(Runge-Kutta). 매끄러운 움직임에서 정확하지만 4배 무겁다 |

장면: 무중력에서 1kg 공을 position 액추에이터($k_p = 100$)로 0.1m에 세웁니다. 감쇠 $k_v$를 20과 300으로, 걸음은 0.01초로 크게 잡았습니다.

```text
WARNING: Nan, Inf or huge value in QACC at DOF 0. The simulation is unstable. Time = 0.3000.
WARNING: Nan, Inf or huge value in QACC at DOF 0. The simulation is unstable. Time = 0.6700.
kv= 20, Euler       : 2초 뒤 위치 0.1000m, 불안정 경고 0번
kv= 20, implicitfast: 2초 뒤 위치 0.1000m, 불안정 경고 0번
kv= 20, RK4         : 2초 뒤 위치 0.1000m, 불안정 경고 0번
kv=300, Euler       : 2초 뒤 위치 0.0000m, 불안정 경고 1번
kv=300, implicitfast: 2초 뒤 위치 0.0487m, 불안정 경고 0번
kv=300, RK4         : 2초 뒤 위치 0.0000m, 불안정 경고 1번
```

위의 두 WARNING 줄은 터미널에 찍히고, 같은 내용이 작업 폴더의 `MUJOCO_LOG.TXT`에도 쌓입니다. 계산이 터지면 MuJoCo는 경고를 남기고 데이터를 처음 상태로 되돌립니다. 이때 `ctrl`도 0으로 돌아가서(이번에 확인) 공이 0에 그대로 있으므로 0.0000m가 찍힙니다.

**수학: 감쇠가 크면 Euler가 터지는 이유(보충).** 감쇠 힘만 보면 $m\dot v = -k_v v$입니다. Euler는 지금 속도로 다음 속도를 계산합니다.

$$
v_{k+1} = v_k - \frac{h k_v}{m} v_k = \left(1 - \frac{h k_v}{m}\right) v_k
$$

괄호 안의 크기가 1보다 크면 걸음마다 커집니다. 안정 조건은 $h k_v/m \le 2$입니다. $k_v = 20$이면 $hk_v/m = 0.2$(곱하는 수 0.8, 안정), $k_v = 300$이면 $3$(곱하는 수 $-2$, 폭발)입니다. implicitfast는 감쇠를 **다음** 속도로 계산합니다.

$$
v_{k+1} = v_k - \frac{h k_v}{m} v_{k+1} \;\Rightarrow\; v_{k+1} = \frac{v_k}{1 + h k_v/m}
$$

곱하는 수가 $1/(1 + 3) = 0.25$라 $k_v$가 아무리 커도 터지지 않습니다.

**수학: implicitfast의 0.0487m(보충, 이번에 확인).** $m\ddot x + k_v\dot x + k_p x = k_p \times 0.1$의 특성 방정식 $s^2 + 300s + 100 = 0$의 근은 $s = -299.67$과 $s = -0.3337$입니다. 빠른 근은 금방 사라지고 느린 근만 남아

$$
x(t) \approx 0.1\left(1 - e^{-0.3337\,t}\right),\qquad x(2) = 0.1(1 - e^{-0.667}) = 0.0487\text{m}
$$

입니다. 감쇠가 너무 세서(과감쇠, overdamped) 원래 천천히 다가가는 설정이라 2초 뒤에도 목표의 절반쯤입니다.

**RK4도 터진 이유(보충).** RK4는 정확하지만 실수축 위 안정 한계가 $h\lvert\lambda\rvert \le 2.785$ 정도입니다. 빠른 근 $\lambda = -299.67$에 $h = 0.01$을 곱하면 $2.997$로 한계를 넘습니다. 원고의 요점: **정확한 방법과 안정적인 방법은 다릅니다.** 로봇 시뮬레이션에는 큰 감쇠와 센 액추에이터가 흔해서 요즘 MuJoCo 문서와 공개 로봇 모델은 `implicitfast`를 많이 씁니다. 팔장면도 `implicitfast`입니다.

### 교재에만 있음: 실제 시간보다 몇 배 빠를까 (원고 4.9, `b21_speed.py`)

시뮬레이션 시간 ÷ 계산에 걸린 실제 시간을 잽니다.

```text
진자 하나      : 실제 시간의 약 1,542배     (원고의 M4 Max: 1,997배)
상자 20개 쏟기 : 실제 시간의 약 52배        (원고: 65배)
```

컴퓨터와 그때의 부하에 따라 다른 값입니다. 관절 하나짜리 진자는 1초짜리 실험을 1밀리초 안쪽에 끝내고, 상자 20개가 부딪히는 장면은 접촉 계산이 많아 확 느려지지만 그래도 실제보다 수십 배 빠릅니다. 렌더링은 이보다 훨씬 무거워서 필요한 프레임만 찍는 것이 중요합니다. 17장 강화 학습에서 수백만 걸음을 학습시킬 수 있는 것이 이 빨리 감기 덕분입니다.

### 자주 하는 실수 (17차시)

- 크기 없는 사이트에 `touch` 센서를 달아 늘 0을 읽는 실수. 접촉이 생기는 면을 덮는 부피 있는 사이트가 필요합니다.
- 가속도계가 정지 상태에서 0을 줄 것이라 기대하는 실수. 정지 상태에서 위쪽으로 +9.81입니다.
- `sensordata`를 번호로 잘라 읽다가 센서 순서를 바꾼 뒤 엉뚱한 값을 읽는 실수. 이름으로 읽습니다.
- `mj_step` 직후의 센서 값으로 자세나 속도를 쌓는 실수(b17의 0.478° 오차).
- 접촉 목록에서 `geom1`, `geom2`의 순서를 가정하는 실수. 상자가 어느 쪽에 있을지 모르므로 둘 다 확인합니다(18차시의 `geoms_touching_block`).
- 빨리 돌리려고 timestep을 크게 키우는 실수. 가장 빠른 떨림보다 걸음이 크면 폭발합니다. 감쇠가 문제면 implicitfast, 단단한 용수철이 문제면 timestep을 줄입니다.

### 맞는 위키백과 문서

Accelerometer, Gyroscope, Inertial measurement unit, Impulse (physics), Numerical stability, Stiff equation, Runge–Kutta methods.

---

## 18차시: 팔을 조립해 상자를 민다 (슬라이드 42~49, 원고 4.10 · 4.11)

- 학습 목표(슬라이드 42): 로봇 제원표의 항목을 MJCF 속성으로 옮긴다. 3장의 2관절 팔을 MJCF로 만들고 순기구학으로 검산한다. 목표 자세를 보내 상자를 밀고, 접촉으로 떨어진 순간을 찾는다.
- 예제: `arm_scene.py`, `b22_arm_check.py`, `b23_arm_points.py`, `b24_arm_push.py`, `v01_viewer_pendulum.py --arm`

### 이 차시가 푸는 문제

13~17차시에 모은 부품(장면, 시간, 모터, 센서, 접촉)을 합쳐 작은 로봇 실험실을 만듭니다. 탁자 위에 받침이 있고, 위팔 0.30m와 아래팔 0.25m의 평면 2관절 팔이 탁자 위 5cm 높이에서 수평으로 움직입니다. 탁자 위에는 노란 상자가 있습니다. 슬라이드 2의 "오늘의 완성본"이 이 장면입니다.

### 로봇 제원표 읽기 (슬라이드 43)

제원표(spec sheet)의 숫자는 각각 MJCF 속성 하나에 들어갑니다.

| 제원 항목 | 뜻 | 팔장면 값 | MJCF 속성 |
|---|---|---|---|
| 자유도(DOF) | 독립적으로 움직이는 관절 수 | 2 (어깨, 팔꿈치) | joint 개수 |
| 링크 길이 | 관절 사이 거리 | 0.30m, 0.25m | lower의 `pos`, geom의 `fromto` |
| 작업 반경 | 손끝이 닿는 최대 거리 | 0.55m (길이의 합) | (계산값) |
| 링크 질량 | 각 팔의 무게 | 0.3kg, 0.2kg | geom `mass` |
| 가동 범위 | 관절이 돌 수 있는 각도 | 제한 없음 | joint `range="-150 150"` (도) |
| 최대 토크 | 모터가 낼 수 있는 힘 | 제한 없음 | actuator `forcerange` |
| 명령 범위 | 보낼 수 있는 목표 값 | ±3.14rad | actuator `ctrlrange` (라디안 그대로) |
| 제어 방식 | 위치 제어, 단단함 | position, kp 50 | `<position kp dampratio>` |

### 4.10 조립 ①: 탁자 위 2관절 팔 (슬라이드 44, `arm_scene.py`, `b22_arm_check.py`)

`arm_scene.py`의 핵심 부분입니다(영어 이름으로 옮겨 적음).

```python
L1, L2 = 0.30, 0.25          # upper arm, forearm (m)
ARM_HEIGHT = 0.45            # 5 cm above the table top (0.4 m)
XML = f"""
<mujoco model="planar 2-joint arm">
  <option timestep="0.002" integrator="implicitfast"/>
  <default>
    <joint type="hinge" axis="0 0 1" damping="0.05"/>
    <geom friction="0.6 0.005 0.0001"/>
    <position kp="50" dampratio="1" ctrlrange="-3.14 3.14"/>
  </default>
  <worldbody>
    <camera name="overview" pos="1.0 1.1 1.05" xyaxes="-0.785 0.62 0 -0.31 -0.393 0.866"/>
    <geom name="floor" type="plane" size="2 2 0.1" material="floor_mat"/>
    <geom name="table" type="box" pos="0.3 0 0.2" size="0.4 0.35 0.2"/>
    <body name="base" pos="0 0 {ARM_HEIGHT}">
      <geom type="cylinder" pos="0 0 -0.025" size="0.04 0.025" contype="0" conaffinity="0"/>
      <body name="upper">
        <joint name="shoulder"/>
        <geom type="capsule" fromto="0 0 0 {L1} 0 0" size="0.02" mass="0.3"/>
        <body name="lower" pos="{L1} 0 0">
          <joint name="elbow"/>
          <geom type="capsule" fromto="0 0 0 {L2} 0 0" size="0.018" mass="0.2"/>
          <site name="tip" pos="{L2} 0 0"/>
        </body>
      </body>
    </body>
    <body name="block" pos="0.4 0.15 0.43">
      <freejoint name="block"/>
      <geom name="block" type="box" size="0.03 0.03 0.03" mass="0.1"/>
    </body>
  </worldbody>
  <actuator> <position name="shoulder" joint="shoulder"/> <position name="elbow" joint="elbow"/> </actuator>
</mujoco>
"""

def tip_position(shoulder, elbow):
    """Chapter-3 forward kinematics: tip (x, y) relative to the base."""
    return np.array([L1 * np.cos(shoulder) + L2 * np.cos(shoulder + elbow),
                     L1 * np.sin(shoulder) + L2 * np.sin(shoulder + elbow)])
```

이 장에서 배운 것이 다 들어 있습니다.

- `<default>`: 두 관절 모두 z축 경첩, 감쇠 0.05. 두 모터 모두 kp 50, `dampratio="1"`. 한 번만 적고 둘에 똑같이 씁니다(13차시).
- `damping="0.05"`: 관절 자체의 저항입니다. 빨리 돌수록 $-0.05\,\dot q$만큼 크게 막습니다.
- `integrator="implicitfast"`: 감쇠와 kv가 있는 장면이라 안정한 적분기를 골랐습니다(17차시).
- 몸체 안에 몸체를 넣은 팔 사슬, 손끝의 `tip` 사이트, 탁자 윗면(0.2 + 0.2 = 0.4m)에 놓인 상자(중심 0.43m, 반 높이 0.03m).
- 파이썬 f-string으로 `L1`, `L2`, 팔 높이를 XML에 끼워 넣어, 길이를 바꾸려면 변수 하나만 고치면 됩니다.

**`contype="0" conaffinity="0"`(슬라이드에 없는 부분).** 받침 원기둥은 아무것과도 충돌하지 않게 했습니다. 두 모양은 `(contype1 & conaffinity2) || (contype2 & conaffinity1)`이 참일 때만 충돌을 검사하므로 둘 다 0이면 절대 닿지 않습니다. 받침 원기둥은 팔 높이까지 올라와 있어 위팔 캡슐과 2cm쯤 겹칩니다. MuJoCo는 부모와 자식 몸체 사이의 충돌을 알아서 거르지만, 받침처럼 관절 없는 몸체는 세계와 한 덩어리로 취급되어 이 거르기가 적용되지 않습니다. 이번에 확인한 결과: 원본은 시작할 때 `ncon = 0`이고, 이 설정을 빼면 시작부터 접촉이 2개 생기며 어깨를 60°로 보낼 때 0.3초 뒤 각도가 59.4°에서 55.5°로 굼떠집니다. 장면을 만들면 `mj_forward` 직후 `ncon`이 0인지 확인하는 습관을 들이세요.

b22 실행 출력:

```text
관절: ['shoulder', 'elbow', 'block'] / nq = 9
액추에이터: ['shoulder', 'elbow']
어깨 액추에이터 kp: 50.0 / kv: 1.712
(  0도,  0도) 손끝: MuJoCo [0.55 0.  ], 순기구학 [0.55 0.  ]
( 30도, 60도) 손끝: MuJoCo [0.26 0.4 ], 순기구학 [0.26 0.4 ]
(-45도, 90도) 손끝: MuJoCo [ 0.389 -0.035], 순기구학 [ 0.389 -0.035]
```

- 관절 3개(어깨, 팔꿈치, 상자의 자유 관절), $nq = 1 + 1 + 7 = 9$.
- kv 1.712는 `dampratio="1"`로 MuJoCo가 계산한 값입니다. 유도는 16차시의 $k_v = 2\sqrt{k_p I_{\text{eff}}}$, $I_{\text{eff}} = 0.01466$입니다.
- `mj_forward`로 시간은 멈춘 채 자세만 바꿔 가며 순기구학과 비교했습니다. MuJoCo 손끝에서 받침 위치를 빼야 3장 식의 원점과 맞습니다.
- 손 계산 (−45°, 90°): $x = 0.30\cos(-45^\circ) + 0.25\cos 45^\circ = 0.212 + 0.177 = 0.389$, $y = 0.30\sin(-45^\circ) + 0.25\sin 45^\circ = -0.212 + 0.177 = -0.035$.

### 4.10 조립 ②: 목표 자세를 차례로 보내기 (슬라이드 45, `b23_arm_points.py`)

목표 관절 각도 네 쌍을 1초마다 바꿔 ctrl에 넣고 손끝이 지나간 길을 기록합니다. 마지막 (0, 0)은 출발 자세라 제자리로 돌아옵니다.

```python
targets_deg = [(-45, 45), (-60, 90), (-20, 30), (0, 0)]
for shoulder_deg, elbow_deg in targets_deg:
    data.ctrl[:] = np.deg2rad([shoulder_deg, elbow_deg])
    end = data.time + 1.0                         # hold this target for 1 s
    while data.time < end - 1e-9:
        mujoco.mj_step(model, data)
        mujoco.mj_forward(model, data)            # site position for the current state
        tip_path.append(data.site("tip").xpos[:2].copy())
```

실행 출력:

```text
목표 (-45도, 45도) → 손끝 목표 [ 0.462 -0.212], 도착 [ 0.462 -0.212], 차이 0.0mm
목표 (-60도, 90도) → 손끝 목표 [ 0.367 -0.135], 도착 [ 0.367 -0.135], 차이 0.0mm
목표 (-20도, 30도) → 손끝 목표 [ 0.528 -0.059], 도착 [ 0.528 -0.059], 차이 0.0mm
목표 (  0도,  0도) → 손끝 목표 [0.55 0.  ], 도착 [0.55 0.  ], 차이 0.0mm
상자 위치: [0.4  0.15 0.43] (처음 0.4 0.15 0.43)
저장: arm_points.png
```

- 네 목표 모두 1초 안에 0.1mm 안으로 도착했습니다. 이 팔은 수평면에서 움직여(z축 경첩) 중력이 관절을 처지게 하지 않으므로 16차시의 처짐이 없습니다.
- `.copy()`가 없으면 리스트의 모든 칸이 마지막 값이 됩니다. `data.site("tip").xpos`는 MuJoCo 메모리를 가리키는 창(view)이라 값이 계속 바뀌기 때문입니다.
- 상자는 그대로입니다(팔이 상자 쪽으로 가지 않음).

**왜 길이 곡선인가(슬라이드 45, 원고 설명을 풀어 쓴 것).** 관절 각도로 목표를 주면 두 관절이 따로따로 목표에 다가가고, 손끝은 그 결과를 3장의 순기구학으로 옮긴 자리라서 직선이 되지 않습니다. 손끝 속도는 3장의 $v = J(q)\,\dot q$이고, 출발 자세 $q = (0, 0)$에서는

$$
J(0, 0) = \begin{bmatrix} -L_1 s_1 - L_2 s_{12} & -L_2 s_{12} \\ L_1 c_1 + L_2 c_{12} & L_2 c_{12} \end{bmatrix}_{q=0} = \begin{bmatrix} 0 & 0 \\ 0.55 & 0.25 \end{bmatrix}
$$

이라 손끝은 처음에 y 방향으로만 움직입니다. 첫 목표는 (−45°, 45°)라서 어깨는 −(아래쪽), 팔꿈치는 +(위쪽)로 돕니다. 팔꿈치가 더 가벼워서($I_{\text{eff}}$ 0.00138 대 어깨 0.01466) 먼저 빨리 꺾이므로 $v_y = 0.55\dot q_1 + 0.25\dot q_2$가 처음에는 양수가 되고, 목표가 아래(−y)인데도 손끝이 먼저 위로 올라갑니다. 이번에 잰 첫 1초 동안 손끝 y의 범위는 −0.245 ~ +0.049m로, 원고의 "y = 0.05m 근처까지 올라갔다가 y = −0.25m 근처까지 내려간 뒤 돌아온다"와 같습니다.

교훈(원고): **관절 각도로 목표를 주면 손끝의 길은 정해지지 않습니다.** 컵을 들고 옮길 때처럼 손끝이 곧은 선을 따라가야 하면, 길을 잘게 나눈 점들을 차례로 줘야 합니다(3장 b26의 직선 그리기와 같은 생각). 그 점들을 고르는 일이 13장 경로 계획과 15장 매니퓰레이션의 주제입니다. 두 관절이 목표를 살짝 지나쳤다 돌아오는 것은 `dampratio="1"`이 관절마다 따로 계산한 값인데 실제로는 한 관절의 반동이 사슬로 이어진 다른 관절을 흔들기 때문입니다.

### 4.10 조립 ③: 상자를 밀어 떨어뜨리기 (슬라이드 46, `b24_arm_push.py`)

팔을 쭉 편 채 어깨를 0°에서 100°까지 돌려, 길목의 상자를 탁자 가장자리(y = 0.35m) 밖으로 밉니다. 한 번에 100°를 주면 팔이 휙 휘둘러져 상자가 멀리 날아가니 2초 동안 목표를 조금씩 키웁니다.

```python
block = model.geom("block").id
floor_table = {model.geom("floor").id, model.geom("table").id}

def geoms_touching_block():
    """Ids of geoms in contact with the block right now."""
    pairs = ({c.geom1, c.geom2} for c in data.contact[:data.ncon])
    return {g for pair in pairs if block in pair for g in pair - {block}}

ratio = min(data.time / 2.0, 1.0)                    # 0 -> 1 over 2 s
data.ctrl[:] = [np.deg2rad(100 * ratio), 0.0]
mujoco.mj_step(model, data)
touching = geoms_touching_block()
if touching - floor_table:                           # neither floor nor table = the arm
    events.setdefault("arm", data.time)              # keep only the first time
if model.geom("floor").id in touching:
    events.setdefault("floor", data.time)
```

실행 출력:

```text
팔이 상자에 처음 닿은 시각: 0.304초
상자가 바닥에 처음 닿은 시각: 1.362초
상자 마지막 위치: [0.194 0.461 0.03 ]
저장: arm_push_frames.png
```

- 마지막 높이 0.03m는 한 변 6cm 상자가 바닥에 놓인 높이, y = 0.461m는 탁자 가장자리 0.35m 바깥입니다.
- 프레임 격자(0.0, 0.4, 0.9, 1.2, 1.5, 2.5초)를 보면 팔이 상자를 탁자 가장자리까지 끌고 가고, 상자가 떨어진 뒤에도 팔은 계속 돌아 100°에서 멈춥니다. 이 PC에서 렌더링이 정상으로 나왔습니다(제목의 "초"만 글꼴 문제로 □).
- `geoms_touching_block`은 접촉 목록에서 상자가 들어간 짝만 골라 상대 번호를 모읍니다. `{c.geom1, c.geom2}` 집합을 쓰면 상자가 geom1인지 geom2인지 신경 쓸 필요가 없습니다. 슬라이드 46은 같은 일을 `other = c.geom2 if c.geom1 == block else c.geom1`로 적었습니다.
- `dict.setdefault`는 키가 없을 때만 값을 넣으므로 "처음 닿은 시각"이 한 번만 기록됩니다.
- 이런 "누가 누구와 닿았나" 코드는 15장에서 그리퍼가 물건을 제대로 잡았는지 확인할 때 그대로 씁니다.
- `python v01_viewer_pendulum.py --arm`은 같은 제어를 뷰어 창에서 보여 줍니다. 창 없이(`--headless`) 5초 돌린 상자 위치도 [0.194 0.461 0.03]으로 같습니다.

슬라이드 46의 비교표(천천히 대 한 번에)를 다시 돌려 확인했습니다.

| | 천천히(2초) | 한 번에(`ratio = 1.0`) |
|---|---|---|
| 팔이 닿음 | 0.304초 | 0.022초 |
| 바닥에 닿음 | 1.362초 | 0.418초 |
| 상자 마지막 위치 | (0.194, 0.461, 0.03) | (−0.069, 1.571, 0.03) |

### 실습: 완성본을 직접 바꿔 본다 (슬라이드 47)

| 실습 | 바꿀 것 | 결과(이번에 돌린 값) |
|---|---|---|
| 1. b24 | 처음부터 100° (`비율 = 1.0`) | 위 표: 0.022초에 닿고 0.418초에 바닥, y = 1.571m까지 날아감 |
| 2. b15 | `목표_도 = 90` | dampratio=1의 처짐이 커집니다. kp 5: 29.1° → 42.0°, kp 20: 10.7° → 13.7°, kp 100: 2.4° → 2.8°. 무게 토크 $mg\ell_c\sin\theta$가 90° 근처에서 더 크기 때문입니다 |
| 3. 팔장면 복사본 | `kp="50"`을 `"10"`으로, b23 실행 | 도착 오차는 여전히 0.1mm 안(0.02, 0.00, 0.01, 0.01mm). 수평 팔이라 처짐이 없습니다. 대신 느려집니다: 첫 목표에서 1° 안에 머무르기 시작하는 시각이 어깨 0.18 → 0.40초, 팔꿈치 0.13 → 0.29초. 손끝 y 범위는 −0.240 ~ +0.044m로 길 모양은 비슷합니다 |
| 더 해 보기 | 상자 밑면에 touch 센서를 달아 "떨어진 순간" 찾기 | 아래 "touch 센서 실험"을 보세요. 생각보다 까다롭습니다 |

**touch 센서 실험(이번에 직접 돌린 결과).** 17차시처럼 상자 바닥면을 덮는 납작한 사이트(`size="0.03 0.03 0.005"`)에 `touch`를 달고 b24와 같은 제어를 돌렸습니다.

- 0.2초(팔이 닿기 전): 0.981N. 0.1kg 상자의 무게 그대로입니다.
- 0.306초부터 0N: 팔이 상자를 처음 민 시각(0.304초)과 거의 같습니다. 밀리는 동안(0.4~1.0초) 상자는 탁자에서 0.3mm 떠서(높이 0.4303m) 팔에만 닿아 있었고, 접촉 목록에 탁자가 없었습니다. 그래서 "센서가 0이 된 순간 = 탁자를 벗어난 순간"이 성립하지 않습니다.
- 바닥에 떨어진 뒤에도 0N: 상자가 뒤집혀(상자의 z축이 (0, 0, −1)) 다른 면으로 내려앉았기 때문에 바닥면 사이트에는 접촉이 없습니다.

정리하면, 센서 하나로 사건을 찾으려면 그 센서가 무엇을 재는지(사이트 부피 안의 접촉만)와 물체가 뒤집힐 수 있다는 점을 같이 생각해야 합니다. 이 장면에서는 b24처럼 접촉 목록에서 "상자와 바닥의 접촉"을 찾는 방법이 더 믿을 만합니다. 같은 이유로 원고가 제안한 "탁자의 friction 바꾸기"는 밀리는 동안 상자가 탁자에 거의 닿지 않아 효과가 작을 수 있습니다(돌려 보지는 않았습니다).

원고 4.10 끝의 "더 해 볼 만한 것": kp를 10이나 200으로 바꿔 손끝 궤적 보기, 목표를 한 번에 100°로 주기, 상자 `mass`나 탁자 `friction` 바꾸기, `dampratio="1"`을 빼고 흔들림을 프레임 격자로 찍기.

### 확인 문제 (슬라이드 48)

책상 위에 가만히 놓인 휴대폰의 가속도계는 위쪽으로 얼마를 잴까요? 정답은 "다. +9.8m/s²(책상이 떠받치니까)"입니다. 가속도계는 중력을 뺀 나머지 힘을 잽니다. MuJoCo 상자도 바닥 위에서 [0, 0, 9.81], 떨어지는 동안 [0, 0, 0]이었습니다(17차시).

### 정리 (슬라이드 49, 원고 4.11)

- MJCF: `<option>`, `<worldbody>` 안의 `<body>`, `<geom>`, `<joint>`(hinge, slide, ball, free), `<site>`, `<default>`, `<asset>`. box의 size는 반 길이, 질량을 안 적으면 물의 밀도.
- MjModel과 MjData: 바뀌지 않는 설계도와 계속 바뀌는 상태. qpos, qvel은 관절마다 자리가 정해져 있고 자유·구관절은 쿼터니언을 씁니다.
- 시간: `mj_step`은 한 걸음 진행, `mj_forward`는 계산만. `mj_step` 직후의 `xpos`, 센서, 접촉은 한 걸음 전 값. 기본 적분기의 낙하 오차는 $\tfrac12 g h t$.
- 렌더링: `mujoco.Renderer`, 장면 속 카메라와 자유 카메라, 필요한 프레임만.
- 위치와 자세: `xpos`, `xquat`($[w,x,y,z]$), `xmat`(9칸), 이름으로 꺼내기.
- 액추에이터: 힘 = gain × ctrl + bias. motor는 토크, position은 kp 용수철(감쇠 없으면 흔들리고 중력에 처짐), velocity는 kv.
- 센서: `sensordata` 한 줄. 가속도계는 자유 낙하 0, 정지 +9.81.
- 접촉: `ncon`, `contact[i]`, `mj_contactForce`. 닿는 순간 무게의 25배.
- 안정성: 걸음이 가장 빠른 떨림에 비해 너무 크면 폭발($2/\omega$). 큰 감쇠에는 `implicitfast`.
- 실습: 관절 목표를 주면 손끝은 목표에 정확히 가지만 그 사이의 길은 휘어집니다.

### 자주 하는 실수 (18차시)

- 겉모습용 모양에 `contype="0" conaffinity="0"`을 빼먹어 팔이 굼떠지는 실수. 시작할 때 `ncon`을 확인합니다.
- MuJoCo 손끝(세계 좌표)과 3장 순기구학(받침 기준)을 받침 위치를 빼지 않고 비교하는 실수.
- 위치 리스트에 `.copy()` 없이 `xpos`를 넣는 실수.
- 관절 목표를 한 번에 크게 바꿔 팔이 휘둘러지는 실수. 목표를 조금씩 바꿉니다(b24의 `ratio`).
- 접촉 짝에서 상자가 geom1이라고 가정하는 실수.

### 맞는 위키백과 문서

Robot kinematics, Motion planning, Collision detection.

---

## 4장 다음 (슬라이드 49, 원고 4.11 끝)

지금까지는 파이썬 프로그램 하나가 장면을 만들고, 명령을 넣고, 센서를 읽고, 그림까지 혼자 했습니다. 진짜 로봇의 소프트웨어는 카메라를 읽는 프로그램, 팔을 움직이는 프로그램, 경로를 계획하는 프로그램이 따로 돌면서 메시지를 주고받습니다. 5장(ROS 2 기초, 2026-11-19 수업)은 노드, 토픽, 서비스, 액션으로 로봇 프로그램을 나누고 잇는 법을 배웁니다. 이 장의 시뮬레이션은 그때 "진짜 로봇 대신 서 있는 가짜 로봇"으로 다시 나옵니다.

---

## 위젯 제안 (웹 페이지 단계용)

각도는 도로 입력받아 안에서 라디안으로 바꾸기를 권합니다. 아래 기대값은 모두 이번 실행에서 나온 값입니다. 브라우저에서는 MuJoCo를 돌릴 수 없으므로(게시 페이지는 파이썬을 못 돌림) 아래 식을 자바스크립트로 직접 계산하는 위젯입니다.

### 13차시: 진자 놀이터

- 입력: 처음 각도(5~170°), 시간 슬라이더, "작은 각도 근사" 비교 스위치.
- 그림: 회전 중심 (0, 0, 1), 0.5m 줄, 공, 지나간 각도 그래프.
- 식: 반암시적 오일러로 $I\ddot\theta = -mg\ell\sin\theta$, $I = m(\ell^2 + \tfrac25 r^2)$, $h = 0.002$.
- 테스트: 90° → 0.2초 67.5°, 0.4초 6.6°, 0.6초 −58.7°, 0.8초 −89.2°, 1.0초 −75.3°. 맨 아래 첫 통과 0.420초. 주기 30° 약 1.446초, 90° 약 1.678초, 작은 각도 1.421초.

### 13차시: 모양 질량 계산기

- 입력: type(box, sphere, capsule, cylinder), size 값, density 또는 mass.
- 그림: 반 길이를 표시한 모양 그림과 질량.
- 테스트: box 0.1 → 8.000kg, 0.05 → 1.000kg, sphere 0.1 → 4.189kg, capsule fromto 0.5 반지름 0.02 → 0.662kg, box 0.1 density 20 → 0.160kg.

### 14차시: qpos 칸 배치도

- 입력: 관절 종류를 순서대로 추가(hinge, slide, ball, free, 관절 없음).
- 그림: qpos 칸과 qvel 칸을 색으로 나란히, 각 관절의 qposadr과 dofadr.
- 테스트: hinge, slide, ball, free → qpos [0:1] [1:2] [2:6] [6:13], qvel 시작 0, 1, 2, 5, nq 13, nv 11.

### 14차시: mj_step 단계 보기

- 입력: "forward", "step" 버튼, qpos 직접 바꾸기.
- 그림: qpos 높이와 xpos 높이를 나란히, 단계 표시(계산 → 힘 → 적분).
- 테스트: 1m 공, step 100번 → qpos 0.8018, xpos 0.8058, forward 뒤 0.8018. qpos를 0.3으로 → xpos 0.8018, forward 뒤 0.3.

### 15차시: 자유 낙하 채점기

- 입력: timestep(0.0005~0.2초), 시간 t.
- 그림: 정확한 곡선과 계단식 점, 차이 막대.
- 식: $z_n = z_0 - \tfrac12 g t^2 - \tfrac12 g h t$.
- 테스트: 1초 뒤 차이 0.002 → −9.810mm, 0.001 → −4.905mm, 0.0005 → −2.453mm, 0.004 → −19.620mm, 0.2 → 약 −981mm.

### 15차시: 비탈 위 상자

- 입력: 경사각, 마찰 계수.
- 그림: 힘 분해 화살표($mg\sin\theta$, $mg\cos\theta$, $\mu N$), 1초 이동 거리.
- 식: $\mu < \tan\theta$이면 $a = g(\sin\theta - \mu\cos\theta)$.
- 테스트(20°): μ 0.1 → 식 1.217m(MuJoCo 1.219), 0.2 → 0.756(0.757), 0.3 → 0.295(0.297), 0.35 → 0.064(0.074), 0.37 → 0(0.020), 0.4 → 0(0.004), 0.6 → 0(0.002). elliptic + impratio 10이면 0.37, 0.4, 0.6 모두 0.0002m.

### 15차시: 튀는 공과 반발 계수

- 입력: 감쇠비 $\zeta$ 또는 (강성, 감쇠).
- 그림: 높이-시간 그래프, $e$와 $e^2$.
- 식: $e = \exp(-\zeta\pi/\sqrt{1-\zeta^2})$, 튀는 높이 $0.9e^2$.
- 테스트: (−10000, −10) → $\zeta$ 0.05, 예상 0.657m, MuJoCo 0.650m. 기본값(0.02 1) → 0m. (0.02 0.1)은 단순 식(0.48m)과 MuJoCo(0.043m)가 다르다는 것을 표시.

### 16차시: 액추에이터 세 종류 비교

- 입력: 종류(motor, position, velocity), ctrl, kp 또는 kv, 감쇠 켜기.
- 그림: 각도와 각속도 그래프, 힘 막대.
- 식: $I = 0.01576$, motor $\alpha = u/I$, position $q = u(1 - \cos\omega_n t)$, $\omega_n = \sqrt{k_p/I}$, velocity $\omega = u(1 - e^{-k_v t/I})$.
- 테스트: 0.5/1.0/2.0초 → motor 각도 0.40, 1.59, 6.35, 속도 1.59, 3.17, 6.35. position(kp 2) 0.20, 0.72, 1.85. velocity 1.00. 힘 [0.05, 1.579, 0], [0.05, 0.514, 0], [0.05, −1.725, 0].

### 16차시: 진자 서보 (kp와 dampratio)

- 입력: 목표 각도, kp, dampratio(0 또는 1).
- 그림: 각도 그래프, 평형점 표시, 처짐.
- 식: 평형 $k_p(\theta^{*} - \theta) = 4.93\sin\theta$, 감쇠 $k_v = 2\zeta\sqrt{k_p I}$.
- 테스트(목표 60°): kp 5/20/50/100/200/1000 → 3초 뒤 30.9, 49.3, 55.4, 57.6, 58.8, 59.8°, 감쇠 없을 때 최대 63.5, 100.9, 112.1, 116.0, 118.0, 119.7°. 목표 90°: kp 5/20/100 → 48.0, 76.3, 87.2°.

### 16차시: 제어 루프 (motor PD)

- 입력: kp, kd, 목표.
- 그림: 각도와 토크 그래프, 무게 토크 선.
- 식: $\tau = k_p e - k_d\dot\theta$, 평형 $k_p(\theta^{*} - \theta) = 4.905\cos\theta$.
- 테스트: kp 40, kd 4, 목표 60° → 0.3초 59.0°, 토크 −1.46. 1초 56.1°, 2.72. 2초 56.1°, 2.74. kp 200 → 59.3°, 처짐 0.7°.

### 16차시: 문과 손잡이 좌표

- 입력: 문 각도.
- 그림: 위에서 본 문, 손잡이 점, xquat 네 숫자.
- 테스트: 30° → xquat (0.9659, 0, 0, 0.2588), 손잡이 (1.631, 0.307, 1).

### 17차시: 가속도계 읽기

- 입력: 상태(자유 낙하, 바닥 위 정지, 위로 가속하는 엘리베이터 a).
- 그림: 실제 가속도, 중력, 측정값 화살표.
- 식: $a_{\text{meas}} = a - g_{\text{vec}}$.
- 테스트: 낙하 (0, 0, 0), 정지 (0, 0, 9.81).

### 17차시: timestep 폭발 관찰기

- 입력: timestep(0.001~0.025초), 강성 k.
- 그림: 점으로 찍은 진동, 고윳값의 크기, 불변 타원.
- 식: $A = \begin{bmatrix}1-h^2\omega^2 & h\\ -h\omega^2 & 1\end{bmatrix}$, $x_{\max} = x_0/\sqrt{1-(h\omega)^2/4}$.
- 테스트(k 10000): 0.002 → 0.1005m, 0.019 → 0.3202m, 0.021 → 7.859e+05m(24걸음), 고윳값 −1.877. 경계 위 0.02 → 5.1m(25걸음, 걸음마다 0.2m씩 커짐, 상태 "불안정"), 바로 아래 0.0195 → 0.45m(2026-12-08 더함).

### 17차시: 적분기와 감쇠

- 입력: kv, timestep, 적분기.
- 그림: 위치 그래프, 곱하는 수 $1 - hk_v/m$ 대 $1/(1 + hk_v/m)$.
- 테스트: kv 20 → 모두 0.1000m. kv 300, h 0.01 → Euler, RK4 폭발(리셋 후 0.0000m), implicitfast 0.0487m.

### 18차시: 2관절 팔 궤적

- 입력: 목표 각도 목록, kp.
- 그림: 위에서 본 탁자, 상자, 손끝 궤적, 관절 각도 그래프.
- 식: 순기구학 $L_1 = 0.30$, $L_2 = 0.25$. 관절 응답은 브라우저에서 간단한 2차 응답으로 흉내 내되, 정확한 궤적은 MuJoCo 결과 그림(`arm_points.png`)을 함께 보여 주기를 권합니다.
- 테스트: (0, 0) → (0.55, 0). (30, 60) → (0.26, 0.40). (−45, 90) → (0.389, −0.035). (−45, 45) → (0.462, −0.212). (−60, 90) → (0.367, −0.135). (−20, 30) → (0.528, −0.059). 첫 구간 손끝 y 범위 −0.245 ~ 0.049m.

### 18차시: 상자 밀기 사건 표

- 입력: 천천히(2초) / 한 번에.
- 그림: 프레임 격자 그림(`arm_push_frames.png`)과 사건 시각.
- 테스트: 천천히 0.304초, 1.362초, (0.194, 0.461, 0.03). 한 번에 0.022초, 0.418초, (−0.069, 1.571, 0.03).

---

## 용어집

| 한국어 | 영어 | 한 줄 뜻 |
|---|---|---|
| 물리 엔진 | physics engine | 상태와 힘으로 아주 짧은 시간 뒤의 상태를 계산하는 프로그램 |
| 시뮬레이터 | simulator | 물리 엔진으로 가상 실험을 하는 도구 |
| 장면 파일 | MJCF (MuJoCo XML format) | MuJoCo 장면을 적는 XML 형식 |
| 태그, 속성 | tag, attribute | `<geom size="0.1"/>`의 `geom`과 `size="0.1"` |
| 몸체 | body | 위치와 자세를 가진 뼈대. 보이지 않음 |
| 모양 | geom (geometry) | 몸체에 붙은 형태. 충돌, 질량, 겉모습 |
| 사이트(표시점) | site | 질량과 충돌이 없는 점. 손끝, 센서 자리 |
| 관절 | joint | 몸체가 부모에 대해 움직일 수 있는 방식 |
| 경첩 관절 | hinge joint | 축 하나로 도는 관절(qpos 1칸) |
| 직선 관절 | slide joint (prismatic) | 축 하나로 미끄러지는 관절(qpos 1칸) |
| 구관절 | ball joint | 한 점을 중심으로 도는 관절(qpos 4칸, qvel 3칸) |
| 자유 관절 | free joint | 어디로든 움직이는 관절(qpos 7칸, qvel 6칸) |
| 기본값 묶음 | default class | 안 적은 속성의 공통값 |
| 재질, 텍스처 | material, texture | 겉모습만 바꾸는 자원(`<asset>`) |
| 설계도 / 상태 | MjModel / MjData | 바뀌지 않는 값 / 걸음마다 바뀌는 값 |
| 관절 위치, 관절 속도 | qpos, qvel | 관절 값과 속도를 한 줄로 이은 배열 |
| 시간 간격 | timestep | 한 걸음의 시간(기본 0.002초) |
| 한 걸음 진행 / 계산만 | mj_step / mj_forward | 시간 진행 / 시간은 그대로 |
| 되감기 | mj_resetData | 데이터를 처음 상태로 |
| 쿼터니언 | quaternion | 자세를 숫자 4개 $[w,x,y,z]$로 |
| 반암시적 오일러 | semi-implicit Euler (symplectic Euler) | 속도를 먼저, 새 속도로 위치를 고치는 적분 |
| 적분기 | integrator | 다음 상태를 계산하는 방법(Euler, implicitfast, RK4) |
| 렌더러 | renderer | 장면을 사진(숫자 배열)으로 찍는 도구 |
| 방위, 고도 | azimuth, elevation | 자유 카메라의 수평 각도와 내려다보는 각도(도) |
| 프레임 | frame | 동영상의 한 장 |
| 대화형 뷰어 | interactive viewer | 마우스로 돌려 보는 창 |
| 마찰 계수 | friction coefficient ($\mu$) | 미끄러짐을 버티는 정도 |
| 수직항력 | normal force | 면이 수직으로 받치는 힘 |
| 부드러운 접촉 | soft contact | 계산 안정을 위해 조금 파고드는 접촉 |
| 반발 계수 | coefficient of restitution | 충돌 뒤 속도 / 충돌 전 속도 |
| 감쇠비 | damping ratio ($\zeta$) | 1이면 임계 감쇠, 흔들림 없이 가장 빨리 멈춤 |
| 임계 감쇠 / 과감쇠 | critical damping / overdamping | $\zeta = 1$ / $\zeta > 1$ |
| 액추에이터 | actuator | 관절에 힘을 주는 장치(모터) |
| 토크 | torque | 돌리는 힘(N·m) |
| 제어 루프 | control loop | 감지 → 판단 → 명령 → 진행의 반복 |
| 비례 이득, 미분 이득 | proportional gain $k_p$, derivative gain $k_d$ | 오차와 속도에 곱하는 수 |
| 처짐(정상 상태 오차) | steady-state error | 하중 때문에 목표에 못 미치는 차이 |
| 관성 모멘트 | moment of inertia | 돌리기 어려운 정도(kg·m²) |
| 질량 행렬 | mass matrix ($M$) | 관절 가속도와 토크를 잇는 관성 행렬 |
| 센서 | sensor | 로봇이 재는 값 |
| 가속도계 | accelerometer | 중력을 뺀 가속도(비력)를 재는 센서 |
| 자이로 | gyroscope (gyro) | 각속도를 재는 센서 |
| 관성 측정 장치 | IMU (inertial measurement unit) | 가속도계 + 자이로 |
| 비력 | specific force | 중력을 뺀 나머지 힘이 주는 가속도 |
| 접촉 | contact | 두 모양이 닿은 곳 |
| 접촉 법선 | contact normal | 접촉면에 수직인 방향 |
| 충격량 | impulse | 힘 × 시간, 운동량의 변화 |
| 고유 각진동수 | natural angular frequency ($\omega_n$) | $\sqrt{k/m}$ |
| 수치 안정성 | numerical stability | 걸음마다 오차가 커지지 않는 성질 |
| 룽게-쿠타 4차 | RK4 (Runge-Kutta 4th order) | 한 걸음에 네 번 계산하는 적분 |
| 제원표 | spec sheet | 로봇의 사양 표 |
| 자유도 | degree of freedom (DOF) | 독립적으로 움직이는 수 |
| 작업 반경 | reach | 손끝이 닿는 최대 거리 |
| 가동 범위 | joint range | 관절이 돌 수 있는 각도 |
| 순기구학 | forward kinematics | 관절 각도 → 손끝 위치(3장) |
| 야코비안 | Jacobian | 관절 속도 → 손끝 속도(3장) |
| 경로 계획 | path planning | 손끝이 지나갈 길 고르기(13장) |
| 도메인 무작위화 | domain randomization | 질량, 마찰을 바꿔 가며 학습(17장, 20장) |

---

## 예제 파일 목록 (차시별 한 줄)

13차시

- `v01_viewer_pendulum.py`: 진자(또는 `--arm`으로 팔 장면)를 대화형 뷰어 창에 띄운다. `--headless`는 창 없이 5초 계산.
- `b01_hello.py`: 90°에서 놓은 0.5m 진자의 각도를 0.2초마다 출력한다.
- `v05_pendulum_numbers.py`: 슬라이드 8의 숫자(0°/90° 공 위치, 0.2초 뒤 67.5°)를 출력한다.
- `b02_first_scene.py`: 바닥 위 1m 공 장면을 만들고 timestep, 중력, 몸체·관절 수, nq·nv, 질량을 읽는다.
- `arm_scene.py`: 탁자 위 평면 2관절 팔과 상자의 MJCF, 그리고 3장 순기구학 함수(18차시에 본격 사용).
- `b05_geom_mass.py`: 상자, 공, 캡슐, 밀도·질량 지정 모양의 질량을 출력한다.
- `b06_default_asset.py` (교재만): default 묶음과 class, texture와 material.

14차시

- `b03_model_data.py`: 한 모델로 두 데이터를 만들고, 되감기와 달 중력을 시험한다.
- `v03_skeleton.py`: 4단 뼈대 코드로 팔을 (30°, 60°)로 보내고 손끝을 읽는다.
- `b04_joint_types.py`: hinge, slide, ball, free 관절의 qpos·qvel 자리를 출력한다.
- `b07_step_forward.py`: mj_step 직후 xpos가 한 걸음 전 값임을 보여 준다.

15차시

- `b11_render.py`: 장면 속 카메라와 자유 카메라로 한 장씩 찍어 `render_cameras.png`로 저장한다.
- `b12_frames.py`: 튀며 구르는 공을 1/30초마다 찍어 프레임 격자 PNG와 GIF로 저장한다.
- `frame_tools.py`: 여러 프레임을 행×열 격자 PNG로 저장하는 `frame_grid`.
- `b08_free_fall.py`: 10m 자유 낙하를 간격 세 가지로 돌려 식과 비교한다(오차 $\tfrac12 g h t$).
- `b09_slope.py`: 20° 비탈의 상자를 마찰 네 가지로 미끄러뜨려 식과 비교한다.
- `b10_bounce.py`: solref 세 가지로 공을 떨어뜨려 파고듦과 튀는 높이를 재고 그래프를 저장한다.

16차시

- `v02_control_loop.py`: motor 토크로 PD 제어 루프를 직접 짜서 막대를 60°로 든다(처짐 3.9°).
- `b13_pose_read.py`: 30° 연 문의 xpos, xquat, xmat과 손잡이 사이트 위치를 읽고 손 계산과 비교한다.
- `v04_joint_vs_actuator.py`: 관절만 있는 팔과 position 액추에이터를 단 팔의 처짐을 비교한다.
- `b14_actuators.py`: motor, position, velocity 액추에이터를 같은 막대에 달아 비교한다.
- `b15_position_kp.py`: 매달린 진자에서 kp와 dampratio에 따른 흔들림과 처짐을 그린다.

17차시

- `b16_sensors.py`: 가속도계, 자이로, touch, framepos, jointpos, jointvel을 달아 낙하 중과 정지 후를 비교한다.
- `b17_gyro_check.py` (교재만): 자이로 값을 2장 방식으로 쌓아 MuJoCo 자세와 비교한다(읽는 시점의 차이).
- `gyro_data.py`, `quaternion_tools.py`, `rotation_tools.py`: 2장 도우미(증분 쿼터니언, 쿼터니언 곱·사이각, Rz·깔끔).
- `b18_contacts.py`: 떨어지는 상자의 접촉 목록과 수직력을 읽고 그래프를 저장한다.
- `b19_timestep.py`: 단단한 용수철을 timestep 세 가지로 돌려 폭발을 보인다.
- `b20_integrators.py`: 큰 감쇠에서 Euler, implicitfast, RK4를 비교한다.
- `b21_speed.py` (교재만): 진자와 상자 20개 장면의 실제 시간 배수를 잰다.

18차시

- `b22_arm_check.py`: 팔장면의 관절, 액추에이터, kv를 출력하고 손끝을 3장 순기구학과 비교한다.
- `b23_arm_points.py`: 목표 자세 네 개를 1초씩 보내고 손끝 궤적과 관절 각도 그래프를 저장한다.
- `b24_arm_push.py`: 어깨 목표를 2초 동안 0→100°로 올려 상자를 밀고, 접촉으로 닿은 시각을 찾는다.

테스트

- `test_v01_viewer.py`, `test_v02_control_loop.py`, `test_v03_v05.py`: 보충 예제가 슬라이드 숫자와 같은지 확인하는 pytest(이번에 13개 통과).

---

## 스스로 점검 문제

답은 다음 절에 따로 있습니다.

1. MJCF에서 링크 하나를 만들려면 어떤 두 태그가 필요한가요? 바닥처럼 `worldbody`에 바로 놓인 geom은 어떻게 되나요?
2. `<geom type="box" size="0.1 0.2 0.05"/>`의 질량은 몇 kg인가요(밀도 기본값)?
3. 반지름 0.05m 공의 질량은? 그리고 `mass="2"`를 적으면?
4. 자유 관절 하나, 경첩 두 개, 구관절 하나가 이 순서로 있는 장면의 nq와 nv는? 구관절의 qpos 시작 번호는?
5. z축으로 90° 돈 자세의 쿼터니언 $[w, x, y, z]$는?
6. MjModel과 MjData 중 timestep은 어디에 있나요? qpos는? 중력을 바꾸면 어느 데이터에 적용되나요?
7. `mj_step`을 100번 부른 직후 `data.body("ball").xpos`와 `data.qpos`의 높이가 다른 이유는?
8. timestep 0.004초로 10m 자유 낙하를 2초 돌리면 높이 오차는 약 몇 mm인가요?
9. 30° 비탈에서 마찰 계수 0.3인 상자는 미끄러지나요? 미끄러진다면 가속도는?
10. 자유 카메라의 azimuth와 elevation의 단위는? Renderer로 1280×720을 찍으려면 무엇이 필요한가요?
11. b12에서 걸음마다 사진을 찍지 않는 이유와, 프레임을 찍기 직전에 `mj_forward`를 부르는 이유는?
12. motor, position, velocity 액추에이터에서 ctrl의 뜻은 각각 무엇인가요? 일반식 $\tau = \text{gain}\cdot u + b_0 + b_1 q + b_2\dot q$에서 position의 gain과 bias는?
13. 감쇠 없는 position 액추에이터에 목표 1rad를 주면 정지 상태에서 출발한 관절은 어디까지 가나요(중력 없음)?
14. b15에서 kp를 키우면 처짐은 어떻게 되나요? 0이 되나요?
15. `dampratio="1"`일 때 MuJoCo는 $k_v$를 어떻게 정하나요?
16. 책상 위에 놓인 IMU의 가속도계는 무엇을 읽나요? 떨어지는 중에는?
17. touch 센서를 크기 없는 사이트에 달면 어떻게 되나요?
18. 0.45m 높이에서 바닥면이 떨어지기 시작한 상자가 바닥에 닿는 시각을 식으로 구하면? MuJoCo는 왜 한 걸음 늦게 알려 주나요?
19. 강성 40000N/m, 질량 1kg 용수철을 기본 Euler로 돌릴 때 timestep이 얼마보다 작아야 버티나요? 그 값 그대로 돌리면 어떻게 되나요?
20. b19에 `integrator="implicitfast"`를 넣으면 0.021초의 폭발이 사라지나요? 이유는?
21. $m = 1$, $k_v = 300$, $h = 0.01$에서 Euler가 터지는 이유를 한 줄 식으로 보이세요.
22. 팔장면의 받침 원기둥에 `contype="0" conaffinity="0"`을 준 이유는?
23. b23에서 손끝이 목표점 사이를 곧게 가지 않는 이유는? 곧게 가게 하려면?
24. b24에서 어깨 목표를 2초 동안 조금씩 올리는 이유는?
25. 슬라이드 37의 kp 표에서 고쳐 읽어야 할 점은?

---

## 스스로 점검 문제 답

1. `body`(위치)와 `geom`(모양, 질량). worldbody에 바로 놓인 geom은 세계에 고정되어 움직이지 않습니다.
2. 한 변이 0.2 × 0.4 × 0.1m라 부피 0.008m³, 8kg입니다(size는 반 길이).
3. $\tfrac43\pi(0.05)^3 \times 1000 = 0.524$kg(b01 진자 공과 같음). `mass="2"`면 2kg.
4. nq = 7 + 1 + 1 + 4 = 13, nv = 6 + 1 + 1 + 3 = 11. 구관절 qpos는 9번부터(7 + 1 + 1).
5. $[\cos 45^\circ, 0, 0, \sin 45^\circ] = [0.7071, 0, 0, 0.7071]$.
6. timestep은 MjModel(`model.opt.timestep`), qpos는 MjData. 모델을 바꾸면 그 모델을 쓰는 모든 데이터에 적용됩니다.
7. mj_step은 맨 끝에 적분하므로 끝난 직후의 xpos는 걸음을 시작할 때 계산한 값(한 걸음 전)입니다. qpos는 이미 새 값입니다. `mj_forward`를 부르면 같아집니다.
8. $\tfrac12 g h t = \tfrac12(9.81)(0.004)(2) = 0.0392$m $\approx 39$mm(식보다 낮음).
9. $\tan 30^\circ = 0.577 > 0.3$이라 미끄러집니다. $a = 9.81(\sin 30^\circ - 0.3\cos 30^\circ) = 9.81(0.5 - 0.260) = 2.36\,\mathrm{m/s^2}$.
10. 도. 기본 한계가 640×480이라 XML에 `<visual><global offwidth="1280" offheight="720"/></visual>`가 필요합니다.
11. 걸음마다 찍으면 1초에 500장이라 무겁고, 30장/초면 충분합니다. mj_step 직후의 위치는 한 걸음 전 값이라 그림을 지금 상태에 맞추려고 mj_forward를 부릅니다.
12. motor: 토크, position: 목표 각도, velocity: 목표 각속도. position은 gain $= k_p$, bias $= (0, -k_p, 0)$(감쇠를 주면 $b_2 = -k_v$).
13. $q(t) = 1 - \cos\omega_n t$라서 0과 2rad 사이를 오갑니다(b14에서 2초에 1.85rad).
14. 줄어들지만 0이 되지 않습니다. 멈춘 자리에서 $k_p(\theta^{*} - \theta) = mg\ell_c\sin\theta$가 성립해야 하므로 무게 토크만큼의 차이가 남습니다. 없애려면 적분 제어(12장)가 필요합니다.
15. $k_v = 2\zeta\sqrt{k_p I_{\text{eff}}}$, $\zeta = 1$, $I_{\text{eff}} = 1/(M^{-1})_{ii}$(처음 자세의 질량 행렬). 팔장면 어깨에서 1.712.
16. 위쪽으로 +9.81m/s²(바닥이 떠받치는 힘). 떨어지는 중에는 0.
17. 사이트 부피 안의 접촉만 세므로 늘 0을 읽습니다. 접촉면을 덮는 부피 있는 사이트를 달아야 합니다.
18. $t = \sqrt{2 \times 0.45 / 9.81} = 0.303$초. mj_step 뒤의 접촉 목록은 걸음 시작 때 찾은 것인데 시각은 이미 한 걸음 지났고, 걸음 사이에 이미 파고든 뒤에 발견되기 때문입니다.
19. $\omega = \sqrt{40000/1} = 200$rad/s이므로 $h < 2/\omega = 0.01$초여야 합니다. 0.01초 그대로는 $h\omega = 2$라 고윳값이 $-1$ 하나로 겹치고, 진폭이 걸음 수에 비례해 늘어나서 버티지 못합니다. 0.1m 당겼다 놓으면 위치가 0.1, −0.3, 0.5, −0.7m로 걸음마다 0.2m씩 커지고 0.5초 뒤 10.1m입니다(2026-12-08에 MuJoCo 4.0.1로 확인).
20. 사라지지 않습니다(학습자 실험에서 같은 숫자). implicitfast는 속도에 비례하는 힘만 다음 속도로 계산하는데, 이 장면의 힘은 위치에 비례하는 용수철 힘뿐입니다. timestep을 줄여야 합니다.
21. $v_{k+1} = (1 - hk_v/m)v_k = (1 - 3)v_k = -2v_k$. 걸음마다 크기가 2배.
22. 받침 원기둥이 위팔 캡슐과 겹치는데, 관절 없는 받침은 세계와 한 덩어리라 부모-자식 충돌 거르기가 적용되지 않습니다. 그대로 두면 시작부터 접촉이 생겨 어깨가 굼떠집니다(0.3초 뒤 59.4° 대신 55.5°).
23. 두 관절이 따로 목표에 다가가고, 손끝은 순기구학($v = J\dot q$)을 거친 결과라 곡선이 됩니다. 곧게 가려면 손끝 직선 위의 점들을 잘게 나눠 역기구학으로 바꾼 관절 목표를 차례로 줍니다(13장 경로 계획).
24. 한 번에 100°를 주면 팔이 휘둘러져 0.022초에 상자를 치고 상자가 y = 1.571m까지 날아갑니다. 천천히 올리면 0.304초에 닿아 밀고 1.362초에 탁자 가장자리 밖으로 떨어집니다.
25. 표의 숫자는 kp 5, 20, 100의 결과입니다. kp 50, 200, 1000의 실제 처짐은 4.6°, 1.2°, 0.2°입니다.
