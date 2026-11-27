export const meta = {
  name: 'robotics-days',
  description: 'Robotics self-study sets after day 2, one book chapter per class day: Korean notes, English code, Korean study page (one agent at a time, stops at a clock deadline)',
  whenToUse: 'Continue the robotics self-study sets in class order; args {chapters: ["ch4", ...], skip: ["ch4:notes", ...], effort, today, deadline: {date, noStart, stop, hard}}',
  phases: [
    { title: 'Notes', detail: 'Slides, manuscript chapter, code runs -> Korean study notes', model: 'opus' },
    { title: 'English code', detail: 'Rewrite the chapter code in conventional English; verify by running', model: 'opus' },
    { title: 'Page', detail: 'Build, check and publish the Korean study page', model: 'opus' },
  ],
}

// 2026-11-24 00:55. The learner asked for self-study sets like day 2's for every class day after it, in class order,
// using only the usage left before the weekly reset at 03:00 (no automatic restart; see self-study/HANDOFF.md).
// Agents run one at a time on Opus 5.5. Each stage reads its inputs from files and writes its results to files.
// 2026-11-26: second run (ch5 widgets, ch6, ch7) without a deadline. args.today is the date the agents are told.
const SP = 'C:/opt/sesac/machine-learning-self-study/self-study'
const G = SP + '/guide'
const R = SP + '/robotics'
const ROB = 'C:/opt/sesac/robotics'
const RPY = ROB + '/.venv/Scripts/python.exe'
const PY = 'C:/opt/sesac/machine-learning/.venv/Scripts/python.exe'
const TODAY = (args && typeof args.today === 'string') ? args.today : '2026-11-26'

const CHAPTERS = {
  ch4: {
    date: '2026-11-18', book: '4장', title: 'MuJoCo 입문', sessions: '13~18차시', src: '04-mujoco-basics',
    decks: ['로봇기초-2일차-MuJoCo.pdf'],
    note: 'The deck is labelled "로봇 기초 2일차 · 책 4장" but came after the day-2 kinematics lecture, and the day-2 set covered only chapter 3. Some examples render images; say which MuJoCo rendering backend worked on this PC.',
    widgets: 'time step and integrator on a falling and bouncing box; a position actuator with kp and kv (step response); contact and friction parameters; the arm pushing the box (b24_arm_push.py) as a frame scrubber',
  },
  ch5: {
    date: '2026-11-19', book: '5장', title: 'ROS 2 기초', sessions: '19~23차시', src: '05-ros2-basics',
    decks: ['로봇 기초 3일차 ROS 2 기초 (19~23차시)_최종.pdf'],
    note: 'Class environment: Windows + Docker Desktop with the book image; many files are shell scripts or rclpy programs. Check whether Docker and that image exist on this PC before planning runs. If they do not, check the code by reading and py_compile, and use the outputs printed in the slides or manuscript, marked as such.',
    widgets: 'publish and subscribe with QoS reliability and history; topic, service and action timelines side by side; executor callback scheduling; sim time against wall time',
  },
  ch6: {
    date: '2026-11-20', book: '6장', title: 'URDF와 시각화', sessions: '24~28차시', src: '06-urdf',
    decks: ['로봇 기초 5일차 URDF와 시각화 (24~28차시).pdf', '로봇 기초 5일차 28차시 SO-101과 myCobot, 손끝 궤적 실습.pdf'],
    note: 'Many examples need ROS 2 tools (check_urdf, xacro, robot_state_publisher, tf2) in Docker; files ending in _host.py run on the host. The second deck (session 28) covers the myCobot 280 and SO-101 specifications, STS3215 servo numbers, the myCobot DH table step by step, DH to URDF, and a 3-joint arm fingertip trajectory practice. The committed folder has a 개정/ subfolder with revised class files (b00_docker_run_windows.ps1, b20_tf_plot_host.py, b23_trace_plot_host.py, 세관절팔.urdf.xacro, two figure scripts and fig/): compare each with its original and say which one the class used. 주제 선정 가이드라인.md is the team-project topic guideline, outside this chapter.',
    widgets: 'a URDF link and joint tree; rpy to rotation matrix (Rz Ry Rx); the myCobot 280 DH table step by step; standard against modified DH; 3-joint arm inverse kinematics tracing a fingertip path with reach and joint limits',
    // Added 2026-11-26 while run wf_ed2ae82e-4e0 was going. Only the page prompt uses classLog, so the notes and
    // english calls of this chapter render exactly as before and replay from the cache when the run is resumed.
    classLog: 'Class log (added 2026-11-26, after the notes stage of this chapter had run): ROB/docs/2026년 11월 16~26일 로봇 AI 수업 정리.md is a classmate\'s summary of the class records, which the learner asked to use for dates and coverage. For this chapter it records: 2026-11-20 morning, the launch part left over from the chapter-5 deck, then session 25 (link visual, collision and inertial; URDF of the example arm); 2026-11-20 afternoon, session 26 (xacro for repeated structure; robot_state_publisher turning joint states into the TF tree); 2026-11-23 morning, session 28 (SO-101 and myCobot compared; fingertip trajectory practice). Sessions 24 and 27 have no entry. The deck named in the log is a later version (file name ending _lv1_end_261122) than the learner\'s copy (saved 2026-11-20 07:32), the only one on this PC. Correct the class dates in R/ch6/notes.md and R/ch6/STATE.md and state them on the page, in the header and in each session section. Use the log only for dates and coverage: do not quote it or link it on the page.',
    // Added 2026-11-26 18:15, same run. Used by the english and page prompts only, like classLog.
    supplement: 'Session-28 supplement code: ROB/src/06-urdf/로봇 기초 5일차 28보강 코드/ holds the figure and calculation scripts that the 28차시 보강 deck cites as 06-urdf/개정/28보강/ (a path that does not exist). The folder is untracked in ROB, so its working-tree files are the class version (file times 2026-11-22 20:09 and 23:35): mycobot_메시변환.py, so101_계산.py, so101_토크.py, 렌더_28.py, 그림_만들기_28.py, 그림_dh.py, 그림_dh_단계.py, 그림_ik_단계.py, the data file pts.npy, and fig/ with 15 images (figures and two photos). The learner added it at 18:05 while the notes stage ran; that stage reflected it in R/ch6/notes.md and R/ch6/STATE.md but did not run 렌더_28.py, 그림_만들기_28.py, mycobot_메시변환.py and so101_계산.py, which need a repository clone and meshes or assume another folder layout (STATE.md says where its downloaded SO-101 files are). English stage: rewrite and verify these files like the rest of the chapter, in an English-named subfolder of R/en/06-urdf/ listed in README.md; copy pts.npy unchanged; regenerate the figures by running both versions where the inputs can be had on this PC, and for a script that still cannot run, name the missing input and check it with py_compile. Change notes.md only where it is still wrong or incomplete about this folder. Page stage: show this code, its verified outputs and the regenerated figures in the session-28 section. Do not publish the two SO-101 photos (SO101_Follower.jpg, SO101_Leader.jpg), which are third-party product photos.',
  },
  ch7: {
    date: '2026-11-23 to 2026-11-25', book: '7장', title: '하드웨어: 서보, 센서, 직렬 통신', sessions: '21~25차시', src: '07-hardware',
    decks: ['로봇 기초 6일차.pdf', '로봇 기초 6일차 하드웨어 (29~33차시)_2.pdf'],
    untracked: 'git status shows the whole folder untracked on 2026-11-26. File times: the b files and the Korean-named files 2026-11-18 09:35, copied together with the examples of later chapters; the labs 2026-11-23 09:22; 개정/ 2026-11-23 09:25',
    note: 'Class log (added 2026-11-26; it corrects the class days and session numbers given in CONTEXT): ROB/docs/2026년 11월 16~26일 로봇 AI 수업 정리.md is a classmate\'s summary of the class records, which the learner asked to use for dates and coverage; read its rows for 11/23 to 11/25. It records: 2026-11-23 morning, after session 28 of chapter 6, the hardware deck _2 (saved 2026-11-23 09:30, sessions numbered 29~33) up to its page 28 (negative numbers: sign-magnitude and two\'s complement); 2026-11-24 morning, the revised deck (named 로봇 기초 6일차_개선본_261124.pdf in the log) from its page 18 to the end of session 24: byte order and negative numbers, UART and Feetech packets, the virtual servo bus and calibration, the control loop, retries and sensor communication; 2026-11-25 morning, session 25 finished (SO-101 and the virtual robot arm), after which chapter 8 began. The learner\'s copy of the revised deck is very likely "로봇 기초 6일차.pdf" (saved 2026-11-24 08:59, sessions numbered 21~25); check its page 18 against the log. Use the revised deck as the main deck and its session numbers 21~25, which the lab files lab21a to lab25b also follow; give the _2 deck\'s numbers 29~33 next to them once, and say what the two decks differ in. Use the log only for dates and coverage: do not quote it or link it on the page. The folder also holds Korean-named files for sections 7.12 and 7.13 (가상팔.py, 가짜서보.py, 궤적.py, 마이코봇프로토콜.py, 서보통신.py, 첫연결.py, 페테크.py) and a 개정/ folder with revised b05, b09, b16, b20 and b21: compare each with its original and say which one the class used. pty-based examples need Linux; the fake servo bus lets the chapter run without a kit.',
    widgets: 'PWM duty to servo angle; UART byte timing at a baud rate; a Feetech packet builder with checksum; calibration offset and sensor bias; control-loop rate with timeouts and retries',
  },
}

const COMMON = `
CONTEXT (you have no other context)
The learner is an adult Korean student in the SeSAC robotics software bootcamp "로봇을 움직이는 AI 개발자" (2026-09 to 2027-03), aiming at AI robotics work (motion planning, path search, SLAM). The robotics-basics class follows the textbook "파이썬 완전 백과사전 3권" (manuscript and code: github.com/playideas/python-book, folders manuscript-vol3 and build-src/vol3). Class days: 2026-11-16 chapters 1-2, 2026-11-17 chapter 3 (kinematics), then, judging by file dates and the learner's commits, 11-18 chapter 4 (MuJoCo, sessions 13-18), 11-19 chapter 5 (ROS 2, sessions 19-23), 11-20 chapter 6 (URDF, sessions 24-28), 11-23 chapter 7 (hardware, sessions 29-33). After that the course moved on to 로봇 추정과 제어 (book chapter 8, Kalman filter; decks saved 2026-11-24 and 11-25, code in ROB/src/08-kalman), which is not part of this run. The slide decks number their days differently (the MuJoCo deck says 2일차, the ROS 2 deck 3일차), so use book chapters and dates, and correct a date if you find better evidence. The lectures are fast and skip steps. The learner asked for one self-study set per class day, in class order, like the finished day-2 set: Korean study notes, the textbook code rewritten in conventional English (the textbook uses Korean identifiers), and a Korean interactive study page. Today is ${TODAY}.

THE DAY-2 SET (the model to follow; read what you need and change nothing in it)
- R/day2/notes.md: the study notes the learner accepted.
- R/en/03-kinematics/, R/en/README.md, R/en/glossary.md: English code with verified outputs.
- R/day2/page/: page sources; build.py writes kinematics.html (local, with an in-page runner) and, with --web, kinematics.web.html, the published file. R/published.json holds the published URLs.
- The artifact service does not serve .zip or .whl files, so published pages cannot run Python. Do not try to work around that.

FOLDERS
- SP = ${SP}  (a git worktree). Write only under R = ${R}, in the folders your task names.
- G = ${G}  (the learner's self-study guide; read-only for these stages)
- ROB = ${ROB}  (the learner's course repository; READ-ONLY. It holds their uncommitted work. Never modify it, never run git commands that change it, and never run its scripts in place, because many write files into the current folder: copy what you need into your scratchpad and run there.)
- Textbook upstream: UPSTREAM = https://github.com/playideas/python-book/blob/main/build-src/vol3 ; raw files: RAW = https://raw.githubusercontent.com/playideas/python-book/main/build-src/vol3 .
- Never open anything under C:/opt/sesac2026/members (other students' files).
- Never run git commands that change state in any repository. Read-only git (log, show, diff, status) is fine.
- Do not start other agents or workflows; do the work yourself.

TOOLS ON THIS MACHINE
- Shell: Git Bash on Windows 11. Robotics Python (RPY): the course repo's .venv has been a Linux venv since 2026-11-19, so ${RPY} does not exist. Rebuild a scratch venv with uv from ROB's lock file as R/ch4/STATE.md describes (Python 3.14.10, MuJoCo 4.0.1, NumPy, SciPy, matplotlib, Pillow) and call that RPY; code that needs only numpy and matplotlib can use PY. Docker and ROS 2 are not installed on this PC. Guide Python: PY = ${PY}. Run Python with PYTHONIOENCODING=utf-8, PYTHONDONTWRITEBYTECODE=1 and MPLBACKEND=Agg.
- pdftotext is available (always pass -enc UTF-8). Node 24 is available as node. Edge headless: see how G/look.py takes screenshots. Docker may or may not be installed; check before relying on it.
- Write files with your file-writing tool, not shell heredocs. Temporary files go in your scratchpad directory.

GROUND RULES
- Facts come from primary sources: the slides, the manuscript, the source code, or a run you did. Report failures plainly; "could not verify" is an acceptable result.
- Token thrift: never print large files to the terminal. Extract text into scratch files and read only the parts you need. Do not redo work an earlier stage saved in a file.
- Korean for the learner: polite 합니다 style, short direct sentences, no em dashes, no emoji, no exclamation marks, avoid the "A가 아니라 B" construction. Keep standard technical terms and give the English term in parentheses on first use, for example 야코비안(Jacobian).
- Source code is always English: identifiers, comments, docstrings and printed strings. Never translate code into Korean.
- Do not leave anything out silently: whatever you skip or could not do goes into open_issues.
`

const PUB_HEAD = `
ARTIFACT RULES
- Your tools should include Artifact and Skill. FIRST check your tool list: if there is no Artifact tool, do the work up to the publish step, write "Artifact tool not available" in open_issues, and stop before publishing.
- Before a first publish, call Artifact with action "quickstart" and intent "other", then load the skills it names (artifact-design; artifact-diagramming when you draw diagrams). Where the tool or a skill differs from this task text, follow the tool and the skill and note the difference in open_issues.
- Pages follow the tool's rules: a <title>, light and dark theme tokens, a body background, the CSP (scripts only from the allowed CDNs; no external stylesheets except Google Fonts; no fetch to other hosts), and phone width (400 px) without horizontal page scroll.
- Formulas: MathJax 3's tex-svg build from cdnjs, as the day-2 page uses.
- The publisher must read the whole final HTML file before publishing it.
- Artifacts are private to the learner by default. Never publish something that imitates an organization (no university or Wikipedia logos or branding).
`

const DL = (args && args.deadline && args.deadline.stop) ? args.deadline : null
const DEADLINE = DL ? `
DEADLINE
The account's weekly usage resets at 03:00 on ${DL.date} (local time), and the learner wants this run to use none of the new week's usage. Run "date +%H:%M" when you start and before each major step.
- If it is ${DL.noStart} or later when you start, do nothing else: return at once with deadline_stop true.
- If it reaches ${DL.stop} while you work, stop: make sure everything you have is saved in files, add to the chapter's STATE.md what is done and what is left, and return with deadline_stop true.
- The main session stops the whole run at ${DL.hard}. Save work to files as you go, so that a stop leaves something usable.
Otherwise return with deadline_stop false.
` : `
Return with deadline_stop false.
`

// Where the class version of a chapter's code is. A folder the learner never committed has no HEAD version.
const CLASS_VERSION = (c) => c.untracked
  ? `This folder is not committed in ROB (${c.untracked}), so git show HEAD has nothing for it and the working-tree files are the class version. A file with a later time than its group may hold the learner's own edits: compare it with the textbook upstream (RAW, folder v3c${c.src.slice(0, 2)}) where a counterpart exists, and say what you found.`
  : `The committed version (git -C ROB show HEAD:src/${c.src}/<file>) is the class version. The learner's uncommitted edits (git -C ROB diff -- src/${c.src}) are their own practice.`

const NOTES = (k, c) => `
TASK (stage notes, ${k}): write the Korean study notes for book ${c.book} "${c.title}" (${c.sessions}, class day ${c.date}). They are the first input of this chapter's self-study set; the English-code and page stages build on them. Output: R/${k}/notes.md, and R/${k}/STATE.md (short: what is done, what the next stages should know).

SOURCES
- Slides in ROB/docs: ${c.decks.join(' ; ')}. Extract text with pdftotext into your scratchpad and read it in parts; view a page with the Read tool when a figure carries the meaning.
- The manuscript chapter: G/web/vol3/ holds the downloaded vol3 manuscript (see G/gen_robotics.py); otherwise UPSTREAM's manuscript-vol3.
- Code: ROB/src/${c.src}/. ${CLASS_VERSION(c)} Mention notable learner edits, but explain the class version.
- The learner's chats in ROB/docs/duck.ai/, if any are about this chapter.
- ${c.note}
- Model: R/day2/notes.md, the day-2 notes the learner accepted. Match its depth, tone and layout.

WRITE
- Assume the lecture was too fast. For each session (차시): the problem it solves, the key ideas with the steps the slides skip, every formula in TeX between $ signs with its derivation, and each example program: what it does, what to look at in its output, and common mistakes.
- Run the examples you discuss from scratch copies with RPY and quote the real output. Say which ones you could not run and why (for example Docker, ROS 2, hardware, pty or a display).
- End with a glossary (Korean term, English term), the chapter's example files grouped by session with one line each, and self-check questions with their answers in a separate section.
- Write the file early and extend it, so an interrupted run still leaves usable notes.
`

const ENGLISH = (k, c) => `
TASK (stage english, ${k}): rewrite the example code of book ${c.book} (ROB/src/${c.src}/) in conventional English and verify it by running. Output: R/en/${c.src}/ with the rewritten files, R/en/${c.src}/README.md, verified outputs in R/en/${c.src}/outputs/, new terms appended to R/en/glossary.md, and a line in R/${k}/STATE.md.

RULES
- Model: R/en/03-kinematics/ and R/en/README.md from day 2; follow the same conventions. Read R/${k}/notes.md and R/${k}/STATE.md first if they exist.
- Start from the class version, not the learner's own edits. ${CLASS_VERSION(c)} Never write into ROB.
- Identifiers, comments, docstrings and printed strings in English; PEP 8; clear names; keep the textbook's structure and order so the learner can compare line by line. Korean-named files get English file names; keep a Korean-to-English name map in README.md.
- Behaviour must not change: same numbers, same files written (English names for written files are fine; list them). Data files (.xml, .urdf, .xacro, .sh, .yaml, launch files) keep their structure; rename things inside them only where every reference changes with them.
- Verify: run the original and the English version from scratch copies with RPY and compare outputs; the numbers must match. Save each English output as outputs/<file>.txt and saved figures as png. Files that cannot run on this PC (Docker or ROS 2, hardware, pty, a display) are still rewritten: check them with python -m py_compile and say why they were not run.
- README.md in Korean: one line per file grouped by session, how to run, and what could not be run here.
- ${c.note}
- Rewrite and verify in session order and save each file as you finish it, so an interrupted run still leaves whole files.
${c.supplement ? '- ' + c.supplement + '\n' : ''}`

const PAGE = (k, c) => `
TASK (stage page, ${k}): build the Korean interactive study page for book ${c.book} "${c.title}" (${c.sessions}, class day ${c.date}) and publish it as a private artifact. Inputs: R/${k}/notes.md, R/${k}/STATE.md, R/en/${c.src}/ with its outputs, and the slides. Output: R/${k}/page/ (sources, build script, built HTML), the published URL in R/published.json under "${k}", and a line in R/${k}/STATE.md.

RULES
- Model: the day-2 page system in R/day2/page/ (build.py, page.template.html, style.css, math.js, widgets.js, page.js, content/) and its published page (R/published.json "day2"). Copy what fits into R/${k}/page/ and adapt it; change nothing under R/day2/.
- Content: one section per session following notes.md; every formula; each example with its English code (read-only), its verified output and figures; interactive widgets where they build intuition (ideas: ${c.widgets}); a short quiz with answers; the glossary. The title names the chapter; the page states the class date.
- No in-page Python runner. Code blocks show code and verified output only.
- Test with Edge headless as day 2 did: desktop and 400 px, light and dark, no console errors, formulas render, widgets work, no horizontal page scroll. Look at the screenshots.
- Deliver early: build and publish the core first (sections, formulas, code, outputs, figures). Then add the widgets and republish to the same URL.
- If R/${k}/STATE.md or R/published.json shows that an earlier page stage already published this chapter, continue from where it stopped and republish to that URL. To change a page that is already published, first call Artifact with action "read" on its url (a publish to an artifact you have not read is refused), then publish with that url. Every republish passes url; a publish without url creates a second artifact.
- Read the whole final HTML before every publish; if it is large, read it in parts with offset and limit. Keep the page lean (figures as files, no copy of notes.md sections the page does not need) so that this stays affordable.
- After publishing, add or update "${k}": {"url": ..., "file": ..., "published": <date of the first publish>, "updated": "${TODAY}"} in R/published.json, keeping the other entries.
${c.classLog ? '- ' + c.classLog + '\n' : ''}${c.supplement ? '- ' + c.supplement + '\n' : ''}`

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
    open_issues: { type: 'array', items: { type: 'string' } },
    deadline_stop: { type: 'boolean' },
  },
  required: ['summary', 'files', 'open_issues', 'deadline_stop'],
}

const order = (args && Array.isArray(args.chapters) && args.chapters.length) ? args.chapters : ['ch4', 'ch5', 'ch6', 'ch7']
const skip = (args && Array.isArray(args.skip)) ? args.skip : []
const effortOverride = (args && typeof args.effort === 'string') ? args.effort : null
const results = {}
let stopped = false

async function stage(key, title, prompt) {
  if (stopped) return null
  if (skip.includes(key)) { log('skipped: ' + key); results[key] = 'skipped'; return 'skipped' }
  const opts = { model: 'opus', label: key, phase: title, schema: OUT, agentType: 'general-purpose', effort: effortOverride || 'high' }
  const r = await agent(COMMON + DEADLINE + prompt, opts)
  results[key] = r
  log(key + (r ? ': ' + String(r.summary || '').slice(0, 240) : ': no result'))
  // No result means a usage limit or an error; a deadline stop means the clock ran out. Either way start nothing more.
  if (!r || r.deadline_stop) { stopped = true; log('stopping after ' + key + (r ? ' (deadline)' : ' (no result)')) }
  return r
}

for (const k of order) {
  const c = CHAPTERS[k]
  if (!c) { log('unknown chapter: ' + k); continue }
  await stage(k + ':notes', 'Notes', NOTES(k, c))
  await stage(k + ':english', 'English code', ENGLISH(k, c))
  await stage(k + ':page', 'Page', PUB_HEAD + PAGE(k, c))
  if (stopped) break
}
return results
