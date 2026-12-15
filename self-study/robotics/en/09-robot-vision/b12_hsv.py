# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c09/b12_hsv.py
import cv2
import matplotlib.pyplot as plt
import mujoco
import numpy as np

from color_finder import COLOR_RANGES, color_mask
from vision_scene import capture, scene_xml

plt.rcParams["axes.unicode_minus"] = False

model = mujoco.MjModel.from_xml_string(scene_xml())
data = mujoco.MjData(model)
color, _ = capture(model, data, "head")

hsv = cv2.cvtColor(color, cv2.COLOR_RGB2HSV)
for name, (row, col) in {"red cup top": (230, 245), "red cup side": (265, 235), "ball shadow": (325, 365), "table": (380, 100)}.items():
    print(f"{name:12s}: RGB {color[row, col]} -> HSV {hsv[row, col]}")

fig, axes = plt.subplots(1, 4, figsize=(10, 2.2))
for ax, name in zip(axes, COLOR_RANGES):
    mask = color_mask(color, name)
    ax.imshow(mask, cmap="gray")
    ax.set_title(f"{name}: {np.count_nonzero(mask)} pixels", fontsize=10)
    ax.axis("off")
fig.tight_layout()
fig.savefig("hsv_masks.png", dpi=200)
print("Saved: hsv_masks.png")
