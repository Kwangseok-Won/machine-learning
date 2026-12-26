import harness from "./practice.py"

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
      python.runPython(harness)
    }
    python.globals.set("_task", JSON.stringify(data))
    const packages = JSON.parse(python.runPython("json.dumps(packages(_task))"))
    if (packages.length) {
      postMessage({ state: "packages", packages })
      await python.loadPackage(packages)
      // The first pyplot import builds a font cache and can take longer than
      // the program itself on a cold browser. Count it as package setup.
      if (packages.includes("matplotlib"))
        python.runPython("import matplotlib.pyplot")
    }
    postMessage({ state: "running" })
    const result = JSON.parse(python.runPython("run_example(_task)"))
    python.globals.delete("_task")
    postMessage({ state: "result", result })
  } catch (error) {
    postMessage({ state: "failed", message: String(error).slice(0, 1200) })
  }
}
