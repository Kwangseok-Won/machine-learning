# Changes to files of the kit that existed before (job ch8, write-a)

- terms.tsv: eight lines at the end (a comment line "# 확률과 미분(8장)" and seven rows: correlation coefficient, conditional probability, Bayes' theorem, odds, eigenvalue, eigenvector, uncertainty ellipse). `odds` has "-" in the column first, because lessons/lidar-slam.md of ch11 writes 로그 오즈 without the English. No lesson of the other worktrees uses the other six words (searched 2026-12-29).
- converted.json: the entries convert.py wrote for probability and derivatives (two lessons, fourteen figures; eleven of the figures were deleted afterwards).
- STATE.md: one section at the end. The table "남은 강의의 자리" was not touched.
- New: more/ch8.md, lessons/{probability,derivatives}.md, figures/{probability,derivatives}/ (2 + 2), code/{probability,derivatives}/ (2 + 2 programs with outputs), check/{probability,derivatives}.{md,py}, check/derivatives-figures.py, out/ch8.html.
- links.json, README.md, sources.md, render.py, build.py, check/look.js: not changed. (Lessons already link nowhere to lesson:probability or lesson:derivatives.)

## links to add after the merge

- from probability#probability-repeat to particle-filter (ch11), "점 수백에서 수천 개로 두면 파티클 필터": the link goes to page:ch11#s13 now; lesson:particle-filter could stand beside it.
- from derivatives#derivatives-encoder to ros2-control or pid-control: none needed.
- from particle-filter / lidar-slam (ch11), where odds are used, to probability#probability-repeat (오즈), if a reader needs the word explained.

# Changes by write-b (kalman-filter, 2026-12-29)

- terms.tsv: two rows at the end (sensor fusion 센서 융합; lifecycle node, stays English). All pages of this worktree were built with them.
- converted.json: the entries convert.py wrote for kalman-filter (one lesson, four figures; the four figures were deleted, two new ones drawn).
- STATE.md: one section at the end, and one sentence of write-a's section now points to it.
- Files of write-a changed: more/ch8.md (opening, lessons line), one sentence with a link in lessons/probability.md (#covariance) and one link in lessons/derivatives.md (#integral).
- New: lessons/kalman-filter.md, figures/kalman-filter/ (2), code/kalman-filter/ (2 programs with outputs), check/kalman-filter.{md,py}, check/kalman-filter-figures.py, check/kalman-filter-ekf.{sh,txt}.

## links to add after the merge

- from ch11 (particle-filter, the part on Nav2's AMCL) to kalman-filter#map: "바퀴와 IMU를 합친 odom은 8장의 ekf_node가 냅니다".
- from ch7 ros2-control#others (or wherever diff_drive_controller is named) to kalman-filter#noise: "공분산의 기본값이 0입니다".
- from ch14 driving-stack#ekf to kalman-filter#node, if a reader asks how the EKF is started in ROS 2.

# Changes by the check stage (2026-12-29)

- STATE.md: one section at the end ("8장의 더 알아보기의 확인"), and the last bullet of the two sections before it (what was left is done). README.md, terms.tsv, converted.json, links.json, sources.md: not touched.
- Files of this job changed: lessons/*.md, code/kalman-filter/fuse_settings.{py,txt}, figures/probability/covariance-ellipse.svg, check/{probability,derivatives,kalman-filter}.md, check/kalman-filter.py, check/kalman-filter-ekf.{sh,txt}, out/ch8.html.

## pointers (base section id > id of an added part)

The subsections of the base page have no ids, so a pointer can only stand at the end of a session.

- s1 > probability-averaging   (평균하면 잡음은 줄고 치우침은 남는다: when readings share an error)
- s3 > probability-covariance  (the off-diagonal cells, computed from a table)
- s3 > derivatives-window      (1.406 m/s from differencing: which interval is best)
- s4 > kalman-filter-node      (session 4 names robot_localization)
- s5 > kalman-filter-faults    (diagnosis: what NIS and sigma say when a sensor is off or lies)

If a section takes one pointer only: s3 > probability-covariance.

## links to add after the merge (more)

- from kalman-filter#start (사람이 직접 천천히 조종할 때만) to ch12, the integral term that winds up when the measured speed stays 0: page:ch12, if one of its parts says it.
- from ch9 lidar-perception (range errors, black and glass surfaces) to probability#margin, if it speaks of a safety distance.

## sentences of the base page (robotics/ch8/page) for the main session

- nothing wrong found in s1 to s5. Session 3 says "대각선 밖은 한 값이 틀리면 다른 값도 함께 틀리는 정도" and goes on with formulas; the pointer s3 > probability-covariance gives the example with numbers.
- h3 headings have no ids: links of other pages reach only the session.
