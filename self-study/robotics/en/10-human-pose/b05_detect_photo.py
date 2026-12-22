# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c10/b05_detect_photo.py
import numpy as np
from PIL import Image

from pose_model import find_poses, load_model, photo_path, pick_device
from skeleton_tools import KEYPOINT_NAMES

device = pick_device()
model = load_model(device)
image = np.array(Image.open(photo_path("athlete_1913.jpg")).convert("RGB"))
print("Device:", device, "/ image:", image.shape)

result = find_poses(model, image, device)
print("Person candidates found:", len(result["scores"]), "/ scores", np.round(result["scores"], 3))
print("Box of person 1 (x0, y0, x1, y1):", np.round(result["boxes"][0]).astype(int))
for i in range(0, 17, 3):
    print("  ".join(f"{KEYPOINT_NAMES[j]} ({result['keypoints'][0, j, 0]:.0f}, {result['keypoints'][0, j, 1]:.0f}) "
                    f"{result['keypoint_scores'][0, j]:.1f}" for j in range(i, min(i + 3, 17))))
