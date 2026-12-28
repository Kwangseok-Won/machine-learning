# [2권 Chapter 9. CNN과 이미지 분류: 돋보기를 옮기며 무늬 찾기 · 9.6 그림을 밀어도 알아볼까요? · manuscript-vol2/chapters/09-cnn.md:647]
import torch

from 옷도구 import 옷CNN, 시험_데이터, 오른쪽으로_밀기, 의류분류기

X, y = 시험_데이터()
print("밀기(칸)" + "".join(f"{칸:>8}" for 칸 in range(5)))


def push_down(x: torch.Tensor, 칸: int) -> torch.Tensor:
    """사진 묶음을 아래로 칸만큼 옮기고 빈자리는 0으로 채운다."""
    pushed = torch.zeros_like(x)
    pushed[..., 칸:, :] = x[..., : x.shape[-2] - 칸, :]
    return pushed


for 별명, model, weight_file in [
    ("MLP", 의류분류기(), "fashion_mlp.pt"),
    ("CNN", 옷CNN(), "fashion_cnn.pt"),
]:
    model.load_state_dict(torch.load(weight_file, weights_only=True))
    model.eval()
    with torch.no_grad():
        정확도_오른쪽 = [
            (model(오른쪽으로_밀기(X, 칸)).argmax(dim=1) == y).float().mean().item()
            for 칸 in range(5)
        ]
        정확도_아래 = [
            (model(push_down(X, 칸)).argmax(dim=1) == y).float().mean().item()
            for 칸 in range(5)
        ]
    print(f"{별명:7} (오른쪽으로)" + "".join(f"{a:>8.1%}" for a in 정확도_오른쪽))
    print(f"{별명:7} (아래로)" + "".join(f"{a:>8.1%}" for a in 정확도_아래))
    print()  # 줄 바꿈 추가
