# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c10/b02_coco_names.py
from torchvision.models.detection import KeypointRCNN_ResNet50_FPN_Weights

from skeleton_tools import BONES, KEYPOINT_NAMES

# Read only the weight information (meta). The weight file itself is not downloaded yet
english_names = KeypointRCNN_ResNet50_FPN_Weights.COCO_V1.meta["keypoint_names"]
for i in range(0, 17, 4):
    print("  ".join(f"{j:2d} {english_names[j]:14s}" for j in range(i, min(i + 4, 17))).rstrip())

# Check that the order is the same as in skeleton_tools.py. Our names are the COCO names themselves,
# so the two lists are compared directly (the textbook first translates each name into Korean word by word)
print("Same order?", english_names == KEYPOINT_NAMES)
print("Keypoints:", len(KEYPOINT_NAMES), "/ bones:", len(BONES))
