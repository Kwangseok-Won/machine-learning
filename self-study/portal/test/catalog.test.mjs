import assert from "node:assert/strict"
import { test } from "node:test"
import { readFileSync } from "node:fs"
import { catalog } from "../lib/catalog.ts"
import { nextUp, readLink, resumeLink } from "../lib/model.ts"

const { lessons, search } = catalog

test("public pages, named chapters and slide decks are indexed once", () => {
  const plan = JSON.parse(readFileSync("../site/public.json", "utf8"))
  const keys = new Set(lessons.map((item) => item.key))
  assert.equal(keys.size, lessons.length)
  for (const [key, on] of Object.entries(plan.pages))
    assert.equal(keys.has(key), on)
  for (const [id, on] of Object.entries(plan.decks))
    assert.equal(keys.has("deck-" + id), on)
  assert.equal(keys.has("guide"), plan.guide)
  assert.equal(keys.has("runner"), plan.pages.day2)
  assert.ok(lessons.every((item) => /^[a-zA-Z0-9_-]+$/.test(item.key)))
  assert.deepEqual(
    lessons
      .filter((item) => item.chapter)
      .slice(0, 3)
      .map((item) => item.key),
    ["ch1", "ch2", "day2"]
  )
  assert.ok(!JSON.stringify(lessons).includes("claude.ai"))
})

test("every chapter has a searchable Python exercise in order", () => {
  const chapters = lessons.filter((lesson) => lesson.chapter)
  assert.deepEqual(
    chapters.map((lesson) => lesson.chapter),
    Array.from({ length: 20 }, (_, i) => i + 1)
  )
  assert.deepEqual(
    search("Pyodide")
      .filter((hit) => hit.anchor === "python-practice")
      .map((hit) => hit.key),
    chapters.map((lesson) => lesson.key)
  )
})

test("section, slide, multi-word and empty searches", () => {
  assert.ok(
    search("야코비안").some((hit) => hit.key === "day2" && hit.anchor === "s35")
  )
  assert.ok(search("피드백 제어").some((hit) => hit.key === "ch1"))
  assert.ok(
    search("  washing   machine ").some(
      (hit) => hit.key.startsWith("deck-") && /^p\d+$/.test(hit.anchor)
    )
  )
  assert.ok(search("Sensor").length > 0)
  assert.deepEqual(search("  "), [])
  assert.equal(search("로봇", 3).length, 3)
})

test("resume skips stale records, respects completion and encodes fragments", () => {
  assert.equal(nextUp(lessons, []).key, "ch1")
  assert.equal(nextUp(lessons, [{ key: "ch1", completed: true }]).key, "ch2")
  assert.equal(nextUp(lessons, [{ key: "gone" }, { key: "day2" }]).key, "day2")
  assert.equal(readLink("deck-basics1", "p11"), "/read/deck-basics1#p11")
  assert.equal(
    resumeLink({ key: "day2" }, { anchor: "a#b" }),
    "/read/day2#a%23b"
  )
})
