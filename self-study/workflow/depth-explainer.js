export const meta = {
  name: 'depth-explainer',
  description: 'An interactive Korean page that explains the depth ambiguity of one photo (class example b11_depth_ambiguity.py: a pixel is a ray, a bone length is a sphere, four arm poses), built from the class code, then checked independently and published as a new private artifact',
  whenToUse: 'Run once; a stage that finds "complete" in its progress file returns at once',
  phases: [
    { title: 'Build' },
    { title: 'Check and publish' },
  ],
}

// Written 2026-12-02 by the main session. The learner sent two chat transcripts about the class example
// b11_depth_ambiguity.py (chapter 10, session 10) together with their own drawing and the slide, and wrote:
// "위 내용 이해하기 어려운데, 새로운 인터랙티브 artifact를 생성해서라도 이해를 돕는 시각 자료를 제공",
// "ArUco, AprilTag 관련된 것은 무시", and that the page should give the correct information without saying which
// model answered what. It runs beside the workflow robotics-next: its write scope is SP/depth and its own scratch
// folder only, and it publishes a new artifact of its own, never the site.

const SP = 'C:/opt/sesac/machine-learning-self-study/self-study'
const R = SP + '/robotics'
const G = SP + '/guide'
const ROB = 'C:/opt/sesac/robotics'
const PY = 'C:/opt/sesac/machine-learning/.venv/Scripts/python.exe'
const SCRATCH = 'C:/Users/user/AppData/Local/Temp/claude/eb51a92f45bdad13/89e07bf3-e3c7-4612-aa56-4f2c2ba39594/scratchpad'
const RENV = SCRATCH + '/rob-env/.venv/Scripts/python.exe'
const WORK = SCRATCH + '/depth'
const D = SP + '/depth'
const UPLOAD = 'C:/Users/user/.claude/uploads/89e07bf3-e3c7-4612-aa56-4f2c2ba39594/63754ad1-duck.ai_2026-12-01_10-48-27.md'
const prog = (key) => SP + '/workflow/progress/' + key.replace(/:/g, '-') + '.md'

const COMMON = `
CONTEXT (you have no other context; CLAUDE.md is injected and stays in force)
- The learner is an adult Korean student in the SeSAC robotics bootcamp, aiming at AI robotics work. Learner-facing text is Korean in the polite 합니다 style with the copy rules of CLAUDE.md (short sentences; no em or en dashes, no emoji, no exclamation marks, no "A가 아니라 B"; the English term in parentheses on first use). Code is English.
- The subject is the class example of book chapter 10, section 10.6 "사진 한 장의 3D: 깊이 모호성" (session 10, taught 2026-12-01): ROB/src/10-human-pose/b11_depth_ambiguity.py with its helpers 카메라도구.py, 사람모델.py and 골격도구.py (the class version: git -C ROB show HEAD:src/10-human-pose/<file>; names with git -c core.quotepath=false -C ROB ls-tree --name-only HEAD src/10-human-pose/). Its verified English rewrite is R/en/10-human-pose/ (b11_depth_ambiguity.py, camera_tools.py, human_model.py, skeleton_tools.py; output in outputs/b11_depth_ambiguity.txt). The slide is page 80 of the deck vision2 (text in SP/decks/data/vision2.json, pages[79]; picture in SP/decks/img/vision2/s08.webp, ten slides stacked per file); the manuscript section is G/web/vol3/10-human-pose.md from the heading "## 10.6"; the chapter notes treat it under "### 10.6" in R/ch10/notes.md (the derivation of the quadratic is there).
- What the example does: one front camera at [3.0, 0.0, 1.3] m looking at [0, 0, 1.2]; the right arm posed with the angles [120, 0, -90, 60] degrees; upper arm 0.30 m, forearm 0.27 m. A pixel gives a ray from the camera centre. Pushing the true elbow 30 cm along its ray keeps the pixel and makes the upper arm 0.460 m. With the shoulder's 3D position known and the upper-arm length fixed, the elbow lies where its ray meets the sphere around the shoulder: two candidates. For each, the wrist ray meets the sphere around that elbow in two points: four arm poses, all with the same three pixels and the same bone lengths. Its verified output:
    Elbow pixel: [231.2  159.23] -> pushed 30cm away, still [231.2  159.23]
    Upper arm length then: 0.460m (true 0.3m)
    Elbow candidate 1: [ 0.103 -0.425  1.59 ], wrist candidates 2 -> [ 0.233 -0.406  1.826], [ 0.067 -0.43   1.857]
    Elbow candidate 2: [ 0.   -0.44  1.6 ], wrist candidates 2 -> [ 0.097 -0.426  1.852], [ 0.   -0.44  1.87]
    True elbow: [ 0.   -0.44  1.6 ] / true wrist: [ 0.   -0.44  1.87]
- What the learner sent on 2026-12-02 and asked, in their words: "위 내용 이해하기 어려운데, 새로운 인터랙티브 artifact를 생성해서라도 이해를 돕는 시각 자료를 제공", "ArUco, AprilTag 관련된 것은 무시", "어느 모델이 어떤 응답을 했다는 언급을 할 것 없이, 올바른 정보를 출력하도록".
  1. A chat transcript about the code: ${UPLOAD} (read it whole; 143 lines).
  2. A second chat answer in Korean, which could be read only in the browser. Its statements, to be checked by you and not taken on trust:
     a. One blue upper arm plus one green forearm make a pose; the four poses share the shoulder, elbow and wrist pixels and the bone lengths.
     b. The big circle is the sphere of radius 30 cm around the fixed shoulder, seen from the side; the elbow ray passes through its front and its back. Around each elbow candidate a sphere of radius 27 cm; the wrist ray meets each in two points.
     c. "Same photo" means the same joint pixels; a real photo could give more clues (outline, occlusion).
     d. The code knows the shoulder's 3D position. The angles [120, 0, -90, 60] only make the true pose and the observed pixels; find_by_length does not get them. With a real photo the depth of the shoulder is unknown too.
     e. "30 cm and 10.45 cm are two different experiments": near candidate at 2.9423 m from the camera, far candidate (the true pose) at 3.0469 m, both 0.300 m from the shoulder, both at the pixel (231.20, 159.23); the true elbow pushed 30 cm is at 3.3469 m from the camera and 0.460 m from the shoulder, same pixel. 30 cm is how far the code pushes (the bone length breaks); 10.45 cm is the distance between the two candidates that keep pixel and bone length. In the slide's graph the horizontal axis is the distance from the camera along the ray and the vertical axis the distance from the shoulder; the whole curve gives the same pixel, and only its two crossings with the line 0.30 m keep the upper-arm length.
     f. When the ray just touches the big sphere there is one elbow candidate, and then the upper arm is at a right angle to the elbow ray (tangent and radius). When the upper arm points straight at the camera it looks shortest in the picture, the elbow ray passes through the shoulder, and the two candidates are farthest apart: 30 cm in front of and 30 cm behind the shoulder, 60 cm.
     g. find_by_length returns the same root twice at tangency and does not drop a root behind the camera; in this example all four combinations are in front of the camera.
     h. A second camera at (0, -3, 1.3) m looking at the same point sees the two elbow candidates at (343.59, 151.67) and (319.50, 148.84), about 24 pixels apart, while the front camera sees both at (231.20, 159.23).
     i. Remarks on ArUco and AprilTag: ignore them, as the learner asked.
  2b. A third chat answer, in English, which the learner pasted. Its statements, again to be checked and not taken on trust:
     j. The camera centre is the null space of P, C = -M^-1 p; every point C + t d with t > 0 projects to the same pixel; the projection has a one-dimensional fibre over each pixel, so one camera measures two of the three degrees of freedom of a point.
     k. The code's quadratic is the halved form: t = -b ± sqrt(D) with D = b^2 - (|c|^2 - L^2), the usual discriminant divided by 4; t is a distance in metres along the unit ray.
     l. Three cases by the perpendicular distance from the shoulder to the ray: smaller than L two crossings, equal to L one, larger than L none, and the last is a useful test that rejects a wrong 2D detection. It then says that at tangency the limb is "maximally foreshortened, pointing almost straight at the camera", and later that an arm pointing nearly at the camera brings the discriminant near tangency. Statement f says the opposite. Decide by geometry and by a run which is right, and give the right description on the page without saying that anyone had it wrong.
     m. The triangle of camera centre, shoulder and elbow has two known sides (camera to shoulder, shoulder to elbow) and a known angle at the camera: the SSA case of school trigonometry, which in general has two solutions.
     n. The two-fold choice multiplies along a chain: up to 2 x 2 for this arm, up to 2^k for k bones of known length, before joint limits and other constraints prune it.
     o. How a system picks a branch: a learned lifting model (a front and back flip is its typical failure), time (the two solutions are a finite distance apart, so a motion model keeps one), a second view (which ends the choice).
     p. Remarks on the code: the wrist direction is computed inside the loop though it does not depend on the candidate; tangency gives two nearly equal points; there is no t > 0 filter; "+ 0.0" turns -0.0 into 0.0 for printing; and a guess about why the joint angles were chosen (a guess: do not state it as a fact).
     q. Its part on ArUco and AprilTag: ignore it.
  3. The learner's own drawing (not on disk; described here): a side view. A camera on the left with axes X, Y, Z and a vertical line labelled 화면 in front of it. Three lines leave the camera: 어깨 광선 (along the Z axis; the note says it need not be the Z axis), 팔꿈치 광선 and 손목 광선, each a little steeper. A big circle sits on the shoulder ray with its centre at the shoulder. The elbow ray cuts the big circle in two points; a blue segment (upper arm) goes from the centre to each. Around each of those two elbow points a small circle; the wrist ray cuts each small circle in two points and green segments (forearm) go from the elbow point to them. Below it a second sketch: 어깨(고정), 팔꿈치, 손목 with the two circles. Their text: seen from the camera the joints fall on the same screen coordinates, but seen from the side (an eye looking along -x at the yz plane) an arm with fixed link lengths a and b can be in four cases, so, as the slide's title says, one photo can come from different poses.
  4. The slide itself (vision2 page 80): the output above, the graph of statement e (candidate 1: 10 cm towards the camera; candidate 2: the true elbow; the pushed point: 0.460 m), and the box "‖어깨 − (카메라 + s·광선)‖ = 0.3m, s에 대한 이차방정식 → 답 최대 2개, 뼈 2개 → 2 × 2 = 팔 4개".
- Rules for the content. Every number and every statement on the page comes from a run of the class code that you make, from the slide, from the manuscript, or from a derivation written out on the page. The three chat answers are only the list of what the learner found hard: where they are right, say the right thing in your own words; where they are wrong or loose, say the right thing; never say who said what. The page names no chat model and no chat service (no Lumo, Duck.ai, GPT, ChatGPT, Claude, 모델의 답변), and it has nothing on ArUco or AprilTag.
- Folders and tools: SP = ${SP}, R = ${R}, G = ${G}, ROB = ${ROB} (read-only; never run its scripts in place: copy what you need into your scratch folder). PY = ${PY} for stdlib scripts. RENV = ${RENV} (Python 3.14 with numpy, scipy, matplotlib; never install into it) runs course code. Set PYTHONIOENCODING=utf-8, PYTHONDONTWRITEBYTECODE=1 and MPLBACKEND=Agg. Pages are checked in headless Edge with R/ch4/page/check_page.js (CLAUDE.md shows its use). Never open anything under C:/opt/sesac2026/members or C:/opt/sesac/exercise/members.
- Another workflow (robotics-next) runs at the same time in SP/site, SP/decks, R/course-index, R/ch8 to R/ch12, R/en and R/team. Write only into ${D} (new) and your scratch folder ${WORK}; read whatever you need. Never run git commands that change anything.
- A usage limit can stop you at any moment; your stage then starts again with this same prompt. Your progress file PROG (path in your task) is where you continue from: read it first if it exists; if it says the stage is complete, check the files it names and return your report at once. Otherwise create it in your first minutes and append one line after every step. Save work in files as you go.
`

const BUILD = `
TASK (stage depth:build): build the page. Output folder ${D}: gen_data.py (run with RENV on scratch copies of the class code; it writes data.json with every number the page shows), the page sources (content, page.js, style.css, a template), a stdlib build.py that inlines everything into one self-contained file depth.html, test_depth.js (Node: the page's own geometry functions give the numbers of data.json), README.md (Korean: what the page is, how to rebuild and test) and STATE.md (the statements a to h above with what your run found for each, the sources of every number, and what the check stage should look at). Do not publish. PROG = ${prog('depth:build')}.
BEFORE YOU WRITE
- Run the class version of b11 from a scratch copy and get the output above. Then compute, with the same helpers, everything statements e to h claim, and more digits where the page needs them: the two elbow distances from the camera, their gap, the pushed point, the distance from the shoulder to the elbow ray (the foot of the perpendicular), the four wrist candidates with their distances, whether any root lies behind the camera, the pixels of all candidates in the front camera and in a second camera at (0, -3, 1.3) looking at (0, 0, 1.2), and how that pixel gap changes when the second camera goes round the person from 0 to 90 degrees. Record in STATE.md where a statement is right, wrong or loose.
- Read how the cameras are built (camera_tools.py: make_camera and project) so that the page's JavaScript projects exactly as the class code does.
- For the page rules of the artifact server, load mcp__claude-artifacts__guide with ToolSearch and read its topics "pages", "design" and "diagrams" (call it with intent "other" first: a hand-written interactive page is what is wanted here, whatever types it lists). If your Skill tool lists artifact-design and artifact-diagramming, load them too. Take the look from the chapter pages of the learner's site (R/ch10/page/style.css and page.template.html: the colour tokens for light and dark, the type, the widget frames, how MathJax is loaded), so that this page can join that site later.
THE PAGE (one file, Korean, about 400 px to 1280 px wide, light and dark)
The learner's own drawing is the right picture: start from it and make it exact and movable. Sections, each with one idea and one figure that reacts:
1. 한눈에: three sentences and a still figure of the side view with the four arms (two blue upper arms, four green forearms), drawn to the rules of section 4.
2. 픽셀 하나는 광선 하나: side view with the camera, the screen line and one ray. A point slides along the ray (slider and drag); its mark on the screen does not move. A readout shows the distance from the camera and the distance from the shoulder, so the reader sees a bone length change while the photo stays the same.
3. 뼈 길이는 공, 옆에서 보면 원: the shoulder fixed, a circle of radius a around it, and the elbow ray, whose slope the reader changes by moving the elbow's mark on the screen. Show the count of crossings (0, 1 or 2), both candidates, the gap between them, and the two special cases with their names, as your own derivation and run confirm them (statements f and l disagree: settle it): the ray touching the circle, and the ray through the shoulder. For each say how the upper arm stands to the ray, how long it looks in the picture, and how far apart the candidates are. Also the case of no crossing, and what it tells a real system about its 2D detection. Under it, linked to the same state, the slide's graph: distance along the ray against distance from the shoulder, the line at a, the crossings. A small inset shows the triangle of camera, shoulder and elbow with its two known sides and its known angle (statement m), if your check finds that statement right.
4. 손목까지, 2 × 2 = 4: add the wrist ray and a circle of radius b around each elbow candidate. The reader moves the wrist's mark; the page lists the poses that exist (0 to 4), lets the reader pick one, and shows a strip "화면에 찍힌 모습" in which every pose leaves the same three marks. Everything in sections 2 to 4 lies in one plane (the camera centre, the rays and the shoulder): say that this is a simplified picture, and that in it circles are exact cuts of the spheres. Use the real ratio a : b = 0.30 : 0.27; the camera may stand closer than 3 m so that the figure is readable, and the page says so. One sentence on longer chains: each bone of known length can double the count, so k bones allow up to 2^k poses before joint limits and other knowledge remove some.
5. 수업 예제의 숫자: the real 3D example. A table of the candidates (statement e, from your run), and the sentence that 30 cm and 10.45 cm answer two different questions, shown on the graph with the real numbers. A small 3D view of the scene that the reader can turn, with buttons for the front camera's viewpoint (the four poses fall on top of each other), the second camera's viewpoint and a view from above; beside it the pixels in both cameras, and a slider that carries the second camera round the person and shows the pixel gap grow from 0.
6. 코드가 푸는 식: the derivation from ‖C + s·d − S‖ = a to s = −b ± √(b² − c), tied to the lines of the English code (R/en/10-human-pose/b11_depth_ambiguity.py: ray and find_by_length, shown with a link to the textbook original named in its first line). Then what the function does not do, each shown by a tiny runnable case in gen_data.py: it solves the whole line (a root with negative s lies behind the camera), it returns two equal points when the ray touches the sphere, and rounding can make the discriminant slightly negative there. In the class example all four roots are in front of the camera. Give a careful version of the function in English, tested by gen_data.py, and say that the class version is fine for the class example.
7. 이 예제가 미리 알고 있는 것: the shoulder's 3D position, exact pixels, exact bone lengths, a pinhole camera without lens distortion; "같은 사진" means the same joint pixels. What removes the ambiguity in practice, each in a sentence with its place in the course: a second viewpoint (the triangulation of section 10.5, R/ch10/notes.md), time (10.7), joint limits, and learned priors (the slide's lines on lifting and HMR).
8. 스스로 확인: five questions with folded answers, at least two that the reader answers by moving a figure.
MAKING IT
- Inline SVG for the figures, pointer events (mouse and touch), a visible focus and keyboard steps on every control, labels in Korean, no text smaller than 12 px, no horizontal page scroll at 400 px. Colour is never the only carrier of meaning: label the candidates.
- The geometry lives in pure functions in page.js (ray and circle or sphere crossings, projection with the class's camera) that test_depth.js loads and compares with data.json.
- Checks before you return: test_depth.js; R/ch4/page/check_page.js on depth.html at 1280 and 400 px, light and dark, with no console error, no formula error and no horizontal scroll; look at the screenshots; move each control at least once in headless Edge (a small script in your scratch folder) and look at the result; search the built page for the banned names and marks.
`

const CHECK = (built) => `
TASK (stage depth:check): check the page ${D}/depth.html independently, fix what is wrong, and publish it as a new private artifact. You did not build it: assume it has mistakes until the class code or a derivation says otherwise. Write scope: ${D} and your scratch folder ${WORK}/check. PROG = ${prog('depth:check')}.
1. Recompute from a fresh scratch copy of the class code (not from ${D}/data.json and not with ${D}/gen_data.py): the output of b11, statements e to h and j to p of the context, the pixels in both cameras, the special cases of find_by_length. Settle statements f and l by your own derivation and by numbers (a ray that touches the sphere; a ray through the shoulder), and make sure the page says only what you found. Compare with data.json and with every number the page shows. Write your own short script for it.
2. Read the whole built page as the learner meets it. For each section: is the one idea clear to someone who found the two chat answers hard; does the figure show exactly what the text says; is any sentence wrong, loose or unsupported? Derive the quadratic and the two special cases (tangent: right angle; ray through the shoulder: gap 2a) yourself and compare. Check the claim of section 7 against the manuscript and the slide.
3. In headless Edge at 1280 and 400 px, light and dark: move every control through its range (script it) and look at the screenshots at the ends and at the special cases: the counts 0, 1 and 2 in section 3, the pose counts 0 to 4 in section 4, the three viewpoints of section 5. No console error, no formula error, no horizontal page scroll, nothing cut off, labels readable, controls usable by touch and by keyboard.
4. Copy rules of CLAUDE.md on every learner-facing sentence; code in English; no chat model or chat service named anywhere (search the built file for Lumo, Duck, GPT, ChatGPT, Claude, 모델); nothing on ArUco or AprilTag; no file path of this PC on the page.
5. Fix what you find in the sources in ${D}, rebuild, run test_depth.js and R/ch4/page/check_page.js again, and record a section "depth:check" in ${D}/STATE.md: what you checked, what you fixed, what is left.
6. Publish, only when 1 to 5 are clean. Load the tools with ToolSearch ("select:mcp__claude-artifacts__guide,mcp__claude-artifacts__publish_files,mcp__claude-artifacts__get_artifact,mcp__claude-artifacts__read_artifact") and read guide with topic "pages". Read the whole final depth.html once more (in parts), then call publish_files without slug (this creates a new artifact, private to the learner; that is what the learner asked for), with title equal to the page's <title> (a short Korean name of two to four words), icon "camera", and the one file {as: "index.html", path: "${D}/depth.html"}. Publish only that file. Then get_artifact for the new slug, read the published page back with read_artifact and compare it with depth.html. Write ${D}/published.json (title, slug, url, version, date) and the same into STATE.md. Never publish to the learner's site (slug 6bb4fdba-0d78-4ee1-a976-0da73773178a) and never touch R/published.json: the main session records the page there.
7. Nobody can open the claude.ai viewer from here: list in open_issues what only the learner can check there, with what to move and what should happen.
WHAT THE BUILD STAGE REPORTED (its own words, not evidence)
${built ? 'SUMMARY: ' + String(built.summary || '').slice(0, 4000) + '\nOPEN ISSUES:\n' + (Array.isArray(built.open_issues) ? built.open_issues.map((x, i) => '  ' + (i + 1) + '. ' + String(x).slice(0, 600)).join('\n') : '  (none)') : 'No report: read ' + prog('depth:build') + ' and ' + D + '/STATE.md.'}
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

const END = '\nWhen you are done, write "complete" as the last line of your progress file, then return.\n'
const effort = (args && typeof args.effort === 'string') ? args.effort : 'max'

phase('Build')
const built = await agent(COMMON + BUILD + END, { label: 'depth:build', phase: 'Build', schema: OUT, agentType: 'general-purpose', effort })
if (!built) {
  log('depth:build returned nothing; resume this run to continue')
  return { run_state: 'RUN_STATE_STOPPED', stopped_after: 'Build', built: null, checked: null }
}
log('depth:build: ' + String(built.summary || '').slice(0, 200))

phase('Check and publish')
const checked = await agent(COMMON + CHECK(built) + END, { label: 'depth:check', phase: 'Check and publish', schema: OUT, agentType: 'general-purpose', effort })
if (!checked) log('depth:check returned nothing; resume this run to continue')
return { run_state: checked ? 'RUN_STATE_COMPLETE' : 'RUN_STATE_STOPPED', stopped_after: checked ? null : 'Check and publish', built, checked }
