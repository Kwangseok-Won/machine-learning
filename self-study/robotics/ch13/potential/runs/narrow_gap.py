"""A narrow passage: a straight wall with a gap of width w across the way to the goal.

Run with the chapter 13 code (the class folder or its English rewrite):
    python -X utf8 narrow_gap.py --code <folder>
The walls are set on the loaded scene module (two rectangles x 1.4 to 1.5 m with a gap
centred on y = 1); start (0, 1) or (0, 1.2), goal (3, 1), b08's walk for 60 s.
"nearest" is the class code, which feels only the nearest wall. "sum" adds the hills of
all walls, as Columbia slide 11 and Modern Robotics eq. after (10.3) do.
"""
import class_code
import numpy as np

cc = class_code.load(class_code.code_folder_from_args())
scene, field, bot = cc.u_wall_scene, cc.potential_field, cc.pointbot
K, ETA, D0 = field.ATTRACTIVE_GAIN, field.REPULSIVE_GAIN, field.REPULSIVE_RANGE
GOAL = field.GOAL.copy()


def set_gap(width):
    half = width / 2
    scene.WALLS = np.array([[1.4, 1.5, -1.0, 1.0 - half],
                            [1.4, 1.5, 1.0 + half, 3.0]])


def summed_negative_gradient(position):
    """Pull plus the push of every wall within d0 (same distance rule as the class)."""
    force = K * (GOAL - position)
    walls = scene.WALLS
    nearest = np.stack([np.clip(position[0], walls[:, 0], walls[:, 1]),
                        np.clip(position[1], walls[:, 2], walls[:, 3])], axis=1)
    diff = position - nearest
    for vec in diff:
        d = np.linalg.norm(vec)
        if d < D0:
            outward = vec / max(d, 1e-9)
            d = max(d, 1e-3)
            force = force + ETA * (1 / d - 1 / D0) / d**2 * outward
    return force


def roll(start, gradient, steps=6000, period=0.01):
    position = np.array(start, dtype=float)
    path = [position.copy()]
    for _ in range(steps):
        position = position + bot.limit_speed(gradient(position)) * period
        path.append(position.copy())
    return np.array(path)


def describe(path):
    end = path[-1]
    inside = (path[:, 0] >= 1.4) & (path[:, 0] <= 1.5)
    dy = np.diff(path[:, 1])
    flips = int(np.sum(np.sign(dy[1:]) * np.sign(dy[:-1]) < 0))
    walls = min(scene.distance_to_wall(p)[0] for p in path)
    y_in = path[inside, 1]
    y_span = f"{y_in.min():.3f}..{y_in.max():.3f}" if inside.any() else "never inside"
    passed = np.linalg.norm(GOAL - end) < 1e-3
    return (f"{'reached' if passed else 'stopped'} {end.round(3)}, closest wall {walls:.3f} m, "
            f"y in the gap {y_span}, y-step sign flips {flips}")


print(f"code: {cc.kind} ({cc.folder.name}); walls x 1.4..1.5 with a gap of width w around y = 1")
for start in ([0.0, 1.0], [0.0, 1.2]):
    print(f"\nstart {start}")
    for width in (0.20, 0.25, 0.30, 0.35, 0.40, 0.60, 0.80):
        set_gap(width)
        print(f" w = {width:.2f} nearest: {describe(roll(start, field.negative_gradient))}")
        print(f"          sum:     {describe(roll(start, summed_negative_gradient))}")
