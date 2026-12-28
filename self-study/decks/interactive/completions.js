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

// Only look up identifiers in the last snapshot. In particular, a call,
// subscript or property access in a half-written expression must never run.
function pythonNames(context, names) {
  if (context.matchBefore(/^\s*(?:import|from)\s+\w+$/)) return modules(context)
  const text = context.matchBefore(/[\p{ID_Continue}.]+$/u)?.text ?? ""
  const dot = text.lastIndexOf(".")
  const path = dot < 0 ? "" : text.slice(0, dot)
  const word = text.slice(dot + 1)
  if (dot >= 0 && !path) return null
  if (dot < 0 && !word && !context.explicit) return null
  if (word && !/^[\p{ID_Start}_]/u.test(word)) return null

  let options
  if (names && Object.hasOwn(names, path)) {
    options = Object.entries(names[path]).map(([label, type]) => ({
      label,
      type,
    }))
  } else if (
    Object.hasOwn(members, path) &&
    !Object.hasOwn(names?.[""] ?? {}, path)
  ) {
    // Do not suggest NumPy's methods on a variable that now shadows np.
    options = members[path]
  }
  if (!options?.length) return null
  return {
    from: context.pos - word.length,
    options,
    validFor: /^\p{ID_Continue}*$/u,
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

export function editorCompletions(language, readNames = () => null) {
  const sources = []
  if (Object.hasOwn(keywords, language)) {
    const words = keywords[language].split(" ")
    sources.push(ifNotIn([...ignored, "PropertyName"], completeFromList(words)))
  }
  if (language === "python")
    sources.push(
      ifNotIn(ignored, (context) => pythonNames(context, readNames()))
    )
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
