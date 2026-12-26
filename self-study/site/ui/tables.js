// Only the site's reference tables. The roadmap, notebooks and interactive
// grids have their own layouts, where the two axes can carry meaning.
const candidate =
  ":is(.table-wrap, .tablewrap, .tw, .tbl:not(.df), .rd .tb) > table:not(.grid, .rank, .stack, .rm *)"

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
      if (!header) cell.dataset.studyLabel = labels[cell.cellIndex]
    }
  }
  return columns.length
}

// A table may start inside closed details or a narrow column on a wide
// screen. Use its available width and allow about 8 rem per column.
const widths = new WeakMap()
function layout(table, width) {
  const compact = width > 0 && width < 720
  table.toggleAttribute("data-study-compact", compact)
  table.toggleAttribute(
    "data-study-rows",
    compact && width < 128 * Number(table.dataset.studyTable)
  )
}
const sizes = new ResizeObserver((entries) => {
  requestAnimationFrame(() => {
    for (const { target, contentRect } of entries) {
      if (widths.get(target) === contentRect.width) continue
      widths.set(target, contentRect.width)
      for (const table of target.querySelectorAll(
        ":scope > [data-study-table]"
      )) {
        layout(table, contentRect.width)
      }
    }
  })
})

function watch(table) {
  if (
    (!table.tHead && !table.closest(".rd")) ||
    table.querySelector("table, button, input, select, canvas")
  ) {
    table.removeAttribute("data-study-table")
    layout(table, 0)
    return
  }
  table.dataset.studyTable = String(annotate(table))
  const wrap = table.parentElement
  sizes.observe(wrap)
  if (widths.has(wrap)) layout(table, widths.get(wrap))
}

if (document.documentElement.dataset.ui !== "bar") {
  document.querySelectorAll(candidate).forEach(watch)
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
