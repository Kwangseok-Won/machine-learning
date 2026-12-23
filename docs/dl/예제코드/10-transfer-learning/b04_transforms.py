# [2권 Chapter 10. 전이 학습: 남이 학습한 모델 빌려 쓰기 · 10.2 입력 전처리 맞추기 · manuscript-vol2/chapters/10-transfer-learning.md:156]
import torch
from torchvision import datasets, models
from torchvision.transforms import v2

전처리 = models.ResNet18_Weights.DEFAULT.transforms()
print(전처리)

사진, 정답 = datasets.EuroSAT("data", download=True)[0]
print("원본:", 사진.size, 사진.mode)
x = 전처리(사진)
print("전처리 후:", tuple(x.shape), x.dtype)

# 같은 일을 7장의 v2 변환으로 풀어 쓰면
풀어쓰기 = v2.Compose(
    [
        v2.ToImage(),
        v2.Resize(256),  # 짧은 변을 256으로
        v2.CenterCrop(224),  # 가운데 224 × 224
        v2.ToDtype(torch.float32, scale=True),
        v2.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
    ]
)
print("풀어 쓴 것과 같은가:", torch.allclose(풀어쓰기(사진), x, atol=1e-5))


# **전처리(preprocessing)**는 원본 데이터를 모델이 기대하는 형식과 범위로 바꾸는 과정입니다. 이 코드에서는 사진을 ResNet이 받을 수 있는 크기·자료형·값의 분포로 변환합니다. 모델의 가중치를 학습시키는 과정은 아닙니다.

# 각 변환은 이렇게 작동합니다.

# - `ToImage()`는 사진을 torchvision 이미지 표현으로 바꿉니다.
# - `Resize(...)`는 비율을 유지하며 짧은 변을 지정한 크기로 맞춥니다.
# - `CenterCrop(224)`는 가운데를 잘라 최종 크기를 `224 × 224`로 만듭니다.
# - `ToDtype(torch.float32, scale=True)`는 픽셀을 부동소수점 값으로 바꾸고, 보통 `0~255` 범위를 `0~1`로 스케일링합니다.
# - `Normalize(...)`는 RGB 각 채널에 `(픽셀값 - 평균) / 표준편차`를 적용합니다. 예를 들어 빨강 채널 값이 `0.5`라면 `(0.5 - 0.485) / 0.229 ≈ 0.066`이 됩니다.

# 따라서 결과 텐서의 모양은 보통 `(3, 224, 224)`입니다. 이 처리는 입력을 모델의 학습 때 사용한 조건에 맞추려는 것이므로, 전이 학습이나 추론 때 **해당 가중치에 맞는 전처리를 그대로 쓰는 것**이 중요합니다. torchvision은 이를 위해 `weights.DEFAULT.transforms()`를 제공합니다. ResNet 가중치 문서도 이미지 크기 조정과 정규화 같은 입력 조건을 제시합니다. <citation src="1,4"></citation>

# **코드에서 한 가지 확인할 점:** `Resize(256)`이 `weights.DEFAULT.transforms()`와 정확히 같은지는 torchvision 버전과 기본 가중치에 따라 달라질 수 있습니다. 현재 torchvision의 ResNet-18 `DEFAULT`는 `IMAGENET1K_V2`이며, 이 가중치의 변환은 짧은 변을 `232`로 조정한 뒤 `224`로 자릅니다. 그래서 이 설정에서는 `Resize(256)`을 쓴 `풀어쓰기`와 `전처리`가 같지 않아 `allclose`가 실패할 수 있습니다. 직접 풀어 쓸 때는 먼저 `print(전처리)` 결과를 확인하고, 거기에 표시된 크기·보간 방식·정규화 설정을 그대로 맞추세요. <citation src="1,6"></citation>
