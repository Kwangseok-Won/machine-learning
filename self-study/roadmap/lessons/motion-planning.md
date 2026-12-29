---
id: motion-planning
title: 팔의 경로 계획: 마주 키우는 나무와 MoveIt 2
title_en: Motion planning
source: lessons/motion-planning at 5dc3c08
minutes: 50
words: Panda, link1, link2, link3, link4, link5, link6, link7, link0, base, upper, fore, wrist, hand, scene, request, response, adapter, Never, Always, Adjacent, Default, connect, planning
terms: step=; padding=
summary: 18차시의 RRT에서 한 걸음 더 나아가, 팔 계획 도구 MoveIt 2가 실제로 쓰는 방법을 봅니다. 나무 둘을 마주 키우는 RRT-Connect, 실패가 뜻하는 것, 충돌 검사가 빠른 까닭, 검사하지 않을 링크의 짝을 고르는 법, 요청 하나가 궤적이 되기까지의 순서, 무작위로 뽑지 않는 계획기들을 차례로 다룹니다.
---

> **출처** 이 절은 Robotics Roadmap의 강의 [Motion Planning](https://woolimi.github.io/robotics-roadmap/#/p/motion-planning)(글쓴이 Woolim Park, [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/deed.ko))을 고쳐 쓴 글입니다. 글과 용어와 그림을 바꿨고, 고친 글과 그림도 같은 라이선스를 따릅니다.

20차시의 팔은 RRT로 길을 찾고, 지름길로 다듬고, 시간을 매겨 움직였습니다. 실제 로봇 팔에서는 이 일을 **MoveIt 2**가 맡습니다. ROS 2에서 팔의 움직임을 계획하는 소프트웨어 묶음입니다. 교안은 부품끼리 짝을 지은 표로 소개했습니다([교안 141쪽](deck:path2#141)). 여기서는 그 표의 칸을 하나씩 열어 봅니다.

MoveIt 2의 설명은 수업이 쓰는 ROS 2 Lyrical을 기준으로 합니다. 2026년 12월 현재 Lyrical에 들어 있는 판은 MoveIt 2.15.2와 OMPL 2.0.2입니다. 두 판의 코드와 공식 문서를 읽고 썼고, MoveIt 2를 직접 돌려 보지는 않았습니다. 파이썬 코드 셋은 직접 돌렸습니다.

### 나무 둘을 마주 키우기 {#motion-planning-connect}

18차시의 RRT는 나무(tree) 하나를 시작 자세에서 키웁니다. 뽑은 자세에서 가장 가까운 점을 골라 한 걸음 뻗습니다. 둘레가 빈 점일수록 뽑은 자세가 그 점의 가까이에 떨어질 때가 많습니다. 그래서 나무는 아직 가 보지 않은 곳으로 먼저 뻗습니다.

**RRT-Connect**는 나무를 하나 더 심습니다. 하나는 시작에서, 하나는 목표에서 자랍니다. 한 바퀴에 두 가지를 합니다.

1. 한 나무를 뽑은 자세 쪽으로 한 걸음 뻗습니다. RRT와 같습니다. 부딪히면 이번 바퀴는 여기서 끝납니다.
2. 새 점이 생겼으면, 다른 나무가 그 새 점을 향해 걷습니다. 닿거나 부딪힐 때까지 쉬지 않고 걷습니다. 이 단계가 connect입니다.

닿으면 두 나무가 이어지고 길이 나옵니다. 어느 단계에서 막혔든, 두 나무의 역할을 바꾸고 다음 바퀴로 갑니다. 목표 자세를 열 번에 한 번 뽑아 주던 수업의 장치(`goal_bias`)는 필요하지 않습니다. 목표 쪽에서도 나무가 자라기 때문입니다.

![왼쪽은 RRT-Connect가 한 바퀴에 하는 일입니다. 위에서는 시작의 나무가 뽑은 자세 쪽으로 한 걸음 뻗어 새 점을 만들고, 아래에서는 목표의 나무가 그 새 점까지 여러 걸음을 이어 걸어 만납니다. 오른쪽은 수업의 두 마디 팔을 씨앗 0으로 푼 결과입니다. 회색은 부딪히는 자세입니다. 가에서 자란 나무와 나에서 자란 나무가 가운데 회색 자리의 위쪽에서 만나고, 이은 길은 4.53rad입니다.](figures/motion-planning/rrt-connect.svg "가에서 나까지, 나무 둘이 가운데 장애물의 위쪽에서 만납니다.")

[18차시](page:ch13#s18-5)와 같은 팔, 같은 장애물, 같은 자세 가와 나로 두 방법을 견주어 보았습니다. 무작위 수는 씨앗(seed)으로 고정합니다. 걸음도 수업과 같은 0.2rad입니다.

@code code/motion-planning/rrt_connect.py | 나무 하나와 나무 둘을 씨앗 20개로 견주기

@output code/motion-planning/rrt_connect.txt | 찍힌 글. 씨앗 20개의 평균

첫 줄은 [18차시의 씨앗 20개](page:ch13#s18-6)와 같은 숫자입니다. 나무를 둘로 늘리자 뽑은 자세가 430개에서 167개로 줄었습니다. 부딪히는지 물은 자세는 4652개에서 2737개로 줄었습니다. 물은 자세가 뽑은 자세보다 훨씬 많은 것은, 가지 하나를 0.02rad마다 잘라 모두 묻기 때문입니다.

길의 길이는 두 방법 모두 평균 5.77rad입니다. 똑같은 숫자가 나온 것은 우연입니다. 다른 씨앗 200개로 돌리면 5.94rad와 5.39rad로 조금 갈립니다. 어느 쪽이든 같은 장면에서 PRM이 찾은 3.68rad보다 훨씬 깁니다. RRT-Connect가 줄이는 것은 찾는 시간이고, 길은 여전히 구불구불합니다. 그래서 찾은 뒤에 [지름길](page:ch13#s19-2)로 다듬습니다. 숫자는 이 장면의 것입니다. 이 방법을 만든 Kuffner와 LaValle의 논문은 쉬지 않고 걷는 단계가 트인 곳에서 흔히 3~4배 빨랐고, 장애물이 빽빽한 곳에서는 조금 느려졌다고 적습니다.

> **수업에서** 교안은 RRTConnect를 "시작과 목표에서 나무 두 개를 키워 서로 이으려는 RRT"라고 풀이하고, MoveIt 2의 기본이라고 적습니다([교안 74쪽](deck:path2#74)). 수업 코드에는 이 방법이 없습니다. 위의 `rrt_connect` 함수는 이 글을 위해 썼습니다.

### 얼마나 뽑아야 찾을까 {#motion-planning-complete}

격자를 빠짐없이 뒤지는 A*는 길이 없으면 없다고 답합니다. 자세를 무작위로 뽑는 방법은 그렇게 답하지 못합니다. 대신 다른 약속을 합니다. 길이 있으면, 많이 뽑을수록 찾을 확률이 1에 가까워집니다. 이 성질을 **확률적 완전성**(probabilistic completeness)이라고 합니다. RRT와 RRT-Connect가 이 성질을 가집니다.

약속에는 조건이 있습니다. 길의 둘레에 장애물과 떨어진 틈이 조금이라도 있어야 합니다. 얼마나 뽑아야 하는지도 이 틈에 달려 있습니다. 좁을수록 많이 뽑아야 합니다. 이렇게 좁은 통로(narrow passage)에는 뽑은 자세가 잘 떨어지지 않습니다.

가로세로 10m인 방에서 점 로봇으로 재 보았습니다. 가운데에 두께 1m인 벽이 있고, 지나갈 곳은 벽에 난 틈 하나뿐입니다. 틈을 좁히며 RRT-Connect를 씨앗 20개로 돌립니다. 2,000개를 뽑으면 포기합니다.

@code code/motion-planning/narrow_gap.py | 틈의 너비와 필요한 표본의 수

@output code/motion-planning/narrow_gap.txt | 찍힌 글. 틈 0은 막힌 벽입니다

틈이 2m일 때는 스무 번 모두 찾았고, 열 번은 표본(sample) 58개 안에 끝났습니다. 0.1m로 좁히자 열세 번만 찾았고, 열 번째로 빠른 것이 670개를 썼습니다. 틈이 없으면 2,000개를 다 쓰고 포기합니다.

마지막 두 줄을 나란히 놓고 봅시다. 틈 0.1m에서 실패한 일곱 번과 벽이 막혀 실패한 스무 번은 계획기(planner)에게 똑같아 보입니다. 둘 다 "정한 만큼 뽑았는데 못 찾음"입니다. 그래서 계획이 실패했다는 말은 길이 없다는 증명이 되지 못합니다. 같은 요청을 한 번 더 보내면 될 때가 있는 것도 이 때문입니다.

> **오해** 계획이 실패하면 시간을 더 주면 됩니다.
> **사실** 길이 있는데 틈이 좁은 경우에만 맞습니다. 시작 자세가 이미 부딪혀 있거나, 목표 자세가 물체에 닿거나, 여유를 너무 크게 잡아 틈이 막혔으면 시간을 아무리 주어도 길은 없습니다. [20차시의 여유 60mm](page:ch13#s20-7)가 그 예입니다. 실패하면 시작 자세와 목표 자세가 비어 있는지부터 봅니다.

<details><summary>심화: RRT*는 왜 둘레를 줄여 가나</summary>

확률적 완전성은 찾는다는 약속이고, 짧다는 약속은 따로 있어야 합니다. 2011년에 Karaman과 Frazzoli는 RRT가 아무리 오래 돌아도 가장 짧은 길에 다가가지 못한다는 것을 보였습니다. 같은 논문에서 가장 짧은 길로 다가가는 [RRT*](page:ch13#s18-5)를 내놓았습니다.

수업 코드의 RRT*는 새 점의 둘레 0.5rad를 끝까지 그대로 봅니다. 그러면 나무가 빽빽해질수록 둘레 안의 점이 끝없이 늘고, 한 바퀴가 점점 느려집니다. 논문은 점이 \(n\)개일 때 둘레의 반지름을 \(\gamma(\log n / n)^{1/d}\)로 줄입니다. \(d\)는 관절의 수이고 \(\log\)는 자연로그입니다. 관절이 둘이면 점이 1,000개에서 4,000개로 늘 때 반지름은 0.55배가 됩니다. \(\gamma\)가 논문이 정한 값보다 크면, 이렇게 줄여도 가장 짧은 길로 다가간다는 약속은 남습니다.

OMPL의 RRT*는 기본으로 반지름을 쓰지 않습니다. 같은 생각을 개수로 바꿔 가까운 점 \(k\)개를 봅니다. 이때는 \(k\)를 \(\log n\)에 비례해 천천히 늘립니다.

</details>

**확인 문제.** 어떤 팔의 계획이 5초 만에 시간 초과로 끝났습니다. 시작 자세와 목표 자세는 비어 있습니다. 이 결과만으로 "이 장면에는 길이 없다"고 말할 수 있을까요?

<details><summary>답 보기</summary>

말할 수 없습니다. 틈이 좁아 5초 안에 자세가 그 틈에 떨어지지 않았을 수 있습니다. 시간을 늘리거나 몇 번 다시 보내 보고, 그래도 안 되면 여유를 줄이거나 물체의 자리를 의심합니다.

</details>

### 부딪히는지 빨리 묻기 {#motion-planning-collision}

앞의 두 마디 팔도 길 하나를 찾는 데 2,700번 넘게 물었습니다. MoveIt의 문서는 충돌 검사(collision checking)가 계획에 드는 계산의 90% 가까이를 쓸 때가 많다고 적습니다. 그래서 한 번 묻는 값을 줄이는 것이 중요합니다.

먼저 모양을 단순하게 합니다. URDF에는 화면에 그릴 `visual` 모양과 부딪힘을 볼 `collision` 모양을 [따로 적습니다](page:ch6#s25). MoveIt의 예제 팔 Panda에서 `visual` 메시(mesh)는 삼각형 134,924개이고, `collision` 메시는 2,364개입니다. 57분의 1입니다. 상자, 원기둥, 구처럼 숫자 몇 개로 정해지는 모양을 쓰면 더 가볍습니다. 20차시의 팔이 캡슐과 원기둥으로 되어 있던 것도 같은 까닭입니다.

삼각형이 2천 개라도 링크(link) 둘의 삼각형을 모두 견주면 짝이 많습니다. MoveIt 2가 쓰는 충돌 검사 라이브러리 **FCL**은 삼각형을 묶어 감싸는 상자를 만들고, 상자를 다시 더 큰 상자로 묶습니다. 큰 상자끼리 떨어져 있으면 그 안의 삼각형은 보지 않습니다. 겹치면 한 단계 작은 상자로 내려가 겹친 짝만 다시 봅니다.

![충돌 검사가 삼각형을 건너뛰는 방법입니다. 왼쪽은 멀리 떨어진 두 링크입니다. 감싼 상자끼리 한 번 견주면 끝납니다. 오른쪽은 가까운 두 링크입니다. 큰 상자가 겹쳐서 반으로 나눈 상자끼리 다시 견주고, 겹친 짝 하나만 더 안으로 들어갑니다.](figures/motion-planning/boxes.svg "멀리 있는 물체는 한 번에, 가까운 물체는 겹친 곳만 자세히 봅니다.")

[20차시의 여유](page:ch13#s20-6)는 MoveIt 2에서 패딩이라고 부릅니다. 링크나 물체의 모양을 사방으로 조금 키우는 값입니다. 기본값은 0입니다(`default_robot_padding`, `default_object_padding`). 실제 팔은 계획보다 늦게 따라오고 물체의 자리도 조금씩 틀리므로, 값을 직접 정해야 합니다.

#### 자세 사이는 몇 도마다 볼까 {#motion-planning-interval}

수업 코드는 두 자세 사이를 0.02rad마다 잘라 검사했습니다. MoveIt 2도 자릅니다. 다만 간격을 각도로 적지 않고, 공간 전체의 크기에 대한 비율로 적습니다. 이름은 `longest_valid_segment_fraction`이고, 적지 않으면 0.01입니다. 공간의 크기는 관절마다 움직일 수 있는 범위를 모두 더한 값입니다.

Panda의 관절 일곱 개의 범위를 더하면 34.5rad입니다. 그 1%는 0.345rad, 곧 약 20°입니다. 두 자세 사이의 거리도 관절마다 움직인 각도를 더해서 잽니다. 관절 하나만 움직이는 구간이라면 20°마다 한 번 보는 셈입니다. 그 관절에서 0.8m 떨어진 손끝(end effector)은 검사와 검사 사이에 \(0.8 \times 0.345 = 0.28\)m를 움직입니다.

28cm 사이에 얇은 선반이 있으면 놓칠 수 있습니다. 얇은 물체가 있는 장면에서는 비율을 줄입니다. 설정 파일 `ompl_planning.yaml`에서 관절 묶음의 이름 아래에 적습니다. 너무 줄이면 계획이 느려집니다. MoveIt의 문서에는 간격을 각도로 정하는 `maximum_waypoint_distance`도 나옵니다. ROS 1의 설정이고, 2.15.2의 코드에는 이 이름을 읽는 곳이 없습니다.

**확인 문제.** 관절이 셋인 20차시의 팔은 범위가 340°, 300°, 300°입니다. 비율 0.01을 그대로 쓰면 몇 도마다 한 번 볼까요?

<details><summary>답 보기</summary>

범위의 합은 940°이고 1%는 9.4°입니다. 라디안(radian)으로는 약 0.16rad입니다. 수업 코드의 0.03rad보다 관절 하나만 움직일 때 다섯 배 넘게 성깁니다.

</details>

### 자기 몸과 부딪히는 짝 {#motion-planning-acm}

팔은 자기 몸과도 부딪힙니다. 20차시의 검사기도 위팔과 손목 마디의 짝을 [열째로 넣었습니다](page:ch13#s20-3). 링크가 \(n\)개면 짝은 \(n(n-1) \div 2\)개입니다. Panda는 `collision` 모양이 있는 링크가 11개라 짝이 55개입니다.

모두 물을 필요는 없습니다. 관절로 이어진 이웃은 늘 닿아 있습니다. 어떤 짝은 관절을 어떻게 꺾어도 닿지 않습니다. 묻지 않을 짝을 적은 표를 **allowed collision matrix**(ACM)라고 합니다. 닿아도 된다고 허락한 표라는 뜻입니다. 표의 처음 값은 URDF의 짝이 되는 SRDF 파일에 `disable_collisions` 줄로 적습니다. SRDF는 관절의 묶음이나 이름 붙인 자세처럼 URDF에 없는 것을 적는 파일입니다.

![Panda의 링크 11개로 만든 짝 55개의 표입니다. 관절로 이어진 Adjacent 10짝, 무작위 자세에서 한 번도 닿지 않은 Never 23짝, 기본 자세에서 닿아 있는 Default 1짝에 글자가 적혀 있고, 색만 칠한 21짝이 검사할 짝입니다. 검사할 짝은 주로 손목과 손 쪽 링크가 몸 쪽 링크와 만나는 곳에 있습니다.](figures/motion-planning/pairs.svg "55짝 가운데 21짝만 묻습니다.")

이 표는 사람이 손으로 적지 않습니다. 설정 도구인 MoveIt Setup Assistant가 무작위 자세를 만들어 짝마다 닿은 비율을 셉니다. 한 번도 안 닿으면 Never, 95% 넘게 닿으면 Always로 보고 빼자고 제안합니다. 20차시의 팔로 같은 셈을 해 보았습니다. 받침까지 넣으면 링크가 넷이고 짝은 여섯입니다.

@code code/motion-planning/allowed_collisions.py | 무작위 자세로 검사할 짝 고르기

@output code/motion-planning/allowed_collisions.txt | 찍힌 글. 자세를 10개, 100개, 10,000개로 늘립니다

자세를 10개만 보면 손목과 받침, 손목과 위팔이 모두 Never가 됩니다. 100개를 보면 둘 다 닿는 자세가 나옵니다. 표본이 적으면 드물게 닿는 짝까지 검사에서 빠집니다. Setup Assistant의 기본은 10,000개이고, 문서는 가장 큰 값으로 올리기를 권합니다. 가장 큰 값은 100,000개입니다.

받침과 아래팔은 정말로 닿을 수 없습니다. 팔꿈치를 한계인 150°까지 접어도 아래팔은 받침의 겉면에서 9cm 떨어져 있습니다. Never라는 표시는 이런 짝과 드물게 닿는 짝을 가려 주지 못합니다. 집게(gripper)를 바꾸거나 링크를 더하면 표도 다시 만들어야 합니다.

> **수업에서** 20차시의 검사기는 받침을 넣지 않았습니다. 그래서 손목 마디가 받침에만 닿는 자세를 안전하다고 답합니다. 위의 자세 10,000개에서 손목과 받침은 77번 닿았습니다. 그 가운데 55번은 위팔이나 기둥에도 닿아 있어서 걸러졌고, 22번은 비었다는 답이 나왔습니다. 수업의 길은 받침에서 15cm 넘게 떨어져 있어서 결과에 영향이 없습니다. 목표를 받침 가까이로 바꿔 볼 때는 이 짝도 넣어야 합니다.

표는 움직이는 동안 바뀌기도 합니다. 물체를 쥘 때는 손가락과 물체가 닿아야 합니다. 그래서 집기 작업은 쥐기 직전에 그 짝을 허락하고, 놓은 뒤에 되돌립니다. [MoveIt Task Constructor의 `allow collision`](lesson:classical-pick#mtc)이 하는 일입니다.

### MoveIt 2가 요청 하나를 처리하는 순서 {#motion-planning-moveit}

계획기를 모아 둔 라이브러리가 **OMPL**(Open Motion Planning Library)입니다. RRT, RRT-Connect, PRM, RRT*가 모두 들어 있습니다. OMPL은 로봇을 모르고 부딪힘도 검사하지 않습니다. "이 자세는 비어 있는가"에 답하는 함수를 밖에서 받아 씁니다. 18차시의 `RRT` 함수가 `segment_in_collision`을 인자로 받던 것과 같습니다. 그 함수를 대 주는 쪽이 MoveIt 2입니다.

요청은 `move_group`이라는 노드(node)가 받습니다. 목표 자세를 담은 요청 하나가 아래 차례로 지나갑니다.

![계획 요청 하나가 move_group 노드를 지나는 길입니다. RViz나 내 노드가 보낸 요청이 request adapter, 계획기, response adapter를 차례로 지나고, 시각과 속도와 가속도가 붙은 궤적이 되어 로봇 쪽의 joint_trajectory_controller로 갑니다. 세 단계는 모두 planning scene을 봅니다. planning scene은 /joint_states와 tf2, /planning_scene 토픽, 깊이 카메라에서 장면을 압니다.](figures/motion-planning/pipeline.svg "세 단계 가운데 하나라도 실패하면 거기서 멈추고 까닭을 알립니다.")

- **planning scene**은 로봇의 지금 자세, 놓아둔 물체, 손에 든 물체, ACM을 모은 장면입니다. 교안은 계획 장면이라고 부릅니다. 깊이 카메라(depth camera)의 Point Cloud는 octomap으로 바뀌어 들어갑니다. octomap은 [점유 격자(occupancy grid)](page:ch11#s12-4)를 3차원으로 늘린 상자 칸의 지도입니다.
- **request adapter**는 계획하기 전에 요청을 살핍니다. 시작 자세가 관절 한계(joint limit)를 넘었거나 이미 부딪혀 있으면 계획기를 부르지 않고 끝냅니다.
- **계획기**는 설정에서 이름으로 고릅니다. 아무것도 정하지 않으면 OMPL의 RRTConnect입니다. 찾고 남은 시간은 길을 다듬는 데 씁니다. 지름길 내기, 꼭짓점 줄이기, 매끄럽게 하기를 되풀이합니다.
- **response adapter**는 길에 시각을 매기고, 나온 궤적(trajectory)의 점을 모두 다시 검사합니다. 시각을 매기는 [TOTG](lesson:trajectory-generation#corner)가 모서리를 둥글게 깎으면서 원래 길을 조금 벗어나기 때문입니다. 스플라인을 [다시 검사하던 것](page:ch13#s19-2)과 같은 까닭입니다.

나온 것은 각도의 목록에 시각과 속도와 가속도가 붙은 궤적입니다. 로봇 쪽의 제어기(controller)가 [액션(action)](page:ch5#s22)으로 받아 [점 사이를 채우며 따라갑니다](lesson:ros2-control#moveit).

20차시의 코드와 나란히 놓으면 이렇습니다.

| 수업의 코드 | MoveIt 2 |
| --- | --- |
| `CollisionChecker` | planning scene과 FCL |
| 여유 `margin` 0.03m | 패딩, 기본 0m |
| `RRT`, 걸음 0.3rad, 최대 8,000번 | RRTConnect, 기본 5초, 1번 |
| `shortcut` 200번 | OMPL의 다듬기, 남은 시간 동안 |
| `stop_and_go_trajectory` | TOTG |
| `execute` | `FollowJointTrajectory` 액션 |

5초는 포기하기까지의 한도입니다. 그 안에 찾으면 다듬고 끝내고, 못 찾으면 시간 초과로 끝냅니다. C++ 도구 `MoveGroupInterface`의 기본값이고, `setPlanningTime`으로 바꿉니다. 시도 횟수를 2 이상으로 두면 계획기 여럿이 한꺼번에 풀고, 나온 길들의 좋은 부분을 이어 붙입니다.

#### 실패의 이름 읽기 {#motion-planning-errors}

실패하면 결과에 이름이 붙어 돌아옵니다. 어느 단계에서 멈췄는지를 알려 주므로, 고칠 곳이 다릅니다.

| 이름 | 멈춘 단계 | 먼저 볼 것 |
| --- | --- | --- |
| `START_STATE_INVALID` | request adapter | 지금 관절 각도가 설정의 한계 밖인지 |
| `START_STATE_IN_COLLISION` | request adapter | 장면의 물체가 팔과 겹쳐 있는지, 패딩이 큰지 |
| `GOAL_STATE_INVALID` | 계획기 | 목표 자세가 물체에 닿는지, 역기구학의 답이 있는지 |
| `TIMED_OUT` | 계획기 | 틈이 좁은지, 시간과 시도 횟수 |
| `INVALID_MOTION_PLAN` | response adapter | 시각을 매긴 길이 물체에 닿았는지 |
| `FAILURE` | response adapter일 때가 있음 | 시각을 매기지 못했는지, 관절마다 [가속도의 한계](lesson:trajectory-generation#moveit)를 적었는지 |

이름과 단계는 MoveIt 2.15.2의 코드에서 옮겼습니다. `FAILURE`는 까닭을 가리지 않는 이름이라 다른 단계에서도 나옵니다. 어느 단계였는지는 `move_group`의 기록에 남습니다. 다른 판에서는 같은 일에 다른 이름이 나올 수 있습니다.

> **오해** MoveIt 2가 낸 길은 안전합니다.
> **사실** planning scene에 있는 것과만 부딪히지 않습니다. 책상을 넣지 않았으면 책상을 뚫고 가는 길도 나옵니다. 실제 팔에서 실행하기 전에는 RViz의 장면이 눈앞의 책상과 같은지 먼저 보고, 처음에는 [속도를 낮춥니다](lesson:trajectory-generation#scaling). 팔을 켜기 전에 볼 것은 7장의 [실제 팔을 켜기 전에](lesson:ros2-control#first-run)에 있습니다.

### 무작위로 뽑지 않는 계획기 {#motion-planning-others}

OMPL의 길은 부를 때마다 다릅니다. 손끝이 곧게 내려가야 하는 일에도 맞지 않습니다. 그래서 MoveIt 2에는 다른 방식의 계획기가 함께 들어 있습니다.

| 계획기 | 길을 만드는 방식 | 장애물 | 어울리는 일 |
| --- | --- | --- | --- |
| OMPL의 RRTConnect | 무작위로 자란 나무 둘 | 돌아감 | 물건 사이를 크게 옮기기 |
| Pilz | 정해진 모양 | 돌아가지 않음, 닿으면 실패 | 곧게 다가가기, 늘 같은 동작 |
| CHOMP | 처음 길을 비용이 줄어드는 쪽으로 조금씩 밂 | 밀려남, 갇히기도 함 | 매끄러운 길, 다른 길 다듬기 |
| STOMP | 처음 길을 흔든 후보 여럿을 채점해 섞음 | 싼 후보 쪽으로 옮겨 감 | 기울기를 구하기 어려운 비용 |

**Pilz**는 산업용 로봇이 쓰는 동작을 그대로 만듭니다. PTP는 관절을 곧게 잇고, LIN은 손끝을 곧은 선으로, CIRC는 원호로 옮깁니다. 속도는 [사다리꼴](page:ch13#s19-3)입니다. PTP는 가장 오래 걸리는 관절에 나머지를 맞춰 함께 출발하고 함께 도착합니다. 같은 요청에는 늘 같은 길이 나옵니다. 대신 막히면 돌아가지 못합니다. 물체 근처에서는 LIN, 넓은 곳에서는 OMPL을 쓰는 식으로 나눠 맡깁니다. LIN과 CIRC에서는 속도의 한계가 손끝에 걸립니다. 그 빠르기를 내려고 관절 하나가 자기 한계보다 빨리 돌아야 하면 계획이 실패합니다. [특이점(singularity)](page:ch13#s19-6) 근처에서 그렇고, 그때는 속도를 낮춥니다.

**CHOMP**는 처음 길에서 시작합니다. 시작과 목표를 이은 길이라 장애물을 뚫고 가도 됩니다. 장애물에 가까울수록, 움직임이 거칠수록 커지는 비용을 정하고, [기울기(gradient)](page:detgrad)를 따라 비용이 줄어드는 쪽으로 길의 점들을 옮깁니다. 18차시의 퍼텐셜 필드가 공 하나를 굴렸다면, CHOMP는 길 전체를 굴립니다. 약점도 닮았습니다. 기본 설정으로는 장애물이 많을 때 [국소 최소점](page:ch13#s18-2)에 갇히기 쉽다고 문서가 적습니다.

**STOMP**는 기울기를 쓰지 않습니다. 지금 길을 무작위로 흔든 후보를 여럿 만들고, 비용을 매겨 싼 후보에 무게를 두어 섞습니다. 예제 설정은 점이 60개인 길에 후보 30개를 만들고 40번까지 되풀이합니다. 바퀴 로봇의 제어기 [MPPI](lesson:path-tracking#mppi)도 같은 생각을 씁니다. 관절의 토크(torque)처럼 미분하기 어려운 비용도 넣을 수 있습니다.

둘을 이어 쓸 수도 있습니다. MoveIt 2의 설정 `planning_plugins`에 OMPL과 CHOMP를 차례로 적으면, OMPL이 찾은 길이 CHOMP의 처음 길이 됩니다. 부딪히지 않는 길에서 시작하므로 갇힐 일이 줄어듭니다.

교안이 최신 동향으로 든 cuRobo는 이 계산을 NVIDIA의 그래픽 카드로 옮겼습니다([교안 74쪽](deck:path2#74)). 팔을 구 여러 개로 바꾸고, 길의 후보 여러 개를 한꺼번에 다듬습니다. 만든 사람들의 시험에서는 문제 2,600개에 평균 50ms가 걸렸습니다. 견준 방법은 RRTConnect의 길을 다듬는 CPU 프로그램이고 평균 2.95초였습니다. RTX 4090을 단 컴퓨터에서 잰 값입니다.

### 스스로 확인 {#motion-planning-check}

**문제 1.** 어떤 팔에 새 집게를 달았습니다. SRDF는 예전 집게로 만든 것을 그대로 씁니다. 가장 걱정할 일은 무엇일까요?

- 가. 계획이 느려집니다.
- 나. 새 집게가 몸에 닿는 자세를 안전하다고 답할 수 있습니다.
- 다. 계획기가 RRTConnect에서 다른 것으로 바뀝니다.
- 라. 관절 한계가 넓어집니다.

<details><summary>답 보기</summary>

답은 **나**입니다. 예전 집게에서 Never였던 짝은 검사에서 빠져 있습니다. 새 집게가 더 길거나 넓으면 그 짝이 닿을 수 있는데도 묻지 않습니다. 표를 다시 만들어야 합니다. 검사할 짝이 빠져 있으니 계획은 오히려 빨라 보일 수 있습니다.

</details>

**문제 2.** 집을 물건의 20cm 위에서 물건까지 손끝을 곧게 내려야 합니다. 그 사이에 다른 물체는 없습니다. MoveIt 2의 어느 계획기가 맞을까요?

- 가. OMPL의 RRTConnect. 무작위로 찾아도 가까운 거리라 곧게 갑니다.
- 나. Pilz의 PTP. 관절을 곧게 이으면 손끝도 곧게 갑니다.
- 다. Pilz의 LIN. 손끝을 곧은 선으로 옮깁니다.
- 라. STOMP. 후보를 많이 만들면 곧은 선이 됩니다.

<details><summary>답 보기</summary>

답은 **다**입니다. 관절을 곧게 이으면 손끝은 휩니다. [19차시](page:ch13#s19-5)에서 가와 나를 곧게 이은 길도 손끝에서는 곧은 거리의 1.14배였습니다. LIN은 돌아가지 못하지만 여기서는 돌아갈 것이 없습니다. 도중에 물체가 닿으면 실패로 끝나므로, 몰래 돌아가는 것보다 오히려 낫습니다.

</details>

### 더 읽기 {#motion-planning-more}

- MoveIt 2, [OMPL Planner](https://moveit.picknik.ai/main/doc/examples/ompl_interface/ompl_interface_tutorial.html): 검사 간격, 짧은 길을 찾는 계획기, 끝내는 조건, 다듬기의 설정입니다.
- MoveIt 2, [MoveIt Setup Assistant](https://moveit.picknik.ai/main/doc/examples/setup_assistant/setup_assistant_tutorial.html): 검사하지 않을 짝을 고르는 화면이 둘째 단계에 나옵니다.
- MoveIt 2, [Pilz Industrial Motion Planner](https://moveit.picknik.ai/main/doc/how_to_guides/pilz_industrial_motion_planner/pilz_industrial_motion_planner.html), [CHOMP](https://moveit.picknik.ai/main/doc/how_to_guides/chomp_planner/chomp_planner_tutorial.html), [STOMP](https://moveit.picknik.ai/main/doc/how_to_guides/stomp_planner/stomp_planner.html): 세 계획기의 설정과 견줌입니다.
- Karaman과 Frazzoli, [Sampling-based algorithms for optimal motion planning](https://arxiv.org/abs/1105.1186) (2011): 확률적 완전성의 뜻과 조건은 4.1절에, RRT*는 3절에 있습니다.
- Kuffner와 LaValle, [RRT-Connect](https://doi.org/10.1109/ROBOT.2000.844730) (2000): 방법은 3절에, 확률적 완전성의 증명은 4절에 있습니다.
