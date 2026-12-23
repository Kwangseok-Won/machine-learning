# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c17/b07_qlearning.py
import numpy as np

# A 4x6 room. The robot vacuum goes from the lower left (S) to the charger at the lower right (C). Stairs (#) lie between
room = ["......",
        "......",
        "......",
        "S####C"]
n_rows, n_cols = len(room), len(room[0])
moves = [(-1, 0), (1, 0), (0, -1), (0, 1)]              # up, down, left, right
arrows = "^v<>"
start, charger = (3, 0), (3, 5)


def one_step(cell: tuple[int, int], action: int) -> tuple[tuple[int, int], float, bool]:
    """The environment: take a cell and an action, return (next cell, reward, terminated)."""
    row = min(max(cell[0] + moves[action][0], 0), n_rows - 1)
    col = min(max(cell[1] + moves[action][1], 0), n_cols - 1)
    if room[row][col] == "#":
        return start, -100.0, False                       # fall down the stairs, back to the start
    return (row, col), -1.0, (row, col) == charger         # every step costs battery, -1


rng = np.random.default_rng(0)
Q = np.zeros((n_rows, n_cols, 4))                         # a table of scores: four actions for every cell
learning_rate, gamma, epsilon = 0.5, 0.99, 0.1
for episode in range(500):
    cell, terminated = start, False
    while not terminated:
        if rng.random() < epsilon:
            action = int(rng.integers(4))                # explore: any direction
        else:
            action = int(np.argmax(Q[cell]))             # exploit: the direction with the highest score
        next_cell, reward, terminated = one_step(cell, action)
        target = reward + (0.0 if terminated else gamma * Q[next_cell].max())
        Q[cell][action] += learning_rate * (target - Q[cell][action])   # a small move to the target
        cell = next_cell

for row in range(n_rows):
    print(" ".join(room[row][col] if room[row][col] in "#C" else arrows[np.argmax(Q[row, col])] for col in range(n_cols)))
cell, path_length = start, 0
while cell != charger:
    cell, _, _ = one_step(cell, int(np.argmax(Q[cell])))
    path_length += 1
print("following the learned table takes", path_length, "steps / scores of the start cell:", np.round(Q[start], 1))
