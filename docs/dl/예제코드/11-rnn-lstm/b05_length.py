# [2권 Chapter 11. RNN과 LSTM: 순서가 있는 데이터 · 11.2 RNN 셀: 메모장을 고쳐 쓰며 읽기 · manuscript-vol2/chapters/11-rnn-lstm.md:224]
import torch
from torch import nn

torch.manual_seed(0)

batch_size = 2
hidden_size = 4

rnn = nn.RNN(input_size=3, hidden_size=hidden_size, batch_first=True)
print("파라미터 수:", sum(p.numel() for p in rnn.parameters()))

for 길이 in [1, 5, 500]:  # 같은 모델에 길이가 다른 입력
    출력, h_n = rnn(torch.randn(batch_size, 길이, 3))
    print(f"길이 {길이:3d}: 출력 {tuple(출력.shape)}, h_n {tuple(h_n.shape)}")

# 처음 메모장을 직접 넘길 수도 있다: (층 수, 배치, 메모 크기)
h0 = torch.zeros(1, batch_size, hidden_size)
앞부분, h_중간 = rnn(torch.randn(batch_size, 3, 3), h0)
뒷부분, h_끝 = rnn(torch.randn(batch_size, 2, 3), h_중간)  # 이어서 읽기
print("이어 읽은 출력:", tuple(앞부분.shape), tuple(뒷부분.shape))

# batch_first를 빼면 (길이, 배치, 특성) 순서를 기대한다
rnn_기본 = nn.RNN(input_size=3, hidden_size=hidden_size)
출력, _ = rnn_기본(torch.randn(5, 2, 3))
print("batch_first=False 출력:", tuple(출력.shape))


# $ uv run python docs/dl/예제코드/11-rnn-lstm/b05_length.py
# 파라미터 수: 36
# 길이   1: 출력 (2, 1, 4), h_n (1, 2, 4)
# 길이   5: 출력 (2, 5, 4), h_n (1, 2, 4)
# 길이 500: 출력 (2, 500, 4), h_n (1, 2, 4)
# 이어 읽은 출력: (2, 3, 4) (2, 2, 4)
# batch_first=False 출력: (5, 2, 4)


# b05 길이가 달라도 같은 모델
# 파라미터 36개
# W_x 12 + W_h 16 + 편향 8
# 길이 1이든 500이든 그대로

# 이어 읽기
# 앞부분의 마지막 메모를 다음 호출의 h0로 넘기면 끊김 없이 이어진다 (5차시 속담 짓기에서 씀)


# batch_first 주의
# 기본값은 (길이, 배치, 특성)
# 이 책은 언제나 batch_first=True


# 직접 실행: 1차시
# 3. b05에서 hidden_size=4를 8로 (h0도 (1, 2, 8)로) 바꾸면 파라미터 수는? 손으로 먼저
# W_x + W_h + 편향 2개
# 정답:
# W_x = 3 * 8 = 24
# W_h = 8 * 8 = 64
# 편향 = 8 * 2 = 16
# 총 파라미터 수 = 24 + 64 + 16 = 104

# 직접 실행해 보면 hidden_size를 8로 바꾸면 파라미터 수가 104임을 확인할 수 있다


# `hidden_size=8`로 바꾸면 **파라미터는 104개**입니다. 한 층·단방향 `nn.RNN(input_size=3, hidden_size=8)`의 기본 설정은 입력 가중치, 순환 가중치, 편향 두 개를 가집니다. PyTorch의 가중치 모양은 각각 `(hidden_size, input_size)`, `(hidden_size, hidden_size)`이고 편향은 각각 `(hidden_size,)`입니다. <citation src="1"></citation>

# \[
# \underbrace{8\times3}_{W_{ih}=24}
# +\underbrace{8\times8}_{W_{hh}=64}
# +\underbrace{8}_{b_{ih}}
# +\underbrace{8}_{b_{hh}}
# =104
# \]

# 책의 주석처럼 `W_x + W_h + 편향 2개`로 세되, 실제 코드에서는 PyTorch의 가중치가 `(출력 크기, 입력 크기)` 순서로 저장된다는 점만 기억하면 됩니다. `bias=False`로 만들었다면 편향 16개가 빠져 총 88개입니다.

# ```python
# hidden_size = 8
# rnn = nn.RNN(input_size=3, hidden_size=hidden_size, batch_first=True)

# h0 = torch.zeros(1, batch_size, hidden_size)  # (층 수, 배치, 은닉 크기)
# ```

# 길이별 모양은 다음과 같이 바뀝니다. 파라미터 수는 시퀀스 길이와 관계없이 104개로 유지됩니다.

# | 입력 길이 | `출력` 모양 | `h_n` 모양 |
# |---:|---:|---:|
# | 1 | `(2, 1, 8)` | `(1, 2, 8)` |
# | 5 | `(2, 5, 8)` | `(1, 2, 8)` |
# | 500 | `(2, 500, 8)` | `(1, 2, 8)` |

# `출력`은 각 시점의 상태를 모아 둔 것이고, `h_n`은 각 층의 마지막 상태입니다. `batch_first=True`는 입력·출력의 배치와 시퀀스 축 순서에만 영향을 줍니다. `h0`와 `h_n`은 계속 `(층 수 × 방향 수, 배치, 은닉 크기)` 순서입니다. 따라서 현재 설정에서는 `h0`의 첫 축이 1입니다.

# **이어 읽기의 의미:** 두 번째 호출에 `h_중간`을 전달하면 첫 호출에서 처리한 구간의 상태를 이어받습니다. 같은 입력 전체를 한 번에 처리한 결과와 비교하려면 두 구간을 같은 입력 시퀀스에서 잘라야 합니다.

# ```python
# x = torch.randn(batch_size, 5, 3)

# 전체_출력, 전체_상태 = rnn(x)
# 앞_출력, 중간_상태 = rnn(x[:, :3])
# 뒤_출력, 끝_상태 = rnn(x[:, 3:], 중간_상태)

# torch.testing.assert_close(
#     torch.cat([앞_출력, 뒤_출력], dim=1),
#     전체_출력,
# )
# torch.testing.assert_close(끝_상태, 전체_상태)
# ```

# 반대로 `h0`를 전달하지 않으면 **호출마다 0 상태에서 새로 시작**합니다. 상태를 이어 붙여 입력을 여러 덩어리로 처리하더라도, 자동으로 기울기 계산이 끊기지는 않습니다. 긴 시퀀스에서 덩어리 사이의 기울기 연결을 끊고 싶다면 상태를 `detach()`해야 합니다.

# 마지막으로 이 예제의 길이 1, 5, 500은 **길이가 서로 다른 입력을 같은 모델에 각각 전달**하는 경우입니다. 한 배치 안에 길이가 다른 여러 시퀀스를 넣으려면 보통 패딩으로 길이를 맞추거나 `PackedSequence`를 사용합니다.
