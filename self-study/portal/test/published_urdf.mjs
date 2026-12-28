// Exercise URDF version changes and link references in the published editor.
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

const model = ".cm-tools[data-language=urdf]"
const example = page.locator(".snip").filter({ has: page.locator(model) })
const tools = example.locator(model)
const editor = example.locator('.cm-content[contenteditable="true"]')
const source = example.locator("pre[data-lang=xml]")
const reset = tools.locator(".cm-reset")

async function checkStatus(version, state, container = example) {
  const tools = container.locator(model)
  const mark = container.locator(".cm-lintRange-error, .cm-lintRange-warning")
  const status = tools.locator(`.urdf-status[data-state=${state}]`)
  await status.waitFor()
  assert.equal(await tools.getAttribute("data-urdf-version"), version)
  assert.ok((await tools.locator(".urdf-badge").innerText()).includes(version))
  if (state === "valid") assert.equal(await mark.count(), 0)
  else {
    assert.ok((await status.innerText()).trim())
    await mark.first().waitFor()
  }
}

async function visit(path) {
  const response = await page.goto(path + "/index.html", {
    waitUntil: "domcontentloaded",
    timeout: 180000,
  })
  assert.ok(response.ok(), page.url())
}

async function openModel(container, name) {
  const tools = container.locator(model)
  const pane = container.locator(model + " + .cm-pane")
  const original = container.locator(model + " + .cm-pane + pre")
  assert.ok((await original.textContent()).includes(`<robot name="${name}">`))
  await tools.evaluate((element) => {
    for (let node = element; node; node = node.parentElement)
      if (node.tagName === "DETAILS") node.open = true
    element.scrollIntoView({ behavior: "instant", block: "center" })
  })
  await pane.locator('.cm-content[aria-readonly="true"]').waitFor()
  await tools.locator(".cm-edit").click()
  await pane.locator('.cm-content[contenteditable="true"]').waitFor()
  await checkStatus("1.0", "valid", container)
}

async function replace(text) {
  await editor.press("ControlOrMeta+a")
  await page.keyboard.insertText(text)
}

async function expectSuggestion(label) {
  await page
    .locator(".cm-tooltip-autocomplete .cm-completionLabel")
    .filter({ hasText: label })
    .first()
    .waitFor()
  await editor.press("Escape")
}

try {
  await visit("ch6")
  await openModel(example, "waist_only")
  const original = await source.textContent()
  // Change one feature at a time. Only changing the version should clear the error.
  const capsule = original.replace(
    '<link name="link1"/>',
    '<link name="link1"><visual><geometry><capsule radius="0.02" length="0.3"/></geometry></visual></link>'
  )
  await replace(capsule)
  await checkStatus("1.0", "error")
  const v11 = capsule.replace("<robot ", '<robot version="1.1" ')
  await replace(v11)
  await checkStatus("1.1", "valid")
  const acceleration = v11.replace("<limit ", '<limit acceleration="2" ')
  await replace(acceleration)
  await checkStatus("1.1", "error")
  await replace(acceleration.replace('version="1.1"', 'version="1.2"'))
  await checkStatus("1.2", "valid")

  for (const invalid of [
    original.replace('type="revolute"', 'type="revolut"'),
    original.replace('<child link="link1"', '<child link="no_such_link"'),
  ]) {
    await replace(invalid)
    await checkStatus("1.0", "error")
    await tools.locator(".urdf-next").click()
    assert.ok(await editor.evaluate((e) => e === document.activeElement))
    await reset.click()
    await checkStatus("1.0", "valid")
  }
  assert.equal(await editor.innerText(), original)
  assert.equal(await source.textContent(), original)

  await replace(original.split('type="revolute"')[0] + 'type="re')
  await editor.press("Control+Space")
  await expectSuggestion("revolute")
  await reset.click()
  await checkStatus("1.0", "valid")

  await page.setViewportSize({ width: 360, height: 780 })
  await replace(original.split("<parent ")[0] + '<parent link="base')
  await checkStatus("1.0", "error")
  await editor.press("Escape")
  const complete = tools.locator(".urdf-complete")
  await complete.evaluate((button) =>
    button.scrollIntoView({ behavior: "instant", block: "center" })
  )
  await complete.tap()
  await expectSuggestion("base_link")
  await reset.click()
  await checkStatus("1.0", "valid")
  assert.ok(await tools.evaluate((e) => e.scrollWidth <= e.clientWidth + 1))

  await page.setViewportSize({ width: 1280, height: 840 })
  // Additional course files are inserted dynamically when chapter 6 loads.
  await openModel(
    page.locator('[data-file$="/two_link_arm.urdf"]'),
    "two_link_arm"
  )
  for (const file of ["example_arm", "three_joint_arm"]) {
    const xacro = page.locator(`[data-file$="/${file}.urdf.xacro"] .cm-tools`)
    assert.equal(await xacro.getAttribute("data-language"), "xml")
  }

  await visit("decks/urdf")
  await openModel(page.locator("#p8 .dk-code"), "waist_only")
  for (const [slide, fragment] of [
    [12, "<joint"],
    [53, "<xacro:macro"],
    [95, "<xacro:arg"],
  ]) {
    const xml = page.locator(
      `#p${slide} .cm-tools[data-language=xml] + .cm-pane + pre`
    )
    assert.ok((await xml.textContent()).includes(fragment), fragment)
  }
  assert.deepEqual(errors, [])
  console.log(
    "URDF versions, links, completions, diagnostics, reset and Xacro exclusions OK"
  )
} catch (error) {
  console.error(page.url(), errors)
  throw error
} finally {
  await browser.close()
}
