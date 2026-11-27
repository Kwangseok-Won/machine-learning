# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c04/b02_first_scene.py
import mujoco

xml = """
<mujoco model="first scene">
  <option timestep="0.002" gravity="0 0 -9.81"/>
  <worldbody>
    <light pos="0 0 3" dir="0 0 -1"/>
    <geom name="floor" type="plane" size="2 2 0.1" rgba="0.8 0.8 0.8 1"/>
    <body name="ball" pos="0 0 1">
      <freejoint/>
      <geom name="ball_geom" type="sphere" size="0.1" rgba="0.9 0.3 0.2 1"/>
    </body>
  </worldbody>
</mujoco>
"""
model = mujoco.MjModel.from_xml_string(xml)
print("timestep      :", model.opt.timestep, "s")
print("gravity       :", model.opt.gravity)
print("bodies        :", model.nbody, "(including world)")
print("geoms         :", model.ngeom)
print("joints        :", model.njnt)
print("qpos length   :", model.nq, "/ qvel length:", model.nv)
print("ball mass     :", round(float(model.body("ball").mass[0]), 3), "kg")
