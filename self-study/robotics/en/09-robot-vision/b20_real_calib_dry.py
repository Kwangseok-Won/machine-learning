# English rewrite of the course repository file src/09-robot-vision/b20_real_calib_dry.py (class file, commit 1143bf5; not in the textbook repository)
# Section 9.10: run real_calibration.py end to end without the hardware. Solve a fake record whose answer is known and compare with the truth
import tempfile
from pathlib import Path

import numpy as np

from aruco_marker import pose_difference
from fake_calib_record import TRUTH, make
from real_calibration import solve, static_transform_command

SHOULDER_ZERO_5 = np.array([0, 5, 0, 0, 0, 0.0])        # an arm whose joint 2 zero is 5 degrees off
SHOULDER_FLIPPED = np.array([1, -1, 1, 1, 1, 1.0])      # an arm whose joint 2 turns opposite to the DH
# (name, the convention the fake arm reads angles with, the convention told to solve)
cases = [("Joint angle noise 0.0 deg", dict(), dict()),
         ("Joint angle noise 0.3 deg", dict(angle_noise_deg=0.3), dict()),
         ("Joint angle noise 1.0 deg", dict(angle_noise_deg=1.0), dict()),
         ("Joint 2 zero off by 5 deg", dict(zero=SHOULDER_ZERO_5), dict()),
         ("Same arm, told through joint_zero", dict(zero=SHOULDER_ZERO_5), dict(zero=SHOULDER_ZERO_5)),
         ("Joint 2 direction reversed", dict(sign=SHOULDER_FLIPPED), dict())]

with tempfile.TemporaryDirectory() as tmp:
    for i, (name, arm_convention, told) in enumerate(cases):
        folder = Path(tmp) / f"record_{i}"
        make(folder, count=20, **arm_convention)
        r = solve(folder, **told)
        K, dist = np.array(r["K"]), np.array(r["dist"])
        position, angle = pose_difference(np.array(r["T_flange_camera"]), TRUTH["X"])
        print(f"## {name}: {r['count']} photos, reprojection {r['reprojection_px']:.3f}px")
        print(f"   fx {K[0, 0]:.1f} (true {TRUTH['K'][0, 0]:.1f}), k1 {dist[0]:.3f} (true {TRUTH['dist'][0]:.3f})")
        print(f"   Hand-eye error: position {position * 10:.1f}mm, orientation {angle:.2f}deg / board scatter (x y z) {' '.join(f'{v:.1f}' for v in r['board_scatter_mm'])}mm")
        if i == 0:
            command = static_transform_command(np.array(r["T_flange_camera"]))
            remaining = sorted(p.name for p in folder.iterdir() if p.suffix != ".png")
print("Left in the folder:", remaining)
print(command)
