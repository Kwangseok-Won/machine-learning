"""A careful version of find_by_length (book section 10.6, b11_depth_ambiguity.py).

The class version is fine for the class example. This one adds what a general tool needs: it keeps only what lies in
front of the camera, it returns one point when the ray touches the sphere, and it does not depend on the last bit of
the discriminant. gen_data.py tests it; the page shows the function below as it is here.
"""
import numpy as np


def find_by_length_careful(start, center, direction, length, tol=1e-12):
    """Points of the half-line center + s * direction (s > 0) at distance 'length' from 'start', nearest first.

    Returns 0, 1 or 2 points. 'tol' is in square metres: a discriminant within +-tol counts as a touch.
    1e-12 means that two crossings less than 2 micrometres apart are returned as one point.
    """
    start, center = np.asarray(start, float), np.asarray(center, float)
    direction = np.asarray(direction, float)
    direction = direction / np.linalg.norm(direction)          # the formula below needs a unit direction
    offset = center - start
    b = direction @ offset
    disc = b**2 - (offset @ offset - length**2)
    if disc < -tol:                                            # the line passes the sphere by
        return []
    if disc <= tol:                                            # the line touches the sphere: one point
        distances = [-b]
    else:
        root = np.sqrt(disc)
        distances = [-b - root, -b + root]
    return [center + s * direction for s in distances if s > 0]   # drop what lies behind the camera
