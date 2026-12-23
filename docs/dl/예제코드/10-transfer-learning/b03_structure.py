# [2권 Chapter 10. 전이 학습: 남이 학습한 모델 빌려 쓰기 · 10.1 사전학습 모델 불러오기 · manuscript-vol2/chapters/10-transfer-learning.md:111]
import torch
from torchvision import models

model = models.resnet18(weights=None)  # 구조만 볼 때는 가중치를 받지 않아도 된다
x = torch.zeros(1, 3, 224, 224)  # 사진 1장, 3색, 224 × 224

x = torch.zeros(1, 3, 160, 160)  # 사진 1장, 3색, 160 × 160
for name, module in model.named_children():
    if name == "fc":
        x = torch.flatten(x, 1)  # resnet18의 forward가 fc 바로 앞에서 하는 일
    x = module(x)
    count = sum(p.numel() for p in module.parameters())
    print(f"{name:8} {type(module).__name__:17} {count:>10,}개 → {tuple(x.shape)}")
print(model.fc)

# 몸통 (backbone)
# conv1    Conv2d                 9,408개 → (1, 64, 112, 112)
# bn1      BatchNorm2d              128개 → (1, 64, 112, 112)
# relu     ReLU                       0개 → (1, 64, 112, 112)
# maxpool  MaxPool2d                  0개 → (1, 64, 56, 56)
# layer1   Sequential           147,968개 → (1, 64, 56, 56)
# layer2   Sequential           525,568개 → (1, 128, 28, 28)
# layer3   Sequential         2,099,712개 → (1, 256, 14, 14)
# layer4   Sequential         8,393,728개 → (1, 512, 7, 7)
# avgpool  AdaptiveAvgPool2d          0개 → (1, 512, 1, 1)
# 여기까지 몸통

# fc       Linear               513,000개 → (1, 1000)  # 머리 (head)
# Linear(in_features=512, out_features=1000, bias=True)


# 160 × 160 입력 시 각 층의 출력 모양
# 합성곱 몸통은 크기를 1/32로 줄인다: 224 → 7, 160 → 5
# conv1    Conv2d                 9,408개 → (1, 64, 80, 80)
# bn1      BatchNorm2d              128개 → (1, 64, 80, 80)
# relu     ReLU                       0개 → (1, 64, 80, 80)
# maxpool  MaxPool2d                  0개 → (1, 64, 40, 40)
# layer1   Sequential           147,968개 → (1, 64, 40, 40)
# layer2   Sequential           525,568개 → (1, 128, 20, 20)
# 채널 수는 그대로 유지된다: 64 → 128 → 256 → 512
# 공간 해상도는 절반씩 줄어든다: 160 → 80 → 40 → 20 → 10 → 5
# layer3   Sequential         2,099,712개 → (1, 256, 10, 10)  # 160 / 2^4 = 10
# layer4   Sequential         8,393,728개 → (1, 512, 5, 5)  # 160 / 2^5 = 5
# avgpool  AdaptiveAvgPool2d          0개 → (1, 512, 1, 1)
# fc       Linear               513,000개 → (1, 1000)
# Linear(in_features=512, out_features=1000, bias=True)


# 머리를 3클래스로 [b03] 기본
# 사과·배·귤 3가지를 구분하려고 모델.fc = nn.Linear(512, 3)으로 바꿨습니다. 새 머리의 파라미터 수와 모델 전체 파라미터 수는?
# 힌트: 원래 전체 11_689_512 = 몸통 11_176_512 + 머리 513_000
# 새 머리의 파라미터 수: 512 * 3 + 3 = 1_539
# 새 전체 파라미터 수: 11_176_512 + 1_539 = 11_178_051  # 512 * 3 + 3 = 1_539
