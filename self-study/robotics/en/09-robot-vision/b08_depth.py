# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c09/b08_depth.py
import matplotlib.pyplot as plt
import mujoco
import numpy as np

from vision_scene import HEAD_FOVY, T_world_camera, capture, make_K, scene_xml

plt.rcParams["axes.unicode_minus"] = False

model = mujoco.MjModel.from_xml_string(scene_xml())
data = mujoco.MjData(model)
color, depth = capture(model, data, "head")
K = make_K(HEAD_FOVY)
T = T_world_camera(data, "head")

# A few pixels on the table top (height 0.75 m): compute directly where the ray meets the table plane, and compare
for u, v in [(320, 240), (40, 420), (560, 330)]:
    ray_camera = np.linalg.inv(K) @ [u, v, 1.0]               # a direction whose z component is 1
    ray_world = T[:3, :3] @ ray_camera
    s = (0.75 - T[2, 3]) / ray_world[2]                         # multiple of the ray that reaches height 0.75 m
    print(f"Pixel ({u:3d},{v:3d}): depth image {depth[v, u]:.4f}m | z component of the ray {s:.4f}m"
          f" | straight distance from the camera {s * np.linalg.norm(ray_camera):.4f}m")

fig, axes = plt.subplots(1, 2, figsize=(9, 3.4))
axes[0].imshow(color)
axes[0].set_title("Color image", fontsize=10)
im = axes[1].imshow(np.where(depth < 3, depth, np.nan), cmap="viridis")
axes[1].set_title("Depth image (m)", fontsize=10)
fig.colorbar(im, ax=axes[1], fraction=0.035)
for ax in axes:
    ax.axis("off")
fig.tight_layout()
fig.savefig("depth.png", dpi=200)
print("Saved: depth.png")
