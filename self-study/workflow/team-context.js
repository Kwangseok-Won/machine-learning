export const meta = {
  name: 'team-context',
  description: 'Read the team-project decks of days 1 to 9 page by page with the cheapest accurate text tool, map the course\'s document management codes and the R numbers by day, and check the map independently',
  whenToUse: 'Resume with the args of team-context.args.json and resumeFromRunId (AUTO_RESUME.md, section "The run team-context"). The main session redoes the requirements rows of robo-cleaner afterwards.',
  phases: [
    { title: 'Read the decks' },
    { title: 'Map the codes' },
    { title: 'Check the map' },
  ],
}

// Written 2026-12-07 at about 18:00 by the main session.
// - Wave 1: three readers with disjoint write scopes (one digest file each). Waves 2 and 3: one stage each.
// - No stage writes to the learner's project. No retries and no records that stand in for calls.
//   A stage that was cut off continues from its progress file.

const SP = 'C:/opt/sesac/machine-learning-self-study/self-study'
const R = SP + '/robotics'
const CTX = R + '/team/context'
const DECKS = SP + '/decks'
const PY = 'C:/opt/sesac/machine-learning/.venv/Scripts/python.exe'
const SCRATCH = 'C:/Users/user/AppData/Local/Temp/claude/eb51a92f45bdad13/89e07bf3-e3c7-4612-aa56-4f2c2ba39594/scratchpad'
const W = SCRATCH + '/team-context'
const ARCH = R + '/team/archive/robo-cleaner-2026-12-07'
const PROJ = 'C:/opt/sesac/robo-cleaner'
const PROG_DIR = SP + '/workflow/progress'

const prog = (key) => PROG_DIR + '/' + key.replace(/:/g, '-') + '.md'

const COMMON = `
CONTEXT (you have no other context; CLAUDE.md is injected and stays in force)
- The learner is an adult Korean student in the SeSAC robotics bootcamp. The course's team project gives one deck per day (팀프로젝트 1일차 to 9일차; PDFs in C:/opt/sesac/robotics/docs, read-only) and asks for a set of documents per day. Each document has a deliverable number (D01~D19) and a header line. The learner's own project is robo-cleaner (PROJ = ${PROJ}, PUBLIC on GitHub): a fixed SO-101 arm that tidies blocks on a desk into two bins, in MuJoCo and ROS 2. It goes one day at a time on the learner's own commits. Day 4 is pushed as commit bc3b604 (2026-12-07 17:08).
- What happened on 2026-12-07:
  - The main session listed an open issue for the learner: "requirements.md: 빠진 R-04~R-07 줄". The table "② 요구사항 표" of docs/requirements.md has the rows R-01 to R-03 only, while the same file's priority and test tables, docs/architecture.md and README.md already cite R-04 to R-07.
  - The learner answered at about 17:10, verbatim: "\`requirements.md\`: 빠진 R-0n 줄도 n일차에 맞게 작성할 것".
  - The main session read that as "row R-0n is written on day n". At 17:18 it put one R-04 row into the project's docs/requirements.md, uncommitted. The project's working tree differs from bc3b604 by that one line.
  - The learner at about 17:40, verbatim (line breaks as " / "): "Claude가 잘못 이해했음. / 여러 가지 문서 관리 코드 중에서 / 일자체 맞는 R-숫자를 넣으라는 지시였음 / 우선 Claude에 맥락 입력을 하기 위해 \`C:\\opt\\sesac\\robotics\\docs\\팀프로젝트 9일차 구조 설계와 개발 기준.pdf\` 까지 PDFium, pdftotext, Ghostscript 도구 중에 비용이 낮으면서 내용은 정확한 툴을 번갈아 사용하면서 읽을 것". "일자체" is not a word; it is most likely a typo of "일차에" or "일자에" (fitting the day). So the mapping of an R number to the day of the same number was wrong, the instruction is about the R numbers that fit the day among the course's various document management codes, and the decks of days 1 to 9 are to be read first.
- This run reads the nine decks (wave 1), builds a map of the document management codes and of the R numbers by day (wave 2) and checks the map independently (wave 3). The main session then redoes the requirements rows in the project. No stage writes to the project.

FOLDERS AND TOOLS
- SP = ${SP}, R = ${R}, CTX = ${CTX} (this run's output folder), DECKS = ${DECKS}, W = ${W} (scratch; your own subfolder W/<stage key with ":" written as "-">). PY = ${PY}. Set PYTHONIOENCODING=utf-8 and PYTHONDONTWRITEBYTECODE=1.
- The decks (read-only): DECKS/data/team1.json to team9.json hold the kit's text of every page (pages[n-1].text). Their sha256 equals the PDFs in C:/opt/sesac/robotics/docs (checked before this run). Pages: team1 16, team2 13, team3 16, team4 19, team5 23, team6 17, team7 25, team8 19, team9 23 (171).
- The project (read-only for every stage): git -C ${PROJ} show bc3b604:<path>, git -C ${PROJ} diff, git -C ${PROJ} log. Never run anything inside it and never change it.
- Write scope: your output file in CTX (named in your task), your progress file, your scratch subfolder. Nothing else: not the project, not DECKS, not the course repository, not ARCH = ${ARCH}. Never open anything under C:/opt/sesac2026/members or C:/opt/sesac/exercise/members, and never list C:/opt/sesac2026.

HOW TO READ A DECK PAGE (the learner's rule: alternate PDFium, pdftotext and Ghostscript, and take the cheapest tool whose content is accurate)
- Measured before this run (CTX/tools.json, made by CTX/compare_tools.py): on all 171 pages the kit's text (PDFium, already extracted) has the same characters as Ghostscript's txtwrite; pdftotext agrees too, except that it drops one hyphen on team1 p15 and on team3 p10. The decks are pictures with an invisible text layer, so the tools differ only in the ORDER of the text.
- So read every page in the kit's text first (it costs nothing to extract and reads the slide box by box): cd ${DECKS} && ${PY} -X utf8 fix_tools.py text team<N> all (or a range such as 1-8).
- Where a table's rows are hard to put back together from the kit's order (a cell wrapped over two lines, two columns of boxes side by side), run ${PY} -X utf8 fix_tools.py alt team<N> <n>. Ghostscript keeps each table row on one line (seen on team3 p9); pdftotext's reading order is a third arrangement. pdftotext -layout puts table cells on the wrong lines when a slide has two columns (seen on team3 p9), so it is not used for tables.
- Look at the picture only where a diagram carries the meaning (the arrows of a module loop, a state machine, a structure diagram, a flow of functions, a reach or sensor check figure) or where the texts still leave a doubt: ${PY} -X utf8 fix_tools.py sheet team<N> <n> [<n> ...] --out <png in your scratch subfolder> (up to four pages on one sheet), then Read the png. A sheet of four costs about 490 tokens; a page of text about 450.
- Record for every page which text you read: PDFium, Ghostscript, pdftotext, 그림.

STYLE OF WHAT YOU WRITE
- Korean in the polite 합니다 style with short sentences for your own sentences; no em or en dashes, no emoji, no exclamation marks. Slide wording you quote stays as the slide has it, in quotation marks.
- Every fact carries its source: a deck page as "teamN pK", a project file as its path at bc3b604.

WORKING UNDER THE USAGE LIMIT
- A usage limit can stop you at any moment; your stage then starts again from the top with this same prompt. Your progress file PROG (path in your task) is where you continue from: read it first if it exists. If it says that the stage is complete, check the files its last entry names and return your report at once. Otherwise create it in your first minutes and append one line after every step: what is done, which files, what is next. Write your output file in parts as you go (one deck or one section at a time), so a restart keeps them. Take clock times from the date command. If writing the progress file is refused, go on without it.
- Token thrift: read each page once in the cheapest accurate text; save outputs to files and print summaries; do not redo saved work.
`

const GROUPS = [
  { key: 'read:d123', days: [1, 2, 3], file: CTX + '/read-days1-3.md' },
  { key: 'read:d456', days: [4, 5, 6], file: CTX + '/read-days4-6.md' },
  { key: 'read:d789', days: [7, 8, 9], file: CTX + '/read-days7-9.md' },
]

const READ = (g) => `
TASK (stage ${g.key}): read every page of the decks ${g.days.map((d) => 'team' + d).join(', ')} (팀프로젝트 ${g.days[0]}일차 to ${g.days[2]}일차) to their last page and write a faithful digest. PROG = ${prog(g.key)}. OUTPUT FILE = ${g.file}. Scratch: ${W}/${g.key.replace(/:/g, '-')}.
The digest stands in for the decks for the later stages and the main session, so it keeps every fact the decks give.
1. For every deck: a heading "## <d>일차: <deck title> (team<d>, <pages>쪽)". Then every page in order:
   ### team<d> p<n> · <the slide's title line>
   - 읽은 글: PDFium | PDFium + Ghostscript | PDFium + 그림 (what you actually used)
   Then the content: every statement, number, unit, file path, code and term of the page. Tables as Markdown tables with the cells as on the slide (rows put back together). Diagrams as a list of boxes and arrows (from the picture). The footer line (it names the source and often says "숫자는 설명용 가상의 값").
2. After each deck: "### 코드 정리 (team<d>)": a table of every code in that deck: code (D01, R-05, T-07, F-08, ①, and any other family, prefix or numbering), family, pages, role on the page (정의, 예시 줄, 인용, 팀에게 요구), meaning. Then the deliverables of the day (D numbers, names, file paths), what is submitted the next day, and every document header shown (the "D.. · .. · 관련 .." lines, quoted exactly).
3. Pay special attention to the numbering systems and their rules: who assigns numbers, what a prefix means, how documents cite each other's numbers, the header's "관련" field, the register (산출물 목록, register.md) and its columns, versions and status, how a number is added or changed later. Also to every R number and what the page does with it, every T number and how it pairs with R, and any code family that starts on that day.
4. Note errors of the slides (contradictions between pages, wrong arithmetic, typos) with page references, in a short list at the end of each deck. Do not change the digest text to fix them.
5. Do not interpret the learner's instruction (the next stage does that) and do not read the project.
Return: summary; decks [{deck, pages, tools: {pdfium: [pages], ghostscript: [pages], pdftotext: [pages], picture: [pages]}, codes: [{code, family, pages, role, meaning}], deliverables: [{code, name, file}], submit, headers: [string]}]; slide_errors; file.
`

const clip = (s, n) => { const t = String(s == null ? '' : s); return t.length > n ? t.slice(0, n) + ' [...]' : t }
const listOf = (a, n) => (Array.isArray(a) && a.length) ? a.slice(0, n).map((x) => '  - ' + clip(typeof x === 'string' ? x : JSON.stringify(x), 600)).join('\n') : '  (none)'
const results = {}
const readBrief = () => GROUPS.map((g) => {
  const r = results[g.key]
  return g.key + ' (' + g.file + '):\n' + (r ? clip(r.summary, 1500) + '\n slide errors:\n' + listOf(r.slide_errors, 15) : '  no report')
}).join('\n')

const MAP = () => `
TASK (stage codes:map): from the three digests (and the decks where a digest is unclear) build the map of the course's document management codes; read the project as it is; work out what the learner's instruction asks. PROG = ${prog('codes:map')}. OUTPUT FILE = ${CTX}/codes.md. Scratch: ${W}/codes-map.
1. Read the three digests in full: ${GROUPS.map((g) => g.file).join(', ')}. Confirm in the deck text (reading rule above) whatever you take from a digest that is unclear, and every fact on codes, numbers and headers that section 7 rests on.
2. Read the project read-only: every file under docs/ and README.md at bc3b604 (git -C ${PROJ} show bc3b604:<path>; git -C ${PROJ} ls-tree -r --name-only bc3b604 lists them), src/judge.py and tests/test_judge.py; git -C ${PROJ} diff (the one uncommitted line); git -C ${PROJ} log --stat --format='%h %ad %s' --date=iso (which day each document came in). Also R/team/STATE.md, sections "day4 (2026-12-07)", "day4c (2026-12-07)" and "day4 R-04 (2026-12-07)"; R/team/runs/day4-r04/; ARCH/worktree/docs/requirements.md (drafts written before the learner's own day-3 commit; material only, never evidence of what the learner wants).
3. Write codes.md (Korean, 합니다 style, tables where they help, every fact with its deck page or project path):
   1. 코드 체계 한눈에: every code family of days 1 to 9: format, meaning, the document that defines its numbers, the day and page where it first appears, the documents that cite it.
   2. 산출물 번호: every D number the decks name (D01~D19 as far as they appear): name, 실무 명칭, stage, day, file, roles; which day creates each and which later days update it.
   3. 문서 관리 규칙: the header format and what "관련" lists in each example header (quote them); register.md's columns, status and version rules; the change procedure (day 9); how numbers stay stable.
   4. 일차별 표: for days 1 to 9: deliverables, files submitted, code families introduced, codes cited, and the R numbers that appear (what the page does with each).
   5. R 번호의 길: for the examples (robots A, B, C) how each R number travels: the D03 table, its T pairing, D04 traceability, F (day 5), and the later days (reach list, sensing table, state machine and transitions, risk assessment, test list v2, WBS).
   6. 이 프로젝트의 4일차: the documents that exist (D numbers, files, headers quoted), the register's rows, the R table, and every R number each document cites; what the course expects to exist by day 4 and what is missing, by code family.
   7. 학습자의 지시: quote the messages. Give every reading of "빠진 R-0n 줄도 n일차에 맞게 작성할 것" together with "여러 가지 문서 관리 코드 중에서 일자체 맞는 R-숫자를 넣으라는 지시였음" that the decks and the project support, with the evidence for and against each. The reading "row R-n on day n" is ruled out by the learner. Recommend one. For it, give the exact changes to the project files as of day 4 (file, place, old text, new text, sources), in the learner's own style (their committed text is the model) and with nothing of day 5 or later. Say what happens to the uncommitted R-04 row.
4. Do not write to the project. Return: summary; readings [{reading, evidence_for, evidence_against}]; recommendation; proposed_changes [{file, where, old, new, reason, sources}]; open_questions; file.
WHAT THE READERS REPORTED (their own words, not evidence)
${readBrief()}
`

const CHECK = () => {
  const m = results['codes:map']
  const mb = m ? clip(m.summary, 2500) + '\n recommendation:\n' + clip(m.recommendation, 2500) + '\n proposed changes:\n' + listOf(m.proposed_changes, 20) + '\n open questions:\n' + listOf(m.open_questions, 10) : 'codes:map: no report'
  return `
TASK (stage codes:check): check ${CTX}/codes.md independently against the decks and the project, correct it in place, and give your own view of the learner's instruction. You did not write it: take its claims as unproven. PROG = ${prog('codes:check')}. Scratch: ${W}/codes-check.
1. Check every fact of sections 1 to 5 against the deck text (reading rule above; the digests are not evidence, the decks are) and every fact of section 6 against the project (git -C ${PROJ} show bc3b604:<path>, git -C ${PROJ} diff).
2. Look for what the map missed: read every page of team1, team3, team4, team5 and team9 yourself (the days that define or use the code system most), and search the text of all nine decks for every code pattern ([A-Z]{1,3}-?\\d{1,3}, circled numbers, "번호", "관련", "목록", "추적", "머리말").
3. Section 7: argue against the recommended reading before you accept it. Does each proposed change follow from the decks and the learner's words? Is it day 4 only? Is it in the learner's style (no 학습자, Claude, AI or drafting history; their terms; <br /> in table cells)? Is it consistent with the project's other documents (README's chain table, docs/architecture.md, the priority and test tables of docs/requirements.md, docs/register.md)?
4. Correct codes.md in place and keep its structure. Add at its end a section "8. 검토" with what you checked, what you corrected and where you disagree.
Return: summary; verdict; fixed; checks [{name, result}]; disagreements; readings (your final list); recommendation (final); proposed_changes (final, same fields); open_questions; file.
WHAT codes:map REPORTED (its own words, not evidence)
${mb}
`
}

const OUT = {
  type: 'object',
  properties: {
    summary: { type: 'string' },
    file: { type: 'string' },
    decks: { type: 'array', items: { type: 'object' } },
    slide_errors: { type: 'array', items: { type: 'string' } },
    readings: { type: 'array', items: { type: 'object' } },
    recommendation: { type: 'string' },
    proposed_changes: { type: 'array', items: { type: 'object' } },
    open_questions: { type: 'array', items: { type: 'string' } },
    verdict: { type: 'string' },
    fixed: { type: 'array', items: { type: 'string' } },
    checks: { type: 'array', items: { type: 'object' } },
    disagreements: { type: 'array', items: { type: 'string' } },
  },
  required: ['summary', 'file'],
}

const EFFORT = { 'read:d123': 'high', 'read:d456': 'high', 'read:d789': 'high', 'codes:map': 'max', 'codes:check': 'max' }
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

await wave('Read the decks', GROUPS.map((g) => ({ key: g.key, prompt: READ(g) })))
await wave('Map the codes', [{ key: 'codes:map', prompt: MAP() }])
await wave('Check the map', [{ key: 'codes:check', prompt: CHECK() }])

return {
  run_state: stoppedAt ? 'RUN_STATE_STOPPED' : 'RUN_STATE_COMPLETE',
  stopped_after: stoppedAt,
  done,
  failed,
  results,
}
