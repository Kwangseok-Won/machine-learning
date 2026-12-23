# HB Robotics Knowledge Base 연결표

만든 때: 2026-12-10T13:47+09:00 (kb:map 단계가 고르고 check:ours 단계가 고쳤습니다). 기계가 읽는 판은 같은 폴더의 `links.json`입니다. KB 글의 제목은 KB에 적힌 영어 그대로 두었습니다.

## 고른 기준

- 읽는 단계 넷(read:nav-a, read:nav-b, read:hw, read:sw)이 낸 후보 257쌍(우리 절 64곳)과, KB가 다루는 주제의 절을 살폈습니다.
- 우리 절은 노트에서 그 절만 읽고, KB 글은 로컬 사본으로 처음부터 끝까지 읽고 정했습니다.
- KB 글이 같은 내용을 더 깊이 설명하거나, 실제 로봇에서 하는 법을 보여 주거나, 실무의 다음 걸음일 때만 걸었습니다. 같은 낱말만 겹치는 글은 걸지 않았습니다.
- 한 절에는 많아야 셋을 걸었고, 한 쪽에서 KB 글 하나는 가장 맞는 절 하나에만 걸었습니다. 2단계와 3단계 절을 먼저 골랐습니다.
- KB 글이 다른 설정을 전제로 하면 "주의"에 적었습니다. KB는 ROS 2 Jazzy, Nav2를 쓰는 이동 로봇, Gazebo를 주로 다루고, 이 과정은 ROS 2 Lyrical, 팔, MuJoCo를 씁니다.
- KB에는 팔의 기구학, PID 제어, 사람 자세 추정, 팔의 경로 계획을 다루는 글이 없습니다. 그래서 3장(day2)은 읽을 차례가 비어 있고, 10장, 12장, 13장의 읽을 차례는 이웃한 실무 글을 모았습니다.
- 깊이 모호성 그림 풀이(depth)에는 걸 글이 없습니다. 사진 한 장의 깊이 모호성을 다루는 KB 글이 없습니다.
- 동적 창(DWA) 그림 풀이(dwa)의 링크 셋과 읽을 차례는 실행 dwa의 site:join 단계가 2026-12-10에 더했습니다. 그 쪽의 1절, 5절, 6절과 KB 글 넷을 끝까지 읽고 골랐습니다.
- 1장과 2장 페이지(ch1, ch2)의 링크 아홉과 읽을 차례, 13.3절의 링크 둘, 11장 12/11 보충 12교시의 링크 둘은 실행 codex-1214의 site:join 단계가 2026-12-22에 더했습니다. 그 절들과 KB 글을 끝까지 읽고 골랐습니다.
- 이유와 주의는 우리 말로 쓴 요약입니다. KB의 문장을 옮기지 않았습니다.

## 한눈에

| 쪽 | 링크 | 링크가 있는 절 | 읽을 차례 |
| --- | ---: | ---: | ---: |
| 1장 로봇과 피드백 제어 (`ch1`) | 4 | 3 | 4 |
| 2장 좌표계와 회전 (`ch2`) | 5 | 3 | 6 |
| 손끝과 관절 사이 (`day2`) | 1 | 1 | 0 |
| 4장 MuJoCo 입문 (`ch4`) | 4 | 3 | 5 |
| 5장 ROS 2 기초 (`ch5`) | 14 | 5 | 8 |
| 6장 URDF와 시각화 (`ch6`) | 10 | 4 | 8 |
| 7장 하드웨어: 서보, 센서, 직렬 통신 (`ch7`) | 10 | 5 | 8 |
| 8장 센서와 칼만 필터: 흔들리는 숫자에서 진짜 값 찾기 (`ch8`) | 8 | 5 | 8 |
| 9장 로봇 비전: 카메라로 세상을 재기 (`ch9`) | 7 | 3 | 8 |
| 10장 사람 자세와 동작 추정: 로봇이 사람을 읽는 법 (`ch10`) | 2 | 2 | 3 |
| 11장 SLAM 입문: 지도를 그리며 내 위치 찾기 (`ch11`) | 19 | 15 | 8 |
| 12장 PID 제어: 목표를 따라가는 가장 오래된 지혜 (`ch12`) | 3 | 3 | 5 |
| 13장 경로 계획: 부딪히지 않는 길 찾기 (`ch13`) | 11 | 8 | 8 |
| 동적 창(DWA) 그림 풀이 (`dwa`) | 3 | 3 | 4 |
| 팀프로젝트 따라잡기 (`team`) | 12 | 4 | 8 |
| 합계 | 113 | 67 | 91 |

## 1장 로봇과 피드백 제어 (`ch1`)

### 절마다 바깥 참고

- **센서와 액추에이터** (`ch1#sensor`)
  - [Calibration Workflows for Mobile Robots](https://wimblerobotics.github.io/hardware/calibration-workflows-for-mobile-robots/): 이 절의 치우침처럼 평균으로 없어지지 않는 오차를 로봇에서 어떤 차례로 보정하는지 보여 줍니다. 장착, 센서 하나하나, 센서 사이를 차례로 맞춘 뒤에 필터와 제어기를 조정하라고 권합니다.
    - 주의: 글은 카메라, 바퀴, IMU를 단 이동 로봇을 다룹니다.
- **제어 주기를 늘리면 어떻게 됩니까?** (`ch1#period`)
  - [Nav2 Controller Frequency and Timing](https://wimblerobotics.github.io/navigation/nav2-controller-frequency-and-timing/): 제어 주기를 실제 로봇에서 고르는 요령입니다. 설정한 값을 믿기보다 실제로 도는 주기와 지연을 재고, 부하가 걸려도 지킬 수 있는 주기를 쓰라고 권합니다.
    - 주의: 글은 이동 로봇의 Nav2 제어기를 다룹니다.
- **장애물 앞에서 멈춘 이유** (`ch1#avoidance`)
  - [Hardware Watchdogs and Heartbeats](https://wimblerobotics.github.io/hardware/hardware-watchdogs-and-heartbeats/): 확인 문제의 감시견(watchdog)을 실제 하드웨어에 둘 때의 요령입니다. 시간 제한을 설계로 분명히 정하고, 프로세스를 끄고 통신을 끊어 보며 시험하라고 권합니다.
  - [Collision Monitor and Safety Polygons](https://wimblerobotics.github.io/navigation/collision-monitor-and-safety-polygons/): 길을 찾는 일과 따로, 나쁜 속도 명령이 바퀴에 닿기 전에 막는 마지막 소프트웨어 층을 소개합니다. 로봇의 모양과 멈춤 거리로 멈출 구역과 늦출 구역을 정합니다.
    - 주의: 글은 Nav2의 Collision Monitor를 다룹니다.

### 읽을 차례

1. [Calibration Workflows for Mobile Robots](https://wimblerobotics.github.io/hardware/calibration-workflows-for-mobile-robots/): 2차시의 치우침과 보정을 로봇 전체의 작업 차례로 넓혀 줍니다.
2. [Nav2 Controller Frequency and Timing](https://wimblerobotics.github.io/navigation/nav2-controller-frequency-and-timing/): 글은 Nav2의 제어기를 다루지만, 2차시의 제어 주기를 실제로 재고 고르는 요령은 같습니다.
3. [Hardware Watchdogs and Heartbeats](https://wimblerobotics.github.io/hardware/hardware-watchdogs-and-heartbeats/): 3차시 확인 문제의 감시견을 신호 주기와 시간 제한의 설계로 정리하고, 실제로 끊어 보며 시험하라고 권합니다.
4. [Collision Monitor and Safety Polygons](https://wimblerobotics.github.io/navigation/collision-monitor-and-safety-polygons/): 3차시의 장애물 회피 다음으로, 부딪히기 전에 멈추는 일을 따로 맡는 층을 보여 줍니다.

## 2장 좌표계와 회전 (`ch2`)

### 절마다 바깥 참고

- **로봇의 정면을 바꿔 보기** (`ch2#cup`)
  - [URDF as a Frame Translation System](https://wimblerobotics.github.io/foundations/urdf-as-a-frame-translation-system/): 같은 컵을 방과 로봇의 좌표계로 적는 이 절처럼, 센서마다 제 좌표계로 잰 값을 한 좌표계에서 읽게 하는 것이 URDF의 더 큰 쓸모라고 설명합니다.
    - 주의: 글의 예는 바퀴 두 개인 이동 로봇입니다.
- **카메라에서 방까지 좌표계 연결하기** (`ch2#transform`)
  - [TF2 Transforms and Lookups in Practice](https://wimblerobotics.github.io/foundations/tf2-transforms-and-lookups/): 손으로 곱하던 변환을 ROS 2에서 보내고 찾아 쓸 때의 규칙입니다. 고정된 장착은 정적 변환으로 보내고, 변환 하나는 노드 하나만 내고, 이상하면 도구로 좌표계 나무부터 살피라고 권합니다.
  - [Sensor Frame Mounting and Extrinsics](https://wimblerobotics.github.io/navigation/sensor-frame-mounting-and-extrinsics/): T_robot_camera처럼 센서를 단 자리와 각도가 조금만 틀려도 지도와 장애물의 위치가 함께 어긋난다는 점과, 실제로 잰 장착을 적고 화면으로 확인하는 요령을 줍니다.
- **자이로 치우침과 드리프트** (`ch2#gyro`)
  - [IMU Integration for Mobile Robots](https://wimblerobotics.github.io/navigation/imu-integration-for-mobile-robots/): 이 절의 드리프트처럼 IMU는 홀로 믿을 값이 못 되므로, 바퀴 오도메트리 같은 다른 센서와 섞어 쓰라고 권합니다. 어느 출력을 믿을지 먼저 정하는 요령도 있습니다.
  - [IMU Driver Configuration](https://wimblerobotics.github.io/navigation/imu-driver-configuration/): 멈춘 IMU의 원래 값부터 보며 축과 부호를 확인하라고 권합니다. 잘못 설정된 IMU는 뚜렷한 고장보다 눈에 잘 띄지 않는 드리프트로 나타난다고 짚습니다.

### 읽을 차례

1. [URDF as a Frame Translation System](https://wimblerobotics.github.io/foundations/urdf-as-a-frame-translation-system/): 글의 예는 바퀴 두 개인 이동 로봇이지만, 4차시처럼 같은 물체를 여러 좌표계로 적는 일에서 URDF의 쓸모를 찾습니다.
2. [TF2 Transforms and Lookups in Practice](https://wimblerobotics.github.io/foundations/tf2-transforms-and-lookups/): 5차시에 손으로 곱한 변환을 ROS 2에서 보내고 찾아 쓰는 규칙을 정리합니다.
3. [Coordinate Frames, REP 105, and Navigation](https://wimblerobotics.github.io/foundations/coordinate-frames-rep-105-and-navigation/): 5차시의 변환 사슬을 로봇 전체로 넓혀, map, odom, base_link의 약속과 변환 하나에 발행자 하나라는 규칙을 정리합니다.
4. [Sensor Frame Mounting and Extrinsics](https://wimblerobotics.github.io/navigation/sensor-frame-mounting-and-extrinsics/): 5차시의 카메라처럼 로봇 몸에 단 센서의 자리와 각도가 조금 틀리면 무엇이 어긋나는지 짚습니다.
5. [IMU Driver Configuration](https://wimblerobotics.github.io/navigation/imu-driver-configuration/): 5차시의 자이로를 실제로 붙일 때 멈춘 값부터 보며 축과 부호를 확인하라고 권합니다.
6. [IMU Integration for Mobile Robots](https://wimblerobotics.github.io/navigation/imu-integration-for-mobile-robots/): 5차시의 드리프트 때문에 IMU를 다른 센서와 섞어 쓰는 까닭과 요령으로 이어집니다.

## 손끝과 관절 사이 (`day2`)

### 절마다 바깥 참고

- **3.8 관절 한계와 여유 자유도** (`day2#s38`)
  - [Joint Types and Limits in URDF](https://wimblerobotics.github.io/hardware/joint-types-and-limits-in-urdf/): 3.8에서 clip으로 지킨 관절 한계를 로봇 설명 파일(URDF)에 실제 기구에 맞게 적어야 하는 이유와 확인 요령을 짧게 정리합니다.

### 읽을 차례

KB에는 이 장의 순기구학, 역기구학, 야코비안, 특이점을 다루는 글이 없어서 읽을 차례를 두지 않았고, 3.8의 관절 한계에 맞는 글 하나만 절 끝에 걸었습니다.

## 4장 MuJoCo 입문 (`ch4`)

### 절마다 바깥 참고

- **16차시 모터로 관절을 움직인다** (`ch4#s16`)
  - [Motor Controller Interfaces](https://wimblerobotics.github.io/hardware/motor-controller-interfaces/): 16차시의 motor, position, velocity처럼 실제 모터 제어기도 위치, 속도, 힘 가운데 어떤 명령을 받을지 먼저 정해야 한다는 점과, 실제 하중에서 포화를 확인하고 고장 상태를 위쪽 소프트웨어에 보이게 하라는 요령을 줍니다.
- **17차시 센서, 접촉, timestep** (`ch4#s17`)
  - [Physics Tuning in Gazebo](https://wimblerobotics.github.io/devops/physics-tuning-in-gazebo/): 17차시처럼 시뮬레이션의 움직임이 이상할 때 제어 코드보다 물리 모델을 먼저 의심해 볼 까닭과, 물리 설정을 무엇에 맞춰 조정할지를 짧게 정리합니다.
    - 주의: Gazebo 기준 글이지만 원칙은 이 장의 MuJoCo에도 그대로 쓸 수 있습니다.
  - [Simulated Sensors in Gazebo](https://wimblerobotics.github.io/devops/simulated-sensors-in-gazebo/): 시뮬레이터 센서는 이상적인 값을 주므로, 시험할 질문에 맞춰 잡음과 지연을 넣고 실물과 견주어야 한다는 점을 정리합니다.
    - 주의: Gazebo 기준 글이지만 원칙은 MuJoCo의 센서에도 같습니다.
- **18차시 팔을 조립해 상자를 민다** (`ch4#s18`)
  - [World Building for Gazebo](https://wimblerobotics.github.io/devops/world-building-for-gazebo/): 18차시처럼 장면을 시험할 행동에 맞춰 단순하게 짓고, 장면마다 무엇을 확인하려는지 적고, 코드처럼 버전을 관리하라는 요령을 줍니다.
    - 주의: Gazebo 기준 글이지만 요령은 MuJoCo의 장면 파일에도 같습니다.

### 읽을 차례

1. [Motor Controller Interfaces](https://wimblerobotics.github.io/hardware/motor-controller-interfaces/): 16차시의 세 액추에이터처럼 실제 모터 제어기도 위치, 속도, 힘 가운데 명령의 뜻을 먼저 정한다는 점을 보여 줍니다.
2. [Physics Tuning in Gazebo](https://wimblerobotics.github.io/devops/physics-tuning-in-gazebo/): Gazebo 기준 글이지만 17차시의 접촉, 마찰, timestep이 서로 얽힌다는 점을 시뮬레이터 일반의 조정 원칙으로 정리합니다.
3. [Simulated Sensors in Gazebo](https://wimblerobotics.github.io/devops/simulated-sensors-in-gazebo/): 17차시의 센서 값이 이상적이라는 점을 짚고, 시험할 질문에 맞춰 잡음과 지연을 넣으라고 권합니다.
4. [World Building for Gazebo](https://wimblerobotics.github.io/devops/world-building-for-gazebo/): 18차시처럼 장면을 시험 목적에 맞춰 단순하게 짓고 버전을 관리하라는 요령을 줍니다.
5. [Simulation Testing Workflows](https://wimblerobotics.github.io/devops/simulation-testing-workflows/): 장면과 기대 결과를 묶어 되풀이할 수 있는 시험으로 만드는 다음 걸음을 정리합니다.

## 5장 ROS 2 기초 (`ch5`)

### 절마다 바깥 참고

- **19차시 왜 나누나, 그리고 첫 번째 노드** (`ch5#s19`)
  - [Docker for ROS 2 Development](https://wimblerobotics.github.io/devops/docker-for-ros2-development/): 5.1처럼 Docker로 ROS 2를 띄울 때 장치, 화면, DDS 네트워크를 컨테이너 밖과 어떻게 이을지 미리 정해야 한다는 점을 정리합니다.
  - [ROS 2 Multi-Machine Networking and Discovery](https://wimblerobotics.github.io/devops/ros2-multi-machine-networking-and-discovery/): 5.1의 DDS와 ROS_DOMAIN_ID를 여러 컴퓨터로 넓힐 때 무엇부터 확인하는지 알려 줍니다.
    - 주의: 글은 ROS 2 Jazzy와 라즈베리파이 같은 로봇 컴퓨터를 예로 듭니다.
  - [Writing rclpy Nodes in ROS 2](https://wimblerobotics.github.io/software/writing-rclpy-nodes/): 5.2의 첫 노드 다음으로, 클래스 노드의 시작과 정리, spin과 실행기 선택, 파이썬 GIL의 한계를 짧게 정리합니다.
- **20차시 토픽, 발행하고 구독하기** (`ch5#s20`)
  - [ROS 2 Topics and Pub-Sub Patterns](https://wimblerobotics.github.io/foundations/ros2-topics-and-pub-sub-patterns/): 타이머로 발행하기, 노드 시계로 도장 찍기, 구독 핸들 붙잡아 두기, ros2 topic 도구로 점검하기 같은 토픽의 실무 요령을 모았습니다.
  - [Custom ROS 2 Interfaces](https://wimblerobotics.github.io/software/custom-ros2-interfaces/): 5.3에서 본 표준 메시지로 충분한 때와 직접 메시지를 만들 때를 가르는 기준, 인터페이스 패키지를 따로 두는 이유를 줍니다.
- **21차시 QoS, 서비스, 파라미터** (`ch5#s21`)
  - [QoS Profiles and Compatibility in ROS 2](https://wimblerobotics.github.io/foundations/qos-profiles-and-compatibility/): 5.4의 신뢰성, 지속성, 깊이를 다시 정리하고, 구독 쪽이 더 요구하면 아무것도 받지 못한다는 비대칭과 ros2 topic info --verbose 점검을 강조합니다.
  - [ROS 2 Services Without Deadlocks](https://wimblerobotics.github.io/software/ros2-services-without-deadlocks/): 5.5의 교착과 같은 결론(call_async, 콜백 그룹)을 서비스 설계 요령과 함께 정리합니다.
  - [Parameter Handling and Runtime Reconfiguration in ROS 2](https://wimblerobotics.github.io/software/parameter-handling-and-runtime-reconfiguration/): 5.6처럼 파라미터를 선언하고 값을 검사하는 일을 더 넓혀, YAML 파일과 실행 중 변경을 다룰 때의 주의점을 줍니다.
- **22차시 시간, 패키지, 액션** (`ch5#s22`)
  - [Executors, Callback Groups, and Concurrency in ROS 2](https://wimblerobotics.github.io/software/executors-callback-groups-and-concurrency/): 5.7 실험처럼 기본 콜백 그룹이 상호 배타라서 스레드만 늘려서는 달라지지 않는 이유와 그룹을 나누는 요령을 정리합니다.
  - [ROS 2 Time, Duration, and Sim Time](https://wimblerobotics.github.io/foundations/ros2-time-duration-and-sim-time/): 5.7의 메시지 시각과 use_sim_time을 ROS 시간, 시스템 시간, 단조 시간의 구분과 첫 /clock 전의 0 시각 문제까지 넓혀 정리합니다.
  - [ROS 2 Actions for Long-Running Robot Tasks](https://wimblerobotics.github.io/software/ros2-actions-for-long-running-robot-tasks/): 5.9의 액션을 설계할 때 목표 검사, 피드백 주기, 취소, 결과의 뜻을 미리 정하라는 요령을 줍니다.
- **23차시 launch, 점 로봇 세 노드, 로그와 녹화** (`ch5#s23`)
  - [ROS 2 Launch Files: Patterns and Pitfalls](https://wimblerobotics.github.io/software/launch-files-patterns-and-pitfalls/): 5.10과 5.11의 launch 파일과 인자를 쓸 때 흔한 실수(LaunchConfiguration을 if에 쓰기, 설치 안 한 파일 등)를 모았습니다.
  - [Logging and Diagnostics in ROS 2](https://wimblerobotics.github.io/software/logging-and-diagnostics-in-ros2/): 5.12의 로그 수준 다음 걸음으로, 로그가 판단과 실패를 설명하게 쓰는 법과 진단 정보를 구조화해 내는 생각을 정리합니다.
  - [rosbag2 Analysis Workflows](https://wimblerobotics.github.io/devops/rosbag2-analysis-workflows/): 5.12처럼 녹화를 다시 틀어 같은 입력으로 고친 코드를 확인하는 쓰임을 더 넓혀, 녹화를 비교와 진단의 재료로 쓰는 습관을 정리합니다.

### 읽을 차례

1. [ROS 2 Core Communication and Execution](https://wimblerobotics.github.io/foundations/ros2-core-communication-and-execution/): 토픽, 서비스, 액션의 쓰임과 QoS, 실행기를 통신 약속으로 묶어 보는 KB의 입구 글이라 먼저 읽기 좋습니다.
2. [Writing rclpy Nodes in ROS 2](https://wimblerobotics.github.io/software/writing-rclpy-nodes/): 5.2의 첫 노드 다음으로 클래스 노드의 시작과 정리, spin과 실행기 고르기를 정리합니다.
3. [ROS 2 Topics and Pub-Sub Patterns](https://wimblerobotics.github.io/foundations/ros2-topics-and-pub-sub-patterns/): 5.3의 토픽을 쓸 때의 실무 요령(타이머 발행, 시각 도장, ros2 topic 점검)을 모았습니다.
4. [QoS Profiles and Compatibility in ROS 2](https://wimblerobotics.github.io/foundations/qos-profiles-and-compatibility/): 5.4의 QoS에서 구독 쪽이 더 요구하면 아무것도 받지 못한다는 비대칭을 짚습니다.
5. [ROS 2 Services Without Deadlocks](https://wimblerobotics.github.io/software/ros2-services-without-deadlocks/): 5.5의 교착을 피하는 서비스 설계 요령을 정리합니다.
6. [ROS 2 Actions for Long-Running Robot Tasks](https://wimblerobotics.github.io/software/ros2-actions-for-long-running-robot-tasks/): 5.9의 액션에서 목표 검사, 피드백, 취소, 결과의 뜻을 미리 정하라는 요령을 줍니다.
7. [Colcon Workspace Discipline for Faster ROS 2 Iteration](https://wimblerobotics.github.io/devops/colcon-workspace-discipline/): 5.8에서 쓴 colcon build와 source처럼 빌드한 뒤 다시 source 하기, --symlink-install, 작업 공간을 겹쳐 쓸 때(overlay) 실제로 어느 판이 도는지 확인하는 습관을 정리합니다.
8. [ROS 2 Launch Files: Patterns and Pitfalls](https://wimblerobotics.github.io/software/launch-files-patterns-and-pitfalls/): 5.10과 5.11의 launch 파일에서 흔한 실수를 모았습니다.

## 6장 URDF와 시각화 (`ch6`)

### 절마다 바깥 참고

- **24차시 URDF의 뼈대와 rpy 약속** (`ch6#s24`)
  - [URDF Links, Joints, and the Robot Tree](https://wimblerobotics.github.io/foundations/urdf-links-joints-and-the-robot-tree/): 6.1의 규칙처럼 URDF가 뿌리 하나인 링크와 관절의 나무여야 하는 이유와, 고칠 때 나무 구조부터 보라는 요령을 줍니다.
  - [URDF as a Frame Translation System](https://wimblerobotics.github.io/foundations/urdf-as-a-frame-translation-system/): URDF의 진짜 쓸모가 모양보다 좌표계 사이의 변환을 알려 주는 데 있다는 관점으로, 6.1의 규칙 4(순기구학 한 걸음)를 다시 읽게 합니다.
    - 주의: 글은 바퀴 두 개인 이동 로봇을 예로 듭니다.
  - [Joint Types and Limits in URDF](https://wimblerobotics.github.io/hardware/joint-types-and-limits-in-urdf/): 6.1의 관절 종류와 한계를 실제 기구에 맞게 고르고 적어야 하는 이유와 확인 요령을 정리합니다.
- **25차시 visual · collision · inertial, 예제 팔을 URDF로** (`ch6#s25`)
  - [Collision Geometry in URDF](https://wimblerobotics.github.io/hardware/collision-geometry-in-urdf/): 6.3처럼 collision을 visual과 따로 단순한 모양으로 두고, 너무 꼭 맞거나 너무 거칠게 잡을 때 생기는 문제를 정리합니다.
  - [Inertia Calculation for URDF](https://wimblerobotics.github.io/hardware/inertia-calculation-for-urdf/): 6.3의 실험처럼 질량, 무게중심, 관성이 틀리면 시뮬레이션 움직임이 틀어지므로 어림값을 크기와 질량 분포로 검산하라고 권합니다.
  - [URDF and Gazebo Plugins](https://wimblerobotics.github.io/hardware/urdf-and-gazebo-plugins/): 6.3에서 URDF에 끼운 mujoco 요소처럼 시뮬레이터 전용 설정을 로봇 설명의 뼈대와 떼어 두는 요령을 줍니다.
    - 주의: 글은 Gazebo 플러그인을 다루고, 이 장은 MuJoCo가 URDF를 읽습니다.
- **26차시 xacro와 robot_state_publisher** (`ch6#s26`)
  - [Xacro Macros for Robot Models](https://wimblerobotics.github.io/foundations/xacro-macros-for-robot-models/): 6.5의 xacro는 실제 중복을 줄이는 데 쓰고 너무 꾀를 부리지 말며, 펼쳐 만든 모델을 자주 검사하라는 실무 요령을 줍니다.
  - [robot_state_publisher and joint_state_publisher](https://wimblerobotics.github.io/software/robot-state-publisher-and-joint-state-publisher/): 6.6의 두 노드가 하는 일을 다시 정리하고, joint_state_publisher는 연습용이며 실물에서는 하드웨어나 시뮬레이터가 관절 상태를 내야 한다는 점을 짚습니다.
- **27차시 tf2 들여다보기, RViz와 MuJoCo** (`ch6#s27`)
  - [TF2 Transforms and Lookups in Practice](https://wimblerobotics.github.io/foundations/tf2-transforms-and-lookups/): 6.7의 /tf와 /tf_static, 변환 하나에 발행자 하나, Time(0) 조회, view_frames 같은 점검 도구를 실무 쪽에서 정리합니다.
  - [RViz2 Configuration Discipline](https://wimblerobotics.github.io/software/rviz2-configuration-discipline/): 6.8에서 저장한 RViz 설정 파일을 저장소에 두고 함께 쓰며 고쳐 가는 습관을 권합니다.

### 읽을 차례

1. [URDF Fundamentals](https://wimblerobotics.github.io/foundations/urdf-fundamentals/): URDF가 기구학 모델이면서 나머지 도구와 나누는 약속이라는 관점을 주는 KB의 입구 글입니다.
2. [URDF Links, Joints, and the Robot Tree](https://wimblerobotics.github.io/foundations/urdf-links-joints-and-the-robot-tree/): 6.1의 규칙처럼 URDF가 뿌리 하나인 링크와 관절의 나무여야 하는 이유를 정리합니다.
3. [URDF as a Frame Translation System](https://wimblerobotics.github.io/foundations/urdf-as-a-frame-translation-system/): 글의 예는 바퀴 두 개인 이동 로봇이지만, URDF의 쓸모를 좌표계 사이의 변환에서 찾는 관점은 6.1의 팔에도 그대로 맞습니다.
4. [Collision Geometry in URDF](https://wimblerobotics.github.io/hardware/collision-geometry-in-urdf/): 6.3처럼 충돌 모양(collision geometry)을 보이는 모양과 따로 단순하게 두는 요령을 줍니다.
5. [Inertia Calculation for URDF](https://wimblerobotics.github.io/hardware/inertia-calculation-for-urdf/): 6.3의 실험처럼 질량과 관성이 틀리면 움직임이 틀어지므로 어림값으로 검산하라고 권합니다.
6. [Xacro Macros for Robot Models](https://wimblerobotics.github.io/foundations/xacro-macros-for-robot-models/): 6.5의 xacro를 중복을 줄이는 데 쓰고 펼친 결과를 자주 검사하라는 요령을 줍니다.
7. [robot_state_publisher and joint_state_publisher](https://wimblerobotics.github.io/software/robot-state-publisher-and-joint-state-publisher/): 6.6의 두 노드가 URDF를 실행 중의 좌표 변환으로 바꾸는 방식을 정리합니다.
8. [TF2 Transforms and Lookups in Practice](https://wimblerobotics.github.io/foundations/tf2-transforms-and-lookups/): 6.7의 /tf와 /tf_static을 실무에서 조회하고 점검하는 요령을 정리합니다.

## 7장 하드웨어: 서보, 센서, 직렬 통신 (`ch7`)

### 절마다 바깥 참고

- **21차시 ctrl 한 줄 뒤, 전기와 모터** (`ch7#s21`)
  - [Power Management for Mobile Robots](https://wimblerobotics.github.io/hardware/power-management-for-mobile-robots/): 7.1처럼 전원을 최악의 부하(멈춘 서보의 정지 전류)까지 보고 고르고, 까닭 모를 재부팅을 일찍 전원 문제로 의심하라는 요령을 줍니다.
    - 주의: 글은 이동 로봇을 예로 듭니다.
  - [Servo Control Patterns](https://wimblerobotics.github.io/hardware/servo-control-patterns/): 대답이 없는 서보와 상태를 돌려주는 서보를 가르고, 명령, 한계, 피드백을 분명히 정하라는 7.2의 다음 걸음입니다.
- **22차시 직렬 통신과 Feetech 패킷** (`ch7#s22`)
  - [Serial Protocols Between ROS 2 and Microcontrollers](https://wimblerobotics.github.io/hardware/serial-protocols-between-ros2-and-microcontrollers/): 동기 바이트, 종류, 길이, 내용, 검사 바이트로 짜는 패킷과 오류 대처를 일반 원칙으로 정리해 7.4의 Feetech 패킷과 견주어 볼 수 있습니다.
    - 주의: 글은 CRC를 권하고, 7.4는 Feetech 패킷의 더하기 체크섬이 놓치는 오류를 보였습니다.
- **23차시 가짜 서보 버스, 눈금과 보정** (`ch7#s23`)
  - [Hardware Abstraction Layers in ROS 2](https://wimblerobotics.github.io/hardware/hardware-abstraction-layers-in-ros2/): 7.5처럼 장치마다 다른 통신을 경계 뒤에 숨기면 가짜 장치와 실물을 바꿔 끼우기 쉬워진다는 설계 원칙을 정리합니다.
- **24차시 제어 고리, 재시도, 센서, 작은 컴퓨터** (`ch7#s24`)
  - [ros2_control Design Patterns in Jazzy](https://wimblerobotics.github.io/hardware/ros2-control-design-patterns-in-jazzy/): 7.10 끝에 나온 ros2_control에서 하드웨어 인터페이스, controller manager, 제어기가 저마다 맡을 일을 분명히 나누라는 점을 정리합니다.
    - 주의: 글은 ROS 2 Jazzy 문서를 따르고, 이 과정은 Lyrical을 씁니다.
  - [I2C Sensors with ROS 2](https://wimblerobotics.github.io/hardware/i2c-sensors-with-ros2/): 7.9의 I2C 센서를 실제로 달 때 겪는 주소 겹침, 배선, 재시도와 시간 초과 처리를 짧게 정리합니다.
  - [micro-ROS Setup](https://wimblerobotics.github.io/hardware/micro-ros-setup/): 7.10의 질문처럼 어떤 일을 마이크로컨트롤러에 두고 어떤 일을 ROS 2가 도는 컴퓨터에 둘지 먼저 정하라는 점과, micro-ROS를 고를 때 통신 방식과 마이크로컨트롤러의 자원 한계를 먼저 따지라는 점을 소개합니다.
- **25차시 SO-101과 myCobot, 가상 팔 깨우기** (`ch7#s25`)
  - [Hardware Watchdogs and Heartbeats](https://wimblerobotics.github.io/hardware/hardware-watchdogs-and-heartbeats/): 7.13의 감시견을 일반 원칙으로 정리하고, 프로세스를 죽이고 통신을 끊어 보며 시험하라고 권합니다.
  - [Emergency Stop Integration](https://wimblerobotics.github.io/hardware/emergency-stop-integration/): 7.13이 말한 마지막 안전망처럼 비상 정지는 소프트웨어가 망가져도 움직임을 막는 하드웨어 경로여야 한다는 점을 정리합니다.
    - 주의: 글은 멈춤을 움직임을 끊는 일로 보는데, 팔은 토크를 끄면 제 무게로 떨어지므로 7.13은 통신이 끊기면 그 자리에서 버티게 하고 전원 차단을 마지막 안전망으로 둡니다.
  - [udev Rules for Robot Devices](https://wimblerobotics.github.io/devops/udev-rules-for-robot-devices/): 리더와 팔로워처럼 USB 직렬 장치가 여럿일 때 포트 이름이 바뀌지 않게 고정하는 udev 규칙을 소개합니다.

### 읽을 차례

1. [ROS 2 Hardware Integration Patterns](https://wimblerobotics.github.io/hardware/ros2-hardware-integration-patterns/): 감시견, 비상 정지, 시간 초과 처리를 정상 구조의 일부로 보는 하드웨어 연결의 입구 글이라 먼저 읽기 좋습니다.
2. [Power Management for Mobile Robots](https://wimblerobotics.github.io/hardware/power-management-for-mobile-robots/): 글은 이동 로봇을 예로 들지만, 7.1처럼 전원을 최악의 부하까지 보고 고르라는 요령은 팔에도 같습니다.
3. [Servo Control Patterns](https://wimblerobotics.github.io/hardware/servo-control-patterns/): 7.2의 버스 서보를 붙일 때 명령, 한계, 피드백을 분명히 정하라는 요령을 줍니다.
4. [Serial Protocols Between ROS 2 and Microcontrollers](https://wimblerobotics.github.io/hardware/serial-protocols-between-ros2-and-microcontrollers/): 7.4의 Feetech 패킷을 동기 바이트, 길이, 검사 바이트, 오류 대처라는 일반 원칙으로 다시 보게 합니다.
5. [Hardware Abstraction Layers in ROS 2](https://wimblerobotics.github.io/hardware/hardware-abstraction-layers-in-ros2/): 7.5처럼 장치마다 다른 통신을 경계 뒤에 숨기는 설계 원칙을 정리합니다.
6. [ros2_control Design Patterns in Jazzy](https://wimblerobotics.github.io/hardware/ros2-control-design-patterns-in-jazzy/): Jazzy 기준 글로, 7.10 끝의 ros2_control이 책임을 나누는 구조를 보여 줍니다.
7. [Hardware Watchdogs and Heartbeats](https://wimblerobotics.github.io/hardware/hardware-watchdogs-and-heartbeats/): 7.13의 감시견을 신호 주기와 시간 제한의 설계로 정리하고 실제로 끊어 보며 시험하라고 권합니다.
8. [Emergency Stop Integration](https://wimblerobotics.github.io/hardware/emergency-stop-integration/): 7.13의 마지막 안전망처럼 비상 정지를 하드웨어 경로로 두라는 점을 정리합니다.

## 8장 센서와 칼만 필터: 흔들리는 숫자에서 진짜 값 찾기 (`ch8`)

### 절마다 바깥 참고

- **1차시 센서는 어떻게 틀리나** (`ch8#s1`)
  - [IMU Driver Configuration](https://wimblerobotics.github.io/navigation/imu-driver-configuration/): 8.1처럼 멈춘 IMU의 값부터 보며 축과 부호, 중력 처리, 공분산을 확인하고 필터에 넣으라는 실무 점검 순서를 줍니다.
    - 주의: 글은 이동 로봇의 IMU 드라이버를 예로 듭니다.
  - [Calibration Workflows for Mobile Robots](https://wimblerobotics.github.io/hardware/calibration-workflows-for-mobile-robots/): 센서의 치우침과 장착을 먼저 바로잡고 융합과 조정은 그 뒤에 하라는 보정 순서를 카메라, 바퀴, IMU에 걸쳐 정리합니다.
    - 주의: 글은 이동 로봇의 보정 순서를 다룹니다.
- **2차시 상보 필터와 1차원 칼만 필터** (`ch8#s2`)
  - [Multi-Sensor Fusion Patterns](https://wimblerobotics.github.io/navigation/multi-sensor-fusion-patterns/): 2차시의 상보 필터처럼 센서마다 잘 재는 몫을 맡기는 것이 융합의 핵심이며, 센서를 더 붙인다고 저절로 나아지지는 않는다는 원칙을 정리합니다.
  - [IMU Integration for Mobile Robots](https://wimblerobotics.github.io/navigation/imu-integration-for-mobile-robots/): IMU가 내는 값(회전 빠르기, 자세, 가속도) 가운데 믿을 몫만 골라 섞고, 곧게 달리기와 제자리 돌기 같은 단순한 움직임으로 결과를 확인하라는 융합 요령을 줍니다.
    - 주의: 글은 바퀴 오도메트리와 IMU를 섞는 이동 로봇을 예로 듭니다.
- **3차시 행렬 칼만 필터, 재지 않은 값 알아내기** (`ch8#s3`)
  - [Person Tracking for Robot Behaviors](https://wimblerobotics.github.io/perception/person-tracking-for-robot-behaviors/): 문제를 알맞게 좁히면 8.4의 칼만 필터 같은 단순한 추적기로도 사람 추적이 될 수 있다는 점과, 추적을 확정하는 프레임 수와 놓친 추적을 버티는 시간을 정해야 한다는 점을 정리합니다.
- **4차시 확장 칼만 필터, UKF와 파티클 필터** (`ch8#s4`)
  - [UKF Sensor Fusion for Robots](https://wimblerobotics.github.io/navigation/ukf-sensor-fusion-for-robots/): 8.6의 비교처럼 UKF가 늘 EKF보다 낫지는 않으니, EKF가 무엇을 못 하는지 확인한 뒤 같은 장면에서 견주어 고르라고 권합니다.
- **5차시 필터 진단과 얼음판 바퀴 로봇** (`ch8#s5`)
  - [EKF Sensor Fusion for Robots](https://wimblerobotics.github.io/navigation/ekf-sensor-fusion-for-robots/): 5차시의 진단처럼 공분산을 정직하게 두고, 측정을 하나씩 확인하며, 실패 장면에서 결과를 견주는 EKF 실무 요령을 정리합니다.
    - 주의: 글은 robot_localization 패키지를 쓰는 이동 로봇을 전제로 합니다.
  - [Wheel Odometry Models](https://wimblerobotics.github.io/hardware/wheel-odometry-models/): 8.8의 얼음판처럼 미끄러짐을 바퀴 모델이 깨지는 경우로 보고, 바퀴 오도메트리를 다른 센서와 섞어 쓰라는 점을 정리합니다.

### 읽을 차례

1. [IMU Driver Configuration](https://wimblerobotics.github.io/navigation/imu-driver-configuration/): 8.1처럼 멈춘 IMU의 값부터 보며 축, 부호, 중력, 공분산을 확인하라는 점검 순서를 줍니다.
2. [Calibration Workflows for Mobile Robots](https://wimblerobotics.github.io/hardware/calibration-workflows-for-mobile-robots/): 치우침과 장착을 먼저 바로잡고 융합은 그 뒤에 하라는 보정 순서를 정리합니다.
3. [Multi-Sensor Fusion Patterns](https://wimblerobotics.github.io/navigation/multi-sensor-fusion-patterns/): 센서마다 잘 재는 몫을 맡기는 것이 융합의 핵심이라는 원칙을 정리합니다.
4. [IMU Integration for Mobile Robots](https://wimblerobotics.github.io/navigation/imu-integration-for-mobile-robots/): IMU가 내는 값 가운데 믿을 몫만 골라 섞으라는 융합 요령을 줍니다.
5. [EKF Sensor Fusion for Robots](https://wimblerobotics.github.io/navigation/ekf-sensor-fusion-for-robots/): 5차시의 EKF를 실무에서 쓸 때 공분산을 정직하게 두고 측정을 하나씩 확인하라고 권합니다.
6. [UKF Sensor Fusion for Robots](https://wimblerobotics.github.io/navigation/ukf-sensor-fusion-for-robots/): 8.6의 비교처럼 UKF를 고르기 전에 EKF가 무엇을 못 하는지 확인하라고 권합니다.
7. [Wheel Odometry Models](https://wimblerobotics.github.io/hardware/wheel-odometry-models/): 8.8의 얼음판처럼 바퀴 모델이 깨지는 경우와 다른 센서와 섞어 쓰는 이유를 정리합니다.
8. [Localization, State Estimation, and Frame Discipline](https://wimblerobotics.github.io/navigation/localization-state-estimation-and-frame-discipline/): 위치 추정에서 map, odom, base_link의 책임을 나누는 관점을 주는 입구 글로, 11장으로 이어집니다.

## 9장 로봇 비전: 카메라로 세상을 재기 (`ch9`)

### 절마다 바깥 참고

- **6차시 카메라 모델과 카메라 보정** (`ch9#s6`)
  - [Camera Calibration for ROS 2](https://wimblerobotics.github.io/perception/camera-calibration-for-ros2/): 9.3의 결과처럼 재투영 오차만으로는 부족하고 사진 구석까지 고루 찍어야 한다는 점, 보정 파일을 정해진 자리에 두고 드라이버가 읽게 하라는 실무 요령을 줍니다.
- **7차시 깊이 영상과 색으로 물체 찾기** (`ch9#s7`)
  - [Object Detection Pipelines in ROS 2](https://wimblerobotics.github.io/perception/object-detection-pipelines-in-ros2/): 9.4와 9.5처럼 깊이를 한 픽셀 대신 상자 가운데의 작은 영역에서 읽고 카메라 내부 값을 담은 CameraInfo로 픽셀을 3차원 위치로 바꾸는 일이 실제 검출 파이프라인의 기본이라는 점을 보여 줍니다.
  - [Depth Cameras for Navigation and Mapping](https://wimblerobotics.github.io/perception/depth-cameras-for-navigation-and-mapping/): 깊이 영상을 Point Cloud나 가상 레이저 스캔으로 바꿔 쓰는 길과, 광학 좌표와 로봇 몸 좌표계의 축이 다르다는 주의점을 정리합니다.
    - 주의: 글은 이동 로봇의 내비게이션에 깊이 카메라를 쓰는 경우를 다룹니다.
  - [Point Cloud Processing for Navigation](https://wimblerobotics.github.io/perception/pointcloud-processing-for-navigation/): 9.4에서 만든 Point Cloud를 실제로 쓰기 전에 줄이고 자르고 걸러 내는 단계(복셀 격자, 높이 거르기)를 소개합니다.
    - 주의: 글은 이동 로봇의 장애물 정보로 쓰는 경우를 다룹니다.
- **8차시 ArUco, 손눈 보정, 두 카메라 실습** (`ch9#s8`)
  - [Multi-Sensor Extrinsic and Temporal Calibration](https://wimblerobotics.github.io/perception/multi-sensor-extrinsic-and-temporal-calibration/): 9.7의 손눈 보정처럼 센서의 설치 자세를 실제 움직임 데이터로 추정하는 일을 넓혀, 시간 어긋남까지 함께 맞추는 보정 도구(Kalibr)를 소개합니다.
  - [Sensor Frame Mounting and Extrinsics](https://wimblerobotics.github.io/navigation/sensor-frame-mounting-and-extrinsics/): 9.7에서 찾아 tf2에 등록한 카메라 설치 자세처럼, 작은 장착 오차가 지도와 인식에서 크게 번지므로 RViz로 확인하고 기록해 두라는 점을 정리합니다.
    - 주의: 글은 이동 로봇의 센서 장착을 예로 듭니다.
  - [YOLO Integration for ROS 2 Robots](https://wimblerobotics.github.io/perception/yolo-integration-for-ros2-robots/): 9.8의 신경망 검출기를 로봇에 올릴 때 모델 크기, 추론 장치, 출력 메시지 모양, 행동에 맞춘 점수 문턱을 고르는 기준을 줍니다.

### 읽을 차례

1. [Vision, Depth, and LIDAR Pipelines for ROS 2 Robots](https://wimblerobotics.github.io/perception/vision-depth-and-lidar-pipelines/): 인식의 결과가 뒤 단계가 믿을 만한 모양, 좌표계, 시각을 갖추어야 한다는 관점을 주는 입구 글입니다.
2. [Camera Calibration for ROS 2](https://wimblerobotics.github.io/perception/camera-calibration-for-ros2/): 9.3의 보정에서 사진 구석까지 고루 찍고 보정 파일을 정해진 자리에 두라는 요령을 줍니다.
3. [Depth Cameras for Navigation and Mapping](https://wimblerobotics.github.io/perception/depth-cameras-for-navigation-and-mapping/): 글은 이동 로봇을 다루지만, 깊이 영상을 Point Cloud로 바꿀 때 광학 좌표의 축이 로봇과 다르다는 주의점은 9.4에도 맞습니다.
4. [Point Cloud Processing for Navigation](https://wimblerobotics.github.io/perception/pointcloud-processing-for-navigation/): 9.4의 Point Cloud를 쓰기 전에 줄이고 자르고 걸러 내는 단계를 소개합니다.
5. [Object Detection Pipelines in ROS 2](https://wimblerobotics.github.io/perception/object-detection-pipelines-in-ros2/): 9.5와 9.8처럼 검출을 3차원 위치와 행동으로 잇는 파이프라인의 기본을 정리합니다.
6. [Sensor Frame Mounting and Extrinsics](https://wimblerobotics.github.io/navigation/sensor-frame-mounting-and-extrinsics/): 9.7의 카메라 설치 자세처럼 작은 장착 오차가 크게 번진다는 점을 짚습니다.
7. [Multi-Sensor Extrinsic and Temporal Calibration](https://wimblerobotics.github.io/perception/multi-sensor-extrinsic-and-temporal-calibration/): 9.7의 손눈 보정을 넓혀 설치 자세와 시간 어긋남을 함께 맞추는 도구를 소개합니다.
8. [YOLO Integration for ROS 2 Robots](https://wimblerobotics.github.io/perception/yolo-integration-for-ros2-robots/): 9.8의 신경망 검출기를 로봇에 올릴 때의 선택 기준을 줍니다.

## 10장 사람 자세와 동작 추정: 로봇이 사람을 읽는 법 (`ch10`)

### 절마다 바깥 참고

- **10.5 투영 행렬과 삼각측량의 식 ( 교안 76쪽 , 카메라도구.py )** (`ch10#s10-5`)
  - [Camera Calibration for ROS 2](https://wimblerobotics.github.io/perception/camera-calibration-for-ros2/): 10.5는 내부 행렬과 렌즈 왜곡을 안다고 놓고 투영 행렬을 세우므로, 실제 카메라에서 그 값을 보정으로 구하고 렌즈나 장착이 바뀌면 다시 보정하라는 실무 요령을 줍니다.
- **10.7 떨림 줄이기: 거를수록 늦어진다 ( 교안 81쪽 ~82쪽, b12_smoothing.py )** (`ch10#s10-7`)
  - [Person Tracking for Robot Behaviors](https://wimblerobotics.github.io/perception/person-tracking-for-robot-behaviors/): 사람의 위치를 프레임마다 따로 쓰지 않고 시간에 걸쳐 추적할 때, 추적을 확정하는 프레임 수와 놓친 뒤 버티는 시간으로 로봇이 덜 흔들리게 하는 요령을 줍니다.
    - 주의: 글은 사람 한 명의 위치를 시간에 걸쳐 추적하고, 10.7은 몸의 관절점 좌표의 떨림을 거릅니다.

### 읽을 차례

1. [Object Detection Pipelines in ROS 2](https://wimblerobotics.github.io/perception/object-detection-pipelines-in-ros2/): KB에는 사람 자세 추정을 다루는 글이 없고, 이 글이 검출 결과를 점수로 거르고 3차원 위치로 바꾸고 시간에 걸쳐 다듬는 일반 파이프라인을 정리합니다.
2. [Camera Calibration for ROS 2](https://wimblerobotics.github.io/perception/camera-calibration-for-ros2/): 10.5의 삼각측량이 전제로 하는 내부 행렬과 왜곡을 실제 카메라에서 얻는 보정 요령을 줍니다.
3. [Person Tracking for Robot Behaviors](https://wimblerobotics.github.io/perception/person-tracking-for-robot-behaviors/): 10.7처럼 시간에 걸쳐 다듬을 때 추적을 확정하고 놓친 뒤 버티는 시간을 정하는 요령을 줍니다.

## 11장 SLAM 입문: 지도를 그리며 내 위치 찾기 (`ch11`)

### 절마다 바깥 참고

- **11.1 라이다 실물과 재는 원리 (교안 7쪽 , 8쪽 )** (`ch11#s11-1`)
  - [Laser Scan Processing and Filtering](https://wimblerobotics.github.io/perception/laser-scan-processing-and-filtering/): 11.1의 스캔이 실제 로봇에서는 LaserScan 메시지로 오가며, 각도와 거리, inf와 NaN의 뜻, 쓰기 전에 거르는 일을 함께 알아야 한다는 점을 정리합니다.
- **11.1 로봇 기준 점을 방 기준으로 (교안 11쪽 , b04_scan_plot.py )** (`ch11#s11-1e`)
  - [LIDAR Driver Bringup and Frame Alignment](https://wimblerobotics.github.io/perception/lidar-driver-bringup-and-frame-alignment/): 11.1처럼 스캔 점을 로봇 기준에서 방 기준으로 옮기는 변환이 틀리면 스캔이 돌거나 뒤집혀 보인다는 점과, SLAM을 만지기 전에 장착과 frame_id부터 확인하라는 순서를 줍니다.
- **11.2 바퀴로 잰 움직임, 오도메트리 (교안 12쪽 , 주행데이터.py )** (`ch11#s11-2`)
  - [Encoder Odometry Math](https://wimblerobotics.github.io/hardware/encoder-odometry-math/): 11.2처럼 엔코더 눈금으로 움직임을 셀 때 극성과 눈금 크기부터 확인하고, 곧은 길의 오차와 회전의 오차를 따로 보라는 요령을 줍니다.
- **11.2 더 깊이: 차동 구동 오도메트리의 식 (참고 자료 6~8)** (`ch11#s11-2b`)
  - [Differential Drive Kinematics](https://wimblerobotics.github.io/hardware/differential-drive-kinematics/): 11.2 식의 두 값(바퀴 반지름, 바퀴 사이 거리)이 제어와 오도메트리를 함께 정한다는 점과, 실제 로봇이 이상적인 모델에서 벗어나는 지점을 정리합니다.
  - [Odometry Calibration for Differential Drive Robots](https://wimblerobotics.github.io/hardware/odometry-calibration-for-diff-drive/): 곧게 달리기로 바퀴 지름을, 제자리 돌기로 바퀴 사이 거리를 맞추는 보정 절차와 고침 비율 식을 줍니다.
- **11.3 스캔 정합 오도메트리 (교안 27쪽 , b11_icp_odometry.py )** (`ch11#s12-3g`)
  - [LIDAR Odometry and Local Motion Estimation](https://wimblerobotics.github.io/navigation/lidar-odometry-and-local-motion-estimation/): 11.3의 스캔 정합 오도메트리가 실제로 언제 바퀴보다 나은지, 휑하거나 비슷한 곳이 되풀이되는 환경에서 왜 약해지는지 정리합니다.
  - [Visual Odometry for Mobile Robots](https://wimblerobotics.github.io/navigation/visual-odometry-for-mobile-robots/): 스캔 대신 카메라 사진을 맞춰 움직임을 재는 시각 오도메트리가 조명과 무늬에 따라 얼마나 달라지는지 견주어 볼 수 있습니다.
- **11.4 모눈종이에 칠하는 지도, 점유 격자 (교안 28쪽 , 격자도구.py )** (`ch11#s12-4`)
  - [ROS 2 Map Formats and Occupancy Grids](https://wimblerobotics.github.io/navigation/ros2-map-formats-and-occupancy-grids/): 11.4의 점유 격자가 ROS 2에서는 이미지 파일과 YAML(해상도, 원점, 문턱값)로 저장되며, 원점과 해상도를 잘못 읽으면 길 찾기 전체가 어긋난다는 점을 정리합니다.
- **11.4 확률, 오즈, 로그 오즈 (교안 28쪽 , 29쪽 , 35쪽 , 참고 자료 5, 10)** (`ch11#s12-4b`)
  - [Nav2 Range Sensor Layer for Close Obstacles](https://wimblerobotics.github.io/navigation/nav2-range-sensor-layer-for-close-obstacles/): 11.4처럼 칸마다 확률을 고치고 문턱값으로 찬칸과 빈칸을 가르는 방식이 Nav2의 근거리 거리 센서 층에서 쓰이는 예를 보여 줍니다.
    - 주의: 글은 Nav2 비용 지도에서 초음파 같은 거리 센서를 쓰는 경우를 다룹니다.
- **11.4 위치를 알 때 지도 만들기 (교안 30쪽 , b13_grid_maps.py )** (`ch11#s12-4d`)
  - [Nav2 Obstacle Layer: Marking and Clearing](https://wimblerobotics.github.io/navigation/nav2-obstacle-layer-marking-and-clearing/): 11.4에서 레이가 끝난 칸을 칠하고 지나간 칸을 비운 것처럼, Nav2 장애물 층이 표시(marking)와 지우기(clearing)를 따로 다루는 방식과 유령 장애물을 찾는 순서를 정리합니다.
    - 주의: 글은 Nav2 비용 지도의 장애물 층을 다룹니다.
- **현장 사례: 로봇 청소기 지도가 어긋날 때 (교안 33쪽 )** (`ch11#s12-field`)
  - [Mapping Best Practices for Mobile Robots](https://wimblerobotics.github.io/navigation/mapping-best-practices-for-mobile-robots/): 현장 사례의 지도 어긋남을 줄이는 쪽에서, 되돌아오는 길로 달리기, 일정한 속도, 깨끗한 센서, 잠깐 놓인 물건 피하기 같은 지도 만들기 습관을 정리합니다.
- **11.5 수많은 추측을 동시에, 파티클 필터 (교안 38쪽 , 입자도구.py )** (`ch11#s13-5`)
  - [AMCL Tuning in Nav2](https://wimblerobotics.github.io/navigation/amcl-tuning-in-nav2/): 11.5의 파티클 필터가 Nav2에서 AMCL로 쓰일 때, 입자 수보다 스캔과 좌표계와 지도의 품질을 먼저 보고 긴 복도와 되돌아오기 같은 실패 장면으로 조정하라고 권합니다.
- **11.5 납치된 로봇 (교안 40쪽 , b17_kidnap.py )** (`ch11#s13-5d`)
  - [Localization Recovery Patterns](https://wimblerobotics.github.io/navigation/localization-recovery-patterns/): 11.5의 납치된 로봇처럼 위치를 잃는 경우를 갈래별로 나누고, 갈래마다 다시 시작, 위치 힌트, 기다리기 같은 다른 대처를 고르라고 정리합니다.
- **11.7 실제 SLAM 도구와 이어 보기 (교안 43쪽 )** (`ch11#s13-7`)
  - [Coordinate Frames, REP 105, and Navigation](https://wimblerobotics.github.io/foundations/coordinate-frames-rep-105-and-navigation/): 11.7의 map, odom, base_link 약속을 다시 정리하고, 변환 하나에 발행자 하나라는 규칙과 위치 추정이 map에서 odom으로의 변환을 맡는 이유를 실무 쪽에서 보여 줍니다.
  - [Map Saver Configuration](https://wimblerobotics.github.io/navigation/map-saver-configuration/): 11.7의 map_saver로 지도를 저장할 때, 길을 다 돌고 루프가 믿을 만해진 뒤에 저장하고 이미지와 YAML을 검토하라는 요령을 줍니다.
- **11.8 실습: 값싼 라이다로 방 한 바퀴 SLAM (교안 44쪽 , 슬램실습.py , b19_optimize.py )** (`ch11#s13-8`)
  - [SLAM Toolbox Online Mapping](https://wimblerobotics.github.io/navigation/slam-toolbox-online-mapping/): 11.8처럼 방을 한 바퀴 돌며 지도를 만드는 일을 slam_toolbox로 할 때, 아는 곳을 다시 지나는 길을 짜고 지도가 일그러지는지 일찍 보라는 요령을 줍니다.
- **11.8 루프 닫기 전과 후의 지도 (교안 45쪽 , b20_slam_maps.py )** (`ch11#s13-8b`)
  - [Loop Closure: What It Fixes](https://wimblerobotics.github.io/navigation/loop-closure-what-it-fixes/): 11.8의 루프 닫기 전과 후 지도처럼, 루프 닫기가 쌓인 드리프트를 고치는 원리와 잘못 닫힌 루프가 지도를 망가뜨리는 경우를 정리합니다.
- **12교시: ROS 2로 지도 그리기, slam_toolbox (2일차 교안 39쪽 ~47쪽, 책 11.7)** (`ch11#slam12-12`)
  - [Sim Time Management](https://wimblerobotics.github.io/devops/sim-time-management/): 12교시에서 재생 노드가 /clock을 내고 slam_toolbox와 지도 저장기가 use_sim_time으로 그 시계를 따르는 것처럼, 그래프 전체가 한 시계를 쓰게 하고 그 설정을 launch 파일에 드러내 두라는 요령을 줍니다.
    - 주의: 글은 시뮬레이션과 bag 재생을 함께 다룹니다. 수업은 bag 대신 주행 기록을 트는 노드를 씁니다.
  - [Localization, State Estimation, and Frame Discipline](https://wimblerobotics.github.io/navigation/localization-state-estimation-and-frame-discipline/): 12교시가 숫자로 읽은 map → odom처럼, 전역 위치 추정이 map에서 odom으로의 변환을, 오도메트리가 odom에서 base_link로의 변환을 맡는다는 책임 나누기를 정리하고, 바퀴 오도메트리를 지역 움직임의 추정으로 다루라고 말합니다.
    - 주의: 글은 8장에서 본 robot_localization으로 센서를 섞는 일도 함께 다룹니다.

### 읽을 차례

1. [Laser Scan Processing and Filtering](https://wimblerobotics.github.io/perception/laser-scan-processing-and-filtering/): 11.1의 스캔이 LaserScan 메시지로 오갈 때의 각도, 거리, inf와 NaN의 뜻과 거르기를 정리합니다.
2. [Odometry Calibration for Differential Drive Robots](https://wimblerobotics.github.io/hardware/odometry-calibration-for-diff-drive/): 11.2의 바퀴 오도메트리에서 바퀴 지름과 바퀴 사이 거리를 맞추는 보정 절차를 줍니다.
3. [LIDAR Odometry and Local Motion Estimation](https://wimblerobotics.github.io/navigation/lidar-odometry-and-local-motion-estimation/): 11.3의 스캔 정합 오도메트리가 언제 바퀴보다 낫고 언제 약해지는지 정리합니다.
4. [ROS 2 Map Formats and Occupancy Grids](https://wimblerobotics.github.io/navigation/ros2-map-formats-and-occupancy-grids/): 11.4의 점유 격자가 ROS 2에서 이미지와 YAML로 저장되는 방식을 정리합니다.
5. [AMCL Tuning in Nav2](https://wimblerobotics.github.io/navigation/amcl-tuning-in-nav2/): 11.5의 파티클 필터가 Nav2에서 AMCL로 쓰일 때 무엇부터 조정하는지 알려 줍니다.
6. [Coordinate Frames, REP 105, and Navigation](https://wimblerobotics.github.io/foundations/coordinate-frames-rep-105-and-navigation/): 11.7의 map, odom, base_link 약속과 변환 하나에 발행자 하나라는 규칙을 실무 쪽에서 정리합니다.
7. [SLAM Toolbox Online Mapping](https://wimblerobotics.github.io/navigation/slam-toolbox-online-mapping/): 11.8처럼 지도를 만들 때 아는 곳을 다시 지나는 길을 짜라는 slam_toolbox의 요령을 줍니다.
8. [Loop Closure: What It Fixes](https://wimblerobotics.github.io/navigation/loop-closure-what-it-fixes/): 11.8의 루프 닫기가 쌓인 드리프트를 고치는 원리와 잘못 닫힌 루프의 위험을 정리합니다.

## 12장 PID 제어: 목표를 따라가는 가장 오래된 지혜 (`ch12`)

### 절마다 바깥 참고

- **12.1 계단 응답을 숫자 넷으로 (교안 57쪽 , 계단지표.py , b02_metrics.py )** (`ch12#s14-1d`)
  - [Path Tracking Metrics That Actually Matter](https://wimblerobotics.github.io/navigation/path-tracking-metrics-that-actually-matter/): 12.1처럼 제어기를 몇 개의 숫자로 견주되, 추종 오차 하나로는 부족하니 일에 맞는 지표를 고르고 같은 장면에서 되풀이해 재라는 요령을 줍니다.
    - 주의: 글은 이동 로봇의 경로 추종 제어기를 다룹니다.
- **12.2 position 액추에이터가 바로 P (교안 58쪽 , b03_p_equals_position.py )** (`ch12#s14-2`)
  - [Motor Controller Interfaces](https://wimblerobotics.github.io/hardware/motor-controller-interfaces/): 12.2처럼 위치, 속도, 힘 가운데 어떤 명령을 주느냐가 장치 안의 제어를 정하므로, 실물 모터 제어기의 명령과 피드백과 고장 신호를 분명히 정하라는 요령을 줍니다.
- **12.5 이산 시간: 주기라는 박자 (교안 61쪽 , b07_period.py )** (`ch12#s14-5`)
  - [Nav2 Controller Frequency and Timing](https://wimblerobotics.github.io/navigation/nav2-controller-frequency-and-timing/): 12.5의 제어 주기 이야기를 실제 시스템으로 넓혀, 설정한 주기 대신 실제로 도는 주기와 지연을 재고 감당할 수 있는 주기를 고르라고 권합니다.
    - 주의: 글은 Nav2의 이동 로봇 제어기를 다룹니다.

### 읽을 차례

1. [Servo Control Patterns](https://wimblerobotics.github.io/hardware/servo-control-patterns/): KB에는 PID를 다루는 글이 없고, 이 글은 12장 실물 절의 SO-101 서보처럼 안에서 제어가 도는 장치를 쓸 때 서보가 실제로 무엇을 받고 돌려주는지부터 정하라고 권합니다.
2. [Path Tracking Metrics That Actually Matter](https://wimblerobotics.github.io/navigation/path-tracking-metrics-that-actually-matter/): 글은 이동 로봇의 경로 추종을 다루지만, 12.1처럼 제어기를 일에 맞는 지표로 견주고 같은 장면에서 되풀이해 재라는 요령은 같습니다.
3. [Motor Controller Interfaces](https://wimblerobotics.github.io/hardware/motor-controller-interfaces/): 12.2처럼 위치, 속도, 힘 가운데 어떤 명령을 주느냐가 장치 안의 제어를 정한다는 점을 실물 모터 제어기 쪽에서 보여 줍니다.
4. [Nav2 Controller Frequency and Timing](https://wimblerobotics.github.io/navigation/nav2-controller-frequency-and-timing/): 글은 Nav2의 제어기를 다루지만, 12.5처럼 실제로 도는 주기와 지연을 재고 감당할 주기를 고르라는 요령은 같습니다.
5. [ros2_control Design Patterns in Jazzy](https://wimblerobotics.github.io/hardware/ros2-control-design-patterns-in-jazzy/): 실제 ROS 2 로봇에서 관절 제어기가 도는 자리인 ros2_control의 구조를 Jazzy 기준으로 보여 줍니다.

## 13장 경로 계획: 부딪히지 않는 길 찾기 (`ch13`)

### 절마다 바깥 참고

- **13.1 로봇을 점으로, 장애물은 로봇만큼 두껍게** (`ch13#s16-3`)
  - [Nav2 Inflation Layer Tuning](https://wimblerobotics.github.io/navigation/nav2-inflation-layer-tuning/): 13.1처럼 장애물을 로봇 크기만큼 부풀리는 일을 Nav2는 장애물에서 멀어질수록 줄어드는 비용으로 하며, 그 반경과 줄어드는 빠르기를 고르는 요령을 줍니다.
    - 주의: 글은 Nav2 비용 지도를 쓰는 이동 로봇을 다룹니다.
  - [Nav2 Global Costmap Configuration](https://wimblerobotics.github.io/navigation/nav2-global-costmap-configuration/): 둥근 로봇은 반지름(robot_radius), 모서리가 중요한 로봇은 다각형 풋프린트(footprint)로 크기를 주는 등, 13.1의 로봇 크기가 실제 계획용 격자 지도에 들어가는 방식을 보여 줍니다.
- **13.1 구성 공간의 모양: 차원이 같아도 모양이 다르다** (`ch13#s16-4`)
  - [SMAC Planner Hybrid-A*](https://wimblerobotics.github.io/navigation/smac-planner-hybrid-a-star/): 13.1의 길쭉한 로봇처럼 (x, y, 방향) 공간에서 방향과 회전 한계까지 넣어 길을 찾는 실제 계획기와, 그것이 필요한 때를 정리합니다.
    - 주의: 글은 자동차처럼 도는 이동 로봇을 다룹니다.
- **13.2 세 방법은 꺼내는 순서만 다르다** (`ch13#s17-5`)
  - [Planner Benchmarking in Nav2](https://wimblerobotics.github.io/navigation/planner-benchmarking-in-nav2/): 13.2처럼 같은 지도에서 방법을 견주는 일을 실제 로봇으로 넓혀, 길의 질, 계산 비용, 일관성, 어려운 장면을 함께 재라고 권합니다.
    - 주의: 글은 Nav2의 계획기를 견줍니다.
- **17차시 직접 실행과 정리** (`ch13#s17-7`)
  - [NavFn Planner Basics and When to Use It](https://wimblerobotics.github.io/navigation/navfn-planner-basics-and-when-to-use-it/): 17차시 정리의 NavFn(기본은 다익스트라, use_astar로 A*)을 실제로 언제 쓰는지와, 계획기보다 비용 지도의 품질이 먼저라는 점을 정리합니다.
  - [Nav2 Planner Selection Guide](https://wimblerobotics.github.io/navigation/nav2-planner-selection-guide/): 로봇의 움직임 모양에 따라 NavFn, SMAC 2D, Theta*, Hybrid-A*를 고르는 기준과, 길이 거칠면 계획기를 바꾸기 전에 다듬기를 먼저 넣으라는 조언을 줍니다.
- **13.3 우묵한 곳이 없는 높이: 거리장** (`ch13#s18-3`)
  - [Nav2 Servers and Data Flow](https://wimblerobotics.github.io/navigation/nav2-servers-and-data-flow/): 이 절 끝의 전역 계획과 지역 계획을 Nav2에서 어느 서버가 맡고, 목표가 속도 명령이 되기까지 어디를 지나는지 보여 줍니다. 계획기와 제어기가 서로 다른 비용 지도를 쓴다고 짚습니다.
  - [Nav2 Local Costmap Configuration](https://wimblerobotics.github.io/navigation/nav2-local-costmap-configuration/): 지역 계획이 보는 로봇 둘레의 비용 지도를 정하는 요령입니다. 창은 멈춤 거리와 돌 자리를 덮을 만큼만 잡고, 정해진 지도 대신 지금의 센서 값으로 채우라고 권합니다.
- **13.5 지름길과 3차 스플라인** (`ch13#s19-2`)
  - [Theta* Planner](https://wimblerobotics.github.io/navigation/theta-star-planner/): 13.5의 지름길처럼 격자 길의 꺾임을 줄이는 일을 계획 단계에서 하는 Theta* 계획기가 언제 쓸모 있는지 정리합니다.
- **13.5 사다리꼴 속도로 시간 매기기** (`ch13#s19-3`)
  - [Velocity Smoother for cmd_vel](https://wimblerobotics.github.io/navigation/velocity-smoother-for-cmd-vel/): 13.5의 사다리꼴처럼 속도와 가속 한계를 지키게 하는 일을 나가는 속도 명령을 다듬는 층으로 따로 두라는 점과, 너무 다듬으면 굼떠진다는 맞바꿈을 정리합니다.
    - 주의: 13.5는 길 전체에 미리 시각을 매기고, 이 글의 장치는 나가는 속도 명령을 그때그때 다듬습니다.
- **13.7 계획의 여유는 오차를 담는 그릇** (`ch13#s20-6`)
  - [ros2_control Design Patterns in Jazzy](https://wimblerobotics.github.io/hardware/ros2-control-design-patterns-in-jazzy/): 13.7이 실제 팔 프로그램의 마지막 단계로 든 ros2_control의 궤적 제어기가 하드웨어 인터페이스와 controller manager를 아우르는 더 큰 틀의 한 부분이라는 점을 정리합니다.
    - 주의: 글은 ROS 2 Jazzy 문서를 따르고, 이 과정은 Lyrical을 씁니다.

### 읽을 차례

1. [Nav2 Architecture and Tuning Guide](https://wimblerobotics.github.io/navigation/nav2-architecture-and-tuning-guide/): KB에는 팔의 경로 계획 글이 없고, 이 입구 글은 이동 로봇의 Nav2가 계획기, 제어기, 비용 지도, 행동 트리로 일을 나누는 구조를 보여 줍니다.
2. [Nav2 Costmap Architecture and Plugin Order](https://wimblerobotics.github.io/navigation/nav2-costmap-architecture-and-plugin-order/): 13.1의 격자 지도가 Nav2에서는 순서가 있는 여러 층을 겹친 비용 지도라는 점을 정리합니다.
3. [Nav2 Inflation Layer Tuning](https://wimblerobotics.github.io/navigation/nav2-inflation-layer-tuning/): 13.1처럼 장애물을 로봇 크기만큼 부풀리는 일을 장애물에서 멀어질수록 줄어드는 비용으로 하는 방식을 보여 줍니다.
4. [Nav2 Global Costmap Configuration](https://wimblerobotics.github.io/navigation/nav2-global-costmap-configuration/): 로봇의 크기를 반지름이나 다각형 풋프린트(footprint)로 계획용 격자 지도에 넣는 방식을 보여 줍니다.
5. [SMAC Planner Hybrid-A*](https://wimblerobotics.github.io/navigation/smac-planner-hybrid-a-star/): 13.1의 길쭉한 로봇처럼 방향과 회전 한계까지 넣어 길을 찾는 계획기를 소개합니다.
6. [NavFn Planner Basics and When to Use It](https://wimblerobotics.github.io/navigation/navfn-planner-basics-and-when-to-use-it/): 17차시 정리의 NavFn(다익스트라, use_astar로 A*)을 언제 쓰는지 정리합니다.
7. [Nav2 Planner Selection Guide](https://wimblerobotics.github.io/navigation/nav2-planner-selection-guide/): 로봇의 움직임 모양에 따라 계획기를 고르는 기준을 줍니다.
8. [Velocity Smoother for cmd_vel](https://wimblerobotics.github.io/navigation/velocity-smoother-for-cmd-vel/): 13.5의 사다리꼴처럼 속도와 가속 한계를 지키게 하는 일을 속도 명령을 다듬는 층으로 두는 방식을 보여 줍니다.

## 동적 창(DWA) 그림 풀이 (`dwa`)

### 절마다 바깥 참고

- **1 한눈에** (`dwa#glance`)
  - [DWB Controller Basics and Tuning](https://wimblerobotics.github.io/navigation/dwb-controller-basics-and-tuning/): 표본으로 만든 궤적을 크리틱(critic)으로 채점해 가장 좋은 것을 고르는 Nav2의 지역 제어기 DWB를 소개합니다. 1절의 굴려 보기, 점수 매기기, 고르기를 실제 이동 로봇에서 맡는 부품이며, 지역 비용 지도와 풋프린트(footprint)를 함께 조정하라고 권합니다.
    - 주의: 글은 Nav2를 쓰는 이동 로봇을 다룹니다. 수업 코드는 Nav2 없이 같은 생각을 짧은 함수로 씁니다.
- **5 점수 매기고 고르기** (`dwa#score`)
  - [DWB Critics and Scoring](https://wimblerobotics.github.io/navigation/dwb-critics-and-scoring/): 5절의 세 항처럼 DWB의 움직임도 크리틱의 점수와 그 무게가 정한다는 점을 짚습니다. 무게는 서로 얽혀 있으니 몇 개씩만 바꾸고 같은 장면에서 다시 보라는 요령을 줍니다.
- **6 한 주기씩 돌려 보기: 창이 로봇을 따라갑니다** (`dwa#loop`)
  - [Nav2 Controller Frequency and Timing](https://wimblerobotics.github.io/navigation/nav2-controller-frequency-and-timing/): 6절의 0.1초 주기처럼 지역 제어기가 명령을 내는 빠르기를 계산 여유와 센서 자료의 신선도에 맞춰 정하라고 합니다. 설정값을 믿기보다 실제 고리의 빠르기와 지연을 재라고 권합니다.

### 읽을 차례

1. [Nav2 Controller Selection Guide](https://wimblerobotics.github.io/navigation/nav2-controller-selection-guide/): Nav2의 지역 제어기 MPPI, DWB, RPP를 계산 비용과 장애물 환경으로 견주는 입구 글입니다. DWB는 그 가운데 중간의 선택으로 나옵니다.
2. [DWB Controller Basics and Tuning](https://wimblerobotics.github.io/navigation/dwb-controller-basics-and-tuning/): DWB가 표본 궤적을 크리틱으로 채점해 고르는 지역 제어기라는 점과 조정할 때 함께 볼 것을 정리합니다.
3. [DWB Critics and Scoring](https://wimblerobotics.github.io/navigation/dwb-critics-and-scoring/): 크리틱과 그 무게가 DWB의 움직임을 정한다는 점과 무게를 맞추는 요령을 줍니다. 5절의 무게 막대와 견주어 읽습니다.
4. [Nav2 Controller Frequency and Timing](https://wimblerobotics.github.io/navigation/nav2-controller-frequency-and-timing/): 6절의 주기를 실제 로봇에서 정할 때 계산 여유, 센서, 지연을 함께 보라는 점을 정리합니다.

## 팀프로젝트 따라잡기 (`team`)

### 절마다 바깥 참고

- **4일차 장면과 시스템 구조** (`team#day4`)
  - [World Building for Gazebo](https://wimblerobotics.github.io/devops/world-building-for-gazebo/): 4일차의 장면 구성표처럼 장면을 시험할 행동에 맞춰 단순하게 짓고, 장면마다 무엇을 확인하려는지 적고, 코드처럼 버전을 관리하라는 요령을 줍니다.
    - 주의: Gazebo 기준 글이지만 요령은 이 프로젝트의 MuJoCo 장면에도 같습니다.
  - [GZ ROS 2 Bridge Basics](https://wimblerobotics.github.io/devops/gz-ros2-bridge-basics/): 4일차 구조의 simulator 노드처럼 시뮬레이터와 ROS 2 그래프 사이의 경계는 토픽 이름, 메시지 타입, 방향을 분명히 적고 그 경계만 따로 시험하라는 요령을 줍니다.
    - 주의: 글은 Gazebo와 ROS 2를 잇는 다리(bridge)를 다루고, 이 프로젝트에서는 MuJoCo를 감싼 simulator 노드가 그 자리에 섭니다.
  - [ROS 2 Actions for Long-Running Robot Tasks](https://wimblerobotics.github.io/software/ros2-actions-for-long-running-robot-tasks/): 4일차 구조 문서가 다음 걸음으로 둔 MoveArm 액션을 설계할 때 목표 검사, 피드백 주기, 취소, 결과의 뜻을 미리 정하고 취소를 정상 경로로 다루라는 요령을 줍니다.
- **7일차 구동·센서·BOM** (`team#day7`)
  - [Power Management for Mobile Robots](https://wimblerobotics.github.io/hardware/power-management-for-mobile-robots/): 7일차의 전력 예산을 넓혀, 최대 부하에서 실제 전류를 재고 전원이 모자랄 때 줄이거나 끌 장치를 미리 정하며 까닭 모를 재시동을 일찍 전원 문제로 의심하라는 요령을 줍니다.
    - 주의: 글은 배터리로 다니는 이동 로봇을 다루며, 7일차 교안의 로봇 B가 그런 경우입니다.
  - [Emergency Stop Integration](https://wimblerobotics.github.io/hardware/emergency-stop-integration/): 7일차의 규칙(비상 정지는 모터 전원만 끊음)처럼 비상 정지는 ROS 2가 멈춰도 움직임을 막는 하드웨어 경로여야 한다는 점과, 소프트웨어에 그 상태를 알리고 풀린 뒤 다시 시작하는 절차를 정하라는 점을 정리합니다.
  - [Simulated Sensors in Gazebo](https://wimblerobotics.github.io/devops/simulated-sensors-in-gazebo/): 7일차처럼 센서의 자리와 사양을 렌더링으로 확인할 때, 시뮬레이터의 센서는 이상적이므로 잡음, 지연, 시야각, 좌표계를 따로 챙기고 통과한 결과를 실물 준비의 증거 하나로만 보라고 권합니다.
    - 주의: Gazebo 기준 글이지만 원칙은 이 프로젝트의 MuJoCo 카메라에도 같습니다.
- **8일차 동작 설계와 위험성 평가** (`team#day8`)
  - [Recovery Behavior Trees in Nav2](https://wimblerobotics.github.io/navigation/recovery-behavior-trees-in-nav2/): 8일차의 실패와 복구처럼 복구 동작마다 그것이 맡을 실패를 짝짓고, 끝없이 되풀이하지 않게 다음 단계로 넘기는 길을 분명히 하라는 원칙을 Nav2의 행동 트리(behavior tree)로 보여 줍니다.
    - 주의: 이 과정은 같은 일을 상태 기계와 전이표로 설계합니다.
  - [Hardware Watchdogs and Heartbeats](https://wimblerobotics.github.io/hardware/hardware-watchdogs-and-heartbeats/): 8일차 대책의 막는 장치인 감시견(watchdog)에서 신호 주기와 시간 제한을 설계 값으로 정하고, 프로세스를 죽이거나 통신을 끊어 실제로 시험하라는 원칙을 정리합니다.
  - [Collision Monitor and Safety Polygons](https://wimblerobotics.github.io/navigation/collision-monitor-and-safety-polygons/): 8일차 교안 로봇 B의 앞 0.3 m 멈춤처럼 늘 감시하는 정지 조건을 계획과 따로 도는 마지막 보호 층으로 두고, 그 구역을 로봇 모양, 멈추는 거리, 센서가 덮는 범위에 맞추라는 원칙을 정리합니다.
    - 주의: 글은 Nav2의 이동 로봇을 다루며, 이 프로젝트에서는 손끝의 작업 영역 검사(S-01)가 같은 몫을 맡습니다.
- **9일차 구조 설계와 개발 기준** (`team#day9`)
  - [ROS 2 Testing Strategy](https://wimblerobotics.github.io/devops/ros2-testing-strategy/): 9일차의 다섯 수준처럼 시험마다 답하는 질문이 다르다는 관점에서, 단위 시험은 빠른 확인에, launch와 통합 시험은 노드 사이의 경계에 쓰고 가장 값진 시험은 지속 통합(continuous integration, CI)에 두라고 권합니다.
  - [Simulation Testing Workflows](https://wimblerobotics.github.io/devops/simulation-testing-workflows/): 9일차의 시스템 시험(T)과 조건 시험(C)을 시뮬레이션으로 돌릴 때, 장면을 되풀이할 수 있게 하고 기대 결과와 묶으며 시뮬레이션이 무엇까지 확인하는지 적어 두라는 요령을 줍니다.
  - [GitHub Actions for ROS 2](https://wimblerobotics.github.io/devops/github-actions-for-ros2/): 9일차에 모은 시험을 GitHub Actions로 자동으로 돌리는 다음 걸음으로, 빌드, 시험, 형식, 의존성처럼 자주 깨지는 핵심 검사부터 시작하라고 권합니다.

### 읽을 차례

1. [World Building for Gazebo](https://wimblerobotics.github.io/devops/world-building-for-gazebo/): Gazebo 기준 글이지만, 4일차의 장면 구성표처럼 장면을 시험 목적에 맞춰 짓고 버전을 관리하라는 요령은 MuJoCo 장면에도 같습니다.
2. [GZ ROS 2 Bridge Basics](https://wimblerobotics.github.io/devops/gz-ros2-bridge-basics/): 4일차의 simulator 노드처럼 시뮬레이터와 ROS 2 사이의 경계를 따로 시험하라는 요령을 Gazebo의 다리(bridge)를 예로 설명합니다.
3. [ROS 2 Actions for Long-Running Robot Tasks](https://wimblerobotics.github.io/software/ros2-actions-for-long-running-robot-tasks/): 4일차 구조 문서가 다음 걸음으로 둔 MoveArm 액션을 설계할 때 미리 정할 것을 알려 줍니다.
4. [Emergency Stop Integration](https://wimblerobotics.github.io/hardware/emergency-stop-integration/): 7일차의 비상 정지 규칙을 하드웨어 경로와 소프트웨어 상태로 나눠 정리합니다.
5. [Behavior Trees for Nav2 and Robot Autonomy](https://wimblerobotics.github.io/navigation/behavior-trees-for-nav2-and-robot-autonomy/): 8일차의 상태 기계가 맡는 판단과 복구를 Nav2는 행동 트리(behavior tree)로 짜므로, 견주어 읽을 입구 글입니다.
6. [Hardware Watchdogs and Heartbeats](https://wimblerobotics.github.io/hardware/hardware-watchdogs-and-heartbeats/): 8일차 대책의 감시견(watchdog)에서 시간 값을 설계로 정하고 실제로 끊어 보며 시험하라고 권합니다.
7. [ROS 2 Testing Strategy](https://wimblerobotics.github.io/devops/ros2-testing-strategy/): 9일차의 다섯 수준처럼 시험마다 답하는 질문이 다르다는 관점을 줍니다.
8. [Simulation Testing Workflows](https://wimblerobotics.github.io/devops/simulation-testing-workflows/): 9일차의 시스템 시험과 조건 시험을 시뮬레이션에서 되풀이할 수 있게 짜는 요령을 줍니다.
