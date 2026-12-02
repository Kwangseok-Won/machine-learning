# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c09/b13_contours.py
import cv2
import mujoco
import numpy as np
from PIL import Image

from color_finder import COLOR_RANGES, find_objects
from vision_scene import capture, scene_xml

model = mujoco.MjModel.from_xml_string(scene_xml())
data = mujoco.MjData(model)
color, _ = capture(model, data, "head")

found = find_objects(color)
overlay = color.copy()
for name, obj in found.items():
    u, v = obj["center"]
    x, y, w, h = cv2.boundingRect(obj["contour"])
    print(f"{name}: area {obj['area']:6.0f}px, center (u={u:6.1f}, v={v:6.1f}), box x {x}~{x + w}, y {y}~{y + h}")
    cv2.drawContours(overlay, [obj["contour"]], -1, (255, 0, 255), 2)
    cv2.drawMarker(overlay, (round(u), round(v)), (0, 0, 0), cv2.MARKER_CROSS, 14, 2)
Image.fromarray(overlay).save("contours.png")
print("Saved: contours.png")

# A common mistake: taking an RGB image for OpenCV's default order (BGR) and converting it swaps red and blue
wrong_hsv = cv2.cvtColor(color, cv2.COLOR_BGR2HSV)
for name in ["red", "blue"]:
    count = sum(np.count_nonzero(cv2.inRange(wrong_hsv, np.array(a), np.array(b))) for a, b in COLOR_RANGES[name])
    print(f"Pixels inside the '{name}' range when mistaken for BGR: {count}")
