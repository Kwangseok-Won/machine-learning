// Run every editor on the published course. Notebook cells have a separate runner.
import assert from "node:assert/strict"
import { readFileSync, appendFileSync, mkdirSync, writeFileSync } from "node:fs"
import { join } from "node:path"
import { chromium } from "playwright"
const cfg = JSON.parse(
  readFileSync(new URL("../../site/public.json", import.meta.url))
)
const home = process.env.COURSE_URL || cfg.base_url
const dir = process.env.AUDIT_DIR
if (dir) mkdirSync(dir, { recursive: true })
const keys = (obj) => Object.keys(obj).filter((k) => obj[k])
const all = [
  ...keys(cfg.pages).filter((k) => !/^notebooks\d+$/.test(k)),
  ...keys(cfg.decks).map((k) => "decks/" + k),
  ...(cfg.guide ? ["guide"] : []),
]
function suite(key) {
  if (key.startsWith("decks/")) return "slides"
  if (/^(exercise|midterm)\d+$|^solutions$/.test(key)) return "problems"
  return "chapters"
}
const selected = process.argv.slice(2)
// The workers empty the queue, so keep the selection itself.
const queue = selected.length
  ? [...selected]
  : all.filter((key) => !process.env.SUITE || suite(key) === process.env.SUITE)
assert.ok(
  queue.length && queue.every((key) => all.includes(key)),
  "Unknown page or suite"
)
const jobs = Number(process.env.JOBS || 2)
assert.ok(Number.isInteger(jobs) && jobs > 0)
const modes = {}
let figures = 0,
  graders = 0
const browser = await chromium.launch({
  executablePath: process.env.BROWSER_EXE,
  args: [
    "--enable-unsafe-swiftshader",
    "--disable-background-timer-throttling",
    "--disable-renderer-backgrounding",
    "--disable-backgrounding-occluded-windows",
  ],
})
const context = await browser.newContext()
let total = 0,
  failed = 0
async function check(key) {
  const page = await context.newPage()
  const file = dir && join(dir, key.replace("/", "-") + ".jsonl")
  const url = new URL(key === "index" ? "" : key + "/index.html", home).href
  let count = 0,
    errors = 0
  if (file) writeFileSync(file, "")
  page.on("pageerror", (e) => {
    errors++
    console.error(key, e.message.slice(0, 200))
  })
  await page.exposeFunction("saveAudit", (row) => {
    count++
    modes[row.mode] = (modes[row.mode] || 0) + 1
    figures += row.images
    if (row.grader) graders++
    if (!row.ok) {
      errors++
      console.error(
        key,
        row.anchor,
        row.file,
        row.i,
        row.status,
        row.text.slice(-320)
      )
    }
    if (file) appendFileSync(file, JSON.stringify(row) + "\n")
  })
  try {
    const response = await page.goto(url, {
      waitUntil: "domcontentloaded",
      timeout: 240000,
    })
    if (!response.ok()) throw Error("HTTP " + response.status())
    await page.waitForLoadState("load", { timeout: 30000 }).catch(() => {})
    const found = await page.evaluate(async () => {
      const buttons = [...document.querySelectorAll(".py-run")]
      if (
        document.querySelectorAll(".cm-tools[data-language=python]").length !==
        buttons.length
      )
        throw Error("Missing run button")
      for (const [i, b] of buttons.entries()) {
        const tools = b.closest(".cm-tools"),
          source = tools.nextElementSibling.nextElementSibling,
          panel = source.nextElementSibling
        if (tools.hidden)
          tools.closest(".prob")?.querySelector(".reveal")?.click()
        for (let p = b.parentElement; p; p = p.parentElement)
          if (p.tagName === "DETAILS") p.open = true
        const clone = source.cloneNode(true)
        clone.querySelectorAll(".ln").forEach((n) => n.remove())
        const code = clone.textContent,
          anchor = source.closest("[id]")?.id,
          file = source.closest("[data-file]")?.dataset.file
        const expected = source
          .closest("#python-practice")
          ?.querySelector("pre.out")?.textContent
        const grader =
          !!source.closest(".sol-body") &&
          tools.previousElementSibling?.textContent.includes("채점 셀")
        const start = performance.now()
        b.click()
        if (b.hasAttribute("aria-busy"))
          await new Promise((resolve) => {
            const observer = new MutationObserver(() => {
              if (!b.hasAttribute("aria-busy")) {
                observer.disconnect()
                resolve()
              }
            })
            observer.observe(b, {
              attributes: true,
              attributeFilter: ["aria-busy"],
            })
          })
        const status = panel.querySelector(
          ".py-result [role=status]"
        ).textContent
        const text = panel.querySelector(".py-output").textContent
        const images = [...panel.querySelectorAll(".py-output img")]
        await Promise.all(images.map((img) => img.decode()))
        const ok =
          !!panel.dataset.mode &&
          (status.startsWith("실행을 마쳤습니다.") ||
            status.startsWith("예상한 예외")) &&
          (!grader || text.includes("통과")) &&
          (!expected || expected.trim() === text.trim())
        await window.saveAudit({
          i,
          anchor,
          file,
          code,
          status,
          expected,
          grader,
          text: text.slice(-3000),
          images: images.length,
          ms: Math.round(performance.now() - start),
          ok,
          mode: panel.dataset.mode,
        })
        panel.querySelector(".py-clear").click()
      }
      return document.querySelectorAll(".py-run").length
    })
    if (
      found !== count ||
      (!count &&
        /^(decks\/|ch\d|day2|exercise\d|midterm\d|solutions|materials|wiki|team|cone|dwa|depth)/.test(
          key
        ))
    )
      throw Error("Unexpected inventory " + found + " vs " + count)
  } catch (e) {
    console.error("ERROR", key, e.message.slice(0, 500))
    errors++
  } finally {
    await page.close()
  }
  console.log(new Date().toISOString(), key, count, errors)
  total += count
  failed += errors
}
async function work() {
  while (queue.length) await check(queue.shift())
}
try {
  await Promise.all(Array.from({ length: jobs }, work))
} finally {
  await browser.close()
}
console.log({ home, total, failed, graders, figures, modes })
if (
  !selected.length &&
  (!process.env.SUITE || process.env.SUITE === "problems")
)
  assert.equal(graders, 140)
if (failed) process.exitCode = 1
