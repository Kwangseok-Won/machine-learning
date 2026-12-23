"""What the file of b26_train_save.py holds: names, shapes and numbers."""
import torch

state = torch.load("swingup_policy.pt", weights_only=True)
print(type(state).__name__, "with", len(state), "names")
for name, tensor in state.items():
    print(f"{name:24s} {str(tuple(tensor.shape)):9s} {tensor.numel():6,d}")
total = sum(tensor.numel() for tensor in state.values())
print(f"{'together':34s} {total:6,d} numbers of type {tensor.dtype}")
