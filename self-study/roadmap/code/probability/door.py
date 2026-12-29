"""Count places in a corridor to get the chance of a door after 1, 2 and 3 detections."""

PLACES, DOORS = 1000, 100
WALLS = PLACES - DOORS
HIT, FALSE_ALARM = 0.90, 0.05

print("false alarms at random places")
doors, walls = DOORS, WALLS
for reading in (1, 2, 3):
    # places where the detector has fired every time so far
    doors, walls = doors * HIT, walls * FALSE_ALARM
    print(f"  after {reading}: {doors:6.2f} doors, {walls:5.2f} walls, door {doors / (doors + walls):.3f}")

print("36 of the 45 false alarms come from posters")
posters = 36
rate = (WALLS * FALSE_ALARM - posters) / (WALLS - posters)  # false alarm rate of a wall without a poster
doors, plain = DOORS, WALLS - posters
for reading in (1, 2, 3):
    doors, plain = doors * HIT, plain * rate
    walls = posters + plain  # a poster fires every time
    print(f"  after {reading}: {doors:6.2f} doors, {walls:5.2f} walls, door {doors / (doors + walls):.3f}")
