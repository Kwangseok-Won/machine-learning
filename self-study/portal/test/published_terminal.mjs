// Exercise the published editor, real Python worker and rendered terminal together.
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
const page = await browser.newPage({ viewport: { width: 360, height: 800 } })
page.setDefaultTimeout(60000)
const errors = []
page.on("pageerror", (error) =>
  errors.push({ url: page.url(), stack: error.stack })
)

async function visit(path) {
  const response = await page.goto(new URL(path, home).href, {
    waitUntil: "domcontentloaded",
    timeout: 180000,
  })
  assert.ok(response.ok(), page.url())
}

const starter = page.locator("#python-practice[open]")
const output = starter.locator(".py-output")
const terminal = output.locator("pre + .study-terminal[data-ready=true]")
const rows = terminal.locator(".xterm .xterm-rows > div")

async function run(raw, rendered) {
  await starter.locator(".py-run").click()
  await starter.locator(".py-clear").waitFor({ timeout: 220000 })
  assert.match(
    await starter.locator(".py-result [role=status]").innerText(),
    /실행을 마쳤습니다/,
    await output.textContent()
  )
  await terminal.locator(".xterm").waitFor()
  assert.equal(await output.locator("pre").textContent(), raw)
  await rows
    .filter({ hasText: rendered.at(-1) })
    .first()
    .waitFor()
  const lines = (await rows.allTextContents()).map((line) => line.trimEnd())
  assert.deepEqual(lines.filter(Boolean), rendered)
}

async function expectCleared() {
  assert.ok(await starter.locator(".py-result").isHidden())
  assert.equal(await output.locator("pre, .study-terminal").count(), 0)
}

try {
  await visit("ch1/index.html#python-practice")
  const original = await starter.locator("pre[data-lang=python]").textContent()
  const expected = await starter.locator("pre.out").textContent()
  await starter.locator(".cm-edit").click()
  const editor = starter.locator('.cm-content[contenteditable="true"]')
  const print = page
    .locator(".cm-tooltip-autocomplete .cm-completionLabel")
    .filter({ hasText: /^print$/ })
    .first()
  await editor.press("ControlOrMeta+a")
  await page.keyboard.type("pri")
  // The first suggestion must appear without any explicit trigger.
  await print.waitFor()
  await editor.press("Escape")
  await print.waitFor({ state: "hidden" })
  await starter.locator(".cm-complete").click()
  await print.waitFor()
  await editor.press("Escape")
  await print.waitFor({ state: "hidden" })
  await editor.press("Control+Space")
  await print.click()
  assert.match(await editor.innerText(), /^print/)

  const program = 'print("\\x1b[31mRED\\x1b[0m")\nprint("한글")'
  const raw = "\x1b[31mRED\x1b[0m\n한글\n"
  const rendered = ["RED", "한글"]
  await editor.press("ControlOrMeta+a")
  await page.keyboard.insertText(program)
  await run(raw, rendered)
  const color = (row) =>
    rows
      .nth(row)
      .locator("span")
      .first()
      .evaluate((span) => getComputedStyle(span).color)
  assert.notEqual(await color(0), await color(1))

  // Wait for the terminal's resize observer instead of relying on a timer.
  const screen = terminal.locator(".xterm-screen")
  const narrow = await screen.evaluate((e) => e.clientWidth)
  assert.ok(narrow > 0 && narrow <= 360)
  await page.setViewportSize({ width: 1280, height: 900 })
  await page.waitForFunction((width) => {
    const host = document.querySelector(".py-output .study-terminal")
    return host?.shadowRoot?.querySelector(".xterm-screen")?.clientWidth > width
  }, narrow)
  await page.setViewportSize({ width: 320, height: 760 })
  await page.waitForFunction(() => {
    const host = document.querySelector(".py-output .study-terminal")
    const width = host?.shadowRoot?.querySelector(".xterm-screen")?.clientWidth
    return (
      width > 0 && width <= host.clientWidth && host.clientWidth <= innerWidth
    )
  })
  await rows.filter({ hasText: "한글" }).waitFor()
  assert.equal(await output.locator("pre").textContent(), raw)

  await starter.locator(".py-clear").click()
  await expectCleared()
  assert.equal(await editor.innerText(), program)
  await run(raw, rendered)
  await starter.locator(".cm-reset").click()
  await expectCleared()
  assert.equal(await editor.innerText(), original)
  await run(expected + "\n", expected.split("\n"))

  // A bounded terminal must never silently discard the start of a long run.
  await editor.press("ControlOrMeta+a")
  await page.keyboard.insertText('print("first\\n" + "x\\n" * 10050 + "last")')
  await starter.locator(".py-run").click()
  const full = output.locator("pre:has(+ .study-terminal[data-overflow])")
  await full.waitFor()
  assert.equal(
    await full.textContent(),
    "first\n" + "x\n".repeat(10050) + "last\n"
  )
  assert.ok(await full.evaluate((pre) => pre.scrollHeight > pre.clientHeight))

  await visit("notebooks1/index.html")
  const archived = page
    .locator(".couts")
    .filter({ has: page.locator("pre.o") })
    .first()
  await archived.evaluate((container) => {
    for (let node = container; node; node = node.parentElement)
      if (node.tagName === "DETAILS") node.open = true
    container.scrollIntoView({ behavior: "instant", block: "center" })
  })
  await archived
    .locator("pre.o + .study-terminal[data-ready=true] .xterm-rows")
    .filter({ hasText: "hello world!" })
    .waitFor()
  assert.equal(await archived.locator("pre.o").textContent(), "hello world!")
  assert.deepEqual(errors, [])
  console.log(
    "Python completions, ANSI and Korean terminal output, resize, clear, reset and notebook output OK"
  )
} catch (error) {
  console.error(page.url(), errors)
  throw error
} finally {
  await browser.close()
}
