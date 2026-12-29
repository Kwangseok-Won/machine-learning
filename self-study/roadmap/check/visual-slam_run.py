"""How many corners FAST finds when a picture is smeared or dark, for the table of the lesson visual-slam.

    python check/visual-slam_run.py > check/visual-slam_runs.txt        needs OpenCV and NumPy

A made picture (752 x 480, 400 grey boxes) is smeared sideways by the length that a turn leaves on the photo:
f * turn rate * open shutter, with f = 458.654 pixels (EuRoC, Examples/Monocular/EuRoC.yaml of ORB-SLAM3) and 10 ms.
The last column counts in the smallest of ORB-SLAM's eight pictures (1.2 ** 7 times smaller). Not run by the tests.
"""
import math

import cv2
import numpy as np

W, H, F, OPEN = 752, 480, 458.654, 0.010


def boxes(seed: int, spread: float) -> np.ndarray:
    """400 boxes on grey 128; spread is the standard deviation of their grey."""
    rng = np.random.default_rng(seed)
    image = np.full((H, W), 128, np.uint8)
    for _ in range(400):
        x, y = rng.integers(0, W), rng.integers(0, H)
        w, h = rng.integers(10, 60, 2)
        angle = rng.uniform(0, 180)
        grey = int(np.clip(128 + rng.normal(0, spread), 0, 255))
        cv2.fillPoly(image, [cv2.boxPoints(((float(x), float(y)), (float(w), float(h)), float(angle))).astype(int)], grey)
    return cv2.GaussianBlur(image, (0, 0), 0.7)


picture = boxes(0, 45)


def smeared(length: float, picture: np.ndarray = picture) -> np.ndarray:
    if length <= 1:
        return picture
    size = (int(np.ceil(length)) | 1) + 2
    at = np.arange(size) - (size - 1) / 2
    share = np.clip(np.minimum(at + 0.5, length / 2) - np.maximum(at - 0.5, -length / 2), 0, 1)
    return cv2.filter2D(picture, -1, (share / share.sum())[None, :])


first, second = cv2.FastFeatureDetector_create(20, True), cv2.FastFeatureDetector_create(7, True)
print("OpenCV", cv2.__version__)
for turn in (0, 30, 90, 180):
    length = F * math.radians(turn) * OPEN
    photo = smeared(round(length, 1))
    small = cv2.resize(photo, None, fx=1 / 1.2 ** 7, fy=1 / 1.2 ** 7, interpolation=cv2.INTER_AREA)
    print(f"{turn} deg/s: {length:.1f} pixels, {len(first.detect(photo))} corners, small picture {len(first.detect(small))}")
dark = (picture * 0.3).astype(np.uint8)
print(f"30% of the light: {len(first.detect(dark))} corners at threshold 20, {len(second.detect(dark))} at 7")
print("Share of the corners that stay, means of eight pictures")
for spread in (45, 90):
    images = [boxes(seed, spread) for seed in range(8)]
    counts = [np.mean([len(first.detect(smeared(round(F * math.radians(turn) * OPEN, 1), image))) for image in images])
              for turn in (0, 30, 90, 180)]
    print(f"spread {spread}: {counts[0]:.0f} corners at rest,", ", ".join(f"{c / counts[0]:.0%}" for c in counts[1:]), "at 30, 90, 180 deg/s")
