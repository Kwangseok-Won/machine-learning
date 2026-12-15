# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c10/b15_blur_face.py
import cv2
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image

from pose_model import find_poses, load_model, photo_path, pick_device
from skeleton_tools import INDEX

plt.rcParams["axes.unicode_minus"] = False

device = pick_device()
model = load_model(device)
image = np.array(Image.open(photo_path("athlete_1913.jpg")).convert("RGB"))
result = find_poses(model, image, device)
points = result["keypoints"][0]

# Blur a box around the five face keypoints (nose, eyes, ears), enlarged with room to spare
face = points[[INDEX[name] for name in ["nose", "left_eye", "right_eye", "left_ear", "right_ear"]]]
center = face.mean(axis=0)
half_width = max(np.ptp(face[:, 0]), 1.0) * 1.0                 # to each side, as far as from ear to ear
x0, x1 = int(center[0] - half_width), int(center[0] + half_width)
y0, y1 = int(center[1] - half_width * 1.3), int(center[1] + half_width * 1.2)
blurred = image.copy()
blurred[y0:y1, x0:x1] = cv2.GaussianBlur(blurred[y0:y1, x0:x1], (0, 0), sigmaX=15)
print("Blurred face region (x0, y0, x1, y1):", (x0, y0, x1, y1))

# How much smaller is it to keep only the keypoints instead of the image?
keypoint_record = np.column_stack([points, result["keypoint_scores"][0]]).astype(np.float32)
print(f"One photo {image.nbytes:,} bytes -> keypoints {keypoint_record.nbytes} bytes")

fig, axes = plt.subplots(1, 2, figsize=(6, 3.4))
for ax, img, title in zip(axes, [image, blurred], ["original", "face blurred"]):
    ax.imshow(img[40:640, 230:690])
    ax.set_title(title)
    ax.axis("off")
fig.tight_layout()
fig.savefig("blur_face.png", dpi=200)
print("Saved: blur_face.png")
