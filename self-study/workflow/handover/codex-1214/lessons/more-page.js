export const meta = {
  name: 'more-page',
  description: 'Add to one chapter page (or two small ones) what it lacks from the lessons of the Robotics Roadmap: writers one after the other, then an independent check; one agent at a time',
  phases: [
    { title: 'Write', detail: 'plan the section, check the claims, adapt the chosen parts' },
    { title: 'Check', detail: 'an agent that wrote none of it checks and mends the section' },
  ],
}

// args: { pages: [{key, base}], worktree, stages: [{name, lessons: [..]}], lessons: 'a, b', expected: '...', neighbours: '...', extra: '...' }
const { pages, worktree, stages, expected, neighbours, extra } = args
const first = pages[0].key
const keys = pages.map((p) => p.key)
const all = stages.flatMap((s) => s.lessons)
const SP = `${worktree}/self-study`
const JOB = `/home/user/scratch/rm/more/${first}`

const REPORT = {
  type: 'object',
  required: ['done', 'summary', 'decisions', 'corrections', 'tests', 'open'],
  properties: {
    done: { type: 'boolean', description: 'true only when everything this stage was asked for is finished and its tests pass' },
    summary: { type: 'string', description: 'what stands where now, in at most 25 lines' },
    decisions: { type: 'array', items: { type: 'string' }, description: 'which part goes in, shortened or stays out, and why, one line each; choices of words' },
    corrections: { type: 'array', items: { type: 'string' }, description: 'what was corrected, with the source and the place in it; also a proposed correction that could not be confirmed, and places where the base page itself reads wrong or unclear' },
    tests: { type: 'array', items: { type: 'string' }, description: 'every test run last: command, last line' },
    open: { type: 'array', items: { type: 'string' }, description: 'what is left, what could not be verified, what the main session has to do' },
  },
}

const head = (stage) => `Read /home/user/scratch/rm/more-stage-head.md to its end and follow it: it is the common part of your task.
Your page${pages.length > 1 ? 's' : ''}: ${pages.map((p) => `${p.key}, base page SP/${p.base} (lessons: ${p.lessons.join(', ')})`).join('; ')}. Your worktree: ${worktree}, so SP is ${SP}. Your job's scratch folder <job>: ${JOB}. Your stage: "${stage}" (progress file /home/user/scratch/rm/progress-more-${first}-${stage}.md).
Expected to be new (from the headings and a search for words; check it against the text of the page): ${expected}
Neighbours that explain parts already, to be linked instead of repeated: ${neighbours}
${extra} A folder tmp/ or src/ of large clones in <job> is deleted when you finish.
`

const adapt = `Check and adapt the chosen parts, one lesson after the other: finish and test the first before you start the next. README.md has the steps: convert.py, new terms with their counts into terms.tsv, every claim of the parts checked at its source or by computation, the text by hand with every correction worked in (text, figures, answers), every figure looked at in both themes, one or two questions for 스스로 확인 per lesson, the record check/<lesson>.md with check/<lesson>.py.`

const reports = []
for (let i = 0; i < stages.length; i++) {
  const s = stages[i]
  const start = i === 0
    ? `You are the first writer of the section 「더 알아보기」 of ${pages.length > 1 ? 'these pages' : 'this page'}.
1. Plan the whole section, for all lessons (${all.join(', ')}): read the page's text from its first line to its last and the lessons to their ends; write <job>/plan.md as the brief says, one row per part of a lesson: what the page, or another page of the site, says about it (page and section id, one sentence) | in, shortened or out | reason. Look for each subject on the other pages too (SP/site/pages.json has keywords, SP/site/anchors.json the sections, SP/roadmap/lessons the texts): what stands there is linked, not repeated. A lesson of which nothing is new gets no part: then say so in the plan and leave it out of more/<page>.md; do not fill a page for the sake of the lesson.
2. ${adapt} Your lessons: ${s.lessons.join(', ')}.
3. Put more/<page>.md in place: two or three opening sentences (what is here, why it was not in the class, which part to read when) and the parts in reading order.`
    : `You are a later writer of the section 「더 알아보기」. The plan of the whole section stands in <job>/plan.md. The reports so far: ${JSON.stringify(reports).slice(0, 9000)}
1. Read the plan, more/<page>.md with the finished lessons it names, and of the base page the sections that your lessons touch.
2. ${adapt} Your lessons: ${s.lessons.join(', ')}. Where you find a reason to change the plan, change it and say why.
3. Add your parts to more/<page>.md in reading order and bring its opening sentences in line.`
  const r = await agent(`${head(s.name)}
${start}
4. Read the whole new section once as a student who has just finished the page: does it join on, do the parts read as one text, does anything repeat, is every word explained or linked? Mend what does not.
Then hand back.`, { label: `${keys.join('+')}: ${s.name} (${s.lessons.join(', ')})`, phase: 'Write', schema: REPORT, effort: 'high' })
  log(`${keys.join('+')} ${s.name}: ${!!(r && r.done)}`)
  reports.push(r)
  if (!r || !r.done) return { reports }
}

const check = await agent(`${head('check')}
The section 「더 알아보기」 of ${pages.length > 1 ? 'these pages' : 'this page'} is written; you wrote none of it. Find what is wrong, unclear or missing in it, and fix it in the sources under SP/roadmap. The writers' reports and the records in check/<lesson>.md are claims to be tested, not facts. Reports: ${JSON.stringify(reports).slice(0, 14000)}
1. Build the page. Read the base page's sections that the new parts touch, then the added section from its first line to its last, as the student would who has just read the page. Note every sentence you have to read twice, every word used before it is explained, every jump in a calculation, everything the page or another page of the site has said already, every symbol, sign, order or frame name that differs from the page's own. Fix them.
2. The plan (<job>/plan.md): for every row that stays out, open the place it names and see that the subject really stands there; for every row that is in, that the page did not have it. A part that is missing without a good reason is added or named in your report.
3. Recompute every number of the section with your own code, not the writers' scripts; run the programs on the page and see that the text says what they print. YAML, XML and commands: compare names, arguments and defaults with the official code at the commit the record names.
4. Check every correction against its source yourself, and for each lesson a sample of 12 further claims with their sources, chosen where a mistake would mislead the student most or break something on a real robot.
5. Open every link: the place says what the text claims, and every anchor exists (SP/site/anchors.json, SP/site/out, the kit's pages). See whether links of other lessons of the kit to these lessons still lead to what they mean.
6. Look at every new figure at 1280 px (labels sit on the right arrows and cells, the figure shows what the text says after its corrections) and at the section at 1280 and 400 px in both themes with folds open. Nothing of the base page may have changed: compare out/<page>.html without the section, its styles and script with the base file. The base page's own widgets still work.
7. Run all tests of the kit, node check/look.js on the page, and SP/site/leaks.py's find(rel, text) on it (call it from Python; SP/site is read only).
8. SP/roadmap/STATE.md: one section on the additions (what went in, what stayed out and where it stands, what was corrected, what is left); leave the table "남은 강의의 자리" to the main session; complete <job>/shared-changes.md.
9. Last, the proposal for the site, per page in /home/user/scratch/rm/more/<page>/join/: links.json, a list of at most 8 see-also links with from, to, text, why in the form of SP/site/links.json (only where the text has no link of its own and both sections were read); keywords.json, an object with "keywords", the new English keywords for the page's entry in SP/site/pages.json, and "summary_add", one Korean sentence to add to its summary; notes.tsv in the form of SP/decks/read/notes.tsv, if a slide of the class reads wrong and your evidence is a run, a computation or a source.
Report what you found and fixed, with the evidence, what in the base page itself should be mended, and what the main session has to know for bringing the page to the site.`, { label: `${keys.join('+')}: check`, phase: 'Check', schema: REPORT, effort: 'high' })
return { reports, check }