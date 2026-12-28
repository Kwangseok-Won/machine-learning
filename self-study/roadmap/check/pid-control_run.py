"""The runs in MuJoCo behind the lesson pid-control, on the pendulum and the arm of the chapter 12 page (needs mujoco, seconds).

    python check/pid-control_run.py > check/pid-control_runs.txt

It takes the page's own modules (robotics/en/12-pid: pendulum_scene, pid, practical_pid, vertical_arm) and the page's gains.
"""
import sys
from pathlib import Path

import mujoco
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / "robotics" / "en" / "12-pid"))
import pendulum_scene  # noqa: E402
from pid import PID  # noqa: E402
from practical_pid import PracticalPID  # noqa: E402
from vertical_arm import TORQUE_LIMIT  # noqa: E402
from vertical_arm import run as run_arm  # noqa: E402

J, MGL, GOAL = 0.2515, 4.9295, np.deg2rad(60)


def progress(shape: str, s: float) -> tuple[float, float, float]:
    """Share of the way, its rate and the rate of the rate, against the share s of the time."""
    if shape == "step":
        return float(s >= 0), 0.0, 0.0
    if not 0 <= s < 1:
        return float(s >= 1), 0.0, 0.0
    if shape == "ramp":
        return s, 1.0, 0.0
    return 10 * s**3 - 15 * s**4 + 6 * s**5, 30 * s**2 * (1 - s)**2, 60 * s * (1 - s) * (1 - 2 * s)


def pendulum(target, law, duration, period=0.01):
    """The page's pendulum with a law(tick, target, angle, rate of the angle) that is asked every period."""
    state = {"tick": 0, "angle": 0.0, "goal": 0.0}

    def controller(goal, angle):
        k = state["tick"]
        torque = law(k, goal, angle, (angle - state["angle"]) / period, (goal - state["goal"]) / period)
        state.update(tick=k + 1, angle=angle, goal=goal)
        return torque
    return pendulum_scene.run(controller, target, duration=duration, period=period, torque_limit=1e6)


def jump(torque: np.ndarray) -> float:
    return float(np.abs(np.diff(torque, prepend=0.0)).max())


print("moving target, pendulum, 60 deg in 1 s, PD 30 5.7, 100 Hz")
for shape in ("ramp", "minimum_jerk"):
    for name, g, v, a in (("PD", 0, 0, 0), ("+gravity", 1, 0, 0), ("+speed", 1, 1, 0), ("+acceleration", 1, 1, 1)):
        def law(k, goal, angle, rate, _, g=g, v=v, a=a, shape=shape):
            _, p1, p2 = progress(shape, k * 0.01)
            return 30 * (goal - angle) - 5.7 * rate + g * MGL * np.sin(goal) + v * 5.7 * GOAL * p1 + a * J * GOAL * p2
        log = pendulum(lambda t, shape=shape: GOAL * progress(shape, t)[0], law, 3.0)
        behind = np.rad2deg(log["target"] - log["angle"])
        print(f"{shape} {name} worst {np.abs(behind).max():.2f} end {abs(behind[-1]):.2f} jump {jump(log['request']):.2f}")

print("gain ki from 30 to 60 at 4 s, pendulum at 60 deg")
for name, controller in (("sum of errors", PID(30, 30, 5.7, 0.01)), ("sum of products", PracticalPID(30, 30, 5.7, 0.01))):
    count = {"k": 0}

    def change(goal, angle, controller=controller, count=count):
        if count["k"] == 400:
            controller.ki = 60
        count["k"] += 1
        return controller(goal, angle)
    log = pendulum_scene.run(change, GOAL, duration=8.0)
    print(f"{name} highest {np.rad2deg(log['angle'][400:].max()):.1f} jump {abs(log['request'][400] - log['request'][399]):.2f}")

print("targets at 30 Hz, pendulum, 1000 Hz")
for name, joined, of_error in (("stairs error", 0, 1), ("stairs angle", 0, 0), ("lines error", 1, 1), ("lines angle", 1, 0)):
    def goal_at(t, joined=joined):
        n, rest = divmod(round(t * 1000) * 30, 1000)
        now, before = (GOAL * progress("minimum_jerk", i / 30)[0] for i in (n, max(n - 1, 0)))
        return before + (now - before) * rest / 1000 if joined else now

    def law(k, goal, angle, rate, goal_rate, of_error=of_error):
        return 30 * (goal - angle) + 5.7 * (of_error * goal_rate - rate) + MGL * np.sin(goal)
    log = pendulum(goal_at, law, 2.0, period=0.001)
    print(f"{name} jump {jump(log['request']):.2f}")

print("stiff gains at a slow rate, pendulum to 60 deg at once, motor limit 50, PD")
for kp in (30, 200):
    kd = round(2 * np.sqrt(J * (kp + MGL / 2)), 1)
    for period in (0.001, 0.033):
        state = {"angle": 0.0}

        def law(goal, angle, state=state, kp=kp, kd=kd, period=period):
            torque = kp * (goal - angle) - kd * (angle - state["angle"]) / period
            state["angle"] = angle
            return torque
        log = pendulum_scene.run(law, GOAL, duration=20.0, period=period)
        late = np.rad2deg(log["angle"][log["time"] >= 3])
        print(f"kp {kp} kd {kd} period {period} ratio {kd * period / J:.2f} from 3 to 20 s {late.min():.1f} to {late.max():.1f}")

print("elbow while the shoulder rises 90 deg, arm of b18")
zone = np.deg2rad(5)
pushes, plain_step = [], mujoco.mj_step


def step_and_note(model, data):
    """One step, and the shoulder's acceleration in it (every 1 ms)."""
    plain_step(model, data)
    pushes.append(data.qacc[0])


mujoco.mj_step = step_and_note
for shape, seconds in (("step", 0.5), ("ramp", 0.5), ("minimum_jerk", 0.5), ("minimum_jerk", 0.8), ("minimum_jerk", 1.0), ("ramp", 1.0)):
    for comp in (False, True):
        z = zone if comp else np.inf
        controllers = [PracticalPID(40, 40, 4, 0.01, output_limit=TORQUE_LIMIT[0], integral_zone=z),
                       PracticalPID(15, 15, 1, 0.01, output_limit=TORQUE_LIMIT[1], integral_zone=z)]
        pushes.clear()
        log = run_arm(controllers, lambda t, a=shape, b=seconds: np.deg2rad([-90 + 90 * progress(a, (t - 0.5) / b)[0], 0]), 2.5, gravity_comp=comp)
        after = log["time"] >= 0.5
        elbow = np.rad2deg(log["angle"][after, 1])
        push = np.abs(np.convolve(pushes, np.ones(40) / 40, "valid")).max()          # the mean over 0.04 s
        spike = np.abs(pushes).max()                                                 # the largest of a single step
        print(f"{shape} {seconds} {'compensated' if comp else 'pid'} elbow {elbow.min():.2f} to {elbow.max():.2f} shoulder acceleration {push:.0f} spike {spike:.0f}")
print(f"mujoco {mujoco.__version__} numpy {np.__version__}")
