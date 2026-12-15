# English rewrite of the course repository file src/14-navigation/lab23c_dwa_pillar.py (instructor lab file, commit 5a0a40f; not in the textbook repository)
"""Session 23 hands-on run 3, answer: the pillar at y -0.05, the current speed at 0.2.

From the chapter folder: uv run python lab23c_dwa_pillar.py
"""
import numpy as np

from dynamic_window import dwa

angles = np.linspace(0, 2 * np.pi, 40, endpoint=False)
for pillar_y, current_v in [(0.05, 0.4), (-0.05, 0.4), (0.05, 0.2)]:
    pillar = np.column_stack([1.1 + 0.25 * np.cos(angles), pillar_y + 0.25 * np.sin(angles)])
    result = dwa(np.zeros(3), current_v, 0.0, np.array([2.5, 0.0]), pillar)
    side = "right (clockwise)" if result["omega"] < 0 else ("left (counterclockwise)" if result["omega"] > 0 else "straight")
    print(f"pillar y {pillar_y:+.2f}, current v {current_v}: discarded {np.sum(~result['feasible'])}/{len(result['feasible'])}, "
          f"chosen v {result['v']:.3f}, ω {result['omega']:+.3f} -> {side}")
