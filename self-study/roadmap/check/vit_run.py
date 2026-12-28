"""ViT built in PyTorch: parameters, patches by a matrix and by a convolution, the order of the patches (needs torch).

    python check/vit_run.py > check/vit_runs.txt
"""
import torch
import torch.nn as nn

SIZES = {"B/16": (16, 768, 12, 12), "L/16": (16, 1024, 24, 16), "H/14": (14, 1280, 32, 16)}    # patch, width, blocks, heads


class ViT(nn.Module):
    def __init__(self, patch: int, width: int, blocks: int, heads: int) -> None:
        super().__init__()
        self.patches = nn.Conv2d(3, width, patch, patch)
        self.summary = nn.Parameter(torch.randn(1, 1, width))
        self.position = nn.Parameter(torch.randn(1, (224 // patch) ** 2 + 1, width))
        layer = nn.TransformerEncoderLayer(width, heads, 4 * width, 0.0, "gelu", batch_first=True, norm_first=True)
        self.blocks = nn.TransformerEncoder(layer, blocks, enable_nested_tensor=False)
        self.norm, self.head = nn.LayerNorm(width), nn.Linear(width, 1000)

    def tokens(self, x: torch.Tensor) -> torch.Tensor:
        return self.patches(x).flatten(2).transpose(1, 2)

    def forward(self, tokens: torch.Tensor, position: bool = True) -> torch.Tensor:
        z = torch.cat([self.summary.expand(len(tokens), -1, -1), tokens], dim=1)
        return self.norm(self.blocks(z + self.position if position else z))[:, 0]


def count(module: nn.Module) -> int:
    return sum(p.numel() for p in module.parameters())


print("torch", torch.__version__)
for name, size in SIZES.items():
    with torch.device("meta"):
        model = ViT(*size)
    print("size", name, count(model), count(model.patches), model.position.numel(), count(model.blocks.layers[0]))

torch.manual_seed(0)
model = ViT(16, 768, 2, 12).eval()                       # two blocks are enough for the question of order
photo = torch.randn(1, 3, 224, 224)
with torch.no_grad():
    tokens = model.tokens(photo)
    print("tokens", *tokens.shape)
    flat = photo.unfold(2, 16, 16).unfold(3, 16, 16).permute(0, 2, 3, 1, 4, 5).reshape(196, 768)
    by_matrix = flat @ model.patches.weight.view(768, 768).T + model.patches.bias
    print("matrix and convolution differ by at most", f"{(tokens[0] - by_matrix).abs().max().item():.0e}")
    mixed = tokens[:, torch.randperm(196)]
    print("patches in another order: [CLS] changes without positions by", f"{(model(tokens, False) - model(mixed, False)).abs().max().item():.0e}", "and with them by", round((model(tokens) - model(mixed)).abs().max().item(), 1))
