# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c11/b01_chicken_egg.py
import numpy as np

distance = 2.0          # range to the wall that the lidar measured straight ahead of the robot (m)

# 1) Knowing the position, we can draw the map: there is a wall 2 m ahead of my pose
for name, (x, y, angle_deg) in [("correct pose      ", (1.0, 1.0, 0)),
                                ("heading 5 deg off ", (1.0, 1.0, 5)),
                                ("position 0.3 m off", (1.3, 1.0, 0))]:
    angle = np.deg2rad(angle_deg)
    wall_room = np.array([x + distance * np.cos(angle), y + distance * np.sin(angle)])
    print(f"{name}: draws the wall at {np.round(wall_room, 3)}")

# 2) Knowing the map, we can find the position: suppose the map says the wall is at x = 3 m
wall_x = 3.0
print("Robot x found backwards from the map:", wall_x - distance)
