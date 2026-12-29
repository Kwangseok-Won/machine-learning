# Changes to files of the kit that existed before (write-a, 2026-12-28)

- terms.tsv: a block "# 비주얼 SLAM" with 16 rows at the end (visual SLAM, feature point, descriptor, Hamming distance, map point, triangulation, reprojection error, bundle adjustment, loop closure, accelerometer, gyroscope, ratio test, RANSAC, VIO, preintegration, Schur complement). If ch8 or ch9 adds one of these too (reprojection error, triangulation, RANSAC, gyroscope, accelerometer), keep one row: a term that stands twice stops the build.
- terms.tsv: the explanation of the row `keyframe` was only about video files; it now covers both senses. Nothing else in the row changed.
- converted.json: the entry of visual-slam (written by convert.py).
- STATE.md: one section at the end, 「11장의 더 알아보기: visual-slam」.
- New: more/ch11.md, lessons/visual-slam.md, figures/visual-slam/ (7), code/visual-slam/ (4), check/visual-slam.{md,py}, check/visual-slam_run.py, check/visual-slam_runs.txt, out/ch11.html (built).
- Not changed: README.md, links.json, sources.md, build.py, check/look.js.
- out/ch18.html: built again; only the glossary line of 키프레임 differs (the row above).

# Changes to files of the kit that existed before (write-b, 2026-12-28)

- terms.tsv: a block "# 라이다 SLAM과 AMCL" with 8 rows at the end (likelihood field, KLD-sampling, correlative scan matching, log-odds, submap, branch and bound, front end, back end). Rows for particle, resampling and pose graph were tried and taken out: ch15, ch17 and ch18 use the Korean words in other senses and the build stops there.
- converted.json: the entries of particle-filter and lidar-slam (written by convert.py).
- STATE.md: the section on chapter 11 at the end was written again for all three lessons (it was write-a's own section).
- check/visual-slam.md (write-a's file): the class code c22 to c24 does exist in the textbook repository; it could not run for want of OpenGL.
- more/ch11.md: now names lidar-slam, particle-filter and visual-slam, with the opening text of the plan.
- New: lessons/{lidar-slam,particle-filter}.md, figures/{lidar-slam (3),particle-filter (2)}/, code/{lidar-slam (6),particle-filter (4)}/, check/lidar-slam.{md,py}, check/lidar-slam-figures.py, check/particle-filter.{md,py}, check/particle-filter_run.py, check/particle-filter_amcl.cpp, check/particle-filter_runs.txt.
- Not changed: README.md, links.json, sources.md, build.py, check/look.js. out/ch18.html differs only by the line of keyframe (write-a).
- Wish for the kit: a link lesson:<other lesson> between two lessons of the same more/<page>.md stops the build ("a link to #..., which the page does not have"), because each lesson is checked alone. lidar-slam therefore names the next part in words, without a link.
- No link to chapter 2's lessons is wanted here.

# By the main session, 2026-12-28 23:50 UTC, before the check

- The worktree wt-m-ch11 was carried onto the branch state 8fc438f (chapters 2 and 7 merged). All of this page's work is in one local commit "WIP more-ch11 (local)": go on from there, do not commit.
- lessons/transforms.md line 73: "자이로(gyroscope)가 잰 회전", because the new row gyroscope applies to chapter 2 too.
- build.py lets two lessons of one more-page link each other now (lesson:<id>#<part>); lesson:ros2-control, lesson:transforms and lesson:vectors-matrices resolve too. The sentence in lidar-slam that names the next part in words can become a link.
- check/look.js in the worktree is the new one (chapter pages).
