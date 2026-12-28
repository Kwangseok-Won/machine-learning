"""Learn where to grasp a cup from success or failure alone."""
import math
import random

SUCCESS = {"center": 0.95, "edge": 0.50}  # how often a grasp succeeds
START = 0.70    # how often the copied policy picks the center
EPISODES = 20   # attempts in one batch
STEP = 2.0      # learning rate

random.seed(0)
theta = math.log(START / (1 - START))  # the whole policy
for batch in range(61):
    p_center = 1 / (1 + math.exp(-theta))
    if batch % 10 == 0:
        rate = p_center * SUCCESS["center"] + (1 - p_center) * SUCCESS["edge"]
        print(f"batch {batch:2d}  center {p_center:.3f}  success rate {rate:.3f}")
    attempts = []
    for _ in range(EPISODES):
        grasp = "center" if random.random() < p_center else "edge"
        reward = 1 if random.random() < SUCCESS[grasp] else 0
        attempts.append((grasp, reward))
    baseline = sum(reward for _, reward in attempts) / EPISODES
    gradient = 0.0
    for grasp, reward in attempts:
        advantage = reward - baseline
        slope = (grasp == "center") - p_center  # of the log-probability
        gradient += advantage * slope
    theta += STEP * gradient / EPISODES
