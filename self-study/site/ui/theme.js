// Runs inline before the page styles. Keep the light/dark stamp understood
// by the course figures and CodeMirror, and layer the custom palettes on it.
;(() => {
  const key = document.currentScript.dataset.themeKey
  const brightnessKey = "robot-site-brightness"
  const root = document.documentElement
  const selector = "#site-nav select[name=theme]"
  const choices = new Set(["light", "dark", "black", "catppuccin"])
  const stamp = () => root.getAttribute("data-theme")
  const picker = () => document.querySelector(selector)
  function save(name, value) {
    try {
      if (value === null) localStorage.removeItem(name)
      else localStorage.setItem(name, value)
    } catch {
      // Private browsing can limit this choice to the current page.
    }
  }

  function saveTheme(choice) {
    save(key, choice === "system" ? null : choice)
  }

  let brightness = 100
  let slider
  function applyBrightness(value) {
    const n = Number(value)
    brightness = n >= 50 && n <= 125 && n % 5 === 0 ? n : 100
    if (brightness === 100) root.style.removeProperty("--site-filter")
    else
      root.style.setProperty("--site-filter", "brightness(" + brightness + "%)")
    if (!slider) return
    slider.value = String(brightness)
    slider.setAttribute("aria-valuetext", brightness + "%")
    slider.parentElement.querySelector(".snav-light-value").textContent =
      brightness + "%"
  }

  function connectBrightness(nav) {
    const button = nav.querySelector(".snav-light-toggle")
    const panel = nav.querySelector(".snav-light-panel")
    slider = panel.querySelector("input")
    applyBrightness(brightness)
    function choose(value) {
      applyBrightness(value)
      save(brightnessKey, brightness === 100 ? null : String(brightness))
    }
    slider.addEventListener("input", () => choose(slider.value))
    panel.querySelector("button").addEventListener("click", () => choose(100))
    function toggle(open) {
      panel.hidden = !open
      button.setAttribute("aria-expanded", String(open))
      if (open) slider.focus({ preventScroll: true })
    }
    button.addEventListener("click", () => toggle(panel.hidden))
    function dismiss(event) {
      if (
        !panel.hidden &&
        !panel.contains(event.target) &&
        !button.contains(event.target)
      )
        toggle(false)
    }
    document.addEventListener("click", dismiss)
    document.addEventListener("focusin", dismiss)
    document.addEventListener("keydown", (event) => {
      if (!panel.hidden && event.key === "Escape") {
        toggle(false)
        button.focus({ preventScroll: true })
      }
    })
  }

  // An embedding viewer can change the index's theme after it has loaded.
  const viewer = new MutationObserver(() => {
    delete root.dataset.palette
    const choice =
      stamp() === "light" || stamp() === "dark" ? stamp() : "system"
    if (picker()) picker().value = choice
    saveTheme(choice)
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
  function restore(changedKey) {
    try {
      if (!changedKey || changedKey === key) apply(localStorage.getItem(key))
      if (!changedKey || changedKey === brightnessKey)
        applyBrightness(localStorage.getItem(brightnessKey))
    } catch {
      // Retain any current selection when storage cannot be read.
    }
  }

  const initial = stamp()
  restore(initial ? brightnessKey : null)
  document.addEventListener("DOMContentLoaded", () => {
    const control = picker()
    if (!control) return
    connectBrightness(control.closest("#site-nav"))
    control.value = root.dataset.palette || stamp() || "system"
    control.addEventListener("change", () => {
      apply(control.value)
      saveTheme(control.value)
    })
    if (control.closest('[data-site-here="index"]')) {
      if (initial) saveTheme(control.value)
      viewer.observe(root, {
        attributes: true,
        attributeFilter: ["data-theme"],
      })
    }
  })
  window.addEventListener("storage", (event) => {
    restore(event.key)
  })
  window.addEventListener("pageshow", (event) => {
    if (event.persisted) restore()
  })
})()
