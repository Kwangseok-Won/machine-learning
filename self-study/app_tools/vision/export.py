# /// script
# requires-python = ">=3.12"
# dependencies = [
#   "matplotlib==3.11.2",
#   "mujoco==4.0.1",
#   "numpy==2.5.5",
#   "opencv-python-headless==5.1.0.95",
#   "pillow==13.0.0",
# ]
# ///
"""Rebuild the offline CloudCompare and CVAT exercises from chapters 9-11."""

import json
import os
import shutil
import sys
from contextlib import chdir
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZipInfo

import cv2
import numpy as np
from PIL import Image

import mujoco

ROOT = Path(__file__).resolve().parents[2]
ROBOTICS = ROOT / "robotics"
VISION = ROBOTICS / "en/09-robot-vision"
POSE = ROBOTICS / "en/10-human-pose"
OUT = ROOT / "portal/public/vision"
WIDTH, HEIGHT = 640, 480


def encode(data):
    return json.dumps(data, separators=(",", ":"), allow_nan=False) + "\n"


def archive(filename, files):
    with ZipFile(OUT / filename, "w") as target:
        for path, data in files.items():
            # Explicit ZipInfo gives each file a fixed timestamp.
            target.writestr(ZipInfo(path), data)


def coco(filename, task, image, categories, annotations):
    dataset = {
        "info": {"description": "Synthetic robotics tutorial reference"},
        "licenses": [],
        "images": [{"id": 1, "width": WIDTH, "height": HEIGHT, "file_name": image}],
        "categories": categories,
        "annotations": annotations,
    }
    archive(
        filename,
        {
            f"images/default/{image}": (OUT / image).read_bytes(),
            f"annotations/{task}_default.json": encode(dataset),
        },
    )


def annotation(category, box):
    return {
        "id": category,
        "image_id": 1,
        "category_id": category,
        "bbox": box,
        "area": box[2] * box[3],
        "iscrowd": 0,
        "segmentation": [],
    }


def ply(filename, xyz, rgb=None):
    fields = [("xyz", "<f4", (3,))]
    properties = "".join(f"property float {axis}\n" for axis in "xyz")
    if rgb is not None:
        fields.append(("rgb", "u1", (3,)))
        for color in ("red", "green", "blue"):
            properties += f"property uchar {color}\n"
    vertices = np.empty(len(xyz), dtype=fields)
    vertices["xyz"] = xyz
    if rgb is not None:
        vertices["rgb"] = rgb
    header = (
        "ply\nformat binary_little_endian 1.0\ncomment units meters\n"
        f"element vertex {len(xyz)}\n{properties}end_header\n"
    )
    (OUT / filename).write_bytes(header.encode("ascii") + vertices.tobytes())


def table_cloud(image):
    # This example executes on import and writes its figure in the scratch folder.
    import b09_pointcloud as example

    xyz = example.points_world[example.near].astype("<f4")
    ply("table.ply", xyz, image.reshape(-1, 3)[example.near])
    # Match b09's tabletop selection on the actual float32 PLY coordinates.
    x, y, z = xyz.T.astype(float)
    heights = z[(np.abs(x - 0.55) < 0.3) & (np.abs(y) < 0.4)]
    edges = np.arange(745, 876, 10) / 1000
    counts, _ = np.histogram(heights, bins=edges)
    if counts.sum() != len(heights):
        raise ValueError("Table height outside histogram range")
    return {
        "points": len(xyz),
        "tablePoints": len(heights),
        "median": round(float(np.median(heights)), 4),
        "max": round(float(heights.max()), 3),
        "bins": [
            {"x0": edges[i], "x1": edges[i + 1], "count": int(count)}
            for i, count in enumerate(counts)
        ],
    }


def scene():
    from color_finder import find_objects

    # Reuse the exact RGB pixels from the course even across different GL drivers.
    image_path = OUT / "head_view.png"
    shutil.copyfile(VISION / "outputs/head_view.png", image_path)
    image = np.asarray(Image.open(image_path).convert("RGB"))
    objects = find_objects(image)
    boxes, categories, annotations = [], [], []
    names, labels = [], []
    for i, (name, obj) in enumerate(objects.items()):
        box = cv2.boundingRect(obj["contour"])
        x, y, w, h = box
        boxes.append({"label": name, "x": x, "y": y, "w": w, "h": h})
        categories.append({"id": i + 1, "name": name, "supercategory": "object"})
        annotations.append(annotation(i + 1, box))
        names.append(f"  {i}: {name}\n")
        labels.append(
            f"{i} {(x + w / 2) / WIDTH:.8f} {(y + h / 2) / HEIGHT:.8f} "
            f"{w / WIDTH:.8f} {h / HEIGHT:.8f}\n"
        )
    coco("boxes_coco.zip", "instances", image_path.name, categories, annotations)
    archive(
        "boxes_yolo.zip",
        {
            "data.yaml": "path: ./\ntrain: train.txt\nnames:\n" + "".join(names),
            "train.txt": "images/train/head_view.png\n",
            "images/train/head_view.png": image_path.read_bytes(),
            "labels/train/head_view.txt": "".join(labels),
        },
    )
    data = {
        "width": WIDTH,
        "height": HEIGHT,
        "boxes": boxes,
        "cloud": table_cloud(image),
    }
    (OUT / "scene.json").write_text(encode(data), encoding="utf-8")


def pose():
    """Reproduce the front camera of b08_synth_detect, before model inference."""
    from camera_tools import look_at, make_camera, project
    from human_model import keypoints_3d
    from human_scene import human_xml
    from skeleton_tools import BONES, INDEX, KEYPOINT_NAMES

    joints = keypoints_3d(
        right_arm=np.deg2rad([120, 0, -90, 60]),
        left_arm=np.deg2rad([10, 0, 0, 20]),
    )
    position, target, focal = [3, 0, 1.2], [0, 0, 0.9], 600.0
    rotation = look_at(position, target)
    fovy = np.rad2deg(2 * np.arctan(HEIGHT / 2 / focal))
    xml = human_xml(joints, position, rotation[:, 0], -rotation[:, 1], fovy)
    model = mujoco.MjModel.from_xml_string(xml)
    state = mujoco.MjData(model)
    mujoco.mj_forward(model, state)
    with mujoco.Renderer(model, HEIGHT, WIDTH) as renderer:
        renderer.update_scene(state, camera="cam")
        Image.fromarray(renderer.render()).save(OUT / "pose.png")
        renderer.enable_segmentation_rendering()
        renderer.update_scene(state, camera="cam")
        # In human_scene the floor is geom 0. Background pixels have ID -1.
        mask = (renderer.render()[:, :, 0] > 0).astype(np.uint8)
    camera = make_camera(position, target, focal, WIDTH, HEIGHT)
    xy = np.round(project(camera, joints), 3)
    points = [
        {"name": name, "x": x, "y": y}
        for name, (x, y) in zip(KEYPOINT_NAMES, xy, strict=True)
    ]
    edges = [[INDEX[a], INDEX[b]] for a, b in BONES]
    data = {"width": WIDTH, "height": HEIGHT, "points": points, "edges": edges}
    (OUT / "pose.json").write_text(encode(data), encoding="utf-8")
    person = {
        "id": 1,
        "name": "person",
        "supercategory": "person",
        "keypoints": KEYPOINT_NAMES,
        "skeleton": [[i + 1, j + 1] for i, j in edges],
    }
    label = annotation(1, cv2.boundingRect(mask))
    label["num_keypoints"] = len(points)
    label["keypoints"] = [value for x, y in xy for value in (x, y, 2)]
    coco("pose_coco.zip", "person_keypoints", "pose.png", [person], [label])


def scans():
    widget = ROBOTICS / "ch11/page/widget_data.json"
    pair = json.loads(widget.read_text(encoding="utf-8"))["icp"]
    for name in ("source", "target"):
        xy = pair[name]
        ply(f"scan_{name}.ply", np.column_stack((xy, np.zeros(len(xy)))))


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    os.environ["MPLBACKEND"] = "Agg"
    sys.dont_write_bytecode = True
    sys.path[:0] = [str(VISION), str(POSE)]
    with TemporaryDirectory() as scratch, chdir(scratch):
        scene()
        pose()
        scans()
