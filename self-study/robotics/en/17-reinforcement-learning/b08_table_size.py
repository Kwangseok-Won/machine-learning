# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c17/b08_table_size.py
import gymnasium as gym

# Cut every observed value into only 10 cells and the table has 10^(number of observations) cells. Visit 10^9 cells a second
print(f"{'task':27s}{'observed':>8s}  {'cells':>9s}  time to visit each once")
for name in ["InvertedPendulum-v5", "InvertedDoublePendulum-v5", "Hopper-v5", "Ant-v5", "Humanoid-v5"]:
    dim = gym.make(name).observation_space.shape[0]
    exponent = dim - 9                                  # seconds needed = 10^dim / 10^9
    duration = f"{10.0 ** exponent:g} s" if exponent < 5 else f"10^{exponent} s"
    print(f"{name:27s}{dim:5d}  {'10^' + str(dim):>11s}  {duration}")
print("for comparison: the age of the universe is about 4x10^17 s")
