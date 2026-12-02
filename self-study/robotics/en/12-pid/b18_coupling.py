# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c12/b18_coupling.py
import numpy as np

from practical_pid import PracticalPID
from vertical_arm import TORQUE_LIMIT, run


def target(t: float) -> np.ndarray:
    """At 0.5 s, lift only the shoulder from -90 deg (hanging) to 0 deg (level). The elbow target stays at 0 deg throughout."""
    return np.deg2rad([-90 if t < 0.5 else 0, 0])


zone = np.deg2rad(5)
for name, comp in [("per-joint PID", False), ("per-joint PID + gravity comp + integral separation", True)]:
    controllers = [PracticalPID(40, 40, 4, 0.01, output_limit=TORQUE_LIMIT[0], integral_zone=zone if comp else np.inf),
                   PracticalPID(15, 15, 1, 0.01, output_limit=TORQUE_LIMIT[1], integral_zone=zone if comp else np.inf)]
    log = run(controllers, target, duration=2.5, gravity_comp=comp)
    elbow_deg = np.rad2deg(log["angle"][:, 1])
    after_lift = log["time"] >= 0.5
    print(f"{name}: elbow before the lift {np.abs(elbow_deg[~after_lift]).max():.2f} deg, "
          f"widest swing during the lift {elbow_deg[after_lift].min():6.2f} deg to {elbow_deg[after_lift].max():5.2f} deg, "
          f"end {elbow_deg[-1]:5.2f} deg")
