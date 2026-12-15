export const meta = {
  name: 'team-day4c',
  description: 'Adjust README.md and scripts/ of the learner\'s project (robo-cleaner) to day 4 in a scratch clone of their staged state, then check it independently; the main session installs and commits',
  whenToUse: 'Resume with the args of team-day4c.args.json and resumeFromRunId (AUTO_RESUME.md, section "The run team-day4c"). The main session installs the result into the project and commits there afterwards.',
  phases: [
    { title: 'Adjust README and scripts' },
    { title: 'Check README and scripts' },
  ],
}

// Written 2026-12-07 at about 16:15 by the main session.
// - Both stages work only in the scratch clone W/repo and their scratch folders. The learner's project folder is
//   touched only by the main session (install and commit after the run).
// - No retries and no records that stand in for calls. A stage that was cut off continues from its progress file.

const SP = 'C:/opt/sesac/machine-learning-self-study/self-study'
const R = SP + '/robotics'
const PY = 'C:/opt/sesac/machine-learning/.venv/Scripts/python.exe'
const SCRATCH = 'C:/Users/user/AppData/Local/Temp/claude/eb51a92f45bdad13/89e07bf3-e3c7-4612-aa56-4f2c2ba39594/scratchpad'
const W = SCRATCH + '/team-day4c'
const ARCH = R + '/team/archive/robo-cleaner-2026-12-07'
const RUN4 = R + '/team/runs/team-day4'
const PROJ = 'C:/opt/sesac/robo-cleaner'
const PROG_DIR = SP + '/workflow/progress'

const prog = (key) => PROG_DIR + '/' + key.replace(/:/g, '-') + '.md'

const COMMON = `
CONTEXT (you have no other context; CLAUDE.md is injected and stays in force)
- The learner is an adult Korean student in the SeSAC robotics bootcamp. Their own project is robo-cleaner (${PROJ}, PUBLIC on GitHub, branch main): a fixed SO-101 arm (MuJoCo Menagerie) that tidies blocks on a desk into two bins, in MuJoCo and ROS 2. The course team project asks for one set of documents per day (decks 팀프로젝트 1일차 to 9일차). Since 2026-12-07 the project goes one day at a time on the learner's own commits; the material of later days waits in the archive ARCH = ${ARCH} (read-only).
- Earlier today: the run team-day4 wrote day 4 in a scratch clone, and at 15:46 the main session installed it uncommitted into the project: new docs/architecture.md, scripts/check_scene.py, scripts/fetch_model.py and minimal edits to README.md, docs/scene.md, scenes/desk_v0.xml, scripts/render_scene.py. Its records: R/team/STATE.md, section "day4 (2026-12-07)" (what went in and why, the edits, what the archive keeps for later days, the open issues), and RUN4 = ${RUN4} (findings-write.json, findings-check.json with classification, committed_edits, open_issues, later_days; day4-tracked.diff).
- What the learner did between 15:46 and 16:07 (their decisions; evidence of their rules; never undo them):
  - staged docs/scene.md and scenes/desk_v0.xml exactly as installed;
  - edited and staged docs/architecture.md: removed "**초안입니다.**" and "양식은 4일차 교안 8쪽의 예시문(로봇 A)을 따랐습니다." at the top and "양식은 4일차 교안 7쪽의 표입니다." in the D08 section; turned the mentions of manuscript sections 21.1 and 21.8 into links (https://github.com/playideas/python-book/blob/main/manuscript-vol3/chapters/21-desk-tidy-robot.md#211-요구사항과-설계 and ...#218-so-101로-옮기기); wrote "watchdog" for "감시견";
  - ran uv lock: the staged uv.lock now locks mujoco 4.1.0, mujoco-core 4.1.0 and mujoco-menagerie 2026.11.4, matching the staged pyproject.toml (requires-python >=3.15, mujoco>=4.1.0, mujoco-menagerie>=2026.11.4, numpy>=2.5.5);
  - staged exactly one README line, the version line: "프로젝트 이름은 robo-cleaner이고 Python 3.15 이상, MuJoCo 4.1.0 이상, mujoco-menagerie 2026.11.4 이상, numpy 2.5.5 이상을 씁니다.";
  - wrote and staged their own scripts/docker.sh (a shebang line and: docker run -it --rm --network none -v "\${PWD}:/src" -w /src python-book-ros:lyrical-sys # run on WSL2);
  - left unstaged README.md (the rest of the installed edits) and scripts/render_scene.py (the installed docstring edit), and left untracked scripts/check_scene.py and scripts/fetch_model.py.
- The learner's request of 2026-12-07 16:07, verbatim: "\`scripts/\`와 \`README.md\`를 4일차에 맞게 조정하고나서 git commit". The main session reads it so: adjust what is in scripts/ and README.md so that it fits the project's day 4 and the state the learner staged; then the main session commits in the project everything the learner staged plus the adjusted README.md and scripts (no push). This run does the adjusting and the checking in a scratch clone. It never touches the project.

FOLDERS AND TOOLS
- SP = ${SP}, R = ${R}, W = ${W}. PY = ${PY} (Python 3.14 with the self-study tools; not the project's environment).
- W/repo is a scratch git clone of the project (no remote), branch day4c. Its commit 3dab445 is the BASE: the project's index (the learner's staged state) blob for blob. On top of it, as uncommitted changes, lie the four files in scope byte for byte as they are in the project's working folder: README.md and scripts/render_scene.py (modified), scripts/check_scene.py and scripts/fetch_model.py (untracked). W/repo/.menagerie holds the SO-101 model copied from the project (git-ignored). core.autocrlf is true there, as in the project. Never commit in W/repo. W/snapshot.json records the project's state when the clone was made.
- The project folder ${PROJ} is read-only for you: no git command that changes it, and no runs inside it (a run there adds a line to its MUJOCO_LOG.TXT, and uv without --frozen would rewrite its staged uv.lock).
- Run the project's commands inside W/repo only, with uv: uv sync --frozen, then uv run --frozen <command>. uv may download Python 3.15 and packages from PyPI. Set PYTHONIOENCODING=utf-8 and PYTHONDONTWRITEBYTECODE=1. A uv command that would change uv.lock or pyproject.toml is a finding to report, not a step to take.
- Material (read-only): the day-4 deck as text, SP/decks/data/team4.json (pages[n-1].text; read every page); team1.json page 15 (the folder skeleton the README cites) and team5.json page 8 (what day 5 does with the day-4 results); SP/decks/fix_tools.py sheet <id> <pages> --out <png> draws four pages on one picture when a table or figure carries the meaning; R/team/notes.md (overview at lines 20 to 40, day 4 at lines 341 to 417); R/team/STATE.md, section "day4 (2026-12-07)"; RUN4; ARCH.
- Write scope: in W/repo only the four scope files README.md, scripts/check_scene.py, scripts/fetch_model.py, scripts/render_scene.py, plus your own folder W/<stage key with ":" written as "-">. scripts/docker.sh is the learner's own staged file: keep its bytes; if something in it is wrong, report it. Every other file of the tree is the learner's staged decision: report what you think should change there, do not change it. Never write to ${PROJ}, ARCH, RUN4 or any other file of SP except your progress file. Never open anything under C:/opt/sesac2026/members or C:/opt/sesac/exercise/members, and never list C:/opt/sesac2026. C:/opt/sesac/robotics is read-only.

WHAT "4일차에 맞게" MEANS HERE (the default; change it only with evidence you cite)
- Nothing of day 5 or later belongs in README.md or scripts/: functions and F numbers, the concept design, env.md, the register update, mechanism, reach and IK, runs of ROS 2 nodes, the development-stage code. A short line that says what is not there yet is acceptable when it stays true and does not describe the later content.
- Every statement must be true for the tree as it will be committed (BASE plus the four scope files): every link and backticked repository path exists; every description of a script matches its code and its real output under the new lock (Python 3.15, MuJoCo 4.1.0, mujoco-menagerie 2026.11.4); every record of a run names what was actually run, or goes. Two records predate the learner's move to 4.1.0 and 3.15: the README line "\`uv sync\`부터 \`uv run ruff check .\`까지는 Windows 11, MuJoCo 4.0.1에서 돌려 보았습니다. 파이썬은 CPython 3.14.10과 3.15.2 두 가지로 했고 출력이 같았습니다." and the paragraph "What was run on 2026-12-01" in scripts/render_scene.py (the committed pictures docs/img/scene_v0.png and scene_v0_top.png were drawn that day with MuJoCo 4.0.1 and stay as the learner staged them; a record that stays must stay true about them).
- README.md describes day 4 as it is: what scripts/ holds (all four files, docker.sh as what it does), how to fetch the model, run the scene check and draw the pictures, the day table and the chain table up to day 4. The learner's wording stays (their commits 1b96708 and 893018f and their staged line); change a sentence only where it is untrue, stale or belongs to a later day, and list each change with its reason.
- The scripts keep their day-4 purpose: fetch the model, check the scene against docs/scene.md, draw the pictures. Their behaviour must keep matching the learner's committed docs/scene.md: check_scene.py prints "5 0.5" first and then PASS lines (scene.md's 요청문 makes "모든 줄이 PASS" the done criterion), fetch_model.py is the command of scene.md's "모델 받기", render_scene.py drew the two pictures of "장면 그림". No drafting history in docstrings or comments. Do not shrink or rewrite a script without a reason from day 4: the smaller true change wins.

THE LEARNER'S RULES (from their own edits; their latest edits win)
- Never "학습자", Claude, an AI, drafting history or model repository names; no claim about code that is not in the repository; their terms: 스텝, 그리퍼, joint 커맨드, episode, yaw, Threshold, 테스트, watchdog; <br /> inside table cells; links where they cite a source; add no meta lines such as "**초안입니다.**" or "양식은 … 따랐습니다." (they removed those from architecture.md today and left them in scene.md: neither file is yours to change).
- Korean prose in the polite 합니다 style with short sentences. Code, identifiers, comments, docstrings and printed strings in English.
- Lint and tests as the project defines them: uv run --frozen ruff check . and uv run --frozen pytest -q tests must pass.
- Line ends: keep each scope file's line ends as they are now (README.md CRLF, the scripts LF).

COMMIT MESSAGE
- Propose the message for the main session's commit in the project: English and imperative like the learner's own ("day 4 - Update README and add initial scene configuration for desk tidying robot arm", "Add judge function and tests for episode success conditions"); a summary line of at most about 72 characters, then optionally a blank line and short "- " bullets naming what the commit adds or changes (all staged files and the scope files: git -C W/repo diff --stat 893018f shows the whole commit once the scope files are added). No mention of Claude or an AI and no Co-Authored-By line.

WORKING UNDER THE USAGE LIMIT
- A usage limit can stop you at any moment; your stage then starts again from the top with this same prompt. Your progress file PROG (path in your task) is where you continue from: read it first if it exists. If it says that the stage is complete, check the files its last entry names and return your report at once. Otherwise create it in your first minutes and append one line after every step: what is done, which files, what is next. Take clock times from the date command. If writing the progress file is refused, go on without it.
- Token thrift: read large files in parts, save outputs to files and print summaries, do not redo saved work.
`

const ADJUST = `
TASK (stage day4c:adjust): make the four scope files in W/repo fit day 4 and the learner's staged state, so that the main session can add them and commit. PROG = ${prog('day4c:adjust')}. Your folder: ${W}/day4c-adjust.
1. Read: every page of team4.json; the notes' day-4 section and overview; STATE.md section "day4 (2026-12-07)"; RUN4's two findings files (open_issues, committed_edits, later_days); the learner's own commits (git -C W/repo log -p 81edddb^..893018f -- README.md docs/scene.md scripts/render_scene.py, and git -C W/repo diff 893018f 3dab445 for what they staged today); the whole current README.md, the four scripts (docker.sh included), docs/scene.md, docs/architecture.md and pyproject.toml.
2. Baseline before changing anything, in W/repo, outputs saved in your folder: uv sync --frozen (record the Python, MuJoCo, mujoco-menagerie and numpy versions it installs); uv run --frozen robo-cleaner; uv run --frozen pytest -q tests; uv run --frozen ruff check .; uv run --frozen python scripts/fetch_model.py; uv run --frozen python scripts/check_scene.py (stdout and stderr apart: does the warning about an empty prefix still come with 4.1.0?); the inline code of docs/scene.md; uv run --frozen python scripts/render_scene.py for both pictures with the options the docstring gives, written into your folder only (never over docs/img), compared pixel by pixel with docs/img/scene_v0.png and scene_v0_top.png (size, count of differing pixels, largest difference).
3. Decide: list every line of README.md and every docstring, comment and printed string of the three Python scripts that is untrue, stale or of a later day, and what day 4 needs that is missing (for example a scripts/ row in the folder table, the scene check among the first commands). For each, the change you make or why you leave it. Look at the "아직 없는 것" bullets and the day table's row 5 with the rule above.
4. Make the changes in W/repo (scope files only, line ends kept).
5. Rerun everything of step 2 and check every relative link and every backticked repository path in README.md, docs/scene.md and docs/architecture.md against the tree as it will be committed. Save the outputs.
6. Return your report: summary; files (the scope files you changed); changes (file, change, reason; one entry per change); versions (as run); checks; commit_message; open_issues (what the learner should decide or know, including anything you think should change outside your scope).
`

const clip = (s, n) => { const t = String(s == null ? '' : s); return t.length > n ? t.slice(0, n) + ' [...]' : t }
const listOf = (a, n) => (Array.isArray(a) && a.length) ? a.slice(0, n).map((x) => '  - ' + clip(typeof x === 'string' ? x : JSON.stringify(x), 400)).join('\n') : '  (none)'
const results = {}
const brief = (key) => {
  const r = results[key]
  if (!r) return key + ': no report'
  return key + ':\n' + clip(r.summary, 2500) + '\n changes:\n' + listOf(r.changes, 30) + '\n proposed commit message:\n' + clip(r.commit_message, 800) + '\n open issues:\n' + listOf(r.open_issues, 12)
}

const CHECK = () => `
TASK (stage day4c:check): check independently what stage day4c:adjust left in W/repo, correct it in place, and say whether the main session can add the scope files and commit. You did not write it: take its choices as unproven. PROG = ${prog('day4c:check')}. Your folder: ${W}/day4c-check.
1. Read the request, the rules above, every page of team4.json, the learner's commits and their staged state (git -C W/repo diff 893018f 3dab445), and then the whole change: git -C W/repo diff 3dab445 and both untracked scripts, line by line.
2. Scope and day: is anything of day 5 or later left in README.md or the scripts, or anything that records a run that did not happen with this tree? Was anything removed that day 4 or the learner's committed docs/scene.md needs? Is every change needed, and is the learner's own wording kept wherever it was true?
3. Facts: every claim in README.md about the scripts, the commands, the versions and their output; every claim in the scripts' docstrings and comments against their code and their real output under the new lock; every link and backticked path.
4. Voice and rules: no 학습자, Claude, AI, drafting history or model repository names anywhere in the four scope files; the learner's terms; 합니다 style in Korean; English in code; ruff and pytest pass; line ends kept (README.md CRLF, scripts LF); scripts/docker.sh and every staged file unchanged (git -C W/repo status must list only the four scope files).
5. Run every check yourself in W/repo (uv sync --frozen, robo-cleaner, pytest, ruff, fetch_model, check_scene with stderr apart, the inline code of docs/scene.md, render_scene into your folder compared with docs/img) and compare with what day4c:adjust reported.
6. Correct what is wrong directly in the scope files and rerun what you affected. Settle the commit message. Return: summary with a clear verdict (ready to commit, or what blocks it); files (every scope file that differs from BASE after your corrections); fixed (what you corrected); changes (the final list of changes against BASE, file, change, reason); versions; checks; commit_message (final); open_issues (what the learner must decide or check).
WHAT THE STAGE BEFORE YOU REPORTED (its own words, not evidence)
${brief('day4c:adjust')}
`

const OUT = {
  type: 'object',
  properties: {
    summary: { type: 'string' },
    files: { type: 'array', items: { type: 'string' } },
    changes: {
      type: 'array',
      items: { type: 'object', properties: { file: { type: 'string' }, change: { type: 'string' }, reason: { type: 'string' } }, required: ['file', 'change', 'reason'] },
    },
    versions: { type: 'string' },
    checks: {
      type: 'array',
      items: { type: 'object', properties: { name: { type: 'string' }, result: { type: 'string' } }, required: ['name', 'result'] },
    },
    commit_message: { type: 'string' },
    fixed: { type: 'array', items: { type: 'string' } },
    open_issues: { type: 'array', items: { type: 'string' } },
  },
  required: ['summary', 'files', 'changes', 'checks', 'commit_message', 'open_issues'],
}

const EFFORT = { 'day4c:adjust': 'max', 'day4c:check': 'max' }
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

await wave('Adjust README and scripts', [{ key: 'day4c:adjust', prompt: ADJUST }])
await wave('Check README and scripts', [{ key: 'day4c:check', prompt: CHECK() }])

return {
  run_state: stoppedAt ? 'RUN_STATE_STOPPED' : 'RUN_STATE_COMPLETE',
  stopped_after: stoppedAt,
  done,
  failed,
  results,
}
