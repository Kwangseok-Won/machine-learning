# D06 시스템 구조 · D08 안전 개념: 책상 정리 로봇팔

D06·D08 · 시뮬레이션 작성 · 개발 · QA · 상태 초안 · v0.1 · 관련 R-01부터 R-07까지

**초안입니다.** 2026-11-30에 Claude가 썼고, 2026-12-01에 학습자의 두 결정에 맞춰 고쳤습니다. 두 결정은 ROS 2를 쓴다는 것과 플랫폼이 MuJoCo Menagerie의 SO-101이라는 것입니다. 같은 날 오후에 ROS 2 부분을 수업의 컨테이너에서 돌려 보고 다시 고쳤습니다. 양식은 4일차 교안 8쪽의 예시문(로봇 A)을 따랐습니다. 로봇 B와 C의 예시문은 4일차 교안 9쪽과 4일차 교안 10쪽에 있습니다. 5일차 교안 8쪽은 안전 개념을 8일차에, 인터페이스 표를 9일차에 설계 결과로 고친다고 합니다. 2026-12-02에 관계도의 그림(`docs/img/modules_d06.svg`)을 더했습니다.

**ROS 2 부분은 처음 세 스텝까지 실행했습니다.** 2026-12-01에 수업의 컨테이너에서 돌렸습니다. 이 PC의 WSL 2(Ubuntu 26.04.1)에 Docker 29.10.1과 수업의 이미지가 있었고, 학습자가 알려 준 명령으로 열렸습니다([env.md](env.md)의 "ROS 2 환경" 절). 실행한 것은 `simulator` 노드, `arm` 노드의 첫 판, 두 노드의 록스텝(lockstep), launch 파일, 빌드 스크립트입니다. 증거는 `ros2/check_step2.sh`와 `ros2/check_step3.sh`가 찍는 PASS 줄입니다. `MoveArm` 액션, `perception`, `task`, `episode_judge`, `logger` 노드, tf2, `capture` 서비스는 아직 설계이고 실행하지 않았습니다. 절마다 실행한 것과 설계만 있는 것을 나눠 적었습니다.

**교안의 예시와 다른 점.** 5일차 교안 22쪽의 예시 환경은 시뮬레이터 줄에 "ROS 는 쓰지 않는다"고 적습니다. 학습자는 2026-12-01에 ROS 2를 쓰기로 정했습니다. 교안의 예시와 다른 선택이고, 강사의 동의를 받았습니다(2026-12-01).

모듈 흐름: 센서 → 인식 → 상태 기계 → 이동·집게 → (mj_step) → 센서 … / 판정, 로그

## 구조 한눈에

구조는 두 겹입니다.

- **코어(core).** 계산을 하는 보통 파이썬입니다.<br />ROS 2를 부르지 않습니다. 그래서 이 PC에서 `uv run pytest`로 시험할 수 있습니다.<br />컨테이너에서도 같은 테스트가 `python3 -m pytest -q tests`로 돕니다(2026-12-01, 23 passed).
- **노드(node).** 코어를 감싸는 얇은 ROS 2 프로그램입니다.<br />메시지를 받아 코어를 부르고 결과를 메시지로 보냅니다. 수업의 컨테이너에서만 돕니다. 노드는 코어를 복사하지 않고 불러 씁니다.

수업 코드도 같은 모양입니다. 5장 23차시의 점 로봇은 계산을 `점로봇.py`의 함수(`위치_재기`, `움직이기`)에 두고, `센서노드.py`와 `시뮬레이터노드.py`가 그 함수를 부릅니다. `판단노드.py`는 계산이 한 줄이라 노드 안에 두었습니다. `보충/록스텝_재현.py`는 같은 계산을 ROS 2 없이 한 프로세스에서 하고 같은 숫자를 냅니다. 이 프로젝트도 그 순서를 따릅니다. 코어를 먼저 만들어 시험하고, 그다음 노드로 감쌉니다.

첫 코어는 `src/robo_cleaner/simulation.py`의 `DeskSimulation`입니다. `ros2/nodes/simulator_node.py`가 이 클래스를 감쌉니다. `scripts/lockstep_replay.py`는 수업의 `보충/록스텝_재현.py`와 같은 일을 합니다. 두 노드가 주고받는 계산을 ROS 2 없이 한 프로세스에서 합니다.

## 관계도

- 센서 → 인식: ① 컬러·깊이 사진
- 인식(Perception) → 상태 기계: ② 물건 목록
- 상태 기계 → 이동·그리퍼: ③ 손끝 목표·그리퍼 커맨드
- 이동·그리퍼 → 상태 기계: ④ 도착·잡았는지
- 이동·그리퍼 → MuJoCo 장면: ⑤ 관절 커맨드
- MuJoCo 장면 → 센서: ⑥ 영상·관절 상태·시각
- 센서 → 이동·그리퍼: ⑦ 관절 각도·그리퍼 관절의 위치와 힘
- 상태 기계 → 판정·로그: ⑧ 놓인 수납장·낙하·시간
- 모든 모듈 → 로그: ⑨ 상태·이벤트

고리는 감지(센서, 인식) → 판단(상태 기계) → 행동(이동·집게) → 진행(mj_step)입니다. 번호는 아래 인터페이스 표의 줄입니다. 2026-12-02에 위 화살표 목록과 아래 모듈 표로 관계도를 그렸습니다. 4일차 교안 5쪽의 그림처럼 칸은 모듈이고 화살표는 데이터입니다. 칸 아래의 글자는 그 모듈을 감싸는 노드입니다. 4일차의 "판정·로그" 칸은 아래 표처럼 판정과 로그로 나누어 그렸습니다. 두 모범 저장소는 관계도를 Mermaid 글로 적었고, 이 그림은 SVG 파일입니다. 목록이나 표를 고치면 그림의 칸과 화살표를 하나씩 맞춰 고칩니다.

![D06 모듈 관계도. 센서, 인식, 상태 기계, 이동·집게, MuJoCo 장면, 판정이 점선 틀 안에 있고 로그가 틀 밖에 있습니다. 화살표 ①부터 ⑨에 데이터의 이름이 적혀 있습니다.](img/modules_d06.svg)

| 모듈 | 맡는 일 | 코어(ROS 2 없이 도는 파이썬) | 감싸는 노드 | 지금 있는 것 |
| --- | --- | --- | --- | --- |
| 센서, MuJoCo 장면 | 관절 명령을 받아 시간을 한 스텝씩 진행합니다.<br />위 카메라의 컬러·깊이 사진과 관절 상태를 읽습니다 | Scene을 읽고, 제어 주기만큼 진행하고, 관절 상태와 사진을 돌려주는 클래스 | `simulator` | `scenes/desk_v0.xml`, 코어 `src/robo_cleaner/simulation.py`(`DeskSimulation`)와 테스트 14개, 노드 `ros2/nodes/simulator_node.py`. 사진과 블록의 위치는 아직 없습니다 |
| 인식 | 사진에서 물건의 종류(색), 위치, 방향을 찾아 목록으로 만듭니다 | 사진 두 장과 카메라 포즈를 받아 물건 목록을 돌려주는 함수 | `perception` | 없습니다 |
| 상태 기계 | 목록에서 다음 물건과 놓을 수납장을 고르고,<br />다가가기 → 집기 → 옮기기 → 놓기 → 확인을 차례로 지시합니다 | 지금 상태와 관측을 받아 다음 상태와 손끝 목표를 돌려주는 함수 | `task` | 없습니다 |
| 이동·집게 | 손끝 목표를 Inverse Kinematics로 관절 명령으로 바꾸고, 집게를 열고 닫습니다.<br />작업 영역과 속도를 매 주기 검사합니다 | 손끝 목표를 관절 각도로 푸는 함수, 한 주기의 명령을 만드는 함수, 한계 검사 | `arm` | `scripts/so101_tools.py`의 `jaws_down_ik()`, `scripts/pick_place.py`의 대본, 노드의 첫 판 `ros2/nodes/arm_node.py`(한 자세를 유지합니다) |
| 판정 | 각 episode의 결과를 판정합니다 | `judge_episode()`, 블록의 처음과 끝 위치에서 놓인 수납장과 낙하를 세는 함수 | `episode_judge` | `src/judge.py`, `tests/test_judge.py`(9개 통과) |
| 로그 | 사건과 각 episode의 결과를 파일에 남깁니다 | 사건 한 건을 JSON 한 줄로, episode마다 결과를 results.csv 한 줄로 쓰는 함수 | `logger` | 없습니다 |

4일차의 "판정·로그" 한 칸을 판정과 로그로 나누었습니다. 듣는 것이 서로 다르기 때문입니다. 표의 "없습니다"는 04 Development 스테이지에서 만들 것입니다.

## 인터페이스 표

위치는 월드 좌표계 기준입니다.

단위는 길이 m, 각도 rad, 시간 s, 힘 N·m입니다.

"관련 R" 열은 모범 저장소 monitor-arm-class-submission의 표를 따라 더했습니다. 이 표는 모듈 사이의 약속이고, ROS 2의 이름과 타입은 다음 절에 있습니다.

| 번호 | 보내는 쪽 → 받는 쪽 | 데이터 | 형식·단위 | 언제 | 관련 R 코드 |
| --- | --- | --- | --- | --- | --- |
| ① | 센서 → 인식 | 컬러 사진, 깊이 사진 | RGB 배열(높이×너비×3), 깊이 m | 다시 볼 때마다(대기 자세에서) | R-01 |
| ② | 인식 → 상태 기계 | 물건 목록 | [(이름, 종류, x·y·z, yaw)], meter, rad | 찾기가 끝날 때 | R-01, R-07 |
| ③ | 상태 기계 → 이동·그리퍼 | 목표 손끝 위치와 방향, 그리퍼 커맨드 | x·y·z m, yaw rad, 그리퍼 각도 rad | 상태가 바뀔 때 | R-01, R-03 |
| ④ | 이동·그리퍼 → 상태 기계 | 도착 여부, 잡았는지 | 남은 거리 m, True/False | 이동이나 집기가 끝날 때 | R-04 |
| ⑤ | 이동·그리퍼 → MuJoCo | joint 커맨드 | data.ctrl. 팔 5개 rad, 그리퍼 1개 rad | 매 제어 주기 | R-05 |
| ⑥ | MuJoCo → 센서 | 영상, joint 상태, 시뮬레이션 시각 | RGB 배열, 깊이 m, rad, rad/s, N·m, s | 매 주기. 영상은 다시 볼 때만 | R-01 |
| ⑦ | 센서 → 이동·그리퍼 | joint 각도, 그리퍼 joint의 위치와 힘 | rad, N·m | 매 제어 주기 | R-04, R-05 |
| ⑧ | 상태 기계 → 판정·로그 | episode 종료 알림. 판정은 놓인 수납장, 낙하 수, 걸린 시간, 규칙에 없는 물건이 움직인 거리를 셉니다 | 사전, 개, s, mm | episode가 끝날 때 | R-01, R-02, R-03, R-07 |
| ⑨ | 모든 모듈 → 로그 | 상태·이벤트 | JSON 한 줄 | 이벤트마다 | R-06 |

2026-11-30의 표에서 바뀐 곳은 셋입니다. 모두 팔이 SO-101로 바뀌어서입니다([platform.md](platform.md) 4절의 "바뀐 이름과 숫자").

- ⑤의 joint 커맨드는 팔 5개와 그리퍼 1개이고 모두 rad입니다. 이름은 `shoulder_pan`, `shoulder_lift`, `elbow_flex`, `wrist_flex`, `wrist_roll`, `gripper`입니다.
- ④와 ⑦의 "잡았는지"는 그리퍼 joint의 위치와 힘으로 봅니다.<br />SO-101에는 손가락 접촉 센서가 없습니다. 교재 원고 21.8절도 그리퍼 서보의 위치와 부하로 대신한다고 적습니다. Threshold는 테스트해서 정합니다.
- 제어 주기는 0.02초(잠정)로 잡았습니다. 모델의 시간 간격 0.005초의 네 스텝입니다.<br />[교재 원고 7.10절](https://github.com/playideas/python-book/blob/main/manuscript-vol3/chapters/07-hardware.md#710-작은-컴퓨터-무엇을-어디서-돌릴까)은 SO-101에 50 Hz 안팎으로 목표를 보낸다고 적습니다. 코어의 `DeskSimulation`은 0.02초를 한 스텝으로 갑니다. 집기 테스트(`scripts/pick_place.py`)은 0.005초마다 명령을 냈으므로, 0.02초에서 집기가 되는지는 코어로 따로 테스트해야 합니다. 사진 크기는 아직 정하지 않았습니다.

이 표에서 실행한 줄은 ⑤, ⑥의 관절 상태와 시각, ⑦입니다. 세 줄이 `joint_command`, `joint_states`, `/clock`으로 오갔습니다. 나머지 줄은 아직 약속만 있습니다.

## ROS 2 설계

이 절에는 실행한 것과 설계만 있는 것이 함께 있습니다. 노드 표의 "지금" 열과 "컨테이너에서 확인한 타입" 표에 나눠 적었습니다. 이름과 틀은 수업 코드에서 가져왔고, 표에 그 파일을 적었습니다. 수업 코드는 수업 저장소의 `src/05-ros2-basics/`와 `src/06-urdf/`입니다.

### 노드

| 노드 | 감싸는 모듈 | 하는 일 | 수업 코드의 본보기 | 지금(2026-12-01) |
| --- | --- | --- | --- | --- |
| `simulator` | 센서, MuJoCo 장면 | MuJoCo의 모델과 데이터를 혼자 가집니다.<br />joint 커맨드를 받아 제어 주기만큼 진행하고, 시각과 joint 상태를 알립니다.<br />요청을 받으면 사진을 찍어 보냅니다.<br />블록의 진짜 위치도 알립니다 | `시뮬레이터노드.py`(노드 이름도 `simulator`) | 실행했습니다. 시각과 joint 상태를 알리고 joint 커맨드를 받습니다. 사진, 블록의 위치, 무작위 배치는 아직 없습니다 |
| `perception` | 인식 | 사진을 받아 물건 목록을 보냅니다.<br />받은 사진의 시각을 그대로 적습니다 | `센서노드.py`(받은 머리말을 그대로 복사해 보냅니다) | 설계만 있습니다 |
| `task` | 상태 기계 | 물건 목록을 받아 다음 손끝 목표를 액션으로 보냅니다.<br />episode의 시간 한도를 봅니다 | `판단노드.py`(판단 자리), `이동클라이언트.py`(액션 클라이언트) | 설계만 있습니다 |
| `arm` | 이동·그리퍼 | 액션 서버입니다.<br />손끝 목표를 받아 joint 커맨드를 매 주기 보내고, 남은 거리를 중간에 알리고, 끝나면 결과를 돌려줍니다 | `이동서버.py`(액션 서버, 목표 검사, 취소) | 첫 판을 실행했습니다. 액션은 없고, 받은 joint 상태마다 한 자세의 커맨드를 보냅니다 |
| `episode_judge` | 판정 | 블록의 진짜 위치를 듣다가 episode가 끝나면 `judge_episode()`로 판정합니다 | 없습니다. 진짜 값을 듣는 자리는 `센서노드.py`가 `true_position`을 듣는 것과 같습니다 | 설계만 있습니다 |
| `logger` | 로그 | 모든 노드의 로그와 판정 결과를 `logs/`의 파일로 씁니다 | `로그노드.py`(로그 수준), `녹화보기.py`(녹화에서 로그 읽기) | 설계만 있습니다 |

- 수업의 `judge` 노드는 판단(제어) 노드입니다. 이 프로젝트의 판정(`src/judge.py`)과 이름이 겹칩니다. 그래서 판단 노드는 `task`, 판정 노드는 `episode_judge`로 불렀습니다.
- 판정과 로그는 처음에는 한 노드로 시작해도 됩니다.
- 5장 23차시가 말하듯, 진짜 로봇에서는 `simulator` 자리에 모터와 센서의 드라이버 노드를 끼웁니다. 다른 노드는 그대로 둡니다.

### 토픽, 서비스, 액션

"번호"는 위 인터페이스 표의 줄입니다.

이름은 상대 이름으로 적었습니다(5장 20차시의 이름 규칙).

`/clock`, `/tf`, `/tf_static`, `/rosout`만 ROS 2가 정한 절대 이름입니다.

실행한 것은 처음 세 줄(`/clock`, `joint_states`, `joint_command`)과 `/rosout`입니다.

| 번호 | 이름 | 종류 | 타입 | 보내는 노드 → 받는 노드 | 수업 코드에 본보기가 있나 |
| --- | --- | --- | --- | --- | --- |
| ⑥ | `/clock` | 토픽 | `rosgraph_msgs/msg/Clock` | `simulator` → `use_sim_time`을 켠 모든 노드 | 있습니다. `b16_sim_time.py` |
| ⑥, ⑦ | `joint_states` | 토픽 | `sensor_msgs/msg/JointState` | `simulator` → `arm` | 있습니다. 6장 26차시의 `/joint_states`(`b12_rsp.sh`, `tf도구.py`). 시각을 찍어 한 스텝씩 맞추는 틀은 `시뮬레이터노드.py`의 `true_position` |
| ⑤ | `joint_command` | 토픽 | `sensor_msgs/msg/JointState` | `arm` → `simulator` | 틀만 있습니다. `판단노드.py`의 `cmd_vel`(받은 시각을 그대로 적어 보냅니다). 관절 명령 토픽은 수업 코드에 없습니다 |
| ① | `capture` | 서비스 | `std_srvs/srv/Trigger` | `task` → `simulator` | 틀만 있습니다. `모터서버.py`와 `모터스위치.py`(`std_srvs/srv/SetBool`) |
| ① | `camera/top/image_raw`, `camera/top/depth`, `camera/top/camera_info` | 토픽 | `sensor_msgs/msg/Image` 둘, `sensor_msgs/msg/CameraInfo` | `simulator` → `perception` | 없습니다 |
| ① | `/tf_static`의 `world` → `camera_top` | tf2 정적 변환 | `tf2_msgs/msg/TFMessage`(안에 `geometry_msgs/msg/TransformStamped`) | `simulator` → `perception` | 있습니다. 6장 27차시의 `b16_static_camera.py` |
| ② | `objects` | 토픽 | `vision_msgs/msg/Detection3DArray` | `perception` → `task` | 틀만 있습니다. `센서노드.py`. 이 타입은 수업 코드에 없습니다 |
| ③, ④ | `move_arm` | 액션 | `robo_cleaner_interfaces/action/MoveArm`(새로 만듭니다) | `task`(클라이언트) → `arm`(서버) | 있습니다. `인터페이스패키지.sh`의 `MoveTo.action`, `이동서버.py`, `이동클라이언트.py`, `b19_action.sh` |
| ⑧ | `/tf`의 `world` → `truth/<블록 이름>` | tf2 변환 | `tf2_msgs/msg/TFMessage`(안에 `geometry_msgs/msg/TransformStamped`) | `simulator` → `episode_judge` | 틀만 있습니다. 6장 27차시의 동적 변환과 `tf도구.py`의 `변환` |
| ⑧ | `judge_episode` | 서비스 | `std_srvs/srv/Trigger` | `task` → `episode_judge` | 틀만 있습니다. `모터서버.py` |
| ⑨ | `episode_result` | 토픽 | `std_msgs/msg/String`(JSON 한 줄) | `episode_judge` → `logger` | 틀만 있습니다. 5장 20차시의 발행과 구독 |
| ⑨ | `/rosout` | 토픽 | `rcl_interfaces/msg/Log` | 모든 노드 → `logger`, 녹화기 | 있습니다. `로그노드.py`, `b25_record.sh`, `녹화보기.py` |

### 컨테이너에서 확인한 타입

2026-12-01에 `python-book-ros:lyrical-sys` 컨테이너에서 설계가 드는 타입마다 `ros2 interface show <타입>`을 돌려 칸을 읽었습니다. 앞 판은 이 타입들을 ROS 2 문서에서만 읽었고, 두 타입은 다른 배포판의 쪽에서 읽었습니다. 아래는 컨테이너에서 본 것입니다. 타입은 모두 있었습니다.

| 타입 | 설계가 쓰는 칸 | 컨테이너에서 본 것 |
| --- | --- | --- |
| `rosgraph_msgs/msg/Clock` | `clock`(시각) | 칸이 같습니다. `simulator`가 스텝마다 보냈습니다 |
| `sensor_msgs/msg/JointState` | `header.stamp`, `name`, `position`, `velocity`, `effort` | 칸이 같습니다. `joint_states`와 `joint_command`로 주고받았습니다 |
| `std_srvs/srv/Trigger` | 요청은 비어 있고, 응답은 `success`와 `message` | 칸이 같습니다. 서비스는 아직 만들지 않았습니다 |
| `std_srvs/srv/SetBool` | 수업의 본보기입니다. 요청 `data`, 응답 `success`와 `message` | 칸이 같습니다 |
| `sensor_msgs/msg/Image` | `height`, `width`, `encoding`, `step`, `data` | 칸이 같습니다. 다만 `ros2 interface show`는 이 타입에 다른 타입의 글을 찍었습니다(표 아래) |
| `sensor_msgs/msg/CameraInfo` | `height`, `width`, `k`(3×3), `p`(3×4) | 칸이 같습니다 |
| `tf2_msgs/msg/TFMessage` | `transforms`. 그 안의 `geometry_msgs/msg/TransformStamped`는 `header.frame_id`, `child_frame_id`, `transform` | 칸이 같습니다. `/tf`와 `/tf_static`의 타입은 `TFMessage`입니다. 앞 판의 표는 `TransformStamped`만 적었습니다 |
| `vision_msgs/msg/Detection3DArray` | `detections`의 `results[].hypothesis.class_id`(종류), `results[].pose.pose`(포즈), `bbox.size`(크기), `id`(이름) | 칸이 같습니다. 학습자의 이미지 `python-book-ros:lyrical`에 vision_msgs 4.2.0이 들어 있습니다 |
| `std_msgs/msg/String` | `data` | 칸이 같습니다 |
| `rcl_interfaces/msg/Log` | `stamp`, `level`, `name`, `msg` | 칸이 같습니다. `ros2 topic list -t`가 `/rosout`의 타입으로 이 이름을 찍었습니다 |
| `geometry_msgs/msg/TwistStamped` | 뒤 단계의 `cmd_vel`. `twist.linear`, `twist.angular` | 칸이 같습니다 |
| `trajectory_msgs/msg/JointTrajectory`, `geometry_msgs/msg/PoseArray` | 고르지 않은 선택지입니다 | 있습니다 |
| `control_msgs`의 타입 50개 | 아직 쓰지 않습니다 | `python-book-ros:lyrical-sys`에만 있습니다. 기본 이미지에는 없습니다 |
| `robo_cleaner_interfaces/action/MoveArm` | 아래 표 | 아직 만들지 않았습니다. 같은 방법으로 만드는 수업의 `MoveTo`는 컨테이너에서 빌드되고 돌았습니다(`b19_action.sh`) |

- **`Image`를 볼 때 조심할 것.** 이 이미지에서 `ros2 interface show sensor_msgs/msg/Image`는 압축 사진 타입(`CompressedImage`)의 글을 찍었습니다. 첫 줄이 `# This message contains a compressed image.`이고 칸이 `format`과 `data`뿐입니다. 타입 자체는 맞습니다. 파일 `/opt/ros/lyrical/share/sensor_msgs/msg/Image.msg`와 파이썬 클래스에는 `height`, `width`, `encoding`, `is_bigendian`, `step`, `data`가 있습니다. `ros2 interface proto sensor_msgs/msg/Image`도 그 칸을 찍습니다. 까닭은 조사하지 않았습니다. 이 타입의 칸은 `ros2 interface proto`나 `.msg` 파일로 봅니다.
- 타입을 다시 보는 명령은 아래 "컨테이너에서 실행한 명령"의 6번입니다.

타입을 고른 까닭과 다른 선택지입니다.

- **표준 타입을 먼저 썼습니다.** 새로 만드는 타입은 `MoveArm` 하나입니다.
- **`joint_states`.** 관절 이름 여섯은 6장 28차시의 SO-101 표와 같습니다([platform.md](platform.md) 1절). `position`은 rad, `velocity`는 rad/s, `effort`는 구동기의 힘(N·m)입니다. 코어는 `effort`에 MuJoCo의 `data.actuator_force`를 넣습니다. 머리말의 시각은 시뮬레이션 시각입니다.
- **`joint_command`.** 관절 이름, 목표 각도, 시각이 한 메시지에 들어 있어서 `joint_states`와 같은 타입을 골랐고, 첫 판을 이 타입으로 돌렸습니다. `simulator`는 명령의 이름 여섯이 맞는지 봅니다. 이름이 하나라도 다르면 오류를 기록하고 그 명령을 쓰지 않습니다(손으로 보내 확인했습니다). 궤적을 보내는 표준 타입은 `trajectory_msgs/msg/JointTrajectory`입니다. `lyrical-sys` 이미지에는 `control_msgs/msg/JointCommand`도 있습니다. 칸은 머리말, `joint_names`, `interface_name`, `values`입니다. 관절 명령에 맞는 꼴이지만 기본 이미지에는 없습니다. `MoveArm`을 만들 때 다시 봅니다. 수업 저장소의 `ros/Dockerfile.sys`는 "팔 제어 메시지"로 `control_msgs` 패키지를 깝니다. 그 이미지를 쓰는 교재 24장은 읽지 못했습니다.
- **`objects`.** 물건마다 종류, 포즈, 크기가 필요합니다. 수업 저장소의 `ros/Dockerfile`(커밋 `df29467`)은 `vision_msgs`와 `cv_bridge`를 깝니다. 학습자의 이미지에 둘 다 들어 있는 것을 확인했습니다. 다른 PC의 이미지가 예전 Dockerfile로 만든 것이면 없을 수 있습니다. 그때는 이미지를 다시 만들거나, 종류마다 토픽 하나씩 `geometry_msgs/msg/PoseArray`로 보냅니다.
- **`capture`.** 위 카메라는 팔이 대기 자세일 때만 책상을 가리지 않고 봅니다. 그래서 사진은 상태 기계가 요청할 때만 찍습니다. 컨테이너는 화면 없이 그립니다(`ros/Dockerfile.sys`의 `MUJOCO_GL=osmesa`). 2026-12-01에 컨테이너에서 재 보았습니다. 640×480 컬러 한 장에 0.10초쯤, 깊이 한 장에 0.05초쯤 걸렸습니다. 같은 컨테이너에서 `mj_step` 200번(시뮬레이션 1초)은 0.004초였습니다. 매 주기 찍으면 사진이 시간을 거의 다 씁니다. 이 숫자는 저장소의 코드에는 없는 측정입니다.
- **`move_arm`.** 수업의 `MoveTo` 액션은 목표가 x와 y뿐입니다. 같은 세 부분(목표, 결과, 중간 알림)에 칸을 더한 타입을 만듭니다.

| 부분 | 칸 | 타입 | 뜻 |
| --- | --- | --- | --- |
| 목표(goal) | `x`, `y`, `z` | float64 | `gripperframe`이 갈 곳. `world` 기준, m |
| 목표 | `yaw` | float64 | 턱이 벌어지는 방향, rad. 손끝은 늘 아래를 봅니다 |
| 목표 | `gripper` | float64 | 집게 관절의 목표 각도, rad. -0.1745~1.7453 |
| 결과(result) | `error` | float64 | 끝났을 때 목표까지 남은 거리, m |
| 결과 | `holding` | bool | 집게가 물건에 막혀 멈췄는지 |
| 중간 알림(feedback) | `remaining` | float64 | 지금 남은 거리, m |

`.action` 파일 안의 순서는 목표, 결과, 중간 알림입니다(5장 22차시). 목표 검사에서 작업 영역 밖의 목표와 역기구학의 답이 없는 목표를 거절합니다. 수업의 `이동서버.py`가 5 m보다 먼 목표를 거절하는 자리입니다. SO-101은 관절이 5개라서 손끝이 아래를 보는 자세에서는 위치와 요만 정할 수 있습니다. `wrist_roll`이 한 바퀴를 다 돌지 못하므로, 턱을 어느 쪽에 둘지는 `arm` 노드가 두 방향 가운데 하나를 고릅니다([platform.md](platform.md) 5절). 이 표는 아직 설계입니다.

### 시뮬레이션과 시간

줄마다 실행했는지를 적었습니다.

- **시간을 진행하는 것은 `simulator` 노드 하나입니다.** (실행함) MuJoCo의 데이터(`MjData`)는 이 노드만 가지고, `mj_step`도 이 노드만 부릅니다. `arm` 노드의 첫 판은 Scene 파일에서 키프레임의 명령 각도만 읽습니다. 시간을 진행하지 않습니다. 역기구학을 넣을 때도 팔의 치수만 읽습니다(`scripts/so101_tools.py`가 그 치수를 모델 파일에서 읽습니다).
- **한 스텝.** (실행함) 제어 주기 0.02초(잠정)에 `mj_step`을 네 번 합니다. 코어의 `DeskSimulation.step()`입니다. 제어 주기가 모델의 시간 간격의 정수배가 아니면 코어가 오류를 냅니다.
- **시각은 스텝 수로 셉니다.** (실행함) 시뮬레이션 시각은 스텝 수에 주기를 곱한 나노초 정수입니다. MuJoCo의 `data.time`은 실수를 더해 가는 값이라서, 두 노드가 같은 시각인지 견주는 열쇠로 쓰지 않습니다.
- **록스텝(lockstep).** (실행함) 5장 23차시의 `시뮬레이터노드.py`와 같은 약속입니다. 차례는 셋입니다. 먼저 `simulator`가 시각 t를 찍은 `joint_states`를 보냅니다. 다음에 `arm`이 같은 시각을 찍은 `joint_command`를 보냅니다. 목표가 없을 때도 지금 목표를 유지하는 명령을 보냅니다. 끝으로 `simulator`는 시각이 지금 시각과 같은 명령만 받아 한 스텝 가고, `/clock`과 다음 `joint_states`를 보냅니다. 시각이 다른 명령은 버리고 경고를 기록합니다. 이렇게 하면 메시지가 도착하는 때와 상관없이 episode마다 결과가 같아집니다. 2026-12-01의 실행에서 두 노드가 50스텝을 간 관절 각도는, 같은 계산을 한 프로세스에서 한 것과 마지막 자리까지 같았습니다.
- **록스텝은 벽시계를 기다리지 않습니다.** (실행에서 본 것) 명령이 오는 대로 다음 스텝을 가므로 시뮬레이션이 실제 시간보다 빨리 갑니다. 여러 번의 실행에서 벽시계 1초에 시뮬레이션 25~34초가 갔습니다(이 PC, 노드 둘, 사진 없음). 실제 시간에 맞춰 보려면 스텝 사이에 기다림을 넣어야 합니다. 아직 넣지 않았습니다.
- **첫 메시지가 사라질 때.** (실행함) `시뮬레이터노드.py`의 `멈췄으면_다시_알리기`처럼, 벽시계로 0.5초 동안 한 스텝도 못 갔으면 지금 상태와 `/clock`을 다시 알립니다. `arm` 노드를 껐다가 다시 켜면 이 알림을 받고 이어 갑니다. `start_wait` 파라미터는 첫 메시지 전에 기다리는 벽시계 시간입니다. 녹화기 같은 노드가 토픽에 붙을 시간을 줍니다.
- **혼자 가기.** (실행함) `free_run:=true`이면 `simulator`가 명령을 받지 않고 벽시계 타이머로 스텝을 갑니다. 둘째 스텝의 증거를 볼 때와, 노드 하나만 띄워 들여다볼 때 씁니다. 이때 `ros2 topic hz /clock`은 초당 49.9번을 찍었습니다. 수업의 `시뮬레이터노드.py`에는 없는 방식입니다.
- **시뮬레이션 시각.** (실행함) `simulator`가 스텝마다 `/clock`에 지금 시각을 보냅니다. 다른 노드는 파라미터 `use_sim_time`을 켜고 그 시각을 따릅니다(5장 22차시의 `b16_sim_time.py`). `use_sim_time`을 켠 노드의 1초 타이머가 시뮬레이션 시각 1.00, 2.00, 3.00초에 불리는 것을 보았습니다. episode의 제한 시간(120초)과 실제로 걸린 시간은 모두 이 시각으로 잽니다. `/clock`을 보내는 노드가 없으면 타이머가 불리지 않습니다(5장 22차시의 자주 하는 실수).
- **액션 서버의 스레드.** (설계) `arm` 노드는 액션을 실행하는 동안에도 `joint_states`를 받아야 합니다. 수업의 `이동서버.py`는 `MultiThreadedExecutor`로 돌고, 5장 22차시는 콜백 그룹을 나누지 않으면 효과가 없다고 적습니다. 이 부분은 돌려 봐야 아는 곳이고 아직 돌리지 않았습니다.
- **좌표계.** (설계) `robot_state_publisher`(6장 26차시)는 URDF가 있어야 합니다. Menagerie의 SO-101 폴더에는 MJCF만 있습니다. 1단계에서는 띄우지 않고, `world`와 `camera_top`과 `truth/<블록 이름>`만 tf2로 알립니다. 받침이 움직이는 2단계에서 다시 봅니다. 수업의 두 관절 팔로 `robot_state_publisher`를 띄우는 `b12_rsp.sh`는 컨테이너에서 원고와 같은 출력을 냈습니다(2026-12-01).

### 판정과 기록이 듣는 법

판정과 기록의 노드는 아직 설계입니다. 녹화만 실행했습니다.

- **판정.** `simulator`는 블록 다섯 개의 진짜 위치를 tf2로 알립니다. 좌표계 이름은 `truth/block_red_0`처럼 `truth/`로 시작합니다. `episode_judge`만 이 이름을 봅니다. `perception`과 `task`는 보지 않기로 합니다. 수업의 점 로봇에서 판단 노드가 `true_position`을 듣지 않는 것과 같은 약속입니다.
- `episode_judge`는 처음 받은 위치를 처음 위치로 적어 둡니다. `task`가 episode를 끝내고 `judge_episode` 서비스를 부르면, 그때의 위치로 놓인 수납장, 낙하 수, 파란 블록이 움직인 거리를 셉니다. 걸린 시간은 시뮬레이션 시각입니다. 수납장의 자리와 책상의 높이는 Scene 파일에서 읽습니다. 판정은 `src/judge.py`의 `judge_episode()`를 그대로 부릅니다.
- **기록.** `episode_judge`는 결과를 `episode_result`에 JSON 한 줄로 보냅니다. `logger`가 그 줄을 `logs/results.csv`에 한 줄로 씁니다(R-06). 노드마다 `get_logger()`로 남긴 로그는 `/rosout`으로 모이고, `logger`가 `logs/`에 JSON 한 줄씩 씁니다.
- **녹화.** (실행함) 토픽을 통째로 남기려면 `ros2 bag record`를 씁니다(5장 23차시의 `b25_record.sh`). 이 이미지에서 녹화가 됩니다. 저장 형식은 mcap입니다. `ros2/check_step3.sh`가 `/joint_states`, `/joint_command`, `/clock`을 녹화하고 세어 봅니다. 녹화가 있으면 노드 하나만 같은 입력으로 다시 돌려 볼 수 있습니다(`b26_replay.sh`). 수업의 두 스크립트도 컨테이너에서 돌았고, 5장 23차시의 슬라이드가 보여 준 숫자(메시지 262개, 가장 큰 차이 0.000과 20.927 m/s)와 같았습니다.

### launch 파일이 띄우는 것

`ros2/robo_cleaner_launch.py`입니다. 수업의 `점로봇_launch.py`와 같은 모양의 파일 하나이고, 2026-12-01에 컨테이너에서 띄웠습니다.

- 지금은 노드 둘(`simulator`, `arm`)을 띄웁니다. `arm`에는 `use_sim_time`을 켭니다. 노드가 늘면 `simulator`를 뺀 모든 노드에 켭니다. `ros2 param get`으로 보면 `/arm`은 True, `/simulator`는 False입니다.
- 인자는 `DeclareLaunchArgument`로 받습니다. 지금 있는 것은 아홉입니다. 장면 파일(`scene`), 제어 주기(`period`), 시작 키프레임(`keyframe`), `arm`이 유지할 키프레임(`hold`, 기본값은 `keyframe`과 같음), 스텝 수(`steps`, 0이면 끝없이), 혼자 가기(`free_run`), 첫 스텝 전에 기다릴 시간(`start_wait`), 자취 파일(`record`), `arm` 노드를 띄울지(`arm`)입니다. 무작위 배치의 씨앗은 아직 없습니다. 글자로 받은 인자는 수업의 `실수_인자`처럼 타입을 정해 파라미터로 넘깁니다. `ros2 launch /src/ros2/robo_cleaner_launch.py --show-args`가 인자와 기본값을 찍습니다.
- `simulator`가 끝나면 모두 끝냅니다(`on_exit=Shutdown()`. 수업과 같습니다). `task` 노드가 생기면 `task`에 겁니다.
- 노드 패키지가 빌드되어 있어야 합니다(`source /src/ros2/build_ws.sh`). `MoveArm`을 만들면 `robo_cleaner_interfaces`도 빌드되어 있어야 합니다.

### 저장소 배치

**고른 것: 수업의 방식.** 수업은 노드 파일을 장 폴더에 낱개로 두고, 컨테이너 안에서 셸 함수가 패키지를 만들어 빌드합니다. `패키지만들기.sh`의 `패키지_만들기`가 `/tmp/ws/src`에 ament_python 패키지를 만들고, 노드 파일을 복사하고, `setup.py`의 `entry_points`를 쓰고, `colcon build`를 합니다. `인터페이스패키지.sh`는 액션 타입을 ament_cmake 패키지로 빌드합니다. launch 파일은 패키지 밖의 파일을 경로로 띄웁니다(`ros2 launch /src/점로봇_launch.py`). 수업의 두 스크립트는 2026-12-01에 컨테이너에서 돌았습니다(`b18_package.sh`, `b19_action.sh`).

```text
ros2/
  nodes/                       노드 파일. 파일마다 main()이 있습니다
    simulator_node.py          있습니다
    arm_node.py                있습니다(첫 판)
    perception_node.py  task_node.py  episode_judge_node.py  logger_node.py   (예정)
  interfaces/MoveArm.action    액션 타입 (예정)
  robo_cleaner_launch.py       launch 파일. 있습니다
  build_ws.sh                  /tmp/ws에 노드 패키지를 만들어 빌드합니다. 있습니다
  check_step2.sh               둘째 스텝의 증거를 찍습니다. 있습니다
  check_step3.sh               셋째 스텝의 증거를 찍습니다. 있습니다
src/robo_cleaner/              코어. 노드와 테스트가 함께 부릅니다
  simulation.py                DeskSimulation. 있습니다
src/judge.py                   판정 함수(3일차 교안이 정한 자리)
tests/                         코어의 테스트. 이 PC와 컨테이너에서 돕니다
scripts/lockstep_replay.py     두 노드의 계산을 한 프로세스에서 합니다
.gitattributes                 셸 스크립트의 줄 끝을 LF로 둡니다
```

- 패키지 이름은 `robo_cleaner_nodes`(노드)와 `robo_cleaner_interfaces`(액션 타입)로 잡았습니다. 코어의 이름 `robo_cleaner`와 겹치지 않게 했습니다. 지금 `build_ws.sh`가 만드는 것은 `robo_cleaner_nodes` 하나입니다. `nodes/`의 `<이름>_node.py`마다 실행 이름 `<이름>`을 등록합니다. 빌드는 1초쯤 걸렸습니다.
- 수업은 계산 파일(`점로봇.py`)도 패키지 안에 복사합니다. 이 프로젝트는 코어를 복사하지 않고 `PYTHONPATH`에 `/src/src`를 더해 부릅니다. 코어가 한 벌이어야 이 PC의 테스트와 컨테이너의 노드가 같은 코드를 쓰기 때문입니다. `build_ws.sh`가 그 줄을 넣습니다. 이 방법으로 `ros2 run`과 `ros2 launch`가 모두 돌았습니다. 코어를 고친 뒤에는 다시 빌드할 필요가 없고, 노드 파일을 고친 뒤에는 `build_ws.sh`를 다시 불러야 합니다.
- 이름이 같은 폴더가 둘 있습니다. 저장소의 `src/`는 파이썬 코드의 자리이고, 작업 공간의 `/tmp/ws/src/`는 ROS 2 패키지의 자리입니다. 컨테이너는 저장소를 `/src`로 보므로 코어는 `/src/src/robo_cleaner`에 있습니다.
- `/tmp/ws`는 컨테이너를 닫으면 사라집니다(`--rm`). 띄울 때마다 `build_ws.sh`를 다시 부릅니다.
- **셸 스크립트의 줄 끝.** 줄 끝이 CRLF인 셸 스크립트는 컨테이너의 bash가 읽지 못합니다. `build_ws.sh`를 CRLF로 바꾼 사본을 부르면 `$'\r': command not found`가 나오고 빌드가 되지 않았습니다. Windows의 git은 설정에 따라 받을 때 줄 끝을 CRLF로 바꿉니다. 그래서 `.gitattributes`에 `*.sh text eol=lf`를 두었습니다.
- **남은 노드를 조심합니다.** 한 컨테이너에서 예제를 잇달아 돌리면 앞 예제의 노드가 남아 뒤 예제에 섞입니다. 수업의 `b14_launch.sh` 뒤에 `b16_static_camera.py`를 돌렸을 때 tf2의 답이 원고와 달랐고, 새 컨테이너에서 따로 돌리면 원고와 같았습니다. 확인 스크립트는 새 컨테이너에서 돌리거나, 먼저 `ros2 node list`가 비어 있는지 봅니다.

**다른 방법: 저장소 안의 colcon 작업 공간.** `ros2_ws/src/` 아래에 `package.xml`과 `setup.py`를 갖춘 패키지 폴더를 두고 커밋합니다. ROS 2 패키지를 남과 나누는 보통의 배치입니다. 고르지 않은 까닭은 셋입니다. 수업이 보여 준 방식과 다릅니다. `build/`, `install/`, `log/` 폴더가 저장소 안에 생깁니다. 관리할 파일이 늘어납니다. 노드가 늘거나 패키지를 나눠 줄 때 이 배치로 옮깁니다.

### 컨테이너에서 실행한 명령

**아래 명령은 모두 2026-12-01에 실행했습니다.** 명령마다 어느 이미지에서 돌렸는지와 이 프로젝트의 출력을 적었습니다. 수업 자료가 출력을 보여 준 명령은 그 출력과 같았는지도 적었습니다. 컨테이너는 터미널 없이(`-it` 없이) 스크립트를 넘겨 실행했습니다. 같은 날 저녁에 학습자가 `docker run -it`로 컨테이너에 들어가(3번) `python3 scripts/check_scene.py`, `bash ros2/check_step2.sh`, `bash ros2/check_step3.sh`를 한 줄씩 쳤고, 결과가 같았습니다. 확인 코드는 `5 0.5`와 PASS 37줄, 둘째 스텝은 PASS 3줄, 셋째 스텝은 PASS 12줄(한 프로세스로 다시 돌린 것의 1줄과 끝의 확인 줄 11개)이었습니다. 두 이미지는 수업의 `python-book-ros:lyrical`(기본)과 `python-book-ros:lyrical-sys`(MuJoCo 3.17.0을 얹은 것)입니다.

1. 모델 받기(Windows, 저장소 맨 위). 받은 `.menagerie/` 폴더는 컨테이너가 그대로 읽었습니다.

   ```bash
   uv run python scripts/fetch_model.py
   ```

2. 이미지 만들기(WSL의 셸, 수업 저장소의 `ros` 폴더 안). 첫 줄은 수업의 `b02_docker_run_windows.ps1`에 있는 명령을 `ros` 폴더 안에서 치는 꼴로 바꾼 것이고, 둘째 줄은 `ros/Dockerfile.sys`의 주석에 있는 명령입니다. 첫 줄은 실행하지 않았습니다. 그 이미지는 학습자가 2026-11-19에 만들어 둔 것이 있었습니다. 둘째 줄은 `ros/Dockerfile.sys`의 사본으로 실행했고 35초 걸렸습니다. 마지막 줄 가까이에 `naming to docker.io/library/python-book-ros:lyrical-sys done`이 찍혔습니다. 5장 19차시는 첫 줄이 끝날 때 `naming to ...:lyrical`이 보이면 된다고 적습니다.

   ```bash
   docker build -t python-book-ros:lyrical .
   docker build -f Dockerfile.sys -t python-book-ros:lyrical-sys .
   ```

3. 컨테이너 띄우기(WSL의 셸, robo-cleaner 저장소 맨 위). 수업의 명령에서 이미지 이름만 바꾼 것입니다. 이 PC의 Docker는 WSL 안에 있으므로 PowerShell에서는 `docker` 명령이 없습니다. `--network none`의 효과는 [env.md](env.md)에 적었습니다. 이 초안의 실행은 `-it`를 빼고 `bash <스크립트>`를 뒤에 붙인 꼴이었습니다.

   ```bash
   docker run -it --rm --network none -v "${PWD}:/src" -w /src python-book-ros:lyrical-sys
   ```

4. 환경 확인(컨테이너 안). 수업의 `b03_env_check.sh`의 네 줄입니다. `lyrical-sys`에서의 출력은 아래와 같습니다. 기본 이미지에서는 패키지 수가 199였습니다. 교재 원고 5장의 출력은 첫 세 줄이 같고 패키지 수가 197입니다.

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
   설치된 패키지 수: 200
   ```

5. Scene 읽기(컨테이너 안, `lyrical-sys`). 첫 명령은 `3.17.0 2.3.5`를 찍었습니다. 확인 코드는 종료 코드 0이었고, 첫 줄 `5 0.5`와 PASS 37줄이 이 PC의 출력과 글자까지 같았습니다. 다른 곳은 MuJoCo의 판을 찍는 마지막 줄 하나입니다([scene.md](scene.md)의 실행 결과). 기본 이미지에는 `mujoco`가 없어서 두 명령 모두 `ModuleNotFoundError`로 끝났습니다.

   ```bash
   python3 -c "import mujoco, numpy; print(mujoco.__version__, numpy.__version__)"
   python3 scripts/check_scene.py
   ```

   ```text
   MuJoCo 3.17.0, scene desk_v0.xml
   ```

6. 타입 확인(컨테이너 안, `lyrical-sys`). 수업의 `b05_interface_show.sh`와 같은 명령입니다. 네 명령 모두 답했습니다. 첫 명령이 찍은 칸은 아래와 같습니다(주석 줄은 뺐습니다). 마지막 명령은 `control_msgs`의 타입 50개를 찍었고, 기본 이미지에서는 아무것도 찍지 않았습니다. 수업의 `b05_interface_show.sh`도 돌렸습니다. `geometry_msgs/msg/PointStamped`의 칸은 교재 원고 5장과 같았고, 메시지 타입 수는 227이었습니다(원고는 172).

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

   string[] name
   float64[] position
   float64[] velocity
   float64[] effort
   ```

7. 노드 띄우기(컨테이너 안, `lyrical-sys`). 수업의 `b21_practice_check.sh`와 `b12_rsp.sh`에서 가져온 꼴입니다. launch는 터미널을 붙잡으므로 그 아래 세 줄은 둘째 터미널에서 칩니다. 이 초안의 실행에서는 launch를 뒤에서 띄우고 같은 스크립트가 세 줄을 쳤습니다. 출력은 아래와 같습니다. launch의 출력은 줄 앞에 `[simulator-1]`, `[arm-2]`처럼 프로세스 이름과 번호가 붙습니다.

   ```bash
   source /src/ros2/build_ws.sh
   ros2 launch /src/ros2/robo_cleaner_launch.py
   ros2 node list
   ros2 topic list
   ros2 topic echo --once /joint_states --field name
   ```

   ```text
   /arm
   /simulator
   /clock
   /joint_command
   /joint_states
   /parameter_events
   /rosout
   ['shoulder_pan', 'shoulder_lift', 'elbow_flex', 'wrist_flex', 'wrist_roll', 'gripper']
   ---
   ```

   두 번의 실행에서 `ros2 topic echo`는 이름 줄 앞에 메시지 하나를 놓쳤다는 알림(`A message was lost`로 시작하는 세 줄)도 찍었습니다. 록스텝이 벽시계보다 빨리 가는 동안 뒤늦게 붙었기 때문으로 봅니다.

8. 둘째 스텝의 증거(새 컨테이너, `lyrical-sys`, 10초쯤). 끝의 확인 줄 셋은 아래와 같고 종료 코드는 0이었습니다.

   ```bash
   bash /src/ros2/check_step2.sh
   ```

   ```text
   PASS the node /simulator is in the node list
   PASS joint_states carries the six joint names
   PASS the 1 s timer was called at simulated time: 1.00 2.00 3.00 
   ```

9. 셋째 스텝의 증거(새 컨테이너, `lyrical-sys`, 40초쯤). 끝의 확인 줄 열하나는 아래와 같고 종료 코드는 0이었습니다. 시계의 숫자는 실행마다 다릅니다. 8번에 이어 같은 컨테이너에서 돌려도 같은 결과였습니다.

   ```bash
   bash /src/ros2/check_step3.sh
   ```

   ```text
   PASS the simulator did 50 steps and dropped no command
   PASS joint angles of the two nodes equal the single process run: 51 rows, every digit
   PASS gripper frame after 50 steps: nodes (0.219, -0.001, 0.465), single process (0.219, -0.001, 0.465)
   PASS gripper frame moved 0.133 mm in 1 s, limit 1 mm
   PASS the recording has 51 different joint_states stamps (the start and 50 steps)
   PASS the recording has a joint_command with the stamp of each of the 50 states that were stepped from
   PASS the clock runs while both nodes are up
   PASS the clock stands still while the arm node is down
   PASS a command with an old stamp is dropped: the clock stays at 179.36 s
   PASS a command with the current stamp advances one control period: 179.36 s to 179.38 s
   PASS the clock goes on when the arm node is back
   ```

`docker run`을 또 하면 다른 컨테이너가 생깁니다. `--network none`으로 띄운 두 컨테이너는 서로의 토픽을 보지 못했습니다. 터미널을 하나 더 쓰려면 `docker ps`로 이름을 보고 `docker exec -it <이름> bash`로 같은 컨테이너에 들어갑니다(5장 19차시). `docker exec`으로 들어간 셸은 먼저 띄운 노드의 토픽을 받았습니다.

수업 코드도 사본으로 돌려 보았습니다. 이 설계가 기대는 예제들입니다.

| 수업의 예제 | 무엇을 보나 | 2026-12-01의 실행(`lyrical-sys`) |
| --- | --- | --- |
| `b16_sim_time.py` | `/clock`과 `use_sim_time` | 다섯 줄이 교재 원고 5장과 같았습니다 |
| `보충/록스텝_재현.py` | ROS 2 없이 같은 계산 | `b21_practice_check.sh`와 같은 위치를 찍었습니다 |
| `b18_package.sh`(`패키지만들기.sh`) | 패키지 만들기와 빌드 | 서른여덟 줄이 원고와 같았습니다 |
| `b19_action.sh`(`인터페이스패키지.sh`) | 액션 타입 빌드, 서버와 클라이언트 | 제목 줄 셋을 뺀 스물네 줄이 원고와 같았습니다 |
| `b20_launch.sh` | launch로 노드 넷 | 노드와 토픽, 감시 노드의 줄이 원고와 같았습니다. 발행 노드의 줄은 원고에 없습니다 |
| `b21_practice_check.sh`(`점로봇_launch.py`) | 세 노드의 록스텝 | 아홉 줄이 원고와 같았습니다 |
| `b25_record.sh`, `b26_replay.sh` | 녹화와 재생 | 원고에는 없고, 5장 23차시의 슬라이드가 보여 준 숫자와 같았습니다 |
| `b12_rsp.sh` | `robot_state_publisher` | 스물다섯 줄이 교재 원고 6장과 같았습니다 |

### 처음 세 스텝

세 스텝을 2026-12-01에 모두 실행했습니다. 스텝마다 만든 것과 증거를 적습니다.

| 스텝 | 만든 것 | 증거(2026-12-01, `lyrical-sys`) |
| --- | --- | --- |
| 1. 컨테이너가 Scene을 읽는다 | 없습니다. 위 명령 1~6을 했습니다 | `python3 scripts/check_scene.py`가 `5 0.5`와 PASS 37줄을 찍고 종료 코드가 0이었습니다. PASS 줄이 이 PC의 출력과 같았습니다. 마지막 줄만 `MuJoCo 3.17.0`으로 달랐습니다. pytest는 23 passed였고, `measure_arm.py`와 집기 시험 다섯 번도 종료 코드 0이었습니다([env.md](env.md)) |
| 2. `simulator` 노드 혼자 돈다 | 코어 `src/robo_cleaner/simulation.py`와 테스트 `tests/test_simulation.py`, `ros2/nodes/simulator_node.py`, `ros2/build_ws.sh`, `ros2/robo_cleaner_launch.py`. 명령은 받지 않고 대기 자세(`standby`)를 유지한 채 혼자 스텝을 이어 가며 `/clock`과 `joint_states`만 냅니다(`free_run:=true arm:=false`) | `ros2/check_step2.sh`의 확인 줄 셋이 모두 PASS입니다. `ros2 node list`에 `/simulator`가 보였습니다. `ros2 topic echo --once /joint_states --field name`이 관절 이름 여섯을 찍었습니다. `use_sim_time`을 켠 노드의 1초 타이머가 시뮬레이션 시각 1.00, 2.00, 3.00초에 불렸습니다 |
| 3. 록스텝으로 한 스텝씩 간다 | `ros2/nodes/arm_node.py`의 첫 판과 `scripts/lockstep_replay.py`. 액션 없이, 받은 `joint_states`마다 한 자세를 유지하는 `joint_command`를 같은 시각으로 보냅니다. 증거는 준비 자세(`ready`)에서 봅니다(`keyframe:=ready`) | `ros2/check_step3.sh`의 확인 줄 열하나가 모두 PASS입니다. `arm`을 끄면 `/clock`이 멈췄고, 다시 켜면 이어 갔습니다. 50스텝(1초) 뒤 `gripperframe`은 확인 코드의 `ready` 줄이 적는 (0.219, -0.001, 0.465)에서 0.133 mm 움직였습니다. 두 노드의 관절 각도 51줄은 코어만으로 한 프로세스에서 돌린 것과 글자까지 같았습니다. 녹화에는 `joint_states`와 `joint_command`가 51개씩 있었습니다 |

실행이 설계를 고친 곳입니다.

- **녹화의 메시지 수.** 앞 판은 `joint_command`가 50개라고 적었습니다. 실행에서는 51개였습니다. `arm`은 마지막 상태(1.00초)에도 답합니다. `simulator`는 50스텝을 마치고 끝났으므로 그 답을 쓰지 않습니다. 쓰인 명령은 50개입니다.
- **로그 함수의 이름.** 이 컨테이너의 rclpy(10.0.11)에는 로거의 `warn()`이 없고 `warning()`만 있습니다. `warn()`으로 쓴 첫 판의 `simulator`는 시각이 다른 명령을 받는 순간 `AttributeError`로 죽었습니다. 손으로 옛 시각의 명령을 보내 보고서야 드러났습니다. 수업의 `배터리구독.py`도 `warning()`을 씁니다.
- **기본 자세.** 앞 판은 `arm`이 준비 자세를 유지한다고 적었습니다. `simulator`의 시작 자세와 `arm`이 유지할 자세가 다르면 첫 스텝에 명령이 한 번에 뛰므로, `hold`의 기본값을 시작 키프레임과 같게 했습니다. 기본값으로 띄우면 둘 다 대기 자세입니다.
- **확인 스크립트.** 앞 판의 배치에는 없던 `check_step2.sh`와 `check_step3.sh`를 더했습니다. 증거를 한 명령으로 다시 얻기 위해서입니다.
- **셸 스크립트의 줄 끝과 남은 노드.** 위 "저장소 배치"에 적었습니다.

지금 증명된 것과 아직 증명되지 않은 것입니다.

- 증명된 것. 컨테이너가 Scene을 읽고 코드가 그대로 돕니다. 코어를 복사하지 않고 노드가 불러 씁니다. `simulator`가 `/clock`을 내면 다른 노드의 타이머가 그 시각을 따릅니다. 록스텝에서 명령 하나에 정확히 한 스텝을 갑니다. 옛 시각의 명령은 버려집니다. `arm`이 죽으면 시뮬레이션이 멈추고, 돌아오면 이어 갑니다. 두 노드의 결과가 한 프로세스의 결과와 같습니다. 일부러 결함 셋을 심은 사본에서는 `check_step3.sh`가 종료 코드 1을 냈습니다(각도를 10억분의 1 rad 틀리게 보내는 `arm`, 시각을 보지 않는 `simulator`, 명령을 두 번 쓰는 `simulator`).
- 증명되지 않은 것. 첫 판의 `arm`은 늘 같은 명령을 보냅니다. 움직이는 목표를 따라가는 것은 보지 않았습니다. 액션 서버와 스레드, 사진과 인식, tf2, 판정과 기록 노드, episode 종료와 여러 episode의 연속 실행, S-01부터 S-05까지의 동작은 만들지 않았습니다. 제어 주기 0.02초에서 집기가 되는지도 이 저장소의 코드로는 시험하지 않았습니다.
- 환경이 다르면 자취 파일이 같지 않습니다. "글자까지 같다"는 같은 컨테이너 안에서 두 방법을 견준 것입니다. 이 PC(Windows, MuJoCo 4.0.1)와 컨테이너(MuJoCo 4.0.1과 3.17.0)에서 `scripts/lockstep_replay.py`로 같은 50스텝을 돌려 자취를 견주었습니다. 0에 가까운 두 관절(`shoulder_pan`, `wrist_roll`)의 값이 50줄에서 달랐고, 가장 큰 차이는 5×10⁻²¹ rad였습니다. 나머지 네 관절은 세 환경에서 글자까지 같았습니다. 접촉이 있는 집기 시험에서는 환경에 따라 마지막 위치가 1~5 mm 달랐습니다([env.md](env.md)).

그다음은 `MoveArm` 액션, `perception`, `task`, 판정과 기록의 순서입니다. 스텝마다 코어를 이 PC에서 먼저 시험하고 노드로 감쌉니다.

### 정하지 못한 것

- 컨테이너의 MuJoCo. 수업 저장소의 `ros/Dockerfile.sys`는 `mujoco==3.17.0`을 깝니다. 이 저장소의 `pyproject.toml`은 4.0.1 이상입니다. 두 판 모두 컨테이너에서 돌려 보았습니다. 결과와 권고는 [env.md](env.md)의 "ROS 2 환경" 절에 있고, 정하는 것은 학습자입니다.
- 사진의 크기와 인코딩, `Detection3DArray`의 어느 칸에 무엇을 넣을지.
- "잡았는지"의 문턱(집게 관절의 위치와 힘).
- 관절 명령의 속도 한계(S-02).
- 무작위 배치를 누가 하는지. 지금은 `simulator`가 씨앗을 받아 하는 것으로 잡았습니다.
- 여러 episode를 잇달아 돌리는 방법. episode마다 launch를 다시 띄우는 것이 가장 단순합니다.
- 록스텝을 실제 시간에 맞출지. 지금은 벽시계보다 25~34배 빨리 갑니다.

## D08 안전 개념

양식은 4일차 교안 7쪽의 표입니다. 번호(S-01 등)와 "관련 R" 열은 모범 저장소 monitor-arm-class-submission을 따랐습니다. 이 표는 시뮬레이션 episode의 정지와 기록 규칙입니다. 실물 로봇의 안전 기능은 이 표로 정해지지 않습니다. "맡는 노드" 열은 ROS 2 설계의 자리입니다. 다섯 줄 모두 아직 만들지 않았습니다.

| 번호 | 하면 안 되는 일 | 감지 방법 | 막는 동작 | 맡는 노드 | 관련 R |
| --- | --- | --- | --- | --- | --- |
| S-01 | 손끝이 작업 영역 밖으로 나감 | 목표를 받을 때 검사, 매 주기 손끝 위치 검사 | 목표 거절. 움직이는 중이면 즉시 정지, 집게는 쥔 채 유지 | `arm` | R-05 |
| S-02 | 물건을 든 채 빠르게 움직임 | 한 주기에 바뀌는 관절 명령의 크기 검사 | 이동 속도 제한 | `arm` | R-02 |
| S-03 | 명령이 끊겨도 계속 움직임 | 0.5초(잠정) 안에 새 명령이 없음(watchdog) | 지금 자세에서 멈춤 | `simulator` | R-05 |
| S-04 | 사진이 이상하거나 episode가 시간 한도를 넘김 | 깊이 값이 오지 않음, episode 경과 시간 120초 초과 | 대기 자세에서 멈추고 까닭을 기록 | `task` | R-03 |
| S-05 | 정리 규칙에 없는 물건을 밂 | episode가 끝날 때 처음 위치와 비교(5 mm) | 기록. 다음 설계에서 그 물건 둘레를 피하는 길을 넣음 | `episode_judge` | R-07 |

S-01과 S-02는 예시문 A의 두 줄을, S-03은 예시문 B의 watchdog 줄을, S-04는 교재 원고 21.1절의 감시견을 가져온 것입니다. 0.5초는 교안의 예시 값입니다.

- S-02의 한계 값은 정하지 않았습니다. 명령을 한 번에 바꾸면 이 모델의 관절은 초당 276~317도까지 돕니다([platform.md](platform.md) 3절). 집기 시험은 구간마다 0.8~1.5초를 썼습니다.
- S-03은 록스텝에서 뜻이 조금 달라집니다. 명령이 오지 않으면 시뮬레이션이 가지 않으므로, 지금 자세에서 멈추는 것은 저절로 지켜집니다. 이것은 실행에서 보았습니다. `arm`을 끄면 시계가 멈췄습니다. 남는 문제는 episode가 끝나지 않는 것입니다. 그래서 `simulator`는 벽시계로 0.5초마다 지금 상태를 다시 알리고, 그래도 2초(잠정) 동안 지금 시각의 명령이 없으면 까닭을 기록하고 episode를 끝냅니다. 다시 알리는 것까지 만들었고, 2초 뒤에 끝내는 것은 아직 만들지 않았습니다. 실물로 옮기면 이 줄은 드라이버 노드의 일이 됩니다. 명령이 끊기면 드라이버가 그 자세에서 멈춰야 합니다.

## 뒤 단계를 막지 않으려고 고른 것

- 물건 위치는 월드 좌표계 기준으로 주고받습니다. 바퀴를 달면 팔 받침이 움직이므로, 받침 기준 위치는 tf2로 바꿉니다(6장 27차시).
- 상태 기계는 손끝 목표만 보내고 관절 각도를 모릅니다. 팔이 바뀌어도 `task` 노드는 그대로 둘 수 있습니다. 교재 원고 21.8절도 인지와 판단은 그대로 쓴다고 적습니다.
- 이동 바닥의 자리는 속도 명령 `cmd_vel`(`geometry_msgs/msg/TwistStamped`, v m/s, ω rad/s)로 남겨 두었습니다. 5장 23차시의 점 로봇이 쓰는 토픽이고, 예시문 B의 인터페이스 표와 같은 형식입니다.
- 바퀴를 달면 안전 개념에 예시문 C의 줄을 더합니다. 팔을 편 채 이동하지 않고, 이동 명령 전에 팔이 접혔는지 확인합니다.
- 실물 SO-101로 옮길 때는 `simulator` 자리에 서보 드라이버 노드를 끼우고 `use_sim_time`을 끕니다. 교재 원고 21.8절은 관절 각도의 영점과 방향을 보정으로 맞춰야 한다고 적습니다.
