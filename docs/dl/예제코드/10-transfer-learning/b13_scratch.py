# [2권 Chapter 10. 전이 학습: 남이 학습한 모델 빌려 쓰기 · 10.5 처음부터 학습하면 어떨까 · manuscript-vol2/chapters/10-transfer-learning.md:703]
import torch
from torchvision import models

from 전이도구 import 로더_만들기, 유로샛_불러오기, 장치_고르기, 정확도, 한_에폭_학습

장치 = 장치_고르기()
학습_사진, 학습_정답 = 유로샛_불러오기("학습", 50)
검증_사진, 검증_정답 = 유로샛_불러오기("검증", 100)
학습_로더 = 로더_만들기(학습_사진, 학습_정답, 증강=True, 섞기=True)
학습_평가_로더 = 로더_만들기(학습_사진, 학습_정답)  # 증강 없이 학습 정확도를 잴 때
검증_로더 = 로더_만들기(검증_사진, 검증_정답)

torch.manual_seed(0)
모델 = models.resnet18(weights=None, num_classes=10).to(
    장치
)  # 같은 구조, 무작위 가중치
옵티마이저 = torch.optim.Adam(모델.parameters(), lr=1e-3)
for 에폭 in range(1, 31):
    손실 = 한_에폭_학습(모델, 학습_로더, 옵티마이저, 장치)
    if 에폭 % 5 == 0:
        print(
            f"에폭 {에폭:2}: 손실 {손실:.3f}, 학습 {정확도(모델, 학습_평가_로더, 장치):.1%}, "
            f"검증 {정확도(모델, 검증_로더, 장치):.1%}"
        )


# $ uv run python docs/dl/예제코드/10-transfer-learning/b13_scratch.py
# 에폭  5: 손실 0.925, 학습 46.2%, 검증 40.8%
# 에폭 10: 손실 0.766, 학습 67.0%, 검증 59.1%
# 에폭 15: 손실 0.587, 학습 82.8%, 검증 68.3%
# 에폭 20: 손실 0.644, 학습 67.8%, 검증 57.1%
# 에폭 25: 손실 0.639, 학습 79.0%, 검증 66.5%
# 에폭 30: 손실 0.434, 학습 77.4%, 검증 63.4%


# 23차시
# 문제 1
# b13처럼 머리를 처음부터 10개로 만들고 싶어서 아래처럼 썼습니다. 어떻게 될까요? 그래서 사전학습 모델은 어떻게 머리를 바꾸나요?
# 모델 = models.resnet18(weights=models.ResNet18_Weights.DEFAULT, num_classes=10)
# 힌트: 가중치 파일 안의 fc는 1000개짜리다

# 정답: ValueError: The parameter 'num_classes' expected value 1000 but got 10 instead.
# 올바른 방법: 1000개짜리로 불러온 뒤 머리를 갈아 끼운다
# 모델 = models.resnet18(weights=models.ResNet18_Weights.DEFAULT)
# 모델.fc = nn.Linear(모델.fc.in_features, 10)

# 설명
# • 학습된 가중치는 1000개 출력 모양으로 저장돼 있어 10개짜리 설계도에 넣을 수 없다
# • num_classes=10은 weights=None(처음부터 학습)일 때만 쓴다
# • 그래서 전이 학습은 "불러오고 → 머리 바꾸기" 두 단계다
