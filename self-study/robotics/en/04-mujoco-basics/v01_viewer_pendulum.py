# English rewrite of the course repository file src/04-mujoco-basics/v01_viewer_pendulum.py (instructor supplement, commit 8f282a7; not in the textbook repository)
"""Day-2 supplementary example: watch the pendulum and the 2-joint arm in the MuJoCo interactive viewer.

Opens the textbook's b01_hello.py (pendulum) and arm_scene.py (2-joint arm on a table)
in a window so students can turn the view with the mouse and observe.

How to run:
    python v01_viewer_pendulum.py            # pendulum (a window opens)
    python v01_viewer_pendulum.py --arm      # the 2-joint arm on the table pushes the box
    python v01_viewer_pendulum.py --headless # no window, compute 5 seconds only (for tests)

On macOS, run it with mjpython instead of python, or the window will not open.
"""
import argparse
import time

import mujoco
import numpy as np

# Pendulum scene: the same structure as b01_hello.py plus a floor, a light and a string (capsule)
PENDULUM_XML = """
<mujoco model="pendulum">
  <option timestep="0.002"/>
  <worldbody>
    <light pos="0 0 3" dir="0 0 -1"/>
    <geom type="plane" size="1 1 0.1" rgba="0.85 0.85 0.85 1"/>
    <body pos="0 0 1">
      <joint name="pivot" type="hinge" axis="0 1 0"/>
      <geom type="capsule" fromto="0 0 0 0 0 -0.5" size="0.008" mass="0" rgba="0.4 0.4 0.4 1"/>  <!-- the string is only for looks, mass 0 -->
      <geom type="sphere" pos="0 0 -0.5" size="0.05" rgba="0.9 0.3 0.2 1"/>
    </body>
  </worldbody>
</mujoco>
"""


def make_scene(arm: bool) -> tuple[mujoco.MjModel, mujoco.MjData]:
    """Build the model and data of the chosen scene.

    Args:
        arm: True for the 2-joint arm on a table from arm_scene.py, False for the pendulum.

    Returns:
        Tuple (MjModel, MjData). The pendulum starts lifted to 90 degrees.
    """
    if arm:
        # arm_scene.py in the same folder (shared course module)
        from arm_scene import XML
        model = mujoco.MjModel.from_xml_string(XML)
        data = mujoco.MjData(model)
    else:
        model = mujoco.MjModel.from_xml_string(PENDULUM_XML)
        data = mujoco.MjData(model)
        data.qpos[0] = np.deg2rad(90)      # lift 90 degrees to the side, then let go
    mujoco.mj_forward(model, data)         # compute positions before drawing the first frame
    return model, data


def control(model: mujoco.MjModel, data: mujoco.MjData, arm: bool) -> None:
    """Control function called right before every step. In the arm scene it turns the shoulder slowly, like b24.

    Args:
        model: MuJoCo model (used to check the number of actuators).
        data: current state. ctrl is filled here.
        arm: whether this is the arm scene. The pendulum has no actuator, so nothing happens.
    """
    if arm and model.nu == 2:
        ratio = min(data.time / 2.0, 1.0)                     # 0 -> 1 over 2 seconds
        data.ctrl[:] = [np.deg2rad(100 * ratio), 0.0]         # shoulder target 0 -> 100 degrees


def run_headless(model: mujoco.MjModel, data: mujoco.MjData, arm: bool, seconds: float = 5.0) -> None:
    """Compute without the viewer. Use it to check the behaviour where there is no screen.

    Args:
        model: MuJoCo model.
        data: MuJoCo data.
        arm: whether this is the arm scene.
        seconds: simulated time (seconds).
    """
    while data.time < seconds - 1e-9:
        control(model, data, arm)
        mujoco.mj_step(model, data)
    mujoco.mj_forward(model, data)                            # bring xpos up to date before printing
    if arm:
        print(f"box position after {data.time:.1f} s:", np.round(data.body("block").xpos, 3))
    else:
        print(f"pendulum angle after {data.time:.1f} s: {np.rad2deg(data.qpos[0]):.1f} deg")


def run_with_viewer(model: mujoco.MjModel, data: mujoco.MjData, arm: bool) -> None:
    """Open the passive viewer and run the simulation at real-time speed.

    In the window: left drag = rotate, right drag = move, wheel = zoom,
    Space = pause, Backspace = reset. Closing the window ends the program.

    Args:
        model: MuJoCo model.
        data: MuJoCo data.
        arm: whether this is the arm scene.
    """
    import mujoco.viewer  # imported only on a computer with a screen
    with mujoco.viewer.launch_passive(model, data) as viewer:
        while viewer.is_running():
            start = time.time()
            control(model, data, arm)
            mujoco.mj_step(model, data)                       # advance one step (0.002 s)
            viewer.sync()                                     # show the new state in the window
            remaining = model.opt.timestep - (time.time() - start)
            if remaining > 0:
                time.sleep(remaining)                         # slow down to real time


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Watch the pendulum / 2-joint arm in the MuJoCo viewer")
    parser.add_argument("--arm", action="store_true", help="2-joint arm on a table")
    parser.add_argument("--headless", action="store_true", help="no window, compute 5 seconds only")
    args = parser.parse_args()

    model, data = make_scene(args.arm)
    if args.headless:
        run_headless(model, data, args.arm)
    else:
        run_with_viewer(model, data, args.arm)
