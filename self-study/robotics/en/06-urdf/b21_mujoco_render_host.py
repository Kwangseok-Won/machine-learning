# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c06/b21_mujoco_render_host.py
import mujoco
import numpy as np
from PIL import Image

from arm_urdf import URDF

# Read the URDF as an MjSpec (an editable model blueprint) and add the floor, light and colours the URDF does not have
spec = mujoco.MjSpec.from_string(URDF())
spec.worldbody.add_light(pos=[0, -1, 2], dir=[0, 0.5, -1])
spec.worldbody.add_geom(type=mujoco.mjtGeom.mjGEOM_PLANE, size=[1, 1, 0.1], rgba=[0.9, 0.9, 0.9, 1])
for geom in spec.geoms:
    if geom.type == mujoco.mjtGeom.mjGEOM_CYLINDER:
        geom.rgba = [0.8, 0.5, 0.2, 1]
spec.body("link6").add_site(name="tip", pos=[0, 0, 0.05], size=[0.015, 0, 0], rgba=[0.1, 0.3, 0.9, 1])
spec.worldbody.add_geom(type=mujoco.mjtGeom.mjGEOM_SPHERE, size=[0.02, 0, 0], pos=[0.484, -0.155, 0.09],
                        rgba=[0.9, 0.1, 0.1, 1])                # the cup the wrist camera saw in section 6.7
model = spec.compile()
data = mujoco.MjData(model)

camera = mujoco.MjvCamera()
camera.lookat[:] = [0.25, 0.0, 0.25]
camera.distance, camera.azimuth, camera.elevation = 1.3, -100, -20
images = []
with mujoco.Renderer(model, 400, 400) as renderer:
    for q_deg in [[30, 45, 60, 0, 45, 0], [-20, 30, 70, 0, 60, 0]]:
        data.qpos[:] = np.deg2rad(q_deg)
        mujoco.mj_forward(model, data)
        renderer.update_scene(data, camera=camera)
        images.append(renderer.render())
        print(f"{q_deg} -> tip {np.round(data.site('tip').xpos, 3) + 0.0}")
Image.fromarray(np.hstack(images)).save("arm6_urdf_mujoco.png")
print("Saved: arm6_urdf_mujoco.png")
