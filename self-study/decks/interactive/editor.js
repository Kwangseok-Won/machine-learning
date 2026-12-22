/*! Open-source packages in this file (CodeMirror 6, Lezer and their helpers, all under the MIT License): copyright lines and license texts in licenses.txt at the root of the site. */
import { basicSetup, EditorView } from "codemirror"
import { Compartment } from "@codemirror/state"
import { StreamLanguage, indentUnit } from "@codemirror/language"
import { python } from "@codemirror/lang-python"
import { xml } from "@codemirror/lang-xml"
import { cpp } from "@codemirror/lang-cpp"
import { javascript } from "@codemirror/lang-javascript"
import { mathematica } from "@codemirror/legacy-modes/mode/mathematica"
import { powerShell } from "@codemirror/legacy-modes/mode/powershell"
import { shell } from "@codemirror/legacy-modes/mode/shell"
import { oneDark } from "@codemirror/theme-one-dark"

const styles = document.createElement("style")
styles.textContent = `
.cm-tools {
  display:flex; flex-wrap:wrap; gap:6px; align-items:center; margin-block:5px;
  color:var(--snav-muted, var(--ink-2)); font:500 13px/1.5 system-ui,sans-serif;
}
figure.code .cm-tools { margin:8px 12px }
.cm-tools button {
  appearance:none; cursor:pointer; font:inherit; color:var(--snav-accent, var(--accent));
  border:1px solid var(--snav-rule, var(--rule)); border-radius:7px; padding:6px 11px;
  background:var(--snav-bg, var(--sheet)); white-space:nowrap;
}
.cm-tools button:disabled { color:inherit; opacity:.6; cursor:default }
.cm-tools button:not(:disabled):hover, .cm-tools [aria-expanded=true] {
  background:var(--snav-accent-soft, var(--accent-soft));
}
.cm-tools button:focus-visible, .cm-pane .cm-editor.cm-focused {
  outline:2px solid var(--snav-accent, var(--accent)); outline-offset:-2px;
}
.cm-pane { min-width:0; max-width:100%; border:1px solid var(--snav-rule, var(--rule)); border-radius:7px; overflow:hidden }
.cm-pane[hidden], .cm-pane + [hidden] { display:none!important }
.cm-pane .cm-editor { font-size:13px; text-align:left; direction:ltr; word-break:normal }
.cm-pane .cm-scroller { max-height:min(65vh,36rem); font-family:var(--mono, monospace); line-height:1.6 }
.cm-pane .cm-content { min-height:5em }
.cm-pane .cm-hint {
  margin:0; padding:6px 10px; border-top:1px solid var(--snav-rule, var(--rule));
  color:var(--snav-muted, var(--ink-2)); background:var(--snav-bg, var(--sheet)); font:500 12.5px/1.5 system-ui,sans-serif;
}
`
document.head.append(styles)

const languages = {
  python: python(),
  xml: xml(),
  cpp: cpp(),
  javascript: javascript(),
  powershell: StreamLanguage.define(powerShell),
  bash: StreamLanguage.define(shell),
  mathematica: StreamLanguage.define(mathematica),
}
const aliases = {
  py: "python",
  urdf: "xml",
  xacro: "xml",
  mjcf: "xml",
  js: "javascript",
  c: "cpp",
  "c++": "cpp",
  sh: "bash",
  shell: "bash",
  ps1: "powershell",
}

function languageOf(source) {
  const file = source.closest("[data-file]")?.dataset.file
  const caption =
    source.closest("figure.code")?.querySelector("figcaption")?.textContent ||
    ""
  const extension =
    file?.split(".").pop() || caption.match(/\.([a-z0-9]+)\b/i)?.[1]
  const hint = (
    source.dataset.lang ||
    extension ||
    (/Mathematica/i.test(caption) ? "mathematica" : "python")
  ).toLowerCase()
  return aliases[hint] || hint
}

const theme = new Compartment()
const lightTheme = EditorView.theme({
  "&": { backgroundColor: "#ffffff", color: "#14202a" },
})
const darkMode = matchMedia("(prefers-color-scheme: dark)")
const views = new Set()

function colors() {
  const choice = document.documentElement.dataset.theme
  const dark = choice === "dark" || (choice !== "light" && darkMode.matches)
  return dark ? oneDark : lightTheme
}

function applyTheme() {
  for (const view of views)
    view.dispatch({ effects: theme.reconfigure(colors()) })
}
darkMode.addEventListener("change", applyTheme)
new MutationObserver(applyTheme).observe(document.documentElement, {
  attributeFilter: ["data-theme"],
})

function button(name, label) {
  const element = document.createElement("button")
  element.type = "button"
  element.className = name
  element.textContent = label
  return element
}

let serial = 0
const attached = new WeakSet()

function attach(source) {
  // In the chapters, text snippets are sample output. Decks also use text for ROS action definitions.
  if (
    attached.has(source) ||
    source.matches(
      ".out, [data-output-for], .snip [data-lang=text], [data-lang=output]"
    )
  )
    return
  attached.add(source)

  // The runner reads the native textarea. Other pages keep their highlighted source intact
  // for the original view, page search, and copying before the first edit.
  const runner = source.matches("textarea.src-edit")
  const original = runner ? source.defaultValue : source.textContent
  const language = languageOf(source)
  const tools = document.createElement("div")
  tools.className = "cm-tools"
  tools.dataset.language = language
  const toggle = button("cm-edit", "")
  const copy = button("cm-copy", "")
  const runnerReset =
    runner && source.closest(".code")?.querySelector(".reset-btn")
  const reset = runnerReset || button("cm-reset", "원래대로")
  const status = document.createElement("span")
  status.setAttribute("role", "status")
  tools.append(toggle, copy)
  if (!runnerReset) tools.append(reset)
  tools.append(status)

  const pane = document.createElement("div")
  pane.className = "cm-pane"
  pane.id = "example-editor-" + ++serial
  pane.hidden = true
  // Nothing is saved: say so where the reader types, with the keys that leave or indent.
  const hint = document.createElement("p")
  hint.className = "cm-hint"
  hint.id = pane.id + "-hint"
  hint.textContent =
    "고친 코드는 이 탭에만 남고 새로고침하면 사라집니다. 남겨 두려면 수정본을 복사하세요. " +
    "Tab 키는 편집기 밖의 다음 항목으로 넘어갑니다. 들여쓰기는 Ctrl+]와 Ctrl+[(Mac은 Cmd+]와 Cmd+[)로 합니다."
  toggle.setAttribute("aria-controls", pane.id)
  source.before(tools, pane)

  let view
  function value() {
    if (runner) return source.value
    return view ? view.state.doc.toString() : original
  }

  function updateTools() {
    const changed = value() !== original
    toggle.setAttribute("aria-expanded", String(!pane.hidden))
    if (runner)
      toggle.textContent = pane.hidden ? "편집기 열기" : "기본 편집기로"
    else if (pane.hidden)
      toggle.textContent = changed ? "편집 계속" : "코드 편집"
    else toggle.textContent = "원본 보기"
    copy.textContent = changed ? "수정본 복사" : "복사"
    if (!runnerReset) reset.disabled = !changed
    status.textContent = ""
  }

  function replaceCode(code) {
    if (view && view.state.doc.toString() !== code) {
      view.dispatch({
        changes: { from: 0, to: view.state.doc.length, insert: code },
      })
    }
    updateTools()
  }

  toggle.addEventListener("click", () => {
    if (pane.hidden) {
      if (!view) {
        view = new EditorView({
          parent: pane,
          doc: value(),
          extensions: [
            basicSetup,
            theme.of(colors()),
            languages[language] || [],
            EditorView.lineWrapping,
            indentUnit.of("    "),
            EditorView.contentAttributes.of({
              "aria-label": "예제 코드 편집",
              "aria-describedby": hint.id,
              spellcheck: "false",
            }),
            EditorView.updateListener.of((update) => {
              if (!update.docChanged) return
              if (runner) source.value = update.state.doc.toString()
              updateTools()
            }),
          ],
        })
        views.add(view)
        pane.append(hint)
      } else if (runner) {
        replaceCode(source.value)
      }
      source.hidden = true
      pane.hidden = false
      view.requestMeasure()
      view.focus()
    } else {
      // Keep the draft and undo history while the original is on screen.
      pane.hidden = true
      source.hidden = false
    }
    updateTools()
  })

  if (runner) source.addEventListener("input", updateTools)
  reset.addEventListener("click", () => {
    if (runnerReset) {
      // Read after the runner has restored its own source and cleared the live output.
      queueMicrotask(() => replaceCode(source.value))
    } else {
      if (runner) source.value = original
      replaceCode(original)
    }
  })

  copy.addEventListener("click", async () => {
    try {
      await navigator.clipboard.writeText(value())
      status.textContent = "복사했습니다."
    } catch {
      if (pane.hidden) toggle.click()
      view.focus()
      view.dispatch({ selection: { anchor: 0, head: view.state.doc.length } })
      status.textContent = "선택한 코드를 직접 복사하세요."
    }
  })
  updateTools()
}

const examples =
  "pre.src, pre[data-lang], figure.code > figcaption + pre, textarea.src-edit"
document.querySelectorAll(examples).forEach(attach)

// Chapters expand their embedded source data into DOM nodes at startup and on re-render.
new MutationObserver((records) => {
  for (const record of records) {
    if (record.target.closest(".cm-pane, .cm-tools")) continue
    for (const node of record.addedNodes) {
      if (!(node instanceof Element)) continue
      if (node.matches(examples)) attach(node)
      node.querySelectorAll(examples).forEach(attach)
    }
  }
  for (const view of views) {
    if (view.dom.isConnected) continue
    view.destroy()
    views.delete(view)
  }
}).observe(document.body, { childList: true, subtree: true })
