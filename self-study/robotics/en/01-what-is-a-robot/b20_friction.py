# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c01/b20_friction.py
import mujoco

GRAVITY = 9.81
for friction in [1.0, 0.5, 0.2]:
    # Push a box that rests on the floor sideways at 1 m/s. Only the sliding friction coefficient changes
    # (MuJoCo uses the larger value of the two touching objects, so the floor and the box get the same value)
    xml = f"""
    <mujoco>
      <worldbody>
        <geom type="plane" size="5 5 0.1" friction="{friction}"/>
        <body pos="0 0 0.1"><freejoint/>
          <geom type="box" size="0.1 0.1 0.1" friction="{friction}"/></body>
      </worldbody>
    </mujoco>"""
    model = mujoco.MjModel.from_xml_string(xml)
    data = mujoco.MjData(model)
    data.qvel[0] = 1.0
    while data.time < 2.0:
        mujoco.mj_step(model, data)
    formula = 1.0 ** 2 / (2 * friction * GRAVITY)             # distance slid until it stops = speed^2 / (2 * friction * gravity)
    print(f"Friction coefficient {friction}: slid {data.qpos[0]:.3f} m (formula {formula:.3f} m)")
