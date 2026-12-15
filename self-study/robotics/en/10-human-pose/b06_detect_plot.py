# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c10/b06_detect_plot.py
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image

from pose_model import find_poses, load_model, photo_path, pick_device
from skeleton_tools import draw_skeleton

plt.rcParams["axes.unicode_minus"] = False

PERSON_THRESHOLD = 0.9          # drop a person box whose score is lower than this
KEYPOINT_THRESHOLD = 2.0        # do not draw a keypoint whose score is lower than this

device = pick_device()
model = load_model(device)
fig, axes = plt.subplots(1, 2, figsize=(8, 3.9), gridspec_kw={"width_ratios": [0.73, 1.36]})
for ax, file_name in zip(axes, ["athlete_1913.jpg", "runners_1912.jpg"]):
    image = np.array(Image.open(photo_path(file_name)).convert("RGB"))
    result = find_poses(model, image, device)
    ax.imshow(image)
    for box, score, points, point_scores in zip(result["boxes"], result["scores"], result["keypoints"], result["keypoint_scores"]):
        if score < PERSON_THRESHOLD:
            continue
        draw_skeleton(ax, points, visible=point_scores > KEYPOINT_THRESHOLD, linewidth=1.8)
        x0, y0, x1, y1 = box
        ax.add_patch(plt.Rectangle((x0, y0), x1 - x0, y1 - y0, fill=False, color="lime", linewidth=1))
        print(f"{file_name}: box height {y1 - y0:4.0f}px, person score {score:.3f}, "
              f"keypoints over the threshold {int((point_scores > KEYPOINT_THRESHOLD).sum()):2d}")
    ax.axis("off")
fig.tight_layout()
fig.savefig("photo_pose.png", dpi=200)
print("Saved: photo_pose.png")
