# 선형 근사 하나가 행렬식과 그레이디언트를 잇는다

**행렬식(determinant)은 정사각 행렬이 나타내는 선형변환이 넓이·부피를 몇 배로 바꾸는지(부호는 방향이 뒤집혔는지)를 알려 주는 하나의 수이고, 그레이디언트(gradient)는 다변수 함수의 편미분을 모은 벡터로서 어떤 단위 방향 u로의 변화율이든 내적 ∇f·u 하나로 계산하게 해 주는 도구다.** 둘은 서로 다른 과목의 주제처럼 보이지만, 매끄러운 함수를 한 점 근처에서 가장 잘 근사하는 선형 사상, 즉 야코비 행렬(Jacobian matrix)이라는 같은 대상의 두 얼굴이다. 출력이 하나인 함수의 야코비 행렬은 1×n 행벡터 ∇fᵀ이고, 입력과 출력의 차원이 같은 함수의 야코비 행렬식 det J는 그 점 근처의 국소 부피 배율이며, 연쇄 법칙(chain rule)은 이 야코비 행렬들을 곱하는 규칙이다. 방향 미분(directional derivative)은 D_u f = ∇f·u = ‖∇f‖cos θ이므로 u가 ∇f와 같은 방향일 때 최대 ‖∇f‖, 정반대일 때 최소 −‖∇f‖가 되며, 이것이 "그레이디언트는 가장 가파른 상승 방향"이라는 명제의 증명 전부다. 학습자의 예제 f(x,y)=4x²+y²의 점 (1,1)에서는 **∇f=(8,2), 최대 증가율 √68≈8.246, 등위선 방향의 변화율 0**이다. dy/dx를 분수처럼 약분해도 되는 이유는 "극한은 곱과 (0이 아닌 값의) 역수를 보존한다"는 정리들이 1변수 1계 도함수에 대해 그 계산을 보증하기 때문이며, 2계 도함수·편미분의 역수·여러 경로가 얽힌 경우에는 깨진다—그때의 올바른 규칙은 야코비 행렬의 곱과 역행렬이다. 이 그림은 곧바로 쓰인다: 경사 하강법은 −∇L 방향으로 걷되 안정적인 학습률의 상한을 헤세 행렬(Hessian)의 최대 고윳값이 정하고(예제에서 η<0.25), 역전파는 벡터-야코비 곱의 사슬이며, 로봇 팔은 야코비 행렬식이 0인 특이 자세(singularity)에서 손끝이 한 방향으로 움직일 능력을 잃는다(평면 2링크 팔에서 det J=l₁l₂ sin θ₂). 어느 맥락에서든 **"det=0"은 "국소 선형 사상이 한 방향을 짓눌렀다"는 같은 뜻**이다.

> **읽는 법.** 본문의 수치 예제(특히 f(x,y)=4x²+y²와 점 (1,1))는 리서치 과정에서 Python(NumPy, 정확한 유리수 연산)으로 재계산해 검증한 값이며 대부분 손으로도 확인할 수 있다. 출처 링크가 붙지 않은 수치는 이런 직접 계산 값이다. 영어 용어는 처음 나올 때 괄호에 병기했고, 한국어 표기가 여럿인 용어(그레이디언트, 야코비 행렬 등)는 해당 절에서 정리했다.

## 1. 행렬식은 선형변환이 넓이와 부피를 몇 배로 바꾸는지 잰다

### 단위 정사각형 하나의 운명이 모든 도형의 배율을 정한다

3Blue1Brown의 「선형대수의 본질(Essence of Linear Algebra)」 6장은 "계산의 목적은 숫자가 아니라 통찰"이라는 해밍(Richard Hamming)의 말로 시작해, 행렬식을 공식이 아니라 기하학으로 정의한다 ([3Blue1Brown](https://www.3blue1brown.com/lessons/determinant/)). 행렬을 기저벡터 î=(1,0), ĵ=(0,1)이 어디로 가는지 적어 둔 선형변환(linear transformation)으로 읽으면, 열이 (3,0)과 (0,2)인 행렬은 î를 3배, ĵ를 2배로 늘려 단위 정사각형을 넓이 6인 직사각형으로 만든다. 선형변환은 격자선을 평행하고 등간격인 채로 유지하므로 한 칸에 일어난 일이 모든 칸에 똑같이 일어나고, 어떤 도형이든 아주 작은 격자 칸으로 근사할 수 있으니 **모든 영역의 넓이가 같은 배율로 변한다**. 이 배율이 그 변환의 행렬식이다. 이 말을 정리로 적고 끝까지 증명한 글이 [Interactive Linear Algebra §4.3 「Determinants and Volumes」](https://textbooks.math.gatech.edu/ila/determinants-volumes.html)이다. 공간이 직선이나 한 점으로 짓눌리면 모든 넓이가 0이 되므로 행렬식은 0이고, ĵ가 î의 왼쪽이 아니라 오른쪽에 놓이게 되는 변환—종이를 뒤집는 것과 같은 변환—은 방향(orientation)을 뒤집으므로 행렬식이 음수가 되며, 이때도 절댓값은 여전히 넓이 배율이다 ([3Blue1Brown](https://www.3blue1brown.com/lessons/determinant/)). 음수가 "자연스러운" 이유는 연속성으로 볼 수 있다. î를 ĵ 쪽으로 돌려 넘기는 행렬 [[cos t, 0], [sin t, 1]]의 행렬식은 cos t라서 t=0°, 45°, 90°, 135°, 180°에서 1, 0.707, 0, −0.707, −1로, î가 ĵ와 겹치는 순간 0을 지나 음수로 넘어간다. 3차원에서는 단위 정육면체가 평행육면체(parallelepiped)로 바뀌고 행렬식은 그 부피 배율이며, 부호는 오른손 법칙으로 판정한다. 위키백과의 표현으로 2×2 행렬식은 두 열벡터가 만드는 평행사변형의 "부호 있는 넓이(signed area)"인데 ([Wikipedia: Determinant](https://en.wikipedia.org/wiki/Determinant)), 이 부호는 도형이 아니라 **벡터의 순서**에 붙는다—두 열을 바꾸면 같은 평행사변형인데도 부호가 뒤집힌다.

공식 ad−bc도 그림에서 나온다. 3B1B는 b=c=0이면 a×d 직사각형이고, b나 c 중 하나만 0이면 밑변 a·높이 d인 평행사변형이라 넓이가 여전히 ad라는 두 쉬운 경우를 보여 준다 ([3Blue1Brown](https://www.3blue1brown.com/lessons/determinant/)). 일반적인 경우(a,b,c,d>0, ad>bc)는 열 (a,c)와 (b,d)가 만드는 평행사변형을 (a+b)×(c+d) 상자에 넣고, 바깥에 남는 직각삼각형 두 쌍(넓이 합 ac와 bd)과 b×c 직사각형 두 개(합 2bc)를 빼면 된다: (a+b)(c+d)−ac−bd−2bc=**ad−bc**. 예컨대 (a,b,c,d)=(3,1,1,2)이면 12−7=5=3·2−1·1이다. 스트랭(Gilbert Strang)의 MIT 18.06 강의는 같은 값을 소거법으로 얻는다: 피벗(pivot) a와 d−(c/a)b를 곱하면 ad−bc다 ([Strang 18강](https://dspace.mit.edu/bitstream/handle/1721.1/59010/18-06-spring-2005/contents/video-lectures/1806_2005L18.pdf)). 아래 표는 2×2 행렬식이 무엇을 말하는지 한눈에 보여 준다. 이 보고서에서 [[a,b],[c,d]]는 첫 행이 (a,b), 둘째 행이 (c,d)인 행렬이고, î와 ĵ가 옮겨 가는 곳은 열 (a,c)와 (b,d)다.

| 행렬 | 변환의 종류 | det | 기하학적 의미 |
|---|---|---|---|
| diag(3,2) | 축 방향 늘이기 | 6 | 넓이 6배 |
| [[1,1],[0,1]] | 층밀림(shear) | 1 | 모양은 기울지만 넓이 보존 |
| [[1,0],[0,−1]] | x축 대칭 | −1 | 넓이 보존, 방향 뒤집힘 |
| [[0,−1],[1,0]] | 90° 회전 | 1 | 넓이·방향 모두 보존 |
| [[1,2],[3,4]] | 3B1B의 질문 | −2 | 넓이 2배, 방향 뒤집힘 |
| [[1,2],[2,4]] | 직선으로 짓눌림 | 0 | 넓이 0, 벡터 (2,−1)이 0으로 감 |

로보틱스와도 바로 이어진다. DH 파라미터로 좌표계를 쌓을 때 곱하는 회전 행렬 Rz(θ)Rx(α)는 행렬식이 +1이라 부피와 오른손 좌표계를 모두 보존하고, 거울 반사 diag(1,1,−1)은 행렬식이 −1이라 오른손 좌표계를 왼손 좌표계로 바꾼다. "고유 회전 = 행렬식이 +1인 직교행렬(SO(3))"이라는 정의가 여기서 나온다.

### 여섯 가지 계산법이 같은 수를 내는 이유는 '유일성' 정리다

정밀한 정의는 기하학적 직관을 공리로 옮긴 것이다. 위키백과는 행렬식을 "항등행렬에서 1이 되는, 열(또는 행)에 대한 유일한 교대 다중선형 형식(alternating multilinear form)"으로 특징짓는다 ([Wikipedia: Determinant](https://en.wikipedia.org/wiki/Determinant)). 스트랭은 이를 세 성질로 가르친다: det I=1, 두 행을 바꾸면 부호가 바뀜, 그리고 **각 행에 대해 따로따로** 선형임. 그는 마지막 성질이 det(A+B)=det A+det B를 뜻하지 않는다고 못 박는다 ([Strang 18강](https://dspace.mit.edu/bitstream/handle/1721.1/59010/18-06-spring-2005/contents/video-lectures/1806_2005L18.pdf))—실제로 det(I₂+I₂)=4지만 det I₂+det I₂=2다. 이 세 성질만으로 공식이 강제된다. 각 열을 표준기저로 전개하면 다중선형성 때문에 nⁿ개의 항이 생기고, 교대성 때문에 같은 기저벡터가 두 번 나오는 항은 모두 0이 되어 n!개의 순열 항만 남으며, 각 항의 계수는 기저를 제자리로 되돌리는 교환 횟수의 홀짝, 즉 순열의 부호다. 그 결과가 라이프니츠 공식(Leibniz formula) det A=Σ_σ sgn(σ)·Π_j a_{σ(j),j}이고, 거꾸로 이 합이 세 성질을 만족하므로 **세 성질을 만족하는 함수는 정확히 하나뿐**이다. 그래서 라플라스 전개(Laplace expansion, 여인수 전개)는 같은 합을 묶은 것이고, 피벗의 곱은 행 연산 규칙의 결과이며, 고윳값(eigenvalue, 흔히 고유값)의 곱은 특성다항식(characteristic polynomial) det(λI−A)에 λ=0을 넣은 결과이고, 부피는 같은 규칙을 따르는 또 하나의 함수일 뿐이다 ([Wikipedia: Determinant](https://en.wikipedia.org/wiki/Determinant)). 액슬러(Sheldon Axler)처럼 아예 "고윳값들의 곱"을 정의로 삼는 교재도 있다 ([Axler 1995](https://sites.math.rutgers.edu/~zeilberg/akherim/axler1995.pdf)). 행렬 A=[[2,−1,0],[1,2,1],[0,1,3]]으로 확인하면 사뤼스 법칙, 첫 행 여인수 전개 2·5+1·3, 피벗의 곱 2·(5/2)·(13/5), 스칼라 삼중곱 u·(v×w), 고윳값(약 1.767±0.793i와 3.466)의 곱이 모두 **13**이다. 열벡터 u, v, w가 만드는 평행육면체의 부피가 13이고 오른손계라는 뜻이며, v와 w를 바꾸면 같은 입체인데 −13이 된다.

### 곱의 법칙과 "det=0"이 뜻하는 것

3B1B는 det(M₁M₂)=det(M₁)det(M₂)를 "한 문장으로 설명할 수 있는가?"라는 퍼즐로 남긴다 ([3Blue1Brown](https://www.3blue1brown.com/lessons/determinant/)). 답은 이렇다: 먼저 M₂가 모든 넓이를 det(M₂)배 하고 이어서 M₁이 det(M₁)배 하므로 합성은 두 배율의 곱만큼 바꾸며, 방향 뒤집힘도 ±1처럼 곱해진다(두 번 뒤집으면 원래대로). 이 곱의 정리는 1812년 코시(Cauchy)가 처음 증명했다 ([MacTutor](https://mathshistory.st-andrews.ac.uk/HistTopics/Matrices_and_determinants/)). 여기서 det(A⁻¹)=1/det A, det(cA)=cⁿ det A(3차원 상자의 모든 변을 두 배 하면 부피는 8배), det(Aᵀ)=det A가 따라 나온다 ([Strang 18강](https://dspace.mit.edu/bitstream/handle/1721.1/59010/18-06-spring-2005/contents/video-lectures/1806_2005L18.pdf)). 그리고 가장 중요한 동치가 있다: **det A=0 ⇔ A가 가역(invertible)이 아님 ⇔ 열벡터들이 일차종속(linearly dependent) ⇔ Ax=0이 0이 아닌 해를 가짐 ⇔ 0이 고윳값** ([Wikipedia: Determinant](https://en.wikipedia.org/wiki/Determinant); [Strang 18강](https://dspace.mit.edu/bitstream/handle/1721.1/59010/18-06-spring-2005/contents/video-lectures/1806_2005L18.pdf)). 직관은 하나다. 공간이 한 차원 짓눌리면 여러 입력이 같은 출력으로 뭉개져 정보가 사라지고, 직선을 다시 평면으로 펼 수는 없으니 역변환이 존재할 수 없다. [[1,2],[2,4]]는 둘째 열이 첫째 열의 2배라서 단위 정사각형의 네 꼭짓점이 모두 직선 y=2x 위로 떨어지고 벡터 (2,−1)이 0으로 보내진다. 같은 논리로 "λ가 고윳값 ⇔ (A−λI)x=0이 0 아닌 해를 가짐 ⇔ det(A−λI)=0"이 되어 특성방정식이 나온다. 또 대칭행렬이 양의 정부호(positive definite)인지는 선행 주소행렬식(leading principal minor)이 모두 양수인지로 판정할 수 있는데(실베스터 판정법, [Wikipedia: Determinant](https://en.wikipedia.org/wiki/Determinant)), 공분산 행렬이나 SVM의 커널 행렬처럼 "양의 (준)정부호여야 하는" 행렬을 다룰 때 이 연결이 쓰인다.

### 컴퓨터는 행렬식을 정의대로 계산하지 않는다

라이프니츠 공식은 n!개의 항을 더하므로 20×20 행렬이면 약 2.43×10¹⁸항이고, 초당 10⁹항을 계산해도 **약 77년**이 걸린다. 반면 가우스 소거(LU 분해)는 약 2n³/3번의 연산으로 끝나며 ([Wikipedia: Gaussian elimination](https://en.wikipedia.org/wiki/Gaussian_elimination)), MATLAB과 NumPy의 행렬식 함수도 LU 분해 후 피벗을 곱하고 행 교환의 부호를 보정한다 ([MATLAB det](https://www.mathworks.com/help/matlab/ref/det.html); [NumPy slogdet](https://numpy.org/doc/stable/reference/generated/numpy.linalg.slogdet.html)). 3×3에서 외우는 사뤼스 법칙은 "고차원으로 이어지지 않는다" ([Wikipedia: Determinant](https://en.wikipedia.org/wiki/Determinant))—4×4에서는 대각선 곱이 8개뿐인데 필요한 항은 24개이고, 4-순환 순열이 홀순열이라 부호 패턴마저 틀린다. 더 중요한 함정은 **행렬식의 크기가 '특이 행렬에 얼마나 가까운가'를 말해 주지 않는다**는 점이다. MATLAB 문서는 특이성 검사에 det 대신 cond나 rcond를 쓰라고 경고하면서, `eye(10)*0.0001`은 행렬식이 10⁻⁴⁰이지만 조건수(condition number)가 1이라 전혀 나쁘지 않은 행렬이고, 정확히 특이한 17×17 행렬의 계산된 행렬식이 2.67×10¹⁰으로 나올 수 있다는 예를 든다 ([MATLAB det](https://www.mathworks.com/help/matlab/ref/det.html)). 거꾸로 층밀림 [[1,1000],[0,1]]은 행렬식이 1이지만 특잇값(singular value)이 1000.001과 0.001이라 조건수가 10⁶이다. 행렬식은 n제곱으로 스케일되는 양이고 |det A|가 모든 특잇값의 곱이라서, 작은 특잇값 하나를 큰 특잇값들이 가려 버리기 때문이다. 그래서 실무에서는 랭크·조건수·SVD로 특이성을 판단하고, 행렬식이 필요하면 로그 값을 계산한다: `np.linalg.det(np.eye(500)*0.1)`은 언더플로로 0.0을 내지만 `slogdet`은 (1, −1151.29)를 정확히 돌려준다 ([NumPy slogdet](https://numpy.org/doc/stable/reference/generated/numpy.linalg.slogdet.html)). 다변량 가우스 분포의 로그 밀도와 정규화 흐름(7절)이 모두 log det을 포함하므로 ML에서 이 습관은 필수다. 크라메르 공식(Cramer's rule)도 이론적으로 아름답지만 스트랭은 계산용으로는 "재앙적인 방법"이라 부른다 ([Strang 20강](https://dspace.mit.edu/bitstream/handle/1721.1/59010/18-06-spring-2005/contents/video-lectures/1806_2005L20.pdf)).

역사는 의외로 행렬보다 행렬식이 먼저다. 일본의 세키 다카카즈(関孝和)가 1683년, 라이프니츠가 1693년에 독립적으로 연립방정식의 풀이 조건으로 행렬식을 다뤘고, 크라메르(1750)가 n원 연립방정식의 공식을 증명 없이 제시했다 ([Wikipedia: Determinant](https://en.wikipedia.org/wiki/Determinant); [MacTutor](https://mathshistory.st-andrews.ac.uk/HistTopics/Matrices_and_determinants/)). "determinant"라는 단어는 가우스(1801)가 이차형식의 성질을 "결정하는" 수—오늘날 판별식에 해당하는 양—에 붙인 이름이었고, 1812년 코시가 이를 현대적 의미로 옮겼으며 ([Miller: Earliest Uses (D)](https://mathshistory.st-andrews.ac.uk/Miller/mathword/d/)), "matrix"는 그보다 늦은 1850년 실베스터(Sylvester)의 조어다 ([MacTutor](https://mathshistory.st-andrews.ac.uk/HistTopics/Matrices_and_determinants/)). 한국어로는 행렬식(行列式)이 표준이다 ([한국어 위키백과: 행렬식](https://ko.wikipedia.org/wiki/행렬식)). KOCW 한양대 선형대수 강의의 일부 제목이 "행렬의 판별식"이라 쓰는 것은 비표준 용어지만 ([학습자 노트](https://crackyachae.github.io/study/mathematics/hyu-linear-algebra/4-2-prop-of-determinant)), 우연히도 가우스의 원래 용법을 닮았다.

## 2. 다변수 함수에서는 방향이 무한히 많아져 1변수 정리 여럿이 깨진다

다변수 함수(multivariable function)는 n개의 실수, 즉 n-순서쌍 (x₁,…,xₙ)을 입력으로 받는 함수다 ([Wikipedia: Function of several real variables](https://en.wikipedia.org/wiki/Function_of_several_real_variables)). 출력이 실수 하나인 f: ℝⁿ→ℝ는 공간의 각 점에 수를 하나씩 붙이므로 스칼라장(scalar field)이라고도 부르고, 출력이 여러 개인 f: ℝⁿ→ℝᵐ는 벡터값 함수(vector-valued function)이며 그 도함수가 7절의 m×n 야코비 행렬이다. 사다리의 맨 아래에 있는 상수는 정확한 의미에서 "변수가 0개인 함수"다. 위키백과의 항수(arity) 항목은 "상수는 항수 0인 연산, 즉 영항 연산(nullary operation)의 출력으로 볼 수 있다"고 쓴다 ([Wikipedia: Arity](https://en.wikipedia.org/wiki/Arity)). 0개 실수의 순서쌍은 빈 순서쌍 () 하나뿐이라 ℝ⁰은 한 점이고, 그 위의 함수는 값 하나와 같다. 이것은 ℝⁿ 위의 상수함수 f(x)=c와 구별해야 한다. 후자는 입력 n개를 받되 무시하는 함수로, 그래프는 수평 초평면이고 그레이디언트는 어디서나 0이다. 그래프의 차원도 사다리를 따른다: 상수는 점, 1변수 함수는 평면 위 곡선, 2변수 함수는 3차원 공간의 곡면이고 ([OpenStax §4.1](https://openstax.org/books/calculus-volume-3/pages/4-1-functions-of-several-variables)), 3변수 함수의 그래프는 4차원에 놓여 그릴 수 없으므로 등위면(level surface), 등고선도(contour map), 한 변수만 남기고 나머지를 고정한 단면(vertical trace) 같은 대체 도구를 쓴다 ([OpenStax §4.1](https://openstax.org/books/calculus-volume-3/pages/4-1-functions-of-several-variables)).

| 측면 | 상수 (변수 0개) | 1변수 함수 | n≥2변수 함수 |
|---|---|---|---|
| 정의역 | 한 점 ℝ⁰={()} | 구간 ⊂ ℝ | 영역 ⊂ ℝⁿ |
| 그래프 | 점 하나 | ℝ²의 곡선 | ℝⁿ⁺¹의 n차원 초곡면 (n=2면 곡면, n≥3이면 그릴 수 없음) |
| 등위집합 f=k | 전체 또는 공집합 | 대개 고립된 점들 | 대개 (n−1)차원: 곡선, 곡면, 초곡면 |
| 한 점에서의 변화율 | 없음 | 수 하나 f′(a) | 방향마다 하나: ∇f·u |
| 극한의 접근 경로 | 없음 | 좌·우 두 개 | 무한히 많은 방향과 곡선 경로 |
| "미분가능" | 자명 | f′(a) 존재와 동치 | 편미분 존재보다 강한 조건 |
| 임계점의 종류 | — | 극대, 극소, 변곡형 정류점 | 극대, 극소, 안장점 |
| 국소→전역 | — | 유일한 임계점이 극대면 최대 | 성립하지 않음 |
| 단조성 | — | 증가·감소가 정의됨 | 방향별로만, 또는 성분별 부분순서로만 |
| 연속 단사 | — | 강단조와 동치 | 열린 집합 위 연속 스칼라 함수는 단사 불가 |
| 1차 근사 | 자기 자신 | 접선 | 접평면 f(a)+∇f(a)·(x−a) |
| 2차 항 | — | ½f″(a)h² | ½hᵀHh |
| 적분 | c × 길이 | 넓이, 미적분 기본정리 | 부피, 푸비니, \|det J\|, 스토크스 정리 |

정의는 1변수에서 거의 글자 그대로 옮겨 오지만, 1변수 정리 중 상당수는 "직선에는 방향이 두 개뿐이고, 순서가 있고, 돌아갈 길이 없다"는 사실에 기대고 있어서 깨진다. 극한부터 그렇다. 1변수에서는 좌극한과 우극한만 맞으면 되지만, 2변수에서는 무한히 많은 방향과 곡선 경로가 모두 같은 값을 줘야 한다 ([OpenStax §4.2](https://openstax.org/books/calculus-volume-3/pages/4-2-limits-and-continuity)). OpenStax의 예 2xy/(3x²+y²)는 y=0을 따라가면 0, y=x를 따라가면 1/2라서 원점에서 극한이 없다. 더 교묘한 x²y/(x⁴+y²)는 **원점을 지나는 모든 직선을 따라 0으로 가는데도** 포물선 y=x² 위에서는 값이 정확히 1/2이라 극한이 존재하지 않는다(위키백과도 같은 성질의 예를 든다, [Wikipedia: Function of several real variables](https://en.wikipedia.org/wiki/Function_of_several_real_variables)). xy/(x²+y²)는 x만 움직이든 y만 움직이든 연속이지만 y=x 위에서 늘 1/2이라 원점에서 불연속이다. 3절에서 보듯 편미분이 모두 존재해도 미분가능하지 않을 수 있고, "도함수가 0이면 상수"라는 정리도 정의역이 연결(connected)되어 있을 때만 성립한다 ([Wikipedia: Mean value theorem](https://en.wikipedia.org/wiki/Mean_value_theorem)). arctan(y/x)+arctan(x/y)는 네 사분면 어디서나 그레이디언트가 0인데도 값은 (π/2)·sign(xy)로 사분면마다 다르다.

국소에서 전역으로 넘어가는 정리도 깨진다. 1변수에서는 임계점이 하나뿐이고 그것이 극대라면 최대이며, 두 극대 사이에는 반드시 극소가 있다. 그러나 f=3xeʸ−x³−e³ʸ는 임계점이 (1,0) 하나뿐이고 그곳이 엄격한 극대(f=1)인데도 f(−3,0)=17이라 최대가 아니다 ([MathWorld: Only Critical Point in Town Test](https://mathworld.wolfram.com/OnlyCriticalPointinTownTest.html)). f=−(x²−1)²−(x²y−x−1)²는 극대점 (1,2)와 (−1,0)만 가지고 그 사이에 안장점도 극소점도 없다(스튜어트 『미적분학』 14장 연습문제, [Vaia 풀이 페이지](https://www.vaia.com/en-us/textbooks/math/calculus-early-transcendentals-6-edition/chapter-14/problem-37-for-functions-of-one-variable-it-is-impossible-fo)). 2차원에서는 골짜기를 "돌아서" 갈 수 있고, 있어야 할 임계점이 무한대로 도망가 버리기 때문이다. 순서도 문제다. ℝⁿ의 자연스러운 성분별 순서는 부분순서(partial order)라서 (1,0)과 (0,1)은 비교할 수 없으므로 ([Wikipedia: Product order](https://en.wikipedia.org/wiki/Product_order)) "증가함수"는 "어떤 방향으로 증가"라는 뜻으로만 쓸 수 있다. 또 열린 집합 위의 연속인 스칼라 함수는 결코 일대일(단사, injective)일 수 없다. 평면에서 한 점을 빼도 연결돼 있지만 구간에서 한 점을 빼면 끊어지기 때문이다 ([Joy of Mathematics](https://pathtomathematics.blogspot.com/2016/11/mathbbr2-rightarrow-mathbbr.html)). 그래서 n≥2이면 등위집합이 거대하고, 손실 함수에서 같은 손실을 내는 파라미터가 무수히 많은 것은 예외가 아니라 원칙이다. ℝⁿ→ℝⁿ 사상에서는 야코비 행렬식이 어디서나 0이 아니어도 국소적으로만 역함수가 존재한다: F(x,y)=(eˣcos y, eˣsin y)는 det J=e²ˣ>0인데도 F(0,0)=F(0,2π)이다 ([Wikipedia: Inverse function theorem](https://en.wikipedia.org/wiki/Inverse_function_theorem)).

반대로 2변수 이상에서만 생기는 현상도 있다. 첫째, 변화율이 방향마다 다르다(5절의 방향 미분). 둘째, 한 방향으로는 극소, 다른 방향으로는 극대인 안장점(saddle point)이 생긴다. x²−y²의 원점이 대표적이고, 2차 판정이 아무 말도 못 하는 퇴화한 '원숭이 안장' x³−3xy²도 있다 ([Wikipedia: Saddle point](https://en.wikipedia.org/wiki/Saddle_point)). 셋째, 변수 사이의 상호작용(interaction), 즉 "한 변수의 효과가 다른 변수의 상태에 따라 달라지는 것"이 생긴다 ([Wikipedia: Interaction (statistics)](https://en.wikipedia.org/wiki/Interaction_%28statistics%29)). f=x+y+xy에서 x를 1 늘린 효과는 1+y라서 y=−1, 0, 2일 때 0, 1, 3으로 바뀌고, 이는 혼합 편미분 f_xy=1≠0으로 측정된다. XOR가 x₁+x₂−2x₁x₂로 쓰인다는 사실은 선형 모델이 XOR를 풀지 못하는 이유가 바로 이 곱셈 항, 즉 상호작용의 부재임을 보여 준다.

ML 학습자에게 특히 중요한 점은 "변수·파라미터·상수"가 기호의 고유한 성질이 아니라 **역할**이라는 것이다. 위키백과는 "기호의 지위를 파라미터와 변수 사이에서 바꾸면 수학적 대상으로서의 함수가 바뀐다"고 쓴다 ([Wikipedia: Parameter](https://en.wikipedia.org/wiki/Parameter)). 같은 식 ℓ(f(x;θ),y)가 학습 때는 데이터를 상수로 둔 θ의 함수 L(θ)이고, 추론 때는 θ를 고정한 x의 함수다. 그래서 손실에 상수를 더해도 그레이디언트와 최소점은 그대로지만, 모델 안의 편향 b는 입력 x에 대해서는 상수(경계면을 평행이동)이면서 θ에 대해서는 학습되는 변수(∂f/∂b=1)다. 로봇에서도 역기구학에서는 관절각이 변수이고 링크 길이가 파라미터지만, 기구학 보정(calibration)에서는 역할이 뒤바뀐다. 차원이 커지면 함수를 "훑어보는" 방법은 불가능해진다. 축마다 10점씩 격자를 만들면 10ⁿ개가 필요하고(벨만이 1957년 "차원의 저주(curse of dimensionality)"라 이름 붙였다, [Wikipedia: Curse of dimensionality](https://en.wikipedia.org/wiki/Curse_of_dimensionality)), 유한차분으로 그레이디언트를 구하면 함수를 n+1번 계산해야 한다. 역방향 자동미분(reverse-mode automatic differentiation), 즉 역전파는 함수 한 번 계산의 상수배(c<6, 보통 2–3배)로 n개의 편미분을 모두 준다 ([Baydin et al., JMLR](https://www.jmlr.org/papers/volume18/17-468/17-468.pdf))—수백만 차원 최적화가 그레이디언트 기반일 수밖에 없는 이유다.

## 3. 편미분은 나머지 변수를 상수로 얼린 단면의 기울기다

편미분(partial derivative)은 다른 변수를 모두 그 값에 고정한 채 한 변수에 대해서만 보통의 미분을 하는 것이다: ∂f/∂x(a,b)=lim_{h→0} [f(a+h,b)−f(a,b)]/h ([MathWorld: Partial Derivative](https://mathworld.wolfram.com/PartialDerivative.html); [OpenStax §4.3](https://openstax.org/books/calculus-volume-3/pages/4-3-partial-derivatives)). OpenStax의 계산 규칙은 "미분하는 변수를 제외한 모든 독립변수를 상수로 취급하라"이고, 한국어 위키백과도 편미분을 "다변수 함수의 특정 변수를 제외한 나머지 변수를 상수로 간주하여 미분하는 것"이라 정의한다 ([한국어 위키백과: 편미분](https://ko.wikipedia.org/wiki/편미분)). 기하학적으로 ∂f/∂x는 곡면 z=f(x,y)를 평면 y=b로 자른 곡선의 접선 기울기다 ([OpenStax §4.3](https://openstax.org/books/calculus-volume-3/pages/4-3-partial-derivatives)). 학습자의 예제 f(x,y)=4x²+y²에서 f_x=8x, f_y=2y이고, 점 (1,1)에서 정의대로 계산하면 [f(1+h,1)−f(1,1)]/h=8+4h → **8**, [f(1,1+h)−f(1,1)]/h=2+h → **2**다. 평면 y=1이 포물면을 자른 포물선 z=4x²+1의 x=1에서 기울기가 8이고, 평면 x=1이 자른 z=4+y²의 y=1에서 기울기가 2라는 뜻이다. 실용적으로 편미분은 "다른 조건이 같다면(ceteris paribus)"의 민감도다. (1,1) 근처에서 x를 δ만큼 움직이면 f는 약 8δ, y를 δ만큼 움직이면 약 2δ 변하니, 이 점에서 f는 x에 4배 더 민감하다. 경제학의 한계소비성향이 소비함수를 소득으로 편미분한 값인 것도 같은 의미다 ([Wikipedia: Partial derivative](https://en.wikipedia.org/wiki/Partial_derivative)). ML 예로, 데이터 한 점 (x,y)=(3,5)에 대한 손실 L(w,b)=(wx+b−y)²의 (w,b)=(2,1)에서 ∂L/∂w=2(wx+b−y)x=12, ∂L/∂b=4이다. 로봇 야코비 행렬의 j번째 열은 다른 관절을 모두 멈춘 채 관절 j만 움직였을 때 손끝 위치의 편미분이다(9절).

표기는 ∂f/∂x, f_x, D₁f 등을 쓰며, ∂는 "partial", "curly d", "야코비의 델타(Jacobi's delta)"라 읽는다 ([Wikipedia: ∂](https://en.wikipedia.org/wiki/%E2%88%82)). 이 기호는 콩도르세(1770)가 처음 썼고, 르장드르(1786)가 ∂u/∂x 꼴을 만들었다가 버렸으며, 야코비가 1841년 함수 행렬식(훗날의 야코비 행렬식)에 관한 논문에서 되살리면서 표준이 되었다 ([Miller: Earliest Uses of Symbols of Calculus](https://mathshistory.st-andrews.ac.uk/Miller/mathsym/calculus/)). 한국어에서는 편미분(연산), 편도함수(그 결과인 함수, 예: f_x(x,y)=8x), 편미분계수(한 점에서의 값, 예: f_x(1,1)=8)를 구별해 두면 혼동이 줄어든다. 한국어 위키백과는 앞의 두 용어를 이렇게 구분하고 ([한국어 위키백과: 편미분](https://ko.wikipedia.org/wiki/편미분)), 세 번째는 1변수의 미분계수에 대응하는 관용 표현이다.

### 편미분이 있다고 미분가능한 것은 아니다

편미분은 2n개의 좌표축 방향만 들여다보므로, 1변수와 달리 **편미분이 존재한다고 미분가능한 것이 아니다**. xy/(x²+y²)(원점에서 0으로 정의)는 원점에서 두 편미분이 모두 0으로 존재하지만 y=x 위에서 값이 1/2이라 불연속이고, 따라서 미분불가능하다 ([OpenStax §4.4](https://openstax.org/books/calculus-volume-3/pages/4-4-tangent-planes-and-linear-approximations)). √|xy|는 연속이고 편미분도 0이지만, 유일한 후보 선형 사상 L=0에 대한 오차비가 대각선 위에서 1/√2≈0.707에 머물러 0으로 가지 않으므로 역시 미분불가능하다. 다변수에서 미분가능성(differentiability)의 정의는 "한 점 근처에서 **하나의 선형 사상이 모든 방향을 동시에** 근사한다"는 것이다: f(a+h)=f(a)+L(h)+o(‖h‖), 즉 오차를 ‖h‖로 나눈 값이 0으로 간다 ([OpenStax §4.4](https://openstax.org/books/calculus-volume-3/pages/4-4-tangent-planes-and-linear-approximations), 식 4.26). 그런 L이 있으면 L은 반드시 편미분들의 행 (f_x, f_y)이고 그 그래프가 접평면(tangent plane)이며, L을 dx, dy로 쓴 것이 전미분(total differential) df=f_x dx+f_y dy다 ([OpenStax §4.4](https://openstax.org/books/calculus-volume-3/pages/4-4-tangent-planes-and-linear-approximations)). 충분조건은 **편미분들이 연속(C¹)이면 미분가능**이라는 정리이고(OpenStax 정리 4.7), 이것은 필요조건은 아니다. 예제에서 (1,1)의 접평면은 z=5+8(x−1)+2(y−1)=**8x+2y−5**, 전미분은 df=8dx+2dy다. (1.1, 0.9)에서 실제 값은 5.65, 접평면 값은 5.60이고, 오차는 정확히 4(0.1)²+(0.1)²=0.05다. 오차가 일반적으로 4dx²+dy²라서 ‖h‖보다 빠르게(제곱으로) 줄어든다는 것이 바로 미분가능성의 정의다. 정리하면 C¹ ⇒ 미분가능 ⇒ (연속이고 편미분 존재)이며, 어느 화살표도 거꾸로는 성립하지 않는다.

편미분을 두 번 하면 2계 편미분이 생긴다. 혼합 편미분(mixed partial derivative) f_xy와 f_yx는 근방에서 연속이면 같다(슈바르츠/클레로 정리, [OpenStax §4.3](https://openstax.org/books/calculus-volume-3/pages/4-3-partial-derivatives); [Wikipedia: Symmetry of second derivatives](https://en.wikipedia.org/wiki/Symmetry_of_second_derivatives)). 연속성이 빠지면 깨진다. 페아노의 예 xy(x²−y²)/(x²+y²)는 원점에서 "x로 먼저, 다음 y로" 미분하면 −1, "y로 먼저, 다음 x로" 미분하면 +1이다 ([MathWorld](https://mathworld.wolfram.com/PartialDerivative.html); [Rutgers 예제](https://sites.math.rutgers.edu/~mpc163/Courses/SP15/ClairautExample.pdf)). 2계 편미분을 모은 n×n 행렬이 헤세 행렬(Hessian) H이고, 혼합 편미분이 같으면 대칭이며, "그레이디언트의 야코비 행렬"이기도 하다 ([Wikipedia: Hessian matrix](https://en.wikipedia.org/wiki/Hessian_matrix)). 예제 4x²+y²의 헤세 행렬은 어디서나 diag(8,2)인데, 이 두 고윳값 8과 2가 7절에서 원점을 최소점으로 판정하고 8절에서 경사 하강법의 학습률 상한을 정한다.

## 4. 나블라(∇)는 편미분을 담은 연산자이지 진짜 벡터가 아니다

나블라(nabla) 또는 델 연산자(del operator) ∇는 편미분 연산자를 성분으로 하는 벡터 미분 연산자 ∇=(∂/∂x₁, …, ∂/∂xₙ)이며, 1차원에서는 보통의 d/dx가 된다 ([Wikipedia: Del](https://en.wikipedia.org/wiki/Del)). 그 자체로는 아무 값도 없고 함수에 작용할 때 비로소 의미가 생긴다. 스칼라 함수에 "곱하면" 그레이디언트 ∇f(스칼라장→벡터장), 벡터장과 "내적하면" 발산(divergence) ∇·F(벡터장→스칼라장, 한 점에서 퍼져 나가려는 경향), "외적하면" 회전(curl) ∇×F(작은 바람개비가 받는 회전력에 비례), 자기 자신과 내적하면 라플라시안(Laplacian) ∇²f=∇·∇f(=Δf)가 된다 ([Wikipedia: Del](https://en.wikipedia.org/wiki/Del)). F=(x,y)는 바깥으로 퍼지는 장이라 ∇·F=2이고, F=(−y,x)는 도는 장이라 ∇·F=0, ∇×(−y,x,0)=(0,0,2)이며, 예제의 ∇²(4x²+y²)=8+2=10은 헤세 행렬의 대각합(trace)과 같다. 다만 ∇²는 문맥에 따라 라플라시안이 아니라 헤세 행렬을 뜻하기도 하니 주의해야 한다 ([Wikipedia: Del](https://en.wikipedia.org/wiki/Del)).

"∇를 벡터처럼" 다루는 것은 훌륭한 암기법이지만 증명은 아니다. 위키백과는 "델은 단순한 벡터가 아니라 벡터 연산자이며, 함수에 작용하기 전에는 크기도 방향도 없다"고 강조하고, 벡터 항등식에서 벡터를 ∇로 바꾸는 일은 "델이 일반적으로 교환되지 않기 때문에" 믿을 수 없다고 경고한다 ([Wikipedia: Del](https://en.wikipedia.org/wiki/Del)). 가장 간단한 예가 ∇·F와 F·∇의 차이다. F=(x,y)일 때 ∇·F=2는 스칼라장이지만, F·∇=x∂/∂x+y∂/∂y는 F 방향의 방향 미분 연산자이고, 예제에 작용시키면 (F·∇)(4x²+y²)=8x²+2y²가 된다. ∇×(φF) 같은 식은 곱의 미분법과 함께 유도해야 하며, ∇의 잘못된 사용을 조사한 논문(C.-T. Tai, 1994)이 따로 있을 정도다 ([Wikipedia: Nabla symbol](https://en.wikipedia.org/wiki/Nabla_symbol)).

ML에서 자주 보는 ∇\_θ L은 "파라미터 블록 θ에 대해서만 편미분을 모은 것"이고, 나머지(데이터 등)는 상수로 둔다는 뜻이다 ([Wikipedia: Matrix calculus](https://en.wikipedia.org/wiki/Matrix_calculus)). 같은 손실에서 ∇ₓL은 입력에 대한 민감도라서 돌출맵(saliency map)이나 적대적 예제(adversarial example)에 쓰인다. 위의 L(w,b)=(wx+b−y)²에서 ∇\_θ L=(12,4)이지만 ∂L/∂x=8이다. 행렬 미적분에서는 그레이디언트를 행벡터로 쓸지 열벡터로 쓸지(분자 레이아웃 vs 분모 레이아웃)가 저자마다 달라서, 위키백과는 "서로 다른 저자의 결과를 합칠 때 심각한 실수가 생길 수 있다"고 경고한다 ([Wikipedia: Matrix calculus](https://en.wikipedia.org/wiki/Matrix_calculus)). 실제로 위키백과의 Gradient 항목은 그레이디언트를 열벡터, 도함수를 행벡터로 쓰고 ([Wikipedia: Gradient](https://en.wikipedia.org/wiki/Gradient)), 딥러닝용 해설인 Parr & Howard는 그레이디언트를 행벡터(분자 레이아웃)로 쓴다 ([Parr & Howard](https://explained.ai/matrix-calculus/)). 이 보고서는 ∇f를 x와 같은 모양의 열벡터로, 도함수 Df를 행벡터 ∇fᵀ로 두어 df=∇f·dx가 되고 y=Ax의 야코비 행렬이 A(m×n)가 되게 한다. PyTorch·JAX가 파라미터와 같은 모양의 그레이디언트를 돌려주는 관례와도 잘 맞는다.

이름에도 이야기가 있다. 연산자 자체는 해밀턴(W. R. Hamilton)이 도입했고(처음 등장한 해는 출처에 따라 1831, 1846, 1853년으로 다르며, 뒤의 두 해는 그의 쿼터니언 저작이다), 타이트(P. G. Tait)가 ∇ 기호를 정착시켰다 ([Wikipedia: Nabla symbol](https://en.wikipedia.org/wiki/Nabla_symbol); [Neumaier의 정리](https://arnold-neumaier.at/contrib/nabla.txt)). "나블라"라는 이름은 1870년 11월 10일 로버트슨 스미스(W. Robertson Smith)가 타이트에게 보낸 편지에서, 거꾸로 선 Δ 모양의 고대 하프(그리스어 νάβλα)를 따라 제안한 것이다 ([Wikipedia: Nabla symbol](https://en.wikipedia.org/wiki/Nabla_symbol)). 맥스웰은 "이걸 뭐라고 부르나? Atled?"(delta를 거꾸로 쓴 말장난)라고 놀렸고, 헤비사이드는 그 이름이 "터무니없이 비효율적"이라 했다 ([Miller: Earliest Uses (N)](https://mathshistory.st-andrews.ac.uk/Miller/mathword/n/)). 결국 깁스의 강의를 바탕으로 한 윌슨(E. B. Wilson)의 『Vector Analysis』(1901)가 짧고 발음하기 쉬운 "del"을 퍼뜨렸다—"∇V는 그냥 'del V'라고 읽는다" ([Wikipedia: Nabla symbol](https://en.wikipedia.org/wiki/Nabla_symbol); [Miller (D)](https://mathshistory.st-andrews.ac.uk/Miller/mathword/d/)). 한국어 위키백과도 이 기호를 "나블라(nabla) 혹은 델(del) 연산자"라 부른다 ([한국어 위키백과: 기울기 (벡터)](https://ko.wikipedia.org/wiki/기울기_%28벡터%29)).

## 5. 그레이디언트는 모든 방향의 변화율을 내적 하나로 압축한 벡터다

### 정의는 두 가지 순서로 배운다

그레이디언트를 배우는 순서는 두 가지다. 학습자가 참고한 오리건 주립대(OSU) 학습 가이드는 먼저 ∇f를 편미분의 벡터 ⟨f_x, f_y, f_z⟩로 **정의**하고—바로 그 예제 f=4x²+y²에서 ∇f=⟨8x, 2y⟩—그다음 이것이 등위선에 수직이고 가장 빠른 증가 방향을 가리킨다는 사실을 **정리**로 소개한다 ([OSU](https://sites.science.oregonstate.edu/math/home/programs/undergrad/CalculusQuestStudyGuides/vcalc/grad/grad.html)). 위키백과는 거꾸로, 그레이디언트를 "임의의 벡터 v와 내적하면 v 방향의 방향 미분이 나오는 유일한 벡터"로 정의하고, 직교좌표에서 그것이 편미분들의 벡터가 된다는 것을 결과로 얻는다 ([Wikipedia: Gradient](https://en.wikipedia.org/wiki/Gradient)). 칸 아카데미의 다변수 미적분 강의도 "가장 근본적인 사실은 그레이디언트가 방향 미분을 계산하는 도구라는 것"이며 최대 증가 방향은 그 결과라고 말한다 ([Khan Academy 강의 녹취](https://rosetta.to/u/khanacademy/why-the-gradient-is-the-direction-of-steepest-ascent)). 두 순서는 같은 내용이지만, 무엇이 정의이고 무엇이 증명할 정리인지 알고 있어야 출처를 섞어 읽을 때 순환논증에 빠지지 않는다.

한국어 용어도 정리해 두자. "기울기"는 직선이 기울어진 정도를 나타내는 **수**(slope)이기도 하고 ([한국어 위키백과: 기울기](https://ko.wikipedia.org/wiki/기울기)), 스칼라장의 최대 증가율을 나타내는 **벡터**(gradient)이기도 하다 ([한국어 위키백과: 기울기 (벡터)](https://ko.wikipedia.org/wiki/기울기_%28벡터%29)). 영어도 처음에는 같았다. 램(Horace Lamb)은 1897년 "gradient"를 곡선의 기울기라는 뜻으로 도입했고, 벡터 의미는 1900년 H. 베버(Weber)의 책에 쓰이는 등 20세기 초에야 자리 잡았다 ([Miller: Earliest Uses (G)](https://mathshistory.st-andrews.ac.uk/Miller/mathword/g/)). 같은 gradient가 한국어 문서에서 그레이디언트(위키백과 첫 문장, 외래어 표기법에 맞는 표기), 그래디언트(TensorFlow 한국어 가이드), 변화도(PyTorch 한국어 튜토리얼), 경사(경사 하강법)로 다양하게 옮겨지므로 ([TensorFlow 한국어 가이드](https://www.tensorflow.org/guide/autodiff?hl=ko); [PyTorch 한국어 튜토리얼](https://tutorials.pytorch.kr/beginner/blitz/autograd_tutorial.html)), 모두 같은 개념임을 기억하면 된다. 이 보고서는 학습자의 질문을 따라 "그레이디언트"로 통일한다.

### 방향 미분이 '가장 가파른 방향'을 증명한다

점 a에서 단위벡터 u 방향의 방향 미분은 그 방향으로 거리 h만큼 갔을 때의 변화율, D_u f(a)=lim_{h→0} [f(a+hu)−f(a)]/h이다 ([OpenStax §4.6](https://openstax.org/books/calculus-volume-3/pages/4-6-directional-derivatives-and-the-gradient); [Wikipedia: Directional derivative](https://en.wikipedia.org/wiki/Directional_derivative)). 편미분은 u가 좌표축 방향(e₁, e₂)인 특수한 경우다. 예제에서는 이 극한을 정의 그대로 계산할 수 있다. [f(1+hu₁, 1+hu₂)−5]/h=(8u₁+2u₂)+h(4u₁²+u₂²)이므로 h→0이면 **D_u f(1,1)=8u₁+2u₂=(8,2)·u=∇f(1,1)·u**다. 그레이디언트와의 내적 하나가 모든 방향의 변화율을 담고 있는 것이다. 일반적으로 f가 a에서 미분가능하면 D_u f(a)=∇f(a)·u이다(OpenStax 정리 4.12). 증명은 한 줄이다. 미분가능성의 정의에 h=tu를 넣으면 f(a+tu)−f(a)=t∇f(a)·u+o(t)이고, t로 나누어 t→0으로 보내면 된다(연쇄 법칙을 쓰는 증명은 6절).

이제 내적을 각도로 쓰면 증명이 끝난다. u가 단위벡터이므로 D_u f=∇f·u=‖∇f‖‖u‖cos θ=**‖∇f‖cos θ**이고, θ는 ∇f와 u 사이의 각이다. cos θ는 −1과 1 사이에 있으므로 변화율은 θ=0(u가 ∇f 방향)일 때 최대 ‖∇f‖, θ=π(반대 방향)일 때 최소 −‖∇f‖, θ=±90°일 때 0이다 ([OpenStax §4.6](https://openstax.org/books/calculus-volume-3/pages/4-6-directional-derivatives-and-the-gradient), 정리 4.13; [OSU](https://sites.science.oregonstate.edu/math/home/programs/undergrad/CalculusQuestStudyGuides/vcalc/grad/grad.html)). 각도를 쓰지 않는 버전은 코시–슈바르츠 부등식(Cauchy–Schwarz inequality)이다: |∇f·u| ≤ ‖∇f‖‖u‖=‖∇f‖이고 등호는 u가 ∇f와 평행할 때만 성립하므로, **최대 증가 방향은 u=∇f/‖∇f‖ 하나뿐**이고 그때의 값이 ‖∇f‖다 ([Wikipedia: Gradient](https://en.wikipedia.org/wiki/Gradient)). 이 버전은 n차원에서도 그대로 통하고, 내적이 바뀌면 답이 어떻게 바뀌는지까지 보여 준다(아래 "정리가 말하지 않는 세 가지"의 셋째). 칸 아카데미의 그림으로는 내적이 "u를 ∇f 위에 정사영한 길이 × ‖∇f‖"라서, 정사영이 가장 긴 것은 u가 ∇f와 나란할 때다 ([Khan Academy 강의 녹취](https://rosetta.to/u/khanacademy/why-the-gradient-is-the-direction-of-steepest-ascent)). 위키백과의 언덕 예가 이것을 일상어로 바꾼다. 가장 가파른 경사가 40%인 언덕에서 그 방향과 60° 어긋난 길의 경사는 40%×cos 60°=20%다 ([Wikipedia: Gradient](https://en.wikipedia.org/wiki/Gradient)). 다음 표는 (1,1)에서 여러 방향의 변화율이다(∇f(1,1)=(8,2), ‖∇f‖=√68=2√17≈8.246, 그레이디언트의 각도 약 14.04°).

| 방향 | 단위벡터 u | D_u f(1,1)=∇f·u | 수치 |
|---|---|---|---|
| +x축 | (1,0) | 8 | 8 |
| +y축 | (0,1) | 2 | 2 |
| 대각선 | (1,1)/√2 | 10/√2=5√2 | 7.071 |
| 그레이디언트 방향 | (4,1)/√17 | 2√17 (최대) | 8.246 |
| 그레이디언트 반대 방향 | −(4,1)/√17 | −2√17 (최소) | −8.246 |
| 등위선의 접선 방향 | ±(1,−4)/√17 | 0 | 0 |
| 최소점 (0,0)을 향하는 방향 | (−1,−1)/√2 | −5√2 | −7.071 |

표에서 세 가지를 읽을 수 있다. 첫째, 최댓값 8.246은 (4,1)/√17 방향에서만 나오고 그 반대 방향이 최솟값 −8.246이다. 즉 **가장 빠른 감소 방향은 −∇f**다. 둘째, 최소점을 향하는 방향 (−1,−1)/√2도 내려가긴 하지만(−7.071) 가장 가파르게 내려가는 방향은 아니다. 셋째, 단위벡터 조건이 핵심이다. v=(1,1)을 그대로 넣으면 ∇f·v=10이지만 그 방향의 실제 경사는 5√2≈7.071이고, v를 두 배로 늘리면 값도 두 배가 된다. 칸 아카데미가 "항상 크기로 나누라"고 강조하는 이유이며 ([Khan Academy 녹취: Directional derivatives and slope](https://rosetta.to/u/khanacademy/directional-derivatives-and-slope)), 단위 길이 제약이 없다면 v를 키울수록 값이 한없이 커지므로 "가장 가파른 방향"이라는 질문 자체가 성립하지 않는다. 단위벡터가 아닌 v에 대한 ∇f·v는 "속도 v로 움직일 때 시간당 변화율"이라는 다른 뜻을 가진다(6절의 연쇄 법칙). 덧붙여 OSU 가이드의 풀이 예제에는 ⟨1,2⟩ 방향을 묻고서 ⟨2,1⟩/√5로 계산하는 오타가 있다. 실제로 계산한 방향의 답은 18/√5≈8.050, 물은 방향의 답은 12/√5≈5.367이다 ([OSU](https://sites.science.oregonstate.edu/math/home/programs/undergrad/CalculusQuestStudyGuides/vcalc/grad/grad.html)).

### 그레이디언트는 등위선에 수직이다

등위선(level curve) f=c 위를 지나는 아무 곡선 r(t)를 잡으면 f(r(t))=c로 일정하므로, 연쇄 법칙으로 미분하면 0=∇f(r(t))·r′(t)이다. 곧 **그레이디언트는 등위선의 모든 접선벡터와 수직**이다(OpenStax 정리 4.14, [OpenStax §4.6](https://openstax.org/books/calculus-volume-3/pages/4-6-directional-derivatives-and-the-gradient)). 등산 지도로 말하면, 등고선을 따라 걸으면 고도가 변하지 않으니 그 방향의 방향 미분은 0이고, ‖∇f‖cos θ=0이 되는 것은 θ=±90°뿐이므로 오르막은 전부 등고선에 수직인 쪽에 있다. 예제에서 (1,1)을 지나는 등위선은 타원 4x²+y²=5이고, r(t)=((√5/2)cos t, √5 sin t)로 매개화하면 (1,1)에서 r′=(−1/2, 2)라서 ∇f·r′=−4+4=0이며, 접선은 8(x−1)+2(y−1)=0, 즉 **4x+y=5**다. OSU의 그림이 ∇f를 그려 넣은 세 점 (√1.25,0), (1,1), (0,√5)는 모두 이 타원 위에 있다 ([OSU](https://sites.science.oregonstate.edu/math/home/programs/undergrad/CalculusQuestStudyGuides/vcalc/grad/grad.html)). 그곳의 그레이디언트 (8.944,0), (8,2), (0,4.472)의 크기가 서로 다른 것은 같은 등위선 위에서도 이웃 등위선이 촘촘한 곳일수록 경사가 급하기 때문이다. 등위선 간격은 대략 Δc/‖∇f‖이고, OpenStax도 "등고선이 가장 촘촘한 곳이 가장 가파르다"고 쓴다 ([OpenStax §4.6](https://openstax.org/books/calculus-volume-3/pages/4-6-directional-derivatives-and-the-gradient)). 자주 생기는 혼동 하나를 짚어 두자. (8,2)∈ℝ²는 **정의역(xy 평면)의 등위선**에 수직인 벡터이고, (8,2,−1)∈ℝ³는 **그래프 곡면** z=4x²+y²(즉 F=4x²+y²−z=0)에 수직인 벡터로서 접평면 z=8x+2y−5를 만든다. 그레이디언트는 곡면 위가 아니라 입력 공간에 산다.

### 정리가 말하지 않는 세 가지

첫째, 이 정리는 **미분가능성**을 가정한다. f(x,y)=x²y/(x²+y²)(원점에서 0)는 연속이고 원점에서 모든 방향 미분이 존재하지만(D_u f(0)=u₁²u₂), 편미분이 모두 0이라 "그레이디언트" (0,0)이 예측하는 값과 어긋난다. u=(1,1)/√2에서 실제 값은 √2/4≈0.354인데 공식은 0을 준다. 방향 미분이 모든 방향에서 존재해도 미분가능하지 않을 수 있고, 그때 좌표 공식은 가장 가파른 방향을 가리키지 않는다 ([Wikipedia: Gradient](https://en.wikipedia.org/wiki/Gradient); [calculus.subwiki](https://calculus.subwiki.org/wiki/Existence_of_directional_derivatives_in_all_directions_not_implies_differentiable)). 둘째, 이것은 **무한소(1차) 명제**다. −∇f(1,1)은 최소점 (0,0)을 향하는 방향과 약 30.96° 어긋나 있고, 유한한 보폭으로 가장 많이 내려가는 방향은 보폭이 커질수록 −∇f에서 점점 멀어진다. 셋째, "가장 가파른"은 거리를 **유클리드 노름**으로 잰다는 전제 위에 있다. 좌표와 무관한 본체는 미분 df(코벡터, covector, 즉 선형 범함수)이고, 그레이디언트는 내적을 통해 df를 대표하는 벡터이므로 내적이 바뀌면 그레이디언트도 바뀐다 ([Wikipedia: Gradient](https://en.wikipedia.org/wiki/Gradient)). 같은 유클리드 계량(metric)이라도 극좌표에서는 ∇f=(∂f/∂r)e_r+(1/r)(∂f/∂θ)e_θ로 1/r이 붙는다 ([Wikipedia: Del in cylindrical and spherical coordinates](https://en.wikipedia.org/wiki/Del_in_cylindrical_and_spherical_coordinates)). (1,1)에서 f_r=5√2, f_θ=−6이므로 5√2e_r−3√2e_θ=(8,2)로 맞지만, 순진하게 (f_r, f_θ)를 그대로 성분으로 쓰면 길이가 √86≈9.27로 틀린다. 내적을 uᵀPv로 바꾸면 가장 가파른 하강 방향은 −P⁻¹∇f가 되고 ([Boyd & Vandenberghe 강의 슬라이드](https://ocw.mit.edu/courses/6-079-introduction-to-convex-optimization-fall-2009/b9e5d6e835bcd8071edc67771e5362e7_MIT6_079F09_lec16.pdf)), P를 헤세 행렬 diag(8,2)로 잡으면 −H⁻¹∇f(1,1)=−(1,1)로 최소점을 정확히 겨눈다. 이것이 뉴턴 방향이다. 확률 모델의 파라미터 공간처럼 고유한 리만 구조가 있는 곳에서는 "보통의 그레이디언트가 가장 가파른 방향을 나타내지 않고 자연 그레이디언트(natural gradient)가 그렇다"는 것이 아마리(Amari)의 주장이다 ([Amari 1998](https://mlanthology.org/neco/1998/amari1998neco-natural)). 마지막으로 ∇f=0인 임계점에서는 모든 방향 미분이 0이라 가장 가파른 방향이 없고, 극소·극대·안장점 판정은 헤세 행렬이 맡는다(7절).

## 6. 연쇄 법칙은 변화율의 곱이고, dy/dx 약분은 정리가 허락한 곳에서만 통한다

### 변화율은 곱해지고, 경로가 여럿이면 더해진다

연쇄 법칙은 합성함수(composite function)의 도함수가 각 단계 도함수의 곱이라는 법칙이다: (f∘g)′(x)=f′(g(x))·g′(x), 라이프니츠 표기(Leibniz notation)로는 dy/dx=(dy/du)(du/dx)이며, 위키백과는 이를 "두 변화율의 곱"이라 부른다 ([Wikipedia: Chain rule](https://en.wikipedia.org/wiki/Chain_rule)). 3Blue1Brown은 sin(x²)를 세 개의 수직선 x→x²→sin(x²)로 그린다. 바깥에서 d(sin h)=cos(h)·dh, 안쪽에서 dh=2x·dx이므로 미분은 cos(x²)·2x이고, x=1.5에서 cos(2.25)·3≈−1.8845다. 3B1B는 "dh의 약분은 단순한 표기 트릭 이상"이며 미적분을 떠받치는 "작은 넛지(nudge)들의 진짜 반영"이라고 말한다 ([3Blue1Brown: chain rule](https://www.3blue1brown.com/lessons/chain-rule-and-product-rule)). 변수가 여럿이면 곱셈에 덧셈이 붙는다. z가 x, y를 거쳐 t에 의존하면 dz/dt=(∂z/∂x)(dx/dt)+(∂z/∂y)(dy/dt)로, **경로마다 곱하고 모든 경로를 더한다** ([Khan Academy: Multivariable chain rule](https://rosetta.to/u/khanacademy/multivariable-chain-rule)). 칸 아카데미의 예 z=x²y, x=cos t, y=sin t에서 t=π/4의 참값은 −√2/4≈−0.354인데, x 경로 하나만 "약분"하면 −√2/2≈−0.707로 틀린다. 예제 함수로 보면, 점 (1,1)에서 직선 (1+t, 1+t)를 따라 움직일 때 df/dt=8·1+2·1=10=∇f·(1,1)이다. 앞 절의 방향 미분 공식 자체가 연쇄 법칙의 특수한 경우인 것이다. 가장 일반적인 형태는 **야코비 행렬의 곱** J_{f∘g}(x)=J_f(g(x))·J_g(x)이고 ([Wikipedia: Chain rule](https://en.wikipedia.org/wiki/Chain_rule)), 『Deep Learning』은 같은 법칙을 스칼라형, 합(Σ)형, 행렬형 ∇ₓz=(∂y/∂x)ᵀ∇\_y z의 세 가지로 쓴다 ([Goodfellow et al. 6장](https://www.deeplearningbook.org/contents/mlp.html)). 행렬 곱의 안쪽 첨자에 대한 합이 곧 "중간 변수에 대한 합"이고, (m×k)(k×n)이라는 모양 맞추기는 분수 그림에는 없는 검산 장치가 된다. 행렬 곱은 교환되지 않으므로 순서도 중요하다.

### 분수처럼 약분해도 되는 수학적 전제

그렇다면 dy/dx는 분수인가? 표준적인 ε–δ 미적분에서는 **아니다**. dy/dx는 진짜 분수 Δy/Δx의 극한이다. Math StackExchange의 유명한 답변은 이를 "dy/dx는 진짜 분수가 아니다(TV에서 분수 역할을 연기할 뿐이다)"라고 요약하고, 아르키메데스 성질 때문에 보통의 실수 체계에는 무한소가 존재할 수 없다고 설명한다 ([Math StackExchange Q21199](https://math.stackexchange.com/questions/21199/is-frac-textrmdy-textrmdx-not-a-ratio)). 위키백과도 현대적 해석에서 dy/dx를 "두 양의 나눗셈으로 읽어서는 안 된다"고 쓴다 ([Wikipedia: Leibniz's notation](https://en.wikipedia.org/wiki/Leibniz%27s_notation)). 그런데도 약분이 "통하는" 정확한 전제는 다음과 같다. dy/dx를 lim Δy/Δx로 정의하면, 극한은 곱을 보존하고(곱의 극한은 극한의 곱) 0이 아닌 극한의 역수를 보존하므로, **유한한 차분에서 성립하는 진짜 분수 항등식** Δy/Δx=(Δy/Δu)(Δu/Δx)나 Δx/Δy=1/(Δy/Δx)가 극한으로 넘어간다. 단, 미분가능성과 함께 역함수 규칙에서는 dy/dx≠0, 연쇄 법칙에서는 Δu≠0(또는 그것을 우회하는 장치)이라는 가정을 확인했을 때만 그렇다. 다시 말해 **표기가 정리를 만든 것이 아니라, 참인 정리가 대수처럼 보이도록 표기가 설계된 것**이다. 연쇄 법칙, 역함수의 미분 dx/dy=1/(dy/dx), 치환적분의 du=g′(x)dx가 모두 그런 정리다. 가정은 장식이 아니다. y=x³+x는 x=2에서 dy/dx=13이고 역함수의 미분은 정확히 1/13이지만, y=x³는 x=0에서 dy/dx=0이라서 역함수 y^{1/3}의 차분몫이 h^{−2/3}로 발산해 도함수가 없다.

교과서에 흔한 "Δu로 나누고 곱한다"는 증명에는 실제 구멍이 있다. Δu=g(x+Δx)−g(x)가 Δx를 0에 아무리 가깝게 해도 정확히 0이 될 수 있기 때문이다. 위키백과의 예 g(x)=x²sin(1/x)는 Δx=1/(nπ)마다 g=0이다 ([Wikipedia: Chain rule](https://en.wikipedia.org/wiki/Chain_rule)). 올바른 증명은 Δu로 나누지 않는다. 하나는 Δu=0인 곳을 f′(g(a))로 메운 보조 함수 Q를 쓰는 것이고, 다른 하나는 카라테오도리(Carathéodory)의 특성화다: f가 a에서 미분가능 ⇔ f(x)−f(a)=φ(x)(x−a)를 만족하고 a에서 연속인 "기울기 함수" φ가 존재(이때 f′(a)=φ(a)). 이를 f와 g에 적용하면 f(g(x))−f(g(a))=φ_f(g(x))·φ_g(x)·(x−a)이므로 연쇄 법칙이 **나눗셈 없이 두 기울기 함수의 곱**으로 증명된다 ([Wikipedia: Chain rule](https://en.wikipedia.org/wiki/Chain_rule)). 예컨대 u³−a³=(u²+ua+a²)(u−a)에서 φ(u)=u²+ua+a²이다. 이 관점에서 "약분"의 정체는 "나누었다가 다시 곱하기"가 아니라 "기울기들을 곱하기"다.

dy/dx가 말 그대로 비율이 되는 엄밀한 체계도 있다. 첫째, 미분(differential)을 선형 사상으로 보는 관점에서는 dy=f′(x)dx이고 dx는 그냥 증분이다 ([Wikipedia: Differential of a function](https://en.wikipedia.org/wiki/Differential_of_a_function)). 1차원에서는 ℝ→ℝ 선형 사상들의 공간이 1차원이라 df와 dx가 비례하므로 df/dx가 **잘 정의된 진짜 비율**이 된다. 그러나 n차원에서 df=Σ(∂f/∂xᵢ)dxᵢ는 n차원 공간의 원소라서 코벡터끼리 나눌 수 없고, ∂f/∂x는 기저 전개의 계수일 뿐이라 "다른 어떤 변수를 고정했는가"에 따라 값이 달라진다. 편미분이 분수처럼 행동하지 않는 근본 이유다. 둘째, 로빈슨(Abraham Robinson)의 비표준 해석학(nonstandard analysis, 1961년 논문·1966년 책)은 진짜 무한소를 갖는 초실수(hyperreal)를 도입해 dy/dx를 Δy/Δx의 표준부분(standard part)으로 정의하며, 로빈슨 자신은 "라이프니츠의 아이디어는 완전히 정당화될 수 있다"고 썼다 ([Wikipedia: Nonstandard analysis](https://en.wikipedia.org/wiki/Nonstandard_analysis)). 키슬러(H. J. Keisler)는 이 방식으로 1976년 신입생용 교과서를 썼고 지금도 온라인에 무료로 공개돼 있다 ([Keisler, Elementary Calculus](https://people.math.wisc.edu/~hkeisler/calc.html)). 역사적으로 이것은 긴 논쟁의 결말이다. 라이프니츠는 도함수를 무한소 증분의 몫으로 생각했고(d 표기는 1675년 원고에 처음 나타나 1684년 논문으로 출간되었다, [Wikipedia: Leibniz's notation](https://en.wikipedia.org/wiki/Leibniz%27s_notation)), 연쇄 법칙도 1676년에 처음 썼다(계산에 부호 실수가 있었다, [Wikipedia: Chain rule](https://en.wikipedia.org/wiki/Chain_rule)). 버클리(George Berkeley)는 1734년 『The Analyst』에서 증분으로 나눈 뒤 그것을 0으로 취급하는 절차를 공격하며 무한소를 "사라진 양들의 유령(ghosts of departed quantities)"이라 불렀다 ([Wikipedia: The Analyst](https://en.wikipedia.org/wiki/The_Analyst)). 코시와 바이어슈트라스가 극한으로 미적분을 다시 세운 뒤 라이프니츠 표기는 문자 그대로 읽히지 않게 되었지만, 그 표기가 흉내 내는 정리들이 참이었기에 살아남았다 ([Wikipedia: Leibniz's notation](https://en.wikipedia.org/wiki/Leibniz%27s_notation)).

### 약분이 깨지는 네 곳

어느 체계도 1변수 1계 도함수를 넘어서는 "약분"을 자동으로 허락하지 않는다. 깨지는 곳은 네 군데다. **① 고계 도함수.** y=u², u=x²(즉 y=x⁴)이면 참값 d²y/dx²=12x²인데, 분수처럼 (d²y/du²)(du/dx)²로 쓰면 8x²가 나와 (dy/du)(d²u/dx²)=4x²가 빠진다(파 디 브루노 공식의 2계 경우 (f∘g)″=f″(g)g′²+f′(g)g″). 역함수도 마찬가지라서 y=x³의 x=1.4에서 d²x/dy²의 참값은 −0.0413인데 1/(d²y/dx²)=+0.119는 부호부터 틀린다. 위키백과는 몫으로 읽는 해석을 "고계 형식에 대해서는 해서는 안 된다"고 적으며 ([Wikipedia: Leibniz's notation](https://en.wikipedia.org/wiki/Leibniz%27s_notation)), 근본 원인은 u가 x에 의존하면 d²u≠0이라는 데 있다. **② 편미분의 역수.** 극좌표 x=r cos θ에서 (∂x/∂r)\_θ=cos θ인데 (∂r/∂x)\_y도 x/r=cos θ다—1/cos θ가 아니다(θ=0.7에서 둘 다 0.7648이고, 역수라면 1.3075여야 한다). 앞의 것은 θ를, 뒤의 것은 y를 고정했으므로 서로 다른 "∂x"이고, 올바른 관계는 성분별 역수가 아니라 **행렬의 역** ∂(r,θ)/∂(x,y)=[∂(x,y)/∂(r,θ)]⁻¹이다. **③ 순환 관계.** 세 변수가 F(x,y,z)=0으로 묶여 있으면 (∂x/∂y)\_z(∂y/∂z)\_x(∂z/∂x)\_y=**−1**이다(삼중곱 규칙, triple product rule; 이상기체 PV=nRT로 계산해도 −1, [Wikipedia: Triple product rule](https://en.wikipedia.org/wiki/Triple_product_rule)). 음함수 미분(implicit differentiation) dy/dx=−F_x/F_y의 마이너스 부호도 같은 현상이라, 원 x²+y²=1의 점 (0.6,0.8)에서 참값은 −0.75인데 "∂F를 약분"하면 +0.75가 된다. **④ 여러 경로.** 앞의 z=x²y 예처럼 경로 하나만 약분하면 나머지 경로의 기여가 빠진다. 올라(Chris Olah)의 말대로 "가능한 모든 경로에 대해 각 변의 도함수를 곱해서 더해야" 한다 ([Olah, Calculus on Computational Graphs](https://colah.github.io/posts/2015-08-Backprop/)). 네 실패의 공통 진단은 라이프니츠 기호가 일반 분수에는 필요 없는 세 정보—무엇을 고정했는가, 분모 변수가 독립변수인가, 경로가 몇 개인가—를 숨긴다는 것이다. 실용 규칙은 간단하다: 1변수 1계 도함수의 약분과 0이 아닌 도함수의 역수는 안전하고, 그 밖에는 야코비 행렬의 곱·역행렬·파 디 브루노 공식을 쓰되 고정한 변수를 항상 적는다.

### 역전파는 나누지 않고 곱하고 더한다

역전파(backpropagation)는 이 연쇄 법칙을 스칼라 손실에서부터 거꾸로 적용하는 역방향 자동미분이며, 바이딘(Baydin) 등은 "역전파 알고리즘은 자동미분의 특수한 경우일 뿐"이라고 쓴다 ([Baydin et al., JMLR](https://www.jmlr.org/papers/volume18/17-468/17-468.pdf)). 각 노드는 들어온 그레이디언트에 자기의 국소 야코비 행렬을 곱해 입력 쪽으로 넘기고(벡터-야코비 곱, vector–Jacobian product, VJP: ∇ₓz=(∂y/∂x)ᵀ∇\_y z, [Goodfellow et al. 6장](https://www.deeplearningbook.org/contents/mlp.html)), 한 변수가 여러 곳에 쓰였으면 기여를 더한다. autograd의 `+=` 누적이 바로 경로 합 Σ다. 올라의 예 e=(a+b)(b+1)에서 a=2, b=1이면 e=6이고, b는 두 경로로 e에 영향을 주므로 ∂e/∂b=1·2+1·3=5다 ([Olah](https://colah.github.io/posts/2015-08-Backprop/)). 가장 작은 예로 L=(wx+b−y)²(w=2, b=1, x=3, y=5)를 보면, 순전파로 z=wx+b=7, r=z−y=2, L=4를 구한 뒤 역방향으로 dL/dr=2r=4를 내려보내 dL/dw=4·x=12, dL/db=4, dL/dx=4·w=8을 얻는다. 입력이 n개이고 출력이 하나인 함수의 그레이디언트 전체를 역방향 한 번으로 얻으며, 비용은 순전파의 상수배(c<6, 보통 2–3)다 ([Baydin et al.](https://www.jmlr.org/papers/volume18/17-468/17-468.pdf)). ML에서 흔히 쓰는 "∂L/∂W=∂L/∂y·∂y/∂W"는 라이프니츠의 분수 그림이지만, 실제로 계산되는 것은 ((vᵀJ₃)J₂)J₁ 순서의 행렬 곱이고, "약분"의 정체는 행렬 곱의 결합법칙이다. 역전파는 **한 번도 나누지 않으므로** Δu=0 문제가 애초에 생기지 않는다—카라테오도리·선형 사상의 관점과 정확히 같다. 학습자가 RNN에서 배운 기울기 소실·폭주도 이 곱의 사슬에서 나온다. 시간 역전파(BPTT)에서 초기 은닉 상태에 대한 그레이디언트는 단계별 야코비 행렬 ∂h_t/∂h_{t−1}의 곱이고, 같은 W가 반복되면 Wᵗ=V diag(λ)ᵗ V⁻¹이라서 크기가 1이 아닌 고윳값이 지수적으로 폭주하거나 소실된다 ([Goodfellow et al. 8장](https://www.deeplearningbook.org/contents/optimization.html)). 그레이디언트 클리핑(gradient clipping)은 이 폭주에 대한 표준 처방이다 ([MIT visionbook 10장](https://visionbook.mit.edu/gradient_descent.html)).

## 7. 야코비 행렬 하나가 그레이디언트·행렬식·연쇄 법칙을 꿴다

f: ℝⁿ→ℝᵐ의 야코비 행렬은 J_ij=∂f_i/∂x_j인 m×n 행렬이다. i번째 행은 i번째 출력 성분의 그레이디언트(의 전치)이고, 출력이 하나(m=1)이면 1×n 행벡터 ∇fᵀ가 된다 ([Wikipedia: Jacobian matrix and determinant](https://en.wikipedia.org/wiki/Jacobian_matrix_and_determinant)). 이 행렬은 f(a+h)≈f(a)+J(a)h라는 "가장 좋은 국소 선형 근사"의 행렬이며, 지금까지의 개념은 모두 이 한 행렬의 특수한 경우이거나 성질이다.

| 대상 | 모양 | 무엇을 재는가 | 예 |
|---|---|---|---|
| 1변수 도함수 f′(a) | 1×1 | 기울기 | (x³)′, x=2에서 12 |
| 그레이디언트 ∇f(a) (야코비 행렬로는 ∇fᵀ) | n×1 (1×n) | 가장 가파른 상승 방향과 그 속도 | ∇(4x²+y²)(1,1)=(8,2) |
| 야코비 행렬 J_f(a) | m×n | 국소 선형 사상 | 극좌표 [[cos θ, −r sin θ],[sin θ, r cos θ]] |
| 야코비 행렬식 det J_f(a) | 수 (m=n일 때) | 국소 부피 배율과 방향 | 극좌표에서 r |
| 헤세 행렬 H=J_{∇f} | n×n | 곡률 | 4x²+y²에서 diag(8,2) |
| 합성의 야코비 행렬 J_{f∘g} | (m×k)(k×n) | 연쇄 법칙 | 역전파 = VJP의 사슬 |

야코비 행렬식이 부피 배율인 이유는 1절에서 이미 증명했다. J의 열은 아주 작은 좌표 변(dr 방향, dθ 방향 등)이 옮겨 간 벡터이고, 열벡터들이 만드는 평행육면체의 부피가 |det|이기 때문이다 ([Wikipedia: Integration by substitution](https://en.wikipedia.org/wiki/Integration_by_substitution)). 위키백과의 표현으로 |det J(p)|는 "p 근처에서 f가 부피를 늘리거나 줄이는 배율"이고, 부호는 방향을 보존하는지 여부다 ([Wikipedia: Jacobian matrix and determinant](https://en.wikipedia.org/wiki/Jacobian_matrix_and_determinant)). 극좌표 x=r cos θ, y=r sin θ의 야코비 행렬식은 r cos²θ+r sin²θ=**r**이므로 dx dy=r dr dθ다. 작은 dr×dθ 직사각형이 변의 길이가 dr과 r·dθ인 휘어진 조각으로 옮겨지기 때문이다. 단위원판에서 ∬(x²+y²)dA=∫₀^{2π}∫₀¹ r²·**r** dr dθ=π/2≈1.5708이고, 야코비 인수 r을 빠뜨리면 2π/3≈2.094라는 틀린 답이 나온다. 이것이 1변수 치환적분 du=g′(x)dx의 n차원판이며, n차원 영역에는 적분 방향(위끝·아래끝)이 없으므로 절댓값 |det|가 붙는다.

역함수 정리(inverse function theorem)는 1변수의 dx/dy=1/(dy/dx)의 n차원판이다. det J_f(p)≠0이면 f는 p 근처에서 역함수를 갖고, 역함수의 야코비 행렬은 **야코비 행렬의 역행렬** J_{f⁻¹}(f(p))=J_f(p)⁻¹이다 ([Wikipedia: Jacobian matrix and determinant](https://en.wikipedia.org/wiki/Jacobian_matrix_and_determinant)). 극좌표의 역사상 (x,y)↦(r,θ)의 야코비 행렬식은 1/r이고, 6절의 "편미분은 역수가 아니다"라는 문제의 정답이 바로 이 역행렬이다. r=0에서는 det J=0이라 선분 {r=0, 0≤θ<2π} 전체가 원점 하나로 뭉개지고 θ가 정의되지 않는다. 역함수 정리가 실패하는 곳이 정확히 행렬식이 0인 곳이며, 이것은 9절의 로봇 특이 자세와 같은 현상이다(그리고 2절에서 본 것처럼, det J≠0이어도 보장되는 것은 국소적 역함수뿐이다).

ML에서 가장 직접적인 응용은 확률밀도의 변수변환(change of variables)이다. 정규화 흐름(normalizing flow)은 데이터를 x=T(u)(u는 단순한 기저 분포를 따르고, T는 역함수까지 미분가능한 미분동형사상(diffeomorphism))로 쓰고 log p_x(x)=log p_u(T⁻¹(x))+log|det J_{T⁻¹}(x)|로 밀도를 계산한다 ([Papamakarios et al.](https://arxiv.org/pdf/1912.02762)). 층을 합성하면 행렬식의 곱 법칙 때문에 로그 행렬식이 더해지고, 일반 D×D 행렬식은 O(D³)으로 비싸므로 실제 흐름 모델은 결합층(coupling layer)이나 자기회귀 층처럼 **야코비 행렬이 삼각행렬**이 되게 설계해 대각 성분의 곱(O(D))으로 행렬식을 얻는다 ([Papamakarios et al.](https://arxiv.org/pdf/1912.02762)). 익숙한 다변량 정규분포의 정규화 상수 det(Σ)^{−1/2}도 같은 보정이다. 표준정규분포를 X=μ+AZ(AAᵀ=Σ)로 옮기면 부피가 |det A|=det(Σ)^{1/2}배 늘어나므로 밀도는 그만큼 나눠야 하고, Σ가 특이하면(det Σ=0) 밀도 자체가 존재하지 않는다 ([Wikipedia: Multivariate normal distribution](https://en.wikipedia.org/wiki/Multivariate_normal_distribution)). 예컨대 Σ=[[2,0.6],[0.6,1]]이면 det Σ=1.64이고, det(Σ)^{−1/2} 인자를 빼고 적분하면 전체 확률이 1이 아니라 √1.64≈1.28이 된다.

헤세 행렬의 행렬식은 임계점을 분류한다. 2변수에서 D=f_xx f_yy−f_xy²(두 고윳값의 곱)이라 할 때, D>0이고 f_xx>0이면 극소, D>0이고 f_xx<0이면 극대, D<0이면 안장점, D=0이면 판정 불가다 ([Wikipedia: Second partial derivative test](https://en.wikipedia.org/wiki/Second_partial_derivative_test)). 예제 4x²+y²는 D=8·2=16>0, f_xx=8>0이라 원점이 최소점이고, x²−y²는 D=−4<0이라 안장점이며, xy는 f_xx=f_yy=0인데도 D=−1이라 안장점이다—혼합 항이 중요한 이유다. 단, 3변수 이상에서는 행렬식만으로 부족하다. 고윳값이 (−1,−1,1,1)이면 행렬식은 +1이지만 안장점이므로 고윳값의 부호나 실베스터 판정법을 봐야 한다 ([Wikipedia: Second partial derivative test](https://en.wikipedia.org/wiki/Second_partial_derivative_test)). 이 이름들은 한 가닥으로 이어진다. ∂ 기호를 되살린 야코비의 1841년 논문 제목이 「함수 행렬식에 관하여(De determinantibus functionalibus)」였고, 그 함수 행렬식을 1852년 "Jacobian"이라 부른 사람이 "Hessian"과 "matrix"라는 말도 지은 실베스터다 ([Miller (J)](https://mathshistory.st-andrews.ac.uk/Miller/mathword/j/); [Miller (H)](https://mathshistory.st-andrews.ac.uk/Miller/mathword/h/)). 한국어로는 야코비 행렬·야코비 행렬식이 위키백과와 서울대 교재의 표기이고 ([한국어 위키백과: 야코비 행렬](https://ko.wikipedia.org/wiki/야코비_행렬)), ML 문서에서는 야코비안(PyTorch 한국어), 자코비안(공돌이의 수학정리노트), 야고비안(TensorFlow 한국어)이 섞여 쓰인다.

## 8. 경사 하강법은 −∇L로 걷지만 보폭의 상한은 헤세 행렬이 정한다

학습자가 고른 두 자료는 경사 하강법(gradient descent)이 "무엇"인지 잘 보여 준다. MIT 『Foundations of Computer Vision』 10장(토랄바·이솔라·프리먼)은 경사 하강법을 "눈 덮인 산을 내려가는 스키어"에 비유하고, 함숫값만 쓰는 0차 방법, 그레이디언트를 쓰는 1차 방법, 헤세 행렬을 쓰는 고차 방법을 구분한 뒤 학습률 스케줄, 모멘텀(momentum, v←μv−η∇J(θ)), 그레이디언트 소실·폭주와 클리핑, 확률적 경사 하강법(SGD)과 배치 크기의 절충을 다룬다 ([MIT visionbook 10장](https://visionbook.mit.edu/gradient_descent.html)). 주의할 점은 이 장에서 **J(θ)가 야코비 행렬이 아니라 비용 함수**라는 것이다. 이 보고서는 혼동을 피하려 손실을 L(θ), 야코비 행렬을 J, 헤세 행렬을 H로 쓴다. IBM의 글은 학습률(learning rate, 스텝 크기, "알파"), 손실과 비용의 차이, 배치·SGD·미니배치(mini-batch)의 장단점, 극소점·안장점·소실/폭주 문제를 짧게 정리한다 ([IBM](https://www.ibm.com/think/topics/gradient-descent)). 다만 IBM의 "볼록 함수에 기반한다", "비용이 0에 가까워질 때까지"라는 표현은 단순화다. 수렴의 기준은 비용이 아니라 그레이디언트가 0에 가까워지는 것이고 ([Goodfellow et al. 4장](https://www.deeplearningbook.org/contents/numerical.html)), 최소 비용이 0일 필요도 없으며, 실제 딥러닝은 비볼록 문제다. 두 자료 모두 **왜** 작동하는지(테일러 전개)와 **얼마나 큰 보폭이 안전한지**(곡률과 조건수)는 설명하지 않으므로 그 부분을 채워 보자.

1차 테일러 전개로 L(θ−ηg)≈L(θ)−η‖g‖²이므로, g=∇L≠0이고 η가 충분히 작으면 손실은 반드시 줄어든다. 그리고 5절에 따라 −g는 그중 가장 가파른 방향이다. 2차까지 쓰면 『Deep Learning』의 식 L(θ−ηg)≈L(θ)−η gᵀg+½η² gᵀHg가 나오는데, 마지막 곡률 항 때문에 너무 큰 보폭은 오히려 **오르막**이 될 수 있다. g 방향의 최적 보폭은 gᵀg/gᵀHg이고 최악의 경우 1/λ_max다 ([Goodfellow et al. 4장](https://www.deeplearningbook.org/contents/numerical.html)). 예제의 (1,1)에서 g=(8,2), ‖g‖²=68, gᵀHg=520이므로 최적 보폭은 68/520≈0.131이다.

| η | 실제 f(θ−ηg) | 1차 예측 5−68η | 2차 예측 (+½η²·520) |
|---|---|---|---|
| 0.001 | 4.93226 | 4.93200 | 4.93226 |
| 0.01 | 4.346 | 4.320 | 4.346 |
| 0.1 | 0.8 | −1.8 | 0.8 |
| 0.25 | 4.25 | −12.0 | 4.25 |
| 0.3 | 8.0 | −15.4 | 8.0 |

η=0.1에서 1차 예측은 −1.8이라는 터무니없는 값이지만 2차 예측은 실제값 0.8과 일치한다(이차함수라 2차 전개가 정확하다). "충분히 작은 η"의 기준이 곡률이라는 뜻이다.

이차함수에서는 모든 것을 닫힌 꼴로 볼 수 있다. f=4x²+y²=½θᵀHθ, H=diag(8,2)이므로 경사 하강 θ←θ−η∇f는 두 좌표로 분리되어 **x←(1−8η)x, y←(1−2η)y**가 된다. 따라서 수렴 조건은 |1−8η|<1이고 |1−2η|<1, 즉 **0<η<2/λ_max=0.25**이며, η>1/λ_max=0.125이면 x가 매 단계 부호를 바꾸며 지그재그한다. 조건수 κ=λ_max/λ_min=4, 최적 고정 학습률은 2/(λ_min+λ_max)=0.2, 그때의 수렴률은 (κ−1)/(κ+1)=0.6이다. 디스틸(Distill)의 모멘텀 해설이 이차함수에 대해 제시하는 일반 결과와 같다 ([Goh, "Why Momentum Really Works"](https://distill.pub/2017/momentum/)).

| 단계 k | η=0.1 | η=0.2 (최적) | η=0.25 (=2/λ_max) | η=0.3 |
|---|---|---|---|---|
| 0 | (1, 1), f=5 | (1, 1), f=5 | (1, 1), f=5 | (1, 1), f=5 |
| 1 | (0.2, 0.8), 0.8 | (−0.6, 0.6), 1.8 | (−1, 0.5), 4.25 | (−1.4, 0.4), 8.0 |
| 2 | (0.04, 0.64), 0.416 | (0.36, 0.36), 0.648 | (1, 0.25), 4.063 | (1.96, 0.16), 15.39 |
| 3 | (0.008, 0.512), 0.262 | (−0.216, 0.216), 0.233 | (−1, 0.125), 4.016 | (−2.744, 0.064), 30.12 |
| 5 | (0.0003, 0.328), 0.107 | (−0.078, 0.078), 0.030 | (−1, 0.031), 4.001 | (−5.378, 0.010), 115.7 |
| 50 | f≈2.0×10⁻¹⁰ | f≈3.3×10⁻²² | f=4 (영원히 진동) | f≈1.6×10¹⁵ (발산) |

이 표에는 실무 교훈이 네 개 들어 있다. η=0.1에서는 x가 0.2배씩 빠르게 사라지지만 y는 0.8배씩 느리게 줄어 50단계 후에도 y≈1.4×10⁻⁵가 남는다. 가파른 방향에 맞춰 보폭을 제한하면 완만한 방향의 진행이 기어가는 **조건수 병목**의 축소판이다 ([Goodfellow et al. 4장](https://www.deeplearningbook.org/contents/numerical.html)). η=0.2는 지그재그하는데도 가장 빠르다. 지그재그 자체는 발산이 아니며, 발산은 배율의 절댓값이 1을 넘을 때 일어난다. η=0.25는 첫 단계에서 f가 5에서 4.25로 **줄어드는데도** x가 ±1 사이를 영원히 오가 f가 4에 머문다. 첫 단계의 감소는 학습률이 안정하다는 증거가 아니다. η=0.3은 x의 배율이 −1.4라서 f가 5→8→15.39→30.12로 대략 두 배씩 불어나며 발산한다. 그리고 7절에서 원점을 최소점으로 판정한 바로 그 고윳값 8과 2가 여기서는 학습률의 상한을 정한다. **하나의 헤세 행렬이 임계점의 종류와 안전한 보폭을 함께 결정한다**.

조건수 문제의 처방들은 5절의 "계량 바꾸기"로 읽힌다. 모멘텀은 과거 그레이디언트의 지수 이동평균으로 관성을 주어 이차함수의 수렴률을 (√κ−1)/(√κ+1)로 개선하며 ([Goh, Distill](https://distill.pub/2017/momentum/)), 예제에서는 이 값이 1/3이라 10단계 후 f≈2.5×10⁻⁷이 된다(최적 고정 학습률의 경사 하강은 1.8×10⁻⁴). AdaGrad·RMSProp·Adam은 각 파라미터의 학습률을 그 파라미터 그레이디언트 제곱의 누적합(또는 이동평균)의 제곱근으로 나누므로 ([Goodfellow et al. 8장](https://www.deeplearningbook.org/contents/optimization.html)) 축마다 다른 대각 계량을 쓰는 것과 비슷하고, 뉴턴 방법(Newton's method) θ←θ−H⁻¹∇L은 계량을 헤세 행렬로 잡아 이차함수를 한 번에 푼다(예제에서 (1,1)→(0,0)). 그러나 뉴턴 방법은 k×k 헤세 행렬의 역행렬에 O(k³)이 들어 수백만 파라미터에서는 비현실적이고, 안장점에 끌리는 문제가 있다 ([Goodfellow et al. 8장](https://www.deeplearningbook.org/contents/optimization.html)). SGD의 미니배치 그레이디언트는 표준오차가 σ/√m로 줄기 때문에, 배치를 100개에서 10,000개로 늘리면 연산은 100배인데 오차는 10배만 준다 ([Goodfellow et al. 8장](https://www.deeplearningbook.org/contents/optimization.html)).

고차원 손실 지형에서는 극소점보다 안장점이 문제다. 도팽(Dauphin) 등은 고차원에서 어려움의 근원이 "극소점이 아니라 안장점의 범람"이며, 안장점은 학습을 극적으로 늦추는 높은 오차의 고원(plateau)으로 둘러싸여 극소점에 도달한 듯한 착각을 준다고 주장한다 ([Dauphin et al. 2014](https://arxiv.org/abs/1406.2572)). 작은 실험이 이를 재현한다. x²−y²를 (1, 10⁻⁶)에서 η=0.1로 내려가면 x는 0.8배씩 줄고 y는 1.2배씩 커져서, 30단계쯤 ‖∇f‖가 2.5×10⁻³까지 떨어져 수렴한 듯 보이다가 70단계에서 0.70으로 다시 커지며 안장점을 빠져나간다. 반면 뉴턴 방법은 같은 함수에서 (1,1)로부터 **정확히 안장점 (0,0)으로** 뛰어든다. 음의 곡률 성분을 음의 고윳값으로 나누어 안장점 쪽으로 가기 때문이다 ([Goodfellow et al. 4장](https://www.deeplearningbook.org/contents/numerical.html)). 단, 도팽 등의 "안장점이 지수적으로 많다"는 논증은 무작위 가우스 장 모델과 실험에 근거한 것이지 모든 손실 함수에 대한 정리는 아니다.

## 9. 로봇 팔의 야코비 행렬식이 0이 되면 손끝은 한 방향을 잃는다

DH 파라미터로 만든 순기구학(forward kinematics) x=FK(q)를 관절각 q로 미분한 것이 매니퓰레이터 야코비 행렬이며, 관절 속도를 손끝 속도로 보낸다: ẋ=J(q)q̇. 컬럼비아 대학 강의 노트의 표현으로는 "관절 속도의 변화를 직교좌표 속도에 연결하는 행렬"이고, 순기구학을 연쇄 법칙으로 미분해 얻는다 ([Columbia CS4733](https://www.cs.columbia.edu/~allen/F15/NOTES/jacobians.pdf)). j번째 열은 다른 관절을 멈추고 관절 j만 단위 속도로 돌렸을 때의 손끝 속도, 즉 3절의 편미분이다. 평면 2링크(2R) 팔은 DH 표가 θᵢ=qᵢ, dᵢ=0, aᵢ=lᵢ, αᵢ=0이고, 동차변환 A₁A₂의 위치 열이 (l₁c₁+l₂c₁₂, l₁s₁+l₂s₁₂)다(c₁=cos θ₁, c₁₂=cos(θ₁+θ₂) 등). 이를 미분하면 J=[[−l₁s₁−l₂s₁₂, −l₂s₁₂], [l₁c₁+l₂c₁₂, l₂c₁₂]]이고, 2×2 행렬식 ad−bc를 계산해 sin(a−b) 공식으로 정리하면 **det J=l₁l₂(s₁₂c₁−s₁c₁₂)=l₁l₂ sin θ₂**다 ([Columbia CS4733](https://www.cs.columbia.edu/~allen/F15/NOTES/jacobians.pdf)). θ₁이 사라진다는 점이 흥미롭다. 팔 전체를 받침대 축으로 돌려도 손재주는 변하지 않는 것이다. 행렬식이 0이 되는 θ₂=0(완전히 편 자세)과 θ₂=π(접힌 자세)가 특이 자세이며, 강의 노트는 "야코비 행렬식이 0이면(역행렬을 구할 수 없으면) 특이점이 생긴다"며 그 결과로 이동 능력 상실과 무한한 관절 속도를 든다 ([Columbia CS4733](https://www.cs.columbia.edu/~allen/F15/NOTES/jacobians.pdf)). 편 자세는 작업공간의 바깥 경계(반지름 l₁+l₂), 접힌 자세는 안쪽 경계(반지름 |l₁−l₂|)에 해당한다. 아래 표는 l₁=1, l₂=0.8, θ₁=30°인 팔이다.

| θ₂ | det J (=조작성 w) | J의 특잇값 | 조건수 σ_max/σ_min | 상태 |
|---|---|---|---|---|
| 0° | 0 | 1.970, 0 | ∞ | 특이 (편 자세, 랭크 1) |
| 1° | 0.0140 | 1.970, 0.0071 | 278 | 특이점 근처 |
| 10° | 0.139 | 1.962, 0.071 | 27.7 | |
| 45° | 0.566 | 1.821, 0.311 | 5.86 | |
| 90° | 0.800 (최대) | 1.397, 0.573 | 2.44 | 타원체 부피 최대 |
| 135° | 0.566 | 0.821, 0.689 | 1.19 (거의 최소) | 가장 둥근 타원 |
| 179° | 0.0140 | 0.825, 0.017 | 48.7 | 특이점 근처 |
| 180° | 0 | 0.825, 0 | ∞ | 특이 (접힌 자세, 랭크 1) |

"한 방향을 잃는다"는 말은 문자 그대로다. θ₁=30°, θ₂=0에서 J의 왼쪽 영공간 벡터, 즉 손끝이 낼 수 없는 속도 방향은 (0.866, 0.5)로 정확히 반지름 방향이고, 관절 운동 (0.406, −0.914)는 손끝을 전혀 움직이지 않는다. 팔을 쭉 편 상태에서는 어떤 관절 조합으로도 손끝을 바깥으로 더 뻗을 수 없다는 상식과 같다. 특이 자세 **근처**도 위험하다. 손끝을 반지름 방향으로 0.1 m/s로 움직이라고 명령하면 필요한 관절 속도 ‖q̇‖가 θ₂=90°에서 0.172 rad/s, 10°에서 1.41, 1°에서 14.1, 0.1°에서 141 rad/s로, 대략 1/sin θ₂에 비례해 폭발한다. 특이점은 작업공간의 어떤 방향으로 움직이는 능력을 잃는 자세이고 그 근처에서도 운동 능력이 이미 줄어든다는 설명 그대로다 ([Marić et al.](https://arxiv.org/abs/1803.09493)). 이것이 1절의 "det=0이면 짓눌린 공간을 다시 펼 수 없다"의 물리적 모습이고, 8절의 "조건수가 크면 어떤 방향은 비싸다"의 로봇판이다(표에서 θ₂=1°의 조건수가 278).

특이점에서 얼마나 떨어져 있는지는 조작성(manipulability)으로 잰다. 요시카와(Yoshikawa, 1985)의 지표 w=√det(JJᵀ)는 J의 특잇값들의 곱이며 조작성 타원체(manipulability ellipsoid)의 부피에 비례한다 ([Vahrenkamp & Asfour](https://h2t.iar.kit.edu/pdf/Vahrenkamp2014.pdf)). 관절 속도의 단위구 q̇ᵀq̇=1이 손끝 속도 공간의 타원체 ẋᵀ(JJᵀ)⁻¹ẋ=1로 옮겨지고, 반축의 길이가 특잇값이며, 특이 자세에서 이 타원은 선분으로 납작해진다 ([Lynch & Park, Modern Robotics §5.4](https://modernrobotics.northwestern.edu/nu-gm-book-resource/5-4-manipulability/)). 정사각 J에서는 w=|det J|=l₁l₂|sin θ₂|이고, 6×n처럼 정사각이 아닌 팔(여유자유도 팔 등)에서는 det J가 정의되지 않으므로 w나 랭크로 판정한다 ([Wikipedia: Manipulability ellipsoid](https://en.wikipedia.org/wiki/Manipulability_ellipsoid)). 표가 보여 주듯 "좋은 자세"의 기준은 하나가 아니다. 부피 w는 θ₂=90°에서 최대(0.8)이지만 타원이 가장 둥근(조건수 최소) 자세는 θ₂≈135°(1.19 대 2.44)다. 모던 로보틱스가 조작성을 여러 지표의 묶음으로 소개하는 이유다 ([Lynch & Park §5.4](https://modernrobotics.northwestern.edu/nu-gm-book-resource/5-4-manipulability/)). 힘에 대해서는 정역학 관계 τ=JᵀF가 성립해서, 힘 타원체는 속도 타원체와 축이 같고 길이는 역수다. 빨리 움직일 수 있는 방향일수록 큰 힘을 못 낸다는 뜻이다 ([Lynch & Park §5.4](https://modernrobotics.northwestern.edu/nu-gm-book-resource/5-4-manipulability/)). 예로 q=(0.7, −1.1)에서 손끝에 걸린 아래 방향 10 N을 버티려면 τ=Jᵀ(0,−10)=(−15.02, −7.37) N·m가 필요하고, 특이 자세에서는 Jᵀ가 영공간을 가져 반지름 방향 하중을 관절 토크 없이 버틴다. 6자유도 팔에서는 DH 좌표계로부터 회전 관절 i의 열을 [z_{i−1}×(o_n−o_{i−1}); z_{i−1}]로 쌓아 6×n 기하학적 야코비 행렬(geometric Jacobian)을 만드는 것이 표준적인 방법이다. 평면 2R 팔에 적용하면 위의 2×2 블록이 그대로 나온다. 모던 로보틱스는 DH 대신 지수 좌표(product of exponentials)로 같은 행렬을 만든다.

로봇과 ML은 같은 수학을 공유한다. 로봇 야코비 행렬의 특잇값이 하는 일을 최적화에서는 헤세 행렬의 고윳값이 한다. 큰 조건수는 "어떤 방향이 어렵다"(관절 속도가 비싸다, 경사 하강이 느리다)는 뜻이고, 랭크 손실과 det=0은 "한 방향이 사라졌다"(손끝이 못 가는 방향, 곡률이 없는 평평한 방향)는 뜻이다. 어느 쪽이든 행렬식의 크기 하나가 아니라 특잇값·고윳값 전체의 분포를 봐야 한다는 1절의 수치 교훈이 그대로 적용된다.

## 결론

질문에 나온 낯선 말들—행렬식, 다변수 함수, 편미분, 나블라, 그레이디언트, 연쇄 법칙—은 결국 "다변수에서 미분은 수가 아니라 선형 사상"이라는 한 문장의 다른 면들이다. 편미분은 그 선형 사상의 행렬 성분이고, 나블라는 그 성분을 만들어 내는 연산자이며, 그레이디언트는 출력이 하나일 때 그 사상을 내적으로 대표한 벡터이고, 행렬식은 입력과 출력의 차원이 같을 때 그 사상의 부피 배율이며, 연쇄 법칙은 사상의 합성이 행렬의 곱이라는 사실이다. 이 관점에서 dy/dx를 분수처럼 약분하는 습관은 틀린 것이 아니라 "1×1 행렬은 서로 교환되고, 0이 아니면 역수가 곧 역행렬"이라는 1차원만의 행운을 쓰는 것이다. 그 직관을 다차원으로 정확히 번역하면 "올바른 순서로 행렬을 곱하고, 성분이 아니라 행렬 전체를 뒤집어라"가 된다.

두 가지 함의가 학습의 방향을 바꾼다. 첫째, "가장 가파른 방향"은 함수만의 성질이 아니라 거리를 재는 방식(계량)에 달려 있으므로, 모멘텀·Adam·뉴턴 방법·자연 그레이디언트·전처리는 모두 "어떤 계량으로 내려갈 것인가"에 대한 서로 다른 선택으로 이해하는 것이 정확하다. 둘째, 로봇의 특이 자세, 느린 경사 하강, 수치적으로 위험한 행렬식, 퇴화한 가우스 분포는 모두 "국소 선형 사상의 특잇값·고윳값이 0에 가깝거나 크게 퍼져 있다"는 같은 병이고, 행렬식 하나로는 그 진단에 부족하다. 따라서 다음 학습 단계로는 고윳값 분해와 특잇값 분해(SVD)가 가장 수익률이 높다. 조건수, 조작성 타원체, 헤세 판정, 수치 안정성, 그리고 주성분 분석까지 한 도구로 설명되기 때문이다.

## 핵심 공식 한눈에 보기

| 개념 | 핵심 공식 | 예제 값 |
|---|---|---|
| 2×2 행렬식 | det[[a,b],[c,d]]=ad−bc (열 (a,c), (b,d)가 만드는 부호 있는 넓이) | det[[1,2],[3,4]]=−2 |
| 행렬식의 성질 | det(AB)=det A·det B, det(A⁻¹)=1/det A, det(cA)=cⁿdet A, det Aᵀ=det A | det(2I₃)=8 |
| 가역성 | det A≠0 ⇔ 가역 ⇔ 열 독립 ⇔ Ax=0의 해는 0뿐 | [[1,2],[2,4]]: det 0, (2,−1)↦0 |
| 편미분 | ∂f/∂x(a,b)=lim [f(a+h,b)−f(a,b)]/h | f_x(1,1)=8, f_y(1,1)=2 |
| 그레이디언트 | ∇f=(∂f/∂x₁, …, ∂f/∂xₙ) | ∇f(1,1)=(8,2) |
| 미분가능성·선형 근사 | f(a+h)=f(a)+∇f(a)·h+o(‖h‖) | 접평면 z=8x+2y−5 |
| 전미분 | df=f_x dx+f_y dy | df=8dx+2dy |
| 방향 미분 | D_u f=∇f·u=‖∇f‖cos θ (‖u‖=1) | (1,1)/√2 방향: 5√2≈7.071 |
| 최대·최소 변화율 | ±‖∇f‖, 방향 ±∇f/‖∇f‖ | ±√68≈±8.246 |
| 등위선과의 관계 | ∇f·r′(t)=0 (r(t)는 등위선 위의 곡선) | 접선 4x+y=5 |
| 나블라 | ∇=(∂/∂x₁, …), ∇·F, ∇×F, ∇²f=tr H | ∇²(4x²+y²)=10 |
| 연쇄 법칙 (1변수) | (f∘g)′(x)=f′(g(x))·g′(x) | x=1.5에서 d/dx sin(x²)≈−1.8845 |
| 연쇄 법칙 (다변수) | dz/dt=Σᵢ(∂z/∂xᵢ)(dxᵢ/dt), J_{f∘g}=J_f(g(x))·J_g(x) | z=x²y 예: −√2/4 |
| 역전파 (VJP) | ∇ₓL=J_f(x)ᵀ∇\_y L | (wx+b−y)²: ∂L/∂w=12 |
| 역함수 정리 | det J_f(p)≠0 ⇒ J_{f⁻¹}(f(p))=J_f(p)⁻¹ | 극좌표 역사상의 det=1/r |
| 변수변환 | dx dy=\|det J\| dr dθ=r dr dθ | ∬(x²+y²)dA=π/2 |
| 헤세 판정 (2변수) | D=f_xx f_yy−f_xy² | 4x²+y²: D=16>0, 최소 |
| 경사 하강법 | θ←θ−η∇L, 이차식에서 0<η<2/λ_max | 4x²+y²: η<0.25 |
| 로봇 야코비 행렬 | ẋ=J(q)q̇, 2R 팔 det J=l₁l₂ sin θ₂, w=√det(JJᵀ) | θ₂=90°에서 w=0.8 |
| 정규화 흐름 | log p_x(x)=log p_u(T⁻¹(x))+log\|det J_{T⁻¹}(x)\| | 가우스: det(Σ)^{−1/2} |

## 스스로 점검하기

| 번호 | 질문 | 확인 포인트 (답) |
|---|---|---|
| 1 | det[[2,1],[1,2]]와 det[[1,2],[2,1]]은 각각 얼마이고, 단위 정사각형에 무슨 일이 일어나는가? | 3(넓이 3배, 방향 유지)과 −3(넓이 3배, 방향 뒤집힘). 두 열의 순서만 바뀌어도 부호가 바뀐다. |
| 2 | 10×10 행렬 전체에 0.1을 곱하면 행렬식은 몇 배가 되는가? 그만큼 "특이 행렬에 가까워진" 것인가? | 0.1¹⁰=10⁻¹⁰배. 하지만 조건수는 그대로이므로 특이성과는 무관하다(1절). |
| 3 | f=4x²+y²의 점 (1,2)에서 그레이디언트, 최대 증가율, 변화율이 0인 방향은? | ∇f=(8,4), 최대 증가율 √80=4√5≈8.944, 변화율 0인 방향 ±(1,−2)/√5. |
| 4 | 방향 미분에서 u를 단위벡터로 제한하지 않으면 "가장 가파른 방향" 문제는 어떻게 되는가? | ∇f·v가 v의 길이에 비례하므로 값이 한없이 커져 최댓값이 없다(5절). |
| 5 | 편미분이 모두 존재하는데 미분불가능한 함수의 예와, 미분가능성을 보장하는 충분조건은? | 원점의 xy/(x²+y²)(불연속). 편미분이 연속(C¹)이면 미분가능(3절). |
| 6 | 극좌표에서 (∂x/∂r)\_θ=cos θ인데 (∂r/∂x)\_y도 cos θ다. 왜 역수가 아닌가? | 고정한 변수가 다르다(θ와 y). 올바른 역수 관계는 야코비 행렬의 역행렬이다(6·7절). |
| 7 | y=u², u=x²일 때 d²y/dx²를 (d²y/du²)(du/dx)²로 계산하면 무엇이 빠지는가? | (dy/du)(d²u/dx²)=4x². 참값 12x²=8x²+4x². |
| 8 | f=4x²+y²에 η=0.25로 경사 하강을 하면 첫 단계에서 f가 5→4.25로 준다. 그런데 왜 수렴하지 않는가? | x의 배율 1−8η=−1이라 x가 ±1을 영원히 오간다. 수렴 조건은 η<2/λ_max=0.25(8절). |
| 9 | 평면 2링크 팔에서 θ₂=0일 때 손끝이 낼 수 없는 속도 방향은? det J에 θ₁이 없는 이유는? | 반지름 방향. 팔 전체를 받침대 축으로 돌려도 손재주는 같으므로 det J=l₁l₂ sin θ₂(9절). |
| 10 | SVM의 결정 함수 f(x)=w·x+b에서 ∇ₓf는 무엇이고, 결정 경계와 어떤 관계인가? | ∇ₓf=w. 결정 경계는 등위집합 f=0이므로 w는 경계면의 법선벡터다(5절의 "그레이디언트는 등위선에 수직"). |

## 추천 학습 자료

먼저 질문에 주신 여섯 자료를 읽을 때의 요령이다.

| 자료 | 이 자료의 강점 | 읽을 때 주의할 점 |
|---|---|---|
| [3Blue1Brown: The determinant](https://www.3blue1brown.com/lessons/determinant/) | 넓이 배율·방향·det=0을 그림으로 먼저 이해시킨다 | 퀴즈의 답은 "Reveal" 버튼 뒤에 숨어 있다. 곱의 법칙 퍼즐의 답은 1절 참고 |
| [Wikipedia: Determinant](https://en.wikipedia.org/wiki/Determinant) | 정의·성질·계산법·역사를 망라한다 | "행렬식이 곱셈 역원을 가지면 가역"은 일반 환 기준 표현으로, 실수에서는 det≠0이라는 뜻이다. 부피 배율은 \|det\|이고, 다중선형은 행렬 전체에 대한 선형이 아니다 |
| [OSU: The Gradient and Directional Derivative](https://sites.science.oregonstate.edu/math/home/programs/undergrad/CalculusQuestStudyGuides/vcalc/grad/grad.html) | 4x²+y² 예제로 정의와 기하학을 짧게 보여 준다 | 등위선 수직성은 증명 없이 서술된다. 풀이 예제에 ⟨1,2⟩/⟨2,1⟩ 오타가 있다(5절) |
| [Wikipedia: Gradient](https://en.wikipedia.org/wiki/Gradient) | 방향 미분을 통한 정의, 코벡터와의 관계, 좌표계 의존성 | 그레이디언트를 열벡터로 쓰는 관례를 따른다(4절의 레이아웃 문제) |
| [MIT visionbook 10장](https://visionbook.mit.edu/gradient_descent.html) | 학습률 스케줄, 모멘텀, 클리핑, SGD의 실무 감각 | J(θ)는 야코비 행렬이 아니라 비용 함수다. 알고리즘 상자는 이미지라 검색되지 않는다 |
| [IBM: What is gradient descent?](https://www.ibm.com/think/topics/gradient-descent) | 배치·SGD·미니배치와 흔한 문제를 빠르게 개관한다 | "볼록 함수 기반", "비용이 0에 가까워질 때까지"는 단순화다. 모멘텀·Adam은 다루지 않는다 |

다음은 함께 보면 좋은 자료다.

| 자료 | 언어 | 무엇에 좋은가 |
|---|---|---|
| [Interactive Linear Algebra §4.3 Determinants and Volumes](https://textbooks.math.gatech.edu/ila/determinants-volumes.html) | 영어 (무료) | 행렬식의 절댓값이 넓이와 부피의 배율인 까닭의 증명. 평행사변형에서 시작해 타원 같은 굽은 도형까지 그림으로 보인다 |
| 공돌이의 수학정리노트: [행렬식의 기하학적 의미](https://angeloyeo.github.io/2019/08/06/determinant.html), [행렬과 선형변환](https://angeloyeo.github.io/2019/07/15/Matrix_as_Linear_Transformation.html) | 한국어 | 그림 중심으로 행렬식을 넓이·부피 배율로 이해하기 |
| 공돌이의 수학정리노트: [스칼라장의 기울기](https://angeloyeo.github.io/2019/08/25/gradient.html), [자코비안 행렬의 기하학적 의미](https://angeloyeo.github.io/2020/07/24/Jacobian.html), [헤세 행렬의 기하학적 의미](https://angeloyeo.github.io/2020/06/17/Hessian.html), [경사하강법](https://angeloyeo.github.io/2020/08/16/gradient_descent.html) | 한국어 | 편미분·그레이디언트·야코비 행렬·헤세 행렬·경사 하강법의 직관. 방향 미분과 연쇄 법칙은 별도 글이 없다 |
| [생새우초밥집: 스칼라 필드의 그래디언트](https://freshrimpsushi.github.io/ko/posts/1010) | 한국어 | 정의 중심의 엄밀한 서술, 방향 도함수와 델 연산자 |
| [PyTorch 한국어 튜토리얼: torch.autograd에 대한 간단한 소개](https://tutorials.pytorch.kr/beginner/blitz/autograd_tutorial.html) | 한국어 | 변화도(=그레이디언트), 벡터-야코비안 곱, 연쇄 법칙을 코드로 확인. 본문의 학습률 0.1과 코드의 1e-2가 다른 점은 오기다 |
| [TensorFlow 한국어 가이드: 그래디언트 및 자동 미분 소개](https://www.tensorflow.org/guide/autodiff?hl=ko) | 한국어 | GradientTape로 그레이디언트·야코비 행렬 계산하기 |
| [김홍종, 『미적분학 2』(서울대학교출판문화원)](https://ebook-product.kyobobook.co.kr/dig/epd/ebook/E000007285572) | 한국어 | 10장 다변수함수, §10.3 방향미분과 편미분, §10.5 연쇄법칙, §10.6 기울기 벡터와 등위면, §11.5 헤세 판정법, §12.1 야코비 행렬 |
| [이인석, 『선형대수와 군』(서울대학교출판부)](https://ebook-product.kyobobook.co.kr/dig/epd/ebook/E000003104168) | 한국어 | 6장 행렬식(두 가지 정의, 크라메르 공식), 7장 특성다항식과 대각화 |
| KOCW 한양대학교 「선형대수」 ([학습자 노트](https://crackyachae.github.io/study/mathematics/hyu-linear-algebra/4-2-prop-of-determinant)) | 한국어 | 행렬식 강의(제목의 "판별식"은 행렬식을 뜻한다). 강의 페이지는 직접 확인하지 못했으니 kocw.net에서 "선형대수 한양대학교"로 검색 |
| 한국어 위키백과: [기울기 (벡터)](https://ko.wikipedia.org/wiki/기울기_%28벡터%29), [편미분](https://ko.wikipedia.org/wiki/편미분), [행렬식](https://ko.wikipedia.org/wiki/행렬식), [야코비 행렬](https://ko.wikipedia.org/wiki/야코비_행렬) | 한국어 | 표준 용어 확인 |
| [3Blue1Brown: Visualizing the chain rule and product rule](https://www.3blue1brown.com/lessons/chain-rule-and-product-rule) | 영어 | 넛지로 보는 연쇄 법칙. 3B1B는 2024년 일부 영상에 한국어 AI 더빙을 시험 적용했으나([GeekNews](https://news.hada.io/topic?id=13210)), 선형대수·미적분 시리즈의 한국어 자막 여부는 확인하지 못했다 |
| [Khan Academy 다변수 미적분: 방향 미분](https://www.khanacademy.org/math/multivariable-calculus/multivariable-derivatives/partial-derivative-and-gradient-articles/a/directional-derivatives-going-deeper) | 영어 | 3B1B의 그랜트 샌더슨이 2015–2016년 칸 아카데미에서 제작한 다변수 미적분 영상·글 시리즈의 일부([Wikipedia: 3Blue1Brown](https://en.wikipedia.org/wiki/3Blue1Brown)) |
| [OpenStax Calculus Vol. 3 §4.1–4.6](https://openstax.org/books/calculus-volume-3/pages/4-6-directional-derivatives-and-the-gradient) | 영어 (무료) | 다변수 함수부터 방향 미분까지 정리·예제·증명 |
| [MIT 18.06 Strang 18강](https://dspace.mit.edu/bitstream/handle/1721.1/59010/18-06-spring-2005/contents/video-lectures/1806_2005L18.pdf), [20강](https://dspace.mit.edu/bitstream/handle/1721.1/59010/18-06-spring-2005/contents/video-lectures/1806_2005L20.pdf) | 영어 | 세 성질에서 출발하는 행렬식, 부피와 크라메르 공식 |
| [Goodfellow et al., 『Deep Learning』 4장](https://www.deeplearningbook.org/contents/numerical.html), [6장](https://www.deeplearningbook.org/contents/mlp.html), [8장](https://www.deeplearningbook.org/contents/optimization.html) | 영어 (무료) | 수치 최적화와 헤세 행렬, 역전파, 학습 최적화 |
| [Goh, "Why Momentum Really Works" (Distill)](https://distill.pub/2017/momentum/) | 영어 | 조건수와 모멘텀의 인터랙티브 해설 |
| [Olah, "Calculus on Computational Graphs: Backpropagation"](https://colah.github.io/posts/2015-08-Backprop/) | 영어 | 경로 합으로 보는 역전파 |
| [Parr & Howard, "The Matrix Calculus You Need For Deep Learning"](https://explained.ai/matrix-calculus/) | 영어 | 딥러닝용 행렬 미적분과 레이아웃 관례 |
| [Lynch & Park, Modern Robotics §5.4](https://modernrobotics.northwestern.edu/nu-gm-book-resource/5-4-manipulability/) | 영어 | 조작성 타원체와 특이점 |
| [Baydin et al., "Automatic Differentiation in Machine Learning: a Survey"](https://www.jmlr.org/papers/volume18/17-468/17-468.pdf) | 영어 | 순방향·역방향 자동미분의 원리와 비용 |

권하는 순서는 공돌이의 수학정리노트로 그림을 먼저 잡고(행렬식 → 기울기 → 자코비안 → 헤세 → 경사하강법), OpenStax나 김홍종 『미적분학 2』 10–12장으로 정의와 증명을 다진 뒤, PyTorch 한국어 autograd 튜토리얼로 같은 개념을 코드에서 확인하고, 『Deep Learning』 4·8장과 Distill로 최적화를, Modern Robotics 5장으로 로봇 야코비 행렬을 마무리하는 것이다.
