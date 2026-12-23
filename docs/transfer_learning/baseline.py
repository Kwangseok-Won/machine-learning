# /// script
# requires-python = ">=3.10"
# dependencies = ["torch", "torchvision", "pillow", "matplotlib"]
# [[tool.uv.index]]
# name = "pytorch-cu134"
# url = "https://download.pytorch.org/whl/cu134"
# explicit = true
#
# [tool.uv.sources]
# torch = { index = "pytorch-cu134" }
# torchvision = { index = "pytorch-cu134" }
# ///
"""
전이학습 해커톤 기준선 — Flowers-102 (102종, 학습 1,020장 = 한 종에 10장), ResNet18.

  uv run baseline.py

학습 → 검증 정확도 출력 → submission.csv 저장까지 한 번에 한다.
고칠 곳은 [바꿀 곳 1]~[5]. 그 밖을 고쳐도 되지만 규칙(README)은 지킨다:
모델은 resnet18 ImageNet 가중치, 외부 데이터 금지, 입력 224px 이하.
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import torch
import torch.nn.functional as F
from common import (
    IMAGENET_STATS,  # 사전학습 ResNet 은 ImageNet 사진을 이 평균·표준편차로 정규화해 배웠다. 같은 자로 재야 한다.
    N_CLASSES,
    SEED,
    TestImages,
    accuracy,
    device,
    labeled,
    loader,
    write_submission,
)
from torch import nn
from torchvision import models, transforms

# IMAGE_SIZE = 160
IMAGE_SIZE = 224

# BATCH = 16
BATCH = 32
# BATCH = 4
# BATCH = 50

EPOCHS = 30

LR = 1e-3
# LR = 1e-4
# LR = 3e-4

MIXUP_ALPHA = 0.2
LABEL_SMOOTHING = 0.1

# WEIGHT_DECAY = 0.0  # control: no weight decay  # AdamW with zero weight decay applies no weight-decay step; you don’t need to switch to Adam for this control.
# WEIGHT_DECAY = 1e-5
# WEIGHT_DECAY = 1e-4
WEIGHT_DECAY = 1e-3

PATIENCE = 6
# PATIENCE = 7
# PATIENCE = 8
CHECKPOINT_PATH = "best_flowers102_resnet18.pth"

WARMUP_EPOCHS = 2
MAX_GRAD_NORM = 1.0


# ── [바꿀 곳 1] 변환 ── 학습용과 평가용을 따로 둔다
# https://docs.pytorch.org/vision/stable/transforms.html
# https://pypi.org/project/albumentationsx/
def train_transform() -> transforms.Compose:
    return transforms.Compose(
        [
            transforms.RandomResizedCrop(
                IMAGE_SIZE,
                scale=(0.8, 1.0),
                ratio=(0.9, 1.1),
                interpolation=transforms.InterpolationMode.BICUBIC,
            ),
            transforms.RandomHorizontalFlip(),
            transforms.RandomApply(
                [
                    transforms.ColorJitter(
                        brightness=0.15, contrast=0.15, saturation=0.10
                    )
                ],
                p=0.5,
            ),
            transforms.ToTensor(),
            transforms.Normalize(*IMAGENET_STATS),
        ]
    )


def eval_transform() -> transforms.Compose:
    return transforms.Compose(
        [
            transforms.Resize(IMAGE_SIZE),
            transforms.CenterCrop(IMAGE_SIZE),
            transforms.ToTensor(),
            transforms.Normalize(*IMAGENET_STATS),
        ]
    )


# ── [바꿀 곳 2] 모델 ── 무엇을 얼리고 무엇을 학습하나
# fine-tuning
# 층마다 다른 학습률
def build_model() -> nn.Module:
    model = models.resnet18(weights=models.ResNet18_Weights.IMAGENET1K_V1)

    # Freeze the pretrained body first.
    for p in model.parameters():
        p.requires_grad = False  # 몸통은 ImageNet 에서 배운 그대로

    # Fine-tune only the last pretrained block.
    for p in model.layer4.parameters():
        p.requires_grad = True

    # model.fc = nn.Linear(model.fc.in_features, N_CLASSES)  # 새 머리만 학습한다
    model.fc = nn.Sequential(
        # With p=0.2, dropout zeros about 20%
        nn.Dropout(p=0.2),
        # New head: trainable by default.  # 새 머리만 학습한다
        nn.Linear(model.fc.in_features, N_CLASSES),
    )

    return model


# ── [바꿀 곳 3] 손실 ──
# Label smoothing, Mixup
def loss_fn(
    logits: torch.Tensor, y_a: torch.Tensor, y_b: torch.Tensor, lam: float
) -> torch.Tensor:
    loss_a = F.cross_entropy(logits, y_a, label_smoothing=LABEL_SMOOTHING)
    loss_b = F.cross_entropy(logits, y_b, label_smoothing=LABEL_SMOOTHING)
    return lam * loss_a + (1.0 - lam) * loss_b


# ── [바꿀 곳 4] 옵티마이저 · 학습률 스케줄 ──
# fine-tuning
# 층마다 다른 학습률
# Learning Rate Scheduling, Warmup and Batch Normalization (+ Gradient Clipping)
def build_optimizer(
    model: nn.Module,
    weight_decay: float = WEIGHT_DECAY,
) -> tuple[torch.optim.Optimizer, torch.optim.lr_scheduler.LRScheduler]:
    optimizer = torch.optim.AdamW(
        [
            {"params": model.layer4.parameters(), "lr": LR * 0.1},  # 1e-4
            # initialize head randomly
            {
                "params": model.fc.parameters(),
                "lr": LR,
            },
        ],
        weight_decay=weight_decay,
    )

    warmup = torch.optim.lr_scheduler.LinearLR(
        optimizer, start_factor=0.1, end_factor=1.0, total_iters=WARMUP_EPOCHS
    )
    # With EPOCHS = 30 and WARMUP_EPOCHS = 2, T_max should be 28. The LR should decay toward zero over that cosine period, not reach nearly zero around epoch 15 and then rise again. That pattern suggests the actual T_max is shorter than intended, or scheduler.step() is being called more than once per epoch. Cosine annealing’s T_max sets its decay period.
    cosine = torch.optim.lr_scheduler.CosineAnnealingLR(
        optimizer,
        T_max=EPOCHS - WARMUP_EPOCHS,  # 28 for 30 epochs, 2 warmup epochs
        eta_min=0.0,
    )
    scheduler = torch.optim.lr_scheduler.SequentialLR(
        optimizer, schedulers=[warmup, cosine], milestones=[WARMUP_EPOCHS]
    )
    return optimizer, scheduler


def mixup_loss(model: nn.Module, x: torch.Tensor, y: torch.Tensor) -> torch.Tensor:
    """draws λ with NumPy"""

    # Mix images and pair each mixed image with its two original labels.
    lam = float(np.random.beta(MIXUP_ALPHA, MIXUP_ALPHA))
    perm = torch.randperm(y.size(0), device=y.device)

    mixed_x = lam * x + (1.0 - lam) * x[perm]
    logits = model(mixed_x)

    return loss_fn(logits, y, y[perm], lam)


@torch.no_grad()
def validation_loss(
    model: nn.Module,
    data,
    dev: torch.device,
) -> float:
    model.eval()
    loss_sum = 0.0
    n = 0

    for x, y in data:
        x, y = x.to(dev), y.to(dev)
        loss_sum += F.cross_entropy(model(x), y, reduction="sum").item()
        n += y.size(0)

    return loss_sum / n


# ── [바꿀 곳 5] 학습 루프 ── 몇 epoch, 언제 멈추고 어느 시점의 모델을 남기나
def train(model: nn.Module, dev: torch.device) -> tuple[nn.Module, list[dict]]:
    train_data = loader(labeled("train", train_transform()), BATCH, shuffle=True)
    train_eval_data = loader(labeled("train", eval_transform()))
    val_data = loader(labeled("val", eval_transform()))

    history = []  # Collect one metrics dictionary per epoch

    optimizer, scheduler = build_optimizer(model)
    trainable_params = [p for p in model.parameters() if p.requires_grad]

    best_val_acc = -1.0
    best_val_loss = float("inf")  # used to break accuracy ties
    best_state = None
    epochs_without_improvement = 0

    for epoch in range(1, EPOCHS + 1):
        # Record the learning rates used for this epoch, before advancing the scheduler.
        # At the start of each epoch, before training:
        epoch_lrs = [group["lr"] for group in optimizer.param_groups]

        # Since the dataset is small, keep those statistics fixed while still allowing trainable layer4 BatchNorm weights to receive gradients
        # BatchNorm’s eval mode stops running-stat updates; it does not turn off gradients for its trainable parameters.
        model.train()

        # Keep BatchNorm running statistics fixed.
        for module in model.modules():
            if isinstance(module, nn.BatchNorm2d):
                module.eval()
        # model.eval()  # Keep the frozen ResNet and its BatchNorm statistics fixed
        # model.fc.train()  # Train the new classification head

        train_loss_sum = 0.0
        train_sample_count = 0

        for x, y in train_data:
            # forward, backward, clipping, optimizer.step()

            x, y = x.to(dev), y.to(dev)

            optimizer.zero_grad(set_to_none=True)

            loss = mixup_loss(model, x, y)
            train_loss_sum += loss.item()
            train_sample_count += y.size(0)
            loss.backward()
            # loss_fn(model(x.to(dev)), y.to(dev)).backward()

            nn.utils.clip_grad_norm_(trainable_params, max_norm=MAX_GRAD_NORM)
            optimizer.step()

        train_loss = train_loss_sum / train_sample_count
        train_acc = accuracy(model, train_eval_data, dev)
        val_loss = validation_loss(model, val_data, dev)
        val_acc = accuracy(model, val_data, dev)

        # Record metrics and save/update the best checkpoint.
        history.append(
            {
                "epoch": epoch,
                "train_loss": train_loss,
                "train_acc": train_acc,
                "val_loss": val_loss,
                "val_acc": val_acc,
                "lr_layer4": epoch_lrs[0],
                "lr_fc": epoch_lrs[1],
            }
        )
        print(
            f"epoch {epoch:2d}  "
            f"train loss {train_loss:.4f}  train acc {train_acc:.4f}  "
            f"val loss {val_loss:.4f}  val acc {val_acc:.4f}  "
            f"lr_layer4={epoch_lrs[0]:.2e}  lr_fc={epoch_lrs[1]:.2e}"
        )

        # Exactly once per epoch; do not also step inside the batch loop.
        if scheduler:
            scheduler.step()

        improved = val_acc > best_val_acc or (
            val_acc == best_val_acc and val_loss < best_val_loss
        )

        if improved:
            best_val_acc = val_acc
            best_val_loss = val_loss
            best_state = {
                key: value.detach().cpu().clone()
                for key, value in model.state_dict().items()
            }
            epochs_without_improvement = 0

            torch.save(
                {
                    "model_state_dict": best_state,
                    "epoch": epoch,
                    "val_acc": best_val_acc,
                    "val_loss": best_val_loss,
                },
                CHECKPOINT_PATH,
            )
        else:
            epochs_without_improvement += 1
            if epochs_without_improvement >= PATIENCE:
                print(f"조기 종료: epoch {epoch}")
                break

    if best_state is None:
        raise RuntimeError("Training did not produce a best-validation checkpoint.")

    model.load_state_dict(best_state)
    return model, history  # 마지막 epoch 의 모델과 학습 기록


@torch.no_grad()
def predict(model: nn.Module, dev: torch.device) -> tuple[list[str], list[int]]:
    """시험 사진마다 가장 그럴듯한 라벨. 테스트 시 증강(TTA)을 넣을 자리."""
    model.eval()
    ids, labels = [], []
    for x, names in loader(TestImages(eval_transform())):
        labels += model(x.to(dev)).argmax(1).cpu().tolist()
        ids += list(names)
    return ids, labels


def plot_history(history, out_dir="results"):
    """Plot loss, accuracy, and learning rate by epoch."""
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    epochs = [row["epoch"] for row in history]

    fig, axes = plt.subplots(1, 3, figsize=(15, 4))

    axes[0].plot(epochs, [row["train_loss"] for row in history], label="Train")
    axes[0].plot(epochs, [row["val_loss"] for row in history], label="Validation")
    axes[0].set(title="Loss", xlabel="Epoch", ylabel="Cross-entropy")
    axes[0].legend()

    axes[1].plot(epochs, [row["train_acc"] for row in history], label="Train")
    axes[1].plot(epochs, [row["val_acc"] for row in history], label="Validation")
    axes[1].set(title="Accuracy", xlabel="Epoch", ylabel="Accuracy", ylim=(0, 1))
    axes[1].legend()

    if "lr_fc" in history[0]:
        axes[2].plot(epochs, [row["lr_fc"] for row in history])
        axes[2].set(title="FC learning rate", xlabel="Epoch", ylabel="Learning rate")
        axes[2].set_yscale("log")
    else:
        axes[2].axis("off")

    fig.tight_layout()
    fig.savefig(out_dir / "training_curves.png", dpi=160)
    plt.close(fig)


@torch.inference_mode()
def get_predictions(model, loader, device):
    model.eval()
    all_targets, all_predictions = [], []

    for images, labels in loader:
        logits = model(images.to(device))
        all_targets.append(labels.cpu().numpy())
        all_predictions.append(logits.argmax(dim=1).cpu().numpy())

    return np.concatenate(all_targets), np.concatenate(all_predictions)


def plot_class_diagnostics(
    model, test_loader, device, num_classes=102, out_dir="results"
):
    """Call after model selection; produces a confusion matrix and per-class accuracy."""
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    targets, predictions = get_predictions(model, test_loader, device)

    # Rows are true classes; columns are predicted classes.
    cm = np.bincount(
        num_classes * targets + predictions,
        minlength=num_classes * num_classes,
    ).reshape(num_classes, num_classes)

    class_counts = cm.sum(axis=1)
    class_acc = np.divide(
        cm.diagonal(),
        class_counts,
        out=np.zeros(num_classes, dtype=float),
        where=class_counts != 0,
    )
    row_normalized = np.divide(
        cm,
        class_counts[:, None],
        out=np.zeros_like(cm, dtype=float),
        where=class_counts[:, None] != 0,
    )

    fig, axes = plt.subplots(1, 2, figsize=(16, 6))

    image = axes[0].imshow(row_normalized, cmap="magma", vmin=0, vmax=1)
    axes[0].set(
        title="Normalized confusion matrix",
        xlabel="Predicted class",
        ylabel="True class",
    )
    fig.colorbar(image, ax=axes[0], fraction=0.046, label="Fraction")

    axes[1].bar(np.arange(num_classes), class_acc)
    axes[1].set(
        title="Per-class accuracy", xlabel="Class index", ylabel="Accuracy", ylim=(0, 1)
    )
    axes[1].grid(axis="y", alpha=0.25)

    fig.tight_layout()
    fig.savefig(out_dir / "class_diagnostics.png", dpi=160)
    plt.close(fig)

    print(f"Evaluation accuracy: {(targets == predictions).mean():.4f}")
    print(
        f"Per-class accuracy: mean={class_acc.mean():.4f}, "
        f"min={class_acc.min():.4f}, max={class_acc.max():.4f}"
    )

    worst = np.argsort(class_acc)[:10]
    print("Lowest-accuracy class indices:", worst.tolist())


def main() -> None:
    np.random.seed(SEED)  # separate runs use reproducible Mixup randomness
    torch.manual_seed(SEED)

    dev = device()
    print(f"장치: {dev}")

    model, history = train(build_model().to(dev), dev)
    plot_history(history)

    # val = accuracy(model, loader(labeled("val", eval_transform())), dev)
    val_data = loader(labeled("val", eval_transform()))
    val_acc = accuracy(model, val_data, dev)
    print(f"최종 검증 정확도 {val_acc:.4f}")

    # Labeled diagnostics belong on validation data, not TestImages.
    plot_class_diagnostics(model, val_data, dev, num_classes=N_CLASSES)

    print(f"제출 파일: {write_submission(*predict(model, dev))}")


if __name__ == "__main__":
    main()
