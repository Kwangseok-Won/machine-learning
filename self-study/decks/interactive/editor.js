/*! CodeMirror 6, Lezer, xterm.js and helpers (MIT), MuJoCo schema data (Apache-2.0), URDF schema data (BSD-3-Clause). See licenses.txt at the root of the site. */
import { closeCompletion, startCompletion } from "@codemirror/autocomplete"
import { editorCompletions } from "./completions.js"
import {
  isOutput,
  mountOutput,
  outputBlocks,
  refreshOutputs,
} from "./terminal.js"
import { nextDiagnostic } from "@codemirror/lint"
import { modelSchema, modelSupport } from "./model_xml"
import "../../site/ui/tables"
import { slideLanguage } from "./slide_sources"
import { addPractice, practiceContext } from "./practice"
import { sourceText } from "./chapter_context"
import { basicSetup, EditorView } from "codemirror"
import { Decoration, lineNumbers } from "@codemirror/view"
import { Compartment, EditorState } from "@codemirror/state"
import {
  StreamLanguage,
  indentUnit,
  syntaxHighlighting,
  defaultHighlightStyle,
} from "@codemirror/language"
import { python } from "@codemirror/lang-python"
import { xml } from "@codemirror/lang-xml"
import { cpp } from "@codemirror/lang-cpp"
import { javascript } from "@codemirror/lang-javascript"
import { mathematica } from "@codemirror/legacy-modes/mode/mathematica"
import { powerShell } from "@codemirror/legacy-modes/mode/powershell"
import { shell } from "@codemirror/legacy-modes/mode/shell"
import { markdown } from "@codemirror/lang-markdown"
import { dockerFile } from "@codemirror/legacy-modes/mode/dockerfile"
import { yaml } from "@codemirror/legacy-modes/mode/yaml"
import { toml } from "@codemirror/legacy-modes/mode/toml"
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
.cm-pane,.cm-reading { min-width:0; max-width:100%; border:1px solid var(--snav-rule, var(--rule)); border-radius:7px; overflow:hidden }
.cm-pane[hidden],.cm-pane:empty,.cm-pane + [hidden],.cm-reading:empty,.cm-reading:has(+ [hidden]),
:is(.cm-pane,.cm-reading):has(.cm-editor) + :is(pre,textarea.src-edit) { display:none!important }
:is(.cm-pane,.cm-reading) .cm-editor { font-size:13px; text-align:left; direction:ltr; word-break:normal; letter-spacing:normal }
:is(.cm-pane,.cm-reading) .cm-scroller { font-family:var(--mono, monospace); line-height:1.6; overflow-wrap:anywhere }
.cm-pane .cm-content[contenteditable=true] { min-height:5em }
:is(.cm-pane,.cm-reading) .cm-scroller {
  max-height:min(65vh,36rem); max-height:min(65svh,36rem); overflow-y:auto;
}
@media print {
  :is(.cm-pane,.cm-reading) .cm-scroller { max-height:none; overflow:visible }
}
.cm-reading { margin-block:6px }
.rd .cm-reading i { color:var(--t) }
.rd .cm-reading mark { padding:0 }
.cin .cm-reading { margin:0; border-inline-start:3px solid var(--accent) }
@media (hover:none) and (pointer:coarse) {
  .cm-pane:has(.cm-hint) .cm-editor { font-size:16px }
}
.cm-tools .model-badge { font-variant-numeric:tabular-nums; font-size:12px; font-weight:650 }
.cm-tools .model-feedback { display:flex; align-items:center; gap:6px; flex:1 1 100%; min-width:0; }
.model-feedback[hidden],.model-status:not([data-state=error]) + .model-next,.cm-tools .cm-complete[hidden] { display:none!important }
.model-status { overflow-wrap:anywhere; color:var(--snav-accent, #006a65); }
.model-status[data-state=error] { color:var(--snav-ink, inherit); border-inline-start:3px solid #d65d40; padding-inline-start:7px }
.cm-tools .py-run { background:var(--snav-accent,#006a65);color:var(--snav-bg,#fff);font-weight:650 }
.cm-tools .py-run:not(:disabled):hover { color:var(--snav-accent,#006a65) }
.cm-tools .py-run[aria-busy] { background:#a33429;color:white }
.py-panel, .py-practice { min-width:0; color:var(--snav-ink,inherit); max-width:100%; font: 14px/1.6 system-ui,sans-serif; text-align:left }
.py-practice { padding:14px 18px; border:1px solid var(--snav-rule); border-radius:12px; margin:20px 0; background:var(--snav-bg); scroll-margin-top:90px }
.py-practice > summary { color:var(--snav-accent);cursor:pointer;font-weight:700; font-size:16px }
.py-practice p,.py-panel p {margin:6px 0; font-size:14px; line-height:1.6}
.py-practice > pre,.py-panel .py-output pre,.py-panel .py-setup pre {white-space:pre-wrap;overflow-wrap:anywhere;word-break:normal;overflow:auto;max-width:100%;max-height:24rem;padding:12px;border-radius:7px;background:#152533;color:#e7f6f6;text-align:left;font:13px/1.55 monospace;margin:8px 0}
.py-practice pre code,.py-practice pre.out,.py-panel .py-output pre {color:#e7f6f6;background:#152533}
.py-panel {margin:6px 0 12px; overflow-wrap:anywhere}
.py-panel .py-input {padding:0; margin:6px 0; background:transparent; border:none}
.py-panel .py-input > summary {cursor:pointer; color:var(--snav-muted);font:13px/1.5 system-ui,sans-serif;padding:4px 0}
.py-input textarea {display:block;width:100%;box-sizing:border-box;color:inherit;background:var(--snav-bg);padding:8px;font:14px monospace}
.py-result {border-left:3px solid var(--snav-accent);padding:8px 12px; background:var(--snav-accent-soft)}
.py-result[hidden],.py-panel [hidden],.cm-tools[hidden] {display:none!important}
.py-result img {max-width:100%;height:auto;display:block;margin:8px auto}
.py-clear {float:right;margin:4px;cursor:pointer;font:inherit;color:var(--snav-accent);background:none;border:none;text-decoration:underline}
.cm-pane .cm-hint {
  margin:0; padding:6px 10px; border-top:1px solid var(--snav-rule, var(--rule));
  color:var(--snav-muted, var(--ink-2)); background:var(--snav-bg, var(--sheet)); font:500 12.5px/1.5 system-ui,sans-serif;
}
`
document.head.append(styles)

// ROS interface files list typed fields separated by --- between message sections.
const rosInterface = StreamLanguage.define({
  token(stream) {
    if (stream.eatSpace()) return null
    if (stream.match(/#.*/)) return "comment"
    if (stream.match("---")) return "keyword"
    if (stream.match(/[\w/]+(?:\[\d*\])?(?=\s+\w)/)) return "typeName"
    stream.next()
    return null
  },
})

const languages = {
  action: rosInterface,
  dockerfile: StreamLanguage.define(dockerFile),
  yaml: StreamLanguage.define(yaml),
  toml: StreamLanguage.define(toml),
  markdown: markdown(),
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
  yml: "yaml",
  msg: "action",
  srv: "action",
  md: "markdown",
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
  if (file?.split("/").pop().startsWith("Dockerfile")) return "dockerfile"
  if (source.dataset.lang === "text") {
    const code = source.textContent.trimStart()
    if (/^FROM\s/.test(code)) return "dockerfile"
    if (/^(# action\/|## std_msgs\/|std_msgs\/Header )/.test(code))
      return "action"
    if (code.startsWith("image_width:")) return "yaml"
    return null
  }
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
// Isolated scripts publish on their source. Notebook cells share the section
// that owns the kernel, including cells first edited after an earlier run.
const runtimeNames = new WeakMap()
document.addEventListener(
  "study-python-names",
  ({ target, detail }) => {
    if (detail) runtimeNames.set(target, detail)
    else runtimeNames.delete(target)
    // A notebook shortcut can run a cell while its completion menu is open.
    const container = target.matches("section.nb")
      ? target
      : target.previousElementSibling
    if (container?.contains(document.activeElement)) {
      const view = EditorView.findFromDOM(document.activeElement)
      if (view) closeCompletion(view)
    }
  },
  true
)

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

// Pages can contain hundreds of cells, most of them in closed sections.
// Leave the original DOM available to the runners, slide search and copy buttons.
const pending = new WeakMap()
const nearby = new IntersectionObserver(
  (entries) => {
    for (const { target, isIntersecting } of entries) {
      if (!isIntersecting) continue
      nearby.unobserve(target)
      if (target.isConnected) pending.get(target)?.()
      pending.delete(target)
    }
  },
  { rootMargin: "600px 0px" }
)

function whenVisible(source, render) {
  pending.set(source, render)
  nearby.observe(source)
}

// Preserve the emphasis and numbered callouts in quoted slide code. Use
// document offsets, not a text search, since several tokens can be identical.
function slideMarks(source) {
  const marks = []
  const range = document.createRange()
  range.setStart(source, 0)
  for (const element of source.querySelectorAll("i,b,mark")) {
    if (!element.textContent) continue
    range.setEndBefore(element)
    const from = range.toString().length
    marks.push(
      Decoration.mark({ tagName: element.localName }).range(
        from,
        from + element.textContent.length
      )
    )
  }
  return EditorView.decorations.of(Decoration.set(marks, true))
}

function codeState(language, doc, editing = null, source = null) {
  const start = Number(source?.querySelector(".ln")?.textContent) || 1
  const readOnly = [
    EditorState.readOnly.of(true),
    EditorView.editable.of(false),
    EditorView.contentAttributes.of({
      "aria-label": "소스 코드",
      "aria-readonly": "true",
    }),
    lineNumbers({ formatNumber: (n) => String(start + n - 1) }),
    source?.matches(".rd pre") ? slideMarks(source) : [],
    syntaxHighlighting(defaultHighlightStyle, { fallback: true }),
  ]
  return EditorState.create({
    doc,
    extensions: [
      editing || readOnly,
      theme.of(colors()),
      languages[language] || [],
      EditorView.lineWrapping,
    ],
  })
}

function mount(parent, state) {
  const view = new EditorView({ parent, state })
  views.add(view)
  return view
}

function showSource(source, language) {
  if (!language) return
  whenVisible(source, () => {
    const host = document.createElement("div")
    host.className = "cm-reading"
    host.dataset.language = language
    source.before(host)
    mount(host, codeState(language, sourceText(source), null, source))
  })
}

function attach(source) {
  if (attached.has(source)) return
  attached.add(source)
  if (
    isOutput(source) &&
    !(source.matches(".snip [data-lang=text]") && languageOf(source))
  )
    return whenVisible(source, () => mountOutput(source))
  if (
    source.matches("pre.plain") ||
    (source.matches(".sol-body > pre") &&
      source.previousElementSibling?.textContent.trim() ===
        "표준 입력으로 준 값")
  )
    return

  if (source.matches(".rd pre"))
    return showSource(source, slideLanguage(source))
  if (source.matches("pre.nbcode, .py-setup pre"))
    return showSource(source, "python")
  if (source.matches("pre.md-src")) return showSource(source, "markdown")

  // The runner continues to read the native textarea.
  const runner = source.matches("textarea.src-edit")
  const scope = source.closest("section.nb") ?? source
  const original = runner ? source.defaultValue : sourceText(source)
  const syntax = languageOf(source)
  const schema =
    syntax === "xml" &&
    modelSchema(original, document.getElementById("site-nav")?.dataset.siteHere)
  const language = schema ? (schema.root === "robot" ? "urdf" : "mjcf") : syntax
  if (!language) return
  if (source.matches(".snip [data-lang=text]"))
    return showSource(source, language)
  const context =
    !runner && language === "python" ? practiceContext(source, original) : {}
  const initial = context.alternative ?? context.code ?? original
  const adapted = initial !== original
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
  if (adapted) {
    const load = button("cm-original", "원문으로 실습")
    load.addEventListener("click", () => {
      if (!editing) toggle.click()
      replaceCode(original)
    })
    tools.append(load)
    reset.textContent = "실습 예제 복원"
  }
  tools.append(status)

  const pane = document.createElement("div")
  pane.className = "cm-pane"
  pane.id = "example-editor-" + ++serial
  // Nothing is saved: say so where the reader types, with the keys that leave or indent.
  const hint = document.createElement("p")
  hint.className = "cm-hint"
  hint.id = pane.id + "-hint"
  hint.textContent =
    "입력하면 자동 완성 후보가 표시됩니다. Ctrl+Space 또는 자동 완성 버튼으로 다시 볼 수 있습니다. " +
    (language !== "python"
      ? ""
      : scope !== source
        ? "실행한 셀에서 만든 변수와 함수, 불러온 모듈은 같은 노트북의 다른 셀에서도 자동 완성됩니다. Python을 다시 시작하면 목록이 초기화됩니다. "
        : "실행에 성공하면 불러온 모듈과 정의한 이름도 제안합니다. 객체 이름 뒤에 점을 입력하면 속성과 메서드를 볼 수 있습니다. ") +
    "고친 코드는 이 탭에만 남고 새로고침하면 사라집니다. 남겨 두려면 수정본을 복사하세요. " +
    "Tab 키는 편집기 밖의 다음 항목으로 넘어갑니다. 들여쓰기는 Ctrl+]와 Ctrl+[(Mac은 Cmd+]와 Cmd+[)로 합니다."
  toggle.setAttribute("aria-controls", pane.id)
  source.before(tools, pane)

  let view, draft
  let editing = false
  const feedback = schema && document.createElement("div")
  const diagnostics = schema && document.createElement("span")
  const suggest = button("cm-complete", "자동 완성")
  suggest.title = "자동 완성 (Ctrl+Space)"
  suggest.setAttribute("aria-controls", pane.id)
  // Keep the caret and any open suggestions when the toolbar is tapped.
  suggest.addEventListener("mousedown", (event) => event.preventDefault())
  suggest.addEventListener("click", () => {
    if (!editing) return
    view.focus()
    startCompletion(view)
  })
  tools.append(suggest)
  let showVersion
  if (schema) {
    const badge = document.createElement("span")
    badge.className = "model-badge " + language + "-badge"
    showVersion = (version) => {
      tools.dataset[language + "Version"] = version
      badge.textContent = language.toUpperCase() + " " + version
    }
    showVersion(schema.version)
    suggest.classList.add("model-complete", language + "-complete")
    feedback.className = "model-feedback " + language + "-feedback"
    diagnostics.className = "model-status " + language + "-status"
    diagnostics.setAttribute("role", "status")
    const jump = button(language + "-next", "오류 위치")
    jump.classList.add("model-next")
    jump.addEventListener("click", () => {
      view.focus()
      nextDiagnostic(view)
    })
    feedback.append(diagnostics, jump)
    tools.append(badge, feedback)
    hint.textContent =
      (language === "urdf"
        ? "요소, 속성, 링크 연결을 검사합니다. version을 생략하면 URDF 1.0을 사용합니다. "
        : "요소와 속성을 검사하며 물리 시뮬레이션은 실행하지 않습니다. ") +
      hint.textContent
  }
  function value() {
    if (runner) return source.value
    return (editing ? view?.state : draft)?.doc.toString() ?? initial
  }

  let updatePractice
  function updateTools() {
    updatePractice?.()
    suggest.hidden = !editing
    if (schema) feedback.hidden = !editing
    const changed = value() !== initial
    toggle.setAttribute("aria-expanded", String(editing))
    if (!editing)
      toggle.textContent = changed
        ? "편집 계속"
        : adapted
          ? "실습 예제 편집"
          : "코드 편집"
    else toggle.textContent = "원본 보기"
    copy.textContent = changed
      ? "수정본 복사"
      : adapted
        ? "실습 예제 복사"
        : "복사"
    if (!runnerReset)
      reset.disabled =
        !changed &&
        !context.stdin &&
        !context.prefix &&
        !runtimeNames.has(source)
    status.textContent = ""
  }

  function replaceCode(code) {
    if (editing) {
      if (view.state.doc.toString() !== code)
        view.dispatch({
          changes: { from: 0, to: view.state.doc.length, insert: code },
        })
    } else draft = undefined
    updateTools()
  }

  function display(edit, focus = false) {
    if (editing) {
      // Completion queries run after a debounce. Cancel queued work and keep
      // any late callbacks on the old view, which still has its edit fields.
      closeCompletion(view)
      draft = view.state
      views.delete(view)
      view.destroy()
      view = undefined
    }
    editing = edit
    if (schema && !editing) showVersion(schema.version)
    if (schema && editing) {
      diagnostics.dataset.state = "checking"
      diagnostics.textContent = "검사 중"
    }
    const state = editing
      ? draft ||
        codeState(language, runner ? source.value : initial, [
          basicSetup,
          schema
            ? modelSupport(schema, diagnostics, showVersion)
            : editorCompletions(language, () => runtimeNames.get(scope)),
          indentUnit.of("    "),
          EditorView.contentAttributes.of({
            "aria-label": source.getAttribute("aria-label") || "예제 코드 편집",
            "aria-describedby": hint.id,
            spellcheck: "false",
          }),
          EditorView.updateListener.of((update) => {
            if (!update.docChanged) return
            if (schema && diagnostics.dataset.state !== "checking") {
              diagnostics.dataset.state = "checking"
              diagnostics.textContent = "검사 중"
            }
            if (runner) source.value = update.state.doc.toString()
            updateTools()
          }),
        ])
      : codeState(syntax, original, null, source)
    if (view) view.setState(state)
    else view = mount(pane, state)
    if (editing) {
      if (draft) view.dispatch({ effects: theme.reconfigure(colors()) })
      pane.append(hint)
      if (focus) view.focus()
    } else hint.remove()
    updateTools()
  }

  toggle.addEventListener("click", () => display(!editing, true))
  if (runner) {
    source.addEventListener("input", () => replaceCode(source.value))
    if (source.closest(".cin")) display(true, document.activeElement === source)
  }
  if (!view)
    whenVisible(source, () => {
      if (!view) display(runner, document.activeElement === source)
    })

  reset.addEventListener("click", () => {
    if (runnerReset) {
      // Read after the runner has restored its own source and cleared the live output.
      queueMicrotask(() => replaceCode(source.value))
    } else {
      if (runner) source.value = original
      replaceCode(initial)
    }
  })

  copy.addEventListener("click", async () => {
    try {
      await navigator.clipboard.writeText(value())
      status.textContent = "복사했습니다."
    } catch {
      if (!editing) toggle.click()
      view.focus()
      view.dispatch({ selection: { anchor: 0, head: view.state.doc.length } })
      status.textContent = "선택한 코드를 직접 복사하세요."
    }
  })
  if (!runner && language === "python") {
    updatePractice = addPractice(source, tools, value, reset, button, context)
    source.addEventListener("study-python-names", updateTools)
    // The answer-key page owns reveal/hide. Keep the editor and output inside it.
    if (source.matches(".prob pre.code")) {
      const reveal = source.closest(".prob").querySelector(".reveal")
      const panel = source.nextElementSibling
      const sync = () => {
        const visible = reveal.getAttribute("aria-expanded") === "true"
        if (!visible && editing) display(false)
        source.hidden = pane.hidden = tools.hidden = panel.hidden = !visible
      }
      new MutationObserver(sync).observe(reveal, {
        attributes: true,
        attributeFilter: ["aria-expanded"],
      })
      sync()
    }
  }
  updateTools()
}

const examples = [
  outputBlocks,
  "pre.plain",
  "pre.src",
  "pre.nbcode",
  "pre.md-src",
  ".rd pre",
  ".py-setup pre",
  "pre[data-lang]",
  "figure.code > figcaption + pre",
  "textarea.src-edit",
  ".sol-body > pre:not(.out)",
  "pre.cb:has(>code.lang-python)",
  ".qcode.pdf > pre",
  ".prob pre.code",
  ".snip > pre:not(.out):not([data-lang]):has(>code)",
].join(", ")
// Attaching a runnable example can add a new setup block.
document.querySelectorAll(examples).forEach(attach)
document.querySelectorAll(".py-setup pre").forEach(attach)

function openPractice() {
  const practice = document.getElementById("python-practice")
  if (practice && location.hash === "#python-practice") practice.open = true
}
openPractice()
window.addEventListener("hashchange", openPractice)

// Chapters expand their embedded source data into DOM nodes at startup and on re-render.
new MutationObserver((records) => {
  refreshOutputs(records)
  for (const record of records) {
    if (record.target.closest(".cm-pane, .cm-reading, .cm-tools")) continue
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
