export const meta = {
  name: 'p57-fig',
  description: 'Put the figure of path2 page 57 (height along the line from start to goal, session 18, section 13.3) on the chapter 13 page as a seventh figure pair with an r3f view beside it, with an independent reference and an adversarial check',
  whenToUse: 'Resume with the args of p57-fig.args.json and resumeFromRunId (AUTO_RESUME.md, section "The run p57-fig").',
  phases: [
    { title: 'Prepare' },
    { title: 'Check' },
  ],
}

// Written 2026-12-08 at about 19:30 by the main session, for the learner's message of about 19:15.
// - Wave 1 (two stages, disjoint write scopes): p57:build owns R/ch13 (figures, notes, page, STATE.md) and SP/fig3d;
//   p57:ref writes only its scratch folder (an independent reference: the class function and the slide's own figure).
// - Wave 2: p57:check (adversarial check of the build against the reference; it then owns what p57:build owned).
// - The site (SITE/out, the site kit, published.json, the publish) stays with the main session: it is publishing
//   site version 41 (a nav.py fix) while this run works, and joins and publishes this figure after the run.
// - No retries and no records that stand in for calls. A stage that was cut off continues from its progress file.

const SP = 'C:/opt/sesac/machine-learning-self-study/self-study'
const SITE = SP + '/site'
const R = SP + '/robotics'
const CH = R + '/ch13'
const FIG = SP + '/fig3d'
const DECKS = SP + '/decks'
const PY = 'C:/opt/sesac/machine-learning/.venv/Scripts/python.exe'
const SCRATCH = 'C:/Users/user/AppData/Local/Temp/claude/eb51a92f45bdad13/89e07bf3-e3c7-4612-aa56-4f2c2ba39594/scratchpad'
const W = SCRATCH + '/p57-fig'
const RENV = SCRATCH + '/rob-env/.venv/Scripts/python.exe'
const PYD = SCRATCH + '/decks-venv/Scripts/python.exe'
const GS = 'C:/Program Files/gs/gs10.08.0/bin/gswin64c.exe'
const COURSE = 'C:/opt/sesac/robotics'
const PDF5 = COURSE + '/docs/추정과제어 경로 설계 및 mujoco 보충.pdf'
const PROG_DIR = SP + '/workflow/progress/p57-fig'

const prog = (key) => PROG_DIR + '/' + key.replace(/:/g, '-') + '.md'
const scr = (key) => W + '/' + key.replace(/:/g, '-')
const clip = (s, n) => { const t = String(s == null ? '' : s); return t.length > n ? t.slice(0, n) + ' [cut here; the whole text is in the stage\'s progress file]' : t }
const brief = (key, fields) => {
  const r = results[key]
  if (!r) return key + ': no report'
  return key + ': ' + clip(r.summary, 4000) + fields.map((f) => (r[f] === undefined ? '' : '\n ' + f + ':\n' + clip(JSON.stringify(r[f], null, 1), 9000))).join('')
}

const WORDS = `THE LEARNER'S WORDS (2026-12-08, between 19:14 and 19:20, verbatim)
"\`C:\\opt\\sesac\\robotics\\docs\\추정과제어 경로 설계 및 mujoco 보충.pdf\` 페이지 57

* 18차시
   * 13.3 언덕을 굴러 내려가는 공: 퍼텐셜 필드
   * 예제 examples\\vol3\\13-path-planning\\퍼텐셜.py, b08_potential.py


에 삽입된 figure에 대해서도 react-three-fiber 표현을 나란히 배치해 둘 것"
Earlier the same day (13:00, the request that made the six pairs): "joint space 및 potential field와 같은 figure 중에서 3차원으로도 표현할 여지가 있는 것은, r3f로 하나 더 생성해서 나란히 배치해 두었으면 좋겠다. 평면 그래프만 보면서 파악하기 힘듦".
And for the deck path2 itself (12:20): "곧이곧대로 스크린샷한 것을 삽입하지 말고 PDFium, pdftotext, Ghostscript 조합으로 내용 정확성을 보장하면서 비용이 낮은 방법으로 내용(텍스트)을 넣을 것".`

const COMMON = `
CONTEXT (you have no other context; CLAUDE.md is injected and stays in force)
- The learner is an adult Korean student of the SeSAC bootcamp "로봇을 움직이는 AI 개발자". Their study site "로봇 수업 자습서" is built from SP/site. Its chapter 13 page (경로 계획, sessions 16 to 20, built from CH/notes.md by CH/page/build.py) puts six plane figures beside six 3D views made with React Three Fiber (r3f) by the kit FIG (FIG/fig3d.js, no build step, createElement only, libraries from cdn.jsdelivr.net through one import map; FIG/README.md has the rules). The data and the plane pictures come from CH/figures/gen_figures.py, which runs the class code of COURSE/src/13-path-planning from a scratch copy. CH/STATE.md, section "fig", says what was run and how the numbers compare with the slides.
- PDF5 = ${PDF5} is the day-4 supplement deck of chapter 13, in the site as the text-only deck path2 (no slide pictures anywhere: the learner's rule). Its text is DECKS/data/path2.json (pages[n-1].text) with corrections in DECKS/fixed/path2.json.
${WORDS}
- What the main session saw (read it; do not trust it blindly): page 57 of PDF5 is the slide "13.3 언덕을 굴러 내려가는 공: 퍼텐셜 필드". Its left half is one inserted figure: title "시작에서 목표까지 곧은 줄 위의 높이: 벽 앞에 웅덩이", x axis "x (m), y = 1m 줄을 따라" from -0.5 to 3.5, y axis "높이 U" from 0 to 4, one teal curve that comes in at the top near x = 0.17, falls to a red dot "국소 최소점 (1.702, 1.0) 높이 0.907" at x = 1.70, shoots up at a dark grey band "← 안쪽 벽" (x = 1.9 to 2.0), comes down on the other side to a gold star "목표: 높이 0" at x = 3 and rises a little to x = 3.5. The text beside it (그림 읽기): "16차시 ㄷ자 장면에서 시작 (0, 1)과 목표 (3, 1)을 잇는 줄 위의 높이. 안쪽 벽 앞 (1.70, 1.0)에 우묵한 곳이 있다. 공이 여기 빠질까? 식과 코드를 본 뒤 '공이 우묵한 곳에 빠졌다' 장에서 확인한다". No script of the course repository draws this figure (git grep for "곧은 줄" and "웅덩이" finds nothing); the instructor drew it from the class function 퍼텐셜() of 퍼텐셜.py along y = 1, so the page can draw it again from that function.
- What the page has now: the pair "potential" (session 18, deck pages 57, 58, 61, 62, 65) is the contour map of U(x, y) over the whole room with the two paths (2D) and U as a surface (3D, the wall term cut at 3). It is a different picture from page 57's figure: page 57's figure is a one-dimensional cut (a profile) along the line y = 1. So the main session's reading of the request: a seventh figure pair, key "potcut", in section "### 13.3 언덕을 굴러 내려가는 공: 퍼텐셜 필드" of CH/notes.md right after the paragraph that cites 교안 57쪽 (before the formula of page 58): the plane figure is page 57's figure drawn again from the class code (never a crop or a screenshot of the slide), and the 3D view beside it shows the same cut in its place on the surface U(x, y). The existing pair potential stays as it is.

FOLDERS AND TOOLS
- SP = ${SP}; SITE = ${SITE}; R = ${R}; CH = ${CH}; FIG = ${FIG}; DECKS = ${DECKS}. COURSE = ${COURSE} (the course repository, read-only: never write there, never run its scripts in place; it has uncommitted edits by the learner, which you never use).
- The class code is the committed version: git -c core.quotepath=false -C ${COURSE} show HEAD:src/13-path-planning/<file> into your scratch folder (some names are Korean). HEAD is 2e48d11 (2026-12-08 17:21); the six pairs were made from 9617b9d, and between the two only lab20a_margin.py and lab20b_kp.py changed in that folder (check this for the files you use and record it).
- W = ${W} is scratch: use your own subfolder W/<your stage key with ":" written as "-">.
- PY = ${PY} (Python 3.14.10, numpy 2.5.4, matplotlib 3.11.2; no MuJoCo). RENV = ${RENV} (Python 3.14.10, mujoco 4.0.1, numpy 2.5.5, scipy 1.18.1, matplotlib 3.11.2: the environment gen_figures.py was run with). PYD = ${PYD} (pypdfium2 and Pillow). GS = ${GS}. pdftotext is on PATH. Node 24 and Microsoft Edge (headless) are installed; headless Edge draws WebGL only with --use-angle=swiftshader --enable-unsafe-swiftshader and without --disable-gpu (FIG/check/check_fig3d.js does this). Run Python with PYTHONIOENCODING=utf-8 PYTHONDONTWRITEBYTECODE=1 and -X utf8, MPLBACKEND=Agg when it plots. A patch script with backslashes goes into a file written with the Write tool, not a heredoc.
- Never open, list or search C:/opt/sesac2026/members or C:/opt/sesac/exercise/members (other students' files); never list C:/opt/sesac2026 as a whole.
- Lint a Python file you change with C:/opt/sesac/machine-learning/.venv/Scripts/ruff.exe check <file>; only E501 (long lines) may stay, as in the other study scripts, and no new rule may fail.
- Never touch SITE (the site kit and SITE/out), the course index, published.json files or anything else outside your write scope; never publish; never commit. The main session does the site and the publish after this run.

STYLE OF THE LEARNER-FACING KOREAN (notes, captions, scene labels, STATE.md, README.md)
Polite 합니다 style in short sentences. No em or en dashes, no emoji, no exclamation marks, no "A가 아니라 B" construction. The English term in parentheses at its first use, for example 단면(cross-section). Words of a slide are quoted as they are. Source code is English (identifiers, comments, docstrings, printed strings); the Korean names of the class code stay as they are where the code is quoted or imported.

WORKING UNDER THE USAGE LIMIT
- A usage limit can stop you at any moment; your stage then starts again from the top with this same prompt. PROG (path in your task) is where you continue from: read it first if it exists. If it says that the stage is complete, return your report at once from what it holds. Write PROG as you go: what is done, what files you changed, the numbers you found, what is next.
- A file that the Write tool refuses under a rule for subagents against report files: do not work around the refusal; put what it would hold into your report.
- Token thrift: read each source once, save the output of scripts to files and print summaries, do not redo saved work, look at pictures only where text cannot settle a question.
`

// ---------------------------------------------------------------- wave 1

const BUILD = () => `
TASK (stage p57:build): make the seventh figure pair "potcut" of the chapter 13 page: page 57's figure drawn again from the class code, and an r3f view beside it that shows the same cut on the surface. PROG = ${prog('p57:build')}. Scratch: ${scr('p57:build')}. Write scope: CH/figures (gen_figures.py, data/potcut.json, img/potcut.png), CH/notes.md, CH/page (build.py, test_page.js, content/, the built ch13.html, data/, img/, fig3d.js copy, publish_files.json), CH/STATE.md (a new section "p57"), FIG (fig3d.js, demo.html, test_fig3d.js, check/check_fig3d.js, README.md). The six existing views and pictures must not change (their data and PNG files stay byte for byte; check with sha256 before and after).
1. Read: CH/STATE.md (all), FIG/README.md, FIG/fig3d.js (all; the view "potential" closely, and how a view is registered, mounted, themed, labelled and tested), CH/figures/gen_figures.py (all; make_potential closely), CH/page/build.py, CH/page/test_page.js, CH/notes.md section "## 18차시" up to "### 13.3 우묵한 곳이 없는 높이: 거리장" and section "### 3차원 그림" near the top, FIG/test_fig3d.js and FIG/check/check_fig3d.js (how a view is checked). The class files 퍼텐셜.py, 디귿장면.py, b08_potential.py, 점로봇.py from HEAD into scratch. path2 pages 56 to 62 (text). Look once at page 57 itself: render it with GS (-r150, -dFirstPage=57 -dLastPage=57) into scratch and look at the picture; that is the figure to draw again.
2. Data (gen_figures.py, a new maker make_potcut registered in ALL_VIEWS and MAKERS; English code; the numbers from the class functions imported from the scratch copy, never re-implemented): the profile U(x, 1) on a fine x grid over [-0.5, 3.5] (fine enough that the dip and the wall's sides look right; say the step), the wall band on that line (where 벽까지 is 0), the local minimum on the line (find it on the fine grid and check it against b08_potential.py's printed 1.702 and 0.90745), the goal height, the start (0, 1) and its height (4.5: above the slide's axis top of 4, so the slide does not show it), and what the 3D view needs: the surface U(x, y) over the room (the grid and the clipping convention of potential, or a better one you justify; the 3D side view must show the same curve in the same window as the 2D picture, x from -0.5 to 3.5 and U from 0 to 4), profiles for other cut lines y = c over a range of c (precomputed from 퍼텐셜(), for a slider; quantize, keep potcut.json under about 150 KB), the cross profile U(1.702, y) through the minimum (the dip is a minimum across the line too: the eight points 1 cm around it are all higher, as b08 prints), and b08's roll (the class loop's positions; check how far it ever leaves y = 1 and say so). Record in the JSON where every number comes from, like the other data files do.
3. The plane picture CH/figures/img/potcut.png: page 57's figure drawn again by gen_figures.py in the style of the slide and of the other pictures (style_axes, save, DPI): the same title, axis labels, limits, wall band with "← 안쪽 벽", red dot with "국소 최소점 (1.702, 1.0) / 높이 0.907", gold star with "목표: 높이 0". You may add a small mark for the start at the top edge (its height 4.5 is off the axis) if it helps the reader tie the picture to the 3D view; record any difference from the slide in STATE.md and in the caption. The numbers on it come from the data, not typed in.
4. The 3D view "potcut" in FIG/fig3d.js, with the kit's common features (drag to rotate, wheel after a click, reset "처음 시점", keyboard access, scene labels in Korean, light and dark theme, reduced motion, the fallback paragraph, aria labels). What it must make plain, because the learner finds the plane graph alone hard to read:
   a. The surface U(x, y) of the ㄷ room, and on it the vertical plane (curtain) through the cut line y = 1 from x = -0.5 to 3.5, with the profile drawn where the curtain meets the surface: the very curve of the plane picture, with the same marks (wall band, red minimum, gold goal, and the start).
   b. A control that turns the camera to face the curtain (x to the right, U up, the window of the plane picture), so that the 3D view becomes the plane picture, and back. Say in the view's help line what it does.
   c. The cross cut through the minimum, x = 1.702 (a second curtain, on demand): the profile across the line also has its lowest point there. That is what the one-dimensional picture cannot show, and why the ball cannot leave the dip sideways.
   d. A slider for the cut line y = c: the curtain moves and the profile changes (data from step 2). Mark c = 1 as the slide's line.
   e. If it stays clear: b08's ball rolling along the line into the dip (play, pause, a time slider), as the slide's question "공이 여기 빠질까?" asks.
   Keep the view as light as the others (one surface mesh, lines, a few meshes); no new library. Follow the kit's patterns for state, props and tests. If one of a to e turns out to confuse more than it shows, leave it out and say why.
5. The page: a paragraph "**그림 쌍: potcut.** ..." in CH/notes.md right after the paragraph that cites 교안 57쪽 in section 13.3 (the caption under the pair: what the plane picture is, that it was drawn again from the class function 퍼텐셜() along y = 1 after 교안 57쪽, what the 3D view adds, how to use the controls); one or two sentences before it if the reader needs them to read the picture; FIG_PAIRS in CH/page/build.py (alt of the plane picture, its caption, the fallback text of the 3D place); the list or count of views in CH/notes.md "### 3차원 그림" and in CH/page/content/ if they name them; the count in CH/page/test_page.js. Facts on the page come from the class run and the slide only.
6. Tests and builds: FIG/test_fig3d.js covers potcut's data (shapes, ranges, the minimum against the class print, the profile at y = 1 equal to the curve of the picture's data); FIG/demo.html shows the seventh pair; run FIG/test_fig3d.js, then gen_figures.py (RENV; once with --views potcut, and once with all views to show that the other six outputs are byte for byte the same; say the times), then CH/page: PY -X utf8 build.py (last line starts with OK), node test_page.js, node ../../../fig3d/check/check_fig3d.js . ch13.html <empty scratch folder> --page (all views, 1280 and 400 px, light and dark; extend the checker so it exercises potcut's controls: the face-on control, the cross cut, the slider, the roll), and node FIG/check/check_fig3d.js on demo.html. Look at screenshots of potcut in both themes and both widths (a few, on sheets) and fix what reads badly: overlapping labels, a curtain that hides the curve, a face-on view that does not match the plane picture.
7. Records: CH/STATE.md, new section "## p57 (2026-12-08, 실행 p57-fig의 단계 p57:build)": the learner's words, what was made, what was run (commits, environments, times), the numbers and their sources, every difference from the slide's figure, what was left out and why, the sizes. FIG/README.md: the seventh row and anything a page must know. Grep SP (read only outside your scope) for other places that count or list the six views ("그림 여섯", "3차원 그림 여섯", "six 3D", "six figure", "6 figure") and list them in notes_for_main; do not edit them.
Return: summary; changed {new: [...], changed: [...]}; figures [{name, session, deck_pages, data, img, size_kb, checked}]; numbers (the profile's minimum, heights, wall band, roll's max |y - 1|, the clipping); tests [{name, result}]; issues; notes_for_main.
`

const REF = () => `
TASK (stage p57:ref): an independent reference for the figure of page 57, made without looking at anything p57:build writes (it works at the same time; do not read CH/figures/data/potcut.json, CH/figures/img/potcut.png, FIG or CH/notes.md). PROG = ${prog('p57:ref')}. Scratch and write scope: ${scr('p57:ref')} only.
1. The class code: 퍼텐셜.py, 디귿장면.py, b08_potential.py, 점로봇.py and what they import, from HEAD (2e48d11) into scratch; also from 9617b9d, and say whether each file is the same at both commits. Read them.
2. Compute with the class functions (import the scratch copy; PY is enough unless an import needs more): the walls of the ㄷ scene and whether the scene is mirror symmetric about y = 1 (then the downhill force has no y part on that line); U(x, 1) for x in [-0.5, 3.5] every 0.001 m; where it is above 4 (the slide's top), where the line is inside a wall, the local minima on the line with their heights (fine search; compare with b08's printed 1.702, 0.90745 and 0.90750), the goal's height; b08's loop run as it is, with the largest |y - 1| along the roll and where it stops; the cross profile U(x*, y) through the minimum x* with its lowest point; for cut lines y = c, c from -0.5 to 2.5 every 0.05, whether the profile has a local minimum before the inner wall and its place and height (a table); the gradient and the eight-neighbour check at the minimum.
3. The slide's own figure: find out with PYD (pypdfium2 page objects) whether the figure on page 57 is an embedded raster image or vector drawing; extract it (the raster as it is, or the paths) into scratch. Digitize the teal curve: map pixels to (x, U) with the axis frame and the tick marks (find them in the image; tick labels -0.5 to 3.5 and 0 to 4), then compare the digitized curve with your U(x, 1): the largest difference in U where the curve is inside the window, the place of the red dot and of the star, the wall band's edges. Say plainly whether the slide's figure is U(x, 1) of the class function, and what differs (also the curve's line width as an error bound).
4. Write ${scr('p57:ref')}/reference.json (every number above, with how it was made) and ${scr('p57:ref')}/overlay.png (the digitized slide curve over your computed one, both labelled). Look at the overlay once.
Return: summary; numbers (all of step 2 and 3 in short); files; issues; notes_for_main.
`

// ---------------------------------------------------------------- wave 2

const CHECK = () => `
TASK (stage p57:check): check adversarially what p57:build made, against the independent reference of p57:ref, then fix what is wrong. PROG = ${prog('p57:check')}. Scratch: ${scr('p57:check')}. Write scope after p57:build: the same as p57:build's (CH/figures, CH/notes.md, CH/page, CH/STATE.md, FIG), plus your scratch. The six existing views and pictures must not change.
What the two stages reported (their progress files ${prog('p57:build')} and ${prog('p57:ref')} have more):
${brief('p57:build', ['changed', 'figures', 'numbers', 'tests', 'issues', 'notes_for_main'])}
${brief('p57:ref', ['numbers', 'files', 'issues', 'notes_for_main'])}
Assume the build has mistakes and look for them:
1. Numbers: every number in potcut.json, on the plane picture, in the captions, in the notes paragraph and in the scene labels against ${scr('p57:ref')}/reference.json and the class print. The profile at y = 1 in the data against the reference at the same x; the minimum, the wall band, the goal, the start height; the cross profile; the slider's profiles at a few c (recompute them yourself from the class function); the roll.
2. The plane picture against the slide's figure (render page 57 with GS or use p57:ref's extraction; one sheet with the two side by side): same curve, window, marks and words; every difference is either fixed or recorded with its reason in CH/STATE.md and the caption.
3. The 3D view in headless Edge with SwiftShader (FIG/check/check_fig3d.js with --page on CH/page/ch13.html, and on FIG/demo.html), at 1280 and 400 px, light and dark, with reduced motion too. Try to break it: every control by keyboard only, the face-on control from odd camera positions and after the slider moved (does the view then match the plane picture? project a few curve points to the screen and compare their order and heights with the plane picture, or compare screenshots on one sheet), the cross cut on and off, the slider at its ends, the roll played to the end and dragged back, the reset, a resize, a theme switch while mounted, no WebGL (the fallback paragraph stays readable). No console errors; the other six views still mount and behave as before (the checker covers them).
4. Read every changed line (git diff in SP for CH and FIG, and the new files) for wrong facts, Korean style rules (합니다, short sentences, no dashes, no emoji, no exclamation marks, no "A가 아니라 B", English term in parentheses at first use), code clarity, and leftovers. Run the tests: FIG/test_fig3d.js, CH/page build.py and test_page.js, ruff on gen_figures.py, the two Edge checks; rerun gen_figures.py if you change it (the six other outputs byte for byte the same).
5. Fix what you find in place and rebuild CH/page. Write CH/STATE.md, section "p57", a subsection "### 검사 (p57:check)": what you checked and how, what you found, what you fixed, what is left.
Return: summary; findings [{what, where, fixed}]; changed {changed: [...]}; tests [{name, result}]; issues; notes_for_main (for the main session's site join and publish: the files of CH/page that the site copy must carry, the places outside the scope that count the views).
`

const OUT = {
  type: 'object',
  properties: {
    summary: { type: 'string' },
    changed: { type: 'object' },
    figures: { type: 'array', items: { type: 'object' } },
    numbers: { type: 'object' },
    files: { type: 'array', items: { type: 'string' } },
    findings: { type: 'array', items: { type: 'object' } },
    tests: { type: 'array', items: { type: 'object' } },
    issues: { type: 'array', items: { type: 'string' } },
    notes_for_main: { type: 'array', items: { type: 'string' } },
  },
  required: ['summary'],
}

const EFFORT = { 'p57:build': 'max', 'p57:ref': 'high', 'p57:check': 'max' }
// args.models: a model for single stages without a result, by key (see AUTO_RESUME.md). Never for a finished stage.
const models = (args && args.models && typeof args.models === 'object') ? args.models : {}
const results = {}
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
  const rs = await parallel(stages.map((s) => () => agent(COMMON + s.prompt() + '\nWhen you are done, write "complete" as the last line of your progress file, then return.\n', makeOpts(s.key, title))))
  stages.forEach((s, i) => {
    results[s.key] = rs[i]
    if (rs[i]) { done.push(s.key); log(s.key + ': ' + String(rs[i].summary || '').slice(0, 200)) } else { failed.push(s.key); log(s.key + ': no result') }
  })
  if (failed.length) { stoppedAt = title; log('stopping after ' + title + '; resume this run to continue (AUTO_RESUME.md)') }
}

await wave('Prepare', [
  { key: 'p57:build', prompt: BUILD },
  { key: 'p57:ref', prompt: REF },
])
await wave('Check', [{ key: 'p57:check', prompt: CHECK }])

return {
  run_state: stoppedAt ? 'RUN_STATE_STOPPED' : 'RUN_STATE_COMPLETE',
  stopped_after: stoppedAt,
  done,
  failed,
  results,
}
