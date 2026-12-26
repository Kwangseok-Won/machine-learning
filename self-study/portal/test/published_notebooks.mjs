// Use the site's own buttons, fresh Pyodide workers, CDN and sample inputs.
// Pass --original for the unedited archive, or notebook names to retry a subset.
import assert from "node:assert/strict"
import { readFileSync } from "node:fs"
import { chromium } from "playwright"

const read = (path) => readFileSync(new URL(path, import.meta.url), "utf8")
const base =
  process.env.COURSE_URL ??
  process.env.BASE_URL ??
  JSON.parse(read("../../site/public.json")).base_url
const { notebooks } = JSON.parse(
  read("../../exercise/runs/notebooks/browser.json")
)
const args = process.argv.slice(2)
const original = args.includes("--original")
const selected = args.filter((arg) => arg !== "--original")
const expectedNames = selected.length ? selected : Object.keys(notebooks)
for (const name of expectedNames)
  assert.ok(Object.hasOwn(notebooks, name), name)
const jobs = Number(process.env.NOTEBOOK_JOBS ?? process.env.JOBS ?? 2)
assert.ok(Number.isInteger(jobs) && jobs > 0)
const browser = await chromium.launch({
  executablePath: process.env.BROWSER_EXE,
  args: [
    "--disable-background-timer-throttling",
    "--disable-renderer-backgrounding",
    "--disable-backgrounding-occluded-windows",
    // For the short examples, avoid recompiling the runtime in every fresh worker.
    ...(original ? [] : ["--js-flags=--no-wasm-tier-up"]),
  ],
})
const context = await browser.newContext()
const checked = new Set()
const failures = []
const totals = { ok: 0, error: 0, skipped: 0, examples: 0 }

function archivedException(name, id) {
  const record = read("../../exercise/runs/notebooks/" + name + ".txt")
  const part = record.split("## cell " + id + " [")[1].split("\n## cell ")[0]
  return [...part.matchAll(/\[error\] (\w+)[:\n]/g)].at(-1)[1]
}

async function runNotebook(page, name, examples) {
  const section = page.locator('section.nb[data-nb="' + name + '"]')
  const expected = notebooks[name]
  const prefix = "nb-" + name + "-c"
  const samples = Object.keys(examples).filter((id) => id.startsWith(prefix))
  const useExamples = !original && samples.length > 0
  const action = useExamples ? "examples" : "all"
  console.log("RUN", name, action, page.url())
  const start = Date.now()
  await section
    .locator('.nbrun [data-act="' + action + '"]')
    .click({ timeout: 120000 })
  // The unedited timing lesson tests five billion divisors in Python.
  await section
    .and(
      page.locator(
        '[data-state="done"],[data-state="failed"],[data-state="stopped"]'
      )
    )
    .waitFor({
      state: "attached",
      timeout: original && name === "2026-09-22" ? 7200000 : 900000,
    })
  const message = await section.locator(".nbrun .st").innerText()
  assert.equal(await section.getAttribute("data-state"), "done", message)
  await section
    .locator(".live-body img")
    .evaluateAll((images) => Promise.all(images.map((img) => img.decode())))
  const cells = await section.locator(".cell.code").evaluateAll((nodes) =>
    nodes.map((c) => ({
      id: c.id.split("-c").at(-1),
      status: c.dataset.run,
      error: c
        .querySelector(".live-body pre.err")
        ?.textContent.trim()
        .split("\n")
        .at(-1),
      skipped: c.hasAttribute("data-skip"),
      example: c.querySelector("textarea.src-edit")?.value,
      result: c.querySelector(".live-body")?.textContent.trim().slice(-200),
    }))
  )
  assert.equal(cells.length, expected.code_cells)
  assert.deepEqual(
    cells.map((c) => c.id),
    Object.keys(expected.cells)
  )
  for (const cell of cells) {
    const key = prefix + cell.id
    const goal = original ? expected.cells[cell.id].status : "ok"
    assert.equal(cell.status, goal, key + " " + cell.result)
    assert.equal(cell.example, original ? undefined : examples[key], key)
    if (goal === "error") {
      const type = archivedException(name, cell.id)
      assert.ok(cell.error?.startsWith(type), key + " " + cell.error)
    } else {
      assert.ok(!cell.error, key + " " + cell.error)
    }
    if (goal === "skipped")
      assert.ok(cell.skipped && cell.result.includes("네트워크"), key)
    if (cell.skipped && !original)
      assert.match(
        cell.result,
        /2026-09-23T07:01:32Z[\s\S]+2026-09-23T16:01:34\.050128\+09:00/
      )
    if (cell.example && key === "nb-2026-10-16-c0")
      assert.equal(cell.result, "[1, 2, 3]")
    if (cell.example && key === "nb-2026-10-29-c3")
      assert.equal(cell.result, "False\nFalse\nFalse\nTrue\nTrue\nFalse\nFalse")
    if (cell.example) totals.examples++
    totals[cell.status]++
  }
  if (useExamples) {
    const sample = section.locator("#" + samples[0])
    await sample
      .locator(".cin .cm-tools")
      .waitFor({ state: "attached", timeout: 120000 })
    const source = await sample.locator("pre.nbcode").textContent()
    await sample.locator(".reset-btn").click({ timeout: 120000 })
    await sample.locator("textarea.src-edit").waitFor({ state: "detached" })
    assert.equal(await sample.locator("pre.nbcode").textContent(), source)
    assert.equal(await sample.getAttribute("data-example"), null)
  }
  assert.ok(!checked.has(name), name)
  checked.add(name)
  console.log(
    "PASS",
    name,
    cells.length,
    "cells",
    Math.round((Date.now() - start) / 1000) + "s",
    checked.size,
    JSON.stringify(totals)
  )
}

// One notebook owns a page's Python state at a time. Split large pages between
// tabs so the page with 23 notebooks cannot hold up shorter pages.
function batches(index) {
  const local = read("../../exercise/page/out/notebooks" + index + ".html")
  const expected = [
    ...local.matchAll(/<section class="nb" data-nb="([^"]+)">/g),
  ].map((m) => m[1])
  const { examples } = JSON.parse(
    local.match(/id="nb-config">(.+?)<\/script>/)[1]
  )
  const names = expected.filter((name) => expectedNames.includes(name))
  names.sort((a, b) => notebooks[b].seconds - notebooks[a].seconds)
  const size = Math.ceil(expectedNames.length / jobs)
  const tasks = []
  while (names.length)
    tasks.push({ index, expected, examples, batch: names.splice(0, size) })
  return tasks
}

async function runPage({ index, expected, examples, batch }) {
  const page = await context.newPage()
  const url = new URL("notebooks" + index + "/index.html", base).href
  page.on("pageerror", (error) => failures.push(url + " " + error.message))
  page.on("requestfailed", (req) =>
    console.warn(req.url(), req.failure()?.errorText)
  )
  try {
    const res = await page.goto(url, {
      waitUntil: "domcontentloaded",
      timeout: 240000,
    })
    assert.equal(res.status(), 200)
    const names = await page
      .locator("section.nb")
      .evaluateAll((nodes) => nodes.map((n) => n.dataset.nb))
    assert.deepEqual(names, expected)
    for (const name of batch) {
      try {
        await runNotebook(page, name, examples)
      } catch (error) {
        console.error("FAIL", name, error)
        failures.push(name)
      }
    }
  } catch (error) {
    console.error(url, error)
    failures.push(url)
  } finally {
    await page.close()
  }
}

try {
  const queue = [2, 3, 1, 4, 5].flatMap(batches)
  if (!original) queue.sort((a, b) => b.batch.length - a.batch.length)
  await Promise.all(
    Array.from({ length: Math.min(jobs, queue.length) }, async () => {
      while (queue.length) await runPage(queue.shift())
    })
  )
  assert.deepEqual(failures, [])
  assert.deepEqual([...checked].sort(), expectedNames.sort())
  console.log("PASS", checked.size, "notebooks", totals)
} finally {
  await browser.close()
}
