# [2권 Chapter 4. 텐서: 숫자를 담는 그릇 · 4.8 장치: CPU와 GPU 사이 옮기기 · manuscript-vol2/chapters/04-tensors.md:1034]
import torch


def get_device() -> torch.device:
    """쓸 수 있는 가장 빠른 장치를 고른다."""
    device = torch.accelerator.current_accelerator(check_available=True)
    return device if device is not None else torch.device("cpu")


device = get_device()
print(
    "PyTorch:",
    torch.__version__,
    "/ device:",
    device,
    "/ CUDA build:",
    torch.version.cuda,
    "/ ROCm build:",
    torch.version.hip,
)

x = torch.ones(3)  # 처음에는 CPU에서 만들어진다
print(x.device)
y = x.to(device)  # 장치로 옮기기 (새 텐서를 돌려준다)
print(y.device)
z = torch.ones(3, device=device)  # 처음부터 그 장치에 만들기
print((y + z).cpu())  # 결과를 다시 CPU로
