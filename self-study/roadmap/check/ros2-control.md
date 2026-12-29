# ros2-control 확인 기록

2026-12-29에 썼습니다. Robotics Roadmap의 강의 `ros2-control`(커밋 `5dc3c08`)이 한 말을 하나씩 근거에 대어 본 기록입니다. 옮긴 글은 `lessons/ros2-control.md`이고 7장 페이지의 「더 알아보기」에 들어갑니다. 계산은 `check/ros2-control.py`가 다시 합니다.

판정: 맞음 53, 고침 9, 뺌 7, 확인 못 함 0

- 맞음: 근거나 계산과 같습니다. 옮기면서 말을 좁혔거나 조건을 붙였으면 괄호에 적었습니다. "더함"은 강의에 없는 말을 우리가 근거를 찾아 넣은 것입니다.
- 고침: 근거와 달라서 고쳐 썼습니다. 많은 것이 강의가 Jazzy를 설명하고 수업은 Lyrical을 쓰기 때문입니다.
- 뺌: 이 페이지에 필요 없거나 다른 자리에 이미 있어 옮기지 않았습니다.
- 확인 못 함: 없습니다.

**판.** rosdistro의 `lyrical/distribution.yaml`은 ros2_control, ros2_controllers, realtime_tools의 소스로 master 가지를 가리킵니다. 확인은 Lyrical에 풀린 판의 꼬리표에서 했습니다: ros2_control 6.14.0(bbfe8872, 2026-11-26), ros2_controllers 6.11.1(2a0623e6, 2026-12-05). `feetech_ros2_driver`는 lyrical의 목록에 소스로만 있고 바이너리 판은 없습니다.

**돌려 보지 않은 것.** ROS 2, MoveIt 2, 실제 서보는 돌리지 않았습니다. 드라이버가 토크를 켜고 끄는 때는 코드를 읽어 안 것입니다. 서보의 펌웨어가 토크를 켤 때 목표를 스스로 맞추는지는 알아내지 못했으므로, 글은 "움직일 수 있습니다"라고 적습니다.

표의 마지막 칸은 옮긴 글에 있어야 하는 말과 수입니다. `test_roadmap.py`가 맞음과 고침의 줄마다 찾습니다. 뺌의 줄에서 `없음:` 뒤의 말은 옮긴 글에 없어야 합니다.

## 1. 강의의 말과 판정

### 머리, 계획과 모터 사이

| 번호 | 강의의 말 | 근거와 자리 | 판정 | 옮긴 글에서 |
| --- | --- | --- | --- | --- |
| 1 | 0.1초 간격이면 4초 궤적은 점 41개이고, 500Hz면 명령 2000번이다 | 계산. MoveIt 2 `default_response_adapter_params.yaml`의 `resample_dt` 0.1. 예를 controller manager의 기본값 100Hz로 바꿈 | 맞음 (100Hz, 400번으로 바꿈) | `4 ÷ 0.1 + 1 = 41` `명령은 400번 나가야` |
| 2 | UR 드라이버는 UR5e를 500Hz로 제어한다 | UR 드라이버 lyrical 가지 31b3681, `config/ur5e_update_rate.yaml`: 맞는 말임. 수업의 팔이 아니라서 옮기지 않음 | 뺌 | `없음:UR5e` |
| 3 | 제어기와 하드웨어 인터페이스는 둘 다 플러그인이라 제어기는 그대로 쓴다 | control.ros.org 가지 lyrical 7dad7a0, `getting_started.rst`의 Architecture | 맞음 | `로봇마다 하드웨어 인터페이스만 바꿔 끼웁니다` |
| 4 | 그림 rc-stack: write와 read가 제어기와 하드웨어 인터페이스 사이의 화살표다 | `ros2_control_node.cpp`의 고리, `getting_started.rst`: 제어기가 자리에 적는 때는 update이고, read와 write는 하드웨어와 로봇 사이임. 화살표의 이름을 옮김 | 고침 | `하드웨어는 write에서 그 값을 서보에 보냅니다` |
| 5 | Lyrical에 들어 있는 판 (더함) | ros/rosdistro의 `lyrical/distribution.yaml`(2026-12-28): ros2_control 6.14.0-1, ros2_controllers 6.11.1-1, 소스 가지는 둘 다 master | 맞음 (더함) | `ros2_control 6.14.0과 ros2_controllers 6.11.1` |
| 6 | 수업의 두 드라이버도 같은 액션을 열고, 점 사이를 스스로 채운다 (더함) | 교안 field4 6, 10, 49쪽. 강의 저장소 9c1ec82 `src/24-ros2-system`의 두 드라이버: `np.interp`, 액션 이름이 같음. 교안 makeup 30쪽 | 맞음 (더함) | `둘 다 파이썬으로 짠 노드이고` |

### controller manager

| 번호 | 강의의 말 | 근거와 자리 | 판정 | 옮긴 글에서 |
| --- | --- | --- | --- | --- |
| 7 | `update_rate`의 기본값은 100Hz이고, 한 바퀴는 read, update, write다 | ros2_control 6.14.0 `controller_manager_parameters.yaml` 2~10행, `ros2_control_node.cpp`의 고리 | 맞음 | `기본값은 100Hz입니다` |
| 8 | 제어기의 상태는 unconfigured, inactive, active이고 active만 돌린다, `spawner`가 전환을 해 준다 | ros2_control 6.14.0 `controller_manager/doc/userdoc.rst` | 맞음 | `active인 제어기만 부릅니다` |
| 9 | 실행 중에 `/controller_manager/switch_controller`로 켜고 끈다 | ros2_control 6.14.0 `ros2controlcli/doc/userdoc.rst`: 명령줄 도구를 적음 | 맞음 (명령으로 바꿈) | `switch_controllers --deactivate arm_controller` |
| 10 | 500Hz에 200Hz를 주면 간격이 일정하지 않다는 경고가 나온다 | ros2_control 6.14.0 `controller_interface_base.cpp` 222~246행, `release_notes.rst`(#2828): 가까운 값으로 바꿈. `std::round(2.5)`는 3, 500 / 3의 몫은 166 | 고침 | `3바퀴마다 부르고` `166Hz로 바꿨다고` |
| 11 | 확인 문제: 1000Hz에 300Hz면 3ms와 4ms가 섞인다 | 위와 같음. 문제를 100Hz와 40Hz로 새로 씀 | 고침 | `33Hz로 불립니다` |
| 12 | overrun이면 밀린 주기를 건너뛴다, 500Hz에서 5ms에 끝나면 6ms에 다시 시작한다 | ros2_control 6.14.0 `sleeping_policies.cpp`의 `sleep_for_periodic_cycle`, 계산. 예를 100Hz와 25ms로 바꿈 | 맞음 | `건너뛰고 30ms에 다시 돕니다` |
| 13 | 고리의 스레드는 executor와 따로다 | `ros2_control_node.cpp`. 맞는 말이나 7장에 스레드를 가르는 설명이 필요하지 않음 | 뺌 | `없음:executor` |

### 자리와 claim

| 번호 | 강의의 말 | 근거와 자리 | 판정 | 옮긴 글에서 |
| --- | --- | --- | --- | --- |
| 14 | 표준 종류는 position, velocity, acceleration, effort이고 effort는 토크나 힘이다 | ros2_control 6.14.0 `hardware_interface_type_values.hpp`. 단위는 common_interfaces lyrical의 `JointState.msg`(rad나 m, N·m나 N) | 맞음 | `도는 관절에서는 토크(torque, N·m)` |
| 15 | command interface 하나는 한 제어기만 차지한다, state interface는 함께 읽는다 | ros2_control 6.14.0 `controller_manager.cpp` 2755~2759행 "already claimed", `ros2_control_demos` b8af6e2 예제 7의 글 | 맞음 | `자리 하나는 한 제어기만 차지할 수 있습니다` |
| 16 | 쓰지 않은 command interface의 처음 값은 NaN이다 | ros2_control 6.14.0 `hardware_interface_types_userdoc.rst`의 Data Types | 맞음 | `숫자 대신 NaN이 들어 있습니다` |
| 17 | 감속비 50의 예와 `transmission_interface` | 계산은 맞음. 7장은 눈금과 rad를 이미 다룸 | 뺌 | `없음:transmission` |

### URDF의 태그

| 번호 | 강의의 말 | 근거와 자리 | 판정 | 옮긴 글에서 |
| --- | --- | --- | --- | --- |
| 18 | 태그마다 적는 내용과 system, actuator, sensor의 차이 | `getting_started.rst`의 Hardware Components | 맞음 (STS3215의 예로 바꿈) | `통신선 하나로 여러 관절을 다루면 system` |
| 19 | `robot_description` 토픽으로 URDF를 받는다, 태그의 관절은 URDF에 있어야 한다 | ros2_control 6.14.0 `controller_manager/doc/userdoc.rst`의 Subscribers | 맞음 | `한 글자까지 같아야 합니다` |
| 20 | plugin 한 줄로 실제 팔, mock, Gazebo, MuJoCo를 바꾼다 | mock_components 문서, gz_ros2_control 4f32520 `doc/index.rst` 106행, mujoco_ros2_control 5b9e5e9 `doc/index.rst` 70행, feetech_ros2_driver f329033의 플러그인 설명 파일 | 맞음 (실제 팔을 STS 서보의 드라이버로 바꿈. 이름과 함께 그 플러그인의 설정도 바뀐다고 고쳐 적음) | `feetech_ros2_driver는 Feetech의 STS 서보를 다루는` |
| 21 | 명령의 한계는 기본으로 꺼져 있어 잘리지 않는다 | Jazzy의 말임. ros2_control 6.14.0 `controller_manager_parameters.yaml` 12~17행: `enforce_command_limits`의 기본값 true. Kilted도 true, Jazzy는 false | 고침 | `Lyrical에서는 기본값으로 지켜집니다` `Jazzy에서는 기본값이 false라서` |
| 22 | 범위는 URDF의 한계와 min, max 가운데 좁은 쪽이고, 속도 한계도 쓴다 (더함) | ros2_control 6.14.0 `component_parser.cpp` 929~953행, `joint_limits_helpers.cpp` 106~139행, `controller_manager.cpp` 3650행(write 앞) | 맞음 (더함) | `가운데 좁은 쪽입니다` |
| 23 | UR의 드라이버는 이 보호를 꺼 둔다 (더함) | UR 드라이버 31b3681 `ur_controllers.yaml`: `enforce_command_limits: false`와 까닭을 적은 주석 | 맞음 (더함) | `Universal Robots의 Lyrical용 드라이버가 그렇습니다` |
| 24 | 켜진 한계는 로그에 나온다 (더함) | ros2_control 6.14.0 `joint_limiting.rst`의 로그 예 | 맞음 (더함) | `has position limits: true` |

### 하드웨어 인터페이스

| 번호 | 강의의 말 | 근거와 자리 | 판정 | 옮긴 글에서 |
| --- | --- | --- | --- | --- |
| 25 | 함수마다 불리는 때와 할 일 | ros2_control 6.14.0 `writing_new_hardware_component.rst`, `lifecycle_of_a_hardware_component.rst`. `on_deactivate`를 더함 | 맞음 | `통신을 엽니다. 이때부터 상태를 읽을 수 있습니다` |
| 26 | read가 로봇의 packet을 기다려 박자를 맞춘다 | 같은 판의 `hardware_synchronization.expect_blocking_read_write`. 스스로 박자를 보내는 팔에만 필요함 | 뺌 | `없음:blocking` |
| 27 | STS 드라이버는 불러오는 순간 토크를 켠다 (더함, 안전) | feetech_ros2_driver f329033 `src/feetech_ros2_driver.cpp`: `on_init` → `configure_joints_` 253행 `set_torque(..., true)`. 그 앞에 목표를 맞추는 줄이 없음 | 맞음 (더함) | `불러오는 순간 토크가 켜집니다` |
| 28 | 한가운데가 2048이고 영점과 범위를 띄울 때마다 EEPROM에 쓴다 (더함, 안전) | feetech_ros2_driver f329033 `common.hpp` 25행, `doc/user.md`의 `homing_offset`, `configure_joints_` | 맞음 (더함) | `한가운데가 2048입니다` `2048을 뺀 수입니다` |
| 29 | 끄면 모든 토크가 꺼진다, Ctrl+C에서는 꺼지지 않는다 (더함, 안전) | feetech_ros2_driver f329033 `on_deactivate` 371행부터. ros2_control 6.14.0 `controller_manager.cpp` 768~787행, `hardware_component.cpp` 140~163행: 끝낼 때는 `on_shutdown`만 부르고, 이 드라이버에는 그 함수가 없음. 실물로 확인하지 않음 | 맞음 (더함) | `끄면 팔이 떨어집니다` `팔의 힘이 빠진 것은 아닙니다` |
| 30 | 응답 하나를 잃으면 제어기가 꺼지고 하드웨어가 unconfigured가 된다 (더함, 안전) | feetech_ros2_driver f329033 `serial_port.hpp`의 `timeout_` 5ms, `sync_read`에 재시도 없음. ros2_control 6.14.0 `controller_manager.cpp` 3352~3375행, `hardware_component.cpp` 227~254행. rclcpp_lifecycle lyrical의 `on_error` 기본값은 SUCCESS | 맞음 (더함) | `재시도가 없습니다` |
| 31 | 30도는 드라이버에서 2389, 7장의 코드에서 2388이다 (더함) | 계산. `common.hpp` 37~41행 `static_cast<int>`(소수점 아래를 버림) | 맞음 (더함) | `그래서 2389를 보냅니다` |

### joint_trajectory_controller와 보간

| 번호 | 강의의 말 | 근거와 자리 | 판정 | 옮긴 글에서 |
| --- | --- | --- | --- | --- |
| 32 | 궤적은 액션이나 토픽으로 받고, 액션만 결과를 알린다 | ros2_controllers 6.11.1 `joint_trajectory_controller/doc/userdoc.rst` | 맞음 | `이때는 결과를 알려 주지 않습니다` |
| 33 | position이면 그대로 쓰고, velocity나 effort만이면 PID를 쓰며 이득의 기본값은 0이다 | 같은 문서의 Hardware interface types, `joint_trajectory_controller_parameters.yaml`의 `gains` | 맞음 | `이득(gain)의 기본값은 모두 0이라서` |
| 34 | 위치만이면 직선, 속도까지면 3차, 가속도까지면 5차 곡선이다 | ros2_controllers 6.11.1 `doc/trajectory.rst`, `src/trajectory.cpp` 434~525행 | 맞음 | `위치만 적은 점은 권하지 않습니다` |
| 35 | 세 점의 예: 0.5에서 0.1rad/s, 500Hz에서 -200rad/s², 3차에서는 -1.8에서 -0.6rad/s² | 계산: 네 조건의 연립 방정식으로 다시 풂. 그림의 곡선도 점마다 견줌 | 맞음 (100Hz의 -40을 앞에 둠) | `(0.1 - 0.5) ÷ 0.01 = -40` `-1.8에서 -0.6rad/s²` |
| 36 | 이런 가속도는 팔에 충격을 주거나 오차를 키운다 | 팔에 따라 다름. 조건을 붙임 | 맞음 (말을 좁힘) | `팔이 덜컹거릴 수 있습니다` |
| 37 | MoveIt 2의 궤적에는 속도와 가속도가 있어 5차로 채운다 | moveit2 93e077c `robot_trajectory.cpp` 335행, `ompl_planning.yaml`의 `AddTimeOptimalParameterization` | 맞음 (기본 설정이라는 조건을 붙임) | `MoveIt 2의 기본 설정은 속도와 가속도까지` |
| 38 | 새 목표가 오면 하던 궤적을 버리고 새 것을 따른다, 앞의 목표는 abort다 | ros2_controllers 6.11.1 `allow_trajectory_replacement`의 기본값 true, `doc/trajectory.rst`의 Trajectory Replacement: 버리지 않고 이어 줌. Jazzy에는 이 설정이 없음 | 고침 | `새 길로 속도가 끊기지 않게 이어 줍니다` |
| 39 | 위치만 적힌 행동 덩어리를 부드럽게 바꾸는 설정이 있다 (더함) | 같은 판의 `positions_upsampling`(#2491): 토픽만, 기본값 false | 맞음 (더함) | `positions_upsampling` |
| 40 | 두 시각을 샘플링하고, 명령은 다음 주기의 목표다 | ros2_controllers 6.11.1 `joint_trajectory_controller.cpp` 367~377행. 코드 `tolerances.py`에만 씀 | 맞음 | `the target of the next cycle` |

### 허용 오차

| 번호 | 강의의 말 | 근거와 자리 | 판정 | 옮긴 글에서 |
| --- | --- | --- | --- | --- |
| 41 | 위치 허용 오차의 기본값은 0이고, 0은 검사하지 않는다는 뜻이다 | ros2_controllers 6.11.1 `tolerances.hpp`의 `check_state_tolerance_per_joint`, 설정 파일 255~264행 | 맞음 | `0은 조금도 봐주지 않는다는 말처럼 보이지만` |
| 42 | `goal_time`의 기본값은 0이고 무한히 기다린다 | Jazzy의 말임. ros2_controllers 6.11.1 설정 파일 238~246행과 `doc/migration.rst`: 기본값 10.0, 0은 기다리지 않음, 음수는 끝없이 기다림(#2592, 6.10.0부터). 그림의 글도 고침 | 고침 | `끝없이 기다리게 하려면 음수를 적습니다` |
| 43 | goal이 0이어도 속도가 0.01rad/s 이하여야 성공이다 | ros2_controllers 6.11.1 `compute_error_for_joint` 1650~1655행: command interface가 position뿐이면 속도의 오차를 계산하지 않음. master의 e87d984d(2026-12-21, #2849)가 고침. Jazzy도 92ce7ec9에서 고침 | 고침 | `이 속도를 보지 않는 결함이 있습니다` |
| 44 | 4.2초에 성공, 2.6초에 PATH_TOLERANCE_VIOLATED, 4.5초까지 못 들어오면 GOAL_TOLERANCE_VIOLATED | `joint_trajectory_controller.cpp` 409~558행의 순서. 그림의 점을 잼 | 맞음 (오류 번호 -4, -5는 뺌) | `4.2초에 0.02rad 안으로 들어와 성공합니다` |
| 45 | 목표에 담긴 값: 양수면 그 값, 0이면 설정의 값, -1이면 검사하지 않는다 | `tolerances.hpp`의 `resolve_tolerance_source`. 교안 field4 8쪽과 강의 저장소의 작업 노드가 0.05rad를 이렇게 보냄 | 맞음 (수업의 예와 함께) | `-1이면 검사하지 않습니다` |
| 46 | 기본값이면 벽에 막혀도 성공으로 끝난다 (더함) | `code/ros2-control/tolerances.py`를 돌림. 고리와 검사만 흉내 낸 모형이고 JTC를 돌린 것은 아님 | 맞음 (더함) | `약 11도 떨어져 있습니다` |
| 47 | speed scaling과 teach pendant | UR의 팔에만 있음 | 뺌 | `없음:teach pendant` |

### 다른 제어기와 MoveIt 2

| 번호 | 강의의 말 | 근거와 자리 | 판정 | 옮긴 글에서 |
| --- | --- | --- | --- | --- |
| 48 | joint_state_broadcaster는 `/joint_states`와 `/dynamic_joint_states`를 낸다 | ros2_controllers 6.11.1 `doc/release_notes.rst`: `dynamic_joint_states`는 없어짐(#2187) | 고침 | `Lyrical에서는 없어졌습니다` |
| 49 | forward_command_controller는 채우지 않고 그대로 넘긴다, 20Hz로 보내면 500Hz에서 25주기 같은 명령이다 | ros2_controllers 6.11.1 `forward_command_controller/doc/userdoc.rst`, 계산. 100Hz로 바꿔 5주기 | 맞음 | `같은 명령이 다섯 바퀴 이어지다가` |
| 50 | 그리퍼가 막히면 기본값에서 실패다, `allow_stalling`을 켜면 성공이다 | ros2_controllers 6.11.1 `gripper_action_controller_impl.hpp` 251~264행. 시간과 속도의 기본값은 뺌 | 맞음 (줄임) | `allow_stalling을 true로 둡니다` |
| 51 | MoveIt 2와 이름, 액션, 관절 목록이 맞아야 한다 | moveit_resources 3.2.1 `panda_moveit_config`의 두 설정 파일 | 맞음 | `두 쪽의 설정 파일에서 세 가지가 같아야 합니다` |
| 52 | 시작점 0.01rad, 시간 1.1배와 0.5초: 4초면 4.9초 | moveit2 93e077c `trajectory_execution_manager.cpp` 53~58, 112~118, 1531행, 계산 | 맞음 | `4 × 1.1 + 0.5 = 4.9` |
| 53 | `goal_time`이 MoveIt 2의 여유보다 길면 MoveIt 2가 먼저 포기한다 (더함) | 위의 두 기본값: 10초와 4초 궤적의 여유 0.9초 | 맞음 (더함) | `MoveIt 2가 먼저 포기했습니다` |

### 실시간

| 번호 | 강의의 말 | 근거와 자리 | 판정 | 옮긴 글에서 |
| --- | --- | --- | --- | --- |
| 54 | 일반 커널 13,197μs, 실시간 커널 110μs, 한 시간의 cyclictest | Gutiérrez 등 2018(arXiv 1808.10821) III절: "worst-case latencies: no-rt: 13197 µs, rt-normal/rt-affinities: 110 µs". ARMv7 2코어, 커널 4.9.30 | 맞음 | `13,197μs` `13바퀴를 놓치고` |
| 55 | `thread_priority` 50, `lock_memory`는 실시간 커널에서 true, 권한은 `realtime` 그룹 | ros2_control 6.14.0 `ros2_control_node.cpp`, `controller_manager/doc/userdoc.rst`의 Determinism(컨테이너의 옵션도) | 맞음 (접은 상자로 줄임) | `--cap-add=sys_nice` |
| 56 | 고리 안에서 하지 않을 일 셋 | ros2_documentation 642f074 `Real-Time-Programming.rst`: pagefault, 메모리 할당과 해제, 끝없이 막는 동기화. 셋째 일(publish)을 문서의 말로 바꿈 | 고침 | `디스크로 밀려난 메모리를 다시 읽어 오는 일` |
| 57 | 서보 여섯이면 한 바퀴에 130바이트, 1.3ms다 (더함) | 계산. feetech_ros2_driver f329033 `communication_protocol.hpp`의 `sync_read`(4바이트)와 `sync_write_position`(7바이트) | 맞음 (더함) | `1,000,000bps면 1.3ms입니다` |
| 58 | Franka의 1kHz 시간 한계와 오류 | Franka의 팔을 쓰지 않음 | 뺌 | `없음:communication_constraints_violation` |

### mock, 시뮬레이터, 실제 팔

| 번호 | 강의의 말 | 근거와 자리 | 판정 | 옮긴 글에서 |
| --- | --- | --- | --- | --- |
| 59 | mock은 쓴 명령을 다음 read에서 그대로 돌려준다, 연결만 확인할 수 있다 | ros2_control 6.14.0 `generic_system.cpp`의 `read`, `mock_components_userdoc.rst` | 맞음 | `mock은 늦지도 않고 틀리지도 않습니다` |
| 60 | `position_state_following_offset`, `disable_commands` | `mock_components_userdoc.rst`. `calculate_dynamics`는 뺌 | 맞음 | `상태가 명령보다 늘 0.1만큼 어긋나게` |
| 61 | gz_ros2_control의 이득과 시간 상수 | 수업은 MuJoCo를 씀. 1차 지연은 7.7절에 있음. 그림 rc-gz-gain도 뺌 | 뺌 | `없음:position_proportional_gain` |
| 62 | MuJoCo는 `mujoco_model`과 그 패키지의 `ros2_control_node`, `use_sim_time`을 쓴다 | mujoco_ros2_control 5b9e5e9 `doc/index.rst` 66~97행. rosdistro lyrical에 0.1.5 | 맞음 | `mujoco_model에 MJCF 파일을 적고` |
| 63 | 실제 팔을 켜기 전의 순서 열둘 (더함, 안전) | 교안 hw2 43, 68, 73, 74쪽(목표 맞추기, 읽기 먼저, 5도만, 받치고 풀기, 전원)과 위 21~24번, 27~30번. JTC가 켜질 때 버티는 것은 ros2_controllers 6.11.1 `on_activate` 1215~1244행. 실물로 해 보지 않음 | 맞음 (더함) | `위 드라이버는 띄우는 순간 토크를 켜기 때문입니다` `움직이면 전원을 끊습니다` |

### 확인하면서 더한 말

| 번호 | 글의 말 | 근거와 자리 | 판정 | 옮긴 글에서 |
| --- | --- | --- | --- | --- |
| 64 | 잰 각도가 범위를 0.0087rad보다 많이 벗어나 있으면 제어기가 켜진 뒤 바로 꺼진다 (더함, 안전) | ros2_control 6.14.0 `joint_limits_helpers.cpp`의 `verify_actual_position_within_limits`(예외를 던짐), `joint_limits_helpers.hpp` 31행의 0.0087, `loaned_command_interface.hpp`의 `set_value`가 부르는 `set_limited_value`, `controller_manager.cpp`의 `update`가 예외를 잡아 제어기를 끔(`handle_exceptions`의 기본값 true) | 맞음 (더함) | `Joint position is out of bounds` `첫 명령을 쓰다가 오류로 꺼집니다` |
| 65 | 켤 때의 읽기가 실패하면 첫 명령이 0rad가 된다 (더함, 안전) | feetech_ros2_driver f329033 `on_activate`: `read`의 결과를 버리고 `hw_positions_ = state_hw_positions_`. 그 배열의 처음 값은 `export_state_interfaces`의 0.0 | 맞음 (더함) | `이 읽기가 실패했는지는 확인하지 않습니다` |
| 66 | inactive에서 다시 active로 올려도 토크는 켜지지 않고, 다시 띄우면 서보마다 토크가 꺼졌다 켜진다 (더함, 안전) | 같은 커밋: 토크를 켜는 줄은 `configure_joints_`에만 있고, 그 앞에서 `disable_torque`를 부름 | 맞음 (더함) | `다시 active로 올려도 힘은 돌아오지 않습니다` `토크가 잠깐 꺼졌다가 켜지므로` |
| 67 | 기본 설정에서는 뜨면서 active까지 올린다 (더함) | ros2_control 6.14.0 `controller_manager.cpp` 966~1040행, `controller_manager_parameters.yaml`의 `hardware_components_initial_state` | 맞음 (더함) | `불러오기, 설정, 켜기까지 이어서 합니다` |
| 68 | JTC는 관절이 빠진 궤적을 받지 않는다 (더함) | ros2_controllers 6.11.1 `allow_partial_joints_goal`의 기본값 false, `joint_trajectory_controller.cpp` 1994~2003행 | 맞음 (더함) | `관절이 빠진 궤적을 받지 않습니다` |
| 69 | 켜고 끄는 명령 다섯 줄. 제어기를 먼저 끄고 하드웨어를 내린다 (더함) | ros2_control 6.14.0 `controller_manager/doc/userdoc.rst`의 spawner, `ros2controlcli`의 `switch_controllers.py`와 `set_hardware_component_state.py`. `set_hardware_component_state_srv_cb`는 제어기를 끄지 않음 | 맞음 (더함) | `ros2 control set_hardware_component_state so101 inactive` |

## 2. 다시 확인한 것 (글을 쓰지 않은 쪽, 2026-12-29)

- 수는 다른 코드(SciPy의 에르미트 곡선, 서보의 닫힌 식)로 모두 다시 셌고 같았습니다. 두 프로그램의 출력도 같습니다. `trajectory`를 0.02로 두면 0.29초에 멈추는 것도 확인했습니다.
- 고침 9개는 모두 풀린 판의 꼬리표에서 코드나 문서를 다시 열어 보았습니다. Jazzy의 두 기본값은 jazzy 가지에서 보았습니다. 모두 맞습니다.
- 드라이버의 소스 파일과 안내서를 끝까지 읽었습니다. 27~31번이 맞고, 65번과 66번을 더했습니다.
- 고친 것: 바꾸는 것이 "플러그인의 이름 한 줄"뿐이라는 말(뒤의 MuJoCo 설명과 어긋났음), 정책이 언제나 위치만 낸다는 말, 끝낼 때의 순서, 설명 없이 나온 제어기의 이름 셋. 그림 `rc-jitter`는 늦은 바퀴 뒤의 박자가 0.2ms씩 밀려 있어 제 박자로 옮겼고, `rc-urdf-tag`는 글꼴의 합자 때문에 `-1.0`이 화살표처럼 보여 합자를 껐습니다.
- 확인하지 못한 것: ROS 2와 실제 서보에서 돌려 본 것은 여전히 없습니다. 64~66번도 코드를 읽어 안 것입니다.
