// Exercise the real CodeMirror controls on both the PR preview and GitHub Pages.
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
const page = await browser.newPage({ baseURL: home, hasTouch: true })
page.setDefaultTimeout(60000)
const errors = []
page.on("pageerror", (error) =>
  errors.push({ url: page.url(), stack: error.stack })
)

const model = ".cm-tools[data-language=mjcf]"
const tools = page.locator(model)
const pane = page.locator(model + " + .cm-pane")
const editor = pane.locator('.cm-content[contenteditable="true"]')
const source = page.locator(model + " + .cm-pane + pre")
const valid = page.locator(".mjcf-status[data-state=valid]")
const mark = pane.locator(".cm-lintRange-error, .cm-lintRange-warning")

async function visit(key) {
  const response = await page.goto(key + "/index.html", {
    waitUntil: "domcontentloaded",
    timeout: 180000,
  })
  assert.ok(response.ok(), page.url())
}

async function openModel(key, version) {
  await visit(key)
  // Each of these pages has exactly one complete model. The remaining
  // XML examples, including the abridged arm in chapter 4, are fragments.
  assert.equal(await tools.count(), 1, key)
  assert.equal(await tools.getAttribute("data-mjcf-version"), version)
  assert.match(await source.textContent(), /<mujoco[\s>]/)
  await tools.evaluate((element) => {
    for (let node = element; node; node = node.parentElement)
      if (node.tagName === "DETAILS") node.open = true
    element.scrollIntoView({ behavior: "instant", block: "center" })
  })
  await pane.locator('.cm-content[aria-readonly="true"]').waitFor()
  await tools.locator(".cm-edit").click()
  await editor.waitFor()
  await valid.waitFor()
  assert.equal(await mark.count(), 0, key)
}

async function replace(text) {
  await editor.press("ControlOrMeta+a")
  await page.keyboard.insertText(text)
}

try {
  await openModel("ch4", "3.17.0")
  const original = await source.textContent()
  const reset = tools.locator(".cm-reset")
  // Trigger a pending completion and leave the editor in the same browser task.
  await tools.evaluate((bar) => {
    bar.querySelector(".mjcf-complete").click()
    bar.querySelector(".cm-edit").click()
  })
  await pane.locator('.cm-content[aria-readonly="true"]').waitFor()
  // Keep the read-only state active past CodeMirror's completion debounce.
  await page.waitForTimeout(200)
  assert.deepEqual(errors, [])
  await tools.locator(".cm-edit").click()
  await editor.waitFor()
  for (const [prefix, suggestion] of [
    ["<bo", "body"],
    ["<geom po", "pos"],
    ['<geom type="sp', "sphere"],
  ]) {
    await replace("<mujoco><worldbody>" + prefix)
    await editor.press("Control+Space")
    await page
      .locator(".cm-tooltip-autocomplete .cm-completionLabel")
      .filter({ hasText: suggestion })
      .first()
      .waitFor()
    await editor.press("Escape")
  }

  for (const attribute of ['type="cube"', 'pos="0 1"', 'colour="red"']) {
    await reset.click()
    await valid.waitFor()
    await replace(original.replace('type="sphere"', attribute))
    await mark.first().waitFor()
    const error = page.locator(".mjcf-status[data-state=error]")
    await error.waitFor()
    assert.ok((await error.innerText()).trim(), attribute)
    await tools.locator(".mjcf-next").click()
    assert.ok(await editor.evaluate((e) => e === document.activeElement))
  }
  await reset.click()
  await valid.waitFor()
  assert.equal(await mark.count(), 0)
  assert.equal(await editor.innerText(), original)
  assert.equal(await source.textContent(), original)

  // The toolbar also provides completion on touchscreens without Ctrl+Space.
  await page.setViewportSize({ width: 360, height: 780 })
  await replace('<mujoco><worldbody><geom type="sp')
  await page.locator(".mjcf-status[data-state=error]").waitFor()
  await editor.press("Escape")
  // Stop smooth scrolling after the resize so the touch and the synthesized
  // click both land on the button.
  const complete = tools.locator(".mjcf-complete")
  await complete.evaluate((e) =>
    e.scrollIntoView({ behavior: "instant", block: "center" })
  )
  await complete.tap()
  const sphere = page
    .locator(".cm-tooltip-autocomplete .cm-completionLabel")
    .filter({ hasText: "sphere" })
    .first()
  await sphere.waitFor()
  await editor.press("Escape")
  await reset.click()
  await valid.waitFor()
  assert.ok(await tools.evaluate((e) => e.scrollWidth <= e.clientWidth + 1))
  await page.setViewportSize({ width: 1280, height: 840 })
  await openModel("decks/basics2", "3.17.0")
  await openModel("decks/mujoco", "3.17.0")
  await openModel("team", "4.0.1")
  await visit("ch6")
  assert.equal(await tools.count(), 0)
  assert.ok(
    await page
      .locator(".cm-tools[data-language=urdf] + .cm-pane + pre")
      .filter({ hasText: "<robot" })
      .count()
  )
  assert.deepEqual(errors, [])
  console.log(
    "MJCF versions, completions, diagnostics, reset and XML exclusions OK"
  )
} catch (error) {
  console.error(page.url(), errors)
  throw error
} finally {
  await browser.close()
}
