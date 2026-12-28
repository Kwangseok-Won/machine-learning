import { test } from "node:test"
import assert from "node:assert/strict"
import { getStudy, StudyError, updateStudy } from "../lib/study_api.ts"

const entry = {
  key: "ch1",
  progress: 17,
  completed: false,
  bookmarked: true,
  note: "draft",
  anchor: "s2",
  updated_at: "2026-12-26T12:30:45.987654Z",
}

test("validate history before rendering and forward cancellation", async (t) => {
  const signal = new AbortController().signal
  t.mock.method(globalThis, "fetch", async (url, options) => {
    assert.equal(url, "/api/study")
    assert.equal(options.signal, signal)
    assert.equal(options.cache, "no-store")
    return Response.json({ entries: [entry] })
  })
  assert.deepEqual(await getStudy(signal), [entry])
})

test("partial writes keep unrelated fields absent and survive pagehide", async (t) => {
  t.mock.method(globalThis, "fetch", async (url, options) => {
    assert.equal(url, "/api/study/ch1")
    assert.equal(options.method, "PATCH")
    assert.equal(options.keepalive, true)
    assert.deepEqual(JSON.parse(options.body), { progress: 17 })
    return Response.json(entry)
  })
  assert.deepEqual(await updateStudy("ch1", { progress: 17 }), entry)
})

test("reject invalid patches without sending the input", async (t) => {
  const request = t.mock.method(globalThis, "fetch", async () =>
    Response.json(entry)
  )
  for (const change of [
    {},
    { progress: undefined },
    { note: null },
    { progress: 1.5 },
    { bookmarked: true, extra: 1 },
    { completed: 0 },
    { note: "x".repeat(5001) },
  ]) {
    await assert.rejects(updateStudy("ch1", change), {
      name: "Error",
      status: 422,
    })
  }
  await assert.rejects(updateStudy("../other", { note: "x" }), { status: 422 })
  assert.equal(request.mock.callCount(), 0)
})

test("reject invalid or unrelated server data and hide raw error bodies", async (t) => {
  const responses = [
    Response.json({ entries: [{ ...entry, progress: 101 }] }),
    Response.json({ ...entry, key: "ch2" }),
    Response.json(
      { type: "about:blank", title: "Invalid", status: 422, detail: "draft" },
      {
        status: 422,
        headers: { "content-type": "application/problem+json; charset=utf-8" },
      }
    ),
    new Response("draft", { status: 500 }),
  ]
  t.mock.method(globalThis, "fetch", async () => responses.shift())
  await assert.rejects(getStudy(new AbortController().signal), StudyError)
  for (const status of [0, 422, 0]) {
    await assert.rejects(
      updateStudy("ch1", { note: "draft" }),
      (error) =>
        error instanceof StudyError &&
        error.status === status &&
        !String(error).includes("draft")
    )
  }
})
