# [2권 Chapter 10. 전이 학습: 남이 학습한 모델 빌려 쓰기 · 10.4 특징 추출: 눈은 빌리고 판단만 새로 · manuscript-vol2/chapters/10-transfer-learning.md:531]
import torch
from torch import nn
from torchvision import models

from 전이도구 import 로더_만들기, 유로샛_불러오기

모델 = models.resnet18(weights=models.ResNet18_Weights.DEFAULT)
모델.requires_grad_(False)  # 전부 얼렸다
모델.fc = nn.Identity()
사진, 정답 = 유로샛_불러오기("학습", 10)
x, _ = next(iter(로더_만들기(사진, 정답)))

모델.eval()
with torch.no_grad():
    전 = 모델(x)
print(
    "학습 대상 파라미터:", sum(p.numel() for p in 모델.parameters() if p.requires_grad)
)
print("bn1 기록 평균(전):", [f"{v:.3f}" for v in 모델.bn1.running_mean[:4].tolist()])

# 얼렸는데도 바뀌는 것: 배치 정규화 기록

# 무엇이 바뀌었나
# running_mean·running_var는 파라미터가 아니라 버퍼
# 기울기와 상관없이 train 모드에서 매번 갱신된다

# no_grad도 소용없다
# no_grad는 기울기 기록만 끈다. BN 기록 갱신은 train/eval이 정한다


모델.train()  # 습관대로 train 모드로 몇 배치 돌리면
with torch.no_grad():
    for _ in range(5):
        모델(x)
print("bn1 기록 평균(후):", [f"{v:.3f}" for v in 모델.bn1.running_mean[:4].tolist()])

모델.eval()
with torch.no_grad():
    후 = 모델(x)
유사도 = nn.functional.cosine_similarity(전, 후, dim=1)
print(
    f"같은 사진의 특징이 바뀌었나? 최대 차이 {(전 - 후).abs().max():.3f}, 코사인 유사도 평균 {유사도.mean():.3f}"
)


# 해결: train 모드로 돌리더라도 배치 정규화 층만은 평가 모드로 묶어 둔다
def 배치정규화_고정(model: nn.Module) -> None:
    for layer in model.modules():  # 모든 층을 안쪽까지
        if isinstance(layer, nn.BatchNorm2d):
            layer.eval()  # BN만 평가 모드


새모델 = models.resnet18(weights=models.ResNet18_Weights.DEFAULT)
새모델.fc = nn.Identity()
새모델.train()  # 드롭아웃 등은 학습 모드
배치정규화_고정(새모델)  # BN만 다시 eval
with torch.no_grad():
    for _ in range(5):
        새모델(x)
print(
    "고정한 bn1 기록 평균:", [f"{v:.3f}" for v in 새모델.bn1.running_mean[:4].tolist()]
)

# 학습 대상 파라미터: 0
# bn1 기록 평균(전): ['0.003', '-0.026', '0.000', '-0.085']
# bn1 기록 평균(후): ['-0.006', '0.070', '-0.000', '0.221']
# 같은 사진의 특징이 바뀌었나? 최대 차이 2.841, 코사인 유사도 평균 0.945
# 고정한 bn1 기록 평균: ['0.003', '-0.026', '0.000', '-0.085']

# 22차시
# 문제 3
# BN 기록은 몇 개? [b10] 응용
# ResNet18에 BatchNorm2d 층은 몇 개일까요? 버퍼(기울기로 고치지 않는 기록)는 텐서 몇 개일까요? modules()와 buffers()로 세는 코드를 쓰세요.
# 힌트: BN 층 하나에 running_mean, running_var, num_batches_tracked 3개의 버퍼가 있다
bn = [m for m in 모델.modules() if isinstance(m, nn.BatchNorm2d)]
print(len(bn))  # 20
print(len(list(모델.buffers())))  # 60
print([n for n, _ in 모델.named_buffers()][:3])
# ['bn1.running_mean', 'bn1.running_var', 'bn1.num_batches_tracked']
# 설명
# • BN 층마다 버퍼가 3개씩 → 20 × 3 = 60
# • 버퍼는 parameters()에 안 나오고 requires_grad도 없다. 그래서 얼려도 train() 이면 바뀐다
# • state_dict()에는 버퍼도 함께 저장된다. 저장한 모델에 BN 기록까지 들어가는 이유
