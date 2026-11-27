# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c04/b09_slope.py
import mujoco
import numpy as np

g, slope_deg = 9.81, 20
theta = np.deg2rad(slope_deg)
downhill = np.array([np.cos(theta), 0, -np.sin(theta)])   # direction down along the slope
normal = np.array([np.sin(theta), 0, np.cos(theta)])      # direction perpendicular to the slope surface
print(f"tan {slope_deg} deg = {np.tan(theta):.3f} (if the friction coefficient is larger, the box does not slide)")

for friction in [0.1, 0.3, 0.4, 0.6]:
    start = 0.1 * normal                          # lift the box center 0.1 m (half its side) off the surface
    xml = f"""
    <mujoco>
      <default><geom friction="{friction} 0.005 0.0001"/></default>
      <worldbody>
        <geom type="plane" size="5 5 0.1" euler="0 {slope_deg} 0"/>
        <body pos="{start[0]} 0 {start[2]}" euler="0 {slope_deg} 0">
          <freejoint/><geom type="box" size="0.1 0.1 0.1"/>
        </body>
      </worldbody>
    </mujoco>
    """
    model = mujoco.MjModel.from_xml_string(xml)
    data = mujoco.MjData(model)
    while data.time < 1.0 - 1e-9:
        mujoco.mj_step(model, data)
    distance = float((data.qpos[:3] - start) @ downhill)
    formula_accel = max(g * (np.sin(theta) - friction * np.cos(theta)), 0.0)   # while sliding a = g(sin(theta) - mu cos(theta))
    print(f"friction {friction}: in 1 s it slid {distance:.3f} m down (formula ½at² = {0.5 * formula_accel:.3f} m)")
