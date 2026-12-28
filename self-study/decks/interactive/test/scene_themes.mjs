// Run with an optional published URL or against site/out, using Chromium with WebGL 2.
import assert from "node:assert/strict"
import lib from "../../../site/check_preview/lib.js"

// Background, x, y, z and the amber guide on slide 45.
const colors = {
  light: [0xf1f6fa, 0xc93042, 0x008050, 0x2067d6, 0xbf5800],
  dark: [0x11181e, 0xff7880, 0x57d690, 0x70adff, 0xffad58],
  black: [0x000000, 0xff6b70, 0x50e690, 0x70bbff, 0xffb152],
  catppuccin: [0x1e1e2e, 0xf38ba8, 0xa6e3a1, 0x89b4fa, 0xfab387],
}

// Inspect the composited frame. Reading a WebGL buffer after presentation
// can return a blank image. The center of the x axis tracks camera rotation.
async function measure([png, palette]) {
  const blob = await (await fetch("data:image/png;base64," + png)).blob()
  const image = await createImageBitmap(blob)
  const { width, height } = image
  const ctx = new OffscreenCanvas(width, height).getContext("2d")
  ctx.drawImage(image, 0, 0)
  const pixels = ctx.getImageData(0, 0, width, height).data
  const counts = palette.map(() => 0)
  let y = 0
  for (let i = 0; i < pixels.length; i += 4) {
    const rgb = (pixels[i] << 16) | (pixels[i + 1] << 8) | pixels[i + 2]
    const index = palette.indexOf(rgb)
    if (index >= 0) counts[index]++
    if (index === 1) y += Math.floor(i / 4 / width)
  }
  if (counts[0] > (width * height) / 2 && counts.every((n) => n > 10))
    return Math.round(y / counts[1])
  return null
}

const local = process.argv[2] ? null : await lib.serve(0)
let browser
try {
  browser = await lib.launch()
  const page = await browser.newPage({
    viewport: { width: 1280, height: 840 },
    reducedMotion: "reduce",
    colorScheme: "light",
  })
  if (local) await page.route(/^https:\/\//, (route) => route.abort())
  const base =
    process.argv[2]?.replace(/\/?$/, "/") ??
    `http://127.0.0.1:${local.server.address().port}/`
  await page.goto(base + "decks/basics1/index.html#p45", {
    waitUntil: "domcontentloaded",
  })
  const stage = page.locator("#p45 .fig-stage")
  const canvas = stage.locator("canvas")
  const slider = page.locator("#p45 .fig-field input").first()
  const choose = (theme) =>
    page
      .locator("#site-nav select[name=theme]")
      .selectOption(theme, { force: true })

  async function frame(name) {
    await stage.evaluate((el) =>
      el.scrollIntoView({ block: "center", behavior: "instant" })
    )
    const deadline = Date.now() + 10000
    // OrbitControls may restore the camera one frame after a remount.
    let previous
    do {
      const png = await canvas.screenshot()
      const y = await page.evaluate(measure, [
        png.toString("base64"),
        colors[name],
      ])
      if (y !== null && y === previous) return y
      previous = y
    } while (Date.now() < deadline)
    assert.fail(`Missing background, axes or amber guide in ${name}`)
  }

  const home = await frame("light")
  const initial = await slider.inputValue()
  await slider.press("ArrowRight")
  const changed = await slider.inputValue()
  assert.notEqual(initial, changed)
  await stage.press("ArrowUp")
  await stage.press("ArrowRight")
  await stage.press("ArrowRight")
  await page.emulateMedia({ colorScheme: "dark" })
  const rotated = await frame("dark")
  assert.notEqual(home, rotated)
  await choose("black")
  assert.equal(await frame("black"), rotated)
  await choose("catppuccin")
  assert.equal(await frame("catppuccin"), rotated)
  await page.evaluate(() => window.scrollTo({ top: 0, behavior: "instant" }))
  await canvas.waitFor({ state: "detached" })
  await choose("dark")
  assert.equal(await frame("dark"), rotated)
  assert.equal(await slider.inputValue(), changed)
  await choose("light")
  await page.locator("#p45 .fig-actions button").click()
  assert.equal(await frame("light"), home)
  assert.equal(await slider.inputValue(), initial)
  console.log("OK: slide themes, axes, camera and slider")
} finally {
  await browser?.close()
  local?.server.close()
}
