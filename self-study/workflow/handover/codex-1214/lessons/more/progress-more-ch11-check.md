# ch11 check
- 00:07 started; read head, briefs, README, plan, shared-changes
- read the three lessons and the base page's 11.3-11.8, slam12-7..12 in full (text in <job>/tmp/ck_page.txt).
- finding F1: code/lidar-slam/cell_rules.py leaves out chapter 11's clip at 5: 10 hits need 13 passes (page says so in 11.4b), not 22. TO FIX.
- next: sources (karto, nav2, carto) sample + corrections; then recompute, figures, links
- lidar-slam corrections checked in Karto.h/Mapper.cpp/slam_toolbox_common.cpp/map_io.cpp/carto lua: all hold (double count, node scans only, last 10, barycenter, no heading node, 0.9 m because Karto's own MinimumTimeInterval is 3600, 180 scans, 0/100/-1). TO ADD: sequential matching takes a penalty for candidates far from the guess (5 % at 25 cm; Mapper.cpp 686-699); reference point moves like the robot (class room 18.9 of 21.3 m).
- AMCL corrections checked in pf.c, likelihood_field_model.cpp, differential_motion_model.cpp, amcl_node.cpp: all hold.
- next: visual-slam sources, carto/fox/dellaert papers, own recompute script (<job>/check/), figures, links
- visual-slam: corrections checked (ORB Table I, FAST, BRIEF bit, IMU init, 5 s, isaac v5.2). FINDING F2: TUM-VI outdoors "10 to 70 m" is wrong: table III gives 4.6 to 71 m on paths of 0.9 to 2.7 km. TO FIX.
- own recompute (<job>/check/recompute.py): all numbers of the three lessons hold except F1; all 7 programs print their saved output. Decks slam3/slam4 quoted right (CSM 45 deg case searched +-1 m, +-60 deg: say so).
- to edit: F1 clip + per ray/per scan; F2 "some outdoor paths of 0.9 to 2.7 km"; F3 figure slam-toolbox-flow "0.5m 갈 때마다" contradicts 0.9 m; F4 small_bundle prints 108 unknowns, 96 are free, and "자리" of camera 2 is its pose; penalty sentence; barycenter sentence; alpha table wording; async sentence; link lidar-slam -> particle-filter
- edits F1 to F4 and wording applied in lessons, code, figure slam-toolbox-flow, check/visual-slam_run.py (contrast test added); next: view in <job>/check/view, screenshots, plan rows, links, records
- whole section looked at at 1280 light (all figures fine). next: folds open 400 dark, plan rows, links, base unchanged, tests, records, STATE, join/
- F5: at 400 px the formula with (372, 214) in visual-slam tracking is cut off: split. F6: glossary of the section shows loop, kernel, step, trajectory in the sense of other chapters: fix
- records check/*.md got their last section; check/lidar-slam_run.py new; AMCL run repeated from scratch. next: STATE, shared-changes, join/, all tests, look.js, leaks
- all tests pass (test_roadmap 23372, look.js, leaks none), join/ and shared-changes written; ruff on code/ clean?; then report
- all 12 figures seen in dark 1280 and light 400; no formula cut at 400 or 1280 any more.
- report: see STATE.md of the kit (section on chapter 11), the last section of check/{lidar-slam,particle-filter,visual-slam}.md, <job>/shared-changes.md ("Changes by the check stage", pointers, links after the merge), <job>/join/.
complete
