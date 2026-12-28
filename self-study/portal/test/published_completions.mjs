// Exercise completion across real chapter executions and notebook kernel restarts.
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
const page = await browser.newPage({ baseURL: home })
page.setDefaultTimeout(60000)
const errors = []
page.on("pageerror", (error) =>
  errors.push({ url: page.url(), stack: error.stack })
)
// Worker console messages also catch side effects outside redirected stdout.
page.on("console", (message) => {
  if (message.text().includes("UNEXPECTED_COMPLETION_CALL"))
    errors.push(message.text())
})

async function visit(path) {
  const response = await page.goto(path, {
    waitUntil: "domcontentloaded",
    timeout: 180000,
  })
  assert.ok(response.ok(), page.url())
}

const editable = '.cm-content[contenteditable="true"]'
const labels = page.locator(".cm-tooltip-autocomplete .cm-completionLabel")

async function suggest(editor, prefix, expected, absent) {
  // Replace the entire document. Static completion cannot use the previous source.
  await editor.press("ControlOrMeta+a")
  await page.keyboard.type(prefix)
  for (const name of expected) {
    await labels
      .filter({ hasText: new RegExp("^" + name + "$") })
      .first()
      .waitFor()
  }
  // A known built-in must be visible before checking for a missing runtime name.
  if (absent)
    assert.ok(!(await labels.allTextContents()).includes(absent), absent)
  await editor.press("Escape")
  await labels.first().waitFor({ state: "hidden" })
  assert.equal(await editor.innerText(), prefix)
}

async function checkChapter() {
  await visit("ch1/index.html#python-practice")
  const starter = page.locator("#python-practice[open]")
  const original = await starter.locator("pre[data-lang=python]").textContent()
  await starter.locator(".cm-edit").click()
  const editor = starter.locator(editable)
  await editor.press("ControlOrMeta+a")
  await page.keyboard.insertText(
    [
      "import math as triglab",
      "import numpy as vectors",
      "from numpy import linalg as solver",
      "positions = vectors.array([1, 2, 3])",
      "print_runtime_gain = 3",
      "",
      "def runtime_distance(x, y):",
      "    return triglab.hypot(x, y)",
      "",
      "def report_call(name):",
      "    from js import console",
      "    print('UNEXPECTED_COMPLETION_CALL', name)",
      "    console.error('UNEXPECTED_COMPLETION_CALL', name)",
      "",
      "class Axis:",
      "    def __init__(self):",
      "        self.target_angle = 90",
      "",
      "    @property",
      "    def current_angle(self):",
      "        report_call('property')",
      "        return 0",
      "",
      "    def move_to(self, angle):",
      "        self.target_angle = angle",
      "",
      "    def __dir__(self):",
      "        report_call('__dir__')",
      "        return []",
      "",
      "axis = Axis()",
      "print(runtime_distance(3, 4))",
    ].join("\n")
  )
  await starter.locator(".py-run").click()
  await starter.locator(".py-clear").waitFor({ timeout: 320000 })
  const output = await starter.locator(".py-output").textContent()
  assert.match(
    await starter.locator(".py-result [role=status]").innerText(),
    /실행을 마쳤습니다/,
    output
  )
  assert.equal(output.trim(), "5.0")
  await suggest(editor, "triglab.isc", ["isclose"])
  await suggest(editor, "solver.eigh", ["eigh"])
  await suggest(editor, "vectors.linalg.in", ["inv"])
  await suggest(editor, "positions.sha", ["shape"])
  await editor.press("ControlOrMeta+a")
  await page.keyboard.type("positions.resh")
  await labels
    .filter({ hasText: /^reshape$/ })
    .first()
    .click()
  assert.equal(await editor.innerText(), "positions.reshape")
  await starter.locator(".py-clear").click()
  await suggest(editor, "runtime_dis", ["runtime_distance"])
  await suggest(editor, "axis.tar", ["target_angle"])
  await suggest(editor, "axis.cur", ["current_angle"])
  await suggest(editor, "axis.mov", ["move_to"])
  await suggest(editor, "pri", ["print", "print_runtime_gain"])

  const other = page
    .locator("details:not(#python-practice):has(> pre[data-lang=python])")
    .first()
  await other.evaluate((details) => {
    details.open = true
  })
  await other.locator(".cm-edit").click()
  await suggest(other.locator(editable), "pri", ["print"], "print_runtime_gain")
  await starter.locator(".cm-reset").click()
  assert.equal(await editor.innerText(), original)
  await suggest(editor, "pri", ["print"], "print_runtime_gain")

  // Rerunning an isolated exercise replaces its bindings, even if the new
  // definition has the same name and a completely different set of methods.
  for (const [value, present, missing] of [
    ["[]", "count", "center"],
    ["'axis'", "center", "append"],
  ]) {
    await editor.press("ControlOrMeta+a")
    await page.keyboard.insertText("axis = " + value)
    await starter.locator(".py-run").click()
    await starter.locator(".py-clear").waitFor()
    await suggest(editor, "axis.", [present], missing)
  }
}

async function checkNotebook() {
  await visit("notebooks1/index.html")
  const section = page.locator('section.nb[data-nb="2026-09-08"]')
  async function prepare() {
    await section.locator('.nbrun [data-act="prepare"]').click()
    await section
      .and(page.locator('[data-state="ready"], [data-state="failed"]'))
      .waitFor({
        state: "attached",
        timeout: 320000,
      })
    assert.equal(
      await section.getAttribute("data-state"),
      "ready",
      await section.locator(".nbrun .st").innerText()
    )
  }
  await prepare()
  const cells = section.locator(".cell.code")
  const first = cells.nth(0)
  const next = cells.nth(1)
  await first.locator('[data-act="edit"]').click()
  await first.locator(editable).press("ControlOrMeta+a")
  await page.keyboard.insertText(
    "import math as cellmath\ndef print_cell_angle():\n    print(cellmath.pi)"
  )
  await first.locator('.ctools [data-act="run"]').click()
  await first.and(page.locator('[data-run="ok"], [data-run="error"]')).waitFor()
  assert.equal(
    await first.getAttribute("data-run"),
    "ok",
    await first.locator(".live-body").textContent()
  )

  await next.locator('[data-act="edit"]').click()
  const editor = next.locator(editable)
  await suggest(editor, "cellmath.isc", ["isclose"])
  await suggest(editor, "pri", ["print", "print_cell_angle"])
  await prepare()
  await suggest(editor, "pri", ["print"], "print_cell_angle")
}

try {
  await checkChapter()
  await checkNotebook()
  assert.deepEqual(errors, [])
  console.log(
    "Python runtime names, safe member lookup, editor isolation and notebook restart OK"
  )
} catch (error) {
  console.error(page.url(), errors)
  throw error
} finally {
  await browser.close()
}
