"""A goal near an obstacle: where does b08's ball stop, and what changes with a goal factor?

Run with the chapter 13 code (the class folder or its English rewrite):
    python -X utf8 goal_near_wall.py --code <folder>
The goal is moved behind the inner wall of the U (its outer face is x = 2.0) by setting
GOAL on the loaded modules; the class files are not changed. The second potential
multiplies the hill by the squared distance to the goal, as the McGill report writes
its repulsive potential (with the 1/2 and the gains of the class code here).
"""
import class_code
import numpy as np

cc = class_code.load(class_code.code_folder_from_args())
scene, field, bot = cc.u_wall_scene, cc.potential_field, cc.pointbot
K, ETA, D0 = field.ATTRACTIVE_GAIN, field.REPULSIVE_GAIN, field.REPULSIVE_RANGE


def set_goal(goal):
    scene.GOAL = np.array(goal, dtype=float)
    field.GOAL = np.array(goal, dtype=float)


def goal_factor_potential(position, goal):
    """U = k/2 |x - x_g|^2 + eta/2 (1/d - 1/d0)^2 |x - x_g|^2 (hill only for d < d0)."""
    rho2 = np.sum((position - goal) ** 2)
    u = 0.5 * K * rho2
    d, _ = scene.distance_to_wall(position)
    if d < D0:
        u += 0.5 * ETA * (1 / max(d, 1e-3) - 1 / D0) ** 2 * rho2
    return u


def goal_factor_negative_gradient(position, goal):
    force = K * (goal - position)
    d, outward = scene.distance_to_wall(position)
    if d < D0:
        d = max(d, 1e-3)
        u = 1 / d - 1 / D0
        rho2 = np.sum((position - goal) ** 2)
        force = force + ETA * u * rho2 / d**2 * outward + ETA * u**2 * (goal - position)
    return force


def roll(start, gradient, steps=6000, period=0.01):
    position = np.array(start, dtype=float)
    for _ in range(steps):
        position = position + bot.limit_speed(gradient(position)) * period
    return position


# The goal-factor gradient must be the negative gradient of its potential
h = 1e-6
for p, g in (([2.25, 1.1], [2.15, 1.0]), ([1.6, 0.9], [3.0, 1.0]), ([1.2, 1.5], [3.0, 1.0])):
    p, g = np.array(p), np.array(g)
    numeric = -np.array([(goal_factor_potential(p + e, g) - goal_factor_potential(p - e, g)) / (2 * h)
                         for e in np.eye(2) * h])
    assert np.allclose(numeric, goal_factor_negative_gradient(p, g), atol=1e-5), (numeric, p)
print(f"code: {cc.kind} ({cc.folder.name}); goal-factor gradient checked by central differences")

print("\n[1] Goal at gap g behind the wall (x_g = 2.0 + g, y = 1), start (3.0, 1.0), 60 s")
print(" g     U(goal)   |grad U(goal)|  class stop x  short by   goal-factor stop x  short by")
for g in (0.05, 0.10, 0.15, 0.20, 0.30, 0.40, 0.50):
    goal = np.array([2.0 + g, 1.0])
    set_goal(goal)
    u_goal = field.potential(goal)
    grad_goal = np.linalg.norm(field.negative_gradient(goal))
    end = roll([3.0, 1.0], field.negative_gradient)
    end2 = roll([3.0, 1.0], lambda p, goal=goal: goal_factor_negative_gradient(p, goal))
    print(f" {g:.2f}  {u_goal:.5f}   {grad_goal:9.4f}       {end[0]:.4f}      {end[0] - goal[0]:.4f}"
          f"     {end2[0]:.4f}             {end2[0] - goal[0]:.4f}")

print("\n[2] The same two potentials on the class scene (goal (3, 1)), start (0, 1)")
set_goal([3.0, 1.0])
goal = np.array([3.0, 1.0])
end = roll(scene.START, field.negative_gradient)
end2 = roll(scene.START, lambda p: goal_factor_negative_gradient(p, goal))
print(f"class potential: stop {end.round(4)}, wall {scene.distance_to_wall(end)[0]:.4f} m")
print(f"goal factor:     stop {end2.round(4)}, wall {scene.distance_to_wall(end2)[0]:.4f} m, "
      f"|-grad U| {np.linalg.norm(goal_factor_negative_gradient(end2, goal)):.2e}")
