import { labLink } from "./data_labs.ts"
import type { z } from "zod"
import type { zEntry, zStudyPatch } from "./generated/zod.gen"

export type Lesson = {
  key: string
  title: string
  group: string
  summary: string
  path: string
  chapter?: number
  pages?: number
  scenes?: number
  examples?: number
}

export type Entry = z.infer<typeof zEntry>
export type Change = z.input<typeof zStudyPatch>
export type Activity = {
  key: string
  page: number
  deck: string
  label: string
  kind: string
}
export type Hit = { key: string; title: string; anchor: string; detail: string }

export function chapterTitle(item: Lesson) {
  return item.key === "day2"
    ? "기구학"
    : item.title.replace(/^\d+장 /, "").split(":")[0]
}

export function readLink(key: string, anchor = "") {
  if (key.startsWith("lab-")) return labLink(key.slice(4))
  return (
    "/read/" +
    encodeURIComponent(key) +
    (anchor ? "#" + encodeURIComponent(anchor) : "")
  )
}

export function resumeLink(item: Lesson, entry?: Entry) {
  return readLink(item.key, entry?.anchor)
}

export function nextUp(lessons: Lesson[], entries: Entry[]) {
  const chapters = lessons.filter((item) => item.chapter)
  const recent = entries.find(
    (entry) =>
      !entry.completed && lessons.some((item) => item.key === entry.key)
  )
  return (
    lessons.find((item) => item.key === recent?.key) ??
    chapters.find(
      (item) => !entries.some((e) => e.key === item.key && e.completed)
    ) ??
    chapters[0]
  )
}
