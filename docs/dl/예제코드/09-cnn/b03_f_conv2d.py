# [2권 Chapter 9. CNN과 이미지 분류: 돋보기를 옮기며 무늬 찾기 · 9.1 합성곱: 돋보기를 옮기며 무늬 찾기 · manuscript-vol2/chapters/09-cnn.md:111]
import torch
import torch.nn.functional as F
from torch import nn


def get_device() -> torch.device:
    device = torch.accelerator.current_accelerator(check_available=True)
    return device if device is not None else torch.device("cpu")


device = get_device()
print(
    "PyTorch:",
    torch.__version__,
    "/ device:",
    device,
    "/ CUDA build:",
    torch.version.cuda,
    "/ ROCm build:",
    torch.version.hip,
)


그림 = torch.tensor(
    [
        [0, 0, 0, 0, 0, 0],
        [0, 1, 1, 1, 1, 0],
        [0, 0, 0, 0, 1, 0],
        [0, 0, 0, 0, 1, 0],
        [0, 0, 0, 0, 1, 0],
        [0, 0, 0, 0, 0, 0],
    ],
    dtype=torch.float32,
)
filter = torch.tensor([[-1.0, 2.0, -1.0]] * 3)

out_channels = 1
in_channels = 1
kernel_size = 3

# 합성곱 함수는 4차원을 원한다
x = 그림.reshape(1, 1, 6, 6)  # (장 수, 채널, 세로, 가로)
w = filter.reshape(
    out_channels, in_channels, 3, 3
)  # (출력 채널, 입력 채널, 세로, 가로)
print(x.shape, "*", w.shape, "→", F.conv2d(x, w).shape)
print(F.conv2d(x, w)[0, 0])  # 4*4 feature map

# nn.Conv2d는 필터를 파라미터로 품고 있는 층이다
layer = nn.Conv2d(
    in_channels=in_channels,
    out_channels=out_channels,
    kernel_size=kernel_size,
    bias=False,
)
print("layer.weight.shape:", layer.weight.shape)
with torch.no_grad():
    layer.weight.copy_(w)  # 무작위 filter를 우리 filter로 바꿔 끼우기
print("손 계산과 같은가?", torch.equal(layer(x), F.conv2d(x, w)))
