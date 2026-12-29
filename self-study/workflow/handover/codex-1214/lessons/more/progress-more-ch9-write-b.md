# progress ch9 write-b
- read: head, brief, README, plan, ch9.md + both lessons, lidar lesson, quiz (partly)
- idea: examples ransac/clustering on the class table scene (b09) by NumPy ray casting, checked with mujoco; car numbers kept for lidar parts
- plan change: running example = class table scene; order: voxel, ransac, clustering (table), lidar, pointpillars, ap, tracking, fusion, check
- code/lidar-perception/table_objects.py done (ray casting equals mj_ray within 3e-5, 238080 points as b09); convert.py run; figures patched (lp-pipeline dropped), table-objects.svg by check/lidar-perception-figures.py
- sources in <job>/src/lidar (papers txt, autoware 28c07ca, pcl 66f4882); ch11 already adds the RANSAC row to terms.tsv: do not add; avoid English 'tolerance' (ch7 row)
- next: write lessons/lidar-perception.md by hand, terms rows, check record, more/ch9.md
- lessons/lidar-perception.md written by hand (all parts); check/lidar-perception_run.py + _runs.txt done; terms rows voxel, inlier, IoU added; more/ch9.md lessons line extended
- next: build ch9 clean, check/lidar-perception.{py,md}, more/ch9.md opening, look (look-base.js), STATE.md, shared-changes.md, merged-terms test
- check script and record done, STATE.md and shared-changes.md written; merged-terms test in <job>/merged. next: last build, tests, look, second look at figures, report
- all done: build OK (ch9 and all pages), test_roadmap ALL CHECKS PASSED, three check scripts OK, look (kit's new look.js) ALL CHECKS PASSED, figures and slices seen in both themes
- report: verdicts 34 holds, 6 corrected, 7 left out; changes in <job>/shared-changes.md; two link wishes there
complete
