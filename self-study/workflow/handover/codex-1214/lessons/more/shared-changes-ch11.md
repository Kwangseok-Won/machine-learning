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

# Changes by the check stage, 2026-12-29

Files that existed before this job:
- STATE.md: a row `ch11` in "남은 강의의 자리" (after the row of ch7) and the section on chapter 11 made complete. In the row 있는 장 페이지의 끝 the words "11장 visual-slam, particle-filter, lidar-slam." still stand (other worktrees edit that row): strike them at the merge.
- terms.tsv: only the explanation of this job's own row submap (last block).
- Not changed: README.md, links.json, sources.md, converted.json, build.py, more/ch11.md, check/look.js.

This job's own files:
- lessons/{lidar-slam,particle-filter,visual-slam}.md; a line `terms:` in the head of each (loop=, step=, kernel=): these words have another sense in the table.
- code/lidar-slam/cell_rules.{py,txt} (clip at 5 and at p = 0.9), code/visual-slam/small_bundle.{py,txt} (prints the 96 values that move).
- figures/lidar-slam/slam-toolbox-flow.svg (one label).
- check/{lidar-slam,particle-filter,visual-slam}.md (a last section each), check/lidar-slam.py, check/visual-slam.py, check/visual-slam_run.py and _runs.txt (pictures of two contrasts); new: check/lidar-slam_run.py and _runs.txt.

## pointers (for the field `pointers:` of more/ch11.md; base section id > id of an added part)

pointers: s12-3f > lidar-slam-csm; s12-4c > lidar-slam-cells; s13-5c > particle-filter-count; s13-5d > particle-filter-lost; s13-7 > visual-slam-skeleton; slam12-12 > lidar-slam-tools

- s12-3f: ICP stops at a wrong answer; the added part tries every pose.
- s12-4c: a person who passed is erased by adding; how the two tools do it.
- s13-5c: names "adaptive" and 500, 2000; the added part shows how the number is found.
- s13-5d: names recovery_alpha_fast and _slow; what they did in the same room.
- s13-7: one paragraph on visual SLAM.
- slam12-12: its slam_params.yaml beside the default values.

## links to add after the merge

- ch11#visual-slam-matching (RANSAC in bold) to ch9's use of RANSAC on a plane: lesson:lidar-perception#ransac, "9장은 같은 방법으로 탁자의 평면을 찾습니다."
- ch11#visual-slam-vio (extrinsics) to lesson:camera-geometry#extrinsics: "두 방향이 섞이기 쉬운 값입니다."
- ch11#particle-filter-start (map to odom) to lesson:transforms#odom resolves already; the text links 11.7 instead, which says the same.

## the base page itself (nothing in it was changed)

- Nothing false was found in the sections that the additions touch. 11.7 could say in one clause that slam_toolbox tries poses one by one and counts hits; now the added part says it.
