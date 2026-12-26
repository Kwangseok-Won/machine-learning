import assert from "node:assert/strict"
import test from "node:test"
import {
  CompletionContext,
  completeFromList,
  completionStatus,
} from "@codemirror/autocomplete"
import { python } from "@codemirror/lang-python"
import { cpp } from "@codemirror/lang-cpp"
import { javascript } from "@codemirror/lang-javascript"
import { markdown } from "@codemirror/lang-markdown"
import { xml } from "@codemirror/lang-xml"
import { StreamLanguage } from "@codemirror/language"
import { dockerFile } from "@codemirror/legacy-modes/mode/dockerfile"
import { mathematica } from "@codemirror/legacy-modes/mode/mathematica"
import { powerShell } from "@codemirror/legacy-modes/mode/powershell"
import { shell } from "@codemirror/legacy-modes/mode/shell"
import { toml } from "@codemirror/legacy-modes/mode/toml"
import { yaml } from "@codemirror/legacy-modes/mode/yaml"
import { EditorState } from "@codemirror/state"
import { basicSetup } from "codemirror"
import schemas from "../../../mjcf/schema.json" with { type: "json" }
import { editorCompletions } from "../completions.js"
import { modelSupport } from "../model_xml.js"
import { urdfSchema } from "../urdf.js"

// Simulate the final keystroke. Query CodeMirror's registered sources without
// an explicit Ctrl+Space, using each source's replacement range.
function typed(text, ...extensions) {
  const before = EditorState.create({
    doc: text.slice(0, -1),
    selection: { anchor: text.length - 1 },
    extensions: [basicSetup, ...extensions],
  })
  const state = before.update(before.replaceSelection(text.at(-1)), {
    userEvent: "input.type",
  }).state
  assert.equal(completionStatus(state), "pending")
  const context = new CompletionContext(state, text.length, false)
  const labels = new Set()
  for (const source of state.languageDataAt("autocomplete", text.length)) {
    const complete = Array.isArray(source) ? completeFromList(source) : source
    const result = complete(context)
    if (!result) continue
    for (const { label } of result.options)
      if (label.startsWith(text.slice(result.from))) labels.add(label)
  }
  return labels
}

test("native names and keywords coexist with Python module members", () => {
  const options = (text) => typed(text, editorCompletions("python"), python())
  assert.ok(options("pri").has("print"))
  assert.ok(options("position = 0\npos").has("position"))
  assert.ok(options("ret").has("return"))
  assert.ok(options("import num").has("numpy"))
  assert.ok(options("np.").has("array"))
  assert.ok(options("import numpy as np\nnp.ar").has("array"))
  assert.ok(options("plt.pl").has("plot"))
  assert.equal(options("other.ar").size, 0)
  assert.equal(options("# np.ar").size, 0)
  assert.equal(options('"np.ar').size, 0)
  assert.ok(
    typed("con", editorCompletions("javascript"), javascript()).has("const")
  )
})

test("Python reads the current snapshot and replaces only the final identifier", () => {
  let names = null
  const runtime = editorCompletions("python", () => names)
  const options = (text) => typed(text, runtime, python())
  assert.ok(options("np.ar").has("array"))
  names = {
    "": {
      np: "variable",
      solve_path: "function",
      trig: "namespace",
      axis: "variable",
    },
    np: { append: "method" },
    trig: { isclose: "function" },
    axis: { arm: "property" },
    "axis.arm": { rotate: "method", 각도: "property" },
  }
  assert.ok(options("np.ap").has("append"))
  assert.ok(!options("np.ar").has("array"))
  assert.ok(options("solve_pa").has("solve_path"))
  assert.ok(options("trig.isc").has("isclose"))
  assert.ok(options("a = axis.arm.").has("rotate"))
  assert.ok(options("print(axis.arm.각").has("각도"))
  assert.ok(!options("get().trig.isc").has("isclose"))
  assert.ok(!options("other.trig.isc").has("isclose"))
  assert.ok(!options("trig.solve_pa").has("solve_path"))
  assert.ok(!options("# trig.isc").has("isclose"))
  assert.ok(!options("'axis.arm.ro").has("rotate"))
  names = null
  assert.ok(!options("trig.isc").has("isclose"))
  assert.ok(options("np.ar").has("array"))
})

test("source identifiers and language-specific words supplement other modes", () => {
  const bash = [editorCompletions("bash"), StreamLanguage.define(shell)]
  assert.ok(typed("ros", ...bash).has("ros2"))
  assert.ok(typed("robot_name=arm\necho $rob", ...bash).has("robot_name"))
  for (const [language, mode, prefix, word] of [
    ["action", [], "flo", "float64"],
    ["cpp", cpp(), "name", "namespace"],
    ["markdown", markdown(), "kinematics kin", "kinematics"],
    ["dockerfile", StreamLanguage.define(dockerFile), "WOR", "WORKDIR"],
    ["mathematica", StreamLanguage.define(mathematica), "Mat", "MatrixForm"],
    ["powershell", StreamLanguage.define(powerShell), "Get-Con", "Get-Content"],
    ["toml", StreamLanguage.define(toml), "enabled = fal", "false"],
    ["yaml", StreamLanguage.define(yaml), "enabled: tru", "true"],
  ]) {
    assert.ok(typed(prefix, editorCompletions(language), mode).has(word), word)
  }
})

test("XML names, closing tags and model schemas complete on typing", () => {
  const fragment = [editorCompletions("xml"), xml()]
  assert.ok(typed("<root><joint/><jo", ...fragment).has("joint"))
  assert.deepEqual([...typed("<root></ro", ...fragment)], ["root>"])
  const mjcf = modelSupport(schemas.class, {}, () => {})
  assert.ok(typed("<mujoco><worldbody><bo", mjcf).has("body"))
  assert.ok(typed('<mujoco><worldbody><geom type="sp', mjcf).has('"sphere"'))
  const urdf = modelSupport(urdfSchema(), {}, () => {})
  assert.ok(typed('<robot name="arm"><joint type="re', urdf).has('"revolute"'))
})
