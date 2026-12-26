// Check the same built pages in the PR preview and after publishing.
import assert from "node:assert/strict"
import { readFileSync } from "node:fs"
import { chromium } from "playwright"

const home =
  process.env.COURSE_URL ||
  JSON.parse(readFileSync(new URL("../../site/public.json", import.meta.url)))
    .base_url
const browser = await chromium.launch({
  executablePath: process.env.BROWSER_EXE,
})
const page = await browser.newPage({
  viewport: { width: 360, height: 800 },
  isMobile: true,
})
page.setDefaultTimeout(60000)
const errors = []
page.on("pageerror", (e) => errors.push({ url: page.url(), stack: e.stack }))

async function visit(path) {
  const response = await page.goto(new URL(path, home).href, {
    waitUntil: "domcontentloaded",
    timeout: 180000,
  })
  assert.ok(response.ok(), page.url())
}
async function show(locator) {
  await locator.evaluate((element) => {
    for (let node = element; node; node = node.parentElement)
      if (node.tagName === "DETAILS") node.open = true
    element.scrollIntoView({ behavior: "instant", block: "center" })
  })
}

async function checkCode(container, first = 1) {
  const content = container.locator('.cm-content[aria-readonly="true"]').first()
  await content.waitFor()
  const numbers = container.locator(".cm-lineNumbers").first()
  await numbers.waitFor()
  assert.equal((await numbers.innerText()).split("\n")[0], String(first))
  assert.ok(
    await container
      .locator(".cm-scroller")
      .first()
      .evaluate((e) => e.scrollWidth <= e.clientWidth + 1)
  )
  return content
}

// Long documents are virtualized, so measure the scroll port, not the rendered lines.
async function checkScroll(host, expected) {
  const scroller = host.locator(".cm-scroller")
  await scroller.waitFor()
  const { height, limit, moved } = await scroller.evaluate((element) => {
    const rem = parseFloat(getComputedStyle(document.documentElement).fontSize)
    element.scrollTo({ top: element.scrollHeight, behavior: "instant" })
    const moved =
      element.scrollTop > 0 &&
      ["auto", "scroll"].includes(getComputedStyle(element).overflowY)
    element.scrollTo({ top: 0, behavior: "instant" })
    return {
      height: element.clientHeight,
      limit: Math.min(innerHeight * 0.65, 36 * rem),
      moved,
    }
  })
  assert.ok(height > 0 && height <= limit + 1, `${height}px exceeds ${limit}px`)
  assert.equal(moved, expected, String(host))
}

try {
  await visit("")
  const sessions = page.locator("table.sessions").first()
  await show(sessions)
  await sessions
    .locator(":scope[data-study-rows] td[data-study-label]")
    .first()
    .waitFor()
  assert.ok(
    await sessions.evaluate(
      (table) =>
        table.parentElement.scrollWidth <= table.parentElement.clientWidth + 1
    )
  )
  // A table created in a closed fold is measured on open. Hidden rows stay filtered.
  await page.evaluate(() => {
    const fold = document.createElement("details")
    fold.id = "test-table"
    fold.innerHTML =
      '<summary>Table</summary><div class="tbl"><table><thead><tr><th>A</th><th>B</th><th>C</th></tr></thead><tbody><tr><td>1</td><td>2</td><td>3</td></tr><tr hidden><td>4</td><td>5</td><td>6</td></tr></tbody></table></div>'
    document.body.append(fold)
  })
  const fixture = page.locator("#test-table")
  await fixture
    .locator("table[data-study-table]")
    .waitFor({ state: "attached" })
  await fixture.locator("summary").click()
  await fixture.locator("table[data-study-rows]").waitFor()
  assert.ok(await fixture.locator("[hidden]").isHidden())
  await page.setViewportSize({ width: 1280, height: 900 })
  await fixture.locator("table:not([data-study-compact])").waitFor()
  await page.setViewportSize({ width: 320, height: 760 })

  await visit("ch17/index.html")
  await page
    .locator(".rm .tbl.stacked .tbl-label")
    .first()
    .waitFor({ state: "attached" })
  assert.equal(await page.locator(".tbl-hint").count(), 0)
  const wide = await page
    .locator(".rm .tbl")
    .evaluateAll(
      (boxes) =>
        boxes.filter((b) => b.clientWidth && b.scrollWidth > b.clientWidth + 1)
          .length
    )
  assert.equal(wide, 0)
  console.log("Reference tables fit narrow screens and respond to resizing")

  await visit("ch1/index.html#python-practice")
  const starter = page.locator("#python-practice")
  const source = starter.locator("pre[data-lang=python]")
  const original = await source.textContent()
  const code = await checkCode(starter)
  await checkScroll(starter.locator(".cm-pane"), false)
  assert.ok((await code.locator(".cm-line span").count()) > 0)
  assert.equal(await code.innerText(), original)
  await starter
    .locator("pre.out + .study-terminal[data-ready=true] .xterm")
    .waitFor()
  assert.equal(
    await starter.locator("pre.out").textContent(),
    "0.5\n0.75\n0.875\n0.9375"
  )
  const toggle = starter.locator(".cm-edit")
  await toggle.click()
  const editor = starter.locator('.cm-content[contenteditable="true"]')
  await editor.press("Control+End")
  await page.keyboard.insertText("\nprint('draft')")
  // Switch modes before CodeMirror's delayed completion query can run.
  await toggle.evaluate((button) => button.click())
  assert.equal(await code.innerText(), original)
  assert.equal(await source.textContent(), original)
  await page.evaluate(() => (document.documentElement.dataset.theme = "dark"))
  await toggle.click()
  assert.match(await editor.innerText(), /draft/)
  await editor.press("Control+z")
  assert.equal(await editor.innerText(), original)
  await editor.press("Control+Shift+z")
  assert.match(await editor.innerText(), /draft/)
  await starter.locator(".cm-reset").click()
  assert.equal(await editor.innerText(), original)
  await checkScroll(starter.locator(".cm-pane"), false)

  await visit("dwa/index.html")
  const excerpt = page
    .locator(".snip")
    .filter({ has: page.locator("pre .ln") })
    .first()
  await show(excerpt)
  await checkCode(excerpt, 5)
  const setup = page.locator(".py-setup").first()
  await show(setup)
  await checkCode(setup)

  await visit("decks/py3/index.html#p16")
  const quote = page.locator("#p16 .rd")
  await show(quote)
  await checkCode(quote)
  assert.equal(await quote.locator(".cm-tools").count(), 0)
  const example = page.locator("#p16 .dk-code").first()
  await show(example)
  await checkCode(example)

  await visit("notebooks1/index.html")
  const cell = page.locator(".cell.code").first()
  await show(cell)
  const input = await checkCode(cell)
  assert.equal(
    await input.innerText(),
    await cell.locator("pre.nbcode").textContent()
  )
  assert.equal(await cell.locator(".couts .cm-editor").count(), 0)
  const sudoku = page
    .locator(".cell.code")
    .filter({ hasText: "# sudoku solver" })
  await show(sudoku)
  await checkScroll(sudoku.locator(".cm-reading"), true)

  await page.setViewportSize({ width: 1280, height: 960 })
  await visit("team/index.html")
  const scene = page.locator("#code-desk-v0")
  await show(scene.locator(".cm-tools"))
  await checkScroll(scene.locator(".cm-pane"), true)
  await scene.locator(".cm-edit").click()
  await scene.locator('.cm-content[contenteditable="true"]').waitFor()
  await checkScroll(scene.locator(".cm-pane"), true)
  assert.deepEqual(errors, [])
  console.log(
    "Numbered CodeMirror sources, scrolling, draft, reset, excerpts, setup, slides and notebook inputs OK"
  )
} catch (error) {
  console.error(page.url(), errors)
  throw error
} finally {
  await browser.close()
}
