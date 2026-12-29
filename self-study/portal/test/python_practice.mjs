import assert from "node:assert/strict"
import { chromium } from "playwright"

const baseURL = process.env.BASE_URL ?? "http://127.0.0.1:3000"
const browser = await chromium.launch({
  executablePath: process.env.BROWSER_EXE,
  args: ["--enable-unsafe-swiftshader"],
})
const page = await browser.newPage({
  baseURL,
  viewport: { width: 1200, height: 850 },
})
const errors = []
page.on("pageerror", (error) => errors.push(error.message))
page.on("response", (response) => {
  if (response.url().startsWith(baseURL) && response.status() >= 400)
    errors.push([response.url(), response.status()])
})
// Block third-party resources even for requests made by the Python worker.
await page
  .context()
  .route("**/*", (route) =>
    new URL(route.request().url()).origin === new URL(baseURL).origin
      ? route.continue()
      : route.abort()
  )

const reader = page.frameLocator("iframe")

async function run(example, status = /실행을 마쳤습니다/) {
  await example.locator(".py-run").click()
  // Clear is hidden while loading packages and running. A fast program can
  // finish before the test has a chance to observe the busy state.
  await example.locator(".py-clear").waitFor({ timeout: 210000 })
  const text = await example.locator(".py-output").innerText()
  assert.match(
    await example.locator(".py-result [role=status]").innerText(),
    status,
    page.url() + "\n" + text
  )
  return text.trim()
}

async function starter(root) {
  const box = root.locator("#python-practice[open]")
  assert.equal(
    await run(box),
    (await box.locator("pre.out").innerText()).trim()
  )
  return box
}

async function replace(example, text) {
  const editor = example.locator(".cm-content")
  await editor.press("ControlOrMeta+a")
  await page.keyboard.insertText(text)
  await example.getByRole("button", { name: "수정본 실행" }).waitFor()
}

try {
  await page.goto("/?view=labs")
  await page.getByRole("button", { name: "장별 Python 실습" }).click()
  const links = page.locator('.list a[href$="#python-practice"]')
  await links.first().waitFor()
  assert.deepEqual(
    await links.evaluateAll((anchors) =>
      anchors.map((link) => link.getAttribute("href"))
    ),
    Array.from({ length: 24 }, (_, i) => {
      const key = i === 2 ? "day2" : "ch" + (i + 1)
      return "/read/" + key + "#python-practice"
    })
  )
  await links.first().click()
  await page.waitForURL("**/read/ch1#python-practice")
  const box = await starter(reader)
  const original = await box.locator("pre[data-lang=python]").textContent()
  await box.locator(".cm-edit").click()
  await replace(box, 'print("distance", int(input()) * 2)')
  await box.locator(".py-input > summary").click()
  const input = box.getByLabel("표준 입력", { exact: true })
  await input.fill("17")
  await box.locator(".cm-edit").click()
  assert.equal(await box.locator("pre[data-lang=python]").innerText(), original)
  assert.equal(await run(box), "distance 34")
  await box.locator(".py-clear").click()
  assert.ok(await box.locator(".py-result").isHidden())
  await box.locator(".cm-edit").click()
  await replace(box, "print(missing_variable)")
  assert.match(await run(box, /아래 오류/), /NameError.*missing_variable/)

  await replace(box, "while True: pass")
  await box.locator(".py-run").click()
  await box.locator(".py-result").getByText("Python 실행 중입니다.").waitFor()
  await box.getByRole("button", { name: "실행 중지" }).click()
  assert.match(await box.locator(".py-result").innerText(), /중지했습니다/)
  await box.locator(".cm-reset").click()
  assert.ok(await box.locator(".py-result").isHidden())
  assert.equal(await input.inputValue(), "")
  assert.ok(await box.locator(".cm-reset").isDisabled())
  assert.equal(
    await run(box),
    (await box.locator("pre.out").innerText()).trim()
  )

  await replace(
    box,
    [
      "import matplotlib.pyplot as plt",
      "import numpy as np",
      "x = np.arange(4)",
      "plt.plot(x, x**2)",
      "print(x.sum())",
    ].join("\n")
  )
  assert.equal(await run(box), "6")
  const image = box.locator(".py-output img")
  assert.ok(
    await image.evaluate(async (el) => {
      await el.decode()
      return el.naturalWidth > 0 && el.naturalHeight > 0
    })
  )
  console.log("CodeMirror, stdin, errors, stop, reset, restart and plotting OK")

  const snippet = (name) =>
    page.locator(".snip").filter({
      has: page.locator(".fname").filter({ hasText: name }),
    })
  await page.goto("/course/ch16/index.html#python-practice")
  await starter(page)
  assert.match(
    await run(snippet("cart.py")),
    /No feasible plan\nN = 6[\s\S]*12 +u= 0 +p= 0\.000/
  )
  await page.goto("/course/ch19/index.html#python-practice")
  await starter(page)
  assert.match(await run(snippet("detections.py")), /Distinct boxes: 3$/)
  assert.equal(await run(snippet("check_plan.py")), "pass")
  assert.match(
    await run(snippet("verify_goal.py")),
    /Accuracy: 75%\nRecall: 0%/
  )

  for (const chapter of [21, 22, 23, 24]) {
    await page.goto(`/read/ch${chapter}#python-practice`)
    await starter(reader)
  }

  await page.goto("/course/day2/index.html#code-b02_joint_types.py")
  const joint = page.locator('[data-file="03-kinematics/b02_joint_types.py"]')
  assert.match(await run(joint), /Revolute joint[\s\S]+Prismatic joint/)

  await page.goto("/course/exercise1/index.html#p01-1-2")
  const solution = page.locator("#p01-1-2 .sol")
  if (!(await solution.evaluate((element) => element.open)))
    await solution.locator(":scope > summary").click()
  await solution.locator(".py-run").last().click()
  await solution.locator(".py-clear").last().waitFor({ timeout: 120000 })
  assert.match(
    await solution.locator(".py-output").last().innerText(),
    /False True\s+통과/
  )
  console.log(
    "Chapter imports and exercise grading with the preceding solution OK"
  )

  await page.goto("/course/decks/py4/index.html#p7")
  const list = page.locator("#p7 .dk-code").first()
  await list.locator(":scope > summary").click()
  assert.match(await run(list), /\[\] <class 'list'>/)
  assert.equal(await page.locator("#p7 .rd .cm-tools").count(), 0)

  await page.goto("/read/deck-basics1#p4")
  const slide = reader.locator("#p4 .dk-code")
  await slide.locator(":scope > summary").click()
  assert.match(
    await run(slide),
    /\[washer\] fill 3 min[\s\S]*0\.15 m -> turn in place/
  )

  await page.setViewportSize({ width: 390, height: 820 })
  await page.goto("/read/ch20")
  await reader.locator("#python-practice").waitFor()
  await page.getByRole("button", { name: "Python 실습", exact: true }).click()
  await page.waitForURL("**/read/ch20#python-practice")
  const mobile = await starter(reader)
  assert.ok(await mobile.evaluate((el) => el.scrollWidth <= el.clientWidth))
  assert.deepEqual(errors, [])
  console.log("All 24 links, chapters 1, 16, 19 through 24 and slide code OK")
} catch (error) {
  console.error(page.url(), errors)
  throw error
} finally {
  await browser.close()
}
