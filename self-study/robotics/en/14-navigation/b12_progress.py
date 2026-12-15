# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c14/b12_progress.py
from checker_tools import ProgressChecker, is_goal_reached

checker = ProgressChecker()
# A robot that drives at 0.1 m/s for 3 s, then gets blocked by something and barely creeps at 0.01 m/s
for k in range(200):
    t = k * 0.1
    x = 0.1 * min(t, 3.0) + 0.01 * max(t - 3.0, 0.0)
    if checker.is_stuck((x, 0.0), t):
        print(f"'Stuck' at {t:.1f} s (position x {x:.2f} m, baseline x {checker.baseline_position[0]:.2f} m, baseline time {checker.baseline_time:.1f} s)")
        break
print("Goal (1, 0), 0.2 m away:", is_goal_reached((0.8, 0.0), (1.0, 0.0)))
print("Goal (1, 0), 0.3 m away:", is_goal_reached((0.7, 0.0), (1.0, 0.0)))
