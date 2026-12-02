# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c10/b01_three_points.py
import numpy as np

# Three keypoints of one person's left arm in a photo (pixel coordinates), found by the model in section 10.2
shoulder = np.array([528.0, 285.0])
elbow = np.array([571.0, 357.0])
wrist = np.array([585.0, 450.0])

upper = shoulder - elbow                 # vector from the elbow to the shoulder
fore = wrist - elbow                     # vector from the elbow to the wrist
cosine = upper @ fore / (np.linalg.norm(upper) * np.linalg.norm(fore))
angle_deg = np.rad2deg(np.arccos(cosine))
print(f"Elbow angle: {angle_deg:.1f} deg (180 deg is a straight arm)")
print(f"Bend: {180 - angle_deg:.1f} deg")
