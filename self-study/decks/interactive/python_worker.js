import harness from "./practice.py"
import runtimeNames from "./runtime_names.py"

// prepare.py points this worker at the same verified assets as the chapter 3 runner.
// The public static site has no Python wheels, so it uses the matching CDN release.
const indexURL = self.PYODIDE_HOME
  ? new URL(self.PYODIDE_HOME, self.location.href).href
  : "https://cdn.jsdelivr.net/pyodide/v0.28.3/full/"
let python

self.onmessage = async ({ data }) => {
  try {
    if (!python) {
      postMessage({ state: "loading" })
      importScripts(indexURL + "pyodide.js")
      python = await self.loadPyodide({ indexURL, fullStdLib: false })
      python.runPython(runtimeNames)
      python.runPython(harness)
    }
    python.globals.set("_task", JSON.stringify(data))
    const packages = JSON.parse(python.runPython("json.dumps(packages(_task))"))
    if (packages.length) {
      postMessage({ state: "packages", packages })
      await python.loadPackage(packages)
      // Importing a scientific wheel for the first time can take much longer
      // than the program itself (including font and compiled extension setup).
      python.runPython("warm_packages(_task)")
    }
    postMessage({ state: "running" })
    const result = JSON.parse(
      await python.runPythonAsync("await run_example(_task, runtime_names)")
    )
    python.globals.delete("_task")
    postMessage({ state: "result", result })
  } catch (error) {
    postMessage({ state: "failed", message: String(error).slice(0, 1200) })
  }
}
