# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c09/b01_first_look.py
import mujoco
from PIL import Image

from vision_scene import capture, scene_xml

model = mujoco.MjModel.from_xml_string(scene_xml())
data = mujoco.MjData(model)
color, depth = capture(model, data, "head")

print("Color image:", color.shape, color.dtype)
print("Depth image:", depth.shape, depth.dtype)
print("Center pixel (row 240, col 320) RGB:", color[240, 320], "/ depth:", round(float(depth[240, 320]), 3), "m")
Image.fromarray(color).save("head_view.png")
print("Saved: head_view.png")
