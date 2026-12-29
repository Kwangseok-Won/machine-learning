# hbkb 상태: HB Robotics Knowledge Base (용어 기준과 참고 자료)

갱신 2026-12-10 (메인 세션, 판 44 뒤). 처음 쓴 것은 단계 site:publish입니다. 실행 hbkb(`workflow/hbkb.js`)는 여섯 물결로 돕니다. 읽기(read:nav-a, read:nav-b, read:hw, read:sw), 기준(kb:terms, kb:map), 페이지(kb:page), 검사(check:kb, check:ours), 넣기(site:join), 게시(site:publish)입니다. 여섯 물결이 모두 끝났습니다. site:publish가 2026-12-10 15:00에 사이트 판 43(`1796882440-d1d2`)으로 게시했습니다. 커밋은 주 세션이 합니다. 뒤 단계는 아래에 절을 더합니다.

학습자의 요청(2026-12-10 오전)은 "용어 기준 및 참고 자료 사이트 추가 https://wimblerobotics.github.io/"입니다. 폴더의 파일과 명령은 `README.md`, 출처 기록은 `sources.md`에 있습니다.

## 읽기 (read:nav-a, read:nav-b, read:hw, read:sw)

- 2026-12-10 11:32부터 11:35까지 끝났습니다. 결과는 `digest/*.json` 네 개입니다.
- 223쪽을 모두 끝까지 읽었습니다(`read` 표의 complete가 모든 쪽에서 참). nav-a 45쪽 82,781자, nav-b 58쪽 107,713자, hw 62쪽 106,238자, sw 58쪽 116,609자입니다.
- 읽은 단계들이 적은 의문은 91쪽에 113개입니다. 이 의문을 Nav2와 ROS 2의 문서로 확인하지는 않았습니다.
- 진행 기록은 `workflow/progress/hbkb/read-*.md`에 있습니다.

## 용어 기준 (kb:terms)

- 2026-12-10 12:43에 끝났습니다. 결과는 `terms.json`, `terms.md`, `tools/make_terms.py`입니다.
- 규칙 7개, 묶음 12개(태그 용어집의 묶음 9개, 우리가 만든 묶음 3개), 용어 182개입니다. 우리 페이지가 쓰는 용어가 166개, 아직 쓰지 않는 KB의 핵심 용어가 16개, 「다른 말」이 있는 용어가 12개입니다. 우리 페이지에 나오지 않는 KB 용어 439개는 표에 넣지 않았습니다.
- 우리 원본에서 기준과 다르게 쓴 곳 21곳 가운데 19곳을 고쳤습니다. 고치지 않은 두 곳(6장 `notes.md` 1105줄의 제목, 6장 `build.py` 246줄의 라벨)과 그 까닭은 `terms.json`의 `deviations`에 있습니다. 5장, 6장, 11장 페이지를 다시 만들어 헤드리스 Edge로 보았습니다. 자세한 기록은 `workflow/progress/hbkb/kb-terms.md`에 있습니다.
- 이 절의 수는 kb:terms가 끝났을 때의 수입니다. check:ours 뒤의 수는 용어 186개(우리 페이지가 쓰는 용어 171개, 아직 쓰지 않는 용어 15개)이고, 고친 곳은 21곳 가운데 18곳입니다(아래 "검사 (check:ours)").

## 링크 (kb:map)

- 2026-12-10 12:05에 끝났습니다. 결과는 `links.json`과 `links.md`입니다.
- 링크 97개가 페이지 12개의 절 56곳에서 KB 86쪽으로 갑니다. 33개에는 우리 환경과 다른 점을 적은 비고가 있습니다. 장별 읽기 목록은 11개이고, 3장(`day2`)은 맞는 KB 글이 없어 까닭과 함께 비웠습니다.
- 만든 스크립트(`build_links.py`, `check_links.py`)는 그 단계의 임시 폴더에만 있습니다.

## 페이지 (kb:page)

2026-12-10 12:44부터 13:17까지입니다.

- `sources.md`: 출처 기록입니다. KB가 무엇이고 누가 꾸리는지, 저장소와 라이선스, 글이 가리키는 원 출처, 받은 방법과 읽은 방법, 읽지 못한 것, 그리고 읽은 범위와 대조의 표가 있습니다.
- `out/hbkb.html`: 515,916바이트, SHA-256 앞 12자 `0bfba41d0aa2`입니다. 완결된 HTML 한 파일이고, 밖에서 받는 것은 글꼴(Google Fonts)뿐입니다.
- 절은 다섯입니다. 들어가며, 용어 기준(규칙 7개, 묶음별 표 12개, 기준과 다르게 쓴 곳 21곳을 접은 상자), 장별 읽기 지도(장 12개: 읽기 목록 11개와 3장의 까닭, 장마다 「바깥 참고」 상자 수와 링크 수, 상자별 KB 글), HB 글 모두 보기(일곱 묶음의 210쪽과 끝의 목록 13쪽), 읽은 방법입니다.
- 「HB 글 모두 보기」의 쪽마다 제목 링크, 한 줄 요약, 태그, 그 쪽을 가리키는 우리 절과 읽기 지도와 용어가 있습니다. 한 줄 요약은 `digest`의 `summary_ko` 첫 문장이고, 21쪽은 `page/content/lines.json`의 문장으로 바꾸었습니다(용어 기준의 한국어, 받은 쪽의 사실). `points_ko`는 쓰지 않았습니다.
- 링크는 KB로 815개(223쪽 모두), 우리 절로 432개(주소 120곳), 같은 페이지 안으로 559개입니다. 우리 절의 링크는 페이지 주소(사이트 주소 뒤 `#<key>/<anchor>`, 아티팩트가 따로 있는 페이지는 그 주소 뒤 `#<anchor>`)로 적었고, `site/build_site.py`가 사이트 안 링크로 바꿉니다.
- 수 85곳(이름 78개)을 `data-count`로 표시했습니다. `page/test_page.py`가 데이터에서 따로 세어 견줍니다.

검사(2026-12-10):

| 검사 | 결과 |
| --- | --- |
| `page/build.py` | OK: 182 terms in 12 families, 97 links from 56 sections, 11 reading lists, 223 KB pages listed, 515,916 bytes |
| `page/test_page.py` | ALL CHECKS PASSED. 작은 고장 12가지(수 하나, 표의 줄, KB 경로, 새 탭, 느낌표, 겹친 id, 우리 앵커, KB 쪽 하나, 읽기 순서, 읽은 단계 표의 수, 「아직 안 씀」 표시, 채우지 않은 표시)를 넣은 사본을 모두 잡았습니다(임시 스크립트) |
| ruff (`--ignore E501`) | `build.py`, `test_page.py` 모두 통과 |
| 헤드리스 Edge, 완결 문서 그대로(임시 스크립트) | 1280과 400 px, 밝은 화면과 어두운 화면 모두 콘솔 오류 없음, 가로 스크롤 없음, 넘치는 칸 없음, 가장 작은 글자 12 px. 400 px에서 용어 표와 읽은 단계 표는 카드로 바뀝니다. 스크린숏 16장을 읽었습니다 |
| `robotics/ch4/page/check_page.js` | 같은 네 경우 모두 오류 없음, 넓은 요소 없음 |
| sitemap.xml 다시 받기(12:50) | 받은 사본과 줄 끝(CRLF와 LF)만 다릅니다. lastmod는 모두 2026-05-16입니다 |

Edge 화면을 보고 고친 것: 날짜가 하이픈에서 줄이 바뀌던 것(날짜를 한 줄로 묶음), 11 px이던 작은 표시(12 px로), 400 px에서 옆으로 잘리던 읽은 단계 표(카드로).

## 검사 (check:kb)

2026-12-10 13:19부터 14:24까지입니다. 기록 전문은 `check/kb.md`에 있습니다.

- 223쪽을 묶음 14개로 나누어 모두 다시 끝까지 읽고, 쪽마다 기록(`digest/*.json`)과 나란히 견주었습니다. 기록 223개 가운데 218개를 고쳤습니다. 빠지거나 겹친 기록은 없었습니다.
- 가장 많이 고친 것은 원문을 거의 그대로 옮긴 글입니다. 요점(`points_ko`)은 200개 기록에서 우리 말로 다시 썼고, 요약(`summary_ko`)은 118개 기록에서 고쳤습니다.
- 쪽이 말하지 않거나 다르게 말하는 문장, 쪽이 쓰지 않는 용어의 꼴(66개를 빼고 8개의 대소문자를 고침), 출처 줄의 나머지 링크(새 칸 `source_more`, 6개 기록에 링크 7개), `jazzy_ko` 5개를 고쳤습니다. 의문은 91쪽 113개에서 96쪽 122개가 되었습니다.
- 페이지: `page/content/lines.json`의 한 줄 요약 13줄을 새로 쓰거나 고쳐 22줄이 되었고, 기록의 첫 문장 다섯과 본문 네 파일(intro, method, all, terms)의 문장 아홉을 고쳤습니다. 들어가며는 이제 지식 베이스가 사이트 전체의 배포판을 정해 두지 않았다고 적습니다. 본문에 Jazzy가 나오는 쪽은 31쪽, 링크 주소까지 세면 99쪽이고, 다른 ROS 2 배포판 이름은 없습니다.
- `sources.md`를 실제로 한 일과 견주어 고쳤습니다.
- 검사: `page/build.py` OK(186 terms, 524,181 bytes), `page/test_page.py` ALL CHECKS PASSED, 페이지의 지식 베이스 링크 827개(서로 다른 쪽 223개)가 모두 `kb_pages.json`에 있음, 14:13에 링크 10개를 열어 모두 HTTP 200, Tags 쪽을 다시 받아 사본과 바이트가 같음. 배치가 바뀌지 않아 헤드리스 Edge는 돌리지 않았습니다.
- 고치기 전의 기록과 묶음별 메모는 그 단계의 임시 폴더에만 있습니다.

## 검사 (check:ours)

2026-12-10 13:19부터 13:56까지입니다. 기록 전문은 `check/ours.md`에 있습니다.

- kb:terms가 우리 원본을 고친 19곳을 모두 다시 보았습니다. 시험 대비 190번 풀이(`midterm/content/q181-210.md` 532줄)는 원고 1.7절의 목록 "비상 정지(E-stop)"를 옮긴 곳이라서 E-stop으로 되돌렸습니다(규칙 7). 나머지 18곳은 맞습니다. 다시 빌드한 페이지는 바이트까지 같고, 앵커 id는 HEAD와 같습니다.
- 직접 찾은 다른 꼴 131개 가운데 새로 고칠 곳은 없었습니다. 모두 제목, 이름, 교안 상자, 화면 이름, 코드 출력, 명령 이름이었습니다.
- 용어 표: 용어 17개를 고쳤습니다. 한국어 여섯(optical frame 광학 좌표, behavior tree 행동 트리, planner server 계획기 서버, recovery 복구, robot description 로봇 설명, joint trajectory controller 궤적 제어기), 비고 아홉, 뜻풀이 다섯입니다. 양쪽이 다 쓰는 용어 넷(pose, transform, trajectory, obstacle)을 더해 186개가 되었습니다. 모두 생성기 `tools/make_terms.py`를 고치고 다시 돌려 반영했습니다.
- 연결표: 링크 97개와 읽을 차례 11개를 양쪽 모두 다시 읽었습니다(KB 글 95개, 183,926자). 뺀 링크는 없습니다. 글 27곳을 고쳤습니다. 한국어를 용어 기준에 맞춘 곳(되먹임, 코스트맵, 발자국, 광학 좌표계, 컨트롤러 매니저, 화각, 다리 노드)과, KB 글보다 많이 말하던 곳입니다.
- 연결표의 생성 스크립트는 그 단계의 임시 폴더(`check-ours/build_links.py`)에만 있습니다.

## 사이트에 넣기 (site:join)

2026-12-10 오후입니다. 아무것도 게시하거나 커밋하지 않았습니다.

- 먼저 고친 것 둘(이 단계가 찾은 잘못입니다).
  - `links.json`과 `links.md`: 4장 17차시(`ch4#s17`)에서 devops/physics-tuning-in-gazebo/로 가는 까닭은 KB 글의 요점 두 개를 거의 그대로 옮긴 문장이었습니다(check:kb가 남긴 것). 우리 말의 요약 "17차시처럼 시뮬레이션의 움직임이 이상할 때 제어 코드보다 물리 모델을 먼저 의심해 볼 까닭과, 물리 설정을 무엇에 맞춰 조정할지를 짧게 정리합니다."로 바꾸었습니다. 임시 폴더의 생성 스크립트(`check-ours/build_links.py`)에는 옛 문장이 남아 있습니다.
  - `tools/make_terms.py`(그리고 다시 만든 `terms.json`, `terms.md`): ROS 2와 Jazzy의 비고가 지식 베이스가 Jazzy를 기준으로 쓴다고 적었습니다(check:kb가 남긴 것). ROS 2의 비고는 "지식 베이스가 본문에서 이름을 대는 배포판은 Jazzy뿐이고", Jazzy의 비고는 "지식 베이스는 사이트 전체의 배포판을 정해 두지 않았습니다. 본문에 배포판 이름이 나오는 31쪽은 모두 Jazzy를 적습니다."로 고쳤습니다. 생성기는 OK(186 terms, 21 deviations, 18 applied)입니다.
- 페이지를 다시 만들었습니다: `page/build.py` OK(186 terms, 97 links from 56 sections, 524,327 bytes), `page/test_page.py` ALL CHECKS PASSED.
- 사이트: 페이지 `hbkb`를 묶음 참고 자료의 `materials` 뒤에 넣었습니다(`site/pages.json`, 사이트 경로 `hbkb/index.html`, 원본 `hbkb/out/hbkb.html`을 문서 한 벌 그대로). 장 페이지 열한 개와 팀프로젝트 페이지의 절 56곳 끝에 「바깥 참고: HB Robotics Knowledge Base」 상자를 넣었습니다(`site/kb_refs.py`, 데이터는 이 폴더의 `links.json`). 같은 절에 함께 보기 상자가 있으면 그 뒤에 옵니다. 상자의 끝 줄은 이 페이지의 그 장 읽기 지도(`#m-<key>`)로 갑니다. 읽기 지도가 세는 상자 수(절마다 하나)와 사이트의 상자 수가 같습니다.
- 사이트의 검사 결과는 `site/STATE.md`의 "hbkb의 site:join" 절에 있습니다.

## 게시 (site:publish)

2026-12-10 15:00에 사이트 판 43(`1796882440-d1d2`)으로 게시했습니다. 커밋은 하지 않았습니다.

- 게시 전에 `site/out`의 바뀐 것을 모두 읽었습니다. 페이지 `hbkb`의 보이는 글 전체, 상자 56개와 링크 97개, 용어 고침, 막대의 변경입니다. 링크 2,484개가 모두 있는 KB 쪽이나 앵커로 가는 것도 스크립트로 보았습니다. site:join이 보고한 것과 다른 차이는 없었습니다.
- 파일 71개(바뀐 70개, 새 `hbkb/index.html`)를 한 번에 보냈습니다. 게시 뒤 `list_files`의 sha256 412개가 모두 `site/out`과 같고, `hbkb/index.html`, `ch5/index.html`, `index.html`을 받아 바이트까지 견주었습니다.
- 기록: `site/STATE.md`의 "판 43" 절, `robotics/published.json`의 항목 `hbkb`와 `site_version` 31개.
- 읽다가 본 작은 흠 하나: software/robot-state-publisher-and-joint-state-publisher의 한 줄 요약에 마크다운 백틱이 글자 그대로 보입니다. 원본은 `digest/sw.json`이고 이 단계의 쓰기 범위 밖이라 두었습니다.
- 실제 보기 창(claude.ai)에서는 아직 보지 않았습니다.

## 메인 세션 (2026-12-10 15:03부터)

- 게시 확인: `list_files`의 sha256 412개가 모두 `site/out`과 같았습니다.
- 뷰어 확인(`site/REVIEW.md`의 "판 43"): 막대, 용어 표, 5장과 팀프로젝트 4일차의 상자는 맞습니다. 5장 상자의 끝 줄이 이 페이지의 5장 읽기 지도보다 아래에 섰습니다. 사이트 공통 스크립트의 착지 결함이었고, 판 44(`1796895295-2613`)에서 고쳤습니다(`site/REVIEW.md`의 "판 44").
- 한 줄 요약의 백틱: `page/content/lines.json`에 software/robot-state-publisher-and-joint-state-publisher의 줄을 더했습니다(23줄). 「HB 글 모두 보기」 머리의 문장이 이 까닭도 적습니다(`content/all.html`). 판 44에 들어갔습니다.
- 연결표 생성 스크립트: check:ours의 `build_links.py`를 `tools/build_links.py`로 옮기고 site:join의 고침(`ch4#s17`의 까닭)을 넣었습니다. `links.json`에 적힌 `made`를 주면 `links.json`과 `links.md`가 바이트까지 같게 나옵니다.
- `digest/`: 문자열 칸 전체에서 60자를 넘는 영어는 슬러그 목록과 출처 URL뿐이었습니다. 요약과 요점은 check:kb가 우리 말로 다시 썼으므로 커밋합니다. `README.md`의 낡은 두 줄(요점이 원문을 옮긴 글이라는 줄, 용어 182개)도 고쳤습니다.

## 남은 일과 열린 질문

1. 학습자가 정할 한국어 변이 열두 쌍이 있습니다(`check/ours.md` 5절, `terms.json`의 `ko_variants`). 예: 시야각과 화각, 피드백과 되먹임, 액추에이터와 구동기.
2. (풀림, 2026-12-10 메인 세션) `links.json`과 `links.md`는 `tools/build_links.py`로 다시 만듭니다. `digest/`는 읽기 단계가 직접 쓴 기록이라 생성 스크립트가 없습니다. 아래는 그 전의 글입니다. `digest/`와 `links.json`, `links.md`를 다시 만드는 스크립트가 저장소에 없습니다. 연결표의 가장 새 생성 스크립트는 임시 폴더의 `check-ours/build_links.py`이고, site:join이 고친 `ch4#s17`의 까닭은 거기에 들어 있지 않습니다. 저장소에 넣는다면 그 고침도 함께 넣습니다.
3. (풀림, 2026-12-10 메인 세션: 커밋합니다) `digest/*.json`: check:kb가 요점과 요약을 우리 말로 다시 썼습니다. 페이지는 요점을 쓰지 않습니다. 기록의 보이지 않는 칸에는 코스트맵 51번, 컨트롤러 24번이 남아 있습니다. 커밋하거나 공유할지는 주 세션이 정합니다.
4. (풀림, 2026-12-10 메인 세션) `README.md` 6행은 아직 `points_ko`가 원문을 거의 옮긴 한국어라고 적고, 17행의 용어 수(182)는 186이 되었습니다. site:join의 쓰기 범위 밖이라 고치지 않았습니다.
5. `terms.json`의 지식 베이스 링크 네 곳은 그 용어가 글에 글자 그대로 나오지 않습니다(durability, global planner, path planning 둘). 뜻은 이어집니다(`check/kb.md` 5절).
6. GitHub 저장소 정보(만든 날 2026-05-01, 마지막 push 2026-05-16, 라이선스 파일 없음)는 주 세션이 2026-12-10 오전에 읽은 것이고, 뒤 단계들은 다시 읽지 않았습니다.
7. 지식 베이스의 주장을 Nav2와 ROS 2의 문서로 확인하지 않았습니다. 원 출처와 뒷받침 자료도 읽지 않았습니다.
8. 페이지는 약 524 KB이고(사이트 사본은 막대와 스크립트를 더해 약 593 KB), 높이가 1280 px에서 약 69,100 px, 400 px에서 약 128,600 px입니다(kb:page가 잰 값). 목차와 묶음 이름으로 건너뜁니다.
9. 6장 6.8절 제목과 6장 `build.py` 246줄의 실습 칸 이름은 tf 그대로입니다(`deviations`).
10. (풀림, 판 44) 한 줄 요약 하나(software/robot-state-publisher-and-joint-state-publisher)에 마크다운 백틱이 보였습니다. `digest/sw.json`은 두고 `page/content/lines.json`에 그 쪽의 줄을 따로 써서 고쳤습니다.
11. (풀림, 2026-12-10 실행 dwa의 단계 dwa:kit) `robotics/course-index/gen_data.py`의 `STUDY_PAGES`에 "hbkb": ("robotics", "hbkb", "HB 지식 베이스"), `PAGE_NOTES`에 이 페이지를 알리는 한 문단, `EXTRAS`의 `materials` 바로 뒤에 ("page", "hbkb", None)을 넣었습니다. 수업 색인(`data.json`, `course-index.html`)의 "그 밖의 자료"에 나옵니다. 사이트의 주 페이지에는 `site:join`이 `build_site.py`를 돌릴 때 들어갑니다. 아래는 그 전의 글입니다. `hbkb`는 사이트의 막대와 주 페이지의 페이지 목록에는 있지만, 수업 색인의 목록(`robotics/course-index/gen_data.py`의 `STUDY_PAGES`, `PAGE_NOTES`, `EXTRAS`)에는 아직 없습니다(site:join의 보고). 세 PDF가 목록 밖에 있어 `gen_data.py`가 멈추므로, 그 PDF를 넣는 실행 dwa의 단계 dwa:kit이 함께 넣습니다(메인 세션이 2026-12-10에 그 지시문에 더함).
12. (2026-12-10 실행 dwa의 단계 site:join, 판 45) `tools/build_links.py`와 `work/our_sections.tsv`에 페이지 `dwa`의 절을 더했고, `links.json`과 `links.md`를 같은 `made`로 다시 만들었습니다. 바깥 참고는 링크 100개, 상자 59개, 페이지 13개가 되었고, 읽기 지도에 `m-dwa`(읽을 차례 넷)가 생겼습니다. 머리글이 `dwa`를 "장 페이지 13개"에 세는 것은 말을 고칠 거리입니다.
13. (2026-12-22 실행 codex-1214의 단계 site:join) 1장과 2장 페이지(`ch1`, `ch2`)가 사이트에 들어와서 두 페이지의 링크 9개와 읽을 차례 둘을 더했습니다. 13.3절(`ch13#s18-3`)의 링크 2개와 11장 12/11 보충 12교시(`ch11#slam12-12`)의 링크 2개도 더했습니다(뒤의 둘은 단계 ch11:slam12가 골랐습니다). 이 기계에는 `web/`이 없어서 KB 글 15개를 그날 다시 받아 끝까지 읽었습니다. `tools/build_links.py`를 같은 `made`로 돌렸습니다. 바깥 참고는 링크 113개, 상자 67개, 페이지 15개이고 읽기 지도는 14개입니다. `page/content/method.html`에서 받은 사본이 학습자의 PC에 있다는 말을 사이트와 공개 저장소에 넣지 않는다는 말로 바꿨습니다. `page/build.py` OK(540,186 bytes), `page/test_page.py` ALL CHECKS PASSED.
14. (2026-12-23 클라우드 메인 세션) 학습자의 말에 따라 로보틱스 로드맵(Robotics Roadmap)을 용어의 참고 사이트로 더했습니다. 아홉째 규칙(`terms.json`, `terms.md`, `tools/make_terms.py`), `roadmap.json`, 페이지의 절 「로보틱스 로드맵」과 용어 표의 「로드맵」 링크 93개, `sources.md`의 마지막 절입니다. 순서는 학습자의 결정, 용어 기준, 로드맵(참고)입니다.
15. (2026-12-29 클라우드 세션) 용어가 우리 페이지 어디에 나오는지를 다시 셌습니다. 전에는 3장부터 13장까지의 본문과 팀프로젝트, 시험 대비 페이지만 보아서, 더한 절과 14장부터 20장에서 쓰는 말에도 「아직 안 씀」이 붙어 있었습니다. `tools/make_terms.py`의 `KEYS`에 페이지 서른둘을 적고 파일은 `site/pages.json`의 `source`에서 읽습니다. 지식 베이스를 2026-12-29에 다시 받았고(223쪽) 표의 지식 베이스 쪽 값은 하나도 바뀌지 않았습니다. 「아직 안 씀」은 14개에서 6개로 줄었습니다(overlay, remapping, micro-ROS, costmap layer, collision geometry, diagnostics).
