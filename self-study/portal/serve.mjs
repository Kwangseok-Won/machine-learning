import { spawn, spawnSync } from "node:child_process"
import { existsSync } from "node:fs"
import { fileURLToPath } from "node:url"

const dir = fileURLToPath(new URL(".", import.meta.url))
const api = fileURLToPath(new URL("../api/", import.meta.url))
const mode = process.argv[2]
if (!["dev", "start"].includes(mode)) throw Error("Expected dev or start")
if (
  !existsSync(dir + "public/course/index.html") ||
  !existsSync(dir + "public/course/runner/index.html")
) {
  throw Error("Run pnpm portal:prepare first.")
}
const sync = spawnSync("uv", ["sync", "--locked", "--inexact", "--no-dev"], {
  cwd: api,
  stdio: "inherit",
})
if (sync.error) throw sync.error
if (sync.status !== 0) process.exit(1)
const python =
  process.platform === "win32" ? ".venv/Scripts/python.exe" : ".venv/bin/python"
const backend = spawn(python, ["serve.py"], { cwd: api, stdio: "inherit" })
let web
let closing = false
function shutdown(status) {
  if (closing) return
  closing = true
  process.exitCode = status
  backend.kill()
  web?.kill()
}
function watch(child) {
  child.on("error", (err) => {
    console.error(err)
    shutdown(1)
  })
  child.on("exit", (code) => shutdown(code ?? 1))
}
watch(backend)
process.on("SIGINT", () => shutdown(0))
process.on("SIGTERM", () => shutdown(0))
for (let i = 0; !closing; i++) {
  if (i > 100) {
    console.error("Study API did not start")
    shutdown(1)
    break
  }
  try {
    const r = await fetch("http://127.0.0.1:8000/api/health", {
      signal: AbortSignal.timeout(600),
    })
    if (r.ok && (await r.json()).status === "ok") break
  } catch {}
  await new Promise((resolve) => setTimeout(resolve, 150))
}
if (!closing) {
  web = spawn(
    process.execPath,
    [
      "node_modules/next/dist/bin/next",
      mode,
      "-H",
      process.env.STUDY_HOST ?? "127.0.0.1",
    ],
    {
      cwd: dir,
      stdio: "inherit",
      env: { ...process.env, NEXT_TELEMETRY_DISABLED: "1" },
    }
  )
  watch(web)
}
