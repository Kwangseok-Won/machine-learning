# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c10/%EC%9E%90%EC%84%B8%EB%AA%A8%EB%8D%B8.py
"""Chapter 10: downloading the photos and using a pretrained pose estimation model (torchvision Keypoint R-CNN)."""
import os
import urllib.request
from pathlib import Path

import numpy as np
import torch
from torchvision.models.detection import KeypointRCNN_ResNet50_FPN_Weights, keypointrcnn_resnet50_fpn

DATA_DIR = Path(os.environ.get("BOOK_DATA_DIR", "data")) / "ch10"

# Public domain photos on Wikimedia Commons (American newspaper and university photos of the 1910s)
PHOTO_URLS = {
    "athlete_1913.jpg": "https://upload.wikimedia.org/wikipedia/commons/thumb/5/57/"
                        "G.A._Dull%2C_Univ._of_Michigan%2C_athlete_LCCN2014680908.jpg/"
                        "960px-G.A._Dull%2C_Univ._of_Michigan%2C_athlete_LCCN2014680908.jpg",
    "runners_1912.jpg": "https://upload.wikimedia.org/wikipedia/commons/thumb/5/5d/"
                        "Runners_on_track_at_high_school_track_meet_1912_%283191653538%29.jpg/"
                        "960px-Runners_on_track_at_high_school_track_meet_1912_%283191653538%29.jpg",
}


def photo_path(name: str) -> Path:
    """Download the photo once if it is missing, and return its path."""
    path = DATA_DIR / name
    if not path.exists():
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        request = urllib.request.Request(PHOTO_URLS[name], headers={"User-Agent": "python-book-example/1.0"})
        with urllib.request.urlopen(request, timeout=60) as response:
            path.write_bytes(response.read())
    return path


def pick_device() -> torch.device:
    """Pick the fastest device available (volume 2, chapter 4)."""
    if torch.cuda.is_available():
        return torch.device("cuda")
    if torch.backends.mps.is_available():
        return torch.device("mps")
    return torch.device("cpu")


def load_model(device: torch.device) -> torch.nn.Module:
    """Keypoint R-CNN trained on COCO. The first call downloads the weights (about 226 MB)."""
    weights = KeypointRCNN_ResNet50_FPN_Weights.COCO_V1
    return keypointrcnn_resnet50_fpn(weights=weights).eval().to(device)


def find_poses(model: torch.nn.Module, image: np.ndarray, device: torch.device) -> dict[str, np.ndarray]:
    """(height, width, 3) uint8 image -> per person: box, score, keypoints (17x2) and keypoint scores."""
    tensor = torch.from_numpy(image).permute(2, 0, 1).float().div(255).to(device)
    with torch.no_grad():
        result = model([tensor])[0]
    return {"boxes": result["boxes"].cpu().numpy(), "scores": result["scores"].cpu().numpy(),
            "keypoints": result["keypoints"][:, :, :2].cpu().numpy(),
            "keypoint_scores": result["keypoints_scores"].cpu().numpy()}
