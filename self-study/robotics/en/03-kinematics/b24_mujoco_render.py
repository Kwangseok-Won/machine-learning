# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c03/b24_mujoco_render.py
import mujoco
import numpy as np
from PIL import Image

from arm_model import MJCF

model = mujoco.MjModel.from_xml_string(MJCF())
data = mujoco.MjData(model)
camera = mujoco.MjvCamera()
camera.lookat[:] = [0.15, 0.1, 0.35]        # point the camera looks at
camera.distance, camera.azimuth, camera.elevation = 1.6, -120, -15

images = []
with mujoco.Renderer(model, 400, 400) as renderer:
    for q_deg in [[0, 0, 0, 0, 0, 0], [30, 45, 60, 0, 45, 0]]:
        data.qpos[:] = np.deg2rad(q_deg)
        mujoco.mj_forward(model, data)
        renderer.update_scene(data, camera=camera)
        images.append(renderer.render())
        print(f"{q_deg} -> tip (site) position {np.round(data.site('tip').xpos, 3) + 0.0}")
Image.fromarray(np.hstack(images)).save("arm6_mujoco.png")
print("saved: arm6_mujoco.png")
