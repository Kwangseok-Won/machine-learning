// Runs inline before the page styles. Keep the light/dark stamp understood
// by the course figures and CodeMirror, and layer the custom palettes on it.
;(() => {
  const key = document.currentScript.dataset.themeKey
  const root = document.documentElement
  const selector = "#site-nav select[name=theme]"
  const choices = new Set(["light", "dark", "black", "catppuccin"])
  const stamp = () => root.getAttribute("data-theme")
  const picker = () => document.querySelector(selector)
  function save(choice) {
    try {
      if (choice === "system") localStorage.removeItem(key)
      else localStorage.setItem(key, choice)
    } catch {
      // Private browsing can limit this choice to the current page.
    }
  }

  // An embedding viewer can change the index's theme after it has loaded.
  const viewer = new MutationObserver(() => {
    delete root.dataset.palette
    const choice =
      stamp() === "light" || stamp() === "dark" ? stamp() : "system"
    if (picker()) picker().value = choice
    save(choice)
  })

  function apply(value) {
    const choice = choices.has(value) ? value : "system"
    const custom = choice === "black" || choice === "catppuccin"
    if (custom) root.dataset.palette = choice
    else delete root.dataset.palette
    if (choice === "system") root.removeAttribute("data-theme")
    else root.dataset.theme = custom ? "dark" : choice
    // Do not treat our own stamp as a change from the viewer.
    viewer.takeRecords()
    if (picker()) picker().value = choice
  }
  function restore() {
    try {
      apply(localStorage.getItem(key))
    } catch {
      // Retain any current selection when storage cannot be read.
    }
  }

  const initial = stamp()
  if (!initial) restore()
  document.addEventListener("DOMContentLoaded", () => {
    const control = picker()
    if (!control) return
    control.value = root.dataset.palette || stamp() || "system"
    control.addEventListener("change", () => {
      apply(control.value)
      save(control.value)
    })
    if (control.closest('[data-site-here="index"]')) {
      if (initial) save(control.value)
      viewer.observe(root, {
        attributes: true,
        attributeFilter: ["data-theme"],
      })
    }
  })
  window.addEventListener("storage", (event) => {
    if (event.key === key || event.key === null) restore()
  })
  window.addEventListener("pageshow", (event) => {
    if (event.persisted) restore()
  })
})()
