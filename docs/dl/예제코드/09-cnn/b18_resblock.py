# [2권 Chapter 9. CNN과 이미지 분류: 돋보기를 옮기며 무늬 찾기 · 9.8 유명한 구조의 아이디어 · manuscript-vol2/chapters/09-cnn.md:909]


# ## 1. CNN은 깊어지면 학습이 고장 날까?

# **자동으로 고장 나지는 않지만, 층을 그냥 쌓기만 하면 학습이 어려워질 수 있습니다.** 서로 구별해야 할 문제가 두 가지 있습니다.

# - **기울기 소실·폭주:** 역전파 과정에서 기울기가 아주 작아지거나 커져서 앞쪽 층이 잘 학습되지 않거나 학습이 불안정해지는 문제입니다.
# - **성능 저하(degradation):** 기울기 문제가 어느 정도 해결됐어도, 일반 CNN에 층을 더 붙였을 때 **훈련 오차 자체가 더 커지는** 현상입니다. 단순한 과적합과 다릅니다. ResNet 논문은 더 깊은 일반 네트워크가 얕은 네트워크보다 훈련하기 어려울 수 있음을 보이고, 잔차 연결을 제안했습니다. <citation src="5"></citation>

# 잔차 블록은 몇 개의 층이 입력 \(x\)를 통째로 새로 바꾸게 하기보다, 입력에 더할 **수정량** \(F(x)\)을 학습합니다.

# \[
# y = F(x) + x
# \]

# 이렇게 하면 정보와 기울기가 층들을 우회하는 지름길도 생깁니다. 그래서 깊은 네트워크를 최적화하기 쉬워질 수 있지만, 모든 학습 문제를 자동으로 해결하는 것은 아닙니다. <citation src="5"></citation>

# ## 2. BatchNorm은 무엇인가?

# **BatchNorm(Batch Normalization)**은 미니배치의 통계량으로 층의 출력을 정규화한 뒤, 학습 가능한 크기 \(\gamma\)와 이동량 \(\beta\)를 적용하는 층입니다.

# \[
# \mathrm{BN}(x)=
# \gamma \frac{x-\mu}{\sqrt{\sigma^2+\epsilon}}+\beta
# \]

# 여기서 \(\mu,\sigma^2\)는 배치에서 계산한 평균과 분산이고, \(\epsilon\)은 수치 안정성을 위한 작은 값입니다. 정규화 후에도 \(\gamma,\beta\)를 학습하므로 모델이 필요한 출력 범위를 다시 익힐 수 있습니다. BatchNorm은 학습을 더 안정적이고 빠르게 만드는 데 도움이 될 수 있지만, 기울기 소실이나 깊은 네트워크의 최적화 문제를 **혼자서 완벽히 없애는 만능 해결책은 아닙니다.** <citation src="10,11"></citation>

# 올려준 PyTorch 코드의 `BatchNorm2d(C)`는 입력 모양이 `[N, C, H, W]`일 때 **채널별로** 통계를 계산합니다. 학습 중에는 현재 배치의 통계량을 사용하고, 평가(`eval`) 중에는 학습 중 축적한 running mean/variance를 사용합니다. <citation src="15"></citation>

# ## 링크의 `잔차블록` 코드 읽기

# 코드의 기본 구조는 다음과 같습니다.

# ```text
# 주 경로: Conv → BatchNorm → ReLU → Conv → BatchNorm
# 지름길:  Identity 또는 1×1 Conv → BatchNorm
# 출력:    ReLU(주 경로 + 지름길)
# ```

# 수식으로는 다음과 같습니다.

# \[
# y = \operatorname{ReLU}(F(x)+S(x))
# \]

# - 입력과 출력의 채널 수·공간 크기가 같으면 `nn.Identity()`로 입력을 그대로 지름길에 보냅니다.
# - 모양이 달라져야 하면 지름길의 `1×1 Conv`가 채널 수와 크기를 맞춥니다.
# - 예제 입력 `[8, 32, 14, 14]`에 `잔차블록(32, 64, 보폭=2)`를 적용하면 출력은 `[8, 64, 7, 7]`입니다.

# 마지막의 `nn.init.zeros_(같은크기.정규화2.weight)`는 두 번째 BatchNorm의 \(\gamma\)를 0으로 설정합니다. 기본 \(\beta\)도 0이므로 이때 주 경로의 수정량은 0이 되고, 동일 크기 블록의 출력은 `ReLU(x)`가 됩니다. 따라서 **정확히 입력 \(x\)와 같아지는 것은 아니며**, 입력의 음수 값은 ReLU에 의해 0이 됩니다. 코드 주석이 “ReLU만 거쳐”라고 한 이유입니다. <citation src="5"></citation>


import torch
import torch.nn.functional as F
from torch import nn


class ResidualBlock(nn.Module):
    """합성곱 두 번으로 '고칠 양'만 배우고, 입력을 그대로 더해 내보내는 블록."""

    def __init__(self, in_channels: int, out_channels: int, stride: int = 1) -> None:
        super().__init__()
        self.Conv1 = nn.Conv2d(
            in_channels, out_channels, 3, stride=stride, padding=1, bias=False
        )
        self.BN1 = nn.BatchNorm2d(out_channels)
        self.Conv2 = nn.Conv2d(out_channels, out_channels, 3, padding=1, bias=False)
        self.BN2 = nn.BatchNorm2d(out_channels)
        # 모양이 달라지면 지름길도 1×1 합성곱으로 모양을 맞춘다
        if stride != 1 or in_channels != out_channels:
            self.지름길 = nn.Sequential(
                nn.Conv2d(in_channels, out_channels, 1, stride=stride, bias=False),
                nn.BatchNorm2d(out_channels),
            )
        else:
            self.지름길 = nn.Identity()

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        고칠양 = self.BN2(self.Conv2(F.relu(self.BN1(self.Conv1(x)))))
        return F.relu(고칠양 + self.지름길(x))  # 핵심은 이 덧셈 한 번


torch.manual_seed(0)
x = torch.randn(8, 32, 14, 14)
같은크기 = ResidualBlock(32, out_channels=32)
줄이기 = ResidualBlock(in_channels=32, out_channels=64, stride=2)
print(
    "같은 크기:",
    tuple(x.shape),
    "→",
    tuple(같은크기(x).shape),
    type(같은크기.지름길).__name__,
)
print(
    "줄이기   :",
    tuple(x.shape),
    "→",
    tuple(줄이기(x).shape),
    type(줄이기.지름길).__name__,
)

# 고칠 양을 0으로 만들면 블록은 입력을 (ReLU만 거쳐) 그대로 내보낸다
nn.init.zeros_(같은크기.BN2.weight)
같은크기.eval()
print("고칠 양이 0이면 그대로 통과:", torch.allclose(같은크기(x), F.relu(x)))
