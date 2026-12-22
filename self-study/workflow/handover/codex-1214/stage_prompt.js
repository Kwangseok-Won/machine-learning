#!/usr/bin/env node
// Prints the prompt of one unfinished stage of the run codex-1214 for this machine.
//
//   node stage_prompt.js --list                    the stages, and which reports are here
//   node stage_prompt.js <stage key> [<out file>]  the prompt on stdout, or into a file
//
// The prompt texts stay in ../../codex-1214.js, the script the PC ran; this file only swaps the PC's paths for this
// machine's, replaces the paragraph about the tools, and fills in what the finished stages reported
// (reports/<stage>.json). Every swap must match exactly once, so a change of the script stops this file.
// Environment: CLOUD_HOME (default: the folder that holds this repository), SCRATCH (default: CLOUD_HOME/scratch).
'use strict'
const fs = require('fs')
const path = require('path')

const HERE = __dirname
const ROOT = path.resolve(HERE, '..', '..', '..', '..').replace(/\\/g, '/')
const HOME = (process.env.CLOUD_HOME || path.dirname(ROOT)).replace(/\\/g, '/')
const SCRATCH = (process.env.SCRATCH || HOME + '/scratch').replace(/\\/g, '/')
const SCRIPT = path.join(HERE, '..', '..', 'codex-1214.js')
const REPORTS = path.join(HERE, 'reports')
const STAGES = {
  'ch11:slam12': 'CH11', 'ch13:write': 'CH13_WRITE', 'site:preview': 'SITE_PREVIEW', 'ex:notebooks': 'NOTEBOOKS',
  'ch13:check': 'CH13_CHECK', 'preview:check': 'PREVIEW_CHECK', 'ex:check': 'EX_CHECK', 'site:join': 'JOIN', 'site:publish': 'PUBLISH',
}
const file = (key) => key.replace(/:/g, '-') + '.json'
const q = (s) => JSON.stringify(s)

const CONSTANTS = [
  ["const ROOT = 'C:/opt/sesac/machine-learning-self-study'", `const ROOT = ${q(ROOT)}`],
  ["const PY = 'C:/opt/sesac/machine-learning/.venv/Scripts/python.exe'", `const PY = ${q(SCRATCH + '/envs/py/bin/python')}`],
  ["const SCRATCH = 'C:/Users/user/AppData/Local/Temp/claude/eb51a92f45bdad13/89e07bf3-e3c7-4612-aa56-4f2c2ba39594/scratchpad'", `const SCRATCH = ${q(SCRATCH)}`],
  ["const RENV = SCRATCH + '/envs/rob1214/Scripts/python.exe'", "const RENV = SCRATCH + '/envs/rob1214/bin/python'"],
  ["const PYD = SCRATCH + '/envs/decks1214/Scripts/python.exe'", "const PYD = SCRATCH + '/envs/decks1214/bin/python'"],
  ["const ENV_CMD = 'uv venv --python 3.14 <dir>; uv pip install --python <dir>/Scripts/python.exe numpy==2.5.5 matplotlib==3.11.2 mujoco==4.0.1 scipy==1.18.1 pillow==13.0.0 (RENV), or pypdfium2==5.15.2 pillow==13.0.0 (PYD)'",
    "const ENV_CMD = 'uv venv --python 3.14 <dir>; uv pip install --python <dir>/bin/python numpy==2.5.5 matplotlib==3.11.2 scipy==1.18.1 pillow==13.0.0 ruff==0.16.6 (PY), the same with mujoco==4.0.1 and without ruff (RENV), or pypdfium2==5.15.2 pillow==13.0.0 (PYD)'"],
  ["const GS = 'C:/Program Files/gs/gs10.08.0/bin/gswin64c.exe'", "const GS = 'gs'"],
  ["const COURSE = 'C:/opt/sesac/robotics'", `const COURSE = ${q(HOME + '/robotics')}`],
  ["const BOOK = 'C:/opt/sesac/python-book'", `const BOOK = ${q(SCRATCH + '/python-book')}`],
  ["const HERMES = 'C:/opt/hermes/study'", `const HERMES = ${q(SCRATCH + '/ai-robotics-study')}`],
  ["const EXR = 'C:/opt/sesac/exercise'", `const EXR = ${q(SCRATCH + '/sesac')}`],
  ["const PROG_DIR = SP + '/workflow/progress/codex-1214'", "const PROG_DIR = SP + '/workflow/handover/codex-1214/progress'"],
]

const TOOLS = `- PY = \${PY} (Python 3.14 with numpy, scipy, matplotlib, Pillow and ruff; no MuJoCo). RENV = \${RENV} (the versions of the course repository's uv.lock; for class code). PYD = \${PYD} (pypdfium2 and Pillow; for the deck kit). None of them exists on a fresh machine: build what you need once with: \${ENV_CMD}. GS = \${GS} and pdftotext are the Ubuntu packages ghostscript and poppler-utils (apt-get install -y ghostscript poppler-utils when missing). Node 22, npm and pnpm are here. Run Python with PYTHONIOENCODING=utf-8, PYTHONDONTWRITEBYTECODE=1 and -X utf8 (MPLBACKEND=Agg when it plots). Lint Python you write with \${SCRATCH}/envs/py/bin/ruff check --ignore E501 <file>.
- THIS MACHINE IS A CLOUD VM, NOT THE LEARNER'S PC. Before you start, read \${SP}/workflow/handover/codex-1214/HANDOVER.md, the sections "Machine" and "Notes per stage". In short: the browser is the preinstalled Chromium (export BROWSER_EXE=<its path>; every checker takes it; WebGL needs --use-angle=swiftshader --enable-unsafe-swiftshader); if cdn.jsdelivr.net or cdnjs.cloudflare.com do not answer, the libraries of the pages come from npm packages that you serve by request interception; pictures of the decks, PDFs the learner did not commit, the course's SLAM12 folder and the learner's uncommitted notebooks are only on the PC, and the kit scripts take the committed records instead; WSL, Docker and the ROS 2 container are not here. Paths that begin with C:/ in what the finished stages reported are on the PC; its scratch folder (C:/Users/.../scratchpad) was cleaned before the hand-over.
- Headless browser: the stages of a wave may run at the same time. Use the debugging ports of the block your task names and an empty profile folder in your scratch. To use a checker of the site (SITE/check_site.js, R/ch4/page/check_page.js, SITE/measure_toc.js, SITE/measure_land.js, FIG/check/check_fig3d.js, DW/check/drive.js), copy it into your scratch and change its port range to your block. Only a stage whose task says so runs a checker with its own ports.
`

function transform(source) {
  let src = source.replace(/\r\n/g, '\n')
  const once = (a, b) => {
    const n = src.split(a).length - 1
    if (n !== 1) throw new Error(`stage_prompt.js: ${n} matches for ${a.slice(0, 90)}`)
    src = src.replace(a, () => b)
  }
  for (const [a, b] of CONSTANTS) once(a, b)
  const start = src.indexOf('- PY = ${PY}')
  const end = src.indexOf('- Git: never commit', start)
  if (start < 0 || end < 0) throw new Error('stage_prompt.js: the tools paragraph moved')
  src = src.slice(0, start) + TOOLS + src.slice(end)
  once('- Never open, list or search C:/opt/sesac2026/members or C:/opt/sesac/exercise/members; never list C:/opt/sesac2026 as a whole; never read a .env file.',
    '- Never open, list or search a folder named members (the exercise repository has one with other students\' files); never read a .env file.')
  once('on the files of that change. The main session commits.', 'on the files of that change. The cloud session that started you commits.')
  const cut = src.indexOf('// ---------------------------------------------------------------- run')
  if (cut < 0) throw new Error('stage_prompt.js: the run section moved')
  src = src.slice(0, cut).replace(/^export const meta/m, 'const meta')
  return src
}

function promptOf(key) {
  const reports = {}
  for (const f of fs.existsSync(REPORTS) ? fs.readdirSync(REPORTS) : []) {
    if (!f.endsWith('.json')) continue
    const name = f.slice(0, -5)
    const known = Object.keys(STAGES).concat(['codex:merge', 'en:13', 'en:14', 'en:slam12', 'en:01', 'review:pages', 'review:figures', 'kit:slam12', 'en:check', 'tooling', 'path:survey', 'pot:read', 'examples:en', 'pages:en', 'ch13:fig', 'ch13:widgets'])
    const label = known.find((k) => k.replace(/:/g, '-') === name)
    if (label) reports[label] = JSON.parse(fs.readFileSync(path.join(REPORTS, f), 'utf8'))
  }
  const src = transform(fs.readFileSync(SCRIPT, 'utf8'))
  const body = src + `\nconst results = REPORTS_IN\nreturn COMMON + ${STAGES[key]}() + '\\nWhen you are done, write "complete" as the last line of your progress file, then return.\\n'`
  return new Function('REPORTS_IN', 'args', body)(reports, {})
}

function main() {
  const key = process.argv[2]
  if (key === '--list') {
    for (const k of Object.keys(STAGES)) console.log(k + (fs.existsSync(path.join(REPORTS, file(k))) ? '  reported' : '  open'))
    return
  }
  if (!STAGES[key]) { console.error('usage: node stage_prompt.js --list | <stage key> [<out file>]'); process.exit(2) }
  const text = promptOf(key)
  if (process.argv[3]) { fs.writeFileSync(process.argv[3], text); console.log(process.argv[3] + ': ' + text.length + ' characters') } else process.stdout.write(text)
}

if (require.main === module) main()
module.exports = { promptOf, STAGES, ROOT, HOME, SCRATCH }
