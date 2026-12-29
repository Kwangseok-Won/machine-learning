"""What OpenCV itself answers for the lesson camera-geometry (needs opencv 5.1.0; the record names the environment).

    python check/camera-geometry_run.py > check/camera-geometry_runs.txt
"""
import cv2
import numpy as np

print("opencv", cv2.__version__)
K = np.array([[514.7, 0, 319.5], [0, 514.7, 239.5], [0, 0, 1]])
dist = np.array([-0.28, 0.08, 0, 0, 0])
P, _ = cv2.getOptimalNewCameraMatrix(K, dist, (640, 480), 0.0)
print("p of the rectified picture: fx %.2f fy %.2f cx %.2f cy %.2f" % (P[0, 0], P[1, 1], P[0, 2], P[1, 2]))

table = np.array([[0.35, 0.20], [0.70, -0.30], [0.80, 0.35], [0.42, -0.22]])
pixels = np.array([[168.5, 324.0], [471.7, 182.2], [157.0, 157.4], [470.8, 285.6]])
H = cv2.findHomography(table, pixels)[0]
print("findHomography:", " ".join(f"{v:.2f}" for v in H.ravel()))

R, t = np.diag([1.0, -1.0, -1.0]), np.array([-0.3, 0, 0.5])
E500 = np.array([[500.0, 0, 320], [0, 500, 240], [0, 0, 1]])
uv = cv2.projectPoints(np.array([[0.35, 0.025, 0.0]]), cv2.Rodrigues(R)[0], t, E500, None)[0].ravel()
print("projectPoints of the robot's point (0.35, 0.025, 0): %.1f %.1f" % tuple(uv))
square = np.array([[-1, 1, 0], [1, 1, 0], [1, -1, 0], [-1, -1, 0]]) * 0.025
R_true = cv2.Rodrigues(np.array([2.9, 0.2, 0.1]))[0]
seen = cv2.projectPoints(square, cv2.Rodrigues(R_true)[0], np.array([0.05, -0.025, 0.5]), E500, None)[0]
_, rvec, tvec = cv2.solvePnP(square, seen, E500, None, flags=cv2.SOLVEPNP_IPPE_SQUARE)
print("solvePnP gives the marker seen from the camera: %.3f %.3f %.3f" % tuple(tvec.ravel()))
