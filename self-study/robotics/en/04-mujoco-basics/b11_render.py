# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c04/b11_render.py
import mujoco

from frame_tools import frame_grid

xml = """
<mujoco>
  <asset>
    <texture type="skybox" builtin="gradient" rgb1="0.95 0.95 1" rgb2="0.6 0.7 0.8" width="256" height="256"/>
    <texture name="grid" type="2d" builtin="checker" rgb1="0.25 0.3 0.35" rgb2="0.75 0.75 0.75"
             width="256" height="256"/>
    <material name="floor_mat" texture="grid" texrepeat="6 6"/>
  </asset>
  <worldbody>
    <light pos="0 0 3" dir="0 0 -1"/>
    <geom type="plane" size="1.5 1.5 0.1" material="floor_mat"/>
    <camera name="front" pos="0 -2.2 0.9" xyaxes="1 0 0 0 0.35 1"/>
    <body pos="-0.3 0 0.1"><geom type="box" size="0.1 0.1 0.1" rgba="0.2 0.5 0.9 1"/></body>
    <body pos="0.3 0 0.15"><geom type="sphere" size="0.15" rgba="0.9 0.3 0.2 1"/></body>
  </worldbody>
</mujoco>
"""
model = mujoco.MjModel.from_xml_string(xml)
data = mujoco.MjData(model)
mujoco.mj_forward(model, data)                    # compute positions before rendering

with mujoco.Renderer(model, 240, 320) as renderer:    # height 240, width 320 pixels
    renderer.update_scene(data, camera="front")       # with the camera placed in the scene
    front = renderer.render()
    print("image:", front.shape, front.dtype)

    free_camera = mujoco.MjvCamera()               # a camera that moves freely outside the scene
    free_camera.lookat[:] = [0, 0, 0.1]            # point to look at
    free_camera.distance = 2.0                     # distance from that point (m)
    free_camera.azimuth = 45                       # horizontal turn angle (deg)
    free_camera.elevation = -35                    # look-down angle (deg)
    renderer.update_scene(data, camera=free_camera)
    oblique = renderer.render()

titles = ["scene camera 'front'", "free camera (azimuth 45 deg, elevation -35 deg)"]
frame_grid([front, oblique], titles, "render_cameras.png", cols=2)
print("saved: render_cameras.png")
