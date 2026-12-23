# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c17/b05_discount.py
import numpy as np

from rl_tools import discounted_returns

# 1) an episode that keeps the pole up to the end (1000 steps): reward 1 at every step
for gamma in [0.9, 0.99, 0.999]:
    G = discounted_returns([1.0] * 1000, gamma)
    print(f"gamma={gamma}: first G={G[0]:7.2f}, 1/(1-gamma)={1 / (1 - gamma):7.1f}, G 10 steps before the end={G[-10]:.2f}")

# 2) a small reward of 1 now, or a large reward of 10 after 50 steps
small_now = [1.0] + [0.0] * 50
large_later = [0.0] * 50 + [10.0]
for gamma in [0.9, 0.99]:
    print(f"gamma={gamma}: 1 now -> {discounted_returns(small_now, gamma)[0]:.2f}, "
          f"after 50 steps 10 -> {discounted_returns(large_later, gamma)[0]:.2f}")
print("steps until a reward counts half with gamma=0.99:", round(float(np.log(0.5) / np.log(0.99)), 1))
