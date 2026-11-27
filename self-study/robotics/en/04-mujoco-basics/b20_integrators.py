# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c04/b20_integrators.py
import mujoco

# Hold a 1 kg ball at 0.1 m with a position actuator. kv (velocity damping) is large and the timestep is a large 0.01 s
xml = """
<mujoco>
  <option timestep="0.01" integrator="{integrator}" gravity="0 0 0"/>
  <worldbody>
    <body>
      <joint name="slide" type="slide" axis="1 0 0"/>
      <geom type="sphere" size="0.05" mass="1"/>
    </body>
  </worldbody>
  <actuator><position joint="slide" kp="100" kv="{kv}"/></actuator>
</mujoco>
"""
for kv in [20, 300]:
    for integrator in ["Euler", "implicitfast", "RK4"]:
        model = mujoco.MjModel.from_xml_string(xml.replace("{integrator}", integrator).replace("{kv}", str(kv)))
        data = mujoco.MjData(model)
        data.ctrl[0] = 0.1
        while data.time < 2:
            mujoco.mj_step(model, data)
        n_warnings = data.warning[mujoco.mjtWarning.mjWARN_BADQACC].number    # number of instability warnings
        print(f"kv={kv:3d}, {integrator:12s}: position after 2 s {data.qpos[0]:.4f} m, instability warnings {n_warnings}")
