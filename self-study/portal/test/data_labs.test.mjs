import assert from "node:assert/strict"
import { test } from "node:test"
import { readFileSync } from "node:fs"
import { catalog } from "../lib/catalog.ts"
import { dataLabs, labLink } from "../lib/data_labs.ts"
import { readLink } from "../lib/model.ts"
import { iou, parseBoxes, parsePose } from "../lib/annotations.ts"
import scene from "../public/vision/scene.json" with { type: "json" }
import pose from "../public/vision/pose.json" with { type: "json" }

test("each data lab has a search result and a published source, without changing progress totals", () => {
  const results = catalog.search("D3.js")
  assert.equal(new Set(dataLabs.map((l) => l.id)).size, 8)
  for (const lab of dataLabs) {
    const hit = results.find((h) => h.key === "lab-" + lab.id)
    assert.equal(readLink(hit.key, hit.anchor), labLink(lab.id))
    assert.ok(!catalog.lessons.some((l) => l.key === hit.key))
    const page = catalog.lessons.find((item) => item.key === "ch" + lab.chapter)
    assert.ok(
      readFileSync("../site/out/" + page.path, "utf8").includes(
        'id="' + lab.anchor + '"'
      ),
      lab.id
    )
  }
  for (const term of ["CloudCompare", "CVAT"])
    assert.equal(
      catalog.search(term).filter((item) => item.key.startsWith("lab-")).length,
      2
    )
})

test("IoU is symmetric and matches a horizontal shift of ten pixels", () => {
  assert.deepEqual(
    scene.boxes.map((b) => {
      const shifted = { ...b, x: b.x + 10 }
      assert.equal(iou(b, b), 1)
      assert.equal(iou(b, { ...b, x: b.x + b.w }), 0)
      assert.equal(iou(b, shifted), iou(shifted, b))
      return iou(b, shifted).toFixed(3)
    }),
    ["0.701", "0.608", "0.677", "0.556"]
  )
})

const images = (file_name) => [
  { file_name: "default/" + file_name, id: 4, width: 640, height: 480 },
]
const coco = {
  images: images("head_view.png"),
  categories: scene.boxes.map(({ label }, i) => ({ name: label, id: i + 6 })),
  annotations: scene.boxes
    .map(({ x, y, w, h }, i) => ({
      image_id: 4,
      category_id: i + 6,
      bbox: [x, y, w, h],
    }))
    .reverse(),
}
const yolo = scene.boxes.map(({ x, y, w, h }, i) =>
  [i, (x + w / 2) / 640, (y + h / 2) / 480, w / 640, h / 480].join(" ")
)

test("COCO labels and normalized YOLO rows map back to the four RGB boxes", () => {
  assert.deepEqual(parseBoxes(JSON.stringify(coco), "json", scene), scene.boxes)
  assert.deepEqual(
    parseBoxes([...yolo].reverse().join("\r\n"), "txt", scene),
    scene.boxes
  )
})
test("wrong frame, invalid box, repeated, missing or unknown label are rejected", () => {
  for (const invalid of [
    { images: images("other.png") },
    { images: [...coco.images, ...coco.images] },
    { annotations: coco.annotations.slice(1) },
    { categories: [] },
  ]) {
    assert.throws(() =>
      parseBoxes(JSON.stringify({ ...coco, ...invalid }), "json", scene)
    )
  }
  for (const row of [
    "",
    "1 .5 .5 .2 .2",
    "0 .5 .5 0 .4",
    "0 .5 .5 .4 1.2",
    "0 -1 0 .1 .1",
    "0 .5 .5 1e999 1",
    "5 .5 .5 .2 .2",
  ]) {
    assert.throws(() =>
      parseBoxes([row, ...yolo.slice(1)].join("\n"), "txt", scene)
    )
  }
})

test("COCO skeleton follows joint names and ignores unlabeled points", () => {
  const points = [...pose.points].reverse()
  const data = {
    images: images("pose.png"),
    categories: [
      { id: 8, name: "person", keypoints: points.map((p) => p.name) },
    ],
    annotations: [
      {
        image_id: 4,
        category_id: 8,
        keypoints: points.flatMap(({ x, y }, i) => [x, y, i % 3]),
      },
    ],
  }
  const parse = () => parsePose(JSON.stringify(data), pose)
  const actual = parse()
  assert.equal(actual.at(-1), null)
  assert.equal(actual[9].x, pose.points[9].x)
  data.annotations[0].keypoints[2] = 3
  assert.throws(parse)
  data.annotations[0].keypoints.pop()
  assert.throws(parse)
})
