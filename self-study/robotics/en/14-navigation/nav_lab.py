# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c14/%EB%82%B4%EB%B9%84%EC%8B%A4%EC%8A%B5.py
"""Section 14.9 lab: visit several destinations in turn in the MuJoCo room with global A* and DWA."""
import mujoco
import numpy as np

from checker_tools import ProgressChecker, is_goal_reached
from drive_scene import lidar_points, make_scene, robot_pose
from dynamic_window import dwa
from map_tools import INSCRIBED_INFLATED_OBSTACLE, MAP_ORIGIN, MAP_SIZE, RESOLUTION, a_star, build_costmap, build_occupancy_grid
from motion_tools import velocity_from_wheels, wheels_from_velocity, wrap_angle
from tracking_tools import nearest_index, resample_path

CONTROL_PERIOD = 0.1     # s. measure, decide and command at 10 Hz
BODY_RADIUS = 0.18       # m. actual radius of the MuJoCo robot's body


def person_position(t: float) -> list[float]:
    """A person pacing up and down in the middle of the lower corridor (0.24 m/s at the fastest)."""
    return [5.6, 1.4 + 0.6 * np.sin(0.4 * t), 0.0]


def cell_indices(points: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    i, j = np.floor((points - MAP_ORIGIN) / RESOLUTION).astype(int).T
    return np.clip(i, 0, MAP_SIZE[0] - 1), np.clip(j, 0, MAP_SIZE[1] - 1)


class ObstacleLayer:
    """Remember on the map what the lidar saw. Mark the cells where a ray ended and clear the cells it passed through."""

    def __init__(self, static_occupied: np.ndarray) -> None:
        self.static = static_occupied
        self.seen = np.zeros_like(static_occupied)

    def insert_scan(self, robot_xy: np.ndarray, points: np.ndarray) -> None:
        ratios = np.arange(0, 1, 0.01)
        samples = robot_xy + ratios[None, :, None] * (points - robot_xy)[:, None, :]
        lengths = np.linalg.norm(points - robot_xy, axis=1)
        passed = ratios[None, :] * lengths[:, None] < lengths[:, None] - 0.1
        self.seen[cell_indices(samples[passed])] = False
        self.seen[cell_indices(points)] = True

    def costmap(self) -> np.ndarray:
        return build_costmap(self.static | self.seen)


def is_path_blocked(path: np.ndarray, idx: int, costmap: np.ndarray) -> bool:
    return bool(np.any(costmap[cell_indices(path[idx:])] >= INSCRIBED_INFLATED_OBSTACLE))


def drive(model, data, v: float, omega: float, seconds: float) -> None:
    """Hold the wheel command and advance the simulation by seconds (the person moves too)."""
    data.ctrl[:] = wheels_from_velocity(v, omega)
    for _ in range(round(seconds / model.opt.timestep)):
        data.mocap_pos[0] = person_position(data.time)
        mujoco.mj_step(model, data)


def in_collision(model, data) -> bool:
    """Is the robot (body or wheels) touching anything other than the floor?"""
    robot_bodies = {model.body(name).id for name in ["robot", "left_wheel", "right_wheel"]}
    for c in data.contact[:data.ncon]:
        body1, body2 = model.geom_bodyid[c.geom1], model.geom_bodyid[c.geom2]
        if (body1 in robot_bodies) != (body2 in robot_bodies) and 0 not in (c.geom1, c.geom2):
            return True
    return False


def navigate_to_goal(model, data, layer: ObstacleLayer, goal, max_seconds: float = 120.0, max_recoveries: int = 3) -> dict:
    """To one destination: measure (lidar) -> update the map -> replan if needed -> DWA -> wheel command.
    When no path is found or the robot is stuck, run the recovery behaviors; give up when max_recoveries recoveries have not helped."""
    start_time, path, idx = data.time, None, 0
    checker = ProgressChecker()
    log = {"trajectory": [], "paths": [], "min_clearance": np.inf, "replans": 0, "recoveries": 0, "collisions": 0, "events": []}
    while data.time - start_time < max_seconds:
        pose = robot_pose(data)
        points = lidar_points(model, data)
        layer.insert_scan(pose[:2], points)
        log["trajectory"].append(pose)
        log["min_clearance"] = min(log["min_clearance"], np.linalg.norm(points - pose[:2], axis=1).min() - BODY_RADIUS)
        if is_goal_reached(pose, goal):
            break
        costmap = layer.costmap()
        if path is None or is_path_blocked(path, idx, costmap):
            found = a_star(costmap, pose[:2], goal)
            path, idx = (resample_path(found) if found is not None else None), 0
            log["replans"] += 1
            log["events"].append((data.time, "path planning" + (" failed" if path is None else "")))
            if path is not None:
                log["paths"].append(path)
        if path is None or checker.is_stuck(pose, data.time):
            if log["recoveries"] == max_recoveries:
                log["events"].append((data.time, "gave up"))
                break
            log["events"].append((data.time, "no path -> recovery" if path is None else "no progress -> recovery"))
            drive(model, data, -0.15, 0.0, 2.0)          # recovery 1: back up 0.3 m
            drive(model, data, 0.0, 1.0, np.pi / 2)      # recovery 2: spin 90 degrees in place
            log["recoveries"] += 1
            path = None
            checker.reset_baseline(robot_pose(data), data.time)
            continue
        idx = nearest_index(path, pose[:2], idx)
        goal_point = path[min(idx + 20, len(path) - 1)]                  # the path point 1 m ahead
        heading_diff = wrap_angle(np.arctan2(*(goal_point - pose[:2])[::-1]) - pose[2])
        if abs(heading_diff) > np.pi / 2:                                # when the path is behind the robot, spin in place first
            drive(model, data, 0.0, np.sign(heading_diff) * 1.0, CONTROL_PERIOD)
            continue
        current_v, current_omega = velocity_from_wheels(data.qvel[6], data.qvel[7])   # velocity measured by the wheel encoders
        result = dwa(pose, current_v, current_omega, goal_point, points)
        drive(model, data, result["v"], result["omega"], CONTROL_PERIOD)
        log["collisions"] += in_collision(model, data)
    log["elapsed"] = data.time - start_time
    log["reached"] = is_goal_reached(robot_pose(data), goal)
    log["trajectory"] = np.array(log["trajectory"])
    return log
