import assert from "node:assert/strict"
import { chromium } from "playwright"
import { catalog } from "../lib/catalog.ts"

const baseURL = process.env.BASE_URL ?? "http://127.0.0.1:3000"
const browser = await chromium.launch({
  executablePath: process.env.BROWSER_EXE,
  args: ["--enable-unsafe-swiftshader"],
})
const context = await browser.newContext({
  baseURL,
  viewport: { width: 1360, height: 860 },
})
const page = await context.newPage()
page.setDefaultTimeout(60000)
const errors = []
page.on("pageerror", (err) => errors.push(err.message))
page.on("response", (r) => {
  if (r.url().startsWith(baseURL) && r.status() >= 400)
    errors.push([r.url(), r.status()])
})
// Exercise local content without relying on third-party fonts or MathJax.
await page.route("**/*", (route) =>
  route.request().url().startsWith(baseURL) ? route.continue() : route.abort()
)
const content = page.frameLocator("iframe")
const history = async () =>
  (await (await context.request.get("/api/study")).json()).entries
async function fits() {
  assert.ok(await page.evaluate(() => document.body.scrollWidth <= innerWidth))
}
async function saved(key, field, value) {
  const end = Date.now() + 10000
  do {
    const record = (await history()).find((e) => e.key === key)
    if (record?.[field] === value) return
    await page.waitForTimeout(200)
  } while (Date.now() < end)
  assert.fail(JSON.stringify(await history()))
}

try {
  await page.goto("/")
  await page.locator(".dial").waitFor()
  await fits()
  await page.locator(".dial input").press("End")
  assert.equal(await page.locator("output").innerText(), "60°")
  await page.locator(".dial button").click()
  assert.equal(await page.locator("output").innerText(), "0°")
  await page.locator(".chapter .star").first().click()
  await saved("ch1", "bookmarked", true)
  console.log("Home, arm and bookmark OK")
  await page.keyboard.press("Control+k")
  await page.getByRole("searchbox").fill("피드백 제어")
  await page.locator('.results a[href="/read/ch1"]').first().waitFor()
  await page.keyboard.press("Escape")
  await page.locator("dialog").waitFor({ state: "hidden" })
  await page.locator(".hero .primary").click()
  await content.locator("#s1").waitFor()
  await content
    .locator("#s2 .snav-anchor, a.snav-anchor[href='#s2']")
    .first()
    .click()
  await page.waitForURL("**/read/ch1#s2")
  console.log("Section opened")
  await content.locator(".snav-top").waitFor()
  await saved("ch1", "anchor", "s2")
  await page.locator("button[aria-label='학습 노트']").click()
  await page.locator("textarea").fill("feedback: 0.2")
  await page.locator(".notes .primary").click()
  await saved("ch1", "note", "feedback: 0.2")
  await page.locator("button[aria-label='학습 완료']").click()
  await saved("ch1", "completed", true)
  await page.reload()
  await page
    .locator('button[aria-label="학습 완료"][aria-pressed=true]')
    .waitFor()
  await page.locator("button[aria-label='학습 노트']").click()
  assert.equal(await page.locator("textarea").inputValue(), "feedback: 0.2")
  await page.locator(".notes .icon").click()
  await content.locator('.snav-steps [data-step="next"]').click()
  await page.waitForURL("**/read/ch2")
  await content.locator(".snav-steps [data-step='prev']").click()
  await page.waitForURL("**/read/ch1")
  console.log("Deep link, persistent notes and in-frame controls OK")
  await page.goto("/?view=notes")
  await page.getByText("feedback: 0.2").waitFor()
  const other = await browser.newContext({ baseURL })
  assert.deepEqual(
    (await (await other.request.get("/api/study")).json()).entries,
    []
  )
  await other.close()
  await page.goto("/read/deck-basics1#p11")
  console.log("Deck opened")
  await content.locator("#p11 .fig-interactive canvas").first().waitFor()
  await content.locator("#p11 .fig-field input").first().press("ArrowRight")
  await saved("deck-basics1", "anchor", "p11")
  await content.locator("#p4 .dk-code summary").click()
  await content.locator("#p4 .cm-edit").click()
  await content.locator("#p4 .cm-content").press("Control+End")
  await page.keyboard.insertText("# test edit")
  assert.ok(
    (await content.locator("#p4 .cm-content").innerText()).includes("test edit")
  )
  await content.locator("#p4 .cm-reset").click()
  assert.ok(
    !(await content.locator("#p4 .cm-content").innerText()).includes(
      "test edit"
    )
  )
  console.log("R3F slide, CodeMirror edit and reset OK")
  await page.setViewportSize({ width: 390, height: 840 })
  await page.goto("/?view=chapters")
  await fits()
  await page.locator(".top .mobile").click()
  await page.locator("nav a[href='/?view=decks']").click()
  await page.locator(".filters button").nth(1).click()
  assert.equal(
    await page.locator(".list article").count(),
    catalog.lessons.filter((x) => x.scenes).length
  )
  await fits()
  await page.goto("/read/runner#code-b01_two_questions.py")
  await content.locator(".run-btn").first().waitFor({ state: "attached" })
  await fits()
  await page.goto("/?view=labs")
  await page.locator(".filters button").last().click()
  await page.locator(".list a").first().click()
  await content.locator("#p4 .dk-code[open] .cm-edit").first().waitFor()
  console.log("Exercise link to the original code example OK")
  assert.deepEqual(errors, [])
  console.log("Mobile layout, deck filters and runnable lesson OK")
} catch (error) {
  console.error(
    page.url(),
    page.frames().map((f) => f.url()),
    errors
  )
  throw error
} finally {
  await browser.close()
}
