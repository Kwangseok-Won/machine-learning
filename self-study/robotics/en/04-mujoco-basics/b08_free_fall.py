# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c04/b08_free_fall.py
import mujoco

g = 9.81
xml = """
<mujoco>
  <option timestep="{timestep}"/>
  <worldbody>
    <body pos="0 0 10"><freejoint/><geom type="sphere" size="0.1"/></body>
  </worldbody>
</mujoco>
"""
for timestep in [0.002, 0.001, 0.0005]:
    model = mujoco.MjModel.from_xml_string(xml.replace("{timestep}", str(timestep)))
    data = mujoco.MjData(model)
    while data.time < 1.0 - timestep / 2:         # up to 1 second
        mujoco.mj_step(model, data)
    t = data.time
    height_error_mm = (data.qpos[2] - (10 - 0.5 * g * t**2)) * 1000
    velocity_error = data.qvel[2] - (-g * t)
    print(f"timestep {timestep} s: height error {height_error_mm:6.3f} mm (predicted {-0.5 * g * timestep * t * 1000:6.3f} mm), "
          f"velocity error {abs(velocity_error):.1e} m/s")
