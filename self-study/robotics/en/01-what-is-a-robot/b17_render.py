# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c01/b17_render.py (rewritten from the class version src/01-what-is-a-robot/b17_render.py at commit 5a0a40f, which differs from the textbook file only in the module name of the import line)
import matplotlib.pyplot as plt
import mujoco
import numpy as np

from box_scene import BOX_XML

model = mujoco.MjModel.from_xml_string(BOX_XML)
data = mujoco.MjData(model)
images = []
with mujoco.Renderer(model, 240, 320) as renderer:     # 240 pixels high, 320 wide. Draws without a window
    for t_end in [0.0, 0.3, 0.6]:
        while data.time < t_end - 1e-9:
            mujoco.mj_step(model, data)
        mujoco.mj_forward(model, data)             # recompute the positions of the current state before drawing
        renderer.update_scene(data, camera="side")
        images.append(renderer.render())              # RGB array of shape (height, width, 3)

print("Shape of one image:", images[0].shape, images[0].dtype)
plt.imsave("falling_box.png", np.hstack(images))   # join the three side by side and save
print("Saved: falling_box.png")
