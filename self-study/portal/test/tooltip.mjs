import assert from "node:assert/strict"
import { chromium } from "playwright"

const baseURL = process.env.BASE_URL ?? "http://127.0.0.1:3000"
const browser = await chromium.launch({
  executablePath: process.env.BROWSER_EXE,
  args: ["--enable-unsafe-swiftshader"],
})
const errors = []

async function records(mobile = false) {
  const page = await browser.newPage({
    baseURL,
    viewport: { width: mobile ? 360 : 1100, height: 780 },
    hasTouch: mobile,
    isMobile: mobile,
  })
  page.on("pageerror", (error) => errors.push(error.message))
  await page.route("**/*", (route) =>
    route.request().url().startsWith(baseURL) ? route.continue() : route.abort()
  )
  const saved = await page.request.patch("/api/study/ch1", {
    data: { progress: 42, completed: true, anchor: "s2" },
  })
  assert.equal(saved.status(), 200)
  await page.goto("/?view=recent")
  const name = "읽은 위치와 완료 표시"
  const bar = page.locator('.chapter-bars a[aria-label^="1장 "]')
  await bar.waitFor()
  return {
    page,
    bar,
    hint: page.getByRole("tooltip"),
    info: page.getByRole("button", { name }),
    panel: page.getByRole("dialog", { name }),
  }
}

async function fits(element) {
  await element.waitFor()
  assert.ok(
    await element.evaluate((el) => {
      const { left, top, right, bottom } = el.getBoundingClientRect()
      return (
        left >= 0 && top >= 0 && right <= innerWidth && bottom <= innerHeight
      )
    })
  )
}

try {
  const { page, bar, hint, info, panel } = await records()
  assert.equal(await bar.getAttribute("title"), null)
  await bar.hover()
  await fits(hint)
  assert.match(await hint.innerText(), /42%.*완료/)
  await page.keyboard.press("Escape")
  await hint.waitFor({ state: "hidden" })

  await bar.focus()
  await page.keyboard.press("Tab")
  assert.match(await hint.innerText(), /^2장 /)
  await page.keyboard.press("Escape")
  await hint.waitFor({ state: "hidden" })

  await info.press("Enter")
  await fits(panel)
  assert.equal(await info.getAttribute("aria-expanded"), "true")
  await panel.and(page.locator(":focus")).waitFor()
  await page.keyboard.press("Escape")
  await panel.waitFor({ state: "hidden" })
  await info.and(page.locator(':focus[aria-expanded="false"]')).waitFor()

  const star = page.locator("table .star")
  await star.hover()
  // The chapter hint stays briefly while the pointer crosses its margin.
  await hint.filter({ hasText: "북마크 추가" }).waitFor()
  assert.equal(await hint.innerText(), "북마크 추가")
  await star.click()
  await page.locator('table .star[aria-pressed="true"]').waitFor()
  await hint.waitFor({ state: "hidden" })
  await page.close()

  const mobile = await records(true)
  await mobile.info.tap()
  await fits(mobile.panel)
  await mobile.panel.getByRole("button", { name: "도움말 닫기" }).tap()
  await mobile.panel.waitFor({ state: "hidden" })
  await mobile.bar.tap()
  await mobile.page.waitForURL("**/read/ch1#s2")
  await mobile.page.frameLocator("iframe").locator("#s2").waitFor()
  assert.equal(await mobile.hint.count(), 0)
  assert.deepEqual(errors, [])
  console.log("Tooltips, keyboard and touch help, bookmarks and resume link OK")
} finally {
  await browser.close()
}
