"""Record the runs that the slide figures replay, and write recorded.json.

The scenes fall, ball, bounce and sag show what the simulator computed in the class
examples, so their numbers come from the same models and loops:

  fall      src/01-what-is-a-robot/box_scene.py and b16_falling_box.py (a box dropped from 1 m)
  ball      src/04-mujoco-basics/b02_first_scene.py (a ball dropped from 1 m)
  bounce    src/04-mujoco-basics/b12_frames.py (46 frames at 30 fps)
  sag       src/04-mujoco-basics/v04_joint_vs_actuator.py (joints only against position actuators)
  feedback  src/01-what-is-a-robot/b05_paths_plot.py (seed 1) at five slip values, with the
            point robot of the English rewrite robotics/en/01-what-is-a-robot/point_robot.py
  reach     src/03-kinematics/b26_draw_line.py (pseudo-inverse and DLS with lambda 0.05), with
            robotics/en/03-kinematics/two_link.py. The pseudo-inverse spikes once the target leaves
            the reach, and the height of that spike depends on rounding: a browser's JavaScript gave
            314.1 rad/s where NumPy and the slide give 202.7, so the page replays this run.

Only the parts of each model that change the physics are copied here (no textures, lights
or cameras). Run it with a Python that has the course's MuJoCo (4.0.1):

    <python with mujoco> -X utf8 tools/record_scenes.py            # writes ../recorded.json
    <python with mujoco> -X utf8 tools/record_scenes.py --check    # compares with the file, writes nothing
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np

import mujoco

OUT = Path(__file__).resolve().parent.parent / "recorded.json"
POINT_ROBOT = Path(__file__).resolve().parents[3] / "robotics" / "en" / "01-what-is-a-robot"
FEEDBACK_SLIPS = [0.0, 0.1, 0.2, 0.3, 0.4]
TWO_LINK = Path(__file__).resolve().parents[3] / "robotics" / "en" / "03-kinematics"

FALL_XML = """
<mujoco>
  <option timestep="0.002" gravity="0 0 -9.81"/>
  <worldbody>
    <geom type="plane" size="5 5 0.1"/>
    <body pos="0 0 1">
      <freejoint/>
      {geom}
    </body>
  </worldbody>
</mujoco>
"""
FALL_GEOMS = {
    "box": '<geom type="box" size="0.1 0.1 0.1"/>',
    "ball": '<geom type="sphere" size="0.1"/>',
}

BOUNCE_XML = """
<mujoco>
  <worldbody>
    <geom type="plane" size="1.5 1.5 0.1"/>
    <body pos="-0.6 0 1">
      <freejoint/>
      <geom type="sphere" size="0.1" solref="-10000 -10"/>
    </body>
  </worldbody>
</mujoco>
"""
BOUNCE_PICKED = [0, 9, 13, 18, 25, 44]          # the six frames of the book figure bounce_frames.png

SAG_XML = """
<mujoco>
  <option timestep="0.002" integrator="implicitfast"/>
  <worldbody>
    <geom type="plane" size="2 2 0.1"/>
    <geom type="box" pos="0 0 0.4" size="0.04 0.04 0.4"/>
    <body pos="0 0 0.85">
      <joint name="shoulder" type="hinge" axis="0 -1 0" damping="0.05"/>
      <geom type="capsule" fromto="0 0 0 0.3 0 0" size="0.025" mass="0.5"/>
      <body pos="0.3 0 0">
        <joint name="elbow" type="hinge" axis="0 -1 0" damping="0.05"/>
        <geom type="capsule" fromto="0 0 0 0.25 0 0" size="0.022" mass="0.3"/>
        <geom type="sphere" pos="0.25 0 0" size="0.035" mass="0.2"/>
      </body>
    </body>
  </worldbody>
  {actuators}
</mujoco>
"""
SAG_ACTUATORS = ('<actuator><position joint="shoulder" kp="60" dampratio="1"/>'
                 '<position joint="elbow" kp="30" dampratio="1"/></actuator>')


def record_fall(geom: str) -> list[list[float]]:
    """Height and vertical velocity of the body every 0.01 s for 0.6 s (61 samples)."""
    model = mujoco.MjModel.from_xml_string(FALL_XML.replace("{geom}", geom))
    data = mujoco.MjData(model)
    samples = [[float(data.qpos[2]), float(data.qvel[2])]]
    for step in range(1, 301):
        mujoco.mj_step(model, data)
        if step % 5 == 0:
            samples.append([round(float(data.qpos[2]), 4), round(float(data.qvel[2]), 3)])
    return samples


def record_bounce() -> dict:
    """The loop of b12_frames.py: one frame whenever the count falls behind time * 30."""
    model = mujoco.MjModel.from_xml_string(BOUNCE_XML)
    data = mujoco.MjData(model)
    data.qvel[0] = 0.8
    frames, path = [], [[round(float(data.qpos[0]), 4), round(float(data.qpos[2]), 4)]]
    step = 0
    while data.time < 1.5:
        mujoco.mj_step(model, data)
        step += 1
        if len(frames) < data.time * 30:
            frames.append([round(float(data.time), 3), round(float(data.qpos[0]), 4), round(float(data.qpos[2]), 4)])
        if step % 5 == 0:
            path.append([round(float(data.qpos[0]), 4), round(float(data.qpos[2]), 4)])
    return {"frames": frames, "path": path, "picked": BOUNCE_PICKED}


def record_sag(motors: bool) -> list[list[float]]:
    """Shoulder and elbow angles (degrees) every 0.02 s for 1 s (51 samples)."""
    model = mujoco.MjModel.from_xml_string(SAG_XML.replace("{actuators}", SAG_ACTUATORS if motors else ""))
    data = mujoco.MjData(model)
    samples = [[0.0, 0.0]]
    step = 0
    while data.time < 1.0 - 1e-9:
        if model.nu:
            data.ctrl[:] = [0.0, 0.0]
        mujoco.mj_step(model, data)
        step += 1
        if step % 10 == 0:
            samples.append([round(float(angle), 2) for angle in np.rad2deg(data.qpos)])
    return samples


def record_feedback() -> dict:
    """The loops of b05_paths_plot.py with a fresh generator (seed 1) for every slip value."""
    sys.path.insert(0, str(POINT_ROBOT))
    from point_robot import MAX_SPEED, measure_position, move

    def rounded(points: list) -> list[list[float]]:
        return [[round(float(v), 3) + 0.0 for v in point] for point in points]

    start, goal = np.array([0.0, 0.0]), np.array([2.0, 1.0])
    period, gain, noise = 0.1, 1.5, 0.02
    direction = (goal - start) / np.linalg.norm(goal - start)
    runs = []
    for slip in FEEDBACK_SLIPS:
        rng = np.random.default_rng(1)
        open_path = [start]
        for _ in range(45):
            open_path.append(move(open_path[-1], direction * MAX_SPEED, period, rng, slip))
        closed_path, measured = [start], []
        for _ in range(80):
            measured.append(measure_position(closed_path[-1], rng, noise))
            closed_path.append(move(closed_path[-1], gain * (goal - measured[-1]), period, rng, slip))
        runs.append({"slip": slip, "open": rounded(open_path), "closed": rounded(closed_path),
                     "measured": rounded(measured)})
    return {"seed": 1, "runs": runs}


def record_reach() -> dict:
    """The loop of b26_draw_line.py: joint angles (rad) and the fastest joint speed (rad/s) every 0.01 s."""
    sys.path.insert(0, str(TWO_LINK))
    from two_link import forward_kinematics2, inverse_kinematics2, jacobian2

    dt = 0.01
    times = np.arange(0, 5, dt)
    start, velocity = np.array([0.3, 0.1]), np.array([0.1, 0.0])
    targets = start + np.outer(times, velocity)
    runs = []
    for lambda_ in (0.0, 0.05):
        q = inverse_kinematics2(start)[0]
        angles, speeds, tips = [], [], []
        for target in targets:
            v = velocity + 5.0 * (target - forward_kinematics2(q))
            J = jacobian2(q)  # noqa: N806
            qdot = J.T @ np.linalg.solve(J @ J.T + lambda_**2 * np.eye(2), v)
            q = q + qdot * dt
            tips.append(forward_kinematics2(q))
            angles.append([round(float(a), 5) + 0.0 for a in q])
            speeds.append(round(float(np.abs(qdot).max()), 1))
        farthest = float(np.abs(np.array(tips)[:, 1] - 0.1).max()) * 1000
        print(f"reach: lambda {lambda_}: fastest joint speed {max(speeds):.1f} rad/s, farthest from the line {farthest:.1f} mm")
        runs.append({"lambda": lambda_, "q": angles, "speed": speeds})
    return {"dt": dt, "runs": runs}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="compare with recorded.json and write nothing")
    args = parser.parse_args()
    recorded = {
        "mujoco": mujoco.__version__,
        "fall": {name: record_fall(geom) for name, geom in FALL_GEOMS.items()},
        "bounce": record_bounce(),
        "sag": {"joints": record_sag(False), "actuators": record_sag(True)},
        "feedback": record_feedback(),
        "reach": record_reach(),
    }
    text = json.dumps(recorded, separators=(",", ":")) + "\n"
    bounce, sag = recorded["bounce"], recorded["sag"]
    print(f"fall: box {recorded['fall']['box'][30]} and ball {recorded['fall']['ball'][30]} at 0.3 s")
    print(f"bounce: {len(bounce['frames'])} frames, last {bounce['frames'][-1]}")
    print(f"sag: joints only {sag['joints'][-1]}, actuators {sag['actuators'][-1]} after 1 s")
    for run in recorded["feedback"]["runs"]:
        print(f"feedback: slip {run['slip']} open end {run['open'][-1]}, closed end {run['closed'][-1]}")
    if args.check:
        same = OUT.read_text(encoding="utf-8") == text
        print("OK: recorded.json is up to date" if same else "DIFFERENT: recorded.json is not what this run gives")
        return 0 if same else 1
    OUT.write_text(text, encoding="utf-8", newline="\n")
    print(f"OK: wrote {OUT.name} ({len(text)} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
