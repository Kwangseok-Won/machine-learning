# [2권 Chapter 10. 전이 학습: 남이 학습한 모델 빌려 쓰기 · 10.9 실습: 데이터가 적을수록 전이 학습이 빛난다 · manuscript-vol2/chapters/10-transfer-learning.md:1259]
import torch
from torch import nn
from torchvision import models

from 전이도구 import 로더_만들기, 유로샛_불러오기, 장치_고르기, 정확도, 한_에폭_학습

이름 = [
    "경작지",
    "숲",
    "초지",
    "고속도로",
    "산업지역",
    "목초지",
    "과수원",
    "주거지",
    "강",
    "바다·호수",
]
device = 장치_고르기()
학습_사진, 학습_정답 = 유로샛_불러오기("학습", 100)
시험_사진, 시험_정답 = 유로샛_불러오기("시험", 100)  # 여기서 처음이자 마지막으로 쓴다
train_loader = 로더_만들기(학습_사진, 학습_정답, 증강=True, 섞기=True)

torch.manual_seed(0)
model = models.resnet18(weights=models.ResNet18_Weights.DEFAULT)
model.fc = nn.Linear(512, 10)
model.to(device)
body_params = [p for n, p in model.named_parameters() if not n.startswith("fc.")]
optimizer = torch.optim.Adam(
    [
        {"params": body_params, "lr": 1e-4},
        {"params": model.fc.parameters(), "lr": 1e-3},
    ]
)
for _ in range(4):  # 1,000장 ÷ 64 = 16배치 × 4에폭 = 64번 고치기
    한_에폭_학습(model, train_loader, optimizer, device)
print(f"시험 정확도 {정확도(model, 로더_만들기(시험_사진, 시험_정답), device):.1%}")

# 클래스별 정확도와 헷갈린 짝(6장 6.11절과 같은 방법)
model.eval()
with torch.no_grad():
    pred = torch.cat(
        [
            model(x.to(device)).argmax(1).cpu()
            for x, _ in 로더_만들기(시험_사진, 시험_정답)
        ]
    )
for k in range(10):
    print(
        f"{이름[k]:5} {(pred[시험_정답 == k] == k).float().mean():5.0%}",
        end="  " if k % 5 != 4 else "\n",
    )
혼동 = torch.bincount(시험_정답 * 10 + pred, minlength=100).reshape(
    10, 10
)  # (정답, 예측) 칸마다 개수
혼동.fill_diagonal_(0)

print(
    f"혼동.flatten().topk(3).indices: {혼동.flatten().topk(3).indices}"
)  # tensor([21, 62, 26])

for 위치 in 혼동.flatten().topk(3).indices.tolist():
    정답, 답 = divmod(위치, 10)
    print(f"정답 {이름[정답]} → 예측 {이름[답]}: {혼동[정답, 답]}번")


# $ uv run python docs/dl/예제코드/10-transfer-learning/b22_final.py
# 시험 정확도 92.1%
# 경작지     87%  숲       97%  초지      86%  고속도로    93%  산업지역    99%
# 목초지     91%  과수원     89%  주거지     94%  강       91%  바다·호수   94%
# 정답 초지 → 예측 숲: 7번
# 정답 과수원 → 예측 초지: 6번
# 정답 초지 → 예측 과수원: 5번


# 25차시
# 문제 3
# 혼동.flatten().topk(3).indices가 [21, 62, 26]을 돌려줬습니다. 각각 (정답, 예측)은? 클래스 이름으로 읽으세요. (0 경작지 · 1 숲 · 2초지 · 6 과수원)
# 힌트: divmod(번호, 10) = (번호 // 10, 번호 % 10)
# 정답:
# divmod(21, 10) = 21 → (2, 1) → 정답 초지 → 예측 숲
# divmod(62, 10) = 62 → (6, 2) → 정답 과수원 → 예측 초지
# divmod(26, 10) = 26 → (2, 6) → 정답 초지 → 예측 과수원
# 설명
# • b22 출력의 헷갈린 짝 세 개와 같다
# • 만들 때 정답 × 10 + 예측으로 번호를 붙였으니 10으로 나눈 몫이 정답, 나머지가 예측
# • 4장 bincount, 9장 혼동 행렬과 같은 아이디어

# 문제 4
# b22 끝에, 클래스별 정확도가 가장 낮은 두 클래스의 이름과 정확도를 출력하는 코드를 추가하세요.
# 힌트: topk(2, largest=False)
클래스별 = torch.stack([(pred[시험_정답 == k] == k).float().mean() for k in range(10)])
값들, 번호들 = 클래스별.topk(2, largest=False)
for v, k in zip(값들, 번호들):
    print(이름[k], f"{v:.0%}")
# 설명
# • largest=False면 작은 것부터 k개
# • 헷갈린 짝(초지↔숲·과수원)과 같은 클래스가 나온다 → 데이터를 직접 들여다볼 곳
# • 개선 아이디어: 입력 크기 키우기(b12), 그 클래스 사진 더 모으기. 효과는 검증으로 확인
