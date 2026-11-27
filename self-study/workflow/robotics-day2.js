export const meta = {
  name: 'robotics-day2',
  description: 'Day-2 kinematics: study notes, English code, Korean study page, answer-key page, Korean translations, guide update, review (one agent at a time)',
  whenToUse: 'Continue the self-study work for robotics class day 2 (2026-11-17); pass args {skip: [stage keys]} to skip finished stages',
  phases: [
    { title: 'Notes', detail: 'Slides to 3.8, manuscript ch.3, code runs, duck.ai chats -> Korean study notes', model: 'opus' },
    { title: 'English code', detail: 'Rewrite chapter-3 code and b20_frames_plot in conventional English; verify by running', model: 'opus' },
    { title: 'Day-2 page', detail: 'Build and publish the interactive Korean study page', model: 'opus' },
    { title: 'Runner', detail: 'Run the English code inside the page with self-hosted Pyodide', model: 'opus' },
    { title: 'Runner publish', detail: 'Publish the runnable day-2 page with its Pyodide files', model: 'opus' },
    { title: 'Web publish', detail: 'Republish the day-2 page without the in-page runner, with a note on running it locally', model: 'opus' },
    { title: 'Answer key', detail: 'Private answer-key page with the files attached for cloud sessions', model: 'opus' },
    { title: 'Wikipedia', detail: 'Korean translation page of the seven Wikipedia articles', model: 'opus' },
    { title: 'Materials', detail: 'Korean translation page of the materials folder plus a Modern Robotics map', model: 'opus' },
    { title: 'Guide', detail: 'Bring the guide robotics section to day 2 and republish', model: 'opus' },
    { title: 'Review', detail: 'Adversarial check of the new pages; fix and republish', model: 'opus' },
  ],
}

// 2026-11-17 evening. Agents run one at a time on Opus 5.5 because of the account's 5-hour and weekly limits.
// Every stage reads its inputs from files and writes its results to files, so a stage can be skipped on a rerun.
// Resumed from run wf_64c6ed32-024 after stage notes, to add stage runner (the learner wants the English code to run
// inside the page) and the Gimbal lock article. NOTES, ENGLISH and COMMON are unchanged so their cached results replay.
const SP = 'C:/opt/sesac/machine-learning-self-study/self-study'
const G = SP + '/guide'
const R = SP + '/robotics'
const ROB = 'C:/opt/sesac/robotics'
const RPY = ROB + '/.venv/Scripts/python.exe'
const PY = 'C:/opt/sesac/machine-learning/.venv/Scripts/python.exe'

const COMMON = `
CONTEXT (you have no other context)
The learner is an adult Korean student in the SeSAC robotics software bootcamp "로봇을 움직이는 AI 개발자" (2026-09 to 2027-03), aiming at AI robotics work (motion planning, path search, SLAM). The robotics-basics class started 2026-11-16 and follows the textbook "파이썬 완전 백과사전 3권" (manuscript and code: github.com/playideas/python-book, folders manuscript-vol3 and build-src/vol3). On 2026-11-17 (day 2) the class covered chapter 3 (kinematics) up to section "3.8 관절이 남을 때: 여유 자유도" and the example b22_redundant.py. The lecture went very fast and skipped many parts, and the learner says they did not understand it. The learner also asked: (1) to see the textbook's Python code, which uses Korean identifiers, rewritten in conventional English; (2) to get foreign-language material (Wikipedia, Modern Robotics from Northwestern University, university lecture notes) translated into Korean as interactive pages, with source code kept in English; (3) to have their duck.ai chat exports and their materials folder checked; (4) to reach the answer key of their self-study guide from the cloud.
Today is 2026-11-17.

FOLDERS
- SP = ${SP}  (a git worktree on branch self-study/handoff). Write only under R = ${R} unless your task names another path.
- G = ${G}  (the learner's self-study guide "혼자 푸는 사다리"; touch it only if your task says so)
- ROB = ${ROB}  (the learner's course repository; READ-ONLY. It holds their uncommitted work. Never modify it, never run git commands that change it, and never run its scripts in place, because many save figures into the current folder: copy what you need into your scratchpad and run there.)
- Textbook code upstream: UPSTREAM = https://github.com/playideas/python-book/blob/main/build-src/vol3 ; raw files: RAW = https://raw.githubusercontent.com/playideas/python-book/main/build-src/vol3 ; folder listing: API = https://api.github.com/repos/playideas/python-book/contents/build-src/vol3 (chapter folders v3c01, v3c02, v3c03, ...).
- Never open anything under C:/opt/sesac2026/members (other students' files).
- Never run git commands that change state (add, commit, stash, checkout, reset, push) in any repository. Read-only git (log, show, diff, check-ignore) is fine.
- Do not start other agents or workflows; do the work yourself.

TOOLS ON THIS MACHINE
- Shell: Git Bash on Windows 11. Robotics Python: RPY = ${RPY} (3.14.10 with numpy, scipy, matplotlib, mujoco). Guide Python: PY = ${PY}. Run Python with PYTHONIOENCODING=utf-8, PYTHONDONTWRITEBYTECODE=1 and MPLBACKEND=Agg.
- pdftotext is available (always pass -enc UTF-8; pdfinfo is not installed). The Read tool shows PDF pages (pages parameter) when a figure carries the meaning. Node 24 is available as node. curl works for public web files. Edge headless screenshots: see how G/look.py does it.
- Write files with your file-writing tool, not shell heredocs (long heredocs get truncated here). Temporary files go in your scratchpad directory.

GROUND RULES
- Facts come from primary sources: the original text, the source code, or a run you did. Report failures plainly; "could not verify" is an acceptable result.
- Token thrift: this account has tight usage limits and earlier runs were cut off. Never print large files to the terminal. Extract text into scratch files and read only the parts you need. Do not redo work a previous stage already saved in a file.
- Korean for the learner: polite 합니다 style, short direct sentences, no em dashes, no emoji, no exclamation marks, avoid the "A가 아니라 B" construction. Keep standard technical terms and give the English term in parentheses on first use, for example 야코비안(Jacobian).
- Source code is always English: identifiers, comments, docstrings and printed strings. Never translate code into Korean.
- Do not leave anything out silently: whatever you skip or could not do goes into open_issues.
`

const PUB_HEAD = `
ARTIFACT RULES
- Your tools should include Artifact and Skill. FIRST check your tool list: if there is no Artifact tool, do the work up to the publish step, write "Artifact tool not available" in open_issues, and stop before publishing.
- Before a first publish, call Artifact with action "quickstart" and intent "other", then load the skills it names (artifact-design; artifact-diagramming when you draw diagrams). Where the tool or a skill differs from this task text, follow the tool and the skill and note the difference in open_issues.
- Pages follow the tool's rules: a <title>, light and dark theme tokens, a body background, the CSP (scripts only from the allowed CDNs; no external stylesheets except Google Fonts; no fetch to other hosts), and phone width (400 px) without horizontal page scroll.
- Formulas: KaTeX's stylesheet would be blocked by the CSP. MathJax 3's tex-svg build from cdnjs needs no fonts or stylesheets; test it in your screenshots. If it does not render, use plain HTML for formulas.
- The publisher must read the whole final HTML file before publishing it.
- Artifacts are private to the learner by default. Never publish something that imitates an organization (no university or Wikipedia logos or branding).
`

const NOTES = `
TASK (stage notes): write the day-2 study notes that the next agents turn into a page. Write two Korean files: R/day2/notes.md and R/day2/duckai-review.md.

SOURCES
- Slides: ROB/docs/로봇기초-2일차.pdf. Extract with pdftotext -layout -enc UTF-8 into your scratchpad. Find where section 3.8 ("관절이 남을 때: 여유 자유도") ends; class stopped there. Record the slide page range of each section. Look at a page with the Read tool only when a figure matters, at most eight pages in all: page images are expensive, and the first run of this stage used up the 5-hour limit in 12 minutes. If R/day2/ already holds partial files from that run, reuse what is right in them.
- Manuscript: SP/guide/web/vol3/03-kinematics.md (local copy of manuscript-vol3/chapters/03-kinematics.md). For b20_frames_plot.py, which the learner linked (UPSTREAM/v3c02/b20_frames_plot.py), also SP/guide/web/vol3/02-frames-rotations.md.
- Code: list API/v3c03 and fetch the raw files (RAW/v3c03/<name>), plus RAW/v3c02/b20_frames_plot.py and the chapter-2 helper modules it imports. Compare with ROB/src/03-kinematics and ROB/src/02-frames-rotations; the learner has edited some local files (their edits are their own notes), so list differences briefly. If the network fails, use the ROB copies and say so.
- Run every chapter-3 example up to b22 and b20_frames_plot.py from a scratch copy with RPY, and keep the printed output.
- duck.ai chats: ROB/docs/duck.ai/*.md, the learner's conversations with "GPT-6 Luna" about textbook files. The 11-16 file is large (about 1700 lines): grep the "User prompt N of M" headers and read selectively.

R/day2/notes.md: for each section from 3.1 to 3.8, in class order:
- the title as in the slides and the manuscript, the slide pages, the manuscript headings it covers
- the idea in plain Korean for someone who missed the lecture: intuition first, then the math, then the code. Explain every symbol. Work one numeric example by hand and check it against your run.
- every formula used, in TeX between $ signs, with the derivation steps the slides skip (for example the law-of-cosines step in 2-link IK, why atan2, how J comes from differentiating forward kinematics, why det J = 0 means a singularity, where the pseudo-inverse and damped least squares come from, what the null space does in a redundant arm)
- the section's example files: what each prints (from your run) and what each part does
- "교재에만 있음": manuscript content the slides leave out
- common mistakes and confusions (degrees vs radians, atan vs atan2, elbow-up vs elbow-down, row vs column of J, multiplying transforms in the wrong order, and others you find)
- three check questions with short answers
- which of these Wikipedia articles fits the section: Denavit–Hartenberg parameters, Law of cosines, Law of sines, Inverse trigonometric functions, Jacobian matrix and determinant, Euler–Rodrigues formula, Transformation matrix
Then: a part on b20_frames_plot.py (what it draws, how it connects to chapter 3); a part "3.8 다음" listing the next headings in the slides and the manuscript; and finally "위젯 제안": for each section one interactive widget a web page could show (inputs, what it draws, the exact formula, test values with expected outputs from your runs).

R/day2/duckai-review.md: for each user prompt in both chats: the date, the file or question, a two- or three-sentence summary of the answer, and a check of its main claims against the code, a run or the manuscript, each marked 맞음, 틀림 or 부정확 with the reason. End with the learner's recurring questions and confusions, because the page should answer them.
`

const ENGLISH = `
TASK (stage english): rewrite the textbook's chapter-3 code and chapter 2's b20_frames_plot.py in conventional English, verify every rewrite by running it, and save the results under R/en/.

SOURCE OF TRUTH: the upstream files. List API/v3c03 and fetch every .py file in it from RAW/v3c03/<name>; also fetch RAW/v3c02/b20_frames_plot.py and every chapter-2 helper module it imports. Keep the originals in your scratchpad under orig/ with their original folder names. If the network fails, use the ROB copies (git -C ROB show :src/03-kinematics/<name> gives the staged copy) and say so. R/day2/notes.md (written by the previous stage) may help you understand the code; read only what you need.

REWRITE RULES
- Same behaviour: same logic, same numbers, same figures. Only names, comments, docstrings and printed strings change. Do not refactor and do not change the math.
- PEP 8 naming: modules, functions and variables in lower_snake_case, constants in UPPER_SNAKE_CASE, classes in CapWords, ASCII only. Spell Greek letters (theta, alpha). Keep unit hints as suffixes (_deg, _rad) where the Korean name has 도 or 라디안.
- Use the names robotics code usually uses: q for a vector of joint angles where the text treats it so, J for a Jacobian, R for a rotation, T for a homogeneous transform, p for a position. Keep the frame-naming pattern exactly: T_방_로봇 becomes T_room_robot ("pose of robot in room"). Where a capital math name breaks ruff's N rules, keep the capital (it is the convention) and add "# noqa: N806" or the matching code on that line only.
- Module names: 회전도구 becomes rotation_tools (the learner already uses this name in ROB/src/02-frames-rotations). Choose consistent English names for 팔도구, 팔모델, 두링크, 야코비안도구 and any other Korean module, and update every import.
- Translate comments, docstrings and printed strings into short, natural English. Keep references such as "section 3.5".
- First line of each file: "# English rewrite of <upstream URL of the original file>".
- One glossary for all files, so the same Korean word always becomes the same English word.

VERIFY
- Run each original (from orig/) and each rewrite (from another scratch folder) with RPY, MPLBACKEND=Agg, cwd set to its own scratch folder, timeout 120 s. Extract the numbers from stdout with a regex; the two sequences must match exactly. Compare the files each run saves (translated names are fine; record the mapping). Scripts that need MuJoCo models or a display: run them if they work headless, otherwise say why not.
- Run ruff on R/en with the rule set of ROB/pyproject.toml ([tool.ruff.lint] extend-select), using ruff from RPY's environment if it is installed, else "uvx ruff". Fix naming and import findings in the rewrites; list findings that come from the original logic and leave them.

OUTPUT
- R/en/02-frames-rotations/ and R/en/03-kinematics/ with the rewrites (the learner's folder names).
- R/en/glossary.md (Korean): Korean name, English name, where used; module renames first.
- R/en/README.md (Korean, short): what the folder is, the naming rules, how it was verified, and a table with one row per file: numbers match (yes/no), saved files, notes.
`

const PAGE = `
TASK (stage page): build and publish the learner's day-2 study page, an interactive Korean walk through chapter 3 up to section 3.8.

INPUTS (written by earlier stages)
- R/day2/notes.md and R/day2/duckai-review.md
- R/en/ (verified English rewrites of the chapter-3 code), R/en/glossary.md, R/en/README.md

CONTENT
- Korean prose, English code. Sections 3.1 to 3.8 in class order, then "다음 시간" (the next headings), then "AI 답변 점검" built from duckai-review.md (what the chats got right or wrong, and answers to the learner's recurring questions).
- For each section: a one-line summary; the explanation (intuition, then math, then code); formulas with every symbol explained; at least one interactive widget from the notes' "위젯 제안", computed in JavaScript with the same formulas as the code; the section's English code in collapsible blocks, each with a link to the upstream original and the output of the verified run; under each code block the glossary rows for that file (Korean name in the slides, English name here), so the learner can match the slides; "교재에만 있음"; common mistakes; the check questions with answers hidden until clicked.
- Must-have widgets, when their section is in the notes: 2-link forward kinematics (θ1 and θ2 sliders, the arm drawing, x and y); the 2-link workspace; the DH chain of the 2-link arm (edit the table, see each 4x4 matrix and their product); 2-link analytic IK (drag the target, both elbow solutions, the law-of-cosines steps with numbers, a clear unreachable state); the Jacobian (finite difference vs analytic, and the hand-velocity arrow from joint speeds); Newton IK stepping one iteration at a time; singularity with det J as θ2 changes and the manipulability ellipse; pseudo-inverse vs damped least squares near a singularity (λ slider); joint limits; the redundant 3-link arm with a slider that moves the arm along the null space while the hand stays still.
- A table of contents that stays reachable on desktop and phone. A glossary of terms (Korean, English).
- Wikipedia articles appear only as links here; the next stages translate them.

BUILD
- Sources in R/day2/page/: CSS, JS and content files plus a build script run with PY that inlines them and the code files from R/en into one file, R/day2/page/kinematics.html. Read the code from R/en at build time; never hand-copy it.
- Test the JS math in node for each widget against values from RPY runs of the R/en code (forward kinematics, IK both elbows, Jacobian, DLS, null-space motion keeps the hand still to 1e-9). Keep the test as R/day2/page/test_math.js.
- The next stage (runner) will make each code block run inside the page with a self-hosted Python runtime (Pyodide), because the learner wants the English code to run in the artifact. Prepare for it: render each code block from its R/en file with a data-file attribute holding its path relative to R/en, put the verified output in its own element with a data-output-for attribute, and keep the code-block rendering in one JS function. Do not add Pyodide yourself.
- Screenshot the built page with Edge headless at 1280 px and at 400 px wide, view the images, and fix layout problems.

PUBLISH
- Publish R/day2/page/kinematics.html as a new artifact (icon "robot", a one-sentence Korean description, a short distinctive Korean <title>).
- Write R/published.json as {"day2": {"url": "...", "file": "<absolute path>", "published": "2026-11-17"}} (merge with existing keys).
`

const RUNNER = `
TASK (stage runner): make the English code on the day-2 page run inside the page. The learner's words (2026-11-17): the Korean source code on this computer is only a reference for producing the English source code that runs in the artifact, and the computer's source code must be left exactly as it is. So never modify ROB or any Korean source file anywhere; work only in R and in the files this task names.

CONTEXT
- The previous stage built the day-2 page from R/day2/page/ (build script and sources), with code blocks read from R/en/ (each block carries a data-file attribute and its verified output a data-output-for attribute), and published it. The URL is in R/published.json under "day2".
- Viewer rules (from the Artifact tool): scripts load only from five CDN hosts; fetch or XHR to any outside host is blocked, including a library's own runtime fetches; files published with the artifact through the publish "files" parameter are served next to the page, so same-origin fetches of them should work. Limits: 15 MB per binary file, 16 MB per text file, 255 files and 64 MB per publish, 511 files and 256 MB per version; standard web media types only (pass contentType for extensions such as .whl, .wasm, .zip, .tar). Whether the viewer allows WebAssembly is not documented.

DO
1. Self-host Pyodide. Pick a release at least two weeks old (one you knew before this task is fine). Download into R/day2/page/pyodide/ the core files (loader, pyodide.asm.js, pyodide.asm.wasm, python_stdlib.zip, pyodide-lock.json) and the packages for numpy and, if the total fits the limits, matplotlib with every dependency pyodide-lock.json lists for it. Check each file against the limits. Add the line "robotics/day2/page/pyodide/" to SP/.gitignore so these files stay out of git.
2. Page: give each English code block an editable code area, a "실행" button and a "원래대로" button. On the first click load Pyodide from the same-origin files (indexURL relative to the page), write the English helper modules from R/en into Pyodide's file system so imports work, run the block with stdout and stderr captured, and show the live output under the block next to the verified output so the learner can compare. Matplotlib: use the Agg backend; after the run show every PNG the script saved, and any figure still open, as images. Show a Korean loading message, since the first load takes a while. Scripts that need MuJoCo cannot run in Pyodide: give them no Run button and say why.
3. Fallback: if WebAssembly or the same-origin fetch is blocked, or loading takes too long, say in Korean that Python cannot run in this view and keep the verified output. The page must stay fully usable without Pyodide.
4. Test locally: serve a scratch copy of the built folder with python -m http.server, drive the installed Microsoft Edge headlessly (for example Playwright run through uv with channel "msedge", or the Chrome DevTools Protocol from node), add a CSP meta tag in the scratch copy that mimics the viewer rules above plus 'wasm-unsafe-eval', and press Run on at least three examples: one that prints numbers, one that uses numpy.linalg, one that saves a matplotlib figure. The live numbers must equal the verified output. Then remove 'wasm-unsafe-eval' from the scratch CSP and confirm the fallback message appears.
5. Publish: Artifact "read" the day-2 URL first (you did not publish it in this session), then publish the rebuilt page with the same url and the Pyodide files through the files parameter (published path mapped to source file; split into several publishes to the same url if one would pass the per-publish limits). Read the final HTML before publishing.
6. In open_issues say that the learner must check once in the real viewer that "실행" works, because the viewer cannot be tested from this machine, and what the page shows if it does not.
`

const RUNNER_PUBLISH = `
TASK (stage runner_publish): publish the runnable version of the day-2 page. The runner stage built and tested it locally but could not publish it: reading both the live page and the new page in full did not fit in what was left of its context. You start fresh, so you have room. Do nothing else.

FACTS
- Live page: the URL in R/published.json under "day2". New page: R/day2/page/kinematics.html (built by R/day2/page/build.py). It has a "실행" button per example and loads Pyodide from files published next to it.
- The Pyodide files are in R/day2/page/pyodide/ (19 files, about 39 MB, largest 13.3 MB). R/day2/page/publish_files.json lists them. Check that it gives each file's published path and source, and set a contentType where the extension is unusual (.wasm application/wasm, .zip application/zip, .whl application/zip, .tar application/x-tar, .json application/json, .js text/javascript). The answer-key stage found that a .py supporting file was served only after an explicit contentType (text/plain).

DO
1. If a source file in R/day2/page/ is newer than kinematics.html, rebuild with build.py (PY) first; otherwise publish the file as it is.
2. Artifact "read" the live URL and read every line of what comes back; the tool requires this before an update to an artifact this session did not publish. Then read the whole of R/day2/page/kinematics.html. Read in large chunks and print nothing else large.
3. Publish kinematics.html with the same url and the Pyodide files through the files parameter. If one publish would pass the limits (255 files, 64 MB), split it into several publishes to the same url.
4. Check with Artifact list_files that every Pyodide file is there with the right size and type.
5. Set "runner_published": "<date>" inside the "day2" entry of R/published.json, keeping the other keys.
6. In open_issues, say that the learner must press "실행" once in the real viewer, because it cannot be tested from this machine.
`

const WEB_PUBLISH = `
TASK (stage web_publish): republish the day-2 page at its current URL as a web build, which is the new page without the in-page Python runner. The artifact service cannot serve the Python runtime: the runner_publish stage found that .zip and .whl supporting files are refused, and unpacked they would be 3,298 files against a limit of 511 per page. So the runnable page is used only on the learner's computer through R/day2/page/serve.py. The learner chose this on 2026-11-24. Today is 2026-11-24; the COMMON text above was written on 2026-11-17. Do nothing else.

FACTS
- Live page: the URL in R/published.json under "day2" (version 1794920452-4e37, 2962 lines, published before the runner existed). Local runnable page: R/day2/page/kinematics.html (3372 lines), built by R/day2/page/build.py from page.template.html, content/, style.css, math.js, widgets.js, page.js and runner.js. Compared with the live page it adds the runner (runner.js, Pyodide from pyodide/), editable code blocks with "실행" and "원래대로" buttons, the rotation_tools helper for 02-frames-rotations, and four wording fixes.
- R/day2/page/serve.py serves that folder on 127.0.0.1, labels the page UTF-8 and opens the browser. Tested on 2026-11-24 from a copy holding only kinematics.html, pyodide/ and serve.py: four examples (printed numbers, numpy.linalg, a matplotlib figure, scipy) matched their verified output. Double-clicking kinematics.html cannot run Python, and plain python -m http.server garbles the Korean text.
- kinematics.html must keep working exactly as it does; the learner uses it locally.

DO
1. Add a web mode to the build: "build.py --web" (run with PY) writes R/day2/page/kinematics.web.html, and the default build still writes kinematics.html byte for byte as before (compare hashes before and after). The web build has no runner.js, no Pyodide or jsDelivr reference, no "실행" or "원래대로" button, no editable text area and no live-output area. Each example shows its code read-only and its verified output, as the live page does, and the web build keeps the rotation_tools helper and the four wording fixes. Use a build-time switch rather than CSS hiding, so no dead code ships.
2. Add one short Korean note where the examples begin, not on every block. It says that the examples can be run on the learner's own computer: copy kinematics.html, the pyodide folder and serve.py from self-study/robotics/day2/page together, run "python serve.py" in that folder (Python 3 only, nothing to install), and press "실행" under an example. Double-clicking the file does not run Python. claude.ai cannot run them because the service does not serve the Python runtime files. Follow the Korean style rules.
3. Test the web build with Edge headless (see how G/look.py takes screenshots): desktop and 400 px wide, light and dark. Check that there are no console errors, the MathJax formulas render, the widgets still work, no element has the class run-btn or src-edit, and the note shows. Diff the web build against the saved live copy and list every change in your summary. Only these are expected: the wording fixes, the rotation_tools helper, the note, and the code-block markup if it changed. Give a reason for anything else.
4. Artifact "read" the live URL (the tool requires a read before updating an artifact this session did not publish). Read the whole kinematics.web.html before publishing.
5. Publish kinematics.web.html to the same url with no supporting files and no icon, keeping the page's <title>. Never use force. Then Artifact "read" the url again and confirm that the published page is the new one (no run-btn, the note present).
6. In R/published.json, inside the "day2" entry, set "web_republished": "2026-11-24" and "local_runner": "R/day2/page/serve.py", keeping the other keys.
7. In open_issues, list anything you could not check.
`

const SOLUTIONS = `
TASK (stage solutions): let the learner reach the answer key of their self-study guide from the cloud (claude.ai on any device, and Claude Code cloud sessions) without putting it into the git repository.

FACTS
- The answer key is G/solutions.py, G/verify.py, G/crosscheck.py and G/lessons/. These are git-ignored on purpose and stay out of the repository.
- G/lessons/ holds saved Programmers problem pages. Never publish anything from it: problem statements are copyrighted, and the guide uses titles and links only.
- The guide's problems with titles and links: G/ladder.json (and SP/data/programmers_kit.json).

DO
1. Read solutions.py, verify.py and crosscheck.py in full. Find out what verify.py and crosscheck.py need to run (lessons/? ladder.json?). Run them with PY from G and record a short summary of the output.
2. Build the page in G/edge-solutions/ (confirm with git check-ignore -v that the folder is ignored): Korean UI, the ladder's steps in order, and for each problem its title, its Programmers link and its solution code from solutions.py (unchanged English code), hidden behind a "풀이 보기" button so the learner tries first. A search box. No problem statements. If solutions.py holds solutions for problems not in the ladder, include them in a last group.
3. Publish it as a new artifact (icon "key", a short Korean <title> such as "정답 풀이") and attach solutions.py, verify.py and crosscheck.py as supporting files under the published paths files/solutions.py, files/verify.py, files/crosscheck.py (the files parameter), so a cloud session can fetch them.
4. Prove the round trip: Artifact list_files on the new URL, then read_file files/solutions.py, and compare it byte for byte with G/solutions.py.
5. Add the URL to G/published.json under a new key "solutions" (keep the other keys).
6. Put in your summary, in Korean, the exact steps a Claude Code cloud session follows to get the files and run the checks, and what it cannot do without lessons/. The main session will copy these steps into HANDOFF.md.
`

const WIKI = `
TASK (stage wiki): translate the Wikipedia articles the learner listed into Korean and publish them as one interactive study page.

ARTICLES
- https://en.wikipedia.org/wiki/Denavit%E2%80%93Hartenberg_parameters
- https://en.wikipedia.org/wiki/Law_of_cosines
- https://en.wikipedia.org/wiki/Law_of_sines
- https://en.wikipedia.org/wiki/Inverse_trigonometric_functions
- https://en.wikipedia.org/wiki/Jacobian_matrix_and_determinant
- https://en.wikipedia.org/wiki/Euler%E2%80%93Rodrigues_formula
- https://en.wikipedia.org/wiki/Transformation_matrix
- https://en.wikipedia.org/wiki/Gimbal_lock (sent later by the learner; a chapter-2 topic on Euler angles, see b11_gimbal.py in UPSTREAM/v3c02 and SP/guide/web/vol3/02-frames-rotations.md)
Fetch each article's wikitext with curl (https://en.wikipedia.org/w/index.php?title=<title>&action=raw) and its current revision id and timestamp with the API (action=query&prop=revisions), into your scratchpad. Work from those files.

SCOPE
- Translate faithfully into Korean, sentence by sentence: the lead and every section a robotics beginner needs for chapter 3 (forward kinematics, DH parameters, inverse kinematics, the Jacobian, rotations and transforms) and, for Gimbal lock, chapter 2 (Euler angles). Keep every formula (TeX) and any code (English). Do not summarize these sections.
- For each section you leave out (history, advanced proofs, long identity lists, generalizations far beyond the course), list its heading with one Korean line on what it contains. Nothing is dropped silently.
- If the whole set does not fit, finish articles in this order and list the rest in open_issues: Transformation matrix, Denavit–Hartenberg parameters, Law of cosines, Inverse trigonometric functions (atan2 first), Jacobian matrix and determinant, Gimbal lock, Euler–Rodrigues formula, Law of sines.
- Use the Korean terms of R/day2/notes.md where they exist, with the English term in parentheses on first use.
- Small interactive demos (vanilla JS) where they help: the law of cosines on a triangle you can drag (c² = a² + b² − 2ab cos γ, with the 2-link IK case marked); the law of sines with the circumcircle; atan vs atan2 on the unit circle (why IK uses atan2); one DH row as four steps (rotate θ about z, move d along z, move a along x, rotate α about x); the Rodrigues / Euler–Rodrigues rotation of a vector about an axis; the Jacobian as the best linear approximation (zoom into a nonlinear map); composing 2D homogeneous transforms; a three-ring gimbal driven by yaw, pitch and roll sliders that shows two axes lining up at pitch ±90°.
- Where a concept is used in class, link to the day-2 page (its URL is in R/published.json, key "day2").

LICENSE
- Wikipedia text is CC BY-SA 4.0. Every article block shows the original title and URL, the revision id and its date, "CC BY-SA 4.0" with a link to the license, a note that this is an unofficial Korean translation, and that the translation is shared under the same license.

BUILD AND PUBLISH
- Sources in R/wiki/ with a build script (PY) that produces R/wiki/wiki-ko.html. Screenshot it with Edge headless at 1280 px and 400 px and fix layout problems.
- Publish as a new artifact (icon "book", a one-sentence Korean description) and add {"wiki": {"url", "file", "published"}} to R/published.json.
`

const MATERIALS = `
TASK (stage materials): translate the reference materials the learner collected into Korean, connect them to Modern Robotics (Northwestern University), which the learner named, and publish one interactive study page.

SOURCES
- ROB/docs/materials/: ECE470Lec5-2.pdf, Homogeneous.pdf, homogeneous_matrices.pdf, mit18_s096iap23_lec03.pdf, robotics05dh.pdf, rodrigues.pdf, homogeneous-transformation-matrices_notation.png. Identify each: title, author, institution, course, date, license if stated, page count. Extract text with pdftotext; view pages with the Read tool where figures or formulas carry the meaning (pdftotext garbles math), but keep page images to about 25 pages in all, because they are expensive.
- Modern Robotics (Lynch and Park): SP/guide/web/mr/hades.html and site.html are local copies of the book's pages; G/robotics.json already maps some chapters. Find the chapters and sections that match day 2 (rigid-body motions and homogeneous transforms, exponential coordinates and Rodrigues' formula, forward kinematics and the DH appendix, velocity kinematics and singularities, inverse kinematics and redundancy). List them with Korean titles, what each covers, and links to the book PDF and the videos. Do not translate the book itself.

SCOPE
- Each document is someone's course material (check the license; MIT OpenCourseWare uses CC BY-NC-SA). This page is a private study aid for one learner. For each document give a faithful Korean rendering of its content, section by section: explanations, definitions, worked examples and every formula. Redraw needed diagrams as simple SVG or widgets instead of copying images. Keep code in English. Label each document block "비공식 한국어 학습 번역" with full attribution and a link to the original when you can find one (otherwise say it came from the learner's folder).
- Where a document's notation differs from the course textbook (standard vs modified DH, which axis comes first, row vs column vectors, angle order, radians vs degrees), add a short Korean box "교재와 다른 점". These differences are a likely source of the learner's confusion. Use R/day2/notes.md and SP/guide/web/vol3/03-kinematics.md for the textbook side.
- If everything does not fit, work in this order and list the rest in open_issues: the Modern Robotics map, robotics05dh.pdf, ECE470Lec5-2.pdf, Homogeneous.pdf, homogeneous_matrices.pdf, the notation PNG, rodrigues.pdf, mit18_s096iap23_lec03.pdf.
- Interactive demos where they help, for example: DH frames step by step for a 2-link or 3-link arm, composing homogeneous transforms, Rodrigues' formula, and the Jacobian of a polar-to-Cartesian map if the MIT notes use one. Do not duplicate the Wikipedia page's demos (R/wiki/) without reason.
- Use the Korean terms of R/day2/notes.md. Link to the day-2 page and the Wikipedia page (R/published.json) where a concept is explained there.

BUILD AND PUBLISH
- Sources in R/materials/ with a build script (PY) that produces R/materials/materials-ko.html. Screenshot at 1280 px and 400 px and fix layout problems.
- Publish as a new artifact (icon "book", a one-sentence Korean description) and add {"materials": {...}} to R/published.json.
`

const GUIDE = `
TASK (stage guide): bring the robotics part of the learner's guide "혼자 푸는 사다리" up to day 2, link the new pages, and republish the guide.

READ FIRST: SP/HANDOFF.md, the sections "수업 진도와 자료" and "다시 만들고 검사하는 법". The robotics part is generated by G/gen_robotics.py into G/robotics.json, checked by G/check_robotics.py, and shown in the 로봇까지 tab. You may edit files in G for this task.

DO
1. In gen_robotics.py update the class-progress card and the "now" marker: day 1 (2026-11-16) chapters 1 and 2; day 2 (2026-11-17) chapter 3 up to section 3.8 and b22_redundant.py. Take titles from the slides (ROB/docs/로봇기초-2일차.pdf via pdftotext) and R/day2/notes.md.
2. Add links to the pages in R/published.json: the day-2 study page, the Wikipedia translations, the materials translations. Mention the English code folder as a repository path (self-study/robotics/en); it is not on the web. Never link the answer-key page from the guide.
3. Extend check_robotics.py so every new statement is checked against its source, the way the existing checks work.
4. Run the whole gate from HANDOFF (data, all checks, build.py, node smoke.js) and look.py screenshots of the 로봇까지 tab at desktop width and at 400 px. Fix failures.
5. Publish: read the guide URL from G/published.json with Artifact action "read", compare the live page with the G/edge-published/ copy, read every part of the new page that changed, publish with the same url (do not pass capabilities), and refresh the edge-published copy.
6. After the publish succeeds, add "guide_day2": "<date of the publish>" to R/published.json, keeping the other keys. The automatic-resume script SP/workflow/day2_status.py uses it to see that this stage is done.
`

const REVIEW = `
TASK (stage review): adversarially check the new pages, fix what is wrong, and republish each changed page to its same URL.

PAGES (URLs and files in R/published.json)
- day2: the study page from R/day2/page/. Check all of it. Try to refute every formula, number and claim. Recompute each widget's math for five random inputs in node against RPY runs of the R/en code. Check statements against the manuscript (SP/guide/web/vol3/03-kinematics.md) and the slides (pdftotext of ROB/docs/로봇기초-2일차.pdf). Check that every code block equals its R/en file. Check the Korean copy rules and the 400 px layout (Edge headless screenshot).
- wiki and materials: sample at least three translated sections per page and compare them with the source sentence by sentence (meaning, omissions, formula transcription). Check the attribution and license blocks and that every left-out section is listed.
- R/en: spot-check five rewrites against their originals for behaviour changes.
- The day-2 page runs its code with Pyodide files published next to it (stage runner; see R/day2/page). A publish that leaves files out keeps them; never pass null for them. After changing the page, press one Run button locally the way the runner stage tested it.

FIX AND REPUBLISH
- Fix in the sources and rebuild. For each changed page: Artifact "read" its URL first (you did not publish it in this session), then publish the rebuilt file with that url, after reading the whole final file.
- Write R/review.md (Korean): every fix (page, what was wrong, what it is now) and what is left open. Return the same in checks and open_issues.
`

const OUT = {
  type: 'object',
  properties: {
    summary: { type: 'string', description: 'What was produced and the headline results, in a few sentences' },
    files: { type: 'array', items: { type: 'string' }, description: 'Absolute paths of files written or changed' },
    urls: { type: 'array', items: { type: 'string' }, description: 'Artifact URLs published or updated; empty if none' },
    checks: { type: 'array', items: { type: 'object', properties: { name: { type: 'string' }, result: { type: 'string' } }, required: ['name', 'result'] } },
    open_issues: { type: 'array', items: { type: 'string' }, description: 'Anything unverified, failing, left out, or needing a human decision' },
  },
  required: ['summary', 'files', 'urls', 'checks', 'open_issues'],
}

const skip = (args && Array.isArray(args.skip)) ? args.skip : []
// args.effort, when given, overrides every stage's effort (the learner asked for 'max' on 2026-11-23)
const effortOverride = (args && typeof args.effort === 'string') ? args.effort : null
const results = {}

async function stage(key, title, prompt, opts) {
  if (skip.includes(key)) { log('skipped: ' + key); results[key] = 'skipped'; return 'skipped' }
  const r = await agent(COMMON + prompt, Object.assign({ model: 'opus', label: key, phase: title, schema: OUT }, opts, effortOverride ? { effort: effortOverride } : {}))
  results[key] = r
  log(key + (r ? ': ' + String(r.summary || '').slice(0, 240) : ': no result'))
  return r
}

const notes = await stage('notes', 'Notes', NOTES, { effort: 'high' })
if (!notes) return { stopped: 'notes produced no result', results }
const en = await stage('english', 'English code', ENGLISH, { effort: 'medium' })
if (!en) return { stopped: 'english produced no result', results }
const page = await stage('page', 'Day-2 page', PUB_HEAD + PAGE, { effort: 'high', agentType: 'general-purpose' })
if (page && page !== 'skipped' && JSON.stringify(page.open_issues || []).includes('Artifact tool not available')) {
  return { stopped: 'workflow agents have no Artifact tool; publish from the main session', results }
}
await stage('runner', 'Runner', PUB_HEAD + RUNNER, { effort: 'high', agentType: 'general-purpose' })
await stage('runner_publish', 'Runner publish', PUB_HEAD + RUNNER_PUBLISH, { effort: 'medium', agentType: 'general-purpose' })
await stage('web_publish', 'Web publish', PUB_HEAD + WEB_PUBLISH, { effort: 'max', agentType: 'general-purpose' })
await stage('solutions', 'Answer key', PUB_HEAD + SOLUTIONS, { effort: 'medium', agentType: 'general-purpose' })
await stage('wiki', 'Wikipedia', PUB_HEAD + WIKI, { effort: 'high', agentType: 'general-purpose' })
await stage('materials', 'Materials', PUB_HEAD + MATERIALS, { effort: 'high', agentType: 'general-purpose' })
await stage('guide', 'Guide', PUB_HEAD + GUIDE, { effort: 'medium', agentType: 'general-purpose' })
await stage('review', 'Review', PUB_HEAD + REVIEW, { effort: 'high', agentType: 'general-purpose' })
return results
