export const meta = {
  name: 'team-day4',
  description: 'Write team-project day 4 of the learner\'s project (robo-cleaner) on top of the commits the learner pushed, in a scratch clone, using the archived day-6 drafts only as material; then check it independently',
  whenToUse: 'Resume with the args of team-day4.args.json and resumeFromRunId (AUTO_RESUME.md, section "The run team-day4"). The main session installs the result into the project afterwards.',
  phases: [
    { title: 'Write day 4' },
    { title: 'Check day 4' },
  ],
}

// Written 2026-12-07 at about 14:55 by the main session.
// - Both stages work only in the scratch clone W/repo and their scratch folders. The learner's project folder is
//   touched only by the main session (archive before, install after).
// - No retries and no records that stand in for calls. A stage that was cut off continues from its progress file.

const SP = 'C:/opt/sesac/machine-learning-self-study/self-study'
const R = SP + '/robotics'
const PY = 'C:/opt/sesac/machine-learning/.venv/Scripts/python.exe'
const SCRATCH = 'C:/Users/user/AppData/Local/Temp/claude/eb51a92f45bdad13/89e07bf3-e3c7-4612-aa56-4f2c2ba39594/scratchpad'
const W = SCRATCH + '/team-day4'
const ARCH = R + '/team/archive/robo-cleaner-2026-12-07'
const PROJ = 'C:/opt/sesac/robo-cleaner'
const PROG_DIR = SP + '/workflow/progress'

const prog = (key) => PROG_DIR + '/' + key.replace(/:/g, '-') + '.md'

const COMMON = `
CONTEXT (you have no other context; CLAUDE.md is injected and stays in force)
- The learner is an adult Korean student in the SeSAC robotics bootcamp. Their own project is robo-cleaner (${PROJ}, PUBLIC on GitHub, branch main): a fixed SO-101 arm (MuJoCo Menagerie) that tidies blocks on a desk into two bins, in MuJoCo and ROS 2. The course team project asks for one set of documents per day (decks 팀프로젝트 1일차 to 9일차). The learner writes and commits each day themselves.
- What happened: on 2026-12-01 and 12-02 the main session put drafts for days 2 to 6 into the project's working folder ahead of time (they are the files of R/team/repo). The learner then worked through them by hand: they committed day 1 to 3 in their own words and part of day 4, and on 2026-12-07 at 14:29 they were cutting the day-6 draft of docs/architecture.md down to day 4, line by line, with partial staging.
- The learner's words (2026-12-07 14:36), verbatim: "지금 실제 프로젝트 단계는 4일차인데, 앞서 6일차 초안까지 미리 준비했더니 도리어 내 의도대로 4일차에 알맞게 고치는 노력이 더 많이 들어가니깐 지금까지 내가 git commit, push 해 놓은 것을 토대로 4일차를 작성해놓되 기왕 6일차까지 작성해 놓은 것을 아예 없애버리면 아까우니깐 보관했다가 4일차 작업이 끝나면 이어서 5일차, 그 다음 6일차 작업을 하려고 함". So: build day 4 on what they committed and pushed; the day-5 and day-6 material is kept for later, one day at a time.
- Done by the main session before this run: every uncommitted file of the project (index and working tree, 39 paths) was archived byte for byte in ARCH = ${ARCH} (manifest.json, index/, worktree/, two patches; read-only for you). The project folder was reset to the pushed commit 893018f, keeping staged only the learner's .gitignore line for .menagerie/, pyproject.toml and uv.lock (mujoco>=4.1.0 and mujoco-menagerie>=2026.11.4) and the two scene images docs/img/scene_v0.png and scene_v0_top.png.
- The learner's pushed commits (git log in W/repo): 81edddb (11-30, day 1), a14555d (12-01), 3ce3e1e (12-02, day 2 product facts), 43a1a49 and 7943cf9 (12-02, day 3: requirements, src/judge.py, tests/test_judge.py), 1b96708 "day 4 - Update README and add initial scene configuration" and 893018f "Add scene configuration and rendering script" (12-03: README.md, scenes/desk_v0.xml, docs/scene.md, scripts/render_scene.py). Several of these are draft files taken over unchanged (desk_v0.xml, render_scene.py, judge.py, test_judge.py); the documents are the learner's own cut of the drafts.

FOLDERS AND TOOLS
- SP = ${SP}, R = ${R}. W = ${W}. PY = ${PY} (Python 3.14 with the self-study tools; not the project's environment).
- W/repo is a scratch git clone of the project (no remote), branch day4. Its commit 424a238 is the BASE: the learner's 893018f plus their staged config and scene images. Day 4 is written as uncommitted changes in W/repo's working tree on top of BASE; never commit there, the main session diffs against 424a238 and installs. W/repo/.menagerie holds the SO-101 model copied from the project (ignored by git).
- Run the project's commands inside W/repo with uv (uv sync --frozen, then uv run ...); uv may download from PyPI. Never run uv anywhere else. Set PYTHONIOENCODING=utf-8 and PYTHONDONTWRITEBYTECODE=1. git config core.autocrlf is true there, as in the project.
- Material (read-only): the drafts R/team/repo (the day-6 state, = the archived working-tree copies except the learner's own edits); the archive ARCH; the team notes R/team/notes.md (the overview table at lines 20 to 40 and "4일차 장면과 시스템 구조" at lines 341 to 417), R/team/STATE.md, R/team/sources.md; the decks as text: SP/decks/data/team4.json (pages[n-1].text; read every page of it), team5.json and team1.json for the pages they cite; SP/decks/fix_tools.py sheet <id> <pages> --out <png> draws four pages on one picture when a table or figure carries the meaning. Old states of the project working folder in the scratchpad: ${SCRATCH}/team-install-base-5 and team-install-base-6 (what the drafts were at the last two syncs) and proj-backup-1202b (the folder before the 12-02 sync): diff them with the learner's commits to see what the learner cut or reworded.
- Write scope: W/repo (working tree only) and your own folder W/<stage key with ":" written as "-">. Never write to ${PROJ}, ARCH, R/team/repo or any other file of SP except your progress file. Never run git commands that change ${PROJ}. Never open anything under C:/opt/sesac2026/members or C:/opt/sesac/exercise/members, and never list C:/opt/sesac2026. C:/opt/sesac/robotics is read-only.

THE LEARNER'S OWN RULES, AS THEIR EDITS SHOW THEM (verify and complete from the evidence; their latest edits win)
- ARCH/index/docs/architecture.md is the cut the learner staged at 2026-12-07 14:29, and ARCH/worktree/docs/architecture.md is their working copy of the same moment: the day-6 draft with their wording changes. Their cut reaches only about line 110 of the index copy (diff the two: every hunk is above that line); below it the text is the draft as it was, not yet reviewed by them.
- What their cut removed: the paragraph saying who wrote the draft and when ("초안입니다. 2026-11-30에 Claude가 썼고 ..."), the notice that ROS 2 parts were run, the paragraph on how the slide example differs, every sentence that names code which is not in their repo (src/robo_cleaner/simulation.py, ros2/nodes/*, scripts/so101_tools.py, scripts/pick_place.py: the table cells became "없습니다"), every "실행했습니다" claim, the history of changes ("2026-11-30의 표에서 바뀐 곳은 셋입니다", "2026-12-02에 ... 더했습니다"), the names of the model repositories (monitor-arm-class-submission and the other one), several source remarks, and the picture docs/img/modules_d06.svg with its paragraph (the arrow list stayed). Their own short wording replaced longer ones (for example "- 판단 노드는 \`task\`, 판정 노드는 \`episode_judge\` 입니다.").
- What their working copy changed in wording: 걸음 → 스텝, 집게 → 그리퍼 (not yet everywhere), 관절 명령 → joint 커맨드, 관절 상태 → joint 상태, 한 판 → episode, 요 → yaw, 장면 → Scene (as a name), 역기구학(inverse kinematics) → Inverse Kinematics, 문턱 → Threshold, 시험 → 테스트, "R-01~R-07" → "R-01부터 R-07까지", long cells and bullets broken with <br />, and the header line with roles and no blanks: "D06·D08 · 시뮬레이션 작성 · 개발 · QA · 상태 초안 · v0.1 · 관련 R-01부터 R-07까지". Their committed docs show the same habits (README.md and docs/scene.md at 893018f): one sentence per line or paragraph, <br /> in table cells, deck citations kept ("양식은 4일차 교안 12쪽의 예시문(로봇 A)을 따랐습니다"), "**초안입니다.**" kept without any author story, no mention of Claude, 학습자, AI or dates of drafting.
- New text you write must read as the learner's document in its own voice. Never "학습자", never Claude or an AI, no drafting history, no model repository names. Korean prose; code, identifiers, comments and printed strings in English.

WORKING UNDER THE USAGE LIMIT
- A usage limit can stop you at any moment; your stage then starts again from the top with this same prompt. Your progress file PROG (path in your task) is where you continue from: read it first if it exists. If it says that the stage is complete, check the files its last entry names and return your report at once. Otherwise create it in your first minutes and append one line after every step: what is done, which files, what is next. Take clock times from the date command. If writing the progress file is refused, go on without it.
- Token thrift: read large files in parts, save outputs to files and print summaries, do not redo saved work.
`

const WRITE = `
TASK (stage day4:write): make W/repo hold the learner's day 4, built on BASE and fit for them to review and commit as their own. PROG = ${prog('day4:write')}. Your folder: ${W}/day4-write.
1. Read what day 4 asks: every page of SP/decks/data/team4.json, the day-4 section and the overview of R/team/notes.md, and the pages of the day-5 deck that say what day 5 does with the day-4 results (team5.json page 8 is cited for that: registration in docs/register.md happens on day 5, safety is revised on day 8, interfaces on day 9; check it).
2. Read the learner's state: every file of BASE (git ls-tree), above all README.md, docs/scene.md, docs/requirements.md, docs/register.md, scenes/desk_v0.xml, scripts/render_scene.py, pyproject.toml, .gitignore; and the learner's latest architecture work in ARCH (index and worktree copies). List every link and every repository path the committed documents mention that does not exist in BASE (README.md links docs/architecture.md, concept.md, env.md, functions.md and docs/img/scene_v0.png; docs/scene.md links platform.md and the two images and names scripts/fetch_model.py and scripts/check_scene.py; render_scene.py's docstring names scripts/fetch_model.py).
3. Decide the day-4 file set and write the decision as a table over every path of ARCH/manifest.json and every draft file of R/team/repo: install for day 4 (as is, or cut), keep for day 5, keep for day 6, keep for later (the development stage: the ROS 2 nodes, the simulation core and its tests, the lockstep replay, the container records), or not needed. The default, to be changed only with evidence you cite: day 4 is what the day-4 deck asks for (docs/scene.md D07, scenes/*.xml with the screenshot and the output of the check code, docs/architecture.md with the relation of modules, the interface table and the safety concept D08), plus what the learner's committed day-4 documents need to be true (scripts/fetch_model.py, scripts/check_scene.py, and for platform.md either a short day-4 version holding only the arm facts the day-4 documents cite, with their sources, or a minimal change to that one line of docs/scene.md: choose with the deck's page on the platform decision and its pick PoC in mind, and say why). docs/register.md stays as committed unless the deck makes registration a day-4 task. Nothing of days 5 and 6 (functions, concept, env, mechanism, reach, the register update) goes in.
4. Write the files in W/repo:
   - docs/architecture.md (D06 and D08): start from the learner's own text (their staged cut and their 14:29 wording), apply their rules to the parts they had not reached, and keep to day 4: module flow and the arrow list of the relation, the module table, the interface table (data name, format, unit, when, related R), the safety table (하면 안 되는 일, 감지 방법, 막는 동작, related R and S numbers). The ROS 2 decision stays as design (which node wraps which module, the names and types of topics, services and actions, how simulated time and judging are meant to work) as far as their cut kept it; leave out what records runs (the commands run in the container, "처음 세 스텝", checked message types as evidence, the repository layout of code that is not there) and every reference to a file outside the day-4 tree. Keep it as short as the deck's example documents allow.
   - The support files the decision in 3 installs, taken from the drafts and cut where they reach beyond day 4 (for example an import of a file that stays in the archive, or checks of the reach that belong to day 6). Do not change the learner's staged pyproject.toml, uv.lock or .gitignore; if they need a change, report it instead.
   - Minimal edits to the learner's committed files (README.md, docs/scene.md, others only if needed): only where a sentence or link is untrue for the day-4 tree (a link to a file that comes on day 5, a claim that something runs or exists which is not in the repository, a command list that misses the model fetch). Keep their wording everywhere else, change no style or vocabulary in their committed text, and note each edit separately with its reason.
5. Check in W/repo and keep the outputs in your folder: uv sync --frozen; uv run python scripts/fetch_model.py (with the copied .menagerie it should find the model); uv run python scripts/check_scene.py (the deck's two numbers 5 and 0.5, and whatever PASS lines it prints); the inline check code of docs/scene.md; uv run python scripts/render_scene.py for both pictures, written to your folder, compared pixel by pixel with the two images in BASE (keep BASE's images unless they differ, and report a difference); uv run pytest -q tests; uv run ruff check .; uv run robo-cleaner; and a link check of every Markdown file in the day-4 tree (every relative link and every backticked repository path must exist). Run the ROS 2 container only if a check of a design statement needs it; it should not.
6. Return your report: summary; files (every path you added or changed in W/repo); classification (the table of step 3); style_rules (the learner's rules you applied, each with one before and after example and where you saw it); committed_edits (each edit to a committed file, with the reason); checks; later_days (what the archive holds for day 5, for day 6 and for the development stage, by file); open_issues (what the learner should decide or know: for example docs/requirements.md at 893018f lists R-01 to R-03 in its table while README.md and the test table use R-04 to R-07; the README's version numbers against pyproject.toml).
`

const clip = (s, n) => { const t = String(s == null ? '' : s); return t.length > n ? t.slice(0, n) + ' [...]' : t }
const listOf = (a, n) => (Array.isArray(a) && a.length) ? a.slice(0, n).map((x) => '  - ' + clip(typeof x === 'string' ? x : JSON.stringify(x), 400)).join('\n') : '  (none)'
const results = {}
const brief = (key) => {
  const r = results[key]
  if (!r) return key + ': no report'
  return key + ':\n' + clip(r.summary, 2500) + '\n files:\n' + listOf(r.files, 30) + '\n committed edits:\n' + listOf(r.committed_edits, 20) + '\n open issues:\n' + listOf(r.open_issues, 12)
}

const CHECK = () => `
TASK (stage day4:check): check independently the day 4 that stage day4:write left in W/repo, correct it in place, and say whether it can go into the learner's project. You did not write it: take its choices as unproven. PROG = ${prog('day4:check')}. Your folder: ${W}/day4-check.
1. Read the day-4 deck (every page of SP/decks/data/team4.json), the learner's committed state (BASE), and the evidence of their rules (ARCH index and worktree copies of docs/architecture.md, the learner's commits against the old drafts). Then read the whole change: git -C W/repo diff 424a238 and every untracked file (git status), line by line.
2. Scope: is every file and every section there because day 4 or a committed day-4 document needs it? Is anything of day 5 or later in it (functions F-numbers as content, the concept choice, env.md, register rows, mechanism, reach, BOM, behavior, risk), or anything that records runs of code which is not in the tree? Is anything day 4 asks for missing (the deck's list on its pages 4 and 19, the screenshot and the check code's output, the three parts of architecture.md)?
3. Voice and rules: no 학습자, Claude, AI, drafting history or model repository names anywhere in the day-4 tree; the learner's wording rules applied consistently in new text; their committed text unchanged except for the listed minimal edits, each of which must be needed. Every edit the learner made in their staged cut and their 14:29 copy must survive in the new docs/architecture.md where the content stayed: list any that got lost.
4. Facts: the numbers and names in docs/architecture.md agree with scenes/desk_v0.xml, docs/scene.md, docs/requirements.md (R codes) and the deck's formats; every interface row has name, format, unit and when; every safety row has the three columns and points to a requirement; units are stated.
5. Run every check yourself in W/repo (uv sync --frozen, fetch_model, check_scene, the inline check code, render_scene compared with BASE's images, pytest, ruff, uv run robo-cleaner, links and backticked paths in all Markdown files) and compare with what day4:write reported.
6. Correct what is wrong directly in W/repo (keep the learner's committed text except where it must change) and rerun the checks you affected. Return: summary with a clear verdict (ready to install, or what blocks it); files (every path that differs from BASE after your corrections, the final list); fixed (what you corrected); checks; committed_edits (the final list of edits to committed files, with reasons); open_issues (what the learner must decide or check).
WHAT THE STAGE BEFORE YOU REPORTED (its own words, not evidence)
${brief('day4:write')}
`

const OUT = {
  type: 'object',
  properties: {
    summary: { type: 'string' },
    files: { type: 'array', items: { type: 'string' } },
    classification: {
      type: 'array',
      items: { type: 'object', properties: { path: { type: 'string' }, decision: { type: 'string' }, reason: { type: 'string' } }, required: ['path', 'decision', 'reason'] },
    },
    style_rules: { type: 'array', items: { type: 'string' } },
    committed_edits: {
      type: 'array',
      items: { type: 'object', properties: { file: { type: 'string' }, change: { type: 'string' }, reason: { type: 'string' } }, required: ['file', 'change', 'reason'] },
    },
    checks: {
      type: 'array',
      items: { type: 'object', properties: { name: { type: 'string' }, result: { type: 'string' } }, required: ['name', 'result'] },
    },
    later_days: { type: 'array', items: { type: 'string' } },
    fixed: { type: 'array', items: { type: 'string' } },
    open_issues: { type: 'array', items: { type: 'string' } },
  },
  required: ['summary', 'files', 'checks', 'open_issues'],
}

const EFFORT = { 'day4:write': 'max', 'day4:check': 'max' }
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

await wave('Write day 4', [{ key: 'day4:write', prompt: WRITE }])
await wave('Check day 4', [{ key: 'day4:check', prompt: CHECK() }])

return {
  run_state: stoppedAt ? 'RUN_STATE_STOPPED' : 'RUN_STATE_COMPLETE',
  stopped_after: stoppedAt,
  done,
  failed,
  results,
}
