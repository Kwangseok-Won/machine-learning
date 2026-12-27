// Checks of the built stylesheet site/out/ui.css, without a browser: it is up to date, it touches nothing but the
// controls, its colors are the site kit's variables, and they are readable in both themes. usage: node test/ui.test.js
import { spawnSync } from "node:child_process"
import fs from "node:fs"
import path from "node:path"

const DIR = path.resolve(import.meta.dirname, "..")
const read = (file) =>
  fs.readFileSync(path.resolve(DIR, file), "utf8").replace(/\r\n/g, "\n")
let checks = 0
const failures = []
const ok = (condition, message) => {
  checks++
  if (!condition) failures.push(message)
}

/** The rules of a stylesheet: [{ at: ["@media …", …], selector, body }], at-rules without rules inside too. */
function rules(css, at = []) {
  const out = []
  let i = 0
  let start = 0
  const skipString = (quote) => {
    for (i++; css[i] !== quote; i++) if (css[i] === "\\") i++
  }
  const block = () => {
    for (let depth = 0; i < css.length; i++) {
      if (css[i] === '"' || css[i] === "'") skipString(css[i])
      else if (css[i] === "{") depth++
      else if (css[i] === "}" && --depth === 0) return
    }
  }
  for (; i < css.length; i++) {
    if (css.startsWith("/*", i)) {
      i = css.indexOf("*/", i) + 1
      start = i + 1
    } else if (css[i] === '"' || css[i] === "'") skipString(css[i])
    else if (css[i] === ";") {
      out.push({ at, selector: css.slice(start, i).trim(), body: "" })
      start = i + 1
    } else if (css[i] === "{") {
      const head = css.slice(start, i).trim()
      const from = i + 1
      block()
      const body = css.slice(from, i)
      if (/^@(media|supports|layer)/.test(head))
        out.push(...rules(body, [...at, head]))
      else out.push({ at, selector: head, body })
      start = i + 1
    }
  }
  return out
}

// ------------------------------------------------------------------ the file
const css = read("../out/ui.css")
const cli = path.join(
  DIR,
  "node_modules/@tailwindcss/cli",
  JSON.parse(read("node_modules/@tailwindcss/cli/package.json")).bin.tailwindcss
)
const built = spawnSync(
  process.execPath,
  [cli, "--input", "ui.css", "--minify"],
  { cwd: DIR, encoding: "utf8" }
)
ok(built.status === 0, `the build fails: ${built.stderr}`)
ok(
  built.stdout.trim() === css.trim(),
  "site/out/ui.css is older than its source: run pnpm build"
)
ok(css.length < 40_000, `ui.css has ${css.length} bytes`)
ok(
  css.startsWith("/*! tailwindcss v4.3.5 | MIT License"),
  "the license line of Tailwind CSS is gone"
)

// ------------------------------------------------------------------ its reach
const all = rules(css)
const own = all.filter(
  (r) =>
    !r.at.some((a) => /^@layer (theme|properties)$/.test(a)) &&
    !r.selector.startsWith("@")
)
ok(own.length > 40, `only ${own.length} rules`)
/** Where the bracket at `open` closes. */
const matching = (text, open) => {
  let depth = 0
  for (let i = open; i < text.length; i++) {
    if (text[i] === "(") depth++
    else if (text[i] === ")" && --depth === 0) return i
  }
  return text.length
}
const splitSelectors = (text) => {
  const parts = []
  let depth = 0
  let from = 0
  for (let i = 0; i <= text.length; i++) {
    if (text[i] === "(") depth++
    else if (text[i] === ")") depth--
    else if (i === text.length || (text[i] === "," && !depth)) {
      parts.push(text.slice(from, i).trim())
      from = i + 1
    }
  }
  return parts
}
// The minifier writes a long list as ":is(first, second) :hover": then every part inside counts.
const inReach = (selector) =>
  selector.startsWith(":is(")
    ? splitSelectors(selector.slice(4, matching(selector, 3))).every(inReach)
    : /^:root:root(:not\(\[data-ui=bar\]\))? [^,]/.test(selector)
for (const rule of own)
  for (const selector of splitSelectors(rule.selector))
    ok(inReach(selector), `a rule outside :root:root: ${selector.slice(0, 80)}`)
for (const rule of all.filter((r) => r.at.includes("@layer theme")))
  ok(
    /^:root,\s*:host$/.test(rule.selector) &&
      rule.body.split(";").every((d) => !d || d.trim().startsWith("--tw-")),
    `the theme layer sets more than its own variables: ${rule.selector}`
  )
ok(
  !/(^|[},])\s*(html|body|button|a|h1)\s*[{,]/.test(css),
  "a bare element is styled: is Preflight in?"
)
ok(
  !/url\((?!["']?data:)/.test(css) && !css.includes("@import"),
  "the stylesheet loads another file"
)

// ------------------------------------------------------------------ colors
const kit = read("../nav.py")
const theme = (text) =>
  Object.fromEntries(
    [...text.matchAll(/--snav-([a-z-]+):\s*(#[0-9A-Fa-f]{6})/g)].map((m) => [
      m[1],
      m[2],
    ])
  )
const styles = kit.slice(kit.indexOf('CSS = """'))
const light = theme(styles.slice(0, styles.indexOf("@media")))
const darkBlocks = styles
  .slice(styles.indexOf("@media"), styles.indexOf(".snav,.snav *"))
  .split("}")
  .map(theme)
  .filter((t) => t.bg)
ok(darkBlocks.length === 2, `${darkBlocks.length} dark blocks in nav.py`)
ok(
  JSON.stringify(darkBlocks[0]) === JSON.stringify(darkBlocks[1]),
  "the two dark blocks of nav.py differ"
)
const used = new Set(
  [...css.matchAll(/var\(--snav-([a-z-]+)/g)].map((m) => m[1])
)
for (const name of used)
  ok(light[name], `ui.css uses --snav-${name}, which nav.py does not define`)
const KIT_COLOR =
  /^(var\(--snav-[a-z-]+\)|currentcolor|transparent|#0000|color-mix\(in \w+,\s*var\(--snav-[a-z-]+\) [\d.]+%,\s*(transparent|#0000)\))$/i
for (const rule of own)
  for (const declaration of rule.body.split(";")) {
    const [property, value] = declaration.split(/:(.*)/s)
    if (/color$/.test(property.trim()))
      ok(
        KIT_COLOR.test(value.trim()),
        `a color of its own: ${rule.selector.slice(0, 60)} { ${declaration} }`
      )
  }

const channels = (hex) =>
  [1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16))
const luminance = (rgb) => {
  const [r, g, b] = rgb.map((v) => {
    const s = v / 255
    return s <= 0.03928 ? s / 12.92 : ((s + 0.055) / 1.055) ** 2.4
  })
  return 0.2126 * r + 0.7152 * g + 0.0722 * b
}
const contrast = (a, b) => {
  const [x, y] = [luminance(a), luminance(b)].sort((m, n) => n - m)
  return (x + 0.05) / (y + 0.05)
}
const over = (top, share, below) =>
  top.map((v, i) => v * share + below[i] * (1 - share))
const share = (utility) =>
  Number(new RegExp(`${utility}/(\\d+)`).exec(read("ui.css"))[1]) / 100
for (const [name, hex] of [
  ["light", light],
  ["dark", darkBlocks[0]],
  ...["black", "catppuccin"].map((name) => [
    name,
    theme(styles.split('[data-palette="' + name + '"]{')[1].split("}")[0]),
  ]),
]) {
  const c = Object.fromEntries(
    Object.entries(hex).map(([key, value]) => [key, channels(value)])
  )
  const pairs = [
    ["text on a button", c.ink, c.bg, 4.5],
    ["text on a button under the pointer", c.ink, c.soft, 4.5],
    ["quiet text", c.muted, c.bg, 4.5],
    ["quiet text on the soft ground", c.muted, c.soft, 4.5],
    ["text on a filled button", c.bg, c.accent, 4.5],
    [
      "text on a filled button under the pointer",
      c.bg,
      over(c.accent, share("tw:hover:not-disabled:bg-primary"), c.bg),
      4.5,
    ],
    ["the mark of the current page", c.accent, c["accent-soft"], 4.5],
  ]
  for (const ground of [c.bg, c.soft])
    pairs.push([
      "the ring of the keyboard focus",
      over(c.accent, share("tw:focus-visible:ring-ring"), ground),
      ground,
      3,
    ])
  for (const [what, a, b, least] of pairs) {
    const value = contrast(a, b)
    ok(value >= least, `${name}: ${what} has ${value.toFixed(2)}, not ${least}`)
  }
}

// ------------------------------------------------------------------ the keyboard
const focus = own.filter((r) => r.selector.includes(":focus-visible"))
ok(
  focus.some((r) => /box-shadow/.test(r.body)),
  "no ring for the keyboard focus"
)
ok(
  own.some(
    (r) =>
      r.at.some((a) => a.includes("forced-colors")) && /outline/.test(r.body)
  ),
  "no outline for the keyboard focus with forced colors"
)

for (const failure of failures) console.error("FAILED:", failure)
if (failures.length) process.exit(1)
console.log(`OK: ${checks} checks`)
