# 모션 플래닝과 SLAM에 재귀·DFS/BFS·DP가 얼마나 필요한가

조사 보고서 · 2026-11-11 · 대상: SeSAC 로봇 SW 과정 수강 중, 모션 플래닝과 SLAM 진로를 목표로 하는 학습자

## 읽기 전에: 이 보고서의 검증 수준

조사 워크플로는 사용량 한도 때문에 검증 단계를 끝내지 못했습니다. 그래서 주장마다 확인 수준을 표시했습니다.

| 표시 | 뜻 | 건수 |
|---|---|---|
| **[패널]** | 검증 에이전트 3표 중 과반이 확인 | 2 |
| **[직접]** | 이 세션에서 원본 파일을 받아 해당 줄을 직접 대조 | 코드 13, 규칙 4, 논문 5, 국내 공고 3, 해외 공고 18건의 키워드 집계 |
| **[발췌]** | 읽기 에이전트 하나가 원문을 읽고 인용과 함께 뽑은 내용. 재확인은 하지 않음 | 나머지 |

수집한 자료는 27개 출처의 주장 134건이고, 여기에 지난 실행에서 받아 둔 표준 문서, 논문, 공고를 더했습니다.

## 1. 결론

1. **탐색은 필요합니다. 다만 실제 로봇 코드의 탐색은 반복문과 큐로 쓰여 있습니다.** Nav2의 플래너 세 종류, OMPL의 RRT, PCL의 군집화, slam_toolbox의 루프 폐합 후보 탐색이 모두 `while`과 큐 또는 우선순위 큐입니다.
2. **재귀가 없는 것은 아닙니다.** 깊이가 정해진 트리 작업에는 재귀가 남아 있습니다. Cartographer의 분기 한정 탐색, DBoW2의 어휘 트리 생성, URDF 파서, 행동 트리가 그렇습니다.
3. **DP는 끝에서부터 표를 채우는 반복문으로 나타납니다.** 가치 반복, LQR의 리카티 방정식, DDP, Apollo의 속도 계획이 그렇습니다. 메모이제이션 재귀로 쓰인 사례는 찾지 못했습니다.
4. **"recursive"라는 단어는 대부분 점화식을 뜻합니다.** 재귀 베이즈 필터와 Recursive Newton-Euler 알고리즘은 구현에 자기 호출이 없습니다.
5. **SLAM 백엔드의 본체는 희소 비선형 최소제곱입니다.** 필요한 배경은 선형대수, 확률, 최적화입니다.
6. **채용 공고에 재귀, DFS, BFS, DP를 명시한 곳은 없었습니다.** 대신 C++가 거의 공통 필수이고, 대부분 석사 이상이나 경력 3~5년을 요구합니다. 코딩 테스트 단계가 있는 공고와 알고리즘·자료구조 이해를 요구하는 공고는 있었습니다.
7. **학습 연구의 근거는 생각보다 얇습니다.** 손으로 추적하는 훈련, 유창한 설명의 착각, AI에 코드를 맡길 때의 학습 저하는 실험 근거가 있습니다. "반복문을 재귀보다 먼저"는 연구 근거가 없습니다.

## 2. 실제 로봇 코드는 탐색을 어떻게 구현하나

| 소프트웨어 | 하는 일 | 구현 | 확인 |
|---|---|---|---|
| Nav2 Smac Planner (2D A\*, Hybrid-A\*, State Lattice) | 전역 경로 | 세 종류가 A\* 반복문 하나를 공유. 열린 목록은 `std::priority_queue`, 경로 복원은 부모 포인터를 따라가는 `while` | [패널] [직접], 경로 복원은 [발췌] |
| Nav2 Theta\* | 임의 각도 경로 | `std::priority_queue<tree_node *>`와 `while (!queue_.empty())` | [직접] [발췌] |
| Nav2 NavFn | 전역 경로(오래된 코드) | 고정 크기 배열 3개를 버퍼로 쓰는 `for`와 `while`. 주석이 다익스트라를 "breadth-first", A\*를 "best-first"라고 부름 | [직접] |
| OMPL RRT | 표본 기반 계획 | `while (!ptc)` 안에서 최근접 이웃 `nn_->nearest`를 찾고 부모 포인터를 기록 | [직접] |
| PCL 유클리드 군집화 | 라이다 점군 묶기 | 점을 `seed_queue`에 넣으며 `processed` 표시, `while`로 반경 안 이웃을 모음 | [직접] |
| slam_toolbox (Karto) | 루프 폐합 후보 고르기 | `BreadthFirstTraversal` 클래스: `std::queue`와 `std::set` | [직접] |
| GTSAM | 베이즈 트리 해제 | 재귀 소멸이 큰 트리에서 스택 오버플로를 일으켜 `std::queue`로 도는 BFS로 교체했다고 소스 주석에 적혀 있음 | [직접] |

PCL의 군집화는 노트북의 섬 세기와 같은 구조입니다. 격자 칸이 라이다 점으로, 네 방향이 반경 안의 이웃으로 바뀌었을 뿐입니다.

Nav2 Smac Planner는 탐색을 반복 횟수와 시간으로 제한합니다. 기본 `max_iterations`는 1,000,000이고, 5,000번마다 취소와 시간 초과를 확인합니다. [발췌]

## 3. 재귀가 실제로 쓰이는 곳

| 코드 | 하는 일 | 재귀의 모양 | 확인 |
|---|---|---|---|
| Cartographer `BranchAndBound` | 루프 폐합 정합을 분기 한정으로 탐색 | 자기 호출. `candidate_depth == 0`에서 멈추고 `candidate_depth - 1`로 내려감 | [직접] |
| 같은 코드의 깊이 | | 설정값으로 고정. 2D 기본 7, 3D 기본 8. 논문은 같은 알고리즘을 명시적 스택으로 기술 | [발췌] |
| DBoW2 `HKmeansStep` | 시각 어휘 트리 생성 | 자기 호출. 깊이는 설정값 L. 질의와 순회는 반복문과 명시적 스택 | [직접], 기본값 L=5는 [발췌] |
| BehaviorTree.CPP | 행동 트리 실행 | 부모 마디의 tick이 자식의 `executeTick()`을 부름 | [직접] |
| Pinocchio URDF 파서 `parseTree` | 링크 트리 읽기 | 자식 링크마다 자기 호출 | [발췌] |
| Nav2 Smac 스무더 `do_refinement` | 경로 다듬기 반복 | 횟수 제한이 있는 자기 호출 | [발췌] |
| GTSAM `optimizeInPlace`, `removePath` | 트리 순회 | 자기 호출. 기본 갱신 경로는 명시적 스택 | [발췌] |

공통점은 **깊이가 미리 정해진 트리**라는 것입니다. 과정 교재의 행동 트리 실습(`rb-lab29-bt`)이 같은 종류입니다. 깊이가 입력 크기만큼 자라는 재귀는 실제 코드에서 큐나 스택으로 바뀌어 있습니다.

## 4. DP의 실제 모습과 "recursive"라는 단어

**DP는 표를 거꾸로 채우는 반복문입니다.**

- LaValle, *Planning Algorithms* 2.3.1.1: 마지막 단계에서 시작해 K번 훑으며 G\*ₖ를 G\*ₖ₊₁에서 계산합니다. 이 페이지에 "recursion"이라는 단어는 없고 "recurrence"만 있습니다. [발췌]
- Tedrake, *Underactuated Robotics*: 유한 구간 LQR은 리카티 차분 방정식을 종단 조건에서 거꾸로 풉니다. DP 장은 "solving recursively"라고 쓰지만 제시하는 알고리즘은 벡터를 되풀이해 갱신하는 가치 반복입니다. [발췌]
- Crocoddyl DDP: `for (int t = T - 1; t >= 0; --t)` 안에서 Cholesky 분해를 합니다. [직접]
- Apollo 속도 계획: 시간-거리 격자 `cost_table_`을 열 단위로 채우는 중첩 `for`이고, 뒤로 가는 포인터를 `while`로 따라가 결과를 복원합니다. [직접]
- Nav2 Smac 장애물 휴리스틱: 주석은 "dynamic programming"이라고 부르지만 구현은 힙으로 도는 `while`과 캐시 표입니다. [발췌]

**"recursive"는 대부분 점화식입니다.**

- Pinocchio의 Recursive Newton-Euler 알고리즘은 관절 번호 순으로 가는 `for` 하나와 거꾸로 오는 `for` 하나입니다. [직접]
- Burgard의 "Recursive Bayes Filtering" 강의 자료에서 recursive는 Bel(xₜ)를 Bel(xₜ₋₁)에서 계산한다는 뜻입니다. 칼만 필터와 파티클 필터 의사코드에 자기 호출이 없습니다. [발췌]

## 5. SLAM 백엔드는 무엇으로 이루어져 있나

- Grisetti 외(2010) 튜토리얼은 필요한 배경으로 **선형대수, 다변수 최소화, 확률론** 세 가지만 듭니다. 백엔드 의사코드는 간선을 도는 `for`와 희소 선형 풀이입니다. [발췌]
- Dellaert & Kaess(2017)는 SLAM의 MAP 추론이 비선형 최소제곱과 같다고 보이고, 전체를 희소 QR 또는 Cholesky 분해로 정리합니다. 그래프 알고리즘은 소거 순서를 정하는 데 쓰입니다. [발췌]
- iSAM2 논문의 실행 시간 분해는 소거 46%, 재선형화 21%, 풀이 20%, 재정렬 8%입니다. [발췌]
- Cartographer는 스캔 정합과 루프 폐합 최적화를 모두 Ceres의 비선형 최소제곱으로 풉니다. [발췌]
- 3차원 회전 때문에 다양체와 리 군 위의 최적화가 필요합니다. [발췌]

탐색이 나오는 곳은 프런트엔드입니다. 루프 폐합 후보 찾기(Cartographer의 분기 한정, slam_toolbox의 BFS)와 데이터 연관이 여기에 속합니다.

## 6. 재귀를 막는 코딩 규칙과 그 범위

네 문서 모두 원문에서 확인했습니다. [직접]

| 문서 | 규칙 |
|---|---|
| NASA/JPL "Power of Ten" 규칙 1 | "do not use goto statements, setjmp or longjmp constructs, or direct or indirect recursion" |
| JPL C 코딩 표준 규칙 4 | "There shall be no direct or indirect use of recursive function calls" |
| JSF AV C++ | "Functions shall not call themselves, either directly or indirectly". 예외 조항 있음 |
| AUTOSAR C++14 A7-5-2 | 같은 문장. 재귀는 "loops, iterative algorithms or worklists"로 바꿀 수 있다고 설명 |

이유는 스택 사용량의 상한을 정적으로 구하기 위해서입니다. MISRA C:2012 규칙 17.2는 원문이 유료라 확인하지 못했습니다. JPL 문서는 MISRA-C:2004 규칙 16.2를 근거로 인용합니다.

이 규칙들은 비행체와 차량 같은 안전 필수 코드를 위한 것입니다. Cartographer, GTSAM, DBoW2는 깊이가 제한된 재귀를 씁니다. "로봇 코드에서는 재귀를 못 쓴다"는 말은 과장입니다.

## 7. 채용 공고가 요구하는 것

| 회사 · 직무 | 필수 | 우대 | 전형 | 대상 |
|---|---|---|---|---|
| 뉴빌리티 · Visual SLAM | C++, Python, ROS/ROS2. Feature SLAM, Bundle Adjustment, 카메라 기하, 센서 융합 | GTSAM·Ceres 팩터 그래프, 루프 폐합 | 서류, 컬처핏, 직무, 임원 면접. 과제가 추가될 수 있음 | 석사 이상 또는 상응 경험 |
| 뷰런테크놀로지 · SLAM Engineer | C/C++, 3D 기하와 최적화 이론, SLAM·경로 계획 개발 경험 | ROS/ROS2 | 서류, **코딩테스트**, 1차, 2차 면접 | 경력 1~10년 |
| 카카오모빌리티 · SLAM Engineer | 유관 경력 5년 이상 | C/C++/Python, 석·박사 | 서류, **Coding Test**, 1차, 2차 인터뷰 | 경력 5년 이상 |
| 우아한형제들 · Motion Planner | 5년 이상, C/C++ | 표본·최적화·격자 탐색 기반 알고리즘 중 하나, 수치해석 | 공고에 없음 | 경력 5년 이상 |
| 베어로보틱스 · Navigation | C++/Python 3년 또는 상응 실력, **알고리즘·자료구조·운영체제의 깊은 이해**, ROS 프로젝트 경험 | 키워드: A\*, D\*, RRT, RRT\*, 궤적 최적화, 칼만·파티클 필터 | 서류, 스크리닝, 동료 면접 3시간, 임원 면접 | 석·박사 또는 졸업 예정 |
| 베어로보틱스 · Intern | 위와 같은 세 항목 | | | 관련 학위 보유 또는 졸업 예정 |
| 베어로보틱스 · SLAM | Linux/C++/Python | | | 석·박사와 연구 경력, 또는 5년 이상 |
| Torc Robotics · Senior Motion Planning (미국) | Modern C++, 선형대수, 수치 최적화, 기하 | MPC, QP, 비선형 최적화, C++와 Python 모두 | 공고에 없음 | 6년 이상 |

위 네 줄(뉴빌리티, 뷰런, 카카오모빌리티, 우아한형제들)과 Torc는 [발췌], 베어로보틱스 세 줄은 [직접]입니다.

해외 공고 18건(Figure, Waymo, Nuro, Zoox, Shield AI, Wayve. 대부분 시니어)을 단순 키워드로 세면 C++ 16건, Python 8건, 석·박사 언급 13건, 최적화 7건입니다. 재귀·DFS·BFS·DP는 0건, 코딩 테스트 언급도 0건입니다. [직접]

**읽는 법**

- 맞는 부분: 그래프 탐색 지식은 실제 요구 사항입니다. 알고리즘·자료구조 기본기와 코딩 테스트도 실재합니다.
- 틀린 부분: 재귀, DFS, DP를 이름으로 요구한 공고는 없습니다.
- 빠져 있던 부분: C++, 수학과 최적화, 그리고 학위·경력 장벽입니다. SLAM과 모션 플래닝 이름이 붙은 자리는 이 표본에서 거의 모두 석사 이상이거나 경력직입니다.

**한계**: 국내 8건, 해외 19건의 작은 표본이고 마감된 공고와 집계 사이트 사본이 섞여 있습니다. 신입 전용 공고는 찾지 못했습니다. 네이버랩스, 현대차 로보틱스랩, 두산로보틱스, 트위니 공고는 확인하지 못했습니다.

## 8. 학습 연구: 근거가 있는 것과 통념

| 권고 | 근거 | 수준 |
|---|---|---|
| 한 줄씩 손으로 추적하고 호출마다 표를 새로 그린다 | Xie, Nelson & Ko(2018): 초보 24명 무작위 실험. 5~10분 지도로 추적 점수 36점 중 30.00 대 24.55 (d=0.72, 단측 p=0.049). 재귀 문제는 없었음 [발췌] | 소규모 실험 1건 |
| 추적이 작성보다 먼저다 | Lopez 외(2008): 추적·설명 점수와 작성 점수가 상관 [직접]. Fowler 외(2022): 600명 이상으로 재현하니 원래 위계가 그대로 나오지 않았고, 가르치는 순서는 알 수 없다고 저자가 밝힘 [발췌] | 상관만 확인 |
| 재귀는 호출 스택으로 설명한다 | McCauley 외(2015) 리뷰. 재귀 교육 글 수백 편 중 연구 결과를 보고한 것은 50편 미만 [발췌] | 리뷰, 초록만 확인 |
| 돌아오는 흐름을 일찍 다룬다 | Sanders, Galpin & Götschi(2006): 교수법을 바꾼 뒤 올바른 모델을 가진 학생이 늘었음. 한 대학, 대조군 없음 [발췌] | 약함 |
| 유창한 설명은 배운 느낌만 높인다 | Carpenter 외(2013): 강의가 유창하면 학습했다는 느낌은 커지고 실제 학습은 그대로 [직접] | 실험. 동료 설명에 적용하는 것은 추정 |
| AI에 코드 작성을 맡기면 덜 배운다 | Shen & Tamkin(2026): 무작위 실험에서 평가 점수 17% 하락(d=0.738, p=0.010), 완료 시간은 유의하게 줄지 않음. 설명과 개념 질문만 한 사용 방식은 학습이 유지됨 [직접]. 학부생 59명 실험(arXiv:2609.21194)도 수행은 오르고 기억은 떨어짐 [직접] | 실험 2건. 대상은 개발자와 학부생 |
| 빈 셀에서 다시 써 본다(인출 연습) | van Gog & Sweller(2015): 자료가 복잡할수록 시험 효과가 줄거나 사라짐 [직접] | 프로그래밍에는 불확실 |
| 반복문을 재귀보다 먼저 배운다 | McCauley 리뷰에 비교 연구가 있다고만 나옴. 초록은 어느 쪽이 낫다고 하지 않음 [발췌] | **연구 근거 없음** |
| 함수마다 입력 세 개를 넣어 본다 | 연구가 아니라 본인 노트북의 결과. 실패 네 건이 모두 이 방법으로 잡힘 | 본인 자료 |

## 9. 계획에 반영할 것

앞서 드린 순서(BFS, 우선순위 큐, 종료 조건, DP)는 그대로 둡니다. 근거는 학습 연구가 아니라 과정 교재와 실제 코드가 같은 모양이라는 점입니다. 조사 결과로 다섯 가지를 더합니다.

1. **재귀는 깊이가 정해진 트리에서 연습합니다.** 행동 트리 `tick`과 JSON 탐색이 실제 코드의 재귀와 같은 종류입니다.
2. **재귀를 큐나 스택으로 바꾸는 연습을 한 번 합니다.** 섬 세기를 `deque`로 다시 쓰는 것이 GTSAM이 실제로 한 일과 같습니다.
3. **DP는 표를 거꾸로 채우는 것으로 익힙니다.** 타겟 넘버의 층별 표, 격자의 거리장, 그다음이 LQR입니다.
4. **코딩 테스트를 버리지 않습니다.** 다만 지금은 Kit의 Lv.3~4 DP가 아니라 스택/큐, 완전탐색, BFS Lv.2입니다.
5. **C++를 계획에 넣습니다.** 공고의 공통 필수이고, Nav2 코드는 `std::queue`, `std::priority_queue`, `std::vector`로 되어 있습니다. C를 먼저 공부하려는 계획과 이어집니다. 파이썬으로 쓴 BFS와 A\*를 C++로 한 번 옮겨 보는 것이 좋은 첫 과제입니다.

알고리즘 연습 시간에는 AI에게 코드를 받지 말고 설명과 개념 질문에만 쓰는 것을 권합니다. 과정이 에이전틱 코딩 기반이라 더 의식할 필요가 있습니다.

진로는 표본이 작아 추정이지만, SLAM과 모션 플래닝 직무는 대부분 석사나 경력을 요구합니다. 수료 직후에는 ROS 2 기반 로봇 소프트웨어나 내비게이션 통합 쪽이 현실적인 출발점으로 보입니다.

## 10. 확인하지 못한 것

- 3표 검증 패널은 2건만 끝났습니다.
- 유료이거나 접근이 막힌 원문: MISRA C:2012, McCauley 외(2015) 본문, Fowler 외(2022) 본문, Sanders 외(2006) 본문.
- 내부 구현을 보지 못한 것: k-d 트리(nanoflann, FLANN), OctoMap, FCL, MoveIt, 프런티어 탐색.
- 원문을 확인하지 못해 근거로 쓰지 않은 것: Bastani 외, Prather 외(2024), Kahney(1983), PRIMM, Parsons 문제, 예제 학습, ICAP, productive failure.

## 11. 출처

**코드**
- Nav2 Smac Planner: https://github.com/ros-navigation/navigation2/blob/main/nav2_smac_planner/include/nav2_smac_planner/a_star.hpp , http://api.nav2.org/nav2-humble/html/a__star_8cpp_source.html
- Nav2 Theta\*: https://github.com/ros-navigation/navigation2/blob/main/nav2_theta_star_planner/include/nav2_theta_star_planner/theta_star.hpp
- Nav2 NavFn: https://github.com/ros-navigation/navigation2/blob/main/nav2_navfn_planner/src/navfn.cpp
- PCL: https://github.com/PointCloudLibrary/pcl/blob/master/segmentation/include/pcl/segmentation/impl/extract_clusters.hpp
- slam_toolbox: https://github.com/SteveMacenski/slam_toolbox/blob/ros2/lib/karto_sdk/src/Mapper.cpp
- Cartographer: https://github.com/cartographer-project/cartographer/blob/master/cartographer/mapping/internal/2d/scan_matching/fast_correlative_scan_matcher_2d.cc
- GTSAM: https://github.com/borglab/gtsam/blob/develop/gtsam/inference/BayesTree-inst.h
- DBoW2: https://github.com/dorian3d/DBoW2/blob/master/include/DBoW2/TemplatedVocabulary.h
- Pinocchio: https://github.com/stack-of-tasks/pinocchio/blob/devel/include/pinocchio/src/algorithm/rnea.hxx
- Crocoddyl: https://github.com/loco-3d/crocoddyl/blob/master/src/core/solvers/ddp.cpp
- Apollo: https://github.com/ApolloAuto/apollo/blob/master/modules/planning/tasks/path_time_heuristic/gridded_path_time_graph.cc
- OMPL RRT, BehaviorTree.CPP: 11월 6일에 받아 둔 사본으로 확인

**교재와 논문**
- LaValle, *Planning Algorithms*: https://lavalle.pl/planning/node54.html
- Tedrake, *Underactuated Robotics*: https://underactuated.mit.edu/lqr.html
- Grisetti 외(2010), A Tutorial on Graph-Based SLAM: http://www2.informatik.uni-freiburg.de/~stachnis/pdf/grisetti10titsmag.pdf
- Dellaert & Kaess(2017), Factor Graphs for Robot Perception: https://dellaert.github.io/21S-8803MM/Readings/Dellaert17fnt.pdf
- Kaess 외(2012), iSAM2: https://www.cs.cmu.edu/~kaess/pub/Kaess12ijrr.pdf
- Hess 외(2016), Real-Time Loop Closure in 2D LIDAR SLAM: https://research.google.com/pubs/archive/45466.pdf
- Fan 외(2018), Baidu Apollo EM Motion Planner: https://arxiv.org/abs/1807.08048
- Burgard, Recursive Bayes Filtering: https://gki.informatik.uni-freiburg.de/teaching/ws0607/advanced/recordings/BayesFiltering.pdf

**코딩 규칙**
- Holzmann(2006), The Power of Ten: Rules for Developing Safety-Critical Code
- JPL Institutional Coding Standard for the C Programming Language
- Joint Strike Fighter Air Vehicle C++ Coding Standards
- AUTOSAR, Guidelines for the use of the C++14 language in critical and safety-related systems

**채용 공고**
- 뉴빌리티: https://career.rememberapp.co.kr/job/posting/296634
- 뷰런테크놀로지: https://freehire.me/jobs/slam-enjinieo-mobilriti-byureontekeunolroji-g4yvpgb7
- 카카오모빌리티: https://kakaomobility.career.greetinghr.com/ko/o/205618
- 우아한형제들: zighang.com의 공고 사본
- 베어로보틱스: https://bear-robotics.breezy.hr/p/2c79628ae97a-robotics-software-engineer-navigation , https://bear-robotics.breezy.hr/p/3ad392d6c3f0-robotics-software-engineer-intern
- Torc Robotics: https://jobs.annarborusa.org/companies/torc-robotics-2/jobs/90796295-senior-motion-planning-engineer-trajectory-optimization

**학습 연구**
- McCauley 외(2015), Teaching and learning recursive programming: https://eric.ed.gov/?id=EJ1061158
- Xie, Nelson & Ko(2018), An Explicit Strategy to Scaffold Novice Program Tracing: https://www.benjixie.com/publication/sigcse-2018/sigcse-2018.pdf
- Fowler 외(2022), Reevaluating the relationship between explaining, tracing, and writing skills in CS1: https://experts.illinois.edu/en/publications/reevaluating-the-relationship-between-explaining-tracing-and-writ
- Sanders, Galpin & Götschi(2006), Mental models of recursion revisited: https://dl.acm.org/doi/10.1145/1140123.1140162
- Lopez 외(2008), Relationships between reading, tracing and writing skills in introductory programming
- Carpenter 외(2013), Appearances can be deceiving: https://doi.org/10.3758/s13423-013-0442-z
- van Gog & Sweller(2015), Not New, but Nearly Forgotten: https://doi.org/10.1007/s10648-015-9310-x
- Shen & Tamkin(2026), How AI Impacts Skill Formation: https://arxiv.org/abs/2601.20245
- Your Programming Students' Cognition with ChatGPT: https://arxiv.org/abs/2609.21194
