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
  const input = "x".repeat(5001)
  const invalid = await context.request.patch("/api/study/ch1", {
    data: { note: input },
  })
  assert.equal(invalid.status(), 422)
  assert.match(invalid.headers()["content-type"], /^application\/problem\+json/)
  assert.equal((await invalid.json()).status, 422)
  assert.ok(!(await invalid.text()).includes(input))
  console.log("Problem details through Next.js preserve privacy")
  await page.goto("/")
  await page.locator(".dial").waitFor()
  await fits()
  const theme = page.getByRole("combobox", { name: "테마" })
  assert.equal(await theme.inputValue(), "system")
  await page.emulateMedia({ colorScheme: "dark" })
  await page.locator(".portal.dark").waitFor()
  await theme.selectOption("light")
  await page.locator(".portal:not(.dark)").waitFor()
  await page.emulateMedia({ colorScheme: "light" })
  await theme.selectOption("dark")
  await page.locator(".portal.dark").waitFor()
  await page.setViewportSize({ width: 320, height: 780 })
  await page.locator(".dial input").press("End")
  await theme.selectOption("black")
  assert.equal(
    await page
      .locator(".portal")
      .evaluate((el) => getComputedStyle(el).backgroundColor),
    "rgb(0, 0, 0)"
  )
  assert.equal(
    await page
      .locator(".angle-ticks")
      .evaluate((el) => getComputedStyle(el).color),
    "rgb(204, 204, 204)"
  )
  await fits()
  await theme.selectOption("catppuccin")
  assert.equal(
    await page
      .locator(".angle-ticks")
      .evaluate((el) => getComputedStyle(el).color),
    "rgb(186, 194, 222)"
  )
  assert.equal(await page.locator(".dial output").innerText(), "60°")
  const brightness = page.getByRole("slider", { name: "화면 밝기" })
  const waitForFilter = (selector, value) =>
    page.waitForFunction(
      ([selector, value]) =>
        getComputedStyle(document.querySelector(selector)).filter === value,
      [selector, value]
    )
  await page.getByRole("button", { name: "밝기 조절" }).click()
  assert.equal(await brightness.inputValue(), "100")
  const panel = await page.locator("#brightness-panel").boundingBox()
  assert.ok(panel.x >= 0 && panel.x + panel.width <= 320)
  await brightness.press("End")
  await waitForFilter("html", "brightness(1.25)")
  await page.getByRole("button", { name: "밝기 100%로 복원" }).click()
  await waitForFilter("html", "none")
  assert.equal(
    await page.evaluate(() => localStorage.getItem("robot-site-brightness")),
    null
  )
  await brightness.press("Home")
  await brightness.press("ArrowRight")
  await waitForFilter("html", "brightness(0.55)")
  await page.keyboard.press("Escape")
  await brightness.waitFor({ state: "hidden" })
  await page.setViewportSize({ width: 1360, height: 860 })
  await page.locator('.portal[data-palette="catppuccin"]').waitFor()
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
  await page.locator('.reader[data-palette="catppuccin"]').waitFor()
  await content.locator('html[data-palette="catppuccin"]').waitFor()
  await waitForFilter(".reader-head", "brightness(0.55)")
  for (const selector of ["html", ".reader", ".reading", "iframe"])
    await waitForFilter(selector, "none")
  await content.locator("#site-nav .snav-light-toggle").click()
  const frameBrightness = content.locator("#site-nav input[name=brightness]")
  assert.equal(await frameBrightness.inputValue(), "55")
  await frameBrightness.press("ArrowRight")
  await waitForFilter(".reader-head", "brightness(0.6)")
  await content.locator("#site-nav .snav-light-reset").click()
  await waitForFilter(".reader-head", "none")
  await page.keyboard.press("Escape")
  console.log("Brightness range, reset and reader synchronization OK")
  await content.locator('#site-nav select[name="theme"]').selectOption("system")
  await page.locator(".reader:not(.dark)").waitFor()
  assert.equal(
    await page.evaluate(() => localStorage.getItem("robot-site-theme")),
    null
  )
  console.log("Portal themes, OS preference and shared reader palette OK")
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
  await page.goto("/?view=recent")
  const table = page.getByRole("table", { name: "학습 기록" })
  const search = page.getByLabel("학습 기록 검색")
  const filter = page.getByLabel("학습 상태")
  await table.locator("tbody a[href^='/read/ch1']").waitFor()
  await table.locator("tbody a[href^='/read/ch2']").waitFor()
  await page.locator(".chapter-chart a[aria-label^='1장 ']").waitFor()
  await table.locator('th[data-field="progress"] button').click()
  assert.notEqual(
    await table.locator('th[data-field="progress"]').getAttribute("aria-sort"),
    "none"
  )
  await search.fill("FEEDBACK: 0.2")
  assert.equal(await table.locator("tbody tr").count(), 1)
  await filter.selectOption("reading")
  await page.getByRole("button", { name: "필터 초기화" }).click()
  await filter.selectOption("completed")
  assert.equal(await table.locator("tbody tr").count(), 1)
  await table.locator("summary").click()
  await table.getByText("feedback: 0.2").waitFor()
  await page.setViewportSize({ width: 360, height: 780 })
  await fits()
  await page.setViewportSize({ width: 1360, height: 860 })
  console.log(
    "Study history sorting, status filters, notes and mobile layout OK"
  )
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
  await content.locator("#p4 .dk-code > summary").click()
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
