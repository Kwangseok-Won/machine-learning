"""
ImageNet 사전학습 ResNet18
       ↓ 마지막 층 교체
CIFAR-10용 ResNet18
       ↓ 이미지 배치 입력
10개 클래스 logits
       ↓ CrossEntropyLoss + 역전파
새 분류층의 가중치 업데이트
       ↓ 검증 성능 측정
가장 성능 좋은 체크포인트 저장
       ↓ 테스트 데이터로 마지막 평가
"""

import copy
import random

import matplotlib.pyplot as plt
import torch
import torch.nn as nn
from torch.utils.data import DataLoader, Subset
from torchvision import datasets, models, transforms


# -------------------------
# 1. 재현성과 설정
# -------------------------

SEED = 42
BATCH_SIZE = 64
EPOCHS = 5
IMAGE_SIZE = 128

# 빠른 동작 확인용 일부 데이터만 사용한다.
# 더 제대로 학습하고 싶으면 이 숫자를 늘리거나 전체 데이터를 사용한다.
N_TRAIN = 12_000
N_VAL = 2_000
N_TEST = 2_000

random.seed(SEED)
torch.manual_seed(SEED)

device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
print("device:", device)


# -------------------------
# 2. 사전학습 가중치와 전처리
# -------------------------

weights = models.ResNet18_Weights.DEFAULT
weight_transform = weights.transforms()

# ImageNet 사전학습 모델이 기대하는 채널 평균/표준편차를 사용한다.
mean = weight_transform.mean
std = weight_transform.std

train_transform = transforms.Compose(
    [
        transforms.Resize((IMAGE_SIZE, IMAGE_SIZE)),
        transforms.RandomHorizontalFlip(),
        transforms.ToTensor(),
        transforms.Normalize(mean=mean, std=std),
    ]
)

eval_transform = transforms.Compose(
    [
        transforms.Resize((IMAGE_SIZE, IMAGE_SIZE)),
        transforms.ToTensor(),
        transforms.Normalize(mean=mean, std=std),
    ]
)


# -------------------------
# 3. 학습 / 검증 / 시험 데이터
# -------------------------

# 학습 데이터와 검증 데이터는 같은 원본 데이터에서 분리하되,
# 학습에는 랜덤 좌우 반전, 검증에는 증강을 적용하지 않는다.
train_raw = datasets.CIFAR10(
    root="../docs/data",
    train=True,
    download=True,
    transform=train_transform,
)

val_raw = datasets.CIFAR10(
    root="../docs/data",
    train=True,
    download=False,
    transform=eval_transform,
)

test_raw = datasets.CIFAR10(
    root="../docs/data",
    train=False,
    download=True,
    transform=eval_transform,
)

class_names = train_raw.classes
num_classes = len(class_names)

print("classes:", class_names)
print("num_classes:", num_classes)

# 같은 인덱스를 학습/검증용 데이터셋에 적용한다.
g = torch.Generator().manual_seed(SEED)
indices = torch.randperm(len(train_raw), generator=g).tolist()

train_indices = indices[:N_TRAIN]
val_indices = indices[N_TRAIN : N_TRAIN + N_VAL]

test_g = torch.Generator().manual_seed(SEED + 1)
test_indices = torch.randperm(len(test_raw), generator=test_g).tolist()[:N_TEST]

train_ds = Subset(train_raw, train_indices)
val_ds = Subset(val_raw, val_indices)
test_ds = Subset(test_raw, test_indices)

train_loader = DataLoader(
    train_ds,
    batch_size=BATCH_SIZE,
    shuffle=True,
    num_workers=0,
)

val_loader = DataLoader(
    val_ds,
    batch_size=BATCH_SIZE,
    shuffle=False,
    num_workers=0,
)

test_loader = DataLoader(
    test_ds,
    batch_size=BATCH_SIZE,
    shuffle=False,
    num_workers=0,
)

print(f"train={len(train_ds):,}, validation={len(val_ds):,}, test={len(test_ds):,}")


# -------------------------
# 4. 모델을 CIFAR-10에 맞게 바꾼다
# -------------------------

model = models.resnet18(weights=weights)

# 모든 사전학습 파라미터를 우선 고정한다.
for param in model.parameters():
    param.requires_grad = False

# ResNet18의 마지막 FC 층을 새 과제의 클래스 수에 맞게 교체한다.
in_features = model.fc.in_features
model.fc = nn.Linear(in_features, num_classes)

# 새로 만든 분류층은 학습 가능하게 둔다.
for param in model.fc.parameters():
    param.requires_grad = True

model = model.to(device)

criterion = nn.CrossEntropyLoss()

# 고정한 본체는 제외하고 새 분류층만 optimizer에 전달한다.
optimizer = torch.optim.AdamW(
    model.fc.parameters(),
    lr=1e-3,
    weight_decay=1e-4,
)

print("classifier:", model.fc)
print(
    "학습 가능한 파라미터 수:",
    sum(p.numel() for p in model.parameters() if p.requires_grad),
)


# -------------------------
# 5. 학습/평가 함수
# -------------------------


def run_train_epoch(model, loader, criterion, optimizer):
    # 이 단계에서는 새 FC 층만 학습한다.
    # model.eval()은 BatchNorm의 running statistics 등이 바뀌지 않게 한다.
    # eval()이어도 requires_grad=True인 FC 층의 gradient 계산은 가능하다.
    model.eval()

    total_loss = 0.0
    total_correct = 0
    total_samples = 0

    for images, labels in loader:
        images = images.to(device)
        labels = labels.to(device)

        optimizer.zero_grad(set_to_none=True)

        logits = model(images)
        loss = criterion(logits, labels)

        loss.backward()
        optimizer.step()

        batch_size = labels.size(0)
        total_loss += loss.item() * batch_size
        total_correct += (logits.argmax(dim=1) == labels).sum().item()
        total_samples += batch_size

    return (
        total_loss / total_samples,
        total_correct / total_samples,
    )


@torch.inference_mode()
def evaluate(model, loader, criterion):
    model.eval()

    total_loss = 0.0
    total_correct = 0
    total_samples = 0

    for images, labels in loader:
        images = images.to(device)
        labels = labels.to(device)

        logits = model(images)
        loss = criterion(logits, labels)

        batch_size = labels.size(0)
        total_loss += loss.item() * batch_size
        total_correct += (logits.argmax(dim=1) == labels).sum().item()
        total_samples += batch_size

    return (
        total_loss / total_samples,
        total_correct / total_samples,
    )


# -------------------------
# 6. 학습하면서 진행 상황을 출력하고,
#    검증 성능이 가장 좋은 모델을 저장한다
# -------------------------

best_val_acc = -1.0
best_state = None

for epoch in range(1, EPOCHS + 1):
    train_loss, train_acc = run_train_epoch(model, train_loader, criterion, optimizer)

    val_loss, val_acc = evaluate(model, val_loader, criterion)

    print(
        f"Epoch {epoch:02d}/{EPOCHS} | "
        f"train loss {train_loss:.4f} | "
        f"train acc {train_acc:.1%} | "
        f"val loss {val_loss:.4f} | "
        f"val acc {val_acc:.1%}"
    )

    if val_acc > best_val_acc:
        best_val_acc = val_acc
        best_state = copy.deepcopy(model.state_dict())
        torch.save(best_state, "best_resnet18_cifar10.pth")
        print("  -> 검증 성능 최고: 체크포인트 저장")


# 검증 성능이 가장 좋았던 가중치를 복원한다.
model.load_state_dict(best_state)


# -------------------------
# 7. 시험 데이터로 최종 평가
# -------------------------

test_loss, test_acc = evaluate(model, test_loader, criterion)

print()
print(f"Best validation accuracy: {best_val_acc:.1%}")
print(f"Final test loss:          {test_loss:.4f}")
print(f"Final test accuracy:      {test_acc:.1%}")


# -------------------------
# 8. 이미지 몇 장의 예측 결과를 시각화
# -------------------------

model.eval()
images, labels = next(iter(test_loader))

with torch.inference_mode():
    logits = model(images.to(device))
    probabilities = torch.softmax(logits, dim=1)
    confidences, predictions = probabilities.max(dim=1)

mean_tensor = torch.tensor(mean).view(3, 1, 1)
std_tensor = torch.tensor(std).view(3, 1, 1)

fig, axes = plt.subplots(2, 4, figsize=(14, 7))
axes = axes.flatten()

for i, ax in enumerate(axes):
    image = images[i].cpu() * std_tensor + mean_tensor
    image = image.clamp(0, 1).permute(1, 2, 0)

    true_name = class_names[labels[i].item()]
    pred_name = class_names[predictions[i].item()]
    confidence = confidences[i].item()

    ax.imshow(image)
    ax.axis("off")
    ax.set_title(
        f"예측: {pred_name}\n정답: {true_name}\n확신도: {confidence:.1%}",
        color="green" if pred_name == true_name else "red",
    )

plt.tight_layout()
plt.show()
