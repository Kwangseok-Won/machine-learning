# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c01/b16_falling_box.py (rewritten from the class version src/01-what-is-a-robot/b16_falling_box.py at commit 5a0a40f, which differs from the textbook file only in the module name of the import line)
import mujoco

from box_scene import BOX_XML

model = mujoco.MjModel.from_xml_string(BOX_XML)
data = mujoco.MjData(model)
GRAVITY = 9.81

print("One simulation step:", model.opt.timestep, "s")
for t_end in [0.0, 0.2, 0.4, 0.6, 1.0]:
    while data.time < t_end - 1e-9:
        mujoco.mj_step(model, data)              # advance the physics by one step (0.002 s)
    height = data.qpos[2]                          # height (z) of the box center
    formula = max(1 - 0.5 * GRAVITY * t_end ** 2, 0.1)   # free-fall formula (it stops at 0.1 once it touches the floor)
    print(f"{t_end:.1f} s: box center height {height:.3f} m (formula {formula:.3f} m)")
