# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c15/b04_slip_sweep.py
import numpy as np

from gripper_test_scene import lift, make_bench, run_for

MASS, FRICTION = 0.2, 1.0                  # of the box friction 0.5 and the pad friction 1.0 the larger one is used
MIN_FORCE = MASS * 9.81 / (2 * FRICTION)
print(f"minimum grip force from the formula: {MIN_FORCE:.3f} N")


def try_lift(grip_force: float, option: str) -> float:
    """Grip, lift 6.5 cm in 1 s, wait 0.5 s, and return how far the box slid down inside the fingers (mm)."""
    model, data = make_bench(grip_force=grip_force, box_mass=MASS, option=option)
    data.ctrl[model.actuator("grip").id] = 0.0                  # the command is to close all the way
    run_for(model, data, 0.5)
    start_gap = data.site("tcp").xpos[2] - data.body("box").xpos[2]
    lift(model, data, 0.065)
    return (data.site("tcp").xpos[2] - data.body("box").xpos[2] - start_gap) * 1000


print("grip force | times the minimum | slip: default settings | elliptic cone + impratio=10")
for grip_force in [0.8, 0.95, 1.0, 1.1, 1.5, 3.0, 10.0]:
    default = try_lift(grip_force, "")
    elliptic = try_lift(grip_force, 'cone="elliptic" impratio="10"')
    print(f"   {grip_force:5.2f} N | {grip_force / MIN_FORCE:9.2f} times   | {np.round(default, 1):14.1f} mm      | {np.round(elliptic, 1):8.1f} mm")
