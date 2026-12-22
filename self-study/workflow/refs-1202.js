export const meta = {
  name: 'refs-1202',
  description: 'Five references the learner sent on 2026-12-02 (one on logistic regression for the log-odds section of chapter 11, four on FMEA for team-project day 8): read each to its end and record checked facts, verify them independently, then write them into the notes, rebuild the two pages and publish them in the site',
  whenToUse: 'Resume with the args of refs-1202.args.json and resumeFromRunId; the last stage runs only when args.apply is true, after the run robotics-next has ended (AUTO_RESUME.md)',
  phases: [
    { title: 'Read' },
    { title: 'Check' },
    { title: 'Apply and publish' },
  ],
}

// Written 2026-12-02 at about 20:00 by the main session, while the run robotics-next was in its last two stages
// (site:joinC, then site:final), which own the site kit, the course index, the notes pages and every publish.
// - The two reading stages and the check stage write only into the facts files (R/ch11/sources.md,
//   R/team/sources.md) and their scratch folders, so they run beside robotics-next.
// - The last stage (refs:apply) edits the notes, rebuilds two pages and publishes. It must not run beside a stage of
//   robotics-next, so it starts only when args.apply is true. The main session sets that after robotics-next is DONE
//   and resumes this run: apply is not part of any prompt, so the three finished calls come from the cache.
// - No retries and no records that stand in for calls. A stage that was cut off continues from its progress file.

const SP = 'C:/opt/sesac/machine-learning-self-study/self-study'
const R = SP + '/robotics'
const ROB = 'C:/opt/sesac/robotics'
const PROJ = 'C:/opt/sesac/robo-cleaner'
const PY = 'C:/opt/sesac/machine-learning/.venv/Scripts/python.exe'
const SCRATCH = 'C:/Users/user/AppData/Local/Temp/claude/eb51a92f45bdad13/89e07bf3-e3c7-4612-aa56-4f2c2ba39594/scratchpad'
const RENV = SCRATCH + '/rob-env/.venv/Scripts/python.exe'
const WORK = SCRATCH + '/refs'
const PROG_DIR = SP + '/workflow/progress'
const SITE_SLUG = '6bb4fdba-0d78-4ee1-a976-0da73773178a'
const SITE_URL = 'https://claude.ai/code/artifact/' + SITE_SLUG

const prog = (key) => PROG_DIR + '/' + key.replace(/:/g, '-') + '.md'

const LINK_LOGIT = 'https://bigdata.dongguk.ac.kr/lectures/med_stat/_book/로지스틱-회귀모형.html'
const LINKS_FMEA = [
  'https://en.wikipedia.org/wiki/Failure_Mode,_Effects,_and_Criticality_Analysis',
  'https://www.ibm.com/think/topics/fmea',
  'https://www.cms.gov/Medicare/Provider-Enrollment-and-Certification/QAPI/Downloads/GuidanceForFMEA.pdf',
  'https://pmc.ncbi.nlm.nih.gov/articles/PMC10229026/',
]

const COMMON = `
CONTEXT (you have no other context; CLAUDE.md is injected and stays in force)
- The learner is an adult Korean student in the SeSAC robotics bootcamp "로봇을 움직이는 AI 개발자" (2026-09 to 2027-03), aiming at AI robotics work. Learner-facing text is Korean in the polite 합니다 style with the copy rules of CLAUDE.md (short sentences; no em or en dashes, no emoji, no exclamation marks, no "A가 아니라 B"; the English term in parentheses on first use); code is English.
- What this work is for, in the learner's words of 2026-12-01: "산발적으로 흩어진 내용과 Artifacts 를 서로 관련 있는 내용끼리 모으는 목적". So related content is gathered and linked. When the learner sends bare links, they are sources to fold into the chapter they belong to.
- On 2026-12-02 at about 19:58 the learner sent five bare links in two groups. First group: ${LINK_LOGIT} . Second group: ${LINKS_FMEA.join(' , ')} .
- The learner's rule of 2026-12-02 for such sources: "글이 길더라도 정확한 내용을 보장하기 위해 노력". CLAUDE.md, section Rules, has the method ("Read a source to its end before writing down what it says"): follow it to the letter. In short: read all of the source (a long web page with the offset WebFetch gives, until no body text is left; Wikipedia section by section with w/api.php?action=parse&page=<title>&prop=wikitext&section=<n>&format=json; a PDF that WebFetch saves as a file with pdftotext, every page); what WebFetch's small model writes about a page is a summary and not the source, so ask it for the text itself, section by section, and check quotes and numbers a second time; then check every fact you wrote against the source once more; record what you read and how; say plainly what could not be read.
- A check for a human (CAPTCHA), a login or a refusal is never worked around. Look for an open copy of the same text from an official service, or report that the text could not be read. Do not use the browser tools (mcp__claude-in-chrome): the browser is the learner's and the main session alone uses it.
- Send nothing about the learner to outside services: fetch the public addresses only.

THIS RUN
- The run robotics-next may be working beside you (its stages site:joinC and site:final own SP/site, R/course-index, R/published.json, the pages and every publish). Never write outside the scope your task names. Never run git commands that change anything: the main session commits.

FOLDERS AND TOOLS
- SP = ${SP}, R = ${R}, ROB = ${ROB} (the course repository: read-only, never run its scripts in place), PROJ = ${PROJ} (the learner's public project: read-only).
- Slide text: SP/decks/data/<id>.json (pages[n-1].text). Slide pictures (SP/decks/img/<id>/) only where a table or a figure carries the meaning, several slides to a sheet.
- Python: PY = ${PY} (stdlib). RENV = ${RENV} has numpy and scipy if you need them; install nothing into it. Set PYTHONIOENCODING=utf-8 and PYTHONDONTWRITEBYTECODE=1. Your scratch folder is ${WORK}/<your stage key with ":" written as "-">. ${SCRATCH}/copy_check.py <file> counts dashes, exclamation marks and "A가 아니라 B" in a Korean file.
- Never open anything under C:/opt/sesac2026/members or C:/opt/sesac/exercise/members, and never list C:/opt/sesac2026.

WORKING UNDER THE USAGE LIMIT
- A usage limit can stop you at any moment; your stage then starts again from the top with this same prompt. Your progress file PROG (path in your task) is where you continue from: read it first if it exists. If it says that the stage is complete, check the files its last entry names and return your report at once. Otherwise create it in your first minutes and append one line after every step: what is done, which files, what is next. Take clock times from the date command.
- Save text you fetched in your scratch folder as you go, so that a restart does not fetch it again.
- Token thrift: never print large files; do not redo work that is saved.
`

const LOGIT = `
TASK (stage refs:logit): read the first link to its end and record its facts for chapter 11. Write scope: R/ch11/sources.md (add to it; do not rewrite what is there) and your scratch folder. Everything else is read-only for you, R/ch11/notes.md included (stage refs:apply writes the notes later). PROG = ${prog('refs:logit')}.
THE SOURCE: ${LINK_LOGIT} (percent-encode the Korean part of the path if a tool needs it). It is the chapter on the logistic regression model of an online lecture book on medical statistics. It belongs with section 11.4 of chapter 11, 확률, 오즈, 로그 오즈 (R/ch11/notes.md, the sections "### 11.4 확률, 오즈, 로그 오즈" and "### 11.4 곱셈 대신 덧셈 한 번"; deck slampid pages 28, 29, 34, 35 and 36), and with reference 5 of R/ch11/sources.md (Rotella: Probability, log-odds, and odds).
1. Read R/ch11/sources.md whole (the form of the entries, reference 5, the parts "수업 자료와 이어지는 곳" and "읽은 범위와 대조"), the two notes sections named above, and the text of those deck pages.
2. Read the chapter to its end: every section, formula, table, code block, program output and figure caption. Note the title of the book, who wrote it as the page gives it, the chapter number and title, and a date or version if the page gives one (write "not given" if it does not). If the page links to other chapters, this page alone is the source: name a neighbour only as a pointer.
3. Write the entry "## 10. <the source's title>" after entry 9, in Korean, in the form of the other entries: the link, what the source is, then the facts in the order of the source, each short and exact with the section it stands in. Expect: the definitions of odds, odds ratio and logit; the model equation and its inverse (the logistic or sigmoid function); how a coefficient is read (a change in log-odds; exp of it as an odds ratio); how the model is fitted and tested; the worked examples with their numbers; code and its output. Write formulas in the notation of the notes (p, o, l) where the thing is the same, and say where the source's notation differs (natural logarithm or base 10, symbols, rounding).
4. Recompute every worked number you record (odds, log-odds, probabilities, odds ratios, confidence limits if the source gives what is needed) with PY, and say in the entry that you did. Where the source itself is wrong or inconsistent (a typo in a number, a formula that does not match its example), record it under a line "원문이 틀린 곳", the way entries 3, 5 and 7 do, with your computation.
5. Add to "수업 자료와 이어지는 곳" three to six lines for this reference that a later stage can turn into a paragraph of the notes: what it adds to 11.4 that the deck, the manuscript and reference 5 do not have, what repeats reference 5, where it differs from it, and how its log-odds meet the occupancy-grid update (each observation adds a fixed log-odds; deck numbers 0.85, -0.4 and the limits of plus and minus 5). Mark every line as a fact of the source or as your link to the course.
6. Add the row for reference 10 to the table "읽은 범위와 대조": what you read (sections, characters), how (which calls), and the result of checking each recorded fact against the text once more.
7. If the page cannot be read, write that into the entry and into open_issues and stop there: record nothing from memory.
`

const FMEA = `
TASK (stage refs:fmea): read the four links of the second group to their ends and record their facts for team-project day 8. Write scope: R/team/sources.md (add a section after the FEA section; do not rewrite what is there) and your scratch folder. Everything else is read-only for you, R/team/notes.md included (stage refs:apply writes the notes later). PROG = ${prog('refs:fmea')}.
THE SOURCES: (1) ${LINKS_FMEA[0]} (2) ${LINKS_FMEA[1]} (3) ${LINKS_FMEA[2]} (4) ${LINKS_FMEA[3]} . They are about failure mode and effects analysis (FMEA) and its extension with criticality (FMECA). They belong with team-project day 8: deck team8 (팀프로젝트 8일차: 동작 설계와 위험성 평가, 19 pages). Its page 13 gives the course's own risk assessment (the columns 위험, 언제, 피해, 심각도, 가능성, 대책), pages 14 to 16 are the example risk documents of the robots A, B and C, and page 17 (전공자는 이렇게 한다) has one table row on FMEA ("고장 영향 분석 | FMEA | 부품마다 고장 나면 어떤 일이 생기는지 표로") and the term line "FMEA failure mode and effects analysis. 고장 형태와 영향 분석". They also belong with the section "## 8일차 동작 설계와 위험성 평가" of R/team/notes.md (item 12 of 교안의 흐름 is deck page 17) and with the risk material among the drafts of the learner's project, which the part 내 프로젝트 초안 of that section names: R/team/repo/docs/architecture.md (the section D08 안전 개념, five lines S-01 to S-05) for safety risks, and concept.md, mechanism.md and platform.md for project risks.
1. Read R/team/sources.md whole (its FEA section is the model: one entry per source, then "자료끼리 다른 곳", "읽은 범위와 대조", "이 프로젝트와 이어지는 곳"), the day-8 section of R/team/notes.md, the text of deck team8 pages 13 to 17 (look at those pages as pictures if a table does not read well as text), and the risk drafts.
2. Read each source to its end.
   (1) Wikipedia: every section through the section API, the lead included. Expect history and standards (MIL-P-1629, MIL-STD-1629A and others), the steps of the analysis, severity classes, the criticality numbers with their formulas and the meaning of every symbol, the criticality matrix, and criticism or limits.
   (2) The IBM page: all of it (definition, kinds of FMEA, steps, scoring, the risk priority number, benefits, limits, examples).
   (3) The CMS PDF: every page (purpose, the steps, the rating scales and their wording, the form or worked example, who takes part).
   (4) The PMC article: every section, table and figure caption, the scales and the numbers it reports, its limits, and its bibliographic record (authors, title, journal, year, volume, pages, DOI). If the PMC page refuses WebFetch or shows a check for a human, do not work around it: read the same open-access text through an official service, NCBI E-utilities (https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pmc&id=10229026) or Europe PMC (https://www.ebi.ac.uk/europepmc/webservices/rest/PMC10229026/fullTextXML), and say which one you used. If no full text is to be had that way, say plainly which parts could not be read.
3. Write the section "## 8일차 위험성 평가: 고장 형태와 영향 분석(FMEA) (2026-12-02에 받은 링크 넷)" in Korean, one entry per source: what it is (who, when, what kind of document), then its facts in the order of the source, each short and exact with the place it stands in. Use the deck's Korean for the name (고장 형태와 영향 분석) and give the English term in parentheses on first use: 고장 형태(failure mode), 영향(effect), 원인(cause), 심각도(severity), 발생도(occurrence), 검출도(detection), 위험 우선순위 수(risk priority number, RPN), 치명도(criticality). Write formulas as code spans (the team page has no MathJax).
4. "자료끼리 다른 곳": where the four differ, each in its own terms: FMEA and FMECA; RPN from three ratings and the criticality number or matrix; the scales (their range and wording); who does the analysis and when; the field (military and aerospace hardware, industry in general, health care).
5. Recompute every worked number you record (an RPN, a criticality number) with PY and say that you did. Record an error of a source under a line "원문이 틀린 곳" (entries 3, 5 and 7 of R/ch11/sources.md show the form), with your computation.
6. "이 프로젝트와 이어지는 곳": how FMEA meets the course's risk assessment of day 8 (quote the columns of the deck's own risk table with the page) and the learner's risk drafts (name the file and section; say what an FMEA row has that the draft's table has not: failure mode, cause, effect, detection). Mark every line as a fact of a source, a fact of the deck or a draft, or your link. Invent no number for the project.
7. "읽은 범위와 대조": a table with one row per source: what was read (sections, pages, characters), how (which calls or services), and the result of checking each recorded fact against the text once more.
`

const clip = (s, n) => { const t = String(s == null ? '' : s); return t.length > n ? t.slice(0, n) + ' [...]' : t }
const listOf = (a, n) => (Array.isArray(a) && a.length) ? a.slice(0, n).map((x) => '  - ' + clip(x, 400)).join('\n') : '  (none)'
const results = {}
const brief = (key) => {
  const r = results[key]
  if (!r) return key + ': no report'
  return key + ':\n' + clip(r.summary, 1800) + '\n open issues:\n' + listOf(r.open_issues, 8) + '\n fixed:\n' + listOf(r.fixed, 6)
}

const CHECK = () => `
TASK (stage refs:check): check independently what the stages refs:logit and refs:fmea recorded, and fix what is wrong. You did not do that work: take a recorded fact as wrong until the source says it. Write scope: R/ch11/sources.md (entry 10 and the lines for reference 10 in its two closing parts, nothing else), R/team/sources.md (the section on FMEA, nothing else) and your scratch folder. PROG = ${prog('refs:check')}.
1. Fetch each of the five sources again yourself, to its end, by the rules above. Do not start from the other stages' scratch files: the point is a second reading.
2. For every recorded fact (every number, year, name, standard, formula, symbol, scale wording, quoted term and bibliographic field), find the sentence, formula or table cell in the source and write one line into a list in your scratch folder: CONFIRMED with the place, WRONG with what the source says, or NOT IN TEXT. Every line of "자료끼리 다른 곳" and every "원문이 틀린 곳" as well (recompute those).
3. Fix the entries in place. Remove what is not in the text. Add what the source says that the course section needs and the entry lacks, in a few lines.
4. The lines that tie a source to the course ("수업 자료와 이어지는 곳" for reference 10; "이 프로젝트와 이어지는 곳" for FMEA): check each against the deck page (SP/decks/data/slampid.json pages 28, 29, 34 to 36; SP/decks/data/team8.json pages 13 to 17), the notes section or the draft it names.
5. Add to each table "읽은 범위와 대조" one line per source for your pass: how many facts you checked, how many were wrong or missing from the text, and what you changed.
6. Copy rules on the new Korean text: run copy_check.py on both files and fix what the new parts add.
7. Return in summary the counts per source and the corrections, and in open_issues what could not be read or checked.
WHAT THE STAGES BEFORE YOU REPORTED (their own words, not evidence)
${brief('refs:logit')}
${brief('refs:fmea')}
`

const PUBLISH = `
PUBLISHING TO THE SITE
- Publishing goes through the MCP server claude-artifacts. Load the schemas with ToolSearch ("select:mcp__claude-artifacts__guide,mcp__claude-artifacts__get_artifact,mcp__claude-artifacts__list_files,mcp__claude-artifacts__publish_files,mcp__claude-artifacts__read_file") and read the server's rules once: guide with topic "pages".
- The site is the artifact with the slug ${SITE_SLUG} (${SITE_URL}). get_artifact gives its live version id (SP/site/STATE.md says which stage published it); list_files gives the served paths: keep every path exactly as listed.
- Publish with publish_files: slug, base_version = the live version id, and files = one entry {as: <served path, for example ch11/index.html>, path: <the absolute path of that file under SP/site/out>} for index.html and for only the files you add or change. A file you leave out stays as it is (the default mode, patch). Never call publish_files without slug: that creates a second artifact. Never pass title, icon or contract, never use mode "replace", and never use publish_version or edit_version on the site. If get_artifact reports a read value other than owner, pass it as shared_live the way the tool's description says; change nothing about sharing.
- One call takes at most 256 files, 32 MiB a file and 64 MiB in all. If a call is refused with a conflict, do what the refusal says; no other stage publishes while you run.
- Read before you publish: every changed page as a complete diff against its live version. SP/site/out as committed in git is the last published state when SP/site/STATE.md says that out equals the published version (git diff -- self-study/site/out/<path> then shows your change); read_file fetches a served file when you need the live bytes.
- After publishing, fetch three of the files you sent with read_file and compare them with SP/site/out. Record the version id in your STATE sections.
- People outside the learner's organization have been invited to open this artifact. Publish study material only.
- List in open_issues what can only be checked in the real viewer, with what to click and what should happen (the main session checks it there through the learner's browser).
`

const APPLY = () => `
TASK (stage refs:apply): write the checked references into the study notes, rebuild the two pages and publish them in the site. The main session starts this stage after the run robotics-next has ended: no other stage is running, and the site kit is yours for this stage. Write scope: R/ch11/notes.md, R/ch11/page, R/ch11/STATE.md, R/team/notes.md, R/team/page, R/team/STATE.md, SP/site (links.json, anchors.json, STATE.md, README.md where a line must change, out/ through build_site.py, publish_files.json), R/published.json (dates and versions, in the form the earlier stages used), and the outputs of the builds you run. Not: R/team/repo (this stage writes no drafts), PROJ, the guide, SP/depth, R/course-index (unless a build needs it rerun unchanged). PROG = ${prog('refs:apply')}.
0. Read first: the sections site:joinC and site:final of SP/site/STATE.md (the live version, whether SP/site/out equals it, how those stages published) and SP/site/README.md; R/ch11/STATE.md and R/team/STATE.md (how each page is built and checked); entry 10 of R/ch11/sources.md with its lines in the two closing parts; the FMEA section of R/team/sources.md. If the run robotics-next has not ended (its state is in SP/workflow/robotics-next.state.json and SP/HANDOFF.md), stop and say so.
1. Chapter 11, R/ch11/notes.md. The notes take outside references from R/ch11/sources.md only: write nothing that the facts file does not have. In "### 11.4 확률, 오즈, 로그 오즈": a short passage on what reference 10 adds, marked as coming from that reference: the logit and its inverse as the same pair as l and p of this section; the coefficient of a logistic regression as a change in log-odds and its exponential as an odds ratio, set beside the grid update where each observation adds a fixed log-odds; one worked number of the source, as the facts file has it. The heading's list of references gains 10. The reading list of session 12 (더 읽을거리) gets the link with one line on what to read it for. The passage is an addition: the section keeps its flow and the deck's numbers (0.85, -0.4, plus and minus 5). The page build refuses notes text that names working files (LEFTOVER in R/ch11/page/build.py: "sources.md", "이 노트", "notes.md" and more) unless its map rewrites the phrase: word the passage so that the page needs no such phrase, or extend the map the way it is done for references 1 to 9.
2. Team-project day 8, R/team/notes.md. In 교안의 흐름 of the day-8 section, placed the way day 6 places its paragraph on structural analysis with three links (search for "구조 해석(FEA"): one or two paragraphs on FMEA and FMECA from the facts file (what one row of an FMEA holds; severity, occurrence, detection and the risk priority number with the scales as the sources give them; criticality in FMECA; where the sources differ; how this sits beside the course's own risk table of deck pages 13 to 16), formulas as code spans, then the four links with a line each. In 내 프로젝트 초안 of day 8 (a list that says, for each thing the deck asks for, what the project already has and what is left; this day has no drafts yet): add to the item 안전 위험(D08 갱신), or as one item after it, what an FMEA-style table would add to the project's safety table (R/team/repo/docs/architecture.md, D08 안전 개념), with no invented number. The five fixed parts per day stay as R/team/page/build.py reads them.
3. See-also links (SP/site/links.json) only where sections truly belong together: 11.4 of chapter 11 with the section of the page symbols that has the sigmoid, in both directions if both gain. Run anchors.py and see_also.py.
4. Rebuild and check: the chapter 11 page with R/ch11/page/build.py (it stops on what it does not handle: extend its maps if needed), its tests, and R/ch4/page/check_page.js in four views; the team page with its build and checks, every fold open. Then SP/site/build_site.py for ch11, team and any page whose links changed, test_site.py, and check_site.js on those keys and the main page with --strips=sample. Look at the changed sections in screenshots at 1280 and 400 px.
5. Publish the changed files by the procedure below.
6. Records: a section "refs:apply" in R/ch11/STATE.md, R/team/STATE.md and SP/site/STATE.md (with the version id), and R/published.json.
7. Return in open_issues what the main session should check in the real viewer and what CLAUDE.md or SP/HANDOFF.md should say now.
WHAT THE STAGES BEFORE YOU REPORTED (their own words, not evidence)
${brief('refs:logit')}
${brief('refs:fmea')}
${brief('refs:check')}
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

// Efforts: reading and checking at max (the learner's rule on sources); the last stage builds, diffs and publishes.
const EFFORT = { 'refs:logit': 'max', 'refs:fmea': 'max', 'refs:check': 'max', 'refs:apply': 'high' }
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

await wave('Read', [
  { key: 'refs:logit', prompt: LOGIT },
  { key: 'refs:fmea', prompt: FMEA },
])
await wave('Check', [{ key: 'refs:check', prompt: CHECK() }])

let held = null
if (!stoppedAt && !apply) {
  held = 'Apply and publish'
  log('held before Apply and publish: set "apply": true in refs-1202.args.json after robotics-next is DONE, then resume')
}
if (!held) await wave('Apply and publish', [{ key: 'refs:apply', prompt: PUBLISH + APPLY() }])

return {
  run_state: stoppedAt ? 'RUN_STATE_STOPPED' : (held ? 'RUN_STATE_HELD' : 'RUN_STATE_COMPLETE'),
  stopped_after: stoppedAt,
  held_before: held,
  done,
  failed,
  results,
}
