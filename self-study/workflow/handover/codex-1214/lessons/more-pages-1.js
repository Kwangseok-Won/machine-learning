export const meta = {
  name: 'more-pages-1',
  description: 'Add to the chapter pages 2, 9 and 11 what they lack from the lessons of the Robotics Roadmap; every page is then checked by an agent that wrote none of it',
  phases: [
    { title: 'Write', detail: 'one agent per page: plan against the page, check the claims, adapt what the page lacks' },
    { title: 'Write on and check', detail: 'second writers of chapters 9 and 11, independent check of chapter 2' },
    { title: 'Check', detail: 'independent checks of chapters 9 and 11' },
  ],
}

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

const PAGES = {
  ch2: {
    base: 'robotics/intro/ch2.html', lessons: 'vectors-matrices, transforms',
    hint: `The base page is short (about 3,700 characters, no terms section), so most of both lessons may go in. But the maths pages linalg, rank, symbols and detgrad, the chapter pages day2 (chapter 3) and ch11 (odom, base_link) explain parts of them already: look there first and link. Conventions (order of a chain of transforms, sign of an angle, order of the quaternion's numbers, names of frames) follow the class's deck of chapter 2 (find it in SP/robotics/course-index/data.json) and the page day2.`,
  },
  ch9: {
    base: 'robotics/ch9/page/vision.html', lessons: 'camera-geometry, lidar-perception, hand-eye-calibration',
    hint: `The class works with OpenCV 5.1.0 (envs/class has it): what the text says about its functions, their arguments, defaults and return order is run there. For hand-eye calibration the order and direction of every transform is stated in the page's own convention and checked by a simulated calibration with a known answer.`,
  },
  ch11: {
    base: 'robotics/ch11/page/slam.html', lessons: 'visual-slam, particle-filter, lidar-slam',
    hint: `The page is long (145,000 characters) and has a part on the supplement class of 2026-12-11 (#slam12); the decks slam3 and slam4 treat several solutions of the same problem. See what they say about visual SLAM, AMCL, Cartographer and slam_toolbox before you decide. In visual-slam the equation of line 251 is wrong (3060, not 6060).`,
  },
}

const head = (page, stage) => `Read /home/user/scratch/rm/more-stage-head.md to its end and follow it: it is the common part of your task.
Your page: ${page}, base page SP/${PAGES[page].base}. Your worktree: /home/user/scratch/wt-m-${page}, so SP is /home/user/scratch/wt-m-${page}/self-study. Your job's scratch folder <job>: /home/user/scratch/rm/more/${page}. Your stage: "${stage}" (progress file /home/user/scratch/rm/progress-more-${page}-${stage}.md).
Lessons of the page: ${PAGES[page].lessons}. ${PAGES[page].hint}
`

const adapt = `Check and adapt the chosen parts, one lesson after the other: finish and test the first before you start the next. README.md has the steps: convert.py, new terms with their counts into terms.tsv, every claim of the parts checked at its source or by computation, the text by hand with every correction worked in (text, figures, answers), every figure looked at in both themes, one or two questions for 스스로 확인 per lesson, the record check/<lesson>.md with check/<lesson>.py.`

const write = (page, stage, mine, phaseTitle) => agent(`${head(page, stage)}
You are the first writer of this page's section 「더 알아보기」.
1. Plan the whole section, for all lessons of the page: read the page's text from its first line to its last and the lessons to their ends; write <job>/plan.md as the brief says, one row per part of a lesson: what the page, or another page of the site, says about it (page and section id, one sentence) | in, shortened or out | reason. Look for each subject on the other pages too (SP/site/pages.json has keywords, SP/site/anchors.json the sections, SP/roadmap/lessons the texts): what stands there is linked, not repeated.
2. ${adapt} Your lessons: ${mine}.
3. Put more/${page}.md in place: two or three opening sentences (what is here, why it was not in the class, which part to read when) and the parts in reading order.
4. Read the new section once as a student who has just finished the page: does it join on, does it repeat, is every word explained or linked? Mend what does not.
Then hand back.`, { label: `${page}: ${stage} (${mine})`, phase: phaseTitle, schema: REPORT, effort: 'high' })

const writeOn = (page, stage, mine, before, phaseTitle) => {
  if (!before || !before.done) { log(`${page}: the first writer did not finish; ${stage} is left out of this run`); return null }
  return agent(`${head(page, stage)}
You are the second writer of this page's section 「더 알아보기」. The plan of the whole section stands in <job>/plan.md, the first part is written. The first writer's report: ${JSON.stringify(before).slice(0, 7000)}
1. Read the plan, more/${page}.md with the finished lessons it names, and of the base page the sections that your lessons touch.
2. ${adapt} Your lessons: ${mine}. Where you find a reason to change the plan, change it and say why.
3. Add your parts to more/${page}.md in reading order and bring its opening sentences in line.
4. Read the whole new section once as a student who has just finished the page: do the parts read as one text, does anything repeat, is every word explained or linked? Mend what does not.
Then hand back.`, { label: `${page}: ${stage} (${mine})`, phase: phaseTitle, schema: REPORT, effort: 'high' })
}

const check = (page, reports, phaseTitle) => {
  if (!reports.every((r) => r && r.done)) { log(`${page}: not all of it is written; its check is left out of this run`); return null }
  return agent(`${head(page, 'check')}
The section 「더 알아보기」 of this page is written; you wrote none of it. Find what is wrong, unclear or missing in it, and fix it in the sources under SP/roadmap. The writers' reports and the records in check/<lesson>.md are claims to be tested, not facts. Reports: ${JSON.stringify(reports).slice(0, 14000)}
1. Build the page. Read the base page's sections that the new parts touch, then the added section from its first line to its last, as the student would who has just read the page. Note every sentence you have to read twice, every word used before it is explained, every jump in a calculation, everything the page or another page of the site has said already, every symbol, sign, order or frame name that differs from the page's own. Fix them.
2. The plan (<job>/plan.md): for every row that stays out, open the place it names and see that the subject really stands there; for every row that is in, that the page did not have it. A part that is missing without a good reason is added or named in your report.
3. Recompute every number of the section with your own code, not the writers' scripts; run the programs on the page and see that the text says what they print.
4. Check every correction against its source yourself, and for each lesson a sample of 12 further claims with their sources, chosen where a mistake would mislead the student most or break something on a real robot.
5. Open every link: the place says what the text claims, and every anchor exists (SP/site/anchors.json, SP/site/out, the kit's pages). See whether links of other lessons of the kit to this page's lessons still lead to what they mean.
6. Look at every new figure at 1280 px (labels sit on the right arrows and cells, the figure shows what the text says after its corrections) and at the section at 1280 and 400 px in both themes with folds open. Nothing of the base page may have changed: compare out/${page}.html without the section, its styles and script with the base file.
7. Run all tests of the kit, node check/look.js on the page, and SP/site/leaks.py's find(rel, text) on it (call it from Python; SP/site is read only).
8. SP/roadmap/STATE.md: one section on this page's additions (what went in, what stayed out and where it stands, what was corrected, what is left), the row of the page in "남은 강의의 자리"; complete <job>/shared-changes.md.
9. Last, the proposal for the site in <job>/join/: links.json, a list of at most 8 see-also links with from, to, text, why in the form of SP/site/links.json (only where the text has no link of its own and both sections were read); keywords.json, a list of the new English keywords for the page's entry in SP/site/pages.json, and one Korean sentence to add to its summary; notes.tsv in the form of SP/decks/read/notes.tsv, if a slide of the class reads wrong and your evidence is a run, a computation or a source.
Report what you found and fixed, with the evidence, what in the base page itself should be mended, and what the main session has to know for bringing the page to the site.`, { label: `${page}: check`, phase: phaseTitle, schema: REPORT, effort: 'high' })
}

phase('Write')
const [a11, a9, a2] = await parallel([
  () => write('ch11', 'write-a', 'visual-slam', 'Write'),
  () => write('ch9', 'write-a', 'camera-geometry, hand-eye-calibration', 'Write'),
  () => write('ch2', 'write-a', 'vectors-matrices, transforms', 'Write'),
])
log(`written: ch11 visual-slam ${!!(a11 && a11.done)}, ch9 camera and hand-eye ${!!(a9 && a9.done)}, ch2 ${!!(a2 && a2.done)}`)

phase('Write on and check')
const [b11, b9, c2] = await parallel([
  () => writeOn('ch11', 'write-b', 'particle-filter, lidar-slam', a11, 'Write on and check'),
  () => writeOn('ch9', 'write-b', 'lidar-perception', a9, 'Write on and check'),
  () => check('ch2', [a2], 'Write on and check'),
])
log(`second wave: ch11 ${!!(b11 && b11.done)}, ch9 ${!!(b9 && b9.done)}, check of ch2 ${!!(c2 && c2.done)}`)

phase('Check')
const [c11, c9] = await parallel([
  () => check('ch11', [a11, b11], 'Check'),
  () => check('ch9', [a9, b9], 'Check'),
])
return { ch2: { write: a2, check: c2 }, ch9: { write: [a9, b9], check: c9 }, ch11: { write: [a11, b11], check: c11 } }
