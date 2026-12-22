"""Which starts does b08's ball bring to the goal, and which end in the dip of the U?

Run with the chapter 13 code (the class folder or its English rewrite):
    python -X utf8 basin.py --code <folder>
Starts every 0.25 m on [-0.5, 3.5] x [-0.5, 2.5], b08's walk (0.01 s steps, speed limit)
for at most 60 s; a roll stops early once the speed is below 1e-12 m/s, because the
position cannot change after that. Starts inside a wall are skipped.
Map: G = reaches the goal, T = ends in the dip, # = inside a wall.
"""
import class_code
import numpy as np

cc = class_code.load(class_code.code_folder_from_args())
scene, field, bot = cc.u_wall_scene, cc.potential_field, cc.pointbot
GOAL = field.GOAL.copy()


def inside_wall(p):
    return any(x0 <= p[0] <= x1 and y0 <= p[1] <= y1 for x0, x1, y0, y1 in scene.WALLS)


def roll(start):
    position = np.array(start, dtype=float)
    for step in range(6000):
        velocity = bot.limit_speed(field.negative_gradient(position))
        if np.linalg.norm(velocity) < 1e-12:
            return position, step * 0.01
        position = position + velocity * 0.01
    return position, 60.0


xs = np.arange(-0.5, 3.5001, 0.25)
ys = np.arange(-0.5, 2.5001, 0.25)
rows, ends = [], {"G": 0, "T": 0, "#": 0}
trapped = []
for y in ys[::-1]:
    row = []
    for x in xs:
        p = np.array([x, y])
        if inside_wall(p):
            row.append("#")
            ends["#"] += 1
            continue
        end, t = roll(p)
        if np.linalg.norm(end - GOAL) < 1e-3:
            row.append("G")
            ends["G"] += 1
        else:
            row.append("T")
            ends["T"] += 1
            trapped.append((p.round(2).tolist(), end.round(4).tolist(), t))
    rows.append(f"y={y:5.2f} " + " ".join(row))
print(f"code: {cc.kind} ({cc.folder.name}); {len(xs)} x {len(ys)} starts")
print("x from " + " ".join(f"{x:g}" for x in xs[::4]) + " (every 4th column)")
print("\n".join(rows))
print(f"reach the goal {ends['G']}, end in the dip {ends['T']}, inside a wall {ends['#']}")
stops = sorted({tuple(e) for _, e, _ in trapped})
print(f"distinct stops of the trapped starts: {stops}")
print("trapped starts: " + "; ".join(f"{s}" for s, _, _ in trapped))
