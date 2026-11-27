# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c04/b12_frames.py
import mujoco
from PIL import Image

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
    <camera name="front" pos="0 -2.2 0.6" xyaxes="1 0 0 0 0.15 1"/>
    <body pos="-0.6 0 1">
      <freejoint/>
      <geom type="sphere" size="0.1" rgba="0.9 0.3 0.2 1" solref="-10000 -10"/>
    </body>
  </worldbody>
</mujoco>
"""
model = mujoco.MjModel.from_xml_string(xml)
data = mujoco.MjData(model)
data.qvel[0] = 0.8                                # send it rolling to the right at 0.8 m/s

FPS = 30
frames, times = [], []
with mujoco.Renderer(model, 240, 320) as renderer:
    while data.time < 1.5:
        mujoco.mj_step(model, data)
        if len(frames) < data.time * FPS:             # take one picture every 1/30 s
            mujoco.mj_forward(model, data)            # bring positions up to the current state, then take it
            renderer.update_scene(data, camera="front")
            frames.append(renderer.render())
            times.append(data.time)
print("frames taken:", len(frames))

picked = [0, 9, 13, 18, 25, 44]
frame_grid([frames[i] for i in picked], [f"{times[i]:.2f} s" for i in picked], "bounce_frames.png")
print("saved: bounce_frames.png")

images = [Image.fromarray(f) for f in frames]
images[0].save("bounce.gif", save_all=True, append_images=images[1:], duration=1000 // FPS, loop=0)
print("saved: bounce.gif")
