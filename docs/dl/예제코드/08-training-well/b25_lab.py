# [2권 Chapter 8. 학습 잘 시키기 · 8.12 실습: 외우는 신경망에 대책을 하나씩 더하기 · manuscript-vol2/chapters/08-training-well.md:1330]
import copy

import torch
from torch.optim.lr_scheduler import CosineAnnealingLR
from torch.utils.data import DataLoader, Dataset
from torchvision.transforms import v2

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


(X_train, y_train), (X_valid, y_valid), (X_test, y_test) = 데이터_준비()
최대_에폭 = 150


class 이동_데이터셋(Dataset):
    """꺼낼 때마다 8×8 숫자를 위아래·좌우로 최대 한 칸씩 무작위로 옮긴다(7장의 RandomCrop)."""

    def __init__(self, X: torch.Tensor, y: torch.Tensor) -> None:
        self.X, self.y = X.reshape(-1, 1, 8, 8), y
        self.옮기기 = v2.RandomCrop(
            size=8, padding=1
        )  # 0으로 한 칸 두른 뒤 8×8로 자르기

    def __len__(self) -> int:
        return len(self.y)

    def __getitem__(self, i: int) -> tuple[torch.Tensor, torch.Tensor]:
        return self.옮기기(self.X[i]).flatten(), self.y[i]


def 실험(
    seed: int,
    wd: float = 0.0,
    dropout: float = 0.0,
    batch_norm: bool = False,
    early_stop: bool = False,
    cosine: bool = False,
    augmentation: bool = False,
) -> tuple[dict, torch.nn.Module]:
    """설정 하나로 학습하고 결과 수치와 모델을 돌려준다."""
    torch.manual_seed(seed)
    loader = 로더_만들기(X_train, y_train)
    if augmentation:  # 학습 데이터에만 증강
        loader = DataLoader(
            이동_데이터셋(X_train, y_train),
            batch_size=32,
            shuffle=True,
            generator=torch.Generator().manual_seed(0),
        )
    model = 모델_만들기(드롭아웃=dropout, 배치정규화=batch_norm)
    optimizer = torch.optim.AdamW(model.parameters(), lr=1e-3, weight_decay=wd)
    scheduler = CosineAnnealingLR(optimizer, T_max=최대_에폭) if cosine else None
    best_loss, best_weight, patient_count, 멈춘_에폭 = float("inf"), None, 0, 최대_에폭
    for current_epoch in range(1, 최대_에폭 + 1):
        한_에폭_학습(model, loader, optimizer)
        if scheduler:
            scheduler.step()
        valid_loss, _ = 평가(model, X_valid, y_valid)
        if valid_loss < best_loss:
            best_loss, best_weight, patient_count = (
                valid_loss,
                copy.deepcopy(model.state_dict()),
                0,
            )
        else:
            patient_count += 1
        if early_stop and patient_count >= 20:
            멈춘_에폭 = current_epoch
            break
    if early_stop:
        model.load_state_dict(best_weight)  # 가장 좋았던 순간으로
    _, 학습_정확도 = 평가(model, X_train, y_train)
    valid_loss, 검증_정확도 = 평가(model, X_valid, y_valid)
    return dict(
        학습=학습_정확도, 손실=valid_loss, 검증=검증_정확도, 에폭=멈춘_에폭
    ), model


단계들 = [
    ("1. 기준 (대책 없음)", {}),
    ("2. + weight decay 1.0", {"wd": 1.0}),
    ("3. + 드롭아웃 0.5", {"wd": 1.0, "dropout": 0.5}),
    ("4. + 배치 정규화", {"wd": 1.0, "dropout": 0.5, "batch_norm": True}),  # 역효과
    ("5. 3번 + 조기 종료", {"wd": 1.0, "dropout": 0.5, "early_stop": True}),
    ("5a. 드롭아웃 0.7로", {"wd": 1.0, "dropout": 0.7, "early_stop": True}),
    ("5b. weight decay 3.0으로", {"wd": 3.0, "dropout": 0.5, "early_stop": True}),
    (
        "8a. 증강 + 조기 종료",
        {"augmentation": True, "early_stop": True},
    ),
    (
        "6. 5번 + cosine 스케줄러",  # 의미 없으면 제외하는 것이 낫다
        {"wd": 1.0, "dropout": 0.5, "early_stop": True, "cosine": True},
    ),
    # 역효과;증강만 단독으로 하는 것이 낫다
    (
        "7. 5번 + 데이터 증강",
        {"wd": 1.0, "dropout": 0.5, "early_stop": True, "augmentation": True},
    ),
    ("8. 기준 + 데이터 증강만", {"augmentation": True}),
]
seeds = [0, 1, 2]
print("학습정확도  검증손실  검증정확도  멈춘에폭  단계")
for name, config in 단계들:
    results = [실험(seed, **config)[0] for seed in seeds]
    평균 = {k: sum(r[k] for r in results) / len(results) for k in results[0]}
    print(
        f"{평균['학습']:9.1%}  {평균['손실']:8.3f}  {평균['검증']:9.1%}  {평균['에폭']:8.0f}  {name}"
    )

# 검증 성적으로 고른 5번을, 한 번도 쓰지 않은 테스트 데이터로 마지막에 확인
for name, config in [단계들[0], 단계들[4], 단계들[5]]:
    정확도들 = [평가(실험(seed, **config)[1], X_test, y_test)[1] for seed in seeds]
    print(f"테스트 정확도 {sum(정확도들) / len(정확도들):.1%}  <- {name}")
