# check:ours 기록 (2026-12-10)

이 문서는 단계 check:ours의 기록입니다. kb:terms가 만든 용어 기준(terms.json, terms.md)과 우리 페이지에 적용한 고침, kb:map이 만든 연결표(links.json, links.md)를 우리 자료(노트, 페이지, 교안, 원고)와 지식 베이스(HB Robotics Knowledge Base, 이하 KB)의 로컬 사본에 대어 다시 검사했습니다. 2026-12-10 13:19에 시작해 13:55쯤 마쳤습니다. 커밋과 게시는 하지 않았습니다.

## 1. kb:terms가 고친 곳 (19곳)

검사한 방법입니다.

- `git diff fc9e86d -- robotics depth midterm`의 바뀐 줄을 모두 읽고, 줄마다 terms.json의 deviations에 같은 줄이 있는지, 바뀐 꼴이 KB의 꼴인지 확인했습니다.
- 바뀐 곳이 교안, 원고, 코드, 출력, 시험 문제를 옮긴 곳인지 교안의 글(decks/data), 원고(guide/web/vol3), 영문판 코드와 대어 보았습니다.
- ch5, ch6, ch11 페이지와 시험 대비 페이지를 다시 빌드해 kb:terms가 남긴 파일과 바이트까지 같은지 보았습니다. 페이지의 단어 차이는 19곳의 고침과 ch6 urdf.html의 실습 문자열 하나뿐이었습니다. 그 문자열은 커밋 eb45e84의 robotics/lab/strings.js에서 온 것입니다.

찾은 것과 고친 것입니다.

- 시험 대비 190번 풀이(midterm/content/q181-210.md 532줄)의 `비상 정지(e-stop)`를 `비상 정지(E-stop)`로 되돌렸습니다. 이 줄은 원고 1.7절의 안전 장치 목록(01-what-is-a-robot.md 970줄 "비상 정지(E-stop)")을 옮긴 풀이입니다. 문항의 확인 줄도 "3권 1.7절의 세 안전 장치 설명"이라고 적습니다. 출처를 옮긴 곳은 출처의 꼴을 둔다는 규칙 7에 따라 되돌렸고, deviations에는 "그대로"와 그 까닭을 적었습니다.
- 나머지 18곳은 그대로 둡니다. 11장의 다섯 곳(lidar 셋, SLAM 풀이, Monte Carlo localization)은 우리 글입니다. 원고는 Monte Carlo Localization과 LiDAR처럼 대문자로 쓰지만 이 줄들은 원고를 옮긴 곳이 아니고, 11장 용어 표도 이미 Monte Carlo localization (MCL)로 씁니다. 시험 대비 Ⅳ의 SLAM 풀이도 우리 글입니다. 5장의 실행기(executor)는 원고 5장의 꼴과 같습니다. 6장의 TF 열한 곳도 우리 글입니다.
- 앵커 id는 바뀌지 않았습니다(ros2.html, urdf.html, slam.html, midterm5.html의 id 목록이 HEAD와 같습니다).

검사 결과입니다.

- `node test_widgets.js`: ch5 all passed, ch6 all widget checks passed, ch11 all checks passed.
- midterm: `build.py --check` OK, `build.py` OK(300문항), `test_midterm.py` ALL CHECKS PASSED. 되돌린 뒤 midterm4.html은 HEAD와 같아졌고, 바뀐 시험 대비 페이지는 midterm5.html 하나입니다.
- 머리 없는 Edge의 배치 검사는 다시 돌리지 않았습니다. 바뀐 것은 문단 안 영어 낱말의 대소문자뿐이고, 같은 때 도는 다른 단계와 디버깅 포트가 겹칠 수 있기 때문입니다.

## 2. 놓친 곳 찾기

용어 표의 영어 꼴마다 대소문자, 하이픈, 띄어쓰기, 복수형을 바꾼 꼴을 우리 페이지 원본(노트, content, 시험 대비 문항)에서 찾았습니다(코드, 주소, 수식은 뺐습니다). 131줄이 나왔고 모두 고치지 않을 곳이었습니다. 글과 문서의 제목, 이름을 풀어 쓴 꼴(QoS, DDS, URDF), 채용 공고, 교안을 옮긴 상자, RViz 화면의 이름(Fixed Frame), 코드 출력, 교안 id가 든 표시, 명령 이름입니다. 새로 고친 곳은 없습니다.

## 3. 용어 표 검사

검사한 방법입니다.

- 영어: 용어마다 KB 본문의 꼴과 횟수를 다시 셌습니다(문장 첫머리 대문자는 같은 꼴). lidar, e-stop, TF, differential drive, wheel separation, Smac, rosbag2 모두 비고가 맞았습니다.
- 한국어: 표의 한국어를 교안 글(37개 교안)과 원고(1~21장), 우리 페이지 원본에서 세고, 교안과 원고가 영어 용어 앞에 붙인 한국어(예: 행동 트리(behavior tree))를 모두 뽑아 표와 견주었습니다.
- 우리 페이지의 절 id는 모두 work/our_sections.tsv에, KB 글 주소는 모두 kb_pages.json에 있습니다(문제 0건).

고친 것입니다. 모두 생성기 `hbkb/tools/make_terms.py`의 SPEC과 DEVIATIONS를 고치고 다시 돌려 terms.json과 terms.md를 새로 썼습니다(마지막 줄 OK).

- 한국어를 고친 용어 여섯입니다.
  - optical frame: 광학 좌표계를 광학 좌표로 바꿨습니다. 교안 13번, 원고 18번, 우리 원본 21번이 광학 좌표이고 광학 좌표계는 원고에 한 번뿐입니다.
  - behavior tree: (없음)을 행동 트리로 채웠습니다. 원고 14장이 행동 트리(behavior tree)로 씁니다.
  - planner server: 계획기 서버로 채웠습니다(원고 14장의 Nav2 서버 표).
  - recovery: 복구로 채웠습니다. 원고 14장은 복구 행동(recovery behavior), 팀 프로젝트 5일차와 8일차 교안은 실패와 복구로 씁니다. 우리 페이지 계산에서는 10장과 깊이 모호성 페이지(HMR, human mesh recovery)만 뺐습니다.
  - robot description: 로봇 설명으로 채웠습니다. 원고 1장(로봇 설명 파일), 원고 5장과 교안(ros2 52쪽)이 이 말을 씁니다.
  - joint trajectory controller: 궤적 제어기로 채웠습니다(교안 path 82쪽).
- MPPI의 비고에서 "수업 자료에 한국어 용어가 없습니다"를 지우고, 원고 16장의 풀이 MPPI(Model Predictive Path Integral, 경로 적분 MPC)를 적었습니다.
- 비고를 바로잡은 용어입니다.
  - namespace: 원고는 이름공간으로 씁니다.
  - TF: 교안은 TF tree처럼 대문자로도, tf 좌표계처럼 소문자로도 씁니다.
  - TF tree: 교안은 주로 영어 TF tree로 씁니다(14번).
  - actuator: 원고는 액추에이터로만 씁니다.
  - center of mass: 원고도 주로 무게중심입니다.
  - lidar: 원고 11장은 라이다(LiDAR)입니다.
  - e-stop: 원고 1.7절과 시험 대비 190번의 꼴을 적었습니다.
  - inflation layer: 원고 14장은 부풀림 층으로 씁니다.
  - Nav2: 원고 14장이 Nav2의 서버들을 소개합니다.
- 뜻풀이를 고친 용어입니다.
  - namespace: "이름 공간"이라는 세 번째 표기를 뺐습니다.
  - launch file: "이름 공간"을 네임스페이스로 바꿨습니다.
  - Nav2: 바퀴 로봇을 이동 로봇으로 바꿨습니다(원고 14장의 말).
  - inflation layer: KB가 말하는 대로, 장애물에서 멀어질수록 줄어드는 비용을 inflation_radius까지 칠하는 층으로 고쳤습니다.
  - recovery: 막혔을 때와 실패했을 때 정상 동작으로 돌아오는 동작 전체로 넓히고, Nav2의 네 동작(돌기, 물러서기, 기다리기, 비용 지도 지우기)을 원고 14장대로 적었습니다.
- 양쪽이 다 쓰는데 표에 없던 용어 넷을 더했습니다.
  - pose(포즈): 원고 2장이 위치와 자세를 합쳐 포즈라고 부릅니다. KB는 이 말을 풀지 않아서 글 셋을 손으로 골랐습니다.
  - transform(변환)
  - trajectory(궤적): 교안과 원고 13장이 경로 + 시간으로 소개합니다.
  - obstacle(장애물)
- goal(목표)과 collision(충돌)도 양쪽이 쓰지만 더하지 않았습니다. 목표는 우리 페이지에서 학습 목표 같은 다른 뜻으로 훨씬 많이 쓰이고, 충돌은 collision geometry가 표에 있습니다.

결과입니다. 용어는 182개에서 186개가 되었고, 171개에 우리 페이지 자리가 있습니다. deviations는 21곳이고 18곳을 고친 상태입니다.

## 4. 연결표 검사

검사한 방법입니다. 링크 97개와 읽을 차례 11개에 쓰인 KB 글 95개(183,926자)를 로컬 사본으로 처음부터 끝까지 읽었습니다. 우리 쪽은 링크가 걸린 절을 노트에서 찾아, 이유와 주의가 말하는 절 번호와 내용이 그 절에 있는지 보았습니다. 팀 프로젝트는 team/notes.md와 team/repo/docs/architecture.md(simulator 노드)를 보았습니다.

결과입니다.

- 뺀 링크는 없습니다. 97개 모두 그 자리의 독자에게 쓸모가 있었습니다.
- 글 27곳을 고쳤습니다. kb:map의 생성 스크립트 사본(scratchpad의 check-ours/build_links.py)에 고침을 넣고 다시 돌렸고, check_links.py는 OK였습니다.
  - 용어를 표에 맞춘 곳입니다. 되먹임을 피드백으로(3곳), 코스트맵을 비용 지도로(6곳), 다각형 발자국을 풋프린트(footprint)로(2곳), 광학 좌표계를 광학 좌표로(2곳) 바꿨습니다. 컨트롤러 매니저는 controller manager로, 컨트롤러는 제어기로(2곳), 화각은 시야각으로 바꿨습니다. 충돌 모양에는 collision geometry를 붙였습니다(2곳).
  - KB 글보다 많이 말하던 곳을 줄였습니다.
    - [33], [84] ros2_control: 글은 부품마다 맡을 일을 나누라고 할 뿐 구조 그림을 보여 주지 않습니다.
    - [35] micro-ROS: 글은 나눌 기준을 주지 않고, 먼저 나누라는 말과 통신 방식, 자원 한계를 말합니다.
    - [43] 사람 추적: 글은 칼만 필터 기반 추적으로도 될 수 있다고만 합니다. 위치만 재는 필터를 말하지 않습니다.
    - [48] 검출: 9.5는 행렬 K를 쓰고 CameraInfo는 그 값을 담는 메시지라고 밝혔습니다.
    - [83] 속도 다듬기: 글은 층을 두라고 권할 뿐 Nav2가 그렇게 한다고 말하지 않습니다.
    - [86]과 팀 목록: 글은 다리(bridge)를 말할 뿐 노드라고 하지 않습니다.
    - [96] GitHub Actions: 글은 빌드, 시험, 형식, 의존성을 들고, 올릴 때마다라는 말은 없습니다.
    - [76]과 13장 목록: 비용이 줄어드는 기준을 벽에서 장애물로 바꿨습니다. KB는 장애물 칸에서 퍼지는 비용으로 설명합니다.
- links.json의 about과 links.md 머리에 이 단계가 고쳤다는 것을 적었습니다.

## 5. 남은 것

- 학습자가 정할 한국어 변이입니다. 표의 ko_variants에 줄 수와 자리가 있습니다.
  - 네임스페이스와 이름공간(7줄)
  - 좌표계 나무와 TF 나무(4줄)
  - 매핑과 지도 작성(3줄)
  - 라즈베리파이와 라즈베리 파이(1줄)
  - 액추에이터와 구동기(10줄)
  - 원격 조작과 원격 조종(1줄)
  - 무게중심과 무게 중심(15줄)
  - 점구름과 점 구름(1줄)
  - 보정과 캘리브레이션(3줄)
  - 시야각과 화각(6줄)
  - 피드백과 되먹임(3줄)
  - 추종 오차와 따라가기 오차(2줄)
- 6장 6.8절 제목(tf로 받은 좌표계를 그림으로)과 6장 build.py 246줄의 실습 칸 이름(tf 좌표계 그림의 Windows 판)은 그대로입니다. 제목은 앵커가 걸려 있고 교안과 원고도 tf로 씁니다. 실습 칸 이름은 이 단계가 고칠 수 있는 파일 밖입니다.
- 3장(day2) 페이지와 사이트 사본(site/out/ch6, site/out/day2)에는 eb45e84 전의 실습 문자열 "폭발(hω > 2)"이 남아 있습니다. ch4와 ch6 페이지는 새 문자열 "흔들림 커짐(hω ≥ 2)"입니다. 이 단계의 범위 밖입니다.
- KB 쪽 페이지(hbkb/page, hbkb/out)는 새 terms.json과 links.json으로 다시 만들어야 합니다. 사이트 사본은 build_site.py로 ch5, ch6, ch11, midterm5를 다시 만들어야 합니다.
- 연결표의 생성 스크립트는 scratchpad에 있습니다(kb-map/build_links.py와 이 단계의 사본). 저장소에는 결과만 있으니, 다시 만들 일이 있으면 이 단계의 사본을 쓰십시오.
