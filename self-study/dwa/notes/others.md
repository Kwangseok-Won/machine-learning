# 다른 자료 노트: 위키백과, Modern Robotics, WikiDocs, IEEE Xplore, ResearchGate

단계 `dwa:read`가 2026-12-10에 썼습니다.

## 영문 위키백과 "Dynamic window approach"

- 읽은 판: 판 1364437479(2026-07-16T14:35:30Z, 앞 판 1305732122, 1,567바이트). `w/api.php?action=parse&page=Dynamic_window_approach&prop=wikitext`로 위키 글을 받아 끝까지 읽었고, `action=query&prop=revisions`로 판 번호와 시각을 확인했습니다. 고정 주소: `https://en.wikipedia.org/w/index.php?title=Dynamic_window_approach&oldid=1364437479`.
- 틀: `{{Short description|Method for avoiding collisions in robots}}`, `{{primary sources|...|date=June 2012}}`, 끝에 `{{Robo-stub}}`. 분류 Robot control, 1997 in robotics.
- 본문 세 문단(요지):
  1. "the dynamic window approach is an online collision avoidance strategy for mobile robots developed by Dieter Fox, Wolfram Burgard, and Sebastian Thrun in 1997." 다른 회피 방법과 달리 로봇의 동역학에서 바로 끌어냈고, 속도와 가속도의 한계를 다루도록 설계되었다.
  2. "It consists of two main components, first generating a valid search space, and second selecting an optimal solution in the search space."
  3. "the search space is restricted to safe circular trajectories that can be reached within a short time interval and are free from collisions. The optimization goal is to select a heading and velocity that brings the robot to the goal with the maximum clearance from any obstacle."
- 참고문헌: 논문 하나(IEEE RAM 4(1) 23~33쪽, DOI 10.1109/100.580977). 외부 링크: blogspot의 의사 코드 글 하나(읽지 않음).
- 논문과 견주면: 셋째 문단의 "free from collisions"는 논문의 허용 속도(원호 위 장애물 앞에서 설 수 있음)보다 넓게 줄인 말입니다. 논문은 닿는 원호도 멈출 수 있으면 허용합니다. 틀렸다고 할 만한 곳은 없고, 문서가 짧아서 페이지에 쓸 사실은 논문에서 가져오는 것이 맞습니다.

## Modern Robotics(Lynch, Park, 2017)

- 사본: `C:/opt/hermes/work/mr/MR.pdf`(642쪽, "May 3, 2017" 공개 사전본, Hermes가 Northwestern의 공개 PDF에서 받은 것)와 그 글 `MR.txt`. 이 PC에 있던 사본이고 새로 받지 않았습니다. 정오표 `errata_v1.txt`, `errata_v2.txt`도 같은 폴더에 있습니다(Hermes가 2026-12-10에 다시 읽었다고 씀. 이 단계는 읽지 않았습니다).
- 13.3.1절 Modeling(인쇄 521~527쪽)을 끝까지 읽었습니다.
  - 13.3.1.1 유니사이클: q̇ = (φ̇, ẋ, ẏ) = (0 1; r cos φ 0; r sin φ 0)(u1, u2) (식 13.13), φ는 heading direction.
  - 13.3.1.2 차동 구동(diff-drive): 바퀴 반지름 r, 바퀴 사이 2d, 기준점은 두 바퀴 가운데(식 13.14, 13.15). 각 바퀴 속도는 [−u_max, u_max].
  - 13.3.1.3 자동차(식 13.16, 13.17).
  - 13.3.1.4 표준 단순 모형: 식 (13.18) q̇ = (φ̇, ẋ, ẏ) = (0 1; cos φ 0; sin φ 0)(v, ω). 유니사이클은 u1 = v/r, u2 = ω, 차동 구동은 u_L = (v − ωd)/r, u_R = (v + ωd)/r로 바꾸면 같은 꼴이 되고, "the only difference between the simplified unicycle, diff-drive robot, and car kinematics is the control limits on (v, ω)."
  - 그림 13.11(인쇄 527쪽, PDF 545쪽, 그림으로 봄): 가로축 v, 세로축 ω. 유니사이클은 정사각형, 차동 구동은 마름모(꼭짓점이 축 위), 자동차는 나비넥타이, 후진 없는 자동차는 그 오른쪽 반.
- 10.4.2.1절(인쇄 374~375쪽)을 읽었습니다. 그림 10.14는 같은 세 제어 집합에 점으로 나눈 명령을 찍고, 알고리즘 10.2(격자 기반 Dijkstra)는 그 명령을 짧은 시간 Δt 동안 적분해 새 마디를 만듭니다. DWA라는 말은 없습니다.
- 이 책에는 DWA나 동적 창이 나오지 않습니다(`MR.txt`에 "dynamic window" 없음).
- 페이지에 쓸 점:
  - φ̇ = ω, ẋ = v cos φ, ẏ = v sin φ(오른손 좌표계)에서 ω > 0은 반시계(왼쪽) 회전입니다. 교안 코드와 같은 부호 약속입니다.
  - 그림 13.11은 축이 교안 81쪽과 바뀌어 있습니다(가로 v, 세로 ω). 교안 83쪽과는 같습니다.
  - 차동 구동 로봇의 (v, ω) 집합은 바퀴 속도 한계 때문에 마름모입니다. 교안 코드는 v와 ω의 한계를 따로 두어 직사각형(81쪽의 큰 청록 칸)으로 단순화했습니다. 교안 21차시의 실제 차동 구동 로봇이 낼 수 있는 집합과 81쪽의 직사각형이 같지 않다는 점을 페이지가 짧게 적을 수 있습니다(교안이 틀렸다는 뜻은 아님. 예제의 단순화).

## WikiDocs 22010(로봇소프트웨어개발기사 필기) 1.3 로봇 충돌회피

- 주소 `https://wikidocs.net/475938`. 2026-12-10 WebFetch가 HTTP 403을 돌려주었습니다. 내용을 받지 못했고, 확인 화면을 넘으려 하지 않았습니다. 읽지 못한 자료입니다.
- Hermes의 `sources.md`(940e570)는 이 절이 DWA의 후보가 동적 윈도 안에 있고 v ≤ √(2 d v̇_b)로 멈출 수 있어야 한다고 쓰며, 표 2가 DWA의 한계를 "짧은 예측 구간 때문에 국소 해에 머물 수 있다"고 적는다고 전합니다. 이 단계에서 원문으로 확인하지 못했으므로 페이지에 옮기지 않습니다. 같은 한계는 논문 2절("Local approaches are easily trapped in local minima")에서 가져올 수 있습니다.

## IEEE Xplore 580977

- `https://ieeexplore.ieee.org/abstract/document/580977`. 2026-12-10 WebFetch가 HTTP 418을 돌려주었습니다(Hermes는 curl에 내용 없는 HTTP 202, headless Edge에 "Unusual Traffic Detected (Error 418)"를 받았다고 씀). 확인 화면을 넘으려 하지 않았습니다. 잡지판 본문은 구독이 필요합니다.
- 서지는 CrossRef(`api.crossref.org/works/10.1109/100.580977`)로 확인했습니다: IEEE Robotics & Automation Magazine 4권 1호, 23~33쪽, 1997년 3월, 저자 D. Fox, W. Burgard, S. Thrun, 참고문헌 16개.

## ResearchGate 3344494

- `https://www.researchgate.net/publication/3344494_The_Dynamic_Window_Approach_to_Collision_Avoidance`. 2026-12-10 WebFetch가 HTTP 403을 돌려주었습니다(Hermes는 "Access restricted"와 확인 화면을 받았다고 씀). 넘으려 하지 않았습니다.
- 같은 글은 CMU가 공개한 저자 원고로 읽었습니다(paper.md).
