# [2권 Chapter 10. 전이 학습: 남이 학습한 모델 빌려 쓰기 · 10.3 이 장의 데이터: EuroSAT 위성 사진 · manuscript-vol2/chapters/10-transfer-learning.md:238]
import torch
from torchvision import datasets
from torchvision.transforms import v2

원본 = datasets.EuroSAT("data", download=True)  # 처음 한 번은 약 90MB를 내려받는다
정답들 = torch.tensor(원본.targets)
print(f"사진 {len(원본):,}장, 크기 {원본[0][0].size}")
for k, (이름, 개수) in enumerate(zip(원본.classes, torch.bincount(정답들).tolist())):
    # 클래스마다 앞 100장의 평균 색(0~255)
    번호 = (정답들 == k).nonzero().flatten()[:100].tolist()
    평균색 = (
        torch.stack([v2.functional.pil_to_tensor(원본[i][0]) for i in 번호])
        .float()
        .mean(dim=(0, 2, 3))
    )
    print(f"{k} {이름:20} {개수:,}장  평균 색 R·G·B = {평균색.round().int().tolist()}")


# 사진 27,000장, 크기 (64, 64)
# 0 AnnualCrop           3,000장  평균 색 R·G·B = [127, 119, 117]
# 1 Forest               3,000장  평균 색 R·G·B = [39, 64, 76]
# 2 HerbaceousVegetation 3,000장  평균 색 R·G·B = [100, 99, 104]
# 3 Highway              2,500장  평균 색 R·G·B = [89, 97, 103]
# 4 Industrial           2,500장  평균 색 R·G·B = [127, 129, 137]
# 5 Pasture              2,000장  평균 색 R·G·B = [62, 87, 92]
# 6 PermanentCrop        2,500장  평균 색 R·G·B = [118, 114, 113]
# 7 Residential          3,000장  평균 색 R·G·B = [95, 101, 110]
# 8 River                2,500장  평균 색 R·G·B = [66, 87, 97]
# 9 SeaLake              3,000장  평균 색 R·G·B = [45, 69, 86]
