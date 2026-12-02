# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c08/b18_scene_render.py
import matplotlib.pyplot as plt
import mujoco

from wheel_scene import make_model

model = make_model()
data = mujoco.MjData(model)
mujoco.mj_forward(model, data)
print("Number of joints:", model.njnt, "/ actuators:", [model.actuator(i).name for i in range(model.nu)])
print("Sensors:", [model.sensor(i).name for i in range(model.nsensor)])

camera = mujoco.MjvCamera()
camera.lookat[:] = [0, 0, 0]
camera.distance, camera.azimuth, camera.elevation = 8.0, 90, -50
with mujoco.Renderer(model, 480, 640) as renderer:
    renderer.update_scene(data, camera)
    plt.imsave("wheel_scene.png", renderer.render())
print("Saved: wheel_scene.png")
