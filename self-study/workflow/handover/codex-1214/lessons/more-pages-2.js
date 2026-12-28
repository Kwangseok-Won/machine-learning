export const meta = {
  name: 'more-pages-2',
  description: 'Add to the chapter pages 7 (ros2_control) and 12 (PID control) what they lack from the lessons of the Robotics Roadmap, each then checked by an agent that wrote none of it; one agent at a time',
  phases: [
    { title: 'Chapter 7', detail: 'plan against the page, check the claims in the official documentation and code, adapt; then an independent check' },
    { title: 'Chapter 12', detail: 'the same for what the page on PID control lacks' },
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
  ch7: {
    base: 'robotics/ch7/page/hardware.html', lessons: 'ros2-control',
    hint: `Nearly the whole lesson is new to the page: controller manager, command and state interfaces, the ros2_control tag in the URDF, the hardware interface, joint_trajectory_controller, the real-time loop, mock hardware. The page has the class's servos, serial packets and calibration; ch6 has URDF, ch5 nodes and parameters, ch15 trajectories and the MoveIt stage, ch20 running a small arm: link them. The class names ros2_control only in passing: decks learn1b p. 82, makeup p. 28 and 30, path2 p. 141 and 155, field4 p. 10 and 22, team10 p. 9, and the manuscript's chapter 7 (read those places). Facts come from control.ros.org and the repositories ros-controls/ros2_control, ros2_controllers and ros2_control_demos (git clone works): name the branch and commit you read, and find out which branch belongs to ROS 2 Lyrical, which the class uses; where versions differ in a name, a default or a command, the page says which one it describes. Switching a real arm on is where a wrong unit, limit or order does damage: say what to check first, with the source.`,
  },
  ch12: {
    base: 'robotics/ch12/page/pid.html', lessons: 'pid-control',
    hint: `Most of the lesson stands on the page (P, I, D, windup, sampling period, feedforward, cascade). Expected to be new: the minimum-jerk target, and PID below a learned policy. ch13 (trajectories), ch15 (trajectories of a pick), ch16 (MPC), ch18 and ch20 (chunks, control rate, gains of a small arm) treat neighbours: link them. The numbers are run with envs/class (MuJoCo 4.0.1) or the standard library in the way the page's own examples are.`,
  },
}

const head = (page, stage) => `Read /home/user/scratch/rm/more-stage-head.md to its end and follow it: it is the common part of your task.
Your page: ${page}, base page SP/${PAGES[page].base}. Your worktree: /home/user/scratch/wt-m-${page}, so SP is /home/user/scratch/wt-m-${page}/self-study. Your job's scratch folder <job>: /home/user/scratch/rm/more/${page}. Your stage: "${stage}" (progress file /home/user/scratch/rm/progress-more-${page}-${stage}.md).
Lessons of the page: ${PAGES[page].lessons}. ${PAGES[page].hint}
`

const write = (page, title) => agent(`${head(page, 'write-a')}
You write this page's section 「더 알아보기」.
1. Plan it: read the page's text from its first line to its last and the lesson to its end; write <job>/plan.md as the brief says, one row per part of the lesson: what the page, or another page of the site, says about it (page and section id, one sentence) | in, shortened or out | reason. Look for each subject on the other pages too (SP/site/pages.json has keywords, SP/site/anchors.json the sections, SP/roadmap/lessons the texts): what stands there is linked, not repeated.
2. Check and adapt the chosen parts. README.md has the steps: convert.py, new terms with their counts into terms.tsv, every claim of the parts checked at its source or by computation, the text by hand with every correction worked in (text, figures, answers), every figure looked at in both themes, two or three questions for 스스로 확인, the record check/<lesson>.md with check/<lesson>.py.
3. Put more/${page}.md in place: two or three opening sentences (what is here, why it was not in the class, which part to read when) and the parts in reading order.
4. Read the new section once as a student who has just finished the page: does it join on, does it repeat, is every word explained or linked? Mend what does not.
Then hand back.`, { label: `${page}: write (${PAGES[page].lessons})`, phase: title, schema: REPORT, effort: 'high' })

const check = (page, reports, title) => {
  if (!reports.every((r) => r && r.done)) { log(`${page}: not all of it is written; its check is left out of this run`); return null }
  return agent(`${head(page, 'check')}
The section 「더 알아보기」 of this page is written; you wrote none of it. Find what is wrong, unclear or missing in it, and fix it in the sources under SP/roadmap. The writer's report and the records in check/<lesson>.md are claims to be tested, not facts. Report: ${JSON.stringify(reports).slice(0, 12000)}
1. Build the page. Read the base page's sections that the new parts touch, then the added section from its first line to its last, as the student would who has just read the page. Note every sentence you have to read twice, every word used before it is explained, every jump in a calculation, everything the page or another page of the site has said already, every symbol, sign, order or frame name that differs from the page's own. Fix them.
2. The plan (<job>/plan.md): for every row that stays out, open the place it names and see that the subject really stands there; for every row that is in, that the page did not have it. A part that is missing without a good reason is added or named in your report.
3. Recompute every number of the section with your own code, not the writer's scripts; run the programs on the page and see that the text says what they print. YAML, XML, C++ and commands: compare names, arguments and defaults with the official code at the commit the record names.
4. Check every correction against its source yourself, and a sample of 20 further claims with their sources, chosen where a mistake would mislead the student most or break something on a real robot.
5. Open every link: the place says what the text claims, and every anchor exists (SP/site/anchors.json, SP/site/out, the kit's pages). See whether links of other lessons of the kit to this page's lesson still lead to what they mean.
6. Look at every new figure at 1280 px (labels sit on the right arrows and cells, the figure shows what the text says after its corrections) and at the section at 1280 and 400 px in both themes with folds open. Nothing of the base page may have changed: compare out/${page}.html without the section, its styles and script with the base file.
7. Run all tests of the kit, node check/look.js on the page, and SP/site/leaks.py's find(rel, text) on it (call it from Python; SP/site is read only).
8. SP/roadmap/STATE.md: one section on this page's additions (what went in, what stayed out and where it stands, what was corrected, what is left), the row of the page in "남은 강의의 자리"; complete <job>/shared-changes.md.
9. Last, the proposal for the site in <job>/join/: links.json, a list of at most 8 see-also links with from, to, text, why in the form of SP/site/links.json (only where the text has no link of its own and both sections were read); keywords.json, a list of the new English keywords for the page's entry in SP/site/pages.json, and one Korean sentence to add to its summary; notes.tsv in the form of SP/decks/read/notes.tsv, if a slide of the class reads wrong and your evidence is a run, a computation or a source.
Report what you found and fixed, with the evidence, what in the base page itself should be mended, and what the main session has to know for bringing the page to the site.`, { label: `${page}: check`, phase: title, schema: REPORT, effort: 'high' })
}

phase('Chapter 7')
const w7 = await write('ch7', 'Chapter 7')
log(`ch7 written: ${!!(w7 && w7.done)}`)
const c7 = await check('ch7', [w7], 'Chapter 7')
log(`ch7 checked: ${!!(c7 && c7.done)}`)

phase('Chapter 12')
const w12 = await write('ch12', 'Chapter 12')
log(`ch12 written: ${!!(w12 && w12.done)}`)
const c12 = await check('ch12', [w12], 'Chapter 12')
return { ch7: { write: w7, check: c7 }, ch12: { write: w12, check: c12 } }
