# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c01/b01_washer_vs_robot.py
# Washing machine: it runs a fixed sequence for fixed times. It never looks at the laundry
WASHER_SEQUENCE = [("fill", 3), ("wash", 20), ("rinse", 10), ("spin", 7)]
for stage, minutes in WASHER_SEQUENCE:
    print(f"[washer] {stage} {minutes} min")

# Robot vacuum: every time it measures ahead (sense), picks what to do from that value (decide), and moves (act)
SAFE_DISTANCE = 0.2                                        # m. Closer than this, it changes direction
FRONT_DISTANCE_READINGS = [1.2, 0.8, 0.45, 0.15, 0.9, 0.6]  # for the example: distance (m) to the wall ahead, measured at each moment
for distance in FRONT_DISTANCE_READINGS:
    action = "go forward" if distance > SAFE_DISTANCE else "turn in place"
    print(f"[vacuum] front {distance:.2f} m -> {action}")
