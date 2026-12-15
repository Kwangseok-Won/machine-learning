# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c09/b11_depth_noise.py
import mujoco
import numpy as np

from vision_scene import capture, scene_xml

model = mujoco.MjModel.from_xml_string(scene_xml())
data = mujoco.MjData(model)
color, depth = capture(model, data, "head")
R, G, B = (color[..., i].astype(int) for i in range(3))
red = (R > 100) & (G < 60) & (B < 60)
center_row, center_col = np.round(np.argwhere(red).mean(axis=0)).astype(int)
true_depth = np.median(depth[red])


def depth_camera(depth: np.ndarray, rng: np.random.Generator) -> np.ndarray:
    """A toy depth camera: noise proportional to the distance squared, and 5% of the pixels get no value (0)."""
    measured = depth + rng.normal(0, 0.01 * depth**2)
    measured[rng.random(depth.shape) < 0.05] = 0.0
    return measured


rng = np.random.default_rng(0)
results = {"one center pixel": [], "cup pixel mean": [], "cup pixel median": [], "median without 0s": []}
for _ in range(200):
    measured = depth_camera(depth, rng)
    cup = measured[red]
    results["one center pixel"].append(measured[center_row, center_col])
    results["cup pixel mean"].append(cup.mean())
    results["cup pixel median"].append(np.median(cup))
    results["median without 0s"].append(np.median(cup[cup > 0]))

print(f"{red.sum()} cup pixels, median without noise {true_depth:.4f}m")
for name, values in results.items():
    values = np.array(values)
    print(f"{name:17s}: bias {(values.mean() - true_depth) * 1000:+7.2f}mm, spread (standard deviation) {values.std() * 1000:6.2f}mm")
