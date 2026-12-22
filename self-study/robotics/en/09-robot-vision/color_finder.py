# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c09/%EC%83%89%EC%B0%BE%EA%B8%B0.py
"""Section 9.5: tools that find objects by HSV color ranges."""
import cv2
import numpy as np

# OpenCV HSV: hue H is 0-179 (degrees halved), saturation S and value V are 0-255
COLOR_RANGES = {
    "red": [((0, 120, 40), (8, 255, 255)), ((172, 120, 40), (179, 255, 255))],   # red straddles 0 degrees
    "green": [((45, 120, 40), (85, 255, 255))],
    "blue": [((100, 120, 40), (130, 255, 255))],
    "yellow": [((20, 120, 40), (35, 255, 255))],
}


def color_mask(color_rgb: np.ndarray, name: str) -> np.ndarray:
    """Mark the pixels of an RGB image that fall in the color range of name as 255, the rest as 0."""
    hsv = cv2.cvtColor(color_rgb, cv2.COLOR_RGB2HSV)                 # MuJoCo images are in RGB order
    mask = np.zeros(hsv.shape[:2], np.uint8)
    for lower, upper in COLOR_RANGES[name]:
        mask |= cv2.inRange(hsv, np.array(lower), np.array(upper))
    return cv2.morphologyEx(mask, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))   # remove small specks


def find_objects(color_rgb: np.ndarray, min_area: int = 50) -> dict[str, dict]:
    """For each color, return the contour, area, center pixel (u, v) and blob mask of the largest blob."""
    result = {}
    for name in COLOR_RANGES:
        contours, _ = cv2.findContours(color_mask(color_rgb, name), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        if not contours:
            continue
        contour = max(contours, key=cv2.contourArea)
        moments = cv2.moments(contour)
        if moments["m00"] < min_area:
            continue
        blob = np.zeros(color_rgb.shape[:2], np.uint8)
        cv2.drawContours(blob, [contour], -1, 255, thickness=cv2.FILLED)
        result[name] = {"contour": contour, "area": moments["m00"], "blob": blob > 0,
                        "center": (moments["m10"] / moments["m00"], moments["m01"] / moments["m00"])}
    return result
