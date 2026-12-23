# 6장 URDF와 시각화 코드 영문판 (06-urdf)

이 폴더에는 "파이썬 완전 백과사전 3권" 6장(URDF와 시각화, 24~28차시, 수업일 2026-11-20)의 예제를 영어 이름으로 다시 쓴 파일이 있습니다. 기준은 수업 판입니다. 로봇 과정 저장소의 커밋 `cf9b115`(2026-11-20 16:14)에 들어 있는 `src/06-urdf/`를 `git archive`로 꺼내 옮겼습니다. 학습자가 커밋하지 않고 고친 파일은 없었습니다(`git diff` 비어 있음). 28차시 보강 폴더 `로봇 기초 5일차 28보강 코드/`는 커밋되지 않은 폴더라서 작업 폴더의 파일(파일 시각 2026-11-22)을 그대로 기준으로 삼았습니다.

바뀐 것은 이름, 주석, 독스트링(docstring), 출력 문구, 그림 속 글자, 파일 이름입니다. 계산과 순서는 원본과 같습니다.

- 파이썬 44개(본 폴더 32개, `revised/` 4개, `supplement28/` 8개), 셸 스크립트 5개, PowerShell 1개, URDF와 xacro 4개, 데이터 파일 1개(`supplement28/pts.npy`, 바이트까지 같게 복사)
- `outputs/`: 이 PC에서 영문판을 돌린 출력입니다. 본 폴더 예제의 출력(txt 13개, png 3장), `ros_standin/`(ROS 대역으로 돌린 출력 15개, 아래 "ROS 대역" 참고), `revised/`(txt 4개, 그림 16장), `supplement28/`(txt 8개, 렌더 2장, 그림 13장)
- 옮기지 않은 것: `주제 선정 가이드라인.md`(팀 프로젝트 주제 안내, 이 장 밖), `개정/fig/f16_collision_먼저.png`와 보강 폴더의 `fig/` 15장(그림 도구가 만든 결과물입니다. 영문판을 돌려 `outputs/`에 다시 만들었습니다. SO-101 공식 사진 두 장은 다시 만들 수 있었지만 제조사 제품 사진이라 이 저장소에 두지 않았습니다)

## 첫 줄의 원본 표시

- 교재 저장소에도 있는 32개 파일(`b01`~`b23`과 도우미 9개)은 첫 줄이 `# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c06/<원래 파일 이름>`입니다. 한글 파일 이름은 퍼센트 인코딩했습니다. 노트 단계가 2026-11-26에 git 해시로 원격과 같음을 확인한 파일들입니다.
- 교재 저장소에 없는 수업용 파일(`mycobot_urdf.py`, `b24`, `b25`, `lab24`~`lab28`, `revised/`, `supplement28/`)은 첫 줄이 `# English rewrite of the course repository file src/06-urdf/<원래 경로> (...)`입니다. 괄호 안에 수업 파일(class file), 강사 실습 파일(instructor lab file), 강사 개정 파일(instructor revision), 강사 그림·계산 도구 가운데 무엇인지 적었습니다.
- URDF와 xacro 파일은 1행이 XML 선언(`<?xml version="1.0"?>`)이어야 합니다. 그래서 원본 표시를 2행 주석의 맨 앞에 넣고, 원래 2행에 있던 설명은 같은 주석의 괄호 안으로 옮겼습니다. 새 줄이나 새 주석은 더하지 않았습니다. `b10`이 `wc -l`로 xacro 파일과 펼친 URDF의 줄 수(55, 190)를 찍고, `lab26`도 펼친 URDF의 줄 수(190)를 찍기 때문입니다. xacro는 문서 맨 앞의 주석을 펼친 결과에도 남깁니다.
- `two_link_arm.urdf`의 2행 주석에는 `: `(쌍점과 빈칸)과 ` #`을 쓰지 않았습니다. `b12`가 이 파일 전체를 명령줄 `-p robot_description:=...`로 넘기고, 그 값은 YAML로 읽히기 때문입니다. PyYAML로 읽어 보니 원본과 영문판 모두 문자열 하나로 읽혔습니다.

## 한글 파일 이름 대응표

| 원본 | 영문판 |
|---|---|
| `회전도구.py` | `rotation_tools.py` (3장 영문판과 같은 내용, 첫 줄만 v3c06 주소) |
| `팔도구.py` | `arm_tools.py` (3장 영문판과 같은 내용, 첫 줄만 v3c06 주소) |
| `urdf기구학.py` | `urdf_kinematics.py` |
| `팔URDF.py` | `arm_urdf.py` |
| `tf도구.py` | `tf_tools.py` |
| `마이코봇URDF.py` | `mycobot_urdf.py` |
| `팔보기.launch.py` | `arm_view.launch.py` |
| `두관절팔.urdf` | `two_link_arm.urdf` |
| `예제팔.urdf.xacro` | `example_arm.urdf.xacro` |
| `세관절팔.urdf.xacro` | `three_joint_arm.urdf.xacro` |
| `개정/` | `revised/` (`b00_docker_run_windows.ps1`, `b20_tf_plot_host.py`, `b23_trace_plot_host.py`는 이름이 같음) |
| `개정/세관절팔.urdf.xacro` | `revised/three_joint_arm.urdf.xacro` |
| `개정/그림_만들기.py`, `개정/그림_만들기2.py` | `revised/make_figures.py`, `revised/make_figures2.py` |
| `로봇 기초 5일차 28보강 코드/` | `supplement28/` |
| `so101_토크.py`, `so101_계산.py` | `so101_torque.py`, `so101_calc.py` |
| `mycobot_메시변환.py`, `렌더_28.py` | `mycobot_mesh_convert.py`, `render_28.py` |
| `그림_만들기_28.py` | `make_figures_28.py` |
| `그림_dh.py`, `그림_dh_단계.py`, `그림_ik_단계.py` | `fig_dh.py`, `fig_dh_steps.py`, `fig_ik_steps.py` |

`b01`~`b25`, `lab24`~`lab28`은 이름이 같습니다. 식별자 대응은 `../glossary.md`의 "6장" 절에 있습니다.

그림 도구가 저장하는 그림 이름도 영어로 바꿨습니다. 예제가 쓰는 파일 이름(`arm6_tf.npy`, `tf_tree.png`, `arm6_urdf_mujoco.png`, `trace.csv`, `trace.png`, `lab28_<반지름>.csv`, `/tmp/arm6.urdf`, `/tmp/mycobot_280.urdf`, `so101_render.png`, `mycobot_render.png`, `pts.npy`, `mycobot/*.stl`)은 원래 영어라 그대로입니다.

| 원본 | 영문판 | 만드는 파일 |
|---|---|---|
| `f1_rpy_단계`, `f2_관성_길이`, `f3_inertial_오류`, `f4_토크_각도`, `f5_버퍼_보간`, `f6_궤적_결과` | `f1_rpy_steps`, `f2_inertia_length`, `f3_inertial_mistakes`, `f4_torque_angle`, `f5_buffer_interpolation`, `f6_trajectory_result` | `revised/make_figures.py` |
| `f7_닿는_범위`, `f8_limit_넘음`, `f9_mycobot_0도`, `f10_역기구학_기하`, `f11_tf_좌표계` | `f7_reach`, `f8_over_limit`, `f9_mycobot_0deg`, `f10_ik_geometry`, `f11_tf_frames` | `revised/make_figures.py` |
| `f12_mujoco_단계`, `f13_관절_종류`, `f14_관성_두축`, `f15_관성_세축`, `f16_collision_먼저` | `f12_mujoco_steps`, `f13_joint_types`, `f14_inertia_two_axes`, `f15_inertia_three_axes`, `f16_collision_first` | `revised/make_figures2.py` |
| `f17_so101_이름표`, `f18_mycobot_이름표`, `f19_사양_개념`, `f20_버티는_토크`, `f21_타임라인` | `f17_so101_labels`, `f18_mycobot_labels`, `f19_spec_concepts`, `f20_holding_torque`, `f21_timeline` | `supplement28/make_figures_28.py` |
| `f9b_mycobot_0도_줄번호`, `f22_표준_수정_DH` | `f9b_mycobot_0deg_rows`, `f22_standard_modified_dh` | `supplement28/fig_dh.py` |
| `f23_dh_단계_1`~`_4` | `f23_dh_step_1`~`_4` | `supplement28/fig_dh_steps.py` |
| `f24_ik_단계_1`, `_2` | `f24_ik_step_1`, `_2` | `supplement28/fig_ik_steps.py` |

확장자는 모두 `.png`입니다. `make_figures_28.py`가 만드는 공식 사진 `SO101_Follower.jpg`, `SO101_Leader.jpg`는 이름이 같습니다.

## 차시별 파일

괄호 안은 이 PC에서 어떻게 확인했는지입니다. "실행"은 수업 판과 영문판을 모두 돌려 숫자를 비교한 것, "대역"은 ROS 대역 위에서 두 판을 돌려 비교한 것, "구문만"은 컴파일이나 문법 검사만 한 것, "컨테이너"는 2026-12-02에 WSL의 수업 컨테이너에서 영문판과 수업 판을 돌려 비교한 것입니다(맨 아래 절). 숫자 비교 결과는 아래 "확인한 방법과 결과"의 표에 있습니다.

**24차시: URDF의 뼈대와 rpy**

- `revised/b00_docker_run_windows.ps1`: Windows PowerShell에서 `out` 폴더를 만들고 `docker run`으로 예제를 돌리는 명령 모음. 수업에서 쓴 판입니다. (구문만, PowerShell 구문 분석기로 오류 0개)
- `b01_first_urdf.py`: 링크 둘과 관절 하나짜리 URDF 글을 읽어 3장 목록 한 줄과 비교. (실행, 컨테이너)
- `two_link_arm.urdf`: 2링크 팔(위팔 0.4m, 아래팔 0.3m)과 받침, 손끝 빈 링크. (데이터)
- `b02_check_urdf.sh`: `check_urdf two_link_arm.urdf`. (컨테이너)
- `b03_parse.py`: 뿌리, 사슬, 링크마다 요소와 질량, 관절마다 종류, 위치, 축, 범위. (실행, 컨테이너)
- `b04_urdf_mistakes.py`: 틀린 URDF 셋을 check_urdf와 urdf_parser_py에 넣어 비교. (대역, 컨테이너. urdf_parser_py 판정은 진짜이고 원고와 같습니다. 대역 출력의 check_urdf 줄은 대역이 지어낸 글이고, 컨테이너 출력에는 진짜 check_urdf의 글이 있습니다)
- `rotation_tools.py`: `Rx`, `Ry`, `Rz`, `clean`. (도우미, 이것을 쓰는 예제로 확인)
- `b05_rpy_check.py`: rpy (10, 20, 30)도를 URDF와 static_transform_publisher로 보내 후보 셋과 비교. (대역, 컨테이너)
- `lab24.py`: elbow의 axis를 지운 팔의 손끝, rpy (90, 0, 90)도의 축. (대역, 컨테이너. 손끝과 축 값이 강사가 적은 기대 출력과 같습니다)

**25차시: visual, collision, inertial과 예제 팔의 URDF**

- `b06_inertia.py`: 원기둥 공식과 URDF의 관성 비교. (실행, 컨테이너)
- `b07_mujoco_urdf_host.py`: MuJoCo로 URDF 읽기, `discardvisual`과 `fusestatic`, inertial을 빼면 0.785kg. (실행, lyrical-sys 컨테이너에서도 같음)
- `b08_inertia_matters_host.py`: inertial만 다른 팔 셋에 0.2Nm를 1초. (실행, lyrical-sys 컨테이너에서도 같음)
- `lab25_host.py`: 토크 0.4Nm, 아래팔 0.6kg. (실행, 강사의 기대 출력과 같음. lyrical-sys 컨테이너에서도 같음)
- `arm_tools.py`: 3장 기구학 도구. (도우미)
- `arm_urdf.py`: `EXAMPLE_ARM` 목록으로 URDF 글(86줄)을 만듦. (도우미, `b09`, `b11`, `b21`로 확인)
- `urdf_kinematics.py`: `origin_transform`, `joint_motion`, `urdf_forward_kinematics`. robot_state_publisher가 하는 일을 파이썬으로. (도우미)
- `b09_arm_urdf.py`: URDF 순기구학과 3장 순기구학 비교, 자세 100개에서 차이 0. (실행, 컨테이너)

**26차시: xacro와 robot_state_publisher**

- `example_arm.urdf.xacro`: 6자유도 예제 팔의 xacro 판(`rod_link`, `segment` 매크로, `tool_length` 인자). (데이터)
- `b10_xacro.sh`: 펼치기, 줄 수, joint3, check_urdf, `tool_length:=0.12`. (xacro 부분만 실행. Windows에는 check_urdf가 없어 그 부분이 비어 있습니다. 컨테이너에서는 전체)
- `b11_xacro_same.py`: xacro 판과 파이썬 판 비교(관성 차이 3.3e-09). (실행, 컨테이너)
- `b12_rsp.sh`: robot_state_publisher와 joint_state_publisher를 띄우고 노드, 토픽, `/joint_states`, `tf2_echo`. (컨테이너)
- `tf_tools.py`: `state_publisher`, `ArmClient`(`send_joints`, `lookup`), `connect`, `to_matrix`. (대역 위에서 이 파일을 그대로 불러 쓰므로 대역 실행으로 함께 확인. 컨테이너에서도 이 파일을 쓰는 예제가 모두 돎)
- `b13_tf_vs_fk.py`: tf2의 손끝과 3장 순기구학, 자세 20개, TF tree. (대역, 컨테이너)
- `arm_view.launch.py`: xacro, robot_state_publisher, joint_state_publisher, RViz를 한 번에 띄우는 launch 파일. (컨테이너, `b14`가 띄움)
- `b14_launch.sh`: `rviz:=false`로 launch하고 손끝 확인. (컨테이너)
- `lab26.py`: `tool_length` 0.12인 팔의 손끝, 두관절팔 (90, -90)도. (대역, 컨테이너. 강사의 기대 출력과 같음)

**27차시: tf2 들여다보기, RViz와 MuJoCo**

- `b15_names.py`: `lookup_transform`의 순서와 역변환, `PointStamped` 옮기기. (대역, 컨테이너)
- `b16_static_camera.py`: 손목에 정적 변환으로 단 카메라, 두 자세에서 컵의 바닥 좌표. (대역, 컨테이너)
- `b17_tf_time.py`: 노드 없는 버퍼, 보간과 외삽 오류. (대역, 컨테이너. 대역 출력의 마지막 두 줄은 대역이 tf2 문구를 흉내 낸 것이고, 컨테이너 출력은 진짜 tf2의 글입니다)
- `b18_tf_mistakes.py`: 뿌리 링크의 inertial 경고, `/joint_states`에서 관절이 빠졌을 때. (대역, 컨테이너. 대역 출력의 경고 문구, 예외 이름, 예외 문구는 원고를 흉내 낸 것이고, 컨테이너 출력은 진짜입니다)
- `b19_frames_save.py`: 좌표계 8개의 변환을 `arm6_tf.npy`로 저장. (대역, 컨테이너)
- `b20_tf_plot_host.py`: TF tree와 좌표축 그림 `tf_tree.png`. (실행. 입력 `arm6_tf.npy`는 대역으로 만든 것. 컨테이너의 `b19`가 저장한 입력으로도 출력과 그림이 바이트까지 같음)
- `revised/b20_tf_plot_host.py`: 수업에서 쓴 Windows 판. 영문판에서는 위 파일과 코드가 같습니다. (실행)
- `b21_mujoco_render_host.py`: MjSpec으로 바닥, 조명, site, 공을 붙여 두 자세를 그림. (실행, 그림은 바이트까지 같음. lyrical-sys 컨테이너에는 Pillow가 없어 멈춤)
- `lab27.py`: 1.75초의 손끝, 1.5초에 순서를 바꾼 조회. (대역, 컨테이너. 강사의 기대 출력과 같음)

**28차시: SO-101과 myCobot, 손끝 궤적 실습**

- `mycobot_urdf.py`: myCobot 280의 DH 표로 URDF를 만듦(`dh_row`, `dh_forward_kinematics`, `next_origin`, `URDF`). (도우미, `b24`로 확인)
- `b24_mycobot_dh.py`: DH와 URDF의 4×4 차이(자세 1000개에서 1.9e-11), 세 자세의 손끝. (실행, 컨테이너)
- `b25_mycobot_check.sh`: 만든 URDF를 `/tmp/mycobot_280.urdf`로 쓰고 check_urdf. (컨테이너)
- `three_joint_arm.urdf.xacro`: 3관절 팔(pan, lift, elbow), 인자 `upper`, `fore`. (데이터)
- `revised/three_joint_arm.urdf.xacro`: 2행 주석의 절 번호만 6.11로 고친 사본. (데이터)
- `b22_trace.py`: 원 위 73점의 역기구학, 발행, tf 기록, `trace.csv`. (대역, 컨테이너)
- `b23_trace_plot_host.py`: 팔과 손끝 궤적, 위에서 본 손끝, 관절 각도 그림 `trace.png`. (실행. 입력 `trace.csv`는 대역으로 만든 것. 컨테이너의 `b22`가 기록한 입력으로도 출력과 그림이 바이트까지 같음)
- `revised/b23_trace_plot_host.py`: 수업에서 쓴 Windows 판. 영문판에서는 위 파일과 코드가 같습니다. (실행)
- `lab28.py`: 원의 반지름과 xacro 인자를 바꿔 기록, 벗어난 점과 관절 최대각. (대역, 컨테이너. 세 경우)

**28차시 보강 폴더 (`supplement28/`)**

보강 교안이 `06-urdf/개정/28보강/`이라고 적은 강사의 계산·그림 도구입니다. 수업에서 돌린 예제가 아니고 보강 교안의 숫자와 그림을 만든 파일입니다.

- `so101_torque.py`: SO-101 0도 자세에서 어깨, 팔꿈치, 손목이 버티는 토크, 손끝에 더 들 수 있는 무게, 서보 숫자 계산. (실행)
- `so101_calc.py`: SO-101 MJCF 두 판(old calib, new calib)의 몸체 질량, 관절 위치와 범위, site 위치. (실행)
- `mycobot_mesh_convert.py`: myCobot 280 M5의 DAE 메시를 STL로 바꾸고 URDF의 메시 경로를 고침. (실행, trimesh 필요)
- `render_28.py`: 두 로봇을 MuJoCo로 그리고 관절 축의 화면 좌표를 `pts.npy`로 저장. (실행, 렌더는 바이트까지 같음)
- `make_figures_28.py`: F17~F21(두 로봇 이름표, 사양 개념, 버티는 토크, 타임라인)과 SO-101 공식 사진 두 장. (실행)
- `fig_dh.py`: F9b(0도 자세와 줄 번호), F22(표준 DH와 수정 DH의 원점 사슬). (실행)
- `fig_dh_steps.py`: F23(DH 표를 한 단계씩, 3칸짜리 4장). (실행)
- `fig_ik_steps.py`: F24(3관절 팔 역기구학 6단계, 3칸짜리 2장). (실행)
- `pts.npy`: `render_28.py`가 저장한 화면 좌표 사전(pickle). `make_figures_28.py`가 읽습니다. (원본 그대로)

**그 밖: `revised/`의 그림 도구**

- `revised/make_figures.py`: 개정 교안의 그림 F1~F11과 F9, F10 확인 숫자. (실행, 아래 배치로)
- `revised/make_figures2.py`: 개정 교안의 그림 F12~F16, MuJoCo 결과 축, 첫 접촉 각도 12.1도와 12.9도(슬라이드 30과 같음). (실행)

## 개정 판과 원래 판: 수업에서 쓴 것

| 개정 파일 | 원래 파일과 다른 점 | 수업에서 쓴 것 |
|---|---|---|
| `개정/b00_docker_run_windows.ps1` | 원래 판이 없습니다. 원고의 실행 명령은 맥과 리눅스의 bash 기준이고, 이 파일은 Windows PowerShell 명령입니다 | 이 파일. 슬라이드 3, 23, 45, 64, 82와 보강 40의 명령이 이 파일과 같습니다(노트 0절) |
| `개정/b20_tf_plot_host.py`, `개정/b23_trace_plot_host.py` | 글꼴 줄만 다릅니다. 원래 판은 `AppleGothic`을 고정해 Windows에서 한글이 빈 네모가 되고, 개정 판은 운영 체제를 보고 글꼴을 고릅니다 | 개정 판(`b00` 16행의 `..\개정\b20_tf_plot_host.py`, 보강 40). 영문판은 그림에 한글이 없어 글꼴 줄을 뺐으므로 두 판의 코드가 같아졌고, 그림도 바이트까지 같습니다 |
| `개정/세관절팔.urdf.xacro` | 2행 주석의 절 번호만 6.10에서 6.11로 바뀌었습니다 | 원래 판. `b22`, `lab28`은 `tf도구.py`가 있는 폴더(`06-urdf/`)의 파일을 읽습니다. 내용이 같아 결과도 같습니다 |
| `개정/그림_만들기.py`, `개정/그림_만들기2.py` | 원래 판이 없습니다. 개정 교안의 그림을 만든 강사의 도구입니다 | 수업에서 돌린 예제가 아닙니다. 저장소에 커밋된 결과는 `개정/fig/f16_collision_먼저.png` 하나입니다 |

## 실행 방법

**이 PC(Windows)에서 바로 도는 것.** 폴더 안에서 실행합니다. 필요한 패키지는 mujoco, numpy, scipy, matplotlib, pillow, urdf-parser-py, xacro입니다.

```
cd 06-urdf
python b01_first_urdf.py
python b09_arm_urdf.py
python b21_mujoco_render_host.py
```

- `b11`과 `b10`의 xacro 부분은 `xacro` 명령이 PATH에 있어야 합니다. PyPI의 `xacro` 패키지를 깔면 생깁니다. Git Bash에서는 venv의 `Scripts` 폴더를 `/c/...` 꼴로 PATH에 넣어야 찾습니다.
- `b20`, `b23`과 `revised/`의 같은 이름 파일은 `arm6_tf.npy`, `trace.csv`가 있는 폴더에서 실행합니다. 이 두 파일은 컨테이너에서 `b19`, `b22`가 만듭니다.

**수업 환경(Windows, Docker Desktop, 책 이미지 `python-book-ros:lyrical`).** `revised/b00_docker_run_windows.ps1`의 명령을 이 폴더(`06-urdf`)에서 실행합니다. 이 폴더가 컨테이너의 `/src`가 되고 결과는 `out/`에 남습니다. 셸 스크립트와 파이썬 파일이 `two_link_arm.urdf`, `example_arm.urdf.xacro`, `three_joint_arm.urdf.xacro`, `arm_view.launch.py`, `mycobot_urdf` 같은 영문 이름을 부르도록 함께 바꿨으므로 이 폴더를 통째로 연결해야 합니다. 그림 명령은 `cd out ; uv run --project <examples\vol3 경로> python ..\revised\b20_tf_plot_host.py`입니다.

**`revised/make_figures.py`.** 원본처럼 예제 파일이 스크립트 위 폴더의 `src/`에 있다고 가정합니다(`SOURCE = HERE.parent / "src"`). `mycobot_urdf`, `urdf_kinematics`, `arm_tools`도 불러오므로 그 폴더가 모듈 경로에 있어야 합니다. 수업 저장소 배치(`06-urdf/개정/`)에서는 원본도 그대로 돌지 않습니다. 이 폴더에서는 Git Bash로 다음처럼 돌립니다. 그림은 `work/revised/fig/`에 생깁니다.

```
cd 06-urdf
mkdir -p work/src work/revised
cp *.py *.urdf *.xacro work/src/
cp revised/make_figures.py work/revised/
cd work/revised
PYTHONPATH=../src python make_figures.py
```

**`revised/make_figures2.py`.** 이 폴더 배치 그대로 돕니다. F16은 `../two_link_arm.urdf`와 `../src/two_link_arm.urdf` 가운데 있는 쪽을 읽습니다. `python revised/make_figures2.py`로 실행하면 그림은 `revised/fig/`에 생깁니다.

**`supplement28/`.** `fig_dh.py`, `fig_dh_steps.py`, `fig_ik_steps.py`는 입력 없이 돌고 그림을 `supplement28/fig/`에 씁니다. 나머지 다섯 파일은 강사의 리눅스·맥 경로 `/tmp/soarm`(TheRobotStudio/SO-ARM100 저장소)과 `/tmp/myros2`(elephantrobotics/mycobot_ros2 저장소)를 그대로 씁니다. Windows에서 `/tmp/...`는 현재 드라이브의 `C:\tmp\...`가 됩니다. 두 저장소를 그 자리에 받거나 경로 줄을 바꿔 돌립니다. 순서는 이렇습니다.

1. 현재 폴더에 `mycobot/` 폴더를 만들고 `python mycobot_mesh_convert.py` (trimesh와 pycollada 필요)
2. `python so101_torque.py`, `python so101_calc.py`
3. `python render_28.py`: 현재 폴더에 `so101_render.png`, `mycobot_render.png`, `pts.npy`를 쓰고, SO-101 폴더 안에 `scene_white.xml`을 새로 씁니다. `supplement28/`에서 실행하면 들어 있는 `pts.npy`를 덮어씁니다(다시 계산한 값과 1.1e-13 화소 안에서 같습니다).
4. `python make_figures_28.py`: 현재 폴더의 렌더 그림 두 장과 스크립트 옆의 `pts.npy`를 읽어 F17~F21을 그리고, SO-101 저장소의 `media/*.webp`로 공식 사진 두 장을 만듭니다.

## 이름과 경로에서 바꾼 것

- PEP 8을 따릅니다. 모듈, 함수, 변수는 `lower_snake_case`, 고정값은 대문자 상수(`HERE`, `RADIUS`, `LINEAR_DENSITY`, `SHOULDER_HEIGHT`, `DH_TABLE`, `LIMITS_DEG`, `XACRO_FILE`, `TWO_LINKS`, `MISTAKES`, 그림 도구의 색 이름), 클래스는 `ArmClient`입니다. 3장 영문판처럼 `T`, `R`, `URDF`, `Rz`, `Tz` 같은 관례 이름은 그대로 두고 ruff의 N 규칙에 걸리는 줄에만 `# noqa: N8..`을 붙였습니다.
- `from urdf_parser_py.urdf import URDF as URDF읽기`는 `import urdf_parser_py.urdf as urdf_parser`로 바꾸고 `urdf_parser.URDF.from_xml_string(...)`처럼 씁니다(`b09`, `b11`, `b24`). 별명 없이 `arm_urdf.URDF`, `mycobot_urdf.URDF`와 이름이 겹치지 않습니다.
- `tf도구.py`의 메서드 `변환`은 `lookup`으로 옮겼습니다. 3장 `arm_tools.transform`(행렬을 만드는 함수)과 구별하기 위해서입니다. `팔연결`의 속성 `발행기`, `버퍼`, `듣개`는 `publisher`, `buffer`, `listener`입니다(노트 0절의 대응표와 같음).
- `b11`의 반복 변수 `l`은 `link`로 바꿨습니다(ruff E741, 숫자 1과 헷갈리는 이름). `mycobot_urdf.py`의 그리스 문자 이름 `θ`, `α`, `cθ`, `sθ`, `cα`, `sα`는 `theta`, `alpha`, `ct`, `st`, `ca`, `sa`입니다.
- 그림 도구의 짧은 ASCII 이름(`m`, `d`, `jid`, `tau`, `rt`, `W`, `H`, `P`, `S`, `u`)과 한 줄에 여러 문장을 쓰는 모양(`;`, `import a, b`)은 강사의 원본 그대로 두었습니다. 줄마다 원본과 비교할 수 있게 하려는 것입니다.
- import 줄은 영어 이름의 알파벳 순서로 다시 정렬한 곳이 있습니다(isort 규칙).
- 출력 문구: `N·m`은 `Nm`, `kg·cm`은 `kg.cm`, `도`와 `°`는 `deg`, `→`는 `->`로 썼습니다. 영어 문구가 길어진 곳은 줄을 맞추려고 출력 칸 폭만 넓혔습니다(`b05`의 `24s` → `35s`, `b08`의 `14s` → `30s`, `b24`의 `8s` → `16s`, 그리고 `b13`, `b18`, `lab24`의 줄 맞춤 빈칸).
- 그림 속 글자는 `°`, `²`, `·`, `→`, `−`, `√`, `×`, 그리스 문자를 그대로 썼습니다. matplotlib 기본 글꼴(DejaVu Sans)에 있는 글자입니다. 원 숫자 ①~⑥은 이 글꼴에 없어 `(1)`~`(6)`으로 썼습니다.
- 한글 글꼴 줄은 모두 뺐습니다. `b20`, `b23`의 `AppleGothic` 줄, `revised/b20`, `revised/b23`과 그림 도구 6개(`make_figures`, `make_figures2`, `make_figures_28`, `fig_dh`, `fig_dh_steps`, `fig_ik_steps`)의 운영 체제별 글꼴 선택 줄(`import platform`, `font.family`)입니다. 영문판 그림에는 한글이 없습니다. `axes.unicode_minus = False`는 눈금 모양을 같게 하려고 남겼습니다. `make_figures_28.py` 독스트링의 "색과 글꼴은 같다"는 "색은 같고 글꼴 줄은 뺐다"로 고쳤습니다.
- 영어 글이 길어 칸 밖으로 나가거나 겹친 그림 글자는 줄을 나누거나 짧게 바꿨습니다. 위치는 바꾸지 않았고, 글자 크기는 F13의 "parent" 하나만 19에서 15로 줄였습니다. 바꾼 곳: F2 범례와 설명, F6 제목, F9 "d6 = 45.6 ahead", F10 어깨 축 이름, F13 제목 네 개, F14 제목과 "(×67)", F16 제목 둘과 설명, F9b의 (4) 설명, F19의 (a), (c) 글, F20의 합계 글과 위쪽 설명, F22, F23의 아래 설명, F24의 [2], [3], [6] 글.
- `fig_dh_steps.py`의 단계 종류 값 `"θ"`, `"α"`는 `"theta"`, `"alpha"`로, `fig_dh.py`의 방식 값 `"표준"`, `"수정"`은 `"standard"`, `"modified"`로 바꿨습니다. 찍히는 글이 영어가 되고 숫자는 같습니다. tf2에 넘기는 authority 값 `"실험"`, `"실습"`은 `"experiment"`, `"lab"`입니다(`b17`, `lab27`, 출력에는 나오지 않음).
- `fig_dh_steps.py`의 독스트링은 출력이 `_1`, `_2` 두 장이라고 적었지만 코드는 `_1`~`_4` 네 장을 만듭니다. 원본도 같아서 그대로 옮겼습니다.
- `b07`, `b08`의 `read_text()`(인코딩을 적지 않음)는 그대로 두었습니다. 영문판 `two_link_arm.urdf`는 ASCII만 있어서 노트 0절에 적은 cp949 오류가 생기지 않습니다.
- 줄 번호: 영문판은 맨 위에 원본 표시 줄이 하나 더 있고 그 아래는 원본과 줄마다 맞습니다. 예외는 글꼴 줄을 뺀 파일(`b20`, `b23`, `revised/`의 파이썬 네 파일, `supplement28/`의 그림 도구 네 개), 3장 영문판을 그대로 쓴 `arm_tools.py`(독스트링 2줄), 원본 표시를 2행에 넣은 URDF와 xacro 파일(줄 수가 원본과 같음)입니다.

## ROS 대역(stand-in)으로 확인한 것

이 폴더를 만들 때(2026-11-26)는 이 PC의 Windows 쪽에서 Docker도 ROS 2도 찾지 못했습니다. 그래서 rclpy, tf2_ros, robot_state_publisher, check_urdf를 쓰는 파일을 그대로는 돌릴 수 없었습니다. 이름을 바꾸다 생기는 실수(빠뜨린 이름, 잘못 고친 메서드 이름)를 컴파일 검사만으로는 잡을 수 없어서, 스크래치 폴더에 작은 ROS 대역을 만들어 수업 판과 영문판을 같은 조건에서 돌렸습니다.

- 대역의 구성: `rclpy`(Node, Time, Duration), `sensor_msgs.msg.JointState`, `geometry_msgs.msg`의 `TransformStamped`와 `PointStamped`, `tf2_ros`(Buffer, TransformListener, 예외 클래스)를 흉내 낸 작은 모듈입니다. `ros2 run robot_state_publisher`는 URDF 순기구학으로 바꿔 받은 관절 각도마다 변환을 버퍼에 넣고, `static_transform_publisher`는 정적 변환 하나를 넣습니다. 버퍼는 시각 사이를 이동은 선형, 회전은 slerp로 보간하고, 범위를 벗어나면 외삽 오류를 냅니다.
- `tf_tools.py`와 `tf도구.py`는 고치지 않고 그대로 불러 썼습니다. 그래서 `tf_tools.py`도 함께 확인되었습니다.
- 이것은 ROS가 아닙니다. check_urdf의 출력(`b04`, `lab24`, 글에 "(stand-in)"이 붙어 있음), robot_state_publisher의 경고 문구(`b18` 첫 줄), tf2의 예외 이름과 오류 문구(`b17` 마지막 두 줄, `b18` 마지막 두 줄)는 대역이 만든 글입니다. `b17`, `b18`의 그 문구는 원고 출력과 같게 맞춰 두었을 뿐입니다.
- 숫자는 원고와 강사의 기대 출력과 같았습니다(`lab24`, `lab26`, `lab27`, `b13`의 손끝과 link3, `b15`, `b16`, `lab28`). 반올림 오차 자리는 다를 수 있습니다. 원고의 tf2 값은 `b22`가 1.7e-16과 2.2e-16인데 대역은 1.1e-16과 8.3e-17입니다. `b13`의 4.4e-16은 우연히 같았습니다.
- `outputs/ros_standin/`의 출력은 "영문판 코드가 이름을 바꾼 뒤에도 같은 계산을 한다"는 확인 자료입니다. ROS 실행 결과로 쓰면 안 됩니다. 진짜 ROS 위의 출력은 맨 아래 절의 컨테이너 실행에 있습니다. 원고와 슬라이드의 실제 출력은 `../../ch6/notes.md`의 각 차시 "예제 출력"에 출처와 함께 있습니다. `outputs/tf_tree.png`, `outputs/trace.png`도 대역이 만든 `arm6_tf.npy`, `trace.csv`로 그린 그림입니다. 순기구학 값이라 tf2 값과는 1e-16 자리만 다르고 그림으로는 구별되지 않습니다.
- 대역과 비교 도구는 스크래치에만 있습니다(`../../ch6/STATE.md`에 위치를 적었습니다).

## 확인한 방법과 결과

1. 원본은 `git archive`로 꺼낸 커밋 판 `src/06-urdf/`(파일 48개)와 보강 폴더의 작업 파일입니다. 원본과 영문판을 서로 다른 스크래치 폴더에 복사해 각자의 폴더에서 돌렸습니다.
2. 파이썬은 노트 단계가 만든 스크래치 venv입니다: Python 3.14.10, MuJoCo 4.0.1, NumPy 2.5.5, SciPy 1.18.1, matplotlib 3.11.2, Pillow 13.0.0, urdf-parser-py 0.0.4, xacro 2.1.1(둘 다 PyPI 판, 컨테이너의 ROS 판과 다른 패키지). 메시 변환만 따로 만든 venv(trimesh 5.2.2, pycollada 0.9.3)로 돌렸습니다. 로봇 과정 저장소의 `.venv`는 리눅스용이라 쓰지 못했습니다.
3. `PYTHONIOENCODING=utf-8`, `MPLBACKEND=Agg`로 실행하고, 화면 출력에서 숫자와 `True`, `False`, `None`을 순서대로 뽑아 비교했습니다. 저장 파일은 바이트로, 그림은 크기와 다른 화소의 비율로 비교했습니다.
4. 보강 폴더의 입력은 2026-11-26에 필요한 파일만 스크래치에 받았습니다. SO-ARM100 커밋 `141aea7`(2026-11-20)의 `Simulation/SO101/`(scene.xml, MJCF 두 개, joints_properties.xml, STL 13개)와 `media/` 사진 두 장, mycobot_ros2 커밋 `25bec49`(humble 가지)의 `mycobot_description/urdf/mycobot_280_m5/`(DAE 8개와 URDF)입니다. 받은 폴더와 파일은 모두 마지막으로 바뀐 날이 강사가 그림을 만든 2026-11-22보다 앞입니다(SO-101 시뮬레이션 폴더 2026-09-23, 사진 2025-11-27, myCobot 폴더 2026-01-21). 원본과 영문판의 `/tmp/soarm`, `/tmp/myros2` 경로만 받은 위치로 똑같이 바꿔 돌렸습니다.
5. 다시 만든 그림을 강사의 `fig/` 그림과 견주었습니다. 수업 판을 이 PC에서 돌린 그림은 강사의 그림과 글꼴 자리만 다릅니다(강사는 다른 한글 글꼴이고, 이 PC의 Malgun Gothic에는 `−`와 `⊗` 글자가 없어 빈 네모가 됩니다). 렌더 그림은 강사의 F17, F18 속 그림과 같고, 공식 사진 두 장은 화소까지 같았습니다. 다시 계산한 `pts.npy`는 들어 있는 파일과 키가 같고 좌표 차이가 1.1e-13 화소 이하입니다.
6. 파이썬 44개 모두 `python -m py_compile` 통과(스크래치 사본에서), 셸 스크립트 5개 모두 `bash -n` 통과, PowerShell 파일은 PowerShell 구문 분석기로 오류 0개, URDF와 xacro 4개는 XML로 읽힘을 확인했습니다.
7. ruff 0.16.6으로 로봇 저장소의 규칙(`E, F, I, B, UP, N, RUF, SIM, PERF`)을 적용했습니다. 본 폴더의 N(이름)과 I(import 정렬) 지적은 0개입니다. 남은 것은 원본 모양에서 나온 것이라 고치지 않았습니다.
   - 본 폴더: E501(한 줄 88자 초과) 240개(원본 133개, 영어 문구가 더 김), B905 10개, F541 2개(`b04`), F401 1개(`b18`의 numpy), B007 1개(`b20`), RUF005 1개(`arm_urdf`). E501 말고는 원본과 같은 수입니다.
   - `revised/`: E501 189개, E702(한 줄에 여러 문장) 61개, B905 11개, RUF005 8개, RUF001 2개, B007 2개, I001 1개(`make_figures.py` 중간의 import, 원본과 같은 자리).
   - `supplement28/`: E501 156개, E702 110개, RUF001 27개(그림 글자의 `−`, `×`), E701 13개, SIM115 8개, I001 8개, E401 5개, B905 4개, F401 3개, B007 1개. E702, E701, SIM115, I001, E401, F401, B905, B007은 원본과 같은 수입니다.

| 파일 | 확인 | 숫자 일치 | 출력 |
|---|---|---|---|
| `b01_first_urdf.py` | 실행 | 예 (16개) | `outputs/b01_first_urdf.txt` |
| `b03_parse.py` | 실행 | 예 (21개) | `outputs/b03_parse.txt` |
| `b04_urdf_mistakes.py` | 대역 | 예 (1개) | `outputs/ros_standin/b04_urdf_mistakes.txt` |
| `b05_rpy_check.py` | 대역 | 예 (참/거짓 6개) | `outputs/ros_standin/b05_rpy_check.txt` |
| `lab24.py` | 대역 | 예 (14개, 참/거짓 3개) | `outputs/ros_standin/lab24.txt` |
| `b06_inertia.py` | 실행 | 예 (16개) | `outputs/b06_inertia.txt` |
| `b07_mujoco_urdf_host.py` | 실행 | 예 (11개) | `outputs/b07_mujoco_urdf_host.txt` |
| `b08_inertia_matters_host.py` | 실행 | 예 (9개) | `outputs/b08_inertia_matters_host.txt` |
| `lab25_host.py` | 실행 | 예 (10개) | `outputs/lab25_host.txt` |
| `b09_arm_urdf.py` | 실행 | 예 (33개) | `outputs/b09_arm_urdf.txt` |
| `b10_xacro.sh` (xacro 부분) | 실행 | 예 (26개) | `outputs/b10_xacro.txt` (check_urdf 부분은 비어 있음) |
| `b11_xacro_same.py` | 실행 | 예 (33개, 참/거짓 4개) | `outputs/b11_xacro_same.txt` |
| `b13_tf_vs_fk.py` | 대역 | 예 (23개) | `outputs/ros_standin/b13_tf_vs_fk.txt` |
| `lab26.py` | 대역 | 예 (21개) | `outputs/ros_standin/lab26.txt` |
| `b15_names.py` | 대역 | 예 (10개, 참/거짓 1개) | `outputs/ros_standin/b15_names.txt` |
| `b16_static_camera.py` | 대역 | 예 (26개) | `outputs/ros_standin/b16_static_camera.txt` |
| `b17_tf_time.py` | 대역 | 예 (19개) | `outputs/ros_standin/b17_tf_time.txt` |
| `b18_tf_mistakes.py` | 대역 | 예 (2개, 참/거짓 1개) | `outputs/ros_standin/b18_tf_mistakes.txt` |
| `b19_frames_save.py` | 대역 | 예 (10개), `arm6_tf.npy` 바이트까지 같음 | `outputs/ros_standin/b19_frames_save.txt` |
| `b20_tf_plot_host.py` | 실행 | 숫자 없음 | `outputs/b20_tf_plot_host.txt`, `outputs/tf_tree.png` (원본 그림과 1.26% 다름, 글자 자리) |
| `revised/b20_tf_plot_host.py` | 실행 | 숫자 없음 | `outputs/revised/b20_tf_plot_host.txt` (그림은 위와 바이트까지 같음. 개정 원본 그림과 6.37% 다름, Malgun Gothic 글자 폭 때문) |
| `b21_mujoco_render_host.py` | 실행 | 예 (19개) | `outputs/b21_mujoco_render_host.txt`, `outputs/arm6_urdf_mujoco.png` (바이트까지 같음) |
| `lab27.py` | 대역 | 예 (8개) | `outputs/ros_standin/lab27.txt` |
| `b24_mycobot_dh.py` | 실행 | 예 (43개) | `outputs/b24_mycobot_dh.txt` |
| `b22_trace.py` | 대역 | 예 (7개), `trace.csv` 바이트까지 같음 | `outputs/ros_standin/b22_trace.txt` |
| `b23_trace_plot_host.py` | 실행 | 숫자 없음 | `outputs/b23_trace_plot_host.txt`, `outputs/trace.png` (원본 그림과 4.73% 다름, 글자 자리) |
| `revised/b23_trace_plot_host.py` | 실행 | 숫자 없음 | `outputs/revised/b23_trace_plot_host.txt` (그림은 위와 바이트까지 같음. 개정 원본 그림과 7.96% 다름) |
| `lab28.py` (세 경우) | 대역 | 예 (16개씩), CSV 바이트까지 같음 | `outputs/ros_standin/lab28_0.08_upper0.25_fore0.15.txt`, `lab28_0.15.txt`, `lab28_0.18.txt` |
| `revised/make_figures.py` | 실행 | 예 (39개) | `outputs/revised/make_figures.txt`, `outputs/revised/fig/f1`~`f11` |
| `revised/make_figures2.py` | 실행 | 예 (15개) | `outputs/revised/make_figures2.txt`, `outputs/revised/fig/f12`~`f16` |
| `supplement28/mycobot_mesh_convert.py` | 실행 | 예 (63개) | `outputs/supplement28/mycobot_mesh_convert.txt` |
| `supplement28/so101_torque.py` | 실행 | 예 (104개) | `outputs/supplement28/so101_torque.txt` |
| `supplement28/so101_calc.py` | 실행 | 예 (136개) | `outputs/supplement28/so101_calc.txt` |
| `supplement28/render_28.py` | 실행 | 예 (103개) | `outputs/supplement28/render_28.txt`, `so101_render.png`, `mycobot_render.png` (둘 다 바이트까지 같음) |
| `supplement28/make_figures_28.py` | 실행 | 예 (12개) | `outputs/supplement28/make_figures_28.txt`, `fig/f17`~`f21` |
| `supplement28/fig_dh.py` | 실행 | 예 (42개) | `outputs/supplement28/fig_dh.txt`, `fig/f9b`, `fig/f22` |
| `supplement28/fig_dh_steps.py` | 실행 | 예 (13개) | `outputs/supplement28/fig_dh_steps.txt`, `fig/f23_dh_step_1`~`_4` |
| `supplement28/fig_ik_steps.py` | 실행 | 예 (9개) | `outputs/supplement28/fig_ik_steps.txt`, `fig/f24_ik_step_1`, `_2` |

- 영문판 그림은 원본 그림과 크기가 다를 수 있습니다. 그림 도구 대부분이 `bbox_inches="tight"`로 저장해서 글자 길이에 따라 그림 테두리가 바뀌기 때문입니다.
- 영문판 실행에서 나온 경고는 둘뿐입니다. `b10`의 "check_urdf: command not found"와 trimesh의 `Scene.dump(concatenate=True)` 사용 중단 예고(DeprecationWarning)입니다. 둘 다 원본에서도 같습니다. 원본 실행에서는 그 밖에 글꼴 경고(AppleGothic 없음, Malgun Gothic에 없는 글자)가 났습니다.
- `make_figures_28.txt`에는 공식 사진 두 장을 저장했다는 줄이 있습니다. 사진은 스크래치에서만 만들었고 이 저장소에는 두지 않았습니다.

## 컨테이너에서 돌린 것 (2026-12-02)

2026-11-26에는 이 PC의 Windows 쪽에서 Docker와 ROS 2를 찾지 못해 ROS가 필요한 파일을 위의 대역으로만 돌렸습니다. 둘은 WSL(Ubuntu 26.04.1, Docker 29.10.1) 안에 있고, 2026-12-02(fix:ch56 단계)에 모두 돌렸습니다.

- 방법: 이 폴더(`outputs/`와 이 README 제외)를 스크래치에 복사하고, 수업의 `revised/b00_docker_run_windows.ps1`과 같은 꼴로 예제마다 새 컨테이너를 띄웠습니다. `docker run --rm --network none -v <사본>:/src:ro -v <결과 폴더>:/out -w /out python-book-ros:lyrical <명령>`이고, 명령은 `python3 /src/<파일>.py`나 `bash /src/<파일>.sh`입니다. 한 컨테이너에서 예제를 잇달아 돌리면 앞 예제가 남긴 노드가 뒤 예제의 출력을 바꿉니다(2026-12-01에 `b14` 다음의 `b16`이 다른 컵 좌표를 냈음). 그래서 하나씩 돌렸습니다.
- 수업 판(커밋 `cf9b115`, 이 파일들은 지금 HEAD와 같음)도 같은 방법으로 돌렸습니다. 24개 파일(lab28은 세 경우, 모두 26번) 모두 종료 코드 0이고, 두 판이 찍은 숫자가 같습니다. 저장한 파일(`arm6_tf.npy`, `trace.csv`, lab28의 CSV 셋)도 두 판이 바이트까지 같습니다.
- 출력: `outputs/<파일>.txt`(lab28은 `outputs/lab28_<경우>.txt`)입니다. Windows 출력이 이미 있는 파일(`b01`, `b03`, `b06`, `b09`, `b10`, `b11`, `b24`)은 `outputs/<파일>.container.txt`이고, `b10`을 빼면 Windows 출력과 글자까지 같습니다. `b10`의 Windows 출력에는 check_urdf 부분이 비어 있었고 컨테이너 출력에는 있습니다. 명령, 이미지, 종료 코드, 걸린 시간은 `outputs/container_runs.json`에 있습니다. `python-book-ros:lyrical`에서 돌린 26번에는 표준 오류가 없었습니다(`lyrical-sys`에서 멈춘 `b21`은 아래 호스트 예제 줄에 있습니다).
- 원고와 비교: 수업 판의 출력 줄을 원고(`../../../guide/web/vol3/06-urdf.md`)의 출력 블록과 맞춰 보았습니다. 원고 블록이 있는 18개 예제는 모든 줄이 같고, `b13`의 한 숫자만 다릅니다(자세 20개의 최대 차이, 원고 4.4e-16, 실행 5.6e-16). 반올림 오차 자리의 숫자라 결론은 같습니다. `b22`는 원고와 같은 1.7e-16과 2.2e-16을 찍었습니다(대역은 1.1e-16과 8.3e-17). `b24`는 교안의 출력과 같습니다. `lab24`, `lab26`, `lab27`, `lab28`(세 경우)은 강사가 파일 머리에 적은 기대 출력과 같습니다. `b25`의 출력은 원고와 교안에 없던 것입니다(check_urdf 통과, `base_link`에서 `flange`까지 링크 여덟 개).
- 대역과 비교: `b05`, `b15`~`b19`, `lab26`, `lab27`은 대역 출력과 글자까지 같고, `lab24`는 숫자가 같습니다. `b04`, `lab24`의 check_urdf 줄과 `b17`, `b18`의 경고와 예외 문구는 이제 진짜 ROS가 찍은 글입니다. `b13`, `b22`, `lab28`은 1e-16 자리의 숫자만 대역과 다릅니다. `tf_tools.ArmClient`의 속성 이름(`publisher`, `buffer`, `listener`)이 rclpy `Node`와 부딪히는 일은 없었습니다(이 파일을 쓰는 예제가 모두 돎).
- 호스트 예제: `b07`, `b08`, `lab25_host.py`를 `python-book-ros:lyrical-sys`(MuJoCo 3.17.0)에서도 돌렸고 Windows(MuJoCo 4.0.1)와 글자까지 같습니다(`outputs/<파일>.container.txt`). `b21`은 그 이미지에 Pillow가 없어 첫 import에서 멈춥니다(`outputs/b21_mujoco_render_host.container.txt`). 컨테이너의 `b19`가 저장한 `arm6_tf.npy`와 `b22`가 기록한 `trace.csv`로 `b20`, `b23`을 Windows에서 다시 돌리니(수업 저장소의 `uv.lock`으로 만든 스크래치 환경) 출력 글과 `tf_tree.png`, `trace.png`가 대역 입력으로 만든 것과 바이트까지 같습니다.
- 페이지(`../../ch6/page/`)는 코드 블록 아래에 이 출력과, 원고나 강사의 기대 출력과 같은지 적은 한 줄을 보입니다. 대역 출력은 `outputs/ros_standin/`에 그대로 두었고 페이지에는 더 싣지 않습니다.

## 돌리지 않은 것

- `revised/b00_docker_run_windows.ps1`: Windows PowerShell에서 `docker run`을 부르는 명령 모음입니다. 같은 꼴의 명령을 WSL에서 썼습니다.
- `arm_view.launch.py`는 `b14`가 `rviz:=false`로 띄웁니다. RViz 화면은 창을 띄우지 않아 보지 못했습니다.
- `revised/make_figures.py`, `revised/make_figures2.py`와 `supplement28/`의 도구는 수업 예제가 아니고 Windows에서 돌렸습니다(위 표).
