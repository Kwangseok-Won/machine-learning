# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c10/b07_heatmap.py
import cv2
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image

from pose_model import find_poses, load_model, photo_path, pick_device
from skeleton_tools import INDEX

plt.rcParams["axes.unicode_minus"] = False

device = pick_device()
model = load_model(device)

# Keep the heatmaps that the last layer of the keypoint head puts out, caught with a hook
store = {}
model.roi_heads.keypoint_predictor.register_forward_hook(lambda layer, inputs, output: store.update(heatmaps=output))
image = np.array(Image.open(photo_path("athlete_1913.jpg")).convert("RGB"))
result = find_poses(model, image, device)
heatmaps = store["heatmaps"][0].cpu().numpy()          # person 1: (17, 56, 56)
print("Heatmap shape:", heatmaps.shape)

x0, y0, x1, y1 = np.round(result["boxes"][0]).astype(int)
crop = image[y0:y1, x0:x1]
fig, axes = plt.subplots(1, 4, figsize=(7, 5.6))
axes[0].imshow(crop)
axes[0].set_title("inside the box")
for ax, name in zip(axes[1:], ["nose", "right_wrist", "left_ankle"]):
    hmap = heatmaps[INDEX[name]]
    ax.imshow(crop)
    ax.imshow(cv2.resize(hmap, (x1 - x0, y1 - y0)), cmap="magma", alpha=0.6)   # stretch the 56x56 map to the box and overlay it
    ax.set_title(name)
    high_cells = int((hmap > hmap.max() / 2).sum())
    print(f"{name}: highest value {hmap.max():.1f}, cells above half of it {high_cells}, final score {result['keypoint_scores'][0, INDEX[name]]:.1f}")
for ax in axes:
    ax.axis("off")
fig.tight_layout()
fig.savefig("heatmaps.png", dpi=200)
print("Saved: heatmaps.png")
