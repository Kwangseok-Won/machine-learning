# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c12/b16_cascade.py
import matplotlib.pyplot as plt
import mujoco
import numpy as np

from pendulum_scene import XML
from practical_pid import PracticalPID

plt.rcParams["axes.unicode_minus"] = False

TARGET = np.deg2rad(120)
MAX_SPEED = 2.0                           # the fastest speed the outer loop may hand down (rad/s)


def cascade(duration: float = 3.0) -> dict[str, np.ndarray]:
    """Outer: 50 Hz position P -> target speed. Inner: 500 Hz speed PI -> torque."""
    model = mujoco.MjModel.from_xml_string(XML)
    data = mujoco.MjData(model)
    velocity_controller = PracticalPID(10.0, 200.0, 0.0, period=0.002, output_limit=50.0)
    log = {"time": [], "angle": [], "speed": [], "target_speed": []}
    for k in range(round(duration / 0.002)):
        if k % 10 == 0:                                    # the outer loop, every 0.02 s
            target_speed = np.clip(5.0 * (TARGET - data.qpos[0]), -MAX_SPEED, MAX_SPEED)
        data.ctrl[0] = velocity_controller(target_speed, data.qvel[0])   # the inner loop, every 0.002 s
        for name, value in zip(log, [k * 0.002, data.qpos[0], data.qvel[0], target_speed]):
            log[name].append(value)
        for _ in range(2):
            mujoco.mj_step(model, data)
    return {name: np.array(values) for name, values in log.items()}


def single_loop(duration: float = 3.0) -> dict[str, np.ndarray]:
    """For comparison: a single 100 Hz position PID sets the torque directly."""
    model = mujoco.MjModel.from_xml_string(XML)
    data = mujoco.MjData(model)
    controller = PracticalPID(30, 30, 5.7, period=0.01, output_limit=50.0)
    log = {"time": [], "angle": [], "speed": []}
    for k in range(round(duration / 0.01)):
        data.ctrl[0] = controller(TARGET, data.qpos[0])
        for name, value in zip(log, [k * 0.01, data.qpos[0], data.qvel[0]]):
            log[name].append(value)
        for _ in range(10):
            mujoco.mj_step(model, data)
    return {name: np.array(values) for name, values in log.items()}


fig, (top, bottom) = plt.subplots(2, 1, figsize=(7, 4.6), sharex=True)
for name, log in [("single PID", single_loop()), ("cascade (position P -> speed PI)", cascade())]:
    angle_deg = np.rad2deg(log["angle"])
    print(f"{name}: fastest {np.abs(log['speed']).max():.2f} rad/s, highest {angle_deg.max():6.2f} deg, "
          f"end {angle_deg[-1]:6.2f} deg")
    top.plot(log["time"], angle_deg, label=name)
    bottom.plot(log["time"], log["speed"], label=name)
bottom.plot(log["time"], log["target_speed"], color="gray", linestyle="--", linewidth=1, label="target speed from the outer loop")
top.axhline(120, color="gray", linestyle="--", linewidth=1)
top.set_ylabel("angle (deg)")
top.legend(fontsize=8, loc="lower right")
bottom.set_ylabel("angular velocity (rad/s)")
bottom.set_xlabel("time (s)")
bottom.legend(fontsize=8, loc="upper right")
fig.tight_layout()
fig.savefig("cascade.png", dpi=200)
print("Saved: cascade.png")
