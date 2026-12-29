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
