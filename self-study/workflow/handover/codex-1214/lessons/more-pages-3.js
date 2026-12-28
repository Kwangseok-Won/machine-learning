export const meta = {
  name: 'more-pages-3',
  description: 'Add to the chapter page 13 (path planning) what it lacks from three lessons of the Robotics Roadmap: two writers one after the other, then an independent check',
  phases: [
    { title: 'Write', detail: 'plan the section, then motion planning and path planning; then trajectory generation' },
    { title: 'Check', detail: 'an agent that wrote none of it checks and mends the section' },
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

const page = 'ch13'
const head = (stage) => `Read /home/user/scratch/rm/more-stage-head.md to its end and follow it: it is the common part of your task.
Your page: ch13, base page SP/robotics/ch13/page/ch13.html. Your worktree: /home/user/scratch/wt-m-ch13, so SP is /home/user/scratch/wt-m-ch13/self-study. Your job's scratch folder <job>: /home/user/scratch/rm/more/ch13. Your stage: "${stage}" (progress file /home/user/scratch/rm/progress-more-ch13-${stage}.md).
Lessons of the page: motion-planning, trajectory-generation, path-planning. The page explains configuration space, BFS, Dijkstra, A*, potential fields, PRM, RRT, RRT*, smoothing, splines and the trapezoid profile, with five exercises and 3D views. Expected to be new (check against the page's text): self-collision and the allowed collision matrix, RRT-Connect, OMPL and MoveIt 2 with Pilz, CHOMP and STOMP; jerk limits and S-curves, quintic polynomials, time-optimal parameterization; costmap layers, Hybrid-A*, the planner server and the behavior tree of Nav2. Neighbours that explain parts already: ch14 (path tracking, Nav2's controllers, the driving stack), dwa, ch15 (classical-pick: MoveIt and its stages), ch7 (ros2-control: interpolation and tolerances), ch12, ch11 (occupancy grid): link them. The decks path and path2 have pages on MoveIt 2 and OMPL (path p. 19, 54, 70, 82; path2 p. 25, 74, 100, 113, 141, 155): see what the class said. MoveIt, OMPL and Nav2: official documentation and code at a named version, and which branch belongs to ROS 2 Lyrical; what can be computed is computed with your own small programs. A folder tmp/ or src/ of large clones in <job> is deleted when you finish.
`

const adapt = `Check and adapt the chosen parts, one lesson after the other: finish and test the first before you start the next. README.md has the steps: convert.py, new terms with their counts into terms.tsv, every claim of the parts checked at its source or by computation, the text by hand with every correction worked in (text, figures, answers), every figure looked at in both themes, one or two questions for 스스로 확인 per lesson, the record check/<lesson>.md with check/<lesson>.py.`

phase('Write')
const a = await agent(`${head('write-a')}
You are the first writer of this page's section 「더 알아보기」.
1. Plan the whole section, for all three lessons: read the page's text from its first line to its last and the lessons to their ends; write <job>/plan.md as the brief says, one row per part of a lesson: what the page, or another page of the site, says about it (page and section id, one sentence) | in, shortened or out | reason. Look for each subject on the other pages too (SP/site/pages.json has keywords, SP/site/anchors.json the sections, SP/roadmap/lessons the texts): what stands there is linked, not repeated.
2. ${adapt} Your lessons: motion-planning, path-planning.
3. Put more/ch13.md in place: two or three opening sentences (what is here, why it was not in the class, which part to read when) and the parts in reading order.
4. Read the new section once as a student who has just finished the page: does it join on, does it repeat, is every word explained or linked? Mend what does not.
Then hand back.`, { label: 'ch13: write-a (motion-planning, path-planning)', phase: 'Write', schema: REPORT, effort: 'high' })
log(`ch13 write-a: ${!!(a && a.done)}`)
if (!a || !a.done) return { a }

const b = await agent(`${head('write-b')}
You are the second writer of this page's section 「더 알아보기」. The plan of the whole section stands in <job>/plan.md, the first part is written. The first writer's report: ${JSON.stringify(a).slice(0, 7000)}
1. Read the plan, more/ch13.md with the finished lessons it names, and of the base page the sections that your lesson touches.
2. ${adapt} Your lesson: trajectory-generation. Where you find a reason to change the plan, change it and say why.
3. Add your parts to more/ch13.md in reading order and bring its opening sentences in line.
4. Read the whole new section once as a student who has just finished the page: do the parts read as one text, does anything repeat, is every word explained or linked? Mend what does not.
Then hand back.`, { label: 'ch13: write-b (trajectory-generation)', phase: 'Write', schema: REPORT, effort: 'high' })
log(`ch13 write-b: ${!!(b && b.done)}`)
if (!b || !b.done) return { a, b }

phase('Check')
const c = await agent(`${head('check')}
The section 「더 알아보기」 of this page is written; you wrote none of it. Find what is wrong, unclear or missing in it, and fix it in the sources under SP/roadmap. The writers' reports and the records in check/<lesson>.md are claims to be tested, not facts. Reports: ${JSON.stringify([a, b]).slice(0, 14000)}
1. Build the page. Read the base page's sections that the new parts touch, then the added section from its first line to its last, as the student would who has just read the page. Note every sentence you have to read twice, every word used before it is explained, every jump in a calculation, everything the page or another page of the site has said already, every symbol, sign, order or frame name that differs from the page's own. Fix them.
2. The plan (<job>/plan.md): for every row that stays out, open the place it names and see that the subject really stands there; for every row that is in, that the page did not have it. A part that is missing without a good reason is added or named in your report.
3. Recompute every number of the section with your own code, not the writers' scripts; run the programs on the page and see that the text says what they print. YAML, XML and commands: compare names, arguments and defaults with the official code at the commit the record names.
4. Check every correction against its source yourself, and for each lesson a sample of 12 further claims with their sources, chosen where a mistake would mislead the student most or break something on a real robot.
5. Open every link: the place says what the text claims, and every anchor exists (SP/site/anchors.json, SP/site/out, the kit's pages). See whether links of other lessons of the kit to this page's lessons still lead to what they mean.
6. Look at every new figure at 1280 px (labels sit on the right arrows and cells, the figure shows what the text says after its corrections) and at the section at 1280 and 400 px in both themes with folds open. Nothing of the base page may have changed: compare out/ch13.html without the section, its styles and script with the base file. The base page's 3D views and exercises still work.
7. Run all tests of the kit, node check/look.js on the page, and SP/site/leaks.py's find(rel, text) on it (call it from Python; SP/site is read only).
8. SP/roadmap/STATE.md: one section on this page's additions (what went in, what stayed out and where it stands, what was corrected, what is left); leave the table "남은 강의의 자리" to the main session; complete <job>/shared-changes.md.
9. Last, the proposal for the site in <job>/join/: links.json, a list of at most 8 see-also links with from, to, text, why in the form of SP/site/links.json (only where the text has no link of its own and both sections were read); keywords.json, an object with "keywords", the new English keywords for the page's entry in SP/site/pages.json, and "summary_add", one Korean sentence to add to its summary; notes.tsv in the form of SP/decks/read/notes.tsv, if a slide of the class reads wrong and your evidence is a run, a computation or a source.
Report what you found and fixed, with the evidence, what in the base page itself should be mended, and what the main session has to know for bringing the page to the site.`, { label: 'ch13: check', phase: 'Check', schema: REPORT, effort: 'high' })
return { write: [a, b], check: c }
