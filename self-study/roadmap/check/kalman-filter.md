# kalman-filter 확인 기록

2026-12-29에 썼습니다. Robotics Roadmap의 강의 `kalman-filter`(커밋 `5dc3c08`)에서 8장 페이지의 「더 알아보기」에 넣은 부분의 말을 하나씩 근거에 대어 본 기록입니다. 옮긴 글은 `lessons/kalman-filter.md`이고, 계산은 `check/kalman-filter.py`가 다시 합니다.

판정: 맞음 38, 고침 7, 뺌 8, 확인 못 함 0

- 맞음: 계산이나 근거와 같습니다. "더함"은 강의에 없는 말을 우리가 소스에서 읽거나 계산해 넣은 것입니다.
- 고침: 조건이 빠졌거나, 지금 판과 다르거나, 이 페이지의 약속에 맞게 바꾸었습니다.
- 뺌: 본문이나 사이트의 다른 페이지에 있거나 이 페이지에 필요 없습니다.

근거의 "소스"는 `cra-ros-pkg/robot_localization`의 태그 3.11.0(커밋 3641ead)입니다. rosdistro의 `lyrical/distribution.yaml`이 이 판(3.11.0-1)을 가리키고, 2026-12-29에 `lyrical-devel`의 끝도 같은 커밋이었습니다.

## 1. 강의의 말과 판정

| 번호 | 강의의 말 | 근거와 자리 | 판정 | 옮긴 글에서 |
| --- | --- | --- | --- | --- |
| 1 | `ekf_node`는 EKF, `ukf_node`는 UKF를 실행하는 node이다 | `doc/state_estimation_nodes.rst`, `src/ekf_node.cpp`, `src/ukf_node.cpp` | 맞음 | `` `ukf_node`는 UKF로 `` |
| 2 | 상태는 위치 3, 자세 3, 속도 3, 회전 속도 3, 가속도 3의 15개이다 | `include/robot_localization/filter_common.hpp`의 `StateMembers` | 맞음 | `상태(state)는 15개입니다` |
| 3 | 센서 여럿을 하나의 추정으로 합치는 일을 sensor fusion이라고 한다 | `doc/index.rst` | 맞음 | `여러 센서의 측정을 하나의 추정으로` |
| 4 | 기본값으로 1초에 30번 `odometry/filtered`와 TF를 낸다 (더함) | `src/ros_filter.cpp` 145, 159, 268~270행 | 맞음 (더함) | `1초에 30번` |
| 5 | 예측은 속도와 가속도가 그대로라는 모델이고, 옆으로도 움직인다고 본다 (더함) | `src/ekf.cpp` 260~300행, 문서의 "omnidirectional motion model" | 맞음 (더함) | `그대로 이어진다"로 예측하고` |
| 6 | 5차시의 EKF는 오도메트리를 예측의 입력으로 쓴다 (더함) | `robotics/en/08-kalman/ekf_tools.py`의 `run_ekf`, 8장 8.8절 | 맞음 (더함) | `예측의 입력 \(u\)로 썼습니다` |
| 7 | 바퀴가 위치와 속도를 함께 주면 속도를 넣는다 | `doc/preparing_sensor_data.rst`의 Odometry 1번, `doc/configuring_robot_localization.rst` | 맞음 | `같은 오차를 두 번 세어 과신합니다` |
| 8 | 방향과 각속도를 함께 주면 방향을 넣으라고 권한다 | 센서 준비 문서는 그렇게 적었지만, 설정 문서는 바퀴의 값이 한 곳에서 나왔으면 속도만 넣으라고 적음. 둘을 함께 적고 뒤쪽을 따름. Nav2의 예도 속도만 넣음 | 고침 | `두 문서가 다르게 권합니다` |
| 9 | 0인 vy를 넣는 것이 좋다 (더함) | 설정 문서의 "Fusing Unmeasured Variables" 2번. 계산: 옆쪽 σ 625m가 33m로 | 맞음 (더함) | `0이라는 측정으로` |
| 10 | `two_d_mode`는 Z, roll, pitch와 그 속도, 가속도를 0으로 둔다 | `forceTwoD`(624~672행): 일곱 칸을 분산 1e-6인 0으로 모든 측정에 넣음 | 맞음 | `0으로 잰 것처럼` |
| 11 | 끄면 분산만 더해져 불확실성이 끝없이 커진다 | 패키지의 Ekf 클래스를 돌림: 60초에 σz 825m | 맞음 (이 일곱 칸을 아무도 재지 않을 때) | `825m였습니다` |
| 12 | 공분산은 메시지에 적힌 값이고 이것이 R이다 | `src/ros_filter.cpp` 2871~2924행, 메시지 정의 `PoseWithCovariance.msg` | 맞음 | `메시지에 적은 공분산을 노드가 그대로` |
| 13 | 숫자 36개의 자리: 0, 7, 35번 (더함) | `PoseWithCovariance.msg`와 `TwistWithCovariance.msg`(common_interfaces의 `lyrical`)의 row-major와 순서 | 맞음 (더함) | `35번이 요의 분산` |
| 14 | 분산이 0이면 1e-9로 바꾼다 (더함) | `src/ekf.cpp` 145~152행. 센서 준비 문서는 1e-6이라고 적어 코드와 다름 | 맞음 (더함) | `분산을 1e-9로 바꿉니다` |
| 15 | `diff_drive_controller`의 공분산 기본값은 모두 0이고 출발값은 0.001과 0.01이다 (더함) | ros2_controllers 6.11.1의 `diff_drive_controller_parameter.yaml` 80~91행, `diff_drive_controller.cpp` 526~527행 | 맞음 (더함) | `공분산의 기본값이 모두 0이고` |
| 16 | 바퀴의 분산이 0이고 바퀴가 자이로만큼 자주 오면 자이로를 거의 무시한다 (더함) | 계산 `fuse_settings.py`와 패키지의 Ekf 클래스: 5초에 3.00rad(1초에 100번), 2.59rad(10번). 첫 글은 조건 없이 "무시된다"고 적었음(5절) | 맞음 (더함, 조건을 붙임) | `2.59rad에 그칩니다` |
| 17 | IMU의 첫 숫자가 -1이면 쓰지 않는다 (더함) | `sensor_msgs/Imu.msg`, `src/ros_filter.cpp` 824, 859, 886행 | 맞음 (더함) | `첫 숫자가 -1이면` |
| 18 | 무시하고 싶은 값은 공분산을 크게 하는 대신 설정에서 끈다 | 센서 준비 문서의 Common errors | 맞음 | `공분산에 아주 큰 수를 적어` |
| 19 | `print_diagnostics`의 0 경고는 속도에는 나오지 않는다 (더함) | `copyCovariance` 2900행이 `update_vector[i]`를 보고(2884행은 `offset + i`), 속도의 update vector는 앞의 여섯 칸이 0(1531~1535행). 실행해 보지는 않음 | 맞음 (더함) | `3.11.0에서는 위치와 방향만 봅니다` |
| 20 | 예시의 Q 1과 R 2는 step마다 더하는 값이다 | 이 노드의 Q는 1초의 값이라 Δt를 곱해 더함(`src/ekf.cpp` 435~436행) | 고침 | `1초에 더하는 값이라` |
| 21 | Q의 기본값과 60초 뒤의 σ 1.73m, 109° (더함) | `src/filter_base.cpp` 110~125행. 계산. Ekf 클래스도 1.737m와 1.913rad | 맞음 (더함) | `곧 109°입니다` |
| 22 | 값을 정하는 출발점은 데이터시트의 noise나 세워 둔 채 잰 분산이다 | R의 말로만 맞음. Q는 달려 봐야 앎. 10m를 열 번 달리는 방법과 조건을 더함(4,000번 뽑아 확인) | 고침 | `출발값은 달려 보고 정합니다` |
| 23 | Q를 키우거나 R을 줄이면 빨리 따라간다 | 본문 2차시와 5차시에 있음 | 뺌 | `없음:매끄럽지만` |
| 24 | 예측과 측정의 차이가 문턱을 넘으면 버리는 것을 gating이라고 하고 rejection threshold로 정한다 | 기본값은 끔(`numeric_limits<double>::max()`). 거리의 단위와 이름을 더함: `src/filter_base.cpp` 429~449행이 제곱해서 견줌 | 고침 | `센서마다 문턱(threshold)을` |
| 25 | 문턱은 5차시의 NIS의 제곱근이고 √13.8 = 3.7이다 (더함) | 계산 | 맞음 (더함) | `\sqrt{13.8} = 3.7` |
| 26 | IMU의 회전 속도 문턱은 `imuN_twist_rejection_threshold`이다 (더함) | `src/ros_filter.cpp` 1900~1904행과 `params/ekf.yaml`. 노드 문서는 `imuN_angular_velocity_rejection_threshold`라고 적어 코드와 다름 | 맞음 (더함) | `` `imu0_twist_rejection_threshold` `` |
| 27 | filter 둘을 함께 실행하는 구성을 권한다 | 문서는 튀는 절대 위치를 넣을 때의 말임. AMCL이나 slam_toolbox가 있으면 둘째 노드가 필요 없음 | 고침 | `노드 하나만 더하면 됩니다` |
| 28 | odom 쪽은 매끄럽고 map 쪽은 튈 수 있다 | `params/ekf.yaml`의 설명, REP 105 | 맞음 | `로봇이 튑니다` |
| 29 | `world_frame`이 map이면 map에서 본 odom을 낸다 (더함) | `src/ros_filter.cpp` 2480~2528행 | 맞음 (더함) | `` `world_frame: map`으로 두고 `` |
| 30 | `diff_drive_controller`도 odom의 TF를 내니 하나를 끈다 (더함) | 같은 yaml 104~107행(`enable_odom_tf` 기본값 true), 센서 준비 문서의 Transforms | 맞음 (더함) | `` `enable_odom_tf`를 `false`로 `` |
| 31 | `differential`은 차이를 속도로 바꾸고 `relative`는 첫 값을 뺀다 (더함) | 노드 문서, `src/ros_filter.cpp` 3434~3570행 | 맞음 (더함) | `속도로 바꾸지는 않습니다` |
| 32 | `differential`의 속도 분산은 (R1 + R2)Δt라서 독립인 잡음이면 32배 과신한다 (더함) | `src/ros_filter.cpp` 3528~3529행. 계산: 1.41과 0.045m/s | 맞음 (더함) | `32배 과신입니다` |
| 33 | IMU 혼자서는 위치를 낼 수 없다 | `derivatives`의 두 번 쌓기로 옮김 | 뺌 | `없음:18m` |
| 34 | GPS가 끊겨도 예측만으로 이어 가고 분산이 커진다 | 계산 `sensor_faults.py`: 0.07m와 0.08m | 고침 (3차시의 필터와 숫자로 바꿈) | `꺼진 센서는 필터가 압니다` |
| 35 | 모두 끊기면 마지막 속도로 계속 간다 (더함) | 계산: 40초에 오차 7.5m. 노드도 같음: `src/ros_filter.cpp` 1005~1038행, Ekf 클래스 | 맞음 (더함) | `추정은 계속 달립니다` |
| 36 | 하나뿐인 위치 센서의 치우침은 σ와 NIS에 남지 않는다 (더함) | 계산: 오차 0.49m, σ 0.03m, NIS 17에서 1로. 다른 잡음 300벌도 같음 | 맞음 (더함) | `NIS는 처음 2초 동안 17` |
| 37 | outlier를 거르면 추정이 끌려가지 않는다 | 한 번 튀는 값의 말임. 계속 어긋난 값은 문턱 3이라도 몇 개가 통과해 0.39m까지 감 | 고침 | `오차는 0.39m로 조금만 줄지만` |
| 38 | 멈춘 바퀴 값은 표지가 있어도 2m 넘게 틀리게 한다 (더함) | 계산: 2.20m, NIS 370. 다른 잡음 300벌도 2.2m | 맞음 (더함) | `추정은 2m 넘게 앞서갑니다` |
| 39 | `sensor_timeout`은 센서마다 보지 않는다 (더함) | `src/ros_filter.cpp` 1005~1022행: 측정이 하나도 없을 때 마지막 측정의 시각만 봄 | 맞음 (더함) | `모든 센서를 통틀어` |
| 40 | 3.11.0의 `ekf_node`는 lifecycle node이고 스스로 켜지지 않는다 (더함) | `src/ekf_node.cpp`의 `main`(전환을 부르지 않음), `src/ros_filter.cpp` 194행과 251행(발행과 타이머는 `on_activate`에서), `doc/lifecycle_support.rst` | 맞음 (더함) | `아무 오류 없이 기다리기만` |
| 41 | 패키지의 launch 파일은 스스로 켠다 (더함) | `launch/ekf.launch.py`의 `autostart` 기본값 true, launch_ros `lyrical`의 `lifecycle_node.py`. `lifecycle_support.rst`의 끝은 Lyrical부터 기본값이 false가 된다고 적었지만 3.11.0의 파일은 true임 | 맞음 (더함) | `` `ekf.launch.py`는 이 둘을 알아서 `` |
| 42 | 반시계 방향으로 돌면 yaw가 커지고, 평평한 IMU는 +z로 9.81을 잰다 | REP 103, 센서 준비 문서. 왼쪽을 든 때와 앞을 숙인 때도 회전 행렬로 계산 | 맞음 (중력을 스스로 빼는 IMU면 0이라는 조건을 더함) | `+9.8m/s² 근처` |
| 43 | 부호가 하나만 뒤집혀도 오류 없이 틀린 추정이 나온다 | 코드에 부호를 보는 검사가 없음. 전원과 순서를 더함 | 맞음 | `부호가 뒤집혀도` |
| 44 | 바퀴와 IMU의 frame을 URDF에서 읽어 돌려 쓴다 (더함) | 센서 준비 문서의 IMU, `prepareTwist` | 맞음 (더함) | `노드가 돌려서 씁니다` |
| 45 | 옛 이름 `ekf_localization_node`가 문서에 보인다 | 문서에 있음. 3.11.0에서 띄우는 이름만 적음 | 뺌 | `없음:ekf_localization_node` |
| 46 | GPS는 참값에서 몇 m씩 틀리고 순간적으로 튄다 | 수업의 로봇에 없음. GPS는 `navsat_transform_node`가 먼저 바꾼다는 말만 남김(Nav2의 안내서) | 뺌 | `없음:몇 m씩` |
| 47 | 위치와 분산, 예측과 보정, gain의 표, 정상 gain의 식 | 8장 2차시 | 뺌 | `없음:0.73` |
| 48 | 행렬의 다섯 식 | 8장 3차시 | 뺌 | `없음:F\mathbf` |
| 49 | EKF와 UKF의 뜻, 봉우리 둘 | 8장 4차시 | 뺌 | `없음:봉우리` |
| 50 | 1960년의 논문과 Apollo 11 | 이 페이지에서 기대는 것이 없음. 확인하지 않고 뺌 | 뺌 | `없음:Apollo` |
| 51 | IMU의 공분산이 모두 0이면 "모른다"는 뜻인데 노드는 1e-9로 바꿔 믿는다 (더함) | `sensor_msgs/Imu.msg`의 설명, `src/ros_filter.cpp` 859행(-1만 봄)과 `src/ekf.cpp` 145행 | 맞음 (더함) | `그 0도 1e-9로 바꿔` |
| 52 | 패키지의 launch 파일은 예시 설정만 읽는다 (더함) | `launch/ekf.launch.py`의 `parameters`가 패키지의 `params/ekf.yaml`로 고정됨 | 맞음 (더함) | `자기 패키지로 복사해` |
| 53 | 시험할 때 제어기가 쓰는 엔코더는 끄지 않는다 (더함) | 속도를 되먹임하는 제어기는 잰 속도가 0에 멈추면 오차가 남아 명령을 키움(12장의 적분 항). 바퀴로 돌려 보지는 않음 | 맞음 (더함) | `엔코더 자체는 끄지 않습니다` |

## 2. 읽고 돌린 것

- robot_localization 3.11.0: `doc/`의 `index`, `preparing_sensor_data`, `configuring_robot_localization`, `state_estimation_nodes`, `lifecycle_support`를 끝까지, `params/ekf.yaml`, `launch/ekf.launch.py`, `src/ekf.cpp`와 `src/filter_base.cpp` 전체, `src/ros_filter.cpp`는 위에 적은 자리.
- 그 판의 `Ekf` 클래스를 ROS 없이 컴파일해 곧게 달리는 일곱 경우와 도는 네 경우를 돌렸습니다(`check/kalman-filter-ekf.sh`, 결과 `check/kalman-filter-ekf.txt`). 시각과 각도와 메시지 머리의 세 헤더만 작은 대역으로 바꾸었고, 계산하는 파일은 그대로입니다. 본문의 `fuse_settings.py`와 σ가 0.02% 안에서 같습니다.
- ros2_controllers 6.11.1(Lyrical에 풀린 판)의 `diff_drive_controller`, common_interfaces와 launch_ros와 ros2cli의 `lyrical` 가지, REP 103.
- Nav2의 안내서 `setup_robot_localization.md`(커밋 10bda9d, 2026-12-16)를 끝까지. launch 예가 보통의 `Node`입니다.
- 돌리지 않은 것: ROS 2, 노드 전체, 토픽과 TF, 실제 로봇. 19번과 40번은 소스에서 읽은 것입니다. 본문의 머리에도 적었습니다.
- Tim Babb의 글은 주소가 열리는지만 보았습니다. 글의 사실은 여기서 오지 않았습니다.

## 3. 그림

- 강의의 그림 넷은 쓰지 않았습니다. `kf-fusion`은 GPS가 `odom` 쪽 필터로 바로 들어가는 것처럼 보이고, 나머지 셋은 본문에 있는 내용입니다.
- `fusion-node.svg`와 `faults.svg`는 새로 그렸습니다(`check/kalman-filter-figures.py`). `faults.svg`는 `sensor_faults.py`의 `run`을 불러 씨앗 0의 결과를 그립니다.

## 4. 문서와 코드가 다른 곳 (3.11.0)

- 0인 분산: 문서는 1e-6, 코드는 1e-9.
- 회전 속도의 문턱 이름: 문서는 `imuN_angular_velocity_rejection_threshold`, 코드는 `imuN_twist_rejection_threshold`.
- 설정 문서의 "we set two_d_mode to false" 한 곳은 뜻으로 보아 true입니다.
- `lifecycle_support.rst`의 마지막 문장과 launch 파일의 `autostart` 기본값.

## 5. 글을 쓰지 않은 쪽의 확인 (2026-12-29)

- 본문의 수를 모두 새 코드로 다시 계산했습니다. 상태 15개의 EKF를 `src/ekf.cpp`의 식에서 따로 써서 σ 다섯 줄과 z의 825m가 같고, 고장 여섯 가지는 다른 잡음 400벌로 다시 돌려 결론이 같습니다(문턱 3일 때 0.42m, 나머지는 본문과 0.02m 안).
- 1번, 4번, 7번부터 19번, 21번, 24번부터 32번, 39번부터 41번을 3.11.0(3641ead), ros2_controllers 6.11.1, launch_ros와 common_interfaces와 ros2cli의 `lyrical`에서 다시 읽었습니다. 모두 맞습니다.
- 고친 것: 바퀴의 분산이 0일 때 "자이로가 무시된다"는 말. 첫 프로그램의 조건(바퀴 1초에 10번, 자이로 100번)에서는 바퀴 값이 온 순간만 0.600이고, 5초 동안 쌓인 요는 자이로에 가까운 2.59rad입니다. 프로그램이 요를 찍게 바꾸고 1초에 100번인 경우를 더했습니다. `diff_drive_controller` 6.11.1은 `publish_rate`가 없어져 제어 주기마다 보냅니다(`doc/release_notes.rst`).
- 더한 것: 51번부터 53번.
