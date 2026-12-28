// The controls of the built pages in a browser, in both themes at 1280 and 400 px: readable text, no text cut off, room
// for a finger, no page wider than its window, and no changes outside controls and compact reference tables.
// usage: node check/controls.js [page ...]   (est, ch4, index ...; none: every page and four slide viewers)
// It uses the server and the browser of ../../check_preview/lib.js, with its variables (OUT, BROWSER_EXE) and PORT.
import lib from "../../check_preview/lib.js"

const VIEWERS = ["basics1", "est", "learn3c", "path2"]
const VIEWS = [
  { name: "desktop", viewport: { width: 1280, height: 900 } },
  {
    name: "phone",
    viewport: { width: 400, height: 860 },
    hasTouch: true,
    isMobile: true,
  },
]
const all = lib
  .pagesOf()
  .map((p) => p.replace(/\/?index\.html$/, "") || "index")
const known = (name) => all.find((p) => p === name || p === `decks/${name}`)
const asked = process.argv.slice(2)
for (const name of asked) if (!known(name)) throw new Error(`no page ${name}`)
const pages = asked.length
  ? asked.map(known)
  : all.filter((p) => !p.startsWith("decks/") || VIEWERS.includes(p.slice(6)))

/** Runs in the page: what is wrong with its controls. */
function measure(finger) {
  const canvas = document.createElement("canvas").getContext("2d", {
    willReadFrequently: true,
  })
  const rgba = (color) => {
    canvas.clearRect(0, 0, 1, 1)
    canvas.fillStyle = color
    canvas.fillRect(0, 0, 1, 1)
    const [r, g, b, a] = canvas.getImageData(0, 0, 1, 1).data
    return [r, g, b, a / 255]
  }
  const over = (a, b) =>
    [0, 1, 2].map((i) => a[i] * a[3] + b[i] * (1 - a[3])).concat(1)
  const luminance = (c) => {
    const [r, g, b] = c.slice(0, 3).map((v) => {
      const s = v / 255
      return s <= 0.03928 ? s / 12.92 : ((s + 0.055) / 1.055) ** 2.4
    })
    return 0.2126 * r + 0.7152 * g + 0.0722 * b
  }
  const contrast = (a, b) => {
    const [x, y] = [luminance(a), luminance(b)].sort((m, n) => n - m)
    return (x + 0.05) / (y + 0.05)
  }
  const ground = (element) => {
    const layers = []
    for (let e = element; e; e = e.parentElement) {
      const color = rgba(getComputedStyle(e).backgroundColor)
      if (color[3]) layers.push(color)
      if (color[3] === 1) break
    }
    return layers.reduceRight((below, c) => over(c, below), [255, 255, 255, 1])
  }
  const found = {}
  const add = (kind, e, value) => {
    const where = `${e.tagName.toLowerCase()}.${[...e.classList].join(".")} in .${[...(e.parentElement?.classList ?? [])].join(".")}`
    const key = `${kind} ${where}`
    found[key] ??= {
      n: 0,
      value,
      text: (e.textContent || e.placeholder || "").trim().slice(0, 30),
    }
    found[key].n++
  }
  let controls = 0
  for (const e of document.querySelectorAll(
    "button, summary, select, textarea, input, .snav-panel a, .snav-steps a"
  )) {
    const style = getComputedStyle(e)
    const box = e.getBoundingClientRect()
    if (!box.width || !box.height || style.visibility === "hidden") continue
    if (e.disabled) continue
    controls++
    const drawn = /^(range|checkbox|radio|color)$/.test(e.type)
    const text = drawn ? "" : (e.textContent || e.placeholder || "").trim()
    if (text) {
      let opacity = 1
      for (let p = e; p; p = p.parentElement)
        opacity *= Number(getComputedStyle(p).opacity)
      const below = ground(e)
      const color = rgba(style.color)
      color[3] *= opacity
      const value = contrast(over(color, below), below)
      if (value < 4.5) add("low contrast", e, value.toFixed(2))
      if (e.localName !== "input" && e.scrollWidth > e.clientWidth + 1)
        add("text cut off", e, `${e.scrollWidth} in ${e.clientWidth} px`)
    }
    if (finger && !drawn && (box.height < 24 || box.width < 24))
      add("small", e, `${box.width.toFixed(0)}x${box.height.toFixed(0)} px`)
  }
  const wide = document.documentElement.scrollWidth - innerWidth
  if (wide > 0) add("window too narrow by", document.body, `${wide} px`)
  return { controls, found }
}

/** Runs in the page: the elements outside controls and compact tables that look different without ui.css. */
async function reach() {
  const link = document.querySelector('link[href$="ui.css"]')
  if (!link) return ["no link to ui.css"]
  const properties =
    "display color background-color border-top-width border-top-color padding-top padding-left margin-top font-size font-weight line-height box-shadow opacity cursor position"
  const outside = [...document.querySelectorAll("body *")].filter(
    (e) =>
      !e.closest(
        ".snav, button, summary, input, select, textarea, script, style, mjx-container, table[data-study-compact]"
      )
  )
  const looks = () =>
    outside.map((e) => {
      const style = getComputedStyle(e)
      return properties.split(" ").map((p) => style.getPropertyValue(p))
    })
  const pause = () => new Promise((done) => setTimeout(done, 200))
  const after = looks()
  link.disabled = true
  await pause()
  const before = looks()
  link.disabled = false
  await pause()
  const changed = {}
  outside.forEach((e, i) => {
    properties.split(" ").forEach((p, j) => {
      if (before[i][j] === after[i][j]) return
      const key = `${e.localName}.${[...e.classList].join(".")}: ${p} ${before[i][j]} > ${after[i][j]}`
      changed[key] = (changed[key] ?? 0) + 1
    })
  })
  return Object.entries(changed).map(([key, n]) => `${key} (${n})`)
}

const { server, url } = await lib.serve(Number(process.env.PORT || 11450))
const browser = await lib.launch()
let failures = 0
let controls = 0
const queue = [...pages]
const report = (page, view, line) => {
  failures++
  console.log(`FAILED: ${page} ${view}: ${line}`)
}
async function work() {
  while (queue.length) {
    const page = queue.shift()
    for (const { name, ...view } of VIEWS) {
      const context = await browser.newContext({
        ...view,
        reducedMotion: "reduce",
      })
      const tab = await context.newPage()
      try {
        await tab.goto(url + (page === "index" ? "" : `${page}/`), {
          waitUntil: "load",
          timeout: 60000,
        })
        await tab.waitForTimeout(500)
        await tab.evaluate(() =>
          document.querySelectorAll("details").forEach((d) => (d.open = true))
        )
        for (const colorScheme of ["light", "dark"]) {
          await tab.emulateMedia({ colorScheme })
          await tab.waitForTimeout(150)
          await tab.evaluate(() =>
            Promise.all(
              document
                .getAnimations()
                .filter((a) => a.effect.getComputedTiming().endTime < 5000)
                .map((a) => a.finished)
            )
          )
          const result = await tab.evaluate(measure, name === "phone")
          controls += result.controls
          for (const [key, { n, value, text }] of Object.entries(result.found))
            report(
              page,
              `${name} ${colorScheme}`,
              `${key} ×${n}: ${value} | ${text}`
            )
        }
        if (name === "desktop")
          for (const line of await tab.evaluate(reach))
            report(page, name, `outside the UI: ${line}`)
      } catch (error) {
        report(page, name, String(error).slice(0, 200))
      }
      await context.close()
    }
  }
}
await Promise.all(Array.from({ length: Number(process.env.JOBS || 4) }, work))
await browser.close()
server.close()
console.log(
  failures
    ? `${failures} FINDINGS`
    : `ALL CHECKS PASSED: ${controls} controls on ${pages.length} pages`
)
process.exit(failures ? 1 : 0)
