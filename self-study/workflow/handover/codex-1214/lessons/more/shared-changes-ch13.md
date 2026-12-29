# Changes to files of the kit that existed before (job ch13)

- terms.tsv: eleven lines at the end (a comment line "# 13장의 더 알아보기: 경로 계획" and ten rows). tree and recovery behavior have "-" in the column first, because grasping.md (a tree in a photo) and ch14-sessions.md use 나무 and 복구 without the English.
- converted.json: the entries convert.py wrote for motion-planning and path-planning (two lessons, fifteen figures of which none is kept: the page has eight figures of our own).
- STATE.md: one section at the end. The table "남은 강의의 자리" was not touched: its row for ch13 changes when all three lessons are in.
- README.md, render.py, build.py, links.json, sources.md: not changed.
- New: more/ch13.md, lessons/{motion-planning,path-planning}.md, figures/ and code/ of both, check/{motion-planning,path-planning}.md, .py and -figures.py, out/ch13.html.

## Links to add after the merge

- (writer b) motion-planning#moveit names TOTG without explaining it: link the words "시각을 매기는 TOTG" to the part of trajectory-generation on time-optimal parameterization, and "처음에는 속도를 낮춥니다" (same part, last box) to the part on the scaling factors.
- (site or base page) ch14 path-tracking#stuck and ch14-sessions#24 name the behavior tree and the recoveries: a link to lesson:path-planning#tree; path-tracking#stuck names the Smac planner: lesson:path-planning#hybrid.
- (site or base page) ch15 classical-pick#path says OMPL's method stands in ch13 #s18: lesson:motion-planning#connect fits better; #mtc could link lesson:motion-planning#acm.
- (base page ch13) #s18-6 (RRTConnect in one sentence), #s18-3 (Nav2), #s20-6 (last paragraph, MoveIt 2) could link to #motion-planning-connect, #path-planning and #motion-planning-moveit.
