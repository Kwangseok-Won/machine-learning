export const meta = {
  name: 'toc-fix',
  description: 'Contents links of the site pages land one section early on the first click (team page: 8일차 stops at the end of 7일차): find the cause in headless Edge, have it checked independently, then fix the sources, rebuild, check and publish (the last stage waits until the run decks-fix has ended)',
  whenToUse: 'Resume with the args of toc-fix.args.json and resumeFromRunId; the last stage runs only when args.apply is true, after the run decks-fix has ended (AUTO_RESUME.md, section "The run toc-fix")',
  phases: [
    { title: 'Diagnose' },
    { title: 'Verify' },
    { title: 'Apply and publish' },
  ],
}

// Written 2026-12-02 at about 23:40 by the main session, while the run decks-fix (fix:kit) was working.
// - toc:diagnose and toc:verify write only into their scratch folders, so they run beside decks-fix.
// - toc:apply edits sources, rebuilds pages and publishes the site: it runs only when args.apply is true, which the
//   main session sets after decks-fix is DONE. apply is in no prompt, so the two finished calls come from the cache.
// - No retries and no records that stand in for calls. A stage that was cut off continues from its progress file.

const SP = 'C:/opt/sesac/machine-learning-self-study/self-study'
const R = SP + '/robotics'
const PY = 'C:/opt/sesac/machine-learning/.venv/Scripts/python.exe'
const RUFF = 'C:/opt/sesac/machine-learning/.venv/Scripts/ruff.exe'
const SCRATCH = 'C:/Users/user/AppData/Local/Temp/claude/eb51a92f45bdad13/89e07bf3-e3c7-4612-aa56-4f2c2ba39594/scratchpad'
const WORK = SCRATCH + '/toc-fix'
const REPORT = WORK + '/toc-diagnose/report.md'
const REPORT2 = WORK + '/toc-verify/report.md'
const PROG_DIR = SP + '/workflow/progress'
const SITE_SLUG = '6bb4fdba-0d78-4ee1-a976-0da73773178a'
const SITE_URL = 'https://claude.ai/code/artifact/' + SITE_SLUG

const prog = (key) => PROG_DIR + '/' + key.replace(/:/g, '-') + '.md'

const COMMON = `
CONTEXT (you have no other context; CLAUDE.md is injected and stays in force)
- The learner is an adult Korean student in the SeSAC robotics bootcamp. Learner-facing text is Korean in the polite 합니다 style with the copy rules of CLAUDE.md; code is English.
- The study pages live in one artifact, the site "로봇 수업 자습서" (${SITE_URL}); SP/site/out is the built site (one folder per page). In the claude.ai viewer a page runs in a cross-origin frame. In the learner's Edge (window 800x600) that frame was about 776 px wide and 440 px high, so the pages show their narrow layout: up to 980 px the contents list is a sticky bar at the top, a <details id="toc-details"> that closes after a click on an entry. A phone shows the same layout; wider screens show the list as a rail.
- What was seen in the real viewer (main session, Edge, 2026-12-02): on the team page, after a fresh load, opening 목차 and clicking "8일차" stopped at the end of 7일차 (its 산출물 목록 and 스스로 확인), with the 8일차 heading below the visible part. Earlier the same evening "7일차" stopped at the end of 6일차, twice; a second try reached the heading, and 8일차 and 9일차 were right after 7일차 had been visited. On the chapter 11 page, clicking "12차시" left about 300 px of the end of 11차시 above the 12차시 heading. The learner named the team case at about 22:50 as the thing to fix.
- Leads the main session saw in the code (leads, not conclusions): the team page sets html{scroll-behavior:smooth} (R/team/page/style.css); its contents links are plain #id anchors whose click handler closes the details on narrow screens (R/team/page/page.js, buildToc); h2 has scroll-margin-top:70px. The pages carry many lazy images without width or height attributes: team 180 of 180 (9 figures such as img/scene_v0.png, the rest deck strip thumbnails with sprite classes such as "tw8 th2 tc0 tr0"), ch4 to ch9 all of theirs, ch10 71 of 76, ch11 48 of 57. SP/site/nav.py already jumps again after late layout changes when a page is opened at #anchor (its function land), but not for clicks inside a page. The contents list with smooth scrolling is on day2, ch4 to ch12, team, depth, wiki and materials.

THIS RUN
- Until the run decks-fix has ended, its stages own SP/decks, SP/site (build_site.py, test_site.py, nav.py, out/, STATE.md, publish_files.json), R/published.json and every publish. The stages toc:diagnose and toc:verify run beside it and write only into their scratch folders; toc:apply starts only after it has ended. Never run git commands that change anything (status and diff are fine): the main session commits.

FOLDERS AND TOOLS
- SP = ${SP}, R = ${R}. PY = ${PY}. Node 24 and headless Edge are installed: SP/site/check_site.js and R/ch4/page/check_page.js show how the kit drives headless Edge through the DevTools protocol (copy what you need into your scratch folder). Lint Python you change with ${RUFF} check <file>. Set PYTHONIOENCODING=utf-8 and PYTHONDONTWRITEBYTECODE=1.
- Your scratch folder is ${WORK}/<your stage key with ":" written as "-">. Copy the pages you test from SP/site/out into it first, with the files they load (the page folder, ../decks thumbnails it uses, ../index.html if a link needs it): decks-fix may rewrite files of SP/site/out while you work, so work on your snapshot. Serve the snapshot with a small local http server bound to 127.0.0.1 (file:// changes how lazy images and fonts behave). Web fonts and MathJax come from the internet, as in the viewer.
- Never open anything under C:/opt/sesac2026/members or C:/opt/sesac/exercise/members, and never list C:/opt/sesac2026. Do not use the browser tools (mcp__claude-in-chrome): the browser is the learner's, and only the main session uses it.

WORKING UNDER THE USAGE LIMIT
- A usage limit can stop you at any moment; your stage then starts again from the top with this same prompt. Your progress file PROG (path in your task) is where you continue from: read it first if it exists. If it says that the stage is complete, check the files its last entry names and return your report at once. Otherwise create it in your first minutes and append one line after every step: what is done, which files, what is next. Take clock times from the date command.
- Token thrift: never print large files (a page is hundreds of KB: grep it or read parts); save measurements to files and print summaries; do not redo work that is saved; look at screenshots at the size you need.
`

const DIAGNOSE = `
TASK (stage toc:diagnose): find out why a click on a contents link lands early, on which pages and at which sizes, and prove a fix on scratch copies. Write scope: your scratch folder only: the report REPORT = ${REPORT}, your scripts, measurements and patch files. PROG = ${prog('toc:diagnose')}.
1. Read the code that takes part: R/team/page/page.js, style.css and page.template.html; the sources that write the contents list of the other pages (find out from SP/site/out which template or build writes toc-details for day2, ch4 to ch12, depth, wiki and materials); the scripts SP/site/nav.py adds to every page (land, the router); SP/decks/decks_site.py, strip_html and the CSS of the strip thumbnails (is the thumbnail's box reserved before the picture loads?); and how SP/site/build_site.py copies and post-processes pages.
2. Reproduce in headless Edge on your snapshot. Three sizes: 776x440 (the viewer frame in the learner's Edge), 400x800 (a phone) and 1280x800 (desktop, the rail). For each page with a contents list (team and ch11 first; then day2, ch4 to ch12, depth, wiki, materials): load it fresh, wait until it is idle the way a reader would (fonts and MathJax done, a few seconds), open the list as a reader does (its summary, on narrow sizes), and click an entry with real input events (DevTools Input.dispatchMouseEvent at the link's centre, never element.click()). Use one fresh load per entry for the first click, and say if you sample entries on the long pages (every entry on team and ch11). Measure where the target heading is once the scroll has settled: its top against the bottom of the sticky bar, compared with the intended place (scroll-margin-top). During the scroll record the layout shifts (PerformanceObserver "layout-shift" with their sources), the images that load (which, their box before and after), the fonts that load, the details' open state and the scroll position over time. Then click the same entry again and measure.
3. Find the cause or causes, with numbers: which shifts move the target, by how much, from which elements, and why a second click lands right. Then try fixes on the snapshot and measure each: (a) a reserved box for every lazy image before it loads (width and height attributes from the file, or a CSS aspect-ratio or fixed size where the sprite classes set the box); (b) for contents links, an instant jump instead of the smooth scroll, with a correction after late layout changes the way nav.py's land does; (c) both; (d) whatever the measurements point to. A fix passes when every entry you tested lands within 4 px of its intended place on the first click at all three sizes, and the contents list still works: the current entry is marked, the bar names the current section, the list closes after a click on narrow sizes, Enter on a focused link works, and the browser's back button returns to the earlier place as before. Prefer the fix at the source of the problem (a reserved image box) over a correction afterwards; keep a correction only if measurements show it is still needed.
4. Write the fix as patch files against the current sources (the generator that writes the img tags, the strip generator, the page scripts or nav.py, whichever the cause needs), and list the source files, the pages to rebuild and the SP/site/out files that will change. Change no file outside your scratch folder.
5. Write REPORT: what you reproduced, the cause with its evidence (a table of the first and second clicks per page and size before the fix; the layout-shift sources), the measurements for each fix you tried, the patch files, what headless Edge could not imitate (the viewer's frame, a real phone), and what to check in the real viewer afterwards. Return its findings in summary and its path in files.
`

const clip = (s, n) => { const t = String(s == null ? '' : s); return t.length > n ? t.slice(0, n) + ' [...]' : t }
const listOf = (a, n) => (Array.isArray(a) && a.length) ? a.slice(0, n).map((x) => '  - ' + clip(x, 400)).join('\n') : '  (none)'
const results = {}
const brief = (key) => {
  const r = results[key]
  if (!r) return key + ': no report'
  return key + ':\n' + clip(r.summary, 1800) + '\n open issues:\n' + listOf(r.open_issues, 8) + '\n fixed:\n' + listOf(r.fixed, 6)
}

const VERIFY = () => `
TASK (stage toc:verify): check independently what stage toc:diagnose found and proposes, and correct it. You did not do that work: take its cause and its fix as unproven until your own measurements show them. Write scope: your scratch folder only: the report REPORT2 = ${REPORT2}, your scripts, measurements and corrected patch files. PROG = ${prog('toc:verify')}.
1. Read REPORT (${REPORT}) and its patch files. Make your own snapshot of the pages and write your own measurement script; read the diagnose stage's script only after yours has run, to compare.
2. Reproduce the early landing without the fix (team "8일차" at 776x440 on the first click after a fresh load; ch11 "12차시"). Then measure with the proposed fix applied to your snapshot: every page with a contents list, its entries (every entry on team and ch11), the three sizes 776x440, 400x800 and 1280x800, first and second click.
3. Try to break the fix: slow images and fonts (DevTools Network.emulateNetworkConditions), a click before the fonts have loaded, two entries clicked quickly one after the other, the back button, the dark theme (prefers-color-scheme), a page opened at #anchor (nav.py's land must still work), a link inside the text to an anchor of the same page, and a page whose formulas MathJax typesets. Compare screenshots before and after the fix of a deck strip and of a figure at 1280 and 400 px: the page at rest must look the same, apart from space now reserved.
4. Read the patches line by line for side effects: every page that includes the changed code, the site build (SP/site/build_site.py and nav.py), the pages' own builds and tests and SP/site/test_site.py (which checks will need changing), and the copy and link rules the builds enforce.
5. Write REPORT2: what your numbers confirm, what was wrong or missing in the diagnosis or the patches, the corrected patch files, the final list of source files to change and pages to rebuild, and the checks the apply stage must run. Return the verdict in summary.
WHAT THE STAGE BEFORE YOU REPORTED (its own words, not evidence)
${brief('toc:diagnose')}
`

const PUBLISH = `
PUBLISHING TO THE SITE
- Publishing goes through the MCP server claude-artifacts. Load the schemas with ToolSearch ("select:mcp__claude-artifacts__guide,mcp__claude-artifacts__get_artifact,mcp__claude-artifacts__list_files,mcp__claude-artifacts__publish_files,mcp__claude-artifacts__read_file") and read the server's rules once: guide with topic "pages".
- The site is the artifact with the slug ${SITE_SLUG} (${SITE_URL}). get_artifact gives its live version id (SP/site/STATE.md says which stage published it); list_files gives the served paths: keep every path exactly as listed.
- Publish with publish_files: slug, base_version = the live version id, and files = one entry {as: <served path, for example team/index.html>, path: <the absolute path of that file under SP/site/out>} for index.html and for only the files you add or change. A file you leave out stays as it is (the default mode, patch). Never call publish_files without slug: that creates a second artifact. Never pass title, icon or contract, never use mode "replace", and never use publish_version or edit_version on the site. If get_artifact reports a read value other than owner, pass it as shared_live the way the tool's description says; change nothing about sharing.
- One call takes at most 256 files, 32 MiB a file and 64 MiB in all; a larger update goes in several calls, each with the version id the call before returned. If a call is refused with a conflict, do what the refusal says; no other stage publishes while you run.
- Read before you publish: every changed file as a complete diff against its live version. SP/site/out as committed in git is the last published state when SP/site/STATE.md says that out equals the published version (git diff -- self-study/site/out/<path> then shows your change); read_file fetches a served file when you need the live bytes.
- After publishing, fetch three of the files you sent with read_file and compare them with SP/site/out. Record the version id in your STATE sections.
- People outside the learner's organization have been invited to open this artifact. Publish study material only.
- List in open_issues what can only be checked in the real viewer, with what to click and what should happen (the main session checks it there through the learner's browser).
`

const APPLY = () => `
TASK (stage toc:apply): apply the verified fix to the sources, rebuild, check and publish. The main session starts this stage after the run decks-fix has ended: no other stage is running, and the site kit is yours for this stage. Write scope: the source files REPORT2 lists (page templates and scripts, page builds, SP/decks/decks_site.py, SP/site/build_site.py or nav.py, as it says), the pages' outputs through their builds, the pages' own tests where a check must change, SP/site (out/ through build_site.py, test_site.py where a check must change, STATE.md, REVIEW.md: the item on the contents list in section 5), a section "toc:apply" in the STATE.md of each page set you rebuild, R/published.json, and your scratch folder. Not: SP/decks/fixed, R/team/repo, the learner's project, the guide. PROG = ${prog('toc:apply')}.
0. Read REPORT2 (${REPORT2}) and REPORT (${REPORT}); the newest sections of SP/site/STATE.md and SP/decks/STATE.md (the live version after decks-fix and whether SP/site/out equals it); SP/site/README.md; and the STATE.md of each page set you touch (how it is built and checked). If the run decks-fix has not ended (SP/workflow/decks-fix.state.json and the result of its last launch), stop and say so.
1. Apply the corrected patches of REPORT2 to the sources. Rebuild each changed page with its own build and run its own tests (CLAUDE.md and each STATE.md give the commands). Then SP/site/build_site.py for those keys (all pages if a shared file changed), test_site.py, and check_site.js on the changed pages and the main page with --strips=sample.
2. Measure again on the built SP/site/out pages with the verify stage's script (copy it): every contents entry of every changed page, the three sizes, first click within 4 px. Look at a strip and a figure in screenshots at 1280 and 400 px, light and dark.
3. Publish the changed files by the procedure below (read every changed file's diff first; several calls if needed).
4. Records: the STATE sections, SP/site/STATE.md with the version id, SP/site/REVIEW.md (mark the item fixed, with the version), R/published.json. Return in open_issues what the main session should check in the real viewer (team page: a fresh load, 목차, 8일차 lands on its heading; ch11: 12차시; a page with formulas) and what CLAUDE.md and SP/HANDOFF.md should say now.
WHAT THE STAGES BEFORE YOU REPORTED (their own words, not evidence)
${brief('toc:diagnose')}
${brief('toc:verify')}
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

// Efforts: finding and checking the cause at max; the last stage applies, rebuilds and publishes.
const EFFORT = { 'toc:diagnose': 'max', 'toc:verify': 'max', 'toc:apply': 'high' }
// args.models: a model for single stages without a result, by key (see AUTO_RESUME.md). Never for a finished stage.
const models = (args && args.models && typeof args.models === 'object') ? args.models : {}
const apply = !!(args && args.apply === true)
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

await wave('Diagnose', [{ key: 'toc:diagnose', prompt: DIAGNOSE }])
await wave('Verify', [{ key: 'toc:verify', prompt: VERIFY() }])

let held = null
if (!stoppedAt && !apply) {
  held = 'Apply and publish'
  log('held before Apply and publish: set "apply": true in toc-fix.args.json after decks-fix is DONE, then resume')
}
if (!held) await wave('Apply and publish', [{ key: 'toc:apply', prompt: PUBLISH + APPLY() }])

return {
  run_state: stoppedAt ? 'RUN_STATE_STOPPED' : (held ? 'RUN_STATE_HELD' : 'RUN_STATE_COMPLETE'),
  stopped_after: stoppedAt,
  held_before: held,
  done,
  failed,
  results,
}
