# [2권 Chapter 8. 학습 잘 시키기 · 8.8 조기 종료 · manuscript-vol2/chapters/08-training-well.md:773]
import copy

import torch
from torch import nn

from 학습도구 import 데이터_준비, 로더_만들기, 모델_만들기, 평가, 한_에폭_학습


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


class EarlyStop:
    """검증 손실이 참을성(patience) 에폭 동안 나아지지 않으면 멈추라고 알려 준다."""

    def __init__(self, patience: int = 10, 최소_개선: float = 0.0) -> None:
        self.patience = patience
        self.최소_개선 = 최소_개선
        self.best_loss = float("inf")
        self.best_epoch = 0
        self.best_weight: dict | None = None
        self.나빠진_횟수 = 0

    def check_condition(self, epoch: int, valid_loss: float, model: nn.Module) -> bool:
        """멈춰야 하면 True를 돌려준다."""
        if valid_loss < self.best_loss - self.최소_개선:
            self.best_loss = valid_loss
            self.best_epoch = epoch
            self.best_weight = copy.deepcopy(model.state_dict())  # 복사해서 보관
            self.나빠진_횟수 = 0
        else:
            self.나빠진_횟수 += 1
        return self.나빠진_횟수 >= self.patience


(X_학습, y_학습), (X_검증, y_검증), _ = 데이터_준비()
torch.manual_seed(0)
로더 = 로더_만들기(X_학습, y_학습)
model = 모델_만들기()
optimizer = torch.optim.Adam(model.parameters(), lr=1e-3)
stopper = EarlyStop(patience=20)  # 5, 20, 50

for epoch in range(1, 501):
    한_에폭_학습(model, 로더, optimizer)
    valid_loss, _ = 평가(model, X_검증, y_검증)
    if stopper.check_condition(epoch, valid_loss, model):
        print(
            f"{epoch}에폭에서 멈춤 (최고 기록: {stopper.best_epoch}에폭, 손실 {stopper.best_loss:.4f})"
        )
        break

print(
    "멈춘 시점 검증 (손실, 정확도):", [round(v, 4) for v in 평가(model, X_검증, y_검증)]
)
model.load_state_dict(stopper.best_weight)  # 가장 좋았던 가중치로 되돌리기
print(
    "되돌린 뒤 검증 (손실, 정확도):", [round(v, 4) for v in 평가(model, X_검증, y_검증)]
)

# patience=5
# 28에폭에서 멈춤 (최고 기록: 23에폭, 손실 0.4949)
# 멈춘 시점 검증 (손실, 정확도): [0.4984, 0.886]
# 되돌린 뒤 검증 (손실, 정확도): [0.4949, 0.892]

# patience=20
# 52에폭에서 멈춤 (최고 기록: 32에폭, 손실 0.4883)
# 멈춘 시점 검증 (손실, 정확도): [0.5371, 0.852]
# 되돌린 뒤 검증 (손실, 정확도): [0.4883, 0.896]

# patience=50
# 82에폭에서 멈춤 (최고 기록: 32에폭, 손실 0.4883)
# 멈춘 시점 검증 (손실, 정확도): [0.6111, 0.832]
# 되돌린 뒤 검증 (손실, 정확도): [0.4883, 0.896]
