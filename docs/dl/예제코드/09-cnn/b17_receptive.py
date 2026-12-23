# [2권 Chapter 9. CNN과 이미지 분류: 돋보기를 옮기며 무늬 찾기 · 9.8 유명한 구조의 아이디어 · manuscript-vol2/chapters/09-cnn.md:852]
import torch
from torch import nn

c = 64
one_large_filter = nn.Conv2d(c, c, kernel_size=5, padding=2, bias=False)
two_small_filters = nn.Sequential(
    nn.Conv2d(c, c, kernel_size=3, padding=1, bias=False),
    nn.ReLU(),
    nn.Conv2d(c, c, kernel_size=3, padding=1, bias=False),
)
for 이름, layer in [("5×5 한 번", one_large_filter), ("3×3 두 번", two_small_filters)]:
    print(f"{이름}: 파라미터 {sum(p.numel() for p in layer.parameters()):,}개")
# 5×5 필터 한 번과 3×3 필터 두 번의 파라미터 수 비교
# 5×5 한 번: 파라미터 102,400개
# 3×3 두 번: 파라미터 73,728개


def 보는_범위(layer: nn.Module, size: int = 11) -> torch.Tensor:
    """출력 한가운데 칸이 입력의 어느 칸들에 영향을 받는지 기울기로 찾는다 (5장 5.12절)."""
    x = torch.randn(1, 1, size, size, requires_grad=True)
    output = layer(x)
    output[0, 0, size // 2, size // 2].backward()  # 가운데 칸 하나만 거꾸로 따라가기
    return (x.grad[0, 0] != 0).int()


torch.manual_seed(0)
# 3×3을 1번 쌓으면 보는 범위: 3×3
# 3×3을 2번 쌓으면 보는 범위: 5×5
# 3×3을 3번 쌓으면 보는 범위: 7×7
# 3×3을 4번 쌓으면 보는 범위: 9×9
for depth in (1, 2, 3, 4):
    layer = nn.Sequential(
        *[nn.Conv2d(1, 1, kernel_size=3, padding=1) for _ in range(depth)]
    )
    범위 = 보는_범위(layer)
    print(
        f"3×3을 {depth}번 쌓으면 보는 범위: {범위.sum(dim=0).max().item()}×{범위.sum(dim=1).max().item()}"
    )
# tensor([[0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
# [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
# [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
# [0, 0, 0, 1, 1, 1, 1, 1, 0, 0, 0],
# [0, 0, 0, 1, 1, 1, 1, 1, 0, 0, 0],
# [0, 0, 0, 1, 1, 1, 1, 1, 0, 0, 0],
# [0, 0, 0, 1, 1, 1, 1, 1, 0, 0, 0],
# [0, 0, 0, 1, 1, 1, 1, 1, 0, 0, 0],
# [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
# [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
# [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]], dtype=torch.int32)
print(
    보는_범위(
        nn.Sequential(nn.Conv2d(1, 1, 3, padding=1), nn.Conv2d(1, 1, 3, padding=1))
    )
)
