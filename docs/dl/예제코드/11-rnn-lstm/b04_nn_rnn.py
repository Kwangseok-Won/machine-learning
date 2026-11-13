# [2권 Chapter 11. RNN과 LSTM: 순서가 있는 데이터 · 11.2 RNN 셀: 메모장을 고쳐 쓰며 읽기 · manuscript-vol2/chapters/11-rnn-lstm.md:179]
import torch
from torch import nn

torch.manual_seed(0)
rnn = nn.RNN(input_size=3, hidden_size=4, batch_first=True)
for 이름, p in rnn.named_parameters():
    print(f"{이름:14} {tuple(p.shape)}")

# 같은 가중치로 손으로 계산해 보기 (PyTorch는 x @ W.T 꼴로 가중치를 보관한다)
batch_size = 2
순서열 = torch.randn(batch_size, 5, 3)
h = torch.zeros(batch_size, 4)
for t in range(5):
    h = torch.tanh(
        순서열[:, t] @ rnn.weight_ih_l0.T
        + rnn.bias_ih_l0
        + h @ rnn.weight_hh_l0.T
        + rnn.bias_hh_l0
    )

출력, h_n = rnn(순서열)
print("출력:", tuple(출력.shape), "h_n:", tuple(h_n.shape))
print("손 계산과 차이:", (h - h_n[0]).abs().max().item())
print("출력의 마지막 시점 == h_n?", torch.allclose(출력[:, -1], h_n[0]))


# $ uv run python docs/dl/예제코드/11-rnn-lstm/b04_nn_rnn.py
# weight_ih_l0   (4, 3)
# weight_hh_l0   (4, 4)
# bias_ih_l0     (4,)
# bias_hh_l0     (4,)
# 출력: (2, 5, 4) h_n: (1, 2, 4)
# 손 계산과 차이: 5.960464477539063e-08
# 출력의 마지막 시점 == h_n? True

# 이름 읽기
# ih: input→hidden (W_x)
# hh: hidden→hidden (W_h)
# l0: 0번 층

# 차이 6e-8
# 교안은 0.0, 여기선 6e-8
# 계산 순서에 따른 float 반올림 차이일 뿐
# 같은 계산

# 가중치 모양이 (4, 3)
# PyTorch는 (출력, 입력)으로 보관해서 .T로 곱한다

# nn.RNN이 돌려주는 두 가지
# 1) 출력 (batch, seq_len, hidden_size)
#    (batch, seq_len, hidden_size)에서 seq_len은 시점 수
# 모든 시점의 메모
# 시점마다 무언가를 내야 하는 문제
# 예: 다음 글자 맞히기 (5차시)
# 2) 마지막 시점의 은닉 상태 (num_layers, batch, hidden_size)
# 마지막 시점의 메모
# 다 읽고 한 번 판단하는 문제
# 예: 괄호 짝 판정 (2차시)
# h_n 맨 앞의 1
# 층 수 (4차시에는 층 수 × 방향 수)
# 층이 하나면 출력[:, -1]과 h_n[0]은 같은 값


# 직접 실행: 1차시
# 1. b04를 실행해 손 계산과 nn.RNN의 차이를 확인하라. 0인가?
# 정답: 0에 가까운 작은 값 (부동소수점 오차)
# 손 계산과 모듈 계산의 차이는 부동소수점 오차 수준임
# 따라서 손 계산과 모듈 계산의 차이는 무시할 수 있는 수준임
# 즉, 손 계산과 모듈 계산의 결과는 거의 동일하며, 차이는 부동소수점 오차 때문임
#

# 이 예제는 **`nn.RNN`의 한 층·단방향·tanh 계산을 직접 풀어 쓴 뒤, PyTorch 모듈의 결과와 대조**합니다. 현재 설정에서는 수식과 텐서 모양이 잘 맞고, 출력의 마지막 시점과 `h_n[0]`도 같은 상태를 가리킵니다.

### 손 계산이 모듈과 대응하는 이유

# `nn.RNN(input_size=3, hidden_size=4)`의 한 시점 계산은 다음과 같습니다.

# \[
# h_t=\tanh(x_t W_{ih}^{T}+b_{ih}+h_{t-1}W_{hh}^{T}+b_{hh})
# \]

# PyTorch는 입력-은닉 가중치를 `(hidden_size, input_size)`, 은닉-은닉 가중치를 `(hidden_size, hidden_size)` 모양으로 저장합니다. 따라서 코드에서 입력과 가중치를 곱할 때 `.T`를 붙여 행 단위 입력과 곱합니다. 가중치와 상태의 모양은 `(4, 3)`, `(4, 4)`, `(2, 4)`이고, 계산 결과는 매 시점 `(2, 4)`입니다. <citation src="1"></citation>

# `rnn`의 기본값이 tanh 활성화, 단방향, 한 층이고, 입력은 `batch_first=True`이며, 손 계산도 0 초기 상태에서 시작합니다. 따라서 두 경로는 같은 recurrence를 계산합니다. PyTorch가 초기 은닉 상태를 따로 받지 않으면 0으로 시작하며, 출력과 최종 은닉 상태의 모양도 각각 `(batch, seq_len, hidden_size)`와 `(num_layers × num_directions, batch, hidden_size)`입니다. <citation src="1"></citation>

# ### 왜 차이가 `0`이 아닐 수 있나

# `5.960464477539063e-08`은 float32에서 매우 작은 차이입니다. 손 계산은 시점마다 파이썬에서 행렬 곱과 덧셈을 수행하고, `nn.RNN`은 내부 구현이나 커널을 사용할 수 있습니다. 부동소수점 연산은 계산 순서에 따라 마지막 몇 비트가 달라질 수 있으므로, 이 값은 **계산이 수치적으로 거의 일치한다**는 뜻이지 오류를 나타내지는 않습니다.

# 정확히 같은 비트열인지보다 허용 오차 안에서 같은지 확인하는 것이 적절합니다.

# ```python
# torch.testing.assert_close(h, h_n[0], rtol=1e-5, atol=1e-7)
# torch.testing.assert_close(출력[:, -1], h_n[0], rtol=1e-5, atol=1e-7)
# ```

# GPU, 다른 자료형, PyTorch 버전에서는 반올림 오차의 크기가 달라질 수 있으므로, 숫자 하나를 고정해 비교하기보다 허용 오차를 두고 검사하세요.

# ### `출력[:, -1]`과 `h_n[0]`이 같은 조건

# 이 코드에서는 **한 층·단방향**이므로 둘 다 마지막 시점의 은닉 상태입니다.

# - `출력[:, -1]`: 마지막 시점의 출력 상태. 모양 `(2, 4)`
# - `h_n[0]`: 0번 층의 마지막 은닉 상태. 모양 `(2, 4)`

# 다만 이를 일반 규칙으로 넓히면 안 됩니다.

# - 여러 층의 **단방향** RNN이면 `출력[:, -1]`은 마지막 층의 상태이므로 보통 `h_n[-1]`과 비교합니다. `h_n[0]`은 첫 번째 층의 최종 상태입니다.
# - **양방향** RNN이면 마지막 시점의 출력과 최종 은닉 상태의 의미가 더 달라집니다. 마지막 출력에는 정방향의 최종 상태와 역방향의 해당 시점 상태가 들어가지만, `h_n`에는 양방향 각각의 최종 상태가 들어갑니다.

# 따라서 주석은 이렇게 한정하면 정확합니다.

# ```python
# # 한 층·단방향 RNN에서는 출력[:, -1]과 h_n[0]이 같다
# ```

# ### “출력”은 아직 예측값이 아니다

# `nn.RNN`이 반환하는 `출력`은 매 시점의 은닉 표현입니다. 예를 들어 다음 글자를 예측하려면 각 시점의 은닉 표현에 출력층을 적용해 클래스별 점수(logits)를 만들어야 합니다. 문장 전체를 한 번 분류하는 문제라면 보통 마지막 층의 최종 은닉 상태에 출력층을 적용합니다. RNN 자체가 자동으로 다음 글자나 분류 라벨을 내놓는 것은 아닙니다.

# ### 코드에서 유의할 점

# `h`를 직접 만들 때는 현재 코드처럼 CPU의 기본 float32 입력과 모듈을 쓸 때 문제가 없습니다. 나중에 모델을 GPU나 다른 dtype으로 옮기면, 직접 만든 초기 상태도 같은 device와 dtype이어야 합니다. 안전하게는 모듈의 가중치에서 생성할 수 있습니다.

# ```python
# h = rnn.weight_hh_l0.new_zeros(batch_size, rnn.hidden_size)
# ```

# 또한 이 손 계산은 구현을 검증하는 용도로 적절하지만, 일반적인 모델 학습에서는 `nn.RNN`을 그대로 쓰는 편이 간결하고 최적화된 구현을 이용할 수 있습니다. 손 계산을 그대로 학습 코드에 넣을 경우에는 파라미터가 `rnn`의 `nn.Parameter`를 공유하는지, 초기 상태의 모양과 기울기 계산이 의도한 방식인지까지 확인해야 합니다.
