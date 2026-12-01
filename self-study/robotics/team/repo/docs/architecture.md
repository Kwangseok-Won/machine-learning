# D06 시스템 구조 · D08 안전 개념: 책상 정리 로봇팔

D06·D08 · 작성 ____(시뮬레이션) · 검토 ____(개발)·____(QA) · 상태 초안 · v0.1 · 관련 R-01~R-07

**초안입니다.** 2026-11-30에 Claude가 썼고, 2026-12-01에 학습자의 두 결정에 맞춰 고쳤습니다. 두 결정은 ROS 2를 쓴다는 것과 플랫폼이 MuJoCo Menagerie의 SO-101이라는 것입니다. 양식은 4일차 교안 8쪽의 예시문(로봇 A)을 따랐습니다. 로봇 B와 C의 예시문은 4일차 교안 9쪽과 4일차 교안 10쪽에 있습니다. 5일차 교안 8쪽은 안전 개념을 8일차에, 인터페이스 표를 9일차에 설계 결과로 고친다고 합니다.

**ROS 2 부분은 실행하지 않았습니다.** 이 문서의 노드, 토픽, 서비스, 액션, launch, 컨테이너 명령은 한 줄도 돌려 보지 못한 설계입니다. 이 초안을 쓴 PC에는 Docker와 ROS 2가 없습니다. 실행한 것은 파이썬 쪽뿐입니다. 판정 함수의 테스트, 장면 확인, 팔의 측정, 집기 시험입니다([platform.md](platform.md)).

**교안의 예시와 다른 점.** 5일차 교안 22쪽의 예시 환경은 시뮬레이터 줄에 "ROS 는 쓰지 않는다"고 적습니다. 학습자는 2026-12-01에 ROS 2를 쓰기로 정했습니다. 교안의 예시와 다른 선택이므로 강사의 동의를 받아야 합니다.

모듈 흐름: 센서 → 인식 → 상태 기계 → 이동·집게 → (mj_step) → 센서 … / 판정, 로그

## 구조 한눈에

구조는 두 겹입니다.

- **코어(core).** 계산을 하는 보통 파이썬입니다. ROS 2를 부르지 않습니다. 그래서 이 PC에서 `uv run pytest`로 시험할 수 있습니다.
- **노드(node).** 코어를 감싸는 얇은 ROS 2 프로그램입니다. 메시지를 받아 코어를 부르고 결과를 메시지로 보냅니다. 수업의 컨테이너에서만 돕니다.

수업 코드도 같은 모양입니다. 5장 23차시의 점 로봇은 계산을 `점로봇.py`의 함수(`위치_재기`, `움직이기`)에 두고, `센서노드.py`와 `시뮬레이터노드.py`가 그 함수를 부릅니다. `판단노드.py`는 계산이 한 줄이라 노드 안에 두었습니다. `보충/록스텝_재현.py`는 같은 계산을 ROS 2 없이 한 프로세스에서 하고 같은 숫자를 냅니다. 이 프로젝트도 그 순서를 따릅니다. 코어를 먼저 만들어 시험하고, 그다음 노드로 감쌉니다.

## 관계도

- 센서 → 인식: ① 컬러·깊이 사진
- 인식 → 상태 기계: ② 물건 목록
- 상태 기계 → 이동·집게: ③ 손끝 목표·집게 명령
- 이동·집게 → 상태 기계: ④ 도착·잡았는지
- 이동·집게 → MuJoCo 장면: ⑤ 관절 명령
- MuJoCo 장면 → 센서: ⑥ 영상·관절 상태·시각
- 센서 → 이동·집게: ⑦ 관절 각도·집게 관절의 위치와 힘
- 상태 기계 → 판정·로그: ⑧ 놓인 수납장·낙하·시간
- 모든 모듈 → 로그: ⑨ 상태·이벤트

고리는 감지(센서, 인식) → 판단(상태 기계) → 행동(이동·집게) → 진행(mj_step)입니다. 번호는 아래 인터페이스 표의 줄입니다. 관계도는 아직 그림이 없고 화살표 목록으로만 적었습니다. 두 모범 저장소는 관계도를 Mermaid 글로 적었습니다. 이 초안을 쓴 PC에서는 Mermaid 글을 그림으로 그려 확인할 수 없어서 넣지 않았습니다. 4일차 교안 5쪽의 그림처럼 칸 여섯과 화살표로 그리는 일이 남았습니다.

| 모듈 | 맡는 일 | 코어(ROS 2 없이 도는 파이썬) | 감싸는 노드 | 지금 있는 것 |
| --- | --- | --- | --- | --- |
| 센서, MuJoCo 장면 | 관절 명령을 받아 시간을 한 걸음씩 진행합니다. 위 카메라의 컬러·깊이 사진과 관절 상태를 읽습니다 | 장면을 읽고, 제어 주기만큼 진행하고, 관절 상태와 사진을 돌려주는 클래스 | `simulator` | `scenes/desk_v0.xml`, `scripts/so101_tools.py`의 `load_scene()` |
| 인식 | 사진에서 물건의 종류(색), 위치, 방향을 찾아 목록으로 만듭니다 | 사진 두 장과 카메라 포즈를 받아 물건 목록을 돌려주는 함수 | `perception` | 없습니다 |
| 상태 기계 | 목록에서 다음 물건과 놓을 수납장을 고르고, 다가가기 → 집기 → 옮기기 → 놓기 → 확인을 차례로 지시합니다 | 지금 상태와 관측을 받아 다음 상태와 손끝 목표를 돌려주는 함수 | `task` | 없습니다 |
| 이동·집게 | 손끝 목표를 역기구학(inverse kinematics)으로 관절 명령으로 바꾸고, 집게를 열고 닫습니다. 작업 영역과 속도를 매 주기 검사합니다 | 손끝 목표를 관절 각도로 푸는 함수, 한 주기의 명령을 만드는 함수, 한계 검사 | `arm` | `scripts/so101_tools.py`의 `jaws_down_ik()`, `scripts/pick_place.py`의 대본 |
| 판정 | 한 판의 결과를 판정합니다 | `judge_episode()`, 블록의 처음과 끝 위치에서 놓인 수납장과 낙하를 세는 함수 | `episode_judge` | `src/judge.py`, `tests/test_judge.py`(9개 통과) |
| 로그 | 사건과 한 판의 결과를 파일에 남깁니다 | 사건 한 건을 JSON 한 줄로, 한 판을 results.csv 한 줄로 쓰는 함수 | `logger` | 없습니다 |

4일차의 "판정·로그" 한 칸을 판정과 로그로 나누었습니다. 듣는 것이 서로 다르기 때문입니다. 표의 "없습니다"는 04 Development 스테이지에서 만들 것입니다.

## 인터페이스 표

위치는 월드 좌표계(world) 기준입니다. 길이 m, 각도 rad, 시간 s, 힘 N·m입니다. "관련 R" 열은 모범 저장소 monitor-arm-class-submission의 표를 따라 더했습니다. 이 표는 모듈 사이의 약속이고, ROS 2의 이름과 타입은 다음 절에 있습니다.

| 번호 | 보내는 쪽 → 받는 쪽 | 데이터 | 형식·단위 | 언제 | 관련 R |
| --- | --- | --- | --- | --- | --- |
| ① | 센서 → 인식 | 컬러 사진, 깊이 사진 | RGB 배열(높이×너비×3), 깊이 m | 다시 볼 때마다(대기 자세에서) | R-01 |
| ② | 인식 → 상태 기계 | 물건 목록 | [(이름, 종류, x·y·z, 요)], m, rad | 찾기가 끝날 때 | R-01, R-07 |
| ③ | 상태 기계 → 이동·집게 | 목표 손끝 위치와 방향, 집게 명령 | x·y·z m, 요 rad, 집게 각도 rad | 상태가 바뀔 때 | R-01, R-03 |
| ④ | 이동·집게 → 상태 기계 | 도착 여부, 잡았는지 | 남은 거리 m, True/False | 이동이나 집기가 끝날 때 | R-04 |
| ⑤ | 이동·집게 → MuJoCo | 관절 명령 | data.ctrl. 팔 5개 rad, 집게 1개 rad | 매 제어 주기 | R-05 |
| ⑥ | MuJoCo → 센서 | 영상, 관절 상태, 시뮬레이션 시각 | RGB 배열, 깊이 m, rad, rad/s, N·m, s | 매 주기. 영상은 다시 볼 때만 | R-01 |
| ⑦ | 센서 → 이동·집게 | 관절 각도, 집게 관절의 위치와 힘 | rad, N·m | 매 제어 주기 | R-04, R-05 |
| ⑧ | 상태 기계 → 판정·로그 | 한 판이 끝났다는 알림. 판정은 놓인 수납장, 낙하 수, 걸린 시간, 규칙에 없는 물건이 움직인 거리를 셉니다 | 사전, 개, s, mm | 한 판이 끝날 때 | R-01, R-02, R-03, R-07 |
| ⑨ | 모든 모듈 → 로그 | 상태·이벤트 | JSON 한 줄 | 이벤트마다 | R-06 |

2026-11-30의 표에서 바뀐 곳은 셋입니다. 모두 팔이 SO-101로 바뀌어서입니다([platform.md](platform.md) 4절의 "바뀐 이름과 숫자").

- ⑤의 관절 명령은 팔 5개와 집게 1개이고 모두 rad입니다. 전에는 팔 6개와 집게 1개(m)였습니다. 이름은 `shoulder_pan`, `shoulder_lift`, `elbow_flex`, `wrist_flex`, `wrist_roll`, `gripper`입니다.
- ④와 ⑦의 "잡았는지"는 집게 관절의 위치와 힘으로 봅니다. SO-101에는 손가락 접촉 센서가 없습니다. 교재 원고 21.8절도 집게 서보의 위치와 부하로 대신한다고 적습니다. 문턱은 시험해서 정합니다.
- 제어 주기는 0.02초(잠정)로 잡았습니다. 모델의 시간 간격 0.005초의 네 걸음입니다. 교재 원고 7.10절은 SO-101에 50 Hz 안팎으로 목표를 보낸다고 적습니다. 집기 시험(`scripts/pick_place.py`)은 0.005초마다 명령을 냈으므로, 0.02초에서 같은 결과가 나오는지는 코어로 먼저 시험합니다. 사진 크기는 아직 정하지 않았습니다.

## ROS 2 설계

이 절 전체가 **실행하지 않은 설계**입니다. 이름과 틀은 수업 코드에서 가져왔고, 표의 마지막 열에 그 파일을 적었습니다. 수업 코드는 수업 저장소의 `src/05-ros2-basics/`와 `src/06-urdf/`입니다.

### 노드

| 노드 | 감싸는 모듈 | 하는 일 | 수업 코드의 본보기 |
| --- | --- | --- | --- |
| `simulator` | 센서, MuJoCo 장면 | MuJoCo의 모델과 데이터를 혼자 가집니다. 관절 명령을 받아 제어 주기만큼 진행하고, 시각과 관절 상태를 알립니다. 요청을 받으면 사진을 찍어 보냅니다. 블록의 진짜 위치도 알립니다 | `시뮬레이터노드.py`(노드 이름도 `simulator`) |
| `perception` | 인식 | 사진을 받아 물건 목록을 보냅니다. 받은 사진의 시각을 그대로 적습니다 | `센서노드.py`(받은 머리말을 그대로 복사해 보냅니다) |
| `task` | 상태 기계 | 물건 목록을 받아 다음 손끝 목표를 액션으로 보냅니다. 한 판의 시간 한도를 봅니다 | `판단노드.py`(판단 자리), `이동클라이언트.py`(액션 클라이언트) |
| `arm` | 이동·집게 | 액션 서버입니다. 손끝 목표를 받아 관절 명령을 매 주기 보내고, 남은 거리를 중간에 알리고, 끝나면 결과를 돌려줍니다 | `이동서버.py`(액션 서버, 목표 검사, 취소) |
| `episode_judge` | 판정 | 블록의 진짜 위치를 듣다가 한 판이 끝나면 `judge_episode()`로 판정합니다 | 없습니다. 진짜 값을 듣는 자리는 `센서노드.py`가 `true_position`을 듣는 것과 같습니다 |
| `logger` | 로그 | 모든 노드의 로그와 판정 결과를 `logs/`의 파일로 씁니다 | `로그노드.py`(로그 수준), `녹화보기.py`(녹화에서 로그 읽기) |

- 수업의 `judge` 노드는 판단(제어) 노드입니다. 이 프로젝트의 판정(`src/judge.py`)과 이름이 겹칩니다. 그래서 판단 노드는 `task`, 판정 노드는 `episode_judge`로 불렀습니다.
- 판정과 로그는 처음에는 한 노드로 시작해도 됩니다.
- 5장 23차시가 말하듯, 진짜 로봇에서는 `simulator` 자리에 모터와 센서의 드라이버 노드를 끼웁니다. 다른 노드는 그대로 둡니다.

### 토픽, 서비스, 액션

"번호"는 위 인터페이스 표의 줄입니다. 이름은 상대 이름으로 적었습니다(5장 20차시의 이름 규칙). `/clock`, `/tf`, `/tf_static`, `/rosout`만 ROS 2가 정한 절대 이름입니다.

| 번호 | 이름 | 종류 | 타입 | 보내는 노드 → 받는 노드 | 수업 코드에 본보기가 있나 |
| --- | --- | --- | --- | --- | --- |
| ⑥ | `/clock` | 토픽 | `rosgraph_msgs/msg/Clock` | `simulator` → `use_sim_time`을 켠 모든 노드 | 있습니다. `b16_sim_time.py` |
| ⑥, ⑦ | `joint_states` | 토픽 | `sensor_msgs/msg/JointState` | `simulator` → `arm` | 있습니다. 6장 26차시의 `/joint_states`(`b12_rsp.sh`, `tf도구.py`). 시각을 찍어 한 걸음씩 맞추는 틀은 `시뮬레이터노드.py`의 `true_position` |
| ⑤ | `joint_command` | 토픽 | `sensor_msgs/msg/JointState` | `arm` → `simulator` | 틀만 있습니다. `판단노드.py`의 `cmd_vel`(받은 시각을 그대로 적어 보냅니다). 관절 명령 토픽은 수업 코드에 없습니다 |
| ① | `capture` | 서비스 | `std_srvs/srv/Trigger` | `task` → `simulator` | 틀만 있습니다. `모터서버.py`와 `모터스위치.py`(`std_srvs/srv/SetBool`) |
| ① | `camera/top/image_raw`, `camera/top/depth`, `camera/top/camera_info` | 토픽 | `sensor_msgs/msg/Image` 둘, `sensor_msgs/msg/CameraInfo` | `simulator` → `perception` | 없습니다 |
| ① | `/tf_static`의 `world` → `camera_top` | tf2 정적 변환 | `geometry_msgs/msg/TransformStamped` | `simulator` → `perception` | 있습니다. 6장 27차시의 `b16_static_camera.py` |
| ② | `objects` | 토픽 | `vision_msgs/msg/Detection3DArray` | `perception` → `task` | 틀만 있습니다. `센서노드.py`. 이 타입은 수업 코드에 없습니다 |
| ③, ④ | `move_arm` | 액션 | `robo_cleaner_interfaces/action/MoveArm`(새로 만듭니다) | `task`(클라이언트) → `arm`(서버) | 있습니다. `인터페이스패키지.sh`의 `MoveTo.action`, `이동서버.py`, `이동클라이언트.py`, `b19_action.sh` |
| ⑧ | `/tf`의 `world` → `truth/<블록 이름>` | tf2 변환 | `geometry_msgs/msg/TransformStamped` | `simulator` → `episode_judge` | 틀만 있습니다. 6장 27차시의 동적 변환과 `tf도구.py`의 `변환` |
| ⑧ | `judge_episode` | 서비스 | `std_srvs/srv/Trigger` | `task` → `episode_judge` | 틀만 있습니다. `모터서버.py` |
| ⑨ | `episode_result` | 토픽 | `std_msgs/msg/String`(JSON 한 줄) | `episode_judge` → `logger` | 틀만 있습니다. 5장 20차시의 발행과 구독 |
| ⑨ | `/rosout` | 토픽 | `rcl_interfaces/msg/Log` | 모든 노드 → `logger`, 녹화기 | 있습니다. `로그노드.py`, `b25_record.sh`, `녹화보기.py` |

타입을 고른 까닭과 다른 선택지입니다.

- **표준 타입을 먼저 썼습니다.** 새로 만드는 타입은 `MoveArm` 하나입니다. 수업 코드에 나오지 않는 타입(`Trigger`, `Image`, `CameraInfo`, `Detection3DArray`, `Log`)은 ROS 2의 공개 패키지에 있는 이름으로 적었고, 이 PC에서 확인하지 못했습니다. 확인 단계가 2026-12-01 09:12에 ROS 2 문서(`docs.ros.org/en/lyrical/p/<패키지>/msg/<타입>.html`과 `.../srv/<타입>.html`)에서 `JointState`, `Image`, `CameraInfo`, `Trigger`, `SetBool`, `Detection3DArray`, `Detection3D`, `TransformStamped`, `PoseArray`, `TwistStamped`, `JointTrajectory`, `String`의 쪽을 읽었습니다. 열두 타입이 모두 있었고, 이 문서가 쓰는 칸이 있었습니다. `Clock`과 `Log`는 Lyrical 판의 쪽이 없어서(404) Rolling 판의 쪽에서 읽었습니다. 문서에서 읽은 것이고 컨테이너에서 확인한 것은 아닙니다. 타입이 있는지와 그 칸은 컨테이너에서 `ros2 interface show <타입>`으로 먼저 읽습니다(5장 20차시의 `b05_interface_show.sh`).
- **`joint_states`.** 관절 이름 여섯은 6장 28차시의 SO-101 표와 같습니다([platform.md](platform.md) 1절). `position`은 rad, `velocity`는 rad/s, `effort`는 구동기의 힘(N·m)입니다. 머리말의 시각은 시뮬레이션 시각입니다.
- **`joint_command`.** 관절 이름, 목표 각도, 시각이 한 메시지에 들어 있어서 `joint_states`와 같은 타입을 골랐습니다. 궤적을 보내는 표준 타입은 `trajectory_msgs/msg/JointTrajectory`입니다. 수업 저장소의 `ros/Dockerfile.sys`는 "팔 제어 메시지"로 `control_msgs` 패키지를 깝니다. 그 이미지를 쓰는 교재 24장은 읽지 못했습니다. 수업이 그 장에 이르면 이 줄을 다시 봅니다.
- **`objects`.** 물건마다 종류, 포즈, 크기가 필요합니다. 수업 저장소의 `ros/Dockerfile`(커밋 `df29467`)은 `vision_msgs`와 `cv_bridge`를 깝니다. 예전 Dockerfile로 만든 이미지에는 없을 수 있습니다. 없으면 이미지를 다시 만들거나, 종류마다 토픽 하나씩 `geometry_msgs/msg/PoseArray`로 보냅니다.
- **`capture`.** 위 카메라는 팔이 대기 자세일 때만 책상을 가리지 않고 봅니다. 그래서 사진은 상태 기계가 요청할 때만 찍습니다. 컨테이너에서는 화면 없이 그리므로(`ros/Dockerfile.sys`의 `MUJOCO_GL=osmesa`) 매 주기 그리면 느릴 것으로 봅니다. 재 보지는 않았습니다.
- **`move_arm`.** 수업의 `MoveTo` 액션은 목표가 x와 y뿐입니다. 같은 세 부분(목표, 결과, 중간 알림)에 칸을 더한 타입을 만듭니다.

| 부분 | 칸 | 타입 | 뜻 |
| --- | --- | --- | --- |
| 목표(goal) | `x`, `y`, `z` | float64 | `gripperframe`이 갈 곳. `world` 기준, m |
| 목표 | `yaw` | float64 | 턱이 벌어지는 방향, rad. 손끝은 늘 아래를 봅니다 |
| 목표 | `gripper` | float64 | 집게 관절의 목표 각도, rad. -0.1745~1.7453 |
| 결과(result) | `error` | float64 | 끝났을 때 목표까지 남은 거리, m |
| 결과 | `holding` | bool | 집게가 물건에 막혀 멈췄는지 |
| 중간 알림(feedback) | `remaining` | float64 | 지금 남은 거리, m |

`.action` 파일 안의 순서는 목표, 결과, 중간 알림입니다(5장 22차시). 목표 검사에서 작업 영역 밖의 목표와 역기구학의 답이 없는 목표를 거절합니다. 수업의 `이동서버.py`가 5 m보다 먼 목표를 거절하는 자리입니다. SO-101은 관절이 5개라서 손끝이 아래를 보는 자세에서는 위치와 요만 정할 수 있습니다. `wrist_roll`이 한 바퀴를 다 돌지 못하므로, 턱을 어느 쪽에 둘지는 `arm` 노드가 두 방향 가운데 하나를 고릅니다([platform.md](platform.md) 5절).

### 시뮬레이션과 시간

- **시간을 진행하는 것은 `simulator` 노드 하나입니다.** MuJoCo의 데이터(`MjData`)는 이 노드만 가지고, `mj_step`도 이 노드만 부릅니다. `arm` 노드의 역기구학은 팔의 치수만 씁니다. 지금의 `scripts/so101_tools.py`는 그 치수를 모델 파일에서 읽으므로, `arm` 노드도 모델 파일을 읽되 시간을 진행하지는 않습니다.
- **한 걸음.** 제어 주기 0.02초(잠정)에 `mj_step`을 네 번 합니다.
- **록스텝(lockstep).** 5장 23차시의 `시뮬레이터노드.py`와 같은 약속입니다. 차례는 셋입니다. 먼저 `simulator`가 시각 t를 찍은 `joint_states`를 보냅니다. 다음에 `arm`이 같은 시각을 찍은 `joint_command`를 보냅니다. 목표가 없을 때도 지금 목표를 유지하는 명령을 보냅니다. 끝으로 `simulator`는 시각이 지금 시각과 같은 명령만 받아 한 걸음 가고, `/clock`과 다음 `joint_states`를 보냅니다. 시각이 다른 명령은 버립니다. 이렇게 하면 메시지가 도착하는 때와 상관없이 판마다 결과가 같아집니다.
- **첫 메시지가 사라질 때.** `시뮬레이터노드.py`의 `멈췄으면_다시_알리기`처럼, 벽시계로 0.5초 동안 한 걸음도 못 갔으면 지금 상태를 다시 알립니다.
- **시뮬레이션 시각.** `simulator`가 걸음마다 `/clock`에 지금 시각을 보냅니다. 다른 노드는 파라미터 `use_sim_time`을 켜고 그 시각을 따릅니다(5장 22차시의 `b16_sim_time.py`). 한 판의 120초와 걸린 시간은 모두 이 시각으로 잽니다. `/clock`을 보내는 노드가 없으면 타이머가 불리지 않습니다(5장 22차시의 자주 하는 실수).
- **액션 서버의 스레드.** `arm` 노드는 액션을 실행하는 동안에도 `joint_states`를 받아야 합니다. 수업의 `이동서버.py`는 `MultiThreadedExecutor`로 돌고, 5장 22차시는 콜백 그룹을 나누지 않으면 효과가 없다고 적습니다. 이 부분은 돌려 봐야 아는 곳입니다.
- **좌표계.** `robot_state_publisher`(6장 26차시)는 URDF가 있어야 합니다. Menagerie의 SO-101 폴더에는 MJCF만 있습니다. 1단계에서는 띄우지 않고, `world`와 `camera_top`과 `truth/<블록 이름>`만 tf2로 알립니다. 받침이 움직이는 2단계에서 다시 봅니다.

### 판정과 기록이 듣는 법

- **판정.** `simulator`는 블록 다섯 개의 진짜 위치를 tf2로 알립니다. 좌표계 이름은 `truth/block_red_0`처럼 `truth/`로 시작합니다. `episode_judge`만 이 이름을 봅니다. `perception`과 `task`는 보지 않기로 합니다. 수업의 점 로봇에서 판단 노드가 `true_position`을 듣지 않는 것과 같은 약속입니다.
- `episode_judge`는 처음 받은 위치를 처음 위치로 적어 둡니다. `task`가 한 판을 끝내고 `judge_episode` 서비스를 부르면, 그때의 위치로 놓인 수납장, 낙하 수, 파란 블록이 움직인 거리를 셉니다. 걸린 시간은 시뮬레이션 시각입니다. 수납장의 자리와 책상의 높이는 장면 파일에서 읽습니다. 판정은 `src/judge.py`의 `judge_episode()`를 그대로 부릅니다.
- **기록.** `episode_judge`는 결과를 `episode_result`에 JSON 한 줄로 보냅니다. `logger`가 그 줄을 `logs/results.csv`에 한 줄로 씁니다(R-06). 노드마다 `get_logger()`로 남긴 로그는 `/rosout`으로 모이고, `logger`가 `logs/`에 JSON 한 줄씩 씁니다.
- **녹화.** 토픽을 통째로 남기려면 `ros2 bag record`를 씁니다(5장 23차시의 `b25_record.sh`). 녹화가 있으면 노드 하나만 같은 입력으로 다시 돌려 볼 수 있습니다(`b26_replay.sh`).

### launch 파일이 띄우는 것

수업의 `점로봇_launch.py`와 같은 모양의 파일 하나입니다.

- 노드 여섯을 띄웁니다. `simulator`를 뺀 다섯에는 `use_sim_time`을 켭니다.
- 인자는 `DeclareLaunchArgument`로 받습니다. 장면 파일, 제어 주기, 무작위 배치의 씨앗, 첫 걸음 전에 기다릴 시간(`start_wait`)입니다. 실수 인자는 수업의 `실수_인자`로 감쌉니다.
- `task` 노드가 끝나면 모두 끝냅니다(`on_exit=Shutdown()`. 수업은 `simulator`에 겁니다).
- `robo_cleaner_interfaces`와 노드 패키지가 빌드되어 있어야 합니다.

### 저장소 배치

**고른 것: 수업의 방식.** 수업은 노드 파일을 장 폴더에 낱개로 두고, 컨테이너 안에서 셸 함수가 패키지를 만들어 빌드합니다. `패키지만들기.sh`의 `패키지_만들기`가 `/tmp/ws/src`에 ament_python 패키지를 만들고, 노드 파일을 복사하고, `setup.py`의 `entry_points`를 쓰고, `colcon build`를 합니다. `인터페이스패키지.sh`는 액션 타입을 ament_cmake 패키지로 빌드합니다. launch 파일은 패키지 밖의 파일을 경로로 띄웁니다(`ros2 launch /src/점로봇_launch.py`).

```text
ros2/                          (아직 없습니다. 예정)
  nodes/                       노드 파일. 파일마다 main()이 있습니다
    simulator_node.py  perception_node.py  task_node.py
    arm_node.py  episode_judge_node.py  logger_node.py
  interfaces/MoveArm.action    액션 타입
  robo_cleaner_launch.py       launch 파일
  build_ws.sh                  /tmp/ws에 패키지 둘을 만들어 빌드합니다
src/robo_cleaner/              코어. 노드와 테스트가 함께 부릅니다
src/judge.py                   판정 함수(3일차 교안이 정한 자리)
tests/                         코어의 테스트. 이 PC에서 돕니다
```

- 패키지 이름은 `robo_cleaner_nodes`(노드)와 `robo_cleaner_interfaces`(액션 타입)로 잡았습니다. 코어의 이름 `robo_cleaner`와 겹치지 않게 했습니다.
- 수업은 계산 파일(`점로봇.py`)도 패키지 안에 복사합니다. 이 프로젝트는 코어를 복사하지 않고 `PYTHONPATH`에 `/src/src`를 더해 부르려고 합니다. 코어가 한 벌이어야 이 PC의 테스트와 컨테이너의 노드가 같은 코드를 쓰기 때문입니다. 이 방법은 돌려 보지 않았습니다.
- 이름이 같은 폴더가 둘 있습니다. 저장소의 `src/`는 파이썬 코드의 자리이고, 작업 공간의 `/tmp/ws/src/`는 ROS 2 패키지의 자리입니다. 컨테이너는 저장소를 `/src`로 보므로 코어는 `/src/src/robo_cleaner`에 있습니다.
- `/tmp/ws`는 컨테이너를 닫으면 사라집니다(`--rm`). 띄울 때마다 `build_ws.sh`를 다시 돌립니다.

**다른 방법: 저장소 안의 colcon 작업 공간.** `ros2_ws/src/` 아래에 `package.xml`과 `setup.py`를 갖춘 패키지 폴더를 두고 커밋합니다. ROS 2 패키지를 남과 나누는 보통의 배치입니다. 고르지 않은 까닭은 셋입니다. 수업이 보여 준 방식이 아닙니다. `build/`, `install/`, `log/` 폴더가 저장소 안에 생깁니다. 관리할 파일이 늘어납니다. 노드가 늘거나 패키지를 나눠 줄 때 이 배치로 옮깁니다.

### 컨테이너에서 해 볼 명령

**아래 명령은 1번을 빼고 모두 실행하지 않았습니다.** 순서대로 해 봅니다. 명령마다 수업 자료가 비슷한 예제에 보여 준 출력을 붙였습니다. 이 프로젝트의 출력은 같은 모양이되 내용이 다릅니다.

1. 모델 받기(Windows, 저장소 맨 위). 이 줄만 이 PC에서 돌려 보았습니다.

   ```bash
   uv run python scripts/fetch_model.py
   ```

2. 이미지 만들기(Windows, 수업 저장소의 `ros` 폴더 안). 첫 줄은 수업의 `b02_docker_run_windows.ps1`에 있는 명령을 `ros` 폴더 안에서 치는 꼴로 바꾼 것이고, 둘째 줄은 `ros/Dockerfile.sys`의 주석에 있는 명령입니다. 5장 19차시는 첫 줄이 끝날 때 마지막 줄에 `naming to ...:lyrical`이 보이면 된다고 적습니다.

   ```bash
   docker build -t python-book-ros:lyrical .
   docker build -f Dockerfile.sys -t python-book-ros:lyrical-sys .
   ```

3. 컨테이너 띄우기(PowerShell, robo-cleaner 저장소 맨 위). 수업의 명령에서 이미지 이름만 바꾼 것입니다. `--network none`은 옆자리의 노드와 섞이지 않게 합니다. 수업 자료는 이 명령의 출력을 싣지 않았습니다. 컨테이너 안의 셸이 뜨면 된 것입니다.

   ```bash
   docker run -it --rm --network none -v "${PWD}:/src" -w /src python-book-ros:lyrical-sys
   ```

4. 환경 확인(컨테이너 안). 수업의 `b03_env_check.sh`의 네 줄입니다. 교재 원고 5장의 출력은 아래와 같습니다. 패키지 수는 이미지마다 다릅니다.

   ```bash
   echo "ROS 2 배포판: $ROS_DISTRO"
   python3 --version
   python3 -c "import rclpy.utilities as u; print('통신 미들웨어:', u.get_rmw_implementation_identifier())"
   ros2 pkg list | wc -l | xargs echo "설치된 패키지 수:"
   ```

   ```text
   ROS 2 배포판: lyrical
   Python 3.14.4
   통신 미들웨어: rmw_fastrtps_cpp
   설치된 패키지 수: 197
   ```

5. 장면 읽기(컨테이너 안). 수업 자료에 이 명령의 출력은 없습니다. 견줄 것은 이 PC의 출력입니다. 첫 줄 `5 0.5`, PASS 37줄, 마지막 줄에 MuJoCo의 판입니다([scene.md](scene.md)의 실행 결과).

   ```bash
   python3 -c "import mujoco, numpy; print(mujoco.__version__, numpy.__version__)"
   python3 scripts/check_scene.py
   ```

6. 타입 확인(컨테이너 안). 수업의 `b05_interface_show.sh`와 같은 명령입니다. 교재 원고 5장이 `geometry_msgs/msg/PointStamped`에 보여 준 출력은 아래와 같습니다.

   ```bash
   ros2 interface show sensor_msgs/msg/JointState
   ros2 interface show std_srvs/srv/Trigger
   ros2 interface show vision_msgs/msg/Detection3DArray
   ros2 interface list | grep control_msgs
   ```

   ```text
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

7. 노드를 만든 뒤(컨테이너 안). 수업의 `b21_practice_check.sh`와 `b12_rsp.sh`에서 가져온 꼴입니다. 수업의 launch 출력은 줄 앞에 `[simulator-3]`처럼 프로세스 이름과 번호가 붙습니다. `b12_rsp.sh`가 두 관절 팔에 보여 준 출력은 아래와 같습니다. 이 프로젝트에서는 관절 이름 여섯이 나와야 합니다. launch는 터미널을 붙잡으므로 그 아래 세 줄은 둘째 터미널에서 칩니다.

   ```bash
   source /src/ros2/build_ws.sh
   ros2 launch /src/ros2/robo_cleaner_launch.py
   ros2 node list
   ros2 topic list
   ros2 topic echo --once /joint_states --field name
   ```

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
   ```

`docker run`을 또 하면 다른 컨테이너가 생깁니다. 터미널을 하나 더 쓰려면 `docker ps`로 이름을 보고 `docker exec -it <이름> bash`로 같은 컨테이너에 들어갑니다(5장 19차시).

### 처음 세 걸음

노드 코드는 쓰지 않았습니다. 돌려 보지 못한 코드를 저장소에 넣지 않으려는 것입니다. 대신 컨테이너에서 시스템을 일으키는 처음 세 걸음과, 걸음마다 무엇이 되면 된 것인지를 적습니다.

| 걸음 | 만드는 것 | 된 것으로 보는 증거 |
| --- | --- | --- |
| 1. 컨테이너가 장면을 읽는다 | 없습니다. 위 명령 1~6을 합니다 | `python3 scripts/check_scene.py`가 `5 0.5`와 PASS 37줄을 찍고 종료 코드가 0입니다. PASS 줄이 이 PC의 출력과 같습니다. MuJoCo의 판이 이 PC와 다르면 마지막 줄만 다릅니다 |
| 2. `simulator` 노드 혼자 돈다 | 코어의 시뮬레이션 클래스와 그 테스트, `simulator_node.py`. 명령은 받지 않고 대기 자세(`standby`)를 유지한 채 혼자 걸음을 이어 가며 `/clock`과 `joint_states`만 냅니다 | `ros2 node list`에 `/simulator`가 보입니다. `ros2 topic echo --once /joint_states --field name`이 관절 이름 여섯을 찍습니다. `use_sim_time`을 켠 노드의 1초 타이머가 시뮬레이션 시각 1.0, 2.0, 3.0초에 불립니다(`b16_sim_time.py`의 출력과 같은 모양) |
| 3. 록스텝으로 한 걸음씩 간다 | `arm_node.py`의 첫 판. 액션 없이, 받은 `joint_states`마다 준비 자세(`ready`)를 유지하는 `joint_command`를 같은 시각으로 보냅니다 | `arm`을 끄면 `/clock`이 멈춥니다. 다시 켜면 이어 갑니다. 50걸음(1초) 뒤 `gripperframe`이 확인 코드의 `ready` 줄이 적는 (0.219, -0.001, 0.465)에서 1 mm 안에 있습니다. 같은 50걸음을 코어만으로 한 프로세스에서 돌린 관절 각도와 같습니다(`보충/록스텝_재현.py`의 방식). 녹화하면 `joint_command`가 50개이고, `joint_states`는 처음 상태를 더해 51개입니다(다시 알린 것이 있으면 더 많습니다) |

그다음은 `MoveArm` 액션, `perception`, `task`, 판정과 기록의 순서입니다. 걸음마다 코어를 이 PC에서 먼저 시험하고 노드로 감쌉니다.

### 정하지 못한 것

- 컨테이너의 MuJoCo. 수업 저장소의 `ros/Dockerfile.sys`는 `mujoco==3.17.0`을 깝니다. 이 저장소의 `pyproject.toml`은 4.0.1 이상입니다. 판을 어느 쪽에 맞출지는 [env.md](env.md)의 "ROS 2 환경" 절에 적었습니다.
- 사진의 크기와 인코딩, `Detection3DArray`의 어느 칸에 무엇을 넣을지.
- "잡았는지"의 문턱(집게 관절의 위치와 힘).
- 관절 명령의 속도 한계(S-02).
- 무작위 배치를 누가 하는지. 지금은 `simulator`가 씨앗을 받아 하는 것으로 잡았습니다.
- 여러 판을 잇달아 돌리는 방법. 한 판마다 launch를 다시 띄우는 것이 가장 단순합니다.

## D08 안전 개념

양식은 4일차 교안 7쪽의 표입니다. 번호(S-01 등)와 "관련 R" 열은 모범 저장소 monitor-arm-class-submission을 따랐습니다. 이 표는 시뮬레이션 한 판의 정지와 기록 규칙입니다. 실물 로봇의 안전 기능은 이 표로 정해지지 않습니다. "맡는 노드" 열은 ROS 2 설계의 자리이고 실행하지 않았습니다.

| 번호 | 하면 안 되는 일 | 감지 방법 | 막는 동작 | 맡는 노드 | 관련 R |
| --- | --- | --- | --- | --- | --- |
| S-01 | 손끝이 작업 영역 밖으로 나감 | 목표를 받을 때 검사, 매 주기 손끝 위치 검사 | 목표 거절. 움직이는 중이면 즉시 정지, 집게는 쥔 채 유지 | `arm` | R-05 |
| S-02 | 물건을 든 채 빠르게 움직임 | 한 주기에 바뀌는 관절 명령의 크기 검사 | 이동 속도 제한 | `arm` | R-02 |
| S-03 | 명령이 끊겨도 계속 움직임 | 0.5초(잠정) 안에 새 명령이 없음(watchdog) | 지금 자세에서 멈춤 | `simulator` | R-05 |
| S-04 | 사진이 이상하거나 한 판이 시간 한도를 넘김 | 깊이 값이 오지 않음, 한 판 120초 초과 | 대기 자세에서 멈추고 까닭을 기록 | `task` | R-03 |
| S-05 | 정리 규칙에 없는 물건을 밂 | 판이 끝날 때 처음 위치와 비교(5 mm) | 기록. 다음 설계에서 그 물건 둘레를 피하는 길을 넣음 | `episode_judge` | R-07 |

S-01과 S-02는 예시문 A의 두 줄을, S-03은 예시문 B의 watchdog 줄을, S-04는 교재 원고 21.1절의 감시견을 가져온 것입니다. 0.5초는 교안의 예시 값입니다.

- S-02의 한계 값은 정하지 않았습니다. 명령을 한 번에 바꾸면 이 모델의 관절은 초당 276~317도까지 돕니다([platform.md](platform.md) 3절). 집기 시험은 구간마다 0.8~1.5초를 썼습니다.
- S-03은 록스텝에서 뜻이 조금 달라집니다. 명령이 오지 않으면 시뮬레이션이 가지 않으므로, 지금 자세에서 멈추는 것은 저절로 지켜집니다. 남는 문제는 한 판이 끝나지 않는 것입니다. 그래서 `simulator`는 벽시계로 0.5초마다 지금 상태를 다시 알리고, 그래도 2초(잠정) 동안 지금 시각의 명령이 없으면 까닭을 기록하고 한 판을 끝냅니다. 실물로 옮기면 이 줄은 드라이버 노드의 일이 됩니다. 명령이 끊기면 드라이버가 그 자세에서 멈춰야 합니다.

## 뒤 단계를 막지 않으려고 고른 것

- 물건 위치는 월드 좌표계 기준으로 주고받습니다. 바퀴를 달면 팔 받침이 움직이므로, 받침 기준 위치는 tf2로 바꿉니다(6장 27차시).
- 상태 기계는 손끝 목표만 보내고 관절 각도를 모릅니다. 팔이 바뀌어도 `task` 노드는 그대로 둘 수 있습니다. 교재 원고 21.8절도 인지와 판단은 그대로 쓴다고 적습니다.
- 이동 바닥의 자리는 속도 명령 `cmd_vel`(`geometry_msgs/msg/TwistStamped`, v m/s, ω rad/s)로 남겨 두었습니다. 5장 23차시의 점 로봇이 쓰는 토픽이고, 예시문 B의 인터페이스 표와 같은 형식입니다.
- 바퀴를 달면 안전 개념에 예시문 C의 줄을 더합니다. 팔을 편 채 이동하지 않고, 이동 명령 전에 팔이 접혔는지 확인합니다.
- 실물 SO-101로 옮길 때는 `simulator` 자리에 서보 드라이버 노드를 끼우고 `use_sim_time`을 끕니다. 교재 원고 21.8절은 관절 각도의 영점과 방향을 보정으로 맞춰야 한다고 적습니다.
