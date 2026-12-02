export const meta = {
  name: 'decks-fix',
  description: 'Pilot of the corrected deck text (the learner chose on 2026-12-02 to run only the pilot now): build the kit for corrected slide text (format, tools, checker, viewer and search), correct every page of the deck est, then rebuild, check and publish it in the site',
  whenToUse: 'Resume with the args of decks-fix.args.json and resumeFromRunId (AUTO_RESUME.md, section "The run decks-fix")',
  phases: [
    { title: 'Kit' },
    { title: 'Correct est' },
    { title: 'Site' },
  ],
}

// Written 2026-12-02 at about 22:40 by the main session, after the run refs-1202 had ended (site version 33).
// The learner chose "가. 시범까지만 지금": steps 1 and 2 of the plan in HANDOFF.md ("교안 글 고치기와 주제별 묶기").
// - Three serial stages; each owns the deck kit and the site while it runs. No other run is active.
// - No retries and no records that stand in for calls. A stage that was cut off continues from its progress file.
// - Prompts carry TeX delimiters: in this file a backslash in a prompt is written twice.

const SP = 'C:/opt/sesac/machine-learning-self-study/self-study'
const R = SP + '/robotics'
const ROB = 'C:/opt/sesac/robotics'
const PY = 'C:/opt/sesac/machine-learning/.venv/Scripts/python.exe'
const RUFF = 'C:/opt/sesac/machine-learning/.venv/Scripts/ruff.exe'
const SCRATCH = 'C:/Users/user/AppData/Local/Temp/claude/eb51a92f45bdad13/89e07bf3-e3c7-4612-aa56-4f2c2ba39594/scratchpad'
const VENV = SCRATCH + '/decks-venv/Scripts/python.exe'
const GS = 'C:/Program Files/gs/gs10.08.0/bin/gswin64c.exe'
const WORK = SCRATCH + '/decks-fix'
const PROG_DIR = SP + '/workflow/progress'
const SITE_SLUG = '6bb4fdba-0d78-4ee1-a976-0da73773178a'
const SITE_URL = 'https://claude.ai/code/artifact/' + SITE_SLUG
const MATHJAX = 'https://cdnjs.cloudflare.com/ajax/libs/mathjax/3.2.2/es5/tex-svg.min.js'

const prog = (key) => PROG_DIR + '/' + key.replace(/:/g, '-') + '.md'

const COMMON = `
CONTEXT (you have no other context; CLAUDE.md is injected and stays in force)
- The learner is an adult Korean student in the SeSAC robotics bootcamp "로봇을 움직이는 AI 개발자" (2026-09 to 2027-03). Learner-facing text is Korean in the polite 합니다 style with the copy rules of CLAUDE.md (short sentences; no em or en dashes, no emoji, no exclamation marks, no "A가 아니라 B"; the English term in parentheses on first use); code is English.
- The site "로봇 수업 자습서" carries the lecture decks as page pictures with their extracted text (SP/decks: 24 decks, 1,313 pages). The learner's instruction of 2026-12-02 about 22:00 is the bullet "The lecture decks must not stop at page pictures with raw text" in the Rules of CLAUDE.md: take the text from the cheapest accurate tool, correct it (order, spacing, typos, wrong numbers; a scrambled formula line becomes TeX after one look at the picture), and gather it by topic. Read the text first; look at a picture only where the tools disagree or a formula, table or photo carries the meaning, four slides to a sheet. Their rule of 2026-12-01 ("What self-study/ is for" in the same Rules): the aim is to group and link related content; a deck need not be reproduced exactly, its content is taken in and written with its errors corrected; sample checks are enough, never proofs of identical copies.
- The plan is in SP/HANDOFF.md, section "교안 글 고치기와 주제별 묶기". The learner chose to run only its steps 1 and 2 now ("가. 시범까지만 지금"): the kit, and the deck est (로봇 추정과 제어 1일차 보강판, 74 pages, chapter 8: sensors and the Kalman filter) corrected and published. After this run the main session measures what a page cost, and the learner decides on the rest. So build what the pilot needs, in a form the other decks can use later; no topic pages and no other deck now.

THIS RUN
- Three stages run one after another: fix:kit, fix:est, fix:site. No other run is active, so the deck kit and the site belong to the stage that is running. Never write outside the scope your task names. Never run git commands that change anything (status and diff are fine): the main session commits.

FOLDERS AND TOOLS
- SP = ${SP}, R = ${R}, ROB = ${ROB} (the course repository: read-only; never run its scripts in place). The deck PDFs are in ROB/docs: read them where they are and write nothing there.
- PY = ${PY} (Python 3.14 with Pillow): the kit's scripts run with it and stay standard library plus Pillow. VENV = ${VENV} is a scratch environment with pypdfium2 and Pillow (gen_decks.py runs with it); install nothing into it. pdftotext is on PATH. Ghostscript is GS = ${GS}. Node 24 and headless Edge are installed. Set PYTHONIOENCODING=utf-8 and PYTHONDONTWRITEBYTECODE=1. Lint the Python files you change with ${RUFF} check <file> (only those files).
- Your scratch folder is ${WORK}/<your stage key with ":" written as "-">. ${SCRATCH}/copy_check.py <file> counts dashes, exclamation marks and "A가 아니라 B" in a Korean file.
- Slide text: SP/decks/data/<id>.json (pages[n-1].text; the record also names each page's place in its sprite). Slide pictures: SP/decks/img/<id>/ (git-ignored sprites; in est each sprite holds four 1920x1080 pages stacked).
- Never open anything under C:/opt/sesac2026/members or C:/opt/sesac/exercise/members, and never list C:/opt/sesac2026.

WORKING UNDER THE USAGE LIMIT
- A usage limit can stop you at any moment; your stage then starts again from the top with this same prompt. Your progress file PROG (path in your task) is where you continue from: read it first if it exists. If it says that the stage is complete, check the files its last entry names and return your report at once. Otherwise create it in your first minutes and append one line after every step: what is done, which files, what is next. Take clock times from the date command, and write the clock time of your start as the first line.
- Token thrift: never print large files (a viewer page is hundreds of KB: grep it or read parts); do not redo work that is saved; look at pictures at the size you need.
`

const KIT = `
TASK (stage fix:kit): build the kit that corrected slide text goes through, and test it on a fixture. When you finish, SP/decks/fixed/ holds no deck's corrected text: stage fix:est writes the first one. Write scope: SP/decks (new: fix_tools.py, check_fixed.py, the folder fixed/; changed: decks_site.py, test_decks.py, README.md, STATE.md), SP/site/build_site.py and SP/site/test_site.py only where the corrected text needs it, and your scratch folder. Not: SP/decks/data and SP/decks/img (gen_decks.py writes them; leave it alone), R/course-index, SP/site/out (except the regression run of step 6), and no publish. PROG = ${prog('fix:kit')}.
0. Read SP/decks/README.md and SP/decks/STATE.md; decks_site.py (slide_html writes the fold "텍스트 보기" as a <pre> with the raw text; the find box of VIEWER_JS reads those <pre>; main() copies data/search.json to SP/site/out/decks/search.json, which the main page fetches for its slide search); test_decks.py (it checks that search.json carries the record's text and that the out copy is byte-identical); and how SP/site/build_site.py uses decks_site.py (slide strips on the chapter pages). Look at the raw text of a few est pages with formula lines (page 21 has "τ α α = ·Δt / (1 - )" for τ = α·Δt / (1 − α)) to see what the corrections will be.
1. The corrected text of a deck has a source file and an output, the repository's usual way (content file, build, output):
   - SP/decks/fixed/<id>.txt, written by an agent: UTF-8, no escaping (a TeX backslash is written once). For every page one block that starts with a line "@ <n>"; a page that needs nothing still gets its line, so a page that was read is told apart from one that was not. Under it, zero or more fixes, each a search-and-replace on that page's raw text: a header line with the kind (order, spacing, typo, number, formula, table, missing, other), how it was found (picture, pdftotext, ghostscript, context, manuscript, run) and an optional short Korean note; then the old text, a separator, the new text and an end marker. The old text must occur exactly once in the page's text as the fixes before it left it; allow one way to name the whole page as the old text, for a page whose order is broken throughout. A line in the block may say that the picture was looked at. Allow lines that record an error of the slide itself (page and Korean note). Choose markers that cannot clash with slide text, and document the syntax in README.md with a short example.
   - SP/decks/fixed/<id>.json, built from the .txt by fix_tools.py and never by hand: the id, the record's PDF sha256, the date, and per page n, the corrected text, its fixes (kind, how, note, old, new) and whether the picture was looked at; also the slide errors. Leave room for a later optional field saying that a page shares its text with a page of another deck (newer and older editions share pages); the pilot need not use it.
   - In the corrected text a formula is TeX: \\( ... \\) inline and \\[ ... \\] on a line of its own. A dollar sign is never math (slides show shell prompts and prices). The slide's line breaks stay.
2. SP/decks/fix_tools.py, with subcommands that print compactly:
   - text <id> <pages>: the raw text of the pages (a range or a list) with a marker line per page and the page's flags from the record (text source, blanks joined), as an agent reads it to correct it.
   - alt <id> <n>: pdftotext's and Ghostscript's text of that page of the PDF in ROB/docs, for a page where the order or the characters are in doubt (temporary files in a scratch folder only).
   - sheet <id> <n> [<n> ...] --out <png>: up to four pages on one 2x2 sheet cut from the sprites, each page at 960x540 with its number in a corner, for one look at the pictures; crop <id> <n> <x0> <y0> <x1> <y1> --out <png>: one region of one page at full sprite resolution, for a formula too small on the sheet.
   - build <id>: parse fixed/<id>.txt, apply the fixes to the raw text of data/<id>.json, stop with a clear message (page, block, reason) on a fix that does not apply, and write fixed/<id>.json.
   - show <id> <n>: the corrected text of a page with its fixes.
3. SP/decks/check_fixed.py [<id> ...] (every fixed deck without ids): the deck exists and the sha256 matches its record (a deck whose PDF changed has stale corrections: fail and say so); every page 1..N has exactly one block; the .json is what build would write now; on every page the TeX delimiters pair up and braces balance inside them; every number of the raw text is still in the corrected text unless a fix of kind number, formula, typo or table touched it (list the ones that went); kinds and hows come from the lists; the Korean notes pass the copy rules (slide text itself is exempt). Last line OK or OK: <counts>; exit non-zero on failure.
4. The site, in decks_site.py:
   - The fold "텍스트 보기" of a page with corrected text shows the corrected text with its formulas typeset by MathJax 3.2.2 (the address the site already uses: ${MATHJAX}), configured for \\( \\) and \\[ \\] only with SVG output, and loaded only on viewers whose text has TeX. MathJax skips <pre> by default: put the corrected text in an element it typesets, with the line breaks kept. Inside that fold, a nested fold "뽑은 그대로의 글과 고친 곳" lists the fixes (old and new, kind, note) and shows the raw text in a <pre>; MathJax leaves the nested fold alone. Pages and decks without corrected text stay exactly as now.
   - The viewer's facts list says in one short Korean line that the text was corrected and how much (pages, fixes).
   - The viewer's own find and SP/site/out/decks/search.json use a plain form of the corrected text where it exists: TeX turned into readable characters (delimiters dropped; Greek letters and common commands such as \\cdot, \\hat, \\frac, \\sqrt and sub- and superscripts reduced to plain characters), so that a search for "τ" or "칼만 이득" finds the page. SP/decks/data/search.json stays what gen_decks.py wrote; the overlay happens when decks_site.py writes the out copy. The alt text of slide pictures and strips uses the same plain form.
   - decks_site.py stops with a message naming the deck when a fixed file is stale (its sha256 differs from the record), the way the kit stops on a PDF it does not know.
5. Tests: test_decks.py checks the fixed decks: check_fixed passes; the out search.json equals data/search.json with the plain corrected text laid over the fixed decks' pages and nothing else; the viewer of a fixed deck carries the corrected text, the nested fold and the MathJax script; a viewer without TeX does not load it. Run test_decks.py and SP/site/test_site.py (last lines ALL CHECKS PASSED).
6. Test on a fixture before you finish. In your scratch folder make a fixed file for est with a block for every page and fixes on three pages (an inline formula, a display formula, a spacing fix and a number fix among them); build it, check it, and render the est viewer and the out search.json into a scratch output folder (give decks_site.py an output-folder option if it has none). Look at that viewer in headless Edge at 1280 and 400 px, light and dark, with the fold of a formula page open (SP/robotics/ch4/page/check_page.js shows how the kit drives headless Edge; copy what you need into scratch): formulas typeset, no MathJax error, the raw fold stays raw, no horizontal scroll. Remove the fixture from SP/decks/fixed if it was ever there. Then the regression check: with fixed/ empty, run decks_site.py into SP/site/out; git status --short -- SP/site/out must show no change. If it shows one, fix the code and run again until it shows none.
7. Records: in README.md a section on corrected text (the format with an example, the tools, the checker, how a deck is corrected, where it shows in the site, the rebuild order); in STATE.md a section "fix:kit" (what was built, what was tested and how, what stage fix:est must know).
`

const clip = (s, n) => { const t = String(s == null ? '' : s); return t.length > n ? t.slice(0, n) + ' [...]' : t }
const listOf = (a, n) => (Array.isArray(a) && a.length) ? a.slice(0, n).map((x) => '  - ' + clip(x, 400)).join('\n') : '  (none)'
const results = {}
const brief = (key) => {
  const r = results[key]
  if (!r) return key + ': no report'
  return key + ':\n' + clip(r.summary, 1800) + '\n open issues:\n' + listOf(r.open_issues, 8) + '\n fixed:\n' + listOf(r.fixed, 6)
}

const EST = () => `
TASK (stage fix:est): correct the text of every page of the deck est and build its corrected file with the kit of stage fix:kit. Write scope: SP/decks/fixed/est.txt and est.json (through fix_tools.py build), a section "fix:est" in SP/decks/STATE.md, and your scratch folder. Everything else is read-only for you: if a tool of the kit is wrong, work around it in your scratch folder and say so in open_issues. PROG = ${prog('fix:est')}.
0. Read the section on corrected text in SP/decks/README.md, the section fix:kit of SP/decks/STATE.md, and what STATE.md says about the text of est (formula lines with letters out of order; blanks joined). From the chapter 8 study set: in R/ch8/notes.md the parts "### 실행 결과와 교안 숫자의 차이" and "### 고쳐 읽을 곳" (differences and errors of this deck already found, with their evidence), and R/ch8/STATE.md where it says how they were checked. The textbook manuscript of the chapter is SP/guide/web/vol3/08-kalman.md (a local cache): read the part a page needs when a slide's wording or formula is in doubt; do not read it whole up front.
1. Work through the deck in chunks of about ten pages. For each chunk: print the raw text (fix_tools.py text est <a>-<b>) and find what is wrong: lines out of order, blanks inside words or missing between them, typos, wrong numbers, formula lines with letters out of order, tables that read wrongly. Look once at the picture of every page with a scrambled formula line, and of a page where a table, figure or photo carries the meaning and the text does not read right: four pages to a sheet (fix_tools.py sheet), a crop only when a formula on the sheet is too small to read. Where the order of the characters is in doubt, compare the other tools (fix_tools.py alt). Write the chunk's blocks into SP/decks/fixed/est.txt (every page gets its "@ n" line), run fix_tools.py build est, read back the pages you fixed (fix_tools.py show), and note the chunk in PROG.
2. What a correction is:
   - The corrected text is the slide's own text made right: its words, its order of ideas, its line breaks. Do not rewrite it into 합니다 style, summarise it or add explanations. The slide's Korean stays as the slide has it, except for a plain typo.
   - A formula becomes TeX (\\( \\) inline, \\[ \\] for a line of its own) with the slide's symbols (τ as \\tau, a hat as \\hat{x}, subscripts as the picture shows). If the slide gives the same formula twice in different forms (for example again in its term box), write each as the slide shows it.
   - A number changes only when it is wrong on the slide's own terms: an arithmetic slip, a typo, a value that contradicts the slide's own formula or table, or the manuscript. A number that differs from a run on this PC only because the runs differ ("실행 결과와 교안 숫자의 차이" in the notes) stays as printed. A number fix says how it was found and carries a note with the check (for example the computation), and it is also recorded as an error of the slide.
   - Text the extraction lost (a label inside a figure) is added only where the picture shows it plainly and the page needs it.
   - Apply the errors of this deck that the chapter 8 notes already found, and say so in the note.
3. When all 74 pages have blocks: run check_fixed.py est (last line OK) and fix what it reports. Then read the corrected text of five pages you did not change (fix_tools.py show), to be sure nothing was missed there.
4. Write the section "fix:est" of SP/decks/STATE.md in Korean (copy rules; run copy_check.py on it): counts (pages, fixes by kind, pages and sheets looked at, crops, alt calls), the errors of the slides with their evidence, what could not be resolved, and the clock times of start and end from PROG.
WHAT THE STAGE BEFORE YOU REPORTED (its own words, not evidence)
${brief('fix:kit')}
`

const PUBLISH = `
PUBLISHING TO THE SITE
- Publishing goes through the MCP server claude-artifacts. Load the schemas with ToolSearch ("select:mcp__claude-artifacts__guide,mcp__claude-artifacts__get_artifact,mcp__claude-artifacts__list_files,mcp__claude-artifacts__publish_files,mcp__claude-artifacts__read_file") and read the server's rules once: guide with topic "pages".
- The site is the artifact with the slug ${SITE_SLUG} (${SITE_URL}). get_artifact gives its live version id (SP/site/STATE.md says which stage published it); list_files gives the served paths: keep every path exactly as listed.
- Publish with publish_files: slug, base_version = the live version id, and files = one entry {as: <served path, for example decks/est/index.html>, path: <the absolute path of that file under SP/site/out>} for index.html and for only the files you add or change. A file you leave out stays as it is (the default mode, patch). Never call publish_files without slug: that creates a second artifact. Never pass title, icon or contract, never use mode "replace", and never use publish_version or edit_version on the site. If get_artifact reports a read value other than owner, pass it as shared_live the way the tool's description says; change nothing about sharing.
- One call takes at most 256 files, 32 MiB a file and 64 MiB in all. If a call is refused with a conflict, do what the refusal says; no other stage publishes while you run.
- Read before you publish: every changed file as a complete diff against its live version. SP/site/out as committed in git is the last published state when SP/site/STATE.md says that out equals the published version (git diff -- self-study/site/out/<path> then shows your change); read_file fetches a served file when you need the live bytes.
- After publishing, fetch three of the files you sent with read_file and compare them with SP/site/out. Record the version id in your STATE sections.
- People outside the learner's organization have been invited to open this artifact. Publish study material only.
- List in open_issues what can only be checked in the real viewer, with what to click and what should happen (the main session checks it there through the learner's browser).
`

const SITE = () => `
TASK (stage fix:site): put the corrected text of est into the site, check it and publish it. Write scope: SP/decks (the outputs of decks_site.py; a section "fix:site" in STATE.md; a fix of the kit's code only if a build or a check shows a defect, with the kit's tests run again), SP/site (out/ through decks_site.py and build_site.py, STATE.md, publish_files.json as decks_site.py writes it), R/published.json (the site version of the pages you send, in the form the earlier stages used), and your scratch folder. Not: the corrections in SP/decks/fixed (report a wrong one in open_issues; a plain slip in est.txt may be fixed and rebuilt, listed in fixed), R/course-index, the guide. PROG = ${prog('fix:site')}.
0. Read the section on corrected text in SP/decks/README.md, the sections fix:kit and fix:est of SP/decks/STATE.md, SP/site/README.md, and the section refs:apply of SP/site/STATE.md (the live version is 33, 1796217860-dcd8; SP/site/out as committed equals it).
1. Rebuild: check_fixed.py, decks_site.py, then SP/site/build_site.py without keys (every page). git status --short -- SP/site/out shows what changed. Expected: the est viewer (decks/est/index.html), decks/search.json, and pages whose slide strips show est pages with a changed alt text. Explain every other change or fix its cause.
2. Tests: test_decks.py and SP/site/test_site.py (ALL CHECKS PASSED).
3. Headless Edge: check_site.js on the main page and the changed pages with --decks=est --strips=sample (SP/site/README.md; an empty scratch folder). Then look yourself at the est viewer at 1280 and 400 px, light and dark, with the text folds of four formula pages open (page 21 among them): formulas typeset, no MathJax error, no raw \\( left, the nested raw fold untouched, no horizontal scroll. Sample check: for eight pages (four with formulas, two with tables, two plain) put the corrected text beside the slide picture (one sheet of four) and say what you saw. Check the main page's slide search: a word or symbol that the raw text had broken now finds its page.
4. Publish the changed files by the procedure below. Read the diff of every changed file before publishing (a viewer is large: read its diff in parts).
5. Records: a section "fix:site" in SP/decks/STATE.md and in SP/site/STATE.md (with the version id), and R/published.json. Return in open_issues what the main session should check in the real viewer (which page of the est viewer, which fold, what a search should find) and what CLAUDE.md and SP/HANDOFF.md should say now.
WHAT THE STAGES BEFORE YOU REPORTED (their own words, not evidence)
${brief('fix:kit')}
${brief('fix:est')}
`

const OUT = {
  type: 'object',
  properties: {
    summary: { type: 'string' },
    files: { type: 'array', items: { type: 'string' } },
    urls: { type: 'array', items: { type: 'string' } },
    checks: {
      type: 'array',
      items: { type: 'object', properties: { name: { type: 'string' }, result: { type: 'string' } }, required: ['name', 'result'] },
    },
    fixed: { type: 'array', items: { type: 'string' } },
    open_issues: { type: 'array', items: { type: 'string' } },
  },
  required: ['summary', 'files', 'open_issues'],
}

// Efforts as told to the learner: the kit and the corrections at max, the build, checks and publish at high.
const EFFORT = { 'fix:kit': 'max', 'fix:est': 'max', 'fix:site': 'high' }
// args.models: a model for single stages without a result, by key (see AUTO_RESUME.md). Never for a finished stage.
const models = (args && args.models && typeof args.models === 'object') ? args.models : {}
const done = []
const failed = []
let stoppedAt = null

function makeOpts(key, title) {
  const opts = { label: key, phase: title, schema: OUT, agentType: 'general-purpose', effort: EFFORT[key] }
  if (typeof models[key] === 'string') opts.model = models[key]
  return opts
}

async function wave(title, stages) {
  if (stoppedAt) return
  phase(title)
  const rs = await parallel(stages.map((s) => () => agent(COMMON + s.prompt + '\nWhen you are done, write "complete" as the last line of your progress file, then return.\n', makeOpts(s.key, title))))
  stages.forEach((s, i) => {
    results[s.key] = rs[i]
    if (rs[i]) { done.push(s.key); log(s.key + ': ' + String(rs[i].summary || '').slice(0, 200)) } else { failed.push(s.key); log(s.key + ': no result') }
  })
  if (failed.length) { stoppedAt = title; log('stopping after ' + title + '; resume this run to continue (AUTO_RESUME.md)') }
}

await wave('Kit', [{ key: 'fix:kit', prompt: KIT }])
await wave('Correct est', [{ key: 'fix:est', prompt: EST() }])
await wave('Site', [{ key: 'fix:site', prompt: PUBLISH + SITE() }])

return {
  run_state: stoppedAt ? 'RUN_STATE_STOPPED' : 'RUN_STATE_COMPLETE',
  stopped_after: stoppedAt,
  done,
  failed,
  results,
}
