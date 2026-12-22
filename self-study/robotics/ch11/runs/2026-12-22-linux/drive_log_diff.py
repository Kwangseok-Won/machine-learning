"""Compare two drive logs of period 12 (ros/out/drive_log.npz of make_drive_log.py), made with two CPU settings.

usage: python drive_log_diff.py <a.npz> <b.npz>

Prints how many lidar distances and true poses differ in their bits, and how large the differences are.
"""

import sys

import numpy as np


def main() -> None:
    a, b = np.load(sys.argv[1]), np.load(sys.argv[2])
    ranges_a, ranges_b = a["ranges"], b["ranges"]
    both = np.isfinite(ranges_a) & np.isfinite(ranges_b)
    diff = np.abs(ranges_a - ranges_b)
    print(f"ranges: {ranges_a.shape[0]} scans of {ranges_a.shape[1]} rays, {ranges_a.size} distances, "
          f"{int(both.sum())} returned in both logs, {int((np.isfinite(ranges_a) != np.isfinite(ranges_b)).sum())} in one only")
    print(f"  bits differ: {int((ranges_a[both] != ranges_b[both]).sum())}")
    for limit in (1e-12, 1e-6, 0.01, 0.1, 1.0):
        print(f"  more than {limit:g} m apart: {int((diff[both] > limit).sum())}")
    for scan, ray in np.argwhere(both & (diff > 0.01)):
        print(f"  scan {scan}, ray {ray}: {ranges_a[scan, ray]:.3f} m and {ranges_b[scan, ray]:.3f} m")
    truth_a, truth_b = a["truth"], b["truth"]
    print(f"true poses: {truth_a.shape[0]}, values whose bits differ: {int((truth_a != truth_b).sum())}, "
          f"largest x or y difference {np.abs(truth_a[:, :2] - truth_b[:, :2]).max():.1e} m")
    flipped = np.abs(truth_a[:, 2] - truth_b[:, 2]) > 6
    print(f"  heading written as -pi in one log and +pi in the other: {int(flipped.sum())} poses")
    other = np.abs(truth_a[:, 2] - truth_b[:, 2])[~flipped]
    print(f"  largest other heading difference: {other.max():.1e} rad")


if __name__ == "__main__":
    main()
