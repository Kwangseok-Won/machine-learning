# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c11/b02_room_render.py
import matplotlib.pyplot as plt
import mujoco
import numpy as np

from drive_data import START_POSE
from room_scene import make_room, place_robot

model, data = make_room()
place_robot(model, data, START_POSE)
print("Geoms:", model.ngeom, "/ bodies:", model.nbody, "/ mocap bodies:", model.nmocap)

images = []
with mujoco.Renderer(model, 480, 600) as renderer:
    for azimuth, elevation, distance in [(90, -90, 12.5), (60, -40, 11.5)]:    # straight from above, then at a slant
        camera = mujoco.MjvCamera()
        camera.lookat[:] = [5, 4, 0]
        camera.azimuth, camera.elevation, camera.distance = azimuth, elevation, distance
        renderer.update_scene(data, camera=camera)
        images.append(renderer.render())
plt.imsave("room.png", np.hstack(images))
print("Saved: room.png")
