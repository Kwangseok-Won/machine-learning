# progress more-day2 write-a
- read: head, briefs, README, both lessons, base page text (more/day2/page.txt via totext.py; other pages in more/day2/src/p-*.txt). Ch7, ch6, ch15 neighbours looked up.
- MoveIt for Lyrical = moveit2 2.15.2 (093360f), pick_ik 1.1.3, trac_ik 2.2.0, ur_robot_driver 6.3.1. Next: sources into more/day2/src, prototypes, plan.md
- plan.md written; sources in src/git, src/pdf; prototypes in p/ (a t c w w2 l u .py); env.sh. Findings: pick_ik deprecated by PickNik (README); KDL plugin's stop test ignores orientation_vs_position (only position_only_ik drops the orientation); DLS at an unreachable target settles only if lambda^2 > 0.072 * error (page's arm); UR calibrated DH d2 = 439 m.
- NEXT: programs code/forward-kinematics, figures script, text.
- six programs in code/{forward,inverse}-kinematics written and run (.txt beside). NEXT: figures script, text of forward-kinematics, then inverse
