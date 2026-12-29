# path-planning 확인 기록

2026-12-28에 썼습니다. Robotics Roadmap의 강의 `path-planning`(커밋 `5dc3c08`)에서 13장 페이지의 「더 알아보기」에 넣은 부분의 말을 하나씩 근거에 대어 본 기록입니다. 옮긴 글은 `lessons/path-planning.md`이고, 계산은 `check/path-planning.py`가 다시 합니다. 그림 넷은 `check/path-planning-figures.py`가 그립니다. 강의는 Jazzy의 설정을 설명하고 수업은 Lyrical을 쓰므로, 값은 모두 Lyrical에 들어 있는 Nav2 1.5.4에서 다시 읽었습니다.

판정: 맞음 29, 고침 7, 뺌 6, 확인 못 함 0

- 맞음: 계산이나 근거와 같습니다. 조건을 붙였으면 괄호에 적었습니다.
- 고침: 근거와 다르거나, 조건이 빠졌거나, Lyrical에서 달라졌습니다.
- 뺌: 13장이나 14장 페이지에 이미 있거나 이 페이지에 필요 없습니다.

ROS 2와 Nav2는 돌려 보지 않았고 코드와 문서를 읽었습니다. 읽은 판은 4절에 있습니다.

## 1. 강의의 말과 판정

| 번호 | 강의의 말 | 근거와 자리 | 판정 | 옮긴 글에서 |
| --- | --- | --- | --- | --- |
| 1 | costmap은 0~255이고 254는 장애물, 253은 몸이 닿는 칸, 255는 모르는 칸이다 | nav2 `cost_values.hpp`, 13장 페이지 18차시, 교안 navi3 75쪽 | 맞음 | `본 적 없는 칸은 255로 따로 둡니다` |
| 2 | 예제의 global costmap은 static, obstacle, inflation 세 layer다 | nav2 `nav2_params.yaml`의 `global_costmap`. Lyrical에는 구역을 막는 filter가 둘 더 있고 기본은 꺼져 있음 | 맞음 (층만 셋) | `층이 셋 있습니다` |
| 3 | 빔이 끝난 칸은 254, 지나간 칸은 비우고, 2.5m 안만 표시하고 3.0m까지 비운다 | 같은 파일의 `obstacle_max_range`, `raytrace_max_range` | 맞음 (빛이 돌아올 때라는 조건을 더함: `obstacle_layer.cpp` 149행의 `inf_is_valid` 기본 false) | `3.0m까지 지웁니다` |
| 4 | obstacle layer는 큰 값을 남긴다(combination_method 1) | `obstacle_layer.cpp` 96행, `cost_values.hpp`의 `Max = 1` | 맞음 (255는 견주지 않는다는 말을 더함: `costmap_layer.cpp` 140~148행) | `칸마다 큰 값을 남깁니다` |
| 5 | 치운 책장은 static layer에 남아 경로가 그쪽으로 나지 않는다 | 4번과 `static_layer.hpp` 94행(isClearable이 false), `costmap_2d_ros.cpp`의 resetLayers. 지우기를 해도 정적 층은 다시 채워짐 | 맞음 (지우기의 말을 더함) | `정적 층은 지도에서 다시 채워집니다` |
| 6 | cost(d) = 252 exp(-k(d - r))를 내림한다, 0.30m는 198이다 | `inflation_layer.hpp` 122~136행, 계산 | 맞음 (식은 13장 페이지에 있어 숫자만) | `예제 설정에서 198입니다` |
| 7 | 예제는 0.7m와 3.0, plugin 기본은 0.55m와 10.0이다 | `nav2_params.yaml`, `inflation_layer.cpp` 95~99행 | 맞음 | `0.55m와 10이고` |
| 8 | NavFn은 c를 50 + 0.8c로 바꾸고 253 이상은 지나지 못한다 | `navfn.hpp` 48~63행, `navfn.cpp` 244~267행 | 맞음 | `빈칸은 50이고` |
| 9 | 0.30m 칸은 208이라 빈칸 네 개만큼 비싸다 | 계산 | 맞음 | `빈칸 네 개를 지나는 것과 비슷합니다` |
| 10 | 폭 1.2m 복도에서 k = 10이면 경로가 벽 쪽으로 붙는다 | 폭 1.2m에서는 두 설정의 길이 벽에서 0.55m와 0.60m로 거의 같음(가운데가 0.6m). 폭 2m에서 반지름을 1m로 같게 두면 감쇠 3은 1.00m, 감쇠 10은 0.57m. 띠의 넓이와 감쇠가 함께 정함 | 고침 (조건을 재어 적음) | `길은 부풀린 띠의 바로 바깥을 따라갑니다` |
| 11 | tuning guide는 얇게 부풀리는 설정을 흔한 실수로 꼽고 통로 전체에 깔라고 권한다 | Nav2 문서 Tuning Guide의 Inflation Potential Fields | 맞음 | `폭 전체에 깔리게 하라고` |
| 12 | inflation_radius를 로봇 반지름과 같게 두면 벽을 스치는 경로가 가장 싸다 | `corridor.py`의 첫 줄: 벽까지 0.22m | 맞음 | `벽을 스치는 길이 가장 싼 길이 됩니다` |
| 13 | inscribed와 circumscribed 사이에서는 방향에 따라 다르다 | 정의에서 나옴. 0.8m × 0.4m의 예는 우리가 더함 | 맞음 | `칸의 값만으로는 알 수 없습니다` |
| 14 | 원형이 아니면 footprint를 주라, 반지름을 써도 되는 경우 셋 | Tuning Guide의 Robot Footprint vs Radius. 경우 셋은 뺌 | 맞음 | `풋프린트를 그 방향으로 놓고 검사합니다` |
| 15 | Hybrid-A*는 (x, y, θ)에서 원호 셋을 잇고, 끝의 좌표를 그대로 기억하고 칸은 중복을 가릴 때만 쓴다 | Dolgov 등 2008의 33쪽과 그림 2 | 맞음 | `여기 와 본 적이 있나` |
| 16 | Nav2의 Smac은 각도 구간을 더 촘촘히 채우는 여러 primitive를 쓴다 | `smac_planner_hybrid.cpp`와 문서: `allow_primitive_interpolation`의 기본은 false. 기본은 원호 셋(후진을 허락하면 여섯) | 고침 | `Nav2의 Smac Hybrid-A*도 같은 방법입니다` |
| 17 | 강의는 Hybrid-A*의 경로가 가장 짧은지 말하지 않는다 | 논문 33쪽: not guaranteed to find the minimal-cost solution | 고침 (보장이 없다는 말을 더함) | `가장 짧다는 보장이 없습니다` |
| 18 | Junior가 2007년 Urban Challenge에서 썼고 다시 계획하는 데 50~300ms다 | 같은 논문의 초록 | 맞음 (2010년 논문 대신 연 2008년 논문으로) | `50~300ms가 걸렸다고` |
| 19 | 방향 72개는 Smac의 기본값, minimum_turning_radius 0.4m, 기본 DUBIN | Nav2 문서 Smac Hybrid-A*의 기본값 | 맞음 | `회전 반지름은 기본 0.4m입니다` |
| 20 | 두 어림값의 큰 쪽을 h로 쓴다 | nav2 `node_hybrid.cpp` 436~452행, 논문 33쪽 | 맞음 | `둘을 구해 큰 쪽을 씁니다` |
| 21 | 두 어림값은 각각 실제 비용 이하라 admissible하다 | 논문이 그렇게 적음. 8방향 격자의 거리는 곧은 거리보다 8%까지 길 수 있어서 격자로 재면 엄밀하지 않음. 옮기지 않음 | 고침 (말을 뺌) | `더 중요해집니다` |
| 22 | 상태는 100만 칸 × 72 = 7,200만 개다 | 셈은 맞음. 직접 돌린 마당의 115,200개로 바꿈 | 고침 | `115,200개가 됩니다` |
| 23 | 75m 경로에 NavFn 146, Smac 2D 243, Hybrid 144, Lattice 113ms다 | Nav2 문서 Smac Planner(lyrical). 컴퓨터는 적혀 있지 않음 | 맞음 (조건을 더함) | `잰 컴퓨터는 적혀 있지 않으니` |
| 24 | 로봇 형태별 planner의 표 | Tuning Guide의 Planner Plugin Selection | 맞음 | `Smac State Lattice` |
| 25 | local costmap은 3m × 3m, odom, 5Hz, voxel과 inflation이고 global은 1Hz, map이다 | `nav2_params.yaml` | 맞음 | `로봇을 따라다님` |
| 26 | controller는 20Hz다 | 같은 파일의 `controller_frequency` | 맞음 | `1초에 20번` |
| 27 | voxel은 0.05m씩 16칸, 0.8m까지다 | 같은 파일의 `z_resolution`, `z_voxels`. 예제에 이어진 센서는 라이다 하나뿐 | 맞음 (라이다의 말을 더함) | `0.8m 높이까지 봅니다` |
| 28 | 0.5m/s로 달리면 1초에 0.5m, 0.2초면 새로 온 사람을 적는다 | 계산, 25번 | 맞음 | `0.2초 동안 10cm를 갑니다` |
| 29 | local costmap을 odom에 두는 것은 AMCL의 위치가 뛰기 때문이다 | 교안 navi3 106쪽, REP 105 | 맞음 | `조금씩 밀리지만 뛰지 않습니다` |
| 30 | RateController는 1초에 한 번 ComputePathToPose를 부른다(Jazzy 기준, main은 앞에 검사가 있다) | nav2 1.5.4의 `navigate_to_pose_w_replanning_and_recovery.xml`: 목표가 그대로이고 남은 길이 4m보다 짧고 그 길이 유효하면 건너뜀. jazzy와 kilted에는 없음 | 고침 (Lyrical의 트리로) | `남은 길이 4m보다 짧고` |
| 31 | number_of_retries 6, 일곱 번째 실패에서 끝난다 | 같은 XML, `recovery_node.cpp`. `behavior_tree.py`로 순서를 확인 | 맞음 | `일곱째 실패에서 포기합니다` |
| 32 | RoundRobin은 1, 2, 3, 4, 1, 2로 돈다 | `round_robin_node.cpp`: 성공한 뒤에도 차례를 기억함 | 맞음 | `다섯째부터는 처음으로 돌아갑니다` |
| 33 | recovery는 costmap 지우기, 1.57rad, 5초, 0.15m/s로 0.30m다 | 같은 XML | 맞음 | `BackUp 0.30m` |
| 34 | RecoveryNode는 Fallback의 변형이고 PipelineSequence는 Sequence의 변형이다 | `recovery_node.cpp`, `pipeline_sequence.cpp`. 하는 일로 적음 | 고침 (한 줄씩 하는 일로) | `뒤의 자식이 하는 중이어도 앞의 자식을 다시 부릅니다` |
| 35 | 이름 GridBased 아래 plugin만 바꾸면 tree는 그대로다 | 같은 XML의 `default_planner="GridBased"`, `nav2_params.yaml`, `smac_plugin_hybrid.xml`의 이름 | 맞음 (YAML을 더함) | `minimum_turning_radius: 1.5` |
| 36 | 확인 문제: 0.3초 걸리면 1초에 3.3번이 상한이다 | 계산 | 맞음 | `세 번쯤입니다` |
| 37 | Dijkstra와 A*의 방법과 40칸 대 17칸 | 13장 페이지 17차시(수업의 지도와 코드) | 뺌 | `없음:17칸` |
| 38 | admissible heuristic과 증명 | 13장 페이지 17차시에 일관성까지 있음 | 뺌 | `없음:Manhattan` |
| 39 | 대학 건물에서 37.4 mile을 달린 실험 | 이 페이지에 필요 없음 | 뺌 | `없음:37.4` |
| 40 | expected_planner_frequency 20Hz는 경고의 기준이다 | 설정의 자세한 값 | 뺌 | `없음:expected_planner_frequency` |
| 41 | 10초마다 다시 계산하는 tree도 있다 | 문서에 있음. 처음 읽는 데 필요 없음 | 뺌 | `없음:consistent_replanning` |
| 42 | 255는 allow_unknown이면 비용 253으로 지나갈 수 있다 | `navfn.cpp` 262행과 같음. 설정의 자세한 값 | 뺌 | `없음:allow_unknown` |

우리가 더한 말의 근거입니다. 숫자는 `check/path-planning.py`가 다시 셉니다.

- 복구의 차례에 대한 말("자리를 옮기는 일이 맨 뒤에 있습니다")은 XML의 순서를 보고 쓴 우리의 풀이입니다. Nav2의 문서는 순서만 적습니다.
- 자동차 꼴 로봇에서 `Spin`을 뺀다는 말: `Spin`은 제자리에서 도는 동작이라는 정의에서 나옵니다. 제어기의 말은 Tuning Guide의 Controller Plugin Selection 표입니다(DWB는 Differential과 Omnidirectional만).
- 뒤로 물러서기 전에 뒤쪽이 센서에 보이는지 보라는 말: 예제 설정의 센서는 라이다 하나이고, 라이다가 앞만 보는 로봇이면 뒤쪽 칸은 비었다고도 막혔다고도 적히지 않습니다. BackUp은 지역 비용 지도로 부딪힘을 봅니다(`nav2_behaviors`).
- 행동 트리의 작은 코드는 시간과 막힘을 단순하게 두었습니다. 실제 제어기 서버는 명령을 못 내는 것을 0.3초까지 참고(`failure_tolerance`), 나아가지 못하는 것은 10초를 봅니다.

## 2. 고친 것 가운데 뜻이 달라진 것

- 10번. 강의의 말은 방향이 맞지만 예로 든 폭 1.2m에서는 차이가 거의 없습니다. 띠가 가운데까지 닿아야 하고, 닿더라도 감쇠가 크면 바깥쪽의 값이 0에 가까워 길이 다시 붙습니다. 처음 옮긴 글은 띠의 넓이만 정한다고 적었고, 확인하면서 고쳤습니다.
- 30번. 교안 navi3 112쪽도 1초마다 다시 계획한다고 적습니다. Lyrical에서는 목표에서 4m 안에 들면 있던 길을 씁니다. 글에 상자로 적었습니다.
- 17번. 17차시의 A*를 배운 독자는 Hybrid-A*도 가장 짧은 길을 준다고 여기기 쉽습니다.

## 3. 뺀 것과 그 자리

비용의 식과 표(13장 18차시, 교안 navi3 77쪽), 다익스트라와 A*와 휴리스틱(13장 17차시), 도착 판정과 막힘(14장 24차시), 제어기의 종류(14장 `path-tracking`), 대학 건물의 실험, 설정의 자세한 값. 강의의 그림 여섯은 쓰지 않았습니다.

## 4. 읽은 자료

| 자료 | 판 |
| --- | --- |
| ros/rosdistro | `lyrical/distribution.yaml` (2026-12-28에 받음): navigation2 1.5.4-1 |
| ros-navigation/navigation2 | 태그 1.5.4, 커밋 `c98a7db`. 기본 트리는 가지 jazzy(`7d8a187`)와 kilted(`f3ead29`)에서도 읽음 |
| ros-navigation/docs.nav2.org | 가지 lyrical, 커밋 `5d6b4d7`: Tuning Guide, Smac Planner, Smac Hybrid-A*, Navigate To Pose, IsGoalNearby |
| Dolgov 등 2008 (AAAI 워크숍 WS-08-10) | pdftotext로 끝까지 |
| 교안 | navi3 74~78쪽, 86쪽, 95~97쪽, 101~112쪽, path2 25쪽과 48쪽 |

## 5. 다시 확인 (2026-12-29, 글을 쓰지 않은 쪽)

- 복도의 네 길은 SciPy의 `dijkstra`로 따로 짜서 길이와 거리가 모두 같았습니다. 반지름 1m에 감쇠 10인 경우를 더 돌리다가 10번의 풀이가 모자란 것을 찾았습니다. 코드와 그림에 다섯째 길로 넣었습니다.
- 원문에서 다시 본 것: 1.5.4의 기본 트리와 `nav2_params.yaml`, `recovery_node.cpp`, `costmap_layer.cpp`, `navfn.hpp`, `node_hybrid.cpp`, `smac_planner_hybrid_impl.hpp`, 가지 jazzy와 kilted의 트리, 문서 Tuning Guide와 Smac Planner, Dolgov 등 2008.
- 고친 것: 10번, "앞의 것일수록 로봇을 덜 움직입니다"(둘째가 돌기이고 셋째가 기다리기라서 맞지 않음). 더한 것: 255가 견줌에 끼지 않는 것, 자동차 꼴 로봇에는 트리의 `Spin`과 제어기도 바꿔야 한다는 것.
