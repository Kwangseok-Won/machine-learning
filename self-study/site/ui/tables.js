// The roadmap and prose tables with their own stacked layout opt out.
// The DWA candidate matrix keeps both axes and rotates its headings.
const candidate =
  ":is(.table-wrap, .tablewrap, .tw, .tbl, .rd .tb) > table:not(.grid, .stack, .rm *), .readout > :is(table.w8-tab, table.w9-tab)"
const numeric = ".df > table, .dhtab, .rank, .w8-tab, .w9-tab"

function label(cell) {
  // The slide viewer keeps both a searchable formula and a typeset copy.
  const copy = cell.cloneNode(true)
  copy.querySelectorAll(".tx-m").forEach((node) => node.remove())
  return copy.textContent.trim().replace(/\\[()]/g, "")
}

function annotate(table) {
  const head = table.tHead
  // Preserve two-dimensional data, merged cells and clickable headings as
  // native tables. These can still wrap and shed their desktop minimum width.
  if (
    !head ||
    head.rows.length !== 1 ||
    table.tFoot ||
    table.querySelector("[rowspan], [colspan], thead a")
  )
    return 0
  const columns = head.rows[0].cells
  if (
    columns.length < 3 ||
    (!columns[0].textContent.trim() && table.querySelector("td.n"))
  )
    return 0
  for (const row of table.rows)
    if (row.cells.length !== columns.length) return 0

  // Explicit roles preserve table navigation when CSS changes display.
  // Generated labels leave the searchable, copyable contents untouched.
  const labels = Array.from(columns, label)
  if (!labels[0] && table.matches(".df > table")) labels[0] = "인덱스"
  table.role ||= "table"
  for (const row of table.rows) {
    const header = row.parentElement === head
    row.parentElement.role ||= "rowgroup"
    row.role ||= "row"
    for (const cell of row.cells) {
      cell.role ||= header
        ? "columnheader"
        : cell.localName === "th"
          ? "rowheader"
          : "cell"
      if (header) continue
      cell.dataset.studyLabel = labels[cell.cellIndex]
      if (table.matches(".dhtab") && cell.firstElementChild?.matches("input"))
        cell.firstElementChild.setAttribute(
          "aria-label",
          [labels[0], row.cells[0].textContent, labels[cell.cellIndex]].join(
            " "
          )
        )
    }
  }
  return columns.length
}

// Measure the available column, including when a closed lesson opens.
// Keep short numeric results side by side whenever the actual values fit.
// Batch the reads so a notebook with many outputs only needs one layout.
const widths = new WeakMap()
const pending = new Set()
function queue(table) {
  if (!pending.size) requestAnimationFrame(fit)
  pending.add(table)
}

function fit() {
  const results = []
  for (const table of pending) {
    if (!table.isConnected || !table.hasAttribute("data-study-table")) continue
    const width = widths.get(table.parentElement)
    if (table.matches(numeric)) {
      table.removeAttribute("data-study-compact")
      table.removeAttribute("data-study-rows")
      if (width > 0) results.push({ table, width })
    } else {
      const compact = width > 0 && width < 720
      table.toggleAttribute("data-study-compact", compact)
      table.toggleAttribute(
        "data-study-rows",
        compact && width < 128 * Number(table.dataset.studyTable)
      )
    }
  }
  pending.clear()
  const wide = results.filter(
    ({ table, width }) => table.offsetWidth > Math.round(width)
  )
  for (const { table } of wide) {
    table.toggleAttribute("data-study-compact", true)
    table.toggleAttribute(
      "data-study-rows",
      Number(table.dataset.studyTable) > 0
    )
  }
}

const sizes = new ResizeObserver((entries) => {
  for (const { target, contentRect } of entries) {
    if (widths.get(target) === contentRect.width) continue
    widths.set(target, contentRect.width)
    target.querySelectorAll(":scope > [data-study-table]").forEach(queue)
  }
})

function watch(table) {
  if (
    (!table.tHead && !table.closest(".rd")) ||
    table.querySelector("table, button, select, canvas") ||
    (!table.matches(".dhtab") && table.querySelector("input"))
  ) {
    table.removeAttribute("data-study-table")
    table.removeAttribute("data-study-compact")
    table.removeAttribute("data-study-rows")
    return
  }
  table.dataset.studyTable = String(annotate(table))
  const wrap = table.parentElement
  sizes.observe(wrap)
  if (widths.has(wrap)) queue(table)
}

if (document.documentElement.dataset.ui !== "bar") {
  document.querySelectorAll(candidate).forEach(watch)
  document.fonts.ready.then(() => {
    for (const table of document.querySelectorAll("[data-study-table]"))
      if (table.matches(numeric)) queue(table)
  })
  // Lessons can replace a result table or add its rows after a calculation.
  new MutationObserver((records) => {
    const changed = new Set()
    for (const { target, addedNodes } of records) {
      if (
        !(target instanceof Element) ||
        target.closest(".cm-pane, .cm-reading, .cm-tools, mjx-container")
      )
        continue
      if (target.matches("table, thead, tbody, tr, thead th")) {
        const table = target.closest("table")
        if (table?.matches(candidate)) changed.add(table)
      }
      for (const node of addedNodes) {
        if (
          !(node instanceof Element) ||
          node.matches(".cm-pane, .cm-reading, .cm-tools")
        )
          continue
        if (node.matches(candidate)) changed.add(node)
        node.querySelectorAll("table").forEach((table) => {
          if (table.matches(candidate)) changed.add(table)
        })
      }
    }
    for (const table of changed) if (table.isConnected) watch(table)
  }).observe(document.body, { childList: true, subtree: true })
}
