# 검사 단계 check:kb의 기록

2026-12-10에 실행 hbkb의 검사 단계 check:kb가 적었습니다(13:19~14:24). 이 단계는 지식 베이스(HB Robotics Knowledge Base) 223쪽을 쪽마다의 기록과 나란히 다시 읽었습니다. 그리고 페이지 hbkb(`out/hbkb.html`)와 출처 기록(`sources.md`)을 검사했습니다. 같은 때 검사 단계 check:ours가 용어 기준(`terms.json`)과 링크 지도(`links.json`)를 맡았습니다. 그래서 이 단계는 두 파일을 고치지 않았고, 거기서 찾은 것은 5절에 적었습니다.

## 1. 요약

- 223쪽을 모두 다시 읽었습니다. 기록 223개 가운데 218개를 고쳤습니다. 빠지거나 겹친 기록은 없었습니다.
- 가장 많이 고친 것은 원문을 거의 그대로 옮긴 글입니다. 요점(points_ko)은 200개 기록에서 우리 말로 다시 썼고, 요약(summary_ko)은 118개 기록에서 고쳤습니다.
- 쪽이 말하지 않거나 다르게 말하는 문장, 쪽이 쓰지 않는 용어의 꼴, 출처 줄과 다른 출처, 쪽이 뒷받침하지 않는 Jazzy 항목(jazzy_ko)도 고쳤습니다.
- 페이지의 한 줄 요약 13줄을 새로 쓰거나 고쳤습니다(`page/content/lines.json`, 모두 22줄). 본문 네 파일(intro, method, all, terms)의 문장도 고쳤습니다.
- `sources.md`를 실제로 한 일과 견주어 고쳤습니다. 가장 큰 고침은 "글은 ROS 2 Jazzy를 기준으로 씁니다"라는 문장입니다. 지식 베이스는 사이트 전체의 판(distribution)을 정해 두지 않았습니다.
- 페이지를 다시 빌드하고 시험했습니다. 둘 다 통과했습니다.

## 2. 쪽을 다시 읽은 방법

- 223쪽을 묶음 14개(pk01~pk14, 한 묶음에 13~22쪽)로 나누어 읽었습니다. 묶음마다 스크립트가 쪽의 글 사본(`web/text`)과 그 쪽의 기록을 나란히 놓은 읽기 파일을 만들었습니다.
- 쪽마다 글을 끝까지 읽고 기록의 요약, 요점, 용어, 출처(source), jazzy_ko, 의문(doubts)을 하나씩 견주었습니다.
- 시연 7쪽과 사이트를 꾸리는 쪽 5쪽은 빠르게 읽었습니다. 첫 쪽은 모두 읽었습니다.
- 사본이 실제 사이트와 같은지도 보았습니다. Tags 쪽을 다시 받았더니 사본과 바이트가 같았습니다(40,082바이트). 우리 페이지의 지식 베이스 링크 10개를 14:13에 curl -sI로 열었고, 모두 200이었습니다. 열어 본 쪽은 첫 쪽, Tag Glossary, 그리고 Navigation, Foundations, Perception, Hardware, Software, DevOps, Notes, Demos 묶음에서 하나씩입니다.

## 3. 스크립트로 본 것

스크립트는 이 단계의 임시 폴더에 두었고 저장소에는 넣지 않았습니다. 사본을 읽는 스크립트는 python -I로 돌렸습니다.

| 본 것 | 방법 | 결과 |
| --- | --- | --- |
| 기록의 짜임 | 기록, 읽은 줄, `kb_pages.json`을 서로 맞추고, 제목, 주소, 태그, 출처 줄, 쪽 종류, 글자 수를 사본과 견줌 | 223쪽이 셋 모두에 한 번씩 있음. 겹침, 빠짐, 다 읽지 않은 쪽이 없음 |
| 용어의 꼴 | 영어 용어(en)는 그 쪽의 본문에서, 다른 꼴(forms)은 지식 베이스 전체의 본문에서 찾음. 링크 주소는 뺌 | 고친 뒤에는 지식 베이스 어디에도 없는 forms가 0개. en이 그 쪽 본문에 대소문자만 다르게 있는 22개는 모두 글머리표, 문장, 제목의 첫머리라서 같은 꼴로 봄 |
| 글 안의 링크 | 링크 글자와 대상 쪽의 제목이 다른 곳을 찾음 | 있던 의문 넷이 맞음. 빠진 의문 넷을 더함 |
| 글의 짜임 | 글 181쪽의 소제목을 셈 | Why This Matters, Distilled Takeaways, When to Read the Original Source는 181쪽 모두. Practical Guidance 155쪽, Practical Value 17쪽, Corroborating References 175쪽 |
| 태그 | 태그 용어집(Tag Glossary)의 기준 태그와 쪽마다 붙은 태그를 셈 | 기준 태그 45개(비슷한 말 절까지 세면 51개), 쓰인 태그 278가지, 기준 밖 233가지 |
| 배포판 이름 | 본문과 링크 주소에서 ROS 배포판 이름을 셈 | Jazzy는 본문에 31쪽, 링크 주소까지 99쪽. 다른 ROS 2 배포판 이름은 없음. rolling은 세 쪽에 있지만 배포판 이름으로 쓴 곳은 없음. Noetic은 두 쪽의 링크 주소에만 있음 |
| 페이지의 링크 | `out/hbkb.html`을 글로 풀고 지식 베이스 링크를 모두 `kb_pages.json`과 견줌 | 링크 827개, 서로 다른 쪽 223개, 목록 밖 0개 |
| 지도의 까닭 | 링크 지도의 까닭(why, note)에 나오는 로마자 이름을 링크한 쪽의 사본에서 찾음 | 97개 가운데 10개에 쪽에 없는 이름이 있음. 8개는 우리 쪽의 이름(clip, Feetech, MoveArm, use_astar 등)이고, 1개는 쪽이 줄여 쓴 CI를 풀어 쓴 것. 나머지 1개는 5절 |

## 4. 찾은 것과 고친 것

### 4.1 기록(`digest/*.json`)

| 칸 | 바뀐 기록 | 내용 |
| --- | --- | --- |
| 요점(points_ko) | 200 | 읽은 단계의 요점은 대개 원문의 글머리표를 하나씩 옮긴 것이었습니다. 두세 개로 묶어 우리 말로 다시 썼습니다. 노트 14쪽과 Article Template의 요점은 이미 우리 말이어서 두었습니다. 시연 7쪽과 admin/feedback에는 요점이 없습니다 |
| 요약(summary_ko) | 118 | 원문 문장을 거의 그대로 옮긴 요약이 가장 많았습니다. 원문의 요점을 차례대로 옮긴 요약, Why This Matters의 첫 문장을 옮긴 첫 문장, 노트의 첫 문장("You are probably here because"로 시작하는 문장)을 옮긴 첫 문장이 그 예입니다. 쪽이 말하지 않거나 다르게 말하는 문장(4.2)과 용어 기준에 맞출 낱말도 고쳤습니다 |
| 용어(terms) | 64 | 4.3 |
| 의문(doubts) | 18 | 4.4 |
| 출처(source, source_more) | 6 | 출처 줄에 링크가 둘 이상인 6쪽입니다. 세 쪽은 두 링크의 글자를 label 하나로 합쳐 두었고, 두 쪽은 기록 규칙에 없는 source.more를 썼고, 한 쪽은 첫 링크만 적었습니다. 모두 label을 첫 링크의 글자로 두고, 나머지 링크 7개를 새 칸 source_more에 적었습니다 |
| jazzy_ko | 5 | notes/ 입구 쪽은 쪽이 하지 않는 말(지식 베이스가 Jazzy 판을 기준으로 삼는다)을 고쳤습니다. 첫 쪽, notes/robot-networking/, Contributing, Tag Glossary는 쪽이 판에 관해 하는 말을 채웠습니다. 첫 쪽에서 Jazzy는 글 제목 둘에만 나옵니다 |
| 수업과 이어지는 절(course) | 1 | navigation/sensor-frame-mounting-and-extrinsics/의 까닭에서 외부 파라미터를 외부 매개변수로 고쳤습니다 |

### 4.2 쪽이 말하지 않거나 다르게 말하던 문장(예)

- foundations/urdf-fundamentals/: 쪽은 URDF를 소프트웨어 스택의 나머지 부분을 위한 소통 도구로 봅니다. 요약은 이를 팀의 소통 도구로 적었습니다.
- navigation/assisted-teleop-for-shared-control/: 쪽은 완전 자율이 늘 알맞은 답은 못 된다고 말합니다. 요약은 이를 완전 자율로 바꾸기 어려운 경우가 많다고 읽었습니다.
- navigation/behavior-tree-plugin-walkthrough/, navigation/custom-nav2-bt-plugins-and-configuration/: "KB 저자의 책"은 쪽에 없는 말입니다. 출처는 같은 GitHub 계정의 Robotics_Book 저장소입니다. navigation/rviz-goals-bt-navigator-and-nav2-flow/의 의문도 같게 고쳤습니다.
- navigation/imu-driver-configuration/: 쪽은 IMU를 오용하기 가장 쉬운 센서 가운데 하나로 꼽습니다. 요약은 "가운데 하나"를 빼고 적었습니다.
- navigation/map-lifecycle-versioning-and-field-updates/: 쪽은 어려운 일이 새 지도를 만드는 데서 끝나지 않는다고 말합니다. 요약은 새 지도를 만드는 것보다 더 어려운 문제라고 적었습니다.
- navigation/nav2-range-sensor-layer-for-close-obstacles/: "초음파나 적외선 같은"은 쪽에 없습니다. 쪽은 근거리 센서라고만 씁니다.
- navigation/rotation-shim-controller/: "제자리에서 돌려"는 쪽에 없는 말입니다. 요약과 한 줄 요약에서 뺐습니다.
- navigation/regulated-pure-pursuit-controller/: 쪽은 차동 구동 로봇과 단순한 실내 주행 문제, 두 경우를 말합니다. 요약과 한 줄 요약은 이를 "차동 구동 실내 로봇" 하나로 합쳤습니다.
- perception/vision-depth-and-lidar-pipelines/, hardware/ros2-hardware-integration-patterns/: 요약은 "분야의 첫 페이지"로 적었습니다. 두 쪽은 묶음의 입구 글(hub)입니다.
- hardware/odometry-calibration-for-diff-drive/: 요점 하나가 쪽의 두 주장(느린 표본 주기는 곡선 주행을 해친다, 고르지 않은 루프의 시간 흔들림은 오도메트리를 해친다)을 한 문장으로 합쳤습니다. 둘로 나눴습니다.
- notes/control-architecture/: 요점의 "경계로 볼지"와 "다음 단계"는 쪽에 없습니다. 쪽은 뼈대(backbone)와 대안을 말합니다.
- tag-glossary/: 기록은 기준 태그를 51개로 적었습니다. 여섯 묶음의 태그는 45개입니다. 51은 비슷한 말 절의 rviz2, pointclouds, controllers, workspaces, btcpp, workspace를 더한 수입니다. 의문의 수도 다시 세어 고쳤습니다(231을 233으로, 86을 87로).
- article-template/: 이 차례가 대부분 글의 꼴이라는 요약은 쪽이 하지 않는 말입니다. 3절의 수와 함께 의문으로 옮겼습니다.
- contributing/: 여기의 글이 모두 짧은 요약이라는 요점은 쪽보다 세게 말합니다. 고쳤습니다.
- 첫 쪽: 첫 쪽은 지식 베이스가 Jazzy를 기준으로 한다고 말하지 않습니다. 그렇게 적은 의문 셋(notes/jazzy-bringup/, notes/workspace-bootstrap/, hardware/rtk-base-stations-for-outdoor-robots/)을 쪽이 하는 말로 고쳤습니다.

### 4.3 용어

- 다른 꼴(forms) 66개를 지웠습니다. 지식 베이스 어디에도 없거나 링크 주소에만 있는 꼴(Navigation2, NavigateToPose, DriveOnHeading, controller_frequency, BackUp 등)입니다. 같은 용어의 다른 철자로 볼 수 없는 구절(Outdoor bringup, correction quality, custom conditions, Failed or false loop closure 등)과 다른 개념(GNSS의 GPS, LaserScan의 /scan, JointState의 joint_states)도 지웠습니다.
- 다른 꼴 8개는 지식 베이스가 쓰는 대소문자로 맞췄습니다.
- 영어 용어(en)가 그 쪽 본문의 꼴과 다른 곳을 고쳤습니다. navigation/ros2-map-formats-and-occupancy-grids/의 map_server는 링크 주소에만 있어서 쪽의 꼴 map server로 고쳤습니다. software/writing-rclpy-nodes/의 entry point는 Entry-point로, notes/calibration-workflows/의 extrinsics는 Extrinsics로 고쳤습니다. 원래 꼴은 forms에 두었습니다.
- 풀이(gloss_ko)가 틀린 곳을 고쳤습니다. perception/lidar-filter-chains-and-self-hit-removal/의 /scan에는 LaserScan의 풀이(메시지 타입)가 붙어 있었습니다. /scan은 토픽입니다. notes/time-sync/의 Sim Time에는 ROS 시간의 풀이가 붙어 있어서 시뮬레이션 시간의 풀이로 고쳤습니다.
- 한 쪽에 같은 용어가 두 번 있던 곳 둘을 고쳤습니다. hardware/odometry-calibration-for-diff-drive/의 odometry와 Odometry, notes/visualization-workflows/의 RViz와 RViz2입니다. 하나씩 지우고 다른 꼴로 남겼습니다.
- 한때 en을 지식 베이스의 대표 꼴(sim time, xacro, colcon, overlay)로 바꾸었습니다. en은 그 쪽 본문의 꼴이라는 기록 규칙에 맞지 않아 되돌렸습니다.
- 용어 기준에 맞춰 외부 파라미터를 외부 매개변수로 고쳤습니다(요약, 요점, 의문, 풀이, 수업과 이어지는 절의 까닭). RTK의 풀이는 "GNSS 위치 오차를 센티미터 수준까지 줄입니다"로 고쳤습니다.
- 그대로 둔 것: 기록의 짜임 검사가 알리는 꼴 201건은 forms가 그 쪽에는 없고 지식 베이스의 다른 쪽에 있는 경우입니다. forms는 지식 베이스 전체에서 본다는 기록 규칙대로 두었습니다.

### 4.4 의문

의문은 91쪽 113개에서 96쪽 122개가 되었습니다. 18쪽에서 고쳐 쓰거나 더했습니다.

- 링크 글자와 대상 쪽의 제목이 다른 곳 넷을 더했습니다. notes/nav2-architecture/, notes/outdoor-gps-navigation/, notes/performance-debugging/, 첫 쪽(주제 입구의 링크 글자 둘)입니다. notes/urdf-frames/의 같은 의문은 더 분명하게 고쳤습니다.
- 4.2에 적은 대로 Jazzy, Robotics_Book, 태그 수에 관한 의문을 고쳤습니다. navigation/rviz-goals-bt-navigator-and-nav2-flow/의 의문은 navigation.yaml이 출처 저장소의 예라는 점으로 고쳤습니다.
- 요점이나 요약에 섞여 있던 읽은 이의 메모를 의문으로 옮겼습니다. navigation/navfn-planner-basics-and-when-to-use-it/, navigation/smac-planner-2d/, article-template/, tags/입니다.
- devops 입구 글(devops/simulation-testing-and-deployment-for-ros2/)의 안내 목록에 없는 DevOps 3쪽을 의문으로 더했습니다.
- hardware 입구 글의 의문 "26쪽 가운데 17쪽"을 "다른 25쪽 가운데 17쪽"으로 고쳤습니다. 입구 글 자신이 26번째 쪽입니다.

### 4.5 페이지(`page/`, `out/hbkb.html`)

- 한 줄 요약: 쪽마다의 한 줄 요약은 기록 요약의 첫 문장이거나 `lines.json`의 줄입니다. 223줄을 모두 쪽과 나란히 다시 읽었습니다.
  - 원문 문장을 거의 그대로 옮긴 줄을 고쳤습니다. 예: nav2-costmap-filters-and-mask-layers, sensor-frame-mounting-and-extrinsics, slam-toolbox-online-mapping, writing-custom-nav2-controller-plugins.
  - 쪽에 없는 말이 든 줄(rotation-shim-controller, regulated-pure-pursuit-controller)과 입구 글을 첫 페이지로 적은 줄(vision-depth-and-lidar-pipelines)을 고쳤습니다.
  - 기록의 첫 문장 다섯을 고쳐 썼습니다. 넷(nav2-controller-frequency-and-timing, nav2-rviz-tools-and-debug-views, nav2-servers-and-data-flow, path-tracking-metrics-that-actually-matter)은 용어 기준의 비용 지도와 제어기에 맞추려고, foundations/urdf-fundamentals/는 4.2의 잘못 읽은 곳 때문입니다.
  - hardware/ros2-hardware-integration-patterns/에는 줄을 새로 두었습니다. admin/feedback의 줄은 관리자 전용 쪽이라는 말로 고쳤습니다.
  - `lines.json`은 13줄이 새로 생기거나 바뀌어 22줄입니다. 파일의 about에 이 단계의 한 문장을 더했습니다.
- 본문
  - intro.html: 첫 쪽의 글 짜임 목록을 거의 옮긴 문장을 우리 말로 줄이고 "대개"를 넣었습니다(출처 줄이 있는 쪽은 189쪽). Jazzy를 기준으로 쓴다는 문장은 판을 밝힐 때 Jazzy를 쓴다는 문장으로 고쳤습니다.
  - method.html: 이 검사를 한 문장으로 더했습니다. 의문을 적은 쪽을 읽은 단계와 검사 단계로 고치고, 운영자용을 관리자용으로 고쳤습니다. 「옮기거나 번역하지 않고, ...만 둡니다」는 두 문장으로 나누었습니다.
  - all.html: 한 줄 요약을 누가 어떻게 고쳤는지 적었습니다.
  - terms.html: 태그 용어집의 묶음 여섯이 용어 기준의 아홉이 된 까닭(주요 기술 영역을 넷으로 나눔)과, 우리가 만든 묶음 셋이 태그 용어집에 묶음이 없는 수업의 주제라는 점을 적었습니다. 지식 베이스에는 MuJoCo, PID, 팔의 순기구학과 역기구학이 나오지 않습니다(사본을 찾아 확인).
- 저작권: 페이지에서 지식 베이스를 따옴표로 옮긴 곳은 첫 쪽의 소개 한 구절뿐입니다. 한 줄 요약에서 원문 문장을 옮긴 곳은 위와 같이 고쳤습니다. 용어 표와 읽기 지도의 글은 check:ours가 맡았고, 거기서 본 한 곳은 5절에 적었습니다.
- 문체: content의 네 파일, `lines.json`, 기록의 요약에서 줄표, 느낌표, 문체 규칙이 금하는 대조 짜임을 찾았습니다. 시연 demos/url-and-section-structure-demo/의 요약에 있던 하나를 고쳤습니다. 빌드의 문장 검사(글쓰기 규칙, 합니다체 끝, 용어의 다른 말)도 통과했습니다.
- 수: 페이지의 수는 build.py가 자료에서 채우고, test_page.py가 이름 붙은 수 78개를 확인합니다. 지식 베이스 쪽의 수는 따로 다시 세었습니다. 223쪽, 413,341자, sitemap.xml의 lastmod 2026-05-16, 받은 때 11:11과 11:14, 출처 줄 189쪽, 그 가운데 ros2-copilot-skills 165쪽, 의문 96쪽 122개, 링크 97개(장 페이지 12개, 절 56곳, 지식 베이스 86쪽, 차이를 적은 링크 33개), 읽기 지도 11개(day2는 비어 있음)입니다. 장애물 층의 두 설정 이름(obstacle_range, raytrace_range)이 method.html이 든 두 쪽에 있는 것도 보았습니다.
- 빌드: build.py의 마지막 줄은 "OK: 186 terms in 12 families, 97 links from 56 sections, 11 reading lists, 223 KB pages listed, 524,181 bytes"이고, test_page.py는 "ALL CHECKS PASSED"입니다. 배치는 바뀌지 않아 headless Edge로 다시 보지 않았습니다.

### 4.6 `sources.md`

- "글은 ROS 2 Jazzy를 기준으로 씁니다"를 3절의 수로 바꾸었습니다.
- 첫 쪽의 글 짜임 설명을 우리 말로 줄이고, 출처 줄 189쪽과 Corroborating References 175쪽을 적었습니다.
- 다루는 도구가 나오는 쪽의 수(Nav2 117, Gazebo 22, ros2_control 11, micro-ROS 4)를 적었습니다.
- 태그 용어집의 묶음 여섯이 용어 기준의 아홉이 된 까닭과, 기준 밖의 태그 233가지를 적었습니다.
- 출처 줄의 나머지 링크(source_more), 의문의 새 수, 용어 기준의 새 수(186, 171, 15), Tags 쪽을 다시 받은 결과, admin/feedback의 관리자 전용(Moderator-only)을 적었습니다.
- 용어 기준과 링크 지도의 수는 check:ours가 고치는 중이어서 바뀔 수 있다고 적었습니다.
- 「읽은 범위와 대조」 표에 이 단계의 두 줄을 더했습니다.

## 5. 남은 것

이 단계가 고치지 않은 것입니다.

1. `terms.json`(check:ours가 맡음): ROS 2의 비고는 "지식 베이스는 ROS 2 Jazzy를" 쓴다고, Jazzy의 비고는 "지식 베이스의 글은 Jazzy를 기준으로 씁니다"라고 적습니다. 지식 베이스는 판을 정해 두지 않았고, 본문에 Jazzy가 나오는 쪽은 31쪽입니다.
2. `terms.json`: 지식 베이스 글로 가는 링크 네 곳은 그 용어가 글에 글자 그대로 나오지 않습니다. durability의 navigation/nav2-static-layer-and-map-ingestion/(쪽은 transient-local을 씀), global planner와 path planning의 navigation/nav2-planner-selection-guide/, path planning의 navigation/navfn-planner-basics-and-when-to-use-it/입니다. 뜻은 이어지므로 둘지 바꿀지는 check:ours가 정합니다.
3. `links.json`(check:ours가 맡음): ch4의 절 s17에서 devops/physics-tuning-in-gazebo/로 가는 까닭은 쪽의 요점 두 개(접촉, 마찰, 관성, 시간 간격이 서로 얽힌다, 솔버를 탓하기 전에 관성과 충돌 모양을 다시 본다)를 거의 그대로 옮겼습니다. 영어 꼴도 쪽과 다릅니다. 쪽은 step timing과 collision shapes로 쓰고, 까닭은 timestep과 collision geometry로 씁니다.
4. `README.md`(이 단계의 범위 밖): 6행은 points_ko가 원문의 요점 목록을 거의 그대로 옮긴 한국어라고 적습니다. 이 단계가 200개 기록의 요점을 우리 말로 다시 썼으므로 그 설명을 고칠 차례입니다. 페이지에 쓰지 않는다는 점은 그대로입니다.
5. 기록의 낱말: 페이지에 나오지 않는 칸(요점, 요약의 뒷문장, 의문, 풀이)에 코스트맵이 51번, 컨트롤러가 24번 남아 있습니다. 용어 기준은 비용 지도와 제어기입니다. 페이지에 나오는 한 줄 요약은 빌드의 검사를 통과합니다.
6. jazzy_ko가 고르지 않습니다. Jazzy 문서로 링크만 하는 쪽 가운데 셋(hardware/diff-drive-base-control-with-ros2-control-and-arduino/, navigation/custom-bt-action-nodes-in-python/, navigation/imu-driver-configuration/)은 jazzy_ko에 그 링크를 적었습니다. perception/camera-calibration-for-ros2/ 같은 다른 쪽은 비워 두었습니다. 페이지는 이 칸을 쓰지 않으므로 두었습니다.
7. 기록에 새 칸 source_more를 더했습니다. `workflow/hbkb.js`의 기록 규칙에는 source(label, url)만 있습니다. 규칙에 더할지는 주 세션이 정합니다.
8. terms.html은 「여섯」과 「넷」을 글로 적었습니다. 태그 용어집에서 온 묶음의 수가 바뀌면 이 문장도 다시 봅니다.
9. GitHub 저장소 정보(만든 날 2026-05-01, 마지막 push 2026-05-16, 라이선스 파일 없음)는 주 세션이 읽은 값입니다. 이 단계는 다시 읽지 않았습니다.
10. 지식 베이스의 주장을 Nav2와 ROS 2의 문서로 확인하지 않았습니다(예: obstacle_range와 raytrace_range). 원 출처와 뒷받침 자료도 읽지 않았습니다.
11. 고치기 전의 기록과 묶음별 메모는 이 단계의 임시 폴더에만 있습니다. 기록 파일은 git에 들어 있지 않아서, 고치기 전 판은 그 폴더가 지워지면 남지 않습니다.
