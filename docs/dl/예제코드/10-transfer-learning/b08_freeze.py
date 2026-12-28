# [2권 Chapter 10. 전이 학습: 남이 학습한 모델 빌려 쓰기 · 10.4 특징 추출: 눈은 빌리고 판단만 새로 · manuscript-vol2/chapters/10-transfer-learning.md:435]
import torch
from torch import nn
from torchvision import models

model = models.resnet18(weights=models.ResNet18_Weights.DEFAULT)

# model.fc = nn.Linear(model.fc.in_features, 10)
for p in model.parameters():
    p.requires_grad_(False)  # 몸통 전체를 얼린다(6장 6.4절)
model.fc = nn.Linear(model.fc.in_features, 10)  # 새로 만든 층은 얼어 있지 않다


전체 = sum(p.numel() for p in model.parameters())
learning_target = sum(p.numel() for p in model.parameters() if p.requires_grad)
print(
    f"전체 {전체:,}개 중 학습 대상 {learning_target:,}개 ({learning_target / 전체:.3%})"
)
print(
    "학습 대상 이름:",
    [module for module, p in model.named_parameters() if p.requires_grad],
)

# 가짜 배치로 한 번 거꾸로 계산해 보면 기울기가 어디에 생길까?
x = torch.randn(4, 3, 112, 112)
nn.functional.cross_entropy(model(x), torch.tensor([0, 1, 2, 3])).backward()
print("conv1.weight.grad:", model.conv1.weight.grad)
print("fc.weight.grad 모양:", tuple(model.fc.weight.grad.shape))

# 옵티마이저에는 학습 대상만 넘긴다
optimizer = torch.optim.Adam(model.fc.parameters(), lr=1e-3)
print("옵티마이저가 맡은 텐서 수:", len(optimizer.param_groups[0]["params"]))


# 전체 11,181,642개 중 학습 대상 5,130개 (0.046%)
# 학습 대상 이름: ['fc.weight', 'fc.bias']
# conv1.weight.grad: None
# fc.weight.grad 모양: (10, 512)
# 옵티마이저가 맡은 텐서 수: 2

# 22차시
# 문제 1
# b08에서 순서를 바꿔, 먼저 모델.fc = nn.Linear(512, 10)으로 바꾸고 그다음 모든 파라미터를 얼렸습니다. 학습 대상 수는? backward()를 하면 어떻게 될까요?
# 모델.fc = nn.Linear(모델.fc.in_features, 10) for p in 모델.parameters(): p.requires_grad_(False)
# 힌트: 새 머리도 모델.parameters() 안에 들어 있다

# 정답: 오류 발생 -> RuntimeError: element 0 of tensors does not require grad and does not have a grad_fn
# 전체 11,181,642개 중 학습 대상 0개 (0.000%)
# 학습 대상 이름: []

# 학습 대상 수는 0이 된다. backward()를 해도 모든 기울기는 None이다.
# 따라서 전이 학습에서는 얼릴 파라미터를 결정할 때 순서가 중요하다. 먼저 새로 만든 층을 추가한 뒤 전체를 얼리면 새 층도 얼려진다.
# 따라서 새로 만든 층을 학습시키고 싶다면, 먼저 전체를 얼린 뒤 새 층을 추가해야 한다

# 문제 2
# b08처럼 전부 얼리고 머리를 바꾼 뒤, layer4만 다시 학습 대상으로 만들고 싶습니다. 코드 한 줄을 추가하고, 학습 대상 수를 예상하세요.
# 힌트: b03 출력: layer4 8,393,728개, 새 머리 5,130개
