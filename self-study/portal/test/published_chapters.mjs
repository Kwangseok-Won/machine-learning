// Exercise the static site through the public index, including its CDN runtime.
import assert from "node:assert/strict"
import { readFileSync } from "node:fs"
import { chromium } from "playwright"

const { base_url: home } = JSON.parse(
  readFileSync(new URL("../../site/public.json", import.meta.url), "utf8")
)
const chapters = Array.from({ length: 24 }, (_, i) => ({
  number: i + 1,
  key: i === 2 ? "day2" : "ch" + (i + 1),
}))
const browser = await chromium.launch({
  executablePath: process.env.BROWSER_EXE,
})
const context = await browser.newContext()
const failures = []

async function checkChapter({ number, key }) {
  const page = await context.newPage()
  const target = new URL(key + "/index.html", home).href
  const workers = []
  page.on("worker", (worker) => workers.push(worker.url()))
  try {
    const index = await page.goto(home, { waitUntil: "domcontentloaded" })
    assert.equal(index.status(), 200)
    const links = page.locator(".study-sets a")
    const link = links.nth(number - 1)
    assert.match(await link.innerText(), new RegExp("^" + number + "장\\s"))
    assert.equal(await link.evaluate((a) => a.href), target)

    const [response] = await Promise.all([
      page.waitForResponse(
        (r) => r.url() === target && r.request().isNavigationRequest()
      ),
      link.click(),
    ])
    assert.equal(response.status(), 200)
    await page.waitForURL(target, { waitUntil: "domcontentloaded" })
    assert.equal(
      await page.locator("#site-nav").getAttribute("data-site-here"),
      key
    )

    const exercise = page.locator("#python-practice")
    await exercise.locator(":scope > summary").click()
    const expected = (await exercise.locator("pre.out").innerText()).trim()
    assert.ok(expected.length > 0)
    await exercise.locator(".py-run").click()
    // An answer is complete only when the worker has returned and clearing is enabled.
    await exercise.locator(".py-clear").waitFor({ timeout: 220000 })
    const status = await exercise
      .locator(".py-result [role=status]")
      .innerText()
    const actual = (await exercise.locator(".py-output").innerText()).trim()
    assert.match(status, /실행을 마쳤습니다/, status + "\n" + actual)
    assert.ok(workers.includes(new URL("python_worker.js", home).href))
    assert.equal(actual, expected)
    console.log("PASS", number, target, JSON.stringify(actual))
  } catch (error) {
    console.error("FAIL", number, page.url(), error)
    failures.push(number)
  } finally {
    await page.close()
  }
}

try {
  // Limit concurrent WebAssembly runtimes and reuse Chromium's normal HTTP cache.
  for (let i = 0; i < chapters.length; i += 2) {
    await Promise.all(chapters.slice(i, i + 2).map(checkChapter))
  }
  assert.deepEqual(failures, [], "Failed chapters: " + failures.join(", "))
  console.log(
    `All ${chapters.length} index links and Pyodide outputs passed on`,
    home
  )
} finally {
  await browser.close()
}
