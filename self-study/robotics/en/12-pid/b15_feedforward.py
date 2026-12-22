# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c12/b15_feedforward.py
import mujoco
import numpy as np

from pendulum_scene import XML, run
from practical_pid import PracticalPID
from step_metrics import metrics_text, step_metrics


def gravity_model(mass_scale: float = 1.0):
    """A function that computes qfrc_bias at each angle with the pendulum model. mass_scale imitates a wrong model."""
    model = mujoco.MjModel.from_xml_string(XML)
    model.body_mass[1:] *= mass_scale
    data = mujoco.MjData(model)

    def gravity(angle: float) -> float:
        data.qpos[0], data.qvel[0] = angle, 0.0
        mujoco.mj_forward(model, data)
        return float(data.qfrc_bias[0])
    return gravity


def with_feedforward(controller: PracticalPID, gravity):
    """Compute in advance the torque it takes to hold the target pose and add it to the PID output."""
    return lambda target_value, measured: controller(target_value, measured, feedforward=gravity(target_value))


TARGET = np.deg2rad(60)
zone = np.deg2rad(5)                       # integral separation: integrate only while the error is within 5 deg
cases = {
    "PD                                           ": PracticalPID(30, 0, 5.7, 0.01),
    "PD + feedforward                             ": with_feedforward(PracticalPID(30, 0, 5.7, 0.01), gravity_model()),
    "PD + feedforward (mass 80%)                  ": with_feedforward(PracticalPID(30, 0, 5.7, 0.01), gravity_model(0.8)),
    "PID                                          ": PracticalPID(30, 30, 5.7, 0.01),
    "PID + feedforward (mass 80%)                 ": with_feedforward(PracticalPID(30, 30, 5.7, 0.01), gravity_model(0.8)),
    "PID + integral separation                    ": PracticalPID(30, 30, 5.7, 0.01, integral_zone=zone),
    "PID + integral separation + feedforward (80%)": with_feedforward(PracticalPID(30, 30, 5.7, 0.01, integral_zone=zone),
                                                                      gravity_model(0.8)),
}
for name, controller in cases.items():
    log = run(controller, TARGET, duration=4.0)
    print(f"{name}: " + metrics_text(step_metrics(log["time"], log["angle"], 0.0, TARGET)))
