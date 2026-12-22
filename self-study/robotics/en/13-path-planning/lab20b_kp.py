# English rewrite of the course repository file src/13-path-planning/lab20b_kp.py (session 20 lab answer, commit 5a0a40f; not in the textbook repository)
"""Session 20, lab 2 answer: change the kp of the position actuators from 50 to 200 and measure the tracking error.

lab_scene.XML(kp) takes kp, but execution_tools.execute uses the default of XML() (50). So this file swaps the name
XML in the execution_tools module for a function with kp fixed, and then executes (the original file is not edited).
"""
import numpy as np

import execution_tools
from lab_planner import plan
from lab_scene import XML

info, total_time, pose = plan(seed=0)
for kp in [50, 200]:
    execution_tools.XML = lambda kp=kp: XML(kp)                   # the XML() inside execute() builds the scene with this kp
    log = execution_tools.execute(pose, duration=total_time + 0.5)
    diff = np.rad2deg(np.abs(log["q"] - log["target"]).max(axis=0))
    print(f"kp {kp:3d}: difference between target and actual joints at most {diff.round(2)} deg, "
          f"smallest distance {log['distance'].min() * 1000:.1f} mm")
