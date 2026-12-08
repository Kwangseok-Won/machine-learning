export const meta = {
  name: 'midterm-read',
  description: 'Read the six published 시험 대비 pages of the study site in full, decide every finding, fix the content and republish the pages that change',
  whenToUse: 'Resume with the args of midterm-read.args.json and resumeFromRunId (AUTO_RESUME.md, section "The run midterm-read").',
  phases: [
    { title: 'Read 1' },
    { title: 'Read 2' },
    { title: 'Read 3' },
    { title: 'Verify' },
    { title: 'Apply' },
  ],
}

// Written 2026-12-08 at about 09:30 by the main session.
// Why: midterm:publish (run midterm, 2026-12-08 about 08:58) published site version 36 with the six 시험 대비 pages after
// reading the shared CSS and page script, the overview's text, nine whole questions and machine scans of all six pages.
// It did not read the five question pages in full (about 907,000 characters of text). CLAUDE.md ("Read the whole final
// HTML before publishing") and the publishing tool require that everything sent has been read, and the site is shared
// with people outside the learner's organization. This run reads every line of the six served pages, decides every
// finding and republishes what changes.
// - Waves of at most four stages. The readers write only their progress files and scratch folders; read:verify writes
//   nothing of the project; read:apply alone owns the content files, the site kit, published.json and the publish.
// - No retries and no records that stand in for calls. A stage that was cut off continues from its progress file.
// - Verify runs only when the readers found something, Apply only when Verify returned edits or build changes; both
//   decisions depend only on cached results, so a resumed run makes the same calls.

const SP = 'C:/opt/sesac/machine-learning-self-study/self-study'
const M = SP + '/midterm'
const SITE = SP + '/site'
const R = SP + '/robotics'
const DECKS = SP + '/decks'
const PY = 'C:/opt/sesac/machine-learning/.venv/Scripts/python.exe'
const SCRATCH = 'C:/Users/user/AppData/Local/Temp/claude/eb51a92f45bdad13/89e07bf3-e3c7-4612-aa56-4f2c2ba39594/scratchpad'
const W = SCRATCH + '/midterm-read'
const SITE_SLUG = '6bb4fdba-0d78-4ee1-a976-0da73773178a'
const V36 = '1796687920-83af'
const V36_COMMIT = '9413bfb'
const PROG_DIR = SP + '/workflow/progress'

const prog = (key) => PROG_DIR + '/' + key.replace(/:/g, '-') + '.md'
const scr = (key) => W + '/' + key.replace(/:/g, '-')
const pad = (n) => String(n).padStart(3, '0')
const clip = (s, n) => { const t = String(s == null ? '' : s); return t.length > n ? t.slice(0, n) + ' [cut here; the whole text is in the stage\'s progress file]' : t }

const COMMON = `
CONTEXT (you have no other context; CLAUDE.md is injected and stays in force)
- The learner is an adult Korean student of the SeSAC bootcamp "로봇을 움직이는 AI 개발자". In the week of 2026-12-14 they sit a midterm on the textbook series 파이썬 백과 (github.com/playideas/python-book). They own a practice set of 300 questions (two PDFs in their personal folder; the text is in M/data/questions.json). On 2026-12-07 they asked for its short explanations to be filled in and enlarged with their study site "로봇 수업 자습서" as the reference, and on 2026-12-08 at 07:15 they said: "midterm 시험 대비 자료를 사이트에 게시".
- The run midterm (workflow/midterm.js, twenty stages, 2026-12-07 and 2026-12-08) wrote and checked that edition and published it as six pages of the site (slug ${SITE_SLUG}): site version 36, version id ${V36}, about 08:58 on 2026-12-08, 357 files. The pages: midterm (overview: how to use the pages, how the answers were verified, the answer table, the 44 questions whose original explanation was corrected, the chapter map, sources and licenses), midterm1 (Ⅰ 파이썬 실행 결과 예측, 1~60), midterm2 (Ⅱ 파이썬 개념, 61~120), midterm3 (Ⅲ 인공지능(딥러닝), 121~180), midterm4 (Ⅳ 로봇, 3권 1~6장, 181~240), midterm5 (Ⅳ 로봇, 3권 7~12장, 241~300). Result: no answer key changed; 256 맞음, 44 풀이 고침.
- Why this run: the stage that published read the shared CSS and page script, the overview's text, nine whole questions (1, 2, 60, 95, 156, 181, 228, 261, 294) and machine scans of the six pages, and published without reading the five question pages in full. The rule of this project (CLAUDE.md: read the whole final HTML before publishing) and of the publishing tool (nothing is distributed that has not been read) require that every byte sent has been read, and the site is shared with people outside the learner's organization, so it may hold study material only. This run reads every line of the six served pages now (ten readers of thirty questions and one for the overview), read:verify decides every finding, and read:apply fixes the content, rebuilds, reads the complete change and republishes what changed.
- The pages are also what the learner studies from: a wrong statement on them can cost marks. Every question was solved independently by its writer and its checker (and, for 1 to 120, by the verdict stage), so do not re-solve questions from scratch. Read what the page says and check what reads wrong.

FILES (SP = ${SP}; M = ${M}; SITE = ${SITE}; R = ${R}; DECKS = ${DECKS})
- SITE/out/<key>/index.html are the served files, byte-identical to version 36 (list_files gave 357 sha256 values equal to SITE/out on 2026-12-08) and committed in this worktree as ${V36_COMMIT}. Read these, never M/out (the standalone builds have no site bar and other link forms).
- What the pages are built from: M/data/questions.json (the exam's text: stem, code, options, answer, the original explanation "explanation", and notes on anomalies of the print), M/content/q<aaa>-<bbb>.md (the expansion, ten files of thirty questions; format below), M/build.py (writes M/out/*.html), SITE/build_site.py (wraps them into SITE/out with the site bar). M/README.md and M/STATE.md describe the build; M/check/*.md are the checkers' records (a row per question with what they verified); M/reports.json holds every stage's report; M/SOURCES.md and M/data/sources.json map the sources.
- Sources for checking a statement: the manuscripts (vol. 1 M/web/vol1/, vol. 2 M/web/vol2/, vol. 3 SP/guide/web/vol3/; text CC BY-NC-SA 4.0, code MIT), the site's notes R/<page>/notes.md and verified outputs R/en/<NN-name>/outputs/, the served site pages SITE/out/<key>/index.html and SITE/anchors.json (every section id with its heading), the decks DECKS/data/<id>.json (pages[n-1].text; DECKS/fixed/est.json holds the corrected text of the deck est).
- W = ${W} is scratch: use your own subfolder W/<your stage key with ":" written as "-">.
- PY = ${PY}: Python 3.14.10 with numpy, torch, scikit-learn, scipy, pandas and matplotlib. Run Python with PYTHONIOENCODING=utf-8 and PYTHONDONTWRITEBYTECODE=1 (MPLBACKEND=Agg when it plots). Run exam or book code only as a file in your scratch subfolder, with PY -I <file>.
- Never write to the learner's tmp folders, to C:/opt/sesac/robotics, C:/opt/sesac/robotics_python or C:/opt/sesac/machine-learning, and never run their scripts in place. Never open anything under C:/opt/sesac2026/members or C:/opt/sesac/exercise/members, and never list C:/opt/sesac2026.
- Write scope: what your task names, your progress file and your scratch subfolder. Nothing else. Do not commit.

CONTENT FORMAT (M/content/q<aaa>-<bbb>.md; M/build.py parses it strictly and stops on anything else)
- One section per question: "## <n>번", then the lines "판정: 맞음 | 풀이 고침 | 정답 고침 | 문항 결함", "정답: ① | ② | ③ | ④ | 없음", "확인: <how the answer was verified>" (shown on the page) and "출처: <local files with lines, deck pages>" (not shown; it says where the facts come from), then the parts "### 핵심", "### 풀이", optional "### 보기", "### 고친 곳" (exactly when 판정 is not 맞음), optional "### 더 알기", optional "### 해 보기" (a lead of one to three sentences, a python block, a text block with the output exactly as printed) and "### 함께 보기" (one link per bullet: [book:<vol>/<chapter>#<anchor>], [site:<key>#<anchor>], [deck:<id>#p<n>], [q:<n>] or [url:<address>], then its label). Inside the parts: paragraphs, lists, Markdown tables, fenced code, inline code, bold, TeX in \\( \\) and \\[ \\] (never dollar signs).
- Per question the page shows the number and chapter tag; the stem, code and options from questions.json (class "pdf"); then a fold "정답과 풀이" with the answer, the 판정 badge, "원래 풀이" (questions.json's explanation as printed, class "pdf"), 확인 and the parts.
- Line ends: q061-090.md has CRLF, the other nine files LF.

THE 판정 RULE (set 2026-12-08 and applied to all 300 questions)
풀이 고침 when any statement of the original explanation is false. That includes its account of how a wrong option arises: when the misreading it names, carried out exactly, gives something other than that option (even if part of it matches), the account is false. A statement that is false as written and right only in a loose reading counts as false; 고친 곳 then says how to read it. 맞음 when everything the original explanation says is true, even if it leaves things out; 보기 then completes it. 정답 고침 when the answer key is wrong; 문항 결함 when no option or more than one option is right, or the question cannot be answered as printed.

STYLE OF THE LEARNER-FACING KOREAN (everything on the pages outside the exam's own text, quotes and code)
Polite 합니다 style in short sentences. No em or en dashes, no emoji, no exclamation marks, no "A가 아니라 B" construction. The English term in parentheses at its first use within a question's parts, for example 과적합(overfitting). Quoted words of a book, a slide or the original explanation stay as they are.

PUBLISHABILITY (what may not be on the pages)
Anything that is not study material: personal data (a private person's name, an email address, a phone number; authors cited as sources are fine), a local path (C:/, /mnt/, \\Users\\, a scratchpad), the names of the private answer-key files of the study guide (solutions.py, verify.py, crosscheck.py, lessons/, edge-solutions/), anything from a members folder, a chat service or AI model named as the writer of the text, work marks (TODO, FIXME, a stage key such as check:q121, "main session", "workflow", "subagent"), text addressed to an AI, a secret or token, a long copy of third-party text beyond short quotes with their source.

WORKING UNDER THE USAGE LIMIT
- A usage limit can stop you at any moment; your stage then starts again from the top with this same prompt. PROG (path in your task) is where you continue from: read it first if it exists. If it says that the stage is complete, return your report at once from what it records. Otherwise create it in your first minutes and append after every step what is done (a reader: the line range read), every finding so far with all its fields, and what is next. A restart must not lose a finding. Take clock times from the date command. If writing PROG is refused, go on without it.
- A file that the Write tool refuses under a rule for subagents against report files: do not work around the refusal; put what it would hold into your report.
- Token thrift: read each line once, save the output of scripts to files and print summaries, do not redo saved work.
`

// Ten readers of thirty questions: the line ranges of the served pages of version 36 (measured 2026-12-08 09:25).
// They cover every line of the article regions without a gap; long = lines over 1,900 characters in the range.
const READERS = [
  { key: 'read:q001', page: 'midterm1', a: 1, b: 30, from: 320, to: 1734, long: [], shellLong: [307, 309], tail: [3151, 3396] },
  { key: 'read:q031', page: 'midterm1', a: 31, b: 60, from: 1735, to: 3150, long: [], shellLong: [307, 309], tail: [3151, 3396], fullShell: true },
  { key: 'read:q061', page: 'midterm2', a: 61, b: 90, from: 320, to: 1845, long: [], shellLong: [307, 309], tail: [3587, 3832], shellDiff: true },
  { key: 'read:q091', page: 'midterm2', a: 91, b: 120, from: 1846, to: 3586, long: [], shellLong: [307, 309], tail: [3587, 3832] },
  { key: 'read:q121', page: 'midterm3', a: 121, b: 150, from: 320, to: 2356, long: [], shellLong: [307, 309], tail: [4628, 4873], shellDiff: true },
  { key: 'read:q151', page: 'midterm3', a: 151, b: 180, from: 2357, to: 4627, long: [], shellLong: [307, 309], tail: [4628, 4873] },
  { key: 'read:q181', page: 'midterm4', a: 181, b: 210, from: 320, to: 1817, long: [1755], shellLong: [307], tail: [3112, 3357], shellDiff: true },
  { key: 'read:q211', page: 'midterm4', a: 211, b: 240, from: 1818, to: 3111, long: [], shellLong: [307], tail: [3112, 3357] },
  { key: 'read:q241', page: 'midterm5', a: 241, b: 270, from: 320, to: 1807, long: [1185, 1231], shellLong: [307], tail: [3286, 3531], shellDiff: true },
  { key: 'read:q271', page: 'midterm5', a: 271, b: 300, from: 1808, to: 3285, long: [2101], shellLong: [307], tail: [3286, 3531] },
]

const FINDING_FIELDS = `For every finding: q (the question number; 0 for the page's head, tail or overview text), kind (publish | exam-text | answer | fact | verdict | try | render | style | link), severity (must-fix: publishability, a wrong fact or number, a wrong answer or 판정, the exam's text wrong or missing, rendering that hides or garbles content; should-fix: misleading or unclear wording, a link that does not fit its label, a style-rule break; minor: a typo or awkward Korean), where (the part, and the content file with its line where you find it), quote (the exact text as it stands in the content file, questions.json or the page; short), problem, evidence (source and line, or the run and its output), fix (the replacement text for the content file in the content format, or what M/build.py does wrong).`

const READ = (r) => {
  const longs = r.long.length ? `lines ${r.long.join(', ')} of your range are over 1,900 characters:` : 'no line of your range is over 1,900 characters, but if you meet a cut line:'
  let shell = ''
  if (r.fullShell) {
    shell = `   f. The page shell: also read lines 1 to 319 of SITE/out/${r.page}/index.html (title, CSS, the site bar, the page header, the contents list and the first chapter heading) and lines ${r.tail[0]} to ${r.tail[1]} (the end of the last chapter, the page script). Lines ${r.shellLong.join(', ')} and 3246 are over 1,900 characters. Check the shell for publishability, and say what the script does (it may store nothing, and load nothing beyond the fonts and MathJax). The other four question pages differ from this shell only in their lines 1 and 307 to 319; their first readers check that.\n`
  } else if (r.shellDiff) {
    shell = `   f. The page shell: also read lines 1 and 307 to 319 of SITE/out/${r.page}/index.html (title, site bar, page header, contents list, first chapter heading; line${r.shellLong.length > 1 ? 's' : ''} ${r.shellLong.join(', ')} over 1,900 characters), and check with a script that every other line of its head (2 to 306) and every line of its tail (${r.tail[0]} to ${r.tail[1]}) equals the same line of SITE/out/midterm1/index.html (head lines 2 to 306; tail lines 3151 to 3396, which the reader of questions 31 to 60 reads). Report any difference.\n`
  }
  return `
TASK (stage ${r.key}): read lines ${r.from} to ${r.to} of the served page SITE/out/${r.page}/index.html, every line (questions ${r.a} to ${r.b} with the chapter headings between them), and report what must or should change. PROG = ${prog(r.key)}. Scratch: ${scr(r.key)}. Write scope: PROG and your scratch subfolder only; you change no file of the project. The content file of your questions is M/content/q${pad(r.a)}-${pad(r.b)}.md.
1. Read your lines in order with the Read tool (offset and limit, at most 250 lines a call) until every line of the range is read. The Read tool may cut a line longer than 2,000 characters: ${longs} print each such line whole with PY in pieces of 1,500 characters and read every piece. After every call append the range read and any new findings to PROG.
2. While you read, check every question:
   a. Publishability (the list above).
   b. The exam's own text (the elements with class "pdf": stem, code, options, original explanation) equals M/data/questions.json. Check it with one script over your range (parse the articles, strip the tags, unescape the entities, compare with the fields; report every difference), and see while you read that nothing is cut and that the code keeps its indentation and line breaks.
   c. Answer and 판정: the article's data-answer, the answer shown in the fold and questions.json's answer agree; the badge says the content file's 판정; a part "고친 곳" appears exactly when the 판정 is not 맞음.
   d. Every sentence of 확인 and of the parts: report a wrong statement (a fact, a number, a step of a trace or a calculation, a formula, a claim about what a book, a slide, the site or the original explanation says), a contradiction between parts or with the original explanation, a 판정 that THE 판정 RULE does not give (a 맞음 although the original explanation says something false; a 고친 곳 that does not hold), a 해 보기 whose shown output is not what its code prints (run every 해 보기 of your range as a file in your scratch subfolder and compare the output exactly) or whose code writes files in the folder it runs in, rendering damage (text cut, a broken table or list, Markdown or TeX left raw outside math, an entity shown as text such as &amp;lt;, a code block whose lines were joined, a formula that cannot render), and Korean outside quotes and code that breaks the style rules or is garbled. Before you report a wrong fact, check it against its source (the content file's 출처 line names it) or a run, and give the evidence.
   e. Links: one script over your range lists every <a href> with its label and checks it: a link inside the site (see how the page writes them) reaches an existing page and id, and the heading there fits the label (SITE/anchors.json); a deck link (decks/<id>/index.html#p<n>) goes to the page its label names, and that page's text (DECKS/data/<id>.json) teaches what the label says: read it; a book link's anchor exists in M/data/sources.json and its heading fits the label; a q link's target exists and the idea its label names is part of both questions (read the target's stem and options); a url link goes to a primary source. Report every mismatch.
${shell}3. ${FINDING_FIELDS}
Return: summary; read {from, to, calls, long_lines_printed}; findings; checks [{name, result}]; notes_for_main. With no findings, say so, and say what your scripts checked.
`
}

const OVERVIEW = () => `
TASK (stage read:overview): read the served overview page SITE/out/midterm/index.html, all 638 lines, and report what must or should change. PROG = ${prog('read:overview')}. Scratch: ${scr('read:overview')}. Write scope: PROG and your scratch subfolder only; you change no file of the project.
1. Read in order with the Read tool (offset and limit, at most 200 lines a call) until every line is read. Lines 307, 332, 333, 334, 335, 336, 389 and 488 are over 1,900 characters (the longest 51,579): print each whole with PY in pieces of 1,500 characters and read every piece. After every call append the range read and any new findings to PROG.
2. Check:
   a. Publishability (the list above), in the whole page: head, site bar, text, tables, links, script.
   b. Every claim the page makes about the edition and how it was made is true: compare with M/STATE.md, M/reports.json (the stages' own reports), M/check/*.md and M/data/questions.json (for example the Python version, what was run, how many questions were checked how, every count).
   c. The answer table: all 300 answers equal questions.json's (script).
   d. The list of corrected questions: exactly the questions whose 판정 in M/content/*.md is not 맞음 (script); each line's text is what the page says it is (it says it takes the start of that question's 고친 곳: check by script); each link goes to the right page and id.
   e. The chapter map: the counts per chapter equal questions.json's chapter tags; every link fits its label (SITE/anchors.json for site links).
   f. Sources and licenses are true to M/SOURCES.md and the repository (the manuscripts CC BY-NC-SA 4.0, their code MIT).
   g. The script: say what it does (it may store nothing, and load nothing beyond the fonts and MathJax).
   h. Korean outside quotes that breaks the style rules or is garbled; rendering damage.
3. ${FINDING_FIELDS}
Return: summary; read {from, to, calls, long_lines_printed}; findings; checks [{name, result}]; notes_for_main.
`

const READ_OUT = {
  type: 'object',
  properties: {
    summary: { type: 'string' },
    read: { type: 'object' },
    findings: { type: 'array', items: { type: 'object' } },
    checks: { type: 'array', items: { type: 'object' } },
    notes_for_main: { type: 'array', items: { type: 'string' } },
  },
  required: ['summary', 'read', 'findings'],
}

const VERIFY_OUT = {
  type: 'object',
  properties: {
    summary: { type: 'string' },
    decisions: { type: 'array', items: { type: 'object' } },
    edits: {
      type: 'array',
      items: {
        type: 'object',
        properties: { file: { type: 'string' }, q: { type: 'number' }, old: { type: 'string' }, new: { type: 'string' }, why: { type: 'string' } },
        required: ['file', 'q', 'old', 'new', 'why'],
      },
    },
    build_changes: { type: 'array', items: { type: 'object' } },
    notes_for_main: { type: 'array', items: { type: 'string' } },
  },
  required: ['summary', 'decisions', 'edits', 'build_changes'],
}

const APPLY_OUT = {
  type: 'object',
  properties: {
    summary: { type: 'string' },
    file: { type: 'string' },
    site_version: { type: 'string' },
    files_published: { type: 'array', items: { type: 'string' } },
    tests: { type: 'array', items: { type: 'object' } },
    issues: { type: 'array', items: { type: 'string' } },
    notes_for_main: { type: 'array', items: { type: 'string' } },
  },
  required: ['summary', 'file', 'site_version'],
}

const results = {}
const ALL_READERS = [...READERS.map((r) => r.key), 'read:overview']
const findingsOf = (key) => { const r = results[key]; return (r && Array.isArray(r.findings)) ? r.findings : [] }
const totalFindings = () => ALL_READERS.reduce((n, k) => n + findingsOf(k).length, 0)

const readersBrief = () => ALL_READERS.map((k) => {
  const r = results[k]
  if (!r) return k + ': no report'
  const f = findingsOf(k)
  return k + ' (' + f.length + ' findings; progress file ' + prog(k) + '):\n summary: ' + clip(r.summary, 1500) +
    '\n findings:\n' + (f.length ? f.map((x, i) => '  ' + (i + 1) + '. ' + clip(JSON.stringify(x), 3000)).join('\n') : '  (none)') +
    (Array.isArray(r.notes_for_main) && r.notes_for_main.length ? '\n notes:\n' + r.notes_for_main.map((x) => '  - ' + clip(x, 800)).join('\n') : '')
}).join('\n\n')

const VERIFY = () => `
TASK (stage read:verify): decide every finding of the eleven readers, and write the exact edits for those that hold. PROG = ${prog('read:verify')}. Scratch: ${scr('read:verify')}. Write scope: PROG and your scratch subfolder only; you change no file of the project (read:apply applies your edits).
1. The findings are below. A finding cut short below is whole in its reader's progress file. Merge duplicates.
2. For each finding, try first to refute it: read the content file, the page and the source it cites; run code as a file in your scratch subfolder where it applies. Decide fix (it holds, and the change makes the page right) or reject (it does not hold, or the change would not make the page better). Apply THE 판정 RULE: a false statement of the original explanation on a question with 판정 맞음 makes it 풀이 고침 with a part "### 고친 곳" in the content format (what is false, what is right, the evidence), placed after 보기 (after 풀이 when there is no 보기); a wrong statement of the expansion is fixed in its own part, and the 판정 stays. The exam's own text stays as printed: an anomaly of the print is explained in 고친 곳 or 더 알기, never edited.
3. For every fix, write the edit for the content file: file (absolute path), q, old (an exact substring of the file as it stands, unique in the file: take enough of the line), new, why. Old and new are the file's own text: a line break is one line break character (U+000A; your report's JSON escapes it), also for the CRLF file q061-090.md (read:apply converts it), and a backslash of the file (TeX such as \\( or code such as "a\\nb", where backslash and n are two characters) stays a backslash. Keep the content format and the style rules, and keep everything else of the part as it is. When a fix changes a 판정, edit its 판정 line too. For a rendering problem of M/build.py, describe the change, the questions it touches and the test that shows it (build_changes) instead.
4. Check your edits with a script against copies of the content files in your scratch subfolder: each old occurs exactly once; the edited copies still parse (run M/build.py --check on a copy of M in your scratch subfolder if build.py takes its paths from its own location; read its argument handling first).
Return: summary; decisions [{id, q, finding, verdict ("fix" or "reject"), reason, evidence}] (one per finding, merged duplicates named); edits; build_changes; notes_for_main.
WHAT THE READERS REPORTED (their words, not evidence)
${readersBrief()}
`

const APPLY = (v) => `
TASK (stage read:apply): apply the verified edits, rebuild, check, read the complete change and republish the pages that changed. PROG = ${prog('read:apply')}. Scratch: ${scr('read:apply')}. Write scope: the content files the edits name (only those edits), M/build.py (only the build changes below), M/out/, M/STATE.md, M/README.md if a command changes, SITE/out/ and what SITE/build_site.py, anchors.py and see_also.py write, SITE/STATE.md, R/published.json. Not HANDOFF.md, CLAUDE.md or memory files; the main session writes those from your report.
1. Save the edits below as JSON in your scratch subfolder and apply them with one script: every old must occur exactly once in its file (stop and report otherwise); for q061-090.md (CRLF) replace each line break character U+000A of old and new by CR LF before matching, and leave every backslash as it is (TeX and code in the files hold the two characters backslash and n, which are no line break); read and write the files as bytes or with newline="" so that their line ends stay unchanged. Make the build changes, if any.
2. Rebuild and check: in M, PY -X utf8 build.py and PY -X utf8 test_midterm.py (last line ALL CHECKS PASSED); in SITE, PY -X utf8 build_site.py <the keys whose M/out page changed> (add midterm when a 판정 changed, because the overview lists them), PY -X utf8 anchors.py, PY -X utf8 see_also.py, PY -X utf8 test_site.py (ALL CHECKS PASSED), node check_site.js <an empty scratch folder> <the changed keys> --strips=sample (ALL CHECKS PASSED). Fix what fails within your write scope; report what you cannot.
3. Read the complete change before you publish: git -C ${SP} diff ${V36_COMMIT} -- site/out lists every served file that differs from version 36 (and git -C ${SP} status --short -- site/out the new ones, if any). Read every changed line (for a long line print the old and the new line in pieces and compare them). Nothing may differ beyond the edits and what they rebuild.
4. Publish:
   - Load the schemas with ToolSearch ("select:mcp__claude-artifacts__guide,mcp__claude-artifacts__get_artifact,mcp__claude-artifacts__list_files,mcp__claude-artifacts__publish_files,mcp__claude-artifacts__read_file") and read the server's rules once: guide with topic "pages".
   - get_artifact with the slug ${SITE_SLUG}: the live version must be ${V36} (version 36). If it is not, publish nothing and report: someone published in between.
   - list_files gives the served paths: keep every path exactly as listed.
   - publish_files with slug, base_version ${V36} and files = one entry {as: <served path>, path: <absolute path under SITE/out>} per changed file. A file left out stays (patch). Never call publish_files without slug; never pass title, icon or contract; never use mode "replace", publish_version or edit_version.
   - Afterwards read_file the files you sent and compare them with SITE/out, and check with list_files that every sha256 equals SITE/out.
5. Records: a dated section in M/STATE.md (the full read: what was read by whom, what was fixed and why, the new version), a dated entry in SITE/STATE.md (version, id, files), and R/published.json as its convention says (the pages that changed, the index).
Return: summary; file (M/STATE.md); site_version ("<n> (<id>)"); files_published; tests [{name, result}]; issues; notes_for_main (what only the claude.ai viewer can show, if anything new).
THE EDITS (from read:verify; ${v.edits.length})
${JSON.stringify(v.edits, null, 1)}
THE BUILD CHANGES (${v.build_changes.length})
${JSON.stringify(v.build_changes, null, 1)}
WHAT read:verify REPORTED
${clip(v.summary, 3000)}
${Array.isArray(v.notes_for_main) && v.notes_for_main.length ? 'notes:\n' + v.notes_for_main.map((x) => '- ' + clip(x, 1000)).join('\n') : ''}
`

// ---------------------------------------------------------------- run

const EFFORT = { 'read:overview': 'high', 'read:verify': 'max', 'read:apply': 'high' }
READERS.forEach((r) => { EFFORT[r.key] = 'high' })
// args.models: a model for single stages without a result, by key (see AUTO_RESUME.md). Never for a finished stage.
const models = (args && args.models && typeof args.models === 'object') ? args.models : {}
const done = []
const failed = []
let stoppedAt = null

function makeOpts(key, title, schema) {
  const opts = { label: key, phase: title, schema, agentType: 'general-purpose', effort: EFFORT[key] }
  if (typeof models[key] === 'string') opts.model = models[key]
  return opts
}

async function wave(title, stages) {
  if (stoppedAt) return
  phase(title)
  const rs = await parallel(stages.map((s) => () => agent(COMMON + s.prompt + '\nWhen you are done, write "complete" as the last line of your progress file, then return.\n', makeOpts(s.key, title, s.schema))))
  stages.forEach((s, i) => {
    results[s.key] = rs[i]
    if (rs[i]) { done.push(s.key); log(s.key + ': ' + String(rs[i].summary || '').slice(0, 200)) } else { failed.push(s.key); log(s.key + ': no result') }
  })
  if (failed.length) { stoppedAt = title; log('stopping after ' + title + '; resume this run to continue (AUTO_RESUME.md)') }
}

const readStage = (r) => ({ key: r.key, prompt: READ(r), schema: READ_OUT })
await wave('Read 1', READERS.slice(0, 4).map(readStage))
await wave('Read 2', READERS.slice(4, 8).map(readStage))
await wave('Read 3', [...READERS.slice(8, 10).map(readStage), { key: 'read:overview', prompt: OVERVIEW(), schema: READ_OUT }])

let verify = null
if (!stoppedAt) {
  const n = totalFindings()
  log('the readers reported ' + n + ' findings')
  if (n > 0) {
    await wave('Verify', [{ key: 'read:verify', prompt: VERIFY(), schema: VERIFY_OUT }])
    verify = results['read:verify'] || null
  } else {
    log('no findings: nothing to verify, apply or publish')
  }
}
if (!stoppedAt && verify) {
  const v = { ...verify, edits: Array.isArray(verify.edits) ? verify.edits : [], build_changes: Array.isArray(verify.build_changes) ? verify.build_changes : [] }
  if (v.edits.length || v.build_changes.length) await wave('Apply', [{ key: 'read:apply', prompt: APPLY(v), schema: APPLY_OUT }])
  else log('read:verify kept no finding: nothing to apply or publish')
}

return {
  run_state: stoppedAt ? 'RUN_STATE_STOPPED' : 'RUN_STATE_COMPLETE',
  stopped_after: stoppedAt,
  findings: totalFindings(),
  done,
  failed,
  results,
}
