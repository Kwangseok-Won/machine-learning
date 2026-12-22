export const meta = {
  name: 'site-1208',
  description: 'Enter the two new lecture PDFs of 2026-12-03 and 2026-12-07 into the deck kit and the study site, fix the two errors found on the chapter 4 and 5 pages, then join, check and publish the site',
  whenToUse: 'Resume with the args of site-1208.args.json and resumeFromRunId (AUTO_RESUME.md, section "The run site-1208").',
  phases: [
    { title: 'Prepare' },
    { title: 'Join' },
    { title: 'Publish' },
  ],
}

// Written 2026-12-08 at about 09:25 by the main session, for the learner's answer of that morning.
// - Wave 1 (decks:prep, fix:notes) writes no shared file: decks:prep only reads and proposes, fix:notes owns the page
//   sources of chapters 4 and 5. It runs beside the run midterm-read, which owns the site kit and the publish until it
//   is done.
// - site:join and site:publish run only when args.join is true and args.live names the live version and the commit
//   that holds it; the main session sets them after midterm-read is DONE. Until then the run ends with
//   RUN_STATE_HELD. No prompt of wave 1 reads args, so wave 1 comes from the cache when the run is resumed.
// - No retries and no records that stand in for calls. A stage that was cut off continues from its progress file.

const SP = 'C:/opt/sesac/machine-learning-self-study/self-study'
const SITE = SP + '/site'
const R = SP + '/robotics'
const DECKS = SP + '/decks'
const CI = R + '/course-index'
const PY = 'C:/opt/sesac/machine-learning/.venv/Scripts/python.exe'
const SCRATCH = 'C:/Users/user/AppData/Local/Temp/claude/eb51a92f45bdad13/89e07bf3-e3c7-4612-aa56-4f2c2ba39594/scratchpad'
const W = SCRATCH + '/site-1208'
const PYD = SCRATCH + '/decks-venv/Scripts/python.exe'
const GS = 'C:/Program Files/gs/gs10.08.0/bin/gswin64c.exe'
const COURSE = 'C:/opt/sesac/robotics'
const PDF3 = COURSE + '/docs/추정과제어_3일차_개정_20261201_13-15차시 보충.pdf'
const PDF4 = COURSE + '/docs/추정과제어-4일차_보완.pdf'
const SITE_SLUG = '6bb4fdba-0d78-4ee1-a976-0da73773178a'
const PROG_DIR = SP + '/workflow/progress'

const prog = (key) => PROG_DIR + '/' + key.replace(/:/g, '-') + '.md'
const scr = (key) => W + '/' + key.replace(/:/g, '-')
const clip = (s, n) => { const t = String(s == null ? '' : s); return t.length > n ? t.slice(0, n) + ' [cut here; the whole text is in the stage\'s progress file]' : t }

const COMMON = `
CONTEXT (you have no other context; CLAUDE.md is injected and stays in force)
- The learner is an adult Korean student of the SeSAC bootcamp "로봇을 움직이는 AI 개발자". Their study site "로봇 수업 자습서" (slug ${SITE_SLUG}) is built from SP/site, SP/robotics/course-index and SP/decks: chapter pages, the lecture decks as slide viewers with search and slide strips, and since 2026-12-08 six 시험 대비 pages. Live is site version 36 (id 1796687920-83af, 2026-12-08 about 08:58) or a later version of the run midterm-read (below).
- On 2026-12-08 the main session told the learner two things: two new lecture PDFs in the course repository's docs folder are in neither DECKS nor EXCLUDED_PDFS of SP/robotics/course-index/gen_data.py, so gen_data.py stops and decks/test_decks.py fails one check; and the midterm checker (stage check:q181 of the run midterm) found two errors on the site's chapter pages 4 and 5. The learner answered (2026-12-08, about 09:20), verbatim: "1. 새 교안 PDF 두 개를 사이트 교안에 넣을 것 2. 검사 단계가 자습서에서 찾은 오류 두 곳을 고칠 것".
- The two PDFs (in the course repository, read-only):
  - PDF3 = ${PDF3}: 93 pages, saved 2026-12-03 16:22, untracked in the course repository. Its page 2 has the same timetable as the deck slampid (SP/decks/data/slampid.json, file 추정과제어_SLAM_PID.pdf, 84 pages, saved 2026-12-02): sessions 11 to 13 on book chapter 11 (SLAM), 14 and 15 on chapter 12 (PID). It is a revised day 3 with supplements for sessions 13 to 15, as the deck vision2 of 2026-12-01 was a revised vision.
  - PDF4 = ${PDF4}: 90 pages, saved 2026-12-07 08:48, committed in the course repository as 6f9f18a (2026-12-07 14:38, "path planning"). Its page 2: day 4, sessions 16 to 20 on book chapter 13 (경로 계획, path planning): 16 구성 공간 (13장 들어가며~13.1), 17 격자 경로 탐색 BFS, 다익스트라, A* (13.2), 18 퍼텐셜 필드와 거리장, 표본 기반 계획 (13.3~13.4), 19 경로 다듬기, 시간 매개변수화, 손끝 확인 (13.5~13.6), 20 실습: 기둥 사이로 팔 뻗기, 13장 정리 (13.7~13.8). The site has no study page for chapter 13.
- The run midterm-read (workflow/midterm-read.js, since 09:11) is reading the six 시험 대비 pages in full and may fix and republish them. It owns the site kit (SITE/out, the course index, published.json) and the publish until it is done. So wave 1 of this run (decks:prep, fix:notes) writes no shared file, and site:join and site:publish start only after the main session has seen midterm-read finish.

FOLDERS AND TOOLS
- SP = ${SP}; SITE = ${SITE}; R = ${R}; DECKS = ${DECKS}; CI = ${CI} (the course index: gen_data.py with DECKS, EXCLUDED_PDFS, DAYS and the chapter tables; build.py writes the main page that SITE/build_site.py wraps).
- W = ${W} is scratch: use your own subfolder W/<your stage key with ":" written as "-">.
- PY = ${PY} (Python 3.14.10 with numpy, scipy, matplotlib). PYD = ${PYD} (Python with pypdfium2 and Pillow; if it is missing, rebuild it as DECKS/README.md says). GS = ${GS} (Ghostscript; DECKS/gen_decks.py needs it). pdftotext is on PATH. Run Python with PYTHONIOENCODING=utf-8 and PYTHONDONTWRITEBYTECODE=1 (MPLBACKEND=Agg when it plots).
- The deck kit: DECKS/README.md and DECKS/STATE.md describe it; CLAUDE.md ("Lecture slides in the site") gives the rebuild order and the rules for text (PDFium, pdftotext where lines interleave, Ghostscript for blanks inside words). The decks vision2 (2026-12-01) and slampid (2026-12-02) are the latest models of a new deck; team7 to team9 entered on 2026-12-02 too.
- The course repository C:/opt/sesac/robotics and C:/opt/sesac/robotics_python are read-only: never write there and never run their scripts in place (copy into your scratch subfolder). Never open anything under C:/opt/sesac2026/members or C:/opt/sesac/exercise/members, and never list C:/opt/sesac2026.
- Write scope: what your task names, your progress file and your scratch subfolder. Nothing else. Do not commit.

STYLE OF THE LEARNER-FACING KOREAN (deck names and notes, chapter notes, STATE.md files)
Polite 합니다 style in short sentences. No em or en dashes, no emoji, no exclamation marks, no "A가 아니라 B" construction. The English term in parentheses at its first use, for example 경로 계획(path planning). Quoted words of a slide or a book stay as they are. Facts come from primary sources (the slides, the manuscript, the code, a run); say plainly what is not known.

WORKING UNDER THE USAGE LIMIT
- A usage limit can stop you at any moment; your stage then starts again from the top with this same prompt. PROG (path in your task) is where you continue from: read it first if it exists. If it says that the stage is complete, return your report at once from what it records. Otherwise create it in your first minutes and append after every step what is done, the results so far and what is next. Take clock times from the date command. If writing PROG is refused, go on without it.
- A file that the Write tool refuses under a rule for subagents against report files: do not work around the refusal; put what it would hold into your report.
- Token thrift: read each source once, save the output of scripts to files and print summaries, do not redo saved work.
`

// ---------------------------------------------------------------- wave 1

const DECKS_PREP = () => `
TASK (stage decks:prep): prepare the entry of PDF3 and PDF4 into the deck kit and the course index, as a proposal that site:join applies later. PROG = ${prog('decks:prep')}. Scratch: ${scr('decks:prep')}. Write scope: PROG and your scratch subfolder only. Do not edit gen_data.py or any file of the kit: midterm-read owns them until it is done.
1. Read DECKS/README.md, DECKS/STATE.md and in CI/gen_data.py the deck lists (DECKS, EXCLUDED_PDFS), DAYS, the chapter tables, the map of slide strips on chapter pages, check_deck_dates() and how a deck without class records is described (the note of slampid for sessions 13 to 15). Find every place a new deck has to be named (grep for slampid and vision2 across CI, DECKS and SITE, and the tests).
2. Extract the text of both PDFs as the kit does, writing only into your scratch subfolder (call the extraction of DECKS/gen_decks.py from a script in scratch with PYD on copies of the PDFs, or reproduce its rule: PDFium text, pdftotext where PDFium interleaves lines, Ghostscript's join of blanks inside words). Read every page's text. Look at a page picture only where a figure or table carries the meaning (render with PYD into scratch, four pages to a sheet).
3. PDF3 against slampid: page by page (by text), which pages are the same, changed or new; what the supplement for sessions 13 to 15 adds; the first page of each session; whether the revision corrects something of slampid.
4. PDF4: the sessions 16 to 20 with their first pages and book ranges, and what each covers. Look for the chapter 13 manuscript (SP/guide/web/vol3/ and the book repository's manuscript-vol3/chapters/ list as SP/guide or SP/midterm fetched it; do not fetch unless the kit needs it) and for the class code of chapter 13 (git -C ${COURSE} show --stat 6f9f18a; src/13-*), and say what exists.
5. Class dates: only what is on record. The learner's records end with 2026-12-02 in DAYS (sessions 11 and 12 on 12/2). File dates and commits tell when a deck was saved, not what was taught: do not turn them into class dates. Where no record exists, the deck's note says so, as slampid's note does ("수업 기록이 아직 없습니다").
6. The proposal, as exact Python code for site:join to paste (with the place each piece goes): ids (a revised deck takes the old id with a number, as vision2; the day-4 deck an id that names its subject or day, in the style of the others), Korean names and short names in the style of the existing entries, notes, sessions (number, topic, first page, book range), DAYS entries only where a record exists, the strips on chapter pages (PDF3's sessions 11 to 13 on ch11 and 14 to 15 on ch12, beside slampid's strips as vision2 sits beside vision, unless the kit's rules say otherwise), chapter 13 in the course index the way a chapter without a study page is shown (chapter 1 is the model), and every other list the grep of step 1 found. Say what the kit's checks will need (check_deck_dates, test_decks.py counts).
7. Slide errors you notice (a wrong number, a formula, a typo): page and what is wrong, with the evidence.
Return: summary; proposal {ids, code [{where, code}], strips, chapter13, checks}; pages {revised_vs_slampid, day4_sessions}; findings; notes_for_main.
`

const FIX_NOTES = () => `
TASK (stage fix:notes): fix the two errors on the site's chapter pages 4 and 5 everywhere they stand in the page sources, and rebuild those two pages in their own folders. PROG = ${prog('fix:notes')}. Scratch: ${scr('fix:notes')}. Write scope: R/ch4/notes.md, R/ch4/STATE.md, R/ch4/page/ (the sources and what its build writes), R/ch5/notes.md, R/ch5/STATE.md, R/ch5/page/ (the same), and any other page source outside SITE, DECKS, CI and SP/midterm where the same error stands (name each in your report). Not SITE/out: site:join rebuilds the site copies later. Change no heading and no id of the two pages: the run midterm-read may run SITE/anchors.py, which reads these built pages, while you work.
1. Chapter 4 (R/ch4/notes.md about lines 1126 to 1143, and the answer of 점검 19 about line 1767; R/ch4/STATE.md, section "시험 대비 검사가 찾은 것 (2026-12-08)"): the notes give the stability of the step for the spring as |tr A| ≤ 2, with two complex eigenvalues of modulus 1, and hω ≤ 2, h ≤ 2/ω. At hω = 2, tr A = -2: one double eigenvalue -1, A is not diagonalizable, and the amplitude grows with the number of steps. Check this with PY (the eigenvalues of A, and the update run at hω = 2, just below and just above), then fix the sentences and formulas to the strict bound (hω < 2, h < 2/ω) and say what happens at equality, and fix 점검 19's answer the same way. Decide line 1197 (the damping factor 1 - h k_v/m, where equality gives the factor -1 and an amplitude that stays) by the math too, and change it only if it is wrong. Check the widgets of the page (R/ch4/page/*.js and their tests) and the lab blocks shown on the page for the same bound.
2. Chapter 5 (R/ch5/notes.md about lines 127 and 142, session 19; R/ch5/STATE.md, section "시험 대비 검사가 찾은 것 (2026-12-08)"): "한 바퀴의 길이는 가장 느린 일의 길이입니다" and "사진 처리가 0.01초보다 빨라지지 않는 한". Read the session to its end, the deck pages it follows (DECKS/data/ros2.json, pages 5 to 8) and the class code with its verified output (R/en/05-ros2-basics/), then fix both sentences to what the code and the slides show (in one loop the period is the sum of the work in the loop; the command interval meets 0.01 s when the processing takes at most 0.01 s). Keep the rest of the session as it is.
3. Search the other page sources for the same two claims (R/, SP/site page sources, SP/guide/gen_robotics.py, SP/depth, SP/robotics/lab, wiki, materials). SP/midterm/content already has them right (questions 217 and 221): leave SP/midterm alone. Fix what you find within your write scope and list it.
4. Rebuild: in R/ch4/page: PY -X utf8 build.py, node test_widgets.js, then node check_page.js mujoco.html <empty scratch folder> -1 check_widgets_eval.js (copy img/ into that folder first). In R/ch5/page: PY -X utf8 build.py, node check_page.js ros2.html <empty scratch folder> 0,1400. Read the reports. Compare the new mujoco.html and ros2.html with the committed ones (git diff): only your fixes may differ.
5. Records: a dated section in R/ch4/STATE.md and R/ch5/STATE.md (what was wrong, the evidence, what changed, and that site:join still rebuilds the site copies with build_site.py).
Return: summary; files (changed files); tests [{name, result}]; notes_for_main.
`

// ---------------------------------------------------------------- waves 2 and 3 (after midterm-read)

const liveOf = () => (args && args.live && typeof args.live === 'object') ? args.live : {}

const prepBrief = () => {
  const p = results['decks:prep']
  const f = results['fix:notes']
  return 'decks:prep: ' + (p ? clip(p.summary, 2500) + '\n proposal:\n' + clip(JSON.stringify(p.proposal || {}, null, 1), 20000) +
    '\n pages:\n' + clip(JSON.stringify(p.pages || {}, null, 1), 6000) + '\n findings:\n' + clip(JSON.stringify(p.findings || [], null, 1), 4000) +
    '\n notes:\n' + clip(JSON.stringify(p.notes_for_main || [], null, 1), 3000) : 'no report') +
    '\n\nfix:notes: ' + (f ? clip(f.summary, 2500) + '\n files:\n' + clip(JSON.stringify(f.files || [], null, 1), 2000) +
    '\n tests:\n' + clip(JSON.stringify(f.tests || [], null, 1), 2000) + '\n notes:\n' + clip(JSON.stringify(f.notes_for_main || [], null, 1), 3000) : 'no report')
}

// Written 2026-12-08 at about 10:55, after wave 1 and before the join ran: the learner's class record and the main
// session's decisions. Only site:join reads it, so the finished calls of wave 1 stay the same.
const JOIN_NOTES = `THE LEARNER'S CLASS RECORD AND THE MAIN SESSION'S DECISIONS (2026-12-08, after wave 1)
- The learner answered the question about class dates on 2026-12-08 at about 10:45, verbatim:
  "2026-12-07

  오전
   - \`C:\\opt\\sesac\\robotics\\docs\\추정과제어-4일차_보완.pdf\` 페이지 57 (18차시 정리)까지 배움"
  Page 57 is the summary page that closes session 18 (decks:prep: session 18 runs from page 39 to 57, session 19 starts on page 58). Their commit 6f9f18a of 2026-12-07 14:38 in the course repository says the same in its body ("추정과 제어 - 4일차 / - page 57(Potential Field, PRM, RRT, RRT*) 까지"), as their commit 126f04c did for 2026-12-02. Enter this record in the style of the entries of 2026-12-01 and 2026-12-02 (a comment above the entry with the source and the learner's words):
  - DAYS: a day ("2026-12-07", "월", ...) with the slot ("오전", "estimation", "로봇 추정과 제어 4일차 16~18차시", <one or two sentences on what sessions 16 to 18 of the deck cover, then the record: the learner wrote that the morning reached page 57 of the deck, the summary of session 18; sessions 19 and 20 were not reached that morning>, [{"deck": "path", "sessions": [16, 17, 18], "until": 57}]) and the slot ("오후", None, None, None, []), because the learner wrote nothing about the afternoon (build.py shows such a slot as "진도 기록이 없습니다.").
  - DAY_NOTES["2026-12-07"] in the style of the other notes: not in the class summary; the learner's record of 2026-12-08; no record of the afternoon.
  - GAPS: ("2026-12-07", "12/3 (목), 12/4 (금)은 진도 기록이 없습니다. 12/5 (토), 12/6 (일) 주말"), as the line in front of 2026-11-30 says it.
  - LAST_CLASS_DAY = "2026-12-07" and UPDATED = "2026-12-08".
  - Chapter 13's text in CHAPTERS starts with the class date, in the style of chapter 11: 12/7 오전 (16~18차시); the learner's record of page 57; no record yet for sessions 19 and 20.
  - The note of the deck path says the same in place of the no-record sentence of the proposal.
  - Sessions 13 to 15 (slampid, slampid2): the learner's answer does not name them, so every text that says they have no record stays.
  Then run check_deck_dates() and the tests, and bring into line whatever else names the last class day or counts the class days (the lead of the main page, test counts). Texts that say what happened on 12/2 stay as they are.
- The guide scripts SP/guide/gen_robotics.py and SP/guide/check_robotics.py (block 7 of the proposal): do not apply it. SP/guide is outside your write scope; the scripts stop anyway once the index moves past 2026-12-02 and are changed together at the next refresh of the guide (CLAUDE.md: "When the class moves on, change together"). Name them in notes_for_main.
- The pages ch6 and day2 carry the lab kit's strings.js inline with the old label of b19 (fix:notes' note); no scene of theirs shows it. Do not rebuild those pages in this stage.
- fix:notes' changes are committed in this worktree (commit eb45e84). SITE/out still holds the old site copies of ch4 and ch5 until build_site.py runs.
`

const JOIN = () => {
  const live = liveOf()
  return `
TASK (stage site:join): enter the two decks into the kit and the course index, take in the fixed chapter pages 4 and 5, rebuild the site and check it, locally. Do not publish: site:publish does. PROG = ${prog('site:join')}. Scratch: ${scr('site:join')}. Write scope: the deck kit (DECKS: data/, img/, out/ or wherever gen_decks.py and decks_site.py write, STATE.md, README.md), CI (gen_data.py, data.json and what its build writes), SITE (pages.json if needed, out/, anchors.json, links.json, publish_files.json, STATE.md), and R/published.json only where the kit's steps write it.
The run midterm-read is done; the main session released this stage. SITE/out equals the live version ${live.version} (version id ${live.id}), committed in this worktree as ${live.commit}.
1. Apply the proposal of decks:prep (below) to CI/gen_data.py and wherever else it names. Check it against the PDFs and the code before you paste it; correct what does not hold and say so.
2. Run the kit in the order CLAUDE.md gives ("Rebuild order when a deck or the course index changes"): in DECKS, PYD -X utf8 gen_decks.py (it renders the two new decks and extracts their text; it needs GS); in CI, PY -X utf8 gen_data.py and PY -X utf8 build.py; in DECKS, PY -X utf8 decks_site.py; in SITE, PY -X utf8 anchors.py, PY -X utf8 see_also.py, then PY -X utf8 build_site.py (no keys: every joined page, since the main page, the strips of ch11 and ch12, ch4 and ch5 change). Tests: in DECKS, PY -X utf8 test_decks.py; in SITE, PY -X utf8 test_site.py; node SITE/check_site.js <an empty scratch folder> ch4 ch5 ch11 ch12 midterm --decks=<the two new ids> --strips=sample. Every check passes; fix what fails within your write scope.
3. Look at the result in the headless screenshots (check_site.js writes them): the main page's deck list, class days and chapter 13, the two new viewers, the strips of ch11 and ch12, the fixed places of ch4 and ch5. The midterm pages, whose entries in STUDY_PAGES only now take effect, should appear in the main page's list as midterm:page intended.
4. Records: DECKS/STATE.md (the two decks: what they are, what the revision changes against slampid, the class-date record, slide errors), SITE/STATE.md (a dated entry: SITE/out is ahead of the live version; what changed and why).
Return: summary; file (SITE/STATE.md); changed {new: [...served paths], changed: [...], counts}; tests [{name, result}]; issues; notes_for_main.
${JOIN_NOTES}
WHAT WAVE 1 REPORTED (their words, not evidence)
${prepBrief()}
`
}

const PUBLISH = () => {
  const live = liveOf()
  const j = results['site:join']
  return `
TASK (stage site:publish): read every change and every new file, then publish the site. PROG = ${prog('site:publish')}. Scratch: ${scr('site:publish')}. Write scope: SITE/STATE.md, R/published.json, DECKS/STATE.md (records only); and SITE/out only to rebuild after a fix of a problem you find (then say so).
The live version is ${live.version} (version id ${live.id}); SITE/out held it at commit ${live.commit}.
1. Read the change before you publish: git -C ${SP} diff ${live.commit} -- site/out (changed files) and git -C ${SP} status --short -- site/out (new files). Read every changed line of every changed text file (print a long line in pieces). Read every new text file in full (the two new viewers, data, search). Look at every new image: make sheets of four from the new slide pictures with PYD (or DECKS/fix_tools.py sheet) into your scratch subfolder and read every sheet; nothing may be published that you have not seen. Nothing may differ beyond what site:join reported.
2. Publish:
   - Load the schemas with ToolSearch ("select:mcp__claude-artifacts__guide,mcp__claude-artifacts__get_artifact,mcp__claude-artifacts__list_files,mcp__claude-artifacts__publish_files,mcp__claude-artifacts__read_file") and read the server's rules once: guide with topic "pages".
   - get_artifact with the slug ${SITE_SLUG}: the live version must be ${live.id}. If it is not, publish nothing and report.
   - list_files gives the served paths: keep every existing path exactly as listed; new files go under the paths the site's links use (decks/<id>/..., as decks_site.py writes them).
   - publish_files with slug, base_version = the live version id, and one entry {as: <served path>, path: <absolute path under SITE/out>} per new or changed file. At most 256 files and 64 MiB a call: send the rest in further calls, each with the version id the call before returned. A file left out stays (patch). Never call publish_files without slug; never pass title, icon or contract; never use mode "replace", publish_version or edit_version.
   - Afterwards read_file three of the files you sent (one viewer, one image, the main page) and compare them with SITE/out, and check with list_files that every sha256 equals SITE/out.
   - get_artifact reports that people outside the learner's organization are invited to the site: publish study material only.
3. Records: R/published.json (the new site version on the pages that changed, the index), SITE/STATE.md (version, id, files, calls), DECKS/STATE.md (the two decks published).
Return: summary; file (SITE/STATE.md); site_version ("<n> (<id>)"); files_published (count and the paths grouped); tests [{name, result}]; issues; notes_for_main (what only the claude.ai viewer can show: what to click, what should happen).
WHAT site:join REPORTED (its words, not evidence)
${j ? clip(j.summary, 3000) + '\n changed:\n' + clip(JSON.stringify(j.changed || {}, null, 1), 6000) + '\n tests:\n' + clip(JSON.stringify(j.tests || [], null, 1), 3000) + '\n issues:\n' + clip(JSON.stringify(j.issues || [], null, 1), 3000) + '\n notes:\n' + clip(JSON.stringify(j.notes_for_main || [], null, 1), 3000) : 'no report'}
`
}

// ---------------------------------------------------------------- run

const OUT = {
  type: 'object',
  properties: {
    summary: { type: 'string' },
    file: { type: 'string' },
    proposal: { type: 'object' },
    pages: { type: 'object' },
    findings: { type: 'array', items: { type: 'string' } },
    files: { type: 'array', items: { type: 'string' } },
    changed: { type: 'object' },
    site_version: { type: 'string' },
    files_published: { type: 'array', items: { type: 'string' } },
    tests: { type: 'array', items: { type: 'object' } },
    issues: { type: 'array', items: { type: 'string' } },
    notes_for_main: { type: 'array', items: { type: 'string' } },
  },
  required: ['summary'],
}

const EFFORT = { 'decks:prep': 'high', 'fix:notes': 'max', 'site:join': 'high', 'site:publish': 'high' }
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
  const rs = await parallel(stages.map((s) => () => agent(COMMON + s.prompt + '\nWhen you are done, write "complete" as the last line of your progress file, then return.\n', makeOpts(s.key, title))))
  stages.forEach((s, i) => {
    results[s.key] = rs[i]
    if (rs[i]) { done.push(s.key); log(s.key + ': ' + String(rs[i].summary || '').slice(0, 200)) } else { failed.push(s.key); log(s.key + ': no result') }
  })
  if (failed.length) { stoppedAt = title; log('stopping after ' + title + '; resume this run to continue (AUTO_RESUME.md)') }
}

await wave('Prepare', [{ key: 'decks:prep', prompt: DECKS_PREP() }, { key: 'fix:notes', prompt: FIX_NOTES() }])

// The join and the publish wait for midterm-read (args.join and args.live release them; AUTO_RESUME.md, "The run site-1208").
const live = liveOf()
const released = args && args.join === true && live.version && live.id && live.commit
const held = !stoppedAt && !released
if (held) log('holding before Join: midterm-read owns the site kit until it is done (args.join and args.live release it)')
else if (!stoppedAt) {
  await wave('Join', [{ key: 'site:join', prompt: JOIN() }])
  await wave('Publish', [{ key: 'site:publish', prompt: PUBLISH() }])
}

return {
  run_state: stoppedAt ? 'RUN_STATE_STOPPED' : (held ? 'RUN_STATE_HELD' : 'RUN_STATE_COMPLETE'),
  stopped_after: stoppedAt,
  done,
  failed,
  results,
}
