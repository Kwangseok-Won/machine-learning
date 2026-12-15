# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c09/b18_detector.py
import mujoco
import torch
from torchvision.models import detection

from vision_scene import capture, scene_xml

model = mujoco.MjModel.from_xml_string(scene_xml())
data = mujoco.MjData(model)
color, _ = capture(model, data, "head")

weights = detection.FasterRCNN_MobileNet_V3_Large_FPN_Weights.COCO_V1   # trained on the 80 categories of the COCO dataset
detector = detection.fasterrcnn_mobilenet_v3_large_fpn(weights=weights, box_score_thresh=0.05).eval()
categories = weights.meta["categories"]

image = torch.from_numpy(color).permute(2, 0, 1)                   # (height, width, 3) -> (3, height, width)
with torch.inference_mode():
    result = detector([weights.transforms()(image)])[0]           # run on the CPU to keep the result fixed
print(f"Detections with a score above 0.05: {len(result['scores'])}")
for box, label, score in zip(result["boxes"][:6], result["labels"][:6], result["scores"][:6]):
    x1, y1, x2, y2 = box.round().int().tolist()
    print(f"{categories[label]:12s} score {score:.2f}, box x {x1}~{x2}, y {y1}~{y2}")
