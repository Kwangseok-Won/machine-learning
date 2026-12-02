# 11장 참고 자료: 학습자가 보낸 링크 (2026-12-02)

학습자가 2026-12-02에 링크 아홉 개를 보냈습니다. 그날 수업은 교안 slampid의 11차시와 12차시였습니다(36쪽까지, 학습자의 말). 1~4번은 12차시의 스캔 정합(ICP), 5번은 같은 차시의 점유 격자 지도에 쓰는 로그 오즈(log-odds), 6~8번은 11차시 11.2절의 바퀴 오도메트리(odometry), 9번은 11차시 11.1절의 라이다가 쓰는 레이저 거리 측정을 다룹니다. 같은 날 메인 세션이 읽은 내용을 여기에 적었습니다. 원문은 옮기지 않았고 사실만 제 말로 적었습니다. 11장 노트와 페이지는 이 파일을 근거로 씁니다.

학습자가 그날 "글이 길더라도 정확한 내용을 보장하기 위해 노력"이라고 적었습니다. 그래서 15시쯤 모든 자료를 끝까지 다시 읽고, 여기 적은 사실을 원문과 하나씩 대조해 고쳤습니다. 자료마다 어디까지 어떻게 읽었는지는 맨 아래 "읽은 범위와 대조"에 있습니다. 사람 확인 화면이나 로그인이 막는 곳은 넘지 않았습니다. 그런 곳은 같은 글의 공개본이나 서지 기록으로 확인했고, 그렇게 했다고 적었습니다.

어디에 쓰는가: 1~5번은 12차시 절에 쓰고 그 절 끝의 "더 읽을거리"에 넣습니다. 6~9번은 11차시 절에 쓰고 그 절 끝의 "더 읽을거리"에 넣습니다. 6~8번은 11.2절(오도메트리만으로 지도 그리기)이고 12차시의 스캔 정합 오도메트리에서 다시 가리킵니다. 9번은 11.1절(라이다)입니다. 11장 노트는 1~8번을 넣은 채로 끝났고(13:34), 9번과 15시쯤의 고침은 메인 세션이 노트에 직접 넣었습니다.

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
- 서지가 엇갈리는 곳: 이 페이지의 참고문헌은 Chen과 Medioni의 해를 1991로 적습니다. 같은 항목의 권호 10(3), 145-155쪽은 CrossRef 기록과 4번 자료의 참고문헌에서 1992년입니다. 본문에는 해가 없습니다. Zhang 1994의 권호를 이 페이지는 13(12)로 적는데, CrossRef 기록은 13(2)입니다.
- 구현으로 드는 것: MeshLab, CloudCompare, PCL(Point Cloud Library), VTK, ITK, Open3D, libpointmatcher(점과 점, 점과 면), simpleICP, 3D-nonrigid-ICP. 함께 보기에는 정규 분포 변환(normal distributions transform)이 있습니다.
- 이 페이지에 없는 것: 회전과 이동을 푸는 방법의 이름(SVD나 사원수). 책 11.3절과 3번 자료의 넷째 발췌가 SVD를 듭니다.

## 2. IEEE Xplore 9336308: Fast and Robust Iterative Closest Point

- 주소: https://ieeexplore.ieee.org/document/9336308. 이 PC에서는 사람 확인 화면이 떠서 이 페이지를 읽지 못했고, 그 화면을 넘는 일은 하지 않았습니다. 서지는 검색 결과로 확인했습니다. 초록은 같은 논문의 arXiv 공개본 페이지로 대조했습니다(arXiv:2007.07627, 첫 판 2020-07-15, 셋째 판 2023-04-14): https://arxiv.org/abs/2007.07627. 같은 공개본의 PDF(셋째 판, 약 15,700 낱말)를 받아 글로 뽑아서, 노트가 쓰는 대목(4절의 식과 설명)을 확인했습니다. 실험 절은 읽지 않았습니다.
- 본문에서 확인한 것(arXiv 셋째 판 4절): 고전 ICP는 수렴이 선형이라 느립니다. 저자들은 ICP를 고정점 반복으로 보고 Anderson 가속을 겁니다. 강체 변환은 리 대수로 매개변수화합니다. Welsch 함수는 식 14의 $\psi_\nu(x) = 1 - \exp\left(-\dfrac{x^2}{2\nu^2}\right)$이고 $\nu > 0$는 사용자가 정하는 값입니다. 이 오차를 풀 때는 짝마다 가중치 $\omega_i = \exp\left(-\lVert R^{(k)}\mathbf{p}_i + \mathbf{t}^{(k)} - \mathbf{q}_i^{(k)}\rVert^2 / (2\nu^2)\right)$가 붙은 거리 제곱합을 닫힌 꼴로 풉니다. 점과 면 쪽은 닫힌 꼴 풀이가 없어서 se(3) 매개변수로 다시 씁니다.
- J. Zhang, Y. Yao, B. Deng, "Fast and Robust Iterative Closest Point", IEEE TPAMI 44(7):3450-3466, 2022. doi:10.1109/TPAMI.2021.3054619. arXiv 페이지는 학술지 표기를 2021로 적습니다. DOI에도 2021이 들어 있고, 권호 44(7)의 해는 2022입니다. 저자 원고는 Cardiff 대학 저장소에도 있습니다: https://orca.cardiff.ac.uk/id/eprint/137995/
- 초록의 요지:
  - 고전 ICP의 약점은 느린 수렴입니다. 이상점, 빠진 데이터, 부분 겹침에도 약합니다. 앞선 Sparse ICP는 튼튼하지만 느립니다.
  - 저자들은 점과 점 ICP를 MM(majorization-minimization) 알고리즘으로 보고, Anderson 가속으로 수렴을 빠르게 합니다.
  - Welsch 함수로 만든 튼튼한 오차를 같은 방식(MM과 Anderson 가속)으로 풉니다. 이 방식을 점과 면 ICP로도 넓힙니다.
  - 잡음과 부분 겹침이 있는 자료에서 Sparse ICP와 비슷하거나 더 정확하고, 적어도 열 배 빠르다고 보고합니다.

## 3. ScienceDirect Topics: Iterative Closest Point Algorithm

- 주소: https://www.sciencedirect.com/topics/engineering/iterative-closest-point-algorithm. Elsevier의 책과 논문에서 뽑은 발췌 열 개를 모은 개관 페이지입니다. 자동 요청은 403으로 막혀서 학습자의 브라우저로 열어 읽었습니다(사람 확인 화면은 뜨지 않았습니다). 발췌 넷(아래 1, 4, 5, 9)은 전문을, 나머지 여섯은 ICP를 말하는 문장 전부를 읽었습니다. 페이지는 글쓴이를 첫 사람과 끝 사람만 보여 줍니다.
- 발췌 열 개(페이지에 실린 순서):
  1. E. Smistad 외(끝 저자 F. Lindseth), "Medical image segmentation on GPUs - A comprehensive review", Medical Image Analysis, 2015, 3.7.2절. ICP는 두 점 묶음의 차이를 줄이는 알고리즘이고 Besl과 McKay(1992)가 정합에 처음 썼다고 적습니다. 첫 묶음의 점마다 둘째 묶음에서 가장 가까운 점을 찾고, 그 짝으로 변환을 구해 한 묶음을 다른 묶음 쪽으로 옮기기를 되풀이합니다. 변환은 대개 평균 제곱 비용으로 추정합니다. 가까운 점 찾기와 옮기기는 점마다 따로 할 수 있어 병렬 계산에 맞고, 반복이 끝날 때마다 전체를 한 번 맞춰야 합니다. Langis 외(2001)의 클러스터 구현(사원수 최소제곱)과 Qiu 외(2009)의 GPU 구현(순차 CPU보다 88배)을 듭니다.
  2. M. Li 외(끝 저자 G. Tian), "A comprehensive survey on 3D face recognition methods", Engineering Applications of Artificial Intelligence, 2022, 3.1.1절. ICP는 3차원 얼굴 맞추기의 기준 알고리즘입니다. 표정처럼 모양이 변하는 면에는 맞지 않아서, 코처럼 변하지 않는 부분에만 쓰거나 그 부분의 가중치를 올립니다. 고친 갈래로 부분 ICP, 가림의 영향을 없애는 버리기 전략(Liu 외, 2012), 탄성 변형을 넣은 비강체 ICP(2014), 희소 ICP(2019, 잡음과 이상점과 빠진 자료에 덜 민감)를 듭니다.
  3. M. Nahangi, M. Kim, "Use Cases for Subcontractors and Fabricators", Infrastructure Computer Vision(2020), 7.5.1.2절. 지어진 상태와 설계 상태의 점구름을 견주는 데 고친 ICP를 씁니다.
  4. Q. Zhou 외(끝 저자 R. Zhao), "Localization for unmanned vehicle", Theories and Practices of Self-Driving Vehicles(2022), 3.2절. 11장과 가장 가까운 발췌입니다.
     - 3차원 정합에서 가장 널리 쓰는 반복 알고리즘이고 좋은 처음 값이 필요합니다. 처음 값이 나쁘면 전체 최적 대신 국소 최적에 빠질 수 있습니다.
     - 원리: 기준 점 묶음 P와 자료 점 묶음 Q, 처음 추정 (R, T)가 있을 때 Q의 점마다 P에서 가장 가까운 점을 찾아 짝을 만듭니다. 짝 사이 거리로 오차 함수를 만들고, 특이값 분해(SVD)로 오차를 가장 작게 하는 R과 T를 구해 Q를 옮긴 뒤 짝을 다시 찾습니다.
     - 약점: 잡음 점을 걸러야 합니다(거리가 너무 먼 짝, 가장자리 점이 든 짝). 점 짝만 보므로 둘레의 모양 정보가 없습니다. 반복마다 가장 가까운 점을 찾는 데 시간이 듭니다. 국소 최적에 빠질 수 있습니다.
     - PCL로 쓰는 법: PCL의 ICP는 SVD로 구현되어 있습니다. 미리 정할 값은 최대 반복 수(setMaximumIterations), 평균 제곱 오차가 문턱보다 작으면 멈추는 조건(setEuclideanFitnessEpsilon), 두 변환 행렬의 차이 문턱(setTransformationEpsilon), 짝으로 인정하는 가장 먼 거리(setMaxCorrespondenceDistance)입니다. 마지막 값이 결과에 큰 영향을 줍니다.
     - 갈래: 점과 점, 점과 면. 법선 벡터를 쓰는 점과 면 방식이 비교적 빠르고, 믿을 만한 법선이 있어야 합니다.
  5. J. Hua 외(끝 저자 Z. Zhong), "Nonisometric registration using eigenvectors and eigenvalues", Spectral Geometry of Shapes(2020), 6.4.1.2절. ICP를 Besl과 McKay가 소개한 공간 기반 정합의 대표 방법으로 듭니다. 휘고 늘어난 해마 표면 모형에서 강체 ICP가 위아래 끝을 맞추지 못하고, 그 결과 위에 세운 비강체 ICP의 짝도 틀어진다는 비교를 보입니다.
  6. S. Wang 외(끝 저자 I. Tyukin), "Advances in Data Preprocessing for Biomedical Data Fusion: An Overview of the Methods, Challenges, and Prospects", Information Fusion, 2021, 5.3.1절. 가까운 기준 점을 찾고, 거리를 재고, 변환하기를 수렴할 때까지 되풀이한다고 요약합니다. 여러 종류의 의료 영상을 맞추고 합치는 데 씁니다.
  7. S. Agnisarman 외(끝 저자 A. Gramopadhye), "A survey of automation-enabled human-in-the-loop systems for infrastructure visual inspection", Automation in Construction, 2019, 3.5.1절. 댐 수압관의 자율 육안 점검에 ICP가 쓰였다는 한 문장입니다.
  8. X. Pennec 외(끝 저자 J.-P. Thirion), "Landmark-Based Registration Using Features Identified Through Differential Geometry", Handbook of Medical Imaging(2000), 2.2절. 모형의 점 셋과 장면의 점 셋을 맞춘 변환으로 두 점 묶음을 겹친 뒤, 그 맞춤이 옳은지를 가장 가까운 점 반복으로 확인합니다.
  9. X. Du 외(끝 저자 Y. Wei), "Wire arc additive manufacturing from the perspective of remanufacturing: A review of data processing", Journal of Manufacturing Processes, 2023, 3.1.1.2절. Besl과 McKay의 ICP와 그 갈래가 정밀 정합에 가장 널리 쓰입니다. 점 짝의 평균 제곱 오차를 반복해 줄여 이동 벡터와 회전 행렬을 얻습니다. 표준 ICP는 두 점구름의 처음 위치가 가깝고 겹치는 부분이 넓어야 합니다. 큰 톱니바퀴 수리에 쓴 예에서 점 5,000개쯤의 점구름이 다섯 번 반복 뒤 오차 함수 값 0.1에 이르렀다고 적습니다. 겹침이 60%보다 낮을 때는 Wu 외의 오프셋 ICP(OICP)가 더 믿을 만하다고 합니다. Censi의 점과 선 ICP(PLICP)는 더 적은 반복으로 더 정확한 결과를 내지만 처음 어긋남이 아주 크면 덜 믿을 만하다고 합니다. ICP와 그 갈래가 정확도, 수렴 속도, 안정성을 한꺼번에 보장하기는 아직 어렵다고 맺습니다.
  10. J. Zhang 외(끝 저자 P. Li), "3D Statistical Head Modeling for Face/head-Related Product Design: A State-of-the-Art Review", Computer-Aided Design, 2023, 3.1.1절. 머리 스캔을 본보기 모형에 ICP로 맞춰 자세를 같게 합니다.
- 원문이 틀린 곳(넷째 발췌): 점과 면 방식을 "point-to-plain"으로 적었습니다(point-to-plane). PCL 함수 이름 둘의 철자가 틀렸습니다(setTransformtionEpsilon, setMaxCorrespondenaceDistance). 위에는 PCL의 이름으로 적었습니다. 법선을 "average vector"로 적은 곳은 문맥으로 보아 법선(normal vector)입니다. 오차를 "짝 사이 유클리드 거리의 합"이라고 적었는데, SVD 풀이가 가장 작게 하는 것은 거리 제곱의 합입니다(1번 자료의 오차 정의, 책 11.3절).
- 11장과 이어지는 점: 넷째와 아홉째 발췌가 처음 추측과 국소 최적을 말합니다. 교안 12차시의 "처음 추측이 중요하다"와 b10_icp_init.py의 가짜 골짜기가 이것입니다. 넷째 발췌의 "거리가 너무 먼 짝을 거른다"는 실전 ICP가 짝에 문턱을 두는 까닭입니다. 다섯째 발췌는 강체 ICP가 모양이 변한 물체에는 맞지 않음을 보입니다. 방의 벽처럼 변하지 않는 것을 두 번 잰 라이다 스캔은 강체 ICP가 맞는 경우입니다.

## 4. Springer: Iterative Closest Point (ICP)

- 주소: https://link.springer.com/rwe/10.1007/978-3-030-63416-2_179. 자동 요청은 로그인 쪽으로 넘어가고, 브라우저 확장은 이 도메인을 열 수 없게 되어 있어서 본문은 읽지 못했습니다. 서지와 참고문헌 세 편은 CrossRef 기록으로 확인했습니다. 본문의 내용은 여기 적지 않았습니다. 학습자가 브라우저에서 글을 복사해 주면 읽어서 더합니다.
- Z. Zhang, "Iterative Closest Point (ICP)", Computer Vision(Springer, Cham, 2021), 718-720쪽. doi:10.1007/978-3-030-63416-2_179
- 참고문헌 세 편: Besl과 McKay(1992), Zhang(1994), Chen과 Medioni(1992). 위 1번 목록에 서지가 있습니다.

## 5. Probability, log-odds, and odds (PDF)

- 주소: https://www.montana.edu/rotella/documents/502/Prob_odds_log-odds.pdf
- Jay Rotella, Montana State University 강의 WILD 502의 자료입니다. R 3.4.1로 만든 문서이고 그림은 2017-09-06에 만들어졌습니다. 세 쪽입니다. 세 쪽을 모두 읽었습니다.
- 정의와 변환(자연로그):
  - 오즈(odds) = p / (1 - p). 예: p = 0.2이면 오즈는 0.25입니다.
  - 로그 오즈(log-odds, logit) = ln(p / (1 - p)). p = 0.2이면 ln 0.25 = -1.3863입니다.
  - 되돌리기: p = 오즈 / (1 + 오즈) = 0.25 / 1.25 = 0.2, 또는 p = e^x / (1 + e^x)이고 x는 로그 오즈입니다.
  - R 함수: qlogis(0.2) = -1.3862944(확률에서 로그 오즈), plogis(-1.3862944) = 0.2(로그 오즈에서 확률).
- 표에 실린 값(로그 오즈, 오즈, 확률): (-5, 0.006737947, 0.006692851), (-0.5, 0.6065307, 0.3775407), (0, 1, 0.5), (0.5, 1.6487213, 0.6224593), (5, 148.41316, 0.9933071).
- 성질: 로그 오즈가 -5에서 +5로 가면 확률은 0 바로 위에서 1 바로 아래까지 갑니다. -1에서 +1이면 확률은 대략 0.25에서 0.75 사이입니다(정확히는 0.269에서 0.731). 로그 오즈 0이 확률 0.5이고, x와 -x의 확률은 더해서 1입니다(표의 0.3775407과 0.6224593). 아주 큰 값이나 아주 작은 값은 plogis로 확률을 구해 보라고 권합니다.
- 마지막 그림은 로그 오즈에 대한 확률입니다. 로그 오즈 0과 확률 0.5에 점선이 있습니다. 글쓴이는 로지스틱 회귀의 식이 로그 오즈를 내놓으므로 이 그림이 가장 쓸모 있다고 적습니다.
- 원문이 틀린 곳(두 곳). 세 도구(pdftotext, PDFium, Ghostscript)로 뽑은 글이 같고, 두 쪽을 그림으로 그려 눈으로도 확인했습니다.
  1. 1쪽 4번 항목의 식에 exp(-1.3683)이 두 번 적혀 있습니다. 바로 앞에서 구한 로그 오즈 -1.3863의 숫자 두 개가 자리를 바꾼 오타입니다. exp(-1.3683)으로 계산하면 확률은 약 0.2029로, 0.2에서 조금 벗어납니다.
  2. 3쪽의 로지스틱 회귀식 예가 $\hat\beta_0 + \hat\beta_0 \cdot x_1$로 적혀 있습니다. 절편과 기울기가 같은 기호입니다. 기울기는 $\hat\beta_1$이어야 합니다.
- 11장과 이어지는 점: 점유 격자 지도는 칸마다 "막혀 있을 확률"을 로그 오즈로 들고, 스캔이 올 때마다 그 칸의 값에 정해진 수를 더해 갱신합니다(12차시, 예제 b12_logodds.py와 b13_grid_maps.py). 확률을 곱하는 갱신이 로그 오즈에서는 덧셈이 되고, 값이 0과 1에 갇히지 않으며, 확률이 필요할 때만 위의 식으로 되돌립니다. 노트는 이 연결을 교안과 원고의 식으로 확인해서 씁니다.

## 6. Wikipedia: Odometry

- 주소: https://en.wikipedia.org/wiki/Odometry (2026-12-02에 읽음)
- 정의: 움직임 센서의 자료로 시간에 따른 위치 변화를 추정하는 일입니다. 낱말은 그리스어 odos(길)와 metron(재다)에서 왔다고 적혀 있습니다.
- 오차: 속도 측정을 시간에 따라 적분하므로 오차에 민감합니다. 빠르고 정확한 자료 수집, 보정, 처리가 필요하다고 씁니다.
- 예: 바퀴에 회전 엔코더가 있으면 회전 수에 바퀴 둘레를 곱해 간 거리를 얻습니다. 두 바퀴 로봇에서 한 단위는 바퀴 둘레를 엔코더 분해능으로 나눈 값입니다. 왼쪽 바퀴만 한 단위 움직이면 로봇은 오른쪽 바퀴를 축으로 돌고, 가운데는 약 반 단위 움직입니다. 방향 변화는 닮은 삼각형과 사인 법칙으로 구한다고 하고, 식은 싣지 않았습니다.
- 그 밖에: 오도메트리가 주는 것은 출발점을 기준으로 한 상대 위치입니다. 다리로 걷는 로봇은 관절의 회전 엔코더를 씁니다. 두 바퀴 예는 두 바퀴가 나란하고 가운데에서 같은 거리에 있다고 가정하며, 한 단위가 아주 작아서 짧은 호를 직선으로 봅니다. 기차는 선로 곁의 고정 센서로 절대 위치를 얻고 그 사이를 오도메트리로 잽니다.
- 함께 보기: 추측 항법(dead reckoning), 시각 오도메트리(visual odometry).

## 7. MIT: A Primer on Odometry and Motor Control

- 주소: https://web.mit.edu/6.186/2007/tutorials/odomtutorial/odomtutorial.pdf
- Edwin Olson, "A Primer on Odometry and Motor Control", 2007-01-08. MIT 6.186(Maslab) 2007년 자료입니다. WebFetch가 세션 폴더에 남긴 PDF 사본을 pdftotext로 읽었습니다.
- 가정: 차동 구동(왼쪽과 오른쪽에 모터 하나씩)이고, 짧은 시간 동안 로봇의 경로는 원호입니다.
- 식(자료의 식 10~14): $d_{center} = (d_{left} + d_{right})/2$, $\varphi = (d_{right} - d_{left})/d_{baseline}$, $\theta' = \theta + \varphi$, $x' = x + d_{center}\cos\theta$, $y' = y + d_{center}\sin\theta$. 마지막 두 식은 $\varphi$가 작을 때 $\sin\varphi \approx \varphi$, $\cos\varphi \approx 1$로 근사한 것입니다. 근사 전의 식(6, 7)은 $x' = x - r_{center}\sin\theta + r_{center}\sin(\theta + \varphi)$, $y' = y + r_{center}\cos\theta - r_{center}\cos(\theta + \varphi)$이고, $r_{center}\varphi = d_{center}$입니다.
- 오차(5절): θ의 오차가 가장 나쁩니다. 한 번 틀린 방향은 뒤의 모든 걸음에서 위치 오차를 키웁니다. 원인으로 센서 잡음(직교 위상 엔코더가 아니면 $d_{left}$, $d_{right}$에 잡음), 미끄러짐(돌 때 한 바퀴가 조금 미끄러짐), 바퀴 사이 거리와 바퀴 지름을 잘못 잰 것(경로가 꾸준히 한쪽으로 휨)을 듭니다. 실제 로봇은 두 바퀴의 크기가 조금 다른 일이 흔하고, 작은 차이도 시간이 지나면 큰 위치 오차가 된다고 덧붙입니다.
- 실습 자료: 로봇 Splinter가 약 10분 동안 200 m를 달린 기록입니다. 같은 고리를 시계 방향으로 세 번, 반대로 한 번 돌았습니다. 처음 값은 바퀴 사이 0.45 m, 틱당 0.000045 m이고, 두 바퀴의 틱당 거리가 다를 수 있다고 합니다. 손으로 값을 맞추면 과적합(overfitting)하기 쉽다고 경고합니다. 자이로로 방향을 대신하는 문제(자이로의 드리프트를 보정하고 2π 감김에 주의)와, 두 방향 추정을 칼만 필터로 합쳐 보라는 권유(Maybeck의 책 1장)가 있습니다.
- 모터와 센서(3~4절): 역기전력(back EMF)은 속도에 비례하고 전류는 토크에 비례합니다. 가하는 전압은 PWM으로 흉내 냅니다. 회전을 재는 방법으로 단상 엔코더, 직교 위상 엔코더, 타코미터, 역기전력 측정, 전류로 역기전력 추정, 자이로를 듭니다. 이 부분은 7장(하드웨어)과 12장(PID)에 이어집니다.
- 맺음말: 이 수업(Maslab)의 로봇에는 실습 자료만큼 좋은 엔코더가 없고, 자이로와 전류 감지와 카메라가 있다고 적습니다. 값싼 전자 나침반은 분해능이 낮아도 자이로처럼 흘러가지 않으니 둘을 함께 쓰는 길을 생각해 보라고 합니다.
- 원문이 틀린 곳(두 곳). 자료의 글 전체를 다시 검색해 확인했습니다.
  1. 5번 문제의 본문은 "Figure 17과 같은 그래프"를 가리키지만, 자료의 그림은 1번부터 13번까지뿐이고 그 자리의 그림은 12번입니다.
  2. 4번 문제는 "1번 문제에서 고친 자이로 자료"를 쓰라고 하지만, 자이로의 드리프트를 고치는 것은 2번 문제입니다. 1번 문제는 두 바퀴의 틱을 그려 보는 문제입니다.

## 8. Modern Robotics 13.4 Odometry

- 주소: https://modernrobotics.northwestern.edu/nu-gm-book-resource/13-4-odometry/
- Kevin M. Lynch, Frank C. Park, Modern Robotics(Cambridge University Press)의 13장(바퀴 달린 이동 로봇) 13.4절에 딸린 Northwestern 대학의 동영상 페이지입니다. 글은 동영상의 대본뿐이고, 식은 그려져 있지 않습니다.
- 과정: (1) 지난 걸음 뒤의 바퀴 회전 $\Delta\theta$를 엔코더로 잽니다. (2) 그 사이 바퀴 속도가 일정했다고 보고 $\Delta t = 1$로 두어 $\dot\theta = \Delta\theta$로 씁니다. (3) 몸체 트위스트 $V_b = F\Delta\theta$를 구합니다. (4) 이것을 6차원 트위스트 $V_{b6}$로 바꾸어 행렬 지수로 k번째에서 k+1번째 몸체 좌표계로 가는 변환을 얻습니다. (5) $T_{sb_k}$에 곱해 $T_{sb_{k+1}}$을 얻고 좌표 $q_{k+1}$을 꺼냅니다. 몸체 좌표의 증분을 공간 좌표로 돌려 앞 좌표에 더해도 같습니다.
- 차동 구동: 몸체 좌표계 {b}는 두 바퀴의 가운데에 있고 바퀴 반지름은 r입니다. 왼쪽 바퀴의 단위 속도는 각속도 성분 $-r/(2d)$와 $x_b$ 성분 $r/2$를 만들고, 오른쪽 바퀴는 각속도의 부호만 반대입니다. 그래서 F는 3×2입니다. 대본에는 d의 정의가 없습니다. 7번의 $\varphi = (d_{right} - d_{left})/d_{baseline}$와 견주면 $2d = d_{baseline}$이고, d는 가운데에서 바퀴까지의 거리입니다.
- 전방위 로봇: $V_b = H^{\dagger}\dot\theta$로 F를 얻습니다. 옴니휠 셋이면 F는 3×3, 메카넘 휠 넷이면 의사역행렬로 3×4입니다. H는 앞 동영상에서 나온다고 합니다.
- 오차: 바퀴의 미끄러짐과 수치 적분에서 쌓이므로, 카메라, 거리 센서, GPS 같은 바깥 센서로 보탭니다.
- 대본에 없는 것: 일정한 트위스트를 닫힌 꼴로 적분한 식(각 변화가 0일 때와 아닐 때)과 H, F의 원소. 노트는 이 적분이 7번의 근사 전 원호 식(6, 7)과 같다는 것을 직접 유도해 보일 수 있습니다.

## 9. Wikipedia: Laser rangefinder

- 주소: https://en.wikipedia.org/wiki/Laser_rangefinder (2026-12-02에 글 전체를 읽고, 머리말과 정밀도, 계산, 기술, 3D 모델링 절은 절 단위 원문으로 다시 대조함)
- 정의: 레이저 빛으로 물체까지의 거리를 재는 장치입니다. laser telemeter, laser distance meter라고도 합니다. 손에 드는 "스캐너 없는 라이다"의 한 종류로 분류합니다.
- 가장 흔한 원리는 비행 시간(time of flight)입니다. 좁은 빔의 레이저 펄스를 쏘고, 반사되어 돌아오는 데 걸린 시간을 잽니다. 빛이 아주 빨라서 1 mm보다 정밀한 측정에는 맞지 않고, 그런 측정에는 삼각측량(triangulation) 같은 다른 방법을 흔히 씁니다.
- 계산 절의 식: $D = ct/2$입니다. $D$는 거리, $c$는 빛의 속도, $t$는 갔다 오는 시간입니다. 위상으로 재면 $t = \varphi/\omega$이고($\varphi$는 빛이 오가며 쌓인 위상 지연, $\omega$는 각진동수), $D = \tfrac{1}{2}ct = \tfrac{1}{2}\,c\varphi/\omega = \dfrac{c}{4\pi f}(N\pi + \Delta\varphi) = \dfrac{\lambda}{4}(N + \Delta N)$입니다. $\lambda = c/f$는 파장, $N$은 오가는 길에 든 반 파장의 개수, $\Delta N$은 남는 분수 부분입니다.
- 기술 절이 드는 네 가지:
  - 비행 시간: 펄스 여러 개를 쏘아 평균하고, 1나노초보다 짧은 시간을 재는 회로가 필요합니다.
  - 여러 주파수의 위상 변화: 주파수 여러 개가 반사되어 돌아올 때의 위상 변화를 재고, 연립방정식을 풀어 거리를 구합니다.
  - 간섭계: 넷 가운데 가장 정밀하지만, 절대 거리 대신 거리의 변화를 잽니다.
  - 대기 흡수에 의한 감쇠: 수증기나 이산화탄소 같은 기체가 빔을 얼마나 약하게 하는지로 거리를 어림합니다. 대기 측정이나 행성 탐사에 한정됩니다.
- 정밀도 절: 정밀도는 펄스의 상승 시간, 빔의 퍼짐, 펄스의 세기, 광학계의 품질, 기기 안의 신호 처리와 관계가 있습니다. 습기, 눈, 먼지 같은 공기 속 입자가 신호를 흩뜨리고, 작고 반사가 약한 목표는 돌아오는 신호가 적습니다. 조건이 좋으면 숙련자가 정밀한 기기로 3 km쯤 떨어진 목표를 1 m 안으로 잽니다.
- 3D 모델링 절: 라이다 스캐너는 머리가 수평으로 돌고 거울이 수직으로 움직이며, 빔마다 처음 닿는 물체까지의 거리를 잽니다. 레이저 거리계는 3차원 물체 인식과 모델링에 쓰이고, 비행 시간 방식 3D 스캐너의 핵심 부품입니다. 한 물체를 여러 각도에서 잰 거리 자료를 알고리즘으로 합쳐 3차원 모형을 만듭니다. 스테레오 방법과 달리 두 영상에서 같은 특징을 찾아 맞출 필요가 없습니다. 깊이 분해능 0.1 mm 이하라는 값은 삼각측량이나 굴절 측정의 값이고, 라이다의 비행 시간 방식과 구별해 적습니다.
- 거리와 오차 절(전체 읽기에서만 확인): 빔은 멀리 가면 퍼지고 흔들립니다. 가까운 잎이나 가지에 먼저 반사되면 실제보다 짧은 값이 나옵니다.
- 그 밖의 절은 제목만 적습니다. 11장과 먼 내용입니다: 펄스(부호화, 도플러), 응용(군사, 임업, 스포츠, 산업 공정, 레이저 줄자), 가격, 안전.
- 이 글에 없는 것: 주파수 변조 방식, 로봇과 SLAM.
- 11장과 이어지는 점: 교안 7쪽과 19쪽의 식 d = c·Δt ÷ 2가 이 글의 $D = ct/2$입니다. 교안은 값싼 2D 라이다(RPLIDAR A1, 로봇 청소기의 LDS)가 시간 대신 삼각측량을 쓴다고 적습니다. 이 글도 삼각측량을 들지만 까닭이 다릅니다. 이 글은 1 mm보다 정밀한 측정을, 교안은 아주 짧은 시간을 재기 어려운 값싼 센서를 듭니다. 이 글의 "빔마다 처음 닿는 물체까지의 거리"는 11.1절의 레이 캐스팅이 흉내 내는 것이고, "여러 각도에서 잰 거리 자료를 합친다"는 12차시의 스캔 정합이 하는 일입니다.

## 수업 자료와 이어지는 곳

- 교안 slampid 11차시 7쪽과 19쪽, 책 11.1절 "라이다": 방장면.py와 b02_room_render.py(2차원 라이다 흉내), b03_one_scan.py, b04_scan_plot.py. 9번이 거리를 재는 원리를 설명합니다.
- 교안 slampid 11차시(4~20쪽), 책 11.2절 "오도메트리만으로 지도 그리기": 주행데이터.py(바퀴 오도메트리), b05_odom_map.py(번지는 지도), 포즈도구.py(2장의 4×4 변환을 바닥 평면의 3×3으로 줄인 것). 교안 11차시의 직접 실행에서 바꿔 보는 `바퀴_치우침`은 7번과 8번이 말하는 쌓이는 오차와 견주어 설명합니다. 무엇을 치우치게 하는 값인지는 코드로 확인합니다.
- 교안 slampid 12차시(21~36쪽), 책 11.3절 "스캔 정합: ICP": 정합도구.py의 icp 함수(네 단계), b07_best_fit.py(짝을 알면 SVD 한 번으로 풀림), b08_icp_two.py(두 스캔 맞추기), b10_icp_init.py(처음 추측과 가짜 골짜기), b11_icp_odometry.py(스캔 정합 오도메트리). 스캔 정합 오도메트리는 6~8번이 말하는 바퀴 오도메트리의 쌓이는 오차를 라이다로 줄이는 방법입니다(8번의 "바깥 센서로 보탠다").
- 7번의 자이로와 오도메트리 합치기는 8장(칼만 필터)과 이어집니다. 8번의 $T_{sb}$와 행렬 지수는 2장과 3장의 동차 변환과 이어집니다.
- 같은 차시의 점유 격자 지도: b12_logodds.py, b13_grid_maps.py, 격자도구.py.
- 참고 자료가 교안 위에 더하는 것: 점과 면 오차(Chen과 Medioni), k-d 트리 탐색과 이상점 다루기(Zhang 1994), 갈래 비교(Rusinkiewicz와 Levoy 2001), 로봇용 정리(Pomerleau 외 2015), 빠르고 튼튼한 ICP(Zhang 외 2022), 확률과 오즈와 로그 오즈의 변환(Rotella), 차동 구동 오도메트리의 원호 식과 오차 원인(Olson), 트위스트와 행렬 지수로 쓰는 오도메트리(Lynch와 Park), 레이저로 거리를 재는 네 가지 방법(위키백과), 2D 라이다 스캔 정합에 쓰는 점과 선 ICP(3번의 아홉째 발췌가 드는 Censi).

## 읽은 범위와 대조 (2026-12-02 15시쯤)

| 번호 | 자료 | 읽은 범위 | 대조한 방법과 결과 |
| --- | --- | --- | --- |
| 1 | Wikipedia, Iterative closest point | 글 전체 | 위키 API의 원문으로 적은 문장 열 개를 대조했습니다. 한 곳을 고쳤습니다(해는 참고문헌에만 있고 본문에는 없음). 구현 목록을 더했습니다 |
| 2 | IEEE 9336308 | 초록 전부와 본문 4절의 식 | 사람 확인 화면은 넘지 않았습니다. 같은 논문의 arXiv 공개본으로 초록을 대조했고 다른 곳이 없었습니다. 공개본 PDF에서 Welsch 함수의 식과 가중치를 확인했습니다. 실험 절은 읽지 않았습니다 |
| 3 | ScienceDirect Topics | 발췌 열 개. 넷은 전문, 여섯은 ICP를 말하는 문장 전부 | 학습자의 브라우저로 읽었습니다. 처음에는 발췌 하나만 적었던 것을 열 개로 고쳤습니다. 원문의 틀린 곳 넷을 적었습니다 |
| 4 | Springer, Iterative Closest Point (ICP) | 서지와 참고문헌 세 편 | 본문은 읽지 못했습니다. CrossRef 기록입니다 |
| 5 | Rotella, Probability, log-odds, and odds | 세 쪽 전부 | 세 도구로 뽑은 글이 같고, 1쪽과 3쪽을 그림으로 확인했습니다. 틀린 곳이 하나에서 둘이 되었습니다 |
| 6 | Wikipedia, Odometry | 글 전체 | 원문으로 문장 여덟 개를 대조했고 모두 맞았습니다. 네 가지를 더했습니다 |
| 7 | Olson, A Primer on Odometry and Motor Control | 전체(약 5,250 낱말) | 처음에 잘려 읽힌 문장을 다시 읽었습니다. 그림 번호와 문제 번호를 글 전체에서 검색했습니다. 틀린 곳이 하나에서 둘이 되었습니다 |
| 8 | Modern Robotics 13.4 | 페이지의 대본 전체 | 한 번 읽었습니다. 식은 페이지에 없어서 대본의 말로만 적었습니다 |
| 9 | Wikipedia, Laser rangefinder | 글 전체 | 다섯 절을 원문으로 대조했습니다. 대조하지 않은 절은 그렇게 적었습니다 |
