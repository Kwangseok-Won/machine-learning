"""Calibrate a two-link arm: find four wrong numbers from 12 measured tip positions."""
import numpy as np

# zero errors of the two joints (rad), link lengths (m)
NOMINAL = np.array([0.0, 0.0, 0.400, 0.300])
REAL = np.array([np.deg2rad(1.5), np.deg2rad(-2.0), 0.402, 0.297])    # what the arm is like
STIFFNESS = np.array([400.0, 250.0])    # how firmly each joint holds (N m/rad)
rng = np.random.default_rng(0)


def tip(q, numbers):
    """Joint angles (n x 2) -> tip positions (n x 2). The arm moves in a vertical plane, y points up."""
    zero1, zero2, upper, fore = numbers
    a = q[:, 0] + zero1
    b = a + q[:, 1] + zero2
    x, y = upper * np.cos(a) + fore * np.cos(b), upper * np.sin(a) + fore * np.sin(b)
    return np.stack([x, y], axis=1)


def sag(q, load):
    """How far the weight of a load (kg) at the tip turns each joint (rad)."""
    x = tip(q, REAL)[:, 0]
    x_elbow = REAL[2] * np.cos(q[:, 0] + REAL[0])
    return -9.81 * load * np.stack([x, x - x_elbow], axis=1) / STIFFNESS


def measure(q, load=0.0, play=0.0, one_side=False):
    """Tip positions of the real arm. Measuring is off by about 0.5 mm in each direction."""
    side = np.ones(q.shape) if one_side else rng.choice([-1, 1], q.shape)
    moved = q + sag(q, load) + side * np.deg2rad(play)
    return tip(moved, REAL) + rng.normal(0, 0.0005, q.shape)


def calibrate(q, measured):
    numbers = NOMINAL.copy()
    for _ in range(5):
        columns = [(tip(q, numbers + step) - tip(q, numbers - step)).ravel() / 2e-6
                   for step in 1e-6 * np.eye(4)]
        error = (measured - tip(q, numbers)).ravel()
        numbers += np.linalg.lstsq(np.stack(columns, axis=1), error, rcond=None)[0]
    return numbers


def typical_error(q, measured, numbers):
    """Root mean square distance between computed and measured tips (mm)."""
    return 1000 * np.sqrt(np.mean(np.sum((measured - tip(q, numbers))**2, axis=1)))


def random_poses(n):
    return np.deg2rad(np.stack([rng.uniform(0, 90, n), rng.uniform(-130, -30, n)], axis=1))


few, many = random_poses(12), random_poses(500)
found = calibrate(few, measure(few))
print("zero errors found (deg):", np.rad2deg(found[:2]).round(2),
      " link lengths (mm):", (1000 * found[2:]).round(1))
print("typical error at 500 other poses (mm)")
print(f"  before calibration            {typical_error(many, measure(many), NOMINAL):5.1f}")
print(f"  after                         {typical_error(many, measure(many), found):5.1f}")
print(f"  after, holding 0.5 kg         {typical_error(many, measure(many, load=0.5), found):5.1f}")
for one_side in (False, True):
    found = calibrate(few, measure(few, play=0.3, one_side=one_side))
    error = typical_error(many, measure(many, play=0.3, one_side=one_side), found)
    print(f"  after, gear play {'on one side' if one_side else 'either way '}  {error:5.1f}")
