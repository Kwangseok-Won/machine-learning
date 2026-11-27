# English rewrite of the course repository file src/04-mujoco-basics/v05_pendulum_numbers.py (instructor supplement, commit 8f282a7; not in the textbook repository)
"""Day-2 supplementary example: check the numbers in the pendulum code (slide 8, "pendulum code").

Prints the numbers shown in the slide figure, using the same pendulum as b01_hello.py.
  - at 0 deg the ball is at (0, 0, 0.5) = 0.5 m below the pivot (0, 0, 1)
  - lifted to 90 deg the ball is at (-0.5, 0, 1)
  - 100 steps (0.2 s) after release the angle is 67.5 deg

How to run (inside the 04-mujoco-basics folder):
    python v05_pendulum_numbers.py
"""
import mujoco
import numpy as np

xml = """<mujoco><worldbody>
  <body pos="0 0 1">
    <joint type="hinge" axis="0 1 0"/>
    <geom type="sphere" pos="0 0 -0.5" size="0.05"/>
  </body></worldbody></mujoco>"""


def ball_position(angle_deg: float) -> np.ndarray:
    """Return the world position of the ball (geom) with the pendulum held at the given angle.

    Args:
        angle_deg: joint angle (degrees).

    Returns:
        (x, y, z) of the ball center.
    """
    model = mujoco.MjModel.from_xml_string(xml)
    data = mujoco.MjData(model)
    data.qpos[0] = np.deg2rad(angle_deg)
    mujoco.mj_forward(model, data)                   # positions only (time does not move)
    return data.geom_xpos[0].copy()


def release_and_step(start_deg: float = 90.0, n_steps: int = 100) -> tuple[float, np.ndarray]:
    """Lift the pendulum to the start angle, release it, and run n_steps steps.

    Args:
        start_deg: starting angle (degrees).
        n_steps: number of mj_step calls (1 step = 0.002 s).

    Returns:
        Tuple (angle in degrees, ball position).
    """
    model = mujoco.MjModel.from_xml_string(xml)
    data = mujoco.MjData(model)
    data.qpos[0] = np.deg2rad(start_deg)
    for _ in range(n_steps):
        mujoco.mj_step(model, data)
    mujoco.mj_forward(model, data)
    return float(np.rad2deg(data.qpos[0])), data.geom_xpos[0].copy()


if __name__ == "__main__":
    print("0 deg  ball position:", np.round(ball_position(0), 3))
    print("90 deg ball position:", np.round(ball_position(90), 3))
    angle, position = release_and_step()
    print(f"after 0.2 s: angle {angle:.1f} deg, ball position {np.round(position, 3)}")
