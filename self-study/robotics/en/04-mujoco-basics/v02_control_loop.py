# English rewrite of the course repository file src/04-mujoco-basics/v02_control_loop.py (instructor supplement, commit 8f282a7; not in the textbook repository)
"""Day-2 supplementary example: write a control loop yourself (slide 33, "control loop design").

Scene: a 1 kg weight at the end of a 0.5 m rod, one motor actuator on the shoulder hinge.
       For a motor, the ctrl value is the torque itself (Nm). Start level (0 deg) and lift to the 60 deg target.

Every step: (1) sense (read the angle) -> (2) decide (error) -> (3) command (torque) -> (4) advance (mj_step).
Result: near 60 deg at about 0.3 s, 56.1 deg after 2 s. The remaining 3.9 deg is due to gravity
        (the 2.74 Nm command is spent holding up the weight).

How to run (inside the 04-mujoco-basics folder):
    python v02_control_loop.py              # numbers + plot v02_control_loop.png
    python v02_control_loop.py --kp 200     # change kp and compare the sag
"""
import argparse

import mujoco
import numpy as np

# With the shoulder hinge axis along -y, a positive angle lifts the rod end up (+z)
XML = """
<mujoco model="control loop">
  <option timestep="0.002" gravity="0 0 -9.81"/>
  <worldbody>
    <light pos="0 -1 2" dir="0 0.5 -1"/>
    <body name="arm" pos="0 0 1">
      <joint name="shoulder" type="hinge" axis="0 -1 0"/>
      <geom type="capsule" fromto="0 0 0 0.5 0 0" size="0.01" mass="0"/>  <!-- rod: mass 0 -->
      <geom type="sphere" pos="0.5 0 0" size="0.04" mass="1"/>            <!-- weight 1 kg -->
    </body>
  </worldbody>
  <actuator>
    <motor name="shoulder_motor" joint="shoulder"/>   <!-- ctrl = torque (Nm) -->
  </actuator>
</mujoco>
"""


def make_scene() -> tuple[mujoco.MjModel, mujoco.MjData]:
    """Build the model and data of the rod-and-weight scene.

    Returns:
        Tuple (MjModel, MjData). The starting angle is 0 deg (level).
    """
    model = mujoco.MjModel.from_xml_string(XML)
    data = mujoco.MjData(model)
    return model, data


def control_loop(seconds: float = 2.0, target_deg: float = 60.0, kp: float = 40.0, kd: float = 4.0) -> dict:
    """Run a P-D control loop and record time, angle and torque at every step.

    Args:
        seconds: simulated time (seconds).
        target_deg: target angle (degrees).
        kp: torque (Nm) produced per 1 rad of error. Larger pushes harder.
        kd: opposing torque per 1 rad/s of angular velocity (a brake).

    Returns:
        Dict with keys "time", "angle_deg", "torque". Each value is a numpy array over the steps.
    """
    model, data = make_scene()
    target = np.deg2rad(target_deg)
    times, angles_deg, torques = [], [], []
    while data.time < seconds - 1e-9:
        angle = data.joint("shoulder").qpos[0]           # (1) sense: current angle
        angular_velocity = data.joint("shoulder").qvel[0]
        error = target - angle                           # (2) decide: difference from the target
        data.ctrl[0] = kp * error - kd * angular_velocity   # (3) command: compute the torque and set it
        mujoco.mj_step(model, data)                      # (4) advance: 0.002 s
        times.append(data.time)
        angles_deg.append(np.rad2deg(data.qpos[0]))
        torques.append(data.ctrl[0])
    return {"time": np.array(times), "angle_deg": np.array(angles_deg), "torque": np.array(torques)}


def save_plot(record: dict, target_deg: float, filename: str = "v02_control_loop.png") -> None:
    """Plot angle and torque against time and save it as a PNG.

    Args:
        record: the dict returned by control_loop().
        target_deg: target angle (degrees) drawn as a dashed line.
        filename: name of the file to save.
    """
    import matplotlib
    matplotlib.use("Agg")                          # save to a file only, no window
    import matplotlib.pyplot as plt
    plt.rcParams["axes.unicode_minus"] = False
    fig, (left, right) = plt.subplots(1, 2, figsize=(10, 4))
    left.plot(record["time"], record["angle_deg"], label="angle")
    left.axhline(target_deg, ls="--", color="gray", label="target")
    left.set(xlabel="time (s)", ylabel="angle (deg)", title="angle")
    left.legend()
    right.plot(record["time"], record["torque"], color="tab:orange")
    right.set(xlabel="time (s)", ylabel="torque (Nm)", title="motor command")
    fig.tight_layout()
    fig.savefig(filename, dpi=120)
    print("plot saved:", filename)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Rod-and-weight P-D control loop")
    parser.add_argument("--kp", type=float, default=40.0, help="torque per 1 rad of error (default 40)")
    parser.add_argument("--kd", type=float, default=4.0, help="brake strength (default 4)")
    args = parser.parse_args()

    record = control_loop(seconds=2.0, kp=args.kp, kd=args.kd)
    for t in [0.3, 1.0, 2.0]:
        i = int(round(t / 0.002)) - 1                # step index that matches t seconds
        print(f"{t:.1f} s | angle {record['angle_deg'][i]:5.1f} deg | torque {record['torque'][i]:6.2f} Nm")
    print(f"sag: {60 - record['angle_deg'][-1]:.1f} deg (due to gravity)")
    save_plot(record, 60.0)
