# [2권 Chapter 10. 전이 학습: 남이 학습한 모델 빌려 쓰기 · 10.6 미세조정: 몸통까지 조금씩 고치기 · manuscript-vol2/chapters/10-transfer-learning.md:800]
import torch
from torch import nn
from torchvision import models

from 전이도구 import 로더_만들기, 유로샛_불러오기, 장치_고르기, 정확도, 한_에폭_학습

모델 = models.resnet18(weights=models.ResNet18_Weights.DEFAULT)
모델.fc = nn.Linear(512, 10)

# 몸통과 머리를 나눠 학습률을 따로 준다
몸통_파라미터 = [
    p for 이름, p in 모델.named_parameters() if not 이름.startswith(("fc.", "layer4."))
]
옵티마이저 = torch.optim.Adam(
    [
        {"params": 몸통_파라미터, "lr": 1e-4},  # 이미 잘 배운 부분은 조심스럽게
        {"params": 모델.layer4.parameters(), "lr": 5e-4},  # layer4는 조금 더 크게
        {"params": 모델.fc.parameters(), "lr": 1e-3},  # 처음 배우는 머리는 크게
    ]
)
for i, 그룹 in enumerate(옵티마이저.param_groups):
    개수 = sum(p.numel() for p in 그룹["params"])
    print(
        f"그룹 {i}: 텐서 {len(그룹['params'])}개, 파라미터 {개수:,}개, lr={그룹['lr']:g}"
    )

# 같은 조건에서 "전부 1e-4"와 비교한다
장치 = 장치_고르기()
학습_사진, 학습_정답 = 유로샛_불러오기("학습", 50)
검증_사진, 검증_정답 = 유로샛_불러오기("검증", 100)
학습_로더 = 로더_만들기(학습_사진, 학습_정답, 증강=True, 섞기=True)
검증_로더 = 로더_만들기(검증_사진, 검증_정답)

for 방법 in ["전부 1e-4", "몸통 1e-4 + layer4 5e-4 + 머리 1e-3"]:
    torch.manual_seed(0)
    모델 = models.resnet18(weights=models.ResNet18_Weights.DEFAULT)
    모델.fc = nn.Linear(512, 10)
    모델.to(장치)
    if 방법 == "전부 1e-4":
        옵티마이저 = torch.optim.Adam(모델.parameters(), lr=1e-4)
    else:
        몸통_파라미터 = [
            p
            for 이름, p in 모델.named_parameters()
            if not 이름.startswith(("fc.", "layer4."))
        ]
        layer4_파라미터 = [
            p for 이름, p in 모델.named_parameters() if 이름.startswith("layer4.")
        ]
        옵티마이저 = torch.optim.Adam(
            [
                {"params": 몸통_파라미터, "lr": 1e-4},  # 45개
                {"params": layer4_파라미터, "lr": 5e-4},  # 15개 | 8,393,728개
                {"params": 모델.fc.parameters(), "lr": 1e-3},  # 2개 | 5,130개
            ]
        )
    기록 = []
    for 에폭 in range(8):
        한_에폭_학습(모델, 학습_로더, 옵티마이저, 장치)
        기록.append(정확도(모델, 검증_로더, 장치))
    print(f"{방법}: 에폭별 검증 정확도", " ".join(f"{a:.1%}" for a in 기록))


# $ uv run python docs/dl/예제코드/10-transfer-learning/b15_param_groups.py
# 그룹 0: 텐서 60개, 파라미터 11,176,512개, lr=0.0001
# 그룹 1: 텐서 2개, 파라미터 5,130개, lr=0.001
# 전부 1e-4: 에폭별 검증 정확도 61.4% 83.4% 89.1% 91.0% 92.1% 92.5% 92.4% 92.6%
# 몸통 1e-4 + 머리 1e-3: 에폭별 검증 정확도 66.7% 84.6% 87.4% 90.5% 91.5% 92.9% 93.7% 93.7%

# 23차시
# 문제 2
# 몸통을 둘로 나눠 layer4만 5e-4로 조금 더 크게 고치려 합니다. 나머지 몸통 1e-4, layer4 5e-4, 머리 1e-3의 세 그룹을 만드세요.
# 그룹마다 텐서 수와 파라미터 수를 예상하세요.
# 힌트: startswith에 튜플을 넣으면 여러 접두어를 한 번에 확인

# 그룹 0: 텐서 45개, 파라미터 2,782,784개, lr=0.0001
# 그룹 1: 텐서 15개, 파라미터 8,393,728개, lr=0.0005
# 그룹 2: 텐서 2개, 파라미터 5,130개, lr=0.001
# 전부 1e-4: 에폭별 검증 정확도 61.4% 83.4% 89.1% 91.0% 92.1% 92.5% 92.4% 92.6%
# 몸통 1e-4 + layer4 5e-4 + 머리 1e-3: 에폭별 검증 정확도 83.6% 87.6% 90.3% 91.3% 91.8% 91.0% 92.0% 91.5%
