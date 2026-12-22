# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c09/b03_K_check.py
import mujoco
import numpy as np

from vision_scene import HEAD_FOVY, HEIGHT, WIDTH, T_world_camera, make_K, scene_xml

# Put five small beads on the table. We know their positions (world frame) exactly
beads_world = np.array([[0.35, 0.20, 0.76], [0.50, 0.0, 0.76], [0.70, -0.30, 0.76],
                        [0.80, 0.35, 0.76], [0.42, -0.22, 0.76]])
extra = "\n".join(f'<geom name="bead{i}" type="sphere" size="0.006" pos="{" ".join(map(str, p))}" rgba="1 1 1 1"/>'
                  for i, p in enumerate(beads_world))
model = mujoco.MjModel.from_xml_string(scene_xml(extra))
data = mujoco.MjData(model)
mujoco.mj_forward(model, data)
with mujoco.Renderer(model, HEIGHT, WIDTH) as renderer:
    renderer.enable_segmentation_rendering()       # each pixel records 'which geom it shows'
    renderer.update_scene(data, camera="head")
    seg = renderer.render()[..., 0]

K = make_K(HEAD_FOVY)
print("K =\n", np.round(K, 1))
T_camera_world = np.linalg.inv(T_world_camera(data, "head"))
for i, p in enumerate(beads_world):
    X, Y, Z = (T_camera_world @ [*p, 1.0])[:3]          # world -> camera optical coordinates
    u, v, _ = K @ [X / Z, Y / Z, 1.0]                   # projection
    rows, cols = np.nonzero(seg == model.geom(f"bead{i}").id)
    print(f"bead{i}: depth {Z:.3f}m, computed ({u:6.1f}, {v:6.1f}), in the image ({cols.mean():6.1f}, {rows.mean():6.1f})")
