# motion-planning 확인 기록

2026-12-28에 썼습니다. Robotics Roadmap의 강의 `motion-planning`(커밋 `5dc3c08`)에서 13장 페이지의 「더 알아보기」에 넣은 부분의 말을 하나씩 근거에 대어 본 기록입니다. 옮긴 글은 `lessons/motion-planning.md`이고, 계산은 `check/motion-planning.py`가 다시 합니다. 그림 넷은 `check/motion-planning-figures.py`가 그립니다. 강의의 그림은 다른 팔과 다른 장면을 그린 것이라 쓰지 않았습니다.

판정: 맞음 33, 고침 7, 뺌 8, 확인 못 함 0

- 맞음: 계산이나 근거와 같습니다. 조건을 붙였으면 괄호에 적었습니다.
- 고침: 근거와 다르거나, 조건이 빠졌거나, 수업의 팔로 바꿔 다시 계산했습니다.
- 뺌: 13장 페이지에 이미 있거나 이 페이지에 필요 없습니다.

ROS 2와 MoveIt 2는 돌려 보지 않았고 코드와 문서를 읽었습니다. 읽은 판은 4절에 있습니다.

## 1. 강의의 말과 판정

| 번호 | 강의의 말 | 근거와 자리 | 판정 | 옮긴 글에서 |
| --- | --- | --- | --- | --- |
| 1 | MoveIt 2는 planner를 정하지 않으면 OMPL의 RRTConnect를 쓴다 | moveit2 `ompl_interface.cpp` 209~230행: 그룹의 `default_planner_config`가 없으면 `geometric::RRTConnect` | 맞음 | `아무것도 정하지 않으면 OMPL의 RRTConnect입니다` |
| 2 | 둘레가 넓은 점의 Voronoi 영역이 넓어서 더 자주 뽑히고, tree가 빈 곳으로 퍼진다 | 가장 가까운 점을 고르는 규칙에서 나옴. 강의의 까닭을 쉬운 말로 | 맞음 | `아직 가 보지 않은 곳으로 먼저 뻗습니다` |
| 3 | 한 반복에서 A를 한 걸음 뻗고, 막히면 잇기를 건너뛰고 역할만 바꾼다 | ompl `RRTConnect.cpp`의 `solve`: `gs != TRAPPED`일 때만 연결을 시도 | 맞음 | `이번 바퀴는 여기서 끝납니다` |
| 4 | B가 새 점에 닿거나 막힐 때까지 계속 뻗는다 | 같은 함수의 `while (gsc == ADVANCED)` | 맞음 | `쉬지 않고 걷습니다` |
| 5 | 2관절 예: 144번, 41개와 44개, 451.2° | 강의의 팔과 장면. 수업의 팔과 자세 가, 나로 다시 돌림: 씨앗 0에서 82개, 35개와 29개, 4.53rad | 고침 | `35개와 29개` |
| 6 | connect를 쓰면 흔히 3~4배 빨라졌다고 저자들이 적었다 | 논문 5절: 나무 둘에 connect 대신 한 걸음만 쓴 방법과 견준 값이고, 트인 곳에서 특히 그렇다고 적음. 빽빽한 곳에서는 조금 느려진다고 이어 적음. 우리 장면에서는 씨앗 20개로 잼 | 고침 (빽빽한 곳의 말을 더함) | `장애물이 빽빽한 곳에서는 조금 느려졌다고` |
| 7 | RRT-Connect의 경로는 짧은 길이 아니다 | 씨앗 20개의 평균이 두 방법 모두 5.77rad(우연). 다른 씨앗 200개로는 5.94rad와 5.39rad이고, 둘 다 PRM의 3.68rad보다 김 | 맞음 (씨앗을 늘린 값을 더함) | `똑같은 숫자가 나온 것은 우연입니다` |
| 8 | 길이 있으면 표본이 늘수록 못 찾을 확률이 0에 가까워진다 | Karaman과 Frazzoli 2011의 정의 14, 정리 16(RRT). 지수로 준다는 것도 같은 곳 | 맞음 | `찾을 확률이 1에 가까워집니다` |
| 9 | 길의 둘레에 여유가 있을 때만이다 | 같은 논문 4.1절의 robustly feasible | 맞음 | `조금이라도 있어야 합니다` |
| 10 | RRT-Connect에도 이 성질이 있다 | Kuffner와 LaValle 2000의 따름정리 1(4절), 교안 path2 74쪽 | 맞음 | `RRT와 RRT-Connect가 이 성질을 가집니다` |
| 11 | k를 고정한 PRM에는 보장이 그대로 적용되지 않는다 | 같은 논문 정리 17은 k = 1만 다룸. 이 페이지에 PRM의 부분이 없어서 뺌 | 뺌 | `없음:sPRM` |
| 12 | 틈이 좁을수록 표본이 훨씬 많이 필요하다 | `narrow_gap.py`: 틈 2m에서 0.1m까지 | 맞음 (숫자를 우리가 잼) | `열세 번만 찾았고` |
| 13 | 어떤 방법이든 길이 없음을 증명하지 못한다 | CHOMP 문서의 "non-existence of a solution cannot be reported". 표본 기반 방법에 한한 말로 좁힘 | 고침 | `길이 없다는 증명이 되지 못합니다` |
| 14 | RRT는 최적으로 수렴하지 않는다 | 같은 논문 정리 33 | 맞음 | `가장 짧은 길에 다가가지 못한다` |
| 15 | 반경은 (log n / n)의 1/d제곱으로 줄이고, 비례 상수는 하한보다 커야 한다 | 같은 논문 3절과 정리 38 | 맞음 | `이렇게 줄여도 가장 짧은 길로 다가간다는 약속은 남습니다` |
| 16 | OMPL도 같은 하한에 rewireFactor를 곱한 반경을 쓰고 maxDistance로 제한한다 | ompl 2.0.2 `RRTstar.h` 445행: `useKNearest_{true}`. 기본은 반경이 아니고 가까운 k개이며 k는 log n에 비례 | 고침 | `기본으로 반지름을 쓰지 않습니다` |
| 17 | Panda의 visual mesh는 134,924개, collision mesh는 2,364개, 57분의 1 | moveit_resources의 STL과 DAE에서 셈 | 맞음 | `57분의 1입니다` |
| 18 | FCL은 bounding volume의 계층으로 검사하고 MoveIt 2는 OBBRSS를 쓴다 | moveit2 `collision_common.cpp` 949~991행. 종류의 이름은 빼고 하는 일만 적음 | 맞음 | `겹친 짝만 다시 봅니다` |
| 19 | 충돌 검사가 계획의 계산을 좌우한다 | MoveIt 문서 Kinematics의 ACM 절: close to 90% | 맞음 | `90% 가까이를 쓸 때가 많다고` |
| 20 | padding의 기본값은 0.0이다 | moveit2 `planning_scene_monitor.cpp` 1672~1675행 | 맞음 | `기본값은 0입니다` |
| 21 | padding을 키우면 막힌 자세가 12.3%에서 23.0%로 늘고 0.11m에서 길이 없다 | 강의의 팔. 이 페이지 20차시에 수업의 팔로 잰 여유 0, 30, 60mm가 있음 | 뺌 | `없음:23.0%` |
| 22 | 검사 간격은 전체 크기의 비율이고 기본값은 0.01이다 | ompl `StateSpace.cpp` 93행, moveit2 `model_based_planning_context.cpp` 295~316행 | 맞음 | `적지 않으면 0.01입니다` |
| 23 | 전체 크기는 관절 범위의 합, 거리는 관절별 차이의 합이다 | moveit2 `joint_model_group.cpp` 455~476행(distance factor는 1) | 맞음 | `모두 더한 값입니다` |
| 24 | Panda는 34.54rad, 간격 0.345rad(19.8°), 손끝 0.28m | `panda.urdf`의 범위로 계산 | 맞음 | `0.28` |
| 25 | 둘 다 정하면 더 촘촘한 쪽을 쓴다 | 문서와 달리 2.15.2에서는 `maximum_waypoint_distance`를 정할 길이 없음: 값을 넣는 함수 `PlanningContextManager::setMaximumSolutionSegmentLength`를 부르는 곳이 저장소에 없어 값이 늘 0임. OMPL Planner 문서의 링크는 ROS 1의 `OMPLDynamicReconfigure.cfg`를 가리킴 | 고침 (ROS 1의 설정이라고 적음) | `이 이름을 읽는 곳이 없습니다` |
| 26 | OMPL은 range가 0이면 C-space 크기의 0.2배를 걸음으로 쓴다 | `MagicConstants.h` 73행과 `SelfConfig.cpp` 98행이 맞음. 처음 읽는 데 필요하지 않음 | 뺌 | `없음:0.2배` |
| 27 | link 11개, 쌍 55개 가운데 34쌍(Adjacent 10, Never 23, Default 1)을 끄고 21쌍만 본다 | `panda.srdf`를 세어 봄 | 맞음 | `55짝 가운데 21짝만` |
| 28 | Setup Assistant는 자세 10,000개를 만들고, 95% 이상 닿으면 Always다 | moveit2 `default_collisions_widget.cpp` 98, 126, 229행, `compute_default_collisions.cpp` 196~240행 | 맞음 | `95% 넘게 닿으면 Always로` |
| 29 | 문서는 sampling density를 최대로 올리라고 권한다 | Setup Assistant 문서의 둘째 단계. 최댓값은 슬라이더 99에서 100,000개 | 맞음 (최댓값을 더함) | `가장 큰 값은 100,000개입니다` |
| 30 | Never는 절대 닿지 않는다는 증명이 아니다 | `allowed_collisions.py`: 자세 10개로는 드물게 닿는 두 짝이 Never가 됨 | 맞음 (수업의 팔로 보임) | `드물게 닿는 짝까지 검사에서 빠집니다` |
| 31 | request adapter가 시작 자세의 범위와 충돌을 보고, 실패하면 planner를 부르지 않는다 | moveit2 `planning_pipeline.cpp`의 `generatePlan`, `check_start_state_bounds.cpp` 186행, `check_start_state_collision.cpp` 100행 | 맞음 | `계획기를 부르지 않고 끝냅니다` |
| 32 | response adapter는 time parameterization, ValidateSolution, DisplayMotionPath 차례다 | moveit2 `moveit_configs_utils/default_configs/ompl_planning.yaml` | 맞음 (화면에 보내는 셋째는 적지 않음. ValidateSolution은 궤적의 점만 봄: `planning_scene.cpp`의 `isPathValid`) | `궤적(trajectory)의 점을 모두 다시 검사합니다` |
| 33 | 기본 planning 시간은 5초, 시도는 1번이고 평균이 아니라 한도다 | moveit2 `move_group_interface.cpp` 164~165행 | 맞음 | `5초는 포기하기까지의 한도입니다` |
| 34 | 찾고 남은 시간을 단순화에 쓴다 | `model_based_planning_context.cpp`의 `simplifySolution(allowed_planning_time - ptime)` | 맞음 | `찾고 남은 시간은 길을 다듬는 데 씁니다` |
| 35 | 시도가 2 이상이면 동시에 최대 4 thread로 풀고 hybridization으로 고른다 | 같은 파일의 `solve`, `planning_context_manager.cpp` 261행 | 맞음 (thread의 수는 적지 않음) | `좋은 부분을 이어 붙입니다` |
| 36 | ACM, 물체, octomap을 planning scene이 담는다 | MoveIt 문서 Planning Scene Monitor와 move_group | 맞음 | `ACM을 모은 장면입니다` |
| 37 | planning 시간을 늘려도 시작 자세가 충돌 중이면 소용없다 | 31번. 실패의 이름을 표로 더함(`moveit_msgs`의 MoveItErrorCodes와 `logPlannerStatus`) | 고침 (이름과 단계를 더함) | `먼저 볼 것` |
| 38 | Humble에는 response adapter가 없다 | 수업은 Lyrical을 씀 | 뺌 | `없음:Humble` |
| 39 | Pilz의 PTP는 가장 오래 걸리는 관절에 맞추고, LIN의 방향은 slerp다 | Pilz 문서의 PTP와 LIN. 셋 말고 POLYLINE도 있음 | 맞음 | `함께 출발하고 함께 도착합니다` |
| 40 | Pilz의 경로가 충돌하면 ValidateSolution에서 실패한다 | moveit2 `pilz_industrial_motion_planner_planning.yaml`의 response adapter | 맞음 | `닿으면 실패` |
| 41 | CHOMP는 기본 설정으로 장애물이 많으면 local minimum에 갇히기 쉽다 | CHOMP 문서의 "Choosing parameters" | 맞음 | `국소 최소점` |
| 42 | OMPL 경로를 CHOMP의 초기값으로 쓴다 | CHOMP 문서의 끝, moveit2 `planning_pipeline.cpp`: `planning_plugins`를 차례로 부르고 앞의 답을 뒤에 넘김 | 고침 (설정의 이름을 더함) | `OMPL이 찾은 길이 CHOMP의 처음 길이 됩니다` |
| 43 | STOMP는 꼭짓점 60개, 후보 30개, 최대 40번이고 gradient가 필요 없다 | STOMP 문서의 설정과 moveit2 `stomp_planning.yaml` | 맞음 | `후보 30개를 만들고 40번까지` |
| 44 | cuRobo는 문제 2,600개에 평균 50ms, Tesseract는 2.95초다 | 논문(arXiv 2310.17274) 머리말과 6절, RTX 4090 | 맞음 | `평균 2.95초였습니다` |
| 45 | 성공률 99.8%와 98.53%, 98번째 백분위 260ms와 22초 | 앞의 둘은 논문과 같음. 이 페이지에는 많음 | 뺌 | `없음:98.53` |
| 46 | C-space, C-obstacle, 2° 칸 32,400개 가운데 12.3% | 13장 페이지 16차시 | 뺌 | `없음:32,400` |
| 47 | 관절 수와 칸 수, 1 bit씩 9.8 GB | 13장 페이지 18차시의 표(칸마다 1바이트) | 뺌 | `없음:9.8` |
| 48 | PRM, RRT의 한 걸음, shortcut, 경로 품질의 그림 | 13장 페이지 18차시와 19차시 | 뺌 | `없음:316.1` |

우리가 더한 말의 근거입니다. 숫자는 `check/motion-planning.py`가 다시 셉니다.

- 수업의 검사기가 받침과 손목의 짝을 보지 않는다는 말: `lab_scene.py`의 `pairs`(기둥 9짝과 위팔과 손목 1짝). MuJoCo 4.0.1의 `mj_geomDistance`로 자세 10,000개를 재어 `allowed_collisions.py`의 답과 모두 같았고, 받침과 손목이 닿은 77개 가운데 22개는 다른 짝이 닿지 않아 수업의 검사기(여유 0)가 비었다고 답했습니다. 수업의 길(씨앗 0)에서 손목 마디는 받침의 겉면에서 가장 가까울 때 0.151m입니다.
- "실제 팔에서 실행하기 전에"의 문장: planning scene에 없는 것은 검사하지 않는다는 것은 `generatePlan`이 planning scene만 넘겨받는 데서 나옵니다. 속도를 낮추라는 말은 `ros2-control`의 "실제 팔을 켜기 전에"와 같습니다.
- 뺌에 넣지 않은 것 하나: 확인 문제와 문제 1, 2는 새로 썼습니다.

- `FAILURE`의 줄: `add_time_optimal_parameterization.cpp`가 시각을 매기지 못하면 `FAILURE`를 적습니다. 가속도의 한계가 없을 때도 그렇습니다(`time_optimal_trajectory_generation.cpp` 994행).
- Pilz의 LIN과 CIRC가 관절의 한계를 넘으면 실패한다는 말: Pilz 문서의 LIN("if the motion plan fails due to violation of joint space limits").

## 2. 고친 것 가운데 뜻이 달라진 것

- 25번. 문서는 두 설정을 함께 쓰라고 하지만 Lyrical의 코드는 하나만 읽습니다. 적어도 아무 일이 없으니, 얇은 물체 앞에서 검사가 촘촘해졌다고 믿으면 위험합니다.
- 16번. 강의는 OMPL의 RRT*가 반경을 쓴다고 적었습니다. 코드의 기본값은 가까운 k개입니다. `setKNearest(false)`일 때만 반경입니다.
- 13번. "어떤 방법이든"은 격자 탐색까지 포함하는 말로 읽힙니다. 표본 기반 방법으로 좁혔습니다.

## 3. 뺀 것과 그 자리

구성 공간과 부풀리기, 띠와 고리(13장 16차시), 칸의 수(13장 18차시), PRM과 RRT와 RRT*의 방법(13장 18차시), 지름길과 스플라인(13장 19차시), 여유의 크기에 따른 길(13장 20차시), Humble과의 차이(수업의 판이 아님), cuRobo의 자세한 숫자.

## 4. 읽은 자료

| 자료 | 판 |
| --- | --- |
| ros/rosdistro | `lyrical/distribution.yaml` (2026-12-28에 받음): moveit 2.15.2-1, ompl 2.0.2-1 |
| moveit/moveit2 | 태그 2.15.2, 커밋 `093360f` |
| ompl/ompl | 태그 2.0.2, 커밋 `1ae6ac0` |
| moveit/moveit_resources | 가지 ros2, 커밋 `e1657c1`: `panda.urdf`, `panda.srdf`, 메시 22개 |
| moveit/moveit2_tutorials | 가지 main, 커밋 `28b2499`: OMPL Planner, Setup Assistant, Pilz, CHOMP, STOMP, Planning Scene Monitor, Kinematics |
| moveit/moveit_msgs | 가지 ros2: `MoveItErrorCodes.msg` |
| Karaman과 Frazzoli 2011 (arXiv 1105.1186) | pdftotext: 3절과 4.1절, 정리 14~17, 33, 38 |
| cuRobo (arXiv 2310.17274) | pdftotext: 머리말, 6절 |
| Kuffner와 LaValle 2000 | lavalle.pl의 PDF. 글꼴 때문에 pdftotext로 읽히지 않아 3쪽에서 6쪽까지를 그림으로 바꿔 읽음(3절에서 6절) |
| 수업 코드 | `robotics/en/13-path-planning/`의 `arm_cspace.py`, `sampling_planners.py`, `lab_scene.py`, `lab_planner.py` |

## 5. 다시 확인 (2026-12-29, 글을 쓰지 않은 쪽)

- 숫자는 모두 다른 코드로 다시 냈습니다. Panda의 관절 범위 34.54rad, 삼각형 134,924개와 2,364개, 끈 짝 34개, 받침과 아래팔의 9cm, 받침과 손목의 0.77%(자세 200,000개로는 0.87%)가 같았습니다.
- 원문에서 다시 본 것: moveit2 2.15.2의 `ompl_interface.cpp`, `model_based_planning_context.cpp`, `planning_context_manager.cpp`, `planning_pipeline.cpp`, 두 어댑터 묶음, `planning_scene.cpp`, `move_group_interface.cpp`, `default_collisions_widget.cpp`, ompl 2.0.2의 `RRTConnect.cpp`와 `RRTstar.h`, 문서 넷(OMPL, CHOMP, STOMP, Pilz), RRT-Connect 논문 5쪽, cuRobo 논문.
- 고친 것: 25번, 5.77rad가 같다는 말, 22개의 뜻(77개 가운데), 어느 단계에서 막혀도 역할을 바꾼다는 말, 그림 `pipeline`의 "처음부터 다시 검사". 더한 것: `FAILURE`의 줄, LIN의 속도 한계.
- 코드 `rrt_connect.py`가 돌려주는 길의 방향은 항상 시작에서 목표 쪽입니다.
- 2026-12-29: 0.2rad를 뻗은 뒤 두 끝점에서 길이를 다시 재면 올림한 구간 수가 10 또는 11로 갈렸습니다. 검사 간격을 0.02rad 미만으로 정하고 끝점 두 개를 포함합니다. 씨앗 0에서 10등분이 놓친 충돌을 11등분과 1,000등분으로 재현했습니다. 씨앗 0~19의 검사 수 합계는 RRT 97,681개, RRT-Connect 57,925개입니다. 두 방법의 경로를 모두 구간마다 1,000등분해 다시 검사했습니다. 이 검사는 연속 충돌 검사를 대신할 수 없습니다.
