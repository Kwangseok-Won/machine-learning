# 11장 참고 자료: 학습자가 보낸 링크 (2026-12-02)

학습자가 2026-12-02에 링크 다섯 개를 보냈습니다. 그날은 교안 slampid로 11~15차시를 배운 날입니다. 앞의 네 개는 12차시의 스캔 정합(ICP)을, 다섯째는 같은 차시의 점유 격자 지도에 쓰는 로그 오즈(log-odds)를 다룹니다. 같은 날 메인 세션이 읽은 내용을 여기에 적었습니다. 원문은 옮기지 않았고 사실만 제 말로 적었습니다. 11장 노트와 페이지는 이 파일을 근거로 씁니다. 같은 페이지를 다시 받아 오지 않아도 됩니다. 두 곳은 자동으로 읽을 수 없습니다(아래 각 항목).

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

## 수업 자료와 이어지는 곳

- 교안 slampid 12차시(21~36쪽), 책 11.3절 "스캔 정합: ICP": 정합도구.py의 icp 함수(네 단계), b07_best_fit.py(짝을 알면 SVD 한 번으로 풀림), b08_icp_two.py(두 스캔 맞추기), b10_icp_init.py(처음 추측과 가짜 골짜기), b11_icp_odometry.py(스캔 정합 오도메트리).
- 같은 차시의 점유 격자 지도: b12_logodds.py, b13_grid_maps.py, 격자도구.py.
- 참고 자료가 교안 위에 더하는 것: 점과 면 오차(Chen과 Medioni), k-d 트리 탐색과 이상점 다루기(Zhang 1994), 갈래 비교(Rusinkiewicz와 Levoy 2001), 로봇용 정리(Pomerleau 외 2015), 빠르고 튼튼한 ICP(Zhang 외 2022), 확률과 오즈와 로그 오즈의 변환(Rotella).
