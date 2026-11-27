# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c04/b14_actuators.py
import mujoco
import numpy as np

# Three rods lying on the floor (z-axis hinges, so gravity does not turn them), one actuator on each
rod = """
    <body name="{0}" pos="{1} 0 0.1">
      <joint name="{0}" type="hinge" axis="0 0 1"/>
      <geom type="capsule" fromto="0 0 0 0.3 0 0" size="0.02" mass="0.5"/>
    </body>"""
xml = f"""
<mujoco>
  <worldbody>{rod.format("m", 0)}{rod.format("p", 1)}{rod.format("v", 2)}
  </worldbody>
  <actuator>
    <motor    name="motor"    joint="m" gear="1"/>
    <position name="position" joint="p" kp="2"/>
    <velocity name="velocity" joint="v" kv="0.5"/>
  </actuator>
</mujoco>
"""
model = mujoco.MjModel.from_xml_string(xml)
data = mujoco.MjData(model)
for name in ["motor", "position", "velocity"]:
    a = model.actuator(name)
    print(f"{name:8s}: gain {a.gainprm[0]:4.1f}, bias {a.biasprm[:3]}")

data.ctrl[:] = [0.05, 1.0, 1.0]               # torque 0.05 Nm / target angle 1 rad / target velocity 1 rad/s
for t_end in [0.5, 1.0, 2.0]:
    while data.time < t_end - 1e-9:
        mujoco.mj_step(model, data)
    angles = data.qpos
    velocities = data.qvel
    print(f"{t_end:.1f} s | motor angle {angles[0]:5.2f} vel {velocities[0]:5.2f} | "
          f"position angle {angles[1]:5.2f} | velocity vel {velocities[2]:5.2f} | force {np.round(data.actuator_force, 3)}")
