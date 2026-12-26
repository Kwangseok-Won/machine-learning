"""Check published data and original chapter outputs without MuJoCo or a GPU."""

import json
import re
import statistics
import struct
import unittest
from bisect import bisect_right
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[2]
PUBLIC = ROOT / "portal/public/vision"
OUTPUTS = ROOT / "robotics/en/09-robot-vision/outputs"


class VisionExports(unittest.TestCase):
    def vertices(self, filename, count, *, color=False):
        header, raw = (PUBLIC / filename).read_bytes().split(b"end_header\n", 1)
        self.assertTrue(header.startswith(b"ply\nformat binary_little_endian 1.0\n"))
        self.assertIn(f"element vertex {count}\n".encode(), header)
        properties = ["float x", "float y", "float z"]
        if color:
            properties.extend(["uchar red", "uchar green", "uchar blue"])
        self.assertEqual(re.findall("property (.*)", header.decode()), properties)
        vertex = struct.Struct("<fffBBB" if color else "<fff")
        self.assertEqual(len(raw), count * vertex.size)
        return vertex.iter_unpack(raw)

    def test_table_and_histogram(self):
        cloud = json.loads((PUBLIC / "scene.json").read_bytes())["cloud"]
        log = (OUTPUTS / "b09_pointcloud.txt").read_text(encoding="utf-8")
        self.assertIn(f"Number of points: {cloud['points']}\n", log)
        vertices = self.vertices("table.ply", cloud["points"], color=True)
        heights = []
        for i, (x, y, z, r, g, b) in enumerate(vertices):
            if i == 0:
                self.assertEqual((r, g, b), (29, 29, 34))
            if abs(x - 0.55) < 0.3 and abs(y) < 0.4:
                heights.append(z)
        self.assertEqual(len(heights), cloud["tablePoints"])
        self.assertEqual(round(statistics.median(heights), 4), cloud["median"])
        self.assertEqual(round(max(heights), 3), cloud["max"])
        self.assertIn(f"median {cloud['median']:.4f}m", log)
        self.assertIn(f"highest point {cloud['max']:.3f}m", log)
        bins = cloud["bins"]
        starts = [row["x0"] for row in bins]
        self.assertEqual(starts[1:], [row["x1"] for row in bins[:-1]])
        self.assertTrue(starts[0] <= min(heights) <= max(heights) < bins[-1]["x1"])
        counts = [0] * len(bins)
        for z in heights:
            counts[bisect_right(starts, z) - 1] += 1
        self.assertEqual(counts, [row["count"] for row in bins])

    def test_scan_pair(self):
        data = ROOT / "robotics/ch11/page/widget_data.json"
        pair = json.loads(data.read_bytes())["icp"]
        self.assertEqual(pair["truth"], [0.5, 0, 0])
        for name in ("target", "source"):
            vertices = self.vertices(f"scan_{name}.ply", 180)
            for (x, y, z), (u, v) in zip(vertices, pair[name], strict=True):
                self.assertAlmostEqual(x, u, places=6)
                self.assertAlmostEqual(y, v, places=6)
                self.assertEqual(z, 0)

    def coco(self, filename, task, image, metadata):
        png = (PUBLIC / image).read_bytes()
        with ZipFile(PUBLIC / filename) as archive:
            self.assertEqual(archive.read(f"images/default/{image}"), png)
            data = json.loads(archive.read(f"annotations/{task}_default.json"))
        width, height = struct.unpack_from(">II", png, 16)
        self.assertEqual((width, height), (metadata["width"], metadata["height"]))
        self.assertEqual(
            data["images"],
            [{"id": 1, "width": width, "height": height, "file_name": image}],
        )
        for obj in data["annotations"]:
            self.assertEqual(obj["image_id"], 1)
            x, y, w, h = obj["bbox"]
            self.assertTrue(0 <= x < x + w <= width and 0 <= y < y + h <= height)
            self.assertEqual(obj["area"], w * h)
            self.assertEqual(obj["segmentation"], [])
        return data["categories"], data["annotations"]

    def test_boxes(self):
        image = "head_view.png"
        self.assertEqual((PUBLIC / image).read_bytes(), (OUTPUTS / image).read_bytes())
        scene = json.loads((PUBLIC / "scene.json").read_bytes())
        categories, annotations = self.coco("boxes_coco.zip", "instances", image, scene)
        with ZipFile(PUBLIC / "boxes_yolo.zip") as archive:
            self.assertEqual(archive.read("train.txt"), b"images/train/head_view.png\n")
            self.assertEqual(
                archive.read("images/train/" + image), (PUBLIC / image).read_bytes()
            )
            yaml = archive.read("data.yaml").decode()
            labels = archive.read("labels/train/head_view.txt").decode().splitlines()
        log = (OUTPUTS / "b13_contours.txt").read_text(encoding="utf-8")
        rows = zip(scene["boxes"], categories, annotations, labels, strict=True)
        self.assertEqual(len(categories), 4)
        for i, (box, category, obj, line) in enumerate(rows):
            name = box["label"]
            x, y, w, h = [box[key] for key in ("x", "y", "w", "h")]
            self.assertRegex(log, rf"{name}: .*box x {x}~{x + w}, y {y}~{y + h}\n")
            self.assertEqual(category["name"], name)
            self.assertEqual(category["id"], obj["category_id"])
            self.assertEqual(obj["bbox"], [x, y, w, h])
            self.assertIn(f"  {i}: {name}\n", yaml)
            index, cx, cy, rw, rh = map(float, line.split())
            self.assertEqual(index, i)
            self.assertAlmostEqual((cx - rw / 2) * scene["width"], x, places=4)
            self.assertAlmostEqual((cy - rh / 2) * scene["height"], y, places=4)
            self.assertAlmostEqual(rw * scene["width"], w, places=4)
            self.assertAlmostEqual(rh * scene["height"], h, places=4)

    def test_pose(self):
        pose = json.loads((PUBLIC / "pose.json").read_bytes())
        (person,), (obj,) = self.coco(
            "pose_coco.zip", "person_keypoints", "pose.png", pose
        )
        self.assertEqual(person["name"], "person")
        self.assertEqual(obj["category_id"], person["id"])
        points = pose["points"]
        self.assertEqual(len(points), 17)
        self.assertEqual(obj["num_keypoints"], len(points))
        self.assertEqual(person["keypoints"], [p["name"] for p in points])
        self.assertEqual(
            obj["keypoints"], [v for p in points for v in (p["x"], p["y"], 2)]
        )
        x, y, w, h = obj["bbox"]
        for p in points:
            self.assertTrue(x <= p["x"] <= x + w and y <= p["y"] <= y + h)
        self.assertEqual(person["skeleton"], [[a + 1, b + 1] for a, b in pose["edges"]])
        self.assertEqual({i for edge in pose["edges"] for i in edge}, set(range(17)))


if __name__ == "__main__":
    unittest.main()
