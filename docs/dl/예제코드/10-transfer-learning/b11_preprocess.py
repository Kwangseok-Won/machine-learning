# [2권 Chapter 10. 전이 학습: 남이 학습한 모델 빌려 쓰기 · 10.4 특징 추출: 눈은 빌리고 판단만 새로 · manuscript-vol2/chapters/10-transfer-learning.md:596]

# 여기서 **“scale 빼먹기”**는 픽셀을 `0~255`에서 `0~1`로 바꾸지 않은 채, ImageNet 평균·표준편차로 정규화하는 실수입니다. `torch.float32`로 **자료형만** 바꾸는 것과 `scale=True`로 **값의 크기까지** 바꾸는 것은 별개예요. `ToDtype(..., scale=True)`는 이미지의 실제 최솟값·최댓값을 조사해 매번 맞추는 min-max 정규화가 아니라, 자료형에 맞는 픽셀 범위를 변환합니다. 그래서 `uint8` 이미지라면 `0~255` 값이 `0~1` 범위로 바뀝니다. <citation src="10"></citation>

# 이미지넷 기준 변환은 각 채널마다 다음 계산을 합니다.

# \[
# y_c = \frac{x_c-\mu_c}{\sigma_c}
# \]

# 이때 \(x_c\)는 **먼저 `0~1`로 스케일된 픽셀값**이어야 합니다. 코드의 정상적인 순서는 다음과 같습니다.

# ```text
# uint8 픽셀 0~255
# → float32로 변환하면서 0~1로 스케일
# → ImageNet 평균을 빼고 표준편차로 나눔
# ```

# 코드의 두 변환을 비교하면 차이가 분명해집니다.

# | 방법 | `Normalize`에 들어가는 값 | 계산의 의미 |
# |---|---:|---|
# | ImageNet 기준 정규화 | `0~1` | `(x / 255 - 평균) / 표준편차` |
# | 정규화 빼먹기(0~1) | `0~1` | `x / 255`만 적용 |
# | scale 빼먹기(0~255) | `0~255` | `(x - 평균) / 표준편차` |

# 예를 들어 빨강 채널 픽셀값이 `128`이라면, 정상 경로에서는 `(128 / 255 - 0.485) / 0.229 ≈ 0.074`입니다. 그런데 `scale`을 빼먹으면 `(128 - 0.485) / 0.229 ≈ 558`이 됩니다. 모델이 기대하는 값과 수천 배 차이가 날 수 있는 입력이 되는 거죠.

# 코드에서 문제를 만드는 부분은 여기입니다.

# ```python
# v2.ToDtype(torch.float32)  # scale=False가 기본값
# ```

# `scale`을 지정하지 않으면 기본값은 `False`이므로, `uint8` 픽셀을 `float32`로 바꾸되 숫자 자체는 대체로 그대로 둡니다. 즉 `128`이 `0.502`가 아니라 `128.0`이 됩니다. 그다음 `Normalize`가 실행되니 위의 큰 값이 만들어집니다. 올바르게 하려면 `scale=True`를 주면 됩니다. <citation src="10"></citation>

# ```python
# "정상적인 ImageNet 전처리": v2.Compose([
#     v2.Resize(112),
#     v2.ToDtype(torch.float32, scale=True),
#     v2.Normalize(
#         mean=[0.485, 0.456, 0.406],
#         std=[0.229, 0.224, 0.225],
#     ),
# ])
# ```

# 반면 `"정규화 빼먹기(0~1)"`는 `Normalize`는 안 하지만 스케일링은 합니다. 그래서 값이 대략 `0~1`로 유지됩니다. 이 또한 ImageNet 가중치가 기대하는 정규화 입력과 다르지만, `"scale 빼먹기(0~255)"`처럼 픽셀값을 수백 배 키우는 실수와는 다른 경우입니다.

# ResNet의 사전학습된 몸통은 ImageNet 전처리를 거친 입력에 맞춰져 있습니다. `0~255` 값이 정규화 통계에 들어가면 앞단의 합성곱 출력과 이후 층의 활성화가 크게 달라져, 사전학습된 특징을 제대로 활용하기 어려워집니다. 따라서 이 실수는 정확도를 크게 떨어뜨릴 수 있지만, 정확도가 얼마나 떨어질지는 데이터와 학습 설정에 따라 달라집니다.

# 확인할 때는 원본 자료형과 변환 전후의 값 범위를 출력해 보세요.

# ```python
# print(학습_사진.dtype, 학습_사진.min().item(), 학습_사진.max().item())

# 변환 = v2.Compose([
#     v2.Resize(112),
#     v2.ToDtype(torch.float32, scale=True),
#     v2.Normalize(
#         mean=[0.485, 0.456, 0.406],
#         std=[0.229, 0.224, 0.225],
#     ),
# ])
# x = 변환(학습_사진[:2])
# print(x.dtype, x.min().item(), x.max().item())
# ```

# `학습_사진`이 `uint8`이고 원본 값 범위가 `0~255`라면, `ToDtype(torch.float32)`만 거친 결과는 여전히 `0~255` 부근이고, `scale=True`를 거치면 정규화 직전 값이 `0~1` 범위가 됩니다. float 입력 데이터라면 이미 어떤 범위인지 먼저 확인하세요. float에서 `scale=True`가 `0~255` 값을 알아서 `0~1`로 바꿔 주리라고 기대하면 안 됩니다.


import torch
from torch import nn
from torch.utils.data import DataLoader, TensorDataset
from torchvision import models
from torchvision.transforms import v2

from 전이도구 import 유로샛_불러오기, 장치_고르기, 머리_학습, 특징_뽑기

장치 = 장치_고르기()
몸통 = models.resnet18(weights=models.ResNet18_Weights.DEFAULT)
몸통.fc = nn.Identity()
몸통.to(장치)
학습_사진, 학습_정답 = 유로샛_불러오기("학습", 50)
검증_사진, 검증_정답 = 유로샛_불러오기("검증", 100)

# 우리 데이터(학습 사진)에서 직접 구한 채널별 평균·표준편차
실수 = 학습_사진.float() / 255
우리_평균, 우리_표준편차 = (
    실수.mean(dim=(0, 2, 3)).tolist(),
    실수.std(dim=(0, 2, 3)).tolist(),
)
print(
    "우리 데이터 평균:",
    [f"{v:.3f}" for v in 우리_평균],
    "표준편차:",
    [f"{v:.3f}" for v in 우리_표준편차],
)

크기_맞추기 = [v2.Resize(112), v2.ToDtype(torch.float32, scale=True)]
mean = [0.485, 0.456, 0.406]
std = [0.229, 0.224, 0.225]
방법들 = {
    "ImageNet 기준 정규화": v2.Compose(크기_맞추기 + [v2.Normalize(mean, std)]),
    "우리 데이터 기준 정규화": v2.Compose(
        크기_맞추기 + [v2.Normalize(우리_평균, 우리_표준편차)]
    ),
    "정규화 빼먹기(0~1)": v2.Compose(크기_맞추기),
    "scale 빼먹기(0~255)": v2.Compose(
        [
            v2.Resize(112),
            v2.ToDtype(torch.float32),
            v2.Normalize(mean, std),
        ]
    ),
}


def loader(사진: torch.Tensor, 정답: torch.Tensor, 변환: v2.Compose) -> DataLoader:
    return DataLoader(
        TensorDataset(변환(사진), 정답), batch_size=64
    )  # 묶음 전체를 한 번에 변환


for 이름, 변환 in 방법들.items():
    학습_특징, _ = 특징_뽑기(몸통, loader(학습_사진, 학습_정답, 변환), 장치)
    valid_feature, _ = 특징_뽑기(몸통, loader(검증_사진, 검증_정답, 변환), 장치)
    머리 = 머리_학습(학습_특징, 학습_정답)
    with torch.no_grad():
        정확도 = (머리(valid_feature).argmax(1) == 검증_정답).float().mean()
    print(f"검증 정확도 {정확도:6.1%}  {이름}")


# 우리 데이터 평균: ['0.341', '0.379', '0.406'] 표준편차: ['0.197', '0.132', '0.113']
# 검증 정확도  87.0%  ImageNet 기준 정규화
# 검증 정확도  84.4%  우리 데이터 기준 정규화
# 검증 정확도  80.1%  정규화 빼먹기(0~1)
# 검증 정확도  43.0%  scale 빼먹기(0~255)


# 22차시
# 문제 4
# 빨강 채널 값이 255(가장 밝음)인 픽셀이 있습니다. ImageNet 정규화(평균 0.485, 표준편차 0.229)를 거치면 얼마가 될까요?
# ① scale=True일 때
# ② scale을 빼먹었을 때
# 힌트: 정규화 = (값 − 평균) / 표준편차

# ① scale=True: 255 → 1.0
# (1.0 - 0.485) / 0.229 = 2.25
# ② scale 없음: 255 그대로
# (255 - 0.485) / 0.229 = 1111.4

# 설명
# • 몸통은 대략 −2 ~ +2.6 범위의 입력만 보고 배웠다
# • 500배 큰 값이 들어가니 특징이 엉망 → 43.1%
# • 오류 메시지가 없으니, 전처리 뒤 x.mean(), x.std(), x.max()를 출력해 범위를 확인하자
