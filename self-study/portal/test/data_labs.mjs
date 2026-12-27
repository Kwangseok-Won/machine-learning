import assert from "node:assert/strict"
import { execFileSync } from "node:child_process"
import { chromium } from "playwright"
import { dataLabs, labLink } from "../lib/data_labs.ts"

const baseURL = process.env.BASE_URL ?? "http://127.0.0.1:3000"
const browser = await chromium.launch({
  executablePath: process.env.BROWSER_EXE,
})
const page = await browser.newPage({
  baseURL,
  viewport: { width: 1210, height: 850 },
})
const errors = []
page.on("pageerror", (error) => errors.push(error.message))
page.on("response", (response) => {
  if (response.url().startsWith(baseURL) && response.status() >= 400)
    errors.push(response.url())
})
await page.route("**/*", (route) =>
  route.request().url().startsWith(baseURL) ? route.continue() : route.abort()
)
const button = (name) => page.getByRole("button", { name, exact: true })
const slider = page.getByRole("slider")
const link = (id) => page.locator('main a[href="' + labLink(id) + '"]')
const area = page.locator('section[aria-labelledby="lab-name"]')
const fit = async (id) =>
  assert.ok(
    await page.evaluate(() => document.body.scrollWidth <= innerWidth),
    id + " overflowed"
  )
const choose = async (name, buffer) =>
  page.locator("input[type=file]").setInputFiles({
    name,
    buffer,
    mimeType: name.endsWith(".txt") ? "text/plain" : "application/json",
  })

// Check the rendered tick labels, axis, tick marks and plot surface, including
// theme changes that keep the operating system in the same color scheme.
async function checkPlotPalette() {
  const theme = page.getByRole("combobox", { name: "테마" })
  const charts = area.locator('figure svg[role="img"]')
  const before = await slider.inputValue()
  for (const [choice, scheme, color] of [
    ["system", "dark", "21, 24, 41"],
    ["system", "light", "250, 251, 254"],
    ["dark", "light", "21, 24, 41"],
    ["black", "light", "0, 0, 0"],
    ["catppuccin", "light", "30, 30, 46"],
    ["light", "dark", "250, 251, 254"],
  ]) {
    await page.emulateMedia({ colorScheme: scheme })
    await theme.selectOption(choice)
    const background = "rgb(" + color + ")"
    await page.waitForFunction(
      (expected) =>
        getComputedStyle(document.querySelector('figure svg[role="img"]'))
          .backgroundColor === expected,
      background
    )
    const readable = await charts.evaluateAll((plots, expected) => {
      const luminance = (rgb) =>
        rgb
          .match(/\d+/g)
          .slice(0, 3)
          .reduce((sum, value, i) => {
            const c = Number(value) / 255
            return (
              sum +
              [0.2126, 0.7152, 0.0722][i] *
                (c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4)
            )
          }, 0)
      const contrast = (color) => {
        const a = luminance(color),
          b = luminance(expected)
        return (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05)
      }
      return (
        plots.length > 0 &&
        plots.every((plot) => {
          const labels = [...plot.querySelectorAll("text")]
          const axes = [...plot.querySelectorAll('path[stroke="var(--muted)"]')]
          return (
            getComputedStyle(plot).backgroundColor === expected &&
            labels.length > 0 &&
            labels.every(
              (label) => contrast(getComputedStyle(label).fill) >= 4.5
            ) &&
            axes.length > 2 &&
            axes.every((mark) => contrast(getComputedStyle(mark).stroke) >= 3)
          )
        })
      )
    }, background)
    assert.ok(readable, choice + " plot contrast")
    assert.equal(await slider.inputValue(), before)
  }
  await page.emulateMedia({ colorScheme: "light" })
  await theme.selectOption("system")
}

// Use the files actually served to the learner. No CVAT server is required.
async function loadZip(file, entry) {
  const [download] = await Promise.all([
    page.waitForEvent("download"),
    page.locator('[download][href="/vision/' + file + '"]').click(),
  ])
  assert.equal(download.suggestedFilename(), file)
  const buffer = execFileSync(
    process.env.PYTHON ?? (process.platform === "win32" ? "python" : "python3"),
    [
      "-c",
      "import sys, zipfile; sys.stdout.buffer.write(zipfile.ZipFile(sys.argv[1]).read(sys.argv[2]))",
      await download.path(),
      entry,
    ]
  )
  await choose(entry.split("/").pop(), buffer)
  await area.getByText(/파일을 적용했습니다/).waitFor()
}

try {
  await page.goto("/?view=labs")
  await page.locator('.filters a[href="/?view=data"]').click()
  await link("noise").waitFor()
  assert.equal(await page.locator("main h2").count(), 8)
  await button("검색").click()
  await page.getByRole("searchbox").fill("CVAT")
  await page.locator('.results a[href="' + labLink("iou") + '"]').click()
  const readouts = area.locator("button[aria-pressed] strong")
  await readouts.first().waitFor()
  assert.deepEqual(await readouts.allTextContents(), [
    "0.701",
    "0.608",
    "0.677",
    "0.556",
  ])
  await slider.press("End")
  assert.deepEqual(await readouts.allTextContents(), Array(4).fill("0.000"))
  await button("초기화").click()
  const image = area.getByRole("img").first()
  const bounds = await image.boundingBox()
  await page.mouse.move(bounds.x + 30, bounds.y + 50)
  await page.mouse.down()
  await page.mouse.move(bounds.x + 30 + bounds.width / 11, bounds.y + 50)
  await page.mouse.up()
  assert.equal(await slider.inputValue(), "30")
  await button("IoU 계산 방법").click()
  await page.getByRole("dialog", { name: "IoU 계산 방법" }).waitFor()
  await page.keyboard.press("Escape")
  const writes = []
  page.on("request", (r) => {
    if (r.method() !== "GET") writes.push(r.url())
  })
  await loadZip("boxes_coco.zip", "annotations/instances_default.json")
  assert.deepEqual(await readouts.allTextContents(), Array(4).fill("1.000"))
  await button("초기화").click()
  await loadZip("boxes_yolo.zip", "labels/train/head_view.txt")
  await area.getByText(/head_view.txt 파일을 적용했습니다/).waitFor()
  assert.deepEqual(await readouts.allTextContents(), Array(4).fill("1.000"))
  await choose("bad.json", Buffer.from("{}"))
  await area.getByText(/네 가지 색/).waitFor()
  await link("cloud").click()
  await area.getByText("9,752개").waitFor()
  await slider.press("Home")
  await area.getByText("119,038개").waitFor()
  assert.match(await area.innerText(), /100.00%/)
  await link("pose").click()
  await area.getByRole("combobox", { name: "키포인트" }).selectOption("9")
  await area.getByText(/376.2, 240.4/).waitFor()
  await loadZip("pose_coco.zip", "annotations/person_keypoints_default.json")
  await area.getByText("0.00 px", { exact: true }).waitFor()
  assert.deepEqual(writes, [])
  await link("icp").click()
  await area.locator("dd").getByText("33회").waitFor()
  await button("90°").click()
  assert.deepEqual(
    (await area.locator("dd").allInnerTexts()).filter((_, i) => i !== 1),
    ["7회", "92.89°"]
  )
  await button("초기 추정").click()
  await area.locator('svg[aria-label*="초기 추정"]').waitFor()
  assert.equal(
    await area.locator('svg[aria-label*="스캔"] circle').count(),
    180
  )
  await button("ICP 결과").click()
  await checkPlotPalette()

  await page.setViewportSize({ width: 320, height: 780 })
  for (const lab of dataLabs) {
    await page.goto(labLink(lab.id))
    if (lab.chapter === 10)
      await area.getByRole("combobox", { name: "키포인트" }).waitFor()
    else await slider.waitFor()
    await fit(lab.id)
    assert.equal(await area.locator("h2").innerText(), lab.title)
    assert.equal(
      await area.locator('a[href^="/read/"]').first().getAttribute("href"),
      "/read/ch" + lab.chapter + "#" + lab.anchor
    )
    if ([8, 12, 14, 18].includes(lab.chapter)) {
      const svg = area.locator('svg[role="img"]').first()
      await svg.click({ position: { x: 30, y: 45 } })
      assert.equal(await slider.inputValue(), "0")
      await slider.press("ArrowRight")
      if (lab.chapter === 8) await checkPlotPalette()
      assert.equal(await slider.inputValue(), "1")
      await button(
        { 8: "0", 12: "30", 14: "평균", 18: "성공 횟수" }[lab.chapter]
      ).click()
      await fit(lab.id)
    }
  }
  await area.locator('a[href^="/read/"]').first().click()
  await page.frameLocator("iframe").locator("#ch18-sessions-17").waitFor()
  await fit("reader")
  await page.locator('.reader-head a[aria-label="데이터 실습"]').click()
  await page.waitForURL("**/" + labLink("dagger").slice(1))
  await slider.waitFor()
  assert.deepEqual(errors, [])
  console.log(
    "All 8 data labs, local annotations, downloads, search, reader links and mobile layout OK"
  )
} finally {
  await browser.close()
}
