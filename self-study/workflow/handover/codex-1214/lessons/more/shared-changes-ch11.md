# Changes to files of the kit that existed before (write-a, 2026-12-28)

- terms.tsv: a block "# 비주얼 SLAM" with 16 rows at the end (visual SLAM, feature point, descriptor, Hamming distance, map point, triangulation, reprojection error, bundle adjustment, loop closure, accelerometer, gyroscope, ratio test, RANSAC, VIO, preintegration, Schur complement). If ch8 or ch9 adds one of these too (reprojection error, triangulation, RANSAC, gyroscope, accelerometer), keep one row: a term that stands twice stops the build.
- terms.tsv: the explanation of the row `keyframe` was only about video files; it now covers both senses. Nothing else in the row changed.
- converted.json: the entry of visual-slam (written by convert.py).
- STATE.md: one section at the end, 「11장의 더 알아보기: visual-slam」.
- New: more/ch11.md, lessons/visual-slam.md, figures/visual-slam/ (7), code/visual-slam/ (4), check/visual-slam.{md,py}, check/visual-slam_run.py, check/visual-slam_runs.txt, out/ch11.html (built).
- Not changed: README.md, links.json, sources.md, build.py, check/look.js.
- out/ch18.html: built again; only the glossary line of 키프레임 differs (the row above).
