# 기호를 읽으면 길이와 확률이 보인다

**‖x‖처럼 막대를 두 겹으로 두른 기호는 노름(norm)이다. 절댓값 |x|를 벡터·행렬·함수로 넓힌 '길이'로서, 0벡터만 길이가 0이고, ‖αx‖=|α|‖x‖로 늘어나며, 삼각 부등식 ‖x+y‖≤‖x‖+‖y‖를 지키는 함수라면 무엇이든 노름이고, 실수의 절댓값은 그 1차원 특수 경우다.** 막대를 두 겹으로 쓰는 까닭은 홑막대가 이미 절댓값(바이어슈트라스, 1841)과 행렬식(케일리, 1841) 등으로 바빴기 때문이며, 실제로 [[1,2],[3,4]]를 |A|로 쓰면 행렬식 −2로 읽히지만 어떤 노름도 음수일 수 없다. ML에서 첨자 없는 ‖x‖는 유클리드 노름(L2)이고, 앞선 보고서의 ‖∇f(1,1)‖=√68≈8.246, 단위벡터 조건 ‖u‖=1, 조건수 κ=‖A‖‖A⁻¹‖가 모두 이 기호다. η 같은 그리스 문자의 '라틴 문자 대응'은 하나가 아니다: η는 이름 철자로는 eta(에타·이타), 소리로는 ē·ī·i, 역사로는 라틴 문자 H의 조상이고, 모양으로는 n과 헷갈리는 가짜 친구다. 의미도 법칙이 아니라 계보라서, η를 학습률로 쓰는 것은 럼멜하트·힌턴·윌리엄스(1985/86)와 비숍의 관례이고 아담(Adam) 논문과 서튼·바르토는 α, 굿펠로 등은 ε, 파이토치 문서는 γ를 쓴다. 소프트맥스(softmax) sᵢ=e^{zᵢ}/Σⱼe^{zⱼ}는 점수 벡터를 확률분포로 바꾸는 '부드러운 arg max'로서, 물리적으로는 점수를 음의 에너지로 읽은 볼츠만 분포(Boltzmann distribution) 그 자체이고, 크로스 엔트로피와 짝지으면 로짓에 대한 그레이디언트가 s−y만 남는다. 시그모이드(sigmoid)는 S자 곡선을 그리는 함수들의 '모양 이름'이고 로지스틱 함수(logistic function) L/(1+e^{−k(x−x₀)})는 그 대표 원소이며, ML에서 '시그모이드'라 하면 표준 로지스틱 함수 σ(x)=1/(1+e^{−x})를 가리킨다. 세 함수는 한 가족이다: **σ(z)=softmax([z, 0])₁**, 곧 시그모이드는 클래스가 둘인 소프트맥스이고, 로짓(logit)은 그 역함수이며, 셋 모두 로그-합-지수(log-sum-exp)라는 한 함수의 미분에서 나오고—같은 함수가 p-노름까지 설명한다.

> **읽는 법.** 본문의 수치 예제는 리서치 과정에서 Python(NumPy, SciPy, scikit-learn)으로 재계산해 검증한 값이며, 출처 링크가 붙지 않은 수치는 이런 직접 계산 값이다. 앞선 보고서의 예제 f(x,y)=4x²+y²와 점 (1,1)(∇f=(8,2), 헤세 행렬 diag(8,2))을 계속 쓴다. 영어 용어는 처음 나올 때 괄호에 병기했다. 벡터 공간(vector space)과 랭크(rank)는 후속 보고서에서 자세히 다루므로 여기서는 필요한 곳에서만 짧게 언급한다. 표의 †는 이번 조사에서 원문으로 확인하지 못한 관례를 뜻한다.

## 1. 두 줄 막대 ‖x‖는 절댓값을 벡터로 넓힌 '길이'다

### 세 가지 공리가 '길이다움'을 정의한다

수직선 위의 수 x에 대해 |x|는 0에서 x까지의 거리다. 평면의 화살표 x=(3,−4)에도 길이가 있다—피타고라스 정리로 √(3²+4²)=5다. 노름(norm)은 이런 "길이"를 수 하나에서 벡터·행렬·함수로 넓히되, 어떤 규칙을 지켜야 길이라고 부를 수 있는지를 공리로 못 박은 개념이다. 위키백과는 노름을 실수 또는 복소수 벡터 공간에서 음이 아닌 실수로 가는 함수로서 "스칼라배와 교환하고, 삼각 부등식의 한 형태를 따르며, 원점에서만 0이 되는" 것으로 정의한다 ([Wikipedia: Norm (mathematics)](https://en.wikipedia.org/wiki/Norm_%28mathematics%29)). 공리는 셋이다. **삼각 부등식(triangle inequality) ‖x+y‖≤‖x‖+‖y‖, 절대 동차성(absolute homogeneity) ‖αx‖=|α|‖x‖, 양의 정부호성(positive definiteness) ‖x‖=0 ⇒ x=0.** 음이 아니라는 성질은 앞의 두 공리에서 따라 나오므로 따로 요구할 필요가 없다 ([Wikipedia: Norm](https://en.wikipedia.org/wiki/Norm_%28mathematics%29)). 굿펠로(Goodfellow)·벤지오(Bengio)·쿠르빌(Courville)의 『Deep Learning』 2.5절도 같은 세 조건을 적고, 노름을 "원점에서 점 x까지의 거리"로 생각하라고 권한다 ([Goodfellow et al. 2장](https://www.deeplearningbook.org/contents/linear_algebra.html)). 한국어 위키백과는 노름 공간(normed space)을 "원소들에 일종의 '길이' 또는 '크기'가 부여된 벡터 공간"으로 정의하고 세 공리를 양의 동차성·삼각 부등식·양의 정부호성이라 부른다 ([한국어 위키백과: 노름 공간](https://ko.wikipedia.org/wiki/노름_공간)). 벡터 공간 자체는 후속 보고서의 주제이므로, 여기서는 "더하고 스칼라배할 수 있는 대상들의 모임"이라는 정도면 충분하다.

공리마다 상식이 하나씩 들어 있다. 길이가 0인 화살표는 0벡터뿐이고, 화살표를 두 배로 늘이면 길이도 두 배이며 방향을 뒤집어도 길이는 그대로이고, 돌아가는 길은 곧은 길보다 짧을 수 없다. x=(3,−4)이면 ‖x‖₂=√(xᵀx)=√25=5이고 ‖−2x‖₂=10=|−2|·5다. **동차성 공식 ‖αx‖=|α|‖x‖ 한 줄에 두 종류의 막대가 함께 나온다**는 점에 주목하자—스칼라에는 홑막대, 벡터에는 두 겹 막대다. y=(1,2)를 더하면 ‖x+y‖₂=‖(4,−2)‖₂=√20≈4.472로 ‖x‖₂+‖y‖₂=5+√5≈7.236보다 작다. 노름이 있으면 거리(distance)도 생긴다: d(x,y)=‖x−y‖. 점 (1,2)와 (4,6)의 유클리드 거리는 ‖(−3,−4)‖₂=5다.

절댓값은 이 그림의 1차원 특수 경우다. 위키백과의 절댓값 항목은 절댓값의 기본 성질로 음이 아님·양의 정부호성·곱셈성·삼각 부등식을 들고, 절댓값을 "0으로부터의 거리"로, |a−b|를 두 실수 사이의 거리로 설명하면서, 벡터 공간에서 같은 공리를 만족하는 함수는 "보통 노름이라 부른다"고 쓴다. 실수 위의 노름은 상수배를 빼면 절댓값 하나뿐이다 ([Wikipedia: Absolute value](https://en.wikipedia.org/wiki/Absolute_value)). 복소수의 절댓값 |a+bi|=√(a²+b²)도 복소평면을 ℝ²로 본 유클리드 노름이라서 |3+4i|=5=‖(3,4)‖₂이며, 위키백과는 복소수를 평면으로 보는 관점을 처음 제안한 사람으로 오일러(Euler)를 든다 ([Wikipedia: Norm](https://en.wikipedia.org/wiki/Norm_%28mathematics%29)). 그래서 수직 막대 항목은 "1차원 벡터의 노름은 절댓값이므로 홑막대로 쓴다"고 정리한다 ([Wikipedia: Vertical bar](https://en.wikipedia.org/wiki/Vertical_bar)). 복소 벡터 x∈ℂⁿ의 유클리드 노름 √(Σ|xᵢ|²)에서는 바깥이 두 겹 막대, 합 안의 각 항이 복소 절댓값의 홑막대다.

유클리드 노름(Euclidean norm, 2-노름, L2 노름)은 특별하다. 내적(inner product)에서 나오기 때문이다: ‖x‖₂=√⟨x,x⟩=√(xᵀx)이고, 내적은 xᵀy=‖x‖₂‖y‖₂cos θ로 각도를 품는다 ([Goodfellow et al. 2장](https://www.deeplearningbook.org/contents/linear_algebra.html)). 거꾸로 노름에서 내적을 되살리는 극화 항등식(polarization identity)도 있다 ([Wikipedia: Norm](https://en.wikipedia.org/wiki/Norm_%28mathematics%29)). 그러나 모든 노름이 내적에서 나오지는 않는다. 평행사변형 법칙(parallelogram law) ‖x+y‖²+‖x−y‖²=2‖x‖²+2‖y‖²을 x=e₁, y=e₂로 검사해 보자.

| 노름 | 좌변 | 우변 | 성립? |
|---|---|---|---|
| ℓ₂ | 4 | 4 | 예 |
| ℓ₁ | 8 | 4 | 아니오 |
| ℓ∞ | 2 | 4 | 아니오 |

평행사변형 법칙은 노름이 내적에서 나올 필요충분조건으로 알려져 있으므로, ℓₚ 노름 가운데 **각도와 코사인 유사도를 정의할 수 있는 것은 ℓ₂뿐**이다. 용어 몇 개를 더 정리해 두자. 동차성과 삼각 부등식은 지키지만 0이 아닌 벡터에서도 0이 될 수 있는 함수는 반노름(seminorm)이며, 모든 노름은 반노름이지만 역은 아니다. 유한차원 실수·복소수 공간에서는 모든 노름이 서로 상수배로 위아래가 묶여 있어서(노름의 동치) 어떤 노름으로 재든 수렴 여부가 같지만, 무한차원에서는 이것이 깨진다 ([Wikipedia: Norm](https://en.wikipedia.org/wiki/Norm_%28mathematics%29)). 표기 관례도 있다. ML에서는 L2 노름이 워낙 자주 쓰여서 **첨자 2를 빼고 그냥 ‖x‖로 쓰는 것이 관례**이고 ([Goodfellow et al. 2장](https://www.deeplearningbook.org/contents/linear_algebra.html)), 순수 수학에서 ‖x‖는 "그 공간에 정해 둔 노름"을 뜻한다.

### 물리에서 노름은 크기이고, 노름의 제곱은 에너지다

물리학에서 노름은 벡터량의 크기(magnitude)다. 위키백과는 "속도의 스칼라 절댓값(크기)을 속력(speed)이라 부른다"고 쓰며 속력을 v=|v|처럼 홑막대로 적는다 ([Wikipedia: Velocity](https://en.wikipedia.org/wiki/Velocity)). 이 관례는 깁스(J. W. Gibbs)의 강의를 바탕으로 한 윌슨(E. B. Wilson)의 『Vector Analysis』(1901)까지 거슬러 올라가는데, 이 책은 굵은 **A**를 벡터로, 보통 글씨 A를 "그 길이를 나타내는 스칼라"로 썼다 ([Miller: Symbols for Matrices and Vectors](https://mathshistory.st-andrews.ac.uk/Miller/mathsym/matrices/)). 그러니 물리 교재의 |v|나 v와 ML 교재의 ‖v‖는 2·3차원에서 같은 유클리드 노름이다. 속도 v=(3,4) m/s의 속력은 5 m/s이고, 질량이 2 kg이면 운동 에너지는 ½m‖v‖²=25 J이다. 힘 F=(3,4,12) N의 크기는 13 N이다.

제곱 노름이 에너지처럼 행동하는 이유는 피타고라스 정리다. 서로 수직인 성분의 제곱은 그대로 더해지므로, 운동 에너지가 ‖v‖²에 비례하는 것, 이산 신호의 에너지가 Σxᵢ²=‖x‖₂²인 것, 분산과 최소제곱법이 같은 수학을 공유하는 것은 모두 같은 사실의 다른 얼굴이다. 제곱평균제곱근(root mean square, RMS)은 "값들의 제곱의 산술평균의 제곱근"이므로 RMS=‖x‖₂/√n이다. 위키백과는 교류의 RMS를 "저항 부하에서 같은 전력을 소모하는 직류의 값"으로 설명하고, 120 V(미국)와 230 V(유럽) 같은 상용 전압이 "거의 언제나 최댓값이 아니라 RMS 값으로" 표시되며 최댓값은 각각 약 170 V와 325 V라고 쓴다 ([Wikipedia: Root mean square](https://en.wikipedia.org/wiki/Root_mean_square)). 같은 계산으로 220 V(RMS) 전원의 최댓값은 220×√2≈311 V다. 신호 s=(1,−2,2,−4)이면 에너지 ‖s‖₂²=25, RMS=‖s‖₂/√4=2.5, 평균 전력 25/4=6.25=RMS²이다. 노름의 단위는 성분의 단위와 같고(m/s), 제곱 노름은 제곱 단위를 갖는다. 그래서 미터와 라디안이 섞인 로봇 자세(pose) 벡터에 ‖·‖₂를 그대로 쓰면 단위를 어떻게 잡느냐에 따라 값이 달라지므로, 성분마다 가중치를 주거나 정규화한 뒤 재야 한다.

ℓ₁과 ℓ∞에도 일상의 그림이 있다. 택시 노름(taxicab norm)이라는 이름은 "직사각형 격자 도로에서 택시가 달려야 하는 거리"에서 왔고, 이 거리를 맨해튼 거리(Manhattan distance)라고도 부른다. p를 키우면 p-노름은 최댓값 노름(maximum norm, 균등 노름·상한 노름이라고도 함)에 다가간다 ([Wikipedia: Norm](https://en.wikipedia.org/wiki/Norm_%28mathematics%29)). 점 (1,2)에서 (4,6)까지 택시 거리는 3+4=7블록, 직선거리는 5, 체비쇼프 거리(Chebyshev distance)는 max(3,4)=4다. 체스판이 이 차이를 정확히 보여 준다. 8×8 판의 모든 칸 쌍(64×64)에 대해 너비 우선 탐색으로 확인하면, 킹이 움직이는 최소 횟수는 언제나 max(|Δx|,|Δy|)(ℓ∞)이고 한 칸씩 가로세로로만 걷는 최소 횟수는 언제나 |Δx|+|Δy|(ℓ₁)다. a1에서 h8까지 킹은 7수, 가로세로 걸음은 14걸음이다.

## 2. ℓ₁·ℓ₂·ℓ∞와 행렬 노름은 '무엇을 길이로 칠 것인가'의 선택이다

### 단위공의 모양이 노름의 성격을 보여 준다

가장 흔한 벡터 노름은 p-노름 ‖x‖ₚ=(Σ|xᵢ|ᵖ)^{1/p}(p≥1) 가족이다. p=1은 절댓값의 합(택시 노름), p=2는 유클리드 노름, p→∞의 극한은 가장 큰 성분의 절댓값 ‖x‖∞=maxᵢ|xᵢ|다 ([Wikipedia: Norm](https://en.wikipedia.org/wiki/Norm_%28mathematics%29); [Goodfellow et al. 2장](https://www.deeplearningbook.org/contents/linear_algebra.html)). x=(3,−4)이면 ‖x‖₁=7, ‖x‖₂=5, ‖x‖∞=4이고, ‖x‖₃=91^{1/3}≈4.498이다. 각 노름의 성격은 단위공(unit ball) {x : ‖x‖≤1}의 모양으로 한눈에 보인다. 2차원에서 ℓ₁의 단위공은 45° 돌린 정사각형(마름모), ℓ₂는 원판, ℓ∞는 축에 나란한 정사각형이고, 그 사이의 p는 초타원(superellipse)을 그린다. 모든 노름의 단위공은 볼록하고 원점 대칭이어서 직사각형은 될 수 있어도 삼각형은 될 수 없다 ([Wikipedia: Norm](https://en.wikipedia.org/wiki/Norm_%28mathematics%29)). 경계 위의 점 (½,½), (1/√2,1/√2), (1,1)은 각각 ℓ₁, ℓ₂, ℓ∞ 노름이 1이므로 **마름모는 원 안에, 원은 정사각형 안에** 들어간다. 이 포함 관계를 부등식으로 쓰면 ‖x‖∞≤‖x‖₂≤‖x‖₁≤√n‖x‖₂≤n‖x‖∞이고, x=(3,−4)에서 4≤5≤7≤7.071≤8이며, n=2, 3, 10, 100에서 각각 무작위 벡터 2만 개로 확인해도 예외가 없었다.

세 노름의 성격이 ML에서 쓰임새를 가른다. 『Deep Learning』은 제곱 L2 노름 xᵀx가 각 성분에 대한 미분이 그 성분에만 의존해서 다루기 편하지만, 원점 근처에서 아주 느리게 자라 정확히 0인 값과 작은 값을 잘 구별하지 못한다고 지적한다. 반면 L1 노름은 어디서나 같은 속도로 자라서—성분이 0에서 ε만큼 멀어지면 노름도 정확히 ε만큼 커진다—0과 0 아닌 값의 차이가 중요할 때 쓴다 ([Goodfellow et al. 2장](https://www.deeplearningbook.org/contents/linear_algebra.html)). 그림으로 말하면 ℓ₂는 곧은 길이, ℓ₁은 "축을 따라 걸어야 하는 총거리", ℓ∞는 "가장 나쁜 한 성분", 곧 최대 오차다. 노름이 아닌 것도 알아 두자. p<1이면 같은 공식이 삼각 부등식을 어겨서 노름이 아니다(p=½이면 e₁+e₂의 '노름'이 (1+1)²=4로 ‖e₁‖+‖e₂‖=2보다 크다). 0이 아닌 성분의 개수를 세는 이른바 "L0 노름"은 x를 두 배 해도 개수가 2 그대로라 동차성을 어기므로 『Deep Learning』은 이를 "잘못된 용어"라 부른다 ([Goodfellow et al. 2장](https://www.deeplearningbook.org/contents/linear_algebra.html)). 위키백과는 이 개수가 0으로부터의 해밍 거리이며 불연속이라 노름이 아닌데도 "일부 엔지니어"가 노름이라 부른다고 쓰고 ([Wikipedia: Norm](https://en.wikipedia.org/wiki/Norm_%28mathematics%29)), NumPy 문서도 ord<1인 결과는 "엄밀히 말해 수학적 '노름'은 아니지만 수치적으로 유용할 수 있다"고 적는다 ([numpy.linalg.norm](https://numpy.org/doc/stable/reference/generated/numpy.linalg.norm.html)).

### 행렬 노름은 행렬이 벡터를 '얼마나 늘이는가'를 잰다

행렬에도 노름이 있고, 무엇을 크기로 볼지에 따라 종류가 갈린다. 프로베니우스 노름(Frobenius norm) ‖A‖\_F=√(Σaᵢⱼ²)는 모든 성분을 한 줄로 늘어놓은 벡터의 ℓ₂ 길이다. 유도 노름(induced norm), 곧 작용소 노름(operator norm) ‖A‖=max‖Ax‖/‖x‖는 A가 벡터를 최대 몇 배로 늘일 수 있는지를 잰다. 벡터 노름으로 ℓ₁을 쓰면 "열 절댓값 합의 최댓값", ℓ∞를 쓰면 "행 절댓값 합의 최댓값"이 되고, ℓ₂를 쓰면 가장 큰 특잇값(singular value) σ_max, 곧 스펙트럼 노름(spectral norm)이 된다—위키백과는 이것을 스펙트럼 반지름(spectral radius)과 혼동하지 말라고 경고한다. 특잇값을 모두 더한 핵 노름(nuclear norm, 대각합 노름)은 "랭크 함수의 볼록 포락선(convex envelope)"이라서 랭크를 직접 다루기 어려울 때 대신 쓰인다 ([Wikipedia: Matrix norm](https://en.wikipedia.org/wiki/Matrix_norm)). 행렬 노름은 곱에 대해 ‖AB‖≤‖A‖‖B‖(부분곱셈성, submultiplicativity)를 만족할 때 특히 유용해서, 이 성질을 가진 것만 행렬 노름이라 부르는 교재도 있다(위키백과는 이 관례를 혼(Horn)·존슨(Johnson)에 돌린다) ([Wikipedia: Matrix norm](https://en.wikipedia.org/wiki/Matrix_norm)). 앞선 보고서의 행렬 A=[[1,2],[3,4]]로 계산하면 다음과 같다(특잇값 5.46499와 0.36597).

| 양 | 값 | 비고 |
|---|---|---|
| ‖A‖\_F (프로베니우스) | √30 ≈ 5.47723 | √(Σσᵢ²) = √trace(AᵀA) |
| ‖A‖₂ (스펙트럼) | 5.46499 | 단위벡터 20만여 개로 잰 최대 ‖Au‖₂ = 5.464986 |
| 핵 노름 | 5.83095 | Σσᵢ |
| ‖A‖₁ (유도, 열 합 최대) | 6 | 열 합 4, 6 |
| ‖A‖∞ (유도, 행 합 최대) | 7 | 행 합 3, 7 |
| 성분 최댓값 max\|aᵢⱼ\| | 4 | 이것도 "‖A‖∞"라 쓰는 책이 있다 |
| det A | −2 | 노름이 아니다(음수 가능) |

표의 마지막 두 줄이 실전의 함정이다. 같은 기호 ‖A‖∞가 유도 노름이면 7, 성분 최댓값이면 4다. KTH의 강의 노트는 성분 최댓값을 부분곱셈성이 없어 행렬 노름이 아닌 "일반화된 행렬 노름"이라 부르는데 ([KTH Lecture 5](https://www.kth.se/social/files/571fdf42f2765421fdd781db/lec5.pdf)), 실제로 모든 성분이 1인 2×2 행렬 J는 J²의 최대 성분이 2라서 1×1을 넘는다. 행렬에 대한 ‖A‖₂는 보통 스펙트럼 노름이지 프로베니우스 노름이 아니라는 지적도 있다 ([Wikipedia: Talk:Matrix norm](https://en.wikipedia.org/wiki/Talk:Matrix_norm)). 그런데 NumPy의 `np.linalg.norm(A)`는 ord를 주지 않으면 **프로베니우스 노름 5.4772를 돌려준다**(스펙트럼 노름은 5.4650) ([numpy.linalg.norm](https://numpy.org/doc/stable/reference/generated/numpy.linalg.norm.html)). 위키백과도 "행렬 노름은 흔히 선택적 첨자가 붙은 두 겹 막대로 쓰지만 첨자의 뜻은 다를 수 있다"고 적으니 ([Wikipedia: Matrix norm](https://en.wikipedia.org/wiki/Matrix_norm)), 출처마다 관례를 확인하는 수밖에 없다.

두 대표 노름 사이에는 ‖A‖₂≤‖A‖\_F≤√(랭크)·‖A‖₂가 성립해서 5.465≤5.477≤7.729이고, 유도 노름은 정의상 ‖Ax‖≤‖A‖‖x‖를 만족한다. x=(1,1)이면 ‖Ax‖₂=‖(3,7)‖₂=7.616≤5.465×√2≈7.729다. 이 한 줄의 부등식이 "행렬의 노름으로 출력 크기의 상한을 잡는다"는 모든 논증의 출발점이다. 신경망 층의 출력 변화가 입력 변화의 몇 배까지 커질 수 있는지(립시츠 상수)를 ‖W‖₂로 묶는 것도, 앞선 보고서의 2링크 팔에서 단위 관절 속도 ‖q̇‖=1이 낼 수 있는 손끝 속도의 최대가 ‖J‖₂=σ_max(조작성 타원체의 가장 긴 반축)였던 것도 같은 부등식이다. 한국어 위키백과는 행렬 노름을 "행렬의 노름"으로 정의하고 작용소 노름·프로베니우스 노름·맥스 노름을 다룬다 ([한국어 위키백과: 행렬 노름](https://ko.wikipedia.org/wiki/행렬_노름)).

## 3. 막대가 두 겹인 이유는 홑막대가 이미 너무 바빴기 때문이다

### 1841년에 시작된 홑막대의 두 가지 일

노름이 등장하기 전에 홑막대는 이미 일하고 있었다. **|x| 표기는 바이어슈트라스(Karl Weierstrass)가 1841년에 도입했다.** "절댓값(absolute value)"이라는 말은 프랑스어로는 1806년, 영어로는 1857년부터 이 뜻으로 쓰였고, 아르강(Argand)이 붙인 "module"(측정 단위)은 1866년 영어의 modulus가 되었다 ([Wikipedia: Absolute value](https://en.wikipedia.org/wiki/Absolute_value)). 같은 1841년에 케일리(Arthur Cayley)는 행렬식의 성분을 세로줄 두 개로 감싸기 시작했다 ([Miller: Symbols for Matrices and Vectors](https://mathshistory.st-andrews.ac.uk/Miller/mathsym/matrices/)). 오늘날 홑막대가 하는 일을 위키백과는 길게 나열한다. 절댓값, 집합의 원소 개수 |S|(cardinality), 행렬식 |A|, 군의 위수, 조건부 확률 P(X|Y)("Y가 주어졌을 때"), 나누어떨어짐 a|b, 함수의 값 대입과 제한, 조건제시법의 "~인", 셰퍼 막대(NAND), 정적분 값의 표기, 매개변수와 변수의 구분까지다. 같은 항목에서 두 겹 막대는 평행과 노름 두 가지로 정리되며, 노름은 "노름(길이, 크기 등)"으로 읽힌다 ([Wikipedia: Vertical bar](https://en.wikipedia.org/wiki/Vertical_bar)).

그러니 두 겹 막대는 "절댓값과 같은 일을 하되 벡터나 함수에 대해"라는 신호다. 막대가 두꺼워 보이는 모양이 "더 무거운 절댓값"이라는 개념적 관계를 그대로 닮았다. 실용적인 이득도 크다. [[1,2],[3,4]]를 |A|로 쓰면 행렬식으로 읽혀 −2인데, 어떤 노름도 음수일 수 없고 ‖A‖\_F는 √30이다. 2006년 위키백과의 한 편집자는 벡터 노름을 "|·|"로 쓴 문단을 삭제하며 |A|가 절댓값인지부터 분명히 하자고 요구했을 정도다 ([Wikipedia: Talk:Matrix norm](https://en.wikipedia.org/wiki/Talk:Matrix_norm)). 다만 홑막대로 벡터 길이를 쓰는 관습도 널리 살아 있다. 위키백과는 유클리드 공간의 벡터 길이를 홑막대로 쓰는 일이 흔하다고 적고 ([Wikipedia: Norm](https://en.wikipedia.org/wiki/Norm_%28mathematics%29)), 1절의 속력 v=|v|처럼 물리·공학 교재는 대개 홑막대나 굵지 않은 글자를 쓴다. ML 논문에서는 ‖·‖가 압도적이므로, 벡터에 홑막대가 보이면 물리 관례를 따른 글로 읽으면 된다.

막대를 세 겹 쓰는 저자도 있다. KTH의 강의 노트는 벡터 노름을 ‖·‖로, 행렬 노름을 |||·|||로 쓰며, 행렬 노름의 공리에 음이 아님·양의 정부호성·동차성·삼각 부등식과 함께 **부분곱셈성 |||AB|||≤|||A||| |||B|||**를 넣는다 ([KTH Lecture 5](https://www.kth.se/social/files/571fdf42f2765421fdd781db/lec5.pdf)). 이 노트의 장 제목과 공리 번호, "일반화된 행렬 노름"이라는 용어는 혼·존슨의 『Matrix Analysis』 5장과 일치하고, 위키백과도 "행렬 노름"이라는 이름을 부분곱셈적인 것에만 쓰는 관례를 혼·존슨(2012)에 돌린다 ([Wikipedia: Matrix norm](https://en.wikipedia.org/wiki/Matrix_norm)). 그래서 세 겹 막대는 대개 "행렬을 작용소로 볼 때 쓰는, 부분곱셈성을 갖춘 노름"을 뜻하지만 저자마다 쓰임이 다를 수 있으므로 각 책의 정의를 따라야 한다. 유니코드에는 아예 U+2980 TRIPLE VERTICAL BAR DELIMITER(⦀)가 있다.

### '노름'이라는 말과 ‖·‖ 기호의 계보

"norm"은 라틴어 norma에서 왔고, 옥스퍼드 영어사전은 이를 목수의 직각자, 직각, 기준과 연결한다. 그런데 수학에서 이 말은 처음에 지금과 다른 뜻이었다. **가우스는 1832년 복소 정수 a+bi의 norma를 a²+b²로 정의했다**—절댓값의 제곱이다. 해밀턴(Hamilton)은 1856년 노트에서 a+bi의 노름을 a²+b²로 적고 곱의 노름이 노름의 곱이라고 썼다. 이 대수적 노름은 곱셈적이지만 삼각 부등식을 만족하지 않으므로 오늘날의 ‖·‖와 다르다(정수론의 체 노름(field norm)이 그 후손이다). 보허(Bôcher)·브랜드(Brand)는 1911–12년 무한히 많은 변수의 일차방정식을 다루며 이를 복소 벡터 성분의 절댓값 제곱합으로 넓혔다 ([Miller: Earliest Known Uses (N)](https://mathshistory.st-andrews.ac.uk/Miller/mathword/n/)). 기하학적 "길이"로서의 노름은 함수 공간 연구에서 나왔다. **에르하르트 슈미트(Erhard Schmidt)는 1908년 제곱합이 유한한 수열의 공간에서 벡터의 유클리드 노름을 '길이'라 부르고, 길이가 1인 벡터를 'normirt'라 불렀다** ([Miller (N)](https://mathshistory.st-andrews.ac.uk/Miller/mathword/n/))—오늘날 "정규화(normalize)"의 독일어 형태다. 맥튜터(MacTutor)의 슈미트 전기는 그가 내적 (w,z)=Σwₙz̄ₙ을 쓰고 노름 ||z||를 내적의 제곱근으로 정의했으며, 직교성과 그람–슈미트 과정을 이 공간에서 다루어 "현대 추상 함수해석학의 창시자"로 꼽힌다고 쓴다 ([MacTutor: Erhard Schmidt](https://mathshistory.st-andrews.ac.uk/Biographies/Schmidt/)). 공리적인 노름 공간은 **바나흐(Stefan Banach)가 1920–1922년 한(Hans Hahn), 헬리(Eduard Helly)와 함께** 체계화했다. "바나흐 공간"이라는 이름은 프레셰(Fréchet)가 처음 썼고, 이 개념은 힐베르트·프레셰·리스(Riesz)의 함수 공간 연구에서 자라났다 ([Wikipedia: Banach space](https://en.wikipedia.org/wiki/Banach_space)). 바나흐는 1922년 『Fundamenta Mathematicae』에 실린 논문에서 추상 선형 공간의 "la norme"를 정의했다 ([Miller (N)](https://mathshistory.st-andrews.ac.uk/Miller/mathword/n/)).

기호의 기원은 출처가 엇갈린다. 위키백과는 두 겹 막대 관례를 **바나흐의 1920년 박사학위 논문**에 돌린다 ([Wikipedia: Norm](https://en.wikipedia.org/wiki/Norm_%28mathematics%29)). 밀러(Jeff Miller)의 기호사 자료는 |X|와 ║φ║가 모두 바나흐의 1922년 논문(『Fundamenta Mathematicae』 3권 133–181쪽)에 나온다고만 적고 최초라고 주장하지는 않으며, 길이나 노름에는 "바이어슈트라스의 절댓값 기호나 그 변형이 자주 쓰였다"고 덧붙인다 ([Miller: Symbols](https://mathshistory.st-andrews.ac.uk/Miller/mathsym/matrices/)). 반면 맥튜터의 슈미트 전기는 1908년 슈미트의 노름을 ||z||로 적는데, 이것이 슈미트의 원래 기호인지 현대식 표기인지는 분명하지 않다. 그러니 정확한 진술은 이렇다. **‖·‖는 바나흐의 학위 논문(1920년 심사, 1922년 출간)을 통해 표준이 되었지만, 그보다 이른 사용을 배제할 수는 없다.** 하우스홀더(Householder)가 1964년에 지적했듯 수치해석에서 노름은 1940년 무렵까지 드물었고, 행렬 노름의 착상은 페아노(Peano, 1887)까지 거슬러 올라간다 ([Miller (N)](https://mathshistory.st-andrews.ac.uk/Miller/mathword/n/)).

### 쓰고 읽기: ‖는 ∥도 ||도 아니다

화면과 종이에서 비슷해 보이는 막대가 여럿이다. 노름에 맞는 문자는 U+2016 DOUBLE VERTICAL LINE(‖)이다. 아래 이름과 범주는 파이썬 unicodedata 모듈(UCD 15.1.0)로 확인했다 ([Python unicodedata](https://docs.python.org/3/library/unicodedata.html)).

| 코드 포인트 | 문자 | 유니코드 이름 | 용도 |
|---|---|---|---|
| U+007C | \| | VERTICAL LINE | 절댓값, 행렬식, 조건부 확률 등 |
| U+2016 | ‖ | DOUBLE VERTICAL LINE | 노름 (쌍으로 사용) |
| U+2225 | ∥ | PARALLEL TO | 평행 관계 (노름에 쓰지 않는다) |
| U+2223 | ∣ | DIVIDES | 나누어떨어짐 |
| U+2980 | ⦀ | TRIPLE VERTICAL BAR DELIMITER | 세 겹 막대 |
| U+01C1 | ǁ | LATIN LETTER LATERAL CLICK | 흡착음을 적는 문자 (모양만 닮음) |

위키백과의 수직 막대 항목도 U+2016을 "쌍으로 노름을 나타내는" 문자로 소개한다 ([Wikipedia: Vertical bar](https://en.wikipedia.org/wiki/Vertical_bar)). 아스키 파이프 두 개 "||"는 C 계열 언어에서 논리합(OR)이지만, scikit-learn 독스트링의 `||w||^2_2`처럼 일반 텍스트 문서와 코드 주석에서는 노름 대용으로 흔히 쓴다 ([scikit-learn Ridge](https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.Ridge.html)). 한글 문서에는 주의할 점이 하나 더 있다. U+2016은 동아시아 문자 폭(East Asian Width)이 "모호(A)"라서 일부 한글·CJK 글꼴에서 전각으로 넓게 그려질 수 있으므로, 수식은 LaTeX나 수학 글꼴로 쓰는 편이 낫다.

LaTeX에서 `\|`와 `\Vert`는 완전히 같은 명령이고 둘 다 "보통 기호"다. amsmath의 `\lVert … \rVert`는 여는 막대와 닫는 막대를 구별해 주므로 간격이 올바르다. 실제로 컴파일해 보면 `\|-x\|`는 폭이 27.937 pt인데 `\lVert -x\rVert`는 23.493 pt다. `\|` 뒤의 마이너스를 TeX가 뺄셈 연산자로 보고 양옆에 간격을 넣기 때문이다. mathtools의 `\DeclarePairedDelimiter\norm{\lVert}{\rVert}`로 `\norm{x}`를 정의하면 `\norm*{\frac{a}{b}}`처럼 막대 크기도 자동으로 맞출 수 있다 ([CTAN: amsmath](https://ctan.org/pkg/amsmath); [CTAN: mathtools](https://ctan.org/pkg/mathtools)). 영어로는 ‖x‖를 "the norm of x", ‖x‖₂를 "the two-norm (L2 norm) of x", ‖x‖²를 "norm x squared"로 읽고, 한국어로는 "x의 노름", "x의 2-노름(L2 노름)", "노름 x의 제곱"으로 읽으면 된다. 표준 용어는 **노름**이다. 한국어 위키백과는 "노름(영어: norm 놈)"으로 발음을 병기하고, 유클리드 노름·맨해튼 노름(p=1)·상한 노름(p=∞)·Lp 노름이라는 이름을 쓰며 "절댓값은 노름을 이룬다"고 적는다 ([한국어 위키백과: 노름 공간](https://ko.wikipedia.org/wiki/노름_공간)). 우리말 "노름"이 도박을 뜻하기도 해서 영어 norm을 함께 적는 글이 많다.

## 4. ML과 로봇에서 노름은 기울기의 크기·규제·클리핑·마진·조건수를 잰다

앞선 보고서는 이미 노름으로 가득했다. f(x,y)=4x²+y²의 점 (1,1)에서 ∇f=(8,2)이고 ‖∇f‖=√68≈8.246이며, 가장 가파른 방향의 단위벡터 u=∇f/‖∇f‖≈(0.9701, 0.2425)는 **‖u‖=1**이다. 방향 미분 D_u f=∇f·u=‖∇f‖cos θ는 θ=0에서 최댓값 8.246=‖∇f‖가 되고, 대각선 (1,1)/√2 방향으로는 7.071에 그친다. 단위벡터 조건은 노름 제약이고, "가장 가파른"이라는 말 자체가 거리를 유클리드 노름으로 잰다는 전제 위에 서 있었다(앞선 보고서 5절). 이 절은 같은 기호가 ML과 로봇에서 하는 일을 다섯 가지로 정리한다.

첫째, 노름은 **멈출 때를 정한다**. 최적화는 손실이 0이 될 때가 아니라 그레이디언트의 노름이 충분히 작아질 때 멈춘다. SciPy의 BFGS는 "그레이디언트 노름이 gtol보다 작으면 성공적으로 종료"하며 기본값이 gtol=1e−5, norm=inf이다—기본 판정이 **최댓값 노름**이라는 뜻이다 ([SciPy: minimize(method='BFGS')](https://docs.scipy.org/doc/scipy/reference/optimize.minimize-bfgs.html)). 예제 함수에 η=0.1로 경사 하강을 하면 ‖∇f‖₂<10⁻⁶에 도달하는 데 66번이 걸린다. 앞선 보고서에서 본 대로 x 성분은 매번 0.2배로 빠르게 줄지만 y 성분이 0.8배씩 느리게 줄기 때문이다. 조건수의 효과만 떼어 보면, f=½xᵀHx(H=diag(1,κ))에 η=1/κ로 ‖∇f‖<10⁻⁶까지 걸리는 반복 수는 κ=1, 10, 100, 1000에서 1, 132, 1,375, 13,809번으로 **대략 κ에 비례**한다.

둘째, 노름은 **가중치를 규제한다**. 릿지(Ridge) 회귀는 ‖y−Xw‖₂²+α‖w‖₂²를 최소화하며 "티호노프 정칙화(Tikhonov regularization)"라고도 불린다 ([scikit-learn Ridge](https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.Ridge.html)). 벌점 λ‖w‖₂²의 그레이디언트는 2λw라서, w=(0.5,−1,2), λ=0.01, η=0.1이면 매 단계 손실의 그레이디언트를 적용하기 전에 w에 1−2ηλ=0.998을 곱하는 것과 같다. 가중치가 매번 조금씩 줄어드니 **가중치 감쇠(weight decay)**라는 이름이 붙었다. 라쏘(Lasso)는 (1/(2n))‖y−Xw‖₂²+α‖w‖₁을 최소화한다 ([scikit-learn Lasso](https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.Lasso.html)). L1 벌점은 가중치를 정확히 0으로 만든다. 1차원에서 ½(w−0.3)²+0.5|w|의 최소점은 **정확히 0**이지만 같은 꼴의 L2 문제 ½(w−0.3)²+0.25w²의 최소점은 0.2다. 이유는 2절의 단위공 모양에 있다. 직선 w₁+2w₂=2 위에서 ‖w‖₁이 가장 작은 점은 마름모의 꼭짓점 (0,1)이라 한 성분이 0이지만, ‖w‖₂가 가장 작은 점은 (0.4, 0.8)로 두 성분이 모두 살아 있다. 마름모의 꼭짓점이 축 위에 있으니 제약 집합이 마름모에 처음 닿는 곳은 대개 꼭짓점이다. 표본 50개, 특징 10개 중 3개만 진짜인 합성 데이터에서 Lasso(alpha=0.1)는 10개 중 **7개를 정확히 0**으로 만들고 남은 계수 2.881, −1.954, 1.386으로 참값 3, −2, 1.5에 다가갔지만, Ridge(alpha=1.0)는 정확한 0을 하나도 만들지 않았다. 다만 상수 관례가 라이브러리마다 달라서(α‖w‖², (λ/2)‖w‖², 데이터 항의 1/(2n) 등) **같은 "λ"라도 세기가 다르다**.

셋째, 노름은 **폭주하는 그레이디언트를 자른다**. 파스카누(Pascanu)·미콜로프(Mikolov)·벤지오는 2012년 순환 신경망의 그레이디언트 폭주에 대한 처방으로 "그레이디언트 노름 클리핑 전략"을 제안했다 ([Pascanu et al., arXiv:1211.5063](https://arxiv.org/abs/1211.5063)). 파이토치의 `clip_grad_norm_`은 모든 파라미터의 그레이디언트를 "한 벡터로 이어 붙인 것처럼" 전체 노름을 계산해, 그것이 max_norm을 넘으면 전체를 같은 비율로 줄인다 ([PyTorch: clip_grad_norm_](https://docs.pytorch.org/docs/2.15/generated/torch.nn.utils.clip_grad_norm_.html)). 두 파라미터의 그레이디언트가 (3,4)와 (12)이면 전체 노름은 √(9+16+144)=13이고, max_norm=1이면 (0.2308, 0.3077)과 (0.9231)로 줄어 전체 노름이 약 1이 된다. 그레이디언트가 (3,4) 하나라면 (0.6, 0.8)이 된다. **방향은 그대로 두고 길이만 자른다**는 것이 핵심이며, 앞선 보고서가 다룬 시간 역전파(BPTT)의 기울기 폭주에 대한 표준 처방이 바로 이것이다.

넷째, 노름은 **유사도와 거리를 정한다**. 내적 공식을 뒤집으면 코사인 유사도 cos θ=xᵀy/(‖x‖‖y‖)가 나온다 ([Goodfellow et al. 2장](https://www.deeplearningbook.org/contents/linear_algebra.html)). a=(1,2,2), b=(2,1,2)이면 a·b=8, ‖a‖=‖b‖=3이라 cos θ=8/9≈0.889(약 27.27°)다. 단위벡터로 정규화하면 ‖â−b̂‖²=2−2cos θ이므로 **정규화한 임베딩에서는 유클리드 최근접 이웃과 코사인 유사도의 순위가 같다.** 반면 a와 2a는 코사인 유사도가 1인데 유클리드 거리는 3이다. 트랜스포머의 어텐션 점수 q·k=‖q‖‖k‖cos θ도 같은 식이다. 성분이 서로 독립인 표준정규분포를 따르는 d_k=64차원 벡터라면 ‖q‖²의 평균이 약 64(‖q‖≈8)이고 q·k의 분산도 약 64인데, 9절에서 보듯 이것이 √d_k로 나누는 이유다. 거리 기반 알고리즘에서는 노름의 선택이 답을 바꾼다. scikit-learn의 k-최근접 이웃 분류기는 기본 거리가 민코프스키(Minkowski) 거리의 p=2(유클리드)이고 p=1이면 맨해튼 거리이며 ([scikit-learn KNeighborsClassifier](https://scikit-learn.org/stable/modules/generated/sklearn.neighbors.KNeighborsClassifier.html)), k-평균의 `inertia_`는 "가장 가까운 군집 중심까지 거리 제곱의 합"이다 ([scikit-learn KMeans](https://scikit-learn.org/stable/modules/generated/sklearn.cluster.KMeans.html)). 아래 표에서 질의점 q=(0,0)의 최근접 이웃은 노름에 따라 바뀐다.

| 노름 | q에서 P1=(3,3)까지 | q에서 P2=(0,4.5)까지 | 더 가까운 점 |
|---|---|---|---|
| ℓ₁ | 6 | 4.5 | P2 |
| ℓ₂ | 4.243 | 4.5 | P1 |
| ℓ∞ | 3 | 4.5 | P1 |

1차원 점 {1, 2, 10}에서 거리 제곱의 합(ℓ₂)을 최소화하는 점은 평균 4.333이고, 거리의 합(ℓ₁)을 최소화하는 점은 중앙값 2다. L1 기반 방법이 이상치에 강한 이유다.

다섯째, 노름은 **마진과 조건수를 잰다**. 서포트 벡터 머신(SVM)은 두 클래스를 가르는 평행한 두 초평면 사이의 거리를 최대화하는데, 그 거리를 최대화하려면 ‖w‖를 최소화하면 된다 ([Wikipedia: Support vector machine](https://en.wikipedia.org/wiki/Support_vector_machine)). scikit-learn은 원 문제를 min ½wᵀw+CΣζᵢ(조건 yᵢ(wᵀφ(xᵢ)+b)≥1−ζᵢ, ζᵢ≥0)로 쓰고 "직관적으로 ‖w‖²=wᵀw를 최소화해 마진을 최대화한다"고 설명하며, C가 "규제의 역수 역할"을 한다고 적는다 ([scikit-learn SVM 사용자 가이드](https://scikit-learn.org/stable/modules/svm.html)). 마진 폭은 2/‖w‖다. w=(3,4)이면 0.4이고, 점 {(2,2),(3,3)}과 {(0,0),(−1,−1)}을 선형 SVC로 가르면 w=(0.5,0.5), b=−1이 나와 2/‖w‖=2.828이 가장 가까운 두 점 (0,0)과 (2,2)의 거리와 정확히 같다. 앞선 보고서의 점검 문제 10번에서 본 대로 ∇ₓ(w·x+b)=w는 결정 경계의 법선이므로, 마진은 단위 법선 w/‖w‖ 방향으로 잰 폭이다.

조건수(condition number) κ(A)=‖A‖‖A⁻¹‖는 Ax=b의 해가 b의 상대 오차를 최대 몇 배로 키우는지를 잰다. ℓ₂ 노름에서는 σ_max/σ_min이고, 특이 행렬은 조건수가 무한대라고 말하며, 경험칙으로 대략 log₁₀κ 자리의 정확도를 잃는다 ([Wikipedia: Condition number](https://en.wikipedia.org/wiki/Condition_number)). A=[[1,1],[1,1.0001]]은 κ₂≈40,002라서, b=(2, 2.0001)일 때의 해 x=(1,1)이 b=(2, 2.0002)로 바꾸면 x=(0,2)가 된다. b의 상대 변화 3.5×10⁻⁵가 x에서는 1.0이 되었으니 약 28,285배 증폭이다. 조건수는 어떤 노름을 쓰느냐에 따라 값이 달라서, [[1,2],[3,4]]는 κ₂≈14.93, κ_F=15, κ₁=κ∞=21이다. 앞선 보고서의 κ=λ_max/λ_min=4는 대칭 양의 정부호 헤세 행렬 diag(8,2)의 2-노름 조건수였고(이때는 특잇값이 곧 고윳값이다), 2링크 팔이 θ₂=1°에서 보인 조건수 278은 야코비 행렬의 σ_max/σ_min이었다. 로봇의 역기구학(inverse kinematics) 반복 계산이 위치 오차 ‖p_target−p‖₂가 허용 오차 아래로 내려가면 멈추는 것도 같은 노름이다. 정리하면 노름은 ML과 로봇공학에서 "얼마나 큰가"를 묻는 모든 곳—멈춤 판정, 규제, 클리핑, 거리, 마진, 오차 증폭—에 들어가 있다.

## 5. 그리스 문자의 '라틴 문자 대응'은 이름·소리·역사·모양 네 가지다

### 페니키아 문자에서 그리스 문자를 거쳐 라틴 문자로

"η에 대응하는 라틴 문자는 무엇인가?"라는 질문에는 답이 여럿이고, 그 이유는 문자의 족보에 있다. 페니키아 문자(Phoenician alphabet)는 자음만 22자를 가진 문자로, 각 글자의 이름은 그 소리로 시작하는 낱말에서 왔다(두음법, acrophony)—"집"을 뜻하는 bēt가 b 소리의 이름인 식이다. 관례상 출현 연대를 기원전 1050년으로 잡지만, 가장 오래된 비문은 기원전 10세기의 것이다 ([Wikipedia: Phoenician alphabet](https://en.wikipedia.org/wiki/Phoenician_alphabet)). 그리스인은 이 문자를 대략 기원전 800년 무렵 받아들였고(가장 이른 본격적인 비문은 기원전 740/730년경), "황소"를 뜻하는 ʔalp와 bet, gaml이 alpha, beta, gamma가 되었다. 결정적인 혁신은 모음이다. 그리스어에 필요 없던 자음 기호를 모음으로 돌려 aleph→alpha(a), yodh→iota(i), waw→upsilon(u), ayin→omicron(o), he→epsilon(e), heth→eta(긴 e, 일부 방언에서는 /h/)로 바꾸었고, Φ·Χ·Ψ를 덧붙인 뒤 나중에 Ω를 일곱 번째 모음으로 더했다. 아테네는 기원전 403년 이오니아 문자를 공식 채택했다 ([Wikipedia: Greek alphabet](https://en.wikipedia.org/wiki/Greek_alphabet)). 한국어 위키백과의 요약대로 "그리스 문자는 페니키아 문자에서 비롯되었으며, 오늘날 널리 쓰이는 로마 문자와 키릴 문자의 발달에 큰 영향을 주었다" ([한국어 위키백과: 그리스 문자](https://ko.wikipedia.org/wiki/그리스_문자)).

라틴 문자는 아테네식 표준이 아니라 이탈리아 쿠마이(Cumae)의 서부 그리스 변종에서 에트루리아 문자를 거쳐 기원전 7세기에 생겼고, 라틴인은 에트루리아 문자 26자 가운데 21자를 받아들였다 ([Wikipedia: History of the Latin alphabet](https://en.wikipedia.org/wiki/History_of_the_Latin_alphabet); [Wikipedia: Latin alphabet](https://en.wikipedia.org/wiki/Latin_alphabet)). 그래서 라틴 문자 몇 개는 고전 그리스어와 다른, 옛 서부 그리스의 소리값을 물려받았다. **H는 eta가 /h/를 나타내던 시절의 후손이고** ([Wikipedia: Eta](https://en.wikipedia.org/wiki/Eta)), **X는 서부 그리스에서 /ks/로 읽던 chi(Χ)의 후손이며**, 정작 그리스어에서 /ks/ 소리를 내는 ξ에는 라틴 후손이 없다 ([Wikipedia: Chi](https://en.wikipedia.org/wiki/Chi_%28letter%29); [Wikipedia: Xi](https://en.wikipedia.org/wiki/Xi_%28letter%29)). C는 감마의 서부형으로, 에트루리아어가 /k/와 /g/를 구별하지 않은 탓에 두 소리를 겸하다가 기원전 3세기 무렵 C에 획을 더한 G가 생겼다. Q는 코파(koppa)에서 왔고, Y와 Z는 기원전 1세기 그리스 정복 뒤 다시 들여와 알파벳 끝에 붙였다 ([Wikipedia: History of the Latin alphabet](https://en.wikipedia.org/wiki/History_of_the_Latin_alphabet)). 입실론 하나에서는 "V와 Y, 그리고 훨씬 뒤에 U와 W"가 나왔고 ([Wikipedia: Upsilon](https://en.wikipedia.org/wiki/Upsilon)), F는 24자에 들지 않는 디감마(Ϝ, /w/)와 같은 페니키아 조상 wāw를 둔다 ([Wikipedia: Phoenician alphabet](https://en.wikipedia.org/wiki/Phoenician_alphabet)). 반대로 Θ, Ξ, Φ, Ψ, Ω에는 라틴 후손이 없어서 th, x, ph, ps, ō처럼 두 글자나 장음 부호로 옮긴다.

### η 하나로 보는 네 가지 대응

그래서 η의 "라틴 문자 대응"은 네 갈래로 나뉜다. 첫째는 **이름의 철자**다. eta는 그리스어 이름을 라틴 문자로 적은 것이며, scikit-learn의 `eta0`처럼 코드 식별자에 쓰는 것이 이 철자다. 둘째는 **소리에 따른 전사(transliteration)**다. 고대 그리스어의 η는 긴 [ɛː]였으므로 전통적 전사는 ē이고, 현대 그리스어에서는 [i]로 읽히므로 국제 표준 ISO 843은 ī로, 그리스 표준 ELOT 743의 전음(transcription) 방식은 그냥 i로 적는다 ([Wikipedia: Romanization of Greek](https://en.wikipedia.org/wiki/Romanization_of_Greek); [Wikipedia: Greek alphabet](https://en.wikipedia.org/wiki/Greek_alphabet)). 이름 자체도 고대 ἦτα [ɛ̂ːta], 현대 ήτα [ˈita]로 다르다 ([Wikipedia: Eta](https://en.wikipedia.org/wiki/Eta)). 셋째는 **역사적 후손**인 라틴 문자 H다. 넷째는 **생김새**로, 소문자 η는 라틴 소문자 n과, 대문자 Η는 라틴 H와 똑같이 생겼다. 한 글자에 대해 "e 또는 i", "H", "n"이라는 서로 다른 답이 모두 맞는 셈이다.

| 측면 | η(에타)에 대한 답 |
|---|---|
| 이름 철자 | eta (코드 식별자 `eta`, `eta0`) |
| 소리(전사) | ē (고전), ī (ISO 843), i (ELOT 743 전음) |
| 역사적 후손 | 라틴 문자 H |
| 생김새 | η는 n, Η는 H와 혼동된다 |
| 영어 발음 | 미국 /ˈeɪtə/(에이터), 영국 /ˈiːtə/(이터) |
| 한국어 읽기 | 에타 (이타) |
| 타자 | LaTeX `\eta` (대문자는 H를 그냥 쓴다), 유니코드 U+03B7 / U+0397 |

영어 발음은 문자에 따라 미국식과 영국식이 갈린다. **beta, zeta, eta, theta는 미국에서 "에이", 영국에서 "이"로 읽는 경향**이 있어서, 메리엄-웹스터는 eta를 "ˈā-tə"로 적고 "주로 영국에서는 ˈē-tə"라고 덧붙인다 ([Merriam-Webster: eta](https://www.merriam-webster.com/dictionary/eta); [Merriam-Webster: theta](https://www.merriam-webster.com/dictionary/theta)). mu와 nu(뮤·무, 뉴·누), xi(자이·크사이), psi(사이·프사이·프시), phi(파이·피), chi(카이·키)도 여러 발음이 함께 쓰인다 ([Wikipedia: Greek alphabet](https://en.wikipedia.org/wiki/Greek_alphabet); [Wikipedia: Psi](https://en.wikipedia.org/wiki/Psi_%28Greek%29); [Wikipedia: Phi](https://en.wikipedia.org/wiki/Phi)). 한국어 읽기는 두 계열로 나뉜다. 에타·세타·뮤·뉴·크사이·프사이·카이는 영어 발음을, 이타·크시·프시·피·히는 그리스어 이름을 따른다 ([나무위키: 그리스 문자](https://namu.moe/w/%EA%B7%B8%EB%A6%AC%EC%8A%A4%20%EB%AC%B8%EC%9E%90); [한국어 위키백과: 그리스 문자](https://ko.wikipedia.org/wiki/그리스_문자)). 한 가지 함정이 있다. 외래어 표기법은 [p]와 [f]를 모두 ㅍ으로 적으므로 π와 φ가 둘 다 "파이"가 된다. 나무위키는 국립국어원 용례에서 pi를 파이, phi를 피로 적는다고 전하며, 많은 사람이 둘을 구별하려고 φ를 "피"로 읽는다고 쓴다 ([나무위키: 그리스 문자](https://namu.moe/w/%EA%B7%B8%EB%A6%AC%EC%8A%A4%20%EB%AC%B8%EC%9E%90)). 이번 조사에서 표준국어대사전의 표제어는 직접 확인하지 못했지만, 수식을 말로 설명할 때 **π는 파이, φ는 피**로 구별해 읽는 것이 안전하다.

### 24자 한눈에 보기: 이름·읽기·전사·글꼴

| 대·소문자 (변형) | 영어 이름 | 한국어 읽기 | 전사: 고전 / ISO 843 | 라틴 문자 후손 | 헷갈리는 모양 | LaTeX | 유니코드 (대 / 소) |
|---|---|---|---|---|---|---|---|
| Α α | alpha | 알파 | a / a | A | A, a | `\alpha` (대문자는 A) | U+0391 / U+03B1 |
| Β β (ϐ) | beta | 베타 (비타) | b / v | B | B | `\beta` (대문자는 B) | U+0392 / U+03B2 |
| Γ γ | gamma | 감마 (가마) | g / g | C, G | γ–y | `\gamma`, `\Gamma` | U+0393 / U+03B3 |
| Δ δ | delta | 델타 | d / d | D | Δ–∆ (증분 기호) | `\delta`, `\Delta` | U+0394 / U+03B4 |
| Ε ε (ϵ) | epsilon | 엡실론 | e / e | E | E; ε·ϵ–∈ | `\varepsilon`=ε, `\epsilon`=ϵ (대문자는 E) | U+0395 / U+03B5 |
| Ζ ζ | zeta | 제타 (지타) | z / z | Z | Z; ζ–ξ (손글씨) | `\zeta` (대문자는 Z) | U+0396 / U+03B6 |
| Η η | eta | 에타 (이타) | ē / ī | H | H; η–n | `\eta` (대문자는 H) | U+0397 / U+03B7 |
| Θ θ (ϑ) | theta | 세타 (시타, 테타) | th / th | 없음 | — | `\theta`, `\vartheta`, `\Theta` | U+0398 / U+03B8 |
| Ι ι | iota | 이오타, 요타 | i / i | I (훗날 J) | I; ι–i | `\iota` (대문자는 I) | U+0399 / U+03B9 |
| Κ κ (ϰ) | kappa | 카파 | c, k / k | K | K; κ–k | `\kappa`, `\varkappa` (대문자는 K) | U+039A / U+03BA |
| Λ λ | lambda | 람다 | l / l | L | — | `\lambda`, `\Lambda` | U+039B / U+03BB |
| Μ μ | mu | 뮤 (뮈, 미) | m / m | M | M; μ–u; μ–µ (마이크로 기호) | `\mu` (대문자는 M) | U+039C / U+03BC |
| Ν ν | nu | 뉴 (뉘, 니) | n / n | N | N; ν–v | `\nu` (대문자는 N) | U+039D / U+03BD |
| Ξ ξ | xi | 크사이 (크시) | x / x | 없음 (X는 Χ에서 옴) | ξ–ζ | `\xi`, `\Xi` | U+039E / U+03BE |
| Ο ο | omicron | 오미크론 | o / o | O | O, o, 숫자 0 | 명령 없음 (o, O를 씀) | U+039F / U+03BF |
| Π π (ϖ) | pi | 파이 (피) | p / p | P | Π–∏ (곱 기호) | `\pi`, `\varpi`, `\Pi` | U+03A0 / U+03C0 |
| Ρ ρ (ϱ) | rho | 로 | r, rh / r | R | P; ρ–p | `\rho`, `\varrho` (대문자는 P) | U+03A1 / U+03C1 |
| Σ σ ς | sigma | 시그마 | s / s | S | Σ–∑ (합 기호) | `\sigma`, `\varsigma`(=ς), `\Sigma` | U+03A3 / U+03C3 (어말형 ς는 U+03C2) |
| Τ τ | tau | 타우 (타프) | t / t | T | T; τ–t | `\tau` (대문자는 T) | U+03A4 / U+03C4 |
| Υ υ | upsilon | 입실론 (윕실론, 웁실론) | y, u / y | V, Y (훗날 U, W) | Y; υ–u, v | `\upsilon`, `\Upsilon` | U+03A5 / U+03C5 |
| Φ φ (ϕ) | phi | 파이 (피) | ph / f | 없음 | Φ·φ–∅ (공집합) | `\varphi`=φ, `\phi`=ϕ, `\Phi` | U+03A6 / U+03C6 (막대형 ϕ는 U+03D5) |
| Χ χ | chi | 카이 (히) | ch, kh / ch | X | X; χ–x | `\chi` (대문자는 X) | U+03A7 / U+03C7 |
| Ψ ψ | psi | 프사이 (프시) | ps / ps | 없음 | — | `\psi`, `\Psi` | U+03A8 / U+03C8 |
| Ω ω | omega | 오메가 | ō / ō | 없음 | ω–w; Ω–Ω (옴 기호) | `\omega`, `\Omega` | U+03A9 / U+03C9 |

출처: 이름·소리·후손은 [Wikipedia: Greek alphabet](https://en.wikipedia.org/wiki/Greek_alphabet), [Phoenician alphabet](https://en.wikipedia.org/wiki/Phoenician_alphabet), [History of the Latin alphabet](https://en.wikipedia.org/wiki/History_of_the_Latin_alphabet)과 각 글자 항목, 전사는 [Romanization of Greek](https://en.wikipedia.org/wiki/Romanization_of_Greek), 한국어 읽기는 [나무위키](https://namu.moe/w/%EA%B7%B8%EB%A6%AC%EC%8A%A4%20%EB%AC%B8%EC%9E%90)(괄호는 다른 읽기), LaTeX는 커널 파일 fontmath.ltx와 amssymb(`\varkappa`는 amssymb 필요), 유니코드는 UCD 15.1.0 ([Unicode: Greek and Coptic](https://www.unicode.org/charts/PDF/U0370.pdf)). 몇 가지 덧붙이면, U+039B의 공식 이름은 "LAMDA"로 적혀 있고, 오미크론과 오메가는 중세에 붙은 이름으로 각각 "작은 o"와 "큰 o"라는 뜻이며, 입실론(υ ψιλόν)은 같은 소리였던 οι와 구별하려고 붙인 "단순한 u"라는 뜻이다 ([Wikipedia: Greek alphabet](https://en.wikipedia.org/wiki/Greek_alphabet); [Wikipedia: Upsilon](https://en.wikipedia.org/wiki/Upsilon)). 24자 밖의 옛 글자 디감마(Ϝ, 숫자 6), 코파(Ϙ·Ϟ, 숫자 90), 삼피(Ϡ, 숫자 900)는 숫자로 살아남았고, 디감마는 디감마 함수 같은 기호로 가끔 쓰인다.

### 생김새가 같은 글자, 글꼴만 다른 글자

표의 "헷갈리는 모양" 열이 학습자에게 가장 실용적이다. 위키백과는 "라틴 문자와 모양이 같은 그리스 문자는 거의 쓰이지 않으며, 소문자 ι, ο, υ도 i, o, u와 너무 닮아서 드물게 쓰인다"고 적는다 ([Wikipedia: Greek letters used in mathematics, science, and engineering](https://en.wikipedia.org/wiki/Greek_letters_used_in_mathematics,_science,_and_engineering)). 라틴 대문자와 똑같이 생긴 그리스 대문자는 Α Β Ε Ζ Η Ι Κ Μ Ν Ο Ρ Τ Υ Χ의 14자이고, LaTeX 커널은 나머지 11자 Γ Δ Θ Λ Ξ Π Σ Υ Φ Ψ Ω에만 대문자 명령을 둔다(Υ는 Y와 닮았는데도 `\Upsilon`이 있는 경계 사례다). 실제로 `\Alpha`나 `\omicron`을 쓰면 "Undefined control sequence" 오류가 난다—그냥 A와 o를 치면 되기 때문이다 ([latex2e 소스: fontmath.ltx](https://github.com/latex3/latex2e)). 학습자가 가장 자주 부딪히는 혼동 쌍은 η/n, ν/v, ρ/p, ω/w, χ/x, γ/y, κ/k, τ/t, μ/u, 그리고 ε·ϵ과 원소 기호 ∈다. 특히 χ는 x처럼 생겼지만 "카이"이고 소리는 kh·ch이며, 그리스어의 "x" 소리는 ξ가 낸다.

같은 글자의 변형 글꼴도 함정이다. TeX의 `\epsilon`은 반달 모양 ϵ, `\varepsilon`은 둥근 ε이고, `\phi`는 막대형 ϕ, `\varphi`는 고리형 φ다. 그런데 유니코드에서는 **둥근 ε(U+03B5)과 고리형 φ(U+03C6)가 '보통 글자'이고 ϵ(U+03F5)과 ϕ(U+03D5)가 '기호' 변형**이라서, TeX의 명령 이름과 유니코드의 기본형이 서로 엇갈린다 ([unicode-math](https://ctan.org/pkg/unicode-math); [Unicode: Greek and Coptic](https://www.unicode.org/charts/PDF/U0370.pdf)). 게다가 유니코드 3.0(1998) 이전에는 φ와 ϕ의 글리프 배정이 반대여서, 오래된 글꼴은 U+03D5를 고리형으로 그리기도 한다 ([Wikipedia: Phi](https://en.wikipedia.org/wiki/Phi)). 대개는 같은 글자의 스타일 차이일 뿐이지만 ε와 ϵ, π와 ϖ를 서로 다른 기호로 쓰는 문헌도 있으므로 ([Wikipedia: Greek letters used in mathematics…](https://en.wikipedia.org/wiki/Greek_letters_used_in_mathematics,_science,_and_engineering)), 원문의 모양을 그대로 따르는 것이 안전하다. 기울임 관례도 갈린다. 전통적인 TeX은 소문자 그리스 문자를 기울이고 대문자를 똑바로 세우지만, ISO 80000-2 방식은 대문자 그리스 문자를 포함한 모든 변수를 기울이며, isomath나 unicode-math의 `math-style=ISO`가 이 방식을 구현한다 ([isomath](https://ctan.org/pkg/isomath); [unicode-math](https://ctan.org/pkg/unicode-math)).

그리스 문자에서 나왔지만 별개의 문자인 수학 기호도 구별해야 한다. 합 기호 ∑(U+2211)와 대문자 시그마 Σ(U+03A3), 곱 기호 ∏(U+220F)와 Π는 다른 문자이고, LaTeX에서 `\sum`은 크기와 간격이 다른 큰 연산자, `\Sigma`는 글자다. 증분 기호 ∆(U+2206)와 델타 Δ, 라틴 d에서 온 편미분 ∂(δ가 아니다), 나블라 ∇, ε에서 나온 원소 기호 ∈, 그리고 φ와 무관한 공집합 ∅도 마찬가지다 ([Wikipedia: Greek letters used in mathematics…](https://en.wikipedia.org/wiki/Greek_letters_used_in_mathematics,_science,_and_engineering)). 단위 기호는 반대로 정리된다. 마이크로 기호 µ(U+00B5)와 옴 기호 Ω(U+2126)는 호환성 문자라서 정규화하면 그리스 문자 μ(U+03BC)와 Ω(U+03A9)로 바뀐다(µ는 호환 정규화 NFKC에서, Ω는 기본 정규화 NFC에서도) ([Unicode: Latin-1 Supplement](https://www.unicode.org/charts/PDF/U0080.pdf); [Unicode: Letterlike Symbols](https://www.unicode.org/charts/PDF/U2100.pdf)). PDF에서 복사한 수식에서 Σ와 ∑, µ와 μ가 몰래 바뀌는 일이 흔한 이유다.

코드에서는 그리스 문자를 대개 영문 이름으로 쓴다. scikit-learn의 `SGDClassifier`는 `alpha=0.0001, l1_ratio=0.15, epsilon=0.1, learning_rate='optimal', eta0=0.01, power_t=0.5`를 인자로 받고 ([scikit-learn SGDClassifier](https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.SGDClassifier.html)), 파이토치의 Adam 문서는 알고리즘 상자에서 "γ (lr), β1, β2 (betas), θ0 (params)"와 "λ (weight decay), ϵ (epsilon)"처럼 기호와 인자 이름을 짝지어 둔다(기본값 lr=1e−3, betas=(0.9, 0.999), eps=1e−08) ([PyTorch: Adam](https://docs.pytorch.org/docs/2.15/generated/torch.optim.Adam.html)). 파이썬은 그리스 문자 식별자를 허용하지만 "모든 식별자를 파싱할 때 NFKC 정규형으로 바꾼다" ([Python 언어 레퍼런스: 식별자](https://docs.python.org/3/reference/lexical_analysis.html#identifiers)). 그래서 `µ = 1.0`(마이크로 기호)으로 만든 변수를 `μ`(그리스 문자)로 읽을 수 있고, ϕ와 φ, 수학용 기울임 𝜂와 η도 같은 이름이 된다. ∑, ∂f, ∇f는 수학 기호라 식별자가 될 수 없고, `lambda`는 예약어라 변수 이름으로 쓸 수 없다. 이름을 영문으로 풀어 쓰는 것이 가장 안전하다.

## 6. 기호의 뜻은 글자가 아니라 분야와 저자가 정한다

### 대문자와 소문자는 남남이고, 표준은 물리량에만 있다

그리스 문자 하나에는 분야마다 열 가지가 넘는 관례적 의미가 있다. 위키백과의 목록은 먼저 "이런 맥락에서 대문자와 소문자는 서로 다르고 무관한 대상을 나타낸다"고 못 박고, 물리량 가운데 세기 성질(intensive)은 대개 소문자로, 크기 성질(extensive)은 대문자로 쓴다고 적는다. 삼각형의 각 α, β, γ가 맞은편 변 a, b, c와 짝을 이루는 관례도 소개한다 ([Wikipedia: Greek letters used in mathematics…](https://en.wikipedia.org/wiki/Greek_letters_used_in_mathematics,_science,_and_engineering)). DH 파라미터에서 링크 길이 aᵢ와 링크 비틀림 αᵢ가 짝을 이루는 것도 같은 "그리스 문자는 각, 라틴 문자는 길이" 패턴이다. 목록 전체를 훑으면 그리스 문자가 몰리는 곳이 세 군데 보인다. 각(α, β, γ, θ, φ, ψ), 이름 붙은 상수와 특수 함수(π, γ, φ, ζ, Γ), 그리고 추정하거나 조정하는 모수(μ, σ, β, θ, λ와 초매개변수 α, β, γ, ε, η, τ)이며, 관측 데이터(x, y)와 첨자에는 라틴 문자를 남겨 둔다. 이것은 규칙이 아니라 경향이다.

물리량에는 국제 표준이 있다. ISO 80000-1:2022는 국제단위계(SI)의 바탕이 되는 국제량체계(International System of Quantities, ISQ)와 양·단위의 기호를 다루며, 단위에 관해서는 "SI 브로슈어의 지침을 따라야 한다"고 적는다 ([ISO 80000-1:2022 샘플](https://cdn.standards.iteh.ai/samples/76921/7dc5d3e9e92a4c94b3885e113b65cd3d/ISO-80000-1-2022.pdf)). 그래도 물리에서조차 기호는 완전히 고정되지 않아서 점성은 η와 μ로, 비열비는 γ와 κ로 함께 쓰인다 ([Wikipedia: Greek letters used in mathematics…](https://en.wikipedia.org/wiki/Greek_letters_used_in_mathematics,_science,_and_engineering)). 단위 기호(Pa, Ω, Hz, sr)는 사실상 고정이지만 양의 기호는 강한 기본값일 뿐이고, ML의 초매개변수나 로봇의 DH 관례에는 표준이 아예 없어서 교재마다 다르다. 다음 표는 24자의 대표적인 의미를 분야별로 정리한 것이다.

| 문자 | 수학 | 물리·공학 (단위) | 통계·확률 | ML·DL | 로봇·제어 |
|---|---|---|---|---|---|
| Α α | 삼각형의 각, 그래프의 독립수 | 미세구조 상수, 각가속도(rad/s²), 열팽창 계수(K⁻¹), 열확산율(m²/s) | 유의수준(1종 오류율) | 스텝 크기(Adam, 서튼·바르토), 모멘텀(PDP, 굿펠로), SVM 쌍대 변수 αᵢ, scikit-learn의 규제 강도 `alpha` | DH 링크 비틀림 αᵢ |
| Β β | 베타 함수(B) | v/c, 열역학적 β=1/(k_BT), 트랜지스터 전류 이득 | 표준화 회귀계수, 2종 오류율 | Adam의 감쇠율 β₁, β₂ | — |
| Γ γ | Γ 감마 함수, γ 오일러–마스케로니 상수 | 로런츠 인자, 비열비, 감마선 | 감마 분포 | 강화학습 할인율 γ, 파이토치 문서의 학습률 γ | — |
| Δ δ | Δ 차분·라플라스 연산자, δ 크로네커·디랙 델타, ε–δ 논법 | Δ 변화량, δ± 부분 전하 | 비중심도 | 역전파 오차 신호 δ, TD 오차 δₜ, 굿펠로의 안정화 상수 δ | Δ 변위 (관절각 변화 Δθ 등) |
| Ε ε | 작은 양수, 레비-치비타 기호 | 유전율(F/m), 변형률, 방사율, 기전력 | 오차항 εᵢ | Adam의 ε=10⁻⁸, ε-탐욕 정책, 굿펠로의 학습률 ε, LMS 오차 εₖ | 수렴 허용 오차 |
| Ζ ζ | 리만 제타 함수 ζ(s) | 감쇠비(무차원), 제타 전위 | — | scikit-learn SVM의 슬랙 변수 ζᵢ, 굿펠로의 소프트플러스 ζ(·) | 서보·관절 제어 루프의 감쇠비 |
| Η η | 데데킨트 에타 함수, λ-계산의 η-변환 | 효율(무차원), 점성(Pa·s), 민코프스키 계량 η_μν, 매질의 고유 임피던스(Ω), 의사급속도 | 일반화 선형 모형의 선형 예측자, 효과 크기 η² | 학습률(PDP, 비숍), 서튼·바르토의 η(s)=방문 횟수 기댓값 | — |
| Θ θ | 각, 극좌표의 각, Θ 점근 표기(big-Θ) | 각변위(rad), 온위 | (일반적인 모수 θ†) | 모델 파라미터 θ | DH 관절각 θᵢ |
| Ι ι | 포함 사상 (드묾) | — | — | — | — |
| Κ κ | 곡률(m⁻¹), 행렬 조건수, 그래프 연결도 | 폰 카르만 상수, 유전 상수, 열전도율 | (코헨의 κ†) | 헤세 행렬의 조건수(수렴 속도) | 야코비 행렬의 조건수(조작성) |
| Λ λ | 고윳값, 라그랑주 승수, Λ 고윳값 대각행렬 | 파장(m), 붕괴 상수(s⁻¹), 선밀도 | 포아송 기댓값, 도착률·고장률 | 가중치 감쇠(L2) 강도, 적격 흔적 감쇠율 λ | — |
| Μ μ | 측도, 뫼비우스 함수 | 마이크로(10⁻⁶), 마찰 계수, 투자율(H/m), 점성, 화학 퍼텐셜 | 평균·기댓값 | 모멘텀(파이토치), μ-LMS 스텝 크기, 상태 분포 μ(s) | 마찰 계수 |
| Ν ν | 매칭 수, p-진 값매김 | 진동수(Hz), 동점성(m²/s), 포아송 비 | 자유도 | — | — |
| Ξ ξ | 리만 크사이 함수 | 반응 진행도 | — | SVM 슬랙 변수 ξᵢ (교재 관례†) | — |
| Ο ο | (거의 쓰지 않음) | — | — | — | — |
| Π π | π 원주율, Π 곱 연산자 | 파이 중간자, π 결합 | 모비율, 마르코프 연쇄의 상태 분포 | 강화학습 정책 π(a\|s) | — |
| Ρ ρ | 극·원통·구면 좌표의 반지름, 수렴 반경 | 밀도(kg/m³), 비저항(Ω·m) | 상관계수 | 굿펠로의 Adam 감쇠율 ρ₁·ρ₂, 중요도 샘플링 비율 ρₜ | — |
| Σ σ | Σ 합, σ 순열의 부호·약수 함수·행렬의 스펙트럼 | 응력(Pa), 전기전도도(S/m), 슈테판–볼츠만 상수, 산란 단면적 | 표준편차 σ, 공분산 행렬 Σ | 시그모이드 σ(·), 특잇값 σᵢ | — |
| Τ τ | τ=2π | 토크(N·m), 시간 상수(s), 전단 응력(Pa), 평균 수명 | 켄달의 τ, 정밀도(분산의 역수) | 파이토치 댐프닝 τ, 비숍의 반복 번호 τ, 검벨-소프트맥스 온도 τ | 관절 토크 τ (τ=JᵀF) |
| Υ υ | (거의 쓰지 않음) | — | — | — | — |
| Φ φ | 황금비 φ, 오일러 피 함수, 각 | 위상(rad), 전위(V), Φ 자속(Wb) | φ 표준정규 밀도, Φ 표준정규 누적분포 | 특징 사상·기저 함수 φ(x) | (롤·피치·요 각†) |
| Χ χ | 색칠수, 오일러 지표, 지시 함수 | 자기 감수율, 전기음성도 | χ·χ² 분포 | — | — |
| Ψ ψ | 디감마·폴리감마 함수 | 파동함수, 유선 함수 | — | — | (오일러 각†) |
| Ω ω | ω 첫 무한 서수·1의 세제곱근, Ω 점근적 하한(big-Ω) | ω 각속도·각진동수(rad/s), Ω 옴, Ω 입체각(sr) | ω 표본점, Ω 표본 공간 | — | 관절·물체의 각속도 ω |

출처: 수학·물리·통계 열은 [Wikipedia: Greek letters used in mathematics, science, and engineering](https://en.wikipedia.org/wiki/Greek_letters_used_in_mathematics,_science,_and_engineering)과 [Wikipedia: Eta](https://en.wikipedia.org/wiki/Eta), ML 열은 [Adam 논문](https://arxiv.org/pdf/1412.6980), [Goodfellow et al. 6장](https://www.deeplearningbook.org/contents/mlp.html)·[8장](https://www.deeplearningbook.org/contents/optimization.html), [PyTorch: SGD](https://docs.pytorch.org/docs/2.15/generated/torch.optim.SGD.html), [서튼·바르토 표기 요약](https://bss-osca.github.io/rl/misc/sutton-notation.pdf), [비숍 PRML §3.1.3](https://studizba.com/show/811375-35-bishop-cm-pattern-recognition-and.html), [위드로·레어 1990](https://isl.stanford.edu/people/widrow/papers/j199030years.pdf), [scikit-learn SVM 사용자 가이드](https://scikit-learn.org/stable/modules/svm.html), [공돌이의 수학정리노트: SVM](https://angeloyeo.github.io/2020/09/30/SVM.html), [Jang et al. 2017](https://arxiv.org/abs/1611.01144), 로봇 열은 [Wikipedia: Denavit–Hartenberg parameters](https://en.wikipedia.org/wiki/Denavit%E2%80%93Hartenberg_parameters)와 [Lynch & Park §5.4](https://modernrobotics.northwestern.edu/nu-gm-book-resource/5-4-manipulability/). 단위는 정의식에서 따라 나오는 표준 SI 단위다.

### η가 학습률이 된 계보

"η는 학습률"은 법칙이 아니라 계보다. 이번 조사에서 원문으로 확인한 표기를 모으면 다음과 같다.

| 출처 | 스텝 크기의 기호와 이름 | 같은 출처의 다른 기호 |
|---|---|---|
| 럼멜하트·힌턴·윌리엄스, ICS 보고서 8506 (1985) = 『PDP』 1권 8장 (1986) | **η**. "비례 상수가 우리 절차의 학습률(learning rate)이다", 일반화된 델타 규칙 Δw_ji = η δ_pj o_pi | 모멘텀 α: "대부분의 시뮬레이션에서 약 0.9" |
| 비숍, 『PRML』 (2006) §3.1.3 | **η**. w^(τ+1) = w^(τ) − η∇E_n, "τ는 반복 번호, η는 학습률 매개변수" | 반복 번호 τ, 기저 함수 벡터 φ_n |
| 토랄바·이솔라·프리먼, MIT 『Foundations of Computer Vision』 10장 | **η** | 모멘텀 μ: v ← μv − η∇J(θ) (J는 비용 함수) |
| 킹마·바, Adam (2015) | **α**. "Stepsize", 기본값 0.001 | 감쇠율 β₁=0.9, β₂=0.999, 안정화 상수 ε=10⁻⁸ |
| 서튼·바르토, 『강화학습』 2판 | **α, β**. "스텝 크기 매개변수" | 할인율 γ, 탐험 확률 ε, 흔적 감쇠율 λ, 정책 π, η(s)=방문 횟수 기댓값 |
| 위드로·레어 (1990) | **α** (원형인 α-LMS), **μ** (μ-LMS: W_{k+1} = W_k + 2μ ε_k X_k) | 오차 ε_k |
| 굿펠로 등, 『Deep Learning』 4·8장 | **ε**. 최적 보폭 ε\* = gᵀg/gᵀHg, SGD 수렴 조건 Σε_k = ∞ | 모멘텀 α, Adam 감쇠율 ρ₁·ρ₂, 안정화 상수 δ |
| 파이토치 SGD·Adam 문서 | **γ** (코드 인자 `lr`, 기본 1e−3) | 가중치 감쇠 λ, 모멘텀 μ, 댐프닝 τ |
| IBM의 경사 하강법 해설 | **"알파(alpha)"**: "학습률(스텝 크기, 알파라고도 함)" | — |

출처: [RHW ICS Report 8506](https://apps.dtic.mil/sti/pdfs/ADA164453.pdf)(스캔본이라 수식은 판독 재구성), [비숍 PRML §3.1.3](https://studizba.com/show/811375-35-bishop-cm-pattern-recognition-and.html)(제3자 사본), [MIT visionbook 10장](https://visionbook.mit.edu/gradient_descent.html), [Adam](https://arxiv.org/pdf/1412.6980), [서튼·바르토 표기 요약](https://bss-osca.github.io/rl/misc/sutton-notation.pdf), [위드로·레어](https://isl.stanford.edu/people/widrow/papers/j199030years.pdf), [Goodfellow et al. 4장](https://www.deeplearningbook.org/contents/numerical.html)·[8장](https://www.deeplearningbook.org/contents/optimization.html), [PyTorch: SGD](https://docs.pytorch.org/docs/2.15/generated/torch.optim.SGD.html), [IBM](https://www.ibm.com/think/topics/gradient-descent).

이번 조사에서 확인한 가장 이른 "학습률 η"는 1985년 럼멜하트·힌턴·윌리엄스의 보고서다. 이 보고서는 "학습률"이라는 말을 그 맥락에서 정의하면서 η를 모멘텀 α와 짝지었고, 이 보고서가 『PDP』(1986)의 한 장이 되었으며, 비숍의 교과서가 η를 이어받았다. 이것이 신경망 분야에서 η가 기본값이 된 가장 그럴듯한 경로다. 그러나 **왜 하필 η인지 설명한 출처는 없다.** "효율(efficiency)의 η에서 왔다"는 식의 설명은 근거 없는 추측이다. 계보는 다섯 갈래로 공존한다. 연결주의·패턴 인식(η: PDP, 비숍), 적응 신호처리(α에서 μ로: 위드로, 지금도 LMS 필터의 스텝 크기는 μ), 강화학습과 Adam 논문(α), 굿펠로 등의 교과서(학습률 ε, 모멘텀 α, 감쇠율 ρ, 안정화 상수 δ), 라이브러리 문서(코드 이름 `lr`, 파이토치 문서의 γ)다. 용어도 함께 갈려서 학습률(learning rate), 학습 상수(learning constant, 위드로·레어), 스텝 크기(stepsize, Adam), 스텝 크기 매개변수(step-size parameter, 서튼·바르토)가 모두 같은 손잡이를 가리킨다. Adam의 α에는 한 가지 단서가 붙는다. 갱신량이 m̂/√v̂ 꼴이라 킹마·바는 α를 "실제 스텝 크기를 대략 위에서 묶는 값"으로 설명하므로, 원래 그레이디언트에 곱하는 SGD의 학습률과 같은 뜻은 아니다 ([Adam](https://arxiv.org/pdf/1412.6980)).

어떤 글자로 쓰든 η의 안전한 크기는 곡률이 정한다. 이차함수 f=½xᵀAx−bᵀx(A는 대칭 양의 정부호, 고윳값 λ_min…λ_max)에 경사 하강을 하면 오차가 e_{k+1}=(I−ηA)e_k로 줄어들고, 모든 i에 대해 |1−ηλᵢ|<1이어야 하므로 **0<η<2/λ_max**, 가장 좋은 고정 학습률은 2/(λ_min+λ_max), 그때의 수렴률은 (κ−1)/(κ+1)이다. 앞선 보고서의 예제에서는 η<0.25, 최적 η=0.2, 수렴률 0.6이었다. 여기서 주의할 함정이 있다. 가중치 감쇠를 넣은 갱신 θ←θ−η(∇L+2λθ)의 λ는 규제 강도이고, η<2/λ_max의 λ는 헤세 행렬의 고윳값이다. **같은 글자가 같은 식 근처에서 전혀 다른 양을 가리킨다.**

### 물리학과 통계학의 η

학습률 밖의 η도 알아 두면 논문을 읽을 때 덜 놀란다. 위키백과의 에타 항목은 열역학의 카르노 열기관 효율, "출력 전력을 입력 전력으로 나눈" 전원 장치의 효율, 광검출기의 양자 효율, 유변학의 (동)점성, 상대성 이론의 평평한 시공간 계량(민코프스키 계량) η_μν, 매질의 전자기 임피던스, 입자물리의 에타 중간자와 의사급속도(pseudorapidity, 정면 충돌 방향과 수직이면 0), 우주론의 등각 시간을 든다. 통계학에서는 일반화 선형 모형(generalized linear model)의 선형 예측자, 효과 크기 η², 모집단 중앙값으로 쓰이고, 화학의 하프티시티, 경제학의 탄력성, λ-계산의 η-변환, 범주론의 단위 사상에도 쓰인다. 대문자 Η는 정보 이론의 엔트로피를 가리키는데, 엔탈피 H는 그리스 문자가 아니라 "heat"의 라틴 H일 가능성이 높다고 이 항목은 적는다 ([Wikipedia: Eta](https://en.wikipedia.org/wiki/Eta)). 정의식으로 쓰면 효율은 η=P_out/P_in(무차원)이고, 뉴턴 유체의 전단 법칙은 τ=η·du/dy(η의 단위는 Pa·s—여기서 τ는 또 전단 응력이다)이며, 매질의 고유 임피던스는 η=√(μ/ε)(단위 Ω—μ는 투자율, ε는 유전율)이다. 그리스 문자 세 개가 모두 물리량인 마지막 식이 이 절의 주제를 압축한다. 민코프스키 계량은 저자에 따라 diag(−1,1,1,1) 또는 diag(1,−1,−1,−1)로 부호 관례마저 다르다. ML 학습자에게 가장 흥미로운 것은 통계의 η다. 로지스틱 회귀를 일반화 선형 모형으로 쓰면 **선형 예측자 η=wᵀx+b가 바로 시그모이드에 들어가는 로짓**이다(12절). 효율의 η와 학습률의 η는 둘 다 무차원 배율이지만, 한쪽이 다른 쪽에서 왔다는 증거는 없다. 서튼·바르토는 η(s)를 "에피소드당 상태 s의 방문 횟수 기댓값"으로 써서 학습률과 전혀 다른 뜻으로 쓴다 ([서튼·바르토 표기 요약](https://bss-osca.github.io/rl/misc/sutton-notation.pdf)).

### 네 가지 맥락에서 겹치는 기호 풀기

학습자가 실제로 부딪히는 충돌은 다음과 같다. 모든 칸은 이번 조사에서 원전으로 확인한 용례이고, †만 원문 미확인 관례다.

| 기호 | 뜻 ① | 뜻 ② | 그 밖의 뜻 | 구별 단서 |
|---|---|---|---|---|
| η | 학습률 (PDP, 비숍) | 효율·점성 (물리) | GLM 선형 예측자, 방문 횟수 η(s) (서튼·바르토) | 그레이디언트에 곱해지면 학습률 |
| α | 스텝 크기 (Adam, 서튼·바르토, α-LMS) | 모멘텀 (PDP, 굿펠로) | DH 링크 비틀림, SVM 쌍대 변수 αᵢ, scikit-learn 규제 강도, 유의수준 | 이전 갱신량에 곱해지면 모멘텀, DH 표 안이면 각 |
| μ | 모멘텀 (파이토치, MIT visionbook) | LMS 스텝 크기 (위드로) | 평균, 마찰 계수, 화학 퍼텐셜, 상태 분포 μ(s) | σ와 짝을 이루면 평균 |
| ε | 학습률 (굿펠로) | 분모 안정화 상수 (Adam, 10⁻⁸) | LMS 오차 (위드로), ε-탐욕의 탐험 확률, 허용 오차 | 제곱근 옆 분모에 더해지면 안정화 상수 |
| γ | 학습률 (파이토치 문서) | 할인율 (강화학습) | 로런츠 인자, 비열비 | 거듭제곱 γᵏ로 보상에 붙으면 할인율 |
| λ | 고윳값 (λ_max) | 가중치 감쇠 강도 | 적격 흔적 감쇠율, 파장, 라그랑주 승수 | ‖w‖² 앞이면 규제, 행렬과 함께면 고윳값 |
| θ | 모델 파라미터 | DH 관절각 θᵢ | 극좌표 각 | 손실 f(θ)의 인자면 파라미터 |
| τ | 관절 토크 (N·m) | 온도 (검벨-소프트맥스) | 댐프닝 (파이토치), 반복 번호 (비숍), 시간 상수, 전단 응력 | 단위가 붙으면 물리량 |
| σ | 시그모이드 σ(·) | 표준편차 | 특잇값 σᵢ, 응력 | 괄호 속 인자를 받으면 함수 |
| φ | 특징 사상 φ(x) (SVM 커널) | 각·위상 | 표준정규 밀도 | 벡터를 받으면 특징 사상 |
| β | Adam 감쇠율 (0.9, 0.999) | 역온도 1/(kT) | 회귀계수, 전염병 모형의 감염률 | 0.9·0.999 근처면 감쇠율 |
| δ, Δ | 역전파 오차 신호 δ | 안정화 상수 δ (굿펠로) | 크로네커 델타, TD 오차, Δ 변화량·라플라시안 | 함수 앞 Δ는 라플라시안, 양 앞 Δ는 변화량 |
| ζ, ξ | 슬랙 변수 ζᵢ (scikit-learn) | 슬랙 변수 ξᵢ (교재 관례†) | ζ 감쇠비, 굿펠로의 소프트플러스 ζ(·) | SVM 제약식 우변의 1−ζᵢ면 슬랙 |
| κ | 조건수 | 곡률 | 열전도율, 유전 상수 | 행렬과 함께면 조건수 |
| Σ | 합 | 공분산 행렬 | — | 첨자 범위가 붙으면 합, 𝒩(μ, Σ) 안이면 공분산 |

같은 알고리즘이 출처마다 다른 글자로 쓰이는 대표 사례가 Adam이다.

| 같은 손잡이 | 킹마·바 (Adam 논문) | 굿펠로 등 (『Deep Learning』) | 파이토치 (문서 기호 / 코드 인자) |
|---|---|---|---|
| 스텝 크기 | α = 0.001 | ε (권장 0.001) | γ / `lr` = 1e−3 |
| 1차 모멘트 감쇠율 | β₁ = 0.9 | ρ₁ = 0.9 | β₁ / `betas[0]` = 0.9 |
| 2차 모멘트 감쇠율 | β₂ = 0.999 | ρ₂ = 0.999 | β₂ / `betas[1]` = 0.999 |
| 분모 안정화 상수 | ε = 10⁻⁸ | δ = 10⁻⁸ | ϵ / `eps` = 1e−08 |
| 파라미터 | θ | θ | θ / `params` |

출처: [Adam](https://arxiv.org/pdf/1412.6980), [Goodfellow et al. 8장](https://www.deeplearningbook.org/contents/optimization.html), [PyTorch: Adam](https://docs.pytorch.org/docs/2.15/generated/torch.optim.Adam.html). 굿펠로 등이 안정화 상수를 δ로 쓴 것은 ε를 이미 학습률에 썼기 때문으로 보인다.

학습자가 공부한 네 맥락으로 옮기면 이렇다. **경사 하강법**에서는 θ가 파라미터, 스텝 크기가 η·α·ε·γ 가운데 하나, 모멘텀이 α·μ·β₁ 가운데 하나, λ가 가중치 감쇠, κ와 λ_max가 수렴 속도와 안전한 학습률을 정한다. **SVM**에서는 scikit-learn의 원 문제 min ½wᵀw+CΣζᵢ에서 w가 법선, C가 규제의 역수, ζᵢ가 슬랙 변수, φ가 특징 사상이고 ([scikit-learn SVM 사용자 가이드](https://scikit-learn.org/stable/modules/svm.html)), 공돌이의 수학정리노트의 SVM 해설은 마진 2/‖w‖를 유도한 뒤 쌍대 문제의 라그랑주 승수를 αᵢ로, 커널을 K(xᵢ,xⱼ)로, 기저 변환을 φ(·)로 쓴다 ([공돌이의 수학정리노트: SVM](https://angeloyeo.github.io/2020/09/30/SVM.html)). 많은 교재는 슬랙 변수를 ζ 대신 ξᵢ로 쓰므로(†) 두 기호가 같은 것임을 알아 두면 된다. 여기서 α는 학습률이 아니고 φ는 각이 아니다. **트랜스포머**에서는 Attention(Q,K,V)=softmax(QKᵀ/√d_k)V의 √d_k가 고정된 온도 역할을 하고(9절), 기본 모델은 d_model=512, 머리 수 h=8, d_k=d_v=64다 ([Vaswani et al. 2017](https://arxiv.org/abs/1706.03762)). 소프트맥스 온도는 힌턴 등의 T, 홀츠먼 등의 t, 검벨-소프트맥스의 τ처럼 논문마다 글자가 다르다. **로봇 기구학**에서는 DH 파라미터 d(이전 z축을 따라 공통 법선까지의 거리), θ(이전 z축 둘레로 옛 x축에서 새 x축까지의 각, 관절각), r 또는 a(공통 법선의 길이), α(공통 법선 둘레로 옛 z축에서 새 z축까지의 각, 링크 비틀림)를 쓰는데, 위키백과는 "a라고 쓰는 경우 α와 혼동하지 말라"고 경고하고, 좌표계를 i번째 축에 두는 크레이그(Craig)의 수정 DH와 고전 DH가 공존한다고 적는다 ([Wikipedia: Denavit–Hartenberg parameters](https://en.wikipedia.org/wiki/Denavit%E2%80%93Hartenberg_parameters)). 각속도는 ω(rad/s), 관절 토크는 τ(N·m)이고, 정역학 관계 τ=JᵀF가 손끝 힘과 관절 토크를 잇는다 ([Lynch & Park §5.4](https://modernrobotics.northwestern.edu/nu-gm-book-resource/5-4-manipulability/)). 로봇 학습 논문에서는 관절각 θ와 신경망 가중치 θ, 토크 τ와 온도 τ가 한 문서에서 부딪히기 때문에, 저자들은 대개 관절 변수를 q로 바꿔 쓴다—앞선 보고서가 관절각을 q로 쓴 것도 같은 이유다.

기호를 푸는 순서는 다섯 단계로 정리된다. 첫째, **출처의 선언을 먼저 읽는다**. 표기 요약 쪽, 알고리즘 상자의 "Require:"·"input:" 줄, DH 표의 머리말이 답을 준다—Adam의 "Require: α: Stepsize", 파이토치의 "input: γ (lr), θ0 (params), λ (weight decay), μ (momentum), τ (dampening)", 서튼·바르토의 "대문자는 확률 변수, 소문자는 그 값" 규칙이 그런 선언이다 ([Adam](https://arxiv.org/pdf/1412.6980); [PyTorch: SGD](https://docs.pytorch.org/docs/2.15/generated/torch.optim.SGD.html); [서튼·바르토 표기 요약](https://bss-osca.github.io/rl/misc/sutton-notation.pdf)). 둘째, **대상의 종류**를 본다. σ(·)처럼 인자를 받으면 함수, μ 옆의 σ나 σ²는 표준편차, Σ에 첨자 범위가 있으면 합, 𝒩(μ, Σ) 안이면 공분산이다. 셋째, **식 속의 위치**를 본다. 그레이디언트에 곱해지면 스텝 크기, 이전 속도에 곱해지면 모멘텀, 제곱근 옆 분모에 더해지면 안정화 상수, ‖w‖² 앞이면 규제 강도, exp(z/τ)의 분모면 온도다. 넷째, **전형적인 크기**로 검산한다. 0.9는 모멘텀이나 1차 감쇠율, 0.999는 2차 감쇠율, 10⁻³은 스텝 크기, 10⁻⁸~10⁻⁶은 안정화 상수다(굿펠로는 Adam 10⁻⁸, RMSProp 10⁻⁶, AdaGrad 10⁻⁷을 권한다) ([Goodfellow et al. 8장](https://www.deeplearningbook.org/contents/optimization.html)). 다섯째, **분야**를 떠올린다. 로봇에서 θ, ω, τ는 rad, rad/s, N·m 단위의 물리량이지만 ML에서 θ는 추상적인 파라미터 벡터이고 τ는 대개 무차원 초매개변수다. 여러 논문을 비교할 때는 각 논문의 기호를 자기만의 표준 기호 집합(예: 스텝 크기는 언제나 η)으로 옮겨 적은 뒤 비교하면 혼동이 사라진다.

## 7. 소프트맥스는 점수를 볼츠만 분포로 바꾸는 '부드러운 arg max'다

### 지수로 키우고 합으로 나눈다

분류 신경망의 마지막 층은 클래스마다 실수 점수 하나씩, 곧 로짓(logit) 벡터 z를 낸다. 점수는 음수일 수도 있고 합도 제멋대로다. 이것을 확률로 쓰려면 세 가지가 필요하다. 모두 양수여야 하고, 합이 1이어야 하며, 점수의 순서가 유지되어야 한다. 소프트맥스는 가장 단순한 처방이다. 각 점수를 지수 함수로 양수로 만들고(지수 함수는 단조 증가라 순서도 지킨다), 전체 합으로 나눈다.

> softmax(z)ᵢ = e^{zᵢ} / Σⱼ e^{zⱼ}

위키백과는 소프트맥스가 K개의 실수를 K개 결과에 대한 확률분포로 바꾸며 각 출력이 0과 1 사이에 있고 합이 1이며 큰 입력일수록 큰 확률을 받는다고 설명하고, 이것이 로지스틱 함수를 여러 차원으로 일반화한 것으로 다항 로지스틱 회귀에 쓰인다고 적는다 ([Wikipedia: Softmax function](https://en.wikipedia.org/wiki/Softmax_function)). z=(2,1,0.1)이면 e^z=(7.389, 2.718, 1.105), 합이 11.2125이므로 **softmax(z)≈(0.659, 0.242, 0.099)**다. 순서가 보존되므로 argmax(softmax(z))=argmax(z)이고, 추론에서 1등 클래스만 필요하면 소프트맥스를 계산할 필요조차 없다(무작위 로짓 1만 행으로 확인했다). 확률이 필요할 때만 쓰면 된다.

왜 하필 지수일까? 지수는 점수의 "차이"를 확률의 "비"로 바꾼다: sᵢ/sⱼ=e^{zᵢ−zⱼ}. 로짓이 1 차이 나면 확률은 e≈2.718배 차이 난다. 로그를 취하면 log sᵢ=zᵢ−LSE(z)이므로, 로짓은 공통 상수 하나를 빼면 로그 확률이다. 『Deep Learning』은 선형 층이 z=Wᵀh+b, zᵢ=log P̃(y=i|x)를 내고 소프트맥스가 이를 지수화·정규화한다고 설명하며, 로짓을 "정규화되지 않은 로그 확률"이라 부른다 ([Goodfellow et al. §6.2.2.3](https://www.deeplearningbook.org/contents/mlp.html)). 파이토치의 `CrossEntropyLoss`도 입력으로 "각 클래스의 정규화되지 않은 로짓"을 기대한다 ([PyTorch: CrossEntropyLoss](https://docs.pytorch.org/docs/2.15/generated/torch.nn.CrossEntropyLoss.html)). 위키백과의 예 softmax(1,2,3,4,1,2,3)≈(0.024, 0.064, 0.175, 0.475, 0.024, 0.064, 0.175)에서는 가장 큰 4가 확률의 절반 가까이를 가져가지만, 입력에 0.1을 곱하면 (0.125, 0.138, 0.153, 0.169, …)로 평평해진다 ([Wikipedia: Softmax function](https://en.wikipedia.org/wiki/Softmax_function)).

이름은 엄밀히 말해 잘못 붙었다. 위키백과는 "소프트맥스는 매끄러운 최댓값이 아니다"라고 쓰며, 매끄러운 최댓값은 로그-합-지수(LogSumExp)이고 일부는 "softargmax"라는 이름을 선호한다고 적는다 ([Wikipedia: Softmax function](https://en.wikipedia.org/wiki/Softmax_function)). 『Deep Learning』도 소프트맥스가 "max보다 arg max에 더 가깝다"며 softargmax가 더 나은 이름이지만 관례가 굳었다고 쓴다 ([Goodfellow et al. §6.2.2.3](https://www.deeplearningbook.org/contents/mlp.html)). arg max를 원-핫(one-hot) 벡터로 쓰면 (1,0,0)이고, 소프트맥스는 그것의 부드러운 판 (0.659, 0.242, 0.099)이다—학습자가 아는 원-핫 인코딩이 바로 소프트맥스의 '딱딱한' 극한이다. 최댓값 '값'의 부드러운 판은 따로 있다. 같은 z에서 max(z)=2, **LSE(z)=log Σe^{zᵢ}=2.417(언제나 max 이상)**, sᵀz=1.570(언제나 max 이하, 『Deep Learning』이 말하는 소프트 최댓값)이다. 소프트맥스의 출력은 서로 경쟁한다. 합이 1이므로 하나가 커지면 나머지는 줄어들며, 『Deep Learning』은 이것을 대뇌 피질 뉴런의 측면 억제(lateral inhibition)에 비유하고 그 극단을 승자독식(winner-take-all)이라 부른다 ([Goodfellow et al. §6.2.2.3](https://www.deeplearningbook.org/contents/mlp.html)).

### 물리적 의미: 로짓은 음의 에너지, 분모는 분배 함수

통계역학에서 소프트맥스는 볼츠만(기브스) 분포 그 자체다. 위키백과에 따르면 이때 첨자는 미시 상태, 입력은 그 상태의 에너지, 분모는 분배 함수(partition function) Z이고, β는 "차가움(coldness)" 또는 열역학적 베타(역온도)라 불리며, 온도가 높을수록 분포는 균등하고 엔트로피가 커진다 ([Wikipedia: Softmax function](https://en.wikipedia.org/wiki/Softmax_function)). 분배 함수 항목은 "Z는 독일어 Zustandssumme('상태들의 합')의 머리글자"이고, Z가 정규화 상수 역할을 하며 지수 인자를 볼츠만 인자라 부르고 헬름홀츠 자유 에너지가 A=U−TS라고 설명한다 ([Wikipedia: Partition function](https://en.wikipedia.org/wiki/Partition_function_%28statistical_mechanics%29)). 번역 사전은 간단하다. pᵢ=e^{−Eᵢ/kT}/Z에서 zᵢ=−Eᵢ/kT로 두면 정확히 p=softmax(z)다. 따라서 **높은 점수는 낮은 에너지, 곧 더 그럴듯한 상태**이고, ML의 온도 T는 kT 역할을 하며, log Z=LSE(z)다. 엔트로피 S/k=−Σpᵢ ln pᵢ를 정리하면 자유 에너지 F=U−TS=−kT ln Z가 나오는데, 이것은 에너지들의 '부드러운 최솟값'이라서 T→0이면 바닥 상태 에너지 min E로 간다. "LSE는 부드러운 최댓값"이라는 사실의 물리판이다. 에너지 E=(0,1,2)(k=1)로 계산하면 다음과 같다.

| kT | p = softmax(−E/kT) | Z | F = −kT ln Z |
|---|---|---|---|
| 0.1 | (0.999955, 0.000045, ≈0) | 1.000045 | −0.000005 (→ min E = 0) |
| 1 | (0.665241, 0.244728, 0.090031) | 1.503215 | −0.407606 |
| 10 | (0.367165, 0.332225, 0.300610) | 2.723568 | −10.019428 |
| 1000 | (0.333667, 0.333333, 0.333000) | 2.997002 | −1097.61 |

모든 행에서 −kT ln Z와 U−TS가 소수점 여섯째 자리까지 일치한다. 낮은 온도에서는 바닥 상태가 확률을 독차지하고 높은 온도에서는 균등해진다. kT=1에서 p₀/p₁=2.718=e¹로 에너지 차이만이 비를 정한다. 모든 에너지에 5를 더해도 p는 그대로이고 F만 정확히 5 옮겨 간다. **에너지의 영점은 임의적이고 차이만 의미가 있다는 물리 원리가 바로 소프트맥스의 평행이동 불변성**이다. 요동도 같은 언어로 읽힌다. β=1에서 ln Z를 β로 두 번 미분한 값(유한차분 0.424405)은 에너지의 분산 0.424405와 같다. 분배 함수의 2계 미분이 요동이라는 이 사실은 8절에서 "소프트맥스의 야코비 행렬은 공분산 행렬"로 다시 나타난다.

### 같은 식이 네 번 발견되었다

이 식은 네 분야에서 따로 발견되었다. 첫째는 통계역학이다. 위키백과는 소프트맥스가 볼츠만의 1868년 논문에서 볼츠만 분포로 쓰였고 기브스가 1902년에 대중화했다고 적는다 ([Wikipedia: Softmax function](https://en.wikipedia.org/wiki/Softmax_function)). 둘째는 심리학의 선택 이론이다. 루스(R. Duncan Luce)는 1959년 『Individual Choice Behavior』에서 "한 항목을 다른 항목보다 고를 상대적 가능성은 후보군의 다른 항목에 영향받지 않는다"는 선택 공리, 곧 무관한 대안으로부터의 독립성(independence of irrelevant alternatives, IIA)을 내놓았고, 이 규칙은 "때로 소프트맥스 함수라 불리며" 상표 선택 같은 계량경제·마케팅 모델의 바탕이 되었다 ([Wikipedia: Luce's choice axiom](https://en.wikipedia.org/wiki/Luce%27s_choice_axiom)). IIA는 식에 그대로 보인다. sᵢ/sⱼ=e^{zᵢ−zⱼ}는 다른 선택지와 무관하므로, 효용 v=(2,1,0.1)에서 P(0)/P(1)=2.718은 세 번째 선택지가 있든 없든 같다. 셋째는 계량경제학이다. 맥패든(Daniel McFadden)은 1974년 조건부 로짓 분석을 내놓았고 "이산 선택 분석의 이론과 방법을 개발한 공로"로 2000년 헤크먼(James Heckman)과 노벨 경제학상을 나누었다 ([Wikipedia: Daniel McFadden](https://en.wikipedia.org/wiki/Daniel_McFadden)). 확률 효용의 관점에서 보면, 각 점수에 서로 독립인 검벨(Gumbel) 잡음을 더해 가장 큰 것을 고르는 '검벨-맥스 트릭'은 정확히 범주 분포의 표본을 준다 ([Jang, Gu & Poole 2017](https://arxiv.org/abs/1611.01144)). 200만 번 시뮬레이션하면 argmax(v+검벨)의 빈도는 (0.65903, 0.24226, 0.09871)로 softmax(v)=(0.65900, 0.24243, 0.09857)과 겹친다. "효용에 잡음이 낀 채 최댓값을 고르는 선택자"는 소프트맥스 확률로 고르는 셈이다.

넷째가 신경망이다. ML에서 "softmax"라는 이름은 **브라이들(John S. Bridle)이 1989년 학회에서 발표하고 1990년에 출간한 논문 두 편**에서 나왔다 ([Wikipedia: Softmax function](https://en.wikipedia.org/wiki/Softmax_function)). 그중 NIPS 2 논문은 출력 Q_j(x)=exp(V_j(x))/Σ_k exp(V_k(x))를 "정규화된 지수(Normalised Exponential)" 변환으로 소개하고 이것을 "로지스틱의 다입력 일반화"라 부르며, "입력값의 순위를 보존하고, 최댓값을 고르는 '승자독식' 연산의 미분 가능한 일반화이므로 우리는 이것을 soft max라 부르고 싶다"고 쓴다. "로지스틱처럼 트랜지스터 회로로 간단히 구현할 수 있다"는 말도 덧붙인다. 소속은 영국 그레이트 맬번의 왕립 신호 레이더 연구소(RSRE)였다 ([Bridle, NIPS 2 (1989/1990)](https://proceedings.nips.cc/paper_files/paper/1989/file/0336dcbab05b9d5ad24f4333c7658a0e-Paper.pdf)). 놀랍게도 브라이들은 이미 그레이디언트가 "출력 − 목표"(Q_j−b_j, b는 1-of-N 목표, 곧 원-핫)임을 보이고 "소프트맥스 출력 단과 1-of-N 상대 엔트로피 점수는 자연스러운 짝"이라 결론 내렸다 ([Bridle](https://proceedings.nips.cc/paper_files/paper/1989/file/0336dcbab05b9d5ad24f4333c7658a0e-Paper.pdf)). 오늘날의 "소프트맥스 + 크로스 엔트로피" 조합이 처음부터 짝으로 태어난 것이다. 한국어 위키백과도 첫 문장에서 "소프트맥스 함수는 로지스틱 함수의 다차원 일반화이다"라고 정의한다 ([한국어 위키백과: 소프트맥스 함수](https://ko.wikipedia.org/wiki/%EC%86%8C%ED%94%84%ED%8A%B8%EB%A7%A5%EC%8A%A4_%ED%95%A8%EC%88%98)).

### 평행이동 불변성, 온도, 로그-합-지수

소프트맥스의 성질은 셋으로 요약된다. 첫째, **모든 입력에 같은 상수를 더해도 출력이 변하지 않는다**: e^{zᵢ+c}/Σe^{zⱼ+c}=e^c e^{zᵢ}/(e^c Σe^{zⱼ}). 그래서 로짓의 합을 0으로 맞춰도 되지만, 상수를 곱하는 크기 조절에는 불변이 아니다 ([Wikipedia: Softmax function](https://en.wikipedia.org/wiki/Softmax_function); [Goodfellow et al. §6.2.2.3](https://www.deeplearningbook.org/contents/mlp.html)). 서튼·바르토는 이를 강화학습의 언어로 "한 행동의 다른 행동에 대한 상대적 선호만 중요하며, 모든 선호에 1000을 더해도 행동 확률은 변하지 않는다"고 쓴다 ([Sutton & Barto 2판 초안](https://web.stanford.edu/class/psych209/Readings/SuttonBartoIPRLBook2ndEd.pdf)). z에 −100, 5, 1000을 더해도 결과는 같았다. 결과적으로 로짓 n개의 자유도는 n−1이고, 『Deep Learning』은 n−1개면 충분하지만 실제로는 n개를 다 쓰는 과잉 매개화가 똑같이 잘 작동하고 더 단순하다고 적는다 ([Goodfellow et al. §6.2.2.3](https://www.deeplearningbook.org/contents/mlp.html)).

둘째, **온도(temperature) T로 나눈 softmax(z/T)가 날카로움을 조절한다.** T→0⁺이면 최댓값 성분만 남아 원-핫 arg max가 되고(동점이면 동점끼리 나눈다: z=(1,1,0), T=0.01이면 (0.5, 0.5, 0)), T→∞이면 1/n로 균등해진다 ([Wikipedia: Softmax function](https://en.wikipedia.org/wiki/Softmax_function)). z=(2,1,0.1)로 보면 다음과 같다(엔트로피의 최댓값은 ln 3=1.0986).

| T | softmax(z/T) | 엔트로피 | sᵀz |
|---|---|---|---|
| 0.01 | (1, 0, 0) | 0 | 2.000 (= max) |
| 0.5 | (0.864, 0.117, 0.019) | 0.454 | 1.846 |
| 1 | (0.659, 0.242, 0.099) | 0.847 | 1.570 |
| 2 | (0.502, 0.304, 0.194) | 1.026 | 1.327 |
| 10 | (0.366, 0.331, 0.303) | 1.096 | 1.094 |
| 10⁴ | (0.333, 0.333, 0.333) | 1.0986 | 1.033 (→ 평균) |

클래스가 둘이면 softmax(z₁,z₂)₁=1/(1+e^{−(z₁−z₂)})=σ(z₁−z₂)로 로지스틱 시그모이드가 된다(13절).

셋째, **소프트맥스는 로그-합-지수의 그레이디언트다.** 위키백과는 LSE를 "매끄러운 최댓값", RealSoftMax라 부르고, "LogSumExp의 그레이디언트가 소프트맥스 함수"이며 LSE는 볼록하고 그 볼록 켤레(convex conjugate)는 음의 엔트로피라고 적는다 ([Wikipedia: LogSumExp](https://en.wikipedia.org/wiki/LogSumExp)). e^{max}≤Σe^{zᵢ}≤n·e^{max}에서 로그를 취하면 **max(z)≤LSE(z)≤max(z)+log n**이다. z=(2,1,0.1)이면 2≤2.417≤3.099, 모두 같은 (1,1,1)이면 상계 1+ln 3=2.0986에 정확히 닿고, (10,0,0)이면 10.000091로 max에 붙는다. 온도를 넣은 T·LSE(z/T)는 [max, max+T log n] 안에 있어 T→0이면 max가 된다. 그래서 "soft arg max"라는 말은 정확한 뜻을 갖는다. 딱딱한 max의 (부분)그레이디언트가 원-핫 arg max이듯, 매끄러운 max(LSE)의 그레이디언트가 소프트맥스다. 로그 소프트맥스는 log softmax(z)=z−LSE(z)=(−0.417, −1.417, −2.317)로 바로 계산된다. 같은 사실을 최적화로 읽을 수도 있다. 확률 벡터 p 가운데 pᵀz+T·H(p)(H는 엔트로피)를 최대화하는 유일한 p가 softmax(z/T)이고 그 최댓값이 T·LSE(z/T)다. T=1에서 소프트맥스의 목적함수 값은 2.417030=LSE였고, 무작위 확률 벡터 40만 개 중 최고는 2.417027로 이를 넘지 못했다. 물리로 옮기면 자유 에너지 ⟨E⟩−TS의 최소화(기브스 변분 원리)다. **소프트맥스는 높은 점수를 선호하되 그 밖에는 가장 덜 단정하는(엔트로피가 가장 큰) 분포이고, 온도는 '점수'와 '불확실성' 사이의 환율이다.**

## 8. 소프트맥스의 야코비 행렬식은 늘 0이고, 크로스 엔트로피를 만나면 s−y만 남는다

### 야코비 행렬식이 언제나 0인 이유

앞선 보고서에서 다룬 야코비 행렬을 소프트맥스에 적용해 보자. sᵢ=e^{zᵢ}/Z, ∂Z/∂zⱼ=e^{zⱼ}이므로 몫의 미분법으로 ∂sᵢ/∂zⱼ=(δᵢⱼe^{zᵢ}Z−e^{zᵢ}e^{zⱼ})/Z²=**sᵢ(δᵢⱼ−sⱼ)**, 행렬로는 **J=diag(s)−ssᵀ**이고 대칭이다. z=(2,1,0.1)이면

> J ≈ [[0.2247, −0.1598, −0.0650], [−0.1598, 0.1837, −0.0239], [−0.0650, −0.0239, 0.0889]]

이고(유한차분과의 차이 7.9×10⁻¹¹), 고윳값은 (0, 0.1279, 0.3693), J·1=0, 랭크 2, 행렬식은 2.2×10⁻¹⁹로 수치적으로 0이다. 무작위 6차원 예에서도 랭크 5, 행렬식 2.1×10⁻²⁸이었다. **행렬식이 언제나 0인 이유는 평행이동 불변성이다.** s(z+c·1)=s(z)이므로 방향 1=(1,…,1)로의 방향 미분이 0이고, 이것이 곧 J·1=0이다(각 행의 합이 sᵢ−sᵢΣⱼsⱼ=0). 앞선 보고서는 "det=0은 국소 선형 사상이 한 방향을 짓눌렀다는 뜻"이라고 정리했는데, 소프트맥스가 짓누르는 방향은 정확히 "모든 점수를 똑같이 올리기"다. 기하학적으로 소프트맥스는 ℝⁿ을 합이 1인 확률 벡터들의 (n−1)차원 열린 단체(simplex) 위로 보내므로 야코비 행렬이 꽉 찬 랭크일 수 없다(랭크는 후속 보고서에서 다룬다). 로짓의 '전체 수준'이라는 정보가 버려지는 것이고, 그래서 n−1개의 로짓이면 충분하며, 클래스가 둘이면 로짓 하나를 0으로 고정해 시그모이드 하나로 줄일 수 있다.

J는 확률적 의미도 갖는다. 아무 벡터 v에 대해 vᵀJv=Σsᵢvᵢ²−(Σsᵢvᵢ)²=Var_{i∼s}(vᵢ)≥0이므로 J는 양의 준정부호이며, 정확히 원-핫 확률 벡터 Y∼Categorical(s)의 공분산 행렬이다(E[Y]=s, E[YYᵀ]=diag(s)). 원-핫 표본 100만 개의 공분산은 J와 소수 셋째 자리까지 맞았다(0.224858 대 0.224719). 또 ∇LSE=s이므로 J는 LSE의 헤세 행렬이고, 그래서 LSE는 볼록하다—7절의 "ln Z의 2계 미분 = 요동"과 정확히 같은 사실이다. 이 행렬은 포화(saturation)도 보여 준다. z=(10,0,0)이면 s≈(0.999909, 0.000045, 0.000045)이고 ‖J‖\_F=1.4×10⁻⁴로, z=(2,1,0.1)의 0.391보다 수천 배 작다. 출력이 원-핫에 가까워지면 J→0이 되어, J를 거쳐 로짓에 닿는 손실은 그레이디언트를 잃는다. 클래스가 둘이면 J=s₁s₂[[1,−1],[−1,1]]이고 s₁s₂=σ′(z₁−z₂)다(z₁−z₂=1.7이면 둘 다 0.130606).

### s−y: 로그가 지수를 지운다

이제 크로스 엔트로피(cross-entropy) L=−Σₖyₖ log sₖ를 붙이자(y는 원-핫이거나 합이 1인 확률 벡터). log sₖ=zₖ−LSE(z)이고 Σyₖ=1이므로 L=−yᵀz+LSE(z), 따라서

> ∇\_z L = s − y

다. 연쇄 법칙으로 보면 (−yₖ/sₖ)·sₖ(δₖⱼ−sⱼ)에서 **로그가 만든 1/sₖ가 야코비 행렬의 sₖ를 정확히 지워**, J의 포화가 그레이디언트에 전달되지 않는다. 『Deep Learning』은 이를 "로그 우도의 로그가 지수를 되돌린다"고 설명한다. zᵢ 항은 포화하지 않아 답이 크게 틀려도 학습이 계속되지만, 제곱 오차처럼 지수를 지울 로그가 없는 목적 함수는 지수의 인자가 매우 음수가 될 때 그레이디언트를 잃는다 ([Goodfellow et al. §6.2.2.3](https://www.deeplearningbook.org/contents/mlp.html)). z=(2,1,0.1)이고 정답이 클래스 1(y=(0,1,0))이면 L=−log 0.242433=1.417030이고, 그레이디언트는 유한차분·공식·연쇄 법칙이 모두 **s−y=(0.659, −0.758, 0.099)**로 일치한다. 경사 하강은 그레이디언트를 빼므로 정답 로짓은 올라가고(sᶜ−1<0), 나머지 로짓은 현재 확률에 비례해 내려간다. 성분의 합은 0이어서 그레이디언트는 1과 수직이다—평행이동 불변성과 일관된다. 소프트 레이블 y=(0.7, 0.2, 0.1)이면 그레이디언트는 (−0.041, 0.042, −0.001)이다. 정답이 클래스 c인 원-핫이면 L=LSE(z)−z_c라서, 파이토치는 원-핫 벡터를 만들지 않고 정수 클래스 인덱스만으로 계산하며 문서도 클래스 인덱스 타깃이 "일반적으로 성능이 더 좋다"고 적는다 ([PyTorch: CrossEntropyLoss](https://docs.pytorch.org/docs/2.15/generated/torch.nn.CrossEntropyLoss.html)). 로짓에 대한 L의 헤세 행렬은 y와 무관하게 J(양의 준정부호)이므로 소프트맥스+크로스 엔트로피는 로짓에 대해 볼록하고, z=Wx인 다항 로지스틱 회귀는 W에 대해 볼록하다.

손실을 잘못 고르면 차이가 극적이다. z=(10,0,0)인데 정답이 클래스 2인 '확신에 찬 오답'에서 크로스 엔트로피의 그레이디언트는 (0.999909, 0.000045, −0.999955), 노름 1.414이지만, 소프트맥스 출력에 평균제곱오차를 붙인 그레이디언트 Jᵀ(s−y)는 (0.000136, −0.000045, −0.000091), 노름 0.00017로 **약 8,300배 작다**. 『Deep Learning』이 경고한 그레이디언트 소실이다. 같은 "출력 − 목표" 구조는 다른 곳에서도 반복된다. 지식 증류의 ∂C/∂zᵢ=(1/T)(qᵢ−pᵢ) ([Hinton, Vinyals & Dean 2015](https://arxiv.org/abs/1503.02531))와 정책 그레이디언트의 ∇log π(a)=one_hot(a)−π(9절)가 그 예다.

### 최댓값을 빼고, 로그는 따로 계산한다

수식은 옳아도 컴퓨터에서는 깨질 수 있다. 『Deep Learning』 4.1절은 모든 xᵢ가 같은 상수 c일 때 해석적인 답은 1/n이지만, c가 매우 음수면 exp(c)가 언더플로해 0/0이 되고 매우 크면 오버플로한다고 지적한다. 해결책은 z=x−maxᵢxᵢ로 바꿔 계산하는 것이다. 평행이동 불변성 덕분에 답은 그대로이고, 가장 큰 지수 인자가 0이라 오버플로가 없으며, 분모의 한 항이 1이라 0으로 나눌 일도 없다. 그래도 log(softmax(x))는 분자의 언더플로 때문에 −∞가 될 수 있으므로 같은 요령으로 안정적인 log-softmax를 따로 구현해야 한다 ([Goodfellow et al. §4.1](https://www.deeplearningbook.org/contents/numerical.html)). 위키백과는 최댓값을 빼는 방식을 "safe softmax"라 부르고 GPU에서 어텐션을 효율적으로 계산하는 FlashAttention을 언급한다 ([Wikipedia: Softmax function](https://en.wikipedia.org/wiki/Softmax_function)). z=(1000,1001,1002)를 그대로 지수화하면 (inf, inf, inf)라서 결과가 (nan, nan, nan)이지만, 최댓값을 빼면 (0.0900, 0.2447, 0.6652)로 softmax(0,1,2)와 같다. LSE도 그대로 계산하면 inf지만 안정판은 1002.4076이다. log(softmax([0,1000]))은 e^{−1000}이 0으로 언더플로해 (−∞, 0)이 되지만 log_softmax는 (−1000, 0)을 정확히 준다. exp가 넘치는 경계는 float16에서 지수 인자 11.09, float32에서 88.72, float64에서 709.78이므로, **반정밀도에서는 로짓이 11만 넘어도 exp가 넘친다**.

그래서 프레임워크는 소프트맥스와 크로스 엔트로피를 묶는다. 파이토치의 `nn.CrossEntropyLoss`는 정규화되지 않은 로짓을 받고 "LogSoftmax 뒤에 NLLLoss를 적용한 것과 동등"하며, 타깃으로 클래스 인덱스나 클래스 확률을 받고 레이블 스무딩(label_smoothing) 옵션을 둔다 ([PyTorch: CrossEntropyLoss](https://docs.pytorch.org/docs/2.15/generated/torch.nn.CrossEntropyLoss.html)). 케라스의 `CategoricalCrossentropy`(원-핫 레이블)와 `SparseCategoricalCrossentropy`(정수 레이블)는 기본값이 `from_logits=False`, 곧 "y_pred가 확률분포를 담고 있다고 가정"하므로 모델이 로짓을 내면 `from_logits=True`로 바꿔야 한다 ([Keras: Probabilistic losses](https://keras.io/api/losses/probabilistic_losses/)). 흔한 실수는 다섯 가지다. 소프트맥스를 두 번 쓰면 (0.448, 0.296, 0.256)으로 분포가 평평해진다. 소프트맥스 출력을 `CrossEntropyLoss`에 넣으면 완벽한 원-핫이 들어가도 손실이 log(1+(n−1)/e) 아래로 내려가지 못하고(n=3에서 0.551, n=10에서 1.461, n=1000에서 5.909), 확신에 찬 오답 z=(5,0,−5)·정답 2에서 그레이디언트 노름이 1.409 대신 0.00343으로 약 411배 작아져 학습이 기어간다. log(softmax(x))는 −∞와 NaN을 만들고, 소프트맥스 출력에 평균제곱오차를 쓰면 그레이디언트가 소실된다. 마지막으로 소프트맥스 출력을 그대로 믿으면 안 된다. 궈(Guo) 등은 "현대 신경망은 10년 전과 달리 보정(calibration)이 나쁘다"고 보이고, 깊이·폭·가중치 감쇠·배치 정규화가 보정에 영향을 주며 "온도 스케일링(temperature scaling)—플랫 스케일링의 단일 매개변수판—이 놀랍도록 효과적"이라고 보고했다 ([Guo et al. 2017](https://arxiv.org/abs/1706.04599)). T>0인 온도는 로짓의 순서를 바꾸지 않으므로 예측 클래스와 정확도는 그대로 두고 확률만 고친다.

## 9. 분류에서 어텐션까지, 소프트맥스의 쓰임새는 '온도' 하나로 이어진다

**분류**에서 소프트맥스는 마지막 활성화 함수로서 출력을 클래스 확률로 정규화하고 대개 로그 손실(크로스 엔트로피)로 학습하며, 다항 로지스틱 회귀·다중 클래스 선형 판별 분석·나이브 베이즈에도 쓰인다 ([Wikipedia: Softmax function](https://en.wikipedia.org/wiki/Softmax_function)). 케라스의 `CategoricalCrossentropy`가 레이블을 "원-핫 표현"으로 기대하는 것도 소프트맥스가 서로 배타적인 클래스 하나를 고르는 모델이기 때문이다 ([Keras: Probabilistic losses](https://keras.io/api/losses/probabilistic_losses/)). 한 표본에 레이블이 여럿 붙을 수 있는 다중 레이블 문제에는 맞지 않는다. 같은 z=(2,1,0.1)에 독립적인 시그모이드를 쓰면 (0.881, 0.731, 0.525)로 합이 2.137이 되어 각 레이블을 따로 판단한다(12절).

**어텐션**에서는 소프트맥스가 질의와 키의 유사도를 가중치로 바꾼다. 바스와니(Vaswani) 등의 트랜스포머 논문은 Attention(Q,K,V)=softmax(QKᵀ/√d_k)V로 정의하고, 내적 어텐션이 최적화된 행렬 곱 덕분에 덧셈 어텐션보다 빠르고 메모리 효율적이지만 d_k가 크면 스케일링 없는 내적 어텐션이 덧셈 어텐션보다 못하다고 적는다. 저자들은 d_k가 크면 내적의 크기가 커져 "소프트맥스를 그레이디언트가 극히 작은 영역으로 밀어 넣는다"고 의심하고 1/√d_k로 스케일하며, 각주에서 q와 k의 성분이 평균 0·분산 1인 독립 확률변수라면 q·k의 평균은 0, 분산은 d_k라고 설명한다. 기본 모델은 d_model=512, 머리 8개, d_k=d_v=64이고, 디코더의 출력은 학습된 선형 층과 소프트맥스를 거쳐 다음 토큰의 확률이 된다 ([Vaswani et al. 2017](https://arxiv.org/abs/1706.03762)). 논리는 4절의 노름 계산 그대로다. q·k=Σqᵢkᵢ의 각 항은 분산이 1이므로 합의 분산은 d_k, 표준편차는 √d_k이고, √d_k로 나누면 분산이 1로 돌아온다. d_k=64에서 시뮬레이션한 분산은 64.08이었고 8로 나누니 1.001이 되었다. 질의 하나에 키 16개를 두고 3,000번 반복하면 차이가 분명하다(균등 분포의 엔트로피는 2.773).

| d_k | 스케일링 | 로짓 표준편차 | 최대 가중치 평균 | 최대 가중치 0.99 초과 비율 | 엔트로피 평균 | ‖J‖\_F 중앙값 |
|---|---|---|---|---|---|---|
| 4 | 없음 | 1.80 | 0.428 | 0.2% | 1.759 | 0.334 |
| 4 | ÷√d_k | 0.90 | 0.238 | 0% | 2.372 | 0.295 |
| 64 | 없음 | 7.56 | 0.846 | 28.7% | 0.410 | 0.115 |
| 64 | ÷√d_k | 0.95 | 0.245 | 0% | 2.359 | 0.304 |
| 512 | 없음 | 21.57 | 0.949 | 69.2% | 0.126 | 0.00046 |
| 512 | ÷√d_k | 0.96 | 0.246 | 0% | 2.356 | 0.304 |

d_k=512에서 스케일링하지 않으면 행의 69%가 사실상 원-핫이 되고 소프트맥스 야코비 행렬의 노름이 약 660배 작아진다—바스와니 등이 말한 "극히 작은 그레이디언트"의 실체다. Q와 K의 그레이디언트는 오직 8절의 J를 거쳐서만 흐르기 때문이다. 스케일링하면 통계가 d_k와 무관해진다. **1/√d_k는 소프트맥스를 반응하는 영역에 붙잡아 두는 고정된 온도 T=√d_k**인 셈이다.

**언어 모델의 샘플링**에서는 온도가 다양성의 손잡이다. 홀츠먼(Holtzman) 등은 샘플링 분포를 p(x=V_l|x_{1:i−1})=exp(u_l/t)/Σ exp(u_l′/t)로 쓰고, t∈[0,1)이 "분포를 높은 확률의 사건 쪽으로 치우치게 한다"고 설명하며, 온도 샘플링의 출처로 볼츠만 머신 논문(Ackley et al. 1985)을 든다. 또 "온도를 낮추면 생성 품질은 좋아지지만 다양성을 대가로 치른다"고 정리한다 ([Holtzman et al. 2020](https://arxiv.org/abs/1904.09751)). 로짓 (4, 3, 2, 0.5, −1)로 보면 T=0.2에서 (0.993, 0.007, 0, 0, 0)·엔트로피 0.041, T=1에서 (0.649, 0.239, 0.088, 0.020, 0.004)·0.937, T=3에서 (0.366, 0.262, 0.188, 0.114, 0.069)·1.466이다. 탐욕적 디코딩(greedy decoding)은 T→0⁺의 극한, 곧 통계역학의 "냉각"이다.

**지식 증류(knowledge distillation)**에서는 온도가 숨은 정보를 드러낸다. 힌턴(Hinton)·비냘스(Vinyals)·딘(Dean)은 qᵢ=exp(zᵢ/T)/Σexp(zⱼ/T)에서 "T를 높이면 클래스에 대한 확률분포가 부드러워진다"고 쓰고, 숫자 2의 어떤 이미지가 "3일 확률 10⁻⁶, 7일 확률 10⁻⁹"를 받는다는 예를 든다. 이런 작은 확률이 클래스 사이의 유사성을 담고 있지만 T=1의 크로스 엔트로피에는 거의 영향을 주지 못하며, BMW를 쓰레기 트럭으로 착각할 확률은 작아도 당근으로 착각할 확률보다 "몇 배나 크다". 부드러운 목표의 그레이디언트는 1/T²로 줄어들므로 T²를 곱해야 하고, ∂C/∂zᵢ=(1/T)(qᵢ−pᵢ)이며, MNIST에서 은닉 유닛이 30개일 때 "2.5에서 4 사이의 온도"가 가장 좋았다 ([Hinton, Vinyals & Dean 2015](https://arxiv.org/abs/1503.02531)). 교사 로짓 (10, 5, 1, −2)는 T=1에서 (0.9932, 0.0067, 0.0001, 0.0000)으로 '어두운 지식(dark knowledge)'이 거의 안 보이지만, T=5에서 (0.616, 0.227, 0.102, 0.056)으로 드러난다. 그레이디언트 노름에 T²를 곱한 값은 T=1, 2, 5, 20, 100에서 0.170, 0.649, 1.176, 1.207, 1.160으로 약 1.2에 수렴해 1/T² 법칙을 확인해 준다.

**강화학습**에서는 소프트맥스가 탐험 규칙이다. 위키백과는 소프트맥스가 온도를 써서 행동 가치를 행동 확률로 바꾸며, 높은 온도에서는 행동들이 거의 같은 확률을, 낮은 온도에서는 가장 가치가 큰 행동이 확률 1에 가까워진다고 적는다 ([Wikipedia: Softmax function](https://en.wikipedia.org/wiki/Softmax_function)). 서튼·바르토의 그레이디언트 밴딧은 πₜ(a)=e^{Hₜ(a)}/Σ_b e^{Hₜ(b)}를 "소프트맥스 분포(곧 기브스 또는 볼츠만 분포)"라 부르고, "선호가 클수록 그 행동을 자주 하지만 선호 자체는 보상으로 해석되지 않는다"고 쓴다 ([Sutton & Barto 2판 초안](https://web.stanford.edu/class/psych209/Readings/SuttonBartoIPRLBook2ndEd.pdf)). 행동 가치 Q=(1.0, 1.5, 0.5)에서 온도 τ=0.5의 소프트맥스 정책은 (0.245, 0.665, 0.090)이지만 ε=0.1인 ε-탐욕 정책은 (0.033, 0.933, 0.033)으로 두 번째로 좋은 행동과 가장 나쁜 행동을 똑같이 취급한다. 소프트맥스는 비탐욕 행동도 가치 순서대로 고른다. 정책의 로그 확률 그레이디언트는 ∇\_H log π(a)=one_hot(a)−π로(유한차분으로 확인), 8절의 s−y와 같은 구조에 보상 가중치를 곱한 것이 그레이디언트 밴딧과 REINFORCE류 정책 그레이디언트의 갱신이다.

**대안**도 있다. 위키백과는 트리(흔히 허프먼 트리)를 써서 잎의 확률을 경로 위 확률의 곱으로 만드는 계층적 소프트맥스(Morin & Bengio 2005), 표본 추출 기반 손실, 희소한 확률을 내는 스파스맥스(sparsemax)와 α-엔트맥스, 이산 분포의 표본 추출을 미분 가능하게 만드는 검벨-소프트맥스를 든다 ([Wikipedia: Softmax function](https://en.wikipedia.org/wiki/Softmax_function)). 스파스맥스는 마르틴스(Martins)·아스투디요(Astudillo)가 ICML 2016에서 제안했다 ([PMLR](https://proceedings.mlr.press/v48/martins16.html)). 확률 단체 위로의 유클리드 사영으로 계산하면 z=(1, 0.8, 0.1)에서 소프트맥스가 (0.449, 0.368, 0.183)인 반면 스파스맥스는 (0.6, 0.4, 0)으로 정확한 0을 낸다. 검벨-소프트맥스는 "arg max의 연속적이고 미분 가능한 근사로서 소프트맥스 함수를 쓰며", τ→0이면 표본이 원-핫이 되고 τ→∞면 균등해지며, 순방향에서는 arg max로 이산화하고 역방향에서는 연속 근사를 쓰는 직통(straight-through) 변형이 있고, 매디슨(Maddison) 등이 같은 분포를 '콘크리트 분포'라는 이름으로 독립적으로 발견했다 ([Jang, Gu & Poole 2017](https://arxiv.org/abs/1611.01144)).

이 모든 쓰임을 꿰는 것은 **온도 하나**다. 물리의 kT, 보정의 온도 스케일링, 어텐션의 √d_k, 언어 모델 샘플링의 t, 증류의 T, 강화학습 탐험의 τ, 검벨 완화의 τ는 모두 같은 손잡이이고, 어디서든 T→0은 딱딱한 arg max(탐욕적 선택)를, T→∞는 균등 분포를 돌려준다. 글자만 T, t, τ, 그리고 물리의 β=1/T로 제각각이라서—β가 Adam의 감쇠율과도 겹치므로—6절의 "선언을 먼저 읽어라"가 여기서도 통한다.

## 10. 시그모이드는 모양의 이름이고, 로지스틱 함수는 그 대표 선수다

### S자 곡선의 가족

조광기 스위치를 떠올려 보자. 손잡이를 돌리면 불빛이 어둠에서 밝음으로 넘어가는데, 처음과 끝에서는 거의 변하지 않고 가운데에서 빠르게 변한다. 양 끝이 수평선에 붙고(점근선) 가운데가 가장 가파르며 휘어지는 방향이 한 번 바뀌는(변곡점) 이 S자 곡선이 시그모이드다. 위키백과는 "시그모이드 함수는 그래프가 특징적인 S자 곡선, 곧 시그모이드 곡선을 그리는 모든 수학 함수"라고 정의하고, 대개 모든 실수에서 정의되고 유계이며 미분 가능하고 모든 점에서 도함수가 양수인 함수, 도함수가 종 모양인 함수(거꾸로 종 모양의 음이 아닌 함수를 적분하면 시그모이드가 된다), 어떤 점의 왼쪽에서 볼록하고 오른쪽에서 오목하며 두 수평 점근선에 갇힌 함수라고 설명한다 ([Wikipedia: Sigmoid function](https://en.wikipedia.org/wiki/Sigmoid_function)). 한국어 위키백과도 "시그모이드 함수는 S자형 곡선 또는 시그모이드 곡선을 갖는 수학 함수이다"로 시작한다 ([한국어 위키백과: 시그모이드 함수](https://ko.wikipedia.org/wiki/%EC%8B%9C%EA%B7%B8%EB%AA%A8%EC%9D%B4%EB%93%9C_%ED%95%A8%EC%88%98)). 즉 **시그모이드는 특정 함수가 아니라 모양의 이름**이다. 많은 누적분포함수가 시그모이드이고(정규분포의 오차 함수, 코시 분포의 아크탄젠트), 가족에는 로지스틱 함수, 쌍곡탄젠트(위키백과의 표현으로 "평행이동하고 크기를 바꾼 로지스틱 함수"), 아크탄젠트, 구데르만 함수, 오차 함수, 일반화 로지스틱 함수, 스무스스텝, x/√(1+x²) 같은 대수 함수가 있다. 다만 인공신경망 같은 분야에서는 "'시그모이드 함수'라는 말을 '로지스틱 함수'의 동의어로 쓴다." 계산을 아끼려는 꺾은선 모양의 "하드 시그모이드"도 쓰이고, 바깥 세계에서는 생화학·약리학의 힐(Hill) 방정식, 아날로그 클리핑을 흉내 내는 오디오 웨이브셰이퍼, 그래픽스의 부드러운 혼합, 차선 변경 궤적, 강산–강염기 적정 곡선이 모두 시그모이드다 ([Wikipedia: Sigmoid function](https://en.wikipedia.org/wiki/Sigmoid_function)).

가족 구성원은 점근선에 다가가는 속도가 다르다. 각 함수를 치역 (−1,1), 원점 기울기 1로 맞춘 뒤 점근선까지 남은 거리 1−f(x)를 재면 다음과 같다.

| 함수 (정규화) | x=1 | x=2 | x=5 |
|---|---|---|---|
| 오차 함수 erf(√π·x/2) | 0.210 | 0.0122 | 3.7×10⁻¹⁰ |
| tanh(x) = 2σ(2x)−1 | 0.238 | 0.0360 | 9.1×10⁻⁵ |
| 구데르만 (2/π)·gd(πx/2) | 0.261 | 0.0550 | 4.9×10⁻⁴ |
| 대수 함수 x/√(1+x²) | 0.293 | 0.106 | 0.0194 |
| 아크탄젠트 (2/π)·arctan(πx/2) | 0.361 | 0.196 | 0.0806 |

정규분포형이 가장 빨리 포화하고(가우스 꼬리), 로지스틱과 tanh는 지수적으로, 대수 함수와 아크탄젠트는 다항식 속도로만 다가간다("두꺼운 꼬리"). 쓰임새는 치역이 가른다. 로지스틱은 (0,1)이라 확률과 게이트 값에, tanh는 (−1,1)로 0을 중심에 두어 은닉 활성화에 어울린다. 모든 시그모이드가 점대칭인 것도 아니다. 곰페르츠(Gompertz) 곡선 y=exp(−b·e^{−ct})의 변곡점은 최댓값의 1/e≈0.368 높이에 있지만(b=5, c=1로 확인), 로지스틱의 변곡점은 정확히 절반 높이에 있다. 그래서 ML 밖에서 "시그모이드"와 "로지스틱"은 동의어가 아니다. 읽는 요령은 이렇다. ML 논문과 코드(`torch.sigmoid`, `nn.Sigmoid`)에서 "시그모이드"는 σ이고, 수학·생물학·통계에서 "시그모이드(형)"는 아무 S자 곡선이며, 보편 근사 정리의 "시그모이드형(squashing)"은 넓은 함수 부류다.

이름은 그리스 문자 시그마에서 왔다. 어원 사전에 따르면 sigmoid는 sigma에 "~와 같은"을 뜻하는 -oid(그리스어 -oeidēs, 어근 eidos "형태")를 붙인 말로, 1660년대에는 "C자 모양", 1786년에는 "S자 모양"을 뜻했고, 1891년부터 특히 대장의 S상 결장(sigmoid flexure)에 쓰였다(S상 결장경 sigmoidoscope는 1895년). 시그마는 라틴 문자 S에 대응하며, 언셜체에서는 S나 C 모양으로 썼다 ([Etymonline: sigmoid](https://www.etymonline.com/word/sigmoid)). 소문자 σ는 S도 C도 닮지 않았으니, "C자" 뜻은 반달형 시그마 ϲ(5절의 표)에서, "S자" 뜻은 S형 시그마에서 왔다고 보면 된다.

### 로지스틱 함수의 세 매개변수와 표준형 σ

로지스틱 함수는 **f(x)=L/(1+e^{−k(x−x₀)})**이다. 위키백과는 L을 "환경 수용력(carrying capacity), 곧 함수값의 상한", k를 "로지스틱 성장률, 곧 곡선의 가파름", x₀를 "함수의 중간점"이라 설명한다 ([Wikipedia: Logistic function](https://en.wikipedia.org/wiki/Logistic_function)). 미분해 보면 뜻이 분명해진다. f(x₀)=L/2라서 x₀는 절반에 도달하는 지점이고, 가장 큰 기울기는 그 지점의 f′(x₀)=kL/4이며, f는 −∞에서 0, +∞에서 L로 간다. 1/k는 자연스러운 폭이어서, L의 10%에서 90%까지 오르는 데 Δx=ln 81/k≈4.394/k가 걸린다. 모든 로지스틱 함수는 L·σ(k(x−x₀))로 쓸 수 있으니 표준형 하나의 성질이 평행이동과 크기 조절로 전부 옮겨 간다. **표준 로지스틱 함수는 k=1, x₀=0, L=1인 경우이며 "때로 그냥 시그모이드 함수라 불린다"** ([Wikipedia: Logistic function](https://en.wikipedia.org/wiki/Logistic_function)). ML 문헌은 이것을 "로지스틱 시그모이드"라 부른다. 파이토치 문서는 SiLU를 x·σ(x)로 정의하며 "σ(x)는 로지스틱 시그모이드"라고 쓰고 ([PyTorch: SiLU](https://docs.pytorch.org/docs/2.15/generated/torch.nn.SiLU.html)), 『Deep Learning』도 "로지스틱 시그모이드"를 쌍곡탄젠트와 대비한다 ([Goodfellow et al. 6장](https://www.deeplearningbook.org/contents/mlp.html)). 한국어 위키백과의 로지스틱 함수 항목은 "로지스틱 함수(logistic function)은 개체군의 성장 등을 나타내는 함수이다"로 시작해 환경수용능력 K와 개체당 증가율 r로 생태학적 모형을 설명한다 ([한국어 위키백과: 로지스틱 함수](https://ko.wikipedia.org/wiki/%EB%A1%9C%EC%A7%80%EC%8A%A4%ED%8B%B1_%ED%95%A8%EC%88%98)).

| x | −10 | −5 | −3 | −2 | −1 | 0 | 0.5 | 1 | 2 | 3 | 5 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| σ(x) | 0.0000454 | 0.00669 | 0.0474 | 0.1192 | 0.2689 | 0.5 | 0.6225 | 0.7311 | 0.8808 | 0.9526 | 0.9933 | 0.99995 |
| σ′(x) | 0.0000454 | 0.00665 | 0.0452 | 0.1050 | 0.1966 | 0.25 | 0.235 | 0.1966 | 0.1050 | 0.0452 | 0.00665 | 0.0000454 |

### σ의 성질: 대칭, σ(1−σ), 로짓, tanh, 소프트플러스

표준 로지스틱 함수 σ(x)=1/(1+e^{−x})=eˣ/(1+eˣ)=(1+tanh(x/2))/2의 성질은 거의 모두 한 줄 계산으로 나온다. 첫째, e^{−x}∈(0,∞)이므로 **σ의 값은 (0,1) 안에 있고 0이나 1에 결코 닿지 않는다**—로그 손실에서 중요하다. 둘째, **σ(−x)=1−σ(x)**다. 위키백과는 이를 "1−f(x)=f(−x)라는 대칭 성질"이라 부르고 f(x)−½가 홀함수라고 적는다 ([Wikipedia: Logistic function](https://en.wikipedia.org/wiki/Logistic_function)). σ(2)+σ(−2)=0.8808+0.1192=1이고, 그래프는 (0, ½)에 대해 점대칭이다. 셋째, **도함수는 σ′=σ(1−σ)**다. 위키백과는 "쉽게 계산되는 도함수"이며 "로지스틱 분포의 밀도"라고 쓴다 ([Wikipedia: Logistic function](https://en.wikipedia.org/wiki/Logistic_function)). 역전파에서는 순전파 값만 있으면 도함수를 바로 얻는다. 최댓값은 x=0의 **σ′(0)=¼**이고, 위 표처럼 |x|가 커지면 빠르게 사라진다—이것이 포화다. 2계 도함수 σ″=σ(1−σ)(1−2σ)는 x<0에서 양수(볼록), x>0에서 음수(오목)라서 변곡점은 (0, ½) 하나다(σ″(−1)=+0.0909, σ″(1)=−0.0909).

넷째, **역함수는 로짓 logit(p)=ln(p/(1−p))**다. p=1/(1+e^{−x})를 x에 대해 풀면 나오고, 오즈(odds) p/(1−p)가 eˣ라는 뜻이다. 위키백과는 "로지스틱 함수는 자연 로짓 함수의 역함수로서 로그 오즈를 확률로 바꾼다"고 쓰고 ([Wikipedia: Logistic function](https://en.wikipedia.org/wiki/Logistic_function)), 로짓 항목은 로짓이 표준 로지스틱 분포의 분위수 함수이며 "오즈의 로그와 같기" 때문에 로그 오즈라 불리고, 정규분포의 분위수 함수인 프로빗(probit)이 그 짝이라고 설명한다 ([Wikipedia: Logit](https://en.wikipedia.org/wiki/Logit)). logit(0.5)=0, logit(0.8)=ln 4=1.386, logit(0.9)=ln 9=2.197, logit(0.99)=4.595다. 『Deep Learning』은 "이진 변수에 대한 분포를 정의하는 z를 로짓이라 부른다"고 써서 ML의 로짓이 바로 이 로그 오즈임을 밝힌다 ([Goodfellow et al. 6장](https://www.deeplearningbook.org/contents/mlp.html)). 다섯째, **tanh x=2σ(2x)−1**이다 ([Goodfellow et al. 6장](https://www.deeplearningbook.org/contents/mlp.html)). tanh는 σ를 세로로 두 배 늘이고 가로로 절반 줄인 뒤 원점에 맞춘 것이라 tanh′(0)=1로 σ′(0)의 네 배다. 여섯째, **σ는 로지스틱 미분방정식 f′=f(1−f)의 해**다. 위키백과는 표준 로지스틱 함수가 f(0)=½인 이 1계 비선형 미분방정식의 유일한 해이며 "이 방정식은 로지스틱 사상의 연속판"이라고 적는다 ([Wikipedia: Logistic function](https://en.wikipedia.org/wiki/Logistic_function)). 일반형은 f′=k·f·(1−f/L)를 만족하므로, **도함수 공식 σ′=σ(1−σ)가 곧 미분방정식**이다. 룽게–쿠타 4차로 P′=0.5P(1−P/1000), P(0)=10을 풀면 닫힌 꼴과 t∈[0,30]에서 1.2×10⁻¹⁰ 이내로 일치한다. 일곱째, **σ의 부정적분은 소프트플러스 ln(1+eˣ)**이고 신경망에서 이 이름으로 불린다 ([Wikipedia: Logistic function](https://en.wikipedia.org/wiki/Logistic_function)). softplus′=σ, softplus(x)−softplus(−x)=x, log σ(x)=−softplus(−x)가 성립한다.

여덟째, σ는 **로지스틱 분포(logistic distribution)의 누적분포함수**이고 밀도는 σ(1−σ)다. 평균 0, 분산 π²/3≈3.290(표준편차 π/√3≈1.814)이며, 분산을 1로 맞추면 정규분포보다 가운데가 뾰족하고(원점 밀도 0.453 대 0.399) 꼬리가 두껍다(P(X>3)이 0.00431 대 0.00135로 약 3.2배). 실무에서 로짓 모형과 프로빗 모형의 차이가 사실상 이 꼬리 차이다. 둘은 놀랍도록 비슷해서 **Φ(x)≈σ(1.702x)**가 성립한다. 카밀리(Camilli)는 문항반응이론에서 쓰는 척도 상수 d=1.702가 "정규분포와 로지스틱 분포 함수의 최대 차이를 최소화한다"며 헤일리(Haley, 1952)의 유도를 정리했다 ([Camilli 1994](https://ideas.repec.org/a/sae/jedbes/v19y1994i3p293-295.html)). 계산하면 최대 오차가 0.00949이고(최적값 k≈1.7017에서 0.00946), 원점 기울기를 맞춘 √(8/π)≈1.596은 0.0177, 분산을 맞춘 π/√3≈1.814는 0.0227로 오히려 나쁘다. 이 상수가 12절의 GELU 근사에 다시 나온다. 마지막으로 벡터 z에 σ를 성분별로 적용하면 야코비 행렬은 대각행렬 diag(σ(zᵢ)(1−σ(zᵢ)))이고 대각 성분이 모두 (0, ¼] 안에 있으므로 **스펙트럼 노름이 ¼ 이하**다. 소프트맥스의 J(랭크 n−1)와 달리 꽉 찬 랭크이지만—출력 하나가 자기 입력 하나에만 의존하므로—층을 지날 때마다 그레이디언트를 최소 4배로 줄일 수 있다는 뜻이며, 12절의 기울기 소실이 여기서 나온다.

## 11. 로지스틱 곡선은 '자기 강화 × 남은 여유'와 '두 상태의 로그 오즈'에서 나온다

자연에서 로지스틱 곡선을 만드는 메커니즘은 둘이다. 하나는 시간 속에서 자라는 양이 "지금 있는 양"에 비례해 스스로 불어나다가 "남은 여유"에 막히는 동적 메커니즘이고, 다른 하나는 두 상태 가운데 하나를 고르는 계에서 로그 오즈가 어떤 구동 변수에 비례하는 평형 메커니즘이다. 둘 다 무언가가 계를 두 극단 중 하나로 밀고, 반응이 중간점에서 가장 빠르다는 점에서 S자를 그린다.

### 시간 속의 S자: 인구, 자가촉매, 전염병

인구 모형이 원형이다. 위키백과는 "로지스틱 방정식의 대표적인 응용은 흔히 쓰이는 인구 성장 모형"이라고 쓴다 ([Wikipedia: Logistic function](https://en.wikipedia.org/wiki/Logistic_function)). 페르휠스트(Verhulst) 모형 dP/dt=rP(1−P/K)에서 1인당 증가율 r(1−P/K)는 붐빌수록 직선적으로 떨어지고, 해는 P(t)=K/(1+((K−P₀)/P₀)e^{−rt})다. K=1000, P₀=10, r=0.5/년으로 계산하면 다음과 같다.

| t (년) | 0 | 4 | 8 | 9.19 | 12 | 16 | 20 | 30 |
|---|---|---|---|---|---|---|---|---|
| 로지스틱 P | 10.0 | 69.5 | 355.5 | 500.0 | 803.0 | 967.9 | 995.5 | 999.97 |
| 순수 지수 성장 P₀e^{rt} | 10.0 | 73.9 | 546.0 | 990 | 4,034 | 29,810 | 220,265 | 3.27×10⁷ |
| 증가 속도 dP/dt | 4.95 | 32.31 | 114.55 | 125.00 | 79.11 | 15.56 | 2.23 | 0.02 |

처음에는 지수 성장을 따라가다가, 변곡점 t\*=ln((K−P₀)/P₀)/r=ln 99/0.5=9.19년에 P=K/2=500에서 증가 속도가 최대 rK/4=125/년에 이르고, 그 뒤 수용력에 붙는다. K의 10%에서 90%까지는 ln 81/r=8.79년이 걸린다. S자가 생기는 이유는 증가 속도가 **강화 요인 P(개체가 많을수록 많이 태어난다)와 제한 요인 1−P/K(자원과 공간이 줄어든다)의 곱**이기 때문이다. 곱은 양 끝에서 작고 가운데서 가장 크며, P에 대한 포물선이 K/2에 대해 대칭이므로 곡선도 변곡점에 대해 점대칭이다. "f(1−f)"라는 서명이 문자 그대로 σ′=σ(1−σ)다.

같은 구조가 화학과 역학(疫學)에도 있다. 위키백과는 "자가촉매 반응의 반응물과 생성물 농도는 로지스틱 함수를 따른다"고 쓰고 ([Wikipedia: Logistic function](https://en.wikipedia.org/wiki/Logistic_function)), 오스트발트(Wilhelm Ostwald)가 1883년 화학에서 자가촉매의 모형으로 로지스틱을 독립적으로 내놓았다고 적는다 ([Wikipedia: Logistic regression](https://en.wikipedia.org/wiki/Logistic_regression)). A+B→2B 반응은 속도가 [A][B]에 비례하고 [A]+[B]=C가 보존되므로 d[B]/dt=k[B](C−[B])—생성물이 자기 생성을 촉매하고 반응물 고갈이 이를 막는, 똑같은 곱의 구조다. 전염병도 그렇다. 위키백과는 "면역이 없는 인구에 새 병원체가 들어오면 초기에는 대개 지수적으로 퍼진다"고 쓰는데 ([Wikipedia: Logistic function](https://en.wikipedia.org/wiki/Logistic_function)), 감염자 I와 감수성자 S=N−I만 있는 SI 모형 dI/dt=βSI/N은 βI(1−I/N)이 되어 r=β, K=N인 로지스틱이다(N=1000, I₀=1, β=0.3으로 수치 적분하면 닫힌 꼴과 5.5×10⁻¹⁰ 이내로 일치한다. 여기서 β는 감염률로, 또 다른 β다). 감염자가 '촉매', 감수성자가 '반응물'인 셈이다. 위키백과는 세균 증식(매켄드릭, 1911), 혁신의 확산, 종양 성장, 언어 변화, 성장 요인에 대한 작물 반응도 로지스틱으로 모형화한다고 적는다 ([Wikipedia: Logistic function](https://en.wikipedia.org/wiki/Logistic_function)).

### 평형 속의 S자: 두 상태계, 페르미–디랙, 용량–반응

두 번째 메커니즘에서는 시간이 아니라 구동 변수가 축이다. 에너지 차이가 ΔE인 두 상태를 가진 계가 온도 T에서 평형에 있으면, 볼츠만 인자 때문에 p₁/p₀=e^{−ΔE/kT}, 곧 로그 오즈가 −ΔE/kT이고 **p₁=σ(−ΔE/kT)**다. ΔE=0, 1, 2, 3 kT이면 p₁=0.5, 0.2689, 0.1192, 0.0474인데, 이것은 (−E/kT)에 대한 2-클래스 소프트맥스와 똑같은 수다. **시그모이드는 두 상태의 볼츠만 분포이고, 소프트맥스는 n 상태의 볼츠만 분포**다. 페르미–디랙 분포가 그 대표다. 위키백과는 "로지스틱 함수가 열평형 상태에서 페르미온이 에너지 준위들에 분포하는 방식을 결정한다"고 쓴다 ([Wikipedia: Logistic function](https://en.wikipedia.org/wiki/Logistic_function)). 준위 하나는 비었거나 찼거나 둘 중 하나이므로 점유 확률은 f(E)=1/(e^{(E−μ)/kT}+1)=σ(−(E−μ)/kT)이고, 중간점이 화학 퍼텐셜(페르미 준위) μ(또 하나의 μ다), 폭이 kT인 로지스틱이다. 300 K에서 kT=0.02585 eV이므로 다음과 같다.

| E − μ (eV) | −0.1 | −0.05 | 0 | +kT | +0.05 | +0.1 |
|---|---|---|---|---|---|---|
| 점유 확률 f | 0.9795 | 0.8737 | 0.5 | 0.2689 | 0.1263 | 0.0205 |

온도가 일반형 로지스틱의 1/k 역할을 해서, 온도가 낮을수록 계단이 날카로워지고 T→0이면 딱딱한 계단 함수가 된다. 퍼셉트론의 계단 함수가 σ(kx)에서 k→∞로 보낸 극한인 것과 같은 그림이다. 생화학의 용량–반응 곡선도 같은 메커니즘이다. 힐 방정식과 힐–랭뮤어 방정식이 시그모이드라는 위키백과의 설명 ([Wikipedia: Sigmoid function](https://en.wikipedia.org/wiki/Sigmoid_function))을 한 걸음 더 밀면, 결합 비율 θ=Lⁿ/(Kⁿ+Lⁿ)=1/(1+(K/L)ⁿ)=**σ(n·ln(L/K))**로 **로그 농도에 대해 정확히 로지스틱**이다(중간점 ln K, 가파름은 힐 계수 n). n=2.5, K=3이면 농도 L=0.3, 1, 3, 10, 30에서 θ=0.0032, 0.060, 0.5, 0.953, 0.997이다. 용량–반응 곡선이 로그 용량 축에서 S자로 보이는 이유이고, 생물 검정(bio-assay)에서 프로빗과 로짓 모형이 자연스러웠던 이유다. 로지스틱 회귀는 이 메커니즘의 통계판이다. 로그 오즈가 wᵀx+b라는 가정에서 점수 wᵀx+b는 "에너지 차이를 온도로 나눈 값의 음수" 역할을 한다.

### 이름의 역사: 'logistique'에서 'logit'까지

로지스틱 함수는 **벨기에의 페르휠스트(Pierre François Verhulst)가 1830년대 중반 고안해 1838년 짧은 논문으로 발표했고, 1844년(출간 1845년) 확장된 분석에서 이름을 붙였으며, 1847년 세 번째 논문에서 벨기에 인구 모형의 보정 항을 고쳤다** ([Wikipedia: Logistic function](https://en.wikipedia.org/wiki/Logistic_function)). 그는 케틀레(Adolphe Quetelet)의 지도를 받았고, 1845년에는 세 매개변수를 데이터 세 점에 억지로 맞추어 예측이 좋지 않았다 ([Wikipedia: Logistic regression](https://en.wikipedia.org/wiki/Logistic_regression)). 이름의 유래는 미스터리다. 위키백과에 따르면 "페르휠스트는 'logistique'라는 용어를 고른 이유를 설명하지 않았다." 그는 성장 모형에 앞서 산술 성장과 기하 성장을 논하면서 후자의 곡선을 오늘날의 "지수 곡선" 대신 "로그 곡선(logarithmic curve)"이라 불렀으므로, "logistic"은 이와 대비한 이름일 것으로 추정되며, 고대 그리스 수학의 전통적 한 분야(계산술)를 뜻하는 λογιστικός(logistikós)에서 왔다. **군사·경영 용어 logistics(물류·병참)와는 무관하며**, 그쪽은 "숙소"를 뜻하는 프랑스어 logis에서 왔다 ([Wikipedia: Logistic function](https://en.wikipedia.org/wiki/Logistic_function)).

이 이름은 한동안 잊혔다. 방정식은 1911년 매켄드릭(A. G. McKendrick)이 세균 증식으로, 1920년 펄(Raymond Pearl)과 리드(Lowell Reed)가 미국 인구로 다시 발견해 "페르휠스트–펄 방정식"이라고도 불리고, 1925년 로트카(Alfred Lotka)가 "인구 성장의 법칙"으로 또 유도했다 ([Wikipedia: Logistic function](https://en.wikipedia.org/wiki/Logistic_function)). 펄과 리드는 처음에 페르휠스트의 연구를 몰랐고 나중에도 공을 거의 돌리지 않았으며 그의 용어를 쓰지 않았다. **페르휠스트의 선취권을 인정하고 'logistic'이라는 이름을 되살린 사람은 1925년의 율(Udny Yule)**이다 ([Wikipedia: Logistic regression](https://en.wikipedia.org/wiki/Logistic_regression)). 통계학에서는 역함수 쪽 이름이 먼저 자리 잡았다. 1934년 블리스(Chester Bliss)가 누적 정규분포로 확률을 변환하는 모형을 "확률 단위(probability unit)"의 줄임말 "프로빗"이라 불렀고(개덤(Gaddum)의 1933년 연구, 1935년 피셔(Fisher)의 최대가능도 적합이 뒤따랐다), **1944년 버크슨(Joseph Berkson)이 오즈의 로그를 쓰면서 프로빗을 본떠 "로짓"이라 이름 붙였다.** 오늘날 흔한 "로그 오즈(log-odds)"라는 말은 1949년 바너드(G. A. Barnard)가 만들었고, 퍼스(Charles Sanders Peirce)는 19세기 말에 이미 로그 오즈를 즐겨 썼다 ([Wikipedia: Logit](https://en.wikipedia.org/wiki/Logit); [Wikipedia: Logistic regression](https://en.wikipedia.org/wiki/Logistic_regression)). 로짓은 처음에 프로빗보다 못하다고 무시되었다가 1960–1970년 사이 대등해졌고, "1970년에는 통계 학술지에서 프로빗과 대등하게 쓰였으며" 그 뒤 앞질렀다. 콕스(David Cox)가 1958년 여러 개선을 더했고, 다항 로짓은 1966년 콕스와 1969년 타일(Theil)이 독립적으로 도입했으며, 1973년 맥패든이 이를 이산 선택 이론과 이었다 ([Wikipedia: Logistic regression](https://en.wikipedia.org/wiki/Logistic_regression))—7절의 소프트맥스 계보와 여기서 만난다. 한국어 위키백과는 로지스틱 회귀를 "D. R. Cox가 1958년에 제안한 확률 모델"로 소개하는데 ([한국어 위키백과: 로지스틱 회귀](https://ko.wikipedia.org/wiki/%EB%A1%9C%EC%A7%80%EC%8A%A4%ED%8B%B1_%ED%9A%8C%EA%B7%80)), 위의 계보를 보면 콕스는 오래된 뿌리 위에서 결정적인 정리를 한 사람으로 보는 편이 정확하다. 신경망은 이 전통에서 모양 이름 "시그모이드"와 "로짓"을 함께 빌려 왔고, 『Deep Learning』에 따르면 시그모이드는 1980년대에 그 이전의 정류(rectification) 함수를 밀어내고 신경망 활성화 함수의 주류가 되었다 ([Goodfellow et al. §6.6](https://www.deeplearningbook.org/contents/mlp.html)). 시그모이드라는 말을 신경망에 처음 쓴 사람이 누구인지는 이번 조사에서 찾지 못했다.

| 연도 | 사건 |
|---|---|
| 1838 | 페르휠스트의 첫 논문 |
| 1844/45 | 'logistique' 명명 |
| 1883 | 오스트발트: 자가촉매의 로지스틱 |
| 1911 | 매켄드릭: 세균 증식 |
| 1920 | 펄·리드: 미국 인구 |
| 1925 | 로트카의 재유도, 율이 'logistic' 부활 |
| 1933–34 | 개덤·블리스: 프로빗 |
| 1944 | 버크슨: '로짓' |
| 1949 | 바너드: '로그 오즈' |
| 1958 | 콕스의 로지스틱 회귀 정리 |
| 1966/1969 | 콕스·타일: 다항 로짓 |
| 1970년경 | 로짓이 프로빗과 대등해짐 |
| 1973 | 맥패든: 다항 로짓과 이산 선택 이론 |
| 1980년대 | 시그모이드가 정류 함수를 밀어내고 신경망 활성화의 주류가 됨 |
| 1989/90 | 브라이들: 'softmax' |

이름이 같은 로지스틱 사상(logistic map) x_{n+1}=r·xₙ(1−xₙ)은 다른 대상이다. 위키백과가 로지스틱 미분방정식을 "로지스틱 사상의 연속판"이라 부르듯 ([Wikipedia: Logistic function](https://en.wikipedia.org/wiki/Logistic_function)) 둘은 "성장 × (1 − 혼잡)"이라는 꼴을 공유하지만, 이산 사상은 진동하다 혼돈에 빠질 수 있는 반면 1차원 자율 미분방정식의 해는 언제나 단조로운 S자다.

## 12. 머신러닝에서 시그모이드는 은닉층을 떠나 출력층과 게이트에 남았다

### 로지스틱 회귀와 이진 크로스 엔트로피: 또 하나의 "출력 − 목표"

로지스틱 회귀는 "사건의 로그 오즈를 하나 이상의 독립변수의 선형 결합으로 모형화"하며, 독립변수가 1 늘 때마다 결과의 오즈가 일정한 배율로 곱해진다 ([Wikipedia: Logistic regression](https://en.wikipedia.org/wiki/Logistic_regression)). p(y=1|x)=σ(wᵀx+b)는 log(p/(1−p))=wᵀx+b와 같은 말이므로, 계수 w_j=0.7이면 x_j가 1 늘 때 오즈가 e^{0.7}≈2.014배가 된다. 판정 규칙 σ≥0.5는 wᵀx+b≥0과 같아서 결정 경계는 선형 SVM처럼 초평면이다. 6절에서 본 일반화 선형 모형의 언어로 말하면 **선형 예측자 η=wᵀx+b가 바로 이 로짓**이다. 시그모이드는 임의로 고른 압축 함수가 아니다. 두 클래스의 조건부 분포가 분산이 같은 정규분포라면 베이즈 사후확률이 정확히 σ(wx+w₀)이고 w=(μ₁−μ₂)/s², w₀=−(μ₁²−μ₂²)/(2s²)+ln(π₁/π₂)이다. μ₁=2, μ₂=−1, s=1.5, π₁=0.3이면 w=1.3333, w₀=−1.5140이고 직접 계산한 베이즈 사후확률과의 차이는 2.2×10⁻¹⁶이다. **로그 가능도비가 선형이면 베이즈 정리가 시그모이드를 만들어 낸다.**

손실은 이진 크로스 엔트로피(binary cross-entropy, BCE) L=−[y ln σ(z)+(1−y) ln(1−σ(z))]다. 『Deep Learning』은 시그모이드 출력의 최대가능도 손실을 소프트플러스로 ζ((1−2y)z)라 쓰고(이 책에서는 ζ가 소프트플러스다—6절의 기호 충돌 표 참고), "따라서 포화는 모델이 이미 정답을 낼 때만 일어난다"고 설명하며, 평균제곱오차는 정답이든 오답이든 σ가 포화하면 함께 포화하므로 최대가능도가 거의 언제나 낫다고 적는다 ([Goodfellow et al. §6.2.2.2](https://www.deeplearningbook.org/contents/mlp.html)). 미분하면 dL/dz=−y(1−σ)+(1−y)σ=**σ(z)−y**이고, z=wᵀx+b이면 ∇\_w L=(σ(z)−y)x다. 연쇄 법칙이 낳은 σ′=σ(1−σ)가 로그의 1/σ, 1/(1−σ)와 정확히 상쇄된다—소프트맥스의 s−y와 같은 상쇄다. 결과는 "예측 − 목표"로, 앞선 보고서에서 본 선형 회귀의 제곱 오차 그레이디언트 2(wx+b−y)x와 같은 꼴이다. 레이블을 ±1(t=2y−1)로 쓰면 BCE는 로지스틱 손실 ln(1+e^{−tz})가 되는데, 이것은 SVM 힌지 손실 max(0, 1−tz)의 매끄러운 사촌이다. 작은 예를 손으로 따라가 보자. x=(1,2), y=1, w=(0.5, −0.25), b=0이면 z=0, p=0.5, 손실 ln 2=0.6931이고, 그레이디언트는 ∇\_w=(p−y)x=(−0.5, −1.0), ∂L/∂b=−0.5다. η=0.1로 한 걸음 가면 w=(0.55, −0.15), b=0.05, z=0.30, p=0.5744, 손실 0.5544로 줄어든다. 포화의 차이도 극적이다. z=−10인데 y=1인 확신에 찬 오답에서 σ=4.54×10⁻⁵, BCE 손실은 10.0이고 그레이디언트는 −0.99995로 강한 교정 신호를 주지만, ½·MSE의 그레이디언트 (σ−y)σ′는 −4.54×10⁻⁵로 **약 22,000배 약하다**. 『Deep Learning』은 "평균제곱오차가 1980–90년대에 인기 있었지만 점차 크로스 엔트로피 손실로 대체되었다"고 기록한다 ([Goodfellow et al. §6.6](https://www.deeplearningbook.org/contents/mlp.html)).

### 은닉층에서 물러난 이유: σ′≤¼의 곱

시그모이드는 역전파 시대의 대표 활성화 함수였다. "로지스틱 함수는 신경망에 비선형성을 넣으려고 자주 쓰이고" ([Wikipedia: Logistic function](https://en.wikipedia.org/wiki/Logistic_function)), 역전파는 르쿤(1985), 파커(1985), 럼멜하트 등(1986)이 서로 다른 방식으로 재발견했으며 『PDP』의 한 장이 이를 대중화했다. 호르닉 등(1989)과 시벤코(1989)의 보편 근사 정리는 "어떤 '압축(squashing)' 활성화 함수"를 쓰는 은닉층 하나와 선형 출력층이면 충분히 많은 유닛으로 어떤 보렐 가측 함수도 근사할 수 있다고 보장하지만, 그런 망이 존재한다는 것만 말할 뿐 학습이 그것을 찾는다는 보장은 하지 않는다 ([Goodfellow et al. §6.4.1·§6.6](https://www.deeplearningbook.org/contents/mlp.html)).

은닉층에서 물러난 이유는 넷이다. 첫째, **포화**다. 『Deep Learning』은 시그모이드형 유닛이 정의역 대부분에서 포화하고 0 근처에서만 민감해서 은닉 유닛으로 쓰는 것을 이제 권하지 않으며, 비용 함수가 포화를 되돌리는 출력층에서만 쓸 만하다고 적는다 ([Goodfellow et al. §6.3.2](https://www.deeplearningbook.org/contents/mlp.html)). 둘째, **σ′≤¼의 곱**이다. 역전파는 층마다 오차 신호에 Wᵀ·diag(σ′(z))를 곱하고, 10절에서 본 대로 이 대각행렬의 스펙트럼 노름은 ¼ 이하다(2절의 ‖Ax‖≤‖A‖‖x‖). 가중치 크기가 1 이하이고 모든 σ′가 최댓값 ¼인 가장 좋은 경우에도 신호는 층 수 L에 대해 0.25^L배가 된다.

| 층 수 L | 2 | 3 | 5 | 10 |
|---|---|---|---|---|
| 0.25^L | 0.0625 | 0.0156 | 0.00098 | 9.5×10⁻⁷ |

현실적인 사전 활성값 z=0.5, 1, 2에서는 σ′가 0.235, 0.197, 0.105라서 세 층만 지나도 0.00485배다. 셋째, **출력이 0을 중심으로 하지 않는다**. σ∈(0,1)이고 σ(0)=½이므로 다음 층의 입력이 모두 양수이고, 한 뉴런에 들어오는 모든 가중치의 그레이디언트 δⱼaᵢ가 δⱼ와 같은 부호를 가져 갱신 방향이 지그재그로 제한된다. 『Deep Learning』은 시그모이드형 은닉 유닛이 꼭 필요하면 "쌍곡탄젠트가 대개 로지스틱 시그모이드보다 낫다"며, tanh(0)=0이고 0 근처에서 항등 함수를 닮았기 때문이라고 설명한다 ([Goodfellow et al. §6.3.2](https://www.deeplearningbook.org/contents/mlp.html)). 그래도 tanh′(2)=0.0707, tanh′(5)=1.8×10⁻⁴로 tanh도 포화한다. 넷째, **초기화와의 궁합**이다. 글로로(Glorot)·벤지오는 2010년, 로지스틱 시그모이드가 무작위 초기화된 깊은 망에 맞지 않는 이유로 평균값이 특히 맨 위 은닉층을 포화로 몰아넣을 수 있다는 점을 들고, 포화된 유닛은 스스로 빠져나오지만 느려서 학습 고원(plateau)이 생긴다고 설명하며 새로운 초기화 방식을 제안했다 ([Glorot & Bengio 2010](https://proceedings.mlr.press/v9/glorot10a.html)). 결정타는 ReLU였다. 『Deep Learning』은 "시그모이드 은닉 유닛을 조각별 선형 은닉 유닛으로 바꾼 것"을 큰 변화로 꼽고, 재럿(Jarrett) 등(2009)이 "정류 비선형성을 쓰는 것이 인식 시스템의 성능을 높이는 가장 중요한 단일 요인"이라고 보고한 것을 인용한다. 역설적이게도 정류는 후쿠시마의 코그니트론(1975)과 네오코그니트론(1980)에 이미 있었지만, 1980년대에 아마도 아주 작은 망에서 더 잘 작동한다는 이유로 시그모이드에 밀려났다 ([Goodfellow et al. §6.6](https://www.deeplearningbook.org/contents/mlp.html)). 순환 신경망에서는 문제가 시간 방향으로 커진다. "순환 신경망은 같은 함수를 시간 단계마다 한 번씩 여러 번 합성하므로" 크기가 1보다 작은 고윳값은 t제곱으로 0에 수렴한다 ([Goodfellow et al. §10.7](https://www.deeplearningbook.org/contents/rnn.html)). 앞선 보고서에서 본 시간 역전파의 야코비 행렬 곱에 단계마다 σ′나 tanh′가 끼어드는 것이다.

### 게이트와 자기 게이팅: σ가 살아남은 자리

그런데 학습자가 공부한 LSTM과 GRU는 시그모이드로 가득하다. 『Deep Learning』은 LSTM의 각 게이트가 "0과 1 사이의 게이트 값을 얻으려고 시그모이드 유닛"을 쓰며, 망각 게이트 fᵢ^(t)=σ(편향+입력 가중치·x^(t)+순환 가중치·h^(t−1))가 자기 순환의 가중치를 "시그모이드 유닛으로 0과 1 사이 값으로 정한다"고 설명한다. GRU에서는 "하나의 게이트 유닛이 망각 계수와 상태 갱신 결정을 동시에 제어"하고, 리셋 게이트는 "상태의 어느 부분을 다음 목표 상태 계산에 쓸지"를 정한다 ([Goodfellow et al. §10.10](https://www.deeplearningbook.org/contents/rnn.html)). 게이트는 신호에 g=σ(·)∈(0,1)을 성분별로 곱하는 **부드러운 스위치**다. g≈1이면 통과, g≈0이면 차단, 그 사이면 비례 축소이고, 미분 가능하니 역전파로 배울 수 있다. 상한이 없는 ReLU나 음수가 되는 tanh는 "남길 비율"이 될 수 없다. 흔히 쓰는 LSTM 식 c_t=f_t⊙c_{t−1}+i_t⊙c̃\_t에서 f_t≈1이면 셀 경로를 따라 ∂c_t/∂c_{t−1}≈I가 되어 그레이디언트가 여러 단계를 살아남는다. 은닉층에서 기울기 소실을 일으키던 바로 그 σ가, 곱셈 게이트로 쓰이면 기울기 소실을 막는 장치가 되는 셈이다. (GRU의 갱신 게이트 z_t와 1−z_t를 어느 항에 붙이는지는 조경현(Cho) 등의 원 논문과 파이토치가 반대이니 식을 볼 때 확인해야 한다.)

출력층에서는 레이블 구조가 시그모이드와 소프트맥스를 가른다. 서로 배타적인 클래스 하나를 고르면 소프트맥스+크로스 엔트로피(원-핫 목표), 레이블이 여러 개 붙을 수 있으면 클래스마다 독립인 시그모이드+BCE(멀티-핫 목표)다. 파이토치의 `BCEWithLogitsLoss`는 다중 레이블 이진 분류를 위해 클래스별 손실을 지원하고, 양성 가중치 `pos_weight`를 1보다 크게 하면 재현율이, 작게 하면 정밀도가 올라가며, 양성 100개·음성 300개라면 pos_weight=3을 권한다 ([PyTorch: BCEWithLogitsLoss](https://docs.pytorch.org/docs/2.15/generated/torch.nn.BCEWithLogitsLoss.html)). 최근 활성화 함수에서는 σ가 '자기 게이트'로 돌아왔다. 헨드릭스(Hendrycks)·김펠(Gimpel)은 GELU 논문에서 "로지스틱 분포의 누적분포함수 σ(x)를 쓰면 시그모이드 선형 유닛(SiLU) xσ(x)를 얻는다"며 SiLU라는 이름을 처음 붙였고, GELU(x)=xΦ(x)의 근사로 0.5x(1+tanh[√(2/π)(x+0.044715x³)])와 **xσ(1.702x)**를 제시했다 ([Hendrycks & Gimpel, GELU](https://arxiv.org/pdf/1606.08415))—10절의 1.702가 여기서 쓰인다. 파이토치 문서는 "SiLU 함수는 swish 함수라고도 불린다"고 적는다 ([PyTorch: SiLU](https://docs.pytorch.org/docs/2.15/generated/torch.nn.SiLU.html)). SiLU는 단조가 아니어서 x=−1.27846에서 최솟값 −0.27846을 갖고, x=1에서 GELU는 0.8413, xσ(1.702x)는 0.8458, SiLU는 0.7311이다. [−6,6]에서 xσ(1.702x) 근사의 최대 오차는 0.0203, tanh 근사는 0.00047이다.

### 안정적으로 계산하고, 로봇의 지도에도 쓴다

계산할 때는 8절과 같은 원칙이 통한다. 파이토치의 `BCEWithLogitsLoss`는 "시그모이드 층과 BCELoss를 한 클래스로 합친" 손실이며 "로그-합-지수 요령을 써서 시그모이드 뒤에 BCELoss를 쓰는 것보다 수치적으로 더 안정적"이다 ([PyTorch: BCEWithLogitsLoss](https://docs.pytorch.org/docs/2.15/generated/torch.nn.BCEWithLogitsLoss.html)). 안정적인 공식은 ℓ(z,y)=max(z,0)−zy+log(1+e^{−|z|})이고, 보통 범위에서는 순진한 BCE와 8.9×10⁻¹⁶ 이내로 같다. 순진한 계산은 어디서 깨질까? σ(z)는 float32에서 z≥17, float64에서 z≥37이면 정확히 1.0으로 반올림되어 y=0일 때 BCE가 −ln 0=∞가 된다. float32의 z=17, y=0에서 순진한 값은 inf, 안정판은 17.0이고, float64의 z=40에서도 inf 대 40.0이다. log σ(−1000)을 순진하게 계산하면 −∞지만 log σ(x)=−softplus(−x)로 계산하면 −1000.0이다. σ 자체도 x≥0이면 1/(1+e^{−x}), x<0이면 eˣ/(1+eˣ)로 나누어 계산하면 큰 양수를 지수화할 일이 없다. 실무 규칙은 하나다. **모델은 로짓을 내고, 손실은 로짓을 받는 함수(`BCEWithLogitsLoss`, `CrossEntropyLoss`)를 쓴다.**

로봇공학에서도 로짓이 쓰인다. 점유 격자 지도(occupancy grid mapping)는 각 칸의 믿음을 로그 오즈 l=logit(p)로 저장하는데, 그러면 베이즈 갱신이 덧셈이 되고 확률이 필요할 때 p=σ(l)로 되돌린다. 사전확률 0.5에서 출발해 역센서 확률 0.7인 "맞음" 측정을 세 번 받으면 l=3·logit(0.7)=2.542, p=σ(2.542)=0.927(=0.343/0.370)이다. 확률 로보틱스 교재의 표준 기법으로 알려져 있으나 이번 조사에서 원문을 확인하지는 못했다. 증거가 로그 오즈에서 더해진다는 성질은 로지스틱 회귀에서 특징들의 기여가 로짓에 더해지는 것과 같은 수학이다.

## 13. 세 함수는 한 가족이고, 로그-합-지수가 노름까지 잇는다

### 시그모이드는 클래스가 둘인 소프트맥스다

소프트맥스, 시그모이드, 로지스틱 함수의 관계는 한 줄로 요약된다. **로지스틱 함수 L·σ(k(x−x₀))는 표준 로지스틱 σ를 옮기고 늘인 것이고, σ는 입력 하나를 0에 고정한 2-클래스 소프트맥스이며, 소프트맥스는 σ의 다입력 일반화다.** 위키백과는 표준 로지스틱 함수가 입력 하나를 0으로 고정한 2차원의 특수한 경우라고 적고 ([Wikipedia: Softmax function](https://en.wikipedia.org/wiki/Softmax_function)), 브라이들은 처음부터 소프트맥스를 "로지스틱의 다입력 일반화"라 불렀다 ([Bridle](https://proceedings.nips.cc/paper_files/paper/1989/file/0336dcbab05b9d5ad24f4333c7658a0e-Paper.pdf)). 식으로는 softmax(z₁,z₂)₁=e^{z₁}/(e^{z₁}+e^{z₂})=1/(1+e^{−(z₁−z₂)})=σ(z₁−z₂)이고, 거꾸로 σ(z)=softmax(z, 0)₁이다. softmax(3,1)=(0.8808, 0.1192)=(σ(2), σ(−2))로 기계 정밀도까지 같다. 8절의 그림으로 보면 이것은 우연이 아니다. 2-클래스 소프트맥스의 야코비 행렬 σ′(d)·[[1,−1],[−1,1]]은 방향 (1,1)을 짓누르므로, 로짓 둘 가운데 의미 있는 것은 차이 d=z₁−z₂ 하나뿐이고, 그 차이를 확률로 바꾸는 함수가 σ다. 다음 표가 네 함수를 나란히 놓는다.

| 측면 | 표준 로지스틱 σ ("시그모이드") | 일반 로지스틱 함수 | 소프트맥스 | tanh |
|---|---|---|---|---|
| 입력 → 출력 | 실수 → (0,1) | 실수 → (0,L) | ℝⁿ → 합이 1인 확률 벡터 | 실수 → (−1,1) |
| 식 | 1/(1+e^{−z}) | L/(1+e^{−k(x−x₀)}) = L·σ(k(x−x₀)) | e^{zᵢ}/Σⱼe^{zⱼ} | 2σ(2x)−1 |
| 도함수 | σ(1−σ), 최대 ¼ | k·f·(1−f/L), 최대 kL/4 | diag(s)−ssᵀ, 랭크 n−1 | 4σ′(2x), 최대 1 |
| 역함수 | 로짓 ln(p/(1−p)) | x₀+(1/k)·logit(f/L) | 없음 (log s=z−LSE(z)로 상수 차이까지만 복원) | artanh |
| 물리적 의미 | 두 상태 볼츠만 분포, 페르미–디랙 점유 | 자기 강화 × 남은 여유 (인구, 자가촉매, 전염병) | n 상태 볼츠만·기브스 분포 | — |
| ML의 쓰임 | 이진·다중 레이블 출력, LSTM·GRU 게이트, SiLU | 성장·확산·용량–반응 곡선 적합 | 다중 클래스 출력, 어텐션, 샘플링 온도 | 은닉 활성화 (σ보다 낫다) |
| 짝이 되는 손실과 그레이디언트 | BCE → σ(z)−y | — | 크로스 엔트로피 → s−y | — |
| 이름 | 페르휠스트 'logistique'(1844/45), ML의 관례 | 페르휠스트 | 브라이들 'soft max'(1989/90) | — |

### 로그-합-지수 하나에서 모두 나온다

더 깊은 공통 조상은 로그-합-지수 LSE(z)=log Σe^{zᵢ}다. 7절에서 본 대로 **LSE의 그레이디언트가 소프트맥스**이고, **LSE의 헤세 행렬이 소프트맥스의 (특이한) 야코비 행렬**이며, 물리에서 LSE(−E/kT)=ln Z는 로그 분배 함수, −kT ln Z는 자유 에너지다. 입력 하나를 0에 고정하면 LSE(0, z)=log(1+e^z)=softplus(z)이고 그 도함수가 σ(z)다(z=1.7에서 LSE(0,1.7)=softplus(1.7)=1.8678, σ(1.7)=0.8455). 로그 확률도 같은 식에서 나온다: log softmax(z)=z−LSE(z), log σ(z)=−softplus(−z)=−LSE(0, −z). 두 손실의 그레이디언트 s−y와 σ−y가 같은 꼴인 것도 둘 다 "선형 항 − LSE"의 미분이기 때문이다. 정규분포와의 다리는 Φ(x)≈σ(1.702x)이고, 이것이 프로빗과 로짓, GELU와 xσ(1.702x)를 잇는다.

이 보고서의 첫 주제인 노름도 같은 함수로 쓸 수 있다. 성분이 0이 아닌 x에 대해 uᵢ=log|xᵢ|, T=1/p로 두면 정확히

> log‖x‖ₚ = T · LSE(u / T)

이다. 곧 **p-노름은 성분 크기의 로그에 온도 T=1/p를 준 부드러운 최댓값**이다. x=(3,−4)로 확인하면 p=1, 2, 3, 10, 100에서 exp(T·LSE(u/T))가 7, 5, 4.498, 4.022, 4.000으로 ‖x‖ₚ와 정확히 같고, p→∞(T→0)에서 max|xᵢ|=‖x‖∞=4로 간다. 그러니 "p→∞이면 ℓₚ 노름이 최댓값 노름이 된다"(2절)와 "T→0이면 소프트맥스가 원-핫 arg max가 된다"(7절)는 같은 정리다. 이 식을 uᵢ로 미분하면 가중치 |xᵢ|ᵖ/Σⱼ|xⱼ|ᵖ, 곧 u에 대한 소프트맥스가 나온다. p=2이면 (9/25, 16/25)=(0.36, 0.64)로 각 성분이 차지하는 **에너지의 몫**이다—1절의 "제곱 노름은 에너지"와 7절의 "소프트맥스는 볼츠만 분포"가 여기서 만난다.

어느 것을 쓸지는 문제의 구조가 정한다. 서로 배타적인 클래스 중 하나를 고르면 소프트맥스와 크로스 엔트로피(원-핫 레이블이나 정수 인덱스)를, 이진 판단이나 레이블이 여럿 붙는 문제면 클래스마다 시그모이드와 BCE를 쓰되 두 경우 모두 모델은 로짓을 내고 손실 함수가 안정적으로 계산하게 한다. 신호를 얼마나 통과시킬지 정하는 게이트에는 σ를, 깊은 은닉층에는 ReLU·GELU·SiLU를(시그모이드형이 꼭 필요하면 tanh를), 확률적 생성과 탐험에는 온도를 둔 소프트맥스를, 시간에 따른 성장·확산이나 용량–반응 데이터에는 L, k, x₀를 가진 일반 로지스틱을 쓴다.

## 결론

다섯 질문은 두 동작과 그것을 적는 언어로 모인다. 노름은 **재는** 도구여서 멈출 때(‖∇f‖<ε)와 자를 때(클리핑), 벌줄 때(규제)와 비교할 때(거리·마진·조건수)를 정하고, 소프트맥스와 시그모이드는 **바꾸는** 도구여서 제한 없는 점수를 확률로 옮긴다. 그리스 문자는 이것을 적는 언어인데, 물리량 밖에는 표준이 없으므로 η가 학습률이라는 사실조차 "1985년 PDP 보고서에서 비숍으로 이어진 계보"일 뿐이다. 그래서 기호의 뜻은 글자가 아니라 출처의 선언, 식 속의 위치, 전형적인 크기에서 읽어야 하고, 여러 논문을 비교할 때는 자기만의 표준 기호로 옮겨 적는 습관이 가장 큰 시간 절약이 된다. 이번 조사로 바뀐 그림은 셋이다. 첫째, 소프트맥스·시그모이드·소프트플러스·볼츠만 분포·자유 에너지·p-노름이 모두 로그-합-지수 하나의 그레이디언트이거나 값이고, 온도 T와 노름의 지수 p는 "얼마나 부드럽게 최댓값을 고를 것인가"를 정하는 같은 손잡이다. 둘째, 앞선 보고서의 "det=0은 한 방향이 짓눌렸다는 뜻"에는 해로운 경우만 있는 것이 아니다. 소프트맥스의 특이한 야코비 행렬은 정보가 없는 방향(모든 점수를 똑같이 올리기)을 일부러 버리는 것이고, 바로 그 때문에 로짓은 상수 차이까지만 정해지며 두 클래스의 소프트맥스가 시그모이드 하나로 줄어든다. 셋째, 같은 σ가 은닉층에서는 σ′≤¼의 곱으로 기울기를 죽이고 LSTM 게이트에서는 ∂c_t/∂c_{t−1}≈I로 기울기를 살린다. 함수의 좋고 나쁨은 함수 자체가 아니라 계산 그래프에서 놓인 자리가 정한다.

학습의 다음 걸음도 여기서 보인다. 이 보고서는 노름이 사는 "벡터 공간", 소프트맥스 야코비 행렬의 "랭크 n−1", 핵 노름이 대신하는 "랭크"에 여러 번 기대었는데, 이것은 후속 보고서가 정면으로 다룰 주제다. 그 다음으로 수익률이 높은 것은 크로스 엔트로피와 엔트로피, KL 발산 같은 정보 이론의 기초다. 소프트맥스의 최대 엔트로피 해석, 증류의 부드러운 목표, 보정의 온도 스케일링이 모두 그 언어로 쓰여 있기 때문이다.

## 핵심 공식과 기호 한눈에 보기

| 개념 | 핵심 공식·기호 | 예제 값 |
|---|---|---|
| 노름의 공리 | ‖x‖=0 ⇒ x=0, ‖αx‖=\|α\|‖x‖, ‖x+y‖≤‖x‖+‖y‖ | ‖−2·(3,−4)‖₂=10 |
| 절댓값 = 1차원 노름 | \|x\|, 복소수 \|a+bi\|=√(a²+b²) | \|3+4i\|=5=‖(3,4)‖₂ |
| p-노름 | ‖x‖ₚ=(Σ\|xᵢ\|ᵖ)^{1/p}, ‖x‖∞=max\|xᵢ\| | (3,−4): 7, 5, 4 |
| 노름 사이의 부등식 | ‖x‖∞≤‖x‖₂≤‖x‖₁≤√n‖x‖₂ | 4≤5≤7≤7.071 |
| 내적·각도·거리 | ‖x‖₂=√(xᵀx), cos θ=xᵀy/(‖x‖‖y‖), d(x,y)=‖x−y‖ | (1,2,2)와 (2,1,2): cos θ=8/9 |
| 행렬 노름 | ‖A‖\_F=√(Σaᵢⱼ²), ‖A‖₂=σ_max, 핵 노름=Σσᵢ, ‖Ax‖≤‖A‖‖x‖ | [[1,2],[3,4]]: 5.477, 5.465, 5.831 |
| 조건수 | κ(A)=‖A‖‖A⁻¹‖ (ℓ₂에서 σ_max/σ_min) | κ₂([[1,2],[3,4]])≈14.93 |
| 그레이디언트의 크기와 방향 | ‖∇f‖, u=∇f/‖∇f‖, ‖u‖=1 | (1,1)에서 √68≈8.246, (0.970, 0.243) |
| 규제 | 릿지 α‖w‖₂², 라쏘 α‖w‖₁ | 감쇠 배율 1−2ηλ=0.998, 라쏘의 정확한 0 |
| 노름 클리핑 | g ← g·min(1, c/‖g‖) | (3,4) → (0.6, 0.8) |
| SVM 마진 | 2/‖w‖ | w=(3,4)이면 0.4 |
| 학습률 상한 | 0<η<2/λ_max, 최적 2/(λ_min+λ_max) | 4x²+y²: η<0.25, 최적 0.2 |
| η의 네 가지 라틴 대응 | 이름 eta, 전사 ē·ī·i, 후손 H, 닮은꼴 n | `\eta`, U+03B7 |
| 소프트맥스 | sᵢ=e^{zᵢ}/Σⱼe^{zⱼ} | (2,1,0.1) → (0.659, 0.242, 0.099) |
| 온도 | softmax(z/T): T→0 원-핫, T→∞ 균등 | T=0.5: (0.864, 0.117, 0.019) |
| 로그-합-지수 | LSE(z)=log Σe^{zᵢ}, ∇LSE=softmax, max≤LSE≤max+log n | 2≤2.417≤3.099 |
| 볼츠만 분포 | pᵢ=e^{−Eᵢ/kT}/Z, F=−kT ln Z | E=(0,1,2), kT=1: (0.665, 0.245, 0.090) |
| 소프트맥스의 야코비 행렬 | J=diag(s)−ssᵀ, J·1=0, det J=0 | 고윳값 (0, 0.128, 0.369) |
| 크로스 엔트로피 그레이디언트 | ∂L/∂z=s−y | y=(0,1,0): (0.659, −0.758, 0.099) |
| 안정적 계산 | softmax(z−max z), log softmax=z−LSE(z) | (1000,1001,1002) → (0.090, 0.245, 0.665) |
| 어텐션 | softmax(QKᵀ/√d_k)V, Var(q·k)=d_k | d_k=64: 분산 64 → 1 |
| 일반 로지스틱 | L/(1+e^{−k(x−x₀)}), 최대 기울기 kL/4 | 10%→90% 폭 ln 81/k≈4.394/k |
| 표준 로지스틱 | σ(x)=1/(1+e^{−x}), σ(−x)=1−σ(x) | σ(2)=0.8808 |
| 시그모이드의 도함수 | σ′=σ(1−σ)≤¼ | σ′(2)=0.105 |
| 로짓 | logit(p)=ln(p/(1−p))=σ⁻¹(p) | logit(0.9)=ln 9≈2.197 |
| tanh·소프트플러스 | tanh x=2σ(2x)−1, ∫σ dx=ln(1+eˣ) | tanh′(0)=1=4σ′(0) |
| 이진 크로스 엔트로피 | ∂L/∂z=σ(z)−y | z=−10, y=1: −0.99995 |
| 2-클래스 소프트맥스 | softmax(z₁,z₂)₁=σ(z₁−z₂), σ(z)=softmax(z,0)₁ | softmax(3,1)=(σ(2), σ(−2)) |
| 정규분포 근사 | Φ(x)≈σ(1.702x) | 최대 오차 약 0.0095 |
| 페르휠스트 성장 | dP/dt=rP(1−P/K) | K=1000, r=0.5: 변곡점 9.19년, P=500 |
| p-노름과 온도 | log‖x‖ₚ=T·LSE(log\|x\|/T), T=1/p | (3,−4): p=10이면 4.022, p→∞이면 4 |

## 스스로 점검하기

| 번호 | 질문 | 확인 포인트 (답) |
|---|---|---|
| 1 | \|x\|와 ‖x‖는 어떤 관계인가? x=(3,−4)의 ‖x‖₁, ‖x‖₂, ‖x‖∞와 그 대소 관계는? | \|x\|는 1차원 공간의 노름이다(실수 위의 노름은 상수배를 빼면 절댓값뿐). 7, 5, 4이고 언제나 ‖x‖∞≤‖x‖₂≤‖x‖₁ (1·2절). |
| 2 | A=[[1,2],[3,4]]를 \|A\|로 쓰면 무슨 뜻이 되고, ‖A‖\_F와 어떻게 다른가? `np.linalg.norm(A)`는 무엇을 돌려주나? | 행렬식 −2(음수 가능). 프로베니우스 노름은 √30≈5.477(언제나 0 이상). ord 없이 쓰면 스펙트럼 노름 5.465가 아니라 프로베니우스 노름 5.4772 (2·3절). |
| 3 | f=4x²+y²의 (1,1)에서 가장 가파른 상승 방향의 단위벡터와 그 방향의 변화율은? 단위벡터 조건은 어떤 노름 조건인가? | u=(8,2)/√68≈(0.970, 0.243), 변화율 √68≈8.246. ‖u‖₂=1 (4절). |
| 4 | 라쏘는 정확한 0을 만들고 릿지는 못 만드는 이유를 단위공 모양으로 설명하라. | ℓ₁ 단위공(마름모)의 꼭짓점이 축 위에 있어 w₁+2w₂=2의 최소 ℓ₁ 해가 꼭짓점 (0,1)이다. 최소 ℓ₂ 해는 (0.4, 0.8)로 두 성분이 모두 0이 아니다 (2·4절). |
| 5 | η의 '라틴 문자 대응' 네 가지는? χ는 왜 x가 아닌가? | 이름 eta, 전사 ē(고전)·ī(ISO 843)·i, 역사적 후손 H, 닮은꼴 n. χ는 "카이"로 소리는 kh·ch이며 라틴 X에 모양만 물려주었다. 그리스어의 x 소리는 ξ (5절). |
| 6 | Adam의 스텝 크기·감쇠율·안정화 상수를 킹마·바, 굿펠로 등, 파이토치 문서는 각각 어떤 기호로 쓰나? | α·β₁β₂·ε / ε·ρ₁ρ₂·δ / γ(`lr`)·β₁β₂(`betas`)·ϵ(`eps`). 같은 손잡이, 다른 글자 (6절). |
| 7 | softmax(2,1,0.1)은? 모든 로짓에 100을 더하면? 로짓을 10배 하면? | (0.659, 0.242, 0.099). 그대로다(평행이동 불변성). (0.99995, 0.00005, ≈0)으로 거의 원-핫이 된다—온도를 0.1로 낮춘 것과 같다 (7절). |
| 8 | 소프트맥스 야코비 행렬의 행렬식이 언제나 0인 이유는? 정답이 클래스 1이면 z=(2,1,0.1)에서 크로스 엔트로피의 그레이디언트는? | J·1=0. 모든 로짓을 똑같이 올리는 방향은 출력을 바꾸지 않는다. 그레이디언트 s−y=(0.659, −0.758, 0.099) (8절). |
| 9 | 트랜스포머가 QKᵀ를 √d_k로 나누는 이유를 노름과 분산으로 설명하라. | q·k의 분산이 d_k라서 로짓의 표준편차가 √d_k로 커지고 소프트맥스가 포화해 야코비 행렬이 0에 가까워진다. d_k=512에서 나누지 않으면 행의 69%가 사실상 원-핫 (4·9절). |
| 10 | σ와 소프트맥스는 어떤 관계인가? σ(2)를 소프트맥스로 계산하라. | σ(z)=softmax(z,0)₁, softmax(z₁,z₂)₁=σ(z₁−z₂). softmax(3,1)₁=σ(2)=0.8808 (13절). |
| 11 | 시그모이드 은닉층 10개를 쌓으면(가중치 크기 1 이하) 역전파 신호는 최대 몇 배가 되는가? 그런데도 LSTM 게이트가 σ를 쓰는 이유는? | 0.25¹⁰≈9.5×10⁻⁷배. 게이트는 (0,1) 값으로 신호를 곱하는 미분 가능한 스위치이고, 망각 게이트가 1에 가까우면 셀 경로의 야코비 행렬이 항등행렬에 가까워 오히려 소실을 막는다 (10·12절). |
| 12 | 'logistic'은 물류(logistics)와 어원이 같은가? '로짓'은 누가 지었나? | 아니다. 페르휠스트의 logistique는 그리스어 logistikós(계산술), logistics는 프랑스어 logis(숙소)에서 왔다. 로짓은 1944년 버크슨이 프로빗을 본떠 지었다 (11절). |

## 추천 학습 자료

먼저 한국어 자료다. 노름과 그리스 문자는 한국어 위키백과로 표준 용어를 잡고, 시그모이드와 소프트맥스는 그림과 코드가 있는 블로그·위키독스로 직관을 잡은 뒤 영어 원전으로 넘어가는 편이 좋다.

| 자료 | 무엇에 좋은가 | 읽을 때 주의할 점 |
|---|---|---|
| 한국어 위키백과: [노름 공간](https://ko.wikipedia.org/wiki/노름_공간), [행렬 노름](https://ko.wikipedia.org/wiki/행렬_노름) | 노름의 세 공리와 유클리드·맨해튼·상한·작용소·프로베니우스 노름의 표준 용어 | 정의 중심이라 예제가 적다 |
| [한국어 위키백과: 그리스 문자](https://ko.wikipedia.org/wiki/그리스_문자), [나무위키: 그리스 문자](https://namu.moe/w/%EA%B7%B8%EB%A6%AC%EC%8A%A4%20%EB%AC%B8%EC%9E%90) | 문자별 한국어 읽기와 변이형, 파이·피 문제 | 나무위키는 커뮤니티 위키다. 표준국어대사전 표제어는 따로 확인해야 한다 |
| [한국어 위키백과: 시그모이드 함수](https://ko.wikipedia.org/wiki/%EC%8B%9C%EA%B7%B8%EB%AA%A8%EC%9D%B4%EB%93%9C_%ED%95%A8%EC%88%98) | 정의, 단조성·점근선·변곡점, 신경망·통계의 응용 | 일부 수식이 깨져 보일 수 있다 |
| [한국어 위키백과: 로지스틱 함수](https://ko.wikipedia.org/wiki/%EB%A1%9C%EC%A7%80%EC%8A%A4%ED%8B%B1_%ED%95%A8%EC%88%98) | 개체군 성장 모형(환경수용능력 K, 개체당 증가율 r), 페르휠스트(1838) | 신경망·로짓은 다루지 않는다 |
| [한국어 위키백과: 소프트맥스 함수](https://ko.wikipedia.org/wiki/%EC%86%8C%ED%94%84%ED%8A%B8%EB%A7%A5%EC%8A%A4_%ED%95%A8%EC%88%98) | "로지스틱 함수의 다차원 일반화"라는 정의와 용어 | 한 단락짜리 짧은 문서라 영어판 Softmax function을 함께 보는 것이 좋다 |
| [한국어 위키백과: 로지스틱 회귀](https://ko.wikipedia.org/wiki/%EB%A1%9C%EC%A7%80%EC%8A%A4%ED%8B%B1_%ED%9A%8C%EA%B7%80) | 오즈·로짓, 다항 로지스틱 회귀와 소프트맥스, 최대가능도 추정 | 기원을 콕스(1958)에만 돌리는 서술은 단순화다(11절) |
| [공돌이의 수학정리노트: 로지스틱 회귀](https://angeloyeo.github.io/2020/09/23/logistic_regression.html) | 시그모이드의 위치와 가파름을 슬라이더로 바꿔 보는 인터랙티브 그림, 크로스 엔트로피와 그레이디언트 (P−y)X, 경사 하강 애니메이션 | 오즈·로짓·최대가능도라는 이름은 쓰지 않는다 |
| [공돌이의 수학정리노트: 서포트 벡터 머신(SVM)](https://angeloyeo.github.io/2020/09/30/SVM.html) | 마진 2/‖w‖의 유도, 쌍대 변수 αᵢ, 커널 K와 기저 변환 φ | 하드 마진만 다루어 슬랙 변수는 나오지 않는다 |
| 공돌이의 수학정리노트: [정보 엔트로피](https://angeloyeo.github.io/2020/10/26/information_entropy.html), [행벡터의 의미와 벡터의 내적](https://angeloyeo.github.io/2020/09/09/row_vector_and_inner_product.html), [경사하강법](https://angeloyeo.github.io/2020/08/16/gradient_descent.html) | 크로스 엔트로피의 바탕, 내적과 길이, 학습률의 직관 | 앞의 두 글은 이번 조사에서 제목만 확인했다 |
| 위키독스 [『딥 러닝을 이용한 자연어 처리 입문』](https://wikidocs.net/book/2155): [06-05 로지스틱 회귀](https://wikidocs.net/22881), [06-09 소프트맥스 회귀](https://wikidocs.net/35476) | 코드와 함께 보는 이진·다중 분류 실습 | 이번 조사에서는 목차와 제목만 확인했다(본문 접속 실패) |
| 노름 해설 블로그: [velog "노름Norm"](https://velog.io/@calico/노름Norm), [morningcoding "L1 L2 Norm의 세계 맨해튼부터 유클리드 무한대까지"](https://morningcoding.tistory.com/entry/L1-L2Norm%EC%9D%98-%EC%84%B8%EA%B3%84-%EB%A7%A8%ED%95%B4%ED%8A%BC%EB%B6%80%ED%84%B0-%EC%9C%A0%ED%81%B4%EB%A6%AC%EB%93%9C-%EB%AC%B4%ED%95%9C%EB%8C%80%EA%B9%8C%EC%A7%80) | ℓ₁·ℓ₂·ℓ∞를 그림으로 설명하는 입문 글 | 검색 결과에서 제목만 확인했다 |
| [PyTorch 한국어 튜토리얼: torch.autograd에 대한 간단한 소개](https://tutorials.pytorch.kr/beginner/blitz/autograd_tutorial.html) | 학습률과 그레이디언트를 코드로 확인 | 앞선 보고서에서 소개한 자료다 |

다음은 영어 원전과 문서다.

| 자료 | 무엇에 좋은가 |
|---|---|
| [Goodfellow et al., 『Deep Learning』 2장](https://www.deeplearningbook.org/contents/linear_algebra.html) | 노름의 정의, L1·L2·최댓값·프로베니우스 노름, "L0 노름"이라는 용어 비판(§2.5) |
| 같은 책 [4장](https://www.deeplearningbook.org/contents/numerical.html), [6장](https://www.deeplearningbook.org/contents/mlp.html), [8장](https://www.deeplearningbook.org/contents/optimization.html), [10장](https://www.deeplearningbook.org/contents/rnn.html) | 소프트맥스의 수치 안정성(§4.1), 시그모이드·소프트맥스 출력과 손실(§6.2.2), 은닉 유닛(§6.3), 최적화 알고리즘의 기호(8장), LSTM·GRU 게이트(§10.10) |
| [Wikipedia: Norm (mathematics)](https://en.wikipedia.org/wiki/Norm_%28mathematics%29), [Matrix norm](https://en.wikipedia.org/wiki/Matrix_norm) | 공리, p-노름과 단위공, 행렬 노름의 종류와 첨자 관례 |
| [Wikipedia: Softmax function](https://en.wikipedia.org/wiki/Softmax_function), [LogSumExp](https://en.wikipedia.org/wiki/LogSumExp) | 정의, 볼츠만·루스·브라이들의 역사, 온도, LSE와의 관계 |
| [Wikipedia: Logistic function](https://en.wikipedia.org/wiki/Logistic_function), [Sigmoid function](https://en.wikipedia.org/wiki/Sigmoid_function), [Logit](https://en.wikipedia.org/wiki/Logit), [Logistic regression](https://en.wikipedia.org/wiki/Logistic_regression) | 로지스틱의 성질·응용·이름의 역사, 로짓과 프로빗의 계보 |
| [Wikipedia: Greek letters used in mathematics, science, and engineering](https://en.wikipedia.org/wiki/Greek_letters_used_in_mathematics,_science,_and_engineering), [Greek alphabet](https://en.wikipedia.org/wiki/Greek_alphabet), [Eta](https://en.wikipedia.org/wiki/Eta) | 문자별 의미 목록, 문자의 역사와 발음, η의 모든 용례 |
| [Bridle, NIPS 2 (1989/1990)](https://proceedings.nips.cc/paper_files/paper/1989/file/0336dcbab05b9d5ad24f4333c7658a0e-Paper.pdf) | "soft max"라는 이름이 처음 나온 원문, 소프트맥스와 상대 엔트로피가 "출력 − 목표"를 낳는다는 관찰 |
| [Vaswani et al. 2017](https://arxiv.org/abs/1706.03762) | 어텐션의 1/√d_k와 그 분산 논증(§3.2.1) |
| [Hinton, Vinyals & Dean 2015](https://arxiv.org/abs/1503.02531), [Guo et al. 2017](https://arxiv.org/abs/1706.04599) | 온도의 두 쓰임: 지식 증류와 보정 |
| [Sutton & Barto 표기 요약](https://bss-osca.github.io/rl/misc/sutton-notation.pdf) | 기호를 먼저 선언하는 모범 사례 (α, γ, ε, λ, π, η(s) 등) |
| PyTorch 문서: [CrossEntropyLoss](https://docs.pytorch.org/docs/2.15/generated/torch.nn.CrossEntropyLoss.html), [BCEWithLogitsLoss](https://docs.pytorch.org/docs/2.15/generated/torch.nn.BCEWithLogitsLoss.html), [clip_grad_norm_](https://docs.pytorch.org/docs/2.15/generated/torch.nn.utils.clip_grad_norm_.html), [SGD](https://docs.pytorch.org/docs/2.15/generated/torch.optim.SGD.html) | 로짓을 받는 손실, 노름 클리핑, 기호와 인자 이름의 대응 |
| [scikit-learn SVM 사용자 가이드](https://scikit-learn.org/stable/modules/svm.html) | 마진과 ‖w‖, C의 의미, 슬랙 변수 ζᵢ |
| [Miller: Earliest Known Uses (N)](https://mathshistory.st-andrews.ac.uk/Miller/mathword/n/), [Symbols for Matrices and Vectors](https://mathshistory.st-andrews.ac.uk/Miller/mathsym/matrices/) | "노름"이라는 말과 막대 기호의 역사 |

권하는 순서는 이렇다. 노름은 한국어 위키백과 노름 공간으로 용어를 잡고 『Deep Learning』 §2.5와 위키백과 Norm·Matrix norm으로 정리한 뒤, 앞선 보고서의 5·8·9절을 "노름의 눈"으로 다시 읽는다. 그리스 문자는 이 보고서의 두 24자 표를 곁에 두고, 새 논문을 열 때마다 표기 절이나 알고리즘 상자의 선언부터 읽는 습관을 들인다(서튼·바르토의 표기 요약이 좋은 본보기다). 시그모이드와 소프트맥스는 공돌이의 수학정리노트 로지스틱 회귀(그림)와 위키독스의 로지스틱 회귀·소프트맥스 회귀(코드)로 직관을 잡고, 『Deep Learning』 §6.2.2와 브라이들의 원문으로 "출력 − 목표" 그레이디언트의 뿌리를 확인한 뒤, 바스와니 등의 §3.2.1과 파이토치 손실 함수 문서로 어텐션과 실무 코드까지 이어 가면 된다.
