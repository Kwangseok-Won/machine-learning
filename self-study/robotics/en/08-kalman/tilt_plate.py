# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c08/%ED%9D%94%EB%93%A4%ED%8C%90.py
"""Chapter 8: a plate hanging on a hinge that tilts back and forth. The IMU sits 0.3 m above the hinge."""
import mujoco
import numpy as np

SCENE = """
<mujoco>
  <worldbody>
    <body name="plate" pos="0 0 0.5">
      <joint name="pitch" type="hinge" axis="0 1 0"/>
      <geom type="box" size="0.15 0.1 0.02" mass="1"/>
      <geom type="capsule" fromto="0 0 0 0 0 0.3" size="0.015" mass="0.2"/>
      <site name="imu" pos="0 0 0.3"/>
    </body>
  </worldbody>
  <actuator><motor joint="pitch"/></actuator>
  <sensor>
    <gyro name="gyro" site="imu"/>
    <accelerometer name="accel" site="imu"/>
  </sensor>
</mujoco>
"""
DT = 0.01                     # interval between sensor readings (100 Hz)


def target(t: float) -> tuple[float, float]:
    """Pitch angle and angular rate for the plate to follow. From 12 to 16 s it shakes fast."""
    angle = 0.3 * np.sin(0.5 * t)
    rate = 0.15 * np.cos(0.5 * t)
    if 12 <= t < 16:                         # the shaking starts at size 0, grows, and goes back to 0
        amp, amp_rate = 0.06 * np.sin(np.pi * (t - 12) / 4), 0.06 * np.pi / 4 * np.cos(np.pi * (t - 12) / 4)
        angle += amp * np.sin(10 * (t - 12))
        rate += amp_rate * np.sin(10 * (t - 12)) + 10 * amp * np.cos(10 * (t - 12))
    return angle, rate


def record(seconds: float = 30.0) -> dict[str, np.ndarray]:
    """Shake the plate and record the true pitch, gyro y and accelerometer x, z at 100 Hz (noise-free values)."""
    model = mujoco.MjModel.from_xml_string(SCENE)
    data = mujoco.MjData(model)
    steps_per_sample = round(DT / model.opt.timestep)
    log = {"time": [], "true_pitch": [], "gyro": [], "accel": []}
    for k in range(round(seconds / model.opt.timestep)):
        angle, rate = target(data.time)
        data.ctrl[0] = 8 * (angle - data.qpos[0]) + 0.8 * (rate - data.qvel[0])
        mujoco.mj_step(model, data)
        if (k + 1) % steps_per_sample == 0:
            mujoco.mj_forward(model, data)          # chapter 4, section 4.7: recompute the sensors for the finished step
            log["time"].append(data.time)
            log["true_pitch"].append(data.qpos[0])
            log["gyro"].append(data.sensor("gyro").data[1])
            log["accel"].append(data.sensor("accel").data[[0, 2]])
    return {name: np.array(values) for name, values in log.items()}


def add_sensor_errors(log: dict, rng: np.random.Generator, gyro_noise: float = 0.01,
                      gyro_bias: float = 0.02, accel_noise: float = 0.5) -> tuple[np.ndarray, np.ndarray]:
    """Add the noise (standard deviation) and bias of a cheap IMU to the clean log. Units are rad/s and m/s²."""
    n = len(log["time"])
    gyro = log["gyro"] + gyro_bias + rng.normal(0, gyro_noise, n)
    accel = log["accel"] + rng.normal(0, accel_noise, (n, 2))
    return gyro, accel


def accel_pitch(accel: np.ndarray) -> np.ndarray:
    """Pitch read from the direction of gravity (the formula of chapter 7, section 7.9). accel has the columns [x, z]."""
    return np.arctan2(-accel[..., 0], accel[..., 1])


def rms_deg(error_rad: np.ndarray) -> float:
    """Root mean square of the error, in degrees."""
    return float(np.rad2deg(np.sqrt(np.mean(np.square(error_rad)))))
