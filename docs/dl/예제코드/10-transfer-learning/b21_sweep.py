# [2권 Chapter 10. 전이 학습: 남이 학습한 모델 빌려 쓰기 · 10.9 실습: 데이터가 적을수록 전이 학습이 빛난다 · manuscript-vol2/chapters/10-transfer-learning.md:1166]
import itertools

import torch
from torch import nn
from torchvision import models

from 전이도구 import (
    로더_만들기,
    유로샛_불러오기,
    장치_고르기,
    머리_학습,
    정확도,
    특징_뽑기,
)

device = 장치_고르기()
검증_사진, 검증_정답 = 유로샛_불러오기("검증", 100)
valid_loader = 로더_만들기(검증_사진, 검증_정답)


def 끝없이(loader: torch.utils.data.DataLoader):
    """로더를 다 돌면 처음부터 다시 돈다. 돌 때마다 새로 섞고 새로 증강한다."""
    while True:
        yield from loader


def 고치기(
    model: nn.Module, optimizer: torch.optim.Optimizer, train_loader, count: int
) -> None:
    """데이터 양과 상관없이 정해진 횟수만큼 배치를 꺼내 고친다."""
    model.train()
    for x, y in itertools.islice(끝없이(train_loader), count):
        x, y = x.to(device), y.to(device)
        optimizer.zero_grad()
        nn.functional.cross_entropy(model(x), y).backward()
        optimizer.step()


def 처음부터(train_loader) -> float:
    torch.manual_seed(0)
    model = models.resnet18(weights=None, num_classes=10).to(device)
    고치기(model, torch.optim.Adam(model.parameters(), lr=1e-3), train_loader, 240)
    return 정확도(model, valid_loader, device)


def feature_extraction(학습_사진, 학습_정답) -> float:
    몸통 = models.resnet18(weights=models.ResNet18_Weights.DEFAULT)
    몸통.fc = nn.Identity()
    몸통.to(device)
    train_feature, _ = 특징_뽑기(몸통, 로더_만들기(학습_사진, 학습_정답), device)
    valid_feature, _ = 특징_뽑기(몸통, valid_loader, device)
    머리 = 머리_학습(train_feature, 학습_정답)
    with torch.no_grad():
        return (머리(valid_feature).argmax(1) == 검증_정답).float().mean().item()


def fine_tuning(train_loader) -> float:
    torch.manual_seed(0)
    model = models.resnet18(weights=models.ResNet18_Weights.DEFAULT)
    model.fc = nn.Linear(512, 10)
    model.to(device)
    몸통_파라미터 = [
        p for 이름, p in model.named_parameters() if not 이름.startswith("fc.")
    ]
    optimizer = torch.optim.Adam(
        [
            {"params": 몸통_파라미터, "lr": 1e-4},
            {"params": model.fc.parameters(), "lr": 1e-3},
        ]
    )
    고치기(model, optimizer, train_loader, 64)
    return 정확도(model, valid_loader, device)


print("클래스당 | 처음부터 | 특징 추출 | 미세조정")
for classes in [5, 20, 100]:
    학습_사진, 학습_정답 = 유로샛_불러오기("학습", classes)
    train_loader = 로더_만들기(학습_사진, 학습_정답, 증강=True, 섞기=True)
    result = [
        처음부터(train_loader),
        feature_extraction(학습_사진, 학습_정답),
        fine_tuning(train_loader),
    ]
    print(f"{classes:6}장 | " + " | ".join(f"{a:7.1%}" for a in result))


# $ uv run python docs/dl/예제코드/10-transfer-learning/b21_sweep.py
# 클래스당 | 처음부터 | 특징 추출 | 미세조정
#      5장 |   48.5% |   72.0% |   81.0%
#     20장 |   39.8% |   83.4% |   86.7%
#    100장 |   40.1% |   88.0% |   92.9%


# 25차시
# 문제 1
# 배치 크기 64일 때, 클래스당 5·20·100장에서 한 에폭은 배치 몇 개일까요? 처음부터(240번)와 미세조정(64번)은 각각 몇 에폭에 해당하나요?
# 힌트: 학습 사진 = 클래스당 × 10, 배치 수는 올림

# 클래스당 사진 배치/에폭 처음부터(240번) 미세조정(64번)
# 5장 50 1 240에폭 64에폭
# 20장 200 4 60에폭 16에폭
# 100장 1,000 16 15에폭 4에폭
# 설명
# • ceil(사진 수 / 64): 50장도 배치 1개, 1,000장은 16개(마지막은 40장)
# • 에폭 수를 맞추면 데이터가 적은 쪽이 훨씬 덜 고쳐져 불공정하다
# • b22가 4에폭인 이유: 100장 × 10 = 1,000장 → 16 × 4 = 64번


# 문제 2
# cycle의 함정 직접 보기 [b21] 응용
# 숫자 0~5를 3개씩, 섞어서 꺼내는 작은 로더로 itertools.cycle과 끝없이()를 비교하세요. 배치 4개를 꺼냈을 때 3·4번째 배치는 1·2번째와 같을까요?
# 로더 = DataLoader(TensorDataset(torch.arange(6)), batch_size=3, shuffle=True, generator=torch.Generator().manual_seed(0))
# 힌트: [b[0].tolist() for b in itertools.islice(…, 4)]

# cycle: [[5, 1, 0], [3, 2, 4], [5, 1, 0], [3, 2, 4]] ← 그대로 반복
# 끝없이: [[5, 1, 0], [3, 2, 4], [4, 2, 1], [3, 0, 5]] ← 새로 섞임
# list(itertools.islice(itertools.cycle(로더), 4))
# list(itertools.islice(끝없이(로더), 4))
# 설명
# • cycle은 첫 바퀴에서 받은 값을 저장해 두고 되풀이한다. 로더를 다시 돌리지 않는다
# • 증강도 마찬가지: 첫 바퀴에 만든 사진이 그대로 반복 → 증강 효과가 사라짐
# • 끝없이()는 바퀴마다 for를 새로 시작하니 섞기와 증강이 매번 새로 된다
