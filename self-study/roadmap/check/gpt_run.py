"""GPT-2 of the four sizes built in PyTorch: parameters, the loss before training, the causal mask (needs torch).

    python check/gpt_run.py > check/gpt_runs.txt
"""
import torch
import torch.nn as nn
import torch.nn.functional as F

SIZES = ((12, 768, 12), (24, 1024, 16), (36, 1280, 20), (48, 1600, 25))    # blocks, width, heads
VOCABULARY, CONTEXT = 50257, 1024


class Block(nn.Module):
    def __init__(self, width: int, heads: int) -> None:
        super().__init__()
        self.norm1, self.norm2 = nn.LayerNorm(width), nn.LayerNorm(width)
        self.qkv, self.out = nn.Linear(width, 3 * width), nn.Linear(width, width)
        self.up, self.down = nn.Linear(width, 4 * width), nn.Linear(4 * width, width)
        self.heads = heads

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        batch, tokens, width = x.shape
        q, k, v = (t.view(batch, tokens, self.heads, -1).transpose(1, 2) for t in self.qkv(self.norm1(x)).split(width, 2))
        mixed = F.scaled_dot_product_attention(q, k, v, is_causal=True)
        x = x + self.out(mixed.transpose(1, 2).reshape(batch, tokens, width))
        return x + self.down(F.gelu(self.up(self.norm2(x))))


class GPT2(nn.Module):
    def __init__(self, blocks: int, width: int, heads: int) -> None:
        super().__init__()
        self.token, self.position = nn.Embedding(VOCABULARY, width), nn.Embedding(CONTEXT, width)
        self.blocks = nn.ModuleList(Block(width, heads) for _ in range(blocks))
        self.norm = nn.LayerNorm(width)

    def forward(self, ids: torch.Tensor) -> torch.Tensor:
        x = self.token(ids) + self.position(torch.arange(ids.shape[1]))
        for block in self.blocks:
            x = block(x)
        return self.norm(x) @ self.token.weight.T


def count(module: nn.Module) -> int:
    return sum(p.numel() for p in module.parameters())


print("torch", torch.__version__)
for size in SIZES:
    with torch.device("meta"):
        model = GPT2(*size)
    print("size", *size, count(model), count(model) - count(model.token) - count(model.position), count(model.blocks[0]))

torch.manual_seed(0)
model = GPT2(*SIZES[0])
for module in model.modules():                           # spread 0.02 as in the published code (0.01 for the positions)
    if isinstance(module, (nn.Linear, nn.Embedding)):
        nn.init.normal_(module.weight, std=0.01 if module is model.position else 0.02)
    if isinstance(module, nn.Linear):
        nn.init.zeros_(module.bias)
ids = torch.randint(0, VOCABULARY, (4, 129))
with torch.no_grad():
    logits = model(ids[:, :-1])
    print("loss before training", round(F.cross_entropy(logits.flatten(0, 1), ids[:, 1:].flatten()).item(), 3))
    changed = ids[:, :-1].clone()
    changed[:, 100:] = 5
    difference = (model(changed) - logits).abs().amax(dim=(0, 2))
    print("tokens changed from place 100 on: largest change before it", difference[:100].max().item(), "and after", round(difference[100:].max().item(), 2))
