// The public site includes the classroom ZIP. Exercise real pointer hit testing
// because a navigation bar above the controls can leave them apparently visible.
import assert from "node:assert/strict"
import { readFileSync } from "node:fs"
import lib from "../site/check_preview/lib.js"

const home = process.argv[2] || JSON.parse(
  readFileSync(new URL("../site/public.json", import.meta.url))
).base_url
const browser = await lib.launch()
try {
  const page = await browser.newPage({ reducedMotion: "reduce" })
  const errors = []
  page.on("pageerror", (error) => errors.push(error.message))
  await page.goto(new URL("labcopy/index.html", home).href, {
    waitUntil: "domcontentloaded", timeout: 120000
  })
  await page.locator("#zip-open").click()
  await page.waitForFunction(() => window.__app?.result, null, { timeout: 180000 })
  await page.evaluate(() => { location.hash = "12-pid/b04_p_only.py" })
  const chart = page.locator('#gallery img[alt="p_only.png"]')
  const dialog = page.locator("#lightbox")
  const image = dialog.locator("#lbImg")
  await chart.waitFor()
  for (const [width, theme] of [[320, "black"], [390, "catppuccin"], [1280, "light"]]) {
    await page.setViewportSize({ width, height: 800 })
    await page.locator("#site-nav select[name=theme]").selectOption(theme)
    await chart.click()
    await dialog.waitFor()
    const scale = () => image.evaluate(el => new DOMMatrix(getComputedStyle(el).transform).a)
    await image.evaluate(el => el.decode())
    assert.match(await image.evaluate(el => el.style.filter), /#study-plot/)
    assert.equal(await dialog.evaluate(el => getComputedStyle(el).backgroundColor),
      await page.locator("body").evaluate(el => getComputedStyle(el).backgroundColor))
    await dialog.locator("#lbFit").click({ timeout: 6000 })
    const fit = await scale()
    await dialog.locator("#lbZoomIn").click({ timeout: 6000 })
    assert.ok((await scale()) > fit)
    await dialog.locator("#lbClose").click({ timeout: 6000 })
    await dialog.waitFor({ state: "hidden" })
    console.log("OK", width, theme, "fit, zoom and close")
  }
  assert.deepEqual(errors, [])
} finally {
  await browser.close()
}
