# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c14/b13_scene_render.py
import matplotlib.pyplot as plt
import mujoco

from drive_scene import make_scene

model, data = make_scene((1.5, 1.5, 0.0))
camera = mujoco.MjvCamera()
camera.lookat[:] = [5.0, 3.6, 0.0]
camera.distance, camera.azimuth, camera.elevation = 12.0, 90, -62
with mujoco.Renderer(model, 480, 640) as renderer:
    renderer.update_scene(data, camera)
    plt.imsave("nav_scene.png", renderer.render())
print("Saved: nav_scene.png")
