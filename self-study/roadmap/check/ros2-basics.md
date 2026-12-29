# ros2-basics 확인 기록

2026-12-29에 썼습니다. Robotics Roadmap의 강의 `ros2-basics`(커밋 `5dc3c08`)에서 5장 페이지에 없는 부분만 옮기고, 수업의 판에 맞춰 고치고 더한 기록입니다. 글은 `lessons/ros2-basics.md`이고 5장 페이지의 「더 알아보기」에 들어갑니다. 계산은 `check/ros2-basics.py`가 다시 합니다. PC에서 먼저 확인한 것이 없어서 모두 여기서 확인했습니다.

판정: 맞음 26, 고침 7, 뺌 12, 확인 못 함 0

- 맞음: 근거나 계산과 같습니다. "더함"은 강의에 없는 말을 우리가 근거를 찾아 넣은 것입니다.
- 고침: 근거와 달라서, 또는 조건이 빠져 있어서 고쳐 썼습니다.
- 뺌: 5장 페이지나 다른 페이지에 이미 있어 옮기지 않았습니다.
- 확인 못 함: 없습니다.

표의 마지막 칸은 옮긴 글에 있어야 하는 말과 수입니다. `test_roadmap.py`가 맞음과 고침의 줄마다 찾습니다. 뺌의 줄에서 `없음:` 뒤의 말은 옮긴 글에 없어야 합니다.

**판.** 강의는 Jazzy를 설명하고 수업은 Lyrical을 씁니다. 모두 Lyrical의 `lyrical` 가지에서 다시 읽었습니다(2026-12-29에 받음): ros2_documentation `c0480a3`, ros2cli 0.40.12 `1605711`, rcl 10.4.7 `ca4e219`, rmw_zenoh 0.10.10 `d42e2ad`, image_common `eefd790`, image_transport_plugins `fd3ce11`. 앞의 세 패키지는 rosdistro가 Lyrical에 푼 판과 같은 번호입니다.

**돌려 보지 않은 것.** ROS 2의 명령은 하나도 돌리지 않았습니다. 글의 첫머리에 그렇게 적었습니다. 두 컴퓨터, WSL의 mirrored, Zenoh의 라우터도 해 보지 않았습니다. 팀 프로젝트의 컨테이너 표는 2026-12-01에 학습자 PC에서 돌린 결과입니다.

## 1. 옮긴 부분과 더한 부분

| 번호 | 강의의 말(또는 더한 말) | 근거와 자리 | 판정 | 옮긴 글에서 |
| --- | --- | --- | --- | --- |
| 1 | 640 × 480 컬러 사진은 921,600바이트, 1초에 30장이면 221Mbit/s (101~108행) | 계산 | 맞음 | `921{,}600` `221Mbit/s` |
| 2 | `Twist`는 48바이트 (112~118행) | 계산. 머리말과 통신이 덧붙이는 몫은 뺌 | 맞음 | `48바이트입니다` |
| 3 | 54Mbit/s로는 1초에 7.3장 (121행) | 계산. 논문의 상한 54Mbps도 확인(III장 F절의 mininet 실험. 그 실험의 메시지는 1,000바이트였고 사진이 아님) | 맞음 | `7.3\)장만` |
| 4 | 사진은 JPEG로 압축해 보낸다 (123행) | `compressed_publisher.cpp` 60~98행: 기본 `format` jpeg, `jpeg_quality` 95. 토픽 이름은 `simple_subscriber_plugin.hpp` 108행의 `base_topic + "/" + getTransportName()` | 맞음 | `품질 95입니다` |
| 5 | (더함) 누른 사진의 크기 | 수업 자료의 사진 셋(mediapipe 실습 한 장, 6장의 SO-101 두 장)을 640 × 480으로 줄여 OpenCV 5.1.0으로 품질 95: 100,710, 79,838, 71,962바이트. 장면에 따라 다르다고 적음 | 맞음 | `72,000~101,000바이트` |
| 6 | (더함) 깊이 사진에는 `compressedDepth` | `compressed_depth_image_transport`의 `codec.cpp` 67행, 기본이 png | 맞음 | `PNG를 쓰는` |
| 7 | 사진은 작은 조각으로 나뉘고 하나만 빠져도 늦어진다 (207행) | 문서 DDS tuning의 Cross-vendor tuning(IP 조각이 하나라도 빠지면 그 UDP 묶음이 완성되지 않음). 다시 보내지 않을 때는 늦어지지 않고 사라지므로 두 경우를 나눔 | 고침 | `사진 한 장이 완성되지 않습니다` |
| 8 | (더함) 패킷 627개와 68개, 온전히 닿는 비율 53%와 93% | 계산. 1,500 − 20 − 8 = 1,472바이트, 패킷이 저마다 따로 빠진다고 봄(글에 적음) | 맞음 | `93%가 닿습니다` |
| 9 | reliable은 실어 나를 양을 늘리지 못한다 (211~213행) | 계산 | 맞음 | `23장은 닿지 못합니다` |
| 10 | 프로세스 사이는 1MB까지 1ms 아래, 8MB에서 7.85ms (124~125행) | Macenski 외 2022, III장 F절 원문. 조건을 더함: 2021-09-23의 Rolling, Cyclone DDS, 1초에 1,000개 | 고침 | `7.85ms였습니다` `Cyclone DDS로` |
| 11 | intra-process는 8MB 아래 모든 크기에서 95%가 1ms 안 (127~128행) | 같은 자리("95th percentile latency below 1 millisecond for all sizes below 8 MB") | 맞음 | `100개 가운데 95개가 1ms 안에` |
| 12 | (더함) Fast DDS는 같은 컴퓨터 안에서 공유 메모리를 쓴다 | Fast DDS 문서 transport("SHM ... created by default"), rmw_fastrtps(Lyrical) README | 맞음 | `공유 메모리로 건넵니다` |
| 13 | 깊이 10이면 300ms 전 사진, 깊이 1이면 33ms 안 (253~263행) | 계산과 30Hz, 10Hz의 흉내. 흉내에서는 300~334ms와 0~34ms | 맞음 | `15cm를 갑니다` |
| 14 | (더함) `ros2 topic delay`와 시계 | `ros2topic/verb/delay.py`: 메시지의 header 시각과 지금의 차이 | 맞음 | `두 시계가 맞아 있어야` |
| 15 | 같은 네트워크의 노드는 multicast로 서로를 찾고 `ROS_DOMAIN_ID`로 나눈다, 기본은 0 (456행) | 문서 About-Domain-ID, Improved-Dynamic-Discovery(`SUBNET`이 기본) | 맞음 | `이 방식을 multicast라고` |
| 16 | 범위를 줄이는 길이 번호뿐인 것처럼 읽힌다 | `ROS_AUTOMATIC_DISCOVERY_RANGE`가 Iron부터 있음. 값 넷 가운데 셋을 옮김. `rcl/discovery_options.c` 43~88행으로 확인. 없는 값을 적으면 경고하고 `LOCALHOST`로 봄 | 고침 | `아무도 찾지 않습니다` |
| 17 | (더함) 한쪽만 `LOCALHOST`면 다른 컴퓨터와 이어지지 않는다 | 문서 Improved-Dynamic-Discovery의 둘째 표 | 맞음 | `다른 컴퓨터와 이을 때는 한쪽만` |
| 18 | (더함) `ROS_LOCALHOST_ONLY`는 없어졌다 | Kilted의 changelog("Removed deprecated localhost_only", rcl #1169), Lyrical의 rcl 소스에 이름이 없음 | 맞음 | `2025년의 Kilted에서 없어졌습니다` |
| 19 | 두 팀이 같은 번호면 한 팀의 `/cmd_vel`이 다른 팀의 로봇을 움직일 수 있다 (457행) | 15번에서 나옴. 번호는 일부러 맞출 수도 있어서 보안 장치로 볼 수 없음을 더함 | 고침 | `자물쇠가 아닌 점` |
| 20 | (더함) WSL의 기본은 NAT이고 multicast는 mirrored의 좋은 점 | Microsoft Learn의 Accessing network applications with WSL("Multicast support"). 해 보지 않았다고 글에 적음 | 맞음 | `두 컴퓨터로 해 보지 않았습니다` |
| 21 | 포트는 7400 + 250d, 프로세스마다 + 10 + 2p (466~470행) | 문서 About-Domain-ID의 설명과 계산기. 포트는 둘씩(7400과 7401, 7410과 7411)이라 코드에 넷을 적음 | 맞음 | `자기만의 포트를 둘씩` |
| 22 | 도메인 1의 121번째 프로세스가 도메인 2와 겹친다 (470행) | 계산과 문서("121st process ... 7900 and 7901") | 맞음 | `121번째 프로세스` |
| 23 | 안전한 값은 0~101과 215~232 (473~474행) | 계산과 문서(Linux) | 맞음 | `102부터 214까지` |
| 24 | (더함) 도메인 101은 프로세스 54개까지 | 계산과 문서("54") | 맞음 | `프로세스 54개까지만` |
| 25 | 기본 DDS는 Fast DDS이고 Cyclone DDS 등으로 바꿀 수 있다 (453행) | 문서 About-Different-Middleware-Vendors의 표. Lyrical에서는 DDS가 아닌 Zenoh도 "Full support" | 고침 | `rmw_zenoh_cpp` |
| 26 | 구현이 다르면 통신된다는 보장이 없다 (454행) | Zenoh와 DDS는 서로 다른 통신이라 아예 보지 못함 | 고침 | `모두 함께 바꿔야 합니다` |
| 27 | (더함) Zenoh는 라우터가 있어야 서로를 찾고, 한 컴퓨터 안의 메시지는 바로 간다 | 문서 Working-with-Zenoh의 note, rmw_zenoh `docs/design.md` 12, 79, 86행 | 맞음 | `라우터를 먼저 띄워야 합니다` |
| 28 | (더함) 처음에는 컴퓨터 안에서만, `ROS_DOMAIN_ID`는 그대로, 두 환경 변수는 안 듣는다 | README의 Connecting multiple hosts, `docs/design.md` 125행, 문서 Improved-Dynamic-Discovery의 warning | 맞음 | `는 듣지 않습니다` |
| 29 | (더함) QoS가 맞지 않는 일이 거의 없다 | 문서("in Zenoh, there are essentially no incompatible QoS settings") | 맞음 | `끊기는 일이 거의 없습니다` |
| 30 | 증상별 도구의 표 (432~440행) | 명령은 모두 있음. `--verbose`, `hz`, `bw`는 같음. 도우미의 묵은 목록, multicast 시험, `delay`, `doctor`를 더하고 증상의 순서로 바꿈. `ros2 multicast`는 문서 Installation-Troubleshooting, `doctor`의 QoS 짝은 `ros2doctor/api/qos_compatibility.py` | 고침 | `ros2 multicast receive` `ros2 doctor` |
| 31 | (더함) `echo`, `hz`, `bw`, `delay`는 발행자의 QoS에 맞춰 구독한다 | `ros2cli/qos.py`의 `choose_qos`를 네 명령이 부름. 발행자가 모두 RELIABLE이면 RELIABLE, 아니면 BEST_EFFORT. QoS를 손으로 적으면 맞추지 않음. 타입도 그래프에서 가져오므로(`echo.py` 179행의 `get_msg_class`) 명령줄에서 보인다고 내 노드의 이름과 타입이 맞는 것은 아님 | 맞음 | `먼저 알아보고 거기에 맞춰` |
| 32 | (더함) `hz`와 `bw`는 받은 빠르기를 잰다 | 두 명령의 도움말("reflects the receiving rate on subscription") | 맞음 | `빠르기를 잽니다` |
| 33 | 깊이 카메라 2바이트는 147Mbit/s (131~135행) | 계산 | 맞음 | `147Mbit/s입니다` |

## 2. 옮기지 않은 부분

| 번호 | 강의의 말 | 까닭 | 판정 | 옮긴 글에서 |
| --- | --- | --- | --- | --- |
| 34 | Ghost Robotics의 90%, ROS 2를 쓰는 곳들 | 이 장에 필요 없음 | 뺌 | `없음: Ghost` |
| 35 | 프로그램을 나누는 까닭, `roscore` (32~56행) | 19차시 | 뺌 | `없음: roscore` |
| 36 | 노드와 토픽, 메시지의 형식 (58~95행) | 20차시 | 뺌 | `없음: JointState` |
| 37 | 서비스와 액션 (139~164행) | 21, 22차시 | 뺌 | `없음: 서비스` |
| 38 | 파라미터와 launch (166~183행) | 21, 23차시 | 뺌 | `없음: launch` |
| 39 | QoS의 세 정책과 호환표 (185~240행) | 21차시. 두 갈래만 다시 부름 | 뺌 | `없음: TRANSIENT_LOCAL` |
| 40 | executor와 밀린 타이머 (269~328행) | 22차시, 7장의 `ros2-control#timing`, 12장의 `pid-control#late` | 뺌 | `없음: 타이머` |
| 41 | 시뮬레이션 시간 (330~343행) | 22차시 | 뺌 | `없음: use_sim_time` |
| 42 | ros2_control의 고리 (345~363행) | 7장의 `ros2-control` | 뺌 | `없음: ros2_control` |
| 43 | tf2와 좌표계의 나무 (365~424행) | 6장, 2장의 `transforms` | 뺌 | `없음: tf2` |
| 44 | `ros2 bag` (440~445행) | 23차시 | 뺌 | `없음: ros2 bag` |
| 45 | 핵심 질문과 퀴즈 | 위에서 뺀 내용이 대부분. 문제 하나를 옮기고 하나를 새로 냄 | 뺌 | `없음: 핵심 질문` |

## 3. 읽은 자료

| 자료 | 읽은 곳 |
| --- | --- |
| ROS 2 문서(lyrical) | About-Domain-ID, Improved-Dynamic-Discovery, Working-with-Zenoh, About-Different-Middleware-Vendors를 끝까지. DDS-tuning의 Cross-vendor, Installation-Troubleshooting의 multicast, ros2doctor 안내, topic bw의 note |
| ros2cli | `ros2cli/qos.py`의 `choose_qos`, `ros2topic/verb`의 bw, hz, delay, echo, `ros2doctor/api/qos_compatibility.py` |
| rcl | `rcl/src/rcl/discovery_options.c` |
| rmw_zenoh | README의 Configuration까지, `docs/design.md`의 찾은 줄 |
| image_common, image_transport_plugins | 4번과 6번에 적은 줄 |
| Macenski 외(2022), arXiv 2211.07752 | III장 F절 Performance and Reliability |
| Fast DDS 문서, rmw_fastrtps README | transport의 기본값, 공유 메모리의 줄 |
| Microsoft Learn | WSL의 네트워크 방식 두 절 |

## 4. 다시 확인 (2026-12-29)

글을 쓰지 않은 쪽이 본문을 처음부터 읽고, 수를 따로 계산하고, 위에 적은 커밋의 문서와 코드를 다시 열었습니다. 수는 모두 같았습니다(대기열은 30Hz와 10Hz를 따로 흉내 내어 300ms와 0ms. 두 박자가 맞물린 자리에 따라 33ms까지 커짐). 고친 것은 이렇습니다.

1. **"명령줄에서 보이면 이름과 타입이 멀쩡합니다."** 틀린 말이었습니다. 명령은 사람이 친 이름으로, 발행자의 타입을 가져와 구독합니다. 내 노드에 적은 이름과 타입은 그대로 남는 의심거리입니다. 표의 셋째 줄, 그 아래 설명, 문제 2의 답을 고쳤습니다. `ros2 topic info --verbose`는 발행자와 구독자를 모두 적으므로(`info.py`) 내 노드가 목록에 있는지부터 보게 했습니다.
2. **`LOCALHOST`와 컨테이너.** 컨테이너 안에서는 그 컨테이너 하나가 "이 컴퓨터"라는 말을 더했습니다. 문서의 둘째 표(다른 host)를 따로 띄운 컨테이너에 적용한 추론이고 돌려 보지 않았습니다.
3. **intra-process communication.** rclcpp의 기능이고 rclpy에는 없다는 말을 더했습니다(문서 Intra-Process-Communication은 C++ 예제뿐이고, rclpy의 `Node`와 `create_subscription`에 켜는 인자가 없음).
4. **Zenoh 설치.** 수업의 명령(`--network none`, `--rm`)으로는 받을 수 없고 남지도 않는다는 말을 더했습니다.
5. **54Mbit/s.** 장치에 적힌 빠르기가 아닌, 실제로 지나갈 수 있는 양으로 적었습니다.

다시 열어 본 원본: About-Domain-ID(54개와 120개의 셈), Improved-Dynamic-Discovery의 두 표(한쪽이 `LOCALHOST`면 어느 쪽이든 상대의 주소를 적어야 이어짐), `rcl/discovery_options.c`, rcl의 CHANGELOG(#1169), `ros2cli/qos.py`, `ros2topic`의 info와 echo와 delay, `ros2doctor/api/qos_compatibility.py`, `compressed_publisher.cpp`의 기본값(jpeg, 95), rmw_zenoh의 README와 `docs/design.md`, Middleware-Vendors의 표(Kilted부터 바이너리로 나옴), 논문의 III장 F절.
