# write-a (ch4, ch5)
- 2026-12-29: read brief, both lessons, both base pages in full. Texts without tags: more/ch4/mujoco.txt, ros2.txt. Next: other pages, plan.md
- Sources cloned in <job>/src: mj (mujoco 4.0.1 doc, src/engine), men (menagerie 0b8773a, robotstudio_so101). Experiments in <job>/runs (a.py, b.py ...).
- Findings: lesson's penetration 0.061/0.043 mm is wrong reason: floor solref was averaged (solmix); both geoms set -> 0.108/0.0273/0.00683. Same mixing explains the base page's open question at s15 (b10 "0.02 0.1" bounces only 0.043 m: averaged damp ratio 0.55).
- plan.md written (both lessons). convert.py run for mujoco-sim. Next: text of mujoco-sim
- mujoco-sim: text, 5 figures, 3 programs, run script + runs.txt written; more/ch4.md in place. Next: build clean, look, check record
- ch4: check/mujoco-sim.py, _run.py, .md done; tests next pass; then read once more at 400px/dark, then ch5
- ch4 FINISHED 2026-12-29: more/ch4.md, lessons/mujoco-sim.md, 5 figures, 3 programs, check/mujoco-sim{.md,.py,_run.py,_runs.txt,-figures.py}; test_roadmap ALL CHECKS PASSED; looked at in 4 screens. look.js reports 2 failures that are the base page's own (inline formulas in s16 and s17).
- Next: ch5 (ros2-basics): sources at the Lyrical branch, convert.py, text. Do not rm with wildcards (blocked): write into fresh folders.
- ch5: ros2-basics text, 3 figures, 2 programs, more/ch5.md written. Next: build clean, look, check record
- ch5: check/ros2-basics.py written; record .md next, then tests
- ch5 FINISHED: more/ch5.md, lessons/ros2-basics.md, 3 figures, 2 programs, check/ros2-basics{.md,.py,-figures.py}. test_roadmap ALL CHECKS PASSED, look.js on ch5 ALL CHECKS PASSED (ch4: only the base page's two wide formulas). shared-changes.md written. Clones deleted. STATE.md not touched (left to the check stage).
complete
