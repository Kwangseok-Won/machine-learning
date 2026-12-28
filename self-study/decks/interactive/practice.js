import "../../site/ui/plot_images"
import { slideContext } from "./slide_context"
import { robotSlideContext } from "./robot_slide_context"
import { examContext } from "./exam_context"
import { chapterContext } from "./chapter_context"

export function practiceContext(source, original) {
  if (source.closest("#python-practice")) return {}
  const page = document.getElementById("site-nav")?.dataset.siteHere || ""
  if (page.startsWith("decks/"))
    return {
      display: true,
      ...(page.startsWith("decks/py")
        ? slideContext(source)
        : robotSlideContext(source)),
    }
  if (/^(exercise|midterm|solutions)/.test(page))
    return examContext(source) ?? {}
  return chapterContext(page, source, original) ?? {}
}

// The bundle is shared by top-level pages, chapters and nested slide viewers.
const workerURL = new URL("python_worker.js", document.currentScript.src)
const drafts = new WeakMap()
let worker
let active

function start(task, report) {
  const job = {}
  let timeout

  function end(message, result, discard = false) {
    clearTimeout(timeout)
    if (discard) {
      worker?.terminate()
      worker = null
    }
    active = null
    report(message, result, true)
  }

  job.stop = () => end("실행을 중지했습니다.", null, true)
  active = job
  function deadline(ms) {
    clearTimeout(timeout)
    timeout = setTimeout(
      () =>
        end(
          "시간이 초과되어 중지했습니다. 코드를 확인하고 다시 실행하세요.",
          null,
          true
        ),
      ms
    )
  }
  try {
    if (!worker) worker = new Worker(workerURL)
    worker.onerror = () =>
      end(
        "실행기를 열 수 없습니다. 웹 서버와 브라우저의 WebAssembly 지원을 확인하세요.",
        null,
        true
      )
    worker.onmessage = ({ data }) => {
      if (active !== job) return
      switch (data.state) {
        case "loading":
          report("Pyodide를 처음 불러오는 중입니다. 잠시 기다려 주세요.")
          break
        case "packages":
          deadline(360000)
          report(data.packages.join(", ") + " 준비 중입니다.")
          break
        case "running":
          deadline(task.courseExample ? 120000 : 30000)
          report("Python 실행 중입니다.")
          break
        case "failed":
          end(
            "Python 환경을 준비하지 못했습니다. 연결을 확인하고 다시 실행하세요.",
            { text: data.message, images: [] },
            true
          )
          break
        case "result": {
          const result = data.result
          let message = "실행을 마쳤습니다."
          if (result.error) {
            message = "실행 중 오류가 발생했습니다."
            if (
              [
                "ModuleNotFoundError",
                "ImportError",
                "FileNotFoundError",
                "OSError",
              ].includes(result.error)
            )
              message =
                "필요한 모듈이나 파일, 장치를 확인하세요. ROS 2, MuJoCo Python, PyTorch와 실제 장비가 필요한 코드는 해당 환경에서 실행합니다."
            if (
              ["NameError", "IndentationError", "SyntaxError"].includes(
                result.error
              )
            )
              message =
                "코드 일부만 나온 예제는 import 문이나 변수, 함수 정의를 추가해야 합니다. 아래 오류를 확인하세요."
            if (result.error === "EOFError")
              message = "표준 입력을 한 줄씩 넣고 다시 실행하세요."
          } else if (!result.text && !result.images.length)
            message =
              "실행을 마쳤습니다. 출력이 없습니다. 값을 보려면 print()를 추가하세요."
          if (result.error && result.error === task.expectedError)
            message =
              "예상한 예외가 발생했습니다. " +
              result.error +
              "의 원인을 아래에서 확인하세요."
          // Keep images, heat maps and explicitly styled plots as drawn.
          result.plot =
            /\b(plot\w*|barh?|hist|scatter|stem|step|errorbar|boxplot)\s*\(/.test(
              task.code
            ) &&
            !/\b(imshow|matshow|pcolor\w*|contourf|heatmap|imread|facecolor|set_facecolor|style|rcParams|transparent)\b/.test(
              task.code
            )
          end(message, result)
          break
        }
      }
    }
    deadline(300000)
    worker.postMessage(task)
  } catch {
    end(
      "실행기를 시작하지 못했습니다. 웹 서버에서 페이지를 열어 주세요.",
      null,
      true
    )
  }
  return job
}

// Resolve only sibling modules. For example different chapters define rotation_tools.
function script(source, value, tools) {
  const file = source.closest("[data-file]")?.dataset.file
  const folder = file?.slice(0, file.lastIndexOf("/") + 1)
  const files = {}
  if (folder || source.closest(".snip")) {
    for (const item of document.querySelectorAll("script[data-code-src]")) {
      const path = item.dataset.codeSrc
      const name = folder ? path.slice(folder.length) : path.split("/").pop()
      if (
        (!folder || path.startsWith(folder)) &&
        /^[\w.-]+\.(py|xml|urdf|json|yaml)$/.test(name)
      ) {
        const block = document.querySelector(
          '[data-file="' + CSS.escape(path) + '"] pre.src'
        )
        files[name] =
          drafts.get(block)?.() ?? item.textContent.replace(/^\n/, "")
      }
    }
  }
  let code = value()
  const group = source.closest(".sol-body")
  if (group && tools.previousElementSibling?.textContent.includes("채점 셀")) {
    const solution = group.querySelector(":scope > pre:not(.out)")
    if (solution && solution !== source)
      code = (drafts.get(solution)?.() ?? solution.textContent) + "\n" + code
  }
  return { code, name: file?.split("/").pop() || "example.py", files }
}

export function addPractice(source, tools, value, reset, button, context) {
  // A browser substitute can itself import its archived module.
  // Never shadow that module with the separate entry point.
  drafts.set(source, () =>
    context.alternative &&
    value() === context.alternative &&
    source.closest("[data-file]")
      ? undefined
      : value()
  )
  const run = button("py-run", "Python 실행")
  const clear = button("py-clear", "결과 지우기")
  const area = document.createElement("div")
  area.className = "py-panel"
  area.innerHTML =
    '<details class="py-input"><summary>표준 입력과 실행 안내</summary><p>input()으로 읽을 값을 한 줄씩 적습니다. 확인한 코드만 실행하세요. 브라우저에서 실행되며 파일은 실행이 끝나면 삭제됩니다. 첫 실행에는 Pyodide와 필요한 패키지를 내려받습니다.</p><textarea aria-label="표준 입력" rows="2" spellcheck="false"></textarea></details><div class="py-result" hidden><p role="status"></p><div class="py-output"></div></div>'
  const input = area.querySelector("textarea")
  const result = area.querySelector(".py-result")
  const status = result.querySelector("p")
  const output = area.querySelector(".py-output")
  const adapted = context.alternative != null || context.code != null
  const defaultLabel =
    context.alternative != null
      ? "브라우저 예제 실행"
      : adapted
        ? "실습 예제 실행"
        : "Python 실행"
  const label = () => (value() === original ? defaultLabel : "수정본 실행")
  const original = value()
  input.value = context.stdin ?? ""
  area.dataset.mode =
    context.alternative != null
      ? "alternative"
      : adapted
        ? "corrected"
        : context.expectedError
          ? "exception"
          : context.prefix
            ? "setup"
            : "source"
  const setup = document.createElement("input")
  setup.type = "checkbox"
  setup.checked = true
  if (context.prefix || adapted) {
    const more = document.createElement("details")
    more.className = "py-input py-setup"
    const title = document.createElement("summary")
    title.textContent = adapted
      ? "기본 실습 예제 보기"
      : "함께 실행하는 준비 코드 보기"
    more.append(title)
    function show(text) {
      const pre = document.createElement("pre")
      pre.textContent = text
      more.append(pre)
    }
    if (context.prefix) {
      const include = document.createElement("label")
      include.append(setup, " 준비 코드 먼저 실행")
      more.append(include)
      show(context.prefix)
    }
    if (adapted) show(original)
    area.prepend(more)
  }
  if (context.note || adapted) {
    const note = document.createElement("p")
    note.textContent =
      context.note ||
      "원문은 그대로 두고 브라우저에서 실행할 수 있게 예제를 보완했습니다."
    area.prepend(note)
  }
  let job
  result.prepend(clear)
  tools.prepend(run)
  source.after(area)
  const update = () => {
    if (!job) run.textContent = label()
  }
  function publishNames(names) {
    source.dispatchEvent(
      new CustomEvent("study-python-names", { bubbles: true, detail: names })
    )
  }
  function report(message, data, done) {
    result.hidden = false
    status.textContent = message
    clear.hidden = !done
    if (done) {
      job = null
      if (data?.names) publishNames(data.names)
      run.textContent = label()
      run.removeAttribute("aria-busy")
    }
    if (data?.text) {
      const pre = document.createElement("pre")
      pre.textContent =
        data.text +
        (data.truncated ? "\n… 출력은 64,000자까지 표시합니다." : "")
      output.append(pre)
    }
    for (const uri of data?.images ?? []) {
      const img = document.createElement("img")
      img.alt =
        "Python 실행으로 만든 그림 " +
        (output.querySelectorAll("img").length + 1)
      if (data.plot && atob(uri.slice(0, 256)).includes("Matplotlib"))
        img.setAttribute("data-study-plot", "")
      img.src = "data:image/png;base64," + uri
      output.append(img)
    }
  }
  run.addEventListener("click", () => {
    if (job) return job.stop()
    output.replaceChildren()
    if (active) {
      report(
        "다른 예제를 실행하고 있습니다. 완료하거나 중지한 뒤 다시 실행하세요.",
        null,
        true
      )
      return
    }
    publishNames(null)
    run.textContent = "실행 중지"
    run.setAttribute("aria-busy", "true")
    report("실행 준비 중입니다.")
    const task = script(source, value, tools)
    if (context.alternative && value() === original)
      task.name = "browser_example.py"
    if (context.prefix && setup.checked)
      task.code = context.prefix + "\n" + task.code
    Object.assign(task.files, context.files)
    if (context.prepare) {
      try {
        context.prepare(task)
      } catch {
        report(
          "보조 파일을 준비할 수 없습니다. 파일을 확인한 뒤 다시 실행하세요.",
          null,
          true
        )
        return
      }
    }
    task.stdin = input.value
    task.display = context.display
    task.courseExample = value() === original
    if (
      value() === original &&
      input.value === (context.stdin ?? "") &&
      setup.checked
    )
      task.expectedError = context.expectedError
    start(task, report)
    job = active
  })
  function hide() {
    result.hidden = true
    output.replaceChildren()
  }
  clear.addEventListener("click", hide)
  reset.addEventListener("click", () => {
    job?.stop()
    publishNames(null)
    hide()
    input.value = context.stdin ?? ""
    setup.checked = true
  })
  const dependencies =
    /^\s*(?:import|from)\s+(?:mujoco|rclpy|torch|pymycobot|serial|launch_ros)\b/m
  if (!context.note && dependencies.test(original)) {
    const notice = document.createElement("p")
    notice.textContent =
      "이 원본은 별도 실행 환경이 필요합니다. Python 실행으로 외부 장치와 해당 패키지에 의존하지 않는 부분을 실습할 수 있습니다."
    area.prepend(notice)
  }
  return update
}
