# progress more-ch13 write-b
- read: head, briefs, README, plan, motion-planning.md, the lesson. Next: base page #s19, #s20-4; ros2-control spline (ch7), classical-pick; then sources.
- sources in more/ch13/src (moveit2 2.15.2=093360f, moveit2_tutorials 28b2499, pdf/totg, toppra, ruckig, lyrical.yaml: ruckig 0.9.2-6, toppra 0.6.11-1). class/ = English code, wp.npy = the 5 vertices of the class path (wp2.py). TOTG paper and MoveIt code read.
- parts decided: jerk (s_curve + flexible load program), polynomial (short, with spline overshoot), sync, corner (TOTG; own program two-pass on the class path), moveit (params, scaling), check. NEXT: programs.
- programs: code/trajectory-generation/jerk_limit.py, round_corners.py done (class path: 8.69 s stop per joint -> 7.28 s at tol 0.1; clearance 33.5 -> 31.7 mm at 0.1, 27.7 at 0.2; unsynchronized first leg hits pillar -16.6 mm: clear.py). NEXT arrive_together.py (planar geometry), figures, text.
- check/trajectory-generation-figures.py written (4 figures: jerk, polynomials, together, phase-plane); test output in s3/. NEXT look at them, convert.py, text
- convert.py done, figures in place, programs final (.txt written). Verified with toppra + ruckig from PyPI (tp.py): times agree. Lesson wrong: 2.59 s -> exact 2.5956 = 2.60 s; "profile follows the limit curve inside the arc" wrong (y=4/(1+cos th), .752 vs .826 at the middle). NEXT: write lessons/trajectory-generation.md by hand.
- lesson text written; NEXT: add to more/ch13.md, terms rows (S-curve, Ruckig?, synchronization 동기화, phase plane), build, facts re-check
- check/trajectory-generation.py passes (OK). NEXT: record check/trajectory-generation.md, test_roadmap.py, more/ch13.md opening, screenshots, student's read, STATE.md, shared-changes.md, delete src/ class/
- test_roadmap/build pass state; screenshots in tg/ (w = 1280 light, n = 400 dark). NEXT look, student read, STATE.md, shared-changes.md, delete src class
- all done; src/ and class/ deleted
complete
