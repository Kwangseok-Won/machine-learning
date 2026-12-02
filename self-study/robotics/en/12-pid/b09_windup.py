# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c12/b09_windup.py
import matplotlib.pyplot as plt
import numpy as np

from pendulum_scene import run
from practical_pid import PracticalPID
from step_metrics import metrics_text, step_metrics

plt.rcParams["axes.unicode_minus"] = False


def log_integral_too(controller: PracticalPID, integral_terms: list[float]):
    """A wrapper that also records the integral term every time the controller is called."""
    def call(target_value: float, measured: float) -> float:
        torque = controller(target_value, measured)
        integral_terms.append(controller.integral_term)
        return torque
    return call


target, limit = np.deg2rad(150), 6.0            # almost to the top, with a small 6 N·m motor
fig, (top, bottom) = plt.subplots(2, 1, figsize=(7, 5), sharex=True)
for mode in ["none", "clamping", "back_calculation"]:
    controller = PracticalPID(30, 30, 5.7, period=0.01, output_limit=limit, windup=mode)
    integral_terms = []
    log = run(log_integral_too(controller, integral_terms), target, duration=5.0, torque_limit=limit)
    print(f"{mode:16s}: " + metrics_text(step_metrics(log["time"], log["angle"], 0.0, target))
          + f", highest {np.rad2deg(log['angle'].max()):5.1f} deg, largest integral term {max(integral_terms):5.1f} N·m")
    top.plot(log["time"], np.rad2deg(log["angle"]), label=f"anti-windup: {mode}")
    bottom.plot(log["time"], integral_terms, label=mode)
top.axhline(150, color="gray", linestyle="--", linewidth=1)
top.axhline(180, color="black", linestyle=":", linewidth=1)
top.set_ylabel("angle (deg)")
top.legend(fontsize=8, loc="lower right")
bottom.axhline(limit, color="gray", linestyle="--", linewidth=1)
bottom.set_ylabel("integral term (N·m)")
bottom.set_xlabel("time (s)")
fig.tight_layout()
fig.savefig("windup.png", dpi=200)
print("Saved: windup.png")
