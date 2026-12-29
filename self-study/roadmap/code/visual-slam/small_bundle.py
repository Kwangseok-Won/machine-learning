"""A small bundle adjustment: three cameras and thirty map points."""
import numpy as np

rng = np.random.default_rng(3)
F, CX, CY = 500.0, 320.0, 240.0
POINTS = 30


def rotation(v):
    """Rotation matrix for a turn of |v| rad about the axis v."""
    angle = np.linalg.norm(v)
    if angle < 1e-12:
        return np.eye(3)
    x, y, z = v / angle
    k = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]])
    return np.eye(3) + np.sin(angle) * k + (1 - np.cos(angle)) * k @ k


def pixels(cameras, points):
    """Every point in every photo. A camera is (turn, position); it looks along +z."""
    seen = []
    for camera in cameras:
        x, y, z = ((points - camera[3:]) @ rotation(camera[:3])).T
        seen.append(np.column_stack([F * x / z + CX, F * y / z + CY]))
    return np.array(seen)


def unpack(values):
    return values[:18].reshape(3, 6), values[18:].reshape(POINTS, 3)


def errors(values):
    return (pixels(*unpack(values)) - photos).ravel()


def slopes(values, step=1e-6):
    """Jacobian by central differences: one column per unknown."""
    moves = step * np.eye(len(values))
    change = [errors(values + d) - errors(values - d) for d in moves]
    return np.column_stack(change) / (2 * step)


# The truth, the photos (0.3 pixel of noise), and a first guess that is a little wrong.
cameras = np.array([[0, 0, 0, 0, 0, 0],
                    [0, 0.05, 0, 0.5, 0, 0],
                    [0, 0.10, 0, 1.0, 0, 0.1]])
low, high = [-1.5, -1, 4], [2.5, 1, 8]  # metres: right, down, ahead
points = rng.uniform(low, high, (POINTS, 3))
photos = pixels(cameras, points) + rng.normal(0, 0.3, (3, POINTS, 2))
truth = np.concatenate([cameras.ravel(), points.ravel()])
guess = truth + rng.normal(0, 0.02, truth.shape)
guess[:6] = 0                # camera 0 is the origin
guess[12:18] = truth[12:18]  # the wheels tell where camera 2 is: this fixes the size
free = np.r_[6:12, 18:len(truth)]

print(f"{len(free)} unknowns, {photos.size} equations")
values = guess.copy()
for round_ in range(5):
    e = errors(values)
    rms = np.sqrt(np.mean(np.sum(e.reshape(-1, 2) ** 2, axis=1)))
    print(f"round {round_}: error {rms:6.3f} pixels")
    J = slopes(values)[:, free]
    values[free] -= np.linalg.solve(J.T @ J, J.T @ e)

for name, v in [("guess", guess), ("adjusted", values)]:
    c, p = unpack(v)
    camera_off = 1000 * np.linalg.norm(c[1, 3:] - cameras[1, 3:])
    points_off = 1000 * np.median(np.linalg.norm(p - points, axis=1))
    print(f"{name:8s}: camera 1 off by {camera_off:4.1f} mm, "
          f"points by {points_off:4.1f} mm (median)")

strength = np.linalg.svd(slopes(values), compute_uv=False)  # with nothing held fixed
flat = int((strength < 1e-3 * np.median(strength)).sum())
print("directions that change no pixel:", flat)
