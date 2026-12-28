import { Terminal } from "@xterm/xterm"
import { FitAddon } from "@xterm/addon-fit"
import { Unicode11Addon } from "@xterm/addon-unicode11"
import terminalCSS from "@xterm/xterm/css/xterm.css"
import { currentPalette, watchPalette } from "./code_theme.js"

// Runners own their pre elements. Keep the original text available to grading,
// assistive technology, printing and the no-JS fallback. The shadow tree also
// keeps terminal rows and styles out of the parent output's textContent.
const styles = document.createElement("style")
styles.textContent = `
.study-terminal { display:grid; grid-template-columns:auto minmax(0,1fr); min-width:0; max-width:100%; overflow:hidden; }
.study-terminal:not([data-ready]) { height:0; visibility:hidden }
@media screen {
  pre:has(+ .study-terminal[data-ready]) {
    position:absolute!important; width:1px!important; height:1px!important;
    overflow:hidden!important; clip-path:inset(50%)!important; margin:0!important;
    padding:0!important; border:none!important;
  }
  pre:has(+ .study-terminal[data-overflow]) {
    white-space:pre-wrap; overflow-wrap:anywhere; max-height:24rem; overflow:auto;
    background:var(--terminal-bg)!important; color:var(--terminal-fg)!important;
  }
  pre:has(+ .study-terminal[data-overflow])::selection {
    background:var(--terminal-selection); color:var(--terminal-fg);
  }
  pre[hidden] + .study-terminal { display:none }
}
@media print { .study-terminal { display:none } }
`
document.head.append(styles)

export const outputBlocks = [
  "pre.out",
  "pre[data-output-for]",
  "pre[data-lang=output]",
  "figure.code > .outlabel + pre",
  ".py-output > pre",
  ".couts pre.o",
  ".live-body pre.o",
].join(", ")

export function isOutput(pre) {
  if (pre.matches(outputBlocks)) return true
  if (pre.matches(".rd pre"))
    return pre.textContent.trimStart().startsWith("$ ")
  const label = pre.previousElementSibling
  if (pre.matches(".snip > pre[data-lang=text]"))
    return label?.matches(".snip-label") && label.textContent.trim() === "출력"
  // Older chapters use the same plain blocks for diagrams and console output.
  if (!pre.matches("pre.plain")) return false
  const chapter = document.getElementById("site-nav")?.dataset.siteHere
  return (
    /^ch(?:[6-9]|1[0-2])$/.test(chapter) ||
    (label?.matches("p") && label.textContent.slice(-80).includes("출력"))
  )
}

function outputText(pre) {
  // Notebook streams store SGR as a restricted set of spans (nb/pure.js).
  if (!pre.matches("pre.o") || !pre.childElementCount) return pre.textContent
  return Array.from(pre.childNodes, (node) => {
    const color = node.className?.match(/\ba-([0-7])\b/)
    const bold = node.classList?.contains("a-b")
    if (!color && !bold) return node.textContent
    return (
      "\x1b[" +
      [bold && "1", color && "3" + color[1]].filter(Boolean).join(";") +
      "m" +
      node.textContent +
      "\x1b[0m"
    )
  }).join("")
}

const active = new Map()
const maxRows = 18
const ansiKeys = [
  "black",
  "red",
  "green",
  "yellow",
  "blue",
  "magenta",
  "cyan",
  "white",
  "brightBlack",
  "brightRed",
  "brightGreen",
  "brightYellow",
  "brightBlue",
  "brightMagenta",
  "brightCyan",
  "brightWhite",
]

// Changing xterm's theme in place preserves the buffer, scroll position and selection.
watchPalette((palette) => {
  for (const view of active.values()) view.paint(palette)
})

// The gutter is a sibling of xterm, so line numbers never enter the output
// or clipboard. Index the reflowed buffer once per write and paint only the
// rows on screen. Wrapped continuations have no label.
function lineNumbers(term, gutter) {
  let labels = []
  let top = -1
  function draw() {
    const start = term.buffer.active.viewportY
    if (start === top) return
    top = start
    for (let row = 0; row < gutter.childElementCount; row++)
      gutter.children[row].textContent = labels[top + row] || ""
  }
  term.onRender(draw)
  return () => {
    const buffer = term.buffer.active
    let number = 0
    labels = Array.from({ length: buffer.length }, (_, row) =>
      buffer.getLine(row).isWrapped ? 0 : ++number
    )
    if (gutter.childElementCount !== term.rows)
      gutter.replaceChildren(
        ...Array.from({ length: term.rows }, () =>
          document.createElement("span")
        )
      )
    gutter.style.width = Math.max(2, String(number).length) + "ch"
    top = -1
    draw()
  }
}

export function mountOutput(pre) {
  const host = document.createElement("div")
  host.className = "study-terminal"
  host.setAttribute("aria-hidden", "true")
  const root = host.attachShadow({ mode: "open" })
  const style = document.createElement("style")
  style.textContent =
    terminalCSS +
    `
    :host { margin:6px 0; border:1px solid; border-radius:7px; direction:ltr; text-align:left }
    .line-numbers {
      display:grid; grid-auto-rows:1fr; align-items:center; padding:8px; width:2ch; contain:size;
      border-inline-end:1px solid;
      font:12px/1 ui-monospace,monospace; text-align:right; letter-spacing:normal; user-select:none;
    }
    .viewport { min-width:0; margin:8px 10px; letter-spacing:normal; word-spacing:normal }
    .xterm { cursor:text }
  `
  const viewport = document.createElement("div")
  viewport.className = "viewport"
  const gutter = document.createElement("div")
  gutter.className = "line-numbers"
  root.append(style, gutter, viewport)
  pre.after(host)

  const term = new Terminal({
    allowProposedApi: true,
    disableStdin: true,
    convertEol: true,
    cursorInactiveStyle: "none",
    minimumContrastRatio: 4.5,
    fontFamily: "ui-monospace, monospace",
    fontSize: 13,
    lineHeight: 1.4,
    scrollback: 10000,
    rows: 1,
  })
  const fit = new FitAddon()
  term.loadAddon(fit)
  term.loadAddon(new Unicode11Addon())
  term.unicode.activeVersion = "11"
  // No shell, link navigation or clipboard control from printed OSC sequences.
  for (const id of [8, 52]) term.parser.registerOscHandler(id, () => true)
  term.open(viewport)
  term.textarea.readOnly = true
  term.textarea.tabIndex = -1
  const updateNumbers = lineNumbers(term, gutter)

  function paint(palette) {
    const foreground = pre.matches(".err, .stderr")
      ? palette.error
      : palette.foreground
    host.style.backgroundColor = palette.background
    host.style.borderColor = palette.rule
    gutter.style.backgroundColor = palette.gutter
    gutter.style.color = palette.muted
    gutter.style.borderColor = palette.rule
    if (host.dataset.overflow) {
      pre.style.setProperty("--terminal-bg", palette.background)
      pre.style.setProperty("--terminal-fg", foreground)
      pre.style.setProperty("--terminal-selection", palette.selection)
    }
    term.options.theme = {
      background: palette.background,
      foreground,
      cursor: palette.cursor,
      cursorAccent: palette.background,
      selectionForeground: palette.foreground,
      selectionBackground: palette.selection,
      selectionInactiveBackground: palette.selectionInactive,
      ...Object.fromEntries(
        ansiKeys.map((name, index) => [name, palette.ansi[index]])
      ),
    }
  }
  paint(currentPalette())

  let columns = 0
  let writing = false
  let dirty = true
  function render() {
    if (writing || !host.isConnected || !viewport.clientWidth) return
    const cols = fit.proposeDimensions()?.cols
    if (!cols || (!dirty && cols === columns)) return
    dirty = false
    columns = cols
    const text = outputText(pre)
    delete host.dataset.overflow
    if (
      !text.trim() ||
      /^(?:\(출력 없음\)|출력 없음\. 다른 예제가 불러 쓰는 도우미 모듈입니다\.|\(no recorded output\))$/.test(
        text.trim()
      )
    ) {
      delete host.dataset.ready
      return
    }
    // Reflow from the original on width changes, including the last line.
    term.reset()
    term.resize(cols, maxRows)
    writing = true
    term.write(text.replace(/\r?\n$/, ""), () => {
      if (!host.isConnected) return
      const buffer = term.buffer.active
      term.resize(cols, Math.min(maxRows, buffer.baseY + buffer.cursorY + 1))
      term.scrollToTop()
      // If xterm has reached its scrollback limit, leave the complete,
      // scrollable source visible instead of hiding the first lines.
      if (buffer.baseY >= term.options.scrollback) {
        delete host.dataset.ready
        host.dataset.overflow = "true"
        paint(currentPalette())
      } else {
        updateNumbers()
        host.dataset.ready = "true"
      }
      writing = false
      render()
    })
  }

  const resize = new ResizeObserver(render)
  resize.observe(viewport)
  active.set(pre, {
    paint,
    update() {
      paint(currentPalette())
      dirty = true
      render()
    },
    dispose() {
      resize.disconnect()
      term.dispose()
      host.remove()
      active.delete(pre)
    },
  })
}

// Existing blocks can change in place (notebook streams and chapter runners).
export function refreshOutputs(records) {
  if (!active.size) return
  for (const { target } of records) active.get(target)?.update()
  for (const [pre, view] of active) if (!pre.isConnected) view.dispose()
}
