# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c10/%EA%B3%A8%EA%B2%A9%EB%8F%84%EA%B5%AC.py
"""Chapter 10: names, bone connections and a drawing tool for the COCO 17-keypoint skeleton."""
import numpy as np

# The 17 keypoints of the COCO dataset. The order is the index (the same as the row order of the model output)
KEYPOINT_NAMES = ["nose", "left_eye", "right_eye", "left_ear", "right_ear",
                  "left_shoulder", "right_shoulder", "left_elbow", "right_elbow", "left_wrist", "right_wrist",
                  "left_hip", "right_hip", "left_knee", "right_knee", "left_ankle", "right_ankle"]
INDEX = {name: i for i, name in enumerate(KEYPOINT_NAMES)}

# Which keypoints are joined by a line (the bones). They play the part of links
BONES = [("nose", "left_eye"), ("nose", "right_eye"), ("left_eye", "left_ear"), ("right_eye", "right_ear"),
         ("left_shoulder", "right_shoulder"), ("left_hip", "right_hip"),
         ("left_shoulder", "left_hip"), ("right_shoulder", "right_hip"),
         ("left_shoulder", "left_elbow"), ("left_elbow", "left_wrist"),
         ("right_shoulder", "right_elbow"), ("right_elbow", "right_wrist"),
         ("left_hip", "left_knee"), ("left_knee", "left_ankle"),
         ("right_hip", "right_knee"), ("right_knee", "right_ankle")]


def bone_color(a: str, b: str) -> str:
    """Paint the person's left side blue, the right side orange and the middle gray."""
    if a.startswith("left") and b.startswith("left"):
        return "tab:blue"
    if a.startswith("right") and b.startswith("right"):
        return "tab:orange"
    return "gray"


def draw_skeleton(ax, points: np.ndarray, visible=None, linewidth: float = 2.5) -> None:
    """Draw 2D keypoints (17x2) joined by bones. A point whose visible[i] is False, and its bones, are skipped."""
    visible = np.ones(len(points), bool) if visible is None else np.asarray(visible)
    for a, b in BONES:
        i, j = INDEX[a], INDEX[b]
        if visible[i] and visible[j]:
            ax.plot(points[[i, j], 0], points[[i, j], 1], color=bone_color(a, b), linewidth=linewidth)
    ax.scatter(points[visible, 0], points[visible, 1], s=12, color="white", edgecolors="black", zorder=3)
