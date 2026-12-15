# English rewrite of src/SLAM12_수업자료/build-src/vol3/v3c11/c09_grid_evidence.py (course repository, untracked; not in the textbook repository)
# SLAM in 12 periods, period 9, run it yourself: what happens to the cell of a passing person as the free evidence changes? Which poses draw a map with the walls in place?
import numpy as np
from scipy.ndimage import distance_transform_edt

import grid_tools
from drive_data import drive_log
from grid_tools import OCCUPIED_EVIDENCE, build_map, to_probability
from icp_tools import icp
from pose_tools import chain_poses, compose_pose, matrix_pose, pose_matrix

print("1) The cell of a person passing (FFOOFFF), by the free evidence")
for free_evidence in [-0.2, -0.4, -0.85]:                                # -0.4 is the value in grid_tools.py
    value, history = 0.0, []
    for obs in "FFOOFFF":
        value += OCCUPIED_EVIDENCE if obs == "O" else free_evidence
        history.append(f"{to_probability(value):.2f}")
    print(f"  free evidence {free_evidence:5.2f}: {' -> '.join(history)}")

print("\n2) Which poses inserted the 85 scans (share of the true map's wall cells drawn within 10 cm)")
true_poses, wheel_increments, scans = drive_log()
icp_poses = [true_poses[0]]
for k, increment in enumerate(wheel_increments):
    T, _ = icp(scans[k + 1], scans[k], pose_matrix(increment))
    icp_poses.append(compose_pose(icp_poses[-1], matrix_pose(T)))
true_occupied = build_map(true_poses, scans).probability() > 0.65
for name, poses in [("true poses", true_poses), ("wheel odometry", chain_poses(true_poses[0], wheel_increments)),
                    ("scan matching", np.array(icp_poses))]:
    prob = build_map(poses, scans).probability()
    dist_to_wall = distance_transform_edt(~(prob > 0.65)) * grid_tools.RESOLUTION
    print(f"  {name:14s}: {(dist_to_wall[true_occupied] <= 0.1).mean():6.1%}, {(prob > 0.5).sum()} occupied cells")
