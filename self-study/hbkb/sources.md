# HB Robotics Knowledge Base 출처 기록

2026-12-10에 처음 적었습니다(실행 hbkb의 단계 kb:page). 같은 날 검사 단계(check:kb)가 실제로 한 일과 견주어 고치고 더했습니다. 이 기록에서 「이 단계」는 kb:page를 가리킵니다. 로봇 수업 자습서가 용어 기준과 참고 자료로 쓰는 바깥 사이트 하나의 기록입니다. 학습자의 요청(2026-12-10 오전)은 "용어 기준 및 참고 자료 사이트 추가 https://wimblerobotics.github.io/"였습니다. 자습서 사이트에는 조직 밖에서 초대된 사람도 들어오고, 학습자는 같은 메시지에서 그들도 사이트를 보아도 된다고 답했습니다. 그래서 지식 베이스의 글은 옮겨 싣지 않습니다(3절).

## 1. 무엇인가

- 주소는 https://wimblerobotics.github.io/ 이고 이름은 HB Robotics Knowledge Base입니다. MkDocs Material로 만든 정적 사이트입니다. 쪽마다 head의 generator 메타가 mkdocs-1.6.1, mkdocs-material-9.7.6입니다.
- 첫 쪽의 첫 문장은 이 사이트를 "A canonical collection of short, practical articles for robot builders using ROS 2"라고 소개합니다. 이 기록과 사이트 페이지가 옮기는 지식 베이스의 설명은 이 한 구절뿐입니다.
- 첫 쪽은 글의 짜임도 밝힙니다. 우리 말로 줄이면, 글은 원 출처 하나를 요약하고 태그와 링크로 이웃 글과 이어집니다. 실제로는 글 181쪽과 입구 글 8쪽, 모두 189쪽의 첫머리에 출처 줄(Source)이 있습니다(4절). 글 181쪽 가운데 175쪽은 끝에 뒷받침 자료(Corroborating References)를 적습니다(검사 단계가 센 수).
- 사이트 전체의 ROS 2 배포판(distribution)을 정해 두는 문장은 없습니다. 판을 밝히는 곳에서는 Jazzy를 씁니다. 링크 주소를 빼고 본문에 Jazzy가 나오는 쪽은 31쪽이고, 링크 주소까지 세면 99쪽입니다. Humble, Iron, Kilted 같은 다른 배포판의 이름은 나오지 않습니다. rolling이라는 낱말은 세 쪽에 나오지만 배포판 이름으로 쓴 곳은 없습니다. 두 쪽(hardware/rtk-base-stations-for-outdoor-robots/, navigation/gps-rtk-and-outdoor-navigation-in-ros2/)은 robot_localization의 GPS 문서로 링크하는데, 그 주소는 ROS 1 Noetic 판입니다. 이 수는 검사 단계(check:kb)가 223쪽의 글 사본을 스크립트로 세어 얻었습니다.
- 다루는 로봇은 주로 바퀴로 다니는 이동 로봇입니다. Nav2가 117쪽, Gazebo가 22쪽, ros2_control이 11쪽, micro-ROS가 4쪽에 나옵니다. manipulator, robot arm, MoveIt 가운데 하나라도 나오는 쪽은 한 쪽뿐입니다. 수업은 ROS 2 Lyrical(수업 컨테이너 python-book-ros:lyrical), MuJoCo, SO-101 팔을 씁니다.
- sitemap.xml에 223쪽이 있습니다. 묶음별로 Navigation 91, Hardware 26, Software 23, DevOps 22, Notes 21(입구 쪽 Solve a Problem 포함), Perception 15, Foundations 12, Demos 7쪽이고, 첫 쪽, Contributing, Tag Glossary, Article Template, Tags, admin/feedback이 한 쪽씩입니다.
- 읽은 단계들이 쪽을 다섯 종류로 나누었습니다. 글 181쪽, 입구 글 10쪽(첫 쪽, 노트의 입구 쪽, 묶음 안의 글들을 안내하는 입구 글 8쪽), 문제에서 출발하는 노트 20쪽, 사이트 구성을 견주어 보는 시연 7쪽, 사이트를 꾸리는 쪽 5쪽(Contributing, Article Template, Tag Glossary, Tags, admin/feedback)입니다.
- Tag Glossary는 태그를 고르는 통제 어휘(controlled vocabulary)입니다. 여섯 묶음(Platform and Distribution, Major Technical Areas, Nav2 and Autonomy, Robot Modeling and State Estimation, Sensors and Perception Products, Operations and Tooling)에 태그 45개를 두고, 비슷한 말 사이의 고를 꼴을 적습니다. 223쪽에 실제로 붙은 태그는 278가지입니다. 기준 태그 45개는 모두 쓰였고, 나머지 233가지는 기준 태그 밖에 있습니다. 용어 기준의 묶음 아홉은 이 여섯 묶음에서 나왔습니다. 주요 기술 영역(Major Technical Areas)을 넷으로 나누어 여섯이 아홉이 되었습니다(`terms.json`).

## 2. 누가 꾸리나

- 첫 쪽의 About This Site는 이 사이트를 HB Robotics의 공개 기준 자료라고 소개합니다. 쪽마다 head의 author 메타는 HB Robotics입니다.
- 저장소는 GitHub의 wimblerobotics/wimblerobotics.github.io입니다. Contributing 쪽이 이 저장소를 포크해 끌어오기 요청(pull request)을 내라고 안내합니다.
- HB Robotics가 어떤 모임인지, 글을 누가 쓰는지는 사이트에 더 적혀 있지 않습니다. 저장소의 README와 커밋 기록은 이 기록을 쓰며 읽지 않았습니다.

## 3. 저장소와 라이선스

- 주 세션이 2026-12-10 오전에 GitHub API로 읽은 값입니다. 저장소를 만든 날은 2026-05-01, 마지막 push는 2026-05-16, 설명은 "For ROS2 Knowledge"이고, 라이선스 파일이 없습니다. 이 단계(kb:page)와 검사 단계(check:kb)는 GitHub를 다시 읽지 않았습니다.
- sitemap.xml의 223쪽은 모두 lastmod가 2026-05-16입니다. 마지막 push와 같은 날입니다.
- 사이트의 꼬리말에도 저작권이나 라이선스 문구가 없습니다. 꼬리말은 Material for MkDocs로 만들었다는 한 줄뿐입니다.
- 라이선스가 없으므로 글을 옮겨 싣거나 번역해 실을 권리를 받지 않은 것으로 봅니다. 그래서 자습서의 페이지에는 네 가지만 둡니다. 우리가 쓴 한국어 요약, 지식 베이스의 글 제목과 용어와 태그, 낱말 자체가 중요한 곳의 아주 짧은 따옴표 인용, 링크입니다. 글이나 문단은 번역하지 않습니다.
- 받은 사본 `hbkb/web/`은 git에 넣지 않습니다(`self-study/.gitignore`). 저장소에 넣는 것은 글이 없는 쪽 목록 `kb_pages.json`, 읽은 단계들의 요약 `digest/*.json`, 용어 기준 `terms.json`과 `terms.md`, 링크 지도 `links.json`과 `links.md`, 페이지 빌드입니다.

## 4. 글이 가리키는 원 출처

- 출처 한 줄이 있는 쪽은 189쪽입니다(글 181쪽과 입구 글 8쪽). 노트 20쪽, 노트의 입구 쪽, 첫 쪽, 시연 7쪽, 사이트를 꾸리는 쪽 5쪽, 모두 34쪽에는 출처 줄이 없습니다.
- 189쪽 가운데 165쪽의 출처가 wimblerobotics/ros2-copilot-skills 저장소이고, 10쪽이 wimblerobotics/Robotics_Book입니다. 나머지 14쪽은 docs.ros.org 3쪽, slgrobotics/robots_bringup 2쪽, ethz-asl/kalibr 2쪽, docs.nav2.org, slgrobotics/diffdrive_arduino, control.ros.org, slgrobotics/Esp32_RTK_BaseStation, ros/diagnostics, foxglove.dev, ros2/ros2_tracing 한 쪽씩입니다(`digest/*.json`의 source). 검사 단계(check:kb)가 다시 세어 같았습니다.
- 출처 줄에 링크가 둘 이상인 쪽이 6쪽입니다. 위의 수는 첫 링크로 센 것입니다. 나머지 링크 7개는 검사 단계가 `digest/*.json`의 source_more에 적었습니다. docs.ros.org 2개, docs.nav2.org, control.ros.org, design.ros2.org, SteveMacenski/slam_toolbox, slgrobotics/robots_bringup 한 개씩입니다.
- 이 원 출처들과 뒷받침 자료는 읽지 않았습니다. 지식 베이스의 글이 원 출처를 바르게 요약했는지는 모릅니다.

## 5. 받은 방법

- 2026-12-10 오전에 주 세션이 `tools/fetch_kb.py`로 받았습니다. sitemap.xml과 사이트의 검색 색인(search_index.json)이 11:11, 223쪽의 HTML과 글 사본과 `inventory.json`이 11:14에 저장되었습니다. 받은 글은 223쪽, 413,341자입니다(`web/fetch.log`의 마지막 줄).
- 쪽마다 `web/html/<경로>/index.html`(받은 그대로)과 `web/text/<이름>.md`(글 본문을 옮긴 글, 머리에 주소와 제목과 태그와 글자 수)가 있습니다.
- 2026-12-10 12:50에 이 단계가 sitemap.xml을 다시 받아 사본과 견주었습니다. 줄 끝(사본은 CRLF, 다시 받은 것은 LF)만 다르고 내용은 같습니다.

## 6. 읽은 방법

네 단계가 223쪽을 나누어 모두 끝까지 읽었습니다. 단계마다 글 사본의 모든 줄을 읽었고, 받은 HTML의 article 요소를 스크립트로 살펴 글 사본에 빠진 것이 없는지 보았습니다. 단계마다 본 것은 아래 표에 있습니다. 읽은 결과는 쪽마다 우리 한국어 요약(summary_ko), 요점, 용어, Jazzy에만 맞는 점, 수업과 이어지는 절, 의문(doubts)으로 `digest/<단계>.json`에 있습니다. 읽은 단계들이 적은 의문은 91쪽에 113개였습니다. 검사 단계(check:kb)가 18쪽에서 의문을 고쳐 쓰거나 더해, 지금은 96쪽에 122개입니다.

| 단계 | 맡은 쪽 | 쪽 | 글자 | 다 읽음 | 적어 둔 것 |
| --- | --- | --- | --- | --- | --- |
| read:nav-a | Navigation 가운데 경로가 navigation/nav2-c 앞에 오는 쪽 | 45 | 82,781 | 45 | 목록만 있고 표, 코드, 주의 상자, 접는 상자가 없음. 빠진 낱말 없음 |
| read:nav-b | Navigation의 나머지 46쪽과 Foundations 12쪽 | 58 | 107,713 | 58 | 두 쪽(ros2-core-communication-and-execution, nav2-costmap-architecture-and-plugin-order)은 HTML과 낱말을 하나씩 견줌. 다른 쪽은 표와 주의 상자와 접는 상자가 없음 |
| read:hw | Hardware 26쪽, Notes 21쪽, Perception 15쪽 | 62 | 106,238 | 62 | 표, 코드, 주의 상자, 접는 상자가 없음. 빠진 낱말과 링크 없음 |
| read:sw | Software 23쪽, DevOps 22쪽, Demos 7쪽, 첫 쪽, Contributing, Tag Glossary, Article Template, Tags, admin/feedback | 58 | 116,609 | 58 | 코드 블록은 세 쪽(Article Template, Contributing, quartz-after-style-slice)에만 있음. Tags와 admin/feedback은 HTML도 읽음 |
| 합계 | | 223 | 413,341 | 223 | |

같은 날 검사 단계(check:kb)가 223쪽을 모두 쪽의 기록과 나란히 다시 읽었습니다. 쪽이 말하지 않거나 다르게 말하는 요약과 요점, 쪽이 쓰지 않는 꼴의 용어, 출처 줄과 다른 출처, 쪽이 뒷받침하지 않는 Jazzy 항목, 원문 문장을 거의 그대로 옮긴 요약을 고쳤습니다. 기록 223개 가운데 218개가 바뀌었습니다. 무엇을 어떻게 보았고 무엇을 고쳤는지는 `check/kb.md`에 있습니다.

## 7. 이 자료로 만든 것

- `terms.json`, `terms.md`(단계 kb:terms, `tools/make_terms.py`): 용어 기준. 묶음 12개(태그 용어집에서 9개, 태그 용어집에 묶음이 없어 우리가 만든 3개), 용어 186개입니다. 171개는 우리 페이지가 쓰는 절을 적었고, 15개는 우리 페이지가 아직 쓰지 않는 지식 베이스의 핵심 용어입니다.
- `links.json`, `links.md`(단계 kb:map): 우리 장 페이지 12개의 절 56곳에서 지식 베이스 86쪽으로 가는 링크 97개와, 장마다의 읽을 차례입니다. 단계 kb:map은 짝마다 우리 절을 노트에서 읽고 지식 베이스 글을 사본에서 끝까지 읽은 뒤 정했습니다.
- 위 두 항목의 수는 2026-12-10 14시에 검사 단계(check:kb)가 센 것입니다. 같은 때 검사 단계 check:ours가 두 파일을 고치고 있어서 바뀔 수 있습니다.
- `page/`와 `out/hbkb.html`(단계 kb:page): 사이트 묶음 참고 자료의 페이지 hbkb입니다. 검사 단계(check:kb)가 한 줄 요약(`page/content/lines.json`)과 본문 네 곳(intro, method, all, terms)을 고쳤습니다.

## 8. 읽지 못한 것과 하지 않은 것

- Tags 쪽: 받은 HTML에 태그 목록이 없습니다. 2026-12-10에 다시 받은 실제 쪽도 사본과 바이트가 같았습니다(read:sw). 검사 단계(check:kb)도 같은 날 다시 받아 40,082바이트가 같음을 보았습니다. 태그는 쪽마다의 태그 줄과 Tag Glossary로 대신 보았습니다.
- admin/feedback 쪽: 본문은 제목과 빈 자리표시뿐이고 내용은 스크립트가 그립니다. HTML 주석에 따르면 관리자 전용(Moderator-only) 쪽이고 주 메뉴에는 걸려 있지 않습니다. 그 스크립트는 돌리지 않았습니다.
- 원 출처와 뒷받침 자료(4절)는 읽지 않았습니다.
- 지식 베이스의 주장을 Nav2와 ROS 2의 문서로 다시 확인하지 않았습니다. 읽은 단계들이 의문을 적어 두었고, 그 가운데 둘은 링크를 고를 때 따로 보았습니다. navigation/nav2-costmap-architecture-and-plugin-order/와 navigation/nav2-obstacle-layer-marking-and-clearing/가 장애물 층의 설정 이름을 obstacle_range와 raytrace_range로 적는다는 의문입니다. 읽은 단계는 이것이 ROS 1의 costmap_2d가 쓰던 이름이고 Nav2의 이름은 obstacle_max_range와 raytrace_max_range라고 적었지만, 이 단계도 Nav2 문서로 확인하지는 않았습니다. 검사 단계(check:kb)는 두 쪽에 이 이름이 있음을 다시 보았고, Nav2 문서는 읽지 않았습니다. 앞의 쪽은 비용 지도 필터를 plugins 목록에 넣는다는 의문도 있습니다. 우리 페이지의 문장은 이 이름들을 옮기지 않습니다.
- 지식 베이스에는 한국어가 없습니다. 한국어 용어는 수업의 말(원고와 교안)을 따릅니다.

## 읽은 범위와 대조 (2026-12-10)

| 번호 | 자료 | 읽은 범위 | 대조한 방법과 결과 |
| --- | --- | --- | --- |
| 1 | sitemap.xml | 223개 주소 전부 | 11:11에 받았습니다. 12:50에 다시 받아 견주었고 줄 끝만 다릅니다. lastmod는 모두 2026-05-16입니다 |
| 2 | 223쪽의 글 사본(`web/text`) | 모든 쪽의 모든 줄 | 네 단계가 나누어 읽었습니다(6절의 표). 받은 HTML의 article을 스크립트로 살펴 글 사본에 빠진 것이 없음을 보았습니다. read:nav-b는 두 쪽만 낱말까지 견주었습니다 |
| 3 | 첫 쪽(https://wimblerobotics.github.io/) | 글 전체(7,519자)와 head의 메타, 꼬리말 | 이 단계가 다시 읽었습니다. 1절과 2절의 소개, author 메타, 라이선스 문구가 없다는 점을 여기서 확인했습니다 |
| 4 | Contributing | 글 전체(7,411자) | read:sw가 읽었습니다. 이 단계는 저장소 이름이 적힌 줄을 다시 확인했습니다 |
| 5 | Tag Glossary | 글 전체(2,850자) | read:sw가 읽고 이 단계가 다시 읽었습니다. 여섯 묶음의 태그 45개를 세었습니다 |
| 6 | Tags, admin/feedback | 글과 HTML 전체 | 태그 목록과 대시보드 내용이 받은 쪽에 없습니다(8절). 검사 단계가 Tags 쪽을 다시 받아 사본과 바이트가 같음을 보았습니다 |
| 7 | GitHub 저장소 정보 | 만든 날, 마지막 push, 설명, 라이선스 파일 | 주 세션이 2026-12-10 오전에 GitHub API로 읽었습니다. 이 단계와 검사 단계는 다시 읽지 않았습니다 |
| 8 | 189쪽의 원 출처와 뒷받침 자료 | 읽지 않음 | 출처의 주소만 `digest/*.json`에서 세었습니다 |
| 9 | 223쪽의 글 사본과 기록(`digest/*.json`) | 모든 쪽 | 검사 단계(check:kb)가 쪽마다 기록과 나란히 다시 읽고 고쳤습니다. 용어의 꼴은 스크립트로 지식 베이스 전체와 견주었습니다(`check/kb.md`) |
| 10 | 실제 사이트 10쪽 | HTTP 머리 | 검사 단계가 14:13에 우리 페이지의 링크 10개를 curl -sI로 열었고 모두 200이었습니다 |

## 로보틱스 로드맵 (2026-12-23에 더한 참고 사이트)

- 학습자의 말(2026-12-23 14시 25분쯤, PC의 Hermes가 전함): "용어 참고 사이트 추가: https://github.com/woolimi/robotics-roadmap". 용어를 정하는 순서는 학습자의 결정(2026-12-15), `terms.json`의 기준, 로드맵(참고)으로 읽었습니다. 정한 용어를 로드맵에 맞춰 바꾸지 않았습니다.
- 저장소를 받아 읽었습니다(커밋 5dc3c08, 2026-11-27). 강의 폴더는 58개이고 README에는 57개라고 적혀 있습니다. 강의의 글과 그림은 CC BY-NC-SA 4.0(`lessons/LICENSE.md`), 사이트 코드는 MIT(`LICENSE`)입니다.
- 용어 규칙은 `CONTRIBUTING.md`에 있습니다. 전문 용어는 영어 원어로 쓰고, 처음 정의하는 용어를 굵은 글씨로 보입니다.
- 읽은 범위: 58개 강의의 제목과 요약을 모두 읽었습니다. 우리 용어 187개가 나오는 곳을 스크립트로 찾고, 짝지은 93개는 그 강의에서 용어를 풀어 주는 문장을 읽어 뜻이 우리 표와 같은지 보았습니다. 이름만 같고 뜻이 다른 것은 뺐습니다(예: distribution, workspace, encoder, replay). 강의의 본문 전체는 읽지 않았고, 내용이 맞는지는 확인하지 않았습니다.
- 강의로 바로 가는 주소는 `https://woolimi.github.io/robotics-roadmap/#/p/<강의 id>`입니다. 사이트 코드(`site/src/App.tsx`)가 이 꼴로 주소를 만듭니다.
