# [2권 Chapter 8. 학습 잘 시키기 · 8.9 그래디언트 클리핑 · manuscript-vol2/chapters/08-training-well.md:847]
import torch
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


torch.manual_seed(0)
X = torch.randn(64, 10)
y = X @ torch.randn(10, 1)  # 예제용 회귀 데이터
y[:2] = 300.0  # 잘못 들어간 값 두 개 (이상치)


def train(is_clipping: bool) -> None:
    torch.manual_seed(0)
    model = nn.Sequential(nn.Linear(10, 32), nn.ReLU(), nn.Linear(32, 1))
    optimizer = torch.optim.SGD(model.parameters(), lr=0.05)
    for step in range(1, 201):
        optimizer.zero_grad()
        loss = nn.functional.mse_loss(model(X), y)
        loss.backward()
        # 자르기 전의 전체 그래디언트 크기를 돌려준다 (자르지 않을 때는 max_norm을 무한대로)
        grad_norm = nn.utils.clip_grad_norm_(
            model.parameters(), max_norm=1.0 if is_clipping else float("inf")
        )
        optimizer.step()
        if step in (1, 10, 12, 13, 14, 15, 200):
            print(
                f"  {step:3d}단계 손실 {loss.item():12.4g}  그래디언트 크기 {grad_norm.item():10.4g}"
            )


print("그래디언트 클리핑 없음")
train(is_clipping=False)
print("그래디언트 클리핑 (max_norm=1.0)")
train(is_clipping=True)
