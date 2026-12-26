import { z } from "zod"

export type Box = { label: string; x: number; y: number; w: number; h: number }
type ImageSize = { width: number; height: number }

export function iou(a: Box, b: Box) {
  const w = Math.max(0, Math.min(a.x + a.w, b.x + b.w) - Math.max(a.x, b.x))
  const h = Math.max(0, Math.min(a.y + a.h, b.y + b.h) - Math.max(a.y, b.y))
  const intersection = w * h
  return intersection / (a.w * a.h + b.w * b.h - intersection)
}

const identifier = z.int().nonnegative()
const coco = z.object({
  images: z.array(
    z.object({
      id: identifier,
      file_name: z.string(),
      width: identifier,
      height: identifier,
    })
  ),
  categories: z.array(
    z.object({
      id: identifier,
      name: z.string(),
      keypoints: z.array(z.string()).optional(),
    })
  ),
  annotations: z.array(
    z.object({
      image_id: identifier,
      category_id: identifier,
      bbox: z
        .tuple([z.number(), z.number(), z.number(), z.number()])
        .optional(),
      keypoints: z.array(z.number()).optional(),
    })
  ),
})

// CVAT may renumber categories, prefix image paths and include other frames.
function frame(text: string, file: string, expected: ImageSize) {
  const data = coco.parse(JSON.parse(text))
  const images = data.images.filter(
    (img) => img.file_name.split("/").pop() === file
  )
  const image = images[0]
  if (
    images.length !== 1 ||
    image.width !== expected.width ||
    image.height !== expected.height ||
    data.images.filter((item) => item.id === image.id).length !== 1
  )
    throw Error("Invalid frame")
  const categories = new Map(data.categories.map((c) => [c.id, c]))
  if (categories.size !== data.categories.length)
    throw Error("Duplicate category")
  return data.annotations
    .filter((a) => a.image_id === image.id)
    .map((a) => ({ ...a, category: categories.get(a.category_id) }))
}

export function parseBoxes(
  text: string,
  format: "txt" | "json",
  scene: ImageSize & { boxes: Box[] }
) {
  const { width, height, boxes } = scene
  const items =
    format === "json"
      ? frame(text, "head_view.png", scene).map(({ bbox, category }) => {
          if (!bbox || !category) throw Error("Missing COCO box")
          const [x, y, w, h] = bbox
          return { label: category.name, x, y, w, h }
        })
      : text
          .trim()
          .split(/\r?\n/)
          .map((row) => {
            const values = row.trim().split(/\s+/)
            if (
              values.length !== 5 ||
              !/^\d+$/.test(values[0]) ||
              !values.every((v) =>
                /^(?:\d+\.?\d*|\.\d+)(?:e[-+]?\d+)?$/i.test(v)
              )
            )
              throw Error("Invalid YOLO row")
            const [id, cx, cy, w, h] = values.map(Number)
            return {
              label: boxes[id]?.label,
              x: (cx - w / 2) * width,
              y: (cy - h / 2) * height,
              w: w * width,
              h: h * height,
            }
          })
  if (items.length !== boxes.length) throw Error("Expected one box per object")
  return boxes.map(({ label }) => {
    const item = items.find((b) => b.label === label)
    // Allow subpixel rounding in normalized YOLO coordinates.
    if (
      !item ||
      !(
        item.w > 0 &&
        item.h > 0 &&
        item.x >= -0.001 &&
        item.y >= -0.001 &&
        item.x + item.w <= width + 0.001 &&
        item.y + item.h <= height + 0.001
      )
    )
      throw Error("Invalid box")
    return item
  })
}

export function parsePose(
  text: string,
  pose: ImageSize & { points: { name: string }[] }
) {
  const items = frame(text, "pose.png", pose)
  const { category, keypoints } = items[0] ?? {}
  const names = category?.keypoints
  if (
    items.length !== 1 ||
    category?.name !== "person" ||
    names?.length !== pose.points.length ||
    keypoints?.length !== 3 * pose.points.length
  )
    throw Error("Invalid COCO skeleton")
  return pose.points.map(({ name }) => {
    const index = names.indexOf(name)
    const [x, y, v] = keypoints.slice(3 * index, 3 * index + 3)
    if (
      index < 0 ||
      ![0, 1, 2].includes(v) ||
      x < 0 ||
      x > pose.width ||
      y < 0 ||
      y > pose.height
    )
      throw Error("Invalid keypoint")
    return v ? { x, y, v } : null
  })
}
