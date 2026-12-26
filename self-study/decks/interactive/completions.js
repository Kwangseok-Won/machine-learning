import {
  completeAnyWord,
  completeFromList,
  ifNotIn,
} from "@codemirror/autocomplete"
import { EditorState } from "@codemirror/state"

// basicSetup already activates completion on typing and binds Ctrl+Space.
// Add language data so the language packages keep their own sources, snippets
// and scope rules. Full robot models use their schema provider exclusively.
const keywords = {
  action:
    "bool int8 int16 int32 int64 uint8 uint16 uint32 uint64 float32 float64 string",
  bash: "case cd chmod colcon docker done echo elif else esac export fi for function if mkdir printf python python3 return ros2 source then while",
  cpp: "auto bool break case char class const constexpr continue default double else enum false float for if include int namespace nullptr private public return static std struct switch template true using vector void while",
  dockerfile:
    "ADD ARG CMD COPY ENTRYPOINT ENV EXPOSE FROM LABEL ONBUILD RUN SHELL USER VOLUME WORKDIR",
  javascript: "console document fetch setInterval setTimeout window",
  mathematica:
    "Cos D Do Expand FullSimplify Integrate ListPlot MatrixForm Module N Plot Print Range Simplify Sin Solve Sqrt Table Transpose",
  powershell:
    "Get-ChildItem Get-Command Get-Content Get-Help Get-Location Get-Process New-Item Set-Location Write-Host Write-Output",
  python:
    "and as assert async await break case continue del elif else except finally global in is lambda match nonlocal not or pass raise return with yield",
  toml: "true false",
  yaml: "true false null",
}

// Static hints also work before the first Pyodide run, including examples
// where the practice setup supplies imports outside the visible editor.
function properties(names) {
  return names.split(" ").map((label) => ({ label, type: "property" }))
}

const numpy = properties(
  "arange array asarray clip concatenate cos cross deg2rad diag dot exp eye hstack linspace linalg matmul max mean meshgrid min ones pi rad2deg random reshape sin sqrt stack sum transpose vstack zeros zeros_like"
)
const members = {
  np: numpy,
  numpy,
  math: properties(
    "atan2 ceil cos degrees exp floor hypot log pi radians sin sqrt tan"
  ),
  plt: properties(
    "axis figure grid imshow legend plot scatter show subplots title xlabel ylabel"
  ),
}
const modules = completeFromList([
  "collections",
  "itertools",
  "math",
  "matplotlib",
  "numpy",
  "pathlib",
  "random",
  "scipy",
  "time",
])

function pythonLibraries(context) {
  if (context.matchBefore(/^\s*(?:import|from)\s+\w+$/)) return modules(context)
  const match = context.matchBefore(/\b\w+\.\w*$/)
  if (!match) return null
  const [name] = match.text.split(".")
  if (!Object.hasOwn(members, name)) return null
  return {
    from: match.from + name.length + 1,
    options: members[name],
    validFor: /^\w*$/,
  }
}

const ignored = [
  "Comment",
  "LineComment",
  "BlockComment",
  "String",
  "FormatString",
  "comment",
  "string",
]

export function editorCompletions(language) {
  const sources = []
  if (Object.hasOwn(keywords, language)) {
    const words = keywords[language].split(" ")
    sources.push(ifNotIn([...ignored, "PropertyName"], completeFromList(words)))
  }
  if (language === "python") sources.push(ifNotIn(ignored, pythonLibraries))
  // Python and JavaScript already complete local definitions. For snippets
  // and stream modes, use CodeMirror's cached index of the current document.
  if (language !== "python" && language !== "javascript") {
    sources.push(
      ifNotIn([...ignored, "CloseTag", "MismatchedCloseTag"], completeAnyWord)
    )
  }
  const data = sources.map((autocomplete) => ({ autocomplete }))
  return EditorState.languageData.of(() => data)
}
