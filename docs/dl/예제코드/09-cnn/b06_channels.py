# [2권 Chapter 9. CNN과 이미지 분류: 돋보기를 옮기며 무늬 찾기 · 9.3 채널: 겹겹이 쌓인 그림 · manuscript-vol2/chapters/09-cnn.md:281]
import torch
from torch import nn

torch.manual_seed(0)
color = torch.rand(1, 3, 5, 5)  # 컬러 사진 1장: 빨강·초록·파랑 3채널, 5×5

in_channels = 3
out_channels = 16  # 8
kernel_size = 5  #  3

layer = nn.Conv2d(
    in_channels=in_channels, out_channels=out_channels, kernel_size=kernel_size
)
print("필터 묶음:", layer.weight.shape, " 편향:", layer.bias.shape)
print("파라미터:", sum(p.numel() for p in layer.parameters()), "=", 8 * 3 * 3 * 3 + 8)

output = layer(color)
print("출력:", output.shape)

# 출력 0번 채널의 왼쪽 위 칸을 손으로: 세 채널의 3×3을 각자 곱해 모두 더하고 편향
조각 = color[0, :, 0:3, 0:3]  # (3, 3, 3): 세 채널의 왼쪽 위 3×3
조각 = color[0, :, 0:5, 0:5]
manual = (조각 * layer.weight[0]).sum() + layer.bias[0]
print(f"손으로 {manual.item():.6f}, 층이 낸 값 {output[0, 0, 0, 0].item():.6f}")
