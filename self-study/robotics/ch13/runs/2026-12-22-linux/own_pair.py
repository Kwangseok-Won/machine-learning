"""The 5 deg grid of the three joint angles (the figure cspace3): which poses are close to a pillar, and which only fold the
arm onto itself? CollisionChecker measures ten pairs; the last one is upper arm and wrist link."""

import numpy as np
from lab_scene import PILLARS, CollisionChecker
from scipy import ndimage

import mujoco

SHOULDER, OTHERS = np.arange(-170, 171, 5), np.arange(-150, 151, 5)          # deg


def main() -> None:
    checker = CollisionChecker()
    distance = np.empty((len(checker.pairs), len(SHOULDER), len(OTHERS), len(OTHERS)))
    for index in np.ndindex(distance.shape[1:]):
        checker.data.qpos[:] = np.deg2rad([SHOULDER[index[0]], OTHERS[index[1]], OTHERS[index[2]]])
        mujoco.mj_kinematics(checker.model, checker.data)
        for k, (a, b) in enumerate(checker.pairs):
            distance[(k, *index)] = mujoco.mj_geomDistance(checker.model, checker.data, a, b, 1.0, None)
    own, n = distance[-1], len(PILLARS)
    pillars = [distance[k:-1:n].min(axis=0) for k in range(n)]               # pairs run over the links, then over the pillars
    print(f"{own.size:,} poses")
    for limit in (0.03, 0.0):
        near = np.min(pillars, axis=0) < limit
        fold = own < limit
        print(f"below {limit * 1000:.0f} mm: {(near | fold).sum():,} poses, near a pillar {near.sum():,}, only the arm's own pair {(fold & ~near).sum():,}")
        same_for_every_shoulder = bool((fold == fold[:1]).all())
        elbow, wrist = np.meshgrid(OTHERS, OTHERS, indexing="ij")
        folded = fold[0]
        print(f"   own pair: the same for every shoulder angle {same_for_every_shoulder}, elbow from {np.abs(elbow[folded]).min()} deg, "
              f"wrist from {np.abs(wrist[folded]).min()} deg, both to the same side {bool((np.sign(elbow[folded]) == np.sign(wrist[folded])).all())}, "
              f"pieces {ndimage.label(folded)[1]}")
        blobs = [p < limit for p in pillars]
        print("   pieces of each pillar's blob", [ndimage.label(b)[1] for b in blobs], "| poses in two blobs:",
              {f"{i + 1} and {j + 1}": int((blobs[i] & blobs[j]).sum()) for i in range(n) for j in range(i + 1, n)})


if __name__ == "__main__":
    main()
