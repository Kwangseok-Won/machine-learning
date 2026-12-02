# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c11/b12_logodds.py
from grid_tools import FREE_EVIDENCE, OCCUPIED_EVIDENCE, log_odds, to_probability

print("Log-odds of probability 0.7:", round(float(log_odds(0.7)), 3), "/ log-odds of 0.4:", round(float(log_odds(0.4)), 3))
print("Log-odds of probability 0.5 (unknown):", float(log_odds(0.5)))

# The record of one cell seen several times: O = a ray ended there (occupied), F = a ray passed through (free)
for name, observations in [("wall cell     ", "OOOOO"),
                           ("empty floor   ", "FFFFF"),
                           ("person passing", "FFOOFFF")]:
    value = 0.0
    history = []
    for obs in observations:
        value += OCCUPIED_EVIDENCE if obs == "O" else FREE_EVIDENCE   # one addition instead of a multiplication
        history.append(f"{to_probability(value):.2f}")
    print(f"{name}: {' -> '.join(history)}")
