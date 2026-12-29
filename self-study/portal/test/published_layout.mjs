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

// Inspect the real scroll ports after layout settles, including replacement
// tables produced by the controls. A clipped table must not pass this check.
async function checkTables(selector, exercise) {
  await page.locator(selector).first().waitFor()
  for (const width of [320, 390, 1280, 320]) {
    await page.setViewportSize({ width, height: 800 })
    const fit = () =>
      page.waitForFunction(
        ({ selector, width }) => {
          const tables = [...document.querySelectorAll(selector)]
          return (
            document.documentElement.scrollWidth <= width + 1 &&
            tables.length &&
            tables.every((table) => {
              const box = table.parentElement
              const rect = table.getBoundingClientRect()
              return (
                rect.width > 0 &&
                rect.left >= -1 &&
                rect.right <= width + 1 &&
                box.scrollWidth <= box.clientWidth + 1 &&
                table.scrollWidth <= table.clientWidth + 1 &&
                box.getAttribute("aria-label") !== "옆으로 넘기는 표"
              )
            })
          )
        },
        { selector, width },
        { timeout: 15000 }
      )
    await fit()
    await exercise()
    await fit()
    assert.equal(await page.getByText(/표를 옆으로 밀면/).count(), 0)
  }
}

async function changeValue(control, result) {
  const before = await result.textContent()
  const value = await control.inputValue()
  await control.press("ArrowUp")
  assert.notEqual(await control.inputValue(), value)
  await result.filter({ hasNotText: before }).waitFor()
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

const picker = page.locator("#site-nav select[name=theme]")
async function checkIndex() {
  const sections = [
    "site-pages",
    "slides",
    "days",
    "decks",
    "chapters",
    "lab",
    "more",
    "sources",
  ]
  const openSections = () =>
    page
      .locator("details.index-fold[open]")
      .evaluateAll((folds) => folds.map((fold) => fold.closest("[id]").id))
  for (const id of sections) {
    assert.ok(
      await page
        .locator("#" + id + " details.index-fold > summary")
        .isVisible(),
      id
    )
  }
  assert.deepEqual(await openSections(), [])
  for (let n = 1; n <= 24; n++) {
    const key = n === 3 ? "day2" : "ch" + n
    assert.ok(
      await page
        .locator('.study-sets a[href="' + key + '/index.html"]')
        .isVisible(),
      key
    )
  }
  await page.locator("#slides .index-fold > summary").press("Enter")
  assert.ok(await page.locator("#sq").isVisible())
  await page.locator("#q").fill("URDF")
  const matches = await openSections()
  assert.ok(matches.includes("days") && matches.includes("decks"))
  await page.locator("#q").press("Escape")
  assert.deepEqual(await openSections(), ["slides"])
  await page.locator('.bar a[href="#decks"]').click()
  await page.locator("#deck-basics1").waitFor()
  assert.deepEqual(await openSections(), ["slides", "decks"])

  const background = (color) =>
    page.waitForFunction(
      (value) => getComputedStyle(document.body).backgroundColor === value,
      color
    )
  assert.equal(await picker.inputValue(), "system")
  await page.emulateMedia({ colorScheme: "dark" })
  await background("rgb(14, 21, 26)")
  await picker.selectOption("light")
  await background("rgb(238, 242, 244)")
  await page.emulateMedia({ colorScheme: "light" })
  await picker.selectOption("dark")
  await background("rgb(14, 21, 26)")
  await picker.selectOption("black")
  await background("rgb(0, 0, 0)")
  await picker.selectOption("catppuccin")
  await background("rgb(30, 30, 46)")
}

async function checkReadingPreferences() {
  await page.setViewportSize({ width: 320, height: 800 })
  await visit("guide/index.html")
  const toggle = page.locator("#site-nav .snav-light-toggle")
  const slider = page.locator("#site-nav input[name=brightness]")
  const reset = page.locator("#site-nav .snav-light-reset")
  const filter = () =>
    page.evaluate(() => getComputedStyle(document.documentElement).filter)
  await toggle.click()
  const panel = await page.locator("#snav-light-panel").boundingBox()
  assert.ok(panel.x >= 0 && panel.x + panel.width <= 320)
  assert.equal(await slider.inputValue(), "100")
  await slider.press("End")
  assert.equal(await filter(), "brightness(1.25)")
  await slider.press("Home")
  await slider.press("ArrowRight")
  assert.equal(await filter(), "brightness(0.55)")
  assert.equal(await slider.getAttribute("aria-valuetext"), "55%")
  await page.keyboard.press("Escape")
  assert.ok(await slider.isHidden())
  assert.ok(await toggle.evaluate((el) => el === document.activeElement))
  await page.emulateMedia({ media: "print" })
  assert.equal(await filter(), "none")
  await page.emulateMedia({ media: "screen" })
  const labState = () =>
    page.evaluate(() => {
      const { viewer, t, playing, values } = window.__app
      return {
        t,
        playing,
        values,
        // OrbitControls converts to spherical coordinates on every frame.
        camera: viewer.camera.position.toArray().map((v) => v.toFixed(8)),
        hidden: [...document.querySelector("#plots canvas")._hidden],
      }
    })
  const checkBody = async (panelSelector, loaded = false) => {
    const axes = new Map()
    await page.locator(panelSelector).first().waitFor()
    for (const [theme, scheme, background, card] of [
      ["system", "dark", "14, 21, 26", "22, 32, 40"],
      ["system", "light", "238, 242, 244", "255, 255, 255"],
      ["dark", "light", "14, 21, 26", "22, 32, 40"],
      ["light", "dark", "238, 242, 244", "255, 255, 255"],
      ["black", "light", "0, 0, 0", "16, 16, 16"],
      ["catppuccin", "dark", "30, 30, 46", "49, 50, 68"],
    ]) {
      await page.emulateMedia({ colorScheme: scheme })
      await picker.selectOption(theme)
      // The upload target animates its background when the palette changes.
      const checkSurface = (selector, color) =>
        page.waitForFunction(
          ([target, expected]) =>
            getComputedStyle(document.querySelector(target)).backgroundColor ===
            expected,
          [selector, "rgb(" + color + ")"],
          { timeout: 5000 }
        )
      await checkSurface("body", background)
      await checkSurface(panelSelector, card)
      if (loaded) {
        for (const target of ["pre#code", "pre#out", "#plots canvas"])
          await checkSurface(target, background)
        const scene = await page.evaluate(() => {
          const { viewer } = window.__app
          const css = getComputedStyle(document.documentElement)
          const token = (name) =>
            css
              .getPropertyValue("--snav-" + name)
              .trim()
              .slice(1)
              .toLowerCase()
          const helpers = (type) =>
            viewer.scene.children.find((c) => c.type === type).geometry
              .attributes.color
          const label = viewer.extras.children.find((c) => c.isSprite).material
            .map.image
          const canvas = document.querySelector("#plots canvas")
          const pixels = canvas
            .getContext("2d")
            .getImageData(0, 0, canvas.width, canvas.height).data
          const hasColor = (name) => {
            const rgb = parseInt(token(name), 16)
            for (let i = 0; i < pixels.length; i += 4)
              if (
                pixels[i + 3] > 180 &&
                ((pixels[i] << 16) | (pixels[i + 1] << 8) | pixels[i + 2]) ===
                  rgb
              )
                return true
            return false
          }
          return {
            paper: viewer.scene.background.getHexString() === token("soft"),
            label: Array.from(
              label.getContext("2d").getImageData(15, 64, 1, 1).data
            )
              .slice(0, 3)
              .join(", "),
            title: hasColor("ink"),
            ticks: hasColor("muted"),
            axes: [...helpers("AxesHelper").array],
            grid: [...helpers("GridHelper").array.slice(0, 3)],
          }
        })
        assert.deepEqual(
          [scene.paper, scene.label, scene.title, scene.ticks],
          [true, background, true, true]
        )
        if (axes.has(background)) assert.deepEqual(scene, axes.get(background))
        else {
          for (const previous of axes.values()) {
            assert.notDeepEqual(previous.axes, scene.axes)
            assert.notDeepEqual(previous.grid, scene.grid)
          }
          axes.set(background, scene)
        }
      }
      assert.equal(await filter(), "brightness(0.55)")
    }
  }
  await page.locator("#tabs [data-a='ladder']").click()
  await checkBody("#panel-ladder .stage.panel")
  await visit("labcopy/index.html")
  assert.equal(await picker.inputValue(), "catppuccin")
  assert.equal(await slider.inputValue(), "55")
  await checkBody(".cg-drop")
  // The PR preview omits the 50 MB class archive. Pages serves the real lab.
  if (!process.env.COURSE_URL || process.env.CHECK_LAB_ZIP === "1") {
    await page.locator("#zip-open").click()
    await page
      .locator("html.cg-app pre#out")
      .filter({ hasText: "63.5" })
      .waitFor({ timeout: 180000 })
    await page.waitForFunction(
      () => document.querySelector("#plots canvas")?._legendBoxes?.length
    )
    await page.evaluate(() => {
      if (window.__app.playing) document.getElementById("btnPlay").click()
      const chart = document.querySelector("#plots canvas")
      const { x, y } = chart._legendBoxes[0]
      const box = chart.getBoundingClientRect()
      chart.dispatchEvent(
        new MouseEvent("click", {
          clientX: box.left + x + 4,
          clientY: box.top + y + 4,
        })
      )
    })
    const before = await labState()
    assert.equal(before.hidden.length, 1)
    await checkBody(".panel", true)
    assert.deepEqual(await labState(), before)
    console.log(
      "Class archive, paused plots, 3D scene, code and saved output follow the theme"
    )
  }
  await toggle.click()
  await reset.click()
  assert.equal(await filter(), "none")
  assert.equal(await slider.inputValue(), "100")
  assert.equal(
    await page.evaluate(() => localStorage.getItem("robot-site-brightness")),
    null
  )
  assert.equal(await picker.inputValue(), "catppuccin")
  console.log("Guide and lab body themes, brightness, printing and reset OK")
}

try {
  await visit("")
  await checkIndex()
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
  assert.equal(await picker.inputValue(), "catppuccin")
  await picker.selectOption("system")
  assert.equal(
    await page.evaluate(() => localStorage.getItem("robot-site-theme")),
    null
  )
  console.log("Index accordions, search, links and five themes OK")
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

  await visit("day2/index.html")
  const joint = page.locator(".dhtab input")
  await joint.first().waitFor()
  assert.equal(await joint.count(), 8)
  await checkTables(".dhtab", async () => {
    await changeValue(
      joint.first(),
      page.locator('[data-widget="dh"] .readout')
    )
  })

  await visit("ch8/index.html")
  await checkTables(".w8-tab", () =>
    changeValue(page.locator("#ch8-b-sigma"), page.locator(".w8-tab"))
  )
  assert.match(
    await page
      .locator('img[src="img/gyro_hist.png"]')
      .first()
      .evaluate((img) => img.style.filter),
    /#study-plot/
  )
  await visit("ch9/index.html")
  await checkTables(".w9-tab", async () => {
    for (const mode of ["stereo", "marker"]) {
      const widget = page.locator(`[data-widget="zsq"][data-mode="${mode}"]`)
      await changeValue(
        widget.locator("input[type=range]").first(),
        widget.locator(".w9-tab")
      )
    }
  })

  assert.equal(
    await page
      .locator('img[src="img/hsv_masks.png"]')
      .first()
      .evaluate((img) => img.style.filter),
    ""
  )
  await visit("notebooks2/index.html")
  assert.equal(
    await page.locator('.cell.code .figs img[style*="study-plot"]').count(),
    7
  )
  const cars = page
    .locator(".tbl.df table")
    .filter({ hasText: "Extended Edition, Very Large" })
    .first()
  await checkTables(".tbl.df table", async () => {
    const row = cars
      .locator("tbody tr")
      .filter({ hasText: "Extended Edition, Very Large" })
    await row.locator("th").waitFor()
    assert.deepEqual(await row.locator("th, td").allInnerTexts(), [
      "1",
      "1999",
      "Chevy",
      'Venture "Extended Edition, Very Large"',
      "NaN",
      "5000.00",
    ])
  })
  console.log(
    "DH inputs, live estimates and notebook index and values fit mobile and desktop widths"
  )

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
  await editor.press("ControlOrMeta+z")
  assert.equal(await editor.innerText(), original)
  await editor.press(
    process.platform === "win32" ? "Control+y" : "ControlOrMeta+Shift+z"
  )
  assert.match(await editor.innerText(), /draft/)
  await starter.locator(".cm-reset").click()
  assert.equal(await editor.innerText(), original)
  await checkScroll(starter.locator(".cm-pane"), false)

  await visit("dwa/index.html")
  const matrix = page
    .locator("details.code")
    .filter({ has: page.locator("table.grid") })
  await matrix.locator("summary").click()
  await matrix.locator("table.grid").waitFor()
  assert.equal(await matrix.locator("table.grid tbody td").count(), 105)
  await checkTables("table.rank, details.code table.grid", () =>
    changeValue(page.locator("#sco-wg"), page.locator("table.rank"))
  )
  console.log(
    "DWA scores and the open candidate matrix fit mobile and desktop widths"
  )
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
  await checkReadingPreferences()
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
