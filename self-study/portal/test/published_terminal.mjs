// Exercise the published editor, real Python worker and rendered terminal together.
import assert from "node:assert/strict"
import { readFileSync } from "node:fs"
import { chromium } from "playwright"
import { palettes } from "../../decks/interactive/code_theme.js"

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

const picker = page.locator("#site-nav select[name=theme]")
const modes = [
  ["system", "light", palettes.light],
  ["system", "dark", palettes.dark],
  ["dark", "light", palettes.dark],
  ["black", "light", palettes.black],
  ["catppuccin", "light", palettes.catppuccin],
  ["light", "dark", palettes.light],
]
function rgb(hex) {
  return (
    "rgb(" +
    hex
      .slice(1)
      .match(/../g)
      .map((value) => parseInt(value, 16))
      .join(", ") +
    ")"
  )
}

async function checkThemes(editor, raw) {
  const numbers = terminal.locator(".line-numbers span")
  assert.deepEqual(await numbers.allTextContents(), ["1", "2"])
  await editor.press("ControlOrMeta+a")
  await starter.locator(".cm-selectionBackground").first().waitFor()
  for (const [theme, scheme, p] of modes) {
    await page.emulateMedia({ colorScheme: scheme })
    await picker.selectOption(theme)
    await editor.focus()
    // The media query reports a new system scheme with the next frame.
    await page.waitForFunction((expected) => {
      const cm = document.querySelector("#python-practice[open] .cm-editor")
      return cm && getComputedStyle(cm).backgroundColor === expected
    }, rgb(p.background))
    const actual = await starter.evaluate((el) => {
      const cm = el.querySelector(".cm-editor")
      const style = (selector) => getComputedStyle(cm.querySelector(selector))
      return [
        getComputedStyle(cm).backgroundColor,
        getComputedStyle(cm).color,
        style(".cm-gutters").backgroundColor,
        style(".cm-lineNumbers").color,
        style(".cm-lineNumbers .cm-activeLineGutter").color,
        style(".cm-cursor").borderLeftColor,
        style(".cm-selectionBackground").backgroundColor,
      ]
    })
    assert.deepEqual(
      actual,
      [
        p.background,
        p.foreground,
        p.gutter,
        p.muted,
        p.accent,
        p.cursor,
        p.selection,
      ].map(rgb),
      theme
    )
    assert.equal(
      await starter
        .locator(".cm-line span")
        .filter({ hasText: /^print$/ })
        .first()
        .evaluate((node) => getComputedStyle(node).color),
      rgb(p.ansi[4])
    )
    assert.equal(await output.locator("pre").textContent(), raw)
  }

  // Select a Korean word with the pointer. Change themes while xterm retains
  // focus, without dispatching a second write or selecting the word again.
  const line = rows.nth(1)
  await line.scrollIntoViewIfNeeded()
  const box = await line.boundingBox()
  await page.mouse.move(box.x + 1, box.y + box.height / 2)
  await page.mouse.down()
  await page.mouse.move(box.x + 35, box.y + box.height / 2, { steps: 5 })
  await page.mouse.up()
  const selection = terminal.locator(".xterm-selection > div").first()
  await selection.waitFor()
  for (const [theme, scheme, p] of modes) {
    await page.emulateMedia({ colorScheme: scheme })
    await picker.evaluate((el, value) => {
      el.value = value
      el.dispatchEvent(new Event("change", { bubbles: true }))
    }, theme)
    await page.waitForFunction((expected) => {
      const root = document.querySelector(
        ".py-output .study-terminal"
      ).shadowRoot
      const cell = root.querySelector(".xterm-cursor")
      return cell && getComputedStyle(cell).backgroundColor === expected
    }, rgb(p.cursor))
    const actual = await terminal.evaluate((host) => {
      const style = (selector) =>
        getComputedStyle(host.shadowRoot.querySelector(selector))
      return [
        getComputedStyle(host).backgroundColor,
        style(".line-numbers").backgroundColor,
        style(".line-numbers").color,
        style(".xterm-rows > div:first-child span").color,
        style(".xterm-selection > div").backgroundColor,
      ]
    })
    assert.deepEqual(
      actual,
      [p.background, p.gutter, p.muted, p.ansi[1], p.selection].map(rgb),
      theme
    )
  }
  await editor.focus()
  assert.equal(
    await selection.evaluate((el) => getComputedStyle(el).backgroundColor),
    rgb(palettes.light.selectionInactive)
  )
  await picker.selectOption("system")
  await page.emulateMedia({ colorScheme: "light" })
  console.log(
    "Editor syntax, ANSI colors, cursors, selections and line numbers follow all five themes"
  )
}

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
  await picker.selectOption("catppuccin")
  const keyword = starter
    .locator(".cm-line span")
    .filter({ hasText: /^for$/ })
    .first()
  assert.deepEqual(
    await keyword.evaluate((el) => [
      getComputedStyle(el).color,
      getComputedStyle(el, "::selection").backgroundColor,
    ]),
    [palettes.catppuccin.ansi[5], palettes.catppuccin.selection].map(rgb)
  )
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
  assert.equal(
    await page
      .locator(".cm-tooltip-autocomplete li[aria-selected=true]")
      .first()
      .evaluate((el) => getComputedStyle(el).backgroundColor),
    rgb(palettes.catppuccin.selection)
  )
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
  await checkThemes(editor, raw)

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

  // Numbers belong to logical lines. Wrapping and reflow must not renumber them.
  await editor.press("ControlOrMeta+a")
  await page.keyboard.insertText('print("A" * 65)\nprint("end")')
  await starter.locator(".py-run").click()
  const last = rows.filter({ hasText: "end" })
  await last.waitFor()
  const numbers = terminal.locator(".line-numbers span")
  const narrowLabels = await numbers.allTextContents()
  assert.ok(narrowLabels.length > 2)
  assert.deepEqual(narrowLabels.filter(Boolean), ["1", "2"])
  assert.equal(narrowLabels.at(-1), "2")
  await page.setViewportSize({ width: 1280, height: 900 })
  await rows.nth(2).waitFor({ state: "detached" })
  await last.waitFor()
  assert.deepEqual(await numbers.allTextContents(), ["1", "2"])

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

  await picker.selectOption("black")
  assert.equal(
    await full.evaluate((el) => getComputedStyle(el).backgroundColor),
    rgb(palettes.black.background)
  )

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
