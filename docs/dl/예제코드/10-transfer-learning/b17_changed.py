# [2권 Chapter 10. 전이 학습: 남이 학습한 모델 빌려 쓰기 · 10.6 미세조정: 몸통까지 조금씩 고치기 · manuscript-vol2/chapters/10-transfer-learning.md:920]
import copy

import torch
from torch import nn
from torchvision import models

from 전이도구 import 로더_만들기, 유로샛_불러오기, 장치_고르기, 정확도, 한_에폭_학습

device = 장치_고르기()
학습_사진, 학습_정답 = 유로샛_불러오기("학습", 50)
검증_사진, 검증_정답 = 유로샛_불러오기("검증", 100)
train_loader = 로더_만들기(학습_사진, 학습_정답, 증강=True, 섞기=True)

torch.manual_seed(0)
model = models.resnet18(weights=models.ResNet18_Weights.DEFAULT)
model.fc = nn.Linear(512, 10)
copied_model = copy.deepcopy(model.state_dict())  # 미세조정 전 가중치를 복사해 둔다
model.to(device)
optimizer = torch.optim.Adam(model.parameters(), lr=1e-4)
for _ in range(8):
    한_에폭_학습(model, train_loader, optimizer, device)
print(f"검증 정확도 {정확도(model, 로더_만들기(검증_사진, 검증_정답), device):.1%}")

# 부분마다 가중치가 처음(copied_model)보다 몇 % 바뀌었나: ‖나중 - copied_model‖ / ‖copied_model‖
나중 = {k: v.cpu() for k, v in model.state_dict().items()}
for module in ["conv1", "layer1", "layer2", "layer3", "layer4"]:
    names = [
        k for k in copied_model if k.startswith(module + ".") and k.endswith("weight")
    ]
    before = torch.cat([copied_model[k].flatten() for k in names])
    after = torch.cat([나중[k].flatten() for k in names])
    print(f"{module:7} 변화율 {(after - before).norm() / before.norm():.2%}")


# $ uv run python docs/dl/예제코드/10-transfer-learning/b17_changed.py
# 검증 정확도 92.6%
# conv1   변화율 0.54%
# layer1  변화율 1.55%
# layer2  변화율 2.22%
# layer3  변화율 3.37%
# layer4  변화율 4.41%


# 23차시
# 문제 4
# 어떤 층의 가중치가 미세조정 전 [3, 4]에서 후 [3, 5]로 바뀌었습니다. b17의 변화율 (후 − 전).norm() / 전.norm()은 몇 %일까요?
# 힌트: norm = 원소 제곱합의 루트 (Euclidean norm)

# 전의 가중치 벡터: [3, 4]
# 후의 가중치 벡터: [3, 5]
# 변화율 = ‖[3, 5] - [3, 4]‖ / ‖[3, 4]‖
# = ‖[0, 1]‖ / ‖[3, 4]‖
# = √(0^2 + 1^2) / √(3^2 + 4^2)
# = 1 / 5 = 0.2 = 20%
