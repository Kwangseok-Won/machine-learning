# Changes to files of the kit that existed before (job ch13)

- terms.tsv: eleven lines at the end (a comment line "# 13장의 더 알아보기: 경로 계획" and ten rows). tree and recovery behavior have "-" in the column first, because grasping.md (a tree in a photo) and ch14-sessions.md use 나무 and 복구 without the English.
- converted.json: the entries convert.py wrote for motion-planning and path-planning (two lessons, fifteen figures of which none is kept: the page has eight figures of our own).
- STATE.md: one section at the end. The table "남은 강의의 자리" was not touched: its row for ch13 changes when all three lessons are in.
- README.md, render.py, build.py, links.json, sources.md: not changed.
- New: more/ch13.md, lessons/{motion-planning,path-planning}.md, figures/ and code/ of both, check/{motion-planning,path-planning}.md, .py and -figures.py, out/ch13.html.

## Links to add after the merge

- (writer b, done 2026-12-29) motion-planning#moveit names TOTG without explaining it: link the words "시각을 매기는 TOTG" to the part of trajectory-generation on time-optimal parameterization, and "처음에는 속도를 낮춥니다" (same part, last box) to the part on the scaling factors.
- (site or base page) ch14 path-tracking#stuck and ch14-sessions#24 name the behavior tree and the recoveries: a link to lesson:path-planning#tree; path-tracking#stuck names the Smac planner: lesson:path-planning#hybrid.
- (site or base page) ch15 classical-pick#path says OMPL's method stands in ch13 #s18: lesson:motion-planning#connect fits better; #mtc could link lesson:motion-planning#acm.
- (base page ch13) #s18-6 (RRTConnect in one sentence), #s18-3 (Nav2), #s20-6 (last paragraph, MoveIt 2) could link to #motion-planning-connect, #path-planning and #motion-planning-moveit.

- (base page ch13) #s19-8 names TOTG, jerk and Ruckig in one sentence, #s19-4 says one must slow down where the path bends: links to #trajectory-generation-corner and #trajectory-generation-jerk.
- (ch12, merged after this worktree was made) trajectory-generation#polynomial: the sentence on the two curves could link lesson:pid-control#time (minimum jerk against a ramp).
- (ch7) ros2-control#spline sends the reader to page:ch13#s19-4 for the times: lesson:trajectory-generation#moveit fits better for "MoveIt 2의 기본 설정은 속도와 가속도까지 적어 보내므로".
- (ch15) classical-pick#path sends the reader to page:ch13#s19 for "시간을 붙이는 여러 방법": lesson:trajectory-generation.

## Changes of writer b (2026-12-29)

- terms.tsv: five more lines at the end (a comment line "# 13장의 더 알아보기: 시간 매기기" and four rows: synchronization, S-curve, phase plane, time-optimal path parameterization). No other page changed by them.
- converted.json: the entry convert.py wrote for trajectory-generation (eight figures of the lesson, none kept).
- STATE.md: the section of ch13 (title, one sentence, one more point). The table "남은 강의의 자리" not touched: all three lessons of ch13 are in now, so its row can go.
- motion-planning.md (this job's own file): two links to the new part, and "처음부터 끝까지 다시 검사합니다" became "점을 모두 다시 검사합니다" (check/motion-planning.md row 32 says why).
- New: lessons/trajectory-generation.md, code/, figures/ and check/ of that name.

## pointers (proposal for the field of more/ch13.md; base section > added part)

- s18-3 > path-planning-layers (the costmap there leads to how Nav2 fills it)
- s18-6 > motion-planning-connect (RRTConnect is named in one sentence)
- s19-3 > trajectory-generation-jerk (the acceleration of the trapezoid jumps)
- s19-4 > trajectory-generation-corner (stopping at every corner, and what it takes not to stop)
- s20-3 > motion-planning-acm (the ten pairs of the checker)
- s20-6 > motion-planning-moveit (its last paragraph names the steps of MoveIt 2)

## Changes of the check (2026-12-29)

- terms.tsv, converted.json, README.md, build.py, links.json, sources.md: not changed by the check.
- STATE.md: only the section of ch13 (two sentences corrected, three points added).
- This job's own files changed: the three lessons, their records (a section 5 in each), code/motion-planning/rrt_connect.py (the path now always runs from start to goal), code/path-planning/corridor.py and .txt (a fifth line), check/motion-planning.py, check/path-planning.py, the two figure scripts, figures corridor.svg and pipeline.svg.
- `terms:` in the heads of the lessons (step=, padding=; padding=; layer=, damping=): those rows of the table explain another meaning, and the box of terms at the end showed it.
- None of the links from other lessons leads to these three lessons yet, so none had to be moved (grep over lessons/, pages/, more/). Correction to the wishes above: the part is lesson:pid-control#time, page ch12 #pid-control-time.
- The proposal under "pointers" was checked: all six parts exist and fit.
- For the merge: chapter 9 brought its own row "voxel" into terms.tsv of the main checkout. Leave out the row of this job, or build.py stops on a word that stands twice.
