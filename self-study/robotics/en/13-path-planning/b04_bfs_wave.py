# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c13/b04_bfs_wave.py
from collections import deque

# A small map: '#' is a wall, S is the start, G is the goal
grid = ["..........",
        "....#.....",
        ".S..#..G..",
        "....#.....",
        "....####..",
        ".........."]
n_rows, n_cols = len(grid), len(grid[0])
start = next((r, c) for r in range(n_rows) for c in range(n_cols) if grid[r][c] == "S")

steps = {start: 0}
queue = deque([start])                         # a queue that takes out first the cell that came in first (the deque of volume 1, chapter 8)
while queue:
    r, c = queue.popleft()
    for dr, dc in [(1, 0), (-1, 0), (0, 1), (0, -1)]:      # four directions: up, down, left, right
        next_cell = (r + dr, c + dc)
        if 0 <= next_cell[0] < n_rows and 0 <= next_cell[1] < n_cols and grid[next_cell[0]][next_cell[1]] != "#" and next_cell not in steps:
            steps[next_cell] = steps[(r, c)] + 1                  # the step count at the moment it is first reached is the fewest
            queue.append(next_cell)

for r in range(n_rows):
    print(" ".join(" #" if grid[r][c] == "#" else f"{steps[(r, c)]:2d}" for c in range(n_cols)))
goal = next((r, c) for r in range(n_rows) for c in range(n_cols) if grid[r][c] == "G")
print("Fewest steps to the goal:", steps[goal])
