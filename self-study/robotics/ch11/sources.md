# 11장 참고 자료: 학습자가 보낸 링크 (2026-12-02)

학습자가 2026-12-02에 링크 여덟 개를 보냈습니다. 그날은 교안 slampid로 11~15차시를 배운 날입니다. 1~4번은 12차시의 스캔 정합(ICP), 5번은 같은 차시의 점유 격자 지도에 쓰는 로그 오즈(log-odds), 6~8번(그날 오후에 따로 보냄)은 11차시 11.2절의 바퀴 오도메트리(odometry)를 다룹니다. 같은 날 메인 세션이 읽은 내용을 여기에 적었습니다. 원문은 옮기지 않았고 사실만 제 말로 적었습니다. 11장 노트와 페이지는 이 파일을 근거로 씁니다. 같은 페이지를 다시 받아 오지 않아도 됩니다. 두 곳은 자동으로 읽을 수 없습니다(아래 각 항목).

어디에 쓰는가: 1~5번은 12차시 절에 쓰고 그 절 끝의 "더 읽을거리"에 넣습니다. 6~8번은 11차시 절(11.2 오도메트리만으로 지도 그리기)에 쓰고 그 절 끝의 "더 읽을거리"에 넣으며, 12차시의 스캔 정합 오도메트리에서 다시 가리킵니다. 실행 스크립트의 11장 노트 단계 프롬프트는 "다섯 개"라고 적고 있지만, 그 프롬프트를 쓴 뒤에 6~8번이 왔으므로 여덟 개를 모두 씁니다.

## 1. Wikipedia: Iterative closest point

- 주소: https://en.wikipedia.org/wiki/Iterative_closest_point (2026-12-02에 읽음)
- 입력은 고정된 기준 점구름, 움직일 점구름, 처음 추측(없어도 됨), 멈춤 조건입니다. 출력은 다듬어진 강체 변환입니다.
- 단계: (1) 움직일 점마다(또는 고른 점마다) 가장 가까운 기준 점을 짝짓습니다. (2) 짝 사이 거리 제곱합을 가장 작게 하는 회전과 이동을 구합니다. 이때 점에 가중치를 주거나 이상점을 버릴 수 있습니다. (3) 그 변환을 움직일 점들에 적용합니다. (4) 짝을 새로 지으며 되풀이합니다.
- 오차: 기본은 점과 점(point-to-point) 거리입니다. 점과 면(point-to-plane) 거리를 쓰는 갈래도 널리 쓰이며, 구조가 뚜렷한 환경에서 대개 더 잘 맞는다고 적혀 있습니다.
- 빠르고 튼튼하게 만드는 갈래: 가장 가까운 점을 k-d 트리로 찾기, 거리 분포를 보고 이상점과 가림을 다루기(Zhang), 점 고르기, 가중치와 이상점 버리기, 모양이 변하는 물체를 위한 비강체 ICP.
- 쓰임: 여러 스캔을 이어 2D·3D 표면 만들기, 바퀴 오도메트리를 믿기 어려운 미끄러운 땅에서 로봇의 위치 찾기와 경로 계획, 뼈 모형 정합.
- 이 페이지가 인용한 원전:
  - P. J. Besl, N. D. McKay, "A Method for Registration of 3-D Shapes", IEEE TPAMI 14(2):239-256, 1992. doi:10.1109/34.121791
  - Y. Chen, G. Medioni, "Object modelling by registration of multiple range images", Image and Vision Computing 10(3):145-155, 1992. doi:10.1016/0262-8856(92)90066-C (점과 면 오차의 원전)
  - K. S. Arun, T. S. Huang, S. D. Blostein, "Least-square fitting of two 3-D point sets", IEEE TPAMI 9(5):698-700, 1987. doi:10.1109/TPAMI.1987.4767965
  - Z. Zhang, "Iterative point matching for registration of free-form curves and surfaces", International Journal of Computer Vision 13(2):119-152, 1994. doi:10.1007/BF01427149
  - S. Rusinkiewicz, M. Levoy, "Efficient Variants of the ICP Algorithm", Third International Conference on 3-D Digital Imaging and Modeling, 145-152, 2001. doi:10.1109/IM.2001.924423
  - F. Pomerleau, F. Colas, R. Siegwart, "A Review of Point Cloud Registration Algorithms for Mobile Robotics", Foundations and Trends in Robotics 4(1):1-104, 2015. doi:10.1561/2300000035
- 서지가 엇갈리는 곳: 이 페이지는 Chen과 Medioni의 해를 본문과 참고문헌에서 다르게 적습니다. 학술지 논문은 1992년입니다(CrossRef 기록과 4번 자료의 참고문헌). Zhang 1994의 권호는 CrossRef 기록으로 13(2)입니다.

## 2. IEEE Xplore 9336308: Fast and Robust Iterative Closest Point

- 주소: https://ieeexplore.ieee.org/document/9336308. 이 PC에서는 사람 확인 화면이 떠서 본문을 읽지 못했습니다. 서지와 초록은 검색 결과로 확인했습니다.
- J. Zhang, Y. Yao, B. Deng, "Fast and Robust Iterative Closest Point", IEEE TPAMI 44(7):3450-3466, 2022. doi:10.1109/TPAMI.2021.3054619. 저자 원고는 Cardiff 대학 저장소에 있습니다: https://orca.cardiff.ac.uk/id/eprint/137995/
- 초록의 요지:
  - 고전 ICP의 약점은 느린 수렴입니다. 이상점, 빠진 데이터, 부분 겹침에도 약합니다. 앞선 Sparse ICP는 튼튼하지만 느립니다.
  - 저자들은 점과 점 ICP를 MM(majorization-minimization) 알고리즘으로 보고, Anderson 가속으로 수렴을 빠르게 합니다.
  - Welsch 함수로 만든 튼튼한 오차를 같은 방식(MM과 Anderson 가속)으로 풉니다. 이 방식을 점과 면 ICP로도 넓힙니다.
  - 잡음과 부분 겹침이 있는 자료에서 Sparse ICP와 비슷하거나 더 정확하고, 적어도 열 배 빠르다고 보고합니다.

## 3. ScienceDirect Topics: Iterative Closest Point Algorithm

- 주소: https://www.sciencedirect.com/topics/engineering/iterative-closest-point-algorithm. Elsevier의 책과 논문에서 뽑은 발췌를 모은 개관 페이지입니다. 자동 요청은 403으로 막혔고, 브라우저로는 첫 발췌만 읽혔습니다.
- 읽은 발췌: J. Hua 외, Spectral Geometry of Shapes(2020)의 장 "Nonisometric registration using eigenvectors and eigenvalues". ICP를 Besl과 McKay가 소개한 공간 기반 정합의 대표 방법으로 들고, 휘고 늘어난 해마 표면 모형에서 강체 ICP가 위아래 끝을 맞추지 못하며 그 결과 위에 세운 비강체 ICP의 짝도 틀어진다는 비교를 보입니다.
- 11장과 이어지는 점: 강체 ICP는 모양이 같은 두 스캔 사이의 회전과 이동을 찾는 도구입니다. 방의 벽처럼 변하지 않는 것을 두 번 잰 라이다 스캔이 그 경우입니다.

## 4. Springer: Iterative Closest Point (ICP)

- 주소: https://link.springer.com/rwe/10.1007/978-3-030-63416-2_179. 로그인 쪽으로 넘어가서 본문은 읽지 못했습니다. 서지는 CrossRef 기록으로 확인했습니다.
- Z. Zhang, "Iterative Closest Point (ICP)", Computer Vision(Springer, Cham, 2021), 718-720쪽. doi:10.1007/978-3-030-63416-2_179
- 참고문헌 세 편: Besl과 McKay(1992), Zhang(1994), Chen과 Medioni(1992). 위 1번 목록에 서지가 있습니다.

## 5. Probability, log-odds, and odds (PDF)

- 주소: https://www.montana.edu/rotella/documents/502/Prob_odds_log-odds.pdf
- Jay Rotella, Montana State University 강의 WILD 502의 자료입니다. R 3.4.1로 만든 문서이고 그림은 2017-09-06에 만들어졌습니다. 세 쪽쯤입니다.
- 정의와 변환(자연로그):
  - 오즈(odds) = p / (1 - p). 예: p = 0.2이면 오즈는 0.25입니다.
  - 로그 오즈(log-odds, logit) = ln(p / (1 - p)). p = 0.2이면 ln 0.25 = -1.3863입니다.
  - 되돌리기: p = 오즈 / (1 + 오즈) = 0.25 / 1.25 = 0.2, 또는 p = e^x / (1 + e^x)이고 x는 로그 오즈입니다.
  - R 함수: qlogis(0.2) = -1.3862944(확률에서 로그 오즈), plogis(-1.3862944) = 0.2(로그 오즈에서 확률).
- 표에 실린 값(로그 오즈, 오즈, 확률): (-5, 0.006737947, 0.006692851), (-0.5, 0.6065307, 0.3775407), (0, 1, 0.5), (0.5, 1.6487213, 0.6224593), (5, 148.41316, 0.9933071).
- 성질: 로그 오즈가 -5에서 +5로 가면 확률은 0 바로 위에서 1 바로 아래까지 갑니다. -1에서 +1이면 확률은 대략 0.25에서 0.75 사이입니다(정확히는 0.269에서 0.731). 로그 오즈 0이 확률 0.5이고, x와 -x의 확률은 더해서 1입니다(표의 0.3775407과 0.6224593). 아주 큰 값이나 아주 작은 값은 plogis로 확률을 구해 보라고 권합니다.
- 원문이 틀린 곳: 4번 항목의 식에 exp(-1.3683)이라고 두 번 적혀 있습니다. 바로 앞에서 구한 로그 오즈 -1.3863의 숫자 두 개가 자리를 바꾼 오타입니다. exp(-1.3683)으로 계산하면 확률은 약 0.2029로, 0.2에서 조금 벗어납니다.
- 11장과 이어지는 점: 점유 격자 지도는 칸마다 "막혀 있을 확률"을 로그 오즈로 들고, 스캔이 올 때마다 그 칸의 값에 정해진 수를 더해 갱신합니다(12차시, 예제 b12_logodds.py와 b13_grid_maps.py). 확률을 곱하는 갱신이 로그 오즈에서는 덧셈이 되고, 값이 0과 1에 갇히지 않으며, 확률이 필요할 때만 위의 식으로 되돌립니다. 노트는 이 연결을 교안과 원고의 식으로 확인해서 씁니다.

## 6. Wikipedia: Odometry

- 주소: https://en.wikipedia.org/wiki/Odometry (2026-12-02에 읽음)
- 정의: 움직임 센서의 자료로 시간에 따른 위치 변화를 추정하는 일입니다. 낱말은 그리스어 odos(길)와 metron(재다)에서 왔다고 적혀 있습니다.
- 오차: 속도 측정을 시간에 따라 적분하므로 오차에 민감합니다. 빠르고 정확한 자료 수집, 보정, 처리가 필요하다고 씁니다.
- 예: 바퀴에 회전 엔코더가 있으면 회전 수에 바퀴 둘레를 곱해 간 거리를 얻습니다. 두 바퀴 로봇에서 한 단위는 바퀴 둘레를 엔코더 분해능으로 나눈 값입니다. 왼쪽 바퀴만 한 단위 움직이면 로봇은 오른쪽 바퀴를 축으로 돌고, 가운데는 약 반 단위 움직입니다. 방향 변화는 닮은 삼각형과 사인 법칙으로 구한다고 하고, 식은 싣지 않았습니다.
- 함께 보기: 추측 항법(dead reckoning), 시각 오도메트리(visual odometry).

## 7. MIT: A Primer on Odometry and Motor Control

- 주소: https://web.mit.edu/6.186/2007/tutorials/odomtutorial/odomtutorial.pdf
- Edwin Olson, "A Primer on Odometry and Motor Control", 2007-01-08. MIT 6.186(Maslab) 2007년 자료입니다. WebFetch가 세션 폴더에 남긴 PDF 사본을 pdftotext로 읽었습니다.
- 가정: 차동 구동(왼쪽과 오른쪽에 모터 하나씩)이고, 짧은 시간 동안 로봇의 경로는 원호입니다.
- 식(자료의 식 10~14): $d_{center} = (d_{left} + d_{right})/2$, $\varphi = (d_{right} - d_{left})/d_{baseline}$, $\theta' = \theta + \varphi$, $x' = x + d_{center}\cos\theta$, $y' = y + d_{center}\sin\theta$. 마지막 두 식은 $\varphi$가 작을 때 $\sin\varphi \approx \varphi$, $\cos\varphi \approx 1$로 근사한 것입니다. 근사 전의 식(6, 7)은 $x' = x - r_{center}\sin\theta + r_{center}\sin(\theta + \varphi)$, $y' = y + r_{center}\cos\theta - r_{center}\cos(\theta + \varphi)$이고, $r_{center}\varphi = d_{center}$입니다.
- 오차(5절): θ의 오차가 가장 나쁩니다. 한 번 틀린 방향은 뒤의 모든 걸음에서 위치 오차를 키웁니다. 원인으로 센서 잡음(직교 위상 엔코더가 아니면 $d_{left}$, $d_{right}$에 잡음), 미끄러짐(돌 때 한 바퀴가 조금 미끄러짐), 바퀴 사이 거리와 바퀴 지름을 잘못 잰 것(경로가 꾸준히 한쪽으로 휨)을 듭니다.
- 실습 자료: 로봇 Splinter가 약 10분 동안 200 m를 달린 기록입니다. 같은 고리를 시계 방향으로 세 번, 반대로 한 번 돌았습니다. 처음 값은 바퀴 사이 0.45 m, 틱당 0.000045 m이고, 두 바퀴의 틱당 거리가 다를 수 있다고 합니다. 손으로 값을 맞추면 과적합(overfitting)하기 쉽다고 경고합니다. 자이로로 방향을 대신하는 문제(자이로의 드리프트를 보정하고 2π 감김에 주의)와, 두 방향 추정을 칼만 필터로 합쳐 보라는 권유(Maybeck의 책 1장)가 있습니다.
- 모터와 센서(3~4절): 역기전력(back EMF)은 속도에 비례하고 전류는 토크에 비례합니다. 가하는 전압은 PWM으로 흉내 냅니다. 회전을 재는 방법으로 단상 엔코더, 직교 위상 엔코더, 타코미터, 역기전력 측정, 전류로 역기전력 추정, 자이로를 듭니다. 이 부분은 7장(하드웨어)과 12장(PID)에 이어집니다.
- 원문이 틀린 곳: 5번 문제의 본문은 "Figure 17과 같은 그래프"를 가리키지만, 그 자리의 그림 번호는 12입니다.

## 8. Modern Robotics 13.4 Odometry

- 주소: https://modernrobotics.northwestern.edu/nu-gm-book-resource/13-4-odometry/
- Kevin M. Lynch, Frank C. Park, Modern Robotics(Cambridge University Press)의 13장(바퀴 달린 이동 로봇) 13.4절에 딸린 Northwestern 대학의 동영상 페이지입니다. 글은 동영상의 대본뿐이고, 식은 그려져 있지 않습니다.
- 과정: (1) 지난 걸음 뒤의 바퀴 회전 $\Delta\theta$를 엔코더로 잽니다. (2) 그 사이 바퀴 속도가 일정했다고 보고 $\Delta t = 1$로 두어 $\dot\theta = \Delta\theta$로 씁니다. (3) 몸체 트위스트 $V_b = F\Delta\theta$를 구합니다. (4) 이것을 6차원 트위스트 $V_{b6}$로 바꾸어 행렬 지수로 k번째에서 k+1번째 몸체 좌표계로 가는 변환을 얻습니다. (5) $T_{sb_k}$에 곱해 $T_{sb_{k+1}}$을 얻고 좌표 $q_{k+1}$을 꺼냅니다. 몸체 좌표의 증분을 공간 좌표로 돌려 앞 좌표에 더해도 같습니다.
- 차동 구동: 몸체 좌표계 {b}는 두 바퀴의 가운데에 있고 바퀴 반지름은 r입니다. 왼쪽 바퀴의 단위 속도는 각속도 성분 $-r/(2d)$와 $x_b$ 성분 $r/2$를 만들고, 오른쪽 바퀴는 각속도의 부호만 반대입니다. 그래서 F는 3×2입니다. 대본에는 d의 정의가 없습니다. 7번의 $\varphi = (d_{right} - d_{left})/d_{baseline}$와 견주면 $2d = d_{baseline}$이고, d는 가운데에서 바퀴까지의 거리입니다.
- 전방위 로봇: $V_b = H^{\dagger}\dot\theta$로 F를 얻습니다. 옴니휠 셋이면 F는 3×3, 메카넘 휠 넷이면 의사역행렬로 3×4입니다. H는 앞 동영상에서 나온다고 합니다.
- 오차: 바퀴의 미끄러짐과 수치 적분에서 쌓이므로, 카메라, 거리 센서, GPS 같은 바깥 센서로 보탭니다.
- 대본에 없는 것: 일정한 트위스트를 닫힌 꼴로 적분한 식(각 변화가 0일 때와 아닐 때)과 H, F의 원소. 노트는 이 적분이 7번의 근사 전 원호 식(6, 7)과 같다는 것을 직접 유도해 보일 수 있습니다.

## 수업 자료와 이어지는 곳

- 교안 slampid 11차시(4~20쪽), 책 11.2절 "오도메트리만으로 지도 그리기": 주행데이터.py(바퀴 오도메트리), b05_odom_map.py(번지는 지도), 포즈도구.py(2장의 4×4 변환을 바닥 평면의 3×3으로 줄인 것). 교안 11차시의 직접 실행에서 바꿔 보는 `바퀴_치우침`은 7번과 8번이 말하는 쌓이는 오차와 견주어 설명합니다. 무엇을 치우치게 하는 값인지는 코드로 확인합니다.
- 교안 slampid 12차시(21~36쪽), 책 11.3절 "스캔 정합: ICP": 정합도구.py의 icp 함수(네 단계), b07_best_fit.py(짝을 알면 SVD 한 번으로 풀림), b08_icp_two.py(두 스캔 맞추기), b10_icp_init.py(처음 추측과 가짜 골짜기), b11_icp_odometry.py(스캔 정합 오도메트리). 스캔 정합 오도메트리는 6~8번이 말하는 바퀴 오도메트리의 쌓이는 오차를 라이다로 줄이는 방법입니다(8번의 "바깥 센서로 보탠다").
- 7번의 자이로와 오도메트리 합치기는 8장(칼만 필터)과 이어집니다. 8번의 $T_{sb}$와 행렬 지수는 2장과 3장의 동차 변환과 이어집니다.
- 같은 차시의 점유 격자 지도: b12_logodds.py, b13_grid_maps.py, 격자도구.py.
- 참고 자료가 교안 위에 더하는 것: 점과 면 오차(Chen과 Medioni), k-d 트리 탐색과 이상점 다루기(Zhang 1994), 갈래 비교(Rusinkiewicz와 Levoy 2001), 로봇용 정리(Pomerleau 외 2015), 빠르고 튼튼한 ICP(Zhang 외 2022), 확률과 오즈와 로그 오즈의 변환(Rotella), 차동 구동 오도메트리의 원호 식과 오차 원인(Olson), 트위스트와 행렬 지수로 쓰는 오도메트리(Lynch와 Park).
