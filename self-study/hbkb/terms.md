# 용어 기준 (HB Robotics Knowledge Base)

2026-12-29에 만들었습니다. 지식 베이스(HB Robotics Knowledge Base, https://wimblerobotics.github.io/)를 로봇 수업 자습서의 영어 용어 기준으로 삼은 표입니다. `hbkb/tools/make_terms.py`가 `terms.json`과 이 파일을 씁니다. 손으로 고치지 말고 그 스크립트의 SPEC을 고친 뒤 다시 돌립니다.

## 규칙

1. 영어 용어는 지식 베이스(HB Robotics Knowledge Base)가 본문에 쓰는 꼴을 따릅니다. 글 제목과 소제목의 대문자 꼴은 보지 않고, 문장 첫머리의 대문자는 같은 꼴로 봅니다.
2. 지식 베이스 안에서 꼴이 갈리면 태그 용어집(Tag Glossary)의 꼴을, 거기에 없으면 더 많은 글이 쓰는 꼴을 따릅니다. 어느 쪽을 따랐는지는 그 용어의 비고에 적습니다.
3. ROS의 이름(패키지, 노드, 토픽, 도구, 플러그인. 예: ros2_control, robot_state_publisher, tf2, cmd_vel, Smac)과 제품 이름은 만든 쪽의 철자 그대로 씁니다. 지식 베이스가 다르게 적으면 비고에 적습니다. apt 패키지 이름(robot-state-publisher)처럼 하이픈을 쓰는 이름도 그 철자 그대로입니다.
4. 한국어 용어는 수업의 말(원고와 교안)을 따릅니다. 지식 베이스에는 한국어가 없기 때문입니다. 수업에 분명한 한국어가 없으면 번역어를 만들지 않고 영어를 그대로 씁니다(2026-12-23에 정했습니다). 수업의 말이 둘로 갈리면 교안과 원고가 더 많이 쓰는 말을 따르고 비고에 그렇게 적습니다. 다른 말이 우리 페이지에 남아 있으면 ko_variants에 적습니다.
5. 두 용어는 2026-12-15에 따로 정했고 위 규칙보다 먼저입니다. world frame은 월드 좌표계로, 그 좌표는 월드 좌표로 씁니다. point cloud는 한국어 글에서도 Point Cloud로 씁니다. 원고와 교안의 세계 좌표계와 점구름은 그 글을 그대로 옮길 때만 씁니다.
6. 지식 베이스가 줄여 쓰는 말을 우리 페이지가 풀어 쓴 꼴(emergency stop, extended Kalman filter, single-board computer, teleoperation)은 맞는 꼴로 봅니다.
7. 영어의 관례대로 명사로 쓸 때는 띄어 쓰고 다른 명사를 꾸밀 때는 하이픈으로 잇습니다(open loop, open-loop controller). 지식 베이스도 그렇게 씁니다(differential drive, differential-drive robot).
8. 교안, 원고, 시험 문제, 채용 공고, 코드, 다른 글의 제목, 프로그램 화면의 이름(RViz의 Fixed Frame)을 옮긴 곳은 출처의 꼴을 그대로 둡니다. 페이지의 제목에는 앵커가 걸려 있어서 고치지 않고 deviations에만 적습니다.
9. 로보틱스 로드맵(Robotics Roadmap, https://woolimi.github.io/robotics-roadmap/)은 용어의 참고 사이트입니다. 정한 용어와 위 규칙이 먼저이고, 로드맵의 꼴이 다르면 이 표를 따릅니다. 영어 용어의 뜻을 쉬운 우리말로 풀 때 참고합니다. 2026-12-23에 더했습니다.

## 표 읽는 법

- 영어: 기준 꼴입니다. 지식 베이스의 다른 꼴: 지식 베이스 본문에 나온 다른 꼴과 횟수입니다. 백틱으로 싼 것은 코드에 나온 꼴입니다.
- 한국어: 수업의 말입니다. 수업에 분명한 한국어가 없는 용어는 영어를 그대로 적었습니다(넷째 규칙). 다른 한국어: 우리 페이지의 원본에 남아 있는 다른 말과 그 줄 수입니다.
- 지식 베이스 글: 그 용어를 가장 잘 다루는 글(많아야 셋)입니다. 주소는 https://wimblerobotics.github.io/ 뒤에 붙입니다.
- 우리 페이지: 사이트 순서로 그 용어(영어나 한국어)가 처음 나오는 절(처음)과, 장 페이지 가운데 가장 많이 쓰는 절(중심)입니다. 한국어(영어) 짝은 다섯 번으로 셌습니다. 페이지 첫머리(첫 절 앞)는 세지 않았고, 다른 뜻으로 쓰는 페이지를 뺀 것은 비고에 적었습니다. (없음)은 우리 페이지가 쓰지 않는 지식 베이스의 핵심 용어입니다.

## 플랫폼과 배포판 (Platform and Distribution)

지식 베이스의 태그 용어집에 있는 묶음입니다. 태그 용어집의 ros2, jazzy 묶음입니다. ROS 2의 배포판, 작업 공간, 빌드 도구를 여기에 둡니다.

| 영어 | 한국어 | 뜻 | 지식 베이스의 다른 꼴 | 지식 베이스 글 | 우리 페이지 | 비고 |
| --- | --- | --- | --- | --- | --- | --- |
| ROS 2 | ROS 2 | 로봇 프로그램을 노드로 나누고 메시지로 잇는 로봇 소프트웨어 플랫폼입니다. | ros2 1, `ros2` 10 | foundations/ros2-core-communication-and-execution/<br>foundations/ros2-topics-and-pub-sub-patterns/<br>devops/bootstrapping-a-jazzy-workspace/ | ch2#transforms-inverse (처음)<br>team#draft-architecture (중심) | 지식 베이스가 본문에서 이름을 대는 배포판은 Jazzy뿐이고, 수업은 ROS 2 Lyrical(컨테이너 python-book-ros:lyrical)을 씁니다. 붙여 쓴 ros2는 명령 이름입니다. |
| Jazzy | Jazzy | 2024년에 나온 ROS 2의 장기 지원 배포판 이름입니다. | `jazzy` 1 | devops/jazzy-desktop-and-sbc-setup-for-robots/<br>devops/bootstrapping-a-jazzy-workspace/<br>hardware/ros2-control-design-patterns-in-jazzy/ | ch5#s19 (처음)<br>ch7#ros2-control-check (중심) | 지식 베이스는 사이트 전체의 배포판을 정해 두지 않았습니다. 본문에 배포판 이름이 나오는 31쪽은 모두 Jazzy를 적습니다. 수업은 그다음 장기 지원 배포판 Lyrical Luth를 씁니다. 배포판이 다르면 패키지 이름과 기본값이 다를 수 있습니다. |
| distribution | 배포판 | 함께 시험하고 함께 내놓는 ROS 2 패키지 묶음과 그 판의 이름입니다. | distro 1 | devops/bootstrapping-a-jazzy-workspace/<br>devops/github-actions-for-ros2/<br>devops/workspace-overlays-and-package-precedence/ | ch5#s19 (처음) | 지식 베이스는 줄임말 distro도 씁니다. |
| workspace | 작업 공간 | ROS 2 패키지의 소스를 모아 colcon으로 빌드하는 폴더입니다. | `workspaces` 1 | devops/bootstrapping-a-jazzy-workspace/<br>devops/colcon-workspace-discipline/<br>devops/workspace-overlays-and-package-precedence/ | ch5#s22 (처음) | 우리 3장(day2)은 작업 공간(workspace)을 팔의 손끝이 닿는 범위라는 뜻으로 쓰고, 6장과 13장은 같은 작업 공간을 task space에 씁니다. 지식 베이스의 workspace는 폴더 뜻뿐이어서 우리 페이지는 5장만 셉니다. |
| overlay | overlay | 이미 설치한 환경(underlay) 위에 내 작업 공간을 겹쳐 올려 그 패키지가 먼저 쓰이게 하는 방식입니다. |  | devops/workspace-overlays-and-package-precedence/<br>devops/colcon-workspace-discipline/ | (없음) | 수업 자료에 한국어 용어가 없어 영어로 씁니다. 지식 베이스의 RViz 글에 나오는 overlay는 화면 위에 겹쳐 그리는 표시라는 다른 뜻입니다. |
| colcon | colcon | 작업 공간의 여러 패키지를 순서에 맞게 빌드하는 ROS 2의 빌드 도구입니다. |  | devops/colcon-workspace-discipline/ | ch5#s19 (처음) |  |
| package | 패키지 | 노드, 실행 파일, 설정을 한데 묶어 빌드하고 나눠 주는 ROS 2의 단위입니다. | `packages` 4 | software/package-xml-cmakelists-and-python-package-structure/<br>devops/workspace-overlays-and-package-precedence/<br>devops/colcon-workspace-discipline/ | day2#inverse-kinematics-moveit (처음)<br>ch5#s22 (중심) | 파이썬의 패키지(import로 불러오는 폴더)와 이름이 같습니다. |
| entry point | 진입점 | 패키지를 설치하면 실행 명령이 되도록 setup.py에 적는 함수 자리입니다. | entry-point 1 | software/package-xml-cmakelists-and-python-package-structure/<br>software/writing-rclpy-nodes/ | ch5#terms (처음)<br>team#draft-platform (중심) | 우리 5장은 entry point(console_scripts)로 씁니다. |

## 주요 기술 영역: 소프트웨어와 ROS 2 통신 (Major Technical Areas: software)

지식 베이스의 태그 용어집에 있는 묶음입니다. 태그 용어집의 주요 기술 영역 가운데 software입니다. 노드 사이 통신의 기본 용어를 둡니다. 수업은 5장(ROS 2)에서 다룹니다.

| 영어 | 한국어 | 뜻 | 지식 베이스의 다른 꼴 | 지식 베이스 글 | 우리 페이지 | 비고 |
| --- | --- | --- | --- | --- | --- | --- |
| node | 노드 | 한 가지 일을 맡아 메시지를 주고받는 ROS 2 프로그램의 단위입니다. | Nodes 1 | software/writing-rclpy-nodes/<br>software/writing-rclcpp-nodes/<br>software/lifecycle-nodes-and-managed-startup/ | ch4#next (처음)<br>team#draft-architecture (중심) | 우리 11장은 같은 노드를 포즈 그래프의 꼭짓점에도 씁니다. 지식 베이스의 행동 트리 글에 나오는 node는 나무의 마디라는 다른 뜻입니다. |
| topic | 토픽 | 발행자가 보내고 구독자가 받는, 이름이 붙은 메시지 통로입니다. | `TOPIC` 1 | foundations/ros2-topics-and-pub-sub-patterns/<br>navigation/nav2-architecture-and-tuning-guide/<br>perception/vision-depth-and-lidar-pipelines/ | ch4#next (처음)<br>ch5#next (중심) |  |
| service | 서비스 | 요청 한 번에 응답 한 번을 돌려주는 ROS 2의 통신 방식입니다. |  | software/ros2-services-without-deadlocks/<br>foundations/ros2-core-communication-and-execution/<br>software/custom-ros2-interfaces/ | day2#inverse-kinematics-moveit (처음)<br>ch5#s21 (중심) | QoS(Quality of Service)와 DDS(Data Distribution Service)의 Service는 이름의 일부입니다. 지식 베이스의 systemd 글에 나오는 service는 운영체제가 띄워 관리하는 프로그램이라는 다른 뜻입니다. |
| action | 액션 | 목표를 받아 오래 걸리는 일을 하며 중간 피드백과 결과를 돌려주고 취소도 받는 통신 방식입니다. | Action 1, Actions 1 | software/ros2-actions-for-long-running-robot-tasks/<br>foundations/ros2-core-communication-and-execution/<br>navigation/rviz-goals-bt-navigator-and-nav2-flow/ | ch4#next (처음)<br>ch5#s22 (중심) | 지식 베이스의 BT action node(행동 트리의 행동 노드)와 GitHub Actions는 다른 뜻입니다. |
| parameter | 파라미터 | 노드를 다시 짓지 않고 바꿀 수 있는 이름 붙은 설정값입니다. |  | software/parameter-handling-and-runtime-reconfiguration/<br>navigation/nav2-yaml-parameter-structure/<br>navigation/nav2-costmap-architecture-and-plugin-order/ | ch5#before (처음)<br>ch5#s21 (중심) | 우리 페이지는 파이썬 함수의 인자에는 매개변수를 씁니다. 교안도 ROS 2에서는 파라미터로 씁니다. 3장의 DH 매개변수(DH parameters)처럼 다른 뜻으로 쓰는 페이지는 세지 않았습니다. |
| message | 메시지 | 토픽, 서비스, 액션으로 오가는, 정해진 꼴의 데이터입니다. |  | foundations/ros2-topics-and-pub-sub-patterns/<br>software/custom-ros2-interfaces/<br>software/timestamp-discipline-and-message-synchronization/ | ch2#transforms-quaternion (처음)<br>ch5#s20 (중심) | 4장의 오류 메시지는 다른 뜻이어서 세지 않았습니다. |
| interface | 인터페이스 | 메시지, 서비스, 액션의 꼴을 적은 정의, 또는 부품 사이의 약속입니다. |  | software/custom-ros2-interfaces/<br>hardware/motor-controller-interfaces/<br>hardware/diff-drive-base-control-with-ros2-control-and-arduino/ | ch5#s22 (처음)<br>team#day9 (중심) | 팀 프로젝트의 인터페이스 표(ICD)는 부품 사이의 약속이라는 뜻입니다. |
| interface package | 인터페이스 패키지 | 메시지, 서비스, 액션의 꼴을 적은 파일(.msg, .srv, .action)만 담는 패키지입니다. | interface-package 1 | software/custom-ros2-interfaces/<br>software/package-xml-cmakelists-and-python-package-structure/ | ch5#before (처음)<br>ch5#terms (중심) |  |
| publisher | 발행자 | 토픽에 메시지를 내보내는 쪽입니다. |  | foundations/ros2-topics-and-pub-sub-patterns/<br>software/writing-rclpy-nodes/ | ch5#s19 (처음)<br>ch5#s20 (중심) |  |
| subscriber | 구독자 | 토픽의 메시지를 받아 콜백으로 처리하는 쪽입니다. | subscription 4, subscriptions 2 | foundations/ros2-topics-and-pub-sub-patterns/<br>foundations/qos-profiles-and-compatibility/<br>navigation/nav2-static-layer-and-map-ingestion/ | ch5#s19 (처음)<br>ch5#s20 (중심) | 지식 베이스는 rclpy가 만드는 객체를 subscription으로도 씁니다. |
| callback | 콜백 | 메시지가 오거나 타이머가 울릴 때 실행기가 불러 주도록 맡겨 둔 함수입니다. |  | software/executors-callback-groups-and-concurrency/<br>software/ros2-tracing-and-performance-analysis/<br>foundations/ros2-core-communication-and-execution/ | ch5#s19 (처음)<br>ch5#s22 (중심) |  |
| callback group | 콜백 그룹 | 같이 돌아도 되는지를 정해 실행기에 알려 주는 콜백의 묶음입니다. | callback-group 3 | software/executors-callback-groups-and-concurrency/<br>foundations/ros2-core-communication-and-execution/<br>software/ros2-services-without-deadlocks/ | ch5#s21 (처음)<br>ch5#s22 (중심) | rclpy의 MutuallyExclusiveCallbackGroup과 ReentrantCallbackGroup은 코드 이름입니다. |
| executor | 실행기 | 준비된 콜백을 골라 스레드에서 실행하는 객체입니다. |  | software/executors-callback-groups-and-concurrency/<br>foundations/ros2-core-communication-and-execution/<br>software/ros2-tracing-and-performance-analysis/ | ch5#before (처음)<br>ch5#s22 (중심) | 교안과 5.7절 제목은 rclpy의 클래스 이름 그대로 Executor로 씁니다. SingleThreadedExecutor와 MultiThreadedExecutor는 코드 이름입니다. |
| GIL | GIL | 파이썬 인터프리터가 한 번에 한 스레드만 파이썬 코드를 실행하게 하는 잠금입니다. |  | software/executors-callback-groups-and-concurrency/<br>software/writing-rclpy-nodes/ | midterm2#q104 (처음)<br>midterm2#q109 (중심) | 지식 베이스는 rclpy의 여러 스레드 실행기가 계산을 나눠도 빨라지지 않는 까닭으로 말합니다. 우리 페이지는 시험 대비 파이썬 문항에서 다룹니다. |
| rclpy | rclpy | ROS 2 노드를 파이썬으로 짜는 클라이언트 라이브러리입니다. |  | software/writing-rclpy-nodes/ | ch5#before (처음)<br>ch5#s19 (중심) | C++ 판은 rclcpp입니다. |
| QoS | QoS | 신뢰성, 기록 깊이, 지속성처럼 메시지를 어떻게 전할지 정하는 약속의 묶음입니다. |  | foundations/qos-profiles-and-compatibility/<br>software/message-filters-and-time-synchronized-sensors/<br>foundations/ros2-core-communication-and-execution/ | ch5#s19 (처음)<br>ch5#next (중심) | 우리 5장은 QoS(Quality of Service, 서비스 품질)로 풉니다. |
| reliability | 신뢰성 | 메시지를 다시 보내서라도 꼭 전할지(RELIABLE), 놓쳐도 될지(BEST_EFFORT) 정하는 QoS 정책입니다. |  | foundations/qos-profiles-and-compatibility/ | ch5#s21 (처음) | 우리 페이지는 정책의 값을 rclpy의 이름 RELIABLE, BEST_EFFORT로 씁니다. 지식 베이스도 QoS 글에서 코드 이름 BEST_EFFORT로 씁니다. 다른 글의 reliability는 믿을 만하다는 일반적인 뜻이어서 글 목록에 넣지 않았습니다. |
| durability | 지속성 | 늦게 온 구독자에게 지난 메시지를 줄지(TRANSIENT_LOCAL) 말지(VOLATILE) 정하는 QoS 정책입니다. |  | foundations/qos-profiles-and-compatibility/<br>navigation/nav2-static-layer-and-map-ingestion/ | ch5#s21 (처음) | 우리 페이지는 값을 rclpy의 이름 TRANSIENT_LOCAL, VOLATILE로 씁니다. 지식 베이스도 코드 이름 TRANSIENT_LOCAL로 쓰고, 본문에는 transient-local이 한 번 나옵니다. |
| namespace | 네임스페이스<br>다른 한국어: 이름공간 1줄 | 노드와 토픽의 이름 앞에 붙여 같은 이름끼리 섞이지 않게 나누는 이름입니다. |  | foundations/ros2-topics-and-pub-sub-patterns/<br>navigation/nav2-yaml-parameter-structure/<br>software/launch-files-patterns-and-pitfalls/ | ch5#s20 (처음) | 교안은 네임스페이스로, 원고는 이름공간으로 씁니다. 로봇 교안과 파이썬 교안이 모두 쓰는 네임스페이스를 따릅니다. |
| remapping | remapping | 코드를 고치지 않고 실행할 때 토픽이나 노드의 이름을 바꿔 잇는 일입니다. |  | navigation/nav2-yaml-parameter-structure/ | (없음) | 수업 자료에 한국어 용어가 없어 영어로 씁니다. 지식 베이스의 행동 트리 글에 나오는 blackboard remapping은 다른 뜻입니다. |
| launch file | launch 파일 | 여러 노드를 네임스페이스, 파라미터, 인자와 함께 한 번에 띄우는 파일입니다. | launch-file 3 | software/launch-files-patterns-and-pitfalls/<br>software/ros2-tracing-and-performance-analysis/<br>devops/sim-time-management/ | ch5#s23 (처음) |  |
| launch argument | launch 인자 | launch 파일을 실행할 때 명령줄에서 넘겨 바꾸는 값입니다. |  | software/launch-files-patterns-and-pitfalls/<br>navigation/nav2-yaml-parameter-structure/ | ch5#s23 (처음) |  |
| lifecycle node | lifecycle node | 설정, 활성화, 비활성화 같은 정해진 상태를 차례로 거치는 노드입니다. | lifecycle-node 1 | software/lifecycle-nodes-and-managed-startup/<br>foundations/ros2-core-communication-and-execution/ | ch8#kalman-filter-start (처음) | 수업 자료에 한국어 용어가 없어 영어로 씁니다. Nav2의 서버들이 이 노드라서 지식 베이스가 자주 씁니다. |
| timer | 타이머 | 정해진 주기마다 콜백을 부르는 ROS 2의 시계 장치입니다. |  | foundations/ros2-time-duration-and-sim-time/<br>software/executors-callback-groups-and-concurrency/<br>foundations/ros2-topics-and-pub-sub-patterns/ | ch5#s19 (처음)<br>ch5#s22 (중심) |  |
| serialization | 직렬화 | 메시지를 보낼 수 있는 바이트 줄로 바꾸는 일입니다. |  | software/component-composition-for-high-bandwidth-pipelines/ | ch5#s20 (처음) |  |
| deadlock | 교착 | 둘 이상이 서로를 기다려 영원히 멈춘 상태입니다. |  | software/ros2-services-without-deadlocks/<br>foundations/ros2-core-communication-and-execution/<br>software/executors-callback-groups-and-concurrency/ | ch5#s21 (처음) | 우리 5장은 교착과 교착 상태를 함께 씁니다. |

## 주요 기술 영역: URDF, TF, RViz (Major Technical Areas: urdf, tf, rviz)

지식 베이스의 태그 용어집에 있는 묶음입니다. 태그 용어집의 주요 기술 영역 가운데 urdf, tf, rviz입니다. 수업은 6장(URDF)에서 다룹니다.

| 영어 | 한국어 | 뜻 | 지식 베이스의 다른 꼴 | 지식 베이스 글 | 우리 페이지 | 비고 |
| --- | --- | --- | --- | --- | --- | --- |
| URDF | URDF | 로봇의 링크와 관절, 모양, 질량을 XML로 적는 ROS의 로봇 설명 형식입니다. | `urdf` 1 | foundations/urdf-as-a-frame-translation-system/<br>foundations/urdf-fundamentals/<br>hardware/joint-types-and-limits-in-urdf/ | ch2#transforms-rotation (처음)<br>ch6#s28 (중심) | 우리 6장은 URDF(Unified Robot Description Format)로 풉니다. 형식의 이름이므로 대문자 그대로 둡니다. |
| xacro | xacro | 변수와 매크로로 반복을 줄여 URDF를 만들어 내는 XML 매크로 도구입니다. |  | foundations/xacro-macros-for-robot-models/<br>hardware/urdf-and-gazebo-plugins/<br>software/robot-state-publisher-and-joint-state-publisher/ | ch5#s19 (처음)<br>ch6#s26 (중심) |  |
| TF | TF | 로봇의 좌표계들과 그 사이 변환을 시각과 함께 나무 꼴로 관리하는 ROS의 좌표 변환 체계입니다. | `tf` 1 | foundations/tf2-transforms-and-lookups/<br>foundations/coordinate-frames-rep-105-and-navigation/<br>foundations/base-link-base-footprint-and-fixed-frame-choices/ | ch6#s24 (처음)<br>ch6#s27 (중심) | 지식 베이스는 본문에 TF로 쓰고 소문자 tf는 코드에만 있습니다. 교안은 TF tree처럼 대문자로도, tf 좌표계처럼 소문자로도 쓰고, 원고와 우리 6.8절 제목은 tf로 씁니다. 토픽 /tf와 /tf_static, 라이브러리 tf2는 코드 이름입니다. |
| tf2 | tf2 | TF를 계산하고 변환을 물어보는 ROS 2의 라이브러리입니다. |  | foundations/tf2-transforms-and-lookups/ | ch2#transforms-inverse (처음)<br>ch6#s27 (중심) | 지식 베이스는 글 제목과 링크에서 TF2로도 씁니다. 라이브러리 이름은 tf2입니다. |
| TF tree | TF tree | 부모와 자식 좌표계를 변환으로 이은 나무 꼴의 구조입니다. |  | foundations/coordinate-frames-rep-105-and-navigation/<br>foundations/tf2-transforms-and-lookups/<br>perception/lidar-driver-bringup-and-frame-alignment/ | ch6#s24 (처음)<br>ch6#s26 (중심) | 교안은 주로 영어 그대로 TF tree로 씁니다. 원고의 말은 좌표계 나무와 tf 나무로 갈려서 영어로 씁니다. |
| RViz | RViz | 로봇 모델, 좌표계, 센서 데이터, 경로를 한 화면에 보여 주는 ROS의 시각화 도구입니다. | `rviz` 2 | navigation/nav2-rviz-tools-and-debug-views/<br>software/foxglove-and-rviz-role-separation/<br>software/custom-rviz-overlays/ | ch5#s19 (처음)<br>ch6#s27 (중심) | 실행 파일 이름은 rviz2입니다. 태그 용어집도 rviz2보다 rviz를 권합니다. |
| fixed frame | fixed frame | RViz가 모든 것을 그 좌표계 기준으로 그리는 기준 좌표계입니다. |  | foundations/base-link-base-footprint-and-fixed-frame-choices/<br>navigation/docking-and-semantic-navigation-in-nav2/ | ch6#s27 (처음) | 수업 자료에 한국어 용어가 없어 영어로 씁니다. RViz 화면의 설정 이름은 Fixed Frame입니다. |
| robot_state_publisher | robot_state_publisher | URDF와 관절 각도를 받아 링크 사이 변환을 TF로 내보내는 노드입니다. |  | software/robot-state-publisher-and-joint-state-publisher/<br>foundations/coordinate-frames-rep-105-and-navigation/<br>hardware/joint-types-and-limits-in-urdf/ | ch6#s24 (처음)<br>ch6#s26 (중심) | apt 패키지 이름은 하이픈을 씁니다(5장의 robot-state-publisher). |
| joint_state_publisher | joint_state_publisher | 관절 각도를 /joint_states 토픽으로 내보내는 노드입니다. |  | software/robot-state-publisher-and-joint-state-publisher/ | ch6#s26 (처음) |  |

## 주요 기술 영역: 위치 추정, 지도, SLAM (Major Technical Areas: localization, mapping, slam)

지식 베이스의 태그 용어집에 있는 묶음입니다. 태그 용어집의 주요 기술 영역 가운데 localization, mapping, slam입니다. 수업은 11장(SLAM)에서 다룹니다.

| 영어 | 한국어 | 뜻 | 지식 베이스의 다른 꼴 | 지식 베이스 글 | 우리 페이지 | 비고 |
| --- | --- | --- | --- | --- | --- | --- |
| SLAM | SLAM | 지도를 그리면서 그 지도 위의 자기 위치를 함께 찾는 일입니다. | `slam` 1 | navigation/slam-toolbox-online-mapping/<br>navigation/cartographer-tuning-for-2d-slam/<br>navigation/slam-toolbox-lifelong-mapping/ | ch7#next (처음)<br>ch11#s13-7 (중심) | 우리 11장은 SLAM(simultaneous localization and mapping, 동시적 위치 추정과 지도 작성)으로 풉니다. 지식 베이스는 풀어 쓰지 않습니다. |
| localization | 위치 추정 | 지도 위에서 로봇의 위치와 방향을 알아내는 일입니다. | `Localization` 1 | navigation/localization-state-estimation-and-frame-discipline/<br>navigation/amcl-tuning-in-nav2/<br>navigation/localization-recovery-patterns/ | ch2#transforms-odom (처음) |  |
| mapping | 매핑 | 로봇의 위치를 알고 센서 측정으로 주변의 지도를 만드는 일입니다. |  | navigation/slam-toolbox-online-mapping/<br>navigation/slam-toolbox-lifelong-mapping/<br>navigation/mapping-best-practices-for-mobile-robots/ | ch11#s11-goal (처음)<br>ch11#s12-4d (중심) | 교안은 매핑으로 씁니다(11.4절). 지도 작성은 SLAM을 풀어 쓴 이름(동시적 위치 추정과 지도 작성)에만 씁니다. 10장의 관절 매핑(joint mapping)은 대응시키기라는 다른 뜻이어서 세지 않았습니다. |
| loop closure | 루프 닫기 | 전에 와 본 곳에 다시 온 것을 알아보고 쌓인 오차를 한꺼번에 고치는 일입니다. | loop-closure 2 | navigation/loop-closure-what-it-fixes/<br>navigation/cartographer-tuning-for-2d-slam/ | ch11#s11-day (처음)<br>ch11#visual-slam-skeleton (중심) |  |
| scan matching | 스캔 정합 | 두 스캔을 겹쳐 그 사이의 움직임을 찾는 일입니다. |  | navigation/cartographer-tuning-for-2d-slam/ | ch11#before-1 (처음)<br>ch11#lidar-slam (중심) | 다른 명사를 꾸밀 때는 하이픈으로 잇습니다(11장 용어 표의 scan-matching odometry). |
| pose graph | 포즈 그래프 | 로봇의 자세를 꼭짓점으로, 자세 사이의 측정을 변으로 둔 그래프입니다. | pose-graph 2 | navigation/map-lifecycle-versioning-and-field-updates/ | ch11#before-3 (처음)<br>ch11#s13-goal (중심) |  |
| occupancy grid | 점유 격자 | 칸마다 막혔는지, 비었는지, 모르는지를 적은 격자 지도입니다. | OccupancyGrid 1 | navigation/ros2-map-formats-and-occupancy-grids/<br>navigation/nav2-speed-restricted-zones/ | ch8#more (처음)<br>ch11#s12-goal (중심) | ROS 메시지 이름은 OccupancyGrid입니다. |
| map server | map server | 저장한 지도 파일을 읽어 지도 토픽으로 내주는 Nav2의 서버입니다. | map-server 8, `map_server` 2 | navigation/map-server-configuration/<br>navigation/nav2-static-layer-and-map-ingestion/<br>navigation/map-lifecycle-versioning-and-field-updates/ | ch11#s13-7 (처음) | 수업 자료에 한국어 용어가 없어 영어로 씁니다. 우리 페이지는 패키지 이름 map_server로 씁니다. |
| SLAM Toolbox | SLAM Toolbox | 2차원 라이다로 지도를 만들고 포즈 그래프를 다듬는 ROS 2의 SLAM 패키지입니다. | `slam_toolbox` 2 | navigation/slam-toolbox-online-mapping/<br>navigation/slam-toolbox-lifelong-mapping/<br>navigation/localization-state-estimation-and-frame-discipline/ | ch8#kalman-filter-map (처음)<br>ch11#slam12-12 (중심) | 수업 자료에 한국어 용어가 없어 영어로 씁니다. 우리 페이지는 패키지 이름 slam_toolbox로 씁니다. |
| Cartographer | Cartographer | Google이 공개한, 라이다로 실시간 지도를 그리는 SLAM 라이브러리입니다. |  | navigation/cartographer-tuning-for-2d-slam/ | ch11#s12-field (처음)<br>ch11#lidar-slam (중심) |  |
| AMCL | 적응형 몬테카를로 위치 추정 | 파티클 필터로 미리 만든 지도 위의 위치를 찾는 Nav2의 위치 추정 노드입니다. |  | navigation/amcl-tuning-in-nav2/<br>foundations/coordinate-frames-rep-105-and-navigation/<br>navigation/localization-state-estimation-and-frame-discipline/ | ch8#s4 (처음)<br>ch11#particle-filter-start (중심) | 우리 8장과 11장의 용어 표는 adaptive Monte Carlo localization으로 풉니다. 11장 본문은 Nav2가 붙인 이름 Adaptive Monte-Carlo Localizer를 그대로 씁니다. |
| motion model | 움직임 모델 | 명령이나 오도메트리를 받아 다음 자세를 예측하는 모델입니다. | motion-model 2 | navigation/amcl-tuning-in-nav2/<br>navigation/smac-lattice-planner/ | ch8#before (처음)<br>ch8#s5 (중심) | 우리 8장은 칼만 필터의 예측에 쓰는 모델을 이 말로 부릅니다. 지식 베이스는 AMCL과 계획기 글에서 로봇이 움직이는 방식의 모델이라는 뜻으로 씁니다. |

## 주요 기술 영역: 하드웨어 (Major Technical Areas: hardware)

지식 베이스의 태그 용어집에 있는 묶음입니다. 태그 용어집의 주요 기술 영역 가운데 hardware입니다. 수업은 7장(하드웨어)에서 다룹니다. 지식 베이스는 바퀴 로봇의 하드웨어를 주로 다룹니다.

| 영어 | 한국어 | 뜻 | 지식 베이스의 다른 꼴 | 지식 베이스 글 | 우리 페이지 | 비고 |
| --- | --- | --- | --- | --- | --- | --- |
| microcontroller | 마이크로컨트롤러 | 모터와 센서를 정해진 시간 안에 다루는 작은 컴퓨터 칩입니다. |  | hardware/serial-protocols-between-ros2-and-microcontrollers/<br>hardware/ros2-hardware-integration-patterns/<br>hardware/diff-drive-base-control-with-ros2-control-and-arduino/ | ch6#terms-slides (처음)<br>ch7#s24 (중심) | 지식 베이스는 MCU로도 씁니다. |
| MCU | MCU | 마이크로컨트롤러(microcontroller unit)의 줄임말입니다. |  | hardware/diff-drive-base-control-with-ros2-control-and-arduino/<br>hardware/ros2-hardware-integration-patterns/<br>hardware/serial-protocols-between-ros2-and-microcontrollers/ | ch7#s21 (처음) |  |
| SBC | 단일 보드 컴퓨터 | 리눅스가 도는 기판 하나짜리 컴퓨터입니다. 라즈베리파이가 대표입니다. |  | devops/jazzy-desktop-and-sbc-setup-for-robots/<br>navigation/nav2-controller-selection-guide/<br>devops/ros2-multi-machine-networking-and-discovery/ | ch7#s24 (처음) | 우리 7장은 풀어 쓴 single-board computer로 씁니다. |
| Raspberry Pi | 라즈베리파이 | 리눅스가 도는 손바닥만 한 단일 보드 컴퓨터의 제품 이름입니다. | Raspberry-Pi 1 | devops/jazzy-desktop-and-sbc-setup-for-robots/<br>devops/ros2-multi-machine-networking-and-discovery/<br>navigation/gps-rtk-and-outdoor-navigation-in-ros2/ | ch6#s28 (처음)<br>ch7#s24 (중심) | 교안은 주로 라즈베리파이로 씁니다. |
| micro-ROS | micro-ROS | 마이크로컨트롤러 위에서 ROS 2 노드처럼 통신하게 해 주는 ROS 2의 판입니다. |  | hardware/micro-ros-setup/ | (없음) | 수업 자료에 한국어 용어가 없어 영어로 씁니다. |
| serial | 직렬 | 비트를 한 줄로 차례로 보내는 통신입니다. UART가 대표입니다. |  | hardware/serial-protocols-between-ros2-and-microcontrollers/<br>devops/udev-rules-for-robot-devices/<br>hardware/diff-drive-base-control-with-ros2-control-and-arduino/ | ch6#s28 (처음)<br>ch7#s22 (중심) | 우리 페이지는 직렬 통신으로도 씁니다. |
| I2C | I2C | 센서 여러 개를 두 가닥 선에 주소로 이어 레지스터를 읽고 쓰는 버스입니다. |  | hardware/i2c-sensors-with-ros2/ | ch7#s24 (처음) |  |
| firmware | 펌웨어 | 마이크로컨트롤러에 올려 하드웨어를 직접 다루는 프로그램입니다. |  | hardware/teensy-platformio-with-ros2/<br>navigation/imu-integration-for-mobile-robots/ | ch6#s28 (처음)<br>ch7#s21 (중심) |  |
| encoder | 엔코더 | 바퀴나 모터 축이 얼마나 돌았는지 재는 센서입니다. |  | hardware/encoder-odometry-math/<br>hardware/diff-drive-base-control-with-ros2-control-and-arduino/<br>hardware/ros2-hardware-integration-patterns/ | ch1#sensor (처음)<br>team#day7 (중심) | 교안은 엔코더로만 씁니다. 시험 대비 딥러닝 문항의 인코더(신경망의 encoder)는 다른 뜻입니다. |
| servo | 서보 | 목표 각도를 받아 스스로 되돌려 재며 그 각도를 지키는 모터입니다. |  | hardware/servo-control-patterns/ | day2#forward-kinematics-gap (처음)<br>ch7#s21 (중심) | 우리 페이지는 서보 모터로도 씁니다. |
| motor | 모터 | 전기로 축을 돌려 로봇을 움직이는 구동 장치입니다. |  | hardware/motor-controller-interfaces/<br>hardware/serial-protocols-between-ros2-and-microcontrollers/<br>hardware/diff-drive-base-control-with-ros2-control-and-arduino/ | ch1#sensor (처음)<br>team#day7 (중심) |  |
| actuator | 액추에이터 | 명령을 받아 힘이나 움직임을 내는 장치입니다. 모터가 대표입니다. |  | hardware/servo-control-patterns/<br>hardware/emergency-stop-integration/<br>hardware/hardware-abstraction-layers-in-ros2/ | ch1#sensor (처음)<br>ch4#s16 (중심) | 교안은 주로 액추에이터로 쓰고 구동기로도 씁니다. 원고는 액추에이터로 씁니다. |
| differential drive | 차동 구동 | 좌우 바퀴의 속도 차이로 방향을 바꾸는 바퀴 구동 방식입니다. | diff-drive 9, differential-drive 5, Diff-Drive 1 | hardware/diff-drive-base-control-with-ros2-control-and-arduino/<br>hardware/differential-drive-kinematics/<br>hardware/odometry-calibration-for-diff-drive/ | ch8#s5 (처음)<br>ch11#s11-2b (중심) | 지식 베이스는 줄임말 diff-drive도 쓰고, 꾸밀 때는 differential-drive robot처럼 하이픈으로 잇습니다. |
| wheel separation | 바퀴 사이 거리 | 차동 구동 로봇의 좌우 바퀴 사이 거리입니다. | track width 2, wheel-separation 1 | hardware/calibration-workflows-for-mobile-robots/<br>hardware/differential-drive-kinematics/<br>hardware/odometry-calibration-for-diff-drive/ | ch11#before-3 (처음)<br>ch14#path-tracking-drive (중심) | 지식 베이스는 track width(글 하나)와 wheel separation(글 하나)을 함께 씁니다. ROS의 diff_drive_controller 파라미터 이름 wheel_separation에 맞춰 이 꼴을 기준으로 둡니다. 우리 11장의 용어 표는 둘 다 적습니다. |
| caster | 공 바퀴 | 구동하지 않고 몸을 받쳐 주며 아무 방향으로나 구르는 바퀴입니다. |  | navigation/nav2-range-sensor-layer-for-close-obstacles/ | ch8#s5 (처음) | 지식 베이스의 RTK 글에 나오는 NTRIP caster는 보정 신호를 나눠 주는 서버라는 다른 뜻입니다. |
| slip | 미끄러짐 | 바퀴가 돈 만큼 몸이 나아가지 않는 일입니다. 오도메트리 오차의 큰 원인입니다. |  | hardware/differential-drive-kinematics/<br>hardware/wheel-odometry-models/<br>hardware/encoder-odometry-math/ | ch1#open-loop (처음)<br>ch8#s5 (중심) | 3장의 미끄러짐은 직동 관절이 축을 따라 움직인다는 다른 뜻이어서 세지 않았습니다. |
| backlash | 백래시 | 기어 이 사이의 틈(헐거움) 때문에 방향을 바꿀 때 축이 잠깐 헛도는 현상입니다. |  | navigation/velocity-smoother-for-cmd-vel/ | day2#forward-kinematics-gap (처음) |  |
| watchdog | 감시견 | 정해진 시간 안에 신호가 오지 않으면 안전한 상태로 바꾸는 장치나 코드입니다. |  | hardware/hardware-watchdogs-and-heartbeats/<br>software/diagnostics-aggregation-and-health-dashboards/<br>hardware/ros2-hardware-integration-patterns/ | ch1#avoidance (처음)<br>ch7#s25 (중심) | 팀 프로젝트의 안전 모듈 클래스 이름 Watchdog은 코드 이름입니다. |
| e-stop | 비상 정지 | 로봇을 곧바로 멈추는 장치나 명령입니다. | emergency stop 2, emergency-stop 1, estops 1, estop 1 | hardware/emergency-stop-integration/<br>hardware/ros2-hardware-integration-patterns/<br>hardware/motor-controller-interfaces/ | ch7#s25 (처음)<br>team#day7 (중심) | 지식 베이스는 e-stop으로 가장 많이 쓰고 emergency stop으로도 씁니다. 우리 7장과 팀 프로젝트 노트는 emergency stop으로 씁니다. 원고 1.7절은 비상 정지(E-stop)로 쓰고, 그 목록을 옮긴 시험 대비 190번 풀이도 그 꼴을 둡니다. |
| payload | 가반하중 | 로봇이 싣거나 손끝에 달고 움직일 수 있는 가장 큰 무게입니다. |  | hardware/collision-geometry-in-urdf/ | ch6#s28 (처음) | 지식 베이스의 직렬 통신 글에 나오는 payload는 패킷에 실린 데이터라는 다른 뜻입니다. |
| checksum | 체크섬 | 받은 바이트가 깨지지 않았는지 보려고 바이트들로 계산해 붙이는 값입니다. |  | hardware/serial-protocols-between-ros2-and-microcontrollers/ | ch7#s21 (처음)<br>ch7#s22 (중심) |  |
| CRC | CRC | 체크섬보다 오류를 잘 잡는, 나눗셈으로 계산하는 검사값입니다. |  | hardware/serial-protocols-between-ros2-and-microcontrollers/ | ch7#s22 (처음) |  |
| latency | 지연 | 보낸 때와 받아 쓸 때 사이에 걸리는 시간입니다. |  | navigation/nav2-controller-frequency-and-timing/<br>perception/compressed-image-transport-in-ros2/<br>devops/simulated-sensors-in-gazebo/ | ch1#closed-loop (처음)<br>ch20#sim2real-locomotion-noise (중심) | 교안은 지연으로 씁니다(USB 변환기 지연). |

## Nav2와 자율 주행 (Nav2 and Autonomy)

지식 베이스의 태그 용어집에 있는 묶음입니다. 태그 용어집의 nav2, behavior-trees, bt, planner, controller, costmaps, recovery 묶음입니다. 수업은 13장(경로 계획)에서 격자 탐색과 퍼텐셜 필드를 다루고 Nav2는 이름과 쓰임만 소개합니다.

| 영어 | 한국어 | 뜻 | 지식 베이스의 다른 꼴 | 지식 베이스 글 | 우리 페이지 | 비고 |
| --- | --- | --- | --- | --- | --- | --- |
| Nav2 | Nav2 | ROS 2의 이동 로봇 내비게이션 도구 모음입니다. | `nav2` 3 | navigation/nav2-architecture-and-tuning-guide/<br>navigation/custom-nav2-bt-plugins-and-configuration/<br>navigation/rviz-goals-bt-navigator-and-nav2-flow/ | ch8#s4 (처음)<br>ch13#path-planning-more (중심) | 교안은 ROS 2 내비게이션(Nav2)으로 쓰고 바퀴 로봇의 내비게이션 도구로 소개합니다. 원고 14장은 Nav2의 서버들을 수업의 부품과 짝지어 소개합니다. 지식 베이스는 바퀴 로봇을, 팀 프로젝트는 팔(SO-101)을 다룹니다. |
| navigation | 내비게이션 | 목표 자세까지 지도 위에서 길을 찾아 따라가는 일 전체입니다. | Navigation 5, `Navigation` 1 | navigation/docking-and-semantic-navigation-in-nav2/<br>navigation/gps-rtk-and-outdoor-navigation-in-ros2/<br>foundations/coordinate-frames-rep-105-and-navigation/ | ch7#next (처음)<br>ch13#s18-3 (중심) | 13장의 내비게이션 함수(navigation function)는 퍼텐셜 필드의 한 종류를 가리키는 다른 용어입니다. |
| behavior tree | 행동 트리 | 조건과 동작을 나무 꼴로 이어 로봇의 판단 순서를 적는 방법입니다. | behavior-tree 6, BehaviorTree 4, Behavior Trees 1, `behavior-trees` 2 | foundations/behavior-tree-ticks-status-and-control-flow/<br>navigation/behavior-tree-blackboard-patterns/<br>navigation/patrol-behavior-trees/ | ch13#path-planning (처음)<br>ch13#path-planning-tree (중심) | 원고 14장은 행동 트리(behavior tree)로 씁니다. 태그 용어집은 일반 주제에 behavior-trees, 구현 세부에 bt를 권합니다. 팀 프로젝트는 판단을 상태 기계(state machine)로 적습니다. |
| planner | 계획기 | 지도 위에서 시작에서 목표까지 경로를 찾는 부품입니다. |  | navigation/nav2-planner-selection-guide/<br>navigation/writing-custom-nav2-planner-plugins/<br>navigation/planner-benchmarking-in-nav2/ | ch13#before-4 (처음)<br>ch14#path-tracking-controller (중심) |  |
| global planner | 전역 계획 | 지도 전체를 보고 큰 길을 찾는 계획기입니다. |  | navigation/nav2-planner-selection-guide/<br>navigation/navfn-planner-basics-and-when-to-use-it/<br>navigation/smac-lattice-planner/ | ch13#s18-3 (처음) |  |
| local planner | 지역 계획 | 로봇 둘레만 보고 바로 다음 움직임을 정하는 부품입니다. |  | navigation/nav2-local-costmap-configuration/ | ch13#s18-3 (처음)<br>ch14#path-tracking-controller (중심) | Nav2는 이 부품을 controller라고 부릅니다. |
| controller | 제어기 | 목표와 현재 상태를 보고 명령을 계산하는 부품입니다. | `controllers` 1 | navigation/nav2-controller-selection-guide/<br>navigation/writing-custom-nav2-controller-plugins/<br>navigation/graceful-controller-for-smooth-approach/ | day2#s310 (처음)<br>ch7#ros2-control-loop (중심) | Nav2의 controller는 경로를 따라가며 속도 명령을 내는 부품(지역 계획)을 말합니다. 우리 12장의 제어기는 PID 같은 피드백 제어기입니다. |
| planner server | 계획기 서버 | 계획기 플러그인을 불러 경로 요청을 처리하는 Nav2의 서버입니다. |  | navigation/writing-custom-nav2-planner-plugins/ | ch13#s18-3 (처음)<br>ch13#path-planning-two-maps (중심) | 원고 14장은 계획기 서버(planner_server)로 씁니다. 교안은 도구 이름 Nav2 Planner Server로 소개합니다. |
| costmap | 비용 지도 | 칸마다 그곳을 지나기 싫은 정도를 적은 격자 지도입니다. | `costmaps` 1 | navigation/nav2-costmap-architecture-and-plugin-order/<br>navigation/nav2-global-costmap-configuration/<br>navigation/nav2-local-costmap-configuration/ | ch13#s16-6 (처음)<br>ch13#path-planning-layers (중심) | 지식 베이스는 전역 비용 지도(global costmap)와 지역 비용 지도(local costmap)를 나눠 씁니다. |
| costmap layer | 층 | 비용 지도를 겹쳐 만드는 한 장입니다. 정적 층, 장애물 층, 부풀리기 층이 있습니다. | costmap-layer 1 | navigation/nav2-architecture-and-tuning-guide/<br>navigation/nav2-global-costmap-configuration/<br>navigation/nav2-servers-and-data-flow/ | (없음) | 교안은 층(layer)으로 씁니다. |
| inflation layer | 부풀리기 층 | 장애물에서 멀어질수록 줄어드는 비용을 inflation_radius까지 칠하는 비용 지도의 층입니다. | `inflation_layer` 3 | navigation/nav2-inflation-layer-tuning/ | ch13#s16-6 (처음) | 교안(path2 25쪽)은 부풀리기 층으로, 원고 14장은 부풀림 층으로 씁니다. |
| inflation | 부풀리기 | 장애물을 로봇 반지름만큼 두껍게 칠하는 일입니다. |  | navigation/nav2-inflation-layer-tuning/<br>navigation/nav2-costmap-architecture-and-plugin-order/<br>navigation/nav2-architecture-and-tuning-guide/ | ch13#before-1 (처음)<br>ch13#s18-3 (중심) |  |
| obstacle | 장애물 | 로봇이 지나갈 수 없어 피해야 하는 물체나 칸입니다. |  | navigation/nav2-obstacle-layer-marking-and-clearing/<br>navigation/nav2-voxel-layer-for-3d-obstacles/<br>navigation/nav2-range-sensor-layer-for-close-obstacles/ | ch1#s3 (처음)<br>ch13#s18-2 (중심) | Nav2 비용 지도의 장애물 층(obstacle layer)은 센서가 본 장애물을 칠하는 층입니다. 원고 14장도 장애물 층으로 씁니다. |
| footprint | 풋프린트 | 충돌 검사에 쓰는, 바닥에 비친 로봇의 모양입니다. |  | navigation/nav2-global-costmap-configuration/<br>navigation/nav2-inflation-layer-tuning/<br>navigation/dwb-controller-basics-and-tuning/ | ch13#path-planning-footprint (처음) |  |
| recovery | 복구 | 실패하거나 막혔을 때 정상 동작으로 돌아오려고 하는 동작입니다. Nav2는 돌기, 물러서기, 기다리기, 비용 지도 지우기를 둡니다. | Recovery 1 | navigation/nav2-behavior-server-and-recovery-actions/<br>navigation/recovery-behavior-trees-in-nav2/<br>navigation/localization-recovery-patterns/ | ch13#path-planning (처음)<br>ch13#path-planning-tree (중심) | 원고 14장은 복구 행동(recovery behavior)으로, 팀 프로젝트 5일차와 8일차 교안은 실패와 복구로 씁니다. 우리 10장과 깊이 모호성 페이지의 recovery는 human mesh recovery(HMR)라는 이름의 일부로 다른 뜻이어서 세지 않았습니다. |
| waypoint | 경유점 | 경로가 지나는 점, 꺾은선의 꺾이는 곳입니다. |  | navigation/nav2-waypoint-follower-and-patrol-routes/<br>navigation/patrol-behavior-trees/<br>navigation/multi-goal-navigation-with-behavior-trees/ | ch13#s19-2 (처음)<br>ch15#classical-pick-waypoints (중심) |  |
| path planning | 경로 계획 | 시작에서 목표까지 부딪히지 않는 길을 미리 찾는 일입니다. |  | navigation/nav2-planner-selection-guide/<br>navigation/smac-planner-hybrid-a-star/<br>navigation/navfn-planner-basics-and-when-to-use-it/ | day2#s310 (처음)<br>ch13#s16-2 (중심) |  |
| trajectory | 궤적 | 경로에 시간을 붙여 언제 어디에 있을지까지 정한 것입니다. |  | navigation/mppi-trajectory-visualization-and-debugging/<br>hardware/ros2-control-design-patterns-in-jazzy/<br>navigation/dwb-critics-and-scoring/ | ch4#s18 (처음)<br>ch7#s25 (중심) | 교안과 원고 13장은 궤적을 경로에 시간을 더한 것으로 소개합니다. 지식 베이스는 제어기가 견주어 보는 앞날의 후보 움직임도 trajectory로 부릅니다. |
| A* | A* | 지금까지 온 비용과 남은 거리의 어림을 더해 가장 그럴듯한 칸부터 펼치는 격자 탐색입니다. |  | navigation/smac-planner-hybrid-a-star/<br>navigation/nav2-planner-selection-guide/ | ch13#before-2 (처음)<br>ch13#s17-5 (중심) |  |
| NavFn | NavFn | 다익스트라나 A*로 전역 경로를 찾는 Nav2의 기본 계획기입니다. |  | navigation/navfn-planner-basics-and-when-to-use-it/<br>navigation/smac-planner-2d/<br>navigation/nav2-architecture-and-tuning-guide/ | ch13#before-4 (처음)<br>ch13#s18-3 (중심) | 13장 그림 쌍의 이름 navfn은 그림 데이터의 열쇠입니다. |
| Smac | Smac | A*, Hybrid-A*, State Lattice를 담은 Nav2의 계획기 묶음입니다. | SMAC 10 | navigation/smac-planner-2d/<br>navigation/smac-lattice-planner/<br>navigation/smac-planner-hybrid-a-star/ | ch13#path-planning-hybrid (처음)<br>ch13#path-planning-choose (중심) | 지식 베이스는 SMAC으로 씁니다. 이름은 만든 쪽의 철자를 따른다는 규칙에 따라 Nav2 문서와 교안의 Smac을 기준으로 둡니다. 수업 자료에 한국어 용어가 없어 영어로 씁니다. |
| Theta* | Theta* | 격자 위에서 시야가 트인 칸을 곧게 이어 꺾임을 줄이는 A*의 변형입니다. |  | navigation/theta-star-planner/<br>navigation/nav2-planner-selection-guide/<br>navigation/navfn-planner-basics-and-when-to-use-it/ | ch13#path-planning-choose (처음) | 수업 자료에 한국어 용어가 없어 영어로 씁니다. 교안은 Nav2 Theta Star Planner 문서를 참고 자료로 듭니다. |
| Hybrid-A* | Hybrid-A* | 로봇의 방향까지 상태에 넣어 차가 실제로 갈 수 있는 길을 찾는 A*의 변형입니다. |  | navigation/smac-planner-hybrid-a-star/<br>navigation/nav2-planner-selection-guide/ | ch13#path-planning (처음)<br>ch13#path-planning-hybrid (중심) | 수업 자료에 한국어 용어가 없어 영어로 씁니다. 교안은 Nav2 Smac Hybrid-A*로 이름을 듭니다. |
| MPPI | MPPI | 무작위로 뽑은 여러 궤적을 비용으로 평가해 속도 명령을 고르는 Nav2의 제어기입니다. |  | navigation/mppi-controller-basics-and-tuning/<br>navigation/mppi-trajectory-visualization-and-debugging/<br>navigation/mppi-critics-explained/ | ch13#s18-3 (처음)<br>ch14#path-tracking-nav2 (중심) | 원고 16장은 MPPI(Model Predictive Path Integral, 경로 적분 MPC)로 풀어 MuJoCo 모델을 예측기로 쓰는 제어로 다룹니다. 지식 베이스는 Nav2의 MPPI 제어기를 다룹니다. |
| teleop | 원격 조작 | 사람이 조종기나 리더 팔로 로봇을 직접 움직이는 일입니다. |  | navigation/assisted-teleop-for-shared-control/<br>navigation/nav2-behavior-server-and-recovery-actions/ | ch6#terms (처음)<br>ch7#s25 (중심) | 우리 페이지는 풀어 쓴 teleoperation으로 씁니다. 교안은 주로 원격 조작으로 쓰고 28차시만 원격 조종으로 씁니다. |
| cmd_vel | cmd_vel | 로봇에 보내는 속도 명령의 표준 토픽 이름입니다. 타입은 Twist나 머리말(header)이 붙은 TwistStamped이고, 5장의 판단 노드와 Lyrical의 Nav2는 TwistStamped를 씁니다. |  | navigation/velocity-smoother-for-cmd-vel/<br>navigation/collision-monitor-and-safety-polygons/<br>hardware/differential-drive-kinematics/ | ch5#s23 (처음) |  |

## 로봇 모델과 상태 추정 (Robot Modeling and State Estimation)

지식 베이스의 태그 용어집에 있는 묶음입니다. 태그 용어집의 robot-model, odometry, sensor-fusion, ekf, ukf, frames 묶음입니다. 수업은 6장(URDF), 8장(센서와 칼만 필터), 11장에서 다룹니다.

| 영어 | 한국어 | 뜻 | 지식 베이스의 다른 꼴 | 지식 베이스 글 | 우리 페이지 | 비고 |
| --- | --- | --- | --- | --- | --- | --- |
| robot description | 로봇 설명 | URDF 글 전체, 또는 그것을 담아 내보내는 /robot_description 토픽입니다. | robot-description 2 | software/robot-state-publisher-and-joint-state-publisher/<br>hardware/urdf-and-gazebo-plugins/<br>foundations/urdf-links-joints-and-the-robot-tree/ | ch5#s21 (처음)<br>ch6#s26 (중심) | 원고 1장은 URDF를 로봇 설명 파일로 소개하고, 원고 5장과 교안(ros2 52쪽)은 늦게 온 구독자에게도 주는 데이터의 예로 로봇 설명을 듭니다. 우리 6장은 토픽 이름 /robot_description으로 씁니다. |
| link | 링크 | 로봇에서 모양과 질량을 가진 한 덩어리 부품입니다. | `links` 1 | foundations/urdf-links-joints-and-the-robot-tree/<br>foundations/urdf-as-a-frame-translation-system/<br>foundations/urdf-fundamentals/ | ch2#transforms-axes (처음)<br>day2#s31 (중심) | URDF의 요소 이름 link와 같습니다. 한국어 링크는 웹 링크와 겹쳐서 영어로만 셌습니다. |
| joint | 관절 | 두 링크를 잇고 그 사이의 움직임을 정하는 연결입니다. | `joints` 1 | foundations/urdf-links-joints-and-the-robot-tree/<br>hardware/joint-types-and-limits-in-urdf/<br>foundations/urdf-as-a-frame-translation-system/ | ch2#vectors-matrices-inverse (처음)<br>ch6#s28 (중심) |  |
| joint limits | 관절 한계 | 관절이 돌거나 움직일 수 있는 범위와 속도, 힘의 한계입니다. |  | hardware/joint-types-and-limits-in-urdf/ | day2#s32 (처음)<br>ch6#s28 (중심) | URDF는 limit 요소에 적습니다. |
| joint type | 관절 종류 | revolute, continuous, prismatic, fixed처럼 관절이 움직이는 방식입니다. |  | hardware/joint-types-and-limits-in-urdf/ | ch4#s14 (처음) |  |
| inertia | 관성 | 물체를 돌리거나 움직이기 어려운 정도입니다. URDF는 inertial 요소에 질량, 무게중심, 관성 행렬을 적습니다. |  | hardware/inertia-calculation-for-urdf/<br>devops/physics-tuning-in-gazebo/<br>foundations/urdf-links-joints-and-the-robot-tree/ | day2#next (처음)<br>ch6#s25 (중심) |  |
| center of mass | 무게중심<br>다른 한국어: 무게 중심 16줄 | 물체의 질량이 모여 있다고 볼 수 있는 한 점입니다. |  | hardware/inertia-calculation-for-urdf/ | ch6#before (처음)<br>ch6#s25 (중심) | 교안은 무게중심과 무게 중심을 함께 쓰고 무게중심이 조금 많습니다. 원고도 주로 무게중심으로 씁니다. |
| collision geometry | collision geometry | 충돌 검사에 쓰는, 보이는 모양보다 단순한 모양입니다. |  | hardware/collision-geometry-in-urdf/<br>foundations/urdf-links-joints-and-the-robot-tree/ | (없음) | 수업 자료에 한국어 용어가 없어 영어로 씁니다. 우리 6장은 URDF의 요소 이름 collision으로 씁니다. |
| frame | 좌표계 | 위치와 방향을 재는 기준이 되는 축 셋과 원점입니다. | Frame 1, Frames 1, `frames` 3, `Frame` 1 | foundations/base-link-base-footprint-and-fixed-frame-choices/<br>foundations/urdf-as-a-frame-translation-system/<br>foundations/coordinate-frames-rep-105-and-navigation/ | ch2#s4 (처음)<br>ch6#s27 (중심) | 우리 페이지는 카메라의 광학 좌표(optical frame)처럼 좌표로 줄여 쓰기도 합니다. |
| world frame | 월드 좌표계 | 장면 전체의 위치와 방향을 재는, 움직이지 않는 기준 좌표계입니다. |  | foundations/coordinate-frames-rep-105-and-navigation/ | ch2#transforms-side (처음)<br>cone#frames (중심) | 다섯째 규칙을 따릅니다. 원고와 교안은 세계 좌표계로도 씁니다. 지식 베이스에는 이 말이 없고, 이동 로봇의 글은 이 자리에 map 좌표계를 둡니다. |
| pose | 포즈 | 위치와 자세(방향)를 함께 적은 것입니다. |  | navigation/amcl-tuning-in-nav2/<br>navigation/localization-recovery-patterns/<br>navigation/docking-and-semantic-navigation-in-nav2/ | ch2#s4 (처음)<br>ch9#s8 (중심) | 원고 2장은 위치(position)와 자세(orientation)를 합쳐 포즈(pose)라고 부릅니다. 우리 10장은 사람의 pose estimation을 자세 추정으로 쓰고 뜻도 몸의 모양이어서 세지 않았습니다. 지식 베이스는 이 말을 풀어 설명하지 않고 로봇의 포즈 추정이나 도킹 자리를 말할 때 씁니다. |
| transform | 변환 | 한 좌표계 기준의 위치와 방향을 다른 좌표계 기준으로 바꾸는 회전과 이동입니다. |  | foundations/tf2-transforms-and-lookups/<br>foundations/coordinate-frames-rep-105-and-navigation/<br>foundations/urdf-as-a-frame-translation-system/ | ch2#s5 (처음)<br>ch6#s27 (중심) | TF는 좌표계 사이의 변환을 시각과 함께 관리합니다. 바뀌지 않는 것과 바뀌는 것은 정적 변환과 동적 변환으로 따로 둡니다. |
| static transform | 정적 변환 | 부품을 나사로 고정한 것처럼 바뀌지 않는 좌표계 사이 변환입니다. |  | foundations/tf2-transforms-and-lookups/ | ch6#s26 (처음)<br>ch6#s27 (중심) | TF는 /tf_static 토픽으로 한 번 보내 두고 늦게 온 구독자에게도 줍니다. |
| dynamic transform | 동적 변환 | 관절처럼 계속 바뀌는 좌표계 사이 변환입니다. |  | foundations/tf2-transforms-and-lookups/<br>software/robot-state-publisher-and-joint-state-publisher/ | ch6#s27 (처음) | TF는 /tf 토픽으로 바뀔 때마다 시각을 붙여 보냅니다. |
| timestamp | 타임스탬프 | 메시지에 붙여 언제 잰 값인지 알려 주는 시각입니다. |  | software/timestamp-discipline-and-message-synchronization/<br>software/message-filters-and-time-synchronized-sensors/<br>foundations/ros2-topics-and-pub-sub-patterns/ | ch5#terms (처음)<br>ch8#s5 (중심) | 교안은 메시지 시각(stamp)으로도 씁니다. |
| REP 105 | REP 105 | map, odom, base_link 같은 이동 로봇 좌표계의 이름과 관계를 정한 ROS의 약속 문서입니다. |  | foundations/coordinate-frames-rep-105-and-navigation/<br>navigation/localization-state-estimation-and-frame-discipline/ | ch2#transforms-odom (처음) |  |
| odometry | 오도메트리 | 바퀴 회전이나 센서로 움직인 양을 쌓아 지금 자세를 어림하는 일입니다. |  | hardware/odometry-calibration-for-diff-drive/<br>navigation/visual-odometry-for-mobile-robots/<br>hardware/encoder-odometry-math/ | ch2#transforms-odom (처음)<br>ch8#s5 (중심) | 우리 11장은 자동차 계기판의 주행 거리계(odometer)와 같은 말이라고 소개합니다. |
| wheel odometry | 바퀴 오도메트리 | 바퀴 엔코더로 구한 오도메트리입니다. | wheel-odometry 1 | hardware/wheel-odometry-models/<br>navigation/imu-integration-for-mobile-robots/<br>navigation/gps-rtk-and-outdoor-navigation-in-ros2/ | ch11#before-1 (처음)<br>ch11#s13-8b (중심) | 채용 공고를 옮긴 곳은 휠 오도메트리로 씁니다. |
| drift | 드리프트 | 작은 오차가 쌓여 추정이 점점 한쪽으로 벗어나는 현상입니다. |  | hardware/encoder-odometry-math/<br>navigation/localization-recovery-patterns/<br>navigation/loop-closure-what-it-fixes/ | ch2#gyro (처음) |  |
| sensor fusion | 센서 융합 | 여러 센서의 측정을 합쳐 하나보다 나은 추정을 얻는 일입니다. | Sensor Fusion 2, `Sensor Fusion` 2, `sensor-fusion` 1 | navigation/multi-sensor-fusion-patterns/<br>navigation/ekf-sensor-fusion-for-robots/<br>navigation/ukf-sensor-fusion-for-robots/ | ch8#more (처음) |  |
| EKF | 확장 칼만 필터 | 현재 추정 근처에서 비선형 함수를 직선으로 펴서 쓰는 칼만 필터입니다. | `ekf` 1 | navigation/ekf-sensor-fusion-for-robots/<br>navigation/ukf-sensor-fusion-for-robots/<br>foundations/coordinate-frames-rep-105-and-navigation/ | ch8#before (처음)<br>ch8#s4 (중심) | 우리 8장은 extended Kalman filter로 풀어 씁니다. 지식 베이스는 줄임말 EKF로만 씁니다. |
| UKF | 무향 칼만 필터 | 시그마 점을 함수에 통과시켜 분포를 옮기는 칼만 필터입니다. | `ukf` 1 | navigation/ukf-sensor-fusion-for-robots/ | ch8#s4 (처음) | 우리 8장은 unscented Kalman filter로 풀어 씁니다. 지식 베이스는 줄임말 UKF로만 씁니다. |
| covariance | 공분산 | 추정이 얼마나 흩어져 있는지와 성분 사이의 관계를 적은 행렬입니다. |  | navigation/ekf-sensor-fusion-for-robots/<br>navigation/imu-driver-configuration/<br>navigation/ukf-sensor-fusion-for-robots/ | ch8#before (처음)<br>ch8#s3 (중심) |  |
| robot_localization | robot_localization | EKF와 UKF 노드로 여러 센서를 융합하는 ROS 2 패키지입니다. |  | navigation/localization-state-estimation-and-frame-discipline/ | ch8#s4 (처음)<br>ch8#kalman-filter (중심) |  |

## 센서와 인식 (Sensors and Perception Products)

지식 베이스의 태그 용어집에 있는 묶음입니다. 태그 용어집의 lidar, vision, depth-camera, pointcloud, imu, camera 묶음입니다. 수업은 8장, 9장(로봇 비전), 11장에서 다룹니다. 사람 자세 추정(10장)의 용어는 지식 베이스에 없어서 따로 묶음을 만들지 않았습니다.

| 영어 | 한국어 | 뜻 | 지식 베이스의 다른 꼴 | 지식 베이스 글 | 우리 페이지 | 비고 |
| --- | --- | --- | --- | --- | --- | --- |
| lidar | 라이다 | 레이저를 쏘아 돌아오는 시간으로 둘레의 거리를 재는 센서입니다. | LIDAR 6 | navigation/lidar-odometry-and-local-motion-estimation/<br>perception/lidar-driver-bringup-and-frame-alignment/<br>perception/vision-depth-and-lidar-pipelines/ | ch2#vectors-matrices-product (처음)<br>team#day7 (중심) | 지식 베이스는 lidar와 LIDAR를 함께 씁니다. 태그 용어집의 꼴이고 더 많은 글이 쓰는 lidar를 따랐습니다. 원고 11장은 라이다(LiDAR)로 쓰고, 채용 공고를 옮긴 곳도 LiDAR 그대로입니다. |
| camera | 카메라 | 빛을 받아 영상을 만드는 센서입니다. |  | perception/depth-cameras-for-navigation-and-mapping/<br>perception/camera-calibration-for-ros2/<br>hardware/calibration-workflows-for-mobile-robots/ | ch2#transform (처음)<br>ch9#s8 (중심) |  |
| depth camera | 깊이 카메라 | 픽셀마다 거리를 재는 카메라입니다. | depth-camera 1, `depth-camera` 1 | perception/depth-cameras-for-navigation-and-mapping/<br>navigation/nav2-denoise-layer-for-noisy-depth-sensors/<br>navigation/nav2-voxel-layer-for-3d-obstacles/ | ch9#before (처음)<br>ch9#s7 (중심) |  |
| stereo | 스테레오 | 두 카메라 영상의 어긋남으로 거리를 재는 방법입니다. |  | perception/camera-calibration-for-ros2/<br>hardware/calibration-workflows-for-mobile-robots/ | ch9#before (처음)<br>ch9#s7 (중심) |  |
| RGB | RGB | 빨강, 초록, 파랑 세 값으로 색을 적는 방식입니다. |  | perception/depthai-and-oak-d-spatial-ai/ | ch9#s6 (처음)<br>ch9#s7 (중심) |  |
| point cloud | Point Cloud | 3차원 점들의 모음입니다. 라이다나 깊이 카메라가 만듭니다. | point-cloud 2, `pointcloud` 2, `pointclouds` 2 | perception/pointcloud-processing-for-navigation/<br>perception/depth-cameras-for-navigation-and-mapping/<br>perception/vision-depth-and-lidar-pipelines/ | ch9#s6 (처음)<br>ch9#s7 (중심) | 한국어 글에서도 영어 이름 그대로 씁니다(다섯째 규칙). 원고와 교안의 말은 점구름입니다. 태그는 pointcloud이고 본문은 point cloud입니다. ROS 메시지 이름은 PointCloud2입니다. |
| calibration | 보정<br>다른 한국어: 캘리브레이션 3줄 | 센서의 오차나 설치 위치를 재서 맞추는 일입니다. | Calibration 1 | hardware/odometry-calibration-for-diff-drive/<br>hardware/calibration-workflows-for-mobile-robots/<br>perception/multi-sensor-extrinsic-and-temporal-calibration/ | ch1#sensor (처음)<br>day2#forward-kinematics-calibration (중심) | 교안과 원고는 주로 보정으로 씁니다. 보정은 칼만 필터의 갱신 단계에도 쓰는 말이라 영어로만 셌습니다. |
| camera calibration | 카메라 보정 | 체커보드 사진으로 카메라의 내부 값과 왜곡을 재는 일입니다. |  | perception/camera-calibration-for-ros2/<br>navigation/visual-odometry-for-mobile-robots/<br>hardware/calibration-workflows-for-mobile-robots/ | ch9#before (처음)<br>ch9#s6 (중심) |  |
| checkerboard | 체커보드 | 흑백 칸이 번갈아 놓인 판입니다. 카메라 보정에서 모서리의 위치를 정확히 알려 주는 표적으로 씁니다. |  | perception/camera-calibration-for-ros2/ | ch9#s6 (처음) |  |
| intrinsics | 내부 행렬 | 초점 거리와 주점처럼 카메라 자체가 정하는 값입니다. |  | hardware/calibration-workflows-for-mobile-robots/<br>perception/camera-calibration-for-ros2/<br>perception/multi-sensor-extrinsic-and-temporal-calibration/ | ch9#before (처음)<br>ch9#s6 (중심) | 우리 9장은 그 값을 묶은 3행 3열 행렬 K를 내부 행렬(intrinsic matrix)로 씁니다. 지식 베이스는 값들을 intrinsics로 씁니다. |
| extrinsics | extrinsics | 카메라가 세상이나 로봇에 어떻게 놓였는지(회전과 위치)를 적은 값입니다. |  | navigation/sensor-frame-mounting-and-extrinsics/<br>hardware/calibration-workflows-for-mobile-robots/<br>perception/multi-sensor-extrinsic-and-temporal-calibration/ | ch9#s6 (처음)<br>ch9#camera-geometry-extrinsics (중심) | 수업 자료에 한국어 용어가 없어 영어로 씁니다. 풀어 쓰면 extrinsic parameters입니다. |
| distortion | 왜곡 | 렌즈 때문에 곧은 선이 휘어 찍히는 현상입니다. |  | perception/camera-calibration-for-ros2/<br>hardware/calibration-workflows-for-mobile-robots/ | ch9#before (처음)<br>ch9#s6 (중심) | 지식 베이스의 map distortion(지도가 일그러지는 일)은 다른 뜻입니다. |
| reprojection error | 재투영 오차 | 추정한 3차원 점을 다시 영상에 찍었을 때 실제 픽셀과 벌어진 거리입니다. |  | perception/camera-calibration-for-ros2/ | ch9#s6 (처음) |  |
| back-projection | 역투영 | 픽셀 하나에서 카메라 밖으로 뻗는 광선을 되짚는 계산입니다. |  | perception/object-detection-pipelines-in-ros2/<br>perception/camera-calibration-for-ros2/ | ch9#s6 (처음) |  |
| field of view | 시야각<br>다른 한국어: 화각 2줄 | 카메라가 한 번에 보는 각도 범위입니다. |  | devops/simulated-sensors-in-gazebo/<br>perception/vision-depth-and-lidar-pipelines/ | ch9#before (처음)<br>ch9#s6 (중심) | 교안은 주로 시야각으로 쓰고, 팀 프로젝트 7일차 교안은 화각으로 씁니다. |
| depth image | 깊이 영상 | 픽셀마다 거리 값을 담은 영상입니다. |  | perception/depth-cameras-for-navigation-and-mapping/<br>perception/vision-depth-and-lidar-pipelines/ | ch9#before (처음)<br>ch9#s7 (중심) |  |
| optical frame | 광학 좌표 | x가 화면 오른쪽, y가 아래, z가 앞을 보는 카메라의 좌표계입니다. | optical-frame 2 | perception/depth-cameras-for-navigation-and-mapping/<br>perception/pointcloud-processing-for-navigation/ | ch2#transforms-axes (처음)<br>ch9#s6 (중심) | 교안과 원고, 우리 9장은 광학 좌표로 씁니다. 원고에 광학 좌표계도 한 번 나옵니다. ROS의 몸 좌표계(x 앞, y 왼쪽, z 위)와 축이 다릅니다. |
| IMU | IMU | 가속도계와 자이로를 묶어 가속도와 회전 속도를 재는 장치입니다. | `imu` 1 | navigation/imu-driver-configuration/<br>navigation/imu-integration-for-mobile-robots/<br>hardware/calibration-workflows-for-mobile-robots/ | ch2#gyro (처음)<br>ch11#visual-slam-vio (중심) | 우리 페이지는 inertial measurement unit(관성 측정 장치)로 풀어 씁니다. |
| bias | 치우침 | 측정이 참값에서 늘 같은 쪽으로 벗어난 양입니다. |  | hardware/calibration-workflows-for-mobile-robots/<br>hardware/encoder-odometry-math/ | ch1#sensor (처음)<br>ch8#s3 (중심) | 딥러닝 문항의 편향(신경망의 bias)은 다른 뜻입니다. 지식 베이스의 dataset bias(데이터의 치우침)도 다른 뜻입니다. |
| noise | 잡음 | 측정에 섞인, 매번 달라지는 무작위 오차입니다. |  | navigation/imu-driver-configuration/<br>devops/simulated-sensors-in-gazebo/<br>perception/lidar-filter-chains-and-self-hit-removal/ | ch1#closed-loop (처음)<br>ch8#s1 (중심) | 지식 베이스의 직렬 통신 글에 나오는 noise는 바이트를 망가뜨리는 전기 잡음입니다. |
| GPS | GPS | 위성 신호로 지구 위의 위치를 재는 장치입니다. | `gps` 1 | navigation/gps-rtk-and-outdoor-navigation-in-ros2/<br>hardware/rtk-base-stations-for-outdoor-robots/ | ch7#s21 (처음)<br>ch8#kalman-filter-map (중심) | 지식 베이스는 위성 항법 전체를 가리킬 때 GNSS로 씁니다. |
| bounding box | bounding box | 영상에서 찾은 물체를 감싸는 사각형입니다. |  | perception/object-detection-pipelines-in-ros2/ | ch9#terms (처음)<br>ch15#classical-pick-by-name (중심) | 수업 자료에 한국어 용어가 없어 영어로 씁니다. OpenCV의 함수 이름은 boundingRect입니다. |
| tracking | 추적 | 움직이는 대상을 시간에 걸쳐 계속 따라가며 찾는 일입니다. |  | perception/person-tracking-for-robot-behaviors/<br>perception/yolo-integration-for-ros2-robots/ | ch7#s25 (처음)<br>ch9#lidar-perception-tracking (중심) | 제어의 tracking error(추종 오차)는 제어 묶음에 있습니다. |

## 운영과 도구 (Operations and Tooling)

지식 베이스의 태그 용어집에 있는 묶음입니다. 태그 용어집의 testing, debugging, diagnostics, monitoring, rosbag2, docker, networking, dds 묶음입니다. 태그 gazebo도 이 묶음에 있지만 Gazebo는 시뮬레이션 묶음에 두었습니다.

| 영어 | 한국어 | 뜻 | 지식 베이스의 다른 꼴 | 지식 베이스 글 | 우리 페이지 | 비고 |
| --- | --- | --- | --- | --- | --- | --- |
| unit test | 단위 시험 | 함수 하나를 떼어 확인하는 시험입니다. |  | devops/ros2-testing-strategy/ | team#day9 (처음) |  |
| integration test | 통합 시험 | 여러 부품을 이어 함께 확인하는 시험입니다. |  | devops/ros2-testing-strategy/ | team#day9 (처음) |  |
| regression testing | 회귀 시험 | 고친 뒤에도 예전 동작이 그대로인지 같은 입력으로 확인하는 일입니다. |  | devops/simulation-testing-and-deployment-for-ros2/ | ch5#s23 (처음) | 우리 5장은 그런 시험 하나를 regression test로 씁니다. |
| diagnostics | diagnostics | 부품의 상태를 정해진 꼴로 모아 알리는 ROS의 진단 체계입니다. |  | software/diagnostics-aggregation-and-health-dashboards/<br>software/logging-and-diagnostics-in-ros2/<br>hardware/battery-monitoring-in-ros2/ | (없음) | 수업 자료에 한국어 용어가 없어 영어로 씁니다. |
| logging | 로그 | 프로그램이 무슨 일을 했는지 수준을 붙여 남기는 일입니다. |  | software/logging-and-diagnostics-in-ros2/<br>software/writing-rclcpp-nodes/ | ch5#s23 (처음) | 우리 페이지는 5장의 ROS 2 로그와 시험 대비 문항의 파이썬 logging에 씁니다. 한국어 로그는 11장의 로그 오즈와 겹쳐서 영어로만 셌습니다. |
| rosbag2 | 녹화 | 토픽을 파일로 녹화하고 다시 재생하는 ROS 2의 도구입니다. | rosbag 5 | devops/rosbag2-analysis-workflows/<br>devops/rosbag2-recording-strategy/<br>devops/simulation-testing-and-deployment-for-ros2/ | ch5#before (처음)<br>ch5#s23 (중심) | 명령은 ros2 bag입니다. 우리 5장은 녹화와 ros2 bag으로 씁니다. |
| replay | 재생 | 녹화한 메시지를 같은 시각 간격으로 다시 내보내는 일입니다. |  | devops/rosbag2-analysis-workflows/<br>navigation/bt-logging-replay-and-trace-analysis/ | ch5#s23 (처음) | 우리 페이지의 다른 재생(애니메이션, 실습 장면의 재생)은 세지 않고 5장만 셉니다. |
| Docker | Docker | 프로그램과 환경을 이미지로 묶어 어디서나 같게 돌리는 컨테이너 도구입니다. | `docker` 1 | devops/docker-for-ros2-development/<br>devops/simulation-testing-and-deployment-for-ros2/ | ch5#s19 (처음) | 명령 이름은 docker입니다. 수업은 Docker 컨테이너 안에서 ROS 2를 돌립니다. |
| container | 컨테이너 | 이미지로 찍어 낸, 격리된 채 실행 중인 환경입니다. |  | devops/docker-for-ros2-development/<br>devops/simulation-testing-and-deployment-for-ros2/ | ch5#s19 (처음)<br>team#draft-env (중심) | 시험 대비 Ⅱ의 컨테이너(container)는 리스트, 집합처럼 값을 담는 파이썬 자료형이라는 다른 뜻입니다. 지식 베이스의 component container(여러 컴포넌트를 한 프로세스에 담아 돌리는 노드)도 다른 뜻입니다. |
| DDS | DDS | ROS 2가 노드 사이 메시지를 실어 나르는 데 쓰는 통신 표준입니다. | `dds` 1 | devops/ros2-multi-machine-networking-and-discovery/<br>software/intra-process-zero-copy-communication/<br>devops/docker-for-ros2-development/ | ch5#s19 (처음)<br>ch5#next (중심) | 우리 5장은 DDS(Data Distribution Service)로 풉니다. 태그 용어집은 dds를 운영과 도구 묶음에 둡니다. |
| discovery | 디스커버리 | 같은 네트워크의 노드들이 중앙 없이 서로를 찾는 일입니다. | `Discovery` 1 | devops/ros2-multi-machine-networking-and-discovery/ | ch5#s19 (처음) | 팀 프로젝트의 01 Discovery는 진행 단계의 이름이어서 세지 않았습니다. |
| ROS_DOMAIN_ID | ROS_DOMAIN_ID | 같은 네트워크의 ROS 2 노드들을 번호로 나눠 같은 번호끼리만 서로 찾게 하는 환경 변수입니다. |  | devops/ros2-multi-machine-networking-and-discovery/ | ch5#s19 (처음)<br>ch5#next (중심) |  |

## 시뮬레이션: MuJoCo와 Gazebo (Simulation with MuJoCo)

지식 베이스에 없어서 우리 수업에 맞춰 만든 묶음입니다. 수업은 MuJoCo로, 지식 베이스는 Gazebo로 시뮬레이션합니다. 지식 베이스에는 MuJoCo가 없어서 우리가 만든 묶음입니다. 지식 베이스의 태그 simulation과 gazebo의 용어를 함께 둡니다.

| 영어 | 한국어 | 뜻 | 지식 베이스의 다른 꼴 | 지식 베이스 글 | 우리 페이지 | 비고 |
| --- | --- | --- | --- | --- | --- | --- |
| simulation | 시뮬레이션 | 실제 로봇 대신 컴퓨터 안에서 물리를 계산해 움직여 보는 일입니다. |  | devops/simulation-testing-workflows/<br>devops/simulation-testing-and-deployment-for-ros2/<br>devops/gazebo-sim-setup-for-ros2/ | ch1#s3 (처음)<br>team#day7 (중심) | 수업은 MuJoCo로, 지식 베이스는 Gazebo로 합니다. |
| simulator | 시뮬레이터 | 시뮬레이션을 하는 프로그램입니다. |  | hardware/urdf-and-gazebo-plugins/<br>devops/gazebo-sim-setup-for-ros2/<br>hardware/ros2-control-design-patterns-in-jazzy/ | ch1#friction (처음)<br>ch5#s23 (중심) |  |
| Gazebo | Gazebo | ROS와 함께 많이 쓰는 로봇 시뮬레이터입니다. | `gazebo` 2 | devops/gazebo-sim-setup-for-ros2/<br>hardware/urdf-and-gazebo-plugins/<br>devops/physics-tuning-in-gazebo/ | ch4#s13 (처음) | 수업은 MuJoCo를 씁니다. 지식 베이스는 Gazebo 플러그인과 ros_gz 다리를 다룹니다. |
| sim time | 시뮬레이션 시간 | 벽시계 대신 시뮬레이터가 /clock으로 알리는 시각입니다. | sim-time 1 | devops/sim-time-management/<br>foundations/ros2-time-duration-and-sim-time/ | ch4#s17 (처음)<br>ch11#slam12-12 (중심) | 노드는 use_sim_time 파라미터로 켭니다. 우리 5장의 용어 표는 simulation time으로 씁니다. |
| contact | 접촉 | 두 물체가 닿아 서로 힘을 주고받는 일입니다. |  | devops/physics-tuning-in-gazebo/<br>hardware/collision-geometry-in-urdf/ | ch1#s3 (처음)<br>ch4#next (중심) | MuJoCo라는 이름은 Multi-Joint dynamics with Contact의 줄임말입니다. |
| friction | 마찰 | 닿은 면이 미끄러지지 않게 버티는 힘입니다. |  | devops/physics-tuning-in-gazebo/ | ch1#friction (처음)<br>ch4#next (중심) |  |
| real-time | 실시간성 | 정해진 시간 안에 반드시 끝나야 하는 성질입니다. | real time 1 | software/component-composition-for-high-bandwidth-pipelines/<br>software/performance-profiling-in-ros2/ | ch7#s24 (처음) | 지식 베이스는 real time과 real-time을 함께 씁니다. 우리 7장은 꾸미는 꼴 real-time으로 씁니다. 실시간 실험 장면처럼 그때그때 보여 준다는 뜻의 실시간은 세지 않았습니다. |

## 기구학 (Kinematics)

지식 베이스에 없어서 우리 수업에 맞춰 만든 묶음입니다. 수업의 2장과 3장(기구학)에 해당하는 묶음입니다. 지식 베이스에는 순기구학, 역기구학, 야코비안이 없고 자세를 적는 용어 몇 개만 겹칩니다.

| 영어 | 한국어 | 뜻 | 지식 베이스의 다른 꼴 | 지식 베이스 글 | 우리 페이지 | 비고 |
| --- | --- | --- | --- | --- | --- | --- |
| kinematics | 기구학 | 힘은 빼고 움직임의 모양만 다루는 학문입니다. |  | hardware/differential-drive-kinematics/<br>navigation/nav2-planner-selection-guide/ | day2#intro (처음) | 지식 베이스는 바퀴 로봇의 기구학 모델(kinematic model)을 짧게 말할 뿐이고 순기구학, 역기구학, 야코비안은 다루지 않습니다. |
| quaternion | 쿼터니언 | 회전을 숫자 넷으로 적는 방법입니다. |  | foundations/tf2-transforms-and-lookups/ | ch2#s5 (처음)<br>ch4#s14 (중심) | ROS 메시지의 방향은 쿼터니언으로 적습니다. |
| yaw | 요 | 위 방향 축으로 도는 회전, 곧 바닥에서 본 방향입니다. |  | navigation/imu-integration-for-mobile-robots/ | ch2#cup (처음) | 지식 베이스에는 같은 묶음의 roll과 pitch가 회전의 뜻으로 나오지 않아서 yaw만 둡니다. |

## 제어와 PID (Control and PID)

지식 베이스에 없어서 우리 수업에 맞춰 만든 묶음입니다. 수업의 12장(PID 제어)에 해당하는 묶음입니다. 지식 베이스에는 PID가 없고 피드백, 포화, ros2_control의 용어가 겹칩니다.

| 영어 | 한국어 | 뜻 | 지식 베이스의 다른 꼴 | 지식 베이스 글 | 우리 페이지 | 비고 |
| --- | --- | --- | --- | --- | --- | --- |
| feedback | 피드백 | 출력을 재서 목표와의 차이로 다음 명령을 고치는 일입니다. |  | hardware/motor-controller-interfaces/<br>hardware/servo-control-patterns/<br>hardware/diff-drive-base-control-with-ros2-control-and-arduino/ | ch1#closed-loop (처음)<br>ch12#s15-9 (중심) | 교안은 주로 피드백으로 씁니다. 지식 베이스의 하드웨어 글은 엔코더 같은 측정값이 돌아오는 길을 feedback이라고 부릅니다. ROS 2 액션의 feedback은 진행 상황을 알리는 메시지라는 다른 뜻이어서 5장은 세지 않았습니다. |
| open loop | 열린 고리 | 출력을 재지 않고 정해 둔 명령만 내는 제어입니다. | open-loop 1 | hardware/servo-control-patterns/ | ch1#open-loop (처음) | 지식 베이스는 꾸미는 꼴 open-loop로 씁니다. |
| closed loop | 닫힌 고리 | 출력을 재어 명령을 고치는 피드백 제어입니다. | closed-loop 1 | hardware/servo-control-patterns/ | ch1#closed-loop (처음) | 지식 베이스는 꾸미는 꼴 closed-loop로 씁니다. 6장의 closed loop는 URDF가 허락하지 않는, 가지가 다시 만나는 고리라는 뜻이어서 세지 않았습니다. |
| saturation | 포화 | 명령이 장치가 낼 수 있는 한계에 걸려 더 커지지 않는 일입니다. |  | hardware/motor-controller-interfaces/ | ch5#s22 (처음)<br>ch12#s14-6 (중심) | 우리 12장은 출력 포화로 씁니다. 9장의 채도(saturation)는 색의 다른 뜻이어서 세지 않았습니다. 지식 베이스의 CPU saturation(계산 자원이 꽉 참)도 다른 뜻입니다. |
| tracking error | 추종 오차 | 목표 궤적과 실제 움직임 사이의 차이입니다. |  | navigation/path-tracking-metrics-that-actually-matter/ | ch7#s25 (처음) | 교안은 뒤처짐(추종 오차)으로 씁니다. |
| gravity compensation | 중력 보상 | 중력이 당기는 만큼의 힘을 미리 계산해 더해 주는 피드포워드입니다. |  | navigation/imu-driver-configuration/ | ch10#s10-10b (처음)<br>ch15#impedance-control-computed-torque (중심) | 지식 베이스는 IMU의 가속도에서 중력을 빼는 일을 같은 이름으로 부릅니다. 팔의 중력 보상을 다루는 글은 없습니다. |
| jerk | 저크 | 가속도가 바뀌는 빠르기입니다. 작을수록 움직임이 부드럽습니다. |  | navigation/velocity-smoother-for-cmd-vel/ | ch12#s15-try (처음)<br>ch13#trajectory-generation-jerk (중심) |  |
| overshoot | 오버슈트 | 응답이 목표를 지나쳤다가 돌아오는 양입니다. |  | navigation/dwb-critics-and-scoring/ | ch12#before-2 (처음)<br>ch12#s14-1d (중심) |  |
| oscillation | 출렁임 | 응답이 목표 둘레에서 오르내리기를 되풀이하는 일입니다. |  | navigation/nav2-architecture-and-tuning-guide/<br>navigation/nav2-bt-condition-nodes/<br>navigation/nav2-controller-frequency-and-timing/ | ch12#s15-12 (처음)<br>ch13#s18-2 (중심) | 교안은 출렁임으로 씁니다. 교안의 진동은 기계가 떨리는 다른 뜻입니다. |
| ros2_control | ros2_control | 하드웨어 인터페이스와 제어기를 꽂아 쓰는 ROS 2의 제어 틀입니다. |  | hardware/diff-drive-base-control-with-ros2-control-and-arduino/<br>hardware/ros2-control-design-patterns-in-jazzy/ | ch7#s24 (처음)<br>ch7#ros2-control (중심) | 지식 베이스는 바퀴 로봇의 diff_drive_controller를, 우리 13장은 팔의 joint_trajectory_controller를 말합니다. |
| hardware interface | 하드웨어 인터페이스 | ros2_control이 실제 모터와 센서를 읽고 쓰는 층입니다. |  | hardware/diff-drive-base-control-with-ros2-control-and-arduino/<br>hardware/ros2-control-design-patterns-in-jazzy/<br>software/lifecycle-nodes-and-managed-startup/ | ch7#s24 (처음)<br>ch7#ros2-control (중심) |  |
| controller manager | controller manager | ros2_control에서 제어기를 불러오고 켜고 바꾸는 노드입니다. |  | hardware/ros2-control-design-patterns-in-jazzy/ | ch7#ros2-control-loop (처음)<br>ch7#ros2-control-hardware (중심) | 수업 자료에 한국어 용어가 없어 영어로 씁니다. |
| joint trajectory controller | 궤적 제어기 | 관절 궤적을 받아 시각에 맞춰 각 관절을 따라가게 하는 ros2_control의 제어기입니다. |  | hardware/ros2-control-design-patterns-in-jazzy/ | ch7#ros2-control-interfaces (처음)<br>ch7#ros2-control-jtc (중심) | 교안(path 82쪽)은 ros2_control의 궤적 제어기로 씁니다. 우리 13장은 이름 joint_trajectory_controller로 씁니다. |
| state machine | 상태 기계 | 정해진 상태와 그 사이를 옮기는 조건으로 판단을 적는 방법입니다. | state-machine 1 | navigation/behavior-trees-for-nav2-and-robot-autonomy/<br>hardware/ultrasonic-sensors-for-robot-safety/<br>navigation/custom-bt-action-nodes-in-cpp/ | ch15#ch15-sessions (처음)<br>team#draft-architecture (중심) | 지식 베이스는 행동 트리 글에서 상태 기계를 행동 트리와 견주고, 초음파 센서 글에서 센서를 하나씩 차례로 작동시키는 작은 상태 기계를 씁니다. |

## 우리 페이지에서 고친 곳

영어 용어가 기준과 다른 꼴로 적힌 곳입니다. 교안, 원고, 시험 문제, 채용 공고, 코드, 다른 글의 제목을 옮긴 곳은 세지 않았습니다.

| 파일 | 줄 | 있던 꼴 | 기준 꼴 | 까닭 | 고침 | 고치지 않은 까닭 |
| --- | --- | --- | --- | --- | --- | --- |
| self-study/robotics/ch11/notes.md | 141 | 라이다(LiDAR) | 라이다(lidar) | 지식 베이스와 태그 용어집의 꼴은 lidar입니다(대소문자). | 고침 |  |
| self-study/robotics/ch11/notes.md | 141 | SLAM(Simultaneous Localization And Mapping,  | SLAM(simultaneous localization and mapping,  | localization과 mapping은 지식 베이스가 소문자로 씁니다. 같은 페이지의 첫머리와 용어 표도 소문자입니다(대소문자). | 고침 |  |
| self-study/robotics/ch11/notes.md | 1090 | (MCL, Monte Carlo Localization) | (MCL, Monte Carlo localization) | localization은 소문자로 씁니다. Monte Carlo는 이름이라 대문자입니다(대소문자). | 고침 |  |
| self-study/robotics/ch11/notes.md | 1907 | \| 라이다 \| LiDAR (light detection and ranging) \| | \| 라이다 \| lidar (light detection and ranging) \| | 용어 표의 영어도 lidar로 씁니다(대소문자). | 고침 |  |
| self-study/robotics/ch11/page/content/00-intro.html | 4 | 라이다(LiDAR) | 라이다(lidar) | 지식 베이스와 태그 용어집의 꼴은 lidar입니다(대소문자). | 고침 |  |
| self-study/midterm/content/q271-300.md | 664 | SLAM(Simultaneous Localization And Mapping) | SLAM(simultaneous localization and mapping) | localization과 mapping은 소문자로 씁니다. 11장 페이지와 같게 맞췄습니다(대소문자). | 고침 |  |
| self-study/midterm/content/q181-210.md | 541 | 비상 정지(E-stop) | 비상 정지(e-stop) | 지식 베이스는 본문에 e-stop으로 씁니다(대소문자). | 그대로 | 원고 1.7절의 안전 장치 목록(비상 정지(E-stop))을 옮긴 풀이라서 원고의 꼴을 둡니다. check:ours 단계가 고친 것을 되돌렸습니다. |
| self-study/robotics/ch5/page/content/00-intro.html | 9 | 실행기(Executor) | 실행기(executor) | 지식 베이스는 본문에 executor로 씁니다. 클래스 이름 Executor를 쓰는 슬라이드 상자와 5.7절 제목은 그대로 둡니다(대소문자). | 고침 |  |
| self-study/robotics/ch6/notes.md | 959 | tf 좌표계와 | TF 좌표계와 | 좌표 변환 체계는 지식 베이스가 TF로 씁니다(대소문자). | 고침 |  |
| self-study/robotics/ch6/notes.md | 999 | tf 나무의 가지는 | TF tree의 가지는 | 좌표 변환 체계는 TF로 쓰고(대소문자), 나무는 2026-12-23의 규칙에 따라 TF tree로 씁니다. | 고침 |  |
| self-study/robotics/ch6/notes.md | 1064 | tf 계산에는 | TF 계산에는 | 좌표 변환 체계는 TF로 씁니다(대소문자). | 고침 |  |
| self-study/robotics/ch6/notes.md | 1093 | URDF 모양, tf 좌표계, | URDF 모양, TF 좌표계, | 좌표 변환 체계는 TF로 씁니다(대소문자). | 고침 |  |
| self-study/robotics/ch6/notes.md | 1105 | ### 6.8 tf로 받은 좌표계를 그림으로 | ### 6.8 TF로 받은 좌표계를 그림으로 | 좌표 변환 체계는 TF로 씁니다(대소문자). | 그대로 | 페이지의 제목이라 앵커가 걸려 있습니다. 교안과 원고의 절 제목도 tf로 씁니다. |
| self-study/robotics/ch6/notes.md | 1110 | 왼쪽에 tf 나무( | 왼쪽에 TF tree( | 좌표 변환 체계는 TF로 쓰고(대소문자), 나무는 2026-12-23의 규칙에 따라 TF tree로 씁니다. | 고침 |  |
| self-study/robotics/ch6/notes.md | 1458 | 원점을 tf로 받아 | 원점을 TF로 받아 | 좌표 변환 체계는 TF로 씁니다(대소문자). | 고침 |  |
| self-study/robotics/ch6/notes.md | 1458 | 계산해 tf와 비교합니다 | 계산해 TF와 비교합니다 | 좌표 변환 체계는 TF로 씁니다(대소문자). | 고침 |  |
| self-study/robotics/ch6/notes.md | 1468 | tf 대신 URDF 순기구학으로 | TF 대신 URDF 순기구학으로 | 좌표 변환 체계는 TF로 씁니다(대소문자). | 고침 |  |
| self-study/robotics/ch6/notes.md | 1489 | 계산(tf 대신 | 계산(TF 대신 | 좌표 변환 체계는 TF로 씁니다(대소문자). | 고침 |  |
| self-study/robotics/ch6/notes.md | 1697 | : tf 나무와 좌표축 그림 | : TF tree와 좌표축 그림 | 좌표 변환 체계는 TF로 쓰고(대소문자), 나무는 2026-12-23의 규칙에 따라 TF tree로 씁니다. 이 줄은 페이지에 나오지 않습니다. | 고침 |  |
| self-study/robotics/ch6/notes.md | 1707 | 발행 → tf 기록 → | 발행 → TF 기록 → | 좌표 변환 체계는 TF로 씁니다(대소문자). 이 줄은 페이지에 나오지 않습니다. | 고침 |  |
| self-study/robotics/ch6/page/build.py | 246 | tf 좌표계 그림의 Windows 판 | TF 좌표계 그림의 Windows 판 | 좌표 변환 체계는 TF로 씁니다(대소문자). | 그대로 | 실습 칸의 이름이 빌드 스크립트 안에 있어서 이 단계가 고칠 수 있는 파일 밖입니다. 6장 빌드를 고칠 때 함께 고치면 됩니다. |

모두 21곳이고 18곳을 고쳤습니다.

## 우리 수업이 다루지 않는 지식 베이스의 용어

지식 베이스 글에서 뽑은 용어 699개 가운데 우리 페이지가 한 번도 쓰지 않고 이 표에도 넣지 않은 것은 388개입니다. 주로 Nav2의 세부 설정, 바퀴 로봇의 하드웨어, 배포와 운영의 도구입니다. 예: keepout zones, costmap filters, Groot2, Foxglove, udev rules, systemd, NTRIP, COBS, LTTng, Husarnet.
