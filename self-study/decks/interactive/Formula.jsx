import React, { useLayoutEffect, useRef } from "react"

// A formula in a readout, typeset by the page's MathJax: the site loads MathJax 3.2.2
// (TeX between \( \), SVG output) from cdnjs on the chapter pages and on the deck
// viewers with corrected formulas (decks/decks_site.py, MATHJAX). A deck viewer
// without it gets the same script with the deck viewers' settings, minus their
// class filters and without typesetting the page itself, the first time a formula
// comes near the screen. Until then, and if the script cannot load, the readout
// shows the plain form.
const MATHJAX_SRC =
  "https://cdnjs.cloudflare.com/ajax/libs/mathjax/3.2.2/es5/tex-svg.min.js"
const MATHJAX_CONFIG = {
  tex: {
    inlineMath: [["\\(", "\\)"]],
    displayMath: [["\\[", "\\]"]],
    processEscapes: false,
    processEnvironments: false,
    processRefs: false,
  },
  svg: { fontCache: "global" },
  // Formulas in a readout are no Tab stops between the sliders.
  options: { menuOptions: { settings: { inTabOrder: false } } },
  startup: { typeset: false },
}

let loading
function mathJax() {
  loading ??= new Promise((resolve) => {
    const started = () => {
      const ready = window.MathJax?.startup?.promise
      if (ready)
        ready.then(
          () => resolve(window.MathJax),
          () => resolve(null)
        )
      else resolve(null)
    }
    if (window.MathJax?.startup?.promise) return started()
    let script = document.querySelector('script[src*="mathjax" i]')
    if (!script) {
      window.MathJax ??= MATHJAX_CONFIG
      script = document.createElement("script")
      script.src = MATHJAX_SRC
      script.async = true
      document.head.append(script)
    }
    script.addEventListener("load", started, { once: true })
    script.addEventListener("error", () => resolve(null), { once: true })
  })
  return loading
}

// MathJax typesets one formula at a time. The formula is set in a hidden draft
// inside the element and moved in when done, so the raw TeX never shows.
let queue = Promise.resolve()
function typeset(element, tex) {
  const done = queue.then(async () => {
    const jax = await mathJax()
    if (!jax?.typesetPromise || element.dataset.tex !== tex) return
    const draft = document.createElement("span")
    draft.style.cssText = "position:absolute;visibility:hidden"
    draft.textContent = "\\(" + tex + "\\)"
    jax.typesetClear?.([element])
    element.append(draft)
    await jax.typesetPromise([draft])
    if (element.dataset.tex === tex)
      element.replaceChildren(...draft.childNodes)
    else draft.remove()
  })
  queue = done.catch(() => {})
  return done
}

// React leaves the content of the span to this effect, because MathJax replaces it.
export function Formula({ tex, text }) {
  const span = useRef(null)
  useLayoutEffect(() => {
    const element = span.current
    element.dataset.tex = tex
    element.textContent = text
    const start = () => {
      observer.disconnect()
      typeset(element, tex).catch(() => {
        if (element.dataset.tex === tex) element.textContent = text
      })
    }
    const observer = new IntersectionObserver(
      (entries) => entries.some((entry) => entry.isIntersecting) && start(),
      { rootMargin: "200px 0px" }
    )
    observer.observe(element)
    return () => observer.disconnect()
  }, [tex, text])
  return <span className="fig-tex" ref={span} />
}
