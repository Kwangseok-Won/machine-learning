# [2권 Chapter 10. 전이 학습: 남이 학습한 모델 빌려 쓰기 · 10.1 사전학습 모델 불러오기 · manuscript-vol2/chapters/10-transfer-learning.md:33]
import torch
from torchvision import models

weights = models.ResNet18_Weights.DEFAULT  # ImageNet으로 미리 학습한 가중치
model = models.resnet18(weights=weights)  # 처음 한 번은 약 45MB를 내려받는다
model = models.resnet18(weights=weights).half()
print(weights)

개수 = sum(p.numel() for p in model.parameters())
바이트 = sum(p.numel() * p.element_size() for p in model.parameters())
print(f"파라미터 {개수:,}개, float32로 {바이트 / 1024**2:.1f}MB")
print(
    f"모델 카드에 적힌 개수 {weights.meta['num_params']:,}개, 파일 {weights.meta['_file_size']}MB"
)
print(
    "ImageNet 검증 데이터 정확도(top-1):",
    weights.meta["_metrics"]["ImageNet-1K"]["acc@1"],
    "%",
)
범주 = weights.meta["categories"]
print(f"알아보는 범주 {len(범주)}가지:", 범주[:3], "...", 범주[-2:])


# 파라미터 11,689,512개, float32로 44.6MB
# 모델 카드에 적힌 개수 11,689,512개, 파일 44.661MB


# b01의 모델을 모델.half()로 바꾼 뒤 바이트를 다시 계산하면 몇 MB가 될까요? element_size()가 무엇을 돌려주는지 생각해 보세요.
# 모델 = models.resnet18(weights=None).half()
# 힌트: float32 = 4바이트, float16 = 2바이트
# 모델을 half()로 바꾸면 element_size()가 2바이트가 되므로 바이트 수가 절반이 된다.
# 따라서 float16으로 바꾸면 약 22.3MB가 된다.
