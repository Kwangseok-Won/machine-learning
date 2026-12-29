"""Find the objects on the table of vision_scene.py from its point cloud alone: no color, no neural network.

The depth picture is computed by following one ray per pixel to the first surface, so MuJoCo is not needed.
Everything is in the robot's frame (m): the table's top is the plane z = 0.
"""
import numpy as np

rng = np.random.default_rng(0)
np.seterr(all="ignore")  # a ray that misses gives inf or nan, and is dropped below

F, CAMERA = 415.7, np.array([0.0, 0.0, 0.45])  # focal length (pixels) and place of the head camera
C, S = np.cos(np.deg2rad(40)), np.sin(np.deg2rad(40))
R_ROBOT_CAMERA = np.array([[C, 0, S], [0, 1, 0], [-S, 0, C]]) @ np.array([[0, 0, 1], [-1, 0, 0], [0, -1, 0]])
CENTERS = {"red": (0.45, 0.12), "green": (0.55, -0.10), "blue": (0.38, -0.06), "yellow": (0.62, 0.10)}
CYLINDERS = [(0.45, 0.12, 0.035, 0.10), (0.62, 0.10, 0.025, 0.12)]  # x, y, radius, height
BOXES = [([0.52, -0.13, 0.0], [0.58, -0.07, 0.06]), ([0.2, -0.5, -0.75], [0.9, 0.5, 0.0])]  # green, table
BALL, BALL_RADIUS = np.array([0.38, -0.06, 0.035]), 0.035


def ray_depth(d: np.ndarray) -> np.ndarray:
    """The smallest t > 0 where CAMERA + t d meets a surface. d has the optical z = 1, so t is the depth."""
    hits = [(-0.75 - CAMERA[2]) / d[:, 2]]  # the floor
    for x, y, radius, height in CYLINDERS:
        a, b = d[:, 0]**2 + d[:, 1]**2, d[:, 0] * x + d[:, 1] * y
        side = (b - np.sqrt(b * b - a * (x * x + y * y - radius**2))) / a
        z = CAMERA[2] + side * d[:, 2]
        top = (height - CAMERA[2]) / d[:, 2]
        hits.append(np.where((z > 0) & (z < height), side, np.inf))
        hits.append(np.where(np.hypot(top * d[:, 0] - x, top * d[:, 1] - y) < radius, top, np.inf))
    for low, high in BOXES:
        t = np.sort([(low - CAMERA) / d, (high - CAMERA) / d], axis=0)
        enter, leave = t[0].max(axis=1), t[1].min(axis=1)
        hits.append(np.where(enter < leave, enter, np.inf))
    a, b, c = (d * d).sum(axis=1), d @ (BALL - CAMERA), ((BALL - CAMERA)**2).sum() - BALL_RADIUS**2
    hits.append((b - np.sqrt(b * b - a * c)) / a)
    return np.min([np.where(h > 0, h, np.inf) for h in hits], axis=0)


def voxel_downsample(points: np.ndarray, size: float) -> np.ndarray:
    """One point per cube of this size: the mean of the points in it."""
    cubes = np.floor(points / size).astype(int)
    _, which, count = np.unique(cubes, axis=0, return_inverse=True, return_counts=True)
    return np.column_stack([np.bincount(which.ravel(), column) / count for column in points.T])


def ransac_plane(points: np.ndarray, distance: float, draws: int) -> tuple[np.ndarray, np.ndarray]:
    """A point on the plane with the most points near it, and the plane's normal (pointing up)."""
    best = np.zeros(len(points), bool)
    for _ in range(draws):
        a, b, c = points[rng.choice(len(points), 3, replace=False)]
        normal = np.cross(b - a, c - a)
        near = np.abs((points - a) @ normal) < distance * np.linalg.norm(normal)
        if near.sum() > best.sum():
            best = near
    center = points[best].mean(axis=0)  # least squares, but only with the points near the best plane
    normal = np.linalg.svd(points[best] - center, full_matrices=False)[2][-1]
    return center, normal * np.sign(normal[2])


def cluster(points: np.ndarray, reach: float) -> np.ndarray:
    """A number for every point: points that a chain of steps shorter than reach joins get the same one."""
    label = np.full(len(points), -1)
    for start in range(len(points)):
        if label[start] >= 0:
            continue
        todo, number = [start], label.max() + 1
        label[start] = number
        while todo:
            step = np.linalg.norm(points - points[todo.pop()], axis=1)
            new = np.flatnonzero((label < 0) & (step < reach))
            label[new] = number
            todo.extend(new)
    return label


v, u = np.mgrid[0:480, 0:640]
rays = np.column_stack([(u.ravel() - 319.5) / F, (v.ravel() - 239.5) / F, np.ones(u.size)]) @ R_ROBOT_CAMERA.T
depth = ray_depth(rays)
depth = depth + rng.normal(0, 0.01 * np.minimum(depth, 10)**2)  # noise and holes of b11_depth_noise.py
seen = (depth < 3) & (rng.random(depth.size) >= 0.05)
cloud = CAMERA + depth[seen, None] * rays[seen]


def report(name: str, points: np.ndarray) -> None:
    print(f"{name}: {len(points):6d} points, {np.mean(np.abs(points[:, 2]) < 0.015):.0%} within 1.5 cm of the table's top")


report("whole cloud    ", cloud)
small = voxel_downsample(cloud, 0.01)
report("1 cm voxels    ", small)
near = small[(np.hypot(small[:, 0], small[:, 1]) < 0.9) & (small[:, 2] > -0.1)]
report("near the robot ", near)

center, normal = ransac_plane(near, distance=0.015, draws=20)
print(f"plane: {np.rad2deg(np.arccos(normal[2])):.2f} deg from level")
objects = near[(near - center) @ normal > 0.015]
print(f"above the plane: {len(objects)} points\n")

for reach in (0.01, 0.03, 0.11, 0.15):
    sizes = np.bincount(cluster(objects, reach))
    print(f"steps up to {reach * 100:2.0f} cm: clusters of 20 points or more: {np.sum(sizes >= 20)}, smaller ones: {np.sum(sizes < 20)}")

print("\npoints  mean x, y (cm)   middle of the box   true center")
label = cluster(objects, 0.03)
for number in np.flatnonzero(np.bincount(label) >= 20):
    p = objects[label == number][:, :2] * 100
    middle = (p.min(axis=0) + p.max(axis=0)) / 2
    name = min(CENTERS, key=lambda k: np.linalg.norm(middle - np.multiply(CENTERS[k], 100)))
    x, y = np.multiply(CENTERS[name], 100)
    print(f"{len(p):6d}  {p[:, 0].mean():6.1f} {p[:, 1].mean():6.1f}   {middle[0]:8.1f} {middle[1]:6.1f}      {x:6.1f} {y:6.1f}  {name}")
