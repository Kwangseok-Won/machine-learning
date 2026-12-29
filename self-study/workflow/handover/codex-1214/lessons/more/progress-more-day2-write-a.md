# progress more-day2 write-a
- read: head, briefs, README, both lessons, base page text (more/day2/page.txt via totext.py; other pages in more/day2/src/p-*.txt). Ch7, ch6, ch15 neighbours looked up.
- MoveIt for Lyrical = moveit2 2.15.2 (093360f), pick_ik 1.1.3, trac_ik 2.2.0, ur_robot_driver 6.3.1. Next: sources into more/day2/src, prototypes, plan.md
- plan.md written; sources in src/git, src/pdf; prototypes in p/ (a t c w w2 l u .py); env.sh. Findings: pick_ik deprecated by PickNik (README); KDL plugin's stop test ignores orientation_vs_position (only position_only_ik drops the orientation); DLS at an unreachable target settles only if lambda^2 > 0.072 * error (page's arm); UR calibrated DH d2 = 439 m.
- NEXT: programs code/forward-kinematics, figures script, text.
- six programs in code/{forward,inverse}-kinematics written and run (.txt beside). NEXT: figures script, text of forward-kinematics, then inverse
- lessons/forward-kinematics.md written (text, 2 figures, 2 programs), more/day2.md begun with it; kinematics-figures.py = script of all 6 figures. NEXT: inverse-kinematics text, terms rows (product of exponentials, screw axis, ...), records check/*.md + *.py
- both lessons written and building; terms rows added (4 lines at the end). NEXT: check/{forward,inverse}-kinematics.{py,md}, test_roadmap, look, opening of more/day2.md, STATE.md, shared-changes.md
- records, checks, test_roadmap PASSED; look.js: one inline formula too wide at 1280. NEXT: fix it, look at slices (/home/user/scratch/rm/more/day2/view.js), read as a student, STATE.md, shared-changes.md, delete src/
- 2026-12-29 all done: both lessons, 6 figures, 6 programs (numpy), records, STATE.md section, shared-changes.md with links and pointers; test_roadmap.py ALL CHECKS PASSED, both check scripts OK; look.js fails only on ten <dt> formulas of the base page's own symbol lists. src/ and other scratch deleted.
Report: section in out/day2.html (forward-kinematics: screw, compare, gap, calibration, check; inverse-kinematics: transpose, pose, limits, unreachable, moveit, check).
complete
