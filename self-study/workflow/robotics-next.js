export const meta = {
  name: 'robotics-next',
  description: 'What is left of the self-study integration after site version 27, in waves of parallel stages with disjoint write scopes: team-project day 6, chapters 5 and 6 rerun in the ROS 2 container, the third report as a page, study sets for chapters 8 to 10, two site joins, independent checks, the guide and a final publish',
  whenToUse: 'Resume with the same args (robotics-next.args.json) and resumeFromRunId; see AUTO_RESUME.md',
  phases: [
    { title: 'Wave 1: day 6, chapters 5-6, third report' },
    { title: 'Wave 2: join A' },
    { title: 'Wave 3: check A and notes 8-10' },
    { title: 'Wave 4: English code 8-10' },
    { title: 'Wave 5: pages 8-10' },
    { title: 'Wave 6: join B' },
    { title: 'Wave 7: checks 8-10' },
    { title: 'Wave 8: final' },
  ],
}

// Written 2026-12-02 by the main session. The learner asked that day for parallel subagents "under the condition
// that results stay accurate and no tokens are wasted", and for automatic resumption after usage resets.
// How the conditions are met:
// - Stages that run at the same time have disjoint write scopes. Everything shared (the site kit, site/out, the
//   course index, published.json, the shared glossary, publishing) belongs to one serial stage at a time.
// - Waves of at most four stages, each wave awaited as a whole (parallel()), so that agent() calls are made in the
//   same order on every run and a resumed run finds its finished calls in the cache. No retries inside a wave and no
//   records that stand in for calls: both would shift the order. A stage that finished its work but was cut off
//   before its report finds "complete" in its progress file and returns at once.
// - If a stage of a wave returns nothing (a usage limit or an error), the run stops after that wave and reports
//   RUN_STATE_STOPPED. AUTO_RESUME.md says how the main session resumes it; next_status.py counts attempts and
//   reports STUCK instead of resuming a stage that failed four times.

const SP = 'C:/opt/sesac/machine-learning-self-study/self-study'
const R = SP + '/robotics'
const G = SP + '/guide'
const ROB = 'C:/opt/sesac/robotics'
const PROJ = 'C:/opt/sesac/robo-cleaner'
const PY = 'C:/opt/sesac/machine-learning/.venv/Scripts/python.exe'
const SCRATCH = 'C:/Users/user/AppData/Local/Temp/claude/eb51a92f45bdad13/89e07bf3-e3c7-4612-aa56-4f2c2ba39594/scratchpad'
const RENV = SCRATCH + '/rob-env/.venv/Scripts/python.exe'
const WORK = SCRATCH + '/next'
const PROG_DIR = SP + '/workflow/progress'
const SITE_URL = 'https://claude.ai/code/artifact/6bb4fdba-0d78-4ee1-a976-0da73773178a'
const TODAY = (args && typeof args.today === 'string') ? args.today : '2026-12-02'

const prog = (key) => PROG_DIR + '/' + key.replace(/:/g, '-') + '.md'

const COMMON = `
CONTEXT (you have no other context; CLAUDE.md is injected and stays in force)
- The learner is an adult Korean student in the SeSAC robotics bootcamp "로봇을 움직이는 AI 개발자" (2026-09 to 2027-03), aiming at AI robotics work (motion planning, path search, SLAM). Learner-facing text is Korean in the polite 합니다 style with the copy rules of CLAUDE.md; code is English.
- What this work is for, in the learner's words of 2026-12-01: "산발적으로 흩어진 내용과 Artifacts 를 서로 관련 있는 내용끼리 모으는 목적이기 때문에, pdf 교안을 완전 똑같이 빼다 박을 필요 없이 내용만 인식하고난 뒤 잘못된 내용을 교정한 문자열을 생성해도 좋음". So gather related content and link it. A source need not be copied exactly: take in what it says and write clean text in which errors are corrected, keep facts with their primary source, and record where the source itself was wrong. Checks are samples, not proofs of identical copies.
- The site 로봇 수업 자습서 is one artifact (${SITE_URL}): the course index is its main page, the study pages are supporting pages. At the start of this run it is version 27 (1796150816-6f51, 270 files). CLAUDE.md (sections "The site" and "Lecture slides in the site") says how it is built; SP/site/README.md says how a page joins.
- The class record is R/course-index/data.json (days, decks, chapters). Book chapters and class days: 1-2 on 11-16, 3 on 11-17, 4 on 11-18, 5 on 11-19, 6 on 11-20 and 11-23, 7 on 11-23 to 11-25 (로봇 기초); 8 (Kalman filter) on 11-25 and 11-26, 9 (vision) on 11-30 and 12-01, 10 (human pose) on 12-01 (로봇 추정과 제어); team-project days 1 to 5 between 11-23 and 11-30. This run started on ${TODAY} and may be resumed on later days after usage limits: run the date command when a date matters.
- The learner's own project PROJ = ${PROJ} is a public GitHub repository. Read it if you need to; never write into it (the main session syncs drafts into it).

THIS RUN
- Stages run in waves of up to four at the same time, each in its own write scope (your task names it). Never write outside your scope. Never rebuild SP/site/out, never publish, and never edit the shared files (SP/site/*, R/course-index/*, R/published.json, R/en/glossary.md, SP/decks/*, R/lab/*) unless your task says so: the join and final stages own them.
- Never run git commands that change anything. The main session commits.

FOLDERS AND TOOLS
- SP = ${SP}, R = ${R}, G = ${G} (the guide; read-only except for stage site:final), ROB = ${ROB} (the course repository; read-only; the class version of a file is git -C ROB show HEAD:<path>; never run its scripts in place; copy what you need into your scratch folder ${WORK}/<your stage key with ":" written as "-">).
- Slide text: SP/decks/data/<id>.json (pages[n-1].text). Look at slide pictures (SP/decks/img/<id>/sNN.webp, ten slides stacked per file) only where a figure, a table or a screenshot carries the meaning, several slides to a sheet.
- The textbook manuscript, chapter by chapter: G/web/vol3/<NN-name>.md.
- Python: PY = ${PY} for stdlib scripts. RENV = ${RENV} is one shared course environment built from ROB's uv.lock (Python 3.14, numpy, scipy, matplotlib, mujoco 4.0.1, opencv-contrib 5.1, torch 2.15 cu134, torchvision 0.29). Use it for course code and never install anything into it; if you need another package, make a venv of your own in your scratch folder and say so. If RENV is missing, rebuild it as ${SCRATCH}/rob-env/README.txt says. Set PYTHONIOENCODING=utf-8, PYTHONDONTWRITEBYTECODE=1 and MPLBACKEND=Agg.
- ROS 2 runs in WSL Docker with the images python-book-ros:lyrical and python-book-ros:lyrical-sys (MuJoCo 3.17.0). CLAUDE.md, section Environment, says how to call them from the Bash tool: mount scratch copies only, always --rm, never -it, leave every image and container you did not create alone.
- Pages are checked in headless Edge (R/ch4/page/check_page.js for a built page, SP/site/check_site.js for the site).
- Never open anything under C:/opt/sesac2026/members or C:/opt/sesac/exercise/members (also not as /mnt/c/... in WSL), and never list C:/opt/sesac2026.
- Facts come from the slides, the manuscript, the source code or a run you did. Report what failed plainly.

WORKING UNDER THE USAGE LIMIT
- A usage limit can stop you at any moment; your stage then starts again from the top with this same prompt after the reset. So your progress file PROG (path in your task) is where you continue from: read it first if it exists. If it says that the stage is complete, check the files its last entry names and return your report at once. Otherwise create it in your first minutes and append one line after every step: what is done, which files, what is next.
- Save work in files as you go, so that a stop leaves something usable.
- Token thrift: never print large files; read only the parts you need; do not redo work that is saved; checks are samples.
`

const PUBLISH = `
PUBLISHING TO THE SITE (only stages whose task says to publish)
- Artifact action "read" on ${SITE_URL} once, then "list_files" once. Publish SP/site/out/index.html as file_path with url = that address, plus only the files you add or change (map form with root SP/site/out; contentType text/html for pages and image/webp, image/png, image/svg+xml, application/json or text/javascript as fits). A file you leave out stays as it is. A publish without url creates a second artifact that cannot be deleted: never do that. Do not pass capabilities.
- One publish sends at most 255 files and 64 MB; a version holds at most 511 files and 256 MB.
- Read before you publish: a new page in full (in parts), a changed page as a complete diff against its live version.
- After publishing, fetch three of the files you sent with read_file and compare them with SP/site/out. Record the version id in your STATE section.
- Nobody can open the claude.ai viewer from here: list in open_issues what only the learner can check there, with what to click and what should happen.
`

const CH = {
  ch8: {
    book: '8장', full: '센서와 칼만 필터: 흔들리는 숫자에서 진짜 값 찾기', course: '로봇 추정과 제어 1일차', sessions: '1~5차시',
    days: '2026-11-25 (sessions 1 to 3, in the morning after hardware session 25) and 2026-11-26 (sessions 4 and 5, morning)',
    src: '08-kalman', md: '08-kalman.md',
    decks: 'est (추정과제어_1일차_보강.pdf, 74 pages, the edition the class used; sessions 1 to 5 start at pages 3, 16, 31, 46 and 60) and est0 (the first edition, 64 pages, with no class record). In est the PDF draws letters as text: a formula line can have its letters out of order in the text, so read the picture for formulas',
    note: 'The classroom lab zip holds 25 examples of this chapter; inside the site they open on the page labcopy. Several examples build MuJoCo scenes (바퀴장면.py, 흔들판.py).',
  },
  ch9: {
    book: '9장', full: '로봇 비전: 카메라로 세상을 재기', course: '로봇 추정과 제어 2일차', sessions: '6~8차시',
    days: '2026-11-30 (sessions 6 and 7 by the learner\'s report; they named page 31 of the revised deck and b16_aruco_distance.py as the end, which do not agree: page 31 is the session-7 quiz and b16 is on pages 39 and 48; this is still open) and 2026-12-01 (the class covered the deck vision2)',
    src: '09-robot-vision', md: '09-robot-vision.md',
    decks: 'vision2 (추정과제어_2일차_20261201_보충 자료 추가.pdf, 95 pages, the newest edition: use it as the main deck; sessions 6 to 8 start at pages 4, 20 and 37; pages 12, 42 and 57 are new in it), vision (the revised edition the class used on 11-30, 86 pages; sessions 6 to 8 at pages 4, 19 and 36) and vision0 (the first edition, 69 pages). Mention an earlier edition only where it matters. vision and vision2 draw letters as text: read the picture for formulas',
    note: 'The examples use OpenCV (ArUco is in opencv-contrib), MuJoCo scenes (비전장면.py) and one torchvision model (b18_detector.py, which downloads weights).',
  },
  ch10: {
    book: '10장', full: '사람 자세와 동작 추정: 로봇이 사람을 읽는 법', course: '로봇 추정과 제어 2일차', sessions: '9~10차시',
    days: '2026-12-01',
    src: '10-human-pose', md: '10-human-pose.md',
    decks: 'vision2 (sessions 9 and 10 start at pages 58 and 75; pages 63, 76, 79, 82 and 84 are new in this edition) and vision (sessions 9 and 10 at pages 54 and 70). Read the picture for formulas',
    note: 'b05_detect_photo.py and b06 use torchvision keypoint R-CNN with pretrained weights, and may download a photo: download into your scratch folder; if a download fails, say so and use the synthetic examples. Never put a photo of a real person on the page; use the synthetic and MuJoCo scenes.',
  },
}

const NOTES = (k, c) => `
TASK (stage ${k}:notes): write the Korean study notes for book ${c.book} "${c.full}" (${c.course}, ${c.sessions}; class days ${c.days}). Output: R/${k}/notes.md and R/${k}/STATE.md (short: what is done, what the next stages need). Write scope: R/${k}/ and your scratch folder. PROG = ${prog(k + ':notes')}.
SOURCES
- Slides: ${c.decks}.
- Manuscript: G/web/vol3/${c.md}. It may cover more than the class did; follow the class and say what the manuscript adds.
- Code: ROB/src/${c.src}/ in its class version (git -C ROB show HEAD:src/${c.src}/<file>; list the names with git -c core.quotepath=false -C ROB ls-tree --name-only HEAD src/${c.src}/). Uncommitted or untracked files there are the learner's own practice: mention them, explain the class version.
- ${c.note}
- Models: R/ch5/notes.md and R/ch7/notes.md, the latest chapter notes. Match their depth, tone and layout: one "## NN차시 <title>" section per session, because the page build turns each into a page section.
WRITE
- Assume the lecture was too fast. For each session: the problem it solves, the key ideas with the steps the slides skip, every formula in TeX between $ signs with its derivation, and each example program (what it does, what to look at in its output, common mistakes). Cite slides as "교안 N쪽" and name the deck once at the top of each section.
- Run every example you discuss from a scratch copy with RENV (the class version) and quote the real output. Save each run as ${WORK}/${k}/orig/<file>.txt with its figures beside it, and list them in R/${k}/STATE.md: the English-code stage compares its rewrite with them instead of running the originals again. Say which examples could not run and why.
- Where the slides, the manuscript and the code disagree or are wrong, write the corrected statement and add the case to a list "교안과 다른 곳" in STATE.md.
- End with a glossary (Korean term, English term), the example files grouped by session with one line each, and self-check questions with their answers in a separate section.
- Write the file early and extend it.
`

const ENGLISH = (k, c) => `
TASK (stage ${k}:english): rewrite the example code of book ${c.book} (ROB/src/${c.src}/, class version) in conventional English and verify it by running. Output: R/en/${c.src}/ with the rewritten files; R/en/${c.src}/README.md in Korean (one line per file grouped by session, the Korean-to-English file map, how to run, what could not run here); R/en/${c.src}/outputs/ with the verified outputs (<file>.txt and figures); R/en/${c.src}/glossary-additions.md with the new terms as rows in the form of R/en/glossary.md (stage site:joinB merges them: three stages run at once and R/en/glossary.md is shared); and one line in R/${k}/STATE.md. Write scope: R/en/${c.src}/, R/${k}/STATE.md and your scratch folder. PROG = ${prog(k + ':english')}.
RULES
- Read R/${k}/notes.md and R/${k}/STATE.md first. Models: R/en/07-hardware/ (its README.md and outputs/) and R/en/glossary.md (read-only for you).
- Every file starts with the line "# English rewrite of <source>", where <source> is the textbook upstream https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c${c.src.slice(0, 2)}/<original file name, percent-encoded> (CLAUDE.md, section Robotics study sets).
- Identifiers, comments, docstrings and printed strings in English; PEP 8; clear names; keep the textbook's structure and order so the learner can compare line by line. Korean file names get English names. Behaviour must not change: the same numbers and the same files written (English names for written files are fine; list them). Data files keep their structure; rename inside them only where every reference changes with it.
- Verify: run the English version from a scratch copy with RENV and compare with the original's saved output (${WORK}/${k}/orig/; run the original yourself only where it is missing). The numbers must match. Files that cannot run here (a camera, hardware, a display) are still rewritten: check them with python -m py_compile and say why they were not run.
- Rewrite and verify in session order and save each file when it is done.
`

const PAGE = (k, c) => `
TASK (stage ${k}:page): build the Korean study page for book ${c.book} "${c.full}" as a page of the site with the key ${k}. Do not publish and do not touch SP/site: stage site:joinB joins and publishes it. Output: R/${k}/page/ (sources, a stdlib build.py, the built page, img/, publish_files.json, and a Node test of the page script if it has widgets) and a section "page" in R/${k}/STATE.md with what the join stage needs: the key, the title, the built file, the images, the section anchors, the sections of other site pages that belong with this page's sections (for see-also links), and the lab examples of this chapter. Write scope: R/${k}/ and your scratch folder. PROG = ${prog(k + ':page')}.
RULES
- Models: R/ch7/page/ and R/ch5/page/, pages built from notes.md with one section per "## NN차시" (their build stops on a construct it does not handle). Reuse their parts; change nothing in them.
- Content: one section per session following R/${k}/notes.md; every formula (MathJax as those pages load it); each example with its English code (R/en/${c.src}/) and its verified output and figures; widgets only where they build intuition, small; a short quiz with answers; the glossary. The page states the class days. Slide references stay in the form the notes use ("교안 N쪽"): the site kit turns them into links and adds a strip of slides under each session (look at how ch7's sources mark them).
- Lab: ${k === 'ch8' ? 'the 25 lab examples of this chapter. If R/lab (README.md, STATE.md, embed.py) can produce lab blocks for 08-kalman as it does for chapters 3 to 7, embed them as ch7 does; if that needs a change in R/lab, do not make it: link to the page labcopy and say in STATE.md what the change would be.' : 'the classroom lab zip has no examples of this chapter.'}
- Test: the page's own tests, and R/ch4/page/check_page.js at 1280 and 400 px, light and dark (no console errors, formulas render, no horizontal page scroll). Look at a few screenshots.
- Keep the page lean: figures as files, no copy of notes the page does not need.
`

const TEAM6 = `
TASK (stage team:day6): give the team-project set day 6 (기구설계) and the parts that earlier stages left out. Write scope: R/team/ (notes.md, repo/, page/, STATE.md) and your scratch folder. Do not write into PROJ and do not touch SP/site. PROG = ${prog('team:day6')}.
INPUTS: R/team/STATE.md (read the sections from team:check on; they supersede the older ones), R/team/notes.md, R/team/repo/, R/team/page/; the deck team6 (팀프로젝트 6일차 기구설계.pdf, 17 pages; text in SP/decks/data/team6.json); R/ch6/notes.md (the SO-101 and myCobot specifications, DH); R/team/repo/docs/platform.md (the SO-101 as simulated: joints, reach, loads, timing); R/course-index/data.json (whether day 6 was taught: say what is known and no more).
1. Notes: a section "## 6일차 기구설계" in R/team/notes.md with 한눈에, 교안의 흐름, 내야 할 것, 내 프로젝트 초안 and 스스로 확인, like days 1 to 5.
2. Drafts: what the day-6 deck asks a team to hand in, written for the learner's project (an SO-101 arm on a desk that puts blocks into two bins, MuJoCo and ROS 2), as files under R/team/repo/docs/ in the form of the other drafts (a first line that it is a draft and its date, a table of options at the end). Base every number on platform.md, the scene and the course material. Where the deck asks for a design choice the learner has to make, give the options and what each leads to. Name the new files in STATE.md.
3. Diagrams the earlier stages left out: the module relationship diagram of day 4 (D06) and the function block diagram of day 5, as SVG files in R/team/repo/docs/img/, linked from docs/architecture.md and docs/functions.md, readable on a light and a dark page. Draw them from the drafts.
4. The team page: day 6 as a full section; the code files the drafts name (src/judge.py, scenes/desk_v0.xml, ros2/nodes/simulator_node.py, ros2/nodes/arm_node.py, ros2/check_step3.sh) as folded code blocks; the two diagrams. Rebuild team.html with R/team/page/build.py and run its checks and R/ch4/page/check_page.js on it.
5. The learner's own text: change nothing in docs/problem.md, docs/requirements.md or any line the learner wrote (R/team/STATE.md says which). New drafts go into a public repository that names neither Claude nor, in most documents, 학습자: write them in the document's own voice, without "Claude가 썼습니다".
6. Record: a section "team:day6" in R/team/STATE.md (the files for the main session's sync into PROJ, and what the page shows now).
`

const FIX56 = `
TASK (stage fix:ch56): chapters 5 (ROS 2) and 6 (URDF) still say in places that this PC cannot run ROS 2, and they quote their example outputs from the manuscript. ROS 2 runs in WSL Docker since 2026-12-01 (CLAUDE.md, section Environment). Make both chapters say what is true now and show real outputs. Write scope: R/ch5/, R/ch6/, R/en/05-ros2-basics/, R/en/06-urdf/ and your scratch folder. Do not touch SP/site. PROG = ${prog('fix:ch56')}.
1. Wording: the footer in R/ch6/page/page.template.html, the labels 'standin' and 'noros' in R/ch6/page/page.js, lines 3, 14 and 17 of R/ch5/notes.md, and anything else in R/ch5 and R/ch6 that says ROS 2 or Docker cannot run here. Follow the wording stage team:check chose for chapter 5 (R/ch5/page: the footer, content/00-intro.html, the labels in page.js).
2. Real outputs: run the English versions of the examples (R/en/05-ros2-basics, R/en/06-urdf) in the containers from scratch copies: ROS 2 programs in python-book-ros:lyrical, and python-book-ros:lyrical-sys where MuJoCo is needed; the chapter-6 tools (xacro, check_urdf if it is installed, robot_state_publisher, tf2) as those images have them. Earlier runs of the Korean originals: ${SCRATCH}/ros24/logs/09_ch5_vs_manuscript.txt and ${SCRATCH}/ros24/w4/ev/out/ (ch5, ch6alone). For each example a page shows: if the run gives the quoted output, say on the page that it ran in the container on its date with the same output; if it differs, show the run's output and say what differs and why (time stamps and process ids are not differences). Save outputs in R/en/<folder>/outputs/ (as <file>.container.txt where the file already has a Windows output). Examples that still cannot run here (hardware, a display, rviz2): say why.
3. Rebuild both pages with their build.py and run their checks (CLAUDE.md shows the chapter-5 check; the chapter-6 page has its own tests).
4. Record: a section "fix:ch56" in R/ch5/STATE.md and in R/ch6/STATE.md (what ran, what changed, the keys the join stage has to rebuild in the site).
`

const RANK = `
TASK (stage doc:rank): the learner's third report becomes a page beside its figure page. Write scope: SP/rank/ (new), your scratch folder, and SP/site/mdpage.py only if a construct the report uses is missing there (then rebuild SP/detgrad and SP/symbols into your scratch folder and show that their pages come out unchanged). Do not touch SP/site/pages.json or SP/site/out. PROG = ${prog('doc:rank')}.
- Source: C:/Users/user/Downloads/벡터 공간에서 노름과 랭크까지.md (145,936 bytes, saved 2026-11-30; title 「랭크는 차원을 세고 노름은 크기를 잰다」). It is the body of the report whose figures the page linalg carries (SP/linalg/source.html). Stage join:docs compared the two: section titles 1 to 12 are the same; 21 of the report's 25 figures are linalg's figures with the same number and title; figures 8, 15, 22 and 23 are marked 추가·선택 and are not on linalg.
- Build like SP/symbols: SP/rank/source.md (the source unchanged), README.md (Korean: where it came from, size, date), build.py using SP/site/mdpage.py, rank.html, STATE.md.
- Figure quotes ("> **[그림 N · …]**"): show each as a small figure box whose caption keeps the quote's text and which links to figure N on the linalg page (find the anchors in SP/linalg/source.html; the join stage turns the link into a site link). The four 추가·선택 figures keep their text as a described figure without a link. '함께 보기' quotes become see-also notes.
- Text: keep content and order. Correct what is plainly wrong (recompute the worked numbers you can with numpy) and list each correction in STATE.md with the old and the new text. Do not restyle the prose.
- Check: the build stops on unknown constructs; headless Edge at 1280 and 400 px, light and dark; tables scroll inside their boxes.
- STATE.md says what the join stage needs: the key rank, the title, its place in the family 수학 기초 (after linalg), and see-also candidates between rank, linalg, detgrad, symbols and day2.
`

const clip = (s, n) => { const t = String(s == null ? '' : s); return t.length > n ? t.slice(0, n) + ' [...]' : t }
const listOf = (a, n) => (Array.isArray(a) && a.length)
  ? a.map((x, i) => '  ' + (i + 1) + '. ' + clip(typeof x === 'string' ? x : (x && x.name ? x.name + ': ' + x.result : JSON.stringify(x)), n)).join('\n')
  : '  (none)'
const brief = (key) => {
  const r = results[key]
  if (!r) return '== ' + key + ': no result in this run. Read its STATE section and its progress file ' + prog(key) + '.'
  return '== ' + key + '\nSUMMARY: ' + clip(r.summary, 3000) + '\nOPEN ISSUES:\n' + listOf(r.open_issues, 500) + '\nFILES:\n' + listOf(r.files, 200)
}

const JOIN_A = () => `
TASK (stage site:joinA): publish the work of wave 1 in the site. Write scope: SP/site, R/course-index, SP/decks (only if a strip rule needs it), R/published.json, R/team/page/content/now.html, and the outputs of the builds you run. PROG = ${prog('site:joinA')}.
1. The team page (rebuilt by team:day6) and the chapter 5 and 6 pages (rebuilt by fix:ch56): rebuild their site copies with SP/site/build_site.py <keys>. Day 6 of the team deck gets its strip through the kit's mechanism for a deck used as a whole (DECK_SECTIONS in R/course-index/gen_data.py).
2. The box '초안과 내 저장소' in R/team/page/content/now.html: on 2026-12-02 at about 07:10 the main session synced six drafts into PROJ (README.md, docs/architecture.md, docs/charter.md, docs/concept.md, docs/env.md, docs/register.md). PROJ now equals R/team/repo except the three Python files of the open proposal and the files team:day6 added. Say that, then rebuild the team page.
3. Do not join the page rank yet: stage site:joinB joins it together with the chapter pages, so that the nav bar of every page changes only once.
4. Checks: test_site.py, test_decks.py, and check_site.js on team, ch5 and ch6 with --strips=sample; look at a few screenshots. Publish. Record a section "site:joinA" in SP/site/STATE.md.
WHAT WAVE 1 REPORTED (its own words, not evidence)
${brief('team:day6')}
${brief('fix:ch56')}
${brief('doc:rank')}
`

const JOIN_B = () => `
TASK (stage site:joinB): join the pages of chapters 8, 9 and 10 and the page rank to the site, and publish. Write scope: SP/site, R/course-index, SP/decks, R/published.json, R/en/glossary.md, and the outputs of the builds you run; in R/ch8, R/ch9, R/ch10 and SP/rank only to fix what blocks the join (say which). PROG = ${prog('site:joinB')}.
1. Read the "page" sections of R/ch8/STATE.md, R/ch9/STATE.md and R/ch10/STATE.md and SP/rank/STATE.md, and SP/site/README.md (how a page joins; adding a page means rebuilding and republishing every page and every slide viewer).
2. Merge R/en/08-kalman/glossary-additions.md, R/en/09-robot-vision/glossary-additions.md and R/en/10-human-pose/glossary-additions.md into R/en/glossary.md (no duplicates; keep its order and form).
3. pages.json: ch8, ch9 and ch10 in the group 장별 자습 after ch7; rank in the family 수학 기초 after linalg. Slide strips for the sessions of chapters 8 to 10 (decks est, vision2 and vision) through the kit's own mechanism, and the slide references of the pages as links.
4. The course index: chapters 8, 9 and 10 list their study pages; the class days 11-25, 11-26, 11-30 and 12-01 link their sessions to the page sections (the 자습 links); the lab examples of chapter 8 point to the ch8 page's lab blocks if it has them, else to the page labcopy.
5. See-also links (SP/site/links.json) where sections truly belong together, in both directions where the other page gains from it. Candidates: chapter 8 with chapter 7 (IMU, sensor noise) and chapter 4 (MuJoCo sensors); chapter 9 with chapter 6 (camera frames, the myCobot) and with the team page (the perception node); chapter 10 with day2 (arm kinematics, retargeting); rank with linalg, detgrad, symbols and day2 as SP/rank/STATE.md proposes.
6. build_site.py without keys; test_site.py; test_decks.py; check_site.js on ch8, ch9, ch10, rank and the main page (--strips=sample); a look at screenshots. Publish every changed file at once.
7. Record: a section "site:joinB" in SP/site/STATE.md, the keys ch8, ch9, ch10 and rank in R/published.json (site_path), and the page list in SP/site/README.md.
WHAT THE STAGES BEFORE YOU REPORTED (their own words, not evidence)
${brief('ch8:page')}
${brief('ch9:page')}
${brief('ch10:page')}
${brief('doc:rank')}
`

const CHECK = (k, c) => `
TASK (stage check:${k}): check the page of book ${c.book} "${c.full}" (key ${k}) independently and fix what is wrong. You did not do that work: assume it has mistakes until a source or a run says otherwise. Write scope: R/${k}/ (notes.md, page/, STATE.md), R/en/${c.src}/ and your scratch folder. Do not rebuild SP/site/out and do not publish: stage site:final does that from the list you return. PROG = ${prog('check:' + k)}.
- Read the page as the learner meets it, in its site copy SP/site/out/${k}/index.html (a reading copy is fine). Does it cover every session of the class; is anything confusing, missing or contradicted by the slides?
- Take fifteen statements of the page (formulas, numbers, claims about the slides or the code) and trace each to the slides (SP/decks/data), the manuscript (G/web/vol3/${c.md}) or the code. Recompute three derivations or worked numbers yourself.
- Run five examples of R/en/${c.src}/ from a fresh scratch copy with RENV and compare with the outputs the page shows.
- In headless Edge at 1280 and 400 px, light and dark: formulas render, widgets react, folded parts open, the slide strips show the right slides, see-also links land on related sections.
- Fix what you find in the sources (R/${k}/notes.md, R/${k}/page/*, R/en/${c.src}/*) and rebuild the page in R/${k}/page. Return in "files" exactly the keys and files that site:final must rebuild and publish.
- Record a section "check:${k}" in R/${k}/STATE.md: what you checked, what you fixed, what is left.
WHAT THE STAGES OF THIS CHAPTER REPORTED (their own words, not evidence)
${brief(k + ':notes')}
${brief(k + ':english')}
${brief(k + ':page')}
`

const CHECK_A = () => `
TASK (stage check:A): check the work of wave 1 independently and fix what is wrong: day 6 of the team-project set, the reruns of chapters 5 and 6, and the page rank. You did not do that work: assume it has mistakes until a source or a run says otherwise. Write scope: R/team/, R/ch5/, R/ch6/, R/en/05-ros2-basics/, R/en/06-urdf/, SP/rank/ and your scratch folder. Do not rebuild SP/site/out and do not publish: stage site:final does that from the list you return. PROG = ${prog('check:A')}.
- Team day 6: the notes and drafts against the deck team6 (ten statements traced); every number of the new drafts against docs/platform.md, the scene or a run; the two diagrams against architecture.md and functions.md (every module and every arrow); the learner's own lines unchanged (compare with ${SCRATCH}/team-install-base-5); the page in its site copy SP/site/out/team/index.html at 1280 and 400 px, light and dark.
- Chapters 5 and 6: run five of the examples the pages now show as container runs again, in a fresh scratch copy, and compare; read every changed sentence about ROS 2 and Docker; the pages in their site copies.
- The page rank (not joined yet: SP/rank/rank.html): ten statements and every correction its STATE lists; the figure links point at the right figures of linalg; tables scroll in their boxes.
- Fix what you find in the sources and rebuild the pages in their own folders. Return in "files" exactly the keys and files that site:final must rebuild and publish. Record a section "check:A" in R/team/STATE.md (with a line in R/ch5/STATE.md, R/ch6/STATE.md and SP/rank/STATE.md where you changed something there).
WHAT WAVE 1 AND THE JOIN REPORTED (their own words, not evidence)
${brief('team:day6')}
${brief('fix:ch56')}
${brief('doc:rank')}
${brief('site:joinA')}
`

const FINAL = () => `
TASK (stage site:final): bring the fixes of the check stages into the site, refresh the guide, and write down where everything stands. Write scope: SP/site, R/course-index, SP/decks, R/published.json, G (the guide), SP/AI-robotics-project.md, SP/site/REVIEW.md, and the outputs of the builds you run. PROG = ${prog('site:final')}.
1. Rebuild the site copies of every page the check stages changed (their "files" below), run test_site.py, test_decks.py and check_site.js on those pages and the main page, and publish them.
2. The guide 혼자 푸는 사다리 (G; its own artifact, the URL in G/published.json). G/check_robotics.py has ended FAIL since the course index grew on 2026-11-30. Regenerate G/robotics.json with G/gen_robotics.py --python ${RENV} (its docstring), run the guide's checks as CLAUDE.md lists them (check_robotics.py, check_drills.py, check_materials.py, check_kakao.py), build, run node smoke.js, and check it in headless Edge. Publishing the guide: read its URL with Artifact action "read" first; diff the new JSON files and page.template.html against G/edge-published/ and read every difference; publish honja.html to that url without capabilities (the stored declaration carries forward; never pass capabilities); afterwards copy the JSON files, the template and honja.html into G/edge-published/. The answer key (solutions.py, verify.py, crosscheck.py, lessons/, edge-solutions/) is never linked, named or published. If the guide's bar still points to the original artifacts of the lab copy or the trainer, its rebuild with SP/site/nav.py should point them into the site: check that.
3. SP/site/REVIEW.md: write its lists again for the site as it is now (what is fine; what is left; what the learner must check in the real viewer, each with what to click and what should happen; one list of what the learner or the instructor has to decide). SP/AI-robotics-project.md: bring it up to date. R/published.json: dates and versions.
4. Return in open_issues what CLAUDE.md and SP/HANDOFF.md should say now (the main session edits those two), and the files of R/team/repo that the main session has to sync into PROJ.
WHAT THE STAGES OF THIS RUN REPORTED (their own words, not evidence)
${brief('site:joinB')}
${brief('check:A')}
${brief('check:ch8')}
${brief('check:ch9')}
${brief('check:ch10')}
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

// Efforts: the learner asked for maximum effort (2026-12-01). The two joins and the final stage mostly build, diff
// and publish, so they run at high; args.efforts can change any stage.
const DEFAULT_EFFORT = { 'site:joinA': 'high', 'site:joinB': 'high', 'site:final': 'high' }
const efforts = (args && args.efforts && typeof args.efforts === 'object') ? args.efforts : {}
const model = (args && typeof args.model === 'string') ? args.model : null
const results = {}
const done = []
const failed = []
let stoppedAt = null
// args.lastWave: the last wave to run (default all eight). The learner can hold the rest, for example until the weekly
// limits reset; raising it later resumes from the cache, because it is not part of any prompt.
const lastWave = (args && Number.isInteger(args.lastWave)) ? args.lastWave : 8
let waveNo = 0
let held = null

function makeOpts(key, title) {
  const opts = { label: key, phase: title, schema: OUT, agentType: 'general-purpose', effort: efforts[key] || DEFAULT_EFFORT[key] || 'max' }
  if (model) opts.model = model
  return opts
}

// One wave: every stage starts at once, in the order given, and the wave is awaited as a whole.
async function wave(title, stages) {
  waveNo += 1
  if (stoppedAt || held) return
  if (waveNo > lastWave) { held = title; log('held before ' + title + ' (args.lastWave = ' + lastWave + ')'); return }
  phase(title)
  const rs = await parallel(stages.map((s) => () => agent(COMMON + s.prompt + '\nWhen you are done, write "complete" as the last line of your progress file, then return.\n', makeOpts(s.key, title))))
  stages.forEach((s, i) => {
    results[s.key] = rs[i]
    if (rs[i]) { done.push(s.key); log(s.key + ': ' + String(rs[i].summary || '').slice(0, 200)) } else { failed.push(s.key); log(s.key + ': no result') }
  })
  if (failed.length) { stoppedAt = title; log('stopping after ' + title + '; resume this run to continue (AUTO_RESUME.md)') }
}

const ks = ['ch8', 'ch9', 'ch10']
await wave('Wave 1: day 6, chapters 5-6, third report', [
  { key: 'team:day6', prompt: TEAM6 },
  { key: 'fix:ch56', prompt: FIX56 },
  { key: 'doc:rank', prompt: RANK },
])
await wave('Wave 2: join A', [{ key: 'site:joinA', prompt: PUBLISH + JOIN_A() }])
await wave('Wave 3: check A and notes 8-10', [{ key: 'check:A', prompt: CHECK_A() }].concat(ks.map((k) => ({ key: k + ':notes', prompt: NOTES(k, CH[k]) }))))
await wave('Wave 4: English code 8-10', ks.map((k) => ({ key: k + ':english', prompt: ENGLISH(k, CH[k]) })))
await wave('Wave 5: pages 8-10', ks.map((k) => ({ key: k + ':page', prompt: PAGE(k, CH[k]) })))
await wave('Wave 6: join B', [{ key: 'site:joinB', prompt: PUBLISH + JOIN_B() }])
await wave('Wave 7: checks 8-10', ks.map((k) => ({ key: 'check:' + k, prompt: CHECK(k, CH[k]) })))
await wave('Wave 8: final', [{ key: 'site:final', prompt: PUBLISH + FINAL() }])

return {
  run_state: stoppedAt ? 'RUN_STATE_STOPPED' : (held ? 'RUN_STATE_HELD' : 'RUN_STATE_COMPLETE'),
  stopped_after: stoppedAt,
  held_before: held,
  done,
  failed,
  results,
}
