# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c08/%EB%B0%94%ED%80%B4%EC%9E%A5%EB%A9%B4.py
"""Section 8.8 lab: a MuJoCo scene with a two-wheeled robot, a patch of ice and four landmarks at known positions."""
import mujoco
import numpy as np

from wheel_robot import LANDMARK_R, observe_landmark, wrap_angle

LANDMARKS = np.array([[-2.2, 2.6], [2.2, 2.6], [-2.2, -2.6], [2.2, -2.6]])   # landmark positions written on the map (m)
WHEEL_RADIUS, WHEEL_BASE = 0.05, 0.26           # dimensions the robot knows (m)
TICKS_PER_TURN = 4096                            # wheel encoder (the same tick count as the STS3215 of chapter 7)
DT, LANDMARK_PERIOD = 0.1, 0.5                    # odometry at 10 Hz, landmark measurements at 2 Hz
VIEW_RANGE, VIEW_HALF_ANGLE = 4.0, np.deg2rad(60)       # the range in which the camera recognizes a landmark

SCENE = """
<mujoco>
  <option timestep="0.002" integrator="implicitfast"/>
  <worldbody>
    <light pos="0 0 5"/>
    <geom type="plane" size="4 4 0.1" rgba="0.85 0.85 0.8 1"/>
    <geom name="ice" type="box" pos="1.2 1.2 0.0005" size="0.35 0.6 0.0005"
          friction="0.02 0.005 0.0001" priority="1" rgba="0.6 0.8 1 1"/>
    {landmarks}
    <body name="robot" pos="0 0 0.05">
      <freejoint/>
      <geom type="box" size="0.12 0.1 0.03" pos="0 0 0.02" mass="2" rgba="0.9 0.5 0.1 1"/>
      <geom type="sphere" size="0.02" pos="-0.1 0 -0.04" condim="1" mass="0.05"/>
      <body name="left_wheel" pos="0 0.13 0">
        <joint name="left" type="hinge" axis="0 1 0" armature="0.001"/>
        <geom type="cylinder" size="0.05 0.01" euler="90 0 0" mass="0.2" rgba="0.2 0.2 0.2 1"/>
      </body>
      <body name="right_wheel" pos="0 -0.13 0">
        <joint name="right" type="hinge" axis="0 1 0" armature="0.001"/>
        <geom type="cylinder" size="0.05 0.01" euler="90 0 0" mass="0.2" rgba="0.2 0.2 0.2 1"/>
      </body>
    </body>
  </worldbody>
  <actuator>
    <velocity name="left" joint="left" kv="2"/>
    <velocity name="right" joint="right" kv="2"/>
  </actuator>
  <sensor>
    <jointpos name="left" joint="left"/>
    <jointpos name="right" joint="right"/>
  </sensor>
</mujoco>
"""


def make_model() -> mujoco.MjModel:
    """Build the model with the landmark posts in it (decorations that nothing collides with)."""
    posts = "".join(f'<geom type="cylinder" pos="{x} {y} 0.25" size="0.06 0.25" contype="0" '
                    f'conaffinity="0" rgba="0.1 0.6 0.2 1"/>' for x, y in LANDMARKS)
    return mujoco.MjModel.from_xml_string(SCENE.replace("{landmarks}", posts))


def command(t: float) -> tuple[float, float]:
    """Figure-eight path: every 25 s it switches between a left and a right circle (radius 1.2 m). The speed surges up and down."""
    v = 0.3 + 0.15 * np.sin(3 * t)
    return v, (1 if (t // 25) % 2 == 0 else -1) * v / 1.2


def heading(data: mujoco.MjData) -> float:
    w, x, y, z = data.body("robot").xquat
    return float(np.arctan2(2 * (w * z + x * y), 1 - 2 * (y * y + z * z)))


def drive(seconds: float, rng: np.random.Generator) -> dict:
    """Drive the robot and record the true state, the distance and turn counted by the encoders, and the landmark measurements."""
    model = make_model()
    data = mujoco.MjData(model)
    mujoco.mj_forward(model, data)
    steps_per_sample = round(DT / model.opt.timestep)
    prev_ticks = np.zeros(2)
    log = {"time": [], "true": [], "odometry": [], "landmarks": []}
    for k in range(round(seconds / model.opt.timestep)):
        v, w = command(data.time)
        data.ctrl[:] = [(v - w * WHEEL_BASE / 2) / WHEEL_RADIUS, (v + w * WHEEL_BASE / 2) / WHEEL_RADIUS]
        mujoco.mj_step(model, data)
        if (k + 1) % steps_per_sample:
            continue
        mujoco.mj_forward(model, data)
        angles = np.array([data.sensor("left").data[0], data.sensor("right").data[0]])
        ticks = np.floor(angles / (2 * np.pi) * TICKS_PER_TURN)          # the encoder counts only completed ticks
        left, right = (ticks - prev_ticks) * 2 * np.pi / TICKS_PER_TURN * WHEEL_RADIUS
        prev_ticks = ticks
        true_state = np.array([*data.body("robot").xpos[:2], heading(data)])
        seen = []
        if round(data.time / DT) % round(LANDMARK_PERIOD / DT) == 0:
            for i, landmark in enumerate(LANDMARKS):
                z = observe_landmark(true_state, landmark) + rng.normal(0, np.sqrt(np.diag(LANDMARK_R)))
                if z[0] < VIEW_RANGE and abs(z[1]) < VIEW_HALF_ANGLE:
                    seen.append((i, np.array([z[0], wrap_angle(z[1])])))
        log["time"].append(data.time)
        log["true"].append(true_state)
        log["odometry"].append(((left + right) / 2, (right - left) / WHEEL_BASE))
        log["landmarks"].append(seen)
    log["true"] = np.array(log["true"])
    return log
